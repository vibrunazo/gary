# External-bot benchmark (OpenBW's BWAPI + Steamhammer)

Gary sometimes plays an open-source third-party bot as a **milestone benchmark**: a fixed outside opponent with
varied openings in all three races. **Benchmark only: Gary is never trained on these games.** The harness was built
2026-12-06 (Task 34).

## 1. How it works

```mermaid
flowchart LR
  subgraph Gary["Gary (this repository)"]
    G[gary.play / build_gary] --> HI[HumanInterface<br/>camera, APM, fog, latency]
    HI --> LG[gary/lan_env.py LanGame]
    LG --> ENV[env/gary_env.dll<br/>LAN mode, OpenBW]
  end
  subgraph Bot["third party (outside git: external/bench)"]
    L[BWAPILauncher<br/>OpenBW's BWAPI fork] --> SH[Steamhammer.dll]
  end
  ENV <-- "OpenBW sync protocol<br/>TCP localhost, lockstep" --> L
```

- **Two OpenBW clients, one game.**
  - The bot runs in OpenBW's BWAPI fork (`BWAPILauncher`), started with `OPENBW_LAN_MODE=TCP`.
  - Gary's side is its own OpenBW game (`env/gary_env.dll`), joined to the same network game over OpenBW's own sync
    protocol (`gary_env_create_lan`).
  - Both simulate every frame and exchange only commands, in the same replay-format bytes Gary already emits.
- **Gary plays exactly as in its headless games:**
  - the same observation (full state, fog applied by the interface's `visible_to`);
  - the same map knowledge and queries;
  - the same HumanInterface: camera, mouse, APM, fog, reaction time;
  - the same decision log, `.pov.jsonl`, `.trace.jsonl` and `.records.jsonl`. Coach answers Q1-Q5 on these games
    as on any other.
- **Differences from a headless game** (gary/lan_env.py):
  - Commands run after the network latency: 3 frames, the latency OpenBW's BWAPI sets for multiplayer.
  - Whether the game took a command is not reported. This is the same as on the live SC:R client, where the bridge
    reports a command only as queued.
  - Stepping waits for the bot's client.
  - No save/restore.
- **The two sides stay in step.**
  - OpenBW's sync checks a hash of the game state every 32 frames and drops a client that differs.
  - Gary's saved replay and the bot's own replay play back identically in Gary's engine (checked on the smoke game:
    same supply, resources and unit count at 4:00).
  - The first LAN test also replays identically, minute by minute.
- **Speed.** A 12-minute game takes about 30 s of wall time. Steamhammer and Gary each think in their own process.

## 2. License separation

| Part | License | Where |
|---|---|---|
| Gary's adapter, runner, tests, docs, build scripts | the repository's | `env/gary_env.cpp` (LAN mode), `gary/lan_env.py`, `eval/external_bench.py`, `eval/mpq_write.py`, `adapters/external_bench/` (with `patch_seed.py`, §4.1), `tests/test_external_bench.py` |
| OpenBW's BWAPI fork | LGPL-3.0 | `external/bench/bwapi` and its build `external/bench/build-bwapi` (gitignored) |
| Steamhammer 6.2.4 (Jay Scott; fork of UAlbertaBot) | MIT (its `licenses/` folder) | `external/bench/steamhammer` and its build `external/bench/build-sh` (gitignored) |
| Game data and maps | the user's own game files | packed on the user's machine into `data/bench` (gitignored) |

- **No third-party code or binaries are in git.** `external/` and `data/` are gitignored, and `git status` was
  checked clean of third-party files before the commit.
- Gary's process never loads a third-party binary. It talks to the bot's process only over the network protocol.
- The brief called Steamhammer GPLv3, but its source release's license files are MIT. It is kept outside the
  repository all the same.
- `adapters/external_bench/steamhammer/CMakeLists.txt` is Gary's own build script for the release, which ships only
  a Visual Studio project. It reads the project's own file list.
- `adapters/external_bench/patch_seed.py` holds only Gary's own added lines and the single lines it anchors on
  (13, e.g. `#include <chrono>`, `if (b) delete b;`). It edits the fetched files in place, outside git; no patched
  file is committed.

## 3. Setup (once; Windows, Visual Studio C++ tools)

The fail-fast check found:
- WSL2 has no compiler, and `sudo -n true` fails (no passwordless sudo), so a Linux build would have needed the user.
- The native Windows path builds with no source changes, so that is the one used.

1. **Fetch the third-party sources into `external/bench` (gitignored):**
   ```
   git clone --recursive https://github.com/OpenBW/bwapi.git external/bench/bwapi
   curl -LO https://www.satirist.org/downloads/starcraft/steamhammer/6.2.4/Steamhammer_source.zip   # unzip to external/bench/steamhammer
   curl -LO https://www.satirist.org/downloads/starcraft/steamhammer/6.2.4/Steamhammer_dll.zip      # unzip to external/bench/steamhammer_bin (for its JSON config)
   ```
2. **Build:** `adapters\external_bench\build.bat`.
   - It builds OpenBW's BWAPI fork against `external/openbw`, the same OpenBW as `gary_env`, 64-bit, without the UI.
     The fork's CMake floor is raised with `CMAKE_POLICY_VERSION_MINIMUM=3.5`.
   - It then builds Steamhammer against the fork's BWAPI 4.2 headers.
   - Both built with no source changes until 2026-12-06. The only flag is `/wd4716`, for one unused helper with a
     missing return.
   - Since then, it first runs `adapters/external_bench/patch_seed.py`. That script adds the opt-in seeding blocks of
     §4.1 to three third-party files, in place: `external/` is gitignored, so they never reach git.
     - The blocks do nothing unless their environment variable is set.
     - Running it again changes nothing. `--check` reports whether the files are patched, and `--revert` gives the
       files back as fetched.
   - `env\build.bat` must be run again too: `gary_env` compiles the same `external/openbw/sync.h`, and its LAN mode
     reads `OPENBW_GAME_SEED`.
3. **Assemble the bot's folder:** `python -m eval.external_bench bot-dir --out external/bench/run_steamhammer`.
   - It holds the launcher and its DLLs, plus `bwapi-data/AI/Steamhammer.dll` with its JSON config.
   - `read/` and `write/` start empty.
4. **Pack the game data and the ladder maps:** `python -m eval.external_bench setup`.
   - OpenBW's BWAPI loads data only from `StarDat.mpq`, `BrooDat.mpq` and `Patch_rt.mpq`. Gary has the data as
     loose files, extracted from the user's own game (there is no 1.16.1 install).
   - `eval/mpq_write.py` packs the files OpenBW reads into `data/bench/openbw/`.
   - Each ladder map (`data/maps/ladder/*.rep`) is written to `data/bench/maps/<name>.scm` with its `.maphash`. Its
     scenario data is exactly what `gary_env` reads, so both clients load the same bytes.
5. **Point the runner at the bot:** `set GARY_BENCH_BOT_DIR=external\bench\run_steamhammer`, or pass `--bot-dir`.

## 4. Running a benchmark

```
python -m eval.external_bench run --gary gt1dev --bot-race Z --map "Fighting Spirit 1.4" --games 10 --minutes 20 --out runs/bench/B002
python -m eval.external_bench run --gary gp1dev --bot-race T --games 10 --minutes 20 --out runs/bench/B002 --first 11
python -m eval.external_bench summary runs/bench/B002
```

- **Each game saves:**
  - `<id>.rep`, the network game's replay as Gary's client saved it;
  - `<id>.bot.rep`, the bot's own copy;
  - Gary's `<id>.pov.jsonl`, `.trace.jsonl` and `.records.jsonl`;
  - the launcher's `<id>.bot.log`;
  - a line in `summary.jsonl`.
- **The summary line has:**
  - the result: win, loss, time, or "bot left";
  - the frames played;
  - both sides' final supply, workers, army, buildings and bank;
  - the bot's opening, from its own game record in `write/om_<Gary's name>.txt`;
  - the launcher's exit code and the commands Gary sent.
- **Openings vary by seed.** Steamhammer draws its opening for each game from its JSON's weighted mix, with dice set by
  the game's seed (§4.1).
  - `--bot-opening <name>` pins one opening from its book instead, for the games of that call. A copy of the bot's
    JSON is used for the run, with that matchup's mix set to the name and its opponent model not read. The original
    is put back after the game.
  - Its opponent model learns only if `write/` is copied to `read/`, which this harness never does. So every game is
    a fresh Steamhammer, and games are comparable across milestones.
- **For 10-20 games,** run them in one call with `--games N`. `--first` sets the first game's number k.
  - k is Gary's seed.
  - Unless `--unseeded` is given, k also seeds the game and the bot (§4.1).
  - For games in parallel, give each run its own `--port`: the bot listens on that port, Gary on the next one.
  - Mind the shared machine (`--priority low` is the default).
- **The rules:** Gary's builds are used as they are, with no option and no training on these games. Each run needs
  a specific `GARY_RUN_NOTE` and `GARY_RUN_SUCCESS`.

### 4.1 Repeatable games (seeds; 2026-12-06)

`run` is seeded by default, so game k can be played again as the same game. `--unseeded` gives the old behaviour,
where the clocks choose. B002 (§6) was played unseeded: its games can't be replayed.

**The random sources and how each is pinned.** Every pin is opt-in through an environment variable. With the
variable unset, the code runs exactly as before.

| Source | Unseeded | Seeded | Where |
|---|---|---|---|
| The network game's random state: the slot shuffle that sets the spawns, and the engine's dice | the start message's seed comes from the clocks, xor a checksum of both clients' clock-made ids; either client's start message can count, whichever arrives first | `OPENBW_GAME_SEED`: both clients send a seed that cancels the ids' checksum, so the game's random state is that number | Gary's side: `env/gary_env.cpp`; the bot's side: OpenBW's `sync.h`, patched |
| The slots before the shuffle | each client takes the first free slot as it joins, so who joins first decides | Gary waits until the bot has its slot | `env/gary_env.cpp` |
| Steamhammer's dice: its opening mix and in-game coin flips | `std::random_device` | `STEAMHAMMER_SEED` | `Source/Random.cpp`, patched |
| The order in which the bot walks containers keyed by BWAPI objects (`Unitset` hashes unit pointers; `std::map<BWAPI::Unit, …>` sorts them) | heap addresses, which differ from run to run | under `OPENBW_GAME_SEED`, BWAPI's unit, player and bullet objects sit in one block at a fixed address | the BWAPI fork's `GameInternals.cpp`, patched |
| Gary's dice | already fixed: `build_gary(seed=k)`; `HumanInterface(seed=Gary's slot)`, and seeding fixes the slot | — | `eval/external_bench.py` |

- **The values.** Each variable gets the first 4 bytes of sha256(`"<VARIABLE>:<k>"`).
  - OpenBW's slot shuffle draws from a linear congruential generator, so neighbouring raw seeds shuffle the slots
    alike.
  - The engine's shuffle was replayed offline, counting slot pairs without playing. It assumes the bot holds slot 0
    and Gary slot 1 before the shuffle; that matches the played games, where seed 101 gave Gary slot 2 and the bot
    slot 3.
  - Raw seeds 100, 101 and 102 all give that same pair. Small raw seeds repeat a period-3 pattern.
  - The hashed values spread over all 12 slot pairs: 12 to 24 of seeds 1-200 each.
  - The summary line records the values used (`seeds`).
- **What else was audited.** None of these can vary a seeded game:
  - Steamhammer's `TimerManager` only draws debug bars.
  - Steamhammer makes no `rand()` or wall-clock decisions.
  - `read/` is empty, and its evaluator and opponent model read only `read/` (then `AI/prepared/`, which is absent).
  - BWAPI's own `rand()` only picks random races and maps, which the bench never asks for.
- **What is not pinned.** Steamhammer's own containers ordered by its own heap pointers: `std::set<Zone *>`
  neighbours (GridZone) and `std::set<const UnitInfo *>` (CombatCommander). They are the likely source of the
  residual drift below.

**The check** (gt1dev against Steamhammer Zerg on Fighting Spirit 1.4, game 101, an 8-minute cap):
- **6 games were played.** All 6 ended in Steamhammer's 4PoolSoft beating Gary at about 4:20.
- **These games ran with the raw seed:** `OPENBW_GAME_SEED` = `STEAMHAMMER_SEED` = 101. The sha256 values came
  afterwards, from the shuffle analysis above, and no game has been played with them yet.
- **How runs were compared.** Both replays are played back in Gary's engine, frame by frame, until the units
  (owner, type, position, hit points) or the players' bank and supply first differ.
- **No game at seed 102.** The game cap was reached. Two of the 6 games went to a patch bug (S101c/d below).

| Runs | Pins | Slots (Gary, bot) | Opening | First differing frame |
|---|---|---|---|---|
| S101a / S101b | game seed, bot dice | 2, 3 / 2, 3 | 4PoolSoft / 4PoolSoft | 7 (0:00): a bot drone 1 pixel apart, from its first worker orders (walked in heap order) |
| S101c / S101d | as above. The fixed block was refused: the patch's one-try flag was kept per object type, so the second type's try hit the block already taken | 2, 3 / 2, 3 | 4PoolSoft / 4PoolSoft | 8 |
| **S101e / S101f** | **all** | 2, 3 / 2, 3 | 4PoolSoft / 4PoolSoft | **5736 (3:59)**: two bot zerglings a few pixels apart, in its micro |

- **S101e and S101f are the same game for 3:59:**
  - the same spawns and opening;
  - the same state on both sides every frame up to 5735;
  - the same Gary minute lines: 1:00 supply 9, 8 SCVs, 112 minerals; 2:00 supply 13, 12 SCVs, 100; 3:00 supply 14,
    13 SCVs, 422; 4:00 supply 7, 6 SCVs, 300;
  - Gary's decision records identical up to 4:13;
  - the same end at frame 6420, with the same final counts on both sides.
- **The drift after 3:59 is small and from the bot's side.** Gary's replay files differ as files, since their
  compressed sections hold the later frames.
- **Coach reads a seeded game cleanly:** `python -m eval.coach <S101e records> --minute 4 --side T` answers Q1-Q5.
- **Before the pins,** two runs of the same game drifted from frame 7.

**Rebuild after fetching or updating the sources:**
1. `adapters\external_bench\build.bat` (it patches, then builds);
2. `env\build.bat`;
3. `python -m eval.external_bench bot-dir --out <the bot folder>`, so the folder gets the new DLLs.

The launcher's log (`<id>.bot.log`) prints `OPENBW_GAME_SEED: BWAPI objects at fixed addresses` when the block is in
place. If instead it says the block could not be had, the game is still seeded, but its pointer orders are not pinned.

## 5. First results (2026-12-06; Fighting Spirit 1.4; Steamhammer Zerg; up to 20 min)

| Game | Gary | Steamhammer's opening | Result | Length |
|---|---|---|---|---|
| B001_gt1dev_vs_SteamhammerZ_1 | gt1dev (gt0.59dev), standard bio (style 1) | 11Gas10PoolLurker | **loss** (eliminated) | 7:26 |
| B001_gp1dev_vs_SteamhammerZ_1 | gp1dev (gp0.42dev), gateway first, stargate first (style 20) | 9PoolHatchSpeedAllIn | **win** (eliminated it) | 11:57 |

Both games ran with no crash and no desync. All files were saved, and Coach Q1-Q5 answer cleanly on both. Short
smoke games also ran Steamhammer as Terran (11Rax) and as Protoss (CorsairDT) against `gz1dev+trunk`.

- **gt1dev against the 10-pool Lurker rush.**
  - Gary opened with a second Command Center by 3:00 and a single Barracks. Its army (one Marine) was ordered across
    the map at 3:40, and five Marines died one at a time from 3:33 to 4:21, each with no other unit of Gary's near.
  - Six Zerglings then killed the Barracks and the natural Command Center by 4:30.
  - Gary banked up to 450 minerals and 430 gas from 4:20 to 6:00. It spent them on Stim Packs, U-238 Shells, an
    Engineering Bay and Barracks rebuilt in reach of the Zerglings. Their SCVs died ("its SCV is gone").
  - Four Lurkers arrived at 5:30 and finished the main by 7:26.
  - **The strategy layer did fire, but on the wrong read.**
    - The plan belief read 3-hatch Mutalisks. Hatch-first mutalisks led at 2:31, 3:31, 4:31 and 5:31, and the
      anti-mutalisk read was observed on from 2:31 to 6:01.
    - Gary never looked at the Zerg main after a 9% glimpse at 3:26, so it missed the Hydralisk Den (3:00) and the
      Lair (3:30).
    - The Lurker belief only reached 0.81 at 6:31, after a Lurker was seen at 5:59. The anti-lurker plan stayed under
      its bar (20-50% believed, the pros 33%) while it still mattered.
- **gp1dev against the 9-pool speed all-in.**
  - Two Gateways of Zealots, then a Forge and up to 6 Photon Cannons, held 8-17 Zerglings.
  - Steamhammer's army was gone by 8:00. Gary expanded at 9:00, added Corsairs and Zealots, and eliminated it at
    11:57.
  - The plan belief rated "zergling pressure" at 0-9% until 6:31. It peaked at 29% at 7:01, while the Zerglings were
    already attacking.
  - Gary first looked at the Zerg main at 9:01. `PREP_VS_DEN` correctly stayed off (no Den).
- **Blind spots exposed** (candidates for issues; one game each, not measured rates):
  1. gt1dev doesn't defend early Zergling pressure: no Bunker, no SCV pull, a lone Marine sent out, Barracks rebuilt
     under attack.
  2. It banks money in a crisis and spends it on research.
  3. Neither Gary looked at the Zerg main between 3:30 and 6:00 (gp1dev not before 9:01), so the plan belief couldn't
     see a fast Lair or Den, or a pool all-in.
  4. The TvZ anti-lurker plan reacts only after Lurkers are on the field.

## 6. Baseline v1: B002 (2026-12-06; 28 games on 8 ladder maps; up to 20 min)

A benchmark and diagnosis only: no build, option or table changed, and nothing was trained on these games.

- **The builds:**
  - TvZ: `gt1dev` (gt0.59dev) against Steamhammer Zerg, 8 games;
  - PvZ: `gp1dev` (gp0.42dev) against Steamhammer Zerg, 8 games;
  - ZvT: `gz1dev+trunk` (gz0.32dev) against Steamhammer Terran, 8 games;
  - a reference: `gt1` (gt0.22) against Steamhammer Zerg, 4 games.
- **Steamhammer was fresh in every game** (its `read/` folder empty), and it drew its own opening each time.
- **The maps rotate by game number k** (also Gary's seed):
  1. Fighting Spirit 1.4
  2. KnockOut 1.4
  3. Attitude SE 2.1
  4. Odyssey-RE 2.0
  5. Backrooms 1.1
  6. Colorless Fate 1.1
  7. Octagon SE 2.0
  8. Radeon 1.2
- **The gt1 reference** played k = 1-4: the same maps and seeds as the dev lane's first four. Steamhammer drew its own
  openings there too, so these games aren't paired with the dev lane's.
- **One call per game**, three lanes in parallel, each with its own bot folder and port (6112, 6122, 6132):
  `python -m eval.external_bench run --gary gt1dev --bot-race Z --map "<map k>" --first <k> --minutes 20 --port <p> --out runs/bench/B002_tvz`.
- **The report card's sources:**
  - Each replay was read back every 30 s for both sides: supply, workers, army by type, static defence, detectors and
    bank.
  - Gary's replay and the bot's agree in all 28 games (the same state one minute before the end).
  - The true plan comes from train/plan_belief.py `enemy_plan` on the replay.
  - Gary's belief, trunk, losses and decisions come from its records, plus eval/coach.py spot-checks.
- **The map check came first:** gt1dev against Steamhammer Zerg, 4 minutes on each of the 8 maps (2-player: Odyssey-RE,
  Colorless Fate; 4-player: the other six). No crash and no desync, and the bot exited 0 every time. B002 also played
  all 28 games with no error.

### 6.1 Results

| Matchup | Gary | Games | W-L-T | Average length | Gary's final supply / workers | Steamhammer's final supply / workers |
|---|---|---|---|---|---|---|
| TvZ | gt1dev | 8 | 0-6-2 | 9.6 min | 27 / 14 | 44 / 18 |
| PvZ | gp1dev | 8 | 0-3-5 | 16.1 min | 70 / 20 | 59 / 27 |
| ZvT | gz1dev+trunk | 8 | 0-8-0 | 10.8 min | 0 / 0 | 105 / 43 |
| TvZ (reference) | gt1 | 4 | 2-2-0 | 13.2 min | 47 / 17 | 34 / 17 |

- The averages cover every game; an eliminated side counts as 0.
- A tie ("T") is a timeout at 20:00, which isn't adjudicated. The supply then, Gary against Steamhammer:
  - TvZ: k2 108 / 155.5, k6 111 / 64.5;
  - PvZ: k1 143 / 2, k2 200 / 12.5, k3 4 / 38, k5 97 / 113, k6 112 / 117.
- With 8 games, 0 wins out of 8 still fits a true win rate of up to about 32% (Wilson 95%).

| k | Map | TvZ gt1dev | PvZ gp1dev | ZvT gz1dev+trunk | TvZ gt1 (reference) |
|---|---|---|---|---|---|
| 1 | Fighting Spirit | L 5:19, 9PoolHatchSpeedAllIn | T, OverhatchExpoLing | L 14:47, VultureDrop | W 12:43, 9PoolSpeedAllIn |
| 2 | KnockOut | T, ZvT_3HatchMutaExpo | T, OverhatchExpoLing | L 10:38, 1RaxAcademy | L 10:29, OverpoolLurker |
| 3 | Attitude | L 6:01, 4Pool3 | T, OverhatchExpoMuta | L 6:30, BunkerNatural | W 14:32, 9PoolHatchSpeedAllIn |
| 4 | Odyssey-RE | L 5:40, OverhatchExpoMuta | L 14:46, OverhatchExpoMuta | L 7:00, BunkerNatural | L 14:52, 9PoolHatchSpeedAllIn |
| 5 | Backrooms | L 5:06, OverpoolSpeed | T, Over10Hatch2Sunk | L 10:40, VultureWraith | |
| 6 | Colorless Fate | T, 2HatchLurker | T, 9HatchExpo9Pool9Gas | L 12:54, BBS | |
| 7 | Octagon | L 7:53, 2HatchLurkerAllIn | L 7:31, 9PoolHatch | L 12:19, VultureWraith | |
| 8 | Radeon | L 6:43, 9PoolHatchSpeedAllIn | L 6:55, OverhatchExpoLing | L 11:58, 1RaxAcademy | |

**Steamhammer's openings and how Gary did against them:**

- **Zerg against the Terran** (12 games, including the reference):
  - Pool or Zergling all-ins, 7 games (9PoolHatchSpeedAllIn ×4, 9PoolSpeedAllIn, 4Pool3, OverpoolSpeed):
    - gt1dev lost all 4 it met, by 6:43;
    - gt1 held all 3 it met: it won 2 and lost k4 to Lurkers at 14:52.
  - Lurker openings, 3 games (2HatchLurker, 2HatchLurkerAllIn, OverpoolLurker): gt1dev a tie and a loss at 7:53; gt1 a
    loss at 10:29.
  - Mutalisk openings, 2 games: a tie, and a loss at 5:40 to 22-36 Zerglings before any Mutalisk.
- **Zerg against the Protoss** (8 games):
  - OverhatchExpoLing ×3: tie, tie, loss at 6:55;
  - OverhatchExpoMuta ×2: a tie with Gary nearly dead, and a loss at 14:46;
  - 9PoolHatch: a loss at 7:31;
  - Over10Hatch2Sunk and 9HatchExpo9Pool9Gas: two even ties.
- **Terran against the Zerg** (8 games):
  - bio, 5 games (1RaxAcademy ×2, BunkerNatural ×2, BBS): all lost, at 6:30-12:54;
  - mech, 3 games (VultureDrop, VultureWraith ×2): all lost, at 10:40-14:47.

### 6.2 The strategy brain

**Scouting.** Gary looked at the enemy main (the sighting state's "looked") by 8:00 in:

- TvZ: 0 of 8 games;
- PvZ: 2 of 8 (at 7:31 and 8:31);
- ZvT: 3 of 8 (at 4:01, 4:31 and 5:31; these were the three mech games).

**The belief against the true plan.** Top-1 tech correct, over the games that could be scored:

| Belief | 4:00 | 6:00 | 8:00 | Mean P(true) at 4:00 / 6:00 |
|---|---|---|---|---|
| TvZ_T (gt1dev) | 2 of 4 | 2 of 4 | 2 of 3 | 0.43 / 0.45 |
| PvZ_P (gp1dev) | 3 of 7 | 3 of 7 | 4 of 7 | 0.35 / 0.37 |
| TvZ_Z (gz1dev+trunk) | 4 of 8 | 8 of 8 | 6 of 6 | 0.42 / 0.87 |

- Some games can't be scored: 4 TvZ pool all-ins and 1 PvZ all-in ended before any tech, so their true tech is
  "undecided".
- **"Spire first" was the top read at 4:00 and 6:00 in all 16 Zerg games.**
  - The Lurker and Hydralisk games were misread until the units appeared:
    - TvZ k6 lurker 0.13-0.22;
    - TvZ k7 lurker 0.04-0.07;
    - PvZ's four Hydralisk games 0.08-0.30.
- **"Zergling pressure" stayed at 0.05 or less through 4:00 in 15 of 16 Zerg games**, including the games lost to
  early Zerglings. The one exception is TvZ k8: 0.23 at 4:01 and 0.70 at 5:01.

**The directives:**

- **TvZ `PREP_VS_LURKER` (goals; 2 Lurker games).** It never fired in time.
  - **k7, 2HatchLurkerAllIn:**
    - P_pro was 0.82-0.84 from 6:01 (believed Lurkers 0.66-0.82 from 6:31), above the 0.5 bar.
    - But its interval [0.66, 0.94] wasn't clear of the contrast cell's (0.82, top 0.85). The pros start it at 6-8
      minutes whatever they believe, so the gate held it.
    - It never started, and Gary died at 7:53 to 5 Lurkers with at most one detector.
  - **k6, 2HatchLurker:**
    - Believed Lurkers stayed at 0.13-0.22.
    - The plan started only at 15:52, by the late-sighting path (`trunklate`). Lurkers had been on the map since 6:30
      in the replay.
    - Then Siege Mode 16:05, a Tank 16:07 and a Science Vessel 16:17, each started 2-13 s after it was asked. The plan
      ended at 16:51.
  - **False starts: 0.** The same gate held k8, a pool all-in, at P_pro 0.82 at 6:01.
  - **Gas holds and retry pauses: none.** No item's fate paused in any game.
- **TvZ `PREP_VS_MUTA` (observe).**
  - It was on from 2:31-3:31 in all 8 games, at its base cell (0.57), including the 4 pool all-ins with no Spire. It
    went off at 4:01-8:01 in 5 (k8 back on at 5:31).
  - It was right in both Mutalisk games: in k2, 3 Missile Turrets were up at 7:30, when the first Mutalisks came.
- **PvZ `PREP_VS_DEN` (goals).** It started in none of the 8 games.
  - In the 4 Hydralisk games P_pro peaked at 0.26-0.49, on beliefs of 0.08-0.30 at 6:00.
  - In k3 and k5 (Mutalisk games) P_pro reached 0.83 once the main was looked at. That cell is its own contrast, so
    the gate held it.
  - Gary first saw a Hydralisk Den at 11:18 (k2) and 14:40 (k1).
- **ZvT `PREP_VS_MECH` (observe).**
  - It was on in all 3 mech games at 4:31-5:01, after Gary first saw a Factory at 3:37 in k1. It went off at 6:01, when
    a Spire, its moment, was there.
  - It was falsely on once: k2 (bio) at 6:01-6:31. It stayed off in the other 4 bio games.
  - The mech losses came later (10:40-14:47), to Vultures and Goliaths, not to a missed read.

### 6.3 The losses classified and the blind spots ranked

The sources are the records, the 30 s timelines, and Coach Q2-Q5 at the moments of loss: TvZ k5 and k7; PvZ k1, k2,
k4, k7 and k8; ZvT k1, k2, k3 and k5. The ranking is by the number of games.

**Patterns across several games:**

1. **No early defence against Zergling pressure (8 games, all lost by 7:53).** TvZ k1, k3, k4, k5, k7 and k8; PvZ k7
   and k8.
   - At 4:00 Gary had 0-5 army units and no static defence, against 5-22 Zerglings. Its workers were down to 0-1 by
     4:30-7:00.
     - None of the 8 gt1dev games had a Bunker.
     - PvZ k7 and k8 had no Cannon before they died.
   - **Coach:**
     - TvZ k5 lost a lone Marine with no unit of Gary's near (3:35). Its Barracks was then "dropped: its SCV was pulled
       or is gone" (3:57).
     - TvZ k7's Bunker was dropped the same way at 6:15.
     - PvZ k7 was supply-blocked from 4:34. For 10 s it decided nothing ("nothing it can do now"), and it chose a Forge
       (rated 5%) and a Stargate (2%).
   - **The gt1 reference** built a Bunker by 2:30-3:00 in 4 of 4 games and held all 3 pool all-ins it met.
     - It plays with the early-pool alarm posture; gt1dev drops it (option `noalarm`, gt0.18dev).
   - No trunk read covers this either: the belief's zergling pressure stayed at 0.05 or less through 4:00 (§6.2).
2. **gz1dev is out-droned and over-run by the Terran from the start (8 of 8 ZvT games).**
   - Drones at 3:00 were 6-13, against 11-16 SCVs.
     - In k3 an Extractor went up at 2:04 on 8 drones (rated 62%), then "Drone needs money" for minutes (2:00-2:16; k1
       again 6:25-6:54).
   - **Against BunkerNatural** (k3, k4), 3 drones were left at 4:00-4:30 and Gary was dead by 7:00.
   - **Against bio** (k2, k6, k8), Gary had 5-12 army units at 7:00, against 12-28 Marines and Medics.
   - **Against mech,** Vultures killed the drones:
     - k5 went from 15 to 2 at 5:30-7:00;
     - k7 from 23 to 5 at 6:00-7:00;
     - k1 from 23 to 9 at 6:00-7:00.
   - Steamhammer ended on 94-178 supply.
3. **The enemy main isn't scouted, and the belief defaults to "spire first".**
   - "Spire first" was the top read in 16 of 16 Zerg games at 4:00 and 6:00.
   - The main was looked at in 0 of 8 TvZ games and 2 of 8 PvZ games by 8:00.
   - So the Lurker and Hydralisk openings were read only once their units showed (§6.2).
4. **The contrast gate holds the goal directives where the pros' base rate is already high** (TvZ k7 and k8; PvZ k3
   and k5, at P_pro 0.82-0.84).
   - In k8 the gate prevented a false start, but in k7 it held the start Gary needed.
   - Detection was missing when Lurkers attacked: gt1dev k7 and both gt1 Lurker losses (reference k2, k4) had 0-1
     detectors.
5. **Money banked in long games (5 games):**
   - gas 950-1800 unspent from 6:00 to 20:00 in TvZ k6, and 500-700 in TvZ k2;
   - 1000-1257 gas in ZvT k2, waiting for larvae and supply;
   - 2200-2950 minerals in PvZ k2 from 16:00, while it added Cannons (Q3: 7 Cannons ordered at 16:06-16:57);
   - 2177 minerals in PvZ k5 at 17:00, while it was losing workers.
6. **Won positions not closed (2 games):** PvZ k1 (143 supply against 2) and k2 (200 against 12.5) at 20:00.
   - The army model kept its orders on and near known buildings (Q4: "keep" at 83-93%, 17:53-17:59).
   - gp1dev plays without the hunt (`unscripted`), so the last hidden buildings weren't found.

**Single games** (not a pattern yet):

- PvZ k3: Cannons and army were lost to 6-9 Mutalisks and Scourge from 12:00; 4 supply was left at 20:00.
- PvZ k4: a Zergling hit at 5:30 took workers from 23 to 16, which never recovered. Hydralisks and Mutalisks finished
  Gary at 14:46.
- TvZ k2: a tie, behind 108 to 155.5, after an Ultralisk switch (11-18 Ultralisks at 20-21 minutes).

**Caveats:**

- Each cell has 8 games, on Steamhammer's random openings. A rate from them has a wide error.
- The gt1 reference has only 4 games, on different openings than the dev lane's. It isn't paired with it.
- The dev builds roll a style per game and draw their builds by dice, by design: the models own those decisions, with
  no stop-gaps (AGENTS.md).
  - gt1dev drew style 1 in 6 games, and styles 2 and 3 once each.
  - gt1 picks its favourite build.
- Command results aren't reported in LAN mode (§7). Steamhammer runs on BWAPI 4.2.
- A tie at 20:00 isn't adjudicated.

### 6.4 The fixes tried on blind spots 1 and 4 (2026-12-06; no B003)

B003, a re-check on B002's maps and seeds, was to be played only after a fix was folded into a dev build. None was
folded, so B003 was not played and B002 stays the baseline. Both fixes were judged on self-play and offline bars written
before testing, never on Steamhammer games.
- **Blind spot 4.** No race-agnostic contrast rule passes its bars (docs/DIRECTIVES.md §16.1).
- **Blind spot 1.** The seen-only early-pool start (`seenalarm`) passed its offline false-alarm bar, B002's catch bar
  and the pool drill, but failed its rush-coverage and macro-guard bars (§17.1).

## 7. Known gaps and follow-ups

- **Command results aren't reported** (as on the live client). Production refused by the game isn't taken back from
  the macro's decisions. A network-side hook would need a change in OpenBW, so it is not done.
- **Steamhammer's BWAPI is 4.2, not the 4.4 it is released for.** It built and played unchanged, but a 4.4-only
  behaviour difference can't be ruled out.
- **Only Windows was built.** A Linux build in WSL2 needs `sudo apt install build-essential cmake` first; the user has
  to run that.
- **Seeded games drift after about 4 minutes** (§4.1): the bot's containers keyed by its own heap pointers aren't
  pinned. The next step is to give those sets a comparator by id (zone id, unit id) in `patch_seed.py`, then two runs
  of one seed to find the next first-differing frame. Also to play: one game with the sha256 seed values, and a second
  seed to show the variety.
- **Next:**
  - issues for B002's ranked blind spots (§6.3), each to be judged by its own gate before any change;
  - the next milestone rounds on the same 8 maps and seeds, so they compare with B002: ZvZ and the other bot races
    (Steamhammer Protoss) still to come;
  - a tie rule for 20:00 timeouts (supply or a resources score), so ties count;
  - other open-source bots with BWAPI 4.2-compatible sources, which would plug into the same harness.

## 8. B003: Task 39b's dev builds, seeded (2026-12-07; 24 games; up to 20 min)

A secondary read for Task 39b (docs/SCOUTING_AUDIT.md §4.6), not a gate: nothing was trained on these games. The
builds: `gt1dev` gt0.60dev (`comsatdue` folded in), `gp1dev` gp0.43dev (`scoutpath`, `flyercheck`), `gz1dev` gz0.33dev
(unchanged; B002 played it as `gz1dev+trunk` at gz0.32dev). Seeded by k (§4.1), the maps by k as B002; three lanes
with fresh bot folders built from the current DLLs (`bot-dir`), so Steamhammer's `read/` was empty in every game.

**B002 was unseeded, so its openings differ: the two aren't paired, and with 8 games a lane the win counts can't tell
the builds apart** (0 of 8 fits a true rate up to about 32%).

| Matchup | B002 W-L-T, average length | B003 W-L-T, average length | B003 final supply / workers, Gary against the bot |
|---|---|---|---|
| TvZ | 0-6-2, 9.6 min | 1-5-2, 12.4 min | 54 / 20 against 33 / 15 |
| PvZ | 0-3-5, 16.1 min | 0-6-2, 14.8 min | 48 / 11 against 50 / 25 |
| ZvT | 0-8-0, 10.8 min | 1-7-0, 9.6 min | 3 / 2 against 82 / 35 |

- The timeouts at 20:00: TvZ k2 132 against 80 supply, k3 200 against 7; PvZ k2 185 against 8.5, k7 200 against 10.5
  (both against 3HatchLingExpo). The win: TvZ k8 against 9PoolLurker (11:42); ZvT k6 against VultureWraith (7:18).
- The losses are early pressure and timing attacks again: TvZ k6 4PoolHard at 4:06, k5 6PoolSpeed; PvZ k5 6PoolSpeed,
  k6 4PoolHard; ZvT 11Rax, ProxyBBS, 1RaxAcademy, BunkerNatural.

**The scouting read** (`eval/scouting_audit.py gary --bench`; plan tech seen given it stood, n in brackets; the games
alive fall fast, so these are small):

| group | main looked 4 / 6 / 8 | plan tech seen 6:00 / 8:00 | belief's looked 6 / 8 |
|---|---|---|---|
| gt1dev TvZ, B002 | 88 / 80 / 50% | 0 (3) / 0 (2) | 0 / 0% |
| gt1dev TvZ, B003 | 88 / 100 / 100% | 40 (5) / 33 (6) | 29 / 29% |
| gp1dev PvZ, B002 | 88 / 88 / 83% | 0 (4) / 17 (6) | 0 / 17% |
| gp1dev PvZ, B003 | 75 / 75 / 88% | 0 (5) / 29 (7) | 0 / 25% |
| gz1dev ZvT, B002 | 50 / 75 / 83% | 100 (3) / 60 (5) | 38 / 50% |
| gz1dev ZvT, B003 | 50 / 50 / 71% | 67 (3) / 67 (6) | 25 / 57% |

- `comsatdue` set its goal in 2 of 8 TvZ games (k7, k8; a Comsat Station ordered at 4.8 and 5.5 min). k2 and k4 were mech (a Factory
  first: no goal by design), k5 and k6 had no Academy before the game was lost.
- `flyercheck` flew its Corsair over the main and the natural in 6 of 8 PvZ games; one was lost on the way (k1); k5
  and k6 built no Stargate. No Probe route was needed (Colorless Fate's k6 went into 4PoolHard).
- B002's blind spots (§6.3) stand: these builds change scouting, not the answers to early pressure.

## 9. R6: Task 40b-2's pinned openings (2026-12-08; 64 games; up to 20 min)

A secondary, informational read for Task 40b-2 (docs/EARLY_DEFENSE_AUDIT.md §8.6), not a gate: nothing was trained or
tuned on these games. Steamhammer's opening was pinned (`--bot-opening`): game k (1-8) is map k of §6's list and seed k,
the openings two games each (Gary T and P: 4PoolHard, 6PoolSpeed, 9PoolHatchSpeedAllIn, OverpoolSpeed; Gary Z: ProxyBBS,
BBS, BunkerNatural, 11Rax). Three lanes with fresh bot folders, `read/` empty in every game; paired on map, seed and
opening with the dev build of the day (gt0.60dev, gp0.43dev, gz0.33dev).

| Race | Build | early losses (bar ≤ 3/8) | lost / time / won | paired with the baseline |
|---|---|---|---|---|
| T | gt1dev | 8/8 | 8 / 0 / 0 | |
| T | +`pullfix` | 8/8 | 8 / 0 / 0 | the same 8 |
| T | +`pullfix+rushmacro` | 8/8 | 8 / 0 / 0 | the same 8 |
| P | gp1dev | 7/8 | 8 / 0 / 0 | |
| P | +`pullfix` | 8/8 | 8 / 0 / 0 | 1 more (Attitude 6PoolSpeed) |
| Z | gz1dev | 5/8 | 7 / 0 / 1 | |
| Z | +`rushmacro` | 4/8 | 7 / 1 / 0 | 2 saved, 1 more |
| Z | +`rushmacro+noalarm` (gz0.34dev since) | 5/8 | 7 / 1 / 0 | 1 saved, 1 more |

- Every pinned pool beat the Terran early, and 7 of 8 beat the Protoss, with or without the pull fix: the door came at
  2:20-4:06 with an army of 0.5-3.5 supply. The answer is in the build before the door, not the pull.
- Gary-Z's alarm held the BunkerNatural game that the arm without it lost at 3:47; the folded gz0.34dev (no alarm)
  passed its self-play bars, and this 8-game read can't separate the builds (a 3-game difference is noise here).
