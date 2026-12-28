"""All of a church's flows in one look: how they hang together, and for each what it is for, how it
starts, what it needs from people, when it last ran and what is on it. `uv run kit map` draws it.

Which flows look left over is worked out here too, from what was really done on them. That is said to
the agent with the reason, and it asks the church. Nothing here changes a flow.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from zoneinfo import ZoneInfo

from PIL import Image

from . import ROOT
from . import contracts, days, draw as picture, flows, history, plainly, progress, records
from .plainly import Box, listed
from .settings import settings


BROKEN = "There is a mistake in its file, so it can't be shown, and it doesn't run until that is fixed."
LONG = 30  # days after which a flow that was used once, or never, is asked about
NEEDS = ("Needs from you", "Needs from people")  # where the church says whom to ask, it says who
ANSWERS = ROOT / "agent" / "flows.json"  # what the church said of the flows that looked left over, or were put away


@dataclass
class Seen:
    flow: flows.Flow
    title: str
    purpose: str
    starts: str
    needs: str
    unasked: str  # what goes out though nobody said yes to it, in sentences
    last: str
    now: str
    done: list[tuple[str, dict]] = field(default_factory=list)  # what finished it, the oldest first
    on: list[dict] = field(default_factory=list)  # what is on it and seen
    hidden: list[dict] = field(default_factory=list)  # what is on it and hidden
    after: str = ""  # the flow whose sermons it begins from
    last_at: str = ""  # when something was last done on it
    why: list[str] = field(default_factory=list)  # why it looks left over; empty when it does not


def answers() -> dict:
    """{flow: {"said": "keep" or "away", "by", "at", "why"}}"""
    return json.loads(ANSWERS.read_text(encoding="utf-8")) if ANSWERS.exists() else {}


def digest(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def note(name: str, said: str, by: str, why: list[str], **more) -> None:
    held = {**answers(), name: {"said": said, "by": by, "at": records.now(), **more, **({"why": " ".join(why)} if why else {})}}
    if not said:
        del held[name]
    if held or ANSWERS.exists():
        records.write_json(ANSWERS, held)


def _day(at: str) -> str:
    day = datetime.fromisoformat(at).astimezone(ZoneInfo(settings()["church"]["timezone"]))
    now = datetime.now(day.tzinfo)
    return f"{day:%B} {day.day}" + (f", {day.year}" if (now - day).days > 300 else "")


def _many(count: int, on: str) -> str:
    one = "run" if on == "church" else contracts.types()[on].title.lower() if on in contracts.types() else on
    return f"{count} {one}" + ("" if count == 1 else "s")


def _done_here(flow: flows.Flow, every: list[dict]) -> list[tuple[str, dict]]:
    if flow.on == "church":  # its runs, those before and the last
        if not (run := records.run_of(flow.name)):
            return []
        ended = [r["finished"] for r in progress.of(run).get("kept") or [] if r.get("finished")] + [at for name, at in (progress.of(run).get("finished") or {}).items() if name == flow.name]
        return [(at, run) for at in sorted(ended)]
    return sorted(((line["at"], r) for r in every if (line := history.finished(r, flow.name))), key=lambda one: one[0])


def _jobs(flow: flows.Flow) -> set[tuple[str, str]]:
    """What the flow does, apart from how it begins: each task, and where to."""
    return {(t.name, days.place_of(s) if flows.is_posting(s) else "") for s in flow.steps.values() if (t := plainly.task_of(s)) and t.scope != "start"}


def _gives(flow: flows.Flow) -> set[str]:
    kept = {p for s in flow.steps.values() if s is not plainly.begins(flow) for p in flows.sure(s)} | ({"website"} if flows.publishers(flow) else set())
    return kept - {"recording", "posts"} | {f"posts:{p}" for p in days.places(flow)}


def broken() -> list[flows.Flow]:
    """The flows whose files have a mistake in them, so that nobody can say what they do."""
    return [f for f in flows.every().values() if not f.action and flows.problems(f)]


def seen() -> list[Seen]:
    wrong = {f.name for f in broken()}
    known = {name: f for name, f in flows.every().items() if name not in wrong and not f.action}
    kinds = {on: records.every(on=on) for on in {f.on for f in known.values()} | {contracts.SERMON} if on != "church"}
    out = []
    for flow in known.values():
        there = kinds.get(flow.on, [])
        if flow.on == "church" and (run := records.run_of(flow.name)):
            there = [run]
        done = _done_here(flow, there)
        on = [r for r in there if flow.name in progress.flows(r) and not flows.closed(flow, r)]
        steps = [e["done"] for r in there if flow.name in progress.flows(r) for e in progress.steps(r, flow.name).values() if e.get("done") and not records.hidden(r)]
        last = max([*(at for at, _ in done), *steps], default="")
        up = [r for r in on if not records.hidden(r)]
        ended = f", for \u201c{records.called(done[-1][1])}\u201d" if done and done[-1][0] == last and flow.on != "church" else ""
        names = [f"\u201c{records.called(r)}\u201d" for r in up]
        now = "nothing" if not up else f"{_many(len(up), flow.on)}: {listed(names)}" if len(up) <= 3 else _many(len(up), flow.on)
        out.append(Seen(flow, flow.title, plainly.purpose(flow), plainly.starting(flow), plainly.wanted(flow), plainly.unasked(flow), _day(last) + ended if last else "never", now, done, up, [r for r in on if records.hidden(r)], last_at=last))
    for one in out:
        if one.flow.on == "clip":
            one.after = _sermons_flow(one, out, kinds)
    kept = {name for name, a in answers().items() if a.get("said") == "keep"}  # asked once, and never again
    for one in out:
        one.why = [] if one.flow.name in kept else _left_over(one, out)
    return out


def _sermons_flow(one: Seen, every: list[Seen], kinds: dict) -> str:
    """The flow that the sermons of its clips came by: the one most of them were on, or the one that last ran."""
    of = {c.get("sermon") for _, c in one.done} | {c.get("sermon") for c in one.on}
    came = Counter(o.flow.name for o in every if o.flow.on == contracts.SERMON for _, s in o.done if s["id"] in of)
    if came:
        return came.most_common(1)[0][0]
    ran = [(o.done[-1][0], o.flow.name) for o in every if o.flow.on == contracts.SERMON and o.done]
    return max(ran)[1] if ran else next((o.flow.name for o in every if o.flow.on == contracts.SERMON), "")


def _old(at: str) -> bool:
    return (datetime.now().astimezone() - datetime.fromisoformat(at)).days > LONG


def _long_here(flow: flows.Flow) -> bool:
    """Whether the flow was first saved long ago."""
    got = subprocess.run(["git", "log", "--diff-filter=A", "--format=%aI", "--", str(flow.path)], cwd=ROOT, capture_output=True, text=True)
    return bool(got.returncode == 0 and got.stdout.split() and _old(got.stdout.split()[-1]))


def _left_over(one: Seen, every: list[Seen]) -> list[str]:
    """Why a flow looks left over, in sentences for a person; nothing when it does not.

    One that was used or set up in the last month is left alone, but for a job that was done in one go, where another flow
    in use does all of it and more: that one was made for the one time."""
    flow = one.flow
    if one.on:
        return []
    in_use = [o for o in every if o is not one and o.flow.on == flow.on and (o.on or o.last_at and not _old(o.last_at))]
    same = next((o for o in in_use if _jobs(flow) <= _jobs(o.flow)), None)
    covers = same or next((o for o in in_use if _gives(flow) <= _gives(o.flow)), None)
    first = plainly.begins(flow)
    brings = first is not None and plainly._is(first, *plainly.BRINGS)
    if brings and not covers:
        return []  # what is posted next may come in by it
    if not _old(one.last_at) if one.last_at else not _long_here(flow):  # of a new one nobody can tell: it has not had its turn yet
        in_one_go = len(one.done) == 1 or len({_day(at) for at, _ in one.done}) == 1
        more = [o for o in in_use if _jobs(flow) < _jobs(o.flow) or brings and _gives(flow) < _gives(o.flow)]
        if not (in_one_go and more):
            return []
        same = next((o for o in more if _jobs(flow) < _jobs(o.flow)), None)
        covers = same or more[0]
    if not one.done:
        why = ["It has never been used." if not one.last_at else "Nothing was ever finished on it."]
    elif len(one.done) == 1:
        named = "" if flow.on == "church" else f", for \u201c{records.called(one.done[0][1])}\u201d,"
        why = [f"It was used once{named} and that is finished."]
    elif not covers:
        return []
    elif brings and len({at[:10] for at, _ in one.done}) == 1:
        why = [f"It brought in {_many(len(one.done), flow.on)} on {_day(one.done[-1][0])}, and nothing since."]
    else:
        why = [f"It was last used on {_day(one.last_at)}."]
    if covers:
        why.append(f"\u201c{covers.title}\u201d does {'all of this for each new one' if not same else 'the same steps' if _jobs(flow) == _jobs(covers.flow) else 'the same steps, and more'}.")
    if brings:
        why.append("If it runs again, it could bring in a sermon you already have a second time.")
    return why


def _next_of(name: str) -> list[Seen]:
    return [s for s in seen() if s.after == name and not s.why]


def with_next(flow: flows.Flow, boxes: list[Box]) -> list[Box]:
    """The boxes of a flow, and below them the flows that begin from it."""
    ends = [b.id for b in boxes if not any(b.id in o.after for o in boxes)]
    for one in _next_of(flow.name):
        yes = any(s.is_yes for s in one.flow.steps.values())
        boxes = [*boxes, Box(f"next:{one.flow.name}", [], f"Next: {one.title}", "each one waits for its own yes" if yes else "", "next", ends)]
    return boxes


# The picture -----------------------------------------------------------------------------


def _card(sheet: picture.Sheet, one: Seen, left: float, asks: bool = False) -> tuple[float, float]:
    """One flow, on a card. Returns where it begins and ends."""
    top, inside, width = sheet.y, left + 30, picture.WIDTH - picture.EDGE - left - 60
    facts = [("Starts", one.starts), (NEEDS[plainly.named(one.flow)], one.needs), *([("Nobody's yes", one.unasked)] if one.unasked else []), ("Last ran", one.last), ("On it now", one.now)]
    if asks:
        facts = []
        if one.hidden:
            names = [f"\u201c{records.called(r)}\u201d" for r in one.hidden[:3]]
            facts.append(("Not finished", f"{_many(len(one.hidden), one.flow.on)}, hidden: {listed(names)}"))

    def write(paper: picture.Sheet) -> None:
        paper.y = top + 24
        paper.para(one.title, 38, bold=True, x=inside, width=width)
        paper.y += 4
        if one.purpose:
            paper.para(one.purpose, 31, picture.INK, x=inside, width=width)
        for name, said in facts:
            paper.y += 12
            paper.words(inside, paper.y, name, 28, picture.GREEN if name in NEEDS else picture.ORANGE if name == "Nobody's yes" else picture.FAINT, True)
            wide = picture.font(28, True).getlength(name) + 14
            lines = picture.wrap(said, picture.font(30), width - wide)
            if len(lines) > 1:
                paper.y += 37
                paper.para(said, 30, x=inside, width=width, lead=1.25)
            else:
                paper.words(inside + wide, paper.y - 1, said, 30)
                paper.y += 37
        if asks:
            paper.y += 14
            paper.para(" ".join(one.why), 30, picture.ORANGE, x=inside, width=width, lead=1.28)
        paper.y += 22

    write(trial := picture.Sheet())
    if asks:
        sheet.box((left, top, picture.WIDTH - picture.EDGE, trial.y), "next", dashed=True, edge=picture.ORANGE)
    else:
        sheet.box((left, top, picture.WIDTH - picture.EDGE, trial.y), "agent", edge="#9aa1a8", thick=3)
    write(sheet)
    return top, sheet.y


def _roots(kept: list[Seen]) -> list[Seen]:
    """The flows that begin from no other, those that others begin from first."""
    roots = [s for s in kept if not any(o.flow.name == s.after for o in kept)]
    return sorted(roots, key=lambda s: -sum(o.after == s.flow.name for o in kept))


def _in_order(kept: list[Seen]) -> list[Seen]:
    return [s for root in _roots(kept) for s in (root, *(o for o in kept if o.after == root.flow.name))]


def draw() -> Image.Image:
    every = seen()
    kept, left = [s for s in every if not s.why], [s for s in every if s.why]
    sheet = picture.Sheet()
    sheet.para(f"How the work is done at {settings()['church']['name']}", 48, bold=True)
    sheet.y += 26
    roots = _roots(kept)
    for root in roots:
        _, low = _card(sheet, root, picture.EDGE)
        for child in (s for s in kept if s.after == root.flow.name):
            sheet.y += 78
            sheet.line([(150, low), (150, sheet.y - 14)], dashed=False)
            sheet.head(150, sheet.y - 3)
            sheet.words(178, (low + sheet.y) / 2 - 2, "then, from the same sermon", 28, picture.FAINT, anchor="lm")
            _, low = _card(sheet, child, picture.EDGE + 60)
        sheet.y += 40
    for flow in broken():
        sheet.para(flow.title, 38, bold=True)
        sheet.para(BROKEN, 31, picture.RED)
        sheet.y += 24
    if left:
        sheet.y += 24
        sheet.para("Still needed?", 42, picture.ORANGE, bold=True)
        sheet.y += 2
        sheet.para(f"{'This one looks' if len(left) == 1 else 'These look'} left over. Keep {'it' if len(left) == 1 else 'them'}, or put {'it' if len(left) == 1 else 'them'} away? What was made with {'it' if len(left) == 1 else 'them'} stays either way.", 31)
        sheet.y += 24
        for one in left:
            _card(sheet, one, picture.EDGE, asks=True)
            sheet.y += 30
    return sheet.done()


def words() -> str:
    """The same in words, to be sent as they are."""
    every = seen()
    kept, left = _in_order([s for s in every if not s.why]), [s for s in every if s.why]
    lines = []
    for one in kept:
        lines += [" ".join(filter(None, [f"{one.title}.", one.purpose, f"It starts {one.starts}.", f"{NEEDS[plainly.named(one.flow)]}: {one.needs}.", one.unasked])),
                  f"Last ran: {one.last}. On it now: {one.now}.", ""]
    for flow in broken():
        lines += [f"{flow.title}. {BROKEN}", ""]
    for one in left:
        lines += [" ".join(filter(None, [f"Still needed? {one.title}.", one.purpose, *one.why])) + (f" Not finished on it: {_many(len(one.hidden), one.flow.on)}, hidden." if one.hidden else "") + " Keep it, or put it away?", ""]
    return "\n".join(lines).strip()


# Said to the agent ------------------------------------------------------------------------


def left_over_lines() -> list[str]:
    """Which flows look left over and what to do about it, for the agent; [] when none does."""
    if not (left := [s for s in seen() if s.why]):
        return []
    out = ["Look left over. Ask the church once about each, in these words: does it want to keep it, or put it away?"]
    for one in left:
        out += [f"  {one.flow.name}: {' '.join(one.why)}",
                f"    keep it (and never be asked again): uv run kit flows keep {one.flow.name} --by WHO",
                f"    put it away (it can come back):     uv run kit flows away {one.flow.name} --by WHO"]
    return out


def due() -> list[str]:
    """The flows that come around and did not run when they were due last, for the agent; and what its schedule has to do."""
    from . import agreed

    out = []
    for flow in flows.every().values():
        if not flow.every or flow.problems or agreed.stops(flow, None) or (at := days.last_due(flow.every)) is None:
            continue
        run = records.run_of(flow.name)
        zone = ZoneInfo(settings()["church"]["timezone"])
        if run and datetime.fromisoformat(progress.of(run)["run"]).astimezone(zone).replace(tzinfo=None) >= at:
            continue
        old = (days.now() - at).total_seconds() > 20 * 3600
        if old and not run:
            continue  # it was written after that, as far as anybody can tell: its first time is still to come
        out.append(f"{flow.title}: " + (f"it was due on {at:%A} at {at:%H:%M} and did not run. Is it in your own schedule? {schedule(flow)}" if old
                                        else f"due since {at:%A} {at:%H:%M}: uv run kit run {flow.name} --again, and then: uv run kit next {flow.name}"))
    return out


def schedule(flow: flows.Flow) -> str:
    """What the agent has to set on its own schedule, whole."""
    return f"Every {flow.every}: uv run kit run {flow.name} --again && uv run kit next {flow.name}, and do what that says."


def unfinished(flow: flows.Flow) -> list[tuple[dict, str]]:
    """What is still on a flow and has not finished it, hidden ones too, with what is left for each."""
    there = ([run] if (run := records.run_of(flow.name)) else []) if flow.on == "church" else records.every(on=flow.on)
    out = []
    for record in there:
        if flow.name not in progress.flows(record) or flows.closed(flow, record):
            continue
        left = [s for s, w in flows.state(flow, record).items() if w["state"] not in ("done", "skipped")] if not flows.problems(flow) else []
        out.append((record, f"{'hidden; ' if records.hidden(record) else ''}still to do: {', '.join(left) or 'nothing that the kit can tell'}"))
    return out
