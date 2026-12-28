"""Where the kit itself falls over: kept on this machine, said in two lines, and named until it is reported or dropped.

An agent that meets a fault in the middle of a job goes round it and says nothing. So the kit catches it, keeps what a
report needs, and gives one command with nothing to fill in: `uv run kit report fault`. What is kept is in work/, which is
never saved, and holds no more than the command without what was typed after it, the kind of error, and the lines of the
kit's own code. What the error said is left out where it could be the church's. Whether anything is posted is the church's
one answer (kit.reports), and the finished text is read before it goes, as every report's is.
"""

from __future__ import annotations

import errno
import hashlib
import json
import re
import traceback
from pathlib import Path

from . import CUSTOM, KIT, WORK
from . import history, version

FOLDER = WORK / "_kit" / "faults"
OURS = ("kit", "tools", "providers", "checks")
# What a slip in the kit's own code raises. Of a tool's work, anything else (a program that failed, a site that did not
# answer) is told of as it is, and is no fault of the kit's.
SLIPS = (AttributeError, LookupError, TypeError, NameError, ArithmeticError, AssertionError, NotImplementedError, RecursionError, ImportError)


def _place(file: str) -> str:
    """Where in the kit a line of code is, or "" when it is not the kit's."""
    try:
        path = Path(file).resolve().relative_to(KIT)
    except ValueError:
        return ""
    return path.as_posix() if path.parts and path.parts[0] in OURS else ""


def _churchs(err: BaseException) -> str:
    """The church's own file that fell over, where it was that and not the kit: the last of either that was running."""
    for frame in reversed(traceback.extract_tb(err.__traceback__)):
        if _place(frame.filename):
            return ""
        path = Path(frame.filename).resolve()
        if path.is_relative_to(CUSTOM.resolve()):
            return f"custom/{path.relative_to(CUSTOM.resolve()).as_posix()}, line {frame.lineno}"
    return ""


def _command(given: list[str]) -> str:
    """What was typed, without what it was typed about: "kit do ... ... --again"."""
    from .cli import commands

    known = next(a for a in commands()._actions if a.dest == "command").choices
    out = [given[0] if given and given[0] in known else "..."] if given else []
    parts = next((a.choices for a in known[given[0]]._actions if isinstance(a.choices, dict)), {}) if out and out[0] != "..." else {}
    for n, word in enumerate(given[1:], 1):
        out.append(word if n == 1 and word in parts else re.match(r"--[a-z-]*", word)[0] if word.startswith("--") else "...")
    return " ".join(["uv run kit", *out])


def _said(err: BaseException) -> str:
    """What the error said, or "" where it may have something of the church's in it."""
    from . import cleaned

    text = " ".join(str(err).split())[:300]
    if not text:
        return ""
    try:
        done = cleaned.clean(text, cleaned.known(), weakness=True)
    except (Exception, SystemExit):
        return ""
    return "" if done.unsure or done.out else done.text


def _keep(err: BaseException, ran: str) -> dict:
    frames = [(place, f.lineno, f.name) for f in traceback.extract_tb(err.__traceback__) if (place := _place(f.filename))]
    kind = type(err).__name__
    name = hashlib.sha256(json.dumps([version.current(), kind, [(p, n) for p, _, n in frames[-3:]]]).encode()).hexdigest()[:8]
    path = FOLDER / f"{name}.json"
    held = _read(path) or {"id": name, "version": version.current(), "ran": ran, "kind": kind, "said": _said(err), "at": history.now(), "times": 0,
                           "lines": [f'  File "{p}", line {n}, in {f}' for p, n, f in frames[-8:]], "where": f"{frames[-1][0]}, {frames[-1][2]}" if frames else ""}
    held["times"] += 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(held, ensure_ascii=False, indent=1), encoding="utf-8")
    return held


def _read(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _about(fault: dict) -> dict | None:
    """The report of a fault, once there is one."""
    from . import reports

    return next((r for r in reversed(reports.every()) if r.get("of") == fault["id"]), None)


def waiting() -> list[dict]:
    """The faults of this version that are neither reported nor dropped, the newest last."""
    found = [f for p in FOLDER.glob("*.json") if (f := _read(p)) and f.get("version") == version.current() and not f.get("dropped")] if FOLDER.is_dir() else []
    return sorted((f for f in found if (_about(f) or {}).get("state") != "posted"), key=lambda f: f["at"])


def fell_over(err: BaseException, given: list[str]) -> list[str]:
    """What is said in place of the page of code that Python prints."""
    if isinstance(err, OSError) and err.errno == errno.ENOSPC:
        return ["The disk of this machine is full, so that was not done. Make room, and run it again."]
    if own := _churchs(err):
        return [f"This is a fault in the church's own {own}: {type(err).__name__}: {err}", "It is yours to mend, and not ChurchKit's."]
    return said(_keep(err, _command(given)))


def in_a_step(err: Exception, tool, step: str) -> list[str]:
    """The same for a step that failed by a slip in the kit's code, to stand among what the step says; [] when it was no such thing."""
    if tool.custom or not isinstance(err, SLIPS) or isinstance(err, (json.JSONDecodeError, UnicodeError)) or _churchs(err) or not any(_place(f.filename) for f in traceback.extract_tb(err.__traceback__)):
        return []
    return said(_keep(err, f"uv run kit do ... ...   (the tool {tool.name})"))


def said(fault: dict) -> list[str]:
    """That it is ChurchKit's fault, and the one thing to do about it."""
    head = f"ChurchKit itself broke here ({fault['kind']} in {fault['where']}). It is not you, and not the church's data, so there is nothing to look for in the files."
    after = "Then go on with what you were asked. Say in a sentence what does not work just now, and don't make up what the command would have said."
    return [head, *what_to_do(fault), after]


def what_to_do(fault: dict) -> list[str]:
    from . import reports

    report = _about(fault)
    if report and report.get("state") == "posted":
        return [f"It is reported already: {report.get('url', '')}"]
    try:
        yes, why = reports.answered(), reports.why_not()
    except SystemExit as stop:
        yes, why = None, str(stop.code)
    if not why:
        if report:
            return [f"Its report is written and not posted yet. Go on with it: uv run kit report again {report['id']}"]
        return ["The church has said yes to reports, and that yes covers this one: ask nobody. Report it now: uv run kit report fault"]
    if yes is False:
        return ["The church said no to reports, so it is not reported. Write it in agent/hurdles.md, and don't ask again."]
    if "has not said" in why:
        return ["The church has not been asked yet whether you may report such things. Ask once: uv run kit report ask. After a yes: uv run kit report fault"]
    return [why]


def for_next() -> list[str]:
    """For `kit next`: what is still to be reported, a line each. Where the church said no, nothing goes on about it."""
    from . import reports

    try:
        if reports.answered() is False:
            return []
    except SystemExit:
        return []
    return [f"ChurchKit broke on {f['at'][:10]} at `{f['ran']}` ({f['kind']} in {f['where']}). {' '.join(what_to_do(f))}   (not to be reported: uv run kit report fault --drop)" for f in waiting()[-3:]]


def report(drop: bool = False, **more) -> list[str]:
    """Write the report of the newest fault, whole; or drop it."""
    from . import reports

    if not (found := waiting()):
        return ["Nothing of ChurchKit's has broken here that is not reported or dropped."]
    fault = found[-1]
    if drop:
        path = FOLDER / f"{fault['id']}.json"
        path.write_text(json.dumps({**fault, "dropped": history.now()}, ensure_ascii=False, indent=1), encoding="utf-8")
        return [f"Dropped, and not reported: {fault['kind']} in {fault['where']}."]
    if held := _about(fault):
        return reports.again(held["id"], looked=more.get("looked", ""))
    raised = f"{fault['kind']}: {fault['said']}" if fault["said"] else fault["kind"]
    often = f" It happened {fault['times']} times." if fault["times"] > 1 else ""
    left = "" if fault["said"] else " What the error said is left out, since it may be the church's own."
    word = fault["ran"].removeprefix("uv run ").partition(" ...")[0].partition("   (")[0]
    given = {"ran": fault["ran"], "happened": f"The command fell over with an error of Python's, and not with a message of its own.{often}{left}\n\n" + "\n".join([*fault["lines"], raised])}
    title = f"{word} falls over: {fault['kind']} in {fault['where']}"[:118]
    return reports.write("problem", title, given, of=fault["id"], **more)
