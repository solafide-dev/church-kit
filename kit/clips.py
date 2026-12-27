"""Clips: short pieces of a sermon, each a record of its own (contracts/types/clip.json).

A clip names its sermon and where it begins and ends, in seconds of the sermon's transcript.
The sermon goes on being worked on: its recording is cut, its transcript corrected, its title
changed. So a clip keeps the words that were there when it was chosen (`said`), and is looked
at against the sermon as it is now (`under`): the same, moved, or changed. What was made of it
shows the sermon through `flows.digest`, which asks here (`mark`).

Whoever draws a clip gets everything it is made of from `material`.
"""

from __future__ import annotations

import difflib
from pathlib import Path

from . import contracts, copies, history, records
from .punctuation import plain

KIND = "clip"
SIZE = (1080, 1920)
FPS = 30
THE_SAME = 0.5  # of the shorter of two stretches: shared by more than this, they are one clip twice


def sermon_of(clip: dict) -> dict | None:
    """The sermon it is a piece of, or None when there is no such sermon any more."""
    ref = clip.get("sermon") or ""
    if ref and records.path_for(ref).exists():
        return records.read(ref)
    return records.known_as(ref, records.every()) if ref else None


def of_sermon(ref: str) -> list[dict]:
    """Every clip of a sermon, in the order they are in it."""
    return sorted((c for c in records.every(on=KIND) if c.get("sermon") == ref), key=lambda c: (c.get("stretch") or {}).get("start", 0))


def is_clip(record: dict | None) -> bool:
    return record is not None and records.kind_of(record) == KIND


# Where it is in the sermon ----------------------------------------------------------------


def said_in(transcript: dict | None, start: float, end: float, words: list[list] = ()) -> str:
    """What a transcript has between two times. The words of a sentence that an end falls in are
    shared out by their own times where those are known (`words`), and by their length otherwise."""
    from . import edges

    out = []
    for segment in (transcript or {}).get("segments") or []:
        if segment[1] <= start or segment[0] >= end:
            continue
        if start <= segment[0] and segment[1] <= end:
            out.append(segment[2])
        else:
            timed, _ = edges.timed(segment, list(words))
            out.append(" ".join(w[2] for w in timed if start <= (w[0] + w[1]) / 2 < end))
    return " ".join(" ".join(out).split())


def recording_mark(sermon: dict) -> str:
    """The fingerprint of the recording a sermon was taken in with, where it is known."""
    return next((r["fingerprint"] for r in records.recordings(sermon) if r.get("fingerprint")), "")


def filled(stretch: dict, sermon: dict) -> dict:
    """A stretch with what the kit writes down itself: the words there, and which recording."""
    from . import edges

    start, end = round(float(stretch["start"]), 2), round(float(stretch["end"]), 2)
    said = said_in(records.read_transcript(sermon), start, end, edges.words_in(records.work_folder(sermon)))
    mark = recording_mark(sermon)
    return {"start": start, "end": end, **({"said": said} if said else {}), **({"of": mark} if mark else {})}


def _tokens(text: str) -> list[str]:
    return [t for t in (plain(w) for w in text.split()) if t]


def _alike(one: str, other: str) -> bool:
    """Whether two readings of a stretch are the same words, but for one at either end, which a
    hair's difference in time can add or leave out."""
    a, b = _tokens(one), _tokens(other)
    if not a or not b:
        return a == b
    match = difflib.SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b))
    return match.size >= max(len(a), len(b)) - 2 and match.size >= 1


def under(clip: dict, sermon: dict | None = None) -> dict:
    """The clip's stretch against its sermon as it is now: {"state", "now", "to"}. The state is
    "same"; "moved", with `to` the stretch where the same words are now; "changed", with `now`
    the words that are there; or "gone": there is no sermon, or no transcript of it."""
    sermon = sermon or sermon_of(clip)
    transcript = records.read_transcript(sermon) if sermon else None
    stretch = clip.get("stretch") or {}
    if transcript is None or "start" not in stretch:
        return {"state": "gone", "now": ""}
    from . import edges

    heard = edges.words_in(records.work_folder(sermon))
    now = said_in(transcript, stretch["start"], stretch["end"], heard)
    if not stretch.get("said") or _alike(stretch["said"], now):
        return {"state": "same", "now": now}
    if to := _found(stretch, transcript, heard):
        return {"state": "moved", "now": now, "to": to}
    return {"state": "changed", "now": now}


def _found(stretch: dict, transcript: dict, heard: list[list]) -> dict | None:
    """Where the words of a stretch are now, when they are there once and once only, and take as
    long to say as they did."""
    from . import edges

    wanted = _tokens(stretch["said"])
    every = [(plain(w[2]), w) for s in transcript["segments"] for w in edges.timed(s, heard)[0]]
    every = [(p, w) for p, w in every if p]
    names = [p for p, _ in every]
    # The first and the last word may be another by a hair's difference: what is between them tells.
    inner = wanted[1:-1] if len(wanted) > 6 else wanted
    skip = 1 if len(wanted) > 6 else 0
    places = [i - skip for i in range(len(names) - len(inner) + 1) if names[i:i + len(inner)] == inner]
    if len(places) != 1:
        return None
    first, last = max(places[0], 0), min(places[0] + len(wanted) - 1, len(every) - 1)
    start, end = every[first][1][0], every[last][1][1]
    length = stretch["end"] - stretch["start"]
    if abs((end - start) - length) > 3:
        return None
    return {"start": round(start, 2), "end": round(start + length, 2)}


def mark(clip: dict) -> list:
    """What a clip's stretch shows of its sermon, for `flows.digest`: the words that are there now,
    and the recording, when it is known to be another than the one the clip was taken from."""
    sermon = sermon_of(clip)
    stretch = clip.get("stretch") or {}
    where = [stretch.get("start"), stretch.get("end")]
    if sermon is None:
        return [*where, "gone"]
    held = under(clip, sermon)
    if held["state"] == "gone":  # its transcript is not here: nothing is known to have changed
        return where
    now = recording_mark(sermon)
    return [*where, *([] if held["state"] == "same" else [_tokens(held["now"])]), *([now] if stretch.get("of") and now and now != stretch["of"] else [])]


def details(sermon: dict | None) -> dict:
    """What a clip may show of its sermon."""
    return {k: sermon[k] for k in ("title", "passage", "speaker", "date") if (sermon or {}).get(k)}


# Never twice ------------------------------------------------------------------------------


def shared(one: dict, other: dict) -> float:
    """How much of the shorter of two stretches is in the other too, from 0 to 1."""
    if not one or not other:
        return 0.0
    both = min(one["end"], other["end"]) - max(one["start"], other["start"])
    return max(both, 0) / max(min(one["end"] - one["start"], other["end"] - other["start"]), 0.01)


def twin(clip: dict, place: str = "") -> dict | None:
    """Another clip of the same sermon that is the same piece of it; with `place`, one that was
    posted there."""
    for other in of_sermon(clip.get("sermon") or ""):
        if other["id"] != clip.get("id") and shared(clip.get("stretch"), other.get("stretch")) > THE_SAME and (not place or copies.posted(other, place)):
            return other
    return None


# What it is made of -----------------------------------------------------------------------


def words(phrases: list) -> list[list]:
    """The timed words one after another, without their phrases and lines."""
    return [w for phrase in phrases for line in phrase for w in line]


def material(clip: dict) -> dict:
    """Everything a clip is drawn from:

        {"ref": "clip/...", "title": its own title, "church": the church's name,
         "sermon": {"id", "title", "passage", "speaker", "date"}, each where there is one,
         "from": 447.28, "to": 482.1, "length": 34.82,      in the sermon's recording
         "phrases": [[[[0.12, 0.57, "Imagine"], ...], ...], ...],   phrase, line, word
         "sound": Path of its sound, 48000 samples a second, two channels, `length` long,
         "quiet": [[3.32, 3.52], ...]}                       the silences, where they were measured

    Times are in seconds from the clip's own beginning. A clip that lacks one of them has None."""
    import json

    from .settings import settings

    sermon, stretch = sermon_of(clip), clip.get("stretch") or {}
    heard = records.file_of(clip, "heard")
    return {
        "ref": records.ref(clip), "title": clip.get("title") or "", "church": settings()["church"]["name"],
        "sermon": {**({"id": sermon["id"]} if sermon else {}), **details(sermon)},
        "from": stretch.get("start"), "to": stretch.get("end"),
        "length": round(stretch["end"] - stretch["start"], 2) if stretch else None,
        "phrases": clip.get("timed_words"), "sound": records.file_of(clip, "sound"),
        "quiet": json.loads(Path(heard).read_text(encoding="utf-8")).get("quiet", []) if heard else [],
    }
