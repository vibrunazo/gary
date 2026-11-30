# Phase 3, step 1: the offline ceiling audit (0 games; 2026-11-29)

docs/ARCHITECTURE.md §7.6, docs/REFOCUS.md §4.3: how much does the symbolic trunk give up against an unconstrained
model that sees everything the player saw, on held-out modern TvZ pro games, and does a nameable fact explain the
difference? `eval/ceiling_audit.py --matchup TvZ --race T` (race- and matchup-parameterized; no agent code, no model
deployed, no games).

## The decision rule (written before any number was read)

**The targets:**
- (1a) `PREP_VS_LURKER`: the next missing lurker-answer item started within 120 s (train/pro_branch.py's event).
- (1b) `PREP_VS_MUTA`: the Engineering Bay or the next ring turret within 120 s.
- (1c) The same two with the pro's own opening style added to the table.
- (2) The outcome: P(the Terran won) at 4:00, 6:00, 8:00 and 10:00.

**The comparison.** Every predictor is cross-fitted on the same game-level folds (the V2 belief's out-of-fold folds:
a game's moments are scored only by models fitted on other games), on the same moments:
- **the trunk:** the table rebuilt on the training folds with the pinned tables' fields, backoff and MIN_N, its
  finest cell with MIN_N games read for the held-out moment;
- **the ceiling:** gradient-boosted trees on the full observable state at that second;
- for (2), the symbolic state (own style, the V2 belief, looked, minute, map) against the full state, the same
  learner.

Metrics: held-out log-loss, Brier and AUC, with 90% bootstrap intervals by game for the differences.

**A meaningful residual:** the ceiling beats the trunk's held-out log-loss by **0.02 nats a moment or more**, with
its 90% interval above 0, **and** its AUC by **0.03 or more**.

**Closed cleanly:** the trunk's estimate plus the best one or two named facts closes **half or more** of the trunk-to-
ceiling log-loss gap on held-out games. The facts are from the candidate list: own style, own economy, supply and
Command Centers, enemy hatcheries, the Lair, Den and Spire seen and when, zerglings, mutalisks and lurkers seen,
sighting cover, map and spawn distance. They are ranked by a depth-3 tree on the residual (P_ceiling - P_trunk).

**The verdict:**
- **Go for adoption, no discovery loop:** every target's residual is small, or is closed cleanly by one or two known
  facts (own style, say). Then either adopt those one or two facts in the trunk's tables after their own held-out
  check (0 games), or skip heavy Phase 3 out-of-distribution concept discovery. Move on to a second matchup for the
  proven trunk (PvZ or ZvT) or to live human play-testing.
- **Go for discovery:** a large, systematic residual stays unexplained by the known facts (the top three close less
  than half of it). Then open Phase 3's residual concept-discovery loop on that specific high-residual cluster (the
  tree's leaf), not across the board.
- The outcome ceiling (2) is read on its own: it tells whether the symbolic state predicts winning as well as the full
  state. It is kept apart from the choice frequencies (what pros do): a gap there is a feature for the value side,
  not for the trunk's directives.

## The data and the split

- 2,422 modern TvZ games (the Terran's view), 36,998 moments every 30 s from 2:30 to 10:00.
- The V2 belief's out-of-fold odds and its game-level folds (runs/plan_belief/TvZ_T_V2detsight_20261128/oof.npz, 5
  folds of about 7,400 moments). Every predictor is fitted on four folds and scores the fifth. The script asserts that
  no game is in both.
- **The enemy as play sees it:** the re-simulator's `seen_detected` (§13 of docs/DIRECTIVES.md), through the belief's
  plan_features, plus the sighting states (data/interim/sightings/TvZ_T.npz).
- **The player's own state:** units (all and done) and economy, at the sample's frame. A first run read them a second
  later, where an item ordered in that second would be both input and event; the fix moved the ceiling's log-loss by
  under 0.001.
- **Context:** map; spawn distance (clock positions from the build orders); own style (taxonomy v2); the time.
- **The trunk:** each branch's table rebuilt per fold with train/pro_branch.py's fields (belief bucket, looked, own
  chain or ring position, minute bucket), backoff and MIN_N 25, read at its finest cell with 25 games. The pinned
  tables themselves were built in-sample on Phase 1's belief, so they aren't scored here; this is their structure, fit
  honestly.
- **The learner:** gradient-boosted trees (min 100 per leaf, 200 iterations), for the ceiling and for the outcome's
  two states alike.
- runs/ceiling/TvZ_T_20261130/report.json, runs/ceiling_audit_TvZ_T.log; about 70 s.

## 1. The strategic choices: the trunk against the ceiling (held out)

| Target | Moments (rate) | Trunk: log-loss / Brier / AUC | Trunk + own style | Ceiling | Ceiling - trunk: log-loss, Brier, AUC (90% interval) |
|---|---|---|---|---|---|
| (a) `PREP_VS_LURKER` | 36,191 (0.39) | 0.561 / 0.189 / 0.749 | 0.514 / 0.169 / 0.794 | 0.417 / 0.132 / 0.881 | **0.144** [0.138, 0.149], 0.056, **+0.132** |
| (b) `PREP_VS_MUTA` | 20,897 (0.73) | 0.477 / 0.158 / 0.775 | 0.450 / 0.147 / 0.809 | 0.342 / 0.109 / 0.900 | **0.134** [0.125, 0.143], 0.049, **+0.125** |

- **(c) Own style alone:** it gains 0.047 [0.043, 0.051] nats and +0.045 AUC on the lurker branch (a third of the
  gap), and 0.027 [0.020, 0.032] and +0.034 on the muta branch (a fifth). The ceiling still beats the style-aware table
  by 0.097 and 0.108 nats. So own style is real, but most of the gap is elsewhere.
- **Recalibration:** refitting the trunk's estimate alone closes nothing (0.3% and -1.2% of the gap). The table is
  calibrated; the gap is information it doesn't have.

**By slice** (ceiling minus trunk, log-loss gain):

| Slice | Lurker: n, trunk / ceiling AUC, gain | Muta: n, trunk / ceiling AUC, gain |
|---|---|---|
| Looked | 15,678, 0.788 / 0.871, 0.101 | 4,812, 0.850 / 0.897, 0.054 |
| Unlooked | 20,513, 0.694 / 0.885, **0.176** | 16,085, 0.740 / 0.900, **0.158** |
| Enemy spire-first | 33,444, 0.753 / 0.884, 0.143 | 18,214, 0.776 / 0.907, 0.129 |
| Enemy lurker-first | 1,826, 0.688 / 0.832, 0.157 | 1,768, 0.656 / 0.780, 0.096 |
| Early (before 6:00) | 16,908, 0.683 / 0.900, **0.199** | 16,772, 0.770 / 0.915, 0.148 |
| Late (6:00 on) | 19,283, 0.782 / 0.859, 0.095 | 4,125, 0.740 / 0.820, 0.078 |

- The gap is largest where the trunk knows least about the enemy (unlooked) and early. There the pros' moves follow
  their own build's clock more than anything the belief can say.

## 2. The outcome: P(the Terran won), symbolic state against full state (held out)

| At | Games | Symbolic (style, V2 belief, looked, time, map): log-loss / Brier / AUC | Full state | Gain (90% interval), AUC |
|---|---|---|---|---|
| 4:00 | 2,419 | 0.709 / 0.257 / 0.507 | 0.679 / 0.243 / 0.593 | 0.030 [0.022, 0.038], +0.087 |
| 6:00 | 2,360 | 0.705 / 0.255 / 0.522 | 0.673 / 0.240 / 0.613 | 0.031 [0.022, 0.041], +0.091 |
| 8:00 | 2,243 | 0.700 / 0.253 / 0.530 | 0.632 / 0.221 / 0.691 | 0.067 [0.056, 0.080], +0.161 |
| 10:00 | 2,073 | 0.702 / 0.254 / 0.531 | 0.616 / 0.213 / 0.713 | 0.086 [0.073, 0.100], +0.183 |

- The symbolic state says next to nothing about who wins (AUC 0.51-0.53): which plan the Zerg went and the Terran's
  style don't decide pro games.
- The full state does, more as the game goes on (0.59 at 4:00, 0.71 at 10:00).
- value.py's critic was not used: it isn't fitted on these folds.

## 3. The residual: what explains it (depth-3 trees on the named facts)

| Target | Residual mean abs. / tree's held-out R² | Top facts (importance) | Trunk + top 1 / 2 / 3: share of the gap closed (held out) |
|---|---|---|---|
| Lurker | 0.174 / 0.37 | own Factories 0.24, own style 0.21, own SCVs 0.17, time 0.12, own Barracks 0.10 | 1% / 31% / **61%** (log-loss 0.559 / 0.517 / 0.473; AUC 0.750 / 0.791 / 0.838) |
| Muta | 0.156 / 0.54 | own Command Centers 0.57, own supply 0.23, time 0.11, own minerals 0.06, own Marines 0.03 | 38% / **63%** / 68% (log-loss 0.426 / 0.392 / 0.385; AUC 0.834 / 0.862 / 0.867) |
| Outcome | 0.246 (R²) | own supply 0.66, enemy Mutalisks seen 0.26, own Marines 0.04, enemy Lurkers seen 0.04 | 36% / **53%** / 56% (the symbolic state's estimate + the facts; recalibrated alone 16%) |

- **Every fact at the top of the choice trees is the player's own state:** its production, its opening style, its
  economy and bases.
  - No enemy fact (hatcheries, the Lair, Den or Spire and when, units seen) makes either choice tree's top five.
  - Nor do sighting cover, map or spawn distance.
- **The highest-residual leaves:**
  - Lurker: under 27 SCVs, a non-bio style (Factory and Vultures, Factory and Starport, two-Barracks marines), no
    Factory yet. The ceiling's odds of the next chain item are 0.43 above the table's (1,031 moments). That item is the
    Factory, which those styles build for their own plan, not as a lurker answer.
  - Muta: one Command Center, 16 supply or less. The ceiling is 0.50 below the table (602 moments): an early one-base
    pro doesn't start an Engineering Bay, whatever the table's ring position says.
  - Outcome: own supply 45 or less with 7 or more mutalisks seen. The full state is 0.28 below (300 moments).
- **The closure figures:** the facts were ranked on the same held-out residuals they are then scored on (a screening
  step: 3 picked of 34 candidates), so the closure shares are a little optimistic. Each closing fit is cross-fitted.

## Verdict (by the rule above)

- **Both choice residuals are meaningful:** 0.14 and 0.13 nats a moment against the 0.02 bar, AUC +0.13 against 0.03,
  intervals far above 0.
- **`PREP_VS_MUTA`: closed cleanly by two known facts.** Own Command Centers and own supply close 63% of the gap. The
  ring position counts turrets against bases, but the table doesn't see how many bases or how far along the pro is.
- **`PREP_VS_LURKER`: not closed by two facts (31%), but three known own-state facts close 61%** (own Factories, own
  style, own SCVs). It is short of the rule's "discovery" case: discovery needs the top three to close under half. The
  rest is spread over own tempo (time, Barracks, tanks), not an enemy concept.
- **The outcome:** the symbolic state can't predict winning. Own supply and mutalisks seen close half of that gap: a
  value-side fact (army and economy size), not a directive's.

**Recommendation: go for adoption, no discovery loop.**
1. **Adopt the own-state facts in the trunk's tables, each on its own held-out check (0 games):**
   - own style as a field (shown here: +0.047 and +0.027 nats);
   - a coarse own-economy field, bases (Command Centers) for the ring and SCVs or supply for the chain.
   - Watch the cells' n: every field splits them, and MIN_N 25 decides how far they back off.
   - One caution before play: a table conditioned on the player's own tempo makes Gary's directives follow Gary's own
     (slower) economy. That is what pros do, but it should be checked in the trunk's records on Gary's games before
     any game round.
2. **Skip the heavy out-of-distribution concept discovery for now.** No unexplained, enemy-side cluster turned up.
3. **What next is the user's call:** the proven trunk in a second matchup (PvZ or ZvT, with its own ceiling audit
   first: the script takes `--matchup` and `--race`), or live human play-testing.
4. **For the value side** (the critic, or a future outcome table): own supply and the mutalisks seen are where the
   symbolic state falls short.

**Not done here:** value.py's critic on these folds; SHAP-style attribution on the ceiling (the trees answered); other
matchups. Each needs an out-of-fold belief and a sighting dataset first.

## 5. Step 2: the own-state fields, held out and on Gary's games (2026-11-30; 0 games)

The user's call: option 1 above. Own style, and a coarse own economy, are each tried as a table field. A field is
adopted only if:
- it improves held-out log-loss and Brier meaningfully; and
- it doesn't suppress or delay a directive on Gary's own games (b_rank and c_rank included), nor inflate spire-first
  false starts.

`eval/table_fields.py` (runs/ceiling/fields_TvZ_T_20261130.json, runs/table_fields_TvZ_T.log; about 140 s).

**The feature sets** (train/pro_branch.py FIELD_SETS; the backoff tries the new fields first and ends on v1's levels,
so a moment without them reads exactly v1's cells):
- **v1:** belief, looked, own chain or ring position, minute (the pinned tables' fields);
- **v2a:** + own style (taxonomy v2's id; in play the macro tracker's style);
- **v2b:** + own style and a coarse own economy: bases for `PREP_VS_MUTA` (Command Centers: 1, 2, 3+), SCVs for
  `PREP_VS_LURKER` (under 20, 20-29, 30+).

### 5.1 Held out (the audit's moments and folds; the trunk's own read: the finest cell with 25 games, the take against the low-belief contrast)

| Branch | Set | Log-loss | Brier | AUC | Read with the new field | Gain vs v1 (90% interval) | Taken in lurker-first games (137) | Taken in spire-first games (2,204) |
|---|---|---|---|---|---|---|---|---|
| `PREP_VS_LURKER` | v1 | 0.561 | 0.189 | 0.749 | — | — | 72.3% | 2.3% (false starts) |
| | v2a | 0.514 | 0.169 | 0.794 | 99% | 0.047 [0.043, 0.051] | 71.5% | 2.1% |
| | v2b | 0.485 | 0.158 | 0.825 | 99% | 0.076 [0.070, 0.081] | 73.7% | 2.0% |
| `PREP_VS_MUTA` | v1 | 0.477 | 0.158 | 0.775 | — | — | 100% (false on) | 100% |
| | v2a | 0.450 | 0.147 | 0.809 | 98% | 0.027 [0.020, 0.032] | 95.6% | 99.2% |
| | v2b | 0.421 | 0.137 | 0.843 | 98% | 0.056 [0.047, 0.064] | 89.1% | 97.5% |

- Held out, both fields pass: every gain's interval is well above 0, and false starts don't rise (lurker 2.3% to
  2.0-2.1%; the muta read's false "on" falls).
- The muta read is on at the first sample (2:30) in nearly every pro game under every set: as an observe read it is
  close to always on.

### 5.2 On Gary's own games (each set's table on every modern game, read at Gary's belief samples)

The inputs: play's plan_belief records; own style from the game's first chat; chains and ring from the replay's build
items; Command Centers and SCVs from the re-simulated replay. Each cell below is the games where the branch is taken,
then the median first take.

| Round (games; the enemy's plans) | `PREP_VS_LURKER` v1 / v2a / v2b | `PREP_VS_MUTA` v1 / v2a / v2b (by 8:00) |
|---|---|---|
| RA314a (48; 38 spire-first, 4 lurker-first) | spire-first 4/38 in all three; lurker-first 1/4 @8:30 in all | spire-first 38/38, 38/38, **37/38**; lurker-first 4/4 @2:30, 4/4 @4:30, 2/4 |
| LC311b (8; 6 lurker-first) | lurker-first 4/6 @8:00, **3/6** @7:30, 4/6 @7:15 | lurker-first 6/6, 6/6, 4/6 |
| HP315p (8 spire-first, pro hands) | 0/8 in all | 8/8 in all (samples on 0.92 / 0.96 / 0.93) |
| HP315b (8, b_rank) | 0/8 in all | 8/8 in all (0.94 / 0.97 / 1.00) |
| HP315c (8, c_rank) | 0/8 in all | 8/8 in all (0.93 / 0.99 / 1.00) |

**The slower hands' economy, counterfactually.** HP315 has no lurker-first game, so the lurker branch's SCV field was
also read on every round with Gary's SCVs scaled to G4's 5-10 minute shortfall (×0.79 for b_rank, ×0.67 for c_rank):
- LC311b's lurker-first starts fall from 4/6 (@7:15) to **3/6 (@8:00)** under both;
- RA314a's spire-first false starts fall from 4/38 to 3/38 and 0/38.
- So the SCV field gates the lurker branch on Gary's economy: with fewer SCVs it starts less and later.

**Game by game, where the sets differ** (eval/table_fields.py's per-game read):
- **Lurker, v2a:** the game lost is LC311b's KnockOut seed 4005, style 3 (Factory and Starport): v1 started at 9:00,
  v2a never. Style-1 games keep or advance their starts (8:30 to 8:00 on KnockOut 4004).
- **Muta, v2a:** RA314a's Radeon seed 4005 (style 3, spire-first) comes on at 4:30 in place of 2:30.
  - Within style 3, the pros' Engineering Bay and turrets come about as often at a high spire belief as at a low one
    (v2b's style-3 one-base cells: P_pro 0.20 to 0.70 from 2:30 to 6:00, against their contrast's interval top 0.57),
    so the matched contrast holds the read back.
  - With v2b (bases), the same game never comes on.
- Every difference is style 3. In that style the pros build these items on their own plan's clock, whatever they
  believe of the Zerg, so the matched contrast finds no belief effect and the trunk passes. That is faithful to the
  pros, and it is a suppression on Gary's games.

### 5.3 The decision (the rule above, applied as written)

| Field | Held out | Gary's games | Decision |
|---|---|---|---|
| `PREP_VS_LURKER` + own style (v2a) | +0.047 nats, AUC +0.045, false starts 2.3% to 2.1% | one lurker-first start lost (LC311b, style 3: 9:00 to never) | **rejected:** it suppresses |
| `PREP_VS_LURKER` + style + SCVs (v2b) | +0.076, AUC +0.076 | as v1 with pro hands (4/6, earlier); with b_rank's and c_rank's SCVs 3/6 and 45 s later | **rejected:** it suppresses under the slower hands |
| `PREP_VS_MUTA` + own style (v2a) | +0.027, AUC +0.034, fewer false "on" | one spire-first game's read delayed 2:30 to 4:30 (style 3); none under b_rank or c_rank (on more) | **rejected:** it delays (the read is observe-only and the caps are off, so play itself wouldn't change) |
| `PREP_VS_MUTA` + style + bases (v2b) | +0.056, AUC +0.068 | one spire-first game never on (RA314a, style 3) | **rejected:** it suppresses |

**Nothing is pinned.**
- TRUNK keeps the v1 tables; gt1dev plays exactly as gt0.57dev, and parity is unchanged.
- The machinery is in, optional and versioned, for a later call:
  - `train/pro_branch.py --fields v1|v2a|v2b` (v1 rebuilt identically: all 162 cells of the pinned muta table match);
  - `FIELD_SETS`, `backoff_with`, `build_cells`, `ECO` (race-keyed counts);
  - the scorer's fields read only where a table's meta names them (`fields_extra`, `eco`), "?" where unknown, falling
    back to v1's levels;
  - `OwnContext.style`;
  - `ProFrequencyScorer.read` (one read for play and the offline checks);
  - `state_of` round-trips the fields for tests/test_trunk_faithful.py;
  - every branch_select record carries `feature_set` (now "v1"; docs/ARCHITECTURE.md §7.6 step 5);
  - Coach words a v2 cell ("playing standard bio", "on 2 bases", "20-29 SCVs");
  - tests/test_table_fields.py.

**What it means.** The residual the ceiling found is real and nameable (§3-4), but closing it means following the
pros' own-tempo conditioning. In style 3 the pros' answers come on their plan's clock, not their belief's. For Gary
that would switch off the trunk's answer exactly where its macro model is least likely to give it alone. The trunk's
job (an answer to what the belief says) and the pros' frequencies part company there; the fields stay out until that
is settled.
- One way to settle it would be an own-style field in the scorer only (P_pro) with the contrast kept style-blind. That
  changes the take rule's meaning, so it is the user's call, not adopted here.

### 5.4 Phase 3 closed

- Step 1 (the ceiling audit) found an own-state residual and no unexplained enemy-side concept.
- Step 2 tested the two nameable fields that close it, and the safety rule kept both out.
- No out-of-distribution concept-discovery loop was triggered. Phase 3 is closed with the audit's tools
  (eval/ceiling_audit.py, eval/table_fields.py) and the field machinery in place, off.
- Next, on the user's call: the proven trunk in a second matchup (PvZ or ZvT: its plan belief's out-of-fold run and
  sighting dataset first, then this audit with `--matchup`/`--race`), or live SC:R human play-testing against
  gt0.57dev.
