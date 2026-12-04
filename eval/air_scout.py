"""Where a player's scouting flyers go, pros against Gary (0 games; docs/PVZ_TRUNK.md §8): every race's flyer by
--flyer (PvZ: the Corsair, 60).

Per game (the replay re-played, gary.env Game.scenario, a look every LOOK frames to END):
  timing    the first flyer's Train command and its first frame in the game (alive), the first Stargate's order
  reach     the first frame a flyer is within REGION of the enemy's main (the base nearest the enemy's first town hall)
            and of its natural; the share of flyer-seconds at 5:00-8:00 there, and within HOME of the player's own main
  the Spire first in sight (the detected view of the re-play)
Gary's records (--rounds): its air clusters' commit decisions at 5:00-8:00 (army.py: "air" in their inputs): keep /
engage / move, their odds, and the share of engage and move destinations within REGION of the enemy's main or natural.

    python -m eval.air_scout --matchup PvZ --race P --pros 300 --rounds DP252a DP252b RB274a
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import monitor, priority  # noqa: E402

LOOK = 24
END = 9 * 1440
REGION = 14 * 32              # px (gary/policy/sightings.py REGION)
HOME = 20 * 32
W0, W1 = 5 * 1440, 8 * 1440
FLYER = {"PvZ": 60}           # Corsair
HALLS = {"Z": (131, 132, 133), "T": (106,), "P": (154,)}
SPIRE = 141


def _game(job):
    path, slot, enemy, flyer, cmds = job
    from gary.env import Game
    from gary.mapinfo import MapInfo
    try:
        g = Game.scenario(path)
    except Exception as e:  # noqa: BLE001
        return f"scenario: {type(e).__name__}"
    try:
        mi = MapInfo.from_game(g)
        g.step(24)
        o = g.observe()
        eh = next((u for u in o["units"] if u["owner"] not in (slot, 11) and u["type"] in HALLS[enemy]), None)
        oh = next((u for u in o["units"] if u["owner"] == slot and any(u["type"] in h for h in HALLS.values())), None)
        if eh is None or oh is None:
            return "no town halls"
        main = mi.base_near((eh["x"], eh["y"]))
        nat = mi.natural_of(main)
        home = (oh["x"], oh["y"])
        out = {"first_alive": None, "to_main": None, "to_nat": None, "spire_seen": None, "spire_stood": None,
               "secs": Counter(), "main_tile": [main.center[0] // 32, main.center[1] // 32],
               "nat_tile": [nat.center[0] // 32, nat.center[1] // 32] if nat is not None else None, **cmds}
        while g.frame < END:
            g.step(LOOK)
            o = g.observe()
            f = g.frame
            fl = [u for u in o["units"] if u["owner"] == slot and u["type"] == flyer]
            if fl and out["first_alive"] is None:
                out["first_alive"] = f
            for u in fl:
                dm = math.dist((u["x"], u["y"]), main.center)
                dn = math.dist((u["x"], u["y"]), nat.center) if nat is not None else 1e9
                if dm <= REGION and out["to_main"] is None:
                    out["to_main"] = f
                if dn <= REGION and out["to_nat"] is None:
                    out["to_nat"] = f
                if W0 <= f < W1:
                    out["secs"]["all"] += 1
                    out["secs"]["enemy main"] += dm <= REGION
                    out["secs"]["enemy natural"] += dn <= REGION
                    out["secs"]["home"] += math.dist((u["x"], u["y"]), home) <= HOME
            sp = [u for u in o["units"] if u["owner"] not in (slot, 11) and u["type"] == SPIRE]
            if sp and out["spire_stood"] is None:
                out["spire_stood"] = f
            if out["spire_seen"] is None and any((u.get("visible_to", 0) >> slot) & 1 for u in sp):
                out["spire_seen"] = f
        out["secs"] = dict(out["secs"])
        return out
    except Exception as e:  # noqa: BLE001
        return f"{type(e).__name__}: {e}"
    finally:
        g.close()


def _cmds(path: str, player_name: str | None, race_name: str, flyer_name: str) -> dict:
    """The first flyer Train and the first Stargate (any producer of it) order of the player, from the commands."""
    import hashlib
    import tempfile
    from cmdcache import F, N, P, T, load_game
    from inventory import find_screp
    g = load_game(find_screp(None), Path(path), hashlib.sha1(path.encode()).hexdigest(), Path(tempfile.gettempdir()) / "gary_answer_cmds")
    pl = next((p for p in g["players"] if not p["observer"] and (p["name"] == player_name if player_name else p["race"] in (race_name, race_name[:1]))), None)
    if pl is None:
        return {}
    pid = pl["id"]
    tr = min((c[F] for c in g["cmds"] if c[P] == pid and c[T] == "Train" and c[N] == flyer_name), default=None)
    sg = min((c[F] for c in g["cmds"] if c[P] == pid and c[T] == "Build" and c[N] == "Stargate"), default=None)
    return {"flyer_train": tr, "stargate": sg}


def summary(name: str, games: list[dict]) -> dict:
    n = len(games)
    med = lambda xs: float(np.median(xs)) / 24 if xs else None
    by = lambda k, t: sum(1 for g in games if g[k] is not None and g[k] <= t) / max(1, n)
    res = {"games": n,
           "stargate_median_s": med([g["stargate"] for g in games if g.get("stargate") is not None]),
           "flyer_train_median_s": med([g["flyer_train"] for g in games if g.get("flyer_train") is not None]),
           "first_flyer_alive_median_s": med([g["first_alive"] for g in games if g["first_alive"] is not None]),
           "flyer_by": {f"{m}:00": round(by("first_alive", m * 1440), 3) for m in (5, 6, 7, 8)},
           "in_enemy_main_by": {f"{m}:00": round(by("to_main", m * 1440), 3) for m in (6, 7, 8, 9)},
           "in_enemy_natural_by": {f"{m}:00": round(by("to_nat", m * 1440), 3) for m in (6, 7, 8, 9)},
           "first_alive_to_main_median_s": med([g["to_main"] - g["first_alive"] for g in games
                                                if g["to_main"] is not None and g["first_alive"] is not None])}
    tot = Counter()
    for g in games:
        tot.update(g["secs"])
    a = max(1, tot["all"])
    res["flyer_time_5_8"] = {k: round(tot[k] / a, 3) for k in ("enemy main", "enemy natural", "home")}
    stood = [g for g in games if g["spire_stood"] is not None and g["spire_stood"] <= 7 * 1440]
    res["spire_seen_by_7_given_stood"] = round(sum(1 for g in stood if g["spire_seen"] is not None and g["spire_seen"] <= 7 * 1440)
                                               / max(1, len(stood)), 3)
    print(f"\n{name}: {n} games")
    for k, v in res.items():
        print(f"  {k}: {v}")
    return res


def records(rounds: list[str], race: str, games: dict) -> dict:
    """Gary's air clusters' commit decisions at 5:00-8:00."""
    kinds, odds, dest = Counter(), defaultdict(list), Counter()
    first_air = []
    for rnd in rounds:
        for rec in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.records.jsonl")):
            g = games.get(rec[:-len(".records.jsonl")] + ".rep")
            fa = None
            for line in open(rec, encoding="utf-8"):
                if '"air": true' not in line:
                    continue
                r = json.loads(line)
                if r.get("side") != race or r.get("layer") != "commit":
                    continue
                fa = r["f"] if fa is None else fa
                if not (W0 <= r["f"] < W1):
                    continue
                k = r["choice"].split(" ")[0]
                kinds[k] += 1
                for nm, p in r.get("top", []):
                    odds[nm].append(p)
                m = re.search(r"to \((\d+),(\d+)\)", r["choice"])
                if m and isinstance(g, dict):
                    t = (int(m.group(1)), int(m.group(2)))
                    near = lambda c: c is not None and math.dist(t, c) * 32 <= REGION
                    dest["enemy main" if near(g["main_tile"]) else "enemy natural" if near(g["nat_tile"]) else "elsewhere"] += 1
            if fa is not None:
                first_air.append(fa)
    tot = sum(kinds.values())
    out = {"decisions_5_8": tot, "share": {k: round(v / max(1, tot), 3) for k, v in kinds.items()},
           "mean_odds": {k: round(float(np.mean(v)), 3) for k, v in odds.items()},
           "destinations": dict(dest), "first_air_decision_median_s": float(np.median(first_air)) / 24 if first_air else None}
    print(f"\nGary's air clusters' commit decisions at 5:00-8:00: {out}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matchup", default="PvZ")
    ap.add_argument("--race", default="P")
    ap.add_argument("--pros", type=int, default=300)
    ap.add_argument("--rounds", nargs="*", default=[])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    from gary.race import Race
    from inventory import data_root
    from train.plan_belief import enemy_of, jobs_for
    enemy = enemy_of(args.matchup, args.race)
    flyer = FLYER[args.matchup]
    fname = Race.of(args.race).names[flyer]
    race_name = {"P": "Protoss", "T": "Terran", "Z": "Zerg"}[args.race]
    jobs, _ = jobs_for(args.race, args.matchup)
    jobs = [j for j in jobs if j[2].startswith("cwal/")]
    sel = jobs[:: max(1, len(jobs) // args.pros)][:args.pros]
    raw = data_root() / "raw"
    bo = {}
    for line in open(data_root() / "interim" / "build_orders.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("matchup") == args.matchup and r.get("race") == args.race and r.get("source") == "cwal":
            bo[r["rel_path"]] = r["player"]
    pjobs = [(str(raw / j[2]), j[5], enemy, flyer, _cmds(str(raw / j[2]), bo.get(j[2]), race_name, fname)) for j in sel]
    report = {}
    with ProcessPoolExecutor(args.workers) as pool:
        got = [x for x in monitor.track(pool.map(_game, pjobs), len(pjobs), "pros' games")]
        report["pros"] = summary(f"modern pros ({args.matchup} {args.race})", [x for x in got if isinstance(x, dict)])
        report["pros"]["failed"] = sum(1 for x in got if not isinstance(x, dict))
        if args.rounds:
            reps = [r for rnd in args.rounds for r in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep"))]
            # (Gary's slot: the player of the race, from the re-simulator's header)
            gjobs = [(rep, _slot_of(rep, args.race), enemy, flyer, _cmds(rep, None, race_name, fname)) for rep in reps]
            gg = list(monitor.track(pool.map(_game, gjobs), len(gjobs), "Gary's games"))
            games = {rep: x for (rep, *_), x in zip(gjobs, gg)}
            report["gary"] = summary(f"Gary ({', '.join(args.rounds)})", [x for x in gg if isinstance(x, dict)])
            report["gary"]["failed"] = sum(1 for x in gg if not isinstance(x, dict))
            report["gary_records"] = records(args.rounds, args.race, games)
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"air_scout_{args.matchup}_{args.race}.json"
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"\n-> {out}")


def _slot_of(rep: str, race: str) -> int | None:
    from macro_dataset import RACES, run_resim
    lines = run_resim(str(Path(rep).resolve()))
    header = next(r for r in lines if r["type"] == "header")
    return next((p["slot"] for p in header["players"] if RACES.get(p["race"]) == race), None)


if __name__ == "__main__":
    main()
