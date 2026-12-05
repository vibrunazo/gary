"""A trunk directive's drills, goals against observe (0 games of its own; docs/PVZ_TRUNK.md §9.2): per game of each
round, the enemy's trigger (e.g. Lurker Aspect, from its records' orders), the player's first answer unit (from its
records' orders), the directive's start and its items ordered as the trunk's goals, the branch reads' backoff levels,
and the player's workers and bank at a minute (the re-simulated replay); the rounds paired by map and seed.

    python -m eval.directive_drills --goals RD326g --observe RD326o --spire RD326s --directive PREP_VS_DEN \\
        --trigger "Lurker Aspect" --answer Observer --side P
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

WORKER = {"P": 64, "T": 7, "Z": 41}


def game(rep: str, side: str, directive: str, trigger: str, answer: str, at_s: int) -> dict:
    rows = [json.loads(l) for l in open(rep[:-4] + ".records.jsonl", encoding="utf-8")]
    enemy = next((r["side"] for r in rows if r.get("side") not in (side, None)), None)
    trig = min((r["f"] for r in rows if r.get("side") == enemy and r["kind"] == "order" and trigger in r.get("what", "")
                and r.get("fate") == "sent"), default=None)
    ans = min((r["f"] for r in rows if r.get("side") == side and r["kind"] == "order"
               and r.get("what", "").startswith(f"train {answer}") and r.get("fate") == "sent"), default=None)
    start = next((r for r in rows if r.get("side") == side and r["kind"] == "strategy_state"
                  and r.get("directive") == directive and r.get("transition") == "start"), None)
    goals = [r for r in rows if r.get("side") == side and r["kind"] == "decision" and r.get("layer") == "macro"
             and str(r.get("by", "")).startswith(f"trunk: {directive}")]
    items = Counter(r["choice"].split(" (")[0] for r in goals)
    sel = [r for r in rows if r.get("side") == side and r["kind"] == "branch_select" and r.get("branch") == directive
           and "p_pro" in r]
    out = {"trigger_f": trig, "answer_f": ans, "start_f": start["f"] if start else None,
           "goal_items": dict(items), "goal_first": {}, "reads": len(sel),
           "levels": dict(Counter(r["backoff"] for r in sel)), "on_reads": sum(r["chosen"] != "none" for r in sel),
           "first_on_f": min((r["f"] for r in sel if r["chosen"] != "none"), default=None)}
    for r in goals:
        out["goal_first"].setdefault(r["choice"].split(" (")[0], r["f"])
    # (option trunkretry's records: the asks again with their try in a row, the pauses, the spots avoided; without it,
    # an item's asks in a row are its asks: asked only while lacking)
    again = [r for r in rows if r.get("side") == side and r["kind"] == "fate" and r.get("fate") == "asked again"]
    out["paused"] = [r["item"] for r in rows if r.get("side") == side and r["kind"] == "fate" and r.get("fate") == "paused"]
    out["avoided"] = sum(1 for r in rows if r.get("side") == side and r["kind"] == "order" and r.get("fate") == "avoided")
    out["max_in_a_row"] = max((r["attempt"] for r in again), default=1 if goals else 0) if again or out["paused"] \
        else max(items.values(), default=0)
    try:
        from macro_dataset import RACES, game_arrays, run_resim
        lines = run_resim(str(Path(rep).resolve()))
        header = next(r for r in lines if r["type"] == "header")
        d = game_arrays(lines)
        races = {p["slot"]: RACES.get(p["race"]) for p in header["players"]}
        i = next(k for k, sl in enumerate(d["slots"]) if races.get(sl) == side)
        t = min(at_s, len(d["frames"]) - 1)
        out["workers"] = int(d["units"][t, i, WORKER[side], 0])
        out["bank"] = int(d["eco"][t, i, 0] + d["eco"][t, i, 1])
    except Exception:  # noqa: BLE001
        out["workers"] = out["bank"] = None
    return out


def enemy_plan(rep: str, side: str, matchup: str = "PvZ") -> str:
    """The enemy's plan's tech part by the pros' rule on the replay's commands (taxonomy/label_all.py)."""
    import hashlib
    import tempfile
    sys.path.insert(0, str(REPO / "taxonomy"))
    from build_orders import extract_player
    from cmdcache import P, load_game
    from inventory import find_screp
    from label_all import protoss_plan, terran_plan, zerg_plan
    g = load_game(find_screp(None), Path(rep), hashlib.sha1(rep.encode()).hexdigest(), Path(tempfile.gettempdir()) / "gary_answer_cmds")
    ps = {p["race"]: p for p in g["players"] if not p["observer"]}
    enemy = next(r for r in ps if r != side)
    items = {r: extract_player([c for c in g["cmds"] if c[P] == ps[r]["id"]], r)[0] for r in ps}
    dur = max((x["t"] for r in items for x in items[r]), default=0)
    plan = zerg_plan({"items": items[enemy], "duration_s": dur}, matchup) if enemy == "Z" else None
    return (plan or "other").split(",")[-1].strip()


def guardrail(rounds: dict, side: str, directive: str, trigger: str, answer: str, den: tuple) -> dict:
    """Part B (§10.2): per arm and enemy plan, the directive's starts, the answer unit by 12:00 and its median time."""
    out = {}
    for arm, rnd in rounds.items():
        games = [(r, game(r, side, directive, trigger, answer, 600), enemy_plan(r, side))
                 for r in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep"))]
        by = {}
        for plan in sorted({p for _, _, p in games}):
            g = [x for _, x, p in games if p == plan]
            ans = [x["answer_f"] / 24 for x in g if x["answer_f"] is not None]
            by[plan] = {"games": len(g), "started": sum(1 for x in g if x["start_f"] is not None),
                        "answer_by_12": round(float(np.mean([x["answer_f"] is not None and x["answer_f"] <= 12 * 1440 for x in g])), 3),
                        "answer_median_s": float(np.median(ans)) if ans else None}
        dg = [x for _, x, p in games if p in den]
        ans = [x["answer_f"] / 24 for x in dg if x["answer_f"] is not None]
        starts = [x for _, x, _ in games if x["start_f"] is not None]
        out[arm] = {"by_plan": by, "den_games": len(dg),
                    "den_answer_by_12": round(float(np.mean([x["answer_f"] is not None and x["answer_f"] <= 12 * 1440 for x in dg])), 3) if dg else None,
                    "den_answer_median_s": float(np.median(ans)) if ans else None,
                    "starts": len(starts),
                    "starts_all_items_240s": sum(1 for x in starts if all(
                        it in x["goal_first"] and x["goal_first"][it] - x["start_f"] <= 240 * 24
                        or (x["answer_f"] is not None and it == answer and x["answer_f"] - x["start_f"] <= 240 * 24)
                        for it in ("Robotics Facility", "Observatory", "Observer"))),
                    "max_goal_asks": max((max(x["goal_items"].values(), default=0) for x in starts), default=0),
                    "max_in_a_row": max((x["max_in_a_row"] for x in starts), default=0),
                    "paused": sum(len(x["paused"]) for x in starts), "avoided": sum(x["avoided"] for x in starts),
                    "read_levels": dict(sum((Counter(x["levels"]) for _, x, _ in games), Counter())),
                    "per_game": {f"{Path(r).parent.name}/{Path(r).stem[-4:]}": {"plan": p, "start_f": x["start_f"],
                                                                                "answer_f": x["answer_f"]} for r, x, p in games}}
        print(arm, json.dumps({k: v for k, v in out[arm].items() if k != "per_game"}))
    return out


def key(rep: str) -> tuple:
    return Path(rep).parent.name, Path(rep).stem.split("seed")[-1]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--goals")
    ap.add_argument("--observe")
    ap.add_argument("--spire")
    ap.add_argument("--directive", default="PREP_VS_DEN")
    ap.add_argument("--trigger", default="Lurker Aspect")
    ap.add_argument("--answer", default="Observer")
    ap.add_argument("--side", default="P")
    ap.add_argument("--items", nargs="*", default=["Robotics Facility", "Observatory", "Observer"])
    ap.add_argument("--at", type=int, default=600, help="seconds: the workers and bank compared")
    ap.add_argument("--window", type=int, default=240, help="s: every item ordered within this of the start")
    ap.add_argument("--out")
    ap.add_argument("--guardrail", nargs=2, metavar=("TRUNK_ROUND", "BASE_ROUND"),
                    help="Part B: the directive's starts and the answer by the enemy's plan in two rounds")
    args = ap.parse_args()
    if args.guardrail:
        rep = guardrail({"trunk": args.guardrail[0], "base": args.guardrail[1]}, args.side, args.directive, args.trigger,
                        args.answer, ("lurker first", "hydralisks"))
        out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"guardrail_{args.guardrail[0]}_{args.guardrail[1]}.json"
        out.write_text(json.dumps(rep, indent=1), encoding="utf-8")
        print(f"-> {out}")
        return
    arms = {}
    for name, rnd in (("goals", args.goals), ("observe", args.observe)):
        arms[name] = {key(r): game(r, args.side, args.directive, args.trigger, args.answer, args.at)
                      for r in glob.glob(str(REPO / "runs" / "league" / rnd / "*" / "*.rep"))}
    keys = sorted(set(arms["goals"]) & set(arms["observe"]))
    lurk = [k for k in keys if arms["goals"][k]["trigger_f"] is not None and arms["observe"][k]["trigger_f"] is not None]
    rep = {"paired_games": len(keys), "trigger_games": len(lurk)}
    for name in ("goals", "observe"):
        g = [arms[name][k] for k in lurk]
        by = lambda m: round(float(np.mean([x["answer_f"] is not None and x["answer_f"] <= m * 1440 for x in g])), 3)
        after = [(x["answer_f"] - x["trigger_f"]) / 24 for x in g if x["answer_f"] is not None and x["answer_f"] >= x["trigger_f"]]
        before = sum(1 for x in g if x["answer_f"] is not None and x["answer_f"] < x["trigger_f"])
        rep[name] = {"answer_by_12": by(12), "answer_by_15": by(15), "answer_by_end": round(float(np.mean([x["answer_f"] is not None for x in g])), 3),
                     "answer_after_trigger_median_s": float(np.median(after)) if after else None,
                     "answer_before_trigger": before, "never": sum(1 for x in g if x["answer_f"] is None),
                     "started": sum(1 for x in g if x["start_f"] is not None),
                     "start_median_s": float(np.median([x["start_f"] / 24 for x in g if x["start_f"] is not None])) if any(x["start_f"] for x in g) else None,
                     "first_on_median_s": float(np.median([x["first_on_f"] / 24 for x in g if x["first_on_f"]])) if any(x["first_on_f"] for x in g) else None,
                     "trigger_median_s": float(np.median([x["trigger_f"] / 24 for x in g]))}
    # goal health (the goals arm, every game)
    gg = list(arms["goals"].values())
    starts = [x for x in gg if x["start_f"] is not None]
    full = [x for x in starts if all(it in x["goal_first"] and x["goal_first"][it] - x["start_f"] <= args.window * 24
                                     for it in args.items)]
    loops = [x for x in gg if any(v > 1 for v in x["goal_items"].values())]
    lv = Counter()
    for arm in arms.values():
        for x in arm.values():
            lv.update(x["levels"])
    dw = [arms["goals"][k]["workers"] - arms["observe"][k]["workers"] for k in keys
          if arms["goals"][k]["workers"] is not None and arms["observe"][k]["workers"] is not None]
    db = [arms["goals"][k]["bank"] - arms["observe"][k]["bank"] for k in keys
          if arms["goals"][k]["bank"] is not None and arms["observe"][k]["bank"] is not None]
    rep["health"] = {"starts": len(starts), "all_items_within_window": len(full), "loops": len(loops),
                     "loop_games": [dict(x["goal_items"]) for x in loops][:4],
                     "max_in_a_row": max((x["max_in_a_row"] for x in gg), default=0),
                     "over_4_in_a_row": sum(1 for x in gg if x["max_in_a_row"] > 4),
                     "max_goal_asks": max((max(x["goal_items"].values(), default=0) for x in gg), default=0),
                     "paused": sum(len(x["paused"]) for x in gg), "avoided": sum(x["avoided"] for x in gg),
                     "read_levels": dict(lv), "workers_goals_minus_observe_median": float(np.median(dw)) if dw else None,
                     "bank_goals_minus_observe_median": float(np.median(db)) if db else None}
    if args.spire:
        sg = [game(r, args.side, args.directive, args.trigger, args.answer, args.at)
              for r in glob.glob(str(REPO / "runs" / "league" / args.spire / "*" / "*.rep"))]
        rep["spire"] = {"games": len(sg), "started": sum(1 for x in sg if x["start_f"] is not None),
                        "start_s": [x["start_f"] / 24 for x in sg if x["start_f"] is not None],
                        "enemy_trigger_games": sum(1 for x in sg if x["trigger_f"] is not None)}
    rep["per_game"] = {f"{k[0]}/{k[1]}": {n: {f: arms[n][k][f] for f in ("trigger_f", "answer_f", "start_f", "first_on_f")}
                                          for n in arms} for k in keys}
    print(json.dumps({k: v for k, v in rep.items() if k != "per_game"}, indent=1))
    out = Path(args.out) if args.out else REPO / "runs" / "ceiling" / f"drills_{args.goals}_{args.observe}.json"
    out.write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
