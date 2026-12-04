"""Option fairask without a game (fast; docs/PVZ_TRUNK.md §9.1): the commit question goes to the cluster asked longest
ago, so every cluster is asked once a cycle however the clusters list reorders between asks; the plain rotation (the
default) can pass one over.

Run: python -m pytest tests/test_fair_ask.py   (or plain: python tests/test_fair_ask.py)
"""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace as NS

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from gary.agent import army as A  # noqa: E402
from gary.races import AIR_FIGHTERS  # noqa: E402

CORSAIR = 60
assert CORSAIR in AIR_FIGHTERS
ZEALOT = 65


def _cluster(cell: int, air: bool) -> list[dict]:
    return [{"type": CORSAIR if air else ZEALOT, "c": cell}]


def _asker():
    cls = next(c for c in vars(A).values() if isinstance(c, type) and hasattr(c, "_stalest"))
    a = cls.__new__(cls)
    a.g = NS(hi=NS(frame=0))
    a.tracker = NS(densest=lambda group: group[0]["c"])
    a.asked_at = []
    return a


def test_every_cluster_asked_once_a_cycle_whatever_the_order():
    a = _asker()
    g1, g2, air = _cluster(10, False), _cluster(100, False), _cluster(200, True)
    # the list's order changes every question (biggest first moves around), as in play
    orders = [[g1, g2, air], [g2, g1, air], [g1, air, g2], [air, g1, g2], [g2, air, g1], [g1, g2, air]]
    asked = []
    for k, cl in enumerate(orders):
        a.g.hi.frame = k * 40
        asked.append(a._stalest(cl)[0]["c"])
    assert sorted(asked[:3]) == [10, 100, 200] and sorted(asked[3:]) == [10, 100, 200], asked
    # the plain rotation over the same lists passes the air cluster over in the first cycle
    rot = [cl[k % len(cl)][0]["c"] for k, cl in enumerate(orders)]
    assert sorted(rot[:3]) != [10, 100, 200], rot


def test_a_cluster_that_moved_a_cell_keeps_its_history():
    a = _asker()
    g1, air = _cluster(10, False), _cluster(200, True)
    a.g.hi.frame = 0
    assert a._stalest([g1, air])[0]["c"] == 10
    a.g.hi.frame = 60
    assert a._stalest([g1, air])[0]["c"] == 200
    a.g.hi.frame = 120                              # (the ground cluster drifted one cell: still the same one)
    assert a._stalest([_cluster(11, False), _cluster(201, True)])[0]["c"] == 11


def test_off_by_default():
    from gary.agent.manifests import manifest_of
    for name in ("gt1", "gz1", "gp1", "gt1dev", "gz1dev", "gp1dev"):
        assert not manifest_of(name)["army"].get("fair_ask"), name
    assert manifest_of("gp1dev+fairask")["army"]["fair_ask"] is True


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
