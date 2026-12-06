"""The contrast gate's candidates (docs/DIRECTIVES.md §16; 0 games): where the trunk's contrast holds a high belief
back, and what each candidate rule does there, held out and on Gary's own games, for any race and matchup.

  cells     every field combination of a pinned table read under each rule (gary/agent/selector.py
            ProFrequencyScorer.read, meta's contrast_level): the combinations with a belief bucket of 2 or more and
            P_pro at the threshold that the current rule ("finest") holds, and which rules take them
  held out  eval/ceiling_audit.py's moments and the belief's game-level folds: the branch's v1 table built on the other
            folds (train/pro_branch.py build_cells), each held-out moment read under each rule; per game, the first take
            by TAKE_BY (PREP_VS_MUTA: by 8:00), by the enemy's plan
  Gary's    the v1 table on every modern game, read at Gary's own belief samples (eval/style_field.py's offline belief,
            looked, and the chains from the replay) in the rounds given: the take by TAKE_BY per plan, per rule

    python -m eval.contrast_audit --matchup TvZ --race T --branches PREP_VS_LURKER PREP_VS_MUTA \\
        --oof runs/plan_belief/TvZ_T_V2detsight_20261128/oof.npz --rounds RA314a \\
        --pinned runs/selector/TvZ_T_PREP_VS_LURKER_pinned_20261128.json runs/selector/TvZ_T_PREP_VS_MUTA_pinned_20261128.json
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))
sys.path.insert(0, str(REPO / "taxonomy"))

from eval import ceiling_audit as CA  # noqa: E402
from eval import monitor, priority  # noqa: E402
from eval import style_field as SF  # noqa: E402

RULES = ("finest", "same", "standardized", "skiphigh", "root")
TAKE_BY = {"PREP_VS_MUTA": 480}          # s: an observe read counted "on" by then (eval/table_fields.py MUTA_BY)


def take_by(branch: str) -> int:
    return TAKE_BY.get(branch, SF.TAKE_BY)


def meta_v1(rule: str) -> dict:
    from train import pro_branch as PB
    return {"backoff": PB.backoff_with(()), "min_n": PB.MIN_N, "threshold": PB.THRESHOLD, "contrast": PB.CONTRAST,
            "contrast_level": rule}


def firsts(take, g, t, by):
    first = {}
    for j in np.argsort(t, kind="stable"):
        first.setdefault(g[j], None)
        if take[j] and t[j] <= by and first[g[j]] is None:
            first[g[j]] = int(t[j])
    return first


def cells_audit(path: str) -> dict:
    """Every field combination of a pinned table: the ones C0 holds at a high belief, and each rule's take there."""
    from gary.agent.selector import ProFrequencyScorer as S
    t = json.loads(Path(path).read_text(encoding="utf-8"))
    meta, cells = t["meta"], t["cells"]
    nb = len(meta["buckets"]) + 1
    nm = len(meta["minutes"]) + 1
    if meta.get("own_state", {}).get("kind") == "ring":
        chain = [(a, 0) for a in range(3)]
    else:
        lens = [len(c) for c in meta["chains"]] + [0]
        chain = [(a, b) for a in range(lens[0] + 1) for b in range(lens[1] + 1)]
    rows = []
    for belief, looked, (a, b), minute in itertools.product(range(2, nb), (0, 1), chain, range(nm)):
        f = {"belief": belief, "looked": looked, "a": a, "b": b, "minute": minute}
        if S.done(meta, f):
            continue
        r0 = S.read(meta, cells, f)
        if r0 is None or r0[2]["p"] < meta["threshold"] or r0[4]:
            continue
        row = {"fields": f, "cell": r0[0], "p": r0[2]["p"], "lo": r0[2]["lo"], "games": r0[2]["games"],
               "contrast": r0[3]["key"] if r0[3] else None, "contrast_hi": r0[3]["hi"] if r0[3] else None}
        for rule in RULES[1:]:
            r = S.read({**meta, "contrast_level": rule}, cells, f)
            row[rule] = bool(r and r[4])
        rows.append(row)
    print(f"\n{Path(path).name}: {len(rows)} high-belief field combinations held by the finest contrast")
    for r in rows:
        print(f"  {r['fields']} {r['cell']} p {r['p']} lo {r['lo']} n {r['games']} | {r['contrast']} hi {r['contrast_hi']}"
              f" | " + " ".join(f"{k}:{'T' if r[k] else '-'}" for k in RULES[1:]))
    return {"table": Path(path).name, "held": rows}


def held_out(D: dict, branch: str, workers: int) -> dict:
    from gary.agent.selector import ProFrequencyScorer as S
    from train import pro_branch as PB
    B = CA.branch_moments(D, branch, workers)
    i, y = B["idx"], B["y"]
    g, fo, t, tech = D["rel"][i], D["fold"][i], D["t"][i], D["tech"][i]
    fields, won = SF.fields_of(B, D), D["won"][i]
    plans = dict(zip(g, tech))
    takes = {rule: np.zeros(len(y), bool) for rule in RULES}
    for k in np.unique(fo):
        tr, te = np.where(fo != k)[0], np.where(fo == k)[0]
        cells = PB.build_cells([(fields[j], y[j], g[j], won[j]) for j in tr], meta_v1("finest")["backoff"])
        for rule in RULES:
            meta = meta_v1(rule)
            for j in te:
                r = S.read(meta, cells, fields[j])
                takes[rule][j] = bool(r and r[4])
    res = {rule: SF.by_plan(firsts(takes[rule], g, t, take_by(branch)), plans) for rule in RULES}
    print(f"\n{branch} held out ({len(y)} moments of {len(set(g))} games), taken by {take_by(branch)} s")
    for rule, r in res.items():
        print(f"  {rule:13s} " + "; ".join(f"{pl} {v['taken']:.3f} of {v['games']} @{v['first_median_s']}" for pl, v in r.items()))
    return res


def gary(rounds, branches, D, race, matchup, model_path, workers) -> dict:
    import glob
    from concurrent.futures import ProcessPoolExecutor
    from collections import Counter
    from gary.agent.selector import ProFrequencyScorer as S
    from train import pro_branch as PB
    from train.plan_belief import parts
    specs = PB.branches(matchup, race)
    reps = [r for rnd in rounds for r in sorted(glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep")))]
    with ProcessPoolExecutor(workers) as pool:
        got = dict(monitor.track(pool.map(SF._gary_game, [(r, race, matchup, model_path, specs) for r in reps]),
                                 len(reps), "Gary's games"))
    games = {r: v for r, v in got.items() if isinstance(v, dict)}
    plans = {r: v["plan"] for r, v in games.items()}
    out = {"games": len(games), "failed": dict(Counter(v for v in got.values() if not isinstance(v, dict))),
           "plans": dict(Counter(plans.values()))}
    print(f"\nGary's games ({' '.join(rounds)}): {len(games)} read, failed {out['failed']}; plans {out['plans']}")
    for branch in branches:
        spec = specs[branch]
        B = CA.branch_moments(D, branch, workers)
        fields = SF.fields_of(B, D)
        cells = PB.build_cells([(f, v, r, w) for f, v, r, w in zip(fields, B["y"], D["rel"][B["idx"]], D["won"][B["idx"]])],
                               meta_v1("finest")["backoff"])
        minutes = spec.get("minutes", PB.MINUTES)
        out[branch] = {}
        for rule in RULES:
            meta = meta_v1(rule)
            first = {}
            for r, v in games.items():
                first[r] = None
                cols = np.array([PB.is_tech(parts(v["names"][c])[2], spec["tech"]) for c in range(len(v["names"]))], float)
                for smp in v["samples"]:
                    if smp["t"] > take_by(branch):
                        break
                    mo = PB.moment(spec, v["states"][branch], 24 * smp["t"])
                    if mo is None:
                        break
                    f = {"belief": PB.bucket(float(np.dot(smp["p"], cols))), "looked": smp["looked"], "a": mo[0][0],
                         "b": mo[0][1], "minute": int(np.searchsorted(minutes, smp["t"], side="right"))}
                    rd = S.read(meta, cells, f)
                    if rd is not None and rd[4]:
                        first[r] = smp["t"]
                        break
            out[branch][rule] = SF.by_plan(first, plans)
            print(f"  {branch} {rule:13s} " + "; ".join(f"{pl} {v['taken']:.2f} of {v['games']} @{v['first_median_s']}"
                                                       for pl, v in out[branch][rule].items()))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matchup", default="TvZ")
    ap.add_argument("--race", default="T")
    ap.add_argument("--branches", nargs="+", default=["PREP_VS_LURKER"])
    ap.add_argument("--oof", required=True)
    ap.add_argument("--model", help="the pinned belief for Gary's games (default: the oof's folder's model.pkl)")
    ap.add_argument("--pinned", nargs="*", default=[])
    ap.add_argument("--rounds", nargs="*", default=[])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    report = {"cells": [cells_audit(str(REPO / p)) for p in args.pinned]}
    D = CA.load(args.matchup, args.race, str(REPO / args.oof), args.workers)
    report["held_out"] = {b: held_out(D, b, args.workers) for b in args.branches}
    if args.rounds:
        model = args.model or str(Path(REPO / args.oof).parent / "model.pkl")
        report["gary"] = gary(args.rounds, args.branches, D, args.race, args.matchup, model, args.workers)
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"contrast_audit_{args.matchup}_{args.race}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
