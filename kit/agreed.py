"""What somebody who may has agreed to: the church's flows, its settings, its people's titles and
ways, and the table of who may do what, as they were when the word was given.

It begins with the church's first admin. Until then there is none of this, and nothing in the
kit asks for it. data/agreed/agreed.json holds the values and not the files' text: a comment, or
another order of the lines, is no change. How somebody is reached is held as a mark that says
nothing. What is under [setup] is no setting: it is what somebody has seen to work.

A change without a word is said, what hangs on it stops, and one command agrees to all of it once
somebody who may has said so (`uv run kit agree`). Until then the table, the titles and the ways
that count are the ones agreed to.

This makes a change seen. It is no wall against the agent, nor against anybody who can write to
the repository: who can is GitHub's to say (docs/people.md).
"""

from __future__ import annotations

import copy
import hashlib
import json
import tomllib
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

from . import CONFIG, DATA, FLOWS, ROOT, WORK
from . import contracts, history, people, records, who_may
from .people import KIND, Person
from .who_may import fold

FILE = DATA / "agreed" / "agreed.json"
SHOWN = WORK / "_kit" / "agree.json"
WORDS = 40  # how many of the words given are kept here; git has those before
HOW = "uv run kit agree"


def _people_files() -> tuple[Path, Path]:
    """Where the people's part is, and where it is not: beside the people, wherever they are kept."""
    both = (DATA / "agreed" / "people.json", WORK / KIND / "agreed.json")
    return both if KIND not in contracts.types() or contracts.kept(KIND) == "repository" else both[::-1]


_read: dict = {}  # a file as it was read, by its place, while it stays the same


def _json(path: Path) -> dict:
    try:
        held = path.stat()
        mark_ = (held.st_mtime_ns, held.st_size)
        if _read.get(path, ("",))[0] != mark_:
            said = json.loads(path.read_text(encoding="utf-8"))
            _read[path] = (mark_, said if isinstance(said, dict) else {})
        return _read[path][1]
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as err:
        raise SystemExit(f"{path.relative_to(ROOT).as_posix()} cannot be read ({err}). It is what the church agreed to, so nothing goes on without it: put back the last one that was saved.") from None


def begun() -> bool:
    """Whether the church has had an admin. Before that nothing here holds anything up."""
    return FILE.exists()


def lock() -> dict:
    return _json(FILE)


def _people_lock() -> dict:
    here, other = _people_files()
    return _json(here if here.exists() else other)


def mark(person_id: str, value: str) -> str:
    return hashlib.sha256(f"{person_id}\n{value}".encode()).hexdigest()[:16]


def _person_now(record: dict) -> dict:
    names = [record.get("name", ""), *record.get("also_called", ())]
    return {"titles": list(record.get("titles", ())), "names": [mark(record["id"], fold(n)) for n in names],
            "reach": {e["by"]: mark(record["id"], e.get("at", "")) for e in record.get("reach", ())}}


def stamp_of_people() -> tuple:
    """What `people.every` hangs on beside the people themselves."""
    return tuple((str(p), s.st_mtime_ns, s.st_size) for p in (FILE, *_people_files()) if p.exists() and (s := p.stat()))


def all_as_agreed(here: list[dict]) -> list[Person]:
    has, held = begun(), _people_lock()
    return [_as_agreed(record, has, held.get(record["id"])) for record in here]


def _as_agreed(record: dict, has: bool, held: dict | None) -> Person:
    """Somebody with the titles and the ways that were agreed to."""
    name, also, reach = record.get("name", ""), record.get("also_called", ()), [(e["by"], e.get("at", "")) for e in record.get("reach", ()) if isinstance(e, dict) and e.get("by")]
    if not has:
        return Person(record["id"], name, tuple(record.get("titles", ())), tuple(reach), tuple(also), record)
    held = held or {"titles": [], "names": [], "reach": {}}
    good = lambda n: mark(record["id"], fold(n)) in held["names"]
    return Person(record["id"], name if good(name) else "", tuple(held["titles"]),
                  tuple((by, at) for by, at in reach if held["reach"].get(by) == mark(record["id"], at)), tuple(n for n in also if good(n)), record)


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
    return f"{person.name or person.id} ({', then '.join(person.ways) or 'no way to reach them is written down'})"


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
        waits = any(e.get("by") == way for e in person.record.get("reach", ()))
        raise SystemExit(f"{person.name or person.id} is not written down with the way {way!r}" + (", or how they are reached by it was changed and nobody has agreed to that" if waits else "")
                         + f", so an answer by it is not taken. Their ways: {', '.join(person.ways) or 'none'}.")


# What changed ---------------------------------------------------------------------------------


@dataclass
class Change:
    key: str  # "flow weekly", "setting config/post.toml", "table", "requests", "person john-carter"
    action: str  # who may agree to it
    said: list[str] = field(default_factory=list)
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


def _differs(was, now) -> list[str]:
    """What is not the same, a line for each value."""
    old, new = _flat(was or {}), _flat(now or {})
    show = lambda v: json.dumps(v, ensure_ascii=False) if len(json.dumps(v, ensure_ascii=False)) < 200 else json.dumps(v, ensure_ascii=False)[:197] + "..."
    out = []
    for key in dict.fromkeys((*old, *new)):
        if key and old.get(key) != new.get(key):
            out.append(f"{key}: " + (f"{show(old[key])} is gone" if key not in new else f"{show(new[key])} is new" if key not in old else f"{show(old[key])} is now {show(new[key])}"))
    return out


def _requests() -> dict:
    return _toml(CONFIG / "requests.toml") if (CONFIG / "requests.toml").exists() else {}


def _flows() -> dict:
    return {p.stem: _toml(p) for p in sorted(FLOWS.glob("*.toml"))} if FLOWS.is_dir() else {}


def _settings() -> dict:
    """Every file of settings by its place, but for the table, which has a line of its own."""
    found = [*(p for p in sorted(CONFIG.glob("*.toml")) if p.name not in (who_may.FILE, "requests.toml")), ROOT / "church.toml"] if CONFIG.is_dir() else [ROOT / "church.toml"]
    out = {p.relative_to(ROOT).as_posix(): {k: v for k, v in _toml(p).items() if k != "setup"} for p in found if p.exists()}
    return {k: v for k, v in out.items() if v}


def _stamp() -> tuple:
    held = [ROOT / "church.toml", FILE, *_people_files(), *(p for folder in (FLOWS, CONFIG) if folder.is_dir() for p in folder.glob("*.toml"))]
    return (len(people.all_records()), people._held.get("turn"), *((str(p), s.st_mtime_ns, s.st_size) for p in sorted(held) if p.exists() and (s := p.stat())))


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
            if was.get(name) == now.get(name):
                continue
            what = f"flows/{name}.toml" if kind == "flow" else name
            said = ([f"{what} is new"] if name not in was else [f"{what} is gone"] if name not in now else [f"{what}: {line}" for line in _differs(was[name], now[name])])
            out.append(Change(f"{kind} {name}", action, said, now.get(name), gone=name not in now))
    for key, where, now in (("table", f"config/{who_may.FILE}", _plain(who_may.written())), ("requests", "config/requests.toml", _requests())):
        if (held.get(key) or {}) != now:
            out.append(Change(key, "change_this", [f"{where}: {line}" for line in _differs(held.get(key), now)], now))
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
            titles = ", ".join(now["titles"])
            change.said = [f"{record.get('name')} is new{f', with the title {titles}' if titles else ''}, reached by {', '.join(now['reach']) or 'nothing yet'}"]
        else:
            name = record.get("name") or person_id
            if was["titles"] != now["titles"]:
                change.said += [f"{name} has the title {t} now" for t in now["titles"] if t not in was["titles"]] + [f"{name} no longer has the title {t}" for t in was["titles"] if t not in now["titles"]]
            if was["names"] != now["names"]:
                change.said.append(f"what {name} is called changed ({', '.join([name, *record.get('also_called', ())])})")
            for way in dict.fromkeys((*was["reach"], *now["reach"])):
                if was["reach"].get(way) != now["reach"].get(way):
                    change.said.append(f"{name} is " + (f"reached by {way} now" if way not in was["reach"] else f"no longer reached by {way}" if way not in now["reach"] else f"reached by {way} in another place than before"))
            if not change.said:  # the same titles in another order
                continue
            change.only_ways = was["titles"] == now["titles"] and was["names"] == now["names"]
        out.append(change)
    return out


def in_short(limit: int = 6) -> list[str]:
    """For the commands that are run each week: that something changed without a word, and what to do."""
    found = changes()
    if not found:
        return []
    said = [line for change in found for line in change.said]
    lines = [f"changed, and nobody who may has said yes to it: {line}" for line in said[:limit]]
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
    from . import tools

    tool = tools.every().get(step.tool)
    if tool is None:
        return ""
    values = tools.settings_for(tool, step.settings)
    provider = tools.provider_of(tool, values) if tool.kind == "provider" else None
    named = [tool.name, provider.name if provider else "", str(values.get("answered_by") or "")]
    for name in filter(None, dict.fromkeys(named)):
        if f"setting config/{name}.toml" in keys:
            return f"config/{name}.toml was changed, and nobody who may has said yes to that: {HOW}"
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
        out += [f"  {line}" for c in mine for line in c.said]
        out += [f"    whose word: {whom_for(action)}", ""]
        for c in mine:
            if c.only_ways:
                had = (_people_lock().get(c.person) or {}).get("reach", {})
                out.insert(len(out) - 1, f"    or {next((p.name for p in people.every() if p.id == c.person), '') or c.person}'s own word, for how they are reached, by a way they had: {', '.join(had) or 'none'} (`uv run kit people show {c.person}` says where that was)")
    out += [f"When they have said yes to this, in words about this: {HOW} --by WHO --way WAY --words \"...\"",
            "If they say no, put the files back as they were (`git diff` shows them)."]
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
        into = {"flow": held.setdefault("flows", {}), "setting": held.setdefault("settings", {}), "person": folk}.get(kind)
        if into is None:
            held[kind] = change.now
        elif change.gone:
            into.pop(name, None)
        else:
            into[name] = change.now
    if not _somebody_left(held, folk):
        raise SystemExit("Nothing was recorded: after this nobody who can be reached could change who may do what, and there is always one who can (an admin, unless the table says otherwise).")
    if taken:
        by = person.name or person.id if person and contracts.kept(KIND) == "repository" else "somebody who may" if person else ""
        held["words"] = [*held.get("words", []), {"at": history.now(), **({"by": by, "way": way, "words": words.strip()} if person else {"why": why}), "to": [c.key if c.action != "change_people" else "people" for c in taken]}][-WORDS:]
        held["words"][-1]["to"] = list(dict.fromkeys(held["words"][-1]["to"]))
    _write(held, folk)


def _write(held: dict, folk: dict) -> None:
    here, other = _people_files()
    records.write_json(here, dict(sorted(folk.items())))
    other.unlink(missing_ok=True)
    records.write_json(FILE, {key: held.get(key) or ([] if key == "words" else {}) for key in ("words", "table", "requests", "flows", "settings")})
    _known.clear()
    _read.clear()
    people.forget()


def begin(record: dict) -> None:
    """The church's first admin: everything counts from now on as it stands. Nobody is there yet whose word it could take."""
    folk = {r["id"]: _person_now(r) for r in people.all_records()}
    held = {"table": _plain(who_may.written()), "requests": _requests(), "flows": _flows(), "settings": _settings(),
            "words": [{"at": history.now(), "why": "the church's first admin was written down, and everything was taken as it stood"}]}
    if record["id"] not in folk or not _somebody_left(held, folk):
        raise SystemExit("The first person to count has to be one who may change who may do what, with a way to reach them: "
                         "uv run kit people add \"NAME\" --title admin --reach chat")
    _write(held, folk)


def instead(record: dict, why: str) -> None:
    """Somebody has the place of an admin who has gone. Nobody's word is taken for it, and it is said so where it is kept."""
    held, folk = copy.deepcopy(lock()), dict(_people_lock())
    folk[record["id"]] = _person_now(record)
    held["words"] = [*held.get("words", []), {"at": history.now(), "why": f"an admin was made without anybody's word: {why}", "to": ["people"]}][-WORDS:]
    if not _somebody_left(held, folk):
        raise SystemExit("Nothing was recorded: they need the title admin, or whichever the table names for `change_this`, and a way to reach them.")
    _write(held, folk)


@contextmanager
def carried(why: str):
    """While the kit itself rewrites the church's files (`kit migrate`): what was agreed to before is agreed to after."""
    waited = {c.key for c in changes()}
    yield
    _known.clear()
    _read.clear()
    people.forget()
    if begun() and (mine := [c for c in changes() if c.key not in waited]):
        _take(mine, None, "", "", why)
