"""Where a transcript runs on without a full stop.

Whisper, given no text to go on (no hint, nothing it heard before), sometimes writes a
minute of speech with no full stop and no capitals: the words are right, but the page
shows one long lowercase "sentence". The batched transcriber reads each stretch of a
recording on its own, with nothing before it, and so does this most. It is measured from
the text alone: the words in runs of `LONG` or more words with no sentence end.

The transcriber reads such a run again, one window at a time with the text before it
(`AGAIN`, shorter than `LONG`, as the refill is shorter than what is reported), and takes
only the punctuation and capitals from that reading: a word it leaves out is kept as it
was, so no word is lost. The other way about, a run of sentences broken into bits (`chopped`) is
read again with nothing before it.
"""

from __future__ import annotations

import re

LONG = 60  # words without a sentence end that make a run worth naming
AGAIN = 40  # words without a sentence end that the transcriber reads again for punctuation
SHARE = 0.05  # a transcript is listed when this share of its words is in long runs

# Sentences broken into bits: "By such a great love. That we. Ought to love." Given its own text
# to go on from, Whisper can fall into it and stay in it for minutes.
BIT = 5  # words, at most, in a bit
BITS = 10  # sentences in a row, of which
MOST = 7  # are bits
MANY = 30  # sentences of it in a row, from which a person is told: a preacher seldom speaks so for longer

_CLOSERS = "\"'”’)]"


def ends_sentence(token: str) -> bool:
    return token.rstrip(_CLOSERS).endswith((".", "?", "!"))


def runs(tokens: list[str], longest: int = LONG) -> list[tuple[int, int]]:
    """(first, past the last) for each run of at least `longest` tokens with no sentence end."""
    out = []
    begin = 0
    for i, token in enumerate(tokens):
        if ends_sentence(token):
            if i + 1 - begin >= longest:
                out.append((begin, i + 1))
            begin = i + 1
    if len(tokens) - begin >= longest:
        out.append((begin, len(tokens)))
    return out


def chopped(tokens: list[str], least: int = BITS) -> list[tuple[int, int]]:
    """(first, past the last) for each run of at least `least` sentences that is broken into
    bits: in any `BITS` of them in a row, `MOST` have no more than `BIT` words."""
    ends = [0] + [i + 1 for i, token in enumerate(tokens) if ends_sentence(token)]
    short = [b - a <= BIT for a, b in zip(ends, ends[1:])]
    out: list[list[int]] = []
    for i in range(len(short) - BITS + 1):
        if sum(short[i: i + BITS]) >= MOST:
            if out and i <= out[-1][1]:
                out[-1][1] = i + BITS
            else:
                out.append([i, i + BITS])
    found = []
    for a, b in out:
        if b - a >= least:  # from its first bit to its last
            found.append((ends[a + short[a:b].index(True)], ends[b - short[a:b][::-1].index(True)]))
    return found


def tokens(transcript: dict) -> list[str]:
    return [w for s in transcript.get("segments") or [] for w in str(s[2]).split()]


def unpunctuated(transcript: dict) -> tuple[int, int]:
    """(words in long runs without a sentence end, words in all)."""
    words = tokens(transcript)
    return sum(b - a for a, b in runs(words)), len(words)


def harmed(transcript: dict) -> bool:
    """Made by a transcriber that did not read long runs again for punctuation, and a
    twentieth or more of its words are in such runs."""
    if "punctuated" in transcript:
        return False
    long, every = unpunctuated(transcript)
    return bool(every) and long >= SHARE * every


def plain(word: str) -> str:
    return re.sub(r"[^\w]", "", word.lower())
