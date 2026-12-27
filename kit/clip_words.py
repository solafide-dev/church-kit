"""When each word of a clip is said.

The words of a clip light up as they are spoken, and one that lights in a silence is the first
thing anybody notices. The transcriber's times are not good enough for that as they come: it
puts a word into the pause before it. So a clip's stretch is heard again by itself, one
stretch of speech between two pauses at a time (`hear`), the silences are measured, and no
word is left in one (`out_of_the_quiet`). Then what was heard is laid beside the sermon's
transcript (`beside`), and where the two differ an agent is shown both.

All times here are in seconds from the beginning of the sound that was handed in.
"""

from __future__ import annotations

import difflib
import wave
from pathlib import Path

from .punctuation import plain

HOP = 0.02  # seconds in each measurement of loudness
BELOW = 26.0  # decibels below the loud parts of the voice that are quiet
OVER_THE_ROOM = 4.0  # decibels over the noise of the room that still count as quiet
NEVER = 15.0  # and nothing within this of the voice does
SHORT = 0.15  # seconds of quiet that no word is lit in
PAUSE = 0.45  # seconds of quiet that a stretch of speech is heard up to
LONG = 1.2  # seconds of quiet that always part two stretches: words go astray in these the most
FEW = 1.2  # seconds of speech too short to be heard by itself: it goes with what is beside it
ENOUGH = 5.0  # seconds of speech heard at once, across short pauses: each hearing costs the same however short it is
EARLY = 0.12  # a word that begins this little before a silence, and ends after it, is said after it


def levels(file: Path | str) -> list[float]:
    """How loud a 16-bit WAV file is, in decibels, one value for each `HOP`."""
    import numpy as np

    with wave.open(str(file)) as sound:
        rate, channels = sound.getframerate(), sound.getnchannels()
        held = np.frombuffer(sound.readframes(sound.getnframes()), np.int16).astype(np.float32) / 32768
    if channels > 1:
        held = held[: len(held) // channels * channels].reshape(-1, channels).mean(1)
    step = int(rate * HOP)
    if len(held) < step:
        return []
    power = (held[: len(held) // step * step].reshape(-1, step) ** 2).mean(1)
    return [round(float(v), 1) for v in 10 * np.log10(power + 1e-10)]


def quiet(heard: list[float], shortest: float = SHORT) -> list[tuple[float, float]]:
    """Each silence: (begins, ends)."""
    if not heard:
        return []
    ranked = sorted(heard)
    loud, floor = ranked[min(int(len(ranked) * 0.9), len(ranked) - 1)], ranked[int(len(ranked) * 0.05)]
    # In a room that is never still, a pause is where the voice has gone down to the noise of the room.
    limit = min(max(loud - BELOW, floor + OVER_THE_ROOM), loud - NEVER)
    out, i = [], 0
    while i < len(heard):
        j = i
        while j < len(heard) and (heard[j] < limit) == (heard[i] < limit):
            j += 1
        if heard[i] < limit and (j - i) * HOP >= shortest - 1e-9:
            out.append((round(i * HOP, 2), round(j * HOP, 2)))
        i = j
    return out


def stretches(silences: list[tuple[float, float]], length: float) -> list[tuple[float, float]]:
    """The speech between pauses: (begins, ends) of each stretch to be heard by itself."""
    out: list[list[float]] = []
    at = 0.0
    for a, b in [s for s in silences if s[1] - s[0] >= PAUSE or s[0] <= 0.01 or s[1] >= length - 0.05]:
        if a - at > 0.05:
            out.append([at, a])
        at = b
    if length - at > 0.05:
        out.append([at, length])
    while len(out) > 1 and (short := next((n for n, (a, b) in enumerate(out) if b - a < FEW), None)) is not None:
        # with the one beside it that is nearer
        before = short > 0 and (short == len(out) - 1 or out[short][0] - out[short - 1][1] <= out[short + 1][0] - out[short][1])
        n = short - 1 if before else short
        out[n:n + 2] = [[out[n][0], out[n + 1][1]]]
    held: list[list[float]] = []
    for a, b in out:
        if held and a - held[-1][1] < LONG and b - held[-1][0] <= ENOUGH * 1.6 and min(b - a, held[-1][1] - held[-1][0]) < ENOUGH:
            held[-1][1] = b
        else:
            held.append([a, b])
    return [(round(a, 2), round(b, 2)) for a, b in held]


def alike(one: list[str], other: list[str]) -> float:
    return difflib.SequenceMatcher(None, one, other, autojunk=False).ratio() if one or other else 1.0


def tokens(words: list) -> list[str]:
    return [plain(w[2]) for w in words if plain(w[2])]


def hear(alone, silences: list[tuple[float, float]], length: float, said: str = "", whole: list | None = None) -> list[list]:
    """The words of a clip, each stretch between pauses heard by itself. `alone(start, end)` gives
    the words of one stretch, each [begins, ends, text]. `whole` is what was heard of it all at once
    (heard here when it is not given): where a stretch by itself came out further from the
    transcript than that, the whole one's words are taken, since a transcriber now and then drops a few words of a very short sound."""
    whole = alone(0.0, length) if whole is None else whole
    wanted = [plain(t) for t in said.split() if plain(t)]
    out: list[list] = []
    parts = stretches(silences, length)
    taken = 0  # of the transcript's words, those before this stretch
    for n, (a, b) in enumerate(parts):
        low = 0.0 if n == 0 else (parts[n - 1][1] + a) / 2
        high = length + 1 if n == len(parts) - 1 else (b + parts[n + 1][0]) / 2
        mine = [w for w in alone(max(a - 0.1, 0.0), min(b + 0.1, length)) if plain(w[2])]
        from_whole = [w for w in whole if low <= (w[0] + w[1]) / 2 < high and plain(w[2])]
        chosen = mine
        if wanted and from_whole and tokens(mine) != tokens(from_whole):
            size = max(len(mine), len(from_whole))
            near = wanted[max(taken - 3, 0):taken + size + 3]
            if _in(tokens(from_whole), near) > _in(tokens(mine), near):
                chosen = from_whole
        elif not mine:
            chosen = from_whole
        out += [[max(w[0], a - 0.05), min(max(w[1], w[0] + 0.05), b + 0.1), w[2]] for w in chosen]
        taken += len(tokens(chosen))
    return in_order(out)


def _in(words: list[str], near: list[str]) -> int:
    """How many words of a reading the transcript has thereabouts, less those it has not."""
    same = sum(m.size for m in difflib.SequenceMatcher(None, words, near, autojunk=False).get_matching_blocks())
    return 2 * same - len(words)


def in_order(words: list[list]) -> list[list]:
    """No word begins before the one before it, and each lasts a moment."""
    out: list[list] = []
    for a, b, text in words:
        if out:
            a = max(a, out[-1][0] + 0.04)
            if out[-1][1] > a:
                out[-1][1] = a
        out.append([round(float(a), 2), round(float(max(b, a + 0.05)), 2), text])
    return out


def out_of_the_quiet(words: list, silences: list[tuple[float, float]]) -> list[list]:
    """No word begins in a silence or ends in one. One that begins a moment before a silence and
    ends after it is said after it; one that is mostly before it ends where it begins."""
    held = [list(w) for w in words]
    for n, w in enumerate(held):
        for a, b in silences:
            if b <= w[0] or a >= w[1]:
                continue
            ends_after = w[1] > b + 0.02
            if a <= w[0] < b:
                if ends_after or n + 1 == len(held) or held[n + 1][0] >= b:
                    w[0], w[1] = b, max(w[1], b + 0.1)
                else:  # it is over before the silence is: it belongs to what was said before
                    w[0], w[1] = max(a - 0.2, held[n - 1][0] + 0.04 if n else 0.0), a
            elif ends_after and (a - w[0] <= EARLY or w[1] - b > a - w[0]):
                w[0] = b
            else:
                w[1] = a
    return in_order(held)


def beside(heard: list[list], said: str) -> tuple[list[list], list[dict]]:
    """The words heard, written as the transcript writes them where they are the same (its
    capitals and its full stops), and each place where the two differ: {"at", "heard",
    "transcript"}. A word the transcript has and nobody heard is in the second alone."""
    theirs = said.split()
    match = difflib.SequenceMatcher(None, [plain(w[2]) for w in heard], [plain(t) for t in theirs], autojunk=False)
    out, differ = [], []
    for how, a, b, c, d in match.get_opcodes():
        if how == "equal":
            out += [[w[0], w[1], theirs[c + k]] for k, w in enumerate(heard[a:b])]
            continue
        out += [list(w) for w in heard[a:b]]
        at = heard[a][0] if a < len(heard) else heard[-1][1] if heard else 0.0
        differ.append({"at": at, "heard": " ".join(w[2] for w in heard[a:b]), "transcript": " ".join(theirs[c:d])})
    return out, differ


# The words as they will be shown ----------------------------------------------------------


class Wrong(Exception):
    """The words handed back are not the sermon's. `reasons` says how, one line each."""

    def __init__(self, reasons: list[str]):
        super().__init__("; ".join(reasons))
        self.reasons = reasons


def in_lines(text: str) -> list[list[list[str]]]:
    """What an agent hands back: a line of text for each phrase, with " / " where a line of the
    screen ends."""
    out = []
    for row in text.splitlines():
        lines = [[t for t in part.split() if t] for part in row.replace("|", "\n").split("/")]
        if lines := [line for line in lines if line]:
            out.append(lines)
    return out


def timed(phrases: list[list[list[str]]], heard: list[list], said: str) -> tuple[list, list[str]]:
    """The phrases with a time for each word, and what a person should be told: a word that is
    neither what was heard nor what the transcript has. Raises Wrong when words were left out
    or put in: a clip is what was said, and all of it."""
    given = [t for phrase in phrases for line in phrase for t in line]
    if loose := [t for t in given if not plain(t)]:
        raise Wrong([f"{loose[0]!r} stands by itself between spaces. Write a dash or a quotation mark against the word it belongs to."])
    has = [plain(t) for t in said.split() if plain(t)]
    match = difflib.SequenceMatcher(None, [plain(t) for t in given], [plain(w[2]) for w in heard], autojunk=False)
    # Where each word heard stands in the transcript, for those that are in both.
    both = {i + k: j + k for i, j, size in difflib.SequenceMatcher(None, [plain(w[2]) for w in heard], has, autojunk=False).get_matching_blocks() for k in range(size)}

    def there(c: int, d: int) -> int:
        """How many words the transcript has where these were heard."""
        before, after = [both[k] for k in range(c) if k in both], [both[k] for k in range(d, len(heard)) if k in both]
        return (after[0] if after else len(has)) - (before[-1] + 1 if before else 0)

    times: list = [None] * len(given)
    reasons, notes = [], []
    for how, a, b, c, d in match.get_opcodes():
        ours, theirs = given[a:b], heard[c:d]
        if how == "equal":
            for k in range(b - a):
                times[a + k] = (theirs[k][0], theirs[k][1])
            continue
        around = " ".join(given[max(a - 3, 0):a])
        where = f" after \"{around}\"" if around else " at the beginning"
        if how == "delete":  # words that nobody heard
            if not _run(ours, has):
                reasons.append(f"\"{' '.join(ours)}\"{where} was not heard, and the transcript does not have it.")
                continue
            low = times[a - 1][1] if a else 0.0
            high = heard[c][0] if c < len(heard) else heard[-1][1]
            _share(times, given, a, b, low, max(high, low + 0.08 * len(ours)))
        elif how == "insert":  # words that were heard and are not here
            left_out = [w[2] for w in theirs]
            if there(c, d) > 0:
                reasons.append(f"\"{' '.join(left_out)}\"{where} was said, and is left out.")
            else:
                notes.append(f"\"{' '.join(left_out)}\" was heard{where}, and is neither in the transcript nor on the clip. Listen there")
        else:
            _share(times, given, a, b, theirs[0][0], theirs[-1][1])
            if len(ours) < min(len(theirs), there(c, d)):
                reasons.append(f"\"{' '.join(w[2] for w in theirs)}\"{where} was said, and the clip has only \"{' '.join(ours)}\".")
                continue
            if not _run(ours, has):
                notes.append(f"the clip says \"{' '.join(ours)}\"{where}; what was heard is \"{' '.join(w[2] for w in theirs)}\". Listen there")
    if reasons:
        raise Wrong(reasons)
    flat = in_order([[t[0], t[1], w] for t, w in zip(times, given)])
    out, at = [], 0
    for phrase in phrases:
        rows = []
        for line in phrase:
            rows.append(flat[at:at + len(line)])
            at += len(line)
        out.append(rows)
    return out, notes


def _run(words: list[str], among: list[str]) -> bool:
    """Whether these words stand one after another in the transcript."""
    wanted = [plain(w) for w in words if plain(w)]
    return bool(wanted) and any(among[i:i + len(wanted)] == wanted for i in range(len(among) - len(wanted) + 1))


def _share(times: list, given: list[str], a: int, b: int, low: float, high: float) -> None:
    """Share a stretch out among words by their length."""
    total, at = sum(len(t) for t in given[a:b]) or 1, 0
    for k in range(a, b):
        times[k] = (low + (high - low) * at / total, low + (high - low) * (at + len(given[k])) / total)
        at += len(given[k])

