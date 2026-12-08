"""The early rush inputs in play against their training data's, exactly, on pro games where a rush walked in (Task
40b-1): T, P and Z defenders, a proxy, a Bunker at the door, a Zerg mirror (both sides).

Each game is re-played twice:
  play  a MacroTracker with RushSignals, built as play builds it (gary/agent/manifests.py: the player's main from
        MapInfo, at its first look with its town hall in sight), fed the player's observation as gary/interface.py makes
        it (its own units, the enemy's in sight; visibility, orders and the enemy's HP taken off) every second, its
        inputs read through MacroTracker.features on a copy (as gary/agent/macro.py reads them);
  data  ingest/rush_dataset.py signals_for, kept at float16 as its files keep them, through train/macro.py encode_rows
        (rush_rows' layout; the game's file in data/interim/rush/v1 too, when the extraction has made it).
The rush block of the two must be equal at every row to 10:00 (max abs diff 0), and the game must have rows with a
rush in them (a test that compares zeros passes). Needs the pro replays and their macro arrays (skips without them).

Run: python tests/test_rush_parity.py   (about a minute)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

# (sha1, player index in the macro arrays, what is in it): held-out modern pro games (eval/early_defense_audit.py pros)
GAMES = [
    ("198dc1ce9ec525285c8d9d3bd411f189ffe0bdd5", 0, "TvZ: a 9 pool at the door"),
    ("0149a844fa0abd10ac2c3ba687453145c51aea80", 0, "PvZ: a 9 pool at the door"),
    ("0107717cbd2733842c8f4599e4c4cd908155cfb4", 0, "PvT: a Barracks rush, a Bunker near"),
    ("124670463ccc81570fbd1da3872a4ae43a344184", 1, "ZvT: a proxy Barracks"),
    ("2de5a9ca4c59a4552b17712e58a9d33de391aacf", 1, "ZvT: a Bunker rush"),
    ("054354c2484ac09df8a4ed4a43e2877542e499b1", 0, "ZvZ: a mirror, the side not rushed"),
    ("054354c2484ac09df8a4ed4a43e2877542e499b1", 1, "ZvZ: a mirror, the side rushed"),
]
RUSHED = {"door_supply", "proxy", "static_near"}     # a row with one of these is a row with a rush in it
LEFT = {"minerals": 0, "gas": 0, "supply_used": 0, "supply_max": 0}


def _macro_index() -> dict:
    from inventory import data_root
    p = data_root() / "interim" / "macro" / "v1" / "index.jsonl"
    want = {s for s, _, _ in GAMES}
    out = {}
    with open(p, encoding="utf-8") as f:
        for r in map(json.loads, f):
            if r.get("ok") and r["sha1"] in want:
                out[r["sha1"]] = r
    return out


def _interface_view(units: list, slot: int) -> list:
    """What gary/interface.py observe hands the player (its fields), from the re-played game's units."""
    out = []
    for u in units:
        mine = u["owner"] == slot
        if not mine and not (u.get("visible_to", 0) >> slot) & 1:
            continue
        v = dict(u)
        v.pop("visible_to", None)
        if not mine:
            v.pop("tx", None)
            v.pop("ty", None)
            if u["owner"] != 11:
                v["hp"] = v["shields"] = None
                v.pop("energy", None)
        out.append(v)
    return out


def _play(raw: str, slot: int, spec, frames: np.ndarray) -> np.ndarray:
    """Play's rush block at each of the frames (rows: the macro arrays'), read as gary/agent/macro.py reads it."""
    from gary.env import Game
    from gary.mapinfo import MapInfo
    from gary.policy.macro import MacroTracker
    from gary.policy.rush import K, RushSignals
    from ingest.rush_dataset import HALLS
    g = Game.scenario(raw)
    try:
        mapinfo = MapInfo.from_game(g)
        tracker = MacroTracker(spec, slot)
        out = np.zeros((len(frames), K), np.float32)
        for k, f in enumerate(frames):
            if f > g.frame:
                g.step(int(f - g.frame))
            o = g.observe()
            obs = {"frame": g.frame, "units": _interface_view(o["units"], slot),
                   "me": next((p for p in o["players"] if p["slot"] == slot), LEFT)}   # (a player who left: play
                                                                                       # ends there, the data's rows go on)
            if tracker.rush is None:                   # (manifests: once the main is known, from the first hall seen)
                hall = next((u for u in obs["units"] if u["owner"] == slot and u["type"] in HALLS), None)
                if hall is None:
                    continue
                main = mapinfo.base_near((hall["x"], hall["y"]))
                tracker.rush = RushSignals(slot, mapinfo.starts, main.center)
            tracker.look(obs)
            out[k] = tracker.copy().features(obs, {})[0, spec.size - K:]
        return out
    finally:
        g.close()


def _data(raw: str, slot: int, i: int, sha1: str, mac, spec, frames: np.ndarray) -> np.ndarray:
    """The data's rush block at the same rows: signals_for at float16 (the files'), through encode_rows."""
    from gary.env import Game
    from gary.policy.rush import K
    from ingest.rush_dataset import rush_path, signals_for
    from train.macro import encode_rows, rush_rows
    g = Game.scenario(raw)
    try:
        x = signals_for(g, [slot], frames)[:, 0].astype(np.float16).astype(np.float32)
    finally:
        g.close()
    ts = np.arange(len(frames))
    if rush_path(sha1).exists():                       # (the extraction's file: the same numbers)
        cached = rush_rows(str(rush_path(sha1)), i, ts, K)
        assert np.array_equal(cached, x), f"{sha1[:8]}: the extraction's file differs from signals_for"
    rows, _ = encode_rows(mac, i, spec, ts, rush=x)
    return rows[:, spec.size - K:]


def test_rush_inputs_match_training_data():
    try:
        from gary.policy.macro import OTHER, FeatureSpec
        from gary.policy.rush import NAMES, UNTIL
        from inventory import data_root
        index = _macro_index()
    except Exception as e:  # noqa: BLE001 - no game data here
        print(f"skip: {e}")
        return
    if len(index) < len({s for s, _, _ in GAMES}):
        print(f"skip: {len(index)} of the games in the macro data")
        return
    rushed = [NAMES.index(n) for n in RUSHED]
    fails = []
    for sha1, i, what in GAMES:
        r = index[sha1]
        raw = str(data_root() / "raw" / r["rel_path"])
        mac = dict(np.load(data_root() / "interim" / "macro" / "v1" / sha1[:2] / f"{sha1}.npz"))
        player = r["players"][i]
        spec = FeatureSpec(race=player["race"][0].upper(), own_types=[7], seen_types=[0], decisions=[(0, 7), OTHER],
                           rush=NAMES)
        frames = mac["frames"][mac["frames"] <= UNTIL]
        a = _play(raw, player["slot"], spec, frames)
        b = _data(raw, player["slot"], i, sha1, mac, spec, frames)
        diff = float(np.abs(a - b).max())
        active = int((b[:, rushed] > 0).any(1).sum())
        cols = [NAMES[c] for c in np.nonzero(np.abs(a - b).max(0) > 0)[0]]
        print(f"  {what:40} {sha1[:8]} p{i}: {len(frames)} rows, {active} with a rush in them, max abs diff {diff:g}"
              + (f" ({', '.join(cols)})" if cols else ""))
        if diff > 0:
            fails.append(f"{what}: off by {diff:g} in {cols}")
        if active == 0 and "not rushed" not in what:
            fails.append(f"{what}: no row with a rush in it (nothing compared)")
    assert not fails, "play's rush inputs differ from the data's:\n" + "\n".join(fails)
    print(f"ok: {len(GAMES)} player-games, play and data equal")


if __name__ == "__main__":
    test_rush_inputs_match_training_data()
