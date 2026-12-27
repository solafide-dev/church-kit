"""Post a sermon to one place, where the church's way in to that place is a program.

This is the sermon side: which place, the title and words written for it, and which
files go up. Getting it there is the provider's. Where the way in is the website or the
agent's own connection, this file is not used: the agent is given `prompt.md`.
"""

from __future__ import annotations

from pathlib import Path

from kit import copies


def picture_for(job) -> str:
    """The sermon's picture as the place wants it. A place whose posting action says
    `picture = "square"` (Spotify crops episode art to a square) is given a square copy,
    made beside the step, so the title is not cut off at both sides."""
    file = (job.needs.get("picture") or {}).get("file") or ""
    provider = getattr(job, "provider", None)
    wants = ((((provider.services.get("posting") or {}).get("actions") or {}).get("post") or {}).get("picture")
             if provider is not None else "")
    if not file or wants != "square" or not Path(file).is_file():
        return file
    from kit import media

    return str(media.square(Path(file), job.folder / "picture-square.jpg"))


def prepare(job) -> dict:
    """What the agent is given: the usual material, with the picture the place wants."""
    from kit import runner

    material = runner._material(job)
    original = (job.needs.get("picture") or {}).get("file") or ""
    wanted = picture_for(job)
    if wanted and wanted != original:
        material = material.replace(f"The file `{original}`. Open it.",
                                    f"The file `{wanted}`. Open it. It is a square copy of the sermon's picture, on the "
                                    f"picture's own ground colour, because {job.provider.title} crops art to a square: "
                                    "upload this one, not the wide one.")
    return {"instructions": runner._instructions(job), "material": material}


def handed_back(place: str, there: dict) -> dict:
    """What a provider says of a post, as the record keeps it."""
    return {"at": place, **{k: there[old] for k, old in (("when", "at"), ("url", "url"), ("id_there", "id")) if there.get(old)}}


def run(job) -> dict:
    place = job.settings["place"]
    made = bool(job.record.get("ai_content"))
    if there := copies.posted(job.record, place):
        if made and job.also("label", id=there.get("id_there", ""), url=copies.link(job.record, there)):
            job.log(f"already posted to {place}, and not posted again: only its label for AI was seen to")
            return {}
        raise SystemExit(f"This sermon is already posted to {place}: {copies.link(job.record, there) or 'its record says so'}. Nothing was posted.")
    wording = (job.needs.get("wording") or {}).get(place) or {}
    if not wording.get("words"):
        raise SystemExit(f"There is no wording for the place '{place}'. A step that writes the posts has to come first, with '{place}' among its places.")
    title = wording.get("title") or job.needs.get("title") or ""
    # Look first, where the way in can: a post made by hand or by an earlier try is taken, not made again.
    others = copies.others_there(job.record, place, ("clip",))  # a clip stands among a place's videos too, and may have its sermon's title
    there = job.also("find", place=place, title=title, words=wording["words"], date=str(job.needs.get("date") or ""), others=others)
    if there:
        job.log(f"already in {place}, so it was not posted again: {there.get('url')}")
        if made:
            job.also("label", id=there.get("id", ""), url=there.get("url", ""))
        return {"posts": [handed_back(place, there)]}
    file = (job.needs.get("video") or job.needs.get("recording") or {}).get("file") or ""
    handed = job.through(
        place=place,
        title=title,
        words=wording["words"],
        file=file,
        picture=picture_for(job),
        subtitles=(job.needs.get("subtitles") or {}).get("file") or "",
        date=str(job.needs.get("date") or ""),
        others=others,
        kept=str(job.work / f"begun-{place}.json"),  # where the place's program notes a post it sent off and has not seen through
    )
    if made:  # a place that takes no label with the video has it put on now; the post stands whatever comes of it
        job.also("label", id=handed.get("id", ""), url=handed.get("url", ""))
    return {"posts": [handed_back(place, handed)]}
