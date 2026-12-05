"""The PvZ Protoss trunk without a game (fast; docs/PVZ_TRUNK.md §8): PREP_VS_DEN observed (re-scored, no goals) on
the Den's merged tech; the Protoss's own items counted as the trunk's context counts them (a warping building, a
building being placed, a unit in production); the pinned table (when on disk) read in a Protoss's fields; Coach's
words for the read and its items.

Run: python -m pytest tests/test_pvz_trunk.py   (or plain: python tests/test_pvz_trunk.py)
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
from gary.agent.selector import ProFrequencyScorer  # noqa: E402
from gary.race import Race  # noqa: E402

M = 1440
CHAIN = ["Robotics Facility", "Observatory", "Observer"]
CELL = lambda p, lo, hi: {"p": p, "lo": lo, "hi": hi, "games": 100, "rows": 300, "pro_won_if_taken": None,
                          "pro_won_if_not": None}
DEN = {"meta": {"branch": "PREP_VS_DEN", "matchup": "PvZ", "race": "P", "tech": "lurker first+hydralisks",
                "buckets": [0.2, 0.5, 0.8], "minutes": [360, 480], "chains": [CHAIN], "min_n": 25, "threshold": 0.5,
                "contrast": {"belief": 0}, "contrast_level": "finest",
                "backoff": [["belief", "looked", "a", "b", "minute"], ["belief", "looked", "a", "b"], ["belief", "a", "b"],
                            ["belief", "a"], ["belief"]], "feature_set": "v1"},
       "cells": {"belief=3": CELL(0.8, 0.7, 0.9), "belief=0": CELL(0.2, 0.1, 0.3)}}


def _trunk(tmp: Path) -> T.Trunk:
    p = tmp / "den.json"
    p.write_text(json.dumps(DEN))
    t = T.Trunk.__new__(T.Trunk)
    t.g = NS(hi=NS(side="P", frame=0), race=Race.of("P"), say=lambda s: None)
    t.scorer = ProFrequencyScorer({"PREP_VS_DEN": p})
    t.directives = T.DIRECTIVES.get(("P", "Z"), {})
    t.modes = {n: T.MODES.get(("P", "Z"), {}).get(n, "goals") for n in t.directives}
    t.observing, t.caps_on, t.cap_said, t._caps_at = {}, False, {}, (None, {})
    t.done, t.start_rid, t.said, t._ids, t.asked, t.pending = set(), {}, set(), None, {}, {}
    t.state = StrategyState(None, [], "reactive")
    return t


def _belief(lurker: float, hydra: float, f: int) -> PlanBelief:
    return PlanBelief(f, {}, {"spire first": 1 - lurker - hydra, "lurker first": lurker, "hydralisks": hydra},
                      NS(looked=True), {}, 0, "test")


def _ctx(f: int, units: dict) -> OwnContext:
    return OwnContext(f, "P", "Z", "PvZ", None, units, frozenset(), 0, 0, 0, 0)


def test_den_is_observed_on_the_merged_tech():
    with tempfile.TemporaryDirectory() as tmp:
        t = _trunk(Path(tmp))
        assert t.modes == {"PREP_VS_DEN": "observe"}
        # lurkers 0.4 and hydralisks 0.45: the Den's tech 0.85, the top bucket: on
        t.state, out = t.step_state(_belief(0.4, 0.45, 7 * M), t.state, _ctx(7 * M, {"Nexus": 2}), None)
        sel = [r for r in out if r["kind"] == "branch_select"]
        assert sel and sel[0]["chosen"] == "PREP_VS_DEN" and sel[0]["mode"] == "observe" and sel[0]["feature_set"] == "v1"
        assert sel[0]["fields"]["belief"] == 3 and sel[0]["fields"]["a"] == 0
        # (one chain: "b" padded 0, as the table's moments are, so the finest level's key exists in play)
        assert sel[0]["fields"]["b"] == 0
        assert t.engaged("PREP_VS_DEN") and not t.state.active_directives          # (observed: no goal)
        t.state, out = t.step_state(_belief(0.05, 0.05, 7.5 * M), t.state, _ctx(int(7.5 * M), {"Nexus": 2}), None)
        assert not t.engaged("PREP_VS_DEN")
        assert [r["transition"] for r in out if r["kind"] == "strategy_state"] == ["observe_off"]
        # the chain had: read one step short of it (last_moment), still following the belief
        had = {"Nexus": 2, **{x: 1 for x in CHAIN}}
        t.state, out = t.step_state(_belief(0.4, 0.45, 8 * M), t.state, _ctx(8 * M, had), None)
        sel = next(r for r in out if r["kind"] == "branch_select")
        assert sel.get("own_state_had") and sel["fields"]["a"] == 2 and t.engaged("PREP_VS_DEN")


def test_trunkgoals_starts_the_den_with_its_items():
    """Option trunkgoals: PREP_VS_DEN as the macro's goals (§9.2; in gp1dev since gp0.40dev, §11; gp1 has no trunk)."""
    from gary.agent.manifests import manifest_of
    assert manifest_of("gp1dev+trunk+trunkgoals")["trunk"]["modes"] == {"PREP_VS_DEN": "goals"}
    assert manifest_of("gp1dev")["trunk"]["modes"] == {"PREP_VS_DEN": "goals"} and manifest_of("gp1dev")["trunk"]["retry"]
    assert manifest_of("gp1").get("trunk") is None and "modes" not in manifest_of("gp1+trunk")["trunk"]
    with tempfile.TemporaryDirectory() as tmp:
        t = _trunk(Path(tmp))
        t.modes = {"PREP_VS_DEN": "goals"}                   # (as Trunk.__init__ reads cfg "modes")
        t.state, out = t.step_state(_belief(0.4, 0.45, 7 * M), t.state, _ctx(7 * M, {"Nexus": 2}), None)
        st = [r for r in out if r["kind"] == "strategy_state"]
        assert st and st[0]["transition"] == "start" and st[0]["items"] == [[x, 1] for x in CHAIN]
        assert [d.id for d in t.state.active_directives] == ["PREP_VS_DEN"]

def test_protoss_items_counted_as_the_context_counts_them():
    """A Robotics Facility warping in, an Observatory being placed and an Observer in production all count, as the
    pros' build orders count an item from its order (the trunk's context: executor.count)."""
    from gary.agent.executor import Executor
    P = Race.of("P")
    ids = {v: k for k, v in P.names.items()}
    g = NS(race=P, producing={7: [ids["Observer"]]}, reserved=[(ids["Observatory"], 0, 0)],
           building=lambda ut: False)
    ex = Executor.__new__(Executor)
    ex.g = g
    mine = [{"type": ids["Robotics Facility"], "tag": 7, "completed": True, "queue": 1},
            {"type": ids["Nexus"], "tag": 1, "completed": True, "queue": 0},
            {"type": ids["Gateway"], "tag": 2, "completed": False, "queue": 0}]
    assert ex.count(mine, ids["Robotics Facility"]) == 1
    assert ex.count(mine, ids["Observatory"]) == 1                       # (reserved: about to be placed)
    assert ex.count(mine, ids["Observer"]) == 1                          # (in the Robotics Facility's queue)
    assert ex.count(mine, ids["Gateway"]) == 1                           # (warping in)
    meta = DEN["meta"]
    units = {"Robotics Facility": 1, "Observatory": 1, "Observer": 0}
    f = ProFrequencyScorer.fields(meta, _belief(0.3, 0.3, 7 * M), NS(frame=7 * M, units=units, researched=frozenset()))
    assert f["a"] == 2 and f["belief"] == 2


def test_the_pinned_table_reads_a_protoss_moment():
    from gary.agent.manifests import TRUNK
    path = REPO / TRUNK["tables"]["PvZ_P"]["PREP_VS_DEN"]
    if not path.exists():                          # (runs/ is not in git: the table is built by train/pro_branch.py)
        print("  (skipped: no pinned PvZ table on disk)")
        return
    s = ProFrequencyScorer({"PREP_VS_DEN": path})
    meta = s.tables["PREP_VS_DEN"]["meta"]
    assert meta["tech"] == "lurker first+hydralisks" and meta["matchup"] == "PvZ" and meta.get("feature_set") == "v1"
    hi = s.score(_belief(0.6, 0.3, 8 * M), None, _ctx(8 * M, {"Nexus": 3}), [NS(name="PREP_VS_DEN")])["PREP_VS_DEN"]
    lo = s.score(_belief(0.02, 0.03, 8 * M), None, _ctx(8 * M, {"Nexus": 3}), [NS(name="PREP_VS_DEN")])["PREP_VS_DEN"]
    assert hi.p > lo.p and not lo.take
    assert hi.level == 0 and hi.cell.count("|") == 4, hi.cell      # (read at the finest level: every field in play)


def test_coach_words_the_den_read():
    import eval.coach as C
    assert C.tech_words("lurker first+hydralisks") == "lurkers first or mass hydralisks"
    old = C._table
    C._table = lambda name: DEN["meta"] if name == "den.json" else None
    try:
        rows = [{"f": 7 * M, "kind": "branch_select", "side": "P", "id": 1, "branch": "PREP_VS_DEN", "mode": "observe",
                 "chosen": "PREP_VS_DEN", "p_pro": 0.8, "n": 100, "interval": [0.7, 0.9], "cell": "belief=3|looked=1|a=0|b=0|minute=1",
                 "threshold": 0.5, "table": "den.json"},
                {"f": 7 * M + 30, "kind": "decision", "side": "P", "layer": "macro", "choice": "Robotics Facility",
                 "by": "dice", "p": 0.3, "over": []}]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "g.records.jsonl"
            p.write_text("\n".join(json.dumps(r) for r in rows))
            text = "\n".join(str(x) for x in getattr(C.q3(C.Game(p, "P"), 7.0), "lines", []))
        assert "the anti-Hydralisk-Den read on" in text, text
        assert "lurkers first or mass hydralisks rated 80%-100% likely" in text and "no Robotics Facility yet" in text, text
    finally:
        C._table = old


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
