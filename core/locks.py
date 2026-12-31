"""Locks between commands and workers. The computer lets go of one when the last program that holds it ends, however it ends.

What's written in the file is only there to say who has it. Whether anyone does, the computer knows.
"""

from __future__ import annotations

import errno
import os
import sys
from pathlib import Path

from . import Refused, clock

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None
    import msvcrt

_TAKEN = {errno.EACCES, errno.EAGAIN, errno.EWOULDBLOCK, errno.EDEADLK, 36}  # 36: Windows' "would deadlock"
_FAR = 1 << 30  # Windows locks bytes, and nobody can read those: so one far behind the words


class Lock:
    def __init__(self, path: Path, handle):
        self.path, self.handle = path, handle

    def say(self, words: str) -> None:
        self.handle.seek(0)
        self.handle.truncate()
        self.handle.write(words.encode("utf-8"))
        self.handle.flush()

    def let_go(self) -> None:
        if fcntl is None:
            self.handle.seek(_FAR)
            try:
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_UNLCK, 1)
            except OSError:
                pass  # closing it lets go as well
        self.handle.close()


def take(path: Path) -> Lock | None:
    """The lock, or None if another program has it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = os.fdopen(os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o644), "r+b")
    try:
        if fcntl:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:
            handle.seek(_FAR)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError as err:
        handle.close()
        if err.errno in _TAKEN:
            return None
        raise Refused(f"The disk with {path.parent} has no locks ({err.strerror}), so two programs could get in each other's way there. "
                      "Some network folders are like that. Move the church's folder to a disk of this computer.") from err
    return Lock(path, handle)


def held(path: Path) -> bool:
    if not path.exists():
        return False
    if (lock := take(path)) is None:
        return True
    lock.let_go()
    return False


def words(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def wait(path: Path, what: str) -> Lock:
    """The lock, as soon as it's free. After ten seconds, it says what it's waiting for."""
    began, says = clock.real(), 10
    while (lock := take(path)) is None:
        if clock.real() - began >= says:
            print(f"Waiting for {words(path) or 'another command'}, which has had the church's data for {says} seconds. "
                  "It goes on as soon as that one is done.", file=sys.stderr, flush=True)
            says *= 3
        clock.sleep(0.01)
    lock.say(what)
    return lock
