"""The directives' 0-game gate (docs/DIRECTIVES.md §8.3, written before training; results §9): the conditioned leaves
(train/macro.py --directives, train/placement.py --directives) against the unconditioned ones, on held-out games
(train/macro.py's is_test split, never trained on).

  1 no regression   held-out top-1 and log-loss of the next decision within 0.005 of the unconditioned model's,
                    overall and per matchup (TvZ, TvT, PvT), the TvZ games with their labels' states
  2 PREP_VS_MUTA    held-out modern spire-first TvZ states at 4:30-8:00 with fewer Missile Turrets than twice the
                    Command Centers, the bit off -> on (the other at its label): P(Missile Turret) rises in 70% of
                    states or more, and its mean shift is half or more of the pros' own difference in the next
                    decision's turret rate between the moments the table takes and those it doesn't (every modern
                    TvZ game, the same window and condition); by the Terran's style, the shifts of the anti-air items
  3 PREP_VS_LURKER  held-out modern lurker-first states at 6:00-10:00, off -> on: P(Missile Turret) falls in 70% or
                    more; P(Siege Mode) + P(Siege Tank) + P(Science Facility) + P(Science Vessel) rises in 70% or more;
                    both point the pros' way (their rate difference between taking and not, every modern TvZ game)
  4 placement       held-out Missile Turret placements: P(by the minerals | PREP_VS_MUTA on) - P(... | off) within
                    +-0.05 (the pros 47% before seeing a Spire, 45% after: no shift)
  5 unknown         TvT and PvT held out (their directives unknown): the conditioned model's mean odds of each
                    decision within 0.01 of the unconditioned model's, and its log-loss and top-1 too; the per-state
                    distance beside two unconditioned runs' (the training's own noise)

    python -m eval.directive_gate --cond RUN --control RUN [--control2 RUN] [--deployed RUN]
                                  --placement-cond RUN --placement-control RUN
Output: printed, and --out's JSON.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from gary.policy.macro import DIRECTIVE_OFF, DIRECTIVE_ON, DIRECTIVE_UNKNOWN, MacroModel  # noqa: E402

MATCHUPS = ("TvZ", "TvT", "PvT")
TURRET, CC = 124, 106
ITEMS = {"Missile Turret": (3, 124), "Engineering Bay": (3, 122), "Armory": (3, 123), "Valkyrie": (0, 58),
         "Goliath": (0, 3), "Starport": (3, 114), "Wraith": (0, 8), "Siege Mode": (4, 5), "Siege Tank": (0, 5),
         "Science Facility": (3, 116), "Science Vessel": (0, 9), "Factory": (3, 113), "Machine Shop": (3, 120)}
LURKER_ANSWER = ("Siege Mode", "Siege Tank", "Science Facility", "Science Vessel")
ANTI_AIR = ("Missile Turret", "Engineering Bay", "Armory", "Valkyrie", "Goliath", "Starport", "Wraith")
STYLE_NAMES = {1: "standard bio", 2: "Factory and vultures", 3: "Factory and Starport", 4: "two-Barracks marines"}
MUTA_WINDOW, LURK_WINDOW = (270, 480), (360, 600)
SHARE = 0.7
MUTA_SEEN, LURK_SEEN = (43, 137, 141), (103, 97)   # gate 6: a Mutalisk or a (Greater) Spire seen; a Lurker or its egg
SEEN_TYPES = MUTA_SEEN + LURK_SEEN
WRONG_WINDOW = {"PREP_VS_MUTA": (270, 600), "PREP_VS_LURKER": (360, 600)}


def jobs_for(matchup: str, labels) -> list:
    """The race's held-out player-games of a matchup, as train/macro.py builds its jobs (with each game's labels)."""
    import train.macro as tm
    from train.select import GameFilter
    keep = GameFilter()
    modern = {sha for sha, r in keep.rows.items() if r.get("version") == "1.21+"}
    out = []
    for p, i, s, h in tm.player_games(matchup, "T", keep):
        if not h:
            continue
        sha = Path(p).stem
        lab = None
        if labels is not None and matchup == "TvZ" and sha in labels.by:
            lab = labels.by[sha]
        out.append((p, i, s, h, 10.0 if sha in modern else 1.0, *tm.game_meta(keep.rows, p), matchup, lab, sha in modern))
    return out


def net_probs(model: MacroModel, x: np.ndarray, device: str) -> np.ndarray:
    net = model.net.to(device).eval()
    out = []
    with torch.no_grad():
        for s in range(0, len(x), 16384):
            out.append(torch.softmax(net(torch.from_numpy(x[s:s + 16384].astype(np.float32)).to(device))[0], -1).cpu().numpy())
    return np.concatenate(out) if out else np.zeros((0, len(model.spec.decisions)), np.float32)


def rows_of(job: tuple, spec, variants: dict | None = None, window=None):
    """One player-game's training rows (train/macro.py samples: every 3 s, a next decision ahead): the features under
    each variant of the directives' states (a function of the true states -> states; None: the labels' own), the next
    decision's class, the row's time (s), turrets, Command Centers."""
    import train.macro as tm
    from train.directive_labels import states_at
    path, i, style, _h, _w, map_hash, year, matchup, lab, _m = job
    d = np.load(path)
    frames = d["frames"]
    c, cls = tm.decisions_of(d, i, spec)
    if len(c) == 0:
        return None
    ts = np.arange(0, len(frames), tm.STRIDE // 24)
    nxt = np.searchsorted(c[:, 0], frames[ts], side="right")
    ts = ts[nxt < len(c)]
    if window is not None:
        ts = ts[(frames[ts] / 24 >= window[0]) & (frames[ts] / 24 < window[1])]
    if len(ts) == 0:
        return None
    k = len(spec.directives)
    true = states_at(frames[ts] / 24.0, *(lab if lab is not None else (None, None)), max(k, 1))[:, :k] if k else None
    xs = {}
    for name, fn in (variants or {"true": None}).items():
        st = true if fn is None or true is None else fn(true.copy())
        xs[name] = tm.encode_rows(d, i, spec, ts, style, map_hash, year, matchup, st)[0]
    nx = np.searchsorted(c[:, 0], frames[ts], side="right")
    smax = np.maximum.accumulate(d["seen"][:, i][:, SEEN_TYPES].astype(np.float32), axis=0)[ts]
    return {"x": xs, "y": cls[nx], "t": frames[ts] / 24.0, "turrets": d["units"][ts, i, TURRET, 0],
            "seen": {t: smax[:, k] > 0 for k, t in enumerate(SEEN_TYPES)},
            "bases": d["units"][ts, i, CC, 0], "true": true, "style": style}


def score(P: np.ndarray, y: np.ndarray) -> dict:
    return {"samples": int(len(y)), "top1": float((P.argmax(1) == y).mean()),
            "logloss": float(-np.log(np.clip(P[np.arange(len(y)), y], 1e-7, 1)).mean())}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cond", required=True)
    ap.add_argument("--control", required=True)
    ap.add_argument("--control2")
    ap.add_argument("--deployed")
    ap.add_argument("--placement-cond", required=True)
    ap.add_argument("--placement-control", required=True)
    ap.add_argument("--oof", required=True, help="the labels' oof.npz (the Zerg's plan of each game: its y)")
    ap.add_argument("--extra-modes", default="", help="also score the conditioned model's held-out games with these "
                    "labels (comma-separated: hindsight, unknown); the bars read the causal ones, what play supplies")
    ap.add_argument("--compare-cond", help="another conditioned run scored beside it (its causal top-1 and the wrong-bit "
                    "check)")
    ap.add_argument("--out")
    args = ap.parse_args()
    import train.macro as tm
    from train.directive_labels import Labels, labels_path
    from train.plan_belief import parts
    tm.STYLE_VERSION = "v2"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    cond = MacroModel.load(Path(args.cond) / "model.pt")
    names = cond.spec.directives
    jm, jl = names.index("PREP_VS_MUTA"), names.index("PREP_VS_LURKER")
    models = {"cond": cond, "control": MacroModel.load(Path(args.control) / "model.pt")}
    if args.control2:
        models["control2"] = MacroModel.load(Path(args.control2) / "model.pt")
    if args.deployed:
        models["deployed"] = MacroModel.load(Path(args.deployed) / "model.pt")
    if args.compare_cond:
        models["cond_compare"] = MacroModel.load(Path(args.compare_cond) / "model.pt")
    assert all(m.spec.decisions == cond.spec.decisions for k, m in models.items() if k != "deployed"), "vocabularies differ"
    labels = Labels(labels_path("TvZ", "T"))
    assert labels.names == names, (labels.names, names)        # (the jobs carry the labels' columns as they are)
    report ={"models": {k: getattr(m, "path", "") for k, m in models.items()}, "directives": names}

    # --- 1 and 5: every held-out game, each model its own encoding ---------------------------------------------------
    gate1, gate5 = {}, {}
    for mu in MATCHUPS:
        jobs = jobs_for(mu, labels)
        res, probs, ys = {}, {}, None
        for key, m in models.items():
            P, Y, MOD = [], [], []
            for j in jobs:
                r = rows_of(j, m.spec)
                if r is None:
                    continue
                P.append(net_probs(m, r["x"]["true"], device)); Y.append(r["y"]); MOD.append(np.full(len(r["y"]), j[9]))
            P, Y, MOD = np.concatenate(P), np.concatenate(Y), np.concatenate(MOD)   # (Y in the model's own vocabulary)
            res[key] = {"all": score(P, Y), "modern": score(P[MOD], Y[MOD]) if MOD.any() else None}
            if key != "deployed":
                probs[key], ys = P, Y
        gate1[mu] = res
        if mu != "TvZ":
            pc, pu = probs["cond"], probs["control"]
            g = {"mean_odds_max_abs_diff": float(np.abs(pc.mean(0) - pu.mean(0)).max()),
                 "logloss_diff": res["cond"]["all"]["logloss"] - res["control"]["all"]["logloss"],
                 "top1_diff": res["cond"]["all"]["top1"] - res["control"]["all"]["top1"],
                 "per_state_tv": float(0.5 * np.abs(pc - pu).sum(1).mean())}
            if "control2" in probs:
                g["per_state_tv_two_unconditioned_runs"] = float(0.5 * np.abs(probs["control2"] - pu).sum(1).mean())
                g["mean_odds_max_abs_diff_two_unconditioned_runs"] = float(np.abs(probs["control2"].mean(0) - pu.mean(0)).max())
            gate5[mu] = g
        for mode in [m for m in args.extra_modes.split(",") if m]:   # (the conditioned model under other labels)
            lab = None if mode == "unknown" else Labels(labels_path("TvZ", "T", mode))
            P, Y = [], []
            for j in jobs_for(mu, lab):
                r = rows_of(j, cond.spec)
                if r is not None:
                    P.append(net_probs(cond, r["x"]["true"], device)); Y.append(r["y"])
            res[f"cond_{mode}"] = {"all": score(np.concatenate(P), np.concatenate(Y)), "modern": None}
        print(mu, json.dumps(res), flush=True)
    tot = {}
    for key in res:
        n = sum(gate1[mu][key]["all"]["samples"] for mu in MATCHUPS)
        tot[key] = {k: sum(gate1[mu][key]["all"][k] * gate1[mu][key]["all"]["samples"] for mu in MATCHUPS) / n
                    for k in ("top1", "logloss")}
    gate1["overall"] = tot
    bars1 = {}
    for base in [k for k in ("control", "deployed") if k in models]:
        rows = {mu: (gate1[mu]["cond"]["all"]["top1"] - gate1[mu][base]["all"]["top1"],
                     gate1[mu]["cond"]["all"]["logloss"] - gate1[mu][base]["all"]["logloss"]) for mu in MATCHUPS}
        rows["overall"] = (tot["cond"]["top1"] - tot[base]["top1"], tot["cond"]["logloss"] - tot[base]["logloss"])
        bars1[base] = {mu: {"top1_diff": a, "logloss_diff": b, "pass": bool(a >= -0.005 and b <= 0.005)}
                       for mu, (a, b) in rows.items()}
    report["gate1"] = {"scores": gate1, "bars": bars1}
    report["gate5"] = {mu: {**g, "pass": bool(g["mean_odds_max_abs_diff"] <= 0.01 and abs(g["logloss_diff"]) <= 0.01
                                             and abs(g["top1_diff"]) <= 0.01)} for mu, g in gate5.items()}

    # --- 2 and 3: the flips -------------------------------------------------------------------------------------------
    d = np.load(args.oof, allow_pickle=True)
    pn = [str(n) for n in d["names"]]
    tech_of = {}
    for rel, y in zip(d["rel_path"], d["y"]):
        tech_of[str(rel)] = parts(pn[int(y)])[2]
    sha_rel = {}
    with open(tm.macro_dir() / "index.jsonl", encoding="utf-8") as f:
        for r in map(json.loads, f):
            sha_rel[r["sha1"]] = r["rel_path"]
    ix = {k: cond.spec.decision_index(*v) for k, v in ITEMS.items()}

    def setter(j, v):
        def fn(s):
            s[:, j] = v
            return s
        return fn
    def flip(branch, jb, tech, window, era="modern", other=None):
        """Off -> on of one directive on the held-out states of one plan and era, the other directive at its causal
        label (other None: as play sets it) or at other."""
        rows = defaultdict(list)
        jo = jl if jb == jm else jm
        def at(v):
            def fn(st):
                st[:, jb] = v
                if other is not None:
                    st[:, jo] = other
                return st
            return fn
        for j in jobs_for("TvZ", labels):
            if j[9] != (era == "modern") or tech_of.get(sha_rel.get(Path(j[0]).stem)) != tech:
                continue
            r = rows_of(j, cond.spec, {"off": at(DIRECTIVE_OFF), "on": at(DIRECTIVE_ON)}, window)
            if r is None:
                continue
            keep = r["turrets"] < 2 * np.maximum(r["bases"], 1) if branch == "PREP_VS_MUTA" else np.ones(len(r["t"]), bool)
            if not keep.any():
                continue
            po, pon = net_probs(cond, r["x"]["off"][keep], device), net_probs(cond, r["x"]["on"][keep], device)
            rows["off"].append(po); rows["on"].append(pon)
            rows["style"].append(np.full(keep.sum(), r["style"] if r["style"] is not None else -1))
            rows["game"].append(np.full(keep.sum(), len(rows["game"])))
            rows["label"].append(r["true"][keep, jb])
        if not rows:
            return {"states": 0}
        po, pon = np.concatenate(rows["off"]), np.concatenate(rows["on"])
        style, label = np.concatenate(rows["style"]), np.concatenate(rows["label"])
        games = np.concatenate(rows["game"])
        sh = lambda items: (pon[:, [ix[i] for i in items]].sum(1) - po[:, [ix[i] for i in items]].sum(1))
        out = {"states": int(len(po)), "games": int(len(np.unique(games))),
               "label_on_share": float((label == DIRECTIVE_ON).mean()),
               "shift": {k: {"mean": float(sh([k]).mean()), "rises": float((sh([k]) > 0).mean()),
                             "off_mean": float(po[:, ix[k]].mean())} for k in ITEMS}}
        s = sh(LURKER_ANSWER)
        out["answer_sum"] = {"mean": float(s.mean()), "rises": float((s > 0).mean())}
        out["by_style"] = {STYLE_NAMES.get(int(st), str(int(st))): {
            "states": int((style == st).sum()),
            **{k: float(sh([k])[style == st].mean()) for k in ANTI_AIR + LURKER_ANSWER}}
            for st in np.unique(style) if (style == st).sum() >= 50}
        return out
    flips, flips_more = {}, {}
    for branch, jb, tech, window in (("PREP_VS_MUTA", jm, "spire first", MUTA_WINDOW),
                                     ("PREP_VS_LURKER", jl, "lurker first", LURK_WINDOW)):
        flips[branch] = flip(branch, jb, tech, window)
        flips_more[f"{branch}, old era"] = flip(branch, jb, tech, window, "old")
        flips_more[f"{branch}, the other directive off"] = flip(branch, jb, tech, window, "modern", DIRECTIVE_OFF)
        print(branch, json.dumps({k: v.get("shift", {}).get("Missile Turret") for k, v in
                                  [("gate", flips[branch])] + [(k, v) for k, v in flips_more.items() if branch in k]}), flush=True)
    report["flips_more"] = flips_more

    # --- 6: the wrong bits, where the sightings already tell the plan --------------------------------------------------
    wrong = {}
    others = {"cond": cond, "control": models["control"], **({"cond_compare": models["cond_compare"]}
                                                              if "cond_compare" in models else {})}
    for branch, jb, tech, seen in (("PREP_VS_MUTA", jm, "spire first", MUTA_SEEN),
                                   ("PREP_VS_LURKER", jl, "lurker first", LURK_SEEN)):
        jo = jl if jb == jm else jm
        def fix(on_j, off_j):
            def fn(st):
                st[:, on_j], st[:, off_j] = DIRECTIVE_ON, DIRECTIVE_OFF
                return st
            return fn
        def unk(st):
            st[:] = DIRECTIVE_UNKNOWN
            return st
        acc = defaultdict(list)
        games = 0
        for j in jobs_for("TvZ", labels):
            if not j[9] or tech_of.get(sha_rel.get(Path(j[0]).stem)) != tech:
                continue
            for key, m in others.items():
                if not m.spec.directives:
                    r = rows_of(j, m.spec, None, WRONG_WINDOW[branch])
                    variants = {"none": "true"}
                else:
                    r = rows_of(j, m.spec, {"right": fix(jb, jo), "wrong": fix(jo, jb), "unknown": unk, "causal": None},
                                WRONG_WINDOW[branch])
                    variants = {v: v for v in ("right", "wrong", "unknown", "causal")}
                if r is None:
                    break
                keep = np.any([r["seen"][t] for t in seen], axis=0)
                if not keep.any():
                    break
                if key == "cond":
                    games += 1
                for v, xk in variants.items():
                    P = net_probs(m, r["x"][xk][keep], device)
                    acc[(key, v, "turret")].append(P[:, ix["Missile Turret"]])
                    acc[(key, v, "answer")].append(P[:, [ix[a] for a in LURKER_ANSWER]].sum(1))
        res = {"games": games, "states": int(len(np.concatenate(acc[("cond", "right", "turret")]))) if acc else 0}
        for (key, v, what), arr in acc.items():
            res.setdefault(key, {}).setdefault(v, {})[what] = float(np.concatenate(arr).mean())
        if acc:
            for key in [k for k in others if others[k].spec.directives]:
                w = np.concatenate(acc[(key, "wrong", "turret")])
                rt = np.concatenate(acc[(key, "right", "turret")])
                res[key]["wrong_below_right_turret_share"] = float((w < rt).mean())
        wrong[branch] = res
        print("wrong bits", branch, json.dumps(res), flush=True)
    report["gate6"] = wrong

    # the pros' own difference: the next decision's rate in the moments the table takes and those it doesn't
    pros = {}
    for branch, jb, window in (("PREP_VS_MUTA", jm, MUTA_WINDOW), ("PREP_VS_LURKER", jl, LURK_WINDOW)):
        acc = {DIRECTIVE_ON: defaultdict(float), DIRECTIVE_OFF: defaultdict(float)}
        n = {DIRECTIVE_ON: 0, DIRECTIVE_OFF: 0}
        for p, i, s, h in tm.player_games("TvZ", "T", None):
            sha = Path(p).stem
            if not sha_rel.get(sha, "").startswith("cwal/") or sha not in labels.by:
                continue
            dd = np.load(p)
            c, cls = tm.decisions_of(dd, i, cond.spec)
            if not len(c):
                continue
            fr = dd["frames"]
            ts = np.arange(0, len(fr), tm.STRIDE // 24)
            ts = ts[(fr[ts] / 24 >= window[0]) & (fr[ts] / 24 < window[1])]
            nx = np.searchsorted(c[:, 0], fr[ts], side="right")
            ts, nx = ts[nx < len(c)], nx[nx < len(c)]
            if branch == "PREP_VS_MUTA":
                k = dd["units"][ts, i, TURRET, 0] < 2 * np.maximum(dd["units"][ts, i, CC, 0], 1)
                ts, nx = ts[k], nx[k]
            st = labels.at(sha, fr[ts] / 24.0, names)[:, jb]
            y = cls[nx]
            for v in (DIRECTIVE_ON, DIRECTIVE_OFF):
                m = st == v
                n[v] += int(m.sum())
                for name in ("Missile Turret",) + LURKER_ANSWER:
                    acc[v][name] += float((y[m] == ix[name]).sum())
        rate = {v: {k: acc[v][k] / max(1, n[v]) for k in acc[v]} for v in acc}
        pros[branch] = {"moments_on": n[DIRECTIVE_ON], "moments_off": n[DIRECTIVE_OFF],
                        "turret_rate_on": rate[DIRECTIVE_ON].get("Missile Turret", 0.0),
                        "turret_rate_off": rate[DIRECTIVE_OFF].get("Missile Turret", 0.0),
                        "answer_rate_on": sum(rate[DIRECTIVE_ON].get(k, 0.0) for k in LURKER_ANSWER),
                        "answer_rate_off": sum(rate[DIRECTIVE_OFF].get(k, 0.0) for k in LURKER_ANSWER)}
    report["pros"] = pros
    fm, fl = flips["PREP_VS_MUTA"], flips["PREP_VS_LURKER"]
    pm, pl = pros["PREP_VS_MUTA"], pros["PREP_VS_LURKER"]
    if fm.get("states"):
        half = 0.5 * (pm["turret_rate_on"] - pm["turret_rate_off"])
        t = fm["shift"]["Missile Turret"]
        report["gate2"] = {"rises": t["rises"], "mean_shift": t["mean"], "half_the_pros_difference": half,
                           "pass": bool(t["rises"] >= SHARE and t["mean"] >= half and half > 0), "flip": fm}
    if fl.get("states"):
        t, a = fl["shift"]["Missile Turret"], fl["answer_sum"]
        pros_turret, pros_answer = pl["turret_rate_on"] - pl["turret_rate_off"], pl["answer_rate_on"] - pl["answer_rate_off"]
        report["gate3"] = {"turret_falls": 1 - t["rises"], "turret_mean_shift": t["mean"], "answer_rises": a["rises"],
                           "answer_mean_shift": a["mean"], "pros_turret_difference": pros_turret,
                           "pros_answer_difference": pros_answer,
                           "pass": bool(1 - t["rises"] >= SHARE and a["rises"] >= SHARE and pros_turret < 0 < pros_answer
                                        and t["mean"] < 0 < a["mean"]), "flip": fl}

    # --- 4: placement -------------------------------------------------------------------------------------------------
    from gary.policy.placement import BASE_FEATURES, PlacementModel, categorical, encode, enemy_types  # noqa: F401
    from train.placement import load
    pc = PlacementModel(Path(args.placement_cond) / "model.pkl")
    pu = PlacementModel(Path(args.placement_control) / "model.pkl")
    dd = load("TvZ", "T", pc.directives)
    test = dd["test"] & (dd["type"] == TURRET)
    kp = len(pc.directives)
    jpm = pc.directives.index("PREP_VS_MUTA")
    args_x = (dd["bases"][test], dd["glob"][test], dd["type"][test], dd["style"][test], dd["seen"][test],
              dd["seen_max"][test], pc.types)
    known = dd["known"][test]
    out4 = {"turret_samples": int(test.sum()), "label_on_share": float((known[:, jpm] == DIRECTIVE_ON).mean())}
    for v, name in ((DIRECTIVE_OFF, "off"), (DIRECTIVE_ON, "on")):
        s = known.copy()
        s[:, jpm] = v
        out4[f"p_minerals_{name}"] = float(pc.odds(encode(*args_x, s, kp))[:, 1::2].sum(1).mean())
    out4["p_minerals_true"] = float(pc.odds(encode(*args_x, known, kp))[:, 1::2].sum(1).mean())
    out4["p_minerals_control"] = float(pu.odds(encode(*args_x))[:, 1::2].sum(1).mean())
    y = dd["side"][test]
    out4["pros_minerals"] = float(y.mean())
    out4["pros_minerals_on"] = float(y[known[:, jpm] == DIRECTIVE_ON].mean()) if (known[:, jpm] == DIRECTIVE_ON).any() else None
    out4["pros_minerals_off"] = float(y[known[:, jpm] == DIRECTIVE_OFF].mean()) if (known[:, jpm] == DIRECTIVE_OFF).any() else None
    out4["shift"] = out4["p_minerals_on"] - out4["p_minerals_off"]
    out4["pass"] = bool(abs(out4["shift"]) <= 0.05)
    # (the held-out log-loss of every placement, both models)
    every = dd["test"]
    yy = dd["base"][every].astype(int) * 2 + dd["side"][every].astype(int)
    ll = lambda P: float(-np.log(np.clip(P[np.arange(len(yy)), yy], 1e-4, 1)).mean())
    out4["logloss_cond"] = ll(pc.odds(encode(dd["bases"][every], dd["glob"][every], dd["type"][every], dd["style"][every],
                                             dd["seen"][every], dd["seen_max"][every], pc.types, dd["known"][every], kp)))
    out4["logloss_control"] = ll(pu.odds(encode(dd["bases"][every], dd["glob"][every], dd["type"][every], dd["style"][every],
                                                dd["seen"][every], dd["seen_max"][every], pu.types)))
    report["gate4"] = out4
    report["verdict"] = {g: report.get(g, {}).get("pass") if g not in ("gate1", "gate5") else None
                         for g in ("gate1", "gate2", "gate3", "gate4", "gate5")}
    report["verdict"]["gate1"] = all(r["pass"] for r in bars1["control"].values())
    report["verdict"]["gate5"] = all(r["pass"] for r in report["gate5"].values())
    print(json.dumps({k: v for k, v in report.items() if k not in ("gate1",)}, indent=1, default=float))
    print(json.dumps(report["gate1"]["bars"], indent=1))
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")


if __name__ == "__main__":
    main()
