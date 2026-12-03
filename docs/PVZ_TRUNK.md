# The strategic trunk's second matchup: PvZ, the Protoss (Step 1, 0 games; 2026-12-03)

The TvZ Terran trunk (docs/REFOCUS.md Phases 1-3, docs/DIRECTIVES.md, docs/PHASE3_AUDIT.md) carried to a new race and
matchup, strictly offline:
- the detected-view data and the sighting states;
- the plan belief;
- the pros' conditional choices;
- the ceiling audit.

Nothing is wired into gp1dev or TRUNK. Every deployed build and parity are unchanged.

## The rules, written before the numbers

**A candidate reaction becomes a branch** (eval/branch_discovery.py: the trunk's own table and take rule, in-sample, on
the modern games). All of these must hold:
- it is taken (the trunk would start it by 10:00) in **at least half** of the games whose enemy went the matching
  plan;
- it starts falsely in **at most 10%** of the games of the other plans;
- its P_pro at a high belief (0.8 or more) is above the low belief's (under 0.2) by **0.10 or more**, so it isn't base
  rate.

At most the cleanest two go into train/pro_branch.py.

**The ceiling audit's verdict** (eval/ceiling_audit.py `--matchup PvZ --race P`, as docs/PHASE3_AUDIT.md wrote it for
TvZ):
- **A meaningful residual:** the ceiling beats the trunk's held-out log-loss by 0.02 nats or more (interval above 0)
  and its AUC by 0.03 or more.
- **Closed cleanly:** one or two known facts close half or more of the gap.
- **Discovery** only if the top three close less than half.

**The belief's guardrails** (Gate 1, as TvZ's V2): the tech part's Brier at 4:00, 6:00 and 8:00 at or below the
time-and-map floor's (the 90% interval of model - floor not above 0), and the ECE reported.

## 1. The data (0 games)

- **The macro dataset with the detected view:** every modern PvZ game re-simulated again (`python ingest/macro_dataset.py
  --matchup PvZ --force --source cwal`), 2,660 games, 0 failed, 8.5 minutes. The index has no old-era PvZ.
- **The Protoss's sight radii** (gary/policy/sightings.py SIGHT) checked against Brood War's unit table:
  - every Protoss unit was right;
  - 13 Protoss buildings fell to the default building radius 9 where the game's is 10 (Gateway, Forge, Cybernetics
    Core, Robotics Facility, Observatory, Stargate, Citadel, Templar Archives, Fleet Beacon, Arbiter Tribunal, Robotics
    Support Bay, Shield Battery, Assimilator). They now have their own entries.
  - The Terran's and the Zerg's buildings mostly fall to 9 too. They are left as they are: TvZ's V2 belief was trained
    on those states. A follow-up, with a refit.
- **The sighting states:** `python -m ingest.sighting_dataset --race P --matchup PvZ --era modern`, 2,658 of 2,660
  games (2 without the Protoss's Nexus for its slot), 41,360 samples (data/interim/sightings/PvZ_P.npz, not in git).
  The Protoss pros, at 4:00 / 6:00 / 8:00:
  - main known 82% / 89% / 95%;
  - main looked at within 60 s 56% / 36% / 37%;
  - the plan's tech seen 2% / 32% / 76%.
- **train/plan_belief.py jobs_for** renumbers a catalogue's plan ids 0..K-1 (PvZ_Z's start at 20 and broke the
  trainer; TvZ_Z's already run from 0: the identity).

**The Zerg's plans** (taxonomy v2 PvZ_Z, the 2,658 modern games with a belief):

| Plan | Games | Share |
|---|---|---|
| pool first, 3 hatcheries, spire first | 1,212 | 45.6% |
| hatchery first, 3 hatcheries, spire first | 459 | 17.3% |
| pool first, 3 hatcheries, hydralisks | 272 | 10.2% |
| pool first, 3 hatcheries, lurker first | 173 | 6.5% |
| other | 137 | 5.2% |
| hatchery first, 3 hatcheries, hydralisks | 127 | 4.8% |
| pool first, 2 hatcheries, spire first | 104 | 3.9% |
| hatchery first, 3 hatcheries, lurker first | 85 | 3.2% |
| pool first, 3 hatcheries, zergling pressure | 50 | 1.9% |
| hatchery first, 2 hatcheries, spire first | 39 | 1.5% |
| **By tech:** spire first / hydralisks / lurker first / zergling pressure | 1,814 / 399 / 258 / 50 | 68.2% / 15.0% / 9.7% / 1.9% |

## 2. The plan belief (PvZ_P V2: the detected view and the sighting states; cross-fitted)

`python -m train.plan_belief --race P --matchup PvZ --view detected --sightings --oof --save`
(runs/plan_belief/PvZ_P_V2detsight_20261203: model.pkl, oof.npz, report.json; not pinned).

**Gate 1's guardrails** (held-out modern samples, the tech part, "other" left out):

| | Model Brier | Floor (time and map) | Model - floor (90% interval) | ECE model / floor |
|---|---|---|---|---|
| 4:00 | 0.444 | 0.451 | -0.007 [-0.014, -0.001] | 0.028 / 0.043 |
| 6:00 | 0.381 | 0.445 | -0.064 [-0.074, -0.056] | 0.018 / 0.033 |
| 8:00 | 0.249 | 0.430 | -0.181 [-0.195, -0.167] | 0.023 / 0.026 |

- It passes: at or under the floor at every minute, and better calibrated.
- At 4:00 there is little to read (no Zerg tech building seen in 98% of samples); by 8:00 it is far ahead.

**Unlooked** (the enemy's main not looked at: the belief stays at the base rate, as it should):

| | Unlooked n | Spire first P / rate | Hydralisks | Lurker first | Zergling pressure |
|---|---|---|---|---|---|
| 4:00 | 2,464 | 0.695 / 0.724 | 0.149 / 0.155 | 0.094 / 0.100 | 0.015 / 0.020 |
| 6:00 | 1,674 | 0.678 / 0.701 | 0.166 / 0.176 | 0.089 / 0.099 | 0.021 / 0.024 |
| 8:00 | 535 | 0.716 / 0.720 | 0.143 / 0.172 | 0.063 / 0.064 | 0.027 / 0.045 |

## 3. Scouting: when the Protoss sees the Zerg's tech (0 games; eval/tech_sighting.py)

Seen (the detected view) by the minute, given it stood; the pros' 2,660 modern games against gp1dev's 112 league games
against gz1dev (DP252a, DP252b, RB274a: the newest on disk, gp0.3xdev of 2026-11-11 to 17; none newer):

| Tech | Pros seen / stood by 6:00 | 7:00 | 8:00 | Median delay from its start | gp1dev by 6:00 | 7:00 | 8:00 | Delay |
|---|---|---|---|---|---|---|---|---|
| Spire | 32% | 58% | 63% | 76 s | 11% | 33% | 45% | 160 s |
| Hydralisk Den | 34% | 56% | 65% | 74 s | 20% | 33% | 42% | 80 s |
| Lair | 38% | 62% | 67% | 71 s | 10% | 32% | 39% | 229 s |
| Mutalisk | 61% | 62% | 87% | 17 s | 44% | 57% | 91% | 28 s |

**By which unit** (300 re-played pro games: the Protoss's own unit nearest the tech at its first sight):

| Tech (n) | First sight by |
|---|---|
| Spire (175) | Corsair 63%, Zealot 18%, Probe 9%, none in range 6%, Dark Templar 2% |
| Hydralisk Den (243) | Corsair 53%, Zealot 23%, none in range 13%, Probe 6% |
| Lair (216) | Corsair 53%, none in range 25%, Zealot 10%, Probe 10% |
| Lurker (87) | Zealot 33%, none in range 21%, Dragoon 15%, Corsair 15% |

- The pros see the Spire by its Corsairs over the Zerg's bases. gp1dev sees a standing Spire half as often by 7:00 and
  twice as late, and its Lair three times later.
- The Protoss has no scan. Its scouting is its Corsairs' and Zealots' movement, so a scan sampler like TvZ's has no
  Protoss counterpart.

## 4. The pros' conditional choices: what is an answer, what is base rate (eval/branch_discovery.py; in-sample)

Each candidate as a trunk table against each plan's tech belief, read with the trunk's take rule. Ordered after the
enemy's tech building's start (its build order):

| After the... | Stargate | Corsair | Forge | Cannons (mean) | Citadel | Templar Archives | Robotics Facility | Observatory |
|---|---|---|---|---|---|---|---|---|
| Spire, +150 s (1,814) | 93% | 91% | 100% | 3.9 (5.7 by +300 s) | 90% | 64% | 13% | 6% |
| Den, hydralisks (399) | 87% | 82% | 98% | 3.6 (5.4) | 90% | 43% | 11% | 1% |
| Den, lurker first (258) | 89% | 86% | 100% | 3.3 (4.9) | 86% | 40% | 5% | 0% |

- Cannons by a mineral line by +300 s: 69% against the Spire, 49-50% against the Den.

The candidates (the rule: taken in ≥ 50% of the plan's games, false starts ≤ 10%, P_pro at a high belief 0.10 above
the low):

| Candidate | Against | Taken in the plan's games | False starts (by plan) | P(event): belief ≥ 0.8 / < 0.2 | Had by 10:00, the plan / others | Verdict |
|---|---|---|---|---|---|---|
| Stargate, Corsair | spire first | 100% | 100% | 0.75 / 0.25 | 93% / 85-91% | base rate |
| Stargate, Air Weapons | spire first | 100% | 100% | 0.42 / 0.04 | 68% / 33-38% | base rate by take; the air weapons' rate moves with the Spire, but the spire belief is high in nearly every game (its prior 0.70) |
| Cannon ring | spire first | 76% | 60% | 0.76 / 0.63 | 75% / 67-78% | base rate |
| Citadel, Archives, Storm | any | 70-81% | 21-56% | — | 68-90% in every main plan | base rate |
| Citadel, zealot speed | any | 8-75% (75% against the Spire, with 53% false starts) | 2-53% | — | 85-96% in every main plan | base rate |
| Robotics, Support Bay, Reaver | hydralisks | 42% | 12% | 0.34 / 0.16 | 4.5% / 2-4% | fails |
| **Robotics, Observatory, Observer** | **lurker first** | **83%** (first take 8:00) | **14.6%** (hydralisks 46%, spire 7.5%, zerglings 22%) | **0.96 / 0.20** | **23% / 2-4%** | **fails the 10% bar only on hydralisk games** |
| Robotics, Observatory, Observer (exploratory) | **the Den: lurker first or hydralisks** | 69% of 657 | 8.9% (spire 7.6%, zerglings 56% of 50) | 0.73 / 0.27 | 11% / 2-4% | passes the numbers; the merged tech wasn't in the rule |

- **The Protoss's anti-mutalisk play is base rate in PvZ:** Stargate, Corsairs, Forge, cannons, Citadel and Templar
  come in nearly every game, whatever the Zerg. This is TvZ's Engineering Bay over again: no trunk directive is
  needed, and a table can't make one.
- **The one candidate whose pros' rate moves with the belief is detection:** Robotics Facility, Observatory, Observer
  against the Den's tech. Its false starts are hydralisk games: the belief can't tell lurkers from hydralisks early,
  and hydralisk games often turn to lurkers.
- **gp1dev's own detection chain by 10:00** (its replays; small n): against lurker first (12 games) a Robotics
  Facility 58%, an Observatory 42%, an Observer 8% (1 game). The pros: 90% and 49%, and the whole chain 23%. So
  gp1dev builds the Observatory about as often as the pros but rarely the Observer.

Two branches went into train/pro_branch.py's `BRANCHES_BY[("PvZ", "P")]`, measured offline and **not wired**:
- `PREP_VS_LURKER` (the chain against lurker first: the rule's candidate);
- `PREP_VS_DEN` (the same chain against "lurker first+hydralisks", exploratory).

The scorer sums a tech written "A+B" (gary/agent/selector.py; TvZ's techs have no "+", so the same read).

## 5. The ceiling audit (eval/ceiling_audit.py --matchup PvZ --race P; cross-fitted on the belief's folds)

2,658 games, 40,729 moments (runs/ceiling/PvZ_P_20261203/report.json, runs/ceiling_audit_PvZ_P.log).

| Branch | Moments (rate) | Trunk: log-loss / Brier / AUC | Trunk + own style | Ceiling | Ceiling - trunk (90% interval), AUC |
|---|---|---|---|---|---|
| `PREP_VS_LURKER` | 40,467 (0.23) | 0.340 / 0.108 / 0.883 | 0.346 / 0.110 / 0.885 | 0.261 / 0.080 / 0.937 | 0.079 [0.074, 0.084], +0.054 |
| `PREP_VS_DEN` | 40,467 (0.23) | 0.343 / 0.109 / 0.882 | 0.353 / 0.113 / 0.881 | 0.261 / 0.080 / 0.937 | 0.082 [0.076, 0.087], +0.055 |

- **The table is already strong:** AUC 0.88, against TvZ's 0.75.
- **Own style doesn't help** (−0.006 and −0.010 nats). The Protoss's opening style (stargate or citadel first) adds
  nothing the chain's position doesn't already say.
- **Where the gap is:** looked moments (0.14 nats; unlooked 0.04) and after 6:00 (0.13; before 0.03, where the
  event's rate is 2%).

**The residual** (depth-3 trees on the named facts):

| Branch | Tree's held-out R² | Top facts | Trunk + top 1 / 2 / 3 close |
|---|---|---|---|
| `PREP_VS_LURKER` | 0.33 | own Probes 0.39, time 0.25, own Gateways 0.21, enemy hydralisks seen 0.15 | 35% / 40% / **49.6%** |
| `PREP_VS_DEN` | 0.33 | own Probes 0.40, time 0.24, own Gateways 0.22, enemy hydralisks seen 0.14 | 36% / 42% / **52.1%** |

- **The highest-residual leaf is an enemy fact:** 45+ Probes with **hydralisks seen**, before 7:45. The ceiling is
  0.35 above the table there (513 moments): the pros start the Robotics Facility when they see hydralisks, more than
  the belief's bucket says.
- **The outcome** (P(won)): the symbolic state at AUC 0.51-0.53, the full state 0.55 at 4:00 to 0.66 at 10:00.
  - The log-loss gain is 0.015-0.055.
  - Own Probes, Nexuses and spawn distance close 43-45%.

**By the rule written first:**
- Both residuals are meaningful.
- Neither is closed cleanly by one or two facts: two close 40-42%.
- The top three close 49.6% (`PREP_VS_LURKER`, a hair under half: the rule's "discovery" case) and 52.1%
  (`PREP_VS_DEN`, over it).
- As in TvZ, the top facts are the player's own tempo (Probes, Gateways, time), which docs/PHASE3_AUDIT.md §5 found
  suppresses directives on Gary's slower games. The one enemy fact (hydralisks seen) is nameable and already in the
  candidate list.
- So this is a borderline case, not an unexplained enemy-side concept. A discovery loop isn't recommended before
  Step 2 checks the hydralisk fact.

## 6. gp1dev today: what the trunk would replace (read-only)

gp1dev (gp0.39dev) carries no strategic stop-gap in PvZ:
- **Macro:** learned (P_all_v2coming10), dice, no scripted builds, no caps, no bank escape, no answers.py
  equivalent, no scans.
- **Army:** the learned commit model (PvZ_P_airct), no army rules.
- **Fight:** the role model plus option `fightrules`'s pull and reinforce, and the Psionic Storm cast rule (AGENTS.md
  "The Terran's fight rules", the cast entry). These are tactical, not strategic.

So a PvZ trunk replaces no rule. It adds the strategic read, the explanations (Coach Q2/Q3) and the adaptation the
macro model doesn't make alone: the Observer that gp1dev rarely builds against lurkers.

## 7. Step 2, proposed (for the user's call)

1. **Scouting first.**
   - gp1dev sees the Spire half as often and twice as late as the pros, and its Lair three times later; without that
     the belief stays at the prior and no directive starts.
   - The pros see by Corsairs (63% of first Spire sights). gp1dev's Corsairs and the army model's scouting moves are
     where to look.
   - A 0-game look at its records: where its Corsairs fly at 5-8 minutes.
2. **One directive, observe mode first:** `PREP_VS_DEN` (Robotics Facility, Observatory, Observer against the
   Den's tech), wired as `PREP_VS_MUTA` was in TvZ.
   - It would be read and recorded and explained in Coach, with no goals yet.
   - Pinned with the PvZ V2 belief: `gp1dev+trunk` in PvZ.
   - Then goals, judged on told-lurker drills against gz1dev, like TvZ's §11.
3. **Before pinning, a 0-game check** of the table with an "enemy hydralisks seen" field (the residual's one enemy
   fact). Like docs/PHASE3_AUDIT.md §5: held out and on gp1dev's games, adopted only if it doesn't suppress.
4. **No anti-mutalisk directive:** it is base rate in PvZ (Stargate, Corsairs, cannons in nearly every game).
5. **No discovery loop.**
