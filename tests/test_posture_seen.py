"""The early-pool posture started only on what was seen (option seenalarm, docs/DIRECTIVES.md §17), on a stand-in
Gary (no game): no alarm from nothing seen, a start on zerglings by 3:00 or a pool finished by 2:40, none on later
zerglings with one hatchery seen (v5 starts on those).

Run: python -m pytest tests/test_posture_seen.py   (or plain: python tests/test_posture_seen.py)
"""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace as NS

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from gary.agent.posture import LING, POOL, EarlyPoolPostureSeen, EarlyPoolPostureV5  # noqa: E402

HATCH = 131


def gary(units_at):
    """A stand-in Gary whose enemy units at a frame are units_at(frame)."""
    said = []
    hi = NS(pending=False, frame=0, slot=1)
    hi.observe = lambda: {"frame": hi.frame, "units": [{"owner": 0, "tag": i, "x": 3000, "y": 3000, **u}
                                                       for i, u in enumerate(units_at(hi.frame))]}
    g = NS(hi=hi, slot=1, main=NS(center=(500, 500)), natural=NS(center=(800, 800)), enemy_starts=[],
           army=NS(scout_done=True), say=said.append, rally=None, calm_since=0, loaded={}, army_types=set(),
           release_bunkers=set())
    return g, said


def run(cls, units_at, until_s):
    g, said = gary(units_at)
    p = cls(g)
    for f in range(0, until_s * 24, 12):
        g.hi.frame = f
        p.update()
        if p.rush:
            return f / 24, said
    return None, said


def test_no_alarm_from_nothing_seen():
    t, _ = run(EarlyPoolPostureSeen, lambda f: [], 200)
    assert t is None
    t5, _ = run(EarlyPoolPostureV5, lambda f: [], 200)
    assert t5 is not None and 170 <= t5 <= 180                 # (v5's alarm from nothing seen at 2:50)


def test_zerglings_by_3_00_start_it_and_say_so():
    t, said = run(EarlyPoolPostureSeen, lambda f: [{"type": HATCH, "completed": True}]
                  + ([{"type": LING, "completed": True}] * 2 if f >= 150 * 24 else []), 200)
    assert t is not None and 150 <= t < 151
    assert said and "early pool seen (2 zerglings at 2:30)" in said[-1]


def test_a_pool_finished_by_2_40_starts_it():
    t, said = run(EarlyPoolPostureSeen, lambda f: [{"type": POOL, "completed": f >= 130 * 24}], 200)
    assert t is not None and 130 <= t < 131 and "a finished Spawning Pool at 2:10" in said[-1]


def test_later_zerglings_with_one_hatchery_seen_do_not():
    units = lambda f: [{"type": HATCH, "completed": True}] + ([{"type": LING, "completed": True}] * 6 if f >= 200 * 24 else [])
    t, _ = run(EarlyPoolPostureSeen, units, 320)
    assert t is None
    t5, _ = run(EarlyPoolPostureV5, lambda f: [{"type": HATCH, "completed": True}] + (
        [{"type": LING, "completed": True}] * 6 if f >= 200 * 24 else []), 320)
    assert t5 is not None                                     # (v5: zerglings by 4:00 with one hatchery, or unknown)


def test_a_forced_start_is_ignored():
    g, _ = gary(lambda f: [])
    p = EarlyPoolPostureSeen(g)
    p.force_at = 150 * 24                                     # (gt1dev's defend_early: the rush defense at 2:30)
    for f in range(0, 200 * 24, 12):
        g.hi.frame = f
        p.update()
    assert not p.rush
    from gary.agent.manifests import manifest_of
    assert manifest_of("gt1dev+seenalarm").get("defend_early") is None and manifest_of("gt1dev")["defend_early"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok  ", name)
