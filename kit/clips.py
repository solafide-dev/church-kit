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

from . import contracts, copies, days, history, records
from . import start as starting
from .punctuation import plain

KIND = "clip"
SIZE = (1080, 1920)
CARD = 3.2  # seconds of closing card after the voice, as a design comes (kit.stage.clip.AFTER)
MOST = 90  # seconds, with its closing card: the most that Facebook takes as a Reel from a program
STORY = 59.9  # seconds: the most that goes up as a story, which Facebook ends at 60
A_HAIR = 0.7  # seconds of a sentence that a stretch may reach into without taking a word of it
THE_SAME = 0.85  # of the longer of two stretches: with more than this in both, they are one piece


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
            timed, known = edges.timed(segment, list(words))
            inside = min(end, segment[1]) - max(start, segment[0])
            if not known and inside < min(A_HAIR, (segment[1] - segment[0]) / 2):
                continue  # an end in the quiet beside a sentence, which the transcript begins a little early or ends a little late
            out.append(" ".join(w[2] for w in timed if start <= (w[0] + w[1]) / 2 < end))
    return " ".join(" ".join(out).split())


def sentences(transcript: dict | None, words: list[list] = ()) -> list[list]:
    """A transcript a sentence at a time, each [begins, ends, text]: what stands as one piece in it
    may be two sentences or three. The times inside one are the words' own where they are known."""
    from . import edges
    from .punctuation import ends_sentence

    out = []
    for segment in (transcript or {}).get("segments") or []:
        held: list = []
        timed, _ = edges.timed(segment, list(words))
        for n, word in enumerate(timed):
            held.append(word)
            if ends_sentence(word[2]) and n + 1 < len(timed) and timed[n + 1][2][:1].strip("\"'“‘(").isupper() and len(held) > 1 or n + 1 == len(timed):
                out.append([round(held[0][0], 2) if held[0] is not timed[0] else segment[0], round(held[-1][1], 2) if n + 1 < len(timed) else segment[1], " ".join(w[2] for w in held)])
                held = []
    return out


def to_sentences(stretch: dict, sermon: dict) -> dict:
    """A stretch whose ends are put where a sentence begins and ends, when one does within a second
    and a half of them. An end that somebody put in the middle of a sentence stays there."""
    from . import edges

    rows = sentences(records.read_transcript(sermon), edges.words_in(records.work_folder(sermon)))
    if not rows:
        return stretch
    start = min((r[0] for r in rows), key=lambda t: abs(t - stretch["start"]))
    end = min((r[1] for r in rows), key=lambda t: abs(t - stretch["end"]))
    out = {"start": start if abs(start - stretch["start"]) <= 1.5 else stretch["start"], "end": end if abs(end - stretch["end"]) <= 1.5 else stretch["end"]}
    return out if out["start"] < out["end"] else stretch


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


EDGE = 0.4  # seconds beside an end in which a word may fall on the one side or the other from one reading to the next


def _still_there(stretch: dict, transcript: dict, heard: list[list]) -> bool:
    """Whether the words of a stretch are the ones it was chosen with. A word whose time is right at one of its two
    ends can be in it by a hair, or out of it. A word that was taken away there, or is another now, is a change."""
    said = _tokens(stretch["said"])
    return any(_tokens(said_in(transcript, stretch["start"] + a, stretch["end"] + b, heard)) == said for a in (0, -EDGE, EDGE) for b in (0, EDGE, -EDGE))


def _said_there(stretch: dict, transcript: dict) -> bool:
    """The same, where the time of each word is not known: it is kept in the sermon's folder in work/, which another machine
    does not have. The sentences that the stretch reaches into then have its words, one after another. A file that is not
    here is no change: only other words are."""
    said = _tokens(stretch["said"])
    there = _tokens(" ".join(s[2] for s in transcript.get("segments") or [] if s[1] > stretch["start"] - EDGE and s[0] < stretch["end"] + EDGE))
    return any(there[n:n + len(said)] == said for n in range(len(there) - len(said) + 1))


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
    if not heard and stretch.get("said") and _said_there(stretch, transcript):
        return {"state": "same", "now": now}
    if not stretch.get("said") or _still_there(stretch, transcript, heard):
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
    if skip and (names[first], names[last]) != (wanted[0], wanted[-1]):
        return None  # there, and with another word at an end: that is a change, for somebody to look at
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


def the_same(one: dict | None, other: dict | None) -> bool:
    """Whether two stretches of a sermon are one piece: the same words, or nearly all of the same time.
    A short piece inside a longer one is a piece of its own."""
    if not one or not other:
        return False
    if one.get("said") and _tokens(one["said"]) == _tokens(other.get("said") or ""):
        return abs((one["end"] - one["start"]) - (other["end"] - other["start"])) < 3
    both = min(one["end"], other["end"]) - max(one["start"], other["start"])
    return both > THE_SAME * max(one["end"] - one["start"], other["end"] - other["start"], 0.01)


def where_now(clip: dict, sermon: dict | None = None) -> dict:
    """A clip's stretch by the sermon's times as they are now."""
    stretch = clip.get("stretch") or {}
    return {**stretch, **under(clip, sermon).get("to", {})}


def twin(clip: dict, place: str = "") -> dict | None:
    """Another clip of the same sermon that is the same piece of it; with `place`, one that was
    posted there."""
    sermon = sermon_of(clip)
    mine = where_now(clip, sermon)
    for other in of_sermon(clip.get("sermon") or ""):
        if other["id"] != clip.get("id") and (not place or copies.posted(other, place)) and the_same(mine, where_now(other, sermon)):
            return other
    return None


# Whether it may go on --------------------------------------------------------------------


def stopped(clip: dict) -> str:
    """Why nothing more is done with a clip, or "": its sermon is gone, or was taken down."""
    sermon = sermon_of(clip)
    return told(clip) if sermon is None or records.hidden(sermon) else ""


def may_go(clip: dict) -> str:
    """Why a clip must not go out to anybody, or "": that, or its sermon has other words there now."""
    return stopped(clip) or (told(clip) if under(clip)["state"] != "same" else "")


def may_post(job) -> str:
    """The place a posting step's clip is to go to. Stops when it must not go there."""
    place, clip = job.settings["place"], job.record
    if there := copies.posted(clip, place):
        raise SystemExit(f"This clip is already posted to {place}: {copies.link(clip, there) or 'its record says so'}. Nothing was posted.")
    if other := twin(clip, place):
        raise SystemExit(f"{records.ref(other)} is the same piece of the same sermon, and is posted to {place} already: "
                         f"{copies.link(other, copies.posted(other, place)) or 'its record says so'}. Nothing was posted.")
    if why := may_go(clip):
        raise SystemExit(f"Nothing was posted: {why}")
    return place


def about_its_sermon(clip: dict, place: str) -> str:
    """The sermon a clip is a piece of, for an agent that posts it."""
    sermon = sermon_of(clip)
    rows = [f"- {k.capitalize()}: {v}" for k, v in details(sermon).items()]
    if "ai_content" in sermon:
        rows.append(f"- Altered or AI-made: {'yes' if sermon['ai_content'] else 'no'}")
    if whole := next((copies.link(sermon, p) for p in copies.posts(sermon, place)), ""):
        rows.append(f"- The whole sermon in the same place: {whole}")
    return "### The sermon it is a piece of\n\n" + "\n".join(rows)


# As a story ------------------------------------------------------------------------------


def story_ends(clip: dict, long: float) -> float:
    """Where the video of a clip ends as a story, in seconds: at its own end, or, when that is more than a
    story may last, inside its closing card, never inside what is said. 0 when what is said is too long."""
    stretch = clip.get("stretch") or {}
    said = round(stretch["end"] - stretch["start"], 2) if stretch else long
    if long <= STORY:
        return long
    if said > STORY:
        return 0
    return STORY if STORY - said >= 1.2 else min(said + 0.1, STORY)  # less of the card than that is only a flash


def told_of_a_story(clip: dict) -> str:
    """What is to be known before a yes to a clip that will be a story too; "" when all of it fits."""
    from . import media

    video = records.file_of(clip, "video")
    try:
        long = media.probe(video)["duration"] if video else 0
    except (Exception, SystemExit):
        return ""
    ends_at = story_ends(clip, long)
    if ends_at >= long:
        return ""
    if not ends_at:
        return f"it is {long:.0f} seconds long, and a story may last 60, so it cannot be a story"
    return f"it is {long:.1f} seconds long, and a story may last 60: as a story it ends {long - ends_at:.1f} seconds sooner, in its closing card. All that is said is in it"


def as_a_story(clip: dict, video: Path, folder: Path, log=print) -> Path:
    """The clip's video as it goes up as a story: itself, or a copy that ends in time."""
    from . import media

    long = media.probe(video)["duration"]
    ends_at = story_ends(clip, long)
    if ends_at >= long:
        return video
    if not ends_at:
        raise SystemExit(f"{told_of_a_story(clip) or 'What is said in it is longer than a story may last'}. Nothing was posted. It can go up as a Reel; for a story, choose a piece that is said in less.")
    folder.mkdir(parents=True, exist_ok=True)
    short = folder / f"story{video.suffix}"
    media.ffmpeg("-y", "-i", str(video), "-t", f"{ends_at:.2f}", "-map", "0", "-c", "copy", "-movflags", "+faststart", str(short))
    log(f"a story may last 60 seconds and the clip lasts {long:.1f}, so the story ends {long - ends_at:.1f} seconds sooner, in the closing card")
    return short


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


# The recording it is cut from --------------------------------------------------------------


NOT_HERE = ("the sermon's recording is not on this machine, and no copy of it can be fetched. Do this on the machine that has it, or bring the "
            "sermon's folder in work/ here (docs/fixing-things.md, \"A sermon's files on another machine\")")


def _working(sermon: dict) -> tuple[Path, float, dict] | None:
    """The recording in work/, with the seconds to add to the transcript's times to find a place in it."""
    path = records.recording_path(sermon)
    if path is None:
        return None
    held, on = records._file(sermon, copies.WORKING), (sermon.get("transcript") or {}).get("timed_on", "")
    if on in ("", copies.WORKING) or on == held.get("copy_of") or not held.get("sermon_bounds"):
        return path, 0.0, held
    clock = copies.bounds(sermon) or held["sermon_bounds"]
    return path, round(held["sermon_bounds"]["start"] - clock["start"], 2), held


def video_here(sermon: dict) -> tuple[Path, float] | None:
    """The sermon's video where it is on this machine already, with the seconds to add to the transcript's
    times to find a place in it. Nothing is fetched."""
    if (held := _working(sermon)) and held[2].get("kind") == "video":
        return held[0], held[1]
    folder = records.work_folder(sermon) / "for-clips"
    return next(((there, way["offset"]) for way in copies.playable(sermon) if way["kind"] == "youtube" and folder.is_dir()
                 for there in sorted(folder.glob(f"video-{way['media']}.*")) if ".part" not in there.name), None)


def source(sermon: dict, want: str = "audio", log=print, height: int = 1080) -> tuple[Path, float]:
    """The recording a clip is cut from, and the seconds to add to the transcript's times to find
    a place in it: the one in work/, or a copy that can be fetched, which is then kept there.
    `want` is "audio" (a video will do for it) or "video"."""
    from . import media, providers

    if (held := _working(sermon)) and (want == "audio" or held[2].get("kind") == "video"):
        return held[0], held[1]
    folder = records.work_folder(sermon) / "for-clips"
    ways = [w for w in copies.playable(sermon) if w["kind"] == ("youtube" if want == "video" else "audio")] or (
        [w for w in copies.playable(sermon) if w["kind"] == "youtube"] if want == "audio" else [])
    for way in ways:
        for there in sorted(folder.glob(f"{want}-{way['media']}.*")) if folder.is_dir() else []:
            if ".part" not in there.name:
                return there, way["offset"]
    for way in ways:
        folder.mkdir(parents=True, exist_ok=True)
        if way["kind"] == "audio":
            ending = Path(way["url"].split("?")[0]).suffix.lower()
            target = folder / f"{want}-{way['media']}{ending if 2 <= len(ending) <= 5 else '.mp3'}"
            log(f"fetching the sermon's sound from {way['media']}")
            part = target.with_name(f"{target.stem}.part{target.suffix}")
            media.download(way["url"], part)
            part.replace(target)
            return target, way["offset"]
        youtube = providers.every().get("youtube")
        by = providers.chosen(youtube, "importing") if youtube else None
        starting.need("yt_dlp")
        if by is None or providers.lacking(youtube, by, "importing", "importing.fetch"):
            raise SystemExit("The sermon's video is on YouTube and not on this machine, and the kit cannot fetch it yet: run `churchkit fetch youtube`.")
        log(f"fetching the sermon's {'video' if want == 'video' else 'sound'} from {way['media']}")
        got = folder / f"fetched-{want}"
        got.mkdir(exist_ok=True)
        file = Path(providers.call(youtube, by, "importing", "fetch", log=log, url=way["url"], want=want, height=height, folder=str(got)))
        target = folder / f"{want}-{way['media']}{file.suffix}"
        file.replace(target)
        return target, way["offset"]
    if want == "video":
        raise SystemExit("This sermon has no video on this machine or on YouTube, so a clip of it is made from its sound.")
    raise SystemExit(NOT_HERE[:1].upper() + NOT_HERE[1:] + ".")


# A stretch as a person writes it ----------------------------------------------------------


def seconds(text) -> float:
    """A time as it is typed: 447.3, "7:27", "1:07:27.5"."""
    parts = str(text).strip().split(":")
    if not 1 <= len(parts) <= 3:
        raise ValueError(f"{text!r} is not a time. Write it like 7:27, or in seconds.")
    try:
        total = 0.0
        for part in parts:
            total = total * 60 + float(part)
    except ValueError:
        raise ValueError(f"{text!r} is not a time. Write it like 7:27, or in seconds.") from None
    return round(total, 2)


def as_stretch(value) -> dict:
    """A stretch from what a person gave: {"start", "end"}, or "7:27-8:02"."""
    if isinstance(value, dict):
        return {k: v if k in ("said", "of") else seconds(v) for k, v in value.items()}
    first, dash, last = str(value).replace("–", "-").partition("-")
    if not dash:
        raise ValueError(f"{value!r} is not a stretch. Write it like 7:27-8:02.")
    return {"start": seconds(first), "end": seconds(last)}


def ends(text: str, words_: int = 6) -> str:
    """The first and the last words of a stretch, to be read back."""
    held = text.split()
    return text if len(held) <= 2 * words_ + 2 else f"{' '.join(held[:words_])} ... {' '.join(held[-words_:])}"


def line(clip: dict) -> list[str]:
    """One clip in a list, for `churchkit clips`."""
    from .text import clock

    stretch, out = clip.get("stretch") or {}, []
    long = f"{clock(stretch['start'])} to {clock(stretch['end'])} ({stretch['end'] - stretch['start']:.0f} s)" if stretch else "nowhere yet"
    where = ", ".join(f"{p['at']}: {copies.link(clip, p) or 'out'}" for p in copies.posts(clip))
    out.append(f"{records.ref(clip)}: \"{clip.get('title', '')}\", {long}{f'. Posted: {where}' if where else ''}{'. Not to be used' if records.hidden(clip) else ''}")
    if stretch.get("said"):
        out.append(f"  {ends(stretch['said'], 8)}")
    if when := days.line(clip):
        out.append(f"  {when}")
    if days.open_places(clip) and (first := _sermon_first(clip)):
        out.append(f"  not out yet: {first}")
    if warn := told(clip):
        out.append(f"  {warn}")
    if other := twin(clip):
        out.append(f"  {records.ref(other)} is the same piece. Only one of them can be posted to a place.")
    return out


def _sermon_first(clip: dict) -> str:
    """Why a clip waits for its sermon, in a flow that puts it out somewhere; "" when it does not."""
    from . import flows

    return next(filter(None, (days.sermon_first(f, clip) for f in flows.under_way(clip) if any(flows.is_posting(s) for s in f.steps.values()))), "")


def out_there(sermon: dict) -> list[str]:
    """Every post of a clip of this sermon: the clip, the place and the address."""
    return [f"{records.ref(c)}: {p['at']}, {copies.link(c, p) or 'no address noted'}" for c in of_sermon(sermon["id"]) for p in copies.posts(c)]


def _had_words(clip: dict, sermon: dict) -> bool:
    """Whether there was a transcript that the clip's words were, or could have been, held against."""
    return bool((clip.get("stretch") or {}).get("said") or clip.get("timed_words") or sermon.get("transcript")
                or any("transcript" in line.get("parts", ()) for line in history.lines(sermon)))


def told(clip: dict) -> str:
    """What a person or an agent has to know of the sermon under a clip; "" when nothing changed."""
    sermon, ref = sermon_of(clip), records.ref(clip)
    if sermon is None:
        return f"its sermon, {clip.get('sermon')}, is not there any more."
    if records.hidden(sermon):
        return f"a person has said that its sermon, {sermon['id']}, is not to be shown."
    held = under(clip, sermon)
    if held["state"] == "moved":
        return (f"the sermon's times have changed: these words are now at {held['to']['start']} to {held['to']['end']} seconds. The step that times the words "
                f"moves the clip by itself; or: churchkit set {ref} stretch {held['to']['start']}-{held['to']['end']}")
    if held["state"] == "gone" and _had_words(clip, sermon):  # one that never had any has nothing to be held against
        return f"its sermon, {sermon['id']}, has no transcript now, so nobody can tell whether these are still its words. Have it transcribed again: churchkit next {sermon['id']}"
    if held["state"] == "changed":
        return f"the sermon's transcript has other words there now: \"{ends(held['now']) or '(none)'}\". If the clip is somewhere else now: churchkit set {ref} stretch START-END"
    return ""


def to_tell(clip: dict) -> list[str]:
    """What the person who is asked about a clip is told with the question: what could be misheard
    in it, and whether the sermon changed under it."""
    misheard = clip.get("misheard") or []
    out = [f"this could be misheard by somebody who did not hear the sermon: {line}" for line in misheard]
    if not out and history.source(clip, "stretch").get("by") == "agent":
        out.append("whoever chose this piece looked for what could be misheard in it, and found nothing")
    sermon = sermon_of(clip)
    if sermon is not None and not records.hidden(sermon) and not sermon.get("public"):
        from . import flows

        waits = flows.kept_back(sermon)
        out.append(f"the sermon it is from, {sermon['id']}, has not had its own yes yet" + (f" ({waits})" if waits else "") + (". The clip waits for that before it goes out" if _sermon_first(clip) else ""))
    from . import sound

    return [*out, *sound.says_it_is_made(sermon), *([line] if (line := told(clip)) else [])]


def moved_with(old: str, new: str) -> None:
    """A sermon took another id: its clips name the new one."""
    for clip in of_sermon(old):
        clip["sermon"] = new
        records.save(clip)
