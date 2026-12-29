"""The work on a record: which flows it is on and which steps are done, what waits and for
whom, the working files, and the words of posts that are not out yet.

It is a file of its own beside the record, data/progress/<type>/<id>.json, saved with the
rest so that another machine or another agent can go on. A record of a type that is kept on
this machine only has it in its own folder in work/.

    {"for": "sermon/2026-11-29-faith-alone",
     "files": {"recording": {"file": "leveled.mp3", "original": "Sunday.mp3", "kind": "audio", ...}},
     "words": {"facebook": {"title": "...", "words": "..."}},
     "flows": {"weekly": {"transcribe": {"done": "2026-12-19T00:53:22Z", "tool": "transcribe", "by": "tool"},
                          "approve": {"waits_for": "a person", "asked": "..."}}},
     "sources": {"recording": {...}, "words.facebook": {...}}}

One rule keeps it and the record from disagreeing: a fact is in one of them only. Whether a
sermon is posted is in the record's `posts`, and nowhere here. When a flow is finished its
steps go, and the record's history has a line; when none is left, the file goes.

`of(record)` is the work of a record that was read or made by `kit.records`. It may be
changed in place, and `records.save` writes both.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import DATA, WORK

FOLDER = DATA / "progress"
KEYS = ("for", "title", "run", "about", "stand_in_id", "page_stays", "files", "cut_again", "filed", "words", "flows", "finished", "last", "kept", "sources")


def path_for(ref: str) -> Path:
    """The file, by a record's reference ("<id>" for a sermon, "<type>/<id>" for the rest)."""
    from . import contracts

    kind, _, name = ref.rpartition("/")
    kind = kind or contracts.SERMON
    if kind != "church" and contracts.kept(kind) == "machine":
        return WORK / kind / name / "progress.json"
    return FOLDER / kind / f"{name}.json"


# The files that cannot be used, while `churchkit check` looks at all there is: each is named there, and
# passed over in the reading of the rest. Empty at any other time.
PASSED: set[Path] = set()


def read(ref: str) -> dict:
    """The work on a record as it is on disk; {} when there is none."""
    path = path_for(ref)
    return json.loads(path.read_text(encoding="utf-8")) if path not in PASSED and path.exists() else {}


def of(record: dict) -> dict:
    """The work on a record, to be read, and changed in place."""
    try:
        return record.work
    except AttributeError:
        raise TypeError("The work is kept with a record that kit.records read or made (records.read, records.every, records.new).") from None


def empty(work: dict) -> bool:
    """Whether nothing is left of the work that is worth a file."""
    return not any(work.get(key) for key in KEYS if key not in ("for", "sources", "title"))


# Flows ---------------------------------------------------------------------------------


def flows(record: dict) -> list[str]:
    """The names of the flows it is on, as they were joined."""
    return list(of(record).get("flows") or {})


def steps(record: dict, flow: str) -> dict:
    """What is noted of each step of one flow, by the step's id. A step is done when it has
    `done`, and is to be done over when it has `again`. {} when it is not on that flow."""
    held = (of(record).get("flows") or {}).get(flow)
    return {} if held is None else held


def step(record: dict, flow: str, step_id: str) -> dict:
    """What is noted of one step, to be written to."""
    return of(record).setdefault("flows", {}).setdefault(flow, {}).setdefault(step_id, {})


# Files and words -----------------------------------------------------------------------


def file(record: dict, piece: str) -> dict | None:
    """What is noted of a working file: the recording, the video, a bulletin. The file itself
    is in work/ on the machine that made it, and `records.elsewhere` says when it is not here."""
    return (of(record).get("files") or {}).get(piece)


def words(record: dict) -> dict:
    """The words written for each place and not posted yet: {place: {"title", "words"}}."""
    return of(record).get("words") or {}


def ordered(work: dict) -> dict:
    return {**{k: work[k] for k in KEYS if k in work}, **{k: v for k, v in work.items() if k not in KEYS}}


def text(work: dict) -> str:
    """The file as it is written: one line for each step and each source, so that a week's
    work reads as a list and a change to one step is one changed line."""
    dump = lambda value: json.dumps(value, ensure_ascii=False)

    def rows(table: dict, indent: str) -> str:
        return "{\n" + ",\n".join(f"{indent} {dump(k)}: {dump(v)}" for k, v in table.items()) + f"\n{indent}}}"

    parts = []
    for key, value in ordered(work).items():
        if key in ("files", "sources") and value:
            said = rows(value, " ")
        elif key == "flows" and value:
            said = "{\n" + ",\n".join(f"  {dump(name)}: {rows(held, '  ') if held else '{}'}" for name, held in value.items()) + "\n }"
        else:
            said = json.dumps(value, ensure_ascii=False, indent=1).replace("\n", "\n ")
        parts.append(f" {dump(key)}: {said}")
    return "{\n" + ",\n".join(parts) + "\n}\n"
