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

## 8. Step 2a (2026-12-04; 0 league games)

**The adoption rule for the "enemy hydralisks seen" field, written before its numbers:** it goes into the pinned
`PREP_VS_DEN` table only if:
- it improves held-out log-loss (the 90% interval of v1 - v1+field above 0);
- it keeps spire-first false starts at 10% or under;
- it doesn't suppress or delay a start on gp1dev's lurker-first games.

Otherwise `PREP_VS_DEN` is pinned on v1.

### 8.1 Why gp1dev's Corsairs see the Spire late (0 games; eval/air_scout.py, eval/air_parity.py)

gp1dev's 112 PvZ league games against gz1dev (DP252a, DP252b, RB274a) against 300 modern pro games, re-played:

| | Pros | gp1dev |
|---|---|---|
| First Stargate ordered, median | 4:34 | 5:04 |
| First Corsair trained, median | 5:25 | 6:03 |
| First Corsair in the game, median | 5:51 | 6:27 |
| A Corsair out by 6:00 / 7:00 / 8:00 | 53% / 79% / 87% | 9% / 78% / 88% |
| A Corsair over the Zerg's main by 7:00 / 8:00 / 9:00 | 47% / 55% / 63% | 6% / 14% / 21% |
| Over the Zerg's natural by 7:00 / 8:00 / 9:00 | 51% / 64% / 69% | 3% / 19% / 36% |
| From the first Corsair out to the main (where it got there), median | 30 s | 60 s |
| A standing Spire seen by 7:00 | 57% | 33% |

**(a) Timing.** The first Corsair is about 36 s later because the Stargate is 30 s later: a macro decision, the build
model's. By 7:00 as many gp1dev games have one as the pros'.

**(b) Movement.** This is the larger gap: by 8:00 a Corsair has been over the Zerg's main in 14% of gp1dev's games,
55% of the pros'. The air clusters' commit decisions at 5:00-8:00, on ticks every 5 s:

| | Orders an air cluster-minute | P(keep) |
|---|---|---|
| The pros (the model's held-out report from its training: dataset v6's PvZ ticks were lost on 2026-11-26) | 5.2 / 4.5 / 3.8 at minutes 5 / 6 / 7 (the model 5.5 / 4.5 / 3.9) | about 0.62 (from the rate: 4.5 of 12 asks a minute) |
| The deployed model on gp1dev's own replays, offline (built into ticks as the data is) | 3.5 | 0.71 |
| The model in play (gp1dev's records, 1,700 decisions) | 3.2 (26.8% acted) | 0.72 |
| What gp1dev's air clusters did, labelled as the pros' are | 2.4 | — |

- **No input mismatch:** the model gives the same keep odds in play as offline on the same games (0.72 against
  0.71).
- **The model is more passive in gp1dev's states than in the pros'.** It reads Gary's game (later Corsairs, less
  known of the Zerg) as a reason to stay.
- **About a third of its orders don't show up** in what the air clusters did (3.2-3.5 decided, 2.4 done).
- **Destinations:** of its engage and move orders, 24% go to the Zerg's main or natural (105 of 446); the rest go
  elsewhere.

**Next step (Step 2b, 0 games first):**
- a pipe check of the air clusters' orders: why about a third of them leave no trace, through the order records' fates
  and the hands;
- whether the Zerg main counts as known enemy presence in the model's grid when it engages (an engage can only target
  cells next to known enemy presence).

Only then the model's passivity: the Stargate's timing is the build model's, and the keep rate is the commit model's.
No stop-gap is proposed.

### 8.2 The hydralisks-seen field: rejected (0 games; eval/seen_field.py)

The field: the most Hydralisks ever in sight at once by the sample (the detected view), 0 or 1+. The backoff tries it
first, then v1's levels.

**Held out** (the belief's 5 folds; 2,658 games, 40,467 moments):

| Branch | Set | Log-loss | Brier | AUC | Gain vs v1 (90% interval) | Started in lurker-first games | Hydralisk games | Spire-first (false) |
|---|---|---|---|---|---|---|---|---|
| `PREP_VS_DEN` | v1 | 0.343 | 0.109 | 0.882 | — | 75.6% | 69.7% | 7.8% |
| | + hydralisks seen | 0.329 | 0.103 | 0.892 | 0.014 [0.011, 0.017] | **0.0%** | **0.0%** | 0.1% |
| `PREP_VS_LURKER` | v1 | 0.340 | 0.108 | 0.883 | — | 79.8% | 46.6% | 7.6% |
| | + hydralisks seen | 0.328 | 0.103 | 0.892 | 0.012 [0.010, 0.014] | 39.1% | 11.3% | 2.1% |

**gp1dev's 112 games** (its belief computed offline with the pinned model on its replays' detected view and
sighting states):

| | Lurker first (12) | Hydralisks (11) | Spire first (87, false) |
|---|---|---|---|
| `PREP_VS_DEN` v1 | 58%, first at 8:00 | 46%, 9:00 | 3% |
| `PREP_VS_DEN` + hydralisks seen | **0%** | 0% | 0% |
| + hydralisks seen, the field held at 0 (scouting that never sees one) | 8% | 9% | 0% |

- The field predicts the pros' next item better, but it takes away the take.
  - With hydralisks seen, the matched low-belief contrast cell (the same sighting, a low belief) is high too, so the
    branch's cell no longer clears it.
  - Without them seen, the cell is low.
- Either way, the trunk stops starting. By the rule written first (no suppression on gp1dev's lurker-first games):
  **rejected**. `PREP_VS_DEN` is pinned on v1.

### 8.3 The opt-in wiring (gp1dev+trunk; gp1dev's default unchanged)

- **gary/agent/manifests.py TRUNK:**
  - `plan_belief["PvZ_P"]`: runs/plan_belief/PvZ_P_V2detsight_20261203/model.pkl;
  - `tables["PvZ_P"]["PREP_VS_DEN"]`: runs/selector/PvZ_P_PREP_VS_DEN_pinned_20261204.json (v1, 2,658 games, 110
    cells, tech "lurker first+hydralisks", the chain Robotics Facility, Observatory, Observer).
  - Only `gp1dev+trunk` reads it. gt1, gz1, gp1, gz1dev and gp1dev are identical; gt1dev's trunk dict carries the
    PvZ entry, which a Terran never reads.
- **gary/agent/trunk.py:** `DIRECTIVES[("P", "Z")]["PREP_VS_DEN"]` (its three items, for a later goals step) and
  `MODES[("P", "Z")]["PREP_VS_DEN"] = "observe"`: re-scored every 30 s, recorded, no goal.
  - The Protoss's items are counted as the trunk's context counts every race's (executor.count): on the map (a
    building warping in), in production (an Observer in a Robotics Facility's queue), reserved, or being placed. That
    is the build orders' count from the order (tests/test_pvz_trunk.py).
  - The sighting states are the trunk's own (no scans), looked at every 48 frames.
- **A play-against-table mismatch, found by a check game and fixed** (gary/agent/selector.py):
  - A one-chain table's moments have "b" 0 (train/pro_branch.py pads it); play's fields had no "b", so the read fell
    to `belief|a` (backoff level 3).
  - The scorer now pads it. Two-chain tables (TvZ's) are unchanged.
  - The second check game reads all 15 samples at level 0.
- **eval/coach.py:**
  - `PREP_VS_DEN` in words ("the anti-Hydralisk-Den read", the chain watched, the build model's own);
  - a merged tech as "lurkers first or mass hydralisks";
  - an observed chain's items among Q3's watched units.
  - Q2 on the check game: "Is the anti-Hydralisk-Den read on (...)? In 1122 pro games in the same spot (lurkers first
    or mass hydralisks rated 0%-20% likely, the Zerg main scouted, no Robotics Facility yet, between 6:00 and 8:00),
    the pros took that branch within 2 minutes 16% of the time (likely 14%-18%). So the read is off."
- **Check games** (two 10-minute `gp1dev+trunk` against gz1dev, Attitude SE 2.1, seed 4004; not league rounds):
  15 plan_belief and 15 branch_select records each. Gary saw the Lair at 6:29, the Spire at 6:35 and a Mutalisk at
  6:58; its belief went to spire first (90% at 7:32), and the read stayed off.

### 8.4 Step 2b, proposed (for the user's call)

1. **The air clusters' pipe check (0 games):**
   - why about a third of the commit model's air orders leave no trace;
   - whether the Zerg main is known enemy presence when the model engages.
   - Then, if the pipe is clean, the passivity is the commit model's (a retrain or RL question for later); no
     stop-gap.
2. **`PREP_VS_DEN` as goals on told-lurker PvZ drills** against gz1dev (told a lurker style), paired with observe mode,
   as TvZ's §11:
   - the Observer by the drills' end;
   - the first detection after Lurker Aspect against the pros';
   - spire-first false starts on gz1 games.
   - Written before it runs, 16 games.
3. Still no anti-mutalisk directive and no discovery loop; the hydralisks-seen field stays out.

## 9. Step 2b (2026-12-04)

### 9.1 The air orders' pipe (0 games; gp1dev's DP252a, DP252b, RB274a)

§8.1 left two questions:
- why about a third of the commit model's air orders didn't show in what the air clusters did;
- whether the Zerg's main counts as known enemy presence when the model engages.

**(a) The orders aren't lost. The clusters are asked less often than the data samples them.**
- **Every decided order went out:** of the 456 air engage and move decisions at 5:00-8:00, 446 were sent. The other 10
  were "no cell on that side: its commitment stands". The next order record is the army's minimap move or attack-move,
  fate "sent" (275 and 171).
- **The labeller counts them:** ingest/army_dataset.py counts an order that sends one Corsair or more 2+ cells; play's
  orders send them all.
- **Play asks the air clusters less often than the data's ticks:**
  - the data samples every cluster every 5 s (TICK);
  - gp1dev's games, built into ticks as the data is, have 2,391 air-cluster ticks at 5:00-8:00, and play asked the air
    clusters 1,700 times (71%);
  - 26.8% acting × 1,700 / 2,391 = 19%, the 19.7% labelled: the whole difference.
- **Where the asks go** (each tick against play's decisions):
  - 78% of ticks had an air question within the tick;
  - of the 531 without, 346 had the ground clusters asked instead;
  - about 150 had no commit question at all (the hands with the fight layer's commands, a parked build or the gas;
    or free);
  - 33 came before the first air question of the game.
  - Play's first air question comes a median 1 s after the data's first air tick, so a new Corsair isn't missed.
- **The cause:** play's commit question rotates one index over the clusters list (`clusters[ask_turn % len]`, the
  next question COMMIT_TICK / len later). The list's size and order change between questions (biggest first; the
  flyers last), so a cluster can be passed over for a turn.
- **That is a play-against-training cadence difference, race-agnostic.** Fix, opt-in: option `fairask`
  (gary/agent/army.py `_stalest`). Each question goes to the cluster asked longest ago, matched by its densest cell
  within 2 and its kind (ground or air). Every cluster is then asked once a cycle whatever the order.
  tests/test_fair_ask.py; off in every build.
  - Not tested in games yet. Its own check is a 16-game screen on the air clusters' asks and orders a cluster-minute
    (`gp1dev+trunk+fairask` against `gp1dev+trunk`, PvZ against gz1dev) before it goes with the trunk. It changes every
    cluster's cadence, ground's too, so it wasn't put into these drills.

**(b) The Zerg's main is known enemy presence, as the data counts it.**
- Play's grid (gary/policy/army.py ArmyTracker.inputs) and the data's (ingest/army_dataset.py) build the engage mask
  alike: channel 3 enemy army in sight, 6 enemy buildings ever seen, 7 enemy army in the last 30 s.
- In gp1dev's games the Zerg's main cell (or one next to it) holds a building it had seen by 5:00 in 58% of games, by
  6:00 in 82%, by 7:00 in 89% and by 8:00 in 91%.
- So the main can be an engage target in most games once Corsairs are out. Where the orders go (24% to the main or
  natural) is the model's "where" odds, not the pipe.

**So the pipe is clean but for the cadence.** The rest of §8.1's gap is the commit model's own choice in gp1dev's states
(keep 0.71) and the Stargate 30 s late (the build model's). No scouting stop-gap.

### 9.2 `PREP_VS_DEN` as goals, written before the drills run

**The switch:** option `trunkgoals` makes the trunk's `PREP_VS_DEN` the macro's goals. Its items are a Robotics
Facility, an Observatory and an Observer, started when the pros' table takes it. It is opt-in: default gp1dev has no
trunk, and parity is unchanged.

**The opponent:** gz1dev told 23, PvZ_Z's "pool first, 3 hatcheries, lurker first". It plays it: in a 15-minute check
game it had the Lair at 3:00, the Den at 4:32, Lurker Aspect at 9:33 and Lurkers from 10:27. The spire style is 20,
"pool first, 3 hatcheries, spire first".

**The pros' reference** (268 modern lurker-first PvZ games):
- Lurker Aspect at a median 7:58;
- the first Observer a median 162 s after it (quartiles 124-193 s), never in 12%;
- an Observer by 10:00 / 12:00 / 15:00 in 24% / 84% / 88%.

**The rounds** (`--gg 0`, against gz1dev):
- **RD326o (observe), 16 games:** `gp1dev+trunk` against `gz1dev+told23`, the 8 ladder maps × seeds 4004-4005, 15
  minutes.
- **RD326g (goals), 16 games:** `gp1dev+trunk+trunkgoals`, the same maps, seeds and opponent.
- **RD326s (spire false starts), 8 games:** `gp1dev+trunk+trunkgoals` against `gz1dev+told20`, the 8 maps × seed 4004,
  12 minutes.

**The criteria.** Lurker games are those where the Zerg researched Lurker Aspect; a criterion's goals and observe values
are compared on the same games.
1. **An Observer by 12:00 and by 15:00:** goals at least 25 points above observe, and at least 70% by 15:00 (pros
   88%).
2. **The first Observer after Lurker Aspect:** goals' median at or under the pros' upper quartile (193 s), and earlier
   than observe's.
3. **Goal health:**
   - each started directive has all three items ordered within 240 s of its start in at least 90% of starts;
   - no item ordered as the trunk's goal more often than its count (no loop);
   - Probes at 10:00 within 4 of observe's (the paired median), and the bank at 10:00 within 300 of it;
   - every scored branch_select read at backoff level 0.
4. **Spire false starts:** `PREP_VS_DEN` started in at most 1 of RD326s's 8 games. 0 meets the 10% target; 1 is at
   the bar and reported as such.
- **Reported, not judged:** the observe arm's read (on and off) and when; results.
- **Go for Step 2c if 1-4 hold.**

### 9.3 The drills' results (40 games; eval/directive_drills.py, runs/ceiling/drills_RD326g_RD326o.json)

- **The rounds:** RD326o (observe), RD326g (goals) and RD326s (spire) played as written.
- **Lurker games:** 11 of the 16 pairs had Lurker Aspect researched in both arms (median 8:57 observe, 9:33 goals; the
  pros' 7:58). The other 5 pairs went without it in one arm or both.

| Criterion (as written) | Goals | Observe | Pros | Met |
|---|---|---|---|---|
| 1. An Observer by 12:00 | **91%** (10 of 11) | 64% (7 of 11) | 84% | yes (+27 points) |
| 1. An Observer by 15:00 | 91% | 91% | 88% | **no** (+0; 70%+ met) |
| 2. First Observer after Lurker Aspect, median (an earlier Observer negative) | **101 s** | 217 s | 162 s (quartiles 124-193) | yes |
| 3. The three items had within 240 s of the start | 9 of 9 starts (7 as the trunk's goals, 2 with the build model's own first) | — | — | yes |
| 3. No item ordered as a goal more than once | 7 of 9 | — | — | **no** (2) |
| 3. Probes and the bank at 10:00, goals minus observe (paired median) | 0 and 0 | — | — | yes |
| 3. Every scored read at backoff level 0 | 473 of 479 | | | **no** (6) |
| 4. `PREP_VS_DEN` started in spire games (RD326s) | **0 of 8** | — | — | yes (2 of the 8 Zergs also researched Lurker Aspect; no start) |

- **Where it fired:** the read was on in 5 of the 11 lurker games in each arm (median 8:01). Only the goals arm
  started, in the same 5. In the 6 others the belief never reached the cell's take: scouting, §8.1.
- **Its effect on the Observer** (median, an earlier Observer negative): it comes 116 s earlier, about 1.5 min before
  the pros' median.
- **The two double goals:**
  - Octagon 4005: the Robotics Facility's first placement dropped ("dropped" 22 s after it was handed) and it was
    asked again. A retry, not a loop.
  - Attitude 4005: a second Observer goal 32 s after the first ("train Observer" sent both times), the first not yet
    counted when the trunk asked again. One Observer too many, once.
- **The 6 level-2 reads:** 3 in each arm, at one state whose finest cell has fewer than 25 pro games
  (Observatory had, unlooked, a low belief, 9:30-10:00). That is the written backoff, not a mismatch.
- **By 15:00 the build model makes the Observer itself** (91% in both arms), so the directive's effect is when, not
  whether.
- **Small n:** 11 lurker pairs; one game moves a share 9 points.

**Coach on a goals game** (RD326g Fighting Spirit 4004 at 9:00; runs/t26/coach_q1_5.txt):
- **Q2:** "At 8:31 Gary's guess at the Zerg's plan: pool first, 3 hatcheries, hydralisks 35%; pool first, 3
  hatcheries, lurker first 28% ... What Gary had seen: a Hydralisk at 6:22 out on the map; a Hydralisk Den at 7:43 at
  a base; a Lair at 7:44 ... Already under way: the anti-Hydralisk-Den read, since 8:01."
- **Q3:** "9:25: Observatory, chosen by the anti-Hydralisk-Den read (65% of 511 pro games in that spot did it) ... then
  started. part of the anti-Hydralisk-Den read, begun at 8:01 ... because at 8:01: lurkers first or mass hydralisks
  rated 50%-80% likely, the Zerg main scouted, no Robotics Facility yet, after 8:00 ... Gary's guess at 8:01: lurkers
  first 35%, with the Zerg main scouted."
- **Fixed after reading it:** `PREP_VS_DEN`'s description said "watched only" in goals mode too. It is now neutral;
  an observed read adds "watched only, the build model's own".

**Verdict:**
- **The directive does what it is for:** where it fires, the Observer comes about 2 minutes earlier than without it
  (by 12:00 in 91% against 64%), with no false start on spire games and no cost to Probes or the bank.
- **As written, three bars miss:** by 15:00 (no difference: the build model gets there by itself), the double goals
  (2, a retry and an over-ask) and the level-0 reads (6, the written backoff).
- **The binding limit is upstream:** the read fires in only 5 of 11 lurker games, because gp1dev's scouting leaves the
  belief at the prior (§8.1, §9.1).

### 9.4 Step 2c, proposed (for the user's call)

1. **First, option `fairask`'s own 16-game screen in PvZ:** `gp1dev+trunk+fairask` against `gp1dev+trunk`, gz1dev,
   seeds 4004-4005. Measure the air clusters' asks and orders a cluster-minute, a Corsair over the Zerg's main by 8:00,
   the Spire and the Den seen by 7:00, and the read's firing on told-lurker games. The cadence fix is the one pipe
   difference found, and scouting is what holds the directive back.
2. **Then, before any promotion:** a 48-game PvZ guardrail of `gp1dev+trunk+trunkgoals` against gp1dev (paired score,
   gap windows), the drills' Observer measures again, and Coach Q2/Q3 reviewed.
3. **Not yet:** promoting the trunk into gp1dev, a third matchup, or a scouting stop-gap. Human play-testing against
   gt0.57dev (TvZ) stays open in parallel.

## 10. Step 2c (2026-12-04/05)

### 10.1 The second Observer goal in RD326g Attitude 4005 (0 games)

- **The first Observer order was rejected by the game, not lost by the trunk.**
  - At 10:45 the trunk asked for the Observer with 156 gas.
  - 14 frames before its "train Observer" went out, the build model's own High Templar order (50/150) took the gas:
    148, then 6, in the re-simulated replay.
  - The game refused the Observer: the pov log's "✗ rejected: train", 3 frames after the command.
- **The trunk recovered as designed:** no "started" fate, so it asked again after ASK_AGAIN (30 s). The second order
  started 0.7 s later, and the directive ended.
- **A gap of the macro in general, not of the trunk or the Protoss's counting:** money spent by an order sent a moment
  before isn't yet in the next decision's money. Noted, not fixed here.

### 10.2 The criteria, written before the games

**Part A, option `fairask`'s screen** (16 paired games):
- **Arms:** RF327a `gp1dev+trunk+fairask` against RF327b `gp1dev+trunk`, both against gz1dev (unforced), the 8 ladder
  maps × seeds 4004-4005, 15 minutes, `--gg 0`.
- **Measures** at 5:00-12:00, each round's replays built into the data's ticks (eval/air_parity.py):
  - the air clusters' ask coverage (ticks with an air question within the tick; RD/DP gp1dev 71% by decisions per
    tick, 78% by ticks covered);
  - air orders a cluster-minute, decided and done;
  - the same for the ground clusters;
  - a Corsair over the Zerg's main by 7:00 and 8:00, a standing Spire seen by 7:00 (eval/air_scout.py);
  - the paired score (eval/paired.py, supply and critic).
- **It passes if all hold:**
  - air decisions per air tick at least 0.85 (B's measured on the same games);
  - air orders done a cluster-minute at least 15% above B's;
  - ground decisions per ground tick not below B's by more than 0.05, and ground orders done a cluster-minute within
    15% of B's;
  - a Corsair over the main by 8:00 and the Spire seen by 7:00 not below B's by more than 10 points;
  - the paired score by supply: lower 90% bound at or above -0.15 (16 games' MDE about ±0.15).
- If it passes, Part B's trunk arm carries `+fairask`; if not, it doesn't, and why is written here.

**Part B, the guardrail** (48 paired games):
- **Arms:** RG327a `gp1dev+trunk+trunkgoals` (`+fairask` if Part A passed) against RG327b `gp1dev` (the default),
  both against gz1dev (unforced), the 8 ladder maps × seeds 4004-4009, 20 minutes, `--gg 0`.
- **The bars:**
  1. The paired score (eval/paired.py `--grade all`): by supply, the lower 90% bound at or above -0.08 (48 games'
     MDE about ±0.09); the critic reported.
  2. The gap to the pros per window (eval/gap_windows.py `--side P`, all, macro and fight): no window further from
     the pros with its 90% interval clear of 0.
  3. `PREP_VS_DEN` started in at most 10% of the games whose Zerg went spire first (the pros' rule on the replay).
  4. In games whose Zerg went lurker first or hydralisks: an Observer by 12:00 not below B's, its median time not
     later than B's (reported with n).
  5. Goal health: every started directive with its three items had within 240 s in at least 90% of starts; no item
     asked as a goal more than twice (a retry allowed).
  6. Coach Q1-Q5 on one game where it fired and one spire-first game where it didn't: read for faithfulness and
     wording (reported).
- **Promotion recommended** (trunk and trunkgoals, plus fairask if it passed, into gp1dev as gp0.40dev) only if 1-5
  hold; the call is the user's.

### 10.3 Part A: `fairask` fails its screen (RF327a against RF327b, 32 games)

Both rounds played as written. At 5:00-12:00 (eval/air_parity.py `--cadence`; runs/ceiling/cadence_RF327a_RF327b.json):

| | RF327a (+fairask) | RF327b | Bar | Met |
|---|---|---|---|---|
| Air questions per air tick | 0.692 | 0.701 | at least 0.85 | **no** |
| Air orders done a cluster-minute (decided) | 2.60 (2.50) | 2.49 (2.37) | +15% | **no** (+4%) |
| Ground questions per ground tick | 0.708 | 0.736 | within 0.05 | yes |
| Ground orders done a cluster-minute | 2.16 | 2.11 | within 15% | yes |
| A Corsair over the Zerg's main by 8:00 | 6% | 19% | within 10 points | **no** (-13) |
| A standing Spire seen by 7:00 | 31% | 25% | within 10 points | yes |
| The paired score by supply (A - B) | +0.016 [-0.031, +0.062] | | lower bound -0.15 | yes |
| By the critic / the critics | -0.042 [-0.142, +0.064] / -0.081 [-0.167, -0.003] | | reported | |

- **`fairask` fails, so Part B's trunk arm runs without it.** The option stays in the code, off.
- **§9.1's diagnosis was incomplete.** The fair order didn't raise the air clusters' questions per tick (0.69 against
  0.70). The ground clusters are under-asked too here (0.71 and 0.74).
  - The shortfall isn't which cluster the rotation picks. The questions come late: the commit question waits for the
    army layer's turn, and a cluster is asked once a cycle of `COMMIT_TICK` / clusters plus the wait.
  - DP252a's 5:00-8:00 had the ground at 1.01 a tick and the air at 0.72. Over 5:00-12:00 here, both are about 0.7.
  - The fix to try, if any, is the question's timing (asks due by the tick, not after the hands), not the order.
    Not done here.

### 10.4 Part B: the 48-game guardrail (RG327a `gp1dev+trunk+trunkgoals` against RG327b `gp1dev`)

Both rounds played as written: 48 games each, gz1dev unforced, 20 minutes, `--gg 0`; no `fairask` (§10.3).

**The Zerg's plans:** the unforced gz1dev went spire first in 44 of 48 games, hydralisks in 2, lurker first in 2. So the
directive had little to do: it started in 2 games.

| Bar | Result | Met |
|---|---|---|
| 1. The paired score by supply (A - B, 90%) | -0.005 [-0.016, 0.000] (the critic -0.006, the critics -0.004) | yes (floor -0.08) |
| 2. The gap per window (A - B; all / macro / fight) | within ±0.008 in every window, every interval around 0 | yes |
| 3. Spire-first false starts | 1 of 44 (2.3%; KnockOut 4009, started at 9:01) | yes |
| 4. Den games (4): an Observer by 12:00 | 25% against 25%, the same median (12:06) | yes, but n 4 tells nothing |
| 5. Goal health | **1 of 2 starts with its three items within 240 s; one item asked 16 times** | **no** |

**The goal loop, Backrooms 4008** (hydralisks):
- `PREP_VS_DEN` started at 8:01. Its Robotics Facility was placed at the natural's front, under the Zerg's army.
- Each time the Probe died or turned back: "couldn't be built (its Probe is gone)", "no Probe on its way to it: the
  order was lost". Nine placements from 10:32 to 19:23, and it was never built.
- The trunk asked the item again every ASK_AGAIN (30 s), 16 times; gp1dev's own game never built one.
- **A real gap, race-agnostic:** the trunk re-asks an item that keeps failing in execution with no backoff and no
  change of place. The placement model kept choosing the natural's front (66-72%).
- No fix here: this step's scope ended at the guardrail.

**Coach, two spot checks** (runs/t27/coach_spot.txt):
- **Backrooms 4008 at 8:30 (it fired):**
  - Q2 words the belief (spire first 44%, lurker first 28%, hydralisks 16%), the Hydralisk at 6:20, the Den and the
    Lair at 7:15, then "Should Gary start the anti-Hydralisk-Den read ...? In 511 pro games in the same spot ... the
    pros started it within 2 minutes 65% of the time ... So Gary began the anti-Hydralisk-Den read: Robotics Facility,
    Observatory and Observer."
  - Q3 ties the Robotics Facility to the read and its cell.
  - Q5 shows the failure: "8:26: Robotics Facility dropped: couldn't be built (its Probe is gone)".
- **Attitude 4004 at 8:00 (spire first, it didn't fire):** Q2: the Spire seen at 6:35, mutalisks first 100%, and "In
  1122 pro games in the same spot (lurkers first or mass hydralisks rated 0%-20% likely ...), the pros started it
  within 2 minutes 16% ...".
- Both are faithful to the records.

### 10.5 Verdict and recommendation

- **Hold: don't promote.** Bars 1-4 hold: no measurable cost, no window worse, 2.3% spire false starts. Bar 5 fails:
  the 16-ask Robotics Facility loop.
- **Unforced gz1dev rarely goes Den tech** (4 of 48), so the guardrail says little about the directive's benefit.
  RD326's drills showed it (an Observer about 2 minutes earlier where it fired).
- **`fairask` stays off:** it failed its screen. The ask shortfall is the questions' timing, not the order (§10.3).
- **Next, 0 games first:**
  1. A race-agnostic backoff for a trunk item that keeps failing in execution: after 2 failed placements, wait
     longer, and let the placement model choose again without the failed spot (unit test).
  2. Re-run the 16 told-lurker drills with it, goals against observe, plus a goal-health check on RD326g and RG327a's
     starts.
  3. Then promotion (gp0.40dev) on the user's call.
- In parallel and independent: the commit question's timing (asks due by the tick) as its own screen, if the Corsairs'
  scouting is still wanted.

## 11. Step 2d (2026-12-05): the goal loop fixed, the drills again

### 11.1 Backrooms 4008, read again (0 games; RG327a's records, pov and re-simulated replay)

§10.4 had the loop as one spot under the Zerg's army. The records say two things went wrong, both race-agnostic:
- **Two Probes lost on the way** (8:26 and 9:15): the placement model drew the natural (front 72%, then by its
  minerals), and both Probes died walking there ("couldn't be built (its Probe is gone)"). Probes died at the
  natural's approach and in the main at 8-9 minutes.
- **One main tile, its order lost five times** (10:38-17:27): the Robotics Facility went to tile (15, 3) in the main
  (whichever side was drawn: the spot search's fallback), the game took the place order, and no Probe ever set out ("no Probe on its way
  to it: the order was lost", 6 s later). Twice more at (20, 60), the third base; once refused at (4, 14).
  - The executor marks a spot only when the game refuses a build there twice (`bad_spots`). A lost order marked
    nothing, so the same tile was chosen each time.
- **The trunk asked again every 30 s, whatever happened** (16 asks, 8:01-19:30). Its "started" fate fires when the
  building is placed (counted as the pros' items are), and the count fell back when the reservation was released.
  Nothing told the trunk that its asks kept failing.

### 11.2 The fix: option `trunkretry` (0 games; tests/test_trunk_retry.py)

- **Opt-in and race-agnostic.** gt1dev's trunk (TvZ) stays as it was; gt1, gz1, gp1 and parity unchanged.
- **The trunk's backoff** (gary/agent/trunk.py `RETRY_WAITS`, `RETRY_ASKS`):
  - an item asked again with no more of it than at its last ask is a failed ask;
  - the wait before the next ask grows with the failed asks in a row: 30, 30, 60, 120 s;
  - the 5th ask in a row with none kept isn't made: the item is paused for the game, left to the build model. So an
    item is asked at most 4 times in a row without starting;
  - one kept resets the count;
  - records: a trunk `fate` "asked again" (its try, the wait before the next, and whether the last ask never started
    or started and was then lost), and "paused".
- **Its buildings kept off failed spots** (gary/agent/executor.py `avoid_types`, `AVOID_FOR` 150 s, `AVOID_TILES` 5):
  - for the goals directives' buildings only (PvZ: the Robotics Facility, the Observatory);
  - a spot where one was refused, its order was lost or its worker died: no spot of theirs within 5 tiles of it for
    150 s (the spot search moves on, to another base if the base has nothing else);
  - a base's side where its worker was lost on the way: not drawn for 150 s, the main's front instead;
  - records: an order "avoided", with why.
- **Coach Q5** words the asks again, the pause and the avoided spots.

### 11.3 The criteria, written before the games

**The rounds** (`--gg 0`, against gz1dev):
- **Backrooms 4008 again, 1 game:** RB328a `gp1dev+trunk+trunkgoals+trunkretry` against `gz1dev`, Backrooms, seed
  4008, 20 minutes.
- **RD328g (goals), 16 games:** `gp1dev+trunk+trunkgoals+trunkretry` against `gz1dev+told23` (lurker first), the 8
  ladder maps × seeds 4004-4005, 15 minutes.
- **RD328o (observe), 16 games:** `gp1dev+trunk` against the same, the same maps and seeds.

**The bars** (lurker games: pairs where both arms' Zerg researched Lurker Aspect; eval/directive_drills.py):
1. **An Observer by 12:00:** goals at least 20 points above observe, and at least 75%.
2. **The first Observer after Lurker Aspect:** goals' median at or under 193 s (the pros' upper quartile) and earlier
   than observe's.
3. **Goal health, every RD328g game:** no item asked as a goal more than 4 times in a row without starting (no loop);
   Probes at 10:00 within 4 of observe's and the bank within 300 (the paired medians).
4. **Backrooms 4008:** no loop: the Robotics Facility asked at most 4 times in a row without starting, or built at a
   spot away from the failed ones. What happened is written here.
- **Reported, not judged:** starts and their items within 240 s; asks again, pauses and avoided spots; the read's
  firing in each arm.
- **Promotion:** only if 1-4 all hold, `+trunk+trunkgoals+trunkretry` (no `fairask`) folds into gp1dev as gp0.40dev.
  If any fails, gp1dev stays as it is.

### 11.4 The results (33 games; eval/directive_drills.py, runs/ceiling/drills_RD328g_RD328o.json)

All three rounds played as written (RD328g, RD328o: 16 games each; RB328a: 1).
- **Nearly RD326's games again:** the same seeds and, where the retry never engaged, the same code paths. All 16
  observe games and 14 of the 16 goals games have RD326's timings (the Zerg's Lurker Aspect, the first Observer, the
  start); the retry acted in 4 goals games.
- **Lurker games:** 11 of 16 pairs had Lurker Aspect in both arms.

| Bar (as written) | Goals (RD328g) | Observe (RD328o) | Met |
|---|---|---|---|
| 1. An Observer by 12:00 (≥ observe + 20 points, ≥ 75%) | **91%** (10 of 11) | 64% (7 of 11) | yes (+27 points) |
| 2. First Observer after Lurker Aspect, median (an earlier Observer negative, as §9.3) | **101 s** | 217 s | yes (≤ 193 s, earlier) |
| 3. No item asked more than 4 times in a row without starting | most in a row 2; 0 games over 4 | — | yes |
| 3. Probes / bank at 10:00, goals minus observe (paired median) | +0 / +0 | — | yes |
| 4. Backrooms 4008: no loop | Robotics Facility asked 4 times in a row, then paused (RG327a: 16) | — | yes |

- **Bar 2's two readings:** counting only Observers made after Lurker Aspect, the medians are 254 s and 277 s (4 and 2
  were made before it). The bar keeps §9.3's signed measure, which RD326's 101 s against 217 s used.
- **Reported:**
  - 9 starts; 7 had all three items within 240 s.
  - Two items asked twice: Attitude's Observer and Octagon's Robotics Facility; each was a retry, then built.
  - 3 failed spots avoided (Backrooms, Fighting Spirit, Octagon); no pause in the drills.
  - The read is on in 5 of 11 lurker games in both arms, as before (scouting, §8.1).
  - Reads: 473 at level 0, 6 at level 2 (the sparse Observatory cell, §9.3).

**Backrooms 4008 again (RB328a; runs/t28/coach_spot.txt):**
- `PREP_VS_DEN` started at 8:01, as in RG327a.
- Its Probe was lost twice on the way to the natural (8:26 front, 9:15 minerals). Each time, that side was avoided
  and the next ask came after 30 s, then 60 s.
- At 10:42 the main tile (15, 3) was refused, and the next spot kept clear of it. At 11:58 the order at (15, 15) was
  lost (no Probe set out). Both spots were avoided.
- At 13:14, after 4 asks in a row with none kept, the item was paused and left to the build model.
- The Robotics Facility was never built in this game: the build model didn't choose it either. The loop is gone (4
  asks, not 16), but this map's failures (two Probes killed, two main spots refused or lost) are executor problems.
  The trunk now stops asking instead of looping.

**Coach** (runs/t28/coach_spot.txt):
- RD328g Octagon at 9:40, Q5: "the trunk asked for its Robotics Facility again, try 2 (its last one was placed or
  ordered, then never built); the next try waits 30 s".
- RB328a at 13:15, Q5: "the trunk stopped asking for its Robotics Facility (the anti-Hydralisk-Den read) after 4 asks
  in a row with none kept ...; it is left to Gary's build model", and the spots avoided with why.
- Q2 and Q3 as in §10.4. All faithful to the records.
- An older wording slip, not this change's: Q5's supply-block answer says "No depot decided" in a Protoss game (the
  race's supply building should be named).

### 11.5 Verdict: promoted, gp0.40dev

- **Bars 1-4 all hold.** `+trunk+trunkgoals+trunkretry` (no `fairask`) is folded into gp1dev as **gp0.40dev**.
- **Unchanged:** gt1, gz1, gp1, gt1dev, gz1dev and parity (tests/fixtures/parity.json).
- **gp1dev's own trunk now has goals.** `gp1dev+trunk` is no longer the observe arm. A rerun of the drills' observe arm
  needs an explicit observe mode.
- **Caveats:**
  - The drills are 11 lurker pairs; one game moves a share 9 points.
  - The 48-game guardrail (§10.4) ran without `trunkretry`. The retry acts only after a failed ask, so the
    guardrail's games differ only where an item failed.
  - Unforced gz1dev rarely goes Den tech (4 of 48), so most of gp0.40dev's games never start the directive.
- **Open, not done here:**
  - The executor's lost place orders at some main tiles (Backrooms 4008: no Probe ever set out);
  - the commit question's timing (§10.3);
  - Coach Q5's supply-building wording.
- **The gate** (0 league games): every unit test (tests/test_trunk_retry.py new; test_macro_rules.py's stand-in macro
  given `trunk = None`, missing since the trunk's caps of 2026-11-28), smoke, Zerg smoke, pairs, live (strategy
  included), parity unchanged, and all 6 matchups for the default, dev (gp0.40dev), hands_b and hands_c builds.

## 12. After the live human game 6 (2026-12-05): gp0.41dev

A human Zerg against gp0.40dev through the live bridge (docs/PROGRESS.md has the full read). What it changed here:

- **PREP_VS_DEN never started:** the Lurkers came after 10:00, where the plan belief's samples end. Option `trunklate`
  (gary/agent/trunk.py LATE_SIGHT; a stop-gap, AGENTS.md "The late sighting"): after 10:00 the directive, not yet
  started, is scored once when Gary sees a Lurker, a Lurker Egg or a Hydralisk Den, the tech read as certain at the
  table's last minute; its `late_sighting` record is the score's parent (Coach Q2/Q3). Check round CK329q (gp1dev+told22
  against gz1dev+told26, 8 games): a late sighting in 6 games, one start (KnockOut 10:00, 73% of the pros in that
  cell); the other five at cells under the 50% bar, where the build model's own Observer came at 10:28-13:15.
- **The goals' money:** option `trunkhold` (gary/agent/macro.py): a goal short of money its income pays is kept up to
  90 s, one given up has its cost held from the dice for 30 s.
- **The lost buildings:** 20 of the game's 28 failed build spots had no power; the live bridge's placement check holds
  none. Option `livepower` checks a powered building's spot against Gary's finished Pylons, live only; headless
  nothing changes, so the drills above stand.
- **Corsairs:** option `canhit`: no fire or close in for a unit that can hit none of the enemy's units in the fight
  (the Corsairs had been told to fire on Hydralisks). The commit model's air group toward the Zerg's side is
  unchanged (overlord hunting, as the pros).
- gp1dev is **gp0.41dev**: `+trunk+trunkgoals+trunkretry+trunkhold+trunklate+canhit+livepower`. The Q5 supply wording
  (§11.4) is fixed: a Protoss's supply block names its Pylons.

### 12.1 The paired guardrail (2026-12-05, GP330a gp1dev against GP330b gp040dev, 64 games)

- 8 ladder maps × seeds 4004-4007, 20 minutes, gz1dev unforced (31 of 32 spire first). The bars are in docs/PROGRESS.md.
- **Held:** the paired score by supply −0.008 [−0.055, +0.039], the critic +0.053 [−0.000, +0.118]; no gap window
  worse; macro decisions, the bank and workers at 10:00 and 15:00, goal drops (0), asks in a row (at most 4, 2 paused);
  Zealots, Dragoons and Archons still fire; Corsairs fire or close in 9.1 times a game (14.9 before), Overlords
  included.
- **Failed: spire-first starts 9 of 31 (bar 10%; gp0.40dev 0).** Every one came from `trunklate`'s Hydralisk Den
  sighting after 10:00; 7 of the 9 Zergs never researched Lurker Aspect. Those games banked +332 [+19, +744] more at
  15:00 than their pairs. Recommended (the user's call): LATE_SIGHT for PvZ without the Den (a Lurker or a Lurker
  Egg only), then this guardrail again.

### 12.2 The Den trigger dropped: gp0.42dev, the guardrail again (2026-12-05, GP331a against GP330b, 32 games)

- `trunklate`'s PvZ trigger is now a Lurker or a Lurker Egg (gary/agent/trunk.py LATE_SIGHT); `canhit` no longer holds
  Medics (a Terran fix, inert here).
- Same maps and seeds, the same control round: supply −0.008 [−0.055, +0.039], the critic +0.030 [−0.036, +0.106]; no
  gap window worse; spire-first starts 2 of 31 (6%), both after the Zerg's Lurker Aspect (a Lurker Egg at 15:08, a
  Lurker at 17:48); bank at 15:00 1,053 against 906 (paired +160 [−121, +465]), workers even; goals dropped 0. All of
  §12.1's bars hold.
