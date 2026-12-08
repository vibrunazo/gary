"""The early rush inputs' offline evaluation, with 0 new games (Task 40b-1, docs/EARLY_DEFENSE_AUDIT.md §5).

Four models a race, scored on the same rows:
  deployed  the dev manifest's macro model (gt1dev T_all_v2all, gp1dev P_all_v2coming10, gz1dev Z_all_v2all)
  control   its exact recipe on the games with the rush inputs' file (train/macro.py --rush-games): {R}_all_rushctl
  rush      the same plus the rush inputs (train/macro.py --rush): {R}_all_rush
  rush0     the rush model with its rush inputs zeroed (the ablation: what the inputs alone move)

  heldout    the held-out pro games: every row (train/macro.py evaluate), and the rush subset: the modern held-out
             games where the opponent rushed (eval/early_defense_audit.py rush_class on the attacker's build order), the
             defender's rows from 1:30 to 5:00; top-1/top-3 and the mean odds of each kind of choice (static defense,
             early fighters, a town hall, a worker) against how often the pros chose it there; mirrors apart
  forensics  Gary's early losses (runs/t40a, eval/early_defense_audit.py gary): each replay re-simulated (the macro
             arrays, as the training data) and re-played (the rush inputs, ingest/rush_dataset.py signals_for), the
             rows at the records' macro decisions from 30 s before the doorstep to 90 s after; each model's odds there
  pros       the labels: what the pros chose next from 1:30 to 5:00 with a rush input firing and without
  records    Gary's own records in the same window: the dice decoder's draws against the model's top choice, who
             decided, and gz1dev's posture alarm turned on and off before 10:00

    python -m eval.rush_eval --out runs/t40b/heldout_T.json heldout --race T
    python -m eval.rush_eval --out runs/t40b/forensics.json forensics
    python -m eval.rush_eval --out runs/t40b/records.json records
    python -m eval.rush_eval --out runs/t40b/pros.json pros
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import monitor, priority  # noqa: E402
from eval.early_defense_audit import FIGHTERS, category, rush_class  # noqa: E402

DEPLOYED = {"T": "T_all_v2all", "P": "P_all_v2coming10", "Z": "Z_all_v2all"}
MATCHUPS = ("TvZ", "ZvZ", "TvT", "PvT", "PvZ", "PvP")
WINDOW = (90, 300)                       # the rush subset's rows: 1:30 to 5:00
DOOR_WINDOW = (-30, 90)                  # forensics: around the doorstep (eval/early_defense_audit.py WINDOW_S)
STATIC = {"Bunker", "Photon Cannon", "Creep Colony", "Sunken Colony"}
HALL_NAMES = {"expand", "Command Center", "Nexus", "Hatchery"}
WORKERS = {"SCV", "Probe", "Drone"}
GAMES = [REPO / "runs" / "t40a" / "gary.json", REPO / "runs" / "t40a" / "gary_bench.json"]
CACHE = REPO / "runs" / "t40b" / "forensics_cache"


def models(race: str) -> dict:
    from gary.policy.macro import MacroModel
    root = REPO / "runs" / "macro_exp"
    out = {"deployed": MacroModel.load(root / DEPLOYED[race] / "model.pt")}
    for name, run in (("control", f"{race}_all_rushctl"), ("rush", f"{race}_all_rush")):
        p = root / run / "model.pt"
        if p.exists():
            out[name] = MacroModel.load(p)
    if "rush" in out:
        out["rush0"] = out["rush"]
    return out


def names_of(spec) -> list[str]:
    """Each decision class's name (gary/agent/macro.py describe: the records' words)."""
    from gary.agent.macro import describe
    from gary.race import Race
    race = Race.of(spec.race)
    return ["other" if a < 0 else describe(race, a, u) for a, u in spec.decisions]


def groups_of(spec) -> dict[str, np.ndarray]:
    """Masks over the classes: static defense (a Forge with the Protoss' too, as their cannons' prerequisite), early
    fighters, a town hall, a worker."""
    n = names_of(spec)
    static = STATIC | ({"Forge"} if spec.race == "P" else set())
    return {"static": np.array([x in static for x in n]), "fighters": np.array([x in FIGHTERS[spec.race] for x in n]),
            "hall": np.array([x in HALL_NAMES for x in n]), "worker": np.array([x in WORKERS for x in n])}


def odds(model, x: np.ndarray, zero: bool = False) -> np.ndarray:
    from gary.policy.rush import K
    x = np.asarray(x, np.float32)
    if zero:
        x = x.copy()
        x[:, model.spec.size - K:] = 0
    out = []
    for s in range(0, len(x), 16384):
        out.append(model.probs(x[s:s + 16384])[0])
    return np.concatenate(out) if out else np.zeros((0, len(model.spec.decisions)), np.float32)


# --- held-out pro games ---------------------------------------------------------------------------------------------

def _jobs(race: str) -> tuple[list, dict]:
    """The held-out jobs of the race with a rush inputs' file (train/macro.py main's jobs) and each one's style."""
    import train.macro as tm
    from train.select import GameFilter
    tm.STYLE_VERSION = "v2"
    keep = GameFilter()
    jobs = []
    for m in (m for m in MATCHUPS if race in m):
        for p, i, s, h in tm.player_games(m, race, keep):
            if h and tm.has_rush(p):
                jobs.append((p, i, s, h, 1.0, *tm.game_meta(keep.rows, p), m))
    modern = {sha for sha, r in keep.rows.items() if r.get("version") == "1.21+"}
    return jobs, modern


def _subset(race: str, jobs: list, data: Path) -> list[tuple]:
    """(job, rush class, attacker race) for each held-out modern defender of this race whose opponent rushed."""
    import re
    from inventory import data_root
    by_path = {(Path(j[0]).stem, j[1]): j for j in jobs}
    names = {}
    with open(data_root() / "interim" / "macro" / "v1" / "index.jsonl", encoding="utf-8") as f:
        for r in map(json.loads, f):
            if r.get("ok") and int(r["sha1"][:8], 16) % 10 == 0:
                names[r["sha1"]] = [p["name"] for p in r["players"]]
    sha_re = re.compile(r'"sha1": "([0-9a-f]{8})')
    games = defaultdict(list)
    with open(data, encoding="utf-8") as f:
        for line in f:
            m = sha_re.search(line, 0, 80)
            if not m or int(m.group(1), 16) % 10 != 0:
                continue
            r = json.loads(line)
            if not (r.get("source") == "cwal" or "cwal" in str(r.get("rel_path"))):
                continue
            games[r["sha1"]].append(r)
    out = []
    for sha, ps in games.items():
        if len(ps) != 2 or sha not in names:
            continue
        for d, a in ((ps[0], ps[1]), (ps[1], ps[0])):
            if d["race"] != race:
                continue
            cls = rush_class(a["items"], a["race"], d["items"], d["race"])
            if cls == "macro":
                continue
            idx = [k for k, n in enumerate(names[sha]) if n == d["player"]]
            if len(idx) != 1 or (sha, idx[0]) not in by_path:
                continue
            out.append((by_path[(sha, idx[0])], cls, a["race"]))
    return out


def _window_rows(job: tuple) -> np.ndarray:
    """Which of train/macro.py samples' rows for the job fall in WINDOW (the same ts)."""
    from train.macro import STRIDE
    d = np.load(job[0])
    frames, c = d["frames"], d["cmds"]
    c = c[c[:, 1] == job[1]]
    if not len(c):
        return np.zeros(0, bool)
    ts = np.arange(0, len(frames), STRIDE // 24)
    ts = ts[np.searchsorted(c[:, 0], frames[ts], side="right") < len(c)]
    s = frames[ts] / 24
    return (s >= WINDOW[0]) & (s <= WINDOW[1])


def _score(probs: np.ndarray, y: np.ndarray, spec) -> dict:
    if not len(y):
        return {"rows": 0}
    top = np.argsort(-probs, 1)[:, :3]
    g = groups_of(spec)
    out = {"rows": int(len(y)), "top1": round(float((top[:, 0] == y).mean()), 4),
           "top3": round(float((top == y[:, None]).any(1).mean()), 4)}
    for k, mask in g.items():
        out[f"p_{k}"] = round(float(probs[:, mask].sum(1).mean()), 4)
        out[f"pro_{k}"] = round(float(mask[y].mean()), 4)
        out[f"top1_{k}"] = round(float(mask[top[:, 0]].mean()), 4)
    return out


def heldout(race: str, out: Path, workers: int, data: Path) -> dict:
    import train.macro as tm
    jobs, modern = _jobs(race)
    ms = models(race)
    print(f"{race}: {len(jobs)} held-out player-games with the rush inputs; models {list(ms)}", flush=True)
    sub = _subset(race, jobs, data)
    print(f"rush subset: {len(sub)} defender-games {dict(Counter((c, a) for _, c, a in sub))}", flush=True)
    res = {"race": race, "player_games": len(jobs), "subset_games": len(sub),
           "subset_classes": {f"{c} by {a}": n for (c, a), n in Counter((c, a) for _, c, a in sub).items()},
           "overall": {}, "overall_modern": {}, "subset": {}, "subset_mirror": {}}
    win = {id(j): _window_rows(j) for j, _, _ in sub}
    for name, m in ms.items():
        d = tm.load_split(jobs, m.spec, workers)["test"]
        zero = name == "rush0"
        if zero:
            from gary.policy.rush import K
            d = (d[0].copy(), *d[1:])
            d[0][:, m.spec.size - K:] = 0
        net = m.net
        res["overall"][name] = tm.evaluate(net, d, m.spec, np.zeros(31, np.int64), "cpu")
        res["overall_modern"][name] = tm.evaluate(net, tuple(a[d[5]] for a in d), m.spec, np.zeros(31, np.int64), "cpu")
        print(f"  {name}: overall {res['overall'][name]['top1']} / {res['overall'][name]['top3']}", flush=True)
        for key, pick in (("subset", lambda a: a != race), ("subset_mirror", lambda a: a == race)):
            xs, ys = [], []
            for j, cls, a in sub:
                if not pick(a):
                    continue
                x, y = tm.samples((j, m.spec.to_dict()))[:2]
                w = win[id(j)]
                if len(w) != len(y):
                    continue
                xs.append(x[w])
                ys.append(y[w].astype(np.int64))
            if not xs:
                res[key][name] = {"rows": 0}
                continue
            x, y = np.concatenate(xs), np.concatenate(ys)
            res[key][name] = _score(odds(m, x, zero), y, m.spec)
            print(f"  {name} {key}: {res[key][name]}", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


# --- Gary's early losses --------------------------------------------------------------------------------------------

def early_losses() -> list[dict]:
    seen, out = set(), []
    for p in GAMES:
        for g in json.loads(p.read_text(encoding="utf-8")):
            if g.get("early_loss") and g["replay"] not in seen:
                seen.add(g["replay"])
                out.append(g)
    return out


def _replay(g: dict) -> Path:
    p = Path(g["replay"].replace("\\", "/"))
    return p if p.is_absolute() else REPO / p


def _records(g: dict) -> list[dict]:
    rec = _replay(g).with_suffix(".records.jsonl")
    rows = []
    for line in open(rec, encoding="utf-8"):
        r = json.loads(line)
        if r.get("side") == g["race"] and "f" in r:
            rows.append(r)
    return rows


def _game(g: dict, ms: dict) -> dict:
    """One early loss: each model's odds at the records' macro decisions around the doorstep."""
    from gary.env import Game
    from gary.policy.rush import NAMES
    from ingest.rush_dataset import signals_for
    from macro_dataset import RACES, game_arrays, run_resim
    from train.macro import encode_rows
    rep = _replay(g)
    rows = _records(g)
    style = next((r["choice"] for r in rows if r["kind"] == "decision" and r.get("layer") == "style"), None)
    door = (g.get("records") or {}).get("door_s")
    if door is None:
        return {"error": "no doorstep"}
    lo, hi = (door + DOOR_WINDOW[0]) * 24, (door + DOOR_WINDOW[1]) * 24
    dec = [r for r in rows if r["kind"] == "decision" and r.get("layer") == "macro" and lo <= r["f"] <= hi]
    if not dec:
        return {"error": "no macro decision in the window"}
    cache = CACHE / f"{g['source']}_{rep.stem}.npz"           # (the re-simulation and re-play: once a game)
    if cache.exists():
        z = np.load(cache)
        d = {k: z[k] for k in ("frames", "eco", "units", "seen", "cmds")}
        i, slot, sig_all = int(z["i"]), int(z["slot"]), z["sig"]
    else:
        lines = run_resim(str(rep.resolve()))
        d = game_arrays(lines)
        header = next(r for r in lines if r["type"] == "header")
        races = {p["slot"]: RACES.get(p["race"]) for p in header["players"]}
        i = next(k for k, s in enumerate(d["slots"]) if races.get(s) == g["race"])
        slot = d["slots"][i]
        game = Game.scenario(str(rep.resolve()))
        try:
            sig_all = signals_for(game, [slot], d["frames"])[:, 0].astype(np.float16)
        finally:
            game.close()
        CACHE.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, i=i, slot=slot, sig=sig_all, **{k: d[k] for k in ("frames", "eco", "units", "seen", "cmds")})
    frames = d["frames"]
    ts = np.array([max(int(np.searchsorted(frames, r["f"], side="right")) - 1, 0) for r in dec])
    sig = sig_all[ts].astype(np.float32)
    side = (REPO / "data" / "maps" / "ladder" / f"{g['map']}.maphash")
    map_hash = side.read_text().strip() if side.exists() else None
    matchup = next(m for m in MATCHUPS if {m[0], m[2]} == {g["race"], g["opp_race"]})   # (the data's names: TvZ, PvT)
    out = {"source": g["source"], "map": g["map"], "class": g["class"], "door_s": round(door, 1), "style": style,
           "map_hash_known": bool(map_hash), "decisions": len(dec), "f": [r["f"] for r in dec],
           "chosen": [r.get("choice") for r in dec], "by": [r.get("by") for r in dec],
           "recorded_top": [r["top"][0][0] if r.get("top") else None for r in dec],
           "signals": {n: sig[:, k].round(3).tolist() for k, n in enumerate(NAMES)}, "models": {}}
    for name, m in ms.items():
        x, _ = encode_rows(d, i, m.spec, ts, style, map_hash, None, matchup,
                           rush=sig if m.spec.rush else None)
        p = odds(m, x, name == "rush0")
        names = names_of(m.spec)
        out["models"][name] = {"top": [names[k] for k in p.argmax(1)],
                               "p": {n: p[:, [k for k, x in enumerate(names) if x == n]].sum(1).round(4).tolist()
                                     for n in sorted(set(names)) if p[:, [k for k, x in enumerate(names) if x == n]].max() >= 0.01}}
    return out


def forensics(out: Path, only: int | None) -> dict:
    G = early_losses()
    if only:
        G = G[:only]
    print(f"{len(G)} early losses (distinct replays) {dict(Counter((g['race'], g['class']) for g in G))}", flush=True)
    by_race = {r: models(r) for r in sorted({g["race"] for g in G})}
    res = []
    for g in monitor.track(G, len(G), "games"):
        try:
            r = _game(g, by_race[g["race"]])
        except Exception as e:  # noqa: BLE001 - counted
            r = {"error": f"{type(e).__name__}: {e}"}
        r.update({"race": g["race"], "opp_race": g["opp_race"], "replay": Path(g["replay"]).name, "gary": g["gary"]})
        res.append(r)
        print(f"  {g['race']} {g['source']} {g['map']} {g['class']}: {r.get('error') or str(r['decisions']) + ' decisions'}",
              flush=True)
    summary = summarize(res)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"games": res, "summary": summary}, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return summary


def _sum(p: dict, names: set, n: int) -> np.ndarray:
    return np.sum([np.asarray(p[k]) for k in names if k in p], axis=0) if any(k in p for k in names) else np.zeros(n)


def summarize(res: list[dict]) -> dict:
    """Per race and model, over the window's decisions (T all of them; P after the enemy's production was seen; Z after
    a proxy or static defense near was seen): the share whose top choice is each kind, and the mean odds."""
    want = {"T": {"SCV": {"SCV"}, "Marine+Bunker": {"Marine", "Bunker"}, "Barracks": {"Barracks"},
                  "hall": {"Command Center", "expand"}},
            "P": {"Gateway+Zealot+Forge+Cannon": {"Gateway", "Zealot", "Forge", "Photon Cannon"},
                  "Nexus": {"Nexus", "expand"}, "Probe": {"Probe"}},
            "Z": {"Sunken+Creep": {"Sunken Colony", "Creep Colony"}, "Zergling": {"Zergling"}, "Drone": {"Drone"},
                  "Hatchery": {"Hatchery", "expand"}}}
    from gary.policy.rush import NAMES
    out = {}
    for race in sorted({r["race"] for r in res}):
        rows = [r for r in res if r["race"] == race and "models" in r]
        agg: dict = {"games": len(rows), "errors": sum(1 for r in res if r["race"] == race and "models" not in r)}
        for name in (rows[0]["models"] if rows else {}):
            tops, ps, n = Counter(), defaultdict(list), 0
            for r in rows:
                sig = r["signals"]
                k = len(r["f"])
                if race == "T":
                    sel = np.ones(k, bool)
                elif race == "P":
                    sel = (np.asarray(sig["prod_seen"]) > 0) | (np.asarray(sig["prod_done"]) > 0)
                else:
                    sel = (np.asarray(sig["proxy"]) > 0) | (np.asarray(sig["static_near"]) > 0)
                m = r["models"][name]
                n += int(sel.sum())
                for t, s in zip(m["top"], sel):
                    if s:
                        tops[t] += 1
                for label, names in want[race].items():
                    ps[label].extend(_sum(m["p"], names, k)[sel].tolist())
            agg[name] = {"rows": n, "top1": dict(tops.most_common(6)),
                         "p": {lab: round(float(np.mean(v)), 3) if v else None for lab, v in ps.items()}}
        if rows:
            agree = [t == rt for r in rows for t, rt in zip(r["models"]["deployed"]["top"], r["recorded_top"]) if rt]
            agg["deployed_matches_records_top1"] = round(float(np.mean(agree)), 3) if agree else None
            agg["rows_with_signal"] = {n: int(sum((np.asarray(r["signals"][n]) > 0).sum() for r in rows)) for n in NAMES}
        out[race] = agg
    return out


# --- Gary's records -------------------------------------------------------------------------------------------------

def records(out: Path) -> dict:
    G = early_losses()
    res: dict = {}
    for race in ("T", "P", "Z"):
        gs = [g for g in G if g["race"] == race]
        by, dice, n, off, crisis_off = Counter(), Counter(), 0, 0, 0
        for g in gs:
            door = (g.get("records") or {}).get("door_s")
            if door is None:
                continue
            lo, hi = (door + DOOR_WINDOW[0]) * 24, (door + DOOR_WINDOW[1]) * 24
            for r in _records(g):
                if r["kind"] != "decision" or r.get("layer") != "macro" or not lo <= r["f"] <= hi:
                    continue
                n += 1
                by[str(r.get("by"))[:40]] += 1
                top = r["top"][0][0] if r.get("top") else None
                if r.get("by") == "dice" and top and r.get("choice") != top:
                    off += 1
                    dice[f"{category(top)} -> {category(r.get('choice'))}"] += 1
                    if category(top) in ("army", "static") and category(r.get("choice")) in ("worker", "expand", "supply"):
                        crisis_off += 1
        res[race] = {"games": len(gs), "decisions": n, "by": dict(by.most_common(8)), "dice_off_top": off,
                     "dice_fighter_or_static_top_but_eco_rolled": crisis_off, "dice_moves": dict(dice.most_common(10))}
    # gz1dev's posture alarm: every Zerg game of the rounds and benches read in Task 40a, before 10:00
    flaps, games, alarms = [], 0, 0
    seen = set()
    for p in GAMES:
        for g in json.loads(p.read_text(encoding="utf-8")):
            if g["race"] != "Z" or g["replay"] in seen or not _replay(g).with_suffix(".records.jsonl").exists():
                continue
            seen.add(g["replay"])
            games += 1
            on = [r for r in _records(g) if r["kind"] == "decision" and r.get("layer") == "posture" and r["f"] <= 600 * 24]
            if on:
                alarms += 1
            t = [r.get("choice") for r in on]
            flaps.append({"replay": Path(g["replay"]).name, "early_loss": g.get("early_loss"), "class": g.get("class"),
                          "on": t.count("alarm on"), "off": t.count("alarm off"),
                          "first_s": round(on[0]["f"] / 24) if on else None,
                          "on_s": round(sum(_alarm_time(on)) / 24) if on else 0})
    res["Z_posture"] = {"games": games, "with_alarm": alarms,
                        "toggles": Counter(f"{f['on']} on / {f['off']} off" for f in flaps).most_common(8),
                        "early_losses": [f for f in flaps if f["early_loss"]]}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return res


def _alarm_time(rows: list[dict]) -> list[int]:
    """Frames spent with the alarm on, to 10:00."""
    out, since = [], None
    for r in rows:
        if r.get("choice") == "alarm on" and since is None:
            since = r["f"]
        elif r.get("choice") == "alarm off" and since is not None:
            out.append(r["f"] - since)
            since = None
    if since is not None:
        out.append(600 * 24 - since)
    return out


# pros: each race's choices by (act, id), as train/macro.py's decisions (act 0 train, 1 morph, 2 building morph, 3 build,
# 6 expand); the rest is "other"
PRO_KINDS = {"T": {"worker": {(0, 7)}, "fighters": {(0, 0), (0, 1), (3, 125), (3, 111)}, "hall": {(6, None), (3, 106)}},
             "P": {"worker": {(0, 64)}, "fighters": {(0, 65), (0, 66), (3, 160), (3, 166), (3, 162)},
                   "hall": {(6, None), (3, 154)}},
             "Z": {"worker": {(1, 41)}, "fighters": {(1, 37), (2, 146), (3, 143), (3, 146)}, "hall": {(6, None), (3, 131)}}}


def _pro_kind(race: str, act: int, uid: int) -> str:
    for k, s in PRO_KINDS[race].items():
        if (act, uid) in s or (act, None) in s:
            return k
    return "other"


def pros(out: Path) -> dict:
    """The labels themselves: what the pros chose next from 1:30 to 5:00 (every third row, as the trainer samples),
    by which rush input fired there (proxy, else static_near, else door_supply >= 0.25: 4 supply at the door, else none).
    If the pros do not shift there, no model trained on them can."""
    from gary.policy.rush import NAMES
    from inventory import data_root
    from ingest.rush_dataset import rush_path
    root = data_root() / "interim" / "macro" / "v1"
    ix = {n: NAMES.index(n) for n in ("proxy", "static_near", "door_supply")}
    cnt = {r: {c: Counter() for c in ("none", "door", "static", "proxy")} for r in "TPZ"}
    games = {r: Counter() for r in "TPZ"}
    seen = set()
    for line in open(root / "index.jsonl", encoding="utf-8"):
        d = json.loads(line)
        if not d.get("ok") or d["sha1"] in seen:
            continue
        seen.add(d["sha1"])
        rp = rush_path(d["sha1"])
        if not rp.exists():
            continue
        z = np.load(rp)
        fr, x = z["frames"], z["features"].astype(np.float32)
        cmds = np.load(root / d["sha1"][:2] / f"{d['sha1']}.npz")["cmds"]
        rows = np.flatnonzero((fr >= WINDOW[0] * 24) & (fr < WINDOW[1] * 24))
        rows = rows[rows % 3 == 0]
        for p, pl in enumerate(d["players"]):
            r, mine = pl["race"], cmds[cmds[:, 1] == p]
            if r not in "TPZ" or not len(mine):
                continue
            hit = set()
            for i in rows:
                j = int(np.searchsorted(mine[:, 0], fr[i], side="right"))
                if j >= len(mine):
                    continue
                v = x[i, p]
                key = "proxy" if v[ix["proxy"]] > 0 else "static" if v[ix["static_near"]] > 0 else                     "door" if v[ix["door_supply"]] >= 0.25 else "none"
                cnt[r][key][_pro_kind(r, int(mine[j, 2]), int(mine[j, 3]))] += 1
                hit.add(key)
            for key in hit:
                games[r][(d["matchup"], key)] += 1
    res = {r: {key: {"rows": sum(c.values()), **{k: round(c[k] / max(sum(c.values()), 1), 3)
                                                  for k in ("worker", "fighters", "hall", "other")}}
               for key, c in cnt[r].items()} for r in "TPZ"}
    for r in "TPZ":
        res[r]["player_games"] = {f"{m} {k}": n for (m, k), n in sorted(games[r].items())}
        for key in ("none", "door", "static", "proxy"):
            print(r, key, res[r][key])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("heldout")
    h.add_argument("--race", required=True, choices=["T", "P", "Z"])
    h.add_argument("--workers", type=int, default=4)
    h.add_argument("--data", type=Path, default=REPO / "data" / "interim" / "build_orders.jsonl")
    f = sub.add_parser("forensics")
    f.add_argument("--only", type=int, help="the first this many games (a check)")
    sub.add_parser("records")
    sub.add_parser("pros")
    for p in (h, f):
        priority.add_argument(p)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if hasattr(args, "priority"):
        priority.apply(args.priority)
    if args.cmd == "heldout":
        heldout(args.race, args.out, args.workers, args.data)
    elif args.cmd == "forensics":
        forensics(args.out, args.only)
    elif args.cmd == "pros":
        pros(args.out)
    else:
        records(args.out)


if __name__ == "__main__":
    main()
