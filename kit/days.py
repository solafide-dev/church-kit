"""When something goes out, and where. The day is `goes_out` on a sermon or a clip, "2026-12-28", or "2026-12-28 18:00".

The steps that put it out in a place wait for that day, by the clock of the church (`timezone` in
church.toml), and from that hour on where one is given. They may run until the day is over. After that
they do not run by themselves: a machine that slept for a week would otherwise put out everything at once
when it wakes. That a day went by is told, and somebody gives another.

It is no part of what a person says yes to, so a yes holds whichever day it is moved to.

Where it goes is what the steps of its flow say, unless its record names the places itself (`goes_to`). A
step that posts to another place is settled without doing anything, and so is one that was put into the
flow after its yes, or after it was posted: a step that is new must not reach back to what was finished before.
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

PIECE, WHERE = "goes_out", "goes_to"
WEEK = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
_WRITTEN = re.compile(r"(\d{4}-\d{2}-\d{2}|[a-z]+)(?:[ T](\d{1,2}:\d{2}))?")


WEEK = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def comes_around(text: str) -> tuple[set[int], int, int] | None:
    """"Saturday 09:00" as its days of the week and its time; None when it says no such thing."""
    found = re.fullmatch(r"\s*(?:every\s+)?([a-z ,]+?)\s+(?:at\s+)?(\d{1,2}):(\d{2})\s*", text.casefold())
    if not found or int(found[2]) > 23 or int(found[3]) > 59:
        return None
    named = [w for w in re.split(r"[\s,]+|\band\b", found[1]) if w and w != "and"]
    if named == ["day"]:
        return set(range(7)), int(found[2]), int(found[3])
    which = {n for w in named for n, day in enumerate(WEEK) if w.rstrip("s") == day}
    return (which, int(found[2]), int(found[3])) if named and all(w.rstrip("s") in WEEK for w in named) else None


def last_due(text: str):
    """When something that comes around was due last, by the church's own clock; None when it never is."""
    if (said := comes_around(text)) is None:
        return None
    which, hour, minute = said
    here = now()
    for back in range(8):
        at = (here - timedelta(days=back)).replace(hour=hour, minute=minute, second=0, microsecond=0)
        if at.weekday() in which and at <= here:
            return at
    return None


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


def sent_off(step, record: dict) -> bool:
    """Whether a post was sent off to the step's place and nobody saw the end of it: the way in noted it, and asks after it."""
    from . import records

    return (records.work_folder(record) / f"begun-{place_of(step)}.json").exists()


def only_ask(flow, step, record: dict, by_name: bool = False) -> str:
    """Why a post that was sent off may be asked after and no more: today is not its day, or it does not go to this
    place. Then nothing is put out, neither its last request nor another file. "" when it may be. `by_name` is
    a step that was asked for by itself (`kit do --again`), which goes to its place whatever is said of places."""
    from . import flows

    if flow is None or not flows.is_posting(step) or not sent_off(step, record):
        return ""
    held = holds(step, record, sent=False, flow=flow) or ({} if by_name else settled(flow, step, record, sent=False))
    return held.get("why", "")


def sermon_first(flow, record: dict) -> str:
    """Why a clip does not go out yet though it may itself: its sermon has not had its own yes (`flows.kept_back`), as such
    a sermon is not on the website either, whether it is still on its flow or was taken off it. "" where nothing holds it:
    its sermon is public, was never asked about, or its flow has no pause; or the clip's flow says `ahead = true`. Without a
    flow, for a tool that is run by itself, a flow that the clip is on says that."""
    from . import agreed, clips, flows, records

    if not clips.is_clip(record) or (sermon := clips.sermon_of(record)) is None or sermon.get("public") or records.hidden(sermon):
        return ""
    known = flows.every()
    if any(f.ahead and (flow is not None or not agreed.stops(f, None)) for f in ([flow] if flow is not None else [known[n] for n in flows.names_on(record) if n in known])):
        return ""
    why = flows.kept_back(sermon)
    return why and f"its sermon, {sermon['id']}, has not had its own yes yet ({why}), and a clip does not go out before its sermon"


def holds(step, record: dict, sent: bool = True, flow=None) -> dict:
    """Why a step that is otherwise ready waits for the day, or a clip for its sermon: {"day": "to come" | "over" |
    "sermon", "why"}; {} when it does not. A post that was `sent_off` is let through on any day, to be asked after (`only_ask`)."""
    from . import flows, records

    if not flows.is_posting(step) or sent and sent_off(step, record):
        return {}
    day, first = stands(record), sermon_first(flow, record)
    if first and day != "over":
        return {"day": "sermon", "why": first + (f". Its day is {said(record[PIECE])}" if day else "")}
    if day in ("", "here"):
        return {}
    if day == "to come":
        return {"day": day, "why": f"it goes out on {said(record[PIECE])}"}
    return {"day": day, "why": f"its day, {said(record[PIECE]).partition(' from ')[0]}, went by without it, and nothing goes out late by itself. "
                               f"To put it out on another: uv run kit set {records.ref(record)} {PIECE} DAY (a date, today, or friday)" + (f". It waits for something else too: {first}" if first else "")}


def place_of(step) -> str:
    from . import flows

    return str(flows.settings(step).get("place") or step.id)


def places(flow, record: dict | None = None) -> list[str]:
    """Every place that the steps of a flow post to. Of a record, those it was to go to: without a place that is
    only for those that are named, when it was not. That is kept with a yes and with each post."""
    from . import flows

    return list(dict.fromkeys(place_of(s) for s in flow.steps.values() if flows.is_posting(s)
                              and (record is None or not s.only_when_named or place_of(s) in (record.get(WHERE) or ()))))


def settled(flow, step, record: dict, sent: bool = True) -> dict:
    """Why a posting step is not done for this one, though it is not posted there: {"why"}, with `new` where the step
    came later than its yes. {} when it is to be done."""
    from . import flows, records

    if flow is None or not flows.is_posting(step) or sent and sent_off(step, record):
        return {}
    place, ref = place_of(step), records.ref(record)
    if record.get(WHERE):
        return {} if place in record[WHERE] else {"why": f"it does not go to {place}. If it should: uv run kit set {ref} {WHERE} \"also {place}\""}
    if step.only_when_named:
        return {"why": f"it goes to {place} only when that is said of it: uv run kit set {ref} {WHERE} \"also {place}\""}
    held = flows.ledger(flow, record)
    first = flows.ancestors(flow, step.id)
    pauses = [held.get(s.id) or {} for s in flows.order(flow) if s.is_yes and s.id in first]
    if any("done" not in yes for yes in pauses):
        return {}  # it waits for a yes, and that one will say
    asked = sorted(pauses, key=lambda yes: yes["done"])[-1:]  # the last yes was given with everything in front of them
    # A yes, or where nobody was asked a post, from before the kit kept the places: a story was none of them.
    unknown = [] if flows.tool_of(step).contract.name == "post-a-story" else [place]
    before = asked or [e for s, e in held.items() if s != step.id and s in flow.steps and flows.is_posting(flow.steps[s]) and "done" in (e or {})]
    if any(place not in e.get("places", unknown) for e in before):
        return {"new": place, "why": f"{place} was not among its places {'when it had its yes' if asked else 'when it was first posted'}, so it was not put out there. If it should go there too: uv run kit set {ref} {WHERE} \"also {place}\""}
    return {}


def read_places(record: dict, text) -> list[str]:
    """The places as they are typed: "facebook, youtube"; "also facebook-story" and "not facebook-story", beside or
    without what it goes to now; or a list. Raises ValueError."""
    from . import copies, flows

    if isinstance(text, list):
        return text
    on = [flows.every()[n] for n in flows.names_on(record) if n in flows.every()]
    known = list(dict.fromkeys(p for f in on for p in places(f)))
    first, _, rest = " ".join(str(text).split()).partition(" ")
    named = [p for p in re.split(r"[\s,]+", rest if first in ("also", "not") else str(text).strip()) if p]
    if not named:
        raise ValueError(f"{text!r} names no place. Write it like \"facebook, youtube\", \"also facebook-story\" or \"not facebook-story\".")
    if wrong := [p for p in named if p not in known and not copies.posted(record, p)]:
        raise ValueError(f"No step of a flow it is on posts to {', '.join(wrong)}. Its places: {', '.join(known) or 'none'}.")
    # Of one that has finished its flow: where it is. A step that came into the flow since was never its to do.
    now_ = record.get(WHERE) or [p for f in on for s in f.steps.values() if flows.is_posting(s) and (p := place_of(s)) and (copies.posted(record, p) or not flows.closed(f, record) and not settled(f, s, record))]
    out = named if first not in ("also", "not") else [*now_, *named] if first == "also" else [p for p in now_ if p not in named]
    if not out:
        raise ValueError(f"It would go nowhere then. To be done with it: uv run kit leave FLOW {_ref(record)}")
    return list(dict.fromkeys(out))


def _ref(record: dict) -> str:
    from . import records

    return records.ref(record)


def open_places(record: dict) -> list[str]:
    """The places it is still to be put out in, by the flows it is on."""
    from . import flows

    out = []
    for flow in flows.under_way(record):
        if any(flows.is_posting(s) for s in flow.steps.values()):
            out += [place_of(flow.steps[s]) for s, w in flows.state(flow, record).items()
                    if flows.is_posting(flow.steps[s]) and w["state"] not in ("done", "skipped")]
    return list(dict.fromkeys(out))


def line(record: dict) -> str:
    """What is to be said of its day in a list; "" when it has none, or is out everywhere it goes."""
    if not (day := stands(record)):
        return f"goes to {', '.join(record[WHERE])} alone" if record.get(WHERE) and open_places(record) else ""
    if not (places := open_places(record)):
        return "" if record.get("posts") else f"its day is {said(record[PIECE])}, and no step of a flow it is on puts it out"
    where, when = ", ".join(places), said(record[PIECE])
    return {"to come": f"goes out on {when}: {where}", "here": f"goes out today: {where}", "over": f"its day, {when.partition(' from ')[0]}, went by, and it is not out: {where}"}[day]


def to_tell(flow, step, record: dict) -> list[str]:
    """What somebody who is asked for a yes hears of the day, where their yes lets it out."""
    from . import flows

    after = [s for s in flow.steps.values() if flows.is_posting(s) and step.id in flows.ancestors(flow, s.id)]
    if not after:
        return []
    asks = [] if record.get(WHERE) else [f"it is not put out at {place_of(s)} unless that is said: ask. If it should be: uv run kit set {_ref(record)} {WHERE} \"also {place_of(s)}\"" for s in after if s.only_when_named]
    if not (told := line(record)):
        return asks
    return [*asks, told + (". With a yes it still waits for another day" if stands(record) == "over" else "")]


def missed(sermons: list[dict]) -> list[str]:
    """Of those a run looked at: each whose day went by without it, also where something else holds it as well, such as a
    yes that never came. One that was sent off is not known to have missed it."""
    from . import flows, records

    out = []
    for record in sermons:
        if stands(record) != "over":
            continue
        now_ = [(flow.steps[s], w) for flow in flows.under_way(record) for s, w in flows.state(flow, record).items() if flows.is_posting(flow.steps[s]) and w["state"] not in ("done", "skipped")]
        late = [place_of(s) for s, _ in now_ if not sent_off(s, record)]
        if late:
            out.append(f"{records.ref(record)} was to go out on {said(record[PIECE]).partition(' from ')[0]}, and is not out: {', '.join(dict.fromkeys(late))}. It was not put out late. "
                       f"Ask for another day: uv run kit set {records.ref(record)} {PIECE} DAY"
                       + (f". It waits for something else too: {first}" if (first := next(filter(None, (sermon_first(f, record) for f in flows.under_way(record))), "")) else "" if any(w.get("day") for _, w in now_) else f". It waits for something else too: uv run kit next {records.ref(record)}"))
    return out
