"""The contracts: every type of thing the kit keeps a record of, every piece of its data
and every task, read from contracts/.

A type is a kind of thing with a record of its own: a sermon, an order of service. It
says how one is told from another, which pieces it has and where its record is kept.
A piece has one fixed shape. A task says which pieces it needs, which it may use when
they are there, which it always gives, which it gives when they are there to be found,
and which it takes and hands back changed. Tools fulfil
tasks; flows put tools in order. Nothing here knows about any particular tool.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, datetime
from functools import lru_cache

from jsonschema import Draft202012Validator, FormatChecker

from . import CONTRACTS, CUSTOM, CUSTOM_PREFIX
from .bible import find_refs


WIDER = ("start", "collection", "church")  # the scopes that are not one thing at a time
SERMON = "sermon"  # the type a flow, a task or a church's own piece is for when it does not say


@dataclass(frozen=True)
class Type:
    name: str
    title: str
    about: str
    told_by: tuple[str, ...]  # the pieces that tell one from another; each must be there from the start
    pieces: tuple[str, ...]
    kept: str  # "repository", or "here": on this machine only, never sent


@dataclass(frozen=True)
class Piece:
    name: str
    title: str
    about: str
    kept: str  # "record", "file", "work" or "derived"
    on_record: str
    schema: dict = field(hash=False, compare=False)
    on: str = ""  # for a church's own piece: the type it is added to


@dataclass(frozen=True)
class Task:
    name: str
    title: str
    about: str
    scope: str  # a type's name (one of them at a time), "start" (begins them), "collection" (works on all of them) or "church" (on no data)
    needs: tuple[str, ...]
    uses: tuple[str, ...]
    gives: tuple[str, ...]  # what it always hands back when the work is done
    may_give: tuple[str, ...]  # what it hands back when it is there to be found
    changes: tuple[str, ...]
    on: str = SERMON  # the type of thing it works on: the scope, where that is a type

    shows: tuple[str, ...] = ()  # the pieces that show in what it makes; "recording.fingerprint" is one part of a piece

    @property
    def single(self) -> bool:
        """Whether it works on one sermon, or one of another type, at a time."""
        return self.scope not in WIDER

    @property
    def can_give(self) -> tuple[str, ...]:
        return (*self.gives, *self.may_give)


_formats = FormatChecker()


@_formats.checks("date")
def _is_date(value) -> bool:
    if not isinstance(value, str):
        return True
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return len(value) == 10


@_formats.checks("date-time")
def _is_time(value) -> bool:
    if not isinstance(value, str):
        return True
    try:
        datetime.fromisoformat(value)
    except ValueError:
        return False
    return "T" in value


@_formats.checks("scripture")
def _is_scripture(value) -> bool:
    return not isinstance(value, str) or bool(find_refs(value, strict=True))


_TYPE_KEYS = ("name", "title", "about", "told_by", "pieces", "kept")
_PIECE_KEYS = ("name", "title", "about", "kept", "on_record", "schema", "on")
_TASK_KEYS = ("name", "title", "about", "on", "scope", "needs", "uses", "gives", "may_give", "changes", "shows")
_broken: list[str] = []  # custom contract files that could not be used, for problems()


def where(name: str, folder: str) -> str:
    """The file a piece or task is written in, for a message: contracts/pieces/title.json,
    or custom/pieces/questions.json for one the church made."""
    if name.startswith(CUSTOM_PREFIX):
        return f"custom/{folder}/{name[len(CUSTOM_PREFIX):]}.json"
    return f"contracts/{folder}/{name}.json"


def _read(folder: str, keys: tuple[str, ...]) -> list[dict]:
    """The kit's contracts of one kind, then the church's own. A church's file is named
    for the piece or task without the prefix; the kit puts the prefix on."""
    found = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((CONTRACTS / folder).glob("*.json"))]
    for path in sorted((CUSTOM / folder).glob("*.json")) if (CUSTOM / folder).is_dir() else []:
        spot = f"custom/{folder}/{path.name}"
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as err:
            _broken.append(f"{spot}: cannot be read as JSON ({err}).")
            continue
        if not isinstance(raw, dict) or raw.get("name", path.stem) != path.stem:
            _broken.append(f"{spot}: 'name' should be {path.stem!r}, the file's name. The kit puts {CUSTOM_PREFIX!r} in front itself.")
            continue
        missing = [k for k in ("title", "about") if not raw.get(k)]
        extra = [k for k in raw if k not in keys]
        if missing or extra:
            _broken.append(f"{spot}: " + "; ".join(filter(None, [
                missing and "is missing " + ", ".join(f"'{k}'" for k in missing),
                extra and "has what the kit does not know: " + ", ".join(f"'{k}'" for k in extra)])) + ".")
            continue
        raw["name"] = CUSTOM_PREFIX + path.stem
        found.append(raw)
    return found


@lru_cache(maxsize=1)
def types() -> dict[str, Type]:
    """Every type, by name: the kit's own, then the church's in custom/types/. A piece of
    the church's own that no type lists belongs to the type it names in `on`, or to a
    sermon."""
    raw = {}
    for t in _read("types", _TYPE_KEYS):
        t.setdefault("kept", "repository")
        for key in ("told_by", "pieces"):
            t[key] = list(t.get(key, ()))
        raw[t["name"]] = t
    listed = {p for t in raw.values() for p in t["pieces"]}
    for piece in pieces().values():
        home = piece.on or (SERMON if is_custom(piece.name) and piece.name not in listed else "")
        if home in raw and piece.name not in raw[home]["pieces"]:
            raw[home]["pieces"].append(piece.name)
    return {name: Type(**{**t, "told_by": tuple(t["told_by"]), "pieces": tuple(t["pieces"])}) for name, t in raw.items()}


@lru_cache(maxsize=1)
def pieces() -> dict[str, Piece]:
    out = {}
    for p in _read("pieces", _PIECE_KEYS):
        if p["name"].startswith(CUSTOM_PREFIX):
            # A church's piece is kept on the record, under its own name.
            p.setdefault("kept", "record")
            p.setdefault("on_record", f"Under `{p['name']}`.")
            p.setdefault("schema", {})
        out[p["name"]] = Piece(**p)
    return out


def _shown_unsaid(needs: tuple[str, ...]) -> list[str]:
    """What shows in what a church's own task makes, when it does not say: what it needs.
    A recording that is levelled, or a transcript that is corrected, is the same sermon's,
    so only another recording counts; and where a sermon is posted shows in nothing."""
    out = []
    for piece in needs:
        if piece not in ("places", "plays_at"):
            out.append("recording.fingerprint" if piece in ("recording", "transcript") else piece)
    return list(dict.fromkeys(out))


@lru_cache(maxsize=1)
def tasks() -> dict[str, Task]:
    out = {}
    for t in _read("tasks", _TASK_KEYS):
        t.setdefault("scope", SERMON)
        if t["scope"] not in WIDER:
            if t.get("on", t["scope"]) != t["scope"]:
                _broken.append(f"{where(t['name'], 'tasks')}: write the type it works on as its 'scope'. 'on' is for a task that begins them.")
            t["on"] = t["scope"]
        t.setdefault("on", SERMON)
        for key in ("needs", "uses", "gives", "may_give", "changes"):
            t[key] = tuple(t.get(key, ()))
        t["shows"] = tuple(_shown_unsaid(t["needs"]) if "shows" not in t else t["shows"])
        out[t["name"]] = Task(**t)
    return out


def one(kind: str) -> str:
    """A type in a sentence: "a sermon", "an order of service"."""
    known = types().get(kind)
    title = known.title.lower() if known else kind
    return f"{'an' if title[:1] in 'aeiou' else 'a'} {title}"


def is_custom(name: str) -> bool:
    return name.startswith(CUSTOM_PREFIX)


def problems() -> list[str]:
    """Anything wrong with the contract files themselves."""
    known, jobs, kinds = pieces(), tasks(), types()
    found = list(dict.fromkeys(_broken))
    kinds_known = ", ".join(kinds)
    for kind in kinds.values():
        spot = where(kind.name, "types")
        for name in dict.fromkeys((*kind.pieces, *kind.told_by)):
            if name not in known:
                hint = f" A piece of the church's own is named with {CUSTOM_PREFIX!r} in front." if (CUSTOM_PREFIX + name) in known else ""
                found.append(f"{spot}: names a piece {name!r} that is not there.{hint}")
            elif kind.name != SERMON and known[name].kept in ("file", "derived"):
                found.append(f"{spot}: lists {name!r}, which is kept in a way only a sermon has.")
        if not kind.told_by:
            found.append(f"{spot}: needs 'told_by', the pieces that tell one from another, such as [\"date\", \"name\"].")
        for name in kind.told_by:
            if name not in kind.pieces:
                found.append(f"{spot}: 'told_by' names {name!r}, which is not in its 'pieces'.")
        if kind.kept not in ("repository", "here"):
            found.append(f"{spot}: 'kept' is {kind.kept!r}. It is \"repository\" (saved with the church's work, and public) or "
                         "\"here\" (on this machine only, never sent).")
    for piece in known.values():
        spot = where(piece.name, "pieces")
        try:
            Draft202012Validator.check_schema(piece.schema)
        except Exception as err:  # jsonschema.SchemaError
            found.append(f"{spot}: its schema is not valid ({err}).")
        if piece.kept not in ("record", "file", "work", "derived"):
            found.append(f"{spot}: 'kept' is {piece.kept!r}.")
        if piece.on and piece.on not in kinds:
            found.append(f"{spot}: 'on' is {piece.on!r}, which is not a type. The types: {kinds_known}.")
        if is_custom(piece.name) and piece.kept != "record":
            found.append(f"{spot}: 'kept' should be \"record\". A church's own piece is kept on the record.")
        if is_custom(piece.name) and not piece.schema:
            found.append(f"{spot}: needs a 'schema' that says what shape the piece has, such as {{\"type\": \"string\"}}.")
    for task in jobs.values():
        spot = where(task.name, "tasks")
        if not task.single and task.on not in kinds:
            found.append(f"{spot}: 'on' is {task.on!r}, which is not a type. The types: {kinds_known}.")
        for group in (task.needs, task.uses, task.can_give, task.changes, tuple(s.partition(".")[0] for s in task.shows)):
            for name in group:
                if name not in known:
                    hint = (f" A piece of the church's own is named with {CUSTOM_PREFIX!r} in front."
                            if (CUSTOM_PREFIX + name) in known else "")
                    found.append(f"{spot}: names a piece {name!r} that is not a piece of sermon data.{hint}")
                elif task.scope != "church" and task.on in kinds and name not in kinds[task.on].pieces:
                    found.append(f"{spot}: names {name!r}, which {one(task.on)} does not have.")
        if task.single and task.scope not in kinds:
            found.append(f"{spot}: 'scope' is {task.scope!r}. It should be a type ({kinds_known}), \"start\", \"collection\" or \"church\".")
        if task.scope == "church" and (task.needs or task.uses or task.can_give or task.changes):
            found.append(f"{spot}: a task whose scope is \"church\" works for the church as a whole and on no sermon, "
                         "so it names no pieces of sermon data.")
    return found


_TYPES = {"string": "text", "number": "a number", "integer": "a whole number", "boolean": "true or false",
          "array": "a list", "object": "a group of named values", "null": "empty"}


def _plain(err) -> str:
    """What a schema found wrong, in words a person can act on."""
    kind, want, got = err.validator, err.validator_value, err.instance
    if kind == "type":
        wanted = want if isinstance(want, list) else [want]
        return f"{got!r} should be " + " or ".join(_TYPES.get(w, w) for w in wanted)
    if (kind in ("minLength", "minProperties", "minItems") and want == 1) or (kind == "pattern" and want == r"\S"):
        return "is empty"
    if kind == "maxLength":
        return f"is longer than {want} characters"
    if kind == "pattern" and want.startswith("^https://"):
        return f"{got!r} is not an https address"
    if kind == "minimum":
        return f"{got!r} should be {want} or more"
    if kind == "enum":
        return f"{got!r} should be one of: {', '.join(map(str, want))}"
    if kind == "required":
        missing = [name for name in want if name not in got]
        return "is missing " + ", ".join(f"'{name}'" for name in missing)
    if kind == "additionalProperties" and want is False:
        extra = [name for name in got if name not in err.schema.get("properties", {})]
        return "has what the kit does not know: " + ", ".join(f"'{name}'" for name in extra)
    return err.message


def validate(piece: str, value) -> list[str]:
    """What is wrong with a value offered for a piece, in plain words. Empty when it fits."""
    known = pieces().get(piece)
    if known is None:
        return [f"{piece!r} is not a piece of sermon data."]
    validator = Draft202012Validator(known.schema, format_checker=_formats)
    out = []
    for err in sorted(validator.iter_errors(value), key=lambda e: list(e.absolute_path)):
        where = "".join(f"[{p!r}]" for p in err.absolute_path)
        if err.validator == "format" and err.validator_value == "scripture":
            out.append(f"{piece}{where}: {value!r} is not read as a Scripture reference.")
        elif err.validator == "format":
            out.append(f"{piece}{where}: {err.instance!r} is not a {err.validator_value}.")
        else:
            line = f"{piece}{where}: {_plain(err)}."
            if line not in out:
                out.append(line)
    if piece == "bounds" and not out and not value["start"] < value["end"]:
        out.append("bounds: 'start' must come before 'end'.")
    if piece == "lines" and not out:
        from .services import problems as wrong_lines

        out += wrong_lines(value)
    if piece == "sections" and not out:
        out += [f"sections[{n}]: 'start' must come before 'end'." for n, s in enumerate(value) if not s["start"] < s["end"]]
    return out


def task_schema(task: Task, which: str) -> dict:
    """The JSON Schema of a task's input ("input") or output ("output"). The input holds
    the pieces the task needs and may use. The output holds the pieces it gives, may
    give and changes; a piece that could not be found is null."""
    known = pieces()
    if which == "input":
        required, optional = task.needs, task.uses
        props = {name: known[name].schema for name in (*required, *optional)}
    else:
        required, optional = (), (*task.can_give, *task.changes)
        props = {name: {"anyOf": [known[name].schema, {"type": "null"}]} for name in optional}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": f"{task.title}: {which}",
        "type": "object",
        "properties": props,
        "required": list(required),
        "additionalProperties": False,
    }


def givers(piece: str) -> list[Task]:
    """The tasks that can give a piece."""
    return [t for t in tasks().values() if piece in t.can_give or piece in t.changes]
