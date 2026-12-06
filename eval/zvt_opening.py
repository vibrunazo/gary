"""The Zerg's opening against the Terran, next to the pros' by build style (docs/ZVT_TRUNK.md §9; 0 games): each
game's replay re-simulated to 5:00 in OpenBW and sampled every second, the same way for Gary's games and the pros'.

Per game, the Zerg's:
  drones        at 1:00, 1:30, 2:00, 2:30, 3:00, 4:00 and 5:00
  firsts        the second Overlord done (the supply cap over 9), the second Hatchery, the Spawning Pool and the first
                Extractor started (the unit's first appearance), and the drones it had then
  blocked       seconds to 3:00 at the supply cap with a larva free (a Drone waiting for an Overlord)
  idle          seconds to 3:00 with a larva free, 50 minerals and supply free, and no egg started in that second: a
                Drone that could have been made and wasn't (the decision's or the hands' wait, whatever its reason)
  capped        the share of hatchery-seconds at 3 larvae to 3:00
  bank          the mean minerals at 1:00-3:00
  lost          drones killed by 3:00 and by 5:00: a drone's id never seen again (into a building it keeps its id;
                one inside an Extractor comes back), less the Extractors started (a drone into one leaves no id)
Gary's games add, from their records: the style rolled, the macro's waits to 3:00 by reason (seconds, each wait held
until the next macro decision, at most 10 s), the result, and the first enemy fighters seen at a base of its own.

    python -m eval.zvt_opening --gary "runs/t35/B002_zvt/*_?.rep" "runs/league/GT330b/*/*.rep" \\
        "runs/league/GT331a/*/*.rep" --pros 25 --out runs/ceiling/zvt_opening.json
"""
from __future__ import annotations

import argparse
import glob
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import monitor, priority  # noqa: E402

AT = (60, 90, 120, 150, 180, 240, 300)
END = 300
STEP = 24                          # frames a sample (1 s)
NEAR = 6 * 32                      # a larva this near a hatchery is that hatchery's
ZERG = 0                           # a player's race in the observation


def opening(rep: str) -> dict | None:
    from gary import zerg as Z
    from gary.env import Game
    g = Game.scenario(rep)
    try:
        o = g.observe()
        slot = next((p["slot"] for p in o["players"] if p["race"] == ZERG), None)
        if slot is None:
            return None
        out = {"drones": {}, "first": {}, "blocked": 0, "idle": 0, "capped": 0.0, "bank": 0.0}
        halls_n = capped = bank_n = 0
        bank = 0.0
        eggs_before = 0
        last: dict[int, float] = {}                  # (each id of its units: when last seen)
        was_drone: set[int] = set()
        ext_at: list[float] = []
        while g.frame + STEP <= (END + 15) * 24:
            g.step(STEP)
            o = g.observe()
            t = g.frame / 24
            me = next(p for p in o["players"] if p["slot"] == slot)
            mine = [u for u in o["units"] if u["owner"] == slot]
            drones = [u for u in mine if u["type"] == Z.DRONE]   # (one inside an Extractor isn't seen: the replays'
            n_ext = sum(1 for u in mine if u["type"] == Z.EXTRACTOR)   # datasets count it, as the pros' rows here don't)
            for u in mine:
                last[u["tag"]] = t
            was_drone |= {u["tag"] for u in drones}
            ext_at += [t] * (n_ext - len(ext_at))
            if t > END:
                continue
            for a in AT:
                if a not in out["drones"] and t >= a:
                    out["drones"][a] = len(drones)
            halls = [u for u in mine if u["type"] in Z.TOWN_HALLS]
            for key, ok in (("overlord2", me["supply_max"] > 9), ("hatch2", len(halls) >= 2),
                            ("pool", any(u["type"] == Z.POOL for u in mine)), ("extractor", n_ext >= 1)):
                if key not in out["first"] and ok:
                    out["first"][key] = [round(t), len(drones)]
            if t <= 180:
                larvae = [u for u in mine if u["type"] == Z.LARVA]
                eggs = sum(1 for u in mine if u["type"] == Z.EGG)
                if larvae and me["supply_used"] >= me["supply_max"]:
                    out["blocked"] += 1
                elif larvae and me["minerals"] >= 50 and eggs <= eggs_before:
                    out["idle"] += 1
                eggs_before = eggs
                if t >= 60:
                    bank += me["minerals"]
                    bank_n += 1
                done = [h for h in halls if h["completed"]]
                per = [0] * len(done)
                for u in larvae:
                    if done:
                        k, d = min(((k, (h["x"] - u["x"]) ** 2 + (h["y"] - u["y"]) ** 2) for k, h in enumerate(done)),
                                   key=lambda kd: kd[1])
                        if d <= NEAR ** 2:
                            per[k] += 1
                halls_n += len(done)
                capped += sum(1 for n in per if n >= 3)
        gone = [last[k] for k in was_drone if last[k] < g.frame / 24 - 2]
        for key, by in (("lost3", 180), ("lost5", END)):
            out[key] = max(0, sum(x <= by for x in gone) - sum(x <= by for x in ext_at))
        out["capped"] = capped / halls_n if halls_n else 0.0
        out["bank"] = bank / bank_n if bank_n else 0.0
        return out if len(out["drones"]) == len(AT) else None
    except Exception:
        return None
    finally:
        g.close()


def _waits(rows: list[dict], side: str, until: float = 180) -> dict[str, float]:
    """The macro's waits to `until` by reason, in seconds (each held until the next macro decision, at most 10 s)."""
    ds = [r for r in rows if r.get("side") == side and r.get("kind") == "decision" and r.get("layer") == "macro"
          and r["f"] <= until * 24]
    out: Counter = Counter()
    for a, b in zip(ds, ds[1:] + [{"f": until * 24}]):
        if a.get("choice") is not None:
            continue
        then = a.get("then") or ""
        why = ("supply" if "supply" in then else "no larva" if "no larva" in then
               else "money (a parked build's)" if "needs money" in then and a.get("in", {}).get("parked")
               else "money" if "needs money" in then else "other")
        out[why] += min(10.0, (b["f"] - a["f"]) / 24)
    return dict(out)


def gary_game(rep: str) -> dict | None:
    o = opening(rep)
    if o is None:
        return None
    rec = Path(rep[:-4] + ".records.jsonl")
    rows = [json.loads(line) for line in open(rec, encoding="utf-8")] if rec.exists() else []
    side = "Z"
    style = next((r.get("choice") for r in rows if r.get("side") == side and r.get("layer") == "style"), None)
    seen = next((r["f"] / 24 for r in rows if r.get("side") == side and r.get("kind") == "seen"
                 and r.get("what") in ("contact", "fighters") and str(r.get("near", "")).startswith(("main", "natural", "base"))
                 and (r.get("dist") or 99) <= 12), None)
    return {**o, "rep": rep, "style": style, "waits": _waits(rows, side), "enemy_home": seen}


def pro_game(job: tuple) -> dict | None:
    path, style = job
    o = opening(path)
    return None if o is None else {**o, "rep": path, "style": style}


def _pro_jobs(per_style: int) -> list[tuple]:
    from inventory import data_root
    from eval.humanlike import clean_replays
    clean = clean_replays()
    d = json.loads((data_root() / "interim" / "taxonomy" / "TvZ_Z_plan.json").read_text(encoding="utf-8"))
    by: dict[int, list[str]] = defaultdict(list)
    for key, s in d["assignments"].items():
        rel = key.split("|")[0]
        if rel in clean and clean[rel] >= END * 24:
            by[s].append(rel)
    jobs = []
    for s, rels in sorted(by.items()):
        rels = sorted(set(rels))
        random.Random(s).shuffle(rels)
        jobs += [(str(data_root() / "raw" / r), s) for r in rels[:per_style]]
    return jobs


def _med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 1) if xs else None


def summary(games: list[dict]) -> dict:
    return {"n": len(games), "drones": {a: _med([g["drones"][a] for g in games]) for a in AT},
            "first": {k: [_med([g["first"].get(k, [None])[0] for g in games]),
                          _med([g["first"].get(k, [None, None])[1] for g in games])]
                      for k in ("overlord2", "hatch2", "pool", "extractor")},
            **{k: _med([g.get(k) for g in games]) for k in ("blocked", "idle", "capped", "bank", "lost3", "lost5")}}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gary", nargs="+", default=[], help="globs of Gary-Z's replays")
    ap.add_argument("--pros", type=int, default=25, help="pro TvZ Zergs per build style")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", default="runs/ceiling/zvt_opening.json")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    reps = sorted({p for pat in args.gary for p in glob.glob(pat) if not p.endswith(".bot.rep")})
    with ProcessPoolExecutor(args.workers) as pool:
        gary = [x for x in monitor.track(pool.map(gary_game, reps), len(reps), "Gary-Z openings") if x]
        jobs = _pro_jobs(args.pros) if args.pros else []
        pros = [x for x in monitor.track(pool.map(pro_game, jobs), len(jobs), "pro Zerg openings") if x]
    by = defaultdict(list)
    for p in pros:
        by[p["style"]].append(p)
    out = {"gary": gary, "pros": pros, "pros_by_style": {s: summary(v) for s, v in sorted(by.items())},
           "pros_all": summary(pros)}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps({"pros_all": out["pros_all"], "gary_n": len(gary)}, default=str))


if __name__ == "__main__":
    main()
