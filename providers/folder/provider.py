"""Copying what was made into a folder this machine can reach."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

from kit.settings import secret

LIST = ".churchkit.json"  # what the kit put in the folder: {path: a digest of it, and which record it is of}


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


def copy_delivery_send(settings: dict, file: Path, what: str = "", name: str = "", log=print, fewer: bool = False, of: str = "", **_) -> str:
    folder = _folder(settings)
    listed = _put_here(folder)
    file = Path(file)
    files = {p.relative_to(file).as_posix(): p for p in file.rglob("*") if p.is_file()} if file.is_dir() else {file.name: file}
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
    kept = _beside(folder, listed, files, of) if of else {}
    for rel, to in kept.items():  # another sermon's: it stays, under that sermon's name, and the newest has the plain one
        shutil.copyfile(folder / rel, folder / to)
        listed[to] = dict(listed[rel])
        log(f"{rel} there was {listed[rel].get('of') or 'an earlier one'}'s, and stays in the folder as {to}")
    put = 0
    for rel, source in files.items():
        to, now = folder / rel, _digest(source)
        if not to.exists() or _digest(to) != now:
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, to)
            put += 1
        listed[rel] = {"what": what, "as": now, **({"of": of} if of else {})}
    gone = [rel for rel, about in listed.items() if file.is_dir() and about.get("what") == what and rel not in files]
    for rel in gone:  # a page that was taken down
        old = folder / rel
        if old.is_file() and _digest(old) == listed[rel].get("as"):
            old.unlink()
        del listed[rel]
    (folder / LIST).write_text(json.dumps(listed, indent=1) + "\n", encoding="utf-8")
    log(f"{name or what} is in {folder}" + (f": {put} file(s) new or changed" if put else ", as it was already") + (f", {len(gone)} taken away" if gone else ""))
    return str(folder / file.name if not file.is_dir() else folder)


def _beside(folder: Path, listed: dict, files: dict[str, Path], of: str) -> dict[str, str]:
    """The files of another record that are about to be replaced, each with the name it is kept under. Stops where somebody
    else has a file of that name."""
    out = {}
    for rel, source in files.items():
        there, about = folder / rel, listed.get(rel) or {}
        if not there.exists() or about.get("of") == of or _digest(there) == _digest(source):
            continue
        to = f"{(about.get('of') or 'earlier').rpartition('/')[2]}-{rel}"
        if (folder / to).exists() and _digest(folder / to) not in (_digest(there), (listed.get(to) or {}).get("as")):
            raise SystemExit(f"{folder / rel} is of {about.get('of') or 'something sent before'}, and is to be kept as {to}. {folder} has a file of that name that the kit did not put there, or that was changed since. "
                             "Nothing was sent. Move it aside, and send again.")
        out[rel] = to
    return out


def copy_check(settings: dict) -> str:
    folder = _folder(settings)
    probe = folder / ".churchkit-try"
    try:
        probe.write_text("", encoding="utf-8")
        probe.unlink()
    except OSError as err:
        raise SystemExit(f"Nothing can be put in {folder}: {err}") from None
    return f"folder: {folder}\nfiles can be put there"
