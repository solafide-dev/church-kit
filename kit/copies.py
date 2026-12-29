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
SOUND = ("spotify", "podcast")  # places that take sound and no picture
APART = 2.0  # seconds two copies may differ in length before it is worth saying

_YOUTUBE = re.compile(r"^https://(?:www\.|m\.)?(?:youtube\.com/|youtu\.be/)")
_VIDEO_ID = re.compile(r"(?:[?&]v=|youtu\.be/|/(?:live|shorts|embed)/)([\w-]{11})")

MEDIA_KEYS = ("id", "at", "kind", "url", "file_url", "bytes", "id_there", "duration", "sermon_bounds", "shift", "play")
POST_KEYS = ("at", "when", "media", "url", "id_there", "title", "words")


def _in_order(entry: dict, keys: tuple[str, ...]) -> dict:
    return {**{k: entry[k] for k in keys if k in entry}, **{k: v for k, v in entry.items() if k not in keys}}


def handed_back(place: str, given: dict | None, log=print) -> dict:
    """What a provider's program says of a post, as the record keeps it. The names are the record's own, `id_there` and `when`;
    `id` and `at`, with the time in it, are the older ones, and as good. What it does not say is told: without its id or its
    address a post cannot be told from another when the place is looked at, and may be taken for one that is not there yet."""
    from datetime import datetime

    given = given if isinstance(given, dict) else {}

    def time(value) -> str:
        try:
            return str(value) if "T" in str(value) and datetime.fromisoformat(str(value).replace("Z", "+00:00")) else ""
        except ValueError:
            return ""  # `at` is the place's name in the record's own names

    out = {"at": place, "when": given.get("when") or time(given.get("at")), "url": given.get("url"), "id_there": given.get("id_there") or given.get("id")}
    out = {k: str(v) if k == "id_there" else v for k, v in out.items() if v}
    if lacks := [name for key, name in (("id_there", "the post's id (`id_there`)"), ("url", "its address (`url`)"), ("when", "when it went up (`when`)")) if key not in out]:
        log(f"{place} did not say {' or '.join(lacks)}, so the record does not have it" + ("" if "id_there" in out or "url" in out else ". Look at the place, and note it with `churchkit set`: the post is up, and is not to be put up again"))
    return out


def label_made(job, there: dict) -> bool:
    """Have a place that offers it put its own label for what AI made on a post that is up. Whether it could be
    asked. The post stands whatever comes of it, so a failure is said and stops nothing."""
    try:
        return job.also("label", id=there.get("id") or there.get("id_there") or "", url=there.get("url") or "") is not None
    except Exception as failure:  # noqa: BLE001
        job.log(f"to tell the church: the post is up, and the place's own label for AI could not be put on it: {failure}. Do not post it again for that")
        return True


def others_there(record: dict, place: str, kinds: tuple[str, ...]) -> list[str]:
    """The ids and the addresses that the records of these kinds have for their posts in a place, but for this record's
    own: so that a look at the place does not take a clip for its sermon, nor one clip for another. By both, because
    a post that somebody noted by hand often has the address alone."""
    from . import records

    return [p[k] for kind in kinds for r in records.every(on=kind) if records.ref(r) != records.ref(record)
            for p in posts(r, place) for k in ("id_there", "url") if p.get(k)]


# Media ---------------------------------------------------------------------------------


def media(record: dict, at: str = "") -> list[dict]:
    """Every copy of the recording, or those in one place."""
    return [m for m in record.get("media") or [] if not at or m.get("at") == at]


def one(record: dict, media_id: str) -> dict | None:
    return next((m for m in media(record) if m["id"] == media_id), None)


def known_there(record: dict, place: str, id_there: str) -> bool:
    """Whether this is the sermon a place knows by this id of its own."""
    return bool(id_there) and any(place in (e.get("at"), e.get("id")) and e.get("id_there") == id_there for e in (*media(record), *posts(record)))


def on_youtube(url: str) -> bool:
    return bool(_YOUTUBE.match(url or ""))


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


def the_same(record: dict, entry: dict) -> dict | None:
    """The copy that this says something of: the same `id`; in the same place, the same id
    there or the same address; or the only one in that place, when neither is given."""
    if entry.get("id"):
        return one(record, entry["id"])
    here = media(record, entry["at"])
    video = youtube_id(entry) if on_youtube(entry.get("url") or "") or entry["at"] == "youtube" else ""
    for m in here:
        if any(entry.get(k) and m.get(k) == entry[k] for k in ("id_there", "url", "file_url")) or video and youtube_id(m) == video:
            return m
    if any(entry.get(k) for k in ("id_there", "url", "file_url")):
        return None
    if len(here) > 1:
        raise SystemExit(f"There are {len(here)} copies at {entry['at']}: {', '.join(m['id'] for m in here)}. Say which, with \"id\": \"{here[0]['id']}\".")
    return here[0] if here else None


def add_media(record: dict, entry: dict, *, by: str, tool: str = "", model: str = "", at: str = "") -> str:
    """Add a copy, or put what is new on the one it is (`the_same`). Returns its `id`. Where the sermon is in it is measured from `duration`, until
    it is said."""
    entry = {k: v for k, v in entry.items() if v not in (None, "")}
    held = the_same(record, entry)
    if held is None and entry.get("id") and entry.get("id_there"):  # a tool's name for it, and it is known by another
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
        gave = history.source(progress.of(record), f"{WORKING}.sermon_bounds")
        return not gave or gave.get("tool") == MEASURED
    return history.source(record, f"media.{media_id}.sermon_bounds").get("tool") == MEASURED


# Where the sermon is, and how long --------------------------------------------------------


def timed_by(record: dict) -> dict:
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
    return timed_by(record).get("sermon_bounds") or None


def trims(record: dict) -> dict | None:
    """The same, only when it leaves something of the recording out: before or after the
    sermon there is more of the file, by more than a second."""
    held, clock = bounds(record), timed_by(record)
    if not held:
        return None
    length = clock.get("duration") or (record.get("transcript") or {}).get("duration") or 0
    return held if held["start"] > 1 or length and held["end"] < length - 1 else None


def longer(copy: dict) -> bool:
    """Whether a copy has more in it than the sermon: a livestream, a whole service."""
    held, length = copy.get("sermon_bounds") or {}, copy.get("duration") or 0
    return held.get("start", 0) > 1 or bool(length and held and held["end"] < length - 1)


def shift(record: dict, media_id: str) -> float:
    """Seconds to add to the transcript's times when playing this copy."""
    entry = one(record, media_id) or {}
    if "shift" in entry:
        return entry["shift"]
    clock = timed_by(record)
    if clock is entry or not clock.get("sermon_bounds") or not entry.get("sermon_bounds"):
        return 0
    return round(entry["sermon_bounds"]["start"] - clock["sermon_bounds"]["start"], 2)


def length(record: dict) -> float:
    """How long the sermon is, in seconds: end less start of the copy its transcript is timed
    on, or of the first that has been measured. 0 when none has."""
    for held in (timed_by(record), *media(record)):
        if b := held.get("sermon_bounds"):
            return round(b["end"] - b["start"], 2)
    return 0


def lengths_differ(record: dict) -> list[tuple[str, float]]:
    """The copies and the sermon's length in each, when they are not the same."""
    found = [(m["id"], round(m["sermon_bounds"]["end"] - m["sermon_bounds"]["start"], 1)) for m in media(record) if m.get("sermon_bounds")]
    return found if found and max(n for _, n in found) - min(n for _, n in found) > APART else []


def _keep_apart(record: dict, entry: dict, apart: float) -> None:
    """See that a time in the transcript still falls on the same words of this copy: where
    the two starts do not say how far apart they are, it is written down."""
    entry.pop("shift", None)
    if shift(record, entry["id"]) != apart:
        entry["shift"] = apart


def _carry(record: dict, entry: dict, start: float, end: float, at: str) -> None:
    """Say where the sermon is in one copy, as another tells it, unless a person has."""
    spot = f"media.{entry['id']}.sermon_bounds"
    if "sermon_bounds" in entry and history.given_by(record, spot) == "person":
        return
    if entry.get("duration"):
        end = min(end, entry["duration"])
    if end > max(start, 0):
        entry["sermon_bounds"] = {"start": round(max(start, 0), 2), "end": round(end, 2)}
        history.set_source(record, spot, "tool", CARRIED, at=at)


def set_bounds(record: dict, new: dict, *, by: str, tool: str = "", model: str = "", at: str = "") -> None:
    """Say where the sermon is, in seconds of the transcript. It is the same sermon in every
    copy, so where it is in the others moves with it, but for one a person has given."""
    clock, transcript = timed_by(record), record.get("transcript") or {}
    apart = {m["id"]: shift(record, m["id"]) for m in media(record)}
    if not clock and transcript:
        clock = transcript
    if not clock:  # said before there is a recording: it is of the one to come
        clock = progress.of(record).setdefault("files", {}).setdefault(WORKING, {})
    clock["sermon_bounds"] = {"start": new["start"], "end": new["end"]}
    if by == "person" and hasattr(record, "work"):  # said of this recording now, and not only of the one before
        (progress.file(record, WORKING) or {}).pop("before", None)
    for m in media(record):
        if m is clock:
            history.set_source(record, f"media.{m['id']}.sermon_bounds", by, tool, model, at)
        else:
            _carry(record, m, new["start"] + apart[m["id"]], new["end"] + apart[m["id"]], at)
            _keep_apart(record, m, apart[m["id"]])
    if clock is transcript:
        history.set_source(record, "transcript.sermon_bounds", by, tool, model, at)
    elif hasattr(record, "work") and clock is progress.file(record, WORKING):
        history.set_source(progress.of(record), f"{WORKING}.sermon_bounds", by, tool, model, at)


def cut_to(record: dict, start: float, end: float, *, at: str = "") -> None:
    """The working recording is cut to these seconds of the transcript as it was. Every other
    copy still holds what it held, so the sermon is that much further into it. The transcript
    is timed on the cut recording from here on."""
    apart = {m["id"]: round(shift(record, m["id"]) + start, 2) for m in media(record)}
    if record.get("transcript"):
        record["transcript"]["timed_on"] = WORKING
        record["transcript"].pop("sermon_bounds", None)
        history.drop_source(record, "transcript.sermon_bounds")
    held = progress.of(record).setdefault("files", {}).setdefault(WORKING, {})
    held["sermon_bounds"] = whole_file(round(end - start, 2))
    for m in media(record):
        _carry(record, m, apart[m["id"]], apart[m["id"]] + end - start, at)
        _keep_apart(record, m, apart[m["id"]])


def forget_bounds(record: dict) -> None:
    """Take back what was said of where the sermon is: each copy is measured again."""
    apart, clock = {m["id"]: shift(record, m["id"]) for m in media(record)}, timed_by(record)
    on = (record.get("transcript") or {}).get("timed_on", "")
    length = clock.get("duration") or (record.get("transcript") or {}).get("duration")
    if length:
        clock["sermon_bounds"] = whole_file(length)
    else:
        clock.pop("sermon_bounds", None)
    if clock is record.get("transcript"):
        history.set_source(record, "transcript.sermon_bounds", "tool", MEASURED)
    elif on and on != WORKING:
        history.set_source(record, f"media.{on}.sermon_bounds", "tool", MEASURED)
    else:
        history.set_source(progress.of(record), f"{WORKING}.sermon_bounds", "tool", MEASURED)
    for m in media(record):
        if m is clock:
            continue
        spot = f"media.{m['id']}.sermon_bounds"
        if history.given_by(record, spot) != "person" and m.get("duration"):
            m["sermon_bounds"] = whole_file(m["duration"])
            history.set_source(record, spot, "tool", MEASURED)
        _keep_apart(record, m, apart[m["id"]])


def forget_carried(record: dict) -> None:
    """The recording that said where the sermon is in the other copies is taken away, to be
    given again: what was worked out from it no longer holds, and each is measured again."""
    for m in media(record):
        spot = f"media.{m['id']}.sermon_bounds"
        if history.source(record, spot).get("tool") != CARRIED:
            continue
        m.pop("shift", None)
        m.pop("sermon_bounds", None)
        history.drop_source(record, spot)
        if m.get("duration"):
            m["sermon_bounds"] = whole_file(m["duration"])
            history.set_source(record, spot, "tool", MEASURED)


def untie(record: dict, was: dict) -> None:
    """The copy the transcript was timed on is gone from the record: the transcript keeps
    where the sermon is itself, so that the times in the other copies still hold."""
    transcript = record["transcript"]
    transcript.pop("timed_on", None)
    if was.get("sermon_bounds"):
        transcript["sermon_bounds"] = was["sermon_bounds"]


def settle_clock(record: dict) -> None:
    """The working recording is no longer kept with the record. Its transcript is timed from
    here on by a copy that begins and ends as it did, one that plays before one that does
    not; where there is none, the transcript keeps where the sermon is itself."""
    transcript = record.get("transcript") or {}
    if transcript.get("timed_on") != WORKING:
        return
    held = progress.file(record, WORKING) or {}
    same = [m for m in media(record) if m.get("sermon_bounds") and shift(record, m["id"]) == 0
            and (not m.get("duration") or not held.get("duration") or abs(m["duration"] - held["duration"]) <= 1)]
    same.sort(key=lambda m: (m.get("play") is False, not m.get("file_url"), not youtube_id(m)))
    if same:
        transcript["timed_on"] = same[0]["id"]
        return
    gave = history.source(progress.of(record), f"{WORKING}.sermon_bounds")
    untie(record, held)
    if gave and "sermon_bounds" in transcript:
        record.setdefault("sources", {})["transcript.sermon_bounds"] = gave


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
