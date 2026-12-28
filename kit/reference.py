"""Write the reference guides that are read straight off the kit: `docs/tasks.md` (the
pieces of sermon data and the task contracts), `docs/tools.md` (every tool),
`docs/providers.md` (the providers, by what they give) with a page for each provider in
`docs/providers/`, `docs/settings.md` beside the website's tool (every setting it takes), and
a `skill.yaml` beside each skill's `SKILL.md`, for the agents that read that.

    uv run kit reference            write the pages
    uv run kit reference --check    say whether they are up to date, and change nothing

They are written from `contracts/`, each tool's `tool.toml`, each provider's
`provider.toml` and `guide.md`, so they cannot drift
from what the kit does. A test fails when they are stale. Of what a church made for
itself in `custom/`, only a provider with a `guide.md` gets a page, written as `README.md`
in its folder; the rest is shown by `uv run kit tools`, `uv run kit tasks` and
`uv run kit pieces`.
"""

from __future__ import annotations

import json

from . import KIT, contracts, tools

KEPT = {
    "record": "In the sermon's record.",
    "file": "In a file of its own in `data/`, which the record points to.",
    "work": "On the working machine only, in `work/<sermon>/`. Never in the repository.",
    "progress": "In the work's file, `data/progress/`, while the work goes on.",
}
SCOPE = {"church": "the church as a whole, on no record", 
    "sermon": "one sermon at a time",
    "start": "it begins sermons: each thing it finds gets a record",
    "collection": "every sermon it is run for, at once",
}
KIND = {
    "program": ("Tools that are code", "They run with no agent and no person: `uv run kit go` runs them."),
    "agent": ("Tools the agent does", "The kit writes the job (what to do, with what, and what to hand back), the agent does it and "
                                      "writes its answer, and the kit checks the answer against the task's contract before anything is saved."),
    "person": ("Tools a person does", "Something only a person can hand over."),
    "provider": ("Tools that work through a provider", "What they do is the same for every church; how they get in to the outside "
                 "system is the provider's, by the way in the church chose. Where that way is a program, code runs the step. "
                 "Where it is instructions, the agent does it. [Providers](providers.md) lists them."),
}


def _names(pieces, link: bool = True) -> str:
    known = contracts.pieces()
    return ", ".join(f"[{known[p].title.lower()}](#{p})" if link else known[p].title.lower() for p in pieces) or "nothing"


def _cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _kept_about(piece: str) -> str:
    return " and ".join(f"a{'n' if t.title[0] in 'AEIOU' else ''} {t.title.lower()}" for t in contracts.types().values()
                        if piece in t.pieces and not contracts.is_custom(t.name))


def _where(piece: contracts.Piece) -> str:
    """A piece of a type that is kept on one machine is kept there too, whatever it is."""
    of = [t for t in contracts.types().values() if piece.name in t.pieces and not contracts.is_custom(t.name)]
    if of and all(contracts.kept(t.name) == "machine" for t in of):
        return f"On this machine only, in `work/{of[0].name}/`. Never in the repository."
    return KEPT[piece.kept]


def _shows(task: contracts.Task) -> str:
    parts = {"recording.fingerprint": "[recording](#recording) (another one, not the same one levelled or cut)"}
    return ", ".join(parts.get(p) or _names([p]) for p in task.shows)


def tasks_page() -> str:
    pieces = {n: p for n, p in contracts.pieces().items() if not contracts.is_custom(n)}
    tasks = {n: t for n, t in contracts.tasks().items() if not contracts.is_custom(n)}
    out = [
        "<!-- Written by `uv run kit reference` from contracts/. Do not edit this page: change the contracts and run that again. -->",
        "",
        "# Pieces and tasks",
        "",
        "Everything the kit knows about a sermon is a **piece**: its title, its transcript, its picture, where it is posted. "
        "So is everything it knows about an order of service. Each piece has one fixed shape. A **task** is one job done on one of them, "
        "and its **contract** says which pieces it needs before it can run, which it uses when they are there, and which it hands back. A **tool** does a task "
        "([the tools](tools.md)), and a **flow** puts tools in order ([flows](flows.md)).",
        "",
        "Three rules hold for every task:",
        "",
        "- **It never guesses.** A piece it cannot find comes back empty, and the sermon waits for another tool or a person.",
        "- **What it hands back is checked** against the piece's shape before it is saved. An answer that does not fit is refused, with the reason.",
        "- **A person's word stands.** A piece a person gave is not replaced by a tool's, unless changing that piece is the task's whole purpose (a levelled recording).",
        "",
        "This page is written from the files in `contracts/`. `uv run kit pieces` and `uv run kit tasks` print the same lists, "
        "with any pieces and tasks the church has made for itself: [make your own](custom.md).",
        "",
        "## The pieces",
        "",
        "A sermon and an order of service are two [types of data](data-types.md). Each has its own pieces, and some belong to both.",
        "",
        "| Piece | Its name | Kept about | What it is | Where it is kept |",
        "| --- | --- | --- | --- | --- |",
    ]
    for piece in pieces.values():
        out.append(f"| <a id=\"{piece.name}\"></a>{_cell(piece.title)} | `{piece.name}` | {_kept_about(piece.name)} | {_cell(piece.about)} | {_cell(_where(piece))} |")
    out += [
        "",
        "The exact shape of each piece is in `contracts/pieces/<name>.json`, and [the data format](data-format.md) shows a whole record.",
        "",
        "## The tasks",
    ]
    for task in tasks.values():
        doers = ", ".join(f"[{t.name}](tools.md#{t.name})" for t in tools.for_task(task.name) if not t.custom) or "none yet"
        out += ["", f"### {task.title}", "", f"`{task.name}`. {task.about}", "", f"- **Works on:** {SCOPE.get(task.scope) or "one " + contracts.types()[task.scope].title.lower() + " at a time"}."]
        if task.needs:
            out.append(f"- **Needs:** {_names(task.needs)}.")
        if task.uses:
            out.append(f"- **Uses when the sermon has them:** {_names(task.uses)}.")
        if task.gives:
            out.append(f"- **Gives:** {_names(task.gives)}.")
        if task.may_give:
            out.append(f"- **Gives when it is there to be found:** {_names(task.may_give)}.")
        if task.changes:
            out.append(f"- **Changes:** {_names(task.changes)}.")
        if task.follows:
            out.append(f"- **The kit writes down with it:** {_names(task.follows)}.")
        if task.single and task.shows:
            out.append(f"- **When these change,** the kit says the post is out of date, and does not post again: {_shows(task)}." if "posts" in task.can_give
                       else f"- **Done again when these change:** {_shows(task)}.")
        out.append(f"- **Tools that do it:** {doers}.")
    return "\n".join(out) + "\n"


def _tool_section(tool: tools.Tool) -> list[str]:
    task = tool.contract
    out = ["", f"### {tool.title}", "", f"`{tool.name}`. {tool.about}", ""]
    out.append(f"- **Task:** [{task.title}](tasks.md#{task.title.lower().replace(' ', '-')})." if task else f"- **Task:** {tool.task}.")
    for label, value in (("Works best for", tool.best), ("Cost", tool.cost)):
        if value:
            out.append(f"- **{label}:** {value}")
    if tool.takes:
        begins = tool.contract is not None and tool.contract.scope == "start"
        how = ("Given when a sermon is begun (`uv run kit start FLOW --name value`):" if begins
               else "Given when it is run:")
        out += ["", how, ""]
        for key, spec in tool.takes.items():
            out.append(f"- `--{key}`{' (required)' if spec.get('required') else ''}: {spec['about']}")
    if tool.settings:
        out += ["", f"Settings (the church's go in `config/{tool.name}.toml`):", "", "| Setting | What it is | Default |", "| --- | --- | --- |"]
        for key, spec in tool.settings.items():
            default = spec.get("default")
            shown = "none: the church gives it" if spec.get("required") and default in (None, "", [], {}) else f"`{json.dumps(default, ensure_ascii=False)}`"
            if len(shown) > 80:
                shown = "see `uv run kit tool " + tool.name + "`"
            out.append(f"| `{key}` | {_cell(spec['about'])} | {_cell(shown)} |")
    if tool.setup:
        out += ["", "Set-up:", ""]
        for item in tool.setup:
            out.append(f"- {item['what']}. {item.get('how', '')}".rstrip())
    return out


def tools_page() -> str:
    every = [t for t in tools.every().values() if not t.problems and not t.custom]
    out = [
        "<!-- Written by `uv run kit reference` from each tool's tool.toml. Do not edit this page: change the tool and run that again. -->",
        "",
        "# The tools",
        "",
        "A tool does one [task](tasks.md). Every tool has a name of its own, and a flow's step names the exact tool that does it. "
        "Each tool says what it does, where it works best, what it costs, the settings it has, "
        "and the set-up it needs before it can run. `uv run kit tools` lists them with whether each is set up here, and "
        "`uv run kit tool NAME` shows one with the settings in force.",
        "",
        "A tool's settings have defaults. A church changes one by writing it in `config/<tool>.toml`, and a flow's step can change "
        "it again for that step alone with `with = { ... }`. Files a tool needs from the church (a logo, a font, a design) go in "
        "`resources/<tool>/`. [Settings](settings.md) explains all three.",
        "",
        "Most tools change a sermon's data. One called `make-...` reads it and makes something, such as the website, and `send` takes "
        "what was made to where it is needed: `uv run kit make website` and `uv run kit send website` do the same by hand.",
        "",
        "A church can make tools of its own in `custom/tools/`, called with `custom-` in front of their names: "
        "[make your own](custom.md).",
        "",
        "| Tool | Does | Who does it |",
        "| --- | --- | --- |",
    ]
    who = {"program": "code", "agent": "the agent", "person": "a person", "provider": "code or the agent, by the provider's way in"}
    for tool in every:
        out.append(f"| [{tool.name}](#{tool.name}) | {_cell(tool.title)} | {who[tool.kind]} |")
    for kind, (heading, words) in KIND.items():
        mine = [t for t in every if t.kind == kind]
        if not mine:
            continue
        out += ["", f"## {heading}", "", words]
        for tool in mine:
            section = _tool_section(tool)
            section[1] = f"### <a id=\"{tool.name}\"></a>{tool.title}"
            out += section
    return "\n".join(out) + "\n"


def _default(spec: dict, name: str) -> str:
    default = spec.get("default")
    if spec.get("required") and default in (None, "", [], {}):
        return "none: the church gives it"
    shown = f"`{json.dumps(default, ensure_ascii=False)}`"
    return shown if len(shown) <= 80 else f"see `uv run kit tool {name}`"


def website_page(product: tools.Tool) -> str:
    pieces = contracts.pieces()
    out = [
        "<!-- Written by `uv run kit reference` from this tool's tool.toml. Do not edit this page: change tool.toml and run that again. -->",
        "",
        "# Every setting",
        "",
        f"The settings of `{product.name}`. Each has a default. A church changes one by writing it in "
        f"`config/{product.name}.toml` at the top of its copy of ChurchKit. `uv run kit tool {product.name}` shows the settings "
        "in force, and `uv run kit check` refuses a setting that is misspelt or has the wrong kind of value.",
        "",
        "| Setting | What it is | Default |",
        "| --- | --- | --- |",
    ]
    for key, spec in product.settings.items():
        out.append(f"| `{key}` | {_cell(spec['about'])} | {_cell(_default(spec, product.name))} |")
    if product.setup:
        out += ["", "## Set-up", ""]
        for item in product.setup:
            out.append(f"- {item['what']}. {item.get('how', '')}".rstrip())
    out += [
        "",
        "## The sermon data it reads",
        "",
        "It reads these pieces of each sermon's data, and changes none of them.",
        "",
        "| Piece | Its name | What it is |",
        "| --- | --- | --- |",
    ]
    for name in product.reads:
        out.append(f"| {_cell(pieces[name].title)} | `{name}` | {_cell(pieces[name].about)} |")
    return "\n".join(out) + "\n"


# The order services are shown in, the one a church meets them in. Any other is shown after, by its title.
SERVICE_ORDER = ["posting", "importing", "storage", "repository", "delivery", "building", "notify", "answering"]


def _by_service(every: list) -> list:
    """[(service, title, about, [providers])] in the order a church meets them."""
    by_service: dict[str, list] = {}
    for provider in every:
        for service in provider.services:
            by_service.setdefault(service, []).append(provider)
    for service, givers in by_service.items():  # the one the kit uses unless the church chooses comes first
        givers.sort(key=lambda p: service not in p.default_for)

    def order(item):
        service, givers = item
        title = (givers[0].services[service]["title"] or service).lower()
        return (SERVICE_ORDER.index(service) if service in SERVICE_ORDER else len(SERVICE_ORDER), title)
    return [(service, givers[0].services[service]["title"] or service, givers[0].services[service]["about"], givers)
            for service, givers in sorted(by_service.items(), key=order)]


def _lower(title: str) -> str:
    """A title inside a sentence: "The church's agent" becomes "the church's agent"."""
    return "the" + title[3:] if title.startswith("The ") else title


def page_path(provider):
    """Where a provider's own page is written: docs/providers/<name>.md for the kit's, and
    custom/providers/<name>/README.md for a church's own, which GitHub shows with its folder."""
    return provider.folder / "README.md" if provider.custom else KIT / "docs" / "providers" / f"{provider.name}.md"


def provider_page(provider) -> str:
    """One provider's page: its hand-written guide.md, then what its provider.toml says."""
    guide = provider.folder / "guide.md"
    written = guide.read_text(encoding="utf-8").replace("\r\n", "\n").strip() if guide.exists() else ""
    out = [f"# {provider.title}", ""]
    if written:
        out += [written, ""]
    else:
        out += [f"{provider.about}", ""]
    out += ["## Reference", "",
            f"This part is written from `{provider.where}/provider.toml` by `uv run kit reference`. "
            f"`uv run kit provider {provider.name}` prints the same, with the way in this church chose and what is still to set up.",
            "", f"The provider is `{provider.name}`. {provider.about}", "", "### What it gives", ""]
    for service, spec in provider.services.items():
        default = (f" **The kit uses {_lower(provider.title)} for this unless the church chooses another provider; "
                   "nothing has to be set up for it.**" if service in provider.default_for else "")
        out.append(f"**{spec['title'] or service}** (`{service}`). {spec['about']}{default}")
        out.append("")
        for action, what in spec["actions"].items():
            back = f" Hands back: {what['hands_back']}" if what.get("hands_back") else ""
            out.append(f"- **`{service}.{action}`:** {what['about']}{back}")
        out.append("")
    out += ["### Ways in", "", "In the order they are preferred. The church chooses one, as `way` in "
            f"`config/{provider.name}.toml`, and may list others it has set up and checked as `fallback`.", ""]
    for way in provider.ways:
        kind = "a program" if way.kind == "program" else f"instructions for the agent, in `{provider.where}/{way.name}.md`"
        if way.services and len(way.services) < len(provider.services):
            kind += "; for " + ", ".join(provider.services[s]["title"].lower() or s for s in way.services) + " only"
        out.append(f"- **`{way.name}`** ({kind}). {way.about}" + (f" *Needs:* {way.needs}" if way.needs else ""))
        for item in way.setup:
            out.append(f"  - Set-up: {item['what'].rstrip('.')}. {item.get('how', '')}".rstrip())
    if provider.settings:
        out += ["", "### Settings", "", f"In `config/{provider.name}.toml`, beside `way` and `fallback`:", "",
                "| Setting | What it is | Unless the church says otherwise |", "| --- | --- | --- |"]
        for key, spec in provider.settings.items():
            out.append(f"| `{key}` | {_cell(spec['about'])} | `{json.dumps(spec.get('default'), ensure_ascii=False)}` |")
    return "\n".join(out) + "\n"


def providers_page() -> str:
    from . import providers

    every = [p for p in providers.every().values() if not p.custom]
    out = [
        "# The providers",
        "",
        "A provider is one outside system the church's work reaches: where its files are kept, where its sermons are posted, "
        "how its people are told things. It says what the system can be asked to do, and every way of getting in to it. "
        "[Providers and ways in](providers-and-ways-in.md) explains how they work and how a church chooses a way in.",
        "",
        "Each provider has a page of its own: what it is for, which way in to choose, what to have ready, what to ask the "
        "agent to do and what only a person can do, and then its ways in and settings. `uv run kit providers` prints the "
        "list with the way in this church chose, and `uv run kit provider NAME` everything about one.",
        "",
        "## By what they give",
        "",
        "Each provider offers one or more **services**, and a service is the same thing whichever provider gives it: "
        "a tool asks for the service, and the church's settings say which provider that is.",
    ]
    for service, title, about, givers in _by_service(every):
        actions = sorted({a for p in givers for a in p.services[service]["actions"]})
        first = next((p for p in givers if service in p.default_for), None)
        unless = (f" The kit uses [{_lower(first.title)}](providers/{first.name}.md) unless the church chooses another; "
                  "nothing has to be set up for it."
                  if first else "")
        out += ["", f"### {title}", "",
                f"`{service}`. {about} Its actions: {', '.join(f'`{a}`' for a in actions)}.{unless}", "",
                "| Provider | What it is | Its actions here |", "| --- | --- | --- |"]
        for provider in givers:
            mine = ", ".join(f"`{service}.{a}`" for a in provider.services[service]["actions"])
            mark = " (the default)" if provider is first else ""
            out.append(f"| [{_cell(provider.title)}](providers/{provider.name}.md){mark} | {_cell(provider.about)} | {mine} |")
    out += ["", "## A provider of the church's own", "",
            "A church can make providers of its own in `custom/providers/`, called with `custom-` in front of their names "
            "([Make your own](custom.md#a-provider)). One with a `guide.md` beside its `provider.toml` gets a page the same way, "
            "written by `uv run kit reference` as `README.md` in its own folder, where GitHub shows it."]
    return "\n".join(out) + "\n"


def skill_about(page) -> dict[str, str]:
    """The name and the description at the top of a SKILL.md. Each stands on a line of its own; a
    description may be in double quotes."""
    top = page.read_text(encoding="utf-8").split("---\n")[1]
    said = dict(line.split(": ", 1) for line in top.splitlines() if ": " in line)
    return {key: json.loads(value) if value.startswith('"') else value.strip() for key, value in said.items()}


def skill_yaml(page) -> str:
    """The same for Muse, which shows a skill's description only where a skill.yaml has it. Its
    names have an underscore where a folder's has a hyphen."""
    about = skill_about(page)
    name = about["name"]
    lines = {"name": name.replace("-", "_"), "title": name.replace("-", " ").title(), "description": about["description"], "category": "Communication"}
    return ("# Written by `uv run kit reference` from SKILL.md. Change that, and run it again.\n"
            + "".join(f"{key}: {json.dumps(value, ensure_ascii=False)}\n" for key, value in lines.items()) + "include_in_prompt: true\n")


def pages(kit: bool = True) -> dict:
    """Every page the kit writes. With `kit` false, only the pages of the church's own
    providers, which `uv run kit check` looks at."""
    from . import providers

    found = {}
    if kit:
        found = {KIT / "docs" / "tasks.md": tasks_page(), KIT / "docs" / "tools.md": tools_page(),
                 KIT / "docs" / "providers.md": providers_page()}
    for provider in providers.every().values():
        if provider.problems or (provider.custom and not (provider.folder / "guide.md").exists()):
            continue
        if kit or provider.custom:
            found[page_path(provider)] = provider_page(provider)
    if kit:  # the website has guides of its own, and its settings are in them
        website = tools.get("make-website")
        found[website.folder / "docs" / "settings.md"] = website_page(website)
        for page in sorted((KIT / ".agents" / "skills").glob("*/SKILL.md")):
            found[page.parent / "skill.yaml"] = skill_yaml(page)
    return found


def stale(kit: bool = True) -> list:
    return [path for path, text in pages(kit).items()
            if not path.exists() or path.read_text(encoding="utf-8").replace("\r\n", "\n") != text]


def _shown(path) -> str:
    from . import ROOT

    for base in (KIT, ROOT):
        if path.is_relative_to(base):
            return path.relative_to(base).as_posix()
    return str(path)


def main(check: bool = False) -> int:
    old = stale()
    if check:
        for path in old:
            print(f"{_shown(path)} is out of date. Run `uv run kit reference`.")
        return 1 if old else 0
    for path in old:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(pages()[path], encoding="utf-8", newline="\n")
        print(f"wrote {_shown(path)}")
    if not old:
        print("The reference pages already match the kit.")
    return 0
