"""A flow in the words of the people at church: its boxes, for the picture (`kit/picture.py`), and
what it is for, how it starts and what it needs from people, in a sentence each (`kit/overview.py`).

Nothing here is written by an agent. The words of a step are the church's own (`says` on the step),
or else those of its task (`says` in contracts/tasks/), so that a picture never says more than the flow does.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from . import contracts, days, flows, providers, who_may

MAKES = {"make-a-clip": "a clip", "cut-a-clip": "a clip", "make-a-bulletin": "the bulletin", "make-a-presentation": "the slides"}
BRINGS = ("import-posted-sermons", "import-an-archive")


@dataclass
class Box:
    """One box of the picture: a step, or a few that belong together."""
    id: str
    steps: list[str]
    title: str
    under: str = ""
    look: str = "agent"  # "you" (a person does it), "agent", or "next" (another flow)
    after: list[str] = field(default_factory=list)
    back: str = ""  # of a yes: the box that is done over after a no


def listed(names) -> str:
    names = list(names)
    return "".join(names) if len(names) < 2 else ", ".join(names[:-1]) + " and " + names[-1]


def place(name: str) -> str:
    """An outside system as people write it: "YouTube"."""
    return next((p.title for p in providers.every().values() if p.title.lower() == name.lower()), name[:1].upper() + name[1:].replace("-", " "))


def task_of(step: flows.Step):
    tool = flows.tool_of(step)
    return tool.contract if tool else None


def _is(step: flows.Step, *tasks: str) -> bool:
    return bool((task := task_of(step)) and task.name in tasks)


def begins(flow: flows.Flow) -> flows.Step | None:
    """The step that begins what goes through the flow."""
    return next((s for s in flow.steps.values() if (t := task_of(s)) and t.scope == "start"), None)


def _asked(flow: flows.Flow) -> list[str]:
    return [("the Bible passage" if p == "passage" else flows.the(p)) for p in flow.ask]


def _said(flow: flows.Flow, step: flows.Step) -> tuple[str, str]:
    """The words of a step, and the smaller ones below them."""
    if step.says:
        return step.says[0], " ".join(step.says[1:])
    if step.is_pause:
        return _question(flow, step)
    task, tool = task_of(step), flows.tool_of(step)
    if task is None:
        return step.id.replace("-", " ").capitalize(), ""
    if task.name == "plan-a-sermon" and flow.ask:
        first, *rest = _asked(flow)
        return f"You give {first}", rest and f"with {listed(rest)}" or ""
    if flow.on == contracts.SERMON and step in flows.publishers(flow):
        return "On the sermon website", "saved, and the page goes up"
    title, under = (*task.says, "", "")[:2]
    if task.name == "write-the-posts" and (places := flows.settings(step).get("places")):
        under = f"for {listed(place(p) for p in places)}"
    if not title:
        return (tool.title if contracts.is_custom(task.name) else task.title), ""
    return title.replace("{place}", place(days.place_of(step)) if "{place}" in title else ""), under


def _question(flow: flows.Flow, step: flows.Step) -> tuple[str, str]:
    """What a pause asks, in a few words: about the one thing that was made just before it, or about all of it."""
    if step.by_agent:
        return "The agent checks it", "nobody is asked"
    if not flows.ancestors(flow, step.id):
        return "Waits for you", step.pause.strip().split(". ")[0].rstrip(".")[:60]
    before = [flow.steps[a] for a in step.after if a in flow.steps]
    asks = {t.asks for s in before if (t := task_of(s))}
    trims = [s for s in flow.steps.values() if step.id in s.after and _is(s, "cut-the-recording")]
    if trims and not any(_is(flow.steps[a], "write-the-posts") for a in flows.ancestors(flow, step.id)):
        asks = {"Is it trimmed right?"}
    title = asks.pop() if len(asks) == 1 and "" not in asks else "Is it all okay?"
    who = "you say yes" if step.rule is None else f"{who_may.words(step.rule.who)} says yes"
    return title, who


def look(step: flows.Step) -> str:
    return "you" if flows.doer(step) == "person" else "agent"


def boxes(flow: flows.Flow, together: bool = True) -> list[Box]:
    """The flow's steps as boxes, each after the ones it needs. What follows from another arrow is left out."""
    steps = flows.order(flow)
    above = {s.id: [a for a in s.after if a in flow.steps and not any(a in flows.ancestors(flow, b) for b in s.after if b != a and b in flow.steps)] for s in steps}
    below = {s.id: [o for o in above if s.id in above[o]] for s in steps}
    out: dict[str, Box] = {}
    inside: dict[str, str] = {}  # a step -> the box it is in
    for step in steps:
        title, under = _said(flow, step)
        task, only = task_of(step), above[step.id][0] if len(above[step.id]) == 1 else ""
        if together and only and below[only] == [step.id] and task and not step.says and not flow.steps[only].says and (before := task_of(flow.steps[only])) and before.name in task.says_with:
            box = out[inside[only]]
            box.title, box.under = (*task.says_with[before.name], "")[:2]
            box.steps.append(step.id)
            inside[step.id] = box.id
            continue
        inside[step.id] = step.id
        out[step.id] = Box(step.id, [step.id], title, under, look(step), list(dict.fromkeys(inside[a] for a in above[step.id])))
        if step.is_yes and above[step.id]:
            out[step.id].back = inside[above[step.id][0]]
    return list(out.values())


def purpose(flow: flows.Flow) -> str:
    """What the flow is for, in one sentence, from what its steps really do."""
    steps = list(flow.steps.values())
    tasks = {t.name for s in steps if (t := task_of(s))}
    to = [place(p) for p in days.places(flow)] + (["the sermon website"] if flow.on == contracts.SERMON and flows.publishers(flow) else [])
    made = list(dict.fromkeys(w for t, w in MAKES.items() if t in tasks))
    if tasks & {*BRINGS}:
        first = begins(flow)
        where = {"import-podcast": "in the church's podcast", "import-youtube": "on YouTube", "import-archive": "kept in a folder"}.get(first.tool if first else "", "posted somewhere")
        return f"Brings in sermons that are already {where}" + (f", types each one out, and puts them on {listed(to)}." if to else ".")
    if flow.on == "clip":
        return f"{'Makes short clips from a sermon and posts them' if made else 'Posts a finished clip'}{f' on {listed(to)}' if to else ''}."
    if flow.on == contracts.SERMON and to:
        return f"Takes each sermon from {'its title' if flow.ask else 'its recording'} all the way to {listed(to)}."
    if made:
        return f"Makes {listed(made)} for each service." if flow.on == "service" else f"Makes {listed(made)}."
    return (flow.about.strip().split(". ")[0].rstrip(".") + ".") if flow.about.strip() else flow.title + "."


def starting(flow: flows.Flow) -> str:
    first = begins(flow)
    if flow.on == "clip":
        return "from a sermon you already have"
    if first is not None and _is(first, *BRINGS):
        return "when the agent looks for sermons that aren't here yet"
    if first is not None and flow.ask:
        return f"when you give {listed(_asked(flow)[:2])}"
    if first is not None and flows.doer(first) == "person":
        return "when you hand over the recording"
    return "when somebody asks for it"


def wanted(flow: flows.Flow) -> str:
    """What it needs from people."""
    steps = flows.order(flow)
    out = _asked(flow)
    out += ["the recording" for s in steps if not s.is_pause and look(s) == "you" and _is(s, "receive-the-recording", "take-in-a-recording")][:1]
    yes = [s for s in steps if s.is_yes]
    if len(yes) == 1:
        out.append("your yes to each clip" if flow.on == "clip" else "your yes before it goes out")
    elif yes:
        out.append(f"your yes {'twice' if len(yes) == 2 else f'{len(yes)} times'}")
    return listed(out) or "nothing"
