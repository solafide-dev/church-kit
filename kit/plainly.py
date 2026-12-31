"""A flow in the words of the people at church: its boxes, for the picture (`kit/draw.py`), and
what it is for, how it starts and what it needs from people, in a sentence each (`kit/overview.py`).

Nothing here is written by an agent. The words of a step are the church's own (`says` on the step),
or else those of its task (`says` in contracts/tasks/), so that a picture never says more than the flow does.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import agreed, contracts, days, flows, people, providers, runner, tools, who_may

MAKES = {"make-a-clip": "a clip", "cut-a-clip": "a clip", "make-a-bulletin": "the bulletin", "make-a-presentation": "the slides"}
RECORDING = ("receive-the-recording", "take-in-a-recording")
GIVEN = {**dict.fromkeys(RECORDING, "the recording"), "plan-a-service": "the order of service"}  # what a person hands over at a step, by its task
# What a pause's own words speak of, where the kit asks it in words of its own about what was made before it.
ABOUT = {"make-a-slide": "card|slide|picture|artwork", "make-a-clip": "clip", "cut-a-clip": "clip", "write-the-clips-posts": "clip", "make-a-bulletin": "bulletin",
         "make-a-presentation": "slide", "make-the-website": "website|page|site", "make-a-video": "video"}
SHORT = 60  # a question of the church's that is no longer than this is shown as it stands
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


SENT_TO = {"folder": "a folder", "email": "somebody by email"}


def _provider(name: str) -> str:
    found = providers.every().get(name)
    return found.title if found else name


def placed(step: flows.Step) -> tuple[str, bool]:
    """Where a posting step posts, as people write it, and whether it is a story there."""
    where, story = days.place_of(step), _is(step, "post-a-story")
    return place(where.removesuffix("-story") if story else where), story


def _posted(flow: flows.Flow, word: str, more: list[str] = ()) -> str:
    """Every place it goes to: "on Facebook and YouTube, and as a Facebook story where that's asked for"."""
    always, sometimes = [], []
    for step in flow.steps.values():
        if flows.is_posting(step):
            where, story = placed(step)
            (sometimes if step.only_when_named else always).append(f"as a {where} story" if story else f"{word} {where}")
    always = list(dict.fromkeys([*always, *(f"{word} {m}" for m in more)]))
    first = [a for a in always if a.startswith(f"{word} ")]
    out = [f"{word} {listed(a.removeprefix(f'{word} ') for a in first)}"] if first else []
    out += [a for a in always if a not in first]
    out += [f"{s} where that's asked for" for s in dict.fromkeys(sometimes)]
    return ", and ".join(out)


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


# Who is asked ------------------------------------------------------------------------------

NUMBERS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")


def rule_of(flow: flows.Flow, step: flows.Step) -> who_may.Rule | None:
    """Whom a yes is asked of: what the step says, or the church's own table. None: whoever the agent asks."""
    return None if not step.is_yes else step.rule or agreed.table().approve


def giver(flow: flows.Flow) -> who_may.Rule | None:
    """Whom the details are asked of, where the church says so."""
    return flow.missing or agreed.table().missing


def named(flow: flows.Flow) -> bool:
    """Whether the flow, or the church's table, says of anybody by title, role or name that they are asked here."""
    return any(rule_of(flow, s) for s in flow.steps.values()) or bool(flow.ask and giver(flow))


def _with(title: str) -> int:
    rules = agreed.table()
    return sum(who_may.fold(title) in rules.counts(p.titles) for p in people.every())


def one_of(entry: tuple[str, str]) -> str:
    """Who a title, a role or a name is, in a sentence: "any elder", "the admin", "the preacher"."""
    kind, name = entry
    if kind == "title":
        return f"the {name}" if _with(name) == 1 else f"any {name}"
    if kind == "role":
        return "the preacher" if who_may.fold(name) == "preacher" else f"whoever does {name} that day"
    return name


def among(who: tuple) -> str:
    """Those of whom any will do: "any elder, or the admin"."""
    return ", or ".join(dict.fromkeys(one_of(n) for slot in who for n in slot))


def long(seconds: int) -> str:
    minutes = seconds // 60
    return next(f"{minutes // n} {word}{'s' if minutes // n != 1 else ''}" for n, word in ((10080, "week"), (1440, "day"), (60, "hour"), (1, "minute")) if minutes % n == 0)


def _an(word: str) -> str:
    return f"{'an' if word[:1].lower() in 'aeiou' else 'a'} {word}"


def times(count: int) -> str:
    return "" if count == 1 else " twice" if count == 2 else f" {NUMBERS[count] if count < len(NUMBERS) else count} times"


def who_says_yes(rule: who_may.Rule) -> str:
    """How many yeses it takes and whose, in a few words."""
    flat = [n for slot in rule.who for n in slot]
    if rule.yes == "all":
        whom = listed([f"every {n}" if k == "title" else one_of((k, n)) for k, n in flat])
        return f"{whom} must {'all ' if len(flat) > 1 else ''}say yes"
    if rule.yes == "each":
        return listed([" or ".join(_an(n) if k == "title" and _with(n) != 1 else one_of((k, n)) for k, n in slot) for slot in rule.who]) + " must each say yes"
    if rule.yes == 1:
        return f"{among(rule.who)} says yes"
    count = NUMBERS[rule.yes] if rule.yes < len(NUMBERS) else str(rule.yes)
    return f"{count} {flat[0][1]}s say yes" if len(flat) == 1 and flat[0][0] == "title" else f"{count} of these say yes: {listed([n if k != 'title' else _an(n) for k, n in flat])}"


def yes_from(rule: who_may.Rule) -> str:
    """The same among other things that are needed: "a yes from any elder"."""
    if rule.yes == 1:
        return f"a yes from {among(rule.who)}"
    said = who_says_yes(rule)
    return f"a yes from {said.removesuffix(' must say yes').removesuffix(' must all say yes')}" if rule.yes == "all" else f"a yes from each of these: {said.removesuffix(' must each say yes')}" if rule.yes == "each" else said.replace(" say yes", " to say yes", 1)


def if_nobody_answers(rule: who_may.Rule) -> list[str]:
    """What comes when nobody has answered, a line for each."""
    out = []
    for after in rule.no_answer:
        when = f"no answer in {long(after.after)}"
        if not after.who:
            out.append(f"{when}: asked again{', another way' if after.way == 'next' else f' by {after.way}'}")
        else:
            out.append(f"{when}: {among(after.who)}{' finds out' if after.to == 'find out' else ' is asked'}")
    return out


def asked_how(rule: who_may.Rule) -> str:
    """Everything a box says of who is asked: a line each."""
    turn = [] if not rule.in_turn else ["one after the other" + (f", {long(rule.in_turn)} each" if rule.in_turn is not True else "")]
    return "\n".join([who_says_yes(rule), *turn, *if_nobody_answers(rule)])


# A step's words -----------------------------------------------------------------------------


def fetched_from(step: flows.Step) -> str | None:
    """Where the agent gets a recording that somebody put there; "" where the kit can't tell. None: a person hands it over."""
    if not _is(step, *RECORDING) or look(step) == "you":
        return None
    tool = flows.tool_of(step)
    provider = tools.provider_of(tool, flows.settings(step))
    return "" if provider is None or not tool.through.startswith("storage.") else "the church's folder" if provider.name == "folder" else f"the church's {provider.title}"


def _said(flow: flows.Flow, step: flows.Step) -> tuple[str, str]:
    """The words of a step, and the smaller ones below them."""
    title, under = _own_words(flow, step)
    return title, "\n".join(filter(None, [under, "only where it's asked for" if step.only_when_named else ""]))


def _own_words(flow: flows.Flow, step: flows.Step) -> tuple[str, str]:
    if step.says:  # who is asked is said whatever the church calls the step
        return step.says[0], "\n".join(filter(None, [*step.says[1:], *([_more(step), _asked_of(flow, step)] if step.is_pause else [])]))
    if step.is_pause:
        return _question(flow, step), "\n".join(filter(None, [_checks(step) if step.by_agent else _more(step), _asked_of(flow, step)]))
    task, tool = task_of(step), flows.tool_of(step)
    if task is None:
        return step.id.replace("-", " ").capitalize(), ""
    if task.name == "plan-a-sermon" and flow.ask:
        first, *rest = _asked(flow)
        who = among(giver(flow).who) if giver(flow) else "" if named(flow) else "you"
        title = f"{who[:1].upper()}{who[1:]} {'give' if who == 'you' else 'gives'} {first}" if who else f"{first[:1].upper()}{first[1:]} is given"
        return title, "\n".join([*([f"with {listed(rest)}"] if rest else []), *(if_nobody_answers(giver(flow)) if giver(flow) else [])])
    if flow.on == contracts.SERMON and step in flows.publishers(flow):
        return "On the sermon website", "saved, and the page goes up"
    title, under = (*task.says, "", "")[:2]
    if task.name == "write-the-posts" and (places := flows.settings(step).get("places")):
        under = f"for {listed(place(p) for p in places)}"
    if (where := fetched_from(step)) is not None:
        return "The recording is picked up", f"from {where}" if where else ""
    if named(flow) and task.name in RECORDING:
        title = "The recording is handed over"  # nothing says by whom
    if not title:
        return (tool.title if contracts.is_custom(task.name) else task.title), ""
    return title.replace("{place}", placed(step)[0] if "{place}" in title else ""), under


def _asked_of(flow: flows.Flow, step: flows.Step) -> str:
    """Whose yes a pause takes, as its box says it."""
    rule = rule_of(flow, step)
    return "nobody is asked" if step.by_agent else asked_how(rule) if rule else "you say yes"


def _first(text: str, ends: str = ".?!") -> str:
    """The first sentence, whole, with its mark."""
    text = " ".join(text.split())
    return (re.match(rf".*?[{re.escape(ends)}](?=\s|$)", text) or [text])[0]


def _more(step: flows.Step) -> str:
    """That a pause asks more than the one question that is shown of it; "" when it does not. What to say where something
    isn't right belongs to the first."""
    asks = [s for s in re.findall(r"[^.?!]+[.?!]+", " ".join(step.pause.split())) if s.endswith("?") and not re.match(r"\s*If\b.*\b(isn['\u2019]t|not|wrong|off)\b", s)]
    count = len(asks) - 1
    return "" if step.by_agent or count < 1 else f"and {NUMBERS[count] if count < len(NUMBERS) else count} more question{'' if count == 1 else 's'}"


def _checks(step: flows.Step) -> str:
    said = _first(step.pause).rstrip(".")
    return said if len(said) <= 90 else ""


def _question(flow: flows.Flow, step: flows.Step) -> str:
    """What a pause asks. A short question stands as the church wrote it. Of a long one, or of what is no question, the kit
    says what it is about where the pause's own words do, and else no more than that a yes is wanted."""
    if step.by_agent:
        return "The agent checks it"
    first, text = _first(step.pause), step.pause.casefold()
    if first.endswith("?") and len(first) <= SHORT:
        return first
    before = flows.ancestors(flow, step.id)
    if not before:
        return first.rstrip(".") if len(first) <= 70 else "A question to answer"
    speaks = lambda words: re.search(rf"\b({words})s?\b", text)
    if any(step.id in s.after and _is(s, "cut-the-recording") for s in flow.steps.values()) and speaks("trim|trimmed|cut|start|end|begin") and not any(_is(flow.steps[a], "write-the-posts") for a in before):
        return "Is it trimmed right?"
    made = {t for a in step.after if a in flow.steps and (t := task_of(flow.steps[a]))}
    if len({t.asks for t in made}) == 1 and all(t.asks and speaks(ABOUT.get(t.name, "$^")) for t in made):
        return next(iter(made)).asks
    return "Is it all okay?" if speaks("approve|approved|yes|ok|okay|right|good|go out|goes out|posted") else "Is it okay to go on?"


def look(step: flows.Step) -> str:
    return "you" if flows.doer(step) == "person" else "agent"


def boxes(flow: flows.Flow, apart: set[str] = frozenset()) -> list[Box]:
    """The flow's steps as boxes, each after the ones it needs. What follows from another arrow is left out.
    `apart`: steps that get a box of their own, whatever they would share one with."""
    steps = flows.order(flow)
    above = {s.id: [a for a in s.after if a in flow.steps and not any(a in flows.ancestors(flow, b) for b in s.after if b != a and b in flow.steps)] for s in steps}
    below = {s.id: [o for o in above if s.id in above[o]] for s in steps}
    out: dict[str, Box] = {}
    inside: dict[str, str] = {}  # a step -> the box it is in
    for step in steps:
        title, under = _said(flow, step)
        task, only = task_of(step), above[step.id][0] if len(above[step.id]) == 1 else ""
        if only and not {step.id, only} & apart and below[only] == [step.id] and task and not step.says and not flow.steps[only].says and (before := task_of(flow.steps[only])) and before.name in task.says_with:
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


# Where one stands ----------------------------------------------------------------------------


def standing(flow: flows.Flow, record: dict) -> dict[str, tuple[str, str]]:
    """For each step of a flow that a sermon is on: how its box looks, and what it says. "" says that it is
    simply still to come."""
    wanted = flows.to_ask(flow, record)
    out = {}
    for step_id, where in flows.state(flow, record).items():
        step, state, why = flow.steps[step_id], where["state"], where["why"]
        lacking = listed(flows.the(w["piece"]) for w in wanted if step_id in w["waits"])
        brings = listed(flows.the(w["piece"]) for w in wanted if step_id == w["by"])
        if state == "done":
            out[step_id] = ("done", "Done")
        elif state == "skipped":
            out[step_id] = ("apart", "Not a step of its own then" if where.get("without") else "Not needed")
        elif state == "ready" and step.by_agent:
            out[step_id] = ("now", "Can be checked now")
        elif state == "ready" and step.is_pause:
            different = flows.since_put(flow, step, record)
            again = f"{where['again']} the last yes" if where.get("again") else (f"the {flows.names(different)} changed since the question was put" if different else "")
            rule = rule_of(flow, step)
            whose = f"Waiting for {yes_from(rule)}" if rule else "Waiting for your yes"
            out[step_id] = ("waits", whose + (f". Asked afresh: {again}" if again else ""))
        elif where.get("day") in ("to come", "sermon"):
            out[step_id] = ("later", why[:1].upper() + why[1:])
        elif where.get("day") == "over":
            out[step_id] = ("waits", "Its day went by without it. Waiting for another day")
        elif state == "ready" and where.get("left"):
            out[step_id] = ("stopped", "Left as it is: what it works from kept changing")
        elif state == "ready" and where.get("not_yet"):
            out[step_id] = ("later", f"Not yet: {where['not_yet']}")
        elif state == "ready" and flows.doer(step) == "person":
            out[step_id] = ("waits", f"Waiting for a person to give {brings}" if brings else "Waiting for a person")
        elif state == "ready" and runner.awaiting_trial(step):
            out[step_id] = ("waits", "Waiting for a person to see a trial post")
        elif state == "ready":
            out[step_id] = ("now", f"To be done again: {why}" if why else "Can be done now")
        elif lacking:
            out[step_id] = ("waits", f"Waiting for a person to give {lacking}") if state == "blocked" else ("later", "")
        elif state == "blocked":
            out[step_id] = ("stopped", "Cannot be done yet: " + why.split(". ")[0].rstrip("."))
        else:
            out[step_id] = ("later", "To be done again, later" if "again" in why else "")
    return out


def boxes_of(flow: flows.Flow, record: dict) -> tuple[list[Box], dict[str, str]]:
    """The boxes for one sermon, each with where it stands, and how each looks. A box of two steps stands
    where the first of them stands that is not done."""
    says, out = standing(flow, record), boxes(flow)
    looks = {}
    for box in out:
        look, words = min((says[s] for s in box.steps), key=lambda one: {"done": 1, "apart": 2}.get(one[0], 0))
        looks[box.id] = "to come" if look == "later" and box.look == "you" else look
        if look != "later" or words:
            what = _checks(flow.steps[box.id]) if flow.steps[box.id].by_agent and look == "now" else _more(flow.steps[box.id]) if look == "waits" else ""
            box.under = "\n".join(filter(None, [what, words]))
    return out, looks


# All of it, in a sentence each -----------------------------------------------------------------


def purpose(flow: flows.Flow) -> str:
    """What the flow is for, in one sentence, from what its steps really do; "" where neither they nor its `about` say."""
    tasks = {t.name for s in flow.steps.values() if (t := task_of(s))}
    website = ["the sermon website"] if flow.on == contracts.SERMON and flows.publishers(flow) else []
    if reminds := [s for s in flow.steps.values() if _is(s, "remind-somebody")]:
        given = flows.settings(reminds[0])
        whom = f"whoever is on {given['role']} at the next service" if given.get("role") else f"every {given['title']}" if given.get("title") else str(given.get("person") or "somebody")
        return f"Reminds {whom}" + (f": \u201c{given['message']}\u201d" if given.get("message") else ".")
    made = list(dict.fromkeys(w for t, w in MAKES.items() if t in tasks))
    if tasks & {*BRINGS}:
        first = begins(flow)
        where = {"import-podcast": "in the church's podcast", "import-youtube": "on YouTube", "import-archive": "kept in a folder"}.get(first.tool if first else "", "posted somewhere")
        to = _posted(flow, "on", website)
        return f"Brings in sermons that are already {where}" + (f"{', types each one out' if 'transcribe' in tasks else ''}, and puts them {to}." if to else ".")
    if flow.on == "clip":
        to = _posted(flow, "on")
        return f"{'Makes short clips from a sermon' if made else 'Posts a finished clip' if to else 'Works on a clip'}{' and posts them' if made and to else ''}{f' {to}' if to else ''}."
    if flow.on == contracts.SERMON and (to := _posted(flow, "to", website)):
        return f"Takes each sermon from {'its title' if flow.ask else 'its recording'} all the way {to}."
    if made:
        return f"Makes {listed(made)} for each service." if flow.on == "service" else f"Makes {listed(made)}."
    return f"{flow.about.strip().split('. ')[0].rstrip('.')}." if flow.about.strip() else ""


def starting(flow: flows.Flow) -> str:
    first = begins(flow)
    if flow.on == "clip":
        return "from a sermon you already have"
    if flow.every:
        return f"every {flow.every}"
    if first is not None and _is(first, *BRINGS):
        return "when the agent looks for sermons that aren't here yet"
    if first is not None and (where := fetched_from(first)) is not None:
        return f"when a new recording is in {where}" if where else "when the agent finds a new recording"
    if first is not None and flow.ask:
        return f"when {listed(_asked(flow)[:2])} {'is' if len(flow.ask) == 1 else 'are'} given" if named(flow) else f"when you give {listed(_asked(flow)[:2])}"
    if first is not None and flows.doer(first) == "person":
        return "when the recording is handed over" if named(flow) else "when you hand over the recording"
    return "when somebody asks for it"


def wanted(flow: flows.Flow) -> str:
    """What it needs from people: the details, what they hand over, and every yes, with what each is asked."""
    out, yes = _asked(flow), {}
    for step in flows.order(flow):
        title, task = _said(flow, step)[0], task_of(step)
        if step.is_yes:
            rule = rule_of(flow, step)
            yes.setdefault(yes_from(rule) if rule else "your yes", []).append(" ".join(filter(None, [f"\u201c{title}\u201d", _more(step)])))
        elif (where := fetched_from(step)) is not None:
            out.append(f"the recording, put {f'in {where}' if where else 'where the agent looks for it'}")
        elif look(step) == "you" and not (task and task.name == "plan-a-sermon"):
            out.append(GIVEN.get(task.name if task else "") or f"\u201c{title}\u201d")
    out += [f"{whose}{' to each clip' if flow.on == 'clip' else ''}{',' if times(len(asked)) and not whose.startswith('your') else ''}{times(len(asked))} ({listed(asked)})" for whose, asked in yes.items()]
    out = list(dict.fromkeys(out))
    return ", ".join(out[:-1]) + ", and " + out[-1] if len(out) > 1 and any(", " in o for o in out) else listed(out) or "nothing"


def unasked(flow: flows.Flow) -> str:
    """What goes out though nobody said yes to it, in a sentence or two; "" when all of it waits for one."""
    bare, unread = [], []
    out = [s for s in flow.steps.values() if flows.is_posting(s)] + (flows.publishers(flow) if flow.on == contracts.SERMON else [])
    for step in out:
        before = flows.ancestors(flow, step.id)
        yes = [a for a in before if flow.steps[a].is_yes]
        where, story = placed(step) if flows.is_posting(step) else ("the sermon website", False)
        where = f"a {where} story" if story else where
        written = [a for a in before if "wording" in flows.gives(flow.steps[a])]
        if not yes:
            bare.append(where)
        elif flows.is_posting(step) and not story and written and not any({*written} & {*flows.ancestors(flow, y)} for y in yes):
            unread.append(where)
    unseen = []
    for step in flow.steps.values():
        if step in out or not _is(step, "send-what-was-made"):
            continue
        given = flows.settings(step)
        what, to = str(given.get("what") or ""), str(given.get("to") or "")
        sent = f"{flows.the(what) if what in contracts.pieces() else f'the {what}' if what else 'what was made'}{f' (to {SENT_TO.get(to) or _provider(to)})' if to else ''}"
        before = flows.ancestors(flow, step.id)
        yes = [a for a in before if flow.steps[a].is_yes]
        made = [a for a in before if what in flows.gives(flow.steps[a]) or what == "website" and _is(flow.steps[a], "make-the-website")]
        if not yes:
            bare.append(sent)
        elif made and not any({*made} & {*flows.ancestors(flow, y)} for y in yes):
            unseen.append(sent)
    said = [f"Goes out without a yes: {listed(dict.fromkeys(bare))}."] if bare else []
    said += [f"Nobody is asked about the words of the post for {listed(dict.fromkeys(unread))}."] if unread else []
    return " ".join([*said, *([f"Nobody is asked about {listed(dict.fromkeys(unseen))} before it is sent."] if unseen else [])])
