"""The air clusters' commit decisions: play against the data (0 games; docs/PVZ_TRUNK.md §8): for the race's flyers
in the matchup (PvZ: the Protoss's Corsairs), at 5:00-8:00, on ticks every ingest/army_dataset.py TICK seconds:
  the pros    their air clusters' labels (keep / engage / move, as the dataset counts them) and the deployed commit
              model's odds on the same ticks
  Gary        its league replays built into ticks the same way (data/interim/army_gary, as train/rule_labels.py builds
              them): what its air clusters did by the same count, the model's odds offline on those ticks, and the
              odds its records show the model gave in play
A model passive offline on Gary's own states is the model; offline active but play passive is a pipe or input
difference; labels below the decisions' act rate is orders lost on the way.

    python -m eval.air_parity --matchup PvZ --race P --model runs/commit_exp/PvZ_P_airct/model.pt --rounds DP252a DP252b RB274a
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import monitor, priority  # noqa: E402

W0, W1 = 5 * 1440, 8 * 1440


def _gary_job(job):
    """One of Gary's replays: its army ticks and macro arrays (cached), (army npz, i, macro npz, mi) or a reason."""
    rnd, rep, matchup, race = job
    import army_dataset as ad
    from inventory import data_root
    from macro_dataset import game_arrays, run_resim
    out = data_root() / "interim" / "army_gary" / ad.VERSION / rnd
    ad.out_dir = lambda: out
    sha = hashlib.sha1(rep.encode()).hexdigest()
    npz = out / sha[:2] / f"{sha}.npz"
    mpath = out / sha[:2] / f"{sha}.macro.npz"
    try:
        row = ad.build_game({"sha1": sha, "rel_path": rep, "matchup": matchup}) if not npz.exists() else None
        if row is not None and not row.get("ok"):
            return rep, "army ticks: not ok"
        lines = run_resim(str(Path(rep).resolve()))
        from macro_dataset import RACES
        header = next(r for r in lines if r["type"] == "header")
        d = game_arrays(lines)
        races = {p["slot"]: RACES.get(p["race"]) for p in header["players"]}
        mi = next(k for k, sl in enumerate(d["slots"]) if races.get(sl) == race)
        if not mpath.exists():
            np.savez_compressed(mpath, frames=d["frames"], units=d["units"], seen=d["seen"])
        a = np.load(npz)
        slot = d["slots"][mi]
        # (the army file's player of that slot: its players in the replay's order, their slots in p{i}_slot if kept)
        i = next((k for k in (0, 1) if f"p{k}_slot" in a.files and int(a[f"p{k}_slot"]) == slot), None)
        if i is None:
            i = mi
        return rep, (str(npz), i, str(mpath), mi)
    except Exception as e:  # noqa: BLE001
        return rep, f"{type(e).__name__}: {e}"


def ticks(args):
    """(air-cluster ticks at 5-8 min: labels, the model's P(keep), frames) of one player, or None."""
    (npz, i, mpath, mi), model_path = args
    import torch
    torch.set_num_threads(1)
    from gary.policy.army import ArmyModel
    from train.commit import MAX_TICKS, load_player
    model = ArmyModel.load(model_path)
    try:
        grid, glob_, label, target, commit, frames, *_ = load_player(((npz, i, True, mpath, mi), model.spec.to_dict(), MAX_TICKS))
        air = np.load(npz)[f"p{i}_tick_air"].astype(bool)
    except Exception:  # noqa: BLE001
        return None
    sel = air & (frames >= W0) & (frames < W1)
    if not sel.any():
        return {"labels": [], "keep": [], "frames": []}
    _, kind = model.predict(grid[sel], glob_[sel])
    return {"labels": label[sel].tolist(), "keep": kind[:, 0].tolist(), "frames": frames[sel].tolist()}


def summarize(name: str, got: list[dict]) -> dict:
    lab = np.array([x for g in got for x in g["labels"]])
    keep = np.array([x for g in got for x in g["keep"]])
    n = len(lab)
    out = {"games": len(got), "air_ticks_5_8": int(n),
           "labelled": {k: round(float((lab == v).mean()), 3) for k, v in (("keep", 0), ("engage", 1), ("move", 2))} if n else None,
           "orders_per_cluster_minute": round(float((lab != 0).mean() * 12), 2) if n else None,
           "model_p_keep_mean": round(float(keep.mean()), 3) if n else None,
           "model_orders_per_cluster_minute": round(float((1 - keep).mean() * 12), 2) if n else None}
    print(f"{name}: {out}")
    return out


def play_odds(rounds, race) -> dict:
    keep, acts = [], 0
    for rnd in rounds:
        for rec in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.records.jsonl")):
            for line in open(rec, encoding="utf-8"):
                if '"air": true' not in line:
                    continue
                r = json.loads(line)
                if r.get("side") == race and r.get("layer") == "commit" and W0 <= r["f"] < W1:
                    keep.append(dict(r["top"])["keep"])
                    acts += r["choice"] != "keep"
    out = {"decisions": len(keep), "p_keep_mean": round(float(np.mean(keep)), 3) if keep else None,
           "acted": round(acts / max(1, len(keep)), 3)}
    print(f"Gary in play (its records): {out}")
    return out


def cadence(rnd_reps: list[tuple[str, str]], race: str, matchup: str, w0: int, w1: int, pool) -> dict:
    """Per cluster kind (air, ground) at w0-w1 s: the data's ticks of the player's clusters in its own replays (built as
    the data is), its play questions (commit decisions in its records) per tick, the orders decided (engage or move)
    and done (labelled as the data labels them) a cluster-minute."""
    built = dict(pool.map(_gary_job, [(rnd, r, matchup, race) for rnd, r in rnd_reps]))
    out = {}
    for kind in ("air", "ground"):
        ticks = done = asks = acts = 0
        for rnd, rep in rnd_reps:
            b = built.get(rep)
            if not isinstance(b, tuple):
                continue
            npz, i, _, _ = b
            a = np.load(npz)
            fr, air, lab = a[f"p{i}_tick_frame"], a[f"p{i}_tick_air"].astype(bool), a[f"p{i}_tick_label"]
            sel = (fr >= w0 * 24) & (fr < w1 * 24) & (air if kind == "air" else ~air)
            ticks += int(sel.sum())
            done += int((lab[sel] != 0).sum())
            for line in open(rep[:-4] + ".records.jsonl", encoding="utf-8"):
                if '"layer": "commit"' not in line:
                    continue
                r = json.loads(line)
                if r.get("side") != race or not (w0 * 24 <= r["f"] < w1 * 24):
                    continue
                if bool((r.get("in") or {}).get("air")) != (kind == "air"):
                    continue
                asks += 1
                acts += r["choice"] != "keep"
        out[kind] = {"ticks": ticks, "asks_per_tick": round(asks / max(1, ticks), 3),
                     "orders_decided_per_cluster_min": round(acts / max(1, ticks) * 12, 2),
                     "orders_done_per_cluster_min": round(done / max(1, ticks) * 12, 2),
                     "act_share": round(acts / max(1, asks), 3)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matchup", default="PvZ")
    ap.add_argument("--race", default="P")
    ap.add_argument("--model", default="runs/commit_exp/PvZ_P_airct/model.pt")
    ap.add_argument("--rounds", nargs="*", default=[])
    ap.add_argument("--pros", type=int, default=400)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--cadence", nargs="*", default=[], metavar="ROUND",
                    help="only the ask cadence of each of these rounds (no pros, no model)")
    ap.add_argument("--window", nargs=2, type=int, default=[300, 480], metavar=("FROM_S", "TO_S"))
    ap.add_argument("--out")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    from concurrent.futures import ProcessPoolExecutor
    if args.cadence:
        report = {}
        with ProcessPoolExecutor(args.workers) as pool:
            for rnd in args.cadence:
                reps = [(rnd, r) for r in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep"))]
                report[rnd] = cadence(reps, args.race, args.matchup, *args.window, pool)
                print(rnd, json.dumps(report[rnd]))
        out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"cadence_{'_'.join(args.cadence)}.json"
        out.write_text(json.dumps(report, indent=1), encoding="utf-8")
        print(f"-> {out}")
        return
    from train.commit import jobs
    model = str(REPO / args.model)
    pj = [j for j in jobs(args.matchup, args.race, "v6") if "cwal" in j[0] or True]
    pj = pj[:: max(1, len(pj) // args.pros)][:args.pros]
    report = {}
    with ProcessPoolExecutor(args.workers) as pool:
        got = [g for g in monitor.track(pool.map(ticks, [((j[0], j[1], j[3], j[4]), model) for j in pj]), len(pj), "pros")
               if g is not None]
        if got:
            report["pros"] = summarize("the pros (dataset v6, the deployed model)", got)
        else:                                   # (the dataset gone: the model's own held-out report from its training)
            rep_ = json.loads((Path(model).parent / "report.json").read_text(encoding="utf-8"))["test"].get("air", {})
            rate = {m: v for m, v in rep_.get("rate", {}).items() if m in ("5", "6", "7")}
            report["pros"] = {"source": "the model's report.json (held-out pros' air ticks at its training; dataset v6 "
                                        "not on disk)", "orders_per_cluster_minute_pros_model": rate,
                              "engage_share": rep_.get("engage_share")}
            print(f"the pros, from the model's report: {report['pros']}")
        if args.rounds:
            reps = [(rnd, r) for rnd in args.rounds for r in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep"))]
            built = list(monitor.track(pool.map(_gary_job, [(rnd, r, args.matchup, args.race) for rnd, r in reps]), len(reps), "Gary's games"))
            ok = [b for _, b in built if isinstance(b, tuple)]
            report["gary_failed"] = [b for _, b in built if not isinstance(b, tuple)][:5]
            gg = [g for g in pool.map(ticks, [(b, model) for b in ok]) if g is not None]
            report["gary_offline"] = summarize(f"Gary's replays ({len(ok)} built), the same model offline", gg)
            report["gary_play"] = play_odds(args.rounds, args.race)
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"air_parity_{args.matchup}_{args.race}.json"
    out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
