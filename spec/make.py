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
import shlex
import sys
from datetime import datetime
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
lists = lambda name: load((SPEC / f"{name}.yaml").read_text(encoding="utf-8")) if (SPEC / f"{name}.yaml").exists() else {}
TOOL_LIST = lists("tools")
TOOLS = {t["name"]: t for g in TOOL_LIST.get("groups", []) for t in g["tools"]}
PROVIDERS = {p.stem: load(p.read_text(encoding="utf-8")) for p in sorted((SPEC / "providers").glob("*.yaml"))}
QUESTIONS, COMMANDS, FILES, GROUPS, SCHEDULE = (lists(n) for n in ("questions", "commands", "files", "pages", "schedule"))
RECORDS = ("sermon", "service", "song", "clip", "person", "church")
KINDS = {k: SCHEMAS[k] for k in RECORDS if k in SCHEMAS}
# Fields that hold the id of another record. A name can go on from there: `clip.sermon.title`.
LINKS = {("clip", "sermon"): "sermon", ("sermon", "service"): "service", ("service", "songs", "*", "song"): "song"}


# What a person can be allowed to do. A kind of record has one of its own: `change-` and the kind.
FIXED_PERMISSIONS = set(SCHEMAS["common"]["$defs"]["permission"]["anyOf"][0]["enum"])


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


@FORMATS.checks("cron")
def _cron(value) -> bool:
    """Five fields, each a list of numbers, ranges and steps that are allowed there."""
    if not isinstance(value, str):
        return True
    parts, most = value.split(" "), ((0, 59), (0, 23), (1, 31), (1, 12), (0, 7))
    def fits(part, low, high):
        for one in part.split(","):
            k = re.fullmatch(r"(\*|(\d+)(-(\d+))?)(/([1-9]\d*))?", one)
            if not k or any(n is not None and not low <= int(n) <= high for n in (k[2], k[4])):
                return False
        return True
    return len(parts) == 5 and all(fits(p, *b) for p, b in zip(parts, most))


@FORMATS.checks("date-time")
def _moment(value) -> bool:
    if not isinstance(value, str):
        return True
    try:
        return "T" in value and datetime.fromisoformat(value).tzinfo is not None
    except ValueError:
        return False


class World:
    """What names may lead to, while one example is looked at."""

    roles = {"admin", "elder", "pastor", "office", "flow-manager"}
    given = {"churchkit.make-website": {"title", "url"}}  # settings that the church in the examples has with the provider
    people = {"ada-vale", "john-carter", "paul-reed", "mark-jones"}
    set_up = {"churchkit": "churchkit", "whisper": "whisper", "youtube": "youtube-browser", "main-channel": "youtube-browser", "youth-channel": "youtube-browser", "youtube-public": "youtube-public",
              "facebook": "facebook-browser", "church-page": "facebook-browser", "drive": "drive-browser", "github-pages-action": "github-pages-action", "gmail": "gmail", "muse-network": "muse-network", "gemini": "gemini",
              "podcast": "podcast-feed", "spotify": "spotify-browser", "github": "github", "chat": "chat", "churchtrac": "churchtrac-browser", "folder": "folder", "office-folder": "folder", "muse-mail": "muse-mail"}


def field_there(kind: str, path: list[str]) -> str:
    """"" where a field leads somewhere, or what is wrong. A link to another record is followed."""
    if kind not in KINDS:
        return "" if kind in ("retreat", "furnace") else f"there's no kind of record '{kind}'"
    if path[:1] == ["own"] and len(path) == 2:
        return ""  # a field of the church's own, from custom/fields/
    if kind == "church" and path[:1] and path[0] in SCHEMAS["church-settings"]["properties"]:
        held = whole(SCHEMAS["church-settings"])  # `church.` stands for the settings and the record
    else:
        held = whole(KINDS[kind])
    for n, part in enumerate(path):
        if (kind, *path[:n + 1]) in LINKS and len(path) > n + 1:
            return field_there(LINKS[(kind, *path[:n + 1])], path[n + 1:])
        if held.get("type") == "object" and part in held.get("properties", {}):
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
    if set(kinds) & {"role", "person"} and kind in kinds and which:
        known = {"role": World.roles, "person": World.people}[kind]
        if which not in known:
            yield told(f"there's no {kind} '{which}'")
    elif kinds == ["field"]:
        if m := field_there(kind, which.split(".")):
            yield told(m)
    elif kinds == ["contract-field"]:
        pass  # held against works_on, below
    elif kinds == ["tool"]:
        if m := tool_there(value):
            yield told(m)
    elif kinds == ["role"] and value not in World.roles:
        yield told(f"there's no role '{value}'")
    elif kinds == ["permission"] and value not in FIXED_PERMISSIONS and value.removeprefix("change-") not in ("sermon", "service", "song", "clip", "retreat"):
        yield told(f"there's no permission '{value}'")
    elif kinds == ["provider"] and value not in World.set_up and value not in ("spotify", "agent-session"):  # the second is still to be designed
        yield told(f"no configured provider '{value}'")
    elif kinds == ["provider-kind"] and PROVIDERS and value not in PROVIDERS:
        yield told(f"there's no provider '{value}'")
    elif "kind" in kinds and value not in (*KINDS, "retreat", *(["any"] if "any" in kinds else [])):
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
    if not isinstance(value, (dict, list)) or not value or len(flat) + depth * 2 <= 78 and depth:
        return flat
    pad = "  " * (depth + 1)
    rows = [f"{pad}{json.dumps(k, ensure_ascii=False)}: {_json(v, depth + 1)}" for k, v in value.items()] if isinstance(value, dict) else [f"{pad}{_json(v, depth + 1)}" for v in value]
    opens, ends = ("{", "}") if isinstance(value, dict) else ("[", "]")
    return f"{opens}\n" + ",\n".join(rows) + f"\n{'  ' * depth}{ends}"


def cell(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).replace("|", "\\|")


def said(value) -> str:
    if value == "":
        return "an empty text"
    return f"`{json.dumps(value, ensure_ascii=False) if isinstance(value, (bool, int, float, list, dict)) else value}`"


def as_said(text: str) -> str:
    """The same words after a colon."""
    return text[0].lower() + text[1:] if text[:1].isalpha() else text


POINTS = {
    "provider": "The id of a configured provider, like `main-channel`", "provider-kind": "The name of a provider, like `youtube-browser`", "role": "A role from the church's list, like `elder`",
    "topic": "A topic from the church's list, like `Who Jesus Is`",
}


def writes(s: dict, below: str = "") -> str:
    """What may be written in a field."""
    if len(s.get("x-refers-to", [])) == 1 and s["x-refers-to"][0] in POINTS:
        return POINTS[s["x-refers-to"][0]]
    if s.get("x-refers-to") == ["record"] and s.get("$ref", "").endswith("/id"):
        return "The id of a record"
    s = whole(s)
    if "x-write" in s:
        return s["x-write"]
    if "const" in s:
        return said(s["const"])
    if "enum" in s:
        return "One of " + ", ".join(said(v) for v in s["enum"])
    if "oneOf" in s and all("const" in whole(o) for o in s["oneOf"]):
        return "<br>".join(f"{said(whole(o)['const'])}: {whole(o).get('description', '')}" for o in s["oneOf"])
    if "oneOf" in s or "anyOf" in s:
        ways = [writes(o) if not (whole(o).get("type") == "object" and whole(o).get("properties")) else "a table with " + inside(whole(o)) for o in s.get("oneOf") or s["anyOf"]]
        return ", or ".join([ways[0], *(as_said(w) for w in ways[1:])])
    kind = s.get("type")
    if kind == "boolean":
        return "`true` or `false`"
    if kind == "string":
        return f"Text, up to {s['maxLength']:,} characters" if "maxLength" in s else "Text"
    if kind in ("number", "integer"):
        word = "A whole number" if kind == "integer" else "A number"
        low, high = s.get("minimum", s.get("exclusiveMinimum")), s.get("maximum")
        return word + (f" from {low} to {high}" if low is not None and high is not None else f" over {low}" if "exclusiveMinimum" in s else f", {low} or more" if low is not None else "")
    if kind == "array":
        item = whole(s.get("items", {}))
        if item.get("type") == "object" and item.get("properties"):
            return f"A list. [Each line has fields of its own](#{below})" if below else "A list of lines with fields of their own"
        if item.get("type") == "array":
            return "A list of lists"
        inner = writes(item)
        return "A list. Each one: " + as_said(inner) if "<br>" not in inner else "A list of these:<br>" + inner
    if kind == "object":
        if s.get("properties"):
            return f"[Fields of its own](#{below})" if below else "Fields of its own"
        if isinstance(s.get("additionalProperties"), dict):
            keys, value = [], s
            while value.get("type") == "object" and not value.get("properties") and isinstance(value.get("additionalProperties"), dict):
                key = value.get("x-key") or (writes(value["propertyNames"]) if value.get("propertyNames") else "a name")
                keys.append(key[0].lower() + key[1:])
                value = whole(value["additionalProperties"])
            tail = f"with [fields of its own](#{below})" if value.get("properties") else writes(value)
            tail = tail if tail.startswith("with ") else "and then " + (tail[0].lower() + tail[1:] if tail[:1] not in "`" else tail)
            return f"A table: {', and then '.join(keys)}, {tail}"
    return "Anything"


PLACES = {"this computer": "*Its file is only on this computer.*", "own file": "*It's in a file of its own.*"}


def marks(s: dict) -> str:
    where_ = f" {PLACES[s['x-kept']]}" if s.get("x-kept") in PLACES else ""
    return where_ + (" *Only ChurchKit writes it.*" if s.get("x-given") == "churchkit" else "") + "".join(f" [Open](open-questions.md#{q})" for q in s.get("x-open", []))


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9-]", "", text.lower().replace(" ", "-").replace("_", "-").replace(".", "-"))


def shared_in(raw: dict) -> str:
    """The schema of its own that a field, a list or a table points to, if it does."""
    while raw:
        if raw.get("$ref", "").endswith(".schema.json"):
            return raw["$ref"]
        raw = raw.get("items") or raw.get("additionalProperties") or {}
        if not isinstance(raw, dict):
            return ""
    return ""


def fields(schema: dict, title: str, level: int, seen: set) -> list[str]:
    """The table of an object's fields, then a table for each field that has fields of its own."""
    schema = whole(schema)
    need, out, later = set(schema.get("required", [])), [], []
    default = any("default" in whole(p) for p in schema["properties"].values())
    out += ["", "| Field | What it's for | What you can write |" + (" If left out |" if default else ""), "| --- | --- | --- |" + (" --- |" if default else "")]
    for name, raw in schema["properties"].items():
        p = whole(raw)
        inner = p if p.get("properties") else whole(p.get("items", {})) if p.get("type") == "array" else whole(p["additionalProperties"]) if isinstance(p.get("additionalProperties"), dict) else {}
        while not inner.get("properties") and isinstance(inner.get("additionalProperties"), dict):
            inner = whole(inner["additionalProperties"])
        shared = shared_in(raw)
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


STATUS = {"decided": "", "in-development": "> **In development.** This isn't the core. It's gone over when its turn comes, and until then, it says what this is for. It comes from how it is today, and what a decision has changed is in it already.", "today": "> **Carried over.** This comes from how it is today, and what a decision has changed is in it already. We haven't gone over the rest for The Design yet.", "proposed": "> **Proposed.** This is a first draft that nobody has agreed to yet.",
          "partly": "> **Partly decided.** [This page]({}) says which parts are."}
MADE = "<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->"


def asks(slugs) -> str:
    return ", ".join(f"[{QUESTIONS['questions'][q]['title']}](open-questions.md#{q})" for q in slugs if q in QUESTIONS["questions"])


def schema_page(page: dict) -> str:
    out = [MADE, "", f"# {page['title']}", "", page["about"].strip(), "", "A field with a star has to be there. Where a field is open, it links to the question."]
    for name in page["schemas"]:
        s = SCHEMAS[name]
        form = s.get("x-format", "json")
        out += ["", f"## {s['title']}", "", s["description"]]
        note = STATUS[s.get("x-status", "decided")].format(s.get("x-explained", ""))
        if s.get("x-new"):
            note += " New: " + ", ".join(s["x-new"]) + "."
        if s.get("x-open"):
            note = (note or "> **Not all of it is decided.**") + " Open: " + asks(s["x-open"])
        if note:
            out += ["", note]
        if s.get("x-kept"):
            kept = ", or ".join("`" + k + "`" if "/" in k else k for k in s["x-kept"].split(", or "))
            out += ["", f"**Where it is:** {kept}. **Who writes it:** {s.get('x-writer', 'ChurchKit')}. **Its schema:** `spec/schemas/{name}.schema.json`"]
        for example in s.get("examples", [])[:1]:
            out += ["", f"```{'yaml' if form == 'yaml' else 'json'}", show(example, form).rstrip("\n"), "```"]
        out += fields(s if s.get("properties") else whole(s["items"]), s["title"], 2, set())
        if s.get("x-also"):
            out += ["", "**What else is checked:**", "", *(f"- {line}" for line in s["x-also"])]
    return "\n".join(out) + "\n"


# The lists ------------------------------------------------------------------------------
def code(names) -> str:
    return ", ".join(f"`{n}`" for n in names)


def inside(s: dict) -> str:
    """The fields of an object, in one line: a setting has no table of its own."""
    need = s.get("required", [])
    return ", ".join(f"`{n}`{'' if n in need or not need else ', if it has one'}" for n in s["properties"])


def choices(s: dict) -> str:
    """What can be written in a setting."""
    text = writes(s)
    if s.get("$id", "").endswith(".schema.json"):
        return f"[Fields of its own]({where(s['$id'].removesuffix('.schema.json'))})"
    if s.get("type") == "array" and s["items"].get("$ref", "").endswith(".schema.json"):
        return f"A list. [Each line has fields of its own]({where(s['items']['$ref'].removesuffix('.schema.json'))})"
    if s.get("type") == "array" and whole(s["items"]).get("properties"):
        text = "A list. Each one has " + inside(whole(s["items"]))
    if s.get("type") == "object" and isinstance(s.get("additionalProperties"), dict) and whole(s["additionalProperties"]).get("properties"):
        text = f"A table: {as_said(s.get("x-key", "a name"))}, with {inside(whole(s['additionalProperties']))}"
    if s.get("type") == "object" and s.get("properties"):
        text = "A table with " + inside(s)
    if s.get("type") == "string" and "pattern" in s and "maxLength" not in s and "x-write" not in s:
        text = "An address that starts with `https://`" if s["pattern"] == "^https://" else f"Text like `{s['default']}`" if "default" in s else wrong.append(f"a setting has a form, and doesn't say which: {s.get('description')}") or "Text"
    if s.get("type") == "object" and "additionalProperties" not in s and "properties" not in s:
        text = "A table"
    return text


def settings_table(settings: dict, must=(), first: str = "Setting") -> list[str]:
    out = ["", f"| {first} | What it does | What you can write | If left out |", "| --- | --- | --- | --- |"]
    for name, raw in settings.items():
        s = whole(raw)
        left = "It has to be given" if name in must else said(s["default"]) if "default" in s and s["default"] not in ("", [], {}) else "Nothing"
        out.append(f"| `{name}` | {cell(raw.get('description') or s.get('description', ''))} | {cell(choices(s))} | {cell(left)} |")
    return out


READS = {o["const"]: o["description"] for o in SCHEMAS["contract"]["properties"]["reads"]["items"]["oneOf"]}
ROWS = (("works_on", "Works on"), ("begins", "Begins"), ("needs", "Needs"), ("needs_when", "Needs in one case"), ("uses", "Uses, if it's there"), ("gives", "Makes"), ("may_give", "Makes if it can"), ("changes", "Changes"), ("adds", "Adds a line to"))


def tool_page() -> str:
    offered = {t: [p for p, held in PROVIDERS.items() if t in held["tools"]] for t in TOOLS}
    out = [MADE, "", "# The list of tools", "", "> **Proposed.** What a contract is, is decided. Which tools there are, and what's in each contract, isn't. Open: " + asks(["tool-names"]), "",
           f"Every tool that comes with ChurchKit, {len(TOOLS)} of them, each with its contract. A provider that offers one of these names keeps to what's written here. [Tools and providers](tools.md) explains what a contract is, and [how it names a field](tools.md#how-a-contract-names-a-field)."]
    for group in TOOL_LIST["groups"]:
        out += ["", f"**{group['title']}**", "", "| Tool | What it does | Offered by |", "| --- | --- | --- |"]
        out += [f"| [`{t['name']}`](#{t['name']}) | {t['title']} | {', '.join(f'[`{p}`](provider-list.md#{p})' for p in offered[t['name']])} |" for t in group["tools"]]
    for group in TOOL_LIST["groups"]:
        out += ["", f"## {group['title']}"] + (["", STATUS["in-development"]] if group.get("in_development") else [])
        for t in group["tools"]:
            out += ["", f"### {t['name']}", "", t["about"], "", "| | |", "| --- | --- |"]
            for key, title in ROWS:
                if key == "needs_when" and t.get(key):
                    out.append(f"| **{title}** | " + "; ".join(f"`{f}`, if {' and '.join(f'`{c}` is left out' if v == 'left-out' else f'`{c}` is `{v}`' for c, v in held.items())}" for f, held in t[key].items()) + " |")
                elif t.get(key):
                    out.append(f"| **{title}** | {'Any kind of record that has these fields' if t[key] == ['any'] else code([t[key]] if isinstance(t[key], str) else t[key])} |")
            if t.get("only_with"):
                out.append("| **Only with a setting** | " + "; ".join(f"`{f}` with {', '.join(f'`{k}`' if v == 'given' else f'`{k}: {v}`' for k, v in held.items())}" for f, held in t["only_with"].items()) + " |")
            if t.get("provider_does"):
                out.append("| **What the provider does** | " + "<br>".join(f"`{n}`: {cell(v['about'])} It hands back {', '.join(f'`{r}`: {cell(as_said(h['description']))}' for r, h in v['returns'].items())}" for n, v in t["provider_does"].items()) + " |")
            if t.get("reads"):
                out.append(f"| **Also reads** | {', '.join(as_said(READS[r]) for r in t['reads'])} |")
            makes = bool(t.get("gives") or t.get("may_give"))
            if makes or "remade_with" in t or t.get("needs"):
                again = t.get("remade_with", t.get("needs", []))
                also = {**READS, "named": "Whatever its settings name", "shown": "The fields that it says it showed"}
                fields_, words_ = [a for a in again if a not in also], [as_said(also[a]) for a in again if a in also]
                out.append(f"| **{'Made' if makes else 'Done'} again if one of these changes** | {', '.join(([code(fields_)] if fields_ else []) + words_) if again else 'Never by itself'} |")
            if t.get("another_after_no"):
                out.append("| **After a plain no to one of them** | Another one is picked in its place |")
            if t.get("sends"):
                late = {o["const"]: o["description"] for o in whole(SCHEMAS["contract"]["properties"]["late"])["oneOf"]}[t["late"]]
                there = {o["const"]: o["description"] for o in whole(SCHEMAS["contract"]["properties"]["there_already"])["oneOf"]}[t["there_already"]]
                out += [f"| **If it's late** | `{t['late']}`: {late} |", f"| **If it's there already** | `{t['there_already']}`: {there} |"]
                if t.get("finds"):
                    out.append(f"| **To look whether it's there** | [`{t['finds']}`](#{t['finds']}) |")
            if t.get("question"):
                out.append(f"| **What people are asked** | \"{t['question']}\"{' The skill for writing flows asks who should approve it' if t.get('people_see_it') else ''} |")
            out.append(f"| **Offered by** | {', '.join(f'[`{p}`](provider-list.md#{p})' for p in offered[t['name']]) or 'Nobody yet'} |")
            out.append(f"| **Before 0.12** | {code(t['was']) if t.get('was') else 'New'} |")
            if t.get("rules"):
                out += ["", "**What always holds for whoever does it:**", "", *(f"- {r}" for r in t["rules"])]
            if t.get("settings"):
                out += settings_table(t["settings"], t.get("must_set", ()))
            if t.get("returns"):
                out += ["", "| It hands back | What that is |", "| --- | --- |"] + [f"| `{n}` | {cell(v['description'])} |" for n, v in t["returns"].items()]
    out += ["", "## What became of the old tools", "", "These have no tool in their place:", "", "| Before 0.12 | Why |", "| --- | --- |", *(f"| `{n}` | {cell(w)} |" for n, w in TOOL_LIST["gone"].items())]
    return "\n".join(out) + "\n"


WHO = {"code": "Code", "agent": "The agent", "both": "Code and the agent", "person": "A person"}
TAKES = {"think": "only words", "use-files": "files", "use-a-browser": "a browser", "use-a-connection": "its own connection"}


def works_with(p: dict) -> str:
    w = p.get("works_with", {})
    parts = []
    if isinstance(w.get("agents"), list):
        parts.append("Only " + " and ".join({"muse": "Muse", "grokbot": "GrokBot", "dot": "DOT", "grok": "Grok", "claude": "Claude Code", "codex": "Codex"}[a] for a in w["agents"]))
    if w.get("agent_can"):
        parts.append("An agent with " + {1: "a browser", 2: "a browser that can upload files", 3: "a browser that can upload and download files"}[len(w["agent_can"])])
    if w.get("connected_to"):
        parts.append("An agent that's connected to " + {o["const"]: o["description"][0].lower() + o["description"][1:] if o["const"] in ("mail", "gmail") else o["description"] for o in whole(SCHEMAS["provider"]["properties"]["works_with"]["properties"]["connected_to"])["oneOf"]}[w["connected_to"]])
    return ". ".join(parts) or "Anywhere"


def long(duration: str) -> str:
    """A length of time, in words: `12h` is 12 hours."""
    names = {"d": "day", "h": "hour", "m": "minute"}
    return " and ".join(f"{n} {names[u]}{'' if n == '1' else 's'}" for n, u in re.findall(r"(\d+)([dhm])", duration))


def listed(names: list) -> str:
    return " and ".join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)


def limits(tool: dict) -> str:
    out = []
    for field, l in tool.get("limits", {}).items():
        bits = [f"{l['characters']:,} characters" if "characters" in l else "", f"{long(l['long'])} long at most" if "long" in l else "", l.get("big", ""), code(l["kinds"]) if "kinds" in l else ""]
        said_ = ", ".join(b for b in bits if b)
        out.append(f"`{field}`: {said_}{'. ' if said_ and 'note' in l else ''}{l.get('note', '')}")
    return "<br>".join(out)


def provider_page() -> str:
    out = [MADE, "", "# The list of providers", "", f"Every provider that comes with ChurchKit, {len(PROVIDERS)} of them. Each one is one way to do certain tools. [Tools and providers](tools.md#one-provider-is-one-way) explains how a church sets one up.", "",
           "> **Proposed.** What a provider is, is decided. This list isn't. Open: " + asks(["helper-tools"])]
    order = [p for g in GROUPS["provider_groups"] for p in g["providers"]]
    wrong.extend(f"the provider '{p}' is in no group of the list" for p in PROVIDERS if p not in order)
    for group in GROUPS["provider_groups"]:
        out += ["", f"**{group['title']}**", *(["", group["note"]] if group.get("note") else []), "", "| Provider | Its tools | Who does the work | Works with |", "| --- | --- | --- | --- |"]
        for name in group["providers"]:
            p = PROVIDERS[name]
            who = {t["done_by"] for t in p["tools"].values()}
            tools = "All that need nothing from outside" if name == "churchkit" else ", ".join(f"[`{t}`](tool-list.md#{t})" for t in p["tools"])
            out.append(f"| [{p['title']}](#{name}) | {tools} | {WHO['both'] if len(who) > 1 else WHO[who.pop()]} | {works_with(p)} |")
    for name in order:
        p = PROVIDERS[name]
        out += ["", f"## {name}", "", f"**{p['title']}.** {p['about']}", "", "| | |", "| --- | --- |", f"| **Works with** | {works_with(p)} |", f"| **More than once** | {'No' if p.get('several') is False else 'Yes'} |"]
        out.append("| **What it costs** | " + {"free": "Nothing", "paid": "Money", "depends": "It depends"}[p["costs"]["money"]] + "." + (f" {p['costs']['about']}" if p["costs"].get("about") else "") + " |")
        if p["costs"].get("sends_to"):
            out.append(f"| **Where the church's words go** | {p['costs']['sends_to']} |")
        if p.get("account"):
            out.append(f"| **Its `account`** | {cell(p['account'])} |")
        if p.get("address"):
            out.append(f"| **A person's `at`** | {cell(p['address']['about'])} |")
        if p.get("reaches"):
            out.append(f"| **What it has to reach** | {', '.join('the address in its setting `' + r[8:] + '`' if r.startswith('setting.') else 'the address that its key `' + r[4:] + '` holds' if r.startswith('key.') else f'`{r}`' for r in p['reaches'])} |")
        out.append(f"| **Before 0.12** | {', '.join('`' + w + '`' if '/' in w else w for w in p['was']) if p.get('was') else 'New'} |")
        out += ["", "| Tool | Who does it | What it can't take |", "| --- | --- | --- |"]
        for t, held in p["tools"].items():
            who = WHO[held["done_by"]] + (f", with {TAKES[held['takes']]}" if held.get("takes") else "")
            more = ([f"needs {listed([i['name'] for i in held['installed']])}"] if held.get("installed") else []) + (["needs a home or office connection"] if held.get("computer") else []) + (["heavy"] if held.get("heavy") else []) + ([f"shows up within {long(held['shows_within'])}"] if held.get("shows_within") else []) + (["its messages have an id" if held["message_ids"] else "its messages have no id"] if "message_ids" in held else [])
            out.append(f"| [`{t}`](tool-list.md#{t}) | {who}{'. ' + '; '.join(more)[0].upper() + '; '.join(more)[1:] if more else ''} | {cell(limits(held))} |")
            for part in held.get("parts", []):
                hands = "".join(f" It hands on `{n}`: {as_said(v['description'])}" for n, v in part.get("returns", {}).items())
                out.append(f"| ↳ `{part['name']}` | {WHO[part['done_by']]}{', with ' + TAKES[part['takes']] if part.get('takes') else ''} | {cell(part['about'] + hands)} |")
            if held.get("check"):
                out.append(f"| ↳ its own check | {WHO[held['check']['done_by']]} | {cell(held['check']['asks'])} |")
        programs = {i["name"]: i for held in p["tools"].values() for i in held.get("installed", [])}
        if programs:
            out += ["", "**Programs:** " + " ".join(f"`{n}`: {'ChurchKit gets it by itself.' if i.get('gets_itself') else i.get('how', '')}" for n, i in programs.items())]
        if p.get("set_up"):
            out += ["", "| To set it up | What has to be true | How |", "| --- | --- | --- |"]
            ways = {"address": ", an address that is itself the key", "password": ", for signing in to a mail server", "file": ", a key file for `ssh`", "git": ", for `git`"}
            out += [f"| `{u['name']}`{', the key `' + u['key'] + '`' + ways.get(u.get('key_is'), '') if u.get('key') else ''} | {cell(u['what'])}{' (for ' + code(u['for']) + ')' if u.get('for') else ''} | {cell(u['how'])} |" for u in p["set_up"]]
        if p.get("settings"):
            out += settings_table(p["settings"], p.get("must_set", ()))
        own = {t: held["settings"] for t, held in p["tools"].items() if held.get("settings")}
        for t, held in own.items():
            out += ["", f"Only for `{t}` with this provider:"] + settings_table(held)
        out += ["", f"**How it's checked:** {'code looks' if p['check']['done_by'] == 'code' else 'the agent is asked'}. {p['check']['asks']}"]
        if p["check"].get("answers"):
            same = [f"`{a}` is {'the `account`' if held['is'] == 'account' else 'what the setting `' + held['is'][8:] + '` says'}" for a, held in p["check"]["answers"].items() if held.get("is")]
            out[-1] += (" It passes if " + " and ".join(same) + "." if same else " It passes if the answer is filled in.")
        if p.get("notes"):
            out += ["", "**What else to know:**", "", *(f"- {n}" for n in p["notes"])]
    return "\n".join(out) + "\n"


def questions_page() -> str:
    held = QUESTIONS["questions"]
    back: dict[str, set] = {q: set() for q in held}
    for page, text in PAGE_TEXT.items():
        for q in re.findall(r"open-questions\.md#([a-z0-9-]+)", text):
            if q in back and page != "open-questions":
                back[q].add(page)
    talk = [q for q, v in held.items() if v.get("talk")]
    new = [q for q, v in held.items() if v.get("new") and not v.get("talk")]
    out = [MADE, "", "# Open questions", "", f"What isn't decided yet: {len(held)} questions. Each page of The Design marks the places that depend on one. What's written there is the proposal, unless the question says that it isn't on the pages yet. It isn't a decision.", "",
           f"**{len(talk)} of them have to be talked over.** They have a choice to make, or they would change something that was decided. For the other {len(held) - len(talk)}, the maintainer's yes is enough, and nothing of them is built before that. Most of those follow from what was decided, or they're how ChurchKit works today. {len(new)} are new, and say so.", "",
           "A number in parentheses, like (71), is the decision that a quote comes from. When a question is settled, it's taken off this list, and the mark on the page goes.", "",
           "**To be talked over:**", ""]
    out += [f"{n}. [{held[q]['title']}](#{q})" for n, q in enumerate(talk, 1)]
    for group in QUESTIONS["groups"]:
        mine = {q: v for q, v in held.items() if v["group"] == group["id"]}
        out += ["", f"## {group['title']}"] + (["", group["about"]] if group.get("about") else [])
        for q, v in mine.items():
            out += ["", f'<a id="{q}"></a>', "", f"### {v['title']}", "", v["why"].strip()]
            if v.get("decided"):
                out += ["", f"**Decided before:** {v['decided'].strip()}"]
            if v.get("choices"):
                out += ["", *(f"- {c}" for c in v["choices"])]
            if v.get("proposed"):
                out += ["", f"**Proposed:** {v['proposed'].strip()}"]
            if v.get("also"):
                out += ["", v["also"].strip()]
            tail = "*This one has to be talked over.*" if v.get("talk") else "*A yes is enough. It isn't how it works today.*" if v.get("new") else "*A yes is enough.*"
            if v.get("not_yet"):
                tail += " *The proposal isn't on the pages yet.*"
            if back[q]:
                tail += " On " + ", ".join(f"[{TITLES.get(b, b)}]({b}.md)" for b in sorted(back[q])) + "."
            else:
                wrong.append(f"no page points to the question '{q}'")
            out += ["", tail]
    return "\n".join(out) + "\n"


def table(head: list[str], rows) -> list[str]:
    return ["", "| " + " | ".join(head) + " |", "|" + " --- |" * len(head), *("| " + " | ".join(cell(c) for c in r) + " |" for r in rows)]


def needed(permission: str) -> str:
    """What a command takes, with every permission in it marked as a name."""
    return re.sub(r"(?<![`-])\b(change-RECORD-KIND|" + "|".join(sorted(FIXED_PERMISSIONS | {f"change-{k}" for k in KINDS}, key=len, reverse=True)) + r")\b(?![`-])", r"`\1`", permission) or "None"


def lists_page() -> str:
    M, K, moved = lists("messages")["messages"], lists("skills"), lists("moved")
    out = [MADE, "", "# Lists", "", "The commands, the files, the schedule, the skills, the example flows and the messages, what became of everything from before 0.12, and the small shapes that are used everywhere.", "",
           "> **Proposed.** All of these lists are a first draft, apart from how a command is made.", "", "## Commands", "", "Each one is typed after `churchkit`. `--help` after any of them says more. [Those about a flow](running.md#what-a-command-answers) answer with JSON, and with `--plain` in plain text. The others print something to be read, and with `--json` the data. Every command also takes `--church FOLDER`, to work with another church's folder, like a copy to try something on.", "",
           "**How they're made:** a thing, what to do with it, one id at most, and everything else with a full name. What the agent says has happened is in the past tense, like `task finished` and `message sent`.", "",
           "**Who said it** is in `--from`, like `--from person.john-carter`. Without it, it was said in the agent's main chat, and that counts as an admin's. It's written down as [`system`](people.md#the-admins), because nobody has said which person it was. What the agent does on its own, with nobody asking for it, is `--from agent`. If it came in a message, three more flags say from where: `--by` is the way, like `gmail`, `--address` is the address or the name that it came from there, and `--message-id` is the id of the message. All of them go with every command. A command that changes something for someone who wrote a message does nothing without them, or if the address isn't one that's saved for that person. ChurchKit compares the address with the ones that are saved for that person. If it isn't one of them, it doesn't count. What's said in the main chat, the agent itself with `--from agent`, and the schedule need none of the three.", "",
           "**If it was time for it,** `flow start` and `tool use` take `--from schedule.NAME`, like `--from schedule.post-a-clip`. [The schedule](agent.md#when-the-schedule-starts-something) says when that counts.", "",
           "**The permission** is what that person has to have. `change-RECORD-KIND` stands for the kind of the record, like `change-sermon`. An admin has all of them. [People](people.md#permissions) says who has which.", "",
           "**If a command changes something that someone asked for,** the agent shows them first what it is now and what it would be, because its instructions say so. [The command then does it](approvals.md#what-comes-in-without-being-asked)."]
    for g in COMMANDS["groups"]:
        out += ["", f"### {g['title']}"] + table(["Command", "What it does", "Permission", "Before 0.12"], ((f"`{c['use']}`", c["does"], needed(c.get("permission", "")), code(c["was"]) if c.get("was") else "New") for c in g["commands"]))
    out += ["", "### What became of the others"] + table(["Before 0.12", "Why it's gone"], ((f"`{n}`", w) for n, w in COMMANDS["gone"].items()))
    out += ["", "## Files", "", "Everything that isn't ChurchKit's own. [What ChurchKit keeps](data.md#where-everything-is) says which folders are saved to the church's repository."]
    for g in FILES["groups"]:
        out += ["", f"### {g['title']}"] + table(["File", "What it is", "Its fields"], ((f"`{f['path']}`", f["what"], f"[{SCHEMAS[f['schema']]['title']}]({where(f['schema'])})" if f.get("schema") else "") for f in g["files"]))
    out += ["", "## The schedule", "", "What has to run regularly, whatever flows a church has. [The agent](agent.md#the-schedule) explains it."]
    out += table(["Name", "Cron", "What the agent is told", "What it's for"], ((f"`{r['name']}`", f"`{r['cron']}`", r["prompt"], r["does"]) for r in SCHEDULE["required"]))
    out += ["", "## Skills", "", "> **Open:** " + asks(["skills"]), "", "The names have `churchkit-` in front of them where the agent sees them, so that they don't get mixed up with skills of its own."]
    out += table(["Skill", "When the agent uses it", "Its commands"], ((f"`{k['name']}`", k["when"] + (". " + k["also"] if k.get("also") else ""), code(k["commands"]) or "None") for k in K["skills"]))
    out += ["", "### Where the old skills went"] + table(["Before 0.12", "What it said is now in"], ((f"`{n}`", w) for n, w in K["gone"].items()))
    out += ["", "## Example flows", "", "> **Open:** " + asks(["examples"]), "", "These come with ChurchKit's program. A church's own flow is begun from the closest one."]
    out += table(["Example", "Works on", "What it's for", "Before 0.12"], ((f"`{e['name']}`", f"`{e['works_on']}`", e["what"], code(e["was"]) if e.get("was") else "New") for e in lists("examples")["examples"]))
    out += ["", "## Messages", "", "> **Open:** " + asks(["messages"]), "", "What everything that ChurchKit writes to people has to say. The agent can put it in its own words, as long as everything to approve is in it. What a preacher, a hymn or a person said stays exact. What's in braces is filled in. If a blank is empty, its line is left out. The subject is only for a mailbox. What [the provider says under `subject`](provider-list.md#gmail) stands in front of it, like `Sermons: Is this okay?`.", "",
           "**A message that asks something has a table:** each answer, what the agent hands in as `--meaning`, and what it does. Each of them belongs to [a kind of question](work-files.md#question). \"Not now\", \"I'll send it tonight\" and \"I don't have one yet\" are `later` for every question, also where the table has no line for it: nothing changes, the question stays open, and the agent decides when to bring it up again. Any other answer that's none of these is `unclear`, and the person is asked once more. Every answer that's offered has a number, and keeps it, whatever words the agent uses. If one isn't offered this time, the others are counted anew, so there's never a gap. [The question's file](work-files.md#question) keeps what each number meant in that message. Without an answer, nothing happens. [The admins hear once that it's stuck](#stuck). A message without a table only tells something. A few are what the agent says by itself, before it runs a command, and ChurchKit keeps no question for those."]
    for m in M:
        out += ["", f"### {m['name']}", "", f"**When:** {m['when']}. **To:** {m['to'][0].lower() + m['to'][1:]}.", "", f"> **{m['subject']}**", ">", *("> " + line if line else ">" for line in m["words"].strip().split("\n"))]
        if m.get("agent_decides"):
            out += ["", f"**The agent decides when to send it,** with `churchkit message new --kind {m['name']}`." + {"stuck": " If the step has `help_after`, ChurchKit makes it after that time.", "help": " If the step has `help_after`, ChurchKit makes it after that time.", "looks-off": " That's for something whose words are about a day that has passed. In the other cases, ChurchKit makes it."}.get(m["name"], "")]
        if m.get("same_as"):
            out += ["", f"It's the same question as in [`{m['same_as']}`](#{m['same_as']}), with the same answers."]
        if m.get("answers"):
            out += ["", f"**Kind of question:** `{m['kind']}`"] + table(["They say", "Meaning", "What it does"], ((a["says"], f"`{a['meaning']}`", a["does"]) for a in m["answers"]))
    out += ["", "## What became of the old settings", "", "Every setting that isn't here kept its name."] + table(["Before 0.12", "Now"], ((f"`{n}`", w) for n, w in moved["settings"].items()))
    out += ["", "### And of the old files"] + table(["Before 0.12", "Now"], ((f"`{n}`", w) for n, w in moved["files"].items()))
    out += ["", "### And of what a flow could say"] + table(["Before 0.12", "Now"], ((f"`{n}`", w) for n, w in moved["flow_keys"].items()))
    out += ["", "### And of a record's fields", "", "Every field that isn't here kept its name."] + table(["Before 0.12", "Now"], ((n if "`" in n else f"`{n}`", w) for n, w in moved["fields"].items()))
    out += ["", "## Small shapes", "", "These are used in many places. They're in `spec/schemas/common.schema.json`."] + table(["Shape", "What it is", "How it's written"], ((f"`{n}`", s["description"], writes(s)) for n, s in SCHEMAS["common"]["$defs"].items()))
    return "\n".join(out) + "\n"


# Checking the whole ---------------------------------------------------------------------
def anchor(heading: str) -> str:
    text = re.sub(r"<[^>]+>|`|\*\*", "", heading)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"[^\w\- ]", "", text.lower()).strip().replace(" ", "-")


def anchors(text: str) -> set[str]:
    out, seen = set(), {}
    for line in re.sub(r"^(`{3,}).*?^\1", "", text, flags=re.S | re.M).splitlines():
        if m := re.match(r"#{1,6} (.+)", line):
            a = anchor(m.group(1))
            n = seen.get(a, 0)
            seen[a] = n + 1
            out.add(a if not n else f"{a}-{n}")
        out |= set(re.findall(r'<a id="([^"]+)">', line))
    return out


def part_of(name: str) -> dict:
    """The schema of what an example on a page shows: `flow`, or a part like `sermon.media`."""
    first, *rest = name.split(".")
    held = SCHEMAS[first]
    for p in rest:
        held = whole(held)
        held = held["properties"][p] if p in held.get("properties", {}) else held["additionalProperties"]
    return {"$ref": held["$ref"]} if set(held) == {"$ref"} else held


def check_examples() -> int:
    count = 0
    for name, s in SCHEMAS.items():
        Draft202012Validator.check_schema(s)
        for e in s.get("examples", []):
            count += 1
            wrong.extend(f"schema {name}, its example: {p}" for p in problems(s, e))
            if name == "flow":
                wrong.extend(f"schema flow, its example: {p}" for p in flow_problems(e))
            if name == "configured-provider":
                wrong.extend(f"schema {name}, its example: {p}" for p in provider_problems(e))
    for page, text in PAGE_TEXT.items():
        for form, name, body in re.findall(r"^```(yaml|json) as=([\w.-]+)\n(.*?)^```", text, flags=re.S | re.M):
            count += 1
            value = load(body) if form == "yaml" else json.loads(body)
            try:
                found = problems(part_of(name), value)
            except KeyError as err:
                found = [f"there's no {err}"]
            if name == "flow" and not found:
                found = flow_problems(value)
            if name == "configured-provider" and not found:
                found = provider_problems(value)
            wrong.extend(f"{page}, the example of {name}: {p}" for p in found)
    return count


def spread(field: str, step: dict, kind: str) -> list[str]:
    """What a contract's field means in one step: `record`, `this` and `{for}` filled in."""
    names = [field.replace("record.", f"{kind}.", 1).replace(".this", f".{step['tool']}")]
    for key in re.findall(r"\{(\w+)\}", field):
        value = step.get("settings", {}).get(key, "{" + key + "}")
        names = [n.replace("{" + key + "}", v) for n in names for v in (value if isinstance(value, list) else [value])]
    return names


def only_churchkit(field: str) -> bool:
    """Whether a person can't give this field, because only ChurchKit writes it."""
    kind, first, *_ = field.split(".")
    return kind in KINDS and whole(KINDS[kind])["properties"].get(first, {}).get("x-given") == "churchkit"


def works_with_kind(tool: str, flow_kind: str) -> str:
    """The kind that a step works on: the flow's own, or one whose records belong to it, like the clips of a sermon."""
    kinds = TOOLS.get(tool.split(".")[1], {}).get("works_on", [])
    if not kinds or flow_kind in kinds or "any" in kinds:
        return flow_kind
    return next((k for k in kinds if (k, flow_kind) in LINKS), flow_kind)


def flow_problems(flow: dict) -> list[str]:
    """What ChurchKit would say of a flow before it starts, as far as the contracts can tell."""
    out, flow_kind, made = [], flow["works_on"], {}
    names = [s["name"] for s in flow["steps"]]
    for n in {n for n in names if names.count(n) > 1}:
        out.append(f"two steps are called '{n}'")
    for step in flow["steps"]:
        contract = TOOLS.get(step["tool"].split(".")[1])
        if not contract:
            out.append(f"{step['name']}: there's no tool '{step['tool']}'")
            continue
        kind = works_with_kind(step["tool"], flow_kind)
        brings_new = kind == "church" and contract.get("begins") and not contract.get("needs")
        if contract.get("works_on") and "any" not in contract["works_on"] and kind not in contract["works_on"] and not brings_new:
            out.append(f"{step['name']}: {step['tool']} doesn't work on a {kind}")
        offered = PROVIDERS[World.set_up[step["tool"].split(".")[0]]]
        allowed = {**contract.get("settings", {}), **offered.get("settings", {}), **offered["tools"][contract["name"]].get("settings", {}), "instructions": {}, "late": {}}
        for key, value in step.get("settings", {}).items():
            if key not in allowed:
                out.append(f"{step['name']}: {step['tool']} has no setting '{key}'")
            elif allowed[key]:
                out.extend(f"{step['name']}, setting {key}: {p}" for p in problems(allowed[key], value))
        for key in contract.get("must_set", []):
            if key not in step.get("settings", {}) and key not in World.given.get(step["tool"], ()):
                out.append(f"{step['name']}: '{key}' has to be given")
        could = {n for f in contract.get("may_give", []) for n in spread(f, step, kind)}
        out.extend(f"{step['name']}: it leaves out {f}, which {step['tool']} doesn't make, or always makes" for f in step.get("exclude", []) if f not in could)
        for f in [] if brings_new else contract.get("gives", []):
            for n in spread(f, step, kind):
                if n in made:
                    out.append(f"{step['name']} and {made[n]} both make {n}")
                made[n] = step["name"]
    asked_here = {n for s in flow["steps"] if "approval" in s for key in ("gives", "may_give", "changes") for f in TOOLS[s["tool"].split(".")[1]].get(key, []) for n in spread(f, s, works_with_kind(s["tool"], flow_kind))} if not any("there's no tool" in o for o in out) else set()
    only_may = {n: s["name"] for s in flow["steps"] for f in TOOLS.get(s["tool"].split(".")[1], {}).get("may_give", []) for n in spread(f, s, works_with_kind(s["tool"], flow_kind))}
    for step in flow["steps"]:
        for f in step.get("approval", {}).get("covers", []):
            if f not in made and only_may.get(f, step["name"]) != step["name"]:
                always = [n for n, by in made.items() if by == only_may[f]]
                out.append(f"{step['name']}: its approval covers {f}, which the step '{only_may[f]}' only may make. It comes along with what that step always makes" + (f", so name {' or '.join(always)}" if always else ""))
            elif f not in made or made[f] == step["name"]:
                out.append(f"{step['name']}: its approval covers {f}, and no other step makes it")
            elif f in asked_here:
                out.append(f"{step['name']}: its approval covers {f}, and the step '{made[f]}' has an approval of its own")
            elif f.split(".")[0] != works_with_kind(step["tool"], flow_kind):
                out.append(f"{step['name']}: its approval covers {f}, which is on another kind of record")
    may = {n for s in flow["steps"] for key in ("may_give", "changes") for f in TOOLS[s["tool"].split(".")[1]].get(key, []) for n in spread(f, s, works_with_kind(s["tool"], flow_kind)) if n not in s.get("exclude", [])}
    asked_for = {f for s in flow["steps"] if s["tool"] == "churchkit.ask" for f in s.get("settings", {}).get("for", [])}
    for step in flow["steps"]:
        kind = works_with_kind(step["tool"], flow_kind)
        for f in TOOLS[step["tool"].split(".")[1]].get("needs", []):
            for n in spread(f, step, kind):
                if n not in made and n not in may and "{" not in n and n.startswith(kind + ".") and only_churchkit(n):
                    out.append(f"{step['name']} needs {n}, and nothing makes it")
        for f, case in TOOLS[step["tool"].split(".")[1]].get("needs_when", {}).items():
            given = {*step.get("settings", {}), *World.given.get(step["tool"], ())}
            film = any(s.get("settings", {}).get("want") == "video" for s in flow["steps"])
            if any(v == "left-out" and k in given for k, v in case.items()) or case.get("record.recording.kind") == "audio" and film:
                continue
            for n in spread(f, step, kind):
                if n not in made and n not in asked_for and n not in step.get("requires", []):
                    out.append(f"{step['name']} needs {n} in one case ({', '.join(f'{k}: {v}' for k, v in case.items())}), and nothing makes it")
        has = {n for f in TOOLS[step["tool"].split(".")[1]].get("needs", []) for n in spread(f, step, kind)} | set(step.get("requires", []))
        has |= {n for n, by in made.items() if f"step.{by}" in step.get("requires", [])}
        for key in ("words", "subject"):
            for n in re.findall(r"\{([a-z][a-z-]*(?:\.[a-z0-9_-]+)+)\}", str(step.get("settings", {}).get(key, ""))):
                if n not in has:
                    out.append(f"{step['name']}: its {key} name {n}, which it neither needs nor requires")
        for r in step.get("requires", []):
            if r.startswith("step."):
                if r[5:] not in names:
                    out.append(f"{step['name']} requires {r}, and there's no such step")
            elif r not in made and r not in may and only_churchkit(r):
                out.append(f"{step['name']} requires {r}, and nothing makes it")
    return out


def provider_problems(value: dict) -> list[str]:
    """What ChurchKit would say of a configured provider: a setting that it or its tools don't have, or a value that isn't allowed."""
    p, out = PROVIDERS[value["provider"]], []
    for where_, given, known in [("settings", value.get("settings", {}), p.get("settings", {})),
                                 *((f"tools.{t}", held, {**TOOLS.get(t, {}).get("settings", {}), **p["tools"].get(t, {}).get("settings", {}), "instructions": {}, "late": {}}) for t, held in value.get("tools", {}).items())]:
        for key, v in given.items():
            if key not in known:
                out.append(f"{where_}: there's no setting '{key}'")
            elif known[key]:
                out.extend(f"{where_}.{key}: {m}" for m in problems(known[key], v))
    out.extend(f"'{t}' isn't one of its tools" for t in value.get("tools", {}) if t not in p["tools"])
    return out


def check_contracts() -> None:
    both = set(SCHEMAS["church"]["properties"]) & set(SCHEMAS["church-settings"]["properties"])
    wrong.extend(f"'{f}' is in the church's settings and in its record, so `church.{f}` means two things" for f in sorted(both))
    for name, t in TOOLS.items():
        wrong.extend(f"tool {name}: {p}" for p in problems(SCHEMAS["contract"], t))
        anything = t.get("works_on") == ["any"]
        kinds = list(KINDS) if anything else list(t.get("works_on", [])) or ([t["begins"]] if t.get("begins") else [])
        for key in ("needs", "needs_when", "uses", "gives", "may_give", "changes", "adds", "remade_with"):
            for f in t.get(key, []):
                if key == "remade_with" and f in (*READS, "named", "shown"):
                    continue
                full = f
                for place in re.findall(r"\{(\w+)\}", f):
                    s = t.get("settings", {}).get(place)
                    if s is None:
                        wrong.append(f"tool {name}: {f} names the setting '{place}', and it has none")
                    full = "" if '#/$defs/field"' in json.dumps(s or {}) else full.replace("{" + place + "}", "main-channel.post-video")
                if not full:
                    continue
                first, *path = full.replace(".this", ".main-channel.post-video").split(".")
                there = [(kind, field_there(kind, path)) for kind in {"record": kinds, "new": [t.get("begins")]}.get(first, [first])]
                if anything and any(not m for _, m in there):
                    continue
                wrong.extend(f"tool {name}: {f}: {m}" for _, m in there if m)
        for m in t.get("must_set", []):
            if m not in t.get("settings", {}):
                wrong.append(f"tool {name}: '{m}' must be set, and it's no setting")
        if ("shown" in t.get("remade_with", [])) != ("shown" in t.get("returns", {})):
            wrong.append(f"tool {name}: `shown` is in remade_with or in returns, and not in both")
        if t.get("finds") and t["finds"] not in TOOLS:
            wrong.append(f"tool {name}: it finds with '{t['finds']}', which is no tool")
        for f in t.get("only_with", {}):
            if f not in t.get("may_give", []):
                wrong.append(f"tool {name}: {f} is only looked for with a setting, and isn't in may_give")
        if name not in ("use-files", "use-a-browser", "use-a-connection") and not any(name in p["tools"] for p in PROVIDERS.values()):
            wrong.append(f"tool {name}: no provider offers it")
    for name, p in PROVIDERS.items():
        wrong.extend(f"provider {name}: {m}" for m in problems(SCHEMAS["provider"], p))
        if p["name"] != name:
            wrong.append(f"provider {name}: its name is '{p['name']}'")
        if any(t in p["tools"] for t in ("think", "use-files", "use-a-browser", "use-a-connection")) != ("helper_is" in p):
            wrong.append(f"provider {name}: a helper says which kind it is, and nothing else does")
        for t, held in p["tools"].items():
            if (t in TOOLS) == ("contract" in held):
                wrong.append(f"provider {name}: '{t}' " + ("is on ChurchKit's list and brings a contract" if t in TOOLS else "has no contract"))
            for u in held.get("uses_tools", []):
                if u not in TOOLS:
                    wrong.append(f"provider {name}: '{t}' uses '{u}', which is no tool")
            if t.startswith("post-") and t != "post-story" and name != "by-hand" and "link_form" not in held:
                wrong.append(f"provider {name}: '{t}' doesn't say what its links look like")
            if held["done_by"] == "both":
                for part in held["parts"][:-1]:
                    if part["done_by"] == "agent" and "returns" not in part:
                        wrong.append(f"provider {name}: '{t}': the part '{part['name']}' doesn't say what it hands on")
            if t in TOOLS and TOOLS[t].get("sends") is not True and held.get("shows_within"):
                wrong.append(f"provider {name}: '{t}' doesn't send, and says how long it takes to show")
            if (t == "send-message") != ("message_ids" in held):
                wrong.append(f"provider {name}: 'send-message' says whether its messages have an id, and no other tool does")
        for m in p.get("must_set", []):
            if m not in p.get("settings", {}):
                wrong.append(f"provider {name}: '{m}' must be set, and it's no setting")
        for a, held in p["check"].get("answers", {}).items():
            if held.get("is") == "account" and "account" not in p:
                wrong.append(f"provider {name}: its check compares '{a}' with the account, and it has none")
            if held.get("is", "").startswith("setting.") and held["is"][8:] not in p.get("settings", {}):
                wrong.append(f"provider {name}: its check compares '{a}' with a setting that it doesn't have")
        for u in p.get("set_up", []):
            for t in u.get("for", []):
                if t not in p["tools"]:
                    wrong.append(f"provider {name}: '{u['name']}' is for '{t}', which it doesn't offer")
            if u["kind"] == "test" and "for" not in u:
                wrong.append(f"provider {name}: nothing says what the test '{u['name']}' is for")
            if (u["kind"] == "key") != ("key" in u):
                wrong.append(f"provider {name}: '{u['name']}' is a key without a name, or a name without a key")


# The commands -----------------------------------------------------------------------------
class Command:
    """What may be typed after one command: whether it takes one thing inline, and its flags."""

    def __init__(self, use: str):
        words = use.replace("[", " [ ").replace("]", " ] ").split()
        self.name, self.inline, self.flags, self.needs = "", None, {}, []
        optional, flag, names = 0, None, []
        for w in words:
            if w in "[]":
                optional, flag = optional + (1 if w == "[" else -1), None
            elif w.startswith("--"):
                flag = w[2:]
                self.flags[flag] = False
                self.needs += [] if optional else [flag]
            elif flag:
                self.flags[flag], flag = True, None  # it has a value
            elif w[0].isupper():
                if self.inline is not None:
                    wrong.append(f"the command '{use}' has two things inline")
                self.inline = "may" if optional else "has to"
            else:
                names.append(w)
        self.name = " ".join(names)


# These go with every command.
ALWAYS = {"from": True, "by": True, "address": True, "message-id": True, "church": True, "json": False, "plain": False, "help": False}


def all_commands() -> dict[str, Command]:
    """The ones in the list, and the ones that a line of it names besides, like `flow unset`. Those take what their line has."""
    out = {}
    for c in (c for g in COMMANDS["groups"] for c in g["commands"]):
        one = Command(c["use"])
        out[one.name] = one
    things = {n.split()[0] for n in out if " " in n}
    for c in (c for g in COMMANDS["groups"] for c in g["commands"]):
        main, spans = Command(c["use"]), re.findall(r"`([^`]+)`", c["does"])
        more = {" ".join(s.split()[:2]) for s in spans if re.match(r"[a-z]+ [a-z][a-z-]*$", s) and (s.split()[0] in things or s.split()[0] in ("kind", "rule"))}
        if "Each of them has" in c["does"]:
            more |= {f"{thing} {verb}" for thing in {m.split()[0] for m in more} | {main.name.split()[0]} for verb in spans if re.fullmatch(r"[a-z]+", verb)}
        for name in more - set(out):
            also = Command(name)
            also.inline = "may"
            also.flags = {**main.flags, **{s[2:]: True for s in spans if re.fullmatch(r"--[a-z-]+", s)}}
            out[name] = also
    return out


def any_name(command: str, tool_: str | None) -> set[str]:
    """What `--FIELD` and `--SETTING` may stand for."""
    if command == "report send":
        return {"title", "files", *SCHEMAS["report"]["properties"]["parts"]["properties"]}
    if command in ("tool use", "flow add-step"):
        provider, _, tool = (tool_ or "").partition(".")
        held = [TOOLS.get(tool, {})] if tool in TOOLS else list(TOOLS.values())
        held += [PROVIDERS[World.set_up[provider]], PROVIDERS[World.set_up[provider]]["tools"].get(tool, {})] if provider in World.set_up else []
        return {n for h in held for n in h.get("settings", {})}
    return {n for k in KINDS.values() for n in whole(k)["properties"]} | ({"link"} if command == "message answered" else set())


def command_problem(words: list[str], whole_one: bool = False) -> str:
    """What's wrong with a command as it's written, or "". With `whole_one`, everything that it can't do without has to be there."""
    name = next((" ".join(words[:n]) for n in (2, 1) if " ".join(words[:n]) in KNOWN), None)
    if name is None:
        return "" if len(words) == 2 and words[1] == "--help" and any(k.startswith(words[0] + " ") for k in KNOWN) else "there's no such command"
    known, inline, given, rest = KNOWN[name], [], set(), words[len(name.split()):]
    flags = {**ALWAYS, **known.flags}
    tool = rest[rest.index("--tool") + 1] if "--tool" in rest[:-1] else next((w for w in rest if not w.startswith("--")), None)
    if "--from" in rest[:-1] and rest[rest.index("--from") + 1].startswith("schedule.") and name not in ("flow start", "tool use"):
        return f"`{name}` can't come from the schedule"
    while rest:
        w = rest.pop(0)
        if not w.startswith("--"):
            inline.append(w)
            continue
        flag, _, value = w[2:].partition("=")
        given.add(flag)
        if flag not in flags or flag in ("FIELD", "SETTING") and flag not in known.flags:
            if not ({"FIELD", "SETTING"} & set(known.flags)) or flag.replace("-", "_") not in any_name(name, tool):
                return f"`{name}` has no `--{flag}`"
        if flags.get(flag, True) and not value:
            if not rest or rest[0].startswith("--"):
                return f"`--{flag}` of `{name}` has no value"
            rest.pop(0)
    if len(inline) > 1:
        return f"it has {len(inline)} things inline: {', '.join(inline)}"
    if inline and known.inline is None:
        return f"`{name}` takes nothing inline, and it has '{inline[0]}'"
    if whole_one:
        if known.inline == "has to" and not inline:
            return f"`{name}` doesn't say which one"
        if lacks := [f for f in known.needs if f not in given]:
            return f"`{name}` lacks `--{lacks[0]}`"
    return ""


def commands_in(value) -> list[list[str]]:
    """Every command that is written as a list of words, however deep it stands."""
    if isinstance(value, list):
        return [value] if value[:1] == ["churchkit"] and all(isinstance(v, str) for v in value) else [c for v in value for c in commands_in(v)]
    return [c for v in value.values() for c in commands_in(v)] if isinstance(value, dict) else []


def written_commands(text: str) -> list[str]:
    """Every command in a text: between backticks, on a line of its own, after the word "run", and in a drawing. Without the word `churchkit`."""
    things, uses, out = {k.split()[0] for k in KNOWN if " " in k}, {c["use"] for g in COMMANDS["groups"] for c in g["commands"]}, []
    text = re.sub(r"^ *`{3,}.*$", "", text, flags=re.M)
    for span in re.findall(r"`([^`\n]+)`", text):
        span = span.replace("\\|", "|")
        if m := re.match(r"(?:\./)?churchkit (.+)", span):
            out.append(m[1])
        elif span not in uses and re.match(r"[a-z]+ [a-z][a-z-]*( |$)", span) and span.split()[0] in things:
            out.append(span)
    text = re.sub(r"`[^`\n]+`", "", text)
    for line in text.splitlines():
        if m := re.match(r"\s*(?:\$ )?(?:\./)?churchkit ([a-z].*)", line):
            out.append(m[1])
        elif m := re.search(r"\b[Rr]un:? +churchkit ([a-z].*?)(?=\. |\.$|, |$)", line):
            out.append(m[1])
        elif m := re.search(r"(?:->>|-->>)\w+: ([a-z]+ [a-z][a-z-]*(?: .*)?)$", line):
            out += [m[1]] if m[1].split()[0] in things else []
        else:
            out += [" ".join(w.split()[:2]) for w in re.findall(r"(?<![\w./-])churchkit ([a-z]+(?: [a-z][a-z-]*)?)", line)]
        out += [b for b in re.findall(r"<b>([a-z]+ [a-z-]+)</b>", line) if b.split()[0] in things]
    return out


def check_commands() -> int:
    """Every command, wherever it's written, is one from the list: its words, one thing inline at most, and only flags that it has."""
    count = 0
    texts = {**PAGE_TEXT, **{f"schema {n}": "\n".join(texts_in(s)) for n, s in SCHEMAS.items()}, **{f"spec/{n}.yaml": "\n".join(texts_in(lists(n))) for n in ("questions", "messages", "skills", "schedule", "files", "examples", "tools")},
             **{f"provider {n}": "\n".join(texts_in(p)) for n, p in PROVIDERS.items()}}
    for where_, text in texts.items():
        for said_ in written_commands(text):
            count += 1
            try:
                words = shlex.split(said_)
            except ValueError:
                words = said_.split()
            if m := command_problem(words):
                wrong.append(f"{where_}: 'churchkit {said_[:70]}': {m}")
        if where_ in PAGE_TEXT:
            known = set(ALWAYS) | {f for c in KNOWN.values() for f in c.flags} | any_name("message answered", None) | any_name("report send", None)
            wrong.extend(f"{where_}: no command has the flag `--{f}`" for f in set(re.findall(r"`--([a-z][a-z-]*)", text)) if f not in known and not f.startswith("ck-"))  # those are colors in a stylesheet
    shown = [(f"schema {n}", e) for n, s in SCHEMAS.items() for e in s.get("examples", [])]
    shown += [(page, json.loads(body)) for page, text in PAGE_TEXT.items() for body in re.findall(r"^```json(?: as=[\w.-]+)?\n(.*?)^```", text, flags=re.S | re.M) if body.lstrip()[0] in "[{"]
    for where_, value in shown:
        for words in commands_in(value):
            count += 1
            if m := command_problem(words[1:], whole_one=True):
                wrong.append(f"{where_}: an answer says to run '{' '.join(words)[:80]}': {m}")
    for k in lists("skills")["skills"]:
        wrong.extend(f"skill {k['name']}: there's no command '{c}'" for c in k["commands"] if c not in KNOWN)
    return count


def texts_in(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    return [t for v in (value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()) for t in texts_in(v)]


def check_words() -> None:
    """Every field, tool and skill that a page names has to be there."""
    names_ = {k["name"] for k in lists("skills")["skills"]}
    prompts = [r["prompt"] for r in SCHEDULE["required"]] + [t["prompt"] for t in SCHEMAS["schedule"]["examples"][0]["tasks"]]
    wrong.extend(f"the schedule names the skill '{n}', which isn't one" for p in prompts for n in re.findall(r"\bchurchkit-([a-z-]+)", p) if n not in names_)
    for page, text in PAGE_TEXT.items():
        if page in ("lists", "website-form", "open-questions"):
            continue
        for name in set(re.findall(r"`([a-z][a-z0-9-]*(?:\.[a-z][a-z0-9_-]*)+)`", text)):
            first, *path = name.split(".")
            if first in KINDS and first != "person" and path[-1] not in ("json", "yaml", "md"):
                if m := field_there(first, path):
                    wrong.append(f"{page}: `{name}`: {m}")
            elif first in World.set_up and len(path) == 1 and path[0] not in ("yaml", "json", "com"):
                if m := tool_there(name):
                    wrong.append(f"{page}: `{name}`: {m}")


# What The Design had before, and has in no place anymore. Only the list of what became of the old may name it.
GONE = {"a title": r"(?<![\w.])title\.[a-z]", "`titles`": r"^titles:|\"titles\": \[", "`counts_as`": r"counts[_ ]as:|counts_as", "who-may": r"who-may",
        "a role of one day": r"role\.(preacher|slides|everyone|media|music)\b", "a sermon's picture": r"(sermon|record)\.picture\b|make-picture|data/pictures", "a length of time in ISO 8601": r"\bP(T?\d+[WDHM])+\b",
        "clips that go out ahead": r"\bahead: true|`ahead`|\"ahead\"", "a name that's gone": r"\b(do_now|ask_after|give_up_after|max_copies|when_full|if_nobody_answers|in_turn|quiet_hours|agent_only|ai_note|can_approve|replace-admin|every-morning|reach-owner|(?<!from-)saved-order|change-look|has_to_say_yes)\b", "where one sermon goes": r"\bsermon\.goes_to\b|`goes_to`\]\(flows\.md", "an old command": r"\b(flow (answer|again|continue)|question (ask|sent|answer)|outbox sent)\b"}


def check_gone() -> None:
    texts = {**PAGE_TEXT, "lists": PAGE_TEXT["lists"].partition("## What became of the old settings")[0], **{f"schema {n}": json.dumps(s, ensure_ascii=False) for n, s in SCHEMAS.items()},
             **{f"spec/{n}.yaml": (SPEC / f"{n}.yaml").read_text(encoding="utf-8") for n in ("questions", "messages", "skills", "schedule", "files", "examples", "tools", "pages", "commands")},
             **{f"provider {p.stem}": p.read_text(encoding="utf-8") for p in (SPEC / "providers").glob("*.yaml")}}
    for where_, text in texts.items():
        for what, form in GONE.items():
            if m := re.search(form, text, flags=re.M):
                wrong.append(f"{where_}: it still has {what}: '{text[max(0, m.start() - 20):m.end() + 20]}'".replace("\n", " "))


def check_messages() -> None:
    """A message that asks something says which kind of question it is, and what each answer does."""
    question = SCHEMAS["question"]["properties"]
    kinds = {o["const"] for o in question["kind"]["oneOf"]}
    means = {o["const"] for o in question["answers"]["items"]["properties"]["says"]["items"]["properties"]["means"]["oneOf"]}
    held = {m["name"]: m for m in lists("messages")["messages"]}
    for name, m in held.items():
        if m.get("same_as") and not held.get(m["same_as"], {}).get("answers"):
            wrong.append(f"message {name}: '{m['same_as']}' has no answers")
        if ("kind" in m) != ("answers" in m) or "kind" in m and m["kind"] not in kinds:
            wrong.append(f"message {name}: a kind of question goes with answers, and is one of {', '.join(sorted(kinds))}")
        wrong.extend(f"message {name}: there's no meaning '{a['meaning']}'" for a in m.get("answers", []) if a["meaning"] not in means)
        numbered = len(re.findall(r"^[1-9] - ", m["words"], flags=re.M))
        if numbered and len(m.get("answers", [])) < numbered or not numbered and m["words"].rstrip().endswith("?") and not (m.get("answers") or m.get("same_as")):
            wrong.append(f"message {name}: it asks something, and the table doesn't say what each answer does")
    decides = {name for name, m in held.items() if m.get("agent_decides")}
    new = next(c["does"] for g in COMMANDS["groups"] for c in g["commands"] if c["use"].startswith("message new"))
    if decides != (named := set(re.findall(r"`([a-z-]+)`", new)) & set(held)):
        wrong.append(f"the command `message new` and the messages that the agent decides on don't name the same ones: {', '.join(sorted(decides ^ named))}")


def check_links() -> int:
    count, held = 0, {p: anchors(t) for p, t in PAGE_TEXT.items()}
    for page, text in PAGE_TEXT.items():
        plain = re.sub(r"^(`{3,}).*?^\1", "", text, flags=re.S | re.M)
        for label, to in re.findall(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)\)", plain):
            if to.startswith(("http", "mailto")):
                continue
            count += 1
            file, _, a = to.partition("#")
            target = file.removesuffix(".md") if file else page
            if target not in held:
                wrong.append(f"{page}: the link '{to}' leads nowhere")
            elif a and a not in held[target]:
                wrong.append(f"{page}: '{to}' has no such heading")
            if target == "open-questions" and a in QUESTIONS["questions"] and page != "open-questions" and "Open" in label and label != "Open":
                wrong.append(f"{page}: a link to the question '{a}' has the wrong words")
    return count


def check_cut_off() -> None:
    """A comma without quotes cuts a text off in YAML, and what comes after it is a name with nothing behind it."""
    def walk(value, where_: str) -> None:
        for k, v in value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else ():
            if v is None and isinstance(value, dict):
                wrong.append(f"{where_}: a text is cut off before '{k}'. It needs quotes")
            walk(v, f"{where_}.{k}")
    for p in sorted([*SPEC.glob("*.yaml"), *(SPEC / "providers").glob("*.yaml")]):
        walk(load(p.read_text(encoding="utf-8")), p.name)


def check_open() -> None:
    def walk(s, name):
        if isinstance(s, dict):
            for q in s.get("x-open", []):
                if q not in QUESTIONS["questions"]:
                    wrong.append(f"schema {name}: there's no question '{q}'")
            for v in s.values():
                walk(v, name)
        elif isinstance(s, list):
            for v in s:
                walk(v, name)
    for name, s in SCHEMAS.items():
        walk(s, name)
    groups = {g["id"] for g in QUESTIONS["groups"]}
    wrong.extend(f"the question '{q}' is in no group" for q, v in QUESTIONS["questions"].items() if v["group"] not in groups)


def check_old() -> None:
    """Every tool, way, command and skill of before has its place, or a reason why it's gone."""
    import tomllib
    was = {w for t in TOOLS.values() for w in t.get("was", [])} | set(TOOL_LIST["gone"])
    wrong.extend(f"nothing says what became of the tool '{p.parent.name}'" for p in sorted(ROOT.glob("tools/*/tool.toml")) if p.parent.name not in was)
    ways = {w for p in PROVIDERS.values() for w in p.get("was", [])} | set(TOOL_LIST["gone_ways"])
    for p in sorted(ROOT.glob("providers/*/provider.toml")):
        for w in tomllib.loads(p.read_text(encoding="utf-8")).get("ways", []):
            if f"{p.parent.name}/{w['name']}" not in ways:
                wrong.append(f"nothing says what became of '{p.parent.name}/{w['name']}'")
    if (ROOT / "kit" / "cli.py").exists():
        before = set(re.findall(r'\bsub\.add_parser\(\s*"([a-z-]+)"', (ROOT / "kit" / "cli.py").read_text(encoding="utf-8")))
        now = {w for g in COMMANDS["groups"] for c in g["commands"] for w in c.get("was", [])} | set(COMMANDS["gone"])
        wrong.extend(f"nothing says what became of the command '{c}'" for c in sorted(before - now))
    held: dict[str, set] = {}
    for t in TOOLS.values():
        for w in t.get("was", []):
            held.setdefault(w, set()).update(t.get("settings", {}))
    for p in PROVIDERS.values():
        for w in p.get("was", []):
            held.setdefault(w.split("/")[0], set()).update(p.get("settings", {}))
    held.setdefault("transcribe", set()).update(PROVIDERS["whisper"]["settings"], PROVIDERS["whisper"]["tools"]["transcribe"]["settings"])
    moved = lists("moved")["settings"]
    for p in sorted([*ROOT.glob("tools/*/tool.toml"), *ROOT.glob("providers/*/provider.toml")]):
        old = tomllib.loads(p.read_text(encoding="utf-8"))
        for name in {**old.get("settings", {}), **old.get("takes", {})}:
            if name not in held.get(p.parent.name, set()) and f"{p.parent.name}.{name}" not in moved:
                wrong.append(f"nothing says what became of the setting '{p.parent.name}.{name}'")
    skills = set(lists("skills")["gone"])
    wrong.extend(f"nothing says what became of the skill '{p.name}'" for p in sorted((ROOT / ".agents" / "skills").glob("church-*")) if p.name not in skills)


KNOWN = all_commands()


# Running it -----------------------------------------------------------------------------
PAGE_TEXT = {p.stem: p.read_text(encoding="utf-8") for p in sorted(PAGES.glob("*.md"))}
TITLES = {n: (re.search(r"^# (.+)$", t, flags=re.M) or [None, n])[1] for n, t in PAGE_TEXT.items()}


def retitle() -> None:
    """A link to a question always has the question's own words."""
    for page, text in PAGE_TEXT.items():
        new = re.sub(r"(\*\*Open:\*\* )\[[^\]]*\]\(open-questions\.md#([a-z0-9-]+)\)", lambda m: f"{m.group(1)}[{QUESTIONS['questions'][m.group(2)]['title']}](open-questions.md#{m.group(2)})" if m.group(2) in QUESTIONS["questions"] else m.group(0), text)
        if new != text:
            PAGE_TEXT[page] = new
            (PAGES / f"{page}.md").write_text(new, encoding="utf-8")


def main() -> int:
    only_check = "--check" in sys.argv
    if not only_check:
        retitle()
    made = {p["page"]: schema_page(p) for p in GROUPS["made"]}
    made |= {"tool-list": tool_page(), "provider-list": provider_page(), "lists": lists_page()}
    PAGE_TEXT.update(made)
    TITLES.update({n: re.search(r"^# (.+)$", t, flags=re.M)[1] for n, t in made.items()})
    made["open-questions"] = PAGE_TEXT["open-questions"] = questions_page()
    for name, text in made.items():
        path = PAGES / f"{name}.md"
        if only_check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                wrong.append(f"{name}.md isn't up to date: run uv run spec/make.py")
        else:
            path.write_text(text, encoding="utf-8")
    check_cut_off()
    check_open()
    check_contracts()
    examples = check_examples()
    check_words()
    commands = check_commands()
    check_gone()
    check_messages()
    links = check_links()
    check_old()
    for line in dict.fromkeys(wrong):
        print(line)
    print(f"{len(PAGE_TEXT)} pages, {len(SCHEMAS)} schemas, {len(TOOLS)} tools, {len(PROVIDERS)} providers, {len(QUESTIONS['questions'])} questions, {examples} examples, {commands} commands, {links} links: " + (f"{len(dict.fromkeys(wrong))} things are wrong" if wrong else "all of it fits together"))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
