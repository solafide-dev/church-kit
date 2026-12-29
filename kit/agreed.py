"""What somebody who may has agreed to: the church's flows, its settings, its people's titles and
ways, and the table of who may do what, as they were when the word was given.

It begins with the church's first admin. Until then there is none of this, and nothing in the
kit asks for it. data/agreed/ has a small file for each flow, each file of settings and each person,
so that two machines that each took a word clash only where they agreed to different things. It holds
the values and not the files' text: a comment, or another order of the lines, is no change. How
somebody is reached is held as a mark that says nothing. What is under [setup] is no setting: it is
what somebody has seen to work.

A change without a word is said, what hangs on it stops, and one command agrees to all of it once
somebody who may has said so (`churchkit agree`). Until then the table, the titles and the ways
that count are the ones agreed to: what was added counts for nothing yet, and what was taken away still does.

This makes a change seen. It is no wall against the agent, nor against anybody who can write to
the repository: who can is GitHub's to say (docs/people.md).
"""

from __future__ import annotations

import copy
import difflib
import hashlib
import json
import platform
import re
import subprocess
import time
import tomllib
from contextlib import contextmanager
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import CONFIG, DATA, FLOWS, ROOT, WORK
from . import contracts, history, people, records, who_may
from .people import KIND, Person
from .who_may import fold

FOLDER = DATA / "agreed"
TABLE = FOLDER / "table.json"  # who may do what, and who may ask: it is there from the first admin on
WEBSITE = ("make-website", "github-pages", "church-website")  # what GitHub's own run sends by. A word for one of these is kept in data/ itself, where a change has the website made again
SHOWN = WORK / "_kit" / "agree.json"
HOW = "churchkit agree"


def _people_folders() -> tuple[Path, Path]:
    """Where the people's part is, and where it was if that was changed: beside the people, wherever they are kept."""
    both = (FOLDER / "people", WORK / "_kit" / "agreed-people")
    return both if KIND not in contracts.types() or contracts.kept(KIND) == "repository" else both[::-1]


def _json(path: Path) -> dict:
    try:
        said = json.loads(path.read_text(encoding="utf-8"))
        return said if isinstance(said, dict) else {}
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as err:
        raise SystemExit(f"{path.relative_to(ROOT).as_posix()} cannot be read ({err}). It is what the church agreed to, so nothing goes on without it: {BACK}") from None


BACK = "put back the last one that was saved (`git checkout HEAD -- data/agreed`, and data/people where that is gone too; or the side of it that stands, where two were put together)."


def _of(kind: str, name: str) -> Path:
    """The file of one flow, or of one file of settings."""
    stem = Path(name).stem
    if kind == "settings" and name == f"config/{stem}.toml" and stem in WEBSITE:
        return DATA / f"agreed-{stem}.json"
    return FOLDER / kind / f"{name.replace('/', '-')}.json"


_seen: dict = {}  # what was read, while nothing is written


def _forget() -> None:
    _seen.clear()
    _known.clear()
    people.forget()


def _stat(path: Path) -> tuple:
    return (str(path), s.st_mtime_ns, s.st_size) if path.exists() and (s := path.stat()) else (str(path),)


def _places() -> tuple:
    """What everything here hangs on: a file that is written is put in its folder afresh."""
    return tuple(map(_stat, (TABLE, FOLDER / "flows", FOLDER / "settings", *_people_folders(), *(DATA / f"agreed-{s}.json" for s in WEBSITE))))


def _all() -> dict:
    if _seen.get("places") != (now := _places()):
        held = _json(TABLE)
        out = {"table": held.get("table") or {}, "requests": held.get("requests") or {}, "flows": {}, "settings": {}}
        for kind in ("flows", "settings"):
            more = [p for s in WEBSITE if (p := DATA / f"agreed-{s}.json").exists()] if kind == "settings" else []
            for path in (*sorted((FOLDER / kind).glob("*.json")), *more):
                one = _json(path)
                out[kind][one.get("of", path.stem)] = one.get("value")
        here, other = _people_folders()
        folk = {p.stem: _json(p) for p in sorted((here if here.is_dir() else other).glob("*.json"))}
        _seen.update(places=now, lock=out, people={i: p for i, p in folk.items() if not p.get("gone")}, ids=set(folk))
    return _seen


def words() -> list[dict]:
    """Every word that was given, the oldest first."""
    return [_json(p) for p in sorted((FOLDER / "words").glob("*.json"))]


@lru_cache(maxsize=1)
def _saved_before(head: tuple) -> bool:
    """Whether what was last saved here had it. `head`: what git last did here, so that it is asked again after that."""
    return subprocess.run(["git", "cat-file", "-e", "HEAD:./data/agreed/table.json"], cwd=ROOT, capture_output=True).returncode == 0


def lost() -> str:
    """That what the church agreed to is gone, or a part of it, or "". It is then not begun anew: anybody could be made its admin."""
    if not FOLDER.is_dir() and not people.any_here() and not (CONFIG / who_may.FILE).exists():
        return ""
    if not TABLE.exists():
        rest = any(FOLDER.rglob("*.json")) or any(f.is_dir() for f in _people_folders()) or (ROOT / ".git").exists() and _saved_before(_stat(ROOT / ".git" / "logs" / "HEAD"))
        return f"data/agreed/table.json is gone, and it is what the church agreed to, so nothing goes on without it: {BACK}" if rest else ""
    if people.any_here() and not _all()["ids"]:
        return f"What was agreed to of the church's people is gone (data/agreed/people/), so nobody's word can be taken: {BACK}"
    return ""


def elsewhere() -> str:
    """Where the church's people are, when it has an admin and none of them is here. "" when they are here, or there are none."""
    if not TABLE.exists() or people.any_here():
        return ""
    if astray := misplaced():
        return f"{astray[0].upper()}{astray[1:]}"
    if contracts.kept(KIND) == "machine":
        name = _json(TABLE).get("people_on")
        return (f"The church's people are kept on {f'the machine {name!r}' if name else 'another machine'} alone (`person = \"machine\"` in config/data.toml), so they are written down and changed there, "
                "and their answers taken. To have them on every machine: write `person = \"repository\"` there, in a private repository, and run `churchkit migrate` on that machine. "
                "If it is gone for good with everybody on it: take data/agreed/ out, save that with git, and begin again with an admin")
    return "data/people/ is empty or gone: put back the last one that was saved (`git checkout HEAD -- data/people`)"


def misplaced() -> str:
    """That people are where they are not kept now, or ""."""
    if KIND in contracts.types() and records.misplaced(KIND):
        return "the church has its people kept somewhere else now (config/data.toml), and they were not moved: churchkit migrate"
    return ""


def begun() -> bool:
    """Whether the church has had an admin. Before that nothing here holds anything up."""
    if gone := lost():
        raise SystemExit(gone)
    return TABLE.exists()


def lock() -> dict:
    return _all()["lock"]


def _people_lock() -> dict:
    return _all()["people"]


def ids() -> set[str]:
    """Every id that somebody has, or had: none is given twice, since what they said yes to is kept by it."""
    return _all()["ids"]


def mark(person_id: str, value: str) -> str:
    return hashlib.sha256(f"{person_id}\n{value}".encode()).hexdigest()[:16]


def _person_now(record: dict) -> dict:
    names = [record.get("name", ""), *record.get("also_called", ())]
    return {"titles": list(record.get("titles", ())), "names": [mark(record["id"], fold(n)) for n in names],
            "reach": {e["by"]: mark(record["id"], e.get("at", "")) for e in record.get("reach", ())}, **({"owner": True} if record.get("owner") else {})}


def stamp_of_people() -> tuple:
    """What `people.every` hangs on beside the people themselves."""
    return _places()


def all_as_agreed(here: list[dict]) -> list[Person]:
    has, held = begun(), _people_lock()
    return [_as_agreed(record, has, held.get(record["id"])) for record in here]


def _as_agreed(record: dict, has: bool, held: dict | None) -> Person:
    """Somebody with the titles, the names and the ways that were agreed to. One that was changed since, or
    taken away, still counts as it was: their own history says what that was."""
    reach = [(e["by"], e.get("at", "")) for e in record.get("reach", ()) if isinstance(e, dict) and e.get("by")]
    name, also = record.get("name", ""), list(record.get("also_called", ()))
    if not has:
        return Person(record["id"], name, tuple(record.get("titles", ())), tuple(reach), tuple(also), bool(record.get("owner")), record)
    held = held or {"titles": [], "names": [], "reach": {}}
    good = lambda n: mark(record["id"], fold(n)) in held["names"]
    past = [line["was"] for line in reversed(history.lines(record, "changed")) if line.get("was")]
    names = [n for n in (name, *(w["name"] for w in past if w.get("name"))) if good(n)]
    others = [n for n in dict.fromkeys((*also, *(n for w in past if w.get("also_called") for n in str(w["also_called"]).split(", ")))) if good(n) and n not in names[:1]]
    ways = []
    for way in dict.fromkeys((*(by for by, _ in reach), *held["reach"])):
        been = [at for by, at in reach if by == way] + [str(w[f"reach.{way}"]) for w in past if w.get(f"reach.{way}")] + [""]
        if (at := next((a for a in been if mark(record["id"], a) == held["reach"].get(way)), None)) is not None:
            ways.append((way, at))
    return Person(record["id"], names[0] if names else "", tuple(held["titles"]), tuple(ways), tuple(others), bool(held.get("owner")), record)


CHAT = "chat"  # the agent's own chat, where whoever writes is the owner


def owner() -> Person | None:
    """The person the agent works for, who is whoever writes in its own chat: the one it was agreed of; or, where nobody
    is named so, the one admin there is. None where several could be meant: then nobody's word counts there by that alone."""
    if not begun():
        return None
    everybody = people.every()
    if named := [p for p in everybody if p.owner]:
        return named[0] if len(named) == 1 else None
    alone = those_who("change_this")
    return alone[0] if len(alone) == 1 else None


def is_owner(person: Person) -> bool:
    return (it := owner()) is not None and it.id == person.id


def heard_by(person: Person) -> list[str]:
    """The ways by which their word counts: those they are reached by; and of the owner the agent's own chat too, by whatever
    way they are asked. Where somebody is asked and where they may answer are two things."""
    return [*person.ways, *([CHAT] if CHAT not in person.ways and is_owner(person) else [])]


def moved(person: Person) -> list[str]:
    """The ways of somebody that were changed or taken away, with nobody's word for it yet."""
    now = {e["by"]: e.get("at", "") for e in person.record.get("reach", ()) if isinstance(e, dict) and e.get("by")}
    return [by for by, at in person.reach if now.get(by) != at]


def taken_off() -> list[Person]:
    """Those whose file is gone, and nobody who may has said yes to that. They are still waited for."""
    here = {r["id"] for r in people.all_records()}
    return [Person(i, "", tuple(p["titles"])) for i, p in _people_lock().items() if i not in here] if begun() else []


# Who may ------------------------------------------------------------------------------------


def table() -> who_may.Table:
    """The table in force: the one agreed to; or, before anybody could agree, the one that is written."""
    return who_may.table(lock().get("table", {}) if begun() else who_may.written())


def among(person: Person, who: tuple, rules: who_may.Table | None = None) -> bool:
    """Whether somebody is one of those a `who` names by title or by name. Not by role: that takes a day."""
    rules = rules or table()
    has = rules.counts(person.titles)
    names = {fold(n) for n in (person.id, person.name, *person.also) if n}
    return any(fold(name) in (has if kind == "title" else names) for slot in who for kind, name in slot if kind != "role")


def may(person: Person, action: str, rules: who_may.Table | None = None) -> bool:
    rules = rules or table()
    return among(person, rules.whose(action), rules)


def those_who(action: str) -> list[Person]:
    rules = table()
    return [p for p in people.every() if may(p, action, rules)]


def reached(person: Person) -> str:
    return f"{person.name or person.id} ({person.by_ways() or 'no way to reach them is written down'})"


def whom_for(action: str) -> str:
    """Whose word it takes, by name, to be said to the agent."""
    found = [p for p in those_who(action) if p.ways]
    return ", or ".join(map(reached, found)) if found else f"nobody who is written down ({who_may.words(table().whose(action))})"


def word_of(by: str, way: str, words: str, action: str) -> Person:
    """The person whose word this is, or a stop that says why it is not taken. Before the church
    has an admin there is nobody to ask for."""
    person = people.find(by)
    if not may(person, action):
        raise SystemExit(f"{person.name or person.id} may not {who_may.ACTIONS.get(action, action)}: it takes {who_may.words(table().whose(action))}. To ask: {whom_for(action)}.")
    check_way(person, way)
    if not words.strip():
        raise SystemExit("Give what they said, in their own words: --words \"...\"")
    return person


def check_way(person: Person, way: str) -> None:
    known = heard_by(person)
    if not way:
        raise SystemExit(f"Say by which way their answer came: --way {' or --way '.join(known) or 'WAY'}")
    if way not in known:
        if way == CHAT and owner() is None and may(person, "change_this"):
            raise SystemExit(f"The church has several admins, and it is not written down which of them writes in your chat. Ask one of them, by a way of theirs, whether it is {person.name or person.id}: "
                             f"churchkit people change {person.id} --owner")
        waits = any(e.get("by") == way for e in person.record.get("reach", ()))  # new, and not agreed to
        raise SystemExit(f"{person.name or person.id} is not written down with the way {way!r}" + (", or that is new and nobody has agreed to it" if waits else "")
                         + f", so an answer by it is not taken. Their ways: {', '.join(known) or 'none'}." + (f" The agent's own chat is {it.name}'s: what they pass on from somebody else is no word of that person." if way == CHAT and (it := owner()) else ""))


# What changed ---------------------------------------------------------------------------------


@dataclass
class Change:
    key: str  # "flow weekly", "setting config/post.toml", "table approve", "requests", "person john-carter"
    action: str  # who may agree to it
    said: list[str] = field(default_factory=list)
    more: list[str] = field(default_factory=list)  # what is in something new: shown before anybody says yes to it
    now: object = None
    was: object = None
    person: str = ""
    only_ways: bool = False  # only how they are reached: their own word, by a way they had, is enough
    gone: bool = False


def _plain(value):
    return json.loads(json.dumps(value, default=str))


def _toml(path: Path):
    try:
        return _plain(tomllib.loads(path.read_text(encoding="utf-8")))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        return {"": "it cannot be read"}  # which `churchkit check` says too


def _flat(value, at: str = "") -> dict:
    if isinstance(value, dict) and value:
        return {k: v for key, held in value.items() for k, v in _flat(held, f"{at}.{key}" if at else str(key)).items()}
    return {at: value}


_written = 0  # more than 0 while the files are read as they are written, also what waits for a word


@contextmanager
def as_written():
    """While files are looked at as they are written, and not as they count: to check them, or to show what would be."""
    global _written
    _written += 1
    _read_again()
    try:
        yield
    finally:
        _written -= 1
        _read_again()


def _read_again() -> None:
    from . import providers, rules, settings, tools

    for held in (settings.settings, tools.config, tools._lacking, providers.config, rules.every):
        if hasattr(held, "cache_clear"):
            held.cache_clear()


def waits(name: str) -> bool:
    """Whether a file of settings ("config/post.toml") is not as it was agreed to."""
    return not _written and TABLE.exists() and any(c.key == f"setting {name}" for c in changes())


def in_force(path: Path, given: dict | None) -> dict:
    """What a file of settings says as it counts: what was agreed to last, where it was changed since and that waits
    for a word. What is under [setup] is no setting, and counts as it is seen."""
    if path.parent not in (CONFIG, ROOT) or not waits(name := path.relative_to(ROOT).as_posix()):
        return given or {}
    held = copy.deepcopy(lock()["settings"].get(name) or {})
    return {**held, **({"setup": given["setup"]} if given and "setup" in given else {})}


def prompt_in_force(path: Path) -> str | None:
    """The church's own prompt for a tool as it counts, or None where the kit's own does."""
    if waits(name := path.relative_to(ROOT).as_posix()):
        return (lock()["settings"].get(name) or {}).get("prompt")
    return path.read_text(encoding="utf-8") if path.exists() else None


def requests() -> dict:
    """config/requests.toml as it counts."""
    return lock()["requests"] if TABLE.exists() and not _written else _requests()


def flows_in_force(found: dict) -> dict:
    """The church's flows as they count: each as it was agreed to last, also one whose file is gone since. A new one stands
    among them, and does nothing before somebody who may has said yes to it (`stops`)."""
    if _written or not TABLE.exists():
        return found
    from . import flows

    held, now, out = lock()["flows"], _flows(), dict(found)
    for name, raw in held.items():
        if name not in now or not _same(raw, now[name]):
            out[name] = flows.load(FLOWS / f"{name}.toml", raw=raw)
    return dict(sorted(out.items()))


def _pieces(old: str, new: str) -> str:
    """Where two long texts differ, each place whole, with a few words before it."""
    a, b = re.findall(r"\s+|\S+", old), re.findall(r"\s+|\S+", new)
    places: list[list[int]] = []
    for what, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if what == "equal":
            continue
        if places and i - places[-1][1] <= 12:  # a few words between two changes: one place, which reads as a sentence
            places[-1][1], places[-1][3] = j, m
        else:
            places.append([i, j, k, m])
    out = []
    for i, j, k, m in places:
        before, after = "".join(a[max(0, i - 12):i]).lstrip(), "".join(a[j:j + 12]).rstrip()
        was, now = "".join(a[i:j]).strip(), "".join(b[k:m]).strip()
        out.append((f"after \"...{before.rstrip()}\", " if before else "at its beginning, ") + (f"\"{was}\" is gone" if not now else f"\"{now}\" is new" if not was else f"\"{was}\" is now \"{now}\"") + (f", and \"{after.lstrip()}...\" follows" if after else ""))
    return "; ".join(out)


def _differs(was, now) -> list[str]:
    """What is not the same, a line for each value. Nothing is cut short: a yes covers what was shown."""
    old, new = _flat(was or {}), _flat(now or {})
    show = lambda v: json.dumps(v, ensure_ascii=False)
    out = []
    for key in dict.fromkeys((*old, *new)):
        if key and (key in old) == (key in new) and show(old[key]) == show(new[key]) or not key:
            continue
        if key in old and key in new and isinstance(old[key], str) and isinstance(new[key], str) and len(old[key]) > 200 < len(new[key]):
            out.append(f"{key}: {_pieces(old[key], new[key])}")
        else:
            out.append(f"{key}: " + (f"{show(old[key])} is gone" if key not in new else f"{show(new[key])} is new" if key not in old else f"{show(old[key])} is now {show(new[key])}"))
    return out


def _same(one, other) -> bool:
    return json.dumps(one, sort_keys=True) == json.dumps(other, sort_keys=True)  # `true` is not 1


def _requests() -> dict:
    return _toml(CONFIG / "requests.toml") if (CONFIG / "requests.toml").exists() else {}


def _flows() -> dict:
    return {p.stem: _toml(p) for p in sorted(FLOWS.glob("*.toml"))} if FLOWS.is_dir() else {}


def _settings() -> dict:
    """Every file of settings by its place, but for the table, which has a line of its own."""
    found = [*(p for p in sorted(CONFIG.glob("*.toml")) if p.name not in (who_may.FILE, "requests.toml")), ROOT / "church.toml"] if CONFIG.is_dir() else [ROOT / "church.toml"]
    out: dict = {p.relative_to(ROOT).as_posix(): {k: v for k, v in _toml(p).items() if k != "setup"} for p in found if p.exists()}
    for path in sorted(CONFIG.glob("*.prompt.md")) if CONFIG.is_dir() else ():  # what the agent is asked, in the church's own words
        out[path.relative_to(ROOT).as_posix()] = {"prompt": path.read_text(encoding="utf-8", errors="replace").strip()}
    return {k: v for k, v in out.items() if v}


def _stamp() -> tuple:
    held = [ROOT / "church.toml", *(p for folder in (FLOWS, CONFIG) if folder.is_dir() for p in folder.iterdir() if p.is_file())]
    return (len(people.all_records()), people._held.get("turn"), _places(), *map(_stat, sorted(held)))


_known: dict = {}


def changes() -> list[Change]:
    """Everything that is not as it was agreed to. Nothing before there is an admin."""
    if not begun():
        return []
    stamp = _stamp()
    if _known.get("stamp") != stamp:
        _known.update(stamp=stamp, changes=_changes())
    return _known["changes"]


def _changes() -> list[Change]:
    held, out = lock(), []
    for kind, action, was, now in (("flow", "change_flows", held.get("flows", {}), _flows()), ("setting", "change_settings", held.get("settings", {}), _settings())):
        for name in sorted({*was, *now}):
            if name in was and name in now and _same(was[name], now[name]):
                continue
            out.append(Change(f"{kind} {name}", action, now=now.get(name), was=was.get(name), gone=name not in now))
    before, after = held.get("table") or {}, _plain(who_may.written())
    for line in dict.fromkeys((*before, *after)):  # each line of the table by itself
        if not _same(before.get(line), after.get(line)):
            out.append(Change(f"table {line}", "change_this", now=after.get(line), was=before.get(line), gone=line not in after))
    if not _same(held.get("requests") or {}, now := _requests()):
        out.append(Change("requests", "change_this", now=now, was=held.get("requests")))
    agreed_people, here = _people_lock(), {r["id"]: r for r in people.all_records()}
    for person_id in sorted({*agreed_people, *here}):
        was, record = agreed_people.get(person_id), here.get(person_id)
        now = _person_now(record) if record else None
        if was == now:
            continue
        change = Change(f"person {person_id}", "change_people", now=now, was=was, person=person_id, gone=record is None)
        if record is None:
            change.said = [f"{person_id} is no longer written down"]
        elif was is None:
            titles, also = ", ".join(now["titles"]), ", ".join(record.get("also_called", ()))
            change.said = [f"{record.get('name')} is new{f', with the title {titles}' if titles else ''}{f', also called {also}' if also else ''}, reached by {', '.join(now['reach']) or 'nothing yet'}" + (", and the owner, who writes in the agent's own chat" if now.get("owner") else "")]
        else:
            name = record.get("name") or person_id
            if was["titles"] != now["titles"]:
                change.said += [f"{name} has the title {t} now" for t in now["titles"] if t not in was["titles"]] + [f"{name} no longer has the title {t}" for t in was["titles"] if t not in now["titles"]]
            if was["names"] != now["names"]:
                change.said.append(f"what {name} is called changed ({', '.join([name, *record.get('also_called', ())])})")
            for way in dict.fromkeys((*was["reach"], *now["reach"])):
                if was["reach"].get(way) != now["reach"].get(way):
                    change.said.append(f"{name} is " + (f"reached by {way} now" if way not in was["reach"] else f"no longer reached by {way}" if way not in now["reach"] else f"reached by {way} in another place than before (`churchkit people show {person_id}` says where)"))
            if bool(was.get("owner")) != bool(now.get("owner")):
                change.said.append(f"{name} is {'the owner now: whoever writes in the agent\u2019s own chat is taken for them' if now.get('owner') else 'no longer the owner, who writes in the agent\u2019s own chat'}")
            if not change.said:  # the same titles in another order
                continue
            change.only_ways = was["titles"] == now["titles"] and was["names"] == now["names"] and bool(was.get("owner")) == bool(now.get("owner"))
        out.append(change)
    plain = [c for c in out if c.key.startswith("person ") and c.now and c.person not in agreed_people and not c.now["titles"]]
    if len(plain) > 5:  # a list of the congregation: one thing to say yes to, with everybody named
        names = [here[c.person].get("name", c.person) for c in plain]
        for change in plain:
            change.said = []
        plain[0].said = [f"{len(plain)} people with no title are new: {', '.join(names)}"]
    for one, other in _at_one_place(list(here.values())):
        for change in out:
            if change.person in (one["id"], other["id"]) and change.said:
                change.said.append(f"{one.get('name')} and {other.get('name')} are reached at the same place, so what comes from there may be either of them")
                break
    return out


def _at_one_place(here: list[dict]) -> list[tuple[dict, dict]]:
    """Two who have titles, and an address between them."""
    held: dict = {}
    out = []
    for record in here:
        for entry in record.get("reach", ()) if record.get("titles") else ():
            if isinstance(entry, dict) and entry.get("at"):
                first = held.setdefault((entry.get("by"), fold(entry["at"])), record)
                if first is not record:
                    out.append((first, record))
    return out


def in_short(limit: int = 4) -> list[str]:
    """For the commands that are run each week: that a change waits for a yes, and that everything goes on as it was."""
    found = changes()
    if not found:
        return []
    names = [plain_name(c) for c in found]
    more = f" and {len(names) - limit} more" if len(names) > limit else ""
    return [f"{'a change waits' if len(found) == 1 else f'{len(found)} changes wait'} for a yes: {'; '.join(names[:limit])}{more}. Until then everything goes on as it was agreed to last. `{HOW}` says what each is, and whom to ask"]


def stops(flow, step, answered=None) -> str:
    """Why a step is not to be done: its flow is new, and nobody who may has said yes to it yet. "" when it may go on. A flow
    or a setting that was changed stops nothing: what was agreed to last goes on until the yes."""
    if flow is None or flow.action or not TABLE.exists() or flow.name in lock()["flows"] or not (FLOWS / f"{flow.name}.toml").exists():
        return ""
    return f"the flow {flow.name!r} is new, and nobody who may has said yes to it yet: {HOW}"


# The word ---------------------------------------------------------------------------------------


def plain_name(change: Change) -> str:
    """What was changed, in a few words."""
    kind, _, name = change.key.partition(" ")
    if kind == "person":
        return change.said[0] if change.said else change.person
    if kind == "flow":
        raw = change.was or change.now or {}
        title = str(raw.get("title") or name) if isinstance(raw, dict) else name
        return f"the flow \u201c{title}\u201d" + (" is new" if change.was is None else " goes away" if change.gone else "")
    if kind == "setting":
        return ("new settings for " if change.was is None else "no more settings for " if change.gone else "the settings for ") + _whose(name)
    return f"who may {_does(name)}" if kind == "table" else "who may ask the agent for what"


def _whose(name: str) -> str:
    """Whose settings a file holds, as people call it."""
    from . import providers, rules, tools

    stem = Path(name).name.removesuffix(".toml").removesuffix(".prompt.md")
    known = {"church": "the church itself (church.toml)", "notify": "how the church is told things", "reports": "reports about ChurchKit", "data": "where things are kept", "people": "where the list of people is"}
    if stem in known:
        return known[stem]
    held = tools.every().get(stem) or providers.every().get(stem) or rules.every().get(stem)
    return f"\u201c{held.title}\u201d ({stem})" if held and held.title else stem


def _does(line: str) -> str:
    return {"counts_as": "count as something else (which titles count as others)", "missing": "be asked for what is missing", "approve": "say yes where a question names nobody"}.get(line) or who_may.ACTIONS.get(line) or line


def _means(change: Change) -> list[str]:
    """What a change comes to, a sentence for each thing that is different. Nothing is cut short: a yes covers what was shown."""
    from . import difference, flows, plainly

    kind, _, name = change.key.partition(" ")
    if kind == "person":
        return change.said
    if kind == "flow":
        path = FLOWS / f"{name}.toml"
        old = flows.load(path, raw=change.was) if isinstance(change.was, dict) else None
        new = flows.load(path, raw=change.now) if isinstance(change.now, dict) else None
        if old is None:
            said = [f"It is new. {' '.join(filter(None, [plainly.purpose(new), f'It starts {plainly.starting(new)}.', f'It needs: {plainly.wanted(new)}.', plainly.unasked(new)]))}"]
        elif new is None:
            said = ["It goes away, and nothing starts it any more. What was done on it stays known."]
        else:
            said = difference.sentences(old, new) or [f"{line}." for line in _differs(change.was, change.now)]
        if old is None:  # all that is in it, since the yes is to all of it
            for step in new.steps.values():
                more = [f"{k}: {v}" for k, v in step.settings.items()] + ([f"asks: {' '.join(step.pause.split())}"] if step.pause else []) + ([f"note: {' '.join(step.note.split())}"] if step.note else [])
                said.append(f"\u201c{plainly._said(new, step)[0]}\u201d ({difference._tool(step) if step.tool else difference._who(new, step)})" + (f". {'; '.join(more)}" if more else "") + ".")
        wrong = flows.problems(new) if new else []
        return [*said, *(f"It can't work as it is written: {w}" for w in wrong)]
    if kind == "table":
        show = lambda raw: _line_in_words(name, raw)
        return [f"Before: {show(change.was)}. After: {show(change.now)}."]
    return [f"{line}." for line in _differs(change.was or {}, change.now or {})]


def _line_in_words(name: str, raw) -> str:
    from . import plainly

    if raw is None:
        return "nobody is named" if name in who_may.OPEN or name == "missing" else "no such line" if name not in who_may.ACTIONS else "an admin"
    if name == "counts_as":
        return ", ".join(f"{k} counts as {', '.join(who_may._names(v))}" for k, v in raw.items()) if isinstance(raw, dict) else str(raw)
    made = who_may.table({name: raw})
    rule = made.approve or made.missing or (made.asked or {}).get(name)
    if rule:
        return (plainly.among(rule.who) if name == "missing" else plainly.asked_how(rule)).replace("\n", "; ")
    then = {"do": ", and the agent does it", "propose": ", and the owner has to say yes too"}.get((made.then or {}).get(name), "")
    return plainly.among(made.may[name]) + then if made.may.get(name) else json.dumps(raw, ensure_ascii=False)


def _digest(change: Change) -> str:
    return hashlib.sha256(json.dumps([change.key, change.now], sort_keys=True).encode()).hexdigest()[:16]


def show() -> list[str]:
    """Each change by itself, in words, with whose yes it takes; what is shown is noted, so that a word is never taken for
    something nobody was shown."""
    found = [c for c in changes() if c.said or not c.key.startswith("person ")]
    if not found:
        return ["Everything is as it was agreed to."]
    many = len(found) > 1
    out = [f"{'This change does' if not many else f'These {len(found)} changes do'} not count yet. Until the yes is written down, everything goes on as it was agreed to last."
           + (" Each can be taken or refused by itself." if many else ""), ""]
    for number, change in enumerate(found, 1):
        head = plain_name(change)
        out.append(f"{number}. {head[:1].upper()}{head[1:]}")
        means = _means(change)
        out += [f"   - {line}" for line in (means if change.key.partition(' ')[0] != "person" else means[1:])]
        kind, _, name = change.key.partition(" ")
        if kind == "flow" and change.now:
            if not change.was or _steps_differ(change):
                out.append("   More than who is asked is different, so they have to have seen it before their yes counts: churchkit map " + name + (" --was agreed" if change.was else ""))
            out += [f"   {line}" for line in _places_gone(change)]
        out.append(f"   whose yes: {whom_for(change.action)}")
        if change.only_ways:
            had = (_people_lock().get(change.person) or {}).get("reach", {})
            out.append(f"   or {next((p.name for p in people.every() if p.id == change.person), '') or change.person}'s own, by a way they had: {', '.join(had) or 'none'} (`churchkit people show {change.person}`)")
        out.append("")
    it = owner()
    who = f"--by {it.id} --way {CHAT}" if it and all(may(it, c.action) for c in found) else "--by WHO --way WAY"
    asked = it.name if it else "one who may"
    out += [f"Did {asked} ask you for this, in words of their own? Then those words are the yes, and it is only not written down yet. Do not ask \"is this what you want?\". Run this now, with what they wrote:", "",
            f"yes{' to all' if many else ''}:  {HOW} {who} --words \"...\"", "",
            "Is there something in it that they did not ask for, or did nobody ask? Then tell them in a sentence for each what will be different, and not the lines of a file, and wait for their answer."
            + (f" If you are talking with {it.name}, ask here: what they say in your chat counts (--way chat)." if it else "") + " Only what they really wrote goes in --words.", ""]
    out += [f"yes to some: {HOW} --only 1,3 {who} --words \"...\""] if many else []
    out += [f"no:   {HOW} --refuse 1 {who} --words \"...\"   (that file is put back as it was)"]
    records.write_json(SHOWN, {"shown": [[c.key, _digest(c)] for c in found]})
    return out


def _steps_differ(change: Change) -> bool:
    """Whether more of a flow is different than who is asked: what somebody has to have seen before their yes."""
    asked = ("who", "yes", "in_turn", "no_answer")

    def rest(raw):
        return {k: ({s: {a: b for a, b in step.items() if a not in asked} if isinstance(step, dict) else step for s, step in v.items()} if k == "steps" and isinstance(v, dict) else v)
                for k, v in (raw or {}).items() if k != "missing"}

    return rest(change.was) != rest(change.now)


def _places_gone(change: Change) -> list[str]:
    from . import places

    return places.left_behind(change.key.removeprefix("flow "), change.was, change.now) if isinstance(change.was, dict) and isinstance(change.now, dict) else []


def take_at_once(keys: list[str], by: str, way: str, words: str) -> list[str]:
    """Take somebody's word for what they asked for themselves, in the same go as it is done: for these changes, and nothing
    else that waits. The caller holds the books."""
    from . import asking

    found = [c for c in changes() if c.key in keys]
    if not found:
        return []
    asking.no_address(words)
    person = people.find(by)
    if lacks := [c for c in found if not may(person, c.action)]:
        return [f"{person.name or person.id} may not say yes to that, so it waits: {plain_name(c)}. To ask: {whom_for(c.action)}. {HOW}" for c in lacks]
    check_way(person, way)
    _take(found, person, way, words)
    return [f"agreed to by {person.name or person.id}, by {way}: {line}. It counts from now on" for c in found for line in (c.said or [plain_name(c)])]


def _picked(found: list[Change], numbers: str) -> list[Change]:
    """The changes that are meant: by the numbers they were shown with, or all that were shown. Stops where one is not as it was shown."""
    seen = [tuple(e) for e in _json(SHOWN).get("shown", [])]
    if numbers:
        try:
            wanted = [seen[int(n) - 1] for n in re.split(r"[,\s]+", numbers.strip()) if int(n) > 0]
        except (ValueError, IndexError):
            raise SystemExit(f"{numbers!r}: say which by the numbers that `{HOW}` shows, such as 1,3.") from None
    else:
        wanted = [(c.key, _digest(c)) for c in found]
    now = {(c.key, _digest(c)): c for c in found}
    if any(w not in seen or w not in now for w in wanted):
        raise SystemExit("\n".join([*show(), "", "Nothing was recorded: this is what there is to agree to now, and it had not been shown. If this is what they said yes to, run the same command again."]))
    return [now[w] for w in wanted]


def agree(by: str, way: str, words: str, only: str = "", refuse: str = "") -> list[str]:
    """Take somebody's word for what changed, as far as it is theirs to give: a yes, or with `refuse` a no. The caller holds the books."""
    found = [c for c in changes() if c.said or not c.key.startswith("person ")]
    if not found:
        return ["Everything is as it was agreed to: there is nothing to say yes to."]
    if not words.strip():
        raise SystemExit("Give what they said, in their own words: --words \"...\"")
    if only and refuse:
        raise SystemExit("--only takes a yes to some, and --refuse a no. Give one at a time.")
    meant = _picked(found, refuse or only)
    hidden = [c for c in changes() if not c.said and c.key.startswith("person ")] if any(c.said and "people with no title are new" in c.said[0] for c in meant) else []
    person, rules = people.find(by), table()
    had = (_people_lock().get(person.id) or {}).get("reach", {})
    theirs = [c for c in (*meant, *hidden) if may(person, c.action, rules) and way in heard_by(person) or c.only_ways and c.person == person.id and way in had]
    if not theirs:
        if not any(may(person, c.action, rules) for c in meant):
            raise SystemExit(f"{person.name or person.id} may agree to none of this. " + " ".join(dict.fromkeys(f"To {who_may.ACTIONS[c.action]}: {whom_for(c.action)}." for c in meant)))
        check_way(person, way)
    who = person.name or person.id
    if refuse:
        out = []
        for change in theirs:
            out += [f"refused by {who}, by {way}: {plain_name(change)}. {_put_back(change)}"]
        _word({"by": who if contracts.kept(KIND) == "repository" else "somebody who may", "way": way, "words": words.strip(), "refused": [c.key if c.action != "change_people" else "people" for c in theirs]})
        _forget()
        _read_again()
    else:
        _take(theirs, person, way, words)
        out = [f"agreed to by {who}, by {way}: {line}. It counts from now on" for c in theirs for line in (c.said or [plain_name(c)])]
    out += [f"not theirs to say, so it still waits: {plain_name(c)}. To ask: {whom_for(c.action)}" for c in meant if c not in theirs]
    left = [c for c in changes() if c.said or not c.key.startswith("person ")]
    return [*out, *([f"still waiting for a yes: {'; '.join(plain_name(c) for c in left)}"] if left else [])]


# Putting back what was refused ------------------------------------------------------------------


def _saved_as(path: Path, fits) -> bytes | None:
    """The file as it was saved last with what was agreed to in it: with its comments, and in the church's own order."""
    place = path.relative_to(ROOT).as_posix()
    log = subprocess.run(["git", "log", "-n", "60", "--format=%H", "--", place], cwd=ROOT, capture_output=True, text=True)
    for commit in log.stdout.split() if log.returncode == 0 else ():
        got = subprocess.run(["git", "show", f"{commit}:./{place}"], cwd=ROOT, capture_output=True)
        try:
            if got.returncode == 0 and fits(got.stdout.decode("utf-8")):
                return got.stdout
        except (UnicodeDecodeError, ValueError, KeyError, TypeError):
            continue
    return None


def _value(value) -> str:
    """A value as TOML writes it, on one line."""
    value = value.value if isinstance(value, _Inline) else value
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{_key(k)} = {_value(v)}" for k, v in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(map(_value, value)) + "]"
    return ("true" if value else "false") if isinstance(value, bool) else json.dumps(value, ensure_ascii=False) if isinstance(value, str) else str(value)


def _key(key: str) -> str:
    return key if re.fullmatch(r"[A-Za-z0-9_-]+", key) else json.dumps(key, ensure_ascii=False)


def _toml_text(raw: dict) -> str:
    """A whole file, where no saved one is to be had: its values, without the comments it had."""
    lines = [f"{_key(k)} = {_value(v)}" for k, v in raw.items() if not isinstance(v, dict)]
    for name, held in ((k, v) for k, v in raw.items() if isinstance(v, dict)):
        if held and all(isinstance(v, dict) for v in held.values()):
            for each, body in held.items():
                lines += ["", f"[{_key(name)}.{_key(each)}]", *(f"{_key(k)} = {_value(v)}" for k, v in body.items())]
        else:
            lines += ["", f"[{_key(name)}]", *(f"{_key(k)} = {_value(v)}" for k, v in held.items())]
    return "\n".join(lines).strip() + "\n"


def _put_back(change: Change) -> str:
    """Make a file say again what was agreed to. What it said is kept in work/, on this machine."""
    kind, _, name = change.key.partition(" ")
    if kind == "person":
        path = records.path_for(f"{KIND}/{change.person}")
        fits = lambda text: _person_now(json.loads(text)) == change.was
        text = lambda: None
    else:
        path = {"flow": FLOWS / f"{name}.toml", "setting": ROOT / name, "table": CONFIG / who_may.FILE, "requests": CONFIG / "requests.toml"}[kind]
        clean = lambda raw: _plain({k: v for k, v in raw.items() if kind != "setting" or k != "setup"})
        fits = (lambda text: {"prompt": text.strip()} == change.was) if name.endswith(".prompt.md") else (lambda text: _same(clean(tomllib.loads(text)), change.was))
        text = lambda: change.was["prompt"] + "\n" if name.endswith(".prompt.md") else _toml_text({**change.was, **({"setup": s} if kind == "setting" and (s := _toml(path).get("setup") if path.exists() else None) else {})})
    kept = WORK / "_kit" / "refused" / path.name
    if path.exists():
        kept.parent.mkdir(parents=True, exist_ok=True)
        first, n = kept, 1
        while kept.exists() and kept.read_bytes() != path.read_bytes():  # one that was refused before stays too
            n += 1
            kept = first.with_name(f"{first.stem}-{n}{first.suffix}")
        kept.write_bytes(path.read_bytes())
    spot = path.relative_to(ROOT).as_posix()
    if kind == "table":  # one line of the table, and the others stay as they are
        raw = _plain(who_may.written())
        raw.pop(name, None)
        if change.was is not None:
            raw[name] = change.was
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_toml_text(_flat_table(raw)), encoding="utf-8", newline="\n")
        return f"{spot} says of this what it said before"
    if change.was is None:
        path.unlink(missing_ok=True)
        people.forget()
        return f"{spot} is taken out, and is kept in {kept.relative_to(ROOT).as_posix()} on this machine"
    before = _saved_as(path, fits)
    if before is None and (made := text()) is not None:
        before = made.encode("utf-8")
    if before is None:
        return f"{spot} could not be put back by itself: change it back by hand to what {HOW} names. What was agreed to counts all the same"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(before)
    people.forget()
    return f"{spot} is as it was agreed to again"


def _flat_table(raw: dict) -> dict:
    """The table with each line written on one line, and [counts_as] last."""
    lines = {k: v for k, v in raw.items() if k != "counts_as"}

    return {**{k: _Inline(v) for k, v in lines.items()}, **({"counts_as": raw["counts_as"]} if raw.get("counts_as") else {})}


class _Inline:
    """A table that is written on one line."""

    def __init__(self, value):
        self.value = value


def _somebody_left(held: dict, folk: dict) -> bool:
    """Whether there would still be an admin who can be reached: somebody who may change the table."""
    rules = who_may.table(held.get("table") or {})
    here = {r["id"]: r for r in people.all_records()}
    return any(among(Person(i, r.get("name", ""), tuple(folk[i]["titles"]), also=tuple(r.get("also_called", ()))), rules.whose("change_this"), rules)
               for i, r in here.items() if i in folk and folk[i]["reach"])


def _take(taken: list[Change], person: Person | None, way: str, words: str, why: str = "") -> None:
    held, folk = copy.deepcopy(lock()), dict(_people_lock())
    for change in taken:
        kind, _, name = change.key.partition(" ")
        into = {"flow": held["flows"], "setting": held["settings"], "person": folk, "table": held["table"]}.get(kind)
        if into is None:
            held[kind] = change.now
        elif change.gone:
            into.pop(name, None)
        else:
            into[name] = change.now
    if not _somebody_left(held, folk):
        raise SystemExit("Nothing was recorded: after this nobody who can be reached could change who may do what, and there is always one who can (an admin, unless the table says otherwise).")
    by = person.name or person.id if person and contracts.kept(KIND) == "repository" else "somebody who may"
    _write(held, folk, {**({"by": by, "way": way, "words": words.strip()} if person else {"why": why}), "to": list(dict.fromkeys(c.key if c.action != "change_people" else "people" for c in taken))})


def _write(held: dict, folk: dict, word: dict) -> None:
    """Write what is not as it was, each thing in a file of its own."""
    before = copy.deepcopy(lock()) if TABLE.exists() else {"flows": {}, "settings": {}}
    here, other = _people_folders()
    were = {p.stem: _json(p) for p in (here if here.is_dir() else other).glob("*.json")}
    for person_id in {*folk, *were}:
        now = folk.get(person_id) or {"gone": True}  # the id stays taken
        if not (here / f"{person_id}.json").exists() or were.get(person_id) != now:
            records.write_json(here / f"{person_id}.json", now)
    for path in other.glob("*.json"):
        path.unlink()
    if other.is_dir():
        other.rmdir()
    for kind in ("flows", "settings"):
        for name in {*held[kind], *before[kind]}:
            if name not in held[kind]:
                _of(kind, name).unlink(missing_ok=True)
            elif name not in before[kind] or not _same(before[kind][name], held[kind][name]):
                records.write_json(_of(kind, name), {"of": name, "value": held[kind][name]})
    _word(word)
    on = {"people_on": platform.node()} if contracts.kept(KIND) == "machine" and platform.node() else {}
    records.write_json(TABLE, {"table": held["table"], "requests": held["requests"], **on})  # last: with it, it has begun
    _forget()
    _read_again()


def _word(word: dict) -> None:
    """Keep one word: whose, by which way, and to what."""
    at = history.now()
    # The second, and then the time as fine as the machine has it: two words of one second are read in the order they were given.
    stamp = f"{at[:19].replace(':', '-')}.{time.time_ns()}-{hashlib.sha256(json.dumps([at, word], sort_keys=True).encode()).hexdigest()[:6]}"
    records.write_json(FOLDER / "words" / f"{stamp}.json", {"at": at, **word})


def begin(record: dict) -> None:
    """The church's first admin: everything counts from now on as it stands. Nobody is there yet whose word it could take."""
    folk = {r["id"]: _person_now(r) for r in people.all_records()}
    held = {"table": _plain(who_may.written()), "requests": _requests(), "flows": _flows(), "settings": _settings()}
    if record["id"] not in folk or not _somebody_left(held, folk):
        raise SystemExit("The first person to count has to be one who may change who may do what, with a way to reach them: "
                         "churchkit people add \"NAME\" --title admin --reach chat")
    _write(held, folk, {"why": "the church's first admin was written down, and everything was taken as it stood"})


def instead(record: dict, why: str) -> None:
    """Somebody has the place of an admin who has gone. Nobody's word is taken for it, and it is said so where it is kept."""
    held, folk = copy.deepcopy(lock()), dict(_people_lock())
    folk[record["id"]] = _person_now(record)
    if not _somebody_left(held, folk):
        raise SystemExit("Nothing was recorded: they need the title admin, or whichever the table names for `change_this`, and a way to reach them.")
    _write(held, folk, {"why": f"an admin was made without anybody's word: {why}", "to": ["people"]})


@contextmanager
def carried(why: str):
    """While the kit itself rewrites the church's files (`churchkit migrate`): what was agreed to before is agreed to after."""
    waited = {c.key for c in changes()}
    yield
    _forget()
    # A file that waited for a word and has another name now waits under that one: which it is, is not guessed.
    renamed = any(not (ROOT / key.partition(" ")[2]).exists() for key in waited if key.startswith("setting ")) if waited else False
    known = {f"setting {name}" for name in lock()["settings"]} if TABLE.exists() else set()
    if begun() and (mine := [c for c in changes() if c.key not in waited and not (renamed and c.key.startswith("setting ") and c.key not in known)]):
        _take(mine, None, "", "", why)
