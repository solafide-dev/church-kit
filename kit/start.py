"""Where a command begins and where it ends: `churchkit`, `uv run kit` and `python -m kit` all come here.

What the kit runs on is not the church's business, nor its agent's: `churchkit` finds uv, and what only some jobs need
(drawing, transcribing, YouTube) is fetched here when the first of them comes. And where the kit itself falls over, by
anything that is no message of its own, that is kept and said in a few lines, in place of a page of code (kit.faults)."""

from __future__ import annotations

import importlib
import importlib.util
import os
import re
import shlex
import shutil
import subprocess
import sys
import threading
from functools import lru_cache
from pathlib import Path

COMMAND = "churchkit"  # how the kit's own messages and guides write its command
TYPED = re.compile(r"(?<![\w./\\-])churchkit(?= [a-z-]|`)")
ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / ".venv"
UV, EXTRAS = VENV / "uv-was-here", VENV / "kit-extras"  # both read by churchkit
# What some jobs need besides: its name in pyproject.toml -> what it is for, and the parts by which it is known to be here.
PARTS = {"services": ("what draws and prints", ("typst", "numpy", "pypdfium2", "segno", "pptx", "fontTools", "reportlab")),
         "transcribe": ("what turns speech into text", ("faster_whisper", "onnxruntime", "av")),
         "youtube": ("what reads YouTube", ("yt_dlp",)),
         "gpu": ("what a graphics card needs", ("nvidia.cublas",))}
AS_POSTED = "~" * 60
running = False  # whether this is a command of its own, and not a test or a program that uses the kit
_one = threading.Lock()


@lru_cache(maxsize=None)
def command() -> str:
    """The command as it can be typed here: `churchkit` where it is on the path and leads to this church, and else by its place."""
    windows = sys.platform == "win32" and not os.environ.get("MSYSTEM")  # Git Bash is a shell like the others
    if on_the_path():
        return COMMAND
    return f".\\{COMMAND}" if windows else f"./{COMMAND}"


def as_typed(text: str) -> str:
    """A text with the kit's command as it can be typed here."""
    if command() == COMMAND:
        return text
    parts = text.split(AS_POSTED)  # what is to be posted stands between two such lines, and is shown to the letter
    return AS_POSTED.join(part if n % 2 and n < len(parts) - 1 else re.sub(r"(?m)^(?!Title: ).*$", lambda line: TYPED.sub(lambda _: command(), line[0]), part) for n, part in enumerate(parts))


# On the path ---------------------------------------------------------------------------------------

MARK = "ChurchKit's command, for any folder"
STARTER = """#!/bin/sh
# {mark}. Written by `churchkit skills link`.
# In a church's own folder it is that church's; anywhere else it is the one named last.
at=$PWD
while [ -n "$at" ] && [ "$at" != / ] && [ "$at" != . ]; do
  if [ -f "$at/churchkit" ] && [ -f "$at/kit/start.py" ]; then exec sh "$at/churchkit" "$@"; fi
  at=$(dirname "$at")
done
exec sh {home} "$@"
"""
STARTER_CMD = """@echo off
rem {mark}. Written by `churchkit skills link`.
if exist "%CD%\\churchkit.cmd" if exist "%CD%\\kit\\start.py" ( call "%CD%\\churchkit.cmd" %* & exit /b )
call "{home}" %*
exit /b
"""


def _folders() -> list[Path]:
    """The folders on the path, without the one that uv puts there for as long as a command runs."""
    return [p for word in os.environ.get("PATH", "").split(os.pathsep) if word and (p := Path(word)).is_absolute() and not p.is_relative_to(VENV) and p.is_dir()]


def _starter() -> tuple[str, str]:
    if sys.platform == "win32":
        return f"{COMMAND}.cmd", STARTER_CMD.format(mark=MARK, home=ROOT / f"{COMMAND}.cmd")
    return COMMAND, STARTER.format(mark=MARK, home=shlex.quote(str(ROOT / COMMAND)))


def _reads(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def on_the_path() -> bool:
    """Whether `churchkit` alone, typed here, is this church's."""
    name, text = _starter()
    first = next((path for folder in _folders() if (path := folder / name).is_file()), None)
    if first is None or MARK not in (said := _reads(first)):
        return False
    return said == text or Path.cwd().is_relative_to(ROOT)


def put_on_the_path() -> tuple[Path | None, str]:
    """Put `churchkit` in a folder of this person's own that is on the path already. Where it is now, and what to say."""
    name, text = _starter()
    folders, home = _folders(), Path.home()
    there = next((path for folder in folders if (path := folder / name).is_file()), None)
    if there is not None and MARK not in _reads(there):
        return None, f"{there} is another program of the name {COMMAND}, and it is left as it is. This one is typed ./{COMMAND} at the top of the church's folder."
    if there is not None and _reads(there) == text:
        return there, ""
    own = [f for f in folders if f.is_relative_to(home) and not (f / "activate").exists() and not (f / "python").exists()]
    for path in [there] if there is not None else [f / name for f in sorted(own, key=lambda f: f != home / ".local" / "bin")]:
        try:
            path.write_text(text, encoding="utf-8", newline="\r\n" if name.endswith(".cmd") else "\n")
            path.chmod(0o755)
        except OSError:
            continue
        command.cache_clear()
        return path, f"`{COMMAND}` works from any folder now ({path})."
    return None, f"No folder of yours is on the path, so this is typed ./{COMMAND} at the top of the church's folder, {ROOT}."


class Said:
    """A stream on which the kit's command stands as it can be typed here."""

    def __init__(self, stream):
        self._stream = stream

    def write(self, text: str) -> int:
        self._stream.write(as_typed(text) if isinstance(text, str) else text)
        return len(text)

    def writelines(self, lines) -> None:
        for line in lines:
            self.write(line)

    def __getattr__(self, name: str):
        return getattr(self._stream, name)


# What some jobs need besides -----------------------------------------------------------------------


def _here(module: str) -> bool:
    try:
        return importlib.util.find_spec(module) is not None
    except (ImportError, ValueError):
        return False


def extras() -> list[str]:
    """Those that are on this machine."""
    return [name for name, (_, modules) in PARTS.items() if _here(modules[0])]


def _note(path: Path, text: str) -> None:
    try:
        if text and VENV.is_dir() and (not path.exists() or path.read_text(encoding="utf-8") != text):
            path.write_text(text, encoding="utf-8")
    except OSError:
        pass


def _note_extras() -> None:
    _note(EXTRAS, " ".join(f"--extra {name}" for name in extras()))


def fetch(names: list[str]) -> bool:
    """Get these, and keep those that are here. Whether they are here now."""
    if "transcribe" in names and shutil.which("nvidia-smi"):
        names = [*names, "gpu"]
    with _one:
        missing = [name for name in names if not _here(PARTS[name][1][0])]
        if not missing:
            return True
        uv = os.environ.get("UV") or (UV.read_text(encoding="utf-8") if UV.exists() else "") or shutil.which("uv") or ""
        if not uv or not Path(uv).is_file():
            return False
        print(f"Getting {' and '.join(PARTS[name][0] for name in missing)}, which this needs. It takes a minute or more, and happens once on this machine.", file=sys.stderr, flush=True)
        wanted = [part for name in [*extras(), *missing] for part in ("--extra", name)]
        done = subprocess.run([uv, "sync", "-q", "--frozen", "--inexact", "--project", str(ROOT), *wanted], stdout=sys.stderr.fileno() if running else None)
        importlib.invalidate_caches()
        _note_extras()
        return done.returncode == 0 and all(_here(PARTS[name][1][0]) for name in missing)


def need(module: str) -> bool:
    """That a part is here, fetched where a command of the kit's needs it and it can be."""
    if _here(module):
        return True
    name = next((name for name, (_, modules) in PARTS.items() if module in modules), "")
    return bool(name) and running and not os.environ.get("CI") and fetch([name])


# The command ---------------------------------------------------------------------------------------


def main() -> None:
    global running
    running = True
    _note(UV, os.environ.get("UV", ""))  # uv says to what it starts where it is
    _note_extras()
    for stream in (sys.stdout, sys.stderr):  # sermon titles are not always plain ASCII
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.stdout, sys.stderr = Said(sys.stdout), Said(sys.stderr)
    try:
        from .cli import main as run

        try:
            run()
        except ModuleNotFoundError as err:
            if not need((err.name or "").partition(".")[0]):
                raise
            sys.stdout.flush()
            raise SystemExit(subprocess.run([sys.executable, "-m", "kit", *sys.argv[1:]], env={**os.environ, "PYTHONPATH": str(ROOT)}).returncode) from None
    except SystemExit as stop:
        if isinstance(stop.code, str):
            stop.code = as_typed(stop.code)
        raise
    except KeyboardInterrupt:
        print("Stopped.", file=sys.stderr)
        raise SystemExit(130) from None
    except BrokenPipeError:  # whoever read it has what they wanted
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
        raise SystemExit(0) from None
    except Exception as err:
        if os.environ.get("KIT_TRACE"):
            raise
        sys.stdout.flush()
        if isinstance(err, ModuleNotFoundError) and (name := next((n for n, (_, m) in PARTS.items() if (err.name or "").partition(".")[0] in m), "")):
            raise SystemExit(f"This needs {PARTS[name][0]}, and it could not be fetched. With a way to the internet: {command()} fetch {name}") from None
        try:
            from . import faults

            print("\n".join(faults.fell_over(err, sys.argv[1:])))
        except Exception:  # what says it has fallen over too: then as Python says it
            raise err from None
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
