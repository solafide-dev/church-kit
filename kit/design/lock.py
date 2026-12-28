"""The yes, and what it holds.

Showing: a design is drawn over the kit's made-up weeks, some awkward on purpose, and over
the church's own last weeks, and everything a program can find wrong is said.

The yes: `approve` shows it once more, refuses while anything is wrong, and writes
design/approved/<item>.json: who said yes and when, a mark for every file the look hangs
on, the words the design draws of its own, and the samples it was shown with, each with a
mark and a small copy of every picture. The samples are kept in the lock, so a kit that
later has other samples asks nobody again.

Each week: the church's design is used when its yes still holds and the week passes the
checks. The yes holds when the files are as they were; or when they are not, and the
samples it was given with still come out as the very same pictures (the yes was to the
pictures). When the kit itself has changed and the church's files have not, the pictures
need only be the same to the eye. Otherwise the kit's plain one is made in its place, and
the church is told why."""

from __future__ import annotations

import base64
import hashlib
import json
import re
from functools import lru_cache
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from .. import KIT, ROOT
from . import DRAWN, HERE, NAMES, Busy, Stop, folder, look as whole_look, source_of
from . import engine

SMALL = (32, 18)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:20]


def _text(path: Path) -> bytes:
    """A file as it is compared: the same whichever way its lines end."""
    data = path.read_bytes()
    return data.replace(b"\r\n", b"\n") if path.suffix in (".typ", ".py", ".toml", ".md", ".svg", ".json") else data


def _small(picture) -> str:
    """A picture small enough to keep, to tell later whether another is the same to the eye."""
    return base64.b64encode(picture.convert("RGB").resize(SMALL).tobytes()).decode()  # in colour: a red bar turned green is not the same to the eye


def _alike(one: str, other: str) -> bool:
    a, b = base64.b64decode(one), base64.b64decode(other)
    if len(a) != len(b):
        return False  # also a lock of an earlier kit, which kept them in grey: it is asked for again
    apart = [abs(x - y) for x, y in zip(a, b)]
    return sum(apart) / len(apart) < 1.5 and max(apart) < 40


def _said(item: str, at: Path | None) -> dict:
    """What design/design.toml says that an item's look hangs on."""
    look = whole_look(at)
    own = {k: v for k, v in look[item].items() if k not in ("way", "options")}
    dark = {"dark": look["dark"]} if item != "bulletin" and _asks_for_the_dark(item, at) else {}  # only where it can show: a yes from before 0.8.3 stands
    return {"colors": look["colors"], **dark, "fonts": look["fonts"], "logo": look.get("logo", ""), item: own}


def _asks_for_the_dark(item: str, at: Path | None) -> bool:
    """Whether a church's template draws with the colours it has for a dark ground: it names
    them, or says what a colour stands on (`on:`)."""
    if item == "clip":
        return True  # a design in Python may ask for them in many ways
    base = folder(at) / "templates"
    beside = [p for p in base.glob("*.typ") if p.stem not in DRAWN]
    return any(re.search(r"\bdark\b|\bon\s*:", re.sub(r"(?m)(?<!:)//.*$", "", p.read_text(encoding="utf-8", errors="replace"))) for p in (base / f"{item}.typ", *beside) if p.is_file())


def has_own(item: str, at: Path | None = None) -> bool:
    """Whether the church has a design of its own for the item, and not the kit's plain one."""
    base = folder(at)
    if item == "bulletin":
        return (base / "bulletin.toml").is_file() or (base / "bulletin").is_dir()
    return (base / "templates" / source_of(item)).is_file()


def files(item: str, at: Path | None = None) -> dict[str, str]:
    """What the look of an item hangs on, each with its mark."""
    base = folder(at)
    paths = [*sorted((base / "fonts").glob("*")), *sorted(p for p in (base / "art").rglob("*") if p.is_file())]
    if item == "bulletin":
        paths += [base / "bulletin.toml", *sorted(p for p in (base / "bulletin").rglob("*") if p.is_file())]
    elif item == "clip":
        paths += [base / "templates" / source_of(item)]
    else:
        paths += [base / "templates" / f"{item}.typ", *sorted(p for p in (base / "templates").glob("*.typ") if p.stem not in DRAWN)]
    out = {p.relative_to(base.parent).as_posix(): _sha(_text(p)) for p in paths if p.is_file() and p.suffix != ".md"}
    out["design/design.toml"] = _sha(json.dumps(_said(item, at), sort_keys=True).encode())
    return out


def kit_mark(item: str) -> str:
    """A mark for the kit's own part in how an item is drawn."""
    import typst

    if item == "clip":
        import PIL

        return _sha(b"".join(_text(p) for p in sorted((KIT / "kit" / "stage").glob("*.py")) if p.name in ("canvas.py", "clip.py", "parts.py", "words.py")) + _kits_fonts() + PIL.__version__.encode())
    if item == "bulletin":
        tool = KIT / "tools" / "make-bulletin"
        own = [tool / "kit.typ", tool / "designs" / "classic.toml", *sorted((tool / "templates").glob("*.typ")), *sorted((tool / "blocks").glob("*.toml"))]
    else:
        own = [HERE / "kit.typ"]
    return _sha(b"".join(_text(p) for p in own) + _kits_fonts() + getattr(typst, "__version__", "").encode())


def _kits_fonts() -> bytes:
    """The kit's own fonts draw it too."""
    return b"".join(f"{p.name}:{p.stat().st_size}:".encode() + _file_mark(p) for p in sorted(engine.KIT_FONTS.glob("*")) if p.suffix.lower() in (".ttf", ".otf"))


@lru_cache(maxsize=64)
def _marked(path: str, size: int, when: int) -> bytes:
    return hashlib.sha256(Path(path).read_bytes()).digest()


def _file_mark(path: Path) -> bytes:
    held = path.stat()
    return _marked(str(path), held.st_size, held.st_mtime_ns)


# Showing ----------------------------------------------------------------------------------------------


@dataclass
class Shown:
    name: str
    week: dict
    drawn: engine.Drawn | None = None
    faults: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    own: list[str] = field(default_factory=list)
    read: object = None
    pages: int = 0
    tell: dict = field(default_factory=dict)  # of a clip: what a person may say yes to all the same, by what it is about


def show(item: str, weeks: dict[str, dict], at: Path | None = None, template: Path | None = None, approved: set | None = None, plain: bool = False, settings: dict | None = None,
         look: dict | None = None, resources: Path | None = None) -> list[Shown]:
    """Draw the item for each week and check it. Raises Busy when the machine could not draw one of
    them just now: that is no fault of the design, and is never told as one."""
    from concurrent.futures import ThreadPoolExecutor

    from . import checks

    rules, places = engine.rules(item), engine.font_places(at)
    how = {"template": template, "plain": plain, "settings": settings, "look": look, "resources": resources}

    def one(pair) -> Shown:
        name, week = pair
        try:
            drawn = engine.draw(item, week, at, **how)
            own = _own(drawn, week, at, **how)
        except Busy:
            raise
        except Stop as err:
            return Shown(name, week, faults=[str(err.code if isinstance(err.code, str) else err)])
        result = checks.check(drawn, rules, places, approved=approved, own=own)
        return Shown(name, week, drawn, result["faults"], result["notes"], own, result["read"], result["pages"], result.get("tell") or {})

    if item == "clip" and template is None and not plain and FROM_VIDEO in weeks and not _for_video(at):
        weeks = {k: w for k, w in weeks.items() if k != FROM_VIDEO}  # its design is for sound: a clip from video has the kit's
    if item == "clip" and template is not None and not _for_video(at, template):
        weeks = {k: w for k, w in weeks.items() if k != FROM_VIDEO}
    with ThreadPoolExecutor(max(1, min(len(weeks), _side_by_side(item)))) as pool:  # side by side; reading a PDF is one at a time
        return list(pool.map(one, weeks.items()))


FROM_VIDEO = "from-video"


def _side_by_side(item: str) -> int:
    if item != "clip":
        return 6
    from ..stage import run

    return run.side_by_side()


def _for_video(at: Path | None, template: Path | None = None) -> bool:
    from . import clips

    return clips.for_video(template or engine.template_of("clip", at))


def _own(drawn, week: dict, at: Path | None, **how) -> list[str]:
    """The words a design draws of its own. Of a clip they are known from the drawing itself."""
    if drawn.item == "clip":
        from ..stage.checks import standing

        return standing(drawn.seen, drawn.data["held"])
    return engine.own_words(drawn.item, week, at, **how)


def across(shown: list[Shown]) -> list[str]:
    """What is wrong that only shows between one week and another."""
    from . import checks

    item = next((s.drawn.item for s in shown if s.drawn is not None), None)
    worst = checks.worst_places(shown, engine.rules(item)) if item else []
    return [*checks.labels_alone({s.name: s.read for s in shown if s.read is not None}), *worst]


def fullest(shown: list[Shown]) -> dict | None:
    """Of slides: the slide with the most rows of words to sing, read or say, and how tall
    those words are. No check has an opinion of it, since no check knows the room: it is
    named, so that the person who says yes sees it."""
    least = engine.rules("slides")["checks"]["words"]
    best = None
    for s in shown:
        if s.read is None or s.drawn is None:
            continue
        high = s.read.sizes[0][1] if s.read.sizes else 1080
        for page in range(len(s.read.sizes)):
            rows = [[s.read.words[n] for n in row] for row in s.read.rows if row and s.read.words[row[0]].page == page]
            rows = [row for row in rows if max(w.size for w in row) >= least - 0.01]  # the words themselves, and not a heading or a credit
            if rows and (best is None or len(rows) > best["rows"]):
                sizes = sorted(max(w.size for w in row) for row in rows)
                size = sizes[len(sizes) // 2]
                best = {"rows": len(rows), "slide": page + 1, "sample": s.name, "size": round(size), "share": round(high / size), "ours": not s.week.get("made_up")}
    return best


def weeks_for(item: str, at: Path | None = None, most: int = 3) -> dict[str, dict]:
    """What a design is shown with: the kit's samples, and the church's own last weeks."""
    out = engine.samples(item)
    if at is None or Path(at).resolve() == ROOT.resolve():
        try:
            out |= engine.past(item, most)
        except (SystemExit, Exception):  # a church with no data yet, or data that cannot be read: `churchkit check` says so
            pass
    return out


# The yes ------------------------------------------------------------------------------------------------


def path(item: str, at: Path | None = None) -> Path:
    return folder(at) / "approved" / f"{item}.json"


def read(item: str, at: Path | None = None) -> dict | None:
    try:
        return json.loads(path(item, at).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _kept(week: dict) -> dict:
    """A made-up week as it is kept in the lock: what it was read from."""
    held = {k: week[k] for k in ("sermon",) if week.get(k)}
    if week.get("service"):
        held["service"] = week["raw"] if "raw" in week else week["service"]
    if week.get("clip"):
        held |= {k: week[k] for k in ("clip", "video") if week.get(k)}
    elif week.get("art"):
        held["art"] = Path(week["art"]).name
    return held


def _again(name: str, held: dict) -> dict | None:
    """A week kept in a lock, as it is drawn. None when its picture is no longer there."""
    out = {"name": name, "made_up": True, "sermon": held.get("sermon")}
    if held.get("clip"):
        return {**out, "clip": held["clip"], "video": held.get("video"), "art": []}
    if held.get("service"):
        out["service"] = engine._service(held["service"])
    if held.get("art"):
        art = engine.SAMPLES / "art" / held["art"]
        if not art.is_file():
            return None
        out["art"] = str(art)
    return out


def state(item: str, weeks: dict[str, dict], at: Path | None = None) -> str:
    """A mark of everything a showing hangs on: the design's files, the kit's part, the
    tool's settings, and every week it is drawn over, with its picture."""
    held = []
    for name, week in sorted(weeks.items()):
        art = Path(week["art"]) if week.get("art") and not week.get("clip") else None
        held.append([name, week.get("sermon"), week.get("raw") or week.get("service") or week.get("clip"), _sha(art.read_bytes()) if art and art.is_file() else ""])
    return _sha(json.dumps([item, files(item, at), kit_mark(item), _settings(item), held, engine._church(at)], sort_keys=True, default=str).encode())  # and who the church is: a design may print its name


def _shown_file(item: str, at: Path | None) -> Path:
    return _cache(at) / f"shown-{item}.json"


def keep_shown(item: str, weeks: dict[str, dict], shown: list[Shown], at: Path | None = None) -> None:
    """Keep what a showing with no fault found, so that the yes that follows it does not
    draw everything again: it is the same pictures, unless something changed since."""
    file = _shown_file(item, at)
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps({"state": state(item, weeks, at), "at": records_now(), "lock": _prepared(item, shown, at, _settings(item))}, ensure_ascii=False), encoding="utf-8")


def kept_shown(item: str, weeks: dict[str, dict], at: Path | None = None) -> dict | None:
    """What the last showing found, when nothing it hangs on has changed since; else None."""
    try:
        held = json.loads(_shown_file(item, at).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return held if held.get("state") == state(item, weeks, at) else None


def records_now() -> str:
    from datetime import datetime

    return datetime.now().astimezone().isoformat(timespec="seconds")


def _prepared(item: str, shown: list[Shown], at: Path | None, settings: dict | None) -> dict:
    from . import checks

    words = list(dict.fromkeys(w for s in shown for w in s.own))
    return {"item": item, "files": files(item, at), "kit": kit_mark(item), "words": sorted({checks.fold(w) for w in words}), "words_as_drawn": words,
            **({"settings": settings} if settings is not None else {}),
            **({"told": sorted({about for s in shown for about in s.tell})} if item == "clip" else {}),  # what the yes was given with, and is not said again of each clip
            "samples": {s.name: {**_kept(s.week), "marks": [_sha(p.tobytes()) for p in s.drawn.pages], "small": [_small(p) for p in s.drawn.pages]}
                        for s in shown if s.week.get("made_up") and s.drawn is not None},
            "ours": sorted(s.name.removeprefix("ours-") for s in shown if not s.week.get("made_up"))}


def write(item: str, by: str, shown: list[Shown] | None, at: Path | None = None, note: str = "", settings: dict | None = None, prepared: dict | None = None) -> dict:
    """Write the lock from what was shown: just now, or by the showing before it (`prepared`)."""
    held = prepared if prepared is not None else _prepared(item, shown, at, settings)
    lock = {"item": item, "by": by, "on": date.today().isoformat(), **({"note": note} if note else {}), **{k: v for k, v in held.items() if k != "item"}}
    path(item, at).parent.mkdir(parents=True, exist_ok=True)
    path(item, at).write_text(json.dumps(lock, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    _forget(item, at)
    return lock


def _settings(item: str) -> dict | None:
    if item != "bulletin":
        return None
    from .. import tools

    return tools.settings_for(tools.get("make-bulletin"))


def approve(item: str, by: str, at: Path | None = None, shown: list[Shown] | None = None) -> dict:
    """Record the church's yes. Raises Stop while anything is wrong."""
    shown = shown if shown is not None else show(item, weeks_for(item, at), at)
    if any(s.faults for s in shown) or across(shown):
        raise Stop(f"Not approved: {NAMES[item]} has faults. Put them right, show the church the pictures again, and then record its yes.")
    return write(item, by, shown, at, settings=_settings(item))


def _cache(at: Path | None) -> Path:
    return (at or ROOT) / "work" / "_kit" / "design"


def _forget(item: str, at: Path | None) -> None:
    for old in _cache(at).glob(f"{item}-*.json"):
        old.unlink()


def holds(item: str, at: Path | None = None) -> tuple[bool, str]:
    """Whether the church's yes to its design of an item still holds, and why not. Raises Busy when
    the machine could not draw just now: that is neither yes nor no, and nothing is kept of it."""
    lock = read(item, at)
    if lock is None:
        return False, f"the church has not said yes to its design of {NAMES[item]}"
    now, mark = files(item, at), kit_mark(item)
    changed = sorted(k for k in {*now, *lock["files"]} if now.get(k) != lock["files"].get(k))
    if not changed and mark == lock.get("kit"):
        return True, ""
    # Something it hangs on changed. The yes was to the pictures: it holds while they are the same.
    state = _sha(json.dumps([now, mark, lock["on"], lock["by"]], sort_keys=True).encode())
    cached = _cache(at) / f"{item}-{state}.json"
    if cached.is_file():
        held = json.loads(cached.read_text(encoding="utf-8"))
        return held["holds"], held["why"]
    weeks = {name: week for name, held in lock.get("samples", {}).items() if (week := _again(name, held)) is not None}
    shown = show(item, weeks, at, settings=lock.get("settings")) if weeks else []
    same = bool(shown) and not any(s.faults for s in shown)
    for s in shown:
        kept = lock["samples"][s.name]
        if s.drawn is None or len(s.drawn.pages) != len(kept["marks"]):
            same = False
        elif changed:  # the church's own files changed: to the last dot
            same = same and [_sha(p.tobytes()) for p in s.drawn.pages] == kept["marks"]
        else:  # only the kit changed: the same to the eye
            same = same and all(_alike(_small(p), small) for p, small in zip(s.drawn.pages, kept["small"]))
    why = "" if same else (f"its design of {NAMES[item]} is not what {lock['by']} said yes to on {lock['on']}: "
                           + (f"{', '.join(changed)} changed since, and it now draws differently" if changed else "the kit draws it differently since it was updated"))
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps({"holds": same, "why": why}), encoding="utf-8")
    return same, why


def not_now(item: str) -> str:
    """What to say where `holds` raised Busy, and the command has more to do than this."""
    return f"the church's design of {NAMES[item]} could not be looked at just now, because the machine was too busy to draw it. Nothing is wrong with the design: it is looked at again the next time"


# A week -------------------------------------------------------------------------------------------------


@dataclass
class Made:
    drawn: engine.Drawn  # what goes out
    which: str  # "own": the church's design; "plain": the kit's, which is all it has; "instead": the kit's, in place of the church's; "week": this week's own
    why: list[str] = field(default_factory=list)  # when it is "instead": why the church's own was not used
    faults: list[str] = field(default_factory=list)  # what is wrong with a week's own
    notes: list[str] = field(default_factory=list)
    held_back: engine.Drawn | None = None  # the church's own, which was not used, to look at
    lost: list[str] = field(default_factory=list)  # words the week must show that the kit's plain one could not draw either
    plain_faults: list[str] = field(default_factory=list)  # what is wrong with the kit's plain one itself
    tell: dict = field(default_factory=dict)  # of a clip: what the person who says yes should know, by what it is about
    standing: list[str] = field(default_factory=list)  # words on a week's own that are in no data: the agent's

    def told(self) -> list[str]:
        """What the person who says yes should know, a line for each."""
        return [line for said in self.tell.values() for line in said]

    def said(self, item: str) -> str:
        """For the person who approves: which one this is."""
        if self.which != "instead":
            return ""
        return (f"this is the kit's plain version of {NAMES[item]}, and not the church's own design, because {'; '.join(line.rstrip('. ') for line in self.why)}. "
                f"To use the church's own: put the design right, show the church (churchkit design show {item}) and record its yes (churchkit design approve {item} --by WHO)")


def make(item: str, week: dict, at: Path | None = None, template: Path | None = None, quick: bool = False, settings: dict | None = None, times: list[float] | None = None) -> Made:
    """One item for one week, as the church has it made. `template` is the week's own;
    `settings` are the tool's, when a step of a flow has its own."""
    from . import checks

    rules, places = engine.rules(item), engine.font_places(at)

    def checked(drawn: engine.Drawn, approved: set | None = None, **how) -> dict:
        return checks.check(drawn, rules, places, approved=approved, own=_own(drawn, week, at, settings=settings, **how) if approved is not None else None)

    if template is not None:
        drawn = engine.draw(item, week, at, template=template, quick=quick, settings=settings, times=times)
        result = checked(drawn)
        return Made(drawn, "week", faults=result["faults"], notes=result["notes"], tell=result.get("tell") or {}, standing=result["standing"])
    why: list[str] = []
    held_back = None
    if has_own(item, at) and week.get("video") and not _for_video(at):
        why = ["it has no part for the video a clip was cut from (Footage), and this clip has one"]
    elif has_own(item, at):
        good, reason = holds(item, at)
        if good:
            try:
                drawn = engine.draw(item, week, at, quick=quick, settings=settings, times=times)
                yes = read(item, at)
                result = checked(drawn, set(yes["words"]))
                if not result["faults"]:
                    return Made(drawn, "own", notes=result["notes"], tell={about: said for about, said in (result.get("tell") or {}).items() if about not in yes.get("told", ())})
                why, held_back = [f"this week does not fit it: {' '.join(result['faults'][:3])}" + (f" (and {len(result['faults']) - 3} more)" if len(result["faults"]) > 3 else "")], drawn
            except Busy:
                raise  # the plain one is for a week that does not fit, and not for a machine too busy to draw: the step stops, and is run again
            except Stop as err:
                why = [f"it could not be drawn this week: {err}"]
        else:
            why = [reason]
    drawn = engine.draw(item, week, at, plain=True, quick=quick, settings=settings, times=times)
    result = checked(drawn)
    return Made(drawn, "instead" if why else "plain", why, [], result["notes"], held_back, lost=result["lost"], plain_faults=result["faults"], tell=result.get("tell") or {})


def fits(item: str, record: dict) -> list[str]:
    """Why a week that is known will not be made in the church's own design, as soon as it is
    known: before anything is made. Nothing when it will be, or when the church has no design
    of its own. What is found is kept, and found again only when something has changed."""
    from . import checks

    if not has_own(item) or item == "card" and whole_look()["card"]["picture"] == "weekly":
        return []
    try:
        good, reason = holds(item)
    except Busy:
        return []  # as below
    if not good:
        return [reason]
    try:
        week = engine.of_record(record, item)
        if item == "clip" and not week["clip"].get("phrases"):
            return []
        if item == "card" and not week["sermon"]["title"] or item in ("slides", "bulletin") and not week["service"].get("lines"):
            return []
    except (SystemExit, Exception):
        return []
    state = _sha(json.dumps([week.get("sermon"), week.get("service") or week.get("clip"), files(item), kit_mark(item), _settings(item)], sort_keys=True, default=str).encode())
    cached = _cache(None) / f"{item}-fits-{record['id']}.json"
    if cached.is_file() and (held := json.loads(cached.read_text(encoding="utf-8")))["state"] == state:
        return held["why"]
    try:
        # A card is one picture, and is drawn whole: what cannot be read against what is behind it is foreseen too. Slides
        # and a bulletin are many pages, and the words alone are looked at: is everything there, whole, on the page, large enough.
        drawn = engine.draw(item, week, quick=item not in ("card", "clip"))
        faults = checks.check(drawn, engine.rules(item), engine.font_places(), approved=set(read(item)["words"]), own=_own(drawn, week, None))["faults"]
        why = [f"this week does not fit it: {' '.join(faults[:3])}"] if faults else []
    except Busy:
        return []  # the machine was too busy to draw: nothing is foreseen and nothing kept, and the next command tries again
    except Stop as err:
        why = [f"it cannot be drawn this week: {err}"]
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps({"state": state, "why": why}), encoding="utf-8")
    return why
