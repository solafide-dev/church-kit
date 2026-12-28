"""Make a clip from the sermon's video: cut upright around the preacher, with the words over it."""

from __future__ import annotations

from pathlib import Path

from kit import clips, filmed, media


def run(job) -> dict:
    from kit import stage

    upright, seen = filmed.cut(job.record, job.settings, job.log)
    logged, tell = filmed.said(seen, job.settings)
    for line in logged:
        job.log(line)
    for line in tell:
        job.tell(line)
    done = stage.over_video(upright, clips.material(job.record), job.folder / "clip.mp4", say=job.log, faces=seen["faces"])
    for note in done["notes"]:
        job.log(note)
    for line in done["tell"]:
        job.tell(line)
    about = media.probe(Path(done["file"]))
    job.log(f"{Path(done['file']).name}: {about['width']} by {about['height']}, {about['duration']:.0f} seconds")
    return {"video": {"file": str(done["file"])}, **({"cover": {"file": str(done["cover"])}} if done.get("cover") else {})}
