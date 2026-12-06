"""ZvT Step 2b's drills read (docs/ZVT_TRUNK.md §8.5; 0 games of its own): `PREP_VS_MECH` as goals
(`gz1dev+trunk+trunkgoals`) against observe (`gz1dev+trunk`), paired by map and seed, against gt1dev told a plan.

Per game (the Zerg's side):
  plan          the Terran's plan as the v2 taxonomy labels it (taxonomy/label_all.py terran_style, the replay's commands)
  style         the Zerg's build style rolled (its records)
  spire, scourge  the first Spire placed and the first Scourge morphed (the replay's commands), seconds
  start         PREP_VS_MECH's start (goals) or its first observe_on (observe), seconds
  asks          the trunk's goal decisions per item (the macro's decisions "by trunk: PREP_VS_MECH"), and the most asks
                of an item
  gas_hold      the longest stretch (s) with a goal item asked and not yet had while the gas head kept 0 workers on gas
  levels        the scored reads' backoff levels
  drones8, drones10, supply10   the re-simulated replay's drones at 8:00 and 10:00, the supply used at 10:00

    python -m eval.zvt_drills --mech ZF337g:ZF337o ZV337g:ZV337o --bio ZB337g:ZB337o
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import sys
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))
sys.path.insert(0, str(REPO / "taxonomy"))

DIRECTIVE = "PREP_VS_MECH"
BY = 600                                   # s: Scourge and Spire "by 10:00"
MECH = ("Factory and Starport", "Factory and vultures")


def _resim(rep: str) -> dict:
    from gary import zerg as Z
    from gary.env import Game
    out = {}
    g = Game.scenario(rep)
    try:
        for key, s in (("8", 480), ("10", 600)):
            if s * 24 > g.frame:
                g.step(s * 24 - g.frame)
            o = g.observe()
            me = next((p for p in o["players"] if p["race"] == 0), None)
            if me is None:
                break
            out["drones" + key] = sum(1 for u in o["units"] if u["owner"] == me["slot"] and u["type"] == Z.DRONE)
            out["supply" + key] = me["supply_used"]
    except Exception:  # noqa: BLE001  (a game over before 10:00)
        pass
    finally:
        g.close()
    return out


def game(rep: str) -> dict:
    from build_orders import extract_player
    from cmdcache import F, N, P, T, load_game
    from inventory import find_screp
    from label_all import terran_style
    rows = [json.loads(line) for line in open(rep[:-4] + ".records.jsonl", encoding="utf-8")]
    side = "Z"
    g = load_game(find_screp(None), Path(rep), hashlib.sha1(rep.encode()).hexdigest(),
                  Path(tempfile.gettempdir()) / "gary_answer_cmds")
    ps = {p["race"]: p for p in g["players"] if not p["observer"]}
    t_items = extract_player([c for c in g["cmds"] if c[P] == ps["T"]["id"]], "T")[0]
    zc = [c for c in g["cmds"] if c[P] == ps["Z"]["id"]]
    z_items = extract_player(zc, "Z")[0]
    spire = min((i["frame"] for i in z_items if i["name"] == "Spire"), default=None)
    scourge = min((c[F] for c in zc if c[T] in ("Train", "Unit Morph") and c[N] == "Scourge"), default=None)
    st = [r for r in rows if r.get("side") == side and r.get("kind") == "strategy_state" and r.get("directive") == DIRECTIVE]
    start = next((r["f"] for r in st if r.get("transition") in ("start", "observe_on")), None)
    goals = [r for r in rows if r.get("side") == side and r.get("kind") == "decision" and r.get("layer") == "macro"
             and str(r.get("by", "")).startswith(f"trunk: {DIRECTIVE}")]
    asks = Counter(r["choice"].split(" (")[0] for r in goals)
    # (a goal item asked and not yet had: from its first ask to its start, the trunk's fate record, or the game's end)
    fates = {}
    for r in rows:
        if r.get("side") == side and r.get("kind") == "fate" and r.get("fate") in ("started", "had"):
            fates.setdefault(str(r.get("item", "")).split(" (")[0], r["f"])
    end = max((r.get("f", 0) for r in rows), default=0)
    gas = sorted((r["f"], r.get("choice", "")) for r in rows if r.get("side") == side and r.get("kind") == "decision"
                 and r.get("layer") == "gas")
    hold = 0.0
    for item in asks:
        a = min(r["f"] for r in goals if r["choice"].split(" (")[0] == item)
        b = fates.get(item, end)
        run = best = 0.0
        prev, zero = a, None
        for f, ch in gas + [(b, None)]:
            if f < a:
                zero = ch is not None and ch.startswith("0 ")
                continue
            if f > b:
                f = b
            if zero:
                run += (f - prev) / 24
                best = max(best, run)
            else:
                run = 0.0
            prev = f
            zero = ch is not None and ch.startswith("0 ")
            if f >= b:
                break
        hold = max(hold, best)
    sel = [r for r in rows if r.get("side") == side and r.get("kind") == "branch_select" and r.get("branch") == DIRECTIVE
           and "p_pro" in r]
    style = next((r.get("choice") for r in rows if r.get("side") == side and r.get("layer") == "style"), None)
    return {"rep": rep, "plan": terran_style(t_items), "style": style,
            "spire": spire / 24 if spire is not None else None, "scourge": scourge / 24 if scourge is not None else None,
            "start": start / 24 if start is not None else None, "asks": dict(asks), "max_asks": max(asks.values(), default=0),
            "gas_hold": round(hold, 1), "levels": dict(Counter(r["backoff"] for r in sel)), **_resim(rep)}


def key(rep: str) -> tuple:
    return Path(rep).parent.name, Path(rep).stem.split("seed")[-1]


def _by(xs, t=BY) -> float | None:
    return round(float(np.mean([x is not None and x <= t for x in xs])), 3) if xs else None


def _med(xs):
    xs = [x for x in xs if x is not None]
    return round(float(np.median(xs)), 1) if xs else None


def arms(pair: str, pool) -> list[tuple[dict, dict]]:
    g, o = pair.split(":")
    reps = {n: {key(r): r for r in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep"))} for n, rnd in (("g", g), ("o", o))}
    keys = sorted(set(reps["g"]) & set(reps["o"]))
    gs = list(pool.map(game, [reps["g"][k] for k in keys]))
    os_ = list(pool.map(game, [reps["o"][k] for k in keys]))
    return list(zip(gs, os_))


def side_by_side(pairs: list[tuple[dict, dict]], plans: tuple) -> dict:
    ps = [(a, b) for a, b in pairs if a["plan"] in plans and b["plan"] in plans]
    out = {"pairs": len(ps)}
    for n, k in (("goals", 0), ("observe", 1)):
        xs = [p[k] for p in ps]
        out[n] = {"scourge_by_10": _by([x["scourge"] for x in xs]), "spire_by_10": _by([x["spire"] for x in xs]),
                  "scourge_median_s": _med([x["scourge"] for x in xs]), "spire_median_s": _med([x["spire"] for x in xs]),
                  "started": sum(x["start"] is not None and x["start"] <= BY for x in xs),
                  "start_median_s": _med([x["start"] for x in xs])}
    for k in ("drones8", "drones10", "supply10"):
        d = [a[k] - b[k] for a, b in ps if a.get(k) is not None and b.get(k) is not None]
        out[f"{k}_goals_minus_observe_median"] = _med(d)
    return out


def by_style(games: list[dict]) -> dict:
    out = {}
    for s in sorted({x["style"] for x in games}, key=lambda v: (v is None, v)):
        xs = [x for x in games if x["style"] == s]
        out[str(s)] = {"games": len(xs), "spire_by_10": _by([x["spire"] for x in xs]),
                       "scourge_by_10": _by([x["scourge"] for x in xs]), "spire_median_s": _med([x["spire"] for x in xs]),
                       "scourge_median_s": _med([x["scourge"] for x in xs])}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mech", nargs="+", default=[], help="GOALS:OBSERVE round pairs against a told-mech Terran")
    ap.add_argument("--bio", nargs="+", default=[], help="GOALS:OBSERVE round pairs against a told-bio Terran")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", default="runs/ceiling/zvt_drills.json")
    args = ap.parse_args()
    with ProcessPoolExecutor(args.workers) as pool:
        mech = [p for pr in args.mech for p in arms(pr, pool)]
        bio = [p for pr in args.bio for p in arms(pr, pool)]
    goals = [a for a, _ in mech + bio]
    out = {"mech_FS": side_by_side(mech, ("Factory and Starport",)), "mech_all": side_by_side(mech, MECH),
           "bio": side_by_side(bio, ("standard bio", "two-Barracks marines")),
           "plans": {"mech": dict(Counter((a["plan"] if a["plan"] == b["plan"] else "differ") for a, b in mech)),
                     "bio": dict(Counter((a["plan"] if a["plan"] == b["plan"] else "differ") for a, b in bio))},
           "health": {"goal_games": len(goals), "starts": sum(x["start"] is not None for x in goals),
                      "max_asks": max((x["max_asks"] for x in goals), default=0),
                      "items_asked_over_3": sum(1 for x in goals for v in x["asks"].values() if v > 3),
                      "gas_holds_over_90s": sum(1 for x in goals if x["gas_hold"] > 90),
                      "levels": dict(sum((Counter(x["levels"]) for p in mech + bio for x in p), Counter()))},
           "observe_by_style": {"mech": by_style([b for _, b in mech]), "bio": by_style([b for _, b in bio])},
           "games": [{"goals": a, "observe": b} for a, b in mech + bio]}
    Path(args.out).write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "games"}, indent=1, default=str))
    print(f"-> {args.out}")


if __name__ == "__main__":
    main()
