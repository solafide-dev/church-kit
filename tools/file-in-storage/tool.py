"""File a sermon's recording in the church's storage, where the way in is a program.

The sermon side is here: which file. Moving it is the storage provider's. Where the way
in is the website or the agent's own connection, this file is not used: the agent is
given prompt.md.
"""

from __future__ import annotations

from kit import copies


def run(job) -> dict:
    name = (job.needs.get("recording") or {}).get("original") or ""
    if not name:
        raise SystemExit("The recording's record does not say the name it arrived with, so it cannot be found to file.")
    handed = job.through(name=name)
    return {"filed": {"at": handed["at"]}}


def prepare(job) -> dict:
    """What the agent is given: the recording's name as it arrived, which is how it is
    found in the folder, and the places it is posted to."""
    from kit import runner

    recording = job.needs.get("recording") or {}
    lines = [f"### The recording\n\nIts name as it arrived (\"original\"): `{recording.get('original') or '(not recorded)'}`"]
    places = {p["at"]: address for p in copies.posts(job.record or {}) if (address := copies.link(job.record, p))}
    if places:
        lines.append("### Where it is posted\n\n" + "\n".join(f"- {k}: {v}" for k, v in places.items()))
    return {"instructions": runner._instructions(job), "material": "\n\n".join(lines)}
