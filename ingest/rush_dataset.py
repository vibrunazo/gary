"""The early rush inputs (gary/policy/rush.py RushSignals) of every player of the macro training set's games: each game
re-played (gary.env Game.scenario) in each player's view (its own units and the enemy units it sees), looked at on every
row of the game's macro arrays (ingest/macro_dataset.py: a row a second) up to RushSignals' UNTIL, the inputs read
there. train/macro.py --rush reads them beside the macro arrays (a row's inputs at its frame; 0 after UNTIL).

    python -m ingest.rush_dataset --workers 6            # every macro game the trainer reads (resumes)
    python -m ingest.rush_dataset --limit 200 --time     # a timing sample
    python -m ingest.rush_dataset --redo-proxy           # redo the games whose file has a proxy (the floating
                                                         # Barracks fix, Task 40b-1: only those can change)
Output: data/interim/rush/v1/<sha1[:2]>/<sha1>.npz (frames (n,), features (n, players, K) float16, slots (players,)),
index.jsonl (a row per game: ok, or the error; a game in it is not redone).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import monitor, priority  # noqa: E402

HALLS = {106, 154, 131, 132, 133}


def rush_dir() -> Path:
    from inventory import data_root
    return data_root() / "interim" / "rush" / "v1"


def rush_path(sha1: str) -> Path:
    return rush_dir() / sha1[:2] / f"{sha1}.npz"


def view(units: list, slot: int) -> list:
    """The units a player sees: its own and the enemy's in its sight (play's observation's units)."""
    return [u for u in units if u["owner"] == slot or (u["owner"] != 11 and (u.get("visible_to", 0) >> slot) & 1)]


def signals_for(g, slots: list[int], frames) -> np.ndarray:
    """(len(frames), len(slots), K): the inputs of each player at each of the frames (ascending; those after UNTIL 0),
    the re-played game g stepped to each."""
    from gary.mapinfo import MapInfo
    from gary.policy.rush import K, UNTIL, RushSignals
    out = np.zeros((len(frames), len(slots), K), np.float32)
    starts = MapInfo.from_game(g).starts
    sig: list = [None] * len(slots)
    for k, f in enumerate(frames):
        if f > UNTIL:
            break
        if f > g.frame:
            g.step(int(f - g.frame))
        units = g.observe()["units"]
        for j, s in enumerate(slots):
            if sig[j] is None:
                hall = next((u for u in units if u["owner"] == s and u["type"] in HALLS), None)
                if hall is None:
                    continue
                sig[j] = RushSignals(s, starts, (hall["x"], hall["y"]))
            sig[j].look(view(units, s), g.frame)
            out[k, j] = sig[j].features(g.frame)
    return out


def _job(job: tuple):
    sha1, raw, macro, slots = job
    from gary.env import Game
    t0 = time.time()
    try:
        frames = np.load(macro)["frames"]
        g = Game.scenario(raw)
    except Exception as e:  # noqa: BLE001
        return sha1, {"ok": False, "error": f"open: {type(e).__name__}: {e}"}
    try:
        from gary.policy.rush import UNTIL
        sel = frames[frames <= UNTIL]
        x = signals_for(g, slots, sel)
        out = rush_path(sha1)
        out.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out, frames=sel.astype(np.int32), features=x.astype(np.float16),
                            slots=np.array(slots, np.int16))
        return sha1, {"ok": True, "rows": int(len(sel)), "seconds": round(time.time() - t0, 2)}
    except Exception as e:  # noqa: BLE001 - counted, never dropped silently
        return sha1, {"ok": False, "error": f"{type(e).__name__}: {e}"}
    finally:
        g.close()


def _has_proxy(sha1: str) -> bool:
    from gary.policy.rush import NAMES
    p = rush_path(sha1)
    return p.exists() and bool((np.load(p)["features"][:, :, NAMES.index("proxy")] > 0).any())


def done_index() -> dict:
    p = rush_dir() / "index.jsonl"
    if not p.exists():
        return {}
    with open(p, encoding="utf-8") as f:
        return {r["sha1"]: r for r in map(json.loads, f)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--retry", action="store_true", help="redo the games that failed before")
    ap.add_argument("--redo-proxy", action="store_true",
                    help="redo the done games whose file has a proxy input (after a change to what a proxy is)")
    ap.add_argument("--time", action="store_true", help="a timing sample: write nothing to the index")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    from inventory import data_root
    from train.select import GameFilter
    keep = GameFilter()                       # (train/macro.py's default: every era and source, bot games dropped)
    macro = data_root() / "interim" / "macro" / "v1"
    raw = data_root() / "raw"
    done = {} if args.time else done_index()
    todo = []
    with open(macro / "index.jsonl", encoding="utf-8") as f:
        for r in map(json.loads, f):
            if not r.get("ok") or not keep(r["sha1"]):
                continue
            d = done.get(r["sha1"])
            if d is not None and (d.get("ok") or not args.retry):
                if not (args.redo_proxy and d.get("ok") and _has_proxy(r["sha1"])):
                    continue
            todo.append((r["sha1"], str(raw / r["rel_path"]), str(macro / r["sha1"][:2] / f"{r['sha1']}.npz"),
                         [p["slot"] for p in r["players"]]))
    if args.limit:
        import random
        random.Random(0).shuffle(todo)
        todo = todo[:args.limit]
    print(f"{len(todo)} games to do ({len(done)} in the index)", flush=True)
    t0 = time.time()
    rush_dir().mkdir(parents=True, exist_ok=True)
    idx = None if args.time else open(rush_dir() / "index.jsonl", "a", encoding="utf-8")
    errors, secs = Counter(), []
    with ProcessPoolExecutor(args.workers) as pool:
        futs = [pool.submit(_job, j) for j in todo]
        for fut in monitor.track(as_completed(futs), len(futs), "games"):
            sha1, r = fut.result()
            if r["ok"]:
                secs.append(r["seconds"])
            else:
                errors[r["error"].split(":")[0]] += 1
            if idx is not None:
                idx.write(json.dumps({"sha1": sha1, **r}) + "\n")
                idx.flush()
    if idx is not None:
        idx.close()
    wall = time.time() - t0
    print(f"{len(secs)} ok, {sum(errors.values())} failed {dict(errors.most_common(6))}; wall {wall:.0f} s "
          f"({wall / max(len(todo), 1):.2f} s a game with {args.workers} workers; a game's own median "
          f"{np.median(secs) if secs else 0:.2f} s)")


if __name__ == "__main__":
    main()
