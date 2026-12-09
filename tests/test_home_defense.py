"""#72 without a game (fast): small squads defend the base (option homedefend) and a parked build yields its money to
fighters while the base is attacked (option parkyield). Both STOP-GAP (AGENTS.md), opt-in, in none of the six builds.

The geometry is a live ZvZ's (#72, 4:30-6:32): 4 Zerglings at the main's ramp, 3 of the enemy's in the main's mineral
line 16 tiles away. Under the army model's MIN_SUP nothing asks about them, and out of the fight layer's 12-tile watch
nothing decides for them: without the option they stand. The same squad sizes for Terran (3 Marines) and Protoss (a
Zealot) stand the same way.

Run: python tests/test_home_defense.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace as NS

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from gary.agent import army_rules as AR  # noqa: E402
from gary.agent import macro as M  # noqa: E402
from gary.agent.army import MIN_SUP, LearnedArmy  # noqa: E402
from gary.policy.army import supply_x2  # noqa: E402
from gary.race import Race  # noqa: E402

TILE = 32
HATCH, CC, NEXUS = 131, 106, 154
LING, MARINE, ZEALOT, DRONE, SCV, PROBE = 37, 0, 65, 41, 7, 64
HALL = {"Z": HATCH, "T": CC, "P": NEXUS}
WORKER = {"Z": DRONE, "T": SCV, "P": PROBE}
ME, ENEMY = 0, 1


def _unit(tag, t, tx, ty, owner=ME, order=3):
    return {"tag": tag, "type": t, "x": tx * TILE, "y": ty * TILE, "owner": owner, "order": order, "completed": True}


class Log:
    def __enter__(self):
        self.rows = []
        self.saved = AR.LOG.decision
        AR.LOG.decision = lambda side, layer, f, choice, **kw: self.rows.append({"choice": choice, **kw})
        return self

    def __exit__(self, *a):
        AR.LOG.decision = self.saved


def _game(race: str, squad: list[tuple[int, int]], enemy: list[tuple[int, int, int]], frame=6000):
    """Gary of this race with its hall in the main at (120, 120), workers on its minerals at (121, 118), this squad
    (type, count) standing at its ramp at (110, 106) (16 tiles from the mineral line), and these enemy units."""
    R = Race.of(race)
    sent = []
    army = LearnedArmy.__new__(LearnedArmy)
    army.types = None
    army.model = NS(spec=NS(air=False))
    army.tracker = NS(cell=lambda x, y: int(y // (4 * TILE)) * 32 + int(x // (4 * TILE)))
    g = NS(hi=NS(side=race, frame=frame), slot=ME, race=R, army=army, army_types=set(R.army) | set(R.in_mode),
           motor=NS(start=sent.append))
    army.g = g
    mine = [_unit(1, HALL[race], 120, 120)] + [_unit(10 + i, WORKER[race], 121, 118, order=6) for i in range(6)]
    tag = 100
    for t, n in squad:
        for i in range(n):
            mine.append(_unit(tag, t, 110 + i % 2, 106 + i // 2))
            tag += 1
    foes = [_unit(500 + i, t, x, y, owner=ENEMY) for i, (t, x, y) in enumerate(enemy)]
    obs = {"frame": frame, "units": mine + foes}
    return g, obs, mine, sent


def _human10(race: str, squad):
    g, obs, mine, sent = _game(race, squad, [(LING, 120, 117), (LING, 121, 118), (LING, 122, 118)])
    army = [u for u in mine if u["type"] in g.army_types]
    assert sum(supply_x2(u["type"]) for u in army) < MIN_SUP            # (the dead zone: under the army's question)
    assert not g.army._clusters(army)
    return g, obs, mine, sent


def test_without_the_option_nothing_sends_them():
    """The dead zone as it was: the army model is never asked (no cluster: _human10 asserts it), and the squad is
    beyond the fight layer's watch of every enemy fighter (Zerg's roles and Terran/Protoss's fight roles: 12 tiles)."""
    import math
    from gary.agent import zerg_roles
    assert zerg_roles.WATCH == AR.HOME_DEFEND_CONTACT == 12 * TILE
    for race, squad in (("Z", [(LING, 4)]), ("T", [(MARINE, 3)]), ("P", [(ZEALOT, 1)])):
        g, obs, mine, sent = _human10(race, squad)
        foes = [u for u in obs["units"] if u["owner"] == ENEMY]
        ours = [u for u in mine if u["type"] in g.army_types]
        assert min(math.dist((u["x"], u["y"]), (e["x"], e["y"])) for u in ours for e in foes) > zerg_roles.WATCH


def test_a_small_squad_defends_the_mineral_line():
    for race, squad in (("Z", [(LING, 4)]), ("T", [(MARINE, 3)]), ("P", [(ZEALOT, 1)])):
        g, obs, mine, sent = _human10(race, squad)
        rule = AR.HomeDefend(g)
        with Log() as log:
            assert rule.step(obs, mine, mine) == "army:homedefend", race
        assert len(sent) == 1, race
        it = sent[0]
        squad_tags = {u["tag"] for u in mine if u["type"] in g.army_types}
        assert it.kind == "ARMY_ATTACK" and set(it.units) == squad_tags, (race, it)
        assert abs(it.target[0] - 120 * TILE) <= 2 * TILE and abs(it.target[1] - 117 * TILE) <= 2 * TILE, (race, it.target)
        assert log.rows and log.rows[0]["by"].startswith("rule: homedefend"), race
        # (not again at once: once a send, then HOME_DEFEND_AGAIN; and units on their way aren't standing)
        assert rule.step(obs, mine, mine) is None and len(sent) == 1
        for u in mine:
            if u["tag"] in squad_tags:
                u["order"] = 14
        g.hi.frame += AR.HOME_DEFEND_AGAIN
        assert rule.step(obs, mine, mine) is None and len(sent) == 1


def test_not_when_outweighed_nor_when_in_contact_nor_for_flyers():
    # outweighed 1.5 to 1: 1 Zergling against 3 (the fight layer's retreat's ratio)
    g, obs, mine, sent = _game("Z", [(LING, 1)], [(LING, 120, 117), (LING, 121, 118), (LING, 122, 118)])
    assert AR.HomeDefend(g).step(obs, mine, mine) is None and not sent
    # in contact already (within 12 tiles of an enemy fighter): the fight layer's
    g, obs, mine, sent = _game("Z", [(LING, 4)], [(LING, 112, 110), (LING, 121, 118)])
    assert AR.HomeDefend(g).step(obs, mine, mine) is None and not sent
    # only flyers at home (Mutalisks): Zerglings can't hit them
    g, obs, mine, sent = _game("Z", [(LING, 4)], [(43, 121, 118), (43, 122, 118)])
    assert AR.HomeDefend(g).step(obs, mine, mine) is None and not sent
    # nothing at home (the enemy outside the 12 tiles of the hall)
    g, obs, mine, sent = _game("T", [(MARINE, 3)], [(LING, 90, 90)])
    assert AR.HomeDefend(g).step(obs, mine, mine) is None and not sent


def test_an_asked_cluster_is_the_army_models():
    """A squad of MIN_SUP or more is a cluster the army model is asked about: the rule leaves it alone."""
    g, obs, mine, sent = _game("Z", [(LING, 10)], [(LING, 120, 117), (LING, 121, 118)])
    assert g.army._clusters([u for u in mine if u["type"] in g.army_types])
    assert AR.HomeDefend(g).step(obs, mine, mine) is None and not sent


def test_the_option_in_the_manifests():
    from gary.agent.manifests import manifest_of
    for b in ("gt1", "gz1", "gp1", "gt1dev", "gz1dev", "gp1dev"):
        m = manifest_of(b)
        assert "homedefend" not in m["army"].get("rules", ()), b
        assert not m["macro"].get("park_yield"), b
    for b in ("gt1dev", "gz1dev", "gp1dev"):
        m = manifest_of(b + "+homedefend+parkyield")
        assert "homedefend" in m["army"]["rules"] and m["macro"]["park_yield"] is True, b


def _macro(race: str, parked: list[str], minerals: int, enemy: list[tuple[int, int, int]], yield_on=True):
    """A macro with these builds parked (their builders waiting at the spots) and the base as _game's."""
    g, obs, mine, _ = _game(race, [], enemy)
    R = g.race
    by_name = {v: k for k, v in R.names.items()}
    g.parked = [NS(unit_type=by_name[n], data={}) for n in parked]
    g.committed = lambda: sum(R.costs[t.unit_type][0] for t in g.parked)
    m = M.LearnedMacro.__new__(M.LearnedMacro)
    m.g, m.park_yield = g, yield_on
    m.saved, m.card, m.gas_ahead, m.queued, m.queued_builds = None, None, False, [], []
    me = {"minerals": minerals, "gas": 0}
    unit = lambda n: {"act": M.TRAIN if race != "Z" else M.MORPH, "id": by_name[n]}
    afford = lambda n: m._affordable(unit(n), obs, mine, [], me, plan={"cost": R.costs[by_name[n]][:2]})
    return afford


def test_a_parked_spire_yields_to_zerglings_while_attacked():
    lings = [(LING, 120, 117), (LING, 121, 118), (LING, 122, 118)]
    # human10 at 4:40: 200 minerals, the Spire parked (200): a Zergling's 50 refused as it was
    assert not _macro("Z", ["Spire"], 200, lings, yield_on=False)("Zergling")
    assert _macro("Z", ["Spire"], 200, lings)("Zergling")
    # a defensive build keeps its money (a Sunken's Creep Colony, a Spawning Pool)
    assert not _macro("Z", ["Creep Colony"], 75, lings)("Zergling")
    assert not _macro("Z", ["Spawning Pool"], 200, lings)("Zergling")
    # nothing at home: the Spire keeps its money (a normal game unaffected)
    assert not _macro("Z", ["Spire"], 200, [(LING, 60, 60)])("Zergling")
    # not for a worker
    assert not _macro("Z", ["Spire"], 200, lings)("Drone")
    # Terran and Protoss: a Starport / Robotics Facility yields to a Marine / Zealot; a Bunker / Cannon doesn't
    assert _macro("T", ["Starport"], 150, lings)("Marine")
    assert not _macro("T", ["Bunker"], 100, lings)("Marine")
    assert _macro("P", ["Robotics Facility"], 200, lings)("Zealot")
    assert not _macro("P", ["Photon Cannon"], 150, lings)("Zealot")


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
