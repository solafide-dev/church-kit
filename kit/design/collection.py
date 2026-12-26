"""What an item that is made new each week is made from: the church's look in words
(design/language.md), and its collection, design/collection/ITEM/. There is no one design that
every week begins from, and nothing here is locked. Each card that a person said yes to joins the
collection by itself, with the source it was drawn from; so does a sketch the church liked. The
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

import json
import re
import shutil
from datetime import date, datetime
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
    for path in (HELD / item).glob("*/about.json"):
        try:
            said = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue  # `problems` says so
        out.append({**(said if isinstance(said, dict) else {}), "name": path.parent.name, "folder": path.parent})
    day = lambda m: str((m.get("sermon") or {}).get("date") or "")
    return sorted(out, key=lambda m: (str(m.get("on") or day(m)), day(m), m["name"]), reverse=True)  # by the day of the yes, and of one day by the sermon's


def problems() -> list[str]:
    """Folders of the collection that cannot be read as members."""
    out = []
    for folder in sorted(p for item in DRAWN for p in (HELD / item).glob("*") if p.is_dir()):
        try:
            assert isinstance(json.loads((folder / "about.json").read_text(encoding="utf-8")), dict)
        except (OSError, ValueError, AssertionError):
            out.append(f"{_rel(folder)}/about.json is not there, or cannot be read, so this member of the collection is passed over")
    return out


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


def at_the_yes(flow, step, record: dict, by: str, note: str = "") -> list[str]:
    """A person said yes at a pause: what was made new for the week in the steps before it joins the
    collection. Returns what to say of it. Whatever goes wrong here, the yes stands."""
    from .. import flows, progress

    out, held = [], progress.steps(record, flow.name)
    for earlier in flows.ancestors(flow, step.id):
        tool = flows.tool_of(flow.steps[earlier])
        if tool is None or tool.item not in DRAWN or "done" not in held.get(earlier, {}):
            continue
        item = tool.item
        if (flows.settings(flow.steps[earlier]).get("way") or way(item)) != "weekly":
            continue
        made = waiting(record, item)
        try:
            if (made / "about.json").is_file():
                target = add(item, record["id"], made, by=by, on=date.today().isoformat(), said=note, sermon=of_sermon(record))
                shutil.rmtree(made)  # it has joined: a second pause does not add it again
            elif item == "card" and (kept := _card_in_the_data(record)) and not any((m.get("sermon") or {}).get("id") == record["id"] for m in members(item)):
                target = alone(item, record["id"], kept, by=by, on=date.today().isoformat(), said=note, sermon=of_sermon(record))
                out.append(f"what drew it is not on this machine. On the one where it was made: uv run kit design keep {record['id']}")
            else:
                continue
        except OSError as err:
            out.append(f"{NAMES[item]} could not be put in the collection ({err}): uv run kit design keep {record['id']}")
            continue
        out.insert(0, f"{NAMES[item]} has joined the church's collection: {_rel(target)}")
    return out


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
            alone(item, name, path, sermon=sermon, note="a card the church chose, from before there was a collection")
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
                _write(Path(folder), {"by": yes.get("by"), "on": yes.get("on"), "said": yes.get("note"), "note": "the design that weeks were begun from until 0.8.3"})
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
        if (DATA / file).is_file() and _approved(other):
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
            if step.is_pause and any("picture" in flows.gives(flow.steps[s]) for s in flows.ancestors(flow, step.id)):
                asked = True
                yes = yes or _after(held.get(step.id, {}).get("done"), made)
    for line in history.lines(record, "finished"):
        for one in line.get("approved") or ():
            asked = True
            yes = yes or _after(one.get("at"), made)
    return yes or not asked and records.is_public(record)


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


def beside(target: Path, cards: list[tuple[str, object]], before: list[tuple[str, Path]]) -> Path | None:
    """One picture to look over: this week's card or cards first, and under them the last few."""
    from PIL import Image

    if not before:
        return None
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
                pen.text((gap + n * (wide + gap), y + 6), held[0][:44], fill="white", font=letters)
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
                    f"the same {'ground and arrangement' if other or not week.get('art') else 'picture, ground and arrangement'}. It can be read, so nothing refuses it")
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


def twice(cards: list[engine.Drawn]) -> list[str]:
    """Of cards made to choose from: each two that are one card."""
    return [f"options {a + 1} and {b + 1} are the same picture in the same arrangement: that is one card twice, and no choice"
            for a in range(len(cards)) for b in range(a + 1, len(cards)) if same(cards[a], cards[b])]
