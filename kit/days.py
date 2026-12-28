"""The day something goes out: `goes_out` on a sermon or a clip, "2026-12-28", or "2026-12-28 18:00".

The steps that put it out in a place wait for that day, by the clock of the church (`timezone` in
church.toml), and from that hour on where one is given. They may run until the day is over. After that
they do not run by themselves: a machine that slept for a week would otherwise put out everything at once
when it wakes. That a day went by is told, and somebody gives another.

It is no part of what a person says yes to, so a yes holds whichever day it is moved to.
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

PIECE = "goes_out"
WEEK = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
_WRITTEN = re.compile(r"(\d{4}-\d{2}-\d{2}|[a-z]+)(?:[ T](\d{1,2}:\d{2}))?")


def now() -> datetime:
    """What the church's clock says, with no zone on it: a day is compared as it is written, also when the clocks change."""
    from .settings import settings

    return datetime.now(ZoneInfo(settings()["church"]["timezone"])).replace(tzinfo=None)


def parts(value: str) -> tuple[date, str]:
    """The day, and the hour or ""."""
    day, _, hour = value.partition(" ")
    if hour:
        datetime.strptime(hour, "%H:%M")
    return date.fromisoformat(day), hour


def read(text) -> str:
    """The day as a person or an agent types it: a date, today, tomorrow, or a day of the week (the next one
    after today), each with an hour behind it or without. Raises ValueError, also for a day that is over."""
    typed, today = " ".join(str(text).split()), now().date()
    found = _WRITTEN.fullmatch(typed) or _WRITTEN.fullmatch(typed.lower())
    word, hour = found.groups() if found else ("", None)
    try:
        if word in ("today", "tomorrow"):
            day = today + timedelta(days=word == "tomorrow")
        elif word in WEEK:
            day = today + timedelta(days=(WEEK.index(word) - today.weekday() - 1) % 7 + 1)
        else:
            day = date.fromisoformat(word)
        at = datetime.strptime(hour, "%H:%M").strftime(" %H:%M") if hour else ""
    except ValueError:
        raise ValueError(f"{text!r} is not a day. Write it like 2026-12-28, \"2026-12-28 18:00\", today, tomorrow or friday.") from None
    if day < today:
        raise ValueError(f"{said(day.isoformat())} is over already. Today is {said(today.isoformat())}, by the church's clock.")
    return day.isoformat() + at


def said(value: str) -> str:
    """A day in words: "Monday 28 December", "Monday 28 December from 18:00"."""
    day, hour = parts(value)
    return f"{day:%A} {day.day} {day:%B}{f' {day.year}' if day.year != now().year else ''}{f' from {hour}' if hour else ''}"


def stands(record: dict) -> str:
    """Where its day is: "to come", "here", "over", or "" when it has none."""
    value = record.get(PIECE)
    if not value:
        return ""
    (day, hour), clock = parts(value), now()
    if clock.date() > day:
        return "over"
    return "here" if clock >= datetime.combine(day, datetime.strptime(hour or "00:00", "%H:%M").time()) else "to come"


def holds(step, record: dict) -> dict:
    """Why a step that is otherwise ready waits for the day: {"day": "to come" | "over", "why"}; {} when it does
    not. A post that was sent off, and whose end nobody saw, is asked after on any day."""
    from . import flows, records

    if not flows.is_posting(step) or (day := stands(record)) in ("", "here"):
        return {}
    if (records.work_folder(record) / f"begun-{flows.settings(step).get('place')}.json").exists():
        return {}
    if day == "to come":
        return {"day": day, "why": f"it goes out on {said(record[PIECE])}"}
    return {"day": day, "why": f"its day, {said(record[PIECE]).partition(' from ')[0]}, went by without it, and nothing goes out late by itself. "
                               f"To put it out on another: uv run kit set {records.ref(record)} {PIECE} DAY (a date, today, or friday)"}


def open_places(record: dict) -> list[str]:
    """The places it is still to be put out in, by the flows it is on."""
    from . import flows

    out = []
    for flow in flows.under_way(record):
        if any(flows.is_posting(s) for s in flow.steps.values()):
            out += [flows.settings(flow.steps[s]).get("place") or s for s, w in flows.state(flow, record).items()
                    if flows.is_posting(flow.steps[s]) and w["state"] not in ("done", "skipped")]
    return list(dict.fromkeys(out))


def line(record: dict) -> str:
    """What is to be said of its day in a list; "" when it has none, or is out everywhere it goes."""
    if not (day := stands(record)):
        return ""
    if not (places := open_places(record)):
        return "" if record.get("posts") else f"its day is {said(record[PIECE])}, and no step of a flow it is on puts it out"
    where, when = ", ".join(places), said(record[PIECE])
    return {"to come": f"goes out on {when}: {where}", "here": f"goes out today: {where}", "over": f"its day, {when.partition(' from ')[0]}, went by, and it is not out: {where}"}[day]


def to_tell(flow, step, record: dict) -> list[str]:
    """What somebody who is asked for a yes hears of the day, where their yes lets it out."""
    from . import flows

    after = [s for s in flow.steps.values() if flows.is_posting(s) and step.id in flows.ancestors(flow, s.id)]
    if not after or not (told := line(record)):
        return []
    return [told + (". With a yes it still waits for another day" if stands(record) == "over" else "")]


def missed(sermons: list[dict]) -> list[str]:
    """Of those a run looked at: each whose day went by without it, though nothing else holds it."""
    from . import flows, records

    out = []
    for record in sermons:
        late = [flows.settings(flow.steps[s]).get("place") or s for flow in flows.under_way(record) for s, w in flows.state(flow, record).items() if w.get("day") == "over"]
        if late:
            out.append(f"{records.ref(record)} was to go out on {said(record[PIECE]).partition(' from ')[0]}, and is not out: {', '.join(dict.fromkeys(late))}. It was not put out late. "
                       f"Ask for another day: uv run kit set {records.ref(record)} {PIECE} DAY")
    return out
