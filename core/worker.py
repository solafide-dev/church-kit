"""A worker: one program that does one tool in the background, puts what came out in its folder, saves it, and ends."""

from __future__ import annotations

import contextlib
import functools
import os
import re
import subprocess
import sys
import threading
import time
import traceback
from datetime import timedelta
from pathlib import Path

from . import Refused, clock, faults, fields, files, locks, runs, shapes, tools, workers
from .church import Church, find

FAR = (ConnectionError, TimeoutError)  # and what the web, the mail and the sockets make of them


class Ending(Exception):
    """A tool says how it ends, with a sentence that a person understands."""
    state, problem = "failed", ""

    def __init__(self, words: str = "", choices: list[str] | None = None):
        super().__init__(words)
        self.words, self.choices = words or "The tool didn't say why", choices


class NotYet(Ending):
    state = "not-yet"


class Ask(Ending):
    state = "asks"


class ProviderDown(Ending):
    problem = "provider"


class Refusal(Ending):
    problem = "refused"


class NotClear(Ending):
    problem = "not-clear"


class Unusable(Ending):
    problem = "unusable"


class BadData(Ending):
    problem = "data"


class Wrong(Ending):
    """What came out doesn't fit the contract, or the code has a bug."""
    problem = "own"


class Work:
    """What the code of a tool gets."""
    NotYet, Ask, ProviderDown, Refused = NotYet, Ask, ProviderDown, Refusal
    NotClear, Unusable, BadData = NotClear, Unusable, BadData

    def __init__(self, church: Church, tool: tools.Tool, todo: dict, folder: Path, say):
        self._church, self._tool, self._say = church, tool, say
        self._ref, self._kind = todo.get("record"), (todo.get("record") or f"{tool.contract.get('begins')}/").partition("/")[0]
        self.settings: dict = todo["settings"]
        self.folder = folder
        self.data, self.notes = {}, []
        for part in ("needs", "uses"):
            for written in tool.contract.get(part, []):
                for name in tool.spread(written, self._kind, self.settings):
                    if name in todo["data"]:
                        one = todo["data"][name]
                        held = str(church.path(one["file"])) if "file" in one else one["value"]
                        self.data[name] = held
                        if "{" not in written:
                            self.data[written] = held
        self.church, self.look = church.settings, church.path("design")
        self.resources = church.path(f"resources/{tool.provider['name']}")
        self.handed_on, self.wanted, self.answer, self.begun_before = todo.get("handed_on", {}), todo.get("wanted", []), todo.get("answer"), todo.get("begun_before")
        self.before = todo.get("before")
        if self.before:
            self.before = {**self.before, "file": str(church.path(self.before["file"])), "source_files": [str(church.path(f)) for f in self.before.get("source_files", [])]}

    def read(self, what: str):
        """What else the contract names under `reads`."""
        if what not in self._tool.contract.get("reads", []):
            raise Wrong(f"It reads `{what}`, and its contract doesn't say so")
        return fields.reads(self._church, what, self._tool.provider["name"])

    def progress(self, percent: float | None = None, doing: str = "") -> None:
        """What it's doing right now. It also shows that it isn't stuck."""
        self._say(percent, doing)

    def log(self, text: str) -> None:
        print(text, flush=True)

    def note(self, text: str, field: str | None = None) -> None:
        """Something a person should know."""
        name = next(iter(self._tool.spread(field, self._kind, self.settings)), None) if field else None
        self.notes.append({"words": str(text)[:2000], **({"field": name} if name else {})})

    def use(self, tool: str, **settings):
        """Uses another tool. Its settings come from the church's own file for that provider, and what's given here."""
        other = tools.Tool(self._church, tool if "." in tool else f"{self._tool.id}.{tool}")
        if other.what not in self._tool.offer.get("uses_tools", []):
            raise Wrong(f"It uses {other.name}, and its provider doesn't say so under `uses_tools`")
        if why := other.not_built():
            raise Wrong(f"It uses {other.name}: {why}")
        data = {}
        for name in [*other.names("needs", self._kind, settings), *other.names("uses", self._kind, settings)]:
            if fields.lacks(self._church, self._ref, name) is None:
                there = fields.file_of(self._church, self._ref, name)
                data[name] = {"file": self._church.shown(there)} if there else {"value": fields.value(self._church, self._ref, name)}
        todo = {"settings": {n: v for n, (v, _) in other.settings(settings).items()}, "data": data, **({"record": self._ref} if self._ref else {})}
        return tools.load(other.file()).run(Work(self._church, other, todo, self.folder, self._say))

    def _not_built(self, *_, **__):
        raise Wrong("It sends something, and sending isn't built yet")

    send = mail = git = begun = _not_built


# What came out ---------------------------------------------------------------------------------
def result_of(church: Church, tool: tools.Tool, work: Work, said) -> dict:
    """Holds what a tool handed back to its contract, and puts it in the form of a result."""
    kind, out, contract = work._kind, {}, tool.contract
    parts = {p: tool.names(p, kind, work.settings) for p in ("gives", "may_give", "changes", "adds")} if work._ref else {}
    allowed = [f for held in parts.values() for f in held]
    if contract.get("begins") and (isinstance(said, list) or not work._ref):
        return {"begins": [_new_record(church, contract["begins"], one, work) for one in said or []]}
    if not isinstance(said or {}, dict):
        raise Wrong(f"It handed back {type(said).__name__}, and not a table with the fields of its contract")
    for name, held in (said or {}).items():
        full = tool.spread(name, kind, work.settings)[:1] or [name]
        if name in contract.get("returns", {}):
            out.setdefault("returns", {})[name] = held
        elif full[0] not in allowed:
            raise Wrong(f"It handed back {name}, and its contract doesn't have that")
        elif held is None and full[0] in parts["may_give"]:
            out.setdefault("not_found", []).append(full[0])
        elif held is not None:
            out.setdefault("gives", {})[full[0]] = _checked(church, full[0], held, work, full[0] in parts["adds"])
    if missing := [f for f in parts.get("gives", []) if f not in out.get("gives", {})]:
        raise Wrong(f"It didn't make {missing[0]}, which its contract always gives")
    if contract.get("begins"):
        out["begins"] = []
    return out


def _new_record(church: Church, kind: str, one: dict, work: Work) -> dict:
    given = {n.removeprefix("new.").removeprefix("record."): v for n, v in one.get("fields", one).items() if n != "id_there" and v is not None}
    given = {n: _checked(church, f"{kind}.{n}", v, work) for n, v in given.items()}
    link = (work._ref or "/").partition("/")
    whole = {"id": "x", "type": kind, **({link[0]: link[2]} if link[2] and church.link(kind, link[0]) else {}), **given}
    if wrong := church.problems(church.shape(kind), whole):
        raise Wrong(f"It found a {kind} that can't begin like that: {wrong[0]}")
    return {"fields": given, **({"id_there": str(one["id_there"])} if one.get("id_there") else {})}


def _checked(church: Church, name: str, held, work: Work, adds: bool = False):
    """One field, held to its schema. If it has a file, that's in the worker's folder."""
    shape = church.field(name) or {}
    if isinstance(held, (str, Path)) and "file" in shape.get("properties", {}):
        held = {"file": str(held)}
    if isinstance(held, dict) and "file" in held and "x-kept" in shape:
        file = work.folder / held["file"]
        if not file.is_file() or not file.resolve().is_relative_to(work.folder.resolve()):
            raise Wrong(f"It says that {name} is in {held['file']}, and that isn't in its folder")
        held = {**held, "file": file.resolve().relative_to(work.folder.resolve()).as_posix()}
        if "fingerprint" in shape["properties"]:
            held.setdefault("fingerprint", files.mark_file(file))
        if name == "sermon.transcript" and (wrong := church.problems("transcript", shapes.read_file(file))):
            raise Wrong(f"The transcript doesn't fit: {wrong[0]}")
    if adds and not isinstance(held, list):
        held = [held]
    if wrong := church.problems(shape, held):
        raise Wrong(f"{name}: {wrong[0]}")
    return held


# Running it ---------------------------------------------------------------------------------------
class Worker:
    def __init__(self, root: Path, code: str, lock: locks.Lock):
        self.church, self.code, self.lock = Church(root), code, lock
        self.status = workers.status(self.church, code)
        self.todo = self.church.read(f"work/workers/{code}/step.json")
        self.folder = self.church.path(f"work/workers/{code}")
        self.quiet, self.wrote, self.guard = 0.0, 0.0, threading.Lock()

    def say(self, **changes) -> None:
        """Writes the status. What's None is taken out."""
        with self.guard:
            self.status = {k: v for k, v in (self.status | changes).items() if v is not None}
            workers.write_status(self.church, self.status)
            self.wrote = time.monotonic()

    def progress(self, percent: float | None, doing: str) -> None:
        self.quiet = 0.0
        percent = None if percent is None else max(0, min(100, int(percent)))
        new = {"progress": percent, "doing": (doing or self.status.get("doing", ""))[:200] or None}
        if time.monotonic() - self.wrote >= 0.5 or percent == 100:
            self.say(**new)
        else:
            with self.guard:
                self.status = {k: v for k, v in (self.status | new).items() if v is not None}

    def beat(self) -> None:
        """Counts the seconds without progress. The time that the computer sleeps isn't in it."""
        count, before = 0, time.monotonic()
        while True:
            self.lock.say(f"{os.getpid()} {self.quiet:.1f} {count}")
            time.sleep(0.25)
            now = time.monotonic()
            self.quiet, before, count = self.quiet + min(now - before, 2), now, count + 1

    def run(self) -> None:
        threading.Thread(target=self.beat, daemon=True).start()
        try:
            with _into(self.folder / "log.txt", _secrets(self.church)), _children_hold(self.lock):
                self.work()
        except Exception as err:  # noqa: BLE001 - whatever it is, the step has to hear of it
            self.ended(_problem_of(err, None, self.church.root))
        lock = self.church.lock(f"the worker {self.code}")
        try:
            church = Church(self.church.root)
            runs.look_after(church, me=self.code)
        finally:
            lock.let_go()

    def ended(self, how: Ending) -> None:
        if how.state == "asks":
            asks = {"words": how.words[:2000], **({"choices": how.choices} if how.choices else {})}
            self.church.write(f"work/workers/{self.code}/result.json", "worker-result", {"worker": self.code, "asks": asks})
        self.say(state=how.state, problem=how.problem or None, why=how.words[:1000], looks_again=None, ended=clock.stamp(), progress=None, doing=None)

    def work(self) -> None:
        tool = tools.Tool(self.church, self.todo["tool"])
        while True:
            try:
                work = Work(self.church, tool, self.todo, self.folder / "files", self.progress)
                result = result_of(self.church, tool, work, tools.load(tool.file()).run(work))
            except BaseException as err:  # noqa: BLE001 - a tool can end in any way, sys.exit() too
                how = _problem_of(err, tool, self.church.root)
                if how.problem or how.state == "failed":
                    traceback.print_exc()
                if how.state == "not-yet" and (every := self.retry_every()):
                    if self.wait(clock.length(every), how.words):
                        continue
                elif self.tries_again(err, tool) and self.status["try"] < 3:
                    if self.wait(timedelta(0) if self.status["try"] == 1 else runs.HOUR, how.words):
                        self.say(**{"try": self.status["try"] + 1})
                        continue
                self.ended(how)
                return
            result = {"worker": self.code, **result, **({"notes": work.notes} if work.notes else {})}
            self.church.write(f"work/workers/{self.code}/result.json", "worker-result", result)
            self.say(state="done", progress=100, doing=None, looks_again=None, why=None, ended=clock.stamp())
            return

    def tries_again(self, err: BaseException, tool: tools.Tool) -> bool:
        return isinstance(err, FAR) and "no-connection" in tool.offer.get("try_again", [])

    def retry_every(self) -> str | None:
        """How often the step looks again, as the flow says now."""
        with contextlib.suppress(Refused, shapes.Broken, OSError):
            run = Church(self.church.root)
            flow = run.flow(runs.one(run, self.todo["run"])["flow"])
            return next((s.get("retry_every") for s in flow["steps"] if s["name"] == self.todo["step"]), None)
        return None

    def wait(self, long: timedelta, why: str) -> bool:
        """Waits until it's time to look again. False if nobody needs it anymore."""
        until, nudge = clock.now() + long, workers.nudge_of(self.church, self.code)
        nudge.unlink(missing_ok=True)
        self.say(state="waiting", looks_again=clock.stamp(until), why=why[:1000], progress=None, doing=None)
        while clock.now() < until and not nudge.exists():
            if not self.is_needed():
                return False
            clock.sleep(clock.TICK)
        nudge.unlink(missing_ok=True)
        self.quiet = 0.0
        self.say(state="working", looks_again=None, why=None)
        return self.is_needed()

    def is_needed(self) -> bool:
        """Whether the run still goes on, and this worker still has the step."""
        try:
            church = Church(self.church.root)
            run = runs.one(church, self.todo["run"])
        except (Refused, OSError):
            return False
        return run["state"] in ("running", "waiting") and any(self.code in held.get("codes", []) for _, _, held in runs.working(run))


def _problem_of(err: BaseException, tool: tools.Tool | None, root: Path) -> Ending:
    """How a tool ended, from what went wrong in it."""
    if isinstance(err, Ending):
        return err
    if isinstance(err, shapes.Broken):
        return BadData(str(err))
    if isinstance(err, Refused):
        return Wrong(str(err))
    if isinstance(err, FAR):
        return ProviderDown(f"{tool.id if tool else 'The provider'} can't be reached: {err or type(err).__name__}")
    how = Ending()
    if files.is_full(err):
        how.problem, how.words = "computer", "The disk is full. Make room on it, and the step is done then"
        return how
    if isinstance(err, FileNotFoundError) and any(f.name == "_execute_child" for f in traceback.extract_tb(err.__traceback__)):
        how.problem, how.words = "computer", f"The program {Path(str(err.filename)).name} isn't on this computer. Install it, and the step is done then"
        return how
    inside = tool and any(Path(f.filename).is_relative_to(tool.file().parent) for f in traceback.extract_tb(err.__traceback__))
    if tool and tool.own and (inside or isinstance(err, (SyntaxError, SystemExit, ImportError, AttributeError))):
        return Wrong(f"The church's own tool {tool.name} has a bug: {type(err).__name__}. It's in custom/providers/{tool.provider['name']}/, and the worker's log says where")
    fault = faults.keep(root, err, "a worker")
    how.problem, how.words = "churchkit", f"ChurchKit itself broke here ({fault['kind']} in {fault['where']}). It's kept as {fault['id']}"
    return how


# What it prints, and what it starts --------------------------------------------------------------------
def _secrets(church: Church) -> list[str]:
    """Everything that's in .env, or in the environment under a name that a provider uses for a key."""
    names, out = set(), []
    for p in [*church.path("custom/providers").glob("*/provider.yaml"), *church.path("config/providers").glob("*.yaml")]:
        with contextlib.suppress(shapes.Broken, AttributeError, TypeError):
            held = shapes.read_file(p)
            names |= {u["key"] for u in held.get("set_up", []) if "key" in u} | set(held.get("keys", {}).values())
    if church.path(".env").exists():
        for row in church.path(".env").read_text(encoding="utf-8", errors="replace").splitlines():
            if k := re.match(r"\s*(?:export\s+)?\w+\s*=\s*(['\"]?)(.*?)\1\s*$", row):
                out.append(k[2])
    return sorted((s for s in {*out, *(os.environ.get(n, "") for n in names)} if len(s) >= 6), key=len, reverse=True)


@contextlib.contextmanager
def _into(path: Path, hidden: list[str]):
    """Everything that's printed, by the tool or by a program it starts, goes to the log with its time, and without keys."""
    out, into = os.pipe()
    before = [os.dup(1), os.dup(2)]

    def copy_down() -> None:
        with os.fdopen(out, "rb") as said, path.open("a", encoding="utf-8") as log:
            for row in said:
                text = row.decode("utf-8", errors="replace").rstrip()
                for s in hidden:
                    text = text.replace(s, "[left out]")
                log.write(f"{clock.stamp()} {text}\n")
                log.flush()

    reader = threading.Thread(target=copy_down, daemon=True)
    reader.start()
    os.dup2(into, 1)
    os.dup2(into, 2)
    os.close(into)
    sys.stdout, sys.stderr = (os.fdopen(os.dup(n), "w", encoding="utf-8", buffering=1) for n in (1, 2))
    try:
        yield
    finally:
        sys.stdout.close()
        sys.stderr.close()
        for n, was in enumerate(before, 1):
            os.dup2(was, n)
            os.close(was)
        sys.stdout, sys.stderr = sys.__stdout__, sys.__stderr__
        reader.join(1)  # a program that it left behind may still have the other end


@contextlib.contextmanager
def _children_hold(lock: locks.Lock):
    """A program that the tool starts holds the worker's lock too. So nobody does the step again while that one still runs."""
    if os.name == "nt":
        yield  # there, a lock can't be handed on
        return
    fd, start = lock.handle.fileno(), subprocess.Popen.__init__
    os.set_inheritable(fd, True)

    @functools.wraps(start)
    def also(self, *given, **named):
        if named.get("close_fds", True):
            named["pass_fds"] = (*named.get("pass_fds", ()), fd)
        start(self, *given, **named)

    subprocess.Popen.__init__ = also
    try:
        yield
    finally:
        subprocess.Popen.__init__ = start
        os.set_inheritable(fd, False)


def main(root: str, code: str, lock: locks.Lock) -> None:
    """Whoever started this worker waits only for the lock. If its status says that somebody gave up on it, it ends."""
    if workers.status(Church(Path(root)), code)["state"] == "working":
        Worker(Path(root), code, lock).run()


def check(root: str, provider: str) -> None:
    """Runs a provider's own check, and prints `works` or what's wrong."""
    church = Church(find(root))
    set_up = church.configured(provider)
    held = church.provider(set_up["provider"])
    tool = next(iter(held["tools"]))
    try:
        work = Work(church, tools.Tool(church, f"{provider}.{tool}"), {"settings": {**{n: s["default"] for n, s in held.get("settings", {}).items() if "default" in s},
                    **set_up.get("settings", {}), **set_up.get("computers", {}).get(church.computer, {})}, "data": {}}, church.path("work"), lambda *_: None)
        with contextlib.redirect_stdout(sys.stderr):
            said = tools.load(church.path(f"custom/providers/{held['name']}/check.py")).run(work) or {}
        for name, one in held["check"].get("answers", {}).items():
            should = set_up.get("account") if one.get("is") == "account" else work.settings.get(one["is"][8:]) if one.get("is") else said.get(name)
            if said.get(name) is None or said[name] != should:
                print(f"Its check says that {name} is {said.get(name)}, and it should be {should}")
                return
        print("works")
    except Ending as err:
        print(err.words)
    except Exception as err:  # noqa: BLE001 - the check is the church's own code
        print(f"Its check has a bug: {type(err).__name__}. It's in custom/providers/{held['name']}/check.py")


