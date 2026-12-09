"""Early rush and cheese defense, audited with 0 new games (docs/EARLY_DEFENSE_AUDIT.md, Task 40a).

One rush classifier and one set of defender measures, from build-order items (ingest/build_orders.py items:
name, t in seconds, conf), applied the same way to the pros (data/interim/build_orders.jsonl: modern, held-out
games only) and to Gary's games (both players' items from the replay's commands, as eval/directive_drills.py
enemy_plan). For Gary's games the records (gary/agent/sightings.py "seen", the macro decisions with their odds and
inputs, the posture's decisions, the pull rule's notes) add what Gary saw and when, and what it chose then.

The rush classes (the attacker's own items; a definition for this audit, not a pass bar; the cut-offs set on
Steamhammer's named openings, whose pools are ordered at 36 s (4 pool), 42 s (6 pool), 54-55 s (9 pool), 66 s
(overpool) and 84 s or later (12 pool, macro)):

  Z  pool_4      Spawning Pool by POOL_4_S, before any second Hatchery
     pool_9      Spawning Pool by POOL_9_S, before any second Hatchery
     ling_flood  any other opening with LINGS_3 Zerglings or more by 3:00, or LINGS_4 by 4:00 (each order: 2 lings)
  T  rax_rush    a second Barracks by RAX2_S with no Refinery by NOGAS_S, or FIGHTERS_RUSH or more fighters by 3:30
                 with no second Command Center by 4:00 (BBS, proxy BBS, 11 Rax all-ins)
     bunker_rush a Bunker by BUNKER_RUSH_S against an opponent that isn't rushing itself (a Bunker at the enemy's natural)
  P  gate_rush   a second Gateway by GATE2_S with no Assimilator by NOGAS_S, or ZEALOTS_RUSH or more Zealots by 3:30
                 with no second Nexus by 4:00

Everything else is "macro" (the baseline). The defender's measures (its own items): its first static defense
(Bunker, Photon Cannon, Creep Colony), first fighter, fighters ordered by 3:30 and 4:30, workers ordered 2:00-5:00,
the second town hall, the first gas and the first tech building, cancels by 5:00; the result and the game's length.
An early loss (Gary's games): eliminated before 8:00 (not by its own gg), or its workers down to half the most it had
before, at any moment from the door to 8:00 (collapse_at).

    python -m eval.early_defense_audit pros  --out runs/t40a/pros.json
    python -m eval.early_defense_audit gary  --rounds T36Da T36Db ... --bench runs/t39b/B003_tvz ... --out runs/t40a/gary.json
    python -m eval.early_defense_audit report --pros runs/t40a/pros.json --gary runs/t40a/gary.json
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

POOL_4_S, POOL_9_S = 45, 70
LINGS_3, LINGS_4 = 12, 16
RAX2_S, GATE2_S, NOGAS_S = 120, 150, 150
FIGHTERS_RUSH, ZEALOTS_RUSH = 8, 4
BUNKER_RUSH_S = 150
EARLY_LOSS_S = 8 * 60
TWO_PLAYER = ("Odyssey", "Colorless")   # the 2-player maps of the 8 (the other six have 4 starts)
DOORSTEP_TILES = 10                  # enemy fighters this close to one of the player's buildings: at the door
WINDOW_S = (-30, 90)                 # the macro decisions read around the doorstep moment

WORKERS = {"SCV", "Probe", "Drone"}
HALLS = {"T": "Command Center", "P": "Nexus", "Z": "Hatchery"}
GAS = {"T": "Refinery", "P": "Assimilator", "Z": "Extractor"}
STATIC = {"T": {"Bunker"}, "P": {"Photon Cannon"}, "Z": {"Creep Colony", "Sunken Colony"}}
TECH = {"T": {"Factory", "Academy"}, "P": {"Cybernetics Core", "Citadel of Adun", "Stargate", "Robotics Facility"},
        "Z": {"Lair", "Hydralisk Den", "Spire"}}
FIGHTERS = {"T": {"Marine", "Firebat", "Vulture", "Medic", "Goliath", "Siege Tank"},
            "P": {"Zealot", "Dragoon", "Dark Templar", "Corsair"},
            "Z": {"Zergling", "Hydralisk", "Mutalisk"}}
RUSH_BUILDING = {"Z": {"Spawning Pool"}, "T": {"Barracks"}, "P": {"Gateway"}}
KEPT = ("ordered", "confirmed")

# the macro choices by kind, for the decisions around the doorstep
CATEGORY = {**{w: "worker" for w in WORKERS}, "expand": "expand", **{h: "expand" for h in HALLS.values()},
            "Supply Depot": "supply", "Pylon": "supply", "Overlord": "supply",
            "Bunker": "static", "Photon Cannon": "static", "Creep Colony": "static", "Sunken Colony": "static",
            "Barracks": "production", "Gateway": "production",
            **{u: "army" for us in FIGHTERS.values() for u in us}, "Zergling (alarm)": "army"}
for _r in TECH.values():
    CATEGORY.update({t: "tech" for t in _r})
CATEGORY.update({g: "gas" for g in GAS.values()})


def category(choice: str | None) -> str:
    if not choice:
        return "none"
    c = choice.split(" (")[0]
    return CATEGORY.get(c, CATEGORY.get(choice, "other"))


# --- the rush classes and the defender's measures (pure: tests/test_early_defense_audit.py) ------------------------

def _kept(items: list[dict]) -> list[dict]:
    return [i for i in items if i.get("conf") in KEPT]


def first(items: list[dict], names, nth: int = 1) -> float | None:
    names = {names} if isinstance(names, str) else set(names)
    ts = sorted(i["t"] for i in _kept(items) if i["name"] in names)
    return ts[nth - 1] if len(ts) >= nth else None


def count_by(items: list[dict], names, when: float) -> int:
    names = {names} if isinstance(names, str) else set(names)
    return sum(1 for i in _kept(items) if i["name"] in names and i["t"] <= when)


def lings_by(items: list[dict], when: float) -> int:
    return 2 * count_by(items, "Zergling", when)


def rush_class(items: list[dict], race: str, opp_items: list[dict] | None = None, opp_race: str | None = None) -> str:
    never = 9e9
    if race == "Z":
        pool = first(items, "Spawning Pool") or never
        hatch = first(items, "Hatchery") or never
        if pool <= POOL_4_S and pool < hatch:
            return "pool_4"
        if pool <= POOL_9_S and pool < hatch:
            return "pool_9"
        if lings_by(items, 180) >= LINGS_3 or lings_by(items, 240) >= LINGS_4:
            return "ling_flood"
    elif race == "T":
        no_hall = (first(items, "Command Center") or never) > 240
        if ((first(items, "Barracks", 2) or never) <= RAX2_S and (first(items, "Refinery") or never) > NOGAS_S) or                 (count_by(items, FIGHTERS["T"], 210) >= FIGHTERS_RUSH and no_hall):
            return "rax_rush"
        if (first(items, "Bunker") or never) <= BUNKER_RUSH_S and                 (opp_items is None or rush_class(opp_items, opp_race) == "macro"):
            return "bunker_rush"
    elif race == "P":
        no_hall = (first(items, "Nexus") or never) > 240
        if ((first(items, "Gateway", 2) or never) <= GATE2_S and (first(items, "Assimilator") or never) > NOGAS_S) or                 (count_by(items, "Zealot", 210) >= ZEALOTS_RUSH and no_hall):
            return "gate_rush"
    return "macro"


def reactions(items: list[dict], race: str) -> dict:
    fighters = FIGHTERS[race]
    per = (lambda n: 2 * n) if race == "Z" else (lambda n: n)
    return {
        "static": first(items, STATIC[race]),
        "fighter": first(items, fighters),
        "fighters_210": per(count_by(items, fighters, 210)),
        "fighters_270": per(count_by(items, fighters, 270)),
        "workers_2_5": count_by(items, WORKERS, 300) - count_by(items, WORKERS, 120),
        "hall2": first(items, HALLS[race]),
        "gas": first(items, GAS[race]),
        "tech": first(items, TECH[race]),
        "cancels_5": sum(1 for i in items if i.get("conf") == "cancelled?" and i["t"] <= 300),
    }


# --- the pros -------------------------------------------------------------------------------------------------------

def pros(out: Path, path: Path) -> None:
    sha_re = re.compile(r'"sha1": "([0-9a-f]{8})')
    by_sha: dict[str, list[dict]] = defaultdict(list)
    n = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = sha_re.search(line, 0, 80)
            if not m or int(m.group(1), 16) % 10 != 0:       # held-out only (train/belief.py held_out)
                continue
            r = json.loads(line)
            if not (r.get("source") == "cwal" or "cwal" in str(r.get("rel_path"))):   # taxonomy/label_all.py is_modern
                continue
            n += 1
            by_sha[r["sha1"]].append({"race": r["race"], "matchup": r["matchup"], "won": r["won"], "map": r["map"],
                                      "duration_s": r["duration_s"], "react": reactions(r["items"], r["race"]),
                                      "items": [i for i in r["items"] if i["t"] <= 300 and i["name"] not in WORKERS]})
    games = []
    for sha, ps in by_sha.items():
        if len(ps) != 2:
            continue
        for d, a in ((ps[0], ps[1]), (ps[1], ps[0])):
            games.append({"sha1": sha, "defender": d["race"], "attacker": a["race"],
                          "class": rush_class(a["items"], a["race"], d["items"], d["race"]),
                          "won": d["won"], "duration_s": d["duration_s"], "react": d["react"],
                          "attacker_react": a["react"], "map": d["map"]})
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"rows": n, "games": games}), encoding="utf-8")
    print(f"{n} held-out modern rows, {len(games)} defender-games")


# --- Gary's games ---------------------------------------------------------------------------------------------------

def _clock(s: float | None) -> str:
    return "-" if s is None else f"{int(s // 60)}:{int(s % 60):02d}"


def replay_items(rep: str) -> dict:
    """Both players' build items from the replay's commands, by race (mirrors: by player name order)."""
    import hashlib
    import tempfile
    from build_orders import extract_player
    from cmdcache import P, load_game
    from inventory import find_screp
    g = load_game(find_screp(None), Path(rep), hashlib.sha1(rep.encode()).hexdigest(),
                  Path(tempfile.gettempdir()) / "gary_answer_cmds")
    out = {}
    for p in g["players"]:
        if p["observer"]:
            continue
        out[p["race"] if p["race"] not in out else p["race"] + "2"] = \
            extract_player([c for c in g["cmds"] if c[P] == p["id"]], p["race"])[0]
    return out


def records_view(path: str, side: str) -> dict:
    rows = []
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r.get("side") == side and "f" in r:
            rows.append(r)
    return rows_view(rows, side)


def rows_view(rows: list[dict], side: str) -> dict:
    """records_view of one player's rows (a mirror's: one slot's, eval/rush_drills.py)."""
    seen = [r for r in rows if r["kind"] == "seen"]
    fighters = [r for r in seen if r.get("what") in ("fighters", "contact")]
    door = next((r for r in fighters if (r.get("dist") is not None and r["dist"] <= DOORSTEP_TILES)
                 or r.get("near") in ("main", "natural")), None)
    first_f = fighters[0] if fighters else None
    rush_seen = next((r for r in seen if r.get("what") == "building"
                      and r.get("type") in RUSH_BUILDING.get(_enemy_race(rows, side), set())), None)
    macro = [r for r in rows if r["kind"] == "decision" and r.get("layer") == "macro" and isinstance(r.get("in"), dict)]
    posture = [r for r in rows if r["kind"] == "decision" and (r.get("layer") == "posture"
               or "posture's build" in str(r.get("by", "")))]
    pulls = [r for r in rows if r["kind"] == "note" and str(r.get("text", "")).startswith("pulls workers")]
    deaths = [r for r in rows if r["kind"] == "death"]
    v = {"first_fighters_s": first_f["f"] / 24 if first_f else None,
         "first_fighters": {k: first_f.get(k) for k in ("n", "supply", "near", "dist")} if first_f else None,
         "door_s": door["f"] / 24 if door else None,
         "door": {k: door.get(k) for k in ("n", "supply", "types", "near", "dist")} if door else None,
         "rush_building_seen_s": rush_seen["f"] / 24 if rush_seen else None,
         "rush_building_done": rush_seen.get("done") if rush_seen else None,
         "posture_first_s": posture[0]["f"] / 24 if posture else None,
         "posture_first": str(posture[0].get("by") or posture[0].get("choice"))[:80] if posture else None,
         "pull_first_s": pulls[0]["f"] / 24 if pulls else None,
         "pulls_8": sum(1 for r in pulls if r["f"] <= EARLY_LOSS_S * 24),
         "pull_sizes": [int(re.search(r"(\d+) enemy", r["text"]).group(1)) for r in pulls if r["f"] <= EARLY_LOSS_S * 24][:12]}
    workers = [(r["f"] / 24, r["in"].get("workers")) for r in macro if r["in"].get("workers") is not None]
    v["workers_at"] = {m: next((w for t, w in reversed(workers) if t <= m * 60), None) for m in (3, 4, 5, 6, 8)}
    v["workers_peak_8"] = max((w for t, w in workers if t <= EARLY_LOSS_S), default=None)
    v["collapse_s"] = collapse_at(workers, v["door_s"])
    if v["door_s"] is not None:
        at_base = [r for r in fighters if v["door_s"] * 24 <= r["f"] <= (v["door_s"] + 120) * 24
                   and ((r.get("dist") is not None and r["dist"] <= DOORSTEP_TILES) or r.get("near") in ("main", "natural"))]
        v["base_supply_max"] = max((r["supply"] for r in at_base), default=None)   # (the pull's cap: 4 supply)
        after = [r for r in macro if r["f"] / 24 >= v["door_s"]]
        v["army_at_door"] = after[0]["in"].get("army") if after else None
        lo, hi = v["door_s"] + WINDOW_S[0], v["door_s"] + WINDOW_S[1]
        win = [r for r in macro if lo <= r["f"] / 24 <= hi]
        cats = Counter(category(r.get("choice")) for r in win)
        tops = Counter(category(r["top"][0][0]) for r in win if r.get("top"))
        off_top = sum(1 for r in win if r.get("top") and r.get("choice") and r["choice"] != r["top"][0][0]
                      and str(r.get("by")) == "dice")
        bank = [r["in"].get("m") for r in win if r["in"].get("m") is not None]
        army = [r["in"].get("army") for r in win if r["in"].get("army") is not None]
        v["window"] = {"decisions": len(win), "chosen": dict(cats), "top1": dict(tops), "dice_off_top": off_top,
                       "bank_median": statistics.median(bank) if bank else None, "bank_max": max(bank) if bank else None,
                       "army_max": max(army) if army else None,
                       "posture_in": Counter(str(r["in"].get("posture")) for r in win).most_common(2),
                       "deaths": sum(1 for r in deaths if lo * 24 <= r["f"] <= hi * 24),
                       "deaths_alone": sum(1 for r in deaths if lo * 24 <= r["f"] <= hi * 24 and r.get("alone"))}
    return v


def collapse_at(workers: list[tuple[float, int]], door_s: float | None, share: float = 0.5, floor: int = 8) -> float | None:
    """The first moment from the doorstep to 8:00 when the player's workers are down to `share` of the most it had
    before then (and it had `floor` or more): the rush's damage, read from the macro decisions' inputs."""
    if door_s is None:
        return None
    most = 0
    for t, w in workers:
        if t > EARLY_LOSS_S:
            break
        if t >= door_s and most >= floor and w <= share * most:
            return t
        most = max(most, w)
    return None


def _enemy_race(rows: list[dict], side: str) -> str:
    for r in rows:
        if r["kind"] == "seen" and r.get("what") == "building":
            t = r.get("type", "")
            if t in ("Hatchery", "Spawning Pool", "Extractor", "Lair") or "Colony" in t:
                return "Z"
            if t in ("Command Center", "Barracks", "Refinery", "Supply Depot", "Bunker"):
                return "T"
            if t in ("Nexus", "Gateway", "Pylon", "Assimilator", "Forge"):
                return "P"
    return "?"


def _pov_end(rep: str) -> float | None:
    p = Path(rep[:-4] + ".pov.jsonl")
    if not p.exists():
        return None
    last = None
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.startswith('{"frame"'):
                last = line
    return json.loads(last)["frame"] / 24 if last else None


def gary_games(rounds: list[str], bench: list[str]) -> list[dict]:
    jobs = []
    for rnd in rounds:
        meta = json.loads((REPO / "runs" / "league" / rnd / "round.json").read_text(encoding="utf-8"))
        a = meta.get("terran", "")
        race = {"gt": "T", "gp": "P", "gz": "Z"}.get(a[:2], "T")
        opp = meta.get("b", "")
        orace = {"gt": "T", "gp": "P", "gz": "Z"}.get(opp[:2], "Z")
        for g in meta["games"]:
            rep = g.get("replay") or ""
            rep = str(REPO / "runs" / "league" / rnd / g["map"] / Path(rep.replace("\\", "/")).name)
            jobs.append({"source": rnd, "gary": a, "opponent": opp, "race": race, "opp_race": orace, "map": g["map"],
                         "seed": g.get("seed"), "result": {"won": "won", "lost": "lost"}.get(g.get("result"), "time"),
                         "conceded": g.get("gg") == "A" and g.get("result") == "lost",   # (Gary typed gg: eval/critic_gg.py)
                         "replay": rep, "frames": None})
    for d in bench:
        for line in open(Path(d) / "summary.jsonl", encoding="utf-8"):
            s = json.loads(line)
            rep = str(Path(d) / f"{s['game']}.rep")
            jobs.append({"source": Path(d).name, "gary": s["gary"], "opponent": f"{s['bot']}:{s.get('bot_opening')}",
                         "race": s["race"], "opp_race": s["bot_race"], "map": s["map"], "seed": s.get("seed"),
                         "result": {"win": "won", "loss": "lost"}.get(s["result"], "time"), "replay": rep,
                         "frames": s.get("frames"), "bot_opening": s.get("bot_opening")})
    out = []
    for j in jobs:
        if not Path(j["replay"]).exists():
            j["error"] = "no replay"
            out.append(j)
            continue
        try:
            items = replay_items(j["replay"])
        except Exception as e:  # noqa: BLE001
            j["error"] = f"items: {e}"
            out.append(j)
            continue
        if j["race"] == j["opp_race"]:
            j["error"] = "mirror (skipped)"
            out.append(j)
            continue
        mine, theirs = items.get(j["race"], []), items.get(j["opp_race"], [])
        j["class"] = rush_class(theirs, j["opp_race"], mine, j["race"])
        j["react"] = reactions(mine, j["race"])
        j["attacker_react"] = reactions(theirs, j["opp_race"])
        j["attacker_pool"] = first(theirs, "Spawning Pool") if j["opp_race"] == "Z" else None
        j["attacker_lings_180"] = lings_by(theirs, 180) if j["opp_race"] == "Z" else None
        j["end_s"] = j["frames"] / 24 if j.get("frames") else _pov_end(j["replay"])
        rec = j["replay"][:-4] + ".records.jsonl"
        if Path(rec).exists():
            j["records"] = records_view(rec, j["race"])
        r = j.get("records") or {}
        early = j["result"] == "lost" and j["end_s"] is not None and j["end_s"] <= EARLY_LOSS_S
        j["early_loss"] = bool((early and not j.get("conceded")) or r.get("collapse_s") is not None)
        out.append(j)
    return out


# --- the report -----------------------------------------------------------------------------------------------------

def _med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def _sec(x):
    return "-" if x is None else f"{x:+.0f} s"


def _share(xs):
    xs = list(xs)
    return f"{sum(xs)}/{len(xs)}" if xs else "-"


def layers(G: list[dict]) -> str:
    """The three layers over the games against a rush class, by Gary's race, early losses apart from games held."""
    out = ["## The three layers against rushes (enemy class not macro), by Gary's race",
           "Gary | games | rush bldg seen before door (lead) | fighters seen before door (lead) | posture started "
           "(after door) | static by door+60 | pull (after door) | base supply over the pull cap | window: worker "
           "chosen / top-1 | dice off top-1 | bank median | deaths alone | workers 2-5"]
    for race in ("T", "P", "Z"):
        for lost in (True, False):
            gs = [g for g in G if g["race"] == race and g["class"] != "macro" and g["early_loss"] == lost and g.get("records")]
            if not gs:
                continue
            rec = [g["records"] for g in gs]
            dr = [x for x in rec if x.get("door_s") is not None]
            lead = lambda k: _med([x["door_s"] - x[k] for x in dr if x.get(k) is not None and x[k] <= x["door_s"]])
            after = lambda k: _med([x[k] - x["door_s"] for x in dr if x.get(k) is not None])
            wins = [x.get("window") or {} for x in dr]
            chosen = sum(w.get("chosen", {}).get("worker", 0) for w in wins)
            top = sum(w.get("top1", {}).get("worker", 0) for w in wins)
            n_dec = sum(w.get("decisions", 0) for w in wins)
            static = sum(1 for g in gs if g["records"].get("door_s") is not None and g["react"]["static"] is not None
                         and g["react"]["static"] <= g["records"]["door_s"] + 60)
            out.append(
                f"{race} {'early loss' if lost else 'held'} | {len(gs)} | "
                f"{sum(1 for x in dr if x.get('rush_building_seen_s') is not None and x['rush_building_seen_s'] <= x['door_s'])}/{len(dr)} "
                f"({_clock(lead('rush_building_seen_s'))}) | "
                f"{sum(1 for x in dr if x.get('first_fighters_s') is not None and x['first_fighters_s'] < x['door_s'])}/{len(dr)} "
                f"({_clock(lead('first_fighters_s'))}) | "
                f"{sum(1 for x in dr if x.get('posture_first_s') is not None)}/{len(dr)} ({_sec(after('posture_first_s'))}) | "
                f"{static}/{len(dr)} | {sum(1 for x in dr if x.get('pull_first_s') is not None)}/{len(dr)} "
                f"({_sec(after('pull_first_s'))}) | {sum(1 for x in dr if (x.get('base_supply_max') or 0) > 4)}/{len(dr)} | "
                f"{chosen}/{n_dec} / {top}/{n_dec} | {sum(w.get('dice_off_top', 0) for w in wins)}/{n_dec} | "
                f"{_med([w.get('bank_median') for w in wins])} | "
                f"{sum(w.get('deaths_alone', 0) for w in wins)}/{sum(w.get('deaths', 0) for w in wins)} | "
                f"{_med([g['react']['workers_2_5'] for g in gs])}")
    out += ["", "## Detection against rushes, by map size: the rush building and the first enemy fighters seen before "
            "the door, and the lead (median)", "Gary | maps | games | rush bldg seen before door (lead) | fighters "
            "seen before door (lead) | door (median)"]
    for race in ("T", "P", "Z"):
        for two in (True, False):
            dr = [g["records"] for g in G if g["race"] == race and g["class"] != "macro" and g.get("records")
                  and g["records"].get("door_s") is not None and any(m in g["map"] for m in TWO_PLAYER) == two]
            if not dr:
                continue
            lead = lambda k: _med([x["door_s"] - x[k] for x in dr if x.get(k) is not None and x[k] <= x["door_s"]])
            out.append(f"{race} | {'2-player' if two else '4-player'} | {len(dr)} | "
                       f"{sum(1 for x in dr if x.get('rush_building_seen_s') is not None and x['rush_building_seen_s'] <= x['door_s'])}"
                       f" ({_clock(lead('rush_building_seen_s'))}) | "
                       f"{sum(1 for x in dr if x.get('first_fighters_s') is not None and x['first_fighters_s'] < x['door_s'])}"
                       f" ({_clock(lead('first_fighters_s'))}) | {_clock(_med([x['door_s'] for x in dr]))}")
    return "\n".join(out)


def report(pros_path: Path | None, gary_path: Path | None) -> str:
    lines = []
    if pros_path and pros_path.exists():
        P = json.loads(pros_path.read_text(encoding="utf-8"))["games"]
        lines.append("## Pros (held-out modern): the defender's reaction, by matchup and the attacker's class")
        lines.append("defender vs attacker | class | games | won | lost<8:00 | static | 1st fighter | fighters@3:30 | "
                     "fighters@4:30 | workers 2-5 | hall2 | gas | tech | cancels")
        groups = defaultdict(list)
        for g in P:
            groups[(g["defender"], g["attacker"], g["class"])].append(g)
        for (d, a, c), gs in sorted(groups.items()):
            if len(gs) < 5:
                continue
            rx = [g["react"] for g in gs]
            m = lambda k: _med([x[k] for x in rx])
            share = lambda k: sum(1 for x in rx if x[k] is not None and x[k] <= 300) / len(rx)
            lines.append(f"{d}v{a} | {c} | {len(gs)} | {sum(g['won'] is True for g in gs) / len(gs):.0%} | "
                         f"{sum(1 for g in gs if g['won'] is False and g['duration_s'] <= EARLY_LOSS_S) / len(gs):.0%} | "
                         f"{_clock(m('static'))} ({share('static'):.0%} by 5:00) | {_clock(m('fighter'))} | "
                         f"{m('fighters_210')} | {m('fighters_270')} | {m('workers_2_5')} | {_clock(m('hall2'))} | "
                         f"{_clock(m('gas'))} | {_clock(m('tech'))} | {sum(x['cancels_5'] for x in rx) / len(rx):.2f}")
    if gary_path and gary_path.exists():
        G = [g for g in json.loads(gary_path.read_text(encoding="utf-8")) if "class" in g]
        lines.append("")
        lines.append("## Gary's games: by source, the enemy's class (from its replay commands), early losses")
        by = defaultdict(list)
        for g in G:
            by[(g["source"], g["race"], g["class"])].append(g)
        lines.append("source | Gary | enemy class | games | lost | early loss | door | rush bldg seen | posture | "
                     "pull | static | 1st fighter | fighters@3:30 | workers 2-5 | hall2")
        for (s, r, c), gs in sorted(by.items()):
            rec = [g.get("records") or {} for g in gs]
            m = lambda k: _med([x.get(k) for x in rec])
            rx = [g["react"] for g in gs]
            mr = lambda k: _med([x[k] for x in rx])
            lines.append(f"{s} | {r} | {c} | {len(gs)} | {sum(g['result'] == 'lost' for g in gs)} | "
                         f"{sum(g['early_loss'] for g in gs)} | {_clock(m('door_s'))} | {_clock(m('rush_building_seen_s'))} | "
                         f"{_share(x.get('posture_first_s') is not None for x in rec)} | "
                         f"{_share(x.get('pull_first_s') is not None for x in rec)} | {_clock(mr('static'))} | "
                         f"{_clock(mr('fighter'))} | {mr('fighters_210')} | {mr('workers_2_5')} | {_clock(mr('hall2'))}")
        lines.append("")
        lines.append(layers(G))
        lines.append("")
        lines.append("## Gary's early losses, one by one")
        for g in G:
            if not g["early_loss"]:
                continue
            r = g.get("records") or {}
            w = r.get("window") or {}
            rx = g["react"]
            lines.append(
                f"- {g['source']} {g['map']} s{g['seed']} {g['race']}v{g['opp_race']} {g['class']}"
                f"{' (' + str(g.get('bot_opening')) + ')' if g.get('bot_opening') else ''}: end {_clock(g.get('end_s'))}; "
                f"rush bldg seen {_clock(r.get('rush_building_seen_s'))} (done {r.get('rush_building_done')}); "
                f"fighters first {_clock(r.get('first_fighters_s'))} {r.get('first_fighters')}; "
                f"door {_clock(r.get('door_s'))} {r.get('door')}; posture {_clock(r.get('posture_first_s'))}; "
                f"pull {_clock(r.get('pull_first_s'))} x{r.get('pulls_8')} sizes {r.get('pull_sizes')}; "
                f"window chosen {w.get('chosen')} top1 {w.get('top1')} dice-off-top {w.get('dice_off_top')} "
                f"bank med {w.get('bank_median')} max {w.get('bank_max')} army max {w.get('army_max')} "
                f"deaths {w.get('deaths')} (alone {w.get('deaths_alone')}); workers {r.get('workers_at')}; "
                f"collapse {_clock(r.get('collapse_s'))}{' (gg)' if g.get('conceded') else ''}; items: static {_clock(rx['static'])} fighter {_clock(rx['fighter'])} f@3:30 {rx['fighters_210']} "
                f"hall2 {_clock(rx['hall2'])} tech {_clock(rx['tech'])} gas {_clock(rx['gas'])}")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("pros")
    a.add_argument("--out", type=Path, default=REPO / "runs" / "t40a" / "pros.json")
    a.add_argument("--data", type=Path, default=REPO / "data" / "interim" / "build_orders.jsonl")
    b = sub.add_parser("gary")
    b.add_argument("--rounds", nargs="*", default=[])
    b.add_argument("--bench", nargs="*", default=[])
    b.add_argument("--out", type=Path, default=REPO / "runs" / "t40a" / "gary.json")
    c = sub.add_parser("report")
    c.add_argument("--pros", type=Path, default=REPO / "runs" / "t40a" / "pros.json")
    c.add_argument("--gary", type=Path, default=REPO / "runs" / "t40a" / "gary.json")
    args = ap.parse_args()
    if args.cmd == "pros":
        pros(args.out, args.data)
    elif args.cmd == "gary":
        res = gary_games(args.rounds, args.bench)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=1, default=list), encoding="utf-8")
        print(f"{len(res)} games, {sum('error' in g for g in res)} skipped, {sum(g.get('early_loss', False) for g in res)} early losses")
    else:
        print(report(args.pros, args.gary))


if __name__ == "__main__":
    main()
