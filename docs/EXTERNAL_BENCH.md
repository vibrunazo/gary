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
| Gary's adapter, runner, tests, docs, build scripts | the repository's | `env/gary_env.cpp` (LAN mode), `gary/lan_env.py`, `eval/external_bench.py`, `eval/mpq_write.py`, `adapters/external_bench/`, `tests/test_external_bench.py` |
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
   - Both build with no source changes. The only flag is `/wd4716`, for one unused helper with a missing return.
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
- **Openings vary by themselves.** Steamhammer picks a random opening per game from its JSON.
  - Its opponent model learns only if `write/` is copied to `read/`, which this harness never does. So every game is
    a fresh Steamhammer, and games are comparable across milestones.
- **For 10-20 games,** run them in one call with `--games N`. `--first` sets the first game's number, which is also
  Gary's seed.
  - For games in parallel, give each run its own `--port`: the bot listens on that port, Gary on the next one.
  - Mind the shared machine (`--priority low` is the default).
- **The rules:** Gary's builds are used as they are, with no option and no training on these games. Each run needs
  a specific `GARY_RUN_NOTE` and `GARY_RUN_SUCCESS`.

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

## 6. Known gaps and follow-ups

- **Command results aren't reported** (as on the live client). Production refused by the game isn't taken back from
  the macro's decisions. A network-side hook would need a change in OpenBW, so it is not done.
- **Steamhammer's BWAPI is 4.2, not the 4.4 it is released for.** It built and played unchanged, but a 4.4-only
  behaviour difference can't be ruled out.
- **Only Windows was built.** A Linux build in WSL2 needs `sudo apt install build-essential cmake` first; the user has
  to run that.
- **Next:**
  - a 10-20 game milestone round per build (TvZ, PvZ and ZvZ first, then the other bot races);
  - issues for the four blind spots above;
  - other open-source bots with BWAPI 4.2-compatible sources, which would plug into the same harness.
