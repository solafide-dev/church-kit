"""Post a clip to one place. This is the clip's side: that it may go, and what goes. Getting it
there is the provider's (`posting.clip`)."""

from __future__ import annotations

from kit import clips, copies, records


def may_go(job) -> tuple[str, dict]:
    """The place and the words for it. Stops when the clip must not be posted there."""
    place, clip = job.settings["place"], job.record
    if there := copies.posted(clip, place):
        raise SystemExit(f"This clip is already posted to {place}: {copies.link(clip, there) or 'its record says so'}. Nothing was posted.")
    if other := clips.twin(clip, place):
        raise SystemExit(f"{records.ref(other)} is the same piece of the same sermon, and is posted to {place} already: "
                         f"{copies.link(other, copies.posted(other, place)) or 'its record says so'}. Nothing was posted.")
    if why := clips.may_go(clip):
        raise SystemExit(f"Nothing was posted: {why}")
    wording = (job.needs.get("wording") or {}).get(place) or {}
    if not wording.get("words"):
        raise SystemExit(f"There is no wording for the place '{place}'. A step that writes the clip's posts has to come first, with '{place}' among its places.")
    return place, wording


def prepare(job) -> dict:
    from kit import runner

    place, wording = may_go(job)
    sermon = clips.sermon_of(job.record)
    about = clips.details(sermon)
    rows = [f"- {k.capitalize()}: {v}" for k, v in about.items()]
    if "ai_content" in sermon:
        rows.append(f"- Altered or AI-made: {'yes' if sermon['ai_content'] else 'no'}")
    if whole := next((copies.link(sermon, p) for p in copies.posts(sermon, place)), ""):
        rows.append(f"- The whole sermon in the same place: {whole}")
    parts = [f"### Title\n\n{wording.get('title') or job.record['title']}", f"### Words\n\n{wording['words']}", f"### The clip's video\n\nThe file `{job.needs['video']['file']}`."]
    if cover := (job.needs.get("cover") or {}).get("file"):
        parts.append(f"### Its cover\n\nThe file `{cover}`.")
    parts.append("### The sermon it is a piece of\n\n" + "\n".join(rows))
    return {"instructions": runner._instructions(job), "material": "\n\n".join(parts)}


def run(job) -> dict:
    made = bool(clips.sermon_of(job.record).get("ai_content")) if clips.sermon_of(job.record) else False
    place = job.settings["place"]
    if made and (there := copies.posted(job.record, place)) and job.also("label", id=there.get("id_there", ""), url=copies.link(job.record, there)):
        job.log(f"already posted to {place}, and not posted again: only its label for AI was seen to")
        return {}
    place, wording = may_go(job)
    title = wording.get("title") or job.record["title"]
    # Look first, where the way in can: a post made by hand or by an earlier try is taken, not made again.
    others = copies.others_there(job.record, place, (clips.KIND, "sermon"))
    if there := job.also("find-clip", place=place, title=title, words=wording["words"], others=others):
        job.log(f"already in {place}, so it was not posted again: {there.get('url')}")
        if made:
            job.also("label", id=there.get("id", ""), url=there.get("url", ""))
        return {"posts": [handed_back(place, there)]}
    handed = job.through(place=place, title=title, words=wording["words"], file=job.needs["video"]["file"],
                         cover=(job.needs.get("cover") or {}).get("file") or "", others=others,
                         kept=str(job.work / f"begun-{place}.json"))
    if made:  # a place that takes no label with the video has it put on now; the post stands whatever comes of it
        job.also("label", id=handed.get("id", ""), url=handed.get("url", ""))
    return {"posts": [handed_back(place, handed)]}


def handed_back(place: str, there: dict) -> dict:
    """What a provider says of a post, as the record keeps it."""
    return {"at": place, **{k: there[old] for k, old in (("when", "at"), ("url", "url"), ("id_there", "id")) if there.get(old)}}
