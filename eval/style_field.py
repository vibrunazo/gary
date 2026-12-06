"""Own style (v2a) for one trunk table, against v1, held out and on Gary's own games, every race and matchup (0 games;
docs/ZVT_TRUNK.md §8: TvZ_Z's PREP_VS_MECH, as docs/PHASE3_AUDIT.md §5 checked TvZ_T's and docs/PVZ_TRUNK.md §8 a seen
field).

  held out  eval/ceiling_audit.py's moments and the belief's game-level folds: the branch's table built per fold (v1;
            v2a: own style first, then v1's levels, train/pro_branch.py backoff_with), read as the trunk reads it:
            log-loss, Brier, AUC; the take by 10:00 per enemy plan (the branch's own plans and the false starts), and
            the take in the branch's plans per own style
  Gary's    the tables on every modern game, read at Gary's games' samples: its belief computed offline (the pinned
            model on the replay's detected view and its sighting states, as play computes it), looked, the chains'
            position from the replay's items (units from the raw Train / Unit Morph commands), its style from the
            game's records; the take and its median time per plan, v2a with Gary's style and with each common style in
            its place; the belief's Brier and top-1 against the plan by the pros' rule at 4:00 / 6:00 / 8:00; the
            player's chain items had by 10:00 per plan, against the pros'

    python -m eval.style_field --matchup TvZ --race Z --branch PREP_VS_MECH \\
        --oof runs/plan_belief/TvZ_Z_V2detsight_20261205/oof.npz --rounds GT330b GT331a
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import pickle
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))
sys.path.insert(0, str(REPO / "taxonomy"))

from eval import ceiling_audit as CA  # noqa: E402
from eval import monitor, priority  # noqa: E402

TAKE_BY = 600
SETS = {"v1": (), "v2a": ("style",)}
STYLE_MIN = 25                       # games of the branch's plans for a style's own held-out take


def meta_for(extra: tuple) -> dict:
    from train import pro_branch as PB
    return {"backoff": PB.backoff_with(extra), "min_n": PB.MIN_N, "threshold": PB.THRESHOLD,
            "contrast": PB.CONTRAST, "contrast_level": PB.CONTRAST_LEVEL}


def first_takes(take: np.ndarray, g: np.ndarray, t: np.ndarray) -> dict:
    """{game: the first moment (s) taking by TAKE_BY, or None}."""
    first = {}
    for j in np.argsort(t, kind="stable"):
        first.setdefault(g[j], None)
        if take[j] and t[j] <= TAKE_BY and first[g[j]] is None:
            first[g[j]] = int(t[j])
    return first


def by_plan(first: dict, plans: dict) -> dict:
    out = {}
    for p in sorted(set(plans.values())):
        gs = [g for g, q in plans.items() if q == p and g in first]
        hit = [first[g] for g in gs if first[g] is not None]
        out[p] = {"games": len(gs), "taken": round(len(hit) / max(1, len(gs)), 3),
                  "first_median_s": float(np.median(hit)) if hit else None}
    return out


def fields_of(B: dict, D: dict) -> list[dict]:
    from train import pro_branch as PB
    return [{**f, "style": f["style"] if f.get("style", -1) >= 0 else PB.UNKNOWN} for f in B["fields"]]


def held_out(D: dict, branch: str, workers: int) -> dict:
    from gary.agent.selector import ProFrequencyScorer as S
    from train import pro_branch as PB
    spec = PB.branches(D["matchup"], D["race"])[branch]
    B = CA.branch_moments(D, branch, workers)
    i, y = B["idx"], B["y"]
    g, fo, t, tech = D["rel"][i], D["fold"][i], D["t"][i], D["tech"][i]
    fields, won = fields_of(B, D), D["won"][i]
    plans = dict(zip(g, tech))
    style_of = dict(zip(g, D["style"][i]))
    res, preds = {}, {}
    for name, extra in SETS.items():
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
                p[j], take[j], newf[j] = r[2]["p"], r[4], "style=" in r[0]
        preds[name] = p
        first = first_takes(take, g, t)
        mine = [gg for gg in first if PB.is_tech(plans[gg], spec["tech"])]
        per_style = {}
        for st in sorted({int(style_of[gg]) for gg in mine}):
            gs = [gg for gg in mine if int(style_of[gg]) == st]
            if len(gs) >= STYLE_MIN:
                per_style[st] = {"games": len(gs), "taken": round(sum(first[gg] is not None for gg in gs) / len(gs), 3)}
        res[name] = {**CA.summary(y, p), "read_with_style": round(float(newf.mean()), 3),
                     "by_plan": by_plan(first, plans), "branch_plans_by_style": per_style}
    la, ba = CA.losses(y, preds["v1"])
    lb, bb = CA.losses(y, preds["v2a"])
    res["v2a"]["vs_v1"] = {"logloss_gain": CA.boot_diff(g, la, lb), "brier_gain": CA.boot_diff(g, ba, bb)}
    print(f"\n{branch} held out ({len(y)} moments of {len(set(g))} games)")
    for name, r in res.items():
        print(f"  {name}: log-loss {r['logloss']} Brier {r['brier']} AUC {r['auc']}; style read {r['read_with_style']}")
        print("     " + "; ".join(f"{pl} {v['taken']:.3f} of {v['games']} @{v['first_median_s']}" for pl, v in r["by_plan"].items()))
        print("     the branch's plans by own style: " + "; ".join(f"{s} {v['taken']:.3f} of {v['games']}"
                                                              for s, v in r["branch_plans_by_style"].items()))
        if "vs_v1" in r:
            print(f"     vs v1: {r['vs_v1']}")
    return res


def full_tables(D: dict, branch: str, workers: int) -> dict:
    from train import pro_branch as PB
    B = CA.branch_moments(D, branch, workers)
    i, y = B["idx"], B["y"]
    fields = fields_of(B, D)
    return {name: (meta_for(extra), PB.build_cells([(f, v, r, w) for f, v, r, w in zip(fields, y, D["rel"][i], D["won"][i])],
                                                   meta_for(extra)["backoff"])) for name, extra in SETS.items()}


def _gary_game(job):
    """One of Gary's replays: its belief at the samples, looked, its style, the chains' items, the enemy's plan."""
    rep, race, matchup, model_path, specs = job
    from build_orders import extract_player
    from cmdcache import F, N, P, T, load_game
    from inventory import find_screp
    from ladder_maps import clean_name
    from gary.policy.plan_belief import is_looked
    from train.plan_belief import enemy_of, gary_game, sight_at, sight_job
    from train import pro_branch as PB
    enemy = enemy_of(matchup, race)
    try:
        s = pickle.load(open(model_path, "rb"))
        gg = gary_game((rep, race, enemy, Path(rep).parent.name, matchup, s.get("view", "sight")))
        if gg is None:
            return rep, "no game arrays or no plan"
        Xs, idx, _, _, plan, mapname, slot = gg
        if plan is None:
            return rep, "no plan"
        sg = sight_job((rep, rep, race, enemy, slot))
        mp = clean_name(mapname)
        m = s["maps"].index(mp) if mp in s["maps"] else 0
        names = {int(k): v for k, v in s["names"].items()}
        game = load_game(find_screp(None), Path(rep), hashlib.sha1(rep.encode()).hexdigest(),
                         Path(tempfile.gettempdir()) / "gary_answer_cmds")
        me = next(p for p in game["players"] if not p["observer"] and p["race"] == race)
        mine = [c for c in game["cmds"] if c[P] == me["id"]]
        items = extract_player(mine, race)[0]
        states = {}
        for b, spec in specs.items():
            st = PB.game_state({"items": items}, spec)
            for u in spec.get("raw", ()):
                f0 = min((c[F] for c in mine if c[T] in ("Train", "Unit Morph") and c[N] == u), default=None)
                if f0 is not None:
                    st["have"][u] = f0
            states[b] = st
        style = None
        for line in open(rep[:-4] + ".records.jsonl", encoding="utf-8"):
            if '"style"' in line:
                r = json.loads(line)
                if r.get("layer") == "style" and r.get("side") == race:
                    style = int(r["choice"])
                    break
        samples = []
        for k, t in enumerate(idx):
            sight = sight_at(sg, int(t))
            p = np.zeros(len(names))
            p[s["model"].classes_] = s["model"].predict_proba(np.concatenate([Xs[k], sight, [m]])[None])[0]
            samples.append({"t": int(t), "p": p.tolist(), "looked": int(is_looked(sight))})
        firsts = {}                                  # the player's first of each named item (build items or commands)
        for it in items:
            firsts.setdefault(it["name"], it["frame"])
        for c in mine:
            if c[T] in ("Train", "Unit Morph"):
                firsts.setdefault(c[N], c[F])
                firsts[c[N]] = min(firsts[c[N]], c[F])
        return rep, {"plan": plan, "style": style, "states": states, "samples": samples, "names": names,
                     "firsts": firsts}
    except Exception as e:  # noqa: BLE001
        return rep, f"{type(e).__name__}: {e}"


def gary(rounds, branch, tables, specs, race, matchup, model_path, workers, items) -> dict:
    from concurrent.futures import ProcessPoolExecutor
    from gary.agent.selector import ProFrequencyScorer as S
    from train import pro_branch as PB
    from train.plan_belief import parts
    spec = specs[branch]
    reps = [r for rnd in rounds for r in sorted(glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep")))]
    with ProcessPoolExecutor(workers) as pool:
        got = dict(monitor.track(pool.map(_gary_game, [(r, race, matchup, model_path, specs) for r in reps]),
                                 len(reps), "Gary's games"))
    games = {r: v for r, v in got.items() if isinstance(v, dict)}
    fails = Counter(v for v in got.values() if not isinstance(v, dict))
    plans = {r: v["plan"] for r, v in games.items()}
    out = {"games": len(games), "failed": dict(fails), "plans": dict(Counter(plans.values())),
           "styles": dict(Counter(str(v["style"]) for v in games.values()))}
    print(f"\nGary's games: {len(games)} read, failed {dict(fails)}; plans {out['plans']}; styles {out['styles']}")
    # the belief against the plan (the pros' rule)
    names = next(iter(games.values()))["names"] if games else {}
    ids = {v: k for k, v in names.items()}
    out["belief"] = {}
    for minute in (4, 6, 8):
        P_, Y = [], []
        for r, v in games.items():
            smp = next((x for x in v["samples"] if x["t"] == minute * 60), None)
            if smp is not None and v["plan"] in ids:
                P_.append(smp["p"]); Y.append(ids[v["plan"]])
        if not P_:
            continue
        P_, Y = np.array(P_), np.array(Y)
        brier = float(((P_ - np.eye(len(names))[Y]) ** 2).sum(1).mean())
        out["belief"][minute] = {"games": len(Y), "brier": round(brier, 3), "top1": round(float((P_.argmax(1) == Y).mean()), 3),
                                 "mean_p_vs_rate": {names[k]: [round(float(P_[:, k].mean()), 3), round(float((Y == k).mean()), 3)]
                                                    for k in range(len(names))}}
        print(f"  belief {minute}:00 ({len(Y)} games): Brier {brier:.3f}, top-1 {out['belief'][minute]['top1']:.2f}; "
              + ", ".join(f"{n} {a:.2f}/{b:.2f}" for n, (a, b) in out["belief"][minute]["mean_p_vs_rate"].items()))
    # the player's items by 10:00 per plan
    out["items_by_10"] = {}
    for p in sorted(set(plans.values())):
        rs = [r for r in games if plans[r] == p]
        out["items_by_10"][p] = {"games": len(rs), **{it: round(sum(games[r]["firsts"].get(it, 1e12) <= TAKE_BY * 24
                                                                    for r in rs) / len(rs), 3) for it in items}}
        print(f"  items by 10:00, {p} ({len(rs)}): " + ", ".join(f"{it} {out['items_by_10'][p][it]:.2f}" for it in items))
    # the takes
    cols_of = lambda nm: np.array([PB.is_tech(parts(nm[c])[2], spec["tech"]) for c in range(len(nm))], float)
    common = [int(s) for s, n in Counter(v["style"] for v in games.values() if v["style"] is not None).most_common()]
    runs = [(n, mc, None) for n, mc in tables.items()] + [(f"v2a, style {s}", tables["v2a"], s) for s in common]
    minutes = spec.get("minutes", PB.MINUTES)
    out["takes"] = {}
    for name, (meta, cells), force in runs:
        first = {}
        for r, v in games.items():
            first[r] = None
            cols = cols_of(v["names"])
            for smp in v["samples"]:
                if smp["t"] > TAKE_BY:
                    break
                mo = PB.moment(spec, v["states"][branch], 24 * smp["t"])
                if mo is None:
                    break
                st = force if force is not None else (v["style"] if v["style"] is not None else PB.UNKNOWN)
                f = {"belief": PB.bucket(float(np.dot(smp["p"], cols))), "looked": smp["looked"], "a": mo[0][0],
                     "b": mo[0][1], "minute": int(np.searchsorted(minutes, smp["t"], side="right")), "style": st}
                rd = S.read(meta, cells, f)
                if rd is not None and rd[4]:
                    first[r] = smp["t"]
                    break
        out["takes"][name] = by_plan(first, plans)
        print(f"  {branch} {name}: " + "; ".join(f"{pl} {v['taken']:.2f} of {v['games']} @{v['first_median_s']}"
                                                for pl, v in out["takes"][name].items()))
    return out


def pros_items(matchup: str, race: str, oof: str, items: list[str]) -> dict:
    """The pros' items by 10:00 per enemy plan (the build orders; units from them, kept to 8:00, or the oof's games)."""
    from inventory import data_root
    from train.plan_belief import parts
    d = np.load(oof, allow_pickle=True)
    names = [str(n) for n in d["names"]]
    plan_of = {str(r): parts(names[int(y)])[2] for r, y in zip(d["rel_path"], d["y"])}
    by = defaultdict(list)
    for line in open(data_root() / "interim" / "build_orders.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("matchup") != matchup or r.get("race") != race or r.get("source") != "cwal" or r["rel_path"] not in plan_of:
            continue
        have = {it["name"] for it in r["items"] if it["frame"] <= TAKE_BY * 24 and it.get("conf") in ("confirmed", "ordered")}
        by[plan_of[r["rel_path"]]].append([it in have for it in items])
    out = {p: {"games": len(v), **{it: round(float(np.mean([x[k] for x in v])), 3) for k, it in enumerate(items)}}
           for p, v in sorted(by.items())}
    for p, v in out.items():
        print(f"  the pros' items by 10:00, {p} ({v['games']}): " + ", ".join(f"{it} {v[it]:.2f}" for it in items))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matchup", default="TvZ")
    ap.add_argument("--race", default="Z")
    ap.add_argument("--branch", default="PREP_VS_MECH")
    ap.add_argument("--oof", required=True)
    ap.add_argument("--model", help="the pinned belief for Gary's games (default: the oof's folder's model.pkl)")
    ap.add_argument("--items", nargs="*", default=["Spire", "Scourge", "Hydralisk Den", "Lurker Aspect", "Evolution Chamber",
                                                    "Spore Colony"])
    ap.add_argument("--rounds", nargs="*", default=[])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    from train import pro_branch as PB
    D = CA.load(args.matchup, args.race, str(REPO / args.oof), args.workers)
    model = args.model or str(Path(REPO / args.oof).parent / "model.pkl")
    report = {"branch": args.branch, "held_out": held_out(D, args.branch, args.workers)}
    report["pros_items_by_10"] = pros_items(args.matchup, args.race, str(REPO / args.oof), args.items)
    if args.rounds:
        specs = PB.branches(args.matchup, args.race)
        report["gary"] = gary(args.rounds, args.branch, full_tables(D, args.branch, args.workers), specs, args.race,
                              args.matchup, model, args.workers, args.items)
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"style_field_{args.matchup}_{args.race}_{args.branch}.json"
    out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
