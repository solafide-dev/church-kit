"""A change to a flow, seen before the yes: what goes, what comes and what is different, before and after.

What changed is read from the two files, so nothing can be left out of the picture: a step whose words
changed is on it with those words, unless the agent says in a sentence what they mean for people.
"""

from __future__ import annotations

import subprocess
import tomllib
from dataclasses import dataclass, field

from PIL import Image

from . import ROOT
from . import agreed, draw as picture, flows, plainly, who_may
from .plainly import Box

OF_ALL = {"title": "Its name", "starts": "How it starts", "ask": "What people are asked for", "missing": "Who is asked for what is missing", "expects": "What is there already", "on": "What it works on", "ahead": "Clips before the sermon's yes", "about": "What is said about it"}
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
    if isinstance(was, who_may.Rule) or isinstance(now, who_may.Rule):
        was, now = (plainly.asked_how(r).replace("\n", "; ") if r else "nobody is named" for r in (was, now))
    if isinstance(was, str) and isinstance(now, str) and was and now:
        return agreed._pieces(was, now)
    show = lambda v: ", ".join(map(str, v)) or "nothing" if isinstance(v, (tuple, list)) else ", ".join(f"{k}: {show(x)}" for k, x in v.items()) or "nothing" if isinstance(v, dict) else "yes" if v is True else str(v or "nothing")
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


def draw(old: flows.Flow, new: flows.Flow, means: dict[str, tuple[str, str]] | None = None, asks: bool = True) -> Image.Image:
    """`means`: for a step, what its other words mean for people: how it was, and how it would be.
    `asks`: it waits for a yes; or else it is shown afterwards."""
    change, means = between(old, new), means or {}
    for name, step in new.steps.items():  # the church's few words for a step are no change of the work
        if name in old.steps and step.says:
            old.steps[name].says = step.says
    sheet = picture.Sheet(1200 + 300 * len(old.steps) + 500 * (len(change.words) + 1))
    sheet.para("A change to look at" if asks else "What changed", 32, picture.FAINT, bold=True)
    sheet.y += 2
    sheet.para(new.title, 48, bold=True)
    sheet.y += 10
    sheet.para("Nothing changes until you say yes. What isn't shown here stays as it is." if asks else "What isn't shown here is as it was.", 31, picture.FAINT)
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
    if any(name in means or name != "about" for name in change.words):
        sheet.para("What works differently" if shape else "What changes", 40, bold=True)
        sheet.y += 18
        titles = {s: b.title for b in plainly.boxes(new) for s in b.steps}
        told: dict[tuple[str, str] | str, list[str]] = {}
        for name, exactly in change.words.items():
            if name in means or name != "about":
                told.setdefault(means.get(name, exactly), []).append(titles.get(name) or OF_ALL[name])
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


def as_agreed(name: str) -> flows.Flow | None:
    """A flow as somebody who may last agreed to it; None where nobody did."""
    raw = (agreed.lock().get("flows") or {}).get(name)
    return flows.load(flows.FLOWS / f"{name}.toml", raw=raw) if raw else None


def as_saved(name: str, commit: str) -> flows.Flow | None:
    """A flow as it was saved in a commit; None when it was not there."""
    if commit.startswith("-"):
        raise SystemExit(f"{commit!r} is no commit.")
    got = subprocess.run(["git", "show", f"{commit}:./flows/{name}.toml"], cwd=ROOT, capture_output=True)
    if got.returncode:
        return None
    try:
        return flows.load(flows.FLOWS / f"{name}.toml", raw=tomllib.loads(got.stdout.decode("utf-8")))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError):
        raise SystemExit(f"flows/{name}.toml as it was in {commit} cannot be read.") from None


def meanings(given: list[str], change: Change) -> dict[str, tuple[str, str]]:
    """What the agent says each change means for people, as it is typed: "approve: You were reminded. | Nobody reminds you.\""""
    out = {}
    for text in given:
        name, colon, said = text.partition(":")
        before, bar, after = said.partition("|")
        if not (colon and bar and before.strip() and after.strip()):
            raise SystemExit(f"--means takes: \"STEP: how it was | how it would be\". It was given: {text!r}")
        if name.strip() not in change.words:
            raise SystemExit(f"Nothing is different in the words of {name.strip()!r}. What is: {', '.join(change.words) or 'nothing'}.")
        out[name.strip()] = (before.strip(), after.strip())
    return out


def in_words(change: Change, means=()) -> list[str]:
    """Everything that is different, for the agent, with the exact words, so that what it says of them leaves nothing out."""
    out = [*(f"  goes away: {s}" for s in change.goes), *(f"  new: {s}" for s in change.comes), *(f"  comes after other steps than before: {s}" for s in change.moved)]
    out += [f"  different in {s}: {w}" for s, w in change.words.items()]
    if bare := [s for s in change.words if s not in means and s != "about"]:
        out += ["", f"In the picture these stand as they are in the file: {', '.join(bare)}. Say what each means for people, leaving nothing out that they would miss, and make it again with:",
                "  " + " ".join(f"--means \"{s}: how it was | how it would be\"" for s in bare)]
    if "about" in change.words and "about" not in means:
        out += ["", "What the flow's `about` says is different too, and is not in the picture. If that means something for people, add: --means \"about: how it was | how it would be\""]
    return out
