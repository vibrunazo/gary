"""The strategic trunk (docs/REFOCUS.md §3.2, Phase 1 step 7b; option `trunk`): a persistent StrategyState whose
reactive directives are started by the pros' conditional choice frequencies given the plan belief, and carried out
as the macro's goals, every step of it in the records and joined by ids (gary/decision_log.py link).

Every 30 s from 2:30 to 10:00 (the belief's samples, as its data's): the belief (gary/policy/plan_belief.py, a pinned
model; with the sighting state's looked split), then each directive not yet started is scored
(gary/agent/selector.py ProFrequencyScorer: P_pro(branch | belief, own state), a pinned table of
train/pro_branch.py) and started where P_pro reaches the table's threshold with its support and its interval is clear of
the contrast cell's (a low belief: the part of the choice the belief makes). The own state the cells read is each
directive chain's items had, counted as the pros' are (ordered: in production or placed counts); with every chain had
the branch is not offered (the table has no moment), so a directive still covers the tanks and vessels when Gary
researched Siege Mode on its own first (since 2026-11-24; step 7b's table counted only moments before Siege Mode).
A started directive asks
its items, in order, as the macro's goals (the first one Gary lacks and can make or wait for; asked again after
ASK_AGAIN), and ends when Gary has every item (no withdrawal in this first version: a directive started on a wrong
belief runs to its end, so a false start shows in the games). After 10:00 no new belief and no new directive; the
started ones go on.

Every race and matchup builds it: where there is no belief model, table or directive for the matchup, the providers
answer "not enough evidence" (once, in the records) and the trunk does nothing. It draws nothing; its rng (the game's
seed and the slot) is passed to the providers for the contract's sake.

Directives (race-keyed: (race, enemy race) -> name -> items, by the race's names), each in a mode (MODES; "goals" by
default):
  goals    started once its table takes, its items asked as the macro's goals, ended when every one is had (above)
  observe  re-scored at every belief sample, taking or not, no latch (docs/DIRECTIVES.md §7); no items, no goals, no
           placement: its state is in the records (branch_select, and strategy_state's observe_on / observe_off), for
           eval/coach.py and for its siblings' unit caps. A sample without a moment (its table's own state had: the
           ring built) is read at the cell one step short of it (ProFrequencyScorer.last_moment), so the read keeps
           following the belief (§11.3: held instead, the read stayed on from 2:30 in 6 of 8 lurker drills); after
           10:00 the last state holds
  PREP_VS_LURKER (T against Z, goals): a Factory, a Machine Shop, Siege Mode, 2 Siege Tanks, a Starport, a Control
  Tower, a Science Facility, 2 Science Vessels (answers.py's lurker answer without Irradiate and its later tanks)
  PREP_VS_MUTA (T against Z, observe): the anti-mutalisk build stays the learned macro's and placement's (§8.1)

Unit caps (option trunkcaps; STOP-GAP (AGENTS.md) "The trunk's unit caps"): a directive's table may carry unit_caps in
its meta (train/pro_branch.py --pin: the pros' count of a unit by the minute, by the race's names). While that directive
is engaged (a goals one started, still active or done; an observe one taking) and none of its unless_active siblings is,
unit_caps() gives each capped unit's cap for the minute (the last minute's after the table's), and the macro passes over
a decision of it already at the cap (gary/agent/macro.py plan), the refusal in the records (trunk "unit_cap").
"""
from __future__ import annotations

import random
from pathlib import Path

from gary.agent.contracts import (CandidateBranch, Directive, NotEnoughEvidence, OwnContext, PlanBelief,
                                  SightingView, StrategyState)
from gary.decision_log import LOG

REPO = Path(__file__).resolve().parents[2]
FIRST_S, LAST_S, EVERY_S = 150, 600, 30      # the belief's samples (s), as train/plan_belief.py's
ASK_AGAIN = 30 * 24                          # a directive's item not carried out is asked again after this
# option trunkretry (docs/PVZ_TRUNK.md §11): an item asked again with no more of it than at its last ask failed; the
# wait before the next ask grows with its failed asks in a row (30, 30, 60, 120 s), and after RETRY_ASKS asks in a row
# without one kept it is paused for the game, left to the build model (Backrooms 4008, RG327a: a Robotics Facility
# asked 16 times in 11 minutes, never built)
RETRY_WAITS = (30 * 24, 30 * 24, 60 * 24, 120 * 24)
RETRY_ASKS = 4
LOOK_EVERY = 48                              # frames between the trunk's own sighting looks (without scansample's)
SCAN_LASTS = 7 * 24                          # frames a scan's point is an eye (ingest/sighting_dataset.py's)
TRAIN, MORPH, BMORPH, BUILD, RESEARCH = 0, 1, 2, 3, 4   # the macro's acts (gary/agent/macro.py)
DIRECTIVES = {
    ("T", "Z"): {"PREP_VS_LURKER": (("Factory", 1), ("Machine Shop", 1), ("Siege Mode", 1),
                                    ("Siege Tank", 2), ("Starport", 1), ("Control Tower", 1),
                                    ("Science Facility", 1), ("Science Vessel", 2)),
                 "PREP_VS_MUTA": ()},
    # PvZ, the Protoss (docs/PVZ_TRUNK.md §8): detection against the Hydralisk Den's tech (lurkers or hydralisks), its
    # items for the goals of a later step; observed first, as TvZ's PREP_VS_MUTA (no goal while observed)
    ("P", "Z"): {"PREP_VS_DEN": (("Robotics Facility", 1), ("Observatory", 1), ("Observer", 1))},
    # ZvT, the Zerg (docs/ZVT_TRUNK.md §8): a Spire, then Scourge (one larva makes two) against the Terran's Factory
    # play, observed first as PvZ's PREP_VS_DEN; its items for the goals of a later step
    ("Z", "T"): {"PREP_VS_MECH": (("Spire", 1), ("Scourge", 2))},
}
MODES = {("T", "Z"): {"PREP_VS_MUTA": "observe"},       # a directive's mode where not "goals"
         ("P", "Z"): {"PREP_VS_DEN": "observe"},
         ("Z", "T"): {"PREP_VS_MECH": "observe"}}
EXIT = "every item had (started); no withdrawal in this version"
# STOP-GAP (AGENTS.md) "The late sighting": option trunklate (human game 6: the human's Lurkers came after 10:00, when
# the belief's samples had ended and PREP_VS_DEN was never scored again): after LAST_S, a goals directive not started
# is scored once on a direct sighting of its tech's units (race-keyed: enemy unit ids), the belief read as that tech
# certain at the table's last minute; the sighting its own record ("late_sighting"), the parent of the score
# (PvZ without the Hydralisk Den since gp0.42dev: a Den after 10:00 started PREP_VS_DEN in 9 of 31 spire-first games of
# Task 30's guardrail, 7 of those Zergs never researching Lurker Aspect)
LATE_SIGHT = {("P", "Z"): {"PREP_VS_DEN": (103, 97)},          # a Lurker, a Lurker Egg
              ("T", "Z"): {"PREP_VS_LURKER": (103, 97)}}       # a Lurker, a Lurker Egg


class BeliefProvider:
    """contracts.PlanBeliefProvider: the pinned plan belief for a side's slot against the enemy's race."""

    def __init__(self, g, path: str | None):
        from gary.policy.plan_belief import PlanBelief as Model, PlanMemory
        self.g = g
        self.enemy = g.enemy.race if getattr(g, "enemy", None) is not None else None
        self.model = Model(REPO / path) if path and (REPO / path).exists() and self.enemy else None
        self._memory_cls = PlanMemory
        self.state = None                    # the sighting state: scansample's if it runs, else the trunk's own
        self.reset()
        self.map_name = None
        name = getattr(g.map, "name", None) if g.map is not None else None
        if name:
            import sys
            sys.path.insert(0, str(REPO / "ingest"))
            from ladder_maps import clean_name
            self.map_name = clean_name(name)

    def reset(self) -> None:
        self.memory = self._memory_cls(self.enemy) if self.model is not None else None
        self.next_s = FIRST_S
        self.next_look = 0
        self.own_state = None
        self.kept_on = None

    def _sightings(self):
        sc = getattr(self.g.macro, "scouting", None)
        if sc is not None:
            return sc.state                  # (scansample looks every LOOK_EVERY with its scans)
        if self.own_state is None:
            from gary.policy.army import is_building
            from gary.policy.sightings import SightingState
            try:
                heights = self.g.hi.game.terrain()[1]
            except Exception:                # (no terrain: every height seen)
                heights = None
            self.own_state = SightingState(self.g.map, self.g.slot, self.g.main.center, self.enemy, is_building, heights)
        return self.own_state

    def update(self, obs: dict, ctx: OwnContext):
        if self.model is None:
            return NotEnoughEvidence("plan_belief", f"no plan belief model for {ctx.matchup} {ctx.race}")
        g, f = self.g, obs["frame"]
        st = self._sightings()
        if st is not self.kept_on:           # (the samples' features kept as of their frames, as the data's: §15)
            self.kept_on = st
            st.keep_at(s * 24 for s in range(FIRST_S, LAST_S + 1, EVERY_S))
        if st is self.own_state and f >= self.next_look:
            self.next_look = f + LOOK_EVERY
            units = [u for u in obs["units"] if u["owner"] in (g.slot, 11)
                     or "visible_to" not in u or (u["visible_to"] >> g.slot) & 1]
            made = getattr(getattr(g, "motor", None), "scans", None) or []   # (every scan Gary ordered: §15)
            st.look(units, f, tuple(p for t, p in made if 0 <= f - t <= SCAN_LASTS))
        self.memory.look(f, obs["units"], g.slot)
        if len(self.memory.rows) <= self.next_s or self.next_s > LAST_S:
            return None
        sample_f = self.next_s * 24
        self.next_s += EVERY_S
        row = self.memory.features()
        if row is None:
            return None
        from gary.policy.plan_belief import is_looked, tech_of
        feats = st.features_at(sample_f)
        # (a model fit with the sighting states, train/plan_belief.py --sightings, reads them as its training did: the
        # same SightingState features as of the sample's frame, not the later frame its row came in on; without them
        # it took NaN for all 14, docs/DIRECTIVES.md §14-15)
        odds = self.model.odds(row, self.map_name, feats if self.model.sightings else None)
        tech = {}
        for k, p in odds.items():
            tech[tech_of(k)] = tech.get(tech_of(k), 0.0) + p
        main = st.main.main
        mreg = st._region(g.map.base_near(main)) if main is not None else None
        view = SightingView(st.seen, st.confirmed_absent, st.unscouted,
                            {k: (r.frame, round(r.cover, 2)) for k, r in st.regions.items()},
                            is_looked(feats), st.plan_first)
        evidence = {"obs_f": int(f), "plan_tech_first_f": st.plan_first,
                    "main_known": main is not None, "main_look_f": mreg.frame if mreg else None,
                    "main_cover": round(mreg.cover, 2) if mreg else None,
                    "sightings": "scansample's" if st is not self.own_state else "the trunk's own",
                    "sample_f": sample_f, "sight": [round(float(x), 3) for x in feats]}
        top = sorted(odds.items(), key=lambda kv: -kv[1])[:5]
        r = LOG.trunk(g.hi.side, f, "plan_belief", odds=[[k, round(p, 3)] for k, p in top],
                      tech={k: round(v, 3) for k, v in tech.items()}, looked=view.looked, evidence=evidence,
                      model=Path(self.model.path).parent.name)
        return PlanBelief(f, odds, tech, view, evidence, r["id"], Path(self.model.path).parent.name)


class Trunk:
    """contracts.StrategyTrunkProvider, and the macro's source of a directive's goals."""
    retry = False                                              # option trunkretry (RETRY_WAITS)

    def __init__(self, g, cfg: dict):
        from gary.agent.selector import ProFrequencyScorer
        self.g = g
        key = f"{g.matchup}_{g.race.letter}" if g.matchup else None
        self.belief = BeliefProvider(g, (cfg.get("plan_belief") or {}).get(key))
        tables = {b: REPO / p for b, p in ((cfg.get("tables") or {}).get(key) or {}).items() if (REPO / p).exists()}
        self.scorer = ProFrequencyScorer(tables)
        enemy = g.enemy.race if getattr(g, "enemy", None) is not None else None
        self.directives = DIRECTIVES.get((g.race.letter, enemy), {})
        # (option trunkgoals: the observed directives as goals, cfg "modes"; docs/PVZ_TRUNK.md §9)
        self.modes = {n: (cfg.get("modes") or {}).get(n, MODES.get((g.race.letter, enemy), {}).get(n, "goals"))
                      for n in self.directives}
        self.observing: dict[str, dict] = {}                 # observe mode: name -> its last scored state
        self.caps_on = bool(cfg.get("caps"))                  # option trunkcaps
        self.cap_said: dict[tuple[int, int], int] = {}        # (unit, cap) -> its unit_cap record
        self._caps_at = (None, {})
        self.rng = random.Random(f"trunk/{g.game_seed}/{g.hi.slot}")
        card, card_id = [], None
        cards = cfg.get("cards")
        if cards and (REPO / cards).exists() and g.macro is not None and key == "TvZ_T":
            from gary.policy.card import load_cards
            style = g.macro.tracker.style
            card = load_cards(REPO / cards)["cards"].get(str(style)) or []
            card_id = f"{Path(cards).stem} style {style}" if card else None
        self.state = StrategyState(card_id, card, "reactive")
        self.done: set[str] = set()                            # directives ended
        self.ever_had: set[str] = set()                        # the Zerg's items once had (_zerg_units)
        self.start_rid: dict[str, int] = {}                    # directive -> its strategy_state record
        self.asked: dict[tuple[int, int], int] = {}            # item -> frame last asked
        self.pending: dict[tuple[int, int], tuple[int, int, int]] = {}   # item -> (decision id, had then, frame)
        self.said: set[str] = set()                            # "not enough evidence" said once per provider and why
        self._ids = None
        self.late = bool(cfg.get("late"))                      # option trunklate (LATE_SIGHT)
        self.late_scored: set[str] = set()                     # trunklate: directives scored on a late sighting
        self.next_late = 0
        self.last_belief = None                                # the last belief sample (its sightings view)
        # option trunkcomsat and others: a directive's items in place of DIRECTIVES' (cfg "items": name -> items)
        for n, its in (cfg.get("items") or {}).items():
            if n in self.directives:
                self.directives = {**self.directives, n: tuple(tuple(x) for x in its)}
        self.retry = bool(cfg.get("retry"))
        if self.retry and getattr(g, "executor", None) is not None:
            self.wire_avoid()

    def wire_avoid(self) -> None:
        """Option trunkretry: the goals directives' buildings are the executor's avoid_types (a spot where one failed
        avoided for a while, a base's side where its worker was lost too; gary/agent/executor.py note_failed)."""
        ids = [self._item(n) for d, its in self.directives.items() if self.modes[d] == "goals" for n, _ in its]
        self.g.executor.avoid_types = frozenset(it[1] for it in ids if it is not None and it[0] == BUILD)

    # --- the own state ------------------------------------------------------------------------------------------
    def context(self, obs: dict, mine: list[dict], me: dict) -> OwnContext:
        g = self.g
        ex = g.executor                      # (counted as the pros' items are: ordered, in production, placed)
        types = {g.race.in_mode.get(u["type"], u["type"]) for u in mine} | set(ex.in_production(mine))             | {ut for ut, *_ in g.reserved}
        units = {g.race.names.get(t, str(t)): n for t in types if (n := ex.count(mine, t)) > 0}
        if g.race.letter == "Z":
            units = self._zerg_units(mine, units)
        res = frozenset(g.race.tech_names.get(t, str(t)) for t in g.researched)
        return OwnContext(obs["frame"], g.race.letter, g.enemy.race if getattr(g, "enemy", None) is not None else None, g.matchup,
                          self.belief.map_name, dict(units), res, int(me.get("minerals", 0)), int(me.get("gas", 0)),
                          int(me.get("supply_used", 0)), int(me.get("supply_max", 0)),
                          getattr(getattr(g.macro, "tracker", None), "style", None) if g.macro is not None else None)

    def _zerg_units(self, mine: list[dict], units: dict[str, int]) -> dict[str, int]:
        """The Zerg's items counted as train/pro_branch.py counts the pros' (docs/ZVT_TRUNK.md §8): a unit from its
        order (the executor's count leaves out what is still in an egg or a cocoon: added from its own orders), a
        building that became another still had (a Spire under a Greater Spire), and an item once had kept (the build
        orders' first frame: a Scourge spent on its target still had)."""
        from gary import zerg as Z
        g, ex = self.g, self.g.executor
        out = dict(units)
        for t, n in ex.in_production(mine).items():
            name = g.race.names.get(t, str(t))
            out[name] = out.get(name, 0) + n
        for base, became in Z.HAS_TECH.items():
            if base == Z.HATCHERY:               # (the executor's count has a Hatchery's Lairs and Hives already)
                continue
            n = sum(1 for u in mine if u["type"] in became and u["type"] != base)
            if n:
                name = g.race.names.get(base, str(base))
                out[name] = out.get(name, 0) + n
        self.ever_had |= {k for k, n in out.items() if n > 0}
        for k in self.ever_had:
            out[k] = max(out.get(k, 0), 1)
        return out

    def _item(self, name: str) -> tuple[int, int] | None:
        """(act, id) of an item by the race's names."""
        from gary.policy.army import is_building
        race = self.g.race
        if self._ids is None:
            self._ids = {"tech": {v: k for k, v in race.tech_names.items()}, "unit": {v: k for k, v in race.names.items()}}
        if name in self._ids["tech"]:
            return RESEARCH, self._ids["tech"][name]
        uid = self._ids["unit"].get(name)
        if uid is None:
            return None
        if race.letter == "Z":                    # (a Zerg morphs its units, from a larva or another unit, and its
            from gary import zerg as Z            # Lair, Greater Spire and colonies from a building: as TRAIN the Zerg
            if uid in Z.BUILDING_MORPH:           # executor refused ZvT's Scourge in every start, docs/ZVT_TRUNK.md §8.6)
                return BMORPH, uid
            if uid in Z.FROM_LARVA or uid in Z.UNIT_MORPH:
                return MORPH, uid
        return (BUILD if is_building(uid) else TRAIN), uid

    def _have(self, act: int, uid: int, mine: list[dict]) -> int:
        return (1 if uid in self.g.researched else 0) if act == RESEARCH else self.g.macro.count(mine, uid)

    # --- the provider's step -------------------------------------------------------------------------------------
    def step_state(self, belief, current: StrategyState, ctx: OwnContext, rng, only=None) -> tuple[StrategyState, list[dict]]:
        """contracts.StrategyTrunkProvider.step: score the directives not started, start those that pass (only: these
        directives alone, the late sighting's)."""
        g, out = self.g, []
        if isinstance(belief, NotEnoughEvidence):
            return current, out
        active = {d.id for d in current.active_directives}
        cands = [CandidateBranch(n, {}) for n in self.directives
                 if (self.modes[n] == "observe" or (n not in active and n not in self.done)) and (only is None or n in only)]
        for c in cands:
            obs_mode = self.modes[c.name] == "observe"
            s = self.scorer.score(belief, current, ctx, [c], at_last=obs_mode)[c.name]
            if isinstance(s, NotEnoughEvidence):
                if s.why not in self.said:           # (said once: e.g. every chain had, so never offered)
                    self.said.add(s.why)
                    out.append(LOG.trunk(g.hi.side, ctx.frame, "branch_select", parent=belief.record_id,
                                         branch=c.name, not_enough=s.why, mode=self.modes[c.name]))
                continue                             # (an observe directive keeps its state before)
            meta = self.scorer.tables[c.name]["meta"]
            thr = meta["threshold"]
            take = s.take
            fields = self.scorer.fields(meta, belief, ctx)
            had = obs_mode and self.scorer.done(meta, fields)
            if had:                                  # (read one step short of its own state had: last_moment)
                fields = self.scorer.last_moment(meta, fields)
            r = LOG.trunk(g.hi.side, ctx.frame, "branch_select", parent=belief.record_id, branch=c.name,
                          chosen=c.name if take else "none", p_pro=s.p, interval=[s.lo, s.hi], n=s.n, cell=s.cell,
                          fields=fields, **({"own_state_had": True} if had else {}),   # (the state scored: eval/coach.py,
                          p_tech=round(belief.tech_probs.get(meta["tech"], 0.0), 4),   # tests/test_trunk_faithful.py)
                          backoff=s.level, threshold=thr, contrast_p=s.base_p, contrast_hi=s.base_hi,
                          contrast_cell=s.base_cell,
                          table=self.scorer.tables[c.name]["name"],
                          feature_set=meta.get("feature_set", "v1"),      # (docs/ARCHITECTURE.md §7.6 step 5)
                          pro_won_if_taken=s.pro_won_if_taken, pro_won_if_not=s.pro_won_if_not,
                          note="P_pro decides; the pros' win rates are context only", mode=self.modes[c.name])
            out.append(r)
            if self.modes[c.name] == "observe":
                out.extend(self._observe(c.name, take, s, r, ctx.frame))
                continue
            if not take:
                continue
            items = self.directives[c.name]
            sr = LOG.trunk(g.hi.side, ctx.frame, "strategy_state", parent=r["id"], transition="start", directive=c.name,
                           items=[list(i) for i in items], exit=EXIT, p_pro=s.p, n=s.n,
                           active=sorted(active | {c.name}))
            d = Directive(c.name, {"p_pro": s.p, "n": s.n, "cell": s.cell}, items, ctx.frame, EXIT, sr["id"])
            current.active_directives.append(d)
            current.history.append({"f": ctx.frame, "transition": "start", "directive": c.name, "record": sr["id"]})
            self.start_rid[c.name] = sr["id"]
            active.add(c.name)
            g.say(f"strategy: {c.name} (pros {s.p:.0%} of {s.n} games in {s.cell})")
            out.append(sr)
        return current, out

    def _late_sighting(self, obs: dict, ctx: OwnContext) -> None:
        """Option trunklate: a goals directive not started, scored once on a direct sighting of its tech after LAST_S."""
        g = self.g
        enemy = g.enemy.race if getattr(g, "enemy", None) is not None else None
        for name, types in LATE_SIGHT.get((g.race.letter, enemy), {}).items():
            if name not in self.directives or self.modes.get(name) != "goals" or name in self.late_scored \
                    or name in self.done or any(d.id == name for d in self.state.active_directives) \
                    or name not in self.scorer.tables:
                continue
            seen = next((u for u in obs["units"] if u["owner"] not in (g.slot, 11) and u["type"] in types
                         and ("visible_to" not in u or (u["visible_to"] >> g.slot) & 1)), None)
            if seen is None:
                continue
            self.late_scored.add(name)
            meta = self.scorer.tables[name]["meta"]
            techs = meta["tech"].split("+")
            from gary.races import ENEMY
            what = {97: "Lurker Egg"}.get(seen["type"]) or (ENEMY[enemy].names.get(seen["type"], str(seen["type"]))
                                                             if enemy in ENEMY else str(seen["type"]))   # (97: unnamed)
            view = self.last_belief.sightings if self.last_belief is not None else None
            r = LOG.trunk(g.hi.side, ctx.frame, "late_sighting", directive=name, seen=what,
                          at=[int(seen["x"]) // 32, int(seen["y"]) // 32], tech=techs[0],
                          looked=bool(view.looked) if view is not None else False,
                          note=f"after {LAST_S // 60}:00 the plan belief has no samples; the {what} seen read as "
                               f"{techs[0]} certain, at the table's last minute")
            g.say(f"strategy: a {what} seen after {LAST_S // 60}:00: {name} scored on it")
            b = PlanBelief(ctx.frame, {}, {techs[0]: 1.0}, view, {"late_sighting": what, "obs_f": int(ctx.frame)},
                           r["id"], "direct sighting")
            self.state, _ = self.step_state(b, self.state, ctx, self.rng, only={name})

    def _observe(self, name: str, take: bool, s, r: dict, frame: int) -> list[dict]:
        """An observe directive's sample: its state now, a strategy_state record where it changed."""
        prev = self.observing.get(name)
        out = []
        same = prev is not None and prev["on"] == bool(take)
        st = {"on": bool(take), "record": r["id"], "f": frame, "p_pro": s.p, "n": s.n, "cell": s.cell,
              "since": prev["since"] if same else frame, "state_record": prev["state_record"] if same else None}
        if not same:
            sr = LOG.trunk(self.g.hi.side, frame, "strategy_state", parent=r["id"],
                           transition="observe_on" if take else "observe_off", directive=name, mode="observe",
                           p_pro=s.p, n=s.n, cell=s.cell)
            st["state_record"] = sr["id"]
            out.append(sr)
        self.observing[name] = st
        return out

    def engaged(self, name: str) -> bool:
        """A goals directive started (still active or done), an observe one taking at its last sample."""
        if self.modes.get(name) == "observe":
            return bool(self.observing.get(name, {}).get("on"))
        return name in self.done or any(d.id == name for d in self.state.active_directives)

    def unit_caps(self, frame: int) -> dict[int, tuple[int, dict]]:
        """{unit id: (cap, why)} of the engaged directives' tables' unit_caps for the frame's minute (none before the
        table's first minute, the last minute's after its last); {} without option trunkcaps or a cap that applies."""
        if not self.caps_on:
            return {}
        key = (frame // 1440, tuple(sorted(n for n in self.directives if self.engaged(n))))
        if self._caps_at[0] == key:
            return self._caps_at[1]
        minute, out = key[0], {}
        for name in self.directives:
            t = self.scorer.tables.get(name)
            caps = (t or {}).get("meta", {}).get("unit_caps")
            if not caps or not self.engaged(name) or any(self.engaged(x) for x in caps.get("unless_active", [])):
                continue
            for unit, by in caps["units"].items():
                ms = [int(m) for m in by if int(m) <= minute]
                item = self._item(unit)
                if not ms or item is None:
                    continue
                m = max(ms)
                cap = int(by[str(m)])
                if item[1] not in out or cap < out[item[1]][0]:
                    out[item[1]] = (cap, {"directive": name, "unit": unit, "minute": m, "q": caps.get("q"),
                                          "table": t["name"], "unless_active": caps.get("unless_active", [])})
        self._caps_at = (key, out)
        return out

    def cap_refused(self, uid: int, cap: tuple, frame: int) -> int:
        """The macro passed a decision over at its cap: a unit_cap record, once per unit and cap value (its id)."""
        k = (uid, cap[0])
        if k not in self.cap_said:
            why = cap[1]
            r = LOG.trunk(self.g.hi.side, frame, "unit_cap", parent=self.start_rid.get(why["directive"]),
                          directive=why["directive"], unit=why["unit"], cap=cap[0], minute=why["minute"], q=why["q"],
                          table=why["table"], unless_active=why["unless_active"],
                          note="STOP-GAP (AGENTS.md): the pros' count by the minute while the directive is engaged")
            self.cap_said[k] = r["id"]
        return self.cap_said[k]

    def step(self, obs: dict, mine: list[dict], me: dict) -> None:
        """Every macro step: the belief's sample when due, the directives scored, ended and their items' fates."""
        g = self.g
        ctx = self.context(obs, mine, me)
        b = self.belief.update(obs, ctx)
        if isinstance(b, NotEnoughEvidence):
            if b.why not in self.said:
                self.said.add(b.why)
                LOG.trunk(g.hi.side, ctx.frame, "branch_select", not_enough=b.why)
        elif b is not None:
            self.last_belief = b
            self.state, _ = self.step_state(b, self.state, ctx, self.rng)
        if self.late and ctx.frame > LAST_S * 24 and ctx.frame >= self.next_late:
            self.next_late = ctx.frame + LOOK_EVERY
            self._late_sighting(obs, ctx)
        for item, (rid, had, f0) in list(self.pending.items()):
            if self._have(*item, mine) > had:
                del self.pending[item]
                LOG.trunk(g.hi.side, ctx.frame, "fate", parent=rid, item=self._name(*item), fate="started",
                          after_s=round((ctx.frame - f0) / 24, 1))
        for d in list(self.state.active_directives):
            if all(self._have(*self._item(n), mine) >= k for n, k in d.items if self._item(n) is not None):
                self.state.active_directives.remove(d)
                self.done.add(d.id)
                r = LOG.trunk(g.hi.side, ctx.frame, "strategy_state", parent=d.trigger_record_id, transition="end",
                              directive=d.id, why="completed", after_s=round((ctx.frame - d.started_frame) / 24, 1),
                              active=sorted(x.id for x in self.state.active_directives))
                self.state.history.append({"f": ctx.frame, "transition": "end", "directive": d.id, "record": r["id"]})
                g.say(f"strategy: {d.id} done")

    def _name(self, act: int, uid: int) -> str:
        race = self.g.race
        return (race.tech_names.get(uid) if act == RESEARCH else race.names.get(uid)) or str(uid)

    def next_goal(self, obs: dict, mine: list[dict], done: list[dict], me: dict) -> dict | None:
        """The first item of an active directive Gary lacks and can make (or wait for), as a macro goal."""
        g, f, mac = self.g, self.g.hi.frame, self.g.macro
        for d in self.state.active_directives:
            for name, n in d.items:
                item = self._item(name)
                if item is None:
                    continue
                have = self._have(*item, mine)
                if have >= n:
                    continue
                if self.retry:
                    if not self._retry_due(d, item, have, f):
                        continue
                elif f - self.asked.get(item, -ASK_AGAIN) < ASK_AGAIN:
                    continue
                plan = mac.plan(*item, obs, mine, done, me)
                if not isinstance(plan, dict):
                    continue
                if plan.get("kind") == "wait" and not (g.race.letter == "Z" and mac.why_not == "no larva"):
                    # (a Zerg's larva unit is the goal waiting for its larva, as the macro's own goals wait: skipped
                    # instead, the dice's goals held every larva and ZvT's Scourge was asked in 0 of 10 starts,
                    # docs/ZVT_TRUNK.md §8.6; the other races' waits as before)
                    continue
                if self.retry:
                    self._retry_ask(d, item, have, f)
                self.asked[item] = f
                return {"act": item[0], "id": item[1], "p": 1.0, "since": f, "name": f"{name} ({d.id})",
                        "directive": d.id, "parent": d.trigger_record_id, "p_pro": d.params["p_pro"],
                        "n_pro": d.params["n"]}
        return None

    def decided(self, goal: dict, r: dict, mine: list[dict]) -> None:
        """The macro's decision record of a directive's goal: its fate is watched from now."""
        item = (goal["act"], goal["id"])
        self.pending[item] = (r["id"], self._have(*item, mine), self.g.hi.frame)
        if self.retry and item in self.tries:
            self.tries[item]["rid"] = r["id"]

    # --- option trunkretry ------------------------------------------------------------------------------------------
    @property
    def tries(self) -> dict:
        """item -> {"fails": failed asks in a row before its last ask, "had": its count then, "f": that ask's frame,
        "rid": its decision record, "paused": bool}."""
        if "_tries" not in self.__dict__:
            self._tries = {}
        return self._tries

    def _retry_due(self, d, item: tuple[int, int], have: int, f: int) -> bool:
        """An item may be asked now: never asked, or its wait (RETRY_WAITS by its failed asks in a row) over; one whose
        next ask would be its RETRY_ASKS-th in a row with none kept is paused instead (in the records, once)."""
        t = self.tries.get(item)
        if t is None:
            return True
        if t["paused"]:
            return False
        if have > t["had"]:                      # (one more kept since its last ask: no failure)
            return f - t["f"] >= RETRY_WAITS[0]
        if f - t["f"] < RETRY_WAITS[min(t["fails"], len(RETRY_WAITS) - 1)]:
            return False
        if t["fails"] + 1 >= RETRY_ASKS:
            t["paused"] = True
            name = self._name(*item)
            LOG.trunk(self.g.hi.side, f, "fate", parent=t.get("rid"), item=name, fate="paused", directive=d.id,
                      asks=t["fails"] + 1, last=self._last(item, t),
                      why=f"asked {t['fails'] + 1} times in a row, none kept: left to the build model for the game")
            self.g.say(f"strategy: {name} ({d.id}) paused after {t['fails'] + 1} asks, none kept")
            return False
        return True

    def _retry_ask(self, d, item: tuple[int, int], have: int, f: int) -> None:
        """The item asked now: its failed asks in a row counted (one more if it has no more than at its last ask, else
        0), an ask after a failure in the records with the wait before the next."""
        t = self.tries.get(item)
        if t is None:
            self.tries[item] = {"fails": 0, "had": have, "f": f, "rid": None, "paused": False}
            return
        fails = 0 if have > t["had"] else t["fails"] + 1
        if fails:
            LOG.trunk(self.g.hi.side, f, "fate", parent=t.get("rid"), item=self._name(*item), fate="asked again",
                      directive=d.id, attempt=fails + 1, failed=fails, last=self._last(item, t),
                      next_wait_s=RETRY_WAITS[min(fails, len(RETRY_WAITS) - 1)] // 24,
                      why=f"{fails} ask{'s' if fails > 1 else ''} in a row not kept")
        t.update(fails=fails, had=have, f=f)

    def _last(self, item: tuple[int, int], t: dict) -> str:
        """What became of the item's last ask: started (placed or ordered) and then lost, or never started."""
        p = self.pending.get(item)
        return "never started" if p is not None and p[0] == t.get("rid") else "started, then lost"
