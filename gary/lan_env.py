"""LanGame: Gary's game-surface on a two-player OpenBW network game (env/gary_env.dll's LAN mode), for benchmarks
against external bots (docs/EXTERNAL_BENCH.md).

The other player is another OpenBW client: an external bot in OpenBW's BWAPILauncher, started with
OPENBW_LAN_MODE=TCP. Both clients run the same simulation in lockstep over OpenBW's sync protocol, so Gary's side is
a headless game like any other (the same state, observation, map knowledge and queries: gary.env.Game) except that:
- act() only takes Gary's own slot, and a command runs after the network latency on both sides (as on a live client);
  whether the game took it is not reported (act() returns None: the interface counts it as sent);
- step() waits for the other client (its bot's thinking time is the game's pace);
- save_replay() writes the network game's replay (both sides' commands as they ran).

    from gary.lan_env import LanGame
    game = LanGame.connect("data/bench/maps/Fighting Spirit 1.4.scm", "T", "Gary", listen_port=6113, peer_port=6112)
    hi = HumanInterface(game, game.slot, PROFILES["pro"])   # HumanInterface, fog, latency: as in any game
"""
from __future__ import annotations

import ctypes
import time
from pathlib import Path

from gary import env as E
from gary.env import Game, GameError

RACE_CODES = {"Z": 0, "T": 1, "P": 2}
DEFAULT_LATENCY = 3          # OpenBW's BWAPI sets its multiplayer games' latency to 3 frames (both sides must agree)


def _lib() -> ctypes.CDLL:
    """gary_env.dll with the LAN mode's functions declared (the same DLL gary.env.Game uses: its queries work)."""
    E._dll = E._dll or E._load_dll()
    d = E._dll
    if not getattr(d, "_lan_declared", False):
        d.gary_env_create_lan.restype = ctypes.c_void_p
        d.gary_env_create_lan.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p,
                                          ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int,
                                          ctypes.c_int, ctypes.c_int]
        d.gary_env_lan_slot.restype = ctypes.c_int
        d.gary_env_lan_slot.argtypes = [ctypes.c_void_p]
        d.gary_env_lan_step.restype = ctypes.c_bool
        d.gary_env_lan_step.argtypes = [ctypes.c_void_p, ctypes.c_int]
        d.gary_env_lan_act.restype = ctypes.c_bool
        d.gary_env_lan_act.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
        d.gary_env_lan_counts.restype = None
        d.gary_env_lan_counts.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        d.gary_env_lan_leave.restype = None
        d.gary_env_lan_leave.argtypes = [ctypes.c_void_p]
        d.gary_env_lan_save_replay.restype = ctypes.c_bool
        d.gary_env_lan_save_replay.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        d._lan_declared = True
    return d


class LanGame(Game):
    """One client of a two-player OpenBW network game: Gary's side."""

    def __init__(self, handle: int, slot: int, latency: int = DEFAULT_LATENCY, lib=None):
        super().__init__(handle, command_delay=latency)     # (the interface's act latency: HumanInterface)
        self.slot = slot
        self._lib = lib or _lib()
        self.left = False                                   # the other client gone (the game over for it)
        self.sent = 0

    @classmethod
    def connect(cls, map_path: str | Path, race: str, name: str, listen_port: int = 6113, peer_port: int = 6112,
                peer_host: str = "127.0.0.1", listen_host: str = "127.0.0.1", latency: int = DEFAULT_LATENCY,
                timeout_s: float = 120.0, gamedata: str | Path | None = None, lib=None) -> "LanGame":
        """Join the network game on this map (its MPQ file, the same the other client loads) as this race; returns once
        both players are in and the game has started. map_path: a .scm/.scx (gary.env's map_chk data written by
        eval/external_bench.py setup), the file the other side loads too. With OPENBW_GAME_SEED in the environment,
        the game is seeded (docs/EXTERNAL_BENCH.md §4.1): this side takes its slot after the other's and sends a start
        seed that fixes the game's random state."""
        d = lib or _lib()
        h = d.gary_env_create_lan(str(gamedata or E._gamedata_dir()).encode(), str(map_path).encode(),
                                  RACE_CODES[race.upper()[0]], name.encode()[:24], listen_host.encode(), int(listen_port),
                                  peer_host.encode(), int(peer_port), int(latency), int(timeout_s * 1000))
        if not h:
            raise GameError(d.gary_env_error(None).decode(errors="replace"))
        slot = d.gary_env_lan_slot(h)
        game = cls(h, slot, latency, d)
        game.map_path = str(map_path)
        return game

    def _check(self, ok: bool) -> None:
        if not ok:
            raise GameError(self._lib.gary_env_error(self._h).decode(errors="replace"))

    def step(self, frames: int = 1) -> None:
        """Advance in lockstep with the other client; GameError once it has left (the game is over for it)."""
        if self.left:
            raise GameError("LAN game: the other client left")
        if not self._lib.gary_env_lan_step(self._h, int(frames)):
            self.left = True
            raise GameError(self._lib.gary_env_error(self._h).decode(errors="replace"))
        self.frame += frames

    def act(self, slot: int, command: bytes) -> None:
        """Send one command as Gary (its own slot only); it runs after the latency. Its result is not reported."""
        if slot != self.slot:
            raise GameError(f"LAN game: only this client's slot ({self.slot}) acts, not {slot}")
        self._check(self._lib.gary_env_lan_act(self._h, bytes(command), len(command)))
        self.sent += 1
        return None

    def counts(self) -> dict:
        """The network game's commands taken and refused so far (both players)."""
        out = (ctypes.c_int * 2)()
        self._lib.gary_env_lan_counts(self._h, out)
        return {"taken": out[0], "refused": out[1]}

    def save(self) -> None:
        raise GameError("LAN game: no save/restore (the other client can't follow)")

    def restore(self) -> None:
        raise GameError("LAN game: no save/restore (the other client can't follow)")

    def save_replay(self, path: str | Path) -> None:
        self._check(self._lib.gary_env_lan_save_replay(self._h, str(path).encode()))

    def leave(self) -> None:
        """Leave the game (the other side sees Gary leave: its win)."""
        if self._h and not self.left:
            self._lib.gary_env_lan_leave(self._h)
            self.left = True

    def close(self) -> None:
        if self._h:
            self.leave()
            time.sleep(0.05)
        super().close()
