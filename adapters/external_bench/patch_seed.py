"""Opt-in repeatable games for the external-bot benchmark's third-party side (docs/EXTERNAL_BENCH.md, "Repeatable
games").

Edits three files of the third-party sources in place, outside git (external/ is gitignored); build.bat runs it before
it builds. Each edit is a marked block that does nothing unless its environment variable is set, so a default game is
as before:

- external/openbw/sync.h, send_start_game(): with OPENBW_GAME_SEED set, the start message's seed cancels the clients'
  clock-made ids' checksum, so the game's random state (slots, spawns, the engine's dice) is that number. (Both
  clients send a start message and the first counts: this is the bot's side of the rule env/gary_env.cpp's LAN mode
  follows on Gary's.)
- OpenBW's BWAPI fork, BWAPI/Source/BWAPI/GameInternals.cpp: with OPENBW_GAME_SEED set, BWAPI's unit, player and
  bullet objects are placed in one block at a fixed address, so the bot's containers hashed or ordered by their
  pointers (BWAPI::Unitset, std::map<BWAPI::Unit, ...>) iterate in the same order each run (else the heap's
  addresses, which differ run to run, decide it: e.g. which drone mines which patch).
- Steamhammer's Source/Random.cpp, Random::Random(): with STEAMHAMMER_SEED set, the bot's dice (its opening mix,
  its in-game coin flips) start from that number instead of std::random_device.

    python adapters/external_bench/patch_seed.py            # apply (idempotent)
    python adapters/external_bench/patch_seed.py --check    # exit 1 unless every file is patched
    python adapters/external_bench/patch_seed.py --revert   # take the blocks out (the files as fetched)
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MARK = "GARY_SEED_PATCH"
BEGIN = f"// {MARK} begin (adapters/external_bench/patch_seed.py)"
END = f"// {MARK} end"
WAS = f"// {MARK} was:"


@dataclass(frozen=True)
class Edit:
    """One edit at a line of the file (matched exactly, without its line end; it must be unique): "after" or
    "before" inserts the lines (indented as given) there; "replace" puts them in its place (the original kept in a
    comment, for --revert)."""
    kind: str
    anchor: str
    lines: tuple[str, ...]


SYNC_EDITS = (
    Edit("after", "#include <chrono>", ("#include <cstdlib>",)),
    Edit("before", "\t\t\tw.put<uint32_t>(seed);", (
        "\t\t\tif (const char* gs = std::getenv(\"OPENBW_GAME_SEED\")) if (*gs) {",
        "\t\t\t\ta_string ids;",
        "\t\t\t\tfor (auto& c : sync_st.clients) ids += c.uid.str();",
        "\t\t\t\tseed = (uint32_t)std::strtoul(gs, nullptr, 0) ^ data_loading::crc32_t()((const uint8_t*)ids.data(), ids.size());",
        "\t\t\t}",
    )),
)

FIXED_HELPERS = (
    "  // With OPENBW_GAME_SEED set (a repeatable game: docs/EXTERNAL_BENCH.md in Gary's repository), the unit, player",
    "  // and bullet objects live in one block at a fixed address, so containers hashed or ordered by their pointers",
    "  // iterate the same way each run. Without it (or if the block can't be had), the heap as before.",
    "  static char* gary_fixed_begin = nullptr;",
    "  static char* gary_fixed_next = nullptr;",
    "  static char* gary_fixed_end = nullptr;",
    "  static bool gary_fixed_tried = false;   // (one block for every type: once per process)",
    "  template<typename T, typename... A> T* gary_fixed_new(A&&... a) {",
    "#ifdef _WIN32",
    "    if (!gary_fixed_tried) {",
    "      gary_fixed_tried = true;",
    "      const char* s = std::getenv(\"OPENBW_GAME_SEED\");",
    "      if (s && *s) {",
    "        const size_t size = (size_t)256 << 20;",
    "        gary_fixed_begin = (char*)VirtualAlloc((void*)0x3a0000000000ull, size, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE);",
    "        gary_fixed_next = gary_fixed_begin;",
    "        gary_fixed_end = gary_fixed_begin ? gary_fixed_begin + size : nullptr;",
    "        std::fprintf(stderr, gary_fixed_begin ? \"OPENBW_GAME_SEED: BWAPI objects at fixed addresses\\n\"",
    "                                              : \"OPENBW_GAME_SEED: no fixed block, pointer orders not pinned\\n\");",
    "      }",
    "    }",
    "    const size_t n = (sizeof(T) + 63) & ~(size_t)63;",
    "    if (gary_fixed_next && gary_fixed_next + n <= gary_fixed_end) {",
    "      T* p = new (gary_fixed_next) T(std::forward<A>(a)...);",
    "      gary_fixed_next += n;",
    "      return p;",
    "    }",
    "#endif",
    "    return new T(std::forward<A>(a)...);",
    "  }",
    "  template<typename T> void gary_fixed_delete(T* p) {",
    "    if (gary_fixed_begin && (char*)p >= gary_fixed_begin && (char*)p < gary_fixed_end) p->~T();",
    "    else delete p;",
    "  }",
    "",
)

BWAPI_EDITS = (
    Edit("after", "#include <stdexcept>", ("#include <cstdio>", "#include <cstdlib>", "#include <new>")),
    Edit("before", "  //---------------------------------------------- CONSTRUCTOR -----------------------------------------------",
         FIXED_HELPERS),
    Edit("replace", "      players[i] = new PlayerImpl(i, bwgame.getPlayer(i));",
         ("      players[i] = gary_fixed_new<PlayerImpl>(i, bwgame.getPlayer(i));",)),
    Edit("replace", "      unitArray[i] = new UnitImpl(bwgame.getUnit((size_t)i), i);",
         ("      unitArray[i] = gary_fixed_new<UnitImpl>(bwgame.getUnit((size_t)i), i);",)),
    Edit("replace", "      bulletArray[i] = new BulletImpl(bwgame.getBullet((size_t)i));",
         ("      bulletArray[i] = gary_fixed_new<BulletImpl>(bwgame.getBullet((size_t)i));",)),
    Edit("replace", "      if (u) delete u;", ("      if (u) gary_fixed_delete(u);",)),
    Edit("replace", "      if (players[i]) delete players[i];", ("      if (players[i]) gary_fixed_delete(players[i]);",)),
    Edit("replace", "      if (b) delete b;", ("      if (b) gary_fixed_delete(b);",)),
    Edit("after", "    bulletArray.fill(nullptr);", ("    gary_fixed_next = gary_fixed_begin;",)),
)

RANDOM_EDITS = (
    Edit("after", '#include "Random.h"', ("#include <cstdlib>",)),
    Edit("after", "    _rng = std::minstd_rand(seed());", (
        "    if (const char* s = std::getenv(\"STEAMHAMMER_SEED\")) if (*s) _rng = std::minstd_rand((unsigned)std::strtoul(s, nullptr, 0));",
    )),
)


def targets(repo: Path = REPO) -> list[tuple[Path, tuple[Edit, ...]]]:
    bench = repo / "external" / "bench"
    return [
        (repo / "external" / "openbw" / "sync.h", SYNC_EDITS),
        (bench / "bwapi" / "bwapi" / "BWAPI" / "Source" / "BWAPI" / "GameInternals.cpp", BWAPI_EDITS),
        (bench / "steamhammer" / "Steamhammer" / "Source" / "Random.cpp", RANDOM_EDITS),
    ]


def is_patched(text: str) -> bool:
    return MARK in text


def _indent(line: str) -> str:
    return line[:len(line) - len(line.lstrip())]


def patch_text(text: str, edits: tuple[Edit, ...]) -> str:
    """The file's text with the edits; unchanged if already patched. Line ends kept (CRLF or LF)."""
    if is_patched(text):
        return text
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    for e in edits:
        hits = [i for i, x in enumerate(lines) if x == e.anchor]
        if len(hits) != 1:
            raise ValueError(f"{len(hits)} lines match {e.anchor.strip()!r} (a different source version?)")
        i, ind = hits[0], _indent(e.anchor)
        block = [ind + BEGIN] + ([WAS + e.anchor] if e.kind == "replace" else []) + list(e.lines) + [ind + END]
        if e.kind == "before":
            lines[i:i] = block
        elif e.kind == "after":
            lines[i + 1:i + 1] = block
        elif e.kind == "replace":
            lines[i:i + 1] = block
        else:
            raise ValueError(e.kind)
    return nl.join(lines)


def revert_text(text: str) -> str:
    """The text with every block taken out (and each replaced line back)."""
    nl = "\r\n" if "\r\n" in text else "\n"
    out, inside = [], False
    for line in text.split(nl):
        s = line.strip()
        if s == BEGIN:
            inside = True
        elif inside and s == END:
            inside = False
        elif inside:
            if line.startswith(WAS):
                out.append(line[len(WAS):])
        else:
            out.append(line)
    return nl.join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--revert", action="store_true")
    ap.add_argument("--repo", default=str(REPO), help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    repo, bad = Path(a.repo), 0
    for path, edits in targets(repo):
        rel = path.relative_to(repo).as_posix()
        if not path.exists():
            print(f"missing {rel} (docs/EXTERNAL_BENCH.md, Setup)")
            bad += 1
            continue
        text = path.read_text(encoding="utf-8", newline="")
        if a.check:
            print(f"{'patched' if is_patched(text) else 'NOT patched'}: {rel}")
            bad += not is_patched(text)
            continue
        new = revert_text(text) if a.revert else patch_text(text, edits)
        if new != text:
            path.write_text(new, encoding="utf-8", newline="")
        print(f"{'reverted' if a.revert else 'patched'}: {rel}{'' if new != text else ' (unchanged)'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
