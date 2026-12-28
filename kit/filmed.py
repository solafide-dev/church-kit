"""What a clip and a sermon take from the sermon's video: a clip's stretch cut upright around the
preacher (`cut`), which is what the words are laid on and what a design is looked at over; and where
the cameras change in the whole sermon (`cameras`), for whoever chooses a piece of it.

Finding people and keeping to one of them is `kit/following.py`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import clips, following, media, records
from .text import clock

TASK, LOOKS = "cut-a-clip", ("cut-a-clip", "point-out-the-preacher")


# One clip ------------------------------------------------------------------------------------


def cut(clip: dict, settings: dict, log=print) -> tuple[Path, dict]:
    """A clip's stretch of the video upright, with its sound and no words on it, and what is known of it
    (`following.camera`). It is kept beside what was looked at, and made again only when something it
    hangs on changed."""
    sermon, stretch, sound = clips.sermon_of(clip), clip["stretch"], records.file_of(clip, "sound")
    if sermon is None:
        raise SystemExit(f"The clip's sermon, {clip.get('sermon')}, is not there.")
    if sound is None:
        raise SystemExit("The clip's sound is not on this machine. Its words are timed first.")
    video, shift = clips.source(sermon, "video", log, settings["height"])
    start, length = max(stretch["start"] + shift, 0.0), round(stretch["end"] - stretch["start"], 2)
    folder = records.work_folder(clip) / "looked"
    held = following.look(video, start, length, folder, log)
    seen = following.camera(held, _shots(clip["preacher"], held, length), settings["camera"] == "follow", float(settings["closer"]), held["rate"])
    seen |= {"looked": bool(held["looks"]), "size": held["size"]}
    out, kept = folder / "upright.mp4", folder / "upright.json"
    about = Path(sound).stat()
    mark = hashlib.sha256(json.dumps([held["of"], seen["shots"], about.st_size, about.st_mtime_ns, hashlib.sha256(Path(following.__file__).read_bytes()).hexdigest()]).encode()).hexdigest()
    if not (out.is_file() and kept.is_file() and json.loads(kept.read_text(encoding="utf-8")).get("mark") == mark):
        kept.unlink(missing_ok=True)
        following.upright(video, start, length, held, seen, Path(sound), out, folder, held["rate"])
        records.write_json(kept, {"mark": mark})
    return out, seen


def _shots(preacher: list[dict], held: dict, length: float) -> list[dict]:
    """The preacher's shots as they were pointed out, each edge at the picture where the camera changes: they
    may have been written down when that was known to a fifth of a second alone."""
    edges = [shot[0] for shot in held["shots"]]
    near = lambda t: min(edges, key=lambda e: abs(e - t)) if t and abs(min(edges, key=lambda e: abs(e - t)) - t) <= 0.3 else t
    out = [{**p, "start": near(p["start"])} for p in preacher if p["start"] < length]
    return [{**p, "end": out[n + 1]["start"] if n + 1 < len(out) else length} for n, p in enumerate(out)]


def said(seen: dict, settings: dict) -> tuple[list[str], list[str]]:
    """What is said of a clip's picture: for the log, and for the person who is asked about the clip."""
    logged, tell = [], []
    wide, high = seen["size"]
    larger = 1080 / seen["width"]
    logged.append(f"cut {seen['width']} by {round(seen['width'] * 16 / 9)} out of {wide} by {high}, made {larger:.1f} times larger. "
                  + ("The frame goes after the preacher" if seen["moves"] else "The frame stands still") + (f"; the face comes out {seen['face']} pixels wide" if seen["face"] else ""))
    if not seen["looked"]:
        tell.append("the kit could not look for the preacher in this video by itself on this machine, so the frame stands still where they were pointed out, and nothing was measured. "
                    "Watch the clip to the end: are they in the picture all through, and large enough to watch on a phone?")
    tell += following.told(seen)
    if seen["face"] and seen["face"] < following.SMALL:
        tell.append(f"the preacher is small in this video: the face comes out {seen['face']} pixels wide of 1080, and under {following.SMALL} is hardly a clip of a person. "
                    "One from the sound would be better, or coming closer, for that shot alone (`closer` in who-is-preaching's answer) or for all (the setting `closer`), which makes it larger and softer")
    elif seen["face"] and seen["face"] < following.FAIR:
        logged.append(f"a face from {following.FAIR} pixels is good on a phone, and one from {following.SMALL} is passable")
    if larger > 3:
        tell.append(f"the picture is made {larger:.1f} times larger to fill a phone, so it is soft")
    return logged, tell


def over(week: dict, clip: dict, log=print) -> dict:
    """A clip as its design is looked at, with its own picture under the words, where it is one that is cut
    from video and the preacher is pointed out in it. Any other as it is."""
    step = _step(clip)
    if step is None or not clip.get("preacher") or records.file_of(clip, "sound") is None:
        return week
    video, seen = cut(clip, step, log)
    return {**week, "video": str(video), "faces": seen["faces"]}


def _step(clip: dict) -> dict | None:
    """The settings of the step that cuts this clip from video, in the flow it is on; None where none does."""
    from . import flows, progress

    every = flows.every()
    for name in progress.flows(clip):
        for step in every[name].steps.values() if name in every else ():
            tool = flows.tool_of(step)
            if tool is not None and tool.task == TASK:
                return flows.settings(step)
    return None


# A whole sermon ------------------------------------------------------------------------------

EVERY = 5  # seconds from one look at the whole sermon to the next
ONE_VIEW = 14  # of 255: how far apart two pictures may be, on the whole, and be the same camera's
MOST = 6  # views that are told of; a screen that shows many slides makes one of each


def wanted(flow) -> bool:
    """Whether a flow cuts its clips from video, so that where the cameras stand is worth knowing."""
    from . import flows

    return flow is not None and any((tool := flows.tool_of(step)) is not None and tool.task in LOOKS for step in flow.steps.values())


def cameras(sermon: dict, log=print) -> dict | None:
    """What the cameras of a sermon show, and when: {"views": [{"file", "people", "face", "at": [[from, to], ...]}, ...],
    "more": how many others there were for a moment}, the one that is seen the longest first. Times are the transcript's, to
    about five seconds. `face` is how wide the largest face would come out in a clip, 0 where none is seen: whose it is,
    the kit cannot tell. None where the video is not on this machine."""
    here = clips.video_here(sermon)
    if here is None:
        return None
    video, shift = here
    folder = records.work_folder(sermon) / "cameras"
    about, kept = video.stat(), folder / "cameras.json"
    of = [video.name, about.st_size, about.st_mtime_ns, shift, 1]
    if kept.is_file() and (held := json.loads(kept.read_text(encoding="utf-8")))["of"] == of:
        return held
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.jpg"):
        old.unlink()
    log("looking at where the cameras stand in the sermon's video, once")
    # Only the pictures that stand by themselves in the file are read, so that an hour takes seconds and not many minutes.
    media.ffmpeg("-skip_frame", "nokey", "-i", video, "-an", "-vf", f"fps=1/{EVERY},scale='min({following.WIDE},iw)':-2", "-q:v", "4", folder / "at-%05d.jpg")
    views = _views(sorted(folder.glob("at-*.jpg")))
    longest = media.probe(video)["duration"]
    finders, out = following._finders(log), []
    size = None
    for n, view in enumerate(views[:MOST], 1):
        people, faces = [], []
        for file in view["files"][::max(1, len(view["files"]) // 5)][:5] if finders else []:
            from PIL import Image

            with Image.open(file) as opened:
                image = opened.convert("RGB")
            size = list(image.size)
            seen = following._heads(following._scaled(finders, image, 1.0))
            people.append(len(seen))
            faces.append(max((p["wide"] for p in seen), default=0) * 1080 / following.frame(size)[0])
        middle = view["files"][len(view["files"]) // 2]
        target = folder / f"view-{n}.jpg"
        target.write_bytes(middle.read_bytes())
        half = lambda held: sorted(held)[len(held) // 2] if held else 0
        out.append({"file": str(target), "people": half(people), "face": round(half(faces)), "looked": bool(finders),
                    "at": [[round(max(a * EVERY - shift, 0), 1), round(min(b * EVERY, longest) - shift, 1)] for a, b in view["at"]]})
    for old in folder.glob("at-*.jpg"):
        old.unlink()
    held = {"of": of, "views": out, "more": len(views) - len(out)}
    records.write_json(kept, held)
    return held


def _views(files: list[Path]) -> list[dict]:
    """Pictures, one every few seconds, sorted by the camera they are from: [{"files", "at": [[from, to], ...]}], in numbers of pictures."""
    from PIL import Image

    views: list[dict] = []
    before = None
    for n, file in enumerate(files):
        with Image.open(file) as opened:
            small = opened.convert("L").resize(following.SMALL_PICTURE).tobytes()
        apart = lambda view: sum(abs(p - q) for p, q in zip(small, view["small"])) / len(small)
        view = min(views, key=apart, default=None)
        if view is None or apart(view) > ONE_VIEW:
            view = {"small": small, "files": [], "at": []}
            views.append(view)
        view["files"].append(file)
        if view is before:
            view["at"][-1][1] = n + 1
        else:
            view["at"].append([n, n + 1])
        before = view
    return sorted(views, key=lambda v: -len(v["files"]))


def told(sermon: dict, log=print) -> str:
    """Where the cameras change, for whoever chooses a piece. Nothing here stops the choosing."""
    head = "### The picture\n\nThe clips are cut upright from the sermon's video, around the preacher. "
    try:
        held = cameras(sermon, log)
    except (SystemExit, Exception) as failed:
        return f"{head}It could not be looked at beforehand ({str(failed)[:200]}).\n\n"
    if held is None:
        return f"{head}The video is not on this machine yet, so where its cameras change is not known here.\n\n"
    rows = []
    for n, view in enumerate(held["views"], 1):
        at = [f"{a:.0f} to {b:.0f}" for a, b in view["at"]]
        size = "" if not view["looked"] else "nobody's face is seen" if not view["face"] else (
            f"{view['people']} {'person is' if view['people'] == 1 else 'people are'} found, and the largest face would be {view['face']} pixels wide in a clip"
            + (": good" if view["face"] >= following.FAIR else ": passable" if view["face"] >= following.SMALL else ": too small to be a clip of a person"))
        rows.append(f"- **View {n}**, `{view['file']}`: " + "; ".join(filter(None, [size, f"seconds {', '.join(at[:12])}" + (f" and {len(at) - 12} times more" if len(at) > 12 else "")])) + ".")
    return (f"{head}What its cameras show, in the transcript's seconds, to about {EVERY} of them:\n\n" + "\n".join(rows)
            + (f"\n- {held['more']} other views, each for a shorter while." if held["more"] > 0 else "")
            + "\n\nOpen the pictures: the kit cannot tell whose face it is. **Weigh this, after the words:** of two pieces that are as good, take the one where the preacher is large and one camera stays "
            "on him. A piece may hold a change of camera, and one from a view where he is small is better made from the sound.\n\n")
