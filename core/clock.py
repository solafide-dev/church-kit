"""The one place where time is read. Tests put another clock here, for the commands and the workers alike."""

from __future__ import annotations

import re
import time
from datetime import UTC, datetime, timedelta

real = time.time  # the computer's own clock, only for how old a file is
sleep = time.sleep
TICK = 1.0  # seconds between two looks of something that waits


def seconds() -> float:
    return time.time()


def now() -> datetime:
    return datetime.fromtimestamp(seconds(), UTC)


def stamp(moment: datetime | None = None) -> str:
    return (moment or now()).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def read(text: str) -> datetime:
    return datetime.fromisoformat(text)


def length(text: str) -> timedelta:
    """An ISO 8601 duration, like PT5M or P6D."""
    k = re.fullmatch(r"P(?:(\d+)W)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", text)
    weeks, days, hours, minutes, secs = (int(n or 0) for n in k.groups())
    return timedelta(weeks=weeks, days=days, hours=hours, minutes=minutes, seconds=secs)
