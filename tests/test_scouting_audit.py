"""The scouting audit's own arithmetic without a game (eval/scouting_audit.py, docs/SCOUTING_AUDIT.md): the means'
groups, the story read from a game's records, and a group's numbers on made-up player-games (every race).

Run: python -m pytest tests/test_scouting_audit.py   (or plain: python tests/test_scouting_audit.py)
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from eval import scouting_audit as A  # noqa: E402
from eval.scouting import PLAN_TECH  # noqa: E402

M = 1440  # frames a minute


def test_means_groups():
    assert A.means_group("SCV") == A.means_group("Probe") == A.means_group("Drone") == "worker"
    for m in ("scan", "building", "Overlord", "Observer", "Corsair"):
        assert A.means_group(m) == m
    assert A.means_group("Mutalisk") == "air army"
    assert A.means_group("Wraith") == "air army"
    assert A.means_group("Zergling") == "ground army"
    assert A.means_group("Dragoon") == "ground army"


def test_records_story_per_side():
    rows = [{"f": 1700, "kind": "note", "side": "T", "text": "scout found the enemy base, heading home"},
            {"f": 2000, "kind": "note", "side": "T", "text": "scout isn't going: another SCV"},
            {"f": 8000, "kind": "note", "side": "T", "text": "scans the enemy's main (100, 200), sampled at the pros' rate"},
            {"f": 8100, "kind": "note", "side": "T", "text": "scans burrowed lurkers at 10,20"},
            {"f": 30, "kind": "decision", "side": "Z", "layer": "army", "choice": "scouting the start (1, 2)"},
            {"f": 3000, "kind": "decision", "side": "Z", "layer": "army", "choice": "watch post (3, 4)"},
            {"kind": "result"}]                                   # (a record with no frame is skipped)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "g.records.jsonl"
        p.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n", encoding="utf-8")
        s = A.records_story(p)
        assert A.records_story(Path(d) / "missing.records.jsonl") == {}
    assert s["T"]["found"]["first"] == 1700
    assert s["T"]["stuck"]["n"] == 1
    assert s["T"]["scansample"]["n"] == 1
    assert s["T"]["scan_any"]["n"] == 2
    assert s["Z"]["post_decision"]["n"] == 2 and s["Z"]["post_decision"]["first"] == 30


def _row(race, enemy, end, looks, stood, seen, scout=None, starts=4, scans=()):
    return {"replay": f"gary/R1/map/g{race}{enemy}.rep", "label": "dev", "race": race, "enemy": enemy, "starts": starts,
            "end": end, "looks": looks, "known": [looks[0][0], True] if looks else None,
            "stood": {str(k): v for k, v in stood.items()}, "seen": {str(k): v for k, v in seen.items()},
            "means": {str(k): "SCV" for k in seen}, "scout": scout, "scans": list(scans), "at_min": {}}


def test_summary_every_race_and_the_ended_games():
    for race, enemy in (("T", "Z"), ("P", "Z"), ("Z", "T"), ("Z", "P"), ("T", "T"), ("Z", "Z"), ("P", "P"), ("P", "T")):
        t = min(PLAN_TECH[enemy])
        scout = {"left": 60 * 24, "arrived": 2 * M, "last_there": 2 * M + 30 * 24, "died": None, "home": 3 * M,
                 "tech_there": []}
        a = _row(race, enemy, 8 * M + 48, [[2 * M, 0.3, "SCV"], [5 * M, 0.6, "scan"]], {t: 4 * M}, {t: 5 * M}, scout,
                 scans=[(5 * M, "main")] if race == "T" else ())
        b = _row(race, enemy, 3 * M, [], {t: 2 * M}, {})        # ended at 3:00: counted at 2:00 only
        s = A.summarize([a, b])
        assert s["minutes"][2]["n"] == 2 and s["minutes"][4]["n"] == 1 and s["minutes"][8]["n"] == 1
        assert s["minutes"][2]["main_looked"] == 0.5
        assert s["minutes"][4]["main_good"] == 0.0 and s["minutes"][6]["main_good"] == 1.0
        assert s["minutes"][4]["plan_seen_given_stood"] == [0.0, 1]
        assert s["minutes"][6]["plan_seen_given_stood"] == [1.0, 1]
        assert s["first_main_look_by"] == {"worker": 1}
        assert s["plan_tech_first_seen_by"] == {"worker": 1}
        assert s["worker_scout"]["3-4-start"]["stay_s"] == "30"
        assert s["worker_scout"]["3-4-start"]["home"] == 1
        assert ("scans" in s) == (race == "T")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
