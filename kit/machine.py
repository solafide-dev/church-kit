"""What this machine can carry: the processors the kit may really use, how many steps it
does at once, and how many threads each is given."""

from __future__ import annotations

import os
import threading
import time
from contextlib import contextmanager
from pathlib import Path

from .settings import settings

CGROUP = Path("/sys/fs/cgroup")  # where a container's limits are written, on Linux
_here = threading.local()  # the name of the step this thread is doing, when it is done beside others
_doing: list[str] = []  # the steps being done side by side just now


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
    """How many steps `churchkit go` does at the same time: `at_once` under [work] in
    church.toml, or two on a machine with four processors or more, and otherwise one."""
    return settings()["work"]["at_once"] or (2 if processors() >= 4 else 1)


def threads(most: bool = False) -> int:
    """The threads one program is given: a processor each, up to sixteen (more was slower),
    shared with the steps being done just now beside this one. `most` is for the one that
    takes far the longest (transcribing): it leaves each of the others one."""
    others = max(0, len(_doing) - 1)
    if most:
        return max(1, min(16, processors() - others))
    return max(1, min(16, processors() // (others + 1)))


def room_for_a_thread(wait: float = 20) -> bool:
    """Whether this machine gives the kit one more thread; it is asked again for a while. Typst wants one
    when it is first used, and where it gets none, it does not work again in the same run of the kit."""
    until = time.monotonic() + wait
    while True:
        try:
            threading.Thread(target=int, daemon=True).start()
            return True
        except RuntimeError:  # "can't start new thread"
            if time.monotonic() >= until:
                return False
            time.sleep(0.5)


def crowded() -> str:
    """How many threads are in use, of how many, where a container has a limit on them and it is nearly reached; otherwise ""."""
    try:
        most, now = (int((CGROUP / f"pids.{name}").read_text()) for name in ("max", "current"))
    except (OSError, ValueError):  # no container, or no limit
        return ""
    if now < 0.9 * most:
        return ""
    return f"{now} of the {most} threads it may have are in use"


def too_busy(doing_what: str, err: str = "") -> str:
    """What to say when the program that draws got no thread, or stopped for another reason of the machine's."""
    if err and "thread" not in err:
        return f"{doing_what}: {err}. A machine that is very busy, or short of memory, does this. Do it again when it is less so."
    held = crowded()
    return (f"{doing_what}: this machine has no thread to spare" + (f" ({held})" if held else "") + (f". It said: {err}" if err else "")
            + ". The kit asks for one alone, so fewer cannot help: end something else that is running here, or wait until it is done, and do this again.")


@contextmanager
def doing(step: str):
    """While a thread does a step beside others: what it says begins with the step's name."""
    _here.step = step
    _doing.append(step)
    try:
        yield
    finally:
        _here.step = ""
        _doing.remove(step)


def say(message: str) -> None:
    step = getattr(_here, "step", "")
    print(f"  {step}: {message}" if step else f"  {message}", flush=True)
