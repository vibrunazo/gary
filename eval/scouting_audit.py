"""The cross-race scouting audit (Task 39a, docs/SCOUTING_AUDIT.md): what each player had looked at of the enemy's main
and tech at 2:00, 4:00, 6:00 and 8:00, by what means, and how its first worker scout went, the same for the pros
(held-out replays) and for Gary's games (league rounds, drills, the Steamhammer benchmark), every race. 0 games: it
re-plays saved replays.

The looks are the plan belief's own (train/plan_belief.py reads gary/policy/sightings.py's SightingState as
ingest/sighting_dataset.py feeds it): the player's view (ingest/response_dataset.py Seen) looked at every LOOK_EVERY
frames, a Terran's Comsat scans at the replay's scan commands (ingest/sighting_dataset.py Scans). Per player-game:
  main        the enemy's main region (the start its town hall stood at): every look that covered any of it (frame,
              cover, means: the player's eye nearest it among those whose sight reaches it, or a scan)
  known       when EnemyMain knew the main (g.enemy_main in play)
  tech        each enemy tech building or plan-telling unit (eval/scouting.py TECH, TELL): when it first stood (the
              game's truth) and when the player first saw it, by what means
  scout       the first own worker to go SCOUT_OUT from its main before 4:00: when it left, reached the enemy's main
              (eval/scouting.py NEAR_MAIN), left it, died (gone while away) or came home; tech seen while it was there
  scans       a Terran's scans: frame and place (main, natural, other)
  end         the player's last frame with a unit (a replay plays on after a loss; later minutes are not counted)
and for Gary's games, from the game's records (both sides' notes): the worker scout's story (found, stuck, re-sent),
the scan sampler's scans and the overlord posts' orders.

    python -m eval.scouting_audit pros --matchups TvZ PvZ PvT TvT ZvZ --games 100 --out runs/scouting_audit/pros
    python -m eval.scouting_audit gary --league GT331a GP331a ZV337o --bench runs/t35/B002_tvz --out runs/scouting_audit/gary
    python -m eval.scouting_audit report runs/scouting_audit/pros runs/scouting_audit/gary
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from eval import monitor, priority  # noqa: E402
from eval.scouting import HALLS, NEAR_MAIN, PLAN_TECH, TECH, TELL, WORKER  # noqa: E402

LOOK_EVERY = 48                     # frames (ingest/sighting_dataset.py's)
MINUTES = (2, 4, 6, 8)
UNTIL = 8 * 1440 + LOOK_EVERY
SCOUT_OUT = 30 * 32                 # px: a worker this near another start before SCOUT_BY is the scout
SCOUT_BY = 4 * 1440
HOME = 12 * 32                      # px: a scout back this near its own start is home
GOOD = 0.5                          # a look covering this share of the main (sightings.py ABSENT_COVER)
WINDOWS = ((0, 2), (2, 4), (4, 6), (6, 8))
NAMES = {7: "SCV", 64: "Probe", 41: "Drone", 42: "Overlord", 37: "Zergling", 38: "Hydralisk", 43: "Mutalisk",
         47: "Scourge", 0: "Marine", 1: "Ghost", 2: "Vulture", 3: "Goliath", 5: "Siege Tank", 30: "Siege Tank",
         8: "Wraith", 9: "Science Vessel", 11: "Dropship", 32: "Firebat", 34: "Medic", 58: "Valkyrie",
         65: "Zealot", 66: "Dragoon", 60: "Corsair", 61: "Dark Templar", 84: "Observer", 69: "Shuttle", 83: "Reaver",
         67: "Archon", 71: "Arbiter", 72: "Carrier", 46: "Defiler", 39: "Ultralisk", 44: "Guardian", 103: "Lurker"}
WORKERS = {7, 41, 64}
AIR = {42, 43, 47, 8, 9, 11, 58, 60, 84, 69, 71, 72, 44}


def means_group(m: str) -> str:
    """A look's means, grouped: worker, scan, Overlord, Observer, Corsair, air army, ground army, building."""
    if m in ("scan", "building", "Overlord", "Observer", "Corsair"):
        return m
    if m in ("SCV", "Probe", "Drone"):
        return "worker"
    t = next((k for k, v in NAMES.items() if v == m), None)
    return "air army" if t in AIR else "ground army"


def _name(t: int) -> str:
    from gary.policy.army import is_building
    return "building" if is_building(t) else NAMES.get(t, f"unit {t}")


def player_games(job: tuple) -> list[dict] | str:
    """One replay: a dict per audited player (slots, or every player), or the reason it failed."""
    from gary.env import Game
    from gary.mapinfo import MapInfo
    from gary.policy.army import is_building
    from gary.policy.plan_belief import is_looked
    from gary.policy.sightings import REGION, SCAN_SEES, SightingState, covered, eye_heights, sight_px
    from ingest.response_dataset import Seen
    from ingest.sighting_dataset import Scans
    replay, tag, races, labels = job
    try:
        g = Game.scenario(replay)
    except Exception as e:  # noqa: BLE001
        return f"scenario: {type(e).__name__}: {e}"
    try:
        g.step(24)
        obs = g.observe()
        mi = MapInfo.from_game(g)
        heights = g.terrain()[1]
        halls = {}
        for u in obs["units"]:
            for race, types in HALLS.items():
                if u["type"] in types and u["owner"] != 11 and u["owner"] not in halls:
                    halls[u["owner"]] = (race, mi.base_near((u["x"], u["y"])))
        if len(halls) != 2:
            return f"{len(halls)} players with a town hall"
        slots = sorted(halls)
        P = {}
        for s in slots:
            race, own = halls[s]
            e = [x for x in slots if x != s][0]
            erace, estart = halls[e]
            if races and race not in races:
                continue
            st = SightingState(mi, s, own.center, erace, is_building, heights)
            P[s] = {"slot": s, "race": race, "enemy": erace, "e": e, "own": own, "estart": estart,
                    "enat": mi.natural_of(estart).center, "kmain": mi.bases.index(estart), "state": st,
                    "seen": Seen(g, s), "scans": Scans(replay, s) if race == "T" else None, "looks": [],
                    "known": None, "stood": {}, "seen_t": {}, "means_t": {}, "scout": None, "scan_list": [],
                    "starts": [b.center for b in mi.bases if b.start and b is not own], "at_home": {},
                    "pt_seen": np.full(len(st.points[mi.bases.index(estart)]), -10 ** 9), "at_min": {},
                    "label": (labels or {}).get(race)}
        if not P:
            return "no player audited"
        while g.frame < UNTIL:
            g.step(LOOK_EVERY)
            f = g.frame
            full = g.observe()["units"]
            if not any(u["owner"] in P for u in full):
                break
            for s, p in P.items():
                units = [u for u in full if u["owner"] in (s, 11) or (u.get("visible_to", 0) >> s) & 1]
                mine = [u for u in units if u["owner"] == s]
                if not mine:
                    continue            # out (a lost player's replay plays on): its game ended at p["last"]
                p["last"] = f
                vis = [u for u in units if u["owner"] == p["e"]]
                pts = p["scans"].look(units, f) if p["scans"] is not None else ()
                if p["scans"] is not None:
                    for fc, pt in p["scans"].shown:
                        if not any(x[0] == fc for x in p["scan_list"]):
                            b = mi.base_near(pt)
                            place = "main" if b is p["estart"] else "natural" if b.center == p["enat"] else \
                                "own" if b is p["own"] or b is mi.natural_of(p["own"]) else "other"
                            p["scan_list"].append((fc, place))
                st = p["state"]
                st.look(units, f, pts)
                if p["known"] is None and st.main.main is not None:
                    p["known"] = [f, math.dist(st.main.main, p["estart"].center) < 4 * 32]
                # the main's points each in sight when last (the tour's cover, not one look's)
                k = p["kmain"]
                if len(st.points[k]):
                    eyes = np.array([(m["x"], m["y"]) for m in mine] + [tuple(q) for q in pts], np.float64).reshape(-1, 2)
                    radii = np.array([sight_px(m["type"]) for m in mine] + [SCAN_SEES] * len(pts), np.float64)
                    eye_h = eye_heights(heights, mine, pts)
                    near = ((eyes - np.array(p["estart"].center)) ** 2).sum(1) <= (REGION + radii) ** 2
                    if near.any():
                        hit = covered(st.points[k], eyes[near], radii[near], eye_h[near] if eye_h is not None else None,
                                      st.point_h[k])
                        p["pt_seen"][hit] = f
                for m in MINUTES:
                    if m * 1440 - LOOK_EVERY < f <= m * 1440:
                        feats = st.features(f)
                        tour = p["pt_seen"]
                        p["at_min"][m] = {"belief_looked": is_looked(feats), "feats": [round(float(x), 3) for x in feats],
                                          "tour90": round(float(np.mean(tour >= f - 90 * 24)), 3) if len(tour) else 0.0,
                                          "ever": round(float(np.mean(tour >= 0)), 3) if len(tour) else 0.0}
                r = st.regions.get(p["kmain"])
                if r is not None and r.frame == f and r.cover > 0:
                    c = p["estart"].center
                    eyes = [(math.dist((m["x"], m["y"]), c) - sight_px(m["type"]), _name(m["type"])) for m in mine
                            if math.dist((m["x"], m["y"]), c) <= REGION + sight_px(m["type"])]
                    eyes += [(math.dist(q, c) - SCAN_SEES - 1, "scan") for q in pts
                             if math.dist(q, c) <= REGION + SCAN_SEES]
                    p["looks"].append([f, round(r.cover, 3), min(eyes)[1] if eyes else "?"])
                # tech: stood (the truth) and first seen, by what means
                tech, tell = TECH[p["enemy"]], TELL[p["enemy"]]
                for u in full:
                    if u["owner"] == p["e"] and (u["type"] in tech or u["type"] in tell):
                        p["stood"].setdefault(u["type"], f)
                for u in vis:
                    t = u["type"]
                    if (t in tech or t in tell) and t not in p["seen_t"]:
                        p["seen_t"][t] = f
                        cand = [(math.dist(q, (u["x"], u["y"])) - SCAN_SEES - 1, "scan") for q in pts
                                if math.dist(q, (u["x"], u["y"])) <= SCAN_SEES]
                        cand += [(math.dist((m["x"], m["y"]), (u["x"], u["y"])) - sight_px(m["type"]), _name(m["type"]))
                                 for m in mine]
                        p["means_t"][t] = min(cand)[1] if cand else "?"
                # the first worker scout: the first worker near another start (left: its last frame at home)
                home = p["own"].center
                sc = p["scout"]
                if sc is None and f < SCOUT_BY:
                    ws = [m for m in mine if m["type"] == WORKER[p["race"]]]
                    for m in ws:
                        if math.dist((m["x"], m["y"]), home) <= HOME:
                            p["at_home"][m["tag"]] = f
                    out = [m for m in ws if any(math.dist((m["x"], m["y"]), q) <= SCOUT_OUT for q in p["starts"])]
                    if out:
                        p["scout"] = sc = {"tag": out[0]["tag"], "left": p["at_home"].get(out[0]["tag"], 0),
                                           "arrived": None, "last_there": None, "died": None, "home": None,
                                           "tech_there": []}
                if sc is not None and sc["died"] is None and sc["home"] is None:
                    w = next((m for m in mine if m["tag"] == sc["tag"]), None)
                    if w is None:
                        sc["died"] = f
                    else:
                        d_e = math.dist((w["x"], w["y"]), p["estart"].center)
                        if d_e <= NEAR_MAIN and d_e < math.dist((w["x"], w["y"]), p["enat"]):
                            sc["arrived"] = sc["arrived"] or f
                            sc["last_there"] = f
                            sc["tech_there"] = sorted(set(sc["tech_there"]) | {tech[u["type"]] for u in vis
                                                                                if u["type"] in tech})
                        elif sc["arrived"] is not None and math.dist((w["x"], w["y"]), home) <= HOME:
                            sc["home"] = f
        out = []
        for s, p in P.items():
            sc = p["scout"]
            if sc is not None:
                sc.pop("tag")
            out.append({"replay": tag, "label": p["label"], "slot": s, "race": p["race"], "enemy": p["enemy"],
                        "map": getattr(mi, "name", None), "starts": sum(1 for b in mi.bases if b.start), "end": p.get("last", g.frame),
                        "looks": p["looks"], "known": p["known"], "stood": {str(k): v for k, v in p["stood"].items()},
                        "seen": {str(k): v for k, v in p["seen_t"].items()},
                        "means": {str(k): v for k, v in p["means_t"].items()}, "scout": sc,
                        "scans": sorted(p["scan_list"]), "at_min": {str(m): v for m, v in p["at_min"].items()}})
        return out
    except Exception as e:  # noqa: BLE001 - reported, not dropped
        return f"{type(e).__name__}: {e}"
    finally:
        g.close()


# --- Gary's own story, from its records (notes and decisions of both sides) ---------------------------------------

NOTE_KEYS = (("found", re.compile(r"scout found the enemy base")), ("stuck", re.compile(r"scout isn't going")),
             ("scansample", re.compile(r"scans the enemy's (main|natural|another base)")),
             ("scan_any", re.compile(r"^scans ")), ("post_start", re.compile(r"to scouting the start")),
             ("post_watch", re.compile(r"to watch post")))


def records_story(path: Path) -> dict:
    """Per side: the first frame and count of each story note (NOTE_KEYS), and the SCOUT orders."""
    out: dict[str, dict] = defaultdict(lambda: defaultdict(list))
    if not path.exists():
        return {}
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "f" not in r:
            continue
        if r.get("kind") == "note":
            for k, rx in NOTE_KEYS:
                if rx.search(r.get("text", "")):
                    out[r.get("side", "?")][k].append(r["f"])
        elif r.get("kind") == "decision" and r.get("layer") == "army" and str(r.get("choice", "")).startswith(
                ("scouting the start", "watch post")):
            out[r.get("side", "?")]["post_decision"].append(r["f"])
    return {s: {k: {"n": len(v), "first": min(v), "frames": v[:40]} for k, v in d.items()} for s, d in out.items()}


# --- the jobs --------------------------------------------------------------------------------------------------

def pro_jobs(matchups: list[str], games: int) -> list[tuple]:
    """Held-out modern pro games (train/belief.py held_out: sha1 % 10 == 0), a seeded sample of each matchup."""
    from inventory import data_root
    from train.belief import held_out
    root = data_root()
    by = defaultdict(list)
    seen = set()
    for line in open(root / "interim" / "macro" / "v1" / "index.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("ok") and r.get("matchup") in matchups and r["rel_path"].startswith("cwal/") \
                and r.get("end_frame", 0) >= 300 and r["rel_path"] not in seen and held_out(r["sha1"]):
            seen.add(r["rel_path"])
            by[r["matchup"]].append(r["rel_path"])
    rng = np.random.default_rng(39)
    out = []
    for m in matchups:
        rels = sorted(by[m])
        pick = rng.choice(len(rels), min(games, len(rels)), replace=False) if rels else []
        out += [(str(root / "raw" / rels[k]), f"pro/{m}/{rels[k]}", None, None) for k in sorted(pick)]
    return out


RACE_OF = {"gt": "T", "gz": "Z", "gp": "P", "v0": "T"}


def _race_of_build(name: str) -> str | None:
    from gary.agent.manifests import manifest_of
    try:
        return manifest_of(name).get("race", "T")
    except Exception:  # noqa: BLE001
        return RACE_OF.get(name[:2])


def league_jobs(rounds: list[str]) -> list[tuple]:
    """Both sides of every game of the rounds (each side a Gary build: round.json's two)."""
    out = []
    for rd in rounds:
        info = json.loads((REPO / "runs" / "league" / rd / "round.json").read_text(encoding="utf-8"))
        a, b = info.get("terran") or info.get("a"), info.get("b") or info.get("zerg")
        labels = {}
        for name in (a, b):
            if name:
                labels.setdefault(_race_of_build(name.split("+")[0]), name)
        for p in sorted((REPO / "runs" / "league" / rd).rglob("*.rep")):
            out.append((str(p), f"gary/{rd}/{p.parent.name}/{p.name}", None, labels))
    return out


def bench_jobs(dirs: list[str]) -> list[tuple]:
    """Gary's side of the Steamhammer benchmark's games (the bot's side too, labelled steamhammer: a reference)."""
    out = []
    for d in dirs:
        for p in sorted(Path(d).glob("*.rep")):
            if p.name.endswith(".bot.rep"):
                continue
            s = json.loads(next((l for l in open(Path(d) / "summary.jsonl", encoding="utf-8")
                                 if json.loads(l)["game"] == p.stem), "{}"))
            labels = {s.get("race"): s.get("gary"), s.get("bot_race"): "steamhammer"} if s else None
            out.append((str(p), f"bench/{Path(d).name}/{p.name}", None, labels))
    return out


def run(jobs: list[tuple], out: Path, workers: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    failed = Counter()
    n = 0
    with ProcessPoolExecutor(workers) as pool, open(out / "events.jsonl", "w", encoding="utf-8") as fh:
        for job, res in zip(jobs, monitor.track(pool.map(player_games, jobs, chunksize=1), len(jobs), "replays")):
            if isinstance(res, str):
                failed[res.split(":")[0]] += 1
                continue
            story = records_story(Path(job[0]).with_suffix(".records.jsonl")) if job[1].startswith(("gary/", "bench/")) else {}
            for r in res:
                r["story"] = story.get(r["race"], {})
                fh.write(json.dumps(r) + "\n")
                n += 1
    print(f"{n} player-games from {len(jobs)} replays; failed: {dict(failed) or 'none'}")


# --- the report ------------------------------------------------------------------------------------------------

def _pct(xs) -> str:
    xs = list(xs)
    return f"{np.mean(xs):.0%} ({sum(xs)}/{len(xs)})" if xs else "-"


def _med(xs, scale=1440, fmt="{:.2f}") -> str:
    xs = [x for x in xs if x is not None]
    return fmt.format(float(np.median(xs)) / scale) if xs else "-"


def group_rows(rows: list[dict]) -> dict:
    groups = defaultdict(list)
    for r in rows:
        who = "pros" if r["replay"].startswith("pro/") else (r.get("label") or "gary")
        src = r["replay"].split("/")[1] if not r["replay"].startswith("pro/") else ""
        key = f"{who} {r['race']}v{r['enemy']}" + (f" [{src}]" if src else "")
        groups[key].append(r)
    return groups


def summarize(rs: list[dict]) -> dict:
    """The group's numbers (the report's and docs/SCOUTING_AUDIT.md's)."""
    er = rs[0]["enemy"]
    res = {"n": len(rs), "minutes": {}}
    for m in MINUTES:
        f = m * 1440
        alive = [r for r in rs if r["end"] >= f - LOOK_EVERY]
        looked = [any(l[0] <= f for l in r["looks"]) for r in alive]
        good = [any(l[0] <= f and l[1] >= GOOD for l in r["looks"]) for r in alive]
        recent = [any(f - 90 * 24 < l[0] <= f for l in r["looks"]) for r in alive]
        known = [r["known"] is not None and r["known"][0] <= f for r in alive]
        plan_st = [r for r in alive if min((r["stood"].get(str(t), 1e12) for t in PLAN_TECH[er])) <= f]
        plan = [min((r["seen"].get(str(t), 1e12) for t in PLAN_TECH[er])) <= f for r in plan_st]
        any_st = [r for r in alive if min((r["stood"].get(str(t), 1e12) for t in TECH[er]), default=1e12) <= f]
        anyt = [min((r["seen"].get(str(t), 1e12) for t in TECH[er]), default=1e12) <= f for r in any_st]
        am = [r["at_min"][str(m)] for r in alive if str(m) in r.get("at_min", {})]
        bl = [x["belief_looked"] for x in am]
        tour = [x["tour90"] for x in am]
        ever = [x["ever"] for x in am]
        res["minutes"][m] = {"belief_looked": float(np.mean(bl)) if bl else None,
                             "tour90_cover_median": float(np.median(tour)) if tour else None,
                             "tour90_half": float(np.mean([t >= GOOD for t in tour])) if tour else None,
                             "ever_cover_median": float(np.median(ever)) if ever else None,
                             "n": len(alive), "main_looked": float(np.mean(looked)) if looked else None,
                             "main_good": float(np.mean(good)) if good else None,
                             "main_recent90": float(np.mean(recent)) if recent else None,
                             "main_known": float(np.mean(known)) if known else None,
                             "plan_seen_given_stood": [float(np.mean(plan)) if plan else None, len(plan)],
                             "tech_seen_given_stood": [float(np.mean(anyt)) if anyt else None, len(anyt)]}
    # the means: of the first look at the main, and look-seconds by window
    first = Counter(means_group(r["looks"][0][2]) for r in rs if r["looks"])
    res["first_main_look_by"] = dict(first.most_common())
    res["first_main_look_min"] = _med([r["looks"][0][0] for r in rs if r["looks"]])
    win = {}
    for a, b in WINDOWS:
        c = Counter()
        for r in rs:
            for f, cov, m in r["looks"]:
                if a * 1440 < f <= b * 1440:
                    c[means_group(m)] += LOOK_EVERY / 24 / len(rs)
        win[f"{a}-{b}"] = {k: round(v, 1) for k, v in c.most_common()}
    res["main_look_s_per_game_by"] = win
    plan_means = Counter()
    for r in rs:
        firsts = [(r["seen"][str(t)], r["means"][str(t)]) for t in PLAN_TECH[er] if str(t) in r["seen"]]
        if firsts:
            plan_means[means_group(min(firsts)[1])] += 1
    res["plan_tech_first_seen_by"] = dict(plan_means.most_common())
    # the worker scout, by map size
    sc = {}
    for label, sub in (("2-start", [r for r in rs if r["starts"] == 2]), ("3-4-start", [r for r in rs if r["starts"] > 2])):
        if not sub:
            continue
        s = [r["scout"] for r in sub if r["scout"]]
        arr = [x for x in s if x["arrived"] is not None]
        sc[label] = {"games": len(sub), "sent": len(s), "left_min": _med([x["left"] for x in s]),
                     "arrived": len(arr), "arrive_min": _med([x["arrived"] for x in arr]),
                     "stay_s": _med([x["last_there"] - x["arrived"] for x in arr], 24, "{:.0f}"),
                     "died": sum(1 for x in s if x["died"] is not None),
                     "died_there": sum(1 for x in arr if x["died"] is not None),
                     "saw_tech_there": sum(1 for x in arr if x["tech_there"]),
                     "home": sum(1 for x in s if x["home"] is not None)}
    res["worker_scout"] = sc
    scans = [x for r in rs for x in r.get("scans", [])]
    if any(r["race"] == "T" for r in rs):
        res["scans"] = {"per_game_by_8": round(len(scans) / len(rs), 2),
                        "by_place": dict(Counter(p for _, p in scans).most_common()),
                        "first_min": _med([min(f for f, _ in r["scans"]) for r in rs if r["scans"]]),
                        "games_with_scan": sum(1 for r in rs if r["scans"])}
    story = Counter()
    for r in rs:
        for k, v in (r.get("story") or {}).items():
            story[k] += 1
    if story:
        res["story_games"] = dict(story)
    return res


def report(dirs: list[str]) -> dict:
    rows = []
    for d in dirs:
        rows += [json.loads(l) for l in open(Path(d) / "events.jsonl", encoding="utf-8")]
    out = {}
    for key, rs in sorted(group_rows(rows).items()):
        res = summarize(rs)
        out[key] = res
        print(f"\n== {key}: {res['n']} player-games")
        for m, c in res["minutes"].items():
            pl, te = c["plan_seen_given_stood"], c["tech_seen_given_stood"]
            fm = lambda x: "-" if x is None else f"{x:.0%}"
            print(f"  {m}:00 (n {c['n']})  main looked {fm(c['main_looked'])}, half-covered {fm(c['main_good'])}, "
                  f"in the last 90 s {fm(c['main_recent90'])}, known {fm(c['main_known'])}; belief's looked "
                  f"{fm(c['belief_looked'])}; 90-s tour cover median {fm(c['tour90_cover_median'])}, "
                  f"half+ {fm(c['tour90_half'])}; cover ever {fm(c['ever_cover_median'])}; plan tech seen "
                  f"{fm(pl[0])} of {pl[1]} standing; any tech {fm(te[0])} of {te[1]}")
        print(f"  first main look: median {res['first_main_look_min']} min, by {res['first_main_look_by']}")
        print(f"  main look-seconds a game by window: {res['main_look_s_per_game_by']}")
        print(f"  plan tech first seen by: {res['plan_tech_first_seen_by']}")
        for k, v in res["worker_scout"].items():
            print(f"  worker scout ({k}): {v}")
        if "scans" in res:
            print(f"  scans: {res['scans']}")
        if "story_games" in res:
            print(f"  records (games with): {res['story_games']}")
    return out


# --- Task 39b's 0-game tables -------------------------------------------------------------------------------------

BAD_CONF = ("not built", "cancelled?")


def comsat_rows(path: Path, sources=("cwal", "tl", "stardata")) -> list[dict]:
    """TvZ games of data/interim/build_orders.jsonl with both players: the Terran's first Academy, Comsat Station and
    Factory, the Zerg's Zergling orders by 4:00 (one order is two)."""
    games: dict[str, dict] = defaultdict(dict)
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r["matchup"] == "TvZ" and r["source"] in sources:
            games[r["sha1"]][r["race"]] = r
    out = []
    for g in games.values():
        if "T" not in g or "Z" not in g:
            continue
        t, z = g["T"], g["Z"]
        first = lambda r, name: min((i["frame"] for i in r["items"] if i["name"] == name and i["conf"] not in BAD_CONF),
                                    default=None)
        out.append({"src": t["source"], "end": t["duration_s"] * 24, "academy": first(t, "Academy"),
                    "comsat": first(t, "ComSat"), "factory": first(t, "Factory"),
                    "ling_orders_4": sum(1 for i in z["items"] if i["name"] == "Zergling" and i["conf"] not in BAD_CONF
                                         and i["frame"] <= 4 * 1440)})
    return out


def comsat_style(r: dict) -> str:
    """bio: an Academy before any Factory (or no Factory); mech: a Factory first."""
    return "mech" if r["factory"] is not None and (r["academy"] is None or r["factory"] < r["academy"]) else "bio"


PRESSURE_BINS = ((0, 2, "0-2"), (3, 5, "3-5"), (6, 10 ** 6, "6+"))   # Zergling orders by 4:00


def pressure_bin(orders: int) -> str:
    return next(name for lo, hi, name in PRESSURE_BINS if lo <= orders <= hi)


def comsat_table(rows: list[dict]) -> dict:
    """By style and pressure: games, the Academy's median, the Comsat by 6/7/8:00 (of the games still on), and the
    deciles of the Comsat's minute over every game (None past 10:00 or never: the share with none)."""
    out = {}
    groups = defaultdict(list)
    for r in rows:
        groups[(comsat_style(r), pressure_bin(r["ling_orders_4"]))].append(r)
        groups[(comsat_style(r), "all")].append(r)
    for (style, press), rs in sorted(groups.items()):
        res = {"games": len(rs), "academy_median": _med([r["academy"] for r in rs])}
        for m in (6, 7, 8):
            alive = [r for r in rs if r["end"] >= m * 1440]
            res[f"by_{m}"] = round(sum(1 for r in alive if r["comsat"] is not None and r["comsat"] <= m * 1440)
                                   / len(alive), 3) if alive else None
        mins = sorted(r["comsat"] / 1440 if r["comsat"] is not None and r["comsat"] <= 10 * 1440 else 99.0 for r in rs)
        res["deciles"] = [round(float(np.quantile(mins, q, method="lower")), 2) for q in np.arange(0.05, 1.0, 0.1)]
        out[f"{style} {press}"] = res
    return out


def stay_table(dirs: list[str]) -> dict:
    """The pros' first worker scout (eval/scouting_audit.py pros runs): by matchup, the deciles (5%, 15%, ... 95%) of
    the last minute it was at the enemy's main, of the scouts that got there."""
    by = defaultdict(list)
    for d in dirs:
        for line in open(Path(d) / "events.jsonl", encoding="utf-8"):
            r = json.loads(line)
            s = r.get("scout")
            if r["replay"].startswith("pro/") and s and s.get("arrived"):
                by[f"{r['race']}v{r['enemy']}"].append(s["last_there"] / 1440)
    return {k: {"n": len(v), "deciles": [round(float(np.quantile(v, q, method="lower")), 2) for q in np.arange(0.05, 1.0, 0.1)]}
            for k, v in sorted(by.items())}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pros")
    p.add_argument("--matchups", nargs="+", default=["TvZ", "PvZ", "PvT", "TvT", "ZvZ"],
                   help="the macro index's names: PvT holds TvP too; it has no PvP")
    p.add_argument("--games", type=int, default=100)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=4)
    priority.add_argument(p)
    q = sub.add_parser("gary")
    q.add_argument("--league", nargs="*", default=[])
    q.add_argument("--bench", nargs="*", default=[])
    q.add_argument("--out", required=True)
    q.add_argument("--workers", type=int, default=4)
    priority.add_argument(q)
    r = sub.add_parser("report")
    r.add_argument("dirs", nargs="+")
    r.add_argument("--json")
    c = sub.add_parser("comsat", help="the pros' TvZ Comsat timing by the Terran's style and the Zerg's early "
                                      "Zergling orders (build orders; Task 39b)")
    c.add_argument("--sources", nargs="+", default=["cwal"])
    s = sub.add_parser("stays", help="the pros' worker scout: when it last was at the enemy's main (Task 39b)")
    s.add_argument("dirs", nargs="+")
    args = ap.parse_args()
    if args.cmd == "comsat":
        from inventory import data_root
        t = comsat_table(comsat_rows(data_root() / "interim" / "build_orders.jsonl", tuple(args.sources)))
        print(json.dumps(t, indent=1))
        return
    if args.cmd == "stays":
        print(json.dumps(stay_table(args.dirs), indent=1))
        return
    if args.cmd == "report":
        res = report(args.dirs)
        if args.json:
            Path(args.json).write_text(json.dumps(res, indent=1), encoding="utf-8")
        return
    priority.apply(args.priority)
    jobs = pro_jobs(args.matchups, args.games) if args.cmd == "pros" else league_jobs(args.league) + bench_jobs(args.bench)
    run(jobs, Path(args.out), args.workers)
    report([args.out])


if __name__ == "__main__":
    main()
