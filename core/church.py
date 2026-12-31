"""A church's folder: where it is, what's in it, and its records. One of these is made for each command, and reads each file once."""

from __future__ import annotations

import functools
import json
import os
import re
import secrets
from collections.abc import Iterator
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from . import SPEC, Refused, clock, files, locks, shapes
from .shapes import Broken

FOLDERS = {"sermon": "data/sermons", "service": "data/services", "saved-order": "data/saved-orders", "song": "data/songs",
           "clip": "data/clips", "person": "data/people"}
WITHOUT_UUID = ("saved-order", "person", "church")
OWN_FILES = {"sermon.picture": ("data/pictures", "pictures/"), "sermon.transcript": ("data/transcripts", "")}  # and what the record says before the name
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
CHURCHKIT = {"id": "churchkit", "provider": "churchkit"}  # it's set up without a file


def once(make):
    """Remembers what a method said for as long as this church is held, which is one command."""
    @functools.wraps(make)
    def held(self, *given):
        key = (make.__name__, *given)
        if key not in self.known:
            self.known[key] = make(self, *given)
        return self.known[key]
    return held


def links_to(held: dict, name: str) -> bool:
    return name in FOLDERS and shapes.whole(held).get("x-refers-to") == ["record"]


def find(given: str | None) -> Path:
    """The church's folder: the one that was named, or the one that the command is run in."""
    begin = Path(given).expanduser().resolve() if given else Path.cwd()
    for folder in [begin] if given else [begin, *begin.parents]:
        if (folder / "config" / "church.yaml").is_file():
            return folder
    raise Refused(f"There's no church in {begin}: it has no file config/church.yaml. "
                  + ("Check the path after --church." if given else "Go to the church's folder, or name it with --church FOLDER."))


class Church:
    def __init__(self, root: Path):
        self.root = root
        self._records: dict[str, dict] = {}
        self.known: dict = {}

    # Files ----------------------------------------------------------------------------
    def path(self, name: str) -> Path:
        return self.root / name

    def shown(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix() if path.is_relative_to(self.root) else str(path)

    def read(self, name: str):
        return shapes.read_file(self.path(name), name)

    def problems(self, shape, value) -> list[str]:
        return shapes.problems(shape, value)

    def must_fit(self, shape, value, path: Path) -> None:
        if wrong := self.problems(shape, value):
            raise AssertionError(f"{path.name} wouldn't fit its schema: {wrong[0]}")

    def write(self, name: str, shape: str, value) -> None:
        """Writes one of ChurchKit's own files. It's held to its schema first."""
        self.must_fit(shape, value, self.path(name))
        files.write_json(self.path(name), value)

    def lock(self, what: str) -> locks.Lock:
        return locks.wait(self.path("work/locks/church"), what)

    # What the church has written --------------------------------------------------------
    def config(self, name: str, shape: str) -> dict:
        """A file that a church writes. If something in it is wrong, it isn't used."""
        held = self.read(name)
        if wrong := self.problems(shape, held):
            raise Broken(name, wrong[0])
        stem = Path(name).stem if Path(name).name != "provider.yaml" else Path(name).parent.name
        said = held.get("id" if shape == "configured-provider" else "name", stem) if shape not in ("church-settings", "flow") else stem
        if said != stem:
            raise Broken(name, f"it's called {stem}, and the name in it is {said}. They have to be the same")
        return held

    @functools.cached_property
    def settings(self) -> dict:
        return self.config("config/church.yaml", "church-settings")

    def optional(self, name: str, shape: str) -> dict:
        return self.config(name, shape) if self.path(name).exists() else {}

    @functools.cached_property
    def zone(self) -> ZoneInfo:
        try:
            return ZoneInfo(self.settings["time_zone"])
        except (ZoneInfoNotFoundError, ValueError) as err:
            raise Broken("config/church.yaml", f"there's no time zone {self.settings['time_zone']}. It's a name like America/Chicago") from err

    def today(self) -> date:
        return clock.now().astimezone(self.zone).date()

    def local(self, moment) -> str:
        return moment.astimezone(self.zone).replace(microsecond=0).isoformat()

    @functools.cached_property
    def computer(self) -> str:
        """What this computer is called here. A folder that isn't on its list is a copy."""
        path = Path.home() / ".churchkit" / "computer.json"
        try:
            folders = json.loads(path.read_text(encoding="utf-8"))["folders"] if path.exists() else {}
        except (ValueError, KeyError) as err:
            raise Broken(path, "it isn't JSON with `folders`") from err
        return next((name for f, name in folders.items() if Path(f).expanduser().resolve() == self.root), "copy")

    def flow_names(self) -> list[str]:
        return sorted(p.stem for p in self.path("flows").glob("*.yaml"))

    @once
    def flow(self, name: str) -> dict:
        if not self.path(f"flows/{name}.yaml").exists():
            raise Refused(f"There's no flow {name}. " + (f"There are: {', '.join(self.flow_names())}." if self.flow_names() else "This church has none yet."))
        return self.config(f"flows/{name}.yaml", "flow")

    @once
    def configured(self, provider: str) -> dict:
        """A provider that this church has set up. ChurchKit itself always is."""
        name = f"config/providers/{provider}.yaml"
        if not self.path(name).exists():
            if provider == "churchkit":
                return CHURCHKIT
            raise Refused(f"No provider is set up as {provider}. It would be in {name}.")
        return self.config(name, "configured-provider")

    @once
    def provider(self, name: str) -> dict:
        """What a provider says about itself: one of the church's own, or one that comes with ChurchKit."""
        if self.path(f"custom/providers/{name}/provider.yaml").exists():
            return self.config(f"custom/providers/{name}/provider.yaml", "provider")
        if (SPEC / "providers" / f"{name}.yaml").exists():
            return shapes.read_file(SPEC / "providers" / f"{name}.yaml")
        raise Refused(f"There's no provider {name}, neither in ChurchKit nor in custom/providers/.")

    # Kinds and fields -------------------------------------------------------------------
    @once
    def own_kind(self, name: str) -> dict | None:
        path = f"custom/kinds/{name}.yaml"
        return self.config(path, "own-kind") if self.path(path).exists() else None

    def kinds(self) -> list[str]:
        return [*FOLDERS, "church", *sorted(p.stem for p in self.path("custom/kinds").glob("*.yaml"))]

    @once
    def shape(self, kind: str) -> dict:
        """The schema of one kind of record, with the fields that the church added."""
        if kind in FOLDERS or kind == "church":
            held = shapes.schema(kind)
            own = {}
            for p in sorted(self.path("custom/fields").glob("*.yaml")):
                field = self.config(self.shown(p), "own-field")
                if field["kind"] == kind:
                    own[field["name"]] = field["shape"]
            return {**held, "properties": {**held["properties"], "own": {**held["properties"]["own"], "properties": own, "additionalProperties": False}}}
        if (own := self.own_kind(kind)) is None:
            raise Refused(f"There's no kind of record {kind}. There are: {', '.join(self.kinds())}.")
        given = shapes.schema("sermon")["properties"]
        return {"type": "object", "additionalProperties": False, "required": ["id", "type", *own["needs"]],
                "properties": {"id": given["id"], "type": {"const": kind}, **own["fields"], "sources": given["sources"]}}

    def stays_here(self, kind: str) -> bool:
        """Whether records of this kind are kept only on this computer."""
        return (self.own_kind(kind) or {}).get("kept") == "computer" if kind not in FOLDERS and re.fullmatch(r"[a-z][a-z0-9-]*", kind) else False

    def link(self, kind: str, field: str) -> bool:
        """Whether a field of this kind holds the id of another record, like a clip's `sermon`."""
        return links_to(self.shape(kind)["properties"].get(field, {}), field)

    def shape_of(self, kind: str, path: list[str]) -> dict | None:
        """What a field looks like, or None if there's no such field. A name goes on behind a link, like `clip.sermon.title`."""
        held = self.shape(kind)
        for n, part in enumerate(path, 1):
            if (held := shapes.step_in(held, part)) is None:
                return None
            if n < len(path) and links_to(held, part):
                return self.shape_of(part, path[n:])
        return held

    def field(self, name: str) -> dict | None:
        """The same by its whole name, like `sermon.passage`. `church.` stands for the settings and the record."""
        kind, *path = name.split(".")
        if kind == "church" and path and (held := shapes.step_in({**shapes.schema("church-settings"), "additionalProperties": None}, path[0])):
            for part in path[1:]:
                held = shapes.step_in(held, part) if held else None
            return held
        return self.shape_of(kind, path) if kind in self.kinds() else None

    # Records ------------------------------------------------------------------------------
    def record_file(self, ref: str) -> str:
        kind, _, which = ref.partition("/")
        if kind == "church":
            return "data/church.json"
        if kind in FOLDERS:
            return f"{FOLDERS[kind]}/{which}.json"
        return f"private/{kind}/{which}.json" if self.stays_here(kind) else f"data/own/{kind}/{which}.json"

    def record(self, ref: str) -> dict:
        if ref not in self._records:
            name = self.record_file(ref)
            if not self.path(name).exists():
                if ref == "church/church":
                    return {"id": "church", "type": "church"}
                raise Broken(name, "it isn't there")
            held = self.read(name)
            if not isinstance(held, dict) or held.get("id") != ref.partition("/")[2]:
                raise Broken(name, "it isn't a record with the id that its name says")
            self._records[ref] = held
        return self._records[ref]

    def keep(self, ref: str, record: dict) -> None:
        files.write_json(self.path(self.record_file(ref)), record)
        self._records[ref] = record

    def records(self, kind: str) -> Iterator[tuple[str, dict]]:
        """Every record of a kind that can be read."""
        if kind == "church":
            yield "church/church", self.record("church/church")
            return
        for p in sorted(self.path(self.record_file(f"{kind}/x")).parent.glob("*.json")):
            try:
                yield f"{kind}/{p.stem}", self.record(f"{kind}/{p.stem}")
            except Broken:
                continue

    def called(self, ref: str) -> str:
        """What to call a record when talking to people: its title and its day."""
        try:
            held = self.record(ref)
        except Broken:
            return f"a {ref.partition('/')[0]} whose file can't be read"
        kind = ref.partition("/")[0]
        if kind == "church":
            return self.settings["name"]
        title = held.get("title") or held.get("name")
        day = held.get("date")
        if day:
            d = date.fromisoformat(day)
            day = f"{d:%B} {d.day}" + (f", {d.year}" if d.year != self.today().year else "")
        return ", ".join(filter(None, [title or (f"The {kind}" if day else f"A {kind} without a name"), day]))[:300]

    def day_of(self, ref: str | None) -> str:
        """For what comes first: the newest does. A run that has no record yet is about something new."""
        if ref is None:
            return "9999"
        try:
            held = self.record(ref)
        except Broken:
            return ""
        for kind in FOLDERS:
            if not held.get("date") and held.get(kind) and self.link(ref.partition("/")[0], kind):
                return self.day_of(f"{kind}/{held[kind]}")
        return held.get("date", "")

    def look_up(self, said: str, kind: str | None = None) -> list[str]:
        """The records that someone means by `sermon/2026-03-08`, `sermon/6f1c`, `sermon/today` or a title."""
        first, slash, which = said.partition("/")
        if slash and first in self.kinds():
            kind = first
        elif kind:
            which = said
        else:
            raise Refused(f"`{said}` doesn't say what kind of record it is. Write it like sermon/2026-03-08.")
        if kind == "church":
            return ["church/church"]
        held = list(self.records(kind))
        if day := self.day_meant(which):
            return [r for r, v in held if v.get("date") == day]
        if which == "latest":
            past = [(v["date"], r) for r, v in held if v.get("date") and v["date"] <= self.today().isoformat()]
            return [r for d, r in past if d == max(past)[0]]
        if exact := [r for r, _ in held if r == f"{kind}/{which}"]:
            return exact
        titled = [r for r, v in held if (v.get("title") or v.get("name") or "").casefold() == which.casefold()]
        return titled or [r for r, _ in held if len(which) >= 4 and r.partition("/")[2].startswith(which.lower())]

    def day_meant(self, which: str) -> str | None:
        """The day that `2026-03-08`, `today` or `next-sunday` stands for."""
        today = self.today()
        if which == "today":
            return today.isoformat()
        if (k := re.fullmatch(r"(next|last)-([a-z]+)", which)) and k[2] in DAYS:
            away = (DAYS.index(k[2]) - today.weekday()) % 7 or 7
            return (today + timedelta(days=away if k[1] == "next" else (away % 7) - 7)).isoformat()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", which):
            try:
                return date.fromisoformat(which).isoformat()
            except ValueError as err:
                raise Refused(f"There's no day {which}.") from err
        return None

    def one(self, said: str, kind: str | None = None) -> str:
        """The one record that someone means. If several fit, they're listed, and nothing is done."""
        found = self.look_up(said, kind)
        if len(found) == 1:
            return found[0]
        if found:
            raise Refused(f"{len(found)} records fit `{said}`. Say which one, by its id:\n" + "\n".join(f"- {r} ({self.called(r)})" for r in found[:20]))
        raise Refused(f"There's no record that fits `{said}`. `churchkit record find {(kind or said.partition('/')[0])}` lists what's there.")

    # Codes and people -----------------------------------------------------------------------
    def new_code(self) -> str:
        """A short code that nothing else has: a run, a worker, a question, an entry in the outbox."""
        while True:
            code = secrets.token_hex(2)
            places = [f"{top}/{part}/{code}.json" for top in ("data", "private") for part in ("runs", "questions", "outbox")]
            if not any(self.path(p).exists() for p in [*places, f"work/workers/{code}", f"work/agent-tasks/{code}"]):
                return code

    def owner(self) -> str:
        """The one who writes in the agent's own chat."""
        found = [r for r, v in self.records("person") if v.get("owner")]
        if len(found) != 1:
            raise Refused(f"{'Nobody' if not found else 'More than one person'} is written down as the owner, the one who writes in the agent's own chat. "
                          "Exactly one record in data/people/ has `\"owner\": true`.")
        return "person." + found[0].partition("/")[2]


def processors() -> int:
    """How many this computer has for us. In a container, it's the container's own limit that counts."""
    count = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    try:
        most, every = Path("/sys/fs/cgroup/cpu.max").read_text(encoding="ascii").split()
        return count if most == "max" else max(1, min(count, int(most) // int(every)))
    except (OSError, ValueError):
        return count
