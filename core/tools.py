"""Tools and providers: the contract, the settings that count, and which fields a step is about."""

from __future__ import annotations

import functools
import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType

from . import START, Refused, clock, log, shapes
from .church import Church

ALL = ("instructions", "late")  # settings that every tool with a task, or that sends, has


@functools.cache
def on_the_list() -> dict[str, dict]:
    return {t["name"]: t for group in shapes.listed("tools")["groups"] for t in group["tools"]}


class Tool:
    """One tool of one configured provider, like `whisper.transcribe`."""

    def __init__(self, church: Church, name: str):
        self.church, self.name = church, name
        self.id, _, self.what = name.partition(".")
        self.set_up = church.configured(self.id)
        self.provider = church.provider(self.set_up["provider"])
        self.offer = self.provider["tools"].get(self.what)
        if self.offer is None:
            raise Refused(f"{self.id} is {self.provider['title']}, and that has no tool {self.what}. It has: {', '.join(self.provider['tools'])}.")
        ours = on_the_list().get(self.what)
        if ours and "contract" in self.offer:
            raise Refused(f"custom/providers/{self.provider['name']}/provider.yaml brings a contract for {self.what}, and that name is on ChurchKit's list. "
                          "Take the contract out, or give the tool another name.")
        if not ours and "contract" not in self.offer:
            raise Refused(f"custom/providers/{self.provider['name']}/provider.yaml has no contract for {self.what}, and ChurchKit has no tool with that name.")
        self.contract = ours or self.offer["contract"]
        if self.contract["name"] != self.what:
            raise Refused(f"The contract of {name} says that its name is {self.contract['name']}. The two have to be the same.")

    # Settings ---------------------------------------------------------------------------
    def shapes(self) -> dict:
        known = {**self.contract.get("settings", {}), **self.provider.get("settings", {}), **self.offer.get("settings", {})}
        return {**known, **{n: {} for n in ALL if n not in known}}

    def settings(self, step: dict | None = None) -> dict[str, tuple[object, str]]:
        """Every setting that counts, and where it comes from. The closest one wins, and a table is filled in line by line."""
        layers = [({n: s["default"] for n, s in self.shapes().items() if "default" in s}, "what ChurchKit comes with"),
                  (self.set_up.get("settings", {}), "the provider"),
                  (self.set_up.get("computers", {}).get(self.church.computer, {}), "the provider, for this computer"),
                  (self.set_up.get("tools", {}).get(self.what, {}), "the provider, for this tool"),
                  (step or {}, "the step")]
        out: dict[str, tuple[object, str]] = {}
        for layer, source in layers:
            for name, held in layer.items():
                if name in self.shapes():
                    both = isinstance(held, dict) and name in out and isinstance(out[name][0], dict)
                    out[name] = ({**out[name][0], **held} if both else held, source)
        return out

    def setting_problems(self, step: dict) -> list[str]:
        out, known = [], self.shapes()
        for name, held in step.items():
            if name not in known:
                out.append(f"{self.name} has no setting {name}. It has: {', '.join(known)}")
            elif wrong := self.church.problems(known[name], held):
                out.append(f"the setting {name}: {wrong[0]}")
        given = self.settings(step)
        must = [*self.contract.get("must_set", []), *self.provider.get("must_set", [])]
        return out + [f"the setting {n} has to be given" for n in must if n not in given]

    # Which record, and which fields -----------------------------------------------------------
    def kind_in(self, flow_kind: str) -> str | None:
        """The kind that a step with this tool works on: the flow's own, or one whose records belong to it. None if it can't."""
        kinds = self.contract.get("works_on", [])
        if flow_kind in kinds or "any" in kinds or not kinds and (self.contract.get("begins") in (None, flow_kind) or flow_kind == "church"):
            return flow_kind
        if flow_kind == "church" and self.contract.get("begins") and not self.contract.get("needs"):
            return flow_kind
        return next((k for k in kinds if k not in ("any", "church") and self.church.link(k, flow_kind)), None)

    def names(self, part: str, kind: str, settings: dict) -> list[str]:
        """The fields under one heading of the contract, by their whole names, for a step on this kind of record."""
        return [n for one in self.contract.get(part, []) for n in self.spread(one, kind, settings)]

    def spread(self, name: str, kind: str, settings: dict) -> list[str]:
        first = name.partition(".")[0]
        if first == "new" or first in self.church.kinds() and first not in (kind, "church"):
            return []
        out = [re.sub(r"^record\.", f"{kind}.", name).replace(".this", f".{self.name}")]
        for key in re.findall(r"\{(\w+)\}", name):
            given = settings.get(key)
            out = [n.replace("{" + key + "}", v) for n in out for v in (given if isinstance(given, list) else [given]) if v]
        return out

    def made_from(self, kind: str, settings: dict) -> list[str]:
        """What makes its work out of date if it changes."""
        out = []
        for name in self.contract.get("remade_with", self.contract.get("needs", [])):
            if name == "named":
                out += [v for v in _texts(settings) if v.startswith(f"{kind}.") and self.church.field(v)]
            else:
                out += self.spread(name, kind, settings) if "." in name or "{" in name else [name]
        return list(dict.fromkeys(out))

    # Its code -------------------------------------------------------------------------------
    @property
    def own(self) -> bool:
        """Whether the church built it."""
        return self.church.path(f"custom/providers/{self.provider['name']}/provider.yaml").exists()

    def file(self, name: str = "") -> Path:
        return self.church.path(f"custom/providers/{self.provider['name']}/{name or self.what}.py")

    def not_built(self) -> str | None:
        """What this tool takes that the program can't do yet."""
        if self.contract.get("sends"):
            return "it sends something, and sending isn't built yet"
        if self.offer["done_by"] != "code":
            return "it takes the agent or a person, and only steps that are all code are built yet"
        if self.contract.get("provider_does"):
            return "ChurchKit does part of it itself, and that part isn't built yet"
        return None if self.file().exists() else f"there's no {self.church.shown(self.file())}" if self.own else "its code isn't built yet"

    def missing(self) -> list[str]:
        """The programs it needs that aren't on this computer."""
        return [i["name"] for i in self.offer.get("installed", []) if not i.get("gets_itself") and not shutil.which(i["name"])]


def _texts(held) -> list[str]:
    if isinstance(held, str):
        return [held]
    return [t for v in (held.values() if isinstance(held, dict) else held if isinstance(held, list) else []) for t in _texts(v)]


def load(path: Path) -> ModuleType:
    """The church's own code, or ChurchKit's. What's next to it can be imported."""
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(f"tool_{re.sub(r'[^a-z0-9]', '_', path.stem)}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# How a provider is doing ----------------------------------------------------------------------
def state_file(church: Church, provider: str) -> str:
    return f"data/providers/{church.computer}/{provider}.json"


def doing(church: Church, provider: str) -> dict:
    name = state_file(church, provider)
    return church.read(name) if church.path(name).exists() else {"id": provider, "state": "new"}


def note(church: Church, provider: str, works: bool, why: str = "", checked: bool = False) -> None:
    """Writes down that a provider works, or that it doesn't. The log hears about it when that changes."""
    held, now = doing(church, provider), clock.stamp()
    new = {k: v for k, v in held.items() if k != "why"} | {"state": "works" if works else "broken", "computer": church.computer}
    new |= {"last_worked": now} if works else {"why": why[:1000]}
    if checked or not works:
        new["last_check"] = now
    if held["state"] == new["state"] and held.get("why") == new.get("why") and not checked:
        return  # nothing new, and a file that changes with each step would only be in the way
    if works and held["state"] == "broken" or not works and held["state"] != "broken":
        log.add(church, f"provider/{provider}", "works-again" if works else "broke", "churchkit", words=why or None)
    church.write(state_file(church, provider), "provider-state", new)


def check(church: Church, providers: list[str]) -> None:
    """Looks whether these work, as far as their own code can tell in seconds. Each one has ten."""
    running = {}
    for p in dict.fromkeys(providers):
        held = church.provider(church.configured(p)["provider"])
        if held["check"]["done_by"] == "code" and church.path(f"custom/providers/{held['name']}/check.py").exists():
            running[p] = subprocess.Popen([*START, "--check-provider", str(church.root), p], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                          stdin=subprocess.DEVNULL, text=True, encoding="utf-8")
    until = clock.real() + 10
    for p, program in running.items():
        try:
            said = program.communicate(timeout=max(0.1, until - clock.real()))[0].strip().splitlines()
            why = said[-1] if said else "Its check ended without an answer"
        except subprocess.TimeoutExpired:
            program.kill()
            program.communicate()
            why = "Its check took longer than ten seconds"
        note(church, p, why == "works", "" if why == "works" else why, checked=True)


