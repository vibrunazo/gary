"""RushSignals: what a player has seen of an early rush, as macro-model inputs (Task 40b-1, docs/EARLY_DEFENSE_AUDIT.md
§4-5). One fog-faithful calculator for play (gary/policy/macro.py MacroTracker, fed each look) and for the data
(ingest/rush_dataset.py, the pro replays re-played in the player's view), every race and all 6 matchups, mirrors
included: it keys on unit-type sets (every race's halls, production, gas, static defense), not on the matchup.

The macro models before it saw only "the most of each enemy type seen at once" (seen_max): a finished Spawning Pool at
1:48 and one at 3:30 read the same, a Barracks beside Gary's natural the same as one in the enemy's main, 6 Zerglings
at the ramp the same as 6 seen on a scout. The audit (Task 40a) found the three models choosing a worker or a hall in
the rush window while the rush walked in. These inputs say where and when:

  0 halls_seen    distinct enemy town halls seen / 3 (at most 1)
  1 prod_seen     distinct enemy Barracks, Gateways and Spawning Pools seen / 3 (at most 1)
  2 prod_done     one of them seen finished
  3 gas_seen      an enemy gas building seen
  4 proxy         distinct enemy production buildings or Pylons (PROXIED) seen within PROXY of one of the player's
                  buildings and nearer the player's start than any other start / 2 (at most 1)
  5 static_near   distinct enemy Bunkers, Photon Cannons, Sunken and Creep Colonies seen within STATIC_NEAR of one of
                  the player's buildings / 2 (at most 1)
  6 door_supply   the most enemy fighter supply (x2; no workers or buildings) seen within DOOR of the player's
                  buildings at once over the last WINDOW / 16 (at most 2)
  7 door_workers  the same, the enemy's workers / 4 (at most 1)
  8 door_ever     enemy fighters were seen at the door
  9 door_since    seconds since they first were / 180 (at most 1; 0 before)

Distances are from unit centers in pixels; the inputs are rounded to float16 (as the data's files keep them). A building is remembered by its tag once seen (a proxy Barracks out of
sight is still there). After UNTIL every input is 0 and nothing updates: the inputs are the early game's (a late "door"
would fire on every engagement and move the mid-game macro the models were scored on).
"""
from __future__ import annotations

import math

import numpy as np

NAMES = ["halls_seen", "prod_seen", "prod_done", "gas_seen", "proxy", "static_near", "door_supply", "door_workers",
         "door_ever", "door_since"]
K = len(NAMES)
UNTIL = 600 * 24              # frames: the inputs' window (10:00); all 0 after
PROXY = 30 * 32               # px
STATIC_NEAR = 12 * 32         # px
DOOR = 10 * 32                # px
WINDOW = 10 * 24              # frames
HALLS = {106, 154, 131, 132, 133}
PRODUCTION = {111, 160, 142}             # Barracks, Gateway, Spawning Pool
GAS = {110, 157, 149}                    # Refinery, Assimilator, Extractor
STATIC = {125, 162, 146, 143}            # Bunker, Photon Cannon, Sunken Colony, Creep Colony
# what a proxy is (Barracks, Factory, Starport, Gateway, Robotics Facility, Stargate, Pylon, Spawning Pool): every enemy
# building but halls, gas and static defense counted walls' supply depots and engineering bays on 4-start maps (40 pro
# games, Task 40b-1)
PROXIED = {111, 113, 114, 160, 155, 167, 156, 142}
# Barracks, Factory and Starport lift off. A landed one sits on the tile grid (4x3 tiles: its center (0, 16) px off it)
# and never moves; a floating one is no proxy. TvT's scouting Barracks over the enemy's base read as one in 39% of the
# pros' TvT player-games before this (Task 40b-1)
LIFTS = {111, 113, 114}
NEUTRAL = 11


class RushSignals:
    """One player's rush inputs. look(units, frame) with what the player sees (its own units and the enemy units in
    sight: play's observation, or the re-played game's filtered by visibility); features(frame) the K inputs."""

    def __init__(self, slot: int, starts: list, own_xy: tuple) -> None:
        """starts: the map's start locations (px); own_xy: the player's first town hall (its start: the nearest)."""
        from gary.policy.army import is_building, is_worker, supply_x2
        self.is_building, self.is_worker, self.supply_x2 = is_building, is_worker, supply_x2
        self.slot = slot
        starts = [tuple(s) for s in starts] or [tuple(own_xy)]
        self.own_start = min(starts, key=lambda s: math.dist(s, own_xy))
        self.other_starts = [s for s in starts if s != self.own_start]
        self.halls: set = set()
        self.prod: set = set()
        self.prod_done = False
        self.gas = False
        self.proxy: set = set()
        self.static: set = set()
        self.where: dict = {}              # a liftable building's tag: where it was first seen
        self.flyers: set = set()           # the tags of those seen off the grid or moved: never a proxy
        self.door: list = []             # (frame, fighter supply x2, workers) of the looks in the last WINDOW
        self.first_door: int | None = None
        self.last_look: int | None = None

    def _nearer_own(self, xy) -> bool:
        d = math.dist(xy, self.own_start)
        return all(d < math.dist(xy, s) for s in self.other_starts)

    def look(self, units: list, frame: int) -> None:
        if frame > UNTIL or frame == self.last_look:
            return
        self.last_look = frame
        own = [(u["x"], u["y"]) for u in units if u["owner"] == self.slot and self.is_building(u["type"])]
        enemy = [u for u in units if u["owner"] not in (self.slot, NEUTRAL)]
        a = np.array(own, np.float64).reshape(-1, 2)

        def near(u, r: float) -> bool:
            if not len(a):
                return False
            return bool((((a[:, 0] - u["x"]) ** 2 + (a[:, 1] - u["y"]) ** 2) < r * r).any())

        fighters = workers = 0
        for u in enemy:
            t = u["type"]
            if self.is_building(t):
                if t in HALLS:
                    self.halls.add(u["tag"])
                elif t in GAS:
                    self.gas = True
                elif t in STATIC:
                    if u["tag"] not in self.static and near(u, STATIC_NEAR):
                        self.static.add(u["tag"])
                else:
                    if t in PRODUCTION:
                        self.prod.add(u["tag"])
                        self.prod_done = self.prod_done or bool(u.get("completed"))
                    if t in LIFTS:
                        xy = (u["x"], u["y"])
                        if self.where.setdefault(u["tag"], xy) != xy or (u["x"] % 32, u["y"] % 32) != (0, 16):
                            self.flyers.add(u["tag"])
                            self.proxy.discard(u["tag"])
                    if t in PROXIED and u["tag"] not in self.proxy and u["tag"] not in self.flyers and near(u, PROXY) \
                            and self._nearer_own((u["x"], u["y"])):
                        self.proxy.add(u["tag"])
            elif self.is_worker(t):
                workers += near(u, DOOR)
            elif self.supply_x2(t) > 0 and near(u, DOOR):
                fighters += self.supply_x2(t)
        if fighters and self.first_door is None:
            self.first_door = frame
        self.door = [d for d in self.door if d[0] > frame - WINDOW] + [(frame, fighters, workers)]

    def features(self, frame: int) -> np.ndarray:
        x = np.zeros(K, np.float32)
        if frame > UNTIL:
            return x
        recent = [d for d in self.door if d[0] > frame - WINDOW]
        x[0] = min(len(self.halls) / 3, 1)
        x[1] = min(len(self.prod) / 3, 1)
        x[2] = float(self.prod_done)
        x[3] = float(self.gas)
        x[4] = min(len(self.proxy) / 2, 1)
        x[5] = min(len(self.static) / 2, 1)
        x[6] = min(max((d[1] for d in recent), default=0) / 16, 2)
        x[7] = min(max((d[2] for d in recent), default=0) / 4, 1)
        if self.first_door is not None:
            x[8] = 1
            x[9] = min((frame - self.first_door) / 24 / 180, 1)
        return x.astype(np.float16).astype(np.float32)     # (the data's files hold them at float16: play reads the same)

    def copy(self) -> "RushSignals":
        import copy
        c = copy.copy(self)
        c.halls, c.prod, c.proxy, c.static, c.door = set(self.halls), set(self.prod), set(self.proxy), \
            set(self.static), list(self.door)
        c.where, c.flyers = dict(self.where), set(self.flyers)
        return c
