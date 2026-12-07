"""Scans sampled at the pros' timings and targets (option `scansample`, docs/REFOCUS.md Phase 1 step 5), and the
first Comsat Station due at the pros' minute (option `comsatdue`, Task 39b: ComsatDue below).

STOP-GAP (AGENTS.md "The scan sampler"): no model decides scans. The pros' scouting scans (at the enemy's main, natural
or other bases; eval/scouting.py, 300 modern games a matchup, 2026-11-23) come at a rate per minute of a Comsat with a
scan's energy that hardly depends on whether they have seen the enemy's plan (TvZ 1.52 before, 1.37 after) or on the
Comsat's age, the condition REFOCUS §6 row 8 writes for a sampler of their timings rather than a learned model. So:
while a Comsat has a scan's energy (and, once lurkers were seen, one more for the Detect rule), a scan at the pros' rate
for the game minute (RATE), aimed at the main, the natural or another base by the pros' shares at that minute
(TARGETS), a region looked at in the last RECENT_LOOK (gary/policy/sightings.py, half of it or more in sight) passed
over for the others. In place of answers.py's tech scan while on. Replace with a learned scan model (the pros' scans as
events, with what they have seen as inputs). Measure: the scouting measure (REFOCUS §4.3) against the pros'.
"""
from __future__ import annotations

import math
import random

from gary import terran as T
from gary.agent.intents import Intent

# the pros' scouting scans a minute of a ready Comsat, by game minute (the last for later minutes, the first for
# earlier), and their targets' shares (main, natural, other bases), by the Terran's matchup
RATE = {"TvZ": {5: 2.67, 6: 0.88, 7: 1.32, 8: 0.97, 9: 0.91, 10: 1.1},
        "TvT": {6: 0.27, 7: 0.23, 8: 0.39, 9: 0.44, 10: 0.52},
        "TvP": {5: 0.13, 6: 0.59, 7: 0.73, 8: 0.69, 9: 0.57}}
TARGETS = {"TvZ": {5: (0.54, 0.41, 0.05), 6: (0.29, 0.45, 0.26), 7: (0.16, 0.46, 0.38), 8: (0.23, 0.38, 0.38),
                   9: (0.19, 0.35, 0.47)},
           "TvT": {6: (0.63, 0.12, 0.25), 7: (0.32, 0.34, 0.34), 8: (0.15, 0.17, 0.69), 9: (0.18, 0.22, 0.60)},
           "TvP": {6: (0.73, 0.20, 0.07), 7: (0.62, 0.24, 0.15), 8: (0.57, 0.25, 0.18), 9: (0.44, 0.15, 0.41)}}
ENERGY = 50
RECENT_LOOK = 60 * 24         # frames: a region looked at this recently (half of it or more) isn't scanned
LOOK_EVERY = 12               # frames between the sighting states' looks
SCAN_LASTS = 7 * 24
LURKERS = (103, 97)
OTHERS = 3                    # "other bases": the stalest of the enemy's main's nearest this many


# --- option comsatdue (Task 39b, docs/SCOUTING_AUDIT.md §4.2 #4) ---------------------------------------------------
# The pros' first Comsat Station in TvZ (data/interim/build_orders.jsonl, modern games; `python -m eval.scouting_audit
# comsat`): the minute it was ordered, deciles (5%, 15%, ... 95%) over every game of a bio Terran (an Academy before any
# Factory), by the Zerg's Zergling orders by 4:00 (one order is two); 99.0: none by 10:00. A bio Terran keeps its Comsat
# under pressure (by 6:00 in 88% / 81% / 59% of games, by 7:00 95% / 93% / 75%); a mech one (a Factory first) doesn't
# (by 8:00 33% / 25% / 16%), so a mech game gets no goal.
COMSAT_DUE = {"TvZ": {"0-2": (4.37, 4.56, 4.71, 4.82, 4.95, 5.06, 5.2, 5.39, 5.81, 7.2),       # 900 games
                      "3-5": (4.47, 4.64, 4.82, 4.97, 5.1, 5.25, 5.41, 5.78, 6.3, 8.19),      # 582
                      "6+": (4.28, 4.91, 5.23, 5.37, 5.73, 6.0, 6.65, 7.65, 99.0, 99.0)}}     # 117
PRESSURE_AT = 4 * 60 * 24      # the Zerglings counted by then (the table's)
ZERGLING = 37
BUILD = 3                      # the macro's act (gary/agent/macro.py)
COMSAT_ASK_AGAIN = 30 * 24


def pressure_bin(orders: int) -> str:
    """eval/scouting_audit.py PRESSURE_BINS's names."""
    return "0-2" if orders <= 2 else "3-5" if orders <= 5 else "6+"


class ComsatDue:
    """STOP-GAP (AGENTS.md "The Comsat due"): a bio Terran's first Comsat Station as a macro goal at a minute drawn from
    the pros' (COMSAT_DUE), keyed by the Zerglings seen by 4:00. The build model's dice leave it out under early
    pressure (B002 TvZ: an Academy by 2:40-3:30 and no Comsat before the game's end in 3 of 4; Task 39a), and without
    it the scan sampler never fires. Race-keyed: only a Terran has a Comsat; a matchup with no table (TvT, TvP) or a
    mech game gets nothing. Replace with the macro model weighing its Comsat by what it has (not) seen, or a scouting
    directive of the trunk. Measure: the Comsat by 6:00 and 7:00 against the pros' row for the same pressure."""

    def __init__(self, g) -> None:
        self.g = g
        mu = "Tv" + g.enemy.race if getattr(g, "enemy", None) is not None else None
        self.table = COMSAT_DUE.get(mu) if g.race.letter == "T" else None
        self.rng = random.Random(f"comsatdue/{g.game_seed}/{g.hi.slot}")
        self.lings: set[int] = set()
        self.first: dict[int, int] = {}            # Academy / Factory -> frame first had
        self.due: float | None = None              # minute (None: not drawn yet; inf: none this game)
        self.asked = -COMSAT_ASK_AGAIN
        self.said = False

    def observe(self, obs: dict, mine: list[dict]) -> None:
        g, f = self.g, self.g.hi.frame
        if self.table is None:
            return
        if f <= PRESSURE_AT:
            self.lings |= {u["tag"] for u in obs["units"] if u["type"] == ZERGLING and u["owner"] not in (g.slot, 11)}
        for uid in (T.ACADEMY, T.FACTORY):
            if uid not in self.first and g.macro.count(mine, uid) > 0:
                self.first[uid] = f
        if self.due is None and f > PRESSURE_AT:
            row = self.table[pressure_bin((len(self.lings) + 1) // 2)]
            self.due = row[self.rng.randrange(len(row))]
            self.due = math.inf if self.due >= 99 else self.due
            from gary.decision_log import LOG
            LOG.decision(g.hi.side, "macro", f, f"Comsat due at {self.due:.2f} min" if self.due < math.inf
                         else "no Comsat due by 10:00", inputs={"zerglings_seen_by_4": len(self.lings)},
                         by="rule: comsatdue (the pros' bio Comsat minute, drawn)")

    def bio(self) -> bool:
        a, fa = self.first.get(T.ACADEMY), self.first.get(T.FACTORY)
        return a is not None and (fa is None or a <= fa)

    def next_goal(self, obs: dict, mine: list[dict], done: list[dict], me: dict) -> dict | None:
        g, f, mac = self.g, self.g.hi.frame, self.g.macro
        if self.table is None or self.due is None or f < self.due * 1440 or not self.bio():
            return None
        if mac.count(mine, T.COMSAT) > 0 or f - self.asked < COMSAT_ASK_AGAIN:
            return None
        plan = mac.plan(BUILD, T.COMSAT, obs, mine, done, me)
        if not isinstance(plan, dict) or plan.get("kind") == "wait":
            return None
        self.asked = f
        return {"act": BUILD, "id": T.COMSAT, "p": 1.0, "since": f, "name": "Comsat Station (due)"}


def _by_minute(table: dict, minute: int):
    keys = sorted(table)
    return table[min(max(minute, keys[0]), keys[-1])] if minute not in table else table[minute]


class ScanSampler:
    def __init__(self, g) -> None:
        from gary.policy.army import is_building
        from gary.policy.sightings import SightingState
        self.g = g
        mu = "Tv" + g.enemy.race if getattr(g, "enemy", None) is not None else g.matchup
        self.rate, self.targets = RATE.get(mu, RATE["TvZ"]), TARGETS.get(mu, TARGETS["TvZ"])
        try:                                      # (the ground's heights: a unit sees nothing above it)
            heights = g.hi.game.terrain()[1]
        except Exception:                         # (no terrain where the game has none: every height seen)
            heights = None
        self.state = SightingState(g.map, g.slot, g.main.center, mu[-1], is_building, heights)
        self.rng = random.Random(f"scansample/{g.game_seed}/{g.hi.slot}")
        self.last = None
        self.next_look = 0
        self.scans: list[tuple[int, tuple[int, int]]] = []
        self.lurkers = False

    def look(self, obs: dict) -> None:
        g, f = self.g, self.g.hi.frame
        if f < self.next_look:
            return
        self.next_look = f + LOOK_EVERY
        units = [u for u in obs["units"] if u["owner"] in (g.slot, 11)
                 or "visible_to" not in u or (u["visible_to"] >> g.slot) & 1]
        if not self.lurkers and any(u["type"] in LURKERS and u["owner"] not in (g.slot, 11) for u in units):
            self.lurkers = True
        # (every scan Gary ordered, the detection rule's too, from the motor: the data's are every scan command of the
        # replay; only scansample's own until 2026-11-29 left a lurker scan's look at the natural out, §15)
        made = getattr(getattr(g, "motor", None), "scans", None)
        made = self.scans if made is None else made
        self.state.look(units, f, tuple(p for t, p in made if 0 <= f - t <= SCAN_LASTS))

    def _recent(self, base) -> bool:
        r = self.state._region(base)
        return r is not None and r.cover >= 0.5 and self.g.hi.frame - r.frame <= RECENT_LOOK

    def step(self, mine: list[dict]) -> bool:
        """A scan at the pros' rate, if a Comsat is ready. True if Gary acted."""
        g, f = self.g, self.g.hi.frame
        dt, self.last = (f - self.last) if self.last is not None else 0, f
        need = ENERGY * (2 if self.lurkers else 1)
        comsat = max((u for u in mine if u["type"] == T.COMSAT and u["completed"] and (u.get("energy") or 0) >= need),
                     key=lambda u: u.get("energy") or 0, default=None)
        if comsat is None or g.enemy_main is None or dt <= 0:
            return False
        minute = int(f // 1440)
        if self.rng.random() >= 1 - math.exp(-_by_minute(self.rate, minute) * dt / 1440):
            return False
        main = g.map.base_near(g.enemy_main)
        nat = g.map.natural_of(main)
        skip = [self.state.own, self.state.own_nat, main, nat]      # (Bases aren't hashable: by identity)
        others = sorted((b for b in g.map.bases if not any(b is x for x in skip)),
                        key=lambda b: math.dist(b.center, main.center))[:OTHERS]
        other = min(others, key=lambda b: self.state._region(b).frame if self.state._region(b) else -1, default=None)
        places = [main, nat, other]
        weights = list(_by_minute(self.targets, minute))
        weights = [0.0 if b is None or self._recent(b) else w for b, w in zip(places, weights)]
        if sum(weights) <= 0:
            return False
        target = self.rng.choices(places, weights=weights)[0]
        x, y = target.center
        self.scans.append((f, (x, y)))
        g.motor.start(Intent("SCAN", [], (x, y), {"comsat": comsat["tag"], "x": int(x), "y": int(y)}, "macro:scansample"))
        what = "main" if target is main else "natural" if target is nat else "another base"
        g.say(f"scans the enemy's {what} ({x}, {y}), sampled at the pros' rate")
        return True
