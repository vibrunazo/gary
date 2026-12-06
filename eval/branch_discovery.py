"""Which of a race's candidate reactions are the pros' answers to the enemy's plan, and which are base rate (0 games;
docs/PVZ_TRUNK.md): every candidate chain or ring of CANDIDATES against every tech of the enemy's plans.

For each (candidate, tech): the table train/pro_branch.py would build (its fields: the belief's out-of-fold odds of
that tech in BUCKETS, looked, the candidate's own position, the minute; BACKOFF, MIN_N, the matched low-belief
contrast), read at every moment as the trunk reads it (gary/agent/selector.py ProFrequencyScorer.read); then per game:
  taken     the trunk takes the branch at some sample to 10:00 (in games of that tech: the answer; in the others: a false
            start), and the median first take
  base      the share of games with the candidate's items all had by 10:00, by the enemy's plan (a base-rate item is had
            whatever the plan)
  P_pro     the event's rate at moments with the tech's belief >= 0.8 against < 0.2 (rows pooled)
And, per enemy plan, each candidate's items started by +150 s and +300 s from the enemy's tech building's start (its
build order), with a Photon Cannon's share by a mineral line (--geo: within 10 tiles of a settled base's minerals).

In-sample (descriptive): the chosen branches are then cross-fitted by eval/ceiling_audit.py.

    python -m eval.branch_discovery --matchup PvZ --race P --oof runs/plan_belief/PvZ_P_V2detsight_<date>/oof.npz --geo
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import priority  # noqa: E402

TAKE_BY = 600                     # s: a take counted to 10:00
CANDIDATES = {
    ("PvZ", "P"): {
        "stargate, corsair": {"kind": "chains", "chains": (("Stargate", "Corsair"),), "raw": ("Corsair",)},
        "cannon ring": {"kind": "ring", "ring": {"first": "Forge", "unit": "Photon Cannon", "per": ["Nexus"]}},
        "robotics, observatory, observer": {"kind": "chains", "chains": (("Robotics Facility", "Observatory", "Observer"),),
                                            "raw": ("Observer",)},
        "citadel, archives, storm": {"kind": "chains", "chains": (("Citadel of Adun", "Templar Archives", "Psionic Storm"),)},
        "robotics, support bay, reaver": {"kind": "chains", "chains": (("Robotics Facility", "Robotics Support Bay", "Reaver"),),
                                          "raw": ("Reaver",)},
        "citadel, zealot speed": {"kind": "chains", "chains": (("Citadel of Adun", "Leg Enhancement (Zealot Speed)"),)},
        "stargate, air weapons": {"kind": "chains", "chains": (("Stargate", "Protoss Air Weapons"),)},
    },
    # (2026-12-05, docs/ZVT_TRUNK.md §4: the Zerg's reactions to the Terran's four plans; "Hatchery #2": the second
    # ordered, the third with the starting one)
    ("TvZ", "Z"): {
        "hydralisk den, hydralisk": {"kind": "chains", "chains": (("Hydralisk Den", "Hydralisk"),), "raw": ("Hydralisk",)},
        "hydralisk den, lurker aspect": {"kind": "chains", "chains": (("Hydralisk Den", "Lurker Aspect"),)},
        "spire, mutalisk": {"kind": "chains", "chains": (("Spire", "Mutalisk"),), "raw": ("Mutalisk",)},
        "spire, scourge": {"kind": "chains", "chains": (("Spire", "Scourge"),), "raw": ("Scourge",)},
        "evolution chamber, spore colony": {"kind": "chains", "chains": (("Evolution Chamber", "Spore Colony"),)},
        "creep colony, sunken colony": {"kind": "chains", "chains": (("Creep Colony", "Sunken Colony"),)},
        "third hatchery": {"kind": "chains", "chains": (("Hatchery #2",),)},
    },
    ("TvZ", "T"): {                    # (the first matchup's two, for a check against its pinned tables)
        "PREP_VS_LURKER": None, "PREP_VS_MUTA": None,
    },
}
TECH_BUILDING = {"spire first": "Spire", "hydralisks": "Hydralisk Den", "lurker first": "Hydralisk Den",
                 "zergling pressure": "Spawning Pool",
                 # (the Terran's plans, taxonomy v2 TvZ_T: the building each shows first)
                 "standard bio": "Academy", "Factory and vultures": "Factory", "Factory and Starport": "Starport",
                 "two-Barracks marines": "Barracks"}
NEAR_LINE = 10 * 32


def candidates(matchup: str, race: str) -> dict:
    from train import pro_branch as PB
    out = {}
    for name, spec in CANDIDATES.get((matchup, race), {}).items():
        out[name] = spec if spec is not None else PB.branches(matchup, race)[name]
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matchup", default="PvZ")
    ap.add_argument("--race", default="P")
    ap.add_argument("--oof", required=True)
    ap.add_argument("--geo", action="store_true", help="also cannons by a mineral line (the ladder maps' bases)")
    ap.add_argument("--merge", nargs="*", default=[], metavar="A+B",
                    help="techs read as one (their odds summed, their games one plan), e.g. 'lurker first+hydralisks'")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    from concurrent.futures import ProcessPoolExecutor
    from inventory import data_root
    from gary.agent.selector import ProFrequencyScorer as S
    from gary.policy.plan_belief import is_looked
    from train import pro_branch as PB
    from train.plan_belief import enemy_of, parts
    enemy = enemy_of(args.matchup, args.race)
    d = dict(np.load(args.oof, allow_pickle=True))
    names = [str(n) for n in d["names"]]
    merged = {t: m for m in args.merge for t in m.split("+")}
    tech_of = lambda n: merged.get(parts(n)[2], parts(n)[2])
    techs = sorted({tech_of(n) for n in names} - {"other"})
    odds = {t: d["odds"][:, np.array([tech_of(n) == t for n in names])].sum(1) for t in techs}
    mod = d["modern"]
    sd = dict(np.load(data_root() / "interim" / "sightings" / f"{args.matchup}_{args.race}.npz"))
    looked = {(str(r), int(s), int(t)): is_looked(f) for r, s, t, f in zip(sd["rel_path"], sd["slot"], sd["t"], sd["features"])}
    rows, opp = {}, {}
    for line in open(data_root() / "interim" / "build_orders.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("matchup") != args.matchup or r.get("source") != "cwal":
            continue
        if r.get("race") == args.race:
            rows[r["rel_path"]] = r
        elif r.get("race") == enemy:
            opp[r["rel_path"]] = r
    plan_of = {}
    for rel, s, y in zip(d["rel_path"], d["slot"], d["y"]):
        plan_of[str(rel)] = tech_of(names[int(y)])
    cands = candidates(args.matchup, args.race)
    raw = sorted({u for c in cands.values() for u in c.get("raw", ())})
    trained = {}
    if raw:
        jobs = [(rel, r["sha1"], r["player"], tuple(raw)) for rel, r in rows.items()]
        with ProcessPoolExecutor(args.workers) as pool:
            for (rel, *_), got in zip(jobs, pool.map(PB.first_trains, jobs, chunksize=16)):
                trained[rel] = got or {}
    report = {"matchup": args.matchup, "race": args.race, "oof": Path(args.oof).parent.name, "techs": techs,
              "plans": {t: sum(1 for p in plan_of.values() if p == t) for t in techs + ["other"]}, "candidates": {}}
    print(f"{len(rows)} {args.race} build orders; enemy plans (games with a belief): {report['plans']}")
    for cname, spec in cands.items():
        states = {}
        for rel, r in rows.items():
            st = PB.game_state(r, spec)
            if spec["kind"] == "chains":
                for u in spec.get("raw", ()):
                    if u in trained.get(rel, {}):
                        st["have"][u] = trained[rel][u]
            states[rel] = st
        report["candidates"][cname] = res = {}
        # base: the candidate's items all had by 10:00, by plan
        def had_all(st):
            if spec["kind"] == "ring":
                return PB.ring_position(st, TAKE_BY * 24) == len(PB.RING)
            return all(PB.position(ch, st["have"], TAKE_BY * 24) == len(ch) for ch in spec["chains"])
        base = {t: round(float(np.mean([had_all(states[rel]) for rel, p in plan_of.items() if p == t and rel in states] or [np.nan])), 3)
                for t in techs}
        res["had_all_by_10_by_plan"] = base
        for tech in techs:
            moments = []
            meta = {"backoff": [list(x) for x in PB.BACKOFF], "min_n": PB.MIN_N, "threshold": PB.THRESHOLD,
                    "contrast": PB.CONTRAST, "contrast_level": PB.CONTRAST_LEVEL}
            idx = []
            for k in np.where(mod)[0]:
                rel, slot, t = str(d["rel_path"][k]), int(d["slot"][k]), int(d["t"][k])
                if rel not in states or (rel, slot, t) not in looked:
                    continue
                m = PB.moment(spec, states[rel], 24 * t)
                if m is None:
                    continue
                pos, yes = m
                f = {"belief": PB.bucket(float(odds[tech][k])), "looked": int(looked[(rel, slot, t)]), "a": pos[0],
                     "b": pos[1], "minute": int(np.searchsorted(PB.MINUTES, t, side="right"))}
                moments.append((f, yes, rel, bool(rows[rel].get("won"))))
                idx.append((rel, t, float(odds[tech][k])))
            cells = PB.build_cells(moments, PB.backoff_with(()))
            first = {}
            for (f, yes, rel, _), (_, t, p) in zip(moments, idx):
                if t > TAKE_BY:
                    continue
                rd = S.read(meta, cells, f)
                if rd is not None and rd[4] and (rel not in first or t < first[rel]):
                    first[rel] = t
            ys = np.array([m[1] for m in moments], float)
            ps = np.array([i[2] for i in idx])
            in_t = [rel for rel, p in plan_of.items() if p == tech and rel in states]
            out_t = [rel for rel, p in plan_of.items() if p != tech and p != "other" and rel in states]
            taken_in = [first[r] for r in in_t if r in first]
            res[tech] = {"moments": len(moments), "event_rate": round(float(ys.mean()), 3) if len(ys) else None,
                         "p_event_belief_hi": round(float(ys[ps >= 0.8].mean()), 3) if (ps >= 0.8).sum() >= 50 else None,
                         "p_event_belief_lo": round(float(ys[ps < 0.2].mean()), 3) if (ps < 0.2).sum() >= 50 else None,
                         "n_hi": int((ps >= 0.8).sum()),
                         "taken_in_plan": round(len(taken_in) / max(1, len(in_t)), 3), "games_in_plan": len(in_t),
                         "false_starts": round(sum(1 for r in out_t if r in first) / max(1, len(out_t)), 3),
                         "first_take_median_s": float(np.median(taken_in)) if taken_in else None,
                         "false_starts_by_plan": {q: round(sum(1 for r in out_t if r in first and plan_of[r] == q)
                                                           / max(1, sum(1 for r in out_t if plan_of[r] == q)), 3)
                                                  for q in techs if q != tech}}
            r = res[tech]
            print(f"  {cname:34s} vs {tech:18s} moments {r['moments']:6d} event {r['event_rate']}  P(event) belief>=0.8 "
                  f"{r['p_event_belief_hi']} (n {r['n_hi']}) <0.2 {r['p_event_belief_lo']}  taken in plan {r['taken_in_plan']:.2f} "
                  f"of {r['games_in_plan']} (first {r['first_take_median_s']}), false starts {r['false_starts']:.3f} "
                  f"{r['false_starts_by_plan']}")
        print(f"  {cname:34s} had all by 10:00 by plan: {base}")
    # each candidate's items by +150 s / +300 s from the enemy's tech building's start, by plan
    timing = defaultdict(lambda: defaultdict(list))
    items = sorted({it for c in cands.values() if c.get("kind") == "chains" for ch in c["chains"] for it in ch}
                   | {c["ring"]["first"] for c in cands.values() if c.get("kind") == "ring"}
                   | ({"Photon Cannon"} if args.race == "P" else set()))
    geo = {}
    for rel, plan in plan_of.items():
        if rel not in rows or rel not in opp or plan == "other":
            continue
        tb = TECH_BUILDING.get(plan.split("+")[0])
        t0 = next((it["frame"] for it in opp[rel]["items"] if it["name"] == tb), None)
        if t0 is None:
            continue
        mine = [it for it in rows[rel]["items"] if it.get("conf") in ("confirmed", "ordered")]
        tr = trained.get(rel, {})
        for item in items:
            base, _, k = item.partition(" #")                     # ("<name> #k": the k-th of that name)
            fr = sorted([it["frame"] for it in mine if it["name"] == base] + ([tr[item]] if item in tr else []))
            fr = fr[int(k) - 1:int(k)] if k else fr
            for w in (150, 300):
                timing[plan][f"{item} by +{w}s"].append(sum(1 for x in fr if x <= t0 + 24 * w) if item == "Photon Cannon"
                                                       else float(any(x <= t0 + 24 * w for x in fr)))
        if args.geo:
            geo.setdefault(plan, []).append((rel, rows[rel], t0))
    report["after_tech"] = {p: {k: round(float(np.mean(v)), 3) for k, v in sorted(by.items())} for p, by in timing.items()}
    for p, by in report["after_tech"].items():
        print(f"\nafter the {TECH_BUILDING[p.split('+')[0]]} ({p}, {len(timing[p][next(iter(timing[p]))])} games): "
              + "; ".join(f"{k} {v}" for k, v in by.items() if "+150" in k or "Cannon" in k))
    if args.geo:
        report["cannons_by_line"] = cannon_lines(geo)
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / (f"discovery_{args.matchup}_{args.race}"
                                                                     + ("_merged" if args.merge else "") + ".json")
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"\n-> {out}")


def cannon_lines(geo: dict) -> dict:
    """Photon Cannons by +300 s from the enemy's tech building: their share within NEAR_LINE of a settled base's
    minerals (the ladder maps' bases; games on other maps left out)."""
    import re
    from eval.league import ladder_maps
    from gary.env import Game
    from gary.mapinfo import MapInfo
    norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())
    lad = {norm(k.split(" ")[0]): (k, p) for k, p in ladder_maps().items()}
    maps, out = {}, {}
    for plan, games in geo.items():
        near = tot = 0
        for rel, r, t0 in games:
            key = next((k for k in lad if k and k in norm(r.get("map", ""))), None)
            if key is None:
                continue
            name, path = lad[key]
            if name not in maps:
                g = Game.new(str(path), ["P", "Z"], seed=0)
                maps[name] = [(sum(x for x, _ in b.minerals) / len(b.minerals), sum(y for _, y in b.minerals) / len(b.minerals))
                              for b in MapInfo.from_game(g).bases if b.minerals]
                g.close()
            for it in r["items"]:
                if it["name"] == "Photon Cannon" and it.get("pos") and it["frame"] <= t0 + 24 * 300 \
                        and it.get("conf") in ("confirmed", "ordered"):
                    p = (it["pos"][0] * 32 + 32, it["pos"][1] * 32 + 32)
                    tot += 1
                    near += min(math.dist(p, m) for m in maps[name]) <= NEAR_LINE
        out[plan] = {"cannons": tot, "by_a_mineral_line": round(near / tot, 3) if tot else None}
        print(f"  cannons by +300 s, {plan}: {tot}, by a mineral line {out[plan]['by_a_mineral_line']}")
    return out


if __name__ == "__main__":
    main()
