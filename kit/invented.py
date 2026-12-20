"""Lines Whisper makes up.

Given a stretch of music, noise or a pause and nothing before it, Whisper sometimes writes
a line from the captions it was trained on: "We'll be right back.", "See you next time.",
"For more information, visit www.fema.gov", "Thank you.". Almost all of them come from
the transcriber's second look at a stretch with sound and no words (`filled`), which
reads that stretch alone.

Whisper says how sure it is of what it wrote, and on a made-up line it is unsure: the
mean log-probability of the line is low (`UNSURE_LOGPROB`) and so is its words' mean
probability (`UNSURE_WORDS`). Speech, even a mumbled word, is rarely both. A line that
repeats itself until it compresses well (`REPEATS`, Whisper's own limit) is made up as
well. The transcriber leaves such lines out as it goes and notes each in `invented`.

A transcript made before that has nothing to measure them by but its text. A line that is
one of the well-known made-up lines (`STOCK`), standing as a sentence of its own where
the words the transcriber filled are, is taken to be made up: a preacher who says "see
you next time" says it in the first pass, not in a stretch of music. The filled words
are told apart by where the stretch lies in the sentence's segment, not by its times
(Whisper times a made-up line into a fraction of a second): a stretch that reaches the
segment's end holds its last sentence, one that reaches its start its first, and one
inside it a sentence between (`_where`). A segment the stretch does not reach is never
touched. `found` lists those, and `take_out` takes them out, word for word, leaving
every other word as it was. `put_back` puts one back where it was.
"""

from __future__ import annotations

import re

UNSURE_LOGPROB = -0.45  # a line's mean log-probability below this, and
UNSURE_WORDS = 0.8  # its words' mean probability below this, is taken to be made up
REPEATS = 2.4  # a line whose text compresses more than this is a loop

# Lines from captions Whisper was trained on, each to be matched as a whole sentence
# (lowercase, without punctuation),
STOCK = [
    r"(and )?(i|we)?('ll| will| am going to|'m going to| want to)? ?see you (in the )?next (time|video|one)",
    r"we('ll| will) be right back",
    r"thanks? (you )?(so much |very much )?for (watching|listening)",
    r"this is a production of [\w .,']+",
    r"please subscribe( to [\w .,']+)?",
]
# and the ones Whisper runs on into what comes after, with no full stop, each to be
# matched at the start of a sentence and taken off it.
OPENERS = [
    r"for more information,? (please )?visit www\.\S+?(?=[\s,]|$)[.,]?",
    r"(subtitles|captions) by the amara\.org community[.,]?",
    r"transcription by castingwords[.,]?",
]
_STOCK = re.compile("|".join(f"(?:{s})" for s in STOCK))
_OPENERS = re.compile("|".join(f"(?:{s})" for s in OPENERS), re.I)
_SENTENCES = re.compile(r"(?<=[.!?])\s+")


def unsure(avg_logprob: float, probabilities: list[float], compression_ratio: float = 0.0) -> bool:
    """Is a line Whisper wrote most likely made up?"""
    if compression_ratio > REPEATS:
        return True
    if not probabilities:
        return False
    return avg_logprob < UNSURE_LOGPROB and sum(probabilities) / len(probabilities) < UNSURE_WORDS


def plain(sentence: str) -> str:
    return re.sub(r"[^\w' .,]", "", sentence.lower().replace("’", "'")).strip(" .,")


def stock(sentence: str) -> str:
    """The part of a sentence that is one of the well-known made-up lines: the whole
    sentence, the opening it runs on from, or "" for none."""
    if _STOCK.fullmatch(plain(sentence)):
        return sentence
    opening = _OPENERS.match(sentence.strip())
    return opening.group(0) if opening else ""


def sentences(text: str) -> list[str]:
    return [s for s in _SENTENCES.split(text.strip()) if s]


EDGE = 0.05  # seconds: a filled stretch this close to a segment's start or end reaches it


def _where(segment: list, filled: list) -> set[str]:
    """Where in a segment the words of the filled stretches are: "first", "last", "middle",
    or "all" (a stretch over the whole segment). Empty when no stretch reaches into it."""
    places = set()
    for a, b in filled:
        if not (a < segment[1] and b > segment[0]):
            continue
        start, end = a <= segment[0] + EDGE, b >= segment[1] - EDGE
        places.add("all" if start and end else "first" if start else "last" if end else "middle")
    return places


def _filled_here(where: set[str], k: int, count: int) -> bool:
    """Is the sentence at index k of count among the filled words?"""
    return ("all" in where or ("first" in where and k == 0) or ("last" in where and k == count - 1)
            or ("middle" in where and 0 < k < count - 1))


def found(transcript: dict) -> list[tuple[int, str]]:
    """The well-known made-up lines where the transcriber filled, as (the index of their
    segment, the line). None for a transcript whose transcriber left out lines it was
    unsure of (`invented`): a stock line it kept was heard."""
    return [(i, part) for i, _k, part in _found(transcript)]


def _found(transcript: dict) -> list[tuple[int, int, str]]:
    """As `found`, with the index of the sentence in its segment."""
    if "invented" in transcript:
        return []
    filled = transcript.get("filled") or []
    out = []
    for i, segment in enumerate(transcript.get("segments") or []):
        where = _where(segment, filled)
        if not where:
            continue
        parts = sentences(str(segment[2]))
        for k, sentence in enumerate(parts):
            part = stock(sentence)
            if part and _filled_here(where, k, len(parts)):
                out.append((i, k, part))
    return out


def take_out(transcript: dict) -> tuple[dict, list[list]]:
    """The transcript without the lines `found` gives, and those lines as [start, end,
    text] (the times of the segment each was in). Every other word stays as it was."""
    lines = _found(transcript)
    if not lines:
        return transcript, []
    drop = {(i, k): part for i, k, part in lines}
    segments, removed = [], []
    for i, segment in enumerate(transcript["segments"]):
        if not any(key[0] == i for key in drop):
            segments.append(segment)
            continue
        kept = []
        for k, sentence in enumerate(sentences(str(segment[2]))):
            part = drop.get((i, k))
            if part:
                removed.append([segment[0], segment[1], part.strip()])
                sentence = sentence.strip()[len(part.strip()):].strip()
            if sentence:
                kept.append(sentence)
        if kept:
            segments.append([segment[0], segment[1], " ".join(kept)])
    out = dict(transcript)
    out["segments"] = segments
    out["invented"] = removed
    return out, removed


def put_back(transcript: dict, which: int) -> tuple[dict, list]:
    """The transcript with the line at index `which` of `invented` put back, and that
    line. One taken out of a segment goes back into it, at the side where the filled
    words were (its first or last sentence, or between, nearest the stretch); one the
    transcriber left out goes back as a segment of its own, in time order."""
    lines = list(transcript.get("invented") or [])
    start, end, text = lines.pop(which)
    segments = [list(s) for s in transcript["segments"]]
    home = next((s for s in segments if s[0] == start and s[1] == end), None)
    if home is None:
        segments.append([start, end, text])
        segments.sort(key=lambda s: (s[0], s[1]))
    else:
        parts = sentences(str(home[2]))
        where = _where(home, transcript.get("filled") or [])
        if "first" in where or "all" in where:
            at = 0
        elif "last" in where or not where:
            at = len(parts)
        else:  # inside: at the sentence boundary nearest the stretch, by the share of the time
            stretch = next((a, b) for a, b in transcript.get("filled") or [] if a < end and b > start)
            share = ((stretch[0] + stretch[1]) / 2 - start) / max(end - start, 1e-6)
            total = sum(len(p) + 1 for p in parts)
            bounds = [sum(len(p) + 1 for p in parts[:k]) / total for k in range(1, len(parts))] or [1.0]
            at = 1 + min(range(len(bounds)), key=lambda k: abs(bounds[k] - share)) if len(parts) > 1 else len(parts)
        parts.insert(at, text)
        home[2] = " ".join(parts)
    out = dict(transcript)
    out["segments"] = segments
    out["invented"] = lines
    return out, [start, end, text]
