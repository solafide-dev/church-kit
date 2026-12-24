"""Find the words of each passage in an order of service."""

from __future__ import annotations

from kit import services


def run(job) -> dict:
    lines = job.needs["lines"]
    found, said = services.find_words(lines, job.settings["version"])
    for passage in found:
        job.log(f"found: {passage}")
    for text in said:
        job.tell(text)
    return {"passage_words": found or None}
