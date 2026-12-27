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
MUCH = 3000  # MB: a design that takes more holds on to what it should let go


def _told(err: BaseException, design: str) -> str:
    """An error as a sentence, with the line of the design it came from."""
    from .clip import Stop

    lines = [f for f in traceback.extract_tb(err.__traceback__) if Path(f.filename).name and os.path.abspath(f.filename) == design]
    if isinstance(err, SyntaxError) and err.filename and os.path.abspath(err.filename) == design:
        return f"line {err.lineno}: {err.msg}" + (f"\n    {err.text.strip()}" if err.text else "")
    where = f"line {lines[-1].lineno}: " if lines else ""
    said = str(err) if isinstance(err, Stop) else f"{type(err).__name__}: {err}"
    return where + said + (f"\n    {lines[-1].line}" if lines and lines[-1].line and not isinstance(err, Stop) else "")


def _memory() -> float:
    """The most this program has held, in MB; 0 where it cannot be known."""
    try:
        import resource
    except ImportError:
        return 0.0
    held = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return held / 1e6 if sys.platform == "darwin" else held / 1e3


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

    def say(**what) -> None:
        say_to.write(json.dumps(what, ensure_ascii=False) + "\n")
        say_to.flush()

    faulthandler.dump_traceback_later(LOADING, exit=True)
    try:
        from PIL import Image

        from .. import media
        from .canvas import FPS, H, W, Canvas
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
        say(fault=_told(err, design))
        return 1

    waiting: list = []
    more = threading.Condition()

    def listen() -> None:
        for line in sys.stdin:
            with more:
                waiting.append(json.loads(line))
                more.notify()
        with media.ending_ffmpeg():  # who started this is gone: so is the work
            for each in list(media._running):
                each.kill()
        os._exit(3)

    threading.Thread(target=listen, daemon=True).start()

    def moment(canvas, t):
        faulthandler.dump_traceback_later(MOMENT, exit=True)
        try:
            stage.draw(canvas, t)
            return canvas.picture
        except Exception as err:
            raise RuntimeError(f"at {t:.2f} seconds, {_told(err, design)}") from err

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
                with media.film_to(Path(ask["to"]), W, H, FPS, ask.get("threads", 1)) as film:
                    for n in range(ask["first"], ask["last"]):
                        film.write(moment(shown, n / FPS).tobytes())
                        if (n - ask["first"]) % 5 == 4:
                            say(at=n)
                        if (much := _memory()) > MUCH:
                            raise RuntimeError(f"it holds {much:.0f} MB, and grows. What does not change is made once, in design(); what is drawn at a moment is let go after it.")
                say(done=ask["n"], memory=round(_memory()))
        except BaseException as err:
            faulthandler.cancel_dump_traceback_later()
            say(fault=str(err))
            return 1


if __name__ == "__main__":
    code = main(sys.argv[1], sys.argv[2])
    sys.stderr.flush()
    os._exit(code)
