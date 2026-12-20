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
one of the well-known made-up lines (`STOCK`), standing as a sentence of its own in a
stretch the transcriber filled, is taken to be made up: a preacher who says "see you
next time" says it in the first pass, not in a stretch of music. `found` lists those,
and `take_out` takes them out, word for word, leaving every other word as it was.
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


def _in_filled(segment: list, filled: list) -> bool:
    return any(segment[0] < b + 0.5 and a - 0.5 < segment[1] for a, b in filled)


def found(transcript: dict) -> list[tuple[int, str]]:
    """The well-known made-up lines in stretches the transcriber filled, as (the index of
    their segment, the sentence). None for a transcript whose transcriber left out lines
    it was unsure of (`invented`): a stock line it kept was heard."""
    if "invented" in transcript:
        return []
    filled = transcript.get("filled") or []
    out = []
    for i, segment in enumerate(transcript.get("segments") or []):
        if not _in_filled(segment, filled):
            continue
        out.extend((i, part) for part in map(stock, sentences(str(segment[2]))) if part)
    return out


def take_out(transcript: dict) -> tuple[dict, list[list]]:
    """The transcript without the lines `found` gives, and those lines as [start, end,
    text] (the times of the segment each was in). Every other word stays as it was."""
    lines = found(transcript)
    if not lines:
        return transcript, []
    drop: dict[int, list[str]] = {}
    for i, part in lines:
        drop.setdefault(i, []).append(part)
    segments, removed = [], []
    for i, segment in enumerate(transcript["segments"]):
        if i not in drop:
            segments.append(segment)
            continue
        kept = []
        for sentence in sentences(str(segment[2])):
            part = stock(sentence)
            if part and part in drop[i]:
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
