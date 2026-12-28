"""Helpers for tools that handle recordings: looking at a file, running ffmpeg, and
downloading."""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
import urllib.request
from contextlib import contextmanager
from datetime import date
from pathlib import Path

from . import locks, machine
from .web import trust

AGENT = "church-kit/1.0"

# Given wherever ffmpeg may write AAC. In ffmpeg 9.1 both other ways of choosing how each
# moment is coded ("nmr", its own choice, and "twoloop", the one before that) can search for
# ever on some recordings. "fast" always ends, and every version has it. Where the sound is
# not AAC, ffmpeg passes over it.
AAC_CODER = ["-aac_coder", "fast"]
STUCK = 120  # seconds with no progress at all after which ffmpeg is stopped


class MediaError(RuntimeError):
    pass


class Crowded(MediaError):
    """This machine had no thread to spare for ffmpeg. Nothing is wrong with what it was given."""


def short_of_threads(said: str) -> bool:
    """Whether a program ended because the machine gave it no more threads, in the words it has for that."""
    return any(sign in said for sign in ("pthread_create", "can't start new thread", "Resource temporarily unavailable", "Cannot create thread"))


def crowded() -> Crowded:
    """That error, said so that whoever reads it knows what to do."""
    now = machine.crowded()
    return Crowded("this machine is too busy just now: it gave ffmpeg, or a program that draws, no more threads" + (f" ({now})" if now else "")
                   + ". Nothing is wrong with the recording or the design. Run it again when less is being done here: what is done already is kept. "
                   "`at_once = 1` under [work] in church.toml has the kit do one thing at a time")


def failed(said: str) -> MediaError:
    """What ffmpeg said as it failed, as an error; in plain words where the machine was the reason."""
    if short_of_threads(said):
        return crowded()
    return MediaError(f"ffmpeg failed: {said or 'it ended before its last picture'}")


def need(program: str) -> str:
    found = shutil.which(program)
    if not found:
        raise MediaError(f"{program} is not installed on this machine. Install ffmpeg (ffmpeg.org) and try again.")
    return found


def probe(path: Path) -> dict:
    """What a media file is: {"kind": "audio" | "video", "duration": seconds, "width",
    "height"}. A picture attached to an audio file (cover art) does not make it a video."""
    done = subprocess.run(
        [need("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if done.returncode != 0:
        raise MediaError(f"{path.name} cannot be read as audio or video: {done.stderr.strip()[-300:]}")
    info = json.loads(done.stdout)
    streams = info.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")]
    if not video and not any(s.get("codec_type") == "audio" for s in streams):
        raise MediaError(f"{path.name} has no audio or video in it.")
    out = {"kind": "video" if video else "audio", "duration": round(float(info.get("format", {}).get("duration") or 0), 2)}
    if video:
        out.update(width=video[0].get("width"), height=video[0].get("height"))
    return out


def square(source: Path, target: Path, size: int = 1400) -> Path:
    """A square copy of a sermon's picture, for a place that crops art to a square
    (Spotify's episode art). Nothing is cut off: the picture is set in the middle of a
    square of its own ground colour (the commonest colour along its edge), then made
    `size` pixels a side."""
    from PIL import Image

    with Image.open(source) as opened:
        picture = opened.convert("RGB")
    width, height = picture.size
    edge = [picture.getpixel((x, y)) for x in range(0, width, max(1, width // 64)) for y in (0, height - 1)]
    edge += [picture.getpixel((x, y)) for y in range(0, height, max(1, height // 64)) for x in (0, width - 1)]
    alike: dict[tuple, list] = {}  # edge colours, grouped where they differ only slightly
    for colour in edge:
        alike.setdefault(tuple(v // 8 for v in colour), []).append(colour)
    commonest = max(alike.values(), key=len)
    ground = tuple(round(sum(c[i] for c in commonest) / len(commonest)) for i in range(3))
    side = max(width, height)
    canvas = Image.new("RGB", (side, side), ground)
    canvas.paste(picture, ((side - width) // 2, (side - height) // 2))
    target.parent.mkdir(parents=True, exist_ok=True)
    canvas.resize((size, size), Image.LANCZOS).save(target, "JPEG", quality=90)
    return target


def fingerprint(path: Path) -> str:
    """What tells one recording from another whatever it is called: the SHA-256 of its
    bytes. Two recordings with the same name (every week's "Sunday service.mp3") are
    told apart by this, never by the name."""
    import hashlib

    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        while chunk := source.read(1 << 20):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def ffmpeg(*args: str) -> str:
    """Run ffmpeg, replacing any file it is told to write. Returns what it printed, which
    some filters report their measurements in."""
    done = run_ffmpeg(*args)
    if done.returncode != 0:
        raise failed(done.stderr.strip()[-600:])
    return done.stderr


def run_ffmpeg(*args: str) -> subprocess.CompletedProcess:
    """Run ffmpeg to its end, however long that takes, unless it stops getting anywhere.
    Every run of ffmpeg in the kit goes through here. A fault in ffmpeg can leave it
    running for ever with nothing more written, and only a kill it cannot refuse ends it."""
    program = need("ffmpeg")
    args = [str(a) for a in args]
    target = Path(args[-1])
    # "-", an address and a device are written to as they are; so is a pattern ("frame-%03d.jpg").
    if target.name.startswith("-") or ":" in target.name or "%" in target.name or args[-1] == os.devnull or target.exists() and not target.is_file():
        return _run_ffmpeg(program, args, None if args[-1] == "-" else target)
    # A run that was stopped may have left an ffmpeg behind that is still writing. So each
    # writes to a name of its own, which becomes the target only once it is whole.
    with _own(target) as part:
        done = _run_ffmpeg(program, [*args[:-1], str(part)], part)
        if done.returncode == 0 and part.exists():
            part.replace(target)
        return done


@contextmanager
def _own(target: Path):
    """A name beside `target` that no other run of the kit has, with the same ending. What
    runs that are gone left under such names is cleared away."""
    held = mine = None
    try:
        for n in range(100):
            part = target.with_name(f"{target.stem}.part{n}{target.suffix}")
            if mine and not part.exists():
                break
            if (lock := locks.take(str(target.resolve()), f"part{n}")) is None:
                continue
            try:
                part.unlink(missing_ok=True)
            except OSError:  # Windows, while the ffmpeg that was left behind has it open
                locks.let_go(lock)
                continue
            if mine:
                locks.let_go(lock)
            else:
                held, mine = lock, part
        if mine is None:
            raise MediaError(f"no file could be begun beside {target}: every name for one is in use.")
        yield mine
    finally:
        if held:
            try:
                mine.unlink(missing_ok=True)
            except OSError:
                pass
            locks.let_go(held)


_running: set[subprocess.Popen] = set()  # every ffmpeg this process has started and not seen end


@contextmanager
def ending_ffmpeg():
    """While the kit runs a command: when it is told to stop, stop its ffmpeg first."""
    def stop(told, frame):
        for each in list(_running):
            each.kill()
        if told == signal.SIGINT:
            signal.default_int_handler(told, frame)
        signal.signal(told, signal.SIG_DFL)
        os.kill(os.getpid(), told)

    before = {}
    if threading.current_thread() is threading.main_thread():
        for name in ("SIGTERM", "SIGHUP", "SIGINT"):
            told = getattr(signal, name, None)
            if told and signal.getsignal(told) in (signal.SIG_DFL, signal.default_int_handler):  # not where it is ignored (nohup)
                before[told] = signal.signal(told, stop)
    try:
        yield
    finally:
        for told, was in before.items():
            signal.signal(told, was)


def _run_ffmpeg(program: str, args: list[str], target: Path | None) -> subprocess.CompletedProcess:
    # Left to itself ffmpeg takes a thread for every processor the host has, whatever this
    # container may use and whatever is being done beside it. Said for reading, for the
    # filters, and for writing.
    threads = str(machine.threads())
    args = ["-filter_threads", threads, "-threads", threads, *args[:-1], "-threads", threads, args[-1]]
    before = _stamp(target)
    with tempfile.TemporaryDirectory(prefix="kit-ffmpeg-") as folder:
        told, out, err = (Path(folder) / name for name in ("progress", "out", "err"))
        with out.open("wb") as to_out, err.open("wb") as to_err:
            running = subprocess.Popen([program, "-hide_banner", "-nostdin", "-y", "-progress", str(told), *args],
                                       stdout=to_out, stderr=to_err)
            _running.add(running)
            try:
                reached, still = None, 0
                while True:
                    try:
                        running.wait(timeout=1)
                        break
                    except subprocess.TimeoutExpired:
                        pass
                    # The file counts too: at the end of a video ffmpeg moves its index to
                    # the front, and says nothing while it does.
                    now = (_reached(told), _stamp(target))
                    # Seconds are counted here, not read from a clock, so that a machine
                    # that slept does not look like an ffmpeg that stopped.
                    reached, still = (now, 0) if now != reached else (reached, still + 1)
                    if still >= STUCK:
                        break
            finally:
                stuck = running.poll() is None
                if stuck:
                    running.kill()
                    running.wait()
                _running.discard(running)
        if stuck:
            removed = target is not None and _stamp(target) not in (None, before)
            if removed:
                target.unlink()
            raise MediaError(
                f"ffmpeg got stuck: it was still running, but had got no further for {STUCK} seconds, so it was stopped"
                f"{' and its half-made file removed' if removed else ''}. This machine has {ffmpeg_version()}. "
                "Run the step again. If it gets stuck again, install another version of ffmpeg (ffmpeg.org).")
        return subprocess.CompletedProcess(running.args, running.returncode, *(
            said.read_text(encoding="utf-8", errors="replace") for said in (out, err)))


def _stamp(path: Path | None) -> tuple | None:
    """What changes about a file when it is written to, or None when there is no file."""
    try:
        about = path.stat() if path else None
    except OSError:
        return None
    return (about.st_size, about.st_mtime_ns) if about else None


def _reached(told: Path) -> dict:
    """How far ffmpeg last said it had got. It goes on writing its progress while it is
    stuck, so only the figures that move with the work are kept, not its speed."""
    try:
        with told.open("rb") as source:
            source.seek(max(source.seek(0, 2) - 4000, 0))
            lines = source.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return {}
    pairs = (line.partition("=") for line in lines[:-1])  # the last may be half written
    return {key: value.strip() for key, _, value in pairs if key in ("frame", "out_time", "total_size")}


def ffmpeg_version() -> str:
    """'ffmpeg version 9.1', as ffmpeg names itself."""
    try:
        done = subprocess.run([need("ffmpeg"), "-version"], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=20)
        return done.stdout.splitlines()[0].partition(" Copyright")[0].strip()
    except (OSError, subprocess.TimeoutExpired, IndexError):
        return "an ffmpeg that does not say its version"


def download(url: str, dest: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=120, context=trust()) as resp, open(dest, "wb") as out:
                while chunk := resp.read(1 << 20):
                    out.write(chunk)
            return
        except OSError:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


def fetch(url: str, limit: int = 8_000_000) -> tuple[str, bytes]:
    """A small file from the web as (mime type, bytes)."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60, context=trust()) as resp:
        return resp.headers.get_content_type(), resp.read(limit)


def picture(value: dict | None) -> tuple[str, bytes] | None:
    """A sermon's picture as (mime type, bytes) for something that will look at it, or
    None when it cannot be had. `value` is the picture piece: {"file"} or {"url"}. For a
    YouTube thumbnail the large one is tried first, since it reads better."""
    if not value:
        return None
    if value.get("file"):
        path = Path(value["file"])
        kinds = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
        return (kinds[path.suffix.lower()], path.read_bytes()) if path.exists() and path.suffix.lower() in kinds else None
    urls = [value.get("url", "")]
    if "i.ytimg.com/vi/" in urls[0]:
        urls.insert(0, urls[0].rsplit("/", 1)[0] + "/maxresdefault.jpg")
    for url in filter(None, urls):
        try:
            mime, data = fetch(url)
        except OSError:
            continue
        if mime in ("image/jpeg", "image/png", "image/webp"):
            return mime, data
    return None


_ISO = re.compile(r"(?<!\d)(\d{4})[-_.]?(\d{2})[-_.]?(\d{2})(?!\d)")


def date_in(name: str) -> str:
    """A date written in a file's name as year, month, day (2026-03-08 or 20260308), or ""."""
    for year, month, day in _ISO.findall(name):
        try:
            found = date(int(year), int(month), int(day))
        except ValueError:
            continue
        if 1990 <= found.year <= 2100:
            return found.isoformat()
    return ""


# A video picture by picture ----------------------------------------------------------------


class Film:
    """An ffmpeg that takes pictures through a pipe, or gives them. A picture is its bytes, red, green
    and blue, row by row. One that stops taking or giving them is stopped, as any other ffmpeg is."""

    def __init__(self, args: list[str], size: int, writes: bool):
        self.size, self._err = size, tempfile.TemporaryFile()
        self._since, self._stuck = 0.0, False  # when the picture under way was begun; 0 between two
        self.running = subprocess.Popen([need("ffmpeg"), "-hide_banner", "-nostats", "-loglevel", "error", "-y", *map(str, args)],
                                        stdin=subprocess.PIPE if writes else subprocess.DEVNULL, stdout=subprocess.DEVNULL if writes else subprocess.PIPE, stderr=self._err, bufsize=0 if writes else size)
        _running.add(self.running)
        self._over = threading.Event()
        threading.Thread(target=self._watch, daemon=True).start()

    def _watch(self) -> None:
        while not self._over.wait(2):
            if self._since and time.monotonic() - self._since > STUCK:
                self._stuck = True
                self.running.kill()
                return

    def _failed(self) -> MediaError:
        if self._stuck:
            return MediaError(f"ffmpeg got stuck: it took no further picture for {STUCK} seconds, so it was stopped. This machine has {ffmpeg_version()}. Run the step again.")
        self.running.wait()
        self._err.seek(0)
        return failed(self._err.read().decode("utf-8", "replace").strip()[-600:])

    def write(self, picture: bytes) -> None:
        self._since = time.monotonic()
        try:
            held = memoryview(picture)
            while held:
                held = held[self.running.stdin.write(held):]
        except (OSError, ValueError):
            raise self._failed() from None
        finally:
            self._since = 0.0

    def read(self) -> bytes | None:
        """The next picture; None after the last. Raises when ffmpeg ended for another reason than the video's end."""
        self._since = time.monotonic()
        try:
            held = self.running.stdout.read(self.size)
        finally:
            self._since = 0.0
        if self._stuck:
            raise self._failed()
        if held and len(held) == self.size:
            return held
        if self.running.wait():
            raise self._failed()
        return None

    def end(self) -> None:
        """Let it finish what it writes; raises when it could not."""
        if self.running.stdin:
            try:
                self.running.stdin.close()
            except OSError:
                pass
        self._since = time.monotonic()
        self.running.wait()
        self._since = 0.0
        if self.running.returncode:
            raise self._failed()

    def close(self) -> None:
        self._over.set()
        if self.running.poll() is None:
            self.running.kill()
            self.running.wait()
        for pipe in (self.running.stdin, self.running.stdout, self._err):
            try:
                pipe and pipe.close()
            except OSError:
                pass
        _running.discard(self.running)


FILM = ["-c:v", "libx264", "-preset", "faster", "-crf", "19", "-pix_fmt", "yuv420p", "-bf", "2", "-x264-params", "aq-mode=3:rc-lookahead=20",  # aq-mode 3 keeps dark ground from breaking into steps
        "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


@contextmanager
def film_to(target: Path, width: int, height: int, rate: int, threads: int = 1):
    """Write a video without sound picture by picture: `film.write(bytes)` for each. The file is
    there only once it is whole."""
    with _own(Path(target)) as part:
        film = Film(["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", rate, "-threads", threads, "-i", "-", *FILM, "-g", rate * 2, "-threads", threads, "-an", part], width * height * 3, True)
        try:
            yield film
            film.end()
        finally:
            film.close()
        part.replace(target)


def film_from(source: Path, width: int, height: int, rate: int, start: float = 0.0, threads: int = 1) -> Film:
    """The pictures of a video from a time on: `film.read()` until it is None. Close it when done.
    Of a video that has `rate` pictures a second already, the first is the very one that is there at
    that time, also when it was looked up and not read through to, and also when the video's first
    picture stands a little after its beginning."""
    own, late = _pictures_of(Path(source))
    steady = abs(own - rate) < 0.01
    begin = late + (round(start * rate) - 0.5) / rate if steady and start > 0 else start  # half a picture early: the next is the one, whichever way its time is rounded
    keep = ["-vf", f"{'' if steady else f'fps={rate}:start_time=0,'}scale={width}:{height}:flags=bicubic", *(_as_they_come() if steady else [])]
    return Film([*(["-ss", f"{begin:.5f}"] if begin > 0 else []), "-threads", threads, "-i", source, "-map", "0:v:0", *keep, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], width * height * 3, False)


def _as_they_come() -> list[str]:
    """How this ffmpeg is told to leave the pictures as they are: before 5.1 it had another word for it."""
    known = re.search(r"version n?(\d+)\.(\d+)", ffmpeg_version())
    return ["-vsync", "0"] if known and (int(known[1]), int(known[2])) < (5, 1) else ["-fps_mode", "passthrough"]


def _pictures_of(path: Path) -> tuple[float, float]:
    """How many pictures a second a video has, where it is the same all through, and 0 where it is
    not; and how many seconds after the file's beginning its first picture stands."""
    done = subprocess.run([need("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,avg_frame_rate,start_time:format=start_time", "-of", "json", str(path)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        held = json.loads(done.stdout)
        stream = held["streams"][0]
        rates = [float(over) / float(under or 1) for over, _, under in (stream[name].partition("/") for name in ("r_frame_rate", "avg_frame_rate"))]
    except (KeyError, IndexError, ValueError, ZeroDivisionError):
        return 0.0, 0.0
    try:
        late = max(0.0, float(stream["start_time"]) - float(held["format"]["start_time"]))
    except (KeyError, ValueError):
        late = 0.0
    return rates[0] if abs(rates[0] - rates[1]) < 0.01 else 0.0, late


def pictures_a_second(path: Path) -> float:
    """How many pictures a second a video has, where it is the same all through; 0 where it is not."""
    return _pictures_of(Path(path))[0]
