"""The two ends of a sermon cut from a longer recording: which words are kept there and
which are left out, so that a person can be asked about words and not about times.

A transcript has a time for each sentence only. Two files in the sermon's folder in work/,
on the machine that did the work and never sent anywhere, say more:

- `words.json`: when each word was said, as the transcriber heard it (`keep_words`);
- `cut.json`: what the last cut left out, which file it was cut from, and which recording and
  transcript it left, so that the sermon can be cut again a few seconds longer or shorter
  without being transcribed or read again (`whole`).

Neither is needed. Without the times of the words, the words around an end can be heard
again (`uv run kit edges SERMON`), a few seconds of the recording and not all of it.
"""

from __future__ import annotations

import difflib
import json
import math
import shutil
import tempfile
from pathlib import Path

from . import flows, media, progress, records, tools, unheard
from .punctuation import plain
from .text import clock, lasting

WORDS, CUT = "words.json", "cut.json"
ASIDE = "cut-aside.json"  # both of a cut just made, until the record says that it was
SHOWN = 12  # words said on each side of an end
AROUND = 12.0  # seconds heard again on each side of an end
BELOW_SPEECH = 20  # decibels below the loud part of what is around an end that still count as speech
KNOWN = 0.5  # how much of a sentence must be found among the words heard for their times to be its own


# The times of the words -----------------------------------------------------------------


def joined(words: list) -> list[list]:
    """Words as the transcriber gives them, each with its spaces taken off: a part with no
    space before it ("-two") belongs to the word before."""
    out: list[list] = []
    for start, end, text in words:
        if out and text[:1].strip():
            out[-1][1], out[-1][2] = round(float(end), 2), out[-1][2] + text.rstrip()
        elif text.strip():
            out.append([round(float(start), 2), round(float(end), 2), text.strip()])
    return out


def _read(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def keep_words(folder: Path, words: list[list]) -> None:
    records.write_json(folder / WORDS, {"words": words})


def words_in(folder: Path) -> list[list]:
    return (_read(folder / WORDS) or {}).get("words") or []


def timed(segment: list, words: list[list]) -> tuple[list[list], bool]:
    """Each word of a sentence with its time, and whether that is known. The words heard are
    matched by what they are and not only by when, so a transcript a person has corrected
    keeps its words, and times that belong to something else are not taken. When it is not
    known, the sentence's time is shared out by the length of its words."""
    start, end, text = segment[:3]
    tokens = text.split()
    near = [w for w in words if w[1] > start - 1 and w[0] < end + 1]
    found: dict[int, list] = {}
    match = difflib.SequenceMatcher(None, [plain(t) for t in tokens], [plain(w[2]) for w in near], autojunk=False)
    for i, j, size in match.get_matching_blocks():
        found.update({i + k: near[j + k] for k in range(size)})
    known = bool(tokens) and len(found) >= KNOWN * len(tokens)
    if not known:
        found = {}
    out, total, at = [], sum(len(t) for t in tokens) or 1, 0
    for i, token in enumerate(tokens):
        if i in found:
            out.append([found[i][0], found[i][1], token])
        elif known:  # between the ones on either side of it
            low = out[-1][1] if out else start
            high = next((found[k][0] for k in range(i, len(tokens)) if k in found), end)
            out.append([low, max(low, high), token])
        else:
            out.append([start + (end - start) * at / total, start + (end - start) * (at + len(token)) / total, token])
        at += len(token)
    return out, known


def _middle(word: list) -> float:
    return (word[0] + word[1]) / 2


def crossing(segments: list[list], start: float, end: float, words: list[list]) -> list[list]:
    """The sentences that an end falls inside, where it is not known which of their words
    come before it."""
    return [s for s in segments if any(s[0] + 0.5 < at < s[1] - 0.5 for at in (start, end)) and not timed(s, words)[1]]


def divided(segments: list[list], start: float, end: float, words: list[list]) -> tuple[list[list], list[list], list[list]]:
    """The sentences before, inside and after a sermon. One that an end falls inside is
    divided there, so that each part has the words said in it and no others."""
    before, inside, after = [], [], []
    for segment in segments:
        a, b, text = segment[:3]
        if b <= start:
            before.append(segment)
        elif a >= end:
            after.append(segment)
        elif start <= a and b <= end:
            inside.append(segment)
        else:
            tokens, known = timed(segment, words)
            if not known and not any(a + 0.5 < at < b - 0.5 for at in (start, end)):  # a hair over: whole, where most of it is
                middle = _middle(segment)
                (before if middle < start else after if middle >= end else inside).append(segment)
                continue
            parts = ([t for t in tokens if _middle(t) < start], [t for t in tokens if start <= _middle(t) < end],
                     [t for t in tokens if _middle(t) >= end])
            for part, where in zip(parts, (before, inside, after)):
                if part:
                    first = a if part[0] is tokens[0] else part[0][0]
                    last = b if part[-1] is tokens[-1] else part[-1][1]
                    where.append([round(first, 2), round(max(first, last), 2), " ".join(t[2] for t in part)])
    return before, inside, after


# What a cut left out --------------------------------------------------------------------


def keep_cut(folder: Path, held: dict) -> None:
    records.write_json(folder / CUT, held)


def set_aside(folder: Path, held: dict, words: list[list]) -> None:
    """What a cut left out and the words of the sermon it made, until `cut_is_written`."""
    records.write_json(folder / ASIDE, {"cut": held, "words": words})


def cut_is_written(record: dict) -> None:
    """The record has the cut that was just made: what was set aside is now what holds."""
    folder = records.work_folder(record)
    if new := _read(folder / ASIDE):
        keep_cut(folder, new["cut"])
        keep_words(folder, new["words"])
        (folder / ASIDE).unlink(missing_ok=True)


def _take_up(record: dict) -> None:
    """What a cut set aside and was stopped before it could put in place, when the record has
    that very cut: the time of the run is on its step, and the transcript is the one it made."""
    new = _read(records.work_folder(record) / ASIDE)
    if (new and any(new["cut"].get("at") == entry.get("done", "") for name in progress.flows(record) for entry in progress.steps(record, name).values())
            and new["cut"]["made"] == (record.get("transcript") or {}).get("made")):
        cut_is_written(record)


def whole(record: dict) -> tuple[dict | None, str]:
    """What the sermon was last cut from, with the file's full path in `path`; or None, and
    why it cannot be cut from that again, in a sentence."""
    _take_up(record)
    folder = records.work_folder(record)
    held = _read(folder / CUT)
    if not held:
        return None, "What it was cut from is not known on this machine."
    # A cut and a levelled copy keep the fingerprint of the recording they come from.
    if next(iter(records.recordings(record)), {}).get("fingerprint") != held["of"]:
        return None, "Its recording is not the one the cut left: another was given since, and cutting the longer recording again would drop it."
    if (record.get("transcript") or {}).get("made") != held["made"]:
        return None, "Its transcript is not the one the cut left: another was given or made since, and cutting the longer recording again would drop it."
    path = folder / held["recording"]["file"]
    if not path.is_file():
        return None, (f"The longer recording is gone from work/. If someone has it, the same file, put it back at "
                      f"work/{records.ref(record)}/{held['recording']['file']}: nothing is then transcribed or read again.")
    if path.stat().st_size != held["size"]:
        return None, f"The longer recording, work/{records.ref(record)}/{held['recording']['file']}, was written over since."
    return {**held, "path": str(path)}, ""


def moved(rows: list[list], by: float) -> list[list]:
    return [[round(max(r[0] + by, 0), 2), round(r[1] + by, 2), *r[2:]] for r in rows]


def put_back(segments: list[list], held: dict) -> list[list]:
    """The whole recording's sentences: the sermon's as they are now, with what a person has
    corrected since, between those the cut left out. A sentence the cut divided is one
    again."""
    out: list[list] = []
    for part, joins in ((held["before"], False), (moved(segments, held["start"]), held["divided"][0]), (held["after"], held["divided"][1])):
        if joins and out and part:
            out[-1], part = [out[-1][0], part[0][1], f"{out[-1][2]} {part[0][2]}"], part[1:]
        out += part
    return out


# Saying what is at each end ---------------------------------------------------------------


def _cut_step(flow: flows.Flow | None) -> flows.Step | None:
    return next((s for s in flow.steps.values() if "sermon_bounds" in flows.changes(s)), None) if flow else None


def lead(flow: flows.Flow | None) -> tuple[float, float]:
    """The seconds the flow's cut keeps before the start and after the end it is given."""
    step = _cut_step(flow)
    values = flows.settings(step) if step else {}
    return float(values.get("lead_in") or 0), float(values.get("lead_out") or 0)


def cutting(record: dict) -> flows.Flow | None:
    """The flow it is on that cuts its recording, or the first it is on."""
    known = flows.every()
    mine = [known[n] for n in flows.names_on(record) if n in known]
    return next((f for f in mine if _cut_step(f)), mine[0] if mine else None)


def around(record: dict) -> dict | None:
    """What is needed to say what is at each end of a sermon: the sentences and the words of
    the longer recording, the file, and the ends. For a cut that is to come, and, when there
    is none, for the one that was made."""
    flow = cutting(record)
    bounds, transcript = records.get(record, "sermon_bounds"), records.get(record, "transcript")
    if not records.is_sermon(record) or not transcript:
        return None
    folder = records.work_folder(record)
    if bounds and bounds.get("of") != "whole":
        file, segments, words = (records.get(record, "recording") or {}).get("file"), transcript["segments"], words_in(folder)
        length = transcript["duration"]
    else:
        held, _ = whole(record)
        if held is None:
            return None
        file, segments, words, length = held["path"], put_back(transcript["segments"], held), held["words"], held["length"]
    start, end = (bounds["start"], bounds["end"]) if bounds else (held["start"], held["end"])
    if bounds:
        start, end = max(start - lead(flow)[0], 0), min(end + lead(flow)[1], length)
    return {"start": start, "end": end, "segments": segments, "words": words, "length": length,
            "file": file if file and Path(file).is_file() else "", "to_come": bool(bounds), "folder": folder}


def _at(seconds: float) -> str:
    return f"{clock(seconds)} ({seconds:.1f} s)"


FAR = 60.0  # seconds without a word after which what is said next is far off, and that is told too
BARE = 1.5  # seconds of sound with no word, kept beside the sermon's first or last word, that are told of


def lines(segments: list[list], words: list[list], start: float, end: float, file: str = "") -> list[str]:
    """The last words left out and the first kept at the start, and the last kept and the
    first left out at the end, each with its time."""
    near = []
    for at in (start, end):
        # Before and after a song the words are minutes away, and they are the last and the next all the same.
        before_it, after_it = [n for n, s in enumerate(segments) if s[1] <= at - FAR][-1:], [n for n, s in enumerate(segments) if s[0] >= at + FAR][:1]
        near += [*before_it, *(n for n, s in enumerate(segments) if s[1] > at - FAR and s[0] < at + FAR), *after_it]
    near = [segments[n] for n in sorted(set(near))]
    all_words = [w for s in near for w in timed(s, words)[0]]
    quote = lambda some: '"' + " ".join(w[2] for w in some) + '"'
    before = [w for w in all_words if _middle(w) < start][-SHOWN:]
    inside = [w for w in all_words if start <= _middle(w) < end]
    after = [w for w in all_words if _middle(w) >= end][:SHOWN]
    first, last = inside[:SHOWN], inside[-SHOWN:]
    if not inside:
        return [f"no words are kept between {_at(start)} and {_at(end)}"]
    left = ["The transcript has no words before them.", "The transcript has no words after them."]
    if before:
        left[0] = f"Last words left out before them: {quote(before)}, until {_at(before[-1][1])}."
        if (gap := first[0][0] - before[-1][1]) > FAR:
            left[0] += f" Between the two are {lasting(gap)} with no words in the transcript (a song, most often, or quiet)."
    if after:
        left[1] = f"First words left out after them: {quote(after)}, from {_at(after[0][0])}."
        if (gap := after[0][0] - last[-1][1]) > FAR:
            left[1] += f" Between the two are {lasting(gap)} with no words in the transcript (a song, most often, or quiet)."
    out = [f"the sermon starts at {_at(start)}. First words kept: {quote(first)}, from {_at(first[0][0])}. {left[0]}",
           f"it ends at {_at(end)}. Last words kept: {quote(last)}, until {_at(last[-1][1])}. {left[1]}"]
    for n, (at, word) in enumerate(((start, first[0]), (end, last[-1]))):
        if crossing(near, at, at, words):
            out[n] += " It falls inside a sentence, and which of its words are kept is not known, only guessed."
        elif file and (levels := _levels(file, at)):
            out[n] += _heard_there(levels, at, word, all_words, "end" if n else "start")
    return out


def _heard_there(levels: tuple[float, list[float]], at: float, word: list, words: list[list], name: str) -> str:
    """What the sound says about an end that its words do not."""
    begin, measured = levels
    sounding = speaking(measured)
    i = round((at - begin) / unheard.HOP)
    said = ""
    a, b = (at, word[0]) if name == "start" else (word[1], at)
    between = sounding[max(round((a - begin) / unheard.HOP), 0): max(round((b - begin) / unheard.HOP), 0)]
    if b - a >= BARE and between and sum(between) >= len(between) / 2:
        said = f" About {lasting(b - a)} of sound with no words (music, most often) {'come before the first' if name == 'start' else 'follow the last'} of them, and are kept."
    both = lambda heard: i >= 2 and any(heard[i - 2:i]) and any(heard[i:i + 2])
    # In the middle of a word less is asked: a word has soft places, and the room does not say words.
    within = any(w[0] + 0.1 < at < w[1] - 0.1 for w in words) and both(unheard.sound(measured))
    if within or both(sounding):
        if within or any(w[0] - 0.3 < at < w[1] + 0.3 for w in words):
            said += " There is sound at that moment and no pause, so a word may be cut short."
        elif not said:
            said = " There is sound at that moment and no pause, though no word is near: music, most often."
    return said


def _levels(file: str, at: float) -> tuple[float, list[float]] | None:
    """The loudness around a moment, and when it begins."""
    begin = max(at - 15, 0)
    try:
        return begin, unheard.loudness(file, begin, at - begin + 15)
    except (media.MediaError, OSError):
        return None


def speaking(levels: list[float]) -> list[bool]:
    """Which measurements of half a minute around an end are speech or music, and not the room.
    A room can be as near as 27 dB to who speaks in it, so more is asked than of sound at
    all (kit.unheard), and never less than a little above the quietest moments there."""
    ranked = sorted(level for level in levels if level > -math.inf)
    if not ranked:
        return [False] * len(levels)
    loud, floor = ranked[min(len(ranked) - 1, int(len(ranked) * 0.95))], ranked[int(len(ranked) * 0.1)]
    least = min(max(loud - BELOW_SPEECH, floor + 6), loud - 6)
    return [level > least for level in levels]


def said(record: dict) -> list[str]:
    """`lines` for a sermon as it stands. Empty when nothing is to be cut and nothing was."""
    held = around(record)
    if not held:
        if (records.get(record, "sermon_bounds") or {}).get("of") == "whole" and (why := whole(record)[1]):
            return [f"it cannot be cut as was asked. {why} `uv run kit unset {records.ref(record)} sermon_bounds` leaves the sermon as it is cut now"]
        return []
    out = lines(held["segments"], held["words"], held["start"], held["end"], held["file"])
    if held["to_come"] and any("only guessed" in line for line in out):
        out.append(f"before you ask, run `uv run kit edges {records.ref(record)}`: it hears those few seconds again and says which words they are")
    return out


def said_of_another(record: dict) -> list[str]:
    """What a person said of where the sermon is, when another recording has come since."""
    before = (progress.file(record, records.WORKING) or {}).get("before")
    return [f"another recording has come since a person said where the sermon is. They said from {_at(before['start'])} to {_at(before['end'])}, "
            "of the one before, and that is not taken for this one. Ask them where it is here"] if before else []


def to_tell(flow: flows.Flow, step: flows.Step, record: dict) -> list[str]:
    """What a person is told at a pause about the cut: at each pause before it, and at the
    pauses after it when none comes before."""
    cut = _cut_step(flow)
    given = records.has(record, "sermon_bounds")
    if cut is None or flows.closed(flow, record) and not given:
        return []
    pauses = [a for a in flows.ancestors(flow, cut.id) if flow.steps[a].is_pause]
    if step.id in pauses:
        return [*said_of_another(record), *(said(record) if given else [])]
    return said(record) if not pauses and cut.id in flows.ancestors(flow, step.id) and not given else []


# Hearing the ends again -----------------------------------------------------------------


def hear(file: str | Path, start: float, end: float) -> list[list] | None:
    """The words in a few seconds of a recording, each with its time in the whole of it, by
    the kit's own transcriber. None when it is not set up on this machine, or its model has
    not been downloaded."""
    tool = tools.get("transcribe")
    if tools.lacking(tool) or shutil.which("ffmpeg") is None:
        return None
    code, settings = tools.module(tool), tools.settings_for(tool)
    if not code.model_here(settings):
        return None
    start = max(start, 0)
    with tempfile.TemporaryDirectory() as folder:
        part = Path(folder) / "part.wav"
        media.ffmpeg("-ss", f"{start:.2f}", "-i", file, "-t", f"{end - start:.2f}", "-vn", "-ar", "16000", part)
        return moved(joined(code.words_in(settings, part)), start)


def with_heard(words: list[list], new: list[list], start: float, end: float) -> list[list]:
    """The words, with those heard again in a stretch in place of the ones there."""
    return sorted([w for w in words if not start <= _middle(w) < end] + new, key=lambda w: w[0])


def main(record: dict) -> int:
    """`kit edges SERMON`: hear the few seconds around each end again, and say what is there."""
    ref, held = records.ref(record), around(record)
    recording = records.get(record, "recording")
    if held and held["to_come"]:
        file, ends, length = held["file"], (held["start"], held["end"]), held["length"]
    else:  # nothing is to be cut: the recording's own first and last seconds
        file, length = (recording or {}).get("file") or "", (recording or {}).get("duration") or 0
        ends = (0, length)
    if not file or not Path(file).is_file() or not length:
        raise SystemExit(f"{ref}: its recording is not on this machine, so its ends cannot be heard.")
    found = []
    for at in ends:
        begin, stop = max(at - AROUND, 0), min(at + AROUND, length)
        new = hear(file, begin, stop)
        if new is None:
            raise SystemExit("The kit's transcriber is not set up on this machine, or its model is not here yet: `uv run kit tool transcribe` says "
                             "what is missing. Listen to the ends of the recording instead.")
        found.append((begin, stop, new))
    print(f"{ref}: heard again, with when each word begins, in seconds of {'the longer' if held and held['to_come'] else 'the'} recording")
    for name, at, (begin, stop, new) in zip(("start", "end"), ends, found):
        row = [f"{w[0]:.1f} {w[2]}" for w in new if _middle(w) < at] + [f"|{at:.1f} {name}|"] + [f"{w[0]:.1f} {w[2]}" for w in new if _middle(w) >= at]
        print(f"  {name}: " + "  ".join(row))
    if held and held["to_come"]:
        words = held["words"]
        for begin, stop, new in found:
            # A word at the very edge of what was heard may be half a word: what was there stays.
            words = with_heard(words, [w for w in new if begin + 0.5 <= _middle(w) < stop - 0.5], begin + 0.5, stop - 0.5)
        if records.get(record, "sermon_bounds").get("of") == "whole":
            keep_cut(held["folder"], {**_read(held["folder"] / CUT), "words": words})
        else:
            keep_words(held["folder"], words)
        for line in said(record):
            print(f"  {line}")
        now = {end: round(records.get(record, "sermon_bounds")[end], 1) for end in ("start", "end")}
        print(f"  To move an end: uv run kit set {ref} sermon_bounds '{json.dumps(now)}', with the seconds you want.")
    return 0
