"""The fields of a record: what one says, when it's there, what's out of date, and how one is saved with where it came from."""

from __future__ import annotations

import copy
import uuid
from pathlib import Path

from . import VERSION, Refused, clock, files, log
from .church import OWN_FILES, Church, links_to
from .shapes import Broken, whole

READS = {"sermons": "sermon", "services": "service", "songs": "song", "clips": "clip", "people": "person"}  # and topics, look, church, files, own
KEPT = ("id", "type", "sources")
NO_FILE = "its file isn't on this computer"
TEXTS = ("title", "words")  # what a post remembers for itself


def split(name: str) -> tuple[str, list[str]]:
    kind, *path = name.split(".")
    return kind, path


def source_key(path: list[str]) -> str:
    """The line under `sources` that a field belongs to: most have one of their own, and so has each text of a post."""
    if path[0] == "posts" and len(path) > 3:
        return ".".join(path[:4])
    return ".".join(path[:2]) if path[0] == "own" else path[0]


def dig(value, path: list[str]):
    for part in path:
        value = value.get(part) if isinstance(value, dict) else None
    return value


def put(record: dict, path: list[str], value) -> None:
    for part in path[:-1]:
        record = record.setdefault(part, {})
    if value is None:
        record.pop(path[-1], None)
    else:
        record[path[-1]] = value


# What a name means ------------------------------------------------------------------------
def value(church: Church, ref: str | None, name: str):
    """What a field says now. With a `*` in its name, it's a list. A link to another record is followed."""
    kind, path = split(name)
    if kind == "church":
        held = church.settings if path[0] in church.settings else church.record("church/church")
        return dig(held, path)
    if ref is None or ref.partition("/")[0] != kind:
        return None
    return _walk(church, church.shape(kind), church.record(ref), path)


def _walk(church: Church, shape: dict, held, path: list[str]):
    for n, part in enumerate(path):
        if part == "*":
            rows = held.values() if isinstance(held, dict) else held or []
            inner = whole(shape.get("items") or shape.get("additionalProperties") or {})
            return [_walk(church, inner, r, path[n + 1:]) for r in rows]
        shape = whole(whole(shape).get("properties", {}).get(part) or whole(shape).get("additionalProperties") or {})
        held = held.get(part) if isinstance(held, dict) else None
        if held is not None and path[n + 1:] and links_to(shape, part):
            return value(church, f"{part}/{held}", ".".join([part, *path[n + 1:]]))
    return held


def file_of(church: Church, ref: str, name: str) -> Path | None:
    """The file of a field, if it's one that has a file. It doesn't have to be there."""
    kind, path = split(name)
    if len(path) == 2 and church.link(kind, path[0]) and (there := church.record(ref).get(path[0])):
        return file_of(church, f"{path[0]}/{there}", f"{path[0]}.{path[1]}")
    held, shape = value(church, ref, name), church.field(name) or {}
    if not isinstance(held, dict) or not held.get("file") or "x-kept" not in shape:
        return None
    if name in OWN_FILES:
        folder, before = OWN_FILES[name]
        return church.path(folder) / held["file"].removeprefix(before)
    return church.path(f"work/{ref}") / held["file"]


def only_here(church: Church, name: str) -> bool:
    return (church.field(name) or {}).get("x-kept") == "this computer"


def reads(church: Church, word: str, provider: str = ""):
    """What a contract names under `reads`: everything of a kind, or something about the church."""
    if word in READS:
        return [held for _, held in church.records(READS[word])]
    if word == "topics":
        return church.read("data/topics.json") if church.path("data/topics.json").exists() else []
    if word == "church":
        return church.settings
    if word == "own":
        return {k: [v for _, v in church.records(k)] for k in church.kinds()[7:]}
    return church.path("design" if word == "look" else f"resources/{provider}")


def print_of(church: Church, ref: str, key: str) -> str:
    """A mark of exactly what a field says, with what's in its file if that's a small one of its own."""
    name = f"{ref.partition('/')[0]}.{key}"
    held = _media(church, ref, key) if key.startswith("media.") else value(church, ref, name)
    if name in OWN_FILES and (there := file_of(church, ref, name)):
        return files.mark([held, files.mark_file(there) if there.is_file() else None])
    return files.mark(held)


def _media(church: Church, ref: str, key: str):
    return next((m for m in church.record(ref).get("media", []) if m.get("id") == key[6:]), None)


def mark(church: Church, ref: str | None, name: str, provider: str = "") -> int | str:
    """Which version of something there is now. For another record, or inside a field, it's a mark of what it says."""
    kind, path = split(name)
    if not path:
        held = reads(church, name, provider)
        if isinstance(held, Path):
            held = [[p.relative_to(held).as_posix(), files.mark_file(p)] for p in sorted(held.rglob("*")) if p.is_file()]
        return files.mark(held)
    if ref and ref.partition("/")[0] == kind and source_key(path) == ".".join(path):
        if source := church.record(ref).get("sources", {}).get(".".join(path)):
            return source["version"]
    return files.mark(value(church, ref, name))


# When a field is there ----------------------------------------------------------------------
def out_of_date(church: Church, ref: str, key: str) -> bool:
    """Whether something it was made from says something else now. What a person gave never is."""
    source = church.record(ref).get("sources", {}).get(key, {})
    if source.get("by") in (None, "person", "hand"):
        return False
    provider = source.get("tool", "").partition(".")[0]
    return any(mark(church, ref, n, provider) != was for n, was in source.get("made_from", {}).items())


def lacks(church: Church, ref: str | None, name: str, for_its_maker: bool = False) -> str | None:
    """None if a field is there, or why it isn't. Whoever makes it doesn't wait for the yes to it."""
    try:
        held = value(church, ref, name)
        if held in (None, "", [], {}) or isinstance(held, list) and "*" in name and None in held:
            return "it's empty"
        kind, path = split(name)
        shape = church.field(name)
        if shape and "*" not in name and church.problems(shape, held):
            return "what it says doesn't fit"
        if kind == "church" and path[0] in church.settings:
            return None
        if ref and len(path) > 1 and church.link(kind, path[0]):
            return lacks(church, f"{path[0]}/{church.record(ref)[path[0]]}", ".".join(path), for_its_maker)
        home = "church/church" if kind == "church" else ref
        source = church.record(home).get("sources", {}).get(source_key(path), {})
        if not for_its_maker and source.get("approval", {}).get("state", "yes") != "yes":
            return "it has no yes yet"
        if out_of_date(church, home, source_key(path)):
            return "it's out of date"
        if (there := file_of(church, home, name)) and not there.exists():
            return NO_FILE
    except Broken as err:
        return str(err)
    return None


# Saving -------------------------------------------------------------------------------------
def came_from(by: str, version: int, at: str, **more) -> dict:
    return {"version": version, "by": by, **{k: v for k, v in more.items() if v is not None}, "churchkit": VERSION, "at": at}


def keep_old(church: Church, ref: str, key: str) -> None:
    """Keeps what a field said, before it says something else: words, and pictures and the like."""
    source, name = church.record(ref).get("sources", {}).get(key), f"{ref.partition('/')[0]}.{key}"
    held = value(church, ref, name)
    there = file_of(church, ref, name) if name in OWN_FILES else None
    if not source or not (isinstance(held, str) or there and there.is_file()):
        return
    path = church.path(f"data/versions/{ref}/{key}/{source['version']}{there.suffix if there else '.txt'}")
    if not path.exists():
        files.place(there, path) if there else files.write(path, held)


def place_file(church: Church, ref: str, key: str, held: dict, source: Path, version: int) -> dict:
    """Puts the file of a field where it belongs, and says so in what the record says about it. Each version of a big file has a name of its own."""
    name, (kind, _, which) = f"{ref.partition('/')[0]}.{key}", ref.partition("/")
    if name in OWN_FILES:
        folder, before = OWN_FILES[name]
        files.place(source, church.path(folder) / f"{which}{source.suffix}")
        return {**held, "file": f"{before}{which}{source.suffix}"}
    new = f"{key.replace('.', '-')}{f'.{version}' if version > 1 else ''}{source.suffix}"
    files.place(source, church.path(f"work/{ref}") / new)
    return {**held, "file": new}


def give(church: Church, ref: str, name: str, said, who: str, file: Path | None = None) -> bool:
    """Saves what a person said. With None, their word is taken off again. The line in the log comes first."""
    kind, path = split(name)
    key, record = ".".join(path), copy.deepcopy(church.record(ref))
    source = record.get("sources", {}).get(key, {})
    if (shape := church.field(name)) is None or path[0] in KEPT or source_key(path) != key and path[0] != "media":
        raise Refused(f"There's no field {name} that someone can give. `churchkit field list --kind {kind}` has them all.")
    version = source.get("version", 0) + 1
    was = value(church, ref, name)
    if said is not None:
        if file:
            said = {**said, "file": file.name}
        if wrong := church.problems(shape, said):
            raise Refused(f"{name}: {wrong[0]}")
        if said == was and source.get("by") == "person" and not file:
            return False
    elif was is None:
        return False
    keep_old(church, ref, key)
    what = "taken-off" if said is None else "corrected" if was is not None else "given"
    if not log.is_there(church, about=ref, field=key, version=version, who=who, what=what):
        log.add(church, ref, what, who, field=key, version=version)
    if file:
        said = place_file(church, ref, key, said, file, version)
    put(record, path, said)
    record.setdefault("sources", {})[key] = came_from("person", version, clock.stamp(), who=who)
    church._records[ref] = record
    record["sources"][key]["print"] = print_of(church, ref, key)
    church.keep(ref, record)
    return True


def begin(church: Church, kind: str, given: dict, who: str) -> str:
    """Begins a record with what a person said."""
    ref = f"{kind}/{uuid.uuid4()}"
    record = {"id": ref.partition("/")[2], "type": kind, **given, "sources": {}}
    for key, held in given.items():
        record["sources"][key] = came_from("person", 1, clock.stamp(), who=who, print=files.mark(held))
    if wrong := church.problems(church.shape(kind), record):
        raise Refused(f"A {kind} can't begin like that: {wrong[0]}. A field is given like --date 2026-03-08.")
    for key in given:
        log.add(church, ref, "given", who, field=key, version=1)
    church.keep(ref, record)
    return ref


def by_hand(church: Church, ref: str) -> list[str]:
    """Finds what someone changed in the file. It's the next version of that field, and nobody's word."""
    record = church.record(ref)
    keys = [f"own.{k}" for k in record.get("own", {})] + [k for k in record if k not in (*KEPT, "own", "posts", "media")]
    keys += [f"posts.{p}.{t}.{x}" for p, tools in record.get("posts", {}).items() for t, held in tools.items() for x in TEXTS if x in held]
    keys += [f"media.{m['id']}" for m in record.get("media", []) if m.get("id")]
    sources, changed = record.get("sources", {}), {}
    for key in dict.fromkeys([*keys, *sources]):
        now, source = print_of(church, ref, key), sources.get(key, {})
        if source.get("print", now) != now or not source:
            changed[key] = came_from("hand", source.get("version", 0) + 1, clock.stamp(), print=now)
    if changed:
        for key, source in changed.items():
            gone = key not in keys
            what = "taken-off" if gone else "corrected" if key in sources else "given"
            if not log.is_there(church, about=ref, field=key, version=source["version"], who="hand"):
                log.add(church, ref, what, "hand", field=key, version=source["version"], words="Changed in the file, and nobody knows by whom")
        church.keep(ref, {**record, "sources": {**sources, **changed}})
    return list(changed)
