"""The trunk's optional own-state table fields without data (fast; docs/PHASE3_AUDIT.md §5): the v2 backoff tries
the fields first and ends on v1's levels; a moment whose style is unknown reads v1's cells; the scorer adds the fields
only for a table that names them (a v1 table reads exactly as before); state_of round-trips them for the faithfulness
re-query; the branch_select record carries the table's feature set; Coach words them.

Run: python -m pytest tests/test_table_fields.py   (or plain: python tests/test_table_fields.py)
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

import train.pro_branch as PB  # noqa: E402
from gary.agent.selector import ProFrequencyScorer, state_of  # noqa: E402

OWN = {"kind": "ring", "first": "Engineering Bay", "unit": "Missile Turret", "per": ["Command Center"]}
ECO = {"name": "bases", "count": ["Command Center"], "buckets": [2, 3]}


def _meta(fset: str) -> dict:
    extra = PB.FIELD_SETS[fset]
    return {"tech": "spire first", "buckets": list(PB.BUCKETS), "minutes": [210, 270, 330, 390, 480],
            "backoff": [list(x) for x in PB.backoff_with(extra)], "min_n": 2, "threshold": 0.5,
            "contrast": {"belief": 0}, "contrast_level": "finest", "own_state": OWN, "chains": [list(PB.RING)],
            "feature_set": fset, "fields_extra": list(extra), "matchup": "TvZ", "race": "T",
            **({"eco": ECO} if "eco" in extra else {})}


def test_backoff_tries_the_fields_first_then_v1():
    b = PB.backoff_with(("style", "eco"))
    n = len(PB.BACKOFF)
    assert len(b) == 3 * n
    assert all(lv[:2] == ("style", "eco") for lv in b[:n])
    assert all(lv[0] == "style" and "eco" not in lv for lv in b[n:2 * n])
    assert list(b[2 * n:]) == [tuple(x) for x in PB.BACKOFF]
    assert PB.backoff_with(()) == tuple(tuple(x) for x in PB.BACKOFF)


def test_unknown_style_feeds_and_reads_only_v1_cells():
    meta = _meta("v2a")
    base = {"belief": 3, "looked": 1, "a": 1, "b": 0, "minute": 2}
    moments = [({**base, "style": 1}, 1, f"g{k}", 1) for k in range(3)] + \
              [({**base, "style": PB.UNKNOWN}, 0, f"u{k}", 0) for k in range(3)]
    cells = PB.build_cells(moments, PB.backoff_with(("style",)))
    assert not any("style=?" in k for k in cells)
    finest_v1 = PB.key_of(base, PB.BACKOFF[0])
    assert cells[finest_v1]["games"] == 6 and cells["style=1|" + finest_v1]["games"] == 3
    key, level, cell, _, _ = ProFrequencyScorer.read(meta, cells, {**base, "style": 1})
    assert key.startswith("style=1|") and cell["p"] == 1.0
    key, level, cell, _, _ = ProFrequencyScorer.read(meta, cells, {**base, "style": PB.UNKNOWN})
    assert key == finest_v1 and level == len(PB.BACKOFF)          # (the first v1 level, after the style block)


def test_fields_only_where_the_table_names_them():
    belief = NS(tech_probs={"spire first": 0.9}, sightings=NS(looked=True))
    ctx = NS(frame=300 * 24, units={"Command Center": 2, "Engineering Bay": 1}, researched=frozenset(), style=3)
    f1 = ProFrequencyScorer.fields(_meta("v1"), belief, ctx)
    assert "style" not in f1 and "eco" not in f1                   # (a v1 table reads as before)
    f2 = ProFrequencyScorer.fields(_meta("v2b"), belief, ctx)
    assert f2["style"] == 3 and f2["eco"] == 1 and {k: f2[k] for k in f1} == f1
    nostyle = NS(**{**vars(ctx), "style": None})
    assert ProFrequencyScorer.fields(_meta("v2a"), belief, nostyle)["style"] == "?"


def test_state_of_round_trips_the_fields():
    meta = _meta("v2b")
    for a in range(4):
        for eco in range(3):
            fields = {"belief": 3, "looked": 1, "a": a, "b": 0, "minute": 2, "style": 1, "eco": eco}
            belief, ctx = state_of(meta, fields)
            assert ProFrequencyScorer.fields(meta, belief, ctx) == fields, (a, eco)
    belief, ctx = state_of(meta, {"belief": 3, "looked": 1, "a": 1, "b": 0, "minute": 2, "style": "?", "eco": "?"})
    assert ctx.style is None


def test_branch_select_records_the_feature_set():
    sys.path.insert(0, str(REPO / "tests"))
    from test_trunk_modes import M, _belief, _ctx, _trunk
    with tempfile.TemporaryDirectory() as tmp:
        t = _trunk(Path(tmp))
        t.state, out = t.step_state(_belief(0.9, 0.05, 4 * M), t.state, _ctx(4 * M, {"Command Center": 1}), None)
        sel = [r for r in out if r["kind"] == "branch_select"]
        assert sel and all(r["feature_set"] == "v1" for r in sel)   # (the pinned tables: v1)


def test_coach_words_the_fields():
    from eval.coach import _cell_words
    w = _cell_words("style=1|eco=1|belief=3|looked=1|a=1|b=0|minute=2", _meta("v2b"))
    assert ("playing standard bio" in w or "playing style 1" in w) and "on 2 bases" in w, w
    assert "playing" not in _cell_words("style=?|belief=3|looked=1|a=1|b=0|minute=2", _meta("v2a"))


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
