"""What somebody who may has agreed to: the church's flows, its settings, its people's titles and
ways, and the table of who may do what, as they were when the word was given.

It begins with the church's first admin. Until then there is none of this, and nothing in the
kit asks for it. data/agreed/ has a small file for each flow, each file of settings and each person,
so that two machines that each took a word clash only where they agreed to different things. It holds
the values and not the files' text: a comment, or another order of the lines, is no change. How
somebody is reached is held as a mark that says nothing. What is under [setup] is no setting: it is
what somebody has seen to work.

A change without a word is said, what hangs on it stops, and one command agrees to all of it once
somebody who may has said so (`uv run kit agree`). Until then the table, the titles and the ways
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
HOW = "uv run kit agree"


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
                "and their answers taken. To have them on every machine: write `person = \"repository\"` there, in a private repository, and run `uv run kit migrate` on that machine. "
                "If it is gone for good with everybody on it: take data/agreed/ out, save that with git, and begin again with an admin")
    return "data/people/ is empty or gone: put back the last one that was saved (`git checkout HEAD -- data/people`)"


def misplaced() -> str:
    """That people are where they are not kept now, or ""."""
    if KIND in contracts.types() and records.misplaced(KIND):
        return "the church has its people kept somewhere else now (config/data.toml), and they were not moved: uv run kit migrate"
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
            "reach": {e["by"]: mark(record["id"], e.get("at", "")) for e in record.get("reach", ())}}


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
        return Person(record["id"], name, tuple(record.get("titles", ())), tuple(reach), tuple(also), record)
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
    return Person(record["id"], names[0] if names else "", tuple(held["titles"]), tuple(ways), tuple(others), record)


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
    if not way:
        raise SystemExit(f"Say by which way their answer came: --way {' or --way '.join(person.ways) or 'WAY'}")
    if way not in person.ways:
        waits = any(e.get("by") == way for e in person.record.get("reach", ()))  # new, and not agreed to
        raise SystemExit(f"{person.name or person.id} is not written down with the way {way!r}" + (", or that is new and nobody has agreed to it" if waits else "")
                         + f", so an answer by it is not taken. Their ways: {', '.join(person.ways) or 'none'}.")


# What changed ---------------------------------------------------------------------------------


@dataclass
class Change:
    key: str  # "flow weekly", "setting config/post.toml", "table", "requests", "person john-carter"
    action: str  # who may agree to it
    said: list[str] = field(default_factory=list)
    more: list[str] = field(default_factory=list)  # what is in something new: shown before anybody says yes to it
    now: object = None
    person: str = ""
    only_ways: bool = False  # only how they are reached: their own word, by a way they had, is enough
    gone: bool = False


def _plain(value):
    return json.loads(json.dumps(value, default=str))


def _toml(path: Path):
    try:
        return _plain(tomllib.loads(path.read_text(encoding="utf-8")))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        return {"": "it cannot be read"}  # which `kit check` says too


def _flat(value, at: str = "") -> dict:
    if isinstance(value, dict) and value:
        return {k: v for key, held in value.items() for k, v in _flat(held, f"{at}.{key}" if at else str(key)).items()}
    return {at: value}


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
            what = f"flows/{name}.toml" if kind == "flow" else name
            said = ([f"{what} is new"] if name not in was else [f"{what} is gone"] if name not in now else [f"{what}: {line}" for line in _differs(was[name], now[name])])
            more = [f"{what}: {line.removesuffix(' is new')}" for line in _differs({}, now[name])] if name not in was else []
            out.append(Change(f"{kind} {name}", action, said, more, now.get(name), gone=name not in now))
    for key, where, now in (("table", f"config/{who_may.FILE}", _plain(who_may.written())), ("requests", "config/requests.toml", _requests())):
        if not _same(held.get(key) or {}, now):
            out.append(Change(key, "change_this", [f"{where}: {line}" for line in _differs(held.get(key), now)], now=now))
    agreed_people, here = _people_lock(), {r["id"]: r for r in people.all_records()}
    for person_id in sorted({*agreed_people, *here}):
        was, record = agreed_people.get(person_id), here.get(person_id)
        now = _person_now(record) if record else None
        if was == now:
            continue
        change = Change(f"person {person_id}", "change_people", now=now, person=person_id, gone=record is None)
        if record is None:
            change.said = [f"{person_id} is no longer written down"]
        elif was is None:
            titles, also = ", ".join(now["titles"]), ", ".join(record.get("also_called", ()))
            change.said = [f"{record.get('name')} is new{f', with the title {titles}' if titles else ''}{f', also called {also}' if also else ''}, reached by {', '.join(now['reach']) or 'nothing yet'}"]
        else:
            name = record.get("name") or person_id
            if was["titles"] != now["titles"]:
                change.said += [f"{name} has the title {t} now" for t in now["titles"] if t not in was["titles"]] + [f"{name} no longer has the title {t}" for t in was["titles"] if t not in now["titles"]]
            if was["names"] != now["names"]:
                change.said.append(f"what {name} is called changed ({', '.join([name, *record.get('also_called', ())])})")
            for way in dict.fromkeys((*was["reach"], *now["reach"])):
                if was["reach"].get(way) != now["reach"].get(way):
                    change.said.append(f"{name} is " + (f"reached by {way} now" if way not in was["reach"] else f"no longer reached by {way}" if way not in now["reach"] else f"reached by {way} in another place than before (`uv run kit people show {person_id}` says where)"))
            if not change.said:  # the same titles in another order
                continue
            change.only_ways = was["titles"] == now["titles"] and was["names"] == now["names"]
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


def in_short(limit: int = 6) -> list[str]:
    """For the commands that are run each week: that something changed without a word, and what to do."""
    found = changes()
    if not found:
        return []
    said = [line for change in found for line in change.said]
    lines = [f"changed, and nobody who may has said yes to it: {line if len(line) < 300 else line[:297] + '...'}" for line in said[:limit]]
    if len(said) > limit:
        lines.append(f"and {len(said) - limit} more changes")
    return [*lines, f"`{HOW}` says what each is, whose word it takes, and how to give it"]


def stops(flow, step, answered=None) -> str:
    """Why a step is not to be done now: its flow, or a setting of its tool or of the provider it
    goes through, was changed and nobody who may has agreed. "" when it may go on."""
    if not (found := changes()):
        return ""
    keys = {c.key for c in found}
    if flow is not None and f"flow {flow.name}" in keys:
        return f"flows/{flow.name}.toml was changed, and nobody who may has said yes to that: {HOW}"
    if step is None or not step.tool:
        return ""
    from . import flows, rules, tools

    tool = tools.every().get(step.tool)
    if tool is None:
        return ""
    values = tools.settings_for(tool, step.settings)
    provider = tools.provider_of(tool, values) if tool.kind == "provider" else None
    named = [tool.name, provider.name if provider else "", str(values.get("answered_by") or "")]
    for name in filter(None, dict.fromkeys(named)):
        for file in (f"config/{name}.toml", f"config/{name}.prompt.md"):
            if f"setting {file}" in keys:
                return f"{file} was changed, and nobody who may has said yes to that: {HOW}"
    if flows.is_posting(step) or tool.name in ("save", "send", "make-website"):  # what a check of the church's keeps from going out
        for check in rules.every():
            if f"setting config/{check}.toml" in keys:
                return f"config/{check}.toml says how a check is kept. It was changed, and nobody who may has said yes to that: {HOW}"
    return ""


# The word ---------------------------------------------------------------------------------------


def _mark_of(found: list[Change]) -> str:
    return hashlib.sha256(json.dumps([[c.key, c.now] for c in found], sort_keys=True).encode()).hexdigest()[:16]


def show() -> list[str]:
    """Each change whole, with whose word it takes; what is shown is noted, so that a word is
    never taken for something nobody was shown."""
    found = changes()
    if not found:
        return ["Everything is as it was agreed to."]
    out = ["Changed, and nobody who may has said yes to it yet. Put it to them in plain words, what will be different and not the lines of a file, and ask what they say to it:", ""]
    for action in dict.fromkeys(c.action for c in found):
        mine = [c for c in found if c.action == action]
        out += [f"  {line}" for c in mine for line in (*c.said, *(f"  {more}" for more in c.more))]
        out += [f"    whose word: {whom_for(action)}", ""]
        for c in mine:
            if c.only_ways:
                had = (_people_lock().get(c.person) or {}).get("reach", {})
                out.insert(len(out) - 1, f"    or {next((p.name for p in people.every() if p.id == c.person), '') or c.person}'s own word, for how they are reached, by a way they had: {', '.join(had) or 'none'} (`uv run kit people show {c.person}` says where that was)")
    if known := [c.key.removeprefix("flow ") for c in found if c.key.startswith("flow ") and c.now and (lock().get("flows") or {}).get(c.key.removeprefix("flow "))]:
        out += ["Show a change to a flow before they answer. This makes a picture of it, before and after:", *(f"  uv run kit map {name} --was agreed" for name in known), ""]
    out += [f"When they have said yes to this, in words about this: {HOW} --by WHO --way WAY --words \"...\"",
            "Only what they really wrote goes in --words. If one who may asked you for exactly this, in words of their own, those are the yes: do not ask twice.",
            "It covers what is above and nothing else. If they say no, put the files back as they were (`git diff` shows them)."]
    records.write_json(SHOWN, {"mark": _mark_of(found)})
    return out


def agree(by: str, way: str, words: str) -> list[str]:
    """Take somebody's word for what changed, as far as it is theirs to give. The caller holds the books."""
    found = changes()
    if not found:
        return ["Everything is as it was agreed to: there is nothing to say yes to."]
    if not words.strip():
        raise SystemExit("Give what they said, in their own words: --words \"...\"")
    if _json(SHOWN).get("mark") != _mark_of(found):
        raise SystemExit("\n".join([*show(), "", "Nothing was recorded: this is what there is to agree to now, and it had not been shown. If this is what they said yes to, run the same command again."]))
    person, rules = people.find(by), table()
    had = (_people_lock().get(person.id) or {}).get("reach", {})
    theirs = [c for c in found if may(person, c.action, rules) and way in person.ways or c.only_ways and c.person == person.id and way in had]
    if not theirs:
        if not any(may(person, c.action, rules) for c in found):
            raise SystemExit(f"{person.name or person.id} may agree to none of this. " + " ".join(dict.fromkeys(f"To {who_may.ACTIONS[c.action]}: {whom_for(c.action)}." for c in found)))
        check_way(person, way)
    _take(theirs, person, way, words)
    left = [c for c in found if c not in theirs]
    out = [f"agreed to by {person.name or person.id}, by {way}: {line}" for c in theirs for line in c.said]
    for change in left:
        out += [f"not theirs to agree to, so it still waits: {line}. To ask: {whom_for(change.action)}" for line in change.said]
    return out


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
        into = {"flow": held["flows"], "setting": held["settings"], "person": folk}.get(kind)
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
    at = history.now()
    # The second, and then the time as fine as the machine has it: two words of one second are read in the order they were given.
    stamp = f"{at[:19].replace(':', '-')}.{time.time_ns()}-{hashlib.sha256(json.dumps([at, word], sort_keys=True).encode()).hexdigest()[:6]}"
    records.write_json(FOLDER / "words" / f"{stamp}.json", {"at": at, **word})
    on = {"people_on": platform.node()} if contracts.kept(KIND) == "machine" and platform.node() else {}
    records.write_json(TABLE, {"table": held["table"], "requests": held["requests"], **on})  # last: with it, it has begun
    _forget()


def begin(record: dict) -> None:
    """The church's first admin: everything counts from now on as it stands. Nobody is there yet whose word it could take."""
    folk = {r["id"]: _person_now(r) for r in people.all_records()}
    held = {"table": _plain(who_may.written()), "requests": _requests(), "flows": _flows(), "settings": _settings()}
    if record["id"] not in folk or not _somebody_left(held, folk):
        raise SystemExit("The first person to count has to be one who may change who may do what, with a way to reach them: "
                         "uv run kit people add \"NAME\" --title admin --reach chat")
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
    """While the kit itself rewrites the church's files (`kit migrate`): what was agreed to before is agreed to after."""
    waited = {c.key for c in changes()}
    yield
    _forget()
    # A file that waited for a word and has another name now waits under that one: which it is, is not guessed.
    renamed = any(not (ROOT / key.partition(" ")[2]).exists() for key in waited if key.startswith("setting ")) if waited else False
    known = {f"setting {name}" for name in lock()["settings"]} if TABLE.exists() else set()
    if begun() and (mine := [c for c in changes() if c.key not in waited and not (renamed and c.key.startswith("setting ") and c.key not in known)]):
        _take(mine, None, "", "", why)
