"""How a recording sounds, as far as it can be measured: how loud it is, where it is silent, and
whether one of its two channels is empty. What is wrong is said to a person before anything is
posted, as a caution and never a stop (`to_tell`), and a recording too quiet for a transcriber to
hear is made louder for it, in a copy (`for_hearing`). The recording is never changed here.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

from . import contracts, days, flows, media, punctuation, records, unheard
from .text import clock, lasting

# The loud parts of a recording are at the 95th percentile of its loudness, a tenth of a second at
# a time. In an ordinary one that is between -10 and -22 dB.
QUIET = -30.0  # dB: a recording whose loud parts are below this is made louder for the transcriber
FAR_TOO_QUIET = -35.0  # dB: and below this a person is told, since who plays it will hardly hear it
AIM = -18.0  # dB: where the loud parts of the louder copy are
EMPTY = 40.0  # dB: a channel this much quieter than the other has nothing in it
CANCEL = 20.0  # dB: mixed into one, two channels lose 6 at the most, unless each holds the other turned round
AT_AN_END = 30.0  # seconds of silence at the start or the end that a person is told of
WITHIN = 60.0  # and between, where there may be a silent prayer
STRAY = 1.0  # seconds: a sound no longer than this, with `AROUND` of quiet before and after it, is part of a silence: a door, a cough
AROUND = 5.0
SIDES = ("left", "right")
HARDLY_HEARD = "whoever plays it as it is will hardly hear it"
KEPT = "sound.json"  # in the sermon's folder in work/: what was measured, and of which file


def loud(levels: list[float]) -> float:
    """How loud the loud parts are. Whole silence is minus infinity."""
    ranked = sorted(levels)
    return ranked[min(len(ranked) - 1, int(len(ranked) * 0.95))] if ranked else -math.inf


# For the transcriber ----------------------------------------------------------------------


def for_hearing(file: Path | str, levels: list[float], folder: Path) -> tuple[Path, float]:
    """The file to be transcribed, and by how many dB it was made louder: the recording itself
    and 0, or, for a very quiet one, a louder copy in `folder`, which the caller removes. What
    stands out in it (a clap) is held down, so that it does not hold the speech down."""
    now = loud(levels)
    if now >= QUIET or now == -math.inf:
        return Path(file), 0.0
    gain = AIM - now
    copy = Path(folder) / "louder.wav"
    media.ffmpeg("-i", file, "-vn", "-ac", "1", "-af", f"volume={gain:.1f}dB:precision=float,alimiter=limit=0.9:level=disabled",
                 "-ar", "16000", "-c:a", "pcm_s16le", copy)
    return copy, round(gain, 1)


def one_channel(file: Path | str, channel: str, folder: Path) -> Path:
    """The left or the right channel by itself, in `folder`, which the caller removes: for a
    recording whose two cancel each other when they are mixed, as a transcriber mixes them."""
    copy = Path(folder) / "one.wav"
    media.ffmpeg("-i", file, "-vn", "-af", f"pan=mono|c0=c{SIDES.index(channel)}", "-ar", "16000", "-c:a", "pcm_s24le", copy)
    return copy


# What is wrong with it --------------------------------------------------------------------


def silences(levels: list[float]) -> list[tuple[float, float]]:
    """Each long stretch with next to no sound: (start, end), in seconds."""
    heard = unheard.sound(levels) if loud(levels) > -math.inf else [False] * len(levels)
    runs: list[list[int]] = []
    for i, is_sound in enumerate(heard):
        if is_sound:
            continue
        if runs and i == runs[-1][1]:
            runs[-1][1] = i + 1
        else:
            runs.append([i, i + 1])
    out: list[list[int]] = []
    enough = lambda run: (run[1] - run[0]) * unheard.HOP >= AROUND
    for run in runs:
        if out and enough(run) and enough(out[-1]) and (run[0] - out[-1][1]) * unheard.HOP <= STRAY:
            out[-1][1] = run[1]
        else:
            out.append(run)
    found = []
    for a, b in out:
        # A few tenths before it that are joined to nothing else are the click of a switch.
        start, end = (0 if a <= 5 else a) * unheard.HOP, (len(levels) if b >= len(levels) - 5 else b) * unheard.HOP
        if end - start >= (AT_AN_END if start == 0 or b >= len(levels) - 5 else WITHIN):
            found.append((round(start, 1), round(end, 1)))
    return found


def channels(file: Path | str) -> list[float]:
    """How loud each channel is over the whole recording, in dB."""
    done = media.run_ffmpeg("-i", str(file), "-vn", "-af", "astats=measure_perchannel=RMS_level:measure_overall=none", "-f", "null", "-")
    if done.returncode != 0:
        raise media.MediaError(f"ffmpeg could not measure {Path(file).name}: {done.stderr.strip()[-300:]}")
    said = [line.rsplit(":", 1)[1].strip() for line in done.stderr.splitlines() if "RMS level dB:" in line]
    return [-math.inf if "inf" in value or "nan" in value else float(value) for value in said]


def cancelling(each: list[float], levels: list[float]) -> str:
    """The louder of two channels that cancel each other when they are mixed into one, whose
    loudness `levels` is; "" for any other recording."""
    if len(each) != 2 or max(each) == -math.inf:
        return ""
    power = sum(10 ** (level / 10) for level in levels if level > -math.inf) / max(len(levels), 1)
    mixed = 10 * math.log10(power) if power else -math.inf
    return SIDES[each.index(max(each))] if max(each) - mixed >= CANCEL else ""


def measured(file: Path | str) -> dict:
    """What `cautions` goes by. Takes some seconds for an hour of sound."""
    return _measured(file, unheard.loudness(file))


def _measured(file: Path | str, levels: list[float]) -> dict:
    each = channels(file)
    cancel = cancelling(each, levels)
    if cancel:  # what there is to measure is in one of them
        levels = unheard.loudness(file, channel=SIDES.index(cancel))
    now = loud(levels)
    empty = ""
    if len(each) == 2 and max(each) > -math.inf and max(each) - min(each) >= EMPTY:
        empty = "left" if each[0] < each[1] else "right"
    return {"length": round(len(levels) * unheard.HOP, 1), "loud": None if now == -math.inf else round(now, 1),
            "silences": silences(levels), "empty": empty, "cancel": cancel}


def _of(file: Path) -> list:
    about = file.stat()
    return [file.name, about.st_size, about.st_mtime_ns]


def keep(folder: Path, file: Path | str, levels: list[float]) -> dict:
    """Measure a sermon's recording from its loudness, and keep what was found beside it."""
    found = _measured(file, levels)
    records.write_json(folder / KEPT, {"of": _of(Path(file)), **found})
    return found


def of(record: dict) -> dict | None:
    """What was measured of a sermon's recording as it is now, measured here when it was not
    before; None when the recording is not on this machine or cannot be measured."""
    path = records.recording_path(record)
    if path is None or not path.is_file():
        return None
    folder = records.work_folder(record)
    try:
        held = json.loads((folder / KEPT).read_text(encoding="utf-8"))
        if held.get("of") == _of(path):
            return held
    except (OSError, ValueError):
        pass
    try:
        return keep(folder, path, unheard.loudness(path))
    except (media.MediaError, OSError):
        return None


def cautions(found: dict, bounds: dict | None = None) -> list[str]:
    """What a person should know of a recording before it is posted, each in a sentence or two.
    With the `bounds` of a sermon still to be cut from it, only what will be in the sermon."""
    if found["loud"] is None:
        return ["the recording is silent from its start to its end"]
    out = []
    for a, b in found["silences"]:
        if bounds:
            at_an_end = a <= bounds["start"] or b >= bounds["end"]
            a, b = max(a, bounds["start"]), min(b, bounds["end"])
            if b - a >= (AT_AN_END if at_an_end else WITHIN):
                out.append(f"the sermon has {lasting(b - a)} of silence in it, from {clock(a)} to {clock(b)} of the longer recording")
        elif a == 0:
            out.append(f"the recording begins with {lasting(b - a)} of silence: the first sound is at {clock(b)}")
        elif b >= found["length"] - 0.5:
            out.append(f"the recording ends with {lasting(b - a)} of silence, from {clock(a)} on")
        else:
            out.append(f"the recording is silent for {lasting(b - a)}, from {clock(a)} to {clock(b)}")
    if found["loud"] < FAR_TOO_QUIET:
        out.append(f"the recording is far too quiet, about {round((AIM - found['loud']) / 5) * 5} dB below an ordinary one: {HARDLY_HEARD}")
    if found.get("cancel"):
        out.append("the recording's two channels cancel each other: each has sound, and mixed into one, as a telephone or a single speaker plays them, next to nothing is left")
    if found["empty"]:
        out.append(f"the recording has sound in its {'right' if found['empty'] == 'left' else 'left'} channel only: with headphones it is heard in one ear")
    return out


def broken(transcript: dict | None, bounds: dict | None = None) -> list[str]:
    """Where a transcript's sentences are broken into bits for long, and were not put right when
    they were read again: that belongs with what a person is told, since the words are shown."""
    words = [(s[0], s[1], w) for s in (transcript or {}).get("segments") or []
             if not bounds or bounds["start"] <= s[0] < bounds["end"] for w in str(s[2]).split()]
    return [f"from {clock(words[a][0])} to {clock(words[b - 1][1])} nearly every sentence of the transcript has five words or fewer: "
            "if the preacher does not speak so there, its full stops are wrong, and it should be read through before it is shown"
            for a, b in punctuation.chopped([w[2] for w in words], punctuation.MANY)]


MADE = re.compile(r"\bA\.?I\.?[- ](?:generated|made|created|voiced?)\b|\b(?i:generated|made|created|read|voiced|spoken|produced) (?i:by|with|using) (?i:an? |the )?(?:A\.?I\b|(?i:artificial intelligence))"
                  r"|\b(?i:synthetic|computer[- ]generated|artificial|cloned) (?i:voice|speech)\b")


def says_it_is_made(sermon: dict | None) -> list[str]:
    """That a recording says of itself, in its first or last minute and a half, that it is made by AI, while
    nothing in its sermon's record says whether it is. A sermon may speak of such things, so it is asked and not taken."""
    if not sermon or "ai_content" in sermon or not (transcript := records.read_transcript(sermon)):
        return []
    rows = transcript.get("segments") or []
    if not rows:
        return []
    line = next((r for r in rows if (r[0] < rows[0][0] + 90 or r[1] > rows[-1][1] - 90) and MADE.search(str(r[2]))), None)
    return [] if line is None else [
        f"the recording says at {clock(line[0])}, \u201c{str(line[2]).strip()[:140]}\u201d, and the sermon's record does not say whether it is made by AI, so no post is marked as that. "
        f"If it is: uv run kit set {sermon['id']} ai_content true. If it is not: uv run kit set {sermon['id']} ai_content false"]


def label_after(steps, record: dict) -> list[str]:
    """What is to be known of a post of what AI made, in a place that takes no label with the video: it is
    put on once the post is up, and the place may refuse it. So the words are to say it themselves."""
    from . import clips, providers

    sermon = clips.sermon_of(record) if clips.is_clip(record) else record
    if not (sermon or {}).get("ai_content"):
        return []
    out = []
    for step in steps:
        place = flows.settings(step).get("place")
        if not flows._posts(step) or not place or (provider := providers.every().get(place)) is None or not provider.offers("posting", "label"):
            continue
        words = (records.written_words(record).get(place) or {}).get("words") or ""
        out.append(f"{provider.title} takes its own label for what AI made only once the post is up. It may refuse it, or not show it, so do not count on it. "
                   + ("The words of the post say that it is made by AI" if MADE.search(words) else "The kit does not find in the words of the post that it is made by AI: let them say so near their beginning"))
    return list(dict.fromkeys(out))


# Telling it -------------------------------------------------------------------------------


def _told(flow: flows.Flow, record: dict) -> list[str]:
    on_sermon = (record.get("type") or contracts.SERMON) == contracts.SERMON
    found = of(record) if on_sermon else None
    bounds = records.get(record, "sermon_bounds") if found else None
    # Bounds of the whole are for cutting again, counted in the longer recording and not in this one.
    out = cautions(found, bounds if bounds and bounds.get("of") != "whole" else None) if found else []
    if any("loudness" in flows.gives(s) and "done" not in (flows.ledger(flow, record).get(s.id) or {}) for s in flow.steps.values()):
        out = [line.replace(HARDLY_HEARD, "the flow makes it louder before it is posted, and its noise with it") for line in out]
    if on_sermon and record.get("transcript"):
        cut = records.get(record, "sermon_bounds")
        out += broken(records.read_transcript(record), cut if cut and cut.get("of") != "whole" else None) + says_it_is_made(record)
    return out


def to_tell(flow: flows.Flow, step: flows.Step, record: dict) -> list[str]:
    """What a person is told of the recording at a pause that comes before it is posted."""
    to_come = [s for s in flow.steps.values() if flows._posts(s) and step.id in flows.ancestors(flow, s.id)]
    return [*_told(flow, record), *label_after(to_come, record), *_as_a_story([s for s in to_come if not days.settled(flow, s, record)], record)] if to_come else []


def _as_a_story(steps, record: dict) -> list[str]:
    from . import clips

    line = clips.told_of_a_story(record) if clips.is_clip(record) and any(flows.tool_of(s).contract.name == "post-a-story" for s in steps) else ""
    return [line] if line else []


def unasked(flow: flows.Flow, step: flows.Step, record: dict) -> list[str]:
    """The same, as a step is about to post it, in a flow that asks nobody first."""
    asked = any(flow.steps[a].is_pause for a in flows.ancestors(flow, step.id))
    if asked or not flows._posts(step):
        return []
    from . import clips

    return [*_told(flow, record), *label_after([step], record), *(says_it_is_made(clips.sermon_of(record)) if clips.is_clip(record) else [])]
