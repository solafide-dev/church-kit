"""A clip as an item of the church's look: what goes into one, how it is drawn, and what is
looked at of it. The drawing itself is in kit/stage/. What draws it is a Python file, clip.py: the
church's in design/templates/, a clip's own in its working folder, or the kit's plain one."""

from __future__ import annotations

import json
import tempfile
from functools import lru_cache
from pathlib import Path

from .. import ROOT
from . import HERE, Busy, Stop, folder, inks

SAMPLES = HERE / "samples" / "clips.json"
FROM_VIDEO = "from-video"
FEW = 12  # moments asked for by name that are also looked at, and not only drawn
PICTURES = (".jpg", ".jpeg", ".png", ".webp")


# What goes into one ------------------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _samples() -> tuple:
    held = json.loads(SAMPLES.read_text(encoding="utf-8"))
    out = [{"name": s["name"], "made_up": True, "sermon": s["sermon"], "clip": {k: s[k] for k in ("title", "length", "phrases")}, "art": []} for s in held]
    return (*out, {**out[0], "name": FROM_VIDEO, "video": "made-up"})


def samples() -> dict[str, dict]:
    """The kit's made-up clips: long and short, with everything and with little; and one that was cut from a video."""
    return {s["name"]: dict(s) for s in _samples()}


def of_record(record: dict) -> dict:
    """A clip the church keeps, as it is drawn: a record of the type clip."""
    from .. import clips, records

    held = clips.material(record)
    sermon = clips.sermon_of(record)
    from .. import DATA

    file = ((sermon or {}).get("picture") or {}).get("file")
    return {"name": record["id"], "sermon": {k: held["sermon"].get(k) or "" for k in ("title", "passage", "speaker", "date")} | {"series": str((sermon or {}).get("custom-series") or "")},
            "clip": {"title": held["title"], "length": held["length"], "phrases": held["phrases"] or [], "quiet": held["quiet"]},
            "sound": str(held["sound"]) if held["sound"] else None, "card": str(DATA / file) if file and (DATA / file).is_file() else None,
            "art": [str(p) for p in art_of(records.work_folder(record) / "design" / "clip")]}


def art_of(where: Path) -> list[Path]:
    """The pictures that were brought in for one clip."""
    return [p for p in sorted(where.glob("art*")) if p.suffix.lower() in PICTURES]


def past(most: int = 3) -> dict[str, dict]:
    """The church's own last clips, newest first, as far as their words are timed."""
    from .. import clips, contracts, records

    if clips.KIND not in contracts.types():
        return {}
    out = {}
    for record in sorted(records.every(on=clips.KIND), key=lambda r: str(r.get("id")), reverse=True):
        try:
            week = of_record(record)
        except (SystemExit, Exception):
            continue
        if week["clip"]["phrases"]:
            out[f"ours-{record['id']}"] = week
        if len(out) >= most:
            break
    return out


def held_for(week: dict, look: dict, at: Path | None, notes: list[str]) -> dict:
    """Everything a design is given (kit/stage/clip.py), from a clip and the church's look."""
    from .. import services
    from . import engine

    clip, sermon = week["clip"], week.get("sermon") or {}
    if not clip.get("phrases"):
        raise Stop("This clip's words have no times yet, so there is nothing to draw. Its words are timed first.")
    words, phrases, n = [], [], 0
    for phrase in clip["phrases"]:
        lines = []
        for line in phrase:
            lines.append(list(range(n, n + len(line))))
            n += len(line)
            words += [[round(float(a), 3), round(float(b), 3), str(t)] for a, b, t in line]
        phrases.append(lines)
    try:
        long = services.long_date(sermon["date"]) if sermon.get("date") else ""
    except (ValueError, SystemExit):
        long = ""
    mark = _mark(look, at)
    fonts = engine._fonts_for(look, at, notes)
    return {"words": words, "phrases": phrases, "length": float(clip.get("length") or words[-1][1] + 0.2), "quiet": clip.get("quiet") or [],
            "name": clip.get("title") or "", **{k: sermon.get(k) or "" for k in ("title", "passage", "speaker", "series")}, "day": long,
            "church": engine._church(at), "logo": str(mark) if mark else None, "art": [str(p) for p in week.get("art") or []], "card": week.get("card"), "video": week.get("video"), **({"faces": week["faces"]} if week.get("faces") else {}), **_pace(week.get("video")),
            "pictures": [str(folder(at) / "art")] if (folder(at) / "art").is_dir() else [],
            "look": {"colors": look["colors"], "dark": look["dark"], "fonts": fonts, "ink": inks(look)[0], "places": engine.font_places(at)}}


def _pace(video: str | None) -> dict:
    """How many pictures a second a clip from video has: as many as its video, so that none is shown twice."""
    from .. import following

    return {"fps": following.rate_of(Path(video))} if video and video != "made-up" else {}


def _mark(look: dict, at: Path | None) -> Path | None:
    from .. import services
    from ..settings import settings

    kinds = (".svg", ".png", ".jpg", ".jpeg")
    name = str((look.get("clip") or {}).get("logo") or look.get("logo") or "")
    if name and (path := folder(at) / "art" / name).is_file() and path.suffix.lower() in kinds:
        return path
    if at is None or Path(at).resolve() == ROOT.resolve():
        try:
            return services.logo(settings(), "", kinds, "clip")[0]
        except SystemExit:
            return None
    return None


def made_up_video(folder: Path, length: float) -> str:
    """A moving picture to try a design on that puts words over a video: nobody is in it."""
    from .. import media

    kept = ROOT / "work" / "_kit" / "design" / f"made-up-{round(length)}.mp4"
    if not kept.is_file():
        kept.parent.mkdir(parents=True, exist_ok=True)
        media.ffmpeg("-loop", "1", "-framerate", "30", "-i", HERE / "samples" / "art" / "busy.jpg", "-vf", "scale=-2:2100,crop=1080:1920:'(iw-1080)*(0.5+0.4*sin(t/6))':90,format=yuv420p",
                     "-t", f"{length:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-an", kept)
    return str(kept)


# Drawing it ----------------------------------------------------------------------------------------------


def _plainly(design: Path, at: Path | None, fault: Exception) -> Stop:
    from . import engine

    design, root = Path(design).resolve(), Path(at or ROOT).resolve()
    where = "The kit's plain clip" if engine.PLAIN.resolve() in design.parents else design.relative_to(root).as_posix() if root in design.parents else design.name
    return Stop(f"{where} cannot be drawn: {fault}")


def draw(week: dict, look: dict, at: Path | None, source: Path, scramble: set | None = None, quick: bool = False, times: list[float] | None = None):
    """Some moments of a clip, and all of its words: what a showing, a check and the yes go by. The moments
    somebody asked for (`times`) are drawn alone, so that they are there in seconds, and looked at by
    themselves (`stage.checks.of_moments`) when they are few."""
    from .. import media
    from ..stage import run
    from . import engine

    notes: list[str] = []
    held = held_for(week, look, at, notes)
    if held["video"] == "made-up":
        held["video"] = made_up_video(Path(tempfile.gettempdir()), held["length"])
    try:
        if week.get("sound") and Path(week["sound"]).is_file():
            held["voice"] = run.loudness(Path(week["sound"]), held["length"])
        seen = run.look(Path(source), held, times=[] if quick else times, grounds=not quick and len(times or ()) <= FEW, every=0 if times is not None and not quick else 0.1)
    except run.Fault as fault:
        raise _plainly(Path(source), at, fault) from None
    except media.Crowded as crowded:
        raise Busy(str(crowded)) from None
    except media.MediaError as err:
        raise Stop(str(err)) from None
    except MemoryError:
        raise Busy("This machine has too little memory free to draw a clip just now. Do it again when less is being done on it.") from None
    drawn = engine.Drawn("clip", b"", seen.pages, seen.grounds, {"sermon": week.get("sermon") or {}, "held": held}, [], 1.0, [], None, notes)
    drawn.seen = seen
    return drawn


def make(week: dict, source: Path, out: Path, work: Path, say=print, cover: Path | None = None, at: Path | None = None, look: dict | None = None):
    """Draw the whole of it to a file, with its sound."""
    from .. import media
    from ..stage import run
    from . import look as whole_look

    held = held_for(week, look or whole_look(at), at, [])
    if held["video"] == "made-up":
        held["video"] = made_up_video(work, held["length"])
    sound = week.get("sound") or (week.get("video") if week.get("video_has_sound") else None)
    try:
        if sound:
            held["voice"] = run.loudness(Path(sound), held["length"])
        return run.draw(Path(source), held, Path(out), Path(work), sound=Path(sound) if sound else None, say=say, cover=cover)
    except run.Fault as fault:
        raise _plainly(Path(source), at, fault) from None
    except media.Crowded as crowded:
        raise Busy(str(crowded)) from None
    except media.MediaError as err:
        raise Stop(str(err)) from None


def no_footage(source: Path) -> str:
    return f"{source} has no part for the video this clip was cut from. Put stage.add(Footage()) first in it, or take the file away to have the church's design, or the kit's plain one."


def for_video(source: Path) -> bool:
    """Whether a design has a part for the video a clip was cut from."""
    text = "\n".join(line.split("#")[0] for line in Path(source).read_text(encoding="utf-8", errors="replace").splitlines())
    return "Footage" in text


def check(drawn, rules: dict, approved: set | None = None) -> dict:
    """What is wrong with a clip, as kit/design/checks.py says it of a card."""
    from ..stage import checks as of_clips

    seen = getattr(drawn, "seen", None)
    if seen is None or seen.partly:
        got = of_clips.of_moments(seen, drawn.data["held"], rules) if seen is not None and seen.grounds else {}
        return {"faults": [], "tell": {}, "notes": [], "standing": [], "lost": [], "read": None, "pages": len(drawn.pages), **got}
    got = of_clips.check(seen, drawn.data["held"], rules, approved)
    from . import engine

    text = " ".join(filter(None, [*(w[2] for w in drawn.data["held"]["words"]), *(str(v) for v in (drawn.data["sermon"] or {}).values())]))
    if lacking := engine.lacking(text):
        got["faults"].insert(0, f"no font here has the letters {' '.join(lacking[:24])}. Bring in one that has them: uv run kit design take FILE-OR-ADDRESS (the Noto fonts are free and cover most writing)")
        got["lost"] = got["lost"] or [w[2] for w in drawn.data["held"]["words"] if set(w[2]) & set(lacking)]
    return {**got, "notes": [*got["notes"], *drawn.notes], "read": None, "pages": len(drawn.pages)}


def sheet(drawn):
    """The moments that were drawn, side by side, each with its time."""
    from . import engine

    times = drawn.seen.times if getattr(drawn, "seen", None) else range(len(drawn.pages))
    return engine.sheet(drawn.pages, min(5, max(1, len(drawn.pages))), 300, [f"{t:.1f} s" for t in times])
