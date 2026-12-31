"""What is known of a record's making: `sources`, which says what gave each part, and
`history`, which says what has happened to it. The same for every type the kit keeps.

    "sources": {"title": {"by": "person", "at": "...", "kit": "0.8.0"}}
    "history": [{"at": "...", "kit": "0.8.0", "what": "made", "by": "tool", "tool": "take-in"}]

A part with no source is a person's word: that is how a record written by hand reads. A line
of history is added when a record is made, when it finishes a flow or is taken off one, and for what is changed,
repaired, moved to a new data format or noted after that. The ordinary steps of a week get
none: the sources have them. A line is never rewritten.
"""

from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache

BY = ("person", "agent", "tool")
WHAT = ("made", "finished", "left", "changed", "repaired", "moved", "noted")
SHORT = 300  # an old value longer than this is not kept in a line: git has it


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@lru_cache(maxsize=1)
def kit() -> str:
    """The kit's version, which is written beside everything it writes."""
    from . import version

    return version.current()


# Sources -------------------------------------------------------------------------------


def source(holder: dict, part: str) -> dict:
    """What gave a part: {"by", "tool", "at", "kit", "model"}; {} when nothing says."""
    return (holder.get("sources") or {}).get(part) or {}


def given_by(holder: dict, part: str) -> str:
    """"person", "tool" or "agent". With nothing noted, a person."""
    return source(holder, part).get("by", "person")


def set_source(holder: dict, part: str, by: str, tool: str = "", model: str = "", at: str = "", **more) -> dict:
    """Say what gave a part, in place of what was said before."""
    entry = {"by": by, **({"tool": tool} if tool else {}), "at": at or now(), "kit": kit(), **({"model": model} if model else {}),
             **{k: v for k, v in more.items() if v not in (None, "")}}
    holder.setdefault("sources", {})[part] = entry
    return entry


def drop_source(holder: dict, part: str) -> None:
    """Forget what gave a part that has been taken off, and what gave the parts of it."""
    held = holder.get("sources") or {}
    for key in [k for k in held if k == part or k.startswith(part + ".")]:
        del held[key]
    if not held:
        holder.pop("sources", None)


# History -------------------------------------------------------------------------------


def short(value) -> bool:
    """Whether an old value is short enough to be kept in a line."""
    return isinstance(value, (str, int, float, bool)) and value != "" and len(str(value)) <= SHORT


def add(record: dict, what: str, *, by: str = "", tool: str = "", at: str = "", parts=(), was: dict | None = None,
        note: str = "", **more) -> dict:
    """Add a line. `parts` are the parts it is about and `was` their old values, where they
    are short. A repair has to say why, in `note`."""
    if what not in WHAT:
        raise ValueError(f"{what!r} is not something a history says. It says: {', '.join(WHAT)}.")
    if what == "repaired" and not note.strip():
        raise ValueError("A repair has to say why, in a note.")
    line = {"at": at or now(), "kit": kit(), "what": what, **({"by": by} if by else {}), **({"tool": tool} if tool else {})}
    if parts:
        line["parts"] = list(parts)
    if kept := {k: v for k, v in (was or {}).items() if short(v)}:
        line["was"] = kept
    if note.strip():
        line["note"] = note.strip()
    line.update({k: v for k, v in more.items() if v not in (None, "", [], {})})
    record.setdefault("history", []).append(line)
    return line


def changed(record: dict, part: str, was=None, *, by: str, tool: str = "", at: str = "", what: str = "changed", note: str = "") -> dict:
    """Say that a part was changed. What one piece of work changes is one line, however many
    parts it is: the same time, tool and reason."""
    last = (record.get("history") or [{}])[-1]
    if (last.get("what"), last.get("by"), last.get("tool", ""), last.get("at"), last.get("note", "")) == (what, by, tool, at, note.strip()) and "parts" in last:
        if part not in last["parts"]:
            last["parts"].append(part)
            if short(was):
                last.setdefault("was", {})[part] = was
        return last
    return add(record, what, by=by, tool=tool, at=at, parts=[part], was={part: was}, note=note)


def lines(record: dict, what: str = "") -> list[dict]:
    return [line for line in record.get("history") or [] if not what or line.get("what") == what]


def finished(record: dict, flow: str = "") -> dict | None:
    """The last line that says it finished a flow, or finished this one."""
    return next((line for line in reversed(lines(record, "finished")) if not flow or line.get("flow") == flow), None)
