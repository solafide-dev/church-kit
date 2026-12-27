"""Put a clip's words in lines: the agent writes the words, and the kit puts their times to them."""

from __future__ import annotations

import json
import re
from pathlib import Path
from string import Template

from kit import clip_words, clips, tools

LISTEN = re.compile(r"^\W*listen\W*:\s*(.+)$", re.I)


def _heard(job) -> dict:
    return json.loads(Path(job.needs["heard"]["file"]).read_text(encoding="utf-8"))


def prepare(job) -> dict:
    held, about = _heard(job), clips.details(clips.sermon_of(job.record))
    pauses, text = [(b, b - a) for a, b in held["quiet"] if b - a >= 0.4], []
    for w in held["words"]:
        while pauses and pauses[0][0] <= w[0] + 0.05:  # each once, before the first word that comes after it
            gap = pauses.pop(0)[1]
            text.append(f"[{gap:.1f} s]" if text else "")
        text.append(w[2])
    parts = [f"### The sermon\n\n" + "\n".join(f"- {k.capitalize()}: {v}" for k, v in about.items()),
             "### What was heard\n\nIn brackets, how long he pauses.\n\n" + " ".join(t for t in text if t),
             f"### What the transcript has\n\n{held['transcript']}"]
    if held["differ"]:
        parts.append("### Where they differ\n\n" + "\n".join(
            f"- at {d['at']:.1f} s: heard \"{d['heard'] or '(nothing)'}\", the transcript \"{d['transcript'] or '(nothing)'}\"" for d in held["differ"]))
    if (job.needs.get("sound") or {}).get("file"):
        parts.append(f"### The sound\n\n`{job.needs['sound']['file']}`. The times above are counted from its beginning.")
    return {"instructions": Template(tools.prompt(job.tool)).safe_substitute(job.settings), "material": "\n\n".join(parts)}


def finish(job, text: str) -> dict:
    from kit.runner import Refused

    held, rows, listen = _heard(job), [], []
    for row in re.sub(r"^```\w*\s*|\s*```$", "", text.strip()).splitlines():
        if found := LISTEN.match(row):
            listen.append(found.group(1).strip())
        else:
            rows.append(row)
    phrases = clip_words.in_lines("\n".join(rows))
    if not phrases:
        raise Refused(["the answer has no words in it."])
    try:
        timed, notes = clip_words.timed(phrases, held["words"], held["transcript"])
    except clip_words.Wrong as wrong:
        raise Refused(wrong.reasons) from None
    for line in listen:
        job.tell(f"listen to this place in the clip: {line}")
    for line in notes:
        job.tell(f"{line}.")
    return {"timed_words": timed}
