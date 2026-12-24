"""A sermon's media, everywhere the recording exists, and its posts, what was put out.

`media` is a list: a livestream, the episode cut from it, the original in a folder. Each says
where it is (`at`), how long the whole file is, and where the sermon is in it
(`sermon_bounds`), which is there as soon as the file is measured: 0 and its last second,
until somebody says otherwise. `posts` is a list too: each says where it went (`at`), when,
with which words, and which media it carried, when it carried one.

Times in the transcript, the sections and the subtitles are counted on one copy, which the
transcript names (`timed_on`). For another copy the kit shifts them by the difference of the
two starts: the same sermon begins at both. While the work is going on, the transcript is
usually timed on the working recording, and `timed_on` is then "recording".
"""

from __future__ import annotations

import re

from . import history, progress

WORKING = "recording"  # `timed_on`, for a transcript of the recording in work/
MEASURED = "measure"  # the tool a source names, when a copy was only measured
CARRIED = "shift"  # and when where the sermon is was worked out from another copy
APART = 2.0  # seconds two copies may differ in length before it is worth saying

_YOUTUBE = re.compile(r"^https://(?:www\.|m\.)?(?:youtube\.com/|youtu\.be/)")
_VIDEO_ID = re.compile(r"(?:[?&]v=|youtu\.be/|/(?:live|shorts|embed)/)([\w-]{11})")

MEDIA_KEYS = ("id", "at", "kind", "url", "file_url", "bytes", "id_there", "duration", "sermon_bounds", "shift", "play")
POST_KEYS = ("at", "when", "media", "url", "id_there", "title", "words")


def _in_order(entry: dict, keys: tuple[str, ...]) -> dict:
    return {**{k: entry[k] for k in keys if k in entry}, **{k: v for k, v in entry.items() if k not in keys}}


# Media ---------------------------------------------------------------------------------


def media(record: dict, at: str = "") -> list[dict]:
    """Every copy of the recording, or those in one place."""
    return [m for m in record.get("media") or [] if not at or m.get("at") == at]


def one(record: dict, media_id: str) -> dict | None:
    return next((m for m in media(record) if m["id"] == media_id), None)


def known_there(record: dict, place: str, id_there: str) -> bool:
    """Whether this is the sermon a place knows by this id of its own."""
    return bool(id_there) and any(e.get("at") == place and e.get("id_there") == id_there for e in (*media(record), *posts(record)))


def youtube_id(entry: dict) -> str:
    """A copy's video id on YouTube, or "" when it is not there."""
    if entry.get("at") != "youtube" and not _YOUTUBE.match(entry.get("url") or ""):
        return ""
    found = _VIDEO_ID.search(entry.get("url") or "")
    return entry.get("id_there") or (found.group(1) if found else "")


def playable(record: dict) -> list[dict]:
    """Every way the sermon can be played, in the order its media are written: each is
    {"kind": "audio" | "youtube", "media": its id, "place": where it is, "offset": seconds to
    add to the transcript's times, "url", "link": its page there, and "id" for YouTube}."""
    out = []
    for m in media(record):
        if m.get("play") is False:
            continue
        way = {"media": m["id"], "place": m["at"], "offset": shift(record, m["id"]), "link": m.get("url", "")}
        if video := youtube_id(m):
            out.append({"kind": "youtube", **way, "id": video, "url": m.get("url") or f"https://www.youtube.com/watch?v={video}"})
        if m.get("file_url"):
            out.append({"kind": "audio", **way, "url": m["file_url"]})
    return out


def free_id(record: dict, wanted: str) -> str:
    used = {m["id"] for m in media(record)} | {WORKING}
    return next(c for c in (wanted, *(f"{wanted}-{n}" for n in range(2, len(used) + 3))) if c not in used)


def whole_file(duration: float) -> dict:
    return {"start": 0, "end": duration}


def add_media(record: dict, entry: dict, *, by: str, tool: str = "", model: str = "", at: str = "") -> str:
    """Add a copy, or put what is new on the one it is: the same `id`, or the same id in the
    same place. Returns its `id`. Where the sermon is in it is measured from `duration`, until
    it is said."""
    entry = {k: v for k, v in entry.items() if v not in (None, "")}
    held = one(record, entry["id"]) if entry.get("id") else None
    if held is None and entry.get("id_there"):
        held = next((m for m in media(record, entry["at"]) if m.get("id_there") == entry["id_there"]), None)
    if held is None:
        held = {"id": free_id(record, entry.get("id") or entry["at"])}
        record.setdefault("media", []).append(held)
        fresh = True
    else:
        fresh = False
    new = {k: v for k, v in entry.items() if k != "id" and held.get(k) != v}
    if not new and not fresh:
        return held["id"]
    held.update(new)
    history.set_source(record, f"media.{held['id']}", by, tool, model, at)
    spot = f"media.{held['id']}.sermon_bounds"
    if "sermon_bounds" in new:
        history.set_source(record, spot, by, tool, model, at)
    elif held.get("duration") and ("sermon_bounds" not in held or measured_only(record, held["id"]) and held["sermon_bounds"]["start"] == 0):
        held["sermon_bounds"] = whole_file(held["duration"])
        history.set_source(record, spot, "tool", MEASURED, at=at)
    tidy = _in_order(held, MEDIA_KEYS)
    held.clear()
    held.update(tidy)
    return held["id"]


def measured_only(record: dict, media_id: str) -> bool:
    """Whether where the sermon is in a copy is only the length of the file: nobody has said."""
    if media_id == WORKING:
        return history.source(progress.of(record), f"{WORKING}.sermon_bounds").get("tool", MEASURED) == MEASURED
    return history.source(record, f"media.{media_id}.sermon_bounds").get("tool") == MEASURED


# Where the sermon is, and how long --------------------------------------------------------


def _clock(record: dict) -> dict:
    """What the transcript's times are counted on: a copy, the working recording, or, when
    that is kept nowhere, the transcript's own note of where the sermon is."""
    transcript = record.get("transcript") or {}
    on = transcript.get("timed_on", "")
    if on == WORKING or not on and not transcript:
        return (hasattr(record, "work") and progress.file(record, WORKING)) or {}
    return (one(record, on) if on else transcript) or {}


def bounds(record: dict) -> dict | None:
    """Where the sermon is, in seconds of the transcript: {"start", "end"}. None when no file
    of it has been measured."""
    return _clock(record).get("sermon_bounds") or None


def trims(record: dict) -> dict | None:
    """The same, only when it leaves something of the recording out: before or after the
    sermon there is more of the file, by more than a second."""
    held, clock = bounds(record), _clock(record)
    if not held:
        return None
    length = clock.get("duration") or (record.get("transcript") or {}).get("duration") or 0
    return held if held["start"] > 1 or length and held["end"] < length - 1 else None


def shift(record: dict, media_id: str) -> float:
    """Seconds to add to the transcript's times when playing this copy."""
    entry = one(record, media_id) or {}
    if "shift" in entry:
        return entry["shift"]
    clock = _clock(record)
    if clock is entry or not clock.get("sermon_bounds") or not entry.get("sermon_bounds"):
        return 0
    return round(entry["sermon_bounds"]["start"] - clock["sermon_bounds"]["start"], 2)


def length(record: dict) -> float:
    """How long the sermon is, in seconds: end less start of the copy its transcript is timed
    on, or of the first that has been measured. 0 when none has."""
    for held in (_clock(record), *media(record)):
        if b := held.get("sermon_bounds"):
            return round(b["end"] - b["start"], 2)
    return 0


def lengths_differ(record: dict) -> list[tuple[str, float]]:
    """The copies and the sermon's length in each, when they are not the same."""
    found = [(m["id"], round(m["sermon_bounds"]["end"] - m["sermon_bounds"]["start"], 1)) for m in media(record) if m.get("sermon_bounds")]
    return found if found and max(n for _, n in found) - min(n for _, n in found) > APART else []


def set_bounds(record: dict, new: dict, *, by: str, tool: str = "", model: str = "", at: str = "") -> None:
    """Say where the sermon is, in seconds of the transcript. It is the same sermon in every
    copy, so where it is in the others moves with it, but for one a person has given."""
    clock, transcript = _clock(record), record.get("transcript") or {}
    apart = {m["id"]: shift(record, m["id"]) for m in media(record)}
    if not clock and transcript:
        clock = transcript
    if not clock:
        raise SystemExit(f"{record['id']} has no recording and no transcript yet, so there is nothing to say where the sermon is in.")
    clock["sermon_bounds"] = {"start": new["start"], "end": new["end"]}
    for m in media(record):
        spot = f"media.{m['id']}.sermon_bounds"
        if m is clock:
            history.set_source(record, spot, by, tool, model, at)
            continue
        by_hand = "sermon_bounds" in m and history.given_by(record, spot) == "person"
        if not by_hand:
            start, end = new["start"] + apart[m["id"]], new["end"] + apart[m["id"]]
            if m.get("duration"):
                end = min(end, m["duration"])
            if end <= max(start, 0):
                m["shift"] = apart[m["id"]]
                continue
            m["sermon_bounds"] = {"start": round(max(start, 0), 2), "end": round(end, 2)}
            history.set_source(record, spot, "tool", CARRIED, at=at)
        m.pop("shift", None)
        if shift(record, m["id"]) != apart[m["id"]]:  # it begins later than the sermon does, so its start does not say it
            m["shift"] = apart[m["id"]]
    if clock is transcript:
        history.set_source(record, "transcript.sermon_bounds", by, tool, model, at)
    elif hasattr(record, "work") and clock is progress.file(record, WORKING):
        history.set_source(progress.of(record), f"{WORKING}.sermon_bounds", by, tool, model, at)


# Posts ---------------------------------------------------------------------------------


def posts(record: dict, at: str = "") -> list[dict]:
    """What was put out, or what was put out in one place."""
    return [p for p in record.get("posts") or [] if not at or p.get("at") == at]


def posted(record: dict, at: str) -> dict | None:
    """The first post in a place, or None: the kit looks here so that nothing is posted twice."""
    return next(iter(posts(record, at)), None)


def link(record: dict, post: dict) -> str:
    """A post's address: its own, or that of the copy it carried."""
    return post.get("url") or (one(record, post.get("media", "")) or {}).get("url") or ""


def first_out(record: dict) -> str:
    """When the sermon first went out, as far as is known; ""."""
    from datetime import datetime

    times = [p["when"] for p in posts(record) if p.get("when")]
    return min(times, key=lambda t: datetime.fromisoformat(t).timestamp()) if times else ""


def add_post(record: dict, post: dict, *, by: str, tool: str = "", model: str = "", at: str = "") -> dict:
    """Add a post, or put what is new on the one it is: the same copy, the same id or the same
    address in the same place, or the only one there that gave none of them."""
    post = {k: v for k, v in post.items() if v not in (None, "")}
    marks = ("media", "id_there", "url")
    here = posts(record, post["at"])
    held = next((p for p in here if any(post.get(k) and p.get(k) == post[k] for k in marks)), None)
    if held is None and len(here) == 1 and not any(here[0].get(k) for k in marks):
        held = here[0]
    if held is None:
        record.setdefault("posts", []).append(held := {})
    new = {k: v for k, v in post.items() if held.get(k) != v}
    if new:
        tidy = _in_order({**held, **new}, POST_KEYS)
        held.clear()
        held.update(tidy)
        if set(new) - {"title", "words"}:
            history.set_source(record, f"posts.{post['at']}", by, tool, model, at)
    return held
