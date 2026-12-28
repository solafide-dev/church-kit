"""Tools: the things that fulfil tasks.

A tool is a folder in tools/ with a tool.toml that says which task it fulfils, what kind
of thing does the work (a program, an agent following a description, or a person
handing something over), where it works best, what it costs, the settings it takes and
the set-up it requires. The folder's name is the tool's name, so no two tools share one.
A tool the church made for itself is a folder in custom/tools/, and is called by its
folder's name with "custom-" in front.

A tool's settings come from three places, the last one winning: the defaults in its
tool.toml, the church's config/<tool>.toml, and what one step of a flow gives it.

What an agent's tool asks of the agent can be shaped three ways, which add up: a setting
that fills a blank in the tool's prompt; the setting `instructions`, which every agent's
tool has, given to the agent after the prompt; and config/<tool>.prompt.md, a whole
prompt of the church's own that stands in for the tool's.
"""

from __future__ import annotations

import copy
import json
import importlib.util
import re
import shutil
import sys
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import CONFIG, CUSTOM_PREFIX, RESOURCES, tool_folders
from . import contracts
from .settings import ConfigError, merge, secret

KINDS = ("program", "agent", "person", "provider")
NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"

# Settings every thinking tool has: who answers its jobs. The choices are the providers
# that offer `answering.answer`: the church's own agent (`agent`, the default) and any
# model the kit can ask in its place (`gemini`).
_SERVICE_SETTINGS = {
    "answered_by": {
        "about": "Who answers: a provider that offers the service `answering` (`uv run kit providers`). \"agent\", the default, "
        "is the church's own agent, which does the job itself; \"gemini\" is a model the kit asks in the agent's place.",
        "default": "agent",
    },
    "model": {
        "about": "With a provider that answers, the model to ask; left empty, the provider's own `model` setting. "
        "With the agent, a label saved with the answer.",
        "default": "",
    },
}


def answerers() -> list[str]:
    """The providers that can answer a thinking tool's jobs, the kit's default first."""
    from . import providers

    first = providers.default("answering")
    return sorted((p.name for p in providers.offering("answering", "answer")), key=lambda name: name != first)

# The setting every tool that works through a provider has.
_PROVIDER_SETTINGS = {
    "provider": {
        "about": "The provider this is done through. Left empty, it is the provider named like the place, "
        "or the only one that offers what the tool needs.",
        "default": "",
    },
}

# A setting every agent's tool has: what this church adds to what the tool asks.
_AGENT_SETTINGS = {
    "instructions": {
        "about": "More for the agent to follow, in the church's own words, given after the tool's own prompt. "
        "For what the tool's other settings cannot say.",
        "default": "",
    },
}


@dataclass
class Tool:
    name: str
    folder: Path
    task: str
    kind: str
    title: str
    about: str
    best: str = ""
    cost: str = ""
    answer: str = "json"
    service: bool = False
    place: str = ""
    through: str = ""  # "service.action", for a tool that works through a provider
    provider_by: str = ""  # "sermon": the tool's program chooses the provider for each sermon
    at_approval: str = ""  # what to do with what the church says at the next pause
    item: str = ""  # for a tool that makes something in the church's look: which item of design/ (card, slides, bulletin)
    settings: dict = field(default_factory=dict)
    takes: dict = field(default_factory=dict)
    reads: tuple[str, ...] = ()  # for one that makes something: the pieces it reads
    setup: list = field(default_factory=list)
    problems: list = field(default_factory=list)

    @property
    def contract(self) -> contracts.Task | None:
        return contracts.tasks().get(self.task)

    @property
    def custom(self) -> bool:
        return self.name.startswith(CUSTOM_PREFIX)

    @property
    def where(self) -> str:
        """The tool's folder, as a guide or a message names it."""
        return f"custom/tools/{self.folder.name}" if self.custom else f"tools/{self.folder.name}"


def _read(folder: Path, prefix: str = "") -> Tool:
    path = folder / "tool.toml"
    problems: list[str] = []
    called = prefix + folder.name
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as err:
        return Tool(called, folder, "", "", folder.name, "", problems=[f"tool.toml cannot be read ({err})."])
    if raw.get("name", folder.name) != folder.name:
        problems.append(f"'name' is {raw['name']!r} but its folder is {folder.name!r}. A tool's name is its folder's name"
                        + (f"; the kit puts {prefix!r} in front itself." if prefix else "."))
    for key in ("task", "kind", "title", "about"):
        if not raw.get(key):
            problems.append(f"missing '{key}'.")
    kind = raw.get("kind", "")
    if kind and kind not in KINDS:
        problems.append(f"'kind' is {kind!r}. Known: {', '.join(KINDS)}.")
    if raw.get("task") and raw["task"] not in contracts.tasks():
        hint = (f" A task of the church's own is named with {CUSTOM_PREFIX!r} in front: {CUSTOM_PREFIX + raw['task']!r}."
                if (CUSTOM_PREFIX + raw["task"]) in contracts.tasks() else " `uv run kit tasks` lists them.")
        problems.append(f"fulfils a task {raw['task']!r} that does not exist.{hint}")
    if raw.get("answer", "json") not in ("json", "text"):
        problems.append("'answer' should be \"json\" or \"text\".")
    settings = dict(raw.get("settings", {}))
    if kind == "agent" and raw.get("service"):
        service = copy.deepcopy(_SERVICE_SETTINGS)
        service["answered_by"]["choices"] = answerers()
        settings = {**service, **settings}
    if kind in ("agent", "provider"):
        settings = {**settings, **{k: v for k, v in _AGENT_SETTINGS.items() if k not in settings}}
    through = raw.get("through", "")
    if kind == "provider":
        if not re.fullmatch(rf"{NAME}\.{NAME}", through):
            problems.append("a tool that works through a provider says which service and action: through = \"service.action\".")
        settings = {**_PROVIDER_SETTINGS, **settings}
    elif through:
        problems.append("'through' is for a tool whose kind is \"provider\".")
    provider_by = raw.get("provider_by", "")
    if provider_by not in ("", "sermon"):
        problems.append(f"'provider_by' is {provider_by!r}. Leave it out, or write \"sermon\" for a tool whose program chooses the provider for each sermon.")
    elif provider_by and (kind != "provider" or not (folder / "tool.py").exists()):
        problems.append("'provider_by' is for a tool whose kind is \"provider\" and that has a tool.py to choose the provider.")
    for key, spec in settings.items():
        if not isinstance(spec, dict) or not spec.get("about"):
            problems.append(f"setting '{key}' needs an 'about' that says what it is.")
    takes = dict(raw.get("takes", {}))
    for key, spec in takes.items():
        if not isinstance(spec, dict) or not spec.get("about"):
            problems.append(f"'takes.{key}' needs an 'about' that says what it is.")
    setup = list(raw.get("setup", []))
    for item in setup:
        if not isinstance(item, dict) or not item.get("what") or not item.get("check"):
            problems.append("each [[setup]] item needs 'what' and 'check'.")
    reads = tuple(raw.get("reads", ()))
    problems += [f"reads a piece {piece!r} that is not a piece of data. `uv run kit pieces` lists them." for piece in reads if piece not in contracts.pieces()]
    if raw.get("item") and (kind != "agent" or not (folder / "tool.py").exists() or "way" not in settings):
        problems.append("'item' is for a tool that makes an item of the church's design either way: its kind is \"agent\", it has a tool.py whose `run` makes it by code, and a setting `way`.")
    if kind in ("program", "person") and not (folder / "tool.py").exists():
        problems.append("a program needs a tool.py beside its tool.toml.")
    if kind == "agent" and not (folder / "prompt.md").exists():
        problems.append("an agent tool needs a prompt.md beside its tool.toml: the description the agent follows.")
    if kind == "provider" and not (folder / "prompt.md").exists():
        problems.append("a tool that works through a provider needs a prompt.md beside its tool.toml: what is to be done, "
                        "whichever way in the church uses. The provider adds how to get in.")
    return Tool(
        name=called, folder=folder, task=raw.get("task", ""), kind=kind,
        title=raw.get("title", folder.name), about=raw.get("about", ""), best=raw.get("best", ""),
        cost=raw.get("cost", ""), answer=raw.get("answer", "json"),
        service=bool(raw.get("service")), place=raw.get("place", ""), through=through, provider_by=provider_by, settings=settings,
        at_approval=str(raw.get("at_approval", "")).strip(), reads=reads, item=str(raw.get("item", "")),
        takes=takes, setup=setup, problems=problems,
    )


@lru_cache(maxsize=1)
def every() -> dict[str, Tool]:
    """Every tool, by name: the kit's own, then the church's, whose names begin "custom-"."""
    found: dict[str, Tool] = {}
    for base, prefix in tool_folders():
        if not base.is_dir():
            continue
        for folder in sorted(p for p in base.iterdir() if p.is_dir() and (p / "tool.toml").exists()):
            found.setdefault(prefix + folder.name, _read(folder, prefix))
    return found


def get(name: str) -> Tool:
    tool = every().get(name)
    if tool is None:
        raise ConfigError(f"there is no tool named {name!r}. `uv run kit tools` lists them.", "tools")
    return tool


def for_task(task: str) -> list[Tool]:
    return [t for t in every().values() if t.task == task]


# Settings ----------------------------------------------------------------------------


def config_path(name: str) -> Path:
    return CONFIG / f"{name}.toml"


# What a tool was called before 0.8. A church's flows and settings may go on saying the old
# name until its data is moved (`uv run kit migrate`), so that it can save the update that
# brought the new one.
WAS = {"make-website": "sermon-index", "save": "send"}


def now_called(name: str, given: dict) -> str:
    """A step's tool by the name it has now. `send` saved the church's work until 0.8."""
    from . import private

    if name in ("slide-plain", "slide-designed"):
        return "make-card"  # one tool makes the sermon's card since 0.8, either way (design/design.toml says which)
    return "save" if name == "send" and "what" not in given and "to" not in given and not private.moved() else name


def meant(name: str) -> dict:
    """What a step that names a tool by an older name asked for with it. Until 0.8 two tools
    made the sermon's picture: `slide-plain`, a program, and `slide-designed`, the agent. One
    does now, either way, and a flow that still says the old name gets the way it had."""
    return {"slide-plain": {"way": "template"}, "slide-designed": {"way": "weekly"}}.get(name, {})


def _file(name: str) -> Path:
    from . import private

    old = config_path(WAS[name]) if name in WAS else None
    if old is not None and old.exists() and not private.moved() and (name != "save" or not config_path(name).exists()):
        return old
    return config_path(name)


@lru_cache(maxsize=None)
def config(name: str) -> dict:
    """The church's settings file for one tool, or {} when it has none."""
    path = _file(name)
    if name == "send" and path.exists() and _file("save") == path:
        return {}  # it is about saving
    from . import agreed

    try:
        return agreed.in_force(path, tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else None)
    except tomllib.TOMLDecodeError as err:
        if agreed.waits(f"config/{path.name}"):
            return agreed.in_force(path, None)
        raise ConfigError(f"not valid TOML: {err}", f"config/{path.name}") from None


def _fits(spec: dict, value) -> str:
    """What is wrong with a value for a setting, or "" when it fits."""
    if "choices" in spec and value not in spec["choices"]:
        return f"is {value!r}; it must be one of: {', '.join(map(str, spec['choices']))}."
    default = spec.get("default")
    kinds = {bool: "true or false", int: "a number", float: "a number", str: "text", list: "a list", dict: "a table"}
    if default is None or isinstance(value, type(default)):
        return ""
    if isinstance(default, (int, float)) and isinstance(value, (int, float)) and not isinstance(value, bool) and not isinstance(default, bool):
        return ""
    return f"should be {kinds.get(type(default), 'another kind of value')}."


def settings_problems(tool: Tool, given: dict, where: str) -> list[str]:
    out = []
    for key, value in given.items():
        if key == "setup" and where.startswith("config/"):
            continue
        spec = tool.settings.get(key)
        if spec is None:
            known = ", ".join(sorted(tool.settings)) or "none"
            out.append(f"{where}: '{key}' is not a setting of {tool.name}. Its settings: {known}.")
        elif wrong := _fits(spec, value):
            out.append(f"{where}: '{key}' {wrong}")
    return out


def below_a_section(settings: dict, given: dict, own: tuple[str, ...] = ()) -> list[str]:
    """What stands below a [section] of a settings file and is read by nobody. In TOML every line after a section's
    heading is the section's, so a setting added at the foot of the file is lost there without a word. `own` are
    the names the file knows beside its settings (`way`)."""
    out = []

    def look(held: dict, known, section: str) -> None:
        for key, value in held.items():
            if known is not None and key not in known:
                if key in settings or key in own:
                    out.append(f"'{key}' stands below [{section}], so it is taken as a part of that, and is not seen. Move the line above the first line of the file that begins with [.")
                elif section != "setup":  # (what was confirmed there of an older version may stay)
                    out.append(f"'{key}' below [{section}] is read by nobody. That section has: {', '.join(known) or 'nothing'}.")
            elif isinstance(value, dict) and known is not None:
                inside = known[key] if isinstance(known, dict) else None
                look(value, inside if isinstance(inside, dict) else None, f"{section}.{key}")

    for key, value in given.items():
        if not isinstance(value, dict):
            continue
        spec = settings.get(key) or {}
        if key == "setup":
            look(value, {k: None for k in value if k not in settings and k not in own}, key)
        elif each := spec.get("each"):  # a table for each of something the church names
            for name, held in value.items():
                look(held if isinstance(held, dict) else {name: held}, dict.fromkeys(each), f"{key}.{name}" if isinstance(held, dict) else key)
        elif isinstance(spec.get("default"), dict) and spec["default"]:
            look(value, spec["default"], key)
    return out


def settings_for(tool: Tool, step_with: dict | None = None) -> dict:
    """The settings in force: the tool's defaults, then the church's config, then the step's."""
    out = {key: copy.deepcopy(spec.get("default")) for key, spec in tool.settings.items()}
    # A table setting is merged key by key, so a church can change one line of it.
    out = merge(out, {k: v for k, v in config(tool.name).items() if k != "setup"})
    out = merge(out, step_with or {})
    if tool.place:
        out.setdefault("place", tool.place)
    return out


def provider_of(tool: Tool, values: dict | None = None):
    """The provider a tool works through, for these settings: the one the church named,
    the one named like the place, or the only one that offers the service. None when
    that cannot be told."""
    from . import providers

    if tool.kind != "provider" or "." not in tool.through:
        return None
    service, action = tool.through.split(".", 1)
    values = values if values is not None else settings_for(tool)
    named = values.get("provider") or ""
    if named:
        return providers.every().get(named)
    place = values.get("place") or values.get("to") or ""
    found = providers.every()
    home = place.removesuffix("-story")  # a Page's stories are kept as a place of their own
    for guess in (place, CUSTOM_PREFIX + place, home, CUSTOM_PREFIX + home):
        if guess and guess in found and found[guess].offers(service, action):
            return found[guess]
    able = providers.offering(service, action)
    return able[0] if len(able) == 1 else None


def provider_problems(tool: Tool, values: dict, where: str) -> list[str]:
    """What is wrong with the provider a tool is to work through."""
    from . import providers

    if tool.kind != "provider" or "." not in tool.through:
        return []
    service, action = tool.through.split(".", 1)
    named, to = values.get("provider") or "", values.get("to") or ""
    provider = provider_of(tool, values)
    if to and (provider is None or not provider.offers(service, action) or to not in (provider.name, provider.name.removeprefix(CUSTOM_PREFIX))):
        able = ", ".join(p.name for p in providers.offering(service, action)) or "none"
        return [f"{where}: 'to' is {to!r}, which is not a place anything can be sent to. The places: {able}."]
    able = ", ".join(p.name for p in providers.offering(service, action)) or "none"
    if provider is None and named:
        return [f"{where}: 'provider' is {named!r}, which is not a provider. Those that offer {tool.through}: {able}."]
    if provider is None:
        return [f"{where}: {tool.name} needs to be told which provider to work through. Write `provider = \"...\"`"
                f" in the step's `with`, or in config/{tool.name}.toml. Those that offer {tool.through}: {able}."]
    if not provider.offers(service, action):
        return [f"{where}: the provider {provider.name!r} does not offer {tool.through}. Those that do: {able}."]
    return []


def by_design(tool: Tool | None, values: dict | None) -> bool:
    """Whether code alone does this step of a tool that makes something in the church's look:
    the church has the item designed once and filled each week (design/design.toml), or the
    step says so itself (`way = "template"`), as a flow that works through many old sermons
    does. Otherwise the agent makes it new each week."""
    if tool is None or not tool.item:
        return False
    from . import design

    said = (values or {}).get("way") or ""
    return said == "template" or not said and design.by_code(tool.item)


def does(tool: Tool, values: dict | None = None) -> str:
    """What does the work for these settings: "program", "agent" or "person". A tool that
    works through a provider is a program when the church's way in to it is one."""
    from . import providers

    if tool.kind != "provider":
        return "program" if by_design(tool, values if values is not None else settings_for(tool)) else tool.kind
    provider = provider_of(tool, values)
    if provider is None and tool.provider_by == "sermon":
        return "program"  # its program chooses the provider, sermon by sermon
    way = providers.chosen(provider, tool.through.split(".")[0]) if provider else None
    return "program" if way is not None and way.kind == "program" else "agent"


def resources(tool: Tool) -> Path:
    """The folder that holds files this church's config for the tool points at."""
    return RESOURCES / tool.name


# Set-up ------------------------------------------------------------------------------


def setup_state(tool: Tool, step_with: dict | None = None) -> list[dict]:
    """Each set-up item with whether it is done: True, False, or None when a program
    cannot tell and nobody has confirmed it. Settings that must come from the church and
    have no value are items too."""
    values = settings_for(tool, step_with)
    confirmed = config(tool.name).get("setup", {})
    items = []
    for key, spec in tool.settings.items():
        if spec.get("required") and values.get(key) in (None, "", [], {}):
            items.append({"what": f"The setting '{key}' is filled in", "check": f"setting:{key}", "done": False,
                          "how": f"Write it in config/{tool.name}.toml. It is: {spec['about']}"})
    declared = list(tool.setup)
    from . import providers

    provider, need = provider_of(tool, values), getattr(tool, "through", "")
    if provider is None and (provider := providers.answerer_of(tool, values)) is not None:
        need = "answering.answer"
    if provider is not None:
        service = need.split(".")[0]
        way = providers.chosen(provider, service)
        if provider.problems or way is None:
            for line in providers.lacking(provider, service=service):
                how = line.removeprefix("Needed first: ")
                items.append({"what": f"{provider.title} is set up", "check": f"provider:{provider.name}", "done": False,
                              "how": how[:1].upper() + how[1:]})
        else:
            for item in providers.setup_state(provider, way, need):
                items.append({**item, "provider": provider.name})
    elif tool.kind == "provider" and not tool.problems and tool.provider_by != "sermon":
        items.append({"what": "A provider is named", "check": "setting:provider", "done": False,
                      "how": "; ".join(provider_problems(tool, values, f"config/{tool.name}.toml"))})
    for item in declared:
        kind, _, arg = item["check"].partition(":")
        if kind == "program":
            done = shutil.which(arg) is not None
        elif kind == "python":
            done = importlib.util.find_spec(arg) is not None
        elif kind == "setting":
            done = values.get(arg) not in (None, "", [], {})
        elif kind == "secret":
            done = bool(secret(arg))
        elif kind == "file":
            done = (resources(tool) / arg).exists()
        elif kind == "confirm":
            done = True if confirmed.get(arg) else None
        elif kind == "tool":
            # Something the tool does by itself on its first run (a model it downloads):
            # it does not stop a run, and `check` says so until it is done.
            code = module(tool)
            done = True if code is not None and hasattr(code, arg) and getattr(code, arg)(values) else None
            item = {**item, "itself": done is None}
        else:
            done = None
        items.append({**item, "done": done})
    return items


def ready(tool: Tool, step_with: dict | None = None) -> bool:
    return not tool.problems and all(item["done"] or item.get("itself") for item in setup_state(tool, step_with))


@lru_cache(maxsize=None)
def _lacking(name: str, step_with: str) -> tuple[str, ...]:
    return tuple(f"Needed first: {item['what'].rstrip('.')}. {item['how']}" for item in setup_state(get(name), json.loads(step_with))
                 if item["done"] is False)


def lacking(tool: Tool, step_with: dict | None = None) -> list[str]:
    """Set-up the tool cannot run without: a program, a key, a file or a setting that is
    not there. Set-up that only a person can vouch for (a trial the church has seen) does
    not stop a run, since the trial is itself a run; `check` reports it until it is
    confirmed."""
    return list(_lacking(tool.name, json.dumps(step_with or {}, sort_keys=True)))


# Code --------------------------------------------------------------------------------


def module(tool: Tool):
    """The tool's tool.py, loaded as a package so it can import the files beside it
    (`from . import whisper`). None when the tool has no code."""
    path = tool.folder / "tool.py"
    if not path.exists():
        return None
    name = "kit_tool_" + tool.name.replace("-", "_")
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path, submodule_search_locations=[str(tool.folder)])
    loaded = importlib.util.module_from_spec(spec)
    sys.modules[name] = loaded
    try:
        spec.loader.exec_module(loaded)
    except BaseException:
        del sys.modules[name]
        raise
    return loaded


def prompt_path(tool: Tool) -> Path:
    """Where the prompt in force is: the church's own, config/<tool>.prompt.md, when it
    has written one, and the tool's otherwise."""
    own = CONFIG / f"{tool.name}.prompt.md"
    return own if own.exists() else tool.folder / "prompt.md"


def prompt(tool: Tool) -> str:
    from . import agreed

    own = CONFIG / f"{tool.name}.prompt.md"
    said = agreed.prompt_in_force(own) if own.parent == agreed.CONFIG else None
    return said if said is not None else (tool.folder / "prompt.md").read_text(encoding="utf-8")


def blanks(tool: Tool) -> list[str]:
    """The settings whose values are written into the tool's prompt (`$name` in it)."""
    import re

    try:
        text = (tool.folder / "prompt.md").read_text(encoding="utf-8")
    except OSError:
        return []
    named = set(re.findall(r"\$\{?([a-z_][a-z0-9_]*)", text))
    return [key for key in tool.settings if key in named]
