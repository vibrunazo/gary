"""Task 39b's scouting options without a game (docs/SCOUTING_AUDIT.md §4): the route around neutral blockers
(scoutpath, gary/terrain.py detour) on a made-up grid and on the Colorless Fate start pair, the Comsat due's draw and
its bio/mech rule (comsatdue), the pros' scout stays (watchpro), and the race keys of the Overlord main post (postsmain)
and the flyer check (flyercheck).

Run: python -m pytest tests/test_scout_options.py   (or plain: python tests/test_scout_options.py)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from gary.terrain import detour  # noqa: E402

EGG = 36


def test_detour_goes_around_a_wall_of_eggs():
    # an open field 64x64 minitiles: a wall with a 15-minitile gap in it, the gap filled by three eggs; the way round
    # is the wall's open end
    walk = np.ones((64, 64), bool)
    walk[30:34, 0:50] = False
    walk[30:34, 20:35] = True                      # the gap (as Colorless Fate's back way: 120 px)
    eggs = [{"type": EGG, "owner": 11, "x": (21 + 3 * k) * 8, "y": 32 * 8} for k in range(5)]
    start, goal = (27 * 8, 10 * 8), (27 * 8, 54 * 8)
    route = detour(walk, eggs, start, goal)
    assert route and route[-1] == goal
    # every waypoint clear of the eggs, and the route through the wall's open end (x past 50 minitiles)
    assert all(math.dist(p, (e["x"], e["y"])) > 24 for p in route for e in eggs)
    assert max(p[0] for p in route) >= 50 * 8
    # without the eggs it goes straight through the gap
    straight = detour(walk, [], start, goal)
    assert straight and max(p[0] for p in straight) < 40 * 8
    # walled in: no route
    shut = walk.copy()
    shut[30:34, :] = False
    assert detour(shut, [], start, goal) == []


def test_detour_colorless_fate_start_pair():
    """The map's two starts: the game's own route (the terrain alone) runs through the Zerg Eggs by each main's back
    way; the detour keeps clear of them and gets there."""
    try:
        from eval.league import ladder_maps
        path = ladder_maps(["Colorless Fate 1.1"])["Colorless Fate 1.1"]
        from gary.env import Game
        from gary.mapinfo import MapInfo
        g = Game.scenario(str(path))
    except (Exception, SystemExit) as e:          # no game data or ladder maps here
        print(f"skip: {e}")
        return
    try:
        g.step(24)
        mi = MapInfo.from_game(g)
        walk = g.terrain()[0]
        neutrals = [u for u in g.observe()["units"] if u["owner"] == 11]
    finally:
        g.close()
    starts = [b.center for b in mi.bases if b.start]
    eggs = [(u["x"], u["y"]) for u in neutrals if u["type"] == EGG]
    assert len(starts) == 2 and len(eggs) >= 6
    blind = detour(walk, [], starts[0], starts[1], leg=32)
    assert min(math.dist(p, e) for p in blind for e in eggs) < 24          # the bug: through the eggs
    for a, b in ((0, 1), (1, 0)):
        route = detour(walk, neutrals, starts[a], starts[b], leg=32)
        assert route and route[-1] == (int(starts[b][0]), int(starts[b][1]))
        assert min(math.dist(p, e) for p in route for e in eggs) > 40
    # the far wall out of sight (a neutral unit in the fog isn't in the view; Task 39b's PvZ smoke): the spot where
    # the scout got nearest, just short of it, stands for the wall
    for a, b in ((0, 1), (1, 0)):
        wall = [e for e in eggs if math.dist(e, starts[b]) < math.dist(e, starts[a])]
        seen = [u for u in neutrals if (u["x"], u["y"]) not in wall]
        blind = detour(walk, seen, starts[a], starts[b], leg=32)
        assert min(math.dist(p, e) for p in blind for e in wall) < 24
        mid = (sum(e[0] for e in wall) / len(wall), sum(e[1] for e in wall) / len(wall))
        short = min(blind, key=lambda p: math.dist(p, mid))
        route = detour(walk, seen, starts[a], starts[b], leg=32, avoid=[short])
        assert route and min(math.dist(p, e) for p in route for e in wall) > 40


def _fake_t(enemy="Z", frame=0):
    count = {}
    macro = SimpleNamespace(count=lambda mine, uid: count.get(uid, 0),
                            plan=lambda act, uid, *a: {"kind": "build"})
    g = SimpleNamespace(race=SimpleNamespace(letter="T"), enemy=SimpleNamespace(race=enemy), slot=0, game_seed=4004,
                        hi=SimpleNamespace(frame=frame, slot=0, side="T"), macro=macro)
    return g, count


def test_comsat_due():
    from gary import terran as T
    from gary.agent.scouting import COMSAT_DUE, PRESSURE_AT, ComsatDue, pressure_bin
    assert [pressure_bin(n) for n in (0, 2, 3, 5, 6, 40)] == ["0-2", "0-2", "3-5", "3-5", "6+", "6+"]
    for row in COMSAT_DUE["TvZ"].values():
        assert list(row) == sorted(row) and len(row) == 10
    # bio (an Academy first): drawn at 4:00, asked once due, again only after COMSAT_ASK_AGAIN, not once it stands
    g, count = _fake_t()
    c = ComsatDue(g)
    lings = [{"type": 37, "owner": 1, "tag": k} for k in range(14)]       # 7 orders: the "6+" row
    count[T.ACADEMY] = 1
    c.observe({"units": lings}, [])
    g.hi.frame = PRESSURE_AT + 1
    c.observe({"units": []}, [])
    assert c.due in COMSAT_DUE["TvZ"]["6+"] or c.due == math.inf
    if c.due < math.inf:
        g.hi.frame = int(c.due * 1440)
        goal = c.next_goal({}, [], [], {})
        assert goal is not None and goal["id"] == T.COMSAT
        assert c.next_goal({}, [], [], {}) is None                       # (asked: not again at once)
        count[T.COMSAT] = 1
        g.hi.frame += 60 * 24
        assert c.next_goal({}, [], [], {}) is None
    # mech (a Factory first): never a goal
    g, count = _fake_t()
    c = ComsatDue(g)
    count[T.FACTORY] = 1
    c.observe({"units": []}, [])
    g.hi.frame = 2
    count[T.ACADEMY] = 1
    c.observe({"units": []}, [])
    g.hi.frame = PRESSURE_AT + 1
    c.observe({"units": []}, [])
    g.hi.frame = 10 * 1440
    assert not c.bio() and c.next_goal({}, [], [], {}) is None
    # no table (TvT, TvP) or not a Terran: nothing
    g, _ = _fake_t("T")
    assert ComsatDue(g).table is None
    g, _ = _fake_t()
    g.race.letter = "P"
    assert ComsatDue(g).table is None


def test_race_keys():
    from gary.agent.army import LEAVE_AT
    from gary.agent.army_rules import FLYER_CHECK, POST_MAIN_UNTIL
    # watchpro: the Terran and Protoss non-mirrors (the races with a worker scout; the mirrors left as they were)
    assert set(LEAVE_AT) == {"TvZ", "TvP", "PvZ", "PvT"}
    assert all(list(r) == sorted(r) and len(r) == 10 for r in LEAVE_AT.values())
    # postsmain: ZvP only (ZvT keeps the posts; ZvZ waits for its own drill); flyercheck: PvZ's Corsair only
    assert set(POST_MAIN_UNTIL) == {("Z", "P")}
    assert FLYER_CHECK == {("P", "Z"): 60}


def test_options_leave_the_builds_alone():
    """The options exist and change only what they name; no playing build carries them, and the dev builds only those
    Task 39b's drills passed (docs/SCOUTING_AUDIT.md §4.6: gt1dev comsatdue, gp1dev scoutpath and flyercheck)."""
    from gary.agent.manifests import manifest_of
    for name in ("gt1", "gz1", "gp1", "gt1dev", "gz1dev", "gp1dev"):
        m = manifest_of(name)
        assert m["army"].get("watch_mode") is None and not m["army"].get("posts_main")
        assert bool(m["macro"].get("comsat_due")) == (name == "gt1dev")
        assert bool(m["army"].get("scout_path")) == (name == "gp1dev")
        assert ("flyercheck" in m["army"].get("rules", ())) == (name == "gp1dev")
    m = manifest_of("gt1dev+scoutpath+watchpro+comsatdue")
    assert m["army"]["scout_path"] and m["army"]["watch"] and m["army"]["watch_mode"] == "pro" and m["macro"]["comsat_due"]
    assert "flyercheck" in manifest_of("gp1dev+flyercheck")["army"]["rules"]
    assert manifest_of("gz1dev+postsmain")["army"]["posts_main"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
