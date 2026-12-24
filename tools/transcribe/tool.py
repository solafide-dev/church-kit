"""Transcribe a sermon's recording with Whisper."""

from __future__ import annotations

import tempfile
import time
from pathlib import Path

from kit import edges, hearing, media, sound, unheard

from . import whisper

_loaded: dict[tuple, whisper.Whisper] = {}


def hint(job) -> str:
    """What the recogniser is told to expect: the church's own `hint`, and nothing when it
    has none. Whisper takes a hint as text it has already heard, and with one it leaves out
    a sentence now and then, most often a reading of Scripture, so the kit no longer sends
    one of its own."""
    return str(job.settings.get("hint") or "").strip()


def minutes_for_an_hour(job) -> tuple:
    return 1, 60  # with a graphics card, and on a small hosted machine


def _model(settings) -> whisper.Whisper:
    key = (settings["model"], settings["device"], settings["batch_size"])
    if key not in _loaded:  # kept between sermons: loading the model takes longer than a short sermon
        _loaded[key] = whisper.Whisper(settings["model"], device=settings["device"], batch_size=settings["batch_size"] or None)
    return _loaded[key]


def _cautions(job, file, levels: list[float]) -> list[str]:
    """What a person should know of the recording (kit.sound). It is kept, and said again at
    each pause that comes before the recording is posted."""
    try:
        return sound.cautions(sound.keep(job.work, file, levels))
    except media.MediaError as failed:  # not worth stopping for
        return [f"the recording's channels could not be measured ({failed})"]


def words_in(settings, part) -> list:
    """The words in a few seconds of sound, for hearing the ends of a cut again (kit.edges)."""
    levels = unheard.loudness(part)
    with tempfile.TemporaryDirectory() as folder:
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
    for line in _cautions(job, file, levels):
        job.log(f"caution: {line}")
    with tempfile.TemporaryDirectory(dir=job.work) as folder:  # the louder copy, gone when it has been read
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
