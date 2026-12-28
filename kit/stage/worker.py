"""The program a design runs in. run.py starts it, tells it what to draw, a line at a time, and
hears how far it is. A fault in a design ends as a sentence with the design's own line in it, and
one that never ends is stopped by itself.

    python -m kit.stage.worker CLIP.json DESIGN.py
"""

from __future__ import annotations

import faulthandler
import importlib.util
import json
import os
import sys
import threading
import time
import traceback
from pathlib import Path

LOADING, MOMENT = 150, 75  # seconds the design may take to begin, and for one moment
MUCH = 3000  # MB since it began: a design that takes more holds on to what it should let go


def _told(err: BaseException, design: str) -> str:
    """An error as a sentence, with the line of the design it came from."""
    from .clip import Stop

    lines = [f for f in traceback.extract_tb(err.__traceback__) if Path(f.filename).name and os.path.abspath(f.filename) == design]
    if isinstance(err, SyntaxError) and err.filename and os.path.abspath(err.filename) == design:
        return f"line {err.lineno}: {err.msg}" + (f"\n    {err.text.strip()}" if err.text else "")
    where = f"line {lines[-1].lineno}: " if lines else ""
    said = str(err) if isinstance(err, Stop) else f"{type(err).__name__}: {err}"
    return where + said + (f"\n    {lines[-1].line}" if lines and lines[-1].line and not isinstance(err, Stop) else "")


def _crowded(err: BaseException | None) -> bool:
    """Whether what went wrong is the machine's, which had no thread to spare, and not the design's."""
    from .. import media

    while err is not None:
        if isinstance(err, media.Crowded) or media.short_of_threads(str(err)):
            return True
        err = err.__cause__
    return False


def _holds() -> float:
    """MB of memory that this program holds now; where only the most it ever held is known, that; 0 where nothing is."""
    try:
        return int(Path("/proc/self/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE") / 1e6
    except (OSError, ValueError, AttributeError):
        pass
    if sys.platform == "win32":
        return _holds_on_windows()
    try:
        import resource
    except ImportError:
        return 0.0
    held = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return held / 1e6 if sys.platform == "darwin" else held / 1e3


def _holds_on_windows() -> float:
    import ctypes
    from ctypes import wintypes

    class Counters(ctypes.Structure):  # PROCESS_MEMORY_COUNTERS
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    *((name, ctypes.c_size_t) for name in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                                           "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage"))]

    try:
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        ask = kernel.K32GetProcessMemoryInfo
        ask.argtypes, ask.restype = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD], wintypes.BOOL
        held = Counters(cb=ctypes.sizeof(Counters))
        return held.PagefileUsage / 1e6 if ask(kernel.GetCurrentProcess(), ctypes.byref(held), held.cb) else 0.0
    except (OSError, AttributeError):
        return 0.0


class Memory:
    """What the design has taken since the program began: what the kit that started it had held is not its
    doing, and a system may count that in. It is looked at after every moment, and a few times a second
    besides, for a moment that takes without end."""

    def __init__(self, design: str, say):
        self.design, self.say, self.began, self.over = design, say, _holds(), False

    def too_much(self) -> str:
        held = _holds() - self.began
        return f"it holds {held:.0f} MB, and grows. What does not change is made once, in design(); what is drawn at a moment is let go after it." if held > MUCH else ""

    def watch(self) -> None:
        main = threading.main_thread().ident
        while True:
            time.sleep(0.2)
            if not self.over and (wrong := self.too_much()):
                self.over = True
                frame, line = sys._current_frames().get(main), 0
                while frame:  # the line of the design that is at work just now
                    if os.path.abspath(frame.f_code.co_filename) == self.design:
                        line = frame.f_lineno
                        break
                    frame = frame.f_back
                self.say(fault=(f"line {line}: " if line else "") + wrong)
                _leave(1)


def _leave(code: int) -> None:
    """End at once, and the ffmpeg that is being written to with it."""
    from .. import media

    for each in list(media._running):
        each.kill()
    os._exit(code)


def load(design: str, clip):
    """The stage as the design sets it."""
    from .clip import Stop
    from .parts import Stage

    spec = importlib.util.spec_from_file_location("the_design", design)
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    work = getattr(module, "design", None)
    if not callable(work):
        raise Stop("there is no function `design` in it. It has one: def design(clip, stage): ...")
    stage = Stage(clip)
    work(clip, stage)
    if not stage.parts:
        raise Stop("it puts nothing on the stage. A part is put there with stage.add(...).")
    return stage


def main(held: str, design: str) -> int:
    say_to = os.fdopen(os.dup(1), "w", encoding="utf-8", buffering=1)
    os.dup2(2, 1)  # whatever a design prints goes with the errors, and not among the answers
    design = os.path.abspath(design)

    one = threading.Lock()

    def say(**what) -> None:
        with one:
            say_to.write(json.dumps(what, ensure_ascii=False) + "\n")
            say_to.flush()

    memory = Memory(design, say)
    threading.Thread(target=memory.watch, daemon=True).start()

    faulthandler.dump_traceback_later(LOADING, exit=True)
    try:
        from PIL import Image

        from .. import media
        from .canvas import H, W, Canvas
        from .clip import read

        Image.MAX_IMAGE_PIXELS = None
        clip = read(held)
        stage = load(design, clip).ready()
        cover = getattr(stage, "cover", None)
        shown = Canvas(clip, grain=float(stage.grain))
        bare = Canvas(clip, words=False, grain=float(stage.grain))
        dry = Canvas(clip, dry=True)
        stage.draw(dry, 0.0)
        say(ready=True, after=clip.after, cover=float(cover) if cover is not None else None, parts=[type(p).__name__ for p in stage.parts])
    except BaseException as err:
        faulthandler.cancel_dump_traceback_later()
        say(fault=_told(err, design), crowded=_crowded(err))
        return 1

    waiting: list = []
    more = threading.Condition()

    def listen() -> None:
        for line in sys.stdin:
            with more:
                waiting.append(json.loads(line))
                more.notify()
        _leave(3)  # who started this is gone: so is the work

    threading.Thread(target=listen, daemon=True).start()

    def moment(canvas, t):
        faulthandler.dump_traceback_later(MOMENT, exit=True)
        try:
            stage.draw(canvas, t)
            picture = canvas.picture
        except Exception as err:
            raise RuntimeError(f"at {t:.2f} seconds, {_told(err, design)}") from err
        if wrong := memory.too_much():
            raise RuntimeError(f"at {t:.2f} seconds, {wrong}")
        return picture

    while True:
        faulthandler.cancel_dump_traceback_later()
        with more:
            while not waiting:
                more.wait()
            ask = waiting.pop(0)
        try:
            if ask["do"] == "end":
                return 0
            if ask["do"] == "frame":
                begun = time.perf_counter()
                canvas = shown if ask.get("words", True) else bare
                picture = moment(canvas, ask["t"])
                took = time.perf_counter() - begun
                Path(ask["to"]).write_bytes(picture.tobytes())
                say(done=ask["n"], took=took)
            elif ask["do"] == "log":
                out = []
                for k, t in enumerate(ask["times"]):
                    moment(dry, t)
                    out.append({"t": t, "said": [{a: b for a, b in s.items() if a not in ("key", "at")} for s in dry.said], "lines": dry.lines})
                    if k % 40 == 0:
                        say(at=k)
                Path(ask["to"]).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
                say(done=ask["n"])
            elif ask["do"] == "part":
                with media.film_to(Path(ask["to"]), W, H, clip.fps, ask.get("threads", 1)) as film:
                    for n in range(ask["first"], ask["last"]):
                        film.write(moment(shown, n / clip.fps).tobytes())
                        if (n - ask["first"]) % 5 == 4:
                            say(at=n)
                say(done=ask["n"], memory=round(_holds()))
        except BaseException as err:
            faulthandler.cancel_dump_traceback_later()
            say(fault=str(err), crowded=_crowded(err))
            return 1


if __name__ == "__main__":
    code = main(sys.argv[1], sys.argv[2])
    sys.stderr.flush()
    os._exit(code)
