"""A copy of what is about to be deleted or written over, in work/dropped/.

What the church saved is in git's history. What a person made since, and nobody saved, is nowhere else: so before a file
of theirs goes, a copy of it is put here, under the day and with the name it had. The folder stays on this machine, nothing
reads it, and nothing in it is ever removed by the kit. (What is replaced in the design folder is kept in design/dropped/,
which is saved with the rest.)
"""

from __future__ import annotations

import filecmp
import json
import shutil
from datetime import date
from pathlib import Path

from . import ROOT, WORK, machine

FOLDER = WORK / "dropped"


def _place(name: Path, held: bytes) -> tuple[Path, bool]:
    """Where a copy goes, beside others of that name, and whether this very one is there already."""
    target = first = FOLDER / date.today().isoformat() / name
    n = 1
    while target.exists():
        if target.read_bytes() == held:
            return target, True
        n += 1
        target = first.with_name(f"{first.stem}-{n}{first.suffix}")
    target.parent.mkdir(parents=True, exist_ok=True)
    return target, False


_told: set[Path] = set()  # once in one command


def _say(what: str, target: Path) -> Path:
    if target in _told:
        return target
    _told.add(target)
    machine.say(f"as it was, {what} is kept in {target.relative_to(ROOT).as_posix()}, on this machine")
    return target


def keep(path: Path, now: bytes | None = None) -> Path | None:
    """Copy a file here, and say where the copy is. None where there is no such file, or it is to be written with
    what it holds already (`now`)."""
    if not path.is_file():
        return None
    if now is not None and path.stat().st_size == len(now) and path.read_bytes() == now:
        return None
    name = path.relative_to(WORK if WORK in path.parents else ROOT)
    target = first = FOLDER / date.today().isoformat() / name
    n = 1
    while target.exists() and not filecmp.cmp(path, target, shallow=False):  # a video may be long: it is not read into memory
        n += 1
        target = first.with_name(f"{first.stem}-{n}{first.suffix}")
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    return _say(name.as_posix(), target)


def move(path: Path) -> Path:
    """Move a file of the working folder here, which may be a long recording: nothing is copied or read."""
    name = path.relative_to(WORK)
    target = first = FOLDER / date.today().isoformat() / name
    n = 1
    while target.exists():
        n += 1
        target = first.with_name(f"{first.stem}-{n}{first.suffix}")
    target.parent.mkdir(parents=True, exist_ok=True)
    path.replace(target)
    return _say(name.as_posix(), target)


def keep_value(reference: str, piece: str, value) -> Path:
    """Write down what a piece of a record held: words as they are, and anything else as `churchkit set` takes it."""
    words = isinstance(value, str)
    held = (value if words else json.dumps(value, ensure_ascii=False, indent=1)).rstrip("\n") + "\n"
    # The name is put together and not given a suffix, since a piece may have a full stop in it (wording.youtube).
    target, there = _place(Path(reference) / f"{piece.replace('/', '-')}{'.txt' if words else '.json'}", held.encode("utf-8"))
    if not there:
        target.write_bytes(held.encode("utf-8"))
    return _say(f"the {piece} of {reference}", target)
