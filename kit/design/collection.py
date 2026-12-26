"""What an item that is made new each week is made from: the church's look in words
(design/language.md), and its collection, design/collection/ITEM/. There is no one design that
every week begins from, and nothing here is locked. Each card that a person said yes to joins the
collection by itself, with the source it was drawn from. A sketch the church liked is kept there too, and
what a church had before there was a collection was taken in: `kind` says which each is. The
agent looks at all of it each week, and begins from one of them or from nothing.

    design/collection/card/2026-03-08-the-gate/
        card.jpg        as it was drawn
        card.typ        what drew it, and any template it takes in
        art.jpg         that week's picture, where it had one
        about.json      which sermon, who said yes and when, what they said, where the picture is
                        from, its colours and fonts, and what it was begun from

Nothing here refuses a card. It is said when one is another over again: likeness is for a person
to judge, and whether a card can be read is for checks.py."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path

from .. import DATA, ROOT
from . import DRAWN, FOLDER, NAMES, Busy, Stop, is_plain, look, way
from . import engine

HELD = FOLDER / "collection"
OLD = FOLDER / "examples"  # cards the church chose, before 0.8.3
PICTURES = (".png", ".jpg", ".jpeg", ".webp")
FEW = 4
NEWEST, MOST = 6, 18  # on a sheet: the newest, and how many in all


# What is in it ----------------------------------------------------------------------------------------


def members(item: str) -> list[dict]:
    """Every member, newest first: what about.json says, with its `name` and `folder`."""
    out = []
    for folder in (HELD / item).glob("*"):
        if folder.is_dir() and not _fault(folder):  # one that cannot be used is passed over, and `problems` says which
            out.append({**json.loads((folder / "about.json").read_text(encoding="utf-8")), "name": folder.name, "folder": folder})
    day = lambda m: str((m.get("sermon") or {}).get("date") or "")
    return sorted(out, key=lambda m: (str(m.get("on") or day(m)), day(m), m["name"]), reverse=True)  # by the day of the yes, and of one day by the sermon's


def problems(item: str = "") -> list[str]:
    """Each member of the collection that cannot be used, and is passed over: which, and why."""
    folders = sorted(p for one in ([item] if item else DRAWN) for p in (HELD / one).glob("*") if p.is_dir())
    return [f"{_rel(folder)} is passed over in the collection: {why}. Put that file back as git has it, or take the member out (uv run kit design drop {_rel(folder).removeprefix('design/')})"
            for folder in folders if (why := _fault(folder))]


def _fault(folder: Path) -> str:
    """What is wrong with a member's files, or ""."""
    try:
        said = json.loads((folder / "about.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return "it has no about.json"
    except (OSError, ValueError):
        return "its about.json cannot be read"
    texts = lambda held: all(isinstance(v, (str, int, float)) for v in held.values())
    if not isinstance(said, dict):
        return "its about.json is not a record of a member"
    sermon, where = said.get("sermon", {}), said.get("layout", {})
    if not isinstance(sermon, dict) or not texts(sermon):
        return "`sermon` in its about.json is not a record of a sermon"
    if not isinstance(where, dict) or "title" in where and not (isinstance(where["title"], list) and len(where["title"]) == 4 and all(isinstance(v, (int, float)) for v in where["title"])):
        return "`layout` in its about.json is not what the kit writes there"
    if wrong := next((k for k, v in said.items() if k not in ("sermon", "layout", "colors", "fonts") and not isinstance(v, (str, int, float))), None):
        return f"`{wrong}` in its about.json is not a text"
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() in PICTURES and not opens(path):
            return f"{path.name} is not a picture that can be opened"
    return ""


def opens(path: Path) -> bool:
    """Whether a picture can be opened, all of it."""
    try:
        held = path.stat()
        return _opens(str(path), held.st_size, held.st_mtime_ns)
    except OSError:
        return False


@lru_cache(maxsize=512)
def _opens(path: str, size: int, when: int) -> bool:
    from PIL import Image

    try:
        with Image.open(path) as picture:
            picture.draft("L", (240, 135))  # a JPEG is read small, which is quick
            picture.load()
        return True
    except Exception:
        return False


def is_what(held: dict, item: str) -> str:
    """What a member is, for whoever looks at the list: nothing is called approved that nobody approved."""
    sermon, who, on = held.get("sermon") or {}, held.get("by"), held.get("on")
    what, whose = {"card": "card", "slides": "deck", "bulletin": "bulletin"}[item], f" for {sermon['id']}" if sermon.get("id") else ""
    liked, yes = f"{who} liked it, {on}" if who else "", f"{who} said yes to it on {on}" if who else "nobody has said yes to it"
    said = {"approved": f"the {what}{whose}: {yes}", "option": f"a {what} made{whose} and not used: {liked}", "sketch": f"a sketch, for no sermon: {liked}",
            "design": f"taken in from before 0.8.3, the design that weeks were begun from: {yes}",
            "example": f"taken in from before 0.8.3, a {what}{whose} that was kept as an example"}.get(held.get("kind"), f"a {what}{whose}: {yes}")
    return said + ("; begun from " + str(held["began_from"]) if held.get("began_from") else "") + ("; a picture alone, to learn from" if source_of(held, item) is None else "")


def member(item: str, name: str) -> dict | None:
    return next((m for m in members(item) if m["name"] == name), None)


def picture_of(held: dict, item: str) -> Path | None:
    return next((p for p in sorted(held["folder"].glob(f"{item}.*")) if p.suffix.lower() in PICTURES), None)


def source_of(held: dict, item: str) -> Path | None:
    """What draws it: its template (of a bulletin, its folder); None for a member that is a picture alone."""
    if item == "bulletin":
        return held["folder"] if (held["folder"] / "bulletin.toml").is_file() or (held["folder"] / "bulletin").is_dir() else None
    path = held["folder"] / f"{item}.typ"
    return path if path.is_file() else None


def art_in(held: dict) -> Path | None:
    return next((p for p in sorted(held["folder"].glob("art.*")) if p.suffix.lower() in PICTURES), None)


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


# Joining it -------------------------------------------------------------------------------------------


def parts(source: Path, item: str) -> dict[str, bytes]:
    """The files that draw it, by the name each has in a member's folder: the source, and the templates it takes in."""
    if item == "bulletin":
        found = [p for p in (source / "bulletin.toml", *sorted((source / "bulletin").rglob("*"))) if p.is_file()]
        return {p.relative_to(source).as_posix(): p.read_bytes() for p in found}
    out, waiting = {f"{item}.typ": source.read_bytes()}, [source.read_text(encoding="utf-8", errors="replace")]
    while waiting:
        for name in re.findall(r'(?:import|include)\s+"(?:/design/templates/)?([\w-]+\.typ)"', waiting.pop()):
            beside = next((p for p in (source.parent / name, FOLDER / "templates" / name) if p.is_file()), None)
            if beside and name not in out:
                out[name] = beside.read_bytes()
                waiting.append(beside.read_text(encoding="utf-8", errors="replace"))
    return out


def stage(folder: Path, item: str, *, source: Path, art: Path | None, drawn: engine.Drawn, about: dict) -> None:
    """Keep, in a folder of this machine's, all that a member is made of, as it was drawn: what was
    looked at is what joins, whatever is changed in the week's folder afterwards."""
    if folder.is_dir():
        shutil.rmtree(folder)  # ours alone, and made anew
    folder.mkdir(parents=True)
    for name, content in parts(source, item).items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(content)
    shown = drawn.pages[0] if item == "card" else engine.sheet(drawn.pages[:12], 4, 420)
    shown.convert("RGB").save(folder / f"{item}.jpg", quality=88, optimize=True)
    if art:
        _smaller(art, folder / "art.jpg")
    held = look()
    about = {**about, "colors": {**held["colors"], "dark": held["dark"]}, "fonts": held["fonts"], "layout": layout(drawn) if item == "card" else None}
    _write(folder, about)


def _smaller(source: Path, target: Path) -> None:
    from PIL import Image

    with Image.open(source) as picture:
        picture = picture.convert("RGB")
        picture.thumbnail((2400, 2400))
        picture.save(target, quality=88, optimize=True)


def _write(folder: Path, about: dict) -> None:
    held = {k: v for k, v in about.items() if v not in (None, "", {}, []) and k not in ("name", "folder")}
    (folder / "about.json").write_text(json.dumps(held, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def add(item: str, name: str, made: Path, **said) -> Path:
    """Put a member in from a folder that holds one. One of the same name that is not the same
    stays: this one is then called name-2."""
    name = re.sub(r"[^\w-]+", "-", name).strip("-") or item
    about = {**json.loads((made / "about.json").read_text(encoding="utf-8")), **{k: v for k, v in said.items() if v}}
    files = {p.relative_to(made).as_posix(): p.read_bytes() for p in made.rglob("*") if p.is_file() and p.name != "about.json"}
    n, target = 1, HELD / item / name
    while target.exists():
        there = {p.relative_to(target).as_posix(): p.read_bytes() for p in target.rglob("*") if p.is_file() and p.name != "about.json"}
        if there == files:  # it is in already: what is newly said of it is added
            try:
                about = {**json.loads((target / "about.json").read_text(encoding="utf-8")), **{k: v for k, v in said.items() if v}}
            except (OSError, ValueError):
                pass
            _write(target, about)
            return target
        n += 1
        target = HELD / item / f"{name}-{n}"
    for path, content in files.items():
        (target / path).parent.mkdir(parents=True, exist_ok=True)
        (target / path).write_bytes(content)
    _write(target, about)
    return target


def waiting(record: dict, item: str, option: int = 1) -> Path:
    """Where this machine keeps what a week handed in, until it has its yes."""
    from . import commands

    return commands.week_folder(record, item) / "handed-in" / str(option)


def of_sermon(record: dict) -> dict:
    return {k: v for k, v in {"id": record.get("id"), **{p: record.get(p) for p in ("title", "passage", "speaker", "date")}}.items() if v}


def picture_said(record: dict, option: int = 1) -> str:
    """What design/pictures.md says of where a week's picture is from."""
    from .. import records

    what, path = f"`the picture of {records.ref(record)}" + (f", option {option}`" if option > 1 else "`"), FOLDER / "pictures.md"
    return _said_there(what, path)


def picture_of_sketch(name: str) -> str:
    return _said_there(f"`the picture of the sketch {name}`", FOLDER / "pictures.md")


def _said_there(what: str, path: Path) -> str:
    if not path.is_file():
        return ""
    line = next((line for line in reversed(path.read_text(encoding="utf-8").splitlines()) if line.startswith("- ") and f"{what}." in line), "")
    return line.partition(f"{what}. ")[2]


ABOUT = {"card": r"card|picture|slide|image|cover|thumbnail|artwork|design|option", "slides": r"slide|deck|presentation|screen", "bulletin": r"bulletin"}


def pause_for(flow, made_by: str, item: str) -> str:
    """The pause at which a person says yes to what a step made: of those after it, the first that
    asks about the item, so that a yes to the cut is no yes to the card, also where the cut's pause
    mentions the card; then the first that mentions it; and where none does, the first."""
    from .. import flows

    after = [s for s in flows.order(flow) if s.is_pause and made_by in flows.ancestors(flow, s.id)]
    speaks = [s for s in after if re.search(rf"\b(?:{ABOUT[item]})s?\b", s.pause, re.I)]
    asks = [s for s in speaks if re.search(rf"\b(?:{ABOUT[item].removesuffix('|design|option')})s?\b", " ".join(re.findall(r"[^.?!]*\?", s.pause)) or s.pause, re.I)]
    return next((s.id for s in (asks or speaks or after)), "")


def at_the_yes(flow, step, record: dict, by: str, note: str = "") -> list[str]:
    """A person said yes at a pause: what was made new for the week, and is what this pause is
    about, joins the collection. Returns what to say of it. Whatever goes wrong here, the yes stands."""
    from .. import flows, progress

    out, held = [], progress.steps(record, flow.name)
    for earlier in flows.ancestors(flow, step.id):
        tool = flows.tool_of(flow.steps[earlier])
        if tool is None or tool.item not in DRAWN or "done" not in held.get(earlier, {}):
            continue
        item = tool.item
        if (flows.settings(flow.steps[earlier]).get("way") or way(item)) != "weekly" or pause_for(flow, earlier, item) != step.id:
            continue
        try:
            out += _join(item, record, by, note, [p for p in flows.gives(flow.steps[earlier])])
        except OSError as err:
            out.append(f"{NAMES[item]} could not be put in the collection ({err}): uv run kit design keep {record['id']}")
    return out


def _join(item: str, record: dict, by: str, note: str, gives: list[str]) -> list[str]:
    """Put in what the person said yes to, and never another: of a card, the one whose picture the
    sermon has, by whichever option it is; and a picture that is none of them, alone."""
    from .. import records

    said = {"by": by, "on": date.today().isoformat(), "said": note, "sermon": of_sermon(record), "kind": "approved"}
    more = []
    if item == "card":
        picture = _card_in_the_data(record)
        if picture is None or not opens(picture):
            return []  # an address, or nothing: there is no card here to keep
        if option := chosen_option(record, picture):
            said["option"] = option
            target = add(item, record["id"], waiting(record, item, option), **said)
        else:
            target = alone(item, record["id"], picture, **said)
            more = ["it is a picture alone, to learn from: " + ("it is none of the cards that were made for this week" if waiting(record, item).is_dir() else
                    f"what drew it is not on this machine. On the one where it was made: uv run kit design keep {record['id']} --by WHO")]
    else:
        made = waiting(record, item)
        if not (made / "about.json").is_file() or any(records.source_of(record, piece).get("by") == "person" for piece in gives):
            return []  # somebody put their own in its place
        target = add(item, record["id"], made, **said)
    aside, target = _made_before(item, record, target, said.get("option", 0))
    return [f"{NAMES[item]} has joined the church's collection: {_rel(target)}", *more,
            *(f"it takes the place of the one this week had before, which is kept in {_rel(p)}" for p in aside)]


def _mark_of(record: dict, option: int) -> Path:
    return waiting(record, "card", option).with_suffix(".sha")


def mark(record: dict, option: int, page) -> None:
    """Keep what a card's own file comes to when it is made the sermon's: by that it is known surely."""
    from .. import records

    _mark_of(record, option).write_text(hashlib.sha256(records.as_stored(page)).hexdigest(), encoding="utf-8")


def chosen_option(record: dict, picture: Path) -> int:
    """Which of the week's cards a picture is: 0 when it is none of them. An option's own file is known
    by its mark. What a person sends back may have been made smaller or saved again on the way, so it
    is compared as it looks; one that was changed, if only in a letter, or that may be either of
    two, is none."""
    import numpy as np
    from PIL import Image, ImageFilter

    own = hashlib.sha256(picture.read_bytes()).hexdigest()
    for path in sorted(waiting(record, "card").parent.glob("*.sha")):
        if path.read_text(encoding="utf-8") == own:
            return int(path.stem)

    def seen(path: Path):
        with Image.open(path) as held:
            small = held.convert("RGB").resize((960, 540))
        return tuple(np.asarray(p, dtype=np.int16) for p in (small, small.filter(ImageFilter.BoxBlur(3))))

    alike = []
    here, soft = seen(picture)
    for folder in sorted(waiting(record, "card").parent.glob("*")):
        shown = folder / "card.jpg"
        if not folder.name.isdigit() or not (folder / "about.json").is_file() or not opens(shown):
            continue
        there, softly = seen(shown)
        apart = np.abs(here - there).max(axis=2)
        # Saved again or made smaller, a card differs by a grain that is gone when both are blurred; a letter that was changed is not.
        if float((apart > 40).mean()) < 0.0006 and float(apart.mean()) < 4 and np.abs(soft - softly).max() < 22:
            alike.append((float(apart.mean()), int(folder.name)))
    alike.sort()
    return alike[0][1] if alike and (len(alike) == 1 or alike[1][0] > 2 * alike[0][0]) else 0


def _made_before(item: str, record: dict, now: Path, option: int = 0) -> tuple[list[Path], Path]:
    """The card a sermon had in the collection before, when another has its yes: set aside in
    design/dropped/, and nothing of it lost. Another that was kept beside it because somebody liked it
    stays. Returns what was set aside, and where the one with the yes is now."""
    from . import commands

    out = []
    for held in members(item):
        if (held.get("sermon") or {}).get("id") == record["id"] and held["folder"] != now and (held.get("kind") in ("approved", "example") or option and held.get("option") == option):
            out.append(commands._set_aside(held["folder"]))
    if out and now.name != record["id"] and not (HELD / item / record["id"]).exists():
        now = now.rename(HELD / item / record["id"])  # it has the sermon's name, now that it is free
    return out, now


def _card_in_the_data(record: dict) -> Path | None:
    file = (record.get("picture") or {}).get("file")
    return DATA / file if file and (DATA / file).is_file() else None


def alone(item: str, name: str, picture: Path, **said) -> Path:
    """Put a picture in with nothing that draws it: to learn from, and not to begin from."""
    import tempfile

    with tempfile.TemporaryDirectory() as folder:
        shutil.copy(picture, Path(folder) / f"{item}{picture.suffix.lower()}")
        _write(Path(folder), said)
        return add(item, name, Path(folder))


# What a church had before 0.8.3 -----------------------------------------------------------------------


def left_over() -> list[tuple[str, str, Path]]:
    """What a church has from before there was a collection, and is not in it: the cards it chose, and
    the design that weeks were begun from, of each item that is made new each week and that no step of
    a flow has code fill. (What, item, where.)"""
    from . import by_template

    out = [("picture", "card", p) for p in sorted(OLD.glob("*")) if p.suffix.lower() in PICTURES] if OLD.is_dir() else []
    for item in ("card", "slides"):
        own = FOLDER / "templates" / f"{item}.typ"
        if own.is_file() and way(item) == "weekly" and not by_template(item) and (not is_plain(item, own) or (FOLDER / "approved" / f"{item}.json").is_file()):
            out.append(("design", item, own))
    return out


def take_in(dry_run: bool = False, say=print) -> bool:
    """Make them the first members. Each file is moved as it is, and an approval goes with the design
    it was given to, as history: nothing reads it. Returns whether there was anything."""
    from .. import records

    found = left_over()
    for what, item, path in found:
        if what == "picture":
            name = path.stem.removeprefix("example-")
            say(f"{_rel(path)} joins the church's collection: design/collection/card/{name}/")
            if dry_run:
                continue
            try:
                sermon = of_sermon(records.read(name))
            except (SystemExit, Exception):
                sermon = {}
            alone(item, name, path, sermon=sermon, kind="example")
            path.unlink()  # it is in the collection, byte for byte
        else:
            name = f"first-{item}"
            say(f"{_rel(path)}, which weeks were begun from, joins the church's collection: design/collection/{item}/{name}/. No one design is the one that weeks begin from any more")
            if dry_run:
                continue
            import tempfile

            with tempfile.TemporaryDirectory() as folder:
                for file, content in parts(path, item).items():
                    (Path(folder) / file).write_bytes(content)
                lock = FOLDER / "approved" / f"{item}.json"
                yes = {}
                if lock.is_file():
                    shutil.copy(lock, Path(folder) / "approved.json")
                    try:
                        yes = {k: v for k, v in json.loads(lock.read_text(encoding="utf-8")).items() if k in ("by", "on", "note")}
                    except ValueError:
                        pass
                _write(Path(folder), {"by": yes.get("by"), "on": yes.get("on"), "said": yes.get("note"), "kind": "design"})
                add(item, name, Path(folder))
            path.unlink()
            lock.unlink(missing_ok=True)
    if found and not dry_run:
        for folder in (OLD, FOLDER / "approved"):
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
    return bool(found)


# Looking at it ----------------------------------------------------------------------------------------


def layout(drawn: engine.Drawn) -> dict:
    """Where a card's title stands, in shares of the card, and whether its ground is dark."""
    from . import checks

    title = checks.words_of((drawn.data.get("sermon") or {}).get("title", ""))
    words = [w for w in checks.read(drawn.pdf).words if not w.shadow]
    big = max((w.size for w in words), default=0)
    at = [w for w in words if w.text in title and w.size > 0.9 * big] or words
    if not at:
        return {}
    wide, high = 1920, 1080
    box = [min(w.box[0] for w in at) / wide, min(w.box[1] for w in at) / high, max(w.box[2] for w in at) / wide, max(w.box[3] for w in at) / high]
    ground = drawn.grounds[0].convert("L").crop(tuple(round(v * s) for v, s in zip(box, (drawn.grounds[0].width, drawn.grounds[0].height) * 2)))
    return {"title": [round(v, 3) for v in box], "dark": bool(sum(ground.resize((8, 8)).getdata()) / 64 < 128)}


def _other_arrangement(one: dict, two: dict, item: str) -> bool:
    """Whether two members are clearly different in their ground or in where the title stands. Where
    that was not kept (a picture alone), by the two pictures, small and without colour."""
    a, b = one.get("layout") or {}, two.get("layout") or {}
    if a.get("title") and b.get("title"):
        p, q = a["title"], b["title"]
        side = min(abs(p[0] - q[0]), abs(p[2] - q[2]), abs(p[0] + p[2] - q[0] - q[2]) / 2)
        return a.get("dark") != b.get("dark") or side > 0.1 or abs(p[1] + p[3] - q[1] - q[3]) / 2 > 0.18
    small = [_tiny(m, item) for m in (one, two)]
    return None in small or sum(abs(x - y) for x, y in zip(*small)) / len(small[0]) > 28


def _tiny(held: dict, item: str) -> list | None:
    from PIL import Image

    path = picture_of(held, item)
    if path is None:
        return None
    with Image.open(path) as picture:
        return list(picture.convert("L").resize((16, 9)).getdata())


def chosen_for_a_sheet(item: str, held: list[dict] | None = None) -> list[dict]:
    """The newest few, and one of each clearly different arrangement among the rest: so a
    collection of sixty is still seen at a glance."""
    held = members(item) if held is None else held
    out = held[:NEWEST]
    for other in held[NEWEST:]:
        if len(out) >= MOST:
            break
        if all(_other_arrangement(other, there, item) for there in out):
            out.append(other)
    return out


def draw_missing(item: str) -> list[str]:
    """Draw each member that has a source and no picture (one taken in on a machine that cannot
    draw). Returns what could not be."""
    from . import can_draw

    out = []
    for held in members(item):
        if picture_of(held, item) is None and (source := source_of(held, item)) and can_draw():
            try:
                drawn = engine.draw(item, a_week(item, art_in(held)), template=source)
            except Busy:
                raise
            except Stop as stop:
                out.append(f"{held['name']} cannot be drawn: {stop}")
                continue
            shown = drawn.pages[0] if item == "card" else engine.sheet(drawn.pages[:12], 4, 420)
            shown.convert("RGB").save(held["folder"] / f"{item}.jpg", quality=88, optimize=True)
            if item == "card" and not held.get("layout"):
                _write(held["folder"], {**held, "layout": layout(drawn)})
    return out


def a_week(item: str, art: Path | None = None) -> dict:
    """A week to draw a design over that was made for none: the church's own newest, or a made-up one."""
    week = next(iter(engine.past(item, 1).values()), None) or engine.samples(item)["plain"]
    return {**week, "art": str(art) if art else None} if item == "card" else dict(week)


def sheet(target: Path, item: str) -> tuple[Path | None, list[dict]]:
    """The collection as one picture, and who is on it."""
    from PIL import Image

    found = [(m, p) for m in chosen_for_a_sheet(item) if (p := picture_of(m, item))]
    if not found:
        return None, []
    return _rows(target, [(m["name"], Image.open(p).convert("RGB")) for m, p in found], 3, 600), [m for m, _ in found]


# The last few -----------------------------------------------------------------------------------------


def last(record: dict | None, most: int = FEW) -> list[tuple[str, Path]]:
    """The cards of the church's last few sermons before this one that a person said yes to,
    newest first: (the sermon's id, its picture). Those from before there was a collection are
    found in the sermons' records, which have kept every card."""
    from .. import records

    record = record or {}
    out = []
    for other in sorted(records.every(include_hidden=False), key=records.sort_key, reverse=True):
        file = (other.get("picture") or {}).get("file")
        if not file or other["id"] == record.get("id") or record.get("date") and str(other.get("date") or "") > record["date"]:
            continue
        if (DATA / file).is_file() and _approved(other) and opens(DATA / file):
            out.append((other["id"], DATA / file))
        if len(out) >= most:
            break
    return out


def _approved(record: dict) -> bool:
    """Whether a person said yes to the picture a sermon has now: at a pause after the step that
    made it. One that nobody was asked about counts when the church shows it on its website."""
    from .. import flows, history, progress, records

    if history.given_by(record, "picture") == "person":
        return True
    made = _time(history.source(record, "picture").get("at"))
    asked = yes = False
    for name in progress.flows(record):
        flow, held = flows.every().get(name), progress.steps(record, name)
        for step in flow.steps.values() if flow else ():
            if step.is_pause and step.id in _card_pauses(flow):
                asked = True
                yes = yes or _after(held.get(step.id, {}).get("done"), made)
    for line in history.lines(record, "finished"):
        flow = flows.every().get(line.get("flow"))
        about = _card_pauses(flow) if flow else set()
        given = line.get("approved") or ()
        for one in [g for g in given if g.get("step") in about] or given:  # a flow that was changed since names other pauses
            asked = True
            yes = yes or _after(one.get("at"), made)
    return yes or not asked and records.is_public(record)


def _card_pauses(flow) -> set[str]:
    from .. import flows

    return {pause_for(flow, s.id, "card") for s in flow.steps.values() if "picture" in flows.gives(s)} - {""}


def _time(said) -> datetime | None:
    try:
        return datetime.fromisoformat(str(said))
    except ValueError:
        return None


def _after(said, made: datetime | None) -> bool:
    when = _time(said)
    try:
        return bool(said) and (made is None or when is None or when >= made)
    except TypeError:  # one of them says no time zone
        return True


def begun_from(began: dict, before: list[tuple[str, Path]]) -> list[tuple[str, Path, list[str]]]:
    """The cards of the collection that this week's were begun from: (its name, its picture, which
    options). `before` is the last few, on which one of them may be: it is then marked there."""
    out: dict = {}
    for option, name in sorted(began.items()):
        if (held := member("card", str(name))) and (path := picture_of(held, "card")):
            out.setdefault(held["name"], (held["name"], path, []))[2].append(str(option))
    return list(out.values())


def beside_what(before: list, begun: list) -> str:
    """What a card is shown beside, in words."""
    more = [name for name, _, _ in begun if name not in {n for n, _ in before}]
    return " and ".join([*(["the last one that was approved" if len(before) == 1 else f"the last {len(before)} that were approved"] if before else []), *([f"what it was begun from ({', '.join(more)})"] if more else [])])


def beside(target: Path, cards: list[tuple[str, object]], before: list[tuple[str, Path]], begun: list[tuple[str, Path, list[str]]] = ()) -> Path | None:
    """One picture to look over: this week's card or cards first, then what they were begun from, and the
    last few."""
    from PIL import Image

    if not before and not begun:
        return None
    mark = {name: "BEGUN FROM" + (f" (option{'s' if len(which) > 1 else ''} {' and '.join(which)})" if len(cards) > 1 else "") + f": {name}" for name, _, which in begun}
    before = [*((mark[name], path) for name, path, _ in begun if name not in {n for n, _ in before}), *((mark.get(name, name), path) for name, path in before)]
    first = [(f"THIS WEEK{f': {name}' if len(cards) > 1 else ''}", page) for name, page in cards]
    first += [None] * (len(first) % 2)
    return _rows(target, [*first, *((name, Image.open(path).convert("RGB")) for name, path in before)], 2, 760)


def _rows(target: Path, cards: list, across: int, wide: int) -> Path:
    from PIL import Image, ImageDraw, ImageFont

    gap, head = 20, 44
    letters = ImageFont.load_default(size=24)
    rows = [cards[n:n + across] for n in range(0, len(cards), across)]
    rows = [[c and (c[0], c[1].resize((wide, round(c[1].height * wide / c[1].width)))) for c in row] for row in rows]
    high = [max(c[1].height for c in row if c) + head + gap for row in rows]
    out = Image.new("RGB", (across * (wide + gap) + gap, gap + sum(high)), "#5f6368")
    pen, y = ImageDraw.Draw(out), gap
    for row, tall in zip(rows, high):
        for n, held in enumerate(row):
            if held:
                pen.text((gap + n * (wide + gap), y + 6), held[0][:wide // 13], fill="white", font=letters)
                out.paste(held[1], (gap + n * (wide + gap), y + head))
        y += tall
    target.parent.mkdir(parents=True, exist_ok=True)
    out.save(target)
    return target


# One card twice ---------------------------------------------------------------------------------------


def same(one: engine.Drawn, two: engine.Drawn) -> bool:
    """Whether two drawings of one week are the same picture, ground and arrangement: every word
    where it was, and next to nothing changed behind them. Only what is surely so counts."""
    import numpy as np

    from . import checks

    if len(one.grounds) != len(two.grounds) or any(a.size != b.size for a, b in zip(one.grounds, two.grounds)):
        return False
    a, b = ([w for w in checks.read(d.pdf).words if not w.shadow] for d in (one, two))
    if [w.text for w in a] != [w.text for w in b]:
        return False
    if any(w.page != v.page or max(abs(p - q) for p, q in zip(w.box, v.box)) > 40 for w, v in zip(a, b)):
        return False
    return all(float((np.abs(np.asarray(p, dtype=np.int16) - np.asarray(q, dtype=np.int16)).max(axis=2) > 24).mean()) < 0.001 for p, q in zip(one.grounds, two.grounds))


def again(item: str, week: dict, template: Path, drawn: engine.Drawn, but: str = "", begun: str = "") -> str:
    """What to say of a week's design that is a member of the collection over again, but for its
    words; "" when it is none. The one it was begun from and the newest are drawn over this week
    to see; of the rest, one that is written the same is known by that. `but` is the week's own
    sermon, which may be a member already."""
    if item == "bulletin":
        return ""
    held = [m for m in members(item) if source_of(m, item) and (m.get("sermon") or {}).get("id") != but]
    near = sorted(held, key=lambda m: m["name"] != begun)[:NEWEST + 1]
    for one in held:
        source = source_of(one, item)
        alike = _code(source) == _code(template)
        if not alike and one in near:
            try:
                alike = same(drawn, engine.draw(item, week, template=source))
            except Busy:
                raise
            except Stop:
                continue
        if alike:
            theirs = art_in(one)
            other = bool(week.get("art")) and not (theirs and sum(abs(x - y) for x, y in zip(_tell(theirs), _tell(Path(week["art"])))) < 144 * 4)
            return (f"this is {one['name']} of the collection over again, with this week's words{' and another picture' if other else ''}: "
                    f"the same {'ground and arrangement' if other or not week.get('art') else 'picture, ground and arrangement'}")
    return ""


def _tell(path: Path) -> list:
    """A picture by which the same one is known again, whatever its size and format."""
    from PIL import Image

    with Image.open(path) as picture:
        return list(picture.convert("L").resize((12, 12)).getdata())


def _code(path: Path) -> str:
    """A template without its remarks and the spaces round its lines."""
    lines = (re.sub(r"(?<!:)//.*$", "", line).strip() for line in path.read_text(encoding="utf-8", errors="replace").splitlines())
    return "\n".join(line for line in lines if line)


def of_which(notes: list[list[str]]) -> list[str]:
    """The notes on the cards of a week, each with the option it is about; one that is true of all of them, once."""
    if len(notes) < 2:
        return list(dict.fromkeys(line for held in notes for line in held))
    every = [line for line in dict.fromkeys(notes[0]) if all(line in held for held in notes)]
    return [*(f"every option: {line}" for line in every), *(f"option {n}: {line}" for n, held in enumerate(notes, 1) for line in dict.fromkeys(held) if line not in every)]


def twice(cards: list[engine.Drawn]) -> list[str]:
    """Of cards made to choose from: each two that are one card."""
    return [f"options {a + 1} and {b + 1} are the same picture in the same arrangement"
            for a in range(len(cards)) for b in range(a + 1, len(cards)) if same(cards[a], cards[b])]
