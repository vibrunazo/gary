"""What a player knows about an enemy by race: the buildings that end a game, produce, or shoot
back, its fighters and their names. The matchup-independent rules (the press ranks the enemy's
buildings, the sweep avoids its static defense, the alarm counts fighters away from its town halls)
look the enemy up here instead of naming Terran buildings (docs/RACES.md)."""

from __future__ import annotations

from dataclasses import dataclass

from gary import protoss as P
from gary import terran as T
from gary import zerg as Z


@dataclass(frozen=True)
class Enemy:
    race: str
    town_halls: frozenset       # what ends a game first
    production: frozenset       # what makes its army (town halls included where they do)
    static: frozenset           # static defense a group should not walk under
    army: frozenset             # its fighting units (no workers)
    names: dict


ENEMY = {
    "T": Enemy("T", frozenset({T.CC}), frozenset(T.PRODUCTION), frozenset({T.TURRET, T.BUNKER}), frozenset(T.ARMY),
               T.NAMES),
    "Z": Enemy("Z", frozenset(Z.TOWN_HALLS), frozenset(Z.TOWN_HALLS), frozenset({Z.SUNKEN, Z.SPORE}), frozenset(Z.ARMY),
               Z.NAMES),
    "P": Enemy("P", frozenset(P.TOWN_HALLS), frozenset(P.PRODUCTION), frozenset({P.CANNON}), frozenset(P.ARMY),
               P.NAMES),
}


# flyers, of every race: what the ground army and workers can't catch or hit (the roles don't close in on a group of
# them alone away from home, the workers' pull doesn't count them)
FLYERS = frozenset({Z.MUTALISK, Z.SCOURGE, Z.GUARDIAN, Z.DEVOURER, Z.QUEEN, Z.OVERLORD, Z.COCOON,
                    T.WRAITH, T.VALKYRIE, T.BC, T.VESSEL, T.DROPSHIP,
                    P.CORSAIR, P.SCOUT, P.ARBITER, P.CARRIER, P.SHUTTLE, P.OBSERVER})
# the flyers that fight, sent on their own: the army's air clusters (army dataset v6, resim/gary_resim.cpp air_fighter);
# the Shuttles, Observers, Dropships, Vessels and Queens go with the ground army
AIR_FIGHTERS = frozenset({T.WRAITH, T.BC, T.VALKYRIE, Z.MUTALISK, Z.GUARDIAN, Z.SCOURGE, Z.DEVOURER,
                          P.CORSAIR, P.SCOUT, P.ARBITER, P.CARRIER})


# what a unit's weapons hit (the game's units.dat weapons; units not listed hit both, or aren't fighters): ground only,
# air only, or nothing of their own (casters, detectors, transports: their roles are spells or the army's moves).
# Option canhit (gary/agent/roles.py): a fight's fire or close in isn't given to a unit that can hit none of the enemy
# there (human game 6: a Corsair "-> fire" and "-> close in" on Hydralisks 18 times; human game 5: a Science Vessel
# attack-moved at Lurkers 8 times). The Medic is not held: its "fire" and "close in" are the attack-move that takes it
# along with its Marines, healing (Task 30's guardrail: held, Marines lost 51.2 a game against 39.5)
GROUND_ONLY = frozenset({2, 5, 7, 30, 32, 37, 39, 40, 41, 44, 50, 103, 61, 64, 65, 83})
AIR_ONLY = frozenset({47, 58, 60, 62})
UNARMED = frozenset({9, 11, 35, 36, 42, 45, 46, 59, 63, 67, 69, 84, 97})    # (no Medic, 34: see above)


def can_hit(unit_type: int, target_type: int) -> bool:
    """A unit of this type can hit one of that type (a flyer: FLYERS), by its weapons alone."""
    if unit_type in UNARMED:
        return False
    air = target_type in FLYERS
    return not (air and unit_type in GROUND_ONLY or not air and unit_type in AIR_ONLY)


def enemy_of(matchup: str, race: str) -> Enemy:
    """The enemy in a matchup for a player of this race: "ZvZ", "Z" -> the Zerg (a mirror)."""
    races = matchup.split("v")
    if race not in races:
        raise ValueError(f"{race} does not play in {matchup}")
    return ENEMY[races[1] if races[0] == race else races[0]]
