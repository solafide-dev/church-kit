"""A transcript made again: how much of it changed, and what that asks for.

What an agent wrote from the old one (the summary, the topics, the sections) is written again
when much changed, and stays when little did. What a person wrote always stays. "Much" is more
than `much` words in 100, a setting of the tool `transcribe`, or `PASSAGE` words in one place,
which is a point of the sermon that the old one did not have, or had wrongly.

On 448 pairs of real transcripts, made again by one version of the kit after another, half
differed by less than 2.4 words in 100, and one in five by more than 5; eight more had a passage
of `PASSAGE` words in it.
"""

from __future__ import annotations

import difflib
from dataclasses import dataclass

from . import contracts, flows, progress, records, tools
from .punctuation import plain, tokens

MUCH = 5.0  # words in 100
PASSAGE = 100  # words in one place: well over half a minute of speech
WRITTEN = ("summary", "topics", "sections")  # what is written from a transcript, and shown


def changed(old: dict, new: dict) -> tuple[float, int]:
    """How many words in 100 differ between two transcripts, and the most in one place. Capitals,
    punctuation and times do not count."""
    was, now = ([w for t in tokens(transcript) if (w := plain(t))] for transcript in (old, new))
    places = [max(i2 - i1, j2 - j1) for tag, i1, i2, j1, j2
              in difflib.SequenceMatcher(None, was, now, autojunk=False).get_opcodes() if tag != "equal"]
    return round(min(100 * sum(places) / max(len(was), len(now), 1), 100), 1), max(places, default=0)


def _much() -> float:
    """The church's own number, whichever tool transcribes."""
    try:
        return float(tools.settings_for(tools.get("transcribe"))["much"])
    except (KeyError, SystemExit):
        return MUCH


@dataclass
class Remake:
    """What the comparison of two transcripts came to."""

    share: float  # words in 100 that differ
    most: int  # and how many in one place

    @property
    def much(self) -> bool:
        return self.share > _much() or self.most >= PASSAGE

    @property
    def said(self) -> str:
        return (f"{self.share:g} words in 100 differ from the transcript before it"
                + (f", {self.most} of them in one place" if self.most >= PASSAGE else ""))

    def note(self, why: str = "") -> str:
        """For the history: why it was made again, and what came of it."""
        why = why.strip() or "Transcribed again."
        return f"{why}{'' if why.endswith(('.', '!', '?')) else '.'} {self.said[0].upper()}{self.said[1:]}."


def compared(old: dict, new: dict) -> Remake | None:
    """Two transcripts of one sermon; None when they are the same to the letter."""
    return None if records.words_fingerprint(old) == records.words_fingerprint(new) else Remake(*changed(old, new))


def _reader(record: dict, pieces: list[str]) -> tuple[flows.Flow, flows.Step] | None:
    """The step that wrote these from the transcript, in a flow the sermon is on or has finished."""
    for name in flows.names_on(record):
        if flow := flows.every().get(name):
            for step in flows.order(flow):
                if "transcript" in flows.needs(step) and set(pieces) & set(flows.gives(step)):
                    return flow, step
    return None


def _another(record: dict) -> tuple[flows.Flow, flows.Step] | None:
    """The step that is to find the sermon in another recording than the one it read: where the
    sermon is went with that one, whoever wrote what else was read from it."""
    found = _reader(record, ["sermon_bounds"])
    if found is None or records.has(record, "sermon_bounds") or not _whole(record, *found):
        return None
    flow, step = found
    cut = any("sermon_bounds" in flows.changes(s) and step.id in flows.ancestors(flow, s.id) for s in flow.steps.values())
    return found if cut else None  # where nothing is cut, there is nothing to look for


def _whole(record: dict, flow: flows.Flow, step: flows.Step) -> bool:
    """Whether the recording is another one since that step was done."""
    entry = flows.ledger(flow, record).get(step.id) or {}
    return any(p.partition(".")[0] == "recording" for p in flows.changed(step, record, entry))


def follow(record: dict, remake: Remake) -> list[str]:
    """After a transcript was put in the place of another: when much changed, the step that
    wrote from the old one is opened again, for what an agent wrote and nothing else, whichever
    step or command had it written. Of another recording all is read again, much or little: where
    the sermon is in it went with the one before. Returns what to say; the caller saves the record."""
    known, said = contracts.pieces(), remake.said
    title = lambda pieces: ", ".join(known[p].title.lower() for p in pieces)
    held = [p for p in WRITTEN if records.has(record, p)]
    agents = [p for p in held if records.who_gave(record, p) != "person"]
    persons = [p for p in held if p not in agents]
    kept = f". What a person wrote stays ({title(persons)})" if persons else ""
    ref = records.ref(record)
    found = _another(record) or (_reader(record, agents) if agents else None)
    if found and _whole(record, *found):
        flow, step = found
        _open(record, flow, step)
        return [f"{said}, and the recording is another one, so all that was read from it is to be read again: uv run kit do {ref} {step.id}{kept}"]
    if not agents:
        return [said + (f". A person wrote what was written from it ({title(persons)}), so it stays. See that it still fits" if persons and remake.much else "")]
    if not remake.much:
        return [f"{said}. That is little, so what was written from it stays as it is ({title(agents)})"]
    if found is None:
        return [f"{said}. That is much, so what was written from it should be written again ({title(agents)}): uv run kit use read-transcript {ref}{kept}"]
    flow, step = found
    flows.open_again(flow, record)
    entry = flows.ledger(flow, record).get(step.id) or {}
    if not ("again" in entry and "only" not in entry):  # else it is asked for whole already
        # What the old one gave nothing for is asked for too.
        _open(record, flow, step, [p for p in WRITTEN if p not in persons and p in flows.gives(step)])
    return [f"{said}. That is much, so what was written from it is to be written again ({title(agents)}): uv run kit do {ref} {step.id}{kept}"]


def _open(record: dict, flow: flows.Flow, step: flows.Step, only: list[str] | None = None) -> None:
    """Ask for a step again: for all it gives, or for `only` these."""
    flows.open_again(flow, record)
    entry = dict(flows.ledger(flow, record).get(step.id) or {})
    new = progress.step(record, flow.name, step.id)
    new.clear()
    new.update(again=records.now(), **({"only": only} if only else {}), **({"showed": entry["showed"]} if "showed" in entry else {}))
