"""Small helpers for transcripts and times, shared by tools."""

from __future__ import annotations

import re


def clock(seconds: float) -> str:
    s = int(seconds)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def lasting(seconds: float) -> str:
    """'17 minutes 40 seconds'"""
    minutes, left = divmod(round(seconds), 60)
    parts = [f"{n} {name}{'s' if n != 1 else ''}" for n, name in ((minutes, "minute"), (left, "second")) if n]
    return " ".join(parts) or "0 seconds"


def seconds(marker: str) -> int | None:
    """A time marker such as [12:34] or 1:02:03 as seconds, or None if it is not one."""
    parts = marker.strip(" []").split(":")
    if not 2 <= len(parts) <= 3 or not all(p.isdigit() for p in parts):
        return None
    total = 0
    for part in parts:
        total = total * 60 + int(part)
    return total


def paragraphs(segments: list[list], among: range | None = None) -> list[dict]:
    """Group sentence segments into readable paragraphs: start time + segment indexes.
    `among` is for part of a transcript: the indexes of its sentences."""
    among = range(len(segments)) if among is None else among
    out: list[dict] = []
    current: list[int] = []

    def flush() -> None:
        out.append({"t": int(segments[current[0]][0]), "segs": list(current)})
        current.clear()

    for i in among:
        current.append(i)
        length = sum(len(segments[j][2]) for j in current)
        gap = segments[i + 1][0] - segments[i][1] if i + 1 in among else 0
        if length >= 700 or (length >= 250 and gap >= 1.5) or gap >= 6:
            flush()
    if current:
        flush()
    return out


def within(segments: list[list], bounds: dict) -> range:
    """The indexes of the sentences that begin inside a sermon's bounds."""
    inside = [i for i, seg in enumerate(segments) if bounds["start"] <= seg[0] < bounds["end"]]
    return range(inside[0], inside[-1] + 1) if inside else range(0)


def marked(segments: list[list], sentences: bool = False) -> str:
    """The transcript as shown to a reader or a model: one paragraph a line, each starting
    with its time marker. These are the same paragraphs the website shows. With `sentences`,
    each later sentence in a paragraph has its time as well, in round brackets."""
    each = lambda i, first: segments[i][2] if first or not sentences else f"({clock(segments[i][0])}) {segments[i][2]}"
    return "\n".join(
        f"[{clock(p['t'])}] " + " ".join(each(i, not n) for n, i in enumerate(p["segs"])) for p in paragraphs(segments)
    )


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60].strip("-") or "sermon"
