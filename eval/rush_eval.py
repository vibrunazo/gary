"""The early rush inputs' offline evaluation, with 0 new games (Task 40b-1, docs/EARLY_DEFENSE_AUDIT.md §5).

Four models a race, scored on the same rows:
  deployed  the dev manifest's macro model (gt1dev T_all_v2all, gp1dev P_all_v2coming10, gz1dev Z_all_v2all)
  control   its exact recipe on the games with the rush inputs' file (train/macro.py --rush-games): {R}_all_rushctl
  rush      the same plus the rush inputs (train/macro.py --rush): {R}_all_rush
  rush0     the rush model with its rush inputs zeroed (the ablation: what the inputs alone move)

  heldout    the held-out pro games: every row (train/macro.py evaluate), and the rush subset: the modern held-out
             games where the opponent rushed (eval/early_defense_audit.py rush_class on the attacker's build order), the
             defender's rows from 1:30 to 5:00; top-1/top-3 and the mean odds of each kind of choice (static defense,
             early fighters, a town hall, a worker) against how often the pros chose it there; mirrors apart
  forensics  Gary's early losses (runs/t40a, eval/early_defense_audit.py gary): each replay re-simulated (the macro
             arrays, as the training data) and re-played (the rush inputs, ingest/rush_dataset.py signals_for), the
             rows at the records' macro decisions from 30 s before the doorstep to 90 s after; each model's odds there
  pros       the labels: what the pros chose next from 1:30 to 5:00 with a rush input firing and without
  records    Gary's own records in the same window: the dice decoder's draws against the model's top choice, who
             decided, and gz1dev's posture alarm turned on and off before 10:00

Task 40b-1b (docs/EARLY_DEFENSE_AUDIT.md §7), the same 0 games:
  stale      the losses' economy commitments (expand, tech, gas) decided before the threat gate opened and placed after
             it: who decided, and what the deployed and rush models give the same choice re-asked at the gate's onset
  sharpen    the dice decoder's first pick at dice_t 1, .5, .25 and the favorite: the losses' records (in-game odds), the
             forensics rows, and normal league games (how often the gate opens there, by 5:00 and from 1:30 to 10:00)
  posture    gz1dev's ZergPosture alarm: the models' odds where the alarm decided (early losses), and in the 5:00-9:00
             ZvT and ZvP pushes, the alarm on against off (records, and a re-simulated sample with both models)

    python -m eval.rush_eval --out runs/t40b/heldout_T.json heldout --race T
    python -m eval.rush_eval --out runs/t40b/forensics.json forensics
    python -m eval.rush_eval --out runs/t40b/records.json records
    python -m eval.rush_eval --out runs/t40b/pros.json pros
    python -m eval.rush_eval --out runs/t40b/stale.json stale
    python -m eval.rush_eval --out runs/t40b/sharpen.json sharpen --workers 4
    python -m eval.rush_eval --out runs/t40b/posture.json posture --sample 16
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import monitor, priority  # noqa: E402
from eval.early_defense_audit import FIGHTERS, category, rush_class  # noqa: E402

DEPLOYED = {"T": "T_all_v2all", "P": "P_all_v2coming10", "Z": "Z_all_v2all"}
MATCHUPS = ("TvZ", "ZvZ", "TvT", "PvT", "PvZ", "PvP")
WINDOW = (90, 300)                       # the rush subset's rows: 1:30 to 5:00
DOOR_WINDOW = (-30, 90)                  # forensics: around the doorstep (eval/early_defense_audit.py WINDOW_S)
STATIC = {"Bunker", "Photon Cannon", "Creep Colony", "Sunken Colony"}
HALL_NAMES = {"expand", "Command Center", "Nexus", "Hatchery"}
WORKERS = {"SCV", "Probe", "Drone"}
GAMES = [REPO / "runs" / "t40a" / "gary.json", REPO / "runs" / "t40a" / "gary_bench.json"]
CACHE = REPO / "runs" / "t40b" / "forensics_cache"


def models(race: str) -> dict:
    from gary.policy.macro import MacroModel
    root = REPO / "runs" / "macro_exp"
    out = {"deployed": MacroModel.load(root / DEPLOYED[race] / "model.pt")}
    for name, run in (("control", f"{race}_all_rushctl"), ("rush", f"{race}_all_rush")):
        p = root / run / "model.pt"
        if p.exists():
            out[name] = MacroModel.load(p)
    if "rush" in out:
        out["rush0"] = out["rush"]
    return out


def names_of(spec) -> list[str]:
    """Each decision class's name (gary/agent/macro.py describe: the records' words)."""
    from gary.agent.macro import describe
    from gary.race import Race
    race = Race.of(spec.race)
    return ["other" if a < 0 else describe(race, a, u) for a, u in spec.decisions]


def groups_of(spec) -> dict[str, np.ndarray]:
    """Masks over the classes: static defense (a Forge with the Protoss' too, as their cannons' prerequisite), early
    fighters, a town hall, a worker."""
    n = names_of(spec)
    static = STATIC | ({"Forge"} if spec.race == "P" else set())
    return {"static": np.array([x in static for x in n]), "fighters": np.array([x in FIGHTERS[spec.race] for x in n]),
            "hall": np.array([x in HALL_NAMES for x in n]), "worker": np.array([x in WORKERS for x in n])}


def odds(model, x: np.ndarray, zero: bool = False) -> np.ndarray:
    from gary.policy.rush import K
    x = np.asarray(x, np.float32)
    if zero:
        x = x.copy()
        x[:, model.spec.size - K:] = 0
    out = []
    for s in range(0, len(x), 16384):
        out.append(model.probs(x[s:s + 16384])[0])
    return np.concatenate(out) if out else np.zeros((0, len(model.spec.decisions)), np.float32)


# --- held-out pro games ---------------------------------------------------------------------------------------------

def _jobs(race: str) -> tuple[list, dict]:
    """The held-out jobs of the race with a rush inputs' file (train/macro.py main's jobs) and each one's style."""
    import train.macro as tm
    from train.select import GameFilter
    tm.STYLE_VERSION = "v2"
    keep = GameFilter()
    jobs = []
    for m in (m for m in MATCHUPS if race in m):
        for p, i, s, h in tm.player_games(m, race, keep):
            if h and tm.has_rush(p):
                jobs.append((p, i, s, h, 1.0, *tm.game_meta(keep.rows, p), m))
    modern = {sha for sha, r in keep.rows.items() if r.get("version") == "1.21+"}
    return jobs, modern


def _subset(race: str, jobs: list, data: Path) -> list[tuple]:
    """(job, rush class, attacker race) for each held-out modern defender of this race whose opponent rushed."""
    import re
    from inventory import data_root
    by_path = {(Path(j[0]).stem, j[1]): j for j in jobs}
    names = {}
    with open(data_root() / "interim" / "macro" / "v1" / "index.jsonl", encoding="utf-8") as f:
        for r in map(json.loads, f):
            if r.get("ok") and int(r["sha1"][:8], 16) % 10 == 0:
                names[r["sha1"]] = [p["name"] for p in r["players"]]
    sha_re = re.compile(r'"sha1": "([0-9a-f]{8})')
    games = defaultdict(list)
    with open(data, encoding="utf-8") as f:
        for line in f:
            m = sha_re.search(line, 0, 80)
            if not m or int(m.group(1), 16) % 10 != 0:
                continue
            r = json.loads(line)
            if not (r.get("source") == "cwal" or "cwal" in str(r.get("rel_path"))):
                continue
            games[r["sha1"]].append(r)
    out = []
    for sha, ps in games.items():
        if len(ps) != 2 or sha not in names:
            continue
        for d, a in ((ps[0], ps[1]), (ps[1], ps[0])):
            if d["race"] != race:
                continue
            cls = rush_class(a["items"], a["race"], d["items"], d["race"])
            if cls == "macro":
                continue
            idx = [k for k, n in enumerate(names[sha]) if n == d["player"]]
            if len(idx) != 1 or (sha, idx[0]) not in by_path:
                continue
            out.append((by_path[(sha, idx[0])], cls, a["race"]))
    return out


def _window_rows(job: tuple) -> np.ndarray:
    """Which of train/macro.py samples' rows for the job fall in WINDOW (the same ts)."""
    from train.macro import STRIDE
    d = np.load(job[0])
    frames, c = d["frames"], d["cmds"]
    c = c[c[:, 1] == job[1]]
    if not len(c):
        return np.zeros(0, bool)
    ts = np.arange(0, len(frames), STRIDE // 24)
    ts = ts[np.searchsorted(c[:, 0], frames[ts], side="right") < len(c)]
    s = frames[ts] / 24
    return (s >= WINDOW[0]) & (s <= WINDOW[1])


def _score(probs: np.ndarray, y: np.ndarray, spec) -> dict:
    if not len(y):
        return {"rows": 0}
    top = np.argsort(-probs, 1)[:, :3]
    g = groups_of(spec)
    out = {"rows": int(len(y)), "top1": round(float((top[:, 0] == y).mean()), 4),
           "top3": round(float((top == y[:, None]).any(1).mean()), 4)}
    for k, mask in g.items():
        out[f"p_{k}"] = round(float(probs[:, mask].sum(1).mean()), 4)
        out[f"pro_{k}"] = round(float(mask[y].mean()), 4)
        out[f"top1_{k}"] = round(float(mask[top[:, 0]].mean()), 4)
    return out


def heldout(race: str, out: Path, workers: int, data: Path) -> dict:
    import train.macro as tm
    jobs, modern = _jobs(race)
    ms = models(race)
    print(f"{race}: {len(jobs)} held-out player-games with the rush inputs; models {list(ms)}", flush=True)
    sub = _subset(race, jobs, data)
    print(f"rush subset: {len(sub)} defender-games {dict(Counter((c, a) for _, c, a in sub))}", flush=True)
    res = {"race": race, "player_games": len(jobs), "subset_games": len(sub),
           "subset_classes": {f"{c} by {a}": n for (c, a), n in Counter((c, a) for _, c, a in sub).items()},
           "overall": {}, "overall_modern": {}, "subset": {}, "subset_mirror": {}}
    win = {id(j): _window_rows(j) for j, _, _ in sub}
    for name, m in ms.items():
        d = tm.load_split(jobs, m.spec, workers)["test"]
        zero = name == "rush0"
        if zero:
            from gary.policy.rush import K
            d = (d[0].copy(), *d[1:])
            d[0][:, m.spec.size - K:] = 0
        net = m.net
        res["overall"][name] = tm.evaluate(net, d, m.spec, np.zeros(31, np.int64), "cpu")
        res["overall_modern"][name] = tm.evaluate(net, tuple(a[d[5]] for a in d), m.spec, np.zeros(31, np.int64), "cpu")
        print(f"  {name}: overall {res['overall'][name]['top1']} / {res['overall'][name]['top3']}", flush=True)
        for key, pick in (("subset", lambda a: a != race), ("subset_mirror", lambda a: a == race)):
            xs, ys = [], []
            for j, cls, a in sub:
                if not pick(a):
                    continue
                x, y = tm.samples((j, m.spec.to_dict()))[:2]
                w = win[id(j)]
                if len(w) != len(y):
                    continue
                xs.append(x[w])
                ys.append(y[w].astype(np.int64))
            if not xs:
                res[key][name] = {"rows": 0}
                continue
            x, y = np.concatenate(xs), np.concatenate(ys)
            res[key][name] = _score(odds(m, x, zero), y, m.spec)
            print(f"  {name} {key}: {res[key][name]}", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


# --- Gary's early losses --------------------------------------------------------------------------------------------

def early_losses() -> list[dict]:
    seen, out = set(), []
    for p in GAMES:
        for g in json.loads(p.read_text(encoding="utf-8")):
            if g.get("early_loss") and g["replay"] not in seen:
                seen.add(g["replay"])
                out.append(g)
    return out


def _replay(g: dict) -> Path:
    p = Path(g["replay"].replace("\\", "/"))
    return p if p.is_absolute() else REPO / p


def _records(g: dict) -> list[dict]:
    rec = _replay(g).with_suffix(".records.jsonl")
    rows = []
    for line in open(rec, encoding="utf-8"):
        r = json.loads(line)
        if r.get("side") == g["race"] and "f" in r:
            rows.append(r)
    return rows


def _cache(g: dict) -> Path:
    """A game's re-simulation file. The league rounds name a replay by its manifest and seed alone, one folder a map:
    keyed by source and stem only, a round's games on 5 maps shared the first one's file (9 of Task 40b-1's 22 Terran
    losses, fixed in Task 40b-1b)."""
    stem = _replay(g).stem
    mp = "".join(ch if ch.isalnum() else "_" for ch in g.get("map", ""))
    return CACHE / f"{g['source']}_{mp}_{stem}.npz"


def resim(rep: Path, race: str, cache: Path) -> tuple[dict, int, np.ndarray]:
    """A Gary replay re-simulated (the macro arrays, as the training data) and re-played (the race's player's rush
    inputs at each of its frames), cached: (arrays, the player's index, inputs). Not for mirrors (the player by race)."""
    from gary.env import Game
    from ingest.rush_dataset import signals_for
    from macro_dataset import RACES, game_arrays, run_resim
    if cache.exists():
        z = np.load(cache)
        return {k: z[k] for k in ("frames", "eco", "units", "seen", "cmds")}, int(z["i"]), z["sig"]
    lines = run_resim(str(rep.resolve()))
    d = game_arrays(lines)
    header = next(r for r in lines if r["type"] == "header")
    races = {p["slot"]: RACES.get(p["race"]) for p in header["players"]}
    i = next(k for k, s in enumerate(d["slots"]) if races.get(s) == race)
    slot = d["slots"][i]
    game = Game.scenario(str(rep.resolve()))
    try:
        sig_all = signals_for(game, [slot], d["frames"])[:, 0].astype(np.float16)
    finally:
        game.close()
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, i=i, slot=slot, sig=sig_all, **{k: d[k] for k in ("frames", "eco", "units", "seen", "cmds")})
    return d, i, sig_all


def _game(g: dict, ms: dict) -> dict:
    """One early loss: each model's odds at the records' macro decisions around the doorstep."""
    from gary.policy.rush import NAMES
    from train.macro import encode_rows
    rep = _replay(g)
    rows = _records(g)
    style = next((r["choice"] for r in rows if r["kind"] == "decision" and r.get("layer") == "style"), None)
    door = (g.get("records") or {}).get("door_s")
    if door is None:
        return {"error": "no doorstep"}
    lo, hi = (door + DOOR_WINDOW[0]) * 24, (door + DOOR_WINDOW[1]) * 24
    dec = [r for r in rows if r["kind"] == "decision" and r.get("layer") == "macro" and lo <= r["f"] <= hi]
    if not dec:
        return {"error": "no macro decision in the window"}
    d, i, sig_all = resim(rep, g["race"], _cache(g))           # (the re-simulation and re-play: once a game)
    frames = d["frames"]
    ts = np.array([max(int(np.searchsorted(frames, r["f"], side="right")) - 1, 0) for r in dec])
    sig = sig_all[ts].astype(np.float32)
    side = (REPO / "data" / "maps" / "ladder" / f"{g['map']}.maphash")
    map_hash = side.read_text().strip() if side.exists() else None
    matchup = next(m for m in MATCHUPS if {m[0], m[2]} == {g["race"], g["opp_race"]})   # (the data's names: TvZ, PvT)
    out = {"source": g["source"], "map": g["map"], "class": g["class"], "door_s": round(door, 1), "style": style,
           "map_hash_known": bool(map_hash), "decisions": len(dec), "f": [r["f"] for r in dec],
           "chosen": [r.get("choice") for r in dec], "by": [r.get("by") for r in dec],
           "recorded_top": [r["top"][0][0] if r.get("top") else None for r in dec],
           "signals": {n: sig[:, k].round(3).tolist() for k, n in enumerate(NAMES)}, "models": {}}
    for name, m in ms.items():
        x, _ = encode_rows(d, i, m.spec, ts, style, map_hash, None, matchup,
                           rush=sig if m.spec.rush else None)
        p = odds(m, x, name == "rush0")
        names = names_of(m.spec)
        out["models"][name] = {"top": [names[k] for k in p.argmax(1)],
                               "p": {n: p[:, [k for k, x in enumerate(names) if x == n]].sum(1).round(4).tolist()
                                     for n in sorted(set(names)) if p[:, [k for k, x in enumerate(names) if x == n]].max() >= 0.01}}
    return out


def forensics(out: Path, only: int | None) -> dict:
    G = early_losses()
    if only:
        G = G[:only]
    print(f"{len(G)} early losses (distinct replays) {dict(Counter((g['race'], g['class']) for g in G))}", flush=True)
    by_race = {r: models(r) for r in sorted({g["race"] for g in G})}
    res = []
    for g in monitor.track(G, len(G), "games"):
        try:
            r = _game(g, by_race[g["race"]])
        except Exception as e:  # noqa: BLE001 - counted
            r = {"error": f"{type(e).__name__}: {e}"}
        r.update({"race": g["race"], "opp_race": g["opp_race"], "replay": Path(g["replay"]).name, "gary": g["gary"]})
        res.append(r)
        print(f"  {g['race']} {g['source']} {g['map']} {g['class']}: {r.get('error') or str(r['decisions']) + ' decisions'}",
              flush=True)
    summary = summarize(res)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"games": res, "summary": summary}, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return summary


def _sum(p: dict, names: set, n: int) -> np.ndarray:
    return np.sum([np.asarray(p[k]) for k in names if k in p], axis=0) if any(k in p for k in names) else np.zeros(n)


def summarize(res: list[dict]) -> dict:
    """Per race and model, over the window's decisions (T all of them; P after the enemy's production was seen; Z after
    a proxy or static defense near was seen): the share whose top choice is each kind, and the mean odds."""
    want = {"T": {"SCV": {"SCV"}, "Marine+Bunker": {"Marine", "Bunker"}, "Barracks": {"Barracks"},
                  "hall": {"Command Center", "expand"}},
            "P": {"Gateway+Zealot+Forge+Cannon": {"Gateway", "Zealot", "Forge", "Photon Cannon"},
                  "Nexus": {"Nexus", "expand"}, "Probe": {"Probe"}},
            "Z": {"Sunken+Creep": {"Sunken Colony", "Creep Colony"}, "Zergling": {"Zergling"}, "Drone": {"Drone"},
                  "Hatchery": {"Hatchery", "expand"}}}
    from gary.policy.rush import NAMES
    out = {}
    for race in sorted({r["race"] for r in res}):
        rows = [r for r in res if r["race"] == race and "models" in r]
        agg: dict = {"games": len(rows), "errors": sum(1 for r in res if r["race"] == race and "models" not in r)}
        for name in (rows[0]["models"] if rows else {}):
            tops, ps, n = Counter(), defaultdict(list), 0
            for r in rows:
                sig = r["signals"]
                k = len(r["f"])
                if race == "T":
                    sel = np.ones(k, bool)
                elif race == "P":
                    sel = (np.asarray(sig["prod_seen"]) > 0) | (np.asarray(sig["prod_done"]) > 0)
                else:
                    sel = (np.asarray(sig["proxy"]) > 0) | (np.asarray(sig["static_near"]) > 0)
                m = r["models"][name]
                n += int(sel.sum())
                for t, s in zip(m["top"], sel):
                    if s:
                        tops[t] += 1
                for label, names in want[race].items():
                    ps[label].extend(_sum(m["p"], names, k)[sel].tolist())
            agg[name] = {"rows": n, "top1": dict(tops.most_common(6)),
                         "p": {lab: round(float(np.mean(v)), 3) if v else None for lab, v in ps.items()}}
        if rows:
            agree = [t == rt for r in rows for t, rt in zip(r["models"]["deployed"]["top"], r["recorded_top"]) if rt]
            agg["deployed_matches_records_top1"] = round(float(np.mean(agree)), 3) if agree else None
            agg["rows_with_signal"] = {n: int(sum((np.asarray(r["signals"][n]) > 0).sum() for r in rows)) for n in NAMES}
        out[race] = agg
    return out


# --- Gary's records -------------------------------------------------------------------------------------------------

def records(out: Path) -> dict:
    G = early_losses()
    res: dict = {}
    for race in ("T", "P", "Z"):
        gs = [g for g in G if g["race"] == race]
        by, dice, n, off, crisis_off = Counter(), Counter(), 0, 0, 0
        for g in gs:
            door = (g.get("records") or {}).get("door_s")
            if door is None:
                continue
            lo, hi = (door + DOOR_WINDOW[0]) * 24, (door + DOOR_WINDOW[1]) * 24
            for r in _records(g):
                if r["kind"] != "decision" or r.get("layer") != "macro" or not lo <= r["f"] <= hi:
                    continue
                n += 1
                by[str(r.get("by"))[:40]] += 1
                top = r["top"][0][0] if r.get("top") else None
                if r.get("by") == "dice" and top and r.get("choice") != top:
                    off += 1
                    dice[f"{category(top)} -> {category(r.get('choice'))}"] += 1
                    if category(top) in ("army", "static") and category(r.get("choice")) in ("worker", "expand", "supply"):
                        crisis_off += 1
        res[race] = {"games": len(gs), "decisions": n, "by": dict(by.most_common(8)), "dice_off_top": off,
                     "dice_fighter_or_static_top_but_eco_rolled": crisis_off, "dice_moves": dict(dice.most_common(10))}
    # gz1dev's posture alarm: every Zerg game of the rounds and benches read in Task 40a, before 10:00
    flaps, games, alarms = [], 0, 0
    seen = set()
    for p in GAMES:
        for g in json.loads(p.read_text(encoding="utf-8")):
            if g["race"] != "Z" or g["replay"] in seen or not _replay(g).with_suffix(".records.jsonl").exists():
                continue
            seen.add(g["replay"])
            games += 1
            on = [r for r in _records(g) if r["kind"] == "decision" and r.get("layer") == "posture" and r["f"] <= 600 * 24]
            if on:
                alarms += 1
            t = [r.get("choice") for r in on]
            flaps.append({"replay": Path(g["replay"]).name, "early_loss": g.get("early_loss"), "class": g.get("class"),
                          "on": t.count("alarm on"), "off": t.count("alarm off"),
                          "first_s": round(on[0]["f"] / 24) if on else None,
                          "on_s": round(sum(_alarm_time(on)) / 24) if on else 0})
    res["Z_posture"] = {"games": games, "with_alarm": alarms,
                        "toggles": Counter(f"{f['on']} on / {f['off']} off" for f in flaps).most_common(8),
                        "early_losses": [f for f in flaps if f["early_loss"]]}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return res


def _alarm_time(rows: list[dict]) -> list[int]:
    """Frames spent with the alarm on, to 10:00."""
    out, since = [], None
    for r in rows:
        if r.get("choice") == "alarm on" and since is None:
            since = r["f"]
        elif r.get("choice") == "alarm off" and since is not None:
            out.append(r["f"] - since)
            since = None
    if since is not None:
        out.append(600 * 24 - since)
    return out


# --- Task 40b-1b: stale goals across the threat ----------------------------------------------------------------------

HALL_OF = {"T": "Command Center", "P": "Nexus", "Z": "Hatchery"}
COMMIT = ("expand", "tech", "gas", "other")          # the decisions no rush answers (eval/early_defense_audit.py category)


def _signals(g: dict) -> tuple[np.ndarray, np.ndarray]:
    """A loss's rush inputs at every re-simulated frame (its forensics cache)."""
    z = np.load(_cache(g))
    return z["frames"], z["sig"].astype(np.float32)


def gate(sig: np.ndarray, pool: bool = False) -> np.ndarray:
    """The threat gate on rush-input rows: enemy fighters at the door, a proxy or static defense near (pool: or the
    enemy's production seen finished while one enemy hall is all that was seen)."""
    from gary.policy.rush import NAMES
    ix = {n: NAMES.index(n) for n in NAMES}
    on = (sig[:, ix["door_supply"]] > 0) | (sig[:, ix["proxy"]] > 0) | (sig[:, ix["static_near"]] > 0)
    if pool:
        on |= (sig[:, ix["prod_done"]] > 0) & (sig[:, ix["halls_seen"]] < 0.5)
    return on


def _onset(frames: np.ndarray, sig: np.ndarray, pool: bool = False) -> int | None:
    on = np.flatnonzero(gate(sig, pool) & (frames <= 600 * 24))
    return int(frames[on[0]]) if len(on) else None


_MODELS: dict = {}


def _reask(g: dict, rows: list[dict], f: int, choices: set) -> dict:
    """The deployed and rush models' odds at frame f (the cached re-simulation): of the stale choices, and by kind."""
    from train.macro import encode_rows
    race = g["race"]
    if race not in _MODELS:
        _MODELS[race] = {k: v for k, v in models(race).items() if k in ("deployed", "rush")}
    z = np.load(_cache(g))
    d = {k: z[k] for k in ("frames", "eco", "units", "seen", "cmds")}
    i, sig_all = int(z["i"]), z["sig"]
    ts = np.array([max(int(np.searchsorted(d["frames"], f, side="right")) - 1, 0)])
    style = next((r["choice"] for r in rows if r["kind"] == "decision" and r.get("layer") == "style"), None)
    side = REPO / "data" / "maps" / "ladder" / f"{g['map']}.maphash"
    map_hash = side.read_text().strip() if side.exists() else None
    matchup = next(m for m in MATCHUPS if {m[0], m[2]} == {race, g["opp_race"]})
    out = {}
    for name, m in _MODELS[race].items():
        x, _ = encode_rows(d, i, m.spec, ts, style, map_hash, None, matchup,
                           rush=sig_all[ts].astype(np.float32) if m.spec.rush else None)
        p = odds(m, x)[0]
        names = names_of(m.spec)
        want = {HALL_OF[race] if c == "expand" else c for c in choices} | ({"expand"} if "expand" in choices else set())
        sh = dict.fromkeys(CLASSES, 0.0)
        for n, v in zip(names, p):
            sh[kind(race, n)] += float(v)
        out[name] = {"p_stale": round(float(sum(v for n, v in zip(names, p) if n in want)), 3),
                     "top": names[int(np.argmax(p))], "kinds": {c: round(v, 3) for c, v in sh.items()}}
    return out


def stale(out: Path) -> dict:
    """Each loss's commitments (a hall, tech, gas: what no rush answers) decided before the threat gate first fired and
    carried out (the builder's "place") after it: never re-asked. The decoder is silent while a goal waits for its
    money (no query until it is handed to a builder), and a builder walking to place it (the executor's parked) is
    never recalled."""
    res = []
    for g in early_losses():
        try:
            frames, sig = _signals(g)
        except FileNotFoundError:
            res.append({"replay": Path(g["replay"]).name, "error": "no forensics cache"})
            continue
        rows = _records(g)
        onset = {k: _onset(frames, sig, k == "pool") for k in ("door", "pool")}
        dec = [r for r in rows if r["kind"] == "decision" and r.get("layer") == "macro" and r["f"] <= 360 * 24]
        orders = [r for r in rows if r["kind"] == "order" and str(r.get("what", "")).startswith("place ")
                  and r.get("fate") == "sent"]
        items = []
        for j, d in enumerate(dec):
            c = d.get("choice")
            if category(c) not in COMMIT:
                continue
            want = HALL_OF[g["race"]] if c == "expand" else c
            placed = next((o["f"] for o in orders if o["f"] >= d["f"] and o["what"].startswith(f"place {want}")), None)
            nxt = next((e["f"] for e in dec[j + 1:]), None)
            items.append({"choice": c, "by": d.get("by"), "p": d.get("p"),
                          "top": d["top"][0][0] if d.get("top") else None, "t": round(d["f"] / 24, 1),
                          "placed": round(placed / 24, 1) if placed else None,
                          "next_query": round(nxt / 24, 1) if nxt else None})
        out_g = {"replay": Path(g["replay"]).name, "race": g["race"], "opp": g["opp_race"], "class": g["class"],
                 "map": g["map"], "door_s": round((g.get("records") or {}).get("door_s") or 0, 1),
                 "onset_s": {k: (round(v / 24, 1) if v is not None else None) for k, v in onset.items()},
                 "stale": {}}
        for k, v in onset.items():
            if v is None:
                continue
            t0 = v / 24
            out_g["stale"][k] = [i for i in items if i["t"] < t0 and i["placed"] and i["placed"] >= t0]
            out_g.setdefault("silent", {})[k] = [i for i in items if i["t"] < t0 and i["next_query"]
                                                 and i["next_query"] > t0]
            if out_g["stale"][k]:                       # re-asked at the gate's first firing: each model's odds there
                out_g.setdefault("reask", {})[k] = _reask(g, rows, v, {i["choice"] for i in out_g["stale"][k]})
        res.append(out_g)
    summary = {}
    for race in "TPZ":
        gs = [r for r in res if r.get("race") == race and "error" not in r]
        summary[race] = {"games": len(gs)}
        for k in ("door", "pool"):
            hit = [r for r in gs if r["stale"].get(k)]
            summary[race][k] = {"games_with_onset": sum(1 for r in gs if r["onset_s"][k] is not None),
                                "games_with_stale_commitment": len(hit),
                                "stale": Counter(i["choice"] for r in hit for i in r["stale"][k]).most_common(),
                                "by": Counter(str(i["by"])[:30] for r in hit for i in r["stale"][k]).most_common(),
                                "decoder_silent_at_onset": sum(1 for r in gs if r.get("silent", {}).get(k))}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"games": res, "summary": summary}, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return summary


# --- Task 40b-1b: the threat-gated sharpening, offline ----------------------------------------------------------------

TEMPS = (1.0, 0.5, 0.25, 0.0)                         # dice_t; 0 the favorite
CLASSES = ("worker", "fighter", "static", "hall", "supply", "other")
ECO = ("worker", "hall", "supply")
NORMAL = {"GT331a": 12, "GP331a": 12, "ZB337g": 8, "TT246a": 8, "PP235a": 8, "ZZ168b": 8}   # rounds: games sampled
NORMAL_CACHE = REPO / "runs" / "t40b" / "normal_cache"
DICE_FLOOR = 0.01                                     # gary/agent/macro.py DICE_FLOOR


def kind(race: str, name: str | None) -> str:
    c = category(name)
    if c == "worker":
        return "worker"
    if c == "army" or (name or "").split(" (")[0] in FIGHTERS[race]:
        return "fighter"
    if c == "static":
        return "static"
    if c == "expand":
        return "hall"
    if c == "supply":
        return "supply"
    return "other"


def first_draw(p: np.ndarray, t: float) -> np.ndarray:
    """The dice decoder's first pick (gary/agent/macro.py _learned: a weighted shuffle of the odds at DICE_FLOOR or
    more, raised to 1/t): its distribution is the weights normalized; t 0 the favorite."""
    p = np.asarray(p, np.float64)
    keep = p >= DICE_FLOOR
    if t == 0.0:
        out = np.zeros_like(p)
        out[int(np.argmax(p))] = 1.0
        return out
    w = np.where(keep, p, 0.0) ** (1.0 / t)
    return w / w.sum() if w.sum() > 0 else w


def _shares(race: str, names: list[str], p: np.ndarray, t: float) -> dict:
    d = first_draw(p, t)
    out = dict.fromkeys(CLASSES, 0.0)
    for n, x in zip(names, d):
        out[kind(race, n)] += float(x)
    return out


def _sig_at(frames: np.ndarray, sig: np.ndarray, f: int) -> np.ndarray:
    return sig[max(int(np.searchsorted(frames, f, side="right")) - 1, 0)]


def _records_part(G: list[dict]) -> dict:
    """Gary's own draws (the records' odds: the deployed model in the game, its top 5) in the doorstep window: the
    first pick's kind at each temperature, on every row and on the gate's rows only, and the crisis mis-rolls (a
    fighter or static defense the favorite, a worker, hall or supply drawn) expected."""
    out = {}
    for race in "TPZ":
        acc = {v: {t: dict.fromkeys(CLASSES, 0.0) for t in TEMPS} for v in ("all", "gated")}
        mis = {v: dict.fromkeys(TEMPS, 0.0) for v in ("all", "door", "pool")}
        n = Counter()
        realized = 0
        for g in (g for g in G if g["race"] == race):
            door = (g.get("records") or {}).get("door_s")
            if door is None:
                continue
            frames, sig = _signals(g)
            lo, hi = (door + DOOR_WINDOW[0]) * 24, (door + DOOR_WINDOW[1]) * 24
            for r in _records(g):
                if r["kind"] != "decision" or r.get("layer") != "macro" or not lo <= r["f"] <= hi or \
                        r.get("by") != "dice" or not r.get("top"):
                    continue
                names = [x[0] for x in r["top"]]
                p = np.array([x[1] for x in r["top"]])
                s = _sig_at(frames, sig, r["f"])[None]
                on = {"door": bool(gate(s)[0]), "pool": bool(gate(s, True)[0])}
                n["rows"] += 1
                n["gated"] += on["door"]
                crisis = kind(race, names[0]) in ("fighter", "static")
                if crisis and kind(race, r.get("choice")) in ECO:
                    realized += 1
                for t in TEMPS:
                    sh = _shares(race, names, p, t)
                    for c in CLASSES:
                        acc["all"][t][c] += sh[c]
                        if on["door"]:
                            acc["gated"][t][c] += sh[c]
                    if crisis:
                        eco = sum(sh[c] for c in ECO)
                        eco1 = sum(_shares(race, names, p, 1.0)[c] for c in ECO)
                        mis["all"][t] += eco
                        for k in ("door", "pool"):
                            mis[k][t] += eco if on[k] else eco1
        out[race] = {"rows": n["rows"], "gated_rows": n["gated"], "crisis_misrolls_realized": realized,
                     "crisis_misrolls_expected": {v: {str(t): round(x, 1) for t, x in m.items()} for v, m in mis.items()},
                     "first_pick": {v: {str(t): {c: round(x / max(n["rows" if v == "all" else "gated"], 1), 3)
                                                 for c, x in sh.items()} for t, sh in a.items()} for v, a in acc.items()}}
    return out


def _forensics_part() -> dict:
    """The re-encoded rows (forensics.json: deployed and rush, their odds by name at 1% or more), the gate's rows: the
    first pick's kind at each temperature."""
    res = json.loads((REPO / "runs" / "t40b" / "forensics.json").read_text(encoding="utf-8"))["games"]
    out = {}
    for race in "TPZ":
        rows = [r for r in res if r["race"] == race and "models" in r]
        out[race] = {}
        for m in ("deployed", "rush"):
            acc = {t: dict.fromkeys(CLASSES, 0.0) for t in TEMPS}
            top = {t: Counter() for t in TEMPS}
            n = 0
            for r in rows:
                sig = np.stack([np.asarray(r["signals"][k], np.float32) for k in r["signals"]], 1)
                on = gate(sig)
                ps = r["models"][m]["p"]
                names = list(ps)
                P = np.array([ps[k] for k in names]).T          # rows x names
                for j in np.flatnonzero(on):
                    n += 1
                    for t in TEMPS:
                        sh = _shares(race, names, P[j], t)
                        for c in CLASSES:
                            acc[t][c] += sh[c]
            out[race][m] = {"gated_rows": n, **{str(t): {c: round(x / max(n, 1), 3) for c, x in acc[t].items()}
                                                for t in TEMPS}}
    return out


def _normal_games() -> list[tuple[str, Path]]:
    out = []
    for rnd, k in NORMAL.items():
        recs = sorted((REPO / "runs" / "league" / rnd).glob("*/*.records.jsonl"))
        by_map: dict = defaultdict(list)
        for p in recs:
            by_map[p.parent.name].append(p)
        pick = []
        while len(pick) < k and any(by_map.values()):          # (round-robin over the maps)
            for m in sorted(by_map):
                if by_map[m] and len(pick) < k:
                    pick.append(by_map[m].pop(0))
        out += [(rnd, p) for p in pick]
    return out


def _normal_job(job: tuple) -> dict:
    """One normal game re-played to 10:00: both players' rush inputs every 2 s and at the records' decisions."""
    rnd, rec = job
    from gary.env import Game
    from gary.policy.rush import UNTIL
    from ingest.rush_dataset import HALLS, signals_for
    key = NORMAL_CACHE / f"{rnd}_{''.join(c if c.isalnum() else '_' for c in rec.parent.name)}_{rec.stem}.npz"
    if key.exists():
        return {"round": rnd, "cache": str(key)}
    rows = [json.loads(line) for line in open(rec, encoding="utf-8")]
    dec_f = sorted({r["f"] for r in rows if r.get("kind") == "decision" and r.get("layer") == "macro"
                    and r["f"] <= UNTIL})
    frames = np.array(sorted(set(range(0, UNTIL + 1, 48)) | set(dec_f)), np.int64)
    rep = rec.with_name(rec.name.replace(".records.jsonl", ".rep"))
    g = Game.scenario(str(rep))
    try:
        g.step(2)
        units = g.observe()["units"]
        halls = sorted({(u["owner"], u["type"]) for u in units if u["type"] in HALLS})
        slots = [s for s, _ in halls]
        races = ["T" if t == 106 else "P" if t == 154 else "Z" for _, t in halls]
        sig = signals_for(g, slots, frames)
    finally:
        g.close()
    NORMAL_CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(key, frames=frames, sig=sig.astype(np.float16), slots=np.array(slots), races=np.array(races))
    return {"round": rnd, "cache": str(key)}


def _normal_part(workers: int) -> dict:
    """Normal games (no early loss): how often the gate fires (the share of 1:30-10:00 on, of the records' macro
    decisions on, of games with it on by 5:00), what sharpening does to the gated decisions' first pick (the cost:
    the economy and one-offs drawn less), and the commitments it would re-ask (decided before the gate's first firing,
    placed after it)."""
    from concurrent.futures import ProcessPoolExecutor
    jobs = _normal_games()
    with ProcessPoolExecutor(workers) as pool:
        done = list(monitor.track(pool.map(_normal_job, jobs), len(jobs), "normal games"))
    stats: dict = defaultdict(lambda: {"games": 0, "fires_by_5": 0, "fires_by_5_pool": 0, "time_on": [], "time_on_pool": [],
                                       "decisions": 0, "gated": 0, "gated_pool": 0, "stale": 0, "stale_pool": 0,
                                       "first_pick_gated": {str(t): dict.fromkeys(CLASSES, 0.0) for t in TEMPS}})
    for (rnd, rec), d in zip(jobs, done):
        z = np.load(d["cache"])
        frames, sig, races = z["frames"], z["sig"].astype(np.float32), [str(x) for x in z["races"]]
        rows = [json.loads(line) for line in open(rec, encoding="utf-8")]
        mirror = races[0] == races[-1]
        for j, race in enumerate(races):
            s = sig[:, j]
            grid = (frames % 48 == 0) & (frames >= 90 * 24)
            key = f"{rnd} {race}" + (f" ({'AB'[j]})" if mirror else "")
            st = stats[key]
            st["games"] += 1
            st["time_on"].append(float(gate(s)[grid].mean()))
            st["time_on_pool"].append(float(gate(s, True)[grid].mean()))
            st["fires_by_5"] += bool(gate(s)[frames <= 300 * 24].any())
            st["fires_by_5_pool"] += bool(gate(s, True)[frames <= 300 * 24].any())
            if mirror:
                continue                                     # (a mirror's records: one side, its slot unknown)
            mine = [r for r in rows if r.get("side") == race]
            dec = [r for r in mine if r.get("kind") == "decision" and r.get("layer") == "macro" and r["f"] <= 600 * 24]
            places = [r for r in mine if r.get("kind") == "order" and str(r.get("what", "")).startswith("place ")
                      and r.get("fate") == "sent"]
            for pool_v in (False, True):
                on = np.flatnonzero(gate(s, pool_v) & (frames <= 600 * 24))
                if not len(on):
                    continue
                t0 = int(frames[on[0]])
                for r in dec:
                    if r["f"] < t0 and category(r.get("choice")) in COMMIT:
                        want = HALL_OF[race] if r.get("choice") == "expand" else r.get("choice")
                        pl = next((o["f"] for o in places if o["f"] >= r["f"] and o["what"].startswith(f"place {want}")),
                                  None)
                        if pl is not None and pl >= t0:
                            st["stale_pool" if pool_v else "stale"] += 1
            for r in dec:
                st["decisions"] += 1
                x = _sig_at(frames, s, r["f"])[None]
                st["gated_pool"] += bool(gate(x, True)[0])
                if not gate(x)[0]:
                    continue
                st["gated"] += 1
                if r.get("by") == "dice" and r.get("top"):
                    names = [q[0] for q in r["top"]]
                    p = np.array([q[1] for q in r["top"]])
                    for t in TEMPS:
                        for c, v in _shares(race, names, p, t).items():
                            st["first_pick_gated"][str(t)][c] += v
    out = {}
    for key, st in stats.items():
        o = {k: v for k, v in st.items() if k not in ("time_on", "time_on_pool", "first_pick_gated")}
        o["time_on"] = round(float(np.mean(st["time_on"])), 3)
        o["time_on_pool"] = round(float(np.mean(st["time_on_pool"])), 3)
        if st["decisions"]:
            o["gated_share"] = round(st["gated"] / st["decisions"], 3)
            o["gated_share_pool"] = round(st["gated_pool"] / st["decisions"], 3)
            n = sum(st["first_pick_gated"]["1.0"].values()) or 1
            o["first_pick_gated"] = {t: {c: round(v / n, 3) for c, v in sh.items()} for t, sh in st["first_pick_gated"].items()}
        out[key] = o
    return out


def sharpen(out: Path, workers: int, skip_normal: bool) -> dict:
    G = early_losses()
    res = {"records": _records_part(G), "forensics": _forensics_part()}
    if not skip_normal:
        res["normal"] = _normal_part(workers)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return res


# --- Task 40b-1b: ZergPosture's alarm against the models ----------------------------------------------------------------

POSTURE_ROUNDS = {"ZvT": ("GT331a", "ZB337g", "ZB337h", "ZB337o", "ZV337g", "ZV337h", "ZV337o", "ZF337g", "ZF337h",
                          "ZF337o"), "ZvP": ("GP331a",)}
PUSH = (300, 540)                                      # s: zerg_posture.py's measure, the 5:00-9:00 Marine pushes
POSTURE_CACHE = REPO / "runs" / "t40b" / "posture_cache"
Z_KINDS = {"Drone": "worker", "Sunken Colony": "static", "Creep Colony": "static"}


def _alarm_spans(rows: list[dict]) -> list[tuple[int, int]]:
    spans, on = [], None
    for r in rows:
        if r.get("layer") != "posture":
            continue
        if r.get("choice") == "alarm on" and on is None:
            on = r["f"]
        elif r.get("choice") == "alarm off" and on is not None:
            spans.append((on, r["f"]))
            on = None
    if on is not None:
        spans.append((on, 12 * 60 * 24))
    return spans


def _zrows(rec: Path) -> list[dict]:
    return [r for r in (json.loads(line) for line in open(rec, encoding="utf-8")) if r.get("side") == "Z" and "f" in r]


def _posture_records(recs: list[Path], lo: int, hi: int) -> dict:
    """Gary-Z's macro rows from lo to hi s, the alarm on and off: the in-game model's (the deployed one, its top 5)
    odds of a Drone, fighters, static defense; who decided; and the no-drones filter's share (a dice row with no
    choice: its pick filtered)."""
    acc = {s: defaultdict(float) for s in ("on", "off")}
    n, by = Counter(), {s: Counter() for s in ("on", "off")}
    games = 0
    for rec in recs:
        rows = _zrows(rec)
        spans = _alarm_spans(rows)
        if not any(b > lo * 24 and a < hi * 24 for a, b in spans):
            continue
        games += 1
        for r in rows:
            if r.get("kind") != "decision" or r.get("layer") != "macro" or not lo * 24 <= r["f"] <= hi * 24:
                continue
            s = "on" if any(a <= r["f"] < b for a, b in spans) else "off"
            by[s][str(r.get("by"))[:24] + ("" if r.get("choice") else " (none)")] += 1
            if not r.get("top"):
                continue
            n[s] += 1
            for name, p in r["top"]:
                acc[s][Z_KINDS.get(name, kind("Z", name))] += p
            acc[s]["top_drone"] += r["top"][0][0] == "Drone"
    return {"games": games, **{s: {"rows": n[s], **{k: round(v / max(n[s], 1), 3) for k, v in acc[s].items()},
                                   "by": dict(by[s].most_common(6))} for s in ("on", "off")}}


def _posture_job(job: tuple) -> dict:
    """One ZvT game re-simulated: the deployed and rush models' odds at Gary-Z's macro rows in PUSH, the alarm on/off."""
    rnd, rec = job
    from train.macro import encode_rows
    rows = _zrows(rec)
    spans = _alarm_spans(rows)
    dec = [r for r in rows if r.get("kind") == "decision" and r.get("layer") == "macro"
           and PUSH[0] * 24 <= r["f"] <= PUSH[1] * 24]
    rep = rec.with_name(rec.name.replace(".records.jsonl", ".rep"))
    key = POSTURE_CACHE / f"{rnd}_{''.join(c if c.isalnum() else '_' for c in rec.parent.name)}_{rec.stem}.npz"
    d, i, sig_all = resim(rep, "Z", key)
    ts = np.array([max(int(np.searchsorted(d["frames"], r["f"], side="right")) - 1, 0) for r in dec])
    on = np.array([any(a <= r["f"] < b for a, b in spans) for r in dec])
    style = next((r["choice"] for r in rows if r.get("kind") == "decision" and r.get("layer") == "style"), None)
    side = REPO / "data" / "maps" / "ladder" / f"{rec.parent.name}.maphash"
    map_hash = side.read_text().strip() if side.exists() else None
    out = {"on": on.tolist(), "door_supply": [], "models": {}}
    from gary.policy.rush import NAMES
    out["door_supply"] = sig_all[ts, NAMES.index("door_supply")].astype(np.float32).round(3).tolist()
    for name, m in _MODELS["Z"].items():
        x, _ = encode_rows(d, i, m.spec, ts, style, map_hash, None, "ZvT",
                           rush=sig_all[ts].astype(np.float32) if m.spec.rush else None)
        p = odds(m, x)
        names = names_of(m.spec)
        out["models"][name] = {"p": p.astype(np.float32), "names": names}
    return out


def posture(out: Path, sample: int) -> dict:
    """ZergPosture's alarm (gary/agent/zerg_posture.py): (a) Gary-Z's early losses, the doorstep window: what the
    models chose where the alarm decided; (b) the 5:00-9:00 pushes it was made for, in the ZvT and ZvP rounds: the
    in-game model's odds with the alarm on and off, and, re-simulated, the deployed and rush models' (the rush
    inputs run to 10:00: door_supply sees the push)."""
    res: dict = {}
    G = [g for g in early_losses() if g["race"] == "Z"]
    fz = [r for r in json.loads((REPO / "runs" / "t40b" / "forensics.json").read_text(encoding="utf-8"))["games"]
          if r["race"] == "Z" and "models" in r]
    loss = {"rows_alarm_decided": 0}
    acc = {m: defaultdict(float) for m in ("deployed", "rush")}
    for r in fz:
        for j, b in enumerate(r["by"]):
            if "alarm" not in str(b):
                continue
            loss["rows_alarm_decided"] += 1
            for m in acc:
                for name, ps in r["models"][m]["p"].items():
                    acc[m][Z_KINDS.get(name, kind("Z", name))] += ps[j]
                acc[m]["top_drone"] += r["models"][m]["top"][j] == "Drone"
    loss.update({m: {k: round(v / max(loss["rows_alarm_decided"], 1), 3) for k, v in a.items()} for m, a in acc.items()})
    loss["records"] = _posture_records([_replay(g).with_suffix(".records.jsonl") for g in G], 0, 600)
    res["early_losses"] = loss
    for mu, rounds in POSTURE_ROUNDS.items():
        recs = [p for rnd in rounds for p in sorted((REPO / "runs" / "league" / rnd).glob("*/*.records.jsonl"))]
        res[f"push_{mu}_records"] = _posture_records(recs, *PUSH)
    # (b) re-simulated: the ZvT games with the alarm on in PUSH, the first `sample`
    jobs = []
    for rnd in POSTURE_ROUNDS["ZvT"]:
        for p in sorted((REPO / "runs" / "league" / rnd).glob("*/*.records.jsonl")):
            if any(b > PUSH[0] * 24 and a < PUSH[1] * 24 for a, b in _alarm_spans(_zrows(p))):
                jobs.append((rnd, p))
    jobs = jobs[:sample]
    _MODELS["Z"] = {k: v for k, v in models("Z").items() if k in ("deployed", "rush")}
    agg = {m: {s: defaultdict(float) for s in ("on", "off")} for m in ("deployed", "rush")}
    n, door = Counter(), {s: [] for s in ("on", "off")}
    for job in monitor.track(jobs, len(jobs), "push games"):
        try:
            r = _posture_job(job)
        except Exception as e:  # noqa: BLE001 - counted
            n["errors"] += 1
            print(f"  {job[1].name}: {type(e).__name__}: {e}", flush=True)
            continue
        for j, on in enumerate(r["on"]):
            s = "on" if on else "off"
            n[s] += 1
            door[s].append(r["door_supply"][j])
            for m, v in r["models"].items():
                for name, p in zip(v["names"], v["p"][j]):
                    agg[m][s][Z_KINDS.get(name, kind("Z", name))] += float(p)
                agg[m][s]["top_drone"] += v["names"][int(np.argmax(v["p"][j]))] == "Drone"
    res["push_ZvT_resim"] = {"games": len(jobs), "errors": n["errors"],
                             "rows": {s: n[s] for s in ("on", "off")},
                             "door_supply_mean": {s: round(float(np.mean(v)), 3) if v else None for s, v in door.items()},
                             **{m: {s: {k: round(x / max(n[s], 1), 3) for k, x in a.items()} for s, a in sa.items()}
                                for m, sa in agg.items()}}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return res


# pros: each race's choices by (act, id), as train/macro.py's decisions (act 0 train, 1 morph, 2 building morph, 3 build,
# 6 expand); the rest is "other"
PRO_KINDS = {"T": {"worker": {(0, 7)}, "fighters": {(0, 0), (0, 1), (3, 125), (3, 111)}, "hall": {(6, None), (3, 106)}},
             "P": {"worker": {(0, 64)}, "fighters": {(0, 65), (0, 66), (3, 160), (3, 166), (3, 162)},
                   "hall": {(6, None), (3, 154)}},
             "Z": {"worker": {(1, 41)}, "fighters": {(1, 37), (2, 146), (3, 143), (3, 146)}, "hall": {(6, None), (3, 131)}}}


def _pro_kind(race: str, act: int, uid: int) -> str:
    for k, s in PRO_KINDS[race].items():
        if (act, uid) in s or (act, None) in s:
            return k
    return "other"


def pros(out: Path) -> dict:
    """The labels themselves: what the pros chose next from 1:30 to 5:00 (every third row, as the trainer samples),
    by which rush input fired there (proxy, else static_near, else door_supply >= 0.25: 4 supply at the door, else none).
    If the pros do not shift there, no model trained on them can."""
    from gary.policy.rush import NAMES
    from inventory import data_root
    from ingest.rush_dataset import rush_path
    root = data_root() / "interim" / "macro" / "v1"
    ix = {n: NAMES.index(n) for n in ("proxy", "static_near", "door_supply")}
    cnt = {r: {c: Counter() for c in ("none", "door", "static", "proxy")} for r in "TPZ"}
    games = {r: Counter() for r in "TPZ"}
    seen = set()
    for line in open(root / "index.jsonl", encoding="utf-8"):
        d = json.loads(line)
        if not d.get("ok") or d["sha1"] in seen:
            continue
        seen.add(d["sha1"])
        rp = rush_path(d["sha1"])
        if not rp.exists():
            continue
        z = np.load(rp)
        fr, x = z["frames"], z["features"].astype(np.float32)
        cmds = np.load(root / d["sha1"][:2] / f"{d['sha1']}.npz")["cmds"]
        rows = np.flatnonzero((fr >= WINDOW[0] * 24) & (fr < WINDOW[1] * 24))
        rows = rows[rows % 3 == 0]
        for p, pl in enumerate(d["players"]):
            r, mine = pl["race"], cmds[cmds[:, 1] == p]
            if r not in "TPZ" or not len(mine):
                continue
            hit = set()
            for i in rows:
                j = int(np.searchsorted(mine[:, 0], fr[i], side="right"))
                if j >= len(mine):
                    continue
                v = x[i, p]
                key = "proxy" if v[ix["proxy"]] > 0 else "static" if v[ix["static_near"]] > 0 else                     "door" if v[ix["door_supply"]] >= 0.25 else "none"
                cnt[r][key][_pro_kind(r, int(mine[j, 2]), int(mine[j, 3]))] += 1
                hit.add(key)
            for key in hit:
                games[r][(d["matchup"], key)] += 1
    res = {r: {key: {"rows": sum(c.values()), **{k: round(c[k] / max(sum(c.values()), 1), 3)
                                                  for k in ("worker", "fighters", "hall", "other")}}
               for key, c in cnt[r].items()} for r in "TPZ"}
    for r in "TPZ":
        res[r]["player_games"] = {f"{m} {k}": n for (m, k), n in sorted(games[r].items())}
        for key in ("none", "door", "static", "proxy"):
            print(r, key, res[r][key])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("heldout")
    h.add_argument("--race", required=True, choices=["T", "P", "Z"])
    h.add_argument("--workers", type=int, default=4)
    h.add_argument("--data", type=Path, default=REPO / "data" / "interim" / "build_orders.jsonl")
    f = sub.add_parser("forensics")
    f.add_argument("--only", type=int, help="the first this many games (a check)")
    sub.add_parser("records")
    sub.add_parser("pros")
    sub.add_parser("stale")
    s = sub.add_parser("sharpen")
    s.add_argument("--workers", type=int, default=3)
    s.add_argument("--skip-normal", action="store_true")
    z = sub.add_parser("posture")
    z.add_argument("--sample", type=int, default=16, help="ZvT games re-simulated (with the alarm on at 5:00-9:00)")
    for p in (h, f, s, z):
        priority.add_argument(p)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if hasattr(args, "priority"):
        priority.apply(args.priority)
    if args.cmd == "heldout":
        heldout(args.race, args.out, args.workers, args.data)
    elif args.cmd == "forensics":
        forensics(args.out, args.only)
    elif args.cmd == "pros":
        pros(args.out)
    elif args.cmd == "stale":
        stale(args.out)
    elif args.cmd == "sharpen":
        sharpen(args.out, args.workers, args.skip_normal)
    elif args.cmd == "posture":
        posture(args.out, args.sample)
    else:
        records(args.out)


if __name__ == "__main__":
    main()
