"""The strategy selector (ARCHITECTURE.md §6.8; docs/CONTROL.md step 7): which build style to play.

A symbolic decision learned by counting outcomes, the per-game choice the architecture gives the
learning where single decisions drown in chaos (a pair of branches of the same moment differs by sd
848 net value; a build style is worth hundreds over a game). Options: the build styles the macro
model knows (taxonomy clusters, gary/policy/macro.py's style input: 1 standard bio, 2 Factory and
vultures, 3 Factory and Starport, 4 two-Barracks marines) and none (the model unsteered). Context:
the map. The table: each option's games won, lost and still going at the time limit, per map
(TABLE, from eval/vs_rush.py's games: eval/selector_table.py).

Each option's score is a Beta posterior over (won + half the undecided) / games. In play the best
expected score; in training a draw from each (Thompson sampling), so options still in doubt keep
being tried. A map with few games borrows from all maps.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
from pathlib import Path

OPTIONS = [None, 1, 2, 3, 4]
BORROW = 20                          # a map's cell with fewer games than this leans on all maps'


def table_path() -> Path:
    root = Path(os.environ.get("GARY_DATA", Path(__file__).resolve().parents[2] / "data"))
    return root / "interim" / "selector" / "tvz_styles.json"


def map_key(mapinfo) -> str:
    """The same map in any game or replay: its size and start locations (as gary/terrain.py's cache)."""
    return hashlib.sha1(json.dumps([list(mapinfo.size), sorted(map(list, mapinfo.starts))]).encode()).hexdigest()[:16]


def _name(option) -> str:
    return "none" if option is None else str(option)


class StrategySelector:
    def __init__(self, table: dict | None = None):
        self.table = table if table is not None else (json.loads(table_path().read_text(encoding="utf-8"))
                                                      if table_path().exists() else {})

    def counts(self, key: str, option) -> tuple[float, float]:
        """(good, bad): won + half the undecided, lost + half the undecided; this map's, or all maps'
        scaled down to BORROW games where this map has few."""
        def cell(c):
            w, l, t = c.get("won", 0), c.get("lost", 0), c.get("time", 0)
            return w + t / 2, l + t / 2
        here = cell(self.table.get(key, {}).get(_name(option), {}))
        if sum(here) >= BORROW:
            return here
        allg = [cell(m.get(_name(option), {})) for m in self.table.values()]
        g, b = sum(a for a, _ in allg), sum(b for _, b in allg)
        n = g + b
        k = max(0.0, BORROW - sum(here)) / n if n else 0.0
        return here[0] + g * k, here[1] + b * k

    def choose(self, key: str, explore: bool = False, rng: random.Random | None = None):
        """The option: the best expected score, or (explore) the best of a draw from each posterior."""
        rng = rng or random.Random()
        best, best_v = None, -1.0
        for o in OPTIONS:
            g, b = self.counts(key, o)
            v = rng.betavariate(g + 1, b + 1) if explore else (g + 1) / (g + b + 2)
            if v > best_v:
                best, best_v = o, v
        return best

    def add(self, key: str, option, result: str) -> None:
        """One game's outcome: "won", "lost" or "time"."""
        c = self.table.setdefault(key, {}).setdefault(_name(option), {})
        c[result] = c.get(result, 0) + 1

    def save(self) -> None:
        table_path().parent.mkdir(parents=True, exist_ok=True)
        table_path().write_text(json.dumps(self.table, indent=1), encoding="utf-8")


class ProFrequencyScorer:
    """The trunk's branch scorer (docs/REFOCUS.md §3.2, Phase 1 step 7b; contracts.BranchScorerProvider
    "pro_freq_table"): P_pro(branch | belief, context), what pros do, from the tables of train/pro_branch.py, pinned
    files. A cell under the table's support floor (min_n modern games) leans on its parent by the table's written
    backoff; none at the root: not enough evidence. The branch is taken where P_pro reaches the table's threshold and
    its interval is clear of the contrast cell's (the same cell with a low belief): the share of the choice the
    belief makes, not the base rate (BranchScore.take). The pros' win rate in the cell rides along as context only, never
    decided on (§3.2: survivor bias, and the style-4 lesson of the table above)."""

    def __init__(self, tables: dict[str, str | Path]):
        self.tables = {}                           # branch -> {"meta", "cells"}
        for branch, path in tables.items():
            t = json.loads(Path(path).read_text(encoding="utf-8"))
            self.tables[branch] = {**t, "name": Path(path).name}

    @staticmethod
    def fields(meta: dict, belief, ctx) -> dict:
        """The cell's fields for a moment, as train/pro_branch.py reads the pros' (the race's names of its stages)."""
        import numpy as np
        p = sum(belief.tech_probs.get(t, 0.0) for t in meta["tech"].split("+"))   # ("A+B": either tech, PvZ's Den)
        out = {"belief": int(np.searchsorted(meta["buckets"], p, side="right")),
               "looked": int(bool(belief.sightings.looked)) if belief.sightings is not None else 0,
               "minute": int(np.searchsorted(meta["minutes"], ctx.frame / 24, side="right"))}
        if (own := meta.get("own_state")) and own.get("kind") == "ring":
            out["a"], out["b"] = ring_position(own, ctx.units), 0      # (train/pro_branch.py ring_position, in play)
        elif "chains" in meta:                       # (each chain's items had, in order: "a", "b", ...)
            for letter, chain in zip("abcdefgh", meta["chains"]):
                k = 0
                while k < len(chain) and (ctx.units.get(chain[k], 0) > 0 or chain[k] in ctx.researched):
                    k += 1
                out[letter] = k
            if len(meta["chains"]) < 2:              # (one chain: "b" 0, as train/pro_branch.py moment() pads it;
                out["b"] = 0                         # PvZ's PREP_VS_DEN, docs/PVZ_TRUNK.md §8)
        else:                                      # (step 7b's table: one chain, by stage)
            out["stage"] = 2 if ctx.units.get("Machine Shop", 0) else 1 if ctx.units.get("Factory", 0) else 0
        # a v2 table's own-state fields (train/pro_branch.py FIELD_SETS, docs/PHASE3_AUDIT.md §5), only where its meta
        # names them: own style, and a coarse own economy counted by the race's names; "?" where unknown (no cell has
        # it: the backoff reads v1's levels)
        for name in meta.get("fields_extra", ()):
            if name == "style":
                st = getattr(ctx, "style", None)
                out["style"] = st if st is not None else "?"
            elif name == "eco" and (spec := meta.get("eco")):
                n = sum(ctx.units.get(x, 0) for x in spec["count"])
                out["eco"] = int(np.searchsorted(spec["buckets"], n, side="right"))
        return out

    @staticmethod
    def done(meta: dict, f: dict) -> bool:
        """Every chain had (or the ring): the table has no moment (the branch is not offered)."""
        if (own := meta.get("own_state")) and own.get("kind") == "ring":
            return f["a"] == RING_HAD
        return "chains" in meta and all(f[l] == len(c) for l, c in zip("abcdefgh", meta["chains"]))

    @staticmethod
    def contrast(meta: dict, cells: dict, f: dict, level: int):
        """The contrast cell: at the scored cell's level ("same"), or the most specific with min_n games ("finest")."""
        c = {**f, **meta.get("contrast", {})}
        if meta.get("contrast_level", "same") == "same":
            key = "|".join(f"{k}={c.get(k, '?')}" for k in meta["backoff"][level])
            return {**cells[key], "key": key} if key in cells else None
        for keys in meta["backoff"]:
            key = "|".join(f"{k}={c.get(k, '?')}" for k in keys)
            cell = cells.get(key)
            if cell is not None and cell["games"] >= meta["min_n"]:
                return {**cell, "key": key}
        return None

    @staticmethod
    def last_moment(meta: dict, f: dict) -> dict:
        """The fields with the own state one step short of had (a ring one unit short; the last chain's last item
        missing): where an observe directive is read once its table has no moment (gary/agent/trunk.py)."""
        own = meta.get("own_state") or {}
        if own.get("kind") == "ring":
            return {**f, "a": RING_HAD - 1}
        letters = [l for l, _ in zip("abcdefgh", meta.get("chains", []))]
        return {**f, letters[-1]: len(meta["chains"][-1]) - 1} if letters else f

    @staticmethod
    def standardized(meta: dict, cells: dict, f: dict, level: int):
        """The contrast "standardized" (docs/DIRECTIVES.md §16, C2): the low-belief rate over the scored cell's own mix
        of the fields its level dropped. The scored cell's finest children (its fields, any value of the dropped ones),
        each weighted by its rows, each child's low-belief cell read as "finest" reads one; p and top the weighted
        means. At level 0, or with no child found, the "finest" contrast."""
        fine = {**meta, "contrast_level": "finest"}
        if level == 0:
            return ProFrequencyScorer.contrast(fine, cells, f, level)
        keep, finest = meta["backoff"][level], meta["backoff"][0]
        kids = _children(cells, len(finest))
        w = p = hi = 0.0
        for fc, cell in kids:
            if any(str(fc.get(k)) != str(f.get(k, "?")) for k in keep):
                continue
            base = ProFrequencyScorer.contrast(fine, cells, fc, 0)
            if base is None:
                continue
            w += cell["rows"]
            p += cell["rows"] * base["p"]
            hi += cell["rows"] * base["hi"]
        if w <= 0:
            return ProFrequencyScorer.contrast(fine, cells, f, level)
        return {"p": round(p / w, 3), "hi": round(hi / w, 3), "games": None, "key": "standardized:" + "|".join(
            f"{k}={f.get(k, '?')}" for k in keep)}

    @staticmethod
    def read(meta: dict, cells: dict, f: dict):
        """A moment's cell from its fields: the finest backoff level whose cell has min_n games, its contrast, and the
        take ((key, level, cell, contrast, take), or None: not enough evidence at the root). The same read for play
        and for the offline checks (eval/table_fields.py). The contrast by meta's contrast_level (docs/DIRECTIVES.md
        §16): "finest" or "same" (ProFrequencyScorer.contrast), "standardized" (C2), "skiphigh" (C3: none at a belief
        bucket of 2 or more, else finest), "root" (C4: a started chain against belief 0 and no chain started)."""
        mode = meta.get("contrast_level", "same")
        for level, keys in enumerate(meta["backoff"]):
            key = "|".join(f"{k}={f.get(k, '?')}" for k in keys)
            cell = cells.get(key)
            if cell is not None and cell["games"] >= meta["min_n"]:
                if mode == "standardized":
                    base = ProFrequencyScorer.standardized(meta, cells, f, level)
                elif mode == "root" and (int(f.get("a", 0) or 0) > 0 or int(f.get("b", 0) or 0) > 0):
                    base = ProFrequencyScorer.contrast({**meta, "contrast_level": "finest"}, cells,
                                                       {**f, "a": 0, "b": 0}, level)
                elif mode in ("skiphigh", "root"):
                    base = ProFrequencyScorer.contrast({**meta, "contrast_level": "finest"}, cells, f, level)
                else:
                    base = ProFrequencyScorer.contrast(meta, cells, f, level)
                if mode == "skiphigh" and int(f.get("belief", 0)) >= 2:
                    return key, level, cell, base, cell["p"] >= meta["threshold"]
                return key, level, cell, base, cell["p"] >= meta["threshold"] and base is not None and cell["lo"] > base["hi"]
        return None

    def score(self, belief, strategy, ctx, candidates, at_last: bool = False):
        """at_last: where the table has no moment, score the cell one step short of it (last_moment) rather than say
        not enough evidence (an observe directive's read keeps following the belief once its own state is had)."""
        from gary.agent.contracts import BranchScore, NotEnoughEvidence
        out = {}
        for c in candidates:
            t = self.tables.get(c.name)
            if t is None:
                out[c.name] = NotEnoughEvidence("pro_freq_table", f"no table for {c.name}")
                continue
            meta, cells = t["meta"], t["cells"]
            f = self.fields(meta, belief, ctx)
            if self.done(meta, f) and at_last:
                f = self.last_moment(meta, f)
            elif self.done(meta, f):
                out[c.name] = NotEnoughEvidence("pro_freq_table", f"{c.name}: every chain had, the pros' table has no moment")
                continue
            read = self.read(meta, cells, f)
            if read is not None:
                key, level, cell, base, take = read
                out[c.name] = BranchScore(cell["p"], cell["lo"], cell["hi"], cell["games"], key, level,
                                          cell["pro_won_if_taken"], cell["pro_won_if_not"],
                                          base["p"] if base else None, base["hi"] if base else None, take,
                                          base["key"] if base else None)
            else:
                root = cells.get("|".join(f"{k}={f.get(k, '?')}" for k in meta["backoff"][-1]))
                out[c.name] = NotEnoughEvidence("pro_freq_table", f"{c.name}: n {root['games'] if root else 0} under "
                                                                  f"{meta['min_n']} at the root cell")
        return out


_KIDS: dict = {}


def _children(cells: dict, n: int) -> list:
    """The table's cells at its finest level (n fields), parsed: [(fields, cell)] (cached by the table)."""
    k = (id(cells), n)
    if k not in _KIDS or _KIDS[k][0] is not cells:      # (the table itself kept: an id is reused once freed)
        out = []
        for key, cell in cells.items():
            parts = key.split("|")
            if len(parts) == n:
                out.append(({a: b for a, b in (x.split("=", 1) for x in parts)}, cell))
        if len(_KIDS) > 64:
            _KIDS.clear()
        _KIDS[k] = (cells, out)
    return _KIDS[k][1]


RING_HAD = 3          # a ring's positions: 0 no first building, 1 fewer units than town halls, 2 fewer than twice, 3 had


def ring_position(own: dict, units: dict) -> int:
    """A ring's position from the player's own counts by name (OwnContext.units: ordered, in production or placed), as
    train/pro_branch.py ring_position counts the pros' (its town halls: the start and every one ordered since)."""
    if units.get(own["first"], 0) <= 0:
        return 0
    halls = max(1, sum(units.get(n, 0) for n in own["per"]))
    k = units.get(own["unit"], 0)
    return 1 if k < halls else 2 if k < 2 * halls else RING_HAD


# --- decision faithfulness (docs/REFOCUS.md §3.5 metric 2) ----------------------------------------------------------

def state_of(meta: dict, fields: dict, p_tech: float | None = None):
    """A belief and own context that score as a branch_select record's fields (gary/agent/trunk.py): the belief's odds
    of the table's tech (its bucket's middle, or p_tech), looked, each chain's first k items had, the minute bucket's
    middle. For re-querying the trunk in memory, no game."""
    from types import SimpleNamespace as NS
    b = [0.0] + list(meta["buckets"]) + [1.0]
    i = int(fields["belief"])
    p = p_tech if p_tech is not None else (b[i] + b[i + 1]) / 2
    mins = [0.0] + [float(x) for x in meta["minutes"]] + [float(meta["minutes"][-1]) + 120.0]
    j = int(fields.get("minute", 0))
    units, research = {}, set()
    own = meta.get("own_state") or {}
    ring = own.get("kind") == "ring"
    eco = meta.get("eco") if "eco" in fields and fields["eco"] != "?" else None
    n_eco = None
    if eco is not None:                            # (the bucket's floor; its first bucket's top)
        e = int(fields["eco"])
        n_eco = eco["buckets"][e - 1] if e > 0 else max(1, eco["buckets"][0] - 1)
        units.update({eco["count"][0]: n_eco})
    if ring:                                       # (the ring's units by position against its town halls)
        a = int(fields.get("a", 0))
        halls = n_eco if eco is not None and eco["count"][0] in own["per"] else 1
        units.update({own["per"][0]: halls, **({own["first"]: 1, own["unit"]: halls * (a - 1)} if a else {})})
    for letter, chain in zip("abcdefgh", [] if ring else meta.get("chains", [])):
        for item in chain[:int(fields.get(letter, 0))]:
            if item in ("Siege Mode", "Tank Siege Mode"):
                research.add(item)
            else:
                units[item] = 1
    belief = NS(tech_probs={meta["tech"]: p}, sightings=NS(looked=bool(int(fields.get("looked", 0)))))
    style = fields.get("style")
    ctx = NS(frame=int((mins[j] + mins[j + 1]) / 2 * 24), units=units, researched=frozenset(research),
             style=None if style in (None, "?") else int(style))
    return belief, ctx


def minimal_flips(scorer: ProFrequencyScorer, branch: str, fields: dict, edits: dict[str, list],
                  p_tech: float | None = None, max_size: int = 3) -> tuple[bool | None, list[dict]]:
    """The minimal abductive sets: the smallest sets of edited facts whose change flips the branch's take, re-querying
    the scorer in memory (handles an overdetermined decision, where no single fact flips it). fields: the state scored
    (a branch_select record's); edits: fact -> its other valid values (e.g. {"belief": [0, 1, 2], "looked": [0]}).
    Returns (the take on the state as given, every flipping assignment of the smallest size found)."""
    from itertools import combinations, product
    meta = scorer.tables[branch]["meta"]

    def take(f, p=None):
        belief, ctx = state_of(meta, f, p)
        s = scorer.score(belief, None, ctx, [_Cand(branch)])[branch]
        return getattr(s, "take", None)
    base = take(fields, p_tech)
    facts = [k for k in edits if edits[k]]
    for size in range(1, max_size + 1):
        out = []
        for keys in combinations(facts, size):
            for vals in product(*(edits[k] for k in keys)):
                f = {**fields, **dict(zip(keys, vals))}
                t = take(f, None if "belief" in keys else p_tech)
                if t is not None and t != base:
                    out.append(dict(zip(keys, vals)))
        if out:
            return base, out
    return base, []


class _Cand:
    def __init__(self, name):
        self.name = name
