"""Copying what was made into a folder this machine can reach."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

from kit.settings import secret

LIST = ".churchkit.json"  # what the kit put in the folder: {path: a digest of it}


def _folder(settings: dict) -> Path:
    named = secret("FOLDER_PATH") or str(settings.get("path") or "")
    if not named:
        raise SystemExit("No folder is named. Write `path` in config/folder.toml, or FOLDER_PATH in this machine's .env.")
    folder = Path(named).expanduser()
    if not folder.is_dir():
        raise SystemExit(f"The folder {folder} is not there, or this machine cannot open it. Nothing was sent.")
    return folder


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _put_here(folder: Path) -> dict[str, dict]:
    try:
        said = json.loads((folder / LIST).read_text(encoding="utf-8"))
        return said if isinstance(said, dict) else {}
    except (OSError, ValueError):
        return {}


def copy_delivery_send(settings: dict, file: Path, what: str = "", name: str = "", log=print, fewer: bool = False, under: str = "", was: tuple = (), of: str = "", **_) -> str:
    """`under` is the name a file is to have there: of its date and what it is of, so that no other takes its place. `was` are the names
    this same one was sent under before the sermon had the id it has now. `of` tells whose it is for good, and is noted in the list:
    what was put here for another is neither replaced nor taken away."""
    folder = _folder(settings)
    listed = _put_here(folder)
    file = Path(file)
    files = {p.relative_to(file).as_posix(): p for p in file.rglob("*") if p.is_file()} if file.is_dir() else {under or file.name: file}
    if what == "website":
        from kit import live, private

        before = folder / "made.json"
        was = before.read_text(encoding="utf-8") if before.exists() and "made.json" in listed else ""
        stamped = live.carried_on(file, was)
        live.too_early(was, stamped.decode("utf-8"))
        if not fewer and (why := live.fewer(was, stamped.decode("utf-8"))):
            raise private.NotSaved(why)
        for name, text in live.marked(file, stamped).items():
            (file / name).write_bytes(text)
    theirs = [rel for rel, source in files.items() if (there := folder / rel).exists() and _digest(there) != _digest(source)
              and _digest(there) != (listed.get(rel) or {}).get("as")]
    if theirs:
        raise SystemExit(f"{folder} has a file of the same name that the kit did not put there, or that was changed since: {', '.join(sorted(theirs)[:5])}. "
                         "Nothing was sent. Move it aside, and send again.")
    if others := [rel for rel in files if of and (folder / rel).exists() and (listed.get(rel) or {}).get("of", of) != of]:
        raise SystemExit(f"{folder} has a file of that name that is of another sermon or service: {', '.join(others)}. Nothing was sent. Give the one that is there another name, and send again.")
    put = 0
    for rel, source in files.items():
        to, now = folder / rel, _digest(source)
        if not to.exists() or _digest(to) != now:
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, to)
            put += 1
        listed[rel] = {"what": what, "as": now, **({"of": of} if of else {})}
    gone = [rel for rel, about in listed.items() if file.is_dir() and about.get("what") == what and rel not in files]
    gone += [rel for rel in was if rel in listed and rel not in files and listed[rel].get("of") == of]
    for rel in gone:  # a page that was taken down, or the same file under the name it had
        old = folder / rel
        if old.is_file() and _digest(old) == listed[rel].get("as"):
            old.unlink()
            if rel in was:
                log(f"{rel} is taken away: it is {under} now")
        del listed[rel]
    (folder / LIST).write_text(json.dumps(listed, indent=1) + "\n", encoding="utf-8")
    log(f"{name or what} is in {folder}" + (f": {put} file(s) new or changed" if put else ", as it was already") + (f", {len(gone)} taken away" if gone else ""))
    return str(folder / (under or file.name) if not file.is_dir() else folder)


def copy_check(settings: dict) -> str:
    folder = _folder(settings)
    probe = folder / ".churchkit-try"
    try:
        probe.write_text("", encoding="utf-8")
        probe.unlink()
    except OSError as err:
        raise SystemExit(f"Nothing can be put in {folder}: {err}") from None
    return f"folder: {folder}\nfiles can be put there"
