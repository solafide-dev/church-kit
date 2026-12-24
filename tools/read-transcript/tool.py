"""Read a sermon's transcript: summary, topics, sections, passage, title, and where the
sermon sits in a whole service.

The answer is text in a fixed layout (the summary, then lines such as "Title:" and
"Main:"), which language models keep to more reliably than JSON for this much prose.
`finish` reads it and checks every part before any of it reaches the sermon's record: a
title can be trimmed but never reworded, a time must be one that was shown, and a topic
must be on the church's list or properly proposed.
"""

from __future__ import annotations

import re
from string import Template

from kit import edges, media, records, tools, topics
from kit.bible import find_refs, narrows, written
from kit.runner import Refused
from kit.text import clock, marked, paragraphs, seconds, within

TIDY = """Title: the sermon's title as given, with any Scripture reference removed (for example
"Standing Firm (Ephesians 6)" becomes "Standing Firm") and with any date and the name of
the church, service or programme removed. If that would leave nothing, keep the Scripture
reference as the title (for example "Sunday Service - Nahum - July 5" becomes "Nahum").
Change nothing else: do not reword it or fix its style."""

WRITE = """Title: no title was given with this sermon, so write one. If the preacher names the
sermon, use that name. Otherwise write a short, plain title of 2 to 7 words from the
sermon's main point, in the preacher's own words where you can. No Scripture reference,
date or church name, and nothing clever the preacher did not say."""

LEAVE = """Title: no title was given with this sermon. Write "Title: none"; a person gives it."""

PICTURE = """
Picture title: a picture made for this sermon is attached. If it shows the sermon's own
title, write that title here exactly as it is worded in the picture, in ordinary title
capitals if the picture is all capitals. Leave out any Scripture reference, date, church
name, and a series name shown as well as the sermon's title. If the picture shows only a
series name, a Bible book, or no title at all, write "Picture title: none". Never write a
title that is not in the picture."""

BOUNDS = """
Sermon: this recording is a whole service. Say which sentence the sermon begins with and
which sentence it ends with, by their times, as "Sermon: 28:04 | 1:12:53". Every sentence
has its time in front of it: [28:04] where it begins a paragraph, (28:10) where it does
not. Copy the two times exactly.
- The first is the sentence with the first words of the sermon's opening: the Scripture
  reading when it leads straight into the sermon, otherwise the preacher's first words.
- The second is the last sentence of the prayer that closes the sermon, its "Amen". If the
  preacher closes without a prayer, it is the last sentence the preacher says to finish the
  sermon. Where that sentence runs on into what comes after, choose it all the same: once
  the answer is in, the kit says which words are kept and which are left out at each end.
- Leave out the welcome, notices, songs and prayers before the sermon, and everything after
  it: thanks to the preacher, a song, communion, the offering, notices, a benediction by
  someone else.
Use the times in round brackets for this line only. Summarize and tag only the sermon."""


def wants_bounds(job) -> bool:
    return bool(job.settings["whole_service"]) and "sermon_bounds" in job.gives


# No speaker came with the sermon: either none is known or the church shows none.
NO_SPEAKER = """as "the preacher" if at all. No speaker is named with this sermon: never
name one, never guess one from the transcript, and never write "by" with no name after it.
Most summaries need no mention of the preacher."""


def wants_picture(job) -> bool:
    return job.settings["title_from"] == "picture" and "title" in job.gives and bool(job.needs.get("picture"))


def writes_title(job) -> bool:
    """No title came with the sermon and the church lets the reader write one."""
    return not job.needs.get("title") and job.settings["title_when_missing"] == "write" and "title" in job.gives


def instructions(job, with_picture: bool) -> str:
    preacher = job.settings["preacher"].strip()
    if not preacher.endswith("."):
        preacher += "."
    if not job.needs.get("speaker"):
        preacher = NO_SPEAKER
    title_rule = TIDY if job.needs.get("title") else WRITE if writes_title(job) else LEAVE
    return Template(tools.prompt(job.tool)).safe_substitute(
        preacher=preacher,
        title_rule=title_rule,
        picture_rule=PICTURE if with_picture else "",
        bounds_rule=BOUNDS if wants_bounds(job) else "",
        topic_rules=topics.RULES,
        topics=topics.listing(),
    )


def material(job) -> str:
    """The sermon as shown to the reader: its details, then the transcript with a time
    marker on each paragraph (the same paragraphs the website shows), and on each sentence
    when the reader has to find the sermon in a whole service."""
    needs = job.needs
    return (
        f"Title: {needs.get('title') or 'not given'}\nSpeaker: {needs.get('speaker') or 'none named'}\n"
        f"Passage: {needs.get('passage') or 'not given'}\n"
        f"Length: {clock(needs.get('duration') or needs['transcript']['duration'])}\n\n"
        f"Transcript:\n{marked(needs['transcript']['segments'], sentences=wants_bounds(job))}"
    )


def prepare(job) -> dict:
    image = media.picture(job.needs.get("picture")) if wants_picture(job) else None
    if wants_picture(job) and image is None:
        job.log("the sermon's picture could not be had; the title it has is kept")
    return {"instructions": instructions(job, bool(image)), "material": material(job), "image": image}


# Reading the answer ------------------------------------------------------------------


def split_tags(text: str) -> tuple[str, str]:
    """Separate the summary from the lines that follow it."""
    match = re.search(r"^\s*[-*]*\s*\**(title|picture title|anchor|sermon|main|section|new topic)\**\s*:", text, flags=re.I | re.M)
    if not match:
        return text.strip(), ""
    return text[: match.start()].strip(), text[match.start() :]


def details_from_output(text: str, given_title: str, with_picture: bool = False, write: bool = False) -> dict:
    """The Title:, Picture title: and Anchor: lines, checked. Returns any of "title",
    "title_from", "anchor" and "topical".

    A title read from the sermon's picture (only when one was shown) replaces the given one.

    A title is kept only if it differs from the given one and uses no word the given title
    lacks, so the reader can trim a title but never write a new one. Only when the sermon
    came with no title and the church asked for one to be written (`write`) is a new title
    kept. An anchor is kept only if it reads as a Scripture reference."""
    out: dict = {}
    for line in text.splitlines():
        line = line.strip().lstrip("-* ").replace("**", "")
        key, _, value = line.partition(":")
        value = value.strip().strip("\"'")
        if key.lower() == "title" and value and "title" not in out:
            words = lambda t: re.findall(r"[a-z0-9']+", t.lower().replace("’", "'"))
            if value != given_title and words(value) and set(words(value)) <= set(words(given_title)):
                out["title"] = value
            elif write and not given_title and value.lower().rstrip(".") != "none" and len(words(value)) <= 12 and len(value) <= 100:
                out["title"], out["title_from"] = value.rstrip("."), "transcript"
        elif key.lower() == "picture title" and with_picture and "picture" not in out:
            if value.lower().rstrip(".") != "none" and len(value) <= 100 and re.search(r"[A-Za-z]", value):
                out["picture"] = value
        elif key.lower() == "anchor" and value and "anchor" not in out and "topical" not in out:
            if value.lower().rstrip(".") == "topical":
                out["topical"] = True
            else:
                refs = find_refs(value, strict=True)
                if refs:
                    out["anchor"] = written(refs)
    if "picture" in out:
        out["title"], out["title_from"] = out.pop("picture"), "picture"
    return out


SHORTEST = 300  # seconds: less than this is more often a song or a reading, taken for the sermon


def sermon_bounds(text: str, segments: list[list], duration: float) -> dict | None:
    """The Sermon: line as {"start", "end"} in seconds, or None when the answer gives no time.
    Refused when a time is not that of a sentence that was shown (or "end"). The end is where
    the last sentence stops, so its words are not clipped."""
    lines = [line.strip().lstrip("-* ").replace("**", "") for line in text.splitlines()]
    line = next((line for line in lines if line.lower().startswith("sermon:")), "")
    if not re.search(r"\d", line):
        return None
    parts = [p.strip(" .[]()") for p in line[7:].split("|")]
    if len(parts) != 2:
        raise Refused([f'"{line}" should have two times, as "Sermon: 28:04 | 1:12:53".'])
    first, last = ([i for i, seg in enumerate(segments) if int(seg[0]) == seconds(part)] for part in parts)
    to_the_end = parts[1].lower() == "end"
    wrong = [part for part, found in ((parts[0], first), (parts[1], last or to_the_end)) if not found]
    if wrong:
        raise Refused([f'"{line}": {_nearest(part, segments)}' for part in wrong]
                      + ["Each of the two is the time in front of a sentence, where it begins: the sermon's first sentence, and its last."])
    start = int(segments[first[0]][0])
    if to_the_end:
        end = int(duration)
    else:
        after = segments[last[-1] + 1][0] if last[-1] + 1 < len(segments) else duration
        end = min(segments[last[-1]][1], after)
    if end <= start:
        raise Refused([f'"{line}": the sermon would end before it begins.'])
    if first[0] and segments[first[0] - 1][1] > start:  # the sentence before ends in the same second: none of it is kept
        start = round(min(segments[first[0] - 1][1], segments[first[0]][0]), 2)
    return {"start": start, "end": end}


def _nearest(part: str, segments: list[list]) -> str:
    """What is wrong with a time that no sentence begins at, with the sentences around it."""
    at = seconds(part)
    if at is None:
        return f"{part!r} is not a time such as 28:04."
    near = sorted(sorted(segments, key=lambda seg: abs(seg[0] - at))[:3], key=lambda seg: seg[0])
    return f"no sentence begins at {part}. The nearest: " + "; ".join(
        f'{clock(seg[0])} "{seg[2] if len(seg[2]) <= 60 else seg[2][:57].rstrip() + "..."}"' for seg in near) + "."


def find_bounds(job, text: str, segments: list[list]) -> dict | None:
    """Where the sermon is by the answer, and, when that is not taken, why. For a wrong time an
    agent's answer is refused, so that it can put it right. The rest of a program's is taken: it
    would only be asked the same again."""
    ref = records.ref(job.record)
    by_hand = lambda start, end: f"uv run kit set {ref} sermon_bounds '{{\"start\": {start}, \"end\": {end}}}'"
    try:
        bounds = sermon_bounds(text, segments, job.needs["transcript"]["duration"])
    except Refused as refused:
        if records.has(job.record, "sermon_bounds") and records.who_gave(job.record, "sermon_bounds") == "person":  # it is known already
            return None
        if job.by_program:
            job.log("\n  ".join(["where the sermon is was not taken from the answer; the rest was.", *refused.reasons,
                                 f"Give it by hand, in seconds of the recording: {by_hand('START', 'END')}"]))
            return None
        raise Refused([*refused.reasons, f"Or a person gives it, in seconds of the recording, and the answer is then taken without it: {by_hand('START', 'END')}"]) from None
    if bounds is None:
        job.log("the answer does not say where the sermon is (no times on a \"Sermon:\" line)")
    elif bounds["end"] - bounds["start"] < SHORTEST:
        job.log(f"the answer has the sermon from {clock(bounds['start'])} to {clock(bounds['end'])}, {bounds['end'] - bounds['start']:.0f} seconds. "
                f"That was not taken: under {SHORTEST // 60} minutes, it is more often a song or a reading than the sermon. "
                f"If it is right, give it by hand: {by_hand(bounds['start'], bounds['end'])}")
        return None
    return bounds


def in_the_sermon(sections: list[dict], segments: list[list], bounds: dict) -> list[dict]:
    """The sections inside the sermon, each at the start of one of the sermon's own
    paragraphs: a sermon that begins in the middle of a paragraph is divided afresh."""
    own = [p["t"] for p in paragraphs(segments, within(segments, bounds))]
    return [{**s, "start": min(own, key=lambda t: abs(t - s["start"])), "end": min(s["end"], bounds["end"])}
            for s in sections if own and s["end"] > bounds["start"] and s["start"] < bounds["end"]]


def finish(job, text: str) -> dict:
    """The answer as the task's pieces. Each piece is the checked value, or None when the
    answer did not give one that passed."""
    summary, tag_text = split_tags(text)
    if not summary:
        raise Refused(["the answer has no summary: it should begin with 2 to 4 sentences of plain prose."])
    needs = job.needs
    segments = needs["transcript"]["segments"]
    starts = [p["t"] for p in paragraphs(segments)]
    given_title, given_passage = needs.get("title") or "", needs.get("passage") or ""
    details = details_from_output(tag_text, given_title, wants_picture(job), writes_title(job))
    tags = topics.tags_from_output(tag_text, starts, add_new=bool(job.settings["new_topics"]))

    bounds = find_bounds(job, tag_text, segments) if wants_bounds(job) else None
    if bounds:
        tags["sections"] = in_the_sermon(tags["sections"], segments, bounds)
        for line in edges.lines(segments, edges.words_in(job.work), bounds["start"], bounds["end"]):
            job.log(line)

    passage, topical = given_passage or None, None
    if not given_passage:
        passage = details.get("anchor")
        topical = True if not passage and details.get("topical") else (False if passage else None)
    elif narrows(details.get("anchor", ""), given_passage):
        passage = details["anchor"]
    out = {
        "summary": summary,
        "topics": tags["topics"] or None,
        "sections": tags["sections"],
        "passage": passage,
        "topical": topical,
        "title": details.get("title") or given_title or None,
        "sermon_bounds": bounds,
    }
    return {piece: value for piece, value in out.items() if piece in job.gives}
