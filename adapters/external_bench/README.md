# external_bench

Gary's build scripts for the external-bot benchmark's third-party side: OpenBW's BWAPI fork and Steamhammer. Everything
they build stays in `external/bench`, which is gitignored. The design, license separation, setup and results are in
[docs/EXTERNAL_BENCH.md](../../docs/EXTERNAL_BENCH.md).

- `build.bat` builds `BWAPILauncher` against `external/openbw`, then Steamhammer against it (64-bit, Visual Studio).
- `steamhammer/CMakeLists.txt` is a CMake build of Steamhammer's source release (which ships only a Visual Studio
  project). It reads that project's file list.
- `patch_seed.py` adds the opt-in seeding blocks to the third-party sources in place (outside git), so games are
  repeatable (docs/EXTERNAL_BENCH.md §4.1). `build.bat` runs it first.
  - The blocks are off unless `OPENBW_GAME_SEED` or `STEAMHAMMER_SEED` is set.
  - `--check` reports whether the files are patched, and `--revert` takes the blocks out.
  - It edits OpenBW's `sync.h`, the BWAPI fork's `GameInternals.cpp` and Steamhammer's `Random.cpp`.

Gary's side, with no third-party code:
- `env/gary_env.cpp` (LAN mode);
- `gary/lan_env.py`;
- `eval/external_bench.py` (setup, bot folder, runner, summary);
- `eval/mpq_write.py`.
