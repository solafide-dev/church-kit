"""What this machine can carry: the processors the kit may really use, how many steps it
does at once, and how many threads each is given."""

from __future__ import annotations

import os
import threading
from contextlib import contextmanager
from pathlib import Path

from .settings import settings

CGROUP = Path("/sys/fs/cgroup")  # where a container's limits are written, on Linux
_here = threading.local()  # of the step this thread is doing: its name, and how many run beside it


def _quota() -> int | None:
    """The processors' worth of time a container is limited to, rounded up, or None where
    there is no limit or it cannot be read (cgroup v2, then v1)."""
    for names in (("cpu.max",), ("cpu/cpu.cfs_quota_us", "cpu/cpu.cfs_period_us")):
        try:
            quota, period = (int(word) for name in names for word in (CGROUP / name).read_text().split())
        except (OSError, ValueError):  # no file, "max" for no limit, or something odd
            continue
        if quota > 0 and period > 0:  # v1 writes -1 for no limit
            return -(-quota // period)
    return None


def processors() -> int:
    """The processors this process may really use. In a container limited to fewer than
    its host has, `os.cpu_count()` gives the host's number."""
    try:
        count = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):  # Windows and macOS have no such call
        count = os.cpu_count() or 4
    return min(count, _quota() or count)


def at_once() -> int:
    """How many steps `kit go` does at the same time: `at_once` under [work] in
    church.toml, or two on a machine with four processors or more, and otherwise one."""
    return settings()["work"]["at_once"] or (2 if processors() >= 4 else 1)


def threads() -> int:
    """The threads one program is given: a processor each, up to sixteen (more was slower),
    leaving one for each step being done beside this one."""
    return max(1, min(16, processors()) - getattr(_here, "beside", 0))


@contextmanager
def doing(step: str, beside: int):
    """While a thread does a step beside others: what it says begins with the step's name."""
    _here.step, _here.beside = step, beside
    try:
        yield
    finally:
        _here.step, _here.beside = "", 0


def say(message: str) -> None:
    step = getattr(_here, "step", "")
    print(f"  {step}: {message}" if step else f"  {message}", flush=True)
