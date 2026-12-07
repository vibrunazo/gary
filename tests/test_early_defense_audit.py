"""eval/early_defense_audit.py: the rush classes, the defender's measures and the worker collapse (Task 40a)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.early_defense_audit import category, collapse_at, reactions, rush_class  # noqa: E402


def _it(name, t, conf="ordered"):
    return {"name": name, "t": t, "conf": conf, "kind": "unit"}


def test_zerg_classes():
    assert rush_class([_it("Spawning Pool", 36), _it("Zergling", 80)], "Z") == "pool_4"
    assert rush_class([_it("Spawning Pool", 55), _it("Hatchery", 100)], "Z") == "pool_9"
    # a hatchery first, then the pool: not an early pool, whatever its time
    assert rush_class([_it("Hatchery", 50), _it("Spawning Pool", 60)], "Z") == "macro"
    flood = [_it("Hatchery", 60), _it("Spawning Pool", 75)] + [_it("Zergling", 150)] * 6
    assert rush_class(flood, "Z") == "ling_flood"
    assert rush_class([_it("Spawning Pool", 84), _it("Hatchery", 100)], "Z") == "macro"
    # a cancelled pool doesn't count
    assert rush_class([_it("Spawning Pool", 36, "cancelled?"), _it("Hatchery", 100)], "Z") == "macro"


def test_terran_classes():
    bbs = [_it("Barracks", 60), _it("Barracks", 70)]
    assert rush_class(bbs, "T") == "rax_rush"
    assert rush_class(bbs + [_it("Refinery", 100)], "T") == "macro"
    marines = [_it("Barracks", 70), _it("Refinery", 140)] + [_it("Marine", 130 + 8 * i) for i in range(8)]
    assert rush_class(marines, "T") == "rax_rush"
    assert rush_class(marines + [_it("Command Center", 200)], "T") == "macro"
    bunker = [_it("Barracks", 70), _it("Bunker", 120), _it("Command Center", 230)]
    assert rush_class(bunker, "T") == "bunker_rush"
    # a Terran's early Bunker against a Zerg's early pool is a defense, not a rush
    assert rush_class(bunker, "T", [_it("Spawning Pool", 36)], "Z") == "macro"


def test_protoss_classes():
    assert rush_class([_it("Gateway", 70), _it("Gateway", 100)], "P") == "gate_rush"
    assert rush_class([_it("Gateway", 70), _it("Gateway", 100), _it("Assimilator", 120)], "P") == "macro"
    zealots = [_it("Gateway", 70), _it("Assimilator", 120)] + [_it("Zealot", 150 + 10 * i) for i in range(4)]
    assert rush_class(zealots, "P") == "gate_rush"
    assert rush_class(zealots + [_it("Nexus", 200)], "P") == "macro"


def test_reactions():
    items = [_it("SCV", 100), _it("SCV", 130), _it("SCV", 290), _it("SCV", 310), _it("Barracks", 70),
             _it("Bunker", 150), _it("Marine", 120), _it("Marine", 200), _it("Marine", 260), _it("Command Center", 250),
             _it("Refinery", 160), _it("Factory", 240), _it("Supply Depot", 200, "cancelled?")]
    r = reactions(items, "T")
    assert r["static"] == 150 and r["fighter"] == 120
    assert r["fighters_210"] == 2 and r["fighters_270"] == 3
    assert r["workers_2_5"] == 2                      # the SCVs at 130 and 290
    assert r["hall2"] == 250 and r["gas"] == 160 and r["tech"] == 240 and r["cancels_5"] == 1
    z = reactions([_it("Zergling", 100), _it("Zergling", 150), _it("Creep Colony", 200)], "Z")
    assert z["fighters_210"] == 4 and z["static"] == 200    # (a Zergling order is a pair)


def test_collapse():
    workers = [(100, 10), (150, 14), (180, 16), (200, 12), (230, 8), (300, 9)]
    assert collapse_at(workers, 170) == 230             # 8 is half of the 16 it had
    assert collapse_at(workers, None) is None
    assert collapse_at([(100, 6), (200, 3)], 50) is None  # under the floor: too few to call a collapse
    # a later peak doesn't make an earlier dip a collapse (the GP330a Octagon case)
    assert collapse_at([(100, 18), (240, 19), (260, 13), (480, 40)], 240) is None


def test_category():
    assert category("SCV") == "worker" and category("Zergling (alarm)") == "army"
    assert category("Bunker") == "static" and category("expand") == "expand" and category(None) == "none"
    assert category("Factory") == "tech" and category("Refinery") == "gas" and category("Supply Depot") == "supply"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
