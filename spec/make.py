#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6", "jsonschema>=4.23", "referencing>=0.35"]
# ///
"""Writes the two pages of The Design that are made from the schemas and lists, and checks the whole.

    uv run spec/make.py           write them, then check
    uv run spec/make.py --check   check only; the pages have to be up to date

It refuses: a rule without a mark, a mark with a decision that isn't there or was replaced, an example that
doesn't fit its schema, a name or a command that leads nowhere, a flow that couldn't run, and more words than agreed.
It lists every rule that no decision says in so many words (`needs`), and the core's decisions that nothing points to.
With CHURCHKIT_BOARD set to the makers' board, it first brings decisions.yaml up to date.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import sys
from datetime import datetime
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

SPEC = Path(__file__).resolve().parent
PAGES = SPEC.parent / "docs" / "the-design"
MARK = re.compile(r"<!--\s*(.*?)\s*-->", re.S)
MADE = "<!-- Made by spec/make.py from the files in spec/. Change those, and not this page. -->"
wrong: list[str] = []
needs: list[str] = []
pointed: set[str] = set()


class Plain(yaml.SafeLoader):
    """YAML with dates and times left as they were written."""


Plain.yaml_implicit_resolvers = {k: [(t, r) for t, r in v if not t.endswith("timestamp")] for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}


def load(name: str):
    return yaml.load((SPEC / f"{name}.yaml").read_text(encoding="utf-8"), Loader=Plain)


# The decisions --------------------------------------------------------------------------
def from_board(board: Path) -> None:
    """Numbers only: what the decisions say stays on the board."""
    accepted, gone = {}, []
    for folder, sign in ((board / "projects/churchkit/backlog/decisions", "d"), (board / "backlog/decisions", "root-d")):
        for path in sorted(folder.glob("*.md")):
            top = yaml.load(path.read_text(encoding="utf-8").split("\n---", 1)[0], Loader=Plain)
            name = sign + str(top["id"]).removeprefix("decision-")
            if top["status"] == "accepted":
                accepted.setdefault(top["title"].split(":")[0], []).append(name)
            else:
                gone.append(name)
    order = lambda names: sorted(names, key=lambda n: (n.startswith("root"), int(n.split("d")[-1])))
    rows = [f"  {topic}: [{', '.join(order(names))}]" for topic, names in sorted(accepted.items())]
    (SPEC / "decisions.yaml").write_text("# Made by make.py from the makers' board. The numbers of its decisions, by topic.\naccepted:\n" + "\n".join(rows)
                                         + f"\nreplaced: [{', '.join(order(gone))}]\n", encoding="utf-8")


if os.environ.get("CHURCHKIT_BOARD"):
    from_board(Path(os.environ["CHURCHKIT_BOARD"]))
DECISIONS = load("decisions")
ACCEPTED = {n for names in DECISIONS["accepted"].values() for n in names}


def mark(where: str, said: str | None, why: str | None = None) -> None:
    """Holds one mark: `d124`, `d124 d92`, or `d124 needs: a sentence`."""
    said, _, more = (said or "").partition("needs:")
    why = (why or more).strip()
    names = said.split()
    if not names:
        wrong.append(f"{where}: no mark that says which decision it comes from")
    for name in names:
        if name in DECISIONS["replaced"]:
            wrong.append(f"{where}: {name} was replaced")
        elif name not in ACCEPTED:
            wrong.append(f"{where}: there's no decision {name}")
        pointed.add(name)
    if why:
        needs.append(f"{where} ({' '.join(names)}): {why}")


# What there is --------------------------------------------------------------------------
SCHEMAS = {p.name.removesuffix(".schema.json"): json.loads(p.read_text(encoding="utf-8")) for p in sorted((SPEC / "schemas").glob("*.schema.json"))}
REGISTRY = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in SCHEMAS.values()])
FORMATS = FormatChecker(formats=["date"])
COMMANDS, MESSAGES, PERMISSIONS, SKILLS, TOOLS, PROVIDERS, SCHEDULE, FILES, PLAN, HERE = (load(n) for n in (
    "commands", "messages", "permissions", "skills", "tools", "providers", "schedule", "files", "pages", "examples"))
TOOLS, PROVIDERS = TOOLS["tools"], PROVIDERS["providers"]
ORDER = ["flow", "schedule", "church-settings", "configured-provider", "record", "sermon", "transcript", "person", "church",
         "status", "run", "message", "outbox-entry", "log-line", "answer", "contract", "provider"]


@FORMATS.checks("duration")
def _duration(v) -> bool:
    return not isinstance(v, str) or bool(re.fullmatch(r"P(\d+W|\d+D|(\d+D)?T(?=\d)(\d+H)?(\d+M)?(\d+S)?)", v))


@FORMATS.checks("cron")
def _cron(v) -> bool:
    return not isinstance(v, str) or bool(re.fullmatch(r"([\d*/,-]+ ){4}[\d*/,-]+", v))


@FORMATS.checks("date-time")
def _moment(v) -> bool:
    try:
        return not isinstance(v, str) or ("T" in v and datetime.fromisoformat(v).tzinfo is not None)
    except ValueError:
        return False


def fit(schema: str, value, where: str) -> None:
    for e in Draft202012Validator({"$ref": f"{schema}.schema.json"}, registry=REGISTRY, format_checker=FORMATS).iter_errors(value):
        wrong.append(f"{where}: {'.'.join(map(str, e.absolute_path)) or 'as a whole'}: {e.message[:200]}")


def whole(s: dict) -> dict:
    while "$ref" in s:
        file, _, path = s["$ref"].partition("#")
        there = SCHEMAS[file.removesuffix(".schema.json")]
        for part in path.strip("/").split("/"):
            there = there[part] if part else there
        s = {**there, **{k: v for k, v in s.items() if k != "$ref"}}
    return s


# Names in the examples --------------------------------------------------------------------
def field_there(name: str) -> bool:
    kind, *path = name.split(".")
    if kind in HERE["kinds"]:
        return path[0] in HERE["kinds"][kind]
    if kind not in ("sermon", "person", "church"):
        return False
    held = {"properties": {**SCHEMAS["record"]["properties"], **SCHEMAS[kind]["properties"], **(SCHEMAS["church-settings"]["properties"] if kind == "church" else {})}}
    for part in path:
        held = whole(held)
        held = held.get("properties", {}).get(part) or (held.get("additionalProperties") if isinstance(held.get("additionalProperties"), dict) else None)
        if held is None:
            return False
    return True


def names(value, where: str) -> None:
    """Every role, person, tool and field that an example names leads somewhere."""
    if isinstance(value, dict):
        for k, v in value.items():
            names(k, where), names(v, where)
    elif isinstance(value, list):
        for v in value:
            names(v, where)
    elif isinstance(value, str) and re.fullmatch(r"[a-z][a-z-]*(\.[a-z0-9_-]+)+", value):
        kind, _, rest = value.partition(".")
        if kind in ("person", "role") and rest in HERE["people"] + HERE["roles"]:
            return
        if kind in HERE["providers"]:
            if rest not in PROVIDERS[HERE["providers"][kind]]["tools"]:
                wrong.append(f"{where}: {HERE['providers'][kind]} has no tool '{rest}'")
        elif kind != "step" and not field_there(value):
            wrong.append(f"{where}: '{value}' leads nowhere")


def flow_runs(flow: dict, where: str) -> None:
    """Every name leads to a step or to the flow's own kind of record, and no two steps always make the same field."""
    steps, made = {s["name"]: s for s in flow["steps"]}, {}
    if len(steps) != len(flow["steps"]):
        wrong.append(f"{where}: two steps have the same name")
    contract = lambda s: TOOLS.get(s["tool"].partition(".")[2], {})
    for s in flow["steps"]:
        for f in contract(s).get("gives", []):
            if f in made:
                wrong.append(f"{where}: the steps {made[f]} and {s['name']} both always make {f}")
            made[f] = s["name"]
    for s in flow["steps"]:
        for n in (*contract(s).get("needs", []), *s.get("requires", [])):
            if n.startswith("step."):
                if n[5:] not in steps:
                    wrong.append(f"{where}: {s['name']} waits for {n}, which isn't in the flow")
            elif n.partition(".")[0] not in {flow["works_on"], *(contract(x).get("begins") for x in flow["steps"])}:
                wrong.append(f"{where}: {s['name']} needs {n}, and the flow works on {flow['works_on']}")
        known = {**contract(s).get("settings", {}), "instructions": 1}
        for k in s.get("settings", {}):
            if k not in known:
                wrong.append(f"{where}: {s['tool']} has no setting '{k}'")


# Commands -------------------------------------------------------------------------------
KNOWN = {}
for group in COMMANDS["groups"]:
    for c in group["commands"]:
        said = c["use"]
        head = re.match(r"[a-z]+( [a-z][a-z-]*)?", said)[0]
        KNOWN[head] = {"flags": set(re.findall(r"--[a-z-]+", said)), "must": set(re.findall(r"--[a-z-]+", re.sub(r"\[[^\[\]]*\]", "", said))),
                       "id": bool(re.match(re.escape(head) + r" [A-Z]", said)), "maybe": bool(re.match(re.escape(head) + r" \[[A-Z]", said))}
EVERYWHERE = {c["flag"].split()[0] for c in COMMANDS["everywhere"]}


def command(said: str, where: str) -> None:
    try:
        words = shlex.split(said)
    except ValueError:
        return wrong.append(f"{where}: `{said}` can't be read")
    head = next((h for h in (" ".join(words[1:3]), " ".join(words[1:2])) if h in KNOWN), None)
    if not head:
        return wrong.append(f"{where}: there's no command `{said}`")
    k, rest = KNOWN[head], words[1 + len(head.split()):]
    flags = {w for w in rest if w.startswith("--")}
    inline = [w for n, w in enumerate(rest) if not w.startswith("--") and (n == 0 or not rest[n - 1].startswith("--"))]
    if flags - k["flags"] - EVERYWHERE:
        wrong.append(f"{where}: `{head}` doesn't take {', '.join(sorted(flags - k['flags'] - EVERYWHERE))}")
    if rest and k["must"] - flags:
        wrong.append(f"{where}: `{said}` lacks {', '.join(sorted(k['must'] - flags))}")
    if len(inline) > 1 or inline and not (k["id"] or k["maybe"]) or rest and k["id"] and not inline:
        wrong.append(f"{where}: `{said}` has the wrong number of ids")


# The pages that are written by hand -----------------------------------------------------------
FENCE = re.compile(r"^```.*?^```\n?", re.S | re.M)


def page_rules(path: Path) -> int:
    """Holds every paragraph, list item and table row to its mark, and every example to its schema. Returns the words."""
    text = path.read_text(encoding="utf-8")
    for m in re.finditer(r"<!-- fits: ([a-z-]+) -->\n+```([a-z]*)\n(.*?)^```", text, re.S | re.M):
        value, where = yaml.load(m[3], Loader=Plain), f"{path.name}: the example for {m[1]}"
        fit(m[1], value, where)
        names(value, where)
        if m[1] == "flow":
            flow_runs(value, where)
    for m in FENCE.finditer(text):
        if not re.search(r"<!-- (fits|example): ?[^>]*-->\s*$", text[:m.start()]):
            wrong.append(f"{path.name}: a block of code says neither which schema it fits nor that it's an example: {m[0][:50]!r}")
    for said in re.findall(r"`(churchkit [^`\n]+)`", FENCE.sub("", text)) + re.findall(r"^\s*(churchkit .+)$", "\n".join(FENCE.findall(text)), re.M):
        command(said, path.name)
    bare = re.sub(r"<!-- (fits|example): ?[^>]*-->\n", "", FENCE.sub("\n", text))
    blocks, now = [], []
    for line in [*bare.splitlines(), ""]:
        starts = re.match(r"\s*([-*]|\d+\.) |\|", line)
        if now and (not line.strip() or starts):
            blocks.append("\n".join(now))
            now = []
        if line.strip():
            now.append(line)
    table = [n for n, b in enumerate(blocks) if re.fullmatch(r"\|[\s:|-]+\|", b)]
    for n, block in enumerate(blocks):
        if block.startswith("#") or n in table or n + 1 in table or not MARK.sub("", block).strip():
            continue
        said = [m for m in MARK.findall(block)]
        where = f"{path.name}: {' '.join(MARK.sub('', block).split())[:60]!r}"
        if said == ["example"]:
            continue
        if not said:
            wrong.append(f"{where}: no mark")
        for one in said:
            mark(where, one)
    return len(MARK.sub("", text).split())


# The two pages that are made -----------------------------------------------------------------
cell = lambda text: re.sub(r"\s+", " ", str(text)).replace("|", "\\|")
slug = lambda text: re.sub(r"[^a-z0-9-]", "", text.lower().replace(" ", "-"))


def writes(s: dict) -> str:
    """What can be written in a field, in words."""
    file = s.get("$ref", "")
    if file.endswith(".schema.json"):
        return f"[{SCHEMAS[file.removesuffix('.schema.json')]['title']}](#{slug(SCHEMAS[file.removesuffix('.schema.json')]['title'])})"
    if "#/$defs/" in file:
        return whole({"$ref": file})["description"]
    if "anyOf" in s:
        return " or ".join(writes(o)[0].lower() + writes(o)[1:] if n else writes(o) for n, o in enumerate(s["anyOf"]))
    if "enum" in s:
        return "One of " + ", ".join(f"`{v}`" for v in s["enum"])
    kind = s.get("type")
    if kind == "array":
        return "A list" + ("" if s["items"].get("properties") else f". Each one: {writes(s['items'])[0].lower()}{writes(s['items'])[1:]}")
    if kind == "object" and isinstance(s.get("additionalProperties"), dict) and "propertyNames" in s:
        key, value = writes(s["propertyNames"]), s["additionalProperties"]
        return f"A table. On the left: {key[0].lower()}{key[1:]}" + ("" if value.get("properties") or not value else f". On the right: {writes(value)[0].lower()}{writes(value)[1:]}")
    return {"boolean": "`true` or `false`", "integer": "A whole number", "number": "A number", "object": "A table", "string": "Text"}.get(kind, "Anything")


def rows(props: dict, must, where: str, above: str = "") -> list[str]:
    out = []
    for name, s in props.items():
        here = above + name
        mark(f"{where}: `{here}`", s.get("x-from"), s.get("x-needs"))
        if "description" not in s:
            wrong.append(f"{where}: `{here}` doesn't say what it's for")
        default = f" Without it: `{json.dumps(s['default']).strip(chr(34))}`." if "default" in s else ""
        out.append(f"| `{here}`{' *' if name in must else ''} | {cell(s.get('description', ''))} | {cell(writes(s))}.{default} |")
        inner = s.get("items", s) if s.get("type") == "array" else s
        while "properties" not in inner and isinstance(inner.get("additionalProperties"), dict):
            inner = inner["additionalProperties"]
        if "properties" in inner:
            out += rows(inner["properties"], inner.get("required", []), where, here + ".")
    return out


def fields_page() -> str:
    out = [MADE, "", "# Every field", "", "Every kind of file that ChurchKit reads or writes, with every field. One with a star always has to be there. The schemas themselves are in `spec/schemas/`."]
    if set(ORDER) != set(SCHEMAS) - {"common"}:
        wrong.append(f"spec/make.py: ORDER and spec/schemas/ don't hold the same schemas: {set(ORDER) ^ (set(SCHEMAS) - {'common'})}")
    for name in ORDER:
        s = SCHEMAS[name]
        mark(s["title"], s.get("x-from"))
        for example in s["examples"]:
            fit(name, example, f"{s['title']}, its example")
            names(example, f"{s['title']}, its example")
        shown = "\n```\n\n```json\n".join(json.dumps(e, indent=2, ensure_ascii=False) for e in s["examples"]) if s["x-format"] == "json" else yaml.safe_dump(s["examples"][0], sort_keys=False, allow_unicode=True, width=100).rstrip()
        base = " It also has what [every record](#any-record) has." if "allOf" in s else ""
        where = s["x-kept"] if s["x-kept"].startswith("printed") else ", or ".join(f"`{k}`" for k in s["x-kept"].split(", or "))
        out += ["", f"## {s['title']}", "", f"{s['description']}{base}", "", f"**Where it is:** {where}", "", f"```{s['x-format']}", shown, "```", "",
                "| Field | What it's for | What can be there |", "| --- | --- | --- |", *rows(s["properties"], s.get("required", []), s["title"])]
    return "\n".join(out) + "\n"


def lists_page() -> str:
    code = lambda names: ", ".join(f"`{n}`" for n in names)
    out = [MADE, "", "# Lists", "", "Everything that has a name: commands, messages, permissions, tools, providers, skills and files.", "", "## Commands", "",
           "A command is a thing and what to do with it, like `churchkit flow start`. At most one id stands inline, and everything else has a full name.", "", "Every command also takes:", ""]
    for c in COMMANDS["everywhere"]:
        mark(f"commands: {c['flag']}", c.get("from"), c.get("needs"))
        out.append(f"- `{c['flag']}`: {c['does']}.")
    for g in COMMANDS["groups"]:
        out += ["", f"### {g['title']}", "", "| Command | What it does | Permission |", "| --- | --- | --- |"]
        for c in g["commands"]:
            mark(f"commands: {c['use']}", c.get("from"), c.get("needs"))
            out.append(f"| `{cell(c['use'])}` | {cell(c['does'])}. | {c.get('permission', '')} |")
    out += ["", "## Messages", "", "The agent can put these in its own words. Everything to approve has to be in them, and what a person said stays exact."]
    kinds = SCHEMAS["message"]["properties"]["kind"]["enum"]
    if sorted(kinds) != sorted(m["name"] for m in MESSAGES["messages"]):
        wrong.append("messages.yaml and the field `kind` of a message don't have the same names")
    for m in MESSAGES["messages"]:
        mark(f"messages: {m['name']}", m.get("from"), m.get("needs"))
        out += ["", f"### {m['name']}", "", f"**When:** {m['when']}. **To:** {m['to']}.", "", "```text", m["words"].rstrip(), "```"]
    out += ["", "## Permissions", "", "An admin has all of them. What's given to nobody else is the admins' alone.", "", "| Permission | What it allows |", "| --- | --- |"]
    if sorted(p["name"] for p in PERMISSIONS["permissions"]) != sorted(SCHEMAS["common"]["$defs"]["permission"]["enum"]):
        wrong.append("permissions.yaml and the schema don't have the same names")
    for p in PERMISSIONS["permissions"]:
        mark(f"permissions: {p['name']}", p.get("from"), p.get("needs"))
        out.append(f"| `{p['name']}` | {p['allows']}. |")
    out += ["", "## Tools", "", "Every tool in which the agent has a part also takes `instructions`: words of the church's own that are added to its task.", "", "| Tool | What it does | Needs | Makes | Settings |", "| --- | --- | --- | --- | --- |"]
    for name, t in TOOLS.items():
        mark(f"tools: {name}", t.get("from"), t.get("needs_why"))
        fit("contract", {k: v for k, v in t.items() if k != "from"}, f"tools: {name}")
        for f in [f for k in ("needs", "uses", "gives", "may_give", "remade_with") for f in t.get(k, [])]:
            if not field_there(f):
                wrong.append(f"tools: {name} names '{f}', which leads nowhere")
        made = code(t.get("gives", [])) + (f"{', and ' if t.get('gives') else ''}if it can {code(t['may_give'])}" if "may_give" in t else "")
        about = t["about"] + (f" If its day has passed: `{t.get('late', 'send')}`. If it's there already: `{t.get('there_already', 'leave')}`." if t.get("sends") else "")
        out.append(f"| `{name}` | {cell(about)} | {code(t.get('needs', []))} | {made} | {' '.join(f'`{k}`: {v['description']}' for k, v in t.get('settings', {}).items())} |")
    out += ["", "## Providers", "", "| Provider | Its tools | What it costs and takes |", "| --- | --- | --- |"]
    for name, p in PROVIDERS.items():
        mark(f"providers: {name}", p.get("from"), p.get("needs"))
        fit("provider", {k: v for k, v in p.items() if k != "from"}, f"providers: {name}")
        if missing := set(p["tools"]) - set(TOOLS):
            wrong.append(f"providers: {name} offers {missing}, which has no contract")
        out.append(f"| `{name}` | {code(p['tools'])} | {p['costs']}{' It can read replies.' if p.get('reads_replies') else ''} |")
    out += ["", "## Skills", "", "There's one for each kind of command. None says anything that a flow decides.", "", "| Skill | When | The commands it teaches |", "| --- | --- | --- |"]
    for s in SKILLS["skills"]:
        mark(f"skills: {s['name']}", s.get("from"), s.get("needs"))
        for c in s["commands"]:
            if c not in KNOWN:
                wrong.append(f"skills: {s['name']} teaches '{c}', which isn't a command")
        out.append(f"| `{s['name']}` | {s['when']} | {code(s['commands'])} |")
    if untaught := set(KNOWN) - {c for s in SKILLS["skills"] for c in s["commands"]}:
        wrong.append(f"skills: none teaches {', '.join(sorted(untaught))}")
    out += ["", "## What every agent has on its schedule", "", "| Task | What the agent is told | What it's for |", "| --- | --- | --- |"]
    for t in SCHEDULE["upkeep"]:
        mark(f"schedule: {t['name']}", t.get("from"), t.get("needs"))
        for said in re.findall(r"churchkit [a-z]+ [a-z]+", t["prompt"]):
            command(said, f"schedule: {t['name']}")
        out.append(f"| `{t['name']}` | {t['prompt']} | {t['does']} |")
    out += ["", "## Files", "", "| Where | What's there | In the church's repository |", "| --- | --- | --- |"]
    for f in FILES["files"]:
        mark(f"files: {f['path']}", f.get("from"), f.get("needs"))
        out.append(f"| `{f['path']}` | {f['what']}. | {'yes' if f['saved'] else 'no'} |")
    return "\n".join(out) + "\n"


def main() -> int:
    made = {"fields": fields_page(), "lists": lists_page()}
    for name, text in made.items():
        path = PAGES / f"{name}.md"
        if "--check" not in sys.argv:
            path.write_text(text, encoding="utf-8")
        elif not path.exists() or path.read_text(encoding="utf-8") != text:
            wrong.append(f"{path.name} isn't up to date. Run spec/make.py")
    plan = {p["page"]: p for part in ("core", "in_development") for p in PLAN[part]}
    there = {p.stem for p in PAGES.glob("*.md")} - set(made)
    for name in sorted(there - set(plan)):
        wrong.append(f"{name}.md isn't in spec/pages.yaml")
    words = {p: page_rules(PAGES / f"{p}.md") for p in plan if p in there}
    core = sum(n for p, n in words.items() if p in {x["page"] for x in PLAN["core"]})
    if core > PLAN["most_words"]:
        wrong.append(f"the core's pages have {core} words, and {PLAN['most_words']} is the most")
    if topics := {t for p in plan.values() for t in p["topics"]} - set(DECISIONS["accepted"]):
        wrong.append(f"pages.yaml names topics that aren't there: {topics}")
    if "-q" not in sys.argv:
        print(f"{len(needs)} rules that no decision says in so many words:")
        print("\n".join(f"  {n}" for n in needs))
        print("Decisions of the core that nothing points to yet:")
        for topic in dict.fromkeys(t for p in PLAN["core"] for t in p["topics"]):
            if left := [d for d in DECISIONS["accepted"][topic] if d not in pointed]:
                print(f"  {topic}: {' '.join(left)}")
        print(f"Still to be written: {', '.join(p for p in plan if p not in there)}")
        count = lambda s: sum(1 + count(v) for v in s.get("properties", {}).values()) + sum(count(s[k]) for k in ("items", "additionalProperties") if isinstance(s.get(k), dict))
        print(f"{len(SCHEMAS) - 1} schemas, {sum(count(s) for s in SCHEMAS.values())} fields, {len(KNOWN)} commands, {len(MESSAGES['messages'])} messages, {len(PERMISSIONS['permissions'])} permissions, "
              f"{len(SKILLS['skills'])} skills, {len(TOOLS)} tools, {core} words in the core's pages")
    for line in wrong:
        print("WRONG:", line)
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
