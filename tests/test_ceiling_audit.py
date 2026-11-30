"""eval/ceiling_audit.py's pure parts without data (fast; docs/PHASE3_AUDIT.md): the cross-fitted table reads its
finest cell with MIN_N games and backs off as train/pro_branch.py does, never sees the held-out games, and falls back
to the training prior; a ceiling that knows more beats it held out; the bootstrap and the comparison's signs.

Run: python -m pytest tests/test_ceiling_audit.py   (or plain: python tests/test_ceiling_audit.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from eval import ceiling_audit as CA  # noqa: E402

BACKOFF = (("belief", "minute"), ("belief",))


def test_table_backs_off_to_the_finest_cell_with_min_n():
    fields = [{"belief": 1, "minute": 0}] * 30 + [{"belief": 1, "minute": 1}] * 5
    y = np.array([1] * 15 + [0] * 15 + [1] * 5)
    games = np.array([f"g{k}" for k in range(35)])
    tab = CA.table_fit(fields, y, games, BACKOFF, 25)
    assert abs(CA.table_predict(tab, {"belief": 1, "minute": 0}, BACKOFF, 25, 0.1) - 0.5) < 1e-9
    # (5 games at minute 1: under MIN_N, so the belief's pooled cell, 20 of 35)
    assert abs(CA.table_predict(tab, {"belief": 1, "minute": 1}, BACKOFF, 25, 0.1) - 20 / 35) < 1e-9
    assert CA.table_predict(tab, {"belief": 3, "minute": 0}, BACKOFF, 25, 0.1) == 0.1     # (no cell: the prior)


def test_crossfit_never_sees_the_held_out_game():
    rng = np.random.default_rng(0)
    n = 2000
    games = np.array([f"g{k // 10}" for k in range(n)])
    folds = np.array([hash(g) % 5 for g in games])
    fields = [{"belief": int(b), "minute": 0} for b in rng.integers(0, 2, n)]
    y = rng.integers(0, 2, n)
    p = CA.crossfit_table(fields, y, games, folds, BACKOFF, 25)
    assert ((p > 0.3) & (p < 0.7)).all()                 # (pure noise: every read near the base rate)
    bad = folds.copy()
    bad[0] = (folds[0] + 1) % 5                          # one moment of a game moved to another fold
    try:
        CA.crossfit_table(fields, y, games, bad, BACKOFF, 25)
        raise AssertionError("a game split across folds was not caught")
    except AssertionError as e:
        assert "both" in str(e)


def test_a_ceiling_that_knows_more_beats_the_table_held_out():
    rng = np.random.default_rng(1)
    n = 4000
    games = np.array([f"g{k // 8}" for k in range(n)])
    folds = np.array([int(g[1:]) % 5 for g in games])
    b = rng.integers(0, 2, n)
    hidden = rng.normal(size=n)                          # what the table's fields don't carry
    y = (rng.random(n) < 1 / (1 + np.exp(-(1.5 * b - 0.75 + 2.0 * hidden)))).astype(int)
    p_t = CA.crossfit_table([{"belief": int(v), "minute": 0} for v in b], y, games, folds, BACKOFF, 25)
    p_c = CA.crossfit_model(np.stack([b, hidden], 1).astype(np.float32), y, games, folds)
    c = CA.compare(y, p_t, p_c, games)
    assert c["logloss_gain"][1] > 0 and c["auc_gain"] > 0.05, c


def test_boot_diff_signs():
    games = np.repeat(np.arange(50), 4)
    a = np.ones(200)
    b = np.zeros(200)
    m, lo, hi = CA.boot_diff(games, a, b, boot=200)
    assert m == 1.0 and lo == 1.0 and hi == 1.0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
