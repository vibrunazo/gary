"""The re-simulator's detected view against play's (docs/DIRECTIVES.md §12-13): resim/gary_resim.cpp writes
seen_detected beside seen, a cloaked or burrowed enemy unit counted only for a player who detects it, as
env/gary_env.cpp's visible_to shows it in play. On one modern replay of each matchup (and LC311b's Fighting Spirit
4005 drill where it is on disk: two burrowed Lurkers in sight at 8:00, undetected), every 30 s from 4:00 to 12:00, for
each player:
  - seen_detected <= seen, type by type;
  - seen_detected equals play's view (Game.scenario's observe, the units visible_to the player), type by type, the
    turret subunits aside (the replays count a tank's or a Goliath's turret, play doesn't: #50);
  - where the dataset's seen and its detected view differ, only cloakable or burrowing types differ.
Needs the game data, the re-simulator and the replays (skips without them); a few minutes.

Run: python -m pytest tests/test_resim_detection.py   (or plain: python tests/test_resim_detection.py)
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

SUBUNITS = {4, 6, 31, 18, 24, 26}       # Goliath, tank (both modes) and hero turrets: the replays count them (#50)
# the types that can be undetected in sight: cloaked or burrowed units, and Spider Mines (a burrowed mine)
CLOAKABLE = {1, 8, 13, 14, 16, 19, 21, 27, 28, 37, 38, 39, 41, 46, 50, 54, 61, 63, 64, 65, 66, 71, 74, 75, 76, 77,
             78, 80, 84, 86, 87, 88, 91, 97, 103}
DRILL = REPO / "runs" / "league" / "LC311b" / "Fighting Spirit 1.4" / "gt1dev+noanswers+trunk+scansample+trunkcaps_seed4005.rep"


def _replays() -> list[Path]:
    from inventory import data_root
    out, got = [], set()
    idx = data_root() / "interim" / "resim_index.jsonl"
    if not idx.exists():
        return out
    for line in open(idx, encoding="utf-8"):
        r = json.loads(line)
        if r.get("ok") and r["rel_path"].startswith("cwal/") and r["matchup"] not in got and r.get("desync_minute") is None:
            p = data_root() / "raw" / r["rel_path"]
            if p.exists():
                got.add(r["matchup"])
                out.append(p)
    return out + ([DRILL] if DRILL.exists() else [])


def _check(rep: Path) -> tuple[int, int]:
    """(frames checked, player-frames with an undetected unit in sight)."""
    from gary.env import Game
    from macro_dataset import run_resim
    lines = run_resim(str(rep.resolve()))
    snaps = {r["frame"]: r for r in lines if r["type"] == "snapshot"}
    assert snaps and all("seen_detected" in p for p in next(iter(snaps.values()))["players"]), "no seen_detected"
    g = Game.scenario(str(rep))
    n, hidden = 0, 0
    for f in sorted(f for f in snaps if f % 720 == 0 and 4 * 1440 <= f <= 12 * 1440):
        if g.frame < f:
            g.step(f - g.frame)
        if g.frame != f:
            continue
        obs = g.observe()
        n += 1
        for p in snaps[f]["players"]:
            slot = p["slot"]
            env = Counter(u["type"] for u in obs["units"] if u["owner"] not in (slot, 11) and u["type"] < 228
                          and u["type"] not in SUBUNITS and (u.get("visible_to", 0) >> slot) & 1)
            det = {int(k): v for k, v in p.get("seen_detected", {}).items() if int(k) not in SUBUNITS}
            sight = {int(k): v for k, v in p.get("seen", {}).items() if int(k) not in SUBUNITS}
            for k in set(det) | set(sight):
                assert det.get(k, 0) <= sight.get(k, 0), (rep.name, f, slot, k)
                if det.get(k, 0) < sight.get(k, 0):
                    assert k in CLOAKABLE, (rep.name, f, slot, k, "differs but can't be cloaked or burrowed")
            assert {k: v for k, v in det.items() if v} == {k: v for k, v in env.items() if v}, \
                (rep.name, f, slot, {k: (det.get(k, 0), env.get(k, 0)) for k in set(det) | set(env) if det.get(k, 0) != env.get(k, 0)})
            hidden += int(any(det.get(k, 0) < sight.get(k, 0) for k in sight))
    return n, hidden


def test_detected_view_matches_play():
    reps = _replays()
    if not reps:
        print("skip: no replays or data")
        return
    for rep in reps:
        n, hidden = _check(rep)
        print(f"ok {rep.name[:60]}: {n} frames, {hidden} player-frames with an undetected unit in sight")
        if rep == DRILL:
            assert hidden >= 1, "the drill's two burrowed Lurkers at 8:00 not told apart"


if __name__ == "__main__":
    test_detected_view_matches_play()
