"""The church's people in two pictures and in words: who is who, and who gets asked what. `uv run kit map people`.

Everything is read from what the kit keeps: the people as they were agreed to, config/who-may.toml, config/requests.toml and
the flows. How somebody is reached is said by its kind and never by its address. What hangs on a day (who preaches, who does
media) is said as that and not by name. The pictures stay in work/, which is never saved: they have people's names on them.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from PIL import Image

from . import agreed, contracts, draw as picture, flows, notify, overview, people, plainly, providers, who_may
from .plainly import listed
from .settings import settings

DOES = {
    "approve": "say yes where a question names nobody", "approve_design": "say yes to how things look", "correct": "correct a title, a name or a passage",
    "settle": "settle a no, or a question nobody answered", "change_flows": "change how the work is done", "change_settings": "change a setting",
    "change_people": "change titles, and how people are reached", "change_this": "change who may do what",
}
WAYS = {"chat": "chat with the agent", "email": "email"}
UNNAMED = {"approve": "Nobody is named for this, so the agent takes a yes from whoever it asks", "correct": "Nobody is named for this, so the agent doesn't check who asks for it"}
WAITS = "No answer is never a yes."
EDGE, INK, FAINT, RED, ORANGE = picture.EDGE, picture.INK, picture.FAINT, picture.RED, picture.ORANGE
FEW = 8  # so many with no title are listed by name; of more, how many there are


@dataclass
class Next:
    """What comes when nobody has answered."""
    when: str
    title: str
    under: list[str] = field(default_factory=list)
    look: str = "to come"  # or "stopped": nobody can be asked there; or "next": the end


@dataclass
class Asked:
    """One way of asking, with every question that is asked that way."""
    questions: list[tuple[str, list[str]]]  # each question, and the flows it is in
    who: list[str]
    lacks: list[str]  # who is wanted and cannot be asked
    after: list[Next]


def capital(text: str) -> str:
    return text[:1].upper() + text[1:]


def ways(person: people.Person) -> str:
    known = providers.every()
    names = [WAYS.get(w) or (known[w].title if w in known else w) for w in person.ways]
    return "" if not names else f"{listed(names)}, at the same time" if person.at_once else ", then ".join(names)


# Who can be asked ---------------------------------------------------------------------------


def _of_a_day(who: tuple) -> bool:
    return any(kind == "role" for slot in who for kind, _ in slot)


def _those(entry: tuple[str, str]) -> list[people.Person]:
    kind, name = entry
    rules = agreed.table()
    return [p for p in people.every() if who_may.fold(name) in rules.counts(p.titles)] if kind == "title" else [p for p in people.every() if p.id == name] or people.called(name) if kind == "person" else []


def behind(who: tuple) -> str:
    """The people behind titles, by name; "" where a role is among them, since that takes a day, or where they are named already."""
    if _of_a_day(who) or all(kind == "person" for slot in who for kind, _ in slot):
        return ""
    return listed(dict.fromkeys(p.name for slot in who for n in slot for p in _those(n)))


def lacking(who: tuple) -> list[str]:
    """Who is wanted and cannot be asked, in sentences."""
    out = []
    for kind, name in dict.fromkeys(n for slot in who for n in slot):
        found = _those((kind, name))
        if kind == "title" and not found:
            out.append(f"Nobody has the title {name}.")
        elif kind == "person" and not found:
            out.append(f"{name} isn't written down, so there is no way to ask them.")
        out += [f"There is no way to reach {p.name}." for p in found if not p.ways]
    return list(dict.fromkeys(out))


def _enough(rule: who_may.Rule, yes) -> bool | None:
    """Whether those who can be reached are enough for the yeses it takes; None where that hangs on a day."""
    from .asking import Look

    if _of_a_day(rule.who):
        return None
    slots = [{p.id: p for n in slot for p in _those(n)} for slot in rule.who]
    able = [{i for i, p in slot.items() if p.ways} for slot in slots]
    everyone = set().union(*slots)
    if yes == "all":
        return all(slots) and everyone == set().union(*able)
    seats = able if yes == "each" else [set().union(*able)] * yes
    return Look(rule, [], seats, {}).filled(set().union(*able)) >= len(seats)


def _comes_after(rule: who_may.Rule, yes, step: bool) -> list[Next]:
    """What happens when nobody answers, as kit.asking does it."""
    if not agreed.begun():
        return []
    now = [p for slot in rule.who for n in slot for p in _those(n) if p.ways]
    day, at_once = _of_a_day(rule.who), _enough(rule, yes) is False
    unanswered = lambda long, still="": f"{long} after the last was asked" if rule.in_turn and step and not out else f"{still}no answer in {long}"  # each has their time first
    out = []
    for after in rule.no_answer:
        when = "right away" if at_once else unanswered(plainly.long(after.after))
        if after.way:
            has = [p for p in now if not p.at_once and (len(p.ways) > 1 if after.way == "next" else after.way in p.ways[1:])]
            other = "another way" if after.way == "next" else f"by {WAYS.get(after.way) or plainly.place(after.way)}"
            if day or has:
                out.append(Next(when, f"They are asked again, {other}", [] if day or len(has) == len({p.id for p in now}) else [f"Only {listed(dict.fromkeys(p.name for p in has))} has one." if len({p.id for p in has}) == 1 else f"Only {listed(dict.fromkeys(p.name for p in has))} have one."]))
                at_once = False
            else:
                out.append(Next(when, f"They would be asked again, {other}", ["But nobody has one."], "stopped"))
                at_once = True
            continue
        day, now = _of_a_day(after.who), [p for slot in after.who for n in slot for p in _those(n) if p.ways]
        lacks = lacking(after.who)
        does = "finds out" if after.to == "find out" else "is asked"
        if day or now:
            out.append(Next(when, f"{capital(plainly.among(after.who))} {does}", [*filter(None, [behind(after.who)]), *lacks, *(["Their word is an answer, and no yes."] if after.to == "find out" and step else [])]))
            at_once = False
        else:
            out.append(Next(when, f"{capital(plainly.among(after.who))} would be asked", lacks, "stopped"))
            at_once = True
    told = next((p for p in agreed.those_who("settle") if p.ways), None)
    when = "right away" if at_once else unanswered(plainly.long(rule.no_answer[-1].after if rule.no_answer else who_may.ALONE), "still " if rule.no_answer else "")
    out.append(Next(when, f"The agent tells {told.name}, once" if told else "Then it waits", [*(["They may settle it. Until then it waits."] if told and step else ["Until it is given, it waits."] if told else ["Nobody who may settle it can be reached."]), *([WAITS] if step else [])], "next"))
    return out


# What is on the pictures ---------------------------------------------------------------------


def note() -> str:
    """What has to be known before the rest is read; "" when there is nothing."""
    if not people.any_here():
        return "Nobody is written down yet, so the agent asks whoever it talks to, and doesn't check who says yes."
    if not agreed.begun():
        return "There is no admin yet, so nobody's title counts yet."
    return "Something was changed that nobody has said yes to yet. What is shown is what counts until then." if agreed.changes() else ""


def everybody() -> tuple[list[tuple[str, str, str]], int]:
    """Each person: name, titles, and how they are reached ("" for no way); and how many more there are."""
    rules, here = agreed.table(), people.every()
    named = {p.id for f in flows.every().values() if not f.problems for r in [*(plainly.rule_of(f, s) for s in f.steps.values()), plainly.giver(f)] if r for n in who_may.named(r) if n[0] == "person" for p in _those(n)}
    named |= {p.id for who in rules.may.values() for slot in who for n in slot if n[0] == "person" for p in _those(n)}
    titled = [p for p in here if p.titles]
    rest = [p for p in here if not p.titles]
    shown = rest if len(rest) <= FEW else [p for p in rest if p.id in named]
    out = []
    for p in [*titled, *shown]:
        counts = sorted(rules.counts(p.titles) - {who_may.fold(t) for t in p.titles})
        out.append((p.name, listed(p.titles) + (f" (counts as {listed(counts)})" if counts else ""), ways(p)))
    return out, len(rest) - len(shown)


def rights() -> list[tuple[str, list[str], bool]]:
    """Who, what they may do, and whether somebody can do it. Those with the same rights are said once."""
    rules, out = agreed.table(), {}
    for action, does in DOES.items():
        whose = rules.whose(action)
        if action == "approve" and rules.approve and rules.approve.yes != 1:
            does += f": {plainly.who_says_yes(rules.approve)}"
        out.setdefault(whose or action, []).append(does)
    rows = []
    for whose, does in out.items():
        if isinstance(whose, str):
            rows.append((UNNAMED[whose], does, False))
            continue
        names, some = behind(whose), any(_those(n) for slot in whose for n in slot)
        rows.append((capital(plainly.among(whose)) + (f": {names}" if names else "") + ("" if some else f". {' '.join(lacking(whose))}"), does, some))
    return rows


def requests() -> list[tuple[str, str, bool]]:
    """What somebody may ask the agent for: the thing, whose it is with what comes then, and whether anybody can."""
    rules = agreed.table()
    then = lambda what: "The agent does it, and tells the owner." if what != "propose" else "The owner has to say yes before it's done."
    rows = []
    for action, what in rules.then.items():
        if action in rules.asked:
            rows.append((capital(action), f"{capital(plainly.who_says_yes(rules.asked[action]))}. {then(what)}" + "".join(f" {line}" for line in lacking(rules.asked[action].who)), not lacking(rules.asked[action].who)))
        else:
            whose = rules.whose(action)
            rows.append((capital(action), f"{capital(plainly.among(whose))}. {then(what)}" + "".join(f" {line}" for line in lacking(whose) if line.startswith("Nobody")), any(_those(n) for slot in whose for n in slot)))
    rows += [(capital(str(r.get("about", ""))), f"{capital(str(r.get('who', '')))}. {then(r.get('then'))}", True) for r in notify.rules()]
    return [*rows, ("Anything else" if rows else "Anything", "Only the owner, who set the agent up. What anybody else asks for is told to the owner, and not done.", True)]


def questions() -> list[Asked]:
    """Every question the flows and the church's own table put to people. What is asked the same way stands together, and
    a question that several flows have is there once."""
    groups: dict[tuple, dict[str, list[str]]] = {}
    broken = {f.name for f in overview.broken()}
    for flow in flows.every().values():
        if flow.name in broken:
            continue
        if flow.ask:
            asks = f"What {'is' if len(flow.ask) == 1 else 'are'} {listed(plainly._asked(flow))}?"
            groups.setdefault((plainly.giver(flow), False), {}).setdefault(asks, []).append(flow.title)
        for step in flows.order(flow):
            if step.is_yes:
                title = capital(flow.action) if flow.action else " ".join(filter(None, [plainly._said(flow, step)[0], plainly._more(step)]))
                groups.setdefault((plainly.rule_of(flow, step), True), {}).setdefault(title, []).append("when it comes up" if flow.action else flow.title)
    out = []
    for (rule, step), asked in groups.items():
        them = [(title, list(dict.fromkeys(where))) for title, where in asked.items()]
        if rule is None:
            out.append(Asked(them, ["whoever the agent asks " + ("says yes" if step else "gives this")], [], [Next("no answer", "Then it waits", [WAITS] if step else [], "next")]))
            continue
        yes = rule.yes if step else 1
        turn = "" if not rule.in_turn else "one after the other" + (f", {plainly.long(rule.in_turn)} each" if rule.in_turn is not True else "")
        lacks = lacking(rule.who) if people.any_here() else []
        if not lacks and people.any_here() and _enough(rule, yes) is False:
            lacks = ["There aren't enough people who can say yes to this."]
        out.append(Asked(them, list(filter(None, [plainly.who_says_yes(rule) if step else plainly.among(rule.who), behind(rule.who), turn])), lacks, _comes_after(rule, yes, step)))
    return out


def unknown() -> str:
    """The flows whose questions cannot be told, in a sentence."""
    broken = [f"\u201c{f.title}\u201d" for f in overview.broken()]
    return f"What {listed(broken)} ask{'s' if len(broken) == 1 else ''} isn't here, since there is a mistake in {'its file' if len(broken) == 1 else 'their files'}." if broken else ""


def alone() -> list[tuple[str, str]]:
    """What the agent looks up itself and asks nobody, and what goes out though nobody said yes to it: each with its flow."""
    out, broken = [], {f.name for f in overview.broken()}
    for flow in flows.every().values():
        if flow.name in broken:
            continue
        checks = [plainly._checks(s) or "something it was told to look up" for s in flow.steps.values() if s.by_agent]
        said = [*([f"The agent checks this itself: {'; '.join(checks)}."] if checks else []), *filter(None, [plainly.unasked(flow)])]
        out += [(flow.title, " ".join(said))] if said else []
    return out


# Drawing them -----------------------------------------------------------------------------------


def _head(sheet: picture.Sheet, text: str, under: str = "") -> None:
    sheet.y += 40
    sheet.para(text, 42, bold=True)
    if under:
        sheet.para(under, 30, FAINT)
    sheet.y += 18


def _card(sheet: picture.Sheet, write) -> None:
    top = sheet.y
    trial = picture.Sheet()
    trial.y = top + 20
    write(trial)
    sheet.box((EDGE, top, picture.WIDTH - EDGE, trial.y + 18), "agent", edge="#9aa1a8", thick=3)
    sheet.y = top + 20
    write(sheet)
    sheet.y = trial.y + 18


def _pair(paper: picture.Sheet, left: str, right: str, colour: str = INK, first: str = INK) -> None:
    """Two things side by side, each on as many lines as it takes."""
    x, wide, y = EDGE + 28, 390, paper.y
    paper.para(left, 30, first, bold=True, x=x, width=wide, lead=1.26)
    low, paper.y = paper.y, y
    paper.para(right, 30, colour, x=x + wide + 24, width=picture.WIDTH - EDGE - 28 - x - wide - 24, lead=1.26)
    paper.y = max(low, paper.y)


def _begin(title: str) -> picture.Sheet:
    sheet = picture.Sheet()
    sheet.para(title, 48, bold=True)
    if said := note():
        sheet.y += 10
        sheet.para(said, 31, ORANGE)
    return sheet


def who_is_who() -> Image.Image:
    sheet = _begin(f"Who's who at {settings()['church']['name']}")
    sheet.y += 24
    known, more = everybody()
    for name, titles, reached in known:
        def write(paper):
            _pair(paper, name, titles or "no title", INK if titles else FAINT)
            paper.para(f"Reached by {reached}" if reached else "There is no way to reach them yet", 29, FAINT if reached else RED, x=EDGE + 28, width=picture.WIDTH - 2 * EDGE - 56)

        _card(sheet, write)
        sheet.y += 14
    if more:
        sheet.para(f"and {more} more with no title", 30, FAINT)

    def rows(lines):
        def write(paper):
            for n, (left, right, some) in enumerate(lines):
                paper.y += 20 if n else 0
                _pair(paper, left, right, first=INK if some else RED)
        return write

    _head(sheet, "Who may do what")
    _card(sheet, rows([(who, "\n".join(map(capital, does)), some) for who, does, some in rights()]))
    _head(sheet, "Who may ask the agent for what")
    _card(sheet, rows(requests()))
    return sheet.done()


def _box(sheet: picture.Sheet, look: str, lines: list[tuple[str, bool]]) -> None:
    """A box as wide as the page, with lines in the middle: the text, and whether it is a name or what stands below one."""
    middle, wide = picture.WIDTH / 2, picture.WIDTH - 2 * EDGE - 150
    ready = [(part, bold) for text, bold in lines for part in picture.wrap(text, picture.font(34 if bold else 29, bold), wide)]
    tall = sum(42 if bold else 36 for _, bold in ready) + 36
    sheet.box((EDGE + 30, sheet.y, picture.WIDTH - EDGE - 30, sheet.y + tall), look, round_=look in ("you", "to come"), dashed=look == "next", thick=picture.THICK.get(look, 2))
    y = sheet.y + 18
    for text, bold in ready:
        sheet.words(middle, y + (21 if bold else 17), text, 34 if bold else 29, picture.FILLS[look][2 if bold else 3], bold, "mm")
        y += 42 if bold else 36
    sheet.y += tall


def who_is_asked() -> Image.Image:
    sheet = _begin(f"Who gets asked what at {settings()['church']['name']}")
    sheet.y += 8
    sheet.para("Green is asked first. The orange line shows what happens when nobody answers." + (" One clear no stops it until it's settled." if agreed.begun() else ""), 31, FAINT)
    sheet.y += 34
    for one in questions():
        lines = []
        for title, where in one.questions:
            lines += [(title, True), ("; ".join(where), False)]
        for line in one.lacks:
            sheet.para(line, 30, RED, x=EDGE + 30, width=picture.WIDTH - 2 * EDGE - 60)
        sheet.y += 10 if one.lacks else 0
        _box(sheet, "you", [*lines, (capital(one.who[0]), True), *((w, False) for w in one.who[1:])])
        for after in one.after:
            middle = picture.WIDTH / 2
            sheet.line([(middle, sheet.y), (middle, sheet.y + 58)], ORANGE, dashed=True)
            sheet.head(middle, sheet.y + 72, colour=ORANGE)
            sheet.words(middle + 24, sheet.y + 34, after.when, 28, ORANGE, anchor="lm")
            sheet.y += 75
            _box(sheet, after.look, [(after.title, True), *((u, False) for u in after.under)])
        sheet.y += 56
    if said := unknown():
        sheet.para(said, 31, RED)
        sheet.y += 40
    if not questions():
        sheet.para("None of the flows asks anybody anything.", 31)
    if rest := alone():
        sheet.y -= 30
        _head(sheet, "Where nobody is asked")

        def write(paper):
            for n, (flow, said) in enumerate(rest):
                paper.y += 20 if n else 0
                _pair(paper, flow, said)

        _card(sheet, write)
    return sheet.done()


# The same in words --------------------------------------------------------------------------------


def words_who() -> str:
    known, more = everybody()
    out = [f"Who's who at {settings()['church']['name']}", *filter(None, [note()]), ""]
    out += [f"{name}: {titles or 'no title'}. {f'Reached by {reached}.' if reached else 'There is no way to reach them yet.'}" for name, titles, reached in known]
    out += [f"And {more} more with no title."] if more else []
    out += ["", "Who may do what", *(f"{who}. They may {'; '.join(does)}." if some else f"{capital('; '.join(does))}: {who[:1].lower()}{who[1:].rstrip('.')}." for who, does, some in rights())]
    out += ["", "Who may ask the agent for what", *(f"{what}: {whose}" for what, whose, _ in requests())]
    return "\n".join(out)


def words_asked() -> str:
    out = [f"Who gets asked what at {settings()['church']['name']}", *filter(None, [note()]), ""]
    for one in questions():
        out += [f"{title} ({'; '.join(where)})" for title, where in one.questions]
        out.append(" ".join(f"{capital(w)}." for w in one.who) + (f" {' '.join(one.lacks)}" if one.lacks else ""))
        for after in one.after:
            out.append(" ".join([f"{capital(after.when)}: {after.title}.", *(f"{u.rstrip('.')}." for u in after.under)]))
        out.append("")
    if said := unknown():
        out += [said, ""]
    if rest := alone():
        out += ["Where nobody is asked", *(f"{flow}: {said}" for flow, said in rest)]
    return "\n".join(out).strip()


def to_mend() -> list[str]:
    """What the agent should bring up: somebody who is asked and cannot be reached, and what nobody is named for."""
    out = [line for one in questions() for line in (*one.lacks, *(u for a in one.after if a.look == "stopped" or a.look == "to come" for u in a.under if u.startswith(("Nobody has", "There is no way")) or "isn't written down" in u))]
    out += [f"{capital('; '.join(does))}: {who[:1].lower()}{who[1:].rstrip('.')}." for who, does, some in rights() if not some]
    out += [f"{what}: {whose}" for what, whose, some in requests() if not some]
    return list(dict.fromkeys(out)) if people.any_here() else []


def before_it_goes_out(what: str = "") -> str:
    """Who has to say yes before something goes out, in sentences that can be sent. `what`: a sermon, a clip, a type of the church's, or a flow."""
    known = {n: f for n, f in flows.every().items() if not f.action and n not in {b.name for b in overview.broken()}}
    asked = who_may.fold(what).removeprefix("a ").removeprefix("the ")
    kinds = {k: t.title.casefold() for k, t in contracts.types().items()}
    kind = next((k for k, title in kinds.items() if asked and (asked.rstrip("s") in (k, title) or k == "service" and asked in ("bulletin", "slides"))), "")
    chosen = [known[asked]] if asked in known else [f for f in known.values() if not asked or f.on == kind]
    if asked and not chosen:
        return f"No flow here works on {what!r}. The flows: {', '.join(known)}."
    out = []
    for flow in chosen:
        yes = [s for s in flows.order(flow) if s.is_yes]
        one = "it" if flow.on == "church" else contracts.one(flow.on)
        if not yes:
            if said := plainly.unasked(flow):
                out.append(f"{flow.title}: nobody is asked. {said}")
            continue
        groups: dict = {}
        for step in yes:
            groups.setdefault(plainly.rule_of(flow, step), []).append(f"\u201c{plainly._said(flow, step)[0]}\u201d")
        said = []
        for rule, questions_ in groups.items():
            names = behind(rule.who) if rule else ""
            who = plainly.who_says_yes(rule) if rule else "whoever the agent asks says yes"
            said.append(f"{who}{plainly.times(len(questions_))}{f' ({names})' if names else ''}: {listed(questions_)}")
        out.append(f"{flow.title}: before {one} goes on, {'; and '.join(said)}." + (f" {plainly.unasked(flow)}" if plainly.unasked(flow) else ""))
    end = "One clear no stops it, and no answer is never a yes." if agreed.begun() else WAITS
    return "\n".join([*out, end]) if out else "Nothing here goes out, and nobody is asked for a yes."
