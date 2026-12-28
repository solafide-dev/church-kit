"""Providers: the outside systems a church's work reaches, and the ways into each.

A provider is one outside system (GitHub, YouTube, a church management system): how to
get in, and what it can be asked to do. It is a folder in providers/ with a
provider.toml; one a church made for itself is a folder in custom/providers/, called by
its folder's name with "custom-" in front.

A provider offers services (a repository, posting, importing, notifying), each with
actions (send, post, list, fetch, tell). A service's name is shared between providers,
so the church's work can say "the repository" and its settings say which provider that
is. Each service has a short title, the same in every provider that offers it, and the
reference groups providers under it.

A provider has ways in, listed in the order they are preferred. A way is a program (the
kit runs it) or instructions for the agent (the kit writes them into the agent's job).
The church chooses one way when it is set up, in config/<provider>.toml, and may list
others to fall back on. A way may serve only some of the provider's services (`services`
in its [[ways]] item); for a service the chosen way does not serve, the only way that
does is used without choosing. What the agent learns about getting in goes in
resources/<provider>/notes.md, and is given with every job written from the provider.

Nothing here knows what a sermon is. Tools do; they ask a provider for the access.
"""

from __future__ import annotations

import copy
import importlib.util
import re
import shutil
import sys
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from string import Template

from . import CONFIG, CUSTOM, CUSTOM_PREFIX, KIT, RESOURCES
from .settings import ConfigError, merge, secret

WAY_KINDS = ("program", "agent")


def folders() -> list[tuple[Path, str]]:
    """Where providers are looked for: the kit's own, then the church's."""
    return [(KIT / "providers", ""), (CUSTOM / "providers", CUSTOM_PREFIX)]


@dataclass(eq=False)  # one way is one object: kept in sets and as keys
class Way:
    name: str
    kind: str
    about: str
    needs: str = ""
    setup: list = field(default_factory=list)
    services: list = field(default_factory=list)  # the services it serves; empty for every one

    def serves(self, service: str) -> bool:
        return not service or not self.services or service in self.services


@dataclass
class Provider:
    name: str
    folder: Path
    title: str
    about: str
    services: dict = field(default_factory=dict)  # service -> {"title", "about", "actions": {action: {"about", "hands_back"}}, "at": what a person is called there, for `notify`}
    ways: list = field(default_factory=list)
    settings: dict = field(default_factory=dict)
    problems: list = field(default_factory=list)
    default_for: list = field(default_factory=list)  # the services the kit uses it for unless the church says otherwise

    @property
    def custom(self) -> bool:
        return self.name.startswith(CUSTOM_PREFIX)

    @property
    def where(self) -> str:
        return f"custom/providers/{self.folder.name}" if self.custom else f"providers/{self.folder.name}"

    def way(self, name: str) -> Way | None:
        return next((w for w in self.ways if w.name == name), None)

    def offers(self, service: str, action: str = "") -> bool:
        found = self.services.get(service)
        return found is not None and (not action or action in found.get("actions", {}))


def _fn(*parts: str) -> str:
    return "_".join(p.replace("-", "_") for p in parts)


def _read(folder: Path, prefix: str = "") -> Provider:
    path = folder / "provider.toml"
    called = prefix + folder.name
    problems: list[str] = []
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as err:
        return Provider(called, folder, folder.name, "", problems=[f"provider.toml cannot be read ({err})."])
    if raw.get("name", folder.name) != folder.name:
        problems.append(f"'name' is {raw['name']!r} but its folder is {folder.name!r}. A provider's name is its folder's name"
                        + (f"; the kit puts {prefix!r} in front itself." if prefix else "."))
    for key in ("title", "about"):
        if not raw.get(key):
            problems.append(f"missing '{key}'.")
    services = {}
    for service, spec in (raw.get("services") or {}).items():
        if not isinstance(spec, dict) or not spec.get("about"):
            problems.append(f"service '{service}' needs an 'about' that says what it is.")
            continue
        if not spec.get("title"):
            problems.append(f"service '{service}' needs a short 'title', the same in every provider that offers it.")
        actions = spec.get("actions") or {}
        if not actions:
            problems.append(f"service '{service}' has no actions.")
        for action, what in actions.items():
            if not isinstance(what, dict) or not what.get("about"):
                problems.append(f"'{service}.{action}' needs an 'about' that says what it does.")
        services[service] = {"title": spec.get("title", ""), "about": spec.get("about", ""), "actions": actions, "at": spec.get("at", "")}
    if not services:
        problems.append("offers no services.")
    ways = []
    for item in raw.get("ways") or []:
        if not isinstance(item, dict) or not item.get("name") or not item.get("about"):
            problems.append("each [[ways]] item needs 'name' and 'about'.")
            continue
        kind = item.get("kind", "")
        if kind not in WAY_KINDS:
            problems.append(f"way '{item['name']}': 'kind' is {kind!r}. Known: {', '.join(WAY_KINDS)}.")
        for step in item.get("setup") or []:
            if not isinstance(step, dict) or not step.get("what") or not step.get("check"):
                problems.append(f"way '{item['name']}': each setup item needs 'what' and 'check'.")
        if kind == "agent" and not (folder / f"{item['name']}.md").exists():
            problems.append(f"way '{item['name']}' is instructions for the agent, so it needs {item['name']}.md beside provider.toml.")
        if kind == "program" and not (folder / "provider.py").exists():
            problems.append(f"way '{item['name']}' is a program, so the provider needs a provider.py beside provider.toml.")
        served = list(item.get("services") or [])
        for service in served:
            if service not in (raw.get("services") or {}):
                problems.append(f"way '{item['name']}' serves '{service}', which this provider does not offer.")
        ways.append(Way(item["name"], kind, item.get("about", ""), item.get("needs", ""), list(item.get("setup") or []), served))
    if not ways:
        problems.append("has no ways in. Add at least one [[ways]].")
    if len({w.name for w in ways}) != len(ways):
        problems.append("two ways share a name.")
    settings = dict(raw.get("settings") or {})
    for key, spec in settings.items():
        if not isinstance(spec, dict) or not spec.get("about"):
            problems.append(f"setting '{key}' needs an 'about' that says what it is.")
            continue
        for need in spec.get("needed_for") or []:
            service, _, action = str(need).partition(".")
            if action not in ((services.get(service) or {}).get("actions") or {}):
                problems.append(f"setting '{key}' is needed for {need!r}, which this provider does not offer.")
    for key in ("way", "fallback", "setup"):
        if key in settings:
            problems.append(f"'{key}' is the kit's own word in a provider's settings file; name the setting something else.")
    default_for = [str(s) for s in raw.get("default_for") or []]
    if default_for and prefix:
        problems.append("'default_for' is for the kit's own providers. A church chooses its own provider in its settings.")
        default_for = []
    for service in default_for:
        if service not in services:
            problems.append(f"'default_for' names '{service}', which this provider does not offer.")
    return Provider(called, folder, raw.get("title", folder.name), raw.get("about", ""), services, ways, settings, problems,
                    [s for s in default_for if s in services])


@lru_cache(maxsize=1)
def every() -> dict[str, Provider]:
    found: dict[str, Provider] = {}
    for base, prefix in folders():
        if not base.is_dir():
            continue
        for folder in sorted(p for p in base.iterdir() if p.is_dir() and (p / "provider.toml").exists()):
            found.setdefault(prefix + folder.name, _read(folder, prefix))
    return found


def get(name: str) -> Provider:
    provider = every().get(name)
    if provider is None:
        raise ConfigError(f"there is no provider named {name!r}. `uv run kit providers` lists them.", "providers")
    return provider


def offering(service: str, action: str = "") -> list[Provider]:
    return [p for p in every().values() if p.offers(service, action)]


def titles() -> dict[str, dict[str, set[str]]]:
    """Each service's title, as each provider that offers it gives it: {service: {title:
    {provider, ...}}}. One title for each service is right; more is a mistake."""
    out: dict[str, dict[str, set[str]]] = {}
    for provider in every().values():
        for service, spec in provider.services.items():
            out.setdefault(service, {}).setdefault(spec.get("title", ""), set()).add(provider.name)
    return out


def default(service: str) -> str:
    """The provider the kit uses for a service unless the church says otherwise: the one
    whose provider.toml says `default_for` it. Empty when the church must choose."""
    return next((p.name for p in every().values() if service in p.default_for), "")


def title_problems() -> list[str]:
    """Two providers that give one service different titles, or two that are both its default."""
    out = []
    for service in sorted({s for p in every().values() for s in p.default_for}):
        named = sorted(p.name for p in every().values() if service in p.default_for)
        if len(named) > 1:
            out.append(f"the service '{service}' has more than one default: {', '.join(named)}. Give it one.")
    for service, given in sorted(titles().items()):
        if len(given) > 1:
            out.append(f"the service '{service}' has more than one title: " + "; ".join(
                f"{title!r} in {', '.join(sorted(names))}" for title, names in sorted(given.items())) + ". Give it one.")
    return out


def in_use() -> set[str]:
    """The providers this church's work goes through: those a step of one of its flows
    reaches, those it is told and asked through, and any it has a settings file for."""
    from . import flows, notify, people, tools

    used = {name for name in every() if config(name)}
    used.update(notify.chosen(kind) for kind in notify.KINDS)
    used.update(e["by"] for r in people.all_records() if r.get("titles") for e in r.get("reach", ()) if e.get("by") in every())
    for flow in flows.every().values():
        for step in flow.steps.values():
            tool = flows.tool_of(step)
            if tool is None:
                continue
            answerer = answerer_of(tool, tools.settings_for(tool, step.settings))
            if answerer is not None:
                used.add(answerer.name)
            provider = tools.provider_of(tool, tools.settings_for(tool, step.settings))
            if provider is not None:
                used.add(provider.name)
    return used


def answerer_of(tool, values: dict):
    """The provider that answers a thinking tool's jobs: the one its `answered_by` names,
    or, left empty, the kit's default for answering, which is the church's own agent
    (`agent`). None for a tool that is always the agent's own (no `service`), and for a
    name that is no provider that answers."""
    if not getattr(tool, "service", False):
        return None
    found = every().get(str(values.get("answered_by") or default("answering")))
    return found if found is not None and found.offers("answering", "answer") else None


def answers_by_program(tool, values: dict) -> bool:
    """Whether the kit asks a program for this tool's answer (Gemini's `key`) rather than
    writing the job for the agent. A name in `answered_by` that is no answering provider,
    or one with no way chosen, counts as a program: the kit tries it, says what failed,
    and hands the job to the agent."""
    if not getattr(tool, "service", False):
        return False
    answerer = answerer_of(tool, values)
    if answerer is None:
        return True
    way = chosen(answerer, "answering")
    return way is None or way.kind == "program"


def filling() -> dict[str, list[tuple[str, str]]]:
    """Which provider does each service this church's work uses, and why: by service,
    each (provider, why). The one rule: a step's tool names its provider in its
    `provider` setting (the step's `with`, or config/<tool>.toml); left empty, it is the
    provider named like the step's place, or the only one that offers the service. A
    thinking tool's `answered_by` names the provider that answers for it, and
    config/notify.toml names who tells and asks the church."""
    from . import flows, notify, tools

    out: dict[str, list[tuple[str, str]]] = {}

    def add(service: str, provider: str, why: str) -> None:
        rows = out.setdefault(service, [])
        if (provider, why) not in rows:
            rows.append((provider, why))

    for flow in flows.every().values():
        for step in flow.steps.values():
            tool = flows.tool_of(step)
            if tool is None:
                continue
            where = f"the step `{step.id}` in flows/{flow.name}.toml"
            values = tools.settings_for(tool, step.settings)
            provider = tools.provider_of(tool, values)
            if provider is not None:
                service = tool.through.split(".", 1)[0]
                if step.settings.get("provider"):
                    why = f"{where} names it"
                elif tools.config(tool.name).get("provider"):
                    why = f"config/{tool.name}.toml names it, for {where}"
                elif provider.name in (values.get("place"), CUSTOM_PREFIX + str(values.get("place") or "")):
                    why = f"named like the place in {where}"
                else:
                    why = f"the only provider that offers {tool.through}, for {where}"
                add(service, provider.name, why)
            answerer = answerer_of(tool, values)
            if answerer is not None:
                if step.settings.get("answered_by"):
                    add("answering", answerer.name, f"`answered_by` in {where}, for {tool.name}")
                elif tools.config(tool.name).get("answered_by"):
                    add("answering", answerer.name, f"`answered_by` in config/{tool.name}.toml, for {tool.name}")
                else:
                    add("answering", answerer.name, "the kit's own, for every thinking step whose `answered_by` is not set")
    given = notify._read("notify")
    for kind in notify.KINDS:
        why = ("in config/notify.toml" if given.get(kind) else "as routine things, in config/notify.toml" if given.get("routine")
               else "the chat, when config/notify.toml does not say")
        add("notify", notify.chosen(kind), f"{kind}: {why}")
    return out


def in_flows() -> set[str]:
    """The providers a step of one of the church's flows reaches."""
    from . import flows, tools

    out = set()
    for flow in flows.every().values():
        for step in flow.steps.values():
            tool = flows.tool_of(step)
            provider = tools.provider_of(tool, tools.settings_for(tool, step.settings)) if tool else None
            if provider is not None:
                out.add(provider.name)
    return out


# The church's side -------------------------------------------------------------------


@lru_cache(maxsize=None)
def config(name: str) -> dict:
    path = CONFIG / f"{name}.toml"
    from . import agreed

    try:
        return agreed.in_force(path, tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else None)
    except tomllib.TOMLDecodeError as err:
        if agreed.waits(f"config/{name}.toml"):
            return agreed.in_force(path, None)
        raise ConfigError(f"not valid TOML: {err}", f"config/{name}.toml") from None


def settings_for(provider: Provider) -> dict:
    """The provider's settings in force: its defaults, then the church's."""
    out = {key: copy.deepcopy(spec.get("default")) for key, spec in provider.settings.items()}
    return merge(out, {k: v for k, v in config(provider.name).items() if k not in ("way", "fallback", "setup")})


def ways_for(provider: Provider, service: str = "") -> list[Way]:
    """The ways in that serve a service (every way, with no service named)."""
    return [w for w in provider.ways if w.serves(service)]


def chosen(provider: Provider, service: str = "") -> Way | None:
    """The way in this church chose, for a service. A provider, or a service, with one way
    needs no choosing: the way chosen in config is for the services it serves."""
    able = ways_for(provider, service)
    name = config(provider.name).get("way")
    if name:
        way = provider.way(str(name))
        if way is None or way in able:
            return way
    return able[0] if len(able) == 1 else None


def by_itself(provider: Provider) -> tuple[str, str]:
    """The way a provider's work goes with nobody choosing one, and that in words, where its
    provider.py says there is such a way (`by_itself`); else ("", "")."""
    said = getattr(module(provider), "by_itself", None) if not provider.problems else None
    return said(settings_for(provider)) if said else ("", "")


def fallbacks(provider: Provider, service: str = "") -> list[Way]:
    """The other ways the church has set up to fall back on, in order."""
    first = chosen(provider, service)
    named = config(provider.name).get("fallback") or []
    return [
        w for w in (provider.way(str(n)) for n in named)
        if w is not None and w is not first and w.serves(service) and not unproven(provider, w)
    ]


def notes_path(provider: Provider) -> Path:
    return RESOURCES / provider.name / "notes.md"


def notes(provider: Provider) -> str:
    """What the church's agent has written down about getting in to this provider."""
    path = notes_path(provider)
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


def config_problems(provider: Provider) -> list[str]:
    """What is wrong with config/<provider>.toml."""
    given, where, out = config(provider.name), f"config/{provider.name}.toml", []
    names = ", ".join(w.name for w in provider.ways)
    if "way" in given and provider.way(str(given["way"])) is None:
        out.append(f"{where}: 'way' is {given['way']!r}. {provider.title}'s ways in: {names}.")
    fallback = given.get("fallback", [])
    if not isinstance(fallback, list):
        out.append(f"{where}: 'fallback' should be a list of ways, in the order to try them.")
        fallback = []
    for name in fallback:
        if provider.way(str(name)) is None:
            out.append(f"{where}: 'fallback' names {name!r}. {provider.title}'s ways in: {names}.")
        elif name == given.get("way"):
            out.append(f"{where}: 'fallback' names {name!r}, which is the way already chosen.")
        elif not provider.problems and (missing := unproven(provider, provider.way(str(name)))):
            out.append(f"{where}: 'fallback' names {name!r}, which has not passed its own check, so it is not fallen back on: "
                       f"{'; '.join(missing)}. Set it up and check it (`uv run kit provider {provider.name}`), or take it off the list.")
    for key, value in given.items():
        if key in ("way", "fallback", "setup"):
            continue
        spec = provider.settings.get(key)
        if spec is None:
            known = ", ".join(["way", "fallback", *sorted(provider.settings)])
            out.append(f"{where}: '{key}' is not a setting of {provider.name}. Its settings: {known}.")
            continue
        default = spec.get("default")
        if "choices" in spec and value not in spec["choices"]:
            out.append(f"{where}: '{key}' is {value!r}; it must be one of: {', '.join(map(str, spec['choices']))}.")
        elif default is not None and not isinstance(value, type(default)) and not (
                isinstance(default, (int, float)) and isinstance(value, (int, float)) and not isinstance(value, bool)):
            out.append(f"{where}: '{key}' should be the same kind of value as its default ({default!r}).")
    return out


# Set-up ------------------------------------------------------------------------------


def setup_state(provider: Provider, way: Way, need: str = "") -> list[dict]:
    """Each set-up item of one way with whether it is done: True, False, or None when a
    program cannot tell and nobody has confirmed it. `need` is the "service.action" to be
    done, for settings only that action needs (`needed_for`)."""
    values = settings_for(provider)
    confirmed = config(provider.name).get("setup", {})
    items = []
    for key, spec in provider.settings.items():
        ways = spec.get("ways")
        wanted = spec.get("required") or (need and need in (spec.get("needed_for") or []))
        if wanted and (not ways or way.name in ways) and values.get(key) in (None, "", [], {}):
            items.append({"what": f"The setting '{key}' is filled in", "check": f"setting:{key}", "done": False,
                          "how": f"Write it in config/{provider.name}.toml. It is: {spec['about']}"})
    for item in way.setup:
        # A trial of one action says nothing of another: a sermon that was posted, of a clip.
        if need in (item.get("not_for") or []) or item.get("needed_for") and need not in item["needed_for"]:
            continue
        kind, _, arg = item["check"].partition(":")
        if kind == "program":
            done = shutil.which(arg) is not None
        elif kind == "python":
            done = importlib.util.find_spec(arg) is not None
        elif kind == "setting":
            done = values.get(arg) not in (None, "", [], {})
        elif kind == "secret":
            done = bool(secret(arg))
        elif kind == "credential":  # a key in the environment, or named in the agent's own secure store
            from . import credentials

            done = credentials.available(values, arg)
        elif kind == "confirm":
            done = True if confirmed.get(arg) else None
        else:
            done = None
        items.append({**item, "done": done})
    return items


def unproven(provider: Provider, way: Way) -> list[str]:
    """The set-up of a way that is not yet done or confirmed. A way may be fallen back
    on only when this is empty: it has passed its own check at set-up."""
    return [item["what"].rstrip(".") for item in setup_state(provider, way) if item["done"] is not True]


def lacking(provider: Provider, way: Way | None = None, service: str = "", need: str = "") -> list[str]:
    """What stops this provider being used at all: no way chosen, or set-up the chosen
    way cannot run without. What only a person can vouch for does not stop a run."""
    if provider.problems:
        return [f"{provider.where}/provider.toml: {problem}" for problem in provider.problems]
    way = way or chosen(provider, service)
    if way is None:
        if config(provider.name).get("way") and provider.way(str(config(provider.name)["way"])) is None:
            return []  # config_problems says it
        return [f"Needed first: choose how this church gets in to {provider.title}"
                + (f" for {provider.services[service]['title'].lower() or service}" if service in provider.services and len(provider.services) > 1 else "")
                + f". Write `way = \"...\"` in config/{provider.name}.toml, one of: "
                f"{', '.join(w.name for w in ways_for(provider, service))}. "
                f"`uv run kit provider {provider.name}` describes each."]
    return [f"Needed first: {item['what'].rstrip('.')}. {item['how']}" for item in setup_state(provider, way, need) if item["done"] is False]


def unconfirmed(provider: Provider, fallbacks_only: bool = False) -> list[str]:
    """Set-up of the chosen way, and of each fallback, that only a person can vouch for
    and nobody has yet."""
    out, ways = [], []
    for service in provider.services:
        first = chosen(provider, service)
        for way in ([first] if first and not fallbacks_only else []) + fallbacks(provider, service):
            if way not in ways:
                ways.append(way)
    for way in ways:
        for item in setup_state(provider, way):
            if item["done"] is None:
                arg = item["check"].partition(":")[2]
                out.append(f"{provider.name}, the way '{way.name}', is still to be confirmed: {item['what'].rstrip('.')}. "
                           f"When it is so, write `{arg} = true` under [setup] in config/{provider.name}.toml.")
    return out


# Doing an action ---------------------------------------------------------------------


def module(provider: Provider):
    """The provider's provider.py, loaded as a package. None when it has no code."""
    path = provider.folder / "provider.py"
    if not path.exists():
        return None
    name = "kit_provider_" + provider.name.replace("-", "_")
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path, submodule_search_locations=[str(provider.folder)])
    loaded = importlib.util.module_from_spec(spec)
    sys.modules[name] = loaded
    try:
        spec.loader.exec_module(loaded)
    except BaseException:
        del sys.modules[name]
        raise
    return loaded


def call(provider: Provider, way: Way, service: str, action: str, **what):
    """Run one action through a way that is a program, and return what it hands back."""
    code = module(provider)
    function = getattr(code, _fn(way.name, service, action), None) if code else None
    if function is None:
        raise ConfigError(f"the way '{way.name}' has no program for {service}.{action} "
                          f"(a function {_fn(way.name, service, action)} in provider.py).", provider.where)
    return function(settings_for(provider), **what)


def check(provider: Provider, way: Way) -> str:
    """Run a way's own check: it reads, and changes nothing. Returns what it found, in
    words; raises when the way does not work. A way with no check says so."""
    if way.kind != "program":
        return (f"'{way.name}' is instructions for the agent, so there is no program to check it. "
                "The agent checks it by doing what its instructions say under \"Check\".")
    function = getattr(module(provider), _fn(way.name, "check"), None)
    if function is None:
        return f"'{way.name}' has no check of its own."
    return str(function(settings_for(provider)) or "it works")


def _sections(text: str) -> dict[str, str]:
    """A way's instructions, by heading: "" for what stands before the first heading (it
    applies to every action), then "service.action", "check" and any other."""
    out: dict[str, list[str]] = {"": []}
    current = ""
    for line in text.splitlines():
        found = re.match(r"^## +(.+?)\s*$", line)
        if found:
            current = found.group(1).strip().strip("`").lower()
            out[current] = []
        else:
            out[current].append(line)
    return {key: "\n".join(lines).strip() for key, lines in out.items()}


def instructions(provider: Provider, way: Way, service: str, action: str, more: dict | None = None) -> str:
    """What the agent is told for one action by a way that is instructions: the way's
    general part, its part for this action, and the church's own notes."""
    path = provider.folder / f"{way.name}.md"
    values = {}
    for other in every().values():  # another provider's setting is $<provider>_<setting>: $podcast_feed
        if other is not provider and other.name.isidentifier():
            values.update({f"{other.name}_{k}": v for k, v in settings_for(other).items()})
    values.update(settings_for(provider))
    values = {k: (", ".join(map(str, v)) or "(none named)" if isinstance(v, list) else v) for k, v in values.items()}
    values.update(more or {})
    parts = _sections(Template(path.read_text(encoding="utf-8")).safe_substitute(values))
    out = [f"### Getting in to {provider.title}: the way \"{way.name}\"", parts.get("", "")]
    section = parts.get(f"{service}.{action}")
    if section:
        out.append(section)
    looking = parts.get(f"{service}.find-clip" if action == "clip" else f"{service}.find")
    if looking and action != "story" and not action.startswith("find"):  # (a story says itself how to look)  # what puts something up looks first, so nothing is done twice
        out.append(f"**Before you do it, look first.**\n\n{looking}")
    own = notes(provider)
    where = notes_path(provider).relative_to(RESOURCES.parent).as_posix()
    if own:
        out.append(f"### This church's notes on {provider.title} (`{where}`)\n\n{own}")
    out.append(f"When you learn something that would have saved you time here (a page that moved, a button's new name, "
               f"an order that works), write it in `{where}` before you finish, so the next run starts from it.")
    return "\n\n".join(part for part in out if part.strip())


class MayYetCome(SystemExit):
    """A post was sent off, and it is not known whether it is out: it may still appear. Nobody is sent to put it
    up by another way."""


class NotNow(SystemExit):
    """A post that was sent off is not out, and today is not its day, or it is not to go there any more. Nothing
    was put out, and no way failed."""


def repair(provider: Provider, way: Way, service: str, action: str, failure: str, more: dict | None = None, may_come: bool = False) -> str:
    """What the agent is told when the chosen way has failed: repair it, and if that
    cannot be done, do the work by the next way the church set up, and say so."""
    lines = [
        f"### {provider.title}: the way \"{way.name}\" failed",
        f"This church gets in to {provider.title} by the way \"{way.name}\". It failed just now:",
        f"    {failure.strip()}",
        "Do these in order. The work still has to be done.",
        f"1. **Repair it.** `agent/setup.md` has the steps by which each key and connection was made. Follow them to make "
        f"it work again (a key that has run out is made again; a sign-in that has lapsed is signed in again; where the message speaks of neither, both stay as they are), run "
        f"`uv run kit provider {provider.name} --check`, and then run this step again. Do not ask a person to type a "
        f"password or a sign-in code into the chat.",
    ]
    others = fallbacks(provider, service)
    if may_come:
        lines[3] = f"**Do not post it by another way, and not by hand.** It was sent off, and may still appear on {provider.title}, also where it is not to be seen there yet: posted again, it would be there twice."
        lines[4] = (f"1. **Wait, and run this step again** in half an hour, and once more after that. It asks {provider.title} after the post that was sent, and puts up no other. "
                    f"If the message above speaks of the key, repair that first (`agent/setup.md`), and run `uv run kit provider {provider.name} --check`.")
        lines.append("2. **If it still does not know after an hour or more,** do what the message above says, and leave the step undone until then.")
    elif others:
        lines.append(f"2. **If you cannot repair it now, fall back.** This church has also set up: "
                     f"{', '.join(w.name for w in others)}. Use the first that works. Before you do anything that puts "
                     "something up, look at the place itself: if the failed try got part of the way, finish that one; "
                     "never do it twice. Do not fall back to anything that costs money.")
        for other in others:
            if other.kind == "agent":
                lines.append(instructions(provider, other, service, action, more))
            else:
                lines.append(f"The way \"{other.name}\" is a program. Write `way = \"{other.name}\"` in "
                             f"config/{provider.name}.toml, run this step again, and put `way` back afterwards.")
    else:
        lines.append(f"2. **There is no other way set up for {provider.title}**, so if you cannot repair it, stop here "
                     "and leave the step undone.")
    lines.append("3. **Tell the church**, in the way it chose to be told (`uv run kit tell`): that the usual way failed, "
                 + ("that the post may still come, " if may_come else "") + "what you did instead, and what needs fixing. Write it in `agent/hurdles.md` too. The next run starts "
                 f"from \"{way.name}\" again.")
    return "\n\n".join(lines)
