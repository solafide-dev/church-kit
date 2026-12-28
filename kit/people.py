"""People: who somebody is, what they are in the church, and how they are reached.

A person is a record like any other (contracts/types/person.json), in data/people/. A title is
what they are (elder, deacon). What they do on one day is a role, and is kept with that day: a
sermon's `speaker`, and `serving` in an order of service.

They are kept in the church's repository once that has been seen to be private, and never go
anywhere else: not on the website, not in what is made or sent, not in a log. Where a command
has to give an address to the agent, it prints it (`uv run kit ask --at`, `uv run kit people show`),
and writes it nowhere.

A church that has written down nobody has nothing different in any other part of the kit. What
counts of a person, their titles and ways, is what somebody who may has agreed to (kit.agreed).
"""

from __future__ import annotations

import csv
import itertools
import re
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import CONFIG, ROOT
from . import contracts, history, providers, records
from .settings import ConfigError
from .text import slugify
from .who_may import fold

KIND = "person"
SETTINGS = "people.toml"


@dataclass(frozen=True)
class Person:
    """Somebody as they count now: with what was agreed to, and without what was not."""

    id: str
    name: str
    titles: tuple[str, ...] = ()
    reach: tuple[tuple[str, str], ...] = ()  # (the provider, what they are called there), the first to try first
    also: tuple[str, ...] = ()
    owner: bool = False  # it was agreed that this is whoever writes in the agent's own chat
    record: dict = field(default_factory=dict, compare=False, hash=False)

    @property
    def ways(self) -> list[str]:
        return list(dict.fromkeys(by for by, _ in self.reach))

    @property
    def at_once(self) -> bool:
        """Whether they are asked by all of their ways at the same time, and not by one after the other."""
        return bool(self.record.get("at_once")) and len(self.ways) > 1

    def by_ways(self, ways: list[str] | None = None) -> str:
        """Their ways in words: "muse-network and email, at the same time", or "muse-network, then email"."""
        ways = self.ways if ways is None else ways
        if self.at_once and len(ways) > 1:
            return f"{', '.join(ways[:-1])} and {ways[-1]}, at the same time"
        return ", then ".join(ways)

    def at(self, way: str) -> str:
        return next((at for by, at in self.reach if by == way), "")


_turns = itertools.count()
_held: dict = {}  # everybody, read once while nothing is written: a whole congregation may be here


def forget() -> None:
    """Somebody was written, or what was agreed to."""
    _held.clear()


def _folder() -> tuple:
    where = records.path_for(f"{KIND}/-")
    folder = where.parent if contracts.kept(KIND) == "repository" else where.parent.parent
    return str(folder), folder.stat().st_mtime_ns if folder.is_dir() else 0


def all_records() -> list[dict]:
    if KIND not in contracts.types():
        return []
    if _held.get("folder") != (now := _folder()):
        _held.clear()
        _held.update(folder=now, records=records.every(on=KIND), turn=next(_turns))
    return _held["records"]


def any_here() -> bool:
    return bool(all_records())


def every() -> list[Person]:
    """Everybody who is written down, as they count now."""
    from . import agreed

    here, stamp = all_records(), agreed.stamp_of_people()
    if _held.get("stamp") != stamp or "counted" not in _held:
        _held.update(stamp=stamp, counted=agreed.all_as_agreed(here))
    return _held["counted"]


def by_id(person_id: str) -> Person | None:
    return next((p for p in every() if p.id == person_id), None)


def find(text: str, among: list[Person] | None = None) -> Person:
    """Somebody by id, name, other name, or a part of the id that nobody else has. Stops when there is not one."""
    text = str(text).removeprefix(f"{KIND}/")
    everybody = every() if among is None else among
    if exact := [p for p in everybody if text == p.id]:
        return exact[0]
    # The name as it stands in the record too: somebody whose new name is still to be agreed to is found by it.
    close = called(text, everybody) or [p for p in everybody if slugify(p.name) == slugify(text)] or [p for p in everybody if fold(p.record.get("name", "")) == fold(text)] or [p for p in everybody if slugify(text) in p.id]
    if len(close) == 1:
        return close[0]
    if close:
        raise SystemExit(f"{len(close)} people match {text!r}: {', '.join(p.id for p in close)}. Say which, by the name in that list.")
    raise SystemExit(f"Nobody is written down as {text!r}. `uv run kit people` lists them; to add them: uv run kit people add {_quoted(text)}")


def called(name: str, among: list[Person] | None = None) -> list[Person]:
    """Those who go by a name, as a sermon's speaker or a service's `serving` has it. A title
    they have may stand in front of it: "Pastor John Carter"."""
    wanted = fold(name)
    out = []
    for p in every() if among is None else among:
        names = {fold(n) for n in (p.name, *p.also) if n}
        if wanted in names or any(wanted == f"{fold(t)} {n}" for t in p.titles for n in names):
            out.append(p)
    return out


def _quoted(text: str) -> str:
    return '"' + str(text).replace('"', "'") + '"'


# Where they are kept --------------------------------------------------------------------


def kept_on_purpose() -> bool:
    """Whether the church itself has written where people are kept."""
    return contracts._church_kept().get(KIND) in contracts.KEPT


@lru_cache(maxsize=1)
def _looked() -> tuple[bool | None, str]:
    """Whether only the church can read its repository, and which it is. None: nobody can say."""
    from . import tools

    provider = tools.provider_of(tools.get("save"))
    way = providers.chosen(provider, "repository") if provider else None
    code = providers.module(provider) if provider else None
    if way is None or code is None or not hasattr(code, "is_private"):
        return None, ""
    settings, name = providers.settings_for(provider), ""
    try:
        name = code.repository(settings)
        return code.is_private(settings, way.name), name
    except (Exception, SystemExit):
        pass
    try:  # there is no key on this machine, say: what anybody would see can still be looked at. Saving looks by its own way, all the same
        return (code.is_private(settings, "git-push") if name and provider.name == "github" else None), name
    except (Exception, SystemExit):
        return None, name


ELSE = ("Or keep them on this machine alone, where no other machine and no other agent has them: write `person = \"machine\"` under [kept] in config/data.toml.")


def make_sure_private(seen: bool = False) -> None:
    """`seen`: somebody looked at the repository as anyone would, signed in to nothing, and could not see it.

    Stop before anybody is written down in a repository that others can read, or that nobody can speak for; or
    beside people who are kept on another machine, or are gone from this one."""
    from . import agreed

    if where := agreed.elsewhere():
        raise SystemExit(f"Nobody was written down here: {where[0].lower()}{where[1:]}")
    if contracts.kept(KIND) == "machine":
        return
    private, name = _looked()
    if private:
        return
    if private is False:
        raise SystemExit(f"Nobody was written down: anyone can read {name}, and how somebody is reached is not to be read there. "
                         f"Make the repository private first: docs/saving.md says how.\n{ELSE}")
    if kept_on_purpose() or seen or any_here():  # who is here already went through this; and `kit save` looks again before anything is sent
        return
    where = f"https://github.com/{name}" if name else "the church's repository at GitHub"
    raise SystemExit("Nobody was written down yet: the kit could not see whether the church's repository is private, and people's addresses go in it.\n"
                     f"Do this one thing: open {where} in a browser window where nobody is signed in. If it says \"404\" or \"not found\", it is private: run the same command again with --private.\n"
                     "If the page opens, anyone can read it. Then make it private first (docs/saving.md).")


def why_not_saved(private: bool | None) -> str:
    """Why the church's work must not be saved while people are in it, or ""."""
    if contracts.kept(KIND) == "machine" or not any_here():
        return ""
    if private is False:
        return ("data/people/ says how people are reached, and nobody else is to read that. Make the repository private, and save again: docs/saving.md. "
                "`--still-public` does not let this through.\n" + ELSE + " Then: uv run kit migrate")
    if private is None and not kept_on_purpose():
        return ("data/people/ says how people are reached, and just now nobody could say whether the repository is private. Try again; or, where the church saves "
                "another way and knows that it is, write `person = \"repository\"` under [kept] in config/data.toml.")
    return ""


# Writing somebody down --------------------------------------------------------------------


def reach_of(text: str) -> dict:
    """A way as it is typed: "email=john@example.org", or "chat"."""
    by, _, at = str(text).partition("=")
    return {"by": by.strip(), **({"at": at.strip()} if at.strip() else {})}


def wrong_with(reach: list[dict], titles: list[str] = ()) -> list[str]:
    """What is wrong with somebody's ways, and with their titles. Never with the address in it."""
    out = []
    able = {p.name: p for p in providers.offering("notify", "ask")}
    for entry in reach:
        by = entry.get("by")
        if by not in able:
            out.append(f"{by!r} is no way to reach somebody. The ways: {', '.join(able)}.")
        elif (wanted := able[by].services["notify"].get("at")) and not entry.get("at"):
            out.append(f"{by} needs what they are called there ({wanted}): {by}=...")
        elif not wanted and entry.get("at"):
            out.append(f"{by} takes nothing after it.")
        elif by == "email" and "@" not in entry["at"]:
            out.append("what is written for email is no address.")
    if len({e.get("by") for e in reach}) != len(reach):
        out.append("a way stands twice. Each is written once: for a second address, the one that is read.")
    out += ["a title is a word or two, such as elder." for t in titles if "@" in t or not t.strip()]
    return out


def add(name: str, titles=(), reach=(), also=(), here: list[dict] | None = None, at_once: bool = False, seen_private: bool = False) -> dict:
    """Write somebody down. The caller holds the books. `here` is everybody there is already, for a list
    that is taken in one after the other; they are added to it."""
    name = " ".join(name.split())
    if not name:
        raise SystemExit("Say who: uv run kit people add \"John Carter\"")
    if problems := wrong_with(list(reach), list(titles)):
        raise SystemExit("\n".join(problems))
    here = all_records() if here is None else here
    if same := next((r for r in here if fold(r["name"]) == fold(name)), None):
        raise SystemExit(f"{same['name']} is written down already ({same['id']}). To change them: uv run kit people change {same['id']} ... "
                         "Where it is somebody else of the same name, write the two so that they can be told apart.")
    make_sure_private(seen_private)
    from . import agreed

    used = {r["id"] for r in here} | agreed.ids()  # nor one that somebody had: what they said yes to is theirs
    base = person_id = slugify(name)
    n = 2
    while person_id in used:
        person_id, n = f"{base}-{n}", n + 1
    given = {"name": name, "also_called": list(also), "titles": list(titles), "reach": list(reach), "at_once": at_once}
    record = records.new(KIND, person_id, **{k: v for k, v in given.items() if v})
    if problems := [line for k, v in given.items() if v for line in contracts.validate(k, v)]:
        raise SystemExit("\n".join(problems))
    history.add(record, "made", by="person")
    records.save(record)
    here.append(record)
    return record


def change(record: dict, piece: str, value) -> bool:
    """Change one piece of somebody, and keep in their history what it was. The caller saves."""
    was = record.get(piece)
    if (was or []) == (value or []):
        return False
    if value and (problems := contracts.validate(piece, value)):
        raise SystemExit("\n".join(problems))
    if value:
        record[piece] = value
    else:
        record.pop(piece, None)
    at = history.now()
    if piece == "reach":  # each way by itself, so that somebody can still be asked by the one they had
        old = {e["by"]: e.get("at", "") for e in was or []}
        new = {e["by"]: e.get("at", "") for e in value or []}
        moved = [by for by in {**old, **new} if new.get(by) != old.get(by)]
        for by in moved:
            history.changed(record, f"reach.{by}", old.get(by) or None, by="person", at=at)
        if not moved:
            history.changed(record, "reach", by="person", at=at)
    else:
        history.changed(record, piece, ", ".join(was) if isinstance(was, list) else was, by="person", at=at)
    return True


SINCE = (0, 12)  # the version from which it is kept whether a way was tried


def untried(record: dict) -> list[str]:
    """The ways that count and by which nobody has seen an answer from them yet. Of one that was written down before the kit
    kept this, nothing is said."""
    from . import version

    person, out = by_id(record.get("id", "")), []
    for way in person.ways if person else ():
        state = ""
        for line in record.get("history") or []:
            new = line.get("what") == "made" or line.get("what") == "changed" and f"reach.{way}" in line.get("parts", ())
            if new and version._order(line.get("kit") or "0") >= SINCE:
                state = "new"
            elif line.get("way") == way:
                state = "tried"
        out += [way] if state == "new" else []
    return out


def heard(person: Person, way: str) -> bool:
    """They answered by this way, so it works: kept once. The caller holds the books."""
    if way not in untried(person.record):
        return False
    history.add(person.record, "noted", note=f"an answer came by {way}", way=way)
    records.save(person.record)
    return True


SHARED = ("office", "info", "church", "contact", "hello", "admin", "mail", "team", "staff", "secretary")


def shared(record: dict) -> bool:
    """Whether they are reached at an inbox that several people may read, by the look of its name."""
    return any(e.get("by") == "email" and re.split(r"[.+_-]", str(e.get("at", "")).partition("@")[0].casefold())[0] in SHARED for e in record.get("reach") or ())


def before(record: dict, way: str) -> str:
    """What somebody was called on a way before it was changed last, for asking them there."""
    return next((line["was"][f"reach.{way}"] for line in reversed(history.lines(record, "changed")) if (line.get("was") or {}).get(f"reach.{way}")), "")


# A list ---------------------------------------------------------------------------------------

COLUMNS = {
    "name": ("name", "full name", "person"), "first": ("first name", "first", "given name"), "last": ("last name", "last", "surname", "family name"),
    "titles": ("title", "titles"), "email": ("email", "e-mail", "email address", "e-mail address"), "also": ("also called", "nickname", "other names"),
}


def from_rows(rows: list[dict]) -> tuple[list[dict], list[str]]:
    """People from a table's rows, and what of it was not read. Each is {"name", "titles", "reach", "also"}."""
    if not rows:
        return [], []
    known = {fold(c): key for key, all_ in COLUMNS.items() for c in all_}
    heads = [h for h in rows[0] if h is not None]
    which = {h: known[fold(h)] for h in heads if fold(h) in known}
    if "name" not in which.values() and not {"first", "last"} & {*which.values()}:
        raise SystemExit("The list has no column for the name. Call one Name, or two of them First name and Last name. It may also have Title and Email.")
    out = []
    for row in rows:
        held = {key: " ".join(str(row.get(h) or "").split()) for h, key in which.items()}
        name = held.get("name") or " ".join(filter(None, (held.get("first"), held.get("last"))))
        if name:
            several = lambda key: [part.strip() for part in (held.get(key) or "").replace(";", ",").split(",") if part.strip()]
            out.append({"name": name, "titles": several("titles"), "also": several("also"), "reach": [{"by": "email", "at": held["email"]}] if held.get("email") else []})
    return out, [h for h in heads if h not in which]


def read_list(path: Path) -> list[dict]:
    """A list saved from a sheet as a file: .csv, or .tsv."""
    if path.suffix.lower() not in (".csv", ".tsv"):
        raise SystemExit(f"{path.name} is not a list the kit reads. Save the sheet as .csv.")
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise SystemExit(f"{path} is not there.") from None
    except UnicodeDecodeError:
        raise SystemExit(f"{path.name} is not saved as UTF-8. Save the sheet as \"CSV UTF-8\".") from None
    try:
        kind = csv.Sniffer().sniff(text.partition("\n")[0], ",;\t")
    except csv.Error:  # a single column
        kind = csv.excel_tab if path.suffix.lower() == ".tsv" else csv.excel
    return list(csv.DictReader(text.splitlines(), dialect=kind))


def settings() -> dict:
    from . import agreed

    path = CONFIG / SETTINGS
    try:
        return agreed.in_force(path, tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else None)
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as err:
        raise ConfigError(f"not valid TOML: {err}", f"config/{SETTINGS}") from None


def settings_problems() -> list[str]:
    given, where = settings(), f"config/{SETTINGS}"
    out = [f"{where}: '{key}' is not known. It takes one line, from: a list saved as a file, or a provider that offers people." for key in given if key != "from"]
    source = given.get("from")
    if source is not None and not (isinstance(source, str) and source.strip()):
        out.append(f"{where}: 'from' is a file, such as \"work/directory.csv\", or a provider's name.")
    elif source and source in providers.every() and not providers.every()[source].offers("people", "list"):
        out.append(f"{where}: {source} does not offer people (`people.list`).")
    return out


def elsewhere() -> list[dict]:
    """The congregation, read just now from where the church keeps it (`from` in
    config/people.toml), and kept nowhere here."""
    source = str(settings().get("from") or "")
    if not source:
        return []
    if provider := providers.every().get(source):
        way = providers.chosen(provider, "people")
        if way is None or way.kind != "program" or not provider.offers("people", "list"):
            raise SystemExit(f"{source} has no program that lists people (`people.list`), so its list is not read by a command. `uv run kit provider {source}` says how it is reached.")
        return from_rows(list(providers.call(provider, way, "people", "list")))[0]
    path = Path(source)
    return from_rows(read_list(path if path.is_absolute() else ROOT / path))[0]
