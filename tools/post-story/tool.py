"""Post a clip as a story. This is the clip's side: that it may go, and that it is short enough. Getting
it there is the provider's (`posting.story`)."""

from __future__ import annotations

from pathlib import Path

from kit import clips


def _video(job) -> Path:
    return clips.as_a_story(job.record, Path(job.needs["video"]["file"]), job.folder, job.log)


def prepare(job) -> dict:
    from kit import runner

    place = clips.may_post(job)
    return {"instructions": runner._instructions(job),
            "material": f"### The story's video\n\nThe file `{_video(job)}`.\n\n{clips.about_its_sermon(job.record, place.removesuffix('-story'))}"}


def run(job) -> dict:
    place = clips.may_post(job)
    handed = job.through(place=place, file=str(_video(job)), ai=bool((clips.sermon_of(job.record) or {}).get("ai_content")),
                         kept=str(job.work / f"begun-{place}.json"))
    return {"posts": [{"at": place, **{k: handed[old] for k, old in (("when", "at"), ("url", "url"), ("id_there", "id")) if handed.get(old)}}]}
