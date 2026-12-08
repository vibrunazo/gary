"""The pull rule's crisis frames from Gary's recorded early losses (Task 40b-1, option pullfix): each league game Gary
lost early to a rush (runs/t40a/gary.json, eval/early_defense_audit.py; league games only, gt1dev or gp1dev against
gz1dev: no Steamhammer games), re-played, Gary's view looked at every second from 1:00 to 7:00, and the pull rule asked
(a fresh rule each frame: would it call a pull here?) with the dev manifests' options and with pullfix's.

    python -m eval.pull_frames                       # the scan: per game, the seconds each calls a pull
    python -m eval.pull_frames --fixture             # also writes tests/fixtures/pull_frames.json (the frames chosen)

The fixture keeps, per distinct game, its first frame of each kind (calm: 1:30, no pull either way; cap: pullfix pulls
and the dev rule doesn't, the early cap's fix alone pulling; natural: the same, the natural's fix needed; both: the
dev rule pulls), the units within 40 tiles of Gary's main or its natural (Gary's owner 0, the enemy's 1, neutral
11), the natural's center and the game time: tests/test_pullfix.py runs the rule on them.
"""
from __future__ import annotations

import argparse
import ast
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace as NS

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

FIXTURE = REPO / "tests" / "fixtures" / "pull_frames.json"
DEV = {"per_enemy": 3, "ground_only": True, "max_enemy": 8}         # gt1dev's and gp1dev's pull options
FIX = {**DEV, "max_enemy_after_s": 360, "natural": True}            # with pullfix
CAP_ONLY = {**DEV, "max_enemy_after_s": 360}                        # its first fix alone
KEEP_PX = 40 * 32


def stand_in(slot: int, race: str, natural, frame: int):
    """A stand-in Gary for the pull rule: what PullRule.step reads, and the pulls it starts."""
    from gary.race import Race
    r = Race.of(race)
    started = []
    g = NS(slot=slot, hi=NS(frame=frame), race=r, army_types=set(r.army) | set(r.in_mode), calm_since=0, pulled=set(),
           motor=NS(start=started.append), say=lambda s: None, natural=None if natural is None else NS(center=tuple(natural)))
    return g, started


def pulls(units: list, slot: int, race: str, natural, frame: int, options: dict):
    """The pull a fresh rule calls on this view (its intent's details), or None."""
    from gary.agent.fight import PullRule
    g, started = stand_in(slot, race, natural, frame)
    rule = PullRule(g, **options)
    rule.step({"frame": frame, "units": units}, [u for u in units if u["owner"] == slot])
    return started[0].params if started else None


def _games():
    rows = json.loads((REPO / "runs" / "t40a" / "gary.json").read_text(encoding="utf-8"))
    seen = set()
    for r in rows:
        if not r["early_loss"] or r["replay"] in seen or not r["source"].startswith(("T36", "SB39")):
            continue
        seen.add(r["replay"])
        rec = r["records"] if isinstance(r["records"], dict) else ast.literal_eval(r["records"] or "{}")
        yield r, rec


def scan(fixture: bool) -> None:
    from gary.env import Game
    from gary.mapinfo import MapInfo
    from ingest.rush_dataset import HALLS, view
    from tests.test_rush_parity import _interface_view
    chosen, games = [], set()
    for r, rec in _games():
        g = Game.scenario(r["replay"])
        try:
            mapinfo = MapInfo.from_game(g)
            units = g.observe()["units"]
            race = r["race"]
            slot = next(u["owner"] for u in units if u["type"] in HALLS and u["owner"] != 11
                        and {"T": 106, "P": 154, "Z": 131}[race] == u["type"])
            hall = next(u for u in units if u["owner"] == slot and u["type"] in HALLS)
            main = mapinfo.base_near((hall["x"], hall["y"]))
            natural = mapinfo.natural_of(main).center
            calls = []
            key = (r["map"], round(rec.get("door_s") or 0))      # (a league game played twice under two names: once)
            kinds = {} if key in games else {"calm": None, "cap": None, "natural": None, "both": None}
            games.add(key)
            for s in range(60, int(min(r["end_s"], 420))):
                f = s * 24
                if f > g.frame:
                    g.step(f - g.frame)
                v = _interface_view(view(g.observe()["units"], slot), slot)
                a, b = pulls(v, slot, race, natural, f, DEV), pulls(v, slot, race, natural, f, FIX)
                calls.append((s, a is not None, b is not None))
                if not fixture or not kinds:
                    continue
                cap = pulls(v, slot, race, natural, f, CAP_ONLY) is not None
                kind = "calm" if s == 90 and a is None and b is None else "both" if a and b else                     "cap" if b and not a and cap else "natural" if b and not a else None
                if kind and kinds.get(kind, 0) is None:
                    kinds[kind] = s
                    chosen.append({"game": f"{r['race']}v{r['opp_race']} {r['class']} on {r['map']} ({r['source']})",
                                   "kind": kind, "t_s": s, "race": race, "natural": list(natural),
                                   "units": [_keep(u, slot) for u in v
                                             if min(math.dist((u["x"], u["y"]), main.center),
                                                    math.dist((u["x"], u["y"]), natural)) < KEEP_PX]})
            dev = [s for s, a, _ in calls if a]
            fix = [s for s, _, b in calls if b]
            print(f"{r['race']}v{r['opp_race']} {r['class']:8} {r['map'][:22]:22} {r['source']:6} door {rec.get('door_s') or 0:5.0f}"
                  f" s, pull at {rec.get('pull_first_s') or 0:5.0f} s; dev calls {len(dev):3} (first {dev[0] if dev else '-'}),"
                  f" pullfix {len(fix):3} (first {fix[0] if fix else '-'}, new {len(set(fix) - set(dev))})", flush=True)
        finally:
            g.close()
    if fixture:
        FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        FIXTURE.write_text(json.dumps(chosen, indent=0), encoding="utf-8")
        print(f"wrote {FIXTURE.relative_to(REPO)}")


def _keep(u: dict, slot: int) -> dict:
    owner = 0 if u["owner"] == slot else 11 if u["owner"] == 11 else 1
    return {"owner": owner, "type": u["type"], "x": u["x"], "y": u["y"], "tag": u["tag"],
            "completed": bool(u.get("completed", True))}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fixture", action="store_true")
    scan(ap.parse_args().fixture)
