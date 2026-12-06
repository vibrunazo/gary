# The strategic trunk's third race: ZvT, the Zerg (Step 1, 0 games; 2026-12-05)

The TvZ Terran trunk (docs/REFOCUS.md Phases 1-3, docs/DIRECTIVES.md, docs/PHASE3_AUDIT.md) and the PvZ Protoss one
(docs/PVZ_TRUNK.md) carried to the Zerg against the Terran, strictly offline:
- the detected-view data and the sighting states;
- the plan belief;
- the pros' conditional choices;
- the ceiling audit.

Nothing is wired into gz1dev or TRUNK. Every deployed and dev build and parity are unchanged.

## The rules, written before the numbers

**A candidate reaction becomes a branch** (eval/branch_discovery.py: the trunk's own table and take rule, in-sample, on
the modern games). All of these must hold:
- it is taken (the trunk would start it by 10:00) in **at least half** of the games whose enemy went the matching
  plan;
- it starts falsely in **at most 10%** of the games of the other plans;
- its P_pro at a high belief (0.8 or more) is above the low belief's (under 0.2) by **0.10 or more**, so it isn't base
  rate;
- the plan it answers has **25 games or more** (min_n).

At most the cleanest two go into train/pro_branch.py (measured, not wired).

**The ceiling audit's verdict** (eval/ceiling_audit.py `--matchup TvZ --race Z`, as docs/PHASE3_AUDIT.md wrote it for
TvZ_T):
- **A meaningful residual:** the ceiling beats the trunk's held-out log-loss by 0.02 nats or more (interval above 0)
  and its AUC by 0.03 or more.
- **Closed cleanly:** one or two known facts close half or more of the gap.
- **Discovery** only if the top three close less than half.

**The belief's guardrails** (Gate 1, as TvZ_T's and PvZ_P's V2): the tech part's Brier at 4:00, 6:00 and 8:00 at or
below the time-and-map floor's (the 90% interval of model - floor not above 0), and the ECE reported.

(Committed on its own before any discovery or audit number was read: 0a6afb8.)

## 1. The data (0 games)

- **The macro dataset with the detected view:** already there. All 2,426 modern TvZ games in the index carry
  `seen_detected` for both players (checked file by file), so nothing was rebuilt. (The taxonomy has 2,675 modern
  TvZ build orders; 2,426 of them are in the macro index with a Terran plan label.)
- **The Zerg's sight radii** (gary/policy/sightings.py SIGHT) checked against Brood War's unit table (units.dat):
  - the Zerg units and the Hatchery, Lair, Hive, Spore and Sunken were right;
  - 15 entries were wrong and are fixed: the tech buildings (Nydus Canal, Hydralisk Den, Defiler Mound, Greater Spire,
    Queen's Nest, Evolution Chamber, Ultralisk Cavern, Spire, Spawning Pool) 8, not the default 9; a Creep Colony 10;
    an Extractor 7; a Broodling and an Infested Terran 5, not the default 7; a Cocoon 4.
  - The Terran's gaps are left as they are, so TvZ_T V2 stays identical: 16 buildings fall to the default 9 where the
    game's is 8 or 10 (Comsat, Silo, Depot, Refinery, Barracks, Academy, Factory, Starport, Control Tower, Science
    Facility, Covert Ops, Physics Lab, Machine Shop, Engineering Bay, Armory, Bunker), and a Scarab is 7 against 5. A
    follow-up, with a TvZ_T refit.
  - **Why the other states can't move:** SIGHT sizes only the player's own eyes. Checked anyway: 150 games each of
    PvZ_P and TvZ_T rebuilt with the new table give 2,363 and 2,367 samples, 0 different from the stored states.
- **The sighting states:** `python -m ingest.sighting_dataset --race Z --matchup TvZ --era modern`, 2,424 of 2,426
  games (2 ended before the first sample), 37,694 samples (data/interim/sightings/TvZ_Z.npz, not in git).
- **The trainer for a Terran enemy** (train/plan_belief.py): the Terran's plans are one part ("standard bio", no
  commas), so `parts()` reads a plan without commas as its own tech; the "tech seen" check uses the Terran's Factory or
  Starport (`TECH_BUILDINGS_BY`). The Zerg plans' behaviour is unchanged. jobs_for renumbers the ids 1-4 to 0-3.

**The Zerg pros' scouting cover** (the sighting states; the Terran pros of the same games in brackets):

| | 4:00 | 6:00 | 8:00 |
|---|---|---|---|
| Main known | 30% (76%) | 46% (87%) | 86% (91%) |
| Main looked at within 60 s | 24% | 33% | 50% |
| Natural ever looked at | 28% | 44% | 85% |
| The plan's tech (Factory or Starport) seen | 8% | 14% | 39% |

- The low "main known" is real, not a bug. On the 2-player maps it is 100%. On the 4-player maps (KnockOut,
  Backrooms, Octagon, Radeon, Attitude) it is 23-29% at 4:00, where the Terran's is 72-80%.
- One game re-played and checked by hand: the Zerg's Overlords stopped 30 or more tiles from the other starts. The
  Zerg pros find the main later, by their army and their Mutalisks.

**The Terran's plans** (taxonomy v2 TvZ_T, the 2,675 modern games; in brackets, the 2,423 with a belief):

| Plan | Share |
|---|---|
| standard bio | 63.7% (1,554) |
| Factory and vultures | 21.9% (524) |
| Factory and Starport | 13.4% (325) |
| two-Barracks marines | 0.9% (20) |

## 2. The plan belief (TvZ_Z V2: the detected view and the sighting states; cross-fitted)

`python -m train.plan_belief --race Z --matchup TvZ --view detected --sightings --oof --save`
(runs/plan_belief/TvZ_Z_V2detsight_20261205: model.pkl, oof.npz, report.json; not pinned).

**Gate 1's guardrails** (held-out modern samples; a Terran's plan is one part, so the tech part is the joint):

| | Model Brier | Floor (time and map) | Model - floor (90% interval) | ECE model / floor |
|---|---|---|---|---|
| 4:00 | 0.339 | 0.524 | -0.185 [-0.198, -0.173] | 0.013 / 0.016 |
| 6:00 | 0.095 | 0.522 | -0.427 [-0.443, -0.410] | 0.013 / 0.014 |
| 8:00 | 0.037 | 0.515 | -0.478 [-0.493, -0.460] | 0.008 / 0.017 |

- **It passes**, far under the floor at every minute and calibrated.
- **The Terran's plan shows in its army,** which walks the map, not in its main. Seen by 6:00 (the detected view, 600
  sampled games):

  | Enemy plan | Marine | Medic | Vulture | Wraith |
  |---|---|---|---|---|
  | standard bio | 99% | 77% | 3% | 1% |
  | Factory and vultures | 90% | 0% | 78% | 0% |
  | Factory and Starport | 79% | 0% | 97% | 92% |

  The Zerg's own tech, in PvZ and TvZ_T, sits in its main. That is why those beliefs were weak early and this one is
  not.

**Unlooked and looked** (Gate 1's split, gary/policy/plan_belief.py is_looked; mean P / the plan's rate):

| | n | standard bio | Factory and vultures | Factory and Starport | Top-1 right |
|---|---|---|---|---|---|
| 4:00 unlooked | 2,232 | 0.697 / 0.691 | 0.198 / 0.198 | 0.101 / 0.102 | 78% |
| 6:00 unlooked | 2,022 | 0.740 / 0.734 | 0.178 / 0.182 | 0.081 / 0.078 | 95% |
| 8:00 unlooked | 1,360 | 0.838 / 0.835 | 0.098 / 0.099 | 0.063 / 0.061 | 98% |
| 4:00 looked | 188 | 0.053 / 0.048 | 0.419 / 0.431 | 0.527 / 0.516 | 63% |
| 8:00 looked | 878 | 0.354 / 0.359 | 0.414 / 0.409 | 0.232 / 0.232 | 97% |

- **Unlooked, the belief is not at the base rate,** unlike PvZ_P's and TvZ_T's, and it shouldn't be. The plan is read
  from the army in the field. "Looked" here mostly means a Factory or Starport was seen, which is to say mech.
- It is calibrated in both splits: the mean odds match the rates within 0.01.
- **For Step 2:** the looked/unlooked field of a TvZ_Z table splits by plan more than by scouting.

## 3. Scouting: when the Zerg sees the Terran's tech (0 games; eval/tech_sighting.py)

Seen (the detected view) by the minute, given it stood: the pros' 2,426 modern games against gz1dev's 64 games in
GT330b and GT331a (against gt1dev, the newest on disk).

| Tech | Pros by 6:00 / 7:00 / 8:00 | Pros' median delay | gz1dev by 6:00 / 7:00 / 8:00 | gz1dev's delay |
|---|---|---|---|---|
| Factory | 30% / 36% / 42% | 157 s | 22% / 38% / 39% | 118 s |
| Starport | 16% / 35% / 30% | 132 s | 11% / 46% / 40% | 66 s |
| Armory | 6% / 27% / 33% | 140 s | 0% / 17% / 24% | 66 s |
| Academy | 8% / 27% / 34% | 175 s | 8% / 28% / 46% | 190 s |
| Engineering Bay | 10% / 35% / 45% | 152 s | 4% / 31% / 58% | 199 s |
| Command Center #2 (upper bound) | 70% / 87% / 90% | 70 s | 81% / 96% / 95% | 16 s |
| Vulture | 92% / 97% / 97% | 39 s | 100% / 100% / 100% (14 games) | 65 s |
| Wraith | 10% / 74% / 82% | 47 s | 0% / 29% / 88% | 63 s |

"Command Center #2" is an upper bound: the arrays keep counts, not positions, so the first CC sight after the second
stood may be the main's.

**By which unit** (the Zerg's own unit nearest the tech at its first sight; the pros' 300 re-played games, gz1dev's 64):

| Tech | The pros (n) | gz1dev (n) |
|---|---|---|
| Factory | Mutalisk 46%, none in range 39%, Zergling 7% (181) | Mutalisk 55%, none in range 45% (38) |
| Starport | none in range 52%, Mutalisk 33%, Zergling 8% (115) | none in range 75%, Mutalisk 25% (32) |
| Academy | Mutalisk 64%, none in range 25%, Zergling 8% (118) | Mutalisk 77%, none 13%, Overlord 10% (30) |
| Engineering Bay | Mutalisk 46%, none in range 42%, Zergling 5% (167) | Mutalisk 56%, none in range 44% (36) |
| Vulture | Overlord 36%, Zergling 27%, none in range 16% (121) | Overlord 100% (14) |
| Wraith | Mutalisk 46%, none in range 28%, Overlord 16% (85) | none in range 43%, Overlord 36%, Hydralisk 14% (14) |

- **gz1dev scouts about as the pros do,** unlike gp1dev in PvZ. Both see the Terran's buildings mostly with
  Mutalisks after 6:00, and its units in the field.
- The pros' Zerglings show up in 5-27% of first sights; gz1dev's in none.
- "None in range" is high in both. This is the method's limit: big buildings, one look a second and fast flyers.

## 4. The pros' conditional choices: what is an answer, what is base rate (eval/branch_discovery.py; in-sample)

Ordered within 150 s of the enemy's tech building's start (its build order):

| After the... | Spire | Hydralisk Den | Lurker Aspect | Scourge | Evolution Chamber | Spore | Sunken | 3rd Hatchery |
|---|---|---|---|---|---|---|---|---|
| Academy (standard bio, 1,552) | 93% | 15% | 8% | 6% | 11% | 0.1% | 54% | 82% |
| Factory (Factory and vultures, 524) | 90% | 20% | 4% | 8% | 9% | 0% | 85% | 80% |
| Starport (Factory and Starport, 325) | 70% | 46% | 3% | 46% | 18% | 6.5% | 88% | 63% |

The candidates against the bars (taken ≥ 50% of the plan's games, false starts ≤ 10%, P_pro at a belief ≥ 0.8 over
< 0.2 by ≥ 0.10, ≥ 25 games):

| Candidate | Against | Taken | False starts (by plan) | P_pro ≥ 0.8 / < 0.2 | Had by 10:00, plan / others | Verdict |
|---|---|---|---|---|---|---|
| Hydralisk Den, Hydralisk | standard bio | 90% | 4.0% | 0.447 / 0.443 | 67% / 60-62% | base rate |
| Hydralisk Den, Hydralisk | mech (merged) | 0% | — | 0.443 / 0.444 | 61% / 67% | not an answer to mech |
| **Hydralisk Den, Lurker Aspect** | **standard bio** | **95%** | **9.2%** (F+V 9.9%, F+S 6.2%) | **0.402 / 0.323 (+0.079)** | **70% / 40-44%** | **fails the 0.10 contrast only** |
| Spire, Mutalisk | any | 21-100% | 3-94% | 0.49-0.83 / 0.70-0.83 | 77-94% in every main plan | base rate |
| Spire, Scourge | Factory and Starport | 85% | 13.1% (F+V 41%) | 0.449 / 0.387 | 70% / 27-62% | fails |
| **Spire, Scourge** | **mech: either Factory plan (merged, exploratory)** | **68% of 849** | **2.6%** (bio 2.4%) | **0.456 / 0.310 (+0.146)** | **65% / 27%** | **passes the numbers; the merged plan wasn't in the rule** |
| Evolution Chamber, Spore | Factory and Starport | 0% (never above the 0.5 bar) | 0% | 0.238 / 0.161 | 19.4% / ≤ 1% | belief-moved but rare: the table can't take it |
| Creep Colony, Sunken | Factory and Starport | 70% | 24.5% (F+V 53%) | 0.306 / 0.485 | 92% / 76-95% | base rate |
| Third Hatchery | any | 1-27% | 0-6% | — | 84-95% | base rate |
| Sunken | two-Barracks marines | — | — | — | — | 20 games: under min_n |

- **Spires, Mutalisks, Sunkens and a third Hatchery are base rate** against every Terran plan.
- **The belief-moved reactions:**
  - Lurker Aspect against bio (lurkers had by 10:00 in 70% of bio games, 40-44% of mech games). It is just under
    the contrast bar.
  - Scourge against mech. It passes every number, but only on the two Factory plans merged.
  - Spores against Wraiths: 19% of Factory-and-Starport games, against 1% of the others. Too rare for a table to
    take.
- **Hydralisks don't answer mech.** The pros' Den is the same in every plan.

Two branches went into train/pro_branch.py's `BRANCHES_BY[("TvZ", "Z")]`, measured offline and **not wired**:
- `PREP_VS_MECH`: the Spire, then Scourge, against "Factory and vultures+Factory and Starport" (exploratory, merged);
- `PREP_VS_BIO`: the Hydralisk Den, then Lurker Aspect, against standard bio (the rule's own plan; under the
  contrast bar).

Their tables are runs/selector/TvZ_Z_PREP_VS_MECH_20261205.json (31,096 moments) and
TvZ_Z_PREP_VS_BIO_20261205.json (30,057), not pinned.

The helpers' changes:
- the Zerg's units read from the raw "Unit Morph" commands (first_trains);
- an item "<name> #k" for the k-th of a name (the third Hatchery).

**The other matchups' tables are unchanged:** rebuilt with the new code, TvZ_T `PREP_VS_LURKER` (367 cells, identical
to a rebuild at the previous commit's code), `PREP_VS_MUTA` (162 cells, identical to the pinned table) and PvZ_P
`PREP_VS_DEN` (110 cells, identical to the pinned table) are cell for cell the same.

Not from this change: the pinned lurker table of 2026-11-24 has 36,267 moments where any rebuild today has 36,141.
Its inputs changed after it was pinned; the pinned file itself is untouched.

## 5. The ceiling audit (eval/ceiling_audit.py --matchup TvZ --race Z; cross-fitted on the belief's folds)

2,423 games, 36,991 moments (runs/ceiling/TvZ_Z_20261205/report.json).

| Branch | Moments (rate) | Trunk: log-loss / Brier / AUC | Trunk + own style | Ceiling | Ceiling - trunk (90% interval), AUC |
|---|---|---|---|---|---|
| `PREP_VS_MECH` | 31,096 (0.41) | 0.497 / 0.163 / 0.825 | 0.443 / 0.143 / 0.866 | 0.332 / 0.103 / 0.927 | 0.165 [0.157, 0.173], +0.101 |
| `PREP_VS_BIO` | 30,057 (0.33) | 0.545 / 0.182 / 0.739 | 0.525 / 0.173 / 0.765 | 0.403 / 0.129 / 0.879 | 0.142 [0.135, 0.149], +0.140 |

**The residual** (depth-3 trees on the named facts):

| Branch | Tree's held-out R² | Top facts | Trunk + top 1 / 2 / 3 close |
|---|---|---|---|
| `PREP_VS_MECH` | 0.53 | own style 0.49, time 0.24, own Lairs 0.11, own gas 0.08 | 46% / **55%** / 57% |
| `PREP_VS_BIO` | 0.50 | own style 0.40, own Drones 0.27, own Evolution Chambers 0.17, own Lairs 0.08 | 23% / **53%** / 66% |

**By the rule written first:**
- Both residuals are meaningful: 0.14-0.17 nats, AUC +0.10 to +0.14, intervals far above 0.
- **Both are closed cleanly by two facts:**
  - `PREP_VS_MECH`: own style and time, 55%;
  - `PREP_VS_BIO`: own style and own Drones, 53%.
- No discovery loop.
- As in TvZ_T and PvZ_P, the gap is the player's own state. Here the Zerg's opening style weighs most: own style
  alone closes 46% of `PREP_VS_MECH`'s gap. The trunk's own-style table already gains 0.054 / 0.020 nats held out.

**The outcome** (P(won) at 4-10 minutes):
- The symbolic state reaches AUC 0.55-0.57; the full state 0.58 at 4:00 to 0.73 at 10:00.
- Its top facts: enemy Marines seen, the natural's cover, own supply. The top three close 44%.

## 6. gz1dev's stop-gaps (read-only audit)

gz1dev (gz0.32dev) has no plan read at all:
- no answers module;
- no belief;
- no scans (the Zerg has none);
- no directive.

Its macro model sees the enemy's seen counts (`look_seen`, `eggs_seen`) and draws with the dice. Against the
Terran's plan, the scripted parts it runs are:

| Stop-gap (AGENTS.md) | In gz1dev | What a Zerg trunk would do |
|---|---|---|
| Gary-Z's alarm (build "alarm", "older rules") | on: sunkens at the natural while out-weighed before 12:00 | nothing; rush defense, and the sunken candidate is base rate |
| The first producer by a time (`rax_by`, the Pool by 2:45) | on, the opening only | nothing |
| Odds summed into a decision (`odds_mass`, `hatch_mass`) | on (decoders) | nothing; the trunk's goals sit over them |
| Gary-Z's army rules (posts, raid) and the Zerg roles' retreat | on | nothing (army and fight layers) |
| The pros' caps, the bank escape, the pros' decision history | off (`caps` False, no bank escape, `ownhist`) | — |

- **A Zerg trunk replaces no stop-gap.** gz1dev has no answers.py counterpart.
- **What it would add:** plan-conditioned goals that gz1dev lacks, Scourge against mech and Lurkers against bio, over
  the macro model's dice. gz1dev already scouts like the pros (§3), so the belief would read its games as it reads
  theirs.

## 7. Step 2 proposal (for the user's call)

1. **Read gz1dev's own games offline first (0 games).**
   - Score the TvZ_Z belief (`train.plan_belief --gary`) on GT330b and GT331a: gt1dev's plans as gz1dev saw them.
   - Measure gz1dev's Scourge and Lurker Aspect by plan against the pros' (65% / 27% Scourge, 70% / 40-44%
     Lurkers).
   - The gap decides whether a directive is worth wiring.
2. **The own-style field before any wiring** (eval/table_fields.py on the audit's folds and gz1dev's games). Own
   style closes half of `PREP_VS_MECH`'s gap. TvZ_T found that the style field suppresses directives on Gary's
   slower games, so check that on gz1dev's games.
3. **`PREP_VS_MECH` in observe mode** in an opt-in `gz1dev+trunk` build (the belief and the table pinned), as PvZ's
   Step 2a. Goals only after its pipe check and told-mech drills.
4. **`PREP_VS_BIO` stays measured only** until its contrast clears 0.10. The candidate fields are the minute or own
   style.
5. **Spores against Wraiths are too rare for a table** (19% of Factory-and-Starport games). If live games show the
   need, a Wraith sighting could score it, as `trunklate` does for Lurkers.
6. **Follow-ups:**
   - the Terran building sight radii, with a TvZ_T refit;
   - the looked/unlooked field means "mech seen" for the Zerg (§2), so a TvZ_Z table may want an army-sighting
     field instead.

## 8. Step 2a (2026-12-06; 0 league games)

**The adoption rule for own style (v2a) in `PREP_VS_MECH`, written before its numbers.** Own style goes into the
pinned `PREP_VS_MECH` table only if all of these hold:
- **Held out** (the belief's game-level folds, as eval/ceiling_audit.py): it improves log-loss, i.e. the 90% interval
  of v1 - v2a is above 0;
- **Bio false starts** stay at 10% or under: the share of standard-bio games where the trunk takes the branch by
  10:00, held out;
- **No suppression or delay on gz1dev's own games** (GT330b and GT331a; its belief computed offline with the pinned
  model, its style from the game's chat) against the Terran's Factory plans: v2a takes the branch in no fewer of those
  games than v1, with a median first take no later than v1's;
- **Not one style's artefact:** held out, for every Zerg style with 25 or more Factory-plan games, v2a's take in those
  games is no more than 10 points below v1's.

Otherwise `PREP_VS_MECH` is pinned on v1. `PREP_VS_BIO` stays measured only: its contrast missed the 0.10 bar.

### 8.1 gz1dev's games read offline (GT330b + GT331a; eval/style_field.py)

64 games of gz1dev against gt1dev. Their plans by the v2 taxonomy: standard bio 48, Factory and Starport 14, Factory and
vultures 2. gz1dev's styles: 1 ×32, 0 ×16, 6 ×16.

- **The plan model scores Gary's own games.** Gary's games give each game's belief, its sightings computed by the trunk,
  and the pinned TvZ_Z V2 model. The Terran's plan comes from the v2 taxonomy: the TvZ_T tech clusters' 15
  neighbours, `taxonomy/label_all.py terran_style`, not the rule's names.

  | | Brier | Top-1 | Mean P / true rate |
  |---|---|---|---|
  | 4:00 | 0.419 | 72% | bio 0.56 / 0.75, F&V 0.32 / 0.03, F&S 0.12 / 0.22 |
  | 6:00 | 0.179 | 91% | bio 0.71 / 0.75, F&V 0.15 / 0.03, F&S 0.14 / 0.22 |
  | 8:00 | 0.024 | 97% | bio 0.77 / 0.75, F&V 0.04 / 0.03, F&S 0.20 / 0.22 |

  The pros held out: 0.339 / 0.095 / 0.037. At 4:00 the model is less accurate on gz1dev than on the pros, and it
  over-reads "Factory and vultures": a Factory alone is both plans' first sight. By 8:00 it is as good as on the pros.
- **What gz1dev builds by 10:00, by the Terran's plan, against the pros:**

  | Plan | Spire | Scourge | Hydralisk Den | Lurker Aspect | Evolution Chamber | Spore Colony |
  |---|---|---|---|---|---|---|
  | F&S, gz1dev (14) | 43% | 7% | 100% | 100% | 64% | 50% |
  | F&S, pros (325) | 86% | 61% | 69% | 40% | 58% | 19% |
  | F&V, gz1dev (2) | 0% | 0% | 100% | 100% | 100% | 0% |
  | F&V, pros (524) | 97% | 58% | 76% | 44% | 69% | 1% |
  | bio, gz1dev (48) | 83% | 17% | 69% | 23% | 54% | 17% |
  | bio, pros (1554) | 96% | 10% | 78% | 70% | 57% | 1% |

  - **The two gaps:** Scourge against Factory and Starport (7% against the pros' 61%), and Lurkers against bio (23%
    against 70%).
  - **The seed correlation:** gz1dev's mech games all fell on its lurker style 6. In league rounds gt1dev's and
    gz1dev's style rolls are seed-correlated: style 6 coincided with gt1dev's Factory and Starport games. So these
    64 games cannot separate "gz1dev answers mech badly" from "style 6 skips the Spire".

### 8.2 Own style: the verdict is v1 (the rule above)

| Bar | v1 | v2a | |
|---|---|---|---|
| Held-out log-loss | 0.4972 | 0.4433 | gain 0.054 [0.048, 0.060] ✓ |
| Bio false starts, held out | 2.4% | 5.3% | ≤ 10% ✓ |
| gz1dev's Factory-plan games (16) | 4 taken, F&S median 390 s | 16 taken, median 180 s | ✓ |
| Held-out take, style 0 (481 games) | 80.0% | 79.8% | ✓ |
| Held-out take, style 1 (155) | 72.9% | 80.6% | ✓ |
| Held-out take, style 2 (43) | 67.4% | 27.9% | ✗ (−39.5 points) |
| Held-out take, style 3 (75) | 64.0% | 16.0% | ✗ (−48.0 points) |
| Held-out take, style 10 (40) | 2.5% | 17.5% | ✓ |

- **The fourth bar fails, so `PREP_VS_MECH` is pinned on v1.**
- **v2a suppresses the read for two styles.** Under styles 2 and 3, mech games are taken far less often.
- **v2a's gain on gz1dev's games comes from the style, not the belief.**
  - With style 6 forced on every game, v2a takes 100% of the Factory games at 180 s, but also 75% of the bio games.
  - With style 0 or 1 forced, it takes 14% of Factory and Starport.
  - The style-6 cell is the style's base rate, not an answer to mech.
- **v1 on gz1dev's games:** it takes 4 of 14 Factory and Starport games (median 390 s) and 0 of 2 Factory and
  vultures. Its bio false starts are 8.3% (4 of 48).
- **`PREP_VS_BIO`** stays measured only.
- Command: `python -m eval.style_field --matchup TvZ --race Z --branch PREP_VS_MECH --oof
  runs/plan_belief/TvZ_Z_V2detsight_20261205/oof.npz --rounds GT330b GT331a`. Output:
  runs/ceiling/style_field_TvZ_Z_PREP_VS_MECH.json.

### 8.3 The opt-in wiring: `gz1dev+trunk` observes `PREP_VS_MECH`

- **The pins:**
  - the TvZ_Z V2 belief (runs/plan_belief/TvZ_Z_V2detsight_20261205/model.pkl);
  - the v1 table runs/selector/TvZ_Z_PREP_VS_MECH_pinned_20261206.json, from `train.pro_branch --pin`.
  - Both sit under "TvZ_Z" in `manifests.TRUNK_ZVT`, not in `TRUNK` itself. `trunk_for(m)` adds them to a Zerg
    build's trunk only.
  - Why: gt1dev's and gp1dev's manifests carry `TRUNK`. Adding the Zerg keys to `TRUNK` would have changed their
    hashes. With `trunk_for`, all six builds' manifest hashes are byte-identical before and after (gt1 235ebda44659,
    gz1 316ed2aef1fd, gp1 3f9473126857, gt1dev 92ffbdd7fd10, gz1dev 6624de35e229, gp1dev 19935be8c622), and
    tests/fixtures/parity.json is unchanged.
- **trunk.py:**
  - `DIRECTIVES[("Z","T")] = PREP_VS_MECH: Spire, then Scourge ×2`;
  - `MODES` is observe: re-scored and logged, no goals.
- **The Zerg's items, counted as train/pro_branch.py counts the pros'** (`Trunk._zerg_units`):
  - a unit in its egg, from the executor's own morph orders (a Scourge pair: 2);
  - a building morphing, from its order;
  - a Spire under a Greater Spire, and a Lair under a Hive;
  - a Hatchery is not counted twice;
  - an item once had stays had (a Scourge spent on its target).
- **Sightings:** the trunk's own, with no scans. `SightingState` comes from what the Zerg's units saw.
- **Coach:**
  - Q2/Q3 name the enemy's race (from the records, or the belief model's matchup): "the Terran main scouted",
    "What did you think the Terran was doing".
  - The anti-mech read and the Terran plans have words: "Factory play (vultures, or vultures and wraiths)".
  - Q2's seen-tech list is the Terran's buildings and units.
  - Coach's output with an enemy Zerg is unchanged.
- **Check games** (headless, 10 min, runs/t33/; gz1dev+trunk as Zerg against gt1dev, each with GARY_RUN_NOTE and
  GARY_RUN_SUCCESS):
  - **ZT_fs_4004** (gt1dev told style 3, Factory and Starport): every read was at backoff level 0 (15 of 15).
    - The belief went to Factory play by 4:01, with the main looked at.
    - The read was on at 4:31-5:31 (the pros 64% of 195 games) and off from 6:01, as the pros' rate falls after
      6:00.
    - Belief in Factory and Starport was 0.997 from 7:01.
    - The Spire was ordered at 4:07 (a=1 at the next read). The first Scourge was ordered at 6:52 and had from the
      next read (own_state_had).
  - **ZT_bio_4005** (gt1dev style 1, bio): the read stayed off all game (bio 0.86-0.998 from 5:01), 15 of 15 reads
    at level 0. The Spire was ordered at 4:25.
  - No errors in either log. Coach Q1-Q5 on the Zerg side read cleanly.
- **Tests:**
  - tests/test_zvt_trunk.py: the directive and its mode; the read observed on the merged tech; Zerg counting (egg
    Scourge, Greater Spire, Hive, ever-had, a morphing Spire); the pinned table read at level 0; the Zerg pins only
    in a Zerg trunk; Coach's Terran wording.
  - The full suite passes (runs/t33/gate.log): every unit test, smoke, Zerg smoke, pairs, live (incl.
    test_live_strategy), value, parity unchanged, and test_matchups in all 6 matchups for the default, dev and +trunk
    builds.

### 8.4 Step 2b proposal (for the user's call)

1. **Decorrelate the styles first.**
   - gz1dev's mech games in GT330b/GT331a were all its style 6, so its answer to mech is unmeasured.
   - In drills, give the two bots' style rolls independent seeds, or tell gt1dev's plan and roll gz1dev's style
     freely. Then measure Spire and Scourge by plan, by style.
2. **Then `PREP_VS_MECH` as goals** (`gz1dev+trunk+trunkgoals`):
   - on told-mech drills (gt1dev styles 2/3), paired with observe, as PvZ's Step 2b;
   - the bar: Scourge by 10:00 in Factory games up from 7% toward the pros' 61%, with no rise on bio.
3. **The Lurker gap against bio** (23% against the pros' 70%) is `PREP_VS_BIO`'s. Its contrast is still under 0.10:
   - a minute or army-sighting field may be worth a table check;
   - until then it stays measured only.
4. **Revisit own style when there are more games per style.** Styles 2 and 3 have 43 and 75 held-out Factory games.
   A shrunk style field (backoff to v1 under a minimum count per style) could keep the gain without the suppression.

### 8.5 Step 2b: `PREP_VS_MECH` as goals, the bars written before the drills (2026-12-06)

**The switch.** Option `trunkgoals` gives a Zerg build `PREP_VS_MECH` as the macro's goals: a Spire, then Scourge ×2,
started when the pinned v1 table takes it. Its PvZ part (`PREP_VS_DEN`) is unchanged. The six builds' manifest hashes
and tests/fixtures/parity.json are unchanged; gz1dev has no trunk.
- tests/test_zvt_trunk.py checks that the switch is Zerg-only.

**The styles, decorrelated.**
- In league rounds both bots roll their style with `random.Random(seed)`. Seed 4002 or 4005 gives gt1dev style 3
  (Factory and Starport) and gz1dev style 6 (lurker first): §8.1's correlation.
- The roll depends on the seed only, so every map of a round with the same seeds rolls the same Zerg style.
- In the drills gt1dev is told its plan (`told3` Factory and Starport, `told2` Factory and vultures, `told1` standard bio),
  so the Zerg's style is independent of the Terran's.
- With the runner's new `--map-seeds 1` (default 0, unchanged), each map gets its own seed. Seeds 4001-4016 roll
  gz1dev's styles 0 ×4, 1 ×4, 6 ×2, 3 ×2, and 2, 4, 5 and 8 once each.

**The rounds.** Headless, 12 minutes, `--gg 0`, `--maps ladder --map-seeds 1`, parallel 3. Each round runs a goals arm
(`gz1dev+trunk+trunkgoals`) and an observe arm (`gz1dev+trunk`) on the same maps and seeds:

| Round (goals / observe) | Terran | Seeds | Games |
|---|---|---|---|
| ZF337g / ZF337o | `gt1dev+told3` | 4001-4008 | 8 + 8 |
| ZV337g / ZV337o | `gt1dev+told2` | 4009-4016 | 8 + 8 |
| ZB337g / ZB337o (the bio guard) | `gt1dev+told1` | 4001-4016 (2 seeds a map) | 16 + 16 |

64 games in all, read by eval/zvt_drills.py.

**Definitions:**
- A pair counts as **mech**, **Factory and Starport** or **bio** when the Terran's plan has that label in both arms. The
  label comes from the v2 taxonomy (`terran_style`) on the replay's commands, not from the told style.
- **Spire / Scourge by 10:00:** the first Spire placed and the first Scourge morphed, from the replay's commands, as the
  pros' are counted. The pros' rates by 10:00 (§8.1):

  | Terran's plan | Spire | Scourge |
  |---|---|---|
  | Factory and Starport | 86% | 61% |
  | Factory and vultures | 97% | 58% |
  | bio | 96% | 10% |

**The bars (all must hold):**
1. **The lift.** On Factory-and-Starport pairs, Scourge by 10:00 rises at least 25 points over observe, and reaches at
   least 40% (gz1dev's baseline 7%, the pros' 61%). If there are fewer than 6 such pairs, the bar reads on all mech
   pairs (pros 58-61%). Spire by 10:00 on mech pairs stays no more than 1 game below observe's.
2. **No false rise on bio.** `PREP_VS_MECH` starts by 10:00 in at most 2 of the 16 bio goals games. Scourge by 10:00 on
   bio pairs is no more than 2 games (12.5 points) above observe's.
3. **The execution join (the goals arms, 32 games):**
   - eval/trunk_join.py's gate-3 share (each item asked, started within 120 s, the game running on) is 95% or more;
   - 0 silent drops;
   - no goal item asked more than 3 times in a game (a retry stall);
   - 0 broken gas holds: no item asked and not had for more than 90 s while the gas head keeps 0 workers on gas.
4. **No economy or supply regression.** Goals minus observe, the paired median:
   - bio: Drones at 8:00 and at 10:00 ≥ -2, supply used at 10:00 ≥ -4;
   - mech: Drones at 10:00 ≥ -4 (a Spire and Scourge cost about two Drones' worth).

**Reported, not judged:**
- Spire and Scourge by 10:00 and their median times, by gz1dev's style (the observe arms: the measurement §8.4 asked
  for);
- the read's starts and when;
- the backoff levels;
- the results.
- **Coach Q1-Q5** on at least 4 drill games (2 mech goals games with a start, 1 bio goals, 1 mech observe): plain
  Terran wording and the goal items joined to their orders.

**The size.** With 16 paired yes/no games, a two-sided 0.05 test at 80% power detects about 30 points. This is a drill
for a severalfold move (7% toward 40%+), not a close call. If bar 1 lands within 5 points of its line, a second 16
(seeds 4017-4032) is run before the verdict.

**The decision rule.** `PREP_VS_MECH` goals fold into gz1dev (gz0.33dev, `+trunk+trunkgoals`) only if bars 1-4 all
hold. Otherwise they stay opt-in (`gz1dev+trunk+trunkgoals`), with the failed bar and its cause written in §8.6.

## 9. The early Zerg economy audit (Task 37 Part A; 0 games; eval/zvt_opening.py, runs/ceiling/zvt_opening.json)

**The question.** In Steamhammer's B002, `gz1dev+trunk` went 0-8 with 6-13 Drones at 3:00 against Steamhammer's 11-16
SCVs; one game had an Extractor at 2:04 on 8 Drones and then minutes of "Drone needs money".

**The method.**
- Each replay is re-simulated to 5:00 in OpenBW and sampled every second, the same way for Gary's games and the pros'.
- Gary's games: B002's 8 ZvT games, read only, never trained on, plus gz1dev's 64 games against gt1dev (GT330b and
  GT331a).
- The pros: 215 TvZ Zergs, 20 per TvZ_Z plan style (0-10), from replays that play the same in OpenBW.
- A Drone inside an Extractor isn't seen, by either side's count.

**Drones** (medians):

| | 1:00 | 2:00 | 3:00 | 4:00 | 5:00 |
|---|---|---|---|---|---|
| Pros, all styles (215) | 9 | 11 | 11 | 13 | 17 |
| Pros, hatchery-first styles 0/1/4/6/8 | 9 | 11 | 12 | 14-15 | 16.5-21 |
| Pros, pool-first styles 2/3/5/7 | 9 | 10-11 | 9-11 | 11-13 | 12-18.5 |
| gz1dev against gt1dev (64) | 9 | 9 | 12 | 15 | 19 |
| `gz1dev+trunk` against Steamhammer (B002, 8) | 9 | 8 | 11 | 13 | 13 |

**The opening's firsts** (median time, and the Drones then):

| | 2nd Overlord | 2nd Hatchery | Spawning Pool | Extractor |
|---|---|---|---|---|
| Pros, all | 1:23 (9) | 1:55 (11) | 1:59 (10) | 2:25 (10) |
| Pros, style 0 | 1:23 (9) | 1:46 (11) | 2:05 (10) | 3:00 (11.5) |
| gz1dev against gt1dev | 1:24 (9) | 1:40 (9) | 2:00 (8) | 2:11 (8) |

To 3:00, against the pros' medians:
- seconds supply-blocked with a larva free: 33.5 against 33;
- larva-capped hatchery time: 0.1 against 0.0;
- seconds with a larva, 50 minerals and supply free and no egg started: 61 against 48 (hatchery-first pros 53);
- the mean bank at 1:00-3:00: 131 against 147.

**The causes, separated:**
1. **Not a worker gap at 3:00.** gz1dev's Drones at 3:00 match the pros' (12 against 11; B002 11). A Zerg has fewer
   workers than a Terran at 3:00 by race: each building costs a Drone. The 5:00 gap is B002's alone (13, against 19 in
   gz1dev's own games).
2. **Style rolls: 2 of B002's 8.**
   - k2 rolled style 7 and k5 style 2, both pool first. Each had 10 Drones at 3:00 (the pros of those styles 10.5-11).
   - Beyond the style, both took gas at 1:09-1:12 (the pros of those styles 2:21-3:00), with the second Overlord at
     1:57-2:00 (1:23-1:25) and the second Hatchery at 2:58-3:31 (2:18-2:31).
   - The other six rolled hatchery-first styles: 0 ×5 and 4.
3. **Input parity: not a cause.** tests/test_inputs.py (gt1dev and gz1dev, 107 moments) differs from the data by one
   item at most to 5:00: a Drone walking to its building counted as that building, #67's hand-off lag
   (runs/t37/probe_decided.py).
   - A separate fault for #67: at 6:30-8:30 play counts 5-7 Hatcheries against the replay's 3-4 (the "decided" and
     "own" inputs). Drones walked to Hatchery sites for more than a minute, with 4-7 fewer Drones counted. That is the
     mid-game, not the opening.
4. **Executor and larva: no starvation.**
   - No larva cap, and the same supply block as the pros. The macro's waits to 3:00 were "needs money" 55-92 s, "no
     larva" 14-42 s, "supply" 10-27 s, and a parked build's money 14-26 s.
   - About 13 s more than the pros with a larva and 50 minerals unused.
   - The build order is the macro model's own (decided "by dice" with the pros' odds; no executor stall):
     - the second Hatchery on 9 Drones (the pros 11);
     - the Pool on 8 (10);
     - the first Extractor on 8 Drones or fewer by 2:30 in 44 of 70 hatchery-first games (63%), against 7 of 100
       pros (7%).

     It costs about 2 Drones at 2:00, back by 3:00 against gt1dev.
5. **Early pressure: the 5:00 gap.** 3 of B002's 8 lost Drones to early pressure:
   - k3 (BunkerNatural): 19 lost by 5:00, none left;
   - k4 (BunkerNatural): 12 lost by 5:00. It had placed a Hatchery at 1:00 on 8 Drones, a Pool at 1:12 and an Extractor
     at 1:25 on 6;
   - k6 (BBS): 6 lost.

   In k3 the Terran was at the natural at 2:32, and Gary-Z's alarm came on at 5:13, with the Drones gone and "couldn't
   build Creep Colony".

   The other five games were lost at 10:38-14:47, not to the opening.

**The next fix, recommended (none made in Task 37; no stop-gap and no retraining):**
1. **ZvT early-pressure defense** (the 5:00 gap and 3 of B002's 8 games):
   - measure gz1dev's alarm and its Sunken against a Bunker at its natural or two-Barracks marines, on a told drill
     (gt1dev style 4, two-Barracks marines), from the records, before any change;
   - the alarm's start (2:40 after the Terran arrived) is the first thing to check.
2. **The early Extractor:** a 0-game teacher-forced read of the Zerg macro model's Extractor odds at the pros' own 8-Drone
   opening states, by style. If the model gives it there, the dataset's opening labels or inputs are the place to look;
   if not, the play state differs.
3. **#67's Hatchery transit** (the mid-game miscount above): the executor's walk to a Hatchery site, read from the
   records.

### 8.6 Step 2b's results (96 games; eval/zvt_drills.py, runs/ceiling/zvt_drills.json)

**Played as written in §8.5:** 64 games. The told plans held:
- `told3` was labelled Factory and Starport in 6 pairs, Factory and vultures in 1, and standard bio in 1;
- `told2` was Factory and vultures in all 8;
- `told1` was standard bio in all 16.

That makes 15 mech pairs, 6 of them Factory and Starport, and 16 bio pairs.

**A pipe defect, found by the drill's own join check.**
- In the first goals arms (ZF337g, ZV337g, ZB337g), the directive started 10 times. Each start asked only its Spire,
  never its Scourge.
- **The cause:** the trunk named a Zerg unit as a TRAIN. The Zerg executor morphs larva units (MORPH) and refused it
  ("not a decision Gary-Z carries out", runs/t37/probe_goal.py).
- Every Scourge in those games was the build model's own. A difference against observe came only from a Spire goal or
  a different dice roll, not from the directive.
- **The fix** (gary/agent/trunk.py, Zerg only; tests/test_zvt_trunk.py):
  - a Zerg's larva and unit morphs are asked as MORPH, and its building morphs as BMORPH;
  - a Zerg item that waits only for a larva stays the goal and waits, as the macro's own goals do.
- The other races' items and waits are unchanged, and so are gp1dev's play and hash. The observe arms never ask a goal,
  so they stand as played.
- **The goals arms, played again:** ZF337h, ZV337h and ZB337h, on the same maps, seeds and opponents (32 games). The
  bars below are read on them, unchanged.

| Bar (§8.5, as written) | Goals | Observe | Held |
|---|---|---|---|
| 1. Scourge by 10:00, Factory-and-Starport pairs (6): ≥ +25 points and ≥ 40% | **4 of 6 (67%)** | 2 of 6 (33%) | yes (+33) |
| 1. Spire by 10:00, mech pairs (15): no more than 1 game below | 12 of 15 (80%) | 11 of 15 (73%) | yes |
| 2. Starts by 10:00 in the 16 bio goals games: ≤ 2 | 2 | — | yes, at the line |
| 2. Scourge by 10:00, bio pairs: ≤ 2 games above | 3 of 16 | 1 of 16 | yes, at the line (+2) |
| 3. trunk_join gate 3: ≥ 95% | 16 of 16 (Scourge 10, Spire 6) | — | yes |
| 3. Silent drops / an item asked > 3 times / gas holds > 90 s | 0 / 0 (at most 2) / 0 | — | yes |
| 4. Bio: Drones at 8:00 and 10:00 ≥ -2, supply at 10:00 ≥ -4 (paired medians) | 0, 0, 0 | — | yes |
| 4. Mech: Drones at 10:00 ≥ -4 | 0 (supply at 10:00 in Factory-and-Starport pairs -1.8) | — | yes |

**Notes on the bars:**
- Bar 1 is 8 points over its line, so no second 16 was due (§8.5).
- Across all 15 mech pairs, Scourge by 10:00 was 10 against 6 (67% against 40%; the pros 58-61%).
- Where goals and observe differ, the Scourge was the trunk's own goal (the replay's first Scourge):
  - KnockOut, Factory and Starport: 6:30, against none;
  - Colorless Fate: 8:17, against 11:29;
  - the told2 KnockOut and Fighting Spirit: 5:38 and 7:52, against none.

**Reported, not judged:**
- **Starts.** The trunk started in 7 of the 15 mech pairs (median 5:31; the same moments in both arms until the start).
  - At 5:03-5:34 the cell was `belief=3|looked=0|a=1` (the pros 67% of 439 games).
  - At 6:04-6:34 it was `belief=1-2|looked=0|a=0` (81% of 669-1761).
  - Every start ended "completed" within 24-152 s.
  - **The 2 bio starts** (Backrooms, Octagon, at 6:04) were at `belief=1|looked=0|a=0|b=0`. That cell is the pros' base
    rate (81% of 1,761), above its low-belief contrast. The belief there was bio 52%, Factory and vultures 44%, and the
    Terran's Factory came at about 6:30.
- **Reads:** 876 at backoff level 0, 25 at level 1, 5 at level 2.
- **gz1dev's own Spire and Scourge by 10:00, by style** (the observe arms, styles decorrelated). The Scourge gap sits in
  the lurker and hydralisk styles (4, 5, 6, 8), with a late Spire or none; n is 1-4 a style.

  | Style | Mech games | Spire | Scourge | Bio games | Spire | Scourge |
  |---|---|---|---|---|---|---|
  | 0 | 4 | 100% | 75% | 4 | 75% | 0% |
  | 1 | 4 | 75% | 50% | 4 | 100% | 0% |
  | 3 | 2 | 100% | 50% | 2 | 100% | 50% |
  | 6 | 2 | 50% | 0% | 2 | 0% | 0% |
  | 2, 4, 5, 8 | 1 each | 2 of 4 (2, 8) | 1 of 4 (2) | 1 each | 2 of 4 | 0 of 4 |

- **Coach Q1-Q5** on 4 games (runs/t37/coach_*.txt):
  - **ZF337h KnockOut, Q3 at 6:00:** "6:29: Scourge, chosen by the anti-mech read (67% of 439 pro games in that spot did
    it) ... then started", with its chain to the 5:01 belief ("Factory play (vultures, or vultures and wraiths) rated
    80%-100% likely, the Terran main not scouted, Spire built").
  - **ZV337h Fighting Spirit** and **ZB337h Backrooms:** the same at 7:50 and 7:29. The bio game names the read's
    20%-50% belief honestly.
  - **ZF337o KnockOut** (observe): the read "watched only, the build model's own".
  - The words are all Terran's. One slip was fixed: "a Engineering Bay" now reads "an".
  - eval/trunk_join.py now reports a ZvT start against the Terran's Factory, no longer against a Zerg's Lurker Aspect.

**Verdict: every bar of §8.5 held, so `PREP_VS_MECH` goals fold into gz1dev (gz0.33dev, `+trunk+trunkgoals`).**
- gt1, gz1, gp1, gt1dev and gp1dev, and tests/fixtures/parity.json, are unchanged.
- **The caveats, as measured:**
  - 6 Factory-and-Starport pairs;
  - the bio bars at their lines (2 false starts, each a Scourge pair at about 7:30);
  - starts in only 7 of 15 mech pairs. The belief rarely sees the Terran main (looked=0 in every start), the scouting
    limit of §8.1.
- **Next:**
  - the scouting that would let more mech games start;
  - `PREP_VS_BIO` as measured (§8.4 point 3);
  - B003's ZvT lane when the user calls for one.
