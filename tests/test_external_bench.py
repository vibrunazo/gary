"""The external-bot benchmark's own glue without a game or any third-party code (docs/EXTERNAL_BENCH.md): the MPQ
writer that packs Gary's game data and maps for OpenBW's BWAPI, the bot launcher's settings, the bot's game record,
the result, and LanGame's surface on a stand-in for gary_env.dll's LAN mode (no socket, no DLL).

Run: python -m pytest tests/test_external_bench.py   (or plain: python tests/test_external_bench.py)
"""
from __future__ import annotations

import json
import struct
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from eval import external_bench as X  # noqa: E402
from eval import mpq_write as M  # noqa: E402


def test_mpq_keys_are_the_formats():
    # the well-known keys of the format's two tables
    assert M.string_hash("(hash table)", 3) == 0xC3AF3770
    assert M.string_hash("(block table)", 3) == 0xEC83B3A3
    # names hash as the game does: case and slash direction don't matter
    assert M.string_hash("arr\\units.dat", 0) == M.string_hash("ARR/UNITS.DAT", 0)
    words = [1, 2, 0xFFFFFFFF, 12345678]
    assert M.decrypt(M.encrypt(words, 0xDEADBEEF), 0xDEADBEEF) == words


def test_mpq_round_trip_and_layout():
    files = {"arr\\units.dat": bytes(range(256)) * 50, "staredit\\scenario.chk": b"VER \x02\x00\x00\x00\xcd\x00",
             "scripts\\iscript.bin": b"x" * 4096, "empty.txt": b""}
    a = M.build(files)
    magic, header, size, version, block_size, hash_off, block_off, table, nblocks = struct.unpack_from("<4sIIHHIIII", a)
    assert magic == b"MPQ\x1a" and header == 32 and size == len(a) and version == 0
    assert (512 << block_size) > max(len(b) for b in files.values())    # (every file one sector: OpenBW's reader)
    assert table >= 2 * 3 and table & (table - 1) == 0 and nblocks == 3      # (the empty file is left out)
    for name, data in files.items():
        if data:
            assert M.read(a, name) == data and M.read(a, name.replace("\\", "/").upper()) == data
    assert M.read(a, "empty.txt") is None and M.read(a, "nothing\\here") is None
    # each block is flagged compressed (OpenBW opens only those) with a raw single sector
    bw = M.decrypt(list(struct.unpack_from(f"<{4 * nblocks}I", a, block_off)), M.string_hash("(block table)", 3))
    for k in range(nblocks):
        off, stored, real, flags = bw[4 * k:4 * k + 4]
        assert flags == M.FLAG_EXISTS | M.FLAG_COMPRESSED and stored == real + 8
        assert struct.unpack_from("<II", a, off) == (8, 8 + real)
    empty = M.build({})                                  # (BrooDat.mpq / Patch_rt.mpq: a valid archive, no files)
    assert struct.unpack_from("<4sIIHHIIII", empty)[7] >= 1 and M.read(empty, "arr\\units.dat") is None


def test_data_files_takes_only_what_openbw_loads():
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)
        for rel in ("arr/units.dat", "scripts/iscript.bin", "unit/zerg/drone.grp", "triggers/Melee.trg",
                    "TileSet/jungle.cv5", "TileSet/jungle.vf4", "TileSet/jungle.dds.vr4", "game/icons.grp", "arr/x.dds.grp"):
            p = src / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"1")
        got = set(X.data_files(src))
    assert got == {"arr\\units.dat", "scripts\\iscript.bin", "unit\\zerg\\drone.grp", "triggers\\Melee.trg",
                   "TileSet\\jungle.cv5", "TileSet\\jungle.vf4"}


def test_bot_env_is_a_tcp_lockstep_game():
    env = X.bot_env({"PATH": "p"}, bot_dll="bwapi-data/AI/Bot.dll", race="Z", map_rel="maps/gary_bench/FS.scm",
                    replay_rel="maps/replays/g.rep", mpq_dir=Path("mpq"), port=7000, name="Bot")
    assert env["PATH"] == "p" and env["OPENBW_LAN_MODE"] == "TCP" and env["OPENBW_ENABLE_UI"] == "0"
    assert env["OPENBW_TCP_LISTEN_PORT"] == "7000" and env["OPENBW_TCP_CONNECT_PORT"] == "7001"   # (Gary: 7001)
    assert env["BWAPI_CONFIG_AUTO_MENU__AUTO_MENU"] == "LAN" and env["BWAPI_CONFIG_AUTO_MENU__RACE"] == "Zerg"
    assert env["BWAPI_CONFIG_AI__AI"] == "bwapi-data/AI/Bot.dll" and env["OPENBW_MPQ_PATH"] == "mpq"
    assert env["BWAPI_CONFIG_AUTO_MENU__MAP"] == "maps/gary_bench/FS.scm"


def test_bot_opening_reads_the_last_record():
    rec = lambda opening: "\n".join(["4.2.2", "ZvT", "fs.scm", "11", "3", opening, "1", "Unknown", "Unknown", "1",
                                     "bases: 1", "END GAME"]) + "\n"
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        assert X.bot_opening(d, "Gary gt0.59dev") is None
        (d / "om_Gary_gt0.59dev.txt").write_text(rec("OverpoolSpeed") + rec("11Gas10PoolLurker"))
        assert X.bot_opening(d, "Gary gt0.59dev") == "11Gas10PoolLurker"


def test_result_from_the_last_observation():
    obs = {"players": [{"slot": 0, "supply_used": 30, "minerals": 5, "gas": 1}, {"slot": 2, "supply_used": 20, "minerals": 9, "gas": 0}],
           "units": [{"owner": 0, "type": 106}, {"owner": 0, "type": 7}, {"owner": 0, "type": 0},
                     {"owner": 2, "type": 131}, {"owner": 2, "type": 41}]}
    g, b = X.side_counts(obs, 0, "T"), X.side_counts(obs, 2, "Z")
    assert g["workers"] == 1 and g["army"] == 1 and g["town_halls"] == 1 and g["buildings"] == 1
    assert b["workers"] == 1 and b["town_halls"] == 1 and b["alive"]
    assert X.verdict(g, b, "time") == "time" and X.verdict(g, b, "left") == "bot left"
    gone = X.side_counts({"players": obs["players"][:1], "units": obs["units"][:3]}, 2, "Z")
    assert not gone["alive"] and X.verdict(g, gone, "left") == "win" and X.verdict(gone, g, "eliminated") == "loss"


def test_summary_tallies_by_opening():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        rows = [{"bot_race": "Z", "bot_opening": "OverpoolSpeed", "result": "win"},
                {"bot_race": "Z", "bot_opening": "OverpoolSpeed", "result": "loss"},
                {"bot_race": "P", "bot_opening": None, "result": "time"}]
        (out / "summary.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        s = X.summarize(out)
    assert s["games"] == 3 and s["results"] == {"win": 1, "loss": 1, "time": 1}
    assert s["by_bot_opening"] == {"Z OverpoolSpeed": ["win", "loss"], "P ?": ["time"]}


def test_assemble_makes_the_bot_folder():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "bin").mkdir()
        for f in ("BWAPI.dll", "OpenBWData.dll", "BWAPILauncher.exe", "ExampleAIModule.dll"):
            (t / "bin" / f).write_bytes(b"x")
        (t / "Bot.dll").write_bytes(b"b")
        (t / "Bot.json").write_text("{}")
        out = X.assemble(t / "run", t / "bin", t / "Bot.dll", [t / "Bot.json"])
        got = sorted(p.relative_to(out).as_posix() for p in out.rglob("*"))
    assert got == ["BWAPI.dll", "BWAPILauncher.exe", "OpenBWData.dll", "bwapi-data", "bwapi-data/AI",
                   "bwapi-data/AI/Bot.dll", "bwapi-data/AI/Bot.json", "bwapi-data/read", "bwapi-data/write"]


class FakeLan:
    """A stand-in for gary_env.dll's LAN functions: records the calls, the other client leaves at a frame."""
    def __init__(self, slot=2, leave_at=None):
        self.slot, self.leave_at, self.frame, self.sent, self.error = slot, leave_at, 0, [], b""
        self.created = None

    def gary_env_create_lan(self, data, map_path, race, name, lh, lp, ch, cp, latency, timeout_ms):
        self.created = (map_path, race, name, lp, cp, latency, timeout_ms)
        return 1234

    def gary_env_lan_slot(self, h):
        return self.slot

    def gary_env_lan_step(self, h, n):
        if self.leave_at is not None and self.frame + n > self.leave_at:
            self.error = b"LAN game: the other client left"
            return False
        self.frame += n
        return True

    def gary_env_lan_act(self, h, data, size):
        self.sent.append(bytes(data[:size]))
        return True

    def gary_env_error(self, h):
        return self.error

    def gary_env_lan_leave(self, h):
        self.left = True


def test_lan_game_surface():
    from gary.env import GameError
    from gary.lan_env import LanGame
    lib = FakeLan(slot=2, leave_at=10)
    g = LanGame.connect("maps/FS.scm", "P", "Gary gp0.42dev", listen_port=7001, peer_port=7000, latency=3,
                        timeout_s=5, gamedata="gd", lib=lib)
    assert lib.created == (b"maps/FS.scm", 2, b"Gary gp0.42dev", 7001, 7000, 3, 5000)
    assert g.slot == 2 and g.command_delay == 3 and g.map_path == "maps/FS.scm"   # (the interface's act latency)
    assert g.act(2, b"\x09\x01\x05\x00") is None and lib.sent == [b"\x09\x01\x05\x00"] and g.sent == 1
    try:
        g.act(0, b"\x1f\x00\x00")                       # (another slot: a network client acts only as itself)
        raise AssertionError("acted for another slot")
    except GameError:
        pass
    g.step(8)
    assert g.frame == 8 and lib.frame == 8
    for bad in (g.save, g.restore):
        try:
            bad()
            raise AssertionError("save/restore in a LAN game")
        except GameError:
            pass
    try:
        g.step(8)                                         # (the other client leaves at frame 10)
        raise AssertionError("stepped past the other client leaving")
    except GameError as e:
        assert "left" in str(e) and g.left and g.frame == 8
    g._h = None                                           # (no DLL behind the stand-in: nothing to destroy)


def test_seed_env_sets_both_seeds_from_the_game_seed():
    base = {"PATH": "p", "OPENBW_GAME_SEED": "9", "STEAMHAMMER_SEED": "9"}
    e = X.seed_env(base, 101)
    assert e["PATH"] == "p" and base["OPENBW_GAME_SEED"] == "9"          # (a copy: the caller's untouched)
    assert e["OPENBW_GAME_SEED"] == str(X.derived_seed(101, "OPENBW_GAME_SEED"))
    assert e["STEAMHAMMER_SEED"] == str(X.derived_seed(101, "STEAMHAMMER_SEED"))
    assert e == X.seed_env(base, 101)                                     # (the same seed, the same values)
    assert e["OPENBW_GAME_SEED"] != X.seed_env(base, 102)["OPENBW_GAME_SEED"]
    assert e["OPENBW_GAME_SEED"] != e["STEAMHAMMER_SEED"]
    plain = X.seed_env(base, None)                                        # (unseeded: inherited ones dropped too)
    assert plain == {"PATH": "p"}


def test_derived_seeds_spread_neighbouring_game_seeds():
    vals = [X.derived_seed(k, "OPENBW_GAME_SEED") for k in range(100, 140)]
    assert len(set(vals)) == len(vals) and all(0 <= v < 2 ** 32 for v in vals)
    assert len({v >> 28 for v in vals}) >= 8                              # (high bits differ, not only low ones)


def test_run_is_seeded_by_default_and_unseeded_on_request():
    calls = []
    saved = X.play_one, X.bot_dir, X.summarize, sys.argv
    X.play_one = lambda *a, **k: calls.append((a, k)) or {"game": a[6]}
    X.bot_dir = lambda arg: Path(".")
    X.summarize = lambda out: {}
    try:
        base = ["external_bench", "run", "--gary", "gt1dev", "--out", "runs/x", "--priority", "normal"]
        for extra in ([], ["--unseeded"], ["--bot-opening", "9PoolSpeed", "--first", "7", "--games", "2"]):
            sys.argv = base + extra
            X.main()
    finally:
        X.play_one, X.bot_dir, X.summarize, sys.argv = saved
    (a0, k0), (a1, k1), (a2, k2), (a3, k3) = calls
    assert k0["seeded"] is True and k0["opening"] is None and a0[7] == 1
    assert k1["seeded"] is False
    assert k2["opening"] == "9PoolSpeed" and k2["seeded"] is True and [a2[7], a3[7]] == [7, 8]


def test_pin_opening_fixes_the_matchup_and_skips_the_model():
    cfg = {"IO": {"ReadOpponentModel": True}, "Strategy": {
        "ZvT": {"Zerg": [{"Weight": 5, "Strategy": "9PoolSpeed"}]},
        "Strategies": {"9PoolSpeed": {}, "ZvT_2HatchMuta": {}}, "StrategyCombos": {"FastPool": {}}}}
    out = X.pin_opening(cfg, "ZvT", "ZvT_2HatchMuta")
    assert out["Strategy"]["ZvT"] == "ZvT_2HatchMuta" and out["IO"]["ReadOpponentModel"] is False
    assert cfg["Strategy"]["ZvT"] != "ZvT_2HatchMuta" and cfg["IO"]["ReadOpponentModel"] is True   # (a copy)
    assert X.pin_opening(cfg, "ZvT", "FastPool")["Strategy"]["ZvT"] == "FastPool"   # (a combination's name too)
    try:
        X.pin_opening(cfg, "ZvT", "NoSuchOpening")
        raise AssertionError("pinned an opening the bot doesn't have")
    except SystemExit:
        pass


def _patch_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("patch_seed", REPO / "adapters" / "external_bench" / "patch_seed.py")
    P = importlib.util.module_from_spec(spec)
    sys.modules["patch_seed"] = P                         # (its dataclass looks its module up)
    spec.loader.exec_module(P)
    return P


def test_patch_seed_round_trip_keeps_line_ends():
    """The third-party edits on stand-in files (each edit's anchor line, nothing else of the real sources): applied
    once (idempotent), with the replaced lines kept for --revert, which gives the files back byte for byte."""
    P = _patch_module()
    for _, edits in P.targets(Path("x")):
        for nl in ("\r\n", "\n"):
            src = nl.join(["// head"] + [e.anchor for e in edits] + ["// tail", ""])
            once = P.patch_text(src, edits)
            assert P.is_patched(once) and P.patch_text(once, edits) == once
            assert (nl == "\n") == ("\r\n" not in once)
            assert P.revert_text(once) == src
            for e in edits:
                if e.kind == "replace":
                    assert e.anchor not in once.split(nl) and P.WAS + e.anchor in once.split(nl)
    try:
        P.patch_text("nothing here\n", P.SYNC_EDITS)
        raise AssertionError("patched a file without its anchors")
    except ValueError:
        pass
    assert any("OPENBW_GAME_SEED" in x for e in P.SYNC_EDITS for x in e.lines)
    assert any("OPENBW_GAME_SEED" in x for e in P.BWAPI_EDITS for x in e.lines)
    assert any("STEAMHAMMER_SEED" in x for e in P.RANDOM_EDITS for x in e.lines)


def test_patch_seed_files_are_outside_git():
    """The files it edits are under external/, which git ignores (no third-party file is ever tracked)."""
    P = _patch_module()
    ignore = (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "/external/" in ignore
    for path, _ in P.targets(REPO):
        assert path.relative_to(REPO).parts[0] == "external"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
