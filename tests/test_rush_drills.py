"""eval/rush_drills.py's pure parts (Task 40b-2): one player's rows in a mirror, the second town hall, the Zerg's alarm
share, the workers lost on a pull's walk, and the early loss."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eval.rush_drills import alarm, hall2_s, paired, score, side_rows, walk_deaths  # noqa: E402


def _macro(f, workers, slot=None, side="T"):
    r = {"f": f, "kind": "decision", "side": side, "layer": "macro", "choice": "SCV", "in": {"workers": workers}}
    if slot is not None:
        r["slot"] = slot
    return r


def test_side_rows_mirror():
    rows = [_macro(10, 4, 3, "P"), _macro(10, 4, 1, "P"), _macro(20, 5, 3, "P"), {"schema": "records/v1"}]
    assert [r["slot"] for r in side_rows(rows, "P", "A")] == [1]
    assert [r["slot"] for r in side_rows(rows, "P", "B")] == [3, 3]
    plain = [_macro(10, 4), _macro(10, 4, side="Z")]
    assert side_rows(plain, "T", "A") == [plain[0]] and side_rows(plain, "T", "B") == [plain[0]]


def test_hall2_first_sent_placement():
    rows = [{"f": 2400, "kind": "order", "what": "place Barracks (1 selected)", "fate": "sent"},
            {"f": 3600, "kind": "order", "what": "Hatchery at (1, 2)", "fate": "retried"},
            {"f": 4800, "kind": "order", "what": "place Command Center (1 selected)", "fate": "sent"},
            {"f": 6000, "kind": "order", "what": "place Command Center (1 selected)", "fate": "sent"}]
    assert hall2_s(rows) == 200.0
    assert hall2_s(rows[:2]) is None


def test_alarm_share():
    rows = [_macro(100, 9, side="Z"), {"f": 200, "kind": "decision", "layer": "posture", "choice": "alarm on"},
            _macro(300, 9, side="Z"), _macro(400, 9, side="Z"),
            {"f": 500, "kind": "decision", "layer": "posture", "choice": "alarm off"}, _macro(600, 9, side="Z")]
    a = alarm(rows)
    assert a == {"starts": 1, "first_s": round(200 / 24), "share": 0.5}
    assert alarm([_macro(100, 9, side="Z")]) == {"starts": 0, "first_s": None, "share": 0.0}
    open_ = alarm([{"f": 24, "kind": "decision", "layer": "posture", "choice": "alarm on"}, _macro(48, 9)])
    assert open_["starts"] == 1 and open_["share"] == 1.0      # (an alarm never turned off: on to 12:00)


def test_walk_deaths():
    hall = (100, 100)
    track = {1: (240, 100, 100, True),            # lost at the hall, pulled
             2: (240, 100 + 20 * 32, 100, True),  # lost 20 tiles out, pulled: the walk
             3: (240, 100 + 20 * 32, 100, True),  # lost 20 tiles out, never pulled
             4: (240, 100, 100, False)}
    w = walk_deaths(track, {240: [hall]}, pulled={1, 2})
    assert w == {"workers_lost_8": 3, "pulled_lost_8": 2, "walk_lost_8": 1}
    assert walk_deaths({5: (24, 0, 0, True)}, {24: []}, {5})["walk_lost_8"] == 1   # (no finished hall left)


def test_score_early_loss():
    rows = [{"f": 24 * 60, "kind": "seen", "side": "T", "what": "fighters", "n": 6, "supply": 3, "near": "main"}]
    rows += [_macro(24 * s, w) for s, w in ((30, 8), (120, 14), (200, 18), (300, 7), (400, 9))]
    v = score(rows, "T", "time", 600, False)
    assert v["early_loss"] and v["collapse_s"] == 300 and v["workers_6"] == 7 and v["workers_8"] == 9
    assert score(rows[:4], "T", "lost", 470, False)["early_loss"]           # eliminated before 8:00
    assert not score(rows[:4], "T", "lost", 470, True)["early_loss"]        # its own gg
    assert not score(rows[:4], "T", "lost", 500, False)["early_loss"]


def test_paired_keys_on_map_seed():
    def g(m, s, e, w, res="time"):
        return {"map": m, "seed": s, "early_loss": e, "workers_8": w, "workers_6": w, "hall2_s": 100.0, "result": res}
    p = paired([g("a", 1, False, 20, "won"), g("b", 1, True, 5)], [g("a", 1, True, 10), g("c", 1, False, 30)])
    assert p["n"] == 1 and p["workers_8"]["median"] == 10 and p["early_base_only"] == 1
    assert p["result"] == {"better": 1, "worse": 0}


def test_task40b2_fold():
    """docs/EARLY_DEFENSE_AUDIT.md §8: only gz1dev took rushmacro+noalarm; pullfix stays opt-in; the played builds
    keep their posture."""
    from gary.agent.manifests import manifest_of
    z = manifest_of("gz1dev")
    assert z["macro"]["model"].endswith("Z_all_rush/model.pt") and z["posture"] == "normal" and z["macro"]["builds"] == []
    assert manifest_of("gz1")["posture"] == "zerg"
    for n in ("gt1dev", "gp1dev", "gt1", "gp1"):
        m = manifest_of(n)
        assert "_rush/" not in m["macro"]["model"], n
        assert "natural" not in ((m.get("fight") or {}).get("rule_options") or {}).get("pull", {}), n


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"{name} ok")
