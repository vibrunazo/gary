"""Task 40b-1b's offline measures (eval/rush_eval.py stale, sharpen, posture): the dice decoder's first pick under a
temperature, the threat gate on rush-input rows, the posture alarm's spans in a record, the forensics cache key (one per
map), and the opt-in arms Task 40b-2 runs (rushmacro, pullfix, noalarm) composed on the dev manifests without changing
them.

Run: python tests/test_rush_eval.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from eval.rush_eval import _alarm_spans, _cache, first_draw, gate, kind  # noqa: E402
from gary.policy.rush import K, NAMES  # noqa: E402


def test_first_draw_proportional_at_1():
    p = np.array([0.6, 0.3, 0.095, 0.005])                  # the last one under DICE_FLOOR: never drawn
    d = first_draw(p, 1.0)
    assert d[3] == 0.0
    assert np.allclose(d[:3], p[:3] / p[:3].sum())


def test_first_draw_sharpens():
    p = np.array([0.6, 0.3, 0.1])
    half = first_draw(p, 0.5)
    assert np.allclose(half, p ** 2 / (p ** 2).sum())
    assert half[0] > first_draw(p, 1.0)[0]
    assert first_draw(p, 0.0).tolist() == [1.0, 0.0, 0.0]   # t 0: the favorite


def _row(**on) -> np.ndarray:
    r = np.zeros(K, np.float32)
    for n, v in on.items():
        r[NAMES.index(n)] = v
    return r


def test_gate():
    rows = np.stack([_row(), _row(door_supply=0.25), _row(proxy=0.5), _row(static_near=0.5),
                     _row(prod_done=1.0, halls_seen=1 / 3), _row(prod_done=1.0, halls_seen=2 / 3),
                     _row(door_ever=1.0, door_since=0.5)])   # fighters gone from the door: off
    assert gate(rows).tolist() == [False, True, True, True, False, False, False]
    assert gate(rows, pool=True).tolist() == [False, True, True, True, True, False, False]


def test_alarm_spans():
    rows = [{"layer": "macro", "f": 10}, {"layer": "posture", "choice": "alarm on", "f": 100},
            {"layer": "posture", "choice": "alarm on", "f": 150}, {"layer": "posture", "choice": "alarm off", "f": 200},
            {"layer": "posture", "choice": "alarm on", "f": 300}]
    assert _alarm_spans(rows) == [(100, 200), (300, 12 * 60 * 24)]   # still on: to 12:00, the alarm's end


def test_kind_by_race():
    assert kind("T", "SCV") == "worker" and kind("P", "Probe") == "worker" and kind("Z", "Drone") == "worker"
    assert kind("T", "Marine") == "fighter" and kind("P", "Zealot") == "fighter" and kind("Z", "Zergling") == "fighter"
    assert kind("T", "expand") == "hall"


def test_cache_key_per_map():
    a = {"source": "gary", "map": "(2)Map One.scx", "replay": "x/round/game_1.rep"}
    b = {**a, "map": "(4)Map Two.scx"}
    assert _cache(a) != _cache(b)                            # the 40b-1 bug: two maps' game_1 shared one file


def test_drill_arms_compose():
    from gary.agent.manifests import MANIFESTS, manifest_of
    before = {n: repr(MANIFESTS[n]) for n in ("gt1dev", "gp1dev", "gz1dev")}
    z = manifest_of("gz1dev+rushmacro+noalarm")
    assert z["posture"] == "normal" and z["macro"]["builds"] == []
    assert z["macro"]["model"].endswith("Z_all_rush/model.pt")
    assert manifest_of("gz1")["posture"] == "zerg"   # (gz1dev: the arm folded in, gz0.34dev, Task 40b-2)
    t = manifest_of("gt1dev+pullfix+rushmacro")
    assert t["macro"]["model"].endswith("T_all_rush/model.pt")
    p = manifest_of("gp1dev+pullfix")
    assert p["macro"].get("model") == manifest_of("gp1dev")["macro"].get("model")
    assert {n: repr(MANIFESTS[n]) for n in before} == before  # the options never touch the dev manifests


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"ok   {name}")
            except Exception as e:  # noqa: BLE001
                fails += 1
                print(f"FAIL {name}: {type(e).__name__}: {e}")
    sys.exit(1 if fails else 0)
