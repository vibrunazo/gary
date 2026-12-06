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


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
