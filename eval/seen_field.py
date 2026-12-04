"""An "enemy units seen" field for a trunk table, checked as docs/PHASE3_AUDIT.md §5 checked own-state fields (0 games;
docs/PVZ_TRUNK.md §8): every race and matchup; PvZ_P's hydralisks for PREP_VS_DEN and PREP_VS_LURKER.

The field: the most of the named enemy types ever in sight at once by the sample (the detected view; in play the plan
belief's memory, gary/agent/trunk.py), in SEEN_BUCKETS (0, 1+). The table's backoff tries it first and ends on v1's
levels (train/pro_branch.py backoff_with).

  held out  eval/ceiling_audit.py's moments and the belief's game-level folds: each branch's table built per fold
            (v1, v1 + the field), read as the trunk reads it: log-loss, Brier, AUC, the share of moments read at a cell
            with the field; per game, the take by 10:00 in each enemy plan's games and the false starts in the others
  Gary's    the tables on every modern game, read at Gary's games' samples with their belief computed offline (the
            pinned model on the replay's detected view and its sighting states, as play computes it), the chain's
            position from the replay's items (Observers from the commands): the take and its time per plan; and once
            more with the field held at 0 (scouting that never sees one: does the field's 0 cell hold the branch back?)

    python -m eval.seen_field --matchup PvZ --race P --oof runs/plan_belief/PvZ_P_V2detsight_20261203/oof.npz \\
        --types 38 --rounds DP252a DP252b RB274a
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import pickle
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))
sys.path.insert(0, str(REPO / "taxonomy"))

from eval import ceiling_audit as CA  # noqa: E402
from eval import monitor, priority  # noqa: E402

SEEN_BUCKETS = [1]
TAKE_BY = 600
FIELD = "seen"


def meta_for(extra: tuple) -> dict:
    from train import pro_branch as PB
    return {"backoff": PB.backoff_with(extra), "min_n": PB.MIN_N, "threshold": PB.THRESHOLD,
            "contrast": PB.CONTRAST, "contrast_level": PB.CONTRAST_LEVEL}


def seen_bucket(n: float) -> int:
    return int(np.searchsorted(SEEN_BUCKETS, n, side="right"))


def by_game(take_t: dict, plans: dict, techs: list[str]) -> dict:
    """{plan: (games, taken share, median first take)} from {game: first take (s) or None}."""
    out = {}
    for p in techs:
        gs = [g for g, q in plans.items() if q == p and g in take_t]
        hit = [take_t[g] for g in gs if take_t[g] is not None]
        out[p] = {"games": len(gs), "taken": round(len(hit) / max(1, len(gs)), 3),
                  "first_median_s": float(np.median(hit)) if hit else None}
    return out


def held_out(D: dict, branch: str, types: list[int], workers: int) -> dict:
    from gary.agent.selector import ProFrequencyScorer as S
    from train import pro_branch as PB
    from gary.race import Race
    enemy_names = list(CA.ENEMY_NAMED[D["enemy"]].values())
    cols = [enemy_names.index(t) for t in types]
    B = CA.branch_moments(D, branch, workers)
    i, y = B["idx"], B["y"]
    g, fo, t, tech = D["rel"][i], D["fold"][i], D["t"][i], D["tech"][i]
    seen = D["enemy_named"][i][:, cols].max(1)
    fields = [{**f, FIELD: seen_bucket(s)} for f, s in zip(B["fields"], seen)]
    won = D["won"][i]
    plans = {gg: tt for gg, tt in zip(g, tech)}
    techs = sorted(set(tech.tolist()) - {"other"})
    res, preds = {}, {}
    for name, extra in (("v1", ()), (f"v1+{FIELD}", (FIELD,))):
        meta = meta_for(extra)
        p, take, newf = np.zeros(len(y)), np.zeros(len(y), bool), np.zeros(len(y), bool)
        for k in np.unique(fo):
            tr, te = np.where(fo != k)[0], np.where(fo == k)[0]
            assert not (set(g[tr]) & set(g[te]))
            cells = PB.build_cells([(fields[j], y[j], g[j], won[j]) for j in tr], meta["backoff"])
            prior = float(y[tr].mean())
            for j in te:
                r = S.read(meta, cells, fields[j])
                if r is None:
                    p[j] = prior
                    continue
                p[j], take[j], newf[j] = r[2]["p"], r[4], f"{FIELD}=" in r[0]
        preds[name] = p
        first = {}
        for j in np.argsort(t, kind="stable"):
            if g[j] not in first:
                first[g[j]] = None
            if take[j] and t[j] <= TAKE_BY and first[g[j]] is None:
                first[g[j]] = int(t[j])
        res[name] = {**CA.summary(y, p), "read_with_field": round(float(newf.mean()), 3),
                     "by_plan": by_game(first, plans, techs)}
    la, ba = CA.losses(y, preds["v1"])
    lb, bb = CA.losses(y, preds[f"v1+{FIELD}"])
    res[f"v1+{FIELD}"]["vs_v1"] = {"logloss_gain": CA.boot_diff(g, la, lb), "brier_gain": CA.boot_diff(g, ba, bb)}
    names = Race.of(D["enemy"]).names
    print(f"\n{branch} (held out; field: {', '.join(names.get(t, str(t)) for t in types)} seen, {len(y)} moments)")
    for name, r in res.items():
        print(f"  {name}: log-loss {r['logloss']} Brier {r['brier']} AUC {r['auc']}; field read {r['read_with_field']}; "
              + "; ".join(f"{pl} {v['taken']:.3f} of {v['games']} @{v['first_median_s']}" for pl, v in r["by_plan"].items())
              + (f"; vs v1 {r['vs_v1']}" if "vs_v1" in r else ""))
    return res


def full_tables(D: dict, branch: str, types: list[int], workers: int) -> dict:
    from train import pro_branch as PB
    enemy_names = list(CA.ENEMY_NAMED[D["enemy"]].values())
    cols = [enemy_names.index(t) for t in types]
    B = CA.branch_moments(D, branch, workers)
    i, y = B["idx"], B["y"]
    seen = D["enemy_named"][i][:, cols].max(1)
    fields = [{**f, FIELD: seen_bucket(s)} for f, s in zip(B["fields"], seen)]
    out = {}
    for name, extra in (("v1", ()), (f"v1+{FIELD}", (FIELD,))):
        meta = meta_for(extra)
        out[name] = (meta, PB.build_cells([(f, v, r, w) for f, v, r, w in zip(fields, y, D["rel"][i], D["won"][i])],
                                          meta["backoff"]))
    return out


def _gary_game(job):
    """One of Gary's replays: its belief at the samples (the pinned model on the detected view and the sighting states),
    looked, the seen counts, the chain's items, the enemy's plan."""
    rep, race, matchup, model_path, types, spec = job
    from build_orders import extract_player
    from cmdcache import F, N, P, T, load_game
    from inventory import find_screp
    from label_all import zerg_plan
    from ladder_maps import clean_name
    from macro_dataset import RACES, game_arrays, run_resim
    from gary.policy.plan_belief import is_looked, plan_features
    from train.plan_belief import enemy_of, sight_at, sight_job, parts
    from train import pro_branch as PB
    enemy = enemy_of(matchup, race)
    try:
        s = pickle.load(open(model_path, "rb"))
        lines = run_resim(str(Path(rep).resolve()))
        header = next(r for r in lines if r["type"] == "header")
        d = game_arrays(lines)
        races = {p["slot"]: RACES.get(p["race"]) for p in header["players"]}
        i = next(k for k, sl in enumerate(d["slots"]) if races.get(sl) == race)
        seen = d["seen_detected"][:, i]
        X = plan_features(seen, d["frames"], enemy)
        sg = sight_job((rep, rep, race, enemy, d["slots"][i]))
        mp = clean_name(Path(rep).parent.name)
        m = s["maps"].index(mp) if mp in s["maps"] else 0
        g = load_game(find_screp(None), Path(rep), hashlib.sha1(rep.encode()).hexdigest(), Path(tempfile.gettempdir()) / "gary_answer_cmds")
        ps = {p["race"]: p for p in g["players"] if not p["observer"]}
        items = {r: extract_player([c for c in g["cmds"] if c[P] == ps[r]["id"]], r)[0] for r in (race, enemy)}
        dur = max((x["t"] for r in items for x in items[r]), default=0)
        plan = (zerg_plan({"items": items[enemy], "duration_s": dur}, matchup) or "other").split(",")[-1].strip()
        st = PB.game_state({"items": items[race]}, spec)
        for u in spec.get("raw", ()):
            f0 = min((c[F] for c in g["cmds"] if c[P] == ps[race]["id"] and c[T] == "Train" and c[N] == u), default=None)
            if f0 is not None:
                st["have"][u] = f0
        ever = np.maximum.accumulate(seen[:, types].max(1))
        names = {int(k): v for k, v in s["names"].items()}
        cols = np.array([PB.is_tech(parts(names[c])[2], spec["tech"]) for c in range(len(names))], float)
        samples = []
        for t in range(150, min(601, len(X)), 30):
            sight = sight_at(sg, t)
            p = np.zeros(len(names))
            p[s["model"].classes_] = s["model"].predict_proba(np.concatenate([X[t], sight, [m]])[None])[0]
            samples.append({"t": t, "p": float(p @ cols), "looked": int(is_looked(sight)), "seen": float(ever[t])})
        return rep, {"plan": plan, "state": st, "samples": samples}
    except Exception as e:  # noqa: BLE001
        return rep, f"{type(e).__name__}: {e}"


def gary(rounds, branch, tables, spec, race, matchup, model_path, types, workers) -> dict:
    from concurrent.futures import ProcessPoolExecutor
    from gary.agent.selector import ProFrequencyScorer as S
    from train import pro_branch as PB
    reps = [r for rnd in rounds for r in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep"))]
    with ProcessPoolExecutor(workers) as pool:
        got = dict(monitor.track(pool.map(_gary_game, [(r, race, matchup, model_path, types, spec) for r in reps]),
                                 len(reps), "Gary's games"))
    games = {r: v for r, v in got.items() if isinstance(v, dict)}
    plans = {r: v["plan"] for r, v in games.items()}
    techs = sorted(set(plans.values()))
    minutes = spec.get("minutes", PB.MINUTES)
    out = {"games": len(games), "failed": len(reps) - len(games)}
    for name, (meta, cells), force in [(n, mc, None) for n, mc in tables.items()] + [(f"v1+{FIELD}, the field held at 0", tables[f"v1+{FIELD}"], 0)]:
        first = {}
        for r, v in games.items():
            first[r] = None
            for smp in v["samples"]:
                mo = PB.moment(spec, v["state"], 24 * smp["t"])
                if mo is None:
                    break
                f = {"belief": PB.bucket(smp["p"]), "looked": smp["looked"], "a": mo[0][0], "b": mo[0][1],
                     "minute": int(np.searchsorted(minutes, smp["t"], side="right")),
                     FIELD: seen_bucket(smp["seen"]) if force is None else force}
                rd = S.read(meta, cells, f)
                if rd is not None and rd[4]:
                    first[r] = smp["t"]
                    break
        out[name] = by_game(first, plans, techs)
        out[name]["per_game_lurker_first"] = {Path(r).parent.name + "/" + Path(r).stem[-4:]: first[r] for r in games
                                              if plans[r] == "lurker first"}
        print(f"  Gary {name}: " + "; ".join(f"{pl} {v['taken']:.2f} of {v['games']} @{v['first_median_s']}"
                                             for pl, v in out[name].items() if isinstance(v, dict) and "games" in v))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matchup", default="PvZ")
    ap.add_argument("--race", default="P")
    ap.add_argument("--oof", required=True)
    ap.add_argument("--model", help="the pinned belief for Gary's games (default: the oof's folder's model.pkl)")
    ap.add_argument("--types", nargs="+", type=int, default=[38])
    ap.add_argument("--branches", nargs="*")
    ap.add_argument("--rounds", nargs="*", default=[])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    from train import pro_branch as PB
    D = CA.load(args.matchup, args.race, str(REPO / args.oof), args.workers)
    model = args.model or str(Path(REPO / args.oof).parent / "model.pkl")
    report = {}
    for branch in args.branches or list(PB.branches(args.matchup, args.race)):
        report[branch] = {"held_out": held_out(D, branch, args.types, args.workers)}
        if args.rounds:
            spec = PB.branches(args.matchup, args.race)[branch]
            report[branch]["gary"] = gary(args.rounds, branch, full_tables(D, branch, args.types, args.workers), spec,
                                          args.race, args.matchup, model, args.types, args.workers)
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"seen_field_{args.matchup}_{args.race}.json"
    out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
