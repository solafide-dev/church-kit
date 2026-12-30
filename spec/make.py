#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6", "jsonschema>=4.23", "referencing>=0.35"]
# ///
"""Writes the pages of The Design that are made from the schemas and the lists, and checks the whole.

    uv run spec/make.py           write the pages, then check
    uv run spec/make.py --check   check only; the pages have to be up to date

What it looks at: every schema is a schema, and every field says what it's for. Every example, in a
schema or on a page, fits. Every name on a page leads somewhere: a tool, a field, a command, a file,
a page. Every question is on a page and in the list. Every tool and provider of before has its place.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker, validators
from jsonschema.exceptions import ValidationError
from referencing import Registry, Resource

SPEC = Path(__file__).resolve().parent
ROOT = SPEC.parent
PAGES = ROOT / "docs" / "the-design"
wrong: list[str] = []


# Reading -------------------------------------------------------------------------------
class Plain(yaml.SafeLoader):
    """YAML with nothing guessed: a time, a date and the word yes stay what was written."""


Plain.yaml_implicit_resolvers = {k: [(t, r) for t, r in v if t not in ("tag:yaml.org,2002:timestamp", "tag:yaml.org,2002:int", "tag:yaml.org,2002:float", "tag:yaml.org,2002:bool")]
                                 for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
Plain.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile(r"^(true|false)$"), list("tf"))
Plain.add_implicit_resolver("tag:yaml.org,2002:int", re.compile(r"^-?(0|[1-9][0-9]*)$"), list("-0123456789"))
Plain.add_implicit_resolver("tag:yaml.org,2002:float", re.compile(r"^-?(0|[1-9][0-9]*)\.[0-9]+$"), list("-0123456789"))


def load(text: str):
    return yaml.load(text, Loader=Plain)


SCHEMAS = {p.name.removesuffix(".schema.json"): json.loads(p.read_text(encoding="utf-8")) for p in sorted((SPEC / "schemas").glob("*.schema.json"))}
REGISTRY = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in SCHEMAS.values()])
FORMATS = FormatChecker(formats=["date"])
TOOLS = {t["name"]: t for t in load((SPEC / "tools.yaml").read_text(encoding="utf-8"))["tools"]} if (SPEC / "tools.yaml").exists() else {}
GONE = load((SPEC / "tools.yaml").read_text(encoding="utf-8")).get("gone", {}) if TOOLS else {}
PROVIDERS = {p.stem: load(p.read_text(encoding="utf-8")) for p in sorted((SPEC / "providers").glob("*.yaml"))}
lists = lambda name: load((SPEC / f"{name}.yaml").read_text(encoding="utf-8")) if (SPEC / f"{name}.yaml").exists() else {}
QUESTIONS, COMMANDS, FILES, GROUPS, SCHEDULE = (lists(n) for n in ("questions", "commands", "files", "pages", "schedule"))
RECORDS = ("sermon", "service", "saved-order", "song", "clip", "person", "church-record")
KINDS = {k: SCHEMAS[k] for k in RECORDS if k in SCHEMAS}


def look_up(ref: str) -> dict:
    name, _, path = ref.partition("#")
    held = SCHEMAS[name.removesuffix(".schema.json")] if name else {}
    for part in path.strip("/").split("/"):
        held = held[part] if part else held
    return held


def whole(schema: dict) -> dict:
    """A schema with what it points to filled in. What stands beside the pointer wins."""
    while "$ref" in schema:
        there = look_up(schema["$ref"])
        schema = {**there, **{k: v for k, v in schema.items() if k != "$ref"}}
    return schema


# Fitting -------------------------------------------------------------------------------
BOOKS = ("genesis exodus leviticus numbers deuteronomy joshua judges ruth 1 samuel 2 samuel 1 kings 2 kings 1 chronicles 2 chronicles ezra nehemiah esther job psalm psalms proverbs "
         "ecclesiastes song isaiah jeremiah lamentations ezekiel daniel hosea joel amos obadiah jonah micah nahum habakkuk zephaniah haggai zechariah malachi matthew mark luke john acts romans "
         "corinthians galatians ephesians philippians colossians thessalonians timothy titus philemon hebrews james peter jude revelation").split()


@FORMATS.checks("scripture")
def _scripture(value) -> bool:
    return not isinstance(value, str) or any(w in BOOKS for w in re.sub(r"[^a-z ]", " ", value.lower()).split()[:3])


@FORMATS.checks("day-and-hour")
def _day(value) -> bool:
    return not isinstance(value, str) or bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}( ([01]\d|2[0-3]):[0-5]\d)?", value))


class World:
    """What names may lead to, while one example is looked at."""

    titles = {"admin", "elder", "pastor", "office", "deacon"}
    roles = {"preacher", "slides", "media", "music"}
    people = {"ada-vale", "john-carter", "ruth-hale"}
    set_up = {"churchkit": "churchkit", "whisper": "whisper", "youtube": "youtube-browser", "main-channel": "youtube-browser", "youth-channel": "youtube-browser", "youtube-public": "youtube-public",
              "facebook": "facebook-browser", "church-page": "facebook-browser", "drive": "drive-browser", "github-pages": "github-pages", "gmail": "gmail", "muse-network": "muse-network", "gemini": "gemini",
              "spotify": "spotify-browser", "github": "github", "chat": "chat", "churchtrac": "churchtrac-browser", "folder": "folder", "office-folder": "folder", "muse-mail": "muse-mail"}


def field_there(kind: str, path: list[str]) -> str:
    """"" where a field leads somewhere, or what is wrong. A link to another record is followed."""
    links = {("clip", "sermon"): "sermon"}
    if kind not in KINDS:
        return "" if kind in ("retreat", "furnace") else f"there's no kind of record '{kind}'"
    held, at = whole(KINDS[kind]), kind
    for n, part in enumerate(path):
        if held.get("type") == "object" and part in held.get("properties", {}):
            if (at, part) in links and len(path) > n + 1:
                return field_there(links[at, part], path[n + 1:])
            held = whole(held["properties"][part])
        elif held.get("type") == "object" and isinstance(held.get("additionalProperties"), dict):
            held = whole(held["additionalProperties"])
        elif held.get("type") == "array":
            held = whole(held["items"])
        else:
            return f"'{'.'.join([kind, *path[:n]])}' has no '{part}'"
    return ""


def tool_there(value: str) -> str:
    who, _, what = value.partition(".")
    if who not in World.set_up:
        return f"'{who}' isn't set up"
    offers = PROVIDERS.get(World.set_up[who], {}).get("tools", {})
    return "" if not PROVIDERS or what in offers else f"{World.set_up[who]} doesn't offer '{what}'"


def refers(validator, kinds, value, schema):
    if not isinstance(value, str):
        return
    told = lambda m: ValidationError(m)
    kind, _, which = value.partition(".")
    if set(kinds) & {"title", "role", "person"} and kind in kinds:
        known = {"title": World.titles, "role": World.roles, "person": World.people}[kind]
        if which not in known:
            yield told(f"there's no {kind} '{which}'")
    elif kinds == ["field"]:
        if m := field_there(kind, which.split(".")):
            yield told(m)
    elif kinds == ["record-field"]:
        pass  # held against works_on, below
    elif kinds == ["tool"]:
        if m := tool_there(value):
            yield told(m)
    elif kinds == ["title"] and value not in World.titles:
        yield told(f"there's no title '{value}'")
    elif kinds == ["provider"] and value not in World.set_up and value != "spotify":
        yield told(f"no configured provider '{value}'")
    elif kinds == ["provider-kind"] and PROVIDERS and value not in PROVIDERS:
        yield told(f"there's no provider '{value}'")
    elif kinds == ["kind"] and value not in (*KINDS, "church", "retreat"):
        yield told(f"there's no kind of record '{value}'")


def is_schema(validator, flag, value, schema):
    for name, held in (value.items() if isinstance(value, dict) else ()):
        try:
            Draft202012Validator.check_schema(held)
        except Exception as err:
            yield ValidationError(f"'{name}' is no JSON Schema: {str(err).splitlines()[0]}")
        if isinstance(held, dict) and "description" not in held:
            yield ValidationError(f"'{name}' has no description")


Fits = validators.extend(Draft202012Validator, {"x-refers-to": refers, "x-is-schema": is_schema})


def problems(schema: dict, value) -> list[str]:
    out = []
    for e in Fits(schema, registry=REGISTRY, format_checker=FORMATS).iter_errors(value):
        e = min(e.context, key=lambda c: len(c.absolute_path) * -1) if e.validator in ("oneOf", "anyOf") and e.context and all(c.absolute_path for c in e.context) else e
        out.append(f"{'.'.join(str(p) for p in e.absolute_path) or 'as a whole'}: {e.message[:260]}")
    return out


# Showing -------------------------------------------------------------------------------
class Dumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


Dumper.add_representer(str, lambda d, s: d.represent_scalar("tag:yaml.org,2002:str", s, style='"' if s and load(s) != s or s in ("yes", "no", "on", "off") else None))


def show(value, form: str) -> str:
    if form == "yaml":
        return yaml.dump(value, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=110, default_flow_style=None if False else False)
    if form == "jsonl":
        return json.dumps(value, ensure_ascii=False)
    return _json(value) + "\n"


def _json(value, depth: int = 0) -> str:
    """JSON with short things kept on one line."""
    flat = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or not value or len(flat) + depth * 2 <= 100 and depth:
        return flat
    pad = "  " * (depth + 1)
    rows = [f"{pad}{json.dumps(k, ensure_ascii=False)}: {_json(v, depth + 1)}" for k, v in value.items()] if isinstance(value, dict) else [f"{pad}{_json(v, depth + 1)}" for v in value]
    opens, ends = ("{", "}") if isinstance(value, dict) else ("[", "]")
    return f"{opens}\n" + ",\n".join(rows) + f"\n{'  ' * depth}{ends}"


def cell(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).replace("|", "\\|")


def said(value) -> str:
    return f"`{json.dumps(value, ensure_ascii=False) if isinstance(value, (bool, int, float, list, dict)) else value}`"


def writes(s: dict, below: str = "") -> str:
    """What may be written in a field."""
    s = whole(s)
    if "x-write" in s:
        return s["x-write"]
    if "const" in s:
        return said(s["const"])
    if "enum" in s:
        return "One of " + ", ".join(said(v) for v in s["enum"])
    if "oneOf" in s and all("const" in whole(o) for o in s["oneOf"]):
        return "<br>".join(f"{said(whole(o)['const'])}: {whole(o).get('description', '')}" for o in s["oneOf"])
    if "oneOf" in s:
        return ", or ".join(writes(o) for o in s["oneOf"])
    kind = s.get("type")
    if kind == "boolean":
        return "`true` or `false`"
    if kind == "string":
        if s.get("format") == "day-and-hour":
            return "A date, or a date and a time"
        return f"Text, up to {s['maxLength']:,} characters" if "maxLength" in s else "Text"
    if kind in ("number", "integer"):
        word = "A whole number" if kind == "integer" else "A number"
        low, high = s.get("minimum", s.get("exclusiveMinimum")), s.get("maximum")
        return word + (f" from {low} to {high}" if low is not None and high is not None else f", {low} or more" if low is not None else "")
    if kind == "array":
        item = whole(s.get("items", {}))
        if item.get("type") == "object" and item.get("properties"):
            return f"A list. [Each line has fields of its own](#{below})" if below else "A list of lines with fields of their own"
        if item.get("type") == "array":
            return "A list of lists"
        inner = writes(item)
        return "A list. Each one: " + inner if "<br>" not in inner else "A list of these:<br>" + inner
    if kind == "object":
        if s.get("properties"):
            return f"[Fields of its own](#{below})" if below else "Fields of its own"
        if isinstance(s.get("additionalProperties"), dict):
            value = whole(s["additionalProperties"])
            key = s.get("x-key") or "a name"
            tail = f"[fields of its own](#{below})" if value.get("properties") else writes(value)
            return f"A table. On the left: {key[0].lower() + key[1:]}. On the right: {tail[0].lower() + tail[1:] if tail[:1] != '`' else tail}"
    return "Anything"


def marks(s: dict) -> str:
    return "".join(f" **[Open]({'open-questions.md'}#{q})**" for q in s.get("x-open", []))


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9-]", "", text.lower().replace(" ", "-").replace("_", "-").replace(".", "-"))


def fields(schema: dict, title: str, level: int, seen: set) -> list[str]:
    """The table of an object's fields, then a table for each field that has fields of its own."""
    schema = whole(schema)
    need, out, later = set(schema.get("required", [])), [], []
    default = any("default" in whole(p) for p in schema["properties"].values())
    out += ["", "| Field | What it's for | What you can write |" + (" If left out |" if default else ""), "| --- | --- | --- |" + (" --- |" if default else "")]
    for name, raw in schema["properties"].items():
        p = whole(raw)
        inner = p if p.get("properties") else whole(p.get("items", {})) if p.get("type") == "array" else whole(p["additionalProperties"]) if isinstance(p.get("additionalProperties"), dict) else {}
        shared = raw.get("$ref", "") if raw.get("$ref", "").endswith(".schema.json") else p.get("items", {}).get("$ref", "") if p.get("type") == "array" and p.get("items", {}).get("$ref", "").endswith(".schema.json") else ""
        below = ""
        if shared:
            below = "SHARED:" + shared.removesuffix(".schema.json")
        elif inner.get("properties"):
            below = slug(f"{title} {name}")
            later.append((f"{title}: `{name}`", below, inner, p))
        what = writes(raw, below)
        if below.startswith("SHARED:"):
            what = re.sub(r"\(#SHARED:([a-z-]+)\)", lambda m: f"({where(m.group(1))})", what)
        left = "" if not default else f"{said(p['default'])}" if "default" in p else ""
        out.append(f"| `{name}`{' *' if name in need else ''} | {cell(p.get('description', ''))}{marks(raw)} | {cell(what)} |" + (f" {left} |" if default else ""))
    for head, anchor, inner, holder in later:
        if anchor in seen:
            continue
        seen.add(anchor)
        out += ["", f"<a id=\"{anchor}\"></a>", "", f"{'#' * min(level + 1, 5)} {head}", "", cell(inner.get("description") or holder.get("description", ""))]
        out += fields(inner, head.replace("`", ""), level + 1, seen)
    return out


def where(schema: str) -> str:
    """The page and heading that a schema is shown under."""
    for page in GROUPS.get("made", []):
        if schema in page.get("schemas", []):
            return f"{page['page']}.md#{slug(SCHEMAS[schema]['title'])}"
    wrong.append(f"the schema '{schema}' is on no page")
    return "#"


STATUS = {"decided": "", "today": "> **Carried over.** This is how the kit does it today. We haven't gone over it for The Design yet.", "proposed": "> **Proposed.** This is a first draft that nobody has agreed to yet."}


def schema_page(page: dict) -> str:
    out = [f"<!-- Made by spec/make.py from the schemas. Change those, not this page. -->", "", f"# {page['title']}", "", page["about"].strip(), "", "A field with a star has to be there."]
    for name in page["schemas"]:
        s = SCHEMAS[name]
        form = s.get("x-format", "json")
        out += ["", f"## {s['title']}", "", s["description"]]
        if STATUS[s.get("x-status", "decided")] or s.get("x-open"):
            note = STATUS[s.get("x-status", "decided")] or "> **Not all of it is decided.**"
            out += ["", note + (" Open: " + ", ".join(f"[{QUESTIONS['questions'][q]['title']}](open-questions.md#{q})" for q in s["x-open"] if q in QUESTIONS.get("questions", {})) + "." if s.get("x-open") else "")]
        if s.get("x-kept"):
            out += ["", f"**Where it is:** {', or '.join('`' + k + '`' if '/' in k else k for k in s['x-kept'].split(', or '))}. **Who writes it:** {s.get('x-writer', 'ChurchKit')}. **Its schema:** `spec/schemas/{name}.schema.json`"]
        for example in s.get("examples", [])[:1]:
            out += ["", f"```{'yaml' if form == 'yaml' else 'json'}", show(example, form).rstrip("\n"), "```"]
        out += fields(s, s["title"], 2, set())
        if s.get("x-also"):
            out += ["", "**What else is checked:**", "", *(f"- {line}" for line in s["x-also"])]
    return "\n".join(out) + "\n"
