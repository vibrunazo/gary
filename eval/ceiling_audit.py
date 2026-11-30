"""Phase 3's offline ceiling audit (docs/ARCHITECTURE.md §7.6, docs/PHASE3_AUDIT.md; 0 games): the symbolic trunk's
tables against an unconstrained model that sees the player's whole observable state, on held-out pro games of the
matchup, and which nameable facts explain the difference.

Every predictor is cross-fitted on the plan belief's own game-level folds (train/plan_belief.py --oof: a game's
moments are scored only by models fitted on other games; its belief odds came from a fold that never saw it), on the
same moments (every SAMPLE seconds from FIRST to LAST, modern games only):
  choice   for each of the race's directives (train/directive_labels.py DIRECTIVES; their events train/pro_branch.py's:
           what pros do within WINDOW_S):
             trunk     the branch table rebuilt on the training folds (train/pro_branch.py's fields, BACKOFF, MIN_N),
                       its finest cell with MIN_N games read for the moment
             trunk+style  the same with the pro's own opening style as the finest field (taxonomy/v2's label)
             ceiling   gradient-boosted trees on the full state at that second: the enemy as seen with detection (the
                       belief's plan_features of seen_detected), the player's own units (all and done), economy, the
                       sighting states, the V2 belief's odds, the table's own fields, map, spawn distance, own style,
                       the time
  outcome  P(the player won) at VALUE_AT: the symbolic state (own style, the belief's odds, looked, the time, map)
           against the full state, the same learner
  residual for each choice target, residual = P_ceiling - P_trunk on held-out moments: a depth-3 tree on the candidate
           named facts (NAMED), its held-out R^2, its top features, and how much of the trunk-to-ceiling log-loss gap
           the trunk's estimate plus its top 1-3 facts close (cross-fitted)

Differences carry 90% bootstrap intervals by game. Output: runs/ceiling/<matchup>_<race>_<date>/report.json, and the
same printed.

    python -m eval.ceiling_audit --matchup TvZ --race T --oof runs/plan_belief/TvZ_T_V2detsight_20261128/oof.npz
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import monitor, priority  # noqa: E402

SAMPLE, FIRST, LAST = 30, 150, 600          # s: the belief's samples (train/plan_belief.py)
VALUE_AT = (240, 360, 480, 600)             # s: the outcome's moments
CLIP = 1e-3                                 # probabilities kept in [CLIP, 1 - CLIP] for log-loss
BOOT = 1000
MAP_MIN = 25                                # games on a map for its own category
EARLY = 360                                 # s: early / late slices
HGB = dict(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=100, l2_regularization=1.0,
           random_state=0)
TREE = dict(max_depth=3, min_samples_leaf=200, random_state=0)
# the candidate named facts (race tables: the enemy's types by race, the player's by race), each a column of NAMED's
ENEMY_NAMED = {"Z": {"zerglings": 37, "hydralisks": 38, "mutalisks": 43, "lurkers": 103, "drones": 41,
                     "hatcheries": 131, "lairs": 132, "dens": 135, "spires": 141},
               "T": {"marines": 0, "vultures": 2, "tanks": 5, "wraiths": 8, "vessels": 9, "factories": 113,
                     "starports": 114, "command centers": 106},
               "P": {"zealots": 65, "dragoons": 66, "dark templar": 61, "gateways": 160, "nexuses": 154,
                     "robotics": 155, "stargates": 167, "citadels": 163}}
ENEMY_FIRST = {"Z": {"lair": 132, "den": 135, "spire": 141}, "T": {"factory": 113, "starport": 114},
               "P": {"robotics": 155, "citadel": 163, "stargate": 167}}
OWN_NAMED = {"T": {"workers": 7, "command centers": 106, "barracks": 111, "factories": 113, "starports": 114,
                   "engineering bays": 122, "turrets": 124, "bunkers": 125, "marines": 0, "tanks": 5},
             "Z": {"workers": 41, "hatcheries": 131, "lairs": 132, "spires": 141, "dens": 135, "zerglings": 37},
             "P": {"workers": 64, "nexuses": 154, "gateways": 160, "cannons": 162, "zealots": 65, "dragoons": 66}}


# --- the trunk's table, cross-fitted -------------------------------------------------------------------------------

def key_of(fields: dict, level: tuple) -> str:
    return "|".join(f"{k}={fields[k]}" for k in level)


def table_fit(fields: list[dict], y: np.ndarray, games: np.ndarray, backoff, min_n: int) -> dict:
    """Cells as train/pro_branch.py builds them: per backoff level's key, the rate of y and the games in it (a cell
    with fewer than min_n games is kept but not read)."""
    cells = defaultdict(lambda: [0, 0, set()])
    for f, v, g in zip(fields, y, games):
        for level in backoff:
            c = cells[key_of(f, level)]
            c[0] += 1
            c[1] += int(v)
            c[2].add(g)
    return {k: (c[1] / c[0], len(c[2])) for k, c in cells.items()}


def table_predict(table: dict, f: dict, backoff, min_n: int, prior: float) -> float:
    """The finest cell with min_n games along the backoff (the trunk's read), else the prior."""
    for level in backoff:
        c = table.get(key_of(f, level))
        if c is not None and c[1] >= min_n:
            return c[0]
    return prior


def crossfit_table(fields: list[dict], y: np.ndarray, games: np.ndarray, folds: np.ndarray, backoff, min_n: int) -> np.ndarray:
    out = np.zeros(len(y))
    for k in np.unique(folds):
        tr, te = folds != k, folds == k
        assert not (set(games[tr]) & set(games[te])), "a game in both the training and the held-out folds"
        tab = table_fit([fields[i] for i in np.where(tr)[0]], y[tr], games[tr], backoff, min_n)
        prior = float(y[tr].mean())
        out[te] = [table_predict(tab, fields[i], backoff, min_n, prior) for i in np.where(te)[0]]
    return out


def crossfit_model(X: np.ndarray, y: np.ndarray, games: np.ndarray, folds: np.ndarray, cat=None, regress=False) -> np.ndarray:
    from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
    out = np.zeros(len(y))
    for k in np.unique(folds):
        tr, te = folds != k, folds == k
        assert not (set(games[tr]) & set(games[te])), "a game in both the training and the held-out folds"
        if regress:
            m = HistGradientBoostingRegressor(**HGB, categorical_features=cat).fit(X[tr], y[tr])
            out[te] = m.predict(X[te])
        else:
            m = HistGradientBoostingClassifier(**HGB, categorical_features=cat).fit(X[tr], y[tr])
            out[te] = m.predict_proba(X[te])[:, 1]
    return out


# --- metrics -------------------------------------------------------------------------------------------------------

def losses(y: np.ndarray, p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    p = np.clip(p, CLIP, 1 - CLIP)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p)), (p - y) ** 2


def auc(y: np.ndarray, p: np.ndarray) -> float:
    from sklearn.metrics import roc_auc_score
    return float(roc_auc_score(y, p)) if 0 < y.sum() < len(y) else float("nan")


def summary(y: np.ndarray, p: np.ndarray) -> dict:
    ll, br = losses(y, p)
    return {"n": int(len(y)), "rate": round(float(y.mean()), 3), "logloss": round(float(ll.mean()), 4),
            "brier": round(float(br.mean()), 4), "auc": round(auc(y, p), 4)}


def boot_diff(games: np.ndarray, a: np.ndarray, b: np.ndarray, boot: int = BOOT, seed: int = 0) -> list[float]:
    """mean(a - b) per moment and its 90% interval, resampling games."""
    g, inv = np.unique(games, return_inverse=True)
    s = np.bincount(inv, weights=a - b)
    n = np.bincount(inv)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(boot):
        k = rng.integers(0, len(g), len(g))
        bs.append(s[k].sum() / n[k].sum())
    return [round(float(s.sum() / n.sum()), 4), round(float(np.quantile(bs, 0.05)), 4), round(float(np.quantile(bs, 0.95)), 4)]


def compare(y, p_a, p_b, games, sel=None) -> dict:
    """b against a: their summaries and b's log-loss and Brier gain (a - b), AUC gain (b - a)."""
    sel = np.ones(len(y), bool) if sel is None else sel
    y, p_a, p_b, games = y[sel], p_a[sel], p_b[sel], games[sel]
    la, ba = losses(y, p_a)
    lb, bb = losses(y, p_b)
    return {"a": summary(y, p_a), "b": summary(y, p_b), "logloss_gain": boot_diff(games, la, lb),
            "brier_gain": boot_diff(games, ba, bb), "auc_gain": round(auc(y, p_b) - auc(y, p_a), 4)}


# --- the data ------------------------------------------------------------------------------------------------------

def _game(job):
    """One game's arrays at the samples: the enemy's plan_features of seen_detected, the player's units (all, done),
    economy, and the named enemy counts (ever) and first-seen seconds. None without a detected view."""
    path, i, enemy, race = job
    from gary.policy.plan_belief import plan_features
    try:
        d = np.load(path)
        if "seen_detected" not in d.files:
            return None
        seen = d["seen_detected"][:, i].astype(np.float32)
        frames, units, eco = d["frames"], d["units"][:, i], d["eco"][:, i]
    except Exception:  # noqa: BLE001 - one unreadable game is counted, not fatal
        return None
    n = len(frames)
    ts = [t for t in range(FIRST, LAST + 1, SAMPLE) if t < n]
    if not ts:
        return None
    X = plan_features(seen, frames, enemy)
    ever = np.maximum.accumulate(seen, axis=0)
    first = np.where((ever > 0).any(0), np.argmax(ever > 0, axis=0), 10 ** 6)
    named = np.array([[ever[t, c] for c in ENEMY_NAMED[enemy].values()] for t in ts], np.float32)
    firsts = np.array([[min(first[c], 10 ** 6) if first[c] <= t else np.nan for c in ENEMY_FIRST[enemy].values()]
                       for t in ts], np.float32)
    # (the player's own state at the sample's frame, 24 t: row t is frame 24 (t + 1), and an item ordered in that
    # second would be both an input and the event, which starts after frame 24 t)
    own = [t - 1 for t in ts]
    return {"t": np.array(ts), "plan": X[ts], "units_all": units[own, :, 0].astype(np.float32),
            "units_done": units[own, :, 1].astype(np.float32), "eco": eco[own].astype(np.float32),
            "enemy_named": named, "enemy_first": firsts}


def load(matchup: str, race: str, oof_path: str, workers: int) -> dict:
    """Every modern moment with an out-of-fold belief, a sighting state and a build order: arrays by moment."""
    from concurrent.futures import ProcessPoolExecutor
    from inventory import data_root
    from ladder_maps import clean_name
    from train.plan_belief import enemy_of, jobs_for, parts
    enemy = enemy_of(matchup, race)
    oof = dict(np.load(oof_path, allow_pickle=True))   # (in memory: an NpzFile re-reads its array at every index)
    names = [str(x) for x in oof["names"]]
    mod = oof["modern"]
    by = {(str(r), int(s), int(t)): k for k, (r, s, t) in enumerate(zip(oof["rel_path"], oof["slot"], oof["t"])) if mod[k]}
    sd = dict(np.load(data_root() / "interim" / "sightings" / f"{matchup}_{race}.npz"))
    sights = {(str(r), int(s), int(t)): f for r, s, t, f in zip(sd["rel_path"], sd["slot"], sd["t"], sd["features"])}
    bo = {}
    for line in open(data_root() / "interim" / "build_orders.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("matchup") == matchup and r.get("race") == race and r.get("source") == "cwal":
            bo[r["rel_path"]] = r
    tax = json.load(open(REPO / "data" / "interim" / "taxonomy" / "v2" / f"{matchup}_{race}.json", encoding="utf-8"))
    jobs, _ = jobs_for(race, matchup)
    jobs = [j for j in jobs if j[2].startswith("cwal/") and j[2] in bo]
    games = {}
    with ProcessPoolExecutor(workers) as pool:
        for j, g in zip(jobs, monitor.track(pool.map(_game, [j[0] for j in jobs], chunksize=8), len(jobs), "games")):
            if g is not None:
                games[j[2]] = (j, g)
    maps = Counter(clean_name(j[3]) for j, _ in games.values())
    map_ids = {m: k for k, (m, c) in enumerate(maps.most_common()) if c >= MAP_MIN}
    rows = defaultdict(list)
    for rel, (j, g) in games.items():
        slot, r = j[5], bo[rel]
        style = tax["assignments"].get(f"{rel}|{r['player']}")
        a, b = r.get("start_clock"), r.get("opponent_start_clock")
        spawn = min(abs(a - b), 12 - abs(a - b)) if isinstance(a, int) and isinstance(b, int) and a and b else np.nan
        for k, t in enumerate(g["t"]):
            o = by.get((rel, slot, int(t)))
            s = sights.get((rel, slot, int(t)))
            if o is None or s is None:
                continue
            rows["rel"].append(rel)
            rows["t"].append(int(t))
            rows["fold"].append(int(oof["fold"][o]))
            rows["odds"].append(oof["odds"][o])
            rows["tech"].append(parts(names[int(oof["y"][o])])[2])
            rows["sight"].append(s)
            rows["style"].append(int(style) if style is not None else -1)
            rows["map"].append(map_ids.get(clean_name(j[3]), len(map_ids)))
            rows["spawn"].append(spawn)
            rows["won"].append(int(bool(r.get("won"))))
            for key in ("plan", "units_all", "units_done", "eco", "enemy_named", "enemy_first"):
                rows[key].append(g[key][k])
    out = {k: np.array(v) for k, v in rows.items()}
    out["names"] = names
    out["enemy"], out["race"] = enemy, race
    out["build_orders"] = bo
    return out


# --- the directives' events (train/pro_branch.py's) ----------------------------------------------------------------

def branch_moments(D: dict, branch: str, workers: int) -> dict:
    """The branch's moments of D (those with a branch left to take), each with the table's fields, the event and the
    belief, as train/pro_branch.py counts them."""
    from gary.policy.plan_belief import is_looked
    from train import pro_branch as PB
    from train.plan_belief import parts
    spec = PB.BRANCHES[branch]
    minutes = spec.get("minutes", PB.MINUTES)
    tech_cols = np.array([parts(n)[2] == spec["tech"] for n in D["names"]])
    p_branch = D["odds"][:, tech_cols].sum(1)
    have, ring = {}, {}
    rename = {PB.REPLAY_NAMES.get(n, n): n for ch in PB.CHAINS for n in ch}
    for rel in set(D["rel"]):
        r = D["build_orders"][rel]
        h = {}
        for it in r["items"]:
            n = rename.get(it["name"])
            if n is not None and n != "Science Vessel" and n not in h:
                h[n] = it["frame"]
        have[rel] = h
        built = [it for it in r["items"] if it.get("conf") in ("confirmed", "ordered")]
        ring[rel] = {"Engineering Bay": min((it["frame"] for it in built if it["name"] == "Engineering Bay"), default=1e12),
                     "turrets": sorted(it["frame"] for it in built if it["name"] == "Missile Turret"),
                     "cc": sorted(it["frame"] for it in built if it["name"] == "Command Center")}
    if spec["kind"] == "chains":
        from concurrent.futures import ProcessPoolExecutor
        rels = sorted(have)
        jobs = [(rel, D["build_orders"][rel]["sha1"], D["build_orders"][rel]["player"]) for rel in rels]
        with ProcessPoolExecutor(workers) as pool:
            for rel, f in zip(rels, pool.map(PB.vessels, jobs, chunksize=16)):
                if f is not None:
                    have[rel]["Science Vessel"] = f
    keep, fields, y = [], [], []
    for k, (rel, t) in enumerate(zip(D["rel"], D["t"])):
        f = 24 * int(t)
        if spec["kind"] == "ring":
            g = ring[rel]
            pos = [PB.ring_position(g, f), 0]
            if pos[0] == len(PB.RING):
                continue
            yes = f < g["Engineering Bay"] <= f + 24 * PB.WINDOW_S if pos[0] == 0 else \
                any(f < x <= f + 24 * PB.WINDOW_S for x in g["turrets"])
        else:
            pos = [PB.position(ch, have[rel], f) for ch in PB.CHAINS]
            if all(p == len(ch) for p, ch in zip(pos, PB.CHAINS)):
                continue
            j = next(i for i, (p, ch) in enumerate(zip(pos, PB.CHAINS)) if p < len(ch))
            yes = f < have[rel].get(PB.CHAINS[j][pos[j]], 1e12) <= f + 24 * PB.WINDOW_S
        keep.append(k)
        fields.append({"belief": PB.bucket(float(p_branch[k])), "looked": int(is_looked(D["sight"][k])), "a": pos[0],
                       "b": pos[1], "minute": int(np.searchsorted(minutes, t, side="right")), "style": int(D["style"][k])})
        y.append(int(yes))
    return {"idx": np.array(keep), "fields": fields, "y": np.array(y), "p_branch": p_branch[np.array(keep)]}


# --- the feature sets ----------------------------------------------------------------------------------------------

def full_state(D: dict, extra: np.ndarray | None = None) -> tuple[np.ndarray, list[int]]:
    """The ceiling's inputs: everything observable (zero columns dropped); map and style categorical (the last two)."""
    parts_ = [D["plan"], D["units_all"], D["units_done"], D["eco"], D["sight"], D["odds"], D["enemy_first"],
              D["t"][:, None], D["spawn"][:, None]]
    if extra is not None:
        parts_.append(extra)
    X = np.concatenate([p.astype(np.float32) for p in parts_], 1)
    X = X[:, np.nanmax(np.abs(X), 0) > 0] if len(X) else X
    X = np.concatenate([X, D["map"][:, None], np.maximum(D["style"], 0)[:, None]], 1).astype(np.float32)
    cat = [False] * (X.shape[1] - 2) + [True, True]
    return X, cat


def named_facts(D: dict) -> tuple[np.ndarray, list[str]]:
    """The candidate human-nameable facts (docs/PHASE3_AUDIT.md's list)."""
    race, enemy = D["race"], D["enemy"]
    cols, names = [], []
    for name, c in OWN_NAMED[race].items():
        cols.append(D["units_all"][:, c])
        names.append(f"own {name}")
    for k, name in enumerate(("minerals", "gas", "supply used")):
        cols.append(D["eco"][:, k] / (2 if k == 2 else 1))
        names.append(f"own {name}")
    for k, name in enumerate(ENEMY_NAMED[enemy]):
        cols.append(D["enemy_named"][:, k])
        names.append(f"enemy {name} seen (most)")
    for k, name in enumerate(ENEMY_FIRST[enemy]):
        cols.append(D["enemy_first"][:, k])
        names.append(f"enemy {name} first seen (s)")
    for k, name in ((0, "enemy main known"), (2, "main cover (last look)"), (6, "natural cover (last look)"),
                    (9, "other bases looked (3 min)"), (12, "plan tech seen")):
        cols.append(D["sight"][:, k])
        names.append(name)
    cols += [D["style"].astype(np.float32), D["map"].astype(np.float32), D["spawn"].astype(np.float32),
             D["t"].astype(np.float32)]
    names += ["own style", "map", "spawn distance (clock)", "time (s)"]
    return np.stack(cols, 1).astype(np.float32), names


# --- the audit -----------------------------------------------------------------------------------------------------

def logit(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, CLIP, 1 - CLIP)
    return np.log(p / (1 - p))


def residual_check(y, p_trunk, p_ceil, C, cnames, games, folds) -> dict:
    """The residual's depth-3 tree (held-out R^2, its features, its highest-residual leaf) and the gap the trunk plus its
    top 1-3 facts close, cross-fitted."""
    from sklearn.tree import DecisionTreeRegressor, export_text
    r = p_ceil - p_trunk
    Cf = np.nan_to_num(C, nan=-1.0)
    pred = np.zeros(len(r))
    for k in np.unique(folds):
        tr, te = folds != k, folds == k
        pred[te] = DecisionTreeRegressor(**TREE).fit(Cf[tr], r[tr]).predict(Cf[te])
    r2 = 1 - ((r - pred) ** 2).sum() / ((r - r.mean()) ** 2).sum()
    tree = DecisionTreeRegressor(**TREE).fit(Cf, r)
    imp = tree.feature_importances_
    top = [int(i) for i in np.argsort(-imp)[:5] if imp[i] > 0]
    leaves = tree.apply(Cf)
    by_leaf = {int(lf): (float(r[leaves == lf].mean()), int((leaves == lf).sum())) for lf in np.unique(leaves)}
    worst = max(by_leaf, key=lambda lf: abs(by_leaf[lf][0]))
    ll_t = losses(y, p_trunk)[0].mean()
    ll_c = losses(y, p_ceil)[0].mean()
    gap = ll_t - ll_c
    closes = {}
    for k in range(0, 4):
        X = np.concatenate([logit(p_trunk)[:, None], C[:, top[:k]]], 1)
        p = crossfit_model(X, y, games, folds)
        ll = losses(y, p)[0].mean()
        closes[str(k)] = {"facts": [cnames[i] for i in top[:k]], "logloss": round(float(ll), 4),
                          "gap_closed": round(float((ll_t - ll) / gap), 3) if gap > 0 else None,
                          "auc": round(auc(y, p), 4)}
    return {"residual_mean_abs": round(float(np.abs(r).mean()), 4), "tree_r2_heldout": round(float(r2), 3),
            "top": [{"fact": cnames[i], "importance": round(float(imp[i]), 3)} for i in top],
            "tree": export_text(tree, feature_names=cnames, decimals=2),
            "worst_leaf": {"mean_residual": round(by_leaf[worst][0], 4), "moments": by_leaf[worst][1]},
            "closes": closes}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matchup", default="TvZ")
    ap.add_argument("--race", default="T")
    ap.add_argument("--oof", default="runs/plan_belief/TvZ_T_V2detsight_20261128/oof.npz",
                    help="train/plan_belief.py --oof's oof.npz (its folds are the audit's)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out")
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    from train import pro_branch as PB
    from train.directive_labels import DIRECTIVES
    t0 = time.time()
    D = load(args.matchup, args.race, str(REPO / args.oof) if not Path(args.oof).is_absolute() else args.oof, args.workers)
    games, folds = D["rel"], D["fold"]
    print(f"{len(set(games))} modern games, {len(games)} moments, folds {dict(Counter(folds.tolist()))} "
          f"({time.time() - t0:.0f} s)")
    C, cnames = named_facts(D)
    report = {"matchup": args.matchup, "race": args.race, "oof": Path(args.oof).parent.name,
              "games": len(set(games)), "moments": int(len(games)), "choice": {}, "outcome": {}}
    style_backoff = tuple(("style",) + lvl for lvl in PB.BACKOFF) + tuple(PB.BACKOFF)
    for branch in DIRECTIVES.get(args.matchup, {}).get(args.race, ()):
        if branch not in PB.BRANCHES:
            continue
        B = branch_moments(D, branch, args.workers)
        i, y = B["idx"], B["y"]
        g, fo = games[i], folds[i]
        p_trunk = crossfit_table(B["fields"], y, g, fo, PB.BACKOFF, PB.MIN_N)
        p_style = crossfit_table(B["fields"], y, g, fo, style_backoff, PB.MIN_N)
        own = np.array([[f["a"], f["b"], f["belief"], f["looked"]] for f in B["fields"]], np.float32)
        Dsub = {k: (v[i] if isinstance(v, np.ndarray) and len(v) == len(games) else v) for k, v in D.items()}
        X, cat = full_state(Dsub, own)
        p_ceil = crossfit_model(X, y, g, fo, cat=cat)
        looked = np.array([f["looked"] for f in B["fields"]], bool)
        tech = D["tech"][i]
        t = D["t"][i]
        res = {"moments": int(len(y)), "games": int(len(set(g))), "event_rate": round(float(y.mean()), 3),
               "ceiling_vs_trunk": compare(y, p_trunk, p_ceil, g),
               "style_vs_trunk": compare(y, p_trunk, p_style, g),
               "ceiling_vs_style": compare(y, p_style, p_ceil, g),
               "slices": {name: compare(y, p_trunk, p_ceil, g, sel) for name, sel in (
                   ("looked", looked), ("unlooked", ~looked), ("spire first", tech == "spire first"),
                   ("lurker first", tech == "lurker first"), (f"early (< {EARLY // 60}:00)", t < EARLY),
                   (f"late (>= {EARLY // 60}:00)", t >= EARLY)) if sel.sum() >= 200 and 0 < y[sel].sum() < sel.sum()},
               "residual": residual_check(y, p_trunk, p_ceil, C[i], cnames, g, fo)}
        report["choice"][branch] = res
        cv = res["ceiling_vs_trunk"]
        print(f"\n{branch}: {res['moments']} moments of {res['games']} games, event rate {res['event_rate']}")
        print(f"  trunk {cv['a']}\n  ceiling {cv['b']}\n  trunk+style {res['style_vs_trunk']['b']}")
        print(f"  ceiling - trunk: log-loss gain {cv['logloss_gain']}, Brier gain {cv['brier_gain']}, AUC +{cv['auc_gain']}")
        print(f"  style - trunk: log-loss gain {res['style_vs_trunk']['logloss_gain']}, AUC +{res['style_vs_trunk']['auc_gain']}")
        for name, s in res["slices"].items():
            print(f"    {name:14s} n {s['a']['n']:6d} rate {s['a']['rate']:.2f}  trunk ll {s['a']['logloss']:.4f} auc "
                  f"{s['a']['auc']:.3f} | ceiling ll {s['b']['logloss']:.4f} auc {s['b']['auc']:.3f} | gain {s['logloss_gain']}")
        rr = res["residual"]
        print(f"  residual |mean| {rr['residual_mean_abs']}, tree held-out R^2 {rr['tree_r2_heldout']}, top "
              + ", ".join(f"{x['fact']} ({x['importance']})" for x in rr["top"]))
        for k, c in rr["closes"].items():
            print(f"    trunk + top {k}: log-loss {c['logloss']} AUC {c['auc']} gap closed {c['gap_closed']} {c['facts']}")
    # the outcome ceiling, apart from the choices
    sel = np.isin(D["t"], VALUE_AT)
    i = np.where(sel)[0]
    g, fo, y = games[i], folds[i], D["won"][i]
    from gary.policy.plan_belief import is_looked
    looked = np.array([is_looked(s) for s in D["sight"][i]], np.float32)
    Xs = np.concatenate([D["odds"][i], looked[:, None], D["t"][i][:, None], D["map"][i][:, None],
                         np.maximum(D["style"][i], 0)[:, None]], 1).astype(np.float32)
    cat_s = [False] * (Xs.shape[1] - 2) + [True, True]
    p_sym = crossfit_model(Xs, y, g, fo, cat=cat_s)
    Dsub = {k: (v[i] if isinstance(v, np.ndarray) and len(v) == len(games) else v) for k, v in D.items()}
    Xf, cat_f = full_state(Dsub)
    p_full = crossfit_model(Xf, y, g, fo, cat=cat_f)
    print("\nthe outcome, P(won): symbolic state against full state")
    for t in VALUE_AT:
        m = D["t"][i] == t
        c = compare(y, p_sym, p_full, g, m)
        report["outcome"][f"{t // 60}:00"] = c
        print(f"  {t // 60}:00 n {c['a']['n']}  symbolic ll {c['a']['logloss']:.4f} brier {c['a']['brier']:.4f} auc "
              f"{c['a']['auc']:.3f} | full ll {c['b']['logloss']:.4f} brier {c['b']['brier']:.4f} auc {c['b']['auc']:.3f}"
              f" | gain {c['logloss_gain']}, AUC +{c['auc_gain']}")
    report["outcome"]["all"] = compare(y, p_sym, p_full, g)
    report["outcome"]["residual"] = residual_check(y, p_sym, p_full, C[i], cnames, g, fo)
    ro = report["outcome"]["residual"]
    print(f"  residual tree held-out R^2 {ro['tree_r2_heldout']}, top " + ", ".join(f"{x['fact']} ({x['importance']})" for x in ro["top"]))
    for k, c in ro["closes"].items():
        print(f"    symbolic + top {k}: log-loss {c['logloss']} AUC {c['auc']} gap closed {c['gap_closed']} {c['facts']}")
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"{args.matchup}_{args.race}_{time.strftime('%Y%m%d')}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"\n-> {out / 'report.json'} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
