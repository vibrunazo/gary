# external_bench

Gary's build scripts for the external-bot benchmark's third-party side: OpenBW's BWAPI fork and Steamhammer. Everything
they build stays in `external/bench`, which is gitignored. The design, license separation, setup and results are in
[docs/EXTERNAL_BENCH.md](../../docs/EXTERNAL_BENCH.md).

- `build.bat` builds `BWAPILauncher` against `external/openbw`, then Steamhammer against it (64-bit, Visual Studio).
- `steamhammer/CMakeLists.txt` is a CMake build of Steamhammer's source release (which ships only a Visual Studio
  project). It reads that project's file list, with no source changes.

Gary's side, with no third-party code:
- `env/gary_env.cpp` (LAN mode);
- `gary/lan_env.py`;
- `eval/external_bench.py` (setup, bot folder, runner, summary);
- `eval/mpq_write.py`.
