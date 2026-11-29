"""The trunk's directive modes and unit caps without a game (fast; docs/DIRECTIVES.md §11): an observe directive
re-scored at every sample with no goals and its state held where its table has no moment; the ring's own state in the
scorer and back (state_of); the table-driven unit caps active, inactive, by the minute, under a sibling, off without
option trunkcaps and empty without directives (another matchup); the refusal's record; Coach Q3 citing the trunk's
reads and the cap.

Run: python -m pytest tests/test_trunk_modes.py   (or plain: python tests/test_trunk_modes.py)
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from gary.agent import trunk as T  # noqa: E402
from gary.agent.contracts import OwnContext, PlanBelief, StrategyState  # noqa: E402
from gary.agent.selector import ProFrequencyScorer, ring_position, state_of  # noqa: E402
from gary.decision_log import LOG  # noqa: E402
from gary.race import Race  # noqa: E402

M = 1440
BACKOFF = [["belief", "looked", "a", "b", "minute"], ["belief", "looked", "a", "b"], ["belief", "a", "b"],
           ["belief", "a"], ["belief"]]
OWN = {"kind": "ring", "first": "Engineering Bay", "unit": "Missile Turret", "per": ["Command Center"]}
CELL = lambda p, lo, hi: {"p": p, "lo": lo, "hi": hi, "games": 100, "rows": 300, "pro_won_if_taken": None,
                          "pro_won_if_not": None}
MUTA = {"meta": {"branch": "PREP_VS_MUTA", "tech": "spire first", "buckets": [0.2, 0.5, 0.8],
                 "minutes": [210, 270, 330, 390, 480], "chains": [["Engineering Bay", "Missile Turret x1 a base",
                                                                    "Missile Turret x2 a base"]],
                 "min_n": 25, "threshold": 0.5, "contrast": {"belief": 0}, "contrast_level": "finest",
                 "backoff": BACKOFF, "own_state": OWN},
        "cells": {"belief=3": CELL(0.9, 0.85, 0.95), "belief=0": CELL(0.3, 0.2, 0.4)}}
LURK = {"meta": {"branch": "PREP_VS_LURKER", "tech": "lurker first", "buckets": [0.2, 0.5, 0.8], "minutes": [360, 480],
                 "chains": [["Factory", "Machine Shop", "Siege Mode"], ["Starport", "Science Facility", "Science Vessel"]],
                 "min_n": 25, "threshold": 0.5, "contrast": {"belief": 0}, "contrast_level": "finest", "backoff": BACKOFF,
                 "unit_caps": {"units": {"Missile Turret": {"5": 1, "6": 4}}, "unless_active": ["PREP_VS_MUTA"],
                               "q": 0.9}},
        "cells": {"belief=3": CELL(0.9, 0.85, 0.95), "belief=0": CELL(0.3, 0.2, 0.4)}}


def _trunk(tmp: Path, caps: bool = True, enemy: str = "Z") -> T.Trunk:
    paths = {}
    for name, t in (("PREP_VS_MUTA", MUTA), ("PREP_VS_LURKER", LURK)):
        paths[name] = tmp / f"{name}.json"
        paths[name].write_text(json.dumps(t))
    t = T.Trunk.__new__(T.Trunk)
    t.g = NS(hi=NS(side="T", frame=0), race=Race.of("T"), say=lambda s: None)
    t.scorer = ProFrequencyScorer(paths)
    t.directives = T.DIRECTIVES.get(("T", enemy), {})
    t.modes = {n: T.MODES.get(("T", enemy), {}).get(n, "goals") for n in t.directives}
    t.observing, t.caps_on, t.cap_said, t._caps_at = {}, caps, {}, (None, {})
    t.done, t.start_rid, t.said, t._ids, t.asked, t.pending = set(), {}, set(), None, {}, {}
    t.state = StrategyState(None, [], "reactive")
    return t


def _belief(spire: float, lurker: float, f: int) -> PlanBelief:
    return PlanBelief(f, {}, {"spire first": spire, "lurker first": lurker}, NS(looked=True), {}, 0, "test")


def _ctx(f: int, units: dict) -> OwnContext:
    return OwnContext(f, "T", "Z", "TvZ", None, units, frozenset(), 0, 0, 0, 0)


def test_observe_is_rescored_with_no_goals():
    with tempfile.TemporaryDirectory() as tmp:
        t = _trunk(Path(tmp))
        assert t.modes == {"PREP_VS_LURKER": "goals", "PREP_VS_MUTA": "observe"}
        units = {"Command Center": 1, "Engineering Bay": 1}
        n0 = len(LOG.records)
        t.state, out = t.step_state(_belief(0.9, 0.05, 4 * M), t.state, _ctx(4 * M, units), None)
        assert t.engaged("PREP_VS_MUTA") and not any(d.id == "PREP_VS_MUTA" for d in t.state.active_directives)
        assert [r["transition"] for r in out if r["kind"] == "strategy_state"] == ["observe_on"]
        sel = [r for r in out if r["kind"] == "branch_select" and r["branch"] == "PREP_VS_MUTA"]
        assert sel and sel[0]["mode"] == "observe" and sel[0]["chosen"] == "PREP_VS_MUTA"
        t.state, out = t.step_state(_belief(0.9, 0.05, 4.5 * M), t.state, _ctx(int(4.5 * M), units), None)
        assert not [r for r in out if r["kind"] == "strategy_state"]          # (still on: no transition)
        t.state, out = t.step_state(_belief(0.05, 0.05, 5 * M), t.state, _ctx(5 * M, units), None)
        assert not t.engaged("PREP_VS_MUTA")
        assert [r["transition"] for r in out if r["kind"] == "strategy_state"] == ["observe_off"]
        # the ring had (2 turrets, 1 base): no moment, read one step short of it, so it still follows the belief
        t.state, _ = t.step_state(_belief(0.9, 0.05, 6 * M), t.state, _ctx(6 * M, units), None)
        assert t.engaged("PREP_VS_MUTA")
        had = {**units, "Missile Turret": 2}
        t.state, out = t.step_state(_belief(0.9, 0.05, 6.5 * M), t.state, _ctx(int(6.5 * M), had), None)
        sel = next(r for r in out if r["kind"] == "branch_select" and r["branch"] == "PREP_VS_MUTA")
        assert t.engaged("PREP_VS_MUTA") and sel["own_state_had"] and sel["fields"]["a"] == 2
        t.state, out = t.step_state(_belief(0.05, 0.05, 7 * M), t.state, _ctx(7 * M, had), None)
        assert not t.engaged("PREP_VS_MUTA")
        assert [r["transition"] for r in out if r["kind"] == "strategy_state"] == ["observe_off"]
        # no goal ever: the observe directive has no items and never joins the active ones
        assert all(d.id != "PREP_VS_MUTA" for d in t.state.active_directives) and T.DIRECTIVES[("T", "Z")]["PREP_VS_MUTA"] == ()
        assert len(LOG.records) > n0


def test_the_ring_in_the_scorer_and_back():
    meta = MUTA["meta"]
    for units, pos in (({"Command Center": 2}, 0), ({"Command Center": 2, "Engineering Bay": 1}, 1),
                       ({"Command Center": 2, "Engineering Bay": 1, "Missile Turret": 2}, 2),
                       ({"Command Center": 2, "Engineering Bay": 1, "Missile Turret": 4}, 3)):
        assert ring_position(OWN, units) == pos
    for a in range(4):
        belief, ctx = state_of(meta, {"belief": 3, "looked": 1, "a": a, "b": 0, "minute": 2})
        f = ProFrequencyScorer.fields(meta, belief, ctx)
        assert f["a"] == a and f["b"] == 0 and ProFrequencyScorer.done(meta, f) == (a == 3)


def test_unit_caps_by_the_directives():
    with tempfile.TemporaryDirectory() as tmp:
        t = _trunk(Path(tmp))
        turret = Race.of("T").names
        tid = next(k for k, v in turret.items() if v == "Missile Turret")
        assert t.unit_caps(7 * M) == {}                                   # (the lurker plan not started)
        t.done.add("PREP_VS_LURKER")                                       # (started and done: still engaged)
        assert t.unit_caps(4 * M) == {}                                    # (before the table's first minute)
        assert t.unit_caps(5 * M + 100)[tid][0] == 1
        assert t.unit_caps(6 * M)[tid][0] == 4 and t.unit_caps(12 * M)[tid][0] == 4     # (the last held after)
        t.observing["PREP_VS_MUTA"] = {"on": True}                         # (the sibling taking: no cap)
        assert t.unit_caps(6 * M) == {}
        t.observing["PREP_VS_MUTA"] = {"on": False}
        cap = t.unit_caps(6 * M)[tid]
        assert cap[1]["directive"] == "PREP_VS_LURKER" and cap[1]["unless_active"] == ["PREP_VS_MUTA"]
        rid = t.cap_refused(tid, cap, 6 * M)
        assert t.cap_refused(tid, cap, 6 * M + 24) == rid                  # (one record per unit and cap)
        r = next(x for x in LOG.records if x.get("id") == rid)
        assert r["kind"] == "unit_cap" and r["cap"] == 4 and r["unit"] == "Missile Turret"
        off = _trunk(Path(tmp), caps=False)
        off.done.add("PREP_VS_LURKER")
        assert off.unit_caps(6 * M) == {}                                  # (without option trunkcaps)
        tvt = _trunk(Path(tmp), enemy="T")                                 # (no directives for the matchup)
        assert tvt.directives == {} and tvt.unit_caps(6 * M) == {}


def test_coach_q3_cites_the_trunk():
    import eval.coach as C
    metas = {"m.json": MUTA["meta"], "l.json": LURK["meta"]}
    old = C._table
    C._table = lambda name: metas.get(name)
    try:
        rows = [
            {"f": 6 * M, "kind": "branch_select", "side": "T", "id": 1, "branch": "PREP_VS_MUTA", "mode": "observe",
             "chosen": "none", "p_pro": 0.3, "n": 100, "interval": [0.2, 0.4], "cell": "belief=0", "threshold": 0.5,
             "table": "m.json"},
            {"f": 6 * M, "kind": "branch_select", "side": "T", "id": 2, "branch": "PREP_VS_LURKER", "chosen":
             "PREP_VS_LURKER", "p_pro": 0.9, "n": 100, "interval": [0.85, 0.95], "cell": "belief=3", "threshold": 0.5,
             "table": "l.json"},
            {"f": 6 * M, "kind": "strategy_state", "side": "T", "id": 3, "parent": 2, "transition": "start",
             "directive": "PREP_VS_LURKER", "items": [["Factory", 1]], "p_pro": 0.9, "n": 100},
            {"f": 7 * M + 10, "kind": "unit_cap", "side": "T", "id": 4, "parent": 3, "directive": "PREP_VS_LURKER",
             "unit": "Missile Turret", "cap": 5, "minute": 7, "q": 0.9, "unless_active": ["PREP_VS_MUTA"]},
            {"f": 7 * M + 10, "kind": "decision", "side": "T", "layer": "macro", "choice": "Missile Turret", "by": "dice",
             "p": 0.2, "over": []},
            {"f": 7 * M + 20, "kind": "decision", "side": "T", "layer": "macro", "choice": "Factory", "by": "dice",
             "p": 0.1, "over": [["Missile Turret", "can't now: the trunk's cap for this minute (5, PREP_VS_LURKER)"]]},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "g.records.jsonl"
            p.write_text("\n".join(json.dumps(r) for r in rows))
            a = C.q3(C.Game(p), 7.0)
            text = "\n".join(str(x) for x in getattr(a, "lines", [])) or str(a.__dict__)
        assert "the anti-mutalisk read off" in text and "the anti-lurker plan under way since" in text, text
        assert "held at the pros' 5 for this minute under the anti-lurker plan" in text, text
        assert "The trunk's cap held back 1 choice of Missile Turret" in text, text
    finally:
        C._table = old


def test_belief_passes_the_sighting_states():
    """A belief fit with the sighting states (V2, --sightings) gets play's SightingState features at the sample, the
    ones its training read (ingest/sighting_dataset.py); one without them gets none (docs/DIRECTIVES.md §14)."""
    import numpy as np
    from gary.policy.sightings import N
    feats = np.arange(N, dtype=np.float32) / 100.0

    class Model:
        def __init__(self, sightings):
            self.sightings, self.path, self.got = sightings, "runs/plan_belief/x/model.pkl", []

        def odds(self, row, map_name, sightings=None):
            self.got.append(sightings)
            return {"hatchery first, 3 hatcheries, lurker first": 0.6, "hatchery first, 3 hatcheries, spire first": 0.4}

    class Region:
        frame, cover = 100, 0.5

    st = NS(features=lambda f: feats, main=NS(main=None), seen={}, confirmed_absent={}, unscouted=frozenset(),
            regions={}, plan_first=None, look=lambda *a: None)
    for sightings in (True, False):
        bp = T.BeliefProvider.__new__(T.BeliefProvider)
        bp.g = NS(hi=NS(side="T"), slot=0, map=None, macro=NS(scouting=NS(state=st)))
        bp.model, bp.map_name, bp.next_s, bp.own_state, bp.next_look = Model(sightings), "m", 150, None, 0
        bp.memory = NS(look=lambda *a: None, rows=[0] * 200, features=lambda: np.zeros(3, np.float32))
        b = bp.update({"frame": 151 * 24, "units": []}, _ctx(151 * 24, {}))
        assert b is not None and abs(b.tech_probs["lurker first"] - 0.6) < 1e-9
        got = bp.model.got[0]
        assert (got is feats) if sightings else (got is None), sightings


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
