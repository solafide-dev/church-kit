"""Run a design: look at single moments, or draw the whole clip.

The design runs in a program of its own (worker.py), never here, so that a slip in it is a
sentence and not a kit that stopped. A clip is drawn in pieces of a few seconds, one after the
other where there are few processors and a few side by side where there are many. Each piece is kept
until the clip is whole: a run that was stopped goes on where it was."""

from __future__ import annotations

import hashlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from .. import machine, media
from . import checks
from .clip import FPS

W, H = 1080, 1920
PIECE = 4  # seconds in a piece
EACH = 700  # MB: what one that draws takes, with its ffmpeg
HERE = Path(__file__).parent


class Fault(Exception):
    """What is wrong with a design, said so that whoever wrote it can put it right."""


class Worker:
    """One program that has the design loaded, and draws what it is told."""

    def __init__(self, held: Path, design: Path):
        self.design = Path(design).resolve()
        env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1",
               "PYTHONPATH": os.pathsep.join([str(HERE.parent.parent), *filter(None, [os.environ.get("PYTHONPATH")])])}
        self._err = tempfile.TemporaryFile()
        self.running = subprocess.Popen([sys.executable, "-m", "kit.stage.worker", str(held), str(self.design)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self._err, env=env, encoding="utf-8")
        self._heard: queue.Queue = queue.Queue()
        threading.Thread(target=self._listen, daemon=True).start()
        self.n = 0
        self.about = self._answer("ready")

    def _listen(self) -> None:
        for line in self.running.stdout:
            try:
                self._heard.put(json.loads(line))
            except ValueError:
                continue
        self._heard.put(None)

    def _answer(self, wanted: str, told=None) -> dict:
        from .worker import LOADING, MOMENT

        while True:
            try:  # it stops by itself before this; this is for one that cannot even do that
                got = self._heard.get(timeout=LOADING + 60 if wanted == "ready" else MOMENT * 6 + 60)
            except queue.Empty:
                self.close()
                raise Fault("it did not go on, and was stopped.") from None
            if got is None:
                raise Fault(self._ended())
            if "fault" in got:
                raise media.crowded() if got.get("crowded") else Fault(got["fault"])
            if wanted in got:
                return got
            if told:
                told(got)

    def _ended(self) -> str:
        """Why it ended without a word: as a rule, a moment that never came to an end."""
        self.running.wait()
        self._err.seek(0)
        said = self._err.read().decode("utf-8", "replace")
        if "Timeout" in said:
            line = next((m for m in re.finditer(r'File "([^"]+)", line (\d+) in (\S+)', said) if Path(m[1]).name == self.design.name), None)
            return "it was still at work on one moment after more than a minute, and was stopped" + (f": line {line[2]}, in {line[3]}" if line else "") + ". Look there for a loop that never ends, or for work that could be done once, in design()."
        last = [line for line in said.strip().splitlines() if line.strip()][-1:]
        return f"the program that draws ended by itself ({'no memory left, most likely' if self.running.returncode in (-9, 137) else f'code {self.running.returncode}'})" + (f": {last[0][:300]}" if last else "") + "."

    def ask(self, told=None, **what) -> dict:
        self.n += 1
        try:
            self.running.stdin.write(json.dumps({**what, "n": self.n}) + "\n")
            self.running.stdin.flush()
        except OSError:
            pass  # it has ended: the answer says why
        return self._answer("done", told)

    def close(self) -> None:
        if self.running.poll() is None:
            self.running.kill()
            self.running.wait()
        for pipe in (self.running.stdin, self.running.stdout, self._err):
            try:
                pipe.close()
            except OSError:
                pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


# What a design is given -----------------------------------------------------------------------------------


def loudness(sound: Path, length: float) -> list[float]:
    """How loud the voice is at each picture, 0 to 1: quick to rise, slow to fall."""
    import numpy as np

    raw = media.run_ffmpeg("-i", sound, "-ac", "1", "-ar", str(FPS * 800), "-f", "s16le", (kept := Path(tempfile.mkdtemp(prefix="stage-")) / "voice.raw"))
    try:
        if raw.returncode:
            raise media.MediaError(f"{sound} cannot be read as sound: {raw.stderr.strip()[-300:]}")
        wave = np.frombuffer(kept.read_bytes(), np.int16).astype(np.float32) / 32768
    finally:
        shutil.rmtree(kept.parent, ignore_errors=True)
    many = min(len(wave) // 800, int(length * FPS) + 1)
    if many < 2:
        return [0.0]
    loud = np.sqrt((wave[:many * 800].reshape(many, 800) ** 2).mean(1))
    heard = loud[loud > 0.01]
    loud = np.clip(loud / (np.percentile(heard, 93) if len(heard) else 1), 0, 1) ** 0.85
    out, now = [], 0.0
    for v in loud:
        now = v * 0.68 + now * 0.32 if v > now else now * 0.885 + v * 0.115
        out.append(round(float(now), 3))
    return out


def write_held(held: dict, folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "clip.json"
    path.write_text(json.dumps(held, ensure_ascii=False, default=str), encoding="utf-8")
    return path


# Looking ---------------------------------------------------------------------------------------------------


@dataclass
class Seen:
    """What was seen of a design: some of its moments, with and without words, and every word it draws."""

    times: list[float]
    pages: list  # the moments, as they are
    grounds: list  # the same without words
    log: list[dict]  # what is drawn, all through the clip
    about: dict
    took: float  # seconds for one moment, as a rule
    end: float
    steady: bool = True  # a moment that is drawn again is the same
    partly: bool = False  # only the moments asked for were drawn, and what is said is said of them alone


def moments(held: dict, after: float, most: int = 9) -> list[float]:
    """The moments worth looking at: the very first, one in each phrase, the last word, the closing card."""
    from .clip import Clip

    clip = Clip({**held, "after": after})
    inside = [round(p.start + 0.62 * (p.end - p.start), 2) for p in clip.phrases]
    if len(inside) > most - 3:
        inside = [inside[round(n * (len(inside) - 1) / (most - 4))] for n in range(most - 3)]
    last = [round(clip.words[-1].start + 0.05, 2)] if clip.words else []
    wanted = sorted({0.0, *inside, *last, *([round(clip.end - 0.1, 2)] if after > 0.5 else [])})
    return [t for n, t in enumerate(wanted) if n + 1 == len(wanted) or wanted[n + 1] - t > 0.4]


def look(design: Path, held: dict, times: list[float] | None = None, grounds: bool = True, every: float = 0.1, say=machine.say) -> Seen:
    """Draw some moments of a clip, and go through all of it for its words. With `every` 0, the moments alone."""
    from PIL import Image

    folder = Path(tempfile.mkdtemp(prefix="stage-"))
    workers: list = []
    try:
        path = write_held(held, folder)
        worker = Worker(path, design)
        workers.append(worker)
        after = worker.about["after"]
        end = float(held["length"]) + after
        times = [min(max(0.0, t), end - 0.01) for t in times] if times is not None else moments(held, after)
        pages, bare, took = [], [], []
        open_ = lambda path: Image.frombytes("RGB", (W, H), path.read_bytes())
        for n, t in enumerate(times):
            took.append(worker.ask(do="frame", t=t, to=str(folder / f"{n}.rgb"))["took"])
            pages.append(open_(folder / f"{n}.rgb"))
            if grounds:
                worker.ask(do="frame", t=t, words=False, to=str(folder / f"{n}-bare.rgb"))
                bare.append(open_(folder / f"{n}-bare.rgb"))
        steady = True
        if grounds and every and len(times) > 2:  # once more, out of its order
            worker.ask(do="frame", t=times[1], to=str(folder / "again.rgb"))
            steady = open_(folder / "again.rgb").tobytes() == pages[1].tobytes()
        log = []
        if every:
            starts = [round(float(w[0]) + 0.06, 3) for w in held["words"]]
            log = _log(workers, path, design, folder, sorted({*(round(n * every, 3) for n in range(int(end / every) + 1)), *starts}), say)
        elif bare:
            worker.ask(do="log", times=times, to=str(folder / "log.json"))
            log = json.loads((folder / "log.json").read_text(encoding="utf-8"))
        return Seen(times, pages, bare, log, worker.about, sorted(took)[len(took) // 2] if took else 0.0, end, steady, partly=not every)
    finally:
        for worker in workers:
            worker.close()
        shutil.rmtree(folder, ignore_errors=True)


SAMPLE = 6  # moments that say how long the rest will take
WAIT = 15  # seconds until it is tried again, where the machine had no thread to spare
WORTH = 8  # seconds of looking from which on more than one is set to it


def _log(workers: list, path: Path, design: Path, folder: Path, times: list[float], say) -> list[dict]:
    """What is drawn at each of `times`. What a design draws for itself is worked out again for every moment, and may
    take minutes for them all: then a few look side by side, as they draw, each at a part of the clip."""
    def read(worker, some: list[float], n: int) -> list[dict]:
        to = folder / f"log-{n}.json"
        worker.ask(do="log", times=some, to=str(to))
        return json.loads(to.read_text(encoding="utf-8"))

    first, rest = times[::max(1, len(times) // SAMPLE)][:SAMPLE], []
    begun = time.monotonic()
    out = read(workers[0], first, 0)
    each = (time.monotonic() - begun) / len(first)
    if left := [t for t in times if t not in set(first)]:
        many = min(side_by_side(), len(left)) if len(left) * each > WORTH else 1
        if (long := len(left) * each / many) > 20:
            say(f"going through all of it for its words: {spoken(long)}")
        parts = [left[len(left) * n // many:len(left) * (n + 1) // many] for n in range(many)]

        def one(n: int, worker) -> list[dict]:
            if worker is None:
                worker = Worker(path, design)
                workers.append(worker)
            return read(worker, parts[n], n + 1)

        with ThreadPoolExecutor(many) as pool:
            doing = [pool.submit(one, n, workers[0] if n == 0 else None) for n in range(many)]
            try:
                for part in doing:
                    rest += part.result()
            except BaseException:  # the others need not go on
                for worker in list(workers):
                    worker.close()
                raise
    return sorted(out + rest, key=lambda moment: moment["t"])


# The whole of it --------------------------------------------------------------------------------------------


@dataclass
class Whole:
    video: Path
    cover: Path | None
    length: float
    notes: list[str] = field(default_factory=list)


def _mark(design: Path, held: dict) -> str:
    """What a clip's pieces hang on. When none of it changed, a piece that is there is used again."""
    said = hashlib.sha256(json.dumps(held, sort_keys=True, default=str).encode())
    for path in [Path(design), *sorted(HERE.glob("*.py")), *(Path(p) for p in [*(held.get("art") or []), held.get("card"), held.get("logo"), held.get("video")] if p)]:
        if path.is_file():
            said.update(hashlib.sha256(path.read_bytes()).digest())
    for folder in held.get("pictures") or []:
        for path in sorted(Path(folder).glob("*")):
            said.update(f"{path.name}{path.stat().st_size}{path.stat().st_mtime_ns}".encode())
    return said.hexdigest()[:16]


MEMINFO, CGROUP = Path("/proc/meminfo"), Path("/sys/fs/cgroup")  # where Linux says what is free, and what a container may have
UNKNOWN = 2  # how many draw at once where the machine does not say what it has free: macOS and Windows


def _free() -> float | None:
    """MB of memory that are free; None where the machine does not say."""
    free = None
    try:
        free = next(int(line.split()[1]) / 1000 for line in MEMINFO.read_text().splitlines() if line.startswith("MemAvailable"))
    except (OSError, ValueError, StopIteration):
        pass
    try:
        room = (int((CGROUP / "memory.max").read_text()) - int((CGROUP / "memory.current").read_text())) / 1e6
        free = room if free is None else min(free, room)
    except (OSError, ValueError):  # no container, or one with no limit
        pass
    return free


def side_by_side() -> int:
    """How many draw at once: each wants a processor and half of another for its ffmpeg, and room in memory."""
    free = _free()
    return max(1, min(8, int(machine.threads() / 1.5), UNKNOWN if free is None else int(free / EACH)))


def spoken(seconds: float) -> str:
    minutes = seconds / 60
    return "less than a minute" if minutes < 0.8 else "about a minute" if minutes < 1.4 else f"about {round(minutes)} minutes"


def draw(design: Path, held: dict, out: Path, work: Path, sound: Path | None = None, say=print, cover: Path | None = None) -> Whole:
    """Draw the whole clip to `out`, with its sound. `work` keeps the pieces until it is whole."""
    work = Path(work)
    folder = work / f"pieces-{_mark(design, held)}"
    for old in work.glob("pieces-*") if work.is_dir() else ():  # of a design or of words that are no more
        if old != folder:
            shutil.rmtree(old, ignore_errors=True)
    path, fps = write_held(held, folder), int(held.get("fps") or FPS)
    begun = time.monotonic()
    workers = [Worker(path, design)]
    try:
        first = workers[0]
        after, total = first.about["after"], float(held["length"]) + first.about["after"]
        many = max(1, round(total * fps))
        long = max(1, round(PIECE * fps))
        pieces = [(n, a, min(a + long, many)) for n, a in enumerate(range(0, many, long))]
        left = [p for p in pieces if not (folder / f"{p[0]:03d}.mp4").is_file()]
        if left:
            probe = [first.ask(do="frame", t=many / fps * share, to=str(folder / "probe.rgb"))["took"] for share in (0.12, 0.5, 0.86)]
            at_once = min(side_by_side(), len(left))
            each = sum(probe) / len(probe) * (0.85 if machine.threads() > 1 else 1.0) + (0.02 if machine.threads() > 1 else 0.09)  # and what ffmpeg takes
            pictures = sum(b - a for _, a, b in left)
            say(f"drawing {total:.0f} seconds, {pictures} pictures: {spoken(pictures * each / at_once + 5)}"
                + (f". {len(pieces) - len(left)} of its {len(pieces)} pieces are there from before, and it goes on after them" if len(left) < len(pieces) else "")
                + ". If it is stopped, it goes on where it was")
            _all(workers, path, design, folder, left, at_once, say, pictures)
        if cover:
            at = first.about.get("cover")
            at = at if at is not None else (held["words"][min(len(held["words"]) - 1, 4)][1] if held["words"] else total / 2)
            first.ask(do="frame", t=min(max(0.0, at), total - 0.05), to=str(folder / "cover.rgb"))
            from PIL import Image

            Image.frombytes("RGB", (W, H), (folder / "cover.rgb").read_bytes()).save(cover, quality=92)
    finally:
        for worker in workers:
            worker.close()
    listed = folder / "pieces.txt"
    listed.write_text("".join(f"file '{n:03d}.mp4'\n" for n, _, _ in pieces), encoding="utf-8")
    with_sound = ["-i", sound, "-map", "0:v", "-map", "1:a:0", "-af", f"apad=whole_dur={many / fps:.3f}", "-c:a", "aac", *media.AAC_CODER, "-b:a", "192k", "-ar", "48000", "-ac", "2"] if sound else ["-an"]
    media.ffmpeg("-f", "concat", "-safe", "0", "-i", listed, *with_sound, "-c:v", "copy", "-t", f"{many / fps:.3f}", "-movflags", "+faststart", out)
    notes = checks.of_file(out, many / fps, bool(sound))
    shutil.rmtree(folder, ignore_errors=True)
    say(f"drawn in {time.monotonic() - begun:.0f} seconds: {out}")
    return Whole(Path(out), Path(cover) if cover else None, many / fps, notes)


def _all(workers: list, path: Path, design: Path, folder: Path, left: list, at_once: int, say, pictures: int) -> None:
    """Draw the pieces that are not there, a few side by side."""
    todo: queue.Queue = queue.Queue()
    for piece in left:
        todo.put(piece)
    wrong: list = []
    made: dict[int, int] = {}  # the pictures that are drawn of each piece
    began = time.monotonic()
    told = [began]
    lock = threading.Lock()
    drawing, tries = [at_once], [None] * 3  # how many draw, and how often the last of them waits for a thread

    def far(n: int, many: int) -> None:
        with lock:
            made[n] = many
            now, drawn = time.monotonic(), sum(made.values())
            if now - told[0] > 45 and drawn < 0.99 * pictures:
                told[0] = now
                say(f"{round(100 * drawn / pictures)}% is drawn, {spoken((now - began) * (pictures - drawn) / drawn)} to go")

    def one(worker) -> None:
        try:
            while not wrong:
                with lock:
                    try:
                        n, first, last = todo.get_nowait()
                    except queue.Empty:
                        drawing[0] -= 1
                        return
                try:
                    if worker is None:
                        worker = Worker(path, design)
                        with lock:
                            workers.append(worker)
                    worker.ask(do="part", first=first, last=last, to=str(folder / f"{n:03d}.mp4"), threads=1 if at_once > 1 or machine.threads() < 2 else 2,
                               told=lambda got: far(n, got["at"] + 1 - first) if "at" in got else None)
                    far(n, last - first)
                except Exception as err:
                    if not (isinstance(err, media.Crowded) or media.short_of_threads(str(err))):
                        raise
                    # The machine had no thread to spare: fewer go on, and the last of them waits a while and tries again.
                    if worker is not None:
                        worker.close()
                        worker = None
                    with lock:
                        todo.put((n, first, last))
                        if drawing[0] > 1:
                            drawing[0] -= 1
                            return
                    if not tries:
                        raise media.crowded() from None
                    tries.pop()
                    time.sleep(WAIT)
        except BaseException as err:
            wrong.append(err)

    threads = [threading.Thread(target=one, args=(workers[0] if n == 0 else None,), daemon=True) for n in range(at_once)]
    for thread in threads:
        thread.start()
    while any(thread.is_alive() for thread in threads):
        for thread in threads:
            thread.join(0.3)
        if wrong:
            for worker in list(workers):
                worker.close()
    if wrong:
        raise wrong[0]


def moving(video: Path, out: Path, wide: int = 390, rate: int = 12, most: float = 7e6) -> Path:
    """A clip as a moving picture without sound (an animated WebP), for a chat that shows no video."""
    for quality in (62, 48, 34, 22):
        media.ffmpeg("-i", video, "-vf", f"fps={rate},scale={wide}:-2:flags=lanczos,hqdn3d=3:2:4:4", "-c:v", "libwebp_anim", "-quality", str(quality), "-compression_level", "4", "-loop", "0", "-an", out)
        if Path(out).stat().st_size < most:
            break
    return Path(out)
