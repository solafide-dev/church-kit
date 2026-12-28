"""Where a command begins and where it ends: `bin/kit`, `uv run kit` and `python -m kit` all come here.

What the kit prints names its own command as it can be typed on this machine whatever is on the path (`bin/kit`). And where
the kit itself falls over, by anything that is no message of its own, that is kept and said in two lines, in place of a
page of code (kit.faults)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

WRITTEN = "uv run kit"  # how the kit's own messages and guides write the command
ROOT = Path(__file__).resolve().parent.parent
running = False  # whether this is a command of its own, and not a test or a program that uses the kit


def command() -> str:
    """The kit's command, for the shell this runs in."""
    windows = sys.platform == "win32" and not os.environ.get("MSYSTEM")  # Git Bash takes the other slash alone
    return "bin\\kit" if windows else "bin/kit"


def as_typed(text: str) -> str:
    """The kit's command in a text, as it can be typed here."""
    return text.replace(WRITTEN, command())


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


def _remember_uv() -> None:
    """Where uv is, for a shell that does not have it on its path: uv says so to what it starts."""
    where, kept = os.environ.get("UV", ""), ROOT / ".venv" / "uv-was-here"
    try:
        if where and kept.parent.is_dir() and (not kept.exists() or kept.read_text(encoding="utf-8") != where):
            kept.write_text(where, encoding="utf-8")
    except OSError:
        pass


def main() -> None:
    global running
    running = True
    _remember_uv()
    for stream in (sys.stdout, sys.stderr):  # sermon titles are not always plain ASCII
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.stdout, sys.stderr = Said(sys.stdout), Said(sys.stderr)
    try:
        from .cli import main as run

        run()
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
        try:
            from . import faults

            print("\n".join(faults.fell_over(err, sys.argv[1:])))
        except Exception:  # what says it has fallen over too: then as Python says it
            raise err from None
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
