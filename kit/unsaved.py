"""What was not saved while `churchkit pull` brings in what others saved.

The files are put back to what git has for a moment, so what was not saved is first given to
git's own list (`git stash list`), and a note of it is kept in work/_kit/. When the pull is
done both are taken away again. When it was stopped half way the note is still there: every
command says so first, and the next pull puts it back.
"""

from __future__ import annotations

import json
import subprocess

from . import ROOT, WORK, locks, signing

NOTE = WORK / "_kit" / "not-saved.json"
CALLED = "ChurchKit: not saved yet when kit pull ran"


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", env=signing.env())


def _listed(name: str) -> str:
    """What git's list calls it now ("stash@{0}"), or ""."""
    for line in _git("stash", "list", "--format=%H %gd").stdout.splitlines():
        if line.split(" ")[0] == name:
            return line.split(" ", 1)[1]
    return ""


def keep(at: str) -> str:
    """Keep what is not saved, and return its name in git, or "" when all is saved. The files
    are still as they were. `at` is the commit this folder is at."""
    from .records import write_json

    name = _git("stash", "create", CALLED).stdout.strip()
    if not name:
        return ""
    done = _git("stash", "store", "-m", CALLED, name)
    if done.returncode != 0:
        raise SystemExit(f"What is not saved could not be kept, so nothing was changed: {done.stderr.strip()[-300:]}")
    write_json(NOTE, {"stash": name, "at": at})
    return name


def let_go(name: str) -> None:
    """It is in the files again, so neither git's list nor the note is needed."""
    if listed := _listed(name):
        _git("stash", "drop", "--quiet", listed)
    NOTE.unlink(missing_ok=True)


def waiting() -> dict:
    """What a pull that was stopped half way had put by: {"stash", "at"}, or {}."""
    try:
        held = json.loads(NOTE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return held if held.get("stash") and _git("cat-file", "-e", held["stash"]).returncode == 0 else {}


def said() -> str:
    """For before any command: that what was not saved is not in the files, and what to run."""
    held = waiting()
    if not held or locks.busy("the folder"):  # a pull is under way in another process
        return ""
    return ("`churchkit pull` was stopped half way here, and what was not saved then is not in the files now. It is safe in git "
            f"({_listed(held['stash']) or held['stash'][:10]} in `git stash list`). Run `churchkit pull` before anything else: it puts it back.")
