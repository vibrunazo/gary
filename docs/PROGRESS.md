# Gary — Progress

Where each Gary version stands against [ARCHITECTURE.md](ARCHITECTURE.md). The architecture
says what Gary should become; this file says what exists. Only the components that matter at the
current stage are listed; later ones (narrator, broadcaster, language models...) join when work
on them starts.

Legend: **—** not started · **○** scripted stand-in · **◐** partial · **●** working (for now)

## Roadmap phase

**Now: P4, the self-play skeleton** ([ARCHITECTURE.md §12](ARCHITECTURE.md#12-roadmap); the plan:
[SELF_PLAY.md](SELF_PLAY.md)), with P2b (first playable) reached early: Gary plays whole TvZ games
against people through the Remastered bridge, which re-simulates in OpenBW to the same state. The
phases didn't go strictly in order: the macro and army are learned by imitation (P3-style pieces)
rather than scripted, because the replay pipeline made that the quicker way to a playable Gary.
Since 2026-10-15 every piece of the self-play loop is being built crude before any is polished: a
learned Zerg opponent (Gary-Z), a humanlikeness classifier as the anchor the league isn't trained
on, the league itself, and RL on paired branches (a moment saved and played twice, both bots live).
Where it stands (2026-11-23): one Gary for every race (the refactor, 2026-10-20), playing Terran as `gt1`
(gt0.22), Zerg as `gz1` (gz0.15) and Protoss as `gp1` (gp0.16, crude); learning is trained and judged in `gt1dev`
(gt0.60dev since 2026-12-07: the tactical intent layer, the TvZ trunk, the live human games' fixes and Task 39b's Comsat due folded in), `gp1dev` (gp0.43dev since 2026-12-07, with the PvZ trunk's goals, the same fixes and Task 39b's routed scout and Corsair main check) and `gz1dev` (gz0.34dev since 2026-12-08: the rush-input macro models with Gary-Z's alarm off, Task 40b-2; gz0.33dev: the ZvT trunk's `PREP_VS_MECH` goals; gz0.32dev: one macro model per race now in both, with every matchup's styles, each matchup's fights by its own pros' role
model, the Zerg's reading its own decision history), which run without the stop-gaps over the layers being learned (AGENTS.md), and gt1dev against
gz1dev is the TvZ self-play pairing, balanced (each side wins or leads in 38% of 96 games). The one RL run
that held, on the Terran's fight roles (rl1), was in gt1dev from gt0.6dev to gt0.35dev: gt0.36dev replaced it with
the role model learned from the pros' units with siege, unsiege and mines (tvzmodes), since rl1 has no siege. RL is
parked (TODO.md); the army's commit decision on paired branches, learned offline, was at chance on 1,004 pairs
(docs/SELF_PLAY.md). Since 2026-11-23 the direction is docs/REFOCUS.md v2.1 (TODO.md, Direction): Phase 0 (the
remeasure and housekeeping, done), then Phase 1, scouting first and then the TvZ strategic trunk (an
enemy-plan belief, a persistent strategy card, branches by the pros' conditional choice frequencies, templated
explanations), with the army's retreat hold beside it. Phase 1 was completed on 2026-11-25 on the user's sign-off: its
pieces are options on gt1dev (gt0.53dev), described in docs/ARCHITECTURE.md §6.11. Phases 2 (top-down tactical
intents, mid-game directives) and 3 are open.

| Phase | Status | What exists | What's missing for its exit criteria |
|---|---|---|---|
| P0 Infra | ◐ | OpenBW env, human interface v1, POV and decision logs, eval against scripted Zergs, replayed pros and pro scenarios; ~150k 45-second scenario plays per hour; full games 14 at a time (one torch thread each: 2.7x faster); games deterministic per seed, replayed to any moment to branch, and branched live with both bots (`eval/pairs.py`: checked every game that a sampled branch replays the same; commit pairs with the forced arm locked, 336 of 336 checks identical); decision records for every layer of both sides (`eval/why.py`); a run monitor page (`eval/monitor.py`); the Remastered bridge 1:1 with OpenBW (`adapters/scr_bridge/tools/parity.py`) | The formal trace schema; classic bots to play against; (a crash of the native env inside a branch, 1 game in 144: most likely memory starved by orphaned workers of a stopped job, since killed) |
| P1 Data | ◐ | 92k replays indexed (18.9k of the Remastered era, ~3,000 a matchup), resim with Remastered support, fog-of-war views; macro, army and fight sets for all six matchups (docs/RACES.md) | Camera logger, camera inference, fitting human profiles from data (select-to-order times fitted; click scatter and camera still placeholders) |
| P1b Taxonomy | ◐ | TvZ build clusters with readable rules (`taxonomy/discover.py`) | A reviewed `taxonomy/tvz/v1.yaml`, stability and gold-set reports |
| P1c Strategy stats | ◐ (started) | The strategy selector's table: each build style's results per map in Gary's own games (`eval/selector_table.py`, v0.19) | Win-rate tables from pro replays, the feature library, guide claims |
| P2 Micro | ◐ | Fight, command and role models from pro skirmishes; home-defense scenarios and 120 s episodes from pro replays; roles by hand rules in contact, a role model learned from the pros' units before contact (v0.29); stim learned from the pros (v0.27); RL on the roles four times, each ending at its start (three for the Terran, one for Gary-Z on paired episodes): roles stay at imitation and rules; choke blocks as a skill | Responses within the human band: the humanlikeness classifier's fight rows (lone outnumbered units never move away, pros 11-18%; marines rarely stimmed at the sight of mutalisks; no moving between shots) |
| P2b First playable | ◐ | Full games against people, offline, via the bridge (two human games so far, both lost by Gary; their failure lists shaped v0.26-v0.27 and the classifier); learned macro steered by build style, the style chosen per map (v0.19) | Build timings within tolerance (≥18/20 unharassed runs); supply blocks and idle production under harass within the human band |
| P2c Debug viewer | ● | POV viewer with cursor, clicks and every action in words; videos | Trace overlays beyond actions |
| P3 BC full game | ◐ | Separate imitation models for macro, army movement and fights, for the Terran and (Gary-Z) the Zerg; a role model learned before contact as well as in it, each side; belief models of the enemy army, each side (frozen; off by 11.7 supply on league games against 5.9 on pros: Gary's armies aren't the pros'); a value network for the Terran (`gary/policy/value.py`); the humanlikeness classifier and its pro-distance table (`eval/humanlike.py`) | One policy with intent and belief heads, the Opponent Model; Gary closer to the pros in the classifier's table (it tells them apart at AUC 0.99+) |
| P4 RL | ◐ (parked) | RL on fights (scenarios, episodes): the first run that held (rl1, the Terran's roles; in gt1dev until gt0.36dev, replaced by the imitation role model with siege and mines); macro from branches (nothing: a decision is worth sd 130 against chaos's 512); per game: the strategy selector (v0.19: losses 57 → 30 of 333), the early-defense switch; the self-play skeleton: both sides on the one agent, the league (`eval/league.py`: paired 96-game rounds, the gap to modern pros with its spread), the dev manifests without stop-gaps, the TvZ pairing balanced (38% each side); the army's commit decision on locked paired branches, learned offline (`train/commit_pairs.py`: at chance on 1,004 pairs); a stop-gap imitated from its advice (the hunt: `huntadvice`, `--rule-labels`) | A learned layer beating its imitation start in 96 paired games on the commit decision; Gary-Z's commit pairs; Elo gain at equal humanlikeness |
| P5 Explain, P5b Broadcast | — | (The POV viewer's action overlay is a start) | |
| P6 Deploy | ◐ | Remastered bridge for offline games, 1:1 with OpenBW (a LAN replay re-simulates to the same state) | Pro blind-test sessions; the bridge's known bugs (a supply depot placed a tile off at expansions) |

## Components by version

| Component | What it is | Now (gt1 gt0.10, gt1dev gt0.24dev, gz1 gz0.3, gz1dev gz0.13dev, gp1 gp0.4, gp1dev gp0.6dev) | v0.29 | v0.28 | v0.27 | v0.26 | v0.25 | v0.24 | v0.23 | v0.22 | v0.21 | v0.20 | v0.19 | v0.18 | v0.17 | v0.16 | v0.15 | v0.14 | v0.13 | v0.12 | v0.11 | v0.10 | v0.9 | v0.8 | v0.7 | v0.6 | v0.5 | v0.4 | v0.3 | v0.2 | v0.1 | v0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Game: headless | OpenBW game Gary plays in for development and tests (`env/`, `gary/env.py`) | Melee games on any map, network-style command delay, replays saved | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| Game: live Remastered | Gary in a real StarCraft: Remastered client over LAN (`adapters/scr_bridge`) | Plays, 1:1 with OpenBW (a LAN game re-simulates to the same state); known gaps in the bridge's map checks and hotkeys (its README) | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | — |
| Human interface | The only path to the game: screen clicks, camera, fog, reaction delay, APM (§6.3) | Clicks, drag boxes, camera hotkeys, fog, reaction delay, APM budget; pro-speed hands fitted to pro replays' select-to-order times yet | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| Perception and memory | What Gary knows: visible units, remembered enemy units (§6.9, §6.10) | Fog and hidden enemy HP; remembers enemy buildings and the enemy army seen in the last 3 min; map analysis (`gary/terrain.py`): main ramp, natural, natural choke; walls (`gary/walls.py`): which units get between buildings and cliffs, and where the openings are (not used in play yet) | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ |
| Macro decisions | What to build, train, research, and when | Learned from the pros (the shared Terran model over every matchup's games, both eras, the matchup, year and map as inputs); the model's units queued in the building two deep (gt0.9); stop-gaps on top in gt1 (the pros' caps, the SCV cap, the bank escape, the under-half rule, summed odds for one-offs and expansions, answers to lurkers and mutalisks, the early-pool posture: AGENTS.md's register); gt1dev without the caps, SCV cap and bank escape, drawing from the model's odds (dice) | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ○ | — |
| Macro executor | Carries out macro decisions: placement, production, gas, mining (§5) | Shared Executor with a Terran and a Zerg plug (refactor Phase 1): any Terran building, unit, add-on (placed where it fits, gt0.6), research, upgrade, expansion; trains into a busy building's queue (gt0.9); Zerg larva and building morphs, drone builds, overlords ahead (gz1) | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Army decisions | Where armies go, move vs attack, whether a fight is worth taking | Clusters with commitments (keep, engage, move), learned from the pros, drawn from their odds; the static guard a nudge on engages into static defense (gt0.10); the hunt far ahead and squad search, the overlord hunt (stop-gaps, off in gt1dev, where the hunt runs in advice mode); control groups by type in gt1dev and gz1 | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ○ | ○ | — |
| Micro | Unit control in fights: stim, spread, siege, focus fire, spells | A role per unit every half second: by hand rules in contact in gt1 (RoleAhead), by the model learned from the pros' units in gt1dev (attended units, the again decision, several orders a turn; its RL run rl1 until gt0.36dev, then the model with siege, unsiege and mines); before contact the role model in both; stim learned from the pros; marines loaded into bunkers by rule | ◐ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | — | — | — | — |
| Scouting | Finding out what the opponent does | One worker at 9 SCVs to the enemy start locations | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | — | — | — |
| Reflexes | Quick reactions outside the plan (worker defense, repair, retreat) | Scripted worker pull, 3 workers per attacker, not against flyers or more than 8 zerg supply (v0.26); unfinished buildings get a new SCV; SCVs repair a bunker under attack, and 3 a threatened turret (v0.27); burrowed lurkers near Gary's fighters scanned (v0.22) | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | — | — | — |
| Attention arbiter | One camera and one APM budget shared by all tasks (§6.7) | One task at a time in a fixed priority order (Gary-Z's turns as its rotate option); leases enforced by priority since v0.10 | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Strategy layer | Picks the build and switches plans from what it sees (§6.8) | The build style per map from counted game outcomes (`gary/agent/selector.py`, v0.19); `--style` overrides it; an early pool switches Gary to a scripted one-base defense until it's held; an alarm from nothing seen is called off until 4:00 (v0.18); the early-pool defense from 2:30 whatever is seen, unless the rules switched first (v0.22) | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | — | — |
| Opponent model | Beliefs about the opponent's build and army | A belief model of the enemy army from what the player saw, each side (`train/belief.py`: off by 5.9-5.3 supply on held-out pros); not used in play by default | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| Replay pipeline | Inventory, build orders, resim, desync checks (§7.1–7.2) | 92k replays indexed (18.9k Remastered era); TvZ, ZvZ, TvT re-simulated, Protoss mostly its modern games; fog-of-war views | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| Build taxonomy | Build styles discovered from replays (§7.3) | TvZ clusters with readable rules; style labels for ~45% of players | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| Training sets | Data for the learned models | Macro, army (v5 for TvZ: known enemy buildings, cells unseen, static defense) and fight sets for all six matchups; the response sets (`ingest/response_dataset.py`): the pros' units' roles before contact and in it, each side | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | — | — |
| Learning beyond imitation | Outcome-weighted learning, reinforcement learning | A value network (reads who is ahead; the league's gg since 2026-11-18); the roles RL (rl1, the first run that held, in gt1dev until gt0.36dev); the army's commit decision on locked paired branches learned offline (`train/commit_pairs.py`: at chance so far); a stop-gap's advice as labels (`--rule-labels`); the rules in docs/SELF_PLAY.md | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | — | — | — |
| POV viewer | Watch any game from Gary's screen (`viewer/`) | Cursor, clicks, every action in words; Remastered replays; videos | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | — |
| Trace | Gary's decisions and reasons, recorded (§6.5) | Decision log with model probabilities and fight estimates; POV action log; the learned layers' decisions per league game (`gary/decision_log.py`: inputs, the drawn decision, its log-probability) | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | — |
| Evaluation | Matches against opponents, many seeds, a scoreboard (§9) | `eval/league.py`: Terran against Zerg, paired 96-game rounds on the ladder maps; `eval/gap_windows.py`: the gap to modern pros per window with a bootstrap spread; `eval/attacks.py`: the attacks' trade and what began each; `eval/humanlike.py`; `eval/scenarios.py`; `eval/why.py` on every game's records | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ◐ | ○ | ○ | — |
| Matchups and races | Gary plays every race and matchup by design (ARCHITECTURE.md §1); TvZ was the first | One Gary for every race (refactor, 2026-10-20): Terran (gt1, gt1dev) and Zerg (gz1, gz1dev) in TvZ; ZvZ and TvT play (tests/test_matchups.py); models for all nine matchup-races; Protoss data and models, no executor yet (Phase 4); the audit: docs/RACES.md | T (+Z) | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T | T |

Since the refactor (2026-10-20) a version is a manifest: `gt1` (gt0.x) plays Terran, `gt1dev` (gt0.xdev) is
where learning is judged, `gz1` (gz0.x) and `gz1dev` (gz0.xdev) the same for the Zerg. The per-version columns
above stop at v0.29; each later version's change and the rounds that adopted it are in the comment above its
definition in gary/agent/manifests.py and in the entries of "Next" below:

- **gt0.1-gt0.5** (2026-10-20/22): v0.29 with the options adopted round by round (the commit model, its draws and
  floor, summed odds, no natural bunker, depots ahead, the overlord hunt, the hunt far ahead and squad search,
  the static guard, the fight roles from whole games, lone units by the roles model). **gt0.6**: add-ons placed
  where they fit. **gt0.7**: keep_busy gone, the model's waiting units queued. **gt0.8**: depots ahead gone.
  **gt0.9**: the model's units trained into a busy building's queue. **gt0.10**: the static guard a nudge.
- **gt1dev**: gt1 with the role model in contact, control groups and rl1 (gt0.6dev), gt1's versions as they came,
  without the stop-gaps over its learned layers and the hunt in advice mode (gt0.10dev), drawing its macro from
  the model's odds (gt0.11dev), its buildings placed beyond a full main (widespot, gt0.12dev), the macro model's inputs as its replays count
  them (seenall, gt0.13dev), the army model's counts as its dataset's (armyseen, gt0.14dev), its
  building history as the replays count it (builtcount, gt0.15dev), its unit counts too (unitcount, gt0.16dev), the pros' build styles by
  their shares (styleroll, gt0.17dev), without the early-pool posture (noalarm, gt0.18dev), the macro model trained with every game's style (stylev2, gt0.19dev), the workers on gas its decision (gastarget, gt0.20dev), against a Protoss its PvT role model (pvtroles, gt0.21dev), its siege and mines there (pvtmodes, modedice, gt0.22dev), against a Terran its TvT role model (mirrorroles, gt0.23dev), its macro model trained with every matchup's styles (allstyles, gt0.24dev); rl1 replaced by the role model with siege, unsiege and mines (tvzmodes, gt0.36dev); the later versions in the entries below.
- **gz0.1-gz0.2** (2026-10-20/22): the Zerg on the shared agent, then its army on control groups by type.
  **gz1dev**: gz1 without its stop-gaps (gz0.2dev), its overlord history its own (gz0.3dev), seenall (gz0.4dev), enemy HP as its data (zfullhp, gz0.5dev), its eggs counted as its data
  (eggs, gz0.6dev), the drones on gas its macro model's decision (zgastarget, gz0.7dev), its buildings' history its own (ownbuilds, gz0.8dev), three builds parked at once and the gas head reading waiting decisions (parkmany, gaswaits, gz0.9dev), against a Protoss its PvZ role model (pvzroles, gz0.10dev), one macro model for every matchup with every matchup's styles and against a Zerg its ZvZ role model (allstyles, mirrorroles, gz0.11dev), its own decision history (ownhist, gz0.12dev).

## Versions

### Next: the self-play skeleton (started)

Every piece of the self-play loop, crude, before any of it is polished (docs/SELF_PLAY.md has the
plan and the full log).

- **The bridge, 1:1 with OpenBW:** a LAN game in Remastered re-simulates in OpenBW to the same
  state (`adapters/scr_bridge/tools/parity.py`), so games against people are as informative as
  headless ones.
- **Gary-Z v0, a learned Zerg opponent (`gary/bots/gary_z.py`):** Zerg v3's hands with the Zerg
  macro model (steered by a pro build plan rolled per game: 11 plans from the pros' openings) and
  the Zerg army model. Its execution leaks, found with probes and fixed one by one: decisions at the
  pros' tempo (a few-percent Creep Colony had come 100 times a minute), the hands shared by streaks
  (a camera tug-of-war froze the macro for minutes), gas drones re-staffed after a float, groups by
  supply and by type clicks, no earliest attack (its army model was never asked before 7:00).
  Acceptance (48 games, three maps, 20 minutes, against v0.27): Gary-T won 20, lost 1, 27 undecided;
  plans spread like the pros'; the same seed gives the same game. Its macro matches the pros' to
  8:00 (drones 24, three hatcheries); its army is half theirs, and it fights with v3's scripted micro.
- **The humanlikeness classifier (`eval/humanlike.py`):** one player's side, per minute, from the
  replays as that player saw them, against 300 pro games on the same maps: the economy, the army's
  composition and placement, and the moments before contact (what its units do when enemy
  fighters come into view: the user's sense of Gary as "AFK" was anticipation, not reaction time).
  It tells Gary from the pros at AUC 0.99+ in every minute, so the work list is its per-feature gap
  table, and a gap score that moves. Gary-T's biggest gaps: lone outnumbered units never move away
  (pros 11-18%), they attack (67-86%, pros 39-52%), marines rarely stimmed at the sight of mutalisks
  (14%, pros 40%), no moving between shots (pros 4-10%), bunkers and turrets the pros don't build.
  Gary-Z's: an army bunched, standing, at home. Games against the replayed-pro fixture can't be
  measured (it creates its units in the engine).
- **v0.28:** v0.27 whose army layer doesn't hold plain moves on the fight estimate's noise (it held
  ~90% of its decisions at 5-6 minutes, 92% of them within 2 points). Against the replayed pros (24
  games): won 5, lost 0 (v0.27: 2, 0).
- **v0.29:** v0.28 with a role model learned from 600 pro games' units before contact as well as in
  it, with a where head (each unit's move): the hand rules in contact, the model before it. On 226 pro
  home defenses: a tie with v0.28 (-2 +- 6 net value); its roles everywhere lost 52 (the rules were
  tuned on those scenarios for twenty versions). The neural role policy is the league's learner.
- **Gary-Z's fight roles:** the same role model, learned from 600 pro Zerg games (0.8M labels before
  contact), carried out with Gary-Z's hands (`gary/bots/zerg_roles.py`) in place of v3's scripted
  micro. Results and army rows unchanged (24 games): a few orders a minute in fights can't move an
  army that stands bunched at home; that was the army layer above.
- **The league (`eval/league.py`):** rounds of Gary-T against Gary-Z in parallel headless games; per
  game the result, both sides' gap scores and the learned layers' decision log (inputs, the drawn
  decision, its log-probability: what RL learns from). Gary-Z's army layer now draws each group's
  destination from the army model's odds; it had taken the likeliest cell for every group, nearly
  always home. Round r1 (v0.29, 24 games, 20 minutes): Gary-T won 6, lost 0, 18 undecided; Gary-Z's
  army at 8-10 minutes at home 56% (79% before; pros 35%), spread 15 tiles (6; 21), standing 43%
  (67%; 42%), 6.6 orders per fighter (4.2; 6.4). Fight episodes train the fight roles; the army layer
  learns from the league's outcomes.
- **The first RL update (`train/league_rl.py`):** both sides' learned layers log their decisions in
  league games (the Terran's army now draws too, option `draw`); each decision is scored from the
  replay (fight roles: the fight's net value over 45 s; army layers: the side's army-supply share 45 s
  later), and each layer takes one PPO step with a KL leash to its imitation model. Round r3 with the
  updated models against round r2, same seeds: no change past noise (Gary-T won 9 and 8, lost 0; mean
  outcomes and gap scores within their spread), as expected of one small step on 24 games. The loop
  runs end to end: play, log, score, update, play.
- **The first nights (`eval/league_loop.py`, `eval/pairs.py`):** one RL target, Gary-Z's fight roles,
  on paired fight episodes (a fight saved and played twice from the same moment, both bots live); the
  army layers frozen at imitation. Each round: fresh seeds, a candidate trained from the pairs (KL-leashed
  to imitation) and kept only if its A/B pairs beat the incumbent and its games aren't less pro-like.
  Checked before the runs: the same seed replays identically, an arm replays identically from a saved
  moment, the main game is unchanged by the branches. Twelve rounds, 288 games: no candidate kept (the
  A/B pairs within noise; bigger steps drifted from the pros, which the gap test caught); no learned
  retreat. So, Gary-Z's army layer: most of its ground army was never in a group the army model moved,
  and v3's lurker routine starved the rest for minutes. Fixed: the army model moves the whole army by
  clusters. Gary-Z's army now spends 47% of 5-7 minutes at home (78% before, pros 38%), its gap score
  falls to 0.34 there (0.45), the decided share rises to 38% (17%); it's more pro-like but not stronger
  (Gary-T won 9 of 24, 4 before). A Zerg belief model, frozen (pro games only).
- **Night n3, with clusters:** more fights, more pairs; the gate kept all five candidates (each A/B
  within noise, all five above zero, their games more pro-like each round). The final model against
  the imitation model on fresh seeds: +0.059 +- 0.054 net value a fight (not settled), Gary-Z's gap
  score 0.40-0.46 against 0.51-0.55 after 8 minutes. A second batch of fresh seeds: pooled over 373
  paired fights +0.020 +- 0.046, no gain; the retreat share equal. Three nights, 432 games: no
  measurable gain from fight-role RL, no learned retreat. The gate is now stricter. Gary-Z still wins
  no game.
- **Fixes from Fable's review:** the Zerg roles had ordered only the most urgent role group each half
  second and logged every unit's draw as done (the nights trained on roles that never happened): now
  every group is queued and only executed decisions are logged. Each league game replays a sample of
  its branches, and a round whose sample disagrees is voided (memory corruption gives wrong outcomes
  without crashing).
- **Why Gary-Z loses (`eval/zerg_losses.py`, against 60 pro Zergs):** its fighters die in the field
  at odds of 1 to 3 (pros about even), with 15% of its army there (pros 27%): clusters trickle in alone;
  its army is half the pros' and nearly all zerglings, no mutalisks at 8-10 minutes (pros 6-8, killing 9
  SCVs a game), and it barely attacks. The roles were never the bottleneck.
- **One army decision against the game's chaos (`eval/army_effect.py`):** at 77 moments of Gary-T's
  games, its army attacking against holding, branched with the hands redrawn: the decision's effect
  over 90 s varies three times as much as the chaos does (sd 650 against 210 value), past two standard
  errors at 62% of moments, attacking better at 40%. Army RL on paired branches can start with the
  score as its outcome, without a critic first.
- **Gary-Z's army and economy, three rounds on the same seeds (c1-c3):** its drones went back to gas
  only below 150 gas, so it mined none from 4:00 to 8:00 with ~160 banked: now below 300 (gas at 8-10
  minutes 250-400, was 80-130), and no floating while a Spire stands and its first mutalisks aren't made
  (pros save ~700 gas for them); a cluster under half the main one's size joins it. About half its
  games now make 10-20 mutalisks (none before), but they kill 0.3 SCVs a game against Gary-T's 9-11
  turrets (pros 9 SCVs); its fighters die at field odds of 0.38 (0.33; pros 0.71), with 16% of its army
  there (15%; pros 27%); Gary-T won 9, 7, 9 of 24. Gary-Z's army stays half the pros' (13 supply at
  10-12 minutes, pros 26-33), its minerals short when the Spire finishes: winning needs its macro, not
  more execution fixes.
- **RL on Gary-T's army layer, loop a1 (5 rounds, 120 games):** paired 90 s branches with every army
  decision of the window drawn apart: one candidate kept (A/B +0.50 +- 0.41), three rejected; about +-5
  per pair, the credit spread over dozens of decisions. Next loop: one decision branched, the rest with
  shared dice.
- **Loop a2, one army decision branched:** two candidates kept on a standard error, but the final model
  against the imitation one on two fresh batches: -0.18 +- 0.30 (262 pairs), no gain. At this scale
  (a few hundred decisions a round, +-5 noise a pair) the army layer doesn't learn either; the effect
  measurement's contrast (the whole army attacking or holding) is far bigger than the model's own
  alternatives.
- **The roles line closed:** the last fight-role run (decisions logged as carried out, a two-standard-
  error gate) kept nothing in six rounds; five tries at RL on per-unit roles have ended at the start.
- **Gary-Z's macro audit:** its decisions follow the macro model's odds (not the decoder); the model in
  Gary-Z's states gives mutalisks 3% at 6-8 minutes where pros produce 22%, and buildings 27-39% where
  pros put 17-18% (half creep colonies): Gary-Z's states look unlike the pros' to the model.
- **Attack or hold, learned (`train/engage.py`):** from 1.3M pro army orders, whether the group was sent
  into the enemy: held-out AUC 0.80. In play (option `engage`) it draws attack or hold and the army
  model picks the destination on that side; RL on paired branches forcing attack in one arm and hold in
  the other at one decision, the contrast measured at three times the chaos.
- **Placement check before the engage loop:** Gary-T's army is at home 20-29% of 8-10 minutes against the
  pros' 60% (older than drawing; partly hunting a passive Gary-Z). Calibrated, engage still goes in too
  often: its odds are per pro order, and Gary asks far more often than pros order; the army layer needs
  a when-to-order estimate. RL against a Gary-Z that never wins would learn to exploit it: the engage
  loop waits.
- **What drives Gary-Z's static defense:** the Terran army it sees. With it removed from the macro model's
  inputs, creep colonies fall from 7% to 2% of its odds at 8-10 minutes and drones rise from 22% to
  31%: the model answers visible pressure as pros do, and the pressure is Gary-T's army roaming (at home
  20-29% against the pros' 60%). The sides' humanlikeness is coupled.
- **Gary-T's army moves paced at the pros' rate** (1-6 moves of 2+ cells a minute; it made 9-19): its
  army stands as pros' do (0.40 of 8-10 minutes, pros 0.39), at home a little more (0.33, pros 0.60),
  its gap score lower at every minute range. Gary-Z, under less pressure, drones closer to the pros
  (22 at 8 minutes, pros 25) and has 22 army supply at 12 minutes (13 before, pros 33); still no win:
  its gas now banks unspent and minerals are short.
- **Gary-Z's mutalisks were a decoder after all:** in c5 the Spire finished in most games, yet 12 of 24
  decided no mutalisk with 600-800 gas banked. Drawing from the full odds at every decision, Gary-Z took a
  Hydralisk Den at 1-6% in 21 of 24 games, and the macro model, reading that history as a lurker
  player's, gave mutalisks 0.8% (16% with the history cleared). A building that opens a tech path now
  needs 10%+ odds. Same seeds (c6): Dens in 9 games (21), spire games deciding mutalisks 19 of 21 (11 of
  23), up to 59 a game; Gary-T won 11 of 24 (5), Gary-Z none.
- **Decision records (before the next RL loop):** every why-question so far (the sunkens, the roaming
  army, the dropped orders) cost a script re-simulating replays. Now every layer's decisions of a game,
  both sides, are saved next to its replay (`<game>.records.jsonl`): what each saw, its top alternatives,
  the choice, who chose and what intervened, each order's fate (sent, refused, retried, dropped, done),
  and who had the hands; `python -m eval.why <game> --minute M` prints a window in time order. The game
  is unchanged by them (seed 3005 replays to the same log). Watching Gary-Z's screen from 4 to 10
  minutes first, the first thing wrong was four Creep Colonies decided in 20 s at 3-6% odds while it had
  19 drones (pros 22 at 6 minutes). The records answered it in one query: after a parked decision (Lurker
  Aspect, waiting for money) Gary-Z treated its larvae as taken, so Drones were set aside as "no larva
  free" with 5 larvae standing and only options over 5% stayed; and three of the four colonies were
  never built, the job counting a colony 2 tiles away as its own.
- **Two rounds read from the records (c7, c8, c6's seeds):** with the larva bug fixed (c7) Gary-Z drones
  past the pros (27.5 at 8 minutes, pros 25; c5 22) and decides a third fewer creep colonies, but its
  army doesn't grow: at 11:00 one game had 1,758 minerals, 39 drones, 3 hatcheries and no larvae. Its
  records showed why in one query: the next expansion's drone had walked since 8:00 toward a point on
  the map's edge row it never reached, and the job never gave up, so no other expansion was decided (the
  Heartbreak edge bases: decided 7 times in 8 games, never built). Gary-Z's jobs now send a drone again
  after 45 s of walking, and drop an expansion whose drones twice never arrive (c8: 8 dropped). Minerals
  at 12 minutes 648 -> 378, army units 11 -> 14 (22 at 15), its gap score 0.34 -> 0.30; Gary-T won 9 and
  8 of 24, Gary-Z still none, 3 hatcheries at 12 minutes.
- **The records aren't complete for RL yet:** paired-branch arms are left out (and they are what RL
  trains on), records and the RL arrays share no decision id, a decision's record has no candidate-vs-
  incumbent odds and no input attribution (which inputs moved its odds), and some layers (Gary-T's fight
  rules, v3's mutalisk and lurker routines) leave only notes.
- **Arm records and input attribution:** each paired arm's records are kept (`eval/why.py --pairs` lists
  a game's pairs with the first decision where the arms differ, `--pair N` shows both arms), each learned
  decision linked to its row in the RL arrays and, in an A/B arm, with the other model's odds of the same
  choice. A learned decision also records what its odds rest on (each group of what it saw of the enemy,
  its money, history and plan zeroed in turn): Gary-Z's 7% creep colonies rest on the Terran army it has
  seen most (7% -> 4% without), as the offline probe found. A first engage game with pairs already shows
  the RL problem in plain sight: the one decision trained (the forced attack or hold) is redrawn by the
  arm itself 15 s later, and the arms end within a point of each other (two training pairs: a lead,
  not a result).
- **What Gary saw and lost between decisions (2026-10-18, `gary/agent/sightings.py`):** three record
  kinds for the human games' questions (does it react to an army approaching, to the first losses, or
  never; why was that marine there alone). `seen`: enemy fighters on contact, when 2+ supply of them is
  new, else every 10 s in sight, with where, by which base, how far from Gary's nearest building and
  whether they are closing on it (tiles gained in 5 s); an enemy building the first time it is seen.
  `belief`: once a minute with the belief model on (option `belief`), the Zerg army it expects against the
  most seen in 3 minutes. `death`: each own fighter gone, where, alone or with how many within 6 tiles,
  the enemy near it, the last source that ordered it (its lease) and who had the hands; marines sent into
  or standing by a bunker aren't deaths. From hi.observe() every half second, Gary-T only; the game is
  byte-identical with the looks on and off (one v2 game, replay and POV). `eval/why.py` shows them
  (`--layer seen`, `death`, `belief`). Live play now saves the POV log, trace and records every minute, so
  a client that dies keeps the game so far.
- **Human game 3 (2026-10-18, `runs/live/v029commit_human3`, v0.29 with `commit`; the user's Zerg won
  at 21:11; records, trace, POV and replay saved):** the user: "played MUCH better than last time;
  most of the AFK feeling is gone"; Gary "could have won at many points" (the natural broken at 6:30,
  the attacks at 9:00, 13:00 and 18:20 with the bigger army) "and always threw it": marines into the
  main's sunkens one at a time, no stim heard until 20:15, medics late, never six marines behind the
  mineral line; still bot-like: lone marines chasing 3 mutalisks across the map and dying, SCVs
  running main to natural and back, SCVs in the attacks, 12 marines shooting an egg. Overpool: the
  early zerglings again killed lone marines (1 against 6 by the bunker) and lone SCVs; the scouting
  SCV dodged the zerglings well; at 3:30 one zergling in the base drew no reaction (the rush posture
  keeps the marines in the bunker: nothing decided, by the records). What the records say:
  - **The two retreats that threw the win were draws.** The `commit` option plays with `draw=True`
    (the league's training mode), so the commitment layer samples: at 6:33 the 13 marines at the
    user's broken natural were sent home by "move (4.8%)", at 7:49 the 12 marines again by "move
    (5.1%)"; 19 commitments under 15% were drawn and sent in the game (5:22 move 4.2%, 12:28 move
    7.7% with 20 units, 15:23 move 7.3% with 17...). Play must take the likeliest decision; only
    training samples (CONTROL.md step 7). c9 and c10 were drawn too, so their play numbers are those
    of a sampling Gary.
  - **The fatal attacks were the hunt rule, not the commitment model:** at 8:32, "hunts, no enemy army
    seen for 73 s: where an enemy building was", 23 units attack-moved into the main at "100% sure",
    re-issued every 8 s; the marines arrived one by one into three sunkens (46 deaths in minute 18 the
    same way). The v0.16 hunt, adopted against Zerg v3, is a scripted attack decision on top of the
    learned one.
  - **Lone marines against mutalisks are the fight roles:** "fight: 1 Marine/Medic -> close in" and
    "1 Medic -> fire" against 3 mutalisks at 13:39-13:48 and 15:15-15:37, each dying alone (held by
    roles CLOSE_IN or FIRE); the roles send single units at flyers they can't catch.
  - **Macro:** Academy 7:39 (pros ~4:10), first Medic 8:39, Stim Packs 11:23 (6%), no third Command
    Center all game with 800-1,100 minerals banked at 11-13 min; turrets at 9:41 against mutalisks
    seen at 8:50, repaired (the user noticed).
  - **Deaths:** 176 fighters, 77 at the user's bases, 62 in the field, 37 at home; alone 50 (28%, pros
    12%); last held by army ARMY_ATTACK 70, roles CLOSE_IN 33, roles FIRE 12, reinforce 8.
  - Live note: the start command focused Gary's client, so the user saw Gary's spawn; focus the user's
    client after Alt+O.
- **The night after human game 3 (2026-10-18, runs/night, runs/league/f_*; every variant 24 games against
  Gary-Z on the three maps to 25 min, seeds 5001+, and 16 against Zerg v3):** the fixes, each an option
  judged on the same seeds (the roles' fixes in all: medics never fire or close in alone and follow the group
  that does; away from home no closing in on a group of flyers; mineral-line turrets at an end of the line
  toward the CC, no spot at the map's edge: 16 of 16 turret orders sent in a v3 mutalisk game, 13 before).
  | Gary-T against Gary-Z | won | lost | time | gap T 5-7 / 8-10 / 11-14 / 15-20 / all | v3 won-lost-time |
  |---|---|---|---|---|---|
  | commit+draw (as played) | 13 | 0 | 11 | .38 .47 .49 .55 / .38 | |
  | commit (the likeliest) | 7 | 0 | 17 | .47 .47 .58 .59 / .41 | 8-1-7 |
  | commit+nohunt | 0 | 0 | 24 | .47 .39 .58 .59 / .42 | 4-0-12 |
  | commit+nohunt+mass | 4 | 1 | 19 | .43 .35 .54 .44 / .34 | 3-0-13 |
  | commit+act (acts at 41% odds) | 6 | 0 | 18 | .46 .46 .56 .56 / .38 | |
  | commit+act+nohunt | 3 | 0 | 21 | .46 .44 .55 .54 / .37 | 4-0-12 |
  | commit+act+nohunt+mass | 3 | 0 | 21 | .43 .45 .48 .46 / .32 | 4-0-12 |
  | commit+draw+floor (no draw under 15%) | 8 | 1 | 15 | .42 .47 .52 .53 / .35 | |
  | commit+draw+floor+mass | 9 | 0 | 15 | .40 .45 .49 .50 / .33 | 10-1-5 |
  | commit+draw+floor+nohunt+mass | 6 | 0 | 18 | .40 .44 .49 .49 / .34 | |
  - **The decode:** the likeliest of keep / engage / move is keep most ticks, and Gary-T turned passive (7
    wins, worse late gap); acting at the pros' rate (41% odds of acting, where the deterministic rate matches
    the drawn one over 4,821 ticks) engages as often as drawing (37 against 41 commitments a game) but to the
    same cells (median 25 tiles, drawn 29) and finishes fewer games (6). Drawing above a floor of 15% keeps
    the drawn rate and variety without the 5% draws that threw the human game (all 19 low draws in it were
    under 14%): 8-9 wins, the gap as drawn or better. Play's decode is `floor`; `draw` alone stays the
    league's training mode.
  - **The hunt:** without it the likeliest decode never finishes a game (0 of 24; v3 4 won of 16) and the
    drawn decodes finish about three fewer: the engage choice doesn't yet go for the enemy's buildings on
    its own. The hunt stays on in play until it does; it is still the scripted attack that lost the human
    game's fights, so it is the next thing to learn (an engage toward remembered buildings once no army is
    seen) rather than keep.
  - **mass** (every one-off decision once its summed odds reach one, as expand_mass) is the one consistent
    gain in humanlikeness: the Terran gap 0.32-0.34 against 0.38-0.42 without it under every decode, mostly
    at 11-20 min; headless the early tech is unchanged (Refinery 4.6, Academy 5.3 min either way) and the late
    tech completes (a Starport in 23 of 24 games against 17, a Science Facility in 22 against 11, the Factory
    7.8 against 8.2 min). The human game's Academy at 7:39 was the rush posture's aftermath, not the decoder.
  - **Recommended for play:** `v029+commit+draw+floor+mass` (against Gary-Z won 9 lost 0 of 24, against v3 won
    10 lost 1 of 16, gap 0.33). Not yet a manifest of its own.
  - **Round e2 (`eval/pairs_read.py`): paired branches on the commitment layer, 241 training pairs, 70 of 70
    replay checks identical.** The commitment input didn't make the branched decision hold: the drawn layer
    sends 8.4 decisions a 90 s window, the forced engage is undone by a move in 200 of 236 pairs (median 17
    s), the forced move by an engage in 219 of 236 (14 s), and the arms differ by +0.01 +- 0.39 (sd 6.1; an
    arm's own 7.7), as e1. Single-decision army RL stays off until a commitment is held for a minimum span in
    the training arms, or the unit of RL is the whole window's policy.
  - **Still open from the game:** SCVs in the attacks (the records show transfers and turret builders, not
    yet why SCVs reached the user's base: a per-unit order trail is the next record); the model's own turrets
    still fail to start at some spots headless (3 of 16: the builder stops short); where the first marines
    stand against six zerglings (1 against 6 by the bunker).
- **Gary-Z, the morning after (2026-10-18, runs/league/g1-g4, each 24 games on seeds 5001+ against
  `v029+commit+draw+floor+mass`, 25 min; the baseline is f_floor_mass on the same seeds):** Gary-Z is what
  keeps the league one-sided (one win in about 240 games), so the Terran's fixes went to its side.
  | Gary-Z variant | Gary-T won / time | gap Z (all) | army 8/10/12 min | SCVs by mutas | attack min | T buildings lost |
  |---|---|---|---|---|---|---|
  | baseline | 9 / 15 | 0.30 | 10/14/12 | 1.9 | 0.3 | 0.6 |
  | + mass, floor, records (g1) | 13 / 11 | 0.32 | 8/11/15 | 2.0 | 0.2 | 0.4 |
  | + hatchery money kept while picking (g2) | 20 / 4 | 0.41 | | | | reverted |
  | + the new raid (g3) | 14 / 10 | 0.31 | 8/10/8 | 5.4 | 0.5 | 1.0 |
  | + money kept 90 s, oldest hatchery job (g4) | 18 / 6 | 0.36 | | | | reverted |
  | + every cluster joins the biggest; retreat at 1.5:1 away from home (g5) | 13 / 10, **lost 1** | 0.30 | 12/10/8 (15 min 22) | 6.8 | 0.6 | 0.4 |
  | + the main body sweeps packets it outweighs; hatcheries at 0.5 summed odds (g6) | 9 / 15 | 0.31 | | | | |
  | g6 with Gary-Z on commitments (g7) | 9 / 14, **lost 1** | 0.34 | | | | |
  | + the press: far ahead, the nearest Terran building, CCs first (g8) | 8 / 15, **lost 1** | 0.31 | | | | |
  | g8 at 30 minutes (g9; 17 of 24 games ran with the flock saving, edited mid-round) | 13 / 10, **lost 1** | 0.33 | | | | |
  | + larvae and minerals saved while the Spire morphs (g10) | 10 / 13, **lost 1** | 0.33 | | | | now an option |
  | + the alarm on the Terran fighters seen (g11) | 13 / 11 | 0.31 | | | | |
  | + the alarm on fighters away from the Terran's bases only (g12) | 10 / 14 | **0.29** | | | | |
  | + hatcheries rally to the main while the front is besieged (g13) | 8 / 15, **lost 1** (Python 5 / 3) | **0.29** | | | | |
  | + the macro sees the pros' mean history, not its own (g14) | 12 / 9, **lost 3** | 0.37 | | | | |
  | half its own history, half the pros' (g15) | 11 / 12, **lost 1** | 0.35 | | | | |
  | the pros' history of its own build style (g16) | 6 / 15, **lost 3** (Python 4 / 2 / 2) | 0.42 | | | | |
  | that history fading to its own over 12 minutes (g17, the default) | 8 / 15, **lost 1** (Python 3 / 4 / 1) | 0.33 | | | | |
  | pros (60 games) | | 0 | 18/26/32 | 9.0 | 1.4 | 6.1 |
  - **Its own records:** gary/agent/sightings.py serves both sides now; Gary-Z's act loop records what it saw and
    each fighter it lost, so `eval/why.py --side Z` answers its why-questions. Drones aren't counted: a drone
    "dies" to the tracker when it morphs or enters an extractor (182 false deaths in one game).
  - **Summed odds (GARY_Z_MASS) and a floor on its draws (GARY_Z_FLOOR):** the Terran's mass and floor on the Zerg
    side. Mass fired 2.0 times a game, mostly a Hydralisk Den and a Queen's Nest at 9-11 min; the floor stopped
    draws like "two zerglings to (84,36) at 0.3%". Neither moved the results.
  - **The hatchery gap is execution, not odds, and not money either.** Pros have 4 hatcheries at 8:00 and 5 at
    12:00, Gary-Z 3 and 4 with every larva used (capped 0%, pros 10%): larvae are its cap and the missing
    hatchery its missing army. Expansion and hatchery jobs waited in "pick" for money 30-120 s (42, 35, 20 and 8
    of them in g1; a hatchery's 90th-percentile time to stand 7 minutes), and 15 builder drones a game vanished
    on their walks (most in games already lost, with 26 marines in the main). Keeping the job's money while it
    picks lost games both ways (g2, g4): against this Terran, units now beat a hatchery later.
  - **The raid (gary_z.py `_mutas`, v3's left as it was):** v3's flock formed only from mutalisks within 12
    tiles of the gather point, where new ones never go (a flock in 13 of 24 games, 20 raids in all, 286
    mutalisks made), and attack-moved seven at a mineral line until half were dead. Now five anywhere at home
    form it; the line with no turret seen and the fewest marines; the approach along the map's edge to a post
    beyond the minerals; SCVs picked off one at a time; back to the post at 30 hp lost in 2 s or a turret or
    three marines within reach, in again after 6 s, another line after three back-offs; home at 60%. SCVs
    killed 2.0 -> 5.4 a game (pros 9.0), attack minutes 0.2 -> 0.5, Terran buildings 0.4 -> 1.0; the flock still
    loses 3-4 mutalisks a raid to marines in the mineral line it only sees once there.
  - **Joining and retreating (g5):** in g3 Gary-Z lost 118 fighters a game, 58% in the field, half of them with
    two or fewer of its own within 6 tiles and 8 enemy fighters within 8: zerglings into bio in pieces, under
    "move" orders to clusters of a median 11 (30 a game). Now every cluster but the biggest joins it
    (JOIN_BELOW 0.5 -> 1.0), and the Zerg roles retreat a group outweighed 1.5 to 1 away from a hatchery
    (zerg_roles.py, before the model's roles, which retreated 7% of the time). Round g5: Gary-Z's first league
    win of the day (seed 5004, Fighting Spirit), gap 0.30, army at 15 min 22 (17), SCVs by mutalisks 6.8; but
    130 deaths a game (118), the same share in pieces: the units die in transit between its bases and the
    main body, which the join rule sends them across the field to reach. The next piece is where new fighters
    gather (each hatchery rallies to its own mineral line; pros rally every hatchery to one point), so that
    the army forms before it moves, not on the way.
  - **Watching g5 seed 5007 (frames every 30 s from the re-simulation, both armies and Gary-Z's orders):**
    Gary-Z had no army from 6:00 to 7:30 (32 drone decisions and two zergling ones before 6:00, Lair 4:18,
    Spire 5:43) while the Terran had 13-18 supply; lost its first army at home at 9:00 to the Terran's first
    push of 15; then waited at its main while the Terran fed units one by one across the map for ten
    minutes, 8-19 in sight at a time, and fought each packet at its doorstep: 357 fighters lost to 235, the
    Terran at 94 supply to its 65 at 15:00 (42 SCVs to 39 drones, five Barracks against four larva-bound
    hatcheries). Not the composition (16 lurkers by 11:00, a Hive at 10:52, defilers from 15:00) and not the
    spread at home (two thirds of the ground army within 8 tiles of its middle when quiet).
  - **The sweep and the press (g6, g8):** the main body attack-moves onto enemy fighters in sight within 24
    tiles whose supply is under 70% of its own, away from turrets and bunkers (17.8 a game); and once its
    fighter supply is twice the Terran fighters seen in the last minute, at least 20 supply, with nothing within
    12 tiles of a hatchery, it attacks the nearest Terran building it knows of, Command Centers first, then
    production. A hatchery or expansion triggers at 0.5 summed odds (hatcheries by 12:00 beyond the first 3.0,
    was 2.5). Round g6: Gary-T won 9 (13), the trade even (168 Zerg deaths to 159 Terran; 130 to 113), Gary-Z's
    gap at 11-14 min 0.48 (0.61). Round g8 with the press: Gary-T won 8, lost 1, 15 at time; in the time games
    the Zerg army was ahead at the end in 3 of 15 (5 of 15 in g6: 75 to 7, 78 to 11, 42 to 6 without going over),
    and on heartbreak 5002 the press cleared the Terran's SCVs and army by 22:00 and still left 18 buildings at
    25:00. Gary-Z on commitments instead of the plain army model (g7): one win too, the gap worse (0.34).
    Today: 3 Gary-Z wins in 192 league games, none before.
  - **The flock saving (g10) and the alarm (g11, g12):** the Spire stood at 5.8 min with 0-3 larvae free and no
    mutalisk in the next minute (pros flock 7-9 at once). Larvae and minerals saved while it morphs gave 9 larvae,
    668 minerals and 766 gas when it stood and 8 mutalisks in 30 s, and changed no result (g10): off by default
    (`GARY_Z_FLOCK_SAVE=1`). On Python the Terran's push lands at 7:18-9:41 with 10-16 marines into 0-6 army, and
    Gary-Z saw it coming (11-20 fighters in sight by 6-7 min, the overlord posts work) while its macro model kept
    droning at 60-70% odds: pros in that state make zerglings and sunkens, and the pros' data holds few such states.
    The alarm: before 12:00, the Terran fighters seen in a minute outweigh the army by 8 supply: no drones, tech and
    expansions only at 30% odds, a sunken at the natural per 8 supply of threat (3 at most), the larvae to the
    likeliest army unit. Counting every fighter seen it fired falsely (the overlord outside the Terran natural sees
    its home army, which outweighs a Zerg's most of the game: g11, Gary-T won 13, 5 on Fighting Spirit against 1);
    counting those away from the Terran's known Command Centers (g12): Gary-T won 10, none lost, 14 at time, Gary-Z's
    gap 0.29, the day's best, 0.37 at 5-10 min. Python stays 7 of 8 to the Terran in every round of the day.
  - **The siege rally (g13):** on Python the push camps Gary-Z's natural from about 7:00 and every pair of
    zerglings hatched into it (g12 seed 5005: 66 deaths in 6-10 min, 55 at the natural, 58 with two or fewer of
    their own near). Now, with enemy fighters within 14 tiles of the meeting point, every hatchery rallies to the
    main and stragglers gather there, until 20 s after the last was seen. Round g13: Gary-T won 8, lost 1, 15 at
    time; Python 5 Terran wins and 3 at time, the first time all day it wasn't 7 or 8; Gary-Z's gap 0.29, its
    5-7 / 8-10 / 11-14 / 15-20 bands 0.36 / 0.37 / 0.46 / 0.43, the day's best in each.
  - **The decode's feedback loop (g14-g17):** the alarm was a hand-written version of what the macro model should
    know, so why didn't it react? The pro data: with 12+ bio units in sight, pros' next decisions move from 24% to
    17% drones and 8% to 17% zerglings, a mild signal; but pros at 5-9 min decide drones 17-24% of the time
    where Gary-Z's model gave 60-70% with the same drone count. The records' attribution: its drone odds rested on
    "its decisions so far" at +0.36. Its own dice-driven, drone-heavy past told the imitation model it was a
    greedy player, and the model obliged. MacroTracker.history (gary/policy/macro.py) can replace the player's own
    counts with the pros' mean per minute (data/interim/macro/v1/history_mean_<race>.npy; per build style,
    history_mean_<race>_styles.npy: an average over styles told a 3-hatch player it had made a 9-pool player's
    units). With it Gary-Z has 8 army at 6:00 instead of 0 and P(drone) 0.19 at 6-8 min; the rounds: the pros'
    history all game is the most decisive (g16: Gary-T won 6, Gary-Z 3, two on Python, the first ever there) and
    the least pro-like (gap 0.42: the army stands, sits at home and strays like a pro's, but the pros' typical
    past keeps the model droning past what it has, 53 workers at 15-20 min against 35); its own is the most
    pro-like (0.29) with the dead early game. The default is the pros' history of its own style fading to its
    own over 12 minutes (g17: Gary-T won 8, lost 1, gap 0.33, Python 3 / 4 / 1). The same loop exists on the
    Terran side (its history is its own too); untested there.
  - **The critic for games at time, and the Zerg value model:** `eval/league.py` grades every game at time by who
    is ahead at the end (supply used in the last minute, from the re-simulation the gap scores run; a lead of
    1.4x), in the round table and `--regrade` for past rounds: g13 regraded, Zerg ahead 3, Terran ahead 4, even 8
    of 15. `train/value.py --race Z` trains the Zerg value model's win head from the pros' Zerg side (held out
    AUC 0.643; the Terran's 0.64; runs/value/TvZ_Z_*); Gary-Z's own games for the net heads aren't played there
    yet. Both are the critic the plan said grades unfinished games; both sides of the league have one now.
  - **What keeps Gary-Z from winning now:** its army is a quarter of the pros' at 12 minutes with the drones and
    hatcheries nearly the pros' (39 drones at 12:00, pros 33): the larvae go to drones, and what army there is
    bleeds in the field at odds 0.45 with 18% of it present (pros 0.71, 27%). The next levers are the army's
    engagement (clusters joining before they fight, retreating when outweighed) and the expansion jobs'
    execution (which base, the drone's walk), not the decoder.
- **The attack-or-hold round read pair by pair (e1, 24 games, 188 training pairs, every replay check
  identical):** the forced decision (attack in one arm, hold in the other: the one RL trains on) was sent
  in every pair, 7.5 s after the branch (median). But each arm then decides 5.5 times more in its 90 s,
  engaging 37% and 36% of the time alike: the forced attack is reversed by a later hold in 94% of pairs
  (median 26 s), the forced hold in 85% (34 s). The arms' outcomes differ by -0.33 +- 0.43 (sd 5.65; an
  arm's own sd 7.74): no effect to learn from. eval/army_effect.py measured three times the chaos
  because there the whole army's choice held for the window. So the single branched decision isn't what
  decides a window; the cadence is (Gary-T asks every ~15 s, pros order 1-6 a minute). Before RL: the
  attack-or-hold choice held as a commitment until the pros would decide again (the keep class), then
  pairs on the commitment.
- **Commitments (keep / engage / move), learned from the pros:** every 5 s each pro army cluster labeled
  by what the pro did with it next (keep, engage, move), with its commitment (its last order, following
  the group on its way) and that order's age; 4,000 TvZ games (ingest/army_dataset.py v2,
  train/commit.py). Held-out: order vs keep AUC 0.76 (Zerg 0.78), re-decision rate per cluster-minute
  within 0.1-0.3 of the pros' at every minute, and the hysteresis learned (P(engage) already engaging /
  moving / none: 0.20 / 0.11 / 0.04, pros 0.17 / 0.09 / 0.03).
- **In play (c9: Gary-T on commitments; c10: both sides):** Gary-T's army stands like a pro's at 5-7
  minutes (0.33, pros 0.37; c8 0.65) and gives orders closer to their rate, but it isn't home more (8-10
  minutes 0.24, pros 0.63) and its gap score is unchanged (0.36). Gary-Z now attacks (352 engage
  commitments in c10, none before) and does worse: Gary-T won 13 of 24 (8), Gary-Z's drones at 8 minutes
  15 (27.5), its gap score 0.39 (0.30). Its worst game, read from the records: Gary-T's 8 units engaged
  its base at 6:06 while all of Gary-Z's army stood at the far end of the map on a minute-old move
  commitment, and every 5 s the model kept it at 88-92% while its drones went from 13 to 2. In the pro
  data, enemy army next to the player's buildings with the cluster away isn't a trigger (pros re-decide
  as often as anywhere, 0.22 / 0.20; the model matches), because the inputs have nothing for what a pro
  reacts to: losses. The grid shows where the workers are, not that they are dying.
- **Losses as an input (army dataset v3, the commit model's 10th channel):** gary_resim's deaths now carry
  the owner and place, and the army trackers count their own units gone (an SCV in a refinery, a marine
  in a bunker aren't). The pros' labels answer the question first: losing units away from a cluster,
  pros re-decide less, not more (Terran 17% of 5-s ticks against 22% with no losses; Zerg 15% against
  28%), and only ~7% of their orders go toward the losses. The model learns exactly that. So losses
  aren't the trigger: Gary-Z's c10 loss was its whole army far from home, a placement fault, not a
  timing one; Gary-T has the same tell (home 0.24 of 8-10 minutes, pros 0.63).
- **Who steers Gary-T's army away (c10, 8-20 minutes, from the records):** commitments 63% of the time,
  fights, home guard or no army 24%, the scripted hunt 13% (21 of 24 games; 38-65% of the time in four).
- **Year and map as macro inputs (2026-10-19):** the macro model's FeatureSpec takes the game's year and
  its map (the map data's SHA-1, as replays' MapDataHash; a slot for each of the 41 maps with 50+
  training games, else unknown); in play the year is 2026 and MapInfo hashes the loaded map (headless
  games; the live client has no map file: unknown). Retrained TvZ Terran and Zerg on both eras with the
  modern games weighted ten to one; on the modern held-out tenth (~19,800 samples each), against the
  same recipe without the inputs: Terran top-1 50.6% (51.2%), non-routine 43.2% (43.3%), Zerg 57.1%
  (56.2%), non-routine 49.0% (47.6%). The weighting already carried the modern meta; the inputs add a
  point for Zerg, nothing for Terran on next-decision accuracy. Both are the newest models (the
  defaults); the pros' history tables rebuilt for their decision index (train/macro_history.py).
- **The second modern pack (cwal 2026-10-19):** 12,752 new replays (6,100 more were the first pack's,
  byte for byte), August to October 2026, all 1v1 between humans on the 9-map ladder pool, none the
  same game as an earlier file. 13% flagged as bot games (the first pack 20%), leaving 11,048 usable,
  2.3 times the first pack's 4,875, and spread evenly over the six matchups (1,790-1,890 each; the
  first pack leaned ZvZ and was short of PvT). Longer games (median 14.5 minutes, as the 1.16 era's
  14.6; the first pack 10.5) and more players (3,991, the top ten 5% of games; the first 1,593 and 14%).
  Re-simulated (the 11,048 usable): 92.4% clean (the first pack 93.4%), 1.7% failed (mostly the "map
  version 64" maps), 5.9% desynced, the same matchups as before: ZvZ 99%, PvP 98%, PvZ 97%, TvZ 90%,
  PvT 87%, TvT 83% (the SC:R movement difference, docs/DATA_ERAS.md). Modern clean games now 2,150-2,830
  per matchup (both packs), near the ~3,000 where the curve flattens.
- **Where the commitments send the army (held-out pro ticks, army v3):** the commit model's destination
  draw goes home as often as the pros' orders do (move: Terran 26% against 29%, Zerg 17% against 19%;
  engage alike), with the cluster already home 44% (Zerg 30%) when the order comes. So on pro states the
  destinations are right too: Gary's home deficit (0.24 of 8-10 minutes against 0.63) comes from the
  states its games drift into and from the scripted layers (the hunt's 13%, fights), not from the
  model's choice of when or where.
- **The second pack in the datasets and the macro models (2026-10-19 night):** macro, army (v3) and
  fight datasets for all six matchups and the build orders now hold 2,160-2,850 modern games per
  matchup (TvZ 1,401 -> 2,463). Macro models trained for every matchup and race (both eras where the old
  one exists, modern x10, year and map inputs; candidates promoted only if at least as good on the
  modern held-out games): non-routine top-1 TvZ Terran 44.6% (the model before 43.7%), TvZ Zerg 47.4%
  (47.2%), ZvZ Zerg 63.5% (62.2%); first models for TvT Terran 36.4%, PvT Protoss 28.0% and Terran
  31.6%, PvZ Protoss 29.1% and Zerg 53.0%, PvP Protoss 46.6% (modern games only for the Protoss
  matchups). The pros' history tables rebuilt for all nine.
- **c11: the new macro models in play (c10's seeds and setup, the commit models pinned to c10's):**
  Gary-Z drones 24 at 8 minutes (c10 15, pros 25), 28 at 10, 44 at 15; army units 12 / 19 / 33.5 at 8 /
  12 / 15 minutes (5 / 7.5 / 12); alive at 15 minutes in 18 games of 24 (13); its gap score 0.33
  (0.39). Gary-T won 6 (13); at the 20-minute limit 10 games even, 6 Terran ahead, 2 Zerg ahead.
  Gary-Z still wins none outright and banks ~1,000 minerals at 12 minutes on 4 hatcheries (larvae).
  Its first ZvZ commit model: order vs keep AUC 0.80, rates within 0.3 of the pros', hysteresis
  0.26 / 0.12 / 0.06 (pros 0.25 / 0.11 / 0.05).
- **c12 (c11 with the commit models that see losses):** about c11: Gary-T won 7 (6), at the limit 8 even,
  7 Terran ahead, 2 Zerg ahead. No gain from the losses input, as the pro data said.
- **The first ZvZ mirror games (12, the new ZvZ macro and commit models):** they play to the end; 11 of 12
  reach 20 minutes undecided, both sides banking 1,000-5,000 minerals: the larva limit c11 showed
  against Terran, in Gary-Z's shared execution.
- **Gary-Z's banking, read from the records (c11's worst game, 3,800 minerals at 12 minutes):** not larvae
  there (6 free) but its macro making 11 decisions a minute: each Lurker decision held it 30 s and was
  given up, because an overlord over the hydralisks took every click (68 in 30 s, the screen log).
  Gary-Z now picks a unit with nothing of its own on top and another after each miss; an expansion
  whose drone never arrives is given up after one walk. c13 (c11's seeds and setup): alive at 12
  minutes in 23 games (21), at 15 in 21 (18), Zerg ahead at the limit 4 (2), Gary-T won 6 (6),
  minerals at 12 minutes 806 (1,083). The typical game is still larva-bound (2 free at 10-15 minutes).
- **The current ladder maps for headless games (ingest/ladder_maps.py):** every round so far played
  three 1.16 maps nobody plays now. A Remastered replay rewritten in the 1.16 format loads in OpenBW
  with its map (resim/scr_format.py to_legacy), and the original hash rides beside it for the macro
  model's map input: KnockOut 1.4, Octagon SE 2.0, Backrooms 1.1, Attitude SE 2.1, Radeon 1.2, Fighting
  Spirit 1.4, Colorless Fate 1.1, Odyssey-RE 2.0. eval/league.py --maps ladder. L1 is the first round
  on them.
- **L1, the first round on the ladder maps, and the scout:** Gary-T lost all three games on Odyssey-RE
  by never playing past 1:06: there the miners stand stacked (7 of 9 SCVs on one spot), the scout's
  10-pixel box caught several, the scout task was given up and asked for again every 6 frames ahead of
  the macro (the arbiter trace). Now a click picks the scout and a failed pick waits 3 s. L2 (L1 again):
  Gary-T won 10 of 24 (Odyssey 3 of 3), at the limit 9 even, 4 Terran ahead, 1 Zerg ahead.
- **The gap score against modern pros on the ladder maps:** it compared Gary with 1.16-era pros on the
  fixture maps. eval/humanlike.py --pros-era modern (cwal TvZ games on the current maps; league rounds
  on --maps ladder use them). L2 against them: Gary-T 0.30 (against the old pros 0.36), Gary-Z 0.39;
  Gary-Z's 2-4 minutes 0.46, not 0.70: most of its early "gap" was the old pros. Its 8-10 minutes (0.56)
  is now its clearest gap.
- **Model spec v2, one macro model per race (Fable's order: before any self-play training):** the
  matchup is an input (one-hot) besides era and map; train/macro.py --matchup all, judged per matchup
  against each matchup's own model (--compare-separate) on its modern held-out games. Non-routine top-1,
  shared / separate: Terran TvZ 44.8 / 44.6, TvT 37.5 / 36.4, PvT 37.3 / 31.6; Protoss PvT 32.1 /
  28.0, PvZ 31.3 / 29.1, PvP 47.7 / 46.6; Zerg TvZ 47.7 / 47.4, ZvZ 64.0 / 63.5, PvZ 55.2 / 53.0: better
  everywhere, most where a matchup has fewest games. In play behind GARY_MACRO_SHARED (L3, L2's seeds):
  Gary-T won 10 (10), at the limit 6 even, 8 Terran ahead, 0 Zerg ahead (9 / 4 / 1), gap scores 0.31 /
  0.41 (0.30 / 0.39): no clear difference on 24 games; a larger paired comparison decides.
- **Army and commit models for TvT, PvT, PvZ and PvP** (for the one-Gary refactor): commit order vs keep
  AUC 0.76-0.80.
- **The shared macro models are the default (L4, 48 games each, the same seeds and maps):** separate /
  shared: Gary-T won 13 / 12, Gary-Z 1 / 1 (its first wins against a Gary-T that plays), at the limit even
  14 / 20, Terran ahead 12 / 11, Zerg ahead 8 / 4; gap scores against modern pros Gary-T 0.30 / 0.30,
  Gary-Z 0.36 / 0.34 (2-4 minutes 0.48 / 0.41); Gary-Z's army at 12 and 15 minutes 17 and 28 / 23 and
  34.5. Even in results, closer to the pros for Gary-Z, better on held-out games in all nine
  matchup-races, and the layout later training builds on. GARY_MACRO_SHARED=0 plays each matchup's own.
- **What the modern pros show (L2 against them):** Gary-T's biggest tell is the natural bunker (2 at 5-10
  minutes; modern pros 0-1), then fewer refineries after 8 minutes (1, pros 2) and supply blocks at 5-7
  minutes (35% of the time, pros 0). Gary-Z's: its army at home (80% of 8-10 minutes, pros 19%), half the
  pros' drones on gas, no mutalisks by 10:00 in 19 of 48 games (a late Lair: the Spire's summed odds
  reach one at 10-14 minutes), 3 hatcheries to their 4.
- **Without the natural bunker (L5, 48 games each, the human-play default v029+commit+draw+floor+mass
  against it +nonatbunker):** Gary-T won 18 / 21 (lost 0 / 1), its gap score against modern pros 0.29 /
  0.25; Gary-Z ahead at the limit 3 / 6. Closer to the pros and stronger: the recommended version for
  human play is now v029+commit+draw+floor+mass+nonatbunker.
- **A depot ahead of production (L6, option depots, against L5b on the same 48 games):** the macro model
  left Gary-T supply-blocked at 4-8 minutes in 42 of 48 games: pros almost never are, so the model gives the
  depot under its floor once there, and 437 of its 749 decisions while blocked were "nothing it can do"
  (the records). With the scripted builds' rule (a depot while each producer has under 2 supply left):
  30 such decisions in 15 games; its supply cap at 8-10 and 11-14 minutes 76 and 116, the modern pros'
  exactly (68 and 108 before); workers 38 at 8-10 (pros 36, before 34). Gary-T won 21 / 21, lost 2 / 1;
  the overall gap score 0.27 / 0.25 against the same pros, within the noise of 48 games. Kept: the
  recommended version for human play is v029+commit+draw+floor+mass+nonatbunker+depots.
- **Gary-Z's commitment floor off (L7 against L6, 48 games):** Gary-Z drew no keep / engage / move under
  15% odds; a cluster's engage odds are 5.5% a tick (median), so it engaged at 7% of its draws at 8-10
  minutes (pros 12%) and moved 18% (pros 13%). Off: its gap score against modern pros 0.31 (0.33), lower
  in every minute range; army home 64% of 8-10 minutes (72%; pros 19%), in the field 27% (17%; pros
  69%), standing 63% of 5-7 minutes (85%; pros 19%); ahead at the limit in 11 games (3); Gary-T won 18
  (21). The default now.
- **Gary-T's floor (L8 against L7, 48 games):** off, its gap score against modern pros 0.29 either way:
  closer at 5-7 minutes (0.33 against 0.40: its army standing 39% of the time, pros 25%, with the floor
  80%) and further at 8-10 (0.45 against 0.38: home 31%, pros 53%, with the floor 38%); Gary-T won 22
  (18). No clearer humanlikeness, only strength: the floor stays.
- **Human game 4 (2026-10-19, Fighting Spirit 1.3, the user's Zerg overpool against v029+commit+draw+
  floor+mass+nonatbunker+depots; the user won at 18:30).** "Much better than last time, more attentive,
  fewer mistakes": the early zergling harass held, turrets well placed and repaired quickly, marines
  stimmed to chase mutalisks, the trades in its favor; a deliberate timing attack just before the
  mutalisks. What still read as a bot, the user's list:
  - the attack carried out as an attack-move from home: no medics, into sunkens, no regroup in front of
    the natural, no retreat when hit, not called off when outnumbered; plans that don't adapt;
  - no micro of single units in a group (APM after 5:00: 15% camera clicks, 24% selection boxes, 11% SCVs
    picked one by one; few orders to units, none per unit);
  - workers: idle SCVs all over its bases, mining SCVs walked to stand idle in the main, workers moved
    main -> natural when mutalisks hit the natural (8 at 6:38, 8 more by 11:14, 11 back by 12:57), SCVs
    pulled into fights (3 pulls at 7:47-7:53);
  - turrets overbuilt (16) at the army's cost; mutalisks hiding behind the natural's cliff never spotted
    (no scan or floating building for vision there); one Comsat, no energy for the lurker hold-position
    trick at 14:40 (it walked into lurkers it saw burrow); no Science Vessels;
  - late game: no expansion past the natural, no hunting the Zerg's expansions, no tech;
  - building placement: buildings spread out, no packed depots: by late game no room to build or to move.
  Also: the start must focus the human's client before the countdown ends (auto_game.py --start
  --focus-after PID).
- **Workers off their work (L9 against L6, 48 games, 2026-10-19).** A new humanlike feature,
  `workers_off`: the share of workers neither mining, building nor repairing while no enemy fighter is
  within 8 tiles (walking, standing, following or attacking all count; idle alone had read 9% and missed
  most of it), and `workers_off_3`, the share of minutes with 3 or more such workers. Three causes, found
  from the records and the replays:
  - a mining task whose minerals were off screen right-clicked them on the minimap: a move, and the
    workers stood idle by the field (41 of 188 mining tasks in human game 4); transfers did the same;
  - a selection box that caught miners standing stacked at the field was refused and retried (39);
  - a right-click on a field's middle hit an SCV standing there and became a follow order (a quarter of
    the off time in a test game).
  Now the camera goes to the base first and the field is right-clicked on its far side from the town hall
  (gary/agent/executor.py `_mine_gather`, `field_click`), a box with miners in it is accepted, and a base
  stays off-limits 60 s after zerg fighters were seen there (20 s let mutalisks that hid and came back
  draw the main's workers under them). Against modern pros (their workers_off 7% at 8-10 minutes, 9% at
  11-14, 14% at 15-20): Gary-T 18% / 23% / 30% before, 9% / 11% / 13% after; minutes with 3+ off at 8-10,
  100% before, 60% after (pros 43%). Gary-T won 30 (21), lost none (2); gap score 0.27 (0.29).
- **The one-Gary refactor, Phase 0 (2026-10-19): the race object.** Gary takes a race; the agent reads
  its race's facts through `g.race` (gary/race.py over gary/terran.py, gary/zerg.py and the new
  gary/protoss.py, all three checked against the game's unit data), its matchup and enemy from the
  game's players, and every model through one lookup by matchup and race. No behavior change:
  tests/test_parity.py, three games' logs hashed before and after, byte-identical.
- **The one-Gary refactor, Phase 1 (2026-10-20): the executor as a race plug.** The shared Executor with
  a Terran and a Zerg executor plugged in; the macro asks the executor what a decision means; Gary-Z's
  decision rules as macro options; the manifest gz1 is the one Gary playing Zerg (no army or fights of
  its own yet: Phase 2). Its openings against Gary-Z's in 32 ZvZ mirror games of 4 minutes
  (eval/zerg_opening.py): drones 12 / 12, the Pool 1:35 / 1:54, the Extractor 1:17 / 1:24, larvae and
  mining alike; the second hatchery later (by 4:00 in 14 games / 21) and supply blocks a little longer
  (36 s / 26). Terran games still byte-identical (tests/test_parity.py).
- **The one-Gary refactor, Phase 2 (2026-10-20): Gary-Z's army, posture and fights as shared providers.**
  The manifest gz1 is the shared agent playing Zerg in full: the alarm as a posture, Gary-Z's posts,
  raid, join, sweep and press as army options, its fight roles and lurkers as a fight provider, its
  turns as an arbiter option; portrait clicks in the selection panel (a box, then one type kept, or an
  overlord taken out). Against the default Gary-T, 48 games on the ladder maps (L9, Gary-Z's, in
  brackets): Gary-T won 25 (30), the Zerg ahead at the limit in 7 (5), alive at 15 minutes in 36 (25),
  gap score to modern pros 0.28 (0.33). On the way: the launcher had given gz1 b_rank hands (three
  rounds lost to it); a parity diff on the games Gary-Z led found what was missing.
- **The one-Gary refactor, Phase 3 (2026-10-20): one launcher, the old stack deleted.** eval/match.py plays
  any two manifests (the league, mirrors, tests and the tools that step a game through it), playing the
  same games byte for byte as the old launcher did; gary/play.py plays the local player's race (--terran,
  --zerg). gary/bots and the tools built on its scripted Zergs (vs_rush, walls_bench, block_drill,
  lurker_games, army_effect, garyz_accept, mirror, zerg_opening) are deleted; the tools that stepped
  games against them play gz1. The refactor is done: one Gary, a race a plug.
- **Every matchup that can play is tested (2026-10-20).** tests/test_matchups.py: TvZ, ZvZ and TvT play, the
  Protoss ones skip (no executor yet); TvT played for the first time, the Terran manifest's TvZ-only parts
  (early-pool posture, Zerg answers, the TvZ role model) switched off against a non-Zerg by its `vs` section.
- **Zerg's economy (2026-10-20).** By 5:00 gz1 had mined 2,492 minerals to modern pro Zergs' 3,232 (ZvT), with
  13 drones at 4:00 to their 16; its sunkens stand at the natural (111 of 112). The causes, in order of size:
  the macro took whatever was doable at 5% while the drone waited (a Spawning Pool during the 9/9 supply block,
  the natural at 2:06 to the pros' 1:38), now held (LearnedMacro.hold: a roll waiting for supply or money stays
  the roll); a second overlord ordered as the first hatched; the model's pro history read a minute late
  (all of minute 0 as "nothing decided"); and on Odyssey every new drone followed an overlord parked on the
  rally's mineral field (1,000-1,600 drone-seconds a game), now moved off. After: 2,752 mined, 14 drones at
  4:00 (16 in the version that held larva waits too, but its tech came late). 48 games against the default
  Gary-T (G11 against G9): Gary-T won 19 (24), the Zerg won 5 (0), the Zerg's gap to the pros 0.25 (0.28).
  Natural creep colonies (the user's suggestion after human game 4, option `colonies`) were mixed in G8:
  an option. Both races' workers double up on a field 3-4 times as often as pros', but a chore spreading
  them gained nothing per worker-minute (dropped).
- **One name for the Terran (2026-10-20): gt1.** The play version had grown to
  v029+commit+draw+floor+mass+nonatbunker+depots, each change an option appended once it won, while the league's
  default opponent was still the bare v029 (none of them). gt1 is that string plus lords, folded into one manifest
  (gary/agent/manifests.py), the default of gary/play.py, eval/league.py and the tests; changes are judged as
  gt1+<option> and an adopted one goes into it.
- **Attacks measured, and finishing games (gt1 = gt0.2, 2026-10-20).** eval/attacks.py: a Terran's attacks
  from the replays (3+ fighters by a Zerg building after 20 s with none), Gary's against modern pros'. Against
  gz1 (G13, 48 games; pros 48): army share there 0.50 (0.54), late arrivals per fighter there 0.26 (0.06),
  medics along 1.09 (1.0), into sunkens 38% (28%), lost / killed supply per attack 6.0 / 11.0 (2.5 / 6.0),
  still there at the end of a losing attack 0.12 (0.15). Its 18 unfinished leads: the Zerg down to a base or
  two with no army, the clusters' engages drawn all over the map (overlords count as enemy presence), the hunt
  held off by "no enemy army seen for a minute" while new zerglings appeared, then the whole army at one unseen
  base at a time. Now the hunt also runs at 4x the enemy fighters seen in the last minute, and with no
  building known squads of 8+ search the unseen bases at once: Gary-T won 24 (21), lost 2 (3) of 48. Not
  adopted: Gary-Z's join (won 20, the Zerg ahead at 20:00 in 8 to 2), press (won 22, the Zerg ahead in 7),
  press at 4x (22 won, 19 led: even), the hunt at 4x alone (23 won, 13 led).
- **Rounds to 30 minutes (2026-10-20).** Half of every 48-game round had ended at the 20:00 limit, graded by
  who was ahead, and nothing after 20:00 was measured. The league, match, humanlike and attack measures run
  30 minutes now (the gap score with a 21-30 bucket; 20% of modern TvZ pro games pass 20 minutes, 2% pass
  30). The new baseline, gt1 (gt0.3) against gz1, round B30: Gary-T won 34, the Zerg 4, 10 at the limit
  (Gary-T ahead 5, the Zerg 2, even 3); the same seeds at 20 minutes: 24, 2 and 22. Gap at 21-30 minutes:
  Gary-T 0.39, the Zerg 0.46 (its worst bucket). Still at 10-12 minutes: the fight, plan and value models'
  training data (to rebuild on whole games).
- **Fight roles from whole games (2026-10-20).** The role models that steer each fighter (fire, close in, pull
  back, retreat, reposition) were trained on the pros' units in the first 20 minutes of 600 games on the three
  1.16 maps (ingest/response_dataset.py). Now 30 minutes, 800 games per race, half old and half modern ladder
  games (`--era both`; Terran 3.5M labeled units, Zerg 2.8M), the same training (`train.roles --decisions
  --move`); a manifest picks its model by its data (`roles_data`, option `roles30` for either race). Against
  B30 (48 games, 30 minutes): gz1 with it, the Zerg won or led at 30:00 in 9 (6) and its gap at 21-30 minutes
  0.40 (0.46): in gz1. gt1 with it won 33 (34), the Zerg led at 30:00 in 6 (2), Gary-T's gap at 21-30 minutes
  0.45 (0.39) from one round with no spread: open, not rejected. The new model imitates the pros better offline
  (0.754 to 0.728) and the old one never saw a fight past 20 minutes or a modern map; Gary-T's fight options
  were tuned around the old one. Next: 96 paired games with the gap per 5-minute window and its spread
  (eval/gap_windows.py); if the late gap holds, re-tune the fight options to the new model, then the data
  ablation (old maps to 30 minutes against modern only). Done: over 96 paired games (B30 + B30b against R30T + R30Tb) the
  Terran's gap is within noise in every window (20-25 minutes -0.001, 25-30 +0.014, 90% intervals across
  zero); won 54 (57), lost 9 (7). In gt1 (gt0.4); R30T + R30Tb are its 96-game baseline. Also measured: two
  thirds of Gary-T's late arrivals at its attacks were units that existed when the attack began (other clusters,
  stragglers), a third new production (the pros' 37%): the trickle is the army not gathering first.
- **Gather before engaging (option `gather`, 2026-10-20; a stop-gap, AGENTS.md).** A commit engage with a quarter of
  the army elsewhere first brings the army to its own middle (12+ tiles from the target), then attacks at 75%
  there or after 20 s; it never vetoes the engage (a first version called it off with enemies at home: the
  user: moving out is often what ends a mutalisk harass). 96 paired games against gt1 (R40a + R30Tb against
  G40a + G40b): the gap at 10-15 minutes 0.352 (0.398, the interval below zero), lost 6 (9), but won 47 (54) and
  16 even at 30:00 (10); late arrivals at attacks 0.22 (0.26; pros 0.06), killed per attack 9.0 (7.5). Not
  adopted: the trickle mostly comes from attacks it doesn't cover (engages with under a quarter elsewhere, the
  hunt, launches on the timeout).
- **What the commit model sees, and a shared draw (2026-10-20).** It already sees the rest of the army: grid channel 0
  is the whole army's supply per cell, channel 8 the cluster asked, its supply and the army's in the global
  inputs, the dilated convolutions reach the whole map; only the other clusters' commitments are missing. A
  decoder giving every cluster the same random number per 5-second tick (each still drawn from its own odds),
  so that like clusters engage together: 96 paired games against gt1, won 44 (54), lost 14 (9), the gap
  unchanged in every window, late arrivals at attacks 0.25 (0.26). Deleted. Neither missing inputs nor
  independent draws explain the trickle; next: which decision sends the late arrivals.
- **What sends the late arrivals (2026-10-21).** The motor now records each army order's units and origin; an
  instrumented replay of R40a (D40a, the same games) traced every late arrival at Gary-T's attacks to its last
  army order: the hunt 38%, no army order in 2 minutes (fight-layer moves, the rally) 25%, an order elsewhere
  19%, the commit model's engage there 16%. A hunt that orders the main body and sends the rest to it first:
  96 paired games, won 46 (54), lost 10 (9), late arrivals 0.26 (0.26: the joiners still came late, now as
  "hunt join" 16%). Deleted. Three fixes aimed at the trickle (gather, a shared draw, the hunt's body) left it
  at 0.22-0.26 (pros 0.06) and none won more games: the trickle is how Gary-T's army spreads over the map
  (production, the hunt, the fight layer), not one rule to correct.
- **Human game 4's item 2 (2026-10-21): SCV pulls and the "AFK" early zerglings.** The pulls at 7:47-7:53 were the
  pull rule answering 5-6 zerglings at the natural with 1-2 marines left (the army lost at 6:20 into sunkens): 7 SCVs
  killed them all for 2. Against gz1 Gary-T answers harassment faster than pros (7 s, 11.7) and meets more of it;
  what is off is the lone unit: alone and outnumbered, it attacks 75-78% of the time (pros 42-44%) and backs
  away 0-2% (13-19%), in human game 4 and in 96 games against gz1 (eval/humanlike.py lone_attack / lone_away).
  In contact the hand rules decide (RoleAhead: the roles model only before contact). Option lone gives such
  units to the roles model: 96 paired games, won 57 (54), lost 8 (9), the gap within noise, its retreat orders
  doubled (401 to 184 in 48 games) but lone_away 0.02 (0.00): the model rarely chooses to back a unit off
  (retreat 0.4% of its decisions). In gt1 (gt0.5); the model's calibration is self-play's to fix.
- **The commit model with the other clusters' commitments (2026-10-21).** train/commit.py --others: four inputs per
  cluster sample, from the clusters sampled at the same tick (their supply committed to engage and to move, the
  nearest one's distance and whether it engages; gary/policy/army.py others_inputs). On the same 438,440 held-out
  pro ticks: the deployed model (10-17) order-vs-keep AUC 0.760, engage-vs-move 0.771, cell in the top 5 0.372;
  the same recipe retrained on today's data (16,496 player-games, both eras) 0.779 / 0.791 / 0.385; with the
  other clusters' commitments 0.779 / 0.791 / 0.383: nothing gained, not played. The retrain itself (runs/commit_exp/
  T_A, pinned with GARY_TCOMMIT_MODEL), 96 paired games against gt1: won 57 (57), lost 11 (8), the gap unchanged,
  fewer attacks (4.8 a game, 5.8), late arrivals 0.27 (0.24): better imitation per cluster, no better play. Not
  adopted: the army's coordination is past what per-cluster imitation teaches.
- **Attention in fights, and control groups (2026-10-21).** Where commands go during fights (first 10 minutes,
  the same measure for both: replays re-simulated for fight moments and unit commands, cmdcache for production):
  pro Terrans put 160 commands a fight-minute into the fight (67% of their commands then), Gary-T 45 (40%); pro
  Zergs 238 (77%), Gary-Z 16 (26%); macro during fights is at the pros' rate. Fight moments a command reached
  within 2 s: pros 71% / 67%, Gary-T 61%, Gary-Z 27%; army units reached: pros 60% / 58%, Gary-T 33%, Gary-Z 14%.
  The arbiter isn't starving the fight: Gary-T's hands sat free 44% of its fight moments. Imitating only attended
  pro units (ingest/response_dataset.py attended, train/roles.py --attended --budget) gave models no better on
  attended validation labels: the labels were not the bottleneck. Pros' army control groups: keys 1-3, assigned
  6-10 times a minute, almost never added to, recalled 41-71 a minute. Control groups in the motor (assign after a
  box of a cluster, recall for the orders after, a role's order to a group most of which got it): 96 paired games,
  won 47 (57), lost 14 (8), selections per order 1.56 (1.54), recalls 19% (19%): groups formed and seldom
  recalled, because three quarters of Gary-T's fight orders go to 1-4 units whose role just changed. Reverted. The
  gap is in how the roles layer orders (small groups, on role changes; pros re-order whole groups many times a
  minute): the learned layer's, for RL with the budget given.
- **Control groups as a slot, the pros' hotkeys, and re-issued orders (2026-10-21).** gary/agent/grouping.py: grouping
  is a provider slot (which units on which key, asked when units arrive or clusters merge or split for good); the
  scripted default, "clusters", and the motor's mechanics (assign, add; an order to exactly a key's members is one
  key and one click; no pooling), off by default. ingest/hotkey_dataset.py, 200 modern TvZ games a race, after 5:00:
  pro Terrans use 4 army keys, assign 6.0 a minute, add 0, recall 62, group 5 units, mostly by type (marines 20%,
  vultures 15%, vessels 11%, medics 7%, tanks 6%); pro Zergs 3 keys, assign 9.6, add 0, recall 41, group 9 units
  (mutalisks with an overlord 21%, zerglings 8%, lurkers 7%); selections per order 1.65 and 1.32. Re-issues: of the
  pros' attended fight commands (first 10 minutes, 150 games) 49% (Terran) and 72% (Zerg) re-issue the same order to
  the same units with the target moved (a median 1.2-1.3 tiles), 75-87% of them right-clicks on the ground. A skill
  keeping standing orders current (option refresh), on the 239 home defenses (8 draws; gt1 net -52, 22 orders a
  scenario): attack-moves re-aimed at the enemy nearest the group -67 (30 orders); along the role model's predicted
  move -66 (paired -12.9, 90% -22 to -3.6); moves only (retreat, pull back, reposition along the model's move) -55
  (paired -3.3, -7.5 to +0.7; 23 orders). Kept as the move-only option, the re-order mechanism for the roles RL.
- **A suite that sees re-orders: scenarios by state (2026-10-21).** eval/scenario_kinds.py (eval/scenarios.py --suite
  kinds): Terran fight snapshots from 4:00 of held-out modern TvZ games classified as mixed (a big fight, 2+ fighter
  types each side), attack (nearer a Zerg town hall), outnumbered (theirs 1.6x ours or more) and harass (from 6:00,
  Zerg fighters by the Terran's buildings, its army weaker there), screened as before (the pro's control worth 100+
  over doing nothing), away from home kept: 79 scenarios from 36 games (22 mixed, 19 attacks, 20 outnumbered,
  18 harassment; a median 9:07 in). 45 s each, 8 draws; net: pro +517, nothing -134, gt1 +105 (attacks +282,
  outnumbered +163, mixed +59, harassment -91; 34 orders a scenario). Paired (90% bootstrap over scenarios):
  gt1+refresh -5 (-27 to +16; mixed -45, -89 to -1): the move-only refresh doesn't help here either. The role
  model imitated from attended pro units with the order-rate input, told Gary's own rate (option att): +35 (-5 to
  +77); att+refresh against att -1 (-32 to +32). att+refresh (+141) is the RL's start: the re-order path is in
  it, whether to use it is the policy's to learn.
- **Control groups by type (2026-10-21).** Round GR40a (gt1+grouping against gz1+grouping, the clusters provider, 48
  games against L40a): Gary-T won 5 and lost 11 (L40a: 34 and 0), the gap +0.107 further from the pros (+0.074 to
  +0.143), 15-20 and 25-30 minutes most; both sides grouped, so which side it served is not known. Its keys, against
  the pros' (ingest/hotkey_dataset.py): T 1 key, assigns 1.9 a minute, adds 3.8, recalls 0.1 (pros 4 keys, 6, 0,
  62); Z 3 keys, recalls 6.8 (pros 41): an order's units were almost never exactly a key's. The default provider is
  now "types" (a unit type of a cluster on a key, re-assigned, not added to; a box narrowed to the type by its
  portrait) and the motor recalls a key whenever all its members get an order, key by key, the rest selected as
  before. In a 14-minute smoke game: T assigns 8.7 a minute, adds 0, recalls 42. Gary-T keeps 3 army keys (4-9
  are its buildings', 0 the scout's), the pros 4. To judge side by side, each side grouping alone. The hotkey
  statistics stay their own report (ingest/hotkey_dataset.py --report --gary), not in the humanlike gap:
  that measures decisions, and click habits would dominate it.
- **Grouping by type, each side alone (2026-10-22, 48 games each on L40a's seeds).** Gary-T grouping (GT40a,
  4 army keys): Gary-T won 23 and lost 8 (L40a 34 and 0), the gap +0.007 (-0.030 to +0.045), 15-20 and 25-30
  minutes further (+0.072, +0.059). Gary-Z grouping (GZ40a): Gary-T won 29 and lost 4, Gary-Z's gap -0.073, its
  15-20 minutes nearer (-0.076, -0.126 to -0.013). GR40a's collapse (both grouping) was the two at once. Not in
  gt1; for gz1 a second round (GZ40b, seeds 4010-4015 against L40b) decides on 96 paired games; Gary-T's losses
  are read in the records first (recalls overriding the roles, or units pulled off posts and bunkers). The fourth
  army key goes with Terran grouping.
- **What Gary-T's grouping losses were (2026-10-22, GT40a against L40a seed for seed):** the mechanics' cost, not the
  by-type default. The Terran's actions 5:00-14:00 rose from 198 to 244 a minute: camera 56.5 -> 66.0, drag boxes
  41.0 -> 51.8, portrait clicks 8.3 and assigns about 13 (each re-assign a task of its own: camera, box, portrait,
  Ctrl+key), for army recalls 1.5 -> 5.7; production orders 13.9 -> 13.4 and production keys' recalls unchanged
  (the keys' new layout wasn't it). The bank was higher from 6:00 (minerals 309 against 256; 1,525 against 1,154
  at 14:00), the army smaller from 14:00; in the 8 losses behind by 10:00 (army 15 against 23, workers 30 against
  38). A recall overriding the roles can't happen by construction (a key is recalled only when all its members get
  the order). The pros' assign costs one key, their units already selected for an order: the fix is assigning
  then, a dedicated selection only for a key long out of date.
- **Zerg grouping on 96 games (GZ40a + GZ40b against L40a + L40b):** Gary-Z's gap -0.054 (-0.089 to +0.034), Gary-T
  won 49 and lost 10 (57 and 8): not adopted; with cheaper assigns, both sides again.
- **How long commitments stand (2026-10-22; army dataset v3, 1,500 modern TvZ player-games a race).** The pros'
  reversal chance per 5 s tick falls with the commitment's age: Terran engages 10.5% at 0-5 s, 5.6% at 40-60 s
  (a quarter reversed by 20 s, half by 55 s, three quarters by 115 s); Terran moves 16.3% to 4.9% (10, 35, 110 s);
  Zerg engages 14.8% to 4.8% (15, 40, 120 s); Zerg moves 16.3% to 3.8% (10, 50, >120 s). Gary's own (L40a's
  records, per commit decision; 11 a minute for Terran, 6 for Zerg): Terran engages 8.5% at 0-10 s to 0.4% past
  60 s, moves 18.6% to 2.6%; Zerg engages 18.8% to 9.0%, moves 13.6% to 4.5%: the pros' falling shape, Gary-T
  holding engages longer and Gary-Z reversing them more. So e1 and e2's fast reversals (85-94% of forced arms
  undone within 14-34 s) were the arms being forced against the model, not the model's own hysteresis: the lock
  belongs on the training arms (a forced choice reversed at the pros' hazard, not the model's), the deployed
  policy needing little change.
- **The again decision (2026-10-22).** ingest/reissue_labels.py: in the attended response data (779 of 800 games
  read) 20.5% of labeled units get a command in the next half second; a keep with one is "again" (20.8% of the
  attended labels; keep 45.8%), its target a median 7 tiles from the unit. train/roles.py --again (runs/roles/
  20261022-021940): again recall 0.20 and precision 0.36, the offset head's error 4.9 tiles against 6.8 for the
  unit's own spot. Pipe check (10 held-out scenarios x 4, refresh, model in contact, batch): commands a minute
  79.6 at the start (63.7 without again), 86.0 with again pushed +2 (reach 71% -> 72%, net -122 -> -8), 76.0 with
  the moves pushed (reach 73%); with grouping the same (78.8 -> 86.0, 71% -> 73%). Orders decided a turn 2.14
  (pushed 2.65, 0.93 before again), but 113-132 queued orders dropped stale in 10 scenarios with the APM bucket
  full: the hands' time per order (cursor, camera, boxes) is the cap now. On the full suite the again start nets
  +63 (paired -38, -101 to +20, against the batch start without again; -85, -185 to +15, against RoleAhead's
  +141): more orders, not yet better ones.
- **What an order costs the hands, and the minimap (2026-10-22).** The pros, 300 modern TvZ games (fight dataset
  v3; replays don't say what was clicked on the minimap, so proxies): 92% of their in-fight point orders target
  within a screen of the units ordered (median 5.7 tiles away), and of orders within 8 frames of each other 1.3%
  are a screen apart: the fight stays on their screen, the minimap a small share. Their fight orders are small:
  Terran one unit 57%, 2-3 units 16%, 4+ 27% (Zerg 35%, 14%, 51%). Gary (10 held-out scenarios, the again model,
  several orders a turn): a role order takes the hands a median 6 frames (quartiles 4-12); per fight order 0.97
  drag boxes, 0.76 screen orders, 0.24 minimap orders (the motor gives them when the target is off screen), 0.67
  camera moves: camera, box around one or two units, order, over and over, the camera taken home by the macro and
  brought back group by group. Cheaper selection: a key set when an order's selection fits a planned group (one
  keypress), its own selection task only after 20 s out of date, a recall before any camera move, a turn's
  queued orders on screen first: camera moves 0.56 an order (0.61 with grouping), assigns 0.02, recalls no more
  in fights (0.16-0.24 an order, the production keys mostly): Gary's orders go to role groups of single units,
  seldom a whole key; recalls would need decisions per key, a learned layer's. Pipe check with grouping, again
  pushed: commands a minute 82.6 -> 89.4, reach 70% -> 72%, net -72 -> +68.
- **Grouping on 96 games again, with the cheaper keys (2026-10-22; rounds GT40c+d, GZ40c+d against L40a+b).**
  Gary-T grouping: won 45 and lost 17 (57 and 8), its gap +0.015 (-0.013 to +0.042), 10-15 minutes further. Not the
  key layout: on keys 1-3 with the buildings' keys as before (GT3a against L40a and GT40c, 48 games) it won 28 and
  lost 6 (27 and 7 with four keys; 34 and 0 without). Its cost is 25 actions a minute (army recalls 7.3 against 1.5,
  assigns 4.3) with macro decisions and production about the same; at 10:00 more workers (40 against 38) and less
  army (24 against 26, the Zerg's 14 against 11): where it loses is the next question, the fights' and army orders'.
  Gary-Z grouping: Gary-T won 48 and lost 13, Gary-Z's gap -0.046 (-0.082 to +0.028), 15-20 minutes nearer
  (-0.073, -0.102 to -0.017): with the first 96 (49 and 10), into gz1 (gz0.2).
- **Control groups in the role model (2026-10-22).** ingest/key_labels.py: 71% of the pros' labeled fighters are
  on a key at the moment (800 games). eval/key_coherence.py, held-out pro fights: key-mates take the same decision
  80.4% of the time (shuffled within the snapshot 68.2%), and a new decision is shared with a key-mate 73.0%
  (58.9%). The model's decisions drawn unit by unit: 30% and 25%, the same with the key as an input (train/roles.py
  --keys: no gain, shown or hidden). Drawn with one shared random number per key (option together): 77-78% and
  75-76%, matching the pros' decisions as often (32%). Pipe check with grouping and together, again pushed:
  commands a minute 76.5 -> 80.4, reach 67% -> 72% (with independent draws 70% -> 72%), recalls 0.24 a fight
  order (0.16): role groups still split keys (a fire group leaves out key-mates already attacking). The suite:
  the in-contact start with grouping +107, with together +110 (+32, -20 to +83, over +93), against RoleAhead's +141.
- **gt1dev (2026-10-22):** gt1+att+refresh+incontact+batch+grouping+together, the configuration learning is trained
  and judged in (AGENTS.md); gt1 stays what plays until gt1dev beats it in 96 paired games.
- **Why Gary-T's grouping lost (2026-10-22): a key's members taken from the wrong place.** Its attacks were
  unchanged (eval/attacks.py: the share of the army there 0.52-0.54 against 0.46, late arrivals 0.25 alike, trades
  73-75 / 78-83 supply a game against 75 / 83); its fighters died more, 82-85 a game by 16:00 against 74, close-in
  deaths 15 against 9.9 (the records' deaths). The motor took a key's members from the selection it saw before
  pressing Ctrl+key (a moment old) while the interface records what the key got when the press landed; where they
  differed, a recall gave its order to units it wasn't meant for. Read from the interface (b3025c0; that commit's
  message says the parity hashes changed: they didn't, the parity games are 8 minutes, too short for the keys),
  and no key's own selection during a fight: against gz0.2, 48 games (B50a, GT50a), Gary-T with grouping won 30 and
  lost 7 (29 and 5 without), its fighters dead 75.8 a game against 85.6, the gap -0.010 (-0.038 to +0.020); the
  Zerg's games unchanged (B50a played as GZ40c). The second 48 (B50b, GT50b) decides it.
- **Whole keys ordered, and the learned grouping provider (2026-10-22).** Option bykey (a key whose deciding
  members agree gets one order, 75% of it in the fight enough): of 599 keys in fights over 376 turns, 35% had
  members outside the fight, 27% were split, 19% all kept; keys ordered whole 48 -> 53, recalls 0.32 -> 0.43 a fight
  order, the pipe check's reach 70% -> 71%: diminishing. The pros' groups (after 5:00): Terran 3 / 5 / 9 units
  (quartiles), one type 74%; Zerg 5 / 9 / 12, one type 36%. Of the pairs of a pro's fighters 23.5% share a key; "the
  same type" names them with precision 41% and recall 92% (within 6 tiles 46% and 83%): the pros split a type over
  keys. The grouping model (train/groups.py; gary/policy/grouping_model.py: per-unit embeddings, a pair's chance on
  one key), held out, partitioned into up to 4 keys: precision 0.529, recall 0.779 (F1 0.630) against the type
  rule's 0.530 and 0.706 (0.607). As the provider (option grouplearned): groups of 5 at assign in a smoke game.
- **The first roles RL run that moved and improved (2026-10-22/23).** From gt1dev with the again model (its pipe
  check: again pushed, commands a minute 76.6 -> 80.5, reach 67% -> 72%; the suite +87): train/roles_rl.py, 60 rounds
  of 32 training scenarios x 8 plays, the KL anchor to the start, Gary's own order rate as the budget input.
  Validation (the training games' 35 scenarios) -209, -218, -214, -207, -177, -152 (round 50, kept), -193.
  - Gate 1, moved off its start: on the held-out suite KL 0.094 (median 0.067); fire 13.7% -> 16.0%, again 20.9% ->
    22.3%, reposition 12.7% -> 10.0%, retreat 2.6% -> 1.6%.
  - Gate 3, the held-out suite (79 scenarios from games held out of training, not the ones that chose the
    checkpoint; they did choose gt1dev's composition): +195 against the start's +87 (paired +105, +44 to +169; attacks
    +179, harassment +82, outnumbered +95, mixed +70), against RoleAhead's +141 +50 (-51 to +151).
  - Gate 4, 96 paired games against gz0.2 (R50a+b, option rl1, against D50a+b, gt1dev): won 54 lost 15 against 39 and
    16; score a game (won 1, ahead at 30:00 0.75, even 0.5, behind 0.25, lost 0) +0.089 +- 0.076 (better in 34, worse
    in 20); the Terran's gap -0.046 (-0.070 to -0.012), fight features -0.035 (-0.056 to +0.002; 0-20 minutes a
    little further, 20-25 nearer), macro -0.053 (-0.098 to -0.002); the Zerg's gap against it -0.094. Against gt1
    (B50a+b): +0.042 +- 0.075 (better in 28, worse in 18), the gap +0.008, fight -0.035 (-0.065 to +0.004), macro
    +0.035 (-0.009 to +0.070): not yet beating gt1; macro the side to watch.
  - Gate 2, attention (eval/attention.py, first 10 minutes; whole games in brackets): commands into the fight a fight
    minute, fight moments attended, army units reached: gt1 31, 63%, 33%; gt1dev's start 78-81, 91-92%, 60% (75-78,
    89-90%, 49%); rl1 75-79, 89-90%, 57-60% (74-75, 88-89%, 48%); pros 105, 70%, 58%. The RL learned better decisions,
    not more orders; the hands work (the model in contact, several orders a turn, again, control groups) is what
    moved attention, reach to the pros' level, and attended now passes the pros' (91% against 70%): a new tell.
  - Adopted into gt1dev (gt0.6dev); gt1 stays what plays.
- **The hands in fights don't explain the macro lean (2026-10-23).** eval/attention.py now splits a player's
  actions during fight moments (into the fight, other units, macro: Train, Build, Morph, Tech, Upgrade), Terran,
  whole games: gt1 (B50a+b) 70-72 actions a fight minute, 41-44% into the fight, 27-30% other units, 28-29% macro;
  gt1dev (R50a+b) 107-108, 69-70%, 13%, 17-18%; pros (100 games) 149, 63%, 23%, 14%. Macro actions a minute in fights
  gt1 20, gt1dev 18-19, pros 21; out of fights 12.7, 12.3, 24 (the pros' counts include repeated train clicks). The
  attended share (moments with a fight command in the last 2 s; gt1dev 89%, pros 67-70%) measures how evenly the
  fight is touched, not how the hands split: gt1dev added actions in fights rather than taking them from
  production, and Gary's macro gap is outside fights. Option attend (the share held at the pros', fight.py), 48
  games against gt1dev's R50a: won 28 lost 6 (31 and 8), attended 77%, commands into the fight 52 a fight minute
  (75), reach 37% (48%), macro in fights 19.9 (18), out of them 12.6 (12.4), the macro gap +0.049 (-0.008 to
  +0.100), the fight gap -0.019: not adopted. The gap table now carries the attention features (fight_attended,
  fight_reached; the modern pros' rows and rounds R50, B50, A50 augmented).
- **Gary-T's macro gap is its build style, and what the standard one exposes (2026-10-23).** The macro features
  furthest from the pros (gt1dev and gt1 alike): Factories 1.0 against 3.5 at 20-30 minutes, machine shops, armories,
  refineries and gas behind, no vultures or goliaths, mass marines; bases and supply behind late (supply 90 against
  119 at 15-20 minutes); never supply-blocked (0-2% against 9-19%). The strategy selector (gary/agent/selector.py)
  played style 4, two-Barracks marines (1.5% of pro Terran games: gas in 10%, no Factory), in all 96 games of R50a+b:
  its table was counted on 2026-10-13 in eval/vs_rush.py's short games against rushes on the 1.16 maps, and the
  ladder maps borrow it. The style rolled by the pros' shares instead (option styleroll: standard bio 82%), 48 games
  each: gt1dev won 26 lost 8 (R50a 31 and 8), the macro gap +0.025 (-0.042 to +0.091); gt1 won 23 lost 13 (B50a 29
  and 5), the macro gap -0.009. Not adopted. On the standard plan Gary mines gas and doesn't spend it (873 banked
  against the pros' 520 at 10-15 minutes, 1,681 against 978 at 15-20), its supply and army fall behind (76 and 30
  against 119 and 60 at 15-20): its marines and medics wait for busy Barracks (0.43 and 0.33 a macro decision) while
  the model almost never adds production (Barracks 0.8% of its odds, no Factory in its top). The rush style hid that
  by taking no gas. (Corrected 2026-10-26: not adopting styleroll on these wins was a mistake; its own findings were
  execution faults to fix, AGENTS.md "Fidelity before wins".) Next for macro: production added when money floats, as the pros do (the model's odds on its own
  banked states), before the style is let go. Also: the first producer's rule after the opening needs a buildable
  one for a Terran too (3c661c8; it set the goal up to 2,955 times a game in lost games).
- **Production idle, and the fill decoder (2026-10-23).** Production buildings at 10-20 minutes (sampled every 10 s,
  completed with nothing in training): gt1 (B50a, 24 games) Barracks 5.0 idle 44%, Factories 0.9 idle 79%, Starports
  1.5 idle 79%, Command Centers 2.0 idle 93%, minerals banked 2,354; pros (30 games) 4.9 idle 47%, 1.8 idle 46%, 1.4
  idle 54%, 2.8 idle 84%, 1,932. The Barracks are the pros'; the Factories and Starports are half as many and mostly
  idle (no tanks, vultures, goliaths, vessels: the high-supply units, the unspent gas). The model's next decision adds
  production as often as the pros' when money floats (10% of Gary's against 6%). Bases: the natural at 5 minutes
  (pros 3), the third at 15 (12), as many games reaching them; workers even to 12 minutes, 41 against 46 at 16. Option
  fill (keep_busy: an idle producer makes the model's likeliest of its own units when its last can't be made), 48
  games each: gt1 won 24 lost 10 (B50a 29 and 5), Factories still idle 78%, the gap +0.007; gt1dev won 22 lost 4
  (R50a 31 and 8), the gap +0.064 (+0.023 to +0.099). Not adopted (reverted on the branch); the units it picked were
  likely held by the pros' per-minute caps (macro.py plan, capped). Why an idle Factory isn't given a unit: at 10-20
  minutes (B50a) Siege Tanks and Science Vessels are in the model's top odds a fifth of the time (1,211 and 1,291 of
  5,736 decisions), and are passed over as "also waits: its Factory (Starport) is busy" 505 and 423 times, "the
  pros' cap for this minute" for vessels about 140, "no Machine Shop" 40. At the one "busy" moment replayed the
  Factory was training (queue 1), so the wait can be real; the idle 79% are the moments between, when keep_busy (on in
  gt1) doesn't train from it. keep_busy's own records (a probe on the branch, one 20-minute game of gt1): of 50
  records of an idle Factory or Starport with nothing trained, the Factory had no last unit in all 50 (it had never
  trained: a Siege Tank needs the Machine Shop it lacks, a Goliath the Armory, a Vulture is under the dice floor),
  the Starport in 20; the Science Vessels "waited for a busy Starport" while the idle one had no Control Tower. Two
  tries had no effect in that game (both discarded): the add-on built first when the chosen unit needs it (the tank's
  odds, about 1.5%, rarely win the dice) and the fill decoder above. Next: the add-on and the unit decided together
  (pros put a Machine Shop on their Factory at once), daytime work.
- **The second roles RL run (2026-10-23), from rl1 by the same recipe** (60 rounds, 32 x 8 plays, the KL anchor to
  its start, Gary's own order rate as input). Validation (the training games' scenarios) -152, -124, -161, -103,
  -131, -119, -53 (round 60, kept: runs/roles_rl/20261023_014740, option rl2). Gate 1: KL to rl1 0.082 (median 0.052);
  fire 16.2% -> 16.9%, close in 3.3% -> 4.1%, reposition 8.4% -> 6.5%, again 23.5% -> 24.1%. Gate 3, the held-out
  suite: +255 against rl1's +195 (paired +67, +3 to +134; mixed +142, +33 to +279; outnumbered +120, +5 to +258;
  attacks -22, harassment +10 within noise), against RoleAhead's +141 +117 (+12 to +231): the model in contact now
  beats the hand rules there. Commands a minute 72.5, fighters reached 86% (rl1's 74.9, 90%). Gate 4, 96 paired games
  (Q50a+b against R50a+b): won 49 lost 16 (rl1's 54 and 15), better in 21 and worse in 25 (-0.036 +- 0.069), the gap
  +0.044 (+0.014 to +0.068) further from the pros, macro +0.055 (+0.014 to +0.096), fight +0.028; against gt1 even on
  results (+0.005 +- 0.082), macro +0.091. Failed: not adopted (gt1dev stays on rl1; the run from rl2 begun meanwhile
  was stopped). Its hands are rl1's (105 actions a fight minute, 18-19% macro, macro 12.3-12.6 a minute out of
  fights); it fights more: the Terran's fighters dead by 16:00 64.6 -> 72.0 and 79.0 -> 90.6 a game, the Zerg's 92.4
  -> 101.7 and 107.1 -> 113.6, a slightly worse trade over the game, net value in 45-second scenarios. Credited with
  the 10 s after each decision (train/roles_rl.py HORIZON_S), the run learned to win the next exchange; the next run
  from rl1 credits 20 s.
- **Room for add-ons (2026-10-23).** A Machine Shop was passed over as "no Factory without an add-on, with room for
  one" in 134 of 192 of gt1's and gt1dev's games (33 of them 50 times or more), and at 16:00 of 16 gt1 games 10 of 25
  Starports had no Control Tower and no room for one (Factories 1 of 14, Command Centers 0 of 31): no Science
  Vessels, the Starports idle. Pros put a Machine Shop on their first Factory in 63% of games, a median 77 s after
  ordering it. Option addonroom (terran_executor.py addon_fits: a Factory, Starport or Science Facility placed only
  where its add-on fits), 48 games against B50a: won 29 lost 5 (the same), the gap -0.012 (-0.035 to +0.009), macro
  -0.012, fight -0.011; Control Towers 0.77 -> 1.25 at 12:00 and 0.82 -> 1.42 at 16:00, vessels 0.2 -> 0.5 and 1.8 ->
  2.9, Machine Shops 0.32 -> 0.39 and 0.39 -> 0.45, supply at 16:00 87 -> 96, Starports idle 79% -> 72%. A placement
  fix (the hands): into gt1 and gt1dev.
- **The third roles RL run (2026-10-23), from rl1 with each decision credited over 20 s** (--horizon 20; rl2's 10 s
  won the suite and failed in games). Validation -152, -115, -98, -104, -99, -107, -83 (round 60, kept:
  runs/roles_rl/20261023_043828, option rl3). Gate 1: KL to rl1 0.089; fire 16.1% -> 17.2%, keep 29.9% -> 32.1%, stand
  7.2% -> 6.0%, reposition 8.6% -> 7.2%, close in barely (3.4% -> 3.6%; rl2 3.3% -> 4.1%). Gate 3: the suite +268
  (paired +71 over rl1, +12 to +135; +122 over RoleAhead, +15 to +238). Gate 4 (T50a+b against R50a+b): won 47 lost 8
  (54 and 15), better in 22 and worse in 26 (-0.013 +- 0.076), the gap +0.069 (+0.038 to +0.096), macro +0.094, fight
  +0.031; the trade a little better than rl2's (the Terran's fighters dead +4-6 a game, the Zerg's +5-9). Both runs
  moved the macro side of the gap the same way; R50a+b were played before the first producer rule's tidy (3c661c8),
  Q50 and T50 after, so a fresh gt1dev baseline on the same code was played (D60a+b): its 96 games came out the same
  as R50a+b's to the last outcome and gap (the tidy only acts in lost games and changed none here). Both runs fail
  gate 4 against it: rl2 -0.036 +- 0.069, the gap +0.043 (macro +0.055); rl3 -0.013 +- 0.076, the gap +0.068 (macro
  +0.094). Not adopted; gt1dev stays on rl1. The lesson for the next run: the held-out suite rose twice (+67, +71,
  the checkpoint chosen on another split) and the games didn't follow; the 45-second net value is not the game's.
  Next: a 24-game check of a checkpoint in games before the suite is trusted, and the macro features the fights
  move (unit counts, bank) watched as part of the objective.
- **The macro check: the model has the pros' tech, Gary's states and keep_busy don't (2026-10-23).** The Terran macro
  model (runs/macro_shared/T_all_20261019-102013) at 10-20 minutes on held-out modern pro TvZ states (237 player-games,
  17,541 states): next decision against its odds, Siege Tank 7.7% / 8.9%, Goliath 5.8% / 4.8%, Vulture 3.3% / 3.3%,
  Factory 1.1% / 0.9%, Machine Shop 0.7% / 1.1%, Science Vessel 4.0% / 4.1%, Marine 33.9% / 31.6%, Medic 6.5% / 7.8%:
  calibrated, factory tech included. On gt1's own states (B60a+b re-simulated and encoded as it reads them), its odds
  turn from mech: Siege Tank 5.3%, Goliath 0.0%, Vulture 0.1%, Factory 0.5%, Marine 42.3%, Medic 10.2%; the style input
  hardly matters (style 1 or none: Marine 39-41%, Vulture 0.3-0.4%, Goliath 0.0%). Gary's next decisions: Marine
  71.2%, Medic 4.6%. At 10-20 minutes it trained 86 marines a game of which the macro's decisions chose 44: the rest
  were keep_busy (an idle Barracks repeats its last unit), spending the minerals the model's tech waits for and
  writing marines into the history it reads, so its states look a marine player's and the model, as a pro would
  there, asks for more. Options: nobusy (keep_busy off) and busymix (its unit drawn from the model's odds among the
  producer's own), rounds NB60a and BM60a against B60a.
- **gt1 gt0.7, gt1dev gt0.8dev: keep_busy removed, the model's decisions queued (2026-10-23).** keep_busy trained
  units the model didn't decide (an idle Barracks, Factory or Starport repeated its last unit, half the marines at
  10-20 minutes). In its place the model's units that wait for a busy producer are queued, up to one per producer of
  their kind, and the macro decides on meanwhile; nothing else is trained. Round Q60a against B60a (48 games, seeds
  4004-4009): won 30 lost 5 (29, 5), the gap 0.28 (0.29); the macro's decisions 13,203 to 19,347; the pros' caps
  refused 0.46 options a decision (0.63). With the pros' history as the macro's input as well (option prohist, round
  QP60a): won 21 lost 10, rejected. Folded into gt1 (gt0.7) and gt1dev (gt0.8dev); the old manifests that had it
  play without it now. The rounds against these are next: the macro rules registered in AGENTS.md off one at a
  time (options nocaps, noscvcap, nodepots).
- **Static defense as a commit-model input (2026-10-23; army dataset v4, branch static-input).** The commit model's
  map counted a sunken as any building, so the static guard (a veto) stood in for it. v4 adds the enemy's ground
  static defense the player knew of as a channel; two Terran commit models on the same 4,841 player-games (2,459
  modern, 2,500 old), with and without it: held-out order AUC 0.770 / 0.767, engage AUC 0.768 / 0.768. Per defended
  spot (the group's weight against the static defense within a cell), engages per 1,000 held-out ticks, pros /
  with / without: under 0.75x 1.66 / 1.09 / 1.02, 0.75-1.5x 2.67 / 2.15 / 2.02, 1.5-3x 4.45 / 3.40 / 3.19, 3-6x
  4.31 / 3.09 / 2.95; undefended spots 127 / 141 / 134. The pros don't avoid static defense much: 29% of their
  engages into it are under the guard's 1.5x, so the guard departs from them; both models follow the pros'
  pattern already, the channel adds ~5%, and both engage defended spots ~25% less than pros. So Gary's losses
  into sunkens (human game 4) aren't a decision the pros' data teaches against; what it attacks with and how it
  fights there is the likelier cause. In games, 48 each against Q60a (gt0.7): the guard off (NG70a) paired -0.052
  +- 0.064, the gap +0.011 (-0.010 to +0.038), lost / killed supply a game 70.9 / 92.6 (60.6 / 87.8), into sunkens
  0.49 of attacks (0.45): a close call, its second 48 on seeds 4010 (NG70b): over 96 paired games the guard off is
  worse, better 8 worse 23, -0.062 +- 0.044 (the gap +0.010, -0.012 to +0.032), so the guard stays. Why it helps
  while the commit model matches the pros offline: not what Gary knows (on its ticks it knows an undefended enemy
  building 99% of the time, pros 97%; it engages as often, 152 per 1,000 ticks to their 155), but where its attacks
  go: 0.21 of Gary's engages into defended cells, the pros' 0.11. By what began each attack (eval/attacks.py, Q60a):
  the commit model's engages 79, into sunkens 0.38 (0.45 with the guard off); the scripted hunt 62, into sunkens
  0.63; units sent elsewhere 46 (0.35); no recent order 32 (0.50). The scripted hunt (a stop-gap) goes into static
  defense most, and the guard doesn't screen it. With the static model (NGS70a) against
  its control (NGC70a, the same games without the channel): -0.073 +- 0.102, medics along 0.76 (1.05): not adopted.
- **The decoder's bank escape is load-bearing (2026-10-23).** Off (NB70a): paired -0.203 +- 0.123, the gap +0.126,
  macro +0.208; minerals banked at 5-15 minutes 1,124 (pros 511, gt1 387), fewer Barracks, Starports, medics. While
  the model's favorite waits for a busy building (its queue full) it stays the macro's goal: the model isn't asked
  again, so it never adds production with the bank. The escape covers for that. Two units queued per producer as
  well (QD70a): 675 banked, -0.078 +- 0.126, the gap +0.052 (+0.009 to +0.090). Pros queue in the building and pay
  up front; that is the next option.
- **The model's units queued in the building (option gamequeue, 2026-10-23).** A unit the model decides is trained
  into a busy building's own queue, two deep, and paid for, as pros queue; each building's queued units are
  counted as coming. 48 games against gt0.8's (ND70a): won 34 lost 6 (31, 8), paired +0.073 +- 0.145, the gap
  +0.025 (-0.008 to +0.046), macro +0.010; macro decisions 20.1 a minute (pros 20.3, without 16.0), at 5-15 minutes
  workers 35.8 (pros 34.9), medics 2.43 (2.68), the bank 425 (511). A close call: its second 48 (GQ80b against
  ND70b). With the bank escape off as well (GQN80a): -0.130 +- 0.152 against gamequeue alone, 801 banked, the gap
  +0.076: the escape still holds something up. Its second 48 (GQ80b against ND70b): +0.062 +- 0.144; over 96 paired
  games better in 34 and worse in 21, +0.068 +- 0.102, won 56 lost 12 (49, 18), the gap +0.018 (-0.010 to +0.037),
  macro -0.002: no harm, Gary's decisions nearer the pros', and the fault it replaces gone, so adopted: gt1 gt0.9.
- **gt1dev without the stop-gaps (gt0.10dev, 2026-10-23).** Stop-gaps stay in gt1 while they help, but the learning
  is judged where the models own the decisions: gt1dev drops the army's (the static guard, the hunt with its search
  and scans, the overlord hunt) and the macro's (the pros' caps, the SCV cap, the bank escape), option unscripted.
  Its new baseline (DV90a+b, 96 games): won 7 lost 29 (gt1 gt0.9: 56 and 12), paired -0.346 +- 0.095; the gap
  +0.128 (+0.088 to +0.153), the macro features +0.256 further from the pros, the fight features -0.060 nearer
  (-0.095 to -0.031). What the learned layers have to close; most of it is the macro's (the bank escape alone cost
  -0.203, the caps -0.109).
- **The hunt imitated, and the macro's decoder in gt1dev (2026-10-24).** Army dataset v5 (4,933 TvZ games: the
  enemy buildings known still standing, the cells own units haven't been in lately). The hunt's advice in 96 gt1dev
  games (HL100a+b, seeds 4016-4027: 1,126 pieces of advice, 677 labels joined to ticks) as engage labels, x4, on the
  same games as its control (option cmv5): on the pros' held-out ticks both as before (order AUC 0.768 / 0.766);
  where the hunt acts (held-out games, 33 labels) the model engages 0.80 of the time and has the hunt's target among
  its five likeliest cells 0.94, the control 0.16 and 0.12. In games: options cmhunt, cmv5 (HM100a, HC100a). The
  macro in gt1dev (no caps, SCV cap or bank escape) drawing from the model's odds (option dice, DC100a against DV90a):
  lost 6 (13), paired +0.080 +- 0.127, the gap -0.078 (-0.113 to -0.018), macro -0.123 (-0.176 to -0.035), the bank
  at 5-15 minutes 263 (pros 511, the favorite 843): nearer the pros, its second 48 next (DC100b). With rethink too (a
  unit whose queues are full not held as the goal, RT100a): macro -0.197, but bases 1.28 at 5-15 minutes (pros 2.10)
  and lost 17, -0.165 +- 0.128 against dice alone: everything spent on units, nothing saved for a Command Center; not
  adopted.
- **The v5 commit models in games, and a sharper dice (2026-10-24).** Army dataset v5 for all 16,549 TvZ games (the
  rest built in 1.5 h at 3.7 s a game); train/commit.py --max-ticks fits them (60 a player-game). On all of it, with
  the hunt's inputs: held-out order AUC 0.767, engage 0.778 (the deployed commit model: 0.756, 0.770, on its own
  test set); the hunt imitated as well, 0.765 / 0.776, following the hunt where it acts 0.81. In gt1dev (dice)
  against the deployed commit model (DC100a): the control (cmv5all, HB120a) -0.069 +- 0.096, the hunt model
  (cmhuntall, HA120a) -0.090 +- 0.098, the two -0.031 +- 0.093 apart; its commit engages into sunkens 0.45 (0.35).
  The third time v5 models trail the deployed one in games while scoring better offline: offline AUC doesn't
  predict play here. A v5 model with the deployed inputs (cmv5plain: 0.767 / 0.778 offline, HP120a): -0.176 +-
  0.099 against the deployed one, -0.104 +- 0.112 against the channels' control, lost 19: not the channels but the
  data or the recipe. Candidates for the review: the era mix (all of v5 is 85% old games; the macro's measured recipe
  weights the modern ones ten to one, docs/DATA_ERAS.md), 60 ticks a player-game over many games against 400 over
  fewer, and what the deployed model was selected on (games, not its offline score). dice07 (dice from the odds raised to 1/0.7; D07110a against DC100a): +0.011 +- 0.145,
  at 5-15 minutes workers 33.3 (27.8, pros 34.9), bases 2.01 (1.73, 2.10), army 21.2 (17.7, 25.1), bunkers 2.59
  (3.43, 0.55), the macro gap +0.073 (-0.004 to +0.148): a close call, its second 48 D07110b. Over 96 paired games
  (against DC100a+b): +0.037 +- 0.099, won 14 lost 24 (7, 18), the gap +0.031 (-0.018 to +0.072), macro +0.048: no
  measurable difference, more games decided either way; not adopted (gt1dev keeps dice).
- **Gary-Z's first overlord, and the pairing balanced (gz1dev gz0.3dev, 2026-10-24).** Why gz1dev supply-blocked:
  gz1's macro reads the pros' decision history early in the game (so its own drone-heavy past doesn't feed back), and
  that history holds their 9-supply overlord, so the model thought one was coming: at 60 s on 9/9 it gave Drone 0.99,
  Overlord under 0.01, and gz1dev (no overlords ahead) had supply 9 at 2:00 (pros 16.9), blocked 67% of that minute.
  Option ownsupply: the supply provider's history entry always Gary's own. Against gt1dev (ZO110a against ZD110a, 48
  paired games): the Terran's score -0.286 +- 0.117; the Zerg winning or ahead at 30:00 in 22 of 48 (4), the Terran
  in 17 (37); blocked at 3:00 1% (42%); drones at 10:00 30 (20, pros 28). Adopted, gz1dev gz0.3dev; the pairing's
  balance criterion (each side ~25%+) met on these 48, and over 96 (ZO110a+b): each side wins or leads in 36 games
  (38%), 24 even at 30:00. The pairing gt1dev gt0.11dev against gz1dev gz0.3dev is the TvZ self-play baseline. The Zerg's gap moved +0.208 further
  (to gz1's), with its counts much nearer the pros': the gap and the counts disagree for the Zerg as well.
- **The TvZ self-play pairing's baseline, and the hunt model under dice (2026-10-24).** gt1dev gt0.11dev against
  gz1dev gz0.2dev, 96 games (ZD110a+b): the Terran won 30 and lost 5, ahead at 30:00 in 39, the Zerg ahead in 12,
  even 10: the Zerg wins or leads 18% of games, the Terran 72%, short of the ~25% each side needs before self-play.
  gz1dev's gap is much nearer the pros than gz1's in the same pairing (0.316 against 0.509) but it is weaker:
  without overlords ahead it supply-blocks (8 drones at 2:00 on 9/9). The Zerg's strength is the next fix before
  self-play. The hunt model imitating only undefended targets (cmhuntu, HU110a) against its control (cmv5, HV110a),
  both gt1dev with dice: +0.068 +- 0.092, won 3 (1), but its commit engages into sunkens 0.46 (0.23) and lost /
  killed 32.0 / 53.9 a game (18.1 / 45.8): leaving the defended targets' labels out didn't stop it learning to
  attack bases, which have sunkens. Both v5 models are weaker than gt1dev's deployed commit model (-0.021 and
  -0.096 against DC100a); not the training set's size (the deployed one had 740,740 ticks, these 912,760).
- **gt1dev's early economy under dice, and two decoder tries (2026-10-24).** With dice gt1dev builds bunkers it
  can't use (2.7 at 5-10 minutes, pros 0.5: 8.9 decisions a game at 4.5% odds, the caps that refused them off in
  gt1dev) and fewer SCVs (18.8 at 5:00, pros 25.3, gt1 24.0): a drawn building the money doesn't cover holds the
  macro while it saves and the Command Center idles; the high bunker odds come in those states (11-17 workers at
  3-6 minutes, a pro behind and bracing). Gary-Z's park (a building waits for its money, other decisions go on)
  deadlocked a Terran at 6 SCVs (an SCV parked behind a building whose goal waited on it): not for Terran. nosave
  (a goal the money doesn't cover isn't held, the model asked again; NS110a against DC100a): lost 23 (6), -0.271 +-
  0.106, workers at 5-15 minutes 25.6 (27.8), army 12.1 (17.7), although the macro gap -0.075 nearer the pros: not
  adopted. Twice now (rethink, nosave) the macro gap moved toward the pros while the games got worse: a decoder
  change is judged on results first, the gap second.
- **Commit pairs locked (2026-10-24).** The pairs tool's training arms now hold their forced commitment, reversed
  at the pros' hazard (Terran engages 10.5% per 5 s falling to 5.6% past 40 s, moves 16.3% to 4.9%; Zerg 14.8% to
  4.8%, 16.3% to 3.8%), then the model decides (e1 and e2's arms were undone by the model within 14-34 s). Two bugs
  found on the way: every paired episode had failed since the refactor (the bots' deep copy met the race's data
  module; a race is now shared), and GARY_TCOMMIT_MODEL pinned gz1's commit model too. One 12-minute game: three
  pairs, locks held 0-78 s, the replay check identical. Pilot for the power check (CP110a, 24 games of 20 minutes,
  gt1dev against gz1dev): 233 training pairs, replay checks 70 of 70 identical (the arms differ only by the forced
  decision and what follows from it: the dice are shared after it); engage arm less move arm +0.7 a pair, sd 7.2
  (at 5-10 minutes -1.1, 10-15 +1.6, 15-20 +1.0). The minimum detectable effect written down before any gate (2
  standard errors): 1.0 at 200 pairs, 0.5 at 1,000, 0.3 at 2,000. The gate for a model learned from them: offline,
  it picks the better arm on held-out moments more often than chance (the interval above 0.5); then 96 paired
  games. gt1dev never lost to gz1dev in the pilot (7 won, 17 at time), so the collection plays gz1 (the Zerg won 29
  of 96 against gt1dev): moments against a side that concedes teach a model to beat only it (SELF_PLAY.md rule 3).
  First offline read (train/commit_pairs.py, CP110a and the first 52 games of CP120a: 626 labelled pairs, 78 held
  out, every replay check identical): the deployed commit model picks the better arm 0.50 of the time (train 0.495,
  held 0.51: chance); fine-tuned 20 epochs, train 0.55 and held 0.40 (0.29 to 0.51): it overfits, the gate not
  passed. Engage won 54% of the training pairs and 62% of the held-out ones: at these moments a constant "engage"
  beats the model, the one signal so far. Under the MDE (1,000-2,000 pairs for an effect of 0.3-0.5) nothing
  state-dependent is learnable yet; the collection goes on, and a 90 s net value may be too short a horizon for a
  commitment (a candidate: the value network's read at the end of the arm). The collection done (CP120a, 96 games of
  20 minutes against gz1: 905 training pairs, replay checks 266 of 266 identical): the engage arm less the move arm
  +0.82 +- 0.51 a pair (at 10-15 minutes +1.25 +- 0.92), but engage won only 49% of them: when engaging wins it wins
  bigger. On all 1,004 labelled pairs (CP110a+CP120a; 125 held out) the start model picks the better arm 0.50 (train)
  and 0.53 (held), at chance; fine-tuned, train 0.54 and held 0.46: it overfits again, the gate not passed. With
  these inputs and this outcome, which arm wins isn't predictable from the moment; next, the outcome's horizon (the
  value network at the arm's end) and the advantage's size rather than its sign.
  The advantage's size, offline (issue #28; 1,119 pairs from 117 games, cross-validated by game, judged as a
  policy's value: the mean of d where it engages): always engage +0.81 a pair (+0.42 to +1.24); engage at 10-15
  minutes +0.52; the deployed commit model's own preference +0.48 (it engages at 55% of the moments); ridge on the
  model's numbers +0.82 (engaging at 98%), gradient boosting on the numbers and grid summaries +0.84 (63%). Nothing
  in the state predicts where engaging pays (held-out correlation at best +0.09); engaging beats moving at nearly
  every stage (8-10 minutes the exception, -0.31 +- 0.91). The one-parameter improvement it supports: engage's odds
  over move's raised (option engagebias, doubled, keep's odds as they were), judged in 96 paired games (EB120a+b
  against DC100a+b): a 90 s gain may cost the game later, and only games show that. Result: +0.003 +- 0.065 over 96 paired
  games (won 12 lost 21 against 7 and 18), the gap -0.036 (-0.062 to -0.010) and macro -0.052 nearer the pros, the
  engage share of orders 0.83 (0.51; the pros' in the army data 0.58) at the same order rate, the attacks' trade
  about the same (lost / killed 28.3 / 49.3 a game, 32.5 / 58.6). It didn't beat its start in games, the gate for a
  change learned from counterfactuals: not adopted. The pairs' 90 s advantage (+0.81 a pair) didn't carry to results:
  the case for a longer horizon, the value network's read at each arm's end (issue #46, the critic stale).
  The commit models in gt1dev's games (issue #29, from the records): the deployed one keeps 0.85 of its decisions,
  engages at 0.51 of its orders, 1.76 orders a game-minute; v5's plain model 0.88, 0.49, 1.46 (more passive,
  -0.176), with the new channels 0.81, 0.13, 2.24 (it hardly engages, -0.069), with the hunt's labels 0.78, 0.82, 2.40
  (into sunkens, -0.090): offline AUC ranked them the other way; a commit model's in-game rate and engage share are
  checked in a short round before a full one.
  The commit decision's pipe check (eval/commit_pipe.py, issue #47; DC100a): an engage order's units cover 29% of
  the way in 30 s, a move's 10%; 52% of an engage's units and 67% of a move's are sent elsewhere within 30 s (median
  13 and 11 s), against the pros' commitments, about a third and a half within 30 s (half held 55 and 35 s); over
  half of the redirects are the model deciding the same kind again and the decoder drawing a fresh destination. So
  the commit model's decisions mostly don't play out in Gary's games, while the locked pairs kept theirs: a likely
  reason why engaging paid in the pairs (+0.81) and not in play (engagebias). First fix, a decoder: holdtarget (a
  commitment decided again keeps its destination while the model rates it among its five likeliest cells). The
  results judged through this pipe (the engage bias, the v5 commit models, the hunt imitation) are to be judged
  again once it holds.
  The hunt's labels on the deployed commit model (fine-tuned 2 epochs on v3 with them, FH120a, against the same
  without, FC120a; 48 games each): -0.078 +- 0.090, won 5 lost 10 (7, 7), engaging at 0.83 of its orders (0.60), into
  sunkens 0.42 of attacks (0.30), no more leads finished; the fine-tune alone matches the deployed model (+0.027 +-
  0.090). Not adopted for now, to be judged again through a fixed pipe. gz1 with ownsupply and without overlords
  ahead (ZS100a against B100a, gt1 gt0.10): the Terran's score -0.057 +- 0.138, its gap +0.043 (-0.033 to +0.098),
  blocked at 6:00 22% (pros 8%, gz1 3%): a close call, second halves B100b and ZS100b. Over 96 paired games (ZS100a+b
  against B100a+b): the Terran's score -0.029 +- 0.103, the Zerg's gap +0.026 (-0.024 to +0.083), macro -0.020: no
  measurable difference, so the stop-gap goes: gz1 gz0.3 (ownsupply in, overlords ahead out; supply ahead of
  production is now in neither race's Gary).
  holdtarget's full round (HT120a against DC100a): -0.011 +- 0.087, the gap +0.008; over whole games the pipe barely
  moved (engage way covered 0.29 either way, moves 0.12 against 0.10): the 15-minute check's gain was noise of 7-8
  short games. Not adopted. What redirects the army is mostly the model switching its commitments and other clusters'
  orders sweeping up committed units (issue #47).
  The macro's pipe check (eval/macro_pipe.py: each macro decision matched to the unit or building of its type that
  appears within 120 s): gt1dev carries out 0.86 of its decisions (gt1 0.90); units 0.91-0.96 either way; buildings
  far less, Barracks / Factory / Starport 0.57 / 0.53 / 0.51 in gt1dev (0.66 / 0.75 / 0.58), Science Facility 0.18
  (0.31). The biggest named leak is placement: builds dropped for "no spot for it" 16.8 a game in gt1dev (4.6 in gt1;
  depots 4.3, Barracks 2.9, turrets 2.5, Science Facility 2.4, bunkers 2.0): its main fills. The game's refusals are
  mostly the hands' (right-clicks, shift-selects, unload all: ~26 a game), not the macro's (builds 0.3).
  Correction to the army's pipe check above: "twice as fast as the pros" compared Gary's per-order redirects with
  the pros' commitment hold times, two different measures. On the same measure (the re-simulator's group orders: an
  order to 8+ supply, redirected if a later order to a group on its path sends it 16+ tiles elsewhere within 30 s)
  modern pros redirect 0.79 of their orders within 30 s (80 TvZ games), gt1dev 0.70 (BL120a): the churn is the pros'
  pattern and the commit decisions reach the game. holdtarget and unitcommits (-0.048 +- 0.064, UC120a against
  BL120a, a baseline on the code that records every order's units: identical to DC100a game for game) fixed a
  problem that wasn't there; neither adopted, and the verdicts judged through it stand. The pipe fault found is the
  macro's placement.
  widespot (with no spot at Gary's bases, the main's box widened to 24 tiles, its own level first, then the natural's
  area; WS120a against BL120a): the "no spot" drops gone, buildings carried out more (Science Facility 0.18 to 0.46,
  Starport 0.51 to 0.61), but games worse: lost 18 (6), paired -0.128 +- 0.134, the gap -0.028 (-0.075 to +0.015).
  Expansion orders dropped 2.5 times as often, 1.5 bases at 12:00 against 1.7, "no free SCV" 6.5 a game, nearly all
  after 13:00 in games it was losing. A first reading blamed buildings on the natural's own site; the clearance
  added for it (the town hall's ground, its add-on's and 3 tiles around kept free, WS121a) left 44 of 48 games
  identical record for record. The real fault was the comparison: BL120a was played in a worktree against gz1 gz0.2,
  WS120a on master against gz0.3 (ownsupply), and the games differ from the Zerg's first decision. Against a
  baseline on master (BL121a, gt1dev against gz0.3: lost 18 as well, "no free SCV" 7.3 a game, so both came with the
  new Zerg): paired -0.010 [-0.042, +0.026], 35 of 48 games scored the same (it fires once the main is full), the
  gap -0.005 (-0.021 to +0.008), 15-20 minutes +0.025 (+0.005 to +0.047); the pipe: "no spot" 17.3 a game to 3.4,
  carried out 0.82 to 0.86, Starport 0.30 to 0.61, Science Facility 0.20 to 0.47, Barracks 0.50 to 0.60. A close
  call: its second 48 (BL121b, WS121b). A baseline is replayed whenever its code or the opponent's manifest changed.
  Over 96 paired games (WS121a+b against BL121a+b): -0.013 +- 0.029 (better 12, worse 17), the gap -0.021 (-0.033 to
  +0.013), 25-30 minutes -0.062 (-0.098 to -0.030), macro -0.038, the 15-20 minutes' flag gone: no measurable
  difference in games, the placement leak closed, so adopted (a placement mechanic, not a stop-gap): gt1dev
  gt0.12dev. Not tried in gt1, whose main fills less (4.6 "no spot" a game).
- **The critic on the league's games, and the macro model's blind enemy history (2026-10-25).** The value network
  (#46) read 217 features where Gary gives 421. train/value.py now takes Gary's games from the league's replays,
  re-simulated as the pros' are (2 s a game; the net value from the units' deaths, a drone into an Extractor left
  out), so pros and Gary go through one feature path, and tests/test_value.py fails while the critic can't read the
  current Gary. Comparing the critic's view in play with the re-simulated replay at the same seconds found three
  input faults. The critic's no_style set the wrong columns (the style is no longer last). More important, the
  macro model's: in play its tracker updated the most enemies seen at once only when the model was queried, 16
  times in 200 s with the queue and dice, so the model saw an empty enemy history (15 enemies in sight, all 0),
  where the replays it learned from count every second; and marines inside a bunker were missing from its own
  units (5 against the replay's 13 at 6:00). The "answers to the enemy's plan" stop-gap exists because the macro
  model didn't answer what it had seen (human games 1-2); its "most seen" inputs were empty. Option seenall (the
  tracker looks every second, units inside a bunker counted) is judged in gt1dev (SA125a+b against WS121a+b); the
  critic's own view does both regardless. Left: the decisions so far count Gary's decisions in play and the
  production commands in replays (one decision apart at most at 1-8 minutes).
  The critic retrained (runs/value/TvZ_T_20261025-000917: 575k pro samples, 599k from 2,064 league games since
  10-23, Gary won 33% of them and lost 20%): held-out win AUC on Gary's games 0.88 (0-5 minutes 0.64, 5-10 0.80,
  10-20 0.96), on the pros' 0.64; the discounted head explains 36% of the score to the end (sd 966; the old critic
  42% of sd 373 on 12-minute games against scripted Zergs); net60 11%, net180 0.1% (sd 2,012: the 30-minute
  league's late fights; the old 24% of sd 944). The pairs use the discounted head and the win logit.
  seenall in gt1dev over 96 paired games (SA125a+b against WS121a+b): +0.031 +- 0.069 (better 36, worse 26), lost 22
  (32), won 8 (9); the gap -0.023 (-0.076 to +0.028), macro -0.051 (-0.134 to +0.036) but 5-10 minutes +0.033
  (+0.008 to +0.054) further; the answer units about the same (turrets 15.1 a game against 17.6, vessels 7.4 against
  7.4). No measurable difference, and the model's inputs in play are now the ones it learned from: to be folded into
  gt1dev once the running rounds end. On the Zerg (ZS140a+b against ZB140a+b: gt1dev+seenall against gz1dev+seenall
  and gz1dev, 96 paired games): the Zerg's score +0.042 +- 0.051, its gap +0.057 (-0.003 to +0.114), macro +0.086
  (+0.006 to +0.170) further over whole games, no window measurable. Folded into both: gt1dev gt0.13dev, gz1dev
  gz0.4dev (the Zerg's macro gap to review).
  The commit pairs scored by the critic (CP130a, 941 pairs from 95 games, #28): policy values a pair for always
  engage, the deployed model's choice and boosting on the state, held out: 90 s net +0.66 / +0.61 / +0.49; with the
  critic's discounted value at the end +0.78 / +0.79 / +0.69; the critic's win logit +0.19 (-0.10 to +0.46) / +0.30
  (+0.10 to +0.52) / +0.26. The deployed model's preference is what tracks the better arm (correlation +0.07 to +0.11)
  and nothing on the state beats it: the counterfactual signal for engage against move is weak at this size.
  The army model's inputs in play against its dataset's rows for one game (#29): the grid matches; its own counts
  missed the units in production and inside bunkers (5-6 marines where the dataset had 13-15, its army 12 supply
  against 32 at 8:30). Option armyseen counts them (marines then match; an SCV or two in refineries still apart),
  judged in AS141a+b against SA125a+b.
  Mirror health rounds (#31, 24 games each, 20 minutes): TvT (gt1dev against itself) won 1 lost 3, time 20, both
  sides on 4 Command Centers and mech by 20:00; ZvZ (gz1dev) 3 and 3, 18 at time, drones 12-13 at 6-10 minutes (the
  pros' ZvZ median 11 and 15). No errors. The one race assumption found: the status line's army (eval/match.py) counted
  infantry, Zerg and Protoss ground units only (TvT's mech read 0-4); now every race's fighters. The Protoss macro
  models offline: non-routine top-1 0.48 in PvP, 0.32 and 0.31 in PvT and PvZ against baselines 0.17 and 0.12 (the
  smallest lift of any race), the vocabulary sound.
  The self-play pairing after seenall (ZP141a, gt1dev gt0.13dev against gz1dev gz0.4dev, 48 games): the Terran won 7
  and led at 30:00 in 10 (35%), the Zerg won 8 and led in 12 (42%), 11 even: still balanced (ZO110a 35% and 46%).
  armyseen in gt1dev over 96 paired games (AS141a+b against SA125a+b): +0.016 +- 0.050 (better 27, worse 20), lost 18
  (22), the gap -0.010 (-0.036 to +0.013), fight -0.002: no measurable difference, the army model's own counts now its
  dataset's; tried on the Zerg (ZA141a+b against ZP141a+b) before it goes into both dev manifests.
  The Zerg's critic (runs/value/TvZ_Z_20261025-053628, 2,448 league games from the Zerg's side, Gary-Z won 19% and lost
  30%): held-out win AUC on Gary-Z's games 0.88 (0-5 minutes 0.56-0.66, 5-10 0.75-0.87, 10-20 0.87-1.00), the
  discounted head 33% of the score to the end; its net heads had no Gary-Z games before.
  armyseen on the Zerg (ZA141a+b against ZP141a+b, both against gt1dev gt0.13dev): the Zerg's score -0.044 +- 0.053
  (the first half -0.083, -0.151 to -0.016; the second -0.005), the gap -0.011: no measurable difference but leaning
  worse, so in gt1dev only (gt0.14dev); to review: what the Zerg executor reports in production (eggs) against how the
  replays count morphing units. Checked (the army inputs' probe on gz1dev+armyseen): the Zerg's counts then overshoot
  the dataset's (zerglings 33 against 27 at 8:00, a Lair being morphed counted where the replay has none): its executor's
  in production holds the eggs' units and the morphing buildings, which the replays count as eggs and as what is
  morphing. Fixed with a race-keyed flag (Race.production_in_sight, the Zerg's): armyseen then adds nothing for the
  Zerg, whose counts match its dataset's. The same fault was in the Zerg's macro model all along: at 6:00 gz1dev read
  22 zerglings where its replay had 6, the other 16 in eggs (the tracker adds the units in production, as the
  Terran's need). Option eggs leaves them out for such a race. Over 96 paired games (EG141a+b against ZP141a+b, both
  against gt0.13dev): the Zerg's score -0.117 +- 0.063 (better 24, worse 45), its gap -0.076 (-0.150 to 0.000) nearer
  but the macro at 5-10 minutes +0.036 (+0.002 to +0.073) further: worse in games, not adopted; the inputs it fixes are
  the replays', so what leaned on the double count is the review's question (issue #48). The v5 commit model again with armyseen (#29: V5141a+b against AS141a+b): -0.039 +-
  0.051, the gap +0.038 (+0.008 to +0.062) further: it still trails the deployed model, so the bunker counts weren't
  why.
  How far gt1dev is from gt1 now (gt0.14dev, AS141a+b, against gt1's ZS100a+b, both against gz0.3, 96 paired games):
  -0.273 +- 0.076 (won 10 lost 18, gt1 won 50 lost 11), the gap +0.044 (+0.013 to +0.074) further, macro +0.118
  (+0.074 to +0.161) further, fight -0.066 (-0.094 to -0.035) nearer. At gt0.10dev (DV90a+b against gt0.9) it was
  -0.346, the gap +0.128, macro +0.256, fight -0.060: dice, widespot and seenall halved the macro's part; what is left
  is mostly the macro without its stop-gaps.
- **Three offline checks (2026-10-25, after an outside review).** The eggs loss (#48): no rule leans on the
  double count. With the right counts the Zerg leaves zerglings (17% of its decisions at 8-10 minutes, 12% with
  eggs) for Hydralisks, waits for money more (47 times a game at 12-30 minutes against 37, nearly all under 1,000
  minerals) and slows: drones 32.7 at 20:00 (35.1), bases 4.4 (5.2). Its own counts act as a momentum cue (pros with
  many zerglings make more). The critic's 180 s head (issue #49): its 0.1% explained hides a correlation
  of +0.37 to +0.49 with the outcome from 6:00 on, its predictions twice as spread as that supports (overconfident,
  likely overfit); rescaled it would explain 14-24%. The Protoss macro model (#31): the order-free score (its top-1
  among the next 3 decisions) leaves the gap where it was (PvT 0.59, the Terran's in PvT 0.66), so it isn't order;
  its misses are the two Gateway units (Zealot precision 0.27-0.34) and reactive buildings (cannons 0.06-0.17,
  observers, shuttles), and its odds are most spread in PvT and PvZ (about 7 choices a moment, 5-6 elsewhere).
- **The input test (tests/test_inputs.py, 2026-10-25).** Gary plays itself for 9 minutes; every 5 s the vectors its
  macro model, army model and critic would be fed (their own code, on copies of the trackers) are held against the
  dataset builders' for the same game's replay, block by block. On gt1dev and gz1dev it passes with the known faults:
  the eggs (#48); and new ones (#50): workers inside gas buildings out of sight in play (Zerg drones off by up to 3,
  the army model's own units at every tick), the tanks' turrets the replays count among the enemy seen, and the
  in-building queue's second unit counted as in production since gt0.9 (2 SCVs where the game trains 1). It fails
  on gt0.12dev (the empty enemy history, 77% of moments) and on gt1 (the bunkered marines, 88% of the army's ticks):
  the faults found by hand would have failed it the day they came.
- **Why Gary banks (2026-10-25).** At 5-15 minutes gt1dev gt0.14dev banks 1,000+ minerals in 3% of its minutes (modern
  pros 4%): the Terran's banking is gone with the queue, dice and placement. gz1dev banks in 15% (pros 5%). Not its
  decoder: while banking its model is asked about 21 times a minute and 90% of its decisions are sent. Nor much the
  data: on the pros' banked states the model's odds for a producer are 0.05, and the pros' next decision is one 5% of
  the time. Its buildings fail (eval/macro_pipe.py --side Z, ZP141a): Hatcheries carried out 0.21, Extractors 0.46,
  Creep Colonies 0.45, about 9 expansions a game dropped (no free drone, the drone not arriving), 20 "no free SCV"
  drops a game; its units 0.98-0.99. And about 230 burrow commands a game are refused by the game (issue #51).
  Corrected the same day: at 5-15 minutes Gary-Z's production is the pros' (re-simulated, 30 games against 149: 3.4
  Hatcheries against 3.2, drones 27.2 and 27.3, eggs 3.6 and 3.9, idle larvae 4.7 and 3.3, mean minerals 445 and 372),
  its builds there mostly work (one of 4.8 expansions a game dropped); the failing builds and the big banks come after
  15 minutes in games it is losing (drones gone, its pool destroyed, the pool rule asking every few seconds). The
  burrows: the lurkers did burrow (the re-simulator's unit trace), but once down a burrowed lurker guards (orders 2
  and 3) and the fight layer read only 116/117, so it pressed burrow every 2 frames and never unburrowed them. A
  first fix moved the lurkers' hotkey off the scout's (0 to 8; a real collision, but 93 of 96 games the same, LK141a+b);
  the fix is a memory of what went down (zerg_fight.py down: up again once seen unburrowing or moved). Over 96 paired
  games (LB141a+b against ZP141a+b): the Zerg's score +0.003 +- 0.026, its gap -0.028 (-0.048 to -0.001) nearer, fight
  -0.063 (-0.105 to -0.015); unburrows 10-13 a game (0), refused burrows 99-233 (249-461). Kept (a plain fix).
- **The role models' inputs, and which fight reward ranks checkpoints like games (2026-10-25).** tests/test_inputs.py
  now holds each role model's fed rows against its dataset's columns. Two faults (#52): Gary-Z's role model saw every
  enemy at 0 HP (100% of enemy rows: zerg_roles.py passed the interface's hidden HP, None, to the snapshot, which
  made it 0; the datasets and the Terran's fight layer give hidden enemies full HP), and the Terran's extras 3-5 (a
  unit's age, its distance to its biggest bunch, the bunch's size) are filled in play and 0 in every row of the
  response datasets, read by the models with weights at their initialization's scale (option dataextras: 0 in play).
  The calibration after rl2 and rl3 failed their 96 games (#53): rl1's start, rl1, rl2, rl3 on the 79 held-out
  fight scenarios, 120 s, 4 draws, paired. Every reward read from those plays (net at 45, 90, 120 s, the armies
  alive at the end, both) ranks rl3 > rl2 > rl1 measurably (rl2 - rl1 +91 to +234, rl3 - rl1 +107 to +327), where the
  games tied them; longer windows widen it. The fights they win are real; what the games lose is outside them (their
  rounds moved the macro gap further and fought more). No fight-scenario reward can select a roles checkpoint: 96
  games or a reward that counts what fighting costs the rest of the game. The gap table's scan for features stuck at
  0 or never 0 where the pros aren't: only the Terran's bunkers (3.2-3.9 at 5-20 minutes, half the pros none).
  The command-cost diagnosis (the same plays, commands and losses kept): every checkpoint 54-57 commands a minute and
  106-111 fight orders; rl2 and rl3 lose fewer (963, 958 against rl1's 1,022) and kill more (1,456, 1,491 against
  1,392); a cost of 2-20 a command leaves the ranking as it was. Not attention (gt1dev's macro in fights is the pros',
  18-19 a minute against 21, 2026-10-23; option attend, the share held at the pros', was not adopted). The scenarios
  start at chosen fight moments, so they can't see how often fights start or how far units chase; in games rl2's and
  rl3's fighters died more. A roles reward needs the game around the fight (the critic in league games, or 96 games).
  The Terran's extras 3-5 for the pros too: computed once (gary/policy/roles.py own_extras) for play and the datasets
  (ingest/response_dataset.py --own-extras), the response dataset rebuilt from the same 800 games
  (response_T_att_own_again.npz) and the again model retrained by its recipe (runs/roles/20261026-090057): held out
  (the same 119,616 units) accuracy 0.478 against 0.476, before contact 0.456 against 0.450. The base for the next
  roles work, not deployed (the again option still picks the old one by its data).
- **gt1dev's bunkers and its decision history (2026-10-26).** The gap table's one stuck feature: gt1dev stands 3.2
  bunkers at 5-10 minutes and 3.9 at 10-20 (pros 0.5-0.75, half of them none). All 7.2 bunker decisions a game are the
  model's under dice, most at 3-4 minutes, at a median 4.1%; on the pros' states at 2-8 minutes the model gives a bunker
  1.1% (median 0.5%), on Gary's 5.8% before any, 2-3.5% after; 'its decisions so far' leads 79% of their attributions.
  That input was wrong: play counted 3 Barracks at 2:06 where the replay had 1 (decided, never built, never taken
  back: a build task overwritten or interrupted drops silently) and 0 bunkers where it had 1 (the natural's and the
  posture's bunkers are rules' tasks, never decisions). Option builtcount counts the buildings as the replays do (a
  building started consumes a pending decision or counts as one, a decision not started in 60 s is taken back): over
  96 paired games (BC142a+b against BX141a+b) -0.005 +- 0.068, macro -0.036 (-0.092 to +0.006), 0-5 minutes -0.005
  (-0.009 to -0.001) nearer; bunkers 2.68 and 3.31 (3.15, 3.87): a fix, into gt1dev (gt0.15dev). Gary decides as often
  as the pros (12.0 a minute at 2-8 against 13.9), so the bunkers left are the model's odds in Gary's states.
- **The critics with early stopping (2026-10-26, #49).** train/value.py now keeps the epoch a validation split (the
  pros' games by hash, Gary's by seed, neither trained nor tested) scores best, and reports each head by game time.
  Retrained from the saved data, both critics' validation loss was lowest after the first epoch and rose every epoch
  after: the 12 epochs overfit. Held out, the Terran's (runs/value/TvZ_T_20261026-104437): net180 explained 35.4% (it
  was 0.1%; 28-37% in every window from 6:00, correlations +0.54 to +0.61), net60 33% (11%), the discounted head 42%
  (36%), win AUC on Gary's games 0.90 (0.88), the pros' 0.68 (0.64). The Zerg's (TvZ_Z_20261026-105125): net180 27.7%
  (-1.8%), net60 24.9% (7.7%), discounted 38% (33%), win AUC 0.90 (0.88). A critic that can score whole-game
  outcomes (#28, #53).
- **unitcount and the style-1 check (2026-10-26).** unitcount (the models' own counts as the replays count them: a
  building's queue past its unit in training left out, the SCVs in a Refinery in; #50) over 96 paired games (UC143a+b
  against BC142a+b): -0.031 +- 0.073, macro +0.039 (-0.011 to +0.099): a fix, into gt1dev (gt0.16dev). The style:
  gt1 and gt1dev play style 4 (two-Barracks gasless marines, 1.5% of pro Terran games) on every ladder map, from the
  selector's table counted on 2026-10-13 in anti-rush games on the 1.16 maps; styleroll was last judged on gt0.6dev,
  before dice, the queues, widespot, seenall and builtcount. Offline (the macro model's odds, 3-8 minutes): on 250
  held-out pro style-1 states Refinery 2.1%, Factory 1.4%, Barracks 4.6%, Marine 26.5% (what they decided next: 2.3,
  1.3, 4.6, 26.3); on Gary's style-4 states read as style 4: 1.8, 0.5, 2.1, 41.0; read as style 1: 4.3, 0.3, 2.0,
  31.7; with the pros' history: 5.1, 0.2, 2.5, 31.4 (it fades out by 12 minutes). The style moves the opening's gas
  and marines, not the Factory, on states played as style 4: games played as style 1 decide it (SR144a+b), judged on
  the build first (AGENTS.md, "Fidelity before wins": the 2026-10-23 verdict on styleroll was a mistake). Modern
  replays carry no style label (2,437 against 20 labelled), so the style input mostly reads the old era.
  styleroll over 96 paired games (SR144a+b against UC143a+b), on the build first: a Refinery by 5:00 in 36% of games (6%;
  pros 95%), a Factory by 8:00 in 28% (21%; 73%), a Machine Shop 20% (3%; 34%), a Starport 12% (3%; 39%); at 20-30
  minutes Factories 2.1 (1.2; 3.4), tanks 5.3 (3.3; 7.0), vultures 0.9 (0; 2.3), workers 41.5 (37.5; 48.5), supply 119
  (108; 133); every 5-minute window of the gap nearer (-0.050 to -0.112), macro -0.073 to -0.159; results +0.076 +-
  0.087 (won 15 lost 28, against 7 and 30). Adopted: gt1dev gt0.17dev (styles 1 and 2 by the pros' shares). Left: the
  opening's gas and Factory late (a Factory by 5:00 in 3%, pros 43%), gas and minerals banked at 20-30 minutes (2,462 and
  4,533 against 1,709 and 3,247). eggs into gz1dev on the fidelity rule (gz0.6dev; its loss is #48's to fix).
  Why the opening's gas and Factory come late on style 1 (SR144a+b's records): Gary's first Refinery decision comes at a
  median 4.2 minutes (by 3:00 20%, by 4:00 40%; style-1 pros 3.5, 9% and 87%), and nothing is lost between decision and
  building. At 2:30-3:00 the model gives a Refinery and an expansion 0.0% and the pros' natural (18% of their decisions
  at 2:00-3:00) comes in 4% of Gary's. The cause is the early-pool posture (a registered stop-gap, still in gt1dev): it
  goes to rush defense in 100% of games, at 1.8-2.5 minutes (half of them blind: nothing scouted, the alarm from
  nothing seen), and holds off gas, tech and the natural until 3.6-4.6 minutes, a bunker at the ramp, marines first.
  gz1 does open with a pool before 2:00 in 62% of these games (a 12-pool, often with a hatchery at 1.7-2.0), which pros
  answer while still taking their natural. With seenall the macro model sees the pool and the zerglings itself:
  gt1dev+noalarm (the normal posture, no forced builds) is judged in NA145a+b against SR144a+b, on the opening first.
- **The build judged per style (2026-10-26, eval/style_adherence.py).** An overall comparison mixes styles and map pools
  (the user's point): told style 4, gt1dev played standard bio in 89% of its games. The tool labels games with the
  taxonomy's Terran styles (a nearest-neighbour classifier on the first times of the key items, 9,221 labelled games,
  5-fold accuracy 1.00), so the modern pros on the ladder maps get styles too (2,414 games: style 1 64%, 2 22%, 3 13%,
  4 1%; per map 59-69%, 16-26%, 11-20%), and compares Gary told a style with the pros of that style there. noalarm per
  style (NA145a+b against SR144a+b): told style 1 (80 games) it plays style 1 in 100% (96%); first times, median minute
  (share by 8:00), without the posture / with it / the pros: natural 3.2 / 4.5 / 2.7, gas 3.6 / 4.5 / 3.1, Academy 4.1 /
  4.8 / 3.7, second Barracks 4.4 / 3.4 / 4.5, a bunker 6.1 (60%) / 2.5 (100%) / 5.5 (56%), a Factory 59% / 45% / 88%, a
  Starport 10% / 9% / 55%; told style 2 (16 games) style 2 in 100% (75%), Factory 3.1 / 4.2 / 2.5, Machine Shop 4.2 /
  5.3 / 4.1, but no natural (6% by 8:00, pros 98%). Results +0.018 +- 0.072, lost 21 (28). Adopted: gt1dev gt0.18dev,
  the posture off there (it stays in gt1), and the styles rolled by the modern pros' shares (64/22/13/1, written by
  eval/style_adherence.py --write-shares; it rolled the all-era 81/13/4/2). Each game now records the style it was told.
  Left on style 1: the Factory by 8:00 (59% against 88%), the Starport (10% against 55%), Machine Shop (2% against 23%);
  on style 2 the natural.
  gt0.18dev's baselines: against gz1 (BL146a+b, 96 games) won 12 lost 28; told style 1 (56 games) it plays it in 100%,
  told style 2 (32) in 91%, style 3 (8, now rolled by the modern shares) in 75%. Style 3 against its pros: Starport at
  4.3 minutes (3.4), its natural in 12% by 8:00 (67%). The self-play pairing (ZP146a, against gz1dev gz0.6dev, 48 games):
  the Terran won 6 and led in 11 (35%), the Zerg won 6 and led in 14 (42%), 11 even: balanced as before. Next: why
  styles 2 and 3 skip the natural (19% and 12% by 8:00, pros 98% and 67%), and style 1's late Factory and Starport.
  dataextras over 96 paired games against a fresh baseline (DX141a+b against BX141a+b; the lurker fix had changed gz1,
  so AS141a+b no longer served): -0.008 +- 0.066, the gap +0.015, fight +0.034 (-0.003 to +0.057): not adopted (rl1's
  RL played with them filled; the clean fix is filling them in the datasets at the next imitation retrain).
  zfullhp (Gary-Z's role model given hidden enemies' HP as full, as its data) over 96 paired games (ZH142a+b against
  LB141a+b): the Zerg's score -0.029 +- 0.052, fight +0.039 (-0.036 to +0.153): leaning worse, an option, off. The second
  Zerg input made right that cost games (eggs, #48): its models may need their right inputs in training (a retrain or a
  fine-tune on Gary-Z's own states with eggs and zfullhp on), not one at a time in play. Reviewed after an outside
  review: with it Gary-Z's role decisions barely move (retreat 6.6% against 6.2%, close in 4.8% against 4.1%, the
  retreat rule 3% of them both ways, weighing supply, not HP), zerglings lost 97 a game against 107: nothing leans on
  the wrong HP, the -0.029 is within noise. A plain fix whose interval spans zero, into gz1dev: gz0.5dev (gz1 as it is,
  for the baselines).
- **Every game's style, and styles by name (2026-10-26, #54).** The style input had learned from labelled old games
  only: the taxonomy clustered 9,211 old TvZ Terran games, and 6,172 old and 2,673 of 2,683 modern ones read "unknown"
  (the modern games weigh ten to one). taxonomy/label_all.py labels every TvZ game of both eras into a style catalogue
  (data/interim/taxonomy/v2: the Terran by the nearest-neighbour classifier, the Zerg by its plan rules), with names and
  the modern pros' shares (Terran 64/22/13/1; like for like, games of 8+ minutes, the old era 73/15/11/1: the earlier
  81/13/4/2 counted only the clustered games). gary/styles.py reads it; eval.match `--style` and `--style-b` and
  gary/play.py `--style` take a style by name or id for either side, `--list-styles` prints them, and a told style is
  recorded (`by: chosen`). The shared Terran macro model retrained with them (train/macro.py --styles v2: 16,482 of
  16,547 TvZ Terran players styled, against 8,454; runs/macro_exp/T_all_v2, option stylev2): held-out top-1 0.493
  (0.492). Offline, on held-out modern pros of each style at 2-8 minutes, its odds for the opening's items (gas,
  Factory, vultures, Machine Shop, Starport, Command Center, Barracks, marines, bunker) are nearer what they decided
  next: mean error per item 0.18 (0.42) for style 1, 0.29 (0.80) style 2, 0.51 (0.84) style 3; at 8-15 minutes about
  even (0.47 / 0.38, 0.35 / 0.36, 0.52 / 0.77). The deployed model's style input already moved the opening (told style 2
  on style-2 states its Factory 6.0%, told style 1 2.7%; the pros 4.8%): the old finding that the style "hardly matters"
  was at 10-20 minutes, where the pros' styles differ little too.
  stylev2 over 96 paired games (SV147a+b against BL146a+b), the build per told style first: style 1 (56 games) a Factory
  by 8:00 in 66% (50%; pros 88%), a Starport 16% (13%; 55%), but its natural by 8:00 in 89% (100%); style 2 (32) its
  natural in 47% (19%; 98%), at 4.7 minutes (6.0; 3.2), a Starport 50% (16%; 69%); style 3 (8) the natural 25% (12%;
  67%). The gap at 0-5 minutes -0.025 [-0.046, +0.002], all -0.058 [-0.102, -0.010], 10-30 minutes further; results
  -0.130 +- 0.104 and -0.151 +- 0.130, lost 39 (28). Adopted in gt1dev (gt0.19dev) by "Fidelity before wins", the
  losses reviewed. The same SCV odds a decision (0.187 at 5-12 minutes, style 1) but fewer decisions (104 a game
  against 120), on an economy behind the pros' all along: style 1's workers at 2-8 minutes 12/16/19/22/26/27/29
  (BL146: 12/16/19/23/28/30/33; the modern pros of style 1 14/18/22/29/32/33/36). The 6 style-1 games without a natural:
  2 with openings stuck on lost placements, 4 where the model's expand odds summed to half the old one's (median 0.24
  against 0.48) on Gary's own states, where on the pros' it is calibrated (3.3% against their 2.9%).
- **The workers' split (2026-10-26, #55).** Gary's opening economy trailed the pros' from the first seconds: the four
  starting workers boxed and sent to one mineral field (by 10 s mined 16 minerals, the pros 32), every worker sent to
  mine to the field closest to its Command Center whoever was on it; 100 minerals behind by 55 s, so the first depot
  went down at 64 s (pros 55 s) and the Command Center stood supply-blocked 15 s by 3:00 (idle 29-32 s, pros 13 s).
  Now the starting workers are clicked one at a time, each sent to its own field, and a worker sent to mine goes to
  the field with fewest on it (its order's target or where it stands), then the closest; every race. In 6 ladder
  games, mined (with what was spent) by 55 s 280 (206), by 90 s 566 (534). In games (BL148a+b, gt0.19dev against gz1,
  both with it: gt0.19dev's baseline): the Command Center idle by 3:00 26 s (32; pros 13), style 1's workers at 12:00
  42 (37) but at 2-4 minutes as before (12/16/19, pros 14/18/22); per style against SV147a+b: style 1's natural by 8:00
  89% (89%), a Factory 73% (66%; pros 88%); style 2's natural 50% (47%; 98%), a Starport 62% (50%; 69%); style 3's natural
  50% (25%; 67%). Results against SV147a+b +0.042 +- 0.112, +0.052 +- 0.122 (lost 36, 39; the Zerg has it too). Left:
  the opening still a worker or two behind by 2:00, and style 2's natural.
- **Production first, and the builder's walk (2026-10-26, #55).** Re-simulated, Gary's SCVs matched the pros' to 75 s
  (10) and stood there to 105 s (pros 12): its first depot begun 62 s and done 87 s (pros 55 and 80), and its queued
  units (decided, waiting for a busy producer or a depot on its way) held no money, so a decision taken after them spent
  first (a Refinery decided half a second after an SCV waiting for supply: the SCV waited 14 s more once the depot was
  up), and a parked build's walking builder held its whole cost against SCVs decided before it (12.7 s of the main
  Command Center's idle at 2:30-4:00). Now a new goal leaves the queued units' money alone and a queued unit decided
  before the parked build goes first: SCVs in 6 ladder games 9/10/11/12/13/15/17/20 at 60-240 s (before
  9/10/10/11/12/15/16.5/20, pros 9/10/11/12/14/16/18/22). Over 96 games (PF149a+b against BL148a+b): results -0.016
  +- 0.108 and +0.089 +- 0.112, lost 29 (36); the Command Center idle by 3:00 21-24 s (26-30); per style, style 1 a
  Factory by 8:00 81% (73%), a Starport 29% (16%); style 2 its natural 72% (50%; pros 98%), at 4.7 minutes (5.1). And a
  builder for another base sets out by its walk there (the straight line x 1.4 at the worker's speed, a race table), not a
  fixed 6 s of income: the natural's builder had set out 78 minerals short and walked 11 s more (placed at 182 s in
  style-1 games, the pros' begun at 175); over 6 ladder games the median natural begun 184 s (185.5), the decision or
  the money being later elsewhere. Not the gaps: supply blocks (re-simulated at 1-2/2-4/4-6 minutes Gary 18.5/0/12 s,
  the pros 15/11/3) but at 4-6 minutes; the dice's rare picks (10 decisions a minute at 2-6 minutes, 1.2 under 10%
  odds; the pros 12.8 decisions): the income is. Left: workers 1-2 behind at 2-4 minutes, 4 at 5:00.
- **Mining measured, new workers sent at once (2026-10-26, #55).** The re-simulator's snapshots now carry the engine's
  minerals and gas gathered (`mined`, `mined_gas`); the measure used before (in hand plus units begun) missed the SCVs
  in training and the paid queue, 40-140 minerals. With the same SCVs (6/8/12/16 at 0:30/1:00/2:00/3:00) Gary-T style 1
  had mined 158/342/798/1474, the modern pros of style 1 178/394/954/1666. Found: in Brood War a rally on a mineral field
  only walks the new worker there (openbw `rally_unit`: a Move); Gary's first command to a new SCV came 5.0 s after it
  was done (median of 143), the pros' 0.8 s (461; 60% within 1 s, a right-click on it alone). Now a worker within 8 s of
  being done, still on its rally's move, is idle to the mining routine (every race). Over 96 games (NW150a+b against
  PF149a+b, the Zerg with it too): style 1 mined 862/1546 by 2:00/3:00, its natural at 2.9 minutes (3.1; pros 2.7);
  style 2 played as style 2 in 84% (75%), its natural at 4.2 minutes (4.7; pros 3.2) in 78% (72%), its Factory at 3.0
  (3.1; 2.5); style 3's Starport 3.9 (4.1; 3.4). Results +0.057 +- 0.105 and -0.135 +- 0.141, lost 39 (29): kept,
  being the pros' mechanics. Not the gap: the scout (the pros' goes at a median 53 s, half at 46-55 s with 7-8 SCVs,
  and is back after 59 s; Gary's at 69 s, 72 s), the trips (first returns at 8.3-9.2 s and the second 6.7 s later for
  both). Then the game's first worker ordered before the split (the pros' at 0.21 s, Gary's 2.7 s; now 0.83 s) and three
  workers on a refinery, not five (its builder goes in unseen the moment it is done, and the gas task's box took two
  stacked miners: style 2 at 150-180 s waited at the refinery 59 SCV-s in 3 games, 110 before): over 96 games (GW151a+b
  against NW150a+b) -0.010 +- 0.129 and +0.068 +- 0.129, lost 32 (39), the gap at 2-4 minutes 0.22 and 0.23 (0.28,
  0.24); style 1's natural by 8:00 98% (91%; pros 98%), style 3 played as style 3 in 8 of 8 (6), style 2 mined
  842/1386 by 2:00/3:00 (838/1370; pros 986/1666), its natural 4.6 minutes in 72% (4.2, 78%: 32 games). Left of the
  mining gap, about 100 minerals by 2:00, small leaks of 10-20 each: the starting SCVs sent one at a time (the pros' four
  at 0.84 s at once, then re-split: 10 commands in 20 s), so the second SCV waits for its money to 17-18 s (pros 15.75);
  fields doubled while others are free (26-53 worker-s by 2:00, the engine's own re-routing); the parked builder idle at
  its spot; the scout a little longer away.
- **Workers on gas, a macro decision (2026-10-27, #55, gt0.20dev).** Style 2's natural came at 4.2-4.6 minutes (pros 3.2):
  on the pros' style-2 states the macro model's odds of expanding were right (2.8% a decision, the pros 3.1%), on
  Gary's at 150-270 s 1.76% (the pros' 6.72%), and with only the gas input set to the pros' 6.53%: Gary held 250-377 gas
  at 3:30-4:30 (pros 94-141). The pros mine the Factory's 100 gas and pull off it (gas mined by 150/180/210 s 104/108/
  188; half of them under 30 at 150-180 s); Gary's executor kept three on every refinery (48/200/356). Now the macro
  model decides the workers on gas: one more output (0-12), its label from the dataset's arrays with no re-simulation
  (the gas mined over the next 15 s: the gas in hand's change plus what was paid, buildings and add-ons when their
  count rises, units, research and upgrades when decided; over one worker's rate, at most three a finished gas
  building), equal to the engine's count in 98% of 873 windows of 29 modern games. runs/macro_exp/T_all_v2gas (the
  stylev2 recipe): modern held-out top-1 0.491 (0.493), gas exact 0.73, within one 0.88; on held-out modern pros per
  style its target follows theirs (style 2 at 120-240 s per 30 s 1.04/0.53/1.55/2.57, the pros 0.96/0.53/1.47/2.49: the
  pull-off by itself; styles 1 and 3 within 0.1 to 6 minutes). In play the macro asks it every 3 s and the executor
  matches it (up to three a building, over it one walking to gas sent back to mining); a model without the head keeps
  three a building. Over 96 paired games (GT152a+b against GW151a+b): style 2's gas 36/124/184, its natural at 3.6
  minutes in 100% (4.6 in 72%), a Starport 81% (59%; pros 69%); style 1 a Factory by 8:00 95% (73%; 88%); results
  +0.036 +- 0.123 and -0.010 +- 0.131, lost 28 (32). Adopted: gt1dev gt0.20dev (gastarget in place of stylev2). With it,
  the gas task's extra workers leave the selection by their portraits (a shift-click on a stacked one hit its
  neighbour and added it: five on gas).
- **The Zerg's drones on gas, a macro decision (2026-10-27, #55, #54, gz0.7dev).** The Zerg's TvZ macro model retrained
  with every game's style (v2) and the gas head (runs/macro_exp/Z_TvZ_v2gas, 1.8 minutes): modern held-out top-1 0.557
  (the deployed 0.554), gas exact 0.66, within one 0.76; on held-out modern pros of styles 0-3 its expected drones on gas
  within 0.1-0.3 of theirs per 30 s to 8:00 (style 0 at 180-210 s 2.85, the pros 2.88). Option zgastarget, and with a
  gas head the Zerg executor's floating-gas rule (drones off gas while gas is over 400 and over the minerals) is off: the
  model's job. eval/style_adherence.py --race Z judges the Zerg per style (its plans' rules label Gary-Z's games as they
  label the pros'): on gz1 (GT152a) its tech a minute late in style 0 (Lair 3.7 minutes, Spire 5.2, the first Mutalisk
  6.6; pros 2.9, 4.0, 5.3). 96 paired games, both against gt0.20dev (ZG153a+b against ZB153a+b): style 0 played as itself
  in 50% (38%), its first Extractor at 2.2 minutes (2.9; pros 2.0), its third Hatchery 4.5 (2.6; pros 4.4), a Spire by
  8:00 in 75% (56%; pros 100%); gas mined by 5:00 / 8:00 in style 0 496 / 1,840 (448 / 1,440; pros 840 / 2,624), style 2
  464 / 1,820 (424 / 1,440; pros 704 / 2,408), its second Extractor still at 5.1 minutes (pros 4.2). Worse: the
  hatchery-first styles opened pool first more (style 1 in 62% of games, 38%; style 4 played as itself 17%, 54%), and
  the gas it mines isn't spent (banked at 8 / 10 / 15 minutes 632 / 870 / 1,498, gz1dev 340 / 397 / 980; both bank
  2,000+ minerals by 15:00). The Terran's score +0.047 +- 0.082 (Gary-Z won 9, 18), the Zerg's gap +0.004 [-0.062,
  +0.086] (5-15 minutes -0.03, 15-20 +0.055): no measurable difference. In gz1dev on the fidelity rule (gz0.7dev). Why the
  openings flip, from a style-1 game's records and both models on its inputs (they agree on the pros' states: style 1's
  natural at 1-2 minutes 20% and 22%, the pros 18%): Gary-Z's 9 Overlord at 54.6 s leaves it at 9/9 to 81 s, and at 82 s
  it has 2 idle larvae, no eggs and 268 minerals (the pros 2 drones in eggs, 217), and the pros' history blended into its
  decided counts (option history) reads the natural a third done; on that state both models give the pool 11-19%. Gary-Z's
  style roll draws a seed's style by the all-era plan shares (style 4 7.0%, modern 1.4%), so 96 games told style 4 in 24.
- **Gary-Z's openings as its style (2026-10-27, #56, gz0.8dev).** With option history the macro model's "decided so far"
  inputs are the pros' mean (fading to its own over 12 minutes), so a decision not yet taken read as partly taken: at 1:22
  the natural a third decided, the pool next. Option ownbuilds makes the buildings, tech and expansions among them its
  own (the units' stay the pros', the drone feedback loop the history is for; ownsupply did the same for the overlords).
  On the style-1 game's inputs the pool went from 11-19% at 82 s to 0, the natural to 34-45% at 83-84 s, the pool after
  it. 96 paired games against gz0.7dev (OB154a+b against ZG153a+b): told style 1 it played style 1 in 38% of games (0%),
  style 4 75% (17%), style 6 50% (0%), style 0 50% (50%), pool-first style 2 62% (69%); the natural at 1.6-1.7 minutes in
  every hatchery-first style (pros 1.6); style 1's third Hatchery at 5.0 minutes in all its games (pros 5.9 in 71%), so
  38% played as style 0. The Terran's score +0.000 +- 0.082, the gap +0.008 [-0.051, +0.065] (20-25 minutes +0.056
  [+0.003, +0.086]). In gz1dev: gz0.8dev. The rest of the 9/9 wait is mining: Gary-Z's first Overlord at 58 s (quartiles
  57-60), the modern pros' 53 (53-54), #55.
- **Gary-Z's builds no longer hold its production (2026-10-27, #51, gz0.9dev).** It banked twice the pros' minerals
  (1,676 at 15:00, the pros 819; 3,550 at 20:00, 1,493) with 4 bases and 28 drones at 20:00 (7 and 42). From the
  records: 775 of its macro goals timed out in 96 games (30 s each, 4 minutes a game without production), 580 of them a
  build waiting behind the one parked build (the executor had one slot: one builder walking at a time, and a build goal
  held the macro while it waited). And the Lair: parked for its 100 gas, it wasn't among the decisions so far, so the gas
  head saw no Lair at 3:00, where pros pull off gas, set 0 drones on gas for 52 s, and the Lair timed out (its Lair at
  3.5-3.9 minutes, pros 2.9). Two options: parkmany, up to three builds parked at once (g.parked a list, parked_max;
  one by default, so gt1, gz1 and the dev manifests play as before, the parity hashes held), and gaswaits, the gas head
  reading the macro's waiting goal and parked decision as decided (from 181 s the head said 3 at 95-98% where it said
  0). 96 paired games against gz0.8dev (PG155a+b against OB154a+b): goals timed out 142, banked at 15:00 930 minerals,
  drones 36 (pros 37), the Lair at 3.0-3.3 minutes in every style (pros 2.9-3.1), style 0's second Extractor 4.7 (5.5;
  pros 4.2) and a Spire by 8:00 in 81% (56%; pros 100%), played as itself 62% (50%); style 2 as itself 31% (62%), style
  4's third Hatchery at 5.0 minutes (4.2; pros 3.7). The Terran's score -0.193 +- 0.078: Gary-Z won 22 games (11). The
  gap +0.063 [+0.007, +0.126], further: its macro part +0.129 (gas banked, 920 at 10-15 minutes against the pros' 499,
  a second Evolution Chamber, 138 supply at 20-30 minutes against 84), the fight part -0.040 [-0.107, +0.018]. In
  gz1dev (gz0.9dev): an execution leak and an input fixed; the gas it banks is the next thing (#57). TvZ is frozen
  here for the Protoss (#36): what's left is in the issues with the measure that closes each.
- **Gary plays Protoss (2026-10-27, #36, gp0.1).** gary/agent/protoss_executor.py over the shared executor and a crude
  `gp1` (docs/REFACTOR.md Phase 4 "Begun"): every matchup plays (tests/test_matchups.py: PvT, PvZ, PvP with workers at
  3:00 14-15), and the parity test holds a PvT game. The game's placement check holds a Pylon's power (beside the Nexus
  with no Pylon: 0 Gateway spots, 254 Pylon spots), so the plug places Pylons ahead of production and for power. Its
  macro model retrained with the gas head (runs/macro_exp/P_all_gas, every Protoss matchup: modern held-out top-1 0.478,
  the shared one's 0.482; gas exact 0.80). First 15-minute PvT against gt1 (Fighting Spirit, seed 4004): Pylon 0:31,
  Gateway 1:05, Cybernetics Core 2:04, the natural at 3:00, then Dragoons, Singularity Charge, a Robotics Facility and
  Reavers; by 12:00 62 Probes, 24 Dragoons and 11 Zealots trained, 28 units lost, mostly attacking under the army's
  commitments with the roles' rules (no Protoss role model). Shared code the third race found: messages naming an SCV
  for every race, unit names without the Protoss, and a unit trained from a building parked for its money and never
  unparked while its building was busy.
- **The Protoss's fights, styles and inputs (2026-10-27, #36, #54, gp0.1).** A Protoss response dataset
  (ingest/response_dataset.py --race P: 600 modern PvT and PvZ games to 30 minutes, 2.0M labelled units, no errors, 50
  minutes) and its role model (train/roles.py --decisions --move: validation accuracy 0.776, the Terran's 0.754), in
  gp1 through the shared fight layer with none of the Terran's rules. The race tables it needed: where each race's
  units shelter (one table for the dataset and play), the roles rules' ranges and flyers. Protoss styles by rules, as
  the Zerg's plans (taxonomy/label_all.py: the opening, the first tech by 8:00): PvT gateway first then robotics
  62.5% of modern games, nexus first then robotics 17.8%, gateway first then citadel 12.7%; PvZ gateway first then
  stargate 38.0%, forge first then stargate 37.8%, nexus first then stargate 9.5% (PvZ's ids from 20: one build per id
  in the shared model). The macro model with them and the gas head (runs/macro_exp/P_all_v2gas: top-1 0.480); read as
  the citadel style its Citadel odds at 2-4 minutes 2.4-3.6% against 0.3-0.4% (the pros of that style 5.7%); a style
  rolled by the catalogue's modern shares where no older table exists. tests/test_inputs.py on a PvT game (side A gp1):
  the critic compared in TvZ only (its belief model is TvZ's), the army rows built under the game's matchup; gp1 with
  seenall, unitcount, armyseen and its role model's extras as its data's: every block matches. In play it still loses:
  without an army early (ten probes lost to the first zerglings at 4:30 in PvZ, floating 1,000 gas after), two
  Gateways to 7:40 in PvT where the pros have three or four by 6:00, and its decisions at 5-12 minutes in PvZ 35%
  Probes and 5% Zealots against the pros' 25% and 18% at the same rate (13 a minute).
- **The first Protoss rounds, against the dev builds (2026-10-28, #36).** The league seats its sides by their manifests'
  races and judges each against its matchup's pros (eval/league.py, humanlike.py, gap_windows.py, attention.py,
  style_adherence.py --race P --matchup). 48 games each, ladder maps, 30 minutes, gp1 (gp0.1) as side A: against gt1
  (PV160a) it won 10 and lost 27; against gt1dev (PV161a) won 17, lost 10; against gz1dev (PZ161a) won 19, lost 2.
  Gary-P plays its styles as the pros do: PvT gateway-then-robotics as itself in 92% of games (its Core 2.4 minutes,
  pros 2.0; natural 3.5, second Gateway 5.0 and Robotics 4.1, the pros' 3.5, 4.9 and 4.2), PvZ forge-then-stargate in 97%
  (each timing within 0.4 minutes); its probes, bases, supply and army within about 10% of the pros' to 15:00. The
  dev builds were the weak side, and two shared faults were why: gz1dev's macro model was pinned to the TvZ checkpoint
  (zgastarget) and played PvZ with no Protoss unit among its inputs (a manifest's model can now be given per matchup),
  and a style was rolled where the race has no catalogue for the matchup (a TvZ style told in PvT, PvZ and ZvZ: no style
  there now, as the models learned those games). With both (paired on the same seeds): gz1dev in PvZ (PZ162a) 29 drones
  at 10:00 (18; pros 39), 87 supply at 15:00 (59; 102), its army 47 (32; 42), gas banked at 12:00 186 (907; 460), the
  Protoss's score -0.151 +- 0.124 (the Zerg won or led 20 of 48, 10); gt1dev in PvT (PV162a) 50 SCVs at 15:00 (40; pros
  51), its army 42 (29; 59), its gap 0.31 (0.36), the Protoss's score -0.062 +- 0.160. Left for the dev builds against a
  Protoss: their fights (gz1dev's role model is the TvZ Zerg's, gt1dev's PvT fights the roles' rules: response
  datasets for PvZ Zerg and PvT Terran), and gt1dev's army still half the pros' at 15:00.
- **The dev builds' fights against a Protoss (2026-10-28, #36, gt0.21dev, gz0.10dev).** Response datasets for the
  Terran's side of 600 modern PvT games (1.76M labelled units, 28% "other": siege and mines, most likely) and the
  Zerg's of 600 PvZ games (3.23M), and their role models (accuracy 0.707 and 0.754). A manifest's roles data can be
  given per matchup (pvzroles: the Zerg's PvZ data in PvZ, its TvZ data elsewhere); the Terran's goes in its "vs P"
  section (pvtroles), where the roles' rules played, its pinned TvZ role model cleared there. tests/test_inputs.py's
  known faults keyed by the side's race (the Terran is side B in PvT): every block matches in PvT, PvZ and TvZ. 48 paired
  games each against rounds 162: PvZ, the Protoss's score -0.031 +- 0.095, the Zerg's fight gap -0.077 [-0.202, +0.038]
  nearer (25-30 minutes -0.253 [-0.420, -0.083]); PvT, -0.016 +- 0.152, the Terran's fight gap +0.067 [-0.015, +0.143]
  further, no feature more than 0.2 sd: the pros' "other" role is carried out as nothing (#60). Both in the dev builds
  (learned in place of rules or another matchup's data, no game lost): gt1dev gt0.21dev, gz1dev gz0.10dev; TvZ unchanged.
- **One macro model per race, each matchup's fights by its own pros (2026-10-29, #54, #36, gz0.11dev, gt0.23dev,
  gp0.2).** The Zerg now plays one macro model in TvZ, PvZ and ZvZ, as the Terran and the Protoss do (allstyles:
  Z_all_v2all, every matchup's styles, the pros' history per style), in place of its TvZ model and the older shared
  one; 48 paired TvZ games against gz0.10dev, both against gt1dev (ZS169a against ZB169a, the baseline replayed: the
  style roll had changed): the Zerg's score -0.062 +- 0.107, not measurably different (zall, Z_all_v2gas: -0.078 +-
  0.076 over 96), its style played as told in 56% of games (48%: style 0 62% (38%), style 1 50% (44%), style 6 75%
  (75%)), the gap -0.018 [-0.104, +0.077], the fight part -0.059 [-0.091, +0.002]. zall's TvZ losses reviewed: its
  odds on the TvZ pros' own states are as calibrated as the TvZ model's (Lurker 0.043 against the pros' 0.035 at 15-20
  minutes, the TvZ model 0.041; the history tables match its decisions), so its excess lurkers (9.8 at 15-20 minutes,
  7.4, pros 3.2), scourge (5.8, 3.8, 2.9) and zerglings (25, 20, 14) come from Gary-Z's own states, not another
  matchup's data leaking in. (Queens are no measure: pros at 15-20 minutes have none in 90% of positions, the mean
  set by a few games with 20 or more.) The Terran's model with every matchup's styles (gt1dev+allstyles, TS169a against
  ZB169a): +0.115 +- 0.109, its styles played as before (standard bio 100%, Factory and Starport 75%); its second 48
  against gz0.11dev (TS170b against TB170b) +0.057 +- 0.110; over the 96 +0.086 +- 0.077, the gap -0.001 [-0.041,
  +0.040] (macro -0.009, fight +0.009), Factory and vultures played as told in 94% (94%): adopted (gt1dev gt0.24dev),
  so the Terran plays a style in PvT and TvT too. Both critics read the old models' style columns (the Terran's 421
  features, its view 441 now; the Zerg's 431, 451), and train/value.py built its view from the race's older shared
  model, not the dev build's (now --manifest, default gt1dev or gz1dev). Retrained from the league's games since 10-23
  (runs/value/TvZ_T_20261028-233401, TvZ_Z_20261028-234955; the first epoch kept again): held out, the Terran's win AUC
  on Gary's games 0.867 (0.90 before), the pros' 0.684 (0.68), net60 25.0% (33%), net180 22.6% (35.4%), the discounted
  head 32.1% (42%); the Zerg's 0.916 (0.90), 0.675, net60 19.9% (24.9%), net180 16.7% (27.7%), discounted 24.5% (38%).
  Weaker net heads on a held-out split that now holds the 30-minute dev rounds (net180's sd 2,092); the pairs read the
  discounted head and the win logit. The mirrors' role models (mirrorroles), 96 paired games each, side A of the
  mirror against the same manifest: TvT (TR168a+b against TT168a+b) -0.029 +- 0.091, the fight gap -0.193 [-0.274,
  -0.049] nearer (10-15 minutes -0.493, 15-20 -0.302, 20-25 -0.316), the whole gap -0.056; ZvZ +0.016 +- 0.068, the
  fight gap +0.021 [-0.010, +0.057]; PvP -0.049 +- 0.098, +0.001 [-0.071, +0.093]. All three adopted: TvT on its
  fights, ZvZ and PvP so every matchup plays by its own pros' role model, as the macro (gt1dev gt0.23dev, gz1dev
  gz0.11dev, gp1 gp0.2; the Protoss's PvT and PvZ still one model over both). eval/style_adherence.py judges every
  matchup's styles now (taxonomy/label_all.py's plans; --side in a mirror).
- **The Protoss's PvT and PvZ fights apart (2026-10-29, #36, gp0.3).** The Protoss's one role model over PvT and PvZ was
  a leftover of its order (built as the third race, before the other races' role models went per matchup), so each
  now has its own: response datasets of the Protoss's side of 600 modern PvT games (1.78M labelled units) and 600 PvZ
  games (2.93M), no errors, and their role models (validation accuracy 0.757 and 0.795; the one over both 0.776).
  96 paired games each against gp0.2, the baselines replayed (gt1dev and gz1dev had changed): PvT against gt1dev
  (QV170a+b against PV170a+b) +0.000 +- 0.077, the fight gap +0.044 [-0.039, +0.096], the whole gap -0.007; PvZ against
  gz1dev (QZ170a+b against PZ170a+b) -0.021 +- 0.067, the fight gap -0.006 [-0.064, +0.058], the whole gap +0.019. No
  measurable difference either way; adopted as the mirrors were, so every race fights every matchup by that
  matchup's pros (gp1 gp0.3: its roles data per matchup, no shared fallback).
- **The Protoss's macro model with every matchup's styles (2026-10-29, #54, gp0.4).** P_all_v2all (allstyles, the PvP
  plans among its styles) in place of P_all_v2gas, which knew the PvT and PvZ plans only: in PvP it was told no style.
  96 paired games each against gp0.3: PvT against gt1dev (AV171a+b against QV170a+b) -0.010 +- 0.091, the gap +0.014
  [-0.019, +0.071]; PvZ against gz1dev (AZ171a+b against QZ170a+b) -0.005 +- 0.074, -0.021 [-0.062, +0.020]; PvP against
  gp1 (AP171a+b against PR168a+b) +0.143 +- 0.090, the macro gap nearer at 5-10 minutes (-0.068 [-0.096, -0.035]) but
  further over the whole game (+0.097 [+0.023, +0.166]). Its style as told (eval/style_adherence.py): PvT robotics
  first 93% (95%), nexus first 79% (79%), citadel first 50% (12%); PvZ gateway first 94% (88%), forge first 84% (88%),
  nexus first 88% (62%), forge then citadel 38% (25%); PvP robotics first 91%, nexus first 75%, citadel first 19% (it
  goes robotics: citadel by 8:00 in 41% of games, the pros' 100%). Adopted: one macro model per race, every
  matchup's styles. style_adherence.py read a mirror's told style by the replay's player id, not the game slot its
  records carry, so a side out of slot 0 read as told none; it reads the side's slot from its trace now.
- **Gary-Z's own decision history (2026-10-30, gz0.12dev).** The pros' history in the Zerg's macro inputs (its "decided
  so far" the pros' mean per style, fading to its own over 12 minutes) was scripted for a feedback loop of its own
  drones (60-70% of its decisions at 6:00-7:30, before the dice decoder and the queue of waiting decisions) and broke
  the rule that inputs in play are counted as the data counts them; tagged a stop-gap (AGENTS.md). Off (ownhist) in 96
  paired games against gz0.11dev, both against gt1dev (HO172a+b against HB172a+TS170b): drones 27% of its decisions at
  6:00-7:30 (26% with it, the pros 17-24%), 24% at 7:30-10 (21%), workers at 12:30 30.9 (31.5); the Zerg's score +0.039
  +- 0.092, the macro gap -0.022 [-0.142, +0.094] (10-15 minutes +0.051 [+0.013, +0.081] further, 20-30 nearer). The
  loop didn't come back: gz1dev reads its own history (gz0.12dev), and ownbuilds, its exception, went with it. gz1 keeps
  it until gz1dev replaces it; no training fix (noised or dropped history) needed now.
- **Gary-P's first Corsair: idle production as macro inputs (2026-11-04, option idlemacro, not adopted; #16).** Gary-P's
  first Corsair is ordered 0.75 minutes after the pros' (PvZ, PL221a against 1,856 modern pros of the Stargate-first
  plans on the ladder maps; each item's first order): Cybernetics Core to Stargate 59 s (the pros 45), Stargate to Corsair
  64 s (49: the pros train it within 5 s of the Stargate's 44). The Stargate was rarely blocked (a spot not found in 4
  of 48 games). The macro model underrated the moment: with a Stargate finished and no Corsair, the pros take one at 41%
  of their decisions (held-out modern games, 362 decisions), P_all_v2arch gave it 22% (the PvZ model 18%; 33% against
  23% on its training games, so underfit, not era). An input for it, the idle production buildings by type (finished
  ones less the units in production that they make, from the unit counts the model reads: gary/policy/macro.py
  idle_table, train/macro.py --idle; none for the Zerg), with 10 epochs: held out 49.6% top-1, 41.2% non-routine
  (P_all_v2arch 47.8%, 38.9%; 10 epochs without the input 48.7%, 40.2%), the first Corsair 33% (28% without). The
  inputs test holds (the placement's enemy most seen joins enemy in sight as intended: read 8-10 s later, the replay's
  above play's in 5 of its 6 moments off). In play (PL222a against PL221a, 48 PvZ games to 12 minutes) its odds there
  rose (a mean 0.31, 0.26) but the gap didn't close: Stargate to Corsair 67 s (64), the first Corsair 6.03 minutes
  (6.22); the gap score 0.26 both; plays its style as told 69% and 62% (81%, 72%; 16 and 32 games). What holds it is
  after the decision: 2-3 macro decisions after the Stargate is done, then the Corsair decided waits a median 7.3 s
  for its order, mostly for money (10.5 s when the minerals less what is kept for parked builds, a Photon Cannon's
  mostly, don't cover it, two thirds of the games; 5.4 s when they do), the hands free meanwhile (the arbiter's trace:
  no macro wait). At the Stargate's finish Gary-P has the pros' Probes (30) and less in the bank (138 minerals, the pros
  223). Next: where its minerals go before the Stargate (the parked cannons' money against the pros' spending).
- **Gary-P saves for its first Corsair: the buildings' times as macro inputs (2026-11-04, gp0.24dev, option coming;
  #16).** Where its minerals went: while the Stargate builds Gary-P spends on buildings and upgrades what the pros do
  (452 minerals, the pros 440: each item's first order, Stargate-first plans, PL221a against 1,856 modern pros); after it
  is done and before the Corsair it spends 242 (the pros 42: Photon Cannons 73, Pylons 52, a Gateway 36), and orders the
  Corsair a median 20 s after the finish, within 10 s in 3% of the games (the pros 5 s, 88%). The pros save as it nears
  done: with the Stargate 40-45 s into its 44, their next decision is the Corsair in 31% of the states (in 5 s), 63% at
  45-50 s, under 1% before 30 s. The model couldn't see that (its counts tell a Stargate building, not how far), and
  in play a unit whose building isn't done was set aside. An input for it: how long each producer or tech building's
  longest-building unfinished one has been building (gary/policy/macro.py coming_table and building_times, from the
  starts and finishes its own counts show in the replays, from its first look at the building in play; train/macro.py
  --coming), and a unit decided while what it needs is being built waits for it, queued with its money kept as for a
  busy producer (agent/macro.py plan; only with a model that has the input). Timed first at the build commands, a Gateway
  placed again after its Probe stopped counted from its first order (69 s where play's had built 14): from the counts,
  each building's longest time is its build time within 2 s. P_all_v2coming10 (with idle_table's input, 10 epochs): held
  out 49.99% top-1, 42.0% non-routine (P_all_v2idle10 49.57%, 41.2%); the Corsair's odds by the Stargate's time 0.00 to
  25 s, 0.16 at 35-40, 0.28 at 40-45, 0.36 at 45-50 (the pros 0.08, 0.37, 0.72; P_all_v2arch 0.11-0.16 throughout), a
  Zealot's by the first Gateway's as the pros' (0.30 at 30-35 s, 0.29). The inputs test now compares the idle and the
  new inputs too (their blocks had been left out): 0% off; one game's Pylons (two or three decided within 4 s, placed a
  builder at a time 5 s apart, counted from the decision by pendown) put own all and decided at 21% off, not in the next
  game nor the round (bursts of three 0.35 a game, 0.44 before). In play (PL223a against PL221a, 48 PvZ games to 12
  minutes, the same seeds): the first Corsair within 10 s of the Stargate's finish in 47% of the games (3%), 13 s after
  it (20), 141 minerals spent in between (242); Stargate to Corsair 57 s (64, the pros 49); the first Zealot trained 50 s
  after the first Gateway's placement (62). The first Corsair still comes at 6.23 minutes (6.22, the pros 5.47): the
  forge-first opening's first Gateway later (23 of 48 paired games later, 10 earlier; the first cannon sooner in 24, later
  in 11), the Core decided 4 s later after it and ordered 14 s after its decision in both rounds. Gap score 0.27 (0.26),
  styles as told 81% and 69% (81%, 72%), won 1 (0). Adopted for fidelity. Next: the Core's 14 s from decision to order
  and the forge-first opening's order.
- **A building waits for what it needs too (2026-11-04, gp0.25dev, option comingbuild; #16).** In the forge-first,
  Stargate-first opening (PvZ) Gary-P ordered its Cybernetics Core 33 s after its first Gateway's finish, the pros 12 s
  (each step's first order, 990 modern pros against PL223a: Forge 1.56 minutes, the pros 1.52; Nexus 2.43, 2.25; cannon
  2.65, 2.37; Gateway 3.12, 2.75; Assimilator 3.43, 3.12; Core 4.35, 3.59; Stargate 5.28, 4.35; Corsair 6.10, 5.18). The
  model has the pros' timing (the Core's odds 35-40 s into the Gateway's 38: 0.22, the pros' share 0.23), but a
  building whose requirement wasn't done was set aside, as units were before coming. With comingbuild it is held as the
  macro's goal until that is done (macro.py plan). In play (PL224a against PL223a, 48 PvZ games to 12 minutes, the same
  seeds): the forge-first Gateway to Core 56 s (74, the pros 50), Core to Stargate 52 s (60, the pros 45), the Stargate
  5.00 minutes (5.31), the first Corsair 5.98 (6.23, the pros 5.47); held: the Core a median 21.5 s from its decision to
  its order (the Gateway's last seconds, then the money and the walk), the Stargate 12.5 s, cannons waiting for the Forge
  32 s (6 decisions), none never ordered. Style 21 played as told 78% (69%), style 20 81% (81%); gap score 0.27 both;
  won 1, lost 1 (1, 0). Adopted for fidelity. Next: a decided building's order lag (money and the walk; the Core's 14 s).
- **A parked build's turn by its decision (2026-11-04, a bug fix in gp1dev and every race's macro; #16, #55).** The
  Core's 14 s from decision to placement is the walk-ahead, not a lag: a decided building's worker sets out while its
  money comes, and the replays time Gary's buildings at the placement as the pros'. The forge-first opening's delay
  starts at the first Pylon instead: placed at 57 s, the pros 47 (2,499 modern PvZ pros; the first Forge or Gateway 94
  s, 84), mining only 1-3.5 s behind in the first 50 s (re-simulated, mined minerals' levels). A unit queued for a busy
  building may take a parked build's money only if the build was decided after it (#55), and that was read from the
  build task's start, which a resumed walk sets again: Gary-P's Pylon at the natural, decided at 27 s and resumed there
  at 48, looked newer than a Probe decided at 35, which took its money; the Pylon came at 60. Now by the decision's time
  (agent/macro.py, the task's data "decided"). Parity unchanged. In PL225a (48 PvZ games, PL224a's seeds): a Probe
  decided after the first Pylon trained before it in 0 games (39 of 48), the first Pylon at 51 s (58; quartiles 50-53,
  55-59), the first Forge or Gateway 91 s (94), the forge-first first Corsair 5.80 minutes (5.97), every first
  Corsair 5.88 (5.98); styles as told 81% and 81% (81%, 78%), gap score 0.28 (0.27).
- **A goal saved for kept (2026-11-07, gp0.26dev, option savecoming; #16).** The forge-first natural Nexus came at 2:29
  (placed, PL225a), the pros' at 2:15 (990 modern PvZ pros: Forge 91 s, Nexus 135, first cannon 143, second Pylon 175;
  Gary-P 92, 149, 157, 145). Decided at a median 109 s with 92 minerals, it waited for its money as the macro's goal,
  and a goal not carried out in 30 s is dropped: 6 expands of 48 games were given up with 184-270 minerals and decided
  again ~25 s later, where the pros save 35-45 s for it. With savecoming a goal whose missing minerals its workers mine
  within the 30 s is on its way, kept twice as long as for a Pylon warping in (agent/macro.py carry_out; any race). In
  PL226a (PL225a's seeds): expands given up at the timeout 0 (6), the forge-first Nexus at 146 s (149; quartiles
  141-164, 142-164), every game graded as before, gap score 0.27 (0.28). Adopted. What still holds it is the order:
  Gary-P puts its second Pylon before the Nexus in 46% of these games (the pros 15%) and a cannon in 23% (29%), and its
  late Nexuses (19% after 2:50) all follow a Pylon and one or two cannons decided at 1:40-2:05. The macro model is
  calibrated there (held-out pros' states after the Forge, one Pylon: the Pylon next 0.049, its odds 0.039), but on
  Gary-P's states it gives the Pylon 0.072: it is asked again a moment after each decision, its seconds-since-the-last-
  decision input 0 (the pros' states 7.6 s), and with that input and the decisions so far set to the pros' means the
  odds are 0.055 and 0.056. Pace alone (option pace: the next look when the timing head says the pros' next decision
  comes; PL227a, the same seeds) made it worse: the second Pylon before the Nexus in 65% (46%), the Nexus at 2.58
  minutes (2.48), the bank at 10:00 409 minerals (220, the pros 616), Probes 40.3 (41.2, the pros 44.7); not adopted.
  The seconds-since input was not the cause: over the rolls between the first Pylon and the expand (6.7 a game) the
  Pylon's odds sum to 0.20 (from the records' top five), the pros' share 0.15, so most early Pylons are the model's own
  draws. Of the 14 second Pylons before the Nexus in PL226a, 9 were drawn at 92-103 s at 11-12/17 supply, 4 were made
  by the executor for a Forge at a base with no Pylon (each building's base is its own die: the first Pylon drawn at the
  main at 5-27% and the Forge at the natural at 80%, or the Forge at the main at 1%), 1 came after the expand.
- **A parked build leaves the queued units' money (2026-11-07, a bug fix in every race's executor; #16, #55).** Gary-P's
  forge-first path loses about 8 s at each step after the one before finishes (each step's order after its requirement's
  finish, PL226a against the pros: the Core 25 s, 12; the Stargate 15 s, 9; the first Corsair 14 s, 6). The first
  Corsair, decided as its Stargate warped in and queued, waited while a cannon and a Citadel of Adun decided after it
  were placed with its money (one game: decided at 6:10, trained at 6:27). A new goal leaves alone the money of the units
  queued before it (#55), but a parked build, its worker walking, resumed on the money less the reserved and the
  earlier parked builds only. Now less the units queued before its decision too (executor.py _resume_one,
  macro.py queued_before). Parity recorded again (a TvT and a PvT game differ). In PL228a (PL226a's seeds, 48 PvZ
  games): buildings placed after a waiting unit's decision and before it trained 17.3 a game (22.4; the count takes in
  units waiting for a busy producer with money for both), units decided to trained a median 6.1 s (6.4), the first
  Corsair 8.9 s (9.1); 24 of the 32 forge-first Stargates placed at the same moment, the other 8 moved -62 to +58 s
  (mean +2 s); gap score 0.29 (0.27), graded alike (won 1).
- **A checkpoint after the placement work (2026-11-11).** About 25 changes had landed under #16 since 2026-11-01, each
  judged on its own measure, none of it played by a person or held against the playing builds: the last human game was
  game 4 (2026-10-19), the live path had not run since the one-Gary refactor (2026-10-20), and the playing builds
  stood at gt0.11, gz0.4 and gp0.7 while their dev builds were 20 versions on. The entries below are that checkpoint:
  the placement models checked in the two matchups left, the live path, the playing builds' inputs, the paired
  score's own tool, and where each dev build stands against its playing build.
- **The Terran's placement in TvT and PvT, checked in games (2026-11-11; #16).** The models of 2026-11-09 for those
  matchups had not been played. 16 games of 12 minutes each on the ladder maps (TT245a and, with the fix below, TT246a,
  gt1dev against itself: the latter's numbers here; PT245a, gp1dev against gt1dev), Gary-T's first buildings against 60 modern pro games of the matchup (eval/placement.py: the
  base by the nearest of the player's town halls; share by the natural, the pros' after). TvT: the first Barracks 81%
  (60%; the main in every game before the model), the second depot 12% (12%), the Academy 12% (15%), the Armory 7%
  (11%), the first Factory 31% (7%), the first Starport 7% (21%), the Bunker 85% (96%; one in 81% of games, the pros
  38%). PvT: the first depot 12% (3%), the second 31% (23%), the first Factory 6% (7%), the Engineering Bay 31% (21%),
  the first turret 69% (68%), the second 56% (42%), the Bunker 83% (94%), the Armory 7% (46%), the first Barracks 75%
  (27%). The model decides in both, with no crash and, on the Terran's side in PvT, no build dropped. Two things off the
  pros': the first Comsat goes on the natural's Command Center (TvT 80%, the pros 28%; PvT 64%, 41%), which is the
  executor's choice of Command Center, not the model's; and the first Barracks in PvT. The model's odds for it at the
  decision are the pros' (the main 63-65%, drawn there in 9 of 16 games), but its base is drawn again as it builds,
  19-35 s later (1:17-1:28 in the three games read), and by then the odds have moved to the natural (40-57%): to the
  model a first Barracks that late reads as the openings that put it there. So what is off is when Gary-T's first
  Barracks starts in PvT, not where the model puts it. Neither is chased now.
- **A builder walled in by the building it made (2026-11-11, a bug fix of the hands in every build: gt0.12, gz0.5,
  gp0.8, gt0.32dev, gz0.21dev, gp0.29dev).** TT245a's builds dropped because "its SCV wouldn't walk to the base" were
  21 in 3 games, 17 of them in one (TZ244a: 10 in 9 of 48). There a Supply Depot on a pro's tile by a cliff at Fighting
  Spirit's natural left its SCV in a one-tile pocket between the depot and the cliff; every expansion after took that
  SCV, the nearest free one, sent it three times and gave up, from 3:48 to 9:25, and the natural came at 9:54. Now a
  worker that never left where it was first sent again is set aside (g.stuck, executor.py free_worker): no builder
  while it stands there, sent to mine only every two minutes (freed, it goes and is a builder again). TT246a on the
  same seeds: 3 such drops in 3 games, the second Command Center by 5:00 in 32 of 32 player-games (31), that game's
  natural at 4:22. The SCV is still walled in, and one build is lost finding that out: where a builder stands when its
  building is done isn't chosen (#16).
- **The live path brought up to the current Gary (2026-11-11; #24).** gary/scr_env.py's ScrGame had none of what the
  layers have asked of the game since the refactor: terrain(), regions(), unit_type_info(), type_select(), the map's
  hash, and three unit fields (ammo, ammo_max, stim: Gary-P's rearm read u["ammo"] and would have stopped the game).
  A live Gary would have played without the map analysis, the terrain inputs of its role and macro models, the pros'
  tiles and the map as a model input, and only for the Terran and the Zerg. Now ScrGame finds the live map among the
  map files Gary has (find_map: the same size and mineral fields; the ladder maps, the tests' fixtures, GARY_LIVE_MAPS,
  or --map) and opens it headless beside the live game, never stepped, for everything about the map that doesn't
  change; type_select is answered from the observation; gary.play --live plays the Protoss too (--protoss; the minute
  report in the race's own units) and says which map file it found. The bridge's observation sends the three fields
  (scr_profile.h: INFERRED offsets, where BW 1.16's unit struct has them, as every pinned field so far; ammo_max
  without the capacity upgrades), rebuilt, its offline tests passing. tests/test_live.py (new, a minute) plays each
  race's dev build for four minutes through play_live on a stand-in for the bridge, a headless game that answers only
  the bridge's requests, as a bridge built before the new fields would: the map found, its hash and terrain the
  headless game's, each race's opening played, the ctrl+click's selection OpenBW's. What no test here can show is the
  client itself: the next LAN game is that check, and tools/parity.py on its replay the check of the three fields.
- **The playing builds' inputs as their data counts them (2026-11-11, gt0.12, gz0.5).** tests/test_inputs.py on the
  playing builds (GARY_TEST_T=gt1 GARY_TEST_Z=gz1) failed where the dev builds had been fixed since 2026-10-25: Gary-T's
  macro model's own units off at 24% of the moments, its decisions so far 27% (the critic's the same), its army model's
  own units 72% and army supply 26%; Gary-Z's enemy units most seen 37%, and its role model's hidden enemies' HP read
  as 0 where its data has them full. gp1's side showed nothing (GARY_TEST_T=gp1). The dev builds' input options are
  folded into the playing builds (gt1: widespot, seenall, armyseen, builtcount, unitcount, pendown; gz1: seenall,
  zfullhp), on that check and not on rounds (AGENTS.md); the test passes on both (214 moments). Not folded: gz1's eggs,
  builtcount and pendown, which the test can't hold apart there (its own units are under #50's known fault, its
  decisions so far the pros' history), and the pros' history itself, which stays until gz1dev replaces gz1
  (AGENTS.md). Parity recorded again. The answers to lurkers and mutalisks (AGENTS.md) can now be measured off with
  the model seeing what it saw.
- **The paired score's own tool, and the critics' grade regraded (2026-11-11; #63).** Every verdict here rests on the
  paired score of two rounds, and no script computed it: eval/paired.py (new) pairs the games of rounds B and A by
  map and seed and prints the mean difference with its 90% interval (resampled), the spread of the differences and
  what 96 games resolve with it (it reproduces ownhist's +0.039 and nobank's -0.203). A game at time is graded by
  supply (eval/league.py: 0.75, 0.5, 0.25) or by the critics (#63: the side's critic's win odds over the last minute,
  or both sides' critics, read from the replay as their training games are and kept beside the round). Eleven past
  TvZ pairs regraded, no games played (t: the mean over its standard error; supply, the side's critic, both critics):

  | Pair | Games | Supply | Critic | Critics | Spread: supply, critics |
  |---|---|---|---|---|---|
  | ownsupply (ZO110a, ZD110a) | 48 | -0.286, t -4.81 | -0.382, -4.59 | -0.422, -5.41 | 0.41, 0.54 |
  | nobank (NB70a, Q60a) | 48 | -0.203, -3.25 | -0.314, -4.29 | -0.236, -3.43 | 0.43, 0.48 |
  | the static guard off (NG70a+b, Q60a+Q70b) | 96 | -0.062, -2.81 | -0.089, -2.87 | -0.078, -2.69 | 0.22, 0.29 |
  | rl1 (R50a+b, D50a+b) | 96 | +0.089, +1.91 | +0.156, +2.76 | +0.125, +2.36 | 0.45, 0.52 |
  | nocaps (NC70a, Q60a) | 48 | -0.109, -1.41 | -0.134, -1.63 | -0.123, -1.46 | 0.54, 0.58 |
  | noscvcap (NS70a, Q60a) | 48 | -0.047, -0.90 | -0.079, -1.25 | -0.064, -1.07 | 0.36, 0.41 |
  | dice (DC100a+b, DV90a+b) | 95 | +0.058, +1.37 | -0.001, -0.03 | -0.026, -0.51 | 0.41, 0.50 |
  | seenall, the Zerg's (ZS140a+b, ZB140a+b) | 96 | +0.042, +1.32 | +0.031, +0.69 | +0.055, +1.38 | 0.31, 0.39 |
  | ownhist, the Zerg's (HO172a+b, HB172a+TS170b) | 96 | +0.039, +0.83 | +0.063, +1.06 | +0.068, +1.20 | 0.46, 0.55 |
  | zfullhp, the Zerg's (ZH142a+b, LB141a+b) | 96 | -0.029, -0.90 | -0.053, -1.22 | -0.051, -1.27 | 0.31, 0.40 |
  | fightrules, the Zerg's (FT179a+b, BT179a+b) | 96 | +0.010, +0.34 | -0.002, -0.04 | +0.005, +0.13 | 0.30, 0.36 |

  The critics' grade doesn't shrink what a round resolves: its spread is larger in every pair (by a tenth to a third),
  since the critics read most games at time as all but decided (odds near 0 or 1) where the supply grade keeps them
  between 0.25 and 0.75. In its own spread a real difference stands a little further out: over the six pairs with a
  known effect t is 15% larger by the side's critic and 9% by both (a third and a fifth more games' worth), and the
  four nulls stay null under each. That is a small gain bought with a grade tied to a critic's version, so by #63's own
  rule (adopt only if the minimum detectable effect is smaller) the league's grade stays the supply's; eval/paired.py
  prints both, as a second reading. Two things the critics see that supply doesn't: the level (in the dice pair the
  Terran dev build scores 0.38-0.43 by supply and 0.27-0.29 by the critics: many of supply's even games are the
  Zerg's to the critics), and one lean the other way (dice: +0.058 by supply, -0.026 by both critics, neither
  measurable). And the spread itself differs by pairing: 96 games resolve +-0.037 (the static guard's pair) to +-0.090
  (nocaps's) by supply, +-0.05 in three of the eleven, so a round's minimum detectable effect is its own pairing's
  (AGENTS.md).
- **Where each dev build stands against its playing build (2026-11-11; the checkpoint's status rounds).** None had
  been held against its playing build since gt0.18dev and gp0.4dev. Five rounds of 48 games (the ladder maps, seeds
  4004-4009, 30 minutes): each dev build and its playing build against the same opponent, paired by map and seed
  (eval/paired.py). Written before them: the Terran's dev build well below gt1 (gt0.18dev won 12 and lost 28 of 96
  against gz1), the other two unknown (the Protoss's last reading -0.068 in PvZ, at gp0.4dev); 48 pairs resolve about
  +-0.09 of the paired score.

  | Race, against | Plays: won, lost, at time (ahead, even, behind) | Dev build | Dev - plays, paired | Decided |
  |---|---|---|---|---|
  | Terran, gz1 (BT247a, DT247a) | 27, 2, 19 (9, 7, 3) | 7, 9, 32 (9, 15, 8) | -0.307 [-0.401, -0.208], t -5.15 | 60%, 33% |
  | Zerg, gt1 (BT247a, DZ247a) | 2, 27, 19 (3, 7, 9) | 1, 36, 11 (6, 4, 1) | -0.047 [-0.135, +0.042], t -0.85 | 60%, 77% |
  | Protoss, gz1dev (BP247a, DP247a) | 31, 0, 17 (4, 4, 9) | 13, 1, 34 (15, 11, 8) | -0.135 [-0.229, -0.042], t -2.41 | 65%, 29% |

  By both critics, the second reading: the Terran -0.414 [-0.526, -0.302], the Zerg -0.080 [-0.184, +0.021]. Each
  side's gap to the modern pros of its matchup per five minutes (eval/gap_windows.py; the playing build's, then the
  dev build's; lower is nearer; * where the difference's 90% interval is clear of zero):

  | Gap | 0-5 | 5-10 | 10-15 | 15-20 | 20-25 | 25-30 |
  |---|---|---|---|---|---|---|
  | Terran | 0.253, 0.169* | 0.256, 0.249 | 0.402, 0.253* | 0.419, 0.308* | 0.395, 0.327* | 0.549, 0.508 |
  | Zerg | 0.229, 0.272* | 0.339, 0.303* | 0.414, 0.439 | 0.486, 0.509 | 0.407, 0.512* | 0.681, 0.785* |
  | Protoss | 0.185, 0.262* | 0.246, 0.221 | 0.244, 0.265 | 0.293, 0.305 | 0.318, 0.348 | 0.389, 0.360 |

  No dev build replaces its playing build. The Terran's is as expected in results and is the nearer to the pros by a
  quarter to a third in four of the six windows: fidelity and results part there, which is the promotion rule's own
  question (AGENTS.md: gt1dev replaces gt1 when it beats it in 96 paired games, while gt1 keeps the selector's style
  and the stop-gaps that win against gz1), left to be decided. The Protoss's dev build is no nearer the pros than
  gp1 (further in the opening) and 0.135 below it; the Zerg's is not measurably apart from gz1 in the score at 48
  games (the Terran won 36 of its games for 27, its games at time graded better), further from the pros in the
  opening and after 20:00, nearer at 5-10 minutes. What the Terran's and the Protoss's share: they stop ending games
  (decided 33% and 29% for 60% and 65%, a game's last minute 26.7 and 26.6 for 21.1 and 22.4). Of gp1's 31 wins
  gp1dev won 11, was ahead at time in 10 and even in 4, so most of its 0.135 is leads not ended; of gt1's 27 wins
  gt1dev won 5, was ahead in 5, even in 6, behind in 6 and lost 5, so there it is more than that. The dev builds
  play without the hunt (unscripted), the rule that ends a won game, and no learned layer has that job (AGENTS.md, the
  hunt's entry): the likely cause, not measured here. One thing about the measure: gap_windows' last line ("all")
  pools every minute's rows, so of two arms the one with longer games is read on later minutes (30% and 32% of the
  dev builds' rows are past 20:00, 22% and 21% of the playing builds'): it read gt1dev +0.111 further where four of
  its six windows are nearer. Two versions whose games differ in length are compared by the windows (its docstring
  says so now).
- **The Protoss's critics trained again, and the critic test's false alarm (2026-11-11).** tests/test_value.py had
  failed since gp0.24dev (2026-11-04): that build's macro model widened Gary-P's view (388 inputs with the critic's
  own; the critics of 2026-11-01 read 374), so gp1dev's critics couldn't read its games. Trained again for PvZ, PvT
  and PvP (python -m train.value --matchup M --race P, 2,000 league games each): held-out win AUC on the pros' games
  0.625, 0.669 and 0.643, on Gary's 0.899, 0.885 and 0.883. The test stops at its first failure, and behind that one
  stood a second, a false alarm: it compared the saved spec's dict with the view's, and the six Terran and Zerg
  critics, saved before the spec had its `idle` and `coming` fields (empty for those races), failed it while reading
  the same 441 and 451 inputs feature for feature. The test now reads the saved spec as the code does
  (FeatureSpec(**spec)) and names the critic; all nine critics pass.
- **gp1dev judged for promotion under the new rule: not yet (2026-11-11, gp0.32dev against gp0.11, 96 paired games).**
  The promotion rule changed today (AGENTS.md): a dev build replaces the playing build when it is nearer the pros, or as
  near, in every time window and not measurably worse in 96 paired games; it need not win more. gp1dev's second 48
  (DP252b against BP252b, seeds 4010 on, both arms with the day's fixes; the first 48 predate the hands fix of the
  entry below, which both arms got alike) made the 96 with DP252a and BP252a, against gz1dev:

  | | gp1 (BP252a+b) | gp1dev (DP252a+b) | B - A, 90% interval |
  |---|---|---|---|
  | paired score by supply, 96 games | 0.656 | 0.693 | +0.036 [-0.036, +0.109]: passes (2) |
  | ...the second 48 alone | 0.531 | 0.635 | +0.104 [+0.000, +0.208] |
  | gap to the pros, 0-5 min | 0.184 | 0.241 | +0.057 [+0.039, +0.096], further |
  | 5-10 | 0.302 | 0.224 | -0.079 [-0.127, -0.003], nearer |
  | 10-15 | 0.260 | 0.254 | -0.006 |
  | 15-20 | 0.239 | 0.285 | +0.046 [+0.003, +0.083], further |
  | 20-25 | 0.305 | 0.389 | +0.083 [+0.005, +0.133], further |
  | 25-30 | 0.446 | 0.404 | -0.042 |

  Further in three windows, so (1) fails. By feature group it is the macro features (further at 0-5 and 15-30); on the
  fight features gp1dev is nearer from 15 minutes on. Per feature, the windows that fail (the standardized gap to the
  modern PvZ pros, gp1's then gp1dev's): at 0-5 minutes the army standing still (0.75 and 2.28: 69% of its fighters
  standing against the pros' 16%, gp1's 33%), workers off mining for 3 s or more (0.36 and 1.20), gas banked (2.8
  against the pros' 8.7); not the build: per style (eval/style_adherence.py) gp1dev plays its told style more often
  than gp1 (style 21, 64 games: 89% and 83%; style 23: 62% and 38%) and its key timings are within a few tenths of the
  pros' (core 4.0 against 3.6, stargate 5.0 against 4.3), where gp1's second Gateway at 2.1 in style 20 is nobody's
  (the pros 6.3). At 15-25 minutes: Corsairs (3.9 and 3.1 against the pros' 1.2 and 0.7, gp1 1.1), Stargates (1.3-1.5
  against 0.95), the army kept (army supply 96 and 109 against the pros' 68 and 75, with the hunt off), Dragoons
  (19-21 against 13-11), Observers (4.5 against 2.4), the Fleet Beacon and Arbiter Tribunal it adds. Where gp1dev is
  nearer: workers (49.7 against the pros' 47.8, gp1 42.2), the Observatory and Robotics Facility, units alone and at
  the enemy, Archons (gp1 merges none). So the leads, in order: why gp1dev's first fighters stand still at 0-5 minutes
  (the records: the army's orders in both builds); the Corsair count (the model's odds or the decoder's, and whether
  the pros' low count is losses); the army it keeps, which is the hunt's job and the self-play reward for ending
  games. A plain outcome of the rule: the Protoss dev build is further from the pros in the windows where its
  stop-gaps are off, and nearer where the learned layers play.
- **The three dev builds in the real client (2026-11-12, one 15-minute game each against the computer Zerg on
  Fighting Spirit, gt0.35dev, gp0.32dev, gz0.25dev; runs/live/dev1_t, dev1_p, dev1_z: the replay, POV, records,
  trace and the bridge's snapshots each second).** The first live games since 2026-10-20, and the first ever for
  the Zerg and the Protoss (gary.play --live plays every race since 2026-11-11, the rebuilt bridge DLL with it).
  The Terran and the Zerg played their 15 minutes clean: 718 and 389 orders sent, none refused; the Terran on five
  bases with 61 SCVs and 2,110 minerals banked at 15:00 (its gas at 33-76 from 12:00 on: six Barracks on two
  refineries), the Zerg on three with 27 Drones, 38 army supply and 1,484 banked. The Protoss lost its bridge at
  13:28 when the role model's "merge" sent command 0x2a, the Archon merge, which the bridge's command translator
  didn't know (adapters/scr_bridge/src/commands.cpp): added, with the Dark Archon merge (0x5a), Siege Mode and Tank
  Mode (0x26, 0x25) and a Reaver's or Carrier's fighter (0x27), every command gary/commands.py packs; the golden
  vectors (tests_main.cpp) and the DLL rebuilt. None of the three had been sent live before (the Terran's role
  model chose no siege in its game: fire 66, close in 28, reposition 23, retreat 12, pull back 6). Two more things
  the client taught: (1) an ended match stays readable through the bridge, in_game with its units and its frame
  count standing still, until the next one loads, and the frame count resets before the units do, so a Gary
  started for the next game took the ended Command Center for the new match's hall (StopIteration on the
  Hatchery): the live wait now takes a match whose frames tick and are under a minute (gary/play.py; the client
  needs no restart between games; the Create screen reopened keeps the map but not the races and slots:
  auto_game.py's `tvz`, `zvz`, `pvz` sequences before every game). (2) The Zerg's mutalisk raid rule re-formed its
  flock every tick, 633 "a flock of N" notes and hotkey presses in the game: it added the first of the selection,
  flock members among them, so a hatched Mutalisk whose tag is the lowest (the client's tags, not the
  simulator's ascending ones: 0 to 15 notes a game headless) was never taken; it takes the selection's flyers not
  in the flock (army_rules.py; gz0.9, gz0.25dev). The replays against the computer can't be re-simulated
  (AIPatrol), so no parity check: the next LAN game runs tools/parity.py on the DLL's new unit fields (stim, ammo).
  gt0.35dev, gz0.24dev, gp0.32dev; gt0.15, gz0.8, gp0.11).** Read from the records of the two standings below, the hands'
  owners timed (every change of owner is a record): the parked builds held the hands 241 s a game in gp1dev and 202 in
  gt1dev, more than any other owner, in 7.5 and 8.1 holds over 5 s a game; the army's orders next, 165 and 71 s. The long
  holds had one order inside them, a minimap right-click: a build's worker on its way to another base, stopped or
  taken along (the army's box selection took a parked Probe with three Dragoons), is sent again from the hands, and the
  wait_arrival stage then kept the hands for the whole walk, where the travel stage parks the build and gives them back.
  One game: a Probe sent again at 15:34 walked 31 s with the macro idle behind it (minerals 1,044 to 2,728), the Dragoon
  goal timed out, the queued cannon dropped at its 60 s, and the expansion whose Nexus it was walking for failed its 40 s.
  Fixed in the executor for every build: sent again, the worker's walk has its own 40 s and the build is parked as
  from the travel stage, if the parked builders have room (gary/agent/executor.py wait_arrival). The pattern (the
  scratch script timed the owners; a second classed each hold over 5 s by the orders inside it) is how the next hold
  is found. On the same 16 games (seeds 4004-4005, against DP252a and DT250a):
- **The Terran sieges and lays mines against a Zerg, and stims against the other races (2026-11-12, gt0.36dev,
  gt0.16).** The two gaps the judge found with a cause in the models. (1) gt1dev's TvZ fights were the RL checkpoint
  rl1, on labels older than the mode roles: the pros' sieges and mines were its "other" (21% of the labels), carried
  out as nothing. The TvZ response dataset built again with today's labeller (800 games, 3.86 million labeled units,
  "other" 0.9%, siege, unsiege and mine named), its re-issues added, and the role model trained as the deployed one
  (`--decisions --move --attended --budget --again`; runs/roles/20261112-173833): on the held-out games accuracy 0.482
  for the deployed imitation model's 0.476, siege named in 74% of the pros' sieges. In gt1dev in place of rl1 (option
  tvzmodes, the user's call: rl1 was the one RL run that held, and can't siege). Judged per situation in 16 games
  against gz1 (TM256a; eval/judge.py):

  | TvZ, gt1dev | before (TW253a) | with it (TM256a) | a pro in the same situations |
  |---|---|---|---|
  | tanks sieged, of their fight moments | 0.0% | 61.3% | 54.3% (+7.1% [-2.6%, +15.1%]) |
  | the judge's ranking of its tank-moments | none | 0.64 | the pros' 0.72 |
  | a mine laid within 3 s, of its Vulture-moments | 0.0% | 9.6% | 6.3% (+3.2% [+0.6%, +4.4%]; where the pros are too, 10.6% and 10.6%) |
  | stims (not changed by it) | 7.8% | 9.0% | 12.8% |

  A game: 30 siege orders, 16 unsieges (9 more by the hands before a move), 10 mines; its line follows the pros'
  but flatter (sieged 32% where the judge says under 10% and the pros are 12%; 72% where it says over 90% and the
  pros are 91%). The results of the 16: won 1, lost 5, 10 at time (TW253a 2, 5, 9, against an older gz1); its paired
  rounds against the old fights (`gt1dev+again+rl1`), written before in TODO.md (a fidelity change, kept unless 96
  paired games lose more than the pairing resolves, and reviewed if they do): **kept.** 96 paired games against gz1
  gz0.10 (BT257a+b the old fights, TM256a+b+c the new; eval/paired.py, graded by supply): 0.531 and 0.503, the new
  -0.029 [-0.083, +0.029] (the pairing resolves +-0.056 and detects 0.085), so no measurable difference; won 10,
  lost 19, 67 at time for the old fights' 17, 20, 59: as many losses, seven fewer games finished. The fight gap per
  window (eval/gap_windows.py --group fight) nearer the pros at 10-15 minutes (-0.040 [-0.076, -0.005]) and no
  different elsewhere (all windows -0.013 [-0.046, +0.018]): its 25 fight features never read a tank's mode, which
  is how the gap score missed the tanks for a month. The judge on all 96:

  | TvZ, gt0.36dev, per round | games with the units | Gary | a pro in the same situations | the judge's ranking (the pros' 0.72, stims 0.77) |
  |---|---|---|---|---|
  | tanks sieged, TM256a | 13 | 61.3% | 54.3% (+7.1% [-2.6%, +14.5%]) | 0.64 |
  | tanks sieged, TM256b | 18 | 51.5% | 61.4% (-9.8% [-18.9%, -2.7%]) | 0.63 |
  | tanks sieged, TM256c | 42 | 58.2% | 54.0% (+4.2% [+1.7%, +6.4%]) | 0.62 |
  | a mine laid within 3 s, TM256c | 22 | 8.7% | 6.1% (+2.6% [+1.4%, +3.5%]) | 0.63 |
  | a stim within 3 s, TM256b | 32 | 8.2% | 12.7% (-4.6% [-5.1%, -3.9%]) | 0.75 |
  | a stim within 3 s, TM256c | 21 | 8.7% | 13.5% (-4.7% [-5.4%, -4.0%]) | 0.73 |

  Over the three rounds its tanks are sieged in 58.0% of their 132,591 fight moments for a pro's 54.7%: the rate
  holds over 96 games, the ranking stays under the pros' (the flatter line). The seeds 4010-4015 have tanks in 42 of
  48 games and three quarters of their tank situations outside the pros' (TM256c: later minutes, more enemy air), so
  its rate there is read with that. (2) The stim model counted
  Zerg fighters only (gary/policy/stim.py KINDS), so against a Protoss or a Terran no Marine was ever in a fight for
  it. The enemy's fighters are a table per race now (nine kinds each, their supply), the dataset and the trainer
  take a matchup (only the games whose Terran researches Stim Packs: 126 clean PvT games, 79 TvT, each Terran of a
  mirror), and the rule asks the model of the matchup it plays, saying so once when there is none: PvT from 112
  games with stims (112,452 samples, stimmed 6.0%; held-out AUC 0.82), TvT from 56 game-sides (37,871; 0.79). The
  TvZ features are unchanged, value for value. Both builds (gt0.16, gt0.36dev). Its check, the stim judge on a PvT
  round (PT258a, 16 games against gp1dev, 3 of them with Marines after the research): it stims now, in 1.9% of its
  5,636 Marine-moments where a pro would in 10.5% (-8.6% [-18.1%, -4.8%]; 0% before), and in the right situations
  (the judge ranks its moments at 0.68, the pros' 0.67). Far too rarely still: the rule stims when the model's odds
  pass a threshold set on the pros' fights, and Gary's fights score moderate odds, the same shortfall the storms had
  under a threshold (a third of the pros') before their dice. Against a Zerg the same shape, 9.0% for 12.8%. Next:
  the stim decoder drawn at the model's odds.
- **A model of a tank's entry into Siege Mode and its exit, by situation: sieges in the right situations, still too
  few (2026-11-13, option `modemodel`; gary/policy/modes.py, train/modes.py).** What the entry below asked for. Two
  small tree models a matchup, from the pros' own transitions (the same tank's next half second) on the judge's
  inputs with the unit's recent past, every own unit's mode hidden: of a tank out of the mode, the odds it is in it
  half a second later; of one in it, the odds it has left. Trained in seconds on the CPU (PvT: 926,773 unit-moments
  of 527 games; held out a fifth of the games: entry ranked 0.74, the pros 2.5% a half second and the model 2.4%;
  exit 0.72, 0.39% and 0.50%; TvZ 0.75 and 0.68, TvT 0.80 and 0.72). In play the role layer draws a tank's siege or
  unsiege at these odds in place of the role model's (with `rates`: over the time since its last draw, kept until
  ordered). The situation features moved from eval/judge.py to gary/policy/modes.py, the judge reading the same
  code. Its inputs in play against the dataset's for the same game (one game, its replay read as a round's is): of
  the dataset's tank moments 81% are read in play within a third of a second, the instant inputs equal in 90% to
  100% of them, the recent past close (r 0.92 to 0.97), the model's odds 1.07% in play for 1.06% on the dataset's
  inputs; and of the modes drawn in a game, 50 of about 53 were ordered. Written before its rounds: sieged 40% to
  55% of its fight moments, ranked 0.68 or more in PvT and above 0.62 in TvZ. 16 games each, with `staysieged`:

  | the Terran's tanks | gt0.36dev | rates, staysieged | and the mode model | a pro |
  |---|---|---|---|---|
  | PvT: sieged, of their fight moments (a pro in the same) | 47.0% (54.5%) | 28.9% (51.3%) | 30.9% (49.6%) | |
  | PvT: the judge's ranking | 0.62 | 0.68 | 0.68 | 0.77 |
  | PvT: sieges, and leaves the mode, a half second | 4.63%, 3.30% | 1.28%, 1.06% | 1.38%, 1.04% | 2.35%, 0.45% |
  | TvZ: sieged, of their fight moments (a pro in the same) | 61.3% (54.3%) | 42.2% (49.3%) | 31.3% (50.2%) | |
  | TvZ: the judge's ranking | 0.64 | 0.62 | 0.76 | 0.72 |
  | TvZ: sieges, and leaves the mode, a half second | 8.0%, 2.9% | 2.30%, 1.24% | 0.98%, 0.58% | 2.16%, 0.44% |
  | TvZ: sieged where the judge says under 10%, and over 90% | 32%, 72% | 14%, 78% | 5%, 69% | 12%, 91% |

  The rounds MM266a and MM267a against PT258a and TM256a, 16 paired games: the fight gap over all windows -0.127
  [-0.202, +0.003] in PvT and +0.009 [-0.054, +0.079] in TvZ; the paired score +0.141 [+0.000, +0.281] and +0.031
  [-0.109, +0.188]. Against a Zerg the tanks now siege where the pros do and not elsewhere (ranked 0.76, above the
  pros' own 0.72), with sieges of half a minute and 5.0 tanks lost a game for 8.5. The share missed what was
  written: 31% in both matchups for a pro's 50%. Not the pipe: the model's odds on Gary's unsieged tank turns
  average 1.5% a half second in a game and that many sieges are ordered; once the tanks follow it, the unsieged
  moments left are the ones it finds unlikely, while the judge still reads half of them as a pro's siege. What is
  left is where the tanks are, not what they do there: the army's moves end 29 sieges a game against a Protoss with
  no enemy within 12 tiles (the army walks on, the pros hold a line), and the exit model's odds on Gary's sieged
  turns are 0.75% for the pros' 0.45% on theirs. Next: the army layer's moves of a sieged line (the judge's moments
  by who last moved the tank), and mines the same way (an event model on the judge's inputs). Options, not folded
  in: the two matchups' judges agree on the direction (ranking and flipping) and not on the share.
- **Phase 0's audit, live games and bridge check (2026-11-23; docs/REFOCUS.md Phase 0, steps 3-5).**
  - *How often answers.py decides in gt1dev (step 3; the records of HS284a, gt0.48dev against gz1dev, 16 games, no
    new games).* It still runs in gt1dev (inherited from gt1; option `unscripted` doesn't turn it off). 158 forced
    macro goals, 3.7% of the Terran's 4,266 macro decisions, 0 to 29 a game: Missile Turrets in a mineral line against
    mutalisks 53, Science Facility 29, Science Vessels 28, Siege Tanks 24, Irradiate 11, Siege Mode 7, Control Tower 3,
    Machine Shop 2, Academy 1 (the lurker answer's list in its order). 94 of the model's own decisions set aside, all
    Missile Turrets (`allows`: one a base against lurkers, none outside a mineral line against mutalisks until each
    line has its own). No tech scan of the Zerg's main (0 in 16 games: the plan was read before 6:30, or no Comsat).
    The plan it read: lurkers in 6 games, mutalisks in 6, both in 2, neither in 2; its first forced goal at 6.3 to 9.5
    minutes (one at 14.2). Against gz1 (RD285a, the remeasure's gt1dev round, 96 games): 1,199 forced goals, 3.0% of
    39,572 macro decisions, 989 of them Missile Turrets in a mineral line against mutalisks (about ten a game), then
    Science Vessels 62, Siege Tanks 42, Academy 33, Engineering Bay 19, Irradiate 16, Science Facility 14; 653 of the
    model's decisions set aside; 20 tech scans; the plan read mutalisks in 68 games, lurkers in 11, both in 6, neither
    in 11. So it is a live owner of the Terran's turrets and much of its tech in most games, which the Phase 1
    single-owner work removes one rule at a time, on its AGENTS.md measure.
  - *One watched live game per race (step 4; the user's go for mouse and keys this session; gt0.49dev, gz0.32dev,
    gp0.39dev, each 15 minutes against the computer Zerg on Fighting Spirit 1.3 in the real client; runs/live/p0_t,
    p0_z, p0_p: replay, POV, records, trace, snapshots; watched by a client screenshot every 2.5 minutes, the per-minute
    log and the records).* What was seen:
    - Every order went through the bridge: 684 sent (4 retried, 2 waiting) for the Terran, 400 (2 retried, 3 dropped)
      for the Zerg, 660 (30 retried, 8 waiting, 2 dropped) for the Protoss; no bridge fault.
    - The Terran (style 2, "Factory and vultures"): one base to 3:45, two to 15:00, 57 SCVs at 10:00. It saw no enemy
      fighter between 1:51 and 9:43; then its army of Vultures and Goliaths, out on the map 55 tiles from its
      buildings (the commit layer's last moves), met 19 Hydralisks and 2 Lurkers at 9:44 and died over 15 s (21 deaths
      at 9:45-11:20), and the Zerg walked into the natural: 57 SCVs at 10:00, 37 at 11:00, a Command Center lost.
      From 6 to 11 minutes the macro drew 16 Vultures, 10 Goliaths and 2 Siege Tanks on 6 gas workers: gas banked
      722-1,046 at 8:00-10:00, supply blocked at 96/100 at 9:00. On 2026-11-12 (gt0.35dev, bio) the same opponent
      left it five bases and 61 SCVs.
    - The Zerg (style 42, "hatchery first, 2 hatcheries, spire first"): lost, the computer ended it at 14:45 (60,488 to
      38,831 in the client's score). It sat on 11 to 16 Drones from 3:00 to 13:00 (not compared with the pros of that
      style here): the macro's favourite Drone waited for money early (68 waits by 4:00), then the model drew
      Zerglings, a Lair, a Spire and from 6:00 Mutalisks; supply blocked at 26/26, 34/34 and 42/42 (5, 6 and 8 minutes),
      gas banked 790 at 8:00; 31 of its units died at 12:00, a Hatchery at 13-14.
    - The Protoss (style 22, "nexus first, stargate first"): the best of the three, 50 Probes, four Nexuses and 148/179
      supply at 15:00, gas banked 546-618 at 8:00-10:00. Its 30 retried orders were one spot: a Forge and Photon Cannons
      at (93-94, 14) that the game wouldn't place twice ("its Probe stopped and nothing started"), tried again and again
      (a placement fault to read).
    - The client's screen stayed on each side's main in every screenshot, while Gary's own camera (its POV log) is at
      its first spot only 11-13% of the time: the bridge doesn't move the client's view to Gary's camera, so watching a
      live game means watching Gary's POV (viewer/), not the client's window.
    - The computer Zerg varies (its 2026-11-12 games were passive): these three are anecdotes, read for what a viewer
      notices, not measures. Noted for the remeasure and Phase 1: no scouting between 2 and 10 minutes, and a strategy
      that doesn't read the enemy's plan (the Terran met Hydralisk-Lurker with Vultures and Goliaths), which is what the
      enemy-plan belief and the strategy card are for.
  - *The bridge 1:1 with OpenBW, its new fields included (step 5).* A LAN game, gt1dev against an idle second client
    (Fighting Spirit 1.3, 12 minutes; runs/live/p0_lan), its replay re-simulated in OpenBW and compared with the bridge's
    snapshots each second (adapters/scr_bridge/tools/parity.py): 682 snapshots, 120,471 unit comparisons, 0 mismatches
    in every field (stim, ammo and ammo_max with the rest), no unit in one game only, the players' minerals, gas and
    supply equal throughout. The new fields read without error and agree, but only at zero: nothing stimmed (no enemy
    fighters to stim against) and there were no Reavers or Carriers, so their non-zero values are still unverified;
    that needs a LAN game with a fight (a second Gary as the guest) or a Protoss with Reavers.
- **gt1dev against gt1 remeasured (2026-11-23; docs/REFOCUS.md Phase 0, step 2; the user's approval).** Why: the
  standing -0.188 [-0.302, -0.078] is from 2026-11-11, before the mode and event models, the calm layer, the commit
  cluster minimum and the army hands; the promotion rule (AGENTS.md) turns on it. Written before it: two 96-game rounds
  on the ladder maps (12 seeds a map, 4004-4015, 30 minutes, priority low, parallel 4), RD285a gt1dev (gt0.49dev)
  against gz1 and RP285a gt1 (gt0.21) against gz1, paired game by game (eval/paired.py, by supply, the critics' grade
  beside it). Both with --gg 0: only the dev builds' critics can resign (gt1's and gz1's read other features), so with
  gg on only one arm could leave. Minimum detectable effect: 0.11 of the paired score (the 2026-11-11 pairing's own 90%
  interval was +-0.11); under it, "not measurably worse" in the promotion rule's sense. Fidelity per window for each arm
  against the modern pros (eval/gap_windows.py, macro and fight), the build per style (eval/style_adherence.py), the
  bank and the decision rate from the records.
  Results (96 paired games each, both against gz1 gz0.15, every game to 30:00):

  | | won | lost | at time (ahead, even, behind) |
  |---|---|---|---|
  | gt1dev gt0.49dev (RD285a) | 16 | 20 | 60 (30, 17, 13) |
  | gt1 gt0.21 (RP285a) | 60 | 15 | 21 (11, 2, 8) |

  The paired score (eval/paired.py, gt1dev minus gt1): by supply -0.219 [-0.294, -0.141] (t -4.60; this pairing's own
  minimum detectable effect 0.119), by the Terran's critic -0.219 [-0.312, -0.128], by both critics -0.276 [-0.360,
  -0.192]. Measurably worse, by about twice the 0.11 written first; against 2026-11-11's -0.188 [-0.302, -0.078] no
  measurable change. The fidelity measures go the other way. The gap to the modern pros by window (eval/gap_windows.py,
  gt1 / gt1dev, lower nearer): all features 0.297 / 0.191 at 0-5 minutes, 0.272 / 0.210 at 5-10, 0.393 / 0.224 at
  10-15, 0.441 / 0.277 at 15-20, 0.428 / 0.321 at 20-25, 0.621 / 0.411 at 25-30, gt1dev nearer in every window and
  every interval clear of zero; the macro features nearer in every window (-0.075 to -0.289, all resolved); the fight
  features nearer at 10-25 minutes (-0.158 to -0.181, resolved), unresolved at 0-5 (-0.074 [-0.202, +0.045]), 5-10
  (+0.030 [-0.006, +0.061]) and 25-30 (-0.041 [-0.204, +0.075]). The pooled "all minutes" row reads the other way
  (+0.121 [+0.085, +0.161]): gt1 won 60 games early, so its pooled minutes are mostly early ones, where every build's
  gap is smaller, while gt1dev's run to 30:00; the per-window rows are the measure the promotion rule names. The build
  per style (eval/style_adherence.py): gt1dev plays the style it is told, 1 in 100% of 56 games, 2 in 97% of 32, 3 in
  6 of 8, its key items' times near the pros of that style (style 2: Factory 3.0 minutes, the pros' 2.5; Machine Shop
  4.3, 4.1; Starport 4.6, 4.1); gt1's selector told it style 4 in all 96 games and it played standard bio (style 1) in
  all of them, so it is judged against no style it plays. The bank (minerals / gas, mean over the window's
  game-minutes; gt1dev, gt1, the pros): 155 / 362, 257 / 186, 279 / 272 at 5-10; 495 / 501, 599 / 394, 837 / 521 at
  10-15; 1,587 / 592, 779 / 574, 2,205 / 978 at 15-20; 2,223 / 990, 214 / 1,482, 3,366 / 1,707 at 20-25 (gt1dev nearer
  in minerals from 15 minutes on; gt1 spends its minerals and banks gas late). Macro decisions a minute: gt1dev 16.3 at
  5-10 and 18.3 at 10-20, gt1 20.7 and 21.0.
  Promotion (AGENTS.md): condition 1, nearer the pros or as near in every window, holds on the gap by window (the fight
  features at 0-10 and 25-30 as near, unresolved), on the build per style and mostly on the bank; condition 2, not
  measurably worse in 96 paired games, fails (-0.219, the interval clear of zero, twice the written effect). gt1 stays
  the playing build. The deficit reads as on 2026-11-11: gt1 keeps the stop-gaps that each measurably won (the bank
  escape, the caps, the static guard, the SCV cap) and the hunt that ends its games (60 won), while gt1dev leads at
  30:00 in 30 games it doesn't end. This is the standing Phase 1 starts from.
- **Phase 1 begins: the enemy-plan belief, offline (2026-11-23; docs/REFOCUS.md §3.1; train/plan_belief.py).** Why:
  the strategy card's reactive directives and the coaching answers both need P(enemy plan | what Gary has seen), and
  the gate's first condition is that it beats a time-and-map base rate. Built from what exists: the macro training set
  (every second of each pro game, what each player saw of the other), the belief model's own sighting features
  (gary/policy/belief.py: each Zerg type in sight now and the most at once over 30 s, 90 s, 3 min and ever, and so on)
  plus the map, the Zerg's plan from taxonomy/plans.py (opening, hatcheries, first tech; 11 classes, every one of the
  17,176 TvZ games labelled), boosted trees as eval/judge.py's. Written before the first fit (the advisor's points):
  grouped 5-fold over the 3,059 modern games (each scored once by a model that never saw it), both eras with the modern
  weighted ten to one, at 4, 6 and 8 minutes on the games still running, "other" (rare plans and games that ended
  undecided) left out of scoring; the joint plan and its three parts, each against the floor (the modern plans' shares
  on that map among games still running), answers.py's read for the tech part, and a ceiling (the same model fed the
  Zerg's true units). A first try overfit the games (a game gives 16 samples of one label: 0.99-1.00 training
  accuracy, 0.53-0.67 held out, log-loss 5-8), so the trees are regularized (200 samples a leaf, a slower rate, L2).
  On the pros' held-out games (Brier, lower is better; model / floor / ceiling): the joint plan 0.499 / 0.595 / 0.421
  at 4:00, 0.468 / 0.590 / 0.359 at 6:00, 0.450 / 0.581 / 0.398 at 8:00, the model better than the floor at each minute
  (-0.096, -0.122, -0.131, every interval clear of zero): the gate's first condition holds on the pros. By part: the
  hatcheries gain most (-0.083, -0.128, -0.132), the opening less (-0.083, -0.042, -0.034); the tech nothing at 4:00
  (no Zerg tech building seen yet in 84% of games; the ceiling 0.076 for the floor's 0.121), as answers.py at 6:00
  (0.073, answers 0.072), better at 8:00 (0.036, answers 0.052, the ceiling 0.029). Saved: runs/plan_belief/
  TvZ_T_20261123-131911 (a new kind; nothing loads it in play).
  The same model on Gary's own games (RD285a and HS284a re-simulated, 112 games; the Zerg's plan from its true units by
  plans.py's rule, the first Lurker standing for Lurker Aspect), the check most likely to change the plan, and it does:
  Gary had seen a Zerg tech building by 4:00 in 0% of its games (the pros 15%), by 6:00 in 5% (60%), by 8:00 in 20%
  (77%). The model's Brier there rises with time, 0.429, 0.534, 0.646, worse than the pros' floor (0.480, 0.477, 0.472)
  from 6:00: having seen nothing by 8:00 is evidence for a pro, who looks, and none for Gary, who doesn't. And gz1 and
  gz1dev play one plan (hatchery first, 3 hatcheries, spire first) in 85 of the 112 games, so the plan shares of Gary's
  own games (0.363) beat every model. Two consequences for Phase 1: the belief can't be judged, or used, until Gary
  scouts (the seen / confirmed absent / unscouted states of REFOCUS §3.1 exist exactly for this: absence counts only
  where Gary looked); and a fixed set of Zerg plans to play against (the four scripted archetypes) is needed to judge
  any of it, as gz1's one plan teaches nothing. What to do first is the user's call.
- **Phase 1 gate 2 again on the final code: 17 of 20, under the floor; gate 4 not launched (2026-11-25; 20 drills).**
  The user's decisions on step 9: the blind pack's thresholds accepted (usefulness 3.5 or more, preferred in 60% or
  more; part 1's accuracy directional at 15 an arm), the user grades it; the 20 strict drills again on the final code,
  gate 4 (96 games against gz1) only if 18 or more pass; `gary.play` guarded: a strategy (--strategy, --from-replay,
  --card) with no build named plays the dev builds (gt1dev, gz1dev, gp1dev), on a playing build named explicitly it is
  refused (`pick_manifests`; tests/test_live.py, 6 cases pass). *The drills (DR299a1-3, step 8's DR295a\* setup:
  gt1dev+strict+told<N>, gt0.52dev, against gz1dev+noarmy+told1, the suite's four maps, seeds 4004-4005 (style 3:
  4004), 11 minutes, no gg):* **17 of 20** (gate 2: 18): style 1 8 of 8 (12/12 each), style 2 8 of 8 (9/9; step 8 the
  same), style 3 1 of 4 (step 8 2 of 4): the first Factory (due 149 s, tol 21) +26 s on Attitude (step 8 met), +37 on
  Fighting Spirit (+27), +34 on KnockOut (+45, then a lost builder), Odyssey met; the Starport +49 and +67 (tol 36)
  behind it on Fighting Spirit and KnockOut. Every other milestone met in all its drills (median 1-14 s off). From the
  records (0 games): the Refinery on the card's time (median -2 s), its three SCVs at 130-136 s (on KnockOut the gas head took
  them to 1 for 3 s at 152 s), and the Factory waits for its 100 gas (Gary's gas at 100 at 2:35-2:53 in the three failed
  games, 2:25 in Odyssey's, whose Refinery went 15-20 s earlier); on Attitude the model drew the Factory itself at 151 s
  (kept as the card's), the goal was handed at about 164 s as its gas came, and its builder walked 9 s to the main and
  placed it at 173 s (step 8's code: handed 160, placed 161, the builder near). The open item of step 9 is the miss: the
  macro sends a builder ahead of the minerals it waits for, not of the gas. Not separable in 4 games: whether the money
  wait adds to it (the Factory placed 10-12 s later than step 8's on Attitude and Odyssey, earlier on KnockOut). Gate 4
  waits for the user, per their instruction; its command is ready (G4299a: gt1dev+scansample+noanswers+shadow+trunk
  against gz1, the ladder maps, seeds 4004-4015, 30 minutes, --gg 0, paired with RD285a, the margin 0.118).
- **gt0.53dev, the builder sent ahead of its gas (option `gasahead`), and gate 2 at 18 of 20 (2026-11-25; 4 + 20 games).**
  The user's decision: the gas-ahead send first, behind an option in gt1dev only (gt1, gz1 and gp1 byte-identical, so
  RD285a stays gate 4's baseline), up to 4 style-3 check games, then the 20 drills, gate 4 if 18 or more pass. *The
  0-game check of Fighting Spirit's gas:* the "100 gas at 2:53" of the last entry was the decision records' coarse
  clock; stepping the replays' own commands, Gary's gas reached 100 at 160 s, the Refinery on the card's time and its
  three SCVs taking it from 8 to 100 in 21 s (1.46 a worker a second): neither the Refinery's timing nor the transfer
  needed a fix. What did: (1) the builder set out only once the gas was in; (2) a card milestone's money check counted
  the reserve of the milestones after it (the Starport's 100 gas, reserved from 165 s), so the Factory waited for 200
  gas until its goal timed out at 30 s and was placed as soon as it was decided again; (3) the card's own money wait
  (`_short`) held the milestone until its whole gas was banked. *The fix (gt0.53dev):* with `gasahead` the gas the
  workers on gas bring while the builder walks (`macro.gas_lead`: the walk's seconds, 1.3 a gas worker a second) counts
  toward the build in the macro's and the card's money checks, the executor parks or walks its builder while the gas
  comes and waits at the spot for both, the gas of a build already handed (reserved, parked, the builder's task) is
  spoken for, and a build that fails for gas is tried again where it stood; a card milestone's money check yields only
  to the milestones before it (`reserve(before=...)`, every build with a card: Arm B only, which gt1, gz1, gp1 and gate
  4's build don't run). tests/test_parity.py unchanged for gt1, gz1, gp1; the smoke game and tests/test_matchups.py (6)
  pass. *Check games (GA300a3, before the `_short` part):* 2 of 4 style-3 drills (DR299a3 1 of 4): KnockOut and
  Odyssey met, the Factory +27 s on Attitude and +32 on Fighting Spirit (tol 21), placed at the natural by the placement
  model (a 20 s walk) behind the card's money wait; every Starport met. *The 20 drills (DR300a1-3, step 8's setup):*
  **18 of 20**, gate 2 met: styles 1 and 2 8 of 8 each, style 3 2 of 4 (the first Factory +23 s on Attitude, +26 on
  Fighting Spirit, tol 21; KnockOut and Odyssey met); every other milestone met in every drill (the Starport 20 of 20,
  median +2 s; the first Factory 18 of 20, median +9 s). Gate 4 (G4299a) launched at once by the user's instruction.
- **Phase 1 gate 4: passed (2026-11-25; G4299a, 96 games).** The whole Phase 1 build,
  gt1dev+scansample+noanswers+shadow+trunk (gt0.53dev: the scan sampler, the answers off, the belief and card log-only,
  the trunk's lurker directive; Arm B not on, by the user's decision) against gz1, the ladder maps, seeds 4004-4015, 30
  minutes, gg off, paired with RD285a (gt0.49dev, whose TvZ play is gt0.50dev's, the Phase 0 baseline; gz1's code and
  dice unchanged since, parity). Won 17 lost 20, 59 at time (Terran ahead 28, even 23, Zerg ahead 8); RD285a won 16
  lost 20, 60 at time (30, 17, 13). **The guardrail (eval/paired.py):** by supply +0.013 [-0.044, +0.070] (96 games
  resolve +-0.059), the interval holds zero, so it passes without the margin (0.118); by the Terran's critic +0.086
  [+0.015, +0.162], by both critics +0.056 [-0.016, +0.129]. **Fidelity per window (eval/gap_windows.py --side T,
  B - A, lower nearer the pros), every interval holding zero:** all features 0-5 +0.015 [-0.002, +0.042], 5-10 +0.004,
  10-15 +0.009, 15-20 -0.013, 20-25 -0.000, 25-30 -0.031, the whole game +0.011 [-0.021, +0.046]; macro features +0.001,
  +0.008, +0.006, -0.026, +0.008, -0.052 (whole +0.017 [-0.038, +0.074]); fight features +0.037 [-0.009, +0.104] at
  0-5, then -0.001, +0.014, +0.005, -0.014, +0.017 (whole +0.003). The closest call is the first five minutes (all
  features, the interval's low end -0.002). **The build per style (eval/style_adherence.py):** as RD285a's (style 1, 56
  games: every first time within 0.1 minute; style 3, 8 games, the same), but style 2 (32 games) has an Academy by 8:00
  in 22% of games (RD285a 56%, the pros 48%) and a bunker in 38% (53%; the pros 61%): the ComSat on the model's clock
  under `noanswers` (step 7a's finding), a drift away from the pros on 32 games. **The bank and the decision rate (the
  records' macro decisions; paired by map and seed, 90% bootstrap):** minerals at a decision +104 [-27, +233] at 10-15,
  +341 [-34, +728] at 15-20, +205 [-316, +723] at 20-25 (RD285a 635, 1,799, 2,244), not measurable, all leaning to more
  banked; decisions a minute within 1.1 of RD285a's in every window, none measurable (0-5: 8.6 against 8.7, the interval
  -0.2 to -0.0). The acceptance gate's other conditions stand as their entries left them: gate 1's scouting and belief
  reads (steps 4-6), gate 2's drills 18 of 20 (DR300a\*), gate 3's execution join 89 of 89 trunk items with the blind
  pack (runs/blind/BE297) graded by the user. Calling Phase 1 passed, and folding the proven schemas into
  docs/ARCHITECTURE.md, wait for the user's sign-off.
- **Phase 1 gate 3, the user's review of the coach's answers; their wording in plain Brood War English (2026-11-25; 0
  games).** The user reviewed eval/coach.py's answers directly and did not grade the blind pack's sheet
  (runs/blind/BE297/sheet.csv), so its written measures (usefulness 3.5 or more, preferred in 60% or more, part 1's
  accuracy) have no score: gate 3's blind part stands as this verdict. *The verdict:* the facts in Q1 (the opening)
  and Q2 (what Gary thought the Zerg was doing) are real and faithful to the records, but they were phrased in internal
  debug jargon (model ids such as `TvZ_T_...`, code names such as `PREP_VS_LURKER`, `P(lurker first) 50%-80%`,
  `cover 0%`, an empty `""` where a contrast cell was missing): not readable for a Brood War player learning the game.
  Q1 and Q2 need plain wording, or the grounded narrator. Q3 (buildings chosen by the build model's dice at 2%, 5% and
  6%) and Q4 (the army model's "keep" at 86% for a group at tile (20,28)) show what Gary's decisions are today, and
  confirm that mid-game directives and a top-down tactical intent layer are still needed in Phase 2. *The wording
  (eval/coach.py, 0 games):* every answer now speaks plain Brood War English, from tables of words with a fallback that
  un-codes a new key: the build model and the army model by name, no model ids; directives by what they are ("the
  anti-lurker plan: Siege Mode and tanks, then a Starport, a Science Facility and Science Vessels"); the trunk's score as
  a question ("Should Gary start the anti-lurker plan? In 41 pro games in the same spot (lurkers first rated 50%-80%
  likely, Factory and Machine Shop built), the pros started it within 2 minutes 69% of the time ... Over Gary's 50% bar
  and well above those pros, so Gary started it"), the contrast said only when it differs (no empty cell); the main's
  scouting as what Gary saw ("its last look, at 3:07, only glimpsed its edge, so tech it had not seen could still be
  there", in place of `cover 0%`); card milestones and tags as buildings and reasons ("The first Bunker of the pros'
  build, due by 7:44, was late: Gary's build model kept choosing other things"); the macro's passed-over options, the
  orders' fates and whose turn Gary's clicks were on in words; the army's notes in tiles, as the rest. The citations
  ([L<line> <time>], #<id>) and the facts are unchanged; tests/test_trunk_faithful.py passes; a sweep of all five
  answers at 3, 6, 9, 12 and 15 minutes over 31 games of G4299a and DR300a\* (4,096 lines) finds no internal name left.
  The blind pack BE297 keeps the old wording (it was built before).
- **ZvT Step 2b and the early Zerg economy audit (2026-12-06; docs/ZVT_TRUNK.md §8.5-§9; 96 games, 0 against
  Steamhammer). gz1dev is gz0.33dev, with `PREP_VS_MECH` as goals (`+trunk+trunkgoals`).**
  - **The audit (§9, eval/zvt_opening.py; 72 of Gary's games and 215 pros, re-simulated to 5:00).** gz1dev's Drones
    at 3:00 match the pros' (12 against 11; B002's 11). B002's 5:00 gap (13 against gz1dev's own 19) has three parts:
    - early-pressure Drone losses in 3 of its 8 games (BunkerNatural ×2, BBS; 19, 12 and 6 lost);
    - two pool-first style rolls;
    - an Extractor on 8 Drones or fewer, which the macro model chooses (63% of hatchery-first games, the pros 7%).

    Not the cause: input parity (within one item to 5:00; a separate mid-game Hatchery miscount was found for #67),
    larva, supply and the executor. No stop-gap, no retraining.
  - **Step 2b (§8.5 bars, committed before the drills; §8.6 results).**
    - Setup: styles decorrelated (gt1dev told its plan, `--map-seeds 1`); 16 told-mech and 16 bio pairs against
      `gz1dev+trunk` observing.
    - The drill's join check found the Zerg goal act wrong. Scourge was asked as a TRAIN, which the Zerg executor
      refuses: 0 of 10 starts asked it. Fixed (MORPH and BMORPH for Zerg, and a larva wait kept as the goal), and the
      goals arms were played again.
    - Every bar held:
      - Scourge by 10:00 in Factory-and-Starport pairs 4 of 6 against 2 of 6 (all mech 10 of 15 against 6);
      - bio: 2 starts in 16 and Scourge +2 games, both at the line;
      - the join 16 of 16, with no stalls or gas holds;
      - Drones and supply the same.
    - Coach reads the Scourge's chain in plain Terran words.
    - gt1, gz1, gp1, gt1dev, gp1dev and parity.json are unchanged.
    - Limit: starts in only 7 of 15 mech pairs (the belief never saw the Terran main).
- **The contrast gate audit and an evidence-only early-pool alarm (2026-12-06; docs/DIRECTIVES.md §16-17; 0 + 48
  games). Nothing adopted: gt1dev, gp1dev and the playing builds are unchanged, and B003 was not played.**
  - **The contrast gate (§16.1, eval/contrast_audit.py):** four race-agnostic alternatives to the finest low-belief
    contrast were scored on the pinned tables (held out) and Gary's rounds: the same cell, a standardized base rate,
    no contrast at a high belief, and the chain's root. Each fails a pre-written bar.
    - The finest contrast holds 47 field combinations in `PREP_VS_LURKER` and 17 in `PREP_VS_DEN`, mostly where
      low-belief pros go on just as often.
    - Loosening it starts spire-first chains (`skiphigh` 10.6% in PvZ, `root` 43-45%) or bio-game `PREP_VS_MECH`
      (`skiphigh` 4 to 36 of 48).
    - B002 k7's hold is a 25-game cell, so the fix is earlier scouting, not the gate. The modes stay in
      `ProFrequencyScorer.read` for offline use.
  - **`seenalarm` (§17.1):** the early-pool posture started only on a finished Spawning Pool by 2:40 or Zerglings by
    3:00. It passed 3 of 5 bar clauses:
    - offline false alarms 2 of 101;
    - B002's pool losses caught 4 of 5;
    - the 8-game drill against `gz1dev+told9`: 7 of 8 alive with 10+ SCVs (gt1dev 6), won 6 (gt1dev 3).

    It failed the other two:
    - rush games caught before the Zerglings reached home: 10 of 20, short of 80%;
    - it started in 2 of 16 macro games, both on Odyssey, against a hatch-first fast pool.

    It remains an option in no build. While building it, a blind start was found and fixed: gt1dev's `defend_early`
    forced the posture at 2:30. The Protoss read (B002 k7 would have triggered) is a follow-up with its own bar.
- **Seeded Steamhammer benchmark (Task 38, 2026-12-06; 6 games; docs/EXTERNAL_BENCH.md §4.1).** `external_bench run`
  is seeded by default: game k's seed fixes the game, the bot and Gary. `--unseeded` gives the old behaviour, and
  `--bot-opening` pins the bot's opening. The pins:
  - OpenBW's start seed, which also cancels the clients' clock-made ids. `OPENBW_GAME_SEED` is read by Gary's
    `env/gary_env.cpp` and by the bot's patched `sync.h`.
  - Gary lets the bot take its slot first, so the slots before the shuffle are fixed.
  - Steamhammer's dice (`STEAMHAMMER_SEED`, in its patched `Random.cpp`).
  - BWAPI's unit, player and bullet objects at a fixed address, so the bot's pointer-keyed sets and maps keep one
    order.

  The third-party edits are opt-in blocks that `adapters/external_bench/patch_seed.py` adds outside git;
  `build.bat` runs it.

  The check: gt1dev against Steamhammer Z, Fighting Spirit, game 101, played twice with every pin.
  - The same game to 3:59 (frame 5735): the same spawns and opening (4PoolSoft), the same per-frame state on both
    sides, the same minute lines, end frame and final counts.
  - Then two of the bot's Zerglings drift a few pixels. The likely cause is Steamhammer's own sets keyed by heap
    pointers, which aren't pinned (follow-up).
  - Before the pins, two runs of the same game drifted from frame 7.

  The seed values are now sha256 of the seed, because OpenBW's LCG gives raw seeds 100-102 the same spawns. That
  change and a second seed are unplayed: the 6-game cap was hit, and 2 of the 6 games went to a patch bug found and
  fixed.

  No Gary build changed: the 6 manifest hashes and parity are unchanged.
- **The early rush and cheese defense audit (Task 40a, 2026-12-07; 0 games; docs/EARLY_DEFENSE_AUDIT.md).**
  `eval/early_defense_audit.py` classes the attacker's rush from its own build items, by one rule for the pros and for
  Gary:
  - Z: `pool_4`, `pool_9`, `ling_flood`;
  - T: `rax_rush`, `bunker_rush`;
  - P: `gate_rush`.

  It reads Gary's records around the door (the first enemy fighters at its buildings). It covered 504 of Gary's games
  (28 rounds plus Steamhammer B002/B003) and 1,598 held-out modern pro games. It found 38 early losses.
  - **Detection:**
    - The rush building was seen only 0:45-0:51 before the door in the losses.
    - gt1dev (`noalarm`) and gp1dev have no rush posture.
    - ZvT's alarm came 88 s after the door (median). It ignores the proxy Barracks and the Bunker it saw at its
      natural, and it flaps on and off.
    - Colorless Fate is a 2-start map: §17.1 said 4, now corrected. Its rush building was never seen.
  - **Macro:**
    - MacroNet has no threat or place input. Its top-1 was an SCV in half the Terran's crisis decisions.
    - Static defense came by door+60 s in 2 of 20 Terran losses, against 14 of 23 games held.
    - The Protoss went Nexus first on a pool it had seen, where the pros' first Zealot comes at 1:57.
    - The Zerg's alarm forbids drones.
  - **Fight:**
    - The Terran's Marines died alone (58 of 64).
    - The pull came 42-53 s late. Its `max_enemy: 8` cap stands down against 9+ Zerglings (12 of 20 losses), and it
      skips a natural with no town hall.
    - gz1dev has no pull at all.
  - **Next:** the Task 40b blueprint, with bars written before any drill:
    1. one race-keyed `RushSignals` (STOP-GAP postures on it, MacroNet inputs as the learned successor);
    2. a 0-game trigger dry-run on the 504 games;
    3. rush drills, macro guardrails, and mirrors kept identical;
    4. seeded Steamhammer last.

  No build changed: the 6 manifest hashes and parity are unchanged.
- **Rush inputs, learned (Task 40b-1, 2026-12-08; 0 games; docs/EARLY_DEFENSE_AUDIT.md §6).** Instead of scripted rush
  postures, the audit's `RushSignals` became MacroNet inputs (`gary/policy/rush.py`): 10 numbers for what was seen
  (enemy halls, production, gas), where (a proxy within 30 tiles, static defense within 12) and when (fighters at the
  door), one fog-faithful calculator in play and in the data, every race, 0 after 10:00. Extracted for all 37,494 macro
  games (`ingest/rush_dataset.py`; the PvP macro arrays rebuilt), parity with play 0 on 7 player-games; a floating
  Barracks is no proxy (it was 39% of TvT). T, P and Z retrained with each dev recipe, with and without them:
  - no held-out regression (every model within 0.002 of its deployed one);
  - the crisis odds in Gary's 40 early losses move only where the pros' own choices move: Zerg's Zergling odds .20 to
    .24 (gone when the inputs are zeroed), Terran's top-1 stays the SCV, Protoss already favours Gateway over Nexus;
  - the pros' Terran and Protoss keep 40-44% workers with enemies at the door; the Zerg turns to fighters (.31 to .52);
  - the records: gt1dev's dice decoder drew an economy choice over a top-1 fighter 91 times; gz1dev's alarm build
    decided 114 crisis choices, bypassing the model.

  Opt-in options, in none of the six manifests: `rushmacro` (the rush models) and `pullfix` (the pull's cap of 8 only
  from 6:00, and a natural with no town hall counted; the first pull 13-196 s earlier on 8 recorded crises). Next: the
  Task 40b-2 drills (R1-R3 paired on map and seed, then G1-G3 and Steamhammer), after review.
- **Why the crisis choices are lost (Task 40b-1b, 2026-12-08; 0 games; docs/EARLY_DEFENSE_AUDIT.md §7).** No posture,
  override or option added; the six manifests and `parity.json` unchanged.
  - **The Protoss Nexus against a pool:** no hold, odds mass or queue. The dice drew the hall from the model's own odds
    (10.6% at 1:34 in the 4-pool loss), the goal waited 30 s for its money without asking the model again (the pool
    was seen in that window), and the walking Probe placed it unchecked. Asked again at the pool's onset, every model
    still gives the hall 14%: it turns only when the Zerglings move. The Terran losses show the same pattern (10 of 22
    games), and so do normal games (11 of 12 GT331a Terrans): re-asking held goals has nothing to discriminate on.
  - **Threat-gated sharpening (door, proxy or static near): no clear, safe win.** In T it removes 56 of 67 expected
    crisis mis-rolls but adds only 3 points of fighters (half a fighter a game) and drops the Bunker; in P and Z it
    moves odds to workers (+10 points) and fighters fall. The gate is clean by 5:00 (0-3 false starts in 8-12 normal
    games a side) but opens on 7-20% of mid-game decisions to 10:00; the "pool, one hall" variant opens on 65-70% of
    PvP mirror time.
  - **ZergPosture:** today's model no longer drones in the 5:00-9:00 ZvT push (Drone 9-14%, fighters .41 with the alarm
    on); the rush model reacts the same. In the early losses, turning the alarm off would add about one Drone in four
    crisis decisions. The existing `noalarm` option composes with `rushmacro`.
  - **Correction to Task 40b-1:** its forensics cache was keyed without the map, so 9 of 22 Terran losses were read
    from another map's game. Re-run: the rush model does shift the Terran a little (top-1 Marine 194 against the
    control's 177, expansions 15 against 36, Marine and Bunker odds +2.8 points).

  Task 40b-2, trimmed: R1 TvZ gt1dev, +`pullfix`, +`pullfix+rushmacro`; R2 PvZ gp1dev, +`pullfix`; R3 ZvT gz1dev,
  +`rushmacro`, +`rushmacro+noalarm` (that arm must also pass G2 on the ZvT macro round). G3 recommended as "0 early
  losses and G2's bars in the mirrors", not identical records.
- **The rush drills (Task 40b-2, 2026-12-08; 192 self-play games, 64 pinned Steamhammer games; docs/EARLY_DEFENSE_AUDIT.md
  §8).** Bars written before the games (§5.2, §7.4, §8.1), each arm paired on map and seed with the dev build:
  - **R1 TvZ** (vs `gz1dev+told9`, 16 games): gt1dev 5/16 early losses, +`pullfix` 5/16 (the same 5),
    +`pullfix+rushmacro` 6/16; the bar ≤ 3/16 fails, so the `rushmacro`-only ablation wasn't run. Workers at 6:00 pass
    (24 and 23 against the pros' 20.5). gt1dev orders its second Command Center at about 2:51 and meets the Zerglings
    with 0-2 supply of army; `pullfix` lifts the cap of 8 into 9-16 Zerglings (47 of 124 pulls before 6:00, the
    baseline 0 of 44) and its natural anchor loses SCVs on the walk (84 against 14).
  - **R2 PvZ** (vs `gz1dev+told27`: the PvZ table has no style 9; zergling pressure in 9 of 16 games): gp1dev 1/16,
    +`pullfix` 1/16, failing "≤ half the baseline's"; walk losses 17 against 4.
  - **R3 ZvT** (vs `gt1dev+told4`, 8 games): gz1dev 1/8, +`rushmacro` 0/8, +`rushmacro+noalarm` 0/8.
  - **G1-G2** (ZvT macro, 16 games): the alarm started 22 times in 8 games for gz1dev, 26 in 10 for `rushmacro` (fails
    ≤ 1 per 32), 0 for `rushmacro+noalarm`. Both arms: 0 early losses, workers at 8:00 +3, second Hatchery +3.1 s,
    supply score +0.016 [−0.109, +0.156] and +0.062 [−0.062, +0.188]. Without the alarm, the 5:00-9:00 push window:
    Drones 15% of decisions (13%), 29 Drones at 9:00 (25.5), army 16.5 (20.5), 0 games lost (1).
  - **G3 ZvZ** (8 games): 0/8 early for both arms, supply −0.062 [−0.219, +0.094]. An informational ZvP round (8 games):
    early losses 1 to 0, workers +4, supply −0.062 [−0.125, +0.000], so a 16-game ZvP macro check is next.
  - **R6 Steamhammer, pinned openings** (8 games a build; docs/EXTERNAL_BENCH.md §9): T 8/8 early with every arm, P 7/8
    (8/8 with `pullfix`), Z 5/8, 4/8 and 5/8; without the alarm, BunkerNatural was lost at 3:47 (held to 9:46 with it).

  **Folded:** `rushmacro+noalarm` into gz1dev, gz0.34dev (`66f6a096ac6a` → `60489c0b927f`); gt1, gz1, gp1, gt1dev and
  gp1dev unchanged. `pullfix` and the Terran `rushmacro` stay opt-in. Next: the opening read before the door (the rush
  inputs into the build's choice, learned), not the pull. The Zerg critics (TvZ, PvZ, ZvZ) were trained again on the
  wider view (`train/value.py` fills the rush inputs; TvZ held-out win AUC pros 0.679, Gary 0.891), so `--gg` reads
  gz1dev again. The gate: every test passes but tests/test_inputs.py (#67's count-timing lines).
- **The live human games 7-10 (Task 41a, 2026-12-09; 0 games).** Four live games on d0a5c86 against gz0.34dev,
  gp0.43dev and gt0.60dev (runs/human7_zvx.\* to runs/human10_zvz.\*); their failures are #72.
  - **Placement notes (game 9, a bug):** a Science Facility whose SCV was lost going to a contested natural. The
    placement model drew the natural each tick and the contested swap moved it to the main; the two notes shared one
    key, so each was said again every tick (552 and 558 times in a minute). There was no retry of the build. Each note
    now has its own key and is said once (gary/agent/executor.py `contested_said`; tests/test_trunk_retry.py).
  - **Small squads at home (game 10):** under the army model's 4 supply and out of the fight layer's 12-tile watch, 4
    Zerglings stood 101 s while 3 enemy Zerglings killed the main. Option `homedefend` (STOP-GAP, opt-in) sends them.
  - **Parking under attack (game 10):** a parked Spire kept its 200 minerals from Zerglings. In the rush drills, builds
    were parked in 40% of the Zerg's decisions with the door open (453 of 1,129), 36% otherwise; most parked under
    attack were defensive; a fighter refused for a non-defensive build's money happened 27 times in 72 Zerg games and
    never for T or P. Option `parkyield` (STOP-GAP, opt-in) lets fighters take that money.
  - **No Comsat scans in game 9:** no Comsat Station was built (the Comsat due fired at 4:00, but no Academy came
    before the trunk's at 14:48).
  - All six manifests unchanged (gt1, gz1, gp1 and the dev builds hash the same).
- **The cross-race scouting upgrade (Task 39b, 2026-12-07; 120 drill games, 24 seeded Steamhammer games;
  docs/SCOUTING_AUDIT.md §4.0-4.6).** At 0 games: the pros' first Comsat under Zergling pressure (bio Terrans keep it:
  by 6:00 in 88 / 81 / 59% for 0-2 / 3-5 / 6+ Zergling orders by 4:00; mech Terrans 8%) and their scouts' last minute at
  the main. Five options, pre-registered with per-race bars before the drills: `scoutpath` (the stuck scout routed
  around neutral blockers, `gary/terrain.py` detour, a unit test on the Colorless Fate start pair), `watchpro`,
  `comsatdue`, `flyercheck`, `postsmain`, each a tagged STOP-GAP. Drills, paired on the same maps and seeds:
  - Terran: plan tech seen by 6:00 / 8:00 20 / 40% to 53 / 73%, but SCVs at 8:00 -2 (-5 against told9), traced to
    `watchpro`; the told9 Colorless Fate SCV was routed and then killed short of the main. Folded: `comsatdue`
    (gt0.60dev).
  - Protoss: a Corsair over the main by 8:00 in 12 of 12 (from 3), plan tech by 8:00 31 to 75%, the Probe at the
    Colorless Fate main 2 of 2 (from 0); Probes at 8:00 -3.5 with `watchpro`. Folded: `scoutpath`, `flyercheck`
    (gp0.43dev). A `watch` bug found and fixed on the way: a Probe's hurt share was taken of an SCV's HP.
  - Zerg (ZvP): the main looked by 6:00 on 2-start maps 4 of 4 (from 0), but plan tech seen not up (the Overlord leaves
    at 4:30). Not folded; gz1dev unchanged, and `postsmain` does nothing in ZvT (SB39c frame-identical).

  gt1, gz1, gp1 and parity unchanged. The Steamhammer read is in docs/EXTERNAL_BENCH.md §8 (B003): TvZ 1-5-2, PvZ
  0-6-2, ZvT 1-7-0 (B002 0-6-2, 0-3-5, 0-8-0, unseeded, so not paired); TvZ's main looked by 8:00 100% (B002 50%).
  The gate: every test passes but tests/test_inputs.py, which fails the same way at the commit before Task 39b (the
  Zerg's macro and placement inputs off at 23-50% of moments; gz1 untouched here).
- **The cross-race scouting audit (Task 39a, 2026-12-07; 0 games; docs/SCOUTING_AUDIT.md).** `eval/scouting_audit.py`
  re-plays 1,498 held-out pro player-games and 440 of Gary's (the GT/GP 330b-331a rounds, the Z*337 style drills and
  B002). For each it records looks at the enemy main and tech at 2-8 min, by means, and the first worker scout.
  Plan tech seen given it stood, at 6:00 / 8:00:
  - TvZ 22 / 43 against the pros' 57 / 71;
  - PvZ 23 / 56 against 29 / 79;
  - ZvP 13 / 47 against 52 / 71;
  - ZvT 21 / 47 against 26 / 43 (near the pros).

  The causes:
  - On Colorless Fate the ground scout is trapped by a neutral egg wall. `_scout_stuck` checks the order, not
    progress.
  - The T/P scout goes home after one circle: about 24 s, against the pros' 30-42 s until killed.
  - Against pressure styles there is no Comsat before 8:00, so no scans (0 of 16 by 6:00 in ZV/ZF337o).
  - No Corsair main checks: the pros' PvZ plan tech is first seen by Corsair in 78 of 114 games.
  - Zerg Posts never put an Overlord over a 2-start main, and leave a 4-start one once the hall is seen.
  - The belief's "looked" needs one look at half cover, which a worker can't give.

  B002's TvZ "0 of 8" is mostly games lost before 8:00 (2 alive). The ranked Task 39b plan with pre-registered bars is
  §4 there. No build changed.
- **Steamhammer baseline v1, B002 (2026-12-06; 28 games on 8 ladder maps, up to 20 min; docs/EXTERNAL_BENCH.md §6).**
  A benchmark and diagnosis only: no build changed, nothing trained.
  - **The map check:** all 8 maps (2- and 4-player) played 4 minutes with no crash or desync. All 28 B002 games ran
    clean, and both sides' replays agree in every game.
  - **Results** (W-L-T):
    - TvZ gt1dev 0-6-2 (9.6 min on average);
    - PvZ gp1dev 0-3-5 (16.1 min);
    - ZvT gz1dev+trunk 0-8-0 (10.8 min; Steamhammer ended on 94-178 supply);
    - the gt1 reference 2-2-0 (13.2 min; not paired).
  - **Ranked blind spots:**
    1. No early defence against Zergling pressure (8 games, all lost by 7:53). gt1dev built no Bunker in any game; gt1,
       with its alarm posture, built one by 3:00 in all 4 games and held all 3 pool all-ins it met.
    2. gz1dev is out-droned and over-run from the start in ZvT (8 of 8 games): 6-13 drones at 3:00 against 11-16
       SCVs, and Vultures killing the drones in mech games.
    3. The enemy main isn't scouted (TvZ 0 of 8, PvZ 2 of 8 by 8:00). The belief's top read was "spire first" in 16 of
       16 Zerg games at 4:00 and 6:00, and "zergling pressure" stayed at 0.05 or less through 4:00 in 15 of 16.
    4. `PREP_VS_LURKER` and `PREP_VS_DEN` never fired in time. The contrast gate held them at P_pro 0.82-0.84 (TvZ k7,
       PvZ k3 and k5), and k6's anti-lurker plan came by the late-sighting path at 15:52. There were no false starts,
       gas holds or retry pauses.
    5. Money banked in long games (5 games).
    6. Won PvZ positions not closed (k1 and k2: 143 and 200 supply against 2 and 12.5).
  - **The observed directives were on time:** `PREP_VS_MECH` came on at 4:31-5:01 in all 3 mech games (once falsely,
    for 30 s). `PREP_VS_MUTA` was right in both Mutalisk games, but on by default in the pool all-ins too.
  - **Caveats:** 8 games per cell on Steamhammer's random openings; the reference isn't paired; command results aren't
    reported; Steamhammer runs on BWAPI 4.2; ties aren't adjudicated.
- **The external-bot benchmark harness: Gary against Steamhammer in a lockstep OpenBW network game (2026-12-06;
  2 games, plus 3 smoke games; docs/EXTERNAL_BENCH.md).**
  - **Feasibility:**
    - WSL2 has no compiler and no passwordless sudo, so the build is native Windows.
    - OpenBW's BWAPI fork (LGPL-3.0) builds unchanged with MSVC against `external/openbw`.
    - Steamhammer 6.2.4 (MIT, from its source release) compiles unchanged against the fork's BWAPI 4.2 headers.
    - Both live in `external/bench` (gitignored), and git holds no third-party files.
    - Game data comes from Gary's extracted files (there is no 1.16.1 install), packed by the new `eval/mpq_write.py`
      into `data/bench`; the ladder maps go there too, as `.scm`.
    - A single-player Steamhammer test game played and saved a replay.
  - **Gary's side:**
    - `env/gary_env.dll` gained a LAN mode: OpenBW's own sync protocol over TCP, a lockstep peer of the bot's
      `BWAPILauncher`.
    - `gary/lan_env.py` `LanGame` is `gary.env.Game` with networked `act`/`step`. Gary plays through the
      HumanInterface as in headless games, saving the replay, POV, trace and records.
    - `eval/external_bench.py` covers setup, the bot folder, the runner and the summary.
    - `adapters/external_bench` has the build scripts.
    - Lockstep was checked: Gary's and the bot's replays play back identically.
  - **First games** (Fighting Spirit 1.4, Steamhammer Zerg):
    - gt1dev **lost** at 7:26 to 11Gas10PoolLurker. Five Marines died one at a time; six Zerglings killed the
      Barracks and natural; money banked into research; four Lurkers at 5:30. The belief read Mutalisks with the
      main never looked at, and the anti-lurker plan stayed under its bar.
    - gp1dev **won** at 11:57 against 9PoolHatchSpeedAllIn: Zealots and up to 6 Cannons held it; then an expansion,
      Corsairs and Zealots.
    - Coach Q1-Q5 answer cleanly on both. Smoke games ran Steamhammer as Terran and Protoss against `gz1dev+trunk`.
  - **Tests:** tests/test_external_bench.py (9 cases: the MPQ writer, the launcher's settings, the bot's record, the
    result, LanGame on a stand-in). The full suite passes with parity unchanged (the rebuilt `gary_env.dll` adds
    functions only).
- **ZvT Zerg Step 2a: gz1dev's games read offline, own style rejected, `gz1dev+trunk` observes `PREP_VS_MECH`
  (2026-12-06; 0 league games; docs/ZVT_TRUNK.md §8).**
  - **gz1dev's games** (GT330b + GT331a, 64; eval/style_field.py). The Terran's plans come from the v2 taxonomy, via
    taxonomy/label_all.py `terran_style`: bio 48, Factory and Starport 14, Factory and vultures 2.
    - The TvZ_Z belief on them: Brier 0.419 / 0.179 / 0.024 and top-1 72% / 91% / 97% at 4:00 / 6:00 / 8:00 (the
      pros held out: 0.339 / 0.095 / 0.037). At 4:00 it over-reads Factory and vultures (mean 0.32 against a 3% rate).
    - By 10:00 against Factory and Starport, gz1dev has a Spire in 43% of games and Scourge in 7% (the pros: 86% /
      61%), but Lurker Aspect in 100%. Against bio it has Lurkers in 23% (the pros: 70%).
    - Its mech games were all its style 6: gt1dev's and gz1dev's style rolls are seed-correlated in league rounds.
  - **Own style (v2a), the rule written first (d349f4c): rejected, pinned on v1.**
    - Passed: held-out log-loss gain 0.054 [0.048, 0.060]; bio false starts 5.3% (v1 2.4%); gz1dev's 16 Factory
      games taken 16 at 180 s (v1: 4, median 390 s).
    - Failed: the per-style bar. Styles 2 and 3 drop from 67% to 28% and from 64% to 16% of Factory games taken.
    - v2a's gain on gz1dev's games is style 6's base rate: with style 6 forced, it also takes 75% of bio games.
    - `PREP_VS_BIO` stays measured only.
  - **Wiring (opt-in only):**
    - The TvZ_Z belief and the v1 `PREP_VS_MECH` table are pinned in `manifests.TRUNK_ZVT`. `trunk_for` adds them to
      a Zerg build's trunk only, so the six default and dev manifests stay byte-identical (hashes checked) and
      parity.json is unchanged.
    - trunk.py: `DIRECTIVES[("Z","T")]` is a Spire, then Scourge, in observe mode.
    - The Zerg's items are counted as the pros' are (`_zerg_units`): eggs and morphs from orders, a Greater Spire
      counts as a Spire, an item once had is kept.
    - Coach names the Terran and words the anti-mech read.
  - **Check games** (runs/t33, 10 min, gz1dev+trunk against gt1dev): every read at backoff level 0 (30 of 30).
    - Told Factory and Starport: the read was on at 4:31-5:31, the Spire at 4:07, the first Scourge at 6:52 and
      counted.
    - Bio: the read stayed off.
    - No errors; Coach Q1-Q5 read cleanly.
  - **Tests:** tests/test_zvt_trunk.py (7 cases) and the full suite pass, test_matchups in all 6 matchups for the
    default, dev and +trunk builds included.
  - **Step 2b proposal (§8.4):** decorrelate the bots' style rolls in drills, then `PREP_VS_MECH` as goals on
    told-mech drills paired with observe (bar: Scourge in Factory games up from 7% toward 61%, no rise on bio).
- **The trunk's third race, ZvT Zerg, Step 1 offline (2026-12-05; 0 games; docs/ZVT_TRUNK.md).**
  - **Data:**
    - every modern TvZ game already had the detected view (2,426), so nothing was rebuilt;
    - 15 Zerg sight radii fixed to Brood War's (tech buildings 8, Creep Colony 10, Extractor 7, Broodling and
      Infested Terran 5, Cocoon 4); the Terran's gaps were left for a TvZ_T refit;
    - the PvZ_P and TvZ_T states are unchanged (150 games each rebuilt, 0 samples differ);
    - sighting states for 2,424 games. The Zerg pros know the Terran's main at 4:00 in 30% of games (the Terran
      pros: 76%), and only 23-29% on 4-player maps.
  - **The belief** (TvZ_Z V2, cross-fitted, not pinned): the Brier against the floor is -0.185 / -0.427 / -0.478 at
    4:00 / 6:00 / 8:00, ECE 0.008-0.013. The Terran's plan shows in its army in the field (Medics, Vultures, Wraiths),
    so unlooked it is not at the base rate: top-1 right 95% at 6:00, calibrated. Plans: bio 64%, Factory and vultures
    22%, Factory and Starport 13%, two-Barracks 1%.
  - **Scouting:** gz1dev sees the Terran's tech about as the pros do (Factory by 8:00 39% / 42%, Starport 40% / 30%,
    Wraiths 88% / 82%), mostly with Mutalisks.
  - **The pros' choices:**
    - no candidate passed every bar on one plan;
    - Spire, Mutalisks, Sunkens and a third Hatchery are base rate;
    - Lurker Aspect against bio: taken 95%, false starts 9.2%, but P_pro 0.40 against 0.32 (+0.08, under 0.10);
    - Scourge against the two Factory plans merged (exploratory): taken 68%, false starts 2.6%, +0.15;
    - Spores against Wraiths: rare (19% of Factory-and-Starport games), and the table can't take it.

    `PREP_VS_MECH` and `PREP_VS_BIO` are in BRANCHES_BY[("TvZ","Z")], measured, not wired. TvZ_T's and PvZ_P's
    tables rebuild cell-identical.
  - **The ceiling audit:**
    - the gaps are 0.165 and 0.142 nats (AUC +0.10 / +0.14);
    - both are closed cleanly by two facts: own style and time (55%), own style and own Drones (53%);
    - no discovery.
  - **gz1dev's stop-gaps:** it has no plan read, and the trunk would replace none of them, only add goals.
  - Step 2 proposal (§7): read gz1dev's own games offline, then the own-style field, then `PREP_VS_MECH` in observe
    mode. Nothing wired; parity unchanged; the unit tests, smoke, zerg smoke and matchups pass.
- **The two guardrail regressions fixed: gt0.59dev and gp0.42dev, the guardrail again (2026-12-05; 64 games).**
  - **Fixes:** `canhit` no longer holds the Medic (gary/races.py UNARMED without it: its fire and close in are the
    attack-move that takes it along with its Marines, healing); `trunklate`'s PvZ trigger is a Lurker or a Lurker Egg
    only, no Hydralisk Den (gary/agent/trunk.py LATE_SIGHT). Unit tests: tests/test_human56_fixes.py (the Medic never
    held, the Vessel, Observer, High Templar, Dropship, Shuttle, Defiler and Queen still are; a late Den alone scores
    nothing). gt1dev is gt0.59dev, gp1dev gp0.42dev; gt057dev and gp040dev (the controls) untouched by either fix.
  - **Rounds:** GT331a `gt1dev` and GP331a `gp1dev`, 32 games each on Task 30's maps and seeds, paired against the
    same controls GT330b and GP330b (played once, on disk). Task 30's bars, as written:

    | Bar | TvZ GT331a − GT330b | PvZ GP331a − GP330b |
    |---|---|---|
    | 1. Paired, supply | −0.016 [−0.062, +0.031] ✓ | −0.008 [−0.055, +0.039] ✓ |
    | 1. Paired, critic | −0.006 [−0.074, +0.063] ✓ (no second 32 needed) | +0.030 [−0.036, +0.106] ✓ |
    | 2. Gap per window | none worse; all −0.017 [−0.043, +0.006] ✓ | none worse ✓ |
    | 3.1 Trunk goals dropped / longest goal | 0 against 3; 45 s ✓ | 0 against 0; 29 s ✓ |
    | 3.2 Macro decisions a minute at 10-20 | 18.36 against 18.93 (−3%) ✓ | 19.07 against 17.98 ✓ |
    | 3.2 Bank at 15:00, median of each arm | 2,027 against 1,748: **+278, over the 150 bar** | 1,053 against 906 (+147) ✓ |
    | 3.2 Bank at 15:00, paired | +5 [−406, +422], median pair −60 | +160 [−121, +465], median pair +20 |
    | 3.2 Workers at 15:00 | 54 against 55; paired −1.2 [−3.8, +0.9] ✓ | 51.5 against 51.5 ✓ |
    | 3.3 Spire-first starts | 6 / 19, of which 1 without Lurker Aspect researched by then (gt0.57dev 1 / 19) ✓ | 2 / 31 (6%), both after Lurker Aspect ✓ |
    | 3.4 Medics, Marines | Medic fire/close in 33.5 a game against 36.1; Marines lost 43.2 against 39.5, paired +3.8 [−1.1, +8.8] (was 51.2) | — |
    | 3.4 Others | Vessel fire/close in 0; Marine, Goliath, Tank, Vulture ≥ 80% ✓ | Zealot 82%, Dragoon, Archon ≥ 100%; Corsairs 9.4 a game ✓ |
    | 3.5 Asks in a row | at most 2 ✓ | at most 4 ✓ |

  - **The bank bar:** missed as written on the arms' medians (+278); paired game by game there is no inflation (mean
    +5, the median pair −60), and the games where a trunk goal acted bank less than their pairs (−560 [−1,333, +261],
    n 12). Read as the medians' spread across divergent games, not the fixes holding money; reported for the user's
    call.
  - **TvZ's spire-first starts:** 5 of the 6 were late sightings of real Lurkers or Eggs after the Zerg's Lurker Aspect
    (8:49-10:09); the one other is the same belief start as gt0.57dev's (Colorless Fate 4004, 7:01).
  - **The gate** (0 league games, runs/t31/suite.log): every unit test (tests/test_human56_fixes.py, test_pvz_trunk,
    test_trunk_retry, test_trunk_faithful among them), smoke, Zerg smoke, pairs, live (test_live_strategy and
    test_live_protoss included), parity unchanged, all 6 matchups for the default, dev (gt0.59dev, gp0.42dev), hands_b
    and hands_c builds. tests/test_inputs.py fails on the same inputs as at 1e16db3 (Task 29), not this change's. gt1,
    gz1, gp1 and gz1dev unchanged (the same manifest hashes).
- **Task 29's fixes in paired guardrails: gt0.58dev and gp0.41dev against their pre-fix builds (2026-12-05; 128
  games).** The bars, written before the games:
  - **Arms** (each 8 ladder maps × seeds 4004-4007 = 32 games, 20 minutes, `--gg 0`, against gz1dev unforced):
    TvZ GT330a `gt1dev` (gt0.58dev) against GT330b `gt057dev`; PvZ GP330a `gp1dev` (gp0.41dev) against GP330b
    `gp040dev`. `gt057dev` and `gp040dev` are the dev builds of commit 1e16db3 frozen under their own names
    (gary/agent/manifests.py; their manifests equal that commit's gt1dev and gp1dev key for key); no other build changes.
  - **Noise** (eval/paired.py's spreads on earlier pairings): TvZ by supply sd 0.29 (RA314a/RB314a): 32 pairs resolve
    ±0.085 (90%), detect 0.13; the critic sd 0.44: ±0.13, detect 0.19. PvZ by supply sd 0.036 (RG327a/b): ±0.010;
    the critic sd 0.043: ±0.013.
  - **Bar 1, the paired score** (eval/paired.py `--grade all`, the fixed build against its baseline): by supply and by
    the critic, the lower 90% bound at or above -0.09. In TvZ 32 pairs' interval is about as wide as the bar, so a
    miss whose mean is within noise (t above -1.645) is inconclusive, not a regression: the second 32 pairs (seeds
    4008-4011) are played and the bar read on all 64. A regression is a lower bound under -0.09 with t at or below
    -1.645 on all the pairs played.
  - **Bar 2, the gap to the pros per window** (eval/gap_windows.py, all, macro and fight): no window further from the
    pros with its 90% interval clear of 0; the rounds' own gap scores (2-4, 5-7, 8-10, 11-14, 15-20 min) reported.
  - **Bar 3, the fixes' health** (each round's records; the fixed arm against its baseline):
    1. trunk goals dropped a game not above the baseline's; no trunk goal kept waiting past 90 s;
    2. no stall: macro decisions a minute at 10-20 min not below the baseline's by more than 10%; the median bank
       (minerals and gas) at 10:00 and 15:00 not above the baseline's by more than 150, workers within 3;
    3. directive starts in games whose Zerg went spire first (the pros' rule on the replay): at most 10%;
    4. `canhit`: no Science Vessel given fire or close in (TvZ); the fighters that hit both air and ground or ground
       alone (Marine, Goliath, Siege Tank, Vulture; Zealot, Dragoon, Archon) given fire or close in a game at least
       80% of the baseline's; Corsairs still given fire or close in (at Overlords and air);
    5. `trunkretry`: no item asked more than 4 times in a row.
  - **Then:** Coach Q1-Q5 on one game with a late sighting or a trunk goal kept waiting. If bars 1-3 hold in both arms
    the fixes stand; if one fails, no code changes: the option behind it is found in the records and reported.
  - **Results (GT330a/b, GP330a/b, 128 games; runs/t30/): both arms catch a regression, each traced to one option.**

    | Bar | TvZ (gt0.58dev − gt0.57dev) | PvZ (gp0.41dev − gp0.40dev) |
    |---|---|---|
    | 1. Paired, supply | −0.031 [−0.070, +0.016] ✓ | −0.008 [−0.055, +0.039] ✓ |
    | 1. Paired, critic | −0.060 [−0.146, +0.021], t −1.15: misses −0.09, inconclusive | +0.053 [−0.000, +0.118] ✓ |
    | 2. Gap per window | no window worse; all −0.030 [−0.062, −0.004] (nearer the pros) ✓ | no window worse ✓ |
    | 3.1 Trunk goals dropped / longest goal | 0 against 3; 45 s ✓ | 0 against 0; 39 s ✓ |
    | 3.2 Macro decisions a minute at 10-20 | 18.92 against 18.93 ✓ | 18.33 against 17.98 ✓ |
    | 3.2 Bank at 10:00 / 15:00 (median) | 844 / 1,919 against 734 / 1,748: **+171 at 15:00** | 537 / 1,029 against 534 / 906 ✓ |
    | 3.2 Workers at 10:00 / 15:00 (median) | 41 / 51 against 43.5 / 55: **−4 at 15:00** | 46.5 / 51.5 against 47 / 51.5 ✓ |
    | 3.3 Starts in spire-first games | **9 / 19** against 1 / 19 | **9 / 31** against 0 / 31 |
    | 3.4 `canhit` | Vessel fire/close in 0 (was 15.4 a game); Marine, Goliath, Tank, Vulture ≥ 80% ✓ | Zealot 84%, Dragoon, Archon ≥ 100%; Corsairs 9.1 a game (was 14.9) ✓ |
    | 3.5 Asks in a row | at most 2 ✓ | at most 4, 2 paused ✓ |

  - **PvZ: `trunklate`'s Hydralisk Den trigger.** All 9 spire-first starts came from a late sighting of a Hydralisk Den
    (10:00-15:59); 7 of those 9 Zergs never researched Lurker Aspect. A Den after 10:00 is common in spire-first play,
    and read as "lurkers first, certain" it scores the pros' top cell (73%). Those 9 games bank +332 [+19, +744] more at
    15:00 than their pairs (the directive's goals kept waiting). Recommended: drop the Den from PvZ's LATE_SIGHT, keep
    the Lurker and the Lurker Egg.
  - **TvZ: `canhit` holds the Medics.** The Medic is in races.UNARMED, so the learned roles' Medic "fire" and "close in"
    (36 a game in gt0.57dev: the attack-move that takes Medics along with their Marines, healing) became "keep": 85
    "can't hit" notes a game, the Medics left behind. Marines lost 51.2 a game against 39.5. The deficit sits in the
    21 games without a late start: workers at 15:00 −5.9 [−9.8, −2.3], the critic −0.115 [−0.229, −0.009]; with no
    directive started there, `canhit` is the only Task 29 option acting. Recommended: exempt the Medic from `canhit`
    (its attack-move heals; RoleRules already keeps Medics with the group). Not attributed by an ablation (no games
    beyond the 128): an arm `gt057dev+trunkretry+trunkhold+trunklate+trunkcomsat` against gt1dev would confirm it.
  - **TvZ's spire-first starts are real Lurkers:** 8 of the 9 were late sightings of a Lurker or Lurker Egg (the Zerg's
    Lurker Aspect at 9:16-10:56, after its Spire); the one belief start (Colorless Fate 4004, 7:01) matches
    gt0.57dev's 1 of 19. The bar counts the opening; these Zergs went lurkers later, as the human did.
  - **Coach** (runs/t30/coach_\*.txt): GT330a Attitude 4006 at 12:00, Q2 "At 11:49 Gary saw a Lurker Egg itself, after
    10:00 ... 96% of 48 pro games in that spot did, so Gary began it"; GP330a Backrooms 4006 at 10:00, Q3 ties the
    Robotics Facility to the Den sighting and its cell. Both faithful to the records.
  - **No agent code changed**; gt0.58dev and gp0.41dev stand as committed until the user's call on the two fixes.
- **The live human games 5 and 6: race-agnostic fixes, gt0.58dev and gp0.41dev (2026-12-05; 0 league games, 32
  check games).** Human game 5: a human Zerg against gt0.57dev (TvZ, style 2, mech); human game 6: a human Zerg against
  gp0.40dev (PvZ, style 22), both through the live bridge (runs/human5_tvz.\*, runs/human6_pvz.\*).
  - **The Protoss's lost buildings (game 6):** 28 build spots failed. Re-simulated against Gary's finished Pylons, 20
    of them had no power: 10 refused, 10 "order lost" (the game rejects an unpowered place click, so the Probe never
    set out). 6 of the other 8 were Citadel refusals at the field's very edge. Cause: the live bridge's placement
    check (`adapters/scr_bridge/src/observe.cpp` can_place) holds terrain, creep and units but not power, and the
    executor relied on the env's check; headless OpenBW's holds power, so league games never showed it. Fix: option
    `livepower` (gary/agent/protoss_executor.py site_ok): live only (`ScrGame.places_by_power = False`), a powered
    building needs a finished Pylon's field over its centre with 8 px to spare (on game 6's spots: 6 of the 8 edge
    failures kept out, 24 of the 27 buildings begun kept). The Terran's game had no such losses.
  - **Fire at what a unit can't hit (both games):** the learned fight roles gave a Corsair "fire" and "close in" on
    Hydralisks 18 times, and a Science Vessel's "fire" became an attack-move at Lurkers 8 times. The Corsairs were
    near the Hydralisks because the commit model sent the air group toward the Zerg's side about 20 times (overlord
    hunting, as the pros do). Fix: option `canhit` (gary/races.py can_hit by the units' weapons; gary/agent/roles.py
    `_hits`): no fire or close in for a unit that can hit none of the enemy's units in the fight's snapshot (its
    Overlords, workers and buildings counted), said once in 10 s. The pros' role labels couldn't be checked: the
    role datasets (data/interim/roles) aren't on disk.
  - **The starved Science Vessel (game 5):** the trunk's Vessel was decided at 9:06 with 8 gas and dropped at 30 s
    (gas 160), asked again and dropped at 10:08 (gas 228), while the dice's Vulture and Goliath and the re-asked Siege
    Tank spent the gas. Fix: option `trunkhold` (STOP-GAP, AGENTS.md "The trunk goal's money kept"): a trunk goal
    short of money its income pays within 90 s of its decision is kept (an order "waiting"); one given up has its cost
    held from the dice for 30 s, each passed-over decision in the "over" list, which Coach Q3 words ("its money kept
    for the trunk's Science Vessel").
  - **No detection directive after 10:00 (game 6):** the Lurkers came after 10:00, when the plan belief's samples
    end, so PREP_VS_DEN was never scored again. Fix: option `trunklate` (STOP-GAP, AGENTS.md "The late sighting"):
    after 10:00 a goals directive not started is scored once on a Lurker or Lurker Egg Gary sees (PvZ also a
    Hydralisk Den), the tech read as certain; a `late_sighting` record is the score's parent, worded by Coach Q2/Q3.
  - **The Comsat (game 5: Academy at 6:59, no Comsat all game):** the pros against lurker-first Zergs (games of 13+
    minutes, 250 sampled per style, data/interim/macro) build a Comsat by 12:00 in 92% of mech (style 2) games, 94%
    of style 3, 100% of bio, before the first Vessel in 85%, 80%, 98% (style 2 against other Zergs: 64%). Option
    `trunkcomsat`: TvZ's PREP_VS_LURKER gets an Academy and a Comsat Station after its two tanks.
  - **Coach:** the side read from the records (the one side, else the build in the file name), the matchup from the
    other side, the belief model's name or the units seen (Q1's styles and build orders by it, no longer "TvZ"); Q5's
    supply block by the race's provider (Supply Depot, Pylon, Overlord); Q3 counts every race's units apart from
    its buildings. Q1-Q5 at 6, 9 and 11 minutes on both games: runs/t29/coach_\*.txt.
  - **The folds:** gt1dev `+trunkretry+trunkhold+trunklate+trunkcomsat+canhit` (gt0.58dev), gp1dev
    `+trunkhold+trunklate+canhit+livepower` (gp0.41dev). gt1, gz1, gp1, gz1dev and parity unchanged.
  - **Check games (not league rounds, ladder maps, 16 minutes):** CK329u gt1dev+told2 against gz1dev+told6, 8 games:
    the Comsat in 7 of 8 (the one without: no Academy), every started PREP_VS_LURKER with its Comsat before its first
    Vessel or within a minute; no Science Vessel dropped (20 Vessel decisions in the round; a trunk goal kept "waiting" 20
    times; the dice's hold never needed); a Lurker after 10:00 started the directive twice (10:00, 10:17) and was too rare at the pros' table twice
    (12:44, 14:58); no Vessel given fire (26 "can't hit" notes). CK329q gp1dev+told22 against gz1dev+told26, 8 games:
    a late sighting in 6, one starting PREP_VS_DEN (KnockOut 10:00); the rest at cells where the pros took it under
    50%. Corsairs: fire 12, close in 14, "can't hit" 70 (RD328g before the fix: fire 53, close in 47, none held);
    the first check (CK329p, the fight's enemy list without Overlords) had held every Corsair order, hence the
    snapshot's targets. `livepower` does nothing headless: its test is the next live PvZ game.
  - **The gate** (0 league games): every unit test (tests/test_human56_fixes.py new), smoke, Zerg smoke, pairs, live
    (test_live_strategy and test_live_protoss included), parity unchanged, all 6 matchups for the default, dev
    (gt0.58dev, gp0.41dev), hands_b and hands_c builds. tests/test_inputs.py fails as it does at the last commit
    (the same nine inputs off their training data: Missile Turret and Hatchery counts, the Zerg's placement), not
    this change's.
- **PvZ Protoss Step 2d: the goal loop fixed (option `trunkretry`), the drills again, gp1dev promoted to gp0.40dev
  (2026-12-05; 33 games; docs/PVZ_TRUNK.md §11).**
  - **The loop's causes (RG327a Backrooms 4008):**
    - two Probes killed on the way to the natural;
    - one main tile whose place order was lost 5 times and never marked (only twice-refused spots were);
    - the trunk re-asking every 30 s regardless.
  - **`trunkretry`** (race-agnostic, tests/test_trunk_retry.py):
    - a failed ask waits 30, 30, 60, 120 s, and is paused after 4 in a row, left to the build model;
    - the goals' buildings stay 5 tiles off a failed spot for 150 s, and off a side where their worker was lost;
    - Coach Q5 words the asks again, the pause and the spots avoided.
  - **Drills** (RD328g goals+retry against RD328o observe, 11 lurker pairs):
    - an Observer by 12:00 91% against 64%;
    - the first Observer 101 s after Lurker Aspect, against 217 s (signed);
    - at most 2 asks in a row; Probes and bank +0.
  - **RB328a (Backrooms 4008):** 4 asks, then paused (was 16). Never built there: executor failures, open.
  - **All four bars hold:** gp1dev is gp0.40dev (`+trunk+trunkgoals+trunkretry`, no `fairask`). gt1, gz1, gp1,
    gt1dev, gz1dev and parity unchanged.
- **PvZ Protoss Step 2c: the fairask screen fails; the 48-game guardrail holds but for one goal loop (2026-12-04/05;
  128 games; docs/PVZ_TRUNK.md §10).**
  - **Attitude 4005's double Observer:** the first order was rejected by the game (the build model's High Templar spent
    the gas 14 frames before). The trunk re-asked after 30 s, as designed.
  - **Part A, fairask** (RF327a/b, 32 games): air questions per tick 0.69 against 0.70 (bar 0.85), orders done +4%, a
    Corsair over the main by 8:00 6% against 19%; supply +0.016 [-0.031, +0.062], the critics -0.081. It fails and
    stays off. The ask shortfall is the questions' timing, not the rotation (both kinds ~0.7 a tick).
  - **Part B, guardrail** (RG327a `gp1dev+trunk+trunkgoals` against RG327b gp1dev, 96 games, unforced gz1dev: 44/48
    spire first):
    - Paired supply -0.005 [-0.016, 0.000], gap windows within ±0.008, spire false starts 1/44.
    - But one goal loop: a Robotics Facility placed at a contested natural front was asked 16 times and never built
      (Backrooms 4008).
  - **Verdict:** hold; a race-agnostic backoff for failing trunk items first, then the told-lurker drills again.
- **PvZ Protoss Step 2b: the air orders' pipe, `PREP_VS_DEN` as goals on 16 paired told-lurker drills (2026-12-04; 40
  games; docs/PVZ_TRUNK.md §9).**
  - **The pipe:** every decided air order went out (446 of 456). The "lost third" is cadence: play's one-index rotation
    over a changing clusters list asked the air clusters at 71% of the data's 5 s ticks (1,700 of 2,391). Opt-in
    option `fairask` asks the cluster asked longest ago instead (tests/test_fair_ask.py), not yet screened in games.
    The Zerg's main is known enemy presence alike in play and data (gp1dev 58% / 82% / 89% by 5 / 6 / 7 minutes).
  - **The drills:** RD326g (`gp1dev+trunk+trunkgoals`, option `trunkgoals` new) against RD326o (`gp1dev+trunk`), gz1dev
    told 23 (lurker first), 16 pairs, 15 minutes; 11 pairs with Lurker Aspect.
    - An Observer by 12:00 in 91% against 64% (pros 84%); by 15:00 91% both.
    - Observer minus Aspect, median: 101 s against 217 s (pros 162 s).
    - Started in the 5 lurker games where the read fired (5 of 11 in both arms). Items all had within 240 s in 9/9
      starts; 2 double goals (a retry, an over-ask); Probes and bank paired median +0.
    - Spire false starts 0/8 (RD326s, told 20). 6 reads at level 2 (a sparse cell).
  - **As written, three bars miss:** by 15:00, the double goals, the level-0 reads.
  - **Coach** explains the goals game end to end. Step 2c proposed: fairask's own 16-game screen, then a 48-game
    guardrail before any promotion.
- **PvZ Protoss Step 2a: the Corsairs' scouting, the hydralisks-seen field, the opt-in observe wiring (2026-12-04; 0
  league games, 2 check games; docs/PVZ_TRUNK.md §8).**
  - **Corsairs** (gp1dev's 112 PvZ games against 300 pro games, re-played):
    - Timing: the Stargate is 30 s later (5:04 against 4:34), so the first Corsair is 36 s later.
    - Movement, the larger gap: over the Zerg's main by 8:00 in 14% against 55%.
    - The air commit model gives play the same keep odds as offline on gp1dev's replays (0.72 against 0.71: no input
      mismatch), but it is more passive than in the pros' states (about 3.4 orders a cluster-minute against ~4.5).
    - About a third of its orders leave no trace (2.4 done), and 24% of them go to the Zerg's main or natural.
    - Next: a pipe check; no stop-gap.
  - **The hydralisks-seen field:** held out +0.014 [0.011, 0.017] nats for `PREP_VS_DEN`, but the take goes (lurker-first
    games 75.6% to 0%; gp1dev's lurker games 7/12 to 0: the matched contrast is high too once hydralisks are seen).
    Rejected by the rule written first; v1 pinned.
  - **Wired, opt-in:** TRUNK's PvZ_P belief (V2) and `PREP_VS_DEN` (v1, 110 cells), `MODES` observe, Coach's words.
    gp1dev's default unchanged.
  - **A one-chain table's "b" padded in the scorer:** a check game showed play reading `belief|a` (level 3); now level 0.
  - **Gate passed:** unit tests (tests/test_pvz_trunk.py new), smoke, pairs, live, parity unchanged, and 6 matchups with
    the playing, dev and +trunk builds.
- **The trunk's second matchup, PvZ Protoss, Step 1 offline (2026-12-03; 0 games; docs/PVZ_TRUNK.md).**
  - **Data:** modern PvZ re-simulated with the detected view (2,660 games, 0 failed). 13 Protoss building sight radii
    corrected (9 to Brood War's 10). The sighting states for 2,658 games. The belief trainer renumbers plan ids
    (PvZ_Z's start at 20).
  - **The belief** (PvZ_P V2, cross-fitted): the tech part's Brier against the floor -0.007 / -0.064 / -0.181 at
    4:00 / 6:00 / 8:00 (intervals below 0), ECE 0.018-0.028; unlooked it stays at the base rates. Zerg plans: spire
    first 68%, hydralisks 15%, lurker first 10%, zergling pressure 2%.
  - **Scouting:** the pros see a standing Spire by 7:00 in 58% of games (Corsairs 63% of first sights), 76 s after its
    start; gp1dev 33% and 160 s (DP252a+b, RB274a, 112 games); its Lair 229 s against 71 s.
  - **The pros' choices** (eval/branch_discovery.py): anti-mutalisk play is base rate (Stargate 93%, Corsairs 91%,
    Forge 100% by +150 s from the Spire, against 87-89% and 82-86% from the Den). The one belief-moved reaction is
    detection: Robotics, Observatory, Observer against lurker first, taken in 83% of lurker games, P_pro 0.96 against
    0.20, but 14.6% false starts (46% in hydralisk games). Against the Den's tech (lurker or hydralisks,
    exploratory) it is taken in 69%, with 8.9% false starts. gp1dev against lurkers: an Observer by 10:00 in 1 of 12.
  - **The ceiling audit** (`--matchup PvZ --race P`): trunk log-loss 0.340 (AUC 0.883), +own style 0.346, ceiling
    0.261 (0.937); gap 0.079 [0.074, 0.084]. Top facts own Probes, time, own Gateways, enemy hydralisks seen; the top
    three close 49.6% (52.1% for the Den branch). Borderline by the rule, own tempo again; no discovery loop proposed.
  - **Built:** train/pro_branch.py keyed by matchup and race (BRANCHES_BY, game_state, moment, first_trains; TvZ's
    tables rebuilt identically, 367 and 162 cells); `PREP_VS_LURKER` and `PREP_VS_DEN` for PvZ_P (measured, not
    wired); the scorer sums an "A+B" tech; eval/tech_sighting.py and eval/branch_discovery.py. Nothing wired; parity
    unchanged.
- **Phase 3 step 2 and closure: the own-state fields tried, none adopted (2026-11-30; 0 games; docs/PHASE3_AUDIT.md
  §5).** eval/table_fields.py on the audit's folds and on Gary's own games (RA314a, LC311b, HP315p/b/c).
  - **Held out**, log-loss v1 / + own style (v2a) / + style and coarse economy (v2b): `PREP_VS_LURKER` 0.561 / 0.514 /
    0.485 (AUC 0.749 / 0.794 / 0.825), spire-first false starts 2.3% / 2.1% / 2.0%; `PREP_VS_MUTA` 0.477 / 0.450 /
    0.421 (AUC 0.775 / 0.809 / 0.843), its false "on" in lurker-first games 100% / 96% / 89%. Every gain's interval
    above 0.
  - **Gary's games:** lurker v2a loses LC311b's style-3 lurker start (9:00 to never); v2b with b_rank's and c_rank's SCV
    shortfall 4/6 to 3/6 starts, 45 s later; muta v2a delays a style-3 spire-first read 2:30 to 4:30, v2b never on.
    HP315b/c: no suppression (the muta read on more). Every difference is style 3, where the pros' answers come on their
    plan's clock, not the belief's.
  - **The decision (the rule as written):** none adopted; TRUNK keeps v1, play and parity unchanged. In, optional and
    versioned: `train/pro_branch.py --fields` (v1 rebuilt identically), the scorer's fields where a table names them,
    `OwnContext.style`, `ProFrequencyScorer.read`, `feature_set` in every branch_select, Coach's words for a v2 cell;
    tests/test_table_fields.py. Phase 3 closed, no discovery loop.
- **Phase 2 closed; Phase 3 step 1, the offline ceiling audit (2026-11-29/30; 0 games; docs/PHASE3_AUDIT.md).**
  eval/ceiling_audit.py (race- and matchup-parameterized; tests/test_ceiling_audit.py) on 2,422 held-out modern TvZ
  games, 36,998 moments, the V2 belief's own game-level folds; the decision rule written first.
  - **The choices** (trunk table rebuilt per fold / + own style / gradient-boosted ceiling on the full observable
    state): `PREP_VS_LURKER` log-loss 0.561 / 0.514 / 0.417, AUC 0.749 / 0.794 / 0.881; `PREP_VS_MUTA` 0.477 / 0.450 /
    0.342, AUC 0.775 / 0.809 / 0.900. Ceiling minus trunk 0.144 and 0.134 nats [intervals 0.125-0.149], largest
    unlooked and before 6:00.
  - **The residual** is the player's own state: depth-3 trees pick own Factories, style and SCVs (lurker) and own
    Command Centers and supply (muta); those close 61% (three facts) and 63% (two) of the gap held out. No enemy fact,
    sighting cover, map or spawn distance in either top five.
  - **The outcome** (P(won) at 4-10 min): the symbolic state at AUC 0.51-0.53, the full state 0.59-0.71; own supply and
    mutalisks seen close 53% of that gap.
  - **Verdict (the pre-written rule):** adopt the own-state facts in the tables on their own held-out check; no
    discovery loop; next a second matchup or live play-testing, the user's call.
- **The early G4 check: the card holds under b_rank and c_rank hands; the economy's upkeep is what they cost
  (2026-11-29; 24 games; docs/DIRECTIVES.md §15.4-15.6).** Options `hands_b` and `hands_c` (the manifest's `hands`;
  every build's default stays `pro`; all 6 matchups pass under each). `gt1dev+strict+told1` (gt0.57dev) against
  `gz1dev+told1`, the drills' 4 maps × 2 seeds, 11 minutes, under pro, b_rank and c_rank (HP315p/b/c):
  - **Milestones:** 95/96, 96/96, 96/96 met (drills 7/8, 8/8, 8/8); later and wider: the median delta -1.5, +3.0,
    +3.0 s, the interquartile range 12, 18, 19 s, the Starport +19, +36, +49 s.
  - **The macro gap to the pros**, against pro: 0-5 min +0.204 (b) and +0.283 (c), 5-10 min +0.155 and +0.195, every
    interval above 0. The workers: idle 1%, 5%, 7% at 0-5 min (pros 1%); 26.1, 20.6, 17.6 at 5-10 (pros 31.1); the
    bank 323, 428, 510.
  - **The hands:** APM 104, 64, 60; camera moves a minute 27.4, 16.8, 15.3. eval/reaction.py doesn't resolve on 8
    games (answers to a hit barely over the control in every profile).
  - **Phase 2's deliverables are all in gt1dev** (intent, ordercommit, the directives with answers.py retired, this
    check); closing it and opening Phase 3 is the user's call.
- **gt0.57dev: answers.py retired from gt1dev; the sighting states' scan cover fixed (2026-11-29; 3 check games;
  docs/DIRECTIVES.md §15.1-15.3).**
  - **The scan cover:** play read the sighting states about 20 frames after the sample, the data at it; a scan's eye
    ends 168 frames after its order while the game shows the sweep about 208, so play's read landed on a zero-cover
    look (the main 0.0 against 0.66). And play's state knew only scansample's scans, the data's every scan. Fixed: the
    features kept as of the sample's frame, and every scan Gary orders (the motor's list) in both sighting states.
    On the Attitude check game play's lurker odds match offline's within 0.02 in 15 of 16 samples (11 before), the
    largest gap 0.031 (0.054).
  - **The 15 uncovered lines** (RA314a, Spire+150 s): 9 in 4 games with no turret yet (4 behind a Command Center
    ordered after the Spire), 6 with turrets 11-29 tiles away. All 9 of gt1dev's are among them; A's 6 more: 2 just late
    (+153, +170 s), 1 late Command Center, 3 placed off the line. Placement and seconds, not fewer turrets.
  - **The fold:** gt1dev `+noanswers+trunk+scansample` (gt0.57dev), the caps off; the options idempotent; gt1, gz1, gp1,
    gz1dev and gp1dev unchanged. The gate passed with parity unchanged and all 6 matchups (playing and dev builds).
- **Retiring answers.py from gt1dev: V2 pinned, the 48-game replacement round (2026-11-28/29; 96 games;
  docs/DIRECTIVES.md §14).**
  - **The pin:** TRUNK's belief is V2 (the detected view with the sighting states). BeliefProvider now passes the
    sighting states to it (tests/test_trunk_modes.py). In one check game play matches offline within 0.02 in 11 of 16
    samples (largest 0.054, the sighting state's cover after a scan). The tables were kept (V2's rebuilt cells within
    0.012/0.018). The cap stays off.
  - **The gate passed:** all tests, parity unchanged, and all 6 matchups with the default and dev builds.
  - **RA314a** (`gt1dev+noanswers+trunk+scansample`) against **RB314a** (gt1dev), 48 paired games against gz1:
    - **The paired score:** supply +0.010 [-0.057, +0.078]; critic +0.103 [+0.005, +0.206]; critics +0.074
      [-0.009, +0.163]. W/L/time 0/9/39 against 2/8/38.
    - **Against the Spire:** the Engineering Bay by +150 s 100% / 100%; the first turret +69 s / +69 s (pros +96);
      turrets by +300 s 10 / 10. Settled lines covered by +150 s **74% against 85%** (pros 88%): the bar
      (not below gt1dev's) misses. Turrets by a line 49% / 61% (pros 44%). SCVs lost at 6-12 min +0.8
      [-1.0, +2.8].
    - **Guardrails:** the gap all -0.015, macro -0.021, fight -0.007 (A nearer the pros, inside the intervals);
      deaths alone 15% / 16%.
    - **Coach Q3:** 0 fixed-rule decisions in A's 12 answers (B's 4 sampled had 3), 56 citing the trunk.
    - **Against lurkers** (4 games a side): turrets 7 / 6 (pros 5), Siege Mode +196 s in both.
  - **Verdict:** one bar misses, the coverage, which compares against answers.py's scripted ring. Options for the
    user: fold; the coverage looked at first (0 games); or a second 48.
- **Fix A + B: the re-simulator's detected view, the belief refitted, the re-audit (2026-11-28; 0 games;
  docs/DIRECTIVES.md §13).**
  - **A:** resim/gary_resim.cpp writes `seen_detected` beside `seen` (a cloaked or burrowed unit only once detected,
    as gary_env's visible_to); the binary was rebuilt.
    - tests/test_resim_detection.py: equal to play's view in one game of every matchup plus the drill.
    - TvZ's macro dataset rebuilt for both eras (16,553 games, 40 min); train/plan_belief.py `--view detected`.
    - The sightings were already the detected view (gary.env), so they were reused.
  - **B:** the belief refitted on the detected view without (V1) and with sighting inputs (V2). Held-out tech Brier as
    before (V2 0.121 / 0.068 / 0.036 at 4/6/8 min); unlooked at the base rate; false PREP_VS_LURKER starts in
    spire-first pro games 1.8% and 1.7% (1.4% before). Not pinned.
  - **The re-audit on LC311b:**
    - parity 96 of 96 within 0.02 on the detected view (87 on the old view);
    - V2 reads lurkers 0.05-0.32 higher after 7:00 in 4 of 6 games;
    - PREP_VS_LURKER starts in 4 of 6, not 3, but the cap binds no earlier than 7:31, after Gary's 6:01-7:00
      turrets.
    - Even on the pros' data the start is +115 s after Lurker Aspect: a belief-gated cap can't act in the window.
  - Tests: resim detection, trunk_modes, directives, trunk_faithful, pro_branch, smoke and parity (unchanged).
  - **Options for the user's call:** keep A; pin V2 alongside a decision on the turret count (the 48 without the cap)
    or scouting.
- **The plan belief's lag in the told-lurker drills: the audit (2026-11-28; 0 games; docs/DIRECTIVES.md §12).** Read
  only.
  - **Method:** LC311b's 6 lurker-first games re-simulated through the training pipeline and scored with the pinned
    belief, against play's recorded odds at every sample.
  - **(a) Parity:** play and training agree within 0.02 in 87 of 96 samples. PlanMemory, plan_features, the windows,
    first-seen and the map category match.
    - The bug: the re-simulator counts burrowed and cloaked enemy units as seen without detection (sprite visibility
      only), while play shows them only once detected. After a Lurker is first in sight: Fighting Spirit 4005 play 0.09
      against 0.86, Attitude 4005 0.42 against 0.68.
    - Every dataset and every matchup is affected (burrow, mines, Dark Templar, Observers, cloak).
  - **(b) Scouting:** where Gary scouted, the Den came at +16 to +82 s from Lurker Aspect (the pros +59 s). In 2 of 6
    games it saw no Den or Lair by 10:00.
  - **(c) The model:** with a Den and Lair seen it reads 0.15-0.30 on Gary's rows, against the pros' rows' 0.58-0.66;
    with a Lurker 0.55-0.59 against 0.93-0.96. Gary's thin view (2 Zerglings, 1-2 Hatcheries, 3 Overlords) reads as
    the spire-first prior.
  - **Fix options for the user's call:**
    - A (recommended): the re-simulator's detected view beside its sight view; TvZ rebuilt and the belief refit,
      0 games;
    - B: the belief's inputs after A;
    - C: scouting, with games.
- **Retiring answers.py, Step A: PREP_VS_MUTA observed, the trunk's unit caps, 8 told-lurker drills (2026-11-28;
  24 games; docs/DIRECTIVES.md §11).**
  - **The code:**
    - the trunk's directives have modes; PREP_VS_MUTA is in observe mode, re-scored every 30 s with no goals and no
      placement;
    - table-driven unit caps (option `trunkcaps`, STOP-GAP in AGENTS.md): PREP_VS_LURKER's turrets at the pros' 90th
      percentile while PREP_VS_MUTA isn't taking;
    - Coach Q2/Q3 cite the reads and the caps; tests/test_trunk_modes.py.
  - **The 0-game gate passed:** parity unchanged; smoke, pairs, live, trunk_faithful and all 6 matchups with the
    default and dev builds.
  - **Fixed before measuring:** the first arm-A round (LC311a) held the muta read "on" once the ring stood, so the cap
    never bound (its games are identical to arm B's). An observe read without a moment is now scored one step short
    of it; replayed as LC311b.
  - **The drills** (LC311b with the cap, LN311a without, gz1dev told lurkers):
    - 6 of 8 games lurker-first;
    - turrets to 10 min after Lurker Aspect, 7 in both arms, game for game (pros 5, 2-8);
    - the answers identical (Siege Mode +248 s, the pros +174 s);
    - the cap bound in 2 games, after the window.
    - The cause: PREP_VS_LURKER starts in 3 of 6 lurker games, at 7:31-9:01. The belief reads lurkers 2-5 minutes
      after Lurker Aspect (4:55-5:35), or not at all.
  - **Verdict:** no-go for the 48 as written. Options for the user: the 48 without the cap, the 48 with it, or the
    belief's lag first (0 games).
- **The pivot, option A: plan-conditioned (hindsight) labels (2026-11-28; 0 games; docs/DIRECTIVES.md §10).**
  No-go: 3 of 5 bars pass, the flips fail again.
  - **The recipe:** the bits from the game's actual plan from 2:30 on (spire-first: PREP_VS_MUTA; lurker-first:
    PREP_VS_LURKER; the rest both off). 20% of training games take the causal labels instead, then 20% of samples read
    unknown (train/directive_labels.py `--mode hindsight`; `--directives hindsight --causal-mix 0.2`). Runs:
    runs/macro_exp/T16_hindsight, runs/placement_t15/TvZ_T_hindsight.
  - **The gate:**
    - (1a) With the causal bits play supplies, log-loss is within 0.005 of the control: +0.0027 overall, TvZ +0.0033.
    - (2) The muta flip: +0.023 against the bar's 0.050 (rises in 90%).
    - (3) The lurker flip moves the turret the wrong way (+0.002, falls in 31%) and the answer -0.007.
    - (4) Placement +0.001; (5) unknown within the training's noise.
    - (6) Wrong bits where a Spire or Mutalisk is seen: P(turret) 0.091 against 0.109, the control's 0.107. Safe.
  - **Why:** told the actual plan, the macro model gains only 0.0007 in TvZ log-loss. Given the sightings, the pros'
    next decision barely depends on the plan, so an input can nudge the leaves but not steer them. The lurker gap needs
    a decision-level directive (a goal or a cap) or stays scripted; the user's call.
- **The pivot, Step 2: the conditioned leaves and their 0-game gate (2026-11-28; 0 games; docs/DIRECTIVES.md §9).**
  No-go for Step 3 as written: 3 of the 5 bars pass, the two flips fail.
  - **Rebuilt:**
    - the TvZ Terran sightings for both eras (16,483 games);
    - the belief's cross-fitted odds for both eras (train/plan_belief.py `--oof-all`: 16,475 games, no game scored by a
      fold that saw it);
    - TvT's old games re-simulated, the TvT and PvT macro data (PvT 2,151; TvT 2,150 + 2,488 old);
    - the TvZ Terran placement data (2,258 games, 80,078 samples).
  - **The labels** (train/directive_labels.py): §7's rule re-scored every 30 s, with the modern tables rebuilt from the
    same odds (within 0.016 a cell of the pinned ones). Old-era lurker-first games: 2,709.
  - **The inputs:** FeatureSpec.directives (off / on / unknown) and the placement model's categories. 20% of a training
    game's known states read unknown. The old checkpoints load and encode as before. tests/test_directives.py (7);
    parity, smoke, value, matchups and trunk_faithful pass; tests/test_inputs.py fails as before (#67).
  - **The gate**, held out:
    - 1, no regression: pass. All top-1 0.4749 against the control's 0.4747; log-loss 1.5802 against 1.5797; every
      matchup within 0.005.
    - 2, PREP_VS_MUTA: P(turret) rises in 79.9% of the spire-first states, but by +0.021 against the bar's 0.050. The
      mech style moves its Armory, Valkyries and Goliaths too.
    - 3, PREP_VS_LURKER: no effect. P(turret) falls in 51% of states, the answer rises in 35%; on 263 old-era games
      45% and 47%.
    - 4, placement: pass, +0.028 by the minerals.
    - 5, unknown: pass. Within 0.003 in a class's mean probability, as two unconditioned trainings differ.
  - **Why:** the bit is a function of what the player saw, which the leaves already read. Within lurker-first games the
    pros build turrets and the answer at the same rate whether the table takes or not (turrets 0.031 / 0.042, the
    answer 0.113 / 0.116), so there is nothing for imitation to learn.
  - **Options for the user's call:** plan-conditioned (hindsight) labels, 0 games; the lurker side kept scripted; or
    stop. Nothing wired to play, the manifests unchanged.
- **The pivot to conditioned leaves, Step 1's audit (2026-11-28; 0 games; docs/DIRECTIVES.md §8).**
  - With answers.py off (G4299a, 96 games), the unconditioned MacroNet already makes the pros' anti-mutalisk build:
    a turret at +75 s from the Spire (pros +96 s), 9 by +300 s (8). 82% of the settled mineral lines are covered at
    +150 s (answers on 84-86%, the pros 88%).
  - The PlacementModel's turrets after a Spire is seen stand by a mineral line as the pros' do (46% against 45%; the
    pros' Terrans don't shift: 47% before). The executor keeps them off the workers' lanes.
  - The gap is the lurker side: turrets within 10 min of Lurker Aspect 7 without the answers, 6 with, the pros 5 (and
    5 / 9 / 11 in §3's drills).
  - On disk: macro v1 for TvZ (both eras), ZvZ and PvZ; no TvT or PvT macro data (the shared Terran model learned
    them), no placement dataset; the belief's out-of-fold odds for the modern era only (137 lurker-first games; all
    eras 3,163).
  - The critics keep their own spec (--gg unaffected). Coach Q3's attribution gives the directive's odds shift once its
    bits are an input group.
  - Step 2 proposed, about 1-1.5 h offline (2-2.5 h with an all-era out-of-fold pass): rebuild the data, join causal
    directive bits (off / on / unknown, 20% dropped to unknown), retrain T_all and the TvZ placement model.
  - Its 0-game flip gate: no regression within 0.005; PREP_VS_MUTA on raises P(turret) in 70%+ of held-out spire-first
    states; PREP_VS_LURKER on lowers P(turret) and raises the lurker answer's odds in 70%+; placement's shift within
    +-0.05; unknown within 0.01 elsewhere.
- **Track 2, step 1: the sightings rebuilt, the `PREP_VS_MUTA` table, the activation check (2026-11-28; 0 games;
  docs/DIRECTIVES.md §7).** `armyturn` parked (the user's call; its code and tests stay, off).
  - The TvZ Terran sighting dataset was rebuilt: 2,423 of 2,426 modern games, 37,908 samples. It matches 99.1% of the
    belief's samples. PREP_VS_LURKER's table rebuilt on it equals Phase 1's within 0.02 a cell.
  - train/pro_branch.py has a second branch, PREP_VS_MUTA (the ring counted by turrets against bases, the spire-first
    belief, by the minute to 6:30), and the lurker turret caps (the pros' 90th percentile at P(lurker) of 0.5 or
    more: 1, 4, 5, 6, 7, 7 turrets by 5-10 minutes).
  - Run as Phase 1's trunk runs (the whole chain, latched), it would start at 2:30 in every game of both plans: the
    belief there is the 89% base rate. The low-belief contrast never reaches MIN_N early.
  - Re-scored every sample, with the ring only (the Engineering Bay left to the model: the pros build it in 92-98% of
    both plans): spire-first games take it in 97%, first at +48 s from the Spire (the pros' first turret +95 s).
    Lurker-first games stand down by 6-8 minutes (21% of samples, 3% at 8-10).
  - Proposed for the user's call: a re-scored ring-only directive, and the turret cut by the caps.
- **armyturn v2 (2026-11-28; IN309a against IB308a, 16 games; docs/FIGHT_AUDIT.md §6).** The shared turn after the
  fight's queued orders, and at most one that uses the hands a commit tick ("keep" unthrottled).
  - Met: the main asked in ATTACK spells 35% → 74% (GATHER 79%, DEFEND_BASE 87%); the role model's actions a minute
    -4% (v1 -19%); late arrivals +0.006; the paired score by supply +0.078 [-0.047, +0.203] (critic +0.092).
  - Not met: the army's share at attacks -0.006 [-0.130, +0.111] (v1 +0.092).
  - Also: ground fighters in no asked cluster +0.064 [+0.010, +0.140], and the macro's gap at 5-10 min +0.032
    [+0.010, +0.056]. The hazard firing with no commitment: ATTACK 41% → 11%. ATTACK's hold 10.2 → 15.3 s.
  - The main's orders: baseline 518, v1 1,434, v2 893 (engages 152, 576, 354).
  - Not folded. For the user's call: a 48 of v2 (96 games), parking, or a v3 between the two.
- **The army side's turn shared: option `armyturn` (2026-11-28; 0-game check, then IN308a against IB308a, 32 games;
  docs/FIGHT_AUDIT.md §5).**
  - The 0-game check: in IN307a's unasked ATTACK spells no cluster was asked at all, the last question a median 81 s
    earlier. The turns went to the fight's half-second turn, its queued orders, the macro's turn and the chores before
    the army side. The hands were free 26% of those spells' time. 21% of the unasked spells were shorter than a commit
    tick.
  - The option (arbiter.py `_shared_army_turn`, every race, off in every build): in a fight, the army's question when
    due goes before the fight's queue and the macro's turn. Tests: tests/test_arbiter_turns.py. Parity is unchanged,
    the suite passes, and test_inputs fails on #67's lines only.
  - The screen:
    - the main asked in ATTACK spells 35% → 81% (GATHER 39% → 88%, DEFEND_BASE 56% → 99%);
    - the army's share at attacks +0.092 [+0.008, +0.176];
    - the paired score by supply +0.109 [-0.016, +0.250] (critic -0.029);
    - deaths alone -0.039 [-0.076, -0.007];
    - GATHER's hold 10.1 → 16.3 s.
  - Not met: the role model's actions a minute -19% [-34%, -4%] (bar 10%: actions per fight window -14%, fight time
    -8%), and late arrivals +0.042 [-0.008, +0.091].
  - Not folded. Proposed: v2, the shared turn after the fight's queued orders, then the same screen.
- **Phase 2's directives designed, the intent's seam checked, G4 specified (2026-11-28; 0 games; docs/DIRECTIVES.md,
  docs/FIGHT_AUDIT.md §4).**
  - answers.py is on in gt1 and gt1dev (`noanswers` was only in Phase 1's rounds). In IN307a it set 686 mineral-line
    turret goals and 26 Engineering Bay and Academy goals, passed over 555 of the model's turrets and scanned 42
    times.
  - Against the Spire (2,196 modern pro games), Gary with the answers already plays the pros' build. The Engineering
    Bay and a turret by +300 s 100% (pros 99%, 97%), the first turret at +64 s (+96 s), 9 turrets by +300 s (8).
  - The belief separates the spire-first games only from 6:00 (AUC 0.95; 0.74 at 4:00), and 89% of modern games are
    spire-first, so the pros' Engineering Bay and first turret are mostly the base rate.
  - Against lurkers, the turret cut matters: turrets within 10 minutes of the tech are 5 with answers.py, 9 without and
    11 under the trunk alone (pros 5).
  - Q3 on IN307a explains no turret or tech decision by the trunk: 6 turrets by answers.py and 11 by the dice, and 9
    of 10 tech decisions by the dice.
  - The design: `PREP_VS_MUTA` (an Engineering Bay, then the mineral-line ring, from a pro table) and the turret cut
    as a pro-percentile mask under `PREP_VS_LURKER`, then `noanswers+trunk+scansample`, one at a time. The pros'
    sighting dataset must be rebuilt first (lost on 2026-11-26). The screens' measures are written in.
  - Fight Audit Option 2's check (IN307a's replays re-simulated, 2,394 spells): the 12-tile radius withholds none of
    the main (median). Under any rule it would be asked in nearly every spell; the members rule withholds more. No-go.
  - What withholds the main is the turn: in unasked ATTACK spells (5.5 s, against 22.5 s asked) the role model has
    58% of the arbiter's turns and the army layer 1%. Proposed instead: the army side's turn shared when the fight
    layer acts.
  - G4: profiles pro, b_rank and c_rank exist. A manifest's `hands` is read by eval/match.py but no option sets it.
    The spec: the same strict card under each profile, 8 games each, read by eval/drills.py, the gap windows and the
    hands' rates.
  - Fight Audit options 1 and 3 are parked under the maintenance cap (the user's call).
- **The fight layer audited (2026-11-28; 0 games; docs/FIGHT_AUDIT.md).** From IN307a's and IB306a's records,
  traces and role draws, and 60 modern pro TvZ games through eval/alone.py.
  - Gary's fighters are alone as often as the pros' (samples 0.045 against 0.046). They die alone more often (15-16% of
    deaths against 9%). 85% of those deaths were in the role model's hands and 88% were outnumbered. They follow a
    retreat or pull-back twice as often as other deaths (16% against 8%).
  - The main is unasked in 58% of ATTACK spells. In 71% of those the role model is fighting, and a quarter of those
    fights are skirmishes (at most 3 units an action, at most 1 death). The unasked mains are the big ones (45 units
    against 28), withheld because they stand within 12 tiles of the fight's center.
  - The army's share at attacks is 0.27-0.30 (the pros' 0.59), with twice their late arrivals.
  - The role model's input parity can't be checked: its training datasets were lost on 2026-11-26.
  - Options: (1) rebuild the response datasets with #52's extras filled, then check the role inputs and retrain;
    (2) withhold only the fight's members from the commit layer, not 12 tiles around its center; (3) the lone
    retreat, only if it remains after (1).
- **gt0.56dev: `ordercommit` folded into gt1dev; #68 and #69 fixed (2026-11-28; 0 games).**
  - The fold is the user's call on §20 (docs/TACTICAL_INTENT.md §21). gt1dev's built manifest equals
    `gt1dev+ordercommit` before it, the version aside. gt1, gz1, gp1, gz1dev and gp1dev are unchanged. `intentage`
    stays an option, off.
  - #69, every build (gary/agent/macro.py `plan`, `gas_coming`): a decision short of gas while no gas can come is not
    doable now ("no gas coming"). No gas can come when no worker is on gas, and the gas target is 0 or no gas
    building stands, is building or is on its way. The decoder takes the next doable decision at once, as for any
    decision Gary can't carry out, instead of holding the goal for 30 s.
    - In IB306a and IN307a, 5 and 7 of the goals dropped at 30 s were of this kind (of 196 and 208, both sides).
  - #68, every build (`first_producer_due`): the first-producer rule (`rax_by`) now fires in the opening only, before
    6:00 and until a first producer has stood. It has its full entry in AGENTS.md's stop-gaps now.
    - Before, IB306a and IN307a set it after 6:00 18 and 49 times for the Terran, and 91 and 98 times for gz1's Zerg.
  - tests/test_macro_rules.py (new, without a game) checks both.
  - The suite:
    - Parity is unchanged: its 8-minute games never reach either case. Smoke, pairs, live (test_live_strategy too)
      and matchups (playing and dev builds, six matchups) pass.
    - test_intent_pipe on gt1dev: criterion 1 100% of 39.
    - test_inputs fails, as at every build since #67, on count-timing lines: a building counted at its hand-off to
      a walking builder, not at its placement. In this game they are the Terran critic's "own all" turrets (28%),
      the Zerg's "decided" Hatcheries (29%) and the Zerg's placement inputs.
    - The lines move with any change of play: the same test without the two fixes failed on the Terran's SCV
      counts, and the test is deterministic for one code (two runs, the same lines).
- **`ordercommit` alone (2026-11-27; IN307a against IB306a, 48 games, seeds 4006-4011; docs/TACTICAL_INTENT.md §20).**
  - The paired score by supply -0.021 [-0.094, +0.047], critic -0.068 [-0.168, +0.027], both critics -0.043 [-0.132,
    +0.044]: not measurably worse, the bar for an inputs-as-data fix.
  - The hazard keeps the data's count (no commitment when it fires: ATTACK 67% → 33%, GATHER 60% → 28%). The labelled
    shares are nearer the pros': ATTACK 28.9% → 31.7%, GATHER 36.0% → 33.2%, HOLD 13.3% → 11.9%.
  - The army is even: share at attacks +0.053 [-0.025, +0.132], deaths alone +0.002, the gap -0.008 [-0.057, +0.029].
  - §19's split holds: without the age input, the first-tick doubling, the late engages and most of the mid-game
    losses are gone.
  - Proposed: fold `ordercommit` into gt1dev (the user's call); `intentage` stays parked.
- **Where the 48 lost, and which option did what (2026-11-27; 0 games; docs/TACTICAL_INTENT.md §19).**
  - The -0.083 is six pairs. Five are early collapses (the army lost at 7-9 minutes). But over all 48 pairs the early
    phase is even (losses at 6-10 minutes +0.4 [-2.1, +2.9]). The arm loses more army from 12 minutes on: cumulative
    +11.5 [+0.1, +22.8] supply at 20 minutes. It engages more under ATTACK late: +1.29 [+0.35, +2.31] a game at 20-30.
  - The saved commit questions re-queried, 2 x 2:
    - `ordercommit` hardly changes the commit model (P(act) within 0.02 outside RETREAT); it acts through the hazard.
    - `intentage` doubles the first question's P(act) (ATTACK 0.24 → 0.48) and lowers the standing ones (GATHER moves
      0.32 → 0.25). That fits fewer GATHER moves, late arrivals with no order, and more late engages.
  - Holds stayed flat because `ordercommit` turns "none" spells into "engage" ones, which end at about 16 s. GATHER
    under an engage commitment (4% → 27% of spells) ends fast (the hazard's p 0.41).
  - The remaining "none" (39%) is the data's own count: play 34% and the data 33% at 2,615 switches of all 48 games.
  - Recommendation: park `intentage`. `ordercommit`: a 48 alone against IB306a (48 games), or adoption as an
    inputs-as-data fix (the user's call). Then the fight layer (the main in a fight, deaths alone) and #69.
- **The 48: the intent's age and the commitment as the data counts it (2026-11-27; IN306a against IB306a, 96 games,
  seeds 4006-4011; docs/TACTICAL_INTENT.md §18).**
  - The paired score by supply: -0.083 [-0.161, -0.005], measurably worse. By the critics the interval holds 0
    (-0.072 [-0.201, +0.060]). The arm won 0 and lost 8; the baseline won 4 and lost 5.
  - The fidelity gains held. The main has no commitment when the hazard fires: ATTACK 67% → 39%, GATHER 60% → 36%.
    ATTACK's first question acts at 0.25 → 0.48.
  - What they were for did not follow. Hold medians: 10.2 → 10.7 s (the screen's 6.2 s baseline was the outlier).
    ATTACK spells sending the main no order: 85% → 76%.
  - The army is unchanged at 48: the army's share at attacks -0.002 [-0.082, +0.075], ground fighters in no asked
    cluster -0.018 [-0.056, +0.013], deaths alone -0.018 [-0.049, +0.012], the gap -0.007 [-0.075, +0.058].
  - GATHER's labelled share 36.0% → 32.2% (the pros' 29.0%). Nobody went against more than 20 supply 67 → 47 times.
  - Not folded, and no second 48 (the interval excludes 0). Next, 0 games: where the arm loses supply, and which
    option carries it.
- **The §16 screen: the intent's age and the commitment as the data counts it (2026-11-27; IN305a against IB305a, 32
  games; docs/TACTICAL_INTENT.md §17).**
  - `gt1dev+intentage+ordercommit` against gt1dev replayed, both against gz1 on the 8 ladder maps, seeds 4004-4005,
    30 minutes, gg 0.
  - Three of the four pre-written criteria moved. The main has no commitment when the hazard fires: ATTACK 75% → 31%,
    GATHER 63% → 25% (bar under 40%). Hold medians: ATTACK 6.2 → 15.6 s, GATHER 5.8 → 10.7 s. ATTACK's first question
    acts at 0.21 → 0.45 (bar over 0.40).
  - The fourth missed by a point: ATTACK spells that send the main no order went 88% → 76% (bar under 75%). Most
    ATTACK spells still never ask the main: it is the role model's in a fight (§15).
  - Watched: the paired score by supply -0.047 [-0.125, +0.031]. Ground fighters in no asked cluster -0.059 [-0.123,
    -0.012]. Deaths alone -0.049 [-0.094, -0.003]. Attacks a game 2.7 → 4.3. The army's share at attacks +0.012
    [-0.087, +0.111]. The gap -0.043 [-0.098, +0.034].
  - Labelled shares: GATHER 38.9% → 28.6% (the pros' 29.0%), ATTACK 27.6% → 34.7% (36.6%).
  - Next, if approved: a 48 against the same baseline. Nothing is folded.
- **The local data rebuilt after a data loss; parity recorded again (2026-11-27; 0 games).**
  - A scratch-copy cleanup removed most of `data/interim`, `data/gamedata`, `data/maps` and 1,267 modern replays (the
    first cwal pack's August to early September games). The replays are restored; 13 of 18,886 are not (10 of them
    TvZ). The repo's AGENTS.md now bans `git worktree` in this repo.
  - Rebuilt: the inventory, every pack's build orders, the game data, the ladder maps (ingest/ladder_maps.py: KnockOut
    and Radeon from other replays of the same map), the re-simulations of the modern games and of the old TvZ and ZvZ
    ones (TvZ 18,061 simulated, 17,754 to the end; ZvZ 9,216 and 9,112, as before), the TvZ and ZvZ macro datasets of
    both eras and PvZ's modern ones, and gz1's pro-history tables (TvZ 16,552 player-games, ZvZ 17,864, PvZ 2,660).
  - The styles. The TvZ Terran tech clusters were re-run on the old-era games, as first: 9,208 clustered (9,211 first),
    ids 1-4 the same builds. The Zerg plans were also re-run on the old-era games: the 11 ids and names are the ones the
    models were trained with. Every catalogue's ids now equal its model's. PvT Terran's tenth plan, two barracks and
    two factories, is 24 of 2,456 modern games (0.98%), under label_all's 1% cut. Its ids are now pinned to the ones
    T_all_v2all learned (`PINNED`).
  - Check against the games: every style told in the league rounds since 2026-11-01 is rolled again exactly (84 build,
    matchup and seed combinations, and 8 mirror ones).
  - Not rebuilt: gt1's strategy-selector table (data/interim/selector/tvz_styles.json). The 1,680 games it was counted
    from are gone. gt1 played style 4 on every ladder map in its 96 recorded games; it now plays unsteered (the user's
    call).
  - Parity recorded again, for the restored data, the gas-worker fix and gt1 unsteered; identical on two runs after.
    Against the hashes from before the loss: PvT (Fighting Spirit 8001) is identical. In ZvZ only the records differ
    (the probabilities printed from the rebuilt history; screens and traces identical). TvZ and TvT differ (gt1
    unsteered).
  - The suite: smoke, pairs, live (test_live_strategy too), matchups (playing and dev builds, six matchups) pass.
    test_intent_pipe: criterion 1 94% on gt1dev (§11: 96%), 92% on gt1dev+intentage+ordercommit; criterion 2 3 of 5
    and 4 of 6. test_inputs fails on #67's lines only (the Terran's "decided" Missile Turret column, 12% on gt1dev and
    22% with the hook; the Zerg's placement minute).
- **The commitment in contact counted as the data counts it: option `ordercommit` (2026-11-26; docs/TACTICAL_INTENT.md
  §16).**
  - In the pros' data (ingest/army_dataset.py), every army order of 4+ supply sent 2+ cells is a commitment, whoever's
    hand gave it. In play only the commit model's own orders were.
  - Gary's own replays (IN304a+b), read through the data's code, put the main's "none" at the intent's switches at
    24% (ATTACK) and 23% (GATHER). Play's count is 67% and 59%.
  - The orders missing are the role model's in contact (about 40%), the intent layer's (27%) and calm's (15%).
  - `ordercommit`: the interface notes each sent order with its selection (`Interface.army_orders`), and the army counts
    it on its next turn (`Army.note_orders`) by the data's rules. No order changes.
  - First named `incontact`, which an older option already was (the role model deciding in contact, in gt1dev): in
    the options table the older one won, so `gt1dev+incontact` built gt1dev and the hook never ran. Renamed before
    any round. Its first smoke game (and the suite run on "gt1dev+intentage+incontact") was the age input alone.
  - With the hook on (12 minutes, KnockOut 4004 against gz1): the main had no commitment at 4 of 21 intent switches
    (19%; ATTACK 1 of 6, GATHER 1 of 6).
  - Against the data's count on the same game (its replay through ingest/army_dataset.py): "none" 19% in play and
    19% in the data at the 21 intent switches, and 8% and 8% at the 73 commit questions. The kind (engage or move)
    agrees at 90% and 97%.
- **The intent's age as a commit-model input: option `intentage` (2026-11-26; 0 games; docs/TACTICAL_INTENT.md §16).**
  - The input: 1 on the intent's first tick and its age. The pros' age is counted as the labeller counts `held`,
    Gary's from the intent's `since`.
  - The model is `runs/commit_intent/TvZ_T_intentage`, 2 epochs from TvZ_T_intent. Its control has the same 2 epochs
    without the age.
  - Held out, P(act) on the first tick, the pros' / the control / with the age: ATTACK 0.637 / 0.397 / 0.592, GATHER
    0.573 / 0.358 / 0.568. On standing ticks: ATTACK 0.230 / 0.264 / 0.229.
  - No tick-0 shortcut: the pros keep on 36-43% of first ticks, and the destination's accuracy is unchanged (ATTACK top
    5: 0.409 against 0.413).
  - On IN304's 13,679 saved main questions, ATTACK's first question acts 0.48 (0.24 deployed). The spells sending the
    main nothing fall only from 85% to 81%, because most are never asked.
  - tests/test_intent_pipe.py criterion 2 passes on one game: 4 of 5 army-active moments, against gt1dev's 3 of 5.
- **Workers on gas counted when dead (2026-11-26; a bug fix; every build).**
  - In a live TvZ game against a human, the main's Refinery stopped at 14:01 with the gas target at 3. Its five gas
    SCVs had died at 13:51-14:11.
  - `Executor.on_gas` counted a worker out of sight as inside its refinery for good, so the dead ones stayed on gas and
    nobody was sent. refill_gas ran at least 4 times in 14:01-15:16 and sent nobody.
  - Without gas, the macro held a Goliath or Siege Tank as its goal for its full 30 s, seven times, and decided
    nothing else meanwhile (#69).
  - The gas head's input "seconds since the last decision" grew with it (39 s at 15:20, 80 s at 16:00). It turned the
    head from 3 workers to 0 at 15:16. With that input set back to 0-30 s, the head says 3 at every moment from 15:10
    to 16:00 (the macro inputs rebuilt from the game's snapshots).
  - The fix: out of sight longer than GAS_INSIDE (3 s, the macro tracker's own), a worker is gone. Every turn now
    records when the workers on gas were last seen (`Executor.look_gas`). The game's snapshots replayed through it count
    0 after 14:20, where the old code kept 2.
  - Parity recorded again for this reason: the first difference is the Zerg refilling an Extractor whose drone was
    gone (KnockOut 4004, 7:35).
  - The 30 s wait for gas that can't come is a separate decoder change, held for approval (#69). `rax_by` firing at
    14:12 after the only Barracks died is #68.
- **Why most intents send the main nothing, and the threats nobody went to (2026-11-26; 0 games; IN304a+b's records;
  docs/TACTICAL_INTENT.md §15).**
  - 58-65% of the main's intent spells never ask it: the main in a fight is the role model's (the arbiter passes units
    within 12 tiles of a fight's centre over), and the intent switches on its clock.
  - Where it is asked, the first question comes 1-3 s after the switch, and the commit model mostly keeps: ATTACK
    P(act) 0.25.
  - Clearing the old commitment lowers that (0.13) and multiplies the hazard by 3.9 on the pros' standing ticks. Not
    proposed.
  - The pros' switch is an order (ATTACK: engage 92-100%), and a standing pros' ATTACK or GATHER never lacks a
    commitment. When Gary's hazard fires, the main has none in 67% (ATTACK) and 59% (GATHER), the pros' 2%: the short
    holds.
  - Proposed, 0 games first: the intent's age as a commit-model input (as the labeller counts it), and the commitment
    in contact as the data counts it. A 16-game screen after, on measures expected to move severalfold.
  - The 91 "nobody goes" draws against 20+ supply: in 37 the main already stood there, and 18 more were defended
    within 120 s on a redraw. Of the 36 left, the threat lasted 37 s (median), with own fighters near on half its ticks
    and losses no larger than where the main stood. Over 60 s with own fighters rarely near: 4 of 91.
  - Odyssey 4007's 8:18-11:02 GATHER began with the main at the threat and a detachment holding. The 10:20 decline was
    redrawn 5 s later on Gary's losses, and 21 units went.
- **gt0.55dev: TacticalIntent folded into gt1dev (2026-11-26; 0 games; docs/TACTICAL_INTENT.md §14).** The user's call
  on the 96: `gt1dev` is now `gt1dev+intent` as IN304a+b played it (the built manifests equal, the version aside; the
  playing builds and the other dev builds unchanged). TvZ only: elsewhere there is no intent model and the layer stands
  aside. The pipe check as before (criterion 1 96% of 96; criterion 2 4 of 7, the keep draws); smoke, pairs, live,
  matchups (playing and dev builds, all six) and parity pass (parity plays gt1, gz1 and gp1: not recorded again);
  tests/test_inputs.py fails as before the fold, on #67's lines only (the Zerg's placement inputs, the Terran's
  "decided").
- **TacticalIntent's 96 (2026-11-26; IN304a+b against IB304a+b, gz1, seeds 4004-4015, gg 0;
  docs/TACTICAL_INTENT.md §13).**
  - Paired score -0.034 [-0.089, +0.018] (MDE 0.083), gap all windows -0.007 [-0.049, +0.031]: not measurably worse.
  - The army's share at attacks +0.051 [+0.012, +0.090] (0.289 to 0.340; the pros' 0.45), ground fighters in no asked
    cluster -0.028 [-0.050, -0.004]: a third and a half of the screen's gains. The halves: +0.001 and +0.107 on the
    same code, so the first 48's "gone" was noise.
  - Commit orders the main gets within an intent's spell follow the share across IN303a, IN304a and IN304b (ATTACK
    1.09, 0.20, 0.42); most spells still end with none. Labelled GATHER over the pros' (33-38% against 29%).
- **TacticalIntent's first 48 (2026-11-26; IN304a against IB304a, gz1, seeds 4004-4009, gg 0;
  docs/TACTICAL_INTENT.md §12).**
  - Paired score -0.005 [-0.078, +0.062]; gap all windows +0.019 [-0.030, +0.058]: not measurably different.
  - The army's share at attacks +0.001 [-0.044, +0.047] (the screen's +0.149 [+0.081, +0.216]), ground fighters in no
    asked cluster -0.008 [-0.045, +0.033] (the screen's -0.050): the screen's gains are gone with the channel-8 fix
    and Option 1 (on the screen's starts, 13 paired games, -0.060 against its +0.149 on 15).
  - Attacks fewer (3.2 a game against 4.3). GATHER's commit moves 34% (the pros' 30%, the screen's 62%); labelled
    GATHER 38% of ticks (the pros' 29%).
  - The cause, from the records: since the channel-8 fix the commit model keeps through most intent spells (an ATTACK
    spell sends the main 0.20 orders, the screen's 1.09; 89% none), so a switch of intent rarely moves the main.
    Option 1 acts only after an order. The second 48 (`--first 4010`) started.
- **The army tracker's group channel as the data holds it; TacticalIntent's Option 1 (2026-11-26; 0 games;
  docs/TACTICAL_INTENT.md §11).**
  - The commit model's inputs at Gary's 59 gather points, swapped group by group against 2,616 pros' GATHER-at-target
    rows: only channel 8 (the group) moved P(move), 0.80 to 0.46 (the pros' 0.41 to 0.73).
  - The data holds the group's supply in one cell (an order's centre, a tick's densest cell); play spread it over each
    unit's cell, in every build. Fixed in `ArmyTracker.inputs`: Gary's same inputs read P(move) 0.56 median (0.92
    before; the pros' rows 0.38).
  - Every build's play changes (parity recorded again); tests/test_inputs.py and every matchup pass.
  - Option 1, the user's call: the 2-cell clamp for DEFEND_BASE only; GATHER's move and ATTACK's engage at the target
    move the target, as the labeller does. Pipe check: criterion 1 96%; criterion 2 fails, 4 of 7 army-active
    moments (the misses are arms that keep: no two acting arms sent the same order); GATHER's commit moves 30% of its
    questions (the screen's 62%, the pros' 30%); its hop counter was blind to GATHER after Option 1 (§11-12).
  - The 48 (IN304a against IB304a, seeds 4004-4009) launched with its minimum detectable effect written (§11).
- **TacticalIntent v0, the user's checks before the 48 (2026-11-26; 0 games; docs/TACTICAL_INTENT.md §10).**
  - "Nobody went" against more than 20 supply: 10 of IN303a's 15 were real, with losses at home after 9. A defence
    followed within 2 minutes in 14, at 5–31 s in 12. The draw is now made again when home losses grow.
  - ATTACK's 7-minute hold is the state, not a bug: the replay reproduced it, the hazard median 0.008 at the target in
    contact, engages renewed.
  - GATHER's hops: the commitment-input fix never fired. At a fixed state P(move) is 0.72–0.98 whatever the commitment
    reads; the pros move on 36% of ticks at their gather point, and 60% of those moves leave its 2 cells.
  - The labeller re-targets GATHER and ATTACK on a move, so §8's clamp is wrong for them (right for DEFEND_BASE). It
    and the model's move odds in Gary's states make the hops.
  - The 48 is held for the user's call on the clamp.
- **TacticalIntent v0's 16-game screen (2026-11-26; IN303a against IB303a, 32 games; docs/TACTICAL_INTENT.md §9).**
  gt1dev+intent against gt1dev replayed on the same code, both against gz1, the ladder maps, seeds 4004-4005, gg 0,
  paired.
  - The army's share at attacks rose from 0.275 to 0.422 (+0.149 [+0.081, +0.216]; §5 expected 0.45). Attacks were
    fewer and larger (3.8 a game against 4.7), and ground fighters in no asked cluster fell from 13% to 9% of samples.
  - Deaths alone did not move: 0.194 to 0.186 (−0.008 [−0.046, +0.031]). 88% had a role order last, in contact,
    where the intent isn't read.
  - Late arrivals didn't move (+0.018 [−0.040, +0.081]).
  - Paired score −0.109 [−0.281, +0.062]; gap all windows +0.008 [−0.063, +0.080] (5–10 min +0.036, 25–30 min −0.111,
    intent nearer).
  - The labelled intent shares hardly moved (RETREAT 1.4%, HOLD at 20+ min 15%).
  - A deviation: under GATHER, commit moved in 62% of its decisions (the pros 30%), 269 of them shuffles at the target.
  - Coach Q4's "the main defends" was printed twice as a detachment; fixed.
- **TacticalIntent v0, the user's calls applied (2026-11-26; 0 games; docs/TACTICAL_INTENT.md §8).** `HOLD`'s
  commitment clear folded into option `intent` (input parity with the labeller; option intentholdclear gone). The
  defence is a hurdle: P(anyone defends), held out AUC 0.746, nobody 22.7% against the pros' 23.0% and by threat band
  within 3 points (losses only 41% against 45%); the size given a defence off by 4.66 supply against a constant's 9.06.
  It is drawn once a threat. A size of half the main or more switches the main to DEFEND_BASE. Corrected premise: the
  pros' defences are 0.92 of their army (median; all of it before 10:00, half after 15:00), true detachments a quarter
  of them, not "a fifth to a quarter of the army". At its intent's target a cluster's commit cell stays within 2 cells
  of it (4 of 41 of the main's orders left it before). tests/test_intent_pipe.py: criteria 1-5 pass (after the switch
  93 of 93 to the target; the arms differ at 4 of 5 army-active moments); specialists clean. Parity, smoke, pairs,
  live, matchups pass.
- **TacticalIntent v0 built and pipe-checked (2026-11-26; 0 games; docs/TACTICAL_INTENT.md §7).** Option `intent` on gt1dev
  (gary/agent/tactical.py, gary/policy/tactical.py), nothing in gt1dev itself: the intent model (a switch hazard, AUC 0.894,
  and the next intent, 0.438 against time-and-map's 1.398 on switches with a new order; 0.463 without the cohesion
  numbers), the defence's size learned (held out 7.3 supply off, a constant's 9.6; 5 for an army of 5 at 4:00), the
  commit model with the intent as an input only (order AUC 0.806, its control 0.774), the calm layer, reinforce rule and
  control groups routed by it, coach Q4 citing it. The role model with the intent: no gain on its control (0.482 against
  0.496, the deployed 0.482), and the pros' close-in rises under a retreat (0.078; 0.138 outnumbered): it stays out
  (option intentroles). The labeller's HOLD fixed (9% of the pros' HOLD ticks had a commitment in force, now 0%). Live
  game 1's 0:00-3:55 matched gate 4's style 2 (workers 18 against 19; one Marine, 1.5), the Barracks' retries aside.
  Feature parity in play (84 decisions against the replay's labels): the cluster read as its top-left unit, fixed to its
  densest cell (distances matching 77-81%, were 24-48%). tests/test_intent_pipe.py (35 forced arms): after a real switch
  56 of 58 orders reach the intent's target (83% over all arms, the misses the test's own), the arms differ at 4 of 7
  moments (criterion 80%), no intent order over a fight's or rule's units; the input obeyed for every intent but HOLD
  with a commitment in force (6 keep, 4 engage), which option intentholdclear fixes (the user's call). Unforced:
  GATHER 72%, ATTACK 22%, DEFEND_BASE 6% of the time, holds 14-40 s (the pros' 15-20), 1.65 switches a minute;
  detachments (capped at two) held half the army while active, all of it against a 32-supply attack at 7:00 (the pros'
  a fifth to a quarter): the sizing in share or with a "nobody goes" model is the user's call. Sieged tanks untouched,
  keys one type, flyers apart; every matchup plays with the option (it stands aside outside TvZ). Parity, smoke, pairs,
  live pass; test_inputs only #67's.

- **Phase 2 begun: TacticalIntent v0, the 0-game read, the labeller and the offline model (2026-11-26; 0 games).**
  Details and the design in docs/TACTICAL_INTENT.md.
  - *What leaves fighters to die alone* (eval/alone.py, new: replays re-simulated and joined with the records, the pros
    through the same code; G4299a's 96 games against 60 modern pro games): deaths alone 21% (the pros 9%; the games'
    mean 0.25 against 0.10), 78% of them outnumbered. Of Gary's 2,207: left alone as the neighbours died 29%, left as the
    role layer moved the neighbours off 15%, brought alone by a commit order 15% (9% stragglers now in no asked
    cluster), kept in an asked cluster with no order 8%, moved alone by the calm layer 8%, never in an asked cluster
    (the 4-supply cutoff) 6%, sent by the reinforce rule 2% (its last order 4%). The army's share at an attack 0.30 (the
    pros 0.50), late arrivals 0.128 a fighter there (0.052), 46% of them sent by their own cluster's commit engage.
  - *The commit model's keep is the pros' rate:* 57% of gate 4's questions (the pros' clusters from 5:00 72%), with no
    commitment in force 82% (93%). Live game 2's six questions, all such clusters, kept at 93-97%. The live games' armies
    were 0-2 units (game 1, the commit model never asked) and 2-5 (game 2) where gate 4 has 11 at 8:00 and 17 at 10:00
    (game 2's replay: 2-4 fighters in view at 4:30-14:30 and 1-2 bunkers; its card's reserve, turret flood and masked
    one-offs fixed in gt0.54dev; game 1, style 2 with no card, not diagnosed).
  - *The labeller* (train/tactical_intent.py, new; written before reading: DEFEND_BASE, ATTACK, RETREAT, GATHER,
    HOLD on the main ground cluster's commitment ticks, army dataset v5): the pros' 2,422 games 25.0 / 36.4 / 3.2 / 28.5 /
    6.9% of ticks, holds a median 20 / 20 / 5 / 15 / 15 s; Gary's 96 15.7 / 43.3 / 1.2 / 27.6 / 12.1%, 20 / 25 / 10 / 20 /
    25 s. The choice of intent is near the pros'; carrying it out (who goes, who is left out, groups split in contact) is
    not. Checks: 80% of eval/attacks.py's detected attacks in the 60 pro games fall within 15 s of an ATTACK tick (36%
    of ATTACK episodes meet one: the rest engage the army away from buildings); on Gary's v6 ticks the tracked
    destination is the commitment's own target within a cell 75% of the time; 9% of the pros' HOLD ticks (Gary 11%) had
    a commitment in force, a deviation from the written rule to fix.
  - *DEFEND_BASE's size, on the pros (800 games):* a detachment of about 6-8 supply whatever the threat (a fifth to a
    quarter of the army; 13 at 12+ supply of threat), nobody in 19-32% of the moments; against 2 supply or less, 6 supply
    or nothing. Not 1.5 times the threat: the sizing is to be learned from these moments (or a stop-gap, the user's call).
  - *P(intent | state, belief)* (gradient-boosted trees, 469 held-out games): log-loss 0.472 against the time-and-map
    baseline's 1.279 and persistence's 0.631, Brier 0.247, accuracy 0.845, calibrated (0.95 right at 0.9+). At the
    switches it leans on persistence (1.90 against the baseline's 1.45); a switch hazard (AUC 0.784) and a next-intent
    head given a switch (0.564 against 1.358, accuracy 0.745) beat it, so the design decodes the two at the pros'
    hazard. The plan belief adds nothing measurable (0.469 without it). Most of the 0.472 is the labeller's own rule
    (HOLD and a standing DEFEND_BASE are set by inputs): where the pro gave a new order in the next 5 s, 1.028 against
    the baseline's 1.266 (accuracy 0.589 against 0.401); the next-intent head on those switches 0.585 against 1.292.

- **Gate 2 again on gt0.54dev, live game 1 read, and the pros' anti-mutalisk choice (2026-11-26; 20 games).**
  - *The 20 strict drills (DR302a1-3, DR300a's setup: gt1dev+strict+told<N> against gz1dev+noarmy+told1, the four
    maps from seed 4004, 11 minutes, gg off), expected before they played: 18 of 20 or better, and style 1's turrets by
    7:30 back toward gt1dev's 7.0 (#66):* **18 of 20**, gate 2 holds. Styles 1 and 2 8 of 8 each, style 3 2 of 4, the
    same two misses as DR300a3 (the first Factory +23 s on Attitude, +26 on Fighting Spirit, tol 21): the openings play
    as before the fix, which touches nothing before the first masked one-off. The items the fix frees came (by 10:00 a
    game, style 1: Comsat 0 to 2.6 decisions, Control Tower 0 to 1.9, Infantry Weapons 0 to 1.1, Armory 0.25) and moved
    no milestone out of its tolerance (the Starport met 20 of 20, median +11 s; DR300a +2). The strict masks a game fell
    from 36 to 10 (style 1), 34 to 1 (style 2), 39 to 7 (style 3). Turrets ordered by 7:30 (the same extractor as the
    pros'): style 1 10.8 to 8.8 (by 10:00 16.2 to 13.8; the pros 7.3 and 9.2, gt1dev without a card 7.0 and 10.0),
    style 2 8.2 to 5.5 (the pros 5.9), style 3 6.0 to 5.0 (the pros 3.0); Infantry Weapons by 7:30 in style 1 0 to 0.75
    (the pros 0.95). Style 1's turrets come down most of the way, not all.
  - *Live game 1 (gt0.53dev, style 2 rolled, no strategy; the records don't name the map), 0 games:* the first
    Barracks, decided at 1:09.9 with 52 minerals and placed "at the natural by its front" by the placement model (95%),
    started at 1:47 (the pros order it at a median 1:28). Its builder walked 20 s (PARK_FOR) and was placed at 1:32.2
    regardless of money, 0.4 s after the SCV queued behind the depot trained (about 103 minerals: refused, "failed for
    money"); the retry at 1:37.5 by another SCV at another spot (about 145 by the income, judged at 1:41.5 with 176:
    "didn't start"), the third at 1:47.2. No wall was tried: simcity is not in gt1dev, the Barracks and two depots at the
    natural's front came from the placement model's odds and the pros' tiles. The 8 zerglings at 3:59.8 met one Marine
    (the macro's style 2, Factory and vultures: SCVs, the natural's Command Center placed at 3:55, a Factory; one Marine
    decided by 3:38) and no bunker (the natural bunker rule is off in gt1 and gt1dev; style 2's bunker by 8:00 38% of
    gate 4's games, the pros 61%). The early-pool posture would not have held them: the scout saw a Hatchery at the
    natural at 1:52 and the Pool at 2:15 (a hatchery first); its "zerglings before 4:00" trigger (gt1) would have fired
    at the first zergling, 3:49.5, ten seconds before the eight. The two Marines died alone (4:08 holding fire, 4:16 the
    reinforce rule's attack-move into the eight).
  - *PREP_VS_MUTA's evidence, 0 games (train/pro_branch.py's moments: the cross-fitted plan belief every 30 s from 2:30
    to 10:00, modern TvZ Terrans; P(spire first) summed over the spire plans; cells by style group, looked, minute and own
    state, the contrast the same cell under 0.2, 25 games a cell; written before the table was read):* the Spire belief is
    at 0.8 or more in most moments (1,448 of the style-1 games' cells pooled), so matched low-belief cells are few. Pooled,
    a Missile Turret within 120 s with an Engineering Bay and no turret: style 1 0.28 (belief under 0.2, 33 games) to 0.84
    (0.8 or more, 1,471); styles 2-3 0.38 (0.2-0.5) to 0.89; an Engineering Bay within 120 s 0.46 to 0.82 (style 1). Matched,
    two style-1 cells have both sides: looked, 6-8 minutes, 1-2 turrets had, 0.96 [0.90, 0.98] against 0.42 [0.26, 0.60]
    (separated); looked, 8-10 minutes, 3 or more had, 0.34 against 0.31 (not). Styles 2-3 have no matched low-belief cell
    with 25 games. So the belief separates the ring's start in style 1 where it can be tested, nothing past the ring, and
    styles 2-3 can't be tested matched. Against lurkers the pros cut turrets (by 10:00, style 1: 3.1 against lurker first in
    65 games, 9.6 against spire first in 1,313; styles 2-3 3.3 and 7.2), and gate 4's Gary (answers off) did not (style 2:
    7.5 placed against lurkers, 8.1 against spires, placements with retries): retiring answers.py needs the lurker turret
    cut too. The mineral lines: the pros' TvZ turrets by 10:00 47% on a mineral side (the natural's 30%, a newer base 5%),
    Gary's in gate 4 36% (the natural's 19%, a newer base 14%), from the placement model's odds: a placement-model gap,
    not a rule's.

- **gt0.54dev, the strict card's two bugs, and the turret flood diagnosed (2026-11-25; 0 games).** Two live LAN TvZ games
  against the user (runs/live/live_20261125, style 2 with no strategy; live_20261125_g2, `gt1dev+scansample+shadow+trunk`
  `--strategy "practice standard bio, strict"`, so with answers.py on).
  - *Bug A, the strict mask:* strict masked every off-card one-off before the horizon (10:26 for style 1), the key items
    the card covers or not. Game 2 had no Comsat from 4:36 to 9:39 (22 draws masked) and no Infantry Weapons (16), so
    the scan sampler never scanned. The fix: strict masks only the off-card one-offs the card covers (a style's card: the
    taxonomy's key items; a replay's card covers every one-off, unchanged). Re-applied to the masks of the 41 strict games
    on record (DR299a*, DR300a*, game 2): still masked are the covered items off the card (Science Facility, Stim Packs off
    style 1, the first Machine Shop, the second Factory) and every card item drawn before its window. Freed: Control
    Tower, Armory, Comsat, Ion Thrusters, Infantry Weapons, the second Refinery, Spider Mines, Siege Mode, the second
    Starport, Infantry Armor.
  - *Bug B, milestones reopened:* `_open` read the live count. Game 2's Barracks #3 lost at 8:41 was asked for again at
    8:45 (a Control Tower dropped for it), and its natural lost at 10:21 made "Command Center #1 due at 2:42" the goal at
    10:26 (a Science Vessel dropped), its money held in the card's reserve to 14:48. The fix: a milestone whose building
    stood (finished or not; a placement not started does not count, it can still fail) is met for good, and past the
    horizon the card emits, reserves and masks nothing.
  - tests/test_card_macro.py (new, a stand-in Gary) holds both and fails on the old code; test_trunk_faithful, test_parity
    (gt1, gz1, gp1 byte-identical), test_smoke_game, test_pairs, test_live (a strict card) and test_matchups pass.
    Gate 2's 18 of 20 was measured under the old mask, so it is stale until the 20 drills are played again.
  - *The turrets* (diagnosis only; the same extractor for Gary and the pros, eval/style_adherence.py's, Missile Turrets
    ordered by 7:30): the modern style-1 pros on the ladder maps 7.3 (p90 10; 9.2 by 10:00; the first at 5:36). gt1dev
    without a card plays like them: G4299a's style 1, 7.0 (10.0 by 10:00, the first at 6:01). The flood is strict's:
    DR300a1 10.8 (16.2 by 10:00, the first at 5:10), game 2 11 (14). The Engineering Bay stands at the same time with or
    without the card (3:41, 3:33; the pros 3:48), but strict decided no Infantry Weapons by 7:30 (gt1dev 0.93, the pros
    0.95) and no Comsat: those draws fell to the next in the dice's order, the turret at 33-42%. The odds rest on "its
    decisions so far": game 2's first turret was a dice draw at 2% (5:02), and 15 s later, with one turret among its
    decisions, the model gave the next 36% (0.08 with that group zeroed): the pros' turrets come in a ring (0.7 by 5:30,
    5.5 by 6:30), so one decided reads as the ring begun. Bug A's fix should take strict back to gt1dev's turrets; the
    drills' re-run is its check.
  - *The turret bursts, and no undercount* (corrected 2026-11-26, 0 games; the entry first blamed `queued_builds`): 236
    of G4299a's 747 turret decisions by 7:30 came within 2 s of the one before (DR300a1 40 of 127), but not through the
    queue: a building already queued is passed over (macro.py, "queued already") and is the goal again before any query
    once it can start, and only 39 turrets were queued in G4299a's first 7:30. The bursts are builds handed to parked
    builders, each noted at the hand-off and seen by the next query (tests/test_inputs.py's game: three decided at
    6:28-6:29, play's "decided" 3 at 6:31). Counting a queued build at its decision (tried as option qnote, not kept) moves
    play further from the data: play already counts ahead of the replay, which counts the build command at the
    placement, after the walk. tests/test_inputs.py fails at gt0.54dev with or without it: the Terran's decided (and the
    critic's) off at 21% of 107 moments, mostly Missile Turrets (it was 5% when the block was first checked, 2026-10-31),
    and the Zerg's placement inputs at 3 of 12 blocks (6 buildings). The bursts' cause in the model is open: the pros
    build turrets in rings too.

- **Phase 1 completed: the user's sign-off and the docs closeout (2026-11-25; 0 games).**
  - The user signed Phase 1 off on gate 2 (18 of 20), gate 4 (passed) and their review of the coach's answers as gate 3's
    blind part.
  - docs/ARCHITECTURE.md §6.11 now describes what shipped, and its status table points there: `contracts.py` (not frozen),
    the sighting states, the plan belief, the scan sampler, `StrategyState` and the trunk, the recipe card,
    `StrategySpec` with `strategy_compile` and `--from-replay`, the trace's join ids, and eval/coach.py.
  - The section also records where the build departs from the design: dataclasses rather than protobuf, the prompt matched
    against the catalogue with no LLM, templates with no narrator, and the scan sampler a STOP-GAP. It gives each gate's
    result as its entry left it.
  - All of it is options on gt1dev (gt0.53dev), not in gt1.
  - docs/REFOCUS.md marks Phase 1 completed, with a results block. Phases 2 and 3 stay open, so the document stays the
    plan for them and is not superseded.
  - AGENTS.md's `answers.py` entry gains step 7a's read and gate 4's result for the whole build. That includes style 2's
    Academy by 8:00: 22% against RD285a's 56%, the pros 48%. The entry stays: the mutalisk answers have no successor.
  - TODO.md: Phase 1 done; `gasahead` into every build, and Phases 2 and 3, as open lines.
- **Phase 1 step 9: templates, the execution join, the faithfulness test and the blind pack; the user's step 8
  decisions carried out (2026-11-25; 0 rounds, 6 check games).** The user's decisions on step 8:
  Arm B is strict mode only (drills), not a reactive arm: normal play stays step 7b's
  gt1dev+scansample+noanswers+shadow+trunk (the card log-only; option `armb` kept, no round planned); strict card
  execution is a drill contract the user asked for, not a stop-gap (AGENTS.md unchanged); Arm A skipped.
  - *The strict card's money wait.* A due milestone whose money isn't there is no longer the macro's goal (as the goal it
    held the macro and the SCVs behind it: 17 at 6:00 in the strict style-2 pre-flight game): its money is held in the
    card's reserve, less what the income brings while a building's worker walks, and the model decides on with the rest;
    at most 30 s, then asked again after 10 s (as the goal was dropped and asked again). The first build deadlocked
    (PF297_deadlock): each waiting milestone's check counted the others' gas, and the gas held beyond what Gary had made
    the macro's gas test refuse even gasless goals (12 SCVs from 4:00 to 8:00, 2,748 minerals banked); fixed: a milestone
    yields only to the ones before it, the gas held is capped at Gary's. The same game played again (PF296's seed,
    KnockOut): SCVs at 4:00 / 6:00 / 8:00 / 10:00 16 / 24 / 37 / 47 (before 14 / 17 / 28 / 35), every milestone met (9/9,
    as before). In strict mode a goal of the model's own that is the due milestone's item is kept as it (it was dropped
    and asked again as the card's).
  - *The style-3 drill's Factory (DR295a3, KnockOut), played again.* The lost builder ("its SCV is gone", no death): the
    SCV was taken from the gas and was inside its refinery, out of the unit list for a moment (option `gashidden`,
    executor.py `_in_gas`: missing for up to 2 s, a builder Gary had on gas isn't gone; in gt1dev, gt0.52dev; off in
    gt1, gz1 and gp1, whose parity hashes are unchanged). Played again: no builder lost, 7/9 (before 7/9), the Factory
    +34 s (+45), the Starport +67 (+59). Whether gashidden is the drops' cause is a hypothesis for most of them: over
    the 36 "its SCV is gone" drops of steps 7b-8 (the builder taken as the last one-unit order before the drop), 10
    builders had been on gas (5 seen alive later, gashidden's case), 26 not (20 seen alive later: another cause, open).
    The Factory's delay is not the card's: its gas came at 2:35 (the gas head took the
    gas workers from 3 to 1 at 2:32), then its builder walked 19 s to the natural, where the placement model put it;
    the macro sends a builder ahead of the minerals it waits for, not ahead of the gas (every build's, not a strict fix:
    open).
  - *Fighting Spirit (TB295a4) checked: not a belief bug* (the step 8 entry below corrected).
  - *Live play.* `gary/play.py` takes `--strategy`, `--from-replay` (`--from-player`) and `--card`, resolved when the
    game starts and the enemy's race shows (one helper with eval/match.py, `strategy.resolve`); a spec that isn't "ok"
    is printed and Gary plays its manifest's own (a live game isn't refused); the spec is saved beside the POV log.
    tests/test_live.py's new case plays the Terran's dev build on the live path with a compiled strict prompt (the card
    held, strict, the spec saved, the opening played); the three races pass as before.
  - *The templates* (eval/coach.py, no LLM): the five questions of docs/REFOCUS.md §3.5, each statement citing its record
    ([#id Lline time]: the trace's id where it has one, the records file's line, Gary's clock) and ending with the
    viewer command at the moment. Q1 the style decision and the card held or log-only, each milestone against Gary's own
    decision of it; Q2 the plan belief's last sample (its odds, seen / confirmed absent / unscouted from its evidence and
    the sightings) and the trunk's branch score on it in words (the cell, P_pro, the contrast, why started or not); Q3 the
    macro's building and tech decisions of the minute, who chose (the dice, the card, the trunk, a rule), what was set
    aside and why, each one's order and fate, a trunk item's chain up to its belief; Q4 the commit model's draws of the 30
    s before (odds, the inputs they rest on), the army's sends, the role model's orders in contact, "no army decision"
    when there was none; Q5 a supply block (the depots' decisions and fates, the hands, the macro's waits), a card
    milestone late, a build dropped, losses. `--baseline` prints eval/why.py's listing of the same window instead. The
    records now keep each branch score's whole state (branch_select `fields`, `p_tech`), and a goal of the trace's taken
    over by a rule (the first Barracks by a time, a depot ahead) writes its drop (records only; play unchanged).
  - *Gate 3, the execution join* (eval/trunk_join.py, its criterion written in its docstring today, after steps 7b and
    8 were read by its counts, so not blind to them): the trunk's, what the gate names and normal play runs, **89 of 89
    directive items asked with the game running on started (100%; >= 95%)** over TC294a4, TK293a\*, TB295a\* (40 games);
    the card's apart (a forced goal ordered says little): of 293 milestones decided and handed in TB295a\* and DR295a\*,
    292 ordered within 120 s; the two together 381 of 382. 1 of 414 decisions has no logged outcome, a silent drop:
    a card's Command Center taken over by the first-Barracks rule in a game the Zerg was winning (TB295a9, KnockOut), the
    case the records now write; 4 more came in their game's last 30 s.
  - *Decision faithfulness* (tests/test_trunk_faithful.py, `selector.minimal_flips`): a synthetic table, one decision
    with one cause (the belief or the look alone flips it) and an overdetermined one (late and looked: neither the look
    nor the clock alone flips it, the two together do); and every branch score of the chain table in TC294a4 and
    TB295a\* (298: 276 from their finest cell's key, 22 rebuilt from the plan belief and the replay) re-queried in memory
    to its recorded P_pro and take, each of the 11 starts flipped back by setting the belief to the contrast's (by
    construction, as REFOCUS says), **0.04 ms a query** (the budget 1 ms); and a 6-minute game of the gate 4 build
    (PF298) whose 7 branch scores kept their whole state, re-queried from it. Its edits are the trunk's inputs (the
    belief's bucket, the looked split, the own state), not the sightings the belief is computed from.
  - *The blind evaluation pack* (eval/blind.py; its rules, the rubric and the pass written in its docstring before any
    moment was drawn, amended after the first draws as below): runs/blind/BE297 (pack.md, sheet.csv; the key apart,
    key.json): 30 moments, 6 per question, from 27 held-out games (TK293a\*, TB295a\*, less four: two whose records were
    read while writing the templates, two whose answers were read in a first draw; written on TC294a4 and the drills);
    each answer from the records up to the moment only. The baseline arm is eval/why.py's own lines for the question's
    window (its default order lines, production orders sent among them, its hands column), the 16 records nearest the
    moment. Part 1, prediction: one answer a
    moment (3 templates and 3 baseline per question), the grader picks what Gary did next (Q1 and Q3 the next building or
    tech decision of four, Q2 whether the anti-lurker plan starts within 2 minutes (3 yes, 3 no), Q4 the army's next
    commitment in 60 s (3 with one, 3 holding), Q5 how soon a supply block ends). Part 2, usefulness: both answers as X
    and Y, each 1-5, one preferred. Pass: the templates' prediction accuracy over the baseline's, their usefulness 3.5 or
    more and preferred in 60% or more (thresholds of eval/blind.py's, not REFOCUS's: the user's to confirm); 15 moments
    an arm, so a difference under about 30 points of accuracy is noise.
    Not blind: the arms look different (prose and a listing). Graded by the user; `python -m eval.blind --grade` scores
    the sheet. After the first draws, seen in their counts and answers: Q4's rule read a commit choice as "engage", the
    records write "engage to (x,y)" (every Q4 truth had come out "holds"); the baseline was shorter than eval/why.py
    shows (no production orders sent, cut at the window's start); part 1 showed the viewer command, whose clip ran past
    the moment; two format bugs of the templates (a depot's or a research's order to the game not joined to its
    decision; a wait for nothing printed "None"). Fixed, the pack drawn again with the same seed (297). The viewer
    command was run once (TC294a4, a 10 s clip).
  - Gate 2 stands at step 8's 18 of 20 on the strict code before today's fix; after it, 2 drills played: style 2 met
    9/9, the style-3 drill 7/9 (the Starport +67 s, +59 before). The 20 drills again is the user's call.
  - `gary.play --strategy` without a dev build named puts the card on gt1 (the playing build), not tested: the live
    test and every game here used gt1dev.
  - Tests on the final code: smoke, parity (gt1, gz1, gp1 unchanged), test_matchups in all 6 matchups, test_live (5
    cases), test_trunk_faithful. Games: 6 check games where 0 rounds were approved (11 minutes each: the strict fix's
    deadlocked pair, the pair again, the style-3 drill a third time; and the 6-minute trunk game), and the tests'
    games. Gate 4 waits for the user: RD285a stays the baseline (gz1 untouched).
- **Phase 1 step 8, Arm B: the results (2026-11-24; 20 drills, 16 suite games, 5 pre-flight games, as written
  below).** *The drills (gate 2):* 18 of 20 met every milestone, the gate's floor: style 1 8 of 8 (12 milestones),
  style 2 8 of 8 (9), style 3 2 of 4: the first Factory (149 s +- 21) 27 s late on Fighting Spirit and 45 s late on
  KnockOut, the Starport 59 s late there. From the records: the Factory's goal was emitted at 142-144 s and handed at
  159-160 s, waiting for its 100 gas (the Refinery's three SCVs), and on KnockOut the executor dropped it a second
  after it was handed ("its SCV is gone", no death in the records: an executor fault, not harassment), the goal asked
  again 10 s later: money and the hands, as the expected failures said. The criterion is no easy one: step 7b's 16
  games (no card, reactive, against a Zerg that attacks) meet it in 3. But the build per style of the drills
  (eval/style_adherence.py): told style 1, 8 of 8 play style 1; told 2, half play style 2 and half style 3; told 3, the
  same: the two cards share most one-offs, and the classifier reads the units too (vultures against wraiths and
  valkyries), which the card does not hold. Gate 2's "matches or improves the build per style" is not met for 2 and 3.
  Every milestone met in 18-20 of 20 drills, its median distance from the card 1 to 12 s. The pre-flight games (not
  drills): strict styles 1, 2, 3 each 12/12, 9/9, 9/9, and both sources end to end through eval/match.py,
  --strategy "practice standard bio vs hatch first 2 hatch muta" (compiled to style 1, strict, the opponent style 1)
  12/12 and --from-replay a modern pro's Attitude game (14 milestones of the player's own) 14/14. The strict style-2
  pre-flight game had 17 SCVs at 6:00 (the others 27-38): the drills grade timings, not the economy.
  *The suite (TB295a\*, reactive Arm B with the trunk, paired with TK293a\*):* gt1dev played style 1 in all 16, as in
  TK. Arm 0 (eval/style_adherence.py --arm0): Gary's median milestone error over the pros' spread 0.6x (TK 1.4x,
  RD285a's 1.4-2.1x); the second Barracks 0.07 min off its time (TK 0.88), the Engineering Bay 0.38 (0.78), the
  Factory 0.10 (0.60), the Command Center 0.08 (0.24). But the card's items now come in nearly every game where the
  pros' share is a half: the Bunker by 8:00 in 88% (the pros 56%, TK 31%), the Starport 75% (55%, 38%): a card is the
  items half the pros make, and emitting them makes them always. The gap per window, per opponent style (16 games: a
  direction only): TK nearer the pros at 0-5 minutes against all four (-0.010 to -0.038) and at 5-10 against three
  (style 1 -0.100 [-0.181, -0.008]). The economy: SCVs at 6:00 by opponent (TB / TK) 25.5 / 27 (style 0), 24 / 29.5
  (style 1), 26 / 26.5 (lurkers); at 4:00 17-18 / 19-20. Two mechanisms show in the records and these games can't
  separate them (a hypothesis each): the card's goals hold the macro while they wait for their money (a median 20 s of
  2:00-6:00 a game, up to 75; the macro decided 41.5 times there to TK's 52, SCVs 14 to 16; the Odyssey games, where
  the model met the card itself, unchanged), and the reserve. The mask is not it: it passed over 16 decisions in the 16
  games (the first Machine Shop 10, the Science Facility 6). Results: won 5, lost 6, 5 to time (TK 12, 2, 2):
  against zergling pressure lost 3 of 4 (2), the style-1 Zerg's 4 won became 1 won and 3 to time, the lurker games 1
  won, 2 lost, 1 to time (TK and TC294a4 won 3 or 4). Fidelity comes before wins, but the gap went the other way too,
  so Arm B as built is not nearer the pros overall: it holds the card's timings and pays in workers.
  The trunk with Arm B: 2 starts in the 4 lurker games (Attitude 6:34, Odyssey 7:38; on Fighting Spirit, Lurker
  Aspect at 6:53, the belief read lurkers at 0.001-0.05 though Gary had looked: not a belief miss (step 9's check, 0 games:
  that Zerg, told lurker first, built its Spire first at 4:47, the Hydralisk Den at 6:20, Lurker Aspect at 6:53, lurkers
  after mutalisks, and Gary saw the Spire and the Lair at 6:45: lurker first near 0 was right), and the Machine Shop came
  late by the model's own odds, masked once; KnockOut had no start), and the dry run's false start (zergling pressure, Odyssey 7:05); the
  join 20 of 21 items started (the 21st the game ended first), 23 of 24 decisions handed and followed, the last one at
  the game's final second. After Lurker Aspect in the suite's four lurker games (TB / TC294a4): Siege Mode median +207 /
  +220 s, the first vessel +249 / +290 (the pros +256): the card's Starport at 7:30 brings the vessels to the pros'.
  tests/test_matchups.py passes in all 6 matchups on the final code (trunk and armb on every race's dev build).
  Games: 49 played where 40 were approved (the 8 lurker check games, 4 over by a --maps slip; 5 pre-flight games; 20
  drills; 16 suite games), and 6-minute smoke games. What to look into before Arm B is judged again: the reserve's income (MINING 1.0 a worker a second is the macro's
  estimate, likely high early), a card goal that waits for money not holding the macro (the bank escape's lesson), and the
  card's share (a milestone at half the pros is emitted in every game): each is a 0-game read of TB295a\*'s records
  first.
- **Phase 1 step 8, Arm B, written before its games (2026-11-24; the user's approval: 20 drills and 16 suite games;
  Arm A skipped unless Arm B fails).** The code, 0 games: gary/agent/card_macro.py CardPlan (options `armb`, reactive,
  and `strict`, drills): the told or chosen style's card (gary/policy/card.py) held by the macro. A milestone not had is
  the macro's goal 10 s before its time (the replay's clock), after the trunk's directives' goals; from 30 s before that
  its minerals are in Gary.committed() (the one reserve: a milestone that is the goal, queued, placed or parked is
  counted there or by its own check already) and its gas in the macro's kept money; before the card's horizon (its last
  milestone's time and tol) an off-card one-off of the model's (macro.py _one_off: tech buildings, add-ons, research,
  upgrades) is passed over, under 10% of its odds in reactive mode, always in strict mode, where a card item drawn
  before its window (t - tol) is too and a due milestone takes the place of the model's own goal. An item of an active
  trunk directive is never masked, and while one has an item left the card reserves nothing (reactive). Every goal is a
  decision under the card's strategy_state record, every mask in the decision's passed-over options.
  gary/agent/strategy.py: StrategySpec; from_style; from_replay (a replay's player's one-offs by 8:00 at their times, the
  tolerances of the nearest style's card); compile_prompt (a request read against the catalogue's names, each side's
  style where exactly one matches, else "ambiguous" with the candidates and their shares, or "unsupported"; "drill",
  "practice", "strict" ask for strict; units named are said to be ignored); eval/match.py --strategy, --from-replay,
  --card (a spec saved beside the replay; not "ok": no game). Option `noarmy` for the drills' opponent (no army layer:
  its fighters stay where made; the arbiter's one unguarded army call fixed). Checked: a 6-minute strict drill (style 1,
  Fighting Spirit) met its 10 milestones due by 6:00 within 19 s; parity, smoke and pairs pass.
  *Changed before any drill or suite game (a review of the plan, 0 games):* the drills' grader read Gary's items only
  to 8:00 (style 1's Factory and Starport fall after): it reads the whole game now; the strict window (not before
  t - tol) holds for every card item, the Barracks, the Bunker and the expansion too, not only the one-offs. The mask's
  MASK_P, 0.10, counted before the suite from step 7a-7b's records (32 games, all style 1): off the card before its
  horizon, with odds under 0.10, the Comsat 20 of 50 decisions, the infantry upgrades 29 of 49, the Barracks after the
  third 41 of 51; but those are no key items of the taxonomy (taxonomy/discover.py KEY_ITEMS), so the card says nothing
  of them: reactive mode masks only what the card covers (a key item and count under half the style's pros make by
  8:00), which leaves the first Machine Shop (8 under 0.10, 3 over) and Science Facility (6, 10), and never a Comsat.
  The reserve: the strict smoke game had 20 SCVs at 6:00, the same game without the card 24; a Command Center
  milestone's 400 minerals held whole for 30 s before its emission stopped the SCVs, so the reserve is now what the
  income (the workers at the macro's MINING) won't bring by each milestone's emission, summed in order, and none once
  a milestone is emitted (its goal's own check holds it): 22 SCVs at 6:00 (an SCV waits about 10 s for the first
  Barracks on time). Pre-flight games, not drills (seed 4100, 11 minutes, against gz1dev+noarmy): one strict game of
  each style (1 Attitude, 2 KnockOut, 3 Odyssey), and the two sources end to end through eval/match.py: --strategy
  "practice standard bio vs hatch first 2 hatch muta" (Fighting Spirit) and --from-replay a modern pro's Attitude game
  (the player's card, nearest style 1, 14 milestones), each graded against its own spec (eval/drills.py --games).
  *The drills' tolerance, written before any drill (eval/drills.py):* a milestone is met when Gary's own order of it
  (the replay's commands) is within max(its tol, 15 s) of its time, tol being the card's (the style's pros' 90th
  percentile of distance); a drill passes when every milestone of its card is met. Gate 2: 18 of 20.
  *The drills (20):* gt1dev+strict+told<N> against gz1dev+noarmy+told1 (the 2-hatch mutalisk Zerg, its army home), the
  suite's four maps, 11 minutes (style 1's last milestone is due by 10:26), no gg: DR295a1 style 1 seeds 4004-4005 (8),
  DR295a2 style 2 (8), DR295a3 style 3 seed 4004 (4). Expected: 18 or more pass; a miss would be money or the hands
  (eval/drills.py prints which milestone and by how much), or a game ended early.
  *The suite (16):* TB295a9/1/0/4, gt1dev+scansample+noanswers+shadow+trunk+armb against gz1dev told 9, 1, 0, 4, the
  suite's maps, seed 4004, gg on; paired with TK293a\* (and TC294a4 for the lurker games, the same trunk table as here).
  Measures: Arm 0's milestone error over the pros' spread (eval/style_adherence.py --arm0) against TK293a\*'s, the build
  per style, the gap per window (eval/gap_windows.py, TB against TK: 16 games, read as a direction only), Siege Mode and
  vessel timings after Lurker Aspect (eval/answer_time.py), the trunk's join, tests/test_matchups.py with the trunk and
  armb on every race's dev build. Expected: the milestone error nearer the pros' spread than TK's (Arm 0 found 1.4x to
  2.1x), worst items (style 2's Factory, the turret is not a card item) nearer; the lurker answer unchanged or earlier
  where the card's Factory comes sooner (Fighting Spirit's 7:34 start waited for Gary's Factory).
- **Step 7b's table fixed: the chain's next item, a matched contrast (2026-11-24; 0 games to choose it, then 8 lurker
  games; the user's decisions).** Why: step 7b's event (Siege Mode within 120 s) made Gary's own stage gate the start.
  The user asked for the chain's next missing item (Factory -> Machine Shop -> Siege Mode, Starport -> Science Facility
  -> Science Vessel) and for the directive to cover tanks and vessels when Gary researched Siege Mode first.
  *Read first, 0 games, the event "either chain's next item" (train/pro_branch.py, 36,267 moments of 2,431 modern
  games; the vessel from the raw Train commands).* Under step 7b's contrast (the low-belief cell at the same backoff
  level) it started in the 4 lurker games of step 7a (Fighting Spirit at 6:03 as expected) and none of the others, but
  by pooling: high beliefs come late, and the pooled low-belief cell is mostly early minutes. Looked, 6-8 minutes, no
  Factory or Starport: the pooled low-belief cell 0.45, the matched one 0.90 (a Factory then is the base rate, not an
  answer to lurkers). So the contrast was revised before the table met any of Gary's games: the most specific
  low-belief cell with 25 games (contrast_level "finest"). With it: 1 start of 4 (the vessel chain's next item comes at
  0.90+ whatever the pro believes). The user chose the third option: the matched contrast, the event counting chain A
  (Factory, Machine Shop, Siege Mode) until Siege Mode is had, then the vessel chain
  (runs/selector/TvZ_T_PREP_VS_LURKER_chainA_20261124.json; step 7b's table kept for TK293a\*).
  *Its dry run (0 games, eval/trunk_dryrun.py over NA292a\*):* starts in the 4 lurker games, each at "a Factory, no
  Machine Shop": Attitude 7:34 (step 7b 8:06), Fighting Spirit 7:34 (8:36), KnockOut 9:04 (9:36), Odyssey 6:33 (not
  offered in 7b); a high-belief pro adds the Machine Shop within 2 minutes at 0.59-0.69, a low-belief one at 0.34 or
  less (Starport first): a choice the belief makes. One false start: the zergling-pressure game on Odyssey at 7:03, P(lurker)
  0.24 unlooked (cell 0.59 of 47 games against 0.33): what pros do at those odds. Fighting Spirit starts at 7:34, not
  6:03, as Gary had no Factory until then: a card milestone's job (step 8), not the trunk's. The scorer reads each
  chain's position counted as the pros' items are (ordered: in production or placed counts, executor.count), records
  the contrast cell, and offers the branch until every chain is had (gary/agent/selector.py, trunk.py).
  *The check games (TC294a4):* gt1dev+scansample+noanswers+shadow+trunk against gz1dev told 4, seed 4004. Launched with
  --maps ladder, so 8 games were played where the user approved 4 (the suite's four and four other ladder maps; my
  mistake, read as extra lurker games). Every one started PREP_VS_LURKER (the suite's four at the dry run's times to 8
  s), every lurker tech real by then; each directive completed 103-202 s after; the join: 54 of 54 items asked started,
  58 of 58 decisions handed and followed by their fate. After Lurker Aspect, the suite's four (step 7b / step 7a): Siege
  Mode +220 (+216 / +246), the first tank +227 (+224 / +230), the first vessel +290 (+292 / +292); all eight +192, +198,
  +277; the pros +174, +157, +256. The earlier start moved nothing on the suite's maps: the records show the Machine
  Shop asked once the Factory was free, 31 s (Attitude) and 46 s (Fighting Spirit) after the start, the plan waiting
  while it finished a unit, so it came within seconds of step 7b's; the Starport asked at once, the Science Facility
  at the same second as before. Won 5, lost 1, 2 to time.
- **Phase 1 step 7b: the results (2026-11-24; 16 games, as written below).** TK293a\*, paired game by game with NA292a\*.
  *Before the games (0 games):* step 7a's "no Science Vessel in any game" was the measure's (units read only to 8:00;
  eval/answer_time.py fixed, above), so the user's vessel check found no bug in Gary. The trunk and its contracts as
  written below; tests/test_matchups.py passes in all 6 matchups with the trunk on every race's dev build
  (gt1dev+trunk, gz1dev+trunk, gp1dev+trunk: the matchups without a model or table say "not enough evidence" and play
  on), tests/test_parity.py unchanged, tests/test_smoke_game.py, and tests/test_pairs.py with the trunk on (the bots'
  deep copy).
  *Starts:* PREP_VS_LURKER started in 3 of the 4 lurker-first games, at 8:06, 8:36 and 9:36 on the replay's clock
  (+185, +201 and +234 s after Lurker Aspect); P_pro 0.80 (39 games, a Factory, looked) and 0.67 (36, a Machine Shop,
  looked), the low-belief contrast 0.05 and 0.43. The fourth (Odyssey): Gary's macro ordered Siege Mode before the
  belief's sample would have started it, so not offered, and the trunk never owned its tanks or vessels. The dry run
  had said Odyssey would start: a clock slip (replay items at 42 ms a frame, the samples at frame / 24, 0.8% apart,
  4 s at 7:30); on one clock (eval/trunk_dryrun.py, eval/trunk_join.py fixed) it predicts all four, the three starts
  within 2 s. False starts: none in the 12 other games, but a weak test: the belief's lurker odds never passed 0.30
  there (zergling pressure 0.22-0.30, the spire games 0.05-0.19), so none reached a cell that could start it. The 13 games without a start are NA's record for record
  (the trunk's own records apart); the 3 with one part from NA's at the start (482, 512, 571 s): nothing else moved.
  *The execution join (eval/trunk_join.py):* per item the trunk asked, 15 of 15 started (a Machine Shop, Siege Mode 3,
  the Siege Tanks 3, a Starport, Control Towers 2, Science Facilities 2, Science Vessels 3; the items Gary made before
  the trunk asked them have no decision, and every directive ended with every item had, 80 to 171 s after its start);
  per goal decision (17, ask-again repeats included), 17 handed and followed by their fate; no drop, no decision
  without a child. The last hop is by count, not id: 12 of the 17 have their own sent order naming the item between
  the hand-off and the fate; the other 5 (a Starport, a Siege Mode, two Science Facilities, a vessel) were underway
  from the macro's own earlier decision, their fate 0-3 s later, and made no duplicate (the tech buildings by 12:00 as
  NA's or fewer).
  *Timings after Lurker Aspect, per game (seconds; NA -> TK):*

  | | Siege Mode | first Siege Tank | first Science Vessel | Science Facility |
  |---|---|---|---|---|
  | Attitude SE (started 8:01) | +268 -> +218 | +238 -> +225 | +302 -> +304 | +261 -> +262 |
  | Fighting Spirit (8:32) | +229 -> +214 | +223 -> +223 | +295 -> +302 | +250 -> +254 |
  | KnockOut (9:31) | +264 -> +246 | +246 -> +252 | +288 -> +281 | +226 -> +226 |
  | Odyssey (no start) | +144 | +141 | +208 | +157 |
  | median of 4: step 7b / 7a / step 5 (answers on) / the pros | +216 / +246 / +172 / +174 | +224 / +230 / +180 / +157 | +292 / +292 / +258 / +256 | |

  *Where the time goes (replay clock; first sight from eval/scouting.py on the paired games, the branch_select records
  per sample):* Attitude: Lurker Aspect 301, the Den first seen +91 s, the start +94 s after (at 6:31-7:01 the belief
  0.27-0.29 with no Factory, P_pro 0.02; at 7:31 0.62 with a Factory, 0.43; at 8:01 0.85, taken), Siege Mode +33 s
  after; Fighting Spirit: seen +23 s, the start +178 s after (the belief 0.65-0.73 and looked from 6:03, but no Factory:
  P_pro 0.25 of 25 games; a Factory and no Machine Shop 0.43; the Machine Shop at 8:32, taken), Siege Mode +13 s;
  KnockOut: seen +187 s (Gary didn't look), the start +47 s after (a Factory 0.43, then the Machine Shop), Siege Mode
  +12 s. So the own stage is the main gate once Gary sees, and seeing in one game; the belief in one. That is the
  table's event: Siege Mode within 120 s is rare for a pro with no Factory or Machine Shop, whatever they believe, so
  the cell waits for Gary's own Factory and Machine Shop, and the directive's first items (a Factory, a Machine Shop)
  were asked in 0 and 1 of the 3 games. The alternative left to decide: the event as the chain's next missing item
  (a Factory for a pro with none) started within the window, so the stage stops gating the start.
  *Read:* the trunk carries the lurker answer end to end, every item started and joined, no false start in games that
  never came near one; but it starts late, +185 to +234 s after Lurker Aspect, so it moves Siege Mode 15 to 50 s earlier
  and the tanks and vessels not at all, against the expectation written before the games (vessels earlier by tens of
  seconds): the Science Facility, which the vessels wait on, came at the same second with it or without (the macro's
  own, already underway when the directive asked it, in 2 of 3), and answers.py's earlier lurker answer (step 5) came
  from reading a Den with a Lair at once. Results second: won 12, lost 2, 2 to time (step 7a 9, 2, 5); the three games
  with a start went from time to won, 3 games.
- **Phase 1 step 7b, written before its games (2026-11-24; the user's approval of 16 games).** The trunk (option
  `trunk`, gary/agent/trunk.py; the contracts in gary/agent/contracts.py with round two's amendments; the scorer
  gary/agent/selector.py ProFrequencyScorer) hands the lurker answer to a directive, PREP_VS_LURKER: a Factory, a
  Machine Shop, Siege Mode, 2 Siege Tanks, a Starport, a Control Tower, a Science Facility, 2 Science Vessels, asked in
  order as the macro's goals once it starts, ended when Gary has them all (no withdrawal in this version).
  *The pros' table (train/pro_branch.py, runs/selector/TvZ_T_PREP_VS_LURKER_20261124.json; 34,748 moments of 2,431
  modern TvZ games).* P_pro = the share of moments, every 30 s from 2:30 to 10:00 before the pro's Siege Mode, where the
  pro starts Siege Mode within 120 s, by the plan belief's cross-fitted odds of a lurker-first tech (train/plan_belief.py
  --oof: a fold that never saw the game), the looked state, the own stage (no Factory, a Factory, a Machine Shop) and
  the minute; 25 modern games a cell or the written backoff (the minute dropped, then the looked state, then the stage),
  n printed; the pros' win rates in the cell beside it, never decided on. Read before any of Gary's games were run
  through it: high belief and a Machine Shop, looked, 0.94 (52 games), a Factory 0.80-0.84; but low belief (under 0.2)
  with a Machine Shop at 8-10 minutes 0.58 (795 games): pros research Siege Mode by then whatever the Zerg went. So the
  rule, revised from the table alone: started where P_pro is 0.5 or more and its interval is clear of the same cell's
  with a belief under 0.2 (the part of the choice the belief makes). No low-belief cell takes it; every cell with a
  belief of 0.8 or more does (with no Factory by the backoff to the belief alone, 0.74 of 81 games: the directive's
  Factory first), 0.5-0.8 with a Machine Shop, 0.2-0.5 with a Machine Shop looked before 8:00.
  *The dry run (eval/trunk_dryrun.py, 0 games: the rule over step 7a's games, the same as step 7b's until the first
  directive goal).* Started in the 4 lurker-first games, none in the 12 others (0 false starts: the lurker tech ordered
  by then in all 4), at +141 to +228 s after Lurker Aspect (median +187 s), before step 7a's own Siege Mode in each by
  3 to 89 s. One check game (Odyssey, 12 minutes, not of the round): Gary's macro ordered Siege Mode at 7:31, before the
  belief's sample that would have started it, so the directive was not offered (the table counts only moments before
  Siege Mode): expect 2 to 4 starts in the 4 lurker games, and none in the others.
  *The round:* TK293a9/1/0/4, gt1dev+scansample+noanswers+shadow+trunk against gz1dev told 9, 1, 0, 4, step 7a's
  seeds and maps, paired game by game with NA292a\* (answers off) and SC291a\* (answers on). Measures:
  eval/answer_time.py's Siege Mode, first Siege Tank and first Science Vessel after Lurker Aspect, per game against
  NA's (step 7a +246 / +230 / +292 s median, step 5 +172 / +180 / +258, the pros +174 / +157 / +256); false starts
  (a start with no Hydralisk Den and Lair nor Lurker Aspect ordered by then, eval/trunk_join.py) in the 12 other games;
  the execution join (eval/trunk_join.py: per item Gary lacked at the start, started or never, the game's end apart;
  per goal decision, ask-again repeats included, its handed, queued, waiting or dropped child and its fate; a decision
  with no child is a pipe drop). Expected: no false start; where it starts, the vessels earlier than NA's by tens of
  seconds or more (the directive asks them as soon as a Starport, Control Tower and Science Facility stand), Siege Mode
  earlier only where the start precedes it; the style-9 games identical to NA's apart from the trunk's records (no
  start: the drift check). 16 games resolve a missing answer or a minutes-long shift, not a close one. Results second.
- **Phase 1 step 7a: the results (2026-11-24; 16 games, as written below).** NA292a\*, gt1dev+scansample+noanswers+shadow
  against the suite, paired game by game with SC291a\* (answers on). The option did what it says: no decision by
  answers.py in the 16 games (7-10 a game in SC's spire and lurker games: turrets in a mineral line against mutalisks;
  against lurkers a Factory, Machine Shop, Siege Mode, tanks, a Starport, Control Tower, Science Facility, vessels and
  Irradiate). eval/answer_time.py:

  | | first turret after the Spire | turrets by 150 s | turrets within 10 min* | first detection after Lurker Aspect | ComSat | Siege Mode | turrets within 10 min* (lurker) |
  |---|---|---|---|---|---|---|---|
  | step 7a, answers off | +83 s (8 of 8) | 6 | 11 (3 games: 6, 11, 12) | -24 s (4 of 4) | -24 s | +246 s (4 of 4) | 9 (3, 8, 9, 11) |
  | step 5, answers on | +83 s (8 of 8) | 6 | 9 (2 games: 1, 9) | -24 s (4 of 4) | -24 s | +172 s (4 of 4) | 5 (2, 4, 6) |
  | the modern pros (ladder maps) | +96 s (never 3%) | 6 (none 7%) | 10 (quartiles 8-12) | +34 s | +34 s | +174 s | 5 (2-8) |

  \* added after the games, not written before them; only games still running 10 minutes after the tech.
  What was written holds: the first turret by +150 s in 8 of 8 spire games (6 needed) with 6 turrets by then (3), a
  detection within +90 s of Lurker Aspect in 4 of 4 (3). But the criteria can't tell an answer from a schedule, and
  per game it is a schedule (0 games, the replays and eval/scouting.py's sight times): the first turret comes at
  4:09-6:31 and the ComSat at 4:08-6:01 against every plan, zergling pressure (2 of the 4 games still running) and
  lurkers as much as the Spire; in the spire games the first turret is before or within 30 s of Gary first seeing the
  Spire in 6 of the 7 that saw it (+52 s in the seventh), and the ComSat precedes Lurker Aspect, so the "detection at -24 s" is no answer.
  answers.py was no answer either: the games are the same until the first decision it forces, and at each (345 s, 348 s,
  359 s ...) the model's draw in the paired game took a Missile Turret too, so the first turrets are identical game by
  game. What does follow the plan, on or off: Siege Mode in all 4 lurker games (7:33-10:06; Lurker Aspect +144 to +268
  s off, +141 to +222 s on), in 3 of 8 spire games off (4 on). Where off and on differ: without answers.py's veto on
  turrets beyond one a base, more turrets by 10:00 (spire games median 10 against 8, lurker games 10 against 8.5; the
  pros 5 within 10 minutes of Lurker Aspect, 10 of the Spire, the latter on only 3 of Gary's games that ran that long,
  so unresolved), and the lurker answer later against lurkers: Siege Mode +246 s (on +172 s, the pros +174 s), the
  first Siege Tank +230 s (+180 s, the pros +157 s), the first Science Vessel +292 s (+258 s, the pros +256 s, 87 of 126
  within 10 minutes). (First written "no Science Vessel in any game, an execution leak": wrong, the measure's.
  ingest/build_orders.py keeps units only to 8:00, so eval/answer_time.py read every vessel as never, for Gary and the
  pros alike; it reads the units from the raw Train commands now, and Gary trained vessels in all 8 lurker games.)
  So: the macro model doesn't need answers.py for the first turrets or the ComSat, which it makes on its own clock
  whatever the Zerg plays, as answers.py's did; what answers.py moved is the lurker answer, Siege Mode, tanks and
  vessels, earlier by 34-74 s. Results second: won 9,
  lost 2, 5 to time (step 5: 10, 4, 2). The four style-9 pairs (answers.py never fired) are identical record by record
  apart from the shadow's own records, whole games long: no drift from the shadow.
  The live shadow over the 16 games: 228 plan records and the card's tags. The belief's odds of the true tech: spire
  first 0.79-0.96 at 4:00, 0.93-1.0 at 6:00, 1.0 at 8:00 (8 games); lurker first 0.04-0.16 at 4:00, 0.04 / 0.73 / 0.04 /
  0.16 at 6:00, 0.85 / 0.40 / 0.13 / 0.84 at 8:00; zergling pressure 0.00-0.12 to 6:00, 0.32-0.34 at 8:00 (2 games running).
  Its milestones agree with the offline pass (on time 153, delayed(odds) 19, hands 1; the Bunker delayed(odds) 9 of 14),
  its first one-off decisions before 10:00 too (170 on the card, 137 off; offline 170 and 162, the replay's re-issued
  commands).
- **Phase 1 step 6: the belief chosen, the card's tags, the shadow (2026-11-24; 0 league games, the user's approval).**
  *The sight model's 15% wrong calls in the step 5 games were not the scan's expiry.* Scans timed from their command
  (ingest/sighting_dataset.py, eval/scouting.py: a look notices a scan up to 2 s late; a sweep, measured, shows from
  about 8 frames after the command, always to 160, about half to 224, never past 256; SCAN_LASTS 168 from the command)
  left the SC games at 16%. The wrong calls were the flat 2.5-tile slack for buildings (one game, a Marine beside a
  Spire): the check now measures to the building's footprint (the races' SIZE tables). Wrong calls SC 15% to 1% (the
  catch 90% to 83%), SU 1% to 0% (92% to 86%). The sighting dataset rebuilt with both and the belief refit with it
  (runs/plan_belief/TvZ_T_20261124-123022): on the pros' held-out games joint Brier 0.462 / 0.408 / 0.367 at 4, 6, 8
  minutes against 0.464 / 0.405 / 0.374 without sightings, the tech part 0.121 / 0.070 / 0.034 against 0.123 / 0.071 /
  0.035: still next to nothing.
  *Looked and unlooked (Gate 1's split; train/plan_belief.py --gary, the 32 games of steps 4 and 5 pooled).* Looked: the
  plan's tech seen, or the enemy main known and looked at within 120 s with cover 0.5 or more. Prior-adjusted: the
  model's odds over the pros' floor taken as a likelihood ratio, times the plan shares of the suite's other games
  (Bayes with the suite's prior in place of the pros'). Brier, without sightings / with:

  | | n | joint model | joint adjusted | the pros' floor | the suite's shares | tech model | tech adjusted | tech floor |
  |---|---|---|---|---|---|---|---|---|
  | 4:00 unlooked | 30 | 0.997 / 0.997 | 0.701 / 0.693 | 0.955 | 0.800 | 0.751 / 0.759 | 0.531 / 0.545 | 0.813 |
  | 6:00 looked | 7 | 0.953 / 0.922 | 0.906 / 0.876 | 0.708 | 0.777 | 0.026 / 0.009 | 0.063 / 0.031 | 0.243 |
  | 6:00 unlooked | 23 | 1.078 / 1.066 | 0.673 / 0.662 | 1.036 | 0.807 | 0.836 / 0.870 | 0.437 / 0.453 | 0.999 |
  | 8:00 looked | 16 | 0.943 / 0.868 | 0.532 / 0.550 | 0.899 | 0.777 | 0.083 / 0.062 | 0.015 / 0.016 | 0.647 |
  | 8:00 unlooked | 6 | 0.716 / 0.921 | 0.333 / 0.429 | 1.119 | 0.815 | - / 0.669 | - / 0.159 | 1.202 |

  Read: where Gary looked, the tech part is near certain and right (0.01-0.08 against the floor's 0.24-0.65); the joint
  plan stays worse than the floor because the opening and hatcheries carry the pros' prior. Most of the 0.36-0.50
  calibration error is that prior met on a suite of four even plans: adjusted to the suite's shares the joint Brier
  falls 0.997 to 0.70 at 4:00 (ECE 0.44 to 0.28) and 1.078 to 0.67 at 6:00 unlooked (ECE 0.47 to 0.14), and at 8:00 looked it
  beats the suite's own shares (0.532 against 0.777). Unlooked, the model alone is no better than the floor, as
  Gate 1 expects. The two beliefs differ by less than 16-30 games resolve, either way by cell, so the step logs the one
  without sightings (the user's default for a tie; it also needs no sighting states in play): runs/plan_belief/
  TvZ_T_20261123-212915, pinned in gary/agent/manifests.py SHADOW.
  *The recipe card (gary/policy/card.py, eval/style_adherence.py --write-cards, runs/cards/TvZ_T_20261124.json).* Per
  style, each one-off (a building, add-on, expansion, research or upgrade; not units, depots or turrets) the style's
  modern pros on the ladder maps make by 8:00 in half their games or more, at their median time, due at that and their
  90th percentile of distance from it (one pro in ten late; at their median deviation half the pros would be tagged
  late). Pros a style: 1,555, 527, 310 and 22 (style 4). Style 1's card: Barracks 1:24, the second Command Center 2:42,
  Refinery 3:06, Academy 3:42, Engineering Bay 3:48, Barracks 2 4:30, Stim Packs 4:36, Barracks 3 5:06, Bunker 5:30,
  U-238 5:30, Factory 6:42, Starport 7:30.
  *The card's tags over played games (eval/card_tags.py, from the records and the replays).* RD285a (96 games, styles 1,
  2, 3: 56, 32, 8): 2,024 first one-off decisions, 47% on the card; off it 867 by the dice at median odds 0.08 (58%
  under 0.10) and 199 by a rule, most Comsats, Barracks past the third, Control Towers, Refineries, upgrades.
  Milestones due: on time 91%, delayed(odds) 8% (never decided), money and hands near 0, busy never; the Bunker on time
  40, odds 24; the Starport 75 / 20; the second Command Center 79 / 14. The step 5 games (SC291a\*, 16, all style 1):
  305 decisions, 54% on the card; off it 109 by the dice (median 0.07, 63% under 0.10) and 31 by a rule; milestones on
  time 89%, delayed(odds) 10%, hands 1%; the Bunker delayed(odds) 9 of 12. So where Gary is late on its card it is the
  model's odds that never pick the item, not money, a busy building or the hands; and half its one-off decisions are off
  the card, mostly low-odds draws. (Replay items are named apart from the macro's choices, "ComSat" and "Terran
  Infantry Weapons", and a replay counts a re-issued build command again: the offline pass now maps the names,
  card.py item_of; the live tags, from the buildings started, are the truer of the two.)
  *The shadow (option `shadow`, gary/agent/shadow.py, records "plan" and "card", gary/decision_log.py).* The belief
  every 30 s from 2:30 to 10:00, as its data samples (top 5 plans, tech sums, the model's name), and the card's tags as
  play goes. It draws from no random stream, so it needs none of its own: no order, no hands, no state another layer
  reads; the model and cards files are pinned in the manifest. Checked at 0 league games: gt1dev+scansample with and
  without it, Fighting Spirit, seed 4004, 10 minutes: every log identical apart from its own records (the views, the
  traces, the records), 15 plan and 39 card records; the live odds within 0.018 of the offline model's on the same
  rows (two samples 1 and 5 s late, the macro not stepped on the second); and four whole games in step 7a (below). tests/test_smoke_game.py and
  tests/test_parity.py pass. The 16-game soak the user allowed "if needed" wasn't: step 7a played with it on (below).
- **Phase 1 step 7a, written before its games (2026-11-24; the user's approval of 16 games).** gt1dev+scansample+
  noanswers+shadow (option `noanswers`: answers.py off, its goals, vetoes and tech scan; option `shadow`: log-only, play
  unchanged) against gz1dev told styles 9, 1, 0, 4, the step 5 suite's seeds and maps (seed 4004 on Attitude SE,
  Fighting Spirit, KnockOut, Odyssey-RE, gg on), paired game by game with SC291a\* (answers on). The measure,
  eval/answer_time.py (each answer the first ordered from 4:00, seconds from the Zerg's tech ordered): against the
  Spire, the first Missile Turret and the turrets by 150 s after it; against lurkers, the first detection (ComSat,
  Science Vessel or turret), the first ComSat, Siege Mode. With answers on (SC291a\*): the first turret +83 s (8
  games), 6 turrets by 150 s, none missing; against lurkers the first ComSat -24 s (4 games), Siege Mode +172 s. The
  modern pros on the ladder maps: +96 s, 6 turrets (none 7%); ComSat +34 s, Siege Mode +174 s. What would say the
  macro model answers alone: the first turret by +150 s in at least 6 of the 8 spire games and 3 turrets or more by
  150 s, and a detection within +90 s of Lurker Aspect in 3 of 4 lurker games. 16 games resolve only a large effect
  (an answer missing or minutes late, as answers.py's 443 forced decisions in 48 games suggest it could be); a delay of
  20-30 s is under what 8 and 4 games show, so not a verdict either way. Results second (won 10 of 16 with answers on).
- **Phase 1 steps 4-5 and the retreat hold: the results (2026-11-24; 48 games, as written above).** The three rounds
  pair game by game (the suite: gz1dev told styles 9, 1, 0, 4, four games each on Attitude SE, Fighting Spirit,
  KnockOut and Odyssey-RE, seed 4004, gg on). An SC round first crashed at the sampler's first scan (a set of
  bases: `Base` isn't hashable); fixed, and all 16 SC games played again. The told style by manifest (`told<N>`) was
  refused by eval/match.py's name check at first (16 games never started; fixed before any was played).
  *The suite as played (step 4, SU291a\*):* gz1dev landed on its told plan in 13 of 16 games by the pros' rule
  (zergling pressure 3 of 4, the 2-hatchery spire 3, the 3-hatchery spire 3, the lurker first 4; the misses one
  hatchery off). gt1dev won 8, lost 5, 3 to time.
  *The scouting measure (eval/scouting.py; Spire, Greater Spire or Den seen by 5, 6, 7, 8 minutes given it stood,
  n 11-12 games):*

  | | 5:00 | 6:00 | 7:00 | 8:00 | scans by 10:00 | first scan | targets: main / natural / other / field / own |
  |---|---|---|---|---|---|---|---|
  | RD285a (gt0.49dev, the scan on 2 maps of 8) | 2% | 1% | 11% | 16% | 1.56 | 7:09 | 11 / 1 / 7 / 49 / 31% |
  | step 4, gt0.51dev (the tech scan on every map) | 0% | 8% | 67% | 75% | 2.56 | 6:34 | 24 / 5 / 2 / 44 / 24% |
  | step 5, + scansample | 0% | 50% | 75% | 75% | 4.56 | 5:42 | 30 / 19 / 22 / 22 / 7% |
  | the TvZ pros (300 games) | 26% | 56% | 67% | 72% | 3.47 | 6:07 | 20 / 32 / 27 / 16 / 4% |

  Step 4's fix did what was written (11% to 67% by 7:00); the sampler brings 6:00 to the pros' (50% against 56%) and
  its targets to theirs; by 5:00 neither (the Comsat isn't up). The sampler scans more than the pros (4.56 a game
  against 3.47, their 1.52 a ready-Comsat minute against its 2.2): its rate counts every minute a Comsat is ready,
  and the pros' detection scans come from the same energy. The sight model's check called 15% of looks wrongly in
  the SC games (2% in SU): the building slack, not the scan (step 6, above). Results: won 10, lost
  4, 2 to time (step 4: 8, 5, 3); not the measure.
  *The retreat hold (RH291a\*, eval/pipe_table.py per round, pooled; eval/retreat_gain.py):* retreats made against
  the asked 0.26 (85,324 labelled unit-moments) against the paired step 4's 0.13 (95,334): twice, the pros' 0.78 still
  three times that. The retreating units 2 s later a median 0.4 tiles farther from the nearest enemy fighter (step
  4: 0.2), 4 tiles or more 12% in both, nearer 44% (43%): the hold keeps the retreat's label, it doesn't get the
  units away. What was written: twice or more against the asked (yes, from 0.13; the 0.22 of earlier rounds was
  another build's) and at least as far (yes, no farther).
  *The sight model's wrong calls in TvT and TvP (0 games):* 64% of the wrong calls in TvT were an eye below the
  building it was said to see (Brood War: a ground unit or building sees nothing on higher ground), and 45 of 49 in
  TvP a Spider Mine given the default 7 tiles (3). With heights (gary/policy/sightings.py: ground eyes see their
  height and lower, flyers and scans all) and the mine's 3, on 25-50 pro games a view: TvT 13% to 5%, TvP 10% to 7%,
  the others 0-2%, the catch 77-86% as before.
  *The plan belief re-scored on steps 4 and 5 (runs/plan_belief/TvZ_T_20261123-212915, no sightings; 16 games each;
  Brier, comparators fitted on other games; "Gary's other games" here are the suite's other games, near even over
  its four plans, which the pros' floor isn't):* the tech part beats the pros' floor at every minute in both (step 4
  0.751 / 0.678 / 0.177 at 4, 6, 8 minutes against 0.813 / 0.823 / 0.798; step 5 0.751 / 0.617 / 0.197), level with
  answers.py's read at 8:00 (0.149, 0.230) and ahead of it at 6:00 with the sampler (0.617 against 0.649); the joint
  plan worse than the floor at 4:00 and 6:00 (0.997 and 1.016-1.082 against 0.955-0.959) and better at 8:00 (0.861
  and 0.900 against 0.959). The calibration error stays high on Gary's games (joint 0.36-0.50) against the pros'
  held-out 0.025-0.05.
  *With the sighting states (2026-11-24, 0 games):* ingest/sighting_dataset.py over every TvZ game (16,480 of 16,490;
  its first save crashed on a game over before its first sample, fixed) and the belief refit with them
  (runs/plan_belief/TvZ_T_20261124-021923). On the pros' held-out games they add next to nothing: joint Brier 0.463 /
  0.406 / 0.368 at 4, 6, 8 minutes against 0.464 / 0.405 / 0.374 without, the tech part 0.121 / 0.070 / 0.034 against
  0.123 / 0.071 / 0.035 (most likely what the pros have seen of the enemy's buildings already tells the belief what where they
  looked would). On Gary's games no better, a little worse with the sampler at 8:00: step 4 tech 0.768 / 0.716 / 0.175
  (without 0.751 / 0.678 / 0.177), joint 1.006 / 0.998 / 0.861 (0.997 / 1.016 / 0.861); step 5 tech 0.768 / 0.628 /
  0.252 (0.751 / 0.617 / 0.197), joint 1.006 / 1.077 / 0.915 (0.997 / 1.082 / 0.900); 16 games a round, no spread
  computed. Checked that it isn't a wiring fault: the 14 columns have no NaN and vary at every minute (the model takes
  185 inputs), and the sampler's scans reach the states in the SC games (the main looked at within seconds of 6:00,
  cover 0.6-0.7). plan_belief's "tech seen" (SC 38% at 6:00) and eval/scouting.py's (50%) differ by the denominator
  (every game running against the games where the tech stood). Which belief step 6 logs is left open: the user's.
- **Phase 1 steps 4-5 and the retreat hold, written before their games (2026-11-23; the user's approval of 48 games).**
  Three rounds of 16, each the Zerg suite (gz1dev told style 9, 1, 0, 4 by option `told<N>`, 4 games a style on
  Attitude SE, Fighting Spirit, KnockOut and Odyssey-RE, seed 4004, gg on at 0.1, 30 minutes), so the three pair
  game by game. *Step 4* (SU, gt1dev gt0.51dev, the tech scan on every map): the scouting measure (eval/scouting.py)
  and each Zerg game's plan as played (the pros' rule). Expected: the plan's tech seen by 7:00 given it stood from
  11% (RD285a) to 30% or more, the scan firing at 6:30 on every map; the told plan landed in about half the games.
  *Step 5* (SC, gt1dev+scansample, against step 4's games): the plan's tech seen by 6:00 from step 4's toward the pros'
  56%, by 8:00 toward 72%; scouting scans by 10:00 toward the pros' 2.7 a game; severalfold, so 16 games. *The
  retreat hold* (RH, gt1dev+retreathold, against step 4's games; eval/pipe_table.py): retreats made against the asked
  from 0.22 toward the pros' 0.78 (twice or more), the retreating units 2 s later at least as far from the enemy as
  now (1.9 tiles). Wins are not the measure of any of the three.
- **Phase 1 steps 1-3, at 0 new games (2026-11-23; docs/REFOCUS.md v2.1 §4.3; the user's order: stop after step 3).**
  *Step 1, the plain fixes (gt1 gt0.22, gt1dev gt0.51dev; parity recorded again: play changed in the TvZ games on the
  two 4-start maps, the others only by the version string in their logs, the Zerg mirror byte-identical, so gz1's
  streams did not move and RD285a stays gate 4's baseline).* The enemy's main is known in one shared place for every
  race (`g.enemy_main`, gary/policy/sightings.py EnemyMain: an enemy building within 20 tiles of a start and nearer it
  than any other, or the one start left once the others were found empty; a building overrides a start found empty).
  Before, only the scout under option `watch` set it, so answers.py's tech scan could fire only on maps with one enemy
  start. Its check at 0 games: re-played over RD285a's 96 replays from Gary's own view, the main is known by 6:30 in 96
  of 96, none wrong. `tech_scan` is tagged STOP-GAP with its AGENTS.md entry. Enemy buildings are recorded by tag and
  type, so a morph (a Hatchery into a Lair) is a sighting. train/plan_belief.py: Gary's games labelled by the pros'
  rule (the enemy's build items from the replay's commands; the re-simulator's slots are start slots, not screp's
  player ids, so the player is matched by name); the inputs without the player's own supply and workers, with the
  Lurker egg and the seconds since each type was first seen; tech seen means a Spire, Greater Spire or Den (a Lair
  tells no plan); calibration error (ECE) reported; the `--sightings` categorical mask per matrix and games without
  sighting states left out (no era leak through NaN); folds by replay (a mirror's two views in one fold); Gary's
  comparators fitted on other games (the pros', or Gary's other games). ingest/sighting_dataset.py finds the player by
  its slot (mirror-safe, checked on ZvZ) and lists its failures. tests/test_matchups.py takes the dev builds by
  environment (GARY_TEST_T/Z/P) and passes all 6 matchups with both the playing and the dev builds.
  The belief refitted in full (runs/plan_belief/TvZ_T_20261123-212915), on the pros' held-out modern games (Brier
  model / floor, ECE): the joint plan 0.464 / 0.594 at 4:00, 0.405 / 0.590 at 6:00, 0.374 / 0.582 at 8:00 (model -
  floor -0.131, -0.185, -0.208, every interval clear of zero; ECE 0.048, 0.051, 0.025), better than the first fit
  (-0.096, -0.122, -0.131): the first-seen times, not the player's own build, carry it. On Gary's 112 games of RD285a
  and HS284a, labelled by the pros' rule, the Zerg's plans are spread (hatchery 3-hatch spire 30, pool 3-hatch spire
  25, other 13, pool 2-hatch spire 13, hatchery 2-hatch spire 10, lurker first 9, hydralisks 5: the "one plan in 85 of
  112" was another rule's); the joint is still worse than the pros' floor at 4:00 and 6:00 (1.045 and 0.976 against
  0.921 and 0.924), even at 8:00 (0.931 / 0.930), and Gary's other games' shares (0.839) beat both; the tech part at
  8:00 is better than the floor (0.239 / 0.383) and level with answers.py's read (0.239).
  *Step 2, the counts (eval/scouting.py: one pass a replay, both players' views, the same function for the pros and for
  Gary; 300 modern pro games a matchup, all six; RD285a and HS284a).* A Comsat scan is no unit in the observation (a
  pro game: the Comsat loses 50 energy and the scanned main turns visible, no sweep); its point is the replay's
  command (screp; the re-simulator's unit commands don't carry it). The plan's tech seen by 5, 6, 7, 8 minutes given
  that it stood (Lair apart; n about 300 a cell): TvZ pros 26%, 56%, 67%, 72% (Spire 25/55/64/66%, Den 26/44/39/36%,
  Lair 32/56/65/71%), Gary in RD285a 2%, 1%, 11%, 16%. Other views: ZvT 24-37%, PvT 41-67%, TvP 17-42%, PvZ 17-76%, ZvP
  33-64%, TvT 53-83%, ZvZ 54-76%, PvP 12-45%. By what means it was first seen: the TvZ pros' scans 48%, fighters 27%,
  SCVs 19%; Gary's scans 79% of 19 sights. Protoss by Observers and Probes (PvT 31% and 33%), Zerg by Overlords and
  Zerglings (ZvP 43% and 15%, ZvZ 42% and 44%). The pros' scans in TvZ: 3.47 a game by 10:00, first at a median 6:07
  (in 228 of 300 games), at the Zerg's natural 32%, other bases 27%, main 20%; Gary 1.56, first at 7:09 (53 of 96),
  most of them the Detect rule's and the hunt's (the field 49%, its own bases 31%, the main 11%). The scans' hazard,
  per minute of a Comsat with a scan's energy: the TvZ pros 1.52 before they have seen the plan's tech, 1.37 after;
  TvT 1.34 and 1.36; TvP 1.07 and 1.23; spread over the Comsat's age (TvZ 230, 241, 248, 205, 117 scans at 0-1, 1-2,
  2-3, 3-4, 4+ minutes): the timing hardly depends on what was seen, the condition REFOCUS §6 row 8 writes for a
  sampler of the pros' timings. The first worker at the enemy main (within 20 tiles of its start, nearer it than its
  natural): the TvZ pros in 230 of 300 at a median 2:49, staying 24 s (quartiles 12-42); Gary in 84 of 96 at 2:38,
  24 s (20-28). The pros' SCV saw the plan's tech first in 19% of TvZ games, so their stay is not what sees the tech:
  the scan is. The main known by 6:30: TvZ pros 88% (3 wrong of 300), Gary 100%. Enemy in sight at 3:00-6:00 (any
  enemy unit): TvZ pros 107 s, Gary 101 s.
  answers.py's goals: 989 turret goals asked in RD285a (10.3 a game, in 73 games), 495 (50%) followed by a turret
  placed within 30 s; the model's own turret decisions 1,509; 1,892 turret placements sent (19.7 a game). HS284a: 53
  asked, 42% followed.
  Arm 0 (the card written before computing: the told style's milestones, each key item the style's modern pros on the
  ladder maps make by 8:00 in half their games, at their median time; eval/style_adherence.py --arm0): Gary's median
  error over the pros' own spread around the card, over milestones, 1.4x for style 1 (56 games), 2.1x for style 2
  (32), 2.0x for style 3 (8); worst the early fixed items (style 2: the Factory 0.47 min against the pros' 0.08, the
  turret 0.62 / 0.13; style 3: the Vulture 0.83 / 0.10, the Starport 0.57 / 0.12). Arm 0 leaves a gap: step 8's drills
  and A/B are not ruled out.
  The army's cluster-stealing read (§3.4; RD285a's records, defined before computing: a unit in an army engage sent
  within 30 s by a later army order to a target 12 tiles or more away, by another cluster's order if the two orders'
  unit sets overlap under half): of 65,268 engaged units, 17% re-sent by another cluster's order, 17% by their own
  cluster's; of the 2,318 units that died alone (21% of 11,289 deaths), 8% were held by the army layer. The cluster
  key for one selection (PROGRESS above) stays open.
  Stim and +1 against the attacks (eval/upgrade_timing.py; attacks by eval/attacks.py; an upgrade done at its order
  plus its research time): Stim done at a median 5:45 (Gary, 63 of 96) and 5:43 (150 pros); attacks from 5:00 before it
  3% (pros 11%), within 60 s after it 4% (6%); the first attack from 5:00 a median +149 s after it (+158 s); +1 at
  7:26 (8:25), the first attack +45 s after it (+38 s). Gary does not mistime its attacks against Stim or +1: no
  upgrade-timing criterion.
  *Step 3, the sighting states rebuilt (gary/policy/sightings.py; §4.2's SightingState: seen, confirmed_absent,
  unscouted, per region its last look's frame and cover; 14 features, every race alike).* What a look is came from step
  2: a unit within 8 tiles of a base's center (the first version) caught 18-73% of the pros' sights of standing enemy
  tech and called 9-55% of its looks where the tech was out of sight. A look is now the share of a region (its points
  every 2 tiles within 14 of its center, nearer it than any other base) within sight of the player's units and
  buildings (Brood War's sight radii by type, cliffs ignored) or of a scan, whose point look() is given (in play Gary's
  own, in the data the command's). Checked against what was in sight (a building counted in sight with its center 2.5
  tiles beyond a radius, as any part of it shows): it catches 78-92% of the pros' sights in every view and calls 1-3%
  of its looks wrongly (TvT 13% and TvP 10%, not looked into), Gary's 82% and 2%. The plan's tech is
  confirmed absent only by a look covering half the region or more. ingest/sighting_dataset.py builds them with the
  scans (a Comsat's energy drop matched to the replay's command), checked on 12 games of TvZ, ZvZ and PvT (a few
  seconds each; not built in full, not wired into play). Smoke and parity recorded again.
  Left for the user (REFOCUS §4.3: wait for approval): step 4's 16-game suite read; step 5's scouting, where the counts
  say the pros' scan timing hardly depends on what they have seen (a tagged sampler of their timings, by §6 row 8's
  condition) and the SCV's stay is not what sees the tech (`watch` not indicated); the 16-game retreat hold.
- **gt1dev plays outside TvZ again (2026-11-23, gt0.50dev, the user's call after the remeasure).** Since gt0.46dev
  option calm loaded its model at the start of every game and only TvZ has one, so gt1dev couldn't start a TvT or PvT
  game (gp1dev's PvT rounds against it included). The calm layer now stands aside where it has no model (a note in the
  records; gary/agent/calm.py), its job nobody's there, as before it. Checked: gt1dev against gt1 (TvT) and gp1dev
  against gt1dev (PvT), 6 minutes each, play; parity unchanged (the playing builds), smoke, live and matchups pass.
- **The army's and the calm layer's draws seeded by the game (2026-11-23; #64; docs/REFOCUS.md Phase 0, step 1; every
  build: gt0.21, gz0.15, gp0.16, gt0.49dev, gz0.32dev, gp0.39dev).** Why: the army layer seeded its draws (the commit
  model's dice) from g.seed, which nothing sets, so for a given slot every game drew from the same stream; the calm layer
  used Random(0). Now both from the game's seed (Gary.game_seed, set by build_gary, as the fight layer and the
  executor's placement already were) and the side's slot. A plain bug fix, adopted on its check, between rounds: built
  fresh (eval.match Match, gt1dev against gz1dev, Fighting Spirit), seed 4004 twice gives the same first draws (army
  0.803 and 0.357 for the two sides, calm 0.408), seed 4005 others (0.788, 0.097; calm 0.966), and the slot-1 army
  stream of seed 4005 no longer equals seed 4004's (0.788 against 0.357; the old code gave both the same); every parity
  game's hashes changed (recorded again), smoke, pairs, live and matchups pass. Every baseline from before is replayed
  from here. Found with it, not changed (the user's rule: nothing else in the dev build before the remeasure): gt1dev
  can't start a game outside TvZ, as option calm has a model only for TvZ (eval.match gt1dev against gt1dev: "no trained
  calm model for T in TvT"), so gp1dev's PvT rounds against gt1dev would fail too.
- **What leaves Gary's units alone, first read (2026-11-19; TODO.md c, after calm's fold).** Why: units alone at 5-10
  minutes 0.41 in CL282a (eval/gap_windows.py's per-minute mean; CB280a 0.29, the pros 0.20) and the army's spread 22
  tiles (14). Per fighter sample (re-simulated, 5-10 minutes, CL282a's 16 games against 40 pro games) Gary's fighters
  are alone 0.228, the pros' 0.068. By type: marines 0.087 (pros 0.035), wraiths 0.046 (0.004), vultures 0.038 (0.007),
  medics 0.031 (0.007), tanks 0.015 (0.002); out of home 0.140 (0.032), moving 0.140 (0.051); by age every band, the
  units 90 s or older 0.074 (0.014). By the layer whose order a lone unit last had (the records): the calm layer 0.06
  (marines 0.029, vultures 0.017, wraiths 0.014), the commit layer 0.05 (wraiths 0.011), never ordered 0.05 (marines
  0.019, medics 0.012, wraiths 0.009, vultures 0.009), the role layer 0.02. The calm layer moves units that were alone
  already (above), so its share says more about how many lone units Gary has than about what makes them; a wraith
  alone is a cluster of its own for both layers (army.py AIR_MIN: one Wraith), where the pros' wraiths are almost never
  alone. Open: why Gary has the lone units in the first place (new units never ordered, single flyers sent alone).
  - *Where the lone units come from (2026-11-22; CB280a, before calm, against 40 pro games, 5-12 minutes, re-simulated).*
    Ruled out: the rally itself. A new fighter first stands as far from the biggest bunch as the pros' (a median 33
    tiles, the pros' 18; within 8 tiles 0.19, 0.36), but alone there 0.39 (the pros' 0.12; 0.42 in CL282a, so not the
    calm layer); and the buildings' rally points are spread as the pros' (the new units' first move targets in one
    minute, the farthest two apart a median 2.8 tiles, the pros' 2.6; Gary rallies each building with its own minimap
    click, as the pros must: Brood War selects one building at a time). The difference is how units leave the rally:
    Gary's alone 0.49 of the time, with 1-2 others 0.38, with 3 or more 0.13; the pros' 0.21, 0.33 and 0.46, after
    standing about as long (a median 17 s, 15 s). By the order that moved them off (the records): the commit layer 270
    departures, 93 of them alone; the role layer 85, 63 alone; the reinforce rule 25, 21 alone; the load rule 20, all
    alone. A likely mechanism for the commit layer's share: a cluster spans 5 by 5 army cells (about 40 tiles; as the
    army data clusters), so a unit at the rally belongs to the main army's cluster 20 tiles off, gets its order, and
    walks to the target alone (the late arrivals at attacks, 4x the pros', eval/attacks.py, would be the same thing).
    Checked and wrong: the commit layer's far orders go to compact groups (the farthest unit a median 3.5 tiles from
    the group's middle, the pros' 3.9; over 12 tiles in 2% of orders, the pros' 16%). What differs is their size: the
    hands split a cluster's order into selections, each given the order on its own (motor.py _run_army_order: a control
    group only when all its members get the order, else up to 4 drag boxes of the units on screen), so of the commit
    layer's far orders 22% go to one unit, 28% to 2-3, 29% to 4-7, 20% to 8 or more; the pros' 12%, 17%, 22% and 48%
    (Brood War selects 12 at most). A straggler gets an order of its own and walks alone. A hands change (a selection
    built up to 12 with shift before the one order, as players do) would touch the interface and the live path;
    judged on its own check (the order sizes, departures from the rally together, units alone), not on rounds.
  - *Army orders to fuller selections (the user's call, 2026-11-22; every build: gt0.19, gz0.13, gp0.14, gt0.47dev,
    gz0.30dev, gp0.37dev; parity recorded again).* The hands: before an army order, the order's other units on screen
    are shift+boxed into the selection, up to 12, then the one order (motor.py; the interface's box takes shift, its
    units added to the selection as the game does, the live path's the same); and a control group is used when most of
    its living members (FITS, 0.8) get the order, not only all of them (army orders only: a fight's order, decided unit
    by unit, still takes a key whose members all have it). Two check games: one-unit orders 24% and 20% (one game each,
    too few to read). The check, round HS283a (gt1dev gt0.47dev against gz1dev, 16 games, against CL282a, the same build
    with the old hands), written before it: the commit layer's far orders to one unit from 22% toward the pros' 12%,
    to 8 or more from 20% toward 48%; departures from the rally alone from 49% toward 21%; units alone at 5-10 minutes
    below CL282a's 0.41 (the pros 0.20).
    Results (HS283a against CL282a, 16 paired games): no measurable change in what it was for. The army layer's orders
    to one unit 0.23 (0.24), to 8 or more 0.15 (0.21); departures from the rally alone 0.53 (0.52), with 3 or more 0.12
    (0.14); units alone 0.39 at 5-10 minutes (0.41), [-0.19, +0.02]; standing and orders a fighter a minute the same.
    (The fight gap at 15-30 minutes came out nearer the pros, -0.10 to -0.14 resolved, which this change doesn't
    explain: more games went to 30:00, 8 for 1, so not credited to it.) Why, from a check game with the order log now
    saying how each selection was made (motor.py "via" and "adds"): the shift-adds almost never act (5 of 117 orders),
    as the first box already takes every unit of the order on screen; the commit layer's decisions are about clusters
    of a median 11 units (78% of them 8 or more), each sent in about three orders (72 orders for 23 decisions: 12 to one
    unit, 44 to 2-7, 16 to 8 or more), its units spread over several control groups and screens, each key or box its
    own order. Also: the army layer's orders labelled "army" in the records are the calm layer's too (its intents carry
    no origin); the one-unit share counts both. Kept (it does what a player does and costs nothing measured); what
    would make an order one selection is a key for the cluster (the grouping provider), open.
  - *The order's units off screen too (2026-11-22; every build: gt0.20, gz0.14, gp0.15, gt0.48dev, gz0.31dev, gp0.38dev;
    parity recorded again).* Before the one order, the camera goes to the order's nearest unit off screen, the selection
    kept, and the next look shift+boxes it in, up to 4 such steps and 12 units (motor.py ADDS). A check game: of the
    commit layer's 60 orders, 49 to 8 units or more and 1 to one unit (HS283a's game: 16 of 72 and 12 of 72); the calm
    layer's stay small, by design (its bunches). Round HS284a (gt1dev gt0.48dev against gz1dev, 16 games, against
    CL282a), written before it: the army layer's orders to 8 or more from 0.21 toward the pros' 0.48 and to one unit
    from 0.24 down (the calm layer's small ones still in it); departures from the rally alone from 0.52 toward 0.21;
    units alone at 5-10 below 0.41; late arrivals and spread read for direction.
    Results (HS284a against CL282a, 16 paired games; won 7, lost 5, 4 at time): the orders are the pros' size now. Of
    the commit layer's orders at 5-10 minutes (the order log's origin), 43% to 8 units or more and 6% to one (a check
    game before: 22% and 17%; the pros' far orders 48% and 12%); the calm layer's, by design small, 56% to one unit
    (the pros' short orders 17%: Gary has more lone units for it to move). The army's spread at 5-10 minutes 19.8 tiles
    (21.8; the pros 14.0), nearer, resolved; the fight gap over all windows -0.072 [-0.125, -0.025], nearer, resolved
    (by window unresolved, 20-30 minutes +0.09 to +0.11). But units alone 0.40 (0.41) unchanged, and departures from
    the rally alone 0.64 (0.52): a cluster's order now takes its far units too, so a unit leaving the rally leaves with
    units that weren't standing there, which that measure doesn't count as together; it was a proxy, units alone the
    measure. Kept: the orders are a player's now. What leaves units alone is elsewhere: the calm layer's moves of lone
    units, the units never ordered, the role layer's and the rules' single sends (above).
    The never-ordered ones (the user's call, 2026-11-22; HS284a, re-simulated against the records): 0.056 of fighter
    samples are lone fighters no order ever reached, 87% of them under 30 s old (walking to the rally 49%, just
    arrived 42%; 60% at home, an enemy fighter near 2%): new units on their way, where the pros' new units under 30 s
    are alone 0.039 of their samples. A small excess (about 0.02 of the 0.15 between Gary's 0.215 and the pros' 0.068
    per sample); the rest is in units already ordered, by the calm layer (moving lone units: 56% of its orders to one
    unit) and the commit layer, and in having more small bunches in the first place.
- **The army at home at 15-20 minutes, read (2026-11-19; TODO.md c).** Why: the fight features had Gary's army at home
  0.57 of the time at 15-20 minutes for the pros' 0.43. With CB280a and NF279a (32 games) against the pros' modern TvZ
  games: not the army's size (at 30-50 supply 0.57 home for the pros' 0.45, at 50-80 0.51 for 0.41), nor the bases
  (3 halls 0.57 for 0.42, 4 halls 0.49 for 0.40). Nor new units at the rally: by the fighters' age (re-simulated, per
  fighter sample, Medics out), the ones under 30 s old are at home about as the pros' (0.82, 0.77), while those 90 s or
  older are at home twice as often (0.44, 0.22): the standing army stays home. The commit layer isn't holding it: 37%
  of its decisions at 15-20 are moves or engages, three quarters of those from home going out. Ruled out: "keep"
  leaving reinforcements on the army's commitment path (a cluster takes the commitment of any order whose path passes
  within 2 cells, as the army data does, and keep sends no order): under a kept commitment 67-81% of Gary's fighters
  stand, the pros' 69% at home and 54% out (20 games, the same rule on their commands). Open: where the army goes
  between engages (the commit model's destinations, and what brings it back home).
- **The calm layer, a learned placement out of contact (2026-11-19; the user's call of 2026-11-18: a learned layer for
  the short orders no layer of Gary's gives; not in any build yet).** Why: the standing read below. Built:
  gary/policy/calm.py (a bunch of calm fighters, no seen enemy fighter within 12 tiles, in a snapshot of the role
  model's rows and extras, fight.py rows_at shared), ingest/calm_dataset.py (the pros' unit commands over the next half
  second as keep, other, far: the army data's reach, the commit model's, reclick: a moving unit's point clicked again,
  again: a short point order, with its point), train/roles.py --offset-bins (a drawn offset head over 16 directions and
  6 distances), gary/agent/calm.py (option `calm`: a turn rule of the army layer, drawing each calm fighter's again at
  the model's rates and moving the standing ones to a drawn point, nearby points one click), eval/calm_check.py (the
  measures, against the pros). Checks first (40 pro games, the commands): short orders to standing calm fighters 2.06 a
  fighter a minute (the state count's 2.0), group commands (a median 10 units), half of a new fighter's first orders
  short and half far. The data: 150 modern TvZ games, 89k snapshots, 502k labeled calm fighters; again 2.03 a standing
  fighter a minute, its points a median 6.1 tiles out. The model (runs/calm, 30 epochs on the CPU, 20 s each): again
  recall 0.20, precision 0.13 (2.5% of labels); its rates rank the moments (by fifths of its odds the pros' rate rises
  0.002 to 0.083 a half second) and run 1.3 times high (2.63 a standing fighter a minute for 1.98). Where: a mean head
  put its points a median 2.3 tiles out for the pros' 7.3 (the advisor's warning; the retreats' finding again), the
  drawn head 7.5 tiles, but it knows no more than the bins' shares (log-loss 4.373 against 4.370 over all bins; the
  direction 2.706 against 2.732, uniform 2.773). Nor do the obvious candidates tell the direction, on the pros' own
  orders: the way to the snapshot's other fighters (mean cosine 0.00), to the enemy's side (0.17), to the bunch's
  center (0.19), to the unit's last far order in the minute before (0.05, 64% have one). So the pros' rate of short
  orders is learned, where they go is not: carried out, the layer would match the rate with moves in near-random
  directions. Not played; the choice was the user's (2026-11-19: rebuild per command). What the negative rested on (the advisor's review): the labels are
  per unit while a pro's short order is one command for a median 10 units (every unit's target is the click itself,
  checked on a replay; a group spreads about 2.5 tiles, its click about 10 tiles off), so 12.5k labels are a few
  thousand commands, and the snapshots keep one command in eight (SAMPLE 96 frames, a 12-frame window). The offset
  head learns some of its training games (log-loss 4.18 against the bins' 4.39) and nothing of the held-out ones
  (4.37): too little data, not yet shown to be inputs. And geography, which the inputs lack (the snapshot is relative
  to the bunch; the terrain gives the way to the nearest Command Center and distances only): of 808 commands from
  within 4 tiles of where other games' commands on the same map started, 0.189 of those land within 3 tiles of each
  other, 0.154 with the offset rotated at random: weak. The measure as eval/calm_check.py counts it (a standing calm
  fighter's next order, Medics out): short orders 0.31 a fighter a minute in NF279a, the pros 1.59.
  - *Rebuilt per command (the user's call, 2026-11-19).* The data (ingest/calm_dataset.py v2): the rate snapshots as
    before, and a where snapshot at every short point command mostly for calm fighters (one a second for the same
    units), centered on the commanded units' middle, its target the click from there; the map extras (the way to the
    main's ramp top and to the map's middle) after the role model's. 300 modern TvZ games: 231k snapshots, 45,060
    where commands (the clicks a median 6.1 tiles out), again 1.93 a standing fighter a minute. The model
    (runs/calm/TvZ_T_20261119c, 30 epochs on the CPU): on held-out games, per command as play uses it (its units'
    odds averaged), the where head's log-loss 4.319 against the bins' shares' 4.408 and uniform 4.564 (the direction
    2.669, 2.729, 2.773); a drawn point a median 7.6 tiles from the pros' bin, the shares' 8.3. Better than the
    shares, modestly; it overfits (training 3.78), and 10 epochs give the same (4.316). Play (gary/agent/calm.py):
    one decision a bunch at its units' mean odds, its standing units to a point drawn from their averaged odds from
    their middle, one click. A check game ran it: 32 bunch orders (94 units) in 12 minutes.
    Round CL281a (gt1dev+calm against gz1dev, 16 games, against CB280a), written before it: short orders to standing
    calm fighters a fighter a minute (eval/calm_check.py, 5-10 minutes) from 0.34 to 1-2 (the pros 1.59), severalfold,
    which 16 games show; standing 0.47 lower, toward the pros' 0.28; a new fighter's first rest under CB280a's 12 s.
    Wins not a verdict (a fidelity change; it also moves units out of position at random where the head knows nothing).
    Results (CL281a against CB280a, 16 paired games; eval/calm_check.py at 5-10 minutes, against 40 pro games):
    short orders to standing calm fighters 1.43 a fighter a minute (0.34; the pros 1.58), far 0.86 (1.10; 0.88),
    standing 0.43 (0.47; 0.29), standing time in stretches of 30 s or more 0.46 (0.60; 0.28), a new fighter's first
    rest a median 11 s, 21% over 30 s (12 s, 27%; 8 s, 13%): the rate is the pros' and every standing measure moved
    toward them. The fight features at 5-10 (eval/gap_windows.py, 90% intervals): orders a fighter a minute 5.74
    (4.12; 7.22) and standing 0.47 (0.53; 0.32) nearer, both resolved; but units alone 0.38 (0.29; 0.20) and the
    army's spread 20.1 tiles (16.7; 14.0) further, both resolved, and Hp lost to harass 329 (87; 137) unresolved. The
    window's fight gap +0.076 [-0.040, +0.215], all windows +0.008 [-0.062, +0.095]; won 7, lost 6, 3 at time (8, 8).
    So the layer moves units as often as the pros do, and as its where head knows little, it scatters them: the
    expected cost, now measured. Not folded.
    Why it scatters (the user's call: a better where first; read before building it): not where it sends units. The
    pros' short orders don't head for the army's middle or the biggest bunch either (within 45 degrees 0.28 and 0.30,
    chance 0.25; 60 games), so those inputs wouldn't help. What differs is who gets them: Gary's calm orders in CL281a
    went to a median 2 units, 8.8 tiles from any other fighter and 25 from the army's middle, the pros' to 7 units, 2.2
    and 5 tiles (40 games); 5 s later neither had moved toward the army. The model is calibrated on this (its rate by a
    unit's distance from the biggest bunch: 2.89 a minute predicted for 2.98 within 3 tiles, 1.30 for 1.60 at 16-32
    tiles, held-out games): Gary has more standing outliers, and a short order leaves them out. The pros' outliers get
    far orders, which Gary leaves to the commit model, and since gt0.45dev the commit model isn't asked about bunches
    under 4 supply (the data has none); units alone at 10-15 minutes rose with that fix (0.20 to 0.27, NF279a to CB280a,
    resolved), at 5-10 fell (0.34 to 0.29). Those far orders don't simply join the army: of the pros' far commands to
    calm bunches under 4 supply (762 in 60 games), 44% head within 45 degrees of the army and 13% land within 8 tiles of
    its middle. So the missing piece is a far decision with its own where for the small bunches, which the calm data
    already labels (far, 2.8% of its labels) but without points.
  - *Far orders for the small bunches (the user's call, 2026-11-19).* The far data (ingest/calm_dataset.py --far):
    where snapshots at the pros' far point commands to calm bunches under 4 supply, 300 games, 13,890 commands, the
    clicks a median 37 tiles out; the calm_far model (runs/calm_far, a role network's drawn head over 16 directions
    and the distances gary/policy/calm.py FAR_EDGES, train/roles.py --offset-edges, its epoch chosen by the head's
    held-out log-loss: the 4th, it overfits after). On held-out commands, per command: log-loss 4.318 against the
    shares' 4.655 and uniform 4.852, the direction 2.495 against 2.678 and 2.773: it knows more of where the pros send
    a small bunch than the short head knows of its short orders; a drawn point a median 52 tiles from the pros' bin,
    the shares' 63. Play: the standing units of a calm bunch that no cluster the commit model is asked about holds
    draw the calm model's far at their mean odds, then go in one click to a point drawn from calm_far's averaged odds.
    A check game: 43 short orders, 2 far. Round CL282a (gt1dev+calm against gz1dev, 16 games, against CB280a and
    CL281a), written before it: short orders as CL281a's (about 1.4); units alone at 5-10 minutes back to CB280a's 0.29
    or lower (CL281a 0.38, the pros 0.20) and the spread to 16.7 or lower (20.1, 14.0); standing as CL281a's or lower.
    Results (CL282a against CB280a, 16 paired games): won 7, lost 3, 6 at time (5 even). eval/calm_check.py at 5-10
    minutes: short orders 1.24 a fighter a minute (the pros 1.58), far 1.03 (0.88), standing 0.42 (CB280a 0.47, the
    pros 0.29), standing time in stretches of 30 s or more 0.35 (0.60; 0.28), a new fighter's first rest a median 8 s,
    12% over 30 s: the pros' own (8 s, 13%). The fight features at 5-10: orders a fighter a minute 6.04 (4.12; 7.22) and
    standing 0.45 (0.53; 0.32) nearer, resolved; units alone 0.41 (0.29; 0.20) and the spread 21.8 (16.7; 14.0) further,
    resolved: the far orders didn't bring them back. The fight gap by window -0.08 at 0-5 (resolved) to -0.10 at 15-20,
    all -0.021 [-0.115, +0.100]. Where the alone comes from (re-simulated, each lone fighter's last order in the
    records): units last moved by the calm layer are 0.066 of all fighter samples alone (CB280a's alone 0.171, CL282a's
    0.228), but the layer doesn't make them alone: of its orders in CL281a, 89% of those to one unit and 66% to 2-3
    were to units alone already (5 s later 82%, 64%), where the pros' were 51% and 68%; and 39% of Gary's calm orders
    go to one unit, 17% of the pros'. What it changes is where the lone units stand: moved off the rally a lone new unit
    no longer gathers with the next ones (not shown yet). Folded into gt1dev (gt0.46dev, the user's call of
    2026-11-19) for the standing measures it fixes; what leaves Gary's units alone is the next item.
- **The commit model asked about its data's clusters (2026-11-19; every build: gt0.18, gz0.12, gp0.13, gt0.45dev,
  gz0.29dev, gp0.36dev).** Why: half the commit model's questions at 5-10 minutes (52%, NF279a) were about clusters of
  1-3 units, where the army data has only clusters of 4 supply or more (ingest/army_dataset.py clusters, MIN_SUP), and
  Gary's clustering (army.py _split) took the densest cell by unit count, any size, so a small bunch could take one of
  the three places from a real cluster. Now as the data: the cell with the most supply, every unit within 2 cells, up
  to 3 of 4 supply or more; a smaller bunch isn't asked. The hands' control groups (motor.py) and gz1's join rule
  still see every bunch. An input counted as its data counts it, adopted on its check: a check game (gt1dev against
  gz1dev, Fighting Spirit 4004) asked the Terran's commit model 47 times, every one about 4 units or more; parity
  recorded again, the other tests pass. What becomes of the small bunches is the calm layer's (below) and the
  commit model's once they join a cluster. Baseline round CB280a (gt1dev gt0.45dev against gz1dev, 16 games, gg at
  10%: the first with both), written before it: the commit questions all about 4 supply or more; a new fighter's
  first rest may be longer (a bunch under 4 supply is asked nothing, and nothing else moves it), standing at 5-10
  minutes the same or higher than NF279a's 0.49 (eval/calm_check.py); read for direction only. Result: won 8, lost 8,
  every game ended by a gg (8 each way); standing 0.47 (NF279a 0.49), a new fighter's first rest a median 12 s, 27%
  over 30 s (16 s, 31%): not longer; short orders 0.34 a fighter a minute (0.31). Gap score T by window 0.21 0.34 0.39
  0.35 0.38 0.42. The baseline for the dev build's rounds from here.
- **League games end when a side types gg (2026-11-18, the user's call; issue #62).** Why: the pros leave a lost game;
  Gary's games ran to 30:00 whoever had won (most would-gg games did), so the late windows compared the end of dead
  games with the pros' live ones, and the commit model, learned from pros who leave, has few of the states a finish
  needs. How (eval/match.py `Resign`, the referee's): each side's critic (its matchup and race, read from that side's
  own view every 5 s, the view kept every second) and, at or under 10% win odds for 60 s, the side types gg: the game
  is decided for the other side, the moment in the records (layer "gg"). `eval.league --gg` (0.1 by default; 0 plays
  to the end) and round.json keep it, each game its "gg" side. A side whose critic reads another build's view plays on
  (the critics are trained on the dev builds' 441 macro features; gt1's are 421). The check before it played
  (eval/critic_gg.py, every matchup's critic on its held-out games): at 10% or less for a minute the side won 0-3 of
  the decided games after in each matchup (about 2-3%; at 20%, up to 12%), and most such games went to 30:00
  unfinished; every critic reads the current dev builds (tests/test_value.py). A check game (gt1dev against gz1dev,
  Fighting Spirit 4004): the Zerg typed gg at 11:15 at 3.5%, behind 20 to 33 in army and 27 to 40 in workers.
  Consequences: rounds from now are baselines only for rounds with gg (an older one is replayed, or played with
  `--gg 0`); a critic trained again on resigned games learns that the states it resigned in lose (#62's caution;
  the pros' games are the same); the late windows hold fewer games.
- **The army's positioning and engagements, first read (2026-11-18; TODO.md c).** Why: the adopted order puts the
  upstream decisions (where the army goes, when it engages, finishing games) ahead of further abilities. What was
  checked, with no new games:
  - *The commit layer carries out what it decides.* Its draws are at its odds for the Protoss and the Zerg
    (eval/pipe_table.py); each cluster is asked every 5 s (army.py COMMIT_TICK), the step its data was sampled at
    (ingest/army_dataset.py TICK): no turn gap. Its orders are redirected within 30 s (TF278a: 63% of an engage's
    units, 73% of a move's, half by the model deciding again; eval/commit_pipe.py), but that is the pros' own pattern,
    measured on 2026-10-24 on the same measure (pros 0.79 of their group orders within 30 s, gt1dev 0.70): not a leak.
  - *The Terran's floor:* gt1dev draws engage or move only above 15% (option `floor`, from human game 3's low draws:
    a decoder that bets on results); the Protoss and the Zerg draw at the model's odds. A tenth to a sixth of the
    engages its model asks never happen.
  - *The fight features against the pros (TD275a, TF278a, 16 games each; noisy, read for what both rounds share):*
    at 5-10 minutes the army stands with no order 61-63% of the time (pros 32%), 4.2-4.3 orders a fighter a minute
    (7.2), moving between shots 0.04 (0.11); at 15-20 more at home (0.57-0.58, pros 0.43) and less in the field (0.39,
    0.53). Where the standing comes from (units at a rally with nothing to do, or fighters the roles keep) is the
    next read, from the records.
  - *Finishing games:* the commit model learned from pros who resign, so its data has few of the lopsided states a
    finish needs; in the dev builds the hunt (the stop-gap that finishes) is off. Imitation alone has no answer; the
    options are the user's: the league's games ended at the critic's resignation (pending since 2026-11-12), the hunt
    back in the dev builds, or learning beyond imitation (parked).
  - *The user's calls (2026-11-18):* league games to end at the critic's resignation (issue #62's rule, its own check
    first), and gt1dev tested without the floor. Option `nofloor` (keep, engage and move drawn at the commit model's
    odds, the destination among every cell on its side, as the Protoss's and the Zerg's). Written before its round
    (NF279a: gt1dev+nofloor against gz1dev, 16 games, against TF278a, the same build with the floor): engage and move
    drawn at their odds (drawn/asked 0.83 and 0.70 now, about 1 with it), so a sixth more engages and two fifths more
    moves a game; the fight features read for direction only (16 games can't resolve them); wins not a verdict.
    Results (NF279a: won 3, lost 2, ahead at time 7, behind 4; TF278a 4, 1, 2, 8): drawn at the odds, drawn/asked
    engage 1.00 and move 1.05 (0.84 and 0.69 with the floor), so 30% more engages and twice the moves. The fight
    features, 16 paired games: at 5-10 minutes the army standing with no order 0.49 (0.61 with the floor, pros 0.32;
    the interval clear of zero), orders a fighter a minute 4.8 (4.2, pros 7.2), in the field 0.51 (0.45, pros 0.34:
    further); at 15-20 at home 0.53 (0.58, pros 0.43), orders 3.97 (3.35, pros 4.00). The windows' scores unresolved.
    A fidelity change that moves the army toward the pros on standing and orders: folded into gt1dev (gt0.44dev, the
    user's call of 2026-11-18); the standing that is left (0.49 against the pros' 0.32) is the next read.
  - *Where the standing comes from (NF279a's 16 games against 40 of the pros' modern TvZ games, re-simulated, 5-10
    minutes; scripts in the session, measures as eval/humanlike.py's).* Pooled per fighter sample (the 0.49 above is a
    mean per game window), Gary's fighters stand 0.41 of the samples, the pros' 0.25 (hold position, 0.07 of the pros',
    counted apart). And its length: 57% of Gary's standing time is in stretches of 30 s or more, the pros' 32% (Medics
    left out; eval/calm_check.py. First written here as 26% and 4%: that count pooled the games by unit ID, and IDs
    repeat from game to game, which broke the stretches; corrected 2026-11-19). Of Gary's stretches (counted per game), a third are new units at their rally before their first
    order (a new fighter's first rest a median 16 s, 31% over 30 s; the pros' 8 s and 12%), two fifths units the army
    layer moved that then had no order for 30 s, a tenth marines the load rule sent to a bunker. Not units left out of
    the clusters: 4% of Gary's fighter time is outside the army layer's three clusters, and those stand no more than
    the rest.
    What starts the pros' standing units is the short order out of contact (no enemy fighter within 10 tiles): a
    move or attack-move under 16 tiles given to a standing unit, 2.0 a fighter a minute against Gary's 0.5, most under
    8 tiles (under 4: 0.90 against 0.17; 4-8: 0.65 against 0.11) and most to one unit alone (1.36 against 0.37). The
    army data labels these "keep" (ingest/army_dataset.py MOVED: under 2 cells, Chebyshev, so 8-16 tiles), so the
    commit model never learns them, and Gary carries out "keep" as no order; the role model's where head moves units
    only in a fight (enemy fighters within 8 tiles, ingest/fight_dataset.py). Out of contact, no layer of Gary's
    places a standing unit within a few tiles: that is the standing gap, beside the commit model's odds.
    A second gap, which standing doesn't show (and orders_per_fighter doesn't count: a move re-targeted is the same
    order id): units already moving get 9.2 short orders a minute from the pros against Gary's 1.0, 3.6 of them
    the same destination clicked again (within 2 tiles) and 5.6 a new one 2 tiles or more away (Gary 0.8): the pros
    steer a moving group in hops. Lower priority than the standing; noted.
    And a mismatch with the data: half the commit model's questions at 5-10 minutes (52%) are about clusters of 1-3
    units, where the army data samples only clusters of 4 supply or more (MIN_SUP) and Gary's clustering (army.py
    _split) has no minimum for the ground; a small cluster can also take one of the three places from a real one. Its
    keep is 0.85 there (0.63 at 6+ units): a third of the rally stretches may be the model asked outside its data, an
    input-as-data fix on its own check. What should own the short orders (a learned layer, the hands) is the user's
    call.
- **Retreats that get away (2026-11-17; option `retreatwhere`, and a hands fix in every build).** Why: the pipe
  table's first finding (above): every side retreats a fifth to a half as often as the pros against its model's odds.
  Read from the records and the replays (TD275a, PD275a; 917 and 224 retreats sent): every retreat order goes out, but
  to one point for the group, where the role model's where head moves its units (RoleLearned._act; first misread
  here as the hand rules' reach point, see the correction below), a median 3 tiles from
  the unit, 64-71% under the 4 tiles that label a retreat; 2 s later its units are a median 0.7 tiles farther from
  the nearest enemy fighter and a third are nearer (with a point 4 tiles or more away, 19-23% get 4 tiles clear;
  under 2 tiles, 3%). And 11% of the Terran's in TvZ were clicked on its own Science Vessel, which the unit then
  followed: 3-6% of every side's fight moves landed on a unit.
  - *The hands (a bug, in every build: gt0.17, gz0.11, gp0.12, gt0.42dev, gz0.27dev, gp0.34dev):* the motor's
    move and attack-move clicks take ground that the game's own hit test finds empty too (motor.py `_ground_near`;
    the box it checked against is smaller than a flyer's click box). Parity recorded again for it.
  - *Option `retreatwhere` (dev builds' rounds, not folded):* a retreat goes where the role model moves the units
    (its where head: the pros' moves, 2 s ahead), in place of the reach point. Written before its rounds (TR276a:
    gt1dev+retreatwhere against gz1dev+rates, TvZ; PR276a: gp1dev+rates+retreatwhere against
    gt1dev+retreatwhere, PvT; 16 games each, against TD275a and PD275a, which lack the hands fix: that fix moves at
    most the 11% of TvZ retreats that followed a vessel): retreats made against the asked from 0.18 (TvZ Terran),
    0.43 (PvT Terran), 0.47 (Protoss) toward the pros' 0.78, 1.02, 1.00, severalfold in TvZ; the retreating units
    2 s later a median 2 tiles or more farther from the enemy (0.7 now); the other roles and the modes as they were.
  - *Results (TR276a: the Terran won 3; PR276a: the Protoss lost 7, won 1): not what was written.* Retreats made
    against the asked 0.15 (TvZ Terran, 0.18 before), 0.44 (PvT Terran, 0.43), 0.35 (Protoss, 0.47). The where head's
    point a median 2.7-3.4 tiles away (61-71% under 4): the same point as before (see the correction below). 2 s later: TvZ 0.8 tiles farther from the enemy (0.7), PvT Terran 2.3 (25% 4 tiles
    or more), Protoss 0.4. Dropped. The pros' own retreats (PvT, 4,150 stretches): a median 3 half seconds and 5.5
    tiles, 7.7 at the 75th percentile. The hands fix took the retreats clicked on a Science Vessel from 11% to 4% in
    TvZ, not to none (the spot is chosen, then clicked a moment later; Vultures 10% in PvT): left as is.
  - *Correction (2026-11-18): both rounds tested nothing.* The learned fight layer (roles.py `RoleLearned._act`)
    sends a retreat to where its role model's where head moves the units, not to the reach point
    (`_retreat_point`, the hand rules'), so `retreatwhere` changed nothing, and the first `retreatfar` (TF277a,
    PF277a, on the rules' point) neither: the point a median 3.0, 3.7, 2.9 tiles away, retreats 0.16, 0.42, 0.32. The
    differences between TD275a, TR276a and TF277a are rounds of one build: the retreat ratio moves 0.15-0.18 (TvZ)
    and 0.32-0.47 (Protoss) between them. What sets the point is the where head: 2 s of the pros' average moves.
  - *Option `retreatfar`, as it is now:* the where head's direction, its point pushed out to RETREAT_FAR (6 tiles)
    past the group's edge where it is nearer. Written before its rounds (TF278a: gt1dev+retreatfar against
    gz1dev+rates; PF278a: gp1dev+rates+retreatfar against gt1dev+retreatfar): the point a median 6 tiles or more
    from the unit (3 now); retreats made against the asked toward the pros' 0.78-1.02,
    severalfold in TvZ (0.15-0.18 now); the retreating units 2 s later a median 3 tiles or more farther from the enemy;
    if they get away and are still not labelled retreats, the label's 4 tiles in one stretch is cut by the next turn.
  - *Results (TF278a: the Terran won 4, lost 1, behind at time in 8; PF278a: the Protoss won 2, lost 7; wins as in
    the rounds of the build without it):* the point where written, a median 5.8, 5.8, 5.7 tiles (under 4: 12%, 3%,
    3%); the retreating units 2 s later farther from the nearest enemy fighter by a median 1.9 tiles in TvZ (0.7-0.8
    without it), 3.3 for the Terran in PvT (2.1-2.3), 1.1 for the Protoss (0.4); 4 tiles or more 24%, 43%, 17%
    (8-10%, 24-25%, 6-7%). Retreats seen against the asked: 0.22 (0.15-0.18), 0.49 (0.42-0.44), 0.46 (0.32-0.47),
    for the pros' 0.78, 1.02, 1.00: nearer, not severalfold. What still cuts them: a third of the units end nearer
    the enemy in TvZ and for the Protoss (the enemy follows: zerglings, and zealots and vultures are as fast), and the
    next fight order within 2 s is another retreat in 37% of the Terran's in TvZ (its point moved again) and a
    reposition, close in or fire in 27-40%. The point now covers a pro's retreat; the rest is the turns after it.
    Kept as an option (fidelity: the distance is the pros'), proposed to fold into gt1dev and gp1dev.
  - *Folded (2026-11-18, the user's call):* `retreatfar` into gt1dev (gt0.43dev) and gp1dev, `rates` into gp1dev
    (gp0.35dev) and gz1dev (gz0.28dev). The pipe table's item closes here (TODO.md b); next, the army's positioning,
    engagements and finishing games (TODO.md c).
- **What a model asks against what Gary carried out, one table (`eval/pipe_table.py`, v1, 2026-11-17; TODO.md
  Direction b).** Why: each fault of the week (the trainer's weights in a draw, a decoder's turns, the motor
  unsieging, a selection's spill) sat between a model's odds and what Gary did, and each was found by a check written
  for one mode in one matchup. This is that check for every drawn decision of the fight and commit layers, every
  race, from rounds already played (no games). How: a round's fight moments for one side are built and labelled as
  the pros' were for the role model (ingest/response_dataset.py; train/roles.py's decision labels: the role a unit
  took over the next half second, keep where it held), and the side's models give their odds at each of those
  moments as play computes them (the role model's; with `rates` the weights out; the mode and event models put in for
  tanks and Vultures). Per decision: the odds summed (asked), the share labelled with it (made), and the two by fifths
  of the odds. A pipe that carries out what is asked makes about as many as it asks; under or over severalfold is a
  fault (read for severalfold only, TODO.md f). Mode changes outside the labelled moments (where no fight decision
  is asked) are counted apart; the commit layer is read from the records (odds before a floor, drawn, sent). Macro
  has its own check (eval/macro_pipe.py). Checked first on the known faults, all with the build each round played:

  | known fault | round | the table |
  |---|---|---|
  | tanks sieged at under half the model's odds (gt0.37dev, the turns) | GT268b, 48 games | siege made/asked 0.48; after the fix 0.85 (HT272a), 0.83 (HM273a) |
  | tanks left Siege Mode at 2.4x the odds against a Protoss (gt0.38dev) | PT271a | in the fight 1.4x (0.89% for 0.64%), and 7.5 unsieges a game where no fight decision is asked: together the 1.5% found then |
  | the Zerg's draws with the trainer's weights in | RB274a, RR274a | without `rates` 0.27-0.53 of each role asked (other 0.13); with it 0.85-1.07 (fire 0.63, other 0.31) |
  | the Terran's commit floor (draw above 15%) | every Terran round | engage and move below about 15% never drawn (a tenth to a sixth of the engages asked) |
  | a Vulture selection's spill (gt0.40dev) | HM273a, PM273a | not flagged: mines are under the asked odds even with the spill (0.86, 0.68); who laid them needs the draws logged |

  What it shows on the builds as they are:
  - *The Protoss without `rates` (gp1dev, PM273a and RB274a)*: every role under, 0.13-0.62 (retreat 0.13-0.24, other
    0.16-0.26), keep over (1.24-1.30), as the Zerg's was; with `rates` (RR274a) 0.73-0.99, retreat 0.46, pull back
    1.59. Both builds' commit draws match their odds (0.97-1.10). So `rates` is what makes the Protoss's and the
    Zerg's fight carry out what their models ask, as it did the Terran's; the judge could not show it (storms are
    the cast rule's, Lurkers too few).
  - *The Terran's retreat (every TvZ round: 0.16-0.20, severalfold; PvT 0.39-0.45)*: its model asks a retreat in 1.5%
    of the fight's unit half seconds, 147 a game in HT272a; the fight layer notes 71 units ordered to retreat a game,
    and 24 are seen retreating (a stretch of 4 tiles or more away from the enemy, as the pros' were labelled).
    Reposition (0.43-0.47) and other (0.22-0.26) are under too, stand over (1.32-1.35). Where the rest go (the draw's
    turns, the orders, or orders too short to read as a retreat) needs the draws logged.
  - *Tanks against a Protoss (PM273a, gt0.40dev)*: in the fight sieging and unsieging at 1.2-1.35x the odds; outside
    it 12.8 sieges and 7.9 unsieges a game that no fight decision asked (the army's moves, the motor), as many
    unsieges as in it. TvZ (HM273a): 4.1 and 2.6 outside, 13.1 and 1.8 in it.
  - *Mines*: 0.68-0.86 of the asked; stim, storms and Lurkers are not in it yet (rules, not draws).

  Next: one record for each of the Terran's and the Protoss's fight draws (the unit, its odds, the role drawn, the
  order that went out, or why none), so each fault is read at its stage (drawn, ordered, done) and the "made,
  not asked" by its source; then the retreat. `rates` for gp1dev and gz1dev is proposed to fold on this table.

  The draws logged (2026-11-17, no change of play: parity holds): each Terran and Protoss fight draw goes to the
  game's decisions.npz (`draws_t`, `draws_p`: the unit, the odds drawn from, the turns, the role drawn, the order it
  got that turn), and the table adds a game's count at each stage: asked, drawn at (the draws' odds), drawn,
  ordered, made. Two rounds of 16 games play it, the dev builds with `rates` on every side: TD275a (gt1dev against
  gz1dev+rates, TvZ) and PD275a (gp1dev+rates against gt1dev, PvT). Written before them: the drawn should be within
  a fifth of the asked for every role of every side (the decoder's turns fixed, the weights out); a role far under at
  "ordered" leaks in the fight layer's orders (a fire drawn for a unit already firing gets none, so fire and keep
  are read apart), and the Terran's retreat, if it leaks where it did (a fifth made in TvZ), shows at the stage
  between ordered and made: orders too short to read as a retreat, or cut by the next turn.

  Results (TD275a: the Terran won 4, lost 1, 11 at time; PD275a: the Protoss won 1, lost 4). Per 100 unit half
  seconds, asked > drawn at (the draws' odds) > drawn > ordered (that role's order to the unit the same turn) > made:

  | | TvZ Terran (gt1dev) | PvT Terran (gt1dev) | PvT Protoss (gp1dev+rates) |
  |---|---|---|---|
  | fire | 15.5 > 13.4 > 13.5 > 3.4 > 10.4 | 7.0 > 7.9 > 8.8 > 0.1 > 5.5 | 5.3 > 8.7 > 8.7 > 0.6 > 4.8 |
  | close in | 2.7 > 1.4 > 1.4 > 1.0 > 1.6 | 1.0 > 0.7 > 0.2 > 0.1 > 0.7 | 1.3 > 1.1 > 1.2 > 0.4 > 0.9 |
  | retreat | 1.43 > 0.60 > 0.64 > 0.45 > 0.25 | 0.27 > 0.15 > 0.08 > 0.06 > 0.11 | 0.51 > 0.34 > 0.32 > 0.24 > 0.24 |
  | reposition | 7.9 > 4.7 > 4.6 > 2.4 > 3.5 | 2.7 > 3.2 > 4.5 > 1.9 > 1.7 | 2.6 > 3.5 > 3.6 > 1.8 > 2.0 |
  | stand | 4.5 > 4.8 > 4.8 > 0 > 5.8 | 8.0 > 14.4 > 22.4 > 0 > 4.0 | 2.9 > 4.8 > 4.8 > 0 > 3.0 |

  Read stage by stage:
  - *Asked to drawn at: one decision a turn.* The model's odds are a half second's; a unit's turn comes every 2.0
    half seconds (median 1.8, TvZ), and the decoder (roles.py `_over`) folds the turn's half seconds into one draw:
    keep's odds to the power of the turns, the rest sharing what is left. The TvZ model asks a decision other than
    keep in 59% of half seconds (fire and again, the re-issue, most), about 1.2 a turn, so every decision is drawn at
    half to three quarters of its rate (at the same 54,343 moments, matched draw to labelled moment: retreat 0.49,
    fire 0.63, stand 0.79). The role model's inputs in play were checked on the same moments: its odds in play and
    on the dataset's inputs correlate 0.81 (TvZ) and 0.88 (PvT Protoss), means within 0.03: the inputs explain
    little of it, though not nothing (stand 0.44 in play for 0.31, correlation 0.53, TvZ; only the drawn role's odds
    were logged, which leans play's side up).
  - *The Terran against a Protoss or a Terran draws nothing but its modes.* gt1dev's options draw, refresh, batch,
    together and lone were folded into its fight section, and its "vs" sections for a Protoss and a Terran (pvtroles,
    mirrorroles) keep their own roles settings, {post, mode_dice}: the likeliest role, with the modes drawn
    (`modedice`). So stand, the likeliest after keep, is taken in 22% of its turns for 8% asked, and close in and
    retreat at a third (0.2 for 1.0, 0.08 for 0.27). By design (2026-10-29, `modedice`: the modes drawn because the
    likeliest laid no mines, the rest kept the likeliest); drawing the other roles there was never tried.
  - *Drawn to ordered.* Stand and other have no order in the Terran's and the Protoss's fight layer (roles.py `_act`):
    a unit drawn to stand goes on with what it did. Fire is ordered for a unit not already attacking (a quarter in
    TvZ). A retreat at home gives no order by design, and a Marine near a bunker goes into it.
  - *Ordered to made.* A retreat ordered becomes a retreat seen in about half the cases in TvZ (0.45 to 0.25): its
    move is too short to cover the 4 tiles that label a retreat, or the next turn cuts it.
  - The Protoss with `rates` draws what it is asked (drawn at within a few percent of drawn) and its losses are the
    turns and the orders, as the Terran's.

  The pros' own games as the reference (`--pros 40`: the role models' held-out games, the same odds and labels;
  `eval/pipe_table.py` v2, which also restricts the stages to the draws matched to a labelled moment and leaves out a
  mode drawn again while it waits). It decides what a ratio means:
  - *PvT models (trained on every unit):* the pros make what is asked, 0.84-1.25 on every role. The yardstick holds.
  - *The TvZ model (trained on the units the pro's commands reached, --attended):* over every labelled unit the pros
    make 0.59-1.02 of its odds (retreat 0.78, reposition 0.59), over the units they commanded 0.86-1.07. The model's
    odds are a commanded unit's, so part of the TvZ deficits above is the model's conditioning, not Gary's pipe; the
    "1.2 decisions a turn" is the same conditioning (keep's odds low), so drawing more of them would make Gary act
    more than a pro.

  Ranked by confidence, Gary against the pros' ratio:
  1. *Retreats, every side.* TvZ Terran 0.18 (pros 0.78; 0.18 for 1.03 over the commanded units), PvT Terran 0.43
     (1.02), PvT Protoss 0.47 (1.00). By stage over the matched draws, asked > drawn > ordered > made: TvZ 1.64 > 0.93
     > 0.66 > 0.27, PvT Terran 0.24 > 0.16 > 0.13 > 0.07, PvT Protoss 0.47 > 0.42 > 0.30 > 0.17: the common loss is
     from the order to a retreat seen. Of 917 retreat orders in TvZ, the unit is seen moving away at the order in about
     half (reposition 32%, retreat 10%, pull back 6%), firing or closing in 30%, standing 21% (PvT Protoss: 224, 50%,
     41%, 9%); 42% get another retreat within 2 s in TvZ. The retreat point is one point for the group,
     the where head's (2 s of the pros' average moves: a median 3 tiles; see "Retreats that get away"), and a
     unit still firing may not have taken the order. Next: the orders' fates in the records, then the point.
  2. *The Terran against a Protoss takes the likeliest role* (`modedice`, by design): stand drawn 2.8x its asked in
     its turns, close in and retreat a third; its ratios against the pros' (all about 1): stand 0.50, retreat 0.43,
     reposition 0.61. Drawing the other roles there (option `draw` in its "vs" sections alone) is the test.
  3. *Mines against a Protoss:* 0.67 (pros 0.88), the loss between drawn and made (0.23 > 0.15 > 0.06 a hundred).
  4. Fire and reposition in TvZ (0.67, 0.45 for the pros' 0.79, 0.59), small against the model's conditioning.
  Not a fault: stand in TvZ and for the Protoss is made at or above its asked rate with no order, as the pros'.

  Not changed, for the user: whether to chase 1-3 now or move to the army's positioning (TODO c); `rates` for gp1dev
  and gz1dev (the Protoss with it draws within a few percent of its odds, PD275a).
- **`rates` for the Protoss and the Zerg dev builds (started 2026-11-17).** Why: the Terran's fight draws were taken
  at the trainer's class-weighted odds, which made its rare decisions several times too likely (its tanks flipping in
  and out of Siege Mode); option `rates` takes the weights out (RoleModel.rates) and is in gt1dev since gt0.37dev.
  gp1dev and gz1dev draw every fight decision from their role models the same way, so the same bias is expected there
  (TODO.md Direction 3). One PvZ pairing measures both: RB274a (gp1dev against gz1dev, a fresh baseline on SJ254a's
  seeds: shared code changed since) and RR274a (both with `rates`), 16 games each. Judged on the judge's events per
  situation: the Protoss's storms (SJ254a: 4.6% of Templar-moments for a pro's 7.1%), the Zerg's Lurker burrow and
  unburrow (DZ247a: 2.2% for 3.5%, 1.5% for 4.8%). Written before: the class weights favour rare decisions, so with
  them out storms, burrows and unburrows are expected to fall, further below the pros' (the Terran's mines fell from
  5.5% to 1.3% with `rates`) while the common decisions come nearer. If they do fall, the fix is the one the mines got
  (an event model on the judge's inputs), not dropping `rates`. 16 games show severalfold moves only.
  **Results (RB274a, RR274a: the Protoss won 9 and lost none in both, 7 at time):** storms in 5.0% of the Templar's
  fight moments, 5.2% with `rates` (a pro's 7.4%, 7.3%; the ranking 0.74, 0.75): no change, as there should be none,
  since gp1dev's storms are its cast rule's (gary/policy/cast.py), not a role model's draw. The Lurkers: in 2 and 3
  of the 16 games only (gz1dev makes few against a Protoss): burrows 2.2% and 1.7% for a pro's 1.5%, unburrows 0.0%
  and 0.7% for 3.4% and 3.3%; too few games to read. So the judge doesn't measure what `rates` changes in these
  builds: their common decisions (fire, close in, retreat), each a share of the draws. It was on in both: the Zerg's
  drawn roles kept 60.8% of the time in RB274a and 82.9% in RR274a (every other decision half or less), and the
  Protoss's fight orders fell from 233 a game to 146. Not folded; it goes into the
  table of every drawn decision against the pros' rates (TODO.md Direction b), which measures it directly.
- **gt0.40dev: `minemodel` folded into the Terran dev build (2026-11-17, the user's call).** On the results below
  (the mine rate at the pros' in both matchups, the line nearer, the ranking's moves within what 16 games show).
  Smoke, pairs, matchups and live tests pass; parity plays gt1, unchanged.
- **The TvZ fight gap at 15-20 minutes, by feature (2026-11-17).** Why: gt0.37dev's 96 paired games put its fight
  gap to the pros further at 15-20 minutes (+0.063 [+0.019, +0.111]) and nearer at 20-25 (-0.060), no different over
  the game; TODO.md asked which features. `eval/gap_windows.py --features 15` (new: a window's score split into its
  features, each with its bootstrap interval over the same resampled games, and which way the means moved), TM256a+b+c
  (gt0.36dev) against GT268a+b (gt0.37dev), the 25 fight features. Three carry it: the army near the enemy
  (`army_enemy` +0.59: 7% of the time for 5% before and a pro's 4%, a narrow spread, so small moves score large),
  the answer to a harass (`harass_response_s` +0.47: 7.9 s for 12.5 before, a pro's 14.6) and the HP lost to it
  (`harass_hp_lost` +0.39: 124 for 262, a pro's 332); then `fight_reached` +0.20 (0.42 for 0.37, a pro's 0.34).
  Two of the three are raids answered faster, and less HP lost to them, than a pro's: the score counts a difference
  either way, and gz1's raids are not a pro's, so this says Gary's raids differ, not that it defends better. One reading, not checked: gt0.37dev's army stands nearer the fights at 15-20 minutes, and
  the later window gives it back. Nothing to fix from it; the measure keeps being
  read per window in the promotion check.
- **Mines by an event model on the judge's inputs (option `minemodel`, started 2026-11-17).** Why: the judge (TODO.md
  Direction 3, item b) finds gt0.39dev's Vultures laying a mine in 2.6% of their fight moments against a Protoss where
  a pro in the same situations would in 7.3% (PT272a, 13 games), short by about half in every bin of the judge's
  odds, while its ranking of those moments is near the pros' (0.72 for 0.78): the rate, not the place. Against a
  Zerg the place is off too (GT268b: 4.6% for 6.5%, ranking 0.57 for 0.72, 72% of the moments surely not a pro's).
  Ruled out first, from PT272a's records: every mine the fight layer decided was sent (117 decisions, 117 orders);
  a Vulture's three uses don't bind (most got one or two orders before dying); the orders lay mines (re-simulated,
  one game's 37 orders laid 46, an order to a selection of Vultures one each; the one clicked on a Gateway laid
  none). So the low rate is in the draw: the role model's odds of a mine, one of fourteen decisions, read from the
  unit's own state. The tanks' siege had the same trouble and was fixed by a model of the pros' transitions on the
  judge's inputs (gt0.37dev); this is the same for an event. `train.modes --state mine` (gary/policy/modes.py
  EVENTS, ModeModel's `act`): the odds the pro gives a Vulture a mine command in the next half second, on the
  judge's situation, the unit's recent past and the seconds since its last mine (the judge's labels with a half
  second for its 3 s, eval/judge.py event_labels). Held out a fifth of the games: PvT AUC 0.799 (494 games), TvZ
  0.724 (195), TvT 0.835 (444); its odds by fifths follow the pros' (PvT 0.34% to 8.3% for 0.23% to 9.2%). The
  judge's other command input, the seconds since the unit's last command of any kind, is left out (AUC 0.830 with
  it): it measures the hands, Gary's are far from the pros' on it (2.4 sd in TvT), and in play it would tie the mine
  to Gary's click pace. In play (roles.py `_event_odds`) a Vulture's mine is drawn at the model's odds over the time
  since its last draw, none when it has no mine left or no Spider Mines, the seconds since its last mine from the
  fight layer's own orders. Written before the rounds: a fidelity change judged on the judge in 16 games a matchup,
  the Vulture-moments with a mine against Protoss from 2.6% toward the pros' 7.3% in Gary's situations, the ranking
  kept at 0.70 or more; against a Zerg the ranking from 0.57 toward 0.72. Severalfold on the rate, so 16 games show it;
  wins are not the verdict. Baselines PT272a and HT272a (gt0.39dev, the code they ran unchanged for it).
  **Results (PM273a against gp1dev, HM273a against gz1, 16 games each):**

  | Vulture fight moments with a mine | gt0.39dev | minemodel | a pro in Gary's situations |
  |---|---|---|---|
  | PvT: Gary's share (PT272a, PM273a) | 2.6% | 6.1% | 7.3%, 8.2% |
  | PvT: the judge's ranking (the pros' 0.78) | 0.72 | 0.67 | |
  | PvT: off the pros' line over the judge's bins | 3.9% | 2.1% | |
  | TvZ: Gary's share (HT272a, HM273a) | 5.5% | 6.7% | 7.4%, 5.9% |
  | TvZ: the judge's ranking (the pros' 0.72) | 0.55 | 0.67 | |
  | TvZ: off the pros' line | 6.7% | 4.5% | |

  Of the mine commands the judge counts, a third to a half went to Vultures the model hadn't decided for: the
  order goes to the hands' whole selection (one kept with up to two more, or a box), and each Vulture in it lays one
  (PT272a 117 decisions to 199 Vultures, 41%; PM273a 386 to 607, 36%; HT272a 128 to 238, 46%; HM273a 231 to 453,
  49%). So the shares above are the model's and that spill together, before and after; the decisions themselves rose
  3.3 times against a Protoss and 1.8 times against a Zerg. The pros' data counts their selections' spill as well (a
  command to several Vultures is a command to each), so the event model's odds hold theirs: narrowing Gary's order
  to the one Vulture is a change of play to measure, not done. A bug that came with it, fixed in gt0.41dev: only the
  decided Vulture's mine was booked, so a Vulture that had just laid one with the selection read 60 s since its last
  to the event model and kept its three uses (some got four or five orders); every Vulture the order went to is
  booked now (one 16-minute check game: none past three). The rate came to the pros' and the line nearer in both; the ranking up against a Zerg, down against a Protoss,
  under the 0.70 written. Why, checked: part of it is the input the mine model leaves out. A pro lays a mine 0.8 s
  (median) after the last command to that Vulture: the mine is the end of a selection and a move. Gary's come 6.0 s
  after, so the judge marks them down on that input whatever the situation (Gary's Vultures are commanded every 8 s,
  a pro's every 2.3 s). With that input set to the pros' median, the judge ranks gt0.39dev's mines 0.735 and
  minemodel's 0.698: the rest of the drop, about 0.04, is real, the more mines laid at the model's odds landing
  where the judge and the model disagree (the mine model ranks Gary's mines 0.697 before and 0.709 with it; both
  rank the pros' held-out games alike, 0.78). A caveat on all of it: the judge's ranking moves about 0.06 between 16-game rounds of one build (a siege ranking of 0.76 in 16 games was 0.64 to 0.70 over 96), so of these 16-game rounds only the rate's move, two- to threefold, is read with confidence; the ranking's are within that. Results, not the verdict: the Terran won 5 and lost 2 against the
  Protoss (7 and 2 before), 3 and 2 against the Zerg (5 and 2). Left: the Vultures' hands (a mine at the end of a
  move, as the pros lay them) and the situations Gary's Vultures are in that the pros' aren't (25% against a
  Protoss, 66% against a Zerg: by its own buildings and fighters).
- **gt0.39dev: what unsieged the tanks against a Protoss besides the mode model, fixed (2026-11-16).** Each judged
  leave of Siege Mode matched by the tank's tag to the last "O (tank mode)" order that held it (by time alone the
  attribution swapped the fight layer's and the motor's: an unsiege shows 3.5 s after its key). PT271a: of the 1.51%
  a half second, the army's moves' "unsiege to move" 0.99% and the fight layer (the mode model) 0.52% (its odds 0.62%);
  in 93 of the army's 128 the tank was in a fight moment when the key went, 12 to 25 tiles from the nearest enemy
  fighter (83 of them): staysieged held a tank only with a seen enemy fighter within 12 tiles, where a fight moment,
  the judge's and the mode model's data's, holds every own unit within 24 tiles of the enemies engaged. Against a Zerg
  (HT270a) none of the army's 10 was in one (its excess the fight layer's own orders). The fix: staysieged asks the
  fight layer whether the tank is in the snapshot its model would be asked about now (fight.py members, play's radius
  and cap); one in it holds the selection's sieged tanks (the key goes to the whole selection). Written before:
  the army's keys in a fight moment 93 to about 0, the leaves 1.51% to about 0.8% (the keys before the fight reached
  the tank stay). PT272a (16 games, PT271a's seeds): 9 keys, leaves 0.89% (the fight layer's 0.68%, a pro's 0.45%),
  sieged 39.1% of their fight moments (29.6%, a pro's 52%); HT272a against gz1: leaves 0.42% (0.61%, a pro's 0.44%),
  sieged 51.9% (45.5%); tanks out of the fight held with the rest 13 of 437 (PvT), 0 of 49 (TvZ). The mode model's own
  leave odds on the new moments 0.63% (PvT) and 0.35% (TvZ): what is left over them against a Protoss is the army's
  keys before the fight reached the tank (0.21%), and the model asks more on Gary's moments than a pro leaves (0.63% for
  0.45%). Of the 9 army keys left in a fight moment, 6 came within 0.5 s before it began (snapshots of 10-13 units, not
  the 64-unit cap). Results, 16 games: the Terran won 7 and lost 2 against the Protoss (7 and 0), 2 and 4 games ahead at
  time (3 and 6 the Protoss's); against gz1 won 5, lost 2 (5, 2): no verdict at 16 games. Adopted on its own check (a
  test made to match its model's domain); smoke, pairs, matchups and live tests pass, parity held (it plays gt1).
- **gt0.38dev: Gary sieged at under half the rate its siege model asked for; a decoder's bug, fixed (2026-11-13).**
  gt0.37dev's tanks entered Siege Mode in 1.0% of their fight half seconds for a pro's 2.2%. Not the model: read on
  Gary's own unsieged tank-moments (GT268b) it asks for 2.4%, in every fifth of its odds about twice what Gary did
  (6.9% for 2.5% in the top fifth). Not the hands: in a game with counters 24 of 26 sieges drawn were ordered and 22
  of 23 ordered ended sieged, in 1.6 s. The time: a tank's turns in a fight come every 1.2 s (the median; within
  half a second in 13%), and the mode model's odds are a half second's. `rates` scales a draw over the time since
  the unit's last by keep's odds, which for a tank is about half the time's worth, and not at all past 2 s, where
  half of a tank's fight time lies (2 to 5 s between turns a fifth of it, over 5 s a third). Fixed in roles.py: a
  mode model's odds h over n half seconds since the unit's last draw are 1 - (1 - h)^n (`_turns`), up to 5 s
  (HAZARD_MAX; the roles' own draws as before, to 2 s). Written before each 16-game round against gz1 (seeds
  4010-4011): about 2% with the scaling alone (missed: 1.24%), over 1.5% with the 5 s (held):

  | TvZ, the Terran's tanks | gt0.37dev (GT268b, 48 games) | the scaling (HT269a) | and to 5 s (HT270a) | a pro |
  |---|---|---|---|---|
  | an unsieged tank sieges, a half second | 1.02% | 1.24% | 1.88% | 2.16% |
  | the mode model's odds on those moments | 2.40% | 2.08% | 2.14% | |
  | a sieged tank leaves Siege Mode | 0.38% | 0.46% | 0.61% | 0.44% |
  | the mode model's odds on those moments | 0.34% | 0.35% | 0.38% | |
  | tanks sieged, of their fight moments (a pro in the same) | 32% (55%) | 37% (52%) | 45.5% (51%) | |
  | the judge's ranking of its tank-moments | 0.64 | 0.68 | 0.64 | 0.72 |
  | the paired score against GT268b's same games | | -0.016 [-0.125, +0.109] | +0.031 [-0.094, +0.156] | |

  Adopted as a bug fix on its check (the rate Gary carries out against the model's). What is left: its tanks leave
  Siege Mode more than the model asks (0.61% for 0.38%: the other causes of an unsiege, the army's moves first), are
  sieged where the judge finds a pro's almost never is (34% of the moments it gives under 20%, a pro's 3%: there
  the leave model asks for it 0.69% of half seconds, and Gary's leave in 0.24%), and the ranking has not moved.
  Checked after, in one game with every fight turn logged: with the fix no tank-moment of a fight is more than 2.5 s
  from a fight turn that read a tank (51% within 0.3 s, 43% within 1 s), so the long gaps counted before were a tank
  between fights, not the fight layer missing one; the hands are on the fight's own orders meanwhile (36% of their
  time after 10:00, the fight waiting on a build or an army order 33 s a game). The unsieges beyond the model's are
  about 1.5 a game against a Zerg.
  **Against a Protoss (PT271a, gp1dev against gt0.38dev, 16 games on MM266a's seeds).** Written before: sieges over
  1.8% a half second and tanks sieged over 40%. Missed, and why is plain: Gary now carries out what the model asks
  (1.58% for its 1.56%, in every fifth of its odds), but the model asks less on Gary's moments than a pro does on
  theirs (2.35%), and Gary's tanks leave Siege Mode at 2.4 times the model's odds (1.51% for 0.62%; MM266a 1.04%; a
  pro 0.45%), 12 leaves a game where the model would make 5. Sieged 29.6% of their fight moments (a pro 49.5%),
  ranking 0.665 (MM266a 0.675, the pros' 0.767); the paired score against MM266a +0.016 [-0.094, +0.125]. The lever
  against a Protoss is what unsieges the tanks besides the model. Mines: within 3 s in 1.3% of Vulture-moments for a
  pro's 6.5%, in the right situations (ranking 0.73 for the pros' 0.78): too few, not misplaced.
- **gt0.37dev: the three options folded into the Terran dev build (2026-11-13, the user's call).** `rates`,
  `staysieged` and `modemodel` on in gt1dev; the parity hashes recorded again (its fights changed). Written before
  its pairing: 96 games against gz1 on TM256a+b+c's seeds (gt0.36dev, whose play is unchanged since: its parity
  hashes held), where the pairing resolves about +-0.056 and detects 0.085: kept unless it loses more than that, and
  reviewed from the records if it does. **Kept (GT268a+b, 96 paired games):** the paired score +0.000 [-0.068,
  +0.068] (the pairing's own spread resolved +-0.069, wider than written); won 15, lost 18, 63 at time (gt0.36dev 10,
  19, 67). The fight gap to the pros over all windows -0.016 [-0.048, +0.022]: further at 15-20 minutes (+0.063
  [+0.019, +0.111]), nearer at 20-25 (-0.060 [-0.091, +0.002]), no different elsewhere. The judge and the hazard
  over the 96 against gt0.36dev's:

  | TvZ, the Terran, 96 games | gt0.36dev (TM256a, b, c) | gt0.37dev (GT268a, b) | a pro |
  |---|---|---|---|
  | a sieged tank leaves Siege Mode, a half second | 2.9% (TM256a) | 0.54%, 0.38% | 0.44% |
  | an unsieged tank sieges | 8.0% (TM256a) | 0.79%, 1.02% | 2.16% |
  | tanks sieged, of their fight moments (a pro in the same) | 61%, 52%, 58% (54%, 61%, 54%) | 27%, 32% (53%, 55%) | |
  | the judge's ranking of its tank-moments | 0.64, 0.63, 0.63 | 0.70, 0.64 | 0.72 |
  | a mine within 3 s, of its Vulture-moments (a pro) | 9.6%, 8.7% (6.3%, 6.1%) | 3.0%, 4.6% (6.2%, 6.5%) | |
  | the judge's ranking of its Vulture-moments | 0.62, 0.63 | 0.50, 0.57 | 0.72 |
  | stimmed, of its Marine-moments (a pro) | 9.0%, 8.2%, 8.7% (12.8%, 12.7%, 13.5%) | 8.2%, 8.1% (12.8%, 13.0%) | |

  The flipping is gone at no cost in games: a sieged tank leaves the mode as rarely as a pro's. Two things are worse
  and are the next work. The tanks are sieged in 31% of their fight moments for a pro's 54% (22 to 27 points under,
  where gt0.36dev was within 10 either way), and enter the mode at under half a pro's rate: the 16-game ranking of
  0.76 did not hold over 96 (0.70 and 0.64). And mines fell from over a pro's rate to half of it, laid in no better
  situations than chance in the first round (0.50). The stims did not move.
- **Gary's tanks flipped in and out of Siege Mode seven times as often as a pro's: the causes, two options, not
  folded in yet (2026-11-13, options `rates` and `staysieged`; eval/mode_hazard.py).** The judge's share of moments
  hid it: a tank sieged half the time can be a tank that stays sieged, or one that flips every 8 s. Measured per
  half second of a fight (the same unit's next moment; eval/mode_hazard.py):

  | per half second of a fight | the pros, PvT | gt0.36dev, PvT (PT258a) | the pros, TvZ | gt0.36dev, TvZ (TM256a) |
  |---|---|---|---|---|
  | a sieged tank leaves Siege Mode | 0.45% | 3.30% | 0.44% | 2.9% |
  | an unsieged tank sieges | 2.35% | 4.63% | 2.16% | 8.0% |
  | a siege lasts, the median (the records; the pros' commands) | 28 s | 8 s | 24 s | 11 s |
  | tank-sieges ended a game | 31 | 107 | 5 | 46 |

  Three causes, from the records, the models' odds and one game with counters on the role layer. (1) **The dice
  drew at the trainer's weighted odds.** train/roles.py weights the rare decisions up in its loss (1 / sqrt(share):
  unsiege 9 to 11 times fire, keep a third to a half), which is right for naming the likeliest and wrong for a
  draw: on the pros' held-out PvT moments the model's odds of siege averaged 16.2% a half second where the pros
  siege in 2.1% (3.5% with the weights taken out), of unsiege 4.5% for 0.55% (0.37%), of a mine 5.3% for 2.1%
  (1.4%). Every race's drawn decisions are drawn so (the Terran's and the Protoss's draw and mode dice, the Zerg's
  roles). Option `rates`: the draws at the odds with the weights out (RoleModel.rates; the weights kept in a
  model's config by the trainer, worked out again for the nine deployed models with `python -m train.roles
  --weights-of`, their networks unchanged). (2) **The army's moves took tanks out of Siege Mode in the middle of a
  fight**, 30 times a game against a Protoss with the tank in a fight moment: the motor unsieges a selection before
  any move. Option `staysieged`: not while a seen enemy fighter is within 12 tiles of one of them (the role data's
  sight: there, leaving the mode is the role model's decision); with none, as before. (3) **Drawn modes that were
  never ordered**, hidden by the inflated odds: the role layer's turns came every 18 frames on average, not 12, and
  a third of the sieges drawn lost their turn to a reposition order and were dropped. With `rates`, a unit's draw
  is over the time since its last (keep's odds to the power of the half seconds passed) and a mode drawn stays the
  unit's decision for 3 s until it is ordered. The TvZ model is a fourth: it is trained on attended units only (a
  pro's sieged tank is attended in 23% of its fight moments), so its rates are a pro's given the pro is on the unit;
  `python -m train.roles --unattended-keep` labels the units no command reached keep instead (not trained yet).
  Written before the rounds: the churn severalfold lower, the judge's line steeper; mines expected lower. 16 games a
  round on the baselines' seeds, gp1dev against gt1dev with the options in PvT, against gz1 in TvZ:

  | PvT, the Terran | gt0.36dev (PT258a) | rates (RA261a) | rates, staysieged (RS262a) | and the draws' execution (RD264a) | a pro |
  |---|---|---|---|---|---|
  | a sieged tank leaves Siege Mode, a half second | 3.30% | 1.67% | 0.90% | 1.06% | 0.45% |
  | an unsieged tank sieges | 4.63% | 0.89% | 0.81% | 1.28% | 2.35% |
  | siege orders a game | 58 | 17 | 16 | 18 | 26 commands |
  | tanks sieged, of their fight moments (a pro in the same) | 47.0% (54.5%) | 21.7% (51.6%) | 23.3% (55.3%) | 28.9% (51.3%) | |
  | the judge's ranking of its tank-moments | 0.62 | 0.60 | 0.68 | 0.68 | 0.77 |
  | a mine within 3 s, of its Vulture-moments (a pro) | 4.0% (7.2%) | 0.5% (5.0%) | | 1.3% (6.5%) | |
  | tanks lost a game | 22.5 | 24.2 | 23.6 | 21.9 | |

  | TvZ, the Terran | gt0.36dev (TM256a) | rates, staysieged (RT263a) | and the draws' execution (RD265a) | a pro |
  |---|---|---|---|---|
  | a sieged tank leaves Siege Mode, a half second | 2.9% | 0.56% | 1.24% | 0.44% |
  | an unsieged tank sieges | 8.0% | 1.86% | 2.30% | 2.16% |
  | tanks sieged, of their fight moments (a pro in the same) | 61.3% (54.3%) | 41.7% (56.4%) | 42.2% (49.3%) | |
  | sieged where the judge says under 10%, and over 90% | 32%, 72% | 2%, 66% | 14%, 78% | 12%, 91% |
  | the judge's ranking | 0.64 | 0.645 | 0.62 | 0.72 |
  | a mine within 3 s, of its Vulture-moments (a pro) | 9.6% (6.3%) | 3.7% (7.0%) | 5.5% (10.3%) | |

  The flipping is gone in both matchups (a siege lasts 16 to 29 s in the records, 24 to 54 s within a fight), no
  more tanks are lost for staying sieged, and against a Protoss the tanks siege in the right situations more
  (ranking 0.62 to 0.68). But the tanks are sieged less than a pro's now, and mines fell to a fifth and a half of
  a pro's: the weighted odds were making up for something else. What, by the judge's odds of the situation
  (eval/mode_hazard.py, an unsieged tank sieging in the next half second): the pros' line is steep, 0.6%, 1.9%,
  2.8%, 3.9% and 6.2% against a Protoss from the fifth of situations the judge finds least likely to the likeliest
  (0.3% to 9.8% against a Zerg), and Gary's is flat: 0.9%, 1.1%, 1.3%, 1.4% and 2.3% (RD264a; 1.4% to 3.9% against
  a Zerg). The role model's own rate on Gary's unsieged tank-moments is 1.9% a half second, and 1.28% is carried
  out. It ranks the pros' sieges at 0.83 on its held-out games, but the half second of a siege is noisy (of its top
  2.2% of moments a quarter are the pros' sieges), and Gary's unsieged tanks stand where a pro's would be sieged
  already, moments the pros' data shows only as the exceptions. A calibrated draw from it comes late: about 26 s to a
  siege where a pro takes 8. The same for mines (its rate on Gary's Vulture-moments 0.4% a half second, the pros'
  2.0% on theirs: Gary's Vultures aren't where the pros lay mines) and the stim model (above). Other measures, 16
  paired games: the fight gap to the pros over all windows nearer against a Protoss (0.465 to 0.346, -0.119 [-0.222,
  -0.001]) and no different against a Zerg (+0.049 [-0.007, +0.086]); the paired score -0.125 [-0.250, +0.000] and
  +0.094 [-0.078, +0.266]. Not folded into a build: a decoder's bug and a hands' rule, to be adopted with what
  restores the sieges, a model of each mode's entry and exit by situation that reads what the judge reads (the
  enemy near 2 and 5 s ago, the seconds in the fight), drawn the same way. The Protoss's and the Zerg's draws with
  `rates` are not judged yet (their decisions' rates against the pros').
- **The stim rule drawn at the model's odds: the rate nearer, the timing less sharp, not adopted (2026-11-12, option
  `stimdice`).** Each Marine and Firebat in a fight drawn at the stim model's odds (P(a stim within a second) as a
  rate over the time since its last draw, the units of a bunch with one number), in place of the threshold and the
  group around what it picked. Written before: nearer a pro's rate, ranked as well. 16 games in each matchup on the
  seeds of the rounds it is compared with (SD259a against gz1, SP260a gp1dev against it), the stim judge:

  | a stim within 3 s, of its Marine-moments | threshold | dice | a pro in the dice's situations | the judge's ranking, threshold then dice |
  |---|---|---|---|---|
  | against a Zerg (11 games with stims) | 9.0% (a pro 12.8%) | 9.7% | 11.3% (-1.6% [-3.9%, +0.5%]) | 0.70, 0.61 (the pros' 0.77) |
  | against a Protoss (3 games) | 1.9% (a pro 10.5%) | 2.2% | 6.0% (-3.8% [-4.3%, -0.3%]) | 0.68, 0.75 (the pros' 0.67) |

  Against a Zerg the rate's interval holds zero now, but the line is flatter: where the judge says 60-70% it stims in
  28% of the moments (the pros 58%, the threshold 60%), where it says under 10% in 7% (5%, 4%). Against a Protoss
  the rate hardly moved: the model's odds are low in Gary's fights there, on three games. Why the dice is flatter,
  checked on the pros' held-out samples: the stim model's own odds are calibrated (6.5% for the pros' 6.5% against a
  Zerg) and rank a unit's stims at 0.76; a group's odds (its frame's maximum, upper quartile or mean) rank them no
  better (0.74 to 0.76), so deciding per bunch is not what is missing. The judge and the stim model both rank the
  pros' stims at about 0.77 and disagree on Gary's moments: a draw from the stim model's odds is ranked 0.61 by the
  judge. The threshold kept only the moments both agree on. The lever is the stim model's inputs (what the judge
  reads and it doesn't: the enemy near 2 and 5 s ago, the seconds in the fight, the seconds since its last
  command), not its decoder. The option stays, off.
- **The Zerg's fight orders reach its units (2026-11-12, gz0.10, gz0.26dev).** Half of what gz1dev's fight roles
  decided was dropped after three tries to select the units (65 a game in DZ247a, live too): zerg_roles.py clicked
  a unit where it was seen (a Zergling had moved on) and took a selection only when it was exactly the units (a box
  or a click in a pack takes a neighbor). Now a lone unit is clicked where the game's hit test finds it (motor.py
  hit_point, the Terran's, shared), a group taken with a box where its units will be (hi.aim), and the order given
  when the selection holds the units or most of them, a like unit beside a wanted one counting as it. On the
  seed-4004 maps (8 games each): orders carried out 1 to 51 a game before, the median 26; 1 to 276 with it, the
  median 76; dropped 45 and 57 (the first try, aim and box alone, 96: a lone click took the neighbor in front).
  What still drops (28 a game): a lone click that takes another unit, not a like one beside it (an enemy in
  contact, or a unit of another kind). The drop record now says what was selected instead. A plain fix of the
  hands, adopted on the records (AGENTS.md).
- **The judge: would a pro's tank be sieged here, and is Gary's (2026-11-12, `eval/judge.py`).** The live games' lesson
  was that rounds and the gap score never showed gt1dev's tanks don't siege against a Zerg (its TvZ role model has no
  siege role: the pros' sieges are its "other", carried out as nothing; 0 sieges in 64 headless games), and a count a
  game is no measure either (how often to siege depends on the enemy, and Gary's enemies aren't the pros'). So a judge
  per situation: boosted trees on the pros' fight moments (the response datasets), a tank's situation with every own
  unit's mode hidden (the enemy near it by distance and kind, buildings, its own fighters and tanks near, HP, the
  ground, the minute; never its type, order, cooldown or motion), and the unit's own recent past (the enemy near it
  2 s and 5 s before, how long enemy ground has been within 12 tiles: the instant alone ranked the held-out pros'
  moments at AUC 0.68, 0.73 and 0.76, with it 0.72, 0.77 and 0.81), a fifth of the games held out. Gary's moments
  are built from its league replays by the dataset's own code. The held-out pros lie near the diagonal in all three
  matchups (sieged 55.1% against the judge's 53.2% in TvZ, 52.5% and 56.4% in PvT, 60.2% and 58.4% in TvT: the PvT
  judge expects 4 points too much, [-6.5%, -1.0%], the others hold zero). gt1dev's latest round of each:

  | | Gary's tanks sieged | a pro in the same situations | difference [90%] | the judge ranks Gary's moments (pros') |
  |---|---|---|---|---|
  | TvZ (TW253a, 15,923 tank-moments) | 0.0% | 56.9% | -56.9% [-62.8%, -48.1%] | never sieged (0.72) |
  | PvT (PT245a, 26,299) | 14.9% | 51.6% | -36.7% [-47.1%, -1.6%] | 0.41 (0.77) |
  | TvT (TT246a, 41,106) | 22.9% | 34.0% | -11.1% [-17.9%, -0.1%] | 0.67 (0.81) |

  Against a Protoss the modes drawn since gt0.22dev had read as fine by their count (101 sieges by 20:00, the pros'
  52): per situation its tanks are sieged a third as often as a pro's, and where the pros' aren't: 28-33% sieged
  where the judge says 10-30%, 9-12% where it says 50-90% (a ranking under a half, 0.37). In the mirror the share is
  the pros' and the ranking nearly theirs, but where the judge is surest (80-100%, 2,379 moments) Gary's are sieged
  2-6% for the pros' 85-90%; with the history the mirror's gap is measurable too (-11.1%, the interval under zero).
  Leads, not causes: the motor takes tanks out of Siege Mode before a move order (4.6 and
  4.8 times a game in those rounds), which is when an enemy comes. Coverage (a second model telling Gary's
  situations from the held-out pros', split by game: split by moment it knew the games and told them apart
  perfectly): 20% of Gary's tank situations against a Zerg are ones the pros aren't in, 7% and 4% in the others; in
  the rest the differences stand (0% against 57.3% in TvZ). The plan from here is TODO.md's Direction.
  *Abilities as events (the same day):* a one-shot ability is judged as a hazard, "would a pro give this unit the
  command within 3 s here", the pros' commands read from their replays by the re-simulator's pass (a second a
  game, kept per dataset), the unit's own command history as two more inputs (seconds since its last such command,
  since its last command), only units after the research. Stim against a Zerg (Marines and Firebats, 2.3 million
  unit-moments): the held-out pros on the line (stimmed within 3 s in 13.4% of their moments, the judge expecting
  13.7%, AUC 0.77); gt1dev's stim model stims in 7.8% of 121,859 moments where a pro would in 11.4% (-3.6% [-5.6%,
  -2.7%]), and least where the pros stim most (22-35% in the bins where the pros do 32-58%); 5% of its situations
  are ones the pros aren't in. The stim model's own measure (stims per fight, HP at the stim) never said which
  situations it misses; this does. Against a Protoss Gary never stims (0% of 1,658 Marine-moments, a pro 11.8%): the
  stim model's inputs are a table of Zerg fighters (gary/policy/stim.py KINDS), so with no Zerg in sight no Marine is
  ever "in a fight" for it, the same against a Terran (where the pros' data is too thin to judge: 811 held-out
  moments). Spider Mines, the same way (a Vulture given the mine order within 3 s, after the research): the pros'
  held-out line holds in PvT and TvT (within 1.2 points) and sits 3.8 points under in TvZ. Gary lays none against
  a Zerg (0% of 14,798 Vulture-moments where a pro would in 3.3%; and 48% of its Vultures' situations are ones the
  pros' aren't in: it keeps them where pros don't), half a pro's against a Protoss (1.5% against 3.0%, [-3.4%,
  -1.2%]) and a sixth in the mirror (0.4% against 2.3%); the mines it does lay are in the right situations (the
  judge ranks its moments at 0.90 and 0.94, above the pros' own 0.78). The other races, the same evening. The
  Zerg's Lurkers (gz1dev, DZ247a's Zerg side, 161,900 Lurker-moments in 24 games; the judge of their burrow ranks
  the held-out pros at 0.92): burrowed within 3 s in 2.2% of their moments for a pro's 3.5%, unburrowed 1.5% for
  4.8%, but 79% of their situations are ones the pros' Lurkers aren't in (by their own buildings, long in the
  moments: Lurkers standing at home), and in the rest no gap on the burrow (6.5% against 7.0%), a small one on the
  unburrow (2.5% against 3.6%). The Protoss's Psionic Storm (gp1dev; the judge reads no energy, a High Templar's
  seconds since its last storm stands in): none, in PvT, PvZ and PvP alike (0 of 40,815 Templar-moments after the
  research in PvZ, a pro 10.9%; in PvT 0 of 2,323, 1.4%). Not the models: the fightrules option (gp0.20dev) had set
  the fight's rules before contact to the pull alone, replacing the list the storm option had added its cast rule
  to, so gp1dev cast no storm from gp0.20dev to gp0.32dev, though its own measure on adoption had 3.9 storms by
  15:00 in 88% of games (ST186a). Fixed in the option (it adds its rules now; gp0.33dev); a bug the gap score,
  the paired rounds and the promotion verdict of the day before all missed. Checked in 16 games (SJ254a against
  gz1dev): 4.9 casts a game (ST186a 11.7, with 44 High Templar trained a game against 26 now), and per situation
  storms in 4.6% of its 6,663 Templar-moments where a pro would in 7.1% (-2.5% [-4.1%, -1.3%]), in the right
  situations (the judge ranks its moments at 0.79, the pros' 0.82); 23% of its Templar situations are ones the
  pros' aren't in (its Templar nearer the enemy's air and ground). The judge's table so far, Gary against a pro
  in the same situations (`python -m eval.judge --table`): siege 0% against 57% (TvZ), 15% against 52% (PvT), 23%
  against 34% (TvT); stim 7.8% against 11.4% (TvZ), 0% against 11.8% (PvT); mines 0% against 3.3% (TvZ), 1.5%
  against 3.0% (PvT), 0.4% against 2.3% (TvT); a Lurker's burrow 2.2% against 3.5% and unburrow 1.5% against 4.8%
  (TvZ, most of its Lurkers where the pros' aren't); storm 0% against 11-12% (PvZ, PvP, PvT; gp0.33dev 4.6%
  against 7.1% in PvZ). So after the first day the judge has a
  table: siege, stim, mines, burrow and storm across the matchups, every cell but two a measurable gap, and a
  regression found.
- **A builder sent again walks with the hands free: the parked builds were the hands' biggest holder (2026-11-11,

  | | gp1dev before | with it | pros PvZ | gt1dev before | with it | pros TvZ |
  |---|---|---|---|---|---|---|
  | parked builds' hold of the hands, s a game | 241 | 62 | | 202 | 44 | |
  | ...holds over 5 s a game | 7.5 | 0.2 | | 8.1 | 0.1 | |
  | time in gaps over 10 s between decisions, 10-20 min | 48% | 44% | | 42% | 29% | |
  | decisions a minute, 10-20 min | 17.6 | 17.1 | | 17.5 | 18.6 | |
  | minerals banked, 15-20 min | 1,813 | 1,285 | 1,737 | 1,910 | 1,236 | 2,205 |
  | minerals banked, 20-25 min | 2,752 | 2,294 | 3,573 | 2,470 | 1,747 | 3,366 |
  | results (won / lost / time) | 8 / 1 / 7 | 8 / 1 / 7 | | 3 / 4 / 9 | 2 / 5 / 9 | |

  Both now bank less than the pros at 15-25 minutes. A plain fix of the hands, adopted on this check (AGENTS.md).
  Cannons dropped from the queue at 60 s: 2.8 a game to 2.0. What holds the hands now: the army's orders (212 s a
  game in gp1dev, 3.5 holds of 10 s: an order's timeout) and the macro's own build task stuck 40 s at 0.3 a game
  (late, a turret against mutalisks with 12 workers left), to read next; 44% of the Protoss's 10-20 minutes is still
  in gaps over 10 s.
- **A building that waits is queued, as a unit is: the Protoss's cannon no longer holds its macro for its Pylon
  (2026-11-11, gt0.34dev, gz0.23dev, gp0.31dev; gt0.14, gz0.7, gp0.10).** The same class of hold as the entry below,
  read from the other races' records after it: gz1dev was fine (24 decisions a minute at 10-20, 10% of its time in
  gaps over 10 s), gp1dev worse than gt1dev had been (11.3 a minute, 69%). Its biggest hold was its own: a Photon
  Cannon at a base with no Pylon of Gary's gets its Pylon first, and the cannon stayed the goal, nothing else decided,
  while the Pylon's Probe walked and the Pylon warped in (2 minutes a game, 79 of the 39 games' 285 minutes in long gaps),
  then expansions kept for their money and Pylons timing out. Now a building whose plan is WAIT (a Pylon on its way,
  the parked builders all walking, what it needs being built) is queued as a unit is for its busy producer
  (`macro.py` queued_builds): its money kept as the queued units' is, one of a kind at a time (the decoder passes a
  building queued already: without that it decided the same Refinery six times and a depot sixteen in a row in the
  smoke test, each queued at once), the goal again the moment it can start, dropped at twice GOAL_TIMEOUT from its
  decision. 16 games a race on the same seeds as before (4004-4005):

  | | gp1dev before (DP247a) | gp1dev after (PQ251a) | PvZ pros | gt1dev before (PK249a) | gt1dev after (TQ251a) |
  |---|---|---|---|---|---|
  | Decisions a minute at 10-20; time in gaps over 10 s | 10.7; 70% | 17.6; 48% | | 17.5; 42% | 16.8; 39% |
  | Minerals banked 10-15 / 15-20 / 20-25 | 719 / 2,916 / 4,734 | 454 / 1,813 / 2,752 | 909 / 1,737 / 3,573 | 714 / 1,910 / 2,470 | 581 / 1,687 / 2,879 |
  | Supply used 15-20 | 121 | 159 | 130 | 125 | 128 |
  | Goals timed out a game | expand 1.9, cannon 1.9 | cannon 1.7 (the queue's 60 s), upgrades 1.3 | | Marine 0.7 | Siege Tank 0.4 |
  | Won, lost, time (16) | 5, 0, 11 | 8, 1, 7 | | 3, 4, 9 | 2, 5, 9 |

  The Protoss's bank at 15-25 minutes is at the pros' now and its supply over theirs; the Terran unchanged beyond 16
  games' noise. Every build has it (the dev builds' and the playing builds' versions above); parity recorded again;
  smoke, pairs and matchups tests pass, the last with its worker floor at 3:00 set to 8 (gz1 against the Protoss opens
  three hatcheries and four zerglings by then with 8 or 9 drones on seeds 7001-7003: the dice's path moved under the
  change and seed 7001 fell to 8; a Gary that stalls has its starting four or five). The Protoss's standing replayed
  with every build fixed (48 games each on the status seeds): gp1dev (DP252a) won 18 lost 1 time 29 (gp0.29dev 13, 1,
  34), ahead at time in 17 games for 3 behind (15, 8); against its old self +0.089 [+0.010, +0.172] by supply; 17.9
  decisions a minute at 10-20 (11.3), 46% of its time in long gaps (69%); minerals banked 505 / 1,641 / 3,221 at 10-15
  / 15-20 / 20-25 minutes (766 / 3,754 / 6,034; the pros 909 / 1,737 / 3,573), supply used 162 at 15-20 and 179 at
  20-25 (128, 135; the pros 130, 135). gp1 (BP252a) against its old self -0.016 [-0.068, +0.036], won 29 lost 3. **The
  standing: gp1dev -0.031 [-0.130, +0.078] against gp1 by supply (was -0.135), +0.038 by the Protoss's critic: not
  measurably apart now.** Its gap to the pros is further at 10-15 (+0.042 [+0.002, +0.073]) and 20-30 (+0.112, +0.120):
  it stands on 45 supply more than the pros with games it doesn't end (29 of 48 at time; the hunt is off in the dev
  builds), the same reading as the Terran's at 20-25. Cannons still time out of the queue 2.8 a game (60 s: 12 queued
  a game, a cannon's Pylon and the builders ahead of it), to read next.
- **Why gt1dev banks: its macro held 30 s at a time for the one builder walking (2026-11-11, gt0.33dev).** The bank
  escape's replacement, begun from the records rather than a new rule. gt0.32dev banked 982 minerals at 10-15 minutes and
  3,401 at 15-20 (gt1 612 and 1,197, the modern pros 837 and 2,206; 6,138 at 20-25, the pros 3,366), not for want of the
  model's answer: asked with 3,400 minerals it says Marine at 50%, Siege Tank 16%, expand 12%. It was asked too seldom:
  14 decisions a minute at 10-20 minutes to gt1's 22, and 63% of that time in gaps over 10 s between decisions (gt1 56%).
  The gaps are goals held for the hands: the Terran parks one build's worker at a time (parked_max 1), and a build decided
  while that worker walked was kept as the goal, nothing else decided, until it timed out at 30 s. The commonest was the
  expansion itself: its summed odds reset only once the hall stands, so until the Command Center's builder got to the
  base (26 s, the median) the rule decided it again, 16 expansion decisions a game, 116 timed out, every one of the 116
  with a Command Center's builder already walking (gt1 the same, 7 a game, 67 timed out, all with one walking); then the
  mutalisk turrets and depots behind it (2 to 4 minutes of the macro's ten at 10-20). Three fixes in `macro.py` plan,
  every race's: an expansion is refused while its town hall is on its way (the odds keep summing; a hall that never
  starts is asked again as before); a build beyond the parked builders waits as a unit waits for its busy building
  (the decoder takes the next doable decision; held only when nothing else is); and gt1dev parks three builders at
  once (parkmany, gz1dev's and gp1's). A plain fix, judged on its check (AGENTS.md): 16 games on DT247a's maps and
  seeds 4004-4005 (PK249a, gt1dev against gz1), against gt0.32dev's same 16:

  | | gt0.32dev (DT247a) | gt0.33dev (PK249a) | modern pros |
  |---|---|---|---|
  | Minerals banked 10-15 / 15-20 / 20-25 min | 785 / 2,957 / 5,336 | 714 / 1,910 / 2,470 | 837 / 2,205 / 3,366 |
  | Gas banked 15-20 / 20-25 | 1,111 / 1,912 | 760 / 1,322 | 978 / 1,707 |
  | Supply used 15-20 / 20-25 | 106 / 102 | 125 / 154 | 119 / 131 |
  | Decisions a minute at 10-20; time in gaps over 10 s | 13.1; 59% | 17.5; 42% | gt1 22.5; 56% |
  | Expansions decided a game; goals timed out a game | 18.2; expand 4.1, turret 2.1, depot 1.2 | 13.3; none of those, Marine 0.7 | |
  | Won, lost, time (16) | 1, 3, 12 | 3, 4, 9 | |

  The bank at 15-25 minutes is under the pros' now, and the supply over it; the gap to the pros on the 16 paired games is
  nearer at 10-20 (-0.023 and -0.033, intervals across zero in 16 games) and the same elsewhere. The 42% of time still in
  long gaps is spread thin: units decided for busy producers and dropped at 30 s (Marines, Medics, Vessels; the queue's
  wait), the answers' Science Facility and Vessel. gt1, gz1 and gp1 carry the two plan fixes (gt0.13, gz0.6, gp0.9; gt1
  without parkmany, which stays an option until measured there), the dev builds all three (gt0.33dev, gz0.22dev,
  gp0.30dev); the parity hashes recorded again. What this says about the bank escape: in gt1 it fires while the macro's
  favorite waits for a busy building, and what filled gt1dev's bank was not that wait but the hands' (one builder); with
  the hands' hold gone, whether the dev build banks more than gt1 at 10-20 is to be read from its next 48-game round
  against gz1 (the status round DT247a replayed on the same seeds). That round (DT250a, 48 games, the same seeds): won 7
  lost 6 time 35 (gt0.32dev 7, 9, 32), ahead at time in 14 games for 7 (9 for 8); against DT247a +0.062 [-0.016,
  +0.146] by supply, +0.157 [+0.044, +0.270] by the Terran's critic; minerals banked 607 / 2,002 / 3,028 at 10-15 /
  15-20 / 20-25 minutes (982 / 3,401 / 6,138; the pros 837 / 2,205 / 3,366), 18.6 decisions a minute at 10-20 (14.2),
  36% of its time in gaps over 10 s (55%), no expansion, turret or depot timed out (3.4, 2.4 and 0.9 a game); supply used
  137 at 15-20 and 164 at 20-25 (111, 113; the pros 119, 131). The gap: nearer the pros at 5-20 minutes (5-10 -0.029
  [-0.059, -0.001], 10-15 -0.024, 15-20 -0.022), further at 20-25 (+0.042 [+0.000, +0.092]) where it now stands on
  more supply than the pros with games it doesn't end (the hunt is off in the dev builds; 35 of 48 at time). Against the
  old gt1 baseline -0.245 [-0.339, -0.151] (was -0.307); gt1 carries the fix too, so its baseline is replayed (BT250a).
  gt1 gt0.13 replayed (BT250a): won 30 lost 8 time 10 (gt0.12 27, 2, 19), decided 79% of its games (60%); against
  its old self -0.057 [-0.172, +0.052], not measurable; 26.3 decisions a minute at 10-20 (22.5), 30% of its time in
  long gaps (37%), expansions decided 3.8 a game (7.0, the re-decisions gone), the third base's Command Center at 14.0
  minutes (14.3), by 20:00 2.95 (3.36, on a different set of games to 20:00: 21 of 48 for 22), its bank at 20-25
  447 minerals (1,490; the pros 3,366: gt1 spends everything on two to three bases, the caps refusing the third and
  fourth hall 2.4 times a game). **The standing with both fixed: gt1dev -0.188 [-0.302, -0.078] against gt1 by supply
  (was -0.307), -0.196 [-0.331, -0.065] by the Terran's critic, -0.295 [-0.414, -0.182] by both critics.** A third of
  the deficit was this leak. The rest is as the hunt rounds read it: the stop-gaps measured one at a time, and games
  the dev build leads and doesn't end (ahead at time in 14, the hunt off).
- **The hunt back on in the dev builds: a fifth of the Terran's deficit, a sixth of the Protoss's (2026-11-11).** The
  status rounds above left the Terran's and the Protoss's dev builds not ending games, and the hunt is the one rule
  whose job that is (AGENTS.md), off in both under `unscripted`. Written first: with it back, decided games near the
  playing builds' six in ten and the paired score up 0.15 or more; 48 pairs resolve about +-0.09. Two rounds on the
  status rounds' maps and seeds: HT248a, gt1dev+hunt against gz1, paired against DT247a; HP248a, gp1dev+hunt against
  gz1dev, against DP247a.

  | Dev build with the hunt | Won, lost, at time (ahead, even, behind) | Decided | Against the dev build | Against the playing build |
  |---|---|---|---|---|
  | Terran (HT248a; DT247a: 7, 9, 32) | 12, 10, 26 (9, 12, 5) | 46% (33%, gt1 60%) | +0.057 [+0.000, +0.120], t +1.56 | -0.250 [-0.344, -0.156] |
  | Protoss (HP248a; DP247a: 13, 1, 34) | 21, 1, 26 (6, 9, 11) | 46% (29%, gp1 65%) | +0.021 [-0.021, +0.057], t +0.85 | -0.115 [-0.219, -0.010] |

  Not what was written: the hunt ends more games but closes a fifth of the Terran's 0.307 and a sixth of the
  Protoss's 0.135. Gary-P with it wins the games it was ahead in (of DP247a's 15 leads at time, 7 are wins now) and
  loses ground in others (behind at time in 11 games for 8: the hunt's own entry, its attacks into sunkens). The
  fidelity reading moves the other way for the Terran: with the hunt gt1dev is nearer the pros than gt1 in the macro
  features at 0-15 minutes and in the fight features at 10-20, and the Protoss's further in the opening's macro,
  nearer in the late fight. So the dev builds' deficit is not one missing job. What remains of it is what the past
  rounds measured one rule at a time, each against the then playing build: the bank escape off -0.203, the caps off
  -0.109, the static guard off -0.062, the SCV cap off -0.047 (the regrade table above), together more than the whole
  gap. The dev build is the playing build without the stop-gaps that each measurably helped, plus the pros' styles
  in place of the selector's cheese, and the promotion rule as written asks its learned layers to make up for all of
  them at once. The hunt stays off in the dev builds, as every stop-gap does (its job is a learned finish, the
  self-play plan's first reward); what to ask of a dev build before it replaces the playing build is the open
  decision.
- **Workers to a new base as it finishes (2026-11-09, gt0.31dev, gz0.20dev, gp0.28dev, option transferahead; #16).**
  Gary-Z's first colony in the main (above) read a natural without drones. eval/transfers.py (new): per new base, the
  workers at it when its town hall finishes and 15, 30 and 60 s after, and its workers a patch against the older bases'.
  The pros have them there as it finishes (60 modern games each; natural, finished / +15 s / +60 s): Terran 4.0 / 7.3 /
  10.7, Protoss 3.1 / 6.0 / 9.9, Zerg 0.4 / 1.4 / 4.8; Gary 1.1 / 2.1 / 8.8, 0.5 / 3.1 / 9.9 and 0.0 / 0.2 / 2.6
  (TZ240a, PL231a), its transfer (balance) waiting for over 1.8 workers a patch at the source. Now a group from the most
  saturated base, sent once a town hall's remaining build time (from its HP's growth) is under the walk, and topped up
  every 10 s, sized for the new base's workers a patch to reach the pros' share of the source's by the time since it
  finished (a race-keyed table at 15, 30, 60 s: Terran 0.69, 0.73, 0.86 at the natural; Protoss 0.56, 0.67, 0.78;
  Zerg 0.12, 0.30, 0.54, its larvae filling its bases). Aimed at the share a minute on (TZ241a) Gary-Z overshot (3.5 at
  +15 s); groups truncated under two sent it none (TZ242a, TZ243a); one drone is a group (TZ244a). TZ244a (both sides)
  and PL242a: Terran 5.4 / 7.0 / 10.2, Protoss 4.0 / 5.6 / 10.0, Zerg 0.9 / 2.2 / 5.2 (none there at +15 s 19%, the
  pros' 27%, 77% before); the Zerg's third 3.5 a minute on (the pros 3.2, 1.5 before). Gary-Z's first colony in the
  main 19% (25%): in those games it is decided before the natural finishes (Pool first, the natural placed at 3:35),
  where the pros' colonies wait for it (0.8% in the main): the macro's timing, not the hands. The gap, paired against
  TZ240a: T +0.012 [-0.007, +0.026], its macro at 10-12 minutes further (+0.044 [+0.001, +0.067], minerals banked 444
  against 513), Z +0.056 [-0.051, +0.088]; P against PL231a (an older gz1dev) -0.022 [-0.040, +0.025]. Folded into the
  three dev builds on the hands' measure.
- **The placement models for every Terran and Zerg matchup (2026-11-09, gz0.19dev, option place; #16, #65).** The
  dataset kept a game's samples under its hash alone, so a TvZ game's Zerg samples would have overwritten its Terran's:
  now one file a game and race (ingest/placement_dataset.py npz_path, the 9,109 built renamed). Built and trained, the
  held-out log-loss against the classes' prior and the base right: Zerg TvZ 0.734 (1.535) 83%, ZvZ 0.726 (1.387) 88%,
  PvZ 0.896 (1.673) 77%; Terran TvT 0.720 (1.019) 85%, PvT 0.759 (1.134) 82%. gt1dev's place takes the TvT and PvT
  models as they come (the newest of the matchup). Gary-Z's executor draws its buildings' base and side the same way
  (the rule's point at the natural for its colonies only without a model); a town hall the macro builds (a Zerg macro
  Hatchery) isn't the model's and stays in the main (the first round, TZ239a, crashed in 36 of 48 games on it). TZ240a
  (gt1dev against gz1dev+place, TZ238a's seeds, 48 games), the Zerg's firsts against 120 modern pro games
  (eval/placement.py; TZ238a, then the pros): the first Hydralisk Den in the main 53% (100%, 42%), Evolution Chamber
  72% (100%, 48%), Queen's Nest 73% (100%, 37%), Spire 83% (100%, 78%); the Spawning Pool by the minerals 88% (73%,
  87%); colonies to 12:00 at the natural 46%, newer bases 49% (81% and 0%, 42% and 56%); the second colony at the
  natural 82% (95%, 60%). Off the pros': the first colony in the main 25% (2%, 2%). The model's odds there read a
  natural with a Hatchery and no drones (pros' 21 samples so, 90% in the main; with drones there 96% at the natural):
  Gary-Z's natural gets drones only from its rally (the transfer, balance, waits for over 1.8 a patch at the main),
  where the pros have 2.5 there before 3:30 and 4 at 3:30-4:30, so the fix is moving drones as the natural finishes,
  not the model. On a pro's tile 99%, no build dropped for no spot (4 in TZ238a); sunkens morphed 228 (213); the gap
  Z +0.025 [-0.009, +0.052], T -0.006 [-0.019, +0.014], graded T ahead 24, even 23, Z ahead 1 (29, 16, 2, won 1).
  Short TvT, PvT, ZvZ and PvZ games with the dev builds play.
- **A learned placement model for Gary-T (2026-11-09, gt0.30dev, option place; #16, #65).** With the pros' tiles
  (gt0.29dev) Gary-T's depots stopped reaching the natural (0 of 650, the pros 19%), and nothing had ever decided a
  Terran building's base: every first Barracks, depot, Bunker and turret stood in the main (TZ237a; the pros' at the
  natural 77%, 62%, 93%, 71%, eval/placement.py on 60 modern games). The Protoss's dataset builder and trainer, race
  tables already (add-ons left out of the placed kinds, where their building's room is): 94,943 pro Terran buildings in
  2,719 modern TvZ games, log-loss 0.706 on held-out games (the prior 1.168), the base right 85%. The Terran executor
  draws its base and side as Gary-P's. 48 games on the same seeds (TZ238a against TZ237a): the first Barracks at the
  natural 88% (0%), the first depot 50% (0%), the second 54% (0%), the Bunker 90% (0%), the first turret 62% (0%) and by
  the minerals 73% (25%, the pros 59%), depots to 5:00 at the natural 36% (0%, the pros 41%); the first Factory there 19%
  (the pros 7%). On a pro's tile 98% (97%), none dropped for no spot; the gap -0.016 [-0.046, +0.009], the Zerg's
  -0.015; ahead or won at 12:00 30 of 48 (34). TvT and PvT have no Terran model yet (the main there, as before).
- **The pros' tiles for the Terran and the Zerg (2026-11-09, gt0.29dev, gz0.18dev, option tiles; #16).** Tables for
  every Terran and Zerg matchup (ingest/build_tiles.py; the replays name a matchup one way for both players, so Gary-T's
  TvP is PvT_T and Gary-Z's ZvT TvZ_Z; add-ons left out, where their building's room is): the pros against each other
  TvZ 85%, TvT 89%, PvT 82% (Terran), TvZ 75%, ZvZ 91%, PvZ 74% (Zerg). With no model deciding a Terran or Zerg
  building's side, a pro's tile on either side; Gary-Z's own spot search (rings round its hatchery) and the buildings a
  rule's point places (Gary-Z's natural colonies, the bunkers, the answers' turrets) take a pro's tile first. 48 TvZ
  games on the same seeds, both sides with and without (TZ237a, TZ236a): Gary-T on a pro's tile 97% (34%), the pros'
  games with that very tile 14.5% (2.5%), dropped for no spot 0 (2); Gary-Z 100% (49%), 13.3% (3.4%), dropped 3 (2).
  Left: Gary-T's depots no longer spill to the natural (0 of 650, 74 of 537 before; the pros 19%): the main packs them
  on the pros' tiles and no model decides a Terran building's base (the Protoss placement model's job, #65, for the
  Terran); Gary-Z's macro gap +0.028 [+0.012, +0.043] (eval/gap_windows.py), its model deciding more static defense
  (382 creep colonies and 395 sunkens, 341 and 309; unmorphed colonies at 5-12 minutes 0.71, 0.52, the pros 0.21) with
  the Terran ahead at 12:00 in 34 games (28) and the Zerg in none (1); Gary-T's gap +0.016 [-0.012, +0.037].
- **The pros' tiles in PvT and PvP (2026-11-09, gp0.27dev's option tiles, its tables built; #16).** ingest/build_tiles.py
  for the Protoss in PvT (2,378 layouts) and PvP (5,037); the pros against each other on them 78% and 83%. 48 games each
  on the same seeds, with and without (option notiles): PvT against gt1dev (PT233a, PT232a) on a pro's tile 98% (32%),
  the share of the pros' games using that very tile 13.3% (1.5%), builds dropped for no spot 0 (3); PvP gp1dev against
  itself (PP235a, PP234a) 97% (50%), 9.8% (1.7%), dropped 1 (5). Gap score P alike (PvT 0.33, 0.32; PvP 0.34, 0.33);
  PvT lost 2 (0: a Vulture and tank push at the natural at 6:30, 8:16, and one at 11:00; the army, not the tiles), PvP
  won 1 lost 1 (lost 1).
- **Buildings on the pros' tiles (2026-11-07, gp0.27dev, option tiles; #16).** The placement model draws a building's
  base and side; the tile was the spot search's, the nearest free one to an anchor. On the ladder maps 36% of Gary-P's
  buildings to 12:00 stood on a tile some pro had used for that building at that base from the same start (PL230a), its
  forge-first Forge never; the pros against each other 81% (eval/tiles.py, 400 games left out one at a time). The pros'
  tiles come from their build commands (ingest/build_tiles.py: 2,512 PvZ Protoss layouts on the 8 ladder maps, 22-132
  a start; the main is the base of the first gas). In play each base is laid out as one pro's game on the map and start,
  drawn once a base (of Gary's build style where 5 games are), the how-manieth of its type Gary's building is taking that
  pro's own tile first, then the commonest pros' tiles there that fit; the search as before where none does
  (executor.py _pro_tile; for every race once its table is built). 48 PvZ games on PL230a's seeds (PL231a): on a pro's
  tile 97%, every type 90% or more, the Forge 100%; the first Gateway at the natural 94% (67%, the pros 91%); builds
  dropped for no spot 12 (26); the forge-first Stargate 4.83 minutes (4.97, the pros 4.35), Corsair 5.81 (5.85); ahead or
  won at 12:00 42 of 48 (35), the gap score 0.28 (0.29). Left: the second Pylon in the main 62% (the pros 85%), the
  placement model's base; the tables for the other races.
- **A building's gap on its sides when its corners can't have one (2026-11-07, a fix of the hands in every race's
  executor; #16).** Gary-P's Gateways were given up for no spot 64 times in 48 PvZ games (PL228a; 76 builds in all), 13
  times in one game, its Gateway decided at 2:39 still failing at 4:20. Re-simulated there, the game took a Gateway at
  11-18 tiles of the natural, boxed in by its Nexus, Forge, cannons and Pylons, and the spot search took none: it keeps
  a walkable gap round each building by asking the game for the same building one tile off both ways diagonally, which
  failed where a corner touched a Pylon or the Forge, or the shifted footprint left the Pylon's field. Where no spot
  passes that, a building now takes one whose four sides are free (no building, resource or reserved spot on them,
  buildable ground), its corners aside, power not asked (2x2s still pack without the gap; executor.py _base_spot,
  _ring_free). Parity unchanged. In PL230a (PL228a's seeds): builds given up for no spot 26 (76; Gateways 21, 64), in
  14 games (22), at most 6 in one (13); the forge-first opening played in 30 games (26), its Core at 4.03 minutes (4.13,
  the pros 3.59), Stargate 4.97 (5.12, 4.35), first Corsair 5.85 (6.07, 5.18); gap score 0.29 both, graded alike. (A
  first try asking the game for the building shifted one tile each side, PL229a, left 50: the shifted Gateway's power.)
- **Gary-P's Corsairs on their own (2026-11-04, gp0.23dev; #16).** The pros see the Spire before any Mutalisk in 72% of
  PvZ games (400 modern games re-simulated: when the Protoss first sees the Spire, 68% of the time a Corsair is by it, at
  the Zerg's main, a median 6:20), Gary-P in 20% (PL219a), its first Corsair's nearest to the Zerg's start a median 70
  tiles (the pros 5). No sample had taught it: the army dataset clustered the army at 4 supply or more, ground and air
  together, so a lone Corsair over the Zerg's main was never a sample. Army dataset v6 (PvZ, 2,820 games): the
  re-simulator gives each army order its fighting flyers' supply and a grid channel of them (resim/gary_resim.cpp
  air_fighter: Corsairs, Scouts, Carriers, Arbiters, Mutalisks, Scourge, Guardians, Devourers, Wraiths, Valkyries,
  Battlecruisers; the Shuttles and Observers go with the ground army); their clusters stand apart from the ground's from
  one Corsair, an order theirs when it sends 2 supply of them (both kinds' when sent together); and each sample has the
  cell its cluster's commitment sends it to. A commit model trained on it (train/commit.py --air --ctarget, gary/policy/
  army.py ArmySpec air, ctarget): the air clusters' orders against keeps, AUC 0.792 on held-out games, their orders a
  minute by minute the pros' (5.2 at 4-5 minutes, the pros 5.0-5.2), engage among them 0.51 (0.50); the order's cell in
  the five likeliest 0.338 (0.295 without the target, the ground's AUC 0.800 against the deployed model's 0.795). In
  play (gary/agent/army.py) the flyers are clustered apart for such a model, their commitments kept apart. Without the
  target the Corsair drew each order anew and wandered (PL220a: the Spire first seen 15%, within 25 tiles of the start
  7%); with it, 48 PvZ games to 12 minutes on the same seeds (PL221a against PL219a): the first Corsair within 25 tiles
  of the Zerg's start in 35% of the games (12%, the pros 80%), its nearest 40 tiles (70), the Spire seen first 22%
  (20%), Probes lost to raids at 3-8 minutes 2.23 a game (2.77), -0.54 [-1.73, +0.58]. Left: the macro's first Corsair
  (before the first air seen in 54% of the games, the pros 74%, a median 6:22 against 5:52), the model's leaving home
  (a new Corsair at home ordered out at 19% of the ticks, the pros 32%), its re-orders within 10 s within a cell of the
  last 15% (the pros' raw orders 63%, their tick samples 29%), and the other matchups' datasets (v6 for PvZ only).
- **Gary-P's placement read when it builds (2026-11-04, gp0.22dev; #16).** Gary-P's first cannon stood in the main in
  23% of PL216a's games (the pros 5%). The model wasn't the cause: in those states (the natural's Nexus up) the pros'
  first cannon goes to the main in 1%. Two leaks in the hands and the inputs: a cannon drawn for a natural with no
  Pylon found no power there and the spot search stood it in the main; and the draw was taken once, when the plan was
  first asked (the macro's odds ask every possible building's), up to a minute before the building, the natural's
  Nexus not started yet (a state where the pros' go to the main in 8-19%). Now a building drawn for a base with no
  Pylon gets one there first and waits (a Pylon within 16 tiles counts: at 12 the natural's wall Pylon didn't and a
  Forge called a Pylon every 12 s, PL217a), and one die a decision is read against the odds of the moment until the
  builder sets out (the inputs test: the worst minute off 2.26 to 0.42, the read 8 s before the building, 13 s
  before). 48 PvZ games to 12 minutes on the same seeds: the first cannon in the main 10% (PL219a; 23% with the Pylon
  fix alone, PL218a), cannons before 5:00 at the natural 90% (the pros 90%), 0-4 Pylons for a building a game. Probes
  lost to raids at 3-8 minutes 2.77 a game (1.92), +0.85 [-0.02, +1.81], from five games of 12-22 (Mutalisks at mains
  whose cannons stood away from the Nexus, Zerglings at bases with none), and cannons by the minerals at 7-9 minutes
  with air seen 0.43 (0.55, the pros 0.54): adopted as an input fix on its own check, the raids to be looked into.
  Left: a building drawn for a base whose Pylons have no room still stands at another (2 of the 11 main cannons).
  The raids looked into: 32 of the 48 games lost as many Probes in both rounds, and two carry most of the difference
  (Octagon SE 4010, +21: nine Hydralisks and three Zerglings against an army of 6 with 500 of each resource banked,
  an attack rather than a raid; Odyssey 4007, +12); Mutalisk raids 27 (19), 53 of their 55 Probes lost where no cannon
  stood by the Nexus. The placement's odds there are the pros' (main minerals 44-61% with Mutalisks in sight, the
  draws landing on the rest); the cannons come too late. Gary-P sees the Spire before any Mutalisk in 15% of the games
  with air (PL218a; 17% PL219a), the pros in 69%, a median 1.4 minutes ahead, so by the first Mutalisk seen they have
  1.45 cannons by the minerals (none in 26%) and Gary-P 1.05 (38%; 0.93 and 44%). What is missing is scouting in the
  middle game, which no layer does (the worker scout's only trip is the opening's): #16's scouting item.
- **A learned placement model for Gary-P (2026-11-04, gp0.21dev; #65).** The pros' Protoss buildings (town
  halls and gas aside) in the modern clean games, re-simulated to 14 minutes (ingest/placement_dataset.py: 223,731 in
  5,467 PvZ games, 165,451 in 4,436 PvT, 284,277 in 5,124 PvP), each against what the player knew as it appeared: per
  base (the main, the natural, the newer ones) its town hall, buildings, of this type, static defense, workers and
  losses in the last minute, the building's type and count started, the minute, the bases held, the style, the enemy in
  sight and the most of each seen. Gradient-boosted trees for its base and side (train/placement.py, 150 rounds: more
  overfit, the games' samples alike), judged on held-out games against the table (option place's draws): log-loss
  0.782 against 1.103 in PvZ (the prior 1.406), 0.889 against 1.059 in PvT, 0.779 against 0.954 in PvP; the base right
  84% (72%), 77% (70%), 80% (76%). It answers air as the pros do: PvZ cannons by the minerals at 7-9 minutes with a Spire
  or Mutalisks seen 0.48 (the pros 0.54, the table 0.35), without 0.28 (0.24, 0.33); at 4-7 minutes 0.53 (0.57, 0.29)
  and 0.21 (0.18, 0.24). In play (executor.py _model_draw) the same features (gary/policy/placement.py, shared with the
  dataset: the rebuild matches it sample for sample), one draw by dice a decision; tests/test_inputs.py pairs play's
  inputs with the dataset's for the same building (19 in 9 minutes, every block within its tolerance; 13 s from the
  decision to the building, median). Judged on the table's measures, 48 PvZ games paired on map and seed (PL216a against
  PL215a): cannons by the minerals at 7-9 minutes with air seen 0.51 (the table 0.35, the pros 0.54), without 0.21
  (0.31, 0.24), at 9-12 minutes with 0.39 (0.30, 0.46); Mutalisk raids at 3-8 minutes with no cannon by the Nexus 32%
  (50%, the pros 6%); Probes lost to raids 1.90 a game (2.31, the pros 0.90), -0.42 [-1.88, +1.02]; the shares by base
  and side per window as near the pros' (0.123 off them, weighted by their count, against 0.113): early Pylons by the
  minerals 17% (29%, the pros 19%), the Cybernetics Core in the main 68% (82%, 72%), but the first cannon in the main
  23% (10%, the pros 5%), behind Gary's own Forge there; won 5 (8), ahead at 20:00 in 25 (19). The learned layer
  holds, so the table and its stop-gap entry went: option place draws from the model (gp0.21dev).
- **Gary-P pulls Probes against raids (2026-11-03, gp0.20dev; #36).** 48 PvZ games (PL214a, gp0.19dev, seeds
  4006-4011, 20 minutes) measured the raids at last: Probes lost at 3-8 minutes 3.48 a game [2.12, 4.92] against the
  pros' 0.90 [0.50, 1.37] (60 games); both medians 0, Gary-P's tail 17% of games with 10 or more (the pros 2%):
  2-7 Zerglings or a few Mutalisks in a mineral line for 36-113 s with 1-3 fighters of Gary-P's elsewhere. The commit
  model saw them (enemies and losses are among its inputs) and kept its commitment at 82-91% for 25 s, then moved the
  army away (Colorless Fate, seed 4011: 23 Probes); no Probe was pulled (pulled in 14% of Zergling raids, the pros
  59%). The Terran's pull and reinforce (option fightrules, off for the Protoss since 2026-10-31 on a score with no
  difference) judged on the pull's own measure, 48 games paired on map and seed (PL215a): 2.31 a game, -1.17 [-2.31,
  -0.15]; games with 10 or more 8%; Probes pulled in 40% of Zergling raids, 8.0 at a time (the pros 5.5, after 3.0 s;
  Gary-P's after 1.0); Probes at 12:00 48.1 (43.2, the pros 46.2); won 8 (5), the rest at 20:00. Folded into gp1dev.
  Left: the commit model's answer to a raid at home (a learned decision: what the pros' commitments are with a few
  enemies in their main), Mutalisk raids that find no cannon by the Nexus (53%, the pros 6%: #65), and the pull's size.
- **Gary-P's gateway-first opening on time (2026-11-03, gp0.19dev; #36).** Of PL210a's undefended mains, the
  gateway-first games (style 20) had their Gateway at 2:26 and first Zealot at 3:27 (the pros of that style 1:13 and
  1:54; build orders against the records). The Gateway, decided at 0:45 as the Pylon was placed, was dropped at 30 s, 2 s
  before the power came, then found no spot at the natural up to four times: the natural's first Pylon stood where its
  room was the natural's Nexus site, which the spot search keeps clear before the Nexus (the Pylon's count of room
  didn't). The room now leaves that site out, and a decision waiting for a Pylon warping in is kept 60 s. 16 PvZ games
  on the same seeds (PL212a, PL213a): the Gateway at 1:33-1:35, the first Zealot at 2:28-2:40, the Forge 3:21-3:46 (the
  pros 3:28). Left: the Probe sets out once the power is there (the pros' is at the natural already: about 15 s), and on
  Attitude the Gateway still found no spot at 1:21. Probes lost to raids at 3-8 minutes 1.3 and 4.2 a game in the two
  rounds of nearly the same code (the forge-first games' openings identical in both): a 16-game round doesn't measure
  them, 48 games at least.
- **Gary-P's placement: one draw a decision, the pros' openings by style, every matchup (2026-11-03, gp0.18dev; #36).**
  Judged on fidelity (eval/placement.py against the pros), 16 games a matchup on the same seeds (rounds PL/PT/PP210a).
  Three bugs in place's draw: it was drawn anew every tick while the macro saved for the building, and a build at another
  base sets out earlier (its walk counted against the money), so the first tick that drew the natural won the race (PvT's
  Cybernetics Core, 6% at the natural, there in 38% of games, PT204a); its dice were seeded by the game's seed alone, so
  every map with that seed drew the same and a 16-game round had two openings (the measures of PL197a-PL206a rest on
  those); and a powered building with no power in the main went to another base without calling the next Pylon there. A
  window's shares also mix a building's first with its later ones: the pros' first Pylon in PvZ stands at the natural in
  92% of games and the second in the main in 84%, the window's share 47%, and their first Gateway stands with the first
  Pylon in all 80 of a sample. Each building's first and second of the game now have the pros' own shares, for its build
  style where 20 of its games say (gary/protoss.py PLACE_FIRST, PLACE_FIRST_STYLE: an opening is one plan, the forge-first
  pros build all of it at the natural, the gateway-first ones their Forge in the main in 45% of games); PvT and PvP have
  tables; every table is from 240 modern games. Gary-P's PvZ first Pylon at the natural 100% (the pros 92%), first Forge
  88% (the style mix's 81%), first cannon 100% (94%); PvT's Robotics Facility and Cybernetics Core in the main 100% (95%,
  94%; 50% and 62% before); PvP's first Gateway in the main 100% (91%). Probes at 12:00 in PvZ 48.7 (the pros 46.2).
  Probes lost to raids at 3-8 minutes in PvZ 4.9 a game, 1.7 with the firsts off on the same draws (PL211a); either is
  a few games of 13-32 lost in an undefended main, and 16 games don't tell them apart: the table is blind to what Gary
  saw (Mutalisks found no cannon by the Nexus in 27% of raids, the pros 6%: #65), and some gateway-first openings had no
  unit and no cannon by 4:45 (the macro's). Kept on, as AGENTS.md's fidelity rule says, while those are worked on.
- **Idle workers Gary knows of sent back at once (2026-11-03, gt0.28dev, gz0.17dev, gp0.17dev; #36).** Gary-P's
  Probes stood idle at the main 0.46 at a time at 1:40-4:20 (the pros 0.13): the natural wall's builders, walked home
  by the minimap, stood there 15-20 s each (38 Probe-seconds a game), and a third of its new Probes about 7 s (24). A
  builder walking to another base is hidden from the idle check for the walk (TRAVEL_FOR, 40 s, so a walk isn't taken
  for idleness), and that held after its building was placed: each was sent to mine just after the 40 s ran out. A
  plain fix, every build's hands: the hold ends once the building is placed, and a worker Gary knows is due (just
  made, or a builder walked home) is looked at at once off screen, as a pro looks home for it, not at the 10 s sweep.
  16 PvZ games on the same seeds (PL203a against PL201a): idle at the main 0.22 at a time (0.46); 3 or more Probes off
  their work at minute 4 15% (28%, the pros 11%); Probes at 12:00 49.3 (45.9, the pros 46.2). The rest of the Probes
  "off work" at 2-4 minutes is mostly the measure's labels: a pro's builder walks under its build or gather order, Gary's
  under a move (to the base, then home by the minimap), with as many trips to the natural (15.6 a game, the pros 14.4).
- **Gary-P's cannons by the mineral line and at every base (2026-11-02, gp0.16dev; #36).** Mutalisk raids still took
  4.6 Probes each after gp0.15dev. Two causes in the hands, measured with eval/placement.py (new: how near a mineral-side
  building stands to the workers' lanes, the town hall to each mineral): a spot drawn for the mineral line was the nearest
  powered one within 16 tiles of its anchor, so 9 in 10 stood at the front, and its 1.5-tile gap to the lanes kept it from
  where the pros' cannons stand (hugging the Nexus 3.0 tiles from its centre, a median gap of -0.5 tiles, over the lanes'
  start; their Pylons by the minerals 0.8). A mineral-side spot is now on the mineral side as the measure tells it, as
  near the lanes as the pros build each building there (gary/protoss.py PLACE_LANE), and a cannon with no power there
  stands at that base's front and calls the next Pylon by the minerals. Then every Mutalisk raid that cost Probes hit the
  main, with no cannon there while the natural had up to six (PL198a): each base drawn by dice, the main went without
  one in some games. Each game now keeps the table's shares: a window's first building by the pros' dice (always the
  largest share, the opening's first Pylon was in the main, and the natural wall had no power: Gateways at the natural
  before 5:00 14%, PL199a), each next where its count falls furthest below its share of one more (weighted by the
  shortfall, the main still waited: no cannon in 46% of the Mutalisk raids, PL200a). 16 PvZ games on the same seeds
  (PL201a against PL197a): cannons by the mineral line 38% at 5-12 minutes (10%, the pros 36%); Probes lost to raids at
  3-8 minutes 0.75 a game (3.6, the pros 0.9), to Mutalisk raids 0.38 each (4.6, the pros 1.3), no cannon by the Nexus in
  12% of them (50%, the pros 6%); Probes at 12:00 45.9 (38.7, the pros 46.2); before 5:00 at the natural cannons 90%,
  Forges 73%, Gateways 50% (the pros 92%, 85%, 84%); cannons at 20:00 25.4 (28.1, the pros 13.8). Left: newer bases' cannons
  (0% at 8-12 minutes, the pros 25%: Gary-P's third Nexus comes later), the opening's Probes off their work, the cannon
  count.
- **Gary-P's buildings placed where the pros place them (2026-11-02, gp0.15dev; #36).** Probes lost to raids at 3-8
  minutes, re-simulated (a probe per raid on a Nexus: the Zerg's fighters within 8 tiles): the pros 0.9 a game in 60 PvZ
  games, Gary-P 5.1 in 48 (PD190a 9.9), Zergling raids 0.64 Probes each for the pros and 2.56 for Gary-P, Mutalisk raids
  1.3 and 2.8. The pros pull Probes against Zerglings (62% of raids) and have a cannon or two at every Nexus by the
  Mutalisks (none in 6% of the raids; Gary-P's none in 59%). Gary-P builds as many cannons as they do by 12:00, but every
  one in the main (the shared spot search put every building at the main's front): new, eval/placement.py measures where a
  race's buildings start, each by the base it stands nearest of all the player's by 12:00 and its side of it. The pros'
  PvZ opening is the forge-first wall at the natural (before 5:00 there: Forges 85%, Gateways 84%, cannons 92%, Pylons
  47%; Gary-P's 0), their later cannons at the main, the natural and newer bases (27/48/25% at 8-12 minutes), two in
  five by the mineral line. Option place (executor.py place, gary/protoss.py PLACE: the pros' table) draws each
  building's base and side from those shares, as the decoders draw the pros' timings; with it a building at a base with
  no town hall yet is built by a free Probe already there and its builder goes back to the main's minerals, a 2x2
  building packs without the walking gap where none with it is left (every powered spot at the natural failed the gap
  after 8:00), and a cannon finding no power where it was drawn calls the next Pylon there. Judged on fidelity
  (AGENTS.md), 16 PvZ games on PD190a's seeds (PL197a; PL192a-PL196a were its steps): before 5:00 at
  the natural Forges 79%, cannons 90%, Gateways 55%; cannons at 8-12 minutes 41/57/1% (PD190a 96/4/0); Probes lost to
  raids at 3-8 minutes 3.6 a game (9.9), Zergling raids 0.29 Probes each (5.28); Probes at 12:00 38.7 (35.8; without the
  natural's opening, PL192a, 45.4; the pros 46.2); won 2, ahead at 20:00 in 9 (3 and 5). Left: cannons by the mineral line
  (10%, the pros 40%) and at newer bases (1%, 25%), so Mutalisk raids still take 4.6 Probes each (the pros 1.3), and the
  opening's Probes off their work (3 or more at 3:00 in 47% of moments, the pros 11%: a new one walks from the main for
  most buildings, the pros keep one at the natural).
- **Where Gary-P's money goes, and a decided building counted as its own (2026-11-02, gt0.27dev, gz0.16dev, gp0.14dev;
  #36).** Gary-P's PvZ economy against the pros' per minute (PY188a, 48 games): it banks less than they do (12:00: 538
  minerals against 952), its Probes mine as much each (8 trips a worker-minute at 4-5 minutes, both, re-simulated), and
  the model's Probe odds in its own states are the pros' (0.15-0.28 against 0.20 at 6-10 minutes). It has fewer Probes
  (8:00: 36 against 41; 12:00: 40 against 46) for two reasons: its Nexuses idle more while the pros still add Probes
  (4-6 minutes 0.34 of the time against 0.22, 6-8 0.60 against 0.42), every decision waiting for its minerals, and it
  loses more (11 by 14:00 against 6.5, a few games' raids: in 52-65% of the deaths no fighter of its own within 8 tiles,
  in 2-3% a cannon). By style its key timings are the pros' (eval/style_adherence.py), but it built a second Stargate the
  pros don't (1.3-1.6 a game against 1.0) and Corsairs over theirs. The cause is in the inputs: the model was asked
  again while the first Stargate's Probe walked and waited for money, its decisions so far holding the Stargate and its
  own units none, a state the pros' data hardly has (their builder walks before the order and the building starts with
  it: 99 of 25,884 PvZ states at 3-8 minutes), where the model gave a second Stargate 0.11-0.28 (0.005 with the first
  among its own). Option pendown (gary/policy/macro.py pending_own) counts a decided building not started yet among its
  own units (its Drone gone for the Zerg), as the replays do; an input fix, so the three dev builds take it on the input
  check (gt1dev against gz1dev and gp1dev against gz1dev, no new difference). In 16 PvZ games paired on map and seed
  against gp0.13dev replayed (PD190a against BL191a): Stargates 1.2 (1.5), Corsairs at 12:00 4.2 (7.4), cannons the same
  (20:00: 22 against 24). Its Probes were fewer at 8:00 (-5.8, se 2.5), lost to Zergling raids at 4-8 minutes (162
  against 35 Probes in the 16 games; 6.1 more a game, se 3.8): which games the Zerg's dice raid differs between the
  runs, and in them four Zerglings at the natural take five Probes while its one Zealot is pulled back, no Probe pulled
  (no fight rules in gp1dev) and no cannon at that mineral line. Its early defense against raids is next.
- **Why Gary-P makes so many cannons, and refused buildings taken back (2026-11-02, gt0.26dev, gz0.15dev, gp0.13dev;
  #36).** Gary-P's PvZ cannons run over the pros' from 4:00 (12:00: 10.4 against 6.1; 20:00: 24.5 against 13.8), every one
  the dice's draw from the macro model's own odds (0.18 at 10-20 minutes, the pros' share 0.10). The model is calibrated on
  the pros' held-out states (0.090-0.117 against their 0.096-0.110), and more cannons in its history or its counts don't
  raise the next one's odds there (no loop as Gary-Z's drones had). So it is Gary's states: its macro inputs saved in three
  games and swapped group by group for the pros' mean show two causes. Minerals with no gas to spend them on (Backrooms:
  2,794 banked, 71 gas, one Assimilator 3:00-13:42, as its natural has no geyser and the third base came at 9:00), and a
  bug: a Cybernetics Core refused by the game at 3:44 (a Probe walking through its spot as the builder arrived) stayed in
  its decisions so far until builtcount's 60 s timeout, the model gave it 0.6% meanwhile and it never came (Colorless Fate:
  no Core by 16:00, 3,806 gas banked, only Zealots and cannons possible). A building placed that never started (refused
  at the spot, or its order lost: 13 a game in gp1dev) now leaves the decisions so far at once, as the replays count only
  buildings that started (executor.py release_reservations, macro.py build_released; every builtcount build, so the
  three dev builds). A plain fix, adopted on its check (tests/test_inputs.py, parity unchanged): in 8 PvZ games (RF189a
  against PY188a's same seed) refused tech buildings decided again after a median 33 s (62 s), others 12 s (21 s); the
  Colorless Fate game builds its Core at 3:45 and makes Dragoons and Corsairs. Cannons barely moved (20:00: 25.7 against
  27.3): the rest is the money the macro can't spend, which is next.
- **Pylons placed for room (2026-11-02, gp0.12dev and gp0.7; docs/RACES.md step 5, #36).** Gary-P built fewer Gateways
  than the pros (PvZ 6.3 at 20:00, the pros 9.1; PvT 6.7, 11.6) with more Pylons (supply 209 at 20:00 in PvZ, the pros
  182) and cannons (20 against 14). The records said why: 17 Gateways and 17 cannons a game dropped, "no spot for it"
  (rounds ST186a and SV187a), and each dropped decision went back to the dice, more often a cannon or a Pylon. Each
  Pylon went to the free spot nearest its base's anchor, inside the last ones' fields: in one PvZ game 7 Pylons within
  6 tiles of each other at 7:00, the map with 18 Gateway spots by the game's check and one with room to walk around it.
  A Pylon now goes to the nearest spot, at its base or another of Gary's, whose field (OpenBW's psi field mask)
  powers half a field (64 tiles) of free buildable ground no other Pylon powers; else the nearest as before (24 tiles
  was too few: two tiles from the last one passed). A fix of the hands, judged on its check, 48 games a matchup:
  Gateways dropped for no spot 914 to 221 in PvZ (PY188a against ST186a), 692 to 147 in PvT (PT188a against SV187a);
  Gateways at 20:00 PvZ 7.5, PvT 8.7 (PvT 7.9 at 12:00, the pros 7.2); supply at 20:00 PvZ 183, the pros' 182 (PvT 166,
  the pros 190); won 11 lost 1 in PvZ (5 and 1), PvT 4 and 9 (2 and 11); paired +0.005 +- 0.110 and +0.005 +- 0.116.
  What the drops hid shows now: cannons, the model's own odds no longer cut by failures, at 20:00 PvZ 24.5 (20.2, the
  pros 13.8) and PvT 10.7 (7.5, 7.0); Probes decided fewer without the drops' re-rolls (PvZ 10-15 minutes 8.8 a game,
  16.6 before; workers at 16:00 PvZ 43.8, the pros 48.4); the PvZ gap at 0-5 minutes further (+0.033 [+0.003,
  +0.092]), its second Pylon now away from the first. Next in the unit mix: the cannons' odds (the PvZ model gives them
  0.13-0.22 at 10-20 minutes).
- **Psionic Storms as the pros cast them (2026-11-01, gp0.11dev, option storm; docs/RACES.md step 5, #4, #36).** Gary-P
  researched Psionic Storm in three quarters of its games and never cast one. A spell is now an entry of a table
  (gary/policy/cast.py SPELLS: the caster, the order, the energy, the area), with two models learned from the pros'
  casts (ingest/cast_dataset.py: the re-simulator's orders give each cast's clicks and point, the game stepped in
  OpenBW gives which caster lost the energy; 1,200 PvZ, PvT and PvP games, 10,273 storms in 646). When: each Templar
  with the energy in a fight, every half second, P(the pro casts with it within a second), trees, test AUC 0.83, its
  odds calibrated (mean 0.074, the casts 0.069). Where: the visible enemy units within reach as candidate spots, a
  small network's score and a softmax over a cast's spots (trees on each spot alone 0.18 top-1, the softmax 0.25, the
  plain most-supply ranking 0.21, random 0.14); its spots hit what the pros' do (enemy supply 8.0 against 7.4, own
  units 0.13 against 0.21; the plain ranking 10.0 and 0.06). Enemy HP isn't an input: the game shows it only for a
  unit selected. Gary's fight layer carries them out (fight.py CastRule, a decoder: the Templar selected alone, its
  key and a click; a `hands:` lease while it walks). The decoder in three PvZ rounds against gz1dev, storms a game by
  15:00 and 20:00 (the pros 5.9 and 10.9, in 84% of games): a threshold 1.8 and 3.6 (ST184a: Gary's thinner fights
  score moderate odds that never pass it); a draw at the odds each fight turn 3.0 and 5.2 (ST185a: the fight's turns
  come when the hands are free, about one half-second in two); a draw at the odds over the time since the Templar's
  last draw 3.9 and 7.3, in 88% of games (ST186a), 90% of decisions landing. What's left is the unit mix: Gary-P has
  3.3 and 4.2 High Templar at 16 and 20 minutes, the pros 4.1 and 6.9, so a Templar storms about as often as theirs.
  Its spots are thinner (enemy supply 4.7, the pros' 6.1; own 0.35 and 0.25). PvT against gt1dev (SV187a): storms in
  73% of games, 0.7 and 3.2 (the pros 46%, 1.2, 3.5). Paired, no measurable difference: PvZ against ZB184a (gp0.10dev)
  -0.026 +- 0.066, PvT against KP183a -0.005 +- 0.037. Adopted in gp1dev on fidelity; ST186a and SV187a are gp0.11dev's
  PvZ and PvT baselines. On the way: the army layer's draws were never seeded per game (#64).
- **The Protoss pros' key layout (2026-11-01, gp0.10dev; docs/RACES.md step 5, #36).** Gary-P's keys were the other
  races' defaults: the army on 1-3, Nexuses on 4-5, production on 6-9. The Protoss pros' hotkeys
  (ingest/hotkey_dataset.py, 100 modern games each of PvT and PvZ, recalls a minute after 5:00 by what the key held):
  the army on 1-4 (PvT 19, 13, 10, 7; PvZ 21, 16, 11, 5), Gateways on 5-8 (PvT 8.3, 4.9, 2.2, 0.7; PvZ 7.3, 5.0, 2.7,
  1.0), a Nexus seldom on a key after 5:00; 4 army keys, 5.9 (PvT) and 8.7 (PvZ) army assigns and 45 and 43 recalls a
  minute, groups of 3 and 5 (Shuttles 30% of PvT assigns, Corsairs 19% and Zealots 19% of PvZ's). The layout is the
  grouping's race table (grouping.py LAYOUTS: army 1-4, production 5-8, a Nexus on 9). Judged on fidelity (a layout
  isn't expected to move 96 paired games' 0.08; the Terran's 3 keys against 4 made no difference, GT3a): PvT against
  gt1dev (KP183a), 4 army keys in use (3 before, pros 4), 2.5 assigns and 3.5 recalls a minute (2.0 and 3.7; recalls
  are orders given per key, a learned layer's, as for the Terran), groups of 3 (Dragoons 54%, Zealots 25%, High
  Templar 10%, Reavers 8%: no Shuttle or Corsair on a key, as none is moved yet). Won 3 lost 13 of 48 (BV179a,
  gp0.7dev: 5 and 9; paired over the three changes since, BV179a +0.052 +- 0.127, the gap no window apart). KP183a is
  gp0.10dev's PvT baseline; AR182a (PvZ) is stale for the layout.
- **Archons merged as the pros merge them (2026-11-01, gp0.9dev, option archons; docs/RACES.md step 5, #36).** Gary-P
  made High Templar at the pros' rate and merged none: a merge wasn't among the macro model's decisions. The
  re-simulator now emits accepted merge orders and a start event when Templar become an Archon (a Templar's own unit
  changes type, which its tracker reported only out of eggs); the macro dataset makes each Archon begun a train
  decision, timed at its player's first merge order since the last one formed (spam once, one order on four Templar
  two). PvT, PvZ and PvP rebuilt (7,787 games): an Archon in 38% of the Protoss players' PvZ games, 14% PvT, 10% PvP.
  P_all_v2arch held out 47.8% top-1 against P_all_v2all's 47.5% on the same samples. The executor merges the nearest
  two Templar (the least energy breaking ties), selected exactly, T pressed, held by a `hands:` lease above the
  fight's; a merge whose Templar aren't merging 2 s after the key is taken back from the decisions so far. Three
  48-game PvZ rounds against gz1dev found the leaks: in AR180a 178 of 213 merges formed, the army re-ordering pairs a
  second after the key (it reads no leases), so army and fight orders now leave such units out of their lists and
  take them out of a box or key's selection by their portraits; pairs far apart walked past the hold (nearest pairs
  now, 30 s); a role-model order decided before the key took the pair after it. AR182a: 279 of 303 formed, Archons
  at 12, 16 and 20 minutes 0.2, 0.6 and 1.3 a game, in 13%, 35% and 55% of games (the pros 0.1, 0.4, 1.0; 11%, 24%,
  44%), High Templar 4.2 alive at 20:00 (5.6 before, pros 6.9); won 10 lost 0 (BZ179a 9 and 3). Adopted in gp1dev on
  fidelity; AR182a is gp0.9dev's PvZ baseline, BV179 stale for PvT. The Protoss critics trained again for its macro
  features (374); the PvZ one is less safe for a gg (#62): of its held-out decided games read at 10% or less for a
  minute the Protoss won 3 of 14 after (0-5% before). The High Templar still cast no storms (#4).
- **The Protoss's Reavers and Carriers armed (2026-11-01, gp0.6, gp0.8dev; docs/RACES.md step 5, #36).** Step 5 began
  with Gary-P's unit counts against the modern pros' (the league's rows, BV179 and BZ179, against the cached pro rows):
  it makes High Templar as the pros do (PvZ 5.6 at 20:00, pros 6.9) and merges none (the pros have an Archon in 44% of
  PvZ games by then), Shuttles as often (PvT 49-65% of games), Reavers more (PvT 39% at 12:00, pros 29%), and one
  Odyssey game made 13 Carriers. A Reaver or Carrier is built empty (OpenBW sets its Scarabs and Interceptors to none)
  and nothing in Gary trained them, so every one Gary-P made never fired. A plain bug, adopted on its check: the
  environment shows a unit's ammunition (`ammo`, `ammo_max`), and the hands keep them full (executor.rearm, the race's
  ammo table: those of a type short and building none selected together, R, as a player does; no lease taken, the
  unit's order stands). On KnockOut seed 4004 the Reavers sat at 5 of 5 from 8:00, fired and were refilled. Parity's
  PvT game changed, the other matchups' did not. The Protoss baselines (BV179, BZ179) are stale for gp0.8dev.
- **A critic per matchup (2026-11-01; docs/RACES.md step 4, #62).** train/value.py was TvZ's: it now trains any
  matchup and race, from the matchup's pros and its league games (both sides in a mirror, deaths valued for every race),
  on a belief model of the matchup (train/belief.py, trained for PvT, PvZ, PvP, TvT and ZvZ: the enemy army's supply
  off by 1-5 at 3-10 minutes, 6-16 at 10-15, as TvZ's). Two bugs found on the way: in a mirror both players took one
  row's result (the pros' win AUC 0.50), and old rounds' manifests with options since removed stopped the PvT and PvZ
  runs. Held out, the win AUC on the pros' games 0.61-0.69 and on Gary's 0.84-0.92 (TvZ's 0.66 and 0.86-0.92, its two
  critics trained again on the rounds since 2026-10-29: the Oct 28 ones read the Terran at 0.50-0.65 in games it won
  26%). tests/test_value.py reads every critic from its dev build in play. eval/critic_gg.py, #62's check before a gg
  plays: on decided games the odds read at 0.9 or more came true 96-100%, at 0.1 or less 0-5%; the games read at or
  under 20% for a minute were won after in 0-12% of the decided ones, at 10% in 0-5% (TvZ 0 of 24 and 0 of 8), but most
  such games went to 30:00 (PvZ, the Protoss read: 155 of 170), so the winner rarely finishes. In between the odds lean
  to the pros' even games: where Gary's matchup isn't even (TvZ, Gary-T won 8 of its 32 decided held-out games) the
  middle reads 0.5-0.65 for a side that won 31%.
- **The fight rules for any race, measured (2026-10-31, option fightrules; docs/RACES.md step 3; not adopted).** The
  Terran's pull (workers against an attack on a base, 3 per enemy, ground only, up to 8 enemies) and reinforce (new
  units sent to a fight at home) now run in any race's fight layer, the Zerg's provider too (its `before` and
  `in_fight` rules), with one list of flyers for every race (gary/races.py FLYERS). On the check game both fire for
  both races (the Zerg pulled 10 times and reinforced 11). Each over 96 paired games against fresh baselines (BT179,
  BZ179, BV179, which replace the stale ones): TvZ, gz1dev with them against gt1dev, the Zerg's score +0.010 [-0.039,
  +0.060], the fight gap +0.014 [-0.023, +0.052]; PvZ, gp1dev with them against gz1dev, +0.016 [-0.034, +0.065], the
  fight gap -0.058 [-0.104, -0.005] nearer (5-15 minutes); PvT against gt1dev, +0.005 [-0.036, +0.047], the fight gap
  +0.030 [-0.046, +0.142]. No measurable difference in games and one fight gap of three just nearer: stop-gaps that make
  no measurable difference go (AGENTS.md), so the dev builds stay without them and the option stays. This says nothing
  of the Terran's own rules: they were written for its bio and bunkers, and no learned layer has an output for their
  jobs, so off they'd only show a Gary that never pulls, loads or scans; their stop-gap entries (AGENTS.md) say what
  must own each job first. At 96 paired games the intervals were about +-0.05 (a detectable effect about 0.08): rules
  worth less were never going to show.
- **Decisions that never reached the game taken back (2026-10-31, every build: gt1 gt0.11, gz1 gz0.4, gp1 gp0.5, gt1dev
  gt0.25dev, gz1dev gz0.14dev, gp1dev gp0.7dev; #47).** The macro model's decisions so far are noted when it decides;
  the replays count the production commands given. On the input check's game the Terran's Marines decided ran 7 over
  its replay's by 9:00 (the decided block off at 57% of the moments) and the Zerg's Mutalisks 4 over. Three leaks: a
  unit waiting for its building dropped after 30 s (3 Marines, 2 SCVs), a train key the hands didn't give for want of
  APM, which ended the task and lost the decision (the other 4 Marines), and keys the game refused (4 of 17 Mutalisk
  morphs, each sent a second after another). Each is now taken back (the interface keeps what the game made of each
  production command, the executor matches them to the decisions' keys; a refused research or upgrade is no longer
  counted as done), and a key the hands didn't give is given again. The decided block is now checked in
  tests/test_inputs.py rather than skipped as intended (gz1's pros' history excepted): the Terran off at 5% of the
  moments, the Zerg at 0%. Plain fixes, adopted on the check (AGENTS.md); every build's games change (parity
  recorded again), so every baseline is to be replayed.
- **The decisions so far counted the same for every race (2026-10-31, gz1dev gz0.13dev, gp1dev gp0.6dev).** builtcount
  (gt1dev's: the buildings among the macro model's decisions so far as the replays count them, every building that
  started, a decided one that never did taken back) for the Zerg and the Protoss. On gp1dev it first counted 2.3 Pylons
  under the replay's and a Gateway, Forge and cannon under, a bug: the tracker's copy that gaswaits notes its waiting
  decisions on for the gas head shared the live tracker's pending list, so a Pylon decided once was pending three times
  and each extra taken back (gaswaits is the Zerg's and the Protoss's, builtcount the Terran's, so no build had both).
  Fixed (MacroTracker.copy), the Protoss's counts are the replay's as without it (every building it decided started,
  through the input check's 9 minutes) and the Zerg's nearer (the Spire and Mutalisks decided no longer +0.37 each over
  the replay's). Adopted on the input check, without rounds: an input counted as the data counts it is the dev builds'
  rule, and a model playing worse with it was leaning on the wrong count, to be looked into, not kept. The baselines for
  the next changes are to be replayed. (In the same check the Terran's Marines decided are up to 7 over its replay's,
  57% of the moments: #47, fixed in the entry above.)
- **One macro decoder: what carries between races (2026-10-31, gp1dev gp0.5dev; docs/RACES.md step 2).** Each race's
  decoder differs; each difference was tried on the other races, 96 paired games against gz1dev (PvZ against DZ173a+b,
  TvZ against HO172a+b). The Zerg's rules for the Terran and the Protoss (zdecoder: pace, hold and the 5% floor while a
  decision waits, in place of the under-half rule; ZP174a+b, ZT174a+b): PvZ -0.086 +- 0.061, TvZ -0.159 +- 0.079, the
  macro gap further at 5-25 minutes in both. Pace looks at the model when its timing head says the pros' next decision
  comes: a third fewer decisions at 5-20 minutes (the Terran 163 a game, 235 without; the Protoss 203, 266), the bank up
  (the Terran's 2,631 minerals at 10-20 minutes, 1,834) and the army down (33 supply, 45): the pros' wait follows a
  larva burst for the Zerg, one unit otherwise. Without pace (holdwait; HP175a+b, HT175a+b): PvZ -0.055 +- 0.065, TvZ
  +0.070 +- 0.095, the macro gap further at 5-10 minutes in both (+0.062 [+0.035, +0.083], +0.071 [+0.046, +0.085]): the
  5% floor spent the money while a Probe waited for its Nexus (26 workers at 5-10 minutes, 31 without, the pros 36).
  The under-half rule keeps a busy building's favorite; the Zerg's rules are the larvae's, and stay its own. The other
  way, the Terran's queue in the building (gamequeue: the model's units trained into a busy building's queue two deep
  and paid for; train_depth now in the shared executor, the Protoss's read it) for the Protoss (QP176a+b): +0.023 +-
  0.065, the macro gap nearer at 0-5 (-0.028 [-0.037, -0.002]) and 5-10 minutes (-0.024 [-0.044, -0.001]); at 10-20
  minutes workers 46.7 (43.6, the pros 46.4), army supply 44.2 (40.6, 53.3), Dragoons 6.7 (5.7, 9.2). Adopted in gp1dev
  (gp0.5dev).
- **The Protoss's dev build (2026-10-30, gp1dev gp0.4dev).** gp1 without the stop-gaps over its learned layers
  (unscripted: the hunt, a Pylon ahead of production) and its army on control groups by type, keys 1-3, so each race
  now has a playing build and a dev build (docs/RACES.md: what still differs between them). 96 paired games each
  against gp1: PvT against gt1dev (DV173a+b against AV171a+b) -0.029 +- 0.096, the Protoss's gap -0.024 [-0.076,
  +0.020]; PvZ against gz1dev (DZ173a+b against new baselines BZ173a+b, gz1dev having changed) -0.068 +- 0.065, the gap
  -0.021 [-0.060, +0.018] but further at 10-30 minutes (+0.034 to +0.056); PvP against gp1 (DP173a+b against BP173a+b,
  AP171a's opponent was gp0.3) -0.076 +- 0.101, +0.014 [-0.053, +0.057]. It decides fewer army units: Dragoons by
  20:00 21 a game in PvZ (gp1 34; the pros keep 9 standing at 10-20 minutes, gp1 9.2, gp1dev 5.7), Zealots in PvT 31
  (46), and more Pylons (PvT 32 against 29, PvZ 28 against 26) and, in PvZ, cannons (34 against 27; standing at 10-20
  minutes 12.8, gp1 9.5, the pros 7.3); supply-blocked at 20-30 minutes 3.1% of the time in PvZ (gp1 0.1%, the pros
  4.7%). The likeliest cause, untested: the Pylons now all the model's decisions, at the units' expense. Its control
  groups in PvT (ingest/hotkey_dataset.py, 100 modern games of the pros): 3 army keys, 2.0 assigns and 3.7 recalls a
  minute (the Protoss pros 4, 5.9 and 44.6; gp1 none); 30% of the pros' assigns are Shuttles, which it doesn't use.
- **Every matchup's styles, the mirrors' fight models and their judging (2026-10-28, #54, #36).** One Zerg macro model
  for TvZ, PvZ and ZvZ (option zall, Z_all_v2gas: modern held-out non-routine top-1 TvZ 0.489 against Z_TvZ_v2gas's
  0.481, PvZ 0.556 against its own 0.530, ZvZ 0.637 against 0.635) in 96 paired TvZ games against gz0.10dev (ZA167a+b
  against ZB167a+b): the Zerg's score -0.078 +- 0.076, its gap +0.051 [-0.020, +0.125] (15-20 minutes +0.094 [+0.036,
  +0.123] further), macro features even; it plays the style told more (47% of games against 40%: style 0 81% (56%),
  style 2 69% (19%)) and banks less gas at 10-20 minutes (1,189, gz0.10dev 1,357, pros 961), but makes more lurkers (7.3,
  5.7, pros 2.7), scourge and spores. PvZ (48, PA167a against PZ167a): -0.057 +- 0.143, gap +0.013. Not adopted. The
  missing styles (taxonomy/label_all.py, plans by the first buildings, as the Protoss's): the Terran in PvT (ids 20-30)
  and TvT (40-48) by its opening and tech by 8:00 (factory first, three factories leads both), the Zerg in PvZ (20-29:
  pool first, 3 hatcheries, spire first 45%) and ZvZ (40-49, 9 pool and 12 pool apart), the Protoss in PvP (40-47);
  each race's model retrained with them (option allstyles: T_all_v2all, P_all_v2all, Z_all_v2all; per matchup within
  0.006 of the v2gas models, ZvZ +0.014). Fixed on the way: the style roll crashed on a catalogue its model didn't
  know (all weights 0) and could roll another matchup's ids or "other" and "undecided" (gz1's TvZ seed 4005 now rolls
  style 6, was 8: parity recorded); the pros' history per style (train/macro_history.py) was indexed by position, not
  style id, and built from the index's styles, not the catalogue the model learned (--styles v2, tables ..._v2, read
  with the manifest's history_styles). The mirrors' fight models (ingest/response_dataset.py, the player picked by
  name: in a mirror the town hall's owner was either): TvT accuracy 0.683 (siege and mines learned), ZvZ 0.672, PvP
  0.743 ("other" 2.2%, 0.9%, 4.6%), option mirrorroles (the Terran's against a Terran, with modedice). Mirrors can be
  judged now: eval.league plays them, the sides "A" and "B" by slot order in the rows, the gap and the attention
  features (eval/humanlike.py nth, eval/attention.py), eval/gap_windows.py --side A/B, the pros' mirror rows both
  players of a game (half the games).
- **The Terran's siege and mines in PvT (2026-10-28, #60, gt0.22dev).** The PvT Terran pros' "other" role (28% of their
  labels) was mostly orders the labeller didn't know: a tank's or goliath's turret firing (StayInRange, WatchTarget on its
  body), a medic healing, a right-click on a friend, and the modes. Relabelled (eval/micro_roles.py): those are fire and
  move, and sieging, unsieging and laying a mine roles of their own (the slice where the order starts; ingest/role_dataset.py),
  "other" 0.5%. The hands for them: the Terran's modes a race table (gary/terran.py MODES: types, tech, research time, order,
  uses), the siege and tank-mode keys (gary/interface.py), a mine on the ground beside the Vulture, a sieged tank unsieged
  before a move (gary/agent/motor.py; openbw drops a move given to a sieged tank), sieged tanks counted as tanks
  (race in_mode). Gary had no siege at all before this (the issue thought it a rule). The relabelled model (accuracy 0.693)
  with its likeliest roles, 96 paired games against gt0.21dev (PV165a+b against PV164a+b): the Protoss's score -0.049 +-
  0.096, the fight gap -0.002 [-0.072, +0.057] (10-15 minutes -0.121 [-0.236, -0.004]), but 0.4 mines a game: in play a
  Vulture's mine odds averaged 1.7% over 2,079 turns after Spider Mines, never its likeliest, their sum 36. So the modes
  are drawn by their odds, the rest still the likeliest (modedice, a decoder): against the likeliest (PV166a+b against
  PV165a+b) +0.039 +- 0.082, the fight gap -0.112 [-0.168, -0.040] nearer (10-15 minutes -0.112, 20-25 -0.105), the whole
  gap -0.043 [-0.095, +0.003]. By 20:00 (16 games each, the replays' unit types; pros: 8 modern PvT games with tanks)
  sieges 101 (likeliest 27, pros 52), unsieges 86 (20, 34), mines 17 (0.2, 114), its tanks sieged 21% of their time
  (10%, 47%). Left: the modes held as long as the pros hold them (Gary's tanks toggle twice as often and sit sieged half
  as long), most of the pros' mines are laid outside the fights the response datasets sample, and Spider Mines comes
  at 8:36 (pros 4:36 in 92% of games; Siege Mode on time, 6:12 against 6:18) (#61).
- **Dice in gt1dev, the hunt model in games, gz1dev (2026-10-24).** Dice over 96 paired games (DC100a+b against DV90a+b):
  lost 18 (29), +0.058 +- 0.083, the gap -0.073 (-0.096 to -0.035), macro -0.105 (-0.143 to -0.049): adopted, gt1dev
  gt0.11dev. The hunt model (cmhunt, HM100a) against its control (cmv5, HC100a), both gt0.10dev: paired -0.005 +-
  0.101, but won 8 (3) with T ahead at 30:00 in 7 (10): of the games it led it finished 8 of 15, the control 3 of
  13; the gap -0.047 (-0.075 to -0.010) nearer the pros. It copied the hunt's attacks into sunkens too (0.51 of its
  commit engages, the control's 0.35, lost / killed 51.6 / 60.1 a game against 38.9 / 45.2), so a second model
  imitates only the hunt's undefended targets (cmhuntu, --rule-undefended: 401 of 644 labels; where they act it
  engages 0.50, the target in its five likeliest 0.95). gz1dev gz0.2dev: gz1 without join, sweep, press, the hunt,
  the caps, the bank escape and overlords ahead (unscripted for both races; its overlord posts and mutalisk raid
  kept, no model moves those units, and the decoders: without the tech floor dice drew a Lair and a Hydralisk Den on
  8 drones); one game: 14 drones at 7:00 (gz1 22).
- **The static guard as a nudge (gt1 gt0.10, 2026-10-23).** A spot the group doesn't outweigh 1.5 times keeps
  (the group / 1.5 times its defense) squared of its odds instead of none (option softguard): 96 paired games
  against the veto (SG80a+b against ND70a+b) better in 4, worse in 9, -0.016 +- 0.035, the gap +0.001: no
  measurable difference, so the veto goes. The hunt's labels: gt1dev runs it in advice mode (huntadvice; play
  unchanged, its decisions in the records), army dataset v5 has its inputs (enemy buildings known still standing,
  cells unseen), train/commit.py --rule-labels imitates it. A stop-gap is imitated (the rule labelling the model's own states) where the
  pros' data lacks the behaviour, the model has the rule's inputs and can express its action: the hunt first (pros
  leave at GG, so their replays hardly show a game finished), once the commit model sees which enemy buildings are
  gone and which bases weren't seen lately.
- **Three macro rules off, and why two of them still help (2026-10-23).** 48 games each against gt1 (Q60a: won 30
  lost 5, gap 0.28). The pros' caps off (NC70a): won 22 lost 10, paired -0.109 +- 0.152, the macro gap +0.070
  [+0.013, +0.125]. The SCV saturation cap off (NS70a): won 24 lost 4, -0.047 +- 0.102, the gap +0.041 [+0.007,
  +0.076]. Depots ahead off (ND70a): won 31 lost 8, -0.021 +- 0.129, the gap -0.029 [-0.060, +0.004], a close call:
  its second 48 on seeds 4010 (ND70b against Q70b): over 96 paired games no measurable difference (won 49 lost 18
  against 50 and 16, paired -0.018 +- 0.101, the gap -0.013, -0.040 to +0.012, macro -0.017, -0.057 to +0.017), blocked
  at 5-10 minutes 14% of the time (pros 9%, with the rule 2%), so the rule goes: gt1 gt0.8, gt1dev gt0.9dev (Gary-Z's
  overlords ahead stay until measured). The review of the two that help: with the caps off, turrets at
  10-20 minutes 16.4 (pros 7.1, gt1 9.2), medics 1.3 (4.4); with the SCV cap off, workers 48.6 (42.4, gt1 39.0). Gary
  takes 18 macro decisions a minute at 5-20 minutes, the pros' production commands 20 (200 modern games), so the
  rate isn't it. The decoder is: of the 1,174 turrets, 677 were picked while the model's favorite, a Marine, waited
  for Barracks already holding their one queued unit, 329 because they had half its odds and 341 only because the
  bank was over 400; of the 2,206 SCVs, 1,335 the same way. A pro whose next action is a Marine queues it in the
  building. The caps clean up after the decoder's substitutions, so the substitutions go first: options nobank
  (the bank escape off, now a registered stop-gap) and qdepth2 (two of the model's units queued per producer).
- **Baselines and the promotion check (2026-10-23 morning).** gt1 gt0.6 (B60a+b, seeds 4004-4009 and 4010-4015,
  against gz0.2): won 49 lost 10. gt1dev gt0.7dev (D70a+b): won 48 lost 13. Paired: gt1dev better in 21, worse in 24
  (-0.018 +- 0.063); the gap +0.010 (-0.016 to +0.040), the fight features nearer the pros (-0.039, -0.064 to -0.009),
  the macro further (+0.043, +0.003 to +0.088). gt1dev doesn't beat gt1: gt1 stays what plays. These four rounds are
  the baselines for the next changes to either.
- **Rules for learning beyond imitation (2026-10-22):** docs/SELF_PLAY.md, from an outside review of the RL
  results above checked against this file: the pipe check, the model owning the decision, branches locked by the
  pros' hold lengths, the minimum detectable effect before a gate, counterfactual learning offline; the league
  loop's PPO paused.
- **The roles RL: what success is, written before it starts (2026-10-21).** Reinforcement learning of the roles model
  (gt1's fight before contact) from the model that can re-order (option refresh), with Gary's own order budget from
  the arbiter during the episode as its budget input (not the pros' rate) and a drift penalty to the imitation
  policy, on the train split of the state-selected suite (eval/scenario_kinds.py: attacks, mixed fights,
  outnumbered units, harassment, from whole modern games). Its gates, in order; a gate failed ends the run's
  claim there:
  1. the policy moved off its starting model (its decisions on the held-out suite differ, by KL and by role
     shares);
  2. the attention numbers moved toward the pros' without passing them: commands into the fight per
     fight-minute (gt1 45, pros 160) and the share of units reached (33%, pros 60%);
  3. net value on the held-out state-selected suite, paired against the starting model;
  4. 96 paired games on the ladder maps (the gap per window with its spread), the macro side of the gap watched
     (more hands in fights can starve production).
  The stop rule: if it doesn't move off its start after the planned compute, the next step is a dedicated offset
  head imitated from the pros' re-issues (where a re-issued order goes), imitation again, not more RL.
  The planned compute: 60 rounds of 32 training scenarios x 8 plays (362 training scenarios, 35 kept out for
  validation). A first run started with RoleAhead (the hand rules in contact: the trained weights never reached
  most fight commands) and was stopped at round 37 (validation -223, -191, -227, -269; KL to the start 0.038);
  it doesn't count. The episodes and the 96 games play with the model deciding in contact too (option
  incontact: roles.py learned/v1 with draw, refresh and the RL log).
  Before a run, the pipe check (train/roles_rl.py --pipe 10: the start model against itself with +2 on the move
  roles' logits, refresh on, 10 held-out scenarios over the kinds, 4 plays each): move decisions 13.9% -> 54.2%,
  but commands a minute 60.0 -> 62.9, units reached 67% -> 61%, net -65 -> -344. The decisions reach the fight
  (which units move), not its volume: the fight layer takes a turn every 12 frames and gives one group order of
  one role a turn, and the next turn waits for the hands to carry it out; 42 of 90 possible turns in 45 s, 72%
  of them giving an order (pushed: 35 turns, 90%). The pipe is closed for commands and reach: the run waits.
  Opening it (2026-10-22), in order. (1) Cheaper orders, control groups by type with recalls (grouping on, the
  Terran's 4 army keys, keys adopted at the takeover): start 57.6 commands a minute, 66% reached, pushed 62.3 and
  61%; a probe of the half-second slots (10 scenarios): a fight turn 42%, no fight 29%, actions pending 12%, a
  build 8%, the last fight order still being given 5%. Recalls are rarer than first counted: 7.4 a minute in a
  14-minute game (the earlier 42 counted key 4, then also the Command Center's); an order seldom covers a whole
  key. (2) Several orders a turn (option batch: up to 4, a group per role by the same priority, given one after
  another as the hands come free, production's turn after the batch): start 63.7 and 68%, pushed 74.1 and 67%
  (with grouping; without it 65.2 / 70% and 74.0 / 67%): the push moves commands 16% (5% before), not reach.
  The turn is no longer the cap: 0.93 orders decided a turn (pushed 1.21) with room for 4, the APM bucket full at
  almost every order (none under one token), 14-20 queued orders dropped stale in 10 scenarios. What caps it now is
  what the decisions mean: keep gives no order, fire or close in to a unit already attacking gives none, and a
  re-issue (the pros' same order with the target moved, half their fight commands) exists only for moves, by
  refresh. On the full suite (79, 8 draws): the model deciding in contact (incontact) +47 against RoleAhead's +141
  (paired -95, -179 to -10); with batch +93 (+48 over incontact, +5 to +94). Reach didn't move: the run waits.
- **Tried the same night, not adopted (48 games each, against G11/G13):** gz1+floor (no commitment drawn under 15%,
  as Gary-T's): Gary-T won 24 (19); gz1+noalarm again on the new economy: the Zerg won 2 (5) but was ahead at
  the limit in 6 (3), a wash; for Gary-T, a decoder floor down to 1% while 1,500 minerals float (`spend`): the
  same results, the bank at 20:00 1,797 to 2,713. Gary-T floats from 15:00 because its favorite, Marine, is
  at the pros' cap for the minute and nothing else is over 5%; it leads 18-19 of 48 games at 20:00 without
  finishing them: the army's decisions, not money (human game 4's item 1). gz1 loses its zerglings two at a
  time to groups of seven (42 a game by 12:00, mostly at 9-11 minutes), with zergling speed at 3:48: a matter
  for the fight and army layers.
- **Next for Zerg:** the remaining opening gap (natural at 1:53 to the pros' 1:38, the first gas late at
  2:27 to their 2:00, zerglings 2.5x the pros' by 7:00 and mutalisks a third); finishing games it leads;
  late-game spending.
- **Next:** human game 4's list (above), starting with the attack's execution. After the refactor, human game 4's list
  (above), in this order; the workers' part is done (workers off their work, the main's miners drawn under
  mutalisks):
  1. the attack's execution: medics with the bio, no attack-move into sunkens, a regroup in front of the
     natural, a retreat when hit, called off when outnumbered; plans that adapt to what is seen. Measured
     (eval/attacks.py, 2026-10-20): against gz1 the medics come along and losing attacks are called off as
     the pros' are; the trickle (4x the pros') and attacks into sunkens (38% to 28%) remain. Finishing games:
     the hunt in gt0.2 (below);
  2. SCVs pulled into fights (3 pulls at 7:47-7:53) and SCVs and marines that felt AFK against the early
     zerglings;
  3. micro of single units in a group, not only group orders. Measured 2026-10-21: in fights Gary-T gives single-unit
     orders as often as pros (20-24 a fight-minute, pros 19.4; human game 4 too), orders per fighter per minute
     match theirs in every window and its units don't stand under fire: the hands aren't the gap ("none per unit"
     came from a whole-game APM breakdown). What is off is which unit does what, the roles model's (learned);
     one order a fight turn left 34-41% of its per-unit moves undone. Letting a turn give more orders whenever the
     hands were free again (most urgent first, dropped at the next turn): 96 paired games, won 55 (57), lost 10
     (8), the gap unchanged, fight commands a minute 52.8 (57.7), 2,400-3,800 orders a round left at the turn's
     end: the hands have no room in fights (camera, macro, the army layer share them). Deleted. Where the room
     goes: 1.54 selection actions per order in fights to the pros' 1.14 (first 10 minutes, 100 modern pro games
     against 48 of gt1); the pros' selections are 71% control-group recalls, Gary-T's 62% drag boxes and 14% clicks,
     19% recalls. Next for the hands: the army kept on control groups (the pros' habits, from their commands);
  4. turrets overbuilt (16) at the army's cost;
  5. vision: mutalisks hiding behind the natural's cliff (a scan or a floating building), Comsat energy
     kept for lurkers (the hold-position trick at 14:40), Science Vessels;
  6. the late game: expansions past the natural, hunting the Zerg's expansions, tech;
  6b. overlords: Gary-T leaves out-of-position overlords alone even when they are free kills (its marines shoot
     one a few times, then wander off); a Terran hunts them early with one or two marines, a supply block for
     the Zerg (the user, after human game 4). Done as option `lords` (army_rules.py LordHunt, 2026-10-20): the
     two nearest free marines hunt an overlord with nothing guarding it; overlords killed by 8:00 8 -> 21 in 16
     games with no more marines lost, and in 48 games against gz1 Gary-T won 21 (19), lost 3 (5). In the default,
     gt1 since (below);
  7. building placement (packed depots, room to build and move; a later phase in docs/REFACTOR.md).

### Between v0.16 and v0.22 (2026-10-10 to 10-14): the belief model and other experiments

- **What it is:** a learned estimate of the enemy's army from what the player has seen of it
  (`train/belief.py`; the first piece of the opponent model, ARCHITECTURE.md §6.9). Inputs: game
  time, each enemy type in sight now and the most at once over the last 30 s, 90 s, 3 min and
  ever, seconds since an enemy army unit was in sight, own supply and workers. Outputs: the enemy's
  counts of each army type, workers and town halls (unbiased expectations) and its army supply's
  median and 80th percentile. Trained on the macro training set (every second of 14,130 pro TvZ
  games: both players' real units and what each could see), Terran's point of view.
- **Why:** the army model's fight estimate knows only the enemy army seen lately, so it takes
  the fog for empty (on Python, 8 units walked out into 14 zerglings nobody had seen: +1%).
- **Results (held-out games, the Zerg's army supply):** off by 5.3 on average against 6.5 for
  "what was in sight over the last 3 minutes" (about what the fight estimate uses) and 7.1 for
  "the average for the game time"; the Zerg has 8+ supply more than believed in 11.9% of samples
  (15.9%), at 6-10 min 8.0% (15.2%); with the 80th percentile, 4.0% (6-10 min 1.9%), believing 5
  supply more than there is on average.
- **First use, not adopted:** groups the army model sends away from home hold when the belief's
  likely enemy army (80th percentile; less what was seen in 3 minutes, or all of it) outweighs
  them (`gary/policy/belief.py` keeps the same inputs during play; options `belief`,
  `belief_total`). Replayed pros on three maps lost 12 and 13 of 144 (v0.17 11), holding 637 and
  854 times; on Python Gary's army at 8:00 stays 2-5 alive of ~20 built either way: the excursions
  into unseen zerglings explained the games looked at, not the losses.
- **Where Gary's army dies (Python, 48 games, to 10:00):** 51% by a Command Center, 27% within 25
  tiles of one, 12% out on the map; 70% attacking. Against pro Terrans' deaths in fights there
  (451): alone (no other own fighter within 6 tiles) 48% (pros 12%), outnumbered 2:1 or worse 53%
  (29%), the fight around it 2 against 3 (6 against 7). Those dying alone are new: 13 s old
  (median), 62% under 20 s; last ordered by the fight roles (fire 39%, close in 23%) or the
  reinforce rule (18%): during a fight at home, each marine out of a Barracks goes in alone. Hand
  rules against it did worse (new fighters to the nearest bunch, `reinforce_pack`; loose units
  back to the pack, `regroup`: Zerg v2 lost 12-14 of 72, v0.17 9). This is the fight and army
  decisions' job, and the measure (share of deaths alone, pros 12%) is the yardstick for a learned
  one.
- **The learned fight decision, steps 1-2 (2026-10-10 night):** defense episodes
  (`eval/episodes.py`: the home defenses for 120 s, new units joining; v0.17 −49, deaths alone
  39%, pro 20%; the hand-rule variants paired with v0.17 as in games: regroup −12.6 ± 8.8,
  reinforce_pack −0.4 ± 3.4, deaths alone unchanged). The role model got post/join/hold and per-unit
  age, distance to Gary's biggest bunch, its size. v0.17's rules distilled into it (one draw of the
  552 training episodes): 88% of decisions, but in play −72 on the held-out episodes (−49) and −177
  on RL's validation episodes (rules −120); RL from there flat after 10 rounds (−174, stopped).
  A learned override of the rules instead (per unit join, hold, or the rules; RoleOverride,
  `v017override`, `train/roles_rl.py --override`): it starts as the rules (−127), and 60 rounds of
  RL ended where it started (−124); the drawn override probabilities went down (join 3.6% → 3.0%,
  hold 3.6% → 2.6%, also for new units far from the bunch): RL too found holding new units back
  doesn't pay, the third sign after the two rule variants. A closer copy of the rules (four draws
  per episode, 417k decisions, a bigger network: 88.9%; validation −148, rules −120), then 60
  rounds of RL on the whole role decision: −131 at rounds 10-20 (best), drifting to −166 and back
  to −138. Held out, the best against v0.17's rules: 239 episodes −54.5 (−48.7; −5.8 ± 14.8), deaths
  alone 38% (39%); replayed pros on three maps lost 12 of 144 (11), Zerg v2 10 of 72 (9), won 7
  (4). **The first learned fight decision on par with the hand rules over whole defenses, not
  beyond them**: the same ceiling as RL on the 45 s scenarios. Not adopted (v0.17 keeps its rules;
  the model: `v017roleml` with `runs/roles_rl/20261010_055912/model.pt`, not in git).
- **The role model given terrain (2026-10-13):** per unit, the ground under it and the way to its
  bases (gary/policy/roles.py `terrain_features`: ground height, the passage's width there, in the
  main or not, toward and how far the nearest Command Center, how far the nearest bunker and the
  main's ramp, from anywhere on the map), in the pros' data and in play. Imitating the pros' roles
  it adds nothing (held out 77.7% with it, 78.0% without; pull back and retreat within noise): a
  role is what a unit does for the next half second, and that follows the fight in front of it;
  where units stand is the skills' and the army's doing. v0.19's rules copied with it (four plays of
  the 552 training defenses, 120 s: 90.3% of decisions), then 60 rounds of RL as before: validation
  −149 at the start, best −124 (round 20), −135 at the end; v0.19's rules on the same defenses
  −118. The same ceiling as without terrain: three tries at learning the role choice now end at
  the rules. Not adopted (`v019roleml` with `runs/roles_rl/20261013_115621/model.pt`, not in git).
- **Where the army waits at home, per situation (2026-10-13; `eval/post_choice.py`):** the post's
  spot as a decision with six options (3 tiles from the Command Center toward the zerg, as now; at
  it; 6 tiles out; by the minerals; new: just inside the main's ramp, just behind the bunker), on
  every home defense with its situation at the start (`eval/episodes.py` now records it: minute,
  bases, bunkers, army, zerg in sight, the fight at the main or not). Learned on the 552 training
  defenses (2 draws; cells of the two situation features that did best across halves of them:
  bases and zerg in sight), judged once on the 239 held out (4 draws), paired with today's spot:
  the rule +2.0 ± 7.0; always 6 tiles out +13.3 ± 8.5 (training +7.0 ± 7.1; v0.10's −4 ± 8),
  by the minerals −4.8 ± 6.1 (training +13.0), at the ramp −6.2 ± 7.4, behind the bunker −5.7 ±
  3.8 (bunkers are rare this early: mostly the same as now). Where the army waits in a fight at
  home is worth less than the episodes can tell apart; a rule per situation picked from 22 found
  noise. Not adopted. With the role choice (three tries) and terrain, the home fight now looks
  near what the hand rules can get from these decisions; the losses in games come from elsewhere
  (where the army goes between fights, what is built).
- **Why v0.19 loses (2026-10-13; `eval/losses.py`):** its 336 games of the selector test played
  again (335 the same result: deterministic), every army death with its place, its order and the
  layer that last ordered it, both armies every 30 s; the 30 losses against the other 306. Not
  production: lost games built as many fighters (14 by 6:00, others 15) but kept none alive (1 at
  5:00, others 7); their deaths come alone twice as often (47%, 23%) and in the main (44%, 26%).
  Two kinds of loss. (1) 20 against the replayed pros, 18 of them hatch first with a pool at
  2:01-2:08 whose first zerglings (4+ supply) reach Gary at about 3:30: Gary's early-pool posture
  went on before them in 2 of 15 such losses (never in 11), against 19 of 34 games with the same
  early zerglings that it survived; its marines then die one by one in the main (71% alone). A
  pool at 2:02 after a hatchery isn't an early pool to the posture's rules, but its zerglings come
  as early. (2) 10 against Zerg v2 (7 on Python): Gary's army is even or ahead until about 6:00 and
  loses the big fight at 6-7 minutes (21 army deaths a game at 5:30-8:00, others 12), more of it
  in the field and the main, less at its natural.
- **The early-defense switch, learned (2026-10-13; `train/early_switch.py`, `gary/policy/switch.py`):**
  when to go into the early-pool defense, from paired games: each training game (seeds 1-48, the
  six opponent and map sets) played as the rules play it and again with the defense forced at
  2:00, 2:30, 3:00, 3:30 or 4:00 (deterministic: the switch the only difference); outcome won 1,
  lost 0, at the time limit the value network's chance. A 3-level tree over the posture's facts
  learned where switching pays (across seeds +0.044 a game, all 4 folds positive; its biggest leaf:
  a second hatchery and a pool seen, +0.12). Held out (432 paired games, seeds 101-148, and Zerg v2
  also 149-220): losses 40 → 39, wins 74 → 64, outcome −0.011 ± 0.027. The replayed pros' fast
  pools 20 → 0 losses, Zerg v2 20 → 39: it is on by 4:30 in 430 of 432 games, false alarms in 285
  of the 287 games without early zerglings (the rules: 154 of 285), SCVs at 6:00 25.2 → 24.1, army
  9.2 → 11.1. In effect "always defend early", which trades the losses one for one. Not adopted
  (posture option: `force_at`, `switch`). Every opponent in the pool attacks early and none
  punishes over-defending (TODO.md item 1): the decision is re-learned once a greedy Zerg is in the
  pool (item 4).
- **Zerg v3, a greedy Zerg (2026-10-13; `gary/bots/zerg_v3.py`, TODO.md item 4):** on Zerg v2's
  code, through the human interface: natural 2:24, third base 3:36, Hydralisk Den 6:06 (8 seeds on
  Fighting Spirit; Python 2:30, 4:12, 6:00), 23 drones at 6:00 and 42 at 8:00, about 10 hydralisks
  and a few zerglings at 9:00, when everything attacks with no retreat; its army waits at home and
  defends its hatcheries; on a third of the seeds its first zerglings poke at Gary's natural and go
  home. Its buildings are placed as a player places them (a lone drone clicked, walked there by a
  minimap order, the building placed, placed again if it doesn't appear): v2's way failed most of
  the time for buildings away from its main (a box around a mining drone takes its neighbors; a
  build order to a mining drone becomes a move; the click's scatter or Gary's scout on the spot;
  the money spent while the drone walks), and a drone inside an extractor isn't seen, so gas was
  oversaturated. Against v0.19 (48 seeds on each of two maps): lost 0, won 7, the rest undecided
  at 12:00; Gary's SCVs at 8:00 35-38. It punishes over-defending, as the pool didn't: the learned
  "always defend early" switch against the rules on it (48 paired games) won 2 (rules 8), outcome
  −0.18 ± 0.06, SCVs at 6:00 24.9 (27.1).
  With v3's games in the strategy selector's table (each style, 48 seeds on two maps; 12-minute
  games: no style lost, style 4 won the most), Python's pick moved from style 1 to 4 (all three
  maps now 4); on fresh seeds on Python, style 4 against style 1: Zerg v2 won 9 lost 4 (6, 7), the
  replayed pros won 4 lost 5 (2, 8), v3 won 11 lost 0 (13, 0). Played to 25 minutes (30 seeds on
  each of two maps), every game against v3 ends by 19:30 and Gary wins all 60 (median 15:30 on
  Fighting Spirit, 13:30 on Python): too weak for outcomes to say which decision was better. The
  early-defense switch re-learned with v3's 12-minute games: across seeds +0.021 (one fold of four
  negative), still "switch on a second hatchery and a pool seen"; not tested further until v3 is
  stronger and its games run long.
- **Zerg v3 with zerglings and mutalisks (2026-10-13):** hydralisks aren't what Zergs play against
  Terran (marines and medics beat them), so v3 now plays the standard 3-hatch mutalisks: a Lair
  from 3:20 (4:24 median), a Spire (6:00), mutalisks from 7:30 as one flock (hotkey 9) raiding the
  mineral line with the least anti-air seen, home when outweighed or half lost, defending its
  hatcheries; from 6:00 a standing zergling army (12, 4 more a minute), two sunken colonies at
  its natural, zergling speed; everything at 11:00. Its groups attack-move everywhere but when
  running away (on move orders its units walked through Gary's army without shooting), and it has
  pro-speed hands (a test opponent's hands are the benchmark's choice; the other Zergs keep
  theirs). Buildings that morph (a Lair, sunkens) go through the interface's new building morph.
  To 20 minutes (20 seeds on each of two maps): Fighting Spirit won 10, lost 0, Python won 11, lost
  2; most of the 17 undecided are decided in all but the last building (the Zerg down to one
  building against 67-79 of Gary's army, or Gary down to 2-3 buildings and no army), about 5
  close: Gary wins roughly 70-80%.
- **The scout, again (2026-10-13):** v0.19's scout leaves the Zerg's base once it has found it; the
  touring scout (option `watch`: shift+clicked waypoints around the Zerg's main and natural until
  hunted or 5:00, then outside Gary's natural) over the whole pool (fresh seeds, 432 games: the
  9-pool, Zerg v2 on two maps, the replayed pros on three, Zerg v3 to 20 minutes on two): lost 30
  (25), won 127 (133), against v3 won 54 (64). What it sees isn't used by any decision (the
  posture's rules look for an early pool only, the macro hardly reacts), and an SCV off minerals
  costs. Not adopted alone: it belongs with a decision that reads it (the early-defense switch).
- **Where the first marines gather (2026-10-13):** pros' marines at 3:00-4:00 stand at the top of
  the main's ramp (33%) and in the main (30%), at 5:00-6:00 at its bottom (30-34%) and the natural
  (17-19%), in the open 3-8% (60 pro games played again, every 30 s); Gary's at the natural (42%)
  and in the open (25%): its rally was fixed from the start 6 tiles in front of the natural, so
  every marine walked there alone from the main. Alone (no other fighter within 6 tiles) about
  the same (14%, 17%). Option `rally_ramp` (executor.py rerally): the rally inside the main's
  ramp, at its bottom from 4:45, in front of the natural from 7:30, production buildings
  re-rallied when it moves.
- **The early-defense switch with the touring scout (2026-10-14):** the switch re-learned on
  v0.19+watch's games (seeds 1-32, the whole pool with Zerg v3 to 20 minutes, 248 games, 803
  forced moments) with the scout's facts added (the most drones seen at once, an extractor seen,
  when the pool and the first zerglings were first seen; the posture remembers them, the switch
  reads them: `gary/policy/switch.py` facts). The tree uses them as a player would (more than 12
  drones seen: don't, -0.26; a hatchery but at most 4 drones seen: do, +0.15), but across seeds it
  gains nothing: -0.013 a game (4 folds -0.026 to +0.047); simpler trees at best +0.021 (12 folds,
  sd 0.065, 8 positive): within luck. In hindsight a switch per game would gain +0.21: there is
  something to learn, not at 248 games against these opponents. Parked until Zerg v3 plays
  several builds (then what the scout sees decides more).
- **Zerg v3 plays three plans (2026-10-14):** by seed: the 3-hatch mutalisks; lurkers (a Hydralisk
  Den with the Lair, Lurker Aspect at ~6:40, hydralisks morphed into 6-10 lurkers by 10:00 that sit
  burrowed in front of its natural and go with the 11:00 attack, burrowing when Gary's units come
  within 7 tiles and coming up to move on); and a 12-pool pressure (zergling speed first, 12
  zerglings outside Gary's natural attacking when its defense looks weaker until 4:45, then drones
  and mutalisks). The interface can burrow and unburrow now. Against v0.21 to 20 minutes (20
  seeds on each of two maps), by the end: the mutalisk plan Gary-favored in about 10 of 12, the
  pressure in about 10 of 14 (three Zerg-favored on Python), the lurkers the hardest (on Python 3 of
  7 Zerg-favored, two of them with 130-150 army against 0-18). Each plan a game, and they differ,
  so what the scout finds can matter now. One game stopped on an engine error (a unit squeezed
  between edge minerals and the map's edge; counted as an error, not a result).
- **Does Gary react to the Zerg's plan? (2026-10-14)** Its decisions against Zerg v3's three plans
  (40 games to 20 minutes): the same tech whatever it faces: Engineering Bay ~6:00, turrets from
  ~7:00 (15 decided a game against mutalisks, lurkers and the zergling pressure alike), Comsat
  ~7:00, Science Vessels late in a third of the games; and no scans at all against lurkers (scans
  only hunted buildings). The macro model plays a generic game; burrowed lurkers it can't see kill
  its marines. Option `detect` (fight.py DetectRule): a lurker that burrowed where Gary's units see
  it is remembered, and with Gary's fighters near it and a Comsat at 50 energy, scanned.
- **Do Gary's hands cost it games? (2026-10-14, TODO item 2)** The arbiter's wait events in the
  selector test's 666 games (87 lost): the fight layer waits for the hands about 0.3 s a minute,
  lost games no more than the rest (1 s+ fight waits 0.06 a minute in losses, 0.15 in the others).
  No case yet for giving the deciding layers inputs about the hands; slow or failed execution
  (missed selections) is another question.
- **The early-defense switch against Zerg v3's three plans (2026-10-14):** re-collected on
  v021+watch (seeds 1-40, the whole pool, v3 to 20 minutes: 312 games, 973 forced moments). The
  tree over what Gary knew (the scout's facts among them) gains +0.089 a game across seeds (12
  folds, ± 0.019, 11 positive), but so does the simplest rule, the defense at 2:00 or 2:30 in every
  game (+0.089): the best tree is one level deep. What it found is that the rules switch too late:
  forced at 2:30, the replayed pros +0.26, v3 on Python +0.10, Zerg v2 +0.02, v3 on Fighting
  Spirit 0, the 9-pool 0. Option `defend_early` (the defense from 2:30 unless the rules switched
  first), held out next.
- **A fix that moved every game (2026-10-14):** the minimap clamp that came with Zerg v3's plans (a
  minimap click's scatter kept on the map) changed v0.21's games against every opponent: a
  scout's click scattered past the map's edge used to be refused by the game (the scout skipped
  that waypoint), now it lands. Found by replaying one game at each commit since the baseline:
  the commit before replays the old game exactly, and so does that commit with the clamp undone.
  The old v0.21 numbers are no yardstick since; a new baseline at today's code, the same 432
  games: won 118, lost 30 (the replayed pros 18 of the losses, Heartbreak Ridge 10).
- **`defend_early` and `detect` on the same seeds (2026-10-14):** `defend_early` lost 15 (30) and
  won 115 (118): paired by seed, 26 losses became undecided and 9 undecided games losses (2 wins
  losses), while wins moved both ways about evenly (32 to undecided, 31 from undecided). The
  replayed pros 18 -> 3 losses; Zerg v2 on Fighting Spirit 5 -> 7, the one set where defending early
  costs. `detect` scanned in 18 of the 32 lurker games (2 to 17 scans each), and those games went
  differently after the first scan, but not one result changed in 432: against the lurker plan 29
  of 32 games are still undecided at 20 minutes with or without the scans (the mutalisk plan 17 won
  of 32, the zergling pressure 24 of 32). Gary doesn't end the lurker games; seeing the lurkers
  isn't what's missing.
- **Why the lurker games don't end (2026-10-14, `eval/lurker_games.py`):** played again with the
  full game state (v0.22, 8 lurker seeds on Fighting Spirit and Python, 20 minutes): Gary's army
  loses 141 units a game against the Zerg's 8 lurkers and kills 2.1 of them; 66% of its deaths
  with a lurker within 7 tiles, 67% on the enemy's side. The lurker stood in Gary's view every
  time: the engine wrapper's `visible_to` was the sprite's sight alone, so Gary saw burrowed
  lurkers it hadn't detected (fixed in `env/gary_env.cpp`: a cloaked or burrowed unit is visible
  only to those who detect it), and `detect`, waiting for a lurker to vanish, rarely scanned. It now
  also scans where Gary's units lose hp with no zerg in sight that could have hit them (as pros do
  when lurkers burrowed out of sight). Same 8 games: 10 scans a game (0), lurkers killed 4.0 (2.1),
  army deaths 125 (141), a third of them by lurkers undetected; won 2, lost 0 (2, 1). Games without
  burrowed units are unchanged (checked against Zerg v2 and the replayed pros). Still: Gary stays
  on 2 Command Centers all game with 1,000-2,000 gas unspent from 14:00, and its army keeps walking
  into the lurkers on the enemy's side.

### v0.29 (October 2026): the pros' moves before contact

- **What it is:** v0.28 with a role model learned from 600 pro games' Terran units whenever a seen
  enemy fighter was within 12 tiles, before contact as well as in it (`ingest/response_dataset.py`:
  1.3M labels before contact; decisions, keep or a new role, with a where head: each unit's move over
  the next half second); the fight layer watches 12 tiles. The hand rules decide in contact, the model
  before it (`roles.py` ahead/v1): units it would reposition, pull back or retreat go where it moves
  them (the user's examples: marines into the mineral line as zerglings come, a lone marine running to
  the buildings).
- **Why:** the user's "AFK" was anticipation, not reaction time; the classifier's fight rows (lone
  outnumbered units never moving away, pros 11-18%).
- **Results (226 pro home defenses not from its games, 8 draws):** a tie with v0.28 (-2 +- 6 net value a
  defense); the model's roles in place of the rules everywhere lost 52 +- 11, with or without its where
  (the rules were tuned on these scenarios over twenty versions); the 12-tile watch alone +4 +- 5.
  The neural role policy is the league's learner; v0.29 the version that carries it at no cost.

### v0.28 (October 2026): the army layer not held by noise

- **What it is:** v0.27 whose army layer never holds a plain move (positioning) on the fight
  estimate, and holds an attack only when it expects to lose 5+ points of army share or 5+ more than
  staying (v0.27: 2 and 1).
- **Why:** the classifier's tell: Gary-T's army stood still 78% of 5-7 minutes (pros 37%); at 5-6
  minutes it held ~90% of its decisions, 92% of them within 2 points of staying, noise for an estimate
  correlating 0.40 with outcomes.
- **Results:** against the replayed pros (3 maps x 8 seeds, 12 minutes) won 5, lost 0 (v0.27 2, 0);
  the full 72-seed judge against Zerg v2 not run.

### v0.27 (October 2026): the second human game's turrets and Comsat

- **What it is:** v0.26 with fixes from human game 2 (the user's Zerg won at ~17:00; parity
  clean). Against mutalisks the answer's turrets come first, two in each mineral line, the one
  nearest the zerg first (the user's mutas came through the natural; neither line had a turret when
  they got there: the model's own turrets, which go where any building does, away from the
  minerals, went up first). They stand just past the minerals, off the SCVs' paths (between the CC
  and the minerals, mining SCVs stood in the spot and the game refused it: seed 108 failed 11 of 12,
  now 0 of 4). SCVs repair a threatened turret, 3 of them (`repair_turrets`). Live placement keeps
  add-on spots free (the check was skipped without the terrain, which the live client lacks: turrets
  stood where both Comsats go, and no scan when lurkers came), and a pending add-on's building isn't
  kept busy (an SCV queued just before its Comsat order: the game refused the add-on, twice).
- **Idle SCVs (the user: "many idle SCVs all over"; 11-17 of 30-39 idle from 8:00 to 12:00):** the
  scout came home with a move and stood by the minerals for the rest of the game (the mining routine
  skips the scout; now released once home, shared code); a builder's next order is queued on a
  mineral field and the mining routine adds the other idle workers on the screen (`builder_back`);
  and the bunker-load rule sent the same marine every 2 s all game (a drag box loaded 5 marines into
  4 slots and the one left out was never counted: 694 loads in 8 games, now 63; shared code), taking
  Gary's hands from everything else. Headless idle SCV time 13% to 9%.
- **Headless (8 seeds, Zerg v3, 25 minutes):** won 6, lost 0 (v0.26: 7, 0); seed 105 nearly lost
  after the 8:00 hunt (v0.26 won it): no detectable harm on 8 seeds, which can't tell 6 from 7.
- **Stim, learned (the user: "never heard stim once"; the roles model has no stim):** from 400 pro TvZ
  games re-simulated in OpenBW (its stim timer, now in gary_env's observation), every half second
  each marine and firebat in a fight is a sample: what the Terran sees around it (HP, its stim,
  neighbors and medics, the zerg near it by kind, the fight starting: HP lost, the zerg closing in,
  more coming, neighbors stimmed) and whether it was stimmed in the next second (1.05M samples, 6.3%
  stimmed; ingest/stim_dataset.py). Gradient-boosted trees (train/stim.py): test AUC 0.76 on held-out
  games; at the pros' rate of stims, 24% of its picks are right (6.5% base). fight.py StimRule asks it
  every half second and stims the group around the units it picks, once Stim Packs is done (Gary
  remembers its own stims: the live client doesn't report them). On 8 seeds against Zerg v3 to 25
  minutes: won 7, lost 0, 5-8 marines a stim (without: 6, 0; seed 105, nearly lost, won at 13:00).
- **Live check (v0.27 vs the Remastered computer Zerg, 18 minutes, 2026-10-16):** 10 stims in the
  replay (groups of 2-10 marines, from 8:45), a Comsat that scanned burrowed lurkers at 14:01, 5
  bunker loads in the whole game, alive and growing at 18:00 (45 SCVs, 3 Command Centers).
- **Not addressed:** marines between main and natural picked off; the AFK feel.

### v0.26 (October 2026): the first human game's losses

- **What it is:** v0.25 with the fixes for what lost its first game against a human (the user's
  Zerg over LAN, 2026-10-16, Gary dead at 12:17; the bridge matched OpenBW over the whole replay, so
  every failure was Gary's): against mutalisks an Engineering Bay, an Academy and 2 turrets in every
  base's mineral line (answers.py; v0.24 had dropped the muta answer after it lost bot games, and
  Gary built no turret against the user's mutas); no worker pull against flyers or more than 8 zerg supply (x2) (SCVs pulled against 4 to 23 zerg,
  mutas among them, 26 SCVs to 0). Shared code: a parked build keeps its own SCV (executor.py).
- **Judged by:** the next games against humans. Headless only checks it breaks nothing: 6 seeds
  against Zerg v3 (14 minutes) won 2 (v0.25 2), lost 0 (0); the muta turrets fired where mutas came,
  no worker pulls where v0.25 pulled 12 and 14 times.
- **Not scripted, on purpose (the user's call):** leaving the rush defense (the model asked only
  marines, SCVs and depots from 4:45 to 8:13). How much to commit to defense is learned: pros pull
  back just enough to survive, and the nuances are too many for a rule (a catch-up rule, gas, Academy
  and the natural after the early pool, was written and removed).
- **Not addressed (the user's notes):** Gary plays like someone AFK: it waits for the opponent to
  act, and acts on what is, never on what is coming (lings running from marines turn toward the
  mineral line: the marines should go back then, not when SCVs are hit); a lone SCV walks out to
  build into the lings that killed the last one; kiting beats it. Learned pieces of the self-play
  skeleton (TODO, Direction 3).

### v0.25 (October 2026): hunts that finish games

- **What it is:** v0.24 whose hunts (the army going for the Zerg's last buildings once no zerg army
  has been seen for a minute) work: the order's camera on a unit (an army in two groups had its
  median point between them, where the camera found nobody, so the order timed out and the army
  stood for minutes by the last hatchery), up to 8 drag boxes (4 left 29 of 77 units standing), a
  scan of a remembered building the army hasn't settled in 20 s, and a remembered building seen no
  longer theirs forgotten (an Extractor destroyed is a neutral geyser with its tag: the hunt went on
  to geysers by Gary's own bases for minutes). From here Zerg v3's games run to 25 minutes.
- **Why:** of v0.24's 44 undecided games against Zerg v3 (20 minutes), 12 ended with the Zerg on
  one building, Gary's army 3x the Zerg's or more in 31.
- **Results (seeds 101+, 432 games, Zerg v3 to 25 minutes, against v0.24 on the same seeds):** won
  139 (132), lost 12 (10): 16 undecided won, 7 wins undecided, 2 wins lost (Zerg v3's zergling
  pressure, both after a hunt at 8:30-9:15 to "an enemy building" by Gary's own natural; not traced
  yet). Zerg v3: mutalisks won 26 (25), lurkers 20 (17), the pressure 27 lost 2 (29, 0). v0.24 itself
  wins 71 of 96 against Zerg v3 by 25 minutes, 51 by 20: many undecided games were slow wins.
- **Not adopted, and what it says about the army model:** the camera on a unit for every army
  order lost games (120 games: won 25 lost 7 against 28 and 4); 8 boxes for every order sent more
  units into fights (with a scan before every hunt: won 99 lost 15 of 432). The army model's
  orders to an army in two groups used to fail; carried out, they cost games. Gary far ahead
  without winning is the army model's decisions, not their execution.
- **Hunts gated by the belief model (2026-10-15, option `hunt_belief`):** v0.25's two new losses
  (Zerg v3's zergling pressure) came after a hunt at 8:30 with 19 supply into 16 unseen (the belief
  model: 17 expected, 28 at its 80th percentile; v0.24 lost its army there too and survived the 11:00
  all-in by chance). The hunt only with an army at least the belief's 80th percentile: won 125 (139),
  lost 19 (12) of 432. No pressure losses (31 won, 0 lost; 27, 2), but the lurker games won 10 (20):
  the belief, learned from pros' Zergs, expects 40-50 army supply at 15:00 where Zerg v3 has none,
  so late hunts wait; and Zerg v2 lost 14 (8) without the early hunts. Hunting on "no army seen"
  pays against these Zergs more often than not. Not adopted.
- **What the army model's orders do (2026-10-15, `eval/army_orders.py`):** 120 games of v0.25 played
  again (Zerg v2, the replayed pros, Zerg v3 to 25 minutes), 3,594 orders, each with the 45 s after
  it (the group's supply lost, the zerg's lost within 10 tiles of it). On average an order trades
  well (3 zerg supply lost per Gary's; against Zerg v3 2.3), but 6% of them, attacks that lose half a
  group of 6+ supply or more, hold 53% of Gary's army losses and trade 0.67. The model's fight
  estimate and confidence don't tell them apart (median +0.004 against +0.010 for all orders). Per
  game: Zerg v3's lurkers 9.2 such orders (71% of the army lost), its mutalisks 1.8 (45%), its
  zergling pressure 1.5 (45%), Zerg v2 1.0 (43%), the replayed pros 0.6 (27%). The army model attacks
  into lurkers it can't see: burrowed and undetected, they aren't in its inputs.

### v0.24 (October 2026): lurkers answered

- **What it is:** v0.23 that reads the Zerg's plan from what it has seen (`gary/agent/answers.py`:
  a lurker or its egg, or a Hydralisk Den with a Lair and no Spire, means lurkers; a Spire or a
  mutalisk, mutalisks; with nothing known by 6:30, a scan of the Zerg's main, again at 8:30) and
  answers lurkers as pros do, as goals to the macro: a Factory, a Machine Shop, Siege Mode, tanks,
  a Starport, a Control Tower, a Science Facility, two vessels, Irradiate; turrets one a base.
- **Why:** the model played the same game against every plan. Against Zerg v3's lurkers (by 10:00)
  Gary decided 11.7 turrets, never Siege Mode, a Science Facility at 11:24 in two thirds of the
  games; pro Terrans against lurkers (1,321 TvZ games of 12 minutes or more, Lurker Aspect by 9:00)
  2.4 turrets, Siege Mode at 8:42 in 96%, a Science Facility at 9:12 in 95%, Irradiate at 11:36.
  Against mutalisks the pros' turrets are 6.9 by 10:00, Gary's model's 10.9.
- **Results (seeds 101+, 432 games, against v0.23's games on the same seeds):** won 112 (109),
  lost 10 (11); against Zerg v3's lurkers won 11 of 32 (7), the mutalisks and the zergling pressure
  the same. An answer to mutalisks too (an Engineering Bay, turrets, a Starport, a Science Facility,
  vessels, Irradiate) won no more against them (15 of 32) and lost 3 more (13): the replayed pros on
  Heartbreak Ridge and the zergling pressure that adds mutalisks, its goals taking money and the
  macro's turn mid-fight; dropped. The tech scan rarely happens: the model's Comsat often comes
  after 10:00, so lurkers are read from the first lurker or egg seen (~8:30). 21 of 32 lurker games
  still undecided at 20 minutes, often with the Zerg down to its last buildings.
- **The touring scout, now that something reads it (2026-10-14):** v0.24 with `watch` against
  Zerg v3 (96 games to 20 minutes, against v0.24's own on the same seeds): the plan read earlier
  (median 7:00 against 8:36 for lurkers, 7:00 against 8:30 for mutalisks), won 53 (51) but lost 4
  (1): mutalisks won 18 lost 2 (15, 1), lurkers won 13 (11), the zergling pressure won 22 lost 2
  (25, 0), where the SCV off minerals costs as it did over the whole pool before. Not adopted;
  reading lurkers earlier is worth a little, a cheaper way to it (the tech scan with an earlier
  Comsat) is the next thing to try.

### v0.23 (October 2026): a third base

- **What it is:** v0.22 whose macro takes an expansion, from the third base on, once the model's
  odds of one, summed over Gary's decisions since its last Command Center (keep_busy's units
  too), reach one; production saves the 400 while it waits (`macro.py` expand_mass).
- **Why:** Gary stayed on two Command Centers all game against every opponent, gas banking to
  1,000-3,000. The model gives expanding 2-4% a decision after 12:00 (about 0 from 6:00 to 10:00),
  never the likeliest, and Gary takes the likeliest; pros take a third base in 86% of TvZ games of
  15 minutes or more (median 12.9 minutes). Forcing it showed three build bugs, fixed for every
  version: production spent every mineral, the 40 s build timeout counted a far base's walk, and a
  builder stopped on its way was never sent again.
- **Results (seeds 101+, 432 games, the whole pool, against a fresh v0.22 baseline at the same
  code: won 108, lost 11):** won 109, lost 11; only 3 games changed (Zerg v3: 2 undecided won, 1
  won undecided). Zerg v3 games at 16:00 on 3+ Command Centers 24 of 64 (3 of 65), at 20:00 31 of
  48 (5 of 49). Forcing the natural too lost 15 (won 113): odds that piled up while Gary held one
  base under pressure forced it at 4:00-6:00. The forced expansions still come at 15-16 minutes,
  later than pros', and on Python builders die walking to the third base through the zerg.

### v0.22 (October 2026): defending early, and scanning lurkers

- **What it is:** v0.21 with two options: `defend_early` (posture.py force_at: the early-pool
  defense from 2:30 unless the rules switched first) and `detect` (fight.py DetectRule: a lurker
  that burrowed where Gary's units see is scanned once Gary's fighters are near it and a Comsat
  has 50 energy).
- **Why:** the early-defense switch learned from 312 paired games gained no more than defending at
  2:30 in every game; and Gary had never scanned a lurker.
- **Results (seeds 101+, 432 games, the whole pool, Zerg v3 to 20 minutes, against the new v0.21
  baseline):** `defend_early` lost 15 (30), won 115 (118): paired by seed 26 losses became
  undecided and 11 games went the other way; wins moved both ways about evenly. The replayed pros
  lost 3 (18), Zerg v2 on Fighting Spirit 7 (5). It misses the bar on wins by 3, within noise;
  adopted with that said. `detect` changed no result (it scans in 18 of 32 lurker games, which end
  undecided either way); adopted as what pros do. The two together weren't run as such.

### v0.21 (October 2026): workers back to work, and where the work is

- **What it is:** v0.20 whose workers astray go back to mining (`executor.py` home_scvs): those
  away from every Command Center, idle or still attack-moving with nobody holding them, found off
  screen, sent by the minimap when their base's minerals are off screen, selected with one
  ctrl+click out in the field; left alone until 10 s after the last zerg at Gary's bases (a
  fight's defenders). They and every worker sent to mine go to the least saturated safe base Gary
  owns (balance), and a group of 3-8 moves from a base over 1.8 workers a patch to a safe one
  under 1.0 (a new Command Center).
- **Why:** in 16 games against Zerg v2/v3, 3.2 SCVs at a time stood away from every base doing
  nothing (9-21 at the worst moment, as few as 11 mining): a pull ended at the nearest base on the
  map, the mining routine gave no order when the minerals weren't on screen, and a box around
  them took the marines they stood with. Gary never moved workers to a new base. With the fix,
  1.1 at a time (2-14 at worst); transfers at 5:45-6:05 when the natural fills.
- **Results (fresh seeds 101+, 432 games, the whole pool, Zerg v3 to 20 minutes):** lost 23 (24),
  won 140 (135); Zerg v3 won 68 lost 0 (59, 3), Zerg v2 lost 5 (8), the replayed pros on
  Heartbreak Ridge lost 10 (6). (Before the minimap clamp; at today's code, Zerg v3 playing three
  plans: won 118, lost 30.)

### v0.20 (October 2026): new fighters gather where pros' do

- **What it is:** v0.19 whose rally moves as pros' marines do (`executor.py` rerally, option
  `rally_ramp`): inside the main's ramp, at its bottom from 4:45, in front of the natural from
  7:30; the Barracks are re-rallied when it moves.
- **Why:** pros' marines at 3:00-4:00 stand at the top of the main's ramp and in the main, at
  5:00-6:00 at its bottom and the natural, in the open 3-8%; Gary's rally was fixed from the
  start in front of the natural, so its marines walked there one by one from the main and a
  quarter stood in the open (Where the first marines gather, below).
- **Results (fresh seeds 101+, 432 games, the whole pool, Zerg v3 to 20 minutes):** lost 24 (25),
  won 135 (133); the replayed pros lost 13 (17), Zerg v3 won 59 (64). Within noise overall: kept
  because it does what pros do and isn't worse.

### v0.19 (October 2026): the build style chosen per map

- **What it is:** v0.18 whose build style is chosen by the strategy selector
  (`gary/agent/selector.py`, ARCHITECTURE.md §6.8): for each map, the style with the best expected
  score from games counted (won + half the undecided, a Beta posterior; a map with fewer than 20
  games of a style borrows from all maps). Options: the macro model unsteered, or steered toward
  one of the four TvZ styles it knows (1 standard bio, 2 Factory and vultures, 3 Factory and
  Starport, 4 two-Barracks marines). The table (`data/interim/selector/tvz_styles.json`, rebuilt
  by `eval/selector_table.py` from `eval/vs_rush.py` folders) counts 1,680 games of v0.18 (336
  per option: the 9-pool and the replayed pros on seeds 1-48, Zerg v2 on 1-72): it plays style 4
  on Fighting Spirit and Heartbreak Ridge, style 1 on Python. Training can draw from each style's posterior instead
  (option `selector_explore`, Thompson sampling) so styles still in doubt keep being tried.
- **Why:** single decisions can't be credited in games this chaotic (docs/CONTROL.md step 7);
  a build style is a decision per game whose effect is big enough to count. Styles 2 and 3 lose
  35% of their games against these opponents (the others 8-9%); two-Barracks marines lost the
  fewest (26 of 336, unsteered 31).
- **Results (fresh seeds 101+, 333 games, against v0.18):** lost 30 (57), won 64 (57). By
  opponent: Zerg v2 on Fighting Spirit lost 3 of 72 (22), won 11 (5); on Python lost 7 (10); the
  9-pool lost 0 of 48 (2), won 39 (36); the replayed pros on Heartbreak Ridge lost 5 of 48 (10),
  on Fighting Spirit 7 (5), on Python 8 (8) but won 2 (6). Most of the gain is one matchup: Zerg
  v2's all-in on Fighting Spirit, held by early marines. The table is fitted to this opponent
  pool; against people it is a prior until their games are counted.
- **Next for it:** grading the undecided games (70-90% end at the time limit) by the value
  network instead of a flat half; choosing again after the scout reports (the style for what was
  seen, not only for the map); the pros' win rates per style and situation (P1c) as the prior.

### v0.18 (October 2026): false early-pool alarms called off

- **What it is:** v0.17 whose posture (v5, `gary/agent/posture.py`) calls off an early-pool alarm
  raised only because nothing was seen, until 4:00, when no early pool shows up (no zerglings, no
  pool finished early); and once a rush is over, lets the marines out of the rush bunker by the
  main's Command Center (`fight.py` LoadRule: released bunkers are unloaded, loaded again only
  when threatened).
- **Why:** in a Python game against Zerg v2, Gary built the rush bunker from a false alarm and 4
  marines sat in it by the main's Command Center while the ramp fell.
- **Results:** replayed pros on three maps lost 11 of 144 (v0.17 9), won 9 (2); alarms called off
  22 times, bunkers let out 64 times; the 9-pool lost 1 of 48 (1), won 36 (27); Zerg v2 (72 seeds)
  lost 8 (10). Economy at 8:00 as before (SCVs on Fighting Spirit 32, Python 24 (25)).
- **Tried, not adopted (options):** holding the main's ramp on one base (`ramp`: medics and
  firebats on its top, marines just behind, hold position), SCVs that move past a bunker before
  repairing it (`repair_surround`), new fighters rallied to the mineral line while outweighed at
  home (`safe_rally`): lost 31 and 37 of 288 games (v0.18: 28), and the ramp hold won fewer against
  the 9-pool (29, 36); results by opponent in `gary/agent/manifests.py`. The main ramp is now found
  by walkable ground (`gary/terrain.py`: the narrowest stretch of the route out of the main), not by
  the tiles' height flags, which on tile-edited maps (Python) put its "top" partway down the slope.
- **Choke blocks, a reusable skill (`gary/agent/block.py`; fight.py BlockRule, option `block`):**
  units on hold position closing a choke with their bodies, as pros do (an SCV, a marine and an SCV
  on a ramp; late in a game, a few units closing an expansion's way in against harass). Which choke
  and when is a higher decision (`g.blocks`, name -> Choke; nothing in play asks yet): the main's
  ramp, the natural's choke, or the ways into any group of bases (`walls.frontier()`), each with
  who may close it (the fighters near it, SCVs from a mineral line) and what it keeps out (any unit
  type: its collision box decides). Where each unit stands is planned to the pixel from the units'
  collision boxes, the cliffs and the buildings (`gary/walls.py` block(): the narrowest
  cross-section that cuts the way, wall to wall, the fewest units, closed even with any one 8
  pixels off and against a zergling a pixel smaller each side): 2 SCVs on Python's and Fighting
  Spirit's ramps, 3-4 bodies on Heartbreak Ridge's; the ways into 12 of 14 bases on Fighting
  Spirit, 10 of 12 on Heartbreak Ridge and 6 of 12 on Python (the rest: open ground) close with 12
  marines or fewer, 2-3 at a narrow way. In the engine none of 8 zerglings gets through those
  blocks (9 ramps, 6 naturals); one unit fewer, most do. Each blocker is selected by clicks,
  placed with a precise right-click and holds position as it gets there; when all hold and the
  block still isn't closed (checked exactly) the farthest is placed again; the others wait further
  in until it stands, then hold behind it. Choke drill (`eval/block_drill.py`; 3 maps, 16 seeds,
  8-16 zerglings, 12 s to get ready): the main's ramp (6-7 units): closed when the first zergling
  arrives 85% (v0.18, not asked: 0%), held 85% (1%), killed 11.1 (7.3), army lost 1.2 (4.6); the
  natural's choke (12 units, 6-10 of them in a block 210-300 pixels wide): closed 42% (0%), held 69%
  (14%), but killed minus lost no better (-0.2 ± 0.2): placing that many one by one takes most of
  the time, and a thin line fights worse than a clump. Narrow chokes are worth closing with bodies;
  wide ones are for buildings (a choice for the decision that asks). Asked for by a simple rule in
  games (`ramp_auto`: on one base, zerg fighters seen at the ramp) it does worse: lost 43 of 336
  games (v0.18: 31), the 9-pool 4 of 48 (1), won 25 (36), where it takes the first marines the rush
  bunker at the ramp wants. When to block is a decision for the learned model.
- **Block or not, learned from branches (`eval/block_branch.py`, `train/block_decision.py`,
  option `block_learned`):** 1350 moments of Gary's games (432 games: the 9-pool, Zerg v2, the
  replayed pros on three maps) where enemy fighters came near the main's ramp, each played on twice
  from the same state (games are deterministic: the same game replayed to the moment, Gary's memory
  included), without and with the block, scored over the 90 s after. Blocking did better at 38%,
  worse at 59%, -54 on average (the 9-pool -79). A model of when it gains (gradient-boosted trees
  on what Gary sees: block.features()) found nothing on held-out games: -25 a moment (never
  blocking: 0; perfect hindsight +111). Placebo branches (Gary skipping half a second) measure
  chaos alone: it changes the next 90 s at 39% of the moments, by +-425 (Zerg v2: +-607), against
  the block's effect of about -65 against the 9-pool (chaos there +-116: a real effect) and -141
  against Zerg v2. Single branches average effects well but can't teach when: that needs several
  per moment. Blocking the main's ramp as it is now loses on average; not adopted.

### v0.17 (October 2026): no early pool from nothing seen at 2:20

- **What it is:** v0.16 whose posture (v4) calls nothing seen an early pool only at 2:50, not
  2:20 (`gary/agent/posture.py`).
- **Why:** pros don't see the Zerg by 2:20 on 4-player maps either: Terran pros, 300 TvZ replays,
  first see a Zerg building at 2:36 on Fighting Spirit (median; 2:59 at the 75th percentile), 2:10
  on Python, and send their scout at 1:18-1:36 (Gary at about 1:15). v0.16 played rush defense
  against 19 of 30 hatch firsts on Fighting Spirit and 21 of 29 on Python. Early pools are caught
  otherwise now: the pool remembered, a pool finished by 2:40, zerglings.
- **Results:** rush defense against hatch firsts 7 (19) on Fighting Spirit, 11 (21) on Python;
  replayed pros there lost 7 of 96 (4): one is the cost (a pool at 1:10 at the last start scouted,
  seen at 2:50), the others played out differently; the 9-pool 0 of 48 (0); economy as before or
  slightly better (SCVs at 8:00 on Fighting Spirit 32, 30). Zerg v2 (72 seeds): lost 9 (v0.16 before
  the click and delay fixes: 8), won 4 (2), SCVs at 8:00 35 (30), army built by 12:00 61 (57).

### v0.16 (October 2026): the army hunts

- **What it is:** v0.15 whose army, from 8:00, with 20+ army units and no enemy army seen for a
  minute, goes where enemy buildings were seen, nearest first, then to the bases its units
  haven't passed in 2 minutes, scanning them first when a Comsat Station has the energy
  (`gary/agent/army.py`, hunt and scan; a target not reached in a minute is dropped). The army
  model is asked again as soon as an enemy army shows up.
- **Why:** far ahead, the army model stays near what it knows: it goes where enemy buildings
  were ever seen (as it learned), so a hatchery at a base Gary never looked at outlived the game.
  Replayed pros on Fighting Spirit to 18:00: in 12 of 16 games Gary had razed all but 1-4 Zerg
  buildings with a 60-77-unit army, and won 2.
- **Results:** the same 16 games to 18:00: won 11 (2; 8 hunting without scans), lost 1 (2). To
  12:00 (hunting without scans, which only change games once the hunt is on), replayed pros on three
  maps won 4 of 144 (0) and lost 14 (14); Zerg v2 (72 seeds) won 2 (0), lost 8 (8): the same lost
  games, which end before the hunt can start.
- **The pool forgotten (shared code, the early-pool posture):** a pool counted only if in view
  once the scouting was done, but the scout sees it while circling the main and is done only
  past the natural, out of sight of it: an overpool (pool at 1:41) went unnoticed, Gary expanded
  at 2:48 and was dead by 6:00. Now the pool is remembered: replayed pros lost 12 of 144 (14), the
  dummy's 9-pool 0 of 48 (3) and won 29 (with the hunt; v0.15 won 5); economy as before.
- **The replayed fixture's buildings go up (test fixture):** the env created them finished, so
  every pool looked finished when placed. Now a drone appears at the spot and starts the
  building (the env can set a player's money: `Game.set_resources`), and it goes up for its real
  build time. Numbers on the fixture shift: v0.16 without the next item lost 15 of 144 (Heartbreak
  Ridge 9).
- **A pool first that takes its natural (posture v3):** on Heartbreak Ridge, pools at 1:36 with a
  hatchery at the natural too: the posture waited for one hatchery, and the zerglings came at 3:00
  to Gary's 1 marine. A pool finished by 2:40 is now an early pool whatever else (pro TvZ: 98% of
  pool firsts' pools, 0.7% of hatch firsts'; by 2:50 it would be 16% of hatch firsts): lost 13 of
  144 (15; Heartbreak Ridge 7), the same hatch firsts called early pools.
- **A scout that never went (shared code):** the scout's box once took nothing, and an SCV still
  selected from before became the scout; it went on mining, nothing was seen by 2:20, and a hatch
  first was played as an early pool. A scout not on a move order every 3 s is sent again (3 times,
  then another SCV takes over, keeping the starts ruled out). Same results otherwise (13 of 144;
  the 9-pool 0 of 48); a first version that judged by distance replaced every scout on Python,
  whose paths bend away from the target.
- **Clicks that missed (shared code):** Gary aimed at units where it saw them, 0.3 s late: a
  click on an SCV at its mineral field or by a Command Center selected nothing (or the Command
  Center), a box around a walking SCV or a moving group missed it, and the builder pick clicked
  again every 2 frames with no limit (bursts of up to 100 clicks, 150-235 a game). Now the
  interface aims where a unit will be when the action lands (`HumanInterface.aim`: its motion
  just before what Gary saw, carried forward; never past where it's going); builders and gas
  workers are picked standing if one is near (a box finds them), taken off their mineral field
  with a move first (mid-mining, an SCV let the build order go in 3 tries of 7), selected with a
  tiny box, or a click when the box took several SCVs (a build order to several is refused);
  another SCV after 3 misses; a parked build resumed looks at its spot again (it had failed when
  the spot was off screen). Missed selects 12 a game (239), failed builds 4.9-7.1 (8.1), actions
  to 8:00 6% fewer; replayed pros lost 10 of 144 (13). Army built by 8:00 2 lower on Python
  (2 more SCVs trained: the worker pulls' boxes now take the SCVs they ask for).
- **The reaction delay was longer than set (shared code):** the interface kept a snapshot every 4
  frames, so the pro profile's 200 ms was 210-340 ms (270 on average). Now a snapshot every frame
  (the last 64): 210 ms, the frame nearest 200. Home defenses −27 (−35); replayed pros lost 8 of
  144 (8); the 9-pool 0 (0); to 18:00 on Fighting Spirit won 13 of 16 (11). The 200 ms is still an
  estimate: it should be fitted from replays (first sight of an event to the first command on it).
- **Pros' reaction times, measured (`eval/reaction.py`):** replays don't say why a command was
  given, so only events with one clear answer count: one of the player's units is hit (and they
  hadn't commanded it for 2 s) -> their first command including it; an enemy unit comes into sight
  -> their first command targeting it; only near the player's last click (where the camera was),
  and over a control (the same search 3 s later: commands they'd have given anyway). Terran pros,
  200 TvZ games: hit -> command 10% within 420 ms, 25% 590, half by 1.1 s; sight -> command 10% by
  340 ms. That fits ~200 ms to see plus the hands. Gary (48 games against Zerg v2): hit -> command
  half by 590 ms, faster than the pros, but partly not reactions at all (its fight roles re-decide
  every half second); it never targets a unit it just saw (it attack-moves). Gary's own games are
  measurable only against opponents that play by commands (the replayed fixture creates units).
- **False alarms on 4-player maps (open):** with buildings going up, Gary plays rush defense
  against 18 of 30 hatch firsts on Fighting Spirit and 23 of 29 on Python (2 of 23 on Heartbreak
  Ridge): its scout hasn't found the Zerg by 2:20, and nothing seen is called an early pool. At
  2:20 the scout is still crossing to the second start (about 40 s a leg on Fighting Spirit), so
  waiting until 2:45 when the last start is known by elimination never applied (tried, no change);
  a 2:30 deadline changed nothing either (the alarms just came at 2:30). The lever is the scout:
  it leaves at about 1:15 (9 SCVs) and reaches the third start at about 2:45.
- **Most urgently missing:** a hunting army of 70+ crosses the map slowly (scans find the last
  hatcheries at 14-17 min); the army model's fight estimate still sends 8 units out into 14
  zerglings (Python, hatch-first floods at 4:30-5:30: 4 of the 12 losses).

### v0.15 (October 2026): bunkers kept manned

- **What it is:** v0.14 that keeps its bunkers loaded once they stand, not only once zerg come
  within 9 tiles (fight.py, the load rule's `always`), as pros man the natural's.
- **Why:** against a speedling all-in (Zerg v2, 20-30 zerglings at about 6:00) the zerglings
  waited out of sight 20 tiles from the natural, then crossed the 9 tiles in under 2 s: Gary's
  marines were still walking into the bunker, not shooting, and all 12 died in 10 s, killing 2.
- **Results:** Zerg v2, 72 seeds, 12 min: lost 8 (v0.14 15). Replayed pros on three maps lost 14
  of 144 (15), the 9-pool 3 of 48 (3); home defenses −49 (−52, +2 ± 5).
- **Zerg v2 had stalled (test fixture):** in 5 of 8 games it made nothing all game (a box around
  an idle drone took the overlords above it too, and it boxed again forever; drones following
  overlords after a right-click on a mineral field under one; a pool blocked by Gary's scout given
  up after 3 tries), so earlier results against it were too kind. Against the fixed v2, v0.14
  lost 15 of 72 within 12 min.
- **The gas chore froze Gary (shared code):** with no free SCV it ended at once and was asked
  again every 2 frames: nothing else got Gary's hands for the rest of the game (12 of 24 long
  games against v2, from 1 to 6 minutes before the end). Now the refinery waits 20 s.
- **Fight orders called bunker loads off (shared code):** the roles' next order went to a box
  around marines by the bunker, which took the marines walking in too. Units entering a bunker,
  and those by them, now get no role orders, and a fight order whose box would take them waits.
- **Games are deterministic but chaotic:** the same code and seed play the same game, but any
  change reshuffles every game after it, so A/B runs can't be paired by seed; 24 seeds of v2
  ("lost 4 against 7") were noise until 72 seeds.
- **Measured, not adopted (options in manifests.py):** pros' marines move 20% of the time a zerg
  is in range, Gary's 6%, but stepping back when 2-3 melee zerg are on a marine (−17, −6 on home
  defenses) or below 75% HP (−5) did worse; letting the main's bunker out to a fight at the natural
  lost 22 of 72 against v2 (15); 4 SCVs repairing a bunker (not 2) lost 15 (15).
- **Most urgently missing:** the all-in still breaks Gary in 1 game in 9, and Gary doesn't finish
  the games it holds (0 wins in 72 by 12:00): its army advances a grid cell or two per order
  ([#3](https://github.com/vibrunazo/gary/issues/3)).

### v0.14 (October 2026): production kept going

- **What it is:** v0.13 whose idle Barracks, Factories and Starports train the unit the model
  last chose for them again, with the money left after what the pending decision needs (macro.py
  `keep_busy`, manifest `v014`, the default).
- **Why:** with the economy measured (`eval/economy.py`), Gary mined like a pro (31 SCVs and 2
  Command Centers at 8:00, as the pros) but had half the army (8 supply against 19). Snapshots at
  4:00, 6:00, 8:00 next to 148 pro games: as many Barracks (3.1 against 2.9 at 8:00), but 1.2 of
  them producing (pros 2.1) with 300 minerals banked: the macro makes one decision at a time,
  every 4 s or so, and three Barracks and a Command Center need one every 3.5 s. Decisions were
  also wasted: a Comsat Station asked for every second for minutes (the natural's bunker stood
  on its spot: now no building goes on an add-on's spot, and add-ons go where they fit), and
  Missile Turrets re-ordered over and over (a second parked build replaced the first: one
  builder walks ahead at a time now). Both shared code.
- **Results:** army supply at 8:00 11-12 (v0.13 7-9; pros 19), at 12:00 32-44 (25-34; pros 36);
  SCVs as the pros'. Replayed pros lost 7 of 144 (10); the dummy's 9-pool 0 (0), won 10 (8).
- **False alarms (shared code):** against hatch-first pros Gary had played rush defense in 116 of
  144 games, its tech a minute late. Now a second hatchery seen by 3:00 with no zerg at home calls
  it off at once, zerglings count toward an early pool only while one hatchery has been seen, and
  the scout gives up on a waypoint it can't reach after 8 s (one of Python's circle points: it
  never got to the natural). Rush defense held on in 22 of 87 hatch-first games. Replayed pros
  lost 12 of 144 (7-10 before, the noise is about ±4); the dummy's 9-pool 1, its 7:00 rush 1
  (won 14). In hatch-first games: expansion 2:42 (pros 2:50), Academy 4:40 (4:08), Stim 5:53
  (5:09), Medics 6:23 (5:12), a Factory by 8:00 in 10% (70%), a Starport 2% (31%). Putting
  buildings, research and upgrades ahead of the units kept-busy producers make anyway changed
  none of it: the model decides them late.
- **The Refinery cost 75 minerals in Gary's table (shared code):** Brood War's is 100 (the only
  wrong cost against the game's data). Gary ordered it with 75-99 minerals and the game refused
  without a word (a new env call, `gary_env_debug_place`, shows which of the engine's checks a
  build order fails; this one passed them all and failed on the money in `place_building`); it
  was ordered again a minute later, in about 40% of the games. Now in hatch-first games: Refinery
  3:40 (pros 3:33), Academy 4:10 (4:08), Stim 5:15 (5:09), Medics 5:36 (5:12), Range 6:35 (6:14),
  a Factory by 8:00 in 20% (70%), a Starport 3% (31%). The price: replayed pros lost 17 of 144
  (12): with the money on time for gas, tech, the expansion and the natural's bunker, the first
  Barracks idles between 2:30 and 5:00 (the lost games had 0-3 army units at 5:00; pros have 3.4
  marines at 4:00, 7.2 at 6:00); and a 12-pool that also expands early (pool at 1:36-1:45) shows
  a second hatchery and calls rush defense off while its 11-17 zerglings come.
- **Army built, not only alive (`eval/economy.py`, every summary):** the replayed pros send every
  unit they made at Gary, so its army alive is about half the pros' at 8:00 (9-10 against 19), but
  it has built 22-24 supply to their 27 (pros' games: 70 by 12:00, Gary 48-53). Gary builds more
  SCVs than they do by 12:00 (42-51 against 39, on two bases both). Keeping Barracks busy while a
  building is saved for (not holding its money back) changed nothing measurable (replayed pros
  lost 19 of 144 against 17).
- **SCVs to saturation; an early pool that expands too (shared code):** Gary makes SCVs up to 2
  per mineral field and 3 per geyser of its bases (Command Centers finished or not) and 3
  builders, not to 60: 35-41 at 12:00 (pros 39; it had 42-51), army built 52-58 by 12:00 (48-53;
  pros 70). A second hatchery no longer calls rush defense off if a finished pool was seen by 2:50
  (started by 2:00: 50 s to build; hatch firsts' at 2:05) or zerglings by 3:00: rush defense
  called off in 3 pool-first games of 57 (9). Replayed pros lost 15 of 144 (19): 3 of 57 pool
  first, 12 of 87 hatch first (6 of 29 on Heartbreak Ridge); the dummy's 9-pool 1, its 7:00 rush 1
  (won 12).
- **Heartbreak Ridge's hatch-first losses (shared code):** zerglings at 4:00-4:30 against 0-3
  army units; one Barracks to 5:00, and at 3:15 an idle Barracks with 464 minerals: the build of
  the natural's Command Center held Gary's hands while its SCV walked there. Now a build at
  another base is parked while its SCV walks (the hands go back to production) and taken up again
  when it's there. Then that Command Center failed as its SCV arrived: an SCV and a marine had each
  been checked against the same 472 minerals (the money is taken a moment after the order): units
  and research ordered in the last 2 s now count as spent. Replayed pros lost 8 of 144 (15; on
  Heartbreak Ridge 4, its hatch firsts 2 of 29, were 6); the dummy's 9-pool 2. A second Barracks
  by 3:45 when the model hasn't (pros of the standard style: 3:31) lost 12: not kept.
- **The Engineering Bay is 4x3 tiles, not 3x2 (shared code):** found by a new test of Gary's cost,
  size and supply tables against the game's data (`tests/test_game_data.py`); its placement was
  checked on the wrong footprint and failed at least once in 24 of 144 games. Benchmark runs
  (`eval/vs_rush.py`, `eval/scenarios.py`, `eval/walls_bench.py`) now run below normal priority by
  default (`--priority normal` for full), and so do their games: other programs keep the CPU.
- **Why the Factory comes late: the decoder.** The macro model, on held-out pro games of the
  standard style, gives the Factory a median 4% at the moments the pro's next decision is one
  (ranked first in 1%; the Starport 5%, ranked first 15%): a rare next event beside the next marine.
  Gary takes the most likely decision (and never one under 5%), so on the pros' own states it would
  decide a Factory by 8:00 in 4% of games (they did in 62%); an Engineering Bay 31% (90%). Offline,
  rolling the odds matches the pros (Factory 63%, Starport 25%, Engineering Bay 78%); accumulating
  each decision's odds until one is due (smooth weighted round-robin) nearly (47%, 11%, 72%). In
  games, rolling cost SCVs (28 at 12:00 against 41: the SCV is the favorite more often than it's
  rolled) and changed no Factory timing (option `+dice`, not adopted).
- **Builds lost to Gary's own hands (shared code):** in 176 games' logs, Missile Turrets failed in
  125 games (lost orders, refused, re-ordered: ~1,000 times), Supply Depots in ~100, Barracks in
  ~50. Most were one race: a build's order takes a few frames to show in its SCV's state, and the
  next build's task picked that "idle" SCV and sent it walking to its own spot (the first build's
  SCV then had a move order: lost). Also the gas chore's drag box caught SCVs walking past to place
  a building and sent them to gas, and the worker pull took builders. Now an SCV just given a build,
  one placing or constructing, the parked builder and the scout are never picked; the gas chore
  selects again if its box caught a busy worker. In one game the failures to 11:00 went from 14 to 2.
- **After the bug hunt (shared code, 2026-10-09):** builds with no free SCV in the main take one
  from the natural (one game failed 13 Barracks in a row for it); a gas-chore edit had sent no SCV
  to gas (caught by a benchmark, fixed; `tests/test_smoke_game.py`, one game to 6:00, now checks
  it); keeping a pending add-on's or research's building and money from the habits cost more than
  it gave (the 9-pool lost 4 of 24 against 2, no natural taken) and was removed. Failed builds and
  goals per game 8.3 (about 13 before). Replayed pros lost 10 of 144 (8 before: within the noise),
  the 9-pool 3 (2); SCVs 31-35 at 8:00, army built 50-61 by 12:00, as before.
- **Most urgently missing:** the rest of the army at 8:00: pros have a Factory (1.0) and a
  Starport (0.6) by then, and more Medics (2.7 against Gary's 1.7); Gary's style-1 macro has
  none of the first two by 8:00.

### v0.13 (October 2026): the rush bunker by the Command Center

- **What it is:** v0.12 whose bunker against an early pool stands by its main's Command Center,
  3 tiles toward the main's way out (posture.py `early_pool/v2`, manifest `v013`, the default),
  not at the way out.
- **Why:** against the fastest pools Gary lost its SCVs: on Heartbreak Ridge it walked 10 of them
  out to its bunker at the main's way out (16-20 tiles from the mineral line), the bunker fell to
  10 zerglings with one marine in it, and the zerglings then took the mineral line. In the same
  games (the replayed Zerg's source games) the pros pulled 0-4 SCVs and lost none, or, against
  4-pools, pulled 10-11 and kept most. Against pools ordered before 1:20 pros build a bunker by
  3:30 in a quarter of the games, and on one base it stands by the Command Center (60 of 88; at
  the way out 18): the marines in it cover the mineral line, SCVs repair it from where they mine.
- **Results:** replayed pros on three maps, 48 seeds each: lost 3 of 144 (v0.12 19; Heartbreak
  Ridge 0, was 5). The dummy's 9-pool lost 0 (2), its 7:00 rush 3 (0): a wave of 26 zerglings at
  7:00 goes through the main's choke the bunker no longer holds (that test's Zerg sits home for
  7 minutes, the least realistic of them). Gary kills the dummy less often (won 3 and 3 against
  12 and 10). On the six fastest pools of Heartbreak Ridge, SCVs left a minute after the zerglings
  came: 16-18 in five (0-7 with the bunker at the way out). Home defenses (239, 8 draws): −49
  (v0.11 −55; the posture rarely matters there). Tried and not kept: a second bunker at
  the way out once the rush is held while Gary stays home (7:00 rush lost 1, but replayed pros 8
  of 144: it costs 100 more when the early pool was a false alarm, as when Gary hasn't seen the
  Zerg's base by 2:20 on a four-player map); pulling workers only for zerg in the mineral line
  (`+pull_line`: a few more SCVs kept, the bunker's spot mattered more).

- **The scout was taken (shared code, every version):** the executor took Gary's scouting SCV
  as a builder (and the mining chore sent it back to work) when it was on screen as it left: the
  Zerg's base was found in about a third of the games on four-player maps, and with nothing seen
  by 2:20 Gary played rush defense in nearly every game (and expanded at ~4:15). Now builders and
  idle mining leave the scout alone, the scout passes the Zerg's natural after circling its main,
  and a pool seen with one hatchery is an early pool if seen by 2:00 (hatch firsts order theirs
  at 2:05), otherwise once the natural has been looked at (always waiting for it, the dummy's
  9-pools were recognized at 3:04 instead of 1:55: 7 of 48 lost; a 2:45 blind alarm instead of
  2:20 lost 2 more). Gary now expands at 2:26-2:46 (pros 2:54) when it sees a hatch first. The
  price: replayed pros lost 11 of 144 (3 when Gary turtled every game), the dummy's 9-pool 1 (0),
  7:00 rush 3 (3); by 12:00, in the games not lost, about the same buildings and army (Heartbreak
  Ridge more: 36 and 35 against 30 and 29). Still false alarms: on four-player maps the scout has
  checked one start by 2:20 (18 of 29 hatch firsts on Fighting Spirit went into rush defense), and
  zerglings seen before 4:00 count as an early pool (a hatch first's arrive at 3:20-5:00).

- **Economy next to the pros' (`eval/economy.py`, in every `eval/vs_rush.py` summary):** losses
  alone reward turtling. Medians at 8:00 / 12:00, games still going: pros (300 TvZ games of
  12:30+) 31 / 39 SCVs, 2 / 2 Command Centers, 19 / 36 army supply. v0.13 against the replayed pros:
  SCVs 31-33 / 39-44 and 2 / 2 Command Centers, as the pros; army supply 6-9 / 20-36. Gary mines
  like a pro but has half the pros' army at 8:00.

### v0.12 (October 2026): a bunker at the natural

- **What it is:** v0.11 that builds a bunker at its natural once it takes it (a rule on the learned
  macro: macro.py, manifest `v012`, the default), where pros put theirs, and orders its first
  Barracks by 1:18 if the model hasn't (was 1:30: placed at 1:43, after the pros' ~1:30). Pro TvZ Terrans that
  expand by 5:00 build one within 2:30 of the Command Center in about half the games, on every
  open map (Fighting Spirit 52%, Python 59%, Heartbreak Ridge 50%...; Colosseum II, walled, 19%),
  a median 35-56 s after the CC, about 5 tiles from it: 45% of the way from the CC to the
  natural's way out (the frontier).
- **Results:** benchmarks on three maps now (Fighting Spirit, Python, Heartbreak Ridge:
  `tests/fixtures/replays/`). Against the replayed pros (as replayed games, below), 48 seeds each:
  lost 2 / 6 / 7 (v0.11 2 / 9 / 14), 15 of 144 against 25 (the natural bunker alone: 19); the
  hatch-first losses 3 against 13, the pool-first ones 12 either way. Pro-timed 9-pool on Fighting
  Spirit lost 2 (v0.11 2), won 14 (8).
- **The replayed pros were too strong** until now: the fixture spawned what the build orders
  list, and those are orders, not units (one order morphs several larvae; spammed orders make
  none): a Zerg with 24 zerglings at 3:00 by its orders had 4 in the game. Now the fixture plays
  the pro's game in OpenBW first (1-2 s) and spawns what that Zerg had, when it had it (a replay
  whose pool doesn't go down within 20 s of its order desynced: another is picked). Earlier
  replayed-pro numbers in this file (v0.11's "lost 7", the first v0.12 runs) were against it.
- **Shared code (every version):** the rush bunker goes 2 tiles inside the main's way out, found
  by the frontier on the main's plateau (`frontier(level=True)`), not by the ramp analysis, which
  misreads Heartbreak Ridge (one main's ramp 40 tiles off) and Colosseum II. Results about the
  same (v0.11's losses 32 -> 37 over the four tests, within the noise; Heartbreak Ridge 16 -> 17).
- **Builders walk ahead (shared code, every version):** the opening ran 5-7 s behind the pros'
  (first depot 1:05 against 0:58, first Barracks 1:33 against 1:28, Fighting Spirit, placed). The
  macro made one decision at a time, so a depot waited behind an SCV whose Command Center was
  busy (the model's next pick follows the last one): a unit whose producer is busy is now decided
  at once and trained when it frees up, and the next decision comes meanwhile (as pros queue the
  SCV and send the depot's builder). A building's SCV is sent 6 s of income before the money is
  there (it used to wait, selected, for the money, then walk), and the hands go back to
  production while it walks (the build is parked; its money is spoken for). Now: depot 0:56,
  Barracks 1:33 (the scout leaves at 1:16 from 9 SCVs), SCVs 10 / 12 / 14 / 16 at 1:30-3:00 as
  the pros'. Against the replayed pros: lost 19 of 144 (15 before), within the noise; the 9-pool
  lost 2. Also seen: against hatch-first Zergs Gary decides to expand at 4:15 (median), pros order
  their Command Center at 2:54.
- **Most urgently missing:** the fastest pool-first pros (6 of 19 on Heartbreak Ridge, its short
  rush distance): their 8-9 zerglings arrive at 2:55, when Gary's first marine is just out
  (2:51) and its bunker isn't finished. Pros order their Barracks at 1:30 there and their first
  marine at 2:23; Gary's Barracks goes down at 1:38 even when ordered at 1:18: its 150 minerals
  come at 1:34 (7 SCVs at 0:50, the first depot at 1:06: about 10 s behind a pro's opening).

### v0.11 (October 2026): more workers pulled, a post at home (#2)

- **What it is:** v0.10 that pulls 3 workers per attacking zerg unit instead of 2, and whose army
  at home holds a post by the Command Center (3 tiles from it toward the zerg; units with nothing
  in range farther than 3 tiles from it go back) and closes in only on zerg attacking something
  of Gary's or standing by its buildings (roles.py `post`; manifest `v011`, the default).
- **Results:** 239 home defenses, reactive Zerg, 8 draws: **−54** (v0.10 −69, +15; pro −5,
  nothing −305); SCVs lost 1.90 a defense (v0.10 2.06). Immediate 9-pool, 48 seeds: lost 4
  (v0.10 4); 7:00 rush, 16 seeds: lost 0, 37 buildings and 46 army supply at 12:00 (v0.10 the
  same). With the rush dummy on pro timing and the early-pool fixes of 2026-10-07 (shared
  code: every version has them): 9-pool lost 2 of 48, 7:00 rush 0, home defenses −55.
- **How we got here:** Gary pulled workers sooner, more often and longer than the pros (where
  the pros didn't pull at all in 44 of the 239, and 3.0 s after the takeover where they pulled
  at 7.6 s). But pulling like them scored worse: fewer workers a zerg (−13 ± 4), only after 4 s
  of threat (−19 ± 7), only against stronger zerg (−3 to −6). The other way paid: 3 workers a
  zerg +8 ± 2 (and fewer of them die: the hits are shared). Gary's workers make up for what its
  army doesn't do. The post had come out at +7 or +8 three times; on top of the pulls +7 ± 5.
  The 16-seed 9-pool check had rejected both (1-3 losses, v0.10 0), but on 32 more seeds v0.10
  lost 4 too: a few losses in 16 is noise.
- **Most urgently missing:** the gap to the pros (−54 vs −5) is still in what Gary loses
  (marines and SCVs); vulture micro (finer hands); positioning behind walls.
- **Walls, started:** while zerg are near, the pros' marines hold position 16% of the time
  (v0.11's 2%), and the 59 home defenses where the pro holds a lot carry 28% of the gap. Which
  units get between two buildings now comes from the game data (`gary/walls.py`: each building's
  collision box is smaller than its tiles by a different margin on each side, so a Supply Depot
  on top of another stops zerglings and side by side doesn't), checked against the engine
  (buildings placed in an OpenBW game, units sent through: the arithmetic agrees to the pixel in
  1,144 of 1,148 cases; an Academy above a Supply Depot is tighter than it says). In the pros'
  239 bases (at the takeovers), 38% of the touching building pairs stop zerglings: mostly Supply
  Depots stacked (125 times, all tight; side by side, 100 times, none), a Supply Depot above a
  Barracks or an Academy, and an Academy left of a Supply Depot (tight; right of it, not). Many
  touching pairs are clusters (depot fields, rows of Barracks), not walls. The gap finder
  (`gaps()` in gary/walls.py: pixel-exact, buildings and cliffs, who gets through and the
  openings narrowest first) shows the pros' TvZ sim city at 4-6 min is at the natural: its choke
  narrowed from a median 176 pixels to 74 by buildings (half or less in 95 of 114), closed to
  zerglings in only 5; the main ramp is never walled. Their marines on hold stand at an opening
  23% of the hold time (open ground 34%, by a building 16%, a bunker 13%, between buildings 11%).
  A post inside the wall gaps, holding (`+gap_post`, while the zerg are outside): −7 ± 4 on top
  of v0.11 (better in 26, worse in 42; the scenario that showed the pro's held gap, 0c50ac60,
  +104). These scenarios start with the zerg already at the Terran's home, mostly past a wall's
  job (keeping them out): walls are for full games, once Gary builds its own (a sim city
  planner). Which openings matter depends on the map: blocking the natural blocks the main where
  the only way in is through the natural, some maps need the natural blocked by buildings and
  the ramp by units, and some have the natural behind the main. So the defended frontier is
  what separates all of Gary's bases from the enemy's side, found over the whole map (coarse per
  tile, then exact around the openings), not the ramp and the natural each on its own.
  Done (`frontier()` in gary/walls.py, `python -m gary.walls --frontier <scenario>`): a minimum
  cut over the minitiles near the bases (max-flow), its pieces looked at exactly. In the pros'
  bases: with only the main, the ramp alone (61 of 123), another single way out (20), closed to
  zerglings altogether (13); with the natural taken, one opening (57 of 116), two (25), closed
  altogether in 2. (Neutral map units, like Othello's, collide too; the engine's pathing regions
  are exported for checks, Game.regions.)
  The sim city planner (`gary/agent/simcity.py`, option `+simcity`): when the executor places a
  Supply Depot, Barracks or Academy, a spot by a frontier opening that narrows it, growing the
  wall from one of its sides (zergling-tight against a cliff or wall building), keeping a door a
  32-pixel unit gets through, and not while zerg are near the opening. On Fighting Spirit it
  builds what pros do at the natural: a building against each cliff, one gap in the middle. Full
  games, 48 seeds each, on top of v0.11: 7:00 rush won 11, lost 0 (v0.11 8 / 0), the same
  buildings and army at 12:00; immediate 9-pool lost 7 (v0.11 4). Within the noise of 48
  games either way (which seeds are lost changes completely with any change): not adopted yet.
  The post in the wall gaps now takes its gaps from the frontier (`wall_gaps()`) and holds them
  while the zerg are outside the frontier, ahead of closing in. To judge it where walls matter,
  `eval/walls_bench.py` cuts wall fights out of Gary's own games (v0.11 + sim city against the
  rush dummy: the first moment 4+ zerg fighters come within 12 tiles of a wall gap from outside;
  78 in 96 games) and plays each from there by variants, 8 draws: the post −12 ± 12 (better in
  32, worse in 31; Gary nets +162 there either way: the dummy is weak). Not adopted.
- **A better scripted Zerg** (`gary/bots/zerg_v1.py`, `eval/vs_rush.py --opponent v1`): the
  dummy's 9-pool, with an army that forms control groups of 12, gathers outside Gary's natural,
  judges Gary's defense (what it sees, and the most it saw at once in the last 3 min), surrounds,
  retreats from losing fights and defends its hatchery (the dummy let Gary kill it with 36
  zerglings alive). Gary v0.11 lost (48 seeds, immediate): to the dummy 5, to v1 2, to v1
  always attacking 4, without the surround too 5; hunting SCVs made it 1 (zerglings chasing
  pulled SCVs ignore the marines). With a 9-pool on 9 drones, smart play gives Gary time: it
  isn't harder. Zerg v2 (`gary/bots/zerg_v2.py`, `--opponent v2`) puts v1's army on a pro-like
  zergling opening: 12 hatch at the natural, pool, extractor, speed, drones to 18, macro
  hatcheries (4) when larvae run out, the gas drones back to minerals after speed: 35-50
  zerglings by 8-10 min. Gary v0.11 still lost none of 48 games at either timing (and won 14-15):
  zerglings alone don't break bio once it's up, and the cautious judge lets the early window go.
  With a timing attack (groups wait at staging; once speed is done with 20 zerglings, or at 6:00,
  it musters everyone, then all attack at once, no retreat, reinforcements in groups of 6): Gary
  lost 2 of 48 (immediate) and 0 (from 7:00). The dummy's 9-pool, hitting before any bunker,
  is still the hardest scripted test (5 of 48).
- **The rush dummy was a minute late.** Pro TvZ (3,000 games): 3+ zerg fighters reach the
  Terran's buildings at 2:57 in the fastest 10% of games (median 4:24); pro early pools order the
  pool at 1:17 and the first zerglings at 2:02-2:10 (`data/interim/build_orders.jsonl`, 14,744
  Zergs; 30% go pool first). The dummy placed its pool at 1:46 and waited for 12 zerglings: it
  arrived at 4:03-4:31. Now its drone sets out at 150 minerals (pool at 1:27, zerglings at 2:37)
  and zerglings go as they hatch (the first 6 together): it arrives at 3:07-3:44 (median 3:22).
  Gary v0.11 against it, 48 seeds: **lost 27**, won 6 (against the late dummy: lost 5). Zerg v2
  is later still (hatchery 3:32 and pool 3:35, against the pros' 1:47 and 2:05).
- **Holding a pro-timed 9-pool** (2026-10-07): in the lost games Gary noticed the early pool at
  3:10 (the zerglings, at its base) and placed its bunker at 3:31, after they arrived at 3:21;
  in the held ones at 2:44, the bunker at 2:53. Fixes, each measured: the rush build keeps 100
  minerals for the bunker until it's coming and builds a Barracks first if there is none
  (it used to start a second Barracks and a depot first: the bunker at 3:14 though the pool was
  seen at 1:55); the scout circles the Zerg main once found (a pool can stand out of sight of
  the hatchery: it used to turn home at the first building); and with no Zerg building seen by
  2:20 Gary plays it as an early pool (on a 4-player map the scout reaches the second start at
  2:43). Lost 27 → 9 of 48 (won 9); 7:00 rush lost 2 (won 18). The price, against the
  hatch-first Zerg v2: won 7 instead of 16 (lost 2 either way), 6% fewer buildings and 8% less
  army at 12:00: Gary turtles when it can't see. Home defenses unchanged (−53). Left: Barracks
  late when the learned macro opens without one (4 of the 9), bunkers with no marines yet (3).
  Then: a Barracks by 1:30 whatever the learned macro says (pro TvZ Terrans order it at a median
  1:28, 95% by 1:39; 2% build a CC first), and build orders that were lost are ordered again
  after 6 s instead of 40 (a reserved spot with no SCV heading to it: the Barracks order of 1:26
  had gone to the SCV still constructing the depot, and nothing came until 2:11). Against the
  pro-timed 9-pool: **lost 2, won 16** of 48 (27 lost this morning); 7:00 rush lost 0, won 15;
  Zerg v2 lost 1, won 10; home defenses −55.
- **Builds that didn't start** (2026-10-07): in both remaining losses the bunker was ordered with
  the money there, and its SCV stopped short of the spot: OpenBW's pathfinder marks a unit that
  got stuck on the way as immovable, and the build order then fails on arrival (the game's own
  checks, read through a debug call). The SCV nearest the spot now builds (not the one nearest the
  main, across the mineral line), and a build whose SCV stopped without starting it is ordered
  again at once with the same SCV, somewhere else after a second failure there. Both seeds held
  (the bunker at 2:23, first try). 9-pool **lost 3, won 18** of 48 (the 3: the rush seen only by
  the 2:20 rule, the bunker down at 2:27 with 1-2 marines when the zerglings came); 7:00 rush lost
  0, won 11; Zerg v2 lost 0, won 10; home defenses −55. (Keeping the bunker's 100 minerals until
  it was placed, on top of its reservation, had held 200: 4 lost.)
- **Pro Zergs, replayed** (`gary/bots/zerg_replayed.py`, `--opponent replayed`): a test fixture,
  not a player. Each seed picks a pro Zerg from a TvZ game and the env creates its zerglings,
  hydralisks and mutalisks when that pro's were done, its buildings when ordered, and zergling
  speed when researched; everything goes at Gary as it hatches (the dummy's waves). No economy
  (killing its drones changes nothing): it tests holding pressure, never Gary's economy. 18 of
  48 seeds drew a pool first (from a 4-pool at 0:45 to a pool at 1:40); pool-first armies reach
  the Terran at 3:15-3:56, hatch-first at 4:35-6:16. Gary v0.11, 48 seeds: **lost 7**, won 0
  (4 of 18 pool first, 3 of 30 hatch first). The hatch-first losses: Gary expands with 1 Barracks
  and no bunker at the natural, and 15 zerglings at 5:00 run over 5 marines (pros' 1-rax expand
  puts a bunker there). Every unit the pro made attacks, so it's harsher than the pro was.
- **Which maps pros wall** (TvZ, 22 maps, 40 games each, at 5:00; per start location, since a
  natural's size can differ a lot between starts): the natural closed to zerglings or narrowed to
  half on Colosseum II (64%, every start), Neo Medusa (53%; 7 o'clock 8 of 11 closed, 10 o'clock 2
  of 10) and Longinus (33%; 7 o'clock 5 of 9, 10 o'clock with a wider natural 0 of 9); at most 13%
  elsewhere; Fighting Spirit, the benchmark's map, 0 of 29 (its natural is ~10 tiles wide: pros
  hold it with a bunker). Width alone doesn't decide it (Eye of the Storm's naturals are as narrow
  as the walled ones, and never walled). Funnel walls (from the Command Center to the cliff, the
  mineral line left open) aren't counted: they don't close the frontier. On Colosseum II
  (`tests/fixtures/replays/stardata_tvz_colosseum_pqt42.rep`): each natural's choke has creep built
  into the map, and a build ordered onto creep still in the fog fails when the SCV arrives (Gary's
  wall depots did); the executor now knows the map's creep from the start. The frontier can keep to
  buildable ground (`frontier(buildable=...)`): there it finds the pros' wall line (two Supply
  Depots and a Barracks just inside the natural's ramp). The sim city planner (`+simcity`, a door
  left; `+simcity_closed`) now builds on that line by 1:30-2:40, but one building at a time leaves
  6-26 px gaps zerglings get through. Parked: Gary holds rushes without walls now. Next for walls
  (copy the pros' walls per map and start, lifting the Barracks or leaving a gap as they do): a
  GitHub issue.

### v0.10 (October 2026): roles (#2, docs/CONTROL.md)

- **What it is:** v0.9 with Gary built from layers (`gary/agent/`, every version a manifest), and
  its fight decided as a role per unit every half second instead of by the fight command model:
  fire, close in, pull back (hurt units in contact step away from their attackers), retreat (into
  a bunker with room; away only when not at home), by hand rules (`gary/agent/roles.py`), each
  role's skill choosing where to go from the threats' weapon ranges and the walkable ground.
  Leases enforced: the rules' units (loading, repairing, pulled SCVs) aren't taken by the fight.
- **Results:** 114 home defenses **−57** with the reactive Zerg, mean of 8 draws of Gary's hands
  (v0.9 −70, pro +1; one draw had said −28 vs −77; see the next bullets for why the numbers
  moved); immediate 9-pool held 11, lost 0 (16 seeds; 4 of 48 later)
  (v0.9 13 / 1); 7:00 rush 16 / 0, 38 buildings at 12:00. Worst case: 1316133c (17 zerglings
  at the base, 15 SCVs lost; v0.9 3, the pro 8).
- **The benchmark, made fairer and steadier:** the scenario Zerg replayed the pro Zerg's
  commands even after Gary's play had moved away from the pro's, so its zerglings never reacted
  to where Gary's units really were. Now it reacts once the game diverges (`--zerg reactive`, the
  default; eval/scenarios.py's doc): stale moves become a surround past the nearest Terran unit,
  then an attack once half the group is wrapped around (lings dying while they move in is
  normal TvZ; attack-moving them in one by one would be the Zerg's mistake). And one draw per
  scenario was a coin flip: the same fight under slightly different hands differs by ~95 value
  (hold, or lose 10 SCVs), so `--draws 8` scores the mean over Gary's hands seeded 8 ways.
  The bias turned out small: only 0-1% of the Zerg value Gary or the pro killed was zerglings
  moving to a spot no Terran unit was near; the reactive Zerg is a little *easier* (v0.10 −54
  with the replay, −46 reactive). Versions, reactive Zerg, 8 draws, paired with v0.10 (± 1
  s.e.): learned roles after RL −43 (+3 ± 9), v0.10 with brace −54 (−8 ± 11), v0.9 −76 (−30 ±
  16), v0.8 −81 (−35 ± 14), v0.3 −146 (−100 ± 20).
  Two more fixes then: the Zerg reacts only around Terran units that aren't where the pro's were
  (marines holding the pro's wall gap keep facing the pro Zerg's own choice not to attack them),
  and a Gary taking over midway has done its early scouting (it used to send an SCV across the
  map at the takeover, which drew zerglings off: v0.10 −57, v0.9 −70, −13 ± 17 to v0.10).
- **Where the gap to the pro is** (home defenses, 8 draws): all in what Gary loses (53 more value
  per scenario; it kills as much), mostly marines (+22) and SCVs (+17; Gary's fight 40% more
  SCV-seconds, in more scenarios), then vultures (+8: attack-moved into zerglings; the pros lay
  mines and hold behind the wall). 10 scenarios make up 44 of the 56. Gary's marines die alone
  (48% with at most one friend within 4 tiles, the pros' 29%), alone already 3 s before; while
  the zerg approach at home the pros stand nearer the Command Center in bigger groups, and the
  standoff lasts twice as long. And Gary's fight waited for its hands 55 times (166 s), mostly
  behind a build that was only waiting for its worker or money.
- **Tried against it, none a clear gain** (options on top of a manifest, `--version v010+post`;
  gary/agent/manifests.py OPTIONS, each with its result): letting the zerg come (brace), closing
  in only on zerg attacking (leash), closing in by moving then firing together (volley: −38; a
  moving marine doesn't shoot, and Gary's half-second turns plus reaction time can't stop it in
  time), loose units rejoining the pack, staying on hold position, vultures kiting, firing in
  place or on hold, pulling workers only when attacked, fights interrupting waiting builds (the
  waits fell to 54 s, the score didn't move), and a post by the Command Center (+8 ± 9, the best).
  v0.10's rules look like a local optimum on this benchmark, whose noise (± 9 paired) hides
  changes under ~15. So the scenarios now come from all 1,411 held-out games (`--pick 2500
  --screen`: 1,982 early fights, 239 decisive home defenses, one per game; pro −5, nothing −305,
  v0.10 −69, v0.9 −98, −30 ± 12): there the post was +7 ± 5 and fights interrupting waiting
  builds +6 ± 4, but against the immediate 9-pool (16 seeds) the first lost 1 game and the second
  3, v0.10 none: the build a fight would interrupt is the bunker that holds the rush.
  RL on the roles against the reactive Zerg (train/roles_rl.py, from the rules distilled; 239,
  8 draws): 60 rounds +8 ± 10 to v0.10; 200 rounds with twice the data drifted worse after
  round 20 (validation on 4 draws each: −71 at the start, −84 at the end; its best, round 20,
  +3 ± 9). Not adopted.
- **Vultures** (239, zerg within 8 tiles): the pros' move 44% of the time, attack a unit 33%,
  hold 8% (patrol 1%, spider mines 14 in 53 games: rare this early), at 2.9 tiles/s; v0.10's
  attack a unit 65%, move 7%, at 1.3 tiles/s, and lose twice as many (51, the pros' 25). A
  skirmish rule (`+vultures`: away from zerg too close, toward the marines, not into the
  workers; shoot when ready; ease off while reloading) brought the orders near the pros' (move
  42%, attack 29%, 1.8 tiles/s) and lost 18% fewer vultures, but scored −14 ± 4: fewer zerg
  killed, more SCVs lost. Vulture micro (keeping them at speed while shooting: patrol, move
  shots) needs finer hands than half-second turns; later, with supervision or learning.
- **How we got here:** see v0.9's last bullets (CONTROL.md steps 1-5): the layer refactor with
  parity checks, per-command intent labels that didn't hold up when watched, roles per unit that
  did, then the rules beating both the learned fight model and a role model learned by
  imitation.
- **Most urgently missing:** a learned role decision that beats the hand rules (RL on the fairer
  benchmark); positioning before contact; a sharper benchmark (more scenarios); vulture play
  (mines).

### v0.9 (October 2026): holding early pools (#2)

- **What it is:** v0.8 that notices an early Spawning Pool (seen before 3:00 with one hatchery,
  zerglings before 4:00, or 6 at once before 5:00) and answers it like a player: a bunker on the
  main's high ground by the top of the ramp (from the new map analysis; the closest free spot to
  the ramp's top can be at its bottom, so only spots on the main's level count), the Barracks
  rallied behind it,
  marines into the bunker as soon as it's done, 2 SCVs repairing it under attack, the army model
  kept from walking the marines off, and a scripted one-base build (depots on time, marines and
  SCVs nonstop, a second and third Barracks on spare money) instead of the learned macro until
  it's held (from 5:00, a finished bunker and marines at least half the most zerglings seen, 6
  at least). Then the usual plan.
- **Map analysis** (`gary/terrain.py`, #23): the main plateau by ground height; routes that keep
  to the middle of passages find the main ramp (top, bottom, width), the natural and its choke.
  Mains on the same level as their natural (Heartbreak Ridge) are flagged unreliable; there the
  bunker goes between the main and the natural.
- **Results:** immediate 9-pool (`eval/vs_rush`, 16 seeds, 10 min): **held 11, lost 3** (v0.3:
  held 5, lost 5; v0.8: held 1, lost 9). Held = alive at 10:00 with 15+ buildings and an army at
  least the Zerg's. The 3 losses are the seeds where the scout found the pool last (3:27 or
  later) and the first zerglings arrived before the bunker. The 114 home defenses: **−77**
  (v0.8 −102, v0.7 −120, v0.3 −156, same code otherwise): the bunker play helps there too.
- **Bugs found on the way, fixed for every version:** the engine's placement check skips the
  terrain of fogged tiles (you may order a build into the fog), so Gary could pick a spot half on
  a ramp's edge; the command was "accepted", then silently dropped once a unit saw the spot, and
  the SCV kept mining. Gary now checks the map's buildable tiles too. Loading a bunker gave up
  when the marines and the bunker didn't fit on one screen; it now selects the marines, then
  moves the camera. Start locations ignored a base whose geyser had an Extractor on it, which
  crashed scouting in 5 of the 114 scenarios (their earlier scores left them out). Gas: Gary
  lost count of its gas workers (one stepping out of the refinery has a different order for a
  moment, and the SCV that built the refinery starts on gas by itself) and kept sending more, up
  to 10 on one refinery; it now counts every SCV it sees heading into the refinery.
- **Less over-reaction** (after watching it): the rush build (bunker, marines, no gas) now ends
  once the bunker stands with 4 marines and no zerglings are at home (gas between 3:17 and 5:20
  in most games, not never); only the army stays home, no expansion, until it's 1.5x the biggest
  zerg army seen. New marines out of a Barracks while zerglings are at the base get an
  attack-move to the fight (the rally walked them past it, not shooting). Depots start while each
  producer has 2 supply left. Home defenses: −77, unchanged.
- **The benchmark's Zerg was unfair** (seen in a side-by-side: one Gary got its first wave a minute
  later): the dummy box-selected a larva with a tiny box, new zerglings stood on the larvae, the
  box caught one, and the dummy reselected for up to 50 s, depending on where larvae spawned (the
  shared random numbers, so on how Gary played). It now rallies its hatchery away from the larvae
  and picks a clear larva: both Zergs now match to the second until the fighting. Its waves come a
  little earlier (first at 3:42, was 3:51). Rerun on it (earlier numbers aren't comparable):
  immediate 9-pool, held / lost: **v0.9 13 / 1**, v0.3 5 / 8, v0.8 2 / 8; 7:00 rush: 16 / 0 for all
  three, 37 buildings at 12:00 for v0.9 (v0.3 39, v0.8 38). Tried and dropped: holding until the
  Zerg army has been seen (or 6:00); against the 7:00 rush, whose zerglings stay home, it kept
  Gary on one base until 6:00 and two games nearly died (25 buildings on average).
- **Marine timing** (`eval/micro_timing.py`, the 114 home defenses, ~71 marine-minutes of
  fighting each): pros' marines get 8.4 move orders per minute of fighting and shoot again 0.84 s
  after a move (median; 46% within 1 s); v0.9's get 1.5 and shoot again after 1.6 s (15% within
  1 s); after a move 14% die before shooting again (pros 7%); 271 marines lost to the pros' 221.
  Gary doesn't move too much: it moves too rarely and too long, no stutter step.
- **Viewer:** with a POV log, videos show the player's whole 640x480 screen: the view, the console
  strip with the minimap where the player has it (minimap clicks show there; the POV log now
  records where they land), the actions on the right, and minerals, gas and supply top-right.
- **Control layers** ([CONTROL.md](CONTROL.md)): each layer (posture, macro, executor, army,
  fight, arbiter) is a swappable provider and every Gary version a manifest (`gary/agent/`; play
  any with `python -m gary.play --gary v09`); the v0.1-v0.9 class chain is gone. Every action of
  110 games and scenarios and every drill result identical before and after. The arbiter keeps a
  trace (who got Gary's hands, for how long, who waited; `python -m gary.agent.trace`), again
  with every action identical. Gary's hands can ctrl+click (every unit of a type on screen, up to
  12, by the game's own rule as OpenBW's client has it). Tried in the fight layer (`ctrl_click`:
  a group that is every unit of one type on screen gets a ctrl+click, not a drag box): rarely
  applies (52 ctrl+clicks to 3,147 boxes in 16 rush games), no gain (9-pool held 12 / lost 1,
  home defenses -88 vs v0.9's -77, within noise); not in any manifest.
- **Intents and leases** (CONTROL.md step 3): the fight rules, models and the army issue intents;
  a motor layer carries them out with today's clicks; leases record who last ordered each unit
  (traced conflicts: in one 9-pool game the fight model and the bunker-load rule took marines
  from each other 9 times in 8 minutes). Every action identical in the 110 parity games.
- **What marines' moves are for** (`eval/micro_intents.py`, a script's labels on the 114 home
  defenses): pros give 253 move commands to fighting marines, v0.9 72. Pros: approach 34%, tap
  (under half a tile: cut short or a nudge) 19%, retreat 17%, stutter 8%, kite 8%, pull back (a
  third of the marines, the ones under attack, while the rest shoot) 4%, other 10%. v0.9:
  retreat 40%, approach 28%, tap 8%, stutter 7%, kite 4%, pull back 1%. Gary moves rarely, and
  mostly away. Clips of pro examples per label, to check the labels by eye:
  `data/interim/videos/label_check/` (made from the saved replays and events).
  Watched: per-command labels don't hold up (most moments mix techniques: the front marines
  step back while the rest shoot); approach, retreat and pull back read clearly.
- **Roles per unit** (`eval/micro_roles.py`): every fighting marine, every half second: fire,
  close in (move toward the zerg), pull back (a short stretch away, started under threat), retreat (4+ tiles away),
  reposition, stand. Toward and away are group against group (along the line from the marines
  around to the zerg around): measured unit to unit, marines retreating through interlaced
  zerglings looked like they chased the ones ahead (watched). Pros: fire 58%, stand 21%,
  reposition 7.1%, close in 5.0%, retreat 4.0%, pull back 2.4%; v0.9: fire 67%, stand 12%, close in
  5.5%, retreat 4.4%, reposition 3.3%, pull back 1.1%. Zerglings got onto a marine 154 times
  against the pros, 246 against v0.9 (same scenarios); pulled back within a second 25% vs 18%. Clips of single pro marines per role:
  `data/interim/videos/role_check/`.
- **Roles instead of the fight model** (CONTROL.md step 4, `gary/agent/roles.py`, hand rules
  `rules/v1`: fire, close in, pull back, retreat into a bunker with room or out of the threat's
  reach; leases enforced). Manifests `v09lease` and `v09roles`, against v0.9:
  | | v0.9 | + leases | + leases + roles |
  |---|---|---|---|
  | 114 home defenses | -77 | -75 | **-44** (-37 on the first run) |
  | immediate 9-pool, held / lost | 13 / 1 | 12 / 1 | 8 / 2 |
  | 7:00 rush, held / lost | 16 / 0 | 16 / 0 | 16 / 0 |
  Leases alone change nothing measurable. The roles' hand rules beat the learned fight model in
  pro home defenses by a wide margin, and do somewhat worse against the 9-pool. Their worst home
  defense (1316133c: 15 SCVs lost vs 3) retreats the marines and leaves the SCVs to the lings.
  The first version retreated away from the bunker too (9-pool held 6, lost 5): now a retreat
  goes into a bunker with room first. Videos (pro | v0.9 | roles): `data/interim/videos/roles_vs/`.
  Then: no walking away at home (a Command Center within 14 tiles: only into a bunker, else the
  army fights with the SCVs), and SCVs fighting with the group count in its strength. Home
  defenses **-28**, immediate 9-pool held 11 / lost 0, 7:00 rush 16 / 0 (38 buildings): the
  roles' hand rules now beat v0.9 on the home defenses by 49 points and lose no rush game. Still
  bad: 1316133c (17 zerglings at the base, the roles hardly act, the pulled SCVs die: 15 lost,
  v0.9 3, the pro 8).
- **A learned role model** (CONTROL.md step 5: `ingest/role_dataset.py`, `gary/policy/roles.py`,
  `train/roles.py`): the pros' units in the 552 training home defenses, every half second, the
  fight as the Terran sees it plus each unit's motion and how many enemies target it, labeled
  with its role (17,522 snapshots, 48,344 units). Held out: 77% right (always "fire": 52%); recall
  / precision fire 0.87 / 0.92, close in 0.53 / 0.46, pull back 0.56 / 0.21, retreat 0.46 / 0.53,
  stand 0.92 / 0.91. In play (`v09roleml`, the same skills): home defenses **-98** (hand rules
  -28, v0.9 -77), immediate 9-pool held 9 / lost 3, 7:00 rush 16 / 0. It names "stand" for 28%
  of fighting marine time (no command), and fires less: it learned what the pros' units were
  doing, mostly the continuing effect of earlier commands, not when a player decides something.
  Then decisions (`train/roles.py --decisions`): a unit's role only where it changed from half a
  second before, else "keep" (70% of labels). Held out, recall / precision: fire 0.48 / 0.37,
  close in 0.47 / 0.25, pull back 0.40 / 0.24, retreat 0.15 / 0.10. In play: home defenses -70
  (states -98, hand rules -28, v0.9 -77), immediate 9-pool 11 / 2, 7:00 rush 16 / 0.
- **RL on roles** (`ingest/role_distill.py`, `train/roles_rl.py`): RL needs a model to start from
  and the best decisions were the hand rules, so they were distilled into the role network first
  (v0.10 playing the 552 training defenses, its decisions as labels: home defenses -31 unweighted,
  -71 with rare roles weighted up). Then 60 rounds on the training home defenses (32 positions x
  8 draws, roles drawn per unit, per-unit PPO, KL to the start): validation -97 -> -74 at round
  30, then drifting back (-89 at 60), as the command model's runs did. Held out, round 30: **-28**,
  the same as the hand rules. RL on roles is stable and reaches the rules, not beyond them yet.
- **Positioning before contact** (zerglings reach Gary's marines more often): while zerglings
  approach (nearest 7-16 tiles, closing), pros' marines stand 37% of the time, attack-move 30%,
  move across 17%, toward 8%; v0.10's attack-move 60% and stand 23%; contacts per marine-minute
  1.32 vs 1.63. 72% of those attack-moves were v0.10's own close-in role sending marines at
  zerglings that were coming anyway. A brace role (`roles.py`, option `brace`): no closing in
  while the zerg come; units ahead of the pack step back, units charging stop. With the fight
  starting at 16 tiles instead of 8 it was worse (home defenses -57, 9-pool 8 / 3: close in
  chased from farther); at 8 tiles (`v010brace`): attack-move 53%, stand 28%, contacts 1.58,
  home defenses -32, a tie with v0.10. Not adopted; the approach gap stays mostly open. Next: intents, and
  the first experiment (one model doing the fight's timing vs intents plus a stutter-step skill).
- **Most urgently missing:** stutter-stepping (a timing problem, see above); spotting the pool in
  time when the scout checks the Zerg's start last; terrain in the fight model; the screen (SCVs
  in front of marines); wall-offs.

### v0.8 (October 2026): fight model trained by reinforcement learning (in progress, #2)

- **What it is:** v0.7 with its command model trained further by reinforcement learning
  (`train/fight_cmd_rl.py`) on real home defenses from training games (498 pro positions, the pro
  Zerg's attack; Gary playing as v0.7 otherwise) and on `home_defense` drills, kept close to the
  imitation model; 54 validation defenses picked the checkpoint (round 70: −145 → −86). With it
  v0.8 carries out every command type again (no guard rail).
- **Results** (114 held-out home defenses, 8 draws): **−61**, 1.8 SCVs lost (v0.7 −100, 2.0;
  pro +29; nothing −260): the first learned fight model clearly better than the guard rail
  (about three times the noise). Its moves stay pro-like (about half toward the zerglings);
  pushed further, training drifted toward longer moves away from them, which validation caught.
  Immediate 9-pool: holds 1 of 8 (v0.7 2): still decided by macro and placement.
- **How we got here:** drills alone taught it to run away (nothing to defend) or overfit them;
  drills with something to defend helped some; training on real positions with real validation is
  what transferred. Replays of each stage: `eval/record.py`, and the trainer records at every test.
- **Fights share Gary's hands** (drills' Gary, now the `drill` manifest in `gary/agent/manifests.py`; `train/fight_cmd_rl.py`): drills got
  a macro chore (checking the Command Center between fight commands), camera interruptions and a
  random APM budget; the command model can take Gary's hand state as input (APM tokens left,
  production waiting, time since the last macro action, camera on the fight); each command costs a
  little in the reward. Retrained like v0.8's run (from imitation; run 6): the same score on the
  114 home defenses (−63 vs −61) with 9% fewer actions (77 vs 85 per play; "nothing" 54% of
  decisions vs 23%), reached in 40 rounds instead of 70. Not adopted (no gain in these scenarios,
  which ask little of macro). Continuing v0.8's own model instead (run 5) slid back at once.
- **A fuller score** (`eval/score.py`, used by scenarios, drills and RL rewards alike): deaths;
  damage as partial credit (HP lost times value, half weight, less for the regenerating Zerg and
  for repairable buildings; healing counts back); spellcasters' energy spent; and enemy fighters
  still near a Terran base at the end, against the Terran (so backing off a defense doesn't pay).
  Same ranking on the 114 home defenses: pro +1, v0.8 −91, v0.7 −130, v0.3 −161, nothing −302.
- **RL with the fuller score** (run 7, from imitation, with the shared-hands changes): validation
  −172 → −126 by round 40, then the drift toward backing off returned (slower than before);
  the 114 home defenses: −110 (v0.8 −91 on the same score). Seven RL runs in, the fight model
  peaks near v0.8's level after 40–70 rounds and then drifts; more reward tuning looks like
  diminishing returns. What it can't see is a likelier limit: terrain, recent damage, where the
  threats come from.
- **Most urgently missing:** holding early pools (macro, placement, walls; v0.9); terrain in the
  fight model; the screen (SCVs in front of marines).

### v0.7 (October 2026): defense fundamentals (#2)

- **What it is:** v0.6 with the basics a player does in a home defense, as rules, each found by
  watching Gary and the pro side by side in the same scenario and then counted on the suite:
  - **finish what it started:** an unfinished building nobody builds (its SCV was killed) gets
    another SCV (all versions; unfinished buildings left: 0.20 → 0.07 per scenario, pro 0.04)
  - **produce during fights:** after each fight command, production gets a turn, not chores like
    refilling gas (marines finished in 45 s: 1.5 → 2.4, pro 2.1)
  - **load the bunker** when zerglings come at it (pro ~1 load per scenario)
  - **workers pulled by v0.3's rule**, first in a fight, faster; the command model no longer
    commands SCVs
  - **no plain moves or stops from the model** for fighting units (a guard rail: they took
    marines out of fights, as watching Gary vs the pro showed; −129 with them, −117 without, the
    same as no model in fights at all), until reinforcement learning teaches when a move helps
- **Pro-speed hands** (all versions, live too): the `pro` profile is fitted to pro replays: from
  selecting units to the next targeted command pros take 168 ms (median, home defenses), Gary's
  old b_rank hands 504 ms. Gary now gives 107 commands a minute there (b_rank 80; the pros 185
  effective: the rest is Gary's decision loop, not its hands). With them: home defenses v0.7 −92,
  v0.3 −131, v0.6 −185; the immediate 9-pool: v0.3 holds 4 of 8, v0.7 2.
- **Results** (b_rank hands; 114 home defenses, 4 draws): **−117**, 2.1 SCVs lost: the first Gary better than
  v0.3's −157 (v0.6 with the first three fixes −195; pro +29; nothing −260). Against the
  immediate 9-pool it holds 2 of 8 seeds, like v0.3: that's decided by placement and macro
  (bunker, marines, walls in time), not by fight micro.
- **First RL on micro drills** (`gary/drills.py`: marines and medics vs zerglings, made-up fights
  on real maps as preplaced units, watchable replays; `train/fight_cmd_rl.py`): held-out drills
  −281 → +71 in 90 rounds (doing nothing +24), but it learned to **run away** (its moves go a
  median 860 px from the zerglings, never toward them): the drills have nothing to defend and the
  scripted zerglings re-target only once a second. On the 114 home defenses without the guard
  rail it barely helps (−126 → −121); in 07720d60, a marine fight, it helps a lot (−428 → +166),
  because the replayed Zerg can't punish a retreat. The guard rail stays; drills need something
  to defend and zerglings that chase.
- **Second RL run** with a `home_defense` drill family (a real base, SCVs mining, zerglings
  coming for the mineral line; everything lost counts) and zerglings that chase, trained together
  with `mm_vs_lings`: held-out `home_defense` +9 → +152 (attack-move +103, nothing −16) with
  healthy moves (~150 px, a third toward the zerglings); on open ground it drifted toward standing
  and backing off (moves 171 → 389 px), so the run stopped at round 40. On the 114 home defenses
  **without the guard rail: −81** (imitation model −126; v0.7 with its guard rail −92), moving
  like the imitation model (232 px, 43% toward the zerglings): the first learned fight model at
  least as good as the guard rail, within the noise (±14).
- **Third run**, `home_defense` only, from the second: drills +152 → +183, but the home defenses
  went back to −100 (moves longer, 281 px, fewer toward the zerglings): past a point, getting
  better at drills means getting better at drills. Neither RL model is clearly better than the
  guard rail; the drills miss too much of a real defense (the worker pull, bunkers, terrain,
  buildings, how the Zerg attacks).
- **Most urgently missing:** the pulled SCVs fight as a blob; the pros put them between the lings
  and the marines (a scripted "screen" next, then the ways for a model to learn it: unit features
  for the relation, synthetic micro drills with RL); macro against the immediate 9-pool.

### v0.6 (October 2026): the command model remembers (#2)

- **What it is:** v0.5 with a command model that also sees Gary's own commands of the last 8 s:
  per unit, what it was last told (kind, how long ago, where to), and the last 6 commands as
  extra tokens (`gary/policy/fight_memory.py`). In training these are the pro's own preceding
  commands (fight set v3 keeps unit IDs, fight centers and every command); in play, the human
  interface's log of what Gary's hands did.
- **Results:** offline, memory helps most with where to send units (destination within one cell
  54%, without memory 30%), then targets (57% vs 50%), selection IoU 0.70 vs 0.65, command type
  0.56 vs 0.49. Pro scenarios: −173 net, 2.7 SCVs lost (v0.5 −191, 3.2; pro +74; nothing −255).
- **What the pros do that Gary doesn't (counted in the data):** worker drilling. The pro
  right-clicks SCVs onto a far mineral patch so they pass through each other and the zerglings
  (mining workers don't collide), then attack-moves when the stack is on top of the lings. In the
  45 decisive scenarios the pro drilled in 22–24% (in the rest 7–10%), and those are the biggest
  swings (the pro's edge over doing nothing: 441–475 with a drill, ~290 without), about a third of
  the pro's total edge. A two-step, precisely timed trick like this isn't learned from clicks.
- **The suite was partly wrong:** 14 of those 45 scenarios were the Terran attacking (10 bunker
  rushes), which Gary's macro never plans. The picker now keeps only defenses at the Terran's home
  (114 games, one fight each). Re-scored there: pro +29, **v0.3's scripted worker pull −157**,
  v0.6 −209, v0.5 −211, v0.4 −216, nothing −260. On plain defense every learned fight model is
  worse than v0.3's simple rule. Drilling: 18% of these defenses, about a quarter of the pro's
  edge ([#21](https://github.com/vibrunazo/gary/issues/21); bunker rushes:
  [#22](https://github.com/vibrunazo/gary/issues/22); both are advanced techniques for later
  intents, not now).
- **Most urgently missing:** the fundamentals of defense, measured on this suite and on the
  immediate 9-pool (`eval/vs_rush`).

### v0.5 (October 2026): fight command model (#2)

- **What it is:** v0.4 with the fight model replaced by a command model: in a fight, every half
  second Gary draws the next command a pro would give (its type, which of Gary's units it goes to,
  up to 12, and its target unit or point), instead of an order per unit that Gary then regroups.
- **New:** `gary/policy/fight_cmd.py` and `train/fight_cmd.py` (commands rebuilt from the fight
  set: units told the same thing in the same half second; 0.7M training commands); its encoder
  starts from the fight model's; destinations as cells of a 32x32 grid around the fight.
- **Results:** offline (held-out games): selection IoU 0.74 (all own units: 0.55), target 52%
  (nearest unit: 27%), destination within one cell 32% (staying put: 19%); command type 59% when
  the pro commanded (most common: 65%, rare commands are weighted up). Pro scenarios (45, 4 draws
  each): −192 net, 2.8 SCVs lost (v0.4: −207, 3.3; pro +74; nothing −255). It now pulls SCVs,
  attack-moves, stims and sends workers back to mining, but in groups of 1–4 where the pro pulls
  12, and about one command every 1–2 s against the pro's ~1 per second.
- **Hands are not the bottleneck:** in fights pros select 3.9 units per command on average (5%
  of commands: 12); the model picks ~3. Of those, only 1.7 got the order; with the camera on the
  group, a wider drag box, reusing the selection and camera hotkeys, 2.2 do and Gary gives 24
  orders per scenario instead of 19, but the score stays (−193). With hands twice as fast (46
  orders, the pro's count) it's −210, and sampling closer to the model's likeliest commands
  (temperature 0.5, 0.25) gives −189: what Gary decides is what's missing, not how fast.
- **Wider view (fight set v2):** the fight snapshot now takes Gary's own units from 768 px (the
  whole mineral line; up to 64 units). Retrained on it (0.75M commands; selection IoU 0.65 vs
  0.43 for all own units, target 50%, destination 31%), Gary's commands grow to the pros' size
  (3.7 units chosen, the pros' real average is 3.9), but the score stays (−191).
- **Most urgently missing:** coherence over time. The model decides each command from the
  current snapshot alone, so Gary switches plans every second or two (move, attack-move, back to
  mining, move) where a pro holds one for several seconds (evacuate the mineral line, then come
  back): the command model needs memory of its recent commands, or a slower plan (intent) above it.

### v0.4 (October 2026): learned fight model (#2)

- **What it is:** v0.3 plus the fight model: whenever enemy fighters are near Gary's units, a
  transformer trained on 7.2M pro TvZ skirmish snapshots gives each unit near the fight an order
  (attack which unit, move where, attack-move, gather, repair, stop, hold, stim), carried out with
  human hands, one group per half second. Fights come first and may interrupt chores.
- **New:** fight data (resim `--fights`), fight model and training, env observes weapon cooldown,
  order target and carrying, chat announcement of the version and models, screencast-style action
  overlay in POV videos.
- **Results:** offline, the right action 55% of the time when the pro acted, the right target 35%
  (21% for "nearest unit"). In games, no better than v0.3 yet (8 seeds: immediate rush 5 lost; 7:00
  rush 1 won, 6 ahead). In pro scenarios (`eval/scenarios.py`: 45 early skirmishes from held-out
  games where the pro's control mattered; net value over 45 s, zerg lost minus terran lost): the
  pro +74, v0.3 −194, v0.4 −253, doing nothing −255. The fight model gives about 14 orders where
  the pro gives about 40, and rarely commits to what decided these fights: pulling a dozen SCVs
  with attack-move while marines kite. Sampling decisions from the model (instead of fixed
  thresholds) scores −207, and is now the default. Reinforcement learning from scenarios (`train/fight_rl.py`: 40 rounds
  of 512 plays, group-relative advantages, reward-to-go over 20 s, KL to the imitation model) left
  the held-out score where it started (−222 → −217); on 4 scenarios it trains and is scored on it
  gains about +90, so the loop learns but doesn't yet generalize from this much play.
- **Most urgently missing:** a fight model that acts like the pros in those scenarios (the
  scenarios are now the test); holding the immediate rush through the macro (bunker and marines
  in time).

### v0.3 (October 2026): learned macro and learned army

- **What it is:** v0.2's learned macro plus the army model: where each army cluster goes, move or
  attack-move, and a fight estimate that holds back attacks expected to lose army share. Scripted
  early scout and worker-defense reflex.
- **New:** army model with 3-minute enemy memory and fight estimate; armies as location clusters
  ordered by drag box; tile fallback for town halls; mining at Gary's own bases only; idle-worker
  sweep; actions recorded in words in the POV log.
- **Results** (Fighting Spirit, steered to standard bio with `--style 1`, 8 seeds,
  `eval/vs_rush.py`): against a zergling rush that attacks at 7:00, 1 win and 4 games far ahead at
  14:00, 3 nearly lost; against an immediate rush, 5 lost, 2 nearly lost, 1 holding.
- **Most urgently missing:**
  1. Holding early all-ins (bunker and marines timed to an early pool): [#2](https://github.com/vibrunazo/gary/issues/2).
  2. Closing out won games (armies advance one or two grid cells per order): [#3](https://github.com/vibrunazo/gary/issues/3).
  3. Micro: [#4](https://github.com/vibrunazo/gary/issues/4).
  4. Live play: the bridge's town-hall placement check is a tile off: [#5](https://github.com/vibrunazo/gary/issues/5).

### v0.2 (October 2026): learned macro

- **What it is:** production decided by the macro model, trained on ~14k pro TvZ games; v0.1's
  scripted army (attack-move with every 16 units).
- **New:** macro model and executor for the whole Terran tech tree; waits for busy buildings;
  never takes a decision under 5%; count caps learned from pros.
- **Results:** plays pro-like builds when steered (`--style 1`); unsteered, it can drift into tech
  paths without building the units. Against the 7:00 rush, 2 of 4 seeds won.

### v0.1 (October 2026): scripted Terran

- **What it is:** a fixed one-Barracks expand into marines, attack-move with every 16 marines.
- **Results:** loses to any early pressure; no defense at all.

### v0 (October 2026): hello world

- **What it is:** mines and makes workers through the human interface. Proves the loop works.

## Keeping this file

- **A new version:** add its column right after "Now" (newest first; older versions are a
  horizontal scroll away), update "Now", and add a section on top.
- **When the table gets too wide:** keep the latest versions as columns; older versions keep their
  sections below, and git history has the old tables.
- **Day-to-day tasks** (bugs, next steps, ideas) belong in [GitHub Issues](https://github.com/vibrunazo/gary/issues),
  not here: this file is the snapshot per version.
