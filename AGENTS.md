# AGENTS.md

How to work in this repository, for coding agents and people alike. The design is in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md); what each version did and how it measured is in
[docs/PROGRESS.md](docs/PROGRESS.md) (keep it updated after each milestone); open work is in the GitHub issues, indexed in [TODO.md](TODO.md) (a done item's issue is closed
and its line removed; a new one gets an issue and a line).

## Where things are

- `gary/`: the agent (`gary/agent`: arbiter, executor and its race plugs, macro, army, fight, rules; the strategic
  trunk, `trunk.py` with `contracts.py` and `selector.py`'s pro-frequency scorer, option `trunk`; the army's tactical intents, `tactical.py` (option
  `intent`, docs/TACTICAL_INTENT.md); the recipe card held
  by the macro, `card_macro.py`, options `armb` and `strict`; the pre-game StrategySpec, `strategy.py`: a style's card,
  `--from-replay`, the prompt compiler, eval/match.py and gary/play.py `--strategy`; drills graded by `eval/drills.py`;
  the five templated answers about a game from its records, `eval/coach.py`, and their blind pack, `eval/blind.py`), the
  race data (`gary/terran.py`, `zerg.py`, `protoss.py`, `race.py`), the learned models (`gary/policy`), the
  interface (human-like hands) and the game environment.
- `eval/`: the launcher (`match.py`), league rounds (`league.py`, which keeps each round's feature rows), measures
  against the pros (`humanlike.py`, `attacks.py`, `style_adherence.py`: the build per style; `placement.py`: where the buildings stand against the pros', `tiles.py`: on which tiles; `calm_check.py`: out of contact, short orders, standing and a new unit's first rest against the pros; `transfers.py`: workers at a new base as it finishes; `alone.py`: what leaves fighters to die alone, the army's share at attacks and late arrivals, against the pros), two versions compared game against game: their paired score with its spread and what 96 games resolve
  (`paired.py`: a game at time graded by supply or by the critics) and their gap per time window with a
  bootstrap spread (`gap_windows.py`), the records' queries (`why.py`), the judge (`judge.py`: would a pro's unit be in this mode in the situation Gary's is in, a model of the pros' fight moments checked on held-out pro games, then Gary's league rounds against it; `mode_hazard.py`: how often a unit enters and leaves the mode per half second, by the judge's odds, against the pros), the critic's calibration and would-gg games (`critic_gg.py`), what each fight and commit model asks against what Gary carried out, by decision and race (`pipe_table.py`), the run monitor (`monitor.py`,
  `priority.py`).
- `train/`, `ingest/`, `resim/`: models, datasets from replays, the replay re-simulator (`ingest/calm_dataset.py` and `--far`: the pros' orders to fighters out of contact, for the calm layer, `gary/agent/calm.py`; `train/tactical_intent.py`: the army's intents labelled on the pros' commitment ticks and P(intent | state), docs/TACTICAL_INTENT.md; `train/modes.py`: a mode's entry and exit by situation, `gary/policy/modes.py`, the inputs the judge reads).
- `adapters/scr_bridge`: playing StarCraft: Remastered. `tests/`: smoke, parity, matchups, game data, the live path.
- `docs/`: ARCHITECTURE (design), CONTROL (layers and manifests), RACES (the per-race audit), REFACTOR (one
  Gary for every race, done), SELF_PLAY (the self-play plan), DATA_ERAS (old and modern replays).

## The Garys and how to judge a change

- One Gary for every race: manifest `gt1` plays Terran, `gz1` Zerg, `gp1` Protoss (crude, gp0.5: docs/REFACTOR.md
  Phase 4) (`gary/agent/manifests.py`). Every game
  runs through `python -m eval.match --a <manifest> --b <manifest>`; `python -m eval.league` plays Terran
  (`--vs`, default gt1) against Zerg (`--zerg`, default gz1); `gary/play.py --live` plays a human. A side's build
  style is told by name or id (`--style`, and `--style-b` for B in eval.match; `--list-styles` prints each race's per
  matchup from the catalogue `gary/styles.py`, every game labelled by `taxonomy/label_all.py`).
- Two Terran manifests: `gt1` is what plays (the strongest measured: human games, the tests' parity, the league's
  default) and `gt1dev` is what learning is trained and judged in: gt1 with the role model deciding in contact and
  the army on control groups, the configuration expected to win later, and without the stop-gaps over the layers
  being learned (option `unscripted`: the static guard, the hunt, the overlord hunt, the pros' caps, the SCV cap, the
  bank escape), so the models own those decisions there (the models' inputs in play are counted as their training data counts them
  in every build: gt1's since gt0.12, held by `tests/test_inputs.py` with `GARY_TEST_T=gt1 GARY_TEST_Z=gz1`); a stop-gap stays in gt1 while it
  measurably helps, and its
  job in gt1dev is the learned layer's or nobody's. `gz1dev` is the same for the Zerg (gz1 with `unscripted`: join,
  sweep, press, the hunt, the caps, the bank escape and overlords ahead off; its overlord posts and mutalisk raid
  kept, as no model moves those units; decoders such as the tech floor are not stop-gaps and stay). `gp1dev` is the
  same for the Protoss (gp1 with `unscripted`: the hunt and a Pylon ahead of production off; its army on control
  groups by type); its PvT and PvZ rounds play gt1dev and gz1dev, its PvP rounds gp1dev. gt1dev against
  gz1dev is the TvZ self-play pairing (balanced: each side wins or leads in 38% of 96 games; gt0.18dev against gz0.6dev
  35% and 42% of 48, docs/PROGRESS.md). A learned layer's work (data, training, the
  pipe check, RL) is done and judged in gt1dev. **Promotion** (2026-11-11, the same for every race): the dev build
  replaces the playing build, with a version bump, when (1) it is nearer the pros than the playing build, or as near,
  on the fidelity measures in every time window (the gap score per window with its spread, eval/gap_windows.py; the
  build per style, eval/style_adherence.py; the bank and the decision rate from the records), and (2) in 96 paired
  games against the same fixed opponent it is not measurably worse: the pairing's interval holds zero, or its loss is
  under the minimum detectable effect written before the round. It need not win more: the playing build keeps the
  stop-gaps that measurably win, and the dev build is judged on playing like the pros without them (fidelity before
  wins, below); a stop-gap that measurably wins keeps its entry and its measure, but no longer blocks the promotion by
  itself. Until then the rule was "beats it in 96 paired games", which no dev build could meet while the jobs the
  stop-gaps do (finishing games most of all) have no learned layer. The suite's numbers for both, and how far apart they
  are, are in docs/PROGRESS.md.
- A change is an option on them (`gt1+<option>`), judged in paired 48-game rounds on the ladder maps
  (`--maps ladder --seeds 6 --first 4004`, 30 minutes; since 2026-11-18 a side types gg when its critic's win odds stay
  at or under 10% for a minute, `--gg`, as the pros leave: a round before then is a baseline only with `--gg 0`) and the gap score to modern pros; 24 games are too
  noisy for close calls, and a single round's gap score needs its spread (`eval/gap_windows.py`, 96 paired games
  for a close call). A round is proposed only with its minimum detectable effect written first: 96 paired games
  resolve 0.06 to 0.14 of the paired score by the pairing (its 90% interval +-0.04 to +-0.09 over eleven past pairs:
  `eval/paired.py` prints a pairing's own), so
  an option expected to move less is judged on its own check (the records, the fidelity measures) or not by rounds at
  all. A round is sized to the effect it looks for: a fidelity measure expected to move severalfold (workers at a new
  base 1.1 to 5.4, a building at the natural 0% to 88%) shows in 16 games, and 48 are for a close call. An adopted option is folded into the manifest with a version bump, so the name
  never grows into a chain of options. A close 48-game round gets its second 48 (`--first 4010`) at the first
  round's priority, without asking. A baseline is replayed whenever its code or the opponent's manifest changed (a
  baseline from a worktree against an older gz1 once misjudged an option). A plain bug fix, or a model's input counted
  as its training data counts it, is adopted on its own check (the records, tests/test_inputs.py), not on rounds: if
  Gary plays worse with it, a model was leaning on the bug, and that is what to look into. A stop-gap that makes no measurable
  difference in 96 paired games goes once a learned layer has an output for its job (one that has none is judged on
  its entry's fidelity measure: a Gary that never stims can win as many games). A
  learned change that fails its 96 games is reviewed before the next try: a bug (the records, `eval.why`), inputs
  the model lacks for the decision, or the limit of what the data teaches; the finding goes in docs/PROGRESS.md.
- **Fidelity before wins.** Gary is a sparring partner meant to play like the pros, so a change that moves it toward
  the pros' play (the build the pros play, the inputs the models learned from, a decoder that samples the pros'
  timings) is judged first on whether Gary now does it (build timings and counts per style against the pros of that
  style on the same maps, eval/style_adherence.py, never overall against overall; the gap score,
  the pipe and input checks) and on wins second. Simple cheesy plans (style 4, two-Barracks gasless marines, 1.5% of
  pro Terran games) are expected to win more against weak opponents like gz1 and Gary itself, so a drop in wins
  when leaving one is not a verdict. If such a change loses games, it is not abandoned: look for what stops it
  working (bugs, execution leaks, inputs, the decoder) and fix those, keeping the change on in the dev manifest
  meanwhile. The mistake this rule exists for: on 2026-10-23 styleroll (the pros' styles by share in place of the
  selector's style 4) was dropped for winning 26 of 48 against 31, though its own review found the cause was
  execution (gas mined and not spent, Barracks busy, production never added), and gt1dev went on playing style 4
  through every macro fix built for that failure. Options that only bet on results (a stop-gap, a tuned threshold)
  are still judged on results.
- Before any learning run beyond imitation, the rules in docs/SELF_PLAY.md ("Learning beyond imitation"): the
  pipe check shows pushed logits move what Gary executes; the model owns the decision in play and in the judging
  games; branched decisions are locked for the window (the pros' hold lengths); the minimum detectable effect
  is written down before a gate; learning from counterfactuals is offline. No online PPO on small batches.
- Gary loads the newest `runs/<kind>/<matchup>_<race>_*` model; experiments go to `--out` so they stay out of
  that glob.
- Make fixes reusable: race-keyed tables and shared providers rather than race-specific code, so the other
  races and matchups get them too.

## Working rules

- Never use `git worktree` in this repository (solo repo; wait or use `git stash`/in-place checkouts, and never symlink or junction `data/` folders into temporary directories).
- Never edit agent code while a league round runs: each game is a new process importing the code.
- Stopping a job's shell leaves its pool workers running: stop a run with `python -m eval.stop <pid>` (or
  `--match <text>`), which kills its whole process tree. Killed re-simulator calls aren't indexed as failures, so
  a rerun builds them. Kill leftover `gary_resim.exe` before rebuilding the simulator (the link fails otherwise).
- After executor or macro edits run `tests/test_smoke_game.py`, and `tests/test_pairs.py` before any run with
  paired branches (the bots' deep copy and a branch's replay, in under a minute); `tests/test_value.py` fails when
  the critic can't read the current Gary (a change of the macro features: retrain it, `python -m train.value
  --since <date>`, from the league's replays); `tests/test_inputs.py` (about 5 minutes) holds the vectors the macro, army
  and critic are fed in play against their datasets' for the same game, after any change to a model's inputs, a
  tracker or a dataset builder (a new difference fails it; its INTENDED and KNOWN lists, with issues, say what may
  differ); a change of behaviour records the parity
  hashes again (`tests/test_parity.py --record`) in its commit, with the reason; `tests/test_matchups.py`
  plays every matchup that can play; `tests/test_trunk_faithful.py` re-queries the trunk's saved branch scores in memory
  (their P_pro, their minimal flips, under 1 ms a query) after a change to the trunk, its tables or its records;
  `tests/test_intent_pipe.py` (a few minutes) forces each intent on deep copies and checks what the army then does, after a change to `gary/agent/tactical.py`, `gary/policy/tactical.py` or the leaves' routing; `tests/test_card_macro.py` (a second) holds the card the macro carries (its mask, a milestone met once, the
  horizon) after a change to `gary/agent/card_macro.py`; `tests/test_live.py` (a minute) plays each race's dev build through the live
  launcher on a stand-in for the bridge, after any change to the live path (`gary/scr_env.py`, `gary/play.py`) or to
  what the agent asks of the game (a new `Game` method, a new observation field).
- "Why did Gary do that?" is answered from the game's records (`python -m eval.why`) before writing a
  re-simulation probe.
- Long scripts report to the run monitor (`eval.monitor`, `eval.priority`).
- The repository is public: no local paths, machine details or personal information in files; the
  StarCraft install is passed at runtime (`GARY_SC_INSTALL`). No Blizzard game data and no GPL code
  (CONTRIBUTING.md). Gary never plays on the Battle.net ladder.

## Stop-gaps

Gary's decisions are meant to be learned (imitation of the pros, then self-play). Some are scripted rules
today because the learned layer can't do them yet and the rule measurably helps now. Before adding a
scripted rule, weigh whether it should stay a rule or become learned behaviour. If it is a stop-gap, tag it
in the code with `STOP-GAP (AGENTS.md)` and give it an entry below: what it does, why it is scripted for now,
what should replace it, and the measure that says it can go. When a learned layer takes over its job, run
the measure with the rule off; if the learned layer holds, delete the rule and its entry.

Not stop-gaps: the hands (clicks, selection, mining, rallies, placement mechanics), decoders (how a model's
odds become a choice: dice, hold, floors), and fixes of plain bugs.

- **Overlord hunt** (option `lords`, in gt1; `army_rules.py` LordHunt). An enemy overlord in sight with no
  fighters, sunkens or spores near it: the two nearest free shooters hunt it (race tables: marines;
  hydralisks and dragoons listed, not yet played). Scripted because neither the army nor the fight layer
  decides small detachments. Replace with a learned detachment decision (split off N units for a target).
  Measure: overlords killed by 8:00 with no more marines lost (16 games: 8 to 21, 116 to 107 lost).
- **The hunt far ahead and squad search** (options `hunt4`, `split`, in gt1; the hunt in gp1 too; `army.py` hunt_ahead,
  hunt_split). The hunt also runs at 4x the enemy fighters seen in the last minute; with no enemy building
  known, squads of 8+ search the unseen bases at once. Scripted because the commit model's engages scatter
  when the enemy is nearly dead, and it has no notion of finishing or searching. Replace with the commit or
  army model trained with a reward for ending games (self-play) and searching as a learned scouting skill.
  Measure: games won against gz1 in 48 (24 with it, 21 without) and leads unfinished at 20:00. The hunt begins a
  quarter of gt1's attacks and goes into sunkens most (0.63 of its attacks, the commit model's 0.38: eval/attacks.py,
  2026-10-23); the static guard doesn't screen it. Imitated (2026-10-24): gt1dev runs it in advice mode
  (`huntadvice`, play unchanged) and train/commit.py --rule-labels learns its advice; the models follow it where it
  acts (0.81) and finish more leads, but copy its attacks into sunkens, and on v5's data trail the deployed commit
  model in games, so not adopted yet (docs/PROGRESS.md). Tried on gz1 with the
  static guard (48 games against gt1): the Zerg won 1 (2), so off for Zerg. Back on in the dev builds (2026-11-11, 48 paired games each): gt1dev decided 46% of its games for
  33% and +0.057 [+0.000, +0.120] against gz1; gp1dev 46% for 29%, +0.021 [-0.021, +0.057] against gz1dev, behind at
  time in 11 games for 8: a fifth and a sixth of their deficits to the playing builds (docs/PROGRESS.md), so off
  there still.
- **Static-defense guard on engages** (options `static` and `softguard`, in gt1; `army.py` static_odds,
  static_beta). An engage's spots where the group doesn't outweigh 1.5 times the ground static defense there (6
  supply each) and the enemy fighters seen near it keep (the group / 1.5 times that) squared of their odds: a nudge
  since gt0.10 (96 paired games against the veto it was: -0.016 +- 0.035, no measurable difference). Scripted because the commit model doesn't weigh static defense (human game 4's
  three attacks all went into sunkens). Replace with static defense as a commit-model input and its outcomes
  in training. Measure: the attacks' trade (`eval/attacks.py`): supply killed / lost 78.8 / 44.8 a game with
  it, 71.9 / 52.6 without; 2026-10-23 (NG70a against Q60a, gt0.7): lost / killed 70.9 / 92.6 off, 60.6 / 87.8 on,
  over 96 paired games (NG70a+b against Q60a+Q70b) worse off, -0.062 +- 0.044: it stays. The pros attack where it forbids (29% of their engages into
  static defense are under its 1.5x), and a commit model that sees static defense learned nothing more (army dataset
  v4: docs/PROGRESS.md).
- **Gather before engaging** (option `gather`, not adopted; `army.py` `_gather_start`, `_gather_step`). A commit
  engage with a quarter of the army's supply elsewhere first brings the whole army to its own middle (at least
  12 tiles from the target), then attacks once 75% of it is there or 20 s pass. It only delays the engage, never
  vetoes it: enemies at home don't call it off (whether to attack anyway is the model's; moving out is often what
  ends a mutalisk harass). Scripted because each cluster's commit decision is taken alone: two thirds of Gary-T's late
  arrivals at its attacks were units that existed when the attack began. Replace with the commit model learning
  to gather before it engages (the pros' "move" commitments include regrouping), then self-play. Measure: late
  arrivals per fighter at attacks (`eval/attacks.py`: Gary-T 0.27, pros 0.06) and 96 paired games. Measured
  2026-10-20 (96 paired games against gt1): the 10-15 minute gap nearer the pros (-0.045, interval below zero),
  lost 6 (9), but won 47 (54), more games at 30:00; late arrivals 0.26 to 0.22 only.
- **The pros' caps per minute** (in gt1 and gz1; `macro.py` plan, `capped`; the model's `cap`). A unit, building or
  expansion is refused once Gary has more than nine pros in ten ever had by that minute. The commonest veto of
  the model's decisions: 8,293 options set aside in 48 games of gt1 (Marines 2,963, Medics 1,320, Science Vessels
  988, turrets 781, Firebats 539, Barracks 483, depots 470, Control Towers 303). Scripted because a decoded
  unlikely choice could run away (v0.14's era). Partly a consequence of keep_busy (removed in gt0.7: its marines
  pushed the counts over the cap): 0.63 options refused a decision with it, 0.46 without. Replace with the model's
  own odds (it knows the counts it has; calibrated on the pros' states, the macro check). Measure: option `nocaps`
  against gt1, results and the macro gap. Off (round NC70a against Q60a, 2026-10-23): lost 10 (5), the macro gap
  +0.070 [+0.013, +0.125], turrets at 10-20 minutes 16.4 (pros 7.1, with it 9.2), medics 1.3 (4.4): the caps clean
  up after the decoder (the bank escape and the under-half rule take the runner-up while the favorite waits), so
  they go after those.
- **SCVs capped at the bases' saturation** (in gt1; `terran_executor.py`, "SCVs enough for its bases", MAX_SCVS 60).
  The model's SCV decisions are refused beyond the bases' saturation (2,673 times in 48 games, most at 5-15
  minutes). Scripted because Gary over-made SCVs (2026-10-09: 42-51 at 12:00 against the pros' 39). Gary-T's
  Command Centers stand idle 93% of 10-20 minutes, the pros' 84%. Replace with the model's own SCV decisions.
  Measure: an option off: workers at 12-20 minutes against the pros', results and the macro gap. Off (round NS70a,
  2026-10-23): workers at 10-20 minutes 48.6 (pros 42.4, with it 39.0), the macro gap +0.077 [+0.031, +0.122]; 1,335
  of its 2,206 SCVs at 5-20 minutes were the decoder's runner-up, not the model's favorite.
- **Under half the waiting favorite's odds** (in gt1 and gz1; `macro.py`, the decoder). While the model's favorite
  waits for a busy building, alternatives under half its odds are passed over and the macro waits (2,104 times:
  depots 614, SCVs 458, Barracks 242, refineries 164, Engineering Bays 146, Siege Tanks 62). Scripted so a busy
  building doesn't hand the turn to unlikely choices. With the queue of waiting decisions (gt0.7) a favorite unit
  no longer holds the macro; measure how often this still fires there, and an option without it.
- **The bank escape** (in gt1 and gz1; `macro.py` the decoder, BANK_ESCAPE 400). While the model's favorite waits, with
  over 400 minerals anything Gary can do now is taken instead. With the caps off it made 341 of the 1,174 turrets at
  5-20 minutes, and 759 of the 2,206 SCVs with the SCV cap off. Scripted so money doesn't bank behind a busy
  building. Replace with the model's own odds (it reads its minerals: pros with a bank add production) and a deeper
  queue of its waiting units (option `qdepth2`). Measure: option `nobank`, the bank, results and the macro gap. Off
  (NB70a against Q60a, 2026-10-23): paired -0.203 +- 0.123, the macro gap +0.208, minerals banked at 5-15 minutes
  1,124 (pros 511, with it 387): while the favorite waits it stays the macro's goal and the model isn't asked again,
  so it never gets to add production; with qdepth2 too (QD70a) 675 banked, -0.078, the gap +0.052. It covers for
  the one goal at a time; next, the model's units queued in the building and paid for, as pros do (gamequeue,
  adopted in gt0.9; the escape still holds with it: off as well, -0.130 +- 0.152). In gt1dev (escape off) the macro
  draws from the model's odds (dice, gt0.11dev); rethink and nosave, which drop a waiting goal, were worse in games.
  What filled gt1dev's bank, read from the records (2026-11-11, gt0.33dev): not the favorite's wait but the hands', one
  builder walking at a time and every build decided behind it held 30 s as the goal (the expansion decided again
  until its hall stood); with that fixed in every build, gt1dev banks less than the pros at 15-25 minutes
  (docs/PROGRESS.md). The escape's own measure in gt1 stands as written.
- **Odds summed into a decision** (`mass` for one-offs, in gt1: tech buildings, add-ons, research, upgrades;
  `expand_mass` for expansions; `macro.py` odds_mass, expand_odds). A one-off is decided once its odds, summed over
  the decisions taken while it was possible, reach one (278 times in 48 games), an expansion likewise (194).
  Decoders, but they decide on their own schedule rather than the model's odds of the moment. Scripted because
  the favorite (almost always a unit) never let a few-percent tech building come (a Factory by 8:00 in 4% of
  games against the pros' 62%). Measure: their decisions' timings against the pros' (build orders), and an option
  without them once the decoder draws (dice) everywhere.
- **Answers to the enemy's plan** (`answers.py`, in gt1 only: retired from gt1dev at gt0.57dev). Lurkers or mutalisks read from what Gary saw force Siege
  Mode, tanks, vessels, Irradiate and turrets (443 forced decisions in 48 games) and veto turrets beyond one a base
  (387). Scripted because the macro model didn't answer what it had seen (human games 1-2). Replace with the seen
  enemy units as macro-model inputs (they are: the `seen` counts) and measure whether the model answers alone. In
  play its "most seen" inputs stayed 0 until option `seenall` (2026-10-25: the tracker looked only when the model was
  queried); gt1 has it since gt0.12, so the answers can be measured off now.
  Measure: an option off, against lurker and mutalisk plans: results and the time to the answer.
  Off in Phase 1's build (option `noanswers`, docs/REFOCUS.md; docs/PROGRESS.md):
  - Step 7a (NA292a, 16 games against gz1dev told the suite's four plans, paired with the answers on): the first turret
    and ComSat come on the model's clock against every plan, with the answers on or off. Only the lurker answer
    (Siege Mode, tanks, vessels) follows lurkers, later without it.
  - The trunk's `PREP_VS_LURKER` directive (option `trunk`) now gives that lurker answer, from the pros' choice
    frequencies given the plan belief.
  - Gate 4 (G4299a, 2026-11-25) played the whole Phase 1 build (gt0.53dev, `+scansample+noanswers+shadow+trunk`), not
    the answers off alone, against RD285a (answers on), in 96 paired games against gz1 with gg off. The score by supply
    was +0.013 [-0.044, +0.070], and every window's gap interval held zero.
  - The build per style matched RD285a's except style 2 (32 games), which drifted away from the pros: an Academy by 8:00
    in 22% of games (RD285a 56%, the pros 48%) and a bunker in 38% (53%; the pros 61%). The ComSat comes on the model's
    clock without the answers.
  - The mutalisk answers and the turret veto have no successor yet, so the entry stays, and gt1 keeps the answers.
  - **Retired from gt1dev at gt0.57dev** (2026-11-29, the user's call; docs/DIRECTIVES.md §14-15): noanswers, the
    trunk (`PREP_VS_LURKER` goals, `PREP_VS_MUTA` observed, the V2 belief; its caps off) and scansample folded in after
    48 paired games RA314a against RB314a (the paired score by supply +0.010 [-0.057, +0.078]; the Engineering Bay, the
    first turret and turrets by +300 s held; settled mineral lines with a turret by Spire+150 s 74% against 85%, the
    pros 88%; SCVs lost at 6-12 minutes not measurably more). `answers.py` stays in gt1, untouched, until a promotion
    judges gt1dev; this entry and the tech scan's close then.
- **The tech scan** (in gt1 with the answers; out of gt1dev since gt0.57dev, scansample in its place; `answers.py` tech_scan). With no plan read by 6:30 (and again by
  8:30) and a Comsat with 50 energy, a scan of the enemy's main. Scripted because no model decides scans. Until
  2026-11-23 it could fire only on a map with one enemy start (the main was known only under option `watch`: all 20
  scans of RD285a were on two maps of eight); since then the main is known in one shared place (`g.enemy_main`,
  `gary/policy/sightings.py` EnemyMain). Replace with the learned scan model (the pros' scans as events, docs/REFOCUS.md
  §6 row 8). Measure: the scouting measure (docs/REFOCUS.md §4.3: Spire or Den seen by 5-8 minutes given that it stood,
  scans a minute and their targets) against the pros', with it and with the model.
- **The scan sampler** (option `scansample`, in gt1dev since gt0.57dev; `gary/agent/scouting.py`). While a Comsat has a
  scan's energy (two once lurkers were seen, one kept for the Detect rule), a scan at the pros' rate of scouting scans
  per ready-Comsat minute for the game minute, aimed at the enemy's main, natural or another base by the pros' shares
  at that minute; a region half in sight in the last minute (`gary/policy/sightings.py`) is passed over. In place of
  the tech scan while on. Scripted because no model decides scans, and the pros' scan timing hardly depends on what
  they have seen (TvZ 1.52 scans a ready-Comsat minute before the plan's tech is seen, 1.37 after; eval/scouting.py,
  2026-11-23), docs/REFOCUS.md §6 row 8's condition for a sampler. Replace with the learned scan model. Measure: the
  scouting measure (Spire or Den seen by 5-8 minutes given that it stood, scans a minute and their targets) against
  the pros'.
- **The worker scout** (every Terran and Protoss build; `gary/agent/army.py` `_scouting`; the Zerg's `scout=False`). From
  0:45 at 9 workers a worker visits the enemy starts in turn; where it sees an enemy building it circles the main once (7
  tiles out) and passes the natural, then goes home. Re-sent when off a move order (3 times, then another worker).
  Scripted because no model moves workers or decides scouting; the army model needs the enemy's home. Replace with a
  learned scouting decision (who goes, when, where, how long: the pros' scouts as events). Measure: the scouting audit
  (docs/SCOUTING_AUDIT.md, `python -m eval.scouting_audit`): its arrival, its stay and the plan tech seen by 6:00 and
  8:00, against the pros' (Task 39a: TvZ 24 s and 22% / 43%, the pros 30 s and 57% / 71%).
  - **Option `scoutpath`** (a bug fix, Task 39b): a scout no nearer its target by a tile in 20 s is stuck too (not only
    off a move order), and is routed by waypoints around the neutral blockers (`gary/terrain.py` detour): those it has
    seen, and a 2-tile disk where it got nearest (a wall in the fog isn't in the view); a leg of the route not walked in
    12 s is routed again at once, the disk where it got nearest that leg's waypoint. On Colorless Fate the game's
    pathfinder planned through the Zerg Eggs by each main's back way: 0 of 16 scouts got there. In gp1dev since
    gp0.43dev (the Probe there by 4:00 in 2 of 2, SB39i); an option for the Terran (2 of 3: one SCV routed, then killed
    by told9's Zerglings short of the main; docs/SCOUTING_AUDIT.md §4.6).
  - **Option `watch`** (in no build): the scout stays in the enemy's main and natural, touring them, until 5:00, three
    enemy fighters near it or 60% HP; then a post outside Gary's natural; replaced once if lost by 4:30. Option
    **`watchpro`** (Task 39b): the stay ends at a minute drawn from the pros' scouts' last minute at the main (army.py
    LEAVE_AT, by matchup; the same leaving rules otherwise), then home to mine; no post, no second scout. The
    non-mirrors only (TvZ, TvP, PvZ, PvT): in TvT and PvP `watchpro` does nothing. Measure: worker
    look-seconds at the main at 4-6 min (the pros 6.2 TvZ, 4.8 PvZ), the plan tech seen, and the workers at 6:00 and 8:00.
    Task 39b's drills (§4.6): plan tech seen TvZ 20 / 40% to 53 / 73% by 6:00 / 8:00, but SCVs at 8:00 -2 (-5 against
    told9) and Probes -3.5; not folded. `watch`'s hurt share is of the scout's own HP since Task 39b (a Probe left at once).
- **The Comsat due** (option `comsatdue`, Task 39b; `gary/agent/scouting.py` ComsatDue). A bio Terran's (an Academy
  before any Factory) first Comsat Station as a macro goal at a minute drawn from the pros' TvZ first Comsats, by the
  Zerglings seen by 4:00 (`python -m eval.scouting_audit comsat`: by 6:00 in 88%, 81% and 59% of bio games for 0-2,
  3-5 and 6+ Zergling orders by 4:00); none in a mech game (the pros' mech Terrans: by 8:00 in 31%). Scripted because
  the build model's dice left it out under early pressure (B002 TvZ: an Academy by 2:40-3:30 and no Comsat before the
  game's end in 3 of 4) and the scan sampler needs it. Replace with the macro model weighing the Comsat by what it has
  (not) seen, or a scouting directive of the trunk. Measure: the Comsat by 6:00 and 7:00 against the pros' row for the
  same pressure, with the rule off. In gt1dev since gt0.60dev (SB39e: by 7:00 in 5 of 5 bio games alive against
  told9; gt1dev without it had the same, so the rule is a floor, a goal in 3 of 24 drill games).
- **Gary-Z's overlord posts** (`posts`, every Zerg build; `gary/agent/army_rules.py` Posts). Before the enemy's home is
  known, one Overlord to each enemy start; then two posts outside the enemy's natural, toward the map's middle and
  halfway back; one lost is replaced after a minute. Scripted because no model moves Overlords (the army model's types
  leave them out). On a 2-start map the home is known at 0:00, so no Overlord ever went to the main (Task 39a: 0 main
  looks by 6:00 on 2-start maps, every Zerg group). Replace with a learned Overlord position (the pros' Overlords as
  targets, by matchup and minute). Measure: Overlord look-seconds at the enemy's main by window and the plan tech seen,
  against the pros' (ZvP 31.3 s at 4-6 min), and Overlords lost by 8:00.
  - **Option `postsmain`** (Task 39b): one Overlord over the enemy main's edge first, on 2-start maps too, until 4:30,
    under 75% of its HP, or with the enemy's anti-air seen within 8 tiles; then to the natural's post. By matchup:
    ZvP only (ZvT keeps the posts: the pros' Zerg looks at a Terran main mostly with Mutalisks; ZvZ waits for a drill).
    Not folded (SB39h, §4.6): the main looked by 6:00 on 2-start maps 4 of 4 from 0 and the Overlord's look-seconds at
    4-6 min 9.2 to 42.5, but the plan tech seen 13 / 38% against 13 / 50%: it leaves at 4:30, before the Protoss's tech.
- **The flyer's main check** (option `flyercheck`, Task 39b; `gary/agent/army_rules.py` FlyerCheck). The matchup's
  first scouting flyer (PvZ: the first Corsair), held by the rule, flies over the enemy's main, then its natural (25 s a
  leg at most), then is the army model's again; ends early under 60% of its hull and shields. Scripted because the
  army model's air clusters seldom send it there (a Corsair over the Zerg's main by 8:00 in 14% of gp1dev's games, the
  pros' 55%; docs/PVZ_TRUNK.md §8.1) and the pros first see the plan tech by Corsair (78 of 114 games). Replace with
  the army model's own scouting targets for its flyers. Measure: a Corsair over the main by 7:00 and 8:00, the plan
  tech seen given it stood, and Corsairs lost, against the pros' (eval/air_scout.py, eval/scouting_audit.py). In gp1dev
  since gp0.43dev (SB39i: a Corsair over the main by 8:00 in 12 of 12 games with one by 7:30, from 3; Corsairs lost not up).
- **The early-pool posture's builds** (in gt1; off in gt1dev since gt0.18dev, option noalarm: it went to rush defense in
  every game, half of them blind, and held the opening's gas and natural back; rush defense from scouting: bunker at the ramp, marines first, no
  expansion). Forces 454 decisions and blocks expansion 145 times in 48 games. Scripted for 9-pool and 12-pool
  rushes (v0.11-v0.18, losses 27 of 48 to the pro-timed 9-pool before it). Replace with the posture as a learned
  read of the scouting (the posture's alarm a model input). Measure: losses to early pools (eval/vs_rush.py) and
  the gap at 0-10 minutes with it off.
  - **The seen-only start** (option `seenalarm`, in no build; `posture.py` EarlyPoolPostureSeen, docs/DIRECTIVES.md
    §17): the same posture started only on a Spawning Pool finished by 2:40 or Zerglings seen by 3:00, never from
    nothing seen nor from defend_early's forced 2:30. Not adopted (§17.1): it held the pool drill (7 of 8 alive with
    10+ SCVs, gt1dev 6) but started in 2 of 16 macro games (a hatch-first fast pool seen at 2:02-2:18) and caught 10
    of 20 rush games before the Zerglings came home. Replace and measure as above.
  - Task 40a (docs/EARLY_DEFENSE_AUDIT.md, 0 games) found that no race reads a rush in time:
    - gt1dev and gp1dev have no rush posture;
    - gz1dev's alarm reads only fighter supply: it ignored a proxy Barracks and a Bunker at its natural, and flaps.

    The Task 40b blueprint replaces each race's trigger with one race-keyed `RushSignals` read (§4 there), with
    MacroNet inputs as the learned successor.
- **The pros' decision history** (in gz1; off in gz1dev since gz0.12dev; `manifests.py` history "pro",
  `gary/policy/macro.py` the tracker's history). The macro model's "decisions so far" inputs are the pros' mean for its
  style at that minute, fading to its own over 12 minutes, its overlords (ownsupply) its own. Scripted because
  Gary-Z's own drone-heavy past fed back on itself (60-70% drones at 6:00-7:30, the pros' 17-24%), before the dice
  decoder and the queue of waiting decisions; the Terran and the Protoss read their own (the Terran with it, prohist,
  won 21 lost 10 of 48 against 30 and 5, 2026-10-23). It breaks the rule that inputs in play are counted as the data
  counts them. Measured off in gz1dev (option ownhist, 2026-10-30, 96 paired games against gt1dev): drones 27% of its
  decisions at 6:00-7:30 (26% with it), the Zerg's score +0.039 +- 0.092, the macro gap -0.022 [-0.142, +0.094]: no
  measurable difference, so off there. It goes from gz1 when gz1dev replaces it (gz1's older model untested without it);
  if the loop comes back, the fix is in training (the history noised, or dropped as an input), the same for every race.
- **The Terran's fight rules** (in gt1 and gt1dev; `fight.py` PullRule, LoadRule, RepairRule, ReinforceRule, DetectRule;
  orders in 48 games of gt1dev, BT179a: load 3,156, reinforce 954, detect 922, repair 344, pull 313). No learned layer
  has an output for any of these jobs: the role model's roles are fire, close in, pull back, retreat, reposition,
  stand, siege, unsiege and mine, for fighters in contact, and it decides no workers (`workers: False`); the army
  model moves clusters, not a unit just out of its Barracks. So none of them can be measured off on a score: off, Gary
  simply never does the thing. Each goes when a learned layer owns its job in play (its output executed, the pipe
  check) and, with the rule off, holds the rule's fidelity measure against the pros. For the other races they are
  option `fightrules` (pull and reinforce): no difference in the score in TvZ, PvZ or PvT (2026-10-31,
  docs/PROGRESS.md), but on the pull's own measure Gary-P lost 1.17 Probes a game fewer to raids at 3-8 minutes in
  PvZ (48 paired games, [-2.31, -0.15]; 2.31 a game, the pros 0.90), so on in gp1dev since gp0.20dev; off for the Zerg,
  whose raid losses are to be measured the same way.
  - *Pull* (per_enemy 3, ground only, up to 8 enemy supply): workers off the minerals against fighters at a base
    that outweigh the army there, back once calm for 5 s. Replace with worker roles in the role model (the pros' pulls
    in its fight data). Measure: the home defenses against the pros' (where they pull, when, how many, for how long;
    in the rule's docstring Gary pulled in 44 of 239 where the pros didn't, at 3.0 s against their 7.6, 7.5 SCVs
    against 6.5, 89 SCV-seconds against 62).
    Task 40a (docs/EARLY_DEFENSE_AUDIT.md §3.2) found the cap of 8 enemy supply (set for human game 1's mutalisks)
    also stands down against 9+ early Zerglings (12 of 20 Terran early losses). Only completed town halls count, so a
    natural with no town hall calls no pull.
    STOP-GAP option `pullfix` (Task 40b-1; opt-in, in none of the six manifests): the cap of 8 holds only from 6:00
    (`max_enemy_after_s` 360), and the buildings at a natural with no town hall count (`natural`: workers from the
    nearest finished town hall). Unit tests on 8 recorded TvZ pool crises (tests/test_pullfix.py, eval/pull_frames.py):
    the first pull 13-196 s earlier, calm frames and the mirrors unchanged. It walks SCVs about 30 tiles to the natural
    (13 in one game): Task 40b-2's drills measure it. It goes with the rule (the worker roles above); until then its
    measure is the early losses with the door at the natural, and the workers lost on the walk.
    Task 40b-2 (docs/EARLY_DEFENSE_AUDIT.md §8): it failed R1 (TvZ 5/16 early losses, the same 5 as gt1dev) and R2
    (PvZ 1/16, the baseline's 1), so it stays opt-in. The lifted cap sends the mineral line into 9-16 Zerglings with
    no army beside it, and the natural count lost SCVs on the walk (TvZ 84 against 14, PvZ 17 against 4).
  - *Load* (always: every finished bunker kept loaded): marines into a bunker that isn't full. Replace with a
    bunker role (enter, leave) for marines in the role model. Measure: marines in bunkers per minute against the
    pros' (their right-clicks on a bunker), and bunker deaths with marines outside.
  - *Repair* (2 SCVs, 3 for a turret): the nearest free SCVs repair a damaged bunker or turret with zerg near.
    Replace with a repair role for workers in the role model. Measure: SCVs repairing per damaged bunker and turret
    against the pros', and bunkers and turrets lost.
  - *Reinforce*: fighters just out of a Barracks while zerg are at the base attack-move to the fight. Replace with
    the army model deciding new units' destination (a cluster at home under attack). Measure: army deaths with no
    other fighter within 6 tiles (48% of Gary's in the rule's docstring, the pros' 12%) and late arrivals at
    defenses (`eval/attacks.py`).
  - *Detect*: a scan on a lurker seen burrowing near Gary's fighters, or where they lose HP with nothing in sight
    (Comsat energy permitting). Scripted because no model decides scans (0 scans in 14 games against lurkers before
    it). Replace with scans as a learned decision (the pros' scans in the fight data, with lurkers burrowed or
    units hit unseen as inputs). Measure: time from a lurker burrowing near the army to the scan, against the
    pros', and units lost to lurkers.
  - *Stim* is not a stop-gap: its decision is the stim model's (`gary/policy/stim.py`, learned from the pros'
    stims); the rule is its decoder (every half second, Stim Packs done, an HP floor). Measure that it stays: stims
    per fight and HP at the stim against the pros'.
- **The first producer by a time** (`rax_by`, every build with a first producer: the Terran's Barracks by 1:18, the
  Zerg's Spawning Pool by 2:45; `macro.py` first_producer_due, FIRST_PRODUCER). With none standing or on its way past
  `rax_by`, the producer is set as the macro's goal.
  - Why scripted: without one nothing held an early pool (4 of v0.11's 9 losses to a 9-pool). A Zerg without its Pool
    sat on 2,000 minerals with no army to 8:25 (round G1).
  - Since 2026-11-28 (#68), the opening's only: before FIRST_OPENING (6:00), and never once a first producer has stood.
    Before, it fired at any time: a live game's only Barracks was destroyed at 14:08 and set as the goal at 14:12,
    mid-collapse. Rounds IB306a and IN307a set it after 6:00 18 and 49 times for the Terran, and 91 and 98 times for
    the Zerg.
  - Replace with the card macro's opening milestones (docs/REFOCUS.md Phase 1, the card's first producer due), or the
    macro model alone.
  - Measure: a first producer by 1:30 (the Terran) and by 2:50 (the Zerg) with the rule off, against the pros'. The
    rule's goals after 6:00: none.
- **The trunk's unit caps** (option `trunkcaps`, dev only; `gary/agent/trunk.py` unit_caps, `macro.py` plan;
  docs/DIRECTIVES.md §11). A directive's pinned table may carry `unit_caps`: the pros' count of a unit by the minute
  (train/pro_branch.py `--pin`). While the directive is engaged and none of its `unless_active` siblings is, the macro
  passes over that unit's decisions already at the minute's cap, each refusal in the records (trunk `unit_cap`).
  The one cap now: PREP_VS_LURKER's Missile Turrets at the pros' 90th percentile under a lurker belief (1, 4, 5, 6, 7, 7
  by 5-10 minutes, the last held after), off while PREP_VS_MUTA (observe mode) takes.
  - Why scripted: against lurkers the unconditioned model builds about twice the pros' turrets (9-11 within 10 minutes
    of Lurker Aspect, the pros 5). A directive as the model's input doesn't move it: the pros' turrets barely differ
    with the directive within lurker-first games (§9-10). answers.py's fixed one-a-base cut is what it replaces.
  - Replace with the macro model fed what it lacks to tell the plans apart late, or a learned cost of turrets against
    the lurker answer; until then the cap is the pros' own count.
  - Measure: turrets within 10 minutes of Lurker Aspect with the cap off, against the pros' 5 (quartiles 2-8), and the
    lurker answer's timings no later with it on (§11's drills).
- **The trunk goal's money kept** (option `trunkhold`, in gt1dev and gp1dev since gt0.58dev / gp0.41dev; `macro.py`
  TRUNK_WAIT, TRUNK_HOLD_FOR, `_trunk_wait`, `_hold`, `_held_digs`). A trunk goal short of money its income pays
  within 90 s of its decision is kept that long (an order "waiting" in the records) instead of being dropped at 30 s;
  one given up anyway (timed out, or replaced by a rule) has its cost held from the build model's dice for 30 s or
  until the trunk asks it again, each decision passed over in the decision's "over" list ("its money held for the
  trunk's X").
  - Why scripted: the goal flow has one goal at a time and its 30 s timeout. Human game 5 (TvZ, mech): the trunk's
    Science Vessel was decided at 9:06 with 8 gas and dropped twice at 30 s while the dice's Vulture and Goliath and a
    re-asked Siege Tank spent the gas; no Vessel came against the Lurkers.
  - Replace with a macro that reserves money for a committed plan item (a learned saving decision, or the card
    macro's reserve fed the trunk's items).
  - Measure: with the rule off, a trunk item's decision to its start against the pros' (a Vessel within 60 s of its
    decision when gas comes), and the dice's spending in the 60 s after a dropped trunk goal.
- **The late sighting** (option `trunklate`, in gt1dev and gp1dev since gt0.58dev / gp0.41dev; `gary/agent/trunk.py`
  LATE_SIGHT, `_late_sighting`). After 10:00 (the plan belief's last sample) a goals directive not yet started is
  scored once when Gary itself sees its tech's units (a Lurker or a Lurker Egg: PvZ PREP_VS_DEN, TvZ PREP_VS_LURKER;
  PvZ's Hydralisk Den dropped at gp0.42dev, it started the directive in 9 of 31 spire-first games): the tech read as certain at the table's last minute. A
  `late_sighting` record is the branch_select's parent, so Coach Q2 and Q3 tell why.
  - Why scripted: the belief and the pros' tables stop at 10:00. Human game 6 (PvZ): the Lurkers came after 10:00 and
    PREP_VS_DEN never started, so no Observer came.
  - Replace with a plan belief and tables that run past 10:00 (train/pro_branch.py over later minutes).
  - Measure: with the rule off and the longer belief on, the directive's start after a late Lurker against the pros'.
- **Small squads defend the base** (option `homedefend`, Task 41a, #72; opt-in, in none of the six manifests;
  `gary/agent/army_rules.py` HomeDefend, first among the army's turn rules). With enemy ground fighters at home (within
  12 tiles of a town hall or bunker, `fight.py` near_home), Gary's ground fighters standing out of contact (no enemy
  fighter within 12 tiles) and in no cluster the army model is asked about attack-move to the nearest of them, every
  3 s at most, unless the enemy there outweighs them 1.5 to 1; the fight layer takes them over there.
  - Why scripted: under the army model's MIN_SUP (4 supply) no layer decides for a squad out of the fight layer's
    12-tile watch. Human game 10 (ZvZ): 4 Zerglings stood at the ramp 101 s while 3 enemy Zerglings 16 tiles away killed
    every Drone and the main Hatchery. The same dead zone holds for 3 Marines or a Zealot (tests/test_home_defense.py).
  - Replace with the intent model's DEFEND_BASE asked about armies under MIN_SUP too (`gary/agent/tactical.py` asks
    only with a ground cluster), or an army model whose data keeps small clusters.
  - Measure: with the rule off, workers lost to enemy fighters at home while Gary's fighters stand out of contact.
- **A parked build yields to fighters at home** (option `parkyield`, Task 41a, #72; opt-in, in none of the six
  manifests; `macro.py` `_yielded`, DEFENSIVE_BUILDS). With enemy ground fighters at home, a fighter's affordability
  leaves out the minerals of the parked builds other than defensive ones (static defense, supply, the first producers);
  the builder still waits at its spot, and the build goes on when its money is there.
  - Why scripted: the macro keeps a parked build's money from every other decision. Human game 10: a Spire parked with
    200 minerals from 4:19 to 4:51 while "waits: Zergling needs money" and the Drones died. In the rush drills' 72 Zerg
    games (ZR40\*, ZG40\*) a fighter waited so with a non-defensive build parked at home 27 times; T and P never.
  - Replace with a macro that weighs a parked build against the moment (the rush inputs into the parking decision).
  - Measure: with the rule off, fighters refused for a parked non-defensive build's money while the base is attacked.
- **Older rules, to review** (scripted before 2026-10-20; each needs a full entry when next worked on): Gary-Z's
  alarm (in gz1; off in gz1dev since gz0.34dev, Task 40b-2) and the natural colonies; the v0.16 hunt and base scans; the fight
  layer's other rules (the Zerg roles' retreat when outweighed; RoleAhead's hand rules in contact, gt1's whole fight
  in contact); Gary-Z's army rules (raid, join, sweep, press; the posts have their entry since Task 39b).

## When a new replay pack lands

```
python ingest/inventory.py --source cwal
python resim/run_batch.py --source cwal --remastered
python ingest/build_orders.py --source cwal
for m in TvZ PvT PvZ PvP ZvZ TvT: python ingest/{macro,army,fight}_dataset.py --matchup $m --source cwal
python -m train.macro --matchup TvZ --race Z --weight-modern 10      # judge with --test-era modern
```

Both eras with the modern games weighted ten to one is the measured recipe (docs/DATA_ERAS.md).
