"""Make a clip from the sermon's video: cut upright around the preacher, with the words over it."""

from __future__ import annotations

from pathlib import Path

from kit import clips, following, media


def cut(job) -> tuple[Path, dict]:
    """The clip upright, with its sound and no words on it."""
    sermon, stretch = clips.sermon_of(job.record), job.needs["stretch"]
    if sermon is None:
        raise SystemExit(f"The clip's sermon, {job.record.get('sermon')}, is not there.")
    video, shift = clips.source(sermon, "video", job.log, job.settings["height"])
    start, length = max(stretch["start"] + shift, 0.0), round(stretch["end"] - stretch["start"], 2)
    folder = job.work / "looked"
    held = following.look(video, start, length, folder, job.log)
    preacher = [{**p, "end": min(p["end"], length)} for p in job.needs["preacher"] if p["start"] < length]
    seen = following.camera(held, preacher, job.settings["camera"] == "follow", float(job.settings["closer"]), clips.FPS)
    larger = 1080 / seen["width"]
    job.log(f"cut {seen['width']} by {seen['height']} out of {held['size'][0]} by {held['size'][1]}, made {larger:.1f} times larger. "
            + ("The frame goes after the preacher" if seen["moves"] else "The frame stands still") + (f"; the face comes out {seen['face']} pixels wide" if seen["face"] else ""))
    if not held["looks"]:
        job.tell("the kit could not look for the preacher in this video by itself on this machine, so the frame stands still where they were pointed out, and nothing was measured. "
                 "Watch the clip to the end: are they in the picture all through, and large enough to watch on a phone?")
    if held["looks"] and seen["found"] < 0.7:
        job.tell(f"the preacher was found in only {seen['found'] * 100:.0f}% of the looks in one shot of this clip, so the frame may not be on them all the way through. Watch it to the end")
    if seen["face"] and seen["face"] < following.SMALL:
        job.tell(f"the preacher is small in this video: the face comes out {seen['face']} pixels wide of 1080, and under {following.SMALL} is hardly a clip of a person. "
                 "One from the sound would be better, or the setting `closer`, which makes it larger and softer")
    elif seen["face"] and seen["face"] < following.FAIR:
        job.log(f"a face from {following.FAIR} pixels is good on a phone, and one from {following.SMALL} is passable")
    if larger > 3:
        job.tell(f"the picture is made {larger:.1f} times larger to fill a phone, so it is soft")
    out = job.folder / "upright.mp4"
    following.upright(video, start, length, held, seen, Path(job.needs["sound"]["file"]), out, job.folder, clips.FPS)
    return out, seen


def run(job) -> dict:
    from kit import stage

    upright, _ = cut(job)
    out = job.folder / "clip.mp4"
    done = stage.over_video(upright, clips.material(job.record), out, say=job.log)
    for note in done["notes"]:
        job.log(note)
    for line in done["tell"]:
        job.tell(line)
    upright.unlink(missing_ok=True)
    about = media.probe(Path(done["file"]))
    job.log(f"{Path(done['file']).name}: {about['width']} by {about['height']}, {about['duration']:.0f} seconds")
    return {"video": {"file": str(done["file"])}, **({"cover": {"file": str(done["cover"])}} if done.get("cover") else {})}
