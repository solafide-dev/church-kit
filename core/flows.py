"""A flow as it's written: what each step needs and makes, what's wrong with it, and what may be a surprise."""

from __future__ import annotations

from dataclasses import dataclass

from . import Refused, clock
from .church import Church
from .shapes import Broken
from .tools import Tool


@dataclass
class Step:
    """One step, with its contract filled in for this flow. Every field has its whole name."""
    name: str
    written: dict
    tool: Tool
    kind: str
    settings: dict
    needs: list[str]
    uses: list[str]
    gives: list[str]
    may_give: list[str]
    changes: list[str]
    adds: list[str]
    remade_with: list[str]

    @property
    def requires(self) -> list[str]:
        return [r for r in self.written.get("requires", []) if not r.startswith("step.")]

    @property
    def after(self) -> list[str]:
        return [r[5:] for r in self.written.get("requires", []) if r.startswith("step.")]

    @property
    def begins(self) -> str | None:
        return self.tool.contract.get("begins")

    @property
    def works_from(self) -> list[str]:
        return list(dict.fromkeys([*self.needs, *self.uses, *self.requires]))


class Flow:
    def __init__(self, church: Church, name: str):
        self.church, self.name = church, name
        self.written = church.flow(name)
        self.kind: str = self.written["works_on"]
        self.steps: dict[str, Step] = {}
        self.wrong: list[str] = []
        if self.kind not in church.kinds() or self.kind in ("person", "saved-order"):
            self.wrong.append(f"works_on: a flow can't work on `{self.kind}`")
            return
        for n, written in enumerate(self.written["steps"]):
            if written["name"] in self.steps:
                self.wrong.append(f"two steps are called {written['name']}. Each name is used once")
                continue
            try:
                self._add(written)
            except (Refused, Broken) as err:
                self.wrong.append(f"step {written['name']}: {err}")
        if not self.wrong:
            self._look()

    def _add(self, written: dict) -> None:
        tool = Tool(self.church, written["tool"])
        kind = tool.kind_in(self.kind)
        say = lambda text: self.wrong.append(f"step {written['name']}: {text}")
        if kind is None:
            say(f"{tool.name} doesn't work on a {self.kind}, or on something that belongs to one")
            return
        for text in tool.setting_problems(written.get("settings", {})):
            say(text)
        settings = {n: v for n, (v, _) in tool.settings(written.get("settings", {})).items()}
        named = {p: tool.names(p, kind, settings) for p in ("needs", "uses", "gives", "may_give", "changes", "adds")}
        if kind == "church" and tool.contract.get("begins"):  # it takes everything that's new, and is about no one record
            named = {p: [n for n in held if n.startswith("church.")] for p, held in named.items()}
        self.steps[written["name"]] = Step(written["name"], written, tool, kind, settings, **named, remade_with=tool.made_from(kind, settings))

    def makers(self, field: str, always: bool = False) -> list[Step]:
        """The steps that make a field, or that may."""
        return [s for s in self.steps.values() if field in s.gives or not always and field in s.may_give + s.changes + s.adds]

    def _look(self) -> None:
        """What a flow can't start with."""
        made: dict[str, str] = {}
        for s in self.steps.values():
            say = lambda text: self.wrong.append(f"step {s.name}: {text}")  # noqa: B023
            for f in s.gives:
                if f in made:
                    say(f"it always makes {f}, and so does {made[f]}. Take one of the two out")
                made.setdefault(f, s.name)
            for r in s.after:
                if r not in self.steps:
                    say(f"it requires step.{r}, and there's no such step")
            for f in s.requires:
                if self.church.field(f) is None or f.partition(".")[0] not in (s.kind, self.kind, "church"):
                    say(f"it requires {f}, and a {s.kind} has no such field")
            for f in [*s.needs, *s.requires]:
                shape = self.church.field(f) or {}
                if shape.get("x-given") == "churchkit" and not [m for m in self.makers(f) if m is not s] and f not in s.gives:
                    say(f"it needs {f}, which only ChurchKit makes, and no step here makes it. Add a step that does")
            for f in self.new_fields(s):
                if self.church.field(f) is None:
                    say(f"the contract of {s.tool.name} names {f}, and there's no such field")
            asking = s.written.get("ask")
            if asking and "ask_after" not in s.written:
                say("it says who is asked for help, and not after how long. Add `ask_after`")
            if "ask_after" in s.written and "give_up_after" in self.written and clock.length(s.written["ask_after"]) > clock.length(self.written["give_up_after"]):
                say("`ask_after` is longer than the flow's `give_up_after`, so nobody would ever be asked")
            for who in {w for a in (asking, s.written.get("approval")) if a for w in [*a["who"], *(w for n in a.get("if_nobody_answers", []) for w in n.get("ask", []))]}:
                self._someone(s.name, who)
        if circle := self._circle():
            self.wrong.append(f"these steps wait for each other: {', '.join(circle)}. Take out one of the lines under `requires`")

    def new_fields(self, s: Step) -> list[str]:
        return [f for part in (s.gives, s.may_give, s.changes, s.adds, s.needs, s.uses) for f in part if "*" not in f and "{" not in f]

    def _someone(self, step: str, who: str) -> None:
        kind, _, which = who.partition(".")
        roles = {"admin", *self.church.optional("config/people.yaml", "people-settings").get("roles", {})}
        if kind == "role" and which not in roles:
            self.wrong.append(f"step {step}: there's no role {which}. There are: {', '.join(sorted(roles))}")
        elif kind == "person" and not self.church.path(self.church.record_file(f"person/{which}")).exists():
            self.wrong.append(f"step {step}: there's nobody called {who}")

    def changers(self, step: Step) -> list[tuple[Step, list[str]]]:
        """The steps that change something this one works from. It waits for them, unless they need what it makes."""
        order, out = list(self.steps), []
        for c in self.steps.values():
            shared = [f for f in step.works_from if f in c.changes]
            if c is step or not shared or step.name in self.behind(c):
                continue
            if set(step.changes) & set(shared) and order.index(step.name) < order.index(c.name):
                continue  # both change it: one after the other, as they stand in the list
            out.append((c, shared))
        return out

    def behind(self, step: Step) -> set[str]:
        """Every step that makes what this one needs, and what those need."""
        out, new = set(), [step]
        while new:
            s = new.pop()
            for m in [*(m for f in [*s.needs, *s.requires] for m in self.makers(f) if f not in m.changes), *(self.steps[a] for a in s.after if a in self.steps)]:
                if m.name not in out and m is not s:
                    out.add(m.name)
                    new.append(m)
        return out

    def _circle(self) -> list[str]:
        waits = {s.name: {m.name for f in [*s.needs, *s.requires] for m in self.makers(f, always=True) if m is not s}
                 | {a for a in s.after if a in self.steps} | {c.name for c, _ in self.changers(s)} for s in self.steps.values()}
        while free := [n for n, held in waits.items() if not held & set(waits)]:
            for n in free:
                del waits[n]
        return list(waits)

    def not_built(self) -> list[str]:
        """What this flow takes that comes with a later part of ChurchKit."""
        out = []
        for s in self.steps.values():
            if "approval" in s.written:
                out.append(f"The step {s.name} needs someone's yes, and asking people isn't built yet.")
            if "ask_after" in s.written:
                out.append(f"The step {s.name} asks a person for help after a while, and asking people isn't built yet.")
            if why := s.tool.not_built():
                out.append(f"The step {s.name} uses {s.tool.name}: {why}.")
        return out

    def surprises(self) -> list[str]:
        out = []
        for s in self.steps.values():
            for f in s.uses:
                if f not in s.requires and (m := [m for m in self.makers(f, always=True) if m is not s]) and not self.changers(s):
                    out.append(f"The step {m[0].name} makes {f}, and {s.name} doesn't require it. So {s.name} may be done without it.")
            for f in s.needs:
                if not self.makers(f):
                    out.append(f"No step makes {f}, which {s.name} needs. Someone has to give it each time.")
            if "retry_every" in s.written and "ask_after" not in s.written:
                out.append(f"{s.name} can wait until the flow ends, and nobody is asked for help.")
        return list(dict.fromkeys(out))

    def must_be_right(self) -> None:
        if self.wrong:
            raise Refused(f"The flow {self.name} can't start:\n" + "\n".join(f"- {w}." for w in self.wrong) + f"\nIt's in flows/{self.name}.yaml.")
        if later := self.not_built():
            raise Refused(f"The flow {self.name} can't run yet:\n" + "\n".join(f"- {t}" for t in later))

    def table(self) -> list[list[str]]:
        rows = [["Step", "The tool needs", "This church also requires", "It makes", "Who says yes"]]
        for s in self.steps.values():
            makes = [*s.gives, *(f"{f}, changed" for f in s.changes), *(f"one more line in {f}" for f in s.adds)] + ([f"a new {s.begins}"] if s.begins and self.kind != s.begins else [])
            found = ("what it finds: " if makes else "What it finds: ") + ", ".join(s.may_give) if s.may_give else ""
            rows.append([s.name, ", ".join(s.needs) or "Nothing", ", ".join(s.written.get("requires", [])),
                         ", ".join(filter(None, [*makes, found])) or "Nothing", ", ".join(s.written.get("approval", {}).get("who", [])) or "Nobody"])
        return rows


def told(rows: list[list[str]]) -> str:
    """A table in plain text."""
    wide = [max(len(r[n]) for r in rows) for n in range(len(rows[0]))]
    lines = ["  ".join(c.ljust(w) for c, w in zip(r, wide)).rstrip() for r in rows]
    return "\n".join([lines[0], "  ".join("-" * w for w in wide), *lines[1:]])
