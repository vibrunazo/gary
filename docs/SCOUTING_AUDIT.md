# The cross-race scouting audit (Task 39a, 2026-12-07; 0 new games)

What Gary and the pros had seen of the enemy's main and tech at 2:00, 4:00, 6:00 and 8:00, by what means, and why Gary
falls short, race by race. It is followed by a proposal for Task 39b. Nothing in any agent build changed.

## 1. Method

`eval/scouting_audit.py` re-plays saved replays; it plays no games. Per player-game it records:

- **looks:** every look that covered any of the enemy's true main region. The looks are the plan belief's own:
  `gary/policy/sightings.py` SightingState, fed every 48 frames with the player's view as
  `ingest/sighting_dataset.py` feeds it, and a Terran's Comsat scans from the replay's commands.
  - Each look carries its cover (the share of the region's points in sight in that one look).
  - Each look carries its means: the player's eye nearest the main whose sight reaches it, or a scan.
- **the belief's "looked":** `plan_belief.is_looked` on SightingState's features at each minute.
- **the 90-s tour cover:** the share of the main's points seen at any time in the last 90 s. One look from a worker
  covers at most about a third of a 14-tile region; this measure credits a worker's walk around the main.
- **tech:** each enemy tech building or plan-telling unit (`eval/scouting.py` TECH, TELL).
  - When it first stood (the game's truth).
  - When the player first saw it, and by what means.
  - "Plan tech" is `PLAN_TECH`: Spire, Hydralisk Den, Lurker; Factory, Starport; Stargate, Robotics Facility,
    Templar Archives.
- **the first worker scout:** the first own worker within 30 tiles of another start before 4:00.
  - When it left and when it reached the enemy main (`NEAR_MAIN`).
  - How long it stayed, whether it died, and whether it came home.
- **scans:** their frame and place (the enemy's main, natural, another base, or Gary's own).
- **Gary's story,** from the games' records: the scout found, the scout stuck and re-sent, the scan sampler's scans,
  and the Overlord posts' orders.
- **A game's end** for a player is its last frame with a unit. A replay plays on after a loss; minutes past a
  player's end are not counted.

```
python -m eval.scouting_audit pros --matchups TvZ PvZ PvT TvT ZvZ --games 150 --out runs/scouting_audit/pros
python -m eval.scouting_audit gary --league GT331a GP331a ZB337o ZV337o ZF337o --bench runs/t35/B002_tvz ... --out runs/scouting_audit/gary
python -m eval.scouting_audit report runs/scouting_audit/pros runs/scouting_audit/gary --json runs/scouting_audit/report.json
```

### The data

**The pros:** 150 held-out replays per matchup (`train/belief.py` held_out; seed 39), both players.
- 1,498 player-games: TvZ, ZvT, PvZ, ZvP, PvT, TvP, TvT and ZvZ.
- One replay failed to load.
- There is no PvP in the pros' index.

**Gary:** 440 player-games from 220 replays, with 0 failures.
- League rounds:
  - TvZ: GT330b and GT331a (gt1dev against gz1dev);
  - PvZ: GP330b and GP331a (gp1dev against gz1dev);
  - the style drills ZB337o, ZV337o and ZF337o (gt1dev told against gz1dev+trunk). Their `h` rounds are the same
    games re-read, with the same numbers.
- The Steamhammer baseline B002 (`runs/t35`): TvZ, PvZ, ZvT and the gt1 reference.

**Not covered:** Gary has no TvT, ZvZ, PvP or PvT rounds to audit.

## 2. The numbers

All figures are percentages of the player-games still playing at that minute.
- "main looked": any look at the main by then.
- "90-s tour ≥ half": half the main seen within the last 90 s.
- "plan tech seen": seen by then, given that it stood (n in brackets).

| group | n (alive at 8:00) | main looked 4/6/8 | 90-s tour ≥ half 4/6 | belief's looked 6/8 | plan tech seen 6 / 8 | first main look: median min, by |
|---|---|---|---|---|---|---|
| **pros TvZ** | 149 (149) | 78/88/93 | 63/44 | 56/70 | 57 (145) / 71 (146) | 2.88, worker 121, scan 12 |
| gt1dev TvZ [GT331a] | 32 (32) | 88/91/94 | 53/25 | 22/41 | 22 (27) / 43 (30) | 2.65, worker 28 |
| gt1dev+told1 TvZ [ZB337o] | 16 (16) | 88/88/88 | 50/6 | 6/50 | 7 (14) / 50 (16) | 2.58, worker 14 |
| gt1dev+told2 TvZ [ZV337o] | 8 (8) | 88/88/88 | 38/0 | 0/0 | 0 (6) / 0 (8) | 2.62, worker 7 |
| gt1dev+told3 TvZ [ZF337o] | 8 (8) | 88/88/88 | 25/0 | 0/0 | 0 (7) / 0 (8) | 1.98, worker 7 |
| gt1dev TvZ [B002_tvz] | 8 (2) | 88/80/50 | 38/0 | 0/0 | 0 (3) / 0 (2) | 2.65, worker 7 |
| **pros PvZ** | 150 (150) | 87/93/94 | 57/29 | 25/75 | 29 (128) / 79 (143) | 2.18, worker 130 |
| gp1dev PvZ [GP331a] | 32 (32) | 88/88/88 | 50/16 | 22/59 | 23 (30) / 56 (32) | 2.62, worker 28 |
| gp1dev PvZ [B002_pvz] | 8 (6) | 88/88/83 | 25/12 | 0/17 | 0 (4) / 17 (6) | 1.92, worker 7 |
| **pros ZvT** | 149 (149) | 21/35/71 | 6/8 | 12/38 | 26 (69) / 43 (131) | 6.02, air army 58, ground army 22 |
| gz1dev ZvT [GT331a] | 32 (32) | 47/59/88 | 0/0 | 9/47 | 21 (14) / 47 (30) | 3.82, Overlord 23 |
| gz1dev+trunk ZvT [ZB337o] | 16 (16) | 31/38/69 | 0/0 | 0/12 | 0 (1) / 13 (15) | 5.08, Overlord 10 |
| gz1dev+trunk ZvT [ZV337o] | 8 (8) | 0/38/62 | 0/0 | 38/50 | 38 (8) / 50 (8) | 5.92, Overlord 4 |
| gz1dev+trunk ZvT [ZF337o] | 8 (8) | 50/75/88 | 0/0 | 25/62 | 25 (8) / 62 (8) | 2.35, Overlord 6 |
| gz1dev+trunk ZvT [B002_zvt] | 8 (6) | 50/75/83 | 0/0 | 38/50 | 100 (3) / 60 (5) | 3.57, Overlord 4 |
| **pros ZvP** | 150 (150) | 36/64/83 | 21/39 | 47/69 | 52 (125) / 71 (145) | 4.38, Overlord 67, air army 26 |
| gz1dev ZvP [GP331a] | 32 (32) | 34/50/69 | 0/0 | 12/47 | 13 (31) / 47 (32) | 3.98, Overlord 19 |
| **pros ZvZ** | 300 (300) | 53/85/91 | 42/54 | 60/72 | 71 (245) / 82 (256) | 3.67, Overlord 138, ground army 112 |
| **pros TvT** | 300 (300) | 45/72/80 | 26/20 | 67/76 | 66 (298) / 76 (298) | 3.62, worker 141, building 63 |
| **pros TvP** | 150 (150) | 65/75/84 | 49/19 | 21/42 | 22 (139) / 42 (145) | 3.18, worker 105 |
| **pros PvT** | 150 (150) | 50/55/73 | 23/6 | 39/63 | 40 (147) / 64 (148) | 2.75, worker 69, ground army 18 |
| Steamhammer ZvT [B002_tvz] | 8 (8) | 100/100/100 | 38/62 | 38/62 | 100 (2) / 100 (2) | 2.32, worker 4, Overlord 3 |
| Steamhammer ZvP [B002_pvz] | 8 (8) | 88/100/100 | 88/38 | 38/75 | 50 (6) / 71 (7) | 2.72, worker 5, Overlord 3 |

GT330b and GP330b match GT331a and GP331a within a game or two; their seeds are the same.

### Look-seconds at the main per game, by means

| group | 2-4 min | 4-6 min | 6-8 min |
|---|---|---|---|
| pros TvZ | worker 26.6 | worker 6.2, ground 2.0, scan 1.7, air 1.5 | ground 4.6, scan 1.3, air 1.2 |
| gt1dev TvZ [GT331a] | worker 21.8 | ground 3.4, scan 1.8 (**worker 0**) | scan 1.2, air 0.6 |
| pros PvZ | worker 28.8 | worker 4.8, ground 3.4, Corsair 2.1 | Corsair 6.2, ground 4.1 |
| gp1dev PvZ [GP331a] | worker 19.2 | ground 9.5 (**worker 0, Corsair 0**) | ground 23.6, Corsair 2.1 |
| pros ZvP | Overlord 8.6, ground 5.1 | **Overlord 31.3**, ground 8.1 | Overlord 10.5, air 7.0 |
| gz1dev ZvP [GP331a] | Overlord 13.2 | **Overlord 7.6** | air 5.1, Overlord 4.6 |
| pros ZvT | worker 1.7, ground 1.3 | ground 2.9 | air 12.9, ground 1.8 |
| gz1dev ZvT [GT331a] | Overlord 14.4 | Overlord 9.2 | air 10.8, Overlord 5.4 |
| pros ZvZ | Overlord 27.0, ground 4.5 | Overlord 26.3, ground 13.2 | ground 10.6, Overlord 9.3, air 9.1 |

**Plan tech first seen by:**
- pros TvZ: scan 42, worker 29, ground army 23, air 11. gt1dev [GT331a]: scan 8, ground 3, air 1, worker 1.
- pros PvZ: Corsair 78, ground army 25, worker 11. gp1dev [GP331a]: ground army 15, Corsair 4.
- pros ZvP: Overlord 62, air 27, ground 15. gz1dev [GP331a]: air 8, Overlord 7, ground 1.

### The first worker scout (3-4-start maps)

| group | sent | arrives (min) | stays (s) | died (there) | home | saw tech there |
|---|---|---|---|---|---|---|
| pros TvZ | 135/143 | 2.88 | 30 | 97 (73) | 14 | 99/101 |
| gt1dev TvZ [GT331a] | 24/24 | 2.67 | 24 | 2 (2) | **22** | 23/24 |
| pros PvZ | 138/140 | 2.23 | 42 | 106 (89) | 7 | 103/110 |
| gp1dev PvZ [GP331a] | 24/24 | 2.65 | 22 | 6 (6) | **18** | 23/24 |
| pros TvP | 127/137 | 3.13 | 29 | 93 (71) | 15 | 89/92 |
| pros TvT | 257/280 | 2.95 | 14 | 167 (83) | 22 | 109/112 |

The pros' scout stays until it is killed: about three in four die, and nearly all of those die at the main. Gary's
circles the main once (about 24 s) and walks home, so it is gone by 3:00-3:30 in nine games of ten.

**On 2-start maps it is worse.** On Colorless Fate, Gary's scout never reaches the enemy main in any of the 16
Terran and Protoss games (4 per round in GT330b, GT331a, GP330b and GP331a; §3.1). On Odyssey it arrives at about 1:50 and is home by about 3:00.

**Scans by 8:00:**
- pros TvZ: 1.67 a game, the first at 5.61 min. Places: natural 98, main 69, another base 69, own 13.
- gt1dev [GT331a]: 1.94 a game, the first at 6.42 min. Places: natural 21, another base 14, own 14 (the Detect
  rule's scans on burrowed Lurkers), main 13.
- ZV337o, ZF337o and B002_tvz: no scan before 8:00, because there was no Comsat (§3.2).

## 3. The root causes, by race

### 3.1 All races (ground units): the scout stuck on Colorless Fate

**What happens:**
- On Colorless Fate 1.1 (2 starts), every Terran and Protoss scout:
  - left at about 1:15;
  - was given one move order to the enemy start;
  - then walked back and forth for minutes in a band 4-20 tiles from a wall of three neutral Zerg Eggs beside the
    enemy main's back way (eggs at x 3472, y 1723-1787 on the far side; a mirror wall on the near side).
- Its order stays a move the whole time, so `_scout_stuck` (`army.py`) never fires. It checks only that the scout is
  on a move order, never its progress.
- The scout "finds" the base at 5.5-11 min, when something first sees a building.
- No ground unit of either side looked at either main by 8:00 on that map. The only looks came from scans, Wraiths,
  Mutalisks and one Overlord.

**Why:** the map's static walkability connects the two mains (a flood fill reaches the main with the eggs and
blocking minerals as walls). The trap is the pathfinder choosing the route through the egg wall: the unit walks into
the eggs, is pushed off, and tries again. This was read from the replays at 10-s steps. The pathing itself was not
traced frame by frame.

**What it costs:** 4 of the 32 games in each TvZ and PvZ round (12%) have no worker look at all, and the army
probably also takes the long way to that main.

### 3.2 Terran (gt1dev, ScanSampler)

1. **The scout goes home after one circle.**
   - Stays: 24 s, against the pros' 30 s until killed.
   - Home: 22 of 24, against the pros' 14 of 135.
   - So there is no worker at the main from 4:00 to 6:00: 0 look-seconds, against the pros' 6.2.
   - The pros' TvZ plan tech is first seen by a worker in 29 of 106 games; Gary's in 1.
   - Option `watch` (stay until 5:00, three fighters near, or 60% HP; then a post outside Gary's natural) exists but
     is in no dev build.
2. **No Comsat, so no scans, in mech games and under pressure.**
   - The first Comsat Station decision: GT331a median 5.3 min (23 of 32 by 6:00); ZB337o 5.2 min (16 of 16).
   - In ZV337o and ZF337o it was 0 of 16 by 6:00 and 4 of 16 by 8:00 (median 8.9 min). **Correction (Task 39b):**
     those two drills are gt1dev told a mech plan (`told2` Factory and Vultures, `told3` Factory and Starport;
     docs/ZVT_TRUNK.md §8.5), not a Zerg's pressure, as this section first said. The pros' mech Terrans have no Comsat by
     8:00 in two games of three (§4.0), so these games are pro-like there.
   - In B002_tvz (Steamhammer's early pressure) it was 0 of 8 by 6:00 (median 13.4 min, in the 2 games that lived past
     12 min); 3 of the 4 games with an Academy by 3:30 ended with no Comsat.
   - The scan sampler needs a Comsat with 50 energy, so it never fires. Plan tech seen by 8:00 is 0 of 16 in ZV/ZF
     and 0 of 2 in B002, even though the worker looked at the main in 88% of those games.
   - The Academy and the Comsat come from the macro model's dice. Under early pressure it buys Marines and Bunkers.
3. **The scans come late, and few go to the main.**
   - The first scan is at 6.42 min against the pros' 5.61, because the Comsat lands at about 5.3 + 0.5 min.
   - The sampler aims 13 of 62 scans at the main (21%), against the pros' 69 of 249 (28%).
   - This costs less than items 1 and 2.
4. **B002's "0 of 8 by 8:00" is mostly an early-loss count.** Only 5 of the 8 games were alive at 6:00 and 2 at 8:00.
   The 2 that lived saw no plan tech: no Comsat until about 13 min, and the scout was home by 3:00.

### 3.3 Protoss (gp1dev)

1. **The Probe goes home after one circle.** It stays 22 s against the pros' 42 s, and comes home in 18 of 24 games
   against 7 of 140. Probe look-seconds at 4-6 min are 0, against 4.8.
2. **Nothing dedicated scouts the Zerg main from 3:00 to 8:00.**
   - Gary's looks at 4-6 min are ground army only: 9.5 s, attacks that reach the main's edge.
   - Corsairs give 2.1 s at 6-8 min, against the pros' 6.2.
   - The pros' plan tech is first seen by a Corsair in 78 of 114 games; Gary's in 4 of 19.
   - Corsairs move only with the army model's air clusters: no rule or model sends one over the main.
   - Observers come only from PREP_VS_DEN (Robotics Facility at 5.9-13.4 min in B002), so too late to scout.
   - B002 gp1dev had a Stargate at 4.2-7.2 min in every game, so the Corsair was there to use.
3. **The Colorless Fate trap** (§3.1) costs the 2-start PvZ games their Probe look entirely.

### 3.4 Zerg (gz1dev, `scout=False`; Overlords by the Posts rule)

**Overlord movement is rule-based, not learned.**
- `army_rules.py` Posts sends one Overlord to each enemy start's base centre until `EnemyMemory.home()` is known.
- Once it is known, the posts are outside the enemy's natural (10 tiles toward the map's centre) and halfway back.
- The army model's types exclude Overlords. Posts is untagged; AGENTS.md lists it under "Older rules, to review".

1. **On 2-start maps no Overlord ever goes to the main.**
   - `home()` is the only enemy start from frame 0, so the posts go straight to the natural.
   - Main looked by 6:00 on 2-start maps: 0 in every Zerg group (GT331a 0 of 8, GP331a 0 of 8, ZB337o 0 of 4,
     B002 0 of 2). On 4-start maps it is 19 of 24 and 16 of 24.
2. **On 4-start maps the main post is dropped once the hall is seen.** The posts switch to the natural, so the
   Overlord that found the main leaves it.
   - ZvP Overlord look-seconds at 4-6 min: 7.6 against the pros' 31.3.
   - ZvP plan tech seen: 13% / 47% at 6 / 8 min, against the pros' 52% / 71%.
3. **ZvT is near the pros already.** The pros' Zerg rarely looks at a Terran main before Mutalisks: main looked 35% by
   6:00, plan tech 26% / 43%. gz1dev is at 59% and 21% / 47%. ZV337o is the weak spot: its first main look is at
   5.9 min, and 0 of 8 by 4:00.
4. **No Drone or Zergling scout.** That matches the pros: their Zerg send a worker in a third (ZvP) to a half (ZvT) of
   games and few arrive (4 of 47, 16 of 66); in ZvZ almost never (15 of 290). ZvZ, with the pros' 27 Overlord look-seconds at 2-4 min, is not audited for Gary (no rounds).

### 3.5 Measurement: the belief's "looked" cannot credit a worker

- `plan_belief.is_looked` needs the last look's cover to be ≥ 0.5 (ABSENT_COVER).
- A worker sees 7 tiles of a 14-tile region, so one look covers at most about a third. Only a scan (0.52-0.68), a
  group, or a flyer over the centre counts.
- So the pros' TvZ "looked" is 5% at 4:00, while 78% had looked at the main and 63% had seen half of it in 90 s.
- The belief was trained on the same features, so it is consistent with itself. It is not a belief bug, but
  "looked" is the wrong measure for worker scouting.
- The 90-s tour cover reported here is the better measure. A tour-cover feature for the belief would need a
  retrain, which is left out of 39b.

### 3.6 The existing options

| option or rule | where | in | what it does | bug or gap |
|---|---|---|---|---|
| worker scout | `army.py` `_scouting` | all T/P builds | 0:45 at 9 workers; starts in turn; one 7-tile circle of the main, past the natural, home | untagged ("scripted for now"); home in ~24 s; stuck check by order only (§3.1) |
| `watch` | `army.py` `_watching` | no build | stays (tour of main+natural) until 5:00, 3 fighters near or 60% HP; then a post outside Gary's natural; one re-scout if lost before 4:30 | never screened against the pros' stays; untagged |
| `scansample` | `gary/agent/scouting.py` ScanSampler | gt1dev | the pros' scan rate per ready-Comsat minute and their targets | tagged STOP-GAP; nothing without a Comsat (§3.2) |
| tech scan | `answers.py` | gt1 | a scan of the main with no plan read by 6:30 / 8:30 | tagged STOP-GAP; replaced by scansample in gt1dev |
| Posts | `army_rules.py` | gz1dev (`unscripted` keeps it) | Overlords to the starts, then the enemy natural's outside | untagged; never over a 2-start main; leaves a 4-start main (§3.4) |
| REFOCUS §6 row 8 | docs/REFOCUS.md | — | the target is a learned scan model; a sampler only if timing hardly depends on what was seen | the scan model is not built; workers, Corsairs and Overlords are not covered by any model |

## 4. Task 39b: the proposal

### 4.0 The pros' counts behind §4.2 (0 games)

**The first Comsat under early Zergling pressure** (`python -m eval.scouting_audit comsat`, the modern cwal TvZ games;
the Terran's style by whichever of Academy and Factory came first; pressure is the Zergling orders the Zerg gave by
4:00, a pair each):

| Terran style, Zergling orders by 4:00 | games | Academy median (min) | Comsat by 6:00 / 7:00 / 8:00 | Comsat minute, 5% .. 95% (99: none by 10:00) |
|---|---|---|---|---|
| bio, 0-2 | 900 | 3.56 | 88 / 95 / 98% | 4.37, 4.56, 4.71, 4.82, 4.95, 5.06, 5.20, 5.39, 5.81, 7.20 |
| bio, 3-5 | 582 | 3.68 | 81 / 93 / 97% | 4.47, 4.64, 4.82, 4.97, 5.10, 5.25, 5.41, 5.78, 6.30, 8.19 |
| bio, 6+ | 117 | 3.98 | 59 / 75 / 92% | 4.28, 4.91, 5.23, 5.37, 5.73, 6.00, 6.65, 7.65, 99, 99 |
| mech, all | 1076 | 7.06 | 8 / 13 / 31% | 5.18, 7.25, 7.81, 8.31, 8.89, 9.89, 99, 99, 99, 99 |

So the pros' bio Terran keeps the Comsat under pressure (later and less often the more Zerglings), and their mech
Terran has none by 8:00 in two games of three. §4.2 #4 is therefore a bio-only rule, its minute drawn from the row of
the pressure seen (option `comsatdue`, `gary/agent/scouting.py` COMSAT_DUE); a mech Gary is left as it is, which also
means ZV337o and ZF337o (gt1dev told a mech plan, §3.2) are not its target.

**#7, the scans' main share, needs no change.** The sampler's targets are already the pros' per minute since the
Comsat (TvZ: the main 54% of scans in its first minute, 16-29% after), so its overall main share (21% against 28%)
follows the Comsat's timing, which #4 moves. It is read again in the drills, not tuned.

**The pros' scout's last minute at the main** (`python -m eval.scouting_audit stays`; the first worker scout that
reached the main, the minute it was last there, killed or not):

| matchup | scouts | 5% .. 95% (min) |
|---|---|---|
| TvZ | 106 | 2.48, 2.92, 3.15, 3.22, 3.38, 3.58, 3.75, 3.98, 4.32, 4.65 |
| TvP | 101 | 2.88, 3.18, 3.32, 3.48, 3.68, 3.85, 3.98, 4.28, 4.45, 5.18 |
| PvZ | 118 | 2.12, 2.45, 2.62, 2.78, 3.05, 3.22, 3.48, 3.78, 4.22, 4.98 |
| PvT | 63 | 2.38, 2.48, 2.52, 2.55, 2.62, 2.85, 3.15, 3.28, 3.55, 3.82 |
| TvT | 119 | 2.48, 2.65, 2.82, 3.02, 3.18, 3.45, 3.62, 3.75, 3.88, 4.42 |

Option `watchpro` draws the minute from its matchup's row. The mirrors (TvT, PvP) are left as they are (§4.3: mirrors
untouched): with no row, `watchpro` does nothing there.

Fixes are ranked by leverage. Plain bugs come first; they cost no games to write. Every change is race-keyed, covers
all 6 matchups in `tests/test_matchups.py`, and is behind an option until its drill passes. Each scripted rule gets
a STOP-GAP tag and a full AGENTS.md entry.

### 4.1 Plain bugs (0 games to build; one drill to confirm)

1. **The stuck scout (all races' ground scouts; the army too).**
   - Add a progress check to `_scout_stuck`: no new best distance to the target in 20 s counts as stuck. The
     existing comment warns that on Python the path bends away for seconds, hence 20 s.
   - When stuck, route through waypoints from a path that treats neutral eggs and blocking minerals as walls.
   - Unit test: the Colorless Fate start pair.
   - Bar: the scout reaches the main in at least 7 of 8 Colorless Fate games, with no later arrival on the other maps.
2. **Posts' main look (Zerg).**
   - The first post is the enemy main's edge, on 2-start maps too. Keep it there until 4:30 (ZvP, ZvZ) or until the
     Overlord is hurt or anti-air is seen, then move to the natural post.
   - ZvT keeps today's posts, because the pros barely look and Marines kill Overlords.
   - Tag Posts as a STOP-GAP (replace with a learned Overlord position: the pros' Overlord positions as targets).
   - Bar: main looked by 6:00 on 2-start maps at least 75% (from 0) in ZvP; Overlords lost by 8:00 up by no more
     than 1 median.
3. **Tag the worker scout and `watch`** as STOP-GAPs with full entries (no behaviour change).

### 4.2 Missing behaviours (learned where the data allows, else minimal tagged substrate)

4. **Terran: a Comsat under pressure.**
   - First, at 0 games, count the pros' Academy and Comsat timing against early pressure: zergling count at 3-5 min,
     from the macro index.
   - If the pros keep the Comsat by about 6:00 under pressure, add a trunk goal or macro directive ("Academy →
     Comsat by the pros' minute"), learned from that table, not a fixed time.
   - Bar: Comsat by 7:00 in at least 75% of ZV/ZF-style drill games (from 0); plan tech seen by 8:00 at least 40%
     there (from 0).
5. **Terran and Protoss: a scout that stays like the pros'.**
   - Screen `watch` (it exists) in gt1dev and gp1dev drills; tune STAY_UNTIL toward the pros' stay distribution.
   - The pros' worker is at the main 6.2 s (T) and 4.8 s (P) per game at 4-6 min.
   - Bar: worker look-seconds at 4-6 min at least 3; plan tech seen by 6:00 TvZ at least 35% (from 22; pros 57);
     workers at 6:00 down by no more than 1.
6. **Protoss: Corsair main checks.**
   - The first Corsair flies over the enemy main once, then the natural, then rejoins the army.
   - A tagged STOP-GAP until the army model's air clusters take scouting targets; the pros' first Corsair visit
     timing is the reference.
   - Bar: PvZ plan tech seen by 8:00 at least 70% (from 56; pros 79); Corsairs lost by 10:00 not up.
7. **Scan targets (Terran, small).** The sampler's main share toward the pros' 28%. Do it only after item 4, since
   the scans are few until then.

### 4.3 The bars, pre-registered

They are measured with `eval/scouting_audit.py` on the drill games against the same groups at 0 changes.
- **Sighting lift by minute (plan tech seen given stood, 6:00 / 8:00):**
  - TvZ: at least 35 / 55 (from 22 / 43);
  - TvZ pressure styles: at least 15 / 40 (from 0 / 0). Superseded in §4.5: the drills it named are mech-told
    Terrans (§3.2, §4.0), so the pressure bar is a Comsat bar against `gz1dev+told9`;
  - PvZ: at least 30 / 70 (from 23 / 56);
  - ZvP: at least 35 / 60 (from 13 / 47);
  - ZvT: at least 18 / 40, i.e. no regression (from 21 / 47).
- **2-start maps:** main looked by 6:00 at least 75% for every race.
- **Belief:**
  - the plan belief's Brier score at 6:00 and 8:00 on Gary's own games, labelled by the pros' rule, no worse;
  - "looked" up;
  - the trunk directive matching the played style starting by 8:00 up; a wrong directive not up.
- **Cost:**
  - median workers at 6:00 and 8:00 down by no more than 1;
  - win rate in the drills not down beyond its 95% interval;
  - `tests/test_matchups.py` green in all 6 matchups;
  - `tests/fixtures/parity.json` unchanged (every change behind an option);
  - mirrors untouched by the race-keyed rules.

### 4.4 Validation

1. **Headless drills on the audited seeds** (the GT331a, GP331a and Z*337o maps and seeds), with and without each
   option. About 16 games per arm per matchup: TvZ (including 8 against the pressure styles), PvZ, ZvP and ZvT. That
   is about 128 games, with the 0-game bug fixes first.
2. **The seeded Steamhammer benchmark** (docs/EXTERNAL_BENCH.md §4.1) as a secondary read: 8 games each for TvZ, PvZ
   and ZvT with the adopted options.
   - Seeding is exact only to 3:59, so it is read as a benchmark, not a paired test.
   - Its 6:00 and 8:00 counts are small (B002: 2-6 games alive at 8:00).

### 4.5 The drills and the adoption rule (pre-registered before any drill game)

Written and committed before the first drill game. Options built (each off by default, `gary/agent/manifests.py`):

| option | race, matchups | what | STOP-GAP entry (AGENTS.md) |
|---|---|---|---|
| `scoutpath` | T, P (the worker scout) | §4.1 #1: stuck when no nearer its target by a tile in 20 s; routed around the neutral blockers it has seen and a 2-tile disk where it got nearest, again at once when a leg isn't walked in 12 s (`gary/terrain.py` detour) | a bug fix in "The worker scout" |
| `watchpro` | TvZ, TvP, PvZ, PvT | §4.2 #5: the scout stays at the main until a minute drawn from §4.0's table (or hunted, hurt), then home to mine; no post, no second scout | "The worker scout" |
| `comsatdue` | TvZ, bio only | §4.2 #4: the first Comsat a macro goal at a minute drawn from §4.0's row of the pressure seen | "The Comsat due" |
| `flyercheck` | PvZ (Corsair) | §4.2 #6: the first Corsair over the main, then the natural, then the army model's again | "The flyer's main check" |
| `postsmain` | ZvP | §4.1 #2: one Overlord over the enemy main's edge until 4:30, hurt or anti-air near | "Gary-Z's overlord posts" |

ZvZ's main post is left out (no ZvZ drill), and ZvT keeps its posts (§3.4 #3). #7 needs no code (§4.0).

**The drills** (headless, 12 min, `--gg 0`, the 8 ladder maps, seeds 4004-4005 unless noted, so 16 games an arm; both
arms of a pair on the same maps and seeds; a GARY_RUN_NOTE and GARY_RUN_SUCCESS each):

| round | side A | side B | games | reads |
|---|---|---|---|---|
| SB39a | gt1dev | gz1dev | 16 | TvZ and ZvT baseline |
| SB39b | gt1dev+scoutpath+watchpro+comsatdue | gz1dev | 16 | TvZ arm; ZvT no-regression |
| SB39c | gt1dev | gz1dev+postsmain | 8 (seed 4004) | ZvT: `postsmain` inert (the games as SB39a's, frame for frame) |
| SB39d | gt1dev | gz1dev+told9 | 8 (seed 4004) | TvZ pressure baseline |
| SB39e | gt1dev+scoutpath+watchpro+comsatdue | gz1dev+told9 | 8 (seed 4004) | TvZ pressure arm |
| SB39f | gp1dev | gz1dev | 16 | PvZ and ZvP baseline |
| SB39g | gp1dev+scoutpath+watchpro+flyercheck | gz1dev | 16 | PvZ arm |
| SB39h | gp1dev | gz1dev+postsmain | 16 | ZvP arm (against SB39f's Zerg) |

104 games, under the 128 budgeted; the rest is held for a re-drill of a fixed option (a fix is a new pre-registered
pair, not a re-read of these).

**Sample size.** The paired score's sd between such arms was 0.16-0.25 (GP330b against GP331a), so 16 pairs give a
95% interval of about ±0.08-0.12, the smallest win-rate change the drills can see. A share of 16 (fewer: given the tech
stood) has a sampling sd of about 12 points at 40%, so the sighting bars below are screens, not tests: a bar met by
chance is possible, a 25-point lift is not likely to be.

**The bars, per race** (each from `eval/scouting_audit.py gary`, its report, `eval/air_scout.py`, `train/plan_belief.py
--gary`, `eval/paired.py` and the records):

- **Terran (SB39b against SB39a, SB39e against SB39d):**
  1. plan tech seen given it stood, TvZ, by 6:00 / 8:00: at least 35 / 55%;
  2. 2-start maps: the enemy main looked by 6:00 in at least 75% of the games (3 of 4);
  3. the scout at the main on Colorless Fate by 4:00 in every such game (from 0 of 16);
  4. worker look-seconds at the main at 4-6 min at least 3 a game (from 0);
  5. under told9: a Comsat by 7:00 in at least 60% of the bio games alive at 7:00 (the pros' 6+ row: 75%), with the
     games alive at 8:00 not down by more than 1;
  6. the TvZ_T belief's Brier at 6:00 and 8:00 no worse than +0.02, its "looked" share not down, a trunk directive
     matching the Zerg's plan (the pros' rule) started by 8:00 not down, one not matching not up;
  7. median SCVs at 6:00 and 8:00 down by at most 1;
  8. the paired score's 95% interval (mean ± 1.96 sd/√n) reaches 0 or above.
- **Protoss (SB39g against SB39f):** 1. plan tech seen PvZ by 6:00 / 8:00 at least 30 / 70%; 2. 2-start main looked
  by 6:00 at least 75%; 3. Colorless Fate as Terran's 3; 4. Probe look-seconds at 4-6 min at least 3; 5. a Corsair
  over the main by 8:00 in at least 40% of the games with a Corsair by 7:30, Corsairs lost by 10:00 (12:00 here) not
  up by more than 1 median; 6. the PvZ_P belief as Terran's 6; 7. median Probes down by at most 1; 8. the paired score
  as Terran's 8.
- **Zerg (SB39h against SB39f for ZvP; SB39b against SB39a for ZvT):** 1. plan tech seen ZvP by 6:00 / 8:00 at least
  35 / 60%; 2. 2-start main looked by 6:00 at least 75% (from 0); 3. Overlords lost by 8:00 up by at most 1 median;
  4. median Drones at 6:00 and 8:00 down by at most 1; 5. the paired score as Terran's 8; 6. ZvT (the Terran's options
  on the other side) at least 18 / 40% and its TvZ_Z belief Brier no worse than +0.02. There is no ZvP belief model,
  so ZvP has no belief bar.

**The adoption rule, each race on its own.** A race's options are folded into its dev build (a version bump, the
manifest's hash recorded) when every bar of its race passes. When a bar fails, an option is still folded if its own
bars pass (scoutpath: 2, 3; watchpro: 1, 4, 7; comsatdue: 5; flyercheck: 5; postsmain: 1-4) and the failed bar is not
traced to it in the replays; the others stay opt-in, the cause written here. A failed cost bar (7, 8; Zerg 3-5) that
can't be traced to one option keeps the race's options opt-in. gt1, gz1, gp1 and `tests/fixtures/parity.json` are not
touched either way.

**Addendum, before its games (2026-12-07): the Protoss re-drill SB39i.** SB39g showed `watch` leaving a Probe at once
as "hurt": its HP share was taken against an SCV's 60 (a Probe has 20, and its shields go first), so `watchpro` did
nothing in PvZ (the stay 21 s in both arms). Fixed (the scout's own maximum HP); an SCV's case is unchanged, so the
Terran drills stand. A fix is a new pair: SB39i, `gp1dev+scoutpath+watchpro+flyercheck` against `gz1dev`, the same 16
maps and seeds, paired against SB39f, read by the same Protoss bars and the same adoption rule; SB39g is reported but
no longer decides. 120 games in all.

### 4.6 The drills' results (2026-12-07; 120 games, 12 min, gg 0)

Read by `eval/scouting_audit.py gary`, the replays re-played for workers, Overlords, Corsairs and the Comsat
(`runs/t39b/counts.py`, outside git), `train/plan_belief.py --gary` and `eval/paired.py`. Shares are of the games
running; "seen" is plan tech seen given it stood.

**Terran** (SB39b against SB39a, 16 pairs; SB39e against SB39d, 8 told9 pairs):

| bar | baseline | options | pass |
|---|---|---|---|
| 1 plan tech seen 6:00 / 8:00 ≥ 35 / 55% | 20 / 40% (n 15) | **53 / 73%** | ✓ |
| 2 2-start main looked by 6:00 ≥ 75% | 3 of 4; told9 2 of 2 | 4 of 4; 2 of 2 | ✓ |
| 3 Colorless Fate: at the main by 4:00, every game | 0 of 2; 0 of 1 | 2 of 2 (3.0, 3.3 min); **0 of 1** (routed, killed by Zerglings 2 waypoints short at 3:23) | ✗ |
| 4 worker look-s at the main 4-6 min ≥ 3 | 0 | 5.0 (the stay 49 s, the pros' 30) | ✓ |
| 5 told9: Comsat by 7:00, bio games alive ≥ 60%; alive at 8:00 | 5 of 5; 5 | 5 of 5; 5 | ✓ (no lift: gt1dev had it already) |
| 6 TvZ_T Brier (joint) 6:00 / 8:00 ≤ +0.02; looked; directives | 1.095 / 0.760; looked 8:00 38%; right 10, wrong 9 | 0.988 / **0.816**; 75%; 11, 8 (told9: 1.117 / 1.121 to 1.113 / 1.110; looked 3 to 2 of 7) | ✗ (8:00) |
| 7 median SCVs 6:00 / 8:00 down ≤ 1 | 28 / 34; told9 26 / 33 | 27 / **32**; **24 / 28** | ✗ |
| 8 paired score's 95% interval reaches 0 | | -0.062 ± 0.084; told9 0.000 (same grades) | ✓ |

The misses traced: the paired games' SCVs at 8:00 differ by -2.8 on average in the 11 games where `watchpro` was the
only option that acted (no detour, no Comsat goal), and the told9 Backrooms game (-5, `watchpro` alone); the Brier and
"looked" moves come from the same games. So bars 6 and 7 are `watchpro`'s; `comsatdue` set a goal in 3 games, 2 of them
SCVs +5 and +6, the third after its SCV losses. Folded: **`comsatdue` into gt0.60dev**. Opt-in: `watchpro` (bars 6, 7),
`scoutpath` for the Terran (bar 3: the one miss was the Zergling pack, not the route; a re-check could fold it).

**Protoss** (SB39i against SB39f, 16 pairs; SB39g, before watch's Probe fix, reported):

| bar | SB39f | SB39g | SB39i | pass (SB39i) |
|---|---|---|---|---|
| 1 plan tech seen 6:00 / 8:00 ≥ 30 / 70% | 6 / 31% | 12 / 69% | **19** / 75% | ✗ (6:00) |
| 2 2-start main looked by 6:00 ≥ 75% | 2 of 4 | 4 of 4 | 4 of 4 | ✓ |
| 3 Colorless Fate: at the main by 4:00 | 0 of 2 | 2 of 2 | 2 of 2 (3.7, 3.1 min) | ✓ |
| 4 Probe look-s at the main 4-6 min ≥ 3 | 0 | 0 | **2.8** | ✗ |
| 5 Corsair over the main by 8:00 ≥ 40% (with one by 7:30); lost not up > 1 median | 3 of 12; 3 | 12 of 12; 4 | 12 of 12; 2 | ✓ |
| 6 PvZ_P Brier (joint) 6:00 / 8:00 ≤ +0.02; looked | 0.776 / 0.604; 38% at 8:00 | 0.831 / 0.722; 69% | 0.781 / 0.624; 75% | ✓ (tech Brier 0.138 / 0.001 to 0.097 / 0.000) |
| 7 median Probes 6:00 / 8:00 down ≤ 1 | 31 / 40 | 31 / 39.5 | 31 / **36.5** | ✗ |
| 8 paired score | | -0.016 ± 0.054 | -0.016 ± 0.054 | ✓ |

Traced: SB39g is the same options with `watchpro` doing nothing (the bug), and there the Probes are -0.5 and plan tech
by 8:00 69%; SB39i adds only the stay, and the Probes go -3.5 (3 of 4 2-start scouts died there, from 0). Bars 1 (6:00),
4 and 7 are `watchpro`'s. Folded: **`scoutpath` and `flyercheck` into gp0.43dev**. Opt-in: `watchpro`.

**Zerg** (SB39h against SB39f's Zerg, 16 pairs, ZvP; ZvT: SB39b against SB39a, SB39c):

| bar | baseline | `postsmain` | pass |
|---|---|---|---|
| 1 ZvP plan tech seen 6:00 / 8:00 ≥ 35 / 60% | 13 / 50% | **13 / 38%** | ✗ |
| 2 2-start main looked by 6:00 ≥ 75% | 0 of 4 | 4 of 4 | ✓ |
| 3 Overlords lost by 8:00, median up ≤ 1 | 1 (19 in all) | 1 (23) | ✓ |
| 4 median Drones 6:00 / 8:00 down ≤ 1 | 18 / 20.5 | 20 / 21 | ✓ |
| 5 paired score (the Zerg's) | | +0.031 ± 0.042 | ✓ |
| 6 ZvT plan tech seen ≥ 18 / 40%; TvZ_Z Brier ≤ +0.02 | 30 / 56%; 0.325 / 0.050 | 33 / 57%; 0.387 / 0.150 | ✓ / ✗ |

The Overlord's look-seconds at the main at 4-6 min went 9.2 to 42.5 (the pros' 31), but it leaves at 4:30, before the
Protoss's plan tech stands (ZvP tech seen by 6:00 stayed 13%). Bar 6's Brier is the Terran's options' (the other side);
`postsmain` does nothing in ZvT: SB39c's 8 games are SB39a's frame for frame (the Zerg's records identical). Opt-in:
`postsmain` (bar 1). gz1dev unchanged.

**Coach Q1-Q5** on SB39b and SB39e Colorless Fate (T), SB39g Fighting Spirit (P) and SB39h Odyssey (Z): the answers
cite the records, and the moments checked agree with the replays (the SCV killed short of the main, the stays).
Three findings, not fixed: Q2 at 6:00 says Gary "had not really scouted the Zerg main" (its last look at 3:50, 5%)
while its own evidence line lists a Spire and Lair seen at 5:51 and the trunk's cell at 6:01 reads the main scouted;
Q2 for a ZvP Zerg says it "makes its first [guess] at 2:30", but there is no ZvP belief; Q3 names a parked item's
chooser "parked".

## 5. Files

- `eval/scouting_audit.py`: the audit.
- `tests/test_scouting_audit.py`: its arithmetic.
- The data, outside git: `runs/scouting_audit/`.
  - `pros/`, `pros_pvt/`, `gary/`: events.jsonl.
  - `report.txt` and `report.json`.
