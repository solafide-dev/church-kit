"""Every write goes through here, and is whole or not there: next to the old file first, and then in its place."""

from __future__ import annotations

import errno
import filecmp
import hashlib
import json
import os
import shutil
import time
from pathlib import Path


def moment() -> None:
    """Before and after each write. The tests stop the program here."""


def sync(handle) -> None:
    handle.flush()
    os.fsync(handle.fileno())


def _swap(new: Path, path: Path) -> None:
    moment()
    for more in range(20):
        try:
            os.replace(new, path)
            break
        except PermissionError:  # Windows, while another program has the file open for a moment
            if os.name != "nt" or more == 19:
                raise
            time.sleep(0.05)
    if os.name != "nt":
        folder = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(folder)
        except OSError:
            pass  # some disks can't do that for a folder
        finally:
            os.close(folder)
    moment()


def write(path: Path, data: bytes | str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    new = path.with_name(f".{path.name}.{os.getpid()}.new")
    try:
        with new.open("wb") as f:
            f.write(data.encode("utf-8") if isinstance(data, str) else data)
            sync(f)
        _swap(new, path)
    except OSError:
        new.unlink(missing_ok=True)
        raise


def write_json(path: Path, value) -> None:
    write(path, show(value) + "\n")


def place(source: Path, path: Path) -> None:
    """Puts a finished file where it belongs. The one it came from stays, so it can be done again."""
    path.parent.mkdir(parents=True, exist_ok=True)
    new = path.with_name(f".{path.name}.{os.getpid()}.new")
    new.unlink(missing_ok=True)
    try:
        try:
            os.link(source, new)
        except OSError:
            shutil.copyfile(source, new)
        with new.open("rb+") as f:
            sync(f)
        _swap(new, path)
    except OSError:
        new.unlink(missing_ok=True)
        raise


def append(path: Path, line: str) -> None:
    """One more line. If the computer stopped inside the last one, that one never counted and is taken off."""
    path.parent.mkdir(parents=True, exist_ok=True)
    moment()
    with path.open("ab+") as f:
        end = f.seek(0, 2)
        if end:
            f.seek(-1, 2)
            if f.read(1) != b"\n":
                f.seek(0)
                f.truncate(f.read().rfind(b"\n") + 1)
        f.seek(0, 2)
        f.write(line.encode("utf-8") + b"\n")
        sync(f)
    moment()


def show(value, depth: int = 0) -> str:
    """JSON with short things on one line, and each item of a list on a line of its own."""
    flat = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or not value or depth and len(flat) + depth * 2 <= 78:
        return flat
    pad = "  " * (depth + 1)
    if isinstance(value, dict):
        rows = [f"{pad}{json.dumps(k, ensure_ascii=False)}: {show(v, depth + 1)}" for k, v in value.items()]
    else:
        rows = [pad + show(v, depth + 1) for v in value]
    opens, ends = "{}" if isinstance(value, dict) else "[]"
    return f"{opens}\n" + ",\n".join(rows) + f"\n{'  ' * depth}{ends}"


def mark(value) -> str:
    """A mark that changes when the value does."""
    held = value if isinstance(value, bytes) else json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(held).hexdigest()


def mark_file(path: Path) -> str:
    with path.open("rb") as f:
        return "sha256:" + hashlib.file_digest(f, "sha256").hexdigest()


def same(one: Path, other: Path) -> bool:
    return one.is_file() and other.is_file() and filecmp.cmp(one, other, shallow=False)


def is_full(err: BaseException) -> bool:
    return isinstance(err, OSError) and err.errno in (errno.ENOSPC, getattr(errno, "EDQUOT", errno.ENOSPC))


def remove(folder: Path) -> None:
    moment()
    shutil.rmtree(folder, ignore_errors=True)
