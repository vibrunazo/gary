# Phase 2's mid-game directives and the early G4 check (design 2026-11-28; results to §15, 2026-11-29)

docs/REFOCUS.md §4.3 leaves two Phase 2 items besides the intent layer:
- the mid-game directives, `PREP_VS_MUTA` and `PREP_VS_LURKER`'s turret cut, so `gary/agent/answers.py` can retire
  and Coach Q3 is explained by the trunk;
- one early G4 test.

This file has the 0-game counts and the design for both. Nothing is built yet; each step waits for the user's call.

## 1. What answers.py still does (gt1 and gt1dev both: `answers: True`, `mutas: True`)

`noanswers` is an option, not in gt1dev. It was on only in Phase 1's rounds (`+scansample+noanswers+shadow+trunk`).

In IN307a's records (48 games, gt0.56dev's code, against gz1):

| Job | Where | What it does | IN307a (48 games) | Successor |
|---|---|---|---|---|
| Read the Zerg's plan | `observe` | mutas on a Spire or mutalisk seen; lurkers on a lurker, its egg, or a Den with Lair and no Spire | (every game) | the trunk's plan belief (`gary/policy/plan_belief.py`, cross-fitted) |
| Tech scan (STOP-GAP) | `tech_scan` | a scan of their main at 6:30 and 8:30 when nothing is read | 42 scans | `scansample` (Phase 1's build), then the learned scan model |
| The mutalisk turret ring | `next_goal`, `turret_goal` | an Engineering Bay and an Academy, then turrets in every mineral line, 2 per base, nearest the Zerg first, at a spot off the mining paths | 686 turret goals, 26 Engineering Bay and Academy goals | **`PREP_VS_MUTA`** (new, §2) |
| The mutalisk turret gate | `allows` | the model's own turrets held until every mineral line has its own | 555 turret decisions passed over | the ring as the directive's goal; no veto |
| The lurker answer | `next_goal` | Factory, Machine Shop, Siege Mode, 2 tanks, Starport, Control Tower, Science Facility, 2 vessels, Irradiate, 4 tanks | 15 goals (games read as lurkers) | `PREP_VS_LURKER` (built in Phase 1, option `trunk`; without Irradiate and the later tanks) |
| The lurker turret cut | `allows` | turrets beyond one a base refused while the plan reads lurkers | (no lurker-first game in IN307a) | **`PREP_VS_LURKER`'s turret cut** (§3) |

## 2. `PREP_VS_MUTA`: the counts

The modern pros on the ladder maps, 2,196 spire-first TvZ games, the Spire at a median 4:00. Each item is the first
of its kind ordered, timed from the Spire's order; the interval is a 90% Wilson interval. Gary is IN307a, with
answers.py on: 43 spire-first games, the Spire at 4:48.

| Item | Pros: by +150 s | Pros: by +300 s [90%] | Pros: median from the Spire | Gary: by +300 s | Gary: median |
|---|---|---|---|---|---|
| Engineering Bay | 98% | 99% [99, 99] | +32 s (40% before the Spire) | 100% | -50 s |
| Missile Turret | 94% | 97% [97, 98] | +96 s | 100% | +64 s |
| Academy | 72% | 88% [87, 89] | -16 s | 100% | -58 s |
| Comsat Station | 62% | 81% [79, 82] | +70 s | 98% | +41 s |
| Armory | 32% | 43% [42, 45] | +42 s | 40% | +39 s |
| Goliath | 10% | 13% [12, 14] | +88 s | 21% | +76 s |
| Valkyrie | 19% | 26% [24, 27] | +105 s | 14% | +260 s |
| Starport | 36% | 87% [86, 89] | +201 s | 86% | +196 s |
| Science Facility | 5% | 45% [43, 47] | +263 s | 50% | +247 s |
| Science Vessel | 3% | 16% [15, 17] | +262 s | 10% | +283 s |
| Turrets ordered by +300 s (median, quartiles) | | 8 (6-10) | | 9 (7-11) | |

By the Terran's style:
- **Style 1, standard bio** (1,442 games): Engineering Bay and Academy 100%, the turret at +94 s, 9 turrets by +300 s,
  Goliaths 0%, a Comsat at +62 s.
- **Style 2, Factory and vultures** (489 games): an Armory 95% at +24 s, Goliaths 51%, Valkyries 55%, the Academy
  late (59% by +300 s), 7 turrets.
- **Style 3, Factory and Starport** (257 games): the Starport already there (97% before the Spire), Control Tower 92% by
  +150 s, Science Vessels 32%, 6 turrets.

eval/answer_time.py against the Spire:

| | First turret | Turrets by +150 s | Turrets within 10 minutes |
|---|---|---|---|
| Pros (2,144 games) | +96 s | 6 | 10 (8-12) |
| Gary, IN307a (43 games) | +64 s | 6 | 12 (10-14) |

**Reading:**
- With answers.py on, Gary's anti-mutalisk build is already the pros' in kind and count, its turrets about 30 s
  early.
- What answers.py adds is the ring: turrets in the mineral lines, nearest the Zerg first. That is what a human's
  mutalisks punish (human game 1, docs/PROGRESS.md v0.25).
- `PREP_VS_MUTA` must keep this, not improve on it. Its gain is the trunk owning it: Q3 explained by the pros'
  frequency, and one owner of the macro (§3.3).
- **The belief** (`runs/plan_belief/TvZ_T_oof_20261124`, cross-fitted, summed over the four spire-first plans)
  separates the spire-first games well only from 6:00. AUC by minute: 0.62 at 3:00, 0.74 at 4:00, 0.83 at 5:00,
  0.95 at 6:00, 0.99 at 7:00. In modern TvZ 89% of games are spire-first, so the pros' Engineering Bay and first
  turret are mostly the base rate, ordered before the Spire is seen. The table must keep this: against a low
  belief the contrast cell is high too, and the branch is started by the base rate in the early minutes.

## 3. `PREP_VS_LURKER`'s turret cut: the counts

Turrets ordered within 10 minutes of Lurker Aspect (eval/answer_time.py), against gz1dev told the lurker style (4
games each, Phase 1's rounds):

| | Turrets within 10 min of the tech |
|---|---|
| Pros (41 modern games running 10 minutes past it) | 5 (quartiles 2-8) |
| answers.py on (SC291a4) | 5 |
| answers.py off (NA292a4) | 9 |
| The trunk's PREP_VS_LURKER, no cut (TK293a4) | 11 |

The cut matters. Without it the model builds about twice the pros' turrets against lurkers. That is gas and
minerals the lurker answer (Siege Mode, tanks, vessels) needs.

## 4. Coach Q3 now (IN307a, 12 answers: 6, 8 and 10 minutes of 4 games)

The answers name, for every macro decision in the minute, the model's odds or the rule that set it.
- Turrets: 17. Six were set by answers.py ("chosen by a fixed rule (an answer to the zerg's plan)"). Eleven were the
  model's dice at 4-42%.
- Tech buildings and research: 10. Nine were the model's dice (a Factory at 5%, a Starport at 8%, a Science Facility
  by summed odds), and one was answers.py.
- None is explained by the trunk: neither directive is in gt1dev.

Under the two directives, the ring's turrets and the anti-mutalisk and anti-lurker items would read as the trunk's
goals, with the pros' frequency, n and the belief that started them (as `PREP_VS_LURKER`'s do in Phase 1's records).

## 5. The design

One owner, one rule at a time (docs/REFOCUS.md §3.3). Race-keyed: the directive tables are keyed by (race, enemy race),
as `trunk.DIRECTIVES` is. Every matchup without a table says "not enough evidence" and plays on.

1. **`PREP_VS_MUTA`** (TvZ, the Terran):
   - **Its items:** an Engineering Bay, then the ring, one turret in each settled base's mineral line, then a second
     per line (the pros' 8 by +300 s, 6-10), nearest the Zerg first. The Academy and Comsat stay the model's: the
     pros' style 1 has them before the Spire already, and style 2 doesn't.
   - **The table:** train/pro_branch.py gains the branch. Its event: the next missing item of the chain within
     WINDOW_S (120 s). Its belief: the cross-fitted P(spire first), summed over the four spire-first plans, in the
     same BUCKETS. Its own state: the chain's progress. MINUTES as for the lurker branch, MIN_N 25, the BACKOFF,
     and the contrast at the finest low-belief cell.
   - **The looked split** needs the pros' sighting states (ingest/sighting_dataset.py). Those were lost on
     2026-11-26 with data/interim and must be rebuilt first: 0 games, an offline step over the modern TvZ
     re-simulations. The lurker branch's table was built with them, so its refresh needs them too.
   - **The ring's placement** moves out of answers.py into a shared, race-keyed helper, used by the directive's turret
     goals. It takes the race's static anti-air (a Missile Turret; later a Spore Colony and a Photon Cannon) and the
     mineral line's spot off the mining paths (turret_goal's `near`, `avoid` and `level_at`).
   - **No veto of the model's own turrets**: the ring is the directive's goal, and rules nudge, never veto.
   - **Concurrent with `PREP_VS_LURKER`** (§3.2): both can be active; the turret cut is off while `PREP_VS_MUTA` is.
2. **`PREP_VS_LURKER`'s turret cut:**
   - While `PREP_VS_LURKER` is active and `PREP_VS_MUTA` is not, the macro's turret decisions beyond the pros' 90th
     percentile of turrets are masked. That percentile is taken for the minute under a lurker-first belief, from the
     same table's pro moments, in place of answers.py's fixed one a base.
   - It is a mask of the model's choice, so it gets its full STOP-GAP entry in AGENTS.md, as the pros' caps per minute
     have, with its replacement: the model with the belief as an input.
3. **Retirement:**
   - With both directives on, answers.py's jobs are covered: its plan read by the belief, its scan by `scansample`.
     The option `noanswers` then joins gt1dev with `trunk` and `scansample`, as Phase 1's build had them.
   - answers.py's entry leaves AGENTS.md, and the module retires once gt1 follows.

**The order, one rule at a time:**
1. The sighting dataset rebuilt, and the table built (0 games).
2. `PREP_VS_MUTA` with answers.py's mutalisk jobs off, against gt1dev.
3. The turret cut.
4. `noanswers+trunk+scansample` against gt1dev, the whole replacement, before a fold.

## 6. The screens, written before they run

**`PREP_VS_MUTA`: a 16-game screen.** gt1dev+trunk with the mutalisk answers off against gt1dev, both against gz1:
- gz1 goes spire-first in about 90% of games (43 of 48 in IN307a);
- the 8 ladder maps, seeds 4004-4005, 30 minutes, `--gg 0`, paired by map and seed.

| Measure | Now (IN307a) | Pros | Bar (moved enough, or held) |
|---|---|---|---|
| The first turret from the Spire, median | +64 s | +96 s | within 30 s of the pros' |
| Turrets by +300 s, median | 9 | 8 | 6-10 |
| An Engineering Bay by +150 s | 98% | 98% | at least 90% |
| Mineral lines with a turret by +150 s, per settled base | a new measure, to add to eval/answer_time.py (a turret within 10 tiles of the line's minerals) | the same measure | not below gt1dev's |
| SCVs lost at 6-12 minutes (paired) | a new measure, from the records' deaths | | not measurably more |
| Q3: anti-mutalisk turret and item decisions explained by the trunk | 0% | | at least 80% |
| The paired score by supply | | | not measurably worse (16 games: about +-0.17) |

**The turret cut: 8 drills.** gt1dev+trunk with the cut against gt1dev+trunk without it, against gz1dev told the
lurker style (the suite's plan 4), on 4 maps × 2 seeds:
- turrets within 10 minutes of Lurker Aspect: about 5 with the cut (pros 5, quartiles 2-8), against 9-11 without;
- the lurker answer's timings from the tech (Siege Mode, the first tank, the first vessel) no later.

**The whole replacement** (`noanswers+trunk+scansample` against gt1dev): 48 paired games. The bar is the paired score
not measurably worse (about +-0.08), with each screen's fidelity measures held.

## G4. The early G4 check (spec)

- **What exists:**
  - `gary/interface.py` PROFILES holds `pro` (fitted to the pros' select-to-command time, 7 actions a second),
    `b_rank` (3.5 a second, reaction 300 ms), `b_rank_widescreen`, and `c_rank` (2.2 a second, reaction 400 ms, wider
    scatter).
  - eval/match.py's headless game reads a manifest's `hands` key, defaulting to `pro`. No option sets it yet, and
    `Match` (the tools' replays) always uses `pro`.
  - The drills grade a strict card against its milestones (eval/drills.py, the Phase 1 gate 2 tolerance).
- **Needed (one small option, later):** `hands_b` and `hands_c`, setting the manifest's `hands` (built 2026-11-29, §15.4).
- **The test:** the same opening card, strict (gt1dev+strict+told1, the standard bio card), against gz1dev told 1.
  Under `pro`, then under `b_rank` and `c_rank`: 4 maps × 2 seeds each, 8 games a profile (24 games), the same seeds.
- **Read:**
  - the card's milestones met (eval/drills.py, the same tolerance);
  - the supply gap per window (eval/gap_windows.py: the macro's, at 2-10 minutes);
  - the hands: actions a minute, reaction time to a unit hit (eval/reaction.py), and camera moves a minute (the pov
    logs).
- **Expected:** milestones held under `b_rank` (the macro decides what, the hands only when), a later and wider spread
  under `c_rank`, and actions a minute falling with the profile. A collapse of milestones under `b_rank` would mean
  the build depends on pro hands: G4 is then not one system with many bands.
- It is a sanity run of the profiles, not a strength test: no win rates are judged.

## 7. Track 2, step 1: the sightings rebuilt and the `PREP_VS_MUTA` table (2026-11-28; 0 games)

**The sighting dataset** (ingest/sighting_dataset.py `--race T --matchup TvZ --era modern`, lost on 2026-11-26):
- 2,423 of 2,426 modern games; 3 failed, each with "no T town hall" for its slot. 37,908 samples, about 6 minutes on 6
  workers. data/interim/sightings/TvZ_T.npz, not in the repository.
- It matches the cross-fitted belief (runs/plan_belief/TvZ_T_oof_20261124): 36,945 of its 37,292 modern samples
  (99.1%) have a sighting state.
- **PREP_VS_LURKER's table**, rebuilt on it with train/pro_branch.py, has the same 367 cells as Phase 1's pinned
  table (runs/selector/TvZ_T_PREP_VS_LURKER_chainA_20261124.json). The largest difference in P_pro is 0.02, the mean
  0.0004. Some cells have up to 11 fewer games: the replays not restored and the sightings that failed. The meta is the
  same. The extended script builds it the same, cell for cell.

**The `PREP_VS_MUTA` table** (runs/selector/TvZ_T_PREP_VS_MUTA_20261128.json; train/pro_branch.py `--branch
PREP_VS_MUTA`):
- **Its own state:** the ring as play would count it, by turrets against the bases standing (the start and every
  Command Center ordered since; no map geometry). 0 is no Engineering Bay; 1 fewer turrets than bases; 2 fewer than
  twice the bases; 3 the ring had (no moment).
- **Its event:** the Engineering Bay (at 0) or a Missile Turret (at 1-2) ordered within 120 s.
- **Its belief:** the summed odds of the four spire-first plans.
- **The rest as the lurker branch's:** the looked split, MIN_N 25, BACKOFF, and the contrast at the finest
  low-belief cell. Its minutes are by the minute to 6:30.
- 20,862 moments of 2,420 modern games. Excerpt, P_pro (n games):

| P(spire first) at least 0.8 | 2:30-3:30 | 3:30-4:30 | 4:30-5:30 | 5:30-6:30 | 6:30-8:00 | 8:00-10:00 |
|---|---|---|---|---|---|---|
| No Engineering Bay, unlooked | 0.57 (2,219) | 0.87 (1,568) | 0.88 (1,051) | 0.65 (126) | 0.54 (33) | 0.39 (12) |
| No Engineering Bay, looked | 0.00 (4) | 0.91 (93) | 0.87 (265) | 0.59 (88) | 0.51 (58) | 0.36 (32) |
| Fewer turrets than bases, unlooked | 0.02 (102) | 0.70 (738) | 0.94 (1,321) | 0.93 (887) | 0.70 (94) | 0.46 (27) |
| Fewer turrets than bases, looked | | 1.00 (51) | 0.99 (448) | 0.98 (706) | 0.89 (148) | 0.56 (71) |
| Under twice the bases, looked | | | 1.00 (2) | 0.96 (401) | 0.80 (160) | 0.53 (129) |

- At a low belief (under 0.2) every cell is 0.28-0.55. Those that reach MIN_N are late: looked, one turret short, at
  5:30-6:30 0.53 (16) and 6:30-8:00 0.36 (48). The root cell is 0.35 (117 games, its interval's top 0.44).

**The lurker turret caps** (in the table's meta): the pros' Missile Turrets ordered by each minute at moments with
P(lurker first) at least 0.5, their 90th percentile (median, n games):

| | 5:00 | 6:00 | 7:00 | 8:00 | 9:00 | 10:00 |
|---|---|---|---|---|---|---|
| 90th percentile | 1 | 4 | 5 | 6 | 7 | 7 |
| Median | 0 | 1 | 1 | 2 | 2 | 2 |
| Games | 35 | 87 | 102 | 101 | 104 | 93 |

Before 5:00 fewer than 25 games: no cap.

**The activation check** (every pro game's samples scored as gary/agent/selector.py scores them: P_pro at least 0.5
and, under the contrast rule, the interval above the contrast cell's):

**(a) The contrast.** A belief under 0.2 never reaches MIN_N before 5:30. Early on the contrast backs off to the root
(0.35, top 0.44), so the contrast and the threshold alone take the same samples: the threshold does the work.

**(b, c) As Phase 1's trunk would run it** (the whole chain, started at the first sample that takes, never withdrawn):
- it starts at 2:30, the first sample, in 100% of the 2,201 spire-first games and 100% of the 137 lurker-first games;
- in spire-first games that is a median 87 s before the Spire, where the pros' own Engineering Bay comes at +33 s and
  their first turret at +95 s.
- The belief is the 89% base rate then, and the 2:30-3:30 cell is 0.57. Not usable as it stands.

**Re-scored every sample** (taking or not, no latch), the table does tell the plans apart:

| Samples that take | before 4:00 | 4:00-6:00 | 6:00-8:00 | 8:00-10:00 |
|---|---|---|---|---|
| Spire-first games | 99% | 99% | 77% | 24% |
| Lurker-first games | 99% | 85% | 14% | 3% |

In lurker-first games, P(spire first) first falls under 0.2 at a median 6.5 minutes (88 of 137 games).

**The pros in the two plans** (games of 8 minutes or more):

| | Engineering Bay by 8:00 | A turret by 8:00 | Turrets by 8:00, median |
|---|---|---|---|
| Spire-first (2,317 games) | 98% | 94% | 7 |
| Lurker-first (132 games) | 92% | 61% | 1 |

The Engineering Bay is the base rate in both plans; the ring is what the plan decides.

**The ring only** (no moment until an Engineering Bay stands; re-scored every sample):
- **Spire-first games:** taken in 97% (2,142 of 2,201). The first take comes at a median +48 s from the Spire,
  against the pros' own first turret at +95 s. Samples taking: 92% before 5:00, 100% at 5-6, 96% at 6-8, 25% at 8-10.
- **Lurker-first games:** taken in 78% early (2 samples a game, median). Samples taking: 71% before 5:00, 80% at 5-6,
  **21% at 6-8, 3% at 8-10**. It stands down as the belief falls, and the pros' first turret comes by 8:00 in 61% of
  these games too.

**The proposed activation rule for `PREP_VS_MUTA`** (for the user's call before any code in gary/agent/trunk.py):
1. **Its items are the ring only.** One Missile Turret a settled base, then two, nearest the Zerg first. They are
   counted against the bases standing, as the table counts them.
   - The Engineering Bay stays the macro model's: the pros build it in both plans, and Gary's model orders it by -50 s.
   - No moment until an Engineering Bay stands, as the lurker branch has none once every chain is had.
2. **Scored at every belief sample (30 s), not latched.**
   - Where the cell takes (P_pro at least 0.5; the contrast kept, though it doesn't bind early), the directive asks
     its next turret as a goal (ASK_AGAIN as now).
   - Where it doesn't take, the directive stands down: nothing is asked. What is built stays.
   - This is a new mode for the trunk, a directive "re-scored" rather than "run to its end", written in the directive's
     own entry. PREP_VS_LURKER keeps its mode.
3. **The turret cut** (PREP_VS_LURKER's): while PREP_VS_LURKER is active and PREP_VS_MUTA is not taking, the macro's
   turret decisions above the pros' 90th percentile for the minute are masked (the caps above). A STOP-GAP entry in
   AGENTS.md, as §5.2.
4. **The trunk's code changes:**
   - `ProFrequencyScorer.fields` gains the ring's position, counted from Gary's own turrets and bases.
   - The trunk gains the re-scored mode and the ring's placement (the shared, race-keyed static anti-air helper,
     §5.1).
   - The belief keeps its samples 2:30-10:00; after 10:00 the directive keeps its last state.
5. **Timing:** the ring's first turret would be asked about 45 s before the pros' median, as Gary's own turrets come
   now (+64 s against +95 s). A shorter window (60 s) would move it later, if the screen asks for it.

Tests: tests/test_pro_branch.py (the ring's position, the caps' quantile); smoke and parity pass; the lurker table
built again by the extended script is the same, cell for cell.

## 8. The pivot: directives as labels for conditioned leaves. Step 1's audit (2026-11-28; 0 games)

The user's direction: the trunk emits discrete directive labels (`PREP_VS_MUTA`, `PREP_VS_LURKER`), and the learned
leaves, MacroNet and PlacementModel, take them as inputs. This replaces the trunk's shopping lists, a scripted turret
ring and a q90 mask. This audit reads what the unconditioned leaves already do, and what conditioning would need.

### 8.1 What the leaves already do with answers.py off

The rounds: G4299a (answers off, `gt1dev+scansample+noanswers+shadow+trunk`, 96 games against gz1) against RD285a
(answers on, gt1dev, 96 games against gz1), both from 2026-11-25. Also IN307a (answers on, gt0.56dev's code) and the
modern pros. gt1dev already plays the PlacementModel (option `place`).

**Against the Spire** (spire-first games; times from the Spire's order):

| | Answers off (G4299a, 72) | Answers on (RD285a, 69) | IN307a (43) | Pros (2,196) |
|---|---|---|---|---|
| An Engineering Bay by +300 s; its median time | 99%; -24 s | 100%; -34 s | 100%; -50 s | 99%; +32 s |
| A turret by +300 s; the first's median time | 97%; +75 s | 100%; +72 s | 100%; +64 s | 97%; +96 s |
| Turrets ordered by +300 s, median (quartiles) | 9 (7-13) | 9 (7-11) | 9 (7-11) | 8 (6-10) |
| Turrets within 10 min of the Spire, median | 11 | 12 | 12 | 10 |
| Settled bases with a turret by their minerals at +150 s | 82% (89 of 109) | 84% (89 of 106) | 86% (56 of 65) | 88% (422 of 479; 400 games) |
| Turrets by a mineral line (within 10 tiles of its minerals) | 51% | 62% | 58% | 44% |
| ...of those, on a workers' lane | 33% | 25% | 24% | 43% |
| By a mineral line, before / after seeing a Spire or Mutalisk | 62% / 46% | 62% / 62% | 62% / 57% | 47% / 45% (600 games, the sightings' first sight of the plan's tech) |

- **SCVs lost at 6-12 minutes** can't be read here. The records' deaths are the army's units only; it needs a replay
  pass, a new measure for the screen.
- **Reading:**
  - With answers.py off, the unconditioned MacroNet already makes the pros' anti-mutalisk build: an Engineering Bay
    before the Spire, a turret by +75 s, 9 by +300 s, 82% of the settled lines covered.
  - The PlacementModel's turrets after a Spire is seen stand by a mineral line as often as the pros' (46% against 45%).
    The pros' Terrans don't move their turrets to the lines on seeing it, unlike the Protoss's cannons (14% → 51%,
    ingest/placement_dataset.py).
  - The executor keeps the mineral-side turrets off the lanes (24-33% on one, the pros 43%). There is no tile-level
    gap.
  - answers.py's ring adds a little coverage (+2-4 points) and more turrets by the lines than the pros put there (62%
    against 44%).
- **Against lurkers** (lurker-first games running 10 minutes past Lurker Aspect; times from it):

| | Answers off + trunk (G4299a, 7) | Answers on (RD285a, 9) | Pros (126) |
|---|---|---|---|
| Turrets within 10 min of the tech, median | 7 | 6 | 5 |
| First detection | +29 s | +54 s | +34 s |
| Siege Mode / the first Siege Tank | +163 / +165 s | +148 / +153 s | +174 / +157 s |
| The first Science Vessel | +148 s | +226 s | +256 s |

  §3's told-lurker drills (4 games each) had turrets 5 with the answers, 9 without and 11 under the trunk. The lurker
  side is where the leaves differ from the pros most. It is thin in games: gz1 plays lurker-first in 7-9 of 96.

### 8.2 The data and the models, after the loss

| | On disk | Missing |
|---|---|---|
| data/interim/macro/v1 | TvZ 2,426 modern + 14,127 old; ZvZ 2,825 + 6,107; PvZ 2,660 modern | TvT, PvT, PvP, and PvZ's old games. The shared Terran model learned TvZ, PvT and TvT |
| data/interim/placement | none (lost) | every matchup's: modern games only, re-played in-process (ingest/placement_dataset.py) |
| The plan belief's out-of-fold odds (runs/plan_belief/TvZ_T_oof_20261124) | modern TvZ Terran, 2,431 games, 2:30-10:00 every 30 s | the old era. The OOF holds only modern games, though the model trained on 16,480 |
| data/interim/sightings | TvZ_T modern, 2,423 games (rebuilt) | `--era all` for an all-era OOF |
| The models | runs/macro_exp/T_all_v2all (8.2 min to train, 8.2 M samples, 6 epochs); runs/placement/TvZ_T_20261109 (4 s, 95 k samples) | |

**Directive labels, causal:**
- At each of a game's belief samples, the directive state is what the trunk would set from the cross-fitted odds (no
  fold saw the game) and the table (§7's rule), held between samples and after 10:00.
- Every macro and placement sample of a modern TvZ Terran game gets the bits at its time. Every other sample gets
  "unknown": the other matchups, the old era, and the moments before 2:30.
- In play the trunk's pinned belief model gives them. Play and data differ only by the cross-fitting, as the trunk's
  P_pro already does.

**Thin lurkers:**
- Modern lurker-first games are 137; the PREP_VS_LURKER bit would be on in a few hundred moments.
- An all-era OOF needs the sightings `--era all` (16,000 games, about 40 minutes at 6 workers, from §7's 6 minutes for
  2,400) and train/plan_belief.py's out-of-fold pass on them. It brings the old era's lurker-first games: lurker-first
  is 17.5% of all eras' TvZ Zerg plans, 3,163 games (the v2 catalogue).

**The inputs:**
- MacroNet's FeatureSpec (gary/policy/macro.py) already carries categories with an unknown slot (`styles`, `maps`,
  `matchups`). A `directives` field would take three slots per directive: off, on, unknown. The spec lists the
  directives by name, race-keyed as trunk.DIRECTIVES is; a matchup without them reads unknown.
- PlacementModel's `encode` (gary/policy/placement.py) takes the same bits on its global row.
- The FeatureSpec travels with each model, so the deployed models stay as they are.

**The wall clock (offline, 0 league games), for the Terran:**

| Step | Time |
|---|---|
| TvT's old games re-simulated (about 2,700) | about 7 min |
| TvT and PvT macro datasets (about 7,000 games) | about 16 min |
| The directive labels joined to the macro and placement samples | minutes |
| TvZ Terran placement dataset (about 2,400 modern games re-played) | about 10 min |
| T_all retrained with the directive inputs; the TvZ placement model | about 10 min; seconds |
| Optional, the all-era OOF: sightings `--era all`, then the belief's out-of-fold pass | about 40 min + its training |
| **Total** | **about 1-1.5 h, or 2-2.5 h with the all-era OOF** |

**The tools:**
- **eval/match.py `--gg`:** unaffected. Each critic (gary/policy/value.py) carries its own FeatureSpec in its
  checkpoint (train/value.py builds it from the saved spec), so a new MacroNet spec doesn't reach it unless the critics
  are retrained.
- **Coach Q3:** eval/coach.py's answer already prints each macro decision's attribution (gary/policy/attribution.py
  `explain_macro`: the odds with an input group zeroed, "what weighed most").
  - With the directive bits as their own group, read as unknown when "zeroed", Q3 gains the counterfactual: "the
    anti-mutalisk directive (without it 12%)". That is the model's odds shift, about a millisecond a decision.
  - The other half is a line joining the directive's record: the trunk's branch_select records already hold the
    belief, the cell, P_pro and n. Q3 would cite it next to the decision the bit moved.

### 8.3 Step 2, proposed

1. **The data** (0 games): rebuild TvT and PvT's macro datasets and the TvZ Terran placement dataset. Optionally run the
   all-era sightings and OOF, recommended for the lurker side. Join the causal directive bits.
2. **The leaves** (0 games): T_all and the TvZ Terran placement model, retrained with the directive inputs. The bits are
   dropped to unknown on a random 20% of the samples where they are known, so the model also learns the unknown case.
3. **The 0-game gate, written before training** (held-out modern TvZ games, the model's own held-out split):
   1. **No regression:** held-out top-1 and log loss within 0.005 of the unconditioned model's, overall and per
      matchup.
   2. **PREP_VS_MUTA flip:** on held-out spire-first states at 4:30-8:00 with fewer turrets than twice the bases, set the
      bit off → on. P(Missile Turret) rises in at least 70% of states, and the mean shift is at least half the pros' own
      difference in turret rate between the table's taking and non-taking moments.
   3. **PREP_VS_LURKER flip:** on held-out lurker-first states at 6:00-10:00, off → on.
      - P(Missile Turret) falls in at least 70% of states.
      - P(Siege Mode) + P(Siege Tank) + P(Science Facility) + P(Science Vessel) rise in at least 70%.
      - Both shifts point the pros' way.
   4. **Placement:** P(by the minerals | PREP_VS_MUTA on) - P(… | off) within +-0.05. The pros don't shift (47% / 45%).
      A spurious shift fails.
   5. **Unknown:** with the bits unknown, the held-out odds are within 0.01 of the unconditioned model's on the
      non-TvZ matchups.
4. **Then the play side:**
   - the trunk sets the bits from its belief and table (§7's rule, re-scored every sample);
   - MacroNet and PlacementModel read them;
   - answers.py's turret jobs and the lurker answer's shopping list are off.
   - Its 16-game screen is written before it runs: §6's measures, plus the lurker drills' turret count (pros 5) and
     the lurker answer's timings.

## 9. Step 2: the conditioned leaves and their 0-game gate (2026-11-28; 0 games)

The user's go: Step 2 of §8.3 with the all-era out-of-fold belief, strictly 0 games, the deployed builds untouched.
**Verdict: 3 of the 5 bars pass (no regression, placement, unknown); the two flips fail. No-go for Step 3 as written.**

### 9.1 The data (about 2 hours offline in all, the jobs side by side on a shared machine)

| | Built | Time |
|---|---|---|
| Sightings, TvZ Terran, both eras (`--era all`) | 16,483 of 16,493 games, 253,250 samples (8 failed: 5 ValueError, 3 "no T town hall") | 51 min, 6 workers |
| The belief's cross-fitted odds, both eras (train/plan_belief.py `--oof --oof-all`) | 16,475 games (2,422 modern), 240,980 samples, no sample without odds | 4 min |
| TvT re-simulated (old era) | 2,786 more; TvT now 5,363, 5,255 to the end | 15 min |
| Macro v1: PvT, TvT | PvT 2,151 modern; TvT 2,150 modern + 2,488 old; none failed | 20 + 17 min |
| Placement, TvZ Terran | 2,258 modern games, 80,078 samples | 18 min |
| The directive labels (train/directive_labels.py) | 16,475 games, 240,980 samples | 2 min |
| T_all, each run | 27,979 player-games (2,778 held out), 8.2 M training samples | about 3 min training, 1.5 min loading |

- **No leakage.** `--oof-all` folds every game of both eras, the modern folds as before and the old era by its own
  draw. Each fold's odds come from a model fitted without that fold's games (asserted per fold), and every saved
  sample has its fold's odds (asserted).
  - Scored on the modern games, it matches the modern-only run (runs/plan_belief/TvZ_T_oof_20261124). The tech part's
    Brier at 4, 6 and 8 minutes is 0.121, 0.069 and 0.036, against 0.123, 0.071 and 0.035.
- **The tables and the era.** The tables stay the modern pros' (train/pro_branch.py reads the modern build orders):
  that is what the trunk plays by. They were rebuilt from the new odds' modern samples, so the belief that sets a label
  and the table that reads it come from one model:
  - runs/selector/TvZ_T_PREP_VS_LURKER_oofall_20261128.json and runs/selector/TvZ_T_PREP_VS_MUTA_oofall_20261128.json;
  - on cells with 25 games or more, they differ from the pinned tables by 0.013 and 0.016 in P_pro on average, 0.11 at most;
  - labels from the pinned tables agree with these on 99.6% (lurker) and 98.6% (muta) of the modern samples, and 97% of the old.
  - Applied to the old era unchanged: the label is what the trunk would set, and the era shows in the belief, not the
    table. In spire-first games at 2-4 minutes the muta directive is on in 42% of old samples, against 94% of modern
    ones. The macro model keeps its year input.
- **The labels** follow §7's rule, re-scored at every 30-s sample:
  - a sample takes where its cell's P_pro is at least 0.5 and its interval clears the contrast's;
  - a sample without a moment (every chain had; the ring had, 4 turrets for 2 bases) keeps the state before;
  - between samples and after 10:00 the last state holds; before 2:30, other matchups and games without odds are unknown.
  - `take()` equals gary/agent/selector.py's ProFrequencyScorer on 360 states (tests/test_directives.py).

Samples with the directive on:

| | Muta directive, 2-4 / 4-6 / 6-8 / 8-10 min | Lurker directive, same windows | Games |
|---|---|---|---|
| Modern, spire-first | 0.94 / 0.98 / 0.96 / 0.96 | 0.00 / 0.01 / 0.00 / 0.00 | 2,204 |
| Modern, lurker-first | 0.89 / 0.84 / 0.28 / 0.19 | 0.00 / 0.04 / 0.43 / 0.32 | 137 |
| Old, spire-first | 0.42 / 0.92 / 0.88 / 0.89 | 0.00 / 0.04 / 0.08 / 0.02 | 9,786 |
| Old, lurker-first | 0.36 / 0.80 / 0.31 / 0.11 | 0.00 / 0.06 / 0.47 / 0.53 | 2,709 |

### 9.2 The code (no play wiring; the deployed models load and encode as before)

- **gary/policy/macro.py:** `FeatureSpec.directives`, three slots each (off, on, unknown; `DIRECTIVE_OFF/ON/UNKNOWN`).
  `encode(..., directives=None)` appends them only for a spec with directives. A checkpoint without the field loads as
  before (T_all_v2all: 431 features).
  - `MacroTracker.directive_states` (None: unknown) is read only by such a model. Nothing sets it yet.
- **gary/policy/placement.py:** `encode(..., directives, n_directives)` appends one category per directive.
  `categorical()` names its columns, and `PlacementModel.directives` comes from the pickle (none for older models).
- **train/macro.py `--directives`, train/placement.py `--directives`:**
  - the labels are joined at each sample's time;
  - a training game's known states all read unknown on 20% of its samples (one draw a sample, fixed by the game);
  - the held-out games are never dropped.
- **Tests:** tests/test_directives.py (7: the layouts, the tracker, the holding, the dropout, take() against the
  trunk's scorer). Parity, smoke, value, matchups, trunk_faithful and pro_branch pass.
  - tests/test_inputs.py fails as it did before this change (#67: the Terran's turrets among the decisions so far,
    the Zerg's placement). The deployed specs have no directives.
- **The runs:**
  - runs/macro_exp/T15_control and T15_control2 (unconditioned, the same data, two trainings), T15_directives (436
    features);
  - runs/placement_t15/TvZ_T_control and TvZ_T_directives, outside runs/placement so `PlacementModel.find` can't pick
    them up;
  - eval/directive_gate.py; its output is runs/t15/gate.json.

### 9.3 The gate (eval/directive_gate.py; held-out games, train/macro.py's split)

**1. No regression: pass.** Held-out top-1 and log-loss:

| | TvZ | TvT | PvT | All |
|---|---|---|---|---|
| Conditioned | 0.4775 / 1.5906 | 0.4693 / 1.5839 | 0.4821 / 1.4872 | 0.4749 / 1.5802 |
| Unconditioned control | 0.4775 / 1.5904 | 0.4698 / 1.5817 | 0.4772 / 1.4916 | 0.4747 / 1.5797 |
| Its second training | 0.4780 / 1.5905 | 0.4703 / 1.5815 | 0.4775 / 1.4905 | 0.4752 / 1.5795 |
| Deployed T_all_v2all | 0.4776 / 1.5904 | 0.4704 / 1.5812 | 0.4785 / 1.4875 | 0.4751 / 1.5791 |

Against the control: top-1 -0.0001 / -0.0006 / +0.0049 / +0.0001; log-loss +0.0001 / +0.0022 / -0.0043 / +0.0005. All
are within 0.005, and within 0.005 of the deployed model too. The control's two trainings differ by up to 0.0011 in
log-loss.

**2. PREP_VS_MUTA flip: fail.**
- The states: 7,127 at 4:30-8:00 with fewer turrets than twice the Command Centers, from 216 held-out modern
  spire-first games. The directive is on in 94% of them.
- Off to on, P(Missile Turret) rises in **79.9%** (bar 70%: met).
- Its mean shift is **+0.021**, from 0.094 off; the bar is **0.050** (not met). The bar is half the pros' difference:
  the next decision a turret in 0.120 of the moments the table takes and 0.020 of those it doesn't, over every modern TvZ game.
- Within spire-first games alone, the pros' difference is 0.128 against 0.016. Its off moments are mostly before an
  Engineering Bay, where no turret can come next. The model sees that through its own units, so the bit is left only
  the remainder.
- On the old era's held-out spire-first games (981 games): the turret's odds rise in 69% of states, mean +0.013.
- **By the Terran's style**, the mean shifts (the diagnostic asked): the mech style moves the anti-air to its own
  units, the bio style to turrets.

| Style (states) | Turret | Engineering Bay | Armory | Valkyrie | Goliath | Wraith |
|---|---|---|---|---|---|---|
| Standard bio (4,226) | +0.025 | +0.004 | +0.001 | +0.000 | +0.000 | +0.000 |
| Factory and vultures (1,368) | +0.020 | +0.011 | +0.003 | +0.005 | +0.001 | -0.000 |
| Factory and Starport (1,492) | +0.013 | +0.004 | +0.001 | -0.001 | -0.001 | +0.001 |

**3. PREP_VS_LURKER flip: fail.**
- The states: 917 at 6:00-10:00 from 14 held-out modern lurker-first games. The directive is on in 47% of them.
- Off to on, P(Missile Turret) falls in **51%** of states (mean -0.001). P(Siege Mode + Siege Tank + Science Facility +
  Science Vessel) rises in **35%** (mean -0.004). Bar 70% each: neither met.
- The pros' differences over every modern TvZ game point the right way: turrets -0.041, the answer +0.062.
- **Within lurker-first games, though, the pros barely differ** between the moments the table takes and those it
  doesn't: turrets 0.031 off and 0.042 on, the answer 0.113 and 0.116. The bar's difference is the plans' mix (lurker
  games against the rest), and the model already reads the plan from what it has seen.
- **Not thin data:** on the old era's held-out lurker-first games (263 games, 19,374 states) the turret's odds fall in
  45% and the answer's rise in 47% (mean -0.004).

**4. Placement: pass.**
- 2,082 held-out Missile Turret placements (the directive on for 98% of them).
- P(by the minerals): 0.431 with it off, 0.459 on, a shift of **+0.028** (bar ±0.05).
- With the labels' own states it is 0.459, the unconditioned model 0.461 and the pros 0.452. The pros' 0.244 with it
  off comes from about 2% of the placements.
- Held-out log-loss of every placement: 0.7053 against the control's 0.7069.

**5. Unknown: pass.** TvT and PvT held out, their directives unknown, against the unconditioned control:

| | The largest change in a class's mean probability (two control trainings) | Log-loss | Top-1 | Mean per-state distance (two control trainings) |
|---|---|---|---|---|
| TvT | 0.0011 (0.0027) | +0.0022 | -0.0006 | 0.086 (0.086) |
| PvT | 0.0027 (0.0023) | -0.0043 | +0.0049 | 0.075 (0.075) |

The per-state distance is the training's own noise: two unconditioned trainings differ as much.

### 9.4 Reading, and the options (for the user's call; none taken)

- **Why the flips are small.** A causal bit is a function of what the player saw. The leaves already see the enemy's
  units, their own buildings and the clock. What the bit can still teach is what the pros do differently at the same
  visible state when the table takes and when it doesn't.
  - For the muta side that is a real but small push: +0.021 on the turret, in the pros' direction in 80% of states,
    spread by the mech styles to the Armory, Valkyries and Goliaths.
  - For the lurker side there is next to nothing: the pros in lurker-first games build turrets and the answer at the
    same rate whether the table takes or not. Imitation can't learn an answer the pros' choices don't show.
- **A. Plan-conditioned labels** (goal-conditioned imitation):
  - Train the bits from the game's actual plan, the hindsight label, mixed with the causal ones. In play the trunk still
    sets them from its belief.
  - The leaves would then learn the pros' whole plan-conditional build, a larger effect.
  - Risk: training never shows a confidently wrong bit. The same gate measures it, 0 games, about 15 minutes.
- **B. Keep the lurker side scripted:** answers.py's lurker list or §5.2's turret cut, as a STOP-GAP with its entry.
  The muta side could take the conditioned model's small push, or the unconditioned leaves as they are (§8.1: already
  the pros' anti-mutalisk build).
- **C. Stop here:** the deployed leaves unchanged, answers.py as it is.

## 10. Option A: plan-conditioned (hindsight) labels and their gate (2026-11-28; 0 games)

The user's go: §9.4's option A, on the data already built, strictly 0 games.
**Verdict: no-go. The same 3 of 5 bars pass and the two flips fail again. The leaves barely read the bits even when the
bits carry the game's actual plan, because by the gate's windows the sightings already tell them the plan. The wrong
bits are safe for the same reason.**

### 10.1 The recipe

- **The labels** (train/directive_labels.py `--mode hindsight`, data/interim/directives/TvZ_T_hindsight.npz): the same
  240,980 belief samples of 16,475 games, from 2:30 to the game's end. They take the game's actual plan, the enemy
  plan's tech as train/plan_belief.py labels it:
  - spire-first (11,990 games): PREP_VS_MUTA on, PREP_VS_LURKER off;
  - lurker-first (2,846): PREP_VS_LURKER on, PREP_VS_MUTA off;
  - the other plans (1,639: undecided and rare 1,120, zergling pressure 270, hydralisks 249): both off;
  - before 2:30, the other matchups and games without the belief's odds: unknown.
- **The training** (train/macro.py and train/placement.py `--directives hindsight --causal-mix 0.2`):
  - 20% of the training player-games, a draw fixed by the game, take §9's causal labels instead: the bits as play
    sets them, the wrong ones included;
  - then 20% of every training game's samples read unknown (DIRECTIVE_DROPOUT, as §9);
  - the held-out games keep their labels whole. Nothing tuned beyond this one run.
- **The runs:** runs/macro_exp/T16_hindsight (436 features; 6 epochs, about 3 min training) and
  runs/placement_t15/TvZ_T_hindsight. The gate's output: runs/t16/gate.json.

### 10.2 The gate (eval/directive_gate.py, now with `--extra-modes` and `--compare-cond`; held-out games)

**1. No regression.** Top-1 / log-loss:

| | TvZ | TvT | PvT | All |
|---|---|---|---|---|
| (1a) Hindsight model, causal bits (what play supplies) | 0.4769 / 1.5937 | 0.4681 / 1.5837 | 0.4784 / 1.4927 | 0.4739 / 1.5823 |
| (1b) ...with hindsight bits | 0.4771 / 1.5933 | (unknown) | (unknown) | 0.4739 / 1.5821 |
| (1b) ...with every bit unknown | 0.4768 / 1.5940 | 0.4681 / 1.5837 | 0.4784 / 1.4927 | 0.4738 / 1.5825 |
| T15_directives (§9), causal bits | 0.4775 / 1.5906 | 0.4693 / 1.5839 | 0.4821 / 1.4872 | 0.4749 / 1.5802 |
| T15_control (unconditioned) | 0.4775 / 1.5904 | 0.4698 / 1.5817 | 0.4772 / 1.4916 | 0.4747 / 1.5797 |
| Deployed T_all_v2all | 0.4776 / 1.5904 | 0.4704 / 1.5812 | 0.4785 / 1.4875 | 0.4751 / 1.5791 |

- (1a) against T15_control: top-1 -0.0006 / -0.0017 / +0.0012 / -0.0009, log-loss +0.0033 / +0.0020 / +0.0011 /
  +0.0027. Within 0.005: **pass**.
- Against the deployed model, PvT's log-loss is +0.0052, just over.
- The hindsight model is slightly worse than the control on every matchup. In TvZ the bits it was trained on are worth
  0.0007 in log-loss: 1.5933 with them, 1.5940 unknown.

**2. PREP_VS_MUTA flip: fail.**
- The same 7,127 states (216 games).
- P(Missile Turret) rises in **90.2%** of states (bar 70%: met). The mean shift is **+0.023** from 0.095, against the
  bar of **0.050** (not met).
- With the other directive off, the same: +0.023, 90%. On the old era's held-out games (981): +0.015, 83%.
- By style:

| Style (states) | Turret | Engineering Bay | Armory | Valkyrie | Goliath | Wraith |
|---|---|---|---|---|---|---|
| Standard bio (4,226) | +0.029 | +0.004 | +0.000 | +0.000 | +0.000 | -0.000 |
| Factory and vultures (1,368) | +0.019 | +0.008 | +0.003 | +0.002 | +0.003 | -0.000 |
| Factory and Starport (1,492) | +0.011 | +0.006 | +0.001 | +0.001 | -0.000 | +0.008 |

**3. PREP_VS_LURKER flip: fail, the turret's shift the wrong way.**
- The same 917 states (14 games).
- P(Missile Turret): **+0.002**, falling in **31%** of states (bar 70% falling).
- P(Siege Mode + Siege Tank + Science Facility + Science Vessel): **-0.007**, rising in **25%**. Of its parts, Siege
  Mode +0.0003 (rises in 86%), Siege Tank -0.006, Science Facility -0.001, Science Vessel -0.000.
- With the other directive off: +0.002 and -0.007. On the old era's held-out games (263 games, 19,374 states): the
  turret +0.001 (falls in 34%), the answer -0.004 (rises in 30%).

**4. Placement: pass.** P(by the minerals) 0.459 off, 0.460 on: a shift of **+0.001**. Held-out log-loss 0.7059,
against the control's 0.7069.

**5. Unknown: pass.** TvT and PvT against T15_control:
- the largest change in a class's mean probability is 0.0018 and 0.0032 (two control trainings differ by 0.0027 and 0.0023);
- log-loss +0.0020 and +0.0011, top-1 -0.0017 and +0.0012;
- per-state distance 0.086 and 0.074, the controls' own 0.087 and 0.075.

**6. The wrong bits, where the sightings already tell the plan** (held-out modern games):

| | Right bits | Wrong bits | Unknown | Causal | T15_control |
|---|---|---|---|---|---|
| Spire-first, Spire or Mutalisk seen, 4:30-10:00 (208 games, 17,600 states): P(Missile Turret) | 0.109 | 0.091 | 0.107 | 0.109 | 0.107 |
| ...T15_directives | 0.107 | 0.089 | 0.105 | 0.107 | |
| Lurker-first, a Lurker or its egg seen, 6:00-10:00 (10 games, 523 states): P(Missile Turret) | 0.039 | 0.042 | 0.041 | 0.039 | 0.044 |
| ...the lurker answer's odds | 0.119 | 0.124 | 0.124 | 0.120 | 0.122 |

- The muta side's right bits are the ones the hindsight model learned: muta on, lurker off. Wrong bits there are
  lurker on, muta off; the lurker side is the mirror.
- The wrong bits cut P(turret) by 0.018, a sixth, in spire-seen states: the sightings keep the leaf close to its
  unconditioned odds.
- In the lurker states the bits move nothing measurable.

### 10.3 Reading

- Even told the game's actual plan, the macro model gains 0.0007 in log-loss: given what the player sees, the pros'
  next decision hardly depends on the plan beyond what the sightings show. The flips can't reach the bar, because a
  state where the turret matters is one where the Spire or the Lurker is usually seen already.
- That is also why a wrong bit is safe: the sightings dominate the decision.
- So a directive as a soft input can't steer the leaves. It can only nudge them, by +0.02 on the turret against the
  muta side's 0.05 bar, and not at all on the lurker side.
- The unconditioned leaves already build the pros' anti-mutalisk ring (§8.1). The gap left is the lurker side's
  turrets (7 against the pros' 5) and the answer's timing. Those need a decision-level directive (a goal or a cap, the
  trunk's original form, §5), not an input.
- For the user's call:
  - B, §9.4's: keep the lurker side scripted (answers.py's list, or §5.2's turret cut as a STOP-GAP with its entry);
  - C: stop with the deployed leaves as they are.
  - The conditioned checkpoints stay in runs/ unused, and the code stays: inputs off by default, the deployed specs
    without them.

## 11. Retiring answers.py, Step A: PREP_VS_MUTA observed, the trunk's unit caps, the told-lurker drills (2026-11-28)

The user's call after §9-10:
- the anti-mutalisk build stays the unconditioned MacroNet's and PlacementModel's (§8.1: already the pros'), with no
  scripted ring and no placement helper;
- the anti-lurker side keeps Phase 1's PREP_VS_LURKER, plus a generic, table-driven unit cap, a STOP-GAP.

### 11.1 The code (race-keyed; the deployed builds untouched)

- **gary/agent/trunk.py:**
  - **Modes.** A directive has a mode (MODES, "goals" by default). An **observe** directive is re-scored at every
    belief sample, with no latch:
    - its branch_select records carry `mode`;
    - strategy_state `observe_on` / `observe_off` is written where its state changes;
    - it has no items, asks no goals and touches no placement;
    - a sample without a moment (its own state had) keeps the state before, and after 10:00 the last state holds.
  - **PREP_VS_MUTA** is registered for ("T", "Z") in observe mode. PREP_VS_LURKER keeps Phase 1's goals mode.
  - **`unit_caps(frame)`:** a directive's table's `unit_caps` meta, by the race's names and the minute, applies while
    that directive is engaged (a goals one started, still active or done; an observe one taking) and none of its
    `unless_active` siblings is. None applies before the table's first minute; after its last, the last minute's
    holds. Without the option, or without directives (every other matchup), it gives {}.
  - `cap_refused()` writes a trunk `unit_cap` record, once per unit and cap value.
- **gary/agent/selector.py:** a table's `own_state` of kind "ring" (its first building, then its unit against the
  town halls) is the cell's "a", counted from the player's own units as train/pro_branch.py ring_position counts the
  pros'. `done()` is true at the ring had, and `state_of` builds it back for re-querying.
- **gary/agent/macro.py plan:** a decision of a capped unit already at the cap is passed over, "the trunk's cap for
  this minute (cap, directive)" among the decision's reasons.
- **Option `trunkcaps`** (gary/agent/manifests.py): the trunk with its caps on (the trunk itself if not on yet).
  - The STOP-GAP entry "The trunk's unit caps" is in AGENTS.md.
  - TRUNK's tables are now the pinned files below (train/pro_branch.py `--pin`), in runs/selector like Phase 1's:
    - TvZ_T_PREP_VS_LURKER_pinned_20261128.json: chainA_20261124's cells, identical, plus `unit_caps`: Missile
      Turret 1, 4, 5, 6, 7, 7 by 5-10 minutes, the pros' 90th percentile at P(lurker first) of 0.5 or more (§7),
      `unless_active` PREP_VS_MUTA;
    - TvZ_T_PREP_VS_MUTA_pinned_20261128.json: §7's table, plus the ring's `own_state`.
- **eval/coach.py:**
  - Q2 words an observe directive's sample ("Is the anti-mutalisk read on? ... so the read is on / off").
  - Q3 adds "the trunk then" to the decisions of the units the tables watch (the ring's building and unit, a capped
    unit): each directive's latest read, with P_pro, n and the cell in words.
  - Each cap refusal is worded "held at the pros' K for this minute under the anti-lurker plan", and the minute gets
    a summary: "The trunk's cap held back N choices of ...", citing the unit_cap record.
- **Tests:** tests/test_trunk_modes.py:
  - observe re-scoring, its transitions, no goals, and the state held at the ring had;
  - the ring in the scorer and back;
  - the caps inactive, by the minute, held after, under the sibling, without the option and for another matchup;
  - the refusal's record once;
  - Q3 citing the reads and the cap.

### 11.2 The told-lurker drills, written before they run

- **The arms** (8 paired games each, side B gz1dev told the lurker style, `gz1dev+told4`):
  - **A**, with the cap: `gt1dev+noanswers+trunk+scansample+trunkcaps`, round LC311a;
  - **B**, without it: `gt1dev+noanswers+trunk+scansample`, round LN311a.
- **The games:** Phase 1's TK293a4 maps (Attitude SE 2.1, Fighting Spirit 1.4, KnockOut 1.4, Odyssey-RE 2.0), all 12
  of whose seed-4004 games across three rounds went lurker-first. Seeds 4004-4005, 30 minutes, `--gg 0`, paired by map
  and seed. No extra games if fewer go lurker-first; the counts are reported as they are.
- **Measures** (eval/answer_time.py; the Zerg's plan by the pros' rule):
  1. Games lurker-first, out of 8 per arm.
  2. Turrets ordered within 10 minutes of Lurker Aspect (games running 10 minutes past it). Bar: about 5 with the cap
     (the pros 5, quartiles 2-8), against 9-11 without (§3: 9 and 11).
  3. The lurker answer from Lurker Aspect: first detection, Siege Mode, the first Siege Tank, the first Science
     Vessel. Bar: no later with the cap, median against median, paired where both arms have the game.
  4. Coach Q3 on 2-3 of arm A's games: the turret decisions cite PREP_VS_LURKER's and PREP_VS_MUTA's reads, and the
     cap's refusals read cleanly.
- **Go / no-go for the 48-game replacement round** (noanswers+trunk+scansample+trunkcaps against gt1dev): go if 2 and
  3 hold and 4 reads cleanly; else the cause is found first.

### 11.3 The 0-game gate and the drills' results

**The 0-game gate: pass.**
- tests/test_trunk_modes.py (4), test_directives (8), test_pro_branch, parity (unchanged, not re-recorded), smoke,
  pairs, live (test_live_strategy included), trunk_faithful.
- tests/test_matchups.py in all 6 matchups (TvZ, ZvZ, TvT, PvT, PvZ, PvP), twice:
  - with the default playing builds;
  - with `gt1dev+noanswers+trunk+scansample+trunkcaps`, `gz1dev+trunk` and `gp1dev+trunk`, run again after the fix
    below.
  - No crash or stall in any. Where there is no table or belief, the trunk says "not enough evidence" and plays on.

**A fix found by the first arm-A round (LC311a), before any measure was read:**
- In 6 of its 8 games the muta read came on at 2:31 and never went off, so the cap never bound. LC311a's 8 games are
  identical to arm B's, move for move.
- The cause: once Gary's ring stood (6:31 in KnockOut's seed-4004 game), the table had no moment. The observe mode
  held the read's last state, "on", while the belief turned lurker-first (P 0.92 by 8:31).
- The fix (gary/agent/trunk.py, gary/agent/selector.py `last_moment`): a sample without a moment is read at the cell
  one step short of it (the ring one turret short), so the read keeps following the belief. The record carries
  `own_state_had`.
- Arm A was played again as **LC311b**. Arm B (LN311a) stands: without the cap the read changes nothing in play.

**The drills: LC311b (with the cap) against LN311a (without it), gz1dev told the lurker style.**

| | With the cap (LC311b) | Without (LN311a) | Pros |
|---|---|---|---|
| Lurker-first games (the pros' rule) | 6 of 8 (both Odyssey games went hydralisks) | 6 of 8, the same | |
| Turrets ordered from 4:00 to 10 min after Lurker Aspect, median (each game) | 7 (4, 5, 7, 7, 8, 9) | 7 (4, 5, 7, 7, 8, 9), each game the same | 5 (2-8) |
| First detection / first ComSat | +44 / +99 s | +44 / +99 s | +34 s |
| Siege Mode / the first Siege Tank | +248 / +237 s (never in 1 of 6) | the same | +174 / +157 s |
| The first Science Vessel | +300 s (never in 2 of 6) | the same | +256 s |

- **The cap bound in 2 games**, each after the 10-minute window:
  - Attitude seed 4004: 17 refusals at 18:49-29:57 (7 turrets, the table's last minute held);
  - Odyssey seed 4004, a hydralisk game: 1 refusal at 10:31.
- **Why it didn't act in the window:**
  - Lurker Aspect came at 4:55-5:35. PREP_VS_LURKER started in only 3 of the 6 lurker-first games, at 7:31, 8:31 and
    9:01, and never in the other three.
  - The belief stays low long after the tech: P(lurker first) 0.03-0.07 to 7:00 in Attitude seed 4005, 0.16-0.48 to
    10:00 in Fighting Spirit seed 4004. In Attitude seed 4004, Gary saw the Hydralisk Den and Lair at 5:54 and a
    Lurker at 6:57; the belief read 54% lurkers at 7:31.
  - Gary's turrets come at 6:10-6:52 under the muta read (P_pro 0.96 and 0.73, P(spire first) 0.5-1.0), as the
    pros' do in that cell.
- **The answers:** no later with the cap. They are identical in every lurker-first game.
- **Coach Q3** (Attitude seed 4004 at 6 and 18 minutes, Odyssey seed 4004 at 10, and Q2 at 7:36):
  - every turret decision cites both reads, with P_pro, n and the cell in words: "the anti-lurker plan not started
    (... lurkers first rated 0%-20% likely ...); the anti-mutalisk read on (... the pros 96% of 401 games ...)";
  - the cap's refusal reads "The trunk's cap held back 1 choice of Missile Turret: at most 7 Missile Turrets by 10:00,
    the table's last minute, held after, the pros' 90% quantile while the anti-lurker plan runs and the anti-mutalisk
    read is off";
  - Q2 words the observe read: "Is the anti-mutalisk read on? ... So the read is off".
  - After the spot check, "by minute 10" was reworded as "by 10:00, the table's last minute, held after".

### 11.4 Verdict

**No-go for the 48 as written: bar 2 is not met.** Turrets are 7 with the cap, not about 5.
- The cause is found: it isn't the cap. The cap binds and records cleanly, but it can only act once PREP_VS_LURKER is
  engaged, and the belief reads lurkers 2-5 minutes after the tech, or not at all. By then the turrets stand.
- Without answers.py, the turrets are 7 (4-9) against the pros' 5 (2-8), inside the pros' quartiles. §3's drills had
  9-11 under the earlier builds.
- What is left is the belief's lag after the lurker tech is seen (54% a minute after a Lurker is seen), and the answer
  that comes late with it (Siege Mode +248 s against the pros' +174 s).
- **For the user's call:**
  - A: the 48-game replacement round without the cap (`noanswers+trunk+scansample`, the cap parked: it neither moved
    nor hurt anything in-window);
  - B: the 48 with the cap as it is;
  - C: the belief's lag first, 0 games: what the belief misses between the Den, the Lurker and its sample, against
    the pros' read by 6:30.

## 12. The plan belief's lag in the told-lurker drills: the audit (2026-11-28; 0 games)

The user's option C (§11.4). In LC311b the trunk read lurkers 2-5 minutes after Lurker Aspect, or not at all. This
section separates the lag into an input-parity bug, a scouting gap and the model's own response. Read only: no code or
model was changed.

The method (scratch scripts, outputs in runs/t17/, not in the repository), on LC311b's games:
- each replay re-simulated through the training pipeline (macro_dataset's `run_resim` and `game_arrays`, then
  `plan_features`);
- scored with the pinned belief (runs/plan_belief/TvZ_T_20261123-212915: no sighting inputs, 171 features, 27 maps);
- compared at every 30-s sample with the odds play recorded (the trunk's plan_belief records), and with the same model
  on the true view (every Zerg unit: the ceiling).

### 12.1 The timelines (6 lurker-first games; times m:ss, the Zerg's from its commands)

| Game | Lair / Den / Lurker Aspect | Gary first saw the Den / a Hydralisk / a Lurker (re-sim view) | Scans before 10:00 | P(lurker first) in play at 6:01 / 7:01 / 8:01 / 9:01 / 10:01 |
|---|---|---|---|---|
| Attitude 4004 | 3:34 / 4:08 / 5:01 | 5:54 / 6:51 / 6:58 | 5:53, 6:57, 7:05 | 0.15 / 0.58 / 0.48 / 0.49 / 0.61 |
| Attitude 4005 | 3:20 / 4:42 / 5:35 | 6:57 / 6:57 / 7:55 | none | 0.03 / 0.46 / **0.42** / 0.62 / 0.57 |
| Fighting Spirit 4004 | 3:36 / 4:25 / 5:08 | 5:25 / 5:28 / 10:23 | 5:24 (2), 7:56, 8:03 | 0.30 / 0.29 / 0.16 / 0.48 / 0.42 |
| Fighting Spirit 4005 | 3:21 / 4:14 / 4:55 | never / 6:03 / 7:52 | none | 0.06 / 0.20 / **0.09** / **0.34** / 0.77 |
| KnockOut 4004 | 3:49 / 4:55 / 5:34 | 6:12 / 18:08 / 7:48 | 6:11, 7:42, 7:46, 9:38, 9:54 | 0.06 / 0.33 / 0.92 / 0.93 / 0.96 |
| KnockOut 4005 | 3:53 / 4:03 / 4:58 | 19:46 / 7:43 / 8:53 | none | 0.03 / 0.03 / 0.15 / 0.59 / 0.57 |

Before Gary sees any lurker tech the belief sits at 0.03-0.07, the prior (spire first 0.85-0.96).

### 12.2 (a) Play against training: one parity bug, race-agnostic

- **What matches:** PlanMemory (one look a second, the gaps repeating the last), `plan_features` (EXTRA_TYPES with the
  Lurker egg 97, the 30/90/180-s and ever windows, the first-seen seconds and FIRST_CAP), and the map category.
  - In 87 of the 96 samples of the 6 games, play's P(lurker first) equals the re-simulated row's within 0.02. The 9 others are all in two games, after a Lurker is first in sight.
  - Every first sight of a building matches within a second (play's "seen" records against the re-simulation: Lair,
    Den, Spire).
  - The map: Attitude, Fighting Spirit and KnockOut are among the model's 27 maps in both; Odyssey-RE 2.0 is "other"
    in both.
  - With the map read as "other", P(lurker first) would be about 0.1-0.3 higher. It isn't read that way, in play or
    offline.
- **What doesn't: burrowed and cloaked units.**
  - The re-simulator, which makes every dataset, counts an enemy unit as seen when its sprite is in the player's
    sight (resim/gary_resim.cpp print_snapshot: `visibility_flags` alone).
  - Play shows a cloaked or burrowed unit only to a player who detects it (env/gary_env.cpp visible_to:
    `vis &= detected_flags | owner`).
  - A burrowed Lurker in sight is in the training data's "seen" whether or not anything detects it.
  - The gaps are where a Lurker was first in sight burrowed:
    - Fighting Spirit 4005: play 0.09 at 8:01 and 8:31, the re-simulated view 0.86, after a Lurker in sight at 7:52;
      play reaches 0.78 at 9:31;
    - Attitude 4005: 0.42 against 0.68 at 8:01, a Lurker at 7:55;
- **What the pros' data holds because of it:** in their lurker-first games at 6:00-7:30, the rows with a Lurker ever
  seen (2,534, both eras) have one in sight right now in 72%, and in sight for a median 20 s of the last 90
  (quartiles 9-40). Burrowed lurkers in range count. Play sees a Lurker for the seconds a scan or a detector shows it.
- **Race-agnostic:** every dataset the re-simulator feeds reads `seen` this way, in every matchup:
  - the macro model's enemy inputs, the critics', the plan belief's, the sighting states and the placement data's;
  - burrowed Zerg units (Lurkers, burrowed Drones, Zerglings, Hydralisks), Spider Mines, Dark Templar, Observers,
    Arbiter-cloaked units, cloaked Wraiths and Ghosts.
  - Play sees each of them only once detected.

### 12.3 (b) Scouting, against the pros (137 modern lurker-first games; from Lurker Aspect, the Zerg's median 4:33)

| | The pros: seen in, median | Gary (6 games) |
|---|---|---|
| Hydralisk Den | 119 of 137, +59 s | 4 of 6 by 10:00: +16, +37, +53, +82 s; the other two only at 19:46 or never |
| Lair | 116 of 137, +62 s | with the Den in the same 4 |
| Hydralisk | 113 of 137, +65 s | 6 of 6: +20 to +190 s |
| A Lurker (counted as the data counts it, burrowed included) | 125 of 137, +115 s | +117, +140, +134, +177, +235, +315 s |

- Where Gary scouted the Den it saw it about when the pros do.
- In two games (Fighting Spirit 4005, KnockOut 4005) it never saw the Den or the Lair by 10:00: no scan and no look at
  the main.
- Its Lurker sightings come later than the pros', and more of them only once a scan reveals one.

### 12.4 (c) The model's own response

- **On the pros' rows** (the pinned model, in-sample: it was fit on every game), P(lurker first) in lurker-first
  games, median:
  - with a Den and Lair seen by then: 0.58-0.66 at 6:00-7:30;
  - with a Lurker or its egg seen: 0.93-0.96;
  - with none of them: 0.22-0.40.
- **On Gary's rows** it is lower for the same sightings:
  - Den and Lair seen: 0.15 (Attitude 4004, 6:01) and 0.30 (Fighting Spirit 4004, 6:02);
  - a Lurker seen: 0.55-0.59 (Attitude 4004, 7:03-7:31).
  - Even with a Lurker kept in sight over the last 10, 30 or 60 s, Attitude 4004's row at 7:31 reads 0.59.
- **What holds it down** (each type removed from Gary's view at the sample):

| Game and sample | P(lurker first) | Removed and P rises | Removed and P falls |
|---|---|---|---|
| Attitude 4004, 6:01 | 0.15 | Zergling +0.11, Hatchery +0.08, Overlord +0.06 | Hydralisk Den -0.12, Lair -0.07 |
| Attitude 4004, 7:31 | 0.55 | Overlord +0.11, Hatchery +0.08, Creep Colony +0.03 | Lurker -0.37, Hydralisk Den -0.12 |
| Fighting Spirit 4004, 7:31 | 0.21 | Zergling +0.09, Drone +0.05, Overlord +0.03 | Hydralisk Den -0.17, Hydralisk -0.07, Lair -0.06 |

- Gary's thin view (2 Zerglings, 1-2 Hatcheries, 3 Overlords) reads as the spire-first prior. The tech it saw moves
  the odds less than in the pros' fuller views.
- Even the true view (every Zerg unit) reaches 0.5 only about 60-120 s after Lurker Aspect. The research is no input;
  the Den, the Lair, the Hydralisks and the eggs are.

### 12.5 The root cause, and the fix options (for the user's call; none taken)

**Root causes, in order of size:**
1. **Model and prior (c).** With Gary's thin view the pinned belief stays near the spire-first prior even after the
   Den, the Lair or a Lurker is seen: 0.15-0.59 where the pros' rows read 0.58-0.96.
   - Part of that is (a): the pros' training rows show lurkers in sight for long stretches, burrowed ones included,
     and Gary's view never does.
2. **The parity bug (a):** cloaked and burrowed units in every dataset, undetected. It explains the two largest
   play-against-training gaps (0.77 and 0.26 points for 30-90 s after a Lurker is first in sight). It affects every
   matchup and every model on `seen`.
3. **Scouting (b):** in 2 of 6 games no Den or Lair was seen by 10:00. Elsewhere Gary saw the Den with the pros
   (+16 to +82 s, the pros +59 s).

**Fix options:**
- **A. The parity fix, race-agnostic, 0 games.**
  - The re-simulator writes a detected view beside its sight view: `seen_detected`, a cloaked or burrowed unit
    counted only for a player who detects it, as env/gary_env.cpp does. `seen` stays as it is, so the existing
    datasets and models keep loading.
  - Then, for TvZ: re-simulate the modern and old games (about 2 h at 8 workers, the cwal pack's 2,600 games in
    about 15 min), rebuild the macro dataset's seen, the sightings, and refit the plan belief with the detected view.
    Re-measure this audit's rows: play against training within 0.02 everywhere, and the pros' P(lurker first) with
    a Den and Lair seen on the detected view.
  - Then decide per model (macro, critics, placement) whether to rebuild on the detected view. Every matchup has
    burrow or cloak.
- **B. The belief's inputs** (after A, and if (c) remains):
  - the counts of a thin view weighed against the plan's tech: the sighting states (the model with `--sightings`,
    whose odds built the trunk's tables while play's pinned model has none);
  - or the Den with a Lair as the tech's own input.
  - Measured on held-out pros and on these 6 games' rows. 0 games.
- **C. Scouting:** a look at the main by about 5:00 when none has been made (scansample's scans in the two blind
  games came at 10:53 and 11:39). This is a play change, measured in games; it is the last of the three to try.
- **Recommended:** A first. It is a bug in the data every learned layer reads, and it is race-agnostic. Its re-measure
  tells how much of (c) is left.

## 13. Fix A + B: the detected view, the belief refitted, the re-audit (2026-11-28; 0 games)

The user's go on §12.5's A and B, strictly 0 games. The deployed builds, TRUNK's pinned belief and parity are
untouched.

### 13.1 Fix A: the re-simulator's detected view (race-agnostic)

- **resim/gary_resim.cpp** print_snapshot writes `seen_detected` beside `seen`: a cloaked or burrowed enemy unit is
  counted only for a player who detects it, the rule of env/gary_env.cpp's visible_to
  (`vis &= detected_flags | owner` when `u_cloaked || u_requires_detector`). `seen` is unchanged.
- The binary was rebuilt (resim/build.bat). On a modern TvZ game its `seen`, units and commands are identical to the
  stored dataset's; `seen_detected` differs in Lurkers alone, in 21 of 718 rows.
- **ingest/macro_dataset.py** game_arrays keeps `seen_detected` in a game's arrays when the simulator writes it.
- **train/plan_belief.py** has `--view sight|detected` (default sight, the old behavior): `seen_of()` reads the
  chosen array and leaves out a game whose dataset lacks the detected view (counted and printed). The saved model and
  the report record their view; `--gary` scoring reads the model's.
- **The sightings needed no rebuild:** ingest/sighting_dataset.py re-plays through gary.env (`Game.scenario`) and
  filters by visible_to (ingest/response_dataset.py `Seen`), so its states were already the detected view. The
  all-era data/interim/sightings/TvZ_T.npz was reused.
- **tests/test_resim_detection.py:** one modern replay of each of the 6 matchups and LC311b's Fighting Spirit 4005,
  every 30 s from 4:00 to 12:00, for each player:
  - `seen_detected` <= `seen` type by type;
  - `seen_detected` equals play's view (gary.env's units visible_to the player) type by type, the turret subunits
    aside (#50);
  - only cloakable or burrowing types ever differ.
  - Passes in all 7. Player-frames with an undetected unit in sight: TvT 9, PvT 10, PvP 8, TvZ 1, ZvZ 0, PvZ 0. The
    drill has its two burrowed Lurkers at 8:00, seen 2, detected 0.
- **The rebuild:** TvZ's macro dataset, both eras, 16,553 games, 0 failed, 40 min at 12 workers
  (`python ingest/macro_dataset.py --matchup TvZ --force`).

### 13.2 Fix B: the belief refitted on the detected view, in two variants

Both are cross-fitted over both eras (`--oof --oof-all`) and saved (`--save`). They are not pinned.
- **V1**, the detected view without sighting inputs: runs/plan_belief/TvZ_T_V1det_20261128.
- **V2**, the detected view with them (`--sightings`, the features play's SightingState computes):
  runs/plan_belief/TvZ_T_V2detsight_20261128.

**Gate 1's guardrails** (held-out modern samples; the tech part, "other" left out, as plan_belief reports it):

| | 4:00 Brier / ECE | 6:00 | 8:00 | Model - floor, tech, at 6:00 / 8:00 |
|---|---|---|---|---|
| Before (the sight view + sightings, TvZ_T_oofall_20261128) | 0.121 / 0.022 | 0.069 / 0.012 | 0.036 / 0.006 | -0.046 / -0.072 |
| V1 | 0.123 / 0.024 | 0.071 / 0.011 | 0.036 / 0.008 | -0.045 / -0.072 |
| V2 | 0.121 / 0.021 | 0.068 / 0.012 | 0.036 / 0.006 | -0.046 / -0.072 |

- At 4:00 every variant is at the floor (+0.002, its interval over 0), as before: nothing tells the tech that early.
- **Unlooked, the base rate:** with the main not looked at, mean P(lurker first) against the lurker-first share is:
  - 0.064 / 0.059 (4:00), 0.064 / 0.060 (6:00) and 0.037 / 0.038 (8:00) for V1;
  - 0.062 / 0.059, 0.061 / 0.059 and 0.035 / 0.039 for V2.
  - No variant reads lurkers from an unlooked view.
- **PREP_VS_LURKER's starts on the pros** (the pinned table, latched, each variant's cross-fitted odds;
  train/directive_labels.py):

| | False starts in modern spire-first games | Starts in lurker-first games, from Lurker Aspect |
|---|---|---|
| Before | 31 of 2,204 (1.4%) | 96 of 137 (70%), median +118 s |
| V1 | 39 (1.8%) | 95 (69%), +115 s |
| V2 | 37 (1.7%) | 97 (71%), +117 s |

On the pros' own data the detected view changes almost nothing: their lurkers are mostly seen detected or for long.

### 13.3 The re-audit on LC311b's 6 lurker-first games

**Parity:**
- The pinned model on the re-simulated **detected** view equals play's recorded P(lurker first) within 0.02 in **96
  of 96** samples (largest gap 0.018). On the sight view it is 87 of 96.
- §12's gaps were the sight view's: Fighting Spirit 4005 at 8:01 reads 0.86 on it and 0.08 detected (play 0.09);
  Attitude 4005 0.68 and 0.43 (play 0.42).

**P(lurker first) at 6:00 / 7:00 / 8:00 / 9:00 / 10:00** (play, the pinned model / V1 / V2 on the detected view):

| Game (Lurker Aspect) | 6:00 | 7:00 | 8:00 | 9:00 | 10:00 |
|---|---|---|---|---|---|
| Attitude 4004 (5:01) | 0.15 / 0.15 / 0.17 | 0.58 / 0.64 / 0.71 | 0.48 / 0.56 / 0.65 | 0.49 / 0.61 / 0.64 | 0.61 / 0.70 / 0.76 |
| Attitude 4005 (5:35) | 0.03 / 0.05 / 0.04 | 0.46 / 0.40 / 0.38 | 0.42 / 0.41 / 0.34 | 0.62 / 0.68 / 0.62 | 0.57 / 0.66 / 0.62 |
| Fighting Spirit 4004 (5:08) | 0.30 / 0.34 / 0.50 | 0.29 / 0.32 / 0.41 | 0.16 / 0.23 / 0.31 | 0.48 / 0.83 / 0.80 | 0.42 / 0.54 / 0.55 |
| Fighting Spirit 4005 (4:55) | 0.06 / 0.08 / 0.07 | 0.20 / 0.18 / 0.21 | 0.09 / 0.07 / 0.11 | 0.34 / 0.29 / 0.31 | 0.77 / 0.83 / 0.86 |
| KnockOut 4004 (5:34) | 0.06 / 0.07 / 0.06 | 0.33 / 0.31 / 0.42 | 0.92 / 0.92 / 0.90 | 0.93 / 0.93 / 0.90 | 0.96 / 0.98 / 0.95 |
| KnockOut 4005 (4:58) | 0.03 / 0.03 / 0.03 | 0.03 / 0.03 / 0.04 | 0.15 / 0.17 / 0.18 | 0.59 / 0.68 / 0.68 | 0.57 / 0.68 / 0.66 |

**The trunk, re-played on these odds** (the pinned tables; the own state and the looked split as play recorded them):

| | PREP_VS_LURKER starts | The cap could bind from | Turret orders it would refuse |
|---|---|---|---|
| The pinned model (play) | 3 of 6: 7:31, 8:31, 9:01 | 7:31, 8:31, 9:01 | 0 |
| V1 | 4 of 6: the same, and Fighting Spirit 4004 at 7:31 | 7:31-9:03 | 0 |
| V2 | 4 of 6: the same as V1 | 7:31-9:03 | 0 |

- Gary's turrets in the window come at 6:01-7:00 in five of the games, before any start: Attitude 4004 6:07-6:59,
  Fighting Spirit 4004 6:01-6:58, KnockOut 4005 6:44-6:48. No variant lets the cap bind before them.
- **The Den-and-Lair input** isn't called for. Both are inputs already; with them seen V2 reads 0.17-0.50 where the
  pinned model read 0.15-0.32. What holds the odds down is how little else of the Zerg Gary sees (§12.4), and that
  is the same in every variant.

### 13.4 Verdict

- **Fix A: keep it.**
  - It is a real, race-agnostic bug, now closed at the source, with its test. Play and training agree in 96 of 96
    samples.
  - The binary, the TvZ dataset with `seen_detected`, and `--view` are ready. Other matchups get the view as their
    datasets are rebuilt.
  - Which models move to the detected view (the macro model's seen inputs, the critics, placement) is a per-model
    call, each with its own check.
- **Fix B: a small, honest gain, not the fix for the lurker lag.**
  - V2 is calibrated as before, its unlooked reads at the base rate, its false starts on the pros 1.7% (1.4% before).
  - On the drills it reads lurkers 0.05-0.32 higher after 7:00 in 4 of 6 games. It adds one start (4 of 6) and moves
    no turret.
  - Pinning V2 into TRUNK is the user's call; this section recommends it only together with the next step, since
    alone it doesn't change the drills' measure.
- **Why the cap still can't act in the window:**
  - Even on the pros' own data, the latched PREP_VS_LURKER starts a median +115-118 s after Lurker Aspect.
  - Gary's turrets in these games come at +51 to +118 s.
  - A belief-gated cap is too late even at the pros' speed. The turrets are the macro model's answer to the spire
    prior (P(spire first) 0.85-0.96 to 6:00).
- **Options for the user's call:**
  - **a.** Accept the turret count: 7 against the pros' 5 (2-8), within their quartiles. Run the 48 without the cap,
    §11.4's option A.
  - **b.** Scouting (§12.5 C, games): a look at the main by about 5:00. The unscouted games (Fighting Spirit 4005,
    KnockOut 4005) saw no Den or Lair by 10:00.
  - **c.** Pin V2 with a or b.
- **Recommended:** a, with V2 pinned (a 0-game change, its 8 drills to confirm nothing moves); b as the next lever
  for the lurker answer's timing.

## 14. Retiring answers.py from gt1dev: V2 pinned, the 48-game replacement round (2026-11-28)

The user's option 1 after §13: V2 is pinned as the trunk's belief and the cap stays off (`trunkcaps` stays in the code,
off by default). Then §6's whole-replacement round runs. gt1, gz1, gp1 and the default gt1dev are unchanged; the fold
into gt0.57dev waits on these results.

### 14.1 The pin (0 games)

- **gary/agent/manifests.py TRUNK:** the TvZ Terran belief is runs/plan_belief/TvZ_T_V2detsight_20261128/model.pkl.
  The shadow option keeps Phase 1's TvZ_T_20261123-212915.
- **gary/agent/trunk.py BeliefProvider.update** now passes the sighting states to a model fit with them:
  `odds(row, map, feats if model.sightings else None)`. These are SightingState's features at the sample,
  scansample's state with its scans, as ingest/sighting_dataset.py built them for training.
  - Before, the pinned model had none, and a model with them would have read NaN for all 14.
  - tests/test_trunk_modes.py `test_belief_passes_the_sighting_states`.
- **Play against training, one check game** (eval.match: `gt1dev+noanswers+trunk+scansample` against
  `gz1dev+told4`, Attitude SE 2.1, seed 4004, 12 minutes; runs/t20/check):
  - V2 in play against V2 offline on the same replay (the detected view through plan_features, the sighting states
    from sighting_dataset's job): within 0.02 in 11 of 16 samples, the largest gap 0.054;
  - the plan_features half matched in 96 of 96 (§13);
  - the rest is the sighting state: after Gary's 6:00 scan of the main, play's state recorded its last look's cover
    as 0.0, the replay's as 0.66 (its scans inferred from the Comsat's energy).
  - That is a play-against-replay difference in the sighting states, left for a later look. The belief moves the
    same way in both.
- **The tables are kept:** rebuilt on V2's odds, the lurker table's cells with 25 games or more differ from the pinned
  ones by a mean 0.012 (84% within 0.02, at most 0.12), the muta table's by 0.018 (63%, at most 0.15). That is the
  size of §9's table refresh. The trunk keeps the pinned tables the drills ran on.

### 14.2 The round, written before it runs

- **Arms** (paired by map and seed; against gz1; the 8 ladder maps × seeds 4004-4009 = 48 games each; 30 minutes;
  `--gg 0`):
  - **A**, the replacement: `gt1dev+noanswers+trunk+scansample` (answers.py off, the trunk with V2, no cap), round
    RA314a;
  - **B**, the control: `gt1dev` on today's code, round RB314a.
- **Measures**, A against B, with the modern pros where they have one:
  1. **The paired score** (eval/paired.py `--grade all`: supply, critic, critics; the 90% interval) and W/L/time.
     Bar: not measurably worse, the interval's floor above -0.08 (48 games' MDE about ±0.08).
  2. **Against the Spire** (spire-first games, eval/answer_time.py and §8.1's mineral-line count, from the Spire's
     order):
     - an Engineering Bay by +150 s: at least 90%;
     - the first turret's median: within 30 s of the pros' +96 s;
     - turrets by +300 s: 6-10;
     - settled mineral lines with a turret by +150 s: not below B's;
     - turrets by a mineral line: reported;
     - SCVs lost at 6-12 minutes (a replay pass: the re-simulated SCV count's drops): not measurably more than B's.
  3. **Against lurkers** (any lurker-first games): turrets within 10 minutes of Lurker Aspect; first detection, Siege
     Mode, the first Siege Tank, the first Science Vessel. Reported against B and the pros; few games expected (gz1
     goes lurker-first in about 10%).
  4. **Guardrails:**
     - eval/gap_windows.py (`--group all`, `macro`, `fight`): the paired gap no worse beyond its interval;
     - eval/alone.py: fighters dying alone and attacks' late arrivals, no worse.
  5. **Coach Q2 and Q3** on 4 of A's games at 6, 8 and 10 minutes (runs/t20/q3_review.txt):
     - no decision "chosen by a fixed rule" of answers.py;
     - the trunk's reads cited with the belief, P_pro and n.
- **Go / no-go for the fold** (noanswers+trunk+scansample into gt1dev, gt0.57dev): go if 1 and 2's bars hold and 4
  shows no regression; 3 and 5 are reported. The fold itself waits on the user.

### 14.3 The gate and the round's results

**The 0-game gate passed:**
- test_resim_detection, test_trunk_modes (with the belief's sighting states), test_trunk_faithful, test_directives,
  test_pro_branch, smoke, pairs and live (test_live_strategy included);
- parity, unchanged (not re-recorded);
- tests/test_matchups.py in all 6 matchups with the default builds and with `gt1dev+noanswers+trunk+scansample`,
  `gz1dev+trunk` and `gp1dev+trunk`.

**The round:** RA314a (A, the replacement) against RB314a (B, gt1dev), 48 paired games each against gz1.

**1. The paired score** (eval/paired.py, B's rounds as the baseline; RA314a minus RB314a, 90% interval):

| Grade | B (gt1dev) | A (replacement) | A - B |
|---|---|---|---|
| supply | 0.438 | 0.448 | +0.010 [-0.057, +0.078] |
| critic | 0.370 | 0.473 | +0.103 [+0.005, +0.206] |
| critics | 0.285 | 0.359 | +0.074 [-0.009, +0.163] |

- eval/paired.py prints the difference as baseline minus candidate. Its supply line, "B - A -0.010 [-0.078, +0.057]",
  is the same result.
- W / L / time: A 0 / 9 / 39 (at time: T ahead 16, even 13, Z ahead 10); B 2 / 8 / 38 (T ahead 12, even 16, Z ahead
  10).
- Bar (not measurably worse): **holds**. Supply is even, and the critics put A ahead.

**2. Against the Spire** (A 38 spire-first games, B 39; times from the Spire's order; the pros: §8.1's modern games):

| Measure | A | B | Pros | Bar | Holds |
|---|---|---|---|---|---|
| An Engineering Bay by +150 s | 100% | 100% | 98% | at least 90% | yes |
| The first turret, median | +69 s | +69 s | +96 s | within 30 s of the pros' | yes (27 s) |
| A turret by +150 s | 89% | 95% | 94% | | |
| Turrets by +300 s, median (quartiles) | 10 (8-13) | 10 (7-12) | 8 (6-10) | 6-10 | yes (at the edge) |
| Settled bases with a turret by their minerals at +150 s | **74%** (43 of 58) | 85% (50 of 59) | 88% | not below B's | **no** |
| Turrets by a mineral line / of those on a workers' lane | 49% / 37% | 61% / 25% | 44% / 43% | reported | |
| By the minerals before / after seeing a Spire or Mutalisk | 54% / 47% | 59% / 62% | 47% / 45% | reported | |
| SCVs lost at 6-12 minutes (re-simulated SCV count's drops), mean | 4.5 | 3.8 | | not measurably more | yes: +0.8 [-1.0, +2.8] |

- The miss is the ring's coverage. B's 85% is answers.py's ring, its scripted turret by each mineral line, which A
  retires. A's turrets stand as the pros' do (49% by a line against the pros' 44%; B 61%), and fewer of the settled
  lines have one by +150 s.
- The difference is 11 points on about 58 bases a side, about 1.5 standard errors.
- The outcome the coverage guards, SCVs lost to the mutalisks at 6-12 minutes, isn't measurably different.

**3. Against lurkers** (4 lurker-first games a side, too few to judge):

| | A | B | Pros |
|---|---|---|---|
| Turrets within 10 min of Lurker Aspect, median | 7 (n 4: 7, 7, 7, 10) | 6 (n 3: 3, 6, 6) | 5 |
| First detection / first ComSat | +130 / +210 s | +143 / +200 s | +34 s |
| Siege Mode / the first Siege Tank | +196 / +156 s | +196 / +138 s | +174 / +157 s |
| The first Science Vessel | +286 s (never in 1 of 4) | +282 s | +256 s |

**4. The guardrails:**

| Measure | A - B, 90% interval |
|---|---|
| Paired gap, all (eval/gap_windows.py; lower is nearer the pros) | -0.015 [-0.056, +0.025] |
| Paired gap, macro | -0.021 [-0.084, +0.037] |
| Paired gap, fight | -0.007 [-0.038, +0.031] |

- No window is worse beyond its interval: the largest is 20-25 minutes, +0.025 all and +0.024 macro, both inside it.
- eval/alone.py: fighter deaths alone 15% (A) and 16% (B); fighter samples alone at 5-20 min 0.046 and 0.042; late
  arrivals per attack 0.10 and 0.11.
- No regression.

**5. Coach Q2 and Q3** (runs/t20/q3_review.txt: A's seed-4004 games on Attitude, Colorless Fate, KnockOut and Radeon
at 6, 8 and 10 minutes, 207 lines):
- no decision "chosen by a fixed rule": B's Q3 on two of the same games at 6 and 8 minutes has 3, answers.py's;
- 56 decisions on the trunk's watched units cite its reads: the lurker plan and the muta read, each with P_pro, n and
  the cell in words.
- Every build decision of A's is the build model's.
- Q2 words the muta read, e.g. "Is the anti-mutalisk read on? In 706 pro games in the same spot (mutalisks first
  rated 80%-100% likely, the Zerg main scouted, fewer Missile Turrets than bases, between 5:30 and 6:30) ... so the
  read is on".

### 14.4 Verdict

**As written, one bar misses:** the settled mineral lines with a turret by +150 s, 74% against gt1dev's 85%. Every
other bar holds:
- the paired score, even by supply and better by the critics;
- the Engineering Bay, the first turret, turrets by +300 s;
- SCVs lost, not measurably more;
- the gap windows and eval/alone.py with no regression;
- Q3 with no fixed-rule decisions and the trunk cited.

The missed bar compares against answers.py's scripted ring, the thing retired. The pros cover 88% with fewer of
their turrets by the lines, and the SCVs it protects are unchanged.

**For the user's call:**
- **a.** Fold as is (gt0.57dev). The coverage bar is read as answers.py's own artifact, and the outcome is held.
- **b.** The coverage first, 0 games: why A's lines go uncovered at +150 s. The placement model's mineral side in
  spire-first games, and whether the macro's turrets come in the bases settled late. Then fold.
- **c.** A second 48 (seeds 4010-4015) for the coverage measure alone. At 74% against 85% on about 58 bases, a
  second 48 would tell whether the miss is real.
- **Recommended:** b. It is 0 games, and it tells whether a or c follows.

## 15. Closing Phase 2: the fold (gt0.57dev), the scan-cover fix, the early G4 check (2026-11-29)

The user's call after §14: fold noanswers, the trunk (V2 pinned) and scansample into gt1dev as gt0.57dev; fix the
sighting states' scan-cover residual (§14.1); a short read of the 15 uncovered mineral lines (§14.3); then the early
G4 check (§G4, 24 games). gt1, gz1, gp1, gz1dev and gp1dev are unchanged, and parity was not re-recorded.

### 15.1 The scan-cover residual: two causes, both fixed (1 check game, replayed)

§14.1's play-against-replay gap was the sighting states' main cover after Gary's 6:00 scan: 0.0 in play against 0.66
offline. A trace of both on the check game (Attitude SE 2.1, seed 4004) found two causes:
- **When the sample is read.** The offline job (ingest/sighting_dataset.py) looks at the sample's own frame, then
  reads the features. Play read them when the belief's row for that second came in, about 20 frames later.
  - A scan's point is an eye for SCAN_LASTS (168 frames) after its order, but the game shows the sweep about 208
    frames (measured on the replay: the main's buildings in sight +2 to +208 frames).
  - So a look at +168 to +208 frames finds the buildings with no eye: cover 0.0, and that record replaces the scan's.
    Both sides do it; play's later read landed past the cut (8,660 against the scan's 8,480), the data's 8,640
    didn't.
  - **Fix:** SightingState keeps the features as of each sample's frame (keep_at, features_at: the state after every
    look at or before it), and the trunk reads those (gary/policy/sightings.py, gary/agent/trunk.py).
- **Which scans.** Play's state had only scansample's own scans; the data's has every scan command of the replay. The
  detection rule's two lurker scans at 6:57 and 7:05 looked at the natural in the data (cover 0.49) and not in play
  (0.0, the same overwrite).
  - **Fix:** the motor records every scan it orders (motor.py `scans`), and both sighting states (scansample's and the
    trunk's own) read that list.
- **Not changed:** the data's semantics (SCAN_LASTS, the overwrite by a zero-cover look) are what V2 was trained on, so
  they stay; a rebuild with the sweep's real length would mean a new sighting dataset and a refit (a follow-up).
- **Tests:** tests/test_trunk_modes.py `test_sighting_features_kept_as_of_the_sample`,
  `test_sighting_states_get_every_scan_gary_ordered`, and `test_belief_passes_the_sighting_states` (reads at the
  sample's frame).
- **The check game, replayed** (the same seed; the plan_belief record now carries its 14 sighting features and
  sample_f):

| | Before (§14.1) | The read at the sample | Plus every scan |
|---|---|---|---|
| Play's lurker odds within 0.02 of offline's (16 samples) | 11 | 12 | **15** |
| The largest gap | 0.054 | 0.054 | **0.031** |
| The main's cover at the 6:00 sample, play / offline | 0.0 / 0.66 | 0.69 / 0.66 | 0.69 / 0.66 |
| The natural's cover from 7:30, play / offline | 0.0 / 0.49 | 0.0 / 0.49 | 0.34 / 0.49 |

- What is left: the scan's point (Gary's target against the replay's minimap-rounded one, about 45 px apart) and the
  look cadence (play every 12 frames, the data every 48: the last glancing look of the scouting SCV wins in play,
  main cover 0.03 against 0.13 at 2:30-5:30). The largest belief gap left is 0.031, at 6:00.

### 15.2 Why 15 of RA314a's 58 settled lines had no turret by Spire+150 s (0 games)

A replay read of every settled base in RA314a's and RB314a's spire-first games
(runs/t21/uncovered.py, not in the repository: the base, its Command Center's order against the Spire's, the turrets by +150 s and the nearest
one's distance from the minerals, and when the line got its first turret):

| Cause | RA314a (A, 15) | RB314a (B, gt1dev, 9) |
|---|---|---|
| No turret anywhere by +150 s (the game's first came later) | 9 (in 4 games) | 5 (in 2 games) |
| of them, a Command Center ordered after the Spire, not finished by +150 s | 4 | 3 |
| Turrets by +150 s, none within 10 tiles of these minerals (nearest 11-29 tiles) | 6 | 4 |
| By base: main / natural / other | 9 / 5 / 1 | 6 / 2 / 1 |

- Every one of B's 9 uncovered lines is also uncovered in A. A's 6 more are: 2 lines whose game's first turret came at
  +153 and +170 s (just late), 1 natural behind a late Command Center, and 3 lines with turrets elsewhere, one 11.2
  tiles from the minerals (just outside the measure's 10).
- 11 of A's 15 lines got their first turret later, a median of about +190 s after the Spire.
- So the gap is mostly placement away from the line and a few seconds' lateness, not fewer turrets: A's turrets by
  +300 s are B's 10. That fits §14.3: A places by the lines as the pros do (49% against 44%), where B's ring put one
  by every line.

### 15.3 The fold: gt0.57dev

- **gary/agent/manifests.py:** gt1dev gains `+noanswers+trunk+scansample` (version gt0.57dev). The trunk's caps stay
  off (`trunkcaps` stays an option). SHADOW and TRUNK now stand before the options, which gt1dev's manifest needs.
- **Idempotent:** `trunk` keeps a trunk already on (its caps too), so `gt1dev+noanswers`, `+trunk`, `+scansample` and
  all three equal gt1dev; `+trunkcaps` only turns the caps on.
- **Checked:** gt1, gz1, gp1, gz1dev and gp1dev's manifests are identical to before; gt1dev equals the old
  `gt1dev+noanswers+trunk+scansample` but for its version.
- **answers.py** stays in gt1 only, untouched, until a promotion judges gt1dev (AGENTS.md "Answers to the enemy's plan",
  "The tech scan", "The scan sampler"; docs/RACES.md; docs/CONTROL.md).
- **The gate on gt0.57dev passed** (runs/t21/suite.log): test_resim_detection, test_trunk_modes, test_trunk_faithful,
  test_directives, test_pro_branch, test_intent_pipe, smoke, pairs, live (test_live_strategy included), parity
  (unchanged, not re-recorded), and tests/test_matchups.py in all 6 matchups with the playing builds and with gt1dev,
  gz1dev and gp1dev.

### 15.4 The early G4 check, written before it runs (§G4; 24 games)

- **The options:** `hands_b` and `hands_c` set the manifest's `hands` to `b_rank` or `c_rank` (gary/interface.py
  PROFILES; eval/match.py's game reads it). Every build's default stays `pro`. They are race-agnostic:
  tests/test_matchups.py passes all 6 matchups with `gt1dev+hands_b`, `gz1dev+hands_b` and `gp1dev+hands_b`, and
  again with `hands_c`.

| Profile | Actions a second (burst) | Reaction | Mouse (Fitts a, b) | Scatter |
|---|---|---|---|---|
| pro | 7.0 (20) | 200 ms | 20, 28 ms | 3 px |
| b_rank | 3.5 (10) | 300 ms | 90, 110 ms | 3 px |
| c_rank | 2.2 (7) | 400 ms | 90, 110 ms | 4 px |

- **Arms:** side A `gt1dev+strict+told1` (gt0.57dev, the standard bio card, strict) under `pro` (round HP315p),
  `+hands_b` (HP315b) and `+hands_c` (HP315c); side B `gz1dev+told1`. The drills' 4 maps (Attitude SE 2.1, Fighting
  Spirit 1.4, KnockOut 1.4, Odyssey-RE 2.0) × seeds 4004-4005, 8 games a profile, the same starts; the drills' 11
  minutes; `--gg 0`.
  - Side B is gz1dev told 1 with its army, as §G4 and the task say, where Phase 1's drills played `+noarmy`; so a
    milestone can be lost to harassment, in every profile alike.
- **Read** (pro against b_rank against c_rank):
  1. The card's milestones met (eval/drills.py, Phase 1 gate 2's tolerance: within max(the card's tol, 15 s)), drills
     passed, and each milestone's lateness (median and spread of its delta).
  2. The macro's supply gap to the pros per window (eval/gap_windows.py `--group macro`, its 5-minute windows 0-5 and
     5-10), b_rank and c_rank each against pro, paired by map and seed.
  3. The hands: actions a minute (screp's APM and EAPM over the game), reaction to an own unit hit (eval/reaction.py
     `--race T`), camera moves a minute (the pov logs: a run of camera changes counted once).
- **Expected** (§G4): milestones held under b_rank (the macro decides what, the hands only when), later and wider
  under c_rank; actions and camera moves a minute falling and reaction rising from pro to b_rank to c_rank. A collapse
  of milestones under b_rank (less than half of pro's met) would mean the build leans on pro hands.
- 8 games a profile is a sanity check of the profiles, not a strength test: no win rates are judged, and differences
  in milestone shares under about 15 points are within 8 games' noise.

### 15.5 The early G4 check's results (HP315p, HP315b, HP315c; 24 games)

All 24 games ran 11 minutes to time (runs/t21: drills.txt, gap.txt, gap_features.txt, reaction.txt).

**1. The card's milestones** (eval/drills.py, the same tolerance):

| | pro | b_rank | c_rank |
|---|---|---|---|
| Drills passed | 7 of 8 | 8 of 8 | 8 of 8 |
| Milestones met | 95 of 96 | 96 of 96 | 96 of 96 |
| Delta, median (quartiles) | -1.5 s (-9.0 / +3.2) | +3.0 s (-7.0 / +11.0) | +3.0 s (-8.0 / +11.0) |
| Spread (interquartile range) | 12.2 s | 18.0 s | 19.0 s |
| The Starport's delta, median | +19 s | +36 s | +49 s |
| The Barracks' delta, median | +1 s | +11 s | +10 s |

- pro's one miss: U-238 Shells 165 s late on Odyssey-RE (tolerance 64 s).
- As expected: the milestones hold under b_rank and c_rank; they come later and spread wider; the last items (the
  Starport) drift most.

**2. The macro's gap to the pros per window** (eval/gap_windows.py, paired with pro; lower is nearer the pros):

| Window | pro | b_rank (difference, 90% interval) | c_rank (difference, 90% interval) |
|---|---|---|---|
| 0-5 min, macro | 0.168 | 0.371 (+0.204 [+0.149, +0.232]) | 0.451 (+0.283 [+0.194, +0.339]) |
| 5-10 min, macro | 0.296 | 0.451 (+0.155 [+0.075, +0.188]) | 0.491 (+0.195 [+0.113, +0.223]) |
| 0-5 min, all features | 0.201 | 0.379 (+0.178) | 0.436 (+0.235) |
| 5-10 min, all features | 0.309 | 0.458 (+0.149) | 0.502 (+0.193) |

The cause is the workers, not the card (`--features`):

| Feature (mean) | pro | b_rank | c_rank | The pros |
|---|---|---|---|---|
| Workers idle, 0-5 min | 1% | 5% | 7% | 1% |
| Workers off minerals 3 s+, 0-5 min | 6% | 16% | 18% | 3% |
| Workers, 5-10 min | 26.1 | 20.6 | 17.6 | 31.1 |
| Supply used, 5-10 min | 41.3 | 31.7 | 28.5 | 52.5 |
| Minerals banked, 5-10 min | 323 | 428 | 510 | 200 |

- The macro decides what and when; the slower hands keep the one-off builds on the card but lose the continuous
  upkeep: SCVs left idle, trained later, the bank grows.

**3. The hands:**

| | pro | b_rank | c_rank |
|---|---|---|---|
| APM, median (range) | 104 (77-123) | 64 (54-82) | 60 (47-73) |
| EAPM, median | 93 | 62 | 56 |
| Camera moves a minute, median (range) | 27.4 (15.2-42.6) | 16.8 (12.9-21.2) | 15.3 (9.5-20.5) |
| Own unit hit: answered within 3 s (the control) | 26 of 126 (25) | 30 of 154 (18) | 12 of 155 (14) |

- APM and camera moves fall in order. b_rank and c_rank are close: both share the slower mouse (Fitts 90 + 110 ms),
  which binds before either's action rate (210 and 132 a minute).
- eval/reaction.py doesn't resolve on 8 games: Gary's answers to a hit barely exceed the control in any profile (1-12
  events over it), so its percentiles are noise. The profiles' observation delay is set (200, 300 and 400 ms), and the
  measure would need a reaction event Gary answers often (a fight's hit units) or far more games.
- Win rates not judged (all 24 at time).

**Verdict:** the profiles behave as §G4 expected. The card's milestones hold under b_rank and c_rank (96 of 96 each),
later and wider; actions and camera moves fall; G4 is one system across the bands for the build. The economy's upkeep
is what slower hands cost: idle and late SCVs, at 5-10 minutes 5.5 and 8.5 workers behind pro's, the gap 0.15-0.28 further from the
pros. The hit-reaction measure stays unresolved.

### 15.6 Phase 2, where it stands (for the user's call on closing it)

Phase 2's deliverables (docs/REFOCUS.md §4.3), each in gt1dev now:
- **The tactical intent** (gt0.55dev, docs/TACTICAL_INTENT.md §13): the army's share at attacks 0.289 to 0.340.
- **Every army order a commitment** (ordercommit, gt0.56dev, §20).
- **The mid-game directives and answers.py retired** (gt0.57dev, §8-15): `PREP_VS_LURKER` as goals, `PREP_VS_MUTA`
  observed, the V2 belief on the detected view (the re-simulator's parity bug fixed for every dataset), Coach Q3
  explained by the trunk with no fixed-rule decisions; the 48 even by supply and ahead by the critic.
- **The early G4 check** (§15.4-15.5): milestones held under b_rank and c_rank.

Left open, none blocking: the sighting data with the sweep's real length and a refit (§15.1); the hit-reaction measure
(§15.5); the economy's upkeep under slower hands (§15.5); the trunk's caps (off, §11-13); the lurker leaves as inputs
(§9-10). Next, on the user's call: Phase 3's 0-game offline ceiling audit (docs/ARCHITECTURE.md §7.6).

## 16. The contrast gate: where it holds a high belief back, and a race-agnostic fix (2026-12-06; written before the numbers)

**Why.** Steamhammer's B002 (docs/EXTERNAL_BENCH.md §6.2) and the human game 6 (PvZ, 9:32-10:01: P_pro 0.626 at
belief 2, a 1, under a contrast top of 0.69) both show a directive held at a high belief by the contrast gate
(gary/agent/selector.py `ProFrequencyScorer.read`: take where P_pro reaches the threshold and the cell's interval is
clear of the contrast's). The contrast is the low-belief cell at the *finest* level with 25 games (contrast_level
"finest", 2026-11-24), but the scored cell is read at the finest level *it* has 25 games at. A high belief is rare, so
its cell backs off (drops the minute, then looked), while the low-belief contrast keeps them: a pooled high-belief
cell is set against a minute-matched base rate (TvZ k7 at 6:31: `belief=2|a=0|b=0`, 25 games, [0.66, 0.94], against
`belief=0|looked=0|a=0|b=0|minute=1`, 514 games, top 0.85). Not every B002 case is this one: PvZ k3 and k5 (P_pro
0.83) were read at belief 0 (the cell is its own contrast) in Mutalisk games, where holding is right.

**The candidates** (one rule for every table, in `ProFrequencyScorer.read`; the pinned tables' cells unchanged):
- **C0 finest:** as now.
- **C1 same:** the contrast at the scored cell's own level (the rule before 2026-11-24, dropped then because a
  pooled low-belief cell is mostly early minutes).
- **C2 standardized:** the contrast as the low-belief rate over the scored cell's own mix of the fields its level
  dropped: the scored cell's finest children (same fields, every value of the dropped ones), each weighted by its
  rows, each child's low-belief cell read as C0 reads one; the contrast's p and top are the weighted means. At level
  0 it is C0.
- **C3 skip at a high belief:** no contrast where the belief bucket is 2 or more (P(tech) >= 0.5).
- **C4 unstarted root:** where a chain is already started (a or b >= 1), the contrast at belief 0 and a = b = 0.

**The checks (0 games):**
- **Where it blocks:** every cell of the four pinned tables (TvZ_T `PREP_VS_LURKER` and `PREP_VS_MUTA`, PvZ_P
  `PREP_VS_DEN`, TvZ_Z `PREP_VS_MECH`) read for every field combination: those with a belief bucket of 2 or more and
  P_pro at the threshold, held by C0's contrast, and what each candidate does there.
- **Held out:** eval/ceiling_audit.py's moments and the belief's game-level folds (TvZ_T, PvZ_P, TvZ_Z), each
  branch's v1 table built on the other folds, read under each candidate: per game, the first take by 10:00, by the
  enemy's plan.
- **Gary's own games:** the full tables read at Gary's belief samples (computed offline as play does) in RA314a
  (TvZ), RG327a, RG327b, RD328o, RD328g (PvZ) and GT330b, GT331a (ZvT, the Zerg's side).

**The bar (all of it, or the candidate is not adopted):**
1. **Rescue:** the share of the branch's own plans taken by 10:00 rises by 5 points or more over C0, held out, in
   TvZ_T `PREP_VS_LURKER` (lurker first) or PvZ_P `PREP_VS_DEN` (lurker first or hydralisks), and falls in neither;
   and the candidate takes at B002 TvZ k7's 6:31 sample.
2. **False starts:** in spire-first games, `PREP_VS_LURKER`'s and `PREP_VS_DEN`'s take by 10:00 stays at 10% or under,
   held out and in Gary's games, each.
3. **The observed reads:** `PREP_VS_MUTA` on by 8:00 in non-spire games up by no more than 5 points over C0, and in
   spire games down by no more than 5; `PREP_VS_MECH`'s take in bio games up by no more than 5 points over C0 (held
   out and in GT330b/GT331a).
4. Of the candidates that pass, the one with the most rescue held out; within 2 points, the simplest (C3, C1, C4,
   then C2).

An adopted rule goes in as a trunk option, folded into gt1dev and gp1dev only; gt1, gz1, gp1, gz1dev and the parity
fixture stay as they are.

## 17. An evidence-only early-pool alarm (`seenalarm`; 2026-12-06; written before the numbers)

**Why.** In B002, gt1dev lost 5 of 5 pool or Zergling openings by 6:43 with no Bunker; gt1 (posture early_pool/v5
and the one_base_defense build) held 3 of 3. gt1dev dropped the posture in gt0.18dev (`noalarm`) because it went to
rush defense in every game, half of them on the alarm from nothing seen by 2:50 ("unknown"), and held gas and the
natural off to 3.6-4.6 minutes. The idea: keep the rush defense, start it only on what was seen.

**The option** (Terran, `seenalarm`): the early-pool posture with no alarm from nothing seen; it starts only on a
Spawning Pool or Zerglings seen, by rules fitted below on Gary's own records, never on the pros' or Steamhammer's;
each start in the records (the posture's chat and a `decision` of layer `posture` with what was seen), so Coach can
say it. The one_base_defense build and the hold as in v5. A stop-gap (AGENTS.md entry) if adopted.

**The ground truth** (the Zerg's replay commands): a **rush game** has its Spawning Pool ordered before its second
Hatchery and before 1:45, or 10 Zerglings or more ordered by 4:00 (taxonomy/plans.py's zergling pressure); every
other game is a **macro game**.

**The bar (all of it):**
1. **False alarms, offline:** the trigger, replayed on the records' `seen` events, starts in 2% or fewer of the macro
   games of GT330b, GT331a and RA314a (gt1dev's TvZ rounds against gz1dev).
2. **Catches, offline:** it starts by 3:30 in at least 4 of B002's 5 pool and Zergling losses (TvZ k1, k3, k4, k5,
   k8), and before the first Zergling is seen at Gary's main or natural in at least 80% of the rush games of the
   rounds above, B002 and B001.
3. **The drill (8 games):** `gt1dev+seenalarm` against `gz1dev+told9` (pool first, zergling pressure) on the eight
   ladder maps, k = 1-8, paired with `gt1dev`: alive with 10 SCVs or more at 8:00 in at least 6 of 8, and in no fewer
   games than gt1dev.
4. **The macro guard (16 games):** the same against `gz1dev` (its own style), the eight maps twice: no start in a
   macro game; SCVs at 8:00 within 1.5 of gt1dev's on average (paired); no more than 2 fewer wins.

The Protoss side is read the same way (B002 PvZ k7 and k8 first); any Protoss option gets its own bar here before
it plays.

### 16.1 The results (0 games; eval/contrast_audit.py, runs/ceiling/contrast_audit_{TvZ_T,PvZ_P,TvZ_Z}.json)

**Where the finest contrast holds a high belief** (every field combination of the pinned tables): 47 in TvZ_T
`PREP_VS_LURKER`, 4 in `PREP_VS_MUTA`, 17 in PvZ_P `PREP_VS_DEN`, 7 in TvZ_Z `PREP_VS_MECH`. Two kinds:
- the backed-off high cell against a minute-matched low one (B002 TvZ k7's `belief=2|a=0|b=0`, 25 games, [0.66, 0.94],
  against 0.82 / top 0.85 at 6-8 minutes);
- a chain already started, where the low-belief pros go on as often or more (PvZ `PREP_VS_DEN` at a = 1-2: 0.81-0.97
  at a low belief against 0.63-0.91 at a high one; the human game 6's cell, 0.626 against a top of 0.69, is one).
  There the belief makes no part of the choice: the gate is doing its job.

**Held out** (the share of games taken by 10:00; `PREP_VS_MUTA` on by 8:00):

| Rule | TvZ lurker first (137) | TvZ spire first (2,204) | MUTA spire / non-spire | PvZ lurker / hydras (258 / 399) | PvZ spire first (1,814) | ZvT mech (325 + 524) | ZvT bio (1,554) |
|---|---|---|---|---|---|---|---|
| C0 finest | 0.723 | 0.023 | 1.000 / 0.98 | 0.756 / 0.697 | 0.078 | 0.671 / 0.697 | 0.024 |
| C1 same | 0.781 | 0.020 | **0.911** / 0.63 | **0.709 / 0.684** | 0.074 | 0.474 / 0.521 | 0.019 |
| C2 standardized | 0.759 | 0.020 | 1.000 / 0.98 | **0.694 / 0.682** | 0.074 | 0.655 / 0.689 | 0.019 |
| C3 skiphigh | 0.847 | 0.023 | 1.000 / 0.98 | 0.953 / 0.815 | **0.106** | 0.991 / 0.824 | **0.183** |
| C4 root | 0.796 | **0.433** | 1.000 / 0.98 | 0.977 / 0.825 | **0.450** | 0.015 / 0.008 | 0.005 |

**Gary's games** (spire-first false starts of `PREP_VS_LURKER`, RA314a, 38 games: C0 4, C1 1, C2 1, C3 4, C4 7; of
`PREP_VS_DEN`, 93 spire-first games of RG327a/b and RD328o/g: C0 3, C1 3, C2 3, C3 4, C4 28; `PREP_VS_MECH` in 48 bio
games of GT330b/GT331a: C0 4, C1 4, C2 2, C3 36, C4 2). At B002 TvZ k7's 6:31 sample: C1 and C3 take, C2 and C4 don't.

**Against the bar:**
- C1 *same* fails bar 1 (`PREP_VS_DEN` falls) and bar 3 (`PREP_VS_MUTA` in spire games down 8.9 points).
- C2 *standardized* fails bar 1: +3.6 in TvZ, `PREP_VS_DEN` falls, and no take at k7. The minute-matched low-belief rate
  is what the pros do there anyway.
- C3 *skiphigh* fails bar 2 (`PREP_VS_DEN` spire-first false starts 10.6% held out; RA314a 4 of 38, 10.5%, as C0's
  own) and bar 3 (`PREP_VS_MECH` in bio games 2.4% to 18.3% held out, 4 to 36 of 48 in Gary's).
- C4 *root* fails bar 2 (43-45% spire-first false starts).

**Verdict: no candidate is adopted; the finest contrast stays.** The modes stay in `ProFrequencyScorer.read` for the
offline checks (tests/test_pro_branch.py), and no manifest or pinned table changes. B002 k7's hold is real but no
race-agnostic contrast rule rescues it without false starts elsewhere; the high cell there has 25 games, so the honest
fix is more evidence at that cell (the belief's lurker odds earlier, i.e. scouting: EXTERNAL_BENCH §6.3 blind spot 3),
not a looser gate.

### 17.1 The results (offline, then 48 games: T36Da/T36Db drill, T36Ga/T36Gb guard)

**The trigger, fitted offline** (runs/t36 rush_offline, the records' `seen` events replayed; five rules tried, R1 kept):
a Spawning Pool seen finished by 2:40, or Zerglings seen by 3:00. The others either alarmed more macro games (a pool by
3:00 with one base: 16 of 101) or caught no more.

**One fix before the drill:** the first drill started three games at 2:30 with nothing seen. gt1dev's `defend_early`
(2:30) is the posture's forced start, inert under the normal posture and live under this one. That is a blind alarm, so
`seenalarm` now drops it (`defend_early=None`, and the seen-only posture ignores a forced start;
tests/test_posture_seen.py). The drill was played again from scratch.

| Bar | Result | |
|---|---|---|
| 1. False alarms offline, ≤2% of GT330b/GT331a/RA314a macro games | 2 of 101 (2.0%; both 12-hatch/11-pool, seed 4006) | pass |
| 2a. Starts by 3:30 in ≥4 of B002's 5 pool losses | 4 of 5, by 2:28 (k1, k3, k5, k8; not k4, a 13-Zergling hatch-first flood first seen at 3:31 near home) | pass |
| 2b. Before the first Zergling at home in ≥80% of rush games (rounds above, B002, B001) | 10 of 20 (50%) | **fail** |
| 3. Drill, ≥6 of 8 alive with 10+ SCVs at 8:00, no fewer than gt1dev | 7 of 8 (gt1dev 6); won 6, lost 1 (gt1dev won 3, lost 4); SCVs at 8:00 20.0 (15.1) | pass |
| 4. Macro guard, no start in a macro game; SCVs within 1.5; ≤2 fewer wins | started in 2 of 16 (Odyssey, both seeds); SCVs -0.7; wins 3 = 3 | **fail** |

Why the misses:
- **Bar 2b.** 8 of the 10 missed rush games are RA314a's gz1dev 9-pool-hatch openings: a pool at 1:07-1:09, few Zerglings
  (0-3 ordered by 4:00), the second Hatchery at 1:44-2:27. They count as rush games under the pool-before-1:45 clause,
  but Gary's scout reached that base only after its Zerglings had come and gone. The other two: B002 k4 (above),
  and B002's reference k1, whose start came at the moment its Zerglings reached home (2:55).
- **Drill.** The 3 drill games with no start are Colorless Fate, KnockOut and Octagon (KnockOut and Octagon are four-player;
  Colorless Fate has two starts and its pool was never seen, docs/EARLY_DEFENSE_AUDIT.md §3.2): Gary's scout
  reached the Zerg base at 3:28-3:32, after 5-11 Zerglings were already at its natural at 3:14-3:32. One was lost (the
  same game gt1dev lost); the other two lived with 26 and 12 SCVs. Where it started (1:49-1:55, all on a finished
  pool), it held: a Bunker by 5:00 in 5 of 5, back to normal by 3:29-8:01.
- **Bar 4.** On Odyssey gz1dev's own hatch-first opening places its pool at 1:10, 10-12 s after the second Hatchery. A
  finished pool is seen at 2:02 and 2:18. That is a macro game by the ground truth, and the trigger cannot tell it from
  a pool-first one without the Hatchery count at that moment. The cost was small (SCVs 33 and 39 at 8:00 against 37 and
  46; both games timed out as gt1dev's did), but the bar says no start.

**Verdict: not adopted.** Bars 2b and 4 fail as written, so gt1dev (gt0.60dev) is unchanged. `seenalarm` stays an
option in no build (AGENTS.md, under the early-pool posture's entry). No dev build changed, so Steamhammer B003 was not
played. What would make it pass, for a new bar written before it plays:
- the trigger reads the Hatcheries seen with the pool (a finished pool by 2:40 with one Hatchery), which would have
  passed Odyssey;
- an earlier scout on four-player maps, so the pool is seen before 3:00;
- a ground truth that does not count a 9-pool-hatch with few Zerglings as a rush.

**Protoss** (B002 PvZ k7 and k8, read from the records; no option built):
- **k7:** gp1dev saw a finished pool at 1:55 and Zerglings at 2:06, then placed its Nexus at 3:05; its Zealots died one
  at a time. This trigger would have started there.
- **k8:** a hatch-first Zergling flood at 3:53 against a 2:56 Nexus and a 3:53 Forge. Nothing early was seen, so this
  trigger would not fire; it is a timing gap, not an alarm.

A Protoss posture (Zealots and a Forge with cannons before the Nexus on a seen pool) is a follow-up with its own bar.
