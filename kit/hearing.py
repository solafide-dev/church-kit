"""Turning a recording into timed sentences, whatever program hears the words.

A program that hears (Whisper, in `tools/transcribe/`) is wrong in ways that can be measured
from the recording and from the text, and what is done about each is here and not in its tool,
so that another such program can be a tool of its own without copying any of it:

- it leaves sound without words: heard again on its own (`fill`), and a long stretch once more
  for what is spoken in it, between songs or over music (`between_songs`);
- where one of its windows ends inside a sentence it guesses the rest, in no time, and the next
  window begins with what was said (`where_it_guessed`); there, and at the two ends of a stretch
  that was filled, a few seconds are heard across the join, and take its place only between words
  that both hearings have (`across`);
- it gives a word a time in a silence, or stretches one over speech it dropped (`place`, `settle`);
- given its own text to read on from, it can say the same thing again and again (`in_order`);
- it runs on without a full stop, or puts one after every few words (`punctuate`);
- it writes lines nobody said, and is unsure of them (`Line.unsure`, kit.invented);
- it knows nothing of sentences and where they end (`sentences`).

How loud the recording is, and what is said to a person about it, is in kit.sound.

A tool gives `transcribe` a `Reading`: one recording, open, and the ways to hear it.
"""

from __future__ import annotations

import difflib
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Protocol

from . import invented, punctuation, unheard
from .punctuation import plain

PAUSE = 30.0  # seconds between two words that end a segment, sentence or not: a song, and not a preacher's pause
SILENCE = 1.5  # seconds after a full stop that end a segment, however short: an "Amen." and the next speaker are two
LONGER = 3.0  # seconds after a full stop that end one even where the next word has a small letter
QUIET = 1.0  # seconds with no sound that no word is said in
STRAY = 3  # words, at most, that are taken to belong to what comes after a `PAUSE`, and not to stand before it
SHORT_FORMS = {"dr", "mr", "mrs", "ms", "st", "vs", "v", "vv", "ch", "cf", "rev", "jr", "sr"}  # a full stop that ends no sentence


@dataclass
class Line:
    """Some words as the program gave them. `words` are (start, end, text), a text beginning
    with a space where a word begins. `unsure`: the program itself doubts that it was said."""

    start: float
    end: float
    text: str
    words: list = field(default_factory=list)
    unsure: bool = False


class Reading(Protocol):
    """One recording, open. Every time is in seconds from its start."""

    length: float

    def on(self, start: float, before: str) -> Iterable[Line]:
        """All of it from `start`, in order, a line at a time as each is heard. `before` is the
        text that comes before it, for a program that can read on from one."""

    def alone(self, start: float, end: float) -> list[Line]:
        """One stretch with nothing said of what comes before it."""

    def unfiltered(self, start: float, end: float) -> list[Line]:
        """One stretch, songs and all, with nothing passed over for not sounding like speech. Only
        for a program that does pass something over; another leaves this out."""

    def again(self, start: float, end: float, before: str) -> list[str]:
        """One stretch read on from `before`, for its punctuation: its words, with no times. A
        program that never leaves punctuation out may give nothing."""


# Sentences --------------------------------------------------------------------------------


def with_the_next(words: list) -> list:
    """A word or two of whoever speaks next, timed just after an "amen." with a song between,
    moved to where the rest of that sentence is: "Amen. this [a song] is our closing hymn"."""
    words = list(words)
    for i in range(len(words) - 1):
        if words[i + 1][0] - words[i][1] <= PAUSE or not words[i + 1][2].strip()[:1].islower():
            continue
        first = i + 1
        while first > 0 and i + 1 - first <= STRAY and not punctuation.ends_sentence(words[first - 1][2].strip()):
            first -= 1
        if 0 < first <= i and i + 1 - first <= STRAY:
            at = words[i + 1][0]
            for k in range(i, first - 1, -1):
                length = min(words[k][1] - words[k][0], 0.4)
                words[k], at = (round(at - length, 2), round(at, 2), words[k][2]), at - length
    return words


def sentences(words: list[tuple[float, float, str]], max_chars: int = 400) -> list[list]:
    """Regroup word timings into sentence-sized segments: [start, end, text]. A silence of
    `SILENCE` seconds after a full stop ends one, so that a sermon can end at its "Amen." and
    not after the thanks of whoever speaks next. A pause inside a sentence does not, however
    a preacher pauses: a cut there goes by the times of the words. Only `PAUSE` seconds do, so
    that a word said before a long song and the words after it are not one sentence."""
    rows: list[list] = []
    current: list[tuple[float, float, str]] = []

    def flush() -> None:
        text = "".join(w[2] for w in current).strip()
        if text:
            rows.append([round(current[0][0], 2), round(current[-1][1], 2), text])
        current.clear()

    for i, word in enumerate(words):
        if current and word[0] - current[-1][1] > PAUSE:
            flush()
        current.append(word)
        token = word[2].strip()
        length = sum(len(w[2]) for w in current)
        nxt = words[i + 1][2].strip() if i + 1 < len(words) else ""
        ends_sentence = token.endswith((".", "?", "!", '."', '?"', '!"')) and not token.endswith("...")
        # A small letter after the full stop: a short form ("v."), or a full stop that is none.
        # After `LONGER` seconds it is neither, but the next speaker.
        silence = words[i + 1][0] - word[1] if i + 1 < len(words) else 0
        goes_on = bool(nxt) and nxt[0].islower() and (silence < LONGER or plain(token) in SHORT_FORMS)
        if (ends_sentence and (length >= 40 or silence >= SILENCE) and not goes_on) or (
            length >= max_chars and token.endswith((",", ";", ":", "..."))
        ) or length >= max_chars * 2:
            flush()
    if current:
        flush()
    return rows


# The times of the words -------------------------------------------------------------------


def silences(heard: list[bool]) -> list[tuple[float, float]]:
    """Each stretch of `QUIET` seconds or more with no sound: (start, end)."""
    out, i = [], 0
    while i < len(heard):
        j = i
        while j < len(heard) and heard[j] == heard[i]:
            j += 1
        if not heard[i] and (j - i) * unheard.HOP >= QUIET:
            out.append((round(i * unheard.HOP, 2), round(j * unheard.HOP, 2)))
        i = j
    return out


def place(words: list[tuple[float, float, str]], heard: list[bool]) -> list[tuple[float, float, str]]:
    """Whisper times the words on either side of a silence badly: it ends the last one
    early, or stretches it, and begins the next one in the silence, seconds before it is
    said. The silence is measured (`heard`, a tenth of a second at a time), so no word is
    left in it. One that begins in it, or a moment before it and runs on into it, goes after it when there is sound there with no word,
    and before it otherwise. The last word before it ends where the sound does. A little of
    the silence is left on each side, since a word begins and ends more softly than it is said."""
    words = [(float(w[0]), float(w[1]), w[2]) for w in words]
    for a, b in ((a + 0.2, b - 0.2) for a, b in silences(heard)):
        late = [k for k, (start, end, _) in enumerate(words) if a <= start < b or a - 0.45 <= start < a and end > a + 0.3]
        following = next((w[0] for w in words if w[0] >= b), len(heard) * unheard.HOP)
        room = following - b - 0.2  # sound after it with no word
        if late and words[late[-1]][1] <= b + 0.3 and room >= 0.05 * len(late):
            each = min((following - b) / len(late), 0.5)
            for n, k in enumerate(late):
                words[k] = (b + n * each, b + (n + 1) * each, words[k][2])
        for k, (start, end, text) in enumerate(words):
            if start < b < end and end - b > a - start:  # said after it
                words[k] = (b if start < b - 0.5 else start, end, text)
            elif start < b and end > a:
                words[k] = (min(start, a), a, text)
        before = [k for k, w in enumerate(words) if w[0] < a]
        if before and a - 0.8 <= words[before[-1]][1] < a:
            words[before[-1]] = (words[before[-1]][0], a, words[before[-1]][2])
    return [(round(start, 2), round(end, 2), text) for start, end, text in words]


def settle(word: tuple[float, float, str]) -> tuple[float, float, str]:
    """Whisper sometimes stretches a word back over speech it dropped. The word was said
    at the end of that stretch, so it is moved there."""
    start, end, text = word
    return (max(start, end - unheard.PER_WORD - 0.5), end, text)


# In order, and out of a loop --------------------------------------------------------------

# How often a run of so many words has to be said, one time straight after another, before it is
# looked into. In 150 real sermons a run of five words or more was said twice 2.6 times in each,
# and three times once in twelve; so it is a third time begun that is looked into.
OFTEN = ((1, 6), (2, 4), (4, 3), (40, 2.5))  # (words in the run, at most; times)
# Seconds for each word of a sentence said over: in less, it was said once. Heard again alone, 14
# of 15 repeats quicker than this were not said twice, and 8 of the 12 slower ones were.
NO_TIME = 0.15
# With words between the two it has to be quicker, for those words are lost with it. In thirteen
# transcripts what was no speech took 0.08 or less, and a preacher speaking quickly from 0.12.
NO_TIME_BETWEEN = 0.1
ECHO = 40  # words, at most, that are said over
SLIP = 5  # words, at most, that come between the two
BACK = 400  # words looked back over for a loop


def loop(tokens: list[str]) -> tuple[int, int, int] | None:
    """The first run of words that is said again and again in `tokens`: where it begins, where
    the last of it ends, though that be half said, and how many words it is."""
    said = [plain(t) for t in tokens]
    for first in range(len(said)):
        for size in range(1, min(OFTEN[-1][0], (len(said) - first) // 2) + 1):
            if said[first] != said[first + size] or not any(said[first: first + size]):
                continue
            last = first + size
            while last < len(said) and said[last] == said[last - size]:
                last += 1
            if last - first >= size * next(often for most, often in OFTEN if size <= most):
                return first, last, size
    return None


def _times(unit: list[str], tokens: list[str]) -> int:
    said, count, i = [plain(t) for t in tokens], 0, 0
    while i <= len(said) - len(unit):
        if said[i: i + len(unit)] == unit:
            count, i = count + 1, i + len(unit)
        else:
            i += 1
    return count


def once(words: list) -> tuple[list, list]:
    """The words without what a program says over where one window meets the next, and what was
    taken out, each [start, end, text]. Given the text before, it can begin with the end of it,
    word for word or with a slip between ("in the person of your spirit, you were strengthened
    in the person of the Holy Spirit"), and it finds next to no time for that. So of a run of
    words said twice, close together, the one copy and what is between are taken out when they
    took less than `NO_TIME` (`NO_TIME_BETWEEN`, where something is between); the other, that was
    given its time, stays."""
    words, out, i = list(words), [], 0
    said = [plain(w[2]) for w in words]
    pace = lambda some: (some[-1][1] - some[0][0]) / len(some)
    while i < len(words):
        found = None
        for between in range(SLIP + 1):
            size = 0
            limit = min(ECHO, (len(words) - i - between) // 2)
            for count in range(3, limit + 1):
                if said[i] == said[i + count + between] and said[i: i + count] == said[i + count + between: i + 2 * count + between] and any(said[i: i + count]):
                    size = count
            if size and (not found or size > found[0]):
                found = size, between
        if found:
            size, between = found
            second = i + size + between
            first, over = words[i: i + size], words[second: second + size]
            most = NO_TIME_BETWEEN if between else NO_TIME
            late, early = pace(words[i + size: second + size]) <= most, pace(words[i: second]) <= most
            if late or early:
                kept = first if late and pace(first) >= pace(over) else over
                gone = words[i + size: second + size] if kept is first else words[i: second]
                out.append([round(gone[0][0], 2), round(gone[-1][1], 2), "".join(w[2] for w in gone).strip()])
                # It begins as the first did, after what is before it, and ends as the second, before what comes after.
                words[i: second + size] = [(k[0], k[1], (first if n == 0 else over)[n][2]) for n, k in enumerate(kept)]
                said[i: second + size] = said[i: i + size]
                continue
        i += 1
    return words, out


def in_order(reading: Reading) -> tuple[list, list, list]:
    """The words of a recording heard from its start to its end, each part given the text before
    it; the lines left out, each [start, end, text]; and each loop that was got out of, [start, end].

    A program that is given its own text can begin to say one thing again and again, and then the
    more it has said it the surer it is. A song and a preacher do so too. So a run that is said
    `OFTEN` is heard once more with nothing before it: when it is said there as well, it was said,
    and when it is not, what was heard there takes its place, and the reading goes on after it
    from the text before the loop."""
    words: list = []
    left_out: list = []
    loops: list = []
    start, before, judged = 0.0, "", 0  # `judged`: the words up to there are looked into already
    begins: list[int] = []  # the first word of each line
    while start < reading.length:
        for line in reading.on(start, before):
            if line.unsure:
                if line.text.strip():
                    left_out.append([round(line.start, 2), round(line.end, 2), line.text.strip()])
                continue
            begins.append(len(words))
            words.extend(line.words)
            since = max(judged, len(words) - BACK)
            found = loop([w[2] for w in words[since:]])
            if not found:
                continue
            first, last, size = since + found[0], since + found[1], found[2]
            whole = max((i for i in begins if i <= first), default=first)  # from the start of its line, to be heard as a sentence
            a, b = words[whole][0], max(words[-1][1], words[first][0] + 1)
            unit = [plain(w[2]) for w in words[first: first + size]]
            alone = [w for each in reading.alone(a, b) if not each.unsure for w in each.words]
            if _times(unit, [w[2] for w in alone]) >= 0.6 * (last - first) / size:
                judged = last  # said there with nothing before it too
                continue
            loops.append([round(words[first][0], 2), round(b, 2)])
            left_out.append([round(words[first][0], 2), round(words[last - 1][1], 2), "".join(w[2] for w in words[first:last]).strip()])
            words, begins = words[:whole] + alone, [i for i in begins if i < whole]
            judged, start = len(words), b
            before = "".join(w[2] for w in words[-50:]).strip()
            break
        else:
            break
    return words, left_out, loops


# Where two hearings meet ---------------------------------------------------------------------

NO_LENGTH = 0.05  # seconds: a word that is given less was not heard there, but guessed
# Seconds a word, at most, of one of two that stand side by side ("every generation every generation"),
# by which it is looked into: of one word, and of two to four. In sermons whose words are known, a
# preacher who did say something twice took more than that each time.
SIDE_BY_SIDE = (0.13, 0.2, 0.2, 0.2)
AROUND = 12  # words, at most, on each side of a join that are heard with it
NEAR = 6.0  # and seconds
IN_BOTH = 3  # words in a row that two hearings have alike, from which the one is gone over to the other
BREAK = 4.0  # seconds without a word that are not heard across: what is after them may be a song
LOST = 2  # words that were heard in their time and are not in a second hearing, from which that one is not taken
APART = 1.0  # seconds between them, at most, for the same words to be the same place


def where_it_guessed(words: list) -> list[tuple[int, int]]:
    """(first, past the last) of each run of words the program gave no time to: two or more, or one
    that ends a sentence ("a woman saw the sheep. searched for the coin"); and of each few words that
    stand there twice, one of them said quicker than anybody speaks (`SIDE_BY_SIDE`). It is most often where one
    window ends and the next begins. Many of them were said for all that, so this only says where to listen."""
    out, i = [], 0
    said = [plain(w[2]) for w in words]
    pace = lambda some: (some[-1][1] - some[0][0]) / len(some)
    while i < len(words):
        size = next((n for n in range(len(SIDE_BY_SIDE), 0, -1) if all(said[i: i + n]) and said[i: i + n] == said[i + n: i + 2 * n]
                     and min(pace(words[i: i + n]), pace(words[i + n: i + 2 * n])) <= SIDE_BY_SIDE[n - 1]), 0)
        if size:
            out.append((i, i + 2 * size))
            i += 2 * size
            continue
        j = i
        while j < len(words) and words[j][1] - words[j][0] < NO_LENGTH:
            j += 1
        if j - i >= 2 or j > i and punctuation.ends_sentence(words[j - 1][2].strip()):
            out.append((i, j))
        i = max(j, i + 1)
    return out


def across(words: list, first: int, last: int, alone) -> list | None:
    """The words with `words[first:last]`, which are in doubt, as they are heard in one with what is
    before and after them. What is heard takes the place of the old only from `IN_BOTH` words that
    both have before the doubtful ones, to as many after them. None when there are none such on
    both sides, when words were guessed there again, or when it has lost what was heard before (`lost`):
    then nothing is known to be better."""
    low, high = first, last
    while low > 0 and first - low < AROUND and words[first - 1][1] - words[low - 1][0] <= NEAR and words[low][0] - words[low - 1][1] < BREAK:
        low -= 1
    while high < len(words) and high - last < AROUND and words[high][1] - words[min(last, len(words) - 1)][0] <= NEAR and (not high or words[high][0] - words[high - 1][1] < BREAK):
        high += 1
    if first - low < IN_BOTH or high - last < IN_BOTH:
        return None
    new = [w for w in alone(max(words[low][0] - 0.1, 0.0), words[high - 1][1] + 0.1) if plain(w[2])]
    place = {}
    for m in range(len(new) - IN_BOTH + 1):
        place.setdefault(tuple(plain(w[2]) for w in new[m: m + IN_BOTH]), []).append(m)

    def alike(starts) -> list[tuple[int, int]]:
        """Where three words of the old are in the new too, at the same time: nearest to the join first."""
        return [(n, m) for n in starts for m in place.get(tuple(plain(w[2]) for w in words[n: n + IN_BOTH]), ())
                if abs(new[m][0] - words[n][0]) <= APART]

    before, after = alike(range(first - IN_BOTH, low - 1, -1)), alike(range(last, high - IN_BOTH + 1))
    pairs = [(b, a) for b in before for a in after if a[1] >= b[1] + IN_BOTH]
    if not pairs:
        return None
    off = lambda n, m: new[m][0] - words[n][0]
    # The nearest to the join; where the same words come more than once, those that lie equally far off on both sides of it.
    (b, there), (a, back) = min(pairs, key=lambda pair: ((first - pair[0][0]) + (pair[1][0] - last), abs(off(*pair[0]) - off(*pair[1])), abs(off(*pair[0]))))
    # From the second of the words before to the last but one of those after: so the full stops and the capitals at the join are of one hearing.
    fresh = new[there + 1: back + IN_BOTH - 1]
    doubt = range(first, last) if last > first else range(first - 1, first + 1)  # at a join, the word on each side: either may be half of one
    was = [plain(w[2]) for n, w in enumerate(words[b + 1: a + IN_BOTH - 1], b + 1) if w[1] - w[0] >= NO_LENGTH and n not in doubt]
    return None if where_it_guessed(fresh) or lost(was, [plain(w[2]) for w in fresh]) >= LOST else words[: b + 1] + fresh + words[a + IN_BOTH - 1:]


def lost(was: list[str], now: list[str]) -> int:
    """How many words of the first are gone from the second. One that is another word now is not, and nor
    is what stood there twice and is there once."""
    if len(now) >= len(was):  # heard otherwise, and none the fewer
        return 0
    gone = 0
    for _tag, i, j, k, m in difflib.SequenceMatcher(None, was, now, autojunk=False).get_opcodes():
        n = (j - i) - (m - k)
        if n > 0 and not (was[i: i + n] == was[i + n: i + 2 * n] or was[j - n: j] == was[max(j - 2 * n, 0): j - n]):
            gone += n
    return gone


def put_right(words: list, alone, tried: list | None = None) -> list:
    """Each place where the program guessed, heard again with what is around it. `tried` keeps when
    each was, so that a second look asks for none of them twice."""
    tried = [] if tried is None else tried
    while True:
        spot = next((s for s in where_it_guessed(words) if not any(abs(words[s[0]][0] - t) < 0.5 for t in tried)), None)
        if spot is None:
            return words
        tried.append(words[spot[0]][0])
        words = across(words, *spot, alone) or words


DROPPED = 0.6  # seconds of sound without words, too short to be filled, in which a few words may still be lost: "He says, [I have sinned.] And he"


def dropped(words: list, heard: list[bool], alone) -> list:
    """What was said in the short gaps between words, where hearing across one gives more words than
    there were. One for each minute at the most, the longest first: a service may be full of noises."""
    gaps = sorted(unheard.find(words, heard, longest=DROPPED), key=lambda g: -g[2])[: int(len(heard) * unheard.HOP / 60) + 1]
    for start, _end, _seconds in gaps:
        at = next((i for i, w in enumerate(words) if w[0] >= start), 0)
        new = across(words, at, at, alone) if at else None
        if new and len(new) > len(words):
            words = new
    return words


# What was left out, and full stops ----------------------------------------------------------


def fill(words: list, heard: list[bool], again, over=None) -> tuple[list, list, list]:
    """Transcribe again each stretch with sound and no words, and put what comes back in
    its place. `again(start, end)` gives the words for one stretch, timed from the start
    of the recording, and `over` the same for the few seconds across a join, which are then heard in one. Returns the words, the stretches filled, and what still has no words."""
    filled: list[list[float]] = []
    tried: list[tuple[float, float]] = []
    for _ in range(2):  # a second round for what the first one shows up
        todo = [g for g in unheard.find(words, heard, longest=unheard.REFILL)
                if not any(a <= g[0] + 0.5 and g[1] - 0.5 <= b for a, b in tried)]
        if not todo:
            break
        for start, end, _seconds in todo:
            tried.append((start, end))
            new = again(start, end)
            if new:
                old = [w for w in words if not start <= w[0] < end]
                words = sorted(old + new, key=lambda w: w[0])
                # what was filled is where the new words are, not the whole stretch: a
                # word said between songs is not the whole of the singing
                filled.append([round(max(start, min(w[0] for w in new)), 2), round(min(end, max(w[1] for w in new)), 2)])
                # A stretch without words seldom begins and ends where a sentence does, or even a word.
                first = next(i for i, w in enumerate(words) if w == new[0])
                last = max(i for i, w in enumerate(words) if w == new[-1]) + 1
                for join in (last, first) if over else ():  # the later one first, so that the other stays where it is
                    if 0 < join < len(words) and words[join][0] - words[join - 1][1] < CLOSE:
                        words = across(words, join, join, over) or words
    return words, filled, unheard.find(words, heard)


CLOSE = 1.0  # seconds between what was filled and the words beside it, from which there is a pause between and nothing to join
AT_A_TIME = 200  # words of a run broken into bits that are read again at once: a minute or more
LONG = 20.0  # seconds without words, from which a stretch is heard once more for speech
# Words a second, over so many words, that are spoken and not sung. Measured on 80 minutes of
# three services in which nothing had been found to be speech.
SPOKEN = 2.2
IN_A_ROW = 10
BESIDE = 3.0  # seconds between a line and the next of the same passage
CRAMMED = 8.0  # words a second that nobody says: a made-up line is timed so


def spoken(lines: list[Line]) -> list[Line]:
    """Of what was heard in a stretch of songs and speech, the lines that were spoken. A singer
    holds the words and a speaker does not, so it goes by how fast they come: `IN_A_ROW` words at
    a speaker's pace, and the short lines at that pace right beside them. Lines the program was
    unsure of are left aside first, and so is what is said again and again."""
    sure = [line for line in lines if line.words and not line.unsure]
    words = [(n, word) for n, line in enumerate(sure) for word in line.words]
    quick = [False] * len(words)
    for i in range(len(words) - IN_A_ROW + 1):
        took = words[i + IN_A_ROW - 1][1][1] - words[i][1][0]
        if IN_A_ROW / CRAMMED <= took <= IN_A_ROW / SPOKEN:
            quick[i: i + IN_A_ROW] = [True] * IN_A_ROW
    count = [0] * len(sure)
    for (n, _word), is_quick in zip(words, quick):
        count[n] += is_quick
    kept = [count[n] * 2 > len(line.words) for n, line in enumerate(sure)]
    beside = lambda n: sure[n].words[0][0] - sure[n - 1].words[-1][1] < BESIDE
    paced = lambda line: len(line.words) >= SPOKEN * (line.words[-1][1] - line.words[0][0])
    for n in range(1, len(sure)):
        kept[n] = kept[n] or kept[n - 1] and beside(n) and paced(sure[n])
    for n in range(len(sure) - 1, 0, -1):
        kept[n - 1] = kept[n - 1] or kept[n] and beside(n) and paced(sure[n - 1])
    passages: list[list[Line]] = []
    for n, line in enumerate(sure):
        if not kept[n]:
            continue
        if passages and kept[n - 1] and beside(n):
            passages[-1].append(line)
        else:
            passages.append([line])
    said = lambda passage: [w[2] for line in passage for w in line.words]
    return [line for passage in passages if len(said(passage)) >= IN_A_ROW and not loop(said(passage)) for line in passage]


def between_songs(words: list, heard: list[bool], unfiltered) -> tuple[list, list, list]:
    """What is said in the long stretches that still have no words. Song before and after can
    hide it from a program that first looks for speech: a word before the last song, a prayer after
    it. What is sung stays out. Returns the words, the stretches filled, and what still has none."""
    filled: list[list[float]] = []
    for start, end, _seconds in unheard.find(words, heard, longest=LONG):
        there = [i * unheard.HOP for i in range(round(start / unheard.HOP), min(round(end / unheard.HOP), len(heard))) if heard[i]]
        start, end = max(start, there[0] - 1), min(end, there[-1] + 1)  # and not the silence it may begin or end with
        new = [w for line in spoken(unfiltered(start, end)) for w in line.words if start <= w[0] < end]
        for w in new:
            if filled and start <= filled[-1][0] and w[0] - filled[-1][1] < PAUSE / 2:
                filled[-1][1] = round(min(w[1], end), 2)
            else:
                filled.append([round(w[0], 2), round(min(w[1], end), 2)])
        words = sorted(words + new, key=lambda w: w[0])
    return words, filled, unheard.find(words, heard)


def punctuate(words: list, reread) -> tuple[list, int]:
    """Read again each run of `punctuation.AGAIN` words or more with no sentence end, and each
    run of sentences broken into bits, and take the punctuation and capitals of that reading onto
    the words it shares with the first pass. A word the second reading leaves out or hears
    otherwise stays as it was, so no word is lost and none is changed but for its punctuation and
    capitals. `reread(start, end, before)` gives the words for one stretch, read on from
    `before`. Returns the words and how many runs were read again."""
    words = list(words)
    read = 0
    for first, last in punctuation.runs([w[2].strip() for w in words], punctuation.AGAIN):
        before = "".join(w[2] for w in words[max(first - 50, 0):first]).strip()
        new = reread(words[first][0], words[last - 1][1], before)
        if before and punctuation.runs(new, punctuation.AGAIN):  # the text before has none either, and it is copied
            fresh = reread(words[first][0], words[last - 1][1], "")
            new = fresh if fresh and len(punctuation.runs(fresh, punctuation.AGAIN)) < len(punctuation.runs(new, punctuation.AGAIN)) else new
        if new:
            read += 1
            _take(words, first, last, new)
    # The program copies the style of the text before it, so it is read without any, some at a time.
    for first, last in punctuation.chopped([w[2].strip() for w in words]):
        for begin, end in _parts(words, first, last):
            new = reread(words[begin][0], words[end - 1][1], "")
            was = [w[2].strip() for w in words[begin:end]]
            if new and _ends(new) / len(new) < _ends(was) / len(was) and not punctuation.runs(new, punctuation.LONG):
                read += 1
                _take(words, begin, end, new)
    return words, read


def _ends(tokens: list[str]) -> int:
    return sum(map(punctuation.ends_sentence, tokens))


def _parts(words: list, first: int, last: int) -> list[tuple[int, int]]:
    """A run in parts of about `AT_A_TIME` words, each ending where a sentence does."""
    out = []
    while first < last:
        end = min(first + AT_A_TIME, last)
        while end < last and not punctuation.ends_sentence(words[end - 1][2].strip()):
            end += 1
        out.append((first, end))
        first = end
    return out


def _take(words: list, first: int, last: int, new: list[str]) -> None:
    """Put the punctuation and capitals of a second reading onto the words it shares with these."""
    old = [punctuation.plain(w[2]) for w in words[first:last]]
    matcher = difflib.SequenceMatcher(None, old, [punctuation.plain(t) for t in new], autojunk=False)
    for tag, i1, i2, j1, _j2 in matcher.get_opcodes():
        if tag != "equal":
            continue
        begin, stop, text = words[first + i1 - 1] if i1 else (0, 0, "")
        if new[j1][:1].islower() and words[first + i1][2].strip()[:1].isupper() and text.rstrip().endswith("."):
            words[first + i1 - 1] = (begin, stop, text.rstrip().rstrip("."))  # heard otherwise, and the sentence goes on after it
        for k in range(i2 - i1):
            start, end, text = words[first + i1 + k]
            words[first + i1 + k] = (start, end, text[: len(text) - len(text.lstrip())] + new[j1 + k])


# The whole of it ---------------------------------------------------------------------------


def transcribe(reading: Reading, heard: list[bool] | None = None) -> tuple[dict, list]:
    """A transcript without its `model`, and each word with its times. `heard` says which tenths
    of a second have sound (kit.unheard).

    The recording is heard in order. Then every stretch of sound that has no words is heard again
    on its own and put in its place (`filled`), and a long one once more for what is spoken in it
    between songs. Where words were guessed, the few seconds around them are heard in one (`put_right`); what still has none is `unheard`: music, or noise,
    or speech that cannot be made out. A run of `punctuation.AGAIN` words or more with no sentence
    end is read again for its punctuation (`punctuated` says how long a run was looked for), and so is
    a run of sentences broken into bits. Each
    line the program was unsure of, and each it said over though nobody did, is left out
    and noted in `invented` with its times."""
    def over(start: float, end: float) -> list:
        return [w for line in reading.alone(start, end) if not line.unsure for w in line.words]

    words, left_out, loops = in_order(reading)
    tried: list = []
    words, twice = once(put_right(words, over, tried))  # before what was said over is taken out, which can hide a guess
    left_out += twice

    def alone(start: float, end: float) -> list:
        out = []
        for line in reading.alone(start, end):
            if not line.unsure:
                out.extend(line.words)
            elif line.text.strip():
                left_out.append([round(line.start, 2), round(line.end, 2), line.text.strip()])
        return out

    filled: list = []
    left: list = []
    if heard is not None:
        words, filled, left = fill(words, heard, alone, over)
        if hasattr(reading, "unfiltered"):
            words, more, left = between_songs(words, heard, reading.unfiltered)
            filled = sorted(filled + more)
        words = dropped(words, heard, over)
    words = put_right(words, over, tried)  # and in what was filled
    words, _read = punctuate(words, reading.again)
    words = with_the_next(place(words, heard or []))
    out = {"duration": round(reading.length, 2), "segments": sentences(words), "filled": filled, "unheard": left,
           "punctuated": punctuation.AGAIN, "invented": sorted(left_out)}
    if heard is not None:
        out["refill"] = unheard.REFILL  # how short a stretch without words it looked for
    return out, words
