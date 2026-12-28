"""Who is asked, and who may do what: `who` in a flow, and the church's one table, config/who-may.toml.

A title is what somebody is in the church (elder). A role is what they do on one day (preacher,
media). `who` names titles, roles or people, one or a list, and is read the same wherever it stands:

    who = { title = "elder" }                              one yes, from any elder
    yes = "all"                                            or 2, or "each": one for each in the list
    in_turn = "1 day"                                      one after the other, waiting that long; or true
    no_answer = [{ after = "3 hours", who = { role = "media" }, to = "find out" }]

The table has a line for each thing that somebody may do. Where a line is left out it is an
admin's, but for two: a pause that names nobody is then passed as it always was (`approve`), and
`churchkit set` asks nobody's name (`correct`).

Nothing here reads a person or a date: kit.asking does.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass

from . import CONFIG
from .settings import ConfigError

FILE = "who-may.toml"
ADMIN = "admin"
AGENT = "agent"  # who = "agent" on a pause: the agent looks for itself. It is no title, and never what is left out
KINDS = ("title", "role", "person")
ACTIONS = {
    "approve": "say yes at a pause that names nobody itself",
    "approve_design": "say yes to a design",
    "correct": "correct what the church keeps",
    "settle": "settle a pause that is held by a no, or that nobody can answer",
    "change_flows": "change a flow",
    "change_settings": "change a setting",
    "change_people": "change people's titles and how they are reached",
    "change_this": "change who may do what",
}
ALONE = 3 * 86400  # how long those who are asked have, where nothing says what comes when nobody answers: then an admin is told
OPEN = ("approve", "correct")  # nobody is named for these until the church does
TO = ("approve", "find out")
THEN = ("propose", "do")
_KEYS = ("who", "yes", "in_turn", "no_answer")
_UNITS = {"minute": 60, "hour": 3600, "day": 86400, "week": 604800}


@dataclass(frozen=True)
class After:
    """What comes when nobody has answered for a while: others are asked, or the same ones another way."""

    after: int  # seconds
    who: tuple[tuple[tuple[str, str], ...], ...] = ()
    way: str = ""  # a provider's name, or "next": each one's next way
    to: str = "approve"


@dataclass(frozen=True)
class Rule:
    who: tuple[tuple[tuple[str, str], ...], ...]  # the list; each entry is those of whom any will do, as (kind, name)
    yes: int | str = 1
    in_turn: int | bool = False  # seconds; or True: until the one before has answered
    no_answer: tuple[After, ...] = ()


def seconds(text) -> int | None:
    """"3 hours" as seconds; None when it is no length of time."""
    found = re.fullmatch(r"(\d+)\s*(minute|hour|day|week)s?", str(text).strip().lower())
    return int(found[1]) * _UNITS[found[2]] or None if found else None


def fold(text) -> str:
    return " ".join(str(text).split()).casefold()


def _names(value) -> list[str]:
    return [value] if isinstance(value, str) else list(value) if isinstance(value, list) else []


def read_who(value, where: str, out: list[str], kinds: tuple[str, ...] = KINDS) -> tuple:
    """`who` as it is kept in a Rule. What is wrong with it is added to `out`."""
    slots = []
    for entry in value if isinstance(value, list) else [value]:
        if not isinstance(entry, dict) or not entry:
            out.append(f"{where}: says whom like this: {{ title = \"elder\" }}, or a list of such. It takes {', '.join(kinds)}.")
            continue
        one = []
        for kind, names in entry.items():
            if kind not in kinds:
                out.append(f"{where}: '{kind}' is not known here. It takes: {', '.join(kinds)}.")
                continue
            found = _names(names)
            if not found or not all(isinstance(n, str) and n.strip() for n in found):
                out.append(f"{where}: '{kind}' is a name, or a list of names.")
                continue
            one += [(kind, " ".join(n.split())) for n in found]
        if one:
            slots.append(tuple(one))
    return tuple(slots)


def read_rule(raw: dict, where: str, out: list[str]) -> Rule | None:
    """The four keys that say whom to ask, from a step, a flow's [missing] or the table."""
    who = read_who(raw.get("who"), f"{where}: 'who'", out)
    yes, turn = raw.get("yes", 1), raw.get("in_turn", False)
    if not (yes in ("all", "each") or type(yes) is int and yes >= 1):
        out.append(f"{where}: 'yes' is {yes!r}. It is how many must say yes: a number, \"all\", or \"each\" (one for each in the list).")
        yes = 1
    if not isinstance(turn, bool):
        if (long := seconds(turn)) is None:
            out.append(f"{where}: 'in_turn' is {turn!r}. It is true, or how long each has before the next is asked: \"1 day\".")
        turn = long or True
    after = []
    given = raw.get("no_answer", [])
    for number, entry in enumerate(given if isinstance(given, list) else [given], 1):
        spot = f"{where}: 'no_answer', number {number}"
        if not isinstance(entry, dict):
            out.append(f"{spot}: is written {{ after = \"3 hours\", who = {{ role = \"media\" }}, to = \"find out\" }}.")
            continue
        for key in entry:
            if key not in ("after", "who", "way", "to"):
                out.append(f"{spot}: '{key}' is not known. It takes: after, who, way, to.")
        if (long := seconds(entry.get("after"))) is None:
            out.append(f"{spot}: 'after' is how long to wait: \"30 minutes\", \"3 hours\", \"1 day\".")
        if entry.get("to", "approve") not in TO:
            out.append(f"{spot}: 'to' is {entry['to']!r}. It is \"approve\" (their yes counts too) or \"find out\" (they bring an answer, and no yes).")
        if ("who" in entry) == ("way" in entry):
            out.append(f"{spot}: needs either 'who' (others are asked) or 'way' (the same ones, another way: \"next\", or a provider), and not both.")
            continue
        after.append(After(long or 0, read_who(entry["who"], f"{spot}, 'who'", out) if "who" in entry else (), str(entry.get("way", "")), entry.get("to", "approve")))
    return Rule(who, yes, turn, tuple(after)) if who else None


def words(who: tuple) -> str:
    """Whom, in words: "any elder, or the admin"."""
    def one(kind: str, name: str) -> str:
        return {"title": f"any {name}", "role": f"whoever is {name} that day", "person": name}[kind]

    return " and ".join(", or ".join(one(*n) for n in slot) for slot in who)


def asks(rule: Rule) -> str:
    """How many yeses a rule wants and of whom, in words."""
    names = ", or ".join(words((slot,)) for slot in rule.who)
    if rule.yes == "all":
        return "everyone's yes is needed: " + ", and ".join(words((slot,)).replace("any ", "every ") for slot in rule.who)
    if rule.yes == "each":
        return f"one yes is needed from each of these, from different people: {'; '.join(words((slot,)) for slot in rule.who)}"
    return ("one yes is enough" if rule.yes == 1 else f"{rule.yes} yeses are needed, from different people") + f", from {names}"


# The table ---------------------------------------------------------------------------


@dataclass
class Table:
    raw: dict
    approve: Rule | None = None
    missing: Rule | None = None  # whom to ask for what is missing, in a flow that does not say
    may: dict = None  # action -> its `who`, for those that are written
    then: dict = None  # a church's own action -> "propose" or "do"
    asked: dict = None  # a church's own action that takes more than one word -> its Rule: it is put to them as a pause is
    counts_as: dict = None  # a title -> the titles it counts as, folded
    problems: list = None

    def whose(self, action: str) -> tuple:
        """The `who` of an action: () where nobody is named for it, which leaves it as it was before there was a table."""
        if action == "approve":
            return self.approve.who if self.approve else ()
        return self.may.get(action) or (() if action in OPEN else ((("title", ADMIN),),))

    def counts(self, titles) -> set[str]:
        """Titles, folded, with every title they count as."""
        out, todo = set(), [fold(t) for t in titles]
        while todo:
            if (title := todo.pop()) not in out:
                out.add(title)
                todo += self.counts_as.get(title, ())
        return out


def table(raw: dict) -> Table:
    """The table as it is written, with what is wrong with it."""
    out: list[str] = []
    where = f"config/{FILE}"
    made = Table(raw, may={}, then={}, asked={}, counts_as={}, problems=out)
    for action, given in raw.items():
        if action == "counts_as":
            for title, others in given.items() if isinstance(given, dict) else ():
                if not (found := _names(others)):
                    out.append(f"{where}: [counts_as] {title} is a title, or a list of titles, that it counts as.")
                made.counts_as[fold(title)] = tuple(fold(o) for o in found)
            if not isinstance(given, dict):
                out.append(f"{where}: [counts_as] holds lines such as pastor = \"elder\".")
            continue
        spot = f"{where}: {action if action.isidentifier() else repr(action)}"
        if not isinstance(given, dict):
            out.append(f"{spot} is written like this: {{ title = \"elder\" }}.")
            continue
        if action in ("approve", "missing"):
            rule = {k: v for k, v in given.items() if k in _KEYS}
            short = {k: v for k, v in given.items() if k not in _KEYS}
            if short and "who" in rule:
                out.append(f"{spot}: '{next(iter(short))}' is not known beside 'who'. Put it in 'who'.")
            setattr(made, action, read_rule({**({"who": short} if short else {}), **rule}, spot, out))
            continue
        rest = dict(given)
        own = action not in ACTIONS
        if own and re.fullmatch(r"[a-z]+(_[a-z]+)+", action):
            out.append(f"{spot} is not something of the kit's to do. Those are: {', '.join([*ACTIONS, 'missing'])}. One of the church's own is a sentence in quotes: \"change the wording on the website\".")
        then = rest.pop("then", "propose")
        if not own and "then" in given:
            out.append(f"{spot}: 'then' is for a thing that somebody asks the agent for, and not for the kit's own.")
        elif then not in THEN:
            out.append(f"{spot}: 'then' is {then!r}. It is \"propose\" (the owner says yes first) or \"do\".")
        if own:
            made.then[action] = then if then in THEN else "propose"
            if {*rest} & {*_KEYS}:
                rule = {k: v for k, v in rest.items() if k in _KEYS}
                short = {k: v for k, v in rest.items() if k not in _KEYS}
                if short and "who" in rule:
                    out.append(f"{spot}: '{next(iter(short))}' is not known beside 'who'. Put it in 'who'.")
                if not short and "who" not in rule:
                    out.append(f"{spot}: says how many, and not whom: {{ title = \"elder\", yes = \"all\" }}.")
                elif asks_ := read_rule({**({"who": short} if short else {}), **rule}, spot, out):
                    made.asked[action], made.may[action] = asks_, asks_.who
                continue
        elif short := [k for k in rest if k in _KEYS]:
            out.append(f"{spot}: '{short[0]}' is for `approve` and for the church's own sentences. For this, one word of somebody who may is enough.")
            continue
        if who := read_who(rest, spot, out, ("title", "person")):
            made.may[action] = who
    return made


def written() -> dict:
    """config/who-may.toml as it is now, whether or not anybody has agreed to it."""
    path = CONFIG / FILE
    if not path.exists():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as err:
        raise ConfigError(f"not valid TOML: {err}", f"config/{FILE}") from None


def named(rule: Rule | None) -> list[tuple[str, str]]:
    """Every (kind, name) a rule names, those that come later among them."""
    if rule is None:
        return []
    return [n for who in (rule.who, *(a.who for a in rule.no_answer)) for slot in who for n in slot]
