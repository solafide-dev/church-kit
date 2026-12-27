"""Find a sermon's post in one place, where the church's way in to that place is a program.

The sermon side is here: which place, and the title and words to look for. Looking is
the provider's. Where the way in is the website or the agent's own connection, this
file is not used: the agent is given `prompt.md`.
"""

from __future__ import annotations

from kit import copies


def run(job) -> dict:
    place = job.settings["place"]
    if copies.posted(job.record, place):
        return {}  # the record has it already
    wording = (job.needs.get("wording") or {}).get(place) or {}
    handed = job.through(
        place=place,
        title=wording.get("title") or job.needs.get("title") or "",
        words=wording.get("words") or "",
        date=str(job.needs.get("date") or ""),
        others=copies.others_there(job.record, place, ("clip",)),  # a clip stands among a place's videos too, and may have its sermon's title
    )
    if handed:
        job.log(f"found in {place}: {handed.get('url')}")
    return {"posts": [{"at": place, **{k: handed[old] for k, old in (("when", "at"), ("url", "url"), ("id_there", "id")) if handed.get(old)}}] if handed else None}
