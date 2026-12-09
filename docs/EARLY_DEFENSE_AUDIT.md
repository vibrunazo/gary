# Early rush and cheese defense: the 0-game audit (Task 40a)

This audit covers all three races, and it played no new games and changed no bot code. It looks at every early loss
in Gary's existing games and splits it into three layers:

1. **Detection:** what Gary saw, and when.
2. **Macro:** what Gary built in the crisis.
3. **Fight:** how its units and workers fought.

It then compares each layer with what held-out modern pros do against the same rush. Section 5 is the blueprint for
Task 40b, with its bars written before any drill.

**Source:**
- the tool: `eval/early_defense_audit.py`;
- its tests: `tests/test_early_defense_audit.py`;
- the data (outside git): `runs/t40a/` (`pros.json`, `gary.json`, `report.txt`).

```
python -m eval.early_defense_audit pros
python -m eval.early_defense_audit gary --rounds T36Da T36Db T36Ga T36Gb SB39a ... SB39i GT330a GT330b GT331a \
    GP330a GP330b GP331a ZB337g ZB337h ZB337o ZF337g ZF337h ZF337o ZV337g ZV337h ZV337o \
    --bench runs/t39b/B003_tvz runs/t39b/B003_pvz runs/t39b/B003_zvt runs/t35/B002_tvz runs/t35/B002_pvz runs/t35/B002_zvt
python -m eval.early_defense_audit report
```

## 1. Method

**The rush class.** It is read from the attacker's own build items: the replay's commands, through
`ingest/build_orders.py`. The same rule applies to the pros' games and to Gary's. The cut-offs were set on
Steamhammer's named openings:

| Opening | Pool ordered at |
|---|---|
| 4 pool | 36 s |
| 6 pool | 42 s |
| 9 pool | 54–55 s |
| overpool | 66 s |
| 12 pool | 84 s or later |

The classes:
- **Z `pool_4`:** a Spawning Pool by 45 s, before a second Hatchery.
- **Z `pool_9`:** a Spawning Pool by 70 s, before a second Hatchery.
- **Z `ling_flood`:** 12 Zerglings by 3:00, or 16 by 4:00.
- **T `rax_rush`:** a second Barracks by 2:00 with no Refinery by 2:30, or 8 fighters by 3:30 with no second
  Command Center by 4:00. This covers BBS, proxy BBS and 11 Rax.
- **T `bunker_rush`:** a Bunker by 2:30 against an opponent that is not rushing.
- **P `gate_rush`:** a second Gateway by 2:30 with no Assimilator, or 4 Zealots by 3:30 with no second Nexus by 4:00.
- Everything else is **`macro`**, the baseline.

**The defender's measures** come from its own items:
- its first static defense, and its first fighter;
- its fighters by 3:30 and 4:30;
- workers ordered from 2:00 to 5:00;
- its second town hall, first gas and first tech building;
- cancels.

**Gary's records add three readings:**
- **The door:** the first enemy fighters seen within 10 tiles of one of Gary's buildings, or at its main or natural.
- **Seen before the door:** the rush building, and the first enemy fighters.
- **In the window from 30 s before the door to 90 s after:**
  - the posture's start, and the pull rule's notes;
  - the macro decisions, both chosen and top-1 odds, by kind;
  - the bank, supply blocks, and the deaths of its own fighters (with the `alone` flag).

**An early loss** is either of these:
- eliminated before 8:00, unless Gary typed gg;
- workers down to half of the most it had before, at any point from the door to 8:00, from 8 workers or more.

**The games:**
- **Gary's:** 504 games — 28 league rounds plus Steamhammer B002 and B003. Steamhammer is used read-only and never
  trained on.
- **The pros':** 1,598 held-out modern games, 3,196 defender-games.

Gary's own early-pool drills give the Terran 16 rush games: T36Da/Db (`gz1dev+told9`) and SB39d/e. The other rush
games come from Steamhammer. Gary's own rushes don't reach the Protoss's base in GP330 or SB39f–i (door at 8:00 or
later), so those count as "held".

## 2. What the pros do against a rush

These rows come from the held-out modern games. Each row compares the defender against a rush class with the same
defender against `macro`.

| Defender vs | Rush class (games) | First fighter | Fighters by 3:30 | Workers 2–5 min | Second hall | Gas | Tech | Static by 5:00 |
|---|---|---|---|---|---|---|---|---|
| PvZ | pool_9 (33) | 1:57 (macro 3:22) | 5 (1.5) | 14 (24) | 3:04 (2:31) | 3:44 (3:10) | 4:14 (3:39) | 79% (92%) |
| PvZ | ling_flood (29) | 1:56 | 8 | 14 | 2:53 | 4:12 | 4:54 | 66% |
| TvZ | pool_9 (16) | 2:18 (2:17) | 6 (5) | 30 (20) | 2:58 (2:44) | 3:13 (2:53) | 3:49 (3:32) | 12% (20%) |
| ZvT | rax_rush (20) | 2:53 (2:53) | 4 lings (2) | 14.5 (16) | 1:37 (1:38) | 2:00 | 2:53 | **90% (60%)** |
| ZvT | bunker_rush (6) | 2:54 | 5 | 16 | 1:36 | 2:00 | 2:52 | 83% |
| ZvP | gate_rush (31) | 2:06 (2:07) | 12 lings (4) | 5 (14) | 2:02 (1:59) | 2:42 | 5:10 (3:40) | 39% (6%) |
| TvP | gate_rush (36) | 2:17 | 7 (7) | 17 (21) | 4:15 (3:31) | 1:38 | 2:29 | 67% (62%) |
| PvT | rax_rush (41) | 2:10 (2:38) | 7 (7) | 17 (24) | 3:28 (3:07) | 2:00 (1:37) | 2:25 (2:01) | 7% (3%) |

**How pros react:**
- They answer a rush with **units first:**
  - PvZ: Zealots 85 s earlier;
  - ZvP: three times the Zerglings;
  - ZvT: a sunken in 90% of games.
- They **delay the natural, gas and tech** by 20–75 s.
- They **cut some workers:**
  - PvZ: 14 against 24;
  - ZvP: 5 against 14 drones;
  - PvT: 17 against 24.
- They **do not panic in TvZ against a 9 pool.** Pros' 9 pools are not all-ins, and pros do not 4-pool in modern TvZ
  (no `pool_4` games).
- Against a rush, pros lose before 8:00 in only 0–20% of games.
- **Mirrors (ZvZ, PvP) are excluded.** There `pool_9` / `ling_flood` / `gate_rush` are the standard openings: ZvZ has
  166 / 161 games, PvP has 316 `gate_rush` games, all with the same results as `macro`.

## 3. Gary against rushes, layer by layer

### 3.1 The layers by race

This table covers the rush classes only. The pros' numbers are in §2.

| Gary | Games | Rush building seen before door (lead) | Fighters seen before door (lead) | Posture on (after the door) | Static by door + 60 s | Pull (after the door) | Over the pull's cap at the base | Window: SCV chosen / SCV top-1 | Deaths alone | Workers 2–5 |
|---|---|---|---|---|---|---|---|---|---|---|
| T early loss | 20 | 13/20 (0:45) | 16/20 (0:36) | **0/20** | **2/20** | 20/20 (+42 s) | **12/20** | 203/418 / **210/418** | **58/64** | 12.5 |
| T held | 29 | 18/23 (2:43) | 21/23 (1:18) | 5/23 (−64 s) | 14/23 | 14/23 (+124 s) | 10/23 | 191/655 / 169/655 | 38/73 | 14 |
| P early loss | 3 | 2/3 (0:50) | 3/3 (0:35) | 0/3 (none exists) | 1/3 | 3/3 (+53 s) | 1/3 | 29/51 / 26/51 | 4/4 | 8 |
| P held | 16 | 13/15 | 14/15 | 0/15 | 12/15 | 4/15 | 10/15 | — | 37/54 | 15 |
| Z early loss | 5 | 2/5 (0:51) | 4/5 (0:12) | 5/5 (**+88 s**) | 2/5 | **0/5 (no rule)** | 4/5 | drones 27/286 / **155/286** | 9/29 | 9 |

**Detection by map size** (rush games only):

| Gary | Maps | Rush building seen before the door (lead) | Median door |
|---|---|---|---|
| T | 2-player | 8/13 (1:11) | 3:53 |
| T | 4-player | 23/30 (1:03) | 3:13 |
| Z | 2-player | 1/3 (0:41) | 2:39 |

The **2-player maps** are Odyssey-RE and Colorless Fate; the other six have four starts. The Terran sees the rush
building on both, but only about a minute before the door. That is too late for its build to answer, unless the
answer is already in its plan.

**The macro rounds:**
- 405 macro-class games: GT330/331, GP330/331, SB39, T36G and Z\*337.
- Early losses: **0** of 255 Terran games and 0 of 150 Protoss games.
- Posture starts: 2 of 255 Terran games, the seenalarm Odyssey false starts (`docs/DIRECTIVES.md` §17).

These are the guardrail baselines.

### 3.2 Terran (gt1dev)

**Detection:**
- The pool was seen, done, at 1:46–1:55 in most of the 2-player and B003 games.
- gt1dev carries `noalarm`: no rush posture reads that sighting.
- Seenalarm (T36Da) started in 5 of its 8 rush games. The three misses:
  - KnockOut and Octagon (4-player): the pool was seen 11–15 s after the Zerglings reached the door.
  - Colorless Fate: the pool was never seen. This map has **2 starts** (checked with `MapInfo.from_game`), not 4 as
    §17.1 said. §17.1 is corrected.
- **Colorless Fate is a scouting blind spot across races:** the rush building was never seen in T36Da/Db, B003 TvZ and
  PvZ k6, or B002 ZvT k6. That is Task 39b's unseen-wall case (`scoutpath`).
- **The missing trigger is the doorstep:** enemy fighters at Gary's buildings before 4:00. It was seen in 16/20 losses,
  with a median door of 3:13 on 4-player maps.

**Macro:**
- **MacroNet's own top choice in the crisis window was an SCV in half its decisions** (210/418). It sees enemy type
  counts only — no place, no distance, no threat (`gary/policy/macro.py`).
- **The dice decoder draws off the top choice in 48% of the crisis decisions.** B003 k6 is an example:
  - the decoder took a Factory at 12%, Supply Depots at 20–25%, and SCVs at 29–33%;
  - the Marine was rated 45–69% at the same time.
  - This also happens in the games Gary held (53%), so it does not decide the losses on its own.
- **No static defense in 18/20 losses by door + 60 s,** against 14/23 in the games held.
- **Seenalarm's one-base defense works when it starts:** T36Da had 2/8 early losses, T36Db 5/8.
- **Supply blocks:** 12/20 losses against 11/23 held. Coach Q5 on k6:
  - blocked at 12/10 at 3:13 with 324 minerals;
  - the Supply Depot at the natural front was lost;
  - Gary was idle for 26 s of the 30 s before.

**Fight / pull:**
- **Marines die alone:** 58/64 deaths in the window, against 38/73 in held games.
  - 48 of the 72 deaths around the door were at the natural, last ordered by the role layer.
  - The Barracks stands at the natural's front in 23/29 of the games held and 14/20 of the losses (Gary's placement).
  - The rally is the main's ramp (`rally: ramp`), so a new Marine walks past the Zerglings.
- **Coach Q4:** "no army decision ... the army model was not asked". The commit model has no group to send at 2:30–3:30.
- **The pull came, but late:** a median of 42 s after the door.
- **Two gaps in `PullRule`** (`gary/agent/fight.py`):
  1. **The cap:** `max_enemy: 8` was set for human game 1's 9:00 mutalisks, but it also stands down against 9 or more
     Zerglings. More than 4 supply was at the base in 12/20 losses (k6: 13 lings at the main).
  2. **The natural:** the pull counts only enemies within 10 tiles of a *completed* town hall. Zerglings at the
     natural's Barracks and Supply Depot, with no Command Center there, never call it.

### 3.3 Protoss (gp1dev)

**Detection:** the 6-pool's pool was seen done at 1:48, 39 s before the door. B002 k7 saw the pool at 1:55.
**gp1dev has no rush posture at all.**

**Macro:** **Nexus first while the pool was known:** at 2:18 and 1:55 (B003 k5 and k6).
- **B003 k6 (4 pool):** no Zealot ever. The Cannon was ordered at 3:56, after the door at 2:32.
- **B003 k5 (6 pool):** the first Zealot came at 6:30, the Cannon at 2:36.
- **The pros against `pool_9`:** a Zealot at 1:57, 5 fighters by 3:30, and the Nexus 33 s later than in macro games.

**Fight / pull:** the pull ran 3/3, but late (+53 s). On Colorless Fate (B003 k6), Gary's natural Nexus was still
building, so the pull had no town hall to guard there until the main was hit. Its Zealots died alone (4/4).

### 3.4 Zerg (gz1dev)

**Detection:** ZergPosture counts only enemy fighter supply against its own army (`threat >= own + 8`). It
**ignores the buildings it sees:**
- **ProxyBBS (B003 k4):** the proxy Barracks were seen at 1:58 and 2:09, 12–17 tiles from Gary's buildings. The
  Marines were at the natural from 2:39. The alarm came at 4:08.
- **BunkerNatural (B002 k3, k4):** an enemy Bunker was seen *at Gary's natural* at 2:20 and 1:58. The alarm came at
  5:13 and 4:22.
- **BBS (B002 k6):** 6 Marines were seen at the enemy's base at 3:01. The alarm came at 3:52, with 8 Marines at the
  natural.

Overall the alarm came **88 s after the door** (median of the 5 losses).

The alarm also **flaps:**
- B003 k4: 5 switches from 4:08 to 4:52;
- B002 k4: 7 switches from 4:22 to 5:31;
- the switches came 1–51 s apart, while the threat sat at the margin (threat 8–11 against army 1–3).

**Macro:**
- **The alarm forbids drones** (`alarm_drones`, the AlarmDefense build): drones were chosen in 27/286 window decisions,
  while MacroNet's top-1 was a drone in 155/286.
- The pros against `rax_rush` cut only 1.5 drones, and build a sunken by 5:00 in 90% of games (60% against macro).
- **Gary's first sunken came at 3:09–4:05.**

**Fight / pull:**
- **gz1dev runs no pull rule at all** (no fight `before` rules), so drones never defend. This matters most against
  the bunker rush, where pros pull drones onto the SCV.
- Zergling deaths were less often alone (9/29); most were at the natural and the main.

## 4. Root causes, ranked

Each fix is tagged as one of three kinds:
- **[sig]**: a bug or a missing signal;
- **[mac]**: a macro or posture reaction;
- **[fight]**: a fight or pull change.

| # | Race | Kind | Root cause | Evidence | Fix (Task 40b) |
|---|---|---|---|---|---|
| 1 | T, P, Z | sig | No shared rush perception: the posture triggers read a building on a timer (T seenalarm) or the fighter supply (Z), and the Protoss reads nothing; MacroNet sees no place or threat | §3.1: 0/20 T postures, P none, Z +88 s; MacroNet's top-1 SCV in 50% of crisis decisions | One race-keyed `RushSignals` in `gary/agent/sightings.py`'s memory, listed below |
| 2 | Z | sig | ZergPosture ignores proxy production and static defense | ProxyBBS seen 2:10 before the alarm; a Bunker at the natural seen 2–3 min before | The alarm also from `proxy` or `static_near`; a lower margin while `door_supply` lasts before 5:00 |
| 3 | T, P | fight | PullRule stands down against more than 8 Zerglings, and ignores a natural without a town hall | 12/20 T losses over the cap; pull +42 s / +53 s | The cap only after 6:00 (time-keyed); the door's buildings count when no hall is there |
| 4 | T | mac | gt1dev has no rush posture (`noalarm`); seenalarm misses on 4-player maps and false-starts on hatch-first | T36Da 2/8 against T36Db 5/8 early losses; static by door + 60 s in 2/20 losses against 14/23 held | Seenalarm v2 on `RushSignals`: pool with one hatchery seen, or `door_supply` ≥ 2 before 4:00; one-base defense (Bunker, Marines, SCVs mining, gas and Command Center held) |
| 5 | P | mac | gp1dev has no rush posture; Nexus first while the pool is known | B003 k5/k6; the pros' Zealot at 1:57 and Nexus +33 s | A PvZ posture: Gateway and Zealots first; a Forge and Cannon if the Nexus is already up; the Nexus held if not started |
| 6 | Z | mac | The alarm flaps, and forbids drones | 5–7 switches per game; drones 27 chosen against 155 top-1 | Hysteresis (on for at least 30 s, off only below the margin); `alarm_drones` off; a sunken at the natural on alarm |
| 7 | T | fight | New Marines walk to the ramp past the Zerglings and die alone | 58/64 alone, 48/72 at the natural; no army decision (Q4) | While the posture is on: rally to the Bunker or main Command Center; hold until a group of 4 or the Bunker is loaded |
| 8 | Z | fight | No drone pull (the bunker or proxy SCV) | gz1dev has no `before` rules | Opt-in `pull` for ZvT/ZvP: workers only, against SCVs and Probes building at the natural |
| 9 | T | mac | The dice decoder draws far off the top in a crisis | 48% off top-1 (53% in held games too) | Not a fix by itself. With #1 as an input, MacroNet's odds move; checked, not scripted |

### The `RushSignals` contract (fix #1)

It is computed from Gary's own sightings and kept in `gary/agent/sightings.py`'s memory:

- `pool_seen_s`, `pool_done`, and `halls_seen`, the enemy town halls seen;
- `rax_n_seen` and `gates_n_seen`, the enemy's production buildings seen, with `gas_seen`;
- `proxy`: enemy production seen within 30 tiles of Gary's buildings;
- `static_near`: an enemy Bunker or Cannon within 12 tiles of Gary's buildings;
- `door_supply`: enemy fighter supply within 10 tiles of Gary's buildings, in the last 10 s;
- `first_door_s`.

It also goes into the records, so the 0-game replay of a trigger is possible.

**The learned successor** (the removal measure for each STOP-GAP below): the same signals as MacroNet / plan-policy
inputs, computed from the pros' replays. A STOP-GAP comes out when the learned build matches its drills without the rule.

## 5. The Task 40b blueprint

### 5.1 Order of work

Each step below has its own gate.

1. **0 games — `RushSignals` and the trigger dry-run.**
   - Add the signals and their records. Then replay the race-keyed trigger *offline* on the 504 games' records. Each
     trigger is a pure function of the records up to each frame, so this needs no game.
   - **Bars:**
     - the trigger fires by door + 10 s in **≥ 85% of rush games** per race:
       - T: 43 games;
       - P: the 18 with a door before 8:00;
       - Z: 6;
     - it fires in **≤ 1% of macro games** per race (T 255, P 150);
     - **0 fires in the mirrors.**
2. **The posture contracts, race-keyed** (fixes #4–#6). Each is a STOP-GAP with an AGENTS.md entry, a named learned
   successor (the signals as MacroNet inputs) and a removal measure (the learned build passes the same drills).
   - **TvZ:** seenalarm v2.
   - **PvZ:** the Gateway posture.
   - **ZvT and ZvP:** the proxy, static and door alarm with hysteresis.
   - **Off in every other matchup:** TvT, TvP, PvT and the mirrors keep today's behaviour. The manifest `vs` sections
     keep them normal, and a test covers it.
3. **The pull fixes** (#3, #8), and the rally while the posture is on (#7), as manifest options for 0-game unit tests on
   recorded frames.
4. **Then drills, then guardrails, then Steamhammer**, as in §5.2.

### 5.2 Pre-registered bars

Written before any Task 40b drill.

**An early loss** is as in §1: eliminated before 8:00, or workers at half their running peak between the door and
8:00. Every arm is paired on map and seed against today's build.

| Check | Set | Today (baseline) | Pass |
|---|---|---|---|
| R1 TvZ rush survival | gt1dev+fix vs `gz1dev+told9`, 8 maps × 2 seeds (16) | T36Db 5/8, SB39d 3/8 early losses | **≤ 3/16** early losses, and workers at 6:00 ≥ the T36Da median |
| R2 PvZ rush survival | gp1dev+fix vs `gz1dev+told9`, 16 games | (no PvZ told9 round yet: played first as the baseline) | early losses ≤ the baseline − 50%, and ≤ 3/16 |
| R3 ZvT rush survival | gz1dev+fix vs gt1dev told to a `rax_rush` style, if the T style table has one; else the R6 openings | ZvT B002/B003: 5/6 rush games early losses | ≤ 2/8 |
| G1 no false alarms | each race's macro set: GT331a (32), GP331a (32), the gz1dev side of a 16-game ZvT macro round | 2/255 T posture starts | **≤ 1 start per 32 macro games** per race |
| G2 no macro regression | the same sets, paired | 0 early losses; median workers and second town hall at 8:00 | 0 early losses; workers at 8:00 within −2 (median); second town hall within +20 s; wins unchanged within the round's noise |
| G3 mirrors safe | TvT, PvP, ZvZ: 4 games each, the same seeds | — | **Identical decisions (record hash) to today's build**: the fix is off there |
| R6 Steamhammer secondary (seeded, pinned openings) | T and P vs 4PoolHard, 6PoolSpeed, 9PoolHatchSpeedAllIn, OverpoolSpeed; Z vs ProxyBBS, BBS, BunkerNatural, 11Rax; 2 seeds each (8 per race) | T 7/7 and P 3/4 early losses (B002/B003 pool games); Z 5/6 | ≤ 3/8 per race. A secondary check only: never trained or tuned on, and no bar depends on it alone |

### 5.3 Validation plan

1. Run the 0-game trigger dry-run (step 1's bars).
2. Run the unit tests on recorded frames: the pull cap, the natural, the rally, the hysteresis, and the race keys.
3. Run the headless drills R1–R3 first, each with `GARY_RUN_NOTE` and `GARY_RUN_SUCCESS`.
4. Run the guardrails G1–G3.
5. Run R6, the seeded Steamhammer check, last.
6. Write up Task 40b's result against these bars. Bars are not changed after a drill.

**What this audit could not measure:**
- the pros' answers to a 4-pool in TvZ and PvZ (none in modern held-out games);
- the place of the pros' static defense (the build items carry no positions);
- a ZvT `rax_rush` drill from Gary's own Terran (no told style of that shape has been checked yet). Task 40b checks
  that first.

## 6. Task 40b-1: the rush inputs, learned (0 games)

Task 40b-1 replaced §5.1 step 2's scripted postures with a learned check: the §4 `RushSignals` as MacroNet inputs,
computed from the pros' replays, then scored offline. No game was played, no posture or override was added, and the six
manifests and `parity.json` are unchanged.

**Source:**
- the inputs: `gary/policy/rush.py` (`RushSignals`), fed by `MacroTracker` in play; `tests/test_rush_signals.py`;
- the data: `ingest/rush_dataset.py` → `data/interim/rush/v1/` (outside git); `tests/test_rush_parity.py`;
- the training: `train/macro.py --rush` (and `--rush-games`, the control);
- the scoring: `eval/rush_eval.py` (`heldout`, `forensics`, `records`, `pros`) → `runs/t40b/` (outside git);
- the pull: `gary/agent/fight.py` `PullRule` (`max_enemy_after_s`, `natural`), option `pullfix`; `tests/test_pullfix.py`
  on `tests/fixtures/pull_frames.json` (`eval/pull_frames.py`).

### 6.1 The inputs

Ten inputs, appended last to the macro features when `FeatureSpec.rush` is set (old checkpoints: empty, unchanged).
The same calculator runs in play and in the data, in the player's own fog-of-war view, for every race and all 6
matchups (it keys on unit-type sets, not on the matchup). All are 0 after 10:00.

| # | Input | Meaning |
|---|---|---|
| 0 | `halls_seen` | distinct enemy town halls seen / 3 |
| 1 | `prod_seen` | distinct enemy Barracks, Gateways and Spawning Pools seen / 3 |
| 2 | `prod_done` | one of them seen finished |
| 3 | `gas_seen` | an enemy gas building seen |
| 4 | `proxy` | enemy production or a Pylon within 30 tiles of the player's buildings, on the player's side of the map / 2 |
| 5 | `static_near` | enemy Bunkers, Cannons, Sunkens or Creep Colonies within 12 tiles of the player's buildings / 2 |
| 6 | `door_supply` | the most enemy fighter supply (x2) within 10 tiles of the player's buildings over the last 10 s / 16 |
| 7 | `door_workers` | the same for enemy workers / 4 |
| 8 | `door_ever` | enemy fighters were seen at the door |
| 9 | `door_since` | seconds since then / 180 |

A floating Barracks, Factory or Starport is never a proxy: off the tile grid, or moved since first seen. Without this,
TvT's scouting Barracks read as a proxy in 39% of the pros' TvT player-games from 1:30 to 5:00; with it, 92 of about 9,300. The data was
re-extracted for every game that had a proxy (6,980).

**Coverage:** 37,494 of 37,494 macro games (the PvP macro arrays were rebuilt for this: they were missing on disk), 0
failed; 1.2 s a game, about 2.5 h with 6 workers. **Parity:** play's calculator and the data's files are equal on 7
recorded player-games (ZvT proxy Barracks, Bunker rush, TvZ and PvZ pools, a ZvZ mirror's both sides): max difference 0.

### 6.2 Held-out pro games

Each dev model's exact recipe, retrained twice: the **control** (the games with the inputs' files, no inputs) and
**rush** (the same plus the inputs). **rush0** is rush with the inputs zeroed (the ablation). All four are scored on the
same held-out games. The rush subset is the modern held-out games where the opponent rushed (pool_4, pool_9,
ling_flood, rax_rush, bunker_rush, gate_rush), the defender's rows from 1:30 to 5:00, mirrors scored apart.

| Race | Model | Features | Top-1 | Top-3 | Non-routine top-1 | Timing (s) | Subset top-1 | Subset top-3 | Subset P(fighters) | Subset P(worker) |
|---|---|---|---|---|---|---|---|---|---|---|
| T | deployed (gt1dev) | 431 | .4750 | .7798 | .4027 | 2.56 | .5703 | .9090 | .271 | .440 |
| T | control | 430 | .4755 | .7797 | .4037 | 2.57 | .5667 | .9123 | .268 | .445 |
| T | rush | 440 | .4745 | .7790 | .4033 | 2.57 | .5700 | .9146 | .271 | .442 |
| T | rush0 | 440 | .4738 | .7783 | .4087 | 2.59 | .5658 | .9109 | .273 | .432 |
| T | the pros | | | | | | | | .274 | .455 |
| P | deployed (gp1dev) | 378 | .5016 | .7915 | .4236 | 2.14 | .5780 | .9169 | .230 | .422 |
| P | control | 375 | .5009 | .7905 | .4231 | 2.14 | .5783 | .9198 | .229 | .419 |
| P | rush | 385 | .5014 | .7909 | .4235 | 2.14 | .5747 | .9195 | .230 | .421 |
| P | rush0 | 385 | .4995 | .7896 | .4254 | 2.15 | .5680 | .9169 | .234 | .420 |
| P | the pros | | | | | | | | .240 | .410 |
| Z | deployed (gz1dev) | 441 | .5635 | .8390 | .5294 | 2.31 | .6518 | .9189 | .294 | .317 |
| Z | control | 440 | .5626 | .8386 | .5303 | 2.31 | .6544 | .9216 | .297 | .319 |
| Z | rush | 450 | .5634 | .8394 | .5308 | 2.32 | .6542 | .9194 | .299 | .319 |
| Z | rush0 | 450 | .5619 | .8383 | .5302 | 2.32 | .6464 | .9199 | .276 | .331 |
| Z | the pros | | | | | | | | .322 | .322 |

- Held out: T 2,778, P 1,021, Z 3,743 player-games. Rush subsets (non-mirror and mirror together): T 81, P 417
  (312 of them PvP gate rushes), Z 380 defender-games; rows in the table are the non-mirror ones (T 3,570, P 7,280,
  Z 3,710).
- **No regression:** every model is within 0.002 of its deployed model overall (and in the modern games).
- **Recipe drift:** the control trains on the macro data on disk today: T 27,979 player-games (deployed 28,077), P
  9,933 (10,455: old-era Protoss games no longer on disk), Z 37,076 (37,218). Control against rush is the fair
  comparison; deployed is context.
- **The inputs help little on the pros' own rows.** Zeroing them costs the subset's top-1 0.4 (T), 0.7 (P) and 0.8 (Z)
  points; in Zerg they carry 2.4 points of the fighters' odds (.299 against .276).

### 6.3 Forensics: Gary's early losses

The 40 early losses of Task 40a's two game lists (its 38 in `gary.json` and 2 more only in the bench list
`gary_bench.json`; distinct replays: T 22, P 5, Z 13), each re-simulated as training data and re-played
for the inputs; each model's odds at the records' macro decisions from 30 s before the doorstep to 90 s after.

| Race | Rows | Question | deployed | control | rush | rush0 |
|---|---|---|---|---|---|---|
| T | 464 | top-1 SCV / Marine | 234 / 150 | 190 / 177 | 212 / 194 | 213 / 167 |
| T | | top-1 expansion | 38 | 36 | 15 | 32 |
| T | | P(SCV) / P(Marine+Bunker) | .379 / .337 | .385 / .329 | .377 / .357 | .361 / .345 |
| P | 72 (a pool seen) | P(Gateway+Zealot+Forge+Cannon) / P(Nexus) | .406 / .023 | .403 / .023 | .381 / .021 | .372 / .021 |
| Z | 170 (a proxy or static near) | P(Sunken+Creep) / P(Zergling) / P(Drone) | .020 / .200 / .559 | .023 / .201 / .542 | .019 / .242 / .531 | .019 / .178 / .546 |
| Z | | top-1 Zergling | 18 | 11 | 37 | under 8 |

- **T: a little.** The SCV stays the favourite, but the rush model makes the Marine top-1 17 times more than the
  control (27 more than with its inputs zeroed), halves the expansion's top-1 (15 against 36) and adds 2.8 points of
  Marine and Bunker odds. *Corrected in Task 40b-1b (§7):* Task 40b-1 re-simulated 9 of the 22 Terran losses from
  another map's file (a cache keyed without the map), which read as "no" (top-1 SCV 256 / 192 / 234 / 211, P(Marine
  + Bunker) .336 / .326 / .344 / .333). The deployed model's agreement with the records' top choice rose from .587 to
  .713 with the fix; P and Z were unaffected.
- **P: already yes, before the inputs.** Every model puts the Gateway, Zealot, Forge and Cannon far above the Nexus once
  a pool is seen. The inputs add nothing.
- **Z: partly.** Zergling odds rise by 4 points and top-1 Zergling triples; the Drone stays the favourite (healthy).
  Sunken and Creep odds do not move. Zeroing the inputs takes the shift away (.178, top-1 Zergling under 8): the shift
  is the inputs'.

**Why the shift is small: the labels.** `rush_eval pros`: what the pros chose next from 1:30 to 5:00.

| Race | Input firing | Rows | Worker | Fighters | Hall |
|---|---|---|---|---|---|
| T | none | 1,763,501 | .452 | .199 | .049 |
| T | door_supply ≥ 4 | 137,029 | .399 | .249 | .019 |
| T | static_near | 31,425 | .401 | .259 | .029 |
| P | none | 609,817 | .410 | .268 | .054 |
| P | door_supply ≥ 4 | 47,285 | .444 | .340 | .021 |
| P | proxy | 28,347 | .444 | .322 | .023 |
| Z | none | 2,327,183 | .300 | .308 | .105 |
| Z | door_supply ≥ 4 | 119,810 | .193 | .519 | .015 |
| Z | static_near | 78,473 | .319 | .434 | .032 |

The pros' Terran and Protoss keep making workers with enemies at the door (40-44%); only the Zerg's choice turns over
(fighters .31 to .52). A model imitating them learns exactly that, so the learned shift is large only where the
labels shift. In T, Gary's crisis odds are already the pros' (P(Marine+Bunker) .33 against the pros' fighters .25-.27
at the door): what differs is what Gary does with those odds (§6.4).

### 6.4 What turns the odds into choices (records, 0 games)

`rush_eval records`, the same window in the 40 games' decision records:

- **T (gt1dev):** of 464 macro decisions, 453 were the dice decoder's draws (odds_mass 1.0), 238 off the model's top-1.
  In **91**, a fighter or static defense was top-1 and a worker, supply or expansion was drawn. Moves: army to worker
  79, worker to army 42. `card_macro` is not on in gt1dev; the style is rolled (`roll`), not chosen by the rush. Neither
  suppresses a crisis choice; the decoder dilutes it.
- **P (gp1dev):** 89 decisions, 36 off top-1; 10 crisis choices drawn to an economy one (6 static to worker).
- **Z (gz1dev):** 576 decisions: 442 dice, **114 by the posture's build ("alarm")**, which bypasses the learned model
  (AlarmDefense), and 12 parked. "Worker to none" 157 (the decoder waited or held). ZergPosture (threat ≥ army + 8
  before 12:00) turned the alarm on in 15 of 16 Z games, flapping up to 4 times; in the 13 early losses 22 on and 13
  off, the first at 233-416 s. While on, `alarm_drones` forbids drones and `one_off_min_p` .30 holds rare choices.
  **It fights the new Zerg model:** the model's added Zergling odds are overridden by the alarm build exactly in the
  window where they rise, and its no-drones rule removes the Drone the model keeps as the favourite. Task 40b-2's Z arm
  should run with the posture as today (to measure) and report the alarm's share of decisions.

**test_inputs #67** (the Zerg's mid-game Hatchery count and placement lines) is unrelated: the inputs are a no-op when
`spec.rush` is empty, every dev manifest's spec has it empty, and parity is unchanged.

### 6.5 The pull fixes (option `pullfix`)

The cap of 8 enemies holds only from 6:00 (`max_enemy_after_s` 360), and a natural with no town hall counts
(`natural`: workers from the nearest finished hall). On 8 recorded TvZ pool crises the first pull comes 13-196 s
earlier; calm frames and the mirrors are unchanged (7 tests). It walks SCVs about 30 tiles to the natural (13 in one
game); the drills measure the workers lost on the walk.

### 6.6 Verdict and Task 40b-2

The rush inputs are correct (parity 0), safe (no held-out regression) and opt-in (`rushmacro`), but by imitation they
move the crisis odds only where the pros' own choices move: Zerg, partly; Terran, a little (corrected in §7); Protoss,
not. The early losses'
largest learned-side cause in T and P is downstream of the odds (the dice decoder's draws), and in Z the alarm build
overriding the model.

**Task 40b-2 (proposed, not run; trimmed in §7.4):** each arm paired on map and seed with today's build, §5.2's bars
unchanged.

1. R1 TvZ, 16 games each: gt1dev, +`pullfix`, +`rushmacro`, +both.
2. R2 PvZ, 16 each: gp1dev, +`pullfix`, +`rushmacro`.
3. R3 ZvT, 8 each: gz1dev, +`rushmacro` (posture as today; its alarm share recorded).
4. G1-G2 on the macro sets for any arm that passes. G3 needs a decision first: `rushmacro` swaps the whole model, so
   mirror games cannot be identical to today's. Either the mirrors keep the deployed model (a `vs` section), or G3 for
   it becomes "0 early losses and G2's bars in the mirrors".
5. R6 Steamhammer last, only after R1-R3.

Next learned candidates, from §6.3-6.4 (each its own task): a decoder that keeps the model's top choice while the
inputs fire (learned or measured, not scripted), and the Zerg alarm build's removal measure re-checked against the
rush model.

## 7. Task 40b-1b: why the crisis choices are lost, and what would change it (0 games)

Task 40b-1b was the same kind of audit: no game played, no posture, override or scripted build added, and the six
manifests and `parity.json` unchanged. It asked four questions:
- why Gary's Protoss laid a Nexus against a pool;
- whether a threat-gated sharpening of the dice decoder would keep the crisis choices;
- what Gary-Z's ZergPosture alarm adds now;
- what Task 40b-2 should run.

**Source:**
- `eval/rush_eval.py` `stale`, `sharpen` and `posture` → `runs/t40b/` (outside git);
- `tests/test_rush_eval.py`.

**The threat gate** is a rush-input row with `door_supply`, `proxy` or `static_near` above 0 (the inputs of §6.1, so 0
after 10:00). The *pool* variant adds "enemy production seen finished, one enemy hall seen".

**First, a correction to §6.3.** The forensics cache was keyed by replay stem only. The league rounds name a replay by
its manifest and seed, so 9 of the 22 Terran losses were re-simulated from another map's game. §6.3's Terran rows are
now the re-run's. The rush model does shift the Terran a little, and P and Z were unaffected.

### 7.1 The root cause: dice draws, a silent wait, and a builder that is never recalled

No posture holds, odds mass, parked queue or HOLD_FOR rule caused the Protoss Nexus. Three things in the learned
macro's decoder (`gary/agent/macro.py` `_learned`) did:
1. **The dice draws** a town hall from the model's own odds.
2. **The goal waits** for its money (up to 30 s) without asking the model again.
3. **The walking builder** then places it ("executor:parked") with no further check.

**The Protoss losses (5):**
- **The 4-pool, Backrooms.**
  - At 1:34 the dice drew the expansion at 10.6% odds (Probe 75.5%), with nothing scouted.
  - The goal waited 29.6 s for 400 minerals. In that window, at 1:48, the pool was seen finished.
  - At 2:04 a Probe walked off with the goal; the Nexus was placed at 2:16.
  - Asked again at the pool's onset (1:49), the models still give the hall 14.4% (deployed) and 13.8% (rush), with the
    Probe at 77%. The odds turn only when the Zerglings move out (Cannon 88.7% at 2:04).
- **The Nexus-first on Colorless Fate:** drawn at 36.6% at 1:16, with nothing seen until 2:01. This is a pro-like
  Nexus-first, not a stale goal.
- **The 9-pool, Octagon:** drawn at 29.9% at 2:33, after the pool was seen at 1:56. At the door (3:02), the models still
  give it 92.2% (deployed) and 86.6% (rush). This is the model's own choice: it never saw the pool as a rush.
- **The other two games** had no Nexus in the crisis.

**Terran and Zerg** (economy commitments decided before the gate opened and placed after it):

| Race | Losses | Games with one | What | Re-asked at the onset (deployed) |
|---|---|---|---|---|
| T | 22 | 10 | 6 expansions, 3 Refineries, 2 Engineering Bays, all drawn by the dice | expansions .27-.59, one genuine 3.8% draw (Fighting Spirit); a Refinery .348 → .092 |
| P | 5 | 1 (2 with the pool gate) | the Nexus above | .144 / .922 |
| Z | 13 | 0 (1 with the pool gate) | an expansion at 7% | .10 |

- The decoder was silent at the onset (no query until after it) in only 3 Terran cases. Usually it was asked again and
  kept the choice.
- **Normal games have as many.** With the gate open to 10:00, the same count finds stale commitments in 11 of 12
  GT331a Terran games and 7 of 8 ZB337g Terran games. Mid-game fights open the gate.

**So re-asking the held goals at the threat's onset has nothing to discriminate on.** The model keeps most of them, and
normal games have the same pattern. The one learned lever left is the draw itself (§7.2).

### 7.2 Threat-gated sharpening: no clear, safe win

A dice decoder at temperature t draws its first pick ∝ p^(1/t) over p ≥ 1% (`first_draw`); t 0 is the favourite.
Sharpening changes only the draw: odds mass adds up the unsharpened odds, so its rare tech is unchanged by construction.

**The losses' records** (in-game deployed odds, the dice rows from 30 s before the door to 90 s after). A *crisis
mis-roll* is a row where a fighter or static defense was the favourite and a worker, supply or hall was drawn.

| Race | Rows (gated) | Mis-rolls, realized | Expected at t 1 | .5 (gated) | .25 (gated) | Favourite (gated) |
|---|---|---|---|---|---|---|
| T | 453 (320) | 91 | 67.4 | 58.9 | 44.8 | 10.8 |
| P | 86 (62) | 10 | 7.0 | 5.4 | 3.4 | 0.9 |
| Z | 442 (316) | 12 | 23.8 | 20.2 | 15.9 | 6.2 |

The mis-rolls go, but so do the lucky draws the other way (a worker favourite, a fighter drawn). The first pick on gated
rows:

| Race | Odds | Worker | Fighter | Static | Hall | Other |
|---|---|---|---|---|---|---|
| T | t 1 | .395 | .454 | .019 | .016 | .087 |
| T | favourite | .456 | .487 | 0 | .016 | .022 |
| P | t 1 | .427 | .154 | .146 | 0 | .197 |
| P | favourite | .532 | .097 | .194 | 0 | .129 |
| Z | t 1 | .467 | .213 | .100 | .006 | .166 |
| Z | favourite | .563 | .161 | .066 | .003 | .184 |

- **T (candidly):** about 56 of the 67 expected mis-rolls disappear, but the fighters gain only 3.3 points (about
  half a fighter a game), the workers 6.1, and the Bunker (static) goes to 0. The favourite is often the SCV.
- **P:** fighters and static together are flat (.300 → .291), and the workers gain 10 points.
- **Z:** fighters and static fall (.313 → .227), and the Drones gain 10 points.
- **The forensics rows** (re-simulated odds, gated, t 1 → favourite) agree:
  - T deployed: fighters .393 → .399, workers .365 → .463.
  - **T rush:** fighters .424 → .506, workers .375 → .43, hall .028 → .009, static .03 → 0. This is the only clear
    gain, and it costs the Bunker.
  - P: deployed fighters .159 → .141, rush .156 → .109. Z: deployed .288 → .305, rush .32 → .333. The workers gain
    5-18 points everywhere.

**The gate in normal games.** It opens on mid-game fights. The pool variant opens far too often (PvP mirrors 65-70%).

| Round, side | Gated decisions | Gate open by 5:00 | Share of 1:30-10:00 with the gate open | The pool gate's share |
|---|---|---|---|---|
| GT331a T (TvZ) | 9.8% | 0 of 12 | .091 | — |
| GT331a Z | 7.6% | 0 of 12 | .097 | .40 |
| GP331a P (PvZ) | 8.2% | 0 of 12 | — | .26 |
| GP331a Z | 20.1% | 0 of 12 | .245 | — |
| ZB337g T (TvZ) | 7.1% | 1 of 8 | — | — |
| ZB337g Z | 7.5% | 0 of 8 | — | .405 |
| TT246a (both sides) | — | 1 and 0 of 8 | .04 | .17 / .38 |
| PP235a (both sides) | — | 0 and 2 of 8 | .06 / .10 | **.70 / .65** |
| ZZ168b (both sides) | — | 1 and 3 of 8 | .27 / .19 | — |

- As an early-rush detector (by 5:00) the door gate is clean: 0-3 false starts in 8-12 games a side.
- To 10:00 it fires on 7-20% of decisions. Sharpened there, GT331a's Terran would go from fighters .46 to .72 and
  workers .22 to .05 (favourite): a large economic change during normal mid-game fights. GP331a's Zerg would go from
  workers .33 to .46.
- Rare one-offs drawn at gated rows fall a little ("other" .24 → .22 T, .16 → .10 P).

**Verdict: no sharpening option.** It does not add fighters in P and Z, and in T it trades the Bunker and a lot of
mid-game economy for about half a fighter a game in the crisis.

### 7.3 ZergPosture off against on

The alarm: threat ≥ own army + 8 supply before 12:00. While it is on: the alarm build (a sunken or the likeliest army
unit), no drones, and one-offs only at 30% or more. The models' odds where the alarm acted:

| Where | Rows | Model | Drone | Drone top-1 | Fighters | Static | Other |
|---|---|---|---|---|---|---|---|
| (a) early losses: the alarm's own decisions | 114 | deployed | .238 | .193 | .459 | .118 | .144 |
| | | rush | .224 | .254 | .470 | .134 | .135 |
| (b) ZvT 5:00-9:00, alarm on (records, 50 games) | 243 | in-game | .139 | .058 | .287 | .181 | .124 |
| ZvT 5:00-9:00, alarm off | 3,978 | in-game | .241 | .321 | .380 | .081 | .105 |
| (b) ZvT 5:00-9:00, alarm on (re-simulated, 16 games) | 213 | deployed | .092 | .047 | .410 | .097 | .228 |
| | | rush | .112 | .052 | .386 | .099 | .218 |
| ZvT 5:00-9:00, alarm off (re-simulated) | 1,485 | deployed | .105 | .048 | .343 | .072 | .218 |
| | | rush | .122 | .104 | .338 | .076 | .222 |
| ZvP 5:00-9:00, alarm on (records, 16 games) | 77 | in-game | .145 | .182 | .237 | .212 | .073 |

- **(a) Early rush losses.** With the alarm off, the models would give a Drone 22-24% of the time where the alarm built
  a sunken or a fighter (the Drone the favourite 19-25%; sharpening raises that). Fighters and static together hold
  .58-.60. The alarm turned on in these losses (§6.4) and they were lost anyway, so the alarm is not what holds the door.
  Turning it off would add about one Drone in four crisis decisions.
- **(b) The 5:00-9:00 Marine push** (what the alarm was built against: 60-70% Drone odds with 20 Marines in sight).
  Today's model no longer drones there: Drone 9-14%, the favourite 5% of the time, fighters .41. The rush model reacts
  the same (`door_supply` is on, .31 against .03 with the alarm off); it adds nothing in the mid-game. With the alarm
  off, the 23% "other" (Lair, tech) would no longer be held under 30%.
- **Option:** `noalarm` already exists (posture normal, no alarm build) and composes with `rushmacro`
  (`tests/test_rush_eval.py`). No new option is needed.

### 7.4 Task 40b-2, trimmed

The sharpening and re-ask arms are dropped (§7.1-7.2). Each arm is paired on map and seed with today's build, and
§5.2's bars are unchanged.

1. **R1 TvZ, 16 games each:** gt1dev, +`pullfix`, +`pullfix+rushmacro`. The corrected forensics give rushmacro a small
   real Terran shift; run the `rushmacro`-only ablation only if the stack passes.
2. **R2 PvZ, 16 each:** gp1dev, +`pullfix`. `rushmacro` is dropped: the Protoss inputs move nothing (§6.3), and the Nexus
   is a draw from odds every model shares (§7.1).
3. **R3 ZvT, 8 each:** gz1dev, +`rushmacro`, +`rushmacro+noalarm`, with the alarm's share of decisions recorded. A
   `noalarm` arm that passes must also pass G2 on the 16-game ZvT macro round, since the 5:00-9:00 push is the hole the
   alarm was built for.
4. **G1-G2** on the macro sets for any arm that passes.
5. **G3 (recommended):** "0 early losses and G2's bars in the mirrors" (TvT, PvP, ZvZ, 8 games each), not record-hash
   identity. The inputs are meant for mirror rushes too (ZvZ pools, PvP gate rushes: 312 of P's 417 held-out rush
   games), so a `vs` section keeping the deployed model would carve them out by matchup. In the mirrors the door gate
   opened by 5:00 in 0-3 of 8 games a side.
6. **R6 Steamhammer** last.

## 8. Task 40b-2: the trimmed drills, guardrails and Steamhammer check

### 8.1 Run plan (written before any Task 40b-2 game)

§5.2's bars and §7.4's arms, unchanged; G3 is the approved "0 early losses and G2's bars in the mirrors (8 games
each)". An early loss is §1's. Every round has its `GARY_RUN_NOTE` and `GARY_RUN_SUCCESS`, plays the ladder maps with
`--gg 0`, and pairs each arm on map and seed with today's dev build (gt0.60dev `6a096f1b6f97`, gp1dev `71d9cd0a06ff`,
gz1dev `66f6a096ac6a`). The measures are read from the games' records by `eval/rush_drills.py`.

| Step | Rounds (seeds) | Read |
|---|---|---|
| R1 TvZ | gt1dev, +`pullfix`, +`pullfix+rushmacro` vs `gz1dev+told9`; 8 maps × seeds 4004-4005, 10 min | early losses; workers at 6:00 against the T36Da median, **20.5**; SCVs lost on the walk to an empty natural; the `rushmacro`-only arm only if the stack passes |
| R2 PvZ | gp1dev (the baseline), +`pullfix` vs `gz1dev+told9`; the same seeds | early losses against ≤ half the baseline's and ≤ 3/16 |
| R3 ZvT | gz1dev, +`rushmacro`, +`rushmacro+noalarm` vs `gt1dev+told4`; 8 maps × seed 4004, 10 min | early losses ≤ 2/8; the alarm's share of the Zerg's decisions; the Terran's realised rush class |
| G1-G2 | each passing arm and a fresh baseline (the code changed since GT331a/GP331a): TvZ and PvZ vs gz1dev, 8 maps × seeds 4004-4007, 20 min; ZvT: the gz1dev side of 16 of those games (seeds 4004-4005) | G1: alarm starts, and for `pullfix` the extra games with a pull before 8:00, ≤ 1 per 32; G2: 0 early losses, median workers at 8:00 ≥ −2, median second town hall ordered ≤ +20 s, the paired supply score's 90% interval not wholly below 0 |
| G3 | each passing arm against today's build in TvT, PvP, ZvZ (the arm as side A, today's build as B, the baseline today's against itself); 8 maps × seed 4004, 12 min | G2's bars |
| R6 | baseline and the best passing (else candidate) arm per race; T and P vs 4PoolHard, 6PoolSpeed, 9PoolHatchSpeedAllIn, OverpoolSpeed; Z vs ProxyBBS, BBS, BunkerNatural, 11Rax; seeds 1-2 each, 20 min | ≤ 3/8 early losses per race; informational |

**Why the T style is `told4`.** The TvZ Terran table has no style named a rax rush; its closest is style 4,
"two-Barracks marines": 351 of its 811 pro games are §1 `rax_rush` builds (43%), against 7-17% for styles 1-3. Whether
Gary-T told it plays a rush is read per game (its own items' rush class), and R6's ZvT openings cover the rest.

**What 16 and 8 games resolve.** The early-loss bars are counts, not effects: 16 paired games tell apart only rates
about 0.35 or more apart. The paired supply score's spread on the macro set is 0.167 (GT331a against GT330b), so the
smallest effect found four times in five is 0.073 at 32 pairs, 0.104 at 16 and 0.147 at 8.

**R2's Zerg is `told27`, not `told9`.** Style ids are per matchup: the PvZ Zerg table has no style 9, and both R2
rounds stopped at once ("no style 9 for Z in PvZ"). They were played again with style 27, "pool first, 3 hatcheries,
zergling pressure", the PvZ table's counterpart of TvZ's 9. Told so, the Zerg played zergling pressure in 9 of 16
games (§1 classes: ling_flood 5, pool_9 3, pool_4 1; macro 7), so R2 is a weaker drill than R1 (16 of 16).

### 8.2 Scorecard

Rounds: R1 TR40a-c, R2 PR40a-b, R3 ZR40a-c, G1-G2 ZG40a-c, G3 ZM40a-c, an informational ZvP check ZP40a-b, R6
`runs/bench/R6_*`. Read with `eval/rush_drills.py` (paired on map and seed) and `eval/paired.py --grade supply`.

| Race | Arm | R (bar) | G1 alarm starts (≤ 1 per 32) | G2 (0 early; workers 8:00 ≥ −2; hall ≤ +20 s; supply) | G3 mirror (8) | R6 (≤ 3/8, informational) | Verdict |
|---|---|---|---|---|---|---|---|
| T | gt1dev (baseline) | R1 5/16 early ✗; workers 6:00 24 ✓ | n/a | n/a | n/a | 8/8 | — |
| T | +`pullfix` | R1 5/16 ✗ (the same 5); workers 6:00 23 ✓ | not run | not run | not run | 8/8 (the same 8) | opt-in |
| T | +`pullfix+rushmacro` | R1 6/16 ✗ (2 new, 1 saved); workers 6:00 23 ✓ | not run | not run | not run | 8/8 (the same 8) | opt-in |
| T | +`rushmacro` alone | not run: the stack failed (§7.4) | | | | | opt-in |
| P | gp1dev (baseline) | R2 1/16 (✓ ≤ 3/16) | n/a | n/a | n/a | 7/8 | — |
| P | +`pullfix` | R2 1/16 ✗: the bar is ≤ half the baseline's, 0 | not run | not run | not run | 8/8 (1 more) | opt-in |
| Z | gz1dev (baseline) | R3 1/8 (✓ ≤ 2/8) | 22 starts in 8 of 16 games | — | — | 5/8 | — |
| Z | +`rushmacro` | R3 0/8 ✓ | **26 starts in 10 of 16 ✗** | 0 early; workers +3; hall +3.1 s; +0.016 [−0.109, +0.156] ✓ | 0/8; workers −1; hall +9.3 s; −0.062 [−0.219, +0.094] ✓ | 4/8 (2 saved, 1 more) | opt-in (G1) |
| Z | +`rushmacro+noalarm` | R3 0/8 ✓ | **0** ✓ | 0 early; workers +3; hall +3.1 s; +0.062 [−0.062, +0.188] ✓ | 0/8; workers 0; hall +9.3 s; −0.062 [−0.219, +0.094] ✓ | 5/8 (1 saved, 1 more) | **folded** (gz0.34dev) |

The G2 and G3 numbers are the arm's paired median differences against the round's baseline (workers at 8:00, second town
hall ordered) and the paired supply score's 90% interval. G1 counts the posture's alarm starts to 12:00, the §5.2 bar (≤
1 per 32 macro games, so 0 in 16).

### 8.3 R1 TvZ: why the Terran dies, and what `pullfix` costs

| Arm | early losses | workers 6:00 / 8:00 (median) | games with a pull | workers lost by 8:00 | pulled and lost | lost on the walk |
|---|---|---|---|---|---|---|
| gt1dev | 5/16 | 24 / 27.5 | 9 | 163 | 121 | 14 |
| +`pullfix` | 5/16 | 23 / 25.5 | 11 | 209 | 174 | 84 |
| +`pullfix+rushmacro` | 6/16 | 23 / 23 | 12 | 197 | 175 | 90 |

"Lost on the walk": a pulled SCV killed more than 10 tiles from every finished town hall of its own (the worker deaths
are counted by replaying each game to 8:00; the records' deaths are fighters only).

- **The baseline's 5 losses** (Fighting Spirit 4004 and 4005, KnockOut 4004, Octagon 4004, Odyssey-RE 4005): the
  Zerglings reached the door at 2:51-3:30 (4 of 5; the ling flood at 5:05) with an army of 0-2 supply there; in those 4
  the Terran had ordered its second Command Center at 2:51-3:07, a fast expand meeting the told9 Zerg's pool-first
  timing. The pulls came in all 5 (3-23 each, against at most 4-8 Zerglings) and lost 97 SCVs, then the mineral line
  went (collapse at 4:46-7:25). The pull is not what fails: there is no army at the door to pull with.
- **`pullfix` makes those same 5 games worse and saves none.** Its first fix lifts the 8-Zergling cap before 6:00: 47 of
  its 124 pulls before 6:00 were against 9-16 Zerglings (the baseline's 0 of 44), with `per_enemy` 3 that is the whole
  mineral line, against a pack an army of 0-2 supply could not hold. Its second fix (the natural's buildings watched)
  walks SCVs from the main to a natural with no finished hall: 84 lost on that walk (14 without it). The shared losses
  collapsed earlier with it: Fighting Spirit 4004 3:35 against 4:54, 4005 5:58 against 7:25, KnockOut 4:10 against 6:20,
  Octagon 4:04 against 4:46, Odyssey-RE 5:23 against 5:29. Two games it pulled in that had no pull before (Colorless
  Fate 4005, Octagon 4005) cost 5 and 9 workers by 8:00 and won nothing.
- **`rushmacro` on top** changes the build in the drill (paired: 2 more lost, Attitude 4005 and Odyssey-RE 4004; 1
  saved, Odyssey-RE 4005; workers at 8:00 −1 median), not its answer to the door: in its 6 losses the door was at
  2:51-4:19 with an army of 0-7 supply.

### 8.4 R2 PvZ

The baseline lost 1 of 16 already (Radeon 4004, a ling flood: the first Zergling at the natural at 3:44, the army 0.5 by
the macro's count, the workers collapsing at 7:03). `pullfix` lost the same game (collapse at 7:51; 33 pulls, 15 Probes
lost on the walk against 3) and saved Backrooms 4004 from elimination (lost at 9:34 without it; the paired result better
1, worse 0). Its 25 pulls before 6:00 had 2 over the 8-Zergling cap. With 1 early loss to begin with, the bar (half the
baseline's) asks for 0: failed. Workers at 6:00 and 8:00 paired medians 0.

### 8.5 R3 ZvT and the Zerg guardrails

| Round | early losses | workers 6:00 / 8:00 | second hall | alarm starts (games) | alarm share of decisions to 10:00 |
|---|---|---|---|---|---|
| ZR40a gz1dev | 1/8 | 21.5 / 23.5 | 94 s | 10 | .026 |
| ZR40b +`rushmacro` | 0/8 | 18 / 23 | 100.5 s | 7 | .006 |
| ZR40c +`rushmacro+noalarm` | 0/8 | 18 / 25 | 100.5 s | 0 | 0 |

- The told4 Terran played a §1 rax rush in only 2-3 of 8 games (the baseline's: macro 5, rax rush 2, bunker rush 1), so
  R3 is thin; the baseline passes it too. Its one loss: KnockOut 4004, a rax rush at the door at 4:13, the Drones down
  to 5 at 8:00.
- **G1 is what separates the two arms.** In the 16 ZvT macro games (ZG40a-c: gt1dev vs the arm, 8 maps × seeds
  4004-4005, 20 min) gz1dev's posture started its alarm 22 times in 8 games (first at 5:50-11:03), `rushmacro` 26 times
  in 10 games; the Terran played macro in all 16 by §1. `noalarm` has none by construction.
- **The 5:00-9:00 Marine push window with `noalarm`** (G2's check; medians over the 16 paired games, ZG40a / ZG40c):
  Drones 13% / 15% of macro decisions, Drones at 9:00 25.5 / 29, army at 9:00 20.5 / 16.5, bases 3 / 4, Zerg units lost
  10 / 11.5, Terran units killed 6 / 3.5. No game lost (the baseline lost Radeon 4004 at 15:02). The Zerg droned harder
  and held: a smaller army at 9:00 bought no more losses in these 16, and the supply score over the whole game is +0.062
  [−0.062, +0.188]. ZG40b and ZG40c are the same game in 12 of 16 pairs: the posture's alarm, where it fired in a macro
  game, moved few decisions.
- **G3, ZvZ** (ZM40a-c: the arm against gz1dev, 8 maps × seed 4004, 12 min): 0 early losses in every round; the alarm
  started twice in the baseline and in `rushmacro`, never in `noalarm`.

**ZvP, informational (no bar; the fold changes it too).** ZP40a-b: gp1dev against gz1dev and against
`+rushmacro+noalarm`, 8 maps × seed 4004, 12 min. Early losses 1 (Fighting Spirit, a collapse at 7:55) against 0; Drones
at 8:00 +4 and at 6:00 +2 (paired medians); the second Hatchery +1.3 s; the alarm 24 starts in 6 of 8 games against 0.
The supply score at 12:00 is −0.062 [−0.125, +0.000]: its interval touches 0 from below, with a small spread (0.116).
Nothing failed, but it is the one read leaning against the fold: a 16-game ZvP macro round is the next check (TODO).

### 8.6 R6: Steamhammer, pinned openings

Pinned openings, seeded: game k (1-8) is map k of §6's list and seed k, the openings two games each in the order given
(T and P: 4PoolHard k1-2, 6PoolSpeed k3-4, 9PoolHatchSpeedAllIn k5-6, OverpoolSpeed k7-8; Z: ProxyBBS, BBS,
BunkerNatural, 11Rax). Paired on map, seed and opening; the bot's `read/` empty in every game. Steamhammer exits with
the same heap-error code after every game, as in B001-B003; no game ended early because of it. Informational, not a bar.

| Race | Build | early losses (≤ 3/8) | lost / time / won | paired with the baseline |
|---|---|---|---|---|
| T | gt1dev | 8/8 | 8 / 0 / 0 | |
| T | +`pullfix` | 8/8 | 8 / 0 / 0 | the same 8 |
| T | +`pullfix+rushmacro` | 8/8 | 8 / 0 / 0 | the same 8 |
| P | gp1dev | 7/8 | 8 / 0 / 0 | |
| P | +`pullfix` | 8/8 | 8 / 0 / 0 | 1 more (Attitude 6PoolSpeed: lost at 5:45, 19:25 without) |
| Z | gz1dev | 5/8 | 7 / 0 / 1 | |
| Z | +`rushmacro` | 4/8 | 7 / 1 / 0 | 2 saved (Backrooms BunkerNatural, KnockOut ProxyBBS), 1 more (Octagon 11Rax) |
| Z | +`rushmacro+noalarm` | 5/8 | 7 / 1 / 0 | 1 saved (KnockOut ProxyBBS), 1 more (Octagon 11Rax) |

- **T and P: the pinned Zergling openings beat them early (T 8 of 8, P 7 of 8), with or without `pullfix`.** The door
  was at 2:20-3:01 (the Protoss's 2:27-4:06) with an army of 0.5-3.5; gt1dev pulled 1-30 times a game and collapsed at
  3:32-5:27; `pullfix` pulled sooner (its first pull 14-58 s earlier in 7 of 8) and more (13-42 a game) and collapsed
  from 51 s earlier to 31 s later, 4 of 8 earlier. The stack moved nothing either. gp1dev lasted to 19:25 against one
  6PoolSpeed; `pullfix` lost that game at 5:45.
- **Z: the alarm does work against the Bunker rush.** Backrooms BunkerNatural: the baseline collapsed at 5:18 (no
  alarm), `rushmacro` started the alarm twice and held to 9:46, `rushmacro+noalarm` collapsed at 3:47. Octagon 11Rax was
  lost early with both arms (collapse 7:44 and 7:41; the baseline lost at 14:24). The baseline's one win (Colorless
  Fate, where the bot played macro) was a timeout with both arms.
- These 8-game reads can't separate the builds (a 3-game difference is noise at this size, §8.1); they say the same as
  B002-B003: the answer to a 4-9 pool is not in the pull or the rush inputs, it is in the build before the door.

### 8.7 What changed

- **Folded: `rushmacro+noalarm` into gz1dev, gz0.34dev** (`66f6a096ac6a` → `60489c0b927f`). It passed R3, G1, G2 and G3.
  gt1, gz1, gp1, gt1dev and gp1dev are unchanged (`235ebda44659`, `316ed2aef1fd`, `3f9473126857`, `6a096f1b6f97`,
  `71d9cd0a06ff`). Gary-Z's alarm (`zerg_posture.py`) is now off in gz1dev and stays in gz1.
- **The Zerg critics, trained again** (`train.value --race Z`, TvZ, PvZ and ZvZ, on the same league rounds as their
  predecessors): gz1dev's view grew by the 10 rush inputs (450 + 10 extras), so the old critics (451) no longer read it
  and `--gg` would never have resigned a gz1dev game. `train/value.py` now fills those inputs, from the pros' rush files
  and, for Gary's games, from the replay re-played to 10:00 by the same calculator. Held-out win AUC: TvZ pros 0.679 and
  Gary 0.891 (the earlier TvZ critic 0.68 and 0.88-0.90), PvZ 0.659 and 0.937, ZvZ 0.676 and 0.897. gz1's view (431) had
  no matching critic before and has none now.
- **The test gate:** every test passes but tests/test_inputs.py, on #67's count-timing lines (the Terran critic's SCV
  counts, 3 Zerg buildings paired). The fold had added one line, the Zerg critic's extras: the test read the rush inputs
  as the extras. It now skips them; their parity with play is Task 40b-1's (§6).
- **Opt-in, and why:**
  - `pullfix` (T and P) fails R1 (5/16, the same 5 as gt1dev) and R2 (1/16, the baseline's 1). Its lifted cap sends the
    mineral line against 9-16 Zerglings with no army to pull beside, and its natural anchor loses SCVs on the walk (T:
    84 against 14; P: 17 against 4).
  - `rushmacro` for the Terran: the stack failed R1 (6/16), so its ablation wasn't run (§7.4).
  - `rushmacro` alone for the Zerg: it fails G1, with 26 alarm starts in 10 of 16 macro games.
- **What the drills say next:** no Terran or Protoss arm moved an early loss. gt1dev orders its second Command Center at
  about 2:51 and meets a 9-pool's Zerglings at 2:51-3:30 with an army of 0-2 supply, and every pinned Steamhammer pool
  was an early loss for gt1dev (8 of 8, all eliminated by 6:47) and 7 of 8 for gp1dev. The fix is the opening read
  before the door (§4's `RushSignals` into the build's choice, learned), not the pull.
