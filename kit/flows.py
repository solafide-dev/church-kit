"""Flows: a church's job, written down as a graph.

A flow is flows/<name>.toml. Each step names the tool that does it (or is a pause, in
the church's own words) and the steps it comes after. The file is the job itself: an
agent reads it and follows it, and code reads it with no thinking at all, to check it,
to say what is next for a sermon, to run the steps that are programs, and to draw it.

The kit writes flows/<name>.md (a picture and each step in words) and flows/README.md
from the .toml files. Nobody edits those by hand.
"""

from __future__ import annotations

import hashlib
import json
import re
import tempfile
import tomllib
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from . import CONFIG, DATA, FLOWS, ROOT
from . import agreed, asking, contracts, copies, days, history, people, progress, records, tools, who_may
from .settings import ConfigError
from .text import slugify

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
WRITTEN = "<!-- Written by `churchkit flows write` from {source}. Do not edit this page: change the .toml and run that again. -->"


@dataclass
class Step:
    id: str
    tool: str = ""
    pause: str = ""
    after: tuple[str, ...] = ()
    gives: tuple[str, ...] | None = None
    settings: dict = field(default_factory=dict)
    note: str = ""
    needs: tuple[str, ...] = ()  # pieces this church insists on, on top of the task's own
    only_when_named: bool = False  # a posting step that is done only for those whose record names its place (`goes_to`)
    rule: who_may.Rule | None = None  # of a pause: whom it asks, where the flow says so
    says: tuple[str, ...] = ()  # in a picture: this church's own few words for it, and a few more below them
    by_agent: bool = False  # of a pause: the agent looks for itself, and no yes to what goes out is asked here

    @property
    def is_pause(self) -> bool:
        return bool(self.pause)

    @property
    def is_yes(self) -> bool:
        """Whether a person says yes here."""
        return self.is_pause and not self.by_agent


@dataclass
class Flow:
    name: str
    path: Path
    title: str
    about: str = ""
    starts: str = ""
    expects: tuple[str, ...] = ()
    ask: tuple[str, ...] = ()  # what this church asks a person for
    steps: dict[str, Step] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)
    on: str = "sermon"  # the type of thing that goes through it, or "church": it runs for the church as a whole
    ahead: bool = False  # of clips: they may go out before their sermon has its own yes
    missing: who_may.Rule | None = None  # whom to ask for what is missing
    every: str = ""  # when a flow for the church as a whole comes around: "Saturday 09:00"
    action: str = ""  # the sentence of the church's table that this asks people about, where it is no file of its own


def load(path: Path, raw: dict | None = None, name: str = "") -> Flow:
    """One flow. One that is not written as a flow at all is one with a problem, so that it stops nothing but itself."""
    try:
        return _load(path, raw, name)
    except (AttributeError, TypeError, ValueError, KeyError) as err:
        return Flow(name or path.stem, path, name or path.stem, problems=[f"is not written as a flow: something in it is another thing than it should be ({err}). docs/flows.md says how one is written."])


def _load(path: Path, raw: dict | None = None, name: str = "") -> Flow:
    """A flow from its file; or from what was read of it already (`raw`), as it was at another time, say."""
    name = name or path.stem
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8")) if raw is None else raw
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as err:
        return Flow(name, path, name, problems=[f"cannot be read as TOML ({err})."])
    flow = Flow(name, path, raw.get("title") or name, raw.get("about", ""), raw.get("starts", ""),
                _called_now(raw.get("expects", [])), ask=_called_now(raw.get("ask", [])), on=str(raw.get("on", "sermon")), ahead=raw.get("ahead") is True, every=str(raw.get("every", "")))
    if "every" in raw and (flow.on != "church" or days.comes_around(flow.every) is None):
        flow.problems.append("'every' says when a flow for the church as a whole (on = \"church\") comes around: a day or several, and a time, such as \"Saturday 09:00\", \"Monday, Thursday 18:30\" or \"day 07:00\".")
    if "ahead" in raw and (flow.on != "clip" or raw["ahead"] not in (True, False)):
        flow.problems.append("'ahead' is true or false, and is for a flow of clips (on = \"clip\"): with true they may go out before their sermon has its own yes.")
    if flow.on != "church" and flow.on not in contracts.types():
        flow.problems.append(f"'on' is {flow.on!r}. It is a type of thing that goes through the flow ({', '.join(contracts.types())}; "
                             "a sermon when left out) or \"church\" (the flow runs for the church as a whole, on no data).")
    if not NAME.fullmatch(name):
        flow.problems.append("its file name should be lower case words joined by hyphens, such as weekly.toml.")
    if not raw.get("title"):
        flow.problems.append("missing 'title'.")
    for step_id, body in (raw.get("steps") or {}).items():
        said = body.get("says", []) if isinstance(body, dict) else []
        if not (isinstance(said, str) or isinstance(said, list) and len(said) < 3 and all(isinstance(s, str) for s in said)):
            flow.problems.append(f"step '{step_id}': 'says' is its few words in a picture, or two of them, the second for the line below: says = [\"You get one email\", \"the summary and every post\"].")
            body["says"] = []
    for key in raw:
        if key not in ("title", "about", "starts", "expects", "ask", "steps", "on", "ahead", "missing", "every"):
            flow.problems.append(f"unknown key '{key}'. A flow has title, about, on, every, starts, expects, ask, ahead, [missing] and [steps.<id>].")
    if "missing" in raw:
        flow.missing = _whom(raw["missing"], "[missing]", flow.problems)
    for step_id, body in (raw.get("steps") or {}).items():
        if not isinstance(body, dict):
            flow.problems.append(f"step '{step_id}' should be a table: [steps.{step_id}].")
            continue
        for key in body:
            if key not in ("tool", "pause", "after", "gives", "with", "note", "needs", "what", "to", "only_when_named", "says", *who_may._KEYS):
                of_all = key in ("title", "about", "starts", "expects", "ask", "on", "ahead")
                flow.problems.append(f"step '{step_id}': unknown key '{key}'. " + ("It is said of the whole flow: put it at the top of the file, above the first [steps.<id>]." if of_all else "A step has tool or pause, after, needs, gives, with, only_when_named, says and note; a pause also who, yes, in_turn and no_answer."))
        after = body.get("after", [])
        asked = {k: body[k] for k in ("what", "to") if k in body}  # what is sent and where, written on the step itself
        if body.get("only_when_named", False) not in (True, False):
            flow.problems.append(f"step '{step_id}': 'only_when_named' is true or false.")
        if asked and body.get("tool") != "send":
            flow.problems.append(f"step '{step_id}': '{next(iter(asked))}' is for the tool `send`.")
        rule = None
        if named := [k for k in who_may._KEYS if k in body]:
            if not body.get("pause"):
                flow.problems.append(f"step '{step_id}': '{named[0]}' says whom a pause asks, and this step is no pause.")
            elif body.get("who") == who_may.AGENT:
                if len(named) > 1:
                    flow.problems.append(f"step '{step_id}': who = \"{who_may.AGENT}\" asks nobody, so '{next(k for k in named if k != 'who')}' has nothing to say beside it.")
            else:
                rule = _whom({k: body[k] for k in named}, f"step '{step_id}'", flow.problems)
        flow.steps[step_id] = Step(
            id=step_id, tool=tools.now_called(body.get("tool", ""), {**asked, **dict(body.get("with", {}))}), pause=body.get("pause", ""),
            after=tuple([after] if isinstance(after, str) else after),
            gives=_called_now(body["gives"], given=True) if "gives" in body else None,
            settings={**(was := tools.meant(body.get("tool", ""))), **asked, **{k: v for k, v in dict(body.get("with", {})).items() if not was or k == "way"}},
            says=tuple([body["says"]] if isinstance(body.get("says"), str) else body.get("says", ())), only_when_named=body.get("only_when_named") is True, rule=rule, by_agent=bool(body.get("pause")) and body.get("who") == who_may.AGENT, note=body.get("note", ""), needs=_called_now(body.get("needs", [])),  # (an old tool's own settings went with it: only `way` is kept of them)
        )
    _work_out_after(flow)
    for step in flow.steps.values():
        if step.by_agent and not any(flow.steps[a].is_yes for a in ancestors(flow, step.id) if a in flow.steps):
            flow.problems.append(f"step '{step.id}': the agent may check something itself only after somebody has said yes to what goes out, and no pause before this one asks a person. "
                                 f"Put it after one, or take who = \"{who_may.AGENT}\" away, and a person is asked here.")
    return flow


def _whom(given, where: str, problems: list[str]) -> who_may.Rule | None:
    """Whom a pause, or a flow's [missing], asks."""
    if not isinstance(given, dict):
        problems.append(f"{where}: is a table that says whom to ask: who = {{ role = \"preacher\" }}.")
        return None
    if extra := [k for k in given if k not in who_may._KEYS]:
        problems.append(f"{where}: '{extra[0]}' is not known. It takes: {', '.join(who_may._KEYS)}.")
    if "who" not in given:
        problems.append(f"{where}: '{next(iter(given), 'it')}' needs 'who' beside it: who = {{ title = \"elder\" }}.")
        return None
    return who_may.read_rule(given, where, problems)


def _called_now(names, given: bool = False) -> tuple[str, ...]:
    """The pieces a flow names, by the names they have now: a flow written before 0.8 may
    say `places`, or `bounds`."""
    return tuple(dict.fromkeys(contracts.called_now(n, given) if isinstance(n, str) else n for n in names))


def _work_out_after(flow: Flow) -> None:
    """Fill in the `after` a flow leaves out: a step that needs a piece nothing before it
    gives comes after the step that does. An `after` that is written stands. A step that
    only may give the piece (the reader may write a title) is not waited for when a person
    is asked for it, or it may come with the sermon: the piece decides, whoever gives it."""
    begins = [s.id for s in flow.steps.values() if (t := tool_of(s)) and t.contract and t.contract.scope == "start"]
    known = {*flow.expects, *flow.ask}
    added: dict[str, list[str]] = {}

    def add(step: Step, earlier: list[str]) -> None:
        new = tuple(e for e in earlier if e not in step.after)
        step.after += new
        added.setdefault(step.id, []).extend(new)

    for step in flow.steps.values():
        if step.id in begins or step.is_pause:
            continue
        for piece in needs(step):
            before = ancestors(flow, step.id)
            if any(piece in leaves(flow.steps[a]) for a in before):
                continue
            others = [s for s in flow.steps.values() if s.id != step.id and s.id not in before and step.id not in ancestors(flow, s.id)]
            always = [s.id for s in others if piece in sure(s)]
            maybe = [s.id for s in others if piece in gives(s) or piece in leaves(s) and piece not in changes(s)]
            first = [i for i in maybe if i in begins]
            add(step, always or ([] if piece in known else first or maybe))
        if not step.after and begins:
            add(step, begins[:1])
    for step_id, new in added.items():  # leave out what another arrow already says
        step = flow.steps[step_id]
        for one in new:
            if any(one in ancestors(flow, other) for other in step.after if other != one and other in flow.steps):
                step.after = tuple(a for a in step.after if a != one)


def every(folder: Path | None = None) -> dict[str, Flow]:
    church, folder = folder is None, folder or FLOWS
    out = {p.stem: load(p) for p in sorted(folder.glob("*.toml"))} if folder.is_dir() else {}
    if church:
        out = {**_of_the_table(), **agreed.flows_in_force(out)}
    return out


def put_away(name: str) -> Path:
    """Where a flow is kept that the church does not use now. Nothing reads it there but the command that takes it back."""
    return FLOWS / "put-away" / f"{name}.toml"


def _of_the_table() -> dict[str, Flow]:
    """A sentence of the church's own table that takes the word of several is put to them as the
    one pause of a flow for the church as a whole, and kept as one: `churchkit run "..." --about "..."`."""
    if not agreed.TABLE.exists() and not (CONFIG / who_may.FILE).exists():
        return {}
    out = {}
    for action, rule in agreed.table().asked.items():
        name = slugify(action)
        out[name] = Flow(name, CONFIG / who_may.FILE, action[:1].upper() + action[1:], on="church", action=action,
                         steps={"agreed": Step("agreed", pause=f"To {action}." if not action.lower().startswith("to ") else f"{action}.", rule=rule)})
    return out


def after_the_yes(flow: Flow) -> str:
    """What comes once a sentence of the church's table has its yeses."""
    if not flow.action:
        return ""
    return {"do": "now do it, as it was put to them, and tell the owner afterwards", "propose": "now prepare it, as it was put to them, and ask the owner before you do it"}[agreed.table().then[flow.action]]


def about(record: dict) -> str:
    """What a run of a flow for the church as a whole puts to people, whole."""
    return str(progress.of(record).get("about") or "") if records.is_run(record) else ""


# Taken off a flow before its answer. In a church that has an admin, a sermon or a clip that is taken off
# a flow while a pause there still held something back carries a mark (`waits`, among its sources), and
# nothing new of it goes out while it has that: no page, no post by a flow that asks nobody, none by a tool
# run by itself. A yes takes the mark away, or the word of somebody who may settle it. `left_unanswered` is
# the one place that says so, whatever the flows say now. Where nobody is written down there is no such
# mark: there, to take one off a flow and put it on another is how it is let out.

MARK = "waits"


def left_unanswered(record: dict) -> str:
    """Why nothing new of it may go out: it was taken off a flow before it had its answer there. "" when it may."""
    if not agreed.begun():
        return ""
    if mark := history.source(record, MARK):
        return f"it was taken off the flow {mark.get('flow')!r} before it had its answer there"
    left = history.source(record, "public")  # one that was taken off before the church had an admin
    return "it was taken off a flow before it had its answer there" if records.LEFT in (left.get("tool"), left.get("was")) else ""


def answered(record: dict) -> None:
    """Take the mark away: there is a yes, or the word of somebody who may settle it. The caller saves."""
    history.drop_source(record, MARK)
    left = history.source(record, "public")
    if left.get("tool") == records.LEFT:
        history.set_source(record, "public", "tool", "kit")
    left.pop("was", None)


def _lets_out(flow: Flow) -> list[str]:
    """The pauses of a flow that something waits for before it goes out: a post, or the page."""
    posts = {a for s in flow.steps.values() if is_posting(s) for a in ancestors(flow, s.id) if flow.steps[a].is_pause}
    page = set(_holds_back(flow)) if flow.on == contracts.SERMON else set()
    return [s for s in flow.steps if s in posts | page]


def by_the_yes(flow: Flow, record: dict) -> None:
    """A pause was passed: when nothing of this flow that goes out waits for another, that is the answer the mark waited for."""
    if left_unanswered(record) and (pauses := _lets_out(flow)):
        now = state(flow, record)
        if all(now[p]["state"] in ("done", "skipped") for p in pauses):
            answered(record)


def _mark(name: str, record: dict) -> None:
    """Before it is taken off a flow: keep that it waited there, and what was said to it there."""
    flow, held = every().get(name), progress.steps(record, name)
    if records.kind_of(record) not in (contracts.SERMON, "clip"):
        return
    if flow is None or flow.problems or agreed.stops(flow, None):
        waits = True  # what it asks for is not known, or was changed and nobody who may has said yes to that
    elif closed(flow, record):
        waits = False
    else:
        now, out = state(flow, record), set(_lets_out(flow))
        if record.get("public"):  # its page is there: only a post can still wait
            out = {a for s in flow.steps.values() if is_posting(s) for a in ancestors(flow, s.id) if flow.steps[a].is_pause}
        waits = any(now[p]["state"] not in ("done", "skipped") for p in out)
    if waits:
        before = history.source(record, MARK).get("said") or {}
        said = {step: kept for step, entry in held.items() if (kept := _said_so_far(entry))}
        history.set_source(record, MARK, "tool", records.LEFT, flow=name, said={**before, **({name: said} if said else {})} or None)


def _said_so_far(entry: dict) -> list[dict]:
    """What was said to a question that is not settled yet, with what it was about, for when it is put again."""
    if "done" in entry and "again" not in entry:
        return []
    now = [{**{k: entry[k] for k in ("answers", "asked_of") if entry.get(k)}, "about": entry.get("asked_about") or entry.get("showed")}] if entry.get("answers") else []
    return [*(entry.get("earlier") or []), *now]


def said_before(flow: Flow, record: dict) -> None:
    """Where a run puts the same words to people as one before it: what they said to them stands. Of a run that was
    passed, a no that was settled and never taken back does. The caller saves."""
    old = next((r for r in reversed(progress.of(record).get("kept") or []) if r.get("about") == about(record)), None) if about(record) else None
    for step, entry in ((old or {}).get("steps") or {}).items():
        said = entry.get("answers") or []
        if old.get("finished"):
            plain = {a["by"]: a for a in said if a["said"] in ("yes", "no")}
            said, asked_of = [a for a in plain.values() if a["said"] == "no"], None
        else:
            asked_of = entry.get("asked_of")
        if said and step in flow.steps:
            progress.step(record, flow.name, step)["earlier"] = [{"answers": said, **({"asked_of": asked_of} if asked_of else {}), "about": {"about": digest(record, "about")}}]


def waits_for_a_word(record: dict) -> str:
    """Why nothing new may come of the flows it is on: one of them was changed, and nobody who may has said yes to that. ""
    when none was."""
    return next(filter(None, (agreed.stops(flow, None) for flow in under_way(record))), "")


def get(name: str) -> Flow:
    found = every().get(name)
    if found is None and put_away(name).exists():
        raise ConfigError(f"the flow {name!r} was put away. To take it back: churchkit flows back {name}", "flows")
    if found is None:
        known = ", ".join(every()) or "none yet"
        raise ConfigError(f"there is no flow named {name!r}. This church's flows: {known}.", "flows")
    return found


# What a step is ----------------------------------------------------------------------


def tool_of(step: Step) -> tools.Tool | None:
    return tools.every().get(step.tool) if step.tool else None


def needs(step: Step) -> tuple[str, ...]:
    """The pieces a step cannot be done without: its task's, and what this church insists on."""
    tool = tool_of(step)
    sent = str(settings(step).get("what") or "") if tool and tool.name == "send" else ""
    return tuple(dict.fromkeys((*(tool.contract.needs if tool and tool.contract else ()), *([sent] if sent in contracts.pieces() else []), *step.needs)))


def gives(step: Step) -> tuple[str, ...]:
    """The pieces a step is asked for: the ones it names, or all its task can give."""
    tool = tool_of(step)
    if tool is None or tool.contract is None:
        return ()
    return step.gives if step.gives is not None else tool.contract.can_give


def sure(step: Step) -> tuple[str, ...]:
    """The pieces a sermon has once the step is done: the ones it names, or the ones its
    task always gives. These decide whether a sermon already has what the step is for."""
    tool = tool_of(step)
    if tool is None or tool.contract is None:
        return ()
    return step.gives if step.gives is not None else tool.contract.gives


def leaves(step: Step) -> tuple[str, ...]:
    """Every piece there may be once a step is done: what it gives, what it changes, and what
    the kit writes down itself then."""
    tool = tool_of(step)
    return (*gives(step), *changes(step), *(tool.contract.follows if tool and tool.contract else ()))


def changes(step: Step) -> tuple[str, ...]:
    tool = tool_of(step)
    return tool.contract.changes if tool and tool.contract else ()


def settings(step: Step) -> dict:
    tool = tool_of(step)
    return tools.settings_for(tool, step.settings) if tool else {}


def doer(step: Step) -> str:
    """Who does a step: "person", "agent" or "code"."""
    if step.is_pause:
        return "agent" if step.by_agent else "person"
    tool = tool_of(step)
    if tool is None:
        return "code"
    if tool.kind == "agent":
        from . import providers

        return "code" if tools.by_design(tool, settings(step)) or providers.answers_by_program(tool, settings(step)) else "agent"
    if tool.kind == "provider":
        return "agent" if tools.does(tool, settings(step)) == "agent" else "code"
    return "person" if tool.kind == "person" else "code"


def ancestors(flow: Flow, step_id: str) -> list[str]:
    seen: list[str] = []
    todo = list(flow.steps[step_id].after)
    while todo:
        current = todo.pop()
        if current in seen or current not in flow.steps:
            continue
        seen.append(current)
        todo += flow.steps[current].after
    return seen


def at_approval(flow: Flow, step_id: str) -> list[str]:
    """What the tools of the steps before a pause ask to be done with what the church says
    there: a tool that learns from approval, such as make-card, writes it down."""
    out = []
    if flow.steps[step_id].by_agent:
        return out  # nobody was asked, so nobody said anything
    for earlier in reversed(ancestors(flow, step_id)):
        tool = tool_of(flow.steps[earlier])
        if tool is not None and tool.at_approval and doer(flow.steps[earlier]) != "code":
            out.append(f"{earlier}: {tool.at_approval.replace('$resources', f'resources/{tool.name}')}")
    return out


def told(flow: Flow, step_id: str, record: dict) -> list[str]:
    """What the steps before a pause said a person should know before they say yes: a song
    with no words, say. Each thing once."""
    before, held = ancestors(flow, step_id), ledger(flow, record)
    return list(dict.fromkeys(line for s in order(flow) if s.id in before for line in (held.get(s.id) or {}).get("told", ())))


def order(flow: Flow) -> list[Step]:
    """The steps with every step after the ones it depends on, otherwise as written."""
    done: list[str] = []
    left = list(flow.steps)
    while left:
        ready = [s for s in left if all(a in done or a not in flow.steps for a in flow.steps[s].after)]
        if not ready:
            return [flow.steps[s] for s in done + left]  # a loop; problems() reports it
        done.append(ready[0])
        left.remove(ready[0])
    return [flow.steps[s] for s in done]


# Checking a flow ---------------------------------------------------------------------


def problems(flow: Flow) -> list[str]:
    """Everything that would stop this flow being the job it claims to be."""
    out = list(flow.problems)
    known_pieces = contracts.pieces()
    kind = contracts.types().get(flow.on)
    for key, named in (("expects", flow.expects), ("ask", flow.ask)):
        for piece in named:
            if piece not in known_pieces:
                out.append(f"'{key}' names {piece!r}, which is not a piece of sermon data.")
            elif kind is None or piece not in kind.pieces:
                out.append(f"'{key}' names {piece!r}, which {contracts.one(flow.on)} does not have.")
    if not flow.steps:
        out.append("has no steps.")
    for step in flow.steps.values():
        where = f"step '{step.id}'"
        if not NAME.fullmatch(step.id):
            out.append(f"{where}: a step's id is lower case words joined by hyphens.")
        if bool(step.tool) == bool(step.pause):
            out.append(f"{where}: needs either 'tool' or 'pause', and not both.")
            continue
        for earlier in step.after:
            if earlier not in flow.steps:
                out.append(f"{where}: comes after '{earlier}', which is not a step in this flow.")
        for piece in step.needs:
            if piece not in known_pieces:
                out.append(f"{where}: 'needs' names {piece!r}, which is not a piece of sermon data.")
            elif kind is None or piece not in kind.pieces:
                out.append(f"{where}: 'needs' names {piece!r}, which {contracts.one(flow.on)} does not have.")
        if step.is_pause:
            if step.needs:
                out.append(f"{where}: a pause waits for a person, so it takes no 'needs'. Put it on the steps before the pause.")
            if not step.after and flow.on != "church":
                out.append(f"{where}: a pause holds back what comes after something, so it needs 'after'.")
            continue
        tool = tool_of(step)
        if step.only_when_named and tool is not None and not is_posting(step):
            out.append(f"{where}: 'only_when_named' is for a step that posts to a place, and this one does not.")
        if tool is None:
            gone = step.tool in ("sermon-index", "post-youtube", "post-podcast", "post-facebook", "push-to-github", "send-to-github")
            out.append(f"{where}: names the tool {step.tool!r}, which does not exist. "
                       + ("It has another name now: run `churchkit migrate`." if gone
                          else "`churchkit tools` lists them."))
            continue
        out += [f"{where}: its tool {tool.name}: {p}" for p in tool.problems]
        if tool.contract is None:
            continue
        task = tool.contract
        out += tools.settings_problems(tool, step.settings, f"{where}, 'with'")
        if tool.name == "send" and not {"what", "to"} & {*step.settings, *tools.config("send")}:
            out.append(f"{where}: the tool `send` takes what was made to a place, and needs 'what' and 'to'. What saves the church's work is `save` "
                       "since version 0.8: `churchkit migrate` puts that right.")
        elif tool.name == "send" and (sent := settings(step).get("what")) != "website" and (sent not in known_pieces or known_pieces[sent].kept not in ("work", "file")):
            out.append(f"{where}: 'what' is {sent!r}. It is \"website\", or a piece that is a file.")
        for piece in step.gives or ():
            if piece not in task.can_give:
                out.append(f"{where}: asks for {piece!r}, which {task.title!r} does not give. It gives: {', '.join(task.can_give)}.")
        if task.scope == "start" and step.after:
            out.append(f"{where}: {tool.name} begins a sermon's record, so it cannot come after another step.")
        if flow.on in contracts.types() and task.scope != "church" and task.on not in (flow.on, contracts.ANY):
            out.append(f"{where}: {tool.name} works on {contracts.one(task.on)}, and this flow is for {contracts.one(flow.on)} (on = \"{flow.on}\").")
        if flow.on == "church" and task.scope != "church":
            out.append(f"{where}: {tool.name} works on a sermon, and this flow runs for the church as a whole (on = \"church\"). "
                       "Its steps are tools whose task has the scope \"church\", and pauses.")
        if flow.on != "church" and task.scope == "church":
            out.append(f"{where}: {tool.name} works for the church as a whole, on no sermon. Put it in a flow of its own "
                       "that says on = \"church\".")
    if any(a == s.id or s.id in ancestors(flow, a) for s in flow.steps.values() for a in s.after if a in flow.steps):
        out.append("its steps go round in a loop: some step comes after itself.")
        return out
    for step in flow.steps.values():
        tool = tool_of(step)
        if tool is None or tool.contract is None:
            continue
        # What a person is asked for, and what anything but a sermon is begun with, is there
        # when it is there: a step that needs it waits.
        have = {*flow.expects, *flow.ask, *(kind.told_by if kind and flow.on != contracts.SERMON else ())}
        for earlier in ancestors(flow, step.id):
            have.update(leaves(flow.steps[earlier]))
        for piece in needs(step):
            if piece not in have and piece in known_pieces:
                ways = ", ".join(sorted({t.name for task in contracts.givers(piece) if flow.on not in contracts.types() or task.on in (flow.on, contracts.ANY) for t in tools.for_task(task.name)})) or "nothing in the kit yet"
                out.append(
                    f"step '{step.id}': {tool.name} needs the {known_pieces[piece].title.lower()} ({piece}), and no step before it gives that. "
                    f"Tools that give it: {ways}. Or list it in 'ask' if a person gives it, or in 'expects' if a sermon already has it when it joins."
                )
    return out


def cautions(flow: Flow) -> list[str]:
    """What is sound and may still not be what the church means, one line each."""
    by_github = tools.settings_for(tools.get("make-website")).get("made_by") == "github"
    both = [s.id for s in flow.steps.values() if s.tool == "send" and settings(s).get("what") == "website"] if by_github else []
    first = [f"step '{s}' sends the website, and GitHub makes and sends it too (`made_by` in config/make-website.toml is \"github\"). "
             "Take the step out, or write `made_by = \"agent\"`." for s in both]
    return first + _cautions(flow)


def _cautions(flow: Flow) -> list[str]:
    out = []
    for step in flow.steps.values():
        tool = tool_of(step)
        if tool is None or tool.contract is None:
            continue
        task, before = tool.contract, ancestors(flow, step.id)
        for other in flow.steps.values():
            if other.id == step.id or other.id in before or step.id in ancestors(flow, other.id):
                continue
            for piece in changes(other):
                if piece in task.shows and piece in needs(step):
                    out.append(f"step '{step.id}' works from the {_words([piece])}, step '{other.id}' changes it, and neither comes after the "
                               f"other. If '{step.id}' should work from what '{other.id}' leaves, write after = [\"{other.id}\"] on it.")
        if task.scope != "collection" and task.name not in POSTING or task.name == "make-the-website":  # which stays here
            continue
        pauses = [p.id for p in flow.steps.values() if p.is_pause]
        if pauses and not any(p in before or step.id in ancestors(flow, p) for p in pauses):
            out.append(f"step '{step.id}' sends work out without waiting for the pause '{pauses[0]}'. If a person should say yes "
                       f"first, write after = [\"{pauses[0]}\"] on it.")
        elif len(flow.steps) > 1 and all(_begins(flow.steps[a]) for a in before):
            out.append(f"step '{step.id}' sends work out as soon as it can, before the other steps are done. If it should wait for "
                       "them, name them in 'after'.")
    for steps in loops(flow):
        out.append(f"steps {_and([repr(s) for s in steps])} each change what another of them works from, so they would be done again and again. "
                   "`churchkit go` stops after three times, and what comes after them is not done. Take out of one task's `shows` what need not "
                   "be done again for, or have one tool do both jobs.")
    return out


def _opens(flow: Flow, step: Step, other: Step) -> bool:
    """Whether doing `step` again may open `other` again: it hands back what shows in it."""
    tool = tool_of(other)
    if tool is None or tool.contract is None or not tool.contract.single or _posts(other) or step.id == other.id or spared(flow, step, other):
        return False
    return any(p.partition(".")[0] in gives(step) or p in changes(step) for p in tool.contract.shows)


def loops(flow: Flow) -> list[list[str]]:
    """Steps that keep opening one another: each hands back what another of them shows."""
    steps = [s for s in flow.steps.values() if not s.is_pause and tool_of(s) and tool_of(s).contract]
    leads = {s.id: {o.id for o in steps if _opens(flow, s, o)} for s in steps}

    def reached(start: str) -> set[str]:
        seen, todo = set(), list(leads[start])
        while todo:
            if (here := todo.pop()) not in seen:
                seen.add(here)
                todo += leads[here]
        return seen

    reach = {s: reached(s) for s in leads}
    out: list[list[str]] = []
    for s in leads:
        round_ = [o for o in leads if o == s or o in reach[s] and s in reach[o]]
        if len(round_) > 1 and round_ not in out:
            out.append(round_)
    return out


def _begins(step: Step) -> bool:
    tool = tool_of(step)
    return bool(tool and tool.contract and tool.contract.scope == "start")


def unready(flow: Flow) -> list[str]:
    """Set-up that is still to be done before the flow can run, one line each."""
    out = []
    for step in flow.steps.values():
        tool = tool_of(step)
        if tool is None:
            continue
        for item in tools.setup_state(tool, step.settings):
            if item["done"] is False:
                out.append(f"step '{step.id}' cannot run yet ({tool.name}): {item['what'].rstrip('.')}. {item['how']}")
            elif not item["done"] and item.get("itself"):
                out.append(f"step '{step.id}' does this by itself on its first run ({tool.name}): {item['what'].rstrip('.')}. {item['how']}")
            elif not item["done"]:
                name = item["check"].partition(":")[2]
                where = item.get("provider") or tool.name
                out.append(f"step '{step.id}' is still to be confirmed ({where}): {item['what'].rstrip('.')}. "
                           f"When it is so, write `{name} = true` under [setup] in config/{where}.toml.")
    return list(dict.fromkeys(out))


# Where a sermon is in its flow -------------------------------------------------------


def ledger(flow: Flow | None, record: dict) -> dict:
    """What is noted of each step of a flow, by the step's id: the work's own notes, which may
    be written to. For a flow it has finished, the steps its history says were done."""
    if flow is None:
        return {}
    if flow.name in progress.flows(record):
        return progress.steps(record, flow.name)
    return _from_history(history.finished(record, flow.name))


def _from_history(line: dict | None) -> dict:
    """The steps of a flow that has finished, as its line of history has them."""
    if not line:
        return {}
    passed = {a["step"]: {"done": a.get("at") or line["at"], **{k: a[k] for k in ("by", "note") if a.get(k)}} for a in line.get("approved") or []}
    return {step: passed.get(step) or {"done": line["at"]} for step in line.get("steps") or []}


def names_on(record: dict) -> list[str]:
    """The flows it is on: those under way, or, when there is none, the last it finished."""
    under_way = progress.flows(record)
    if under_way:
        return under_way
    last = history.finished(record)
    return [last["flow"]] if last and last.get("flow") else []


def under_way(record: dict) -> list[Flow]:
    """The flows it is on and has not finished, of those that are in flows/."""
    found = every()
    return [found[n] for n in progress.flows(record) if n in found and not closed(found[n], record)]


# What shows in what a step made. A step that is done keeps a short digest of each piece it
# showed, under `showed`. A digest that no longer matches says what changed since. A step
# done before 0.7.0 kept none, and is never out of date.

# A step may also keep a digest of another record it read, by that record's reference: the
# order of service a sermon's details came from. The reference is sealed (`records.sealed`):
# a service's name stays on this machine.

# What was made before 0.7.0, and the words a person wrote for a place, have no such
# digests. When something changes that they may show, `old` beside them keeps the digest it
# had, so that the kit can say so (`mark_old`, `still_old`). It never makes them again.

_NOT_LOOKED_AT = ("media", "posts", "filed", "goes_out", "goes_to")  # where it was posted or moved to, on which day and where it goes, is not something to approve


def digest(record: dict, what: str, values: dict | None = None) -> str:
    """A piece as a few letters that change when it does; "" when it is not there. For a
    file kept in work/, which may be on another machine, it is what the record says of it. The
    website that was made here counts as one, for a pause where somebody looks at it."""
    if what == "about":
        return hashlib.sha256(about(record).encode("utf-8")).hexdigest()[:10] if about(record) else ""
    if what == "website":
        from . import live

        return live.made()
    from . import shown as blocks

    if blocks.is_own(what) or what.endswith("/*"):
        return blocks.digest(record, what, values or {})
    if "/" in what:
        from .services import sermon_details, sermons

        held = [sermon_details(line) for line in sermons(records.unsealed(what) or {})]
        return hashlib.sha256(json.dumps(held, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:10]
    piece, _, part = what.partition(".")
    in_work = piece in records.work_files()
    held = progress.file(record, piece) if in_work else record.get(piece)
    noted = records.source_of(record, piece) if in_work else {}
    if part:
        held = held.get(part) if isinstance(held, dict) else None
    elif piece == "wording":
        only = (values or {}).get("place")
        held = {p: [w["title"], w["words"]] for p, w in sorted(records.written_words(record).items()) if only in (None, "", p)}
    elif piece in ("sermon_bounds", "loudness", "filed"):
        held = records.get(record, piece)
    elif in_work and held and noted.get("of"):
        held = noted["of"]
    elif piece == "recording" and held:
        held = [held.get("file"), held.get("fingerprint"), held.get("duration"), held.get("loudness")]
    elif piece in ("songs", "lines") and held:  # what is made from a service shows its songs' words
        from .library import marks

        held = [held, songs_there] if (songs_there := marks(held)) else held
    elif piece == "picture" and held and held.get("file"):
        path = DATA / held["file"]
        held = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else held["file"]
    elif piece in ("sermon", "stretch") and held and records.kind_of(record) == "clip":  # what a clip shows of its sermon as it is now
        from . import clips

        held = clips.details(clips.sermon_of(record)) or held if piece == "sermon" else clips.mark(record)
    elif piece == "transcript" and held:
        words = records.read_transcript(record)
        held = records.words_fingerprint(words) if words else None
    elif in_work and held:
        held = [held.get("file"), noted.get("at")]
    if held in (None, "", [], {}):
        return ""
    return hashlib.sha256(json.dumps(held, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:10]


def _details(flow: Flow) -> list[str]:
    """What every pause is about, whatever is before it."""
    kind = contracts.types().get(flow.on)
    return list(dict.fromkeys((*(p for p in ("title", "passage", "speaker", "date") if p in kind.pieces), *kind.told_by))) if kind else []


def publishers(flow: Flow) -> list[Step]:
    """The steps that put the website out: those that send it, or, where GitHub makes it
    from what is saved, those that save."""
    def does(step: Step, task: str) -> bool:
        return bool((tool := tool_of(step)) and tool.contract and tool.contract.name == task)

    sends = [s for s in flow.steps.values() if does(s, "send-what-was-made") and settings(s).get("what") == "website"]
    return sends or [s for s in flow.steps.values() if does(s, "save-the-work")]


def _asked_later(flow: Flow, pause: Step) -> set[str]:
    """The details a pause before a cut need not be asked about again for: those that nothing
    it lets through takes, before another pause asks about them. That one may come after this
    one or stand beside it: a new detail opens it again wherever it is. It is never a pause
    before a cut itself, so two pauses do not excuse each other. None where that is not
    certain: with no such pause before what is posted or published, or with a tool of the
    church's own let through, which may show anything."""
    after = [s for s in flow.steps.values() if pause.id in ancestors(flow, s.id)]
    cuts = [s for s in flow.steps.values() if "sermon_bounds" in changes(s)]
    others = [s.id for s in flow.steps.values() if s.is_yes and s.id != pause.id and not any(s.id in ancestors(flow, c.id) for c in cuts)]
    sends = publishers(flow)
    if not any(all(q in ancestors(flow, s.id) for s in sends) for q in others):
        return set()  # its yes also lets the sermon's page out
    through = [s for s in after if not s.is_pause and not set(others) & set(ancestors(flow, s.id))]
    if not any("sermon_bounds" in changes(s) for s in through):
        return set()
    taken: set[str] = set()
    for step in through:
        tool = tool_of(step)
        if tool is None or tool.contract is None or not tool.contract.single or _posts(step) or step.tool.startswith("custom-"):
            return set()
        taken.update(p.partition(".")[0] for p in (*needs(step), *tool.contract.uses, *tool.contract.shows))
    return {p for p in _details(flow) if p not in taken}


def shown(flow: Flow | None, step: Step, record: dict) -> dict[str, str]:
    """The digests a step keeps when it is done: of the pieces that show in what it made,
    or, for a pause, of what was looked at: the details, and what the steps before it gave.
    A pause that lets only a cut through is not about the details (`_asked_later`)."""
    if step.is_pause:
        pieces = _details(flow)
        for a in ancestors(flow, step.id):
            pieces += [p for p in (*gives(flow.steps[a]), *changes(flow.steps[a])) if p not in pieces and p not in _NOT_LOOKED_AT]
        later = _asked_later(flow, step)
        site = {"website": seen} if any(_makes_the_website(flow.steps[a]) for a in ancestors(flow, step.id)) and (seen := digest(record, "website")) else {}
        put = {"about": digest(record, "about")} if about(record) else {}
        return {**{p: digest(record, p) for p in pieces if p not in later}, **site, **put}
    tool = tool_of(step)
    if tool is None or tool.contract is None or not tool.contract.single:
        return {}
    values = settings(step)
    from . import shown as blocks

    named = [b["piece"] for b in values.get("blocks") or [] if isinstance(b, dict) and isinstance(b.get("piece"), str) and b.get("of", records.kind_of(record)) == records.kind_of(record)]
    more = [*named, *(blocks.others(values) if tool.name == "make-bulletin" else ()), *(blocks.look_of(tool) if makes(step, records.kind_of(record)) else ())]
    return {p: digest(record, p, values) for p in dict.fromkeys([*tool.contract.shows, *more])}


def _makes_the_website(step: Step) -> bool:
    return bool((tool := tool_of(step)) and tool.contract and tool.contract.name == "make-the-website")


def looked_at(flow: Flow, step: Step) -> list[tuple[Step, Step]]:
    """The pauses between making the website and this step, where somebody says yes to what
    was made: each with the step that made it."""
    return [(flow.steps[p], flow.steps[m]) for p in ancestors(flow, step.id) if flow.steps[p].is_yes
            for m in ancestors(flow, p) if _makes_the_website(flow.steps[m])]


def changed(step: Step, record: dict, entry: dict) -> list[str]:
    """The pieces that are not as they were when a step was done, or a pause passed.
    Another record the step read may be on another machine; it is then not known to have
    changed."""
    values = {} if step.is_pause else settings(step)
    from . import shown as blocks

    here = lambda p: (bool(digest(record, p)) if p == "website" else blocks.known(p) if blocks.is_own(p) or p.endswith("/*")
                      else "/" not in p or records.unsealed(p))
    return [p for p, was in (entry.get("showed") or {}).items() if here(p) and digest(record, p, values) != was]


def _stays(record: dict, different: list[str]) -> bool:
    """Whether a sermon keeps its details though the order of service they came from has
    changed: it is posted with them already."""
    return all("/" in p for p in different) and bool(copies.posts(record))


def _posts(step: Step) -> bool:
    return "posts" in gives(step)


POSTING = ("post-to-a-place", "post-a-clip", "post-a-story")  # the tasks that put something out in a place


def is_posting(step: Step) -> bool:
    return bool((tool := tool_of(step)) and tool.contract and tool.contract.name in POSTING)


def _persons(step: Step, record: dict) -> bool:
    """Whether everything a step made has since been replaced by a person's own: there is
    then nothing of the step's to make again."""
    made = [p for p in gives(step) if records.has(record, p, settings(step))]
    if "wording" in made:
        made.remove("wording")
        made += [f"wording.{p}" for p in records.written_words(record)]
    return bool(made) and all(records.who_gave(record, p) == "person" for p in made)


def _changed_words(pieces: list[str], since: str) -> str:
    names = list(dict.fromkeys(contracts.types()[p.partition("/")[0]].title.lower() if "/" in p else "words of its blocks" if p == "blocks" else "settings or the look of it" if p.startswith("look:") else p.partition(".")[0] for p in pieces))
    return f"the {_and(_words([n]) for n in names)} changed since {since}"


def _and(names) -> str:
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def spared(flow: Flow, step: Step, other: Step, piece: str = "") -> bool:
    """Whether what `step` hands back leaves `other` as it is, though it shows in it. The
    cut and the levelling an approval lets through, being after it, are not a change to
    what was approved, nor to anything that was done before the approval. A step beside a
    pause, neither before it nor after it, changes what was approved only by a detail: the
    pause does not wait for its picture or its file, so the person was not shown them."""
    if other.is_pause:
        beside = step.id not in ancestors(flow, other.id)
        return other.id in ancestors(flow, step.id) or beside and piece not in _details(flow)
    return any(flow.steps[p].is_yes and other.id in ancestors(flow, p) for p in ancestors(flow, step.id))


def out_of_date(flow: Flow, record: dict) -> dict[str, list[str]]:
    """For each step done, pause passed and question put, what has changed since already:
    taken just before a step's work is written down, for `level`."""
    held = ledger(flow, record)
    return {**{s.id: changed(s, record, held.get(s.id) or {}) for s in flow.steps.values()},
            **{f"asked {p}": changed(flow.steps[p], record, question) for p, question in asked(flow, record).items()}}


def level(flow: Flow, step: Step, record: dict, before: dict[str, list[str]]) -> None:
    """Keep what a step spares level with what the step has just changed."""
    hands, notes = {*gives(step), *changes(step)}, ledger(flow, record)
    for other in flow.steps.values():
        entry = notes.get(other.id) or {}
        for showed, name in ((entry.get("showed"), other.id), (entry.get("asked_about"), f"asked {other.id}")):
            for piece in showed or {}:
                if piece.partition(".")[0] in hands and piece not in before.get(name, ()) and spared(flow, step, other, piece):
                    showed[piece] = digest(record, piece, {} if other.is_pause else settings(other))


_DETAILS = ("title", "passage", "speaker")  # what a place's words may say


def undated(flow: Flow | None, record: dict, by: Step | None = None) -> list[tuple[dict, dict, dict, Step | None]]:
    """What has no digests of what it shows, with how that is now: for `mark_old`, once
    something has changed. `by` is the step that is about to change it, if one is."""
    out = []
    for step in flow.steps.values() if flow else ():
        entry, tool = ledger(flow, record).get(step.id) or {}, tool_of(step)
        if "done" not in entry or "showed" in entry or tool is None or tool.contract is None or not tool.contract.single:
            continue
        if by is None or by.id != step.id and not spared(flow, by, step):
            out.append((entry, shown(flow, step, record), settings(step), step))
    for place in progress.words(record):
        if records.who_gave(record, f"wording.{place}") == "person":
            note = records.source_of(record, f"wording.{place}") or {"by": "person", "at": records.now(), "kit": history.kit(), "place": place}
            out.append((note, {p: digest(record, p) for p in _DETAILS}, {}, None))
    return out


def mark_old(record: dict, was: list[tuple[dict, dict, dict, Step | None]]) -> None:
    """Note on each of them what has changed under it."""
    for entry, showed, values, step in was:
        if step is None and not entry.get("old") and entry.get("by") != "person":
            continue
        different = {p: d for p, d in showed.items() if digest(record, p, values) != d}
        if not different:
            continue
        entry["old"] = {**different, **entry.get("old", {})}
        if step is None and "place" in entry:
            place = entry.pop("place")
            progress.of(record).setdefault("sources", {})[f"words.{place}"] = entry


def _old(record: dict, entry: dict, values: dict | None = None) -> list[str]:
    return [p for p, was in (entry.get("old") or {}).items() if digest(record, p, values) != was]


# Asking at a pause. What a question was put about is kept from when the pause first waits
# for a person, whoever or whatever then asks them, so that a late yes to something else is
# not taken. Only a command that is run to look at the pause (`next`, `show`, `do`), and
# prints what changed, puts it anew. `go` and `map` say what changed and leave the question
# as it was: `go` may be running on a schedule, with nobody reading what it prints.


def asked(flow: Flow, record: dict) -> dict[str, dict]:
    """The questions that were put at this flow's pauses and not yet answered: when, and what
    each was about, in the form a step keeps it."""
    return {s: {"at": e["asked"], "showed": e.get("asked_about") or {}, "offered": e.get("offered") or {}} for s, e in ledger(flow, record).items() if e.get("asked") and s in flow.steps}


def _put(flow: Flow, step: Step, record: dict) -> None:
    showed, offers, held = shown(flow, step, record), _offers(flow, step, record), asked(flow, record).get(step.id) or {}
    if held.get("showed") != showed or offers and held.get("offered") != offers:
        entry = ledger(flow, record).get(step.id) or {}
        stands = bool(entry.get("stands")) and not changed(step, record, entry)  # a no came after enough had said yes: it is still about the same thing
        records.jot(record, flow.name, step.id, waits_for="a person", asked=records.now(), asked_about=showed, offered=offers or None, **asking.afresh(flow, step, record, entry, stands, showed))


def note_waiting(flow: Flow | None, record: dict) -> None:
    """Keep what each pause that waits for its first yes is about, unless that is kept already."""
    if flow is None or not any(s.is_pause for s in flow.steps.values()) or flow.name not in progress.flows(record):
        return
    put, now = asked(flow, record), state(flow, record)
    if _through(flow, record, now):  # but for a pause added since, which is not asked
        return
    for step_id, where in now.items():
        if flow.steps[step_id].is_pause and where["state"] == "ready" and "again" not in where and step_id not in put:
            _put(flow, flow.steps[step_id], record)


def note_all_waiting(record: dict) -> None:
    """The same, for every flow it is on."""
    for flow in under_way(record):
        note_waiting(flow, record)


def put_question(flow: Flow, step: Step, record: dict) -> list[str]:
    """Put a pause's question as things are now. Returns what is to be said with it, which
    the caller prints: a yes from here on is to what these lines tell of."""
    said = at_the_question(flow, step, record)
    _put(flow, step, record)
    return said


def since_asked(flow: Flow, step: Step, record: dict) -> list[str]:
    """What has changed since the question was put; or, when it has not been put again,
    since the yes that no longer counts."""
    if step.id in asked(flow, record):
        return since_put(flow, step, record)
    return changed(step, record, ledger(flow, record).get(step.id) or {})


def since_put(flow: Flow, step: Step, record: dict) -> list[str]:
    """What has changed since a question that is out was put. That the sermon has another of the cards
    the question offered to choose from is the answer to it, and no change."""
    question = asked(flow, record).get(step.id) or {}
    different = changed(step, record, question)
    if "picture" in different and _was_offered(record, question):
        different.remove("picture")
    return different


def _was_offered(record: dict, question: dict) -> bool:
    """Whether the card a sermon has is, to the last byte, one that the question offered to choose from."""
    return bool(question.get("offered")) and _card_mark(record) in question["offered"].values()


def _card_mark(record: dict) -> str:
    file = (record.get("picture") or {}).get("file")
    return hashlib.sha256((DATA / file).read_bytes()).hexdigest() if file and (DATA / file).is_file() else ""


def _offers(flow: Flow, step: Step, record: dict) -> dict[str, str]:
    """The cards a pause has to choose from as things are now, each by the mark it was handed in with. {} when there
    is no choice, when another machine made them, or when the sermon has a card that is none of them."""
    from .design import collection

    if not any((tool := tool_of(flow.steps[a])) and tool.item == "card" for a in ancestors(flow, step.id)):
        return {}
    marks = collection.marks(record)
    return marks if len(marks) > 1 and _card_mark(record) in marks.values() else {}


def asked_again(flow: Flow, step: Step, record: dict) -> str:
    """Why a pause that waits for a person is asked again, or must be asked afresh. "" when
    it is asked for the first time and nothing has changed since."""
    question, out = asked(flow, record).get(step.id), []
    if again := state(flow, record)[step.id].get("again"):
        out.append(f"It was passed before, and {again}. What has not gone out waits." if (ledger(flow, record).get(step.id) or {}).get("stands") and "said no" in again
                   else f"It was passed before, and {again}. That yes does not count: ask again.")
    if question and (different := since_put(flow, step, record)):
        out.append(f"The {names(different)} changed since the question was put, so it must be asked afresh, about what is there now. "
                   "A yes to the old one does not count.")
    elif question and (offers := _offers(flow, step, record)) and question["offered"] != offers:
        out.append("The cards to choose from are not the ones the question was put with" + ("" if question["offered"] else ", as far as is known") + ", so it must be asked afresh, with the cards that are there now.")
    return " ".join(out)


def at_the_question(flow: Flow, step: Step, record: dict) -> list[str]:
    """What to say when a pause's question is put: why it is asked again, what the steps
    before it said a person should know, which words are at the two ends of a cut, what is wrong
    with how the recording sounds, and what may still show how the sermon was. The last is
    theirs to decide, and does not stop anything."""
    from . import edges, sound

    return [*([line] if (line := asked_again(flow, step, record)) else []),
            *(f"{'to know as you look' if step.by_agent else 'tell them as you ask'}: {line}" for line in (*edges.to_tell(flow, step, record), *sound.to_tell(flow, step, record), *told(flow, step.id, record), *days.to_tell(flow, step, record), *_of_a_clip(record), *still_old(flow, record)))]


def _of_a_clip(record: dict) -> list[str]:
    from . import clips

    return clips.to_tell(record) if clips.is_clip(record) else []


def names(pieces: list[str]) -> str:
    """Pieces that changed, in a sentence: "the title and picture"."""
    return _changed_words(pieces, "").removeprefix("the ").removesuffix(" changed since ")


def still_old(flow: Flow, record: dict) -> list[str]:
    """What still shows how a sermon was before something changed, and is not made again by
    itself: a place it is posted to, a piece a person gave, and everything on a sermon that
    has finished its flow."""
    out, over = [], closed(flow, record)
    held = ledger(flow, record)
    since = _since_finished(flow, record) if over else {}
    kept = _kept(flow, record) if over else {}
    past, taken = day_is_over(flow, record), bool(shows_the_old(flow, record))
    for step in order(flow):
        entry = held.get(step.id) or {}
        if step.is_pause or "done" not in entry or "again" in entry:
            continue
        different = (_old_since(step, record, since) or _others(step, record, kept.get(step.id) or {})) if over else changed(step, record, entry) or _old(record, entry, settings(step))
        if not different:
            continue
        said = _changed_words(different, "it was " + ("posted" if _posts(step) else "made"))
        name = f"{records.ref(record)} {step.id}"
        if _posts(step):
            place = (settings(step).get("place") or step.id)
            out.append(f"{place} still has it as it was: {said}. Nothing is posted twice, so if it has not been put right there yet, "
                       "change it there by hand.")
        elif _persons(step, record):
            if gives(step) == ("wording",):
                continue  # said below, place by place
            made = _and(_words([p]) for p in gives(step) if records.has(record, p, settings(step)))
            out.append(f"the {made} a person gave is kept as it is, though {said.replace('it was made', 'then')}. If it shows the old one, give a new one.")
        elif taken:
            out.append(f"{step.id} is as it was: {said}. `churchkit go` makes it again, and the yes is asked for again.")
        elif past:
            out.append(f"{step.id} is as it was: {said}. The day is over, so nothing is made again by itself. To make it again: churchkit do {name} --again")
        elif over:
            out.append(f"{step.id} is as it was: {said}. This one has finished its flow, so nothing is done again by itself. "
                       f"To make it again: churchkit do {name} --again")
        elif entry.get("old"):
            out.append(f"{step.id} was done before ChurchKit 0.7.0, and {said.replace('it was made', 'then')}. It may show the old one, and is "
                       f"not made again by itself. To make it again: churchkit do {name} --again")
        elif _stays(record, different):
            out.append(f"{step.id} is as it was: {said}. This one is posted already, so nothing is changed by itself. "
                       f"To take the new details: churchkit do {name} --again")
    for place in progress.words(record):
        different = _old(record, records.source_of(record, f"wording.{place}"))
        if different and records.who_gave(record, f"wording.{place}") == "person":
            out.append(f"the words for {place} are a person's, and {_changed_words(different, 'they were given')}. If they show the old one, "
                       f"give new ones: churchkit set {records.ref(record)} wording '{{\"{place}\": {{\"title\": \"...\", \"words\": \"...\"}}}}' "
                       f"(or have them written again. Ask first, and when they have said yes: churchkit unset {records.ref(record)} wording.{place} --replace)")
    return out


def _since_finished(flow: Flow, record: dict) -> dict[str, int]:
    """What the history says was changed after it finished this flow, by piece: which line said
    so last. One that is again what it was then is left out."""
    lines = record.get("history") or []
    done = history.finished(record, flow.name)
    if done is None:
        return {}
    found: dict[str, int] = {}
    was: dict[str, object] = {}
    for n in range(lines.index(done) + 1, len(lines)):
        if lines[n].get("what") in ("changed", "repaired"):
            for part in lines[n].get("parts") or ():
                piece = part.partition(".")[0]
                was.setdefault(piece, (lines[n].get("was") or {}).get(part) if part == piece else None)
                found[piece] = found[part] = n
    return {part: n for part, n in found.items() if was.get(part.partition(".")[0]) is None or record.get(part.partition(".")[0]) != was[part.partition(".")[0]]
            or part in records.work_files()}


def _kept(flow: Flow, record: dict) -> dict:
    """The steps of a flow that it finished as this machine kept them; {} when it did not."""
    line, path = history.finished(record, flow.name), records.work_folder(record) / LAST
    kept = json.loads(path.read_text(encoding="utf-8")) if line and path.exists() else {}
    if not line or kept.get("ended") != {"flow": flow.name, "at": line["at"]}:
        return {}
    return (kept.get("flows") or {}).get(flow.name) or {}


def _others(step: Step, record: dict, entry: dict) -> list[str]:
    """The other records a step read (an order of service) that have changed since."""
    return [p for p in changed(step, record, {"showed": {k: v for k, v in (entry.get("showed") or {}).items() if "/" in k}})]


def _old_since(step: Step, record: dict, since: dict) -> list[str]:
    """The pieces that show in what a step made and were changed after it was made."""
    tool = tool_of(step)
    if tool is None or tool.contract is None or not since:
        return []
    place = settings(step).get("place")
    made = max((since.get(f"posts.{place}" if p == "posts" and place else p, -1) for p in (*gives(step), *changes(step))), default=-1)
    return [p for p in tool.contract.shows if "." not in p and since.get(p, -1) > made]


LEFT = ("left as it is, because what it works from kept changing while it was done. It is done again when something else changes. "
        "`churchkit check` says which steps keep changing it")


def _begun_whole(step: Step, record: dict) -> bool:
    """Whether a step that begins records has nothing left to give this one. It is never handed in again for a record that
    is there, so where all that it is sure to give is there, by its own hand or a person's, nothing waits for it."""
    tool = tool_of(step)
    return bool(tool and tool.contract and tool.contract.scope == "start") and all(records.has(record, p, settings(step)) for p in sure(step))


def state(flow: Flow, record: dict) -> dict[str, dict]:
    """For each step, where this sermon stands: {"state": "done" | "skipped" | "ready" |
    "waiting" | "blocked", "why": words}.

    A step is skipped when the sermon already has what it is for, unless an earlier step
    of the flow gives the same piece (then this one is there to better it). A step that
    only fetches or makes a working file is skipped when nothing after it still needs
    doing: there is no call to download a recording for a sermon that has its transcript.

    A sermon that has finished its flow stays finished (see `close`). A step added to the
    flow afterwards is not its to do, so changing a church's job never reaches back into
    the sermons already through it. Only a step someone asks to be done again is open.

    Until then, a step is open again when a piece that shows in what it made has changed
    (`shows` in its task's contract), and a pause is asked again when anything that was
    looked at has. Three things are never made again by themselves: what is posted, a piece
    a person gave, and what was made before the kit kept digests (`still_old` says what
    is left as it was). What comes after a step that is open again waits for it, so nothing
    goes out half old.

    A step that puts something out waits for its day (kit.days), with "to come" or "over" under `day`.
    A step whose tool said "not yet" is ready, with that reason under `not_yet`. A pause that
    was passed and is to be passed again says why under `again`."""
    done = ledger(flow, record)
    over = closed(flow, record)
    stays = over or day_is_over(flow, record)
    out: dict[str, dict] = {}
    remade: dict[str, tuple[str, ...]] = {}  # the steps and pauses open again, with the pieces each will hand back
    held_by: set[str] = set()  # those of them that something waits for
    away = records.elsewhere(record)
    for step in order(flow):
        entry = done.get(step.id, {})
        again = "again" in entry and not _begun_whole(step, record)  # asked to be done again, and not yet done
        why_again = "asked to be done again" if again else ""
        if not stays and "done" in entry and not again:
            before = ancestors(flow, step.id)
            if step.is_pause:
                redo = [a for a in before if a in remade]
                if redo:
                    remade[step.id] = ()
                    held_by.update(redo)
                    out[step.id] = {"state": "waiting", "why": f"after {', '.join(redo)}, being done again, so it needs passing again"}
                    continue
            elif not _posts(step):
                if (different := changed(step, record, entry)) and not _persons(step, record) and not _stays(record, different):
                    again, why_again = True, _changed_words(different, "this was done")
                elif anew := _sent_before(flow, step, record, done):
                    again, why_again = True, f"'{anew}' was done again since this was sent"
                elif "showed" in entry and not _persons(step, record):
                    # What it is made from is itself being made again.
                    shows = {p.partition(".")[0]: "." in p for p in entry["showed"]}
                    redo = [a for a in before if any(p in shows and (not shows[p] or p in gives(flow.steps[a])) for p in remade.get(a, ()))]
                    if redo:
                        remade[step.id] = (*gives(step), *changes(step))
                        held_by.update(redo)
                        out[step.id] = {"state": "waiting", "why": f"after {', '.join(redo)}, being done again"}
                        continue
        if again:
            remade[step.id] = (*gives(step), *changes(step))
        if over and not again and "done" not in entry:
            out[step.id] = {"state": "skipped", "why": f"{_it(flow)} had finished this flow without it", "without": True}
            continue
        if "done" in entry and not again:
            if step.is_pause and not stays:
                later = [a for a in ancestors(flow, step.id) if done.get(a, {}).get("done", "") > entry["done"]]
                different = changed(step, record, entry)
                if different or later:
                    remade[step.id] = ()
                    why = (_changed_words(different, "this was passed") if different else f"'{later[0]}' was done again since this was passed")
                    out[step.id] = {"state": "ready", "why": f"{why}, so it needs passing again", "again": why.removesuffix(" this was passed")}
                    continue
            out[step.id] = {"state": "done", "why": ""}
            continue
        tool = tool_of(step)
        # What a clip's step made is on another machine. It is not made anew for that, which would want another yes: `--again` does it.
        if flow.on == "clip" and "again" not in entry and not step.is_pause and tool and tool.contract and (theirs := [p for p in gives(step) if p in away]):
            made = f"{', '.join(away[p] for p in theirs)}, {records.AWAY}. To make it anew here, which asks for its yes again: churchkit do {records.ref(record)} {step.id} --again"
            out[step.id] = {"state": "blocked", "why": f"{why_again}. It needs {made}"} if again else {"state": "skipped", "why": f"a clip already has what this gives: {made}"}
            continue
        if not again and not step.is_pause and (settled := days.settled(flow, step, record)) and not copies.posted(record, days.place_of(step)):
            out[step.id] = {"state": "skipped", **settled}
            continue
        waiting_on = [a for a in step.after if out.get(a, {}).get("state") not in ("done", "skipped")]
        if step.is_pause:
            out[step.id] = ({"state": "waiting", "why": f"after {', '.join(waiting_on)}"} if waiting_on
                            else {"state": "ready", "why": f"{entry['again']}, so it needs passing again", "again": entry["again"]} if again
                            else {"state": "ready", "why": step.pause})
            continue
        if tool is None or tool.contract is None:
            out[step.id] = {"state": "blocked", "why": f"the tool {step.tool!r} cannot be used"}
            continue
        task, values = tool.contract, settings(step)
        wanted = sure(step)
        # A step that gives what an earlier step of this flow also gives is there to
        # better it (a slide after a grabbed frame), so having the piece does not skip it.
        # What is posted somewhere is never bettered by another post.
        betters = not _posts(step) and any(p in gives(flow.steps[a]) for a in ancestors(flow, step.id) for p in wanted)
        if (task.single and wanted and not betters and not again
                and all(records.has(record, p, values) for p in wanted)):
            out[step.id] = {"state": "skipped", "why": f"{_it(flow)} already has what this gives"}
            continue
        if (task.single and gives(step) and not changes(step) and not _posts(step) and not again and _persons(step, record)
                and all(records.has(record, p, values) for p in gives(step))):
            out[step.id] = {"state": "skipped", "why": "a person has given all that this gives"}
            continue
        if task.scope == "start":
            out[step.id] = {"state": "done", "why": f"{_it(flow)}'s record exists"}
            continue
        if waiting_on:
            out[step.id] = {"state": "waiting", "why": f"after {', '.join(waiting_on)}"}
            continue
        # Nothing is done on from what is open again, however far back that is: an approval
        # asked again holds a post that comes after another post. A step that only makes a
        # working file holds what works from the file.
        before = ancestors(flow, step.id)
        after_it = [s.id for s in flow.steps.values() if step.id in ancestors(flow, s.id)]
        works_from = {*needs(step), *task.uses}
        if redo := [a for a, pieces in remade.items() if a != step.id and a not in after_it
                    and (works_from & set(pieces) or a in before and not _only_a_file(flow.steps[a]))]:
            held_by.update(redo)
            out[step.id] = {"state": "waiting", "why": f"after {', '.join(redo)}, being done again"}
            continue
        missing = [p for p in needs(step) if not records.has(record, p, values)]
        unset = tools.lacking(tool, step.settings)
        if missing and all(p in away for p in missing):
            names = ", ".join(away[p] for p in missing)
            out[step.id] = {"state": "blocked", "why": f"needs {names}, {records.AWAY}"}
        elif missing:
            names = ", ".join("somewhere to play it" if p == "media" else f"the {contracts.pieces()[p].title.lower()}" for p in missing)
            out[step.id] = {"state": "blocked", "why": f"needs {names}, which {_it(flow)} does not have"}
        elif unset:
            out[step.id] = {"state": "blocked", "why": f"{tool.name} is not set up. {unset[0]}"}
        elif old := stale_copy(flow, record):
            out[step.id] = {"state": "blocked", "why": old}
        elif day := days.holds(step, record, flow=flow):
            out[step.id] = {"state": "waiting", **day}
        else:
            out[step.id] = {"state": "ready", "why": why_again}
            if later := entry.get("not_yet"):
                out[step.id]["not_yet"] = later
            if "left" in entry and entry["left"] == shown(flow, step, record):
                out[step.id]["left"] = True
    if flow.on == "clip" and not over and any(w["state"] in ("ready", "waiting") for w in out.values()):
        from . import clips

        if why := clips.stopped(record):  # its sermon was taken down: nothing more is done with it, and nobody is asked
            for step_id, where in out.items():
                if where["state"] in ("ready", "waiting"):
                    out[step_id] = {"state": "blocked", "why": why}
    if agreed.begun():  # a flow or a setting that was changed without a word stops what hangs on it
        for step_id, where in out.items():
            if where["state"] == "ready" and (why := agreed.stops(flow, flow.steps[step_id])) or where["state"] in ("ready", "blocked") and (why := goes_out_unasked(flow, flow.steps[step_id], record)):
                out[step_id] = {"state": "blocked", "why": why}
    # A step that gives only working files (a recording, subtitles) is a means to the
    # steps after it. When those are all done or skipped, it has nothing left to do.
    for step in reversed(order(flow)):
        if out[step.id]["state"] in ("done", "skipped") or step.is_pause or "again" in done.get(step.id, {}):
            continue
        tool = tool_of(step)
        asked = gives(step)
        if tool is None or tool.contract is None or not tool.contract.single or not asked:
            continue
        if not _only_a_file(step):
            continue
        if step.id in held_by:
            continue
        after_it = [s.id for s in flow.steps.values() if step.id in s.after]
        if after_it and all(out[s]["state"] in ("done", "skipped") for s in after_it):
            out[step.id] = {"state": "skipped", "why": "nothing after it still needs doing"}
    return out


def goes_out_unasked(flow: Flow | None, step: Step, record: dict) -> str:
    """Why a step does not put it out: it was left without its answer, and no pause stands before this step. "" when it may."""
    if not is_posting(step) or flow is not None and any(flow.steps[a].is_pause for a in ancestors(flow, step.id)):
        return ""
    if why := left_unanswered(record):
        return f"{why}. Put it on a flow that asks for it, or have it settled by {to_settle(record)}"
    return days.sermon_first(flow, record) or _waits_beside(flow, step, record)


def to_settle(record: dict) -> str:
    """Who may let something out that was left without its answer, that they are to be asked first, and how their word is written down."""
    return f"{agreed.whom_for('settle')}. Ask them first, and then: churchkit set {records.ref(record)} public true --by WHO --way WAY --words \"what they said\""


_beside: set[str] = set()  # the flows that are being asked just now, so that two that ask each other come to an end


def _waits_beside(flow: Flow | None, step: Step, record: dict) -> str:
    """Why a step with no pause before it does not put something out in a place: another flow it is on puts it out there
    too, and waits for an answer first. A flow that asks nobody is no way round one that does. "" when none waits, and
    always in a church that has nobody written down."""
    from . import asking

    if not agreed.begun():
        return ""
    if gone := unread(record):
        return f"flows/{gone[0]}.toml is not there or cannot be read, so whether it waits for an answer is not known"
    for other in under_way(record):
        if flow is not None and other.name == flow.name or other.name in _beside:
            continue
        if stopped := agreed.stops(other, None):
            return stopped
        asks = [a for s in other.steps.values() if is_posting(s) and days.place_of(s) == days.place_of(step) for a in ancestors(other, s.id)
                if other.steps[a].is_pause and asking.look(other, other.steps[a], record)]
        if not asks:
            continue
        asked_by = {flow.name} - _beside if flow is not None else set()
        _beside.update(asked_by)
        try:
            now = state(other, record)
        finally:
            _beside.difference_update(asked_by)
        if waits := next((a for a in asks if now[a]["state"] not in ("done", "skipped")), ""):
            return f"it waits for the answer at '{waits}' on the flow {other.name}: churchkit next {records.ref(record)}"
    return ""


def _holds_back(flow: Flow) -> list[str]:
    """The pauses that come before every step that publishes. One that comes after ("look at
    the page") is not among them. In a flow that publishes nothing itself, every pause is."""
    sends = [s.id for s in publishers(flow)]
    return [s.id for s in flow.steps.values() if s.is_pause and all(s.id in ancestors(flow, send) for send in sends)]


def unapproved(record: dict) -> str:
    """The pause that keeps this sermon off the website: not passed yet, or to be passed
    again, in a flow it is on. "" when there is none."""
    for flow in under_way(record):
        pauses = _holds_back(flow)
        if not pauses:
            continue
        now = state(flow, record)
        if _through(flow, record, now):
            continue
        if waits := next((s for s in now if s in pauses and now[s]["state"] not in ("done", "skipped")), ""):
            return waits
    return ""


def unread(record: dict) -> list[str]:
    """The flows it is on that are not in flows/, or whose file cannot be read as a flow: what
    they ask for is not known."""
    names = progress.flows(record)
    found = every() if names else {}
    return [n for n in names if n not in found or found[n].problems]


def kept_back(record: dict) -> str:
    """Why a sermon that is not on the website may not be shown yet, nor anything go out that points to it; "" when it may.
    The one place that says so: its page (`records.settle_public`) and its clips (`days.sermon_first`) both ask here."""
    if gone := unread(record):
        return f"it is on the flow {gone[0]}, which cannot be read, so whether it has had its yes is not known (churchkit flows)"
    if records.left_waiting(record) and not said_yes(record) or left_unanswered(record):
        return "it was taken off a flow before it had its yes there"
    if pause := unapproved(record):
        return f"it waits at '{pause}'"
    return waits_for_a_word(record)


def said_yes(record: dict) -> bool:
    """Whether somebody has said yes to it at every pause that holds it back: in a flow it is
    on, or in the last it finished since it was taken off one."""
    if under := under_way(record):
        return any(_holds_back(flow) for flow in under) and not unapproved(record)
    line = history.finished(record)
    return bool(line and line.get("approved") and line["at"] >= history.source(record, "public").get("at", ""))


def approval_withdrawn(record: dict, pause: str) -> bool:
    """Whether that pause was passed, and what was approved has changed since, for a sermon
    that is on the website by that yes alone. One that was on it before (it has finished a
    flow, or was opened again: `page_stays`) stays, so that links to it go on working."""
    if history.finished(record) or progress.of(record).get("page_stays"):
        return False
    return any("done" in (ledger(flow, record).get(pause) or {}) for flow in under_way(record))


def keep_page(record: dict) -> None:
    """Before a sermon is opened again: if it is on the website to be read, its page stays."""
    if records.is_sermon(record) and progress.flows(record) and records.to_read_only(record):
        progress.of(record)["page_stays"] = True


def to_ask(flow: Flow, record: dict) -> list[dict]:
    """What a person still has to give: the missing pieces the flow asks for (`ask`), and
    any piece a step still to do needs that no step left can give. Each is {"piece",
    "waits": the steps that need it, "later": a step that can fill it if nobody does, "by":
    the step a person hands it over at}."""
    if closed(flow, record) or flow.on not in contracts.types():
        return []
    now = state(flow, record)
    left = [flow.steps[s] for s, w in now.items() if w["state"] not in ("done", "skipped") and not flow.steps[s].is_pause]
    away = records.elsewhere(record)  # there, on another machine: `churchkit next` says so by the step
    lacks = lambda s, p: p != "media" and p not in away and not records.has(record, p, settings(s))
    needed = [p for s in left for p in needs(s) if lacks(s, p)]
    out = []
    for piece in dict.fromkeys((*(p for p in flow.ask if p not in away and not records.has(record, p)), *needed)):
        if piece not in contracts.types()[flow.on].pieces:
            continue
        by = next((s.id for s in left if doer(s) == "person" and piece in gives(s)), "")
        later = next((s.id for s in left if doer(s) != "person" and piece in gives(s) and _fills(s, piece)), "")
        if later and piece not in flow.ask:
            continue
        out.append({"piece": piece, "waits": [s.id for s in left if piece in needs(s) and lacks(s, piece)], "later": later, "by": by})
    return out


def _fills(step: Step, piece: str) -> bool:
    """Whether a step that may give a piece is set to: `title_when_missing` and the like."""
    return settings(step).get(f"{piece}_when_missing") not in ("leave", "ask")


def the(piece: str) -> str:
    """A piece in a sentence: "the title", "where the sermon is"."""
    said = _words([piece])
    return said if said.startswith("where ") else f"the {said}"


def ask_line(flow: Flow, record: dict) -> str:
    """What a person still has to give, as one line that can be sent to them as it is."""
    wanted = to_ask(flow, record)
    if not wanted:
        return ""
    # A step that insists on a piece, or comes before the one that could fill it, waits for the person.
    held = lambda w: any(w["piece"] in flow.steps[s].needs or w["later"] not in ancestors(flow, s) for s in w["waits"])
    names = [the(w["piece"]) + (" (if there is one; if not, it is filled in later)" if w["later"] and not held(w) else "") for w in wanted]
    day = record.get("date")
    what = "the sermon" if flow.on == contracts.SERMON else str(record.get("name") or record.get("title") or _it(flow))
    title = f" \"{record['title']}\"" if flow.on == contracts.SERMON and record.get("title") else ""
    if day:
        on = date.fromisoformat(day)
        when = f" on {on:%A} {on.day} {on:%B}"
    else:
        when = ""
    return f"For {what}{title}{when}, please send {_and(names)}."


def _it(flow: Flow) -> str:
    """What a flow works on, in a sentence: "the sermon", "the order of service"."""
    kind = contracts.types().get(flow.on)
    return f"the {kind.title.lower()}" if kind else "this run"


def stale_copy(flow: Flow, record: dict) -> str:
    """Why a copy of what an outside system holds cannot be worked from as it is: it was
    fetched before today, and may have been changed there since. Empty when it can."""
    source = record.get("from")
    if not source or not source.get("fetched"):
        return ""
    from .settings import settings as church

    zone = ZoneInfo(church()["church"]["timezone"])
    if datetime.fromisoformat(source["fetched"]).astimezone(zone).date() >= datetime.now(zone).date():
        return ""
    tool = tools.every().get(source.get("tool", ""))
    given = "".join(f" --{p} {json.dumps(str(record[p]), ensure_ascii=False)}" for p in contracts.types()[flow.on].told_by
                    if tool and p in tool.takes and record.get(p))
    return (f"this is a copy from {source['at']}, fetched {source['fetched'][:10]}. Fetch it again first, in case it changed there: "
            f"churchkit start {flow.name}{given}")


def _only_a_file(step: Step) -> bool:
    """Whether all a step gives is a working file, a means to the steps after it."""
    known = contracts.pieces()
    return bool(gives(step)) and not changes(step) and all(known[p].kept == "work" for p in gives(step))


def finished(flow: Flow, record: dict) -> bool:
    return _through(flow, record, state(flow, record))


def _through(flow: Flow, record: dict, now: dict[str, dict]) -> bool:
    """Whether nothing is left to do. A pause nobody was ever asked at, with a step after it
    done already, was added to the flow since: it is not this one's to pass, once everything
    else is done. One whose question has been put waits for its answer."""
    if flow.problems:  # a file that cannot be read has no steps, and nothing left to do in it is not everything done
        return False
    if agreed.stops(flow, None):  # nor is it by a flow that lost a step without anybody's word
        return False
    held = ledger(flow, record)
    since = lambda s: (flow.steps[s].is_pause and not held.get(s)
                       and any("done" in (held.get(o) or {}) and s in ancestors(flow, o) for o in flow.steps))
    return all(w["state"] in ("done", "skipped") or since(s) for s, w in now.items())


def reopen(flow: Flow, record: dict, piece: str) -> list[str]:
    """After a piece is taken off a sermon, open again the step that gave it, and each
    step after it that made a file from it (the video made from a picture taken off), so
    the next run makes them afresh. What was written from it (a summary from a
    transcript) is left as it is, and a step that posts is never opened again: what is up
    stays up, and is never posted twice. A pause passed before is asked again by itself,
    since a step before it is done again. Returns the steps opened; the caller saves."""
    open_again(flow, record)
    held, kept = ledger(flow, record), contracts.pieces()
    opened: list[str] = []
    for step in order(flow):
        entry = held.get(step.id) or {}
        tool = tool_of(step)
        if step.is_pause or "done" not in entry or tool is None or tool.contract is None or not tool.contract.single:
            continue
        made = gives(step)
        if "posts" in made:
            continue
        made_it = piece in made or piece in tool.contract.changes
        files_from_it = (bool(made) and all(kept[p].kept in ("work", "file") for p in made if p in kept)
                         and piece in (*tool.contract.needs, *tool.contract.uses)
                         and any(a in opened for a in ancestors(flow, step.id)))
        if made_it or files_from_it:
            held[step.id] = {"again": records.now()}
            opened.append(step.id)
    if opened:  # there is work to do on it, so it has not finished this time
        _forget_finished(flow, record)
    else:
        close(flow, record)
    return opened


def cut_again(flow: Flow, record: dict, step: Step, why: str) -> list[str]:
    """Open a cut that is done again, behind the pauses before it that were about what has
    changed: their yes no longer counts, and the cut waits for the new one. What is made
    from the recording after it (its level, the subtitles, the video) is opened with it, and
    so is the saving of the data, whether or not the sermon had finished its flow: they are
    all still of the cut before. Nothing that posts is opened. Each keeps the note of when it
    was done, for `cut_stays`. Returns the pauses. The caller saves."""
    open_again(flow, record)
    held = ledger(flow, record)
    pauses = [a for a in ancestors(flow, step.id) if flow.steps[a].is_pause and "done" in held.get(a, {})]
    pauses = [a for a in pauses if any(p in shown(flow, flow.steps[a], record) for p in changes(step))] or pauses
    for pause in pauses:
        held[pause]["again"] = why
    held[step.id] = {**held.get(step.id, {}), "again": records.now()}
    kept, cut = contracts.pieces(), {*gives(step), *changes(step)}
    for other in flow.steps.values():
        if step.id not in ancestors(flow, other.id) or "done" not in held.get(other.id, {}) or other.is_pause or _posts(other):
            continue
        task, made = tool_of(other).contract if tool_of(other) else None, (*gives(other), *changes(other))
        if task is None or _persons(other, record):
            continue
        makes_a_file = any(p in kept and kept[p].kept == "work" for p in made) and cut & {*needs(other), *task.uses}
        if makes_a_file or task.name in ("save-the-work", "send-what-was-made"):
            held[other.id]["again"] = records.now()
    return pauses


def moving(flow: Flow | None, record: dict) -> bool:
    """Whether a cut that was made is open to be made again, with a new start and stop."""
    return bool(flow and records.has(record, "sermon_bounds") and any(
        "sermon_bounds" in changes(s) and {"done", "again"} <= {*(ledger(flow, record).get(s.id) or {})} for s in flow.steps.values()))


def cut_stays(flow: Flow, record: dict) -> None:
    """Take back `cut_again`: what it opened is done, as it was. The caller saves."""
    records.take_off(record, "sermon_bounds")
    for entry in ledger(flow, record).values():
        if "done" in entry:
            entry.pop("again", None)
    close(flow, record)


# Finishing a flow. Its steps then leave the work, and the record's history has a line with
# what a later question needs: who approved and when, which steps were done, and what the
# recording was, so that the same one is never taken in twice. When no flow is left, the
# work's file goes. The machine that has the working files keeps the whole of the work beside
# them (LAST), so that it can take the sermon up again with its files.

LAST = "work.json"


def closed(flow: Flow | str, record: dict) -> bool:
    """Whether it has finished this flow."""
    name = flow if isinstance(flow, str) else flow.name
    work = progress.of(record)
    return name in (work.get("finished") or {}) or name not in progress.flows(record) and history.finished(record, name) is not None


def close(flow: Flow, record: dict) -> bool:
    """Note that it has finished this flow, once nothing of it is left to do. Returns True
    when it was noted now; the caller saves the record."""
    if flow.name not in progress.flows(record) or not finished(flow, record):
        return False
    if records.is_run(record):
        if closed(flow, record):
            return False
        progress.of(record).setdefault("finished", {})[flow.name] = records.now()
        return True
    if closed(flow, record):  # it had finished before, and was opened for one thing: the history has what changed
        if any("again" in e for e in ledger(flow, record).values()):
            return False
        line = history.finished(record, flow.name)
        left = {p: w for p, w in progress.words(record).items() if copies.posted(record, p) is None}
        other = (progress.file(record, "recording") or {}).get("fingerprint", "") != (line.get("recording") or {}).get("fingerprint", "")
        if progress.flows(record) == [flow.name] and (left and left != line.get("unsent") or other):
            end(flow.name, record)  # words that nobody has posted, or another recording: neither is lost with the work
        else:
            _let_go(flow.name, record, line["at"])
        return False
    end(flow.name, record)
    return True


def end(name: str, record: dict, at: str = "", keep: bool = True, **more) -> dict:
    """Write the line of history that says it finished a flow, and let its steps go."""
    work, held, flow = progress.of(record), progress.steps(record, name), every().get(name)
    last = progress.flows(record) == [name]
    pauses = {s: e for s, e in held.items() if "done" in e and "tool" not in e}
    about = {}
    if last:
        recording = (work.get("files") or {}).get("recording") or {}
        about = {"recording": {**{k: recording[k] for k in ("original", "fingerprint", "duration", "loudness") if recording.get(k) is not None},
                               **({"filed": work["filed"]["at"]} if work.get("filed") else {})},
                 "unsent": work.get("words")}
    line = history.add(record, "finished", at=at, flow=name,
                       approved=[{"step": s, **{k: v for k, v in (("by", e.get("by")), ("at", e["done"]), ("note", e.get("note")), *((k, e.get(k)) for k in asking.KEPT)) if v}} for s, e in pauses.items()],
                       steps=[s for s, e in held.items() if "done" in e],
                       showed={s: e["showed"] for s, e in held.items() if e.get("showed") and flow and s in flow.steps and not flow.steps[s].is_pause} if flow and made(flow) else None, **{**about, **more})
    _let_go(name, record, line["at"] if keep else "")
    return line


def _let_go(name: str, record: dict, at: str = "") -> None:
    work, folder = progress.of(record), records.work_folder(record)
    if at and folder.is_dir():
        records.write_json(folder / LAST, {**work, "ended": {"flow": name, "at": at}})
    work["flows"].pop(name)
    (work.get("finished") or {}).pop(name, None)
    if not work.get("finished"):
        work.pop("finished", None)
    if not work["flows"]:
        copies.settle_clock(record)
        work.clear()


def open_again(flow: Flow, record: dict) -> bool:
    """Take a flow that it has finished up again, to do some step of it over: with the files
    and notes this machine kept, or with what the history says. It still counts as having
    finished it. Returns False when the flow is under way already, or was never finished."""
    line = history.finished(record, flow.name)
    if flow.name in progress.flows(record) or line is None:
        return False
    work = progress.of(record)
    if _kept(flow, record):
        kept = json.loads((records.work_folder(record) / LAST).read_text(encoding="utf-8"))
        for key in ("files", "sources"):
            if kept.get(key):
                work[key] = {**kept[key], **(work.get(key) or {})}
        if kept.get("filed"):
            work["filed"] = kept["filed"]
        steps = (kept.get("flows") or {}).get(flow.name) or {}
    else:  # nothing is known of what showed but how it is now, and what the history says has changed since
        steps, since = _from_history(line), _since_finished(flow, record)
        for step, entry in steps.items():
            if step in flow.steps and (seen := shown(flow, flow.steps[step], record)):
                entry["showed"] = {p: "changed" if p in since else d for p, d in seen.items()} | (line.get("showed") or {}).get(step, {})
    if unsent := {p: w for p, w in (line.get("unsent") or {}).items() if copies.posted(record, p) is None}:
        work["words"] = {**unsent, **(work.get("words") or {})}
    work.setdefault("flows", {})[flow.name] = steps
    work.setdefault("finished", {})[flow.name] = line["at"]
    return True


def _forget_finished(flow: Flow, record: dict) -> None:
    work = progress.of(record)
    (work.get("finished") or {}).pop(flow.name, None)
    if not work.get("finished"):
        work.pop("finished", None)


def take_up(flow: Flow, record: dict) -> None:
    """Put it on a flow; or, when it has finished that one, take it up again only if
    something that shows in what was made has changed since."""
    if not open_again(flow, record):
        if flow.name not in progress.flows(record):
            join(flow, record)
        return
    ended = progress.of(record)["finished"][flow.name]
    _forget_finished(flow, record)
    if finished(flow, record):
        progress.of(record).setdefault("finished", {})[flow.name] = ended
        close(flow, record)


def shows_the_old(flow: Flow, record: dict) -> list[str]:
    """For one that has finished this flow and whose day is not over: what the things
    made from it show that has changed since, whichever way it changed."""
    line = history.finished(record, flow.name)
    if line is None or flow.name in progress.flows(record) or not to_come(record):
        return []
    return list(dict.fromkeys(p for s in made(flow) for p in changed(flow.steps[s], record, {"showed": (line.get("showed") or {}).get(s)})))


def makes(step: Step, kind: str) -> bool:
    """Whether a step makes something from an order of service: a bulletin, slides, whatever a
    church's own tool makes. It does when its task says what `shows` in its work. A yes is for
    what was seen, so what it made is made again when any of that changes, and asked about
    again, also when the service has finished its flow. That ends with its day. This is the one
    place that says which steps they are: `shown`, `shows_the_old` and `day_is_over` go by it."""
    tool = tool_of(step)
    return kind == "service" and bool(tool and tool.contract and tool.contract.single and tool.contract.shows) and not _posts(step)


def _sent_before(flow: Flow, step: Step, record: dict, done: dict) -> str:
    """For a step that sent something made from an order of service (a bulletin to the office's
    folder): the step that has made it again since, or "". What is there is then the old one, so
    it is sent again, after whatever yes it waits for. The website is not one of these."""
    tool = tool_of(step)
    if records.kind_of(record) != "service" or not tool or not tool.contract or tool.contract.name != "send-what-was-made":
        return ""
    sent, what = done[step.id]["done"], settings(step).get("what")
    return next((a for a in ancestors(flow, step.id) if what in gives(flow.steps[a]) and (done.get(a) or {}).get("done", "") > sent), "")


def made(flow: Flow) -> list[str]:
    """The steps of a flow that make something from an order of service (`makes`)."""
    return [s.id for s in flow.steps.values() if makes(s, flow.on)]


def day_is_over(flow: Flow, record: dict) -> bool:
    """Whether what was made has been used: somebody has said yes to it, and its day is
    past. Nothing is then made again because something changed."""
    steps = made(flow)
    if not steps or not record.get("date") or to_come(record):
        return False
    held = ledger(flow, record)
    return closed(flow, record) or any("done" in (held.get(p) or {}) and set(steps) & set(ancestors(flow, p)) for p, step in flow.steps.items() if step.is_pause)


def to_come(record: dict) -> bool:
    """Whether its day is today or later, where the church is. One with no day is over."""
    from .settings import settings as church

    return bool(record.get("date")) and record["date"] >= datetime.now(ZoneInfo(church()["church"]["timezone"])).date().isoformat()


def goes_on(flow: Flow, record: dict) -> None:
    """It was taken up again and there is work to do on it: it has not finished this time."""
    _forget_finished(flow, record)


def join(flow: Flow, record: dict) -> None:
    """Put it on a flow, from the beginning. The other flows it is on go on."""
    work, path = progress.of(record), records.work_folder(record) / LAST
    _forget_finished(flow, record)
    if records.left_waiting(record) and not agreed.begun():  # taken off another before anyone said yes to it: this one decides from here
        history.set_source(record, "public", "tool", "kit")
    if not work.get("files") and path.exists():  # finished on this machine before, which still has its files
        kept = json.loads(path.read_text(encoding="utf-8"))
        work.update({key: kept[key] for key in ("files", "sources") if kept.get(key)})
    if records.is_sermon(record) and records.to_read_only(record):
        work["page_stays"] = True
    elif record.get("public") and history.given_by(record, "public") != "person" and not records.is_public(record):
        record["public"] = False  # it has no page yet, so this flow decides
    steps: dict = {}
    if agreed.begun():  # what somebody said stands, also when it is begun again: to the same question
        held = work.get("flows", {}).get(flow.name)
        said = {s: kept for s, e in held.items() if (kept := _said_so_far(e))} if held is not None else (history.source(record, MARK).get("said") or {}).get(flow.name) or {}
        steps = {s: {"earlier": kept} for s, kept in said.items()}
    work.setdefault("flows", {})[flow.name] = steps


def leave(name: str, record: dict) -> bool:
    """Take it off a flow that it has not finished. What was done stays done, and what waited
    for it no longer waits. A sermon that is off the website because it waited for a yes stays
    off it. Returns whether it was on it."""
    if name not in progress.flows(record):
        return False
    if agreed.begun():
        _mark(name, record)
    if records.is_sermon(record) and not record.get("public") and not records.hidden(record) and (unapproved(record) or unread(record) or waits_for_a_word(record)):
        record["public"] = False
        history.set_source(record, "public", "tool", records.LEFT)
    keep_known(record, name, progress.steps(record, name))
    work = progress.of(record)  # the files and the words stay: another flow may want them
    del work["flows"][name]
    (work.get("finished") or {}).pop(name, None)
    for key in ("flows", "finished"):
        if not work.get(key):
            work.pop(key, None)
    return True


def keep_known(record: dict, name: str, held: dict, note: str = "") -> None:
    """Before steps are let go that did not end with their flow: a line of history with what was done at them,
    who said yes and what everybody said. Nothing when nothing was done or said."""
    asked = [{"step": s, **{k: v for k, v in (("by", e.get("by")), ("at", e.get("done") or e.get("asked")), ("note", e.get("note")), *((k, e.get(k)) for k in asking.KEPT)) if v}}
             for s, e in held.items() if "tool" not in e and s != asking.MISSING and ("done" in e or e.get("asked") or any(e.get(k) for k in asking.KEPT))]
    done = [s for s, e in held.items() if "done" in e]
    if done or asked:
        history.add(record, "left", flow=name, steps=done, approved=[a for a in asked if a["step"] in done], asked=[a for a in asked if a["step"] not in done], note=note, still_on=bool(note))


def twice(flow: Flow, record: dict) -> list[str]:
    """Of one that was taken off this flow and is on it again: the steps that were done then, and that leave nothing on it by
    which the kit could tell. A post is there, and is not made again; a message to somebody would be."""
    if not (line := next((h for h in reversed(history.lines(record, "left")) if h.get("flow") == flow.name and not h.get("still_on")), None)):
        return []
    quiet = [s.id for s in flow.steps.values() if s.id in (line.get("steps") or []) and not s.is_pause and not gives(s) and (t := tool_of(s)) and t.contract and t.contract.name not in ("save-the-work", "make-the-website")]
    now = state(flow, record)
    return [s for s in quiet if now[s]["state"] not in ("done", "skipped")]


def gone_steps(flow: Flow, record: dict) -> dict:
    """What is noted of steps that the flow no longer has."""
    return {s: e for s, e in progress.steps(record, flow.name).items() if s not in flow.steps and s != asking.MISSING}


def tidy(flow: Flow, record: dict) -> list[str]:
    """Let go what is noted of steps the flow no longer has, once it stands in the record's history. The caller saves."""
    if not (gone := gone_steps(flow, record)):
        return []
    keep_known(record, flow.name, gone, f"the flow no longer has {_and(gone)}")
    for step in gone:
        del progress.steps(record, flow.name)[step]
    return list(gone)


# Drawing a flow ----------------------------------------------------------------------

_DOERS = {"code": "code", "agent": "the agent", "person": "a person"}


def _label(step: Step) -> str:
    if step.is_pause:
        first = step.pause.strip().split(". ")[0].rstrip(".")
        return "Pause: " + (first if len(first) <= 60 else first[:57].rstrip() + "...")
    tool = tool_of(step)
    return tool.title if tool else step.tool


def _words(names) -> str:
    known = contracts.pieces()
    return ", ".join(known[n].title.lower() if n in known else n for n in names) or "nothing"


def _then(rule: who_may.Rule) -> str:
    """What comes when nobody answers, in words."""
    said = []
    for after in rule.no_answer:
        minutes = after.after // 60
        long = next(f"{minutes // n} {word}{'s' if minutes // n != 1 else ''}" for n, word in ((1440, "day"), (60, "hour"), (1, "minute")) if minutes % n == 0)
        whom = who_may.words(after.who) if after.who else f"the same, by {'their next way' if after.way == 'next' else after.way}"
        said.append(f" With no answer after {long}: {whom}{', to find out' if after.to == 'find out' else ''}.")
    return "".join(said)


BY_AGENT = "the agent checks this itself. No person is asked here: somebody has said yes before it. Nothing after this step happens until the agent records what it found."


def _asks(rule: who_may.Rule) -> str:
    asks = who_may.asks(rule)
    turn = "" if not rule.in_turn else " They are asked one after the other."
    return f"{asks[0].upper()}{asks[1:]}.{turn}{_then(rule)} Nothing after this step happens until then, and one clear no holds it."


def page(flow: Flow) -> str:
    """The flow as a page for a person or an agent: the graph, then each step in words."""
    steps = order(flow)
    lines = [WRITTEN.format(source=flow.path.name), "", f"# {flow.title}", ""]
    lines += [f"To show or explain this flow to somebody, send them the picture that `churchkit map {'examples/' if flow.path.parent.name == 'examples' else ''}{flow.name}` makes. Never draw or describe it yourself.", ""]
    if flow.about:
        lines += [flow.about.strip(), ""]
    if flow.starts:
        lines += [f"**What starts it:** {flow.starts.strip()}", ""]
    if flow.ahead:
        lines += ["**A clip may go out before its sermon** has its own yes.", ""]
    if flow.expects:
        lines += [f"**A sermon joins this flow already having:** {_words(flow.expects)}.", ""]
    if flow.ask:
        lines += [f"**A person is asked for:** {_words(flow.ask)}.", ""]
    if flow.missing:
        lines += [f"**Whom to ask for what is missing:** {who_may.words(flow.missing.who)}.{_then(flow.missing)}", ""]
    if flow.on not in ("church", contracts.SERMON):
        lines += [f"**This flow works on {contracts.one(flow.on)}, and not on a sermon.**", ""]
    if flow.on == "church":
        lines += [f"**This flow runs for the church as a whole, and not on a sermon.** Begin a run with `churchkit run {flow.name}`; "
                  f"then `churchkit go {flow.name}` and `churchkit next {flow.name}` as for any flow.", ""]
    if flow.every:
        lines += [f"**It comes around:** every {flow.every}. The kit starts nothing by itself: the agent's own schedule runs `churchkit run {flow.name} --again` then, and goes on with what `churchkit next {flow.name}` says.", ""]
    lines += ["```mermaid", "flowchart TD"]
    node = lambda step_id: step_id.replace("-", "_")
    for step in steps:
        text = _label(step).replace('"', "'")
        shape = f'{{{{"{text}"}}}}' if step.is_pause else f'["{text}"]'
        lines.append(f"  {node(step.id)}{shape}:::{doer(step)}")
    for step in steps:
        lines += [f"  {node(a)} --> {node(step.id)}" for a in step.after if a in flow.steps]
    lines += [
        "  classDef code fill:#dbeafe,stroke:#2563eb,color:#0f172a",
        "  classDef agent fill:#fef3c7,stroke:#d97706,color:#0f172a",
        "  classDef person fill:#d1fae5,stroke:#059669,color:#0f172a",
        "```",
        "",
        "Blue steps are done by code. Yellow steps are done by the agent. Green steps wait for a person.",
        "",
        "## The steps",
        "",
    ]
    for number, step in enumerate(steps, 1):
        tool = tool_of(step)
        lines.append(f"### {number}. {_label(step)}")
        lines.append("")
        if step.is_pause:
            lines += [step.pause.strip(), "", f"- **Who:** {_asks(step.rule) if step.rule else BY_AGENT if step.by_agent else 'a person. Nothing after this step happens until someone records that it is done.'}"]
        elif tool is None:
            lines.append(f"- **Tool:** `{step.tool}`, which does not exist.")
        else:
            task = tool.contract
            who = {"code": "code runs it", "agent": "the agent does it, following the tool's description",
                   "person": "a person hands something over, and the kit files it"}[doer(step)]
            if tools.by_design(tool, settings(step)):
                who = "code runs it, filling the church's design (design/). When the church has it made new each week instead, the agent does it"
            elif tool.kind == "agent" and doer(step) == "code":
                who = f"code runs it, asking {settings(step).get('answered_by')}"
            lines.append(f"- **Tool:** `{tool.name}`. {tool.about.strip()}")
            lines.append(f"- **Who:** {who}.")
            if task:
                needs = _words(task.needs) + (f" (and uses, when there: {_words(task.uses)})" if task.uses else "")
                asked = gives(step)
                always = [p for p in asked if p in task.gives or step.gives is not None]
                found = [p for p in asked if p not in always]
                lines.append(f"- **Needs:** {needs}.")
                if step.needs:
                    lines.append(f"- **This church also insists on:** {_words(step.needs)}.")
                if always:
                    lines.append(f"- **Gives:** {_words(always)}.")
                if found:
                    lines.append(f"- **Gives when it is there to be found:** {_words(found)}.")
                if task.changes:
                    lines.append(f"- **Changes:** {_words(task.changes)}.")
            if step.only_when_named:
                lines.append(f"- **Only when it is said:** it is done for those whose `goes_to` names `{days.place_of(step)}`, and is settled for the rest.")
            if step.settings:
                shown = ", ".join(f"`{k}` = `{v}`" for k, v in step.settings.items())
                lines.append(f"- **Set for this step:** {shown}.")
        if step.after:
            lines.append(f"- **Comes after:** {', '.join(_label(flow.steps[a]) for a in step.after if a in flow.steps)}.")
        if step.note:
            lines += ["", step.note.strip()]
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def readme(folder: Path | None = None) -> str:
    folder = folder or FLOWS
    found = every(folder)
    lines = [WRITTEN.format(source="the .toml files in this folder"), "", "# This church's flows", ""]
    if found:
        lines += ["A flow is the church's job for a sermon, written down as steps. Each has a page with a drawing of it.", "",
                  "To show or explain them to somebody, send the picture and the words that `churchkit map` makes: all of them in one look. `churchkit map FLOW` makes the picture of one. Never draw or describe a flow yourself.", ""]
        lines += ["| Flow | What it is |", "| --- | --- |"]
        lines += [f"| [{f.title}]({f.name}.md) | {' '.join(f.about.split())} |" for f in found.values()]
    else:
        lines += ["There are no flows here yet."]
    if away := sorted(put_away("x").parent.glob("*.toml")):
        lines += ["", f"Put away, and not in use: {', '.join(p.stem for p in away)}. To take one back: `churchkit flows back NAME`."]
    lines += ["", "Examples that come with the kit are in [`examples/`](examples/README.md). Copy one into this folder and "
              "make it yours, or write one from nothing. `docs/flows.md` says how."]
    return "\n".join(lines) + "\n"


def examples_readme(folder: Path) -> str:
    found = every(folder)
    lines = [WRITTEN.format(source="the .toml files in this folder"), "", "# Example flows", "",
             "Starting points that come with the kit. To use one, copy its `.toml` file into `flows/`, change it to fit "
             "the church, and run `churchkit flows write`. Each has a page with a picture of it.", "",
             "| Example | What it is |", "| --- | --- |"]
    lines += [f"| [{f.title}]({f.name}.md) | {' '.join(f.about.split())} |" for f in found.values()]
    return "\n".join(lines) + "\n"


@contextmanager
def _as_shipped():
    """Read the flows as the kit ships them: with none of this church's settings, so that
    who does each step is the kit's default and not the way in this church chose."""
    from . import providers

    nowhere = Path(tempfile.gettempdir()) / "churchkit-no-settings"
    saved = providers.CONFIG, tools.CONFIG

    def forget():
        providers.config.cache_clear()
        tools.config.cache_clear()
        tools._lacking.cache_clear()

    from . import design

    providers.CONFIG = tools.CONFIG = nowhere
    design.AS_SHIPPED = True  # nor the way this church chose to have its card, slides and bulletin made
    forget()
    try:
        yield
    finally:
        providers.CONFIG, tools.CONFIG = saved
        design.AS_SHIPPED = False
        forget()


def pages(folder: Path | None = None) -> dict[Path, str]:
    """Every page the kit writes for the flows folder, with what each should hold. The
    examples' pages are the kit's own files, so they are written as the kit ships them,
    the same in every church's copy: an update then never collides with them."""
    folder = folder or FLOWS
    if not folder.is_dir():
        return {}
    out = {folder / "README.md": readme(folder)}
    for flow in every(folder).values():
        out[flow.path.with_suffix(".md")] = page(flow)
    examples = every(folder / "examples")
    if examples:
        out[folder / "examples" / "README.md"] = examples_readme(folder / "examples")
        with _as_shipped():
            for flow in examples.values():
                out[flow.path.with_suffix(".md")] = page(flow)
    return out


def stale(folder: Path | None = None) -> list[Path]:
    """Pages that are missing or no longer match their .toml."""
    out = []
    for path, text in pages(folder).items():
        if not path.exists() or path.read_text(encoding="utf-8").replace("\r\n", "\n") != text:
            out.append(path)
    return out


def write_pages(folder: Path | None = None) -> list[Path]:
    wanted = pages(folder)
    written = [path for path in stale(folder)]
    for path in written:
        path.write_text(wanted[path], encoding="utf-8", newline="\n")
    return written


def name_of(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)
