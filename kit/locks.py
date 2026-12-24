"""Locks between the kit's processes: a run on a schedule, the agent, a person at a terminal.

A lock is held by an open file in work/_kit/locks/, and the operating system lets go of it
when the process ends, however it ends. The files stay, and mean nothing by themselves.
Two threads of one process keep each other out as two processes do.
"""

from __future__ import annotations

import errno
import hashlib
import time

from . import WORK

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None
    import msvcrt

FOLDER = WORK / "_kit" / "locks"
_TAKEN = {errno.EACCES, errno.EAGAIN, errno.EWOULDBLOCK, errno.EDEADLK, 36}  # 36: Windows' "would deadlock"
_NONE_HERE = {errno.ENOLCK, errno.ENOSYS, getattr(errno, "ENOTSUP", errno.ENOSYS), errno.EOPNOTSUPP}


def _file(name: str, part: str):
    return FOLDER / f"{hashlib.sha256(name.encode('utf-8')).hexdigest()[:16]}.{part}.lock"


def _take(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    held = path.open("a+b")
    try:
        if fcntl:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:
            held.seek(0)
            msvcrt.locking(held.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError as err:
        if err.errno in _NONE_HERE:  # a disk that has no locks: the work goes on without
            return held
        held.close()
        if err.errno in _TAKEN:
            return None
        raise
    return held


def take(name: str, part: str):
    """The lock on one part (a step) of something, or None when another has it."""
    return _take(_file(name, part))


def wait(name: str, part: str):
    """The same, once whoever has it lets go."""
    while (held := take(name, part)) is None:
        time.sleep(0.02)
    return held


def let_go(held) -> None:
    if not fcntl:
        held.seek(0)
        try:
            msvcrt.locking(held.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:  # closing it lets go as well
            pass
    held.close()


def busy(name: str) -> bool:
    """Whether anyone has the lock on any part of something."""
    for path in FOLDER.glob(_file(name, "*").name):
        if (held := _take(path)) is None:
            return True
        let_go(held)
    return False
