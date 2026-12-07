"""External-bot benchmark (docs/EXTERNAL_BENCH.md): Gary against an open-source third-party bot (Steamhammer first) in a
headless two-player OpenBW network game, as a milestone check. Benchmark only: never trained on.

Gary plays through its human interface (camera, APM, fog, latency, decision log) on its own OpenBW client
(gary/lan_env.py, env/gary_env.dll's LAN mode); the bot plays in OpenBW's BWAPILauncher (OpenBW's BWAPI fork) in
lockstep with it, over OpenBW's sync protocol on localhost TCP. Each game saves the replay, Gary's .pov.jsonl,
.trace.jsonl and .records.jsonl (Coach reads them as any game's), the launcher's log, and a summary line.

The third-party code (OpenBW's BWAPI, the bot) is built and kept outside this repository (its path given by
--bot-dir or GARY_BENCH_BOT_DIR): docs/EXTERNAL_BENCH.md has the setup. This file holds only Gary's own glue.

    python -m eval.external_bench setup                       # pack the game data and maps for OpenBW's BWAPI (once)
    python -m eval.external_bench bot-dir --out external/bench/run_steamhammer     # the bot's folder, from the builds
    python -m eval.external_bench run --gary gt1dev --bot-race Z --map "Fighting Spirit 1.4" --games 1 \
        --minutes 20 --out runs/bench/B001
    python -m eval.external_bench summary runs/bench/B001

Games are seeded by default (docs/EXTERNAL_BENCH.md §4.1): game k's seed fixes the network game's random state
(spawns), the bot's dice and Gary's, so k can be played again; --unseeded leaves the first two to the clocks.
--bot-opening pins the bot's opening.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

DATA = Path(os.environ.get("GARY_DATA", REPO / "data"))
BENCH = DATA / "bench"                     # (under data/: never committed)
MPQ_DIR = BENCH / "openbw"
MAP_DIR = BENCH / "maps"
LADDER = DATA / "maps" / "ladder"
RACE_WORDS = {"T": "Terran", "Z": "Zerg", "P": "Protoss"}
# the game data OpenBW loads (bwgame.h global_init and the map's tileset): the rest of the extracted files are
# the user interface's (images, sounds) and stay out of the archive
DATA_DIRS = ("arr", "scripts", "unit", "triggers")
TILESET_EXT = (".cv5", ".vf4", ".vx4", ".vx4ex", ".vr4", ".wpe")
BACKSLASH = "\\"


# --- setup: the game data and maps as OpenBW's BWAPI loads them ---------------------------------------------------

def data_files(src: Path) -> dict[str, bytes]:
    """The loose game data files OpenBW needs, by archive name (backslashes), from an extracted data folder."""
    out = {}
    for p in sorted(src.rglob("*")):
        if not p.is_file() or ".dds" in p.name.lower():
            continue
        rel = p.relative_to(src).as_posix()
        top = rel.split("/")[0].lower()
        if top in DATA_DIRS or (top == "tileset" and p.suffix.lower() in TILESET_EXT):
            out[rel.replace("/", BACKSLASH)] = p.read_bytes()
    return out


def setup(force: bool = False, maps: list[Path] | None = None) -> dict:
    """Packs the game data (StarDat.mpq; BrooDat.mpq and Patch_rt.mpq empty: OpenBW opens all three) and each ladder
    map as an .scm (its scenario data as Gary's engine reads it, so both clients load the same bytes, with its
    .maphash beside it, as the ladder replay's)."""
    from eval import mpq_write as M
    from gary.env import _gamedata_dir, map_chk
    done = {"data": None, "maps": []}
    if force or not (MPQ_DIR / "StarDat.mpq").exists():
        files = data_files(_gamedata_dir())
        if not files:
            raise SystemExit(f"no game data in {_gamedata_dir()} (resim/README.md: extract it from your own game)")
        M.write(MPQ_DIR / "StarDat.mpq", files)
        M.write(MPQ_DIR / "BrooDat.mpq", {})
        M.write(MPQ_DIR / "Patch_rt.mpq", {})
        done["data"] = len(files)
    for rep in maps or sorted(LADDER.glob("*.rep")):
        out = MAP_DIR / (rep.stem + ".scm")
        if out.exists() and not force:
            continue
        chk = map_chk(rep)
        M.write(out, {"staredit" + BACKSLASH + "scenario.chk": chk})
        conv = map_chk(out)                       # (a Remastered map's data as Gary's engine converts it)
        if conv != chk:
            M.write(out, {"staredit" + BACKSLASH + "scenario.chk": conv})
        side = rep.with_suffix(".maphash")
        if side.exists():
            shutil.copyfile(side, out.with_suffix(".maphash"))
        done["maps"].append(out.name)
    return done


# --- the bot's side ---------------------------------------------------------------------------------------------

def bot_dir(arg: str | None) -> Path:
    d = arg or os.environ.get("GARY_BENCH_BOT_DIR")
    if not d:
        raise SystemExit("no bot folder: --bot-dir or GARY_BENCH_BOT_DIR (docs/EXTERNAL_BENCH.md, setup)")
    d = Path(d)
    if not (d / "BWAPILauncher.exe").exists() and not (d / "BWAPILauncher").exists():
        raise SystemExit(f"{d} has no BWAPILauncher (docs/EXTERNAL_BENCH.md, setup)")
    return d


def assemble(out: Path, bwapi_bin: Path, bot_dll: Path, configs: list[Path]) -> Path:
    """The bot's folder, as BWAPILauncher runs it: the launcher and its DLLs, the bot's module and its configuration
    under bwapi-data/AI, and its read/write folders (empty: the bot learns nothing across benchmark games unless its
    write folder is copied to read, which this harness never does)."""
    out.mkdir(parents=True, exist_ok=True)
    for f in list(bwapi_bin.glob("*.dll")) + list(bwapi_bin.glob("BWAPILauncher*")):
        if f.name not in ("ExampleAIModule.dll", "TestAIModule.dll"):
            shutil.copy2(f, out / f.name)
    ai = out / "bwapi-data" / "AI"
    ai.mkdir(parents=True, exist_ok=True)
    shutil.copy2(bot_dll, ai / bot_dll.name)
    for c in configs:
        shutil.copy2(c, ai / c.name)
    for sub in ("read", "write"):
        (out / "bwapi-data" / sub).mkdir(parents=True, exist_ok=True)
    return out


def bot_env(base: dict, *, bot_dll: str, race: str, map_rel: str, replay_rel: str, mpq_dir: Path, port: int,
            name: str = "Steamhammer") -> dict:
    """The environment of OpenBW's BWAPILauncher for one network game (BWAPI reads its settings from BWAPI_CONFIG_*
    variables; OpenBW its own from OPENBW_*): the bot's module, its race, the map, its replay, no window, and the TCP
    lockstep game (it listens on port and connects to Gary's on port + 1)."""
    env = dict(base)
    env.update({
        "OPENBW_MPQ_PATH": str(mpq_dir), "OPENBW_ENABLE_UI": "0", "OPENBW_LAN_MODE": "TCP",
        "OPENBW_TCP_LISTEN_HOSTNAME": "127.0.0.1", "OPENBW_TCP_LISTEN_PORT": str(port),
        "OPENBW_TCP_CONNECT_HOSTNAME": "127.0.0.1", "OPENBW_TCP_CONNECT_PORT": str(port + 1),
        "BWAPI_CONFIG_AI__AI": bot_dll, "BWAPI_CONFIG_AUTO_MENU__AUTO_MENU": "LAN",
        "BWAPI_CONFIG_AUTO_MENU__MAP": map_rel, "BWAPI_CONFIG_AUTO_MENU__RACE": RACE_WORDS[race],
        "BWAPI_CONFIG_AUTO_MENU__CHARACTER_NAME": name, "BWAPI_CONFIG_AUTO_MENU__SAVE_REPLAY": replay_rel,
        "BWAPI_CONFIG_AUTO_MENU__AUTO_RESTART": "OFF",
    })
    return env


SEED_VARS = ("OPENBW_GAME_SEED", "STEAMHAMMER_SEED")


def derived_seed(seed: int, var: str) -> int:
    """The 32-bit value of one seed variable for a game's seed (sha256 of both): neighbouring game seeds get unrelated
    values (OpenBW's slot shuffle draws from a linear congruential generator, which gives close seeds the same
    spawns: 100, 101 and 102 alike)."""
    import hashlib
    return int.from_bytes(hashlib.sha256(f"{var}:{int(seed)}".encode()).digest()[:4], "little")


def seed_env(base: dict, seed: int | None) -> dict:
    """The environment with the repeatable game's seeds (docs/EXTERNAL_BENCH.md, "Repeatable games"):
    OPENBW_GAME_SEED (the network game's random state: slots, spawns, the engine's dice; read by both clients' OpenBW,
    Gary's env/gary_env.cpp and the bot's patched sync.h and BWAPI) and STEAMHAMMER_SEED (the bot's dice: its
    patched Random.cpp), each derived from the game's seed. seed None: neither (an unseeded game, as before)."""
    env = {k: v for k, v in base.items() if k not in SEED_VARS}
    if seed is not None:
        env.update({k: str(derived_seed(seed, k)) for k in SEED_VARS})
    return env


def pin_opening(config: dict, matchup: str, opening: str) -> dict:
    """The bot's configuration (Steamhammer's JSON) with its opening for this matchup (e.g. "ZvT": its race, then
    Gary's) fixed to one name of its own book, and its opponent model not read (so the pin is the opening played)."""
    strat = config.get("Strategy", {})
    book = set(strat.get("Strategies", {})) | set(strat.get("StrategyCombos", {}))
    if opening not in book:
        raise SystemExit(f"{opening!r} is not an opening of the bot's configuration")
    out = json.loads(json.dumps(config))
    out["Strategy"][matchup] = opening
    out.setdefault("IO", {})["ReadOpponentModel"] = False
    return out


def bot_opening(write_dir: Path, opponent: str) -> str | None:
    """The opening the bot says it played in its last game against this opponent (Steamhammer's game record:
    bwapi-data/write/om_<name>.txt, the 6th line of each record), or None."""
    p = write_dir / f"om_{opponent.replace(' ', '_')}.txt"   # (spaces as underscores)
    if not p.exists():
        return None
    records = [r.strip().splitlines() for r in p.read_text(encoding="utf-8", errors="replace").split("END GAME") if r.strip()]
    return records[-1][5].strip() if records and len(records[-1]) > 5 else None


# --- the result -------------------------------------------------------------------------------------------------

def side_counts(obs: dict, slot: int, race: str) -> dict:
    from gary.race import Race
    R = Race.of(race)
    mine = [u for u in obs["units"] if u["owner"] == slot]
    p = next((q for q in obs["players"] if q["slot"] == slot), None)
    return {"alive": p is not None, "supply": p["supply_used"] if p else 0, "minerals": p["minerals"] if p else 0,
            "gas": p["gas"] if p else 0, "workers": sum(1 for u in mine if u["type"] == R.worker),
            "army": sum(1 for u in mine if u["type"] in set(R.army)),
            "buildings": sum(1 for u in mine if 106 <= u["type"] <= 175),
            "town_halls": sum(1 for u in mine if u["type"] in R.town_halls)}


def verdict(gary: dict, bot: dict, ended: str) -> str:
    """"win", "loss" or "time" (the game played to the minutes asked), "bot left" (the bot's client quit with both
    still in: a crash, or it conceded)."""
    if not gary["alive"] or not gary["buildings"]:
        return "loss"
    if not bot["alive"] or not bot["buildings"]:
        return "win"
    return "bot left" if ended == "left" else "time"


def races_of(obs: dict) -> dict[int, int]:
    return {p["slot"]: p["race"] for p in obs["players"]}


# --- one game ---------------------------------------------------------------------------------------------------

def play_one(gary_name: str, bot: Path, bot_race: str, map_name: str, minutes: float, out: Path, game_id: str,
             seed: int, port: int, bot_dll: str, bot_name: str = "Steamhammer", style=None, verbose: bool = False,
             seeded: bool = True, opening: str | None = None,
             bot_config: str = "bwapi-data/AI/Steamhammer_6.2.4.json") -> dict:
    """One game. seeded (the default): the game's seed fixes its random state on both clients and the bot's dice
    (seed_env), so the same seed replays the same game; else they come from the clocks. opening: the bot's opening
    pinned (pin_opening) in its configuration file (bot_config, under the bot's folder) for this game only."""
    from gary.agent.manifests import build_gary, manifest_of
    from gary.decision_log import LOG
    from gary.env import GameError
    from gary.interface import PROFILES, HumanInterface
    from gary.lan_env import LanGame
    from gary.mapinfo import MapInfo
    from gary.play import report

    m = manifest_of(gary_name)
    race = m.get("race", "T")
    scm = MAP_DIR / f"{map_name}.scm"
    if not scm.exists():
        raise SystemExit(f"no {scm}: python -m eval.external_bench setup")
    maps = bot / "maps" / "gary_bench"
    maps.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(scm, maps / scm.name)                 # (BWAPI takes the map by a path under its folder)
    (bot / "maps" / "replays").mkdir(parents=True, exist_ok=True)
    for sub in ("read", "write"):
        (bot / "bwapi-data" / sub).mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    base = out / game_id
    bot_replay = f"maps/replays/{game_id}.rep"
    name = f"Gary {m['version']}"[:24]
    seeds = seed_env({}, seed if seeded else None)
    env = bot_env(seed_env(os.environ, seed if seeded else None), bot_dll=bot_dll, race=bot_race,
                  map_rel=f"maps/gary_bench/{scm.name}", replay_rel=bot_replay, mpq_dir=MPQ_DIR.resolve(), port=port,
                  name=bot_name)
    saved_env = {k: os.environ.get(k) for k in SEED_VARS}   # (Gary's client reads OPENBW_GAME_SEED as it connects)
    os.environ.pop("STEAMHAMMER_SEED", None)
    if seeded:
        os.environ["OPENBW_GAME_SEED"] = seeds["OPENBW_GAME_SEED"]
    else:
        os.environ.pop("OPENBW_GAME_SEED", None)
    config_path, config_bytes = bot / bot_config, None
    if opening:
        config_bytes = config_path.read_bytes()
        pinned = pin_opening(json.loads(config_bytes.decode("utf-8")), f"{bot_race}v{race}", opening)
        config_path.write_text(json.dumps(pinned, indent=1), encoding="utf-8")
    exe = bot / ("BWAPILauncher.exe" if os.name == "nt" else "BWAPILauncher")
    log = open(base.with_suffix(".bot.log"), "w", encoding="utf-8", errors="replace")
    proc = subprocess.Popen([str(exe.resolve())], cwd=str(bot), env=env, stdout=log, stderr=subprocess.STDOUT)
    t0 = time.time()
    summary = {"game": game_id, "gary": gary_name, "version": m["version"], "race": race, "bot": bot_name,
               "bot_race": bot_race, "map": map_name, "seed": seed, "seeded": seeded, "seeds": seeds,
               "opening_pinned": opening,
               "minutes_asked": minutes}
    game = hi = gary = None
    ended, error = "time", None
    last = None
    try:
        game = LanGame.connect(scm, race, name, listen_port=port + 1, peer_port=port, timeout_s=120)
        game.map_path = str(scm)                           # (its .maphash: the ladder map's, for the models)
        mapinfo = MapInfo.from_game(game)
        mapinfo.name = map_name
        LOG.clear_records()
        hi = HumanInterface(game, game.slot, PROFILES[m.get("hands", "pro")], seed=game.slot)
        hi.side = race
        gary = build_gary(hi, mapinfo, gary_name, style, verbose=verbose, seed=seed)
        bot_slot = next((s for s in races_of(game.observe()) if s != game.slot), None)
        summary.update(slot=game.slot, bot_slot=bot_slot)
        end = int(minutes * 60 * 24)
        minute = 0
        while hi.frame < end:
            obs = game.observe()
            players = {p["slot"] for p in obs["players"]}
            last = obs
            if game.slot not in players or (bot_slot is not None and bot_slot not in players):
                ended = "eliminated"
                break
            gary.act()
            hi.step(2)
            if hi.frame // 1440 > minute:
                minute = hi.frame // 1440
                report(hi, game)
        last = game.observe()
    except GameError as e:
        ended, error = "left", str(e)
        if game is not None and game._h:
            try:
                last = game.observe()
            except Exception:
                pass
    finally:
        frames = hi.frame if hi is not None else 0
        if game is not None and game._h:
            try:
                game.save_replay(base.with_suffix(".rep"))
            except Exception as e:                       # (the bot's own replay is kept too)
                error = (error or "") + f"; replay: {e}"
        if hi is not None:
            hi.save_pov(str(base) + ".pov.jsonl")
        if gary is not None:
            gary.save_trace(str(base) + ".trace.jsonl")
            LOG.save_records(str(base) + ".records.jsonl")
        if game is not None:
            game.close()                                  # (leaves: the bot's game ends)
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        log.close()
        if config_bytes is not None:
            config_path.write_bytes(config_bytes)                 # (the bot's own configuration back)
        for k, v in saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    if (bot / bot_replay).exists():
        shutil.copyfile(bot / bot_replay, base.with_suffix(".bot.rep"))
    bot_slot = summary.get("bot_slot")
    if last is not None and bot_slot is not None:
        g, b = side_counts(last, game.slot, race), side_counts(last, bot_slot, bot_race)
        summary.update(result=verdict(g, b, ended), gary_final=g, bot_final=b)
    else:
        summary.update(result="no game")
    summary.update(ended=ended, error=error, frames=frames, minutes=round(frames / 1440, 2),
                   wall_s=round(time.time() - t0, 1), bot_exit=proc.returncode,
                   bot_opening=bot_opening(bot / "bwapi-data" / "write", name),
                   commands_sent=getattr(game, "sent", None))
    with open(out / "summary.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(summary) + "\n")
    return summary


def summarize(out: Path) -> dict:
    """The games of a run (summary.jsonl): results, by bot race and opening."""
    rows = [json.loads(x) for x in (out / "summary.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    tally: dict[str, int] = {}
    for r in rows:
        tally[r.get("result", "?")] = tally.get(r.get("result", "?"), 0) + 1
    by_opening: dict[str, list[str]] = {}
    for r in rows:
        by_opening.setdefault(f"{r['bot_race']} {r.get('bot_opening') or '?'}", []).append(r.get("result", "?"))
    return {"games": len(rows), "results": tally, "by_bot_opening": by_opening}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup", help="pack the game data and the ladder maps for OpenBW's BWAPI (under data/bench)")
    s.add_argument("--force", action="store_true")
    r = sub.add_parser("run", help="play Gary against the bot")
    r.add_argument("--gary", required=True, help="Gary's manifest (gt1dev, gp1dev, gz1dev+trunk, ...)")
    r.add_argument("--bot-dir", help="the bot's BWAPILauncher folder (default: GARY_BENCH_BOT_DIR)")
    r.add_argument("--bot-dll", default="bwapi-data/AI/Steamhammer.dll", help="the bot's module, under --bot-dir")
    r.add_argument("--bot-name", default="Steamhammer")
    r.add_argument("--bot-race", default="Z", choices=["T", "Z", "P"])
    r.add_argument("--map", default="Fighting Spirit 1.4", help="a ladder map's name (data/maps/ladder)")
    r.add_argument("--games", type=int, default=1)
    r.add_argument("--minutes", type=float, default=20)
    r.add_argument("--first", type=int, default=1,
                   help="the first game's number (its seed: Gary's dice, the game's and the bot's unless --unseeded)")
    r.add_argument("--unseeded", action="store_true",
                   help="the game's random state (spawns) and the bot's dice from the clocks, as a real game's")
    r.add_argument("--bot-opening", help="pin the bot's opening (a name of its configuration's book) for these games")
    r.add_argument("--bot-config", default="bwapi-data/AI/Steamhammer_6.2.4.json",
                   help="the bot's configuration file, under --bot-dir (for --bot-opening)")
    r.add_argument("--port", type=int, default=6112, help="the bot listens here, Gary on the next port")
    r.add_argument("--style", help="Gary's build style over its manifest's choice")
    r.add_argument("--out", required=True)
    r.add_argument("--verbose", action="store_true")
    from eval import priority
    priority.add_argument(r)
    b = sub.add_parser("bot-dir", help="assemble the bot's BWAPILauncher folder from the builds (outside git)")
    b.add_argument("--out", required=True)
    b.add_argument("--bwapi-bin", default=str(REPO / "external" / "bench" / "build-bwapi" / "bin"))
    b.add_argument("--bot-dll", default=str(REPO / "external" / "bench" / "build-sh" / "Steamhammer.dll"))
    b.add_argument("--config", nargs="*", default=None,
                   help="the bot's configuration files (default: Steamhammer's JSON from its binary release)")
    q = sub.add_parser("summary")
    q.add_argument("out")
    args = ap.parse_args()
    if args.cmd == "setup":
        print(json.dumps(setup(args.force)))
    elif args.cmd == "bot-dir":
        configs = args.config if args.config is not None else             [str(p) for p in (REPO / "external" / "bench" / "steamhammer_bin").glob("Steamhammer_*.json")]
        print(assemble(Path(args.out), Path(args.bwapi_bin), Path(args.bot_dll), [Path(c) for c in configs]))
    elif args.cmd == "summary":
        print(json.dumps(summarize(Path(args.out)), indent=1))
    else:
        from eval import priority
        priority.apply(args.priority)
        bot = bot_dir(args.bot_dir)
        out = Path(args.out)
        for k in range(args.first, args.first + args.games):
            gid = f"{Path(args.out).name}_{args.gary.replace('+', '-')}_vs_{args.bot_name}{args.bot_race}_{k}"
            res = play_one(args.gary, bot, args.bot_race, args.map, args.minutes, out, gid, k, args.port,
                           args.bot_dll, args.bot_name, args.style, args.verbose, seeded=not args.unseeded,
                           opening=args.bot_opening, bot_config=args.bot_config)
            print(json.dumps({x: res.get(x) for x in ("game", "result", "minutes", "ended", "bot_opening", "error")}),
                  flush=True)
        print(json.dumps(summarize(out), indent=1))


if __name__ == "__main__":
    main()
