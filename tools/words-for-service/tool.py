"""Put the words of each passage in an order of service."""

from __future__ import annotations

from kit import services


def run(job) -> dict:
    lines, filled, not_found = services.with_words(job.needs["lines"], job.settings["version"])
    for text in filled:
        job.log(f"words added: {text}")
    for text in not_found:
        job.log(f"no words added: {text}")
    for text in services.gaps({"lines": lines}):
        job.log(f"still missing: {text}")
    return {"lines": lines} if filled else {}
