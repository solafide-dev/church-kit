"""The schemas and lists of The Design, as the program reads them: what fits, what doesn't, and what a field looks like."""

from __future__ import annotations

import functools
import json
import re
from datetime import datetime
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

from . import SPEC, Refused


# YAML that guesses nothing: a time, a date and the word yes stay what was written ---------
class _Plain(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    pass


_GUESSED = {f"tag:yaml.org,2002:{t}" for t in ("timestamp", "int", "float", "bool")}
_Plain.yaml_implicit_resolvers = {k: [(t, r) for t, r in v if t not in _GUESSED] for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
_Plain.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile(r"^(true|false)$"), list("tf"))
_Plain.add_implicit_resolver("tag:yaml.org,2002:int", re.compile(r"^-?(0|[1-9][0-9]*)$"), list("-0123456789"))
_Plain.add_implicit_resolver("tag:yaml.org,2002:float", re.compile(r"^-?(0|[1-9][0-9]*)\.[0-9]+$"), list("-0123456789"))


def _once(loader, node, deep=False):
    keys = [k.value for k, _ in node.value]
    if twice := next((k for k in keys if keys.count(k) > 1), None):
        raise yaml.constructor.ConstructorError(None, None, f"'{twice}' is there twice", node.start_mark)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


_Plain.construct_mapping = _once


class Broken(Exception):
    """A file that can't be read. Only what needs it stops."""

    def __init__(self, path, why: str):
        self.path, self.why = path, why
        super().__init__(f"{path} can't be read: {why}")


def read_file(path: Path, shown: str = ""):
    """What a JSON or YAML file holds."""
    try:
        text = path.read_text(encoding="utf-8")
        return json.loads(text) if path.suffix == ".json" else yaml.load(text, Loader=_Plain)
    except json.JSONDecodeError as err:
        raise Broken(shown or path, f"line {err.lineno}: {err.msg}") from err
    except yaml.YAMLError as err:
        at = getattr(err, "problem_mark", None)
        raise Broken(shown or path, (f"line {at.line + 1}: " if at else "") + (getattr(err, "problem", None) or "it isn't YAML")) from err
    except UnicodeDecodeError as err:
        raise Broken(shown or path, "it isn't text in UTF-8") from err


@functools.cache
def listed(name: str):
    return read_file(SPEC / f"{name}.yaml")


@functools.cache
def schema(name: str) -> dict:
    return json.loads((SPEC / "schemas" / f"{name}.schema.json").read_text(encoding="utf-8"))


REGISTRY = Registry(retrieve=lambda uri: Resource.from_contents(schema(uri.removesuffix(".schema.json"))))
FORMATS = FormatChecker(formats=["date"])


@FORMATS.checks("date-time")
def _moment(value) -> bool:
    try:
        return not isinstance(value, str) or "T" in value and datetime.fromisoformat(value).tzinfo is not None
    except ValueError:
        return False


@functools.lru_cache(4096)
def _validator(key: str) -> Draft202012Validator:
    return Draft202012Validator(json.loads(key), registry=REGISTRY, format_checker=FORMATS)


def problems(shape: str | dict, value) -> list[str]:
    """What doesn't fit, each in a sentence. `shape` is the name of a schema, or a schema."""
    out = []
    for e in _validator(json.dumps({"$ref": f"{shape}.schema.json"} if isinstance(shape, str) else shape)).iter_errors(value):
        while e.context and e.validator in ("anyOf", "oneOf"):
            e = max(e.context, key=lambda c: (len(c.absolute_path), c.validator != "type"))
        out.append(_said(e))
    return out


def _said(e) -> str:
    where, held = ".".join(str(p) for p in e.absolute_path), json.dumps(e.instance, ensure_ascii=False)
    start, held = (f"`{where}`: " if where else ""), held if len(held) < 80 else held[:77] + "..."
    fits = whole(e.schema) if isinstance(e.schema, dict) else {}
    if e.validator == "required":
        return start + f"`{next(n for n in e.validator_value if n not in e.instance)}` is missing"
    if e.validator == "additionalProperties" and isinstance(e.instance, dict):
        extra = [n for n in e.instance if n not in e.schema.get("properties", {})]
        return start + f"there's no field `{extra[0] if extra else '?'}` here"
    if e.validator == "maxLength":
        return start + f"it has {len(e.instance)} characters, and {e.validator_value} is the most"
    if e.validator in ("enum", "const") and "oneOf" not in fits:
        return start + f"{held} isn't one of {', '.join(map(str, fits.get('enum', [e.validator_value])))}"
    if fits.get("x-write"):
        return start + f"{held} doesn't fit. What can be written there: {fits['x-write']}"
    return start + f"{held} doesn't fit ({e.message[:160]})"


# What a field looks like ------------------------------------------------------------------
def look_up(ref: str) -> dict:
    name, _, path = ref.partition("#")
    held = schema(name.removesuffix(".schema.json"))
    for part in path.strip("/").split("/"):
        held = held[part] if part else held
    return held


def whole(held: dict) -> dict:
    """A schema with what it points to filled in. What stands beside the pointer wins."""
    while "$ref" in held:
        held = {**look_up(held["$ref"]), **{k: v for k, v in held.items() if k != "$ref"}}
    return held


def step_in(held: dict, part: str) -> dict | None:
    """The shape of one part of something, or None if it has no such part."""
    held = whole(held)
    if part in held.get("properties", {}):
        return whole(held["properties"][part])
    if held.get("type") == "object" and isinstance(held.get("additionalProperties"), dict):
        return whole(held["additionalProperties"])
    return whole(held["items"]) if held.get("type") == "array" and "items" in held else None


def written(held: dict) -> str:
    """What can be written in a field, in a few words."""
    held = whole(held)
    if "x-write" in held:
        return held["x-write"].replace("`", "")
    options = held.get("enum") or [whole(o).get("const") for o in held.get("oneOf", [])]
    if options and None not in options:
        return "one of " + ", ".join(map(str, options))
    most = f", up to {held['maxLength']} characters" if "maxLength" in held else ""
    return {"string": "text" + most, "boolean": "true or false", "integer": "a whole number", "number": "a number", "array": "a list",
            "object": "fields of its own: " + ", ".join(held["properties"]) if held.get("properties") else "a table"}.get(held.get("type"), "anything")


def as_typed(text: str, held: dict):
    """What someone typed after a flag, as the value that the field wants."""
    if whole(held).get("type") in ("integer", "number", "boolean", "array", "object"):
        try:
            return yaml.load(text, Loader=_Plain)
        except yaml.YAMLError as err:
            raise Refused(f"`{text}` can't be read as {written(held)}.") from err
    return text
