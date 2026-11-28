"""The strategic trunk's directives as labels for the learned leaves (docs/DIRECTIVES.md §8-9, the neuro-symbolic
sandwich's Step 2): at each of a pro game's belief samples, the state each directive would have had, from what the
player could know then.

For every TvZ Terran game with cross-fitted plan-belief odds (train/plan_belief.py --oof --oof-all: each game's odds by
a fold that never saw it, both eras), at each sample t (every 30 s, 2:30-10:00) and each directive of DIRECTIVES:
  the fields    as train/pro_branch.py reads them for its table: the belief's bucket of the branch's tech, looked (the
                sighting state, gary/policy/plan_belief.py is_looked), the player's own state at frame 24 t (the lurker
                branch's chains, the ring's position for PREP_VS_MUTA), the minute bucket
  on            where the branch's table takes at those fields, as gary/agent/selector.py ProFrequencyScorer scores
                (P_pro at the threshold or more and the interval above the contrast cell's; a cell short of evidence does
                not take): docs/DIRECTIVES.md §7's rule, re-scored at every sample, no latch
  held          a sample without a moment (the chains or the ring had) or without its sighting state keeps the state
                before; between samples and after 10:00 the last sample's state holds; before the first sample, unknown
Games without the belief's odds, and every other matchup, are unknown throughout (states_at).

The tables are the modern pros' (train/pro_branch.py reads the modern build orders): what the trunk plays by. They are
rebuilt from the same all-era odds the labels use (--tables), so the belief that sets a label and the table that reads
it are one model's.

    python -m train.directive_labels --oof runs/plan_belief/<run>/oof.npz --tables PREP_VS_LURKER=<json> PREP_VS_MUTA=<json>
Output: data/interim/directives/TvZ_T.npz (rel_path, sha1, t, states (n, directives)) and TvZ_T.json (its meta).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from gary.policy.macro import DIRECTIVE_OFF, DIRECTIVE_ON, DIRECTIVE_UNKNOWN  # noqa: E402

# the directives with labels, by matchup and race, in the models' order (FeatureSpec.directives); the names are
# gary/agent/trunk.py's
DIRECTIVES = {"TvZ": {"T": ("PREP_VS_LURKER", "PREP_VS_MUTA")}}
FIRST_S, LAST_S, EVERY_S = 150, 600, 30


def directives_for(race: str, matchups: list[str]) -> list[str]:
    """The race's directive names over its matchups (a model's FeatureSpec.directives), each once, in order."""
    out = []
    for m in matchups:
        for n in DIRECTIVES.get(m, {}).get(race, ()):
            if n not in out:
                out.append(n)
    return out


def take(meta: dict, cells: dict, f: dict) -> bool:
    """Whether the branch's table takes at the fields f, as ProFrequencyScorer.score: the first cell down the backoff
    with min_n games, its P_pro at the threshold and its interval clear of the contrast cell's; none: not taken."""
    for keys in meta["backoff"]:
        cell = cells.get("|".join(f"{k}={f[k]}" for k in keys))
        if cell is not None and cell["games"] >= meta["min_n"]:
            base = contrast(meta, cells, f, keys)
            return bool(cell["p"] >= meta["threshold"] and base is not None and cell["lo"] > base["hi"])
    return False


def contrast(meta: dict, cells: dict, f: dict, level: list):
    c = {**f, **meta.get("contrast", {})}
    if meta.get("contrast_level", "same") == "same":
        return cells.get("|".join(f"{k}={c[k]}" for k in level))
    for keys in meta["backoff"]:
        cell = cells.get("|".join(f"{k}={c[k]}" for k in keys))
        if cell is not None and cell["games"] >= meta["min_n"]:
            return cell
    return None


def states_at(times_s: np.ndarray, sample_t: np.ndarray | None, sample_states: np.ndarray | None, k: int) -> np.ndarray:
    """(n, k) the directives' states at times_s (seconds): the last sample's at or before each (held between samples and
    after the last), unknown before the first or with no samples."""
    times_s = np.asarray(times_s, np.float64)
    out = np.full((len(times_s), k), DIRECTIVE_UNKNOWN, np.int8)
    if sample_t is None or not len(sample_t):
        return out
    j = np.searchsorted(sample_t, times_s, side="right") - 1
    ok = j >= 0
    out[ok] = sample_states[j[ok]]
    return out


class Labels:
    """The labels' file for a matchup's race, by game: rel_path or sha1 -> (sample times, states)."""

    def __init__(self, path: Path):
        d = np.load(path, allow_pickle=False)
        meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        self.names = list(meta["directives"])
        self.by = {}
        rel, sha, t, s = d["rel_path"], d["sha1"], d["t"], d["states"]
        order = np.lexsort((t, rel))
        rel, sha, t, s = rel[order], sha[order], t[order], s[order]
        cuts = np.flatnonzero(rel[1:] != rel[:-1]) + 1
        for a, b in zip(np.r_[0, cuts], np.r_[cuts, len(rel)]):
            v = (t[a:b].astype(np.float64), s[a:b])
            self.by[str(rel[a])] = v
            self.by[str(sha[a])] = v

    def at(self, key: str, times_s: np.ndarray, names: list[str]) -> np.ndarray:
        """(n, len(names)): the named directives' states for a game (by sha1 or rel_path) at times_s; a name this file
        lacks, or a game without labels, unknown."""
        t, s = self.by.get(key, (None, None))
        mine = states_at(times_s, t, s, len(self.names))
        out = np.full((len(times_s), len(names)), DIRECTIVE_UNKNOWN, np.int8)
        for j, n in enumerate(names):
            if n in self.names:
                out[:, j] = mine[:, self.names.index(n)]
        return out


def labels_path(matchup: str, race: str, mode: str = "causal") -> Path:
    """The labels' file: <matchup>_<race>.npz (causal), <matchup>_<race>_<mode>.npz (another --mode)."""
    from inventory import data_root
    return data_root() / "interim" / "directives" / (f"{matchup}_{race}.npz" if mode == "causal" else
                                                    f"{matchup}_{race}_{mode}.npz")


# --mode hindsight (docs/DIRECTIVES.md §10, the user's Option A): each directive from the game's actual plan, the
# enemy plan's tech (train/plan_belief.py's label), on from the first belief sample to the game's end: spire-first ->
# PREP_VS_MUTA, lurker-first -> PREP_VS_LURKER, any other plan both off. Goal-conditioned imitation: the leaf learns the
# pros' build under each plan; in play the trunk still sets the bits from its belief
HINDSIGHT = {"PREP_VS_MUTA": "spire first", "PREP_VS_LURKER": "lurker first"}


def own_state(r: dict) -> dict:
    """A build order's frames the fields read: the chains' items (the first of each), the ring's."""
    from train.pro_branch import CHAINS, REPLAY_NAMES
    names = {REPLAY_NAMES.get(n, n): n for ch in CHAINS for n in ch}
    have = {}
    for it in r["items"]:
        n = names.get(it["name"])
        if n is not None and n != "Science Vessel" and n not in have:
            have[n] = it["frame"]
    built = [it for it in r["items"] if it.get("conf") in ("confirmed", "ordered")]
    ring = {"Engineering Bay": min((it["frame"] for it in built if it["name"] == "Engineering Bay"), default=1e12),
            "turrets": sorted(it["frame"] for it in built if it["name"] == "Missile Turret"),
            "cc": sorted(it["frame"] for it in built if it["name"] == "Command Center")}
    return {"have": have, "ring": ring}


def fields_of(branch: str, meta: dict, p: float, looked: int, st: dict, t: int) -> dict | None:
    """The table's fields at sample t (s); None where the branch has no moment (every chain had, the ring had)."""
    from train.pro_branch import CHAINS, RING, position, ring_position
    f = 24 * t
    if branch == "PREP_VS_MUTA":
        pos = [ring_position(st["ring"], f), 0]
        if pos[0] == len(RING):
            return None
    else:
        pos = [position(ch, st["have"], f) for ch in CHAINS]
        if all(k == len(ch) for k, ch in zip(pos, CHAINS)):
            return None
    return {"belief": int(np.searchsorted(meta["buckets"], p, side="right")), "looked": int(looked), "a": pos[0],
            "b": pos[1], "minute": int(np.searchsorted(meta["minutes"], t, side="right"))}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--oof", required=True, help="train/plan_belief.py --oof --oof-all's oof.npz")
    ap.add_argument("--tables", nargs="+", metavar="BRANCH=JSON", help="(causal) each branch's table")
    ap.add_argument("--mode", choices=("causal", "hindsight"), default="causal",
                    help="causal: the trunk's rule on the cross-fitted belief; hindsight: the game's actual plan")
    ap.add_argument("--matchup", default="TvZ")
    ap.add_argument("--race", default="T")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out")
    from eval import priority
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    t0 = time.time()
    from inventory import data_root
    from gary.policy.plan_belief import is_looked
    from train.plan_belief import parts
    from train.pro_branch import vessels
    names = list(DIRECTIVES[args.matchup][args.race])
    if args.mode == "hindsight":
        hindsight(args, names, t0)
        return
    tables = {}
    for a in args.tables:
        b, p = a.split("=", 1)
        tables[b] = json.loads(Path(p).read_text(encoding="utf-8")) | {"path": p}
    assert set(tables) == set(names), (sorted(tables), names)
    d = dict(np.load(args.oof, allow_pickle=True))      # (arrays in memory: an NpzFile reads its array again at each [])
    plan_names = [str(n) for n in d["names"]]
    p_tech = {b: d["odds"][:, np.array([parts(n)[2] == tables[b]["meta"]["tech"] for n in plan_names])].sum(1)
              for b in names}
    sd = dict(np.load(data_root() / "interim" / "sightings" / f"{args.matchup}_{args.race}.npz"))
    looked = {(str(r), int(s), int(t)): is_looked(f) for r, s, t, f in zip(sd["rel_path"], sd["slot"], sd["t"], sd["features"])}
    games, jobs = {}, []
    rels = {str(r) for r in d["rel_path"]}
    for line in open(data_root() / "interim" / "build_orders.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("matchup") == args.matchup and r.get("race") == args.race and r["rel_path"] in rels:
            games[r["rel_path"]] = {**own_state(r), "sha1": r["sha1"]}
            jobs.append((r["rel_path"], r["sha1"], r["player"]))
    from concurrent.futures import ProcessPoolExecutor
    from eval import monitor
    with ProcessPoolExecutor(args.workers) as pool:      # (chain b's Science Vessel: the raw commands, as the table's)
        for (rel, _, _), f in zip(jobs, monitor.track(pool.map(vessels, jobs, chunksize=16), len(jobs), "vessels")):
            if f is not None:
                games[rel]["have"]["Science Vessel"] = f
    order = np.lexsort((d["t"], d["rel_path"]))
    out = {"rel_path": [], "sha1": [], "t": [], "states": []}
    counts, skipped = Counter(), Counter()
    state = {}
    rels_a, slots_a, ts_a = d["rel_path"].astype(str), d["slot"].astype(int), d["t"].astype(int)
    for k in order:
        rel, slot, t = rels_a[k], int(slots_a[k]), int(ts_a[k])
        if rel not in games:
            skipped["no build order"] += 1
            continue
        if (rel, slot, t) not in looked:
            skipped["no sighting state (held)"] += 1
            continue
        g = games[rel]
        prev = state.get(rel, [DIRECTIVE_OFF] * len(names))
        now = []
        for j, b in enumerate(names):
            meta, cells = tables[b]["meta"], tables[b]["cells"]
            f = fields_of(b, meta, float(p_tech[b][k]), looked[(rel, slot, t)], g, t)
            if f is None:
                now.append(prev[j])                      # (no moment: the state before holds)
                counts[f"{b} held (no moment)"] += 1
            else:
                now.append(DIRECTIVE_ON if take(meta, cells, f) else DIRECTIVE_OFF)
        state[rel] = now
        out["rel_path"].append(rel); out["sha1"].append(g["sha1"]); out["t"].append(t); out["states"].append(now)
    path = Path(args.out) if args.out else labels_path(args.matchup, args.race)
    path.parent.mkdir(parents=True, exist_ok=True)
    S = np.array(out["states"], np.int8).reshape(-1, len(names))
    rel = np.array(out["rel_path"])
    np.savez_compressed(path, rel_path=rel, sha1=np.array(out["sha1"]), t=np.array(out["t"], np.int16), states=S)
    modern = np.array([r.startswith("cwal/") for r in rel])
    meta = {"directives": names, "matchup": args.matchup, "race": args.race, "oof": str(Path(args.oof).parent.name),
            "tables": {b: Path(tables[b]["path"]).name for b in names}, "samples": int(len(S)),
            "games": int(len(set(out["rel_path"]))), "modern_games": int(len(set(rel[modern].tolist()))),
            "on_share": {b: {"modern": float((S[modern, j] == DIRECTIVE_ON).mean()) if modern.any() else None,
                             "old": float((S[~modern, j] == DIRECTIVE_ON).mean()) if (~modern).any() else None}
                         for j, b in enumerate(names)},
            "held": dict(counts), "skipped": dict(skipped), "seconds": round(time.time() - t0)}
    path.with_suffix(".json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(json.dumps(meta, indent=1))
    print(f"-> {path}")


def hindsight(args, names: list[str], t0: float) -> None:
    """--mode hindsight: the same samples as the causal labels' (every belief sample of every game with odds), each
    directive on where the game's plan is its tech (HINDSIGHT)."""
    from train.plan_belief import parts
    d = dict(np.load(args.oof, allow_pickle=True))
    plan_names = [str(n) for n in d["names"]]
    sha = {}
    from inventory import data_root
    for line in open(data_root() / "interim" / "build_orders.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("matchup") == args.matchup and r.get("race") == args.race:
            sha[r["rel_path"]] = r["sha1"]
    rel = d["rel_path"].astype(str)
    keep = np.array([r in sha for r in rel])
    tech = np.array([parts(plan_names[int(y)])[2] for y in d["y"]])
    S = np.stack([np.where(tech == HINDSIGHT[b], DIRECTIVE_ON, DIRECTIVE_OFF) for b in names], 1).astype(np.int8)
    rel, t, S, tech = rel[keep], d["t"][keep].astype(np.int16), S[keep], tech[keep]
    path = Path(args.out) if args.out else labels_path(args.matchup, args.race, "hindsight")
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, rel_path=rel, sha1=np.array([sha[r] for r in rel]), t=t, states=S)
    modern = np.array([r.startswith("cwal/") for r in rel])
    games_by = Counter(tc for tc, r in {(tc, r) for tc, r in zip(tech, rel)})
    meta = {"directives": names, "mode": "hindsight", "matchup": args.matchup, "race": args.race,
            "oof": str(Path(args.oof).parent.name), "rule": HINDSIGHT, "samples": int(len(S)),
            "games": int(len(set(rel.tolist()))), "modern_games": int(len(set(rel[modern].tolist()))),
            "games_by_plan_tech": dict(games_by), "skipped_no_build_order": int((~keep).sum()),
            "on_share": {b: float((S[:, j] == DIRECTIVE_ON).mean()) for j, b in enumerate(names)},
            "seconds": round(time.time() - t0)}
    path.with_suffix(".json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(json.dumps(meta, indent=1))
    print(f"-> {path}")


if __name__ == "__main__":
    main()
