@echo off
rem Builds the external-bot benchmark's third-party side (docs/EXTERNAL_BENCH.md), all of it outside the repository's
rem tracked files, in external\bench (gitignored): OpenBW's BWAPI fork (BWAPILauncher) against external\openbw, then
rem Steamhammer against it (adapters\external_bench\steamhammer\CMakeLists.txt), 64-bit, Visual Studio C++ tools.
rem Fetch the sources first (docs/EXTERNAL_BENCH.md, Setup): external\bench\bwapi and external\bench\steamhammer.
rem Usage: adapters\external_bench\build.bat   (from any directory)
setlocal
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if not exist "%VSWHERE%" (echo vswhere.exe not found: install Visual Studio with the C++ workload & exit /b 1)
"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath > "%TEMP%\gary_vsdir.txt"
set /p VSDIR=<"%TEMP%\gary_vsdir.txt"
if not defined VSDIR (echo Visual Studio C++ tools not found & exit /b 1)
call "%VSDIR%\VC\Auxiliary\Build\vcvars64.bat" >nul || exit /b 1
set "HERE=%~dp0"
set "EXT=%HERE%..\..\external"
if not exist "%EXT%\bench\bwapi\CMakeLists.txt" (echo no external\bench\bwapi: see docs/EXTERNAL_BENCH.md & exit /b 1)
rem (the opt-in seeding blocks, off unless OPENBW_GAME_SEED / STEAMHAMMER_SEED are set: patch_seed.py, idempotent)
python "%HERE%patch_seed.py" || exit /b 1
rem (the fork asks for CMake 3.1; current CMake needs the policy floor raised to configure it unchanged)
cmake -S "%EXT%\bench\bwapi" -B "%EXT%\bench\build-bwapi" -G Ninja -DCMAKE_BUILD_TYPE=Release -DOPENBW_DIR="%EXT%\openbw" -DOPENBW_ENABLE_UI=0 -DCMAKE_POLICY_VERSION_MINIMUM=3.5 || exit /b 1
cmake --build "%EXT%\bench\build-bwapi" || exit /b 1
if not exist "%EXT%\bench\steamhammer\Steamhammer" (echo no external\bench\steamhammer: see docs/EXTERNAL_BENCH.md & exit /b 1)
cmake -S "%HERE%steamhammer" -B "%EXT%\bench\build-sh" -G Ninja -DCMAKE_BUILD_TYPE=Release -DSTEAMHAMMER_DIR="%EXT%\bench\steamhammer" -DBWAPI_DIR="%EXT%\bench\bwapi" -DBWAPI_BUILD="%EXT%\bench\build-bwapi" || exit /b 1
cmake --build "%EXT%\bench\build-sh" || exit /b 1
echo Built %EXT%\bench\build-bwapi\bin\BWAPILauncher.exe and %EXT%\bench\build-sh\Steamhammer.dll
