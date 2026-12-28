"""Asking at a pause, and for what is missing: whom, by which way, in what order, and what they said.

`who` in a flow (kit.who_may), or the church's table, says whom to ask. This works out who that is
for one sermon on one day, who is to be asked now, and when what was answered is enough. The kit
sends nothing: the agent asks, and says here whom it asked and what came back, in their own words.

A yes counts from somebody whose title, role or name the step asks for, by a way that is written
down for them. What somebody said plainly, a yes or a no, stands until they plainly say the other. One clear no holds the step, also where one yes is enough, until whoever gave it
says yes, what was asked about changes and is asked afresh, or somebody who may settles it.
Somebody sent to find out brings an answer, and no yes. Silence is never a yes.

What was asked and answered is kept with the work on the sermon, and in its history once that is
done: whom, when, by which way and their words, and never an address. Where the church keeps its
people or its orders of service on one machine, a person stands there as letters that say nothing.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone

from . import agreed, contracts, history, people, progress, records, services, who_may
from .people import KIND, Person
from .text import slugify
from .who_may import Rule, fold

MISSING = "(missing)"  # where the work keeps whom it asked for what is missing: no step can be called this
SAID = ("yes", "no", "unclear", "found", "settled")
KEPT = ("answers", "asked_of", "earlier")  # what goes on into the sermon's history


@dataclass
class Stage:
    """Those who are asked at one time: the first, then whoever comes when they do not answer."""

    number: int
    to: str
    folk: list[Person] = field(default_factory=list)
    lacks: list[str] = field(default_factory=list)  # who is wanted and cannot be asked, and what to do about it
    way: str = ""
    open: bool = False
    opens: datetime | None = None
    after: int = 0


@dataclass
class Look:
    """Where the asking for one step of one sermon stands."""

    rule: Rule
    stages: list[Stage]
    seats: list[set[str]]  # one for each yes that is needed: the ids of those who can give it
    entry: dict
    stopped: str = ""  # why nobody can be asked at all
    wanted: tuple[str, ...] = ()  # of what is missing: what is, now
    pending: bool = False  # somebody it asks was taken off, and that waits for a word: it is that word that is to be asked for

    def answers(self) -> dict[str, dict]:
        """The last thing each person said, by id."""
        return {name(a["by"]): a for a in self.entry.get("answers", ())}

    def plain(self) -> dict[str, dict]:
        """The last yes or no of each. Something unclear, or something they found out, takes neither back."""
        return {name(a["by"]): a for a in self.entry.get("answers", ()) if a["said"] in ("yes", "no")}

    def said(self, what: str) -> list[dict]:
        return [a for a in (self.plain() if what in ("yes", "no") else self.answers()).values() if a["said"] == what]

    @property
    def found(self) -> list[dict]:
        """What was answered about what is missing, while none of it has been put in: it is not asked for again meanwhile."""
        return [a for a in self.said("found") if a.get("of") == list(self.wanted)] if self.wanted else []

    @property
    def approvers(self) -> list[Person]:
        """Those whose yes counts now."""
        found = {p.id: p for s in self.stages if s.open and s.to == "approve" for p in s.folk}
        return list(found.values())

    def filled(self, yes: set[str]) -> int:
        """How many of the yeses that are needed these people give, each of them one."""
        taken: dict[int, str] = {}

        def seat(person: str, seen: set[int]) -> bool:
            for n, able in enumerate(self.seats):
                if person in able and n not in seen:
                    seen.add(n)
                    if n not in taken or seat(taken[n], seen):
                        taken[n] = person
                        return True
            return False

        return sum(seat(p, set()) for p in sorted(yes))

    @property
    def yeses(self) -> set[str]:
        return {name(a["by"]) for a in self.said("yes")} & {p.id for p in self.approvers}

    @property
    def held(self) -> list[dict]:
        return [] if self.settled else self.said("no")

    @property
    def settled(self) -> dict | None:
        """Somebody who may has settled it, and nobody has said no since."""
        given = self.entry.get("answers") or []
        last = next((n for n in range(len(given) - 1, -1, -1) if given[n]["said"] in ("settled", "no")), None)
        return given[last] if last is not None and given[last]["said"] == "settled" else None

    @property
    def enough(self) -> bool:
        return bool(self.settled) or not self.held and self.filled(self.yeses) >= len(self.seats)


# Who somebody is in what is kept ---------------------------------------------------------------


def _sealed() -> bool:
    return "machine" in (contracts.kept(KIND), contracts.kept("service"))


def kept_as(person: Person) -> dict:
    """Somebody as the work on a sermon may name them."""
    if _sealed():
        return {"by": records.sealed(f"{KIND}/{person.id}")}
    return {"by": person.id, "name": person.name or person.id}


def name(kept: str) -> str:
    """The id of somebody who was kept as letters, where they are written down here."""
    if not kept.startswith(f"{KIND}/"):
        return kept
    return next((i for i in dict.fromkeys((*(r["id"] for r in people.all_records()), *agreed.ids())) if records.sealed(f"{KIND}/{i}") == kept), kept)


def _called(entry: dict) -> str:
    """Somebody in a sentence: by name, also when they are no longer written down."""
    if entry.get("name"):
        return entry["name"]
    found = people.by_id(name(entry["by"]))
    return found.name if found and found.name else "somebody who is not written down here"


def signed(entries: list[dict]) -> str:
    """Who said yes, as the pause keeps it."""
    if not entries:
        return ""
    if _sealed():
        found = [people.by_id(name(e["by"])) for e in entries]
        return " and ".join(f"{'an' if (p.titles[0] if p and p.titles else 'person')[0] in 'aeiou' else 'a'} {p.titles[0] if p and p.titles else 'person'}" for p in found)
    names = [_called(e) for e in entries]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


# Who does what that day ----------------------------------------------------------------------


def _services(record: dict) -> list[dict]:
    """The orders of service of its day. For a run of a flow for the church as a whole: of the next day there is one."""
    if records.kind_of(record) == "service":
        return [record]
    if records.is_run(record):
        from . import days

        today = days.now().date().isoformat()
        coming = [r for r in records.every(include_hidden=False, on="service") if (r.get("date") or "") >= today]
        first = min((r["date"] for r in coming), default="")
        return [r for r in coming if r["date"] == first]
    return records.on_date("service", _sermon(record).get("date") or "")


def _sermon(record: dict) -> dict:
    if records.kind_of(record) == "clip":
        from . import clips

        return clips.sermon_of(record) or record
    return record


def on_the_day(role: str, record: dict) -> list[str]:
    """The names of those who have a role that day, as they are written there. The preacher is the
    sermon's speaker; every other role is as `serving` calls it."""
    found: list[str] = []
    held = _services(record)
    if fold(role) in ("preacher", "speaker"):
        if speaker := _sermon(record).get("speaker"):
            return [speaker]
        if records.is_run(record) and held:
            found = [r["speaker"] for r in records.on_date(contracts.SERMON, held[0]["date"]) if r.get("speaker")]
        found = found or [line["led_by"] for s in held for line in services.sermons(s) if line.get("led_by")]
    if not found:
        found = [n for s in held for line in s.get("serving") or () if fold(line.get("role", "")) == fold(role) for n in line.get("names", ())]
    return list(dict.fromkeys(found))


def _folk(who: tuple, record: dict, everybody: list[Person], rules: who_may.Table) -> tuple[list[list[Person]], list[str], list[Person]]:
    """For each entry of `who`, those who are meant; what is wanted and cannot be asked, in words; and those of them who are meant and have no way."""
    out, lacks, mute = [], [], {}
    gone = agreed.taken_off()
    for slot in who:
        mine: dict[str, Person] = {}
        for kind, said in slot:
            if kind == "title":
                found = [p for p in (*everybody, *gone) if fold(said) in rules.counts(p.titles)]
                if not found:
                    lacks.append(f"nobody has the title {said}")
            elif kind == "person":
                found = [p for p in (*everybody, *gone) if p.id == said or not p.record and p.id == slugify(said)] or people.called(said, everybody)
                if not found:
                    lacks.append(f"{said} is not written down: uv run kit people add \"{said}\"")
            else:
                found, names = [], on_the_day(said, record)
                if not names:
                    lacks.append(f"nobody has the role {said} that day")
                for each in names:
                    match = people.called(each, everybody)
                    if len(match) == 1:
                        found += match
                    else:
                        lacks.append(f"{each} has the role {said} that day, and " + (f"{len(match)} people go by that name" if match else f"is not written down by that name: uv run kit people add \"{each}\", or --also \"{each}\" on whoever it is"))
            for p in found:
                if not p.reach and p.record and agreed.is_owner(p):
                    p = replace(p, reach=((agreed.CHAT, ""),))
                if p.reach:
                    mine[p.id] = p
                else:
                    mute[p.id] = p
                    lacks.append(f"no way to reach {p.name or p.id} is written down, or none that was agreed to" if p.record else
                                 f"{p.id} was taken off, and nobody who may has said yes to that, so they are still counted: {agreed.HOW}")
        out.append(list(mine.values()))
    return out, list(dict.fromkeys(lacks)), list(mute.values())


# Where it stands ---------------------------------------------------------------------------------


def _now() -> datetime:
    return datetime.now(timezone.utc)


def rule_of(flow, step) -> Rule | None:
    """Whom a pause asks: what its step says, or the church's table for all of them. With `step`
    None, whom the flow asks for what is missing."""
    if step is None:
        return flow.missing or agreed.table().missing
    return step.rule or agreed.table().approve


def look(flow, step, record: dict) -> Look | None:
    """Where the asking stands. None where the church has nobody written down, or names nobody for
    this: it is then passed as it always was."""
    if step is not None and step.by_agent or not people.any_here() and not agreed.begun():
        return None
    rule = rule_of(flow, step)
    if rule is None:
        return None
    entry = progress.steps(record, flow.name).get(step.id if step else MISSING) or {}
    if astray := agreed.misplaced():
        return Look(rule, [], [set()], entry, astray)
    if not people.any_here():
        return Look(rule, [], [set()], entry, f"that is not known here. {agreed.elsewhere()}")
    if not agreed.begun():
        return Look(rule, [], [set()], entry, "the church has no admin yet, so nobody's titles count: uv run kit people admin NAME makes somebody who is written down the first")
    everybody, rules = people.every(), agreed.table()
    slots, lacks, mute = _folk(rule.who, record, everybody, rules)
    first = list({p.id: p for slot in slots for p in slot}.values())
    rule_yes = 1 if step is None else rule.yes
    if rule_yes == "all":  # everybody there was when the question was put, and is still
        counted = {name(i) for i in entry.get("of", ())} or {p.id for p in (*first, *mute)}
        first = [p for p in first if p.id in counted]
        seats = [{p.id} for p in first] + [set() for p in mute if p.id in counted]  # one who cannot be asked is missing from everybody
        if not all(slots) and not mute:  # a title or a role that nobody has
            seats.append(set())
    elif rule_yes == "each":
        seats = [{p.id for p in slot} for slot in slots]
    else:
        seats = [{p.id for p in first} for _ in range(rule_yes)]
    stages = [Stage(0, "approve", first, lacks, open=True)]
    out = Look(rule, stages, seats or [set()], entry, wanted=() if step else _wanted(flow, record), pending=any(not p.record for p in mute))
    for number, after in enumerate(rule.no_answer, 1):
        before = stages[-1]
        stage = Stage(number, after.to, way=after.way, after=after.after)
        if after.way:
            stage.folk = [p for p in before.folk if p.id not in out.plain() and out.answers().get(p.id, {}).get("said", "unclear") == "unclear"]
        else:
            found, stage.lacks, _ = _folk(after.who, record, everybody, rules)
            stage.folk = list({p.id: p for slot in found for p in slot}.values())
        if before.open:
            asks = _times([a for a in entry.get("asked_of", ()) if a.get("stage") == before.number])
            # Nobody there to be asked, or not enough of them ever to be enough: the next at once.
            able = {p.id for p in before.folk} if before.to != "approve" else {p.id for p in out.approvers}
            # Asked again by another way, and none of them has one that was not used: there is nothing to wait for.
            spent = bool(before.way) and not asks and not any(_left(p, before, entry) for p in before.folk)
            hopeless = (not before.folk or spent or before.to == "approve" and out.filled(able) < len(out.seats)) and not (out.pending and before.number == 0)
            turns = number == 1 and rule.in_turn and not isinstance(rule.in_turn, bool)  # each has their time first
            waits = turns and len({a["by"] for a in entry.get("asked_of", ()) if a.get("stage") == 0}) < len(before.folk)
            if hopeless:
                stage.open = True
            elif asks and not waits:
                stage.opens = max(asks) + timedelta(seconds=after.after)
                stage.open = _now() >= stage.opens
        stages.append(stage)
        if stage.open and stage.to == "approve":  # their yes can stand in for one that does not come
            for seat in out.seats:
                seat |= {p.id for p in stage.folk}
    return out


def _wanted(flow, record: dict) -> tuple[str, ...]:
    from . import flows

    return tuple(w["piece"] for w in flows.to_ask(flow, record))


def _times(asks: list[dict]) -> list[datetime]:
    """When these were asked: those that were sent; or, where none could be, when that was tried."""
    return [datetime.fromisoformat(a["at"]) for a in ([a for a in asks if "failed" not in a] or asks)]


def _left(p: Person, stage: Stage, entry: dict) -> list[str]:
    """The ways by which somebody can still be asked at a stage. All of them at the same time where that is how they are asked."""
    asked = [a for a in entry.get("asked_of") or () if name(a["by"]) == p.id and a.get("to") != "told"]
    used = {a["way"] for a in asked if stage.way or a.get("stage") == stage.number}
    return [w for w in p.ways if w not in used and (stage.way in ("", "next") or w == stage.way)]


def to_ask(it: Look) -> list[tuple[Person, Stage, list[str]]]:
    """Whom to ask now, each with the ways to try; or, for somebody who is asked by all of theirs at once, those that are left to send by."""
    if it.stopped or it.enough or it.held or it.found:
        return []
    out, given, plain = [], it.answers(), it.plain()
    asked = it.entry.get("asked_of") or []
    clear = lambda p: p.id in plain or given.get(p.id, {}).get("said") == "found"
    done = it.filled(it.yeses)
    for stage in it.stages:
        if not stage.open:
            continue
        here = [a for a in asked if a.get("stage") == stage.number]
        sent = {name(a["by"]) for a in here if "failed" not in a}
        # Somebody whose question is not sent yet by every way that it is to go by; and one whom no try has reached.
        in_chat = {name(a["by"]) for a in here if a["way"] == agreed.CHAT and "failed" not in a}  # they were asked where they are talking with the agent: that is enough
        partly = [p for p in stage.folk if not clear(p) and p.id not in in_chat and (p.id in sent and p.at_once or p.id not in sent and any(name(a["by"]) == p.id for a in here)) and _left(p, stage, it.entry)]
        mine = {name(a["by"]) for a in here} - {p.id for p in partly}
        before = {name(a["by"]) for a in asked}
        wanted = [p for p in stage.folk if p.id not in mine and p not in partly and not clear(p) and (stage.way or p.id not in before)
                  and (stage.to != "approve" or it.filled({*it.yeses, p.id}) > done)]
        if stage.number == 0 and it.rule.in_turn and wanted:
            last = max(_times(here), default=None)
            answered = all(clear(p) for p in stage.folk if p.id in mine)
            long = it.rule.in_turn if not isinstance(it.rule.in_turn, bool) else None
            wanted = [] if partly else wanted[:1] if not mine or answered or long and _now() >= last + timedelta(seconds=long) else []
        out += [(p, stage, ways) for p in (*partly, *wanted) if (ways := _left(p, stage, it.entry))]
    return out


def stuck(it: Look, step=True) -> str:
    """Why nothing more can come of asking, or "". Then somebody who may settle it is told, once."""
    if it.stopped or it.enough or it.held or it.found or to_ask(it) or not all(s.open for s in it.stages):
        return ""
    able = {p.id for p in it.approvers}
    if it.pending and it.filled(able) < len(it.seats):
        return ""
    if it.filled(able) < len(it.seats):
        lacks = [line for s in it.stages for line in s.lacks]
        if step is None:
            return "nobody can be asked for what is missing: " + "; ".join(lacks)
        return "it cannot be met as it is written: " + ("; ".join(lacks) or f"{len(it.seats)} different people have to say yes, and there are {it.filled(able)} who can")
    if asks := _times([a for a in it.entry.get("asked_of", ()) if a.get("stage") is not None]):
        if _now() >= max(asks) + timedelta(seconds=it.stages[-1].after or who_may.ALONE):
            return "everybody was asked, and " + ("not enough have answered" if it.yeses else "nobody has answered")
    return ""


def told(it: Look) -> bool:
    return any(a.get("to") == "told" for a in it.entry.get("asked_of", ()))


# Saying it ----------------------------------------------------------------------------------------


def ago(at: str) -> str:
    gone = max(0, int((_now() - datetime.fromisoformat(at)).total_seconds()))
    for size, word in ((86400, "day"), (3600, "hour"), (60, "minute")):
        if gone >= size:
            return f"{gone // size} {word}{'s' if gone // size != 1 else ''} ago"
    return "just now"


def when(moment: datetime) -> str:
    from .settings import settings

    from zoneinfo import ZoneInfo

    return f"{moment.astimezone(ZoneInfo(settings()['church']['timezone'])):%A %H:%M}"


def why(p: Person, stage: Stage, it: Look, record: dict) -> str:
    """What somebody is asked as: "elder", "media that day"."""
    who = it.rule.who if stage.number == 0 else it.rule.no_answer[stage.number - 1].who
    rules = agreed.table()
    out = []
    for kind, said in (n for slot in who for n in slot):
        if kind == "title" and fold(said) in rules.counts(p.titles):
            out.append(said)
        elif kind == "role" and any(p.id in {q.id for q in people.called(n)} for n in on_the_day(said, record)):
            out.append(f"{said} that day")
    return ", ".join(dict.fromkeys(out))


def _names(folk: list[str]) -> str:
    return folk[0] if len(folk) == 1 else ", ".join(folk[:-1]) + " and " + folk[-1]


def lines(flow, step, record: dict, typed: str) -> list[str]:
    """What `kit next` says under a pause, or under what is missing: whom to ask now and how, who was asked, and what they said."""
    if (it := look(flow, step, record)) is None:
        return []
    ref = records.ref(record)
    spot = f"{ref} {typed}" if step else f"{ref} --missing"
    if it.stopped:
        return [f"whom to ask: {it.stopped}"]
    out = [who_may.asks(it.rule) + "."] if step else []
    given = it.answers()
    for a in sorted({id(a): a for a in (*it.plain().values(), *given.values())}.values(), key=lambda a: a["at"]):
        said = {"yes": "said yes", "no": "said no", "unclear": "answered, and it is not clear", "found": "found out" if step else "answered", "settled": "settled it"}[a["said"]]
        out.append(f"{_called(a)} {said}, by {a['way']}, {ago(a['at'])}: \"{a['words']}\"" + (". That is no yes" if a["said"] == "found" and step else ""))
    if it.held:
        yes = [f"{_called(a)} (by {a['way']})" for a in it.said("yes")]
        out.append("A no holds it. It goes on when " + _names(list(dict.fromkeys(_called(a) for a in it.held))) + " says yes after all, when what was asked about is changed and asked afresh, or when it is settled by "
                   + f"{agreed.whom_for('settle')}: uv run kit answer {spot} settled --by WHO --way WAY --words \"...\"")
        if yes:
            out.append(f"Tell {_names(yes)}, who said yes, that it is held.")
        return out
    if it.found:
        return [*out, "Put in what they gave: the commands are above. When something is still missing then, it is asked for again."]
    if it.enough:  # by a change of whom it asks, or of who is one of them, and not by an answer
        return [*out, f"That is enough now: uv run kit pass {spot} --by {next(iter(sorted(it.yeses)), 'WHO')}"]
    for p in {p.id: p for s in it.stages for p in s.folk}.values():
        asks = [a for a in it.entry.get("asked_of", ()) if name(a["by"]) == p.id and a.get("to") != "told"]
        if asks and p.id not in it.plain() and given.get(p.id, {}).get("said") != "found":
            sent, failed = [a for a in asks if "failed" not in a], [a for a in asks if "failed" in a]
            rest = [w for w in p.ways if w not in {a["way"] for a in asks}]
            if sent:
                by = _names(list(dict.fromkeys(a["way"] for a in sent))) if p.at_once else sent[-1]["way"]
                out.append(f"asked {p.name or p.id} by {by} {ago(sent[-1]['at'])}" + (", no answer yet" + (f". They can be reached by {', and by '.join(rest)} too" if rest and not p.at_once else "") if p.id not in given else ""))
            out += [f"it could not be sent to {p.name or p.id} by {a['way']}: {a['failed']}. " + ("What went by another way counts. " if sent else "" if rest else "They were reached by no way. ") + "Tell the church, so that this way is put right" for a in failed]
    now = to_ask(it)
    for stage in it.stages:
        out += [f"note: {line}" for line in stage.lacks if stage.open]
    for to in ("approve", "find out"):
        mine = [(p, s, w) for p, s, w in now if s.to == to]
        if not mine:
            continue
        head = "Ask now" if to == "approve" else "Send now, to find out (what they bring is an answer, and no yes)"
        out.append(f"{head}{', all at once' if len(mine) > 1 else ''}:")
        out += [f"  {p.name or p.id}{f' ({as_})' if (as_ := why(p, s, it, record)) else ''}: {IN_CHAT if agreed.is_owner(p) else ''}by {p.by_ways(ways)}{_before(p, ways)}" for p, s, ways in mine]
    if now:
        first, stage, ways = now[0]
        out += [f"how: uv run kit ask --at {spot}" if step else f"how: uv run kit ask --missing {ref}",
                *(f"when asked{f' by {w}' if first.at_once else ''}: uv run kit asked {spot} --of {first.id} --way {w}" for w in (ways if first.at_once else ways[:1])),
                *(["where one of them cannot be sent, the same with --failed \"why\": the others count"] if first.at_once else [])]
    if (now or it.entry.get("asked_of")) and not it.enough:
        some = now[0][0].id if now else "WHO"
        way = now[0][2][0] if now else "WAY"
        out.append(f"when answered: uv run kit answer {spot} {'yes' if step else 'found'} --by {some} --way {way} --words \"only what they really wrote\"" + (" (or no, unclear, found)" if step else " (or unclear)"))
    if coming := next((s for s in it.stages if not s.open and s.opens), None):
        whom = f"by {'their next way' if coming.way == 'next' else coming.way}" if coming.way else _names([p.name or p.id for p in coming.folk]) if coming.folk else ""
        out.append(f"if nobody answers, from {when(coming.opens)} on: {'ask again ' + whom if coming.way else ('ask ' if coming.to == 'approve' else 'send to find out: ') + (whom or 'whoever comes next')}")
    if (why_ := stuck(it, step)) and not told(it):
        admins = [p for p in agreed.those_who("settle") if p.ways]
        if admins:
            out.append(f"tell {admins[0].name or admins[0].id}, once, by {admins[0].ways[0]}: {why_}. {'They can settle it. ' if step else ''}Until then it waits. "
                       f"When told: uv run kit asked {spot} --of {admins[0].id} --way {admins[0].ways[0]} --told")
        else:
            out.append(f"{why_}, and nobody is written down who may settle it")
    elif why_:
        out.append(f"{why_}. That was told, and it waits" + (f" for: uv run kit answer {spot} settled --by WHO --way WAY --words \"...\"" if step else ""))
    return out


def _before(p: Person, ways: list[str]) -> str:
    """That somebody is still asked where they were, while nobody has said yes to where they are now."""
    old = [w for w in agreed.moved(p) if w in ways]
    return f" (by {' and '.join(old)} where it was before: that was changed, and nobody who may has said yes to it)" if old else ""


HEAR = ("Ask for what they say to it, in their own words, and not for \"a yes\". Whoever or whatever carries the question for you is asked for their words too: a yes to "
        "opening a file, or to being asked, is no yes to what is in it.\n\n"
        "**The question stands by itself.** Whoever reads it there, or carries it, knows nothing of what was said here. So it says who asks, and for which church; why it is asked; "
        "the thing itself; and what follows from a yes and from a no. At a pause the kit writes it so, whole.\n\n"
        "**A yes with a change in it** (\"yes, but make the title larger\") is no yes yet, and no no: write it down as unclear, make the change, show what is there then, and ask again.")


def alone(it: Look) -> bool:
    """Whether one person alone has a say in it: nobody else is asked, now or later, or may settle it."""
    return len({p.id for s in it.stages for p in s.folk} | {p.id for p in people.every() if agreed.may(p, "settle")}) == 1


def whom(it: Look, of: str = "") -> list[tuple[Person, Stage, list[str]]]:
    """Whom the question goes to now; or, where somebody is named, to them alone, also when they were asked already."""
    now = to_ask(it)
    if of:
        person = people.find(of, [p for s in it.stages for p in s.folk])
        now = [n for n in now if n[0].id == person.id] or [(person, next(s for s in reversed(it.stages) if any(p.id == person.id for p in s.folk)), person.ways)]
    return now


def how(flow, step, record: dict, typed: str, question: str, of: str = "") -> str:
    """The job for the agent: whom to ask, where, and by which way in. This prints addresses, and nothing keeps it."""
    if (it := look(flow, step, record)) is None:
        return ""
    if it.stopped:
        raise SystemExit(it.stopped)
    now = whom(it, of)
    if not now:
        raise SystemExit("Nobody is to be asked just now:\n" + "\n".join(f"  {line}" for line in lines(flow, step, record, typed)))
    finds = [n for n in now if n[1].to == "find out"]
    out = ["# Ask, and wait for the answer", "", question.strip(), "", HEAR, "", "## Whom"]
    for p, stage, ways in now:
        out += ["", f"**{p.name or p.id}**" + (f" ({as_})" if (as_ := why(p, stage, it, record)) else "") + (", to find it out: they bring back an answer, and no yes" if (p, stage, ways) in finds else "") + (". **By each of these, now:** it is one question, and their answer counts by whichever way it comes:" if p.at_once else ". By the first of these; by the next, where that one cannot be used or brings no answer:")]
        out += [f"{n}. {way}" + (f": {p.at(way)}" if p.at(way) else "") for n, way in enumerate(ways, 1)]
        out += [_or_in_chat(p)] if agreed.is_owner(p) else []
    out += ["", TAKE, "", "The addresses above are for this and nothing else: write them in no note, log, file or message.", "", *_ways([w for _, _, ways in now for w in ways], "ask")]
    spot = f"{records.ref(record)} {typed}" if step else f"{records.ref(record)} --missing"
    out += ["", "## Afterwards", "", f"For each one you asked, and for each way you asked them by: uv run kit asked {spot} --of WHO --way WAY",
            "Where a way could not be sent by: the same with --failed \"why\", in a few words and with no address. The other ways count.",
            f"When an answer comes: uv run kit answer {spot} {'yes' if step else 'found'} --by WHO --way WAY --words \"their own words\"" + (" (or no, unclear, found)" if step else " (or unclear), and put in what they gave with `uv run kit set`"), WORDS]
    return "\n".join(out)


IN_CHAT = "in your chat, if you are talking with them now, and that is enough; or else "


def _or_in_chat(person: Person) -> str:
    return (f"\n**If you are talking with {person.name} in your own chat now, ask there, and by no other way.** Show what it is about beside the question. "
            "What they answer there counts, and is written down with --way chat.")


WORDS = ("In --words goes only what they really wrote, word for word. If you have to shorten it, begin with \"Summary:\", so that nobody takes your words for theirs.")
TAKE = ("**Look where an answer came from.** It counts only from the place written here: the address, or the connection of that name. The same name at another address is no answer, "
        "however it is signed: tell the church's admin that it came.")


def _ways(names: list[str], action: str) -> list[str]:
    from . import providers

    out = []
    for each in dict.fromkeys(names):
        provider = providers.every().get(each)
        way = providers.chosen(provider, "notify") if provider else None
        if way is None:
            out.append(f"### {each}\n\nNo way in to it is chosen: uv run kit provider {each}")
            continue
        named = {"to": "what is written above for this way", "answers_from": "that same person, from that same place"}
        out += [providers.instructions(provider, way, "notify", action, more=named), ""]
    return out


def tell(text: str, to: str, way: str = "") -> str:
    """The job for the agent when one person is told something."""
    person = people.find(to)
    if way:
        agreed.check_way(person, way)
    ways = [way] if way else person.ways
    if not ways:
        raise SystemExit(f"No way to reach {person.name or person.id} is written down, or none that was agreed to.")
    return "\n".join(["# Tell somebody this", "", text.strip(), "", f"**{person.name or person.id}**, by {ways[0]}" + (f": {person.at(ways[0])}" if person.at(ways[0]) else ""),
                      "", "Write the address in no note, log, file or message.", "", *_ways(ways[:1], "tell")])


def asked_at(person: Person) -> list[str]:
    """Where this person was asked at a pause, or for what is missing, and has not answered: "SERMON STEP" of each."""
    from . import flows

    known = flows.every()
    chosen = [r for on in contracts.types() for r in records.every(include_hidden=False, on=on) if progress.flows(r)]
    chosen += [run for name_, flow in known.items() if flow.on == "church" and (run := records.run_of(name_))]
    out = []
    for record in chosen:
        for flow in (known[n] for n in flows.names_on(record) if n in known):
            now = None
            for step_id, entry in progress.steps(record, flow.name).items():
                asked = any(name(a["by"]) == person.id and a.get("to") != "told" and "failed" not in a for a in entry.get("asked_of") or ())
                if not asked or any(name(a["by"]) == person.id and a["said"] != "unclear" for a in entry.get("answers") or ()):
                    continue
                now = now or flows.state(flow, record)
                if step_id == MISSING and flows.to_ask(flow, record) or (now.get(step_id) or {}).get("state") == "ready":
                    out.append(f"{records.ref(record)} {'(what is missing)' if step_id == MISSING else step_id}")
    return out


def ask_openly(text: str, to: str, way: str = "") -> str:
    """The job for the agent when one person is asked something that waits for no yes: what they think, or what they saw."""
    from . import question

    person = people.find(to)
    if way:
        agreed.check_way(person, way)
    ways = [way] if way else person.ways
    if not ways:
        raise SystemExit(f"No way to reach {person.name or person.id} is written down, or none that was agreed to.")
    also = [f"**{person.name or person.id} is also being asked at a pause:** {', '.join(waits)}. Keep the two answers apart. What they say to this question is no answer there, and where it is not clear which of the two they mean, ask them.", ""] if (waits := asked_at(person)) else []
    each = (" **By each of these, now:** it is one question, and they answer by whichever they see first." if person.at_once else " By the first of these; by the next, where that one cannot be used or brings no answer.") if len(ways) > 1 else ""
    return "\n".join(["# Ask this, and wait for the answer", "", "## The question, ready to send", "", "Send this as it stands. If it speaks of a picture or a video, attach that, and not as a link.", "",
                      f"Subject, for an email: {question._subject('I have a question for you')}", "", "~~~text", question.open_question(text), "~~~", "",
                      "**Their answer is no yes to anything that waits,** also when it is \"yes\". What needs a yes is put with `uv run kit ask --at SERMON STEP`, or with `uv run kit run` for a line in config/who-may.toml.", "", *also,
                      f"## Whom\n\n**{person.name or person.id}**.{each}", *(f"{n}. {w}" + (f": {person.at(w)}" if person.at(w) else "") for n, w in enumerate(ways, 1)), *([_or_in_chat(person)] if agreed.is_owner(person) else []), "",
                      TAKE, "", "The addresses above are for this and nothing else: write them in no note, log, file or message.", "", *_ways(ways, "ask"),
                      "", "Write what they answered, and when, in this run's file in `agent/log/`: only what they really wrote, and a summary marked as one."])


def admin() -> Person | None:
    """The church's admin, for what the agent asks the church: the first who can be reached. None where there is none."""
    return agreed.owner() or next((p for p in agreed.those_who("change_this") if p.ways), None) if agreed.begun() and people.any_here() else None


def ask_admin(text: str, person: Person) -> str:
    """The job for the agent when the church is asked something, where its admin is written down: by the ways that they are reached."""
    each = "" if len(person.ways) < 2 else " **By each of these, now:** it is one question, and they answer by whichever they see first." if person.at_once else " By the first of these; by the next, where that one cannot be used or brings no answer."
    others = [p.name for p in agreed.those_who("change_this") if p.ways and p.id != person.id]
    return "\n".join(["# Ask the church this, and wait for the answer", "", text.strip(), "", f"## Whom\n\n**{person.name or person.id}**, the church's admin.{each}",
                      *(f"{n}. {w}" + (f": {person.at(w)}" if person.at(w) else "") for n, w in enumerate(person.ways, 1)),
                      *([_or_in_chat(person)] if agreed.is_owner(person) else []),
                      *([f"\nWhere no answer comes, {_names(others)} can be asked too: uv run kit ask --to WHO \"...\""] if others else []), "",
                      TAKE, "", "The addresses above are for this and nothing else: write them in no note, log, file or message.", "", *_ways(person.ways, "ask"),
                      "", "Write what was answered, by whom and when, in this run's file in `agent/log/`: only what they really wrote, and a summary marked as one."])


def hello(person: Person, ways: list[str]) -> str:
    """The job for the agent of trying the ways somebody is reached by: a short message, and an answer to it."""
    from . import question

    ref, titles = person.id, [t for t in person.titles]
    return "\n".join([f"# Say hello to {person.name}, and wait for the answer", "", "Send this as it stands, by each way below, and once by each:", "",
                      f"Subject, for an email: {question._subject('Can you read this?')}", "", "~~~text", question.first_hello(person.name, titles), "~~~", "", "## Where", "",
                      *(f"{n}. {w}" + (f": {person.at(w)}" if person.at(w) else "") for n, w in enumerate(ways, 1)), "",
                      *(["In the chat that you are in with them now, no message is needed: what they wrote to you there is the answer.", ""] if "chat" in ways else []),
                      TAKE, "", "The addresses above are for this and nothing else: write them in no note, log, file or message.", "", *_ways(ways, "ask"),
                      "", "## Afterwards", "", *(f"When they have answered by {w}: uv run kit people hello {ref} --answered {w}" for w in ways),
                      "Where nothing comes, or it cannot be sent: tell whoever gave you this way, and ask for another. Do not count on it until an answer came. Their answer is no yes to anything."])


# Writing it down -------------------------------------------------------------------------------------


def afresh(flow, step, record: dict, entry: dict, same: bool, showed: dict) -> dict:
    """What a question that is put starts with: nobody asked, nothing answered; and what was said
    to the one before it kept apart. `same`: it is still about the same thing, so what was said to it stands. It does too
    when the question comes back to what it was about before: a no is not got rid of by a title that is changed and changed back."""
    if same and entry.get("answers"):
        return {}
    rule = rule_of(flow, step) if people.any_here() else None
    was = entry.get("asked_about") or entry.get("showed")
    before = [*entry.get("earlier", []), {**{k: entry[k] for k in ("answers", "asked_of") if entry.get(k)}, "about": was}] if entry.get("answers") or entry.get("asked_of") else [*entry.get("earlier", [])]
    back = next((e for e in reversed(before) if e.get("about") == showed), None) if was != showed else None
    if back:
        before.remove(back)
    of = None
    if rule is not None and rule.yes == "all" and agreed.begun():
        slots, _, mute = _folk(rule.who, record, people.every(), agreed.table())
        of = list({p.id: kept_as(p)["by"] for slot in (*slots, mute) for p in slot}.values())
    back = back or {}
    return {"answers": back.get("answers"), "asked_of": back.get("asked_of"), "of": of or None, "earlier": before or None}


def no_address(words: str) -> None:
    """Stop where there are no words, or where an address or a phone number is among them: they are kept with the sermon."""
    from .check import PRIVATE

    if not words.strip():
        raise SystemExit("Give what they said, in their own words: --words \"...\"")
    if found := next((what for what, pattern in PRIVATE if pattern.search(words)), ""):
        raise SystemExit(f"Their words have {found} in them, and they are kept. Write [left out] in its place, and the rest as they said it.")


def note_asked(flow, step, record: dict, of: str, way: str, telling: bool = False, failed: str = "") -> str:
    """Write down that somebody was asked, or told, or that it could not be sent by a way."""
    it = look(flow, step, record)
    if it is None or it.stopped:
        raise SystemExit(it.stopped if it else "Nobody is named for this in the flow or in config/who-may.toml, so there is nothing to keep of whom you asked.")
    person = people.find(of)
    agreed.check_way(person, way)
    if telling:
        if not agreed.may(person, "settle"):
            raise SystemExit(f"{person.name or person.id} may not settle it. To tell: {agreed.whom_for('settle')}.")
        entry = {"to": "told"}
    else:
        mine = [s for s in it.stages if s.open and any(p.id == person.id for p in s.folk)]
        if not mine:
            later = any(p.id == person.id for s in it.stages for p in s.folk)
            raise SystemExit(f"{person.name or person.id} is not to be asked {'yet' if later else 'here'}. " + " ".join(lines(flow, step, record, step.id if step else "")[:1]))
        had = {a.get("stage") for a in it.entry.get("asked_of", ()) if name(a["by"]) == person.id}
        now = next((s for p, s, ways in to_ask(it) if p.id == person.id and way in ways), None)  # the question that is being put, by one more way perhaps
        stage = now or next((s for s in mine if s.number not in had), mine[-1])
        entry = {"stage": stage.number, "to": stage.to}
    if failed:
        no_address(failed)
        entry["failed"] = " ".join(failed.split())
    records.jot(record, flow.name, step.id if step else MISSING, asked_of=[*it.entry.get("asked_of", []), {**kept_as(person), "way": way, "at": history.now(), **entry}])
    if failed:
        return f"it did not go to {person.name or person.id} by {way}. What goes by another way counts; tell the church, so that this one is put right"
    return f"{person.name or person.id} was {'told' if telling else 'asked'} by {way}"


def _elsewhere(it: Look, person: Person, way: str) -> list[str]:
    """That somebody who has answered by one way is told so by the others they were asked by: nobody then answers an old question later."""
    others = list(dict.fromkeys(a["way"] for a in it.entry.get("asked_of", ()) if name(a["by"]) == person.id and a.get("to") != "told" and "failed" not in a and a["way"] != way))
    return [f"say so to {person.name or person.id} by {_names(others)} too, shortly: \"Answered by {way}, nothing more to do\". They were asked there as well"] if others else []


def out_there(flow, step, record: dict) -> list[str]:
    """What a pause let out already: the places, and the website."""
    from . import copies, days, flows

    held = flows.ledger(flow, record)
    after = {days.place_of(s) for s in flow.steps.values() if flows.is_posting(s) and step.id in flows.ancestors(flow, s.id)}
    places = [f"{p['at']}{f' ({link})' if (link := copies.link(record, p)) else ''}" for p in copies.posts(record) if p["at"] in after]
    sent = [s.id for s in flows.publishers(flow) if step.id in flows.ancestors(flow, s.id) and "done" in (held.get(s.id) or {})]
    return [*places, *(["the website"] if sent and records.is_sermon(record) and records.is_public(record) else [])]


def answer(flow, step, record: dict, by: str, way: str, said: str, words: str, seen: bool = False) -> tuple[bool, list[str]]:
    """Take what somebody answered at a pause: whether it was taken, and what to say. The pause is
    passed when that is enough. The caller holds the books, from reading the record on."""
    from . import flows

    it = look(flow, step, record)
    if it is None:
        raise SystemExit("Nobody is named for this pause in the flow or in config/who-may.toml, so it is passed as ever: "
                         f"uv run kit pass {records.ref(record)} {step.id} --by WHO --note \"what they said\"")
    if it.stopped:
        raise SystemExit(it.stopped)
    person = people.find(by)
    agreed.check_way(person, way)
    no_address(words)
    who, ref = person.name or person.id, records.ref(record)
    given = {**kept_as(person), "said": said, "way": way, "at": history.now(), "words": " ".join(words.split())}
    where = flows.state(flow, record)[step.id]
    if said == "settled":
        if not agreed.may(person, "settle"):
            raise SystemExit(f"{who} may not settle it. That takes: {agreed.whom_for('settle')}.")
        if where["state"] == "ready" and not it.held and not stuck(it):
            raise SystemExit(f"There is nothing to settle: no no holds it, and those who are asked can still answer. {who_may.asks(it.rule)}. "
                             "It can be settled once one of them says no, or when the kit says that nobody can answer, or that nobody did.")
    elif not any(p.id == person.id for s in it.stages if s.open or where["state"] == "done" and s.to == "approve" for p in s.folk):
        later = any(p.id == person.id for s in it.stages for p in s.folk)
        raise SystemExit(f"{who} is not one of those who are asked here{' yet' if later else ''}: {who_may.asks(it.rule)}. Their answer was not taken.")
    elif said in ("yes", "no") and where["state"] != "done" and person.id not in {p.id for p in it.approvers}:
        raise SystemExit(f"{who} was sent to find out, and what they bring is an answer and no {said}: uv run kit answer {ref} {step.id} found --by {person.id} --way {way} --words \"...\"")
    if where["state"] == "done":
        if said == "no":
            return True, _no_after(flow, step, record, given, who)
        return True, ["already passed"] if said == "settled" else _words_after(flow, step, record, given, who)
    if where["state"] != "ready":
        return False, [f"not reached yet: {where['why']}"]
    if said in ("yes", "settled") and (different := flows.since_asked(flow, step, record)):
        if not seen:
            return False, [f"not taken. The {flows.names(different)} changed since the question was put. Show them what is there now and ask again (`uv run kit next {ref}` says what to tell them). "
                           f"When they have seen it as it is now and said this of it: the same command with --seen"]
        flows.put_question(flow, step, record)  # what the others said was to what was there before
        it = look(flow, step, record)
    both = _which(it, person, given)
    if both and said == "yes":  # nobody knows which of the two was said last, so the no stands, and the words are kept
        records.jot(record, flow.name, step.id, answers=[*it.entry.get("answers", []), {**given, "said": "unclear", "which": True}])
        return True, [f"kept, and still held. {both}"]
    records.jot(record, flow.name, step.id, answers=[*it.entry.get("answers", []), {**given, **({"which": True} if both else {})}])
    it = look(flow, step, record)
    if said in ("unclear", "found") and person.id in it.plain():
        return True, [f"kept. Their {it.plain()[person.id]['said']} stands until they plainly say the other"]
    if said in ("unclear", "found"):
        return True, ["kept" + (". It is what they found, and no yes: put in what it changes (`uv run kit set`), and the pause still waits for its yes" if said == "found" else ". It is no yes. Ask them again, for the one thing that is not clear"),
                      *(_elsewhere(it, person, way) if said == "found" else [])]
    said_so = [] if both else _elsewhere(it, person, way)
    if said == "no":
        yes = [f"{_called(a)} (by {a['way']})" for a in it.said("yes")]
        return True, ["held: one clear no is enough for that", *([both] if both else []), *([f"tell {_names(yes)}, who said yes, that it is held"] if yes else []), *said_so, f"`uv run kit next {ref}` says how it goes on"]
    old = [f"it counts only from where {who} was reached by {way} before: that was changed, and nobody who may has said yes to it"] if way in agreed.moved(person) else []
    if not it.enough:
        return True, [f"kept. {it.filled(it.yeses)} of {len(it.seats)} that are needed" if not it.held else "kept, and a no still holds it", *old, *said_so]
    outcome, *rest = close(flow, step, record, it)
    return True, [outcome, *old, *said_so, *rest]


def close(flow, step, record: dict, it: Look) -> list[str]:
    """Pass a pause that has its yeses: what came of it, and whom to tell."""
    from . import runner

    takers = [it.settled] if it.settled else [a for a in it.said("yes") if name(a["by"]) in it.yeses]
    note = takers[0]["words"] if len(takers) == 1 else "; ".join(f"{_called(a) if not _sealed() else 'one'}: {a['words']}" for a in takers)
    asked: dict[str, list[dict]] = {}
    for a in it.entry.get("asked_of", ()):
        if a.get("to") != "told" and "failed" not in a:
            asked.setdefault(name(a["by"]), []).append(a)
    clear = {name(a["by"]) for a in it.answers().values() if a["said"] in ("yes", "found", "settled")}
    outcome = runner.write_yes(flow, step, record, signed(takers), note, {k: [{x: y for x, y in e.items() if x != "about"} for e in it.entry[k]] for k in KEPT if it.entry.get(k)})
    rest = [f"{_called(a[-1])} (by {_names(list(dict.fromkeys(x['way'] for x in a)))})" for i, a in asked.items() if i not in clear]
    return [outcome, *([f"tell {_names(rest)}, who {'was' if len(rest) == 1 else 'were'} asked too, that it is settled"] if rest else [])]


def _which(it: Look, person: Person, given: dict) -> str:
    """That somebody has said both yes and no, each by another way: what is read last need not be what they said last, so
    they are asked which one stands. "" when they have not, or when this is what they answered to that."""
    mine = [a for a in it.entry.get("answers", ()) if name(a["by"]) == person.id]
    before = it.plain().get(person.id)
    if given["said"] not in ("yes", "no") or before is None or before["said"] == given["said"] or before["way"] == given["way"]:
        return ""
    asked = any(a.get("which") for a in mine[mine.index(before):])
    if asked and not any((a["way"], a["words"]) == (given["way"], given["words"]) for a in mine):
        return ""
    who = person.name or person.id
    if asked:
        return (f"These are the same words by {given['way']} as before, so they are taken for that same old message, however often they are written down. "
                f"If {who} has answered since with just the same words, ask them to say it in a few more (\"the yes stands\"), or to answer by {before['way']}, "
                f"where they said {before['said']}. Or somebody who may settle it does: {agreed.whom_for('settle')}. Until then the no holds")
    return (f"{who} said {before['said']} by {before['way']} (\"{before['words']}\") and {given['said']} by {given['way']} (\"{given['words']}\"), and which came last is not known here. "
            f"Ask {who} which one stands, and write down their answer to that, in their new words. Until then the no holds")


def _words_after(flow, step, record: dict, given: dict, who: str) -> list[str]:
    """What somebody says when the pause was passed already. It takes nothing back, and it is kept; a wish in it is not lost."""
    from . import flows

    out = out_there(flow, step, record)
    if flows.closed(flow, record):
        history.add(record, "noted", by="person", note=f"after '{step.id}' was passed" + ("" if _sealed() else f", {who}") + f" said, by {given['way']}: {given['words']}")
        records.save(record)
    else:
        entry = progress.steps(record, flow.name)[step.id]
        if any((a["by"], a["said"], a["way"], a["words"]) == tuple(given[k] for k in ("by", "said", "way", "words")) for a in entry.get("answers", ())):
            return ["already passed"]
        entry["answers"] = [*entry.get("answers", []), given]
        records.save(record)
    if given["said"] != "unclear":
        return ["already passed. Their words are kept beside it"]
    return ["already passed, and these words came after that. They are kept, and they hold nothing",
            *([f"it is out already: {', '.join(out)}. Nothing there is changed by the kit. Tell {who} that, and ask what is to be done"] if out else ["nothing of it is out yet"]),
            f"if {who} wants something different before it goes on, that is a no for now: uv run kit answer {records.ref(record)} {step.id} no --by {given['by'] if not _sealed() else 'WHO'} --way {given['way']} --words \"...\". Then change it, and ask again"]


def _no_after(flow, step, record: dict, given: dict, who: str) -> list[str]:
    """A no that comes when enough had said yes. What has not gone out is held; what has, is said."""
    from . import flows

    out = out_there(flow, step, record)
    say = ([f"it is out already: {', '.join(out)}. Nothing there is taken down by the kit. Go to {agreed.whom_for('settle')}, now, with what {who} said, and ask what is to be done"] if out else [])
    if flows.closed(flow, record):
        history.add(record, "noted", by="person", note=f"after it was passed, a no at '{step.id}'" + ("" if _sealed() else f" from {who}") + f": {given['words']}")
        records.save(record)
        return ["kept in its history. Everything this pause held back is done, so nothing is left to hold", *say]
    entry = progress.steps(record, flow.name)[step.id]
    entry["answers"] = [*entry.get("answers", []), given]
    entry["again"] = f"{who if not _sealed() else 'somebody'} said no to it"
    entry["stands"] = True
    records.save(record)
    return ["held: what has not gone out waits", *say, f"`uv run kit next {records.ref(record)}` says how it goes on"]


def answer_missing(flow, record: dict, by: str, way: str, said: str, words: str) -> list[str]:
    """Keep what somebody answered when they were asked for what is missing."""
    it = look(flow, None, record)
    if it is None or it.stopped:
        raise SystemExit(it.stopped if it else "Nobody is named for what is missing, in the flow ([missing]) or in config/who-may.toml. Put in what they gave: uv run kit set")
    person = people.find(by)
    agreed.check_way(person, way)
    if said not in ("found", "unclear"):
        raise SystemExit("What somebody answers when they are asked for something missing is `found` or `unclear`.")
    if not any(p.id == person.id for s in it.stages for p in s.folk):
        raise SystemExit(f"{person.name or person.id} is not one of those who are asked for this.")
    no_address(words)
    records.jot(record, flow.name, MISSING, answers=[*it.entry.get("answers", []), {**kept_as(person), "said": said, "way": way, "at": history.now(), "words": " ".join(words.split()), "of": list(it.wanted)}])
    return [*(_elsewhere(it, person, way) if said == "found" else []), "kept. Now put in what they gave: `uv run kit next` has the command for each thing" if said == "found" else "kept. Ask them again, for the one thing that is not clear"]
