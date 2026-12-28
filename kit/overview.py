"""All of a church's flows in one look: how they hang together, and for each what it is for, how it
starts, what it needs from people, when it last ran and what is on it. `uv run kit map` draws it.

Which flows look left over is worked out here too, from what was really done on them. That is said to
the agent with the reason, and it asks the church. Nothing here changes a flow.
"""

from __future__ import annotations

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
    last: str
    now: str
    done: list[tuple[str, dict]] = field(default_factory=list)  # what finished it, the oldest first
    on: list[dict] = field(default_factory=list)  # what is on it and seen
    hidden: list[dict] = field(default_factory=list)  # what is on it and hidden
    after: str = ""  # the flow whose sermons it begins from
    why: list[str] = field(default_factory=list)  # why it looks left over; empty when it does not


def answers() -> dict:
    """{flow: {"said": "keep" or "away", "by", "at", "why"}}"""
    return json.loads(ANSWERS.read_text(encoding="utf-8")) if ANSWERS.exists() else {}


def note(name: str, said: str, by: str, why: list[str]) -> None:
    held = {**answers(), name: {"said": said, "by": by, "at": records.now(), **({"why": " ".join(why)} if why else {})}}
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


def seen() -> list[Seen]:
    known = {name: f for name, f in flows.every().items() if not f.problems and not f.action}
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
        out.append(Seen(flow, flow.title, plainly.purpose(flow), plainly.starting(flow), plainly.wanted(flow), _day(last) + ended if last else "never", now, done, up, [r for r in on if records.hidden(r)]))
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
    """Why a flow looks left over, in sentences for a person; nothing when it does not."""
    flow, why = one.flow, []
    if one.on:
        return []
    others = [o for o in every if o is not one and o.flow.on == flow.on and (o.on or o.done and (not one.done or o.done[-1][0] >= one.done[-1][0]))]
    same = next((o for o in others if _jobs(flow) <= _jobs(o.flow)), None)
    covers = same or next((o for o in others if _gives(flow) <= _gives(o.flow)), None)
    runs = {at[:10] for at, _ in one.done}
    first = plainly.begins(flow)
    brings = first is not None and plainly._is(first, *plainly.BRINGS)
    if not one.done:
        if not _long_here(flow):
            return []  # it is new, or nobody can tell: it has not had its turn yet
        why.append("It has never been used.")
    elif len(one.done) == 1 and (covers or _old(one.done[0][0])):
        why.append(f"It was used once, for \u201c{records.called(one.done[0][1])}\u201d, and that is finished.")
    elif len(runs) == 1 and brings:
        why.append(f"It brought in {_many(len(one.done), flow.on)} on {_day(one.done[-1][0])}, and nothing since.")
    elif not covers:
        return []
    if covers:
        why.append(f"\u201c{covers.title}\u201d does {'the same steps, and more' if same else 'all of this for each new one'}.")
    if brings and covers:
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
    facts = [("Starts", one.starts), (NEEDS[plainly.named(one.flow)], one.needs), ("Last ran", one.last), ("On it now", one.now)]
    if asks:
        facts = []
        if one.hidden:
            names = [f"\u201c{records.called(r)}\u201d" for r in one.hidden[:3]]
            facts.append(("Not finished", f"{_many(len(one.hidden), one.flow.on)}, hidden: {listed(names)}"))

    def write(paper: picture.Sheet) -> None:
        paper.y = top + 24
        paper.para(one.title, 38, bold=True, x=inside, width=width)
        paper.y += 4
        paper.para(one.purpose, 31, picture.INK, x=inside, width=width)
        for name, said in facts:
            paper.y += 12
            paper.words(inside, paper.y, name, 28, picture.GREEN if name in NEEDS else picture.FAINT, True)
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

    write(trial := picture.Sheet(int(top) + 1400))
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
    sheet = picture.Sheet(500 + 900 * max(1, len(every)))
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
        lines += [f"{one.title}. {one.purpose} It starts {one.starts}. {NEEDS[plainly.named(one.flow)]}: {one.needs}.",
                  f"Last ran: {one.last}. On it now: {one.now}.", ""]
    for one in left:
        lines += [f"Still needed? {one.title}. {one.purpose} {' '.join(one.why)}" + (f" Not finished on it: {_many(len(one.hidden), one.flow.on)}, hidden." if one.hidden else "") + " Keep it, or put it away?", ""]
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


def unfinished(flow: flows.Flow) -> list[tuple[dict, str]]:
    """What is still on a flow and has not finished it, hidden ones too, with what is left for each."""
    there = ([run] if (run := records.run_of(flow.name)) else []) if flow.on == "church" else records.every(on=flow.on)
    out = []
    for record in there:
        if flow.name not in progress.flows(record) or flows.closed(flow, record):
            continue
        if flow.on == "church" and not progress.steps(record, flow.name):
            continue
        left = [s for s, w in flows.state(flow, record).items() if w["state"] not in ("done", "skipped")] if not flow.problems else []
        out.append((record, f"{'hidden; ' if records.hidden(record) else ''}still to do: {', '.join(left) or 'nothing that the kit can tell'}"))
    return out
