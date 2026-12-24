"""Find each song of a service in the church's library."""

from __future__ import annotations

from kit import library, records


def run(job) -> dict:
    found, said = library.find_for(job.needs["lines"], job.needs.get("songs"), library.every())
    for name, entry in found.items():
        job.log(f"{name}: {entry['song']}")
    for text in said:
        job.tell(text.replace("SERVICE", records.ref(job.record)))
    return {"songs": found or None}
