"""The question at a pause as one text, ready to be sent: the same by every way, so that whoever is asked
sees all that goes out in one message, and nobody has to put it together twice. It stands by itself: it says
who asks and for which church, what it is and why they are asked, the words that go with it, where and when it
goes out, what follows from the answer, and how to answer. Beside it, the files to attach.

It holds what the pause shows and nothing that was not looked at; and no address."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from . import contracts, days, flows, progress, records, who_may
from .settings import settings

SHOWN = (".mp4", ".mov", ".jpg", ".jpeg", ".png", ".webp", ".pdf", ".pptx")  # what somebody can look at
MAIL = 20_000_000  # bytes: about the most that goes with an email
DETAILS = (("title", "Title"), ("passage", "Passage"), ("speaker", "Preached by"), ("name", "Name"), ("date", "Day"), ("summary", "Summary"))


@dataclass
class Question:
    subject: str
    text: str
    files: list[tuple[str, Path]] = field(default_factory=list)  # what each is, and where
    away: list[str] = field(default_factory=list)  # what should be attached and is not on this machine


def _day(value: str) -> str:
    try:
        return days.said(value)
    except ValueError:
        return value


def _what(record: dict) -> str:
    """What it is, in a few words: the clip "Empty hands"."""
    if records.is_run(record):
        return records.called(record)
    return f"the {contracts.types()[records.kind_of(record)].title.lower()} \"{records.called(record)}\""


def _list(names: list[str]) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _for_a_person(line: str) -> str:
    """What is to be told, without the commands in it: those are the agent's."""
    return " ".join(part for part in re.split(r"(?<=[.?!]) ", line.strip()) if "uv run" not in part and "`" not in part)


def _called(place: str) -> str:
    """A place as people call it: YouTube, and not youtube."""
    from . import providers

    found = providers.every().get(place)
    return found.title if found else place.replace("-", " ")


def _after(flow, step, record: dict) -> list:
    """The steps that wait for this pause and are still to be done, in order."""
    now = flows.state(flow, record)
    return [s for s in flows.order(flow) if step.id in flows.ancestors(flow, s.id) and now[s.id]["state"] not in ("done", "skipped")]


def _places(flow, step, record: dict) -> list[str]:
    return list(dict.fromkeys(days.place_of(s) for s in _after(flow, step, record) if flows.is_posting(s)))


def _words(record: dict, places: list[str]) -> list[str]:
    """What is written for each place that it goes to, whole; once where it is the same."""
    alike: dict[tuple, list[str]] = {}
    for place, held in progress.words(record).items():
        if not places or place in places:
            alike.setdefault((str(held.get("title") or "").strip(), str(held.get("words") or "").strip()), []).append(place)
    return [f"The words for {_list([_called(n) for n in names])}:\n\n" + "\n\n".join(filter(None, given)) for given, names in alike.items() if any(given)]


def _follows(flow, step, record: dict, places: list[str]) -> str:
    """What a yes lets happen, and what a no does."""
    from . import clips

    after = _after(flow, step, record)
    out = []
    page = records.is_sermon(record) and not record.get("public") and step.id in flows._holds_back(flow)
    if places:
        day = record.get(days.PIECE)
        later = [s for s in after if s.is_yes and any(flows.is_posting(x) and s.id in flows.ancestors(flow, x.id) for x in after)]
        out.append(f"With a yes it goes out to {_list([_called(p) for p in places])}" + (f" on {_day(day)}" if day and days.stands(record) != "over" else ", once it is asked for another day, since its day went by" if day else " as soon as that is done")
                   + (f", after one more question ({flows._label(later[0]).removeprefix('Pause: ')})" if later else "") + ".")
        if clips.is_clip(record) and days.sermon_first(flow, record):
            out.append("It waits until the sermon that it is from has its own yes too.")
    if page:
        out.append("With a yes its page may go on the church's website.")
    if not out:
        next_ = [flows._label(s) for s in after if not s.is_pause and not any(a.id in flows.ancestors(flow, s.id) for a in after if a.is_pause)]
        out.append(f"With a yes the work goes on: {'; '.join(next_[:4])}." if next_ else "With a yes this is settled.")
    return " ".join([*out, "With a no nothing of it goes on, and you are asked what should be different."])


def _files(flow, step, record: dict) -> tuple[list[tuple[str, Path]], list[str]]:
    """What the pause shows that can be looked at, and what of it is on another machine."""
    from . import clips

    known = contracts.pieces()
    looked = [p for p in dict.fromkeys((*flows.shown(flow, step, record), "picture", *(("video", "cover") if clips.is_clip(record) else ()))) if p in known]  # a clip that was made already came with its own
    away = records.elsewhere(record)
    out, gone = [], []
    for piece in looked:
        if piece in ("recording", "sound", "heard") or known[piece].kept not in ("work", "file", "record"):
            continue
        path = records.file_of(record, piece) if isinstance(records._file(record, piece) if known[piece].kept == "work" else record.get(piece), dict) else None
        if path is not None and path.suffix.lower() in SHOWN:
            out.append((known[piece].title, path))
        elif piece in away and Path(away[piece]).suffix.lower() in SHOWN:
            gone.append(f"{known[piece].title}: {away[piece]}")
    return out, gone


def question(flow, step, record: dict, rule: who_may.Rule | None, more: list[str] = ()) -> Question:
    """The whole question. `more` is what else is to be said with it: the agent's own sentence, and what the steps
    before the pause said a person should know."""
    from . import clips

    church, what, places = settings()["church"]["name"], _what(record), _places(flow, step, record)
    sermon = clips.sermon_of(record) if clips.is_clip(record) else None
    parts = [f"I am the agent that helps {church} with its work, and I ask this on its behalf."
             + (f" The church has somebody say yes to this before it goes on, and you are one of those who are asked: {who_may.asks(rule)}." if rule else "")]
    if about := flows.about(record):
        parts.append(f"{what[0].upper()}{what[1:]}:\n\n{about}")
    else:
        lines = [f"{label}: {_day(record[key]) if key == 'date' else record[key]}" for key, label in DETAILS if record.get(key) and isinstance(record[key], str)]
        if sermon:
            lines += [f"From the sermon: \"{sermon.get('title', '')}\"" + "".join(f", {v}" for v in (sermon.get("passage"), sermon.get("speaker"), _day(sermon["date"]) if sermon.get("date") else "") if v)]
        if said := (record.get("stretch") or {}).get("said"):
            lines.append(f"What is said in it: \u201c{said}\u201d")
        parts.append(f"It is about {what}.\n\n" + "\n".join(lines))
    parts.append(f"The question: {step.pause.strip()}")
    parts += _words(record, places)
    where = []
    if places:
        where.append(f"Where it goes: {_list([_called(p) for p in places])}")
        where.append(f"When: {_day(record[days.PIECE])}" if record.get(days.PIECE) else "When: as soon as there is a yes")
        parts.append("\n".join(where))
    if more := [m for m in (line.removeprefix("tell them as you ask: ") for line in more if line) if m != days.line(record) and "has not had its own yes yet" not in m]:  # both are said below
        if more := [plain for m in more if (plain := _for_a_person(m))]:
            parts.append("What you should know:\n" + "\n".join(f"- {line}" for line in more))
    files, away = _files(flow, step, record)
    if files:
        parts.append(f"Attached: {_list([f'{title.lower()} ({path.name})' for title, path in files])}.")
    parts.append(_follows(flow, step, record, places))
    parts.append("How to answer: reply to this in your own words, what you say to it. If something is to be different, say what: it is changed, and you see it again before anything goes on. "
                 "Until you have answered, nothing does.")
    return Question(f"{church}: {what}, for your answer", "\n\n".join(parts), files, away)


def _size(path: Path) -> str:
    size = path.stat().st_size
    return f"{size / 1e6:.1f} MB" if size >= 1e5 else f"{max(1, round(size / 1e3))} KB"


def told(it: Question) -> list[str]:
    """The question as the agent is handed it."""
    out = ["## The question, ready to send", "", "Send this as it stands, the whole of it, by every way: whoever is asked then sees all that goes out in one message. Read it first. What is wrong in it is put right where it is from "
           "(a title, the words of a post), and not in the message.", "", f"Subject, where the way has one: {it.subject}", "", "~~~text", it.text, "~~~"]
    if it.files or it.away:
        out += ["", "**Attach,** and not as links:", ""]
        out += [f"- {title}: `{path}` ({_size(path)})" + (", which is more than most mailboxes take: send a smaller copy there, or this by another way" if path.stat().st_size > MAIL else "") for title, path in it.files]
        out += [f"- {line}, which is on the machine that made it and not here. Ask from that machine, or bring the file here first: without it they cannot say yes to it" for line in it.away]
    return out
