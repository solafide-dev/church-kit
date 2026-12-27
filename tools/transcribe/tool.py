"""Transcribe a sermon's recording with Whisper."""

from __future__ import annotations

import tempfile
import time
from pathlib import Path

from kit import edges, hearing, machine, media, sound, unheard

from . import whisper

_loaded: dict[tuple, whisper.Whisper] = {}


def hint(job) -> str:
    """What the recogniser is told to expect: the church's own `hint`, and nothing when it
    has none. Whisper takes a hint as text it has already heard, and with one it leaves out
    a sentence now and then, most often a reading of Scripture, so the kit no longer sends
    one of its own."""
    return str(job.settings.get("hint") or "").strip()


def minutes_for_an_hour(job) -> tuple:
    """By the processors it will have. In order, an hour took about 40 minutes on 4 of them and
    22 on 12; a slower machine takes longer, and so does a service with many songs. How long it
    takes on a graphics card is not measured. Hearing again what was guessed adds a tenth to a third."""
    hour = 1.2 * 60 * (0.2 + 1.8 / machine.threads(most=True))
    return (2 if _card(job.settings["device"]) else hour * 0.8), hour * 1.6


def _card(device: str) -> bool:
    if device == "cpu":
        return False
    try:
        import ctranslate2

        return ctranslate2.get_cuda_device_count() > 0
    except Exception:  # not installed, or no graphics card's libraries
        return False


def _model(settings) -> whisper.Whisper:
    key = (settings["model"], settings["device"], settings["batch_size"])
    if key not in _loaded:  # kept between sermons: loading the model takes longer than a short sermon
        _loaded[key] = whisper.Whisper(settings["model"], device=settings["device"], batch_size=settings["batch_size"] or None)
    return _loaded[key]


def _measured(job, file, levels: list[float]) -> dict:
    """What there is to know of the recording (kit.sound), said here. It is kept, and what a person
    should know is said again at each pause that comes before the recording is posted."""
    try:
        found = sound.keep(job.work, file, levels)
    except media.MediaError as failed:  # not worth stopping for
        job.log(f"caution: the recording's channels could not be measured ({failed})")
        return {}
    for line in sound.cautions(found):
        job.log(f"caution: {line}")
    return found


def words_in(settings, part) -> list:
    """The words in a few seconds of sound, for hearing the ends of a cut again (kit.edges)."""
    levels = unheard.loudness(part)
    with tempfile.TemporaryDirectory() as folder:
        if one := sound.cancelling(sound.channels(part), levels):
            part = sound.one_channel(part, one, Path(folder))
            levels = unheard.loudness(part)
        file, _ = sound.for_hearing(part, levels, Path(folder))
        reading = _model(settings).reading(file, settings["language"])
    words = [w for line in reading.alone(0, reading.length) if not line.unsure for w in line.words]
    return hearing.place(words, unheard.sound(levels))


def run(job) -> dict:
    settings = job.settings
    model = _model(settings)
    started = time.time()
    file = job.needs["recording"]["file"]
    levels = unheard.loudness(file)
    found = _measured(job, file, levels)
    with tempfile.TemporaryDirectory(dir=job.work) as folder:  # the louder copy, gone when it has been read
        if found.get("cancel"):
            job.log(f"its {found['cancel']} channel alone is transcribed; the recording itself is not changed")
            file = sound.one_channel(file, found["cancel"], Path(folder))
            levels = unheard.loudness(file)
        copy, louder = sound.for_hearing(file, levels, Path(folder))
        if louder:
            job.log(f"the recording is very quiet, so a copy made {louder:.0f} dB louder is transcribed; the recording itself is not changed")
        reading = model.reading(copy, settings["language"], hint(job))
    result, words = hearing.transcribe(reading, unheard.sound(levels))
    edges.keep_words(job.work, edges.joined(words))  # in work/ only: where a cut may fall
    if not result["segments"]:
        raise SystemExit("No speech was found in the recording.")
    wall = max(time.time() - started, 0.001)
    job.log(f"{result['duration'] / 60:.0f} minutes of sound in {wall:.0f}s ({result['duration'] / wall:.0f}x), {len(result['segments'])} sentences")
    for line in sound.broken(result):
        job.log(f"caution: {line}")
    if result["filled"]:
        job.log(f"transcribed again on their own, because the first pass left them without words: "
                f"{', '.join(f'{round(b - a)} seconds at {unheard.clock(a)}' for a, b in result['filled'])}")
    if result.get("invented"):
        job.log(f"left out {len(result['invented'])} line{'s' if len(result['invented']) != 1 else ''} Whisper was unsure of, or said again and again, "
                f"most often one it makes up in music or a pause: "
                + "; ".join(f"{unheard.clock(a)} \"{text[:60]}\"" for a, _b, text in result["invented"][:8])
                + (" and more" if len(result["invented"]) > 8 else ""))
    if result["unheard"]:
        job.log(f"still without words, though there is sound (music, noise, or speech that cannot be made out; "
                f"listen there if it matters): {unheard.describe(result['unheard'])}")
    return {"transcript": {"model": settings["model"], **result}}


def model_here(settings) -> bool:
    """For the set-up check: is the Whisper model on this machine? No network."""
    try:
        return whisper.model_path(settings["model"]) is not None
    except (ImportError, SystemExit):  # faster-whisper not installed, or no such model: said elsewhere
        return False


def open_for(settings, file):
    """A piece of sound, open to be heard by itself with the church's own model: a function that gives
    the words between two times in it, each [begins, ends, text] (kit.clip_words)."""
    reading = _model(settings).reading(file, settings["language"])

    def alone(start: float, end: float) -> list[list]:
        return edges.joined([w for line in reading.alone(start, end) if not line.unsure for w in line.words])

    return alone
