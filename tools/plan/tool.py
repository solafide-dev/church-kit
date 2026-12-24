"""Begin a sermon from a plan: the day, and what is known of it, before any recording."""

from __future__ import annotations

from datetime import date


def start(job) -> list[dict]:
    args = job.args
    day = str(args.get("date") or "").strip()
    try:
        date.fromisoformat(day)
    except ValueError:
        raise SystemExit(f"--date is {day!r}. Write the day like 2026-03-08.") from None
    pieces = {
        "date": day,
        "title": str(args.get("title") or "").strip(),
        "speaker": str(args.get("speaker") or "").strip(),
        "passage": str(args.get("passage") or "").strip(),
    }
    # Planned twice for one day, it is the same sermon, and the kit fills in what is empty.
    return [{"pieces": pieces, "match": {"planned": day}}]
