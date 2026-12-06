"""train/pro_branch.py's PREP_VS_MUTA helpers without data (fast): the ring's position against the bases standing, and
the turret caps' quantile by the minute.

Run: python -m pytest tests/test_pro_branch.py   (or plain: python tests/test_pro_branch.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "ingest"))

import train.pro_branch as pb  # noqa: E402

M = 24 * 60                                         # frames a minute


def test_ring_position_counts_turrets_against_the_bases():
    g = {"Engineering Bay": 4 * M, "turrets": [5 * M, 6 * M, 7 * M], "cc": [3 * M]}
    assert pb.ring_position(g, 3.5 * M) == 0          # no Engineering Bay yet
    assert pb.ring_position(g, 4.5 * M) == 1          # two bases (the start and one ordered), no turret
    assert pb.ring_position(g, 6.5 * M) == 2          # two turrets: one a base
    assert pb.ring_position(g, 7.5 * M) == 2          # three: under twice the bases
    g["turrets"].append(8 * M)
    assert pb.ring_position(g, 8.5 * M) == 3          # four: the ring had
    g["cc"].append(8.2 * M)
    assert pb.ring_position(g, 8.5 * M) == 2          # a third base: back to filling it


def test_turret_caps_take_the_quantile_by_minute_at_a_lurker_belief():
    pb.MIN_N = 3
    games = {f"g{i}": {"turrets": [5 * M] * i} for i in range(5)}      # 0..4 turrets ordered by 5:00
    d = {"rel_path": np.array(list(games)), "t": np.array([330] * 5)}
    caps = pb.turret_caps(d, np.array([0.9, 0.9, 0.9, 0.9, 0.1]), games)
    assert list(caps) == [5] and caps[5]["games"] == 4                   # the low-belief game left out
    assert caps[5]["q"] == np.quantile([0, 1, 2, 3], pb.TURRET_CAP_Q)



def test_branches_by_matchup_and_race():
    """Each matchup's branches carry their own items; TvZ's are what they were (docs/PVZ_TRUNK.md)."""
    assert pb.BRANCHES is pb.branches("TvZ", "T") and set(pb.BRANCHES) == {"PREP_VS_LURKER", "PREP_VS_MUTA"}
    assert pb.BRANCHES["PREP_VS_LURKER"]["chains"] == pb.CHAINS
    pvz = pb.branches("PvZ", "P")
    assert set(pvz) == {"PREP_VS_LURKER", "PREP_VS_DEN"}
    assert pvz["PREP_VS_LURKER"]["chains"] == (("Robotics Facility", "Observatory", "Observer"),)
    assert pb.branches("ZvT", "Z") == {}
    assert pb.is_tech("hydralisks", "lurker first+hydralisks") and pb.is_tech("lurker first", "lurker first")
    assert not pb.is_tech("spire first", "lurker first+hydralisks")


def test_game_state_and_moment_for_a_protoss_chain():
    spec = pb.branches("PvZ", "P")["PREP_VS_LURKER"]
    row = {"items": [{"name": "Robotics Facility", "frame": 5 * M, "conf": "ordered"},
                     {"name": "Observer", "frame": 6 * M, "conf": "ordered"},           # (a unit: from the raw commands)
                     {"name": "Observatory", "frame": 7 * M, "conf": "ordered"}]}
    st = pb.game_state(row, spec)
    assert st["have"] == {"Robotics Facility": 5 * M, "Observatory": 7 * M}
    st["have"]["Observer"] = 8 * M                                                     # (first_trains' frame)
    assert pb.moment(spec, st, 2.5 * M) == ([0, 0], False)       # (the Robotics Facility 150 s out: past WINDOW_S)
    assert pb.moment(spec, st, 4 * M) == ([0, 0], True)           # (60 s out)
    assert pb.moment(spec, st, 6 * M) == ([1, 0], True) and pb.moment(spec, st, 7.5 * M) == ([2, 0], True)
    assert pb.moment(spec, st, 8.5 * M) is None                   # (the chain had: no moment)


def test_a_ring_with_another_race_s_names():
    spec = {"kind": "ring", "ring": {"first": "Forge", "unit": "Photon Cannon", "per": ["Nexus"]}}
    row = {"items": [{"name": "Forge", "frame": 2 * M, "conf": "ordered"}, {"name": "Nexus", "frame": 1 * M, "conf": "ordered"},
                     {"name": "Photon Cannon", "frame": 3 * M, "conf": "ordered"},
                     {"name": "Photon Cannon", "frame": 4 * M, "conf": "cancelled?"}]}
    st = pb.game_state(row, spec)
    assert st == {"first": 2 * M, "units": [3 * M], "halls": [1 * M]}
    assert pb.ring_position(st, 2.5 * M) == 1 and pb.ring_position(st, 3.5 * M) == 1        # (one cannon, two bases)
    assert pb.moment(spec, st, 1.5 * M) == ([0, 0], True)


def test_the_scorer_sums_a_merged_tech():
    from types import SimpleNamespace as NS
    from gary.agent.selector import ProFrequencyScorer
    meta = {"tech": "lurker first+hydralisks", "buckets": list(pb.BUCKETS), "minutes": list(pb.MINUTES),
            "chains": [["Robotics Facility", "Observatory", "Observer"]]}
    belief = NS(tech_probs={"lurker first": 0.3, "hydralisks": 0.3, "spire first": 0.4}, sightings=NS(looked=True))
    ctx = NS(frame=300 * 24, units={}, researched=frozenset())
    assert ProFrequencyScorer.fields(meta, belief, ctx)["belief"] == pb.bucket(0.6)


def test_tech_sighting_first_frames():
    from eval.tech_sighting import _firsts
    frames = np.arange(1, 6) * 24
    true = np.zeros((5, 228), int)
    seen = np.zeros((5, 228), int)
    true[1:, 141] = 1                                   # a Spire from the second row
    seen[3:, 141] = 1                                   # seen from the fourth
    f = _firsts(frames, true, seen, "Z")
    assert f["Spire"] == (48, 96) and f["Lurker"] == (None, None)


def test_tech_sighting_a_second_command_center():
    """TvZ_Z (docs/ZVT_TRUNK.md): a (type, k) stands once k stood and is seen at the first sight since."""
    from eval.tech_sighting import _firsts
    frames = np.arange(1, 7) * 24
    true = np.zeros((6, 228), int)
    seen = np.zeros((6, 228), int)
    true[:, 106] = 1
    true[3:, 106] = 2                                   # the second from the fourth row
    seen[1, 106] = seen[4, 106] = 1                     # the main's seen in the second, a CC again in the fifth
    true[2:, 113] = 1
    f = _firsts(frames, true, seen, "T")
    assert f["Command Center #2"] == (96, 120) and f["Factory"] == (72, None)


def test_the_zerg_s_branches_against_the_terran():
    """TvZ_Z's two (docs/ZVT_TRUNK.md §4, measured, not wired): the Scourge from the raw Unit Morphs, the TvZ_T and
    PvZ_P branches as they were."""
    zvt = pb.branches("TvZ", "Z")
    assert set(zvt) == {"PREP_VS_MECH", "PREP_VS_BIO"}
    assert pb.is_tech("Factory and Starport", zvt["PREP_VS_MECH"]["tech"]) and not pb.is_tech("standard bio", zvt["PREP_VS_MECH"]["tech"])
    assert zvt["PREP_VS_BIO"]["chains"] == (("Hydralisk Den", "Lurker Aspect"),)
    row = {"items": [{"name": "Spire", "frame": 5 * M}, {"name": "Scourge", "frame": 6 * M},
                     {"name": "Hydralisk Den", "frame": 7 * M}, {"name": "Lurker Aspect", "frame": 8 * M}]}
    st = pb.game_state(row, zvt["PREP_VS_MECH"])
    assert st["have"] == {"Spire": 5 * M}                                  # (the Scourge: first_trains' Unit Morph)
    assert pb.game_state(row, zvt["PREP_VS_BIO"])["have"] == {"Hydralisk Den": 7 * M, "Lurker Aspect": 8 * M}
    assert set(pb.branches("TvZ", "T")) == {"PREP_VS_LURKER", "PREP_VS_MUTA"}
    assert set(pb.branches("PvZ", "P")) == {"PREP_VS_LURKER", "PREP_VS_DEN"}


def test_a_zerg_chain_with_a_kth_item():
    """'<name> #k': the k-th of that name by its frame (TvZ_Z's third hatchery, docs/ZVT_TRUNK.md)."""
    spec = {"kind": "chains", "chains": (("Hatchery #2",),)}
    row = {"items": [{"name": "Hatchery", "frame": 2 * M, "conf": "ordered"},
                     {"name": "Hatchery", "frame": 5 * M, "conf": "ordered"},
                     {"name": "Hatchery", "frame": 9 * M, "conf": "ordered"}]}
    st = pb.game_state(row, spec)
    assert st["have"] == {"Hatchery #2": 5 * M}
    assert pb.moment(spec, st, 4 * M) == ([0, 0], True) and pb.moment(spec, st, 6 * M) is None
    assert pb.game_state({"items": row["items"][:1]}, spec)["have"] == {}
    # (a chain without '#' items is as before)
    plain = {"kind": "chains", "chains": (("Spire", "Mutalisk"),), "raw": ("Mutalisk",)}
    got = pb.game_state({"items": [{"name": "Spire", "frame": 6 * M}, {"name": "Mutalisk", "frame": 7 * M}]}, plain)
    assert got["have"] == {"Spire": 6 * M}


def test_plan_parts_of_a_one_part_plan():
    """A Terran's plan (taxonomy v2 TvZ_T, no commas) is its own tech; the Zerg's three parts are as before."""
    from train.plan_belief import TECH_BUILDINGS, TECH_BUILDINGS_BY, parts, to_parts
    assert parts("Factory and vultures") == ("Factory and vultures",) * 3
    assert parts("pool first, 3 hatcheries, spire first") == ("pool first", "3 hatcheries", "spire first")
    assert parts("other") == ("other",) * 3
    names = {0: "standard bio", 1: "Factory and vultures", 2: "Factory and Starport", 3: "two-Barracks marines"}
    assert to_parts(np.eye(4), names)["tech"][1] == sorted(names.values())
    assert TECH_BUILDINGS_BY["Z"] is TECH_BUILDINGS and TECH_BUILDINGS_BY["T"] == [113, 114]


def test_zerg_sight_radii_and_the_terran_s_unchanged():
    """The Zerg's at Brood War's (units.dat; docs/ZVT_TRUNK.md §1); the Terran buildings' as TvZ_T V2 was trained."""
    from gary.policy.sightings import sight_px
    for t, r in {135: 8, 141: 8, 142: 8, 139: 8, 143: 10, 149: 7, 131: 9, 132: 10, 133: 11, 144: 10, 146: 10, 42: 9,
                 59: 4, 40: 5, 50: 5}.items():
        assert sight_px(t) == r * 32, t
    for t, r in {111: 9, 113: 9, 114: 9, 106: 10, 124: 11, 125: 9, 0: 7, 1: 9}.items():   # (left as they were)
        assert sight_px(t) == r * 32, t




def _contrast_table():
    """A table whose high-belief cell backs off (docs/DIRECTIVES.md §16): low belief at minute 0 rarely takes the
    branch, at minute 1 mostly; the high-belief moments are few, mostly at minute 1, one looked state short of 25."""
    meta = {"backoff": pb.backoff_with(()), "min_n": 25, "threshold": 0.5, "contrast": {"belief": 0},
            "contrast_level": "finest"}
    rows, k = [], 0
    for minute, n, yes in ((0, 100, 20), (1, 100, 85)):
        for i in range(n):
            rows.append(({"belief": 0, "looked": 0, "a": 0, "b": 0, "minute": minute}, int(i < yes), f"g{k}", 1)); k += 1
    for looked, n, yes in ((0, 20, 18), (1, 10, 9)):
        for i in range(n):
            rows.append(({"belief": 2, "looked": looked, "a": 0, "b": 0, "minute": 1}, int(i < yes), f"g{k}", 1)); k += 1
    for minute, a, n, yes in ((1, 1, 60, 50),):         # a started chain at a low belief
        for i in range(n):
            rows.append(({"belief": 0, "looked": 0, "a": a, "b": 0, "minute": minute}, int(i < yes), f"g{k}", 1)); k += 1
    for i in range(30):                                 # ...and at a high one
        rows.append(({"belief": 2, "looked": 0, "a": 1, "b": 0, "minute": 1}, int(i < 21), f"g{k}", 1)); k += 1
    return meta, pb.build_cells(rows, meta["backoff"])


def test_the_contrast_rules_at_a_backed_off_high_belief():
    from gary.agent.selector import ProFrequencyScorer as S
    meta, cells = _contrast_table()
    f = {"belief": 2, "looked": 0, "a": 0, "b": 0, "minute": 1}
    key, level, cell, base, take = S.read(meta, cells, f)
    assert key == "belief=2|a=0|b=0" and level == 2 and cell["games"] == 30
    assert base["key"] == "belief=0|looked=0|a=0|b=0|minute=1" and not take      # finest: minute-matched, held
    _, _, _, base, take = S.read({**meta, "contrast_level": "same"}, cells, f)
    assert base["key"] == "belief=0|a=0|b=0" and take                              # same: pooled low belief
    _, _, _, base, take = S.read({**meta, "contrast_level": "skiphigh"}, cells, f)
    assert take                                                                     # skiphigh: no contrast at 2+
    _, _, _, base, _ = S.read({**meta, "contrast_level": "standardized"}, cells, f)
    # the children's mix: 20 rows unlooked at minute 1 (finest low belief there 0.85), 10 looked (none: pooled 0.525)
    lo_belief = {"belief=0|looked=0|a=0|b=0|minute=1": cells["belief=0|looked=0|a=0|b=0|minute=1"],
                 "pooled": cells["belief=0|a=0|b=0"]}
    want = (20 * lo_belief["belief=0|looked=0|a=0|b=0|minute=1"]["p"] + 10 * lo_belief["pooled"]["p"]) / 30
    assert abs(base["p"] - round(want, 3)) <= 0.001 and base["key"].startswith("standardized:")


def test_the_root_contrast_for_a_started_chain():
    from gary.agent.selector import ProFrequencyScorer as S
    meta, cells = _contrast_table()
    f = {"belief": 2, "looked": 0, "a": 1, "b": 0, "minute": 1}
    _, _, cell, base, take = S.read(meta, cells, f)
    assert base["key"] == "belief=0|looked=0|a=1|b=0|minute=1" and not take       # low-belief pros continue too
    _, _, _, base, take = S.read({**meta, "contrast_level": "root"}, cells, f)
    assert base["key"] == "belief=0|looked=0|a=0|b=0|minute=1"                    # root: against the unstarted


def test_the_default_contrast_level_is_unchanged():
    from gary.agent.selector import ProFrequencyScorer as S
    meta, cells = _contrast_table()
    f = {"belief": 0, "looked": 0, "a": 0, "b": 0, "minute": 1}
    for rule in ("finest", "standardized", "skiphigh", "root"):
        _, level, _, base, take = S.read({**meta, "contrast_level": rule}, cells, f)
        assert level == 0 and base["key"] == "belief=0|looked=0|a=0|b=0|minute=1" and not take   # its own contrast


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok  ", name)
