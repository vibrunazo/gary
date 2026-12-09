"""Macro decisions (layer L2, docs/CONTROL.md): what to build, train, research next.

  learned           the macro model (gary/policy/macro.py, ~14,000 pro TvZ games; Gary v0.2+):
                    whenever Gary is free to decide, the likeliest decision it can carry out now
                    (requirements built, a building free, a base free), then wait for the money.
                    Steerable by build style. What the posture forbids (L1) it never plans.
  one_base_defense  a scripted build a posture can switch to (v0.9's answer to an early pool): a
                    bunker at the ramp first, then depots ahead of production, marines and SCVs
                    nonstop, a second Barracks on spare money. It gives goals in the learned
                    macro's format, carried out the same way.
  ling_flood_defense  another (posture v6's answer to a zergling mass on its way): Barracks to 3, an
                    Academy and Stim, medics and firebats among the marines, depots ahead; SCVs
                    from what's left. (A stand-in for a strategy layer that picks a proven build:
                    the learned macro, seeing the zerglings, makes marines but adds no Barracks
                    and no Academy.)

The executor (L2b) carries the decisions out: a build task or a command task.
"""

from __future__ import annotations

import math
import random
from collections import Counter

import numpy as np

from gary import terran as T
from gary.agent.gary import Gary, Task
from gary.decision_log import LOG, top
from gary.policy.attribution import explain_macro
from gary.policy.macro import ACT_NAMES, MacroModel, MacroTracker

TRAIN, MORPH, BMORPH, BUILD, RESEARCH, UPGRADE, EXPAND = range(7)   # (ACT_NAMES' order)
# option parkyield: the parked builds that keep their money with the enemy at home (static defense, supply, the first
# producers of fighters)
DEFENSIVE_BUILDS = frozenset({"Bunker", "Missile Turret", "Creep Colony", "Sunken Colony", "Spore Colony", "Photon Cannon",
                              "Shield Battery", "Supply Depot", "Pylon", "Spawning Pool", "Barracks", "Gateway"})
TOWN_HALLS = {106, 131, 132, 133, 154}
WALK_AHEAD = 6                  # seconds: a building's worker sets out this much income before the money is there
MINING = 1.0                    # minerals a second an SCV mines (about)
GAS_MINING = 1.3                # gas a second a worker on gas brings (option gasahead; 3 on a main's geyser took 8 to 100
                                # in 21 s, DR299a3's replays: 1.46)
GOAL_TIMEOUT = 24 * 30          # a decision Gary can't afford or do within 30 s is dropped (twice that while what it
                                # waits for is on its way)
BANK_ESCAPE = 400               # minerals over which the waiting favorite no longer holds the macro (bank_escape)
DICE_FLOOR = 0.01               # decoder "dice": decisions less likely than this are never rolled
HOLD_FOR = 30 * 24              # option hold: a roll waited for this long at most
MIN_P = 0.05                    # never take a decision the model gives less than this: unlikely
                                # choices lead into states pros rarely reach, where it knows less
WAIT = {"kind": "wait"}         # plan(): possible, but not right now
ONE_OFF_BUILDINGS = {T.REFINERY, T.ACADEMY, T.EBAY, T.FACTORY, T.STARPORT, T.ARMORY, T.SCIENCE_FACILITY, T.COMSAT,
                     T.MACHINE_SHOP, T.CONTROL_TOWER, T.COVERT_OPS, T.PHYSICS_LAB}   # odds_mass: built once (or so)
# Zerg's one-offs (Gary-Z's mass): a tech building, Lair / Hive / Greater Spire, research, an upgrade, a hatchery
# or an expansion; and the buildings that open a tech path (option tech_min_p)
Z_ONE_OFF_BUILDINGS = {135, 141, 138, 136, 140, 139, 131}    # Den, Spire, Queen's Nest, Defiler Mound, Ultralisk Cavern,
                                                             # Evolution Chamber, Hatchery
Z_ONE_OFF_MORPHS = {132, 133, 137}                           # Lair, Hive, Greater Spire
TECH_PATH = {"Z": {135, 141, 138, 136, 140}}
FIRST_OPENING = 6 * 60 * 24            # until then the first producer's rule saves for one it can't build yet
FIRST_PRODUCER = {"T": T.RAX, "Z": 142}  # the building that makes the army first: by rax_by (option), else one is built
PACE_MAX = 10 * 24              # option pace: the longest wait for the next decision
# STOP-GAP (AGENTS.md) "The trunk goal's money kept": option trunkhold (docs/PROGRESS.md, human game 5): a trunk goal
# short of money its income pays for is kept up to TRUNK_WAIT (its Science Vessel, 225 gas, decided with 8 gas, was
# given up twice at 30 s, the gas taken by a Goliath and a tank meanwhile); one given up anyway has its money held from
# the build model's dice for TRUNK_HOLD_FOR
TRUNK_WAIT = 90 * 24
TRUNK_HOLD_FOR = 30 * 24
QUERY_EVERY = 12                # frames between the macro's looks at the model
GAS_EVERY = 3 * 24              # frames between its looks at the model's workers on gas (a model with a gas head)
WALK_PATH = 1.4                 # a walk to another base, against the straight line from the main
WALK_SEND = 2.0                 # seconds to pick and send its worker (the camera, a click)
PARK_AHEAD = 100                # option park: a building's worker sets out this many minerals short of its cost
NAT_BUNKER_ALONG = 0.45         # the natural's bunker: this far from its Command Center toward its way out
NAT_BUNKER_TILES = 5            # ...or this far toward the enemy where the natural has no choke
NAT_BUNKER_RETRY = 20 * 24


def describe(race, act: int, uid: int) -> str:
    """A decision's name in this race's (gary/race.py) words."""
    if act == TRAIN:
        return race.names.get(uid, f"unit {uid}")
    if act == RESEARCH:
        return race.tech_names.get(uid, f"tech {uid}")
    if act == UPGRADE:
        return race.upgrade_names.get(uid, f"upgrade {uid}")
    if act == EXPAND:
        return "expand"
    return race.names.get(uid, f"{ACT_NAMES[act]} {uid}")


class LearnedMacro:
    def __init__(self, g: Gary, model: MacroModel, style: int | None = None, builds: dict | None = None,
                 natural_bunker: bool = False, rax_by: int = 90 * 24,
                 decoder: str = "favorite", seed: int = 0, temperature: float = 1.0, park: bool = False,
                 pace: bool = False, tech_min_p: float | None = None, hatch_mass: float | None = None,
                 wait_min_p: float | None = None):
        self.g = g
        self.temperature = temperature                      # decoder "sample": the draw's temperature
        self.dice_t = 1.0                                   # decoder "dice": its odds raised to 1 / this (option dice07)
        self.draws: list[dict] = []                         # decoder "sample", or log: every decision (training)
        self.log = False                                    # training: log the favorite's decisions too
        self.force: tuple[int, int] | None = None           # training: (frame, decision) taken instead there
        self.rax_by = rax_by
        self.first_built = False                            # a first producer has stood (rax_by is the opening's only)
        # option (depots): a depot ahead of production, as the scripted builds do: started while each producer has
        # less than 2 supply left. Pros are almost never supply-blocked, so the model has hardly seen the state
        # and gives the depot under its floor once there: Gary-T was blocked in 42 of 48 games at 4-8 minutes, 437
        # of its 749 decisions while blocked "nothing it can do" (eval/why.py records, L5b)
        self.supply_ahead = False                           # (option depots; for Zerg an overlord: g.executor.supply_due)
        # option park (Gary-Z's): a decision the money doesn't cover yet, other than a larva's, is parked with its
        # money kept, and the larvae go on meanwhile (a decision at a time held every larva: 8 drones at 2:00)
        self.park = park
        self.saved: dict | None = None                      # the parked decision
        # STOP-GAP (AGENTS.md) option parkyield (#72): with enemy ground fighters at home, a parked build other than a
        # defensive one (DEFENSIVE_BUILDS) keeps its money from no fighter (its builder still waits at the spot)
        self.park_yield = False
        self.why_not: str | None = None                     # why plan's last None or WAIT (the records say it)
        # option pace (Gary-Z's): the next look at the model when the pros' next decision would come (the
        # model's timing head), a larva's decisions in bursts (pros spend a hatchery's larvae at once)
        self.pace = pace
        self.tech_min_p = tech_min_p                        # option: a tech path opened only on odds of this or more
        self.hatch_mass = hatch_mass                        # option: a town hall's odds summed to this (else odds_mass)
        self.wait_min_p = wait_min_p                        # option: while a decision waits, others at these odds
        # option hold (decoder dice): a roll that waits for supply or for its money (a larva's) stays the roll at the
        # next looks, and nothing else is taken meanwhile: the model's odds are of the pros' next decision, and rolling
        # again at every look (or taking the next doable one at 5%, wait_min_p) took a 7% Spawning Pool at 1:27 while
        # the drone waited for the overlord, nearly every game; the pros' natural at 1:38, gz1's at 2:06, and 13
        # drones at 4:00 to their 16 (round O6). A roll waiting for a larva still lets others by (wait_min_p): held
        # there too, the tech came late (a Lair by 7:00 in half the games, the pros' all; round G10)
        self.hold = False
        # option eggs: for a race whose production is in sight (Race.production_in_sight: the Zerg's eggs), its units in
        # production not added to the model's own counts, as the replays count them (gz1dev read 22 zerglings at 6:00
        # where its replay had 6 and 16 in eggs)
        self.eggs_seen = False
        # option unitcount: the model's own counts as the replays count them, a building's units queued behind the one
        # in training left out, the workers inside a gas building in (2 SCVs counted where the game trained 1, #50)
        self.count_first = False
        self.held: tuple[int, int] | None = None            # (the decision rolled and waited for, since)
        # units the model decided whose producer is busy, since when: up to one per producer of their kind (several
        # Marines wait for several Barracks), the macro deciding on meanwhile; trained as producers free up, and nothing
        # the model didn't decide (keep_busy, which trained idle producers' last unit again, made half of gt1's marines
        # at 10-20 minutes; removed 2026-10-23: rounds Q60a against B60a, the same results and gap without it)
        self.queued: list[tuple[tuple[int, int], int]] = []
        # buildings decided that wait for something on its way (a Protoss's Pylon warping in at the cannon's base, the
        # parked builders): the goal again once they can start, the macro deciding on meanwhile; held as the goal
        # instead, with nothing else decided, a cannon's Pylon alone cost gp1dev 2 minutes a game (DP247a)
        self.queued_builds: list[dict] = []
        self.queue_depth = 1                  # the model's waiting units queued per producer (option qdepth2: 2)
        self.wait_builds = False              # option comingbuild: a building waits for what it needs being built too
        self.trunk_hold = False               # option trunkhold (TRUNK_WAIT)
        self.held_for: dict | None = None     # trunkhold: a trunk goal given up for money: its name, cost, item, until
        self.save_coming = False              # option savecoming: a goal its income pays for within the timeout is on its way
        self.gas_ahead = False                # option gasahead: a building's worker sets out ahead of its gas too
        # option rethink: a unit decided whose producers' queues are full isn't held as the goal (the model wasn't
        # asked again while it waited, so it never added production with the bank: the bank escape covered for that);
        # the model is asked again at its next look
        self.rethink = False
        # option nosave: a goal the money doesn't cover yet (even with its builder walking ahead) isn't held either;
        # the model is asked again at its next look (with dice, gt1dev's drawn buildings held the macro while they
        # saved, the Command Center idle: 18.8 SCVs at 5:00, the pros' 25.3)
        self.nosave = False
        # STOP-GAP (AGENTS.md): with more than BANK_ESCAPE minerals, anything Gary can do now is taken while the
        # model's favorite waits (option nobank: off; the model reads its minerals)
        self.bank_escape = True
        self.caps_on = True                   # the pros' caps per minute (AGENTS.md register; option nocaps: off)
        self.decoder = decoder                              # "favorite" (the most likely), "dice" or "sample"
        self.rng = random.Random(seed)
        self.natural_bunker = natural_bunker
        self.next_nat_bunker = 0
        self._nat_bunker_spot = None
        self.model = model
        self.tracker = MacroTracker(model.spec, g.slot, style, getattr(g.map, "hash", None), g.matchup)
        self.goal: dict | None = None
        self.next_query = 0
        self.gas_target: int | None = None                  # the model's workers on gas (None: three a gas building)
        self.next_gas = 0
        self.gas_waits = False                               # option gaswaits
        self.decisions: list[tuple[int, str, float]] = []   # (frame, decision, model probability)
        self.failed_until: dict[tuple[int, int], int] = {}  # decision -> frame it may be tried again
        self.builds = builds or {}                         # posture's build name -> scripted build
        # expand_mass: the model's odds of expanding summed over the decisions Gary took since its last
        # expansion; at this much, the next decision is the expansion (None: off). The favorite never
        # is: after the natural the model gives it 2-4% a decision, never the likeliest, though pros
        # take a third base in 86% of TvZ games of 15 min+ (median 12.9 min) and Gary in almost none
        self.expand_mass: float | None = None
        self.shadow = None                                  # gary/agent/shadow.py (option shadow): log-only
        self.answers = None                                 # answers.py Answers (option answers): the zerg's plan answered
        self.trunk = None                                   # gary/agent/trunk.py Trunk (option trunk): the directives' goals
        self.card = None                                    # gary/agent/card_macro.py CardPlan (Arm B: options armb, strict)
        self.scouting = None                                # gary/agent/scouting.py ScanSampler (option scansample)
        self.comsat_due = None                              # gary/agent/scouting.py ComsatDue (option comsatdue)
        self.expand_odds = 0.0
        # odds_mass (option mass): the same for every one-off decision (a tech building, an add-on, research,
        # an upgrade): its odds summed over the decisions taken while it was possible; at this much it is the
        # next decision. Taking the favorite each time never gets to them: held-out, the model's first
        # Factory by 8:00 came in 4% of games against the pros' 62%; in human game 3 the Refinery came at 7:26
        # and the Academy at 7:39 (pros ~4:10) with odds of 4-11% a decision for minutes
        self.odds_mass: float | None = None
        self.one_off = [k for k, (act, uid) in enumerate(model.spec.decisions) if self._one_off(act, uid)]
        self.odds: dict[int, float] = {}                    # one-off decision -> its odds summed since possible
        self.p_expand = 0.0                                 # the model's odds of expanding at its last query
        self.halls = 0                                      # Command Centers Gary has had, built or building

    def _one_off(self, act: int, uid: int) -> bool:
        """A decision made once in a while (option mass sums its odds)."""
        if self.g.race.letter == "Z":
            return act in (RESEARCH, UPGRADE, EXPAND) or (act == BMORPH and uid in Z_ONE_OFF_MORPHS) or \
                (act == BUILD and uid in Z_ONE_OFF_BUILDINGS)
        return act in (RESEARCH, UPGRADE) or (act == BUILD and uid in ONE_OFF_BUILDINGS)

    def step(self, obs: dict, mine: list[dict], done: list[dict], me: dict) -> None:
        g = self.g
        if self.card is not None:
            g._mine, g._me = mine, me              # (the card's reserve, read by Gary.committed())
            self.card.start(mine)
        if self.shadow is not None:
            self.shadow.step(obs, mine, me)
        if self.trunk is not None:
            self.trunk.step(obs, mine, me)
        g.look_for_enemy_main(obs)
        g.executor.take_back_refused()
        if g.hi.frame >= self.next_gas and self.model.net.gas is not None:   # (asked on its own clock: a goal waiting
            self.next_gas = g.hi.frame + GAS_EVERY                           # for its money is when pros pull off gas)
            tracker = None
            if self.gas_waits and (waiting := [d for d in (self.goal, self.saved) if d is not None]):
                # (option gaswaits: the decisions waiting for their money read as decided, as a pro's would be: a
                # Lair parked for its gas read as no Lair, and pros without one at 3:00 pull off gas, #51)
                tracker = self.tracker.copy()
                for d in waiting:
                    tracker.note_decision(d["act"], d["id"], obs["frame"])
            target = self.model.gas_target(self.model_inputs(obs, mine, tracker))
            if target != self.gas_target:
                LOG.decision(g.hi.side, "gas", g.hi.frame, f"{target} workers on gas", inputs={"m": me["minerals"], "gas": me["gas"]},
                             by="model: the macro model's gas head")
            self.gas_target = target
        build = self.builds.get(g.posture.build) if g.posture.build else None
        if build is not None:
            if build.first(obs, mine, done, me):
                return
            if self.goal is None:
                self.goal = build.next_goal(obs, mine, done, me)
                if self.goal is None and not getattr(build, "falls_through", False):
                    return
                if self.goal is not None:           # (else the learned macro goes on, under the posture's filters)
                    g.say(f"next: {self.goal['name']} ({build.label})")
                    LOG.decision(g.hi.side, "macro", g.hi.frame, self.goal["name"], inputs=self._seen(obs, mine, me),
                                 by=f"posture's build: {build.label}")
        if self.natural_bunker and self._natural_bunker(mine, me):
            return
        if self.scouting is not None:              # (option scansample: scans at the pros' timings, gary/agent/scouting.py)
            self.scouting.look(obs)
            if self.goal is None and g.task is None and self.scouting.step(mine):
                return
        if self.answers is not None:
            self.answers.observe(obs)
            if self.scouting is None and self.goal is None and g.task is None and self.answers.tech_scan(mine):
                return
            if self.goal is None and (goal := self.answers.next_goal(obs, mine, done, me)) is not None:
                self.goal = goal
                g.say(f"next: {goal['name']}")
                LOG.decision(g.hi.side, "macro", g.hi.frame, goal["name"], inputs=self._seen(obs, mine, me),
                             by="rule: an answer to the zerg's plan (answers.py)")
        if self.comsat_due is not None:            # (option comsatdue: the first Comsat at the pros' minute, scouting.py)
            self.comsat_due.observe(obs, mine)
            if self.goal is None and (goal := self.comsat_due.next_goal(obs, mine, done, me)) is not None:
                self.goal = goal
                g.say(f"next: {goal['name']}")
                LOG.decision(g.hi.side, "macro", g.hi.frame, goal["name"], inputs=self._seen(obs, mine, me),
                             by=f"rule: comsatdue (the pros' bio Comsat, due at {self.comsat_due.due:.2f} min)")
        if self.trunk is not None and self.goal is None and                 (goal := self.trunk.next_goal(obs, mine, done, me)) is not None:
            self.goal = goal
            g.say(f"next: {goal['name']}")
            r = LOG.decision(g.hi.side, "macro", g.hi.frame, goal["name"], inputs=self._seen(obs, mine, me),
                             by=f"trunk: {goal['directive']} (pros {goal['p_pro']:.0%} of {goal['n_pro']} games)")
            goal["rid"] = LOG.link(r, goal["parent"])["id"]
            self.trunk.decided(goal, r, mine)
            if self.held_for is not None and self.held_for["item"] == (goal["act"], goal["id"]):
                self.held_for = None                    # (trunkhold: asked again, it is the goal: its money is its own)
        if self.card is not None and (self.goal is None or self.card.mode == "strict" and "card" not in self.goal
                                      and "directive" not in self.goal and not self.card.adopt(self.goal, mine)):
            # (Arm B: a due milestone of the card, after the trunk's directives; in strict mode in place of the model's
            # own goal that waits)
            if (goal := self.card.next_goal(obs, mine, done, me)) is not None:
                if self.goal is not None:
                    LOG.order(g.hi.side, g.hi.frame, self.goal["name"], "dropped", "the card's milestone is due (strict)",
                              by="macro", parent=self.goal.get("rid"))
                self.goal = goal
                g.say(f"next: {goal['name']}")
                m = goal["card"]
                r = LOG.decision(g.hi.side, "macro", g.hi.frame, goal["name"], inputs=self._seen(obs, mine, me),
                                 by=f"card: {self.card.card_id}, {m[0]} #{m[1]} due at {goal['due_s']:.0f} s "
                                    f"({self.card.mode})")
                goal["rid"] = LOG.link(r, self.card.rid)["id"]
        self._learned(obs, mine, done, me)

    def _replaced(self, by: str) -> None:
        """A goal of the trace's (a trunk item, a card milestone: it has a record id) taken over by a rule: its end in
        the records (the execution join, eval/trunk_join.py: unwritten, a silent drop)."""
        if self.goal is not None and self.goal.get("rid"):
            LOG.order(self.g.hi.side, self.g.hi.frame, self.goal["name"], "dropped", f"replaced by {by}", by="macro",
                      parent=self.goal["rid"])
            self._hold(self.goal, f"replaced by {by}")

    def _natural_bunker(self, mine: list[dict], me: dict) -> bool:
        """A bunker at the natural once Gary takes it. Pro TvZ Terrans that expand by 5:00 build one
        within 2:30 of the Command Center in about half the games (50-60% on every open map; 19% on
        Colosseum II, where they wall), a median 35-56 s after it; about 5 tiles from the CC, 45% of
        the way to the natural's way out (data/interim/build_orders.jsonl; replays at 5:30)."""
        g = self.g
        nat = g.natural.center
        if g.hi.frame < self.next_nat_bunker or g.task is not None:
            return False
        if not any(u["type"] in g.race.town_halls and math.dist((u["x"], u["y"]), nat) < 4 * 32 for u in mine) or \
                not any(u["type"] == T.RAX and u["completed"] for u in mine):
            return False
        if any(u["type"] == T.BUNKER and math.dist((u["x"], u["y"]), nat) < 8 * 32 for u in mine) or \
                any(r == T.BUNKER for r, *_ in g.reserved):
            return False
        if me["minerals"] - g.committed() < g.race.costs[T.BUNKER][0]:
            return False
        self.next_nat_bunker = g.hi.frame + NAT_BUNKER_RETRY
        g.task = Task("build", T.BUNKER, "natural", data={"near": self.nat_bunker_spot(), "level_at": nat},
                      started=g.hi.frame, by="natural bunker")
        g.say("builds a bunker at the natural")
        return True

    def nat_bunker_spot(self) -> tuple[int, int]:
        """Where the natural's bunker goes: NAT_BUNKER_ALONG of the way from its Command Center to its
        way out (the frontier of the main and the natural, from map knowledge), or NAT_BUNKER_TILES
        toward the nearest enemy start where the natural is open ground."""
        if self._nat_bunker_spot is None:
            from gary.walls import frontier
            g = self.g
            nat, main = g.natural.center, g.main.center
            full = g.hi.game.observe()
            fr = frontier(g.hi.game, {**full, "units": [u for u in full["units"] if u["owner"] == 11]},
                          [main, nat], list(g.enemy_starts)) \
                    if g.enemy_starts and getattr(g.hi.game, "terrain", None) is not None else None
            if fr and fr["openings"] and not fr["open"]:
                op = min(fr["openings"], key=lambda o: math.dist((o.x, o.y), nat))
                self._nat_bunker_spot = (int(nat[0] + (op.x - nat[0]) * NAT_BUNKER_ALONG),
                                         int(nat[1] + (op.y - nat[1]) * NAT_BUNKER_ALONG))
            else:
                to = min(g.enemy_starts, key=lambda s: math.dist(s, nat)) if g.enemy_starts else main
                d = math.dist(to, nat) or 1
                self._nat_bunker_spot = (int(nat[0] + (to[0] - nat[0]) / d * NAT_BUNKER_TILES * 32),
                                         int(nat[1] + (to[1] - nat[1]) / d * NAT_BUNKER_TILES * 32))
        return self._nat_bunker_spot

    def first_producer_due(self, frame: int, have: int, race: str, plannable) -> bool:
        """STOP-GAP (AGENTS.md, the first producer by a time). The first-producer rule (rax_by) is due: none stands or
        is on its way (have 0), the frame is past rax_by and in the opening (before FIRST_OPENING), and none has stood yet
        this game; but for the Terran's, only one Gary can plan now (plannable(): a Zerg with its Pool killed and no drone free set the goal and dropped it 459 times in 15 s,
        round G5). The opening's only, every race (#68: a live game's only Barracks destroyed at 14:08 set it as the goal
        at 14:12, mid-collapse; IB306a and IN307a set it after 6:00 18 and 49 times for the Terran, 91 and 98 for the
        Zerg): a rebuild later is the macro model's decision, as the pros' is."""
        if have:
            self.first_built = True
            return False
        return self.rax_by <= frame < FIRST_OPENING and not self.first_built and (race == "T" or plannable())

    def _learned(self, obs: dict, mine: list[dict], done: list[dict], me: dict) -> None:
        g = self.g
        hi = g.hi
        # a Barracks by 1:30: pro TvZ Terrans order their first one at a median of 1:28, 95% by
        # 1:39 (data/interim/build_orders.jsonl; 2% build a CC first). Without one nothing holds
        # an early pool: the bunker needs it (4 of v0.11's 9 losses to a 9-pool)
        # (a second by 3:45, as the pros of the standard style have it at 3:31, lost 12 of 144 to the
        # replayed pros, 8 without)
        # (Zerg: a Spawning Pool by 2:45; one that didn't go up at 2:50 got the model's 1-4% odds after, and a
        # Zerg without one sat on 2,000 minerals with no army to 8:25: round G1)
        first = FIRST_PRODUCER.get(g.race.letter)
        rax = sum(1 for u in mine if u["type"] == first) + sum(1 for r, *_ in g.reserved if r == first) + g.building(first) \
            if self.rax_by is not None and first is not None else 1
        if (self.goal is None or self.goal["id"] != first) and \
                self.first_producer_due(hi.frame, rax, g.race.letter,
                                        lambda: self.plan(BUILD, first, obs, mine, done, me) not in (None, WAIT)):
            # (and one can be built now: a Zerg with its Pool killed and no drone free set the goal and dropped it
            # 459 times in 15 s, its macro held: round G5; a Terran too after the opening: with its Barracks all
            # destroyed, in 15 of the 96 games of rounds R50a+b, all lost, it set the goal 7 to 2,955 times a game)
            fname = describe(g.race, BUILD, first)
            self._replaced(f"rule: a {fname} by {self.rax_by // 24 // 60}:{self.rax_by // 24 % 60:02d}")
            self.goal = {"act": BUILD, "id": first, "p": 1.0, "since": hi.frame, "name": fname}
            g.say(f"next: {fname} (none by {self.rax_by // 24 // 60}:{self.rax_by // 24 % 60:02d})")
            LOG.decision(g.hi.side, "macro", hi.frame, fname, inputs=self._seen(obs, mine, me),
                         by=f"rule: a {fname} by {self.rax_by // 24 // 60}:{self.rax_by // 24 % 60:02d}")
        if self.supply_ahead and (self.goal is None or self.goal["id"] != g.race.supply_provider) and me["supply_max"] < 200 \
                and (due := g.executor.supply_due(obs, mine, done, me)) is not None:
            act, by, uncapped = due
            name = describe(g.race, act, g.race.supply_provider)
            self._replaced(f"supply ahead: {name}")
            self.goal = {"act": act, "id": g.race.supply_provider, "p": 1.0, "since": hi.frame, "name": name}
            if uncapped:
                self.goal["uncapped"] = True
            g.say(f"next: {name} (ahead of production)")
            LOG.decision(g.hi.side, "macro", hi.frame, name, inputs=self._seen(obs, mine, me), by=by)
        limit = TRUNK_WAIT if self.goal and self.goal.get("trunk_wait") else \
            GOAL_TIMEOUT * (2 if self.goal and self.goal.get("coming") else 1)
        if self.goal and hi.frame - self.goal["since"] > limit:
            g.say(f"gives up on {self.goal['name']}")
            LOG.order(g.hi.side, hi.frame, self.goal["name"], "dropped",
                      f"not carried out in {(limit if self.goal.get('trunk_wait') else GOAL_TIMEOUT) // 24} s", by="macro",
                      parent=self.goal.get("rid"))
            self._hold(self.goal, f"not carried out in {limit // 24} s")
            self.goal = None
        if self.held_for is not None and hi.frame >= self.held_for["until"]:
            self.held_for = None
        if self.saved is not None and hi.frame - self.saved["since"] > GOAL_TIMEOUT:
            g.say(f"gives up on {self.saved['name']}")
            LOG.order(g.hi.side, hi.frame, self.saved["name"], "dropped", f"parked: not carried out in {GOAL_TIMEOUT // 24} s",
                      by="macro", parent=self.saved.get("rid"))
            self.saved = None
        if self.goal is None and self.saved is not None and self._affordable(self.saved, obs, mine, done, me, own=True):
            self.goal, self.saved = self.saved, None            # (its money is there: it goes first)
            LOG.decision(g.hi.side, "macro", hi.frame, self.goal["name"], self.goal["p"], inputs=self._seen(obs, mine, me),
                         by="parked", then="unparked: its money is there")
        halls = sum(1 for u in mine if u["type"] in g.race.town_halls)
        if halls > self.halls:
            self.expand_odds = 0.0          # (only once one stands: a Command Center that didn't start is asked again)
        self.halls = halls
        if self._train_queued(obs, mine, done, me):
            return
        if self.goal is None:
            if hi.frame < self.next_query:
                return
            self.next_query = hi.frame + QUERY_EVERY
            # the most likely decision Gary can carry out now; if none can, wait for the most
            # likely one that only needs a busy building to free up
            x = self.model_inputs(obs, mine)
            probs, secs = self.model.probs(x)
            if self.pace:
                self.next_query = hi.frame + int(min(PACE_MAX, max(QUERY_EVERY, float(secs[0]) * 24)))
            pick = waiting = waiting_why = None
            # (the record: the model's top odds, what it saw, the options ahead of the choice and why they were
            # passed over; gary/decision_log.py)
            name = lambda k: describe(g.race, *self.model.spec.decisions[k])
            over: list[list] = []

            def record(k, by, then=None):
                LOG.decision(g.hi.side, "macro", hi.frame, None if k is None else name(k),
                             None if k is None else float(probs[0, k]), top(name, probs[0]),
                             self._seen(obs, mine, me), by, over[:8], then,
                             why=explain_macro(self.model, x, k) if k is not None else None)
            if self.decoder == "sample":
                # training (docs/CONTROL.md step 7): a draw at the temperature among the decisions Gary
                # can carry out now or soon (a busy building), logged with what it was drawn from
                cands = [k for k in np.argsort(-probs[0]) if probs[0, k] >= DICE_FLOOR
                         and self.plan(*self.model.spec.decisions[k], obs, mine, done, me) is not None]
                if not cands:
                    return
                q = np.power(probs[0, cands].astype(np.float64), 1.0 / self.temperature)
                k = int(cands[int(self.rng.choices(range(len(cands)), weights=(q / q.sum()).tolist())[0])])
                self.draws.append({"frame": hi.frame, "x": x[0], "cands": [int(c) for c in cands], "k": k})
                act, uid = self.model.spec.decisions[k]
                self.goal = {"act": act, "id": uid, "p": float(probs[0, k]), "since": hi.frame, "name": describe(self.g.race, act, uid)}
                g.say(f"next: {self.goal['name']} ({self.goal['p']:.0%}, drawn)")
                record(k, f"sample (temperature {self.temperature:g})")
                return
            if self.decoder == "dice":
                # roll the model's odds rather than always take the favorite: a weighted shuffle,
                # then the first decision Gary can carry out (Factories, Starports, Engineering Bays
                # are a few percent each ask: the favorite, almost always a unit, never let them
                # come on time; on the pros' own states, a Factory by 8:00 in 4% of games against
                # their 62%, rolled 63%)
                w = probs[0]
                if self.dice_t != 1.0:
                    w = w ** (1.0 / self.dice_t)
                    w = w / w.sum()
                order = [k for _, k in sorted(((self.rng.random() ** (1 / w[k]), k) for k, p in enumerate(probs[0])
                                               if p >= DICE_FLOOR and w[k] > 0), reverse=True)]
                floor = DICE_FLOOR
                if self.hold and self.held is not None:
                    if hi.frame - self.held[1] < HOLD_FOR and probs[0, self.held[0]] >= DICE_FLOOR:
                        order = [self.held[0]] + [k for k in order if k != self.held[0]]
                    else:
                        self.held = None
            else:
                order, floor = np.argsort(-probs[0]), MIN_P
            k_exp = self.model.spec.decisions.index(next(d for d in self.model.spec.decisions if d[0] == EXPAND))
            self.p_expand = float(probs[0, k_exp])
            # (from the third base on: forced at 4:00-6:00 as Gary held one base under pressure, the natural
            # cost 7 games of 432; the model takes the natural itself)
            if (self.expand_mass is not None and self.expand_odds >= self.expand_mass and self.halls >= 2
                    and not self._build_queued(*self.model.spec.decisions[k_exp])
                    and self.plan(*self.model.spec.decisions[k_exp], obs, mine, done, me) is not None):
                act, uid = self.model.spec.decisions[k_exp]
                self.goal = {"act": act, "id": uid, "p": float(probs[0, k_exp]), "since": hi.frame, "name": describe(self.g.race, act, uid)}
                g.say(f"next: expand ({self.expand_odds:.2f} expansions' odds since the last)")
                record(k_exp, f"rule: expansion odds summed to {self.expand_odds:.2f} since the last")
                return
            if self.odds_mass is not None:
                due = [(self.odds[k], k) for k in self.one_off if self.odds.get(k, 0.0) >= self._mass_of(k)]
                for mass, k in sorted(due, reverse=True):
                    if self.card is not None and self.card.mask(*self.model.spec.decisions[k], float(probs[0, k]),
                                                                True, mine):
                        continue                    # (Arm B: off the card, as the dice's mask below)
                    plan = self.plan(*self.model.spec.decisions[k], obs, mine, done, me)
                    if plan is not None and plan is not WAIT:
                        act, uid = self.model.spec.decisions[k]
                        self.goal = {"act": act, "id": uid, "p": float(probs[0, k]), "since": hi.frame, "name": describe(self.g.race, act, uid)}
                        self.odds[k] = 0.0
                        g.say(f"next: {self.goal['name']} ({mass:.2f} odds summed since it was possible)")
                        record(k, f"rule: its odds summed to {mass:.2f} since it was possible")
                        return
            if self.force is not None and hi.frame >= self.force[0]:
                # a branch (train/macro_rl.py): another decision at this moment of the same game
                k = self.force[1]
                self.force = None
                if self.plan(*self.model.spec.decisions[k], obs, mine, done, me) is not None:
                    act, uid = self.model.spec.decisions[k]
                    self.goal = {"act": act, "id": uid, "p": float(probs[0, k]), "since": hi.frame, "name": describe(self.g.race, act, uid)}
                    g.say(f"next: {self.goal['name']} ({self.goal['p']:.0%}, forced)")
                    record(k, "forced (a branch)")
                    return
            if self.log:
                cands = [int(c) for c in order if probs[0, c] >= floor
                         and self.plan(*self.model.spec.decisions[c], obs, mine, done, me) is not None]
                logged = {"frame": hi.frame, "x": x[0], "cands": cands}
                self.draws.append(logged)
            for k in order:
                if probs[0, k] < floor:
                    break
                floor_one_off = getattr(g.posture, "one_off_min_p", None)
                if floor_one_off is not None and self._one_off(*self.model.spec.decisions[k]) and probs[0, k] < floor_one_off:
                    over.append([name(k), f"rule: the posture: a one-off under {floor_one_off:.0%}"])
                    continue
                if self.card is not None and (why := self.card.mask(*self.model.spec.decisions[k], float(probs[0, k]),
                                                                    self._one_off(*self.model.spec.decisions[k]), mine)):
                    over.append([name(k), f"rule: {why}"])
                    self.card.masked += 1
                    continue
                if self.tech_min_p is not None and self.model.spec.decisions[k][0] == BUILD \
                        and self.model.spec.decisions[k][1] in TECH_PATH.get(g.race.letter, ()) and probs[0, k] < self.tech_min_p:
                    over.append([name(k), f"rule: a tech path under {self.tech_min_p:.0%}"])
                    continue
                plan = self.plan(*self.model.spec.decisions[k], obs, mine, done, me)
                if self.park and isinstance(plan, dict) and plan is not WAIT:
                    act, uid = self.model.spec.decisions[k]
                    affordable = self._affordable({"act": act, "id": uid}, obs, mine, done, me, plan=plan)
                    if g.executor.burst(act, uid) and not affordable:
                        # (a larva's the money doesn't cover yet: no goal, the dice again at the next look, as
                        # Gary-Z's; held as the goal until the money came, nothing else was rolled meanwhile: 32
                        # decisions a game in the first 4 minutes to Gary-Z's 83, the Extractor at 3:05 to 1:22)
                        if self.hold and self.held is None:
                            self.held = (k, hi.frame)
                        record(None, "dice" if self.decoder == "dice" else "favorite", f"waits: {name(k)} needs money")
                        return
                    # (a unit trained from a building isn't parked: it is the goal until its money comes, or queued for
                    # its busy building; a Zealot parked while its Gateway was busy was never unparked, Gary-P)
                    if not g.executor.burst(act, uid) and act != TRAIN and not affordable:
                        if self.saved is None:
                            self.saved = {"act": act, "id": uid, "p": float(probs[0, k]), "since": hi.frame,
                                          "name": describe(g.race, act, uid)}
                            over.append([name(k), "parked for its money"])
                            record(k, "dice" if self.decoder == "dice" else "favorite", "parked for its money")
                        else:
                            over.append([name(k), "one already parked: meanwhile only larvae"])
                        continue
                if plan is WAIT and self._build_queued(*self.model.spec.decisions[k]):
                    over.append([name(k), "queued already: waits for what is on its way"])
                    continue
                if plan is WAIT:
                    over.append([name(k), f"waits: {self.why_not or 'its building is busy'}" if waiting is None
                                 else f"also waits: {self.why_not or 'its building is busy'}"])
                    if waiting is None:
                        waiting, waiting_why = k, self.why_not or "its building is busy"
                        if self.hold and waiting_why.startswith("supply"):
                            if self.held is None:
                                self.held = (k, hi.frame)
                            break
                elif plan is not None and (held := self._held_digs(plan, me)):
                    over.append([name(k), held])
                    continue
                elif plan is not None:
                    # something doable now, unless the likelier decision is worth waiting for
                    # (a pro saves for the expansion rather than spend on whatever is possible)
                    if self.wait_min_p is not None and waiting is not None:
                        # (option wait_min_p, Gary-Z's: meanwhile anything at these odds; half the waited one's kept
                        # every Extractor behind the drones a larva was awaited for, to 3:15 against Gary-Z's 1:20)
                        if probs[0, k] >= self.wait_min_p:
                            pick = k
                            break
                        over.append([name(k), f"rule: under {self.wait_min_p:.0%} while {name(waiting)} waits"])
                        continue
                    if waiting is None or probs[0, k] >= 0.5 * probs[0, waiting]                             or (self.bank_escape and me["minerals"] > BANK_ESCAPE):
                        pick = k
                    else:
                        over.append([name(k), f"under half the odds of {name(waiting)}, which it waits for"])
                    break
                else:
                    over.append([name(k), f"can't now: {self.why_not}" if self.why_not else "can't now"])
            if self.park and pick is None and waiting is not None and g.executor.burst(*self.model.spec.decisions[waiting]):
                # (a larva awaited: no goal, the dice again at the next look, as Gary-Z's; held as the goal, nothing
                # else was rolled until a larva came: 5 rolls at 1:00-1:30 to Gary-Z's 7, half its Extractors)
                record(None, "dice" if self.decoder == "dice" else "favorite", f"waits: {waiting_why} for {name(waiting)}")
                return
            k = pick if pick is not None else waiting
            if k is not None:
                self.held = None                                # (taken: the next roll is a new one)
            if self.log:
                logged["k"] = None if k is None else int(k)
            record(k, "dice" if self.decoder == "dice" else "favorite",
                   f"waits: {waiting_why}" if k is not None and pick is None else None if k is not None else
                   "nothing it can do now")
            if k is None:
                return
            act, uid = self.model.spec.decisions[k]
            self.goal = {"act": act, "id": uid, "p": float(probs[0, k]), "since": hi.frame,
                         "name": describe(self.g.race, act, uid)}
            if self.pace and g.executor.burst(act, uid):
                self.next_query = hi.frame + QUERY_EVERY      # (a larva's: the next soon, as pros spend them at once)
            self.expand_odds += float(probs[0, k_exp])
            if self.odds_mass is not None:              # (summed per decision taken, while possible or waiting)
                for j in self.one_off:
                    if j == k:
                        self.odds[j] = 0.0
                    elif probs[0, j] >= 0.01 and self.plan(*self.model.spec.decisions[j], obs, mine, done, me) is not None:
                        self.odds[j] = self.odds.get(j, 0.0) + float(probs[0, j])
            g.say(f"next: {self.goal['name']} ({self.goal['p']:.0%})")
        goal = self.goal
        plan = self.plan(goal["act"], goal["id"], obs, mine, done, me, capped=not goal.get("uncapped"))   # still possible?
        if plan is None:
            LOG.order(g.hi.side, hi.frame, goal["name"], "dropped", "no longer possible", by="macro", parent=goal.get("rid"))
            self.goal = None
            return
        if plan is WAIT:                    # e.g. the building is still busy: wait for it
            # (what it waits for on its way, a Pylon warping in: kept twice as long; dropped at 30 s, Gary-P's
            # gateway-first Gateway, decided at 0:45 as its Pylon was placed, was given up 2 s before the power came
            # and decided again later: placed at 1:33, the pros' 1:13, round PL212a)
            goal["coming"] = g.executor.wait_coming
            same = sum(1 for k, _ in self.queued if k == (TRAIN, goal["id"]))
            room = sum(1 for u in mine if u["type"] == g.race.producer.get(goal["id"]) and u["completed"])
            if goal["act"] == TRAIN and same < max(1, room) * self.queue_depth:
                # a unit whose producer is busy is decided now and trained when it frees up, and
                # the next decision comes meanwhile (as pros queue the SCV and send the depot's
                # builder: one decision at a time held the 9th SCV's depot 12 s behind it)
                self.queued.append(((TRAIN, goal["id"]), hi.frame))
                if goal.get("rid"):
                    LOG.order(g.hi.side, hi.frame, goal["name"], "queued", "its producer busy: trained when it frees up",
                              by="macro", parent=goal["rid"])
                self.tracker.note_decision(TRAIN, goal["id"], obs["frame"])
                self.decisions.append((hi.frame, goal["name"], goal["p"]))
                self.goal = None
            elif goal["act"] == TRAIN and self.rethink:
                LOG.order(g.hi.side, hi.frame, goal["name"], "dropped", "its buildings' queues are full: asked again",
                          by="macro", parent=goal.get("rid"))
                self.goal = None
            elif goal["act"] in (BUILD, EXPAND):
                # (a building waiting for what is on its way is queued as a unit for its busy producer: its money kept,
                # the goal again once it can start, dropped at twice GOAL_TIMEOUT from its decision)
                goal.setdefault("decided", goal["since"])
                self.queued_builds.append(goal)
                LOG.order(g.hi.side, hi.frame, goal["name"], "waiting", f"queued: {self.why_not or 'what it needs is on its way'}",
                          by="macro", parent=goal.get("rid"))
                self.goal = None
            return
        minerals, gas = plan["cost"]
        kept_m, kept_g = self._kept_cost(before=goal.get("card"))
        budget = me["minerals"] - g.committed() - kept_m
        if goal.get("card") is not None and self.card is not None:
            # (a card milestone yields only to the ones before it, not to the money held for those after: style 3's
            # Factory, its 100 gas there at 2:40, waited for the Starport's 100 more held from 2:45, dropped at 30 s and
            # placed at once when decided again, DR299a3 Fighting Spirit)
            budget += self.card.reserve()[0] - self.card.reserve(before=goal["card"])[0]
        # a building's worker sets out WALK_AHEAD seconds of income early: it walks while the money comes
        workers = sum(1 for u in mine if u["type"] == g.race.worker)
        walk_s = max(WALK_AHEAD, self._walk_s(plan)) if plan["kind"] == "build" else 0
        walk_ahead = int(walk_s * MINING * workers)
        if self.park and plan["kind"] == "build":
            # (Gary-Z's: its drone sets out at the cost less PARK_AHEAD, the larvae going on meanwhile; held until
            # 6 s of income short, nothing else decided, the second hatchery came by 4:00 in 13 of 32 games, 21)
            walk_ahead = max(walk_ahead, PARK_AHEAD)
        if budget < minerals - walk_ahead or me["gas"] + self.gas_lead(plan) - kept_g < gas:
            if self.nosave:
                self.goal = None
            elif self.save_coming and me["gas"] - kept_g >= gas and \
                    minerals - walk_ahead - budget <= MINING * workers * GOAL_TIMEOUT / 24:
                # (its money on its way: kept twice as long, as for a Pylon warping in; a Nexus decided with 24-208
                # minerals was given up at 30 s with 184-270 in 6 of 48 PvZ games, the pros saving 35-45 s for it, #16)
                goal["coming"] = True
            if self.trunk_hold and goal.get("directive"):
                self._trunk_wait(goal, minerals - walk_ahead - budget, gas - (me["gas"] + self.gas_lead(plan) - kept_g),
                                 workers)
            return
        if plan.get("first"):
            # (what the decided building needs at its base first, a Protoss's Pylon where it was placed: built now, the
            # building kept as the goal and waiting for it)
            uid = plan["unit"]
            name = describe(g.race, BUILD, uid)
            g.task = Task("build", uid, plan["where"], data={**plan.get("data", {}), "decision": (BUILD, uid),
                                                             "decided": goal["since"]},
                          started=hi.frame)
            LOG.decision(g.hi.side, "macro", hi.frame, name, inputs=self._seen(obs, mine, me),
                         by=f"executor: for the {goal['name']} at its base")
            self.tracker.note_decision(BUILD, uid, obs["frame"])
            self.decisions.append((hi.frame, name, goal["p"]))
            goal.update(since=hi.frame, coming=True)
            return
        if plan["kind"] == "build":
            data = {**plan.get("data", {}), "decision": (goal["act"], goal["id"]), "decided": goal["since"]}
            if "near" in goal:                  # a goal that names its base and spot (answers.py turrets)
                data.update(near=goal["near"], level_at=goal.get("level_at"), avoid=goal.get("avoid"))
            g.task = Task("build", goal["id"], goal.get("where", plan["where"]), data=data, started=hi.frame)
        else:
            g.task = Task(plan["kind"], data=plan, started=hi.frame)
            g.spend(minerals)
        self.tracker.note_decision(goal["act"], goal["id"], obs["frame"])
        self.decisions.append((hi.frame, goal["name"], goal["p"]))
        if goal.get("rid"):
            LOG.order(g.hi.side, hi.frame, goal["name"], "handed", f"to the hands: {plan['kind']}", by="macro",
                      parent=goal["rid"])
        self.goal = None

    def _trunk_wait(self, goal: dict, m_short: float, g_short: float, workers: int) -> None:
        """Option trunkhold: a trunk goal short of money is kept up to TRUNK_WAIT from its decision while the income
        pays its shortfall within the time left (minerals by MINING a worker, gas by GAS_MINING a worker on gas); said
        once in the records (an order "waiting")."""
        g = self.g
        left = (TRUNK_WAIT - (g.hi.frame - goal["since"])) / 24
        on_gas = sum(len(s) for s in getattr(g, "gas_workers", {}).values())
        m_in, g_in = MINING * workers * left, GAS_MINING * on_gas * left
        if left > 0 and max(0.0, m_short) <= m_in and max(0.0, g_short) <= g_in:
            if not goal.get("trunk_wait"):
                goal["trunk_wait"] = True
                short = " and ".join(x for x in (f"{int(m_short)} minerals" if m_short > 0 else "",
                                                 f"{int(g_short)} gas" if g_short > 0 else "") if x)
                LOG.order(g.hi.side, g.hi.frame, goal["name"], "waiting",
                          f"its money: {short} short, its income's within {TRUNK_WAIT // 24} s: kept for it",
                          by="macro", parent=goal.get("rid"))
        else:
            goal.pop("trunk_wait", None)

    def _hold(self, goal: dict, why: str) -> None:
        """Option trunkhold: a trunk goal given up (timed out, or replaced by a rule) has its money held from the build
        model's dice for TRUNK_HOLD_FOR, until the trunk asks it again."""
        if not self.trunk_hold or not goal.get("directive"):
            return
        cost = self.g.executor.cost_of(goal["act"], goal["id"])
        self.held_for = {"name": goal["name"], "cost": tuple(cost), "item": (goal["act"], goal["id"]),
                         "until": self.g.hi.frame + TRUNK_HOLD_FOR, "since": self.g.hi.frame, "why": why}

    def _held_digs(self, plan, me: dict) -> str | None:
        """Option trunkhold: why a decision of the dice is passed over (its cost would spend the money held for a trunk
        goal given up), or None."""
        h = self.held_for
        if h is None or not isinstance(plan, dict) or "cost" not in plan:
            return None
        m, gas = plan["cost"]
        hm, hg = h["cost"]
        if gas > 0 and hg > 0 and me["gas"] - hg < gas or m > 0 and hm > 0 and me["minerals"] - self.g.committed() - hm < m:
            return f"rule: its money held for the trunk's {h['name']}, given up at {h['since'] // 1440}:" \
                   f"{h['since'] % 1440 // 24:02d} ({h['why']})"
        return None

    def _seen(self, obs: dict, mine: list[dict], me: dict) -> dict:
        """What the macro saw, in brief, for its records."""
        g = self.g
        return {"m": me["minerals"], "gas": me["gas"], "supply": f"{me['supply_used']}/{me['supply_max']}",
                "workers": sum(1 for u in mine if u["type"] == g.race.worker), "bases": sum(1 for u in mine if u["type"] in g.race.town_halls),
                "army": sum(1 for u in mine if u["type"] in g.army_types), "posture": getattr(g.posture, "build", None),
                "parked": ", ".join(g.race.names.get(t.unit_type, "?") for t in g.parked) or None,
                **({"rush": self.rush_seen(obs)} if getattr(self.tracker, "rush", None) is not None else {})}

    def rush_seen(self, obs: dict) -> dict | None:
        """Option rushmacro: the early rush inputs now (gary/policy/rush.py; nonzero ones by name), None after UNTIL."""
        from gary.policy.rush import NAMES, UNTIL
        if obs["frame"] > UNTIL:
            return None
        x = self.tracker.rush.copy()
        x.look(obs["units"], obs["frame"])
        return {n: round(float(v), 3) for n, v in zip(NAMES, x.features(obs["frame"])) if v}

    def _mass_of(self, k: int) -> float:
        """The summed odds at which this one-off is due: a town hall's hatch_mass, if set."""
        act, uid = self.model.spec.decisions[k]
        if self.hatch_mass is not None and (act == EXPAND or uid == self.g.race.town_hall):
            return self.hatch_mass
        return self.odds_mass

    def gas_lead(self, plan: dict) -> int:
        """Option gasahead: the gas the workers on gas bring while a building's worker walks to it (it sets out that much
        gas early, as of its minerals; the executor waits at the spot for both); 0 without the option."""
        if not self.gas_ahead or plan["kind"] != "build" or not plan["cost"][1]:
            return 0
        on_gas = sum(len(s) for s in getattr(self.g, "gas_workers", {}).values())
        return int(max(WALK_AHEAD, self._walk_s(plan)) * GAS_MINING * on_gas)

    def _walk_s(self, plan: dict) -> float:
        """Seconds its worker takes to get to a build at another base (0 in the main): it sets out that much income
        early, so it gets there as the money does. A fixed 6 s had the natural's builder set out at 322 minerals and
        walk 11 s more: placed at 182 s, the pros' begun at 175 (#55)."""
        where = plan.get("where")
        if where in (None, "main"):
            return 0.0
        g = self.g
        d = math.dist(g.main.center, g.base(where).center) * WALK_PATH
        return d / (g.race.worker_speed * 24) + WALK_SEND

    def _saved_cost(self) -> tuple[int, int]:
        """The parked decision's money, kept for it (option park)."""
        if self.saved is None:
            return 0, 0
        return self.g.executor.cost_of(self.saved["act"], self.saved["id"])

    def _kept_cost(self, own: bool = False, card: bool = True, before=None) -> tuple[int, int]:
        """The money a new goal leaves alone: the parked decision's (unless it is that one) and the queued units', each
        decided before it and waiting for its busy producer or a depot on its way. Pros keep production going first: a
        Refinery decided while the SCV before it waited for supply took its money, and the SCV waited 14 s more once
        the depot was up (#55). before: the goal is this card milestone (only the milestones before it count)."""
        sm, sg = (0, 0) if own else self._saved_cost()
        if self.card is not None and card:         # (Arm B: the gas of the milestones about to be due; their minerals
            sg += self.card.reserve(before=before)[1]   # are in Gary.committed())
        if self.gas_ahead:                         # (a build handed ahead of its gas: its gas is spoken for)
            costs, t = self.g.race.costs, self.g.task
            sg += sum(costs[ut][1] for ut, *_ in self.g.reserved) + sum(costs[p.unit_type][1] for p in self.g.parked)
            if t is not None and t.kind == "build" and t.unit_type in costs:
                sg += costs[t.unit_type][1]
        for (act, uid), _ in self.queued:
            m, gas = self.g.executor.cost_of(act, uid)
            sm, sg = sm + m, sg + gas
        for b in self.queued_builds:
            m, gas = self.g.executor.cost_of(b["act"], b["id"])
            sm, sg = sm + m, sg + gas
        return sm, sg

    def queued_before(self, frame: int) -> int:
        """The minerals of the queued units decided before this frame: a parked build decided after them leaves them
        alone (#55, the other way round from _train_queued)."""
        return sum(self.g.executor.cost_of(act, uid)[0] for (act, uid), since in self.queued if since < frame)             + sum(self.g.executor.cost_of(b["act"], b["id"])[0] for b in self.queued_builds if b["since"] < frame)

    def _affordable(self, goal: dict, obs: dict, mine: list[dict], done: list[dict], me: dict, own: bool = False,
                    plan: dict | None = None) -> bool:
        """Its money is there, less what is spoken for and the parked decision's (unless it is that one). A
        building's always is: its worker walks while the money comes, and the executor waits for it."""
        g = self.g
        if goal["act"] in (BUILD, EXPAND):
            return True
        plan = plan or self.plan(goal["act"], goal["id"], obs, mine, done, me)
        if not isinstance(plan, dict) or plan is WAIT:
            return False
        minerals, gas = plan["cost"]
        sm, sg = self._kept_cost(own)
        return me["minerals"] - g.committed() + self._yielded(goal, obs, mine) - sm >= minerals and me["gas"] - sg >= gas

    def _yielded(self, goal: dict, obs: dict, mine: list[dict]) -> int:
        """STOP-GAP (AGENTS.md) option parkyield (#72): the parked builds' minerals a fighter may take while enemy ground
        fighters are at home, all but the defensive builds' (DEFENSIVE_BUILDS). A live ZvZ's Spire parked with its 200
        minerals while 3 Zerglings killed the Drones: "waits: Zergling needs money" for 30 s. In 72 rush-drill games
        (ZR40*, ZG40*) a fighter waited so 27 times; T and P units never (their producers' queue, not the larvae)."""
        g = self.g
        if not self.park_yield or not g.parked or goal["act"] == BUILD or goal["id"] not in g.army_types:
            return 0
        from gary.agent.fight import enemy_fighters, near_home
        from gary.races import AIR_FIGHTERS
        if not [e for e in near_home(mine, enemy_fighters(obs, g.slot)) if e["type"] not in AIR_FIGHTERS]:
            return 0
        names, costs = g.race.names, g.race.costs
        return sum(costs[t.unit_type][0] for t in g.parked if names.get(t.unit_type) not in DEFENSIVE_BUILDS)

    def _build_queued(self, act: int, uid: int) -> bool:
        """This building is queued already, waiting for what is on its way (one of a kind at a time)."""
        return any(b["act"] == act and b["id"] == uid for b in self.queued_builds)

    def _train_queued(self, obs: dict, mine: list[dict], done: list[dict], me: dict) -> bool:
        """A decided unit whose producer is free now: trained (first, as pros keep production going).
        True if this turn is spent."""
        g = self.g
        if self.goal is None:
            for b in list(self.queued_builds):
                plan = self.plan(b["act"], b["id"], obs, mine, done, me, capped=not b.get("uncapped"))
                if plan is None or g.hi.frame - b["decided"] > 2 * GOAL_TIMEOUT:
                    self.queued_builds.remove(b)
                    LOG.order(g.hi.side, g.hi.frame, b["name"], "dropped",
                              "no longer possible" if plan is None else f"queued: not carried out in {2 * GOAL_TIMEOUT // 24} s",
                              by="macro", parent=b.get("rid"))
                    continue
                if plan is WAIT:
                    continue
                self.queued_builds.remove(b)                  # (it can start: the goal again, this step's)
                b.update(since=g.hi.frame)
                self.goal = b
                break
        for entry in list(self.queued):
            key, since = entry
            plan = self.plan(*key, obs, mine, done, me)
            if plan is None or g.hi.frame - since > GOAL_TIMEOUT:
                self.queued.remove(entry)
                self.tracker.unnote_decision(*key)       # (never trained: the replays count the commands given, #47)
                continue
            if plan is WAIT or g.task is not None:
                continue
            minerals, gas = plan["cost"]
            # (a parked build decided after this unit waits its turn: its builder walking held the money of the SCVs
            # decided before it, 12.7 s of the main Command Center's idle at 2:30-4:00, #55; by its decision's time, not
            # its task's start, which a resumed walk sets again: Gary-P's first Pylon at the natural, decided at 27 s
            # and resumed there at 48, gave its money to a Probe decided at 35, and was placed at 60, the pros' at 47)
            ahead = sum(g.race.costs[p.unit_type][0] for p in g.parked if p.data.get("decided", p.started) > since)
            if me["minerals"] - g.committed() + ahead < minerals or me["gas"] < gas:
                continue
            g.task = Task(plan["kind"], data=plan, started=g.hi.frame)
            g.spend(minerals)
            self.queued.remove(entry)
            return True
        return False

    def plan(self, act: int, uid: int, obs: dict, mine: list[dict], done: list[dict], me: dict,
             capped: bool = True) -> dict | None:
        """How to carry out this decision now; WAIT if Gary will be able to soon (the building that
        makes it is busy); None if Gary can't (a requirement is missing, nothing can make it, Gary
        doesn't know how, or the posture forbids it). Gary waits for a busy building rather than
        doing something less likely: the model's next decision is usually right, it just isn't
        time yet."""
        g = self.g
        posture = g.posture
        self.why_not = None                   # (why None or WAIT, for the records: the gates' or the executor's)
        if posture.allowed is not None and (act == EXPAND or act not in (TRAIN, BUILD) or uid not in posture.allowed):
            return self._no("the posture allows it not")
        if posture.no_expand and act == EXPAND:
            return self._no("the posture: no expansion")
        if self.answers is not None and not self.answers.allows(act, uid, mine):
            return self._no("an answer to the enemy's plan says no")
        have = {u["type"] for u in done}
        if not g.race.meets(have, uid):
            # a model that sees how long its buildings have been building (FeatureSpec.coming) decides a unit as what
            # it needs nears done, as the pros' next decision is then (the Corsair, a Stargate 40-45 s into its 44: 31%
            # of the states, in 5 s): it waits for it, queued with its money kept, as for a busy producer (the pros
            # trained the first Corsair within 10 s of the Stargate in 88% of PvZ games, Gary-P in 3%); option
            # comingbuild: a building too, held as the goal (the Cybernetics Core, a Gateway 35-40 s into its 38: the
            # pros' next decision in 23% of the states, the model's 22%; Gary-P ordered it 33 s after the Gateway's
            # finish, the pros 12 s)
            if (act in (TRAIN, MORPH) or act == BUILD and self.wait_builds) and self.model.spec.coming and \
                    g.race.meets(have | {u["type"] for u in mine if not u["completed"]}, uid):
                self.why_not = "what it needs is being built"
                g.executor.wait_coming = True       # (on its way: the goal's timeout doubled, as for a Pylon warping in)
                return WAIT
            return self._no("what it needs isn't there")
        if getattr(posture, "no_workers", False) and uid == g.race.worker:
            return self._no("the posture: no workers now")
        if self.failed_until.get((act, uid), 0) > g.hi.frame:
            return self._no("it just failed")      # (e.g. no room): not again right away
        if act == EXPAND and (g.building(g.race.town_hall) or any(ut == g.race.town_hall for ut, *_ in g.reserved)):
            # (its town hall is on its way: the expansion's summed odds reset only once one stands, and until its
            # builder got there the rule decided it again, a second goal the hands couldn't take and the macro held
            # for 30 s: 16 expansion decisions a game in gt1dev, 116 of them timed out, every one with a Command
            # Center's builder already walking, DT247a)
            return self._no("one is on its way")
        # (a larva's unit and a morph too: without, gz1 made drones past the pros' cap at 1:00, and its
        # Extractor came at 3:05 where Gary-Z's dice, the drones capped, came to it by 1:25)
        # (capped: not a rule's goal that ignores the caps, as Gary-Z's overlord rule did)
        cap = self.model.cap(uid, obs["frame"]) if capped and self.caps_on and act in (TRAIN, MORPH, BMORPH, BUILD, EXPAND) \
            else None
        if cap is not None and self.count(mine, uid) >= cap:
            return self._no(f"the pros' cap for this minute ({cap})")   # as many as nine pros in ten ever had by now
        if capped and self.trunk is not None and act in (TRAIN, MORPH, BMORPH, BUILD) and \
                (tcap := self.trunk.unit_caps(obs["frame"]).get(uid)) is not None and self.count(mine, uid) >= tcap[0]:
            # STOP-GAP (AGENTS.md) "The trunk's unit caps": option trunkcaps, a directive's table's per-minute cap
            self.trunk.cap_refused(uid, tcap, obs["frame"])
            return self._no(f"the trunk's cap for this minute ({tcap[0]}, {tcap[1]['directive']})")
        g.executor.why = None
        plan = g.executor.carry_out(act, uid, obs, mine, done, me)
        if isinstance(plan, dict) and plan is not WAIT and plan.get("cost") and plan["cost"][1] > me["gas"] \
                and not self.gas_coming(mine):
            # (short of gas with none to come: it can't be carried out in its timeout, so the next doable decision is
            # taken now, as for any decision Gary can't carry out; #69: a live game held a Goliath or a Siege Tank as
            # its goal for its full 30 s seven times at 15:16-18:20, 36 gas banked, no worker on gas, production stopped)
            return self._no("no gas coming")
        if isinstance(plan, dict) and plan is not WAIT and plan["kind"] == "build" and len(g.parked) >= g.parked_max:
            # (parked_max builders walking at a time: a build decided beyond them waits as a unit waits for its busy
            # building, and the decoder takes the next doable decision meanwhile; held as the goal instead, it stood
            # 30 s and timed out: turrets, depots and expansions, 2-4 minutes of the macro's 10-20 at 10-20 minutes)
            plan = g.executor.wait("its builders are all on their way")
        self.why_not = g.executor.why if plan is None or plan is WAIT else None
        return plan

    def gas_coming(self, mine: list[dict]) -> bool:
        """Gas can come within a goal's timeout: a worker is on gas, or a gas building stands, is building or is on its
        way and the gas target isn't 0 (None, no gas head: three a gas building)."""
        g = self.g
        if sum(len(s) for s in getattr(g, "gas_workers", {}).values()):
            return True
        if self.gas_target == 0:
            return False
        gb = g.race.gas_building
        return any(u["type"] == gb for u in mine) or bool(g.building(gb)) or any(r == gb for r, *_ in g.reserved)

    def _no(self, why: str) -> None:
        self.why_not = why
        return None

    def build_failed(self, t: Task) -> None:
        """A building Gary decided on couldn't be placed: it didn't happen, and it isn't retried
        for 10 s."""
        if "decision" in t.data:
            act, uid = t.data["decision"]
            self.tracker.unnote_decision(act, uid)
            self.failed_until[(act, uid)] = self.g.hi.frame + 24 * 10
            self.g.say(f"couldn't build {describe(self.g.race, act, uid)}")
            LOG.order(self.g.hi.side, self.g.hi.frame, describe(self.g.race, act, uid), "dropped",
                      f"couldn't be built ({t.data.get('failed', 'see the executor')}): not decided again for 10 s",
                      by="executor")

    def build_released(self, act: int, uid: int) -> None:
        """A building placed that never started (the game refused it where its worker stood, or the order was lost):
        with builtcount the decisions so far stop counting it now, as the replays count only the buildings that
        started. (It stayed counted until PENDING_FOR and the model didn't decide it again meanwhile: a Cybernetics
        Core refused at 3:44, a Probe walking through its spot, had 0.6% at 4:00 and never came, gp0.12dev.)"""
        if self.tracker.reconcile:
            self.tracker.unnote_decision(act, uid)

    # --- what Gary has -------------------------------------------------------------------------

    def in_production(self, mine: list[dict], first: bool = False) -> Counter:
        """Units being made right now (the game counts them, observations don't list them): the executor's."""
        if first and not self.g.race.production_in_sight:          # (the Zerg executor's own takes a slack)
            return self.g.executor.in_production(mine, first=True)
        return self.g.executor.in_production(mine)

    def model_inputs(self, obs: dict, mine: list[dict], tracker=None) -> np.ndarray:
        """The macro model's inputs now, as step feeds them (tests/test_inputs.py reads them with a copy of the
        tracker, tracker.copy())."""
        tracker = tracker or self.tracker
        made = {} if self.eggs_seen else self.in_production(mine, first=self.count_first)
        hidden = list(self.inside(mine) if tracker.look_every else ())
        if self.count_first and tracker.look_every:        # (option unitcount: the workers inside a gas building too)
            hidden += tracker.in_gas(obs, {self.g.race.gas_building})
        return tracker.features(obs, made, hidden)

    def inside(self, mine: list[dict]) -> list[int]:
        """Own units out of sight inside a bunker (the replays count them): the ones the fight layer loaded."""
        seen = {u["tag"] for u in mine}
        return [t for tags in self.g.loaded.values() for t in tags if t not in seen]

    def count(self, mine: list[dict], unit_type: int) -> int:
        """Own units of a type, as the pros' caps count them: the executor's."""
        return self.g.executor.count(mine, unit_type)


# --- scripted builds a posture switches to --------------------------------------------------

RUSH_SCVS = 20                       # SCVs to keep making while defending (one base)
RUSH_RAX = 3
RAX_MONEY = 200                      # minerals left over: another Barracks
BUNKER_RETRY = 20 * 24               # a bunker order that didn't take: try again this much later


class OneBaseDefense:
    """Against a one-base all-in (v0.9): a Barracks if there's none, the bunker first (where the
    posture says; 100 minerals kept for it until it's coming), then depots ahead of production,
    marines and SCVs nonstop, more Barracks on spare money."""
    label = "rush defense"

    def __init__(self, g: Gary):
        self.g = g
        self.next_bunker = 0

    def first(self, obs: dict, mine: list[dict], done: list[dict], me: dict) -> bool:
        """The bunker before anything else (saving for it). True if this turn is spent."""
        g = self.g
        if self._bunker_coming(mine) or not any(u["type"] == T.RAX and u["completed"] for u in mine):
            return False
        budget = me["minerals"] - g.committed()
        if g.build_failed.get(T.BUNKER, -1) > self.next_bunker - BUNKER_RETRY:   # one just failed: again now
            self.next_bunker = 0
        if budget >= g.race.costs[T.BUNKER][0] - 40 and g.hi.frame >= self.next_bunker:
            self.next_bunker = g.hi.frame + BUNKER_RETRY
            g.task = Task("build", T.BUNKER, "main", data={"near": g.posture.bunker_spot, "level_at": g.main.center},
                          started=g.hi.frame)
            g.say("builds a bunker at the ramp")
        return True                      # save for the bunker

    def next_goal(self, obs: dict, mine: list[dict], done: list[dict], me: dict) -> dict | None:
        """The next build against a one-base all-in, in the macro's goal format."""
        g = self.g
        goal = lambda act, uid, name: {"act": act, "id": uid, "p": 1.0, "since": g.hi.frame, "name": name}
        coming = lambda ut: any(u["type"] == ut and not u["completed"] for u in mine) or \
            any(r == ut for r, *_ in g.reserved)
        doable = lambda act, uid: g.macro.plan(act, uid, obs, mine, done, me) not in (None, WAIT)
        # until the bunker is up or coming, 100 minerals stay for it (it can start only once a
        # Barracks is done, and it's what holds the rush): no extra Barracks, marines and SCVs
        # only out of what's left over
        # no Barracks at all yet (the learned macro opened otherwise): that first, it's what the
        # bunker needs
        if not any(u["type"] == T.RAX for u in mine) and not coming(T.RAX):
            return goal(BUILD, T.RAX, "Barracks") if doable(BUILD, T.RAX) else None
        # (an ordered bunker's money is held by its reservation until it starts)
        keep = g.race.costs[T.BUNKER][0] if not any(u["type"] == T.BUNKER for u in mine) and \
            not any(r == T.BUNKER for r, *_ in g.reserved) else 0
        spare = lambda ut: me["minerals"] - g.committed() - keep >= g.race.costs[ut][0]
        # a depot takes longer than a marine or an SCV: start it while each producer has 2 left
        producers = sum(1 for u in done if u["type"] in (T.CC, T.RAX))
        if me["supply_max"] - me["supply_used"] < 2 * producers and me["supply_max"] < 200 and \
                not coming(T.DEPOT) and doable(BUILD, T.DEPOT):
            return goal(BUILD, T.DEPOT, "Supply Depot")
        if doable(TRAIN, T.MARINE) and spare(T.MARINE):
            return goal(TRAIN, T.MARINE, "Marine")
        if sum(1 for u in mine if u["type"] == g.race.worker) < RUSH_SCVS and doable(TRAIN, g.race.worker) and spare(g.race.worker):
            return goal(TRAIN, g.race.worker, "SCV")
        budget = me["minerals"] - g.committed()
        if not keep and budget >= RAX_MONEY and sum(1 for u in mine if u["type"] == T.RAX) < RUSH_RAX and not coming(T.RAX) and \
                doable(BUILD, T.RAX):
            return goal(BUILD, T.RAX, "Barracks")
        return None

    def _bunker_coming(self, mine: list[dict]) -> bool:
        g = self.g
        return any(u["type"] == T.BUNKER for u in mine) or any(ut == T.BUNKER for ut, *_ in g.reserved) or \
            g.building(T.BUNKER)


FLOOD_RAX = 3
FLOOD_PER_MEDIC = 4                  # a medic per this many marines
FLOOD_PER_FIREBAT = 4                # a firebat per this many marines
STIM = 0                             # research id: Stim Packs


class LingFloodDefense:
    """Against a zergling mass on its way (posture v6): depots ahead of production, Barracks to
    FLOOD_RAX, a Refinery and an Academy, Stim; medics and firebats among the marines; SCVs only
    from what's left. In the learned macro's goal format."""
    label = "zergling flood"

    def __init__(self, g: Gary):
        self.g = g

    def first(self, obs: dict, mine: list[dict], done: list[dict], me: dict) -> bool:
        return False

    def next_goal(self, obs: dict, mine: list[dict], done: list[dict], me: dict) -> dict | None:
        g = self.g
        goal = lambda act, uid, name: {"act": act, "id": uid, "p": 1.0, "since": g.hi.frame, "name": name}
        coming = lambda ut: any(u["type"] == ut and not u["completed"] for u in mine) or \
            any(r == ut for r, *_ in g.reserved)
        doable = lambda act, uid: g.macro.plan(act, uid, obs, mine, done, me) not in (None, WAIT)
        count = lambda ut: sum(1 for u in mine if u["type"] == ut)
        budget = me["minerals"] - g.committed()
        producers = sum(1 for u in done if u["type"] in (T.CC, T.RAX))
        if me["supply_max"] - me["supply_used"] < 2 * producers and me["supply_max"] < 200 and \
                not coming(T.DEPOT) and doable(BUILD, T.DEPOT):
            return goal(BUILD, T.DEPOT, "Supply Depot")
        if count(T.RAX) < 2 and not coming(T.RAX) and doable(BUILD, T.RAX):
            return goal(BUILD, T.RAX, "Barracks")
        if not count(g.race.gas_building) and doable(BUILD, g.race.gas_building):
            return goal(BUILD, g.race.gas_building, "Refinery")
        if not count(T.ACADEMY) and doable(BUILD, T.ACADEMY):
            return goal(BUILD, T.ACADEMY, "Academy")
        if STIM not in g.researched and doable(RESEARCH, STIM):
            return goal(RESEARCH, STIM, "Stim Packs")
        marines = count(T.MARINE)
        if count(T.MEDIC) * FLOOD_PER_MEDIC < marines and doable(TRAIN, T.MEDIC):
            return goal(TRAIN, T.MEDIC, "Medic")
        if count(T.FIREBAT) * FLOOD_PER_FIREBAT < marines and doable(TRAIN, T.FIREBAT):
            return goal(TRAIN, T.FIREBAT, "Firebat")
        if doable(TRAIN, T.MARINE):
            return goal(TRAIN, T.MARINE, "Marine")
        if count(T.RAX) < FLOOD_RAX and not coming(T.RAX) and budget >= RAX_MONEY and doable(BUILD, T.RAX):
            return goal(BUILD, T.RAX, "Barracks")
        if doable(TRAIN, g.race.worker) and budget >= g.race.costs[g.race.worker][0] + 50:
            return goal(TRAIN, g.race.worker, "SCV")
        return None
