"""The early rush inputs (gary/policy/rush.py RushSignals), on made-up sightings for every race and a mirror: what each
input says, the 10 s door window, the 10:00 cap, the FeatureSpec layout (an old checkpoint's unchanged), and the
MacroTracker feeding them (look, features, copy).

Run: python tests/test_rush_signals.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from gary.policy.macro import OTHER, FeatureSpec, MacroTracker, encode  # noqa: E402
from gary.policy.rush import K, NAMES, UNTIL, WINDOW, RushSignals  # noqa: E402

ME, FOE = 0, 1
STARTS = [(500, 500), (3500, 3500)]
TILE = 32


def unit(owner, t, x, y, tag, completed=True):
    return {"owner": owner, "type": t, "x": x, "y": y, "tag": tag, "completed": completed}


def base(hall=106):
    """The player's main: its hall and a Barracks-sized building beside it."""
    return [unit(ME, hall, 500, 500, 1), unit(ME, 109, 600, 500, 2)]


def f(x, name):
    return float(x[NAMES.index(name)])


def test_nothing_seen_is_all_zero():
    r = RushSignals(ME, STARTS, (510, 490))
    r.look(base(), 24)
    assert not r.features(24).any()


def test_scouting_cues_per_race():
    for hall, prod, gas in ((131, 142, 149), (106, 111, 110), (154, 160, 157)):   # the enemy Zerg, Terran, Protoss
        r = RushSignals(ME, STARTS, (500, 500))
        r.look(base() + [unit(FOE, hall, 3500, 3500, 10), unit(FOE, prod, 3400, 3500, 11, completed=False),
                         unit(FOE, gas, 3600, 3500, 12)], 24 * 60)
        x = r.features(24 * 60)
        assert abs(f(x, "halls_seen") - 1 / 3) < 1e-3 and abs(f(x, "prod_seen") - 1 / 3) < 1e-3
        assert f(x, "prod_done") == 0 and f(x, "gas_seen") == 1
        r.look(base() + [unit(FOE, prod, 3400, 3500, 11)], 24 * 70)       # (finished: the same building, counted once)
        x = r.features(24 * 70)
        assert f(x, "prod_done") == 1 and abs(f(x, "prod_seen") - 1 / 3) < 1e-3
        assert f(x, "proxy") == 0 and f(x, "door_supply") == 0          # (in the enemy's main: no proxy, no door)


def test_proxy_needs_near_own_buildings_and_own_side():
    r = RushSignals(ME, STARTS, (500, 500))
    r.look(base() + [unit(FOE, 111, 36 * TILE, 15 * TILE + 16, 20, completed=False)], 24 * 90)  # 20 tiles: a proxy
    assert f(r.features(24 * 90), "proxy") == 0.5
    r.look(base() + [unit(FOE, 109, 500 + 5 * TILE, 500, 21)], 24 * 91)    # a Supply Depot near: not a proxy type
    assert f(r.features(24 * 91), "proxy") == 0.5
    far = RushSignals(ME, STARTS, (500, 500))
    far.look(base() + [unit(FOE, 160, 500 + 40 * TILE, 500, 22)], 24 * 90)   # 40 tiles away: not
    assert f(far.features(24 * 90), "proxy") == 0
    theirs = RushSignals(ME, [(500, 500), (1300, 500)], (500, 500))
    theirs.look(base() + [unit(FOE, 160, 1200, 500, 23)], 24 * 90)           # nearer the other start: their own base
    assert f(theirs.features(24 * 90), "proxy") == 0


def test_floating_barracks_is_no_proxy():
    """TvT's scouting Barracks floats over the enemy's base: off the tile grid, or moving, it is no proxy (once seen
    so, never); a landed one is (the pros' TvT before this fix: 39% of player-games read a proxy)."""
    r = RushSignals(ME, STARTS, (500, 500))
    r.look(base() + [unit(FOE, 111, 36 * TILE + 9, 15 * TILE + 5, 30)], 24 * 200)        # floating: off the grid
    assert f(r.features(24 * 200), "proxy") == 0
    r.look(base() + [unit(FOE, 111, 36 * TILE, 15 * TILE + 16, 30)], 24 * 201)           # passes a grid point: still not
    assert f(r.features(24 * 201), "proxy") == 0
    m = RushSignals(ME, STARTS, (500, 500))
    m.look(base() + [unit(FOE, 113, 36 * TILE, 15 * TILE + 16, 31)], 24 * 200)          # a Factory on the grid: a proxy
    assert f(m.features(24 * 200), "proxy") == 0.5
    m.look(base() + [unit(FOE, 113, 37 * TILE, 15 * TILE + 16, 31)], 24 * 201)          # ...that moves: it lifted off
    assert f(m.features(24 * 201), "proxy") == 0
    g = RushSignals(ME, STARTS, (500, 500))
    g.look(base() + [unit(FOE, 160, 36 * TILE + 9, 15 * TILE + 5, 32)], 24 * 200)       # a Gateway never lifts
    assert f(g.features(24 * 200), "proxy") == 0.5
    c = m.copy()
    assert c.flyers == {31} and c.flyers is not m.flyers and c.where is not m.where


def test_static_near_every_race():
    for t in (125, 162, 146, 143):
        r = RushSignals(ME, STARTS, (500, 500))
        r.look(base() + [unit(FOE, t, 600 + 8 * TILE, 500, 30)], 24 * 120)
        assert f(r.features(24 * 120), "static_near") == 0.5, t
        r2 = RushSignals(ME, STARTS, (500, 500))
        r2.look(base() + [unit(FOE, t, 600 + 20 * TILE, 500, 30)], 24 * 120)
        assert f(r2.features(24 * 120), "static_near") == 0, t


def test_door_window_and_since():
    r = RushSignals(ME, STARTS, (500, 500))
    lings = [unit(FOE, 37, 600 + 5 * TILE, 500 + k, 40 + k) for k in range(6)]     # 6 Zerglings: supply x2 6
    r.look(base() + lings + [unit(FOE, 41, 650, 500, 50)], 24 * 150)
    x = r.features(24 * 150)
    assert abs(f(x, "door_supply") - 6 / 16) < 1e-3 and f(x, "door_workers") == 0.25
    assert f(x, "door_ever") == 1 and f(x, "door_since") == 0
    for s in range(151, 158):                                  # gone from sight: the most within WINDOW stays
        r.look(base(), 24 * s)
    assert abs(f(r.features(24 * 157), "door_supply") - 6 / 16) < 1e-3
    for s in range(158, 175):
        r.look(base(), 24 * s)
    x = r.features(24 * 174)
    assert f(x, "door_supply") == 0 and f(x, "door_ever") == 1
    assert abs(f(x, "door_since") - 24 / 180) < 1e-3
    assert WINDOW == 240


def test_door_counts_fighters_not_scouts_far():
    r = RushSignals(ME, STARTS, (500, 500))
    r.look(base() + [unit(FOE, 0, 600 + 15 * TILE, 500, 60)], 24 * 100)       # a Marine 15 tiles out: no door
    assert f(r.features(24 * 100), "door_ever") == 0
    r.look(base() + [unit(FOE, 65, 600 + 3 * TILE, 500, 61)], 24 * 101)        # a Zealot at the door: 4
    assert f(r.features(24 * 101), "door_supply") == 0.25


def test_cap_at_10_00():
    r = RushSignals(ME, STARTS, (500, 500))
    r.look(base() + [unit(FOE, 37, 650, 500, 70)], UNTIL)
    assert r.features(UNTIL).any()
    r.look(base() + [unit(FOE, 162, 650, 500, 71)], UNTIL + 24)               # nothing updates after it
    assert not r.features(UNTIL + 24).any()
    assert 71 not in r.static


def test_mirror_both_views():
    """A mirror (ZvZ): each player's own view, the other the enemy."""
    a, b = RushSignals(0, STARTS, (500, 500)), RushSignals(1, STARTS, (3500, 3500))
    units = [unit(0, 131, 500, 500, 1), unit(1, 131, 3500, 3500, 2), unit(1, 37, 600, 500, 3), unit(1, 37, 610, 500, 4)]
    a.look(units, 24 * 140)
    b.look(units, 24 * 140)
    assert f(a.features(24 * 140), "door_supply") == 0.125 and f(b.features(24 * 140), "door_supply") == 0


def test_spec_layout_and_old_checkpoints():
    old = FeatureSpec(race="T", own_types=[7], seen_types=[37], decisions=[(0, 7), OTHER])
    new = FeatureSpec(**{**old.to_dict(), "rush": NAMES})
    assert new.size == old.size + K
    assert "rush" not in {k for k, v in FeatureSpec(**{k: v for k, v in old.to_dict().items() if k != "rush"}).to_dict().items()
                          if v}
    n = 2
    args = (np.zeros(n), np.zeros((n, 4)), np.zeros((n, 228, 2)), np.zeros((n, 228)), np.zeros((n, 228)),
            np.zeros((n, 2)), np.zeros(n), None)
    xo = encode(old, *args)
    xn = encode(new, *args, rush=np.ones((n, K)))
    assert np.array_equal(xn[:, :old.size], xo) and np.all(xn[:, old.size:] == 1)
    assert np.all(encode(new, *args)[:, old.size:] == 0)         # (no inputs given: 0)


def test_tracker_feeds_them_and_copies():
    spec = FeatureSpec(race="T", own_types=[7, 106], seen_types=[37], decisions=[(0, 7), OTHER], rush=NAMES)
    t = MacroTracker(spec, ME)
    t.rush = RushSignals(ME, STARTS, (500, 500))
    me = {"minerals": 50, "gas": 0, "supply_used": 4, "supply_max": 10}
    obs = {"frame": 24 * 150, "me": me, "units": base() + [unit(FOE, 37, 650, 500, 3)]}
    t.look(obs)
    c = t.copy()
    obs2 = {"frame": 24 * 151, "me": me, "units": base() + [unit(FOE, 162, 650, 500, 9)]}
    x = c.features(obs2, {})
    assert f(x[0, spec.size - K:], "door_supply") == 0.0625 and f(x[0, spec.size - K:], "static_near") == 0.5
    assert 9 not in t.rush.static and 9 in c.rush.static            # (the copy read; the live tracker untouched)
    plain = MacroTracker(FeatureSpec(race="T", own_types=[7], seen_types=[37], decisions=[(0, 7), OTHER]), ME)
    plain.look(obs)                                                  # (a model without them: no rush, nothing changes)
    assert plain.rush is None


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"ok   {name}")
            except Exception as e:  # noqa: BLE001
                fails += 1
                print(f"FAIL {name}: {type(e).__name__}: {e}")
    sys.exit(1 if fails else 0)
