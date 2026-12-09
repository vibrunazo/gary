# TODO: open work

Open work is tracked in the [GitHub issues](https://github.com/vibrunazo/gary/issues); this file is their index,
grouped by area, newest thinking first (reconciled with the code on 2026-10-25). When an item is done its issue is
closed and its line leaves this file; docs/PROGRESS.md keeps what was done and how it measured.

## Direction (2026-11-23): docs/REFOCUS.md v2.1 (the user's call; round two folded 2026-11-23)

The plan in docs/REFOCUS.md: build the upper layers of docs/ARCHITECTURE.md that don't exist yet (an enemy-plan
belief, a persistent strategy card, branches chosen by the pros' conditional choice frequencies, templated
explanations from the records) inside gt1dev, on its existing seams, the TvZ Terran first; no new build line, no
delete list (a rule goes one at a time, on its AGENTS.md measure). RL stays parked.

- **Phase 0 (3-5 days): measurement and housekeeping.** Nothing in the dev build changes but the seed fix until the
  remeasure is in.
  1. #64 seeds: done (the army's and the calm layer's draws from the game's seed; every build, gt0.21, gt0.49dev).
  2. gt1dev against gt1 remeasured: done (RD285a gt0.49dev, RP285a gt0.21, 96 paired games against gz1, --gg 0, MDE
     0.11): -0.219 [-0.294, -0.141] by supply, measurably worse (2026-11-11: -0.188); nearer the pros in every window
     (all features -0.06 to -0.21, resolved) and on the build per style. Not promoted: gt1 stays the playing build.
  3. answers.py counted in a full gt1dev round: done (HS284a: 158 forced goals, 3.7% of the macro's decisions, 94
     turret vetoes, no tech scans, in 16 games).
  4. One watched live game per race: done (2026-11-23; docs/PROGRESS.md).
  5. The bridge's new fields over LAN (tools/parity.py): done, 1:1 in every field, but stim and ammo only at zero.
  6. The docs: this section, docs/PROGRESS.md's top summary (rl1), docs/ARCHITECTURE.md §6.8 (the pro-frequency
     departure): done.
  Found in Phase 0 and fixed after the remeasure (gt0.50dev): gt1dev couldn't start a game outside TvZ (option calm
  had only a TvZ model); the calm layer stands aside there now.
- **Phase 1: completed 2026-11-25, on the user's sign-off** (docs/REFOCUS.md §4.3 "Phase 1 Results"; what shipped is in
  docs/ARCHITECTURE.md §6.11). v2.1's order, kept as the record: scouting first, then the
  TvZ strategic trunk and five templated questions, with the gate written in §4.3. Code and 0-game counts cover every
  matchup (mirrors too); the game gates run in TvZ. Each step is judged on its own check before the next:
  1. Plain fixes (0 games): the scan's main known without `watch`, in one shared place (parity again: gt1 too); Gary's
     games labelled by the pros' rule; the trainer's and the dataset's faults (mirror lookup included); enemy buildings
     recorded by tag and type, so a morph is a sighting.
  2. The counts (0 games, every matchup with resim and taxonomy data): the pros' first sight of tech by type and by
     means, scans with targets, the first scout's stay; Gary's seen given standing; answers.py's goals against turrets
     built; Arm 0 (the milestone error on RD285a).
  3. The sighting states rebuilt race-agnostically to what step 2 says a look must record; a scan as a look verified in
     a scenario; tests/test_matchups.py green in all 6 matchups with the real providers (0 games).
  4. The suite's first read: gt1dev with step 1 against gz1dev told the suite's styles, gg on; the scouting measure,
     each Zerg game's plan as played (16 games).
  5. Scouting (§6 row 8): the learned scan model; `watch` again only if step 2 says so (16 games an option).
  6. The belief re-scored on steps 4-5's games; then belief and card log-only, first over RD285a's records (16-32).
  7. `answers` off once Gary sees; then the lurker answer handed to the trunk end to end (16-48).
  8. Only if Arm 0 leaves a gap: strict drills and the macro A/B (40 + 96-192).
  9. Templates, the execution join, the blind evaluation (live and held-out games).
  10. Gate 4's round on the whole Phase 1 build (96 against gz1, gg off, RD285a's seeds, margin 0.118).
  Steps 1-3 done 2026-11-23 at 0 games; steps 4 and 5 (the scan sampler, option `scansample`, a STOP-GAP in place of
  the learned scan model) and the retreat hold done 2026-11-24 at 48 games, with step 6's re-score of the belief on
  their games (docs/PROGRESS.md). Step 6 (the belief without sightings, the card and its tags, option `shadow`, 0 games)
  and step 7a (option `noanswers`, 16 games: the written criteria met, but the first turret and ComSat come on the
  model's clock against every plan, with answers.py on or off; only the lurker answer, Siege Mode, tanks and vessels, follows lurkers, later without it) and step 7b
  (option `trunk`: contracts.py, the pros' branch table, PREP_VS_LURKER end to end, 16 games: 3 starts in 4 lurker
  games, none false, 15 of 15 items joined, Siege Mode 15-50 s earlier, tanks and vessels unchanged) done 2026-11-24.
  Step 7b's table fixed (the chain's next item, a matched contrast: 8 lurker check games, every directive started and
  joined) and step 8 (Arm B, options `armb` and `strict`, StrategySpec, --from-replay, the prompt compiler) done
  2026-11-24: 18 of 20 strict drills (gate 2's floor), Arm 0's milestone error 1.4x to 0.6x of the pros' spread, but the
  suite's economy and gap at 0-10 minutes worse and its results 5 won 6 lost (step 7b 12, 2); by the user's decision
  Arm B is strict mode only (drills), normal play stays step 7b's. Step 9 done 2026-11-25: eval/coach.py (the five
  templates), the execution join 89 of 89 trunk items (gate 3's >= 95%; the card's 292 of 293 apart), tests/test_trunk_faithful.py (0.04 ms a query),
  --strategy and --from-replay live (gary/play.py), the strict card's money wait (gt0.52dev with gashidden); the blind
  pack (runs/blind/BE297, eval/blind.py) waits for the user's grading. The 20 drills again on the final code (DR299a\*,
  2026-11-25): 17 of 20, under gate 2's 18 (style 3's first Factory 26-37 s late in 3 of 4). gt0.53dev (option
  `gasahead`, gt1dev only: the builder sent ahead of its gas; a card milestone yields only to the ones before it):
  18 of 20 (DR300a\*, 2026-11-25), gate 2 met; step 10 (gate 4, G4299a, 96 games) passed: by supply +0.013 [-0.044, +0.070] against RD285a, every
  window's gap interval holding zero. Gate 3's blind part: the user's review (the sheet not graded): Q1/Q2 faithful
  but in debug jargon, now plain Brood War English (eval/coach.py, 0 games); Q3/Q4 confirm mid-game directives and a
  top-down tactical intent layer for Phase 2. Signed off by the user on 2026-11-25; the shipped components and schemas
  were folded into docs/ARCHITECTURE.md §6.11.
- **`gasahead` into every build (open, after Phase 1):** the builder sent ahead of its gas is in gt1dev only
  (gt0.53dev). Fold it into gt1, gz1, gp1 and the other dev builds with a version bump each. gt1, gz1 and gp1 must then
  record their parity hashes again, with the reason in the commit.
- [#67](https://github.com/vibrunazo/gary/issues/67) **tests/test_inputs.py fails at gt0.54dev (open):** the Terran's macro and critic "decided" off at 21% of the moments,
  mostly Missile Turrets (play counts a build at its hand-off to a walking builder, the replay at its placement; 5% when
  first checked), and the Zerg's placement inputs (workers, minute, bases held). Find when it began and fix or list it
  with its issue. Related: turret decisions come in bursts (a third within 2 s of the one before, G4299a), not through
  `queued_builds` (docs/PROGRESS.md, gt0.54dev).
- **Phase 2 (completed 2026-11-29, the user's call; docs/REFOCUS.md §4.3 "Phase 2 Results"):** TacticalIntent v0 is built as option `intent`,
  pipe-checked and amended by the user's calls (docs/TACTICAL_INTENT.md §8: HOLD's clear folded in, the defence a
  hurdle with the main defending at half the army). The 16-game screen is done (§9): the army's share at attacks
  0.28 → 0.42, deaths alone unchanged (they are the roles'), GATHER over-moving. Checks before the 48 (§10): the
  nobody-went redraw on losses added; GATHER's hops come from §8's clamp (wrong for GATHER and ATTACK, the labeller
  re-targets) and the commit model's move odds in Gary's states. The commit model's P(move) at gather points came from
  channel 8 spread over the units' cells (the data: one cell), fixed in every build (§11); Option 1 (the clamp for
  DEFEND_BASE only, GATHER and ATTACK re-targeted). The 96 (§12-13): paired score -0.034 [-0.089, +0.018], the army's
  share at attacks +0.051 [+0.012, +0.090], fighters in no asked cluster -0.028; most intent spells send the main no
  order. Folded into gt1dev on the user's call (gt0.55dev, §14). Why (§15, 0 games): the main in a fight is never
  asked (58-65% of spells), and a switch out of contact rarely brings an order. The commit model can't tell a fresh
  intent from a standing one, and the hazard reads the missing commitment (none when it fires 67%, the pros' 2%; x3.9).
  Proposed, 0 games first: the intent's age as a commit input, and the commitment in contact as the data counts it;
  then a 16-game screen. The 91 nobody-went draws are mostly covered (4 of 91 uncontested over 60 s).
  Both steps checked in 0 games (§16):
  - The age input (option `intentage`) brings the held-out P(act) on an intent's first tick to the pros': ATTACK 0.59
    against their 0.64. Its standing ticks go to theirs too (0.23). There is no tick-0 shortcut, and the destination
    is unchanged.
  - Re-queried on IN304's questions, ATTACK's first question acts 0.48 (it was 0.24). The spells sending none fall only
    85% to 81%, because most are never asked.
  - The pipe check's criterion 2 passes on one game (4 of 5 army-active moments; gt1dev 3 of 5).
  - The commitment as the data counts it (every army order of 4+ supply sent 2+ cells, whoever gives it) would cut
    the main's "none" at the switch from 67% to 24% (ATTACK) and 59% to 23% (GATHER), measured on Gary's own replays
    through ingest/army_dataset.py.
  - The play-side fix is built: option `ordercommit` (first named `incontact`, an older option's name, so it never ran
    until renamed). On a test game its commitment matches the data's count on the same replay ("none" 19% and 19%).
  - The 16-game screen (§17: IN305a, gt1dev+intentage+ordercommit, against IB305a, gt1dev replayed; gz1, 2026-11-27):
    3 of the 4 criteria move as written. The main has no commitment when the hazard fires in ATTACK 31% and GATHER
    25% (baseline 75% / 63%). ATTACK's hold median is 15.6 s (6.2 s). ATTACK's first question acts at 0.45 (0.21).
    The fourth misses narrowly: ATTACK spells sending the main no order are 76% (88%; the bar was under 75%). The
    paired score is -0.047 [-0.125, +0.031].
  - The 48 (§18: IN306a against IB306a, seeds 4006-4011). The commitment and first-question gains held (ATTACK
    "none" at the hazard 67% → 39%; P(act) 0.25 → 0.48). The holds and the army's measures did not move. The score
    is measurably worse by supply: -0.083 [-0.161, -0.005]; the critics' intervals hold 0. Not folded.
  - Why (§19, 0 games): `intentage` changes the commit model, with more first-tick engages and fewer standing GATHER
    moves. The arm's mid-game losses fit it. `ordercommit` leaves the commit model as it was (within 0.02) and matches
    the data's count over 48 games. Holds stay flat because the engaged spells it adds end at about 16 s. Proposed:
    park `intentage`; `ordercommit` alone (a 48 against IB306a) or adopted as an inputs-as-data fix, the user's call;
    then the fight layer and #69.
  - `ordercommit` alone (§20: IN307a against IB306a, 48 games): not measurably worse (supply -0.021 [-0.094, +0.047],
    critic -0.068 [-0.168, +0.027]). The hazard keeps the data's count, and the labelled shares are nearer the pros'.
    Ready to fold into gt1dev as an inputs-as-data fix (the user's call). `intentage` stays parked.
  - Folded on the user's call: gt0.56dev (§21). Next: the fight layer's audit (docs/FIGHT_AUDIT.md).
- **The fight layer (audited 2026-11-28, docs/FIGHT_AUDIT.md; nothing built):**
  - Deaths alone: 15-16% of fighter deaths against the pros' 9%, mostly in the role model's hands.
  - The main is withheld from the commit layer within 12 tiles of any fight: a quarter of those fights are
    skirmishes, and the army's share at attacks is 0.3 against the pros' 0.59.
  - **Parked under the maintenance cap** (the user's call, 2026-11-28; docs/REFOCUS.md §6 row 6: real G1 micro work,
    not a Phase 2 deliverable): option 1, the role datasets rebuilt with #52's extras and the role model retrained; and
    option 3, the lone retreat. #52 stays open.
  - Option 2 (the arbiter's seam for the intent's reach) is Phase 2's. Its 0-game check (docs/FIGHT_AUDIT.md §4): no-go
    as written. The 12-tile radius withholds none of the main (median), and the fight's members would withhold more.
    What holds the main unasked is the turn: the role model takes 58% of the arbiter's turns in unasked ATTACK
    spells (the army layer 1%), and those spells last 5.5 s. Proposed instead: the army side's turn shared when the
    fight layer acts.
  - Built as option `armyturn` (2026-11-28, docs/FIGHT_AUDIT.md §5). Its 16-game screen: the main asked in ATTACK
    spells 35% → 81%, the army's share at attacks +0.092, the score +0.109 by supply. But fight micro fell 19% (bar 10%).
    v2 (§6: after the fight's queue, one shared turn that uses the hands a commit tick): the main asked 74%, micro -4%,
    the score +0.078, but the army's share at attacks -0.006 and more ground fighters outside asked clusters.
    **Parked** (the user's call, 2026-11-28): the code and tests stay, off; a v3 or v2's 48 is where it picks up.
- **Phase 2's remaining deliverables** (docs/REFOCUS.md §4.3):
  - The mid-game directives: `PREP_VS_MUTA`, and `PREP_VS_LURKER`'s turret cut, so answers.py can retire and Q3 is
    explained by the trunk. The design and the 0-game counts are in docs/DIRECTIVES.md.
    The pivot to conditioned leaves (§8-9): Step 2's 0-game gate passed regression, placement and unknown, failed both
    flips (muta +0.021 against 0.050; lurker no effect). Option A, hindsight labels (§10), the same: muta +0.023,
    lurker the wrong way; wrong bits safe. An input nudges, not steers; the lurker side's next step is the user's call.
    Step A (§11): PREP_VS_MUTA observed, the trunk's turret cap (trunkcaps); 8 told-lurker drills: turrets 7 with
    and without the cap (pros 5): the lurker plan starts late or never (the belief's lag). The 48 waits on the user.
    The lag's audit (§12): the re-simulator counts burrowed/cloaked units as seen without detection (every dataset,
    every matchup); the belief stays near the spire prior on Gary's thin view; 2 of 6 games unscouted. Fix A first.
    Fix A + B (§13): seen_detected in the re-simulator (parity 96/96), the belief refitted (V2 not pinned): the cap
    still can't bind before Gary's 6-7 min turrets. The user's call: the 48 without the cap, V2, or scouting.
    The 48 (§14, V2 pinned, no cap): score even/better, guardrails held, Q3 clean; one bar misses (lines covered
    by +150 s 74% against gt1dev's 85%, SCVs lost unchanged). **Folded (gt0.57dev, 2026-11-29, §15)**: answers.py
    retired from gt1dev (gt1 keeps it until a promotion); the sighting states' scan cover fixed (play within 0.031 of
    the data on the check game). Follow-up: the sighting data with the sweep's real length (208 frames), and a refit.
  - The early G4 check: **done (2026-11-29, §15.4-15.5, 24 games):** the card's milestones held under b_rank and
    c_rank (96/96 each, later and wider); the macro gap +0.15 to +0.28 from idle and late SCVs; APM 104, 64, 60.
    Open: the hit-reaction measure (unresolved on 8 games), the economy's upkeep under slower hands.
  - **Phase 2 closed (2026-11-29):** intent and ordercommit (gt0.56dev), answers.py retired with the V2 belief and
    the directives (gt0.57dev), the detected-view parity fix, the early G4 check.
- **Phase 3 (completed 2026-11-30):** step 1, the offline ceiling audit, **done 2026-11-30** (docs/PHASE3_AUDIT.md,
  eval/ceiling_audit.py, 0 games): the trunk's tables trail the ceiling by 0.14 / 0.13 nats a moment (AUC +0.13), and
  the gap is the player's own state (own style, Factories, SCVs; Command Centers, supply: 61% / 63% closed). Verdict:
  adopt those facts on a held-out check, no discovery loop. Next on the user's call: the own-state fields (0 games),
  a second matchup's trunk (its own audit first), or live play-testing.
  Step 2 (2026-11-30, §5): own style and coarse economy gain held out but suppress or delay directives on Gary's
  style-3 games (and the SCV field under slower hands): none adopted, the machinery in and off. **Phase 3 closed
  (2026-11-30).** Next on the user's call: a second matchup's trunk, or live SC:R play-testing against gt0.57dev.
- **The trunk's second matchup, PvZ Protoss (docs/PVZ_TRUNK.md):** Step 1 offline done 2026-12-03 (data, V2-style
  belief passing Gate 1, scouting, the pros' choices, the ceiling audit). Step 2a done 2026-12-04 (§8: the
  Corsairs' gap is movement more than timing; the hydralisks-seen field rejected; `gp1dev+trunk` observes
  `PREP_VS_DEN`). Step 2b waits on the user: the air orders' pipe check, then `PREP_VS_DEN` goals on told-lurker
  drills. Step 2b done 2026-12-04 (§9: the air pipe clean but for the ask cadence, option `fairask`; `PREP_VS_DEN`
  goals give an Observer about 2 min earlier where they fire, 0/8 spire false starts; the read fires in 5 of 11
  lurker games). Step 2c done 2026-12-05 (§10: fairask fails, stays off; the 48-game guardrail holds on score,
  gap and false starts, but a Robotics Facility goal looped 16 times: hold). Step 2d done 2026-12-05 (§11: option
  `trunkretry` backs off and avoids failed spots; drills 91% against 64% Observer by 12:00, no loop; **gp1dev
  promoted to gp0.40dev** with trunk, trunkgoals and trunkretry). Open: the executor's lost place orders at some
  main tiles (Backrooms 4008), the commit question's timing (Coach Q5's supply wording fixed 2026-12-05, gp0.41dev). Step 2's
  original plan: gp1dev's scouting
  (it sees the Spire half as often, twice as late), then `PREP_VS_DEN` in observe mode, an "enemy hydralisks seen"
  field checked first; no anti-mutalisk directive (base rate). Follow-up: the Terran building sight radii (9 against
  the game's 8 or 10) with a TvZ_T refit (the Zerg's were fixed 2026-12-05 in ZvT Step 1).
- **The trunk's third race, ZvT Zerg (docs/ZVT_TRUNK.md):** Step 1 offline done 2026-12-05. Steps 2a and 2b done
  2026-12-06 (§8): `PREP_VS_MECH` as goals in gz1dev since gz0.33dev.
  - Done: the data, the Zerg sight radii, the TvZ_Z V2 belief, scouting, the pros' choices, the ceiling audit.
  - Step 2a:
    - gz1dev's games read offline: Scourge against Factory and Starport 7% against the pros' 61%, Lurkers against bio
      23% against 70%;
    - own style rejected by its per-style bar, so `PREP_VS_MECH` is pinned on v1;
    - `gz1dev+trunk` observes it (opt-in; the default and dev builds unchanged).
  - Step 2b (§8.5-8.6), with the bars written first:
    - styles decorrelated (gt1dev told its plan; `eval/league.py --map-seeds 1`);
    - 96 drill games: Scourge by 10:00 in Factory-and-Starport pairs 4 of 6 against 2 of 6;
    - bio at its bars (2 starts in 16);
    - the join 16 of 16, after fixing the Zerg goal act (MORPH, not TRAIN);
    - folded in.
  - Open:
    - starts in only 7 of 15 mech pairs: the belief never saw the Terran main (looked=0), so scouting comes first;
    - `PREP_VS_BIO` (under the contrast bar);
    - a shrunk own-style field once there are more games per style;
    - an army-sighting field for the TvZ_Z tables;
    - the Terran building sight radii with a TvZ_T refit.
- **The external-bot benchmark (docs/EXTERNAL_BENCH.md):** harness built 2026-12-06. Gary plays Steamhammer (MIT,
  outside git) in a lockstep OpenBW network game through its usual interface. Benchmark only, never trained on.
  - First games: gt1dev lost to a 10-pool Lurker rush (7:26); gp1dev beat a 9-pool speed all-in (11:57).
  - **Baseline v1 (B002, 2026-12-06, §6), 28 games on 8 maps** (W-L-T):
    - TvZ gt1dev 0-6-2;
    - PvZ gp1dev 0-3-5;
    - ZvT gz1dev+trunk 0-8-0;
    - the gt1 reference 2-2-0.
  - Open:
    - issues for B002's ranked blind spots (§6.3):
      1. early Zergling defence (8 games; gt1dev has no Bunker, which gt1's alarm posture builds). The seen-only
         start (`seenalarm`, docs/DIRECTIVES.md §17.1) held the drill but failed two bars, so it is not adopted. Next,
         under a new bar: a pool with one Hatchery seen, an earlier scout on four-player maps, and a Protoss posture
         for a seen pool (B002 PvZ k7);
         Audited across all 3 races (docs/EARLY_DEFENSE_AUDIT.md, Task 40a, 0 games). Next is Task 40b, with its bars
         written in §5 there:
         - one race-keyed `RushSignals`: the pool and hatcheries seen, proxy production, enemy static defense near
           Gary's bases, and enemy supply at the door;
         - a trigger dry-run on 504 games' records;
         - the TvZ seenalarm v2, a PvZ Gateway posture, and the ZvT alarm read from buildings, with hysteresis and
           drones allowed;
         - the pull's cap time-keyed, a natural with no town hall counted, and a Zerg drone pull;
         - rallying to the Bunker while the posture is on;
         Task 40b-1 done (0 games, §6 there): the rush inputs as MacroNet inputs (`rushmacro`) and the pull fixes
         (`pullfix`), both opt-in. The inputs move the crisis odds in Zerg, and a little in Terran (corrected in
         Task 40b-1b); T's and Z's early losses run through the dice decoder and gz1dev's alarm build.
         Task 40b-1b done (0 games, §7 there): the Nexus against a pool was a dice draw plus a silent money wait and
         an unchecked walking builder; neither threat-gated sharpening nor re-asking held goals is a safe win, so no
         option was added. Next is Task 40b-2, after review (trimmed, §7.4): R1 TvZ +`pullfix` and
         +`pullfix+rushmacro`, R2 PvZ +`pullfix`, R3 ZvT +`rushmacro` and +`rushmacro+noalarm`, paired on map and
         seed; then G1-G3 (G3 recommended as "0 early losses and G2's bars in the mirrors") and Steamhammer last;
         Task 40b-2 done (192 self-play games, 64 pinned Steamhammer games; §8 there): `rushmacro+noalarm` folded
         into gz1dev (gz0.34dev; R3 0/8, G1 0 alarm starts, G2 and G3 pass). `pullfix` stays opt-in: it moved no
         early loss (R1 5/16 as gt1dev, R2 1/16 as gp1dev) and loses SCVs on the walk to the natural. Open:
         - the Terran and Protoss opening read before the door: the rush inputs into the build's choice (the second
           Command Center at about 2:51 meets a 9-pool with 0-2 supply of army; every pinned Steamhammer pool beat
           gt1dev early, 7 of 8 gp1dev), learned, not the pull;
         - a 16-game ZvP macro check of gz0.34dev (the 8-game ZvP read: supply −0.062 [−0.125, +0.000]);
         - `pullfix`: either drop it or keep the cap of 8 and test only the natural count with a walk-loss bar;
      2. gz1dev out-droned in ZvT (8 of 8). Audited (docs/ZVT_TRUNK.md §9, Task 37), 0 games:
         - at 3:00 its Drones match the pros' (12 against 11);
         - B002's 5:00 gap is early-pressure losses (3 of 8: BunkerNatural ×2, BBS);
         - two pool-first rolls;
         - an Extractor on 8 Drones or fewer, which the macro model chooses in 63% of games (the pros 7%).

         Next: a told two-Barracks drill reading gz1dev's alarm, and a teacher-forced check of the Extractor odds;
      3. no main scouting, and the belief defaulting to "spire first" with no zergling-pressure read. Audited across
         all 3 races (docs/SCOUTING_AUDIT.md, Task 39a, 0 games). Task 39b done (§4.0-4.6 there): `comsatdue` in
         gt0.60dev, `scoutpath` and `flyercheck` in gp0.43dev. Left open:
         - `watchpro` lifts the plan tech seen (TvZ 20 / 40% to 53 / 73%) but costs workers at 8:00 (SCVs -2, -5
           against told9; Probes -3.5): a stay that leaves when chased (the pros' scouts mostly die there) or a later
           draw, re-drilled with more pairs;
         - `scoutpath` for the Terran: 2 of 3 on Colorless Fate (the miss a Zergling kill on the route): a re-check;
         - `postsmain`: the Overlord leaves at 4:30, before the Protoss's tech; a later leave (the pros' Overlord at
           the main 31 s at 4-6 min) needs its own drill; ZvZ undrilled;
         - the draws (`watchpro`, `comsatdue`) are seeded by game seed and slot only, so a league round's maps share
           one draw a seed;
      4. the contrast gate holding `PREP_VS_LURKER` and `PREP_VS_DEN` at P_pro 0.82-0.84: audited (§16.1), and no
         race-agnostic rule passes. That cell needs more evidence (blind spot 3), not a looser gate;
      5. money banked in long games;
      6. won PvZ positions not closed;
    - the next milestone rounds on the same maps and seeds (ZvZ; Steamhammer Protoss), and a tie rule for 20:00;
    - seeded games (Task 38, §4.1): seeding is the default and is the same game to 3:59 (frame 5735), then a bot-side
      drift. Next:
      - a comparator by id for Steamhammer's `std::set<Zone *>` and `std::set<const UnitInfo *>` (via
        `patch_seed.py`), then two runs of one seed;
      - one game with the sha256 seed values, and a second seed for variety (not played: the 6-game cap);
    - command results aren't reported in LAN mode (as live);
    - only the Windows build exists (WSL2 needs `sudo apt install build-essential cmake`).
- **The live human games 5 and 6 (2026-12-05, docs/PROGRESS.md; gt0.58dev, gp0.41dev):** done: the Protoss's
  unpowered build spots live (`livepower`), no fire for units that can't hit the enemy (`canhit`), a trunk goal's money
  kept and held (`trunkhold`), a late Lurker sighting scoring the anti-lurker directives (`trunklate`), an Academy and
  a Comsat Station in TvZ's PREP_VS_LURKER (`trunkcomsat`), `trunkretry` in gt1dev, Coach's side, matchup and supply
  words. Open:
  - `livepower` is checked only offline (human game 6 re-simulated) and headless it does nothing: the next live PvZ
    game is its test (failed builds, the Probes' trips);
  - the plan belief and the pros' tables end at 10:00 (the late sighting is a stop-gap, AGENTS.md);
  - the commit model sends air units toward the Zerg's side (overlord hunting, as the pros do); a Corsair group near
    Hydralisks is the army layer's choice, not the fight roles', and still happens;
  - the role datasets (data/interim/roles) are not on disk: the pros' role labels for Corsairs couldn't be checked.
  - The paired guardrails (Task 30) caught two regressions, fixed at gt0.59dev / gp0.42dev (the Medic out of
    `canhit`, PvZ's late trigger without the Den) and passed again on 64 games (Task 31, docs/PROGRESS.md). Open: TvZ's
    bank at 15:00 by the arms' medians (+278 against a 150 bar; paired +5 [−406, +422]), for the user's call.
- **The army (narrowed in round two):** no hold on the commit model's commitments (measured as not missing); the retreat
  hold (option `retreathold`) as a pipe fix: 16 games 2026-11-24, retreats made/asked 0.13 to 0.26 (the pros 0.78), as
  written, but the units no farther from the enemy 2 s later than without it (eval/retreat_gain.py); kept off, for the
  user's decision; an owned army intent only after the 0-game
  read of units taken from one cluster by another's order (§3.4), not a veto on Phase 2's top-down intents.
- **Maintenance cap:** other fidelity work only for regressions caught in watched games. Paused: (c)'s unstarted
  items (the army at home at 15-20, the PvT tanks) and units alone (below).

## The previous direction (2026-11-12): judged per situation, in every matchup (superseded 2026-11-23)

After the three live games (docs/PROGRESS.md): the rounds and the gap score never showed that Gary's tanks don't
siege against a Zerg, and one viewing did. The work is judged by what a pro would do in the situation Gary is in
(`eval/judge.py`), in every matchup, not by counts a game and not in one matchup first. The steps, in order (an item
gets its issue when it is started; the ones marked "to decide" are proposals, not agreed):

**The order from 2026-11-17 (the user's call, on a review of the week: the tank work fixed the flipping and moved
no top-level measure; most faults found were in the pipe between a model's odds and what Gary carried out, and
apply to every drawn decision; one mode in two matchups took five days):**
a. Done 2026-11-17: the siege work stopped; the mines folded into gt1dev (gt0.40dev, option `minemodel`); `rates`
   for gp1dev and gz1dev judged (RB274a, RR274a): no change in storms (the cast rule's, not a draw), Lurkers in too
   few games, so it is measured in b's table. Each further ability time-boxed to about a day.
b. One check of what a model asks against what Gary carried out, over every drawn decision, layer and race (the
   model's odds on Gary's own judged moments against the transitions it made, by fifths of the odds): the check that
   found every fault of the week, as one table. v1 done 2026-11-17 (`eval/pipe_table.py`, docs/PROGRESS.md): the
   fight and commit layers of every race from played rounds; it finds four of the five known faults. Left: one
   record per fight draw of the Terran and the Protoss (the stage each fault is at, the source of the unasked); the
   Terran's retreats (a fifth of those asked in TvZ); `rates` for gp1dev and gz1dev, proposed to fold on it.
   v2 (2026-11-17): the draws logged, the pros' held-out games as the reference. Found, ranked: retreats short in
   every side (0.18-0.47 for the pros' 0.78-1.02), lost between the order and a move seen; the Terran's PvT and TvT
   fights take the likeliest role (modedice); mines against a Protoss. The user's call: chase these or go to c.
   Done 2026-11-18: the retreats' point (option retreatfar, 6 tiles past the group: they get away, seen as retreats
   0.22-0.49 for the pros' 0.78-1.02; the rest is the turns after it), folded into gt1dev and gp1dev with `rates` into
   gp1dev and gz1dev (the user's call); a hands fix in every build (moves clicked on units). Left, not chased: a
   retreat held for its stretch, the Terran's PvT and TvT fights drawn, mines against a Protoss. Next: c.
c. The upstream decisions ahead of the remaining abilities: the army's positioning and engagements (where the army
   leaves the tanks), and finishing games (item 6 below, the commit layer). So far (2026-11-18, docs/PROGRESS.md): the
   floor off in gt1dev (gt0.44dev) and league games ended at the critic's gg (the user's calls); the standing read:
   out of contact no layer gives a standing unit a short order (eval/calm_check.py: the pros 1.59 a fighter a minute,
   Gary 0.31), and half the commit questions were about clusters smaller than its data's (fixed, gt0.45dev). The calm
   layer (the user's call): folded into gt1dev (gt0.46dev; a new fighter's first rest the pros' 8 s). Army orders now go
   to whole clusters (gt0.48dev and every build: the commit orders the pros' size, the spread nearer). Units alone
   unchanged (0.40, the pros 0.20; read in docs/PROGRESS.md, parked 2026-11-22: the calm layer's one-unit orders the
   next lever). Paused 2026-11-23 under REFOCUS's maintenance cap: home at 15-20 (the old army stays home twice the
   pros'), the PvT tanks.
d. One live game a race, watched, before more decoder work: done 2026-11-23 (Phase 0, step 4).
e. gt1dev against gt1 measured again (paired, and the fidelity measures per window: -0.188 [-0.302, -0.078] on
   2026-11-11), since promotion turns on it: done 2026-11-23 (Phase 0, step 2: -0.219 [-0.294, -0.141], nearer the pros
   in every window).
f. A 16-game round read only for a severalfold change in a rate, never for a ranking (the judge's ranking moves
   about 0.06 between rounds of one build).

The steps as first written (2026-11-12), kept for what they hold:

1. **The judge, states (v0 done 2026-11-12, docs/PROGRESS.md).** Would a pro's unit be in this mode here: the Siege
   Tank, against the pros of TvZ, PvT and TvT, on gt1dev's latest round of each (sieged 0% for a pro's 53%, 15% for
   51% and in the wrong situations, 23% for 34% and 2-6% where the pros are surest). Sharpened with the unit's recent
   past (held-out AUC 0.72-0.81; the instant alone 0.68-0.76). Still to try: the enemy's state (static defense
   finished or not, its sieged tanks), the map's lanes. Never an input that tells the unit's own mode (its type,
   order, cooldown, motion; its neighbours' modes).
2. **The judge, every race's states and the one-shot abilities (started: stim, mines, a Lurker's burrow and
   unburrow, Storm, each in every matchup with the pros' data).** Left: the states the re-simulator's observation
   doesn't report (a Lurker burrowed, a unit cloaked, a Marine in a bunker) and the inputs it lacks (energy, a
   Vulture's mines): the re-simulator's observe gains those fields, the response datasets built again with them;
   then scans, Irradiate, the merges (the re-simulator prints no units for a merge), Dark Swarm, Plague, Ensnare,
   Maelstrom, Stasis, Recall. One table of matchup by ability (a script that prints it from the kept judges).
3. **What the judge flags, the most visible first, as shared fixes.**
   - Siege, Tank Mode and mines against a Zerg: the TvZ response dataset relabelled with the mode roles as the PvT
     one was (pvtmodes, #60), the role model trained on it, the modes drawn (modedice). The judge: tanks sieged 0%
     for a pro's 57%, mines laid 0% for 3.3% (and the Vultures kept where pros don't: 48% of their situations).
     Done 2026-11-12 (gt0.36dev, option `tvzmodes` in place of rl1, the user's call): in 16 games its tanks sieged
     61.3% of their fight moments for a pro's 54.3%, mines 9.6% for 6.3% (TM256a). Its paired rounds (96 games against gz1,
     the old fights replayed): -0.029 [-0.083, +0.029], no measurable difference, so kept; over the 96 its tanks
     sieged in 58.0% of their fight moments for a pro's 54.7%. Left: its
     line flatter than the pros' (sieged a third of the time where the pros are a tenth). Written before its rounds: it is a fidelity change, judged first on the
     judge in 16 games (tanks sieged per situation from 0% toward a pro's 57%, mines from 0% toward 3.3%: severalfold,
     so 16 games show it) and the fight gap per window; then 96 paired games against gz1 with gt1dev's baseline
     replayed (gz1 is gz0.10 since the last one), where the pairing resolves about 0.08 of the paired score: kept in
     the dev build unless it loses more than that, and if it does, reviewed (the records) before it is dropped.
   - Stim against a Protoss and a Terran: never (0% for a pro's 11.8% in PvT), because the stim model's inputs were
     a table of Zerg fighters (gary/policy/stim.py KINDS; race-keyed since 2026-11-12, the PvT and TvT datasets and
     models trained): it stims there now, 1.9% of its Marine-moments for a pro's 10.5% (PT258a), in the right
     situations. The decoder drawn at the model's odds (option `stimdice`, 2026-11-12, 16 games in each): the
     rate nearer against a Zerg (9.7% for a pro's 11.3%, the interval holds zero) and the timing less sharp (the
     judge's ranking 0.70 to 0.61), hardly a change against a Protoss (2.2% for 6.0%): not adopted. Left: the stim
     model's inputs (the judge's history inputs: the enemy near 2 and 5 s ago, seconds in the fight, seconds since its
     last command), then the dice again. Against a Zerg it stims a third less than a pro would (7.8% for 11.4%), least where
     the pros stim most: its decoder's HP floor and threshold against the pros' per situation.
   - Mines against a Protoss and a Terran: half and a sixth of a pro's (1.5% for 3.0%, 0.4% for 2.3%; 4.0% for
     7.2% on PT258a), laid in the right situations: with the tanks' item above (the mines' odds were the weighted
     ones too; at the pros' rates Gary lays a fifth of a pro's).
   - gp1dev's storms, back (gp0.33dev: fightrules had dropped the cast rule since gp0.20dev; SJ254a: 4.6% of its
     Templar-moments for a pro's 7.1%, in the right situations): the rest of the gap is the cast decoder's rate, or
     the Templar it merges before they have the energy (26 a game, 8.6 Archons). The burrow and unburrow of
     Lurkers standing where the pros' don't (79% of gz1dev's Lurker situations: at home, by its buildings). To settle first: gt1dev's
     TvZ fights are the RL checkpoint rl1 on the older labels, so the relabelled model replaces it or the RL run
     starts again from it. Judged by Gary's line against the diagonal, the fight gap, and 96 paired games not worse
     (the minimum detectable effect written first).
   - gt0.37dev's 96 games against gz1 (2026-11-13, kept: paired +0.000 [-0.068, +0.068]): the flipping is gone, a
     sieged tank leaves the mode at a pro's rate (0.38% to 0.54% for 0.44%). Its tanks entered it at under half a
     pro's rate: a decoder's bug (the mode model's half-second odds over a tank's 1.2 s between turns), fixed in
     gt0.38dev: 1.88% for a pro's 2.16%, sieged 45.5% of their fight moments for 51% (16 games). Left, in order: (a)
     its tanks sieged where a pro's aren't (34% of the moments the judge gives under 20%, a pro's 3%) and leaving the
     mode more than the model asks: against a Protoss the army's moves unsieged tanks inside fight moments (staysieged
     looked 12 tiles round the tank, a fight moment holds units 24 tiles round the enemies), fixed in gt0.39dev
     (leaves 1.51% to 0.89%, sieged 30% to 39% for a pro's 52%; against a Zerg 0.61% to 0.42% for 0.44%); what is
     left against a Protoss: the model asking less there than a pro does (entries 1.67% for 2.35%), leaving more
     (its odds 0.63% for a pro's 0.45%), and the army's keys just before the fight reaches a tank (0.21%); (b) mines at half a pro's rate (3.0% to 4.6% for 6.2% to
     6.5%) and placed no better than chance (ranking 0.50 to 0.57 for 0.72): an event model on the judge's inputs,
     as the tanks got (option `minemodel`, gt0.40dev, 2026-11-17, PM273a, HM273a: the rate at the pros' in both,
     the ranking 0.55 to 0.67 against a Zerg and 0.72 to 0.67 against a Protoss; left: a pro's mine comes 0.8 s after
     a command to the Vulture, the end of a move, Gary's 6 s; a third to a half of Gary's mine commands go to Vultures
     kept in the selection, not the one decided for (booked since gt0.41dev; narrowing the order is a change to measure)); (c) done 2026-11-17: the fight gap
     further at 15-20 minutes is the army near the enemy and raids answered faster and with less HP lost than a pro's
     (gz1's raids are not a pro's)
     (eval/gap_windows.py --features; docs/PROGRESS.md), nothing to fix.
   - The tanks' siege in every Terran matchup: they flipped in and out of Siege Mode seven times as often as a
     pro's (a sieged tank leaving it in 3% of its fight half seconds, a pro's in 0.45%; eval/mode_hazard.py). Found
     2026-11-13 (docs/PROGRESS.md): the dice drew at the trainer's class-weighted odds (option `rates`: every race's
     draws at the pros' rates), the army's moves unsieged tanks in a fight (option `staysieged`), and drawn modes
     lost their turn. With both options the flipping is gone and the judge's ranking is up against a Protoss (0.62
     to 0.68), but the tanks siege too late (sieged 29% for a pro's 51% in PvT, 42% for 49% in TvZ) and mines fell
     (1.3% for 6.5%, 5.5% for 10.3%): the role model's odds of a siege are flat over the situations where the pros'
     are steep (a pro sieges in 6% of the half seconds of the likeliest fifth, Gary in 2%). Next, in order: (a) done
     2026-11-13 (option `modemodel`, gary/policy/modes.py, train/modes.py): against a Zerg the tanks siege where the
     pros do (the judge's ranking 0.62 to 0.76, the pros' 0.72), against a Protoss as before (0.68); the share still
     31% for a pro's 50% in both, because of where the army leaves the tanks (its moves end 29 sieges a game in PvT
     with no enemy near). To decide with the user: fold `rates`, `staysieged` and `modemodel` into gt1dev now (the
     flipping gone, the ranking up, the fight gap nearer in PvT, the paired score no worse on 16 games; the share of
     moments sieged lower than gt0.36dev's) or after the army's part. (a2) The army layer's moves of a sieged line,
     from the judge's moments by who last moved the tank. (a3) Mines by an event model on the judge's inputs.
     (b) The TvZ role model trained with the unattended units as keep (`train.roles --unattended-keep`, 50 minutes
     of GPU), or made needless by (a). (c) `rates` for the Protoss and the Zerg, whose every decision is drawn:
     their decisions' rates a half second against the pros', 16 games each. (d) Where Gary's Vultures are when the
     pros lay mines (the model's mine rate on Gary's Vulture-moments is a fifth of the pros' on theirs).
   - The Zerg's fight orders dropped after three failed selections (fixed in part, gz0.26dev: orders carried out
     tripled, the median 26 to 76 a game; 28 a game still drop when a lone click takes another unit that isn't a
     like one beside it: the records say what was selected instead).
   - The bridge's commands added on 2026-11-12 (siege, Tank Mode, the merges, a Scarab or Interceptor) seen sent in
     a live game once Gary sends them; a LAN game with tools/parity.py for the DLL's stim and ammo fields.
4. **The judge among the promotion rule's fidelity measures** (AGENTS.md), once it covers the three races' states
   and abilities. To decide: it changes the rule.
5. **A live game a race at every checkpoint, judged.** Replays against the computer can't be re-simulated, so the
   judge reads a live game from the bridge's snapshots (one a second: the moments built from them, to write) or
   from a LAN game's replay.
6. **The judge on the other fight decisions** (retreat, which enemy to shoot), after the abilities: whether a role
   for a group every half second can look like a pro at all, or the fight layer needs targets per unit.
7. **Reinforcement learning parked** (the user's call, 2026-11-17) until the fight layer has an output for every job,
   the decoders are checked (b above) and a reward ranks checkpoints as games do (#53). League games end when a side's critic reads it lost (decided 2026-11-18, the user's
   call: `eval.league --gg`, 10% for a minute, #62; docs/PROGRESS.md).

Carried over, not dropped: gp1dev's leads from its promotion verdict (its first fighters standing still at 0-5
minutes, the Corsair count, the army it keeps); the Terran's gas in the live game (six Barracks on two refineries,
2,110 minerals banked at 15:00); Probes lost to a raid past the pull's 8 supply.

## Learning (the self-play program, docs/SELF_PLAY.md)

- [#47](https://github.com/vibrunazo/gary/issues/47) Pipe checks: do the learned layers' decisions reach the game, and do
  their inputs in play match their training data? (placement fixed, widespot; the macro's enemy history and the
  bunkered units, seenall and armyseen; tests/test_inputs.py checks the inputs now; the decisions so far as the replays
  count them in every build, 2026-10-31; left: the fight roles' extras, #52)
- [#50](https://github.com/vibrunazo/gary/issues/50) Play and the replays count units differently: workers in gas buildings,
  turrets, the in-building queue's units, undetected cloaked units (the dataset's)
- [#28](https://github.com/vibrunazo/gary/issues/28) Commit decision: a learning signal from locked paired branches
  (the signal weak: scored by the critic too, nothing beats the deployed model's preference in 941 pairs; next, pairs
  again on gt0.14dev's fixed inputs, several dice per arm, or a decision with longer consequences)
- [#51](https://github.com/vibrunazo/gary/issues/51) Gary-Z's builds and burrows: the lurkers fixed (they never came up again);
  its builds held production (fixed, gz0.9dev); left: 99-233 burrows still refused a game, the late game of a
  losing Zerg (builds without drones)
- [#48](https://github.com/vibrunazo/gary/issues/48) The Zerg's macro model counts the units in its eggs twice; the fix
  (option eggs) lost 96 paired games: no rule leans on it; the right counts move the model off zerglings to
  Hydralisks and it slows (its counts a momentum cue): eggs with the macro trained on Gary-Z's own states next
- [#52](https://github.com/vibrunazo/gary/issues/52) The role models' inputs: Gary-Z's enemy HP fixed (gz0.5dev), the Terran's
  extras 3-5 in a rebuilt dataset and model (runs/roles/20261026-090057, not deployed: the next roles run's start)
- [#53](https://github.com/vibrunazo/gary/issues/53) No fight-scenario reward ranks the roles checkpoints as games do: a reward
  that counts what fighting costs the rest of the game, or 96 games
- [#54](https://github.com/vibrunazo/gary/issues/54) Build styles by name for each side, every game labelled (done: every
  matchup's catalogue, each race's model trained with them, the style check in every matchup, one Zerg macro model for
  every matchup in gz1dev, gz0.11dev, and gt1dev, gt0.24dev, the Protoss's in gp0.4); left: why Gary-Z's own states draw
  more lurkers and scourge from the shared model, and the citadel-first plans played as robotics (PvP 19%, PvT 50%)
- [#57](https://github.com/vibrunazo/gary/issues/57) Gary-Z banks the gas it mines (920 at 10-15 minutes, pros 499)
- [#58](https://github.com/vibrunazo/gary/issues/58) Gary-Z's builds per style: style 2 played as itself 31%, the third Hatchery
- [#59](https://github.com/vibrunazo/gary/issues/59) Fold the dev manifests' execution fixes (parkmany, gaswaits, the gas head)
  into gt1, gt1dev and gz1 (the inputs done, gt0.12 and gz0.5, 2026-11-11: what tests/test_inputs.py showed the playing
  builds lacked; left: parkmany, gaswaits and a gas head for gt1's model, and gz1's eggs, builtcount and pendown, which
  the test can't hold apart while gz1 reads the pros' history)
- [#55](https://github.com/vibrunazo/gary/issues/55) The opening economy: new workers sent at once, the first worker first,
  workers on gas the macro model's decision (gastarget, gt0.20dev: style 2's natural 3.6 minutes, pros 3.2; the Zerg's,
  gz0.7dev); left: about 100 minerals mined behind the pros by 2:00 (the split, doubled fields, idle builders; Gary-Z's
  first Overlord at 58 s, pros 53)
- [#29](https://github.com/vibrunazo/gary/issues/29) Why army dataset v5's commit models trail the deployed one in games
  (not the bunker counts: with armyseen v5 still trails, -0.039 over 96)
- [#3](https://github.com/vibrunazo/gary/issues/3) Close out won games (the hunt imitated: its labels on the deployed
  commit model next)
- [#11](https://github.com/vibrunazo/gary/issues/11) Learn from game outcomes
- [#12](https://github.com/vibrunazo/gary/issues/12) Macro model with game history (a sequence over recent events)
- [#39](https://github.com/vibrunazo/gary/issues/39) Anticipation: target inference for enemy groups
- [#40](https://github.com/vibrunazo/gary/issues/40) Opponent model: a belief over the enemy's plan
- [#42](https://github.com/vibrunazo/gary/issues/42) The army model's fight estimate from Gary's own fights
- [#45](https://github.com/vibrunazo/gary/issues/45) The macro answers what the scout sees, without the scripted answers
- [#35](https://github.com/vibrunazo/gary/issues/35) TvT Gary-T: its own fight model (done, gt0.23dev: the TvT role model),
  belief, plan and engage models
- [#34](https://github.com/vibrunazo/gary/issues/34) More modern replays

## Gameplay

- [#2](https://github.com/vibrunazo/gary/issues/2) Hold early zergling harass and all-ins (and how much to commit to defense)
- [#4](https://github.com/vibrunazo/gary/issues/4) Micro: spreading, sieging, spells as learned decisions (Psionic Storm
  learned, gp0.11dev: gary/policy/cast.py's spell table takes the others' area spells next)
- [#26](https://github.com/vibrunazo/gary/issues/26) Strategy layer: pick among proven builds and follow the timeline
  (and rebuild the selector's table from league games)
- [#37](https://github.com/vibrunazo/gary/issues/37) Human game 4's failure list
- [#72](https://github.com/vibrunazo/gary/issues/72) Live human games 7-10's failure list (the contested-site notes fixed;
  options `homedefend` and `parkyield` opt-in, Task 41a; the scouts' survival and the Comsat open)
- [#43](https://github.com/vibrunazo/gary/issues/43) Scattered fighters back into the main group
- [#38](https://github.com/vibrunazo/gary/issues/38) Map mechanics on the current ladder maps: neutral units and per-map priors
- [#16](https://github.com/vibrunazo/gary/issues/16) Learn building placement and scouting from replays (a building's base
  and side learned for the Protoss, gp0.21dev; Corsairs scouting as the army's air clusters, PvZ, gp0.23dev; saving for the first
  Corsair, gp0.24dev, its Core, gp0.25dev, and its natural Nexus, gp0.26dev; buildings on one pro's tiles, every race and matchup, gp0.27dev, gt0.29dev, gz0.18dev; a Terran building's base learned in TvZ, gt0.30dev, and every Terran and Zerg matchup's, gz0.19dev; workers to a new base as it finishes, every race, gt0.31dev, gz0.20dev, gp0.28dev; the Terran's placement checked in TvT and PvT, 2026-11-11; next Gary-Z's colonies decided before its natural finishes (its first in the main 19%, the pros 1%: a late natural in Pool-first games, #58), Gary-T's first Barracks in PvT (by the natural 75%, the pros 27%: it starts late, and its base is drawn again as it builds), the first Comsat on the natural's Command Center (TvT 80%, the pros 28%), a builder walled in by the building it made (set aside now, one build lost), the other matchups' air clusters, the macro's look a moment after each decision)
- [#25](https://github.com/vibrunazo/gary/issues/25) Walls: copy the pros' walls per map and start location
- [#23](https://github.com/vibrunazo/gary/issues/23) Map analysis: split maps at their chokes
- [#36](https://github.com/vibrunazo/gary/issues/36) Protoss: the executor (refactor Phase 4) begun, `gp1` plays every matchup
  with its role model and styles, plays its styles as the pros do (PV161a, PZ161a); next the dev builds' fights in PvT and
  PvZ by their matchups' role models (gt0.21dev, gz0.10dev), every mirror by its own (gt0.23dev, gz0.11dev, gp0.2),
  the Protoss's PvT and PvZ apart (gp0.3), its dev build (gp1dev, docs/RACES.md), the Terran's queue of two (gp0.5dev),
  Reavers and Carriers armed (gp0.8dev: they never fired before), Archons merged as the pros do (gp0.9dev), the pros' key
  layout (gp0.10dev), storms (gp0.11dev), Pylons placed for room (gp0.12dev: its Gateways had no spot), refused buildings
  taken back (gp0.13dev), a decided building among its own until it starts (gp0.14dev: the second Stargate 1.5 to 1.2),
  buildings placed by the pros' table (gp0.15dev: the natural's wall, cannons at every base; Probes lost to raids 9.9 to 3.6),
  cannons by the mineral line and at every base in each game (gp0.16dev: Probes lost to raids 0.75 a game, the pros 0.9);
  idle Probes sent back at once (gp0.17dev: idle at the main 0.46 at a time to 0.22, the pros 0.13), the openings'
  buildings by the pros' shares per style and every matchup's tables (gp0.18dev), the gateway-first Gateway on time
  (gp0.19dev), Probes pulled against raids (gp0.20dev: lost to raids 3.48 a game to 2.31, the pros 0.90); left: the
  commit model's answer to raids at home, Mutalisk raids with no cannon by the Nexus (32%, the pros 6%), shuttles, cannons at newer bases, unit mix
  (cannons PvZ 24.5 at 20:00, the pros 13.8; High Templar two thirds of the pros')
- [#61](https://github.com/vibrunazo/gary/issues/61) The Terran's modes in PvT (gt0.22dev siege and lay mines): held as long as the
  pros hold them, the pros' mines outside fights, Spider Mines four minutes late
- [#62](https://github.com/vibrunazo/gary/issues/62) Type gg and leave when the critic's win odds stay under 20% (default;
  an option plays on; dev builds play to the end and record their would-gg moments); a critic per matchup and its
  calibration done (eval/critic_gg.py: won after a would-gg in 0-12% of decided games at 20%, 0-5% at 10%); left the
  pros' odds when they leave, then the rule
- Later, as supervised skills: [#21](https://github.com/vibrunazo/gary/issues/21) worker drilling,
  [#22](https://github.com/vibrunazo/gary/issues/22) bunker rush

## Evaluation and tools

- [#31](https://github.com/vibrunazo/gary/issues/31) Mirror health rounds and the Protoss macro models (rounds played, no errors;
  left: the death records' slot in mirrors; the Protoss PvT/PvZ misses are Zealot/Dragoon and reactive buildings)
- [#63](https://github.com/vibrunazo/gary/issues/63) Grade games at time by the critic's win odds, not the supply ratio
  (regraded, 2026-11-11, eleven past pairs with eval/paired.py: the critics' grade has the larger spread in every pair,
  a real difference 9-15% further out in its own: not adopted, printed beside supply's as a second reading; left: the
  middle's calibration on Gary's decided games, and whether the level the critics see, the Zerg ahead where supply
  says even, is right)
- [#32](https://github.com/vibrunazo/gary/issues/32) The gap score disagrees with results
- [#44](https://github.com/vibrunazo/gary/issues/44) Engine error at the map's edge
- [#15](https://github.com/vibrunazo/gary/issues/15) Fit human-interface profiles from replays
- [#41](https://github.com/vibrunazo/gary/issues/41) Explainability: a narrator over the decision records
- [#17](https://github.com/vibrunazo/gary/issues/17) Viewer: the action overlay in the interactive window
- When full-game self-play needs the speed: [#19](https://github.com/vibrunazo/gary/issues/19) vectorized env,
  [#20](https://github.com/vibrunazo/gary/issues/20) a C++ per-frame core

## The Remastered bridge

- [#24](https://github.com/vibrunazo/gary/issues/24) Adapt to the layer refactor (done without a client, 2026-11-11: the
  map's terrain, regions, unit data and hash from its file opened beside the live game, `type_select`, every race live,
  `stim`, `ammo` and `ammo_max` in the bridge's observation, tests/test_live.py; left: a LAN game of the current builds
  in a client, and `tools/parity.py` on its replay to pin the three fields' offsets)
