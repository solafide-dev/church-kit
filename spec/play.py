#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Plays a flow through by the contracts of its tools, and says what's wrong with it. It runs no tool.

    uv run spec/play.py             every flow on every page
    uv run spec/play.py FILE.md     the flows on that page

It begins with what is there for certain: the fields that a new record of the flow's kind always has. Then it does
one step after another. A step runs only if everything that it takes is there for certain: from the start, made by an
earlier step, or asked for by a step that asks. What a tool only may find doesn't count.

It refuses a flow if: a step lacks something; a setting is missing that the tool can't do without; a message has a
value in it that comes from nowhere; a page shows another message than the flow sends, or a
status that this flow can't have; a step makes something that
nobody uses; a step uses what another step makes and doesn't wait for it, so that the outcome depends on which one is
faster; or both the flow and the words to the agent say when something is late.
It can't know whether a tool does what its contract says. Only running it shows that.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

SPEC = Path(__file__).resolve().parent
PAGES = SPEC.parent / "docs" / "the-design"
BRACES = re.compile(r"\{([^{}]*)\}")
FLOW = re.compile(r"<!-- fits: flow -->\n+```[a-z]*\n(.*?)^```", re.S | re.M)
STATUS = re.compile(r"<!-- fits: status -->\n+```[a-z]*\n(.*?)^```", re.S | re.M)
LATE = re.compile(r"\b(isn't|is not|hasn't|not) (yet )?(done|finished|there|come)\b|\btell an? admin|\bby (mon|tues|wednes|thurs|fri|satur|sun)day\b", re.I)


def load(name: str) -> dict:
    return yaml.safe_load((SPEC / f"{name}.yaml").read_text(encoding="utf-8"))


def always_there(kind: str, here: dict) -> set[str]:
    """The fields that a new record of this kind has for certain."""
    path = SPEC / "schemas" / f"{kind}.schema.json"
    held = json.loads(path.read_text(encoding="utf-8")).get("required", []) if path.exists() else here.get("starts", {}).get(kind, ["id"])
    return {f"{kind}.{f}" for f in held}


class Step:
    """One step with what its contract says, once its settings are known."""

    def __init__(self, given: dict, tools: dict):
        self.name, self.tool = given["name"], given["tool"]
        self.settings, self.requires = given.get("settings", {}), given.get("requires", [])
        self.known = self.tool.partition(".")[2] in tools
        c = self.contract = tools.get(self.tool.partition(".")[2], {})
        self.sends, self.begins = c.get("sends", False), c.get("begins")
        self.missing = [k for k in c.get("must_set", []) if self.settings.get(k) in (None, "", [])]
        self.strange = [k for k in self.settings if k not in {**c.get("settings", {}), "instructions": 1}]
        self.nowhere: list[str] = []  # in a message: what stands in braces and is no field
        self.takes = self._all(c.get("needs", []) + c.get("may_need", [])) + self._named(c.get("needs_from", []))
        self.uses = self._all(c.get("uses", []))
        self.gives = self._all(c.get("gives", [])) + self._named(c.get("gives_from", []))
        self.gives += [f for f, asks in c.get("gives_with", {}).items() if all(self.settings.get(k) == v for k, v in asks.items())]
        self.may_give = [f for f in self._all(c.get("may_give", [])) if f not in self.gives]

    def _all(self, fields: list[str]) -> list[str]:
        """`this` stands for the step's own tool, and `for` for each tool in the setting `for`."""
        out = []
        for f in fields:
            out += [f.replace(".for.", f".{t}.") for t in self.settings.get("for", [])] if ".for." in f else [f.replace(".this.", f".{self.tool}.")]
        return out

    def _named(self, settings: list[str]) -> list[str]:
        """The fields that a setting names: a field, a list of them, or a text with fields in braces."""
        out = []
        for k in settings:
            value = self.settings.get(k, [])
            if isinstance(value, str) and re.search(r"[\s{}]", value):
                inside = BRACES.findall(value)
                self.nowhere += [v for v in inside if "." not in v]
                out += [v for v in inside if "." in v]
            else:
                out += [value] if isinstance(value, str) else value
        return out


def play(flow: dict, kit: dict, page: str = "", others: tuple = ()) -> tuple[list[str], list[str]]:
    """What happened, step by step, and what's wrong. `page` is the part of the page about this flow.
    `others` are the church's other flows for the same kind of record: what this one makes can be for them."""
    tools, here = kit["tools"], kit["here"]
    steps = [Step(s, tools) for s in flow["steps"]]
    later = [Step(s, tools) for o in others if o["works_on"] == flow["works_on"] for s in o["steps"]]
    by_name, told, wrong = {s.name: s for s in steps}, [], []
    if len(by_name) != len(steps):
        wrong.append("two steps have the same name")
    makers = {}
    for s in steps:
        if not s.known:
            wrong.append(f"{s.name}: there's no contract for {s.tool}")
        wrong += [f"{s.name}: {s.tool} can't work without the setting '{k}', and the step doesn't give it" for k in s.missing]
        wrong += [f"{s.name}: {s.tool} has no setting '{k}'" for k in s.strange]
        wrong += [f"{s.name}: its message has {{{v}}} in it, which is no field" for v in s.nowhere]
        for f in s.gives:
            if f in makers:
                wrong.append(f"{makers[f]} and {s.name} both always make {f}")
            makers[f] = s.name

    # A message never waits for a link (decision-156), only for the step that posts.
    for s in steps:
        if s.contract.get("needs_from"):
            for f in [f for f in s.takes if re.search(r"\.posts\..+\.link$", f)]:
                if by := next((x for x in steps if f in (*x.gives, *x.may_give)), None):
                    s.takes[s.takes.index(f)] = f"step.{by.name}"

    # One step after another.
    have, maybe, done, left = always_there(flow["works_on"], here), {}, [], list(steps)
    told.append(f"at the start: {', '.join(sorted(have))}")
    lacks = lambda s: [w for w in dict.fromkeys([*s.takes, *s.requires]) if (w[5:] not in done if w.startswith("step.") else w not in have)]
    while now := next((s for s in left if not lacks(s)), None):
        have |= set(now.gives) | (always_there(now.begins, here) if now.begins else set())
        maybe.update({f: now.name for f in now.may_give})
        done.append(now.name)
        left.remove(now)
        told.append(f"{len(done)}. {now.name} ({now.tool}): takes {', '.join([*now.takes, *now.requires]) or 'nothing'}"
                    + (f"; makes {', '.join(now.gives)}" if now.gives else "") + (f"; may find {', '.join(now.may_give)}" if now.may_give else ""))
    stuck = {s.name for s in left}
    for s in left:
        behind = []
        for w in lacks(s):
            if w.startswith("step."):
                if w[5:] not in by_name:
                    wrong.append(f"{s.name}: it waits for {w}, which isn't in the flow")
                else:
                    behind.append(w[5:])
            elif makers.get(w) in stuck - {s.name}:
                behind.append(makers[w])
            elif w in maybe or any(w in x.may_give for x in left):
                wrong.append(f"{s.name}: it can't work without {w}. {maybe.get(w) or next(x.name for x in left if w in x.may_give)} only may find that, and no step gets it if it doesn't")
            else:
                wrong.append(f"{s.name}: it can't work without {w}, and nothing in the flow makes it or asks for it")
        if behind:
            told.append(f"never runs: {s.name}, which waits for {', '.join(dict.fromkeys(behind))}")
    if left and not wrong:
        wrong.append(f"{', '.join(sorted(stuck))} wait for each other, so none of them ever runs")

    # What each step waits for, directly or through others.
    direct = {s.name: {w[5:] if w.startswith("step.") else makers.get(w) for w in (*s.takes, *s.requires)} - {None, s.name} for s in steps}

    def before(name: str, seen: frozenset = frozenset()) -> set[str]:
        return set().union(*({n} | before(n, seen | {name}) for n in direct.get(name, set()) - seen)) if name not in seen else set()

    for s in steps:
        for f in s.uses:
            sure = makers.get(f) in before(s.name)  # it's there by then, and nobody else fills it in after that
            for m in steps:
                if not (sure and f in m.may_give) and m is not s and f in (*m.gives, *m.may_give) and m.name not in before(s.name) and s.name not in before(m.name):
                    wrong.append(f"{s.name}: it uses {f}, which {m.name} makes, and doesn't wait for it. Whether it's in there depends on which one is faster")
        if s.sends:
            continue
        for f in s.gives or s.may_give:
            if not any(f in (*x.takes, *x.uses, *x.requires) for x in (*steps, *later) if x is not s and x.name != s.name):
                wrong.append(f"{s.name}: it makes {f}, and nobody uses that")

    # What the page says about it.
    if page:
        plain = lambda t: " ".join(re.sub(r"^> ?", "", t, flags=re.M).split())
        for s in steps:
            if s.sends and isinstance(words := s.settings.get("words"), str):
                said = BRACES.sub(lambda m: str(here.get("values", {}).get(m[1], m[0])), words)
                if plain(said) not in plain(page):
                    wrong.append(f"{s.name}: the page doesn't show the message that this step sends: \"{plain(said)}\"")
        for m in STATUS.finditer(page):
            wrong += stands(json.loads(m[1]), steps, by_name, always_there(flow["works_on"], here))
        late = [s["name"] for s in flow["steps"] if "help_after" in s]
        if late and (m := re.search(r"\*\*What the agent is told,?\*\*(.*?)(?:\n\n|\Z)", page, re.S)):
            for said in re.findall(r'"([^"]+)"', m[1]):
                if LATE.search(said):
                    wrong.append(f"two places say when something is late: `help_after` in {', '.join(late)}, and the words to the agent: \"{said}\"")
    return told, wrong


def stands(status: dict, steps: list[Step], by_name: dict, start: set[str]) -> list[str]:
    """Whether a status on the page could be this flow's: each step is there once, and what is under way or waits fits."""
    run, wrong = status["runs"][0], []
    mine = [x["step"] for x in status.get("needs_you", {}).get("steps", []) if x["run"] == run["id"]]
    begun = [*run["done"], *(x["step"] for x in run.get("working", [])), *mine]
    said = [*begun, *(x["step"] for x in run["waiting"]), *(x["step"] for x in run.get("failed", []))]
    if sorted(said) != sorted(by_name):
        wrong.append(f"the status doesn't have each step of the flow once: {', '.join(sorted(set(said) ^ set(by_name))) or 'one is there twice'}")
    have = start | {f for n in run["done"] if n in by_name for f in by_name[n].gives}
    open_for = lambda s: [w for w in (*s.takes, *s.requires) if (w[5:] not in run["done"] if w.startswith("step.") else w not in have)]
    wrong += [f"the status has {n} as begun, and it still lacks {', '.join(open_for(by_name[n]))}" for n in begun if n in by_name and open_for(by_name[n])]
    for x in run["waiting"]:
        if x["step"] in by_name and re.fullmatch(r"[a-z-]+(\.[a-z0-9_-]+)+", x["for"]) and x["for"] not in open_for(by_name[x["step"]]):
            wrong.append(f"the status says that {x['step']} waits for {x['for']}, and that isn't what it lacks")
    return wrong


def flows_of(path: Path):
    """Each flow on a page: the heading that it stands under, the flow, the text of that part, and the other flows
    of the same church, which are those under the same `##`."""
    for example in re.split(r"^(?=## )", path.read_text(encoding="utf-8"), flags=re.M):
        here = [(part.splitlines()[0].lstrip("# "), yaml.safe_load(m[1]), part)
                for part in re.split(r"^(?=### )", example, flags=re.M) for m in FLOW.finditer(part)]
        for title, flow, part in here:
            yield title, flow, part, tuple(f for _, f, _ in here if f is not flow)


def the_kit() -> dict:
    return {"tools": load("tools")["tools"], "here": load("examples")}


def main() -> int:
    kit, bad = the_kit(), 0
    for path in [Path(a) for a in sys.argv[1:]] or sorted(PAGES.glob("*.md")):
        for title, flow, part, others in flows_of(path):
            told, wrong = play(flow, kit, part, others)
            print(f"\n{path.name}: {title}")
            print("\n".join(f"  {t}" for t in told))
            print("\n".join(f"  WRONG: {w}" for w in wrong) or "  It goes through, by the contracts. No tool was run.")
            bad += len(wrong)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
