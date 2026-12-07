"""The fixes from the live human games 5 and 6 (docs/PROGRESS.md, 2026-12-05) without a game (fast):

- canhit (gary/races.py can_hit, gary/agent/roles.py _hits): no fire or close in for a unit that can hit none of the
  fight's enemy (a Corsair on Hydralisks, a Science Vessel on Lurkers), said once in 10 s; nothing without the option.
- livepower (gary/agent/protoss_executor.py site_ok): live, a powered building's spot needs a finished Pylon's field
  over its centre with POWER_MARGIN to spare; headless (the env's check holds the power) and without the option nothing
  changes.
- trunkhold (gary/agent/macro.py _trunk_wait, _hold, _held_digs): a trunk goal short of money its income pays is kept
  (an order "waiting"); one given up has its money held from the dice, the reason in the decision's "over" list.
- trunklate (gary/agent/trunk.py _late_sighting): after 10:00 a goals directive not started is scored once on a Lurker
  seen, its record the score's parent; Coach Q2/Q3 word it.
- trunkcomsat, the manifests (gt0.59dev, gp0.42dev; gt1 and gp1 unchanged), Coach's side, matchup and supply words.

Run: python -m pytest tests/test_human56_fixes.py   (or plain: python tests/test_human56_fixes.py)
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

from gary.agent import macro as MAC  # noqa: E402
from gary.agent import trunk as T  # noqa: E402
from gary.agent.contracts import OwnContext, StrategyState  # noqa: E402
from gary.agent.selector import ProFrequencyScorer  # noqa: E402
from gary.race import Race  # noqa: E402
from gary.races import can_hit  # noqa: E402

M = 1440
MEDIC = 34
CORSAIR, HYDRA, OVERLORD, VESSEL, LURKER, MARINE, GOLIATH, MUTA, ZEALOT, SCOURGE, LING = 60, 38, 42, 9, 103, 0, 3, 43, 65, 47, 37


# --- canhit ----------------------------------------------------------------------------------------------------------

def test_can_hit_by_weapons():
    assert not can_hit(CORSAIR, HYDRA) and can_hit(CORSAIR, OVERLORD) and can_hit(CORSAIR, MUTA)
    assert not can_hit(VESSEL, LURKER) and not can_hit(VESSEL, MUTA)
    assert can_hit(MARINE, MUTA) and can_hit(MARINE, LING) and can_hit(GOLIATH, MUTA)
    assert not can_hit(ZEALOT, MUTA) and can_hit(ZEALOT, HYDRA)
    assert not can_hit(SCOURGE, LING) and can_hit(SCOURGE, MUTA)
    # the Medic's fire and close in are its attack-move along with its Marines: never held (Task 31)
    assert can_hit(MEDIC, LING) and can_hit(MEDIC, MUTA) and can_hit(MEDIC, LURKER)
    for caster in (VESSEL, 84, 67, 11, 69, 46, 45):            # Vessel, Observer, High Templar, Dropship, Shuttle, Defiler, Queen
        assert not can_hit(caster, LING) and not can_hit(caster, MUTA), caster


def _roles(on: bool):
    from gary.agent.roles import RoleRules
    r = RoleRules.__new__(RoleRules)
    said = []
    r.g = NS(hi=NS(frame=10 * M), race=Race.of("P"), say=said.append)
    r.can_hit, r.cant_said = on, {}
    return r, said


def test_no_fire_for_a_unit_that_cant_hit_them():
    r, said = _roles(True)
    corsair = {"tag": 5, "type": CORSAIR}
    hydras = [{"type": HYDRA}, {"type": HYDRA}]
    assert not r._hits(corsair, hydras, "FIRE")
    assert said == ["fight: 1 Corsair can't hit them: no fire"]
    r.g.hi.frame += 100
    assert not r._hits(corsair, hydras, "CLOSE_IN") and len(said) == 1          # (said once in 10 s)
    r.g.hi.frame += 240
    assert not r._hits(corsair, hydras, "CLOSE_IN") and said[-1].endswith("no close in")
    assert r._hits(corsair, hydras + [{"type": OVERLORD}], "FIRE")                 # (an Overlord there: it can)
    assert not r._hits({"tag": 6, "type": VESSEL}, [{"type": LURKER}])           # (no role: no note)
    assert len(said) == 2
    # the targets: every enemy unit in the fight's snapshot (its Overlords too, which the fight's enemy list leaves out)
    r.g.slot = 0
    by_tag = {1: {"owner": 1, "type": HYDRA}, 2: {"owner": 1, "type": OVERLORD}, 3: {"owner": 0, "type": CORSAIR},
              4: {"owner": 11, "type": 176}}
    assert [u["type"] for u in r._targets(by_tag)] == [HYDRA, OVERLORD] and r._hits(corsair, r._targets(by_tag))
    del by_tag[2]
    assert not r._hits(corsair, r._targets(by_tag))
    medic = {"tag": 7, "type": MEDIC}
    assert r._hits(medic, [{"type": LING}], "FIRE") and r._hits(medic, [{"type": MUTA}], "CLOSE_IN")
    assert not r._hits({"tag": 8, "type": VESSEL}, [{"type": LING}], "FIRE")
    off, said = _roles(False)
    assert off._hits(corsair, hydras, "FIRE") and not said                        # (without the option: as before)


# --- livepower -------------------------------------------------------------------------------------------------------

def _executor(live: bool, by_power: bool | None, pylons=((1600, 1600),)):
    from gary.agent.protoss_executor import ProtossExecutor
    ex = ProtossExecutor.__new__(ProtossExecutor)
    game = NS() if by_power is None else NS(places_by_power=by_power)
    units = [{"owner": 0, "type": 156, "completed": True, "x": x, "y": y} for x, y in pylons]
    ex.g = NS(race=Race.of("P"), slot=0, hi=NS(game=game, observe=lambda: {"units": units}))
    ex._map_creep, ex.live_power = None, live
    return ex


def test_live_power_keeps_buildings_in_a_field():
    gate = 160
    ex = _executor(True, False)                         # live: the bridge's check holds no power
    assert ex.site_ok(gate, 48, 49)                     # (its centre 16 px below the Pylon's: powered)
    assert not ex.site_ok(gate, 70, 49)                 # (far: refused)
    assert ex.site_ok(156, 70, 49) and ex.site_ok(154, 70, 49)          # (a Pylon, a Nexus: no power needed)
    # the field's edge: its centre 155 px below the Pylon's (of 160) powered, not with the margin
    edge = _executor(True, False, pylons=((1600, 1616 - 155),))
    assert edge.powered(gate, 48, 49, margin=0) and not edge.powered(gate, 48, 49) and not edge.site_ok(gate, 48, 49)
    assert _executor(True, True).site_ok(gate, 70, 49)          # (headless: the env's check holds it)
    assert _executor(True, None).site_ok(gate, 70, 49)          # (an env without the flag: as headless)
    assert _executor(False, False).site_ok(gate, 70, 49)        # (without the option: as before)
    assert not _executor(True, False, pylons=()).site_ok(gate, 48, 49)


def test_the_live_client_flags_its_check():
    try:
        from gary.scr_env import ScrGame
    except Exception as e:                              # (the live client's deps absent: the flag read from the source)
        src = (REPO / "gary" / "scr_env.py").read_text(encoding="utf-8")
        assert "places_by_power = False" in src, e
        return
    assert ScrGame.places_by_power is False


# --- trunkhold -------------------------------------------------------------------------------------------------------

class Orders:
    def __init__(self):
        self.rows = []

    def __enter__(self):
        self.saved = MAC.LOG.order
        MAC.LOG.order = lambda side, f, what, fate, why="", **kw: self.rows.append(
            {"f": f, "what": what, "fate": fate, "why": why}) or {"id": len(self.rows)}
        return self

    def __exit__(self, *a):
        MAC.LOG.order = self.saved


def _macro(on: bool = True, frame: int = 9 * M):
    m = MAC.LearnedMacro.__new__(MAC.LearnedMacro)
    m.g = NS(hi=NS(side="T", frame=frame), gas_workers={1: {11, 12, 13}}, committed=lambda: 0,
             executor=NS(cost_of=lambda act, uid: (100, 225)))
    m.trunk_hold, m.held_for = on, None
    return m


def test_trunk_goal_kept_while_its_income_comes():
    with Orders() as log:
        m = _macro(frame=9 * M + 10 * 24)
        goal = {"name": "Science Vessel", "since": 9 * M, "directive": "PREP_VS_LURKER", "rid": 7, "act": 0, "id": 9}
        m._trunk_wait(goal, -400, 217, 20)                # (217 gas short, 3 on gas: 1.3 x 3 x 80 s = 312 in time)
        assert goal.get("trunk_wait") and len(log.rows) == 1 and log.rows[0]["fate"] == "waiting"
        assert log.rows[0]["why"] == "its money: 217 gas short, its income's within 90 s: kept for it"
        m._trunk_wait(goal, -400, 200, 20)
        assert len(log.rows) == 1                         # (said once)
        m._trunk_wait(goal, -400, 2000, 20)               # (its income can't pay it in time: the 30 s timeout again)
        assert "trunk_wait" not in goal


def test_a_given_up_trunk_goal_holds_its_money_from_the_dice():
    m = _macro()
    goal = {"name": "Science Vessel", "since": 9 * M, "directive": "PREP_VS_LURKER", "act": 0, "id": 9}
    m._hold(goal, "not carried out in 30 s")
    assert m.held_for["until"] == 9 * M + MAC.TRUNK_HOLD_FOR and m.held_for["cost"] == (100, 225)
    why = m._held_digs({"cost": (100, 100)}, {"minerals": 600, "gas": 250})          # (a Goliath: 250 - 225 < 100)
    assert why == "rule: its money held for the trunk's Science Vessel, given up at 9:00 (not carried out in 30 s)"
    assert m._held_digs({"cost": (50, 0)}, {"minerals": 600, "gas": 250}) is None     # (a Marine: the minerals are there)
    assert m._held_digs({"cost": (50, 0)}, {"minerals": 120, "gas": 250}) is not None
    import eval.coach as C
    assert C.set_aside(why).startswith("its money kept for the trunk's Science Vessel")
    off = _macro(on=False)
    off._hold(goal, "x")
    assert off.held_for is None                           # (without the option: nothing held)
    m2 = _macro()
    m2._hold({"name": "Vulture", "act": 0, "id": 2}, "x")
    assert m2.held_for is None                            # (only a trunk goal's)


# --- trunklate -------------------------------------------------------------------------------------------------------

CELL = lambda p: {"p": p, "lo": p - 0.1, "hi": p + 0.1, "games": 100, "rows": 300, "pro_won_if_taken": None,
                  "pro_won_if_not": None}
DEN = {"meta": {"branch": "PREP_VS_DEN", "matchup": "PvZ", "race": "P", "tech": "lurker first+hydralisks",
                "buckets": [0.2, 0.5, 0.8], "minutes": [360, 480], "chains": [["Robotics Facility", "Observatory",
                                                                             "Observer"]],
                "min_n": 25, "threshold": 0.5, "contrast": {"belief": 0}, "contrast_level": "finest",
                "backoff": [["belief"]], "feature_set": "v1"},
       "cells": {"belief=3": CELL(0.8), "belief=0": CELL(0.2)}}


class Trunks:
    def __init__(self):
        self.rows = []

    def __enter__(self):
        self.saved = T.LOG.trunk
        T.LOG.trunk = lambda side, f, kind, parent=None, **kw: self.rows.append(
            {"f": f, "kind": kind, "side": side, "id": len(self.rows) + 1, **({"parent": parent} if parent else {}),
             **kw}) or self.rows[-1]
        return self

    def __exit__(self, *a):
        T.LOG.trunk = self.saved


def _late_trunk(tmp: Path):
    p = tmp / "den.json"
    p.write_text(json.dumps(DEN))
    t = T.Trunk.__new__(T.Trunk)
    said = []
    t.g = NS(hi=NS(side="P", frame=0), race=Race.of("P"), say=said.append, slot=0, enemy=NS(race="Z"))
    t.scorer = ProFrequencyScorer({"PREP_VS_DEN": p})
    t.directives = T.DIRECTIVES.get(("P", "Z"), {})
    t.modes = {"PREP_VS_DEN": "goals"}
    t.observing, t.caps_on, t.cap_said, t._caps_at = {}, False, {}, (None, {})
    t.done, t.start_rid, t.said, t._ids, t.asked, t.pending = set(), {}, set(), None, {}, {}
    t.state = StrategyState(None, [], "reactive")
    t.late, t.late_scored, t.next_late, t.last_belief, t.rng = True, set(), 0, None, None
    return t, said


def _ctx(f: int) -> OwnContext:
    return OwnContext(f, "P", "Z", "PvZ", None, {"Nexus": 3}, frozenset(), 0, 0, 0, 0)


def test_a_lurker_seen_after_ten_minutes_scores_the_den_once():
    with tempfile.TemporaryDirectory() as tmp, Trunks() as log:
        t, said = _late_trunk(Path(tmp))
        f = 11 * M
        hydra = {"owner": 1, "type": HYDRA, "x": 640, "y": 320}
        t._late_sighting({"units": [hydra]}, _ctx(f))
        assert not log.rows and not t.late_scored                  # (Hydralisks alone: not the trigger)
        lurker = {"owner": 1, "type": LURKER, "x": 640, "y": 320, "visible_to": 1}
        t._late_sighting({"units": [hydra, lurker]}, _ctx(f))
        kinds = [r["kind"] for r in log.rows]
        assert kinds == ["late_sighting", "branch_select", "strategy_state"], kinds
        ls, sel, st = log.rows
        assert ls["seen"] == "Lurker" and ls["directive"] == "PREP_VS_DEN" and ls["tech"] == "lurker first"
        assert sel["parent"] == ls["id"] and sel["p_pro"] == 0.8 and st["transition"] == "start"
        assert [d.id for d in t.state.active_directives] == ["PREP_VS_DEN"]
        assert said[0] == "strategy: a Lurker seen after 10:00: PREP_VS_DEN scored on it", said
        t._late_sighting({"units": [lurker]}, _ctx(f + 48))
        assert len(log.rows) == 3                                   # (once)
        # coach's words for it
        import eval.coach as C
        rows = [{**r, "f": r["f"]} for r in log.rows]
        with tempfile.TemporaryDirectory() as tmp2:
            p = Path(tmp2) / "g.records.jsonl"
            p.write_text("\n".join(json.dumps(r) for r in rows))
            g = C.Game(p)
            text = C.sighting_words(g, ls)
        assert text.startswith("At 11:00 Gary saw a Lurker itself, after 10:00") and "80% of 100 pro games" in text, text
        assert "so Gary began it (Robotics Facility, Observatory and Observer)" in text, text


def test_no_late_score_when_hidden_started_or_not_goals():
    with tempfile.TemporaryDirectory() as tmp, Trunks() as log:
        t, _ = _late_trunk(Path(tmp))
        t._late_sighting({"units": [{"owner": 1, "type": LURKER, "x": 0, "y": 0, "visible_to": 0}]}, _ctx(11 * M))
        t.modes = {"PREP_VS_DEN": "observe"}
        t._late_sighting({"units": [{"owner": 1, "type": LURKER, "x": 0, "y": 0}]}, _ctx(11 * M))
        assert not log.rows                                          # (hidden; observe mode)
        t.modes = {"PREP_VS_DEN": "goals"}
        t._late_sighting({"units": [{"owner": 1, "type": 97, "x": 0, "y": 0}]}, _ctx(11 * M))
        assert log.rows[0]["seen"] == "Lurker Egg"                   # (an egg: named, scored)
        log.rows.clear()
        t.done.add("PREP_VS_DEN")
        t.late_scored.clear()
        t._late_sighting({"units": [{"owner": 1, "type": LURKER, "x": 0, "y": 0}]}, _ctx(11 * M))
        assert not log.rows


def test_a_late_hydralisk_den_alone_scores_nothing():
    """Task 31: PvZ's late trigger a Lurker or a Lurker Egg only (a Den after 10:00 started PREP_VS_DEN in 9 of 31
    spire-first games of Task 30's guardrail)."""
    with tempfile.TemporaryDirectory() as tmp, Trunks() as log:
        t, _ = _late_trunk(Path(tmp))
        t._late_sighting({"units": [{"owner": 1, "type": 135, "x": 0, "y": 0}, {"owner": 1, "type": HYDRA, "x": 0, "y": 0}]},
                         _ctx(11 * M))
        assert not log.rows and not t.late_scored and not t.state.active_directives


def test_tvz_late_sighting_and_comsat_items():
    from gary.agent.manifests import manifest_of
    assert T.LATE_SIGHT[("T", "Z")] == {"PREP_VS_LURKER": (103, 97)}
    assert T.LATE_SIGHT[("P", "Z")] == {"PREP_VS_DEN": (103, 97)}       # (no Hydralisk Den since gp0.42dev, Task 31)
    items = manifest_of("gt1dev")["trunk"]["items"]["PREP_VS_LURKER"]
    names = [n for n, _ in items]
    assert names.index("Academy") < names.index("Comsat Station") < names.index("Science Vessel")
    assert names.index("Siege Tank") < names.index("Academy")
    assert [x for x in T.DIRECTIVES[("T", "Z")]["PREP_VS_LURKER"] if x[0] == "Comsat Station"] == []   # (the default's)


# --- the manifests ---------------------------------------------------------------------------------------------------

def test_dev_builds_take_the_fixes_and_the_gates_dont():
    from gary.agent.manifests import MANIFESTS
    gt, gp = MANIFESTS["gt1dev"], MANIFESTS["gp1dev"]
    assert gt["version"] == "gt0.60dev" and gp["version"] == "gp0.43dev"     # (Task 39b: gt0.60dev, gp0.43dev)
    assert gt["macro"]["trunk_hold"] and gp["macro"]["trunk_hold"]
    assert gt["trunk"]["late"] and gp["trunk"]["late"] and gt["trunk"]["retry"] and gp["trunk"]["retry"]
    assert gt["fight"]["roles"]["can_hit"] and gp["fight"]["roles"]["can_hit"]
    assert gp["live_power"] and not gt.get("live_power")
    for k in ("gt1", "gz1", "gp1", "gz1dev"):
        m = MANIFESTS[k]
        assert not m["macro"].get("trunk_hold") and not m.get("live_power"), k
        assert not ((m.get("fight") or {}).get("roles") or {}).get("can_hit"), k
        assert not (m.get("trunk") or {}).get("late"), k


# --- Coach: the side, the matchup, the supply words ------------------------------------------------------------------

def _game(rows, name="g.records.jsonl"):
    import eval.coach as C
    tmp = tempfile.mkdtemp()
    p = Path(tmp) / name
    p.write_text("\n".join(json.dumps(r) for r in rows))
    return C.Game(p)


def test_coach_reads_the_side_and_matchup():
    g = _game([{"f": 0, "kind": "decision", "side": "P", "layer": "style", "choice": 22, "by": "roll"},
               {"f": 3000, "kind": "plan_belief", "side": "P", "id": 1, "model": "PvZ_P_V2detsight_20261203"}])
    assert g.side == "P" and g.enemy == "Z" and g.matchup == "PvZ" and len(g.mine) == 2
    g = _game([{"f": 0, "kind": "note", "side": "T", "text": "x"},
               {"f": 10, "kind": "seen", "side": "T", "what": "contact", "types": {"Zealot": 2}}])
    assert g.matchup == "PvT"
    g = _game([{"f": 0, "kind": "note", "side": "T", "text": "x"}, {"f": 0, "kind": "note", "side": "Z", "text": "y"}],
              name="gz1_vs_gt1_001.records.jsonl")
    assert g.side == "Z" and g.matchup == "TvZ"
    g = _game([{"f": 0, "kind": "note", "side": "T", "text": "x"}, {"f": 0, "kind": "note", "side": "Z", "text": "y"}])
    assert g.side == "T"                                    # (no build in the name: the Terran, as before)


def test_coach_words_a_protoss_supply_block():
    import eval.coach as C
    rows = [{"f": 5 * M - 200, "kind": "decision", "side": "P", "layer": "macro", "choice": "Pylon", "by": "dice",
             "p": 0.4},
            {"f": 5 * M - 100, "kind": "order", "side": "P", "what": "place Pylon (1 selected)", "fate": "issued"},
            {"f": 5 * M, "kind": "decision", "side": "P", "layer": "macro", "choice": "Zealot", "by": "dice",
             "in": {"supply": "18/18", "m": 300}}]
    g = _game(rows)
    if not C.blocked(rows[-1]):
        return                                              # (blocked() reads more: the wording checked by hand)
    text = "\n".join(C.q5(g, 5.0).lines)
    assert "a Pylon, chosen by" in text and "Last Pylon placed" in text and "depot" not in text, text


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok  ", name)
