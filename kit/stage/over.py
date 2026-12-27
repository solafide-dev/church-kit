"""The words on a clip that was cut from a video. The video is upright already, 1080 by 1920; what
is laid on it, and the closing card after it, is a design like any other: the clip's own where it has
one, the church's where that has a part for the video (Footage) and a yes that holds, and the kit's
plain one otherwise."""

from __future__ import annotations

from pathlib import Path


def over_video(video, clip: dict, out, say=print) -> dict:
    """`clip` is what kit.clips.material gives. Returns

        {"file": the finished clip, "cover": a picture of it, "which": "week" (the clip's own design),
         "own" (the church's), "plain" (the kit's) or "instead" (the kit's, in place of the church's),
         "notes": what a program noted, "tell": what the person who approves should hear}

    A fault that a program can find in the clip's own design stops it (SystemExit), said in words."""
    from .. import records
    from ..design import clips, commands, lock

    video, out = Path(video), Path(out)
    record = records.read(clip["ref"]) if clip.get("ref") else None
    week = clips.of_record(record) if record else {"name": out.stem, "sermon": clip.get("sermon") or {}, "clip": {}, "art": []}
    week |= {"clip": {"title": clip.get("title") or "", "length": clip["length"], "phrases": clip["phrases"], "quiet": clip.get("quiet") or []}, "video": str(video),
             "sound": str(clip["sound"]) if clip.get("sound") else str(video)}
    own = commands.weeks_own(record, "clip") if record else None
    if own is not None and not clips.for_video(own):
        raise SystemExit(f"{own} has no part for the video this clip was cut from. Put stage.add(Footage()) first in it, or take the file away to have the church's design, or the kit's plain one.")
    made = lock.make("clip", week, template=own)
    if made.faults or made.lost:
        raise SystemExit("The clip's words cannot go on its video yet:\n" + "\n".join(f"  {line}" for line in made.faults or made.plain_faults))
    cover = out.with_suffix(".jpg")
    whole = clips.make(week, made.drawn.source, out, out.parent, say=say, cover=cover)
    return {"file": str(out), "cover": str(cover), "which": made.which, "notes": list(dict.fromkeys([*made.notes, *whole.notes])),
            "tell": [*([made.said("clip")] if made.which == "instead" else []), *(f"the kit's plain clip has a fault here: {line}" for line in made.plain_faults), *made.told()]}
