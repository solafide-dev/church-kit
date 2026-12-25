"""Where a transcript has no words though the recording has sound.

Whisper sometimes ends its text for a stretch of a recording early, and what was said
in the rest of that stretch is lost: often a reading of Scripture. Nothing in its output
says so. This measures it from the recording itself: how loud it is, a tenth of a second
at a time, against the times of the words or sentences in the transcript.

A stretch counts when it has at least `LONGEST` seconds of sound with no words. Whisper
sometimes stretches one word over the speech it dropped, so a word, or a sentence of n
words, is taken to cover at most n * `PER_WORD` + 0.5 seconds, ending where it ends.
"""

from __future__ import annotations

import math
from pathlib import Path

from . import media

HOP = 0.1  # seconds in each measurement of loudness
BELOW_LOUDEST = 30  # decibels below the loud part of the recording that still count as sound
LONGEST = 5.0  # seconds of sound with no words that make a stretch worth naming
# Seconds of sound with no words that the transcriber transcribes again on its own. Shorter
# than LONGEST: Whisper drops a single sentence of two or three seconds, and transcribing
# such a stretch again (behind the voice-activity filter, so a pause gives nothing) costs
# little.
REFILL = 2.0
PER_WORD = 0.6  # seconds of speech allowed for each word; a sentence of n words lasts at most n * PER_WORD + 0.5


def loudness(path: Path | str, start: float = 0, length: float | None = None, channel: int | None = None) -> list[float]:
    """The recording's loudness in decibels, one value for each `HOP` seconds; of a part of
    it, when `length` is given. Of all its channels mixed into one, or of one `channel` alone."""
    samples = int(16000 * HOP)
    done = media.run_ffmpeg(
        "-v", "error", *(("-ss", f"{start:.2f}", "-t", f"{length:.2f}") if length else ()), "-i", str(path), "-vn", *(("-ac", "1") if channel is None else ()),
        "-af", f"{'' if channel is None else f'pan=mono|c0=c{channel},'}aresample=16000,asetnsamples=n={samples}:p=0,"
               "astats=metadata=1:reset=1:measure_overall=RMS_level:measure_perchannel=none,"
               "ametadata=mode=print:key=lavfi.astats.Overall.RMS_level:file=-",
        "-f", "null", "-",
    )
    if done.returncode != 0:
        raise media.MediaError(f"ffmpeg could not measure {Path(path).name}: {done.stderr.strip()[-300:]}")
    levels = []
    for line in done.stdout.splitlines():
        if line.startswith("lavfi.astats.Overall.RMS_level="):
            value = line.split("=", 1)[1].strip()
            try:
                levels.append(float(value))
            except ValueError:
                levels.append(-math.inf)
    return levels


def sound(levels: list[float]) -> list[bool]:
    """Which measurements have sound in them: within `BELOW_LOUDEST` decibels of the
    recording's loud parts (the 95th percentile), so a quiet recording is judged against
    itself."""
    if not levels:
        return []
    ranked = sorted(levels)
    loud = ranked[min(len(ranked) - 1, int(len(ranked) * 0.95))]
    return [level > loud - BELOW_LOUDEST for level in levels]


def find(spans: list, heard: list[bool], longest: float | None = None) -> list[list[float]]:
    """[start, end, seconds of sound] for each stretch with at least `longest` seconds of
    sound and no words. `spans` are words or sentences: [start, end, text]."""
    n = len(heard)
    covered = [False] * n
    for start, end, text in spans:
        words = max(len(str(text).split()), 1)
        start = max(start, end - words * PER_WORD - 0.5)
        for i in range(max(int(start / HOP), 0), min(math.ceil(end / HOP), n)):
            covered[i] = True
    out = []
    i = 0
    while i < n:
        if covered[i]:
            i += 1
            continue
        j = i
        while j < n and not covered[j]:
            j += 1
        seconds = sum(heard[i:j]) * HOP
        if seconds >= (longest or LONGEST):
            out.append([round(i * HOP, 1), round(j * HOP, 1), round(seconds, 1)])
        i = j
    return out


def measure(path: Path | str, spans: list) -> list[list[float]]:
    """The stretches of the recording at `path` that have sound and no words in `spans`."""
    return find(spans, sound(loudness(path)))


def clock(seconds: float) -> str:
    seconds = int(seconds)
    return f"{seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}" if seconds >= 3600 else f"{seconds // 60}:{seconds % 60:02d}"


def describe(stretches: list) -> str:
    """'23 seconds at 0:51, 9 seconds at 18:13'"""
    return ", ".join(f"{round(s[2])} seconds at {clock(s[0])}" for s in stretches)
