"""The log: one line for each thing that happened. Each has a mark of the line before it, so a change by hand shows."""

from __future__ import annotations

import json
import re

from . import VERSION, clock, files

NOTHING = files.mark(b"")
_PRIVATE = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+|(?<![\w.])\+?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\w)|(?<![\w.])\+\d[\d ()-]{8,}\d(?!\w)")


def _months(church) -> list:
    return sorted(church.path("data/log").glob(f"*/{church.computer}.jsonl"))


def _last(path) -> bytes | None:
    """The last whole line of a file."""
    with path.open("rb") as f:
        size = f.seek(0, 2)
        for back in (8192, 1 << 20, size):
            f.seek(max(0, size - back))
            rows = f.read().split(b"\n")
            if len(rows) > 2 or back >= size:
                return rows[-2] if len(rows) > 1 else None
    return None


def add(church, about: str, what: str, who: str, **more) -> None:
    """Adds a line. What isn't known is left out, and so is an address or a phone number."""
    path = church.path(f"data/log/{clock.now():%Y-%m}/{church.computer}.jsonl")
    before = _last(path) if path.exists() else None
    if before is None:
        before = next((b for p in reversed(_months(church)) if p != path and (b := _last(p))), None)
    if church.stays_here(about.partition("/")[0]):
        more.pop("words", None)
    if more.get("words"):
        more["words"] = _PRIVATE.sub("[left out]", more["words"])[:20000]
    line = {"at": clock.stamp(), "about": about, "what": what, "who": who, **{k: v for k, v in more.items() if v is not None},
            "churchkit": VERSION, "before": files.mark(before) if before is not None else NOTHING}
    church.must_fit("log-line", line, path)
    files.append(path, json.dumps(line, ensure_ascii=False))


def is_there(church, **fits) -> bool:
    """Whether a line like this was written lately. It's how something that was cut off isn't written twice."""
    for path in reversed(_months(church)[-2:]):
        for row in reversed(path.read_bytes().split(b"\n")[:-1][-400:]):
            line = json.loads(row)
            if all(line.get(k) == v for k, v in fits.items()):
                return True
    return False


def last(church, about: str, run: str) -> str | None:
    """What the newest line about this run of a flow says."""
    for path in reversed(_months(church)):
        for row in reversed(path.read_bytes().split(b"\n")[:-1]):
            if run.encode() in row and (line := json.loads(row)).get("run") == run and line["about"] == about:
                return line["what"]
    return None


def lines(church, since: str = "") -> list[dict]:
    """Every line of every computer, the oldest first."""
    out = []
    for path in sorted(church.path("data/log").glob("*/*.jsonl")):
        if path.parent.name >= since[:7]:
            out += [json.loads(row) for row in path.read_bytes().split(b"\n")[:-1] if row.startswith(b"{")]
    return sorted(out, key=lambda x: x["at"])


def problems(church) -> list[str]:
    """Where the log was changed by hand."""
    out, before = [], {}
    for path in sorted(church.path("data/log").glob("*/*.jsonl")):
        for n, row in enumerate(path.read_bytes().split(b"\n")[:-1], 1):
            where = f"{church.shown(path)}, line {n}"
            try:
                line = json.loads(row)
            except ValueError:
                out.append(f"{where}: it isn't JSON")
                before[path.stem] = row
                continue
            out += [f"{where}: {p}" for p in church.problems("log-line", line)]
            if line.get("before") != (files.mark(before[path.stem]) if path.stem in before else NOTHING):
                out.append(f"{where}: the line before it was changed or taken out by hand")
            before[path.stem] = row
    return out
