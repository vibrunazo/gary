"""Task 40b-2's scorecard (docs/EARLY_DEFENSE_AUDIT.md §8): the rush drills, the macro guardrails, the mirrors and the
Steamhammer games, read from each game's records, one player at a time, against the paired baseline.

A game's player is its side's (A: --vs, B: --zerg; in a mirror both are the same race and the records' slot tells them
apart: side A the lower slot, eval/match.py). Per game:

  early_loss     §1's: eliminated before 8:00 (not by its own gg), or its workers down to half their running peak
                 between the door and 8:00 (eval/early_defense_audit.py rows_view, collapse_at)
  workers_6/_8   the workers its last macro decision by 6:00 / 8:00 saw
  hall2_s        its second town hall's first placement order (the records' orders; a Zerg's macro Hatchery counts)
  pulls_8        the pull rule's pulls by 8:00, and the first's time
  alarm          the Zerg's alarm (gary/agent/zerg_posture.py): its starts by 12:00, and the share of its macro
                 decisions to 10:00 made while it was on
  opp_class      the opponent's rush class (eval/early_defense_audit.py rush_class), from the replay's commands
  walk           --walk: the game replayed to 8:00 (gary.env Game.scenario): the player's workers lost by then, and of the
                 ones the pull rule had sent, those lost more than WALK_TILES from every finished town hall of its (on
                 the walk to an empty natural, or at it)

    python -m eval.rush_drills --arm TR40b --base TR40a --side A --walk --out TR40b.json
    python -m eval.rush_drills --arm ZR40b --base ZR40a --side B
    python -m eval.rush_drills --bench runs/bench/R6_gt1dev_pullfix --bench-base runs/bench/R6_gt1dev
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import priority  # noqa: E402
from eval.early_defense_audit import EARLY_LOSS_S, collapse_at, rows_view  # noqa: E402

HALL_PLACE = ("place Command Center", "place Nexus", "place Hatchery")
ALARM_TO_S = 12 * 60
SHARE_TO_S = 10 * 60
WALK_TILES = 10
RACE_OF = {"gt": "T", "gp": "P", "gz": "Z"}


# --- one player's rows (pure: tests/test_rush_drills.py) -------------------------------------------------------------

def side_rows(rows: list[dict], race: str, side: str) -> list[dict]:
    """One player's records rows: its race's, and in a mirror (rows carry a slot) side A's lower slot or B's higher."""
    mine = [r for r in rows if r.get("side") == race and "f" in r]
    slots = sorted({r["slot"] for r in mine if "slot" in r})
    if len(slots) < 2:
        return mine
    want = slots[0] if side == "A" else slots[-1]
    return [r for r in mine if r.get("slot") == want]


def hall2_s(rows: list[dict]) -> float | None:
    f = next((r["f"] for r in rows if r.get("kind") == "order" and r.get("fate") == "sent"
              and str(r.get("what", "")).startswith(HALL_PLACE)), None)
    return None if f is None else round(f / 24, 1)


def alarm(rows: list[dict]) -> dict:
    spans, on = [], None
    for r in rows:
        if r.get("kind") != "decision" or r.get("layer") != "posture":
            continue
        if r.get("choice") == "alarm on" and on is None:
            on = r["f"]
        elif r.get("choice") == "alarm off" and on is not None:
            spans.append((on, r["f"]))
            on = None
    if on is not None:
        spans.append((on, ALARM_TO_S * 24))
    macro = [r["f"] for r in rows if r.get("kind") == "decision" and r.get("layer") == "macro" and r["f"] <= SHARE_TO_S * 24]
    inside = sum(1 for f in macro if any(a <= f < b for a, b in spans))
    return {"starts": sum(1 for a, _ in spans if a <= ALARM_TO_S * 24),
            "first_s": round(spans[0][0] / 24) if spans else None,
            "share": round(inside / len(macro), 3) if macro else None}


def score(rows: list[dict], side: str, result: str, end_s: float | None, conceded: bool) -> dict:
    """One player's measures from its rows; result is its own: won, lost or time."""
    v = rows_view(rows, side)
    early = result == "lost" and end_s is not None and end_s <= EARLY_LOSS_S
    pulls = [r["f"] for r in rows if r.get("kind") == "note" and str(r.get("text", "")).startswith("pulls workers")
             and r["f"] <= EARLY_LOSS_S * 24]
    return {"early_loss": bool((early and not conceded) or v.get("collapse_s") is not None),
            "eliminated_s": round(end_s) if early else None, "collapse_s": v.get("collapse_s"),
            "workers_6": v["workers_at"][6], "workers_8": v["workers_at"][8], "workers_peak_8": v["workers_peak_8"],
            "hall2_s": hall2_s(rows), "pulls_8": len(pulls), "pull_first_s": round(pulls[0] / 24) if pulls else None,
            "alarm": alarm(rows), "door_s": v.get("door_s"), "door": v.get("door"),
            "army_at_door": v.get("army_at_door"), "window": v.get("window")}


def walk_deaths(track: dict, halls_at: dict, pulled: set) -> dict:
    """track: worker tag -> (last frame seen, x, y, died); halls_at: frame -> [(x, y)] of its finished town halls then.
    The workers lost, and the pulled ones lost more than WALK_TILES from every finished hall."""
    lost = [t for t, (_, _, _, died) in track.items() if died]
    away = []
    for t in lost:
        if t not in pulled:
            continue
        f, x, y, _ = track[t]
        halls = halls_at.get(f, [])
        if not halls or min(math.dist((x, y), h) for h in halls) > WALK_TILES * 32:
            away.append(t)
    return {"workers_lost_8": len(lost), "pulled_lost_8": sum(1 for t in lost if t in pulled), "walk_lost_8": len(away)}


# --- games ----------------------------------------------------------------------------------------------------------

def round_games(rnd: str, side: str) -> list[dict]:
    meta = json.loads((REPO / "runs" / "league" / rnd / "round.json").read_text(encoding="utf-8"))
    me = meta["terran"] if side == "A" else meta["b"]
    opp = meta["b"] if side == "A" else meta["terran"]
    out = []
    for g in meta["games"]:
        if g.get("result") == "error":
            continue
        rep = REPO / "runs" / "league" / rnd / g["map"] / Path(str(g.get("replay") or "").replace("\\", "/")).name
        res = g["result"] if side == "A" else {"won": "lost", "lost": "won"}.get(g["result"], g["result"])
        out.append({"source": rnd, "side": side, "gary": me, "opponent": opp, "race": RACE_OF[me[:2]],
                    "opp_race": RACE_OF[opp[:2]], "map": g["map"], "seed": g.get("seed"), "result": res,
                    "conceded": g.get("gg") == side and res == "lost", "replay": str(rep), "frames": None})
    return out


def bench_games(d: str) -> list[dict]:
    out = []
    for line in open(Path(d) / "summary.jsonl", encoding="utf-8"):
        s = json.loads(line)
        out.append({"source": Path(d).name, "side": "A", "gary": s["gary"], "opponent": f"{s['bot']}:{s.get('bot_opening')}",
                    "race": s["race"], "opp_race": s["bot_race"], "map": s["map"], "seed": s.get("seed"),
                    "bot_opening": s.get("bot_opening"),
                    "result": {"win": "won", "loss": "lost"}.get(s["result"], "time"), "conceded": False,
                    "replay": str(Path(d) / f"{s['game']}.rep"), "frames": s.get("frames")})
    return out


def _pov_end(rep: str) -> float | None:
    from eval.early_defense_audit import _pov_end as end
    return end(rep)


def _walk(g: dict, rows: list[dict]) -> dict:
    from gary.env import Game
    from gary.race import Race
    r = Race.of(g["race"])
    pulled = {t for x in rows if x.get("kind") == "order" and x.get("by") == "rule:pull" and x["f"] <= EARLY_LOSS_S * 24
              for t in x.get("units") or []}
    game = Game.scenario(g["replay"])
    try:
        units = game.observe()["units"]
        owners = sorted({u["owner"] for u in units if u["type"] in r.town_halls and u["owner"] != 11})
        if not owners:
            return {"error": "no hall"}
        slot = owners[0] if g["side"] == "A" or len(owners) == 1 else owners[-1]
        track, halls_at = {}, {}
        end = min(EARLY_LOSS_S * 24, int((g.get("end_s") or EARLY_LOSS_S) * 24))
        f = 0
        while f < end:
            step = min(12, end - f)
            game.step(step)
            f = game.frame
            units = game.observe()["units"]
            mine = {u["tag"]: u for u in units if u["owner"] == slot}
            halls_at[f] = [(u["x"], u["y"]) for u in mine.values() if u["type"] in r.town_halls and u["completed"]]
            for t, (lf, x, y, died) in list(track.items()):
                if not died and t not in mine:
                    track[t] = (lf, x, y, True)
            for t, u in mine.items():
                if u["type"] == r.worker:
                    track[t] = (f, u["x"], u["y"], False)
            if game.frame >= end or f == 0:
                break
        return walk_deaths(track, halls_at, pulled)
    finally:
        game.close()


def read_game(job: tuple) -> dict:
    g, walk = job
    from eval.early_defense_audit import replay_items, rush_class
    rec = Path(g["replay"][:-4] + ".records.jsonl")
    if not Path(g["replay"]).exists() or not rec.exists():
        return {**g, "error": "no replay or records"}
    rows = side_rows([json.loads(line) for line in open(rec, encoding="utf-8") if line.strip()], g["race"], g["side"])
    g["end_s"] = g["frames"] / 24 if g.get("frames") else _pov_end(g["replay"])
    g.update(score(rows, g["race"], g["result"], g["end_s"], g["conceded"]))
    if g["race"] != g["opp_race"]:
        try:
            items = replay_items(g["replay"])
            mine, theirs = items.get(g["race"], []), items.get(g["opp_race"], [])
            g["opp_class"] = rush_class(theirs, g["opp_race"], mine, g["race"])
            g["own_class"] = rush_class(mine, g["race"], theirs, g["opp_race"])
        except Exception as e:  # noqa: BLE001
            g["opp_class"] = f"error: {e}"
    if walk and g["race"] in ("T", "P") and g["pulls_8"]:
        try:
            g["walk"] = _walk(g, rows)
        except Exception as e:  # noqa: BLE001
            g["walk"] = {"error": str(e)}
    return g


def read(games: list[dict], walk: bool, workers: int) -> list[dict]:
    with ProcessPoolExecutor(workers) as ex:
        return list(ex.map(read_game, [(g, walk) for g in games]))


# --- the summary ----------------------------------------------------------------------------------------------------

def _med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def summary(G: list[dict]) -> dict:
    ok = [g for g in G if "error" not in g]
    walks = [g["walk"] for g in ok if isinstance(g.get("walk"), dict) and "error" not in g["walk"]]
    return {"games": len(ok), "early_losses": sum(g["early_loss"] for g in ok),
            "won": sum(g["result"] == "won" for g in ok), "lost": sum(g["result"] == "lost" for g in ok),
            "workers_6": _med([g["workers_6"] for g in ok]), "workers_8": _med([g["workers_8"] for g in ok]),
            "hall2_s": _med([g["hall2_s"] for g in ok]), "no_hall2": sum(g["hall2_s"] is None for g in ok),
            "games_pulled_8": sum(1 for g in ok if g["pulls_8"]),
            "alarm_starts": sum(g["alarm"]["starts"] for g in ok),
            "alarm_share": _med([g["alarm"]["share"] for g in ok]),
            "workers_lost_8": sum(w["workers_lost_8"] for w in walks), "pulled_lost_8": sum(w["pulled_lost_8"] for w in walks),
            "walk_lost_8": sum(w["walk_lost_8"] for w in walks), "walk_games": len(walks),
            "opp_class": dict(sorted({c: sum(g.get("opp_class") == c for g in ok) for c in {g.get("opp_class") for g in ok}}.items(),
                                     key=lambda kv: -kv[1])),
            "own_class": dict(sorted({c: sum(g.get("own_class") == c for g in ok) for c in {g.get("own_class") for g in ok}}.items(),
                                     key=lambda kv: -kv[1]))}


def paired(arm: list[dict], base: list[dict]) -> dict:
    """The arm's games against the baseline's on the same map and seed (bench games: the same seed and the bot's opening)."""
    key = (lambda g: (g["map"], g["seed"], g.get("bot_opening")))
    b = {key(g): g for g in base if "error" not in g}
    pairs = [(g, b[key(g)]) for g in arm if "error" not in g and key(g) in b]

    def diff(k):
        d = [x[k] - y[k] for x, y in pairs if x[k] is not None and y[k] is not None]
        return {"n": len(d), "median": _med(d), "mean": round(sum(d) / len(d), 2) if d else None}
    return {"n": len(pairs), "workers_8": diff("workers_8"), "workers_6": diff("workers_6"), "hall2_s": diff("hall2_s"),
            "early_both": sum(x["early_loss"] and y["early_loss"] for x, y in pairs),
            "early_arm_only": sum(x["early_loss"] and not y["early_loss"] for x, y in pairs),
            "early_base_only": sum(y["early_loss"] and not x["early_loss"] for x, y in pairs),
            "result": {"better": sum(_rank(x) > _rank(y) for x, y in pairs),
                       "worse": sum(_rank(x) < _rank(y) for x, y in pairs)}}


def _rank(g: dict) -> int:
    return {"won": 2, "time": 1, "lost": 0}[g["result"]]


def line(g: dict) -> str:
    w = g.get("walk") or {}
    door = g.get("door") or {}
    return (f"  {g['map'][:18]:18} {g['seed']!s:>5} {g.get('bot_opening') or '':22.22} {g['result']:5} "
            f"{'EARLY' if g['early_loss'] else '     '} end {g['end_s'] or 0:5.0f} w6 {g['workers_6']!s:>3} "
            f"w8 {g['workers_8']!s:>3} hall2 {g['hall2_s']!s:>6} opp {g.get('opp_class') or '-':11} "
            f"door {g['door_s'] or 0:4.0f}s {door.get('supply')!s:>4} pulls {g['pulls_8']:2} "
            f"(first {g['pull_first_s']!s:>4}) collapse {g['collapse_s'] and round(g['collapse_s'])!s:>4} "
            f"alarm {g['alarm']['starts']}/{g['alarm']['share']} lost {w.get('workers_lost_8', '-')!s:>2}"
            f"/pulled {w.get('pulled_lost_8', '-')!s:>2}/walk {w.get('walk_lost_8', '-')!s:>2}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arm", nargs="*", default=[], help="the arm's league rounds")
    ap.add_argument("--base", nargs="*", default=[], help="the baseline's league rounds (the same maps and seeds)")
    ap.add_argument("--side", default="A", choices=("A", "B"), help="the player read: side A (--vs) or B (--zerg)")
    ap.add_argument("--bench", nargs="*", default=[], help="the arm's Steamhammer folders (eval/external_bench.py)")
    ap.add_argument("--bench-base", nargs="*", default=[], help="the baseline's Steamhammer folders")
    ap.add_argument("--walk", action="store_true", help="replay games with pulls to count the workers lost")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", type=Path)
    priority.add_argument(ap)
    args = ap.parse_args()
    priority.apply(args.priority)
    arm = [g for r in args.arm for g in round_games(r, args.side)] + [g for d in args.bench for g in bench_games(d)]
    base = [g for r in args.base for g in round_games(r, args.side)] + [g for d in args.bench_base for g in bench_games(d)]
    A, B = read(arm, args.walk, args.workers), read(base, args.walk, args.workers) if base else []
    out = {"arm": {"rounds": args.arm + args.bench, "summary": summary(A), "games": A}}
    if B:
        out["base"] = {"rounds": args.base + args.bench_base, "summary": summary(B), "games": B}
        out["paired"] = paired(A, B)
    for k in ("base", "arm"):
        if k in out:
            print(f"{k} {' '.join(out[k]['rounds'])} ({(A if k == 'arm' else B)[0]['gary'] if (A if k == 'arm' else B) else ''})")
            print("  " + json.dumps(out[k]["summary"]))
            for g in sorted(out[k]["games"], key=lambda g: (g["map"], g["seed"] or 0, g.get("bot_opening") or "")):
                print(line(g) if "error" not in g else f"  {g['map']} {g['seed']} {g['error']}")
    if "paired" in out:
        print("paired " + json.dumps(out["paired"]))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
