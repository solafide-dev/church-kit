"""A copy of what is about to be deleted or written over, in work/dropped/.

What the church saved is in git's history. What a person made since, and nobody saved, is nowhere else: so before a file
of theirs goes, a copy of it is put here, under the day and with the name it had. The folder stays on this machine, nothing
reads it, and nothing in it is ever removed by the kit. (What is replaced in the design folder is kept in design/dropped/,
which is saved with the rest.)
"""

from __future__ import annotations

import shutil
from datetime import date
from pathlib import Path

from . import ROOT, WORK, machine

FOLDER = WORK / "dropped"


def keep(path: Path, now: bytes | None = None) -> Path | None:
    """Copy a file here, and say where the copy is. None where there is no such file, or it is to be written with
    what it holds already (`now`)."""
    if not path.is_file():
        return None
    held = path.read_bytes()
    if held == now:
        return None
    name = path.relative_to(WORK if WORK in path.parents else ROOT)
    target, n = FOLDER / date.today().isoformat() / name, 1
    while target.exists():
        if target.read_bytes() == held:
            break  # this very file, kept today already
        n += 1
        target = target.with_name(f"{path.stem}-{n}{path.suffix}")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    machine.say(f"as it was, {name.as_posix()} is kept in {target.relative_to(ROOT).as_posix()}, on this machine")
    return target
