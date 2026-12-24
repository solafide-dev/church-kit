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

from . import contracts, flows, history, records, tools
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


def follow(record: dict, flow: flows.Flow | None, old: dict, new: dict, by: str, tool: str, at: str) -> list[str]:
    """After a transcript was put in the place of another: a line in the history, and the step
    that wrote from the old one opened again when much changed. Returns what to say; the
    caller saves the record."""
    share, most = changed(old, new)
    much = share > _much() or most >= PASSAGE
    said = f"{share:g} words in 100 differ from the transcript before it" + (f", {most} of them in one place" if most >= PASSAGE else "")
    history.changed(record, "transcript", by=by, tool=tool, at=at, what="repaired", note=f"Transcribed again: {said}.")
    known = contracts.pieces()
    title = lambda pieces: ", ".join(known[p].title.lower() for p in pieces)
    held = [p for p in WRITTEN if records.has(record, p)]
    agents = [p for p in held if records.filled_by(record, p) != "person"]
    persons = [p for p in held if p not in agents]
    if not agents:
        return [said + (f". A person wrote the {title(persons)}, so nothing is written again. See that it still fits" if persons and much else "")]
    if not much:
        return [f"{said}. That is little, so what was written from it stays as it is ({title(agents)})"]
    # What a person wrote is not asked for; what the old one gave nothing for is.
    wanted = [p for p in WRITTEN if p not in persons]
    ref = records.ref(record)
    step = next((s for s in flows.order(flow) if "transcript" in flows.needs(s) and set(agents) & set(flows.gives(s))), None) if flow else None
    kept = f". What a person wrote stays ({title(persons)})" if persons else ""
    if step is None:
        return [f"{said}. That is much, so what was written from it should be written again ({title(agents)}): uv run kit use read-transcript {ref}{kept}"]
    entry = flows.ledger(record).get(step.id) or {}
    if "at" in entry or flows.closed(record):
        record.setdefault("flow", {}).setdefault("steps", {})[step.id] = {"again": records.now(), "only": [p for p in wanted if p in flows.gives(step)]}
        return [f"{said}. That is much, so what was written from it is to be written again ({title(agents)}): uv run kit do {ref} {step.id}{kept}"]
    return [said]  # that step is still to be done
