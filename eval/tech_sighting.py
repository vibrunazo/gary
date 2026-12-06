"""When a player first sees the enemy's plan tech, and with what (0 games; docs/PVZ_TRUNK.md): every race and matchup.

  pros   the macro dataset's games of --matchup (modern), the player of --race: for each of the enemy race's tech TYPES,
         the share of games where it stood by each minute and the player had seen it (seen_detected: a cloaked or
         burrowed unit only once detected) by then; the median delay from its start to the first sight
  units  (--by-unit N) N of those games re-played (gary.env Game.scenario, the player's view every LOOK frames): at the
         first sight of each type, the player's own unit nearest it within its sight radius (gary/policy/sightings.py
         SIGHT), by type ("none in range": a sight the model can't place, e.g. a hallucination or the edge of a radius)
  gary   (--rounds) the same as pros on Gary's league replays (re-simulated: their detected view), the player of --race

    python -m eval.tech_sighting --matchup PvZ --race P --by-unit 300 --rounds DP252a DP252b RB274a
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import monitor, priority  # noqa: E402

# the plan tech of each race that a player looks for (taxonomy/label_all.py's plans), with the units that show it
TYPES = {"Z": {"Spire": 141, "Hydralisk Den": 135, "Lurker": 103, "Mutalisk": 43, "Lair": 132},
         # (a Terran's, 2026-12-05 docs/ZVT_TRUNK.md §3: its tech buildings, the second Command Center and the first
         # units of its plans; a (type, k) is the k-th of the type: stood once k stood, seen at the first sight of the
         # type since, an upper bound, the arrays keeping counts and no positions: that sight may be the first one's)
         "T": {"Factory": 113, "Starport": 114, "Armory": 123, "Academy": 112, "Engineering Bay": 122,
               "Command Center #2": (106, 2), "Vulture": 2, "Wraith": 58, "Siege Tank": 5, "Science Vessel": 9},
         "P": {"Robotics Facility": 155, "Stargate": 167, "Citadel of Adun": 163, "Templar Archives": 165}}
MINUTES = (5, 6, 7, 8, 10)
LOOK = 24


def _arrays(job):
    """(stood, seen) first frames per type for one game's player, from its arrays; None if no detected view."""
    path, i, enemy = job
    try:
        d = np.load(path)
        if "seen_detected" not in d.files:
            return None
        return _firsts(d["frames"], d["units"][:, 1 - i, :, 0], d["seen_detected"][:, i], enemy)
    except Exception:  # noqa: BLE001 - counted
        return None


def _firsts(frames, true, seen, enemy):
    out = {}
    for name, t in TYPES[enemy].items():
        t, k = t if isinstance(t, tuple) else (t, 1)
        st = np.nonzero(true[:, t] >= k)[0]
        se = np.nonzero(seen[:, t] > 0)[0]
        if k > 1:                                   # (the k-th: a sight since it stood)
            se = se[se >= st[0]] if len(st) else se[:0]
        out[name] = (int(frames[st[0]]) if len(st) else None, int(frames[se[0]]) if len(se) else None)
    return out


def _gary(job):
    rep, race = job
    from macro_dataset import RACES, game_arrays, run_resim
    try:
        lines = run_resim(str(Path(rep).resolve()))
        header = next(r for r in lines if r["type"] == "header")
        d = game_arrays(lines)
        races = {p["slot"]: RACES.get(p["race"]) for p in header["players"]}
        i = next(k for k, sl in enumerate(d["slots"]) if races.get(sl) == race)
        enemy = races[d["slots"][1 - i]]
        if "seen_detected" not in d:
            return None
        return {**_firsts(d["frames"], d["units"][:, 1 - i, :, 0], d["seen_detected"][:, i], enemy),
                "_slot": int(d["slots"][i]), "_enemy": enemy}       # (for --by-unit on Gary's replays)
    except Exception:  # noqa: BLE001
        return None


def by_unit_table(bu: list[dict], enemy: str) -> dict:
    """Each type's first sight by the player's unit: the shares by unit name ("none in range": no own unit in reach)."""
    from gary.race import Race
    names_all = {k: v for r in "TZP" for k, v in Race.of(r).names.items()}
    by = defaultdict(Counter)
    for b in bu:
        for t, (f, u) in b.items():
            by[t][names_all.get(u, "none in range") if u is not None else "none in range"] += 1
    out = {}
    for name, t in TYPES[enemy].items():
        if isinstance(t, tuple):
            continue
        c = by.get(t, Counter())
        tot = sum(c.values())
        out[name] = {k: round(v / tot, 3) for k, v in c.most_common()} if tot else {}
        print(f"  {name:16s} n {tot:4d}: " + ", ".join(f"{k} {v / tot:.0%}" for k, v in c.most_common(5)))
    return out


def _by_unit(job):
    """The player's nearest own unit in sight range at each type's first sight (a re-played game)."""
    path, slot, enemy = job
    from gary.env import Game
    from gary.policy.sightings import sight_px
    try:
        g = Game.scenario(path)
    except Exception:  # noqa: BLE001
        return None
    out, want = {}, {t for t in TYPES[enemy].values() if not isinstance(t, tuple)}   # (a k-th: by the arrays only)
    try:
        while g.frame < 12 * 1440 and want:
            g.step(LOOK)
            o = g.observe()
            units = o["units"]
            mine = [u for u in units if u["owner"] == slot]
            if not mine:
                break
            for u in units:
                if u["owner"] in (slot, 11) or u["type"] not in want or not (u.get("visible_to", 0) >> slot) & 1:
                    continue
                # (visible_to: a cloaked or burrowed unit only once detected, as play sees it; docs/DIRECTIVES.md §13)
                near = [(math.dist((m["x"], m["y"]), (u["x"], u["y"])), m["type"]) for m in mine
                        if math.dist((m["x"], m["y"]), (u["x"], u["y"])) <= sight_px(m["type"]) + 64]
                out[u["type"]] = (g.frame, min(near)[1] if near else None)
                want.discard(u["type"])
        return out
    except Exception:  # noqa: BLE001
        return None
    finally:
        g.close()


def summary(name: str, games: list[dict], enemy: str) -> dict:
    res = {}
    print(f"\n{name}: {len(games)} games")
    for t in TYPES[enemy]:
        row = {}
        for m in MINUTES:
            f = m * 1440
            stood = [g[t] for g in games if g[t][0] is not None and g[t][0] <= f]
            seen = [1 for s, v in stood if v is not None and v <= f]
            row[f"{m}:00"] = {"stood": round(len(stood) / max(1, len(games)), 3),
                              "seen_given_stood": round(len(seen) / len(stood), 3) if stood else None}
        delays = [(v - s) / 24 for g in games for s, v in [g[t]] if s is not None and v is not None and v >= s]
        res[t] = {"by_minute": row, "delay_median_s": float(np.median(delays)) if delays else None,
                  "ever_seen_given_stood": round(sum(1 for g in games if g[t][0] is not None and g[t][1] is not None)
                                                 / max(1, sum(1 for g in games if g[t][0] is not None)), 3)}
        print(f"  {t:16s} " + "  ".join(f"{m}: stood {v['stood']:.2f} seen|stood {v['seen_given_stood'] if v['seen_given_stood'] is not None else '-'}"
                                        for m, v in row.items())
              + f"  delay median {res[t]['delay_median_s']} s")
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matchup", default="PvZ")
    ap.add_argument("--race", default="P")
    ap.add_argument("--by-unit", type=int, default=0)
    ap.add_argument("--rounds", nargs="*", default=[])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    from train.plan_belief import enemy_of, jobs_for
    enemy = enemy_of(args.matchup, args.race)
    jobs, _ = jobs_for(args.race, args.matchup)
    jobs = [j for j in jobs if j[2].startswith("cwal/")]
    report = {}
    with ProcessPoolExecutor(args.workers) as pool:
        got = list(monitor.track(pool.map(_arrays, [(j[0][0], j[0][1], enemy) for j in jobs], chunksize=8), len(jobs), "games"))
        pros = [g for g in got if g is not None]
        report["pros"] = {"games": len(pros), "skipped": len(got) - len(pros), **summary(f"modern pros, {args.matchup} {args.race}", pros, enemy)}
        if args.by_unit:
            from inventory import data_root
            raw = data_root() / "raw"
            sel = jobs[:: max(1, len(jobs) // args.by_unit)][:args.by_unit]
            bu = [b for b in monitor.track(pool.map(_by_unit, [(str(raw / j[2]), j[5], enemy) for j in sel]), len(sel), "re-played")
                  if b is not None]
            print(f"\nfirst sight by the player's unit ({len(bu)} re-played games)")
            report["by_unit"] = {"games": len(bu), "first_sight_by": by_unit_table(bu, enemy)}
        if args.rounds:
            reps = [r for rnd in args.rounds for r in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep"))]
            got_g = list(monitor.track(pool.map(_gary, [(r, args.race) for r in reps]), len(reps), "Gary's games"))
            gg = [g for g in got_g if g is not None]
            report["gary"] = {"rounds": args.rounds, "games": len(gg), "skipped": len(reps) - len(gg),
                              **summary(f"Gary ({', '.join(args.rounds)})", gg, enemy)}
            if args.by_unit:                     # (Gary's replays re-played as the pros' are, from its own slot)
                jobs_g = [(r, g["_slot"], enemy) for r, g in zip(reps, got_g) if g is not None and g["_enemy"] == enemy]
                bg = [b for b in monitor.track(pool.map(_by_unit, jobs_g), len(jobs_g), "Gary re-played") if b is not None]
                print(f"\nGary's first sight by its unit ({len(bg)} re-played games)")
                report["gary"]["by_unit"] = {"games": len(bg), "first_sight_by": by_unit_table(bg, enemy)}
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"tech_sighting_{args.matchup}_{args.race}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
