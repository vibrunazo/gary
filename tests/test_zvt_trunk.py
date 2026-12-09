"""The ZvT Zerg trunk without a game (fast; docs/ZVT_TRUNK.md §8): PREP_VS_MECH observed (re-scored, no goals) on
the Terran's merged Factory tech; the Zerg's own items counted as train/pro_branch.py counts the pros' (a unit still
in its egg, a Spire under a Greater Spire, an item once had kept); the pinned table (when on disk) read at level 0 in
a Zerg's fields; Coach's words for a Zerg against the Terran; the Zerg pins only in a Zerg build's trunk.

Run: python -m pytest tests/test_zvt_trunk.py   (or plain: python tests/test_zvt_trunk.py)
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
Z = Race.of("Z")
IDS = {v: k for k, v in Z.names.items()}
MECH = "Factory and vultures+Factory and Starport"
CHAIN = ["Spire", "Scourge"]
CELL = lambda p, lo, hi: {"p": p, "lo": lo, "hi": hi, "games": 100, "rows": 300, "pro_won_if_taken": None,
                          "pro_won_if_not": None}
TABLE = {"meta": {"branch": "PREP_VS_MECH", "matchup": "TvZ", "race": "Z", "tech": MECH,
                  "buckets": [0.2, 0.5, 0.8], "minutes": [360, 480], "chains": [CHAIN], "min_n": 25, "threshold": 0.5,
                  "contrast": {"belief": 0}, "contrast_level": "finest",
                  "backoff": [["belief", "looked", "a", "b", "minute"], ["belief", "looked", "a", "b"],
                              ["belief", "a", "b"], ["belief", "a"], ["belief"]], "feature_set": "v1"},
         "cells": {"belief=3": CELL(0.7, 0.6, 0.8), "belief=0": CELL(0.1, 0.05, 0.15)}}


def _trunk(tmp: Path | None = None, producing: dict | None = None) -> T.Trunk:
    t = T.Trunk.__new__(T.Trunk)
    ex = NS(in_production=lambda mine: dict(producing or {}))
    t.g = NS(hi=NS(side="Z", frame=0), race=Z, say=lambda s: None, executor=ex)
    t.ever_had = set()
    if tmp is not None:
        p = tmp / "mech.json"
        p.write_text(json.dumps(TABLE))
        t.scorer = ProFrequencyScorer({"PREP_VS_MECH": p})
    t.directives = T.DIRECTIVES.get(("Z", "T"), {})
    t.modes = {n: T.MODES.get(("Z", "T"), {}).get(n, "goals") for n in t.directives}
    t.observing, t.caps_on, t.cap_said, t._caps_at = {}, False, {}, (None, {})
    t.done, t.start_rid, t.said, t._ids, t.asked, t.pending = set(), {}, set(), None, {}, {}
    t.state = StrategyState(None, [], "reactive")
    return t


def _belief(fv: float, fs: float, f: int, looked: bool = True) -> PlanBelief:
    return PlanBelief(f, {}, {"standard bio": 1 - fv - fs, "Factory and vultures": fv, "Factory and Starport": fs},
                      NS(looked=looked), {}, 0, "test")


def _ctx(f: int, units: dict) -> OwnContext:
    return OwnContext(f, "Z", "T", "TvZ", None, units, frozenset(), 0, 0, 0, 0)


def test_directive_is_spire_then_scourge_observed():
    assert T.DIRECTIVES[("Z", "T")] == {"PREP_VS_MECH": (("Spire", 1), ("Scourge", 2))}
    assert T.MODES[("Z", "T")] == {"PREP_VS_MECH": "observe"}


def test_mech_is_observed_on_the_merged_tech():
    with tempfile.TemporaryDirectory() as tmp:
        t = _trunk(Path(tmp))
        assert t.modes == {"PREP_VS_MECH": "observe"}
        # vultures 0.5 and Starport 0.35: the Factory tech 0.85, the top bucket: on
        t.state, out = t.step_state(_belief(0.5, 0.35, 5 * M), t.state, _ctx(5 * M, {"Hatchery": 2}), None)
        sel = [r for r in out if r["kind"] == "branch_select"]
        assert sel and sel[0]["chosen"] == "PREP_VS_MECH" and sel[0]["mode"] == "observe"
        assert sel[0]["fields"]["belief"] == 3 and sel[0]["fields"]["a"] == 0 and sel[0]["fields"]["b"] == 0
        assert t.engaged("PREP_VS_MECH") and not t.state.active_directives            # (observed: no goal)
        t.state, out = t.step_state(_belief(0.05, 0.05, 6 * M), t.state, _ctx(6 * M, {"Hatchery": 2}), None)
        assert not t.engaged("PREP_VS_MECH")
        assert [r["transition"] for r in out if r["kind"] == "strategy_state"] == ["observe_off"]


def test_mech_as_goals_starts_with_spire_and_two_scourge():
    """Option trunkgoals on a Zerg (§8.5): the take starts PREP_VS_MECH with its items as the macro's goals."""
    with tempfile.TemporaryDirectory() as tmp:
        t = _trunk(Path(tmp))
        t.modes = {"PREP_VS_MECH": "goals"}                  # (as Trunk.__init__ reads cfg "modes")
        t.state, out = t.step_state(_belief(0.5, 0.35, 5 * M), t.state, _ctx(5 * M, {"Hatchery": 2}), None)
        st = [r for r in out if r["kind"] == "strategy_state"]
        assert st and st[0]["transition"] == "start" and st[0]["items"] == [["Spire", 1], ["Scourge", 2]], st
        assert [d.id for d in t.state.active_directives] == ["PREP_VS_MECH"]


def test_a_larva_unit_goal_waits_for_its_larva():
    """§8.6: a Zerg directive's Scourge, waiting only for a larva, is asked as the goal (as the macro's own goals wait);
    a wait for anything else is skipped, and another race's waits as before."""
    with tempfile.TemporaryDirectory() as tmp:
        for race, why, asked in (("Z", "no larva", True), ("Z", "its Hydralisk Den is busy", False),
                                 ("T", "no larva", False)):
            t = _trunk(Path(tmp))
            t.modes = {"PREP_VS_MECH": "goals"}
            t.retry = False
            t.state, _ = t.step_state(_belief(0.5, 0.35, 5 * M), t.state, _ctx(5 * M, {"Hatchery": 2}), None)
            mac = NS(why_not=why, plan=lambda *a: {"kind": "wait"},
                     count=lambda mine, uid: 1 if Z.names.get(uid) == "Spire" else 0)
            t.g.macro = mac
            t.g.race = Z if race == "Z" else Race.of("T")
            t._ids = None
            if race == "T":                                  # (the same item ids, under another race's letter)
                t.g.race = NS(letter="T", names=Z.names, tech_names=Z.tech_names)
            goal = t.next_goal({"frame": 5 * M}, [], [], {})
            assert (goal is not None and goal["name"] == "Scourge (PREP_VS_MECH)") == asked, (race, why, goal)
            if race == "Z" and asked:                       # (morphed from a larva: the act the Zerg executor takes)
                assert (goal["act"], goal["id"]) == (T.MORPH, IDS["Scourge"]) and t._item("Spire") == (T.BUILD, IDS["Spire"])


def test_zerg_items_counted_as_the_pros_are():
    """A Scourge pair still in its egg (the executor's own morph order), a Spire under a Greater Spire, a Lair under a
    Hive; a Hatchery not counted twice (the executor's count has its Lairs and Hives); an item once had kept."""
    t = _trunk(producing={IDS["Scourge"]: 2})
    mine = [{"type": IDS["Hive"]}, {"type": IDS["Greater Spire"]}, {"type": IDS["Egg"]}]
    units = {"Hatchery": 1, "Hive": 1, "Greater Spire": 1}            # (as executor.count gives them)
    out = t._zerg_units(mine, units)
    assert out["Scourge"] == 2 and out["Spire"] == 1 and out["Lair"] == 1 and out["Hatchery"] == 1, out
    f = ProFrequencyScorer.fields(TABLE["meta"], _belief(0.5, 0.4, 7 * M), NS(frame=7 * M, units=out, researched=frozenset()))
    assert f["a"] == 2 and f["b"] == 0                                # (Spire then Scourge: the chain had)
    # the Scourge spent on its target, the egg hatched: still had (the build orders' first frame)
    t.g.executor.in_production = lambda mine: {}
    out = t._zerg_units([{"type": IDS["Hive"]}, {"type": IDS["Greater Spire"]}], {"Hatchery": 1, "Hive": 1, "Greater Spire": 1})
    assert out["Scourge"] == 1 and out["Spire"] == 1


def test_spire_morphing_counts():
    """A Spire morphing from a Drone is in the executor's own orders: counted from its order, as the pros' are."""
    t = _trunk(producing={IDS["Spire"]: 1})
    out = t._zerg_units([{"type": IDS["Lair"]}], {"Hatchery": 1, "Lair": 1})
    assert out["Spire"] == 1 and "Scourge" not in out
    f = ProFrequencyScorer.fields(TABLE["meta"], _belief(0.5, 0.4, 5 * M), NS(frame=5 * M, units=out, researched=frozenset()))
    assert f["a"] == 1


def test_the_pinned_table_reads_a_zerg_moment_at_level_0():
    from gary.agent.manifests import TRUNK_ZVT
    path = REPO / TRUNK_ZVT["tables"]["TvZ_Z"]["PREP_VS_MECH"]
    if not path.exists():                          # (runs/ is not in git: the table is built by train/pro_branch.py)
        print("  (skipped: no pinned TvZ_Z table on disk)")
        return
    s = ProFrequencyScorer({"PREP_VS_MECH": path})
    meta = s.tables["PREP_VS_MECH"]["meta"]
    assert meta["tech"] == MECH and meta["matchup"] == "TvZ" and meta["race"] == "Z" and meta.get("feature_set") == "v1"
    c = [NS(name="PREP_VS_MECH")]
    hi = s.score(_belief(0.6, 0.35, 5 * M), None, _ctx(5 * M, {"Hatchery": 2, "Spire": 1}), c)["PREP_VS_MECH"]
    lo = s.score(_belief(0.02, 0.03, 5 * M), None, _ctx(5 * M, {"Hatchery": 2, "Spire": 1}), c)["PREP_VS_MECH"]
    assert hi.p > lo.p and not lo.take
    assert hi.level == 0 and hi.cell.count("|") == 4, hi.cell      # (read at the finest level: every field in play)


def test_zerg_pins_only_in_a_zerg_trunk():
    from gary.agent.manifests import TRUNK, manifest_of, trunk_for
    assert "TvZ_Z" not in TRUNK["plan_belief"] and "TvZ_Z" not in TRUNK["tables"]
    z = manifest_of("gz1dev+trunk")["trunk"]
    assert "TvZ_Z" in z["plan_belief"] and "PREP_VS_MECH" in z["tables"]["TvZ_Z"]
    assert "PvZ_P" in z["tables"] or "PvZ_P" in TRUNK["tables"]       # (the other pins kept)
    for b in ("gt1dev+trunk", "gp1dev+trunk"):
        assert "TvZ_Z" not in manifest_of(b)["trunk"]["tables"], b
    assert trunk_for({"race": "T"}) == TRUNK and trunk_for({"race": "P"}) == TRUNK


def test_coach_words_a_zerg_against_the_terran():
    import eval.coach as C
    assert C.tech_words(MECH) == "Factory play (vultures, or vultures and wraiths)"
    assert C.DIRECTIVE_WORDS["PREP_VS_MECH"][0] == "the anti-mech read"
    assert C.meta_foe(TABLE["meta"]) == "Terran" and C.meta_foe({"matchup": "PvZ", "race": "P"}) == "Zerg"
    assert C.meta_foe(None) == "Zerg"                                 # (older tables: the Zerg)
    words = C._cell_words("belief=3|looked=1|a=1|b=0|minute=0", TABLE["meta"])
    assert "the Terran main scouted" in words and "Spire built" in words, words
    old = C._table
    C._table = lambda name: TABLE["meta"] if name == "mech.json" else None
    try:
        rows = [{"f": 5 * M - 60, "kind": "plan_belief", "side": "Z", "model": "TvZ_Z_test",
                 "odds": [["Factory and vultures", 0.6], ["Factory and Starport", 0.3], ["standard bio", 0.1]],
                 "tech": {"standard bio": 0.1, "Factory and vultures": 0.6, "Factory and Starport": 0.3}, "looked": True,
                 "evidence": {"main_known": True, "sightings": "the trunk's own"}, "id": 1},
                {"f": 5 * M, "kind": "branch_select", "side": "Z", "id": 2, "branch": "PREP_VS_MECH", "mode": "observe",
                 "chosen": "PREP_VS_MECH", "p_pro": 0.7, "n": 100, "interval": [0.6, 0.8],
                 "cell": "belief=3|looked=1|a=1|b=0|minute=0", "threshold": 0.5, "table": "mech.json"},
                {"f": 5 * M + 30, "kind": "decision", "side": "Z", "layer": "macro", "choice": "Spire",
                 "by": "dice", "p": 0.3, "over": []}]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "g.records.jsonl"
            p.write_text("\n".join(json.dumps(r) for r in rows))
            g = C.Game(p, "Z")
            assert g.enemy == "T" and C.foe(g) == "Terran"
            q2 = "\n".join(str(x) for x in getattr(C.q2(g, 5.0), "lines", []))
            q3 = "\n".join(str(x) for x in getattr(C.q3(g, 5.0), "lines", []))
        assert "Terran" in q2 and "Zerg" not in q2, q2
        assert "the anti-mech read on" in q3 and "Zerg" not in q3, q3
        assert "Factory play (vultures, or vultures and wraiths) rated 80%-100% likely" in q3, q3
    finally:
        C._table = old


def test_trunkgoals_makes_mech_goals_for_a_zerg_only():
    from gary.agent.manifests import manifest_of
    z = manifest_of("gz1dev+trunk+trunkgoals")["trunk"]["modes"]
    assert z.get("PREP_VS_MECH") == "goals" and z.get("PREP_VS_DEN") == "goals", z
    assert "PREP_VS_MECH" not in manifest_of("gp1dev")["trunk"]["modes"]          # (gp1dev's carries trunkgoals)
    assert manifest_of("gz1dev")["trunk"]["modes"] == z and int(manifest_of("gz1dev")["version"][4:-3]) >= 33   # (§8.6)
    assert manifest_of("gz1").get("trunk") is None


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
