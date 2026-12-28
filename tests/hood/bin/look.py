"""`written` and `opened`, on a page of docs/under-the-hood. See tests/hood."""

import hashlib
import json
import os
import sys
from pathlib import Path

HOOD, CHURCH = Path(os.environ["HOOD"]), Path(os.environ["HOOD_CHURCH"])
KITS = {"kit", "contracts", "tools", "providers", "checks", "docs", "tests", ".git", ".agents", ".claude", ".grok", ".github"}


def of_the_church(path: str) -> bool:
    return path.split("/")[0] not in KITS and not path.startswith("flows/examples/") and "__pycache__" not in path


def all_there() -> dict[str, str]:
    found = {}
    for folder, folders, files in os.walk(CHURCH):
        at = os.path.relpath(folder, CHURCH)
        folders[:] = [f for f in folders if of_the_church(f"{at}/{f}".removeprefix("./") + "/x")]
        for name in files:
            path = f"{at}/{name}".removeprefix("./")
            if of_the_church(path):
                full = Path(folder) / name
                found[path] = os.readlink(full) if full.is_symlink() else hashlib.sha256(full.read_bytes()).hexdigest()
    return found


def written(show: bool) -> None:
    note, now = HOOD / "written", all_there()
    was = json.loads(note.read_text()) if note.exists() else {}
    note.write_text(json.dumps(now))
    if not show:
        return
    lines, locks = [], False
    for path in sorted({*was, *now}):
        if was.get(path) == now.get(path):
            continue
        if path.startswith("work/_kit/locks/"):
            locks = True
            continue
        lines.append(f"{'+' if path not in was else '-' if path not in now else '~'} {path}")
    print("\n".join([*lines, *(["  work/_kit/locks/ (lock files)"] if locks else [])]) or "nothing")


def opened() -> None:
    note = HOOD / "opened"
    paths = [p for p in (json.loads(note.read_text()) if note.exists() else []) if of_the_church(p.replace(os.sep, "/")) and not p.startswith("work/_kit/locks/")]
    folders: dict[str, list[str]] = {}
    for path in paths:
        folders.setdefault(os.path.dirname(path), []).append(os.path.basename(path))
    for folder, names in sorted(folders.items()):
        print(f"{folder or '.'}/  {', '.join(names[:6])}{f' and {len(names) - 6} more' if len(names) > 6 else ''}")
    if not paths:
        print("nothing")


{"written": lambda: written(True), "begin": lambda: written(False), "opened": opened}[sys.argv[1]]()
