"""`churchkit design ...`: what an agent that designs for a church does, as commands: begin
from a starting point, make a sketch and keep one the church likes in its collection, bring a font or a picture in, draw the design over many weeks and
hear what is wrong, record the church's yes and what it says, and choose who makes each
item each week."""

from __future__ import annotations

import json
import re
import shutil
from datetime import date
from pathlib import Path

from .. import ROOT, aside
from . import DRAWN, FOLDER, ITEMS, NAMES, WAYS, Busy, Stop, by_template, can_draw, exists, in_words, look, make_first, source_of as drawn_by, way
from . import collection, engine, lock

SHOWN = ROOT / "work" / "design"

LANGUAGE = """# How this church looks

This is where the church's agent keeps what it and the church have agreed about how things
look, in whatever form serves them. It goes into every job that makes something in the
church's look, and no program reads it. `churchkit design remark` adds what a person says.
"""


# Starting points --------------------------------------------------------------------------------------


def starts() -> dict[str, dict]:
    """The looks a church can begin from, each whole: a card, slides and a bulletin."""
    import tomllib

    out = {}
    for path in sorted(engine.STARTS.glob("*/start.toml")):
        out[path.parent.name] = {**tomllib.loads(path.read_text(encoding="utf-8")), "folder": path.parent}
    return dict(sorted(out.items(), key=lambda pair: pair[1].get("order", 99)))


def _parts(folder: Path) -> dict[str, list[Path]]:
    """What a starting point has for each item."""
    return {"card": [folder / "templates" / "card.typ"], "slides": [folder / "templates" / "slides.typ"], "clip": [folder / "templates" / "clip.py"],
            "bulletin": [folder / "bulletin.toml", *sorted(p for p in (folder / "bulletin").rglob("*") if p.is_file())]}


def _set_aside(path: Path) -> Path:
    """Nothing of a church's is deleted: what is replaced is kept in design/dropped/."""
    kept = FOLDER / "dropped" / date.today().isoformat()
    target = kept / path.relative_to(FOLDER)
    n = 1
    while target.exists():
        n += 1
        target = kept / path.relative_to(FOLDER).with_name(f"{path.stem}-{n}{path.suffix}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(path), str(target))
    return target


def cmd_starts(args) -> int:
    print("The looks a church can begin from. Each has a card, slides and a bulletin, and is the church's own once it is taken:\n")
    for name, held in starts().items():
        print(f"  {name}: {held.get('title', name)}. {held.get('about', '')}")
    print("\nSee one before choosing: churchkit design show card --from NAME (and slides, and bulletin)\nBegin from one:          churchkit design start --from NAME")
    return 0


def cmd_start(args) -> int:
    """Make the design folder, or bring one item's design in again from a starting point."""
    found = starts()
    items = args.items or list(DRAWN)
    if wrong := [i for i in items if i not in DRAWN]:
        raise Stop(f"{', '.join(wrong)}: there is nothing to design of that. The items: {', '.join(DRAWN)}.")
    if args.start not in found:
        if len(items) == 1 and (held := collection.member(items[0], args.start)):
            return _start_from_member(items[0], held, args.again)
        raise Stop(f"There is no starting point {args.start!r}. They are: {', '.join(found)}. `churchkit design starts` says what each is.")
    start = found[args.start]
    new = [i for i in items if not by_template(i)] if exists() or args.items else [i for i in items if (look(said=_toml(start["folder"] / "design.toml"))[i]["way"]) != "template"]
    items = [i for i in items if i not in new]  # what is made new each week has no design to put here: it has a collection
    put, kept = [], []
    for item in items:
        mine = [FOLDER / p.relative_to(start["folder"]) for p in _parts(start["folder"])[item]]
        have = [p for p in _parts(FOLDER)[item] if p.exists()]
        if have and not args.again:
            kept.append(item)
            continue
        for old in have:
            _set_aside(old)
        for source, target in zip(_parts(start["folder"])[item], mine):
            if source.is_file():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(source, target)
        put.append(item)
        if lock.path(item).exists():
            _set_aside(lock.path(item))
    for beside in sorted((start["folder"] / "templates").glob("*.typ")):
        if beside.stem not in DRAWN and not (FOLDER / "templates" / beside.name).exists() and {"card", "slides"} & set(put):
            shutil.copy(beside, FOLDER / "templates" / beside.name)
    for font in sorted((start["folder"] / "fonts").glob("*")) if put else []:
        (FOLDER / "fonts").mkdir(parents=True, exist_ok=True)
        if not (FOLDER / "fonts" / font.name).exists():
            shutil.copy(font, FOLDER / "fonts" / font.name)
    if not (FOLDER / "design.toml").exists():
        FOLDER.mkdir(parents=True, exist_ok=True)
        shutil.copy(start["folder"] / "design.toml", FOLDER / "design.toml")
        put.append("design.toml, with the starting point's colours and fonts: make them the church's")
    said = []
    seed = start["folder"] / "make-bulletin.toml"
    if "bulletin" in put and seed.is_file():
        from .. import RESOURCES, tools

        config = tools.config_path("make-bulletin")
        if not config.exists():
            config.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(seed, config)
            for extra in sorted((start["folder"] / "resources").glob("*")):
                (RESOURCES / "make-bulletin").mkdir(parents=True, exist_ok=True)
                if not (RESOURCES / "make-bulletin" / extra.name).exists():
                    shutil.copy(extra, RESOURCES / "make-bulletin" / extra.name)
            put.append("config/make-bulletin.toml: how this bulletin is folded and what is on it")
        else:
            said.append(f"This starting point's bulletin is folded and laid out its own way, and the church has config/make-bulletin.toml already, which was left as it is. "
                        f"What the starting point would have there is in {seed}: take from it what the church wants (`layout`, and its [[blocks]]).")
    if not (FOLDER / "language.md").exists():
        (FOLDER / "language.md").write_text(LANGUAGE, encoding="utf-8", newline="\n")
    for name in ("art", "fonts", "examples"):
        (FOLDER / name).mkdir(parents=True, exist_ok=True)
    if put:
        print(f"From the starting point \u201c{start.get('title', args.start)}\u201d, now in design/: {'; '.join(put)}.")
    if kept:
        print(f"Left as it is, since the church has one already: {', '.join(kept)}. To begin one again from a starting point (the one there is kept in design/dropped/): "
              f"churchkit design start --from {args.start} {kept[0]} --again")
    for line in said:
        print(line)
    for item in new:
        print(f"{NAMES[item].capitalize()} {'are' if item == 'slides' else 'is'} made new each week, and so {'have' if item == 'slides' else 'has'} no one design: "
              + (f"begin a sketch from this starting point, churchkit design sketch NAME --from {args.start}, and keep the ones the church likes." if item == "card" else f"a week may begin from this starting point, churchkit design week {item} SERVICE --from {args.start}."))
    print("\nIt is the church's now: change anything in design/. docs/design-language.md is the guide." + (f"\nNext: churchkit design show {items[0]}" if items else ""))
    return 0


def _toml(path: Path) -> dict:
    import tomllib

    return tomllib.loads(path.read_text(encoding="utf-8"))


def _start_from_member(item: str, held: dict, again: bool) -> int:
    """A design of the collection becomes the one that code fills: it wants a yes as that."""
    if not by_template(item):
        raise Stop(f"{NAMES[item].capitalize()} is made new each week. To begin a week from {held['name']}: churchkit design week {item} WEEK --from {held['name']}. "
                   f"To have code fill one design every week: churchkit design way {item} template, and then this command again.")
    source = collection.source_of(held, item)
    if source is None:
        raise Stop(f"{held['name']} is a picture alone: there is nothing that draws it.")
    have = [p for p in _parts(FOLDER)[item] if p.exists()]
    if have and not again:
        raise Stop(f"The church has a design of {NAMES[item]} already. To put this in its place (the one there is kept in design/dropped/), add --again.")
    for old in have + ([lock.path(item)] if lock.path(item).exists() else []):
        _set_aside(old)
    for name, content in collection.parts(source, item).items():
        target = FOLDER / name if item == "bulletin" else FOLDER / "templates" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    print(f"{held['name']} of the collection is now the church's design of {NAMES[item]}, to be filled by code. It wants a yes as that: churchkit design show {item}, "
          f"and when a person has said yes, churchkit design approve {item} --by \"WHO\".")
    return 0


# Fonts and pictures -----------------------------------------------------------------------------------


def _trim(path: Path, given: str) -> None:
    """Cut a share off a picture's sides: a frame, a border, a scanner's edge."""
    from PIL import Image

    try:
        parts = [float(p) for p in given.split(",")]
        left, top, right, bottom = parts * 4 if len(parts) == 1 else parts
        assert all(0 <= p < 45 for p in (left, top, right, bottom))
    except (ValueError, AssertionError):
        raise Stop("--trim is how much to cut off, in hundredths of the picture: one number for every side (--trim 5), or left,top,right,bottom (--trim 4,6,4,10).") from None
    with Image.open(path) as picture:
        wide, high = picture.size
        cut = picture.crop((round(wide * left / 100), round(high * top / 100), round(wide * (1 - right / 100)), round(high * (1 - bottom / 100))))
        cut.load()
    cut.save(path, quality=92) if path.suffix.lower() in (".jpg", ".jpeg") else cut.save(path)
    print(f"Cut to {cut.width} by {cut.height}.")


def cmd_take(args) -> int:
    """Bring a font or a picture into the design folder: from a file, or from an address."""
    import urllib.request

    source = args.source
    name = args.name or source.rstrip("/").split("/")[-1].split("?")[0]
    kind = "fonts" if name.lower().endswith((".ttf", ".otf")) or "licen" in name.lower() or name.upper().startswith("OFL") else "art"
    if Path(name).name != name or not name or name.startswith("."):
        raise Stop("Give the file a plain name with --as.")
    target = FOLDER / kind / name
    if kind == "art" and not args.origin:  # said before anything is brought in
        _source(f"design/art/{name}", None, None)
    if source.startswith(("http://", "https://")):
        if not source.startswith("https://"):
            raise Stop("Only an https address is fetched.")
        try:
            data = urllib.request.urlopen(urllib.request.Request(source, headers={"User-Agent": "church-kit"}), timeout=60).read()
        except Exception as err:
            raise Stop(f"That address could not be fetched: {err}") from None
    else:
        path = Path(source).expanduser()
        if not path.is_file():
            raise Stop(f"There is no file {path}.")
        data = path.read_bytes()
    target.parent.mkdir(parents=True, exist_ok=True)
    coming = target.with_name(f".coming-{name}")  # beside it, until it is whole: what is there stays if this one cannot be used
    before = ""
    try:
        coming.write_bytes(data)
        if kind == "art" and args.trim:
            _trim(coming, args.trim)
        if target.is_file() and target.read_bytes() != coming.read_bytes():
            before = f"\nThe one of that name that was there is kept in {_set_aside(target).relative_to(ROOT).as_posix()}, which nothing reads."
        coming.replace(target)
    finally:
        coming.unlink(missing_ok=True)
    if kind == "art":
        _source(f"design/art/{name}", args.origin, args.licence, where=source if source.startswith("https://") else "")
    said = ""
    if name.lower().endswith((".ttf", ".otf")):
        said = " `churchkit design fonts` says what it is called in a template."
        family = re.split(r"[-_.\[]", name)[0]
        if there := _licence_of(family):
            said += f" Its licence is there already: design/fonts/{there}."
        else:
            said += (f"\nKeep its licence beside it, once for the family: churchkit design take FILE-OR-ADDRESS --as OFL-{family}.txt. "
                "For a font from Google it is at https://raw.githubusercontent.com/google/fonts/main/ofl/NAME/OFL.txt, with the font's name in small letters and without spaces.")
    print(f"Put in design/{kind}/{name}.{said}{before}")
    return 0


def _licence_of(family: str) -> str:
    """The licence in design/fonts/ that is kept for a font's family, by its name; "" for none."""
    wanted = re.sub(r"[^a-z0-9]", "", family.casefold())
    for path in sorted((FOLDER / "fonts").glob("*")):
        if (path.name.upper().startswith("OFL") or "licen" in path.name.lower()) and wanted and wanted in re.sub(r"[^a-z0-9]", "", path.stem.casefold()):
            return path.name
    return ""


def _source(what: str, origin: str | None, licence: str | None, where: str = "") -> None:
    """Write down where a picture is from and what allows the church to use it."""
    if not origin:
        raise Stop("Say where the picture is from with --from: who made or took it, or where it was found. And for one that was found, what allows the church to use it: --licence \"CC0\".\n"
                   "A picture nobody can say that of is not the church's to print.")
    path = FOLDER / "pictures.md"
    head = "# The church's pictures\n\nWhere each picture is from, and what allows the church to use it. `churchkit design take` and `churchkit design picture` write here.\n"
    text = path.read_text(encoding="utf-8") if path.exists() else head
    line = f"- {date.today().isoformat()}: `{what}`. From: {origin}{f' ({where})' if where and where not in origin else ''}. Licence: {licence or 'the church own it, or made it'}."
    FOLDER.mkdir(parents=True, exist_ok=True)
    text = "".join(old for old in text.splitlines(keepends=True) if not (old.startswith("- ") and f"`{what}`" in old))  # brought in again: one line for one picture
    path.write_text(text.rstrip("\n") + "\n" + line + "\n", encoding="utf-8", newline="\n")


def cmd_drop(args) -> int:
    """Take a file, or one of the collection, out of the design folder. It is kept in design/dropped/, not deleted."""
    one = (FOLDER / args.file.removeprefix("design/")).resolve()
    if one.is_dir() and one.parent.parent == collection.HELD.resolve():
        _set_aside(FOLDER / one.relative_to(FOLDER.resolve()))
        print(f"Taken out of the collection: {one.name}. It is kept in design/dropped/, which nothing reads. The sermon keeps its card.")
        return 0
    path = (FOLDER / args.file.removeprefix("design/")).resolve()
    if not path.is_file() or FOLDER.resolve() not in path.parents or path.relative_to(FOLDER.resolve()).parts[0] in ("approved", "dropped", "collection"):
        raise Stop("Name a file of the design folder with the folder it is in: churchkit design drop art/NAME.jpg, or fonts/NAME.ttf, or one of the collection: collection/card/NAME")
    _set_aside(path)
    listed, name = FOLDER / "pictures.md", path.relative_to(FOLDER.resolve()).as_posix()
    if listed.is_file() and f"`design/{name}`" in (text := listed.read_text(encoding="utf-8")):
        listed.write_text("".join(line for line in text.splitlines(keepends=True) if f"`design/{name}`" not in line), encoding="utf-8", newline="\n")
    print(f"Taken out: {args.file}. It is kept in design/dropped/, which nothing reads.")
    return 0


def cmd_fonts(args) -> int:
    from . import checks

    _, _, wrong = checks.church_fonts(engine.font_places())
    held = engine.families()
    own = {info.family for info in _own_fonts()}
    for family in sorted(held):
        print(f'"{family}": {", ".join(sorted(held[family]))}' + ("" if family in own else "   (the kit's)"))
    for line in wrong:
        print(f"FAULT: {line}")
    print("\nA design can draw in these and in no others. Bring another in: churchkit design take FILE-OR-ADDRESS (a .ttf or .otf, and its licence).\n"
          "Weights: 400 is regular, 700 is bold. Asking for a weight a font has no file for gives the nearest, or a faked bold.")
    return 0


def _own_fonts() -> list:
    import typst

    if not (FOLDER / "fonts").is_dir():
        return []
    return engine.steady(lambda: typst.Fonts(include_system_fonts=False, include_embedded_fonts=False, font_paths=[str(FOLDER / "fonts")]).fonts())


# Showing, and the yes ---------------------------------------------------------------------------------


def week_folder(record: dict, item: str) -> Path:
    """Where one week's own design of an item is, and its picture."""
    from .. import records

    return records.work_folder(record) / "design" / item


def weeks_own(record: dict, item: str, option: int = 1, shared: bool = True) -> Path | None:
    """The week's own template (for a bulletin, its design folder), when it has one. A clip that has
    none has its sermon's, where one was made for all of that sermon's clips (`shared`)."""
    folder = week_folder(record, item)
    if item != "card" and option > 1:
        return None  # there is one to choose from of anything but a card
    if item == "bulletin":
        return folder if (folder / "bulletin.toml").is_file() or (folder / "bulletin").is_dir() else None
    path = folder / _named(item, option)
    if path.is_file():
        return path
    if item == "clip" and shared and (sermon := _sermon_under(record)) is not None:
        return weeks_own(sermon, item, shared=False)
    return None


def _sermon_under(record: dict) -> dict | None:
    from .. import clips

    return clips.sermon_of(record) if clips.is_clip(record) else None


def _named(item: str, option: int = 1) -> str:
    """The name of a week's own file: card.typ, card-2.typ, clip.py."""
    name, _, kind = drawn_by(item).rpartition(".")
    return f"{name}.{kind}" if option == 1 else f"{name}-{option}.{kind}"


def art_of(record: dict, option: int = 1) -> Path | None:
    """The picture brought in for a sermon's card."""
    folder = week_folder(record, "card")
    stem = "art" if option == 1 else f"art-{option}"
    return next((p for p in sorted(folder.glob(f"{stem}.*")) if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")), None)


def arts_of(record: dict) -> list[Path]:
    """The pictures that were brought in for a clip."""
    from . import clips

    return clips.art_of(week_folder(record, "clip"))


def finished_of(record: dict, option: int = 1) -> Path | None:
    """The whole card of a week as a finished picture, words and all, where it was handed in as one."""
    stem = "finished" if option == 1 else f"finished-{option}"
    return next((p for p in sorted(week_folder(record, "card").glob(f"{stem}.*")) if p.suffix.lower() in collection.PICTURES), None)


UNREAD = "this card was handed in as a finished picture. The kit could not read the words in it, and so checked nothing: look at every word"


def as_finished(path: Path) -> lock.Made:
    """A finished picture as a card. Nothing of it is checked but that it is a picture of a card's size."""
    from PIL import Image

    card = look()["card"]
    with Image.open(path) as picture:
        page = picture.convert("RGB").resize((card["width"], card["height"]), Image.LANCZOS)
    return lock.Made(engine.Drawn("card", b"", [page], [page], {}, [], 1.0), "finished", notes=[UNREAD])


def _ref(item: str, given: str) -> str:
    """What a week is called where an item has another type than a sermon: `churchkit design show clip --week ID`."""
    return given if item == "card" or "/" in given else f"{'clip' if item == 'clip' else 'service'}/{given}"


def _save(shown: list[lock.Shown], out: Path, item: str, keep: bool = False) -> list[Path]:
    """Save the pictures of what was shown. `keep`: leave what other weeks drew there."""
    out.mkdir(parents=True, exist_ok=True)
    for old in ([] if keep else [*out.glob("*.png"), *out.glob("*.jpg")]):
        old.unlink()
    saved, small, names = [], [], []
    for s in shown:
        times = s.drawn.seen.times if s.drawn and s.drawn.seen else None
        for n, page in enumerate(s.drawn.pages if s.drawn else [], 1):
            path = out / (f"{s.name}.png" if len(s.drawn.pages) == 1 and not times else f"{s.name}-{times[n - 1]:05.2f}s.jpg" if times else f"{s.name}-{n:02d}.png")
            page.save(path, quality=93) if times else page.save(path)  # a moment with a grain in it is slow to save as a PNG
            saved.append(path)
            small.append(page)
            names.append(path.stem)
    if item == "card" and small:  # as a list of sermons shows it: can the title still be read?
        (out / "as-in-a-list").mkdir(exist_ok=True)
        for name, page in zip(names, small):
            page.resize((320, round(320 * page.height / page.width))).save(out / "as-in-a-list" / f"{name}.png")
    if item == "clip" and small:  # each clip a sheet of its own, in the order it is seen
        from . import clips

        for n, s in enumerate(s for s in shown if s.drawn and s.drawn.pages):
            sheet = out / f"{s.name}.png"
            clips.sheet(s.drawn).save(sheet, compress_level=1)
            saved.insert(n, sheet)
    elif len(small) > 1:
        wide = 420 if item != "bulletin" else 360
        for n in range(0, len(small), 24):
            sheet = out / ("all.png" if len(small) <= 24 else f"all-{n // 24 + 1}.png")
            engine.sheet(small[n:n + 24], 4, wide, names[n:n + 24]).save(sheet)
            saved.insert(n // 24, sheet)
    return saved


def _room(shown: list[lock.Shown], item: str) -> None:
    """Say of slides what no check judges: how full the fullest one is."""
    if item != "slides" or not (most := lock.fullest(shown)):
        return
    print(f"\nThe fullest slide has {most['rows']} rows of words (slide {most['slide']} of \u201c{most['sample']}\u201d" + (", a week of the church's own" if most["ours"] else "")
          + f"), each {most['size']} pixels tall: one {_nth(most['share'])} of the screen's height. No check judges that, since none knows the room: "
          "say it to the person who says yes, and ask how far away the back row is and how bright the room.")


def _nth(n: int) -> str:
    return {2: "half", 3: "third", 4: "quarter"}.get(n, f"{n}th" if not (n % 10 in (1, 2, 3) and n % 100 not in (11, 12, 13)) else f"{n}{ {1: 'st', 2: 'nd', 3: 'rd'}[n % 10] }")


def _said(shown: list[lock.Shown], item: str, between: list[str]) -> int:
    faults = 0
    for s in shown:
        made = f"{s.drawn.seen.end:.0f} seconds, {s.pages} of its moments drawn" if s.drawn and item == "clip" else f"{s.pages} {engine.THING[item]}{'s' if s.pages != 1 else ''}" if s.drawn else "not drawn"
        print(f"\n{s.name}: {made}" + ("" if s.week.get("made_up") else "   (the church's own week)"))
        for line in s.faults:
            print(f"  FAULT: {line}")
        for line in (line for said in s.tell.values() for line in said):
            print(f"  FOR WHOEVER SAYS YES: {line}")
        for line in dict.fromkeys(s.notes):
            print(f"  note: {line}")
        faults += len(s.faults)
    for line in between:
        print(f"\nFAULT: {line}")
    return faults + len(between)


def cmd_show(args, find) -> int:
    """Draw an item over the samples and the church's own weeks, or one week of the church's
    as it would go out, and say everything a program can find wrong."""
    item = args.item
    if item not in DRAWN:
        raise Stop(f"There is nothing to draw of {item!r}. The items: {', '.join(DRAWN)}." + (" The website is seen by making it: churchkit make website" if item == "website" else ""))
    out = SHOWN / item
    if args.sketch:
        return _show_sketch(args.sketch, _times(args) if item == "clip" else None)
    if not args.week and not args.start and not args.sample and not by_template(item):
        return _show_collection(item)
    if args.week:
        record = find(_ref(item, args.week))
        week = engine.of_record(record, item)
        new, begun = way(item) == "weekly", began(record, item)
        if item == "clip":
            from .. import clips as pieces, filmed, records

            if not pieces.is_clip(record):
                raise Stop(f"{records.ref(record)} is no clip. A design for all of a sermon's clips is looked at over one of them: churchkit clips {record['id']}")
            week = filmed.over(week, record, print)  # over its own picture, where it is cut from video
        if new and weeks_own(record, item) is None and not (item == "card" and finished_of(record)) and not week.get("video"):
            raise Stop(f"{NAMES[item].capitalize()} of {record['id']} is not begun. It is made new each week: churchkit design week {item} {args.week} --from WHAT (one of the collection, "
                       + ("blank, " if item in ("card", "clip") else "") + "or a starting point).")
        shown, n = [], 1
        while n == 1 or weeks_own(record, item, n) or item == "card" and (art_of(record, n) or new and finished_of(record, n)):
            if new and item == "card" and (whole := finished_of(record, n)):
                made, name = as_finished(whole), week["name"] + (f"-option-{n}" if n > 1 else "")
                shown.append((made, lock.Shown(name, dict(week), made.drawn, [], made.notes, pages=1)))
                n += 1
                continue
            if item == "card":
                week = {**week, "art": str(art) if (art := art_of(record, n)) else None}
            own = weeks_own(record, item, n)
            if own is None and item == "card" and n > 1:
                own = weeks_own(record, item)
            if week.get("video") and own is not None:
                from . import clips

                if not clips.for_video(own):
                    raise Stop(clips.no_footage(own))
            made = lock.make(item, {**week, "name": week["name"] + (f"-option-{n}" if n > 1 else "")}, template=own, times=_times(args) if item == "clip" else None)
            shown.append((made, lock.Shown(made.drawn.data.get("name", "") or f"{week['name']}" + (f"-option-{n}" if n > 1 else ""), dict(week), made.drawn, made.faults, made.notes, pages=len(made.drawn.pages))))
            n += 1
        waiting = []
        for made, s in shown:
            if made.which != "instead":
                continue
            try:  # the church's own design over this week, though it is not used yet: what a person is shown before the yes
                held = made.held_back or engine.draw(item, s.week)
                waiting.append(lock.Shown(f"{s.name}-in-the-churchs-design", s.week, held, [], [], pages=len(held.pages)))
            except Busy:
                raise
            except Stop:
                pass
        saved = _save([s for _, s in shown] + waiting, out / "week", item, keep=True)
        before = collection.last(record) if item == "card" else []
        from_these = collection.begun_from(begun, before) if new and item == "card" else []
        sheet = collection.beside(out / "week" / "beside" / f"{record['id']}.png", [(f"option {k}", s.drawn.pages[0]) for k, (_, s) in enumerate(shown, 1)], before, from_these)
        for k, (made, s) in enumerate(shown, 1):
            option = f"option {k}: " if len(shown) > 1 else ""
            which = {"week": ("this clip's own design" if weeks_own(record, item, shared=False) else "the design that this sermon's clips share") if item == "clip" else "this week's own design", "finished": "a finished picture, handed in whole", "own": "the church's design", "plain": "the kit's plain one: the church has no design of its own for it",
                     "instead": "the kit's plain one, IN PLACE OF the church's design"}[made.which]
            print(f"{s.name}: {option}{which}.")
            for line in made.why:
                print(f"  because {line}")
            for line in made.faults:
                print(f"  FAULT: {option}{line}")
            for line in made.told():
                print(f"  FOR WHOEVER SAYS YES: {option}{line}")
            for line in dict.fromkeys(made.notes):
                print(f"  note: {option}{line}")
        if item == "clip" and args.at:
            print(f"\n{ALONE}: churchkit design show clip --week {args.week}")
        elif not any(made.faults for made, _ in shown) and any(made.which != "finished" for made, _ in shown):
            print("\nNo faults that a program can find. Whether it is good is for your eyes, and then the person's who approves.")
        print("\nLook at each before anyone else does:")
        for path in saved:
            print(f"  {path}")
        if sheet:
            print(f"  {sheet}   (beside {collection.beside_what(before, from_these)})")
        if waiting:
            print("\nThe ones named `in-the-churchs-design` are this week in the church's own design, which is not used yet: it is what a person is shown before they say yes to the design.")
        return 1 if any(made.faults for made, _ in shown) else 0
    weeks = lock.weeks_for(item) if not args.start else engine.samples(item)
    if args.sample:
        if args.sample not in weeks:
            raise Stop(f"There is no sample {args.sample!r}. They are: {', '.join(weeks)}.")
        weeks = {args.sample: weeks[args.sample]}
    how = {}
    if args.start:
        found = starts()
        if args.start not in found:
            raise Stop(f"There is no starting point {args.start!r}. They are: {', '.join(found)}.")
        folder = found[args.start]["folder"]
        how = {"template": folder if item == "bulletin" else folder / "templates" / drawn_by(item)}
        out = SHOWN / "starts" / args.start / item
        theirs = _has_a_look()
        if not theirs:  # the church has not chosen its colours yet: the starting point is seen in its own
            import tomllib

            how["look"] = look(said=tomllib.loads((folder / "design.toml").read_text(encoding="utf-8")))
        if item == "bulletin":
            how["settings"] = _bulletin_of(folder)
            if (folder / "resources").is_dir() and not tools_config_exists():
                how["resources"] = folder / "resources"
    shown = lock.show(item, weeks, **how)
    faults = _said(shown, item, lock.across(shown) if not args.sample else [])
    _room(shown, item)
    if not faults and not args.sample and not args.start:
        lock.keep_shown(item, weeks, shown)  # the yes that follows does not draw it all again
    saved = _save(shown, out, item)
    words = list(dict.fromkeys(w for s in shown for w in s.own))
    if words and not args.start:
        print(f"\nWords the design draws of its own (the church's yes is to these too): {', '.join(words[:40])}" + (" ..." if len(words) > 40 else ""))
    print(f"\n{len(saved)} pictures in {out}. Look at them, every one, before the church does:")
    sheets = sorted(out.glob("all*.png")) if item != "clip" else saved[:len(shown)]
    for path in sheets or saved[:3]:
        print(f"  {path}" + ("   (a sheet of them all)" if sheets and item != "clip" else ""))
    if args.start:
        print(f"\nThis is the starting point \u201c{args.start}\u201d " + ("in this church's colours and fonts" if theirs else "in its own colours and fonts, since this church has not chosen its own yet")
              + f". Begin from it: churchkit design start --from {args.start}")
    elif faults:
        print(f"\n{faults} fault{'s' if faults != 1 else ''}. A design with a fault cannot be approved, and is not used: the kit's plain one goes out in its place.")
    else:
        try:
            good, why = lock.holds(item) if lock.has_own(item) else (False, "")
        except Busy:
            print(f"\nNo faults that a program can find. Whether its yes still holds is not known: {lock.not_now(item)}.")
            return 0
        print("\nNo faults that a program can find. Whether it is good is for your eyes, and then the church's."
              + ("" if good or not lock.has_own(item) else f"\nShow the church these pictures. When a person has said yes: churchkit design approve {item} --by \"WHO\""))
    return 1 if faults else 0


def _times(args) -> list[float] | None:
    """The moments of a clip that were asked for with --at."""
    given = getattr(args, "at", None)
    if not given:
        return None
    try:
        out: list[float] = []
        for part in given.split(","):
            first, _, last = part.partition("-")
            if last:  # 3-4: ten moments of that second, one after the other, to see how it moves
                a, b = float(first), float(last)
                out += [round(a + (b - a) * n / 9, 3) for n in range(10)]
            else:
                out.append(float(first))
        assert out and len(out) <= 60 and min(out) >= 0
        return out
    except (ValueError, AssertionError):
        raise Stop("--at is seconds from the clip's beginning: one, or several (0,3.2,12), or a stretch to see how it moves (3-4). At most 60 moments.") from None


def _has_a_look() -> bool:
    """Whether the church has chosen colours of its own, and not the starter's example."""
    from ..settings import settings
    from ..themes import unchosen

    return exists() and not any("colours" in reason for reason in unchosen(settings()))


def tools_config_exists() -> bool:
    from .. import tools

    return tools.config_path("make-bulletin").exists()


def _bulletin_of(folder: Path) -> dict:
    """The bulletin tool's settings as a starting point has them: how it is folded and what
    is on it, laid over the church's own."""
    import tomllib

    from .. import tools

    tool = tools.get("make-bulletin")
    values = dict(tools.settings_for(tool))
    path = folder / "make-bulletin.toml"
    if path.is_file() and not tools.config_path("make-bulletin").exists():
        values.update(tomllib.loads(path.read_text(encoding="utf-8")))
    return values


def cmd_approve(args) -> int:
    item = args.item
    if item not in DRAWN:
        raise Stop(f"There is nothing to approve of {item!r}. The items: {', '.join(DRAWN)}.")
    if not by_template(item):
        raise Stop(f"{NAMES[item].capitalize()} {'are' if item == 'slides' else 'is'} made new each week, so there is no one design to approve: the yes is to each week's own, at the flow's pause (churchkit pass), and what "
                   + "has it joins the collection. " + ("To keep a sketch that a person liked: churchkit design keep --sketch NAME --by WHO." if item == "card" else ""))
    if not lock.has_own(item):
        raise Stop(f"The church has no design of its own for {NAMES[item]}: the kit's plain one is used, and needs no yes. Begin one: churchkit design start")
    from .. import agreed

    if agreed.begun():  # the church has written down who may say yes to a design
        person = agreed.word_of(args.by, args.way, args.note or "", "approve_design")
        args.by = person.name or person.id
    weeks = lock.weeks_for(item)
    if kept := lock.kept_shown(item, weeks):
        # It was shown, with no fault, and nothing it hangs on has changed since: the yes is to those pictures.
        print(f"As it was shown at {kept['at'][11:16]} on {kept['at'][:10]}, with no fault: nothing of the design, the kit or the weeks has changed since.")
        held = lock.write(item, args.by, None, note=args.note or "", prepared=kept["lock"])
    else:
        shown = lock.show(item, weeks)
        if _said(shown, item, lock.across(shown)):
            raise Stop(f"\nNot approved: {NAMES[item]} has faults. Put them right, show the church the pictures again, and then record its yes.")
        _room(shown, item)
        held = lock.write(item, args.by, shown, note=args.note or "", settings=lock._settings(item))
    ours = held["ours"]
    print(f"\nApproved: {NAMES[item]}, by {args.by}, shown over {len(held['samples'])} made-up weeks" + (f" and {len(ours)} of the church's own ({', '.join(ours)})" if ours else "")
          + f". It is used from now on. The yes is in design/approved/{item}.json: save it with the design (churchkit save).")
    return 0


def state(item: str) -> tuple[str, str]:
    """Where an item stands: a word for it, and a sentence."""
    how = way(item)
    if item == "website":
        return "template", "made by code from design/design.toml and design/website/ each time the site is built"
    if how == "weekly":
        held = collection.members(item)
        newest = held[0]["name"] if held else ""
        return "weekly", (f"made new each {'time' if item == 'clip' else 'week'} by the agent, from the look in words and the church's collection ({f'{len(held)} in it, the newest {newest}' if held else 'empty yet'}). "
                          "It is checked as any design is, and the yes is each " + ("clip's own" if item == "clip" else "week's own"))
    if not lock.has_own(item):
        return "plain", "the kit's plain one, in the church's colours: the church has no design of its own for it"
    if (held := lock.read(item)) and not can_draw():
        return "unknown", f"the church's own design, approved by {held['by']} on {held['on']}. Whether it is still as it was then cannot be seen here: this machine has not the programs that draw"
    try:
        good, why = lock.holds(item)
    except Busy:
        return "busy", lock.not_now(item)
    if good:
        held = lock.read(item)
        return "approved", f"the church's own design, approved by {held['by']} on {held['on']}"
    return ("open" if lock.read(item) else "unapproved"), f"NOT USED: {why}. The kit's plain one goes out until it is shown and approved"


def cards_by_another() -> str:
    """The tool a church's flows make the sermon's card with, where that is none of the kit's
    make-card, or ""."""
    from .. import flows

    steps = [(tool, step) for flow in flows.every().values() for step in flow.steps.values() if (tool := flows.tool_of(step)) is not None]
    if any(tool.item == "card" for tool, _ in steps):
        return ""
    return next((tool.name for tool, step in steps if "picture" in flows.sure(step)), "")


def no_flow_makes_the_card() -> bool:
    """Whether a church has flows, and none of them has a step that makes the sermon's card."""
    from .. import flows

    steps = [(flows.tool_of(step), step) for flow in flows.every().values() for step in flow.steps.values()]
    return bool(steps) and not any(tool is not None and (tool.item == "card" or "picture" in flows.sure(step)) for tool, step in steps)


def cmd_status(args) -> int:
    if not exists():
        print("This church has no design folder yet: everything is made in the kit's plain look. Begin: churchkit design starts")
        return 0
    held = look()
    words = "the look in words in language.md" if any("language.md" in line for line in in_words()) else "and nothing yet of the look in words (language.md: docs/design-language.md, \"The first talk\")"
    print(f"design/: colours and fonts in design.toml (display {held['fonts']['display']}, body {held['fonts']['body']}), {words}.\n")
    for item in ITEMS:
        _, said = state(item)
        print(f"  {NAMES[item]}: {said}.")
    for line in collection.problems():
        print(f"\n{line}.")
    if left := collection.left_over():
        print(f"\n{len(left)} of the church's own from before there was a collection {'is' if len(left) == 1 else 'are'} not in it yet: churchkit migrate")
    if another := cards_by_another():
        print(f"\nThis church's flows make the card with {another}, which is not the kit's make-card: what is said of the card here is for a flow that uses make-card.")
    elif no_flow_makes_the_card():
        print("\nNo flow of this church makes a card, so nothing here waits for one: what the kit says of the card is for a church that has it made.")
    elif first := make_first():
        print(f"\nDO THIS FIRST, before the next card. {first}")
    card = held["card"]
    print(f"\nThe card's art: {'of its own each week' if card['picture'] == 'weekly' else 'none' if card['picture'] == 'none' else 'design/art/' + card['picture'] + ', every week'}."
          f" Slides are {held['slides']['size']} pixels high.")
    print("\nChange who makes one: churchkit design way ITEM template|weekly")
    return 0


# What the church says, and who makes what ----------------------------------------------------------


def cmd_remark(args) -> int:
    """Write down what a person said about the look, where the next agent will read it."""
    path = FOLDER / "language.md"
    text = path.read_text(encoding="utf-8") if path.exists() else LANGUAGE
    about = f" (about {NAMES.get(args.about, args.about)})" if args.about else ""
    line = f"- {date.today().isoformat()}, {args.by}{about}: \u201c{args.words.strip()}\u201d"
    head = "## What the church said"
    if head not in text:
        text = text.rstrip("\n") + f"\n\n{head}\n"
    before, after = text.split(head, 1)
    rest = after.lstrip("\n")
    if rest.startswith("("):  # the line that says what goes here
        note, _, rest = rest.partition(")\n")
        rest = rest.lstrip("\n")
        rest = f"{note})\n\n{line}\n{rest if rest.startswith('- ') else chr(10) + rest}"  # remarks stand together; a blank line before what comes after them
    else:
        rest = f"{line}\n{rest if rest.startswith('- ') else chr(10) + rest}"
    FOLDER.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{before}{head}\n\n{rest}".rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print(f"Written in design/language.md: {line[2:]}")
    if args.about in DRAWN and way(args.about) == "template" and lock.has_own(args.about):
        print(f"\nWhen it asks for a change to {NAMES[args.about]}: change the design, look at it (churchkit design show {args.about}), show the person the pictures, "
              f"and record their yes (churchkit design approve {args.about} --by \"{args.by}\"). A design that was changed is not used until a person has seen it: the kit's plain one goes out.")
    return 0


def set_value(path: Path, table: str, key: str, value) -> None:
    """Set one value of design.toml, and leave every other line as it is."""
    said = json.dumps(value, ensure_ascii=False) if not isinstance(value, bool) else str(value).lower()
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    start = next((n for n, line in enumerate(lines) if line.strip() == f"[{table}]"), None)
    if start is None:
        lines += ["", f"[{table}]", f"{key} = {said}"]
    else:
        end = next((n for n in range(start + 1, len(lines)) if lines[n].lstrip().startswith("[")), len(lines))
        at = next((n for n in range(start + 1, end) if re.match(rf"\s*{re.escape(key)}\s*=", lines[n])), None)
        if at is None:
            lines.insert(start + 1, f"{key} = {said}")
        else:
            lines[at] = f"{key} = {said}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def cmd_way(args) -> int:
    item, how = args.item, args.how
    if item not in DRAWN:
        raise Stop(f"{item!r}: the items whose way can be chosen are {', '.join(DRAWN)}. The website is always made by code from the design folder.")
    if how not in WAYS:
        raise Stop(f"The ways: template (designed once, approved once, filled by code each week) or weekly (made new each week by the agent, with that week's yes).")
    set_value(FOLDER / "design.toml", item, "way", how)
    print(f"{NAMES[item].capitalize()}: {'designed once and filled by code each week' if how == 'template' else 'made new each week by the agent'}, from now on.")
    if how == "weekly":
        collection.take_in()
    if how == "template" and not lock.has_own(item):
        print(f"There is no design of the church's own for it yet, so the kit's plain one is used. Begin one: churchkit design start {item} --from WHAT, a starting point or one of the church's collection. "
              "It wants one yes, and is then locked.")
    elif how == "template":
        try:
            if not lock.holds(item)[0]:
                print(f"Its design has no yes that holds, so the kit's plain one goes out until it has: churchkit design show {item}, then approve.")
        except Busy:
            print(f"Whether its yes holds is not known: {lock.not_now(item)}.")
    from .. import flows, tools

    tools.every.cache_clear()
    for path in flows.write_pages():  # the flows' pages say who does each step
        print(f"wrote {flows.name_of(path)}")
    print("What was made already stays as it is. A decision like this belongs in agent/decisions.md.")
    return 0


# The weekly picture -----------------------------------------------------------------------------------

KINDS = {"made": "made for this sermon", "found": "found", "ours": "the church's own"}


def picture_faults(path: Path, wide: int, high: int) -> list[str]:
    """What a program can say is wrong with a picture for a card, with no taste in it."""
    from PIL import Image

    try:
        with Image.open(path) as picture:
            picture.load()
            size, mode = picture.size, picture.mode
    except Exception:
        return [f"{path.name} is not a picture that can be read. A JPEG or a PNG is."]
    faults = []
    if size[0] < wide or size[1] < high:
        faults.append(f"it is {size[0]} by {size[1]}, and the card is {wide} by {high}: stretched to fill it, it would be soft. Bring a larger one.")
    shape, wanted = size[0] / size[1], wide / high
    if shape < wanted * 0.6 or shape > wanted * 1.8:
        faults.append(f"it is {'tall' if shape < wanted else 'very wide'}, and the card is wide: most of it would be cut away. Crop it to what should be seen, or bring another.")
    if mode in ("RGBA", "LA", "P") and path.suffix.lower() == ".png":
        with Image.open(path) as picture:
            if "A" in picture.convert("RGBA").getbands() and picture.convert("RGBA").getextrema()[3][0] < 250:
                faults.append("part of it is see-through. A card's picture covers the whole card.")
    return faults


def cmd_picture(args, find) -> int:
    """Bring this week's picture in for a sermon's card, and write down where it is from."""
    from .. import records

    if bool(args.sermon) == bool(args.sketch):
        raise Stop("Say what the picture is for: --for SERMON, or --sketch NAME.")
    record = find(args.sermon) if args.sermon else None
    held = look()
    if record is not None and records.kind_of(record) == "clip" or args.sketch and (_sketch(args.sketch) / drawn_by("clip")).is_file():
        return _picture_of_a_clip(args, record)
    if args.whole and (record is None or by_template_alone()):
        raise Stop("--whole hands in a sermon's card as a finished picture, where the card is made new each week: it goes with --for SERMON, and not where code fills the card.")
    if held["card"]["picture"] != "weekly" and not args.whole:
        raise Stop("This church's card has " + ("no picture" if held["card"]["picture"] == "none" else f"the same picture every week (design/art/{held['card']['picture']})")
                   + ". To have one new each week, write picture = \"weekly\" under [card] in design/design.toml.")
    source = Path(args.file).expanduser()
    if not source.is_file():
        raise Stop(f"There is no file {source}.")
    if source.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
        raise Stop("A card's picture is a JPEG, a PNG or a WebP.")
    if args.kind not in KINDS:
        raise Stop("Say what the picture is with --is: made (the agent made it for this sermon), found (it is someone else's, used under a licence) or ours (the church's own).")
    if args.kind == "found" and not args.licence:
        raise Stop("A picture that was found needs what allows the church to use it: --licence \"CC0\" (or CC BY, with the name it must carry). One with no licence is not the church's to use.")
    if not args.trim and (faults := picture_faults(source, held["card"]["width"], held["card"]["height"])):
        raise Stop("This picture cannot be the card's:\n" + "\n".join(f"  FAULT: {line}" for line in faults))
    if args.whole:
        return _take_whole(args, record, source)
    folder = week_folder(record, "card") if record else _sketch(args.sketch)
    whose = records.ref(record) if record else f"the sketch {args.sketch}"
    folder.mkdir(parents=True, exist_ok=True)
    stem = "art" if args.option == 1 else f"art-{args.option}"
    def faults(path: Path) -> None:
        if args.trim and (found := picture_faults(path, held["card"]["width"], held["card"]["height"])):
            raise Stop("Cut so, this picture cannot be the card's:\n" + "\n".join(f"  FAULT: {line}" for line in found))

    _source_known(args)
    _in_place_of(folder, stem, source, args.trim, faults)
    _source(f"the picture of {whose}" + (f", option {args.option}" if args.option > 1 else ""), f"{KINDS[args.kind]}: {args.origin}" if args.origin else None, args.licence)
    print(f"Taken as the picture for {whose}" + (f", option {args.option}" if args.option > 1 else "") + ", and where it is from is written in design/pictures.md.")
    print("The kit cannot read a picture: look at it yourself. A word or a letter in it is checked by nobody but you. No faces of people who did not agree to it; nothing the church said it never wants (design/language.md).")
    print(f"See the card with it, and what the checks say of the words over it: churchkit design show card " + (f"--week {record['id']}" if record else f"--sketch {args.sketch}"))
    return 0


def _source_known(args) -> None:
    """Said before anything is brought in: `_source` stops where nobody can say where a picture is from."""
    if not args.origin:
        _source("", None, None)


def _in_place_of(folder: Path, stem: str, source: Path, trim: str, look_at=lambda path: None) -> None:
    """Bring a picture into a week's folder in place of the one of that name. It is made whole beside it first, and looked at,
    so that one that cannot be used leaves the one that is there; and that one is kept (kit.aside)."""
    coming = folder / f".coming-{stem}{source.suffix.lower()}"
    try:
        coming.write_bytes(source.read_bytes())  # it may be the very file that is there
        if trim:
            _trim(coming, trim)
        look_at(coming)
        for old in sorted(folder.glob(f"{stem}.*")):
            aside.keep(old, coming.read_bytes())
            old.unlink()
        coming.replace(folder / f"{stem}{source.suffix.lower()}")
    finally:
        coming.unlink(missing_ok=True)


def _picture_of_a_clip(args, record: dict | None) -> int:
    """Bring in a picture that a clip's design uses: art.jpg, art-2.jpg and so on, as clip.art has them."""
    from PIL import Image

    from .. import records

    source = Path(args.file).expanduser()
    if args.kind not in KINDS:
        raise Stop("Say what the picture is with --is: made (the agent made it for this clip), found (it is someone else's, used under a licence) or ours (the church's own).")
    if args.kind == "found" and not args.licence:
        raise Stop("A picture that was found needs what allows the church to use it: --licence \"CC0\" (or CC BY, with the name it must carry). One with no licence is not the church's to use.")
    try:
        with Image.open(source) as picture:
            picture.load()
            wide, high = picture.size
    except (OSError, ValueError):
        raise Stop(f"{source} is not a picture that can be read. A JPEG or a PNG is.") from None
    folder, whose = (week_folder(record, "clip"), records.ref(record)) if record else (_sketch(args.sketch), f"the sketch {args.sketch}")
    folder.mkdir(parents=True, exist_ok=True)
    stem = "art" if args.option == 1 else f"art-{args.option}"
    _source_known(args)
    _in_place_of(folder, stem, source, args.trim)
    _source(f"the picture of {whose}" + (f", {args.option}" if args.option > 1 else ""), f"{KINDS[args.kind]}: {args.origin}" if args.origin else None, args.licence)
    print(f"Taken as {'a' if args.option > 1 else 'the'} picture for {whose}, and where it is from is written in design/pictures.md. In the design it is clip.art[{args.option - 1}].")
    if max(1080 / wide, 1920 / high) > 1.35:
        print(f"note: it is {wide} by {high}. To fill a clip, 1080 by 1920, it is made {max(1080 / wide, 1920 / high):.1f} times larger, and is soft. In a part of the clip it may do.")
    print("The kit cannot read a picture: look at it yourself. No faces of people who did not agree to it; nothing the church said it never wants (design/language.md).")
    print("See the clip with it: churchkit design show clip " + (f"--week {record['id']}" if record else f"--sketch {args.sketch}"))
    return 0


def by_template_alone() -> bool:
    return way("card") != "weekly"


def _take_whole(args, record: dict, source: Path) -> int:
    """Take a finished picture as the week's card."""
    from PIL import Image

    from .. import records

    card = look()["card"]
    with Image.open(source) as picture:
        wide, high = picture.size
    if args.trim or abs(wide / high - card["width"] / card["height"]) > 0.01:
        raise Stop(f"A finished card is {card['width']} by {card['height']}, or larger in the same shape, and is taken as it is: this one is {wide} by {high}. Have it drawn in that shape, since to cut it might cut its words.")
    which = f", option {args.option}" if args.option > 1 else ""
    _source(f"the picture of {records.ref(record)}{which}", f"{KINDS[args.kind]}: {args.origin}" if args.origin else None, args.licence)
    folder, stem = week_folder(record, "card"), "finished" if args.option == 1 else f"finished-{args.option}"
    folder.mkdir(parents=True, exist_ok=True)
    _in_place_of(folder, stem, source, "")
    (folder / "began.json").write_text(json.dumps({k: v for k, v in began(record, "card").items() if k != str(args.option)}), encoding="utf-8")
    print(f"Taken as the card for {records.ref(record)}{which}, finished as it is, and where it is from is written in design/pictures.md. The kit cannot read the words in a picture, so it checks nothing on it: look at every word yourself.\n"
          f"It is used in place of a card's own file, until one is begun again: churchkit design week card {record['id']} --from WHAT --again{f' --option {args.option}' if args.option > 1 else ''}\n"
          f"See it beside the others: churchkit design show card --week {record['id']}")
    return 0


def _from(item: str, what: str) -> tuple[str, dict[str, bytes]]:
    """What a week, or a sketch, is begun from: the name of it, and the files that draw it."""
    names = [m["name"] for m in collection.members(item) if collection.source_of(m, item)]
    choices = ("One of the collection: " + ", ".join(names[:12]) + (f" and {len(names) - 12} more" if len(names) > 12 else "") + ". " if names else "The collection has none to begin from yet. ") + (
        "Or blank: the church's colours, fonts and mark at hand, and nothing decided. " if item in ("card", "clip") else "") + f"Or one of the kit's starting points: {', '.join(starts())}."
    if not what:
        raise Stop(f"Say what to begin from, with --from. {choices}\nLook at the collection first: churchkit design show {item}")
    if held := collection.member(item, what):
        source = collection.source_of(held, item)
        if source is None:
            raise Stop(f"{what} is a picture alone, to learn from: there is nothing that draws it. {choices}")
        return what, collection.parts(source, item)
    if what == "blank" and item in ("card", "clip"):
        return "blank", collection.parts(engine.BLANK / drawn_by(item), item)
    if what in starts():
        folder = starts()[what]["folder"]
        return f"the starting point {what}", collection.parts(folder if item == "bulletin" else folder / "templates" / drawn_by(item), item)
    raise Stop(f"There is nothing called {what!r} to begin from. {choices}")


def began(record: dict, item: str) -> dict:
    """What each option of a week was begun from, by its number."""
    try:
        return json.loads((week_folder(record, item) / "began.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def cmd_week(args, find) -> int:
    """Begin this week's own design of an item, from whatever suits the week."""
    from .. import records

    item = args.item
    if item not in DRAWN:
        raise Stop(f"The items: {', '.join(DRAWN)}.")
    if args.all and item != "clip":
        raise Stop("--all is for clips: one design for all the clips of a sermon.")
    record = find(args.record if args.all else _ref(item, args.record))
    if args.all and not records.is_sermon(record):
        raise Stop(f"{records.ref(record)} is not a sermon. With --all, name the sermon whose clips are to share a design.")
    folder, own = week_folder(record, item), (finished_of(record, args.option) if item == "card" else None) or weeks_own(record, item, args.option, shared=False)
    if own and not args.again:
        raise Stop(f"This week's {item} is begun already, and is left as it is: {own}. Go on with it, or begin afresh (what is there is kept aside) with --again.")
    collection.take_in()
    name, files = _from(item, args.start)
    if own:
        n = 1
        while (earlier := folder.parent / "earlier" / f"{item}-{n}").exists():
            n += 1
        earlier.mkdir(parents=True)
        for path in [*_weeks_files(folder, item, args.option), *([whole] if item == "card" and (whole := finished_of(record, args.option)) else [])]:
            if path.exists():
                shutil.move(str(path), str(earlier / path.name))
        print(f"What this week had is kept in {earlier}, which nothing reads.")
    _write_begun(folder, item, files, args.option)
    (folder / "began.json").write_text(json.dumps({**began(record, item), str(args.option): name}), encoding="utf-8")
    print(f"{'The design' if item == 'clip' else f'This week{chr(39)}s own ' + NAMES[item].removeprefix('the ')} for {records.ref(record)}, begun from {name}: {weeks_own(record, item, args.option)}")
    if args.all:
        print("Every clip of this sermon that has no design of its own is drawn in it. It is yours to change. See it over one of them, and what is wrong with it: churchkit design show clip --week CLIP\n"
              "A clip that is drawn already stays as it is, until its step is done again (--again).")
        return 0
    print(f"It is yours to change. See it, and what is wrong with it: churchkit design show {item} --week {record['id']}")
    return 0


def _write_begun(folder: Path, item: str, files: dict[str, bytes], option: int = 1) -> None:
    for name, content in files.items():
        target = folder / (_named(item, option) if name == drawn_by(item) else name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)


def _weeks_files(folder: Path, item: str, option: int = 1) -> list[Path]:
    """What a week's own design of an item is made of: its pictures are not among it."""
    if item == "bulletin":
        return [folder / "bulletin.toml", folder / "bulletin"]
    return [folder / _named(item, option)]


# The collection ----------------------------------------------------------------------------------------


def _sketch(name: str) -> Path:
    if not re.fullmatch(r"[\w-]+", name):
        raise Stop("A sketch's name is one word, or words with - between them.")
    return SHOWN / "sketches" / name


def cmd_sketch(args) -> int:
    """Begin a card that is for no sermon: a variation to show the church."""
    folder, item = _sketch(args.name), args.item
    if item not in ("card", "clip"):
        raise Stop("A sketch is of a card or of a clip: --of card, --of clip.")
    if there := next((folder / drawn_by(one) for one in ("card", "clip") if (folder / drawn_by(one)).is_file()), None):
        raise Stop(f"There is a sketch {args.name!r} already, and it is left as it is: {there}. Give this one another name.")
    name, files = _from(item, args.start)
    _write_begun(folder, item, files)
    (folder / "began.json").write_text(json.dumps({"1": name}), encoding="utf-8")
    print(f"A sketch, begun from {name}: {folder / drawn_by(item)}. Change it.\nA picture for it, if it has one: churchkit design picture FILE --sketch {args.name} --is made|found|ours --from \"...\"\n"
          f"See it: churchkit design show {item} --sketch {args.name}")
    return 0


def _sketch_of(name: str) -> str:
    """Which item a sketch is of."""
    found = next((item for item in ("card", "clip") if (_sketch(name) / drawn_by(item)).is_file()), None)
    if found is None:
        raise Stop(f"There is no sketch {name!r}. Begin it: churchkit design sketch {name} --from WHAT, and for a clip --of clip")
    return found


def _draw_sketch(name: str, times: list[float] | None = None) -> tuple[Path, Path | None, lock.Made]:
    folder, item = _sketch(name), _sketch_of(name)
    art = next((p for p in sorted(folder.glob("art.*")) if p.suffix.lower() in collection.PICTURES), None)
    return folder, art, lock.make(item, collection.a_week(item, art), template=folder / drawn_by(item), times=times)


ALONE = "These moments alone were drawn, and looked at for words that cannot be read there or lie on others (up to twelve moments are). For the rest that a program can find wrong, leave out --at"


def _show_sketch(name: str, times: list[float] | None = None) -> int:
    folder, art, made = _draw_sketch(name, times)
    if _sketch_of(name) == "clip":
        return _show_sketched_clip(name, folder, made)
    made.drawn.pages[0].save(folder / "sketch.png")
    others = lock.show("card", {k: w for k, w in engine.samples("card").items() if k in ("long", "bare")}, template=folder / "card.typ")
    for line in made.faults:
        print(f"FAULT: {line}")
    for line in dict.fromkeys(made.notes):
        print(f"note: {line}")
    for s in others:  # a sketch is one card, and these say only what a week that begins from it will have to mend
        s.drawn and s.drawn.pages[0].save(folder / f"with-{s.name}.png")
        for line in s.faults:
            print(f"with {'a long title' if s.name == 'long' else 'a title alone'}, a week that begins from this would have to mend: {line}")
    print(("" if made.faults else "\nNo faults that a program can find. Whether it is good is for your eyes, and then the church's.\n") + f"\nLook at it: {folder / 'sketch.png'}"
          + "".join(f"\n  and with {'a long title' if s.name == 'long' else 'a title alone'}: {folder / f'with-{s.name}.png'}" for s in others if s.drawn)
          + f"\nWhen a person likes it: churchkit design keep --sketch {name} --by \"WHO\" --note \"what they said\"")
    return 1 if made.faults else 0


def _show_sketched_clip(name: str, folder: Path, made: lock.Made) -> int:
    if made.drawn.seen.partly:
        saved = _save([lock.Shown("sketch", {}, made.drawn, [], [], pages=len(made.drawn.pages))], folder / "seen", "clip")
        for line in made.faults:
            print(f"FAULT: {line}")
        for line in made.told():
            print(f"FOR WHOEVER SAYS YES: {line}")
        print(f"{ALONE}: churchkit design show clip --sketch {name}\n\nLook at it: {saved[0]}")
        return 0
    others = lock.show("clip", {k: w for k, w in engine.samples("clip").items() if k in ("long", "bare")}, template=folder / drawn_by("clip"))
    for line in made.faults:
        print(f"FAULT: {line}")
    for line in made.told():
        print(f"FOR WHOEVER SAYS YES: {line}")
    for line in dict.fromkeys(made.notes):
        print(f"note: {line}")
    for s in others:
        for line in s.faults:
            print(f"with {'a minute of words and long names' if s.name == 'long' else 'few words, no passage and no speaker'}, a clip that begins from this would have to mend: {line}")
    saved = _save([lock.Shown("sketch", {}, made.drawn, made.faults, made.notes, pages=len(made.drawn.pages)), *others], folder / "seen", "clip")
    print(("" if made.faults else "\nNo faults that a program can find. Whether it is good is for your eyes, and then the church's.\n") + f"\nLook at it: {saved[0]}"
          + "".join(f"\n  and with {'a minute of words and long names' if s.name == 'long' else 'few words'}: {folder / 'seen' / f'{s.name}.png'}" for s in others if s.drawn)
          + f"\nEach moment at its full size is beside it. How it moves: churchkit design show clip --sketch {name} --at 3-4\n"
          + f"When a person likes it: churchkit design keep --sketch {name} --by \"WHO\" --note \"what they said\"")
    return 1 if made.faults else 0


def _show_collection(item: str) -> int:
    """The church's collection of an item: a sheet to look at, and what is in it."""
    collection.take_in()
    for line in collection.draw_missing(item):
        print(f"note: {line}")
    for line in collection.problems(item):
        print(f"note: {line}.")
    held = collection.members(item)
    if not held:
        print(f"{NAMES[item].capitalize()}: made new each week, and nothing is in the church's collection yet. Each week's joins it by itself when it has its yes."
              + (f"\n\n{first}" if item == "card" and (first := make_first()) else ""))
        return 0
    seen, on_it = collection.sheet(SHOWN / f"collection-{item}.png", item)
    print(f"The church's collection of {'cards' if item == 'card' else 'clips' if item == 'clip' else item}: {len(held)}, newest first. Any of them may be what a week begins from, and none has to be.\n")
    for m in held:
        print(f"  {m['name']}: {collection.is_what(m, item)}" + ("" if m in on_it else "; not on the sheet"))
        if m.get("said"):
            print(f"      \u201c{m['said']}\u201d")
    if seen:
        print(f"\nLook at them: {seen}" + (f"   (the newest {collection.NEWEST}, and some of the others)" if len(on_it) < len(held) else ""))
    print(f"\nBegin a week: churchkit design week {item} WEEK --from NAME. Take one out that the church no longer wants: churchkit design drop collection/{item}/NAME")
    return 0


def cmd_keep(args, find) -> int:
    """Put a card in the collection that did not join it by itself: a sketch, an option that was not
    chosen, a sermon's card whose yes was given elsewhere."""
    from .. import records
    from ..history import kit

    today, said = date.today().isoformat(), args.note or ""
    if bool(args.sermon) == bool(args.sketch):
        raise Stop("Say which: a sermon's card (churchkit design keep SERMON), or a sketch (churchkit design keep --sketch NAME).")
    if not args.by:
        raise Stop("Say who liked it, with --by: only what a person of the church said yes to is in its collection.")
    if args.sketch:
        folder, art, made = _draw_sketch(args.sketch)
        if made.faults:
            raise Stop("This sketch has faults, and a week that began from it would have them:\n" + "\n".join(f"  FAULT: {line}" for line in made.faults))
        ready, item = folder / "ready", _sketch_of(args.sketch)
        collection.stage(ready, item, source=folder / drawn_by(item), art=art, drawn=made.drawn,
                         about={"began_from": json.loads((folder / "began.json").read_text(encoding="utf-8")).get("1") if (folder / "began.json").is_file() else "",
                                "picture_from": collection.picture_of_sketch(args.sketch) if art else "", "kit": kit(), "kind": "sketch"})
        target = collection.add(item, args.sketch, ready, by=args.by, on=today, said=said)
    else:
        record = find(args.sermon)
        if records.kind_of(record) == "clip":
            return _keep_clip(args, record, today, said)
        item = "card"
        sermon, held = collection.of_sermon(record), collection._card_in_the_data(record)
        chosen = collection.chosen_option(record, held) if held and collection.opens(held) else 0
        option = args.option or chosen
        there, own = collection.waiting(record, "card", option or 1), weeks_own(record, "card", option) if option else None
        its = not args.file and option in (0, chosen)  # the card the sermon has, and not another that somebody liked
        name = record["id"] + ("" if its else f"-option-{option}" if option and not args.file else "-another")
        about = {"by": args.by, "on": today, "said": said, "sermon": sermon, "kind": "approved" if its else "option", "option": 0 if args.file else option}
        if args.file or not option:  # a picture that nothing here draws
            picture = Path(args.file).expanduser() if args.file else held
            if picture is None or not picture.is_file() or not collection.opens(picture):
                raise Stop(f"{records.ref(record)} has no such card on this machine to keep. Name the file: churchkit design keep {record['id']} --by WHO --file PATH")
            target = collection.alone("card", name, picture, **about)
            print("It is a picture alone, to learn from: nothing on this machine draws it.")
        else:
            if not (there / "about.json").is_file():
                if own is None:
                    raise Stop(f"{records.ref(record)} has no option {option} on this machine to keep. Name the file: churchkit design keep {record['id']} --by WHO --file PATH")
                art = art_of(record, option)
                made = lock.make("card", {**engine.of_record(record, "card"), "art": str(art) if art else None}, template=own)
                if made.faults:
                    raise Stop("This card has faults:\n" + "\n".join(f"  FAULT: {line}" for line in made.faults))
                collection.stage(there, "card", source=own, art=art, drawn=made.drawn,
                                 about={"began_from": began(record, "card").get(str(option)), "picture_from": collection.picture_said(record, option) if art else "", "kit": kit()})
            target = collection.add("card", name, there, **about)
        if its:
            _, target = collection._made_before("card", record, target, option)
    print(f"In the church's collection: design/collection/{item}/{target.name}. There {'is' if len(collection.members(item)) == 1 else 'are'} {len(collection.members(item))}. See them: churchkit design show {item}")
    return 0


def _keep_clip(args, record: dict, today: str, said: str) -> int:
    """A clip whose yes was given elsewhere joins the collection by its own design."""
    from .. import records
    from ..history import kit

    own, there = weeks_own(record, "clip"), collection.waiting(record, "clip")
    if not (there / "about.json").is_file():
        if own is None:
            raise Stop(f"{records.ref(record)} has no design of its own on this machine to keep.")
        made = lock.make("clip", engine.of_record(record, "clip"), template=own)
        if made.faults:
            raise Stop("This clip has faults:\n" + "\n".join(f"  FAULT: {line}" for line in made.faults))
        collection.stage(there, "clip", source=own, art=arts_of(record), drawn=made.drawn, about={"began_from": began(record, "clip").get("1"), "kit": kit()})
    target = collection.add("clip", record["id"], there, by=args.by, on=today, said=said, sermon=collection.of_sermon(record), kind="approved")
    print(f"In the church's collection: design/collection/clip/{target.name}. See them: churchkit design show clip")
    return 0


def cmd_moving(args, find) -> int:
    """A finished clip as a moving picture without sound, for a chat that shows no video."""
    from .. import records
    from ..stage import run

    if Path(args.clip).suffix.lower() in (".mp4", ".mov", ".webm") and Path(args.clip).expanduser().is_file():
        video = Path(args.clip).expanduser()
        out = Path(args.out).expanduser() if args.out else video.with_suffix(".webp")
    else:
        record = find(_ref("clip", args.clip))
        video = records.file_of(record, "video")
        if video is None:
            raise Stop(f"{records.ref(record)} has no video on this machine yet.")
        out = Path(args.out).expanduser() if args.out else records.work_folder(record) / "moving.webp"
    run.moving(video, out)
    print(f"{out}: the whole clip as a moving picture, {out.stat().st_size / 1e6:.1f} MB, without its sound. A person hears the clip itself before it goes out: {video}")
    return 0


RUN = {"moving": cmd_moving, "keep": cmd_keep, "starts": cmd_starts, "start": cmd_start, "take": cmd_take, "drop": cmd_drop, "fonts": cmd_fonts, "show": cmd_show, "approve": cmd_approve, "status": cmd_status,
       "remark": cmd_remark, "way": cmd_way, "picture": cmd_picture, "week": cmd_week, "sketch": cmd_sketch}


def add(sub) -> None:
    """The parts of `churchkit design`, for the command line."""
    p = sub.add_parser("status", help="where each item stands: whose design it is made in, and whether the church's yes holds")
    p = sub.add_parser("starts", help="the looks a church can begin from")
    p = sub.add_parser("start", help="make the design folder from a starting point, or bring one item in again from one")
    p.add_argument("items", nargs="*", metavar="ITEM", help="card, slides, bulletin, clip; all when none is named")
    p.add_argument("--from", dest="start", default="plain", metavar="NAME", help="which starting point (`churchkit design starts` lists them); or, for one item that code fills, one of the collection")
    p.add_argument("--again", action="store_true", help="replace the design the church has for these items; the old one is kept in design/dropped/")
    p = sub.add_parser("show", help="draw an item over made-up weeks and the church's own, save the pictures, and say what is wrong; of one made new each week, the church's collection")
    p.add_argument("item", help="card, slides, bulletin or clip")
    p.add_argument("--sample", help="one made-up week only")
    p.add_argument("--week", metavar="SERMON-SERVICE-OR-CLIP", help="one week of the church's, as it would go out; with this week's own design and picture, when it has them")
    p.add_argument("--from", dest="start", metavar="NAME", help="a starting point as it would look for this church, before taking it")
    p.add_argument("--sketch", metavar="NAME", help="a sketch of a card or a clip, made for no sermon")
    p.add_argument("--at", metavar="SECONDS", help="of a clip: these moments and no others, such as 0,3.2,12; or 3-4 for ten of that second, one after the other")
    p = sub.add_parser("approve", help="record that a person of the church said yes to an item's design")
    p.add_argument("item")
    p.add_argument("--by", required=True, help="who said yes: \"the pastor\"")
    p.add_argument("--note", "--words", help="what they said with it, in their own words")
    p.add_argument("--way", default="", help="where the church has written its people down: the way their yes came by")
    p = sub.add_parser("remark", help="keep what a person said about the look and means to stand, in design/language.md")
    p.add_argument("words", help="what they said, in their own words: never yours, nor those of whoever passed it on")
    p.add_argument("--by", required=True, help="who said it")
    p.add_argument("--about", help="card, slides, bulletin, clip or website, when it is about one")
    p = sub.add_parser("way", help="choose who makes an item each week: code, from a design approved once; or the agent, new each week")
    p.add_argument("item")
    p.add_argument("how", help="template or weekly")
    p = sub.add_parser("take", help="bring a font or a picture into the design folder, from a file or an https address")
    p.add_argument("source", metavar="FILE-OR-ADDRESS")
    p.add_argument("--as", dest="name", help="the name to give it")
    p.add_argument("--from", dest="origin", help="for a picture: who made or took it, or where it was found")
    p.add_argument("--licence", help="for a picture that is someone else's: what allows the church to use it")
    p.add_argument("--trim", metavar="HUNDREDTHS", help="for a picture: cut a frame or a border off its sides, one number for all (5) or left,top,right,bottom (4,6,4,10)")
    p = sub.add_parser("drop", help="take a file out of the design folder; it is kept in design/dropped/")
    p.add_argument("file", help="fonts/NAME.ttf, art/NAME.jpg, or one of the collection: collection/card/NAME")
    p = sub.add_parser("fonts", help="the fonts a design can draw in, as a template names them")
    p = sub.add_parser("picture", help="bring in this week's picture for a sermon's card, or a picture for a clip, and write down where it is from")
    p.add_argument("file")
    p.add_argument("--for", dest="sermon", metavar="SERMON", help="a sermon, or clip/ID")
    p.add_argument("--sketch", metavar="NAME", help="in place of --for: a sketch it is for")
    p.add_argument("--is", dest="kind", required=True, metavar="KIND", help="made, found or ours")
    p.add_argument("--whole", action="store_true", help="the file is the whole card, words and all, as a script of yours drew it: nothing on it can be checked")
    p.add_argument("--from", dest="origin", required=True, help="what made it, where it was found, or who took it")
    p.add_argument("--licence", help="for one that was found: what allows the church to use it")
    p.add_argument("--option", type=int, default=1, help="when more than one card is made for the church to choose from: which. Of a clip: which of its pictures")
    p.add_argument("--trim", metavar="HUNDREDTHS", help="cut a frame or a border off its sides first: one number for all (5), or left,top,right,bottom (4,6,4,10)")
    p = sub.add_parser("sketch", help="begin a card, or a clip, that is for no sermon: a variation to show the church")
    p.add_argument("name")
    p.add_argument("--of", dest="item", default="card", metavar="ITEM", help="card, or clip")
    p.add_argument("--from", dest="start", default="", metavar="WHAT", help="one of the collection, blank, or a starting point")
    p = sub.add_parser("keep", help="put a card in the church's collection that did not join it by itself: a sketch it liked, or an option that was not chosen")
    p.add_argument("sermon", nargs="?")
    p.add_argument("--sketch", metavar="NAME", help="a sketch, in place of a sermon's card")
    p.add_argument("--by", help="who liked it")
    p.add_argument("--note", help="what they said")
    p.add_argument("--option", type=int, default=0, help="which of the week's cards; left out, the one the sermon has")
    p.add_argument("--file", help="a picture alone, that nothing here draws")
    p = sub.add_parser("moving", help="a finished clip as a moving picture without sound, for a chat that shows no video")
    p.add_argument("clip", help="a clip, or a video file")
    p.add_argument("--out", metavar="FILE", help="where to put it (.webp); left out, beside the clip")
    p = sub.add_parser("week", help="begin this week's own design of an item, for a church that has it made new each week")
    p.add_argument("item")
    p.add_argument("record", metavar="SERMON-SERVICE-OR-CLIP")
    p.add_argument("--from", dest="start", default="", metavar="WHAT", help="what to begin from: one of the collection, blank, or a starting point")
    p.add_argument("--option", type=int, default=1)
    p.add_argument("--again", action="store_true", help="begin it afresh; what the week had is kept aside")
    p.add_argument("--all", action="store_true", help="of clips: one design for all the clips of a sermon; name the sermon")


def _before_the_move() -> None:
    """A church whose look is still [branding] in church.toml has it moved first: a design
    folder begun beside it would take the website's look from the church without a word."""
    import tomllib

    path = ROOT / "church.toml"
    try:
        held = tomllib.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (tomllib.TOMLDecodeError, UnicodeDecodeError):
        return  # `churchkit check` says what is wrong with it
    if "branding" in held:
        raise Stop("This church's look is still [branding] in church.toml, from before version 0.8. Move it to design/ first, which changes no page and asks nobody anything:\n"
                   "  churchkit migrate --dry-run   says what would be moved\n  churchkit migrate             moves it\nThen run this again.")


def run(args, find) -> int:
    try:
        if args.part not in ("starts", "fonts", "status"):
            _before_the_move()
        work = RUN[args.part]
        return work(args, find) if work in (cmd_show, cmd_picture, cmd_week, cmd_keep, cmd_moving) else work(args)
    except Stop as stop:
        raise SystemExit(str(stop.code if isinstance(stop.code, str) else stop)) from None
