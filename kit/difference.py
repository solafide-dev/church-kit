"""A change to a flow, seen before the yes: what goes, what comes and what is different, before and after.

What changed is read from the two files, so nothing can be left out of the picture: a step whose words
changed is on it with those words, unless the agent says in a sentence what they mean for people.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from PIL import Image

from . import flows, picture, plainly
from .agreed import _pieces
from .plainly import Box

STARTS = "starts"  # what is said of the whole flow and not of one step
OF_ALL = {"starts": "How it starts", "about": "What it's for", "ask": "What you're asked for", "title": "Its name"}
_PARTS = ("tool", "pause", "settings", "note", "needs", "gives", "rule", "only_when_named", "by_agent")


@dataclass
class Change:
    goes: list[str] = field(default_factory=list)
    comes: list[str] = field(default_factory=list)
    moved: list[str] = field(default_factory=list)  # comes after other steps than it did
    words: dict[str, str] = field(default_factory=dict)  # a step, or a part of the whole flow -> exactly what is different in it

    def __bool__(self) -> bool:
        return bool(self.goes or self.comes or self.moved or self.words)


def between(old: flows.Flow, new: flows.Flow) -> Change:
    out = Change([s for s in old.steps if s not in new.steps], [s for s in new.steps if s not in old.steps])
    for part in OF_ALL:
        if (was := getattr(old, part)) != (now := getattr(new, part)):
            out.words[part] = _exactly(was, now)
    for name, now in new.steps.items():
        if (was := old.steps.get(name)) is None:
            continue
        gone = lambda step, flow, other: {a for a in step.after if a in other.steps}
        if gone(was, old, new) != gone(now, new, old):
            out.moved.append(name)
        if said := [_exactly(getattr(was, p), getattr(now, p)) for p in _PARTS if getattr(was, p) != getattr(now, p)]:
            out.words[name] = "; ".join(said)
    return out


def _exactly(was, now) -> str:
    if isinstance(was, str) and isinstance(now, str) and was and now:
        return _pieces(was, now)
    show = lambda v: ", ".join(map(str, v)) if isinstance(v, (tuple, list)) else str(v or "nothing")
    return f"before: {show(was)}. After: {show(now)}"


def _near(flow: flows.Flow, wanted: set[str]) -> list[Box]:
    """The boxes of the steps that come, go or move, with what stands right above and below them."""
    boxes = plainly.boxes(flow)
    inside = {s: b.id for b in boxes for s in b.steps}
    here = {inside[s] for s in wanted if s in inside}
    keep = [Box(b.id, b.steps, b.title, b.under, b.look, [a for a in b.after if a in here]) for b in boxes if b.id in here]
    return keep


def _around(old: flows.Flow, new: flows.Flow, change: Change) -> set[str]:
    out: set[str] = set()
    for flow in (old, new):
        boxes = plainly.boxes(flow)
        changed = {b.id for b in boxes if {*b.steps} & {*change.goes, *change.comes, *change.moved}}
        above = {a for b in boxes if b.id in changed for a in b.after}
        beside = {b.id for b in boxes if {*b.after} & (above | changed)}
        out |= {s for b in boxes if b.id in changed | above | beside for s in b.steps}
    return out


def draw(old: flows.Flow, new: flows.Flow, means: dict[str, tuple[str, str]] | None = None) -> Image.Image:
    """`means`: for a step, what its other words mean for people: how it was, and how it would be."""
    change, means = between(old, new), means or {}
    for name, step in new.steps.items():  # the church's few words for a step are no change of the work
        if name in old.steps and step.says:
            old.steps[name].says = step.says
    sheet = picture.Sheet(1200 + 300 * len(old.steps) + 500 * (len(change.words) + 1))
    sheet.para("A change to look at", 32, picture.FAINT, bold=True)
    sheet.y += 2
    sheet.para(new.title, 48, bold=True)
    sheet.y += 10
    sheet.para("Nothing changes until you say yes. What isn't shown here stays as it is.", 31, picture.FAINT)
    sheet.y += 34
    shape = _around(old, new, change)
    if change.goes or change.comes or change.moved:
        for head, flow, marked, look, badge in (("Before", old, change.goes, "goes", "this goes away"), ("After", new, change.comes, "comes", "this is new")):
            sheet.para(head, 40, bold=True)
            sheet.y += 26
            boxes = _near(flow, shape)
            ids = {b.id for b in boxes if {*b.steps} & {*marked}}
            picture.draw(sheet, boxes, {i: look for i in ids}, {i: badge for i in ids})
            sheet.y += 50
    if change.words:
        sheet.para("What works differently" if shape else "What changes", 40, bold=True)
        sheet.y += 18
        titles = {s: b.title for b in plainly.boxes(new) for s in b.steps}
        told: dict[tuple[str, str] | str, list[str]] = {}
        for name, exactly in change.words.items():
            if name in means or name in new.steps or name in OF_ALL and name != "about":
                told.setdefault(means.get(name, exactly), []).append(OF_ALL.get(name) if name in OF_ALL else titles[name])
        for said, names in told.items():
            _different(sheet, " / ".join(dict.fromkeys(names)), said)
            sheet.y += 24
    return sheet.done()


def _different(sheet: picture.Sheet, name: str, said) -> None:
    top, x, width = sheet.y, picture.EDGE + 30, picture.WIDTH - 2 * picture.EDGE - 60
    lines = [("Before", said[0], picture.RED), ("After", said[1], picture.BLUE)] if isinstance(said, tuple) else [("Its words", said, picture.INK)]

    def write(paper: picture.Sheet) -> None:
        paper.y = top + 22
        paper.para(name, 36, bold=True, x=x, width=width)
        for head, words, colour in lines:
            paper.y += 8
            paper.words(x, paper.y + 1, head, 29, colour, True)
            paper.para(words, 31, x=x + 118, width=width - 118, lead=1.26)
        paper.y += 20

    write(trial := picture.Sheet(int(top) + 2400))
    sheet.box((picture.EDGE, top, picture.WIDTH - picture.EDGE, trial.y), "agent", edge="#9aa1a8", thick=3)
    write(sheet)


def in_words(old: flows.Flow, new: flows.Flow) -> list[str]:
    """What is different, for the agent: every step, with the exact words, so that what it says of them leaves nothing out."""
    change = between(old, new)
    return [*(f"goes away: {s}" for s in change.goes), *(f"new: {s}" for s in change.comes), *(f"comes after other steps now: {s}" for s in change.moved), *(f"other words in {s}: {w}" for s, w in change.words.items())]
