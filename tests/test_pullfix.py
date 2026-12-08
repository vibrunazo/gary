"""The pull rule's two bug fixes (option pullfix, Task 40b-1; docs/EARLY_DEFENSE_AUDIT.md §4 #3) on recorded crisis
frames: Gary's view at given seconds of its league games lost early to a 9 pool (tests/fixtures/pull_frames.json,
written by eval/pull_frames.py), and on made-up mirror frames. No game is played.

  cap      the max_enemy 8 cap kept from the 9:00 Mutalisks stood the rule down against 9+ Zerglings at 2:30: with
           pullfix it holds only from 6:00 (the same units at 6:00: no pull again)
  natural  Zerglings at Gary's buildings at the natural, no finished Command Center there, never called a pull: with
           pullfix they do, the SCVs from the main
  calm, both  frames without a crisis (1:30) and frames the dev rule already pulled on: the same either way

Run: python tests/test_pullfix.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from eval.pull_frames import CAP_ONLY, DEV, FIX, FIXTURE, pulls  # noqa: E402
from gary.agent.fight import NATURAL_PX, THREAT_PX  # noqa: E402
from gary.policy.army import is_building, supply_x2  # noqa: E402

NAT_ONLY = {**DEV, "natural": True}
SIX = 360 * 24


def frames(kind: str) -> list:
    out = [c for c in json.loads(FIXTURE.read_text(encoding="utf-8")) if c["kind"] == kind]
    assert out, f"no {kind} frames in the fixture"
    return out


def call(c: dict, options: dict, frame: int | None = None):
    return pulls(c["units"], 0, c["race"], c["natural"], c["t_s"] * 24 if frame is None else frame, options)


def test_calm_frames_no_pull_either_way():
    for c in frames("calm"):
        assert call(c, DEV) is None and call(c, FIX) is None, c["game"]


def test_dev_pulls_unchanged():
    for c in frames("both"):
        a, b = call(c, DEV), call(c, FIX)
        assert a is not None and b is not None, c["game"]
        assert a["cc"] == b["cc"], c["game"]                       # (from the same Command Center)


def test_early_cap_lifted_before_6_00_only():
    for c in frames("cap"):
        assert c["t_s"] < 360
        assert call(c, DEV) is None and call(c, CAP_ONLY) is not None, c["game"]
        halls = [(u["x"], u["y"]) for u in c["units"] if u["owner"] == 0 and u["type"] == 106 and u["completed"]]
        near = max(sum(supply_x2(u["type"]) for u in c["units"] if u["owner"] == 1
                       and math.dist((u["x"], u["y"]), h) < THREAT_PX) for h in halls)
        assert near > DEV["max_enemy"], (c["game"], near)          # (more than the cap: what stood the rule down)
        assert call(c, CAP_ONLY, SIX) is None and call(c, DEV, SIX) is None, c["game"]   # the cap holds from 6:00


def test_natural_buildings_pull_from_the_main():
    for c in frames("natural"):
        assert call(c, DEV) is None, c["game"]
        p = call(c, FIX)
        assert p is not None and call(c, NAT_ONLY) is not None, c["game"]
        nat = tuple(c["natural"])
        halls = [(u["x"], u["y"]) for u in c["units"] if u["owner"] == 0 and u["type"] == 106 and u["completed"]]
        assert all(math.dist(h, nat) >= NATURAL_PX for h in halls), c["game"]       # (no finished CC at the natural)
        assert tuple(p["cc"]) == min(halls, key=lambda h: math.dist(h, nat))         # the SCVs from the main
        at_nat = [(u["x"], u["y"]) for u in c["units"] if u["owner"] == 0 and is_building(u["type"])
                  and math.dist((u["x"], u["y"]), nat) < NATURAL_PX]
        assert any(math.dist(p["to"], b) < THREAT_PX for b in at_nat), c["game"]      # to the natural's buildings


def test_defaults_unchanged():
    """The options' defaults: the dev rule's calls on every recorded frame, the same."""
    off = {**DEV, "max_enemy_after_s": None, "natural": False}
    for c in json.loads(FIXTURE.read_text(encoding="utf-8")):
        for f in (c["t_s"] * 24, SIX):
            assert call(c, DEV, f) == call(c, off, f), (c["game"], f)


# made-up mirror frames (TvT, PvP): Gary's main at (500, 500), its natural at (1200, 900)
MAIN, NAT = (500, 500), (1200, 900)


def unit(owner, t, xy, tag, completed=True):
    return {"owner": owner, "type": t, "x": xy[0], "y": xy[1], "tag": tag, "completed": completed}


def mirror(race: str, enemy: list, nat_hall: bool = False) -> dict:
    hall, worker, prod = {"T": (106, 7, 111), "P": (154, 64, 160)}[race]
    units = [unit(0, hall, MAIN, 1)] + [unit(0, worker, (560 + 8 * k, 520), 10 + k) for k in range(12)]
    units += [unit(0, prod, (NAT[0] - 60, NAT[1] - 40), 2)]                # a production building at the natural
    if nat_hall:
        units.append(unit(0, hall, NAT, 3))
    return {"race": race, "natural": list(NAT), "t_s": 150,
            "units": units + [unit(1, t, xy, 100 + k) for k, (t, xy) in enumerate(enemy)]}


def test_mirrors():
    for race, fighter, w in (("T", 0, 7), ("P", 65, 64)):
        scout = mirror(race, [(w, (NAT[0] - 40, NAT[1]))])                  # a worker scouting the natural
        assert call(scout, DEV) is None and call(scout, FIX) is None, race
        far = mirror(race, [(fighter, (2400, 2400)), (fighter, (2420, 2400))])   # fighters far from any building
        assert call(far, DEV) is None and call(far, FIX) is None, race
        main = mirror(race, [(fighter, (MAIN[0] + 100, MAIN[1])), (fighter, (MAIN[0] + 120, MAIN[1]))])
        a, b = call(main, DEV), call(main, FIX)                              # at the main: the same pull
        assert a is not None and a == b, race
        nat = mirror(race, [(fighter, (NAT[0] - 20, NAT[1])), (fighter, (NAT[0], NAT[1] + 20))])
        assert call(nat, DEV) is None and call(nat, FIX)["cc"] == MAIN, race   # at the natural's building: from the main
        held = mirror(race, [(fighter, (NAT[0] - 20, NAT[1])), (fighter, (NAT[0], NAT[1] + 20))], nat_hall=True)
        a, b = call(held, DEV), call(held, FIX)                              # a finished hall there: its own anchor
        assert a is not None and a == b and a["cc"] == NAT, race


def test_manifests():
    from gary.agent.manifests import manifest_of
    for name in ("gt1dev", "gp1dev"):
        base = manifest_of(name)["fight"]["rule_options"]["pull"]
        fix = manifest_of(name + "+pullfix")["fight"]["rule_options"]["pull"]
        assert base == DEV and fix == FIX, name
    z = manifest_of("gz1dev+pullfix")                                       # (no pull rule: nothing to fix)
    assert "pull" not in ((z.get("fight") or {}).get("before") or ()) and \
        "pull" not in ((z.get("fight") or {}).get("rule_options") or {})


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"ok   {name}")
            except Exception as e:  # noqa: BLE001
                fails += 1
                print(f"FAIL {name}: {type(e).__name__}: {e!r}")
    sys.exit(1 if fails else 0)
