"""The trunk's directives as the leaves' inputs, without data (fast; docs/DIRECTIVES.md §9): the macro model's
FeatureSpec and encode with and without directives (a spec without them, as every checkpoint before, encodes as
before), the placement model's columns, the labels' holding between samples, train/macro.py's dropout, and
train/directive_labels.py's take() against gary/agent/selector.py ProFrequencyScorer on a table.

Run: python -m pytest tests/test_directives.py   (or plain: python tests/test_directives.py)
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

from gary.policy import macro as M  # noqa: E402
from gary.policy import placement as PL  # noqa: E402


def _spec(directives=()):
    return M.FeatureSpec(race="T", own_types=[7, 106], seen_types=[37, 43], decisions=[(0, 7), (3, 109), M.OTHER],
                         styles=[1, 2], maps=["m"], year=True, matchups=["PvT", "TvT", "TvZ"],
                         directives=list(directives))


def _state(n=3, seed=0):
    r = np.random.default_rng(seed)
    return dict(frame=r.integers(0, 20000, n).astype(np.float32), eco=r.random((n, 4)).astype(np.float32) * 400,
                units=r.integers(0, 5, (n, 228, 2)).astype(np.float32),
                seen_now=r.integers(0, 3, (n, 228)).astype(np.float32),
                seen_max=r.integers(0, 6, (n, 228)).astype(np.float32),
                decided=r.integers(0, 9, (n, 3)).astype(np.float32), since_last_s=r.random(n).astype(np.float32) * 30)


def _encode(spec, s, **kw):
    return M.encode(spec, s["frame"], s["eco"], s["units"], s["seen_now"], s["seen_max"], s["decided"],
                    s["since_last_s"], 1, "m", 2026.0, "TvZ", **kw)


def test_a_spec_without_directives_encodes_as_before():
    old = {k: v for k, v in _spec().to_dict().items() if k != "directives"}     # (a checkpoint's spec before them)
    spec = M.FeatureSpec(**old)
    assert spec.directives == [] and spec.size == _spec().size
    s = _state()
    x = _encode(spec, s)
    assert x.shape == (3, spec.size)
    # directives passed to a spec without them change nothing
    assert np.array_equal(x, _encode(spec, s, directives=np.array([[1, 0]] * 3)))


def test_directive_slots_off_on_unknown():
    base, spec = _spec(), _spec(["PREP_VS_LURKER", "PREP_VS_MUTA"])
    assert spec.size == base.size + 6
    s = _state()
    states = np.array([[M.DIRECTIVE_OFF, M.DIRECTIVE_ON], [M.DIRECTIVE_UNKNOWN, M.DIRECTIVE_OFF], [7, -1]])
    x = _encode(spec, s, directives=states)
    assert np.array_equal(x[:, :base.size], _encode(base, s))          # the rest of the layout untouched
    tail = x[:, base.size:].reshape(3, 2, 3)
    assert tail[0].tolist() == [[1, 0, 0], [0, 1, 0]]
    assert tail[1].tolist() == [[0, 0, 1], [1, 0, 0]]
    assert tail[2].tolist() == [[0, 0, 1], [0, 0, 1]]                  # (out of range: unknown)
    unknown = _encode(spec, s)[:, base.size:].reshape(3, 2, 3)          # (None: all unknown)
    assert (unknown[:, :, 2] == 1).all() and unknown.sum() == 6
    one = _encode(spec, s, directives=np.array([1, 0]))                  # (one state for every row)
    assert (one[:, base.size:].reshape(3, 2, 3)[:, 0, 1] == 1).all()


def test_the_tracker_passes_its_states():
    spec = _spec(["PREP_VS_LURKER", "PREP_VS_MUTA"])
    tr = M.MacroTracker(spec, slot=0, style=1, map_hash="m", matchup="TvZ")
    obs = {"frame": 3000, "units": [], "me": {"minerals": 50, "gas": 0, "supply_used": 10, "supply_max": 18}}
    x = tr.features(obs, {})
    assert x[0, -6:].reshape(2, 3)[:, 2].tolist() == [1, 1]
    tr.directive_states = np.array([M.DIRECTIVE_OFF, M.DIRECTIVE_ON])
    assert tr.features(obs, {})[0, -6:].reshape(2, 3).tolist() == [[1, 0, 0], [0, 1, 0]]


def test_placement_columns():
    n, types = 4, [37, 43, 44]
    r = np.random.default_rng(1)
    args = (r.random((n, 3, len(PL.BASE_FEATURES))), r.random((n, 4)), np.zeros(n), np.array([-1, 1, 2, 3]),
            r.integers(0, 3, (n, 228)), r.integers(0, 3, (n, 228)), types)
    x0 = PL.encode(*args)
    assert np.array_equal(x0, PL.encode(*args, np.ones((n, 2)), 0))     # (no directives: as before)
    x = PL.encode(*args, np.array([[0, 1], [2, 2], [1, 0], [5, 0]]), 2)
    assert x.shape[1] == x0.shape[1] + 2 and np.array_equal(x[:, :-2], x0)
    assert x[:, -2:].tolist() == [[0, 1], [2, 2], [1, 0], [2, 0]]
    assert PL.categorical(len(PL.BASE_FEATURES)) == PL.categorical(len(PL.BASE_FEATURES), len(types), 0)
    cat = PL.categorical(len(PL.BASE_FEATURES), len(types), 2)
    assert cat[-2:] == [x.shape[1] - 2, x.shape[1] - 1]
    assert PL.encode(*args, None, 2)[:, -2:].tolist() == [[2, 2]] * n


def test_labels_hold_between_samples():
    from train.directive_labels import states_at
    t = np.array([150.0, 180.0, 240.0])
    s = np.array([[0, 1], [1, 1], [1, 0]], np.int8)
    got = states_at(np.array([0, 149.9, 150, 179, 200, 239, 240, 900]), t, s, 2)
    U = M.DIRECTIVE_UNKNOWN
    assert got.tolist() == [[U, U], [U, U], [0, 1], [0, 1], [1, 1], [1, 1], [1, 0], [1, 0]]
    assert (states_at(np.array([300.0]), None, None, 2) == U).all()


def test_dropout_trains_only_and_known_only():
    from train.macro import DIRECTIVE_DROPOUT, directive_states
    t = np.arange(150, 600, 30.0)
    s = np.ones((len(t), 2), np.int8)
    times = np.arange(0, 1200, 3.0)
    held = directive_states(times, (t, s), 2, True, "g")
    assert (held[times < 150] == M.DIRECTIVE_UNKNOWN).all() and (held[times >= 150] == 1).all()
    train = directive_states(times, (t, s), 2, False, "g")
    known = times >= 150
    dropped = (train[known] == M.DIRECTIVE_UNKNOWN).all(1).mean()
    assert abs(dropped - DIRECTIVE_DROPOUT) < 0.08                       # (one draw a sample, both states together)
    assert ((train[known] == M.DIRECTIVE_UNKNOWN).any(1) == (train[known] == M.DIRECTIVE_UNKNOWN).all(1)).all()
    assert np.array_equal(train, directive_states(times, (t, s), 2, False, "g"))   # (fixed by the game)
    assert directive_states(times, None, 0, False, "g") is None


def test_take_matches_the_trunks_scorer():
    from train.directive_labels import take
    from gary.agent.selector import ProFrequencyScorer, _Cand, state_of
    chains = [["Factory", "Machine Shop", "Siege Mode"], ["Starport", "Science Facility", "Science Vessel"]]
    meta = {"branch": "PREP_VS_LURKER", "tech": "lurker first", "buckets": [0.2, 0.5, 0.8], "minutes": [360, 480],
            "chains": chains, "min_n": 25, "threshold": 0.5, "contrast": {"belief": 0}, "contrast_level": "finest",
            "backoff": [["belief", "looked", "a", "b", "minute"], ["belief", "looked", "a", "b"], ["belief", "a", "b"],
                        ["belief", "a"], ["belief"]]}
    r = np.random.default_rng(3)
    cells = {}
    for b in range(4):
        for lk in (0, 1):
            for a in range(4):
                for v in range(4):
                    for mi in range(3):
                        f = {"belief": b, "looked": lk, "a": a, "b": v, "minute": mi}
                        for keys in meta["backoff"]:
                            key = "|".join(f"{k}={f[k]}" for k in keys)
                            if key not in cells and r.random() < 0.8:
                                p = float(r.random())
                                cells[key] = {"p": round(p, 3), "lo": round(max(0, p - 0.1), 3),
                                              "hi": round(min(1, p + 0.1), 3), "games": int(r.integers(5, 200)),
                                              "rows": 1, "pro_won_if_taken": None, "pro_won_if_not": None}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "t.json"
        path.write_text(json.dumps({"meta": meta, "cells": cells}))
        scorer = ProFrequencyScorer({"PREP_VS_LURKER": path})
        n = 0
        for b in range(4):
            for lk in (0, 1):
                for a in range(4):
                    for v in range(4):
                        for mi in range(3):
                            f = {"belief": b, "looked": lk, "a": a, "b": v, "minute": mi}
                            if a == 3 and v == 3:
                                continue                    # (every chain had: no moment)
                            belief, ctx = state_of(meta, f)
                            s = scorer.score(belief, None, ctx, [_Cand("PREP_VS_LURKER")])["PREP_VS_LURKER"]
                            assert take(meta, cells, f) == bool(getattr(s, "take", False)), f
                            n += 1
        assert n == 4 * 2 * 15 * 3


def test_label_files_by_mode():
    from train.directive_labels import HINDSIGHT, labels_path
    assert labels_path("TvZ", "T").name == "TvZ_T.npz"                     # (the causal labels, as Step 2 wrote them)
    assert labels_path("TvZ", "T", "hindsight").name == "TvZ_T_hindsight.npz"
    assert set(HINDSIGHT) == {"PREP_VS_MUTA", "PREP_VS_LURKER"}


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
