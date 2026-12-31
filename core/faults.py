"""When ChurchKit itself breaks: what's kept of it. Nothing that belongs to the church is in there."""

from __future__ import annotations

import re
import traceback
from pathlib import Path

from . import ROOT, VERSION, clock, files, shapes


def keep(church: Path | None, err: BaseException, ran: str) -> dict:
    """Keeps a bug. The same one twice is one file with a higher number."""
    ours = [(Path(f.filename).relative_to(ROOT).as_posix(), f.name, f.lineno) for f in traceback.extract_tb(err.__traceback__) if Path(f.filename).is_relative_to(ROOT / "core")]
    where, function, line = ours[-1] if ours else ("core", "?", 0)
    kind = type(err).__name__
    name = re.sub(r"[^a-z0-9]+", "-", f"{VERSION}-{kind[:20]}".lower()) + "-" + files.mark([VERSION, kind, where, function])[7:11]
    held = {"id": name[:40], "churchkit": VERSION, "ran": ran[:80], "kind": kind, "where": f"{where}, {function}",
            "lines": [f"{w}, line {n}, {f}" for w, f, n in ours[-8:]] or [where], "first": clock.stamp(), "times": 1}
    if church is None:
        return held
    path = church / "work" / "faults" / f"{held['id']}.json"
    try:
        if path.exists():
            before = shapes.read_file(path)
            held |= {"first": before["first"], "times": before["times"] + 1}
        files.write_json(path, held)
    except (OSError, shapes.Broken, KeyError):
        pass  # the disk is full, or the like: the command still says what happened
    return held
