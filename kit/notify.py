"""Telling the church, asking the church, and what its people may ask for.

`config/notify.toml` says which provider tells the church routine things, which tells
it urgent ones, and which asks it questions. With no file, each is the agent's chat.
Where the church has an admin written down, a question goes to them by the ways that are written down for them.

`config/requests.toml` lists who may ask the agent for what, by what they are, and whether
the agent then proposes the change to the owner or does it. A church that has written down its
people says the same in its table, config/who-may.toml (kit.who_may), and both are read.

The kit sends nothing itself. `uv run kit tell` and `uv run kit ask` write out what the
agent is to do, in the way this church chose.
"""

from __future__ import annotations

import tomllib

from . import CONFIG
from . import providers
from .settings import ConfigError

KINDS = ("routine", "urgent", "ask")
DEFAULT = "chat"
THEN = ("propose", "do")


def _read(name: str) -> dict:
    from . import agreed

    path = CONFIG / f"{name}.toml"
    try:
        given = tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else None
        return agreed.in_force(path, given) if name != "requests" else given or {}
    except tomllib.TOMLDecodeError as err:
        raise ConfigError(f"not valid TOML: {err}", f"config/{name}.toml") from None


def chosen(kind: str) -> str:
    """The provider this church is told through, for "routine", "urgent" or "ask"."""
    given = _read("notify")
    return str(given.get(kind) or given.get("routine") or DEFAULT)


def rules() -> list[dict]:
    """Who may ask the agent for what."""
    from . import agreed

    return [rule for rule in agreed.requests().get("may_ask", []) if isinstance(rule, dict)]


def problems() -> list[str]:
    out = []
    given = _read("notify")
    able = ", ".join(p.name for p in providers.offering("notify", "tell")) or "none"
    for key, value in given.items():
        if key not in KINDS:
            out.append(f"config/notify.toml: '{key}' is not known. It takes: {', '.join(KINDS)}.")
        elif str(value) not in providers.every() or not providers.every()[str(value)].offers("notify"):
            out.append(f"config/notify.toml: '{key}' is {value!r}, which is not a provider that can notify. Those that can: {able}.")
    asked = _read("requests")
    for key in asked:
        if key != "may_ask":
            out.append(f"config/requests.toml: '{key}' is not known. It holds a list of [[may_ask]] rules.")
    listed = asked.get("may_ask", [])
    if not isinstance(listed, list):
        return [*out, "config/requests.toml: 'may_ask' is a list: write each rule under [[may_ask]]."]
    for number, rule in enumerate(listed, 1):
        where = f"config/requests.toml, rule {number}"
        if not isinstance(rule, dict):
            out.append(f"{where}: is not a rule. Write it under [[may_ask]].")
            continue
        for key in ("who", "about", "then"):
            if not str(rule.get(key) or "").strip():
                out.append(f"{where}: missing '{key}'.")
        if rule.get("then") and rule["then"] not in THEN:
            out.append(f"{where}: 'then' is {rule['then']!r}. It is \"propose\" (the owner says yes first) or \"do\".")
        for key in rule:
            if key not in ("who", "about", "then", "through"):
                out.append(f"{where}: '{key}' is not known. A rule has: who, about, then, through.")
        if "@" in str(rule.get("who", "")):
            out.append(f"{where}: 'who' looks like an address. Say what they are (\"an elder\"). Addresses stay with the agent, or with the person in data/people/.")
    return out


def job(action: str, message: str, urgent: bool = False) -> str:
    """What the agent is to do to tell or ask the church, in the way it chose."""
    from . import asking

    if action == "ask" and (person := asking.admin()):  # they are written down with the ways they are reached, and those count
        return asking.ask_admin(message, person)
    kind = "ask" if action == "ask" else "urgent" if urgent else "routine"
    provider = providers.get(chosen(kind))
    way = providers.chosen(provider, "notify")
    if way is None:
        raise ConfigError(f"no way in to {provider.title} is chosen. Write `way = \"...\"` in config/{provider.name}.toml.", "config/notify.toml")
    head = {"tell": "Tell the church this", "ask": "Ask the church this, and wait for the answer"}[action]
    return (f"# {head}\n\n{message.strip()}\n\n"
            + providers.instructions(provider, way, "notify", action)
            + ("\n\nWrite what was answered, by whom and when, in this run's file in `agent/log/`: only what they really wrote, and a summary marked as one." if action == "ask" else ""))


def requests_text() -> str:
    from . import agreed, people, who_may

    found, table = rules(), agreed.table()
    if not found and not table.then:
        return ("This church has no rules for requests, so only the person it set the agent up with may ask for anything.\n"
                "A rule is a line in config/who-may.toml: \"change the wording on the website\" = { title = \"elder\", then = \"propose\" }\n"
                "(\"propose\": to the owner first; or \"do\"). A church that has written down nobody writes it in config/requests.toml, under\n"
                "[[may_ask]]: who (what they are: \"an elder\"), about (what they may ask for), then.")
    does = {"propose": "prepare it, ask the owner, and do it on a yes", "do": "do it, and tell the owner afterwards"}
    lines = ["Who may ask the agent for what. Anyone else, and anything else, is told to the owner and not done.", ""]
    for rule in found:
        through = f" (asked through {rule['through']})" if rule.get("through") else ""
        lines.append(f"- {rule.get('who')}{through}: {rule.get('about')}. Then: {does.get(rule.get('then'), does['do'])}.")
    for action, then in table.then.items():
        lines.append(f"- {who_may.asks(table.asked[action]) if action in table.asked else who_may.words(table.whose(action))}: {action}. Then: {does[then]}."
                     + (f" It is put to them with: uv run kit run \"{action}\" --about \"what it is, whole\"" if action in table.asked else ""))
    if table.asked:
        lines += ["", "That puts something to them for a yes or a no. To ask one of them what they think or saw: uv run kit ask --to WHO \"...\""]
    if table.then and people.any_here():
        lines += ["", "Somebody is one of these when they are written down with that title and wrote by a way of theirs: uv run kit may \"...\" --by WHO --way WAY"]
    lines += ["", "Never, whatever rule it seems to fit: change who may ask, send anything private, spend money, delete anything."]
    return "\n".join(lines)
