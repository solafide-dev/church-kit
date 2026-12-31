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
import tomllib
from dataclasses import dataclass, field
from datetime import date, datetime
from functools import lru_cache

from jsonschema import Draft202012Validator, FormatChecker

from . import CONFIG, CONTRACTS, CUSTOM, CUSTOM_PREFIX
from .bible import NotCarried, read_passage
from .settings import ConfigError


WIDER = ("start", "collection", "church")  # the scopes that are not one thing at a time
ANY = "any"  # `on` for a task that works on many at once, whatever they are: saving, sending
SERMON = "sermon"  # the type a flow, a task or a church's own piece is for when it does not say


@dataclass(frozen=True)
class Type:
    name: str
    title: str
    about: str
    told_by: tuple[str, ...]  # the pieces that tell one from another; each must be there from the start
    pieces: tuple[str, ...]
    kept: str  # "repository", or "machine": on this machine only, never sent. A church may say otherwise (`kept`)
    folder: str = ""  # the folder in data/ its records are in; its name, when left out
    told_apart: str = "pieces"  # "source": two are taken for one only by the id they have where they came from


@dataclass(frozen=True)
class Piece:
    name: str
    title: str
    about: str
    kept: str  # "record"; "file" (one of its own in data/); "work" (one in work/); or "progress" (in the work's file)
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

    follows: tuple[str, ...] = ()  # the pieces the kit writes down itself once it is done: a post is a copy of the recording too
    says: tuple[str, ...] = ()  # in a picture of a flow: a few words a person at church knows, and a few more below them
    asks: str = ""  # the question where a person says yes to what it made
    says_with: dict = field(default_factory=dict, hash=False, compare=False)  # the words for it and the task before it, where the two are one box
    old_names: tuple[str, ...] = ()  # what a church's own task calls by a name from before 0.8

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


@_formats.checks("day-and-hour")
def _is_day_and_hour(value) -> bool:
    if not isinstance(value, str):
        return True
    from .days import parts

    try:
        day, hour = parts(value)
    except ValueError:
        return False
    return value == day.isoformat() + (f" {hour}" if hour else "") and len(hour) in (0, 5)


@_formats.checks("scripture")
def _is_scripture(value) -> bool:
    if not isinstance(value, str):
        return True
    try:
        read_passage(value)
    except NotCarried:  # a reference like any other, whose words are not here
        return True
    except ValueError:
        return False
    return True


_TYPE_KEYS = ("name", "title", "about", "told_by", "pieces", "kept", "folder", "told_apart")
_PIECE_KEYS = ("name", "title", "about", "kept", "on_record", "schema", "on")
_TASK_KEYS = ("name", "title", "about", "on", "scope", "needs", "uses", "gives", "may_give", "changes", "shows", "follows", "says", "asks", "says_with")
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
        t["kept"] = "machine" if t["kept"] == "here" else t["kept"]  # its name until 0.8
        t.setdefault("folder", t["name"])
        for key in ("told_by", "pieces"):
            t[key] = list(t.get(key, ()))
        raw[t["name"]] = t
    listed = {p for t in raw.values() for p in t["pieces"]}
    for piece in pieces().values():
        home = piece.on or (SERMON if is_custom(piece.name) and piece.name not in listed else "")
        if home in raw and piece.name not in raw[home]["pieces"]:
            raw[home]["pieces"].append(piece.name)
    return {name: Type(**{**t, "told_by": tuple(t["told_by"]), "pieces": tuple(t["pieces"])}) for name, t in raw.items()}


DATA_TOML = CONFIG / "data.toml"  # where the church has each type kept
KEPT = ("repository", "machine")


@lru_cache(maxsize=1)
def _church_kept() -> dict:
    try:
        said = tomllib.loads(DATA_TOML.read_text(encoding="utf-8")).get("kept", {})
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as err:
        raise ConfigError(f"cannot be read ({err}), so where each type is kept is not known.", "config/data.toml") from None
    return said if isinstance(said, dict) else {}


def kept(kind: str) -> str:
    """Where the records of a type are kept: "repository", saved with the church's work, or
    "machine", on this one only. The church's word in config/data.toml comes first."""
    known = types().get(kind)
    said = _church_kept().get(kind)
    return said if said in KEPT else known.kept if known else "machine"


def kept_problems() -> list[str]:
    """What is wrong with config/data.toml."""
    if not DATA_TOML.exists():
        return []
    where_ = "config/data.toml"
    try:
        raw = tomllib.loads(DATA_TOML.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as err:
        return [f"{where_}: cannot be read as TOML ({err})."]
    out = [f"{where_}: has '{key}', which it does not take. It holds one table, [kept]: where each type is kept." for key in raw if key != "kept"]
    held = raw.get("kept", {})
    if not isinstance(held, dict):
        return [*out, f"{where_}: 'kept' should be a table: [kept], then a line such as service = \"machine\"."]
    for kind, said in held.items():
        if kind not in types():
            out.append(f"{where_}: names {kind!r}, which is not a type. The types: {', '.join(types())}.")
        elif said not in KEPT:
            out.append(f"{where_}: {kind} is {said!r}. It is \"repository\" (saved with the church's work) or \"machine\" (on this machine only).")
        elif kind == SERMON and said == "machine":
            out.append(f"{where_}: a sermon is what the website is made from, on GitHub, so it is kept in the repository.")
    return out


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
        said = [p for key in ("needs", "uses", "gives", "may_give", "changes") for p in t.get(key, ())]
        if is_custom(t["name"]):
            t["old_names"] = tuple(dict.fromkeys(p for p in said if p in WAS_CALLED))
        for key in ("needs", "uses", "gives", "may_give", "changes", "shows", "follows"):  # one that says nothing of `shows` is done once
            names = [called_now(p, key in ("gives", "may_give", "changes")) if is_custom(t["name"]) else p for p in t.get(key, ())]
            t[key] = tuple(dict.fromkeys(n for n in names if n))
        t["says"] = tuple([t["says"]] if isinstance(t.get("says"), str) else t.get("says", ()))
        out[t["name"]] = Task(**t)
    return out


# The pieces of a sermon that had another name, or another shape, before 0.8: what each is now,
# where it is read and where it is given. A church's own tasks, flows and checks may go on
# saying the old name, and its tools go on being handed the old shape (kit.format2).
WAS_CALLED = {"bounds": ("sermon_bounds",) * 2, "altered": ("ai_content",) * 2, "places": ("media", "posts"),
              "plays_at": ("media",) * 2, "duration": ("", ""), "published": ("", "")}


def called_now(piece: str, given: bool = False) -> str:
    """A piece by the name it has now. "" for one that is no piece any more, but worked out."""
    return WAS_CALLED[piece][given] if piece in WAS_CALLED else piece


def slug(text: str) -> str:
    """A name as an id: "YouTube Live" is "youtube-live"."""
    from .text import slugify

    return slugify(text) or "copy"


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
            elif kind.name != SERMON and known[name].kept in ("file", "progress") and name != "wording":
                found.append(f"{spot}: lists {name!r}, which is kept in a way only a sermon has.")
        if not kind.told_by:
            found.append(f"{spot}: needs 'told_by', the pieces that tell one from another, such as [\"date\", \"name\"].")
        for name in kind.told_by:
            if name not in kind.pieces:
                found.append(f"{spot}: 'told_by' names {name!r}, which is not in its 'pieces'.")
        if kind.kept not in KEPT:
            found.append(f"{spot}: 'kept' is {kind.kept!r}. It is \"repository\" (saved with the church's work) or "
                         "\"machine\" (on this machine only, never sent).")
        if kind.told_apart not in ("pieces", "source"):
            found.append(f"{spot}: 'told_apart' is {kind.told_apart!r}. It is \"pieces\" (one is known by what is in 'told_by') or \"source\" "
                         "(only by its id where it came from).")
    for piece in known.values():
        spot = where(piece.name, "pieces")
        try:
            Draft202012Validator.check_schema(piece.schema)
        except Exception as err:  # jsonschema.SchemaError
            found.append(f"{spot}: its schema is not valid ({err}).")
        if piece.kept not in ("record", "file", "work", "progress"):
            found.append(f"{spot}: 'kept' is {piece.kept!r}.")
        if piece.on and piece.on not in kinds:
            found.append(f"{spot}: 'on' is {piece.on!r}, which is not a type. The types: {kinds_known}.")
        if is_custom(piece.name) and piece.kept != "record":
            found.append(f"{spot}: 'kept' should be \"record\". A church's own piece is kept on the record.")
        if is_custom(piece.name) and not piece.schema:
            found.append(f"{spot}: needs a 'schema' that says what shape the piece has, such as {{\"type\": \"string\"}}.")
    for task in jobs.values():
        spot = where(task.name, "tasks")
        if not task.single and task.on not in kinds and not (task.on == ANY and task.scope == "collection"):
            found.append(f"{spot}: 'on' is {task.on!r}, which is not a type. The types: {kinds_known}; or \"any\", for a task that works on many at once, whatever they are.")
        for group in (task.needs, task.uses, task.can_give, task.changes, task.follows, tuple(s.partition(".")[0] for s in task.shows)):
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
    if kind == "anyOf" and all(set(one) == {"required"} for one in want):
        return "needs " + " or ".join(f"'{name}'" for one in want for name in one["required"])
    if kind == "additionalProperties" and want is False:
        extra = [name for name in got if name not in err.schema.get("properties", {})]
        return "has what the kit does not know: " + ", ".join(f"'{name}'" for name in extra)
    return err.message


def validate(piece: str, value) -> list[str]:
    """What is wrong with a value offered for a piece, in plain words. Empty when it fits."""
    known = pieces().get(piece) or pieces().get(called_now(piece, given=True)) if piece not in ("places", "plays_at") else None
    if known is None:
        return [f"{piece!r} is not a piece of sermon data."]
    validator = Draft202012Validator(known.schema, format_checker=_formats)
    out = []
    for err in sorted(validator.iter_errors(value), key=lambda e: list(e.absolute_path)):
        where = "".join(f"[{p!r}]" for p in err.absolute_path)
        if err.validator == "format" and err.validator_value == "scripture":
            try:
                read_passage(err.instance)
            except ValueError as why:
                out.append(f"{piece}{where} is not read as a Scripture reference: {why}.")
        elif err.validator == "format":
            out.append(f"{piece}{where}: {err.instance!r} is not a {err.validator_value}.")
        else:
            line = f"{piece}{where}: {_plain(err)}."
            if line not in out:
                out.append(line)
    if piece in ("sermon_bounds", "stretch") and not out and not value["start"] < value["end"]:
        out.append(f"{piece}: 'start' must come before 'end'.")
    if piece == "media" and not out:
        out += [f"media[{n}]: where the sermon is should start before it ends." for n, m in enumerate(value)
                if (b := m.get("sermon_bounds")) and not b["start"] < b["end"]]
        ids = [m["id"] for m in value if m.get("id")]
        out += [f"media: two copies are called {i!r}. Give each an id of its own." for i in dict.fromkeys(ids) if ids.count(i) > 1]
    if piece in ("parts", "arrangements") and not out:
        ids = [p["id"] for p in value]
        out += [f"{piece}: two are called {i!r}. Give each an id of its own." for i in dict.fromkeys(ids) if ids.count(i) > 1]
    if piece == "lines" and not out:
        from .services import problems as wrong_lines

        out += wrong_lines(value)
    if piece == "sections" and not out:
        out += [f"sections[{n}]: 'start' must come before 'end'." for n, s in enumerate(value) if not s["start"] < s["end"]]
    return out


def together(record: dict) -> list[str]:
    """What is wrong between the pieces of a record that each fit their own shape."""
    out = []
    ids = {m.get("id") for m in record.get("media") or []}
    for post in record.get("posts") or []:
        if post.get("media") and post["media"] not in ids:
            out.append(f"posts: the post at {post['at']} says it carried {post['media']!r}, and `media` has no copy called that.")
    transcript = record.get("transcript")
    on = transcript.get("timed_on") if isinstance(transcript, dict) else None
    if on and on != "recording" and on not in ids:
        out.append(f"transcript: it is timed on {on!r}, and `media` has no copy called that.")
    if record.get("type") == "song":
        from .songs import problems as wrong_song

        out += wrong_song(record)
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
