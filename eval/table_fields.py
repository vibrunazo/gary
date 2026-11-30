"""Phase 3 step 2 (docs/PHASE3_AUDIT.md §5; 0 games): do the own-state fields the ceiling audit found (own style; a
coarse own economy) earn their place in the trunk's tables, held out and on Gary's own games?

  held out  on eval/ceiling_audit.py's moments and folds (the V2 belief's game-level folds), each branch's table built
            on four folds as train/pro_branch.py builds it (build_cells) with the feature set's backoff (FIELD_SETS:
            v1; v2a + own style; v2b + own style and the branch's coarse economy, ECO), the held-out moments read as
            the trunk reads them (gary/agent/selector.py ProFrequencyScorer.read: the finest cell with MIN_N games, the
            take against the low-belief contrast): log-loss, Brier, AUC of P_pro; the share of moments read at a cell
            with the new field; per game, whether the trunk would take the branch (lurker-first and spire-first games)
            and when
  Gary's    the same tables fitted on every modern game, read at Gary's own belief samples in league rounds: the
            belief and looked from play's plan_belief records, own style from the game's first chat, the chains and
            the ring from the replay's build items (as the pros' are counted), own Command Centers and SCVs from the
            re-simulated replay; per round, the first take of each branch and the share of samples taking, by the
            enemy's plan (the pros' rule on the replay)

    python -m eval.table_fields --rounds RA314a LC311b HP315p HP315b HP315c
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import re
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))
sys.path.insert(0, str(REPO / "taxonomy"))

from eval import ceiling_audit as CA  # noqa: E402
from eval import monitor, priority  # noqa: E402

BRANCHES = ("PREP_VS_LURKER", "PREP_VS_MUTA")
MUTA_BY = 480                     # s: PREP_VS_MUTA "on" counted by 8:00 (its table's span)
HANDS_SCALE = (20.6 / 26.1, 17.6 / 26.1)   # G4's SCVs at 5-10 minutes, b_rank's and c_rank's against pro's


def meta_for(branch: str, fset: str) -> dict:
    from train import pro_branch as PB
    return {"backoff": PB.backoff_with(PB.FIELD_SETS[fset]), "min_n": PB.MIN_N, "threshold": PB.THRESHOLD,
            "contrast": PB.CONTRAST, "contrast_level": PB.CONTRAST_LEVEL, "feature_set": fset}


def type_ids(race: str, names: list[str]) -> list[int]:
    from gary.race import Race
    r = Race.of(race)
    return [k for k, v in r.names.items() if v in names]


def with_eco(fields: list[dict], branch: str, units: np.ndarray, race: str) -> list[dict]:
    """The fields with "eco": the branch's ECO count (own units by the race's names) in its buckets; style "?" if none."""
    from train import pro_branch as PB
    spec = PB.ECO[branch]
    ids = type_ids(race, spec["count"][race])
    out = []
    for f, u in zip(fields, units):
        g = {**f, "eco": PB.eco_bucket(spec, float(u[ids].sum()))}
        if g.get("style") in (None, -1):
            g["style"] = PB.UNKNOWN
        out.append(g)
    return out


def held_out(D: dict, workers: int) -> dict:
    from gary.agent.selector import ProFrequencyScorer as S
    from train import pro_branch as PB
    games, folds = D["rel"], D["fold"]
    res = {}
    for branch in BRANCHES:
        B = CA.branch_moments(D, branch, workers)
        i, y = B["idx"], B["y"]
        g, fo, tech, t = games[i], folds[i], D["tech"][i], D["t"][i]
        fields = with_eco(B["fields"], branch, D["units_all"][i], D["race"])
        won = D["won"][i]
        res[branch] = {}
        preds = {}
        for fset in PB.FIELD_SETS:
            meta = meta_for(branch, fset)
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
                    key, level, cell, base, tk = r
                    p[j], take[j] = cell["p"], tk
                    newf[j] = any(x in key for x in ("style=", "eco="))
            preds[fset] = p
            # per game: does the trunk take the branch, and when (the first moment that takes)
            first = {}
            for j in np.argsort(t, kind="stable"):
                if take[j] and g[j] not in first:
                    first[g[j]] = int(t[j])
            gt = {gg: tt for gg, tt in zip(g, tech)}
            rate = {}
            for plan in ("lurker first", "spire first"):
                gs = [gg for gg in set(g) if gt[gg] == plan]
                hit = [first[gg] for gg in gs if gg in first]
                rate[plan] = {"games": len(gs), "taken": round(len(hit) / max(1, len(gs)), 3),
                              "first_take_median_s": float(np.median(hit)) if hit else None}
            res[branch][fset] = {**CA.summary(y, p), "read_with_new_field": round(float(newf.mean()), 3),
                                 "take_share": round(float(take.mean()), 3), "by_plan": rate}
        for fset in ("v2a", "v2b"):
            la, ba = CA.losses(y, preds["v1"])
            lb, bb = CA.losses(y, preds[fset])
            res[branch][fset]["vs_v1"] = {"logloss_gain": CA.boot_diff(g, la, lb), "brier_gain": CA.boot_diff(g, ba, bb)}
        print(f"\n{branch} (held out, {len(y)} moments of {len(set(g))} games)")
        for fset, r in res[branch].items():
            vs = r.get("vs_v1", {})
            print(f"  {fset}: log-loss {r['logloss']} Brier {r['brier']} AUC {r['auc']}; new field read {r['read_with_new_field']}; "
                  f"takes {r['take_share']}; " + "; ".join(f"{pl} taken {v['taken']} of {v['games']} (first {v['first_take_median_s']})"
                                                          for pl, v in r["by_plan"].items())
                  + (f"; vs v1 log-loss gain {vs['logloss_gain']} Brier gain {vs['brier_gain']}" if vs else ""))
    return res


def full_tables(D: dict, workers: int) -> dict:
    """Each branch's table per feature set on every modern game (for Gary's games)."""
    from train import pro_branch as PB
    out = {}
    for branch in BRANCHES:
        B = CA.branch_moments(D, branch, workers)
        i, y = B["idx"], B["y"]
        fields = with_eco(B["fields"], branch, D["units_all"][i], D["race"])
        out[branch] = {}
        for fset in PB.FIELD_SETS:
            meta = meta_for(branch, fset)
            out[branch][fset] = (meta, PB.build_cells([(f, v, r, w) for f, v, r, w in
                                                       zip(fields, y, D["rel"][i], D["won"][i])], meta["backoff"]))
    return out


# --- Gary's games ----------------------------------------------------------------------------------------------------

def _gary_game(rep: str):
    """One of Gary's replays: its belief samples (play's records) with the fields' inputs, or None."""
    from build_orders import extract_player
    from cmdcache import P, load_game, F, N, T as TT
    from inventory import find_screp
    from label_all import zerg_plan
    from macro_dataset import RACES, game_arrays, run_resim
    from train import pro_branch as PB
    try:
        game = load_game(find_screp(None), Path(rep), hashlib.sha1(rep.encode()).hexdigest(),
                         Path(tempfile.gettempdir()) / "gary_answer_cmds")
        ps = {p["race"]: p for p in game["players"] if not p["observer"]}
        items = {r: extract_player([c for c in game["cmds"] if c[P] == ps[r]["id"]], r)[0] for r in "TZ"}
        dur = max((it["t"] for r in "TZ" for it in items[r]), default=0)
        plan = zerg_plan({"items": items["Z"], "duration_s": dur}, "TvZ") or "other"
        vessel = min((c[F] for c in game["cmds"] if c[P] == ps["T"]["id"] and c[TT] == "Train" and c[N] == "Science Vessel"),
                     default=None)
        lines = run_resim(str(Path(rep).resolve()))
        header = next(r for r in lines if r["type"] == "header")
        d = game_arrays(lines)
        races = {p["slot"]: RACES.get(p["race"]) for p in header["players"]}
        i = next(k for k, sl in enumerate(d["slots"]) if races.get(sl) == "T")
        units = d["units"][:, i, :, 0]
    except Exception as e:  # noqa: BLE001
        return rep, f"{type(e).__name__}: {e}"
    style = None
    pov = rep[:-4] + ".pov.jsonl"
    if Path(pov).exists():
        for line in open(pov, encoding="utf-8"):
            m = re.search(r"is on \(git [^,]*, style (\d+)\)", line)
            if m:
                style = int(m.group(1))
                break
    rename = {PB.REPLAY_NAMES.get(n, n): n for ch in PB.CHAINS for n in ch}
    have = {}
    for it in items["T"]:
        n = rename.get(it["name"])
        if n is not None and n != "Science Vessel" and n not in have:
            have[n] = it["frame"]
    if vessel is not None:
        have["Science Vessel"] = vessel
    built = [it for it in items["T"] if it.get("conf") in ("confirmed", "ordered")]
    ring = {"Engineering Bay": min((it["frame"] for it in built if it["name"] == "Engineering Bay"), default=1e12),
            "turrets": sorted(it["frame"] for it in built if it["name"] == "Missile Turret"),
            "cc": sorted(it["frame"] for it in built if it["name"] == "Command Center")}
    samples = []
    for line in open(rep[:-4] + ".records.jsonl", encoding="utf-8"):
        if '"plan_belief"' not in line:
            continue
        r = json.loads(line)
        if r.get("side") != "T" or r.get("kind") != "plan_belief":
            continue
        sf = (r.get("evidence") or {}).get("sample_f")
        # (the sample's second: its record since 2026-11-29; before, the last SAMPLE step at or before the row's second,
        # the record coming in on the second after its sample, or later when the macro step skipped a while)
        s = int(sf // 24) if sf is not None else CA.FIRST + CA.SAMPLE * max(0, int((r["f"] / 24 - 1 - CA.FIRST) // CA.SAMPLE))
        row = min(max(s - 1, 0), len(units) - 1)
        samples.append({"t": s, "tech": r["tech"], "looked": int(bool(r.get("looked"))), "units": units[row]})
    return rep, {"plan": plan, "style": style, "have": have, "ring": ring, "samples": samples}


def gary_fields(g: dict, branch: str, s: dict, race: str = "T", scale: float = 1.0) -> dict | None:
    from train import pro_branch as PB
    spec = PB.BRANCHES[branch]
    f = 24 * s["t"]
    if spec["kind"] == "ring":
        pos = [PB.ring_position(g["ring"], f), 0]
        if pos[0] == len(PB.RING):
            return None
    else:
        pos = [PB.position(ch, g["have"], f) for ch in PB.CHAINS]
        if all(p == len(ch) for p, ch in zip(pos, PB.CHAINS)):
            return None
    minutes = spec.get("minutes", PB.MINUTES)
    eco = PB.ECO[branch]
    n = float(s["units"][type_ids(race, eco["count"][race])].sum()) * (scale if eco["name"] == "workers" else 1.0)
    return {"belief": PB.bucket(float(s["tech"].get(spec["tech"], 0.0))), "looked": s["looked"], "a": pos[0], "b": pos[1],
            "minute": int(np.searchsorted(minutes, s["t"], side="right")),
            "style": g["style"] if g["style"] is not None else PB.UNKNOWN, "eco": PB.eco_bucket(eco, n)}


def gary(rounds: list[str], tables: dict, workers: int) -> dict:
    from concurrent.futures import ProcessPoolExecutor
    from gary.agent.selector import ProFrequencyScorer as S
    reps = {rnd: sorted(glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep"))) for rnd in rounds}
    allr = [r for v in reps.values() for r in v]
    with ProcessPoolExecutor(workers) as pool:
        got = dict(monitor.track(pool.map(_gary_game, allr, chunksize=2), len(allr), "Gary's games"))
    out = {}
    for rnd, rs in reps.items():
        games = {r: got[r] for r in rs if isinstance(got.get(r), dict)}
        failed = [r for r in rs if not isinstance(got.get(r), dict)]
        out[rnd] = {"games": len(games), "failed": len(failed), "branches": {}}
        print(f"\n{rnd}: {len(games)} games ({len(failed)} failed); plans "
              f"{dict(sorted(defaultdict(int, {p: sum(1 for g in games.values() if g['plan'].endswith(p)) for p in ('spire first', 'lurker first')}).items()))}")
        for branch in BRANCHES:
            res = {}
            # (the slower hands' economy, counterfactually: the workers scaled by HANDS_SCALE, G4's 5-10 minute SCVs
            # under b_rank and c_rank against pro, docs/DIRECTIVES.md §15.5)
            runs = [(fs, mc, 1.0) for fs, mc in tables[branch].items()] +                 [(f"v2b workers x{k:.2f}", tables[branch]["v2b"], k) for k in HANDS_SCALE]
            for fset, (meta, cells), scale in runs:
                firsts, shares, newf = {}, [], []
                for rep, g in games.items():
                    first, on, n = None, 0, 0
                    for s in g["samples"]:
                        if branch == "PREP_VS_MUTA" and s["t"] > MUTA_BY:
                            continue
                        f = gary_fields(g, branch, s, scale=scale)
                        if f is None:
                            continue
                        r = S.read(meta, cells, f)
                        if r is None:
                            continue
                        n += 1
                        newf.append(any(x in r[0] for x in ("style=", "eco=")))
                        if r[4]:
                            on += 1
                            first = s["t"] if first is None else first
                    firsts[rep] = first
                    shares.append(on / n if n else 0.0)
                by = {}
                for plan in ("spire first", "lurker first", "other"):
                    rs_ = [r for r, g in games.items() if (g["plan"].endswith(plan) if plan != "other"
                                                          else not g["plan"].endswith(("spire first", "lurker first")))]
                    hit = [firsts[r] for r in rs_ if firsts[r] is not None]
                    by[plan] = {"games": len(rs_), "taken": len(hit), "first_median_s": float(np.median(hit)) if hit else None}
                res[fset] = {"by_plan": by, "share_of_samples_taking": round(float(np.mean(shares)), 3) if shares else None,
                             "read_with_new_field": round(float(np.mean(newf)), 3) if newf else None}
            out[rnd]["branches"][branch] = res
            print(f"  {branch}: " + " | ".join(
                f"{fs}: " + ", ".join(f"{pl} {v['taken']}/{v['games']}" + (f" @{v['first_median_s']:.0f}s" if v["first_median_s"] else "")
                                      for pl, v in r["by_plan"].items() if v["games"]) + f", samples taking {r['share_of_samples_taking']}"
                for fs, r in res.items()))
        styles = sorted({g["style"] for g in games.values()}, key=str)
        out[rnd]["styles"] = styles
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matchup", default="TvZ")
    ap.add_argument("--race", default="T")
    ap.add_argument("--oof", default="runs/plan_belief/TvZ_T_V2detsight_20261128/oof.npz")
    ap.add_argument("--rounds", nargs="*", default=[])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    t0 = time.time()
    D = CA.load(args.matchup, args.race, str(REPO / args.oof), args.workers)
    report = {"held_out": held_out(D, args.workers)}
    if args.rounds:
        report["gary"] = gary(args.rounds, full_tables(D, args.workers), args.workers)
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"fields_{args.matchup}_{args.race}_{time.strftime('%Y%m%d')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(f"\n-> {out} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
