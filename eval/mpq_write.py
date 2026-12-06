"""A minimal MPQ archive writer (format version 0, files stored uncompressed): enough for OpenBW's reader
(external/openbw data_loading.h) to load game data and maps from archives (docs/EXTERNAL_BENCH.md).

The external-bot benchmark's BWAPI process (OpenBW's BWAPILauncher) loads its game data only from the three classic
archives (StarDat.mpq, BrooDat.mpq, Patch_rt.mpq) and a map only from an MPQ map file (.scm/.scx). Gary has the game
data as loose files (data/gamedata/scr, extracted from the user's own installed game) and its maps as replays or
Remastered maps; this packs them, on the user's machine, into archives under data/ (never committed).

Each file is one block flagged "compressed" (OpenBW reads only those) whose sectors are all stored raw (a sector whose
stored size equals its real size is read as is), with the sector size above the largest file, so every file is a single
sector (OpenBW's reader takes a last sector that fills its sector exactly for an empty one). Original code, written from
the format's public description; no third-party code.

    python -m eval.mpq_write out.mpq name=path [name=path ...]
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

FLAG_EXISTS = 0x80000000
FLAG_COMPRESSED = 0x200
EMPTY = 0xFFFFFFFF


def crypt_table() -> list[int]:
    out = [0] * 1280
    seed = 0x00100001
    for i in range(256):
        for j in range(5):
            seed = (seed * 125 + 3) % 0x2AAAAB
            hi = (seed & 0xFFFF) << 16
            seed = (seed * 125 + 3) % 0x2AAAAB
            out[256 * j + i] = hi | (seed & 0xFFFF)
    return out


CRYPT = crypt_table()


def string_hash(name: str, kind: int) -> int:
    """The MPQ name hash (kind 0: table index, 1 and 2: the two checks, 3: a key), as the game computes it: upper case,
    "/" taken as "\\"."""
    r, add = 0x7FED7FED, 0xEEEEEEEE
    for ch in name.encode("latin-1"):
        if ch == ord("/"):
            ch = ord("\\")
        elif ord("a") <= ch <= ord("z"):
            ch -= 32
        r = ((r + add) ^ CRYPT[256 * kind + ch]) & 0xFFFFFFFF
        add = (add * 33 + ch + r + 3) & 0xFFFFFFFF
    return r


def encrypt(words: list[int], key: int) -> list[int]:
    seed = 0xEEEEEEEE
    out = []
    for w in words:
        seed = (seed + CRYPT[0x400 + (key & 0xFF)]) & 0xFFFFFFFF
        out.append((w ^ (key + seed)) & 0xFFFFFFFF)
        key = ((((~key) << 0x15) + 0x11111111) | (key >> 0x0B)) & 0xFFFFFFFF
        seed = (w + seed + (seed << 5) + 3) & 0xFFFFFFFF
    return out


def decrypt(words: list[int], key: int) -> list[int]:
    seed = 0xEEEEEEEE
    out = []
    for w in words:
        seed = (seed + CRYPT[0x400 + (key & 0xFF)]) & 0xFFFFFFFF
        v = (w ^ (key + seed)) & 0xFFFFFFFF
        out.append(v)
        key = ((((~key) << 0x15) + 0x11111111) | (key >> 0x0B)) & 0xFFFFFFFF
        seed = (v + seed + (seed << 5) + 3) & 0xFFFFFFFF
    return out


def build(files: dict[str, bytes]) -> bytes:
    """An MPQ archive holding these files (archive name -> bytes; "\\" or "/" in names)."""
    biggest = max((len(b) for b in files.values()), default=0)
    block_size = 0
    while (512 << block_size) <= biggest:
        block_size += 1
    table = 1
    while table < 2 * max(1, len(files)):
        table *= 2
    body = bytearray()
    blocks = []                                      # (offset, stored size, size, flags)
    hashes = [[EMPTY, EMPTY, 0xFFFF, 0xFFFF, EMPTY] for _ in range(table)]   # hash1, hash2, locale, platform, block
    for name, data in files.items():
        if not data:                                 # (OpenBW's reader can't open an empty file anyway)
            continue
        offset = 32 + len(body)
        stored = struct.pack("<II", 8, 8 + len(data)) + data       # the sector table: one sector, then its end
        body += stored
        blocks.append((offset, len(stored), len(data), FLAG_EXISTS | FLAG_COMPRESSED))
        i = string_hash(name, 0) % table
        while hashes[i][4] != EMPTY:
            i = (i + 1) % table
        hashes[i] = [string_hash(name, 1), string_hash(name, 2), 0, 0, len(blocks) - 1]
    hash_offset = 32 + len(body)
    block_offset = hash_offset + 16 * table
    hash_words = [w for h in hashes for w in (h[0], h[1], h[2] | (h[3] << 16), h[4])]
    block_words = [w for b in blocks for w in b]
    hash_bytes = struct.pack(f"<{len(hash_words)}I", *encrypt(hash_words, string_hash("(hash table)", 3)))
    block_bytes = struct.pack(f"<{len(block_words)}I", *encrypt(block_words, string_hash("(block table)", 3)))
    size = block_offset + len(block_bytes)
    header = struct.pack("<4sIIHHIIII", b"MPQ\x1a", 32, size, 0, block_size, hash_offset, block_offset, table, len(blocks))
    return header + bytes(body) + hash_bytes + block_bytes


def read(archive: bytes, name: str) -> bytes | None:
    """A file from an archive build() wrote (for the tests; single-sector raw files only)."""
    magic, _, _, _, _, hash_offset, block_offset, table, nblocks = struct.unpack_from("<4sIIHHIIII", archive, 0)
    if magic != b"MPQ\x1a":
        raise ValueError("not an MPQ archive")
    hw = decrypt(list(struct.unpack_from(f"<{4 * table}I", archive, hash_offset)), string_hash("(hash table)", 3))
    bw = decrypt(list(struct.unpack_from(f"<{4 * nblocks}I", archive, block_offset)), string_hash("(block table)", 3))
    h1, h2, i = string_hash(name, 1), string_hash(name, 2), string_hash(name, 0) % table
    for _ in range(table):
        a, b, _, block = hw[4 * i:4 * i + 4]
        if block == EMPTY:
            return None
        if (a, b) == (h1, h2):
            offset, _, size, _ = bw[4 * block:4 * block + 4]
            start, end = struct.unpack_from("<II", archive, offset)
            return archive[offset + start:offset + end][:size]
        i = (i + 1) % table
    return None


def write(path: str | Path, files: dict[str, bytes]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(build(files))
    return path


if __name__ == "__main__":
    out, *pairs = sys.argv[1:]
    write(out, {k: Path(v).read_bytes() for k, v in (p.split("=", 1) for p in pairs)})
