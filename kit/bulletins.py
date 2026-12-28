"""What a bulletin is put together from: the blocks a church lists, in order, the design that
sets their look, and the templates that draw them.

The design is the church's own, in its design folder: design/bulletin.toml says its colours,
fonts, style and looks, over the kit's classic one; design/bulletin/ holds a stylesheet
(style.typ) and any template the church has in place of the kit's. Blocks of its own are in
custom/blocks/. Blocks, templates and stylesheets are written in Typst (https://typst.app/docs),
which prints them. This finds all of it and says what is wrong with what a church wrote;
printing is the tool's (tools/make-bulletin/).
"""

from __future__ import annotations

import copy
import re
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import CUSTOM, CUSTOM_PREFIX, KIT, ROOT, contracts
from .tools import _fits

TOOL = KIT / "tools" / "make-bulletin"
FONTS = TOOL / "fonts"
TEMPLATES = TOOL / "templates"

# What every block takes, whatever it prints.
COMMON = {
    "title": {"default": "", "about": "The heading over it. Empty for none."},
    "page": {"default": "", "choices": ["", "new", "back", "side"], "about": "\"new\" begins a page with it. \"back\" puts it on the last page of all: the back of a folded bulletin. \"side\" puts it in a panel down the side of the page it would be on. Empty: it follows what is before it."},
    "columns": {"default": 0, "about": "How many columns its page has. A block with another number than the one before it begins a page. 0: as `columns` in [style] says."},
    "across": {"default": False, "about": "On a page with columns, whether it stands over all of them, at the top."},
    "box": {"default": False, "about": "Whether it stands in a tinted box."},
}

# The style of a design: what each key is, and what it may be.
STYLE = {
    "size": "the size of the type in points: one, or a list to choose from, the largest that takes no more paper",
    "margin": "the white space round the page: \"0.6in\", or points",
    "leading": "from one line to the next, as a share of the type's size",
    "columns": "how many columns a page has",
    "column_gap": "the space between columns: \"0.3in\", or points",
    "column_line": "whether a fine line stands between columns",
    "heading_case": ("upper", "normal"),
    "wordmark_case": ("upper", "normal"),
    "heading_rule": ("none", "above", "under", "both", "sides", "bar"),
    "section_rule": ("none", "above", "under", "both", "sides", "bar"),
    "rule": "how thick the lines are, in points",
    "ornament": ("diamond", "bar", "line", "none"),
    "item": ("line", "column"),
    "item_column": "with item = \"column\", the share of the width its names have",
    "dots": "whether a row of dots runs from an item to what it is",
    "page_number": ("middle", "outside", "none"),
    "cover_frame": ("none", "single", "double", "band"),
    "cover_down": "how far down a cover's empty space its words begin, from 0 to 1",
    "side": ("left", "right"),
    "side_width": "the share of the page a side panel has",
    "radius": "how round boxes are: \"4pt\", or points",
    "logo_height": "how high the logo is, as so many lines of type",
}
LENGTHS = ("margin", "column_gap", "radius")
PARTS = ("colors", "fonts", "style", "looks")
LOOK = {"font": ("body", "display"), "bold": bool, "italic": bool, "size": float, "color": str, "upper": bool, "track": float, "before": float, "rise": float,
        "align": ("left", "center", "right")}

PAPERS = {"letter": (612, 792), "legal": (612, 1008), "tabloid": (792, 1224), "half-letter": (396, 612), "a3": (841.89, 1190.55), "a4": (595.28, 841.89), "a5": (419.53, 595.28)}
_UNIT = {"in": 72, "mm": 72 / 25.4, "cm": 72 / 2.54, "pt": 1}


@dataclass(frozen=True)
class Block:
    name: str
    title: str
    about: str
    settings: dict
    template: Path
    reads: tuple = field(default=())


def _where(path: Path) -> str:
    """A file as a person finds it: from the top of the church's folder."""
    for base in (ROOT, KIT):
        if path.is_relative_to(base):
            return path.relative_to(base).as_posix()
    return path.as_posix()


def _toml(path: Path) -> dict:
    """What a file says. It is read again only when it has changed; what is handed out is a copy."""
    try:
        about = path.stat()
        return copy.deepcopy(_read(path, about.st_mtime_ns, about.st_size))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as err:
        raise ValueError(f"{_where(path)} cannot be read ({err})") from None


@lru_cache(maxsize=64)
def _read(path: Path, when: int, size: int) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


# Blocks -----------------------------------------------------------------------------------------


def blocks() -> dict[str, Path]:
    """Every block, by name: the kit's by what it says of itself, a church's by its template."""
    out = {p.stem: p for p in sorted((TOOL / "blocks").glob("*.toml"))}
    return {**out, **{CUSTOM_PREFIX + p.stem: p for p in sorted((CUSTOM / "blocks").glob("*.typ")) if not p.stem.startswith("_")}}


def block(name: str) -> Block:
    """A block by its name. Raises ValueError, in plain words."""
    known = blocks()
    if name not in known:
        hint = f" A block that shows a piece says `piece` = \"{name}\", and no `block`." if name in contracts.pieces() else ""
        raise ValueError(f"there is no block {name!r}. The blocks: {', '.join(known)}.{hint}")
    path = known[name]
    own = path.suffix == ".typ"
    told = path.with_suffix(".toml") if own else path
    said = _toml(told) if told.is_file() else {}
    settings = said.get("settings", {})
    for key, spec in settings.items():
        if not isinstance(spec, dict) or "default" not in spec or not spec.get("about"):
            raise ValueError(f"{_where(told)}: [settings.{key}] needs an `about`, and the `default` it has when the church says nothing")
        if key in COMMON:
            raise ValueError(f"{_where(told)}: every block has the setting {key!r} already. Give this one another name")
        if spec.get("is", "file") not in ("file", "qr"):
            raise ValueError(f"{_where(told)}: [settings.{key}] `is` is {spec['is']!r}. It is \"file\", a file in resources/make-bulletin/, or \"qr\", an address drawn as a code to scan")
    for kind in said.get("reads", []):
        if kind == "person":
            raise ValueError(f"{_where(told)}: it reads the church's people, and how somebody is reached is printed nowhere")
        if kind not in contracts.types():
            raise ValueError(f"{_where(told)}: it reads {kind!r}, which is not a type of data. The types: {', '.join(contracts.types())}")
    template = path if own else TEMPLATES / f"{name}.typ"
    if own and not re.search(r"(?m)^\s*#let\s+draw\s*\(", template.read_text(encoding="utf-8")):
        raise ValueError(f"{_where(path)} has no `#let draw(service, settings, church) = ...`, which is what prints a block")
    return Block(name, said.get("title", path.stem), said.get("about", ""), {**COMMON, **settings}, template, tuple(said.get("reads", ())))


def _named(given: dict) -> str:
    """Which block an entry is. One that names a piece, or a type of data, needs no `block`."""
    return given.get("block") or ("piece" if "piece" in given else "records" if "type" in given else "")


def listed(settings: dict) -> list[tuple[Block, dict]]:
    """The blocks a church's settings list, each with its own settings whole. Raises
    ValueError for the first that is not right."""
    if wrong := block_problems(settings):
        raise ValueError(wrong[0])
    out = []
    for given in settings["blocks"]:
        found = block(_named(given))
        out.append((found, {**{k: spec["default"] for k, spec in found.settings.items()}, **{k: v for k, v in given.items() if k != "block"}}))
    return out


def block_problems(settings: dict) -> list[str]:
    out = []
    for n, given in enumerate(settings.get("blocks") or [], 1):
        if not isinstance(given, dict) or not isinstance(_named(given), str) or not _named(given):
            out.append(f"block {n} does not say which block it is. Each begins with [[blocks]], then a line such as block = \"order\", or piece = \"theme\" for one that shows a piece of the data")
            continue
        try:
            found = block(_named(given))
        except ValueError as err:
            out.append(f"block {n}: {err}")
            continue
        for key, value in given.items():
            if key == "block":
                continue
            if key not in found.settings:
                hint = " Blocks are printed in the order they are listed" if key == "after" else ""
                out.append(f"block {n} ({found.name}): '{key}' is not one of its settings. It takes: {', '.join(found.settings)}.{hint}")
            elif wrong := _fits(found.settings[key], value):
                out.append(f"block {n} ({found.name}): '{key}' {wrong.rstrip('.')}")
        if isinstance(given.get("columns"), int) and not 0 <= given["columns"] <= 4:
            out.append(f"block {n} ({found.name}): 'columns' is {given['columns']}. A page has 1 to 4")
        out += [f"block {n} ({found.name}): {p}" for p in _data_problems(found.name, given)]
    if not settings.get("blocks"):
        out.append("no blocks are listed, so there is nothing to print")
    return out


def _data_problems(name: str, given: dict) -> list[str]:
    """What is wrong with the data a block without code is to show."""
    kinds = contracts.types()
    if "person" in (given.get("type"), given.get("of")):
        return ["the church's people, and how they are reached, are printed nowhere"]
    if name == "piece":
        piece, of = given.get("piece"), given.get("of", "service")
        if not piece:
            return ["it does not say which `piece` it shows. `churchkit pieces` lists them"]
        if of in kinds and piece not in kinds[of].pieces:
            return [f"{contracts.one(of)} has no piece {piece!r}. It has: {', '.join(p for p in kinds[of].pieces if p != 'notes')}"]
        if of == contracts.SERMON and not _of_a_sermon(piece):
            return [f"a sermon's {piece} is not something the website shows, so a bulletin does not either"]
        if piece == "notes":
            return ["the notes are for those who prepare the service, and are never printed. To print something, keep it as a piece of the church's own (docs/custom.md)"]
    if name == "records":
        kind = given.get("type")
        if kind not in kinds:
            return [f"`type` is {kind!r}, which is not a type of data. The types: {', '.join(kinds)}"]
        fields = [f for key in ("label", "detail", "words") for f in re.findall(r"\{([^{}]*)\}", str(given.get(key, "")))] + [v for v in [given.get("by")] if v]
        if any(f.partition(".")[0] == "notes" for f in fields):
            return ["the notes are for those who prepare it, and are never printed"]
        if unknown := [f for f in fields if f.partition(".")[0] not in kinds[kind].pieces and f != "id"]:
            return [f"{contracts.one(kind)} has no {unknown[0]!r}. It has: {', '.join(kinds[kind].pieces)}"]
        if kind == contracts.SERMON and (private := [f for f in fields if f != "id" and not _of_a_sermon(f.partition(".")[0])]):
            return [f"a sermon's {private[0]} is not something the website shows, so a bulletin does not either"]
        if not given.get("label"):
            return ["it does not say what is printed of each. For example: label = \"{" + kinds[kind].told_by[0] + "}\""]
    return []


def _of_a_sermon(piece: str) -> bool:
    from . import shown

    return piece.startswith(CUSTOM_PREFIX) or piece in shown.of_a_sermon()


# Designs ----------------------------------------------------------------------------------------


def designs() -> dict[str, Path]:
    """The designs that come with the kit, which a church's own begins from."""
    return {p.stem: p for p in sorted((TOOL / "designs").glob("*.toml"))}


def _folder() -> Path:
    """Where the church's own design of its bulletin is."""
    return ROOT / "design"


def chosen(folder: Path | None = None) -> dict:
    """The church's design, whole: design/bulletin.toml laid over one of the kit's (the one it
    names with `like`, or the classic one), with its templates (design/bulletin/) and its
    stylesheet (design/bulletin/style.typ). A church that has designed nothing has the classic one. `folder` is another design folder than the
    church's: a week's own, or a starting point. Raises ValueError, in plain words."""
    folder = folder or _folder()
    path, own = folder / "bulletin.toml", folder / "bulletin"
    out = _design("classic", ())
    if path.is_file():
        said = _toml(path)
        if said.get("like", "classic") not in designs():
            raise ValueError(f"{_where(path)}: `like` is {said['like']!r}. It names one of the kit's designs to lay this one over: {', '.join(designs())}")
        out = _design(said.get("like", "classic"), ())
        if unknown := [k for k in said if k not in (*PARTS, "title", "about", "like")]:
            raise ValueError(f"{_where(path)}: {unknown[0]!r} is not part of a design. Its parts: {', '.join(PARTS)}")
        out = _over(out, said, _where(path)) | {"title": said.get("title", "The church's own"), "about": said.get("about", ""), "said_colors": dict(said.get("colors") or {})}
    sheet = own / "style.typ"
    return out | {"folders": [own] if own.is_dir() else [], "sheets": [sheet] if sheet.is_file() else []}


def length(value) -> float | None:
    """A length in points: 12, "12pt", "0.5in". None for what is not one."""
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    found = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*(in|mm|cm|pt)?\s*", str(value))
    return float(found[1]) * _UNIT[found[2] or "pt"] if found else None


def paper(value: str) -> tuple[float, float]:
    """The size of the paper, in points: a name, or "8.5in x 14in". Raises ValueError."""
    if value in PAPERS:
        return PAPERS[value]
    sides = [length(v) for v in re.split(r"\s*[x\u00d7]\s*", value.strip())]
    if len(sides) != 2 or None in sides or not all(72 <= s <= 3000 for s in sides):
        raise ValueError(f"`paper` is {value!r}. It is one of {', '.join(PAPERS)}, or its two sides, such as \"8.5in x 14in\"")
    return sides[0], sides[1]


def _over(base: dict, said: dict, where: str) -> dict:
    """What `said` changes, laid over a design. A look keeps what is not said of it. Raises
    ValueError for what is not part of a design."""
    out = {part: dict(base[part]) for part in PARTS}
    for part in PARTS:
        for key, value in (said.get(part) or {}).items():
            if key not in base[part] and not (part == "fonts" and key == "bold"):
                raise ValueError(f"{where}: [{part}] has no {key!r}. It has: {', '.join(base[part])}")
            if part == "looks":
                if not isinstance(value, dict):
                    raise ValueError(f"{where}: the look {key!r} is a table, such as {{ bold = true, size = 1.2 }}")
                for name, v in value.items():
                    if name not in LOOK:
                        raise ValueError(f"{where}: the look {key!r} has no {name!r}. A look has: {', '.join(LOOK)}")
                    want = LOOK[name]
                    right = v in want if isinstance(want, tuple) else isinstance(v, bool) if want is bool else isinstance(v, (int, float)) and not isinstance(v, bool) if want is float else isinstance(v, str)
                    if not right:
                        kind = f"one of: {', '.join(want)}" if isinstance(want, tuple) else {bool: "true or false", float: "a number", str: "the name of a colour"}[want]
                        raise ValueError(f"{where}: the look {key!r} has {name} = {v!r}. It is {kind}")
                out[part][key] = {**out[part][key], **value}
            else:
                out[part][key] = value
    _check(out, where)
    return out


def _check(design: dict, where: str) -> None:
    for name, colour in design["colors"].items():
        if colour != "church" and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(colour)):
            raise ValueError(f"{where}: [colors] {name} is {colour!r}. A colour is written \"#8a2f2f\", or \"church\" for the website's own of that name")
    for key, value in design["fonts"].items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{where}: [fonts] {key} is {value!r}. It is a font's name, or a font file in design/fonts/")
    for key, value in design["style"].items():
        allowed = STYLE[key]
        if isinstance(allowed, tuple):
            if value not in allowed:
                raise ValueError(f"{where}: [style] {key} is {value!r}. It is one of: {', '.join(allowed)}")
            continue
        each = list(value.values()) if isinstance(value, dict) and key in ("size", "margin") else [value]
        if key in ("dots", "column_line"):
            right = isinstance(value, bool)
        elif key in LENGTHS:
            right = all(length(v) is not None for v in each)
        elif key == "size":
            each = [s for v in each for s in (v if isinstance(v, list) else [v])]
            right = bool(each) and all(isinstance(s, (int, float)) and not isinstance(s, bool) and 4 <= s <= 40 for s in each)
        elif key == "columns":
            right = value in (1, 2, 3, 4) and not isinstance(value, bool)
        else:
            most = 0.6 if key in ("item_column", "side_width") else 1 if key == "cover_down" else 40
            right = isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= most
        if not right:
            raise ValueError(f"{where}: [style] {key} is {value!r}. It is {allowed}")
    for look, value in design["looks"].items():
        if (colour := value.get("color", "text")) not in design["colors"]:
            raise ValueError(f"{where}: the look {look!r} has the colour {colour!r}. [colors] has: {', '.join(design['colors'])}")


def design(name, settings: dict | None = None) -> dict:
    """A design whole: one of the kit's by its name, or one already put together (the
    church's own, from `chosen`), with what `settings` changes over it. `folders` are where
    its templates are and `sheets` its stylesheets. Raises ValueError, in plain words."""
    out = dict(name) if isinstance(name, dict) else _design(name, ())
    if settings and any(settings.get(part) for part in PARTS):
        return _over(out, settings, "the bulletin's design") | {k: out[k] for k in ("folders", "sheets", "title", "about") if k in out}
    return out


def _design(name: str, through: tuple) -> dict:
    known = designs()
    if name not in known:
        raise ValueError(f"there is no design {name!r}. The designs: {', '.join(known)}.")
    path = known[name]
    where, said = _where(path), _toml(path)
    begins = said.get("like", "")
    if unknown := [k for k in said if k not in (*PARTS, "title", "about", "like")]:
        raise ValueError(f"{where}: {unknown[0]!r} is not part of a design. Its parts: title, about, like, {', '.join(PARTS)}")
    if begins and (begins not in known or begins in (*through, name)):
        raise ValueError(f"{where}: `like` names {begins!r}. The designs: {', '.join(k for k in known if k != name)}")
    if begins:
        base = _design(begins, (*through, name))
        out = _over(base, said, where)
    else:
        base = {"folders": [], "sheets": []}
        out = {part: said[part] for part in PARTS}
        _check(out, where)
    folder = path.with_suffix("")
    sheet = folder / "style.typ"
    return out | {"title": said.get("title", name), "about": said.get("about", ""), "folders": [*([folder] if folder.is_dir() else []), *base["folders"]],
                  "sheets": [*base["sheets"], *([sheet] if sheet.is_file() else [])]}


# Templates and the stylesheet -------------------------------------------------------------------


def stylesheets(settings: dict, design: dict) -> list[Path]:
    """The stylesheets, in the order they are laid on."""
    return list(design.get("sheets") or [])


def templates(settings: dict, design: dict) -> dict[str, Path]:
    """The file that draws each block of the kit's, and the page itself: the church's own in
    design/bulletin/, or the kit's."""
    folders = list(design.get("folders") or [])
    return {p.stem: next((f / p.name for f in folders if (f / p.name).is_file()), p) for p in sorted(TEMPLATES.glob("*.typ"))}


def template_version(text: str) -> tuple[int, dict[int, str]]:
    """The number in the first line of a template, and what each number changed."""
    first = re.match(r"//\s*[\w-]+\.typ, version (\d+)", text)
    return int(first[1]) if first else 0, {int(n): why.strip() for n, why in re.findall(r"(?m)^//\s*(\d+): (.+)$", text)}


def template_problems(settings: dict, design: dict) -> tuple[list[str], list[str]]:
    """What is wrong with the templates a church, or its design, puts in place of the kit's,
    and what is only to be looked at: one copied from an older version of the kit's."""
    wrong, look = [], []
    for folder in design.get("folders") or []:
        for path in sorted(folder.glob("*.typ")):
            ours = TEMPLATES / path.name
            if path.stem.startswith("_") or path.name == "style.typ":
                continue
            if not ours.is_file():
                wrong.append(f"{_where(path)} is in place of nothing: the kit has no template {path.name}. Its templates: {', '.join(p.name for p in sorted(TEMPLATES.glob('*.typ')))}. "
                             "One that others import begins with _")
                continue
            now, why = template_version(ours.read_text(encoding="utf-8"))
            was, _ = template_version(path.read_text(encoding="utf-8"))
            if was != now:
                since = "; ".join(why[n] for n in sorted(why) if n > was) if was else ""
                look.append(f"{_where(path)} " + (f"was made from version {was} of the kit's, which is now version {now}" if was else "does not say which version of the kit's it was made from")
                            + (f". What changed: {since}" if since else "") + f". Compare it with {_where(ours)}, take in what the church wants, and make its first line begin: // {path.name}, version {now}")
    return wrong, look


def own(settings: dict) -> bool:
    """Whether anything of it is the church's own work, which only a trial can prove."""
    return bool((_folder() / "bulletin.toml").is_file() or (_folder() / "bulletin").is_dir() or any(settings.get(part) for part in PARTS)
                or any(isinstance(b, dict) and str(b.get("block", "")).startswith(CUSTOM_PREFIX) for b in settings.get("blocks") or []))


def problems(settings: dict) -> tuple[list[str], list[str]]:
    """What is wrong with the settings of a bulletin and what a church made for it, and what is
    to be looked at, for `churchkit check`."""
    wrong, look = block_problems(settings), []
    # What nothing prints yet is read as well: a block in custom/ is there to be used.
    used = {_named(b) for b in settings.get("blocks") or [] if isinstance(b, dict)}
    for name in blocks():
        if name.startswith(CUSTOM_PREFIX) and name not in used:
            try:
                block(name)
            except ValueError as err:
                wrong.append(str(err))
    try:
        paper(settings.get("paper", "letter"))
    except ValueError as err:
        wrong.append(str(err))
    try:
        mine = design(settings.get("design") or chosen(), settings)
        more, look = template_problems(settings, mine)
        wrong += more
    except ValueError as err:
        wrong.append(str(err))
    return wrong, look


def checked(settings: dict) -> tuple[list[str], list[str]]:
    """`problems`, and, where what a church made itself reads well, a trial: it is printed with
    a made-up service."""
    import importlib.util

    from . import tools

    wrong, look = problems(settings)
    if wrong or not (own(settings) or any(n.startswith(CUSTOM_PREFIX) for n in blocks())):
        return wrong, look
    if importlib.util.find_spec("typst") is None:
        return wrong, [*look, "what the church made for its bulletin was read and not tried, because the program that prints is not on this machine (churchkit fetch services)"]
    try:
        look += tools.module(tools.get("make-bulletin")).trial(settings)
    except SystemExit as err:
        wrong.append(str(err).rstrip("."))
    return wrong, look


# From 0.7 ---------------------------------------------------------------------------------------


def moved(text: str) -> tuple[str, list[str]]:
    """The settings of 0.7 in a file (config/make-bulletin.toml, or a flow that has a step
    with the tool), in the words of 0.8, and what was moved. What the church chose is kept:
    the words of its songs, references alone, and its own fonts."""
    said = []

    def lyrics(m) -> str:
        value = "words" if m[2] == "true" else "title"
        said.append(f"`lyrics = {m[2]}` is now `songs = \"{value}\"`")
        return f'{m[1]}songs = "{value}"'

    def passages(m) -> str:
        value = "words" if m[2] == "true" else "reference"
        said.append(f"`passages = {m[2]}` is now `readings = \"{value}\"`")
        return f'{m[1]}readings = "{value}"'

    text = re.sub(r"(?m)(^[ \t]*|[{,][ \t]*)lyrics[ \t]*=[ \t]*(true|false)", lyrics, text)
    text = re.sub(r"(?m)(^[ \t]*|[{,][ \t]*)passages[ \t]*=[ \t]*(true|false)", passages, text)
    fonts = {}
    for old, new in (("font", "body"), ("font_bold", "bold")):
        if found := re.search(rf"(?m)(^[ \t]*|[{{,][ \t]*){old}[ \t]*=[ \t]*([\"'])(.*?)\2", text):
            fonts[new] = found
    if fonts:
        kept = {new: m[3] for new, m in fonts.items() if m[3]}
        table = "fonts = { " + ", ".join(f'{k} = "{v}"' for k, v in kept.items()) + " }" if kept.get("body") else ""
        first = min(fonts.values(), key=lambda m: m.start())
        for m in sorted(fonts.values(), key=lambda m: -m.start()):
            text = text[:m.start()] + (m[1] + table if m is first else "\0") + text[m.end():]
        text = re.sub(r"(?m)^\0[^\n]*\n?|\0", "", text)
        if not table:
            text = re.sub(r"\{\s*,\s*", "{ ", text)
        said.append(f"`font` and `font_bold` are now `{table}`" if table else "`font`, which was empty, is gone")
    return text, said
