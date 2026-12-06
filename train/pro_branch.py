"""The pros' conditional choice frequencies for the strategic trunk's branches (docs/REFOCUS.md §3.2, Phase 1 step 7b):
P_pro(branch | belief, context), what pros do, kept apart from how their games ended (printed, never decided on).

One branch so far, PREP_VS_LURKER (TvZ, the Terran). Its event, revised 2026-11-24 after step 7b (the user's decision,
"matched, chain A only"): at a moment, does the pro start the next missing item of the first chain not yet had within
WINDOW_S? The chains, CHAINS: Factory -> Machine Shop -> Siege Mode, then Starport -> Science Facility -> Science Vessel
(counted only once Siege Mode is had). A moment with both chains had is no moment. (The event "either chain's next
item" was read first, 0 games: the vessel chain's next item comes at 0.90+ whatever the pro believes, so with the
matched contrast it took the branch in 1 of 4 lurker games of step 7a.) Until then the event was Siege Mode alone, so a pro without a Machine Shop never took the
branch whatever they believed, and Gary's own Factory gated the trunk's start (step 7b: Fighting Spirit looked at 6:03
with the belief at 0.65-0.73 and started at 8:36). The fields, written before the table was read:
  the belief     the plan belief's cross-fitted odds of a lurker-first tech (train/plan_belief.py --oof: a fold that never
                 saw the game, never the retrospective label), in BUCKETS
  looked         Gate 1's split (gary/policy/plan_belief.py is_looked, the sighting states of ingest/sighting_dataset.py)
  own state      a and b, how far along each chain the pro is (0 to 3 items had, in order: ordered, by the frame)
  the minute     MINUTES' bounds
A cell needs MIN_N modern games; with fewer, the BACKOFF's next parent (the minute dropped, then the looked state, then
chain b, then chain a), each level's n printed. The trunk activates the branch where P_pro >= THRESHOLD
(gary/agent/trunk.py) and where the cell's interval is clear of its CONTRAST's (the same cell with the belief under 0.2,
at the same backoff level; step 7b's revision: the base rate of a chain's next item is high late whatever the Zerg went,
and the contrast keeps the part of the choice the belief makes). Revised again before this table met any of Gary's games
(2026-11-24, CONTRAST_LEVEL "finest"): the contrast is the most specific low-belief cell with MIN_N games, walked down
the backoff on its own, not the one at the high-belief cell's level. High beliefs come late, so a pooled low-belief cell
is mostly the early minutes: looked, without a Factory or Starport at 6-8 minutes, the pooled low-belief cell is 0.45
and the matched one 0.90 (a Factory then is the base rate, not an answer to lurkers).
The pros' moments are every 30 s from 2:30 to 10:00 (the belief's samples, at frame 24 t), a game counted once per cell
for n. Items by their frames: the buildings and Siege Mode from the build orders, the Science Vessel from the raw Train
commands (the build orders keep units only to 8:00).

    python -m train.pro_branch --oof runs/plan_belief/TvZ_T_oof_20261124/oof.npz
    python -m train.pro_branch --oof runs/plan_belief/TvZ_T_oof_20261124/oof.npz --branch PREP_VS_MUTA --turret-caps

PREP_VS_MUTA (2026-11-28, docs/DIRECTIVES.md §7): the same fields and backoff, its belief the odds of the spire-first
plans, its own state the ring (BRANCHES, ring_position), its minutes by the minute to 6:30. --turret-caps adds the pros'
turrets by the minute under a lurker belief (PREP_VS_LURKER's turret cut) to the table's meta.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

WINDOW_S = 120
BUCKETS = (0.2, 0.5, 0.8)                 # P(lurker first): <0.2, 0.2-0.5, 0.5-0.8, >=0.8
MINUTES = (360, 480)                      # s: before 6:00, 6:00-8:00, 8:00-10:00
MIN_N = 25
THRESHOLD = 0.5
CONTRAST = {"belief": 0}                  # the cell the branch's P_pro must clear (its interval above this one's)
CONTRAST_LEVEL = "finest"                 # the contrast cell: the most specific with MIN_N games (else "same": its level)
BACKOFF = (("belief", "looked", "a", "b", "minute"), ("belief", "looked", "a", "b"), ("belief", "a", "b"),
           ("belief", "a"), ("belief",))
BRANCH = "PREP_VS_LURKER"
TECH = "lurker first"
CHAINS = (("Factory", "Machine Shop", "Siege Mode"), ("Starport", "Science Facility", "Science Vessel"))   # Gary's names
REPLAY_NAMES = {"Siege Mode": "Tank Siege Mode"}
# PREP_VS_MUTA (TvZ, the Terran; docs/DIRECTIVES.md §5, 2026-11-28): an Engineering Bay, then the mineral-line ring
# counted as the play side counts it, by turrets against the bases standing (no map geometry): one turret a base, then
# two. The ring's position at a moment: 0 no Engineering Bay, 1 fewer turrets than bases, 2 fewer than twice the bases,
# 3 the ring had; its event: the Engineering Bay (position 0) or a Missile Turret (1-2) ordered within WINDOW_S. The
# bases: the starting one and every Command Center ordered since (as eval/answer_time.py, from the build orders).
# The branches by (matchup, race) (2026-12-03, docs/PVZ_TRUNK.md: a second matchup), each carrying its event's items:
# "chains" (its chains in order; "names": the replay's name of an item -> the race's; "raw": units read from the raw
# Train commands, the build orders keeping units only to 8:00) or "ring" (its first building, the unit counted against
# the town halls "per": the start and every one ordered since).
BRANCHES_BY = {
    ("TvZ", "T"): {
        "PREP_VS_LURKER": {"tech": "lurker first", "kind": "chains", "chains": CHAINS, "names": REPLAY_NAMES,
                           "raw": ("Science Vessel",)},
        "PREP_VS_MUTA": {"tech": "spire first", "kind": "ring",
                         "ring": {"first": "Engineering Bay", "unit": "Missile Turret", "per": ["Command Center"]},
                         # (by the minute to 6:00: the pros' Engineering Bay comes at a median 4:41, and a pooled "before
                         # 6:00" cell took the branch at the first sample, 2:30, in every game)
                         "minutes": (210, 270, 330, 390, 480)}},
    # (2026-12-03, docs/PVZ_TRUNK.md §3: measured offline, not wired) the Protoss's detection chain, the one
    # candidate reaction whose pros' rate moves with the belief; against lurker first (the rule's candidate: 14.6% false
    # starts, mostly in hydralisk games) and against the Den's tech, lurker first or hydralisks (exploratory)
    ("PvZ", "P"): {
        "PREP_VS_LURKER": {"tech": "lurker first", "kind": "chains", "raw": ("Observer",),
                           "chains": (("Robotics Facility", "Observatory", "Observer"),)},
        "PREP_VS_DEN": {"tech": "lurker first+hydralisks", "kind": "chains", "raw": ("Observer",),
                        "chains": (("Robotics Facility", "Observatory", "Observer"),)},
    },
    # (2026-12-05, docs/ZVT_TRUNK.md §4: measured offline, not wired) the Zerg against the Terran's plans. No candidate
    # passed every bar on one plan. PREP_VS_MECH: the Spire then Scourge against either Factory plan (merged,
    # exploratory: taken in 68% of 849 games, 2.6% false starts, P_pro 0.46 / 0.31). PREP_VS_BIO: the Den then
    # Lurker Aspect against standard bio (the rule's own plan: taken 95%, false starts 9.2%, P_pro 0.40 / 0.32, under
    # the 0.10 contrast)
    ("TvZ", "Z"): {
        "PREP_VS_MECH": {"tech": "Factory and vultures+Factory and Starport", "kind": "chains", "raw": ("Scourge",),
                         "chains": (("Spire", "Scourge"),)},
        "PREP_VS_BIO": {"tech": "standard bio", "kind": "chains", "chains": (("Hydralisk Den", "Lurker Aspect"),)},
    },
}


def is_tech(plan_tech: str, tech: str) -> bool:
    """A plan's tech part against a branch's tech ("A+B": either)."""
    return plan_tech in tech.split("+")
BRANCHES = BRANCHES_BY[("TvZ", "T")]      # (the first matchup's, by name: what older callers read)


def branches(matchup: str, race: str) -> dict:
    return BRANCHES_BY.get((matchup, race), {})


def game_state(r: dict, spec: dict) -> dict:
    """A build-order row's items as the branch counts them: {"have": item -> first frame} (chains; its raw units added
    by first_trains) or {"first", "units", "halls"} frames (a ring)."""
    if spec["kind"] == "ring":
        rg = spec["ring"]
        built = [it for it in r["items"] if it.get("conf") in ("confirmed", "ordered")]
        return {"first": min((it["frame"] for it in built if it["name"] == rg["first"]), default=1e12),
                "units": sorted(it["frame"] for it in built if it["name"] == rg["unit"]),
                "halls": sorted(it["frame"] for it in built if it["name"] in rg["per"])}
    rename = {spec.get("names", {}).get(n, n): n for ch in spec["chains"] for n in ch}
    raw = set(spec.get("raw", ()))
    have = {}
    for it in r["items"]:
        n = rename.get(it["name"])
        if n is not None and n not in raw and n not in have:
            have[n] = it["frame"]
    # (an item "<name> #k": the k-th of that name, by its frame; TvZ_Z's "Hatchery #2", the third hatchery with the
    # starting one, 2026-12-05 docs/ZVT_TRUNK.md)
    for n in {n for ch in spec["chains"] for n in ch if " #" in n}:
        base, k = n.rsplit(" #", 1)
        frames = sorted(it["frame"] for it in r["items"] if it["name"] == base)
        if len(frames) >= int(k):
            have[n] = frames[int(k) - 1]
    return {"have": have}


def ring_labels(rg: dict) -> tuple:
    """A ring's stages in words (TvZ's: RING)."""
    return (rg["first"], f"{rg['unit']} x1 a base", f"{rg['unit']} x2 a base")


def first_trains(job):
    """The player's first Train command (a Zerg's: Unit Morph, from a larva or a Hydralisk) of each named unit (frame)
    from the raw commands: {name: frame}, or None if unreadable."""
    rel, sha1, name, units = job
    from cmdcache import F, N, P, T, load_game
    from inventory import data_root, find_screp
    try:
        game = load_game(find_screp(None), data_root() / "raw" / rel, sha1, data_root() / "interim" / "cmdcache")
    except Exception:  # noqa: BLE001
        return None
    pid = next((p["id"] for p in game["players"] if p["name"] == name and not p["observer"]), None)
    out = {}
    for c in game["cmds"]:
        if c[P] == pid and c[T] in ("Train", "Unit Morph") and c[N] in units and c[N] not in out:
            out[c[N]] = c[F]
    return out


def moment(spec: dict, st: dict, f: int):
    """A branch's moment at frame f: (own position [a, b], the event: the next missing item started within WINDOW_S),
    or None where there is no branch left to take (every chain had, the ring had)."""
    if spec["kind"] == "ring":
        pos = [ring_position(st, f), 0]
        if pos[0] == len(RING):
            return None
        yes = f < st["first"] <= f + 24 * WINDOW_S if pos[0] == 0 else any(f < x <= f + 24 * WINDOW_S for x in st["units"])
        return pos, bool(yes)
    chains = spec["chains"]
    pos = [position(ch, st["have"], f) for ch in chains]
    if all(k == len(ch) for k, ch in zip(pos, chains)):
        return None
    j = next(i for i, (k, ch) in enumerate(zip(pos, chains)) if k < len(ch))     # (the first chain not had)
    pos = pos + [0] * (2 - len(pos))
    return pos, bool(f < st["have"].get(chains[j][pos[j]], 1e12) <= f + 24 * WINDOW_S)
RING = ("Engineering Bay", "Missile Turret x1 a base", "Missile Turret x2 a base")
TURRET_CAP_Q = 0.9                        # the pros' turrets by the minute under a lurker belief: this quantile
TURRET_CAP_BELIEF = 0.5                   # ...at P(lurker first) this high or more
# --pin (docs/DIRECTIVES.md §11): what a pinned table's meta tells the trunk beyond its cells, by branch, in the race's
# names. own_state: how the trunk counts the cell's own state (a ring: the first building, then the unit against the
# town halls; gary/agent/selector.py ProFrequencyScorer.fields). unit_caps: the pros' count of a unit by the minute
# while the directive is engaged (PREP_VS_LURKER's turret cut, a STOP-GAP in AGENTS.md), none while a sibling is active
OWN_STATE = {"PREP_VS_MUTA": {"kind": "ring", "first": "Engineering Bay", "unit": "Missile Turret",
                              "per": ["Command Center"]}}
UNIT_CAPS = {"PREP_VS_LURKER": {"unit": "Missile Turret", "unless_active": ["PREP_VS_MUTA"]}}
# --fields (Phase 3 step 2, docs/PHASE3_AUDIT.md §5; ARCHITECTURE.md §7.6 step 5: the feature set versioned in the
# table's meta and every branch_select record): own-state fields the ceiling audit found the tables missing, each
# optional (a moment without it reads the v1 levels: the backoff tries the fields first, then drops them). "style": the
# player's own opening style (taxonomy v2's id; play's macro tracker style, OwnContext.style); "eco": a coarse own-economy
# bucket, its count by the race's names (play's OwnContext.units), per branch. A missing value is "?" (no cell).
FIELD_SETS = {"v1": (), "v2a": ("style",), "v2b": ("style", "eco")}
ECO = {"PREP_VS_MUTA": {"name": "bases", "count": {"T": ["Command Center"], "Z": ["Hatchery", "Lair", "Hive"],
                                                   "P": ["Nexus"]}, "buckets": [2, 3]},
       "PREP_VS_LURKER": {"name": "workers", "count": {"T": ["SCV"], "Z": ["Drone"], "P": ["Probe"]},
                          "buckets": [20, 30]}}
UNKNOWN = "?"


def backoff_with(extra: tuple, base=BACKOFF) -> tuple:
    """The backoff with extra fields: every base level with all of them, then with one fewer (the last dropped first), and
    the base itself last (v1's levels: a moment without the fields reads the same cells as v1)."""
    out = []
    for k in range(len(extra), 0, -1):
        out += [tuple(extra[:k]) + tuple(level) for level in base]
    return tuple(out) + tuple(tuple(level) for level in base)


def eco_bucket(spec: dict, n: float | None) -> int | str:
    return UNKNOWN if n is None else int(np.searchsorted(spec["buckets"], n, side="right"))


def wilson(p: float, n: int, z: float = 1.96) -> tuple[float, float]:
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def build_cells(moments, backoff) -> dict:
    """The table's cells from moments (fields, yes, game, won): per backoff level's key, P(yes) with its Wilson interval
    on games (a game's rows aren't independent), games, rows and the pros' win rates (context only). A level whose
    fields hold UNKNOWN gets no cell from that moment."""
    cells = defaultdict(lambda: {"rows": 0, "yes": 0, "games": set(), "won_yes": [0, 0], "won_no": [0, 0]})
    for fields, yes, rel, won in moments:
        for level in backoff:
            if any(fields.get(k, UNKNOWN) == UNKNOWN for k in level):
                continue
            c = cells[key_of(fields, level)]
            c["rows"] += 1
            c["yes"] += int(yes)
            c["games"].add(rel)
            w = c["won_yes"] if yes else c["won_no"]
            w[0] += int(won)
            w[1] += 1
    table = {}
    for k, c in cells.items():
        n = len(c["games"])
        p = c["yes"] / c["rows"]
        lo, hi = wilson(p, n)
        table[k] = {"p": round(p, 3), "lo": round(lo, 3), "hi": round(hi, 3), "games": n, "rows": c["rows"],
                    "pro_won_if_taken": round(c["won_yes"][0] / c["won_yes"][1], 3) if c["won_yes"][1] else None,
                    "pro_won_if_not": round(c["won_no"][0] / c["won_no"][1], 3) if c["won_no"][1] else None}
    return table


def bucket(p: float) -> int:
    return int(np.searchsorted(BUCKETS, p, side="right"))


def minute_of(t: float) -> int:
    return int(np.searchsorted(MINUTES, t, side="right"))


def position(chain: tuple, have: dict, f: int) -> int:
    """Items of the chain had by frame f, in order (the index of its next missing item)."""
    k = 0
    while k < len(chain) and have.get(chain[k], 1e12) <= f:
        k += 1
    return k


def ring_position(g: dict, f: int) -> int:
    """A ring's position at frame f: 0 no first building (PREP_VS_MUTA's Engineering Bay), 1 its units (turrets) under
    the bases, 2 under twice, 3 had. g: game_state's {"first", "units", "halls"} (or the older "Engineering Bay",
    "turrets", "cc")."""
    if g.get("first", g.get("Engineering Bay", 1e12)) > f:
        return 0
    bases = 1 + sum(1 for x in g.get("halls", g.get("cc", ())) if x <= f)
    units = sum(1 for x in g.get("units", g.get("turrets", ())) if x <= f)
    return 1 if units < bases else 2 if units < 2 * bases else 3


def turret_caps(d, p_lurk, games: dict) -> dict:
    """The pros' Missile Turrets ordered by each minute at moments with P(lurker first) >= TURRET_CAP_BELIEF: the
    TURRET_CAP_Q quantile, the median and n games, by minute (PREP_VS_LURKER's turret cut, docs/DIRECTIVES.md §5.2)."""
    by = defaultdict(dict)                         # minute -> game -> turrets by then (a game counted once a minute)
    for rel, t, p in zip(d["rel_path"], d["t"], p_lurk):
        rel, t = str(rel), int(t)
        if rel in games and p >= TURRET_CAP_BELIEF:
            by[t // 60][rel] = sum(1 for x in games[rel].get("units", games[rel].get("turrets", ())) if x <= 24 * t)
    return {m: {"q": float(np.quantile(list(v.values()), TURRET_CAP_Q)), "median": float(np.median(list(v.values()))),
                "games": len(v)} for m, v in sorted(by.items()) if len(v) >= MIN_N}


def vessels(job):
    """The pro's first Science Vessel order (frame) from the raw commands, None if none or unreadable."""
    rel, sha1, name = job
    from cmdcache import F, N, P, T, load_game
    from inventory import data_root, find_screp
    try:
        game = load_game(find_screp(None), data_root() / "raw" / rel, sha1, data_root() / "interim" / "cmdcache")
    except Exception:  # noqa: BLE001
        return None
    pid = next((p["id"] for p in game["players"] if p["name"] == name and not p["observer"]), None)
    return min((c[F] for c in game["cmds"] if c[P] == pid and c[T] == "Train" and c[N] == "Science Vessel"), default=None)


def pin(src: Path, out: Path, caps_from: Path | None = None) -> dict:
    """A table pinned for the trunk: src's cells as they are, its meta with OWN_STATE's and, from caps_from (a table
    built with --turret-caps), UNIT_CAPS' per-minute caps (the quantile, an int, by the minute as a string)."""
    t = json.loads(Path(src).read_text(encoding="utf-8"))
    branch = t["meta"]["branch"]
    if branch in OWN_STATE:
        t["meta"]["own_state"] = OWN_STATE[branch]
    if branch in UNIT_CAPS and caps_from is not None:
        c = json.loads(Path(caps_from).read_text(encoding="utf-8"))["meta"]["turret_caps"]
        t["meta"]["unit_caps"] = {"units": {UNIT_CAPS[branch]["unit"]: {m: int(round(v["q"])) for m, v in c["by_minute"].items()}},
                                  "unless_active": UNIT_CAPS[branch]["unless_active"], "q": c["q"], "belief": c["belief"],
                                  "games": {m: v["games"] for m, v in c["by_minute"].items()},
                                  "from": Path(caps_from).name, "after_last": "the last minute's cap holds"}
    t["meta"]["pinned_from"] = Path(src).name
    Path(out).write_text(json.dumps(t, indent=1), encoding="utf-8")
    return t["meta"]


def key_of(fields: dict, level: tuple) -> str:
    return "|".join(f"{k}={fields[k]}" for k in level)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--oof", help="train/plan_belief.py --oof's oof.npz")
    ap.add_argument("--pin", metavar="TABLE", help="no table built: TABLE pinned for the trunk to --out (its cells as "
                    "they are, OWN_STATE's and, with --caps-from, UNIT_CAPS' meta added)")
    ap.add_argument("--caps-from", metavar="TABLE", help="with --pin: a table built with --turret-caps")
    ap.add_argument("--matchup", default="TvZ")
    ap.add_argument("--race", default="T")
    ap.add_argument("--out")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--branch", default=BRANCH, choices=sorted({b for v in BRANCHES_BY.values() for b in v}))
    ap.add_argument("--turret-caps", action="store_true", help="also the pros' turrets by the minute under a lurker belief")
    ap.add_argument("--fields", default="v1", choices=sorted(FIELD_SETS),
                    help="the feature set (FIELD_SETS): v1; v2a + own style; v2b + own style and the branch's coarse "
                         "economy (from the build orders: bases only; eval/table_fields.py reads workers offline)")
    args = ap.parse_args()
    if args.pin:
        meta = pin(Path(args.pin), Path(args.out), Path(args.caps_from) if args.caps_from else None)
        print(json.dumps({k: meta[k] for k in ("branch", "pinned_from") + tuple(k for k in ("own_state", "unit_caps") if k in meta)}))
        return
    if args.branch not in branches(args.matchup, args.race):
        sys.exit(f"no branch {args.branch} for {args.race} in {args.matchup} (BRANCHES_BY)")
    spec = branches(args.matchup, args.race)[args.branch]
    tech = spec["tech"]
    minutes = spec.get("minutes", MINUTES)
    from inventory import data_root
    from gary.policy.plan_belief import is_looked
    from train.plan_belief import parts
    d = np.load(args.oof, allow_pickle=True)
    names = [str(n) for n in d["names"]]
    lurk = np.array([parts(n)[2] == "lurker first" for n in names])
    p_lurk = d["odds"][:, lurk].sum(1)
    p_branch = d["odds"][:, np.array([is_tech(parts(n)[2], tech) for n in names])].sum(1)
    sd = np.load(data_root() / "interim" / "sightings" / f"{args.matchup}_{args.race}.npz")
    looked = {(str(r), int(s), int(t)): is_looked(f) for r, s, t, f in zip(sd["rel_path"], sd["slot"], sd["t"], sd["features"])}
    extra = FIELD_SETS[args.fields]
    eco = ECO.get(args.branch) if "eco" in extra else None
    if eco is not None and eco["name"] != "bases":
        sys.exit(f"--fields {args.fields}: {args.branch}'s economy ({eco['name']}) isn't in the build orders; "
                 "eval/table_fields.py reads it offline")
    styles = {}
    if "style" in extra:
        tax = json.load(open(REPO / "data" / "interim" / "taxonomy" / "v2" / f"{args.matchup}_{args.race}.json", encoding="utf-8"))
        styles = tax["assignments"]
    games, jobs, states = {}, [], {}
    for line in open(data_root() / "interim" / "build_orders.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("matchup") != args.matchup or r.get("race") != args.race or r.get("source") != "cwal":
            continue
        states[r["rel_path"]] = game_state(r, spec)
        games[r["rel_path"]] = (states[r["rel_path"]], bool(r.get("won")))
        if "style" in extra:
            st = styles.get(f"{r['rel_path']}|{r['player']}")
            styles[r["rel_path"]] = int(st) if st is not None else UNKNOWN
        jobs.append((r["rel_path"], r["sha1"], r["player"], tuple(spec.get("raw", ()))))
    from concurrent.futures import ProcessPoolExecutor
    if spec.get("raw"):
        with ProcessPoolExecutor(args.workers) as pool:
            for (rel, *_), got in zip(jobs, pool.map(first_trains, jobs, chunksize=16)):
                if got:
                    states[rel]["have"].update(got)
    moments, used, skipped = [], 0, defaultdict(int)
    backoff = backoff_with(extra)
    for rel, slot, t, p in zip(d["rel_path"], d["slot"], d["t"], p_branch):
        rel, slot, t = str(rel), int(slot), int(t)
        if rel not in games:
            skipped["no build order"] += 1
            continue
        if (rel, slot, t) not in looked:
            skipped["no sighting state"] += 1
            continue
        st, won = games[rel]
        f = 24 * t
        m = moment(spec, st, f)
        if m is None:
            continue                                   # (every chain had, the ring had: no branch left to take)
        pos, yes = m
        fields = {"belief": bucket(float(p)), "looked": int(looked[(rel, slot, t)]), "a": pos[0], "b": pos[1],
                  "minute": int(np.searchsorted(minutes, t, side="right"))}
        if "style" in extra:
            fields["style"] = styles.get(rel, UNKNOWN)
        if eco is not None:
            fields["eco"] = eco_bucket(eco, 1 + sum(1 for x in st.get("halls", ()) if x <= f))
        used += 1
        moments.append((fields, yes, rel, won))
    table = build_cells(moments, backoff)
    out = Path(args.out) if args.out else REPO / "runs" / "selector" / f"{args.matchup}_{args.race}_{args.branch}_{time.strftime('%Y%m%d')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    meta = {"branch": args.branch, "matchup": args.matchup, "race": args.race, "tech": tech, "window_s": WINDOW_S,
            "buckets": BUCKETS, "minutes": minutes,
            "chains": spec["chains"] if spec["kind"] == "chains" else (ring_labels(spec["ring"]),),
            **({"ring": spec["ring"]} if spec["kind"] == "ring" else {}),
            "event": "the next missing item of the first chain not had, started within window_s" if spec["kind"] == "chains"
            else "the Engineering Bay (position 0) or a Missile Turret (1-2) ordered within window_s; the ring counted by turrets "
            "against the bases standing", "min_n": MIN_N, "threshold": THRESHOLD,
            "contrast": CONTRAST, "contrast_level": CONTRAST_LEVEL,
            "backoff": backoff, "oof": Path(args.oof).parent.name, "moments": used,
            # (the feature set, docs/ARCHITECTURE.md §7.6 step 5: the trunk records it in every branch_select)
            "feature_set": args.fields, "fields_extra": list(extra),
            **({"eco": {"name": eco["name"], "count": eco["count"][args.race], "buckets": eco["buckets"]}} if eco else {}),
            "games": len({str(r) for r in d["rel_path"]} & set(games)), "skipped": dict(skipped)}
    if args.turret_caps:
        meta["turret_caps"] = {"belief": TURRET_CAP_BELIEF, "q": TURRET_CAP_Q, "by_minute": turret_caps(d, p_lurk, states)}
        print("the pros' turrets by the minute at P(lurker first) >= %.1f: " % TURRET_CAP_BELIEF + "; ".join(
            f"{m}:00 q{TURRET_CAP_Q:.0%} {c['q']:.0f} (median {c['median']:.0f}, n {c['games']})" for m, c in meta["turret_caps"]["by_minute"].items()))
    out.write_text(json.dumps({"meta": meta, "cells": table}, indent=1), encoding="utf-8")
    print(f"{used} moments of {meta['games']} modern games (skipped {dict(skipped)}) -> {out}")
    blab = ["<0.2", "0.2-0.5", "0.5-0.8", ">=0.8"]
    edges = [150] + list(minutes) + [600]
    mlab = [f"{a // 60}:{a % 60:02d}-{b // 60}:{b % 60:02d}" for a, b in zip(edges, edges[1:])]
    for b in range(4):
        for a in range(4):
            for v in range(4):
                for lk in (1, 0):
                    row = []
                    for mi in range(len(mlab)):
                        c = table.get(key_of({"belief": b, "looked": lk, "a": a, "b": v, "minute": mi}, BACKOFF[0]))
                        row.append(f"{mlab[mi]} {c['p']:.2f} n{c['games']}" if c else f"{mlab[mi]} -")
                    par = table.get(key_of({"belief": b, "looked": lk, "a": a, "b": v}, BACKOFF[1]))
                    if par is None:
                        continue
                    print(f"  P({tech}) {blab[b]:7s} a{a} b{v} {'looked' if lk else 'unlooked':8s}: " + "; ".join(row)
                          + f" | all minutes {par['p']:.2f} n{par['games']} (pros won {par['pro_won_if_taken']} if taken, "
                            f"{par['pro_won_if_not']} if not)")

if __name__ == "__main__":
    main()
