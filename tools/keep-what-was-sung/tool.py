"""Write down in a service what was sung at it, once its day is past."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from kit import library, services
from kit.runner import NotYet


def run(job) -> dict:
    today = datetime.now(ZoneInfo(job.church["church"]["timezone"])).date().isoformat()
    if job.needs["date"] >= today:
        raise NotYet(f"the service is on {services.long_date(job.needs['date'])}. What was sung is kept the day after")
    held = library.by_id()
    linked = job.needs.get("songs") or library.find_for([line for line in job.needs["lines"] if isinstance(line.get("song"), str)], None, list(held.values()))[0]
    if not linked:
        job.log("no song in it is in the library, so there is nothing to keep")
        return {}
    return {"songs": library.as_sung(linked, held)}
