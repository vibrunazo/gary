"""Option trunkretry without a game (fast; docs/PVZ_TRUNK.md §11): a trunk goal asked again with none kept waits longer
each time (gary/agent/trunk.py RETRY_WAITS: 30, 30, 60, 120 s) and is paused after RETRY_ASKS asks in a row, the count
reset by one kept; its buildings kept off a spot where one failed (refused, its order lost, its worker gone) and off a
base's side where its worker was lost on the way (gary/agent/executor.py avoid_types); nothing of it without the option.

Run: python -m pytest tests/test_trunk_retry.py   (or plain: python tests/test_trunk_retry.py)
"""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace as NS

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from gary.agent import executor as E  # noqa: E402
from gary.agent import trunk as T  # noqa: E402
from gary.agent.contracts import Directive, StrategyState  # noqa: E402
from gary.race import Race  # noqa: E402

S = 24
P = Race.of("P")
ROBO = next(k for k, v in P.names.items() if v == "Robotics Facility")
GATE = next(k for k, v in P.names.items() if v == "Gateway")
OBS = next(k for k, v in P.names.items() if v == "Observer")


class Log:
    """LOG.trunk and LOG.order caught (the records the option writes)."""

    def __init__(self):
        self.rows = []

    def __enter__(self):
        self.saved = (T.LOG.trunk, E.LOG.order)
        T.LOG.trunk = lambda side, f, kind, **kw: self.rows.append({"f": f, "kind": kind, **kw}) or {"id": len(self.rows)}
        E.LOG.order = lambda side, f, what, fate, why="", **kw: self.rows.append(
            {"f": f, "kind": "order", "what": what, "fate": fate, "why": why}) or {"id": len(self.rows)}
        return self

    def __exit__(self, *a):
        T.LOG.trunk, E.LOG.order = self.saved


def _trunk(items, retry=True, count=None):
    """A trunk with one active goals directive of these items; the macro can always plan them; count[uid] what Gary has."""
    count = {} if count is None else count
    t = T.Trunk.__new__(T.Trunk)
    said = []
    t.g = NS(hi=NS(side="P", frame=0), race=P, say=said.append, researched=set(),
             macro=NS(plan=lambda *a: {"kind": "build"}, count=lambda mine, uid: count.get(uid, 0)))
    t.said_lines = said
    t.directives = {"PREP_VS_DEN": items}
    t.modes = {"PREP_VS_DEN": "goals"}
    t.done, t.start_rid, t.said, t._ids, t.asked, t.pending = set(), {}, set(), None, {}, {}
    t.state = StrategyState(None, [], "reactive")
    t.state.active_directives.append(Directive("PREP_VS_DEN", {"p_pro": 0.65, "n": 511}, items, 0, T.EXIT, 1))
    t.retry = retry
    return t


def _ask(t, s):
    """next_goal at s seconds; the goal decided as the macro does (decision id = the frame)."""
    t.g.hi.frame = int(s * S)
    goal = t.next_goal({}, [], [], {})
    if goal is not None:
        t.decided(goal, {"id": t.g.hi.frame}, [])
    return goal


def test_backoff_escalates_and_pauses():
    with Log() as log:
        t = _trunk((("Robotics Facility", 1),))
        asked = [s for s in range(0, 600) if _ask(t, s) is not None]
        # (30 s, 30 s, 60 s, then 120 s after the 4th: the 5th would be the 5th in a row with none kept, paused)
        assert asked == [0, 30, 60, 120], asked
        again = [r for r in log.rows if r.get("fate") == "asked again"]
        assert [r["attempt"] for r in again] == [2, 3, 4] and [r["next_wait_s"] for r in again] == [30, 60, 120]
        assert all(r["last"] == "never started" for r in again)
        paused = [r for r in log.rows if r.get("fate") == "paused"]
        assert len(paused) == 1 and paused[0]["f"] == 240 * S and paused[0]["asks"] == 4
        assert paused[0]["item"] == "Robotics Facility" and "left to the build model" in paused[0]["why"]
        assert any("paused after 4 asks" in s for s in t.said_lines)


def test_one_kept_resets_the_count():
    count = {}
    with Log():
        t = _trunk((("Observer", 2),), count=count)
        assert _ask(t, 0) and _ask(t, 30) and _ask(t, 60)        # (two asks in a row not kept: 60 s to the next)
        assert t.tries[(T.TRAIN, OBS)]["fails"] == 2
        count[OBS] = 1                                             # (one kept)
        assert _ask(t, 89) is None and _ask(t, 90) is not None     # (30 s after its last ask, as a first)
        assert t.tries[(T.TRAIN, OBS)]["fails"] == 0
        assert _ask(t, 119) is None and _ask(t, 120) is not None
        assert t.tries[(T.TRAIN, OBS)]["fails"] == 1


def test_started_then_lost_is_told_apart():
    count = {}
    with Log() as log:
        t = _trunk((("Robotics Facility", 1),), count=count)
        _ask(t, 0)
        count[ROBO] = 1                                            # (placed: counted, its fate "started")
        t.g.hi.frame = 5 * S
        for item, (rid, had, f0) in list(t.pending.items()):      # (step()'s fates: "started")
            if t._have(*item, []) > had:
                del t.pending[item]
        count[ROBO] = 0                                            # (its reservation released: never built)
        _ask(t, 30)
        again = [r for r in log.rows if r.get("fate") == "asked again"]
        assert again and again[0]["last"] == "started, then lost"


def test_without_the_option_every_30_s():
    with Log() as log:
        t = _trunk((("Robotics Facility", 1),), retry=False)
        asked = [s for s in range(0, 300) if _ask(t, s) is not None]
        assert asked == list(range(0, 300, 30)) and not log.rows


def _executor(avoid=True, frame=0):
    ex = E.Executor.__new__(E.Executor)
    ex.g = NS(hi=NS(side="P", frame=frame, observe=lambda: {"me": {"minerals": 1000, "gas": 1000}, "units": []}),
              race=P, bad_spots={}, failed_at={}, build_failed={}, retry_with={}, reserved=[], reserved_at={},
              builder_of={}, decision_of={}, macro=None, map=None, say=lambda s: None)
    ex.gas_ahead, ex._place_said, ex._terrain_cache, ex._map_creep = False, {}, False, None
    ex.fits = lambda *a: True
    if avoid:
        ex.avoid_types = frozenset({ROBO})
    return ex


def test_a_failed_spot_is_avoided_for_a_while():
    with Log() as log:
        ex = _executor()
        ex.note_failed(ROBO, (15 * 32 + 48, 3 * 32 + 32), "the order was lost")
        assert ex._bad(ROBO, 15, 3) and ex._bad(ROBO, 17, 5)              # (within 5 tiles)
        assert not ex._bad(ROBO, 25, 3)
        assert not ex._bad(GATE, 15, 3)                                   # (not one of the avoided buildings)
        # spot_near's nearest free spot to the failed one: off it by more than AVOID_TILES
        tx, ty = ex.spot_near(ROBO, (15 * 32 + 48, 3 * 32 + 32), 0)
        c = (tx * 32 + 48, ty * 32 + 32)
        assert ((c[0] - 528) ** 2 + (c[1] - 128) ** 2) ** 0.5 > E.AVOID_TILES * 32
        # (another building takes the nearest spot, the failed one's own)
        assert ex.spot_near(GATE, (15 * 32 + 64, 3 * 32 + 48), 0) == (15, 3)
        ex.g.hi.frame = E.AVOID_FOR
        assert not ex._bad(ROBO, 15, 3)                                   # (after AVOID_FOR: tried again)
        assert [r["fate"] for r in log.rows] == ["avoided"] and "Robotics Facility at (16, 4)" == log.rows[0]["what"]


def test_a_lost_order_marks_its_spot():
    for avoid in (True, False):
        with Log() as log:
            ex = _executor(avoid, frame=10 * S)
            r = (ROBO, 15, 3)
            ex.g.reserved, ex.g.reserved_at = [r], {r: 0}
            ex.release_reservations([])                                   # (no Probe on its way after 6 s: lost)
            assert ex.g.reserved == []
            fates = [x["fate"] for x in log.rows]
            assert fates == (["retried", "avoided"] if avoid else ["retried"]), fates
            assert bool(ex._bad(ROBO, 15, 3)) == avoid


def test_a_refused_spot_for_money_is_not_marked():
    with Log() as log:
        ex = _executor(frame=10 * S)
        ex.g.hi.observe = lambda: {"me": {"minerals": 0, "gas": 0}, "units": []}
        r = (ROBO, 15, 3)
        ex.g.reserved, ex.g.reserved_at, ex.g.builder_of = [r], {r: 0}, {r: 7}
        ex.release_reservations([{"tag": 7, "type": P.worker, "order": 3, "x": 15 * 32 + 48, "y": 3 * 32 + 32}])
        assert [x["fate"] for x in log.rows] == ["retried"] and not ex.failed_spots


def test_a_lost_worker_turns_its_side_to_the_main():
    with Log() as log:
        ex = _executor()
        t = NS(unit_type=ROBO, where="natural", data={"side": "front"})
        ex.g.macro = None
        ex._drawn = {}
        ex._place_now = {}
        ex.g.task = t
        ex.fail_build(t, "its Probe is gone")
        assert [x["fate"] for x in log.rows] == ["avoided"]
        assert ex._away_from_contested(ROBO, "natural", "front") == ("main", "front")
        assert ex._away_from_contested(ROBO, "natural", "minerals") == ("natural", "minerals")
        assert ex._away_from_contested(GATE, "natural", "front") == ("natural", "front")
        ex.g.hi.frame = E.AVOID_FOR
        assert ex._away_from_contested(ROBO, "natural", "front") == ("natural", "front")
        # (no spot chosen yet: no spot marked)
        assert not ex.failed_spots


def test_a_contested_natural_is_said_once_not_each_tick():
    """#72 (a live TvZ, its natural overrun): the model drew the natural's front each tick and the swap to the main's
    front took it back, the two notes taking turns on one key and each said again every tick (552 times in a minute).
    Now each is said once while it holds; the building's goal still goes to the main's front."""
    import numpy as np
    from gary.agent import macro as M
    from gary.policy import placement as PM
    with Log() as log:
        said = []
        ex = _executor()
        ex.g.say = said.append
        ex.g.macro, ex.g.map, ex.g.main, ex.g.natural = None, NS(bases=[]), NS(center=(0, 0)), NS(center=(640, 0))
        ex.g.hi.observe = lambda: {"frame": ex.g.hi.frame, "me": {"minerals": 0, "gas": 0}, "units": []}
        p = np.zeros(len(PM.CLASSES), np.float32)
        p[PM.CLASSES.index(("main", "front"))], p[PM.CLASSES.index(("natural", "front"))] = 0.3, 0.7
        ex.place_model = NS(odds=lambda X: [p], types=[])
        ex.place_look = NS(recent=lambda f: [], started=lambda uid, mine: 0)
        ex._drawn, ex._place_now, ex.place_reads, ex._place_rng = {}, {}, {}, NS(random=lambda: 0.99)
        saved = PM.newer_bases, PM.base_features, PM.encode
        PM.newer_bases = lambda *a: []
        PM.base_features = lambda *a: [[0] * len(PM.BASE_FEATURES)] * 3
        PM.encode = lambda *a, **k: np.zeros((1, 1), np.float32)
        try:
            assert ex.place(ROBO, []) == ("natural", "front")
            t = NS(unit_type=ROBO, where="natural", data={"side": "front"})
            ex.g.task = t
            ex.fail_build(t, "its Probe is gone")                        # (its worker lost on the way: contested)
            for tick in range(1, 25 * 60):                                 # (a minute of ticks, the plan asked each)
                ex.g.hi.frame = tick
                assert ex.place(ROBO, []) == ("main", "front")
            swaps = [x for x in said if "worker was lost" in x]
            draws = [x for x in said if "at the natural by its front" in x]
            assert len(swaps) == 1 and len(draws) == 1, (len(swaps), len(draws))
            # once the side is no longer avoided the model's own choice again, said no more (it hasn't changed), and a
            # later swap said once again
            ex.g.hi.frame = E.AVOID_FOR + 10
            assert ex.place(ROBO, []) == ("natural", "front")
            ex.note_contested(ROBO, "natural", "front", "its Probe is gone")
            for tick in range(E.AVOID_FOR + 11, E.AVOID_FOR + 11 + 24 * 30):
                ex.g.hi.frame = tick
                assert ex.place(ROBO, []) == ("main", "front")
            assert len([x for x in said if "worker was lost" in x]) == 2
            assert len([x for x in said if "at the natural by its front" in x]) == 1
        finally:
            PM.newer_bases, PM.base_features, PM.encode = saved
    # the main's front failing in turn ("no spot for it"): the macro holds the decision 10 s, not asked each tick
    m = M.LearnedMacro.__new__(M.LearnedMacro)
    m.g = NS(hi=NS(side="P", frame=500), race=P, say=lambda s: None)
    m.tracker, m.failed_until = NS(unnote_decision=lambda *a: None), {}
    ex.g.macro = m
    t = NS(unit_type=ROBO, where="main", data={"side": "front", "decision": (1, ROBO)})
    ex.g.task = t
    with Log():
        saved_order = M.LOG.order
        M.LOG.order = lambda *a, **k: None
        try:
            ex.fail_build(t, "no spot for it")
        finally:
            M.LOG.order = saved_order
    assert m.failed_until == {(1, ROBO): 500 + 24 * 10} and ex.g.task is None


def test_the_option_wires_the_goal_buildings():
    g = NS(hi=NS(side="P", frame=0), race=P, executor=NS(avoid_types=frozenset()))
    t = T.Trunk.__new__(T.Trunk)
    t.g, t._ids = g, None
    t.directives = T.DIRECTIVES[("P", "Z")]
    t.modes = {"PREP_VS_DEN": "goals"}
    t.wire_avoid()
    names = {P.names[u] for u in g.executor.avoid_types}
    assert names == {"Robotics Facility", "Observatory"}
    assert E.Executor.avoid_types == frozenset()                          # (every build without the option: none)


def test_the_option_in_the_manifests():
    from gary.agent.manifests import MANIFESTS, manifest_of
    m = manifest_of("gp1dev+trunk+trunkgoals+trunkretry")
    assert m["trunk"]["retry"] is True and m["trunk"]["modes"] == {"PREP_VS_DEN": "goals"}
    for name in ("gt1", "gz1", "gp1", "gz1dev"):
        assert not (MANIFESTS[name].get("trunk") or {}).get("retry"), name
    assert MANIFESTS["gt1dev"]["trunk"]["retry"]                         # (folded in at gt0.58dev, Task 29)
    assert MANIFESTS["gp1dev"]["trunk"]["retry"] and MANIFESTS["gp1dev"]["version"] == "gp0.43dev"   # (§11; gp0.42dev: Task 31; gp0.43dev: Task 39b)


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
