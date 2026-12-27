"""Printing: the templates, the design and the service go to Typst, which hands back pages, and
the pages go onto sheets of paper in the order that comes right when they are folded."""

from __future__ import annotations

import io
import json
import re
import shutil
import tempfile
import time
import unicodedata
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import typst
from fontTools.ttLib import TTCollection, TTFont
from PIL import Image, ImageStat

from kit import CUSTOM, RESOURCES, ROOT, bulletins, machine
from kit.colours import READABLE, contrast, readable
from kit.design import Busy

HERE = Path(__file__).parent
FOOT = 20  # room under the words for the page's number, in points
FLAP = 4.5  # how much narrower the panel is that folds inside

# How the paper is used: pages across a side of the sheet, and pages to a sheet (for flat ones, to a side).
LAYOUTS = {"flat": (1, 1), "folded": (2, 4), "threefold": (3, 6), "half": (2, 2)}


def steady(work):
    """Do something with Typst. A fault in what it was given is said as it is. Any other
    failure is the program's own, or the machine's: a busy one may not give it the thread it
    asks for, and it then stops in a way that is no ordinary Python exception. The thread is
    waited for, any other stop is tried once more, and then it is said in plain words, so that
    it is one failed step and no more."""
    if not machine.room_for_a_thread():
        raise Busy(machine.too_busy("The program that prints the bulletin could not begin"))
    for last in (False, True):
        try:
            return work()
        except (typst.TypstError, SystemExit, KeyboardInterrupt, GeneratorExit):
            raise
        except BaseException as err:
            if last:
                raise Busy(machine.too_busy("The program that prints the bulletin stopped twice, and not for anything in the bulletin", str(err).strip()[:300] or type(err).__name__)) from None
            time.sleep(1)


# Fonts --------------------------------------------------------------------------------------------


@lru_cache(maxsize=8)
def fonts_in(folder: Path) -> tuple[typst.Fonts, dict[str, list[Path]]]:
    """The kit's fonts and the church's own, and the files of each family."""
    places = [str(p) for p in (bulletins.FONTS, ROOT / "design" / "fonts", folder) if p.is_dir()]
    found = steady(lambda: typst.Fonts(include_system_fonts=False, include_embedded_fonts=False, font_paths=places))
    out: dict[str, list[Path]] = {}
    for info in found.fonts():
        out.setdefault(info.family, []).append(Path(info.path))
    return found, out


@lru_cache(maxsize=64)
def letters_of(path: Path) -> frozenset:
    if path.suffix.lower() in (".ttc", ".otc"):
        return frozenset(c for font in TTCollection(str(path), lazy=True).fonts for c in font.getBestCmap())
    return frozenset(TTFont(str(path), lazy=True).getBestCmap() or {})


def families(chosen: dict, folder: Path) -> tuple[dict[str, list[str]], frozenset, list[str]]:
    """For each of a design's fonts, the families to print with: its own, then the ones that
    stand in for letters it lacks. With every letter there is, and what to tell the church."""
    _, held = fonts_in(folder)
    plain = {re.sub(r"[\s_-]", "", name).casefold(): name for name in held}
    out, said = {}, []
    for part, name in chosen.items():
        if re.search(r"\.(ttf|otf|ttc|otc)$", name, re.I):
            family = next((f for f, files in held.items() if any(p.name == name for p in files)), None)
            if family is None:
                raise SystemExit(f"The bulletin's font {name!r} is not in design/fonts/, or is not a font.")
        else:
            family = plain.get(re.sub(r"[\s_-]", "", name).casefold())
            if family is None:
                raise SystemExit(f"The bulletin's font {name!r} (`{part}` in [fonts]) is not here. There are: {', '.join(sorted(held))}. To use another, put its files (.ttf or .otf: plain, "
                                 "bold and italic) in design/fonts/ (`uv run kit design take FILE`), which the church may do with any font whose licence allows it, such as those of Google Fonts.")
        out[part] = family
    kit = [f for f in ("EBGaramond", "Figtree") if f in held]
    stand_in = [f for f in held if f not in kit] + kit
    weights = {info.family: set() for info in fonts_in(folder)[0].fonts()}
    for info in fonts_in(folder)[0].fonts():
        weights[info.family].add(info.weight)
    if "bold" not in out and max(weights[out["body"]]) < 600:
        said.append(f"the font {out['body']} has no bold letters here, so what everyone says does not stand out. Put its bold file beside it, or name another font as `bold` under [fonts] in design/bulletin.toml")
    letters = frozenset().union(*(letters_of(p) for files in held.values() for p in files))
    return {part: list(dict.fromkeys([family, *stand_in])) for part, family in out.items()}, letters, said


def cannot_print(letter: str) -> str:
    return (f"The bulletin's fonts cannot print {letter!r}. Put a font that has it (a .ttf or .otf file, and its bold) in design/fonts/: "
            "it is then used for the letters the others lack.")


def ranges(letters: frozenset) -> str:
    """The letters as the inside of a pattern's brackets."""
    out, held = [], sorted(c for c in letters if c > 32 and not 0xD800 <= c <= 0xDFFF)
    begin = 0
    for n in range(1, len(held) + 1):
        if n == len(held) or held[n] != held[n - 1] + 1:
            first, last = held[begin], held[n - 1]
            out.append(f"\\u{{{first:x}}}" + (f"-\\u{{{last:x}}}" if last > first else ""))
            begin = n
    return "".join([*out, *(f"\\u{{{c:x}}}" for c in (0xAD, 0x200B, 0x200C, 0x200D, 0x2060, 0x200E, 0x200F))])


def writable(value, letters: frozenset):
    """What is to be printed, with every letter one the fonts have: an accent they lack is
    left off, and a letter they lack stops the bulletin, with what to do."""
    if isinstance(value, dict):
        return {k: writable(v, letters) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [writable(v, letters) for v in value]
    if not isinstance(value, str):
        return value
    out = []
    for letter in unicodedata.normalize("NFC", value.replace("\r\n", "\n").replace("\t", " ")):
        if ord(letter) not in letters and letter not in "\n\u00a0\u00ad\u200b\u200c\u200d\u2060\u200e\u200f":
            plain = "".join(c for c in unicodedata.normalize("NFKD", letter) if not unicodedata.combining(c))
            if not plain or any(ord(c) not in letters for c in plain):
                raise SystemExit(cannot_print(letter))
            letter = plain
        out.append(letter)
    return "".join(out)


# Colours and pictures -------------------------------------------------------------------------------


def colours(design: dict, church: dict, settings: dict) -> tuple[dict, list[str]]:
    """The design's colours, with the church's own where it says "church", and what to tell the
    church of one it chose that is hard to read."""
    own = church.get("branding", {}).get("colors", {})
    dark = own.get("dark") or {}
    out = dict(design["colors"])
    chose = {**(design.get("said_colors") or {}), **(settings.get("colors") or {})}  # what the church wrote for its bulletin itself
    passed: list[str] = []
    paper = out["bg"] if out["bg"] != "church" else own.get("bg") or "#ffffff"
    for name in [n for n, v in out.items() if v == "church"]:
        if name in ("accent", "line", "text", "muted"):
            same = own.get("accent") if name == "line" else own.get(name)
            out[name] = readable(paper, [same, (dark.get("accent") if name in ("accent", "line") else None), own.get("band") if name in ("accent", "line") else None], READABLE)
            if name != "line" and same and out[name].lower() != str(same).lower():
                passed.append(f"the church's colour `{name}` ({same}) is hard to read on a page of {paper}, so {out[name]} is printed in its place. To print it all the same, "
                              f"where it is large enough to be read, write the colour itself under [colors] in design/bulletin.toml: {name} = \"{same}\"")
        elif name == "band":
            out[name] = own.get("band") or own.get("accent") or "#1a1a1a"
        else:
            out[name] = own.get(name) or {"bg": "#ffffff", "band-text": "#ffffff"}.get(name, "#eeeeee")
    if chose.get("band-text") in (None, "church"):
        out["band-text"] = readable(out["band"], [out["band-text"], own.get("band-text")], READABLE)
    said = [f"the colour `{name}` ({out[name]}) is hard to read on {behind}. Choose one that stands out more, under [colors] in design/bulletin.toml"
            for name, behind in (("text", paper), ("accent", paper), ("muted", paper), ("band-text", out["band"]))
            if chose.get(name) not in (None, "church") and contrast(out[name], behind) < 3]
    return out, said + (passed if chose.get("accent") == "church" or chose.get("text") == "church" or chose.get("muted") == "church" else [])


def as_picture(path: Path) -> Image.Image:
    """Any picture Typst can print, small, with what is clear in it kept clear."""
    if path.suffix.lower() == ".svg":
        with folder_with({"it.svg": path.read_bytes(), "main.typ": b'#set page(width: auto, height: auto, margin: 0pt, fill: none)\n#image("/it.svg", width: 200pt)'}) as folder:
            try:
                made = steady(lambda: typst.compile(str(folder / "main.typ"), root=str(folder), format="png", ppi=72))
            except typst.TypstError as err:
                raise SystemExit(f"The picture {path.name} cannot be read: {err}") from None
        return Image.open(io.BytesIO(made)).convert("RGBA")
    with Image.open(path) as image:
        image = image.convert("RGBA")
        image.thumbnail((200, 200))
        return image


def shows_on_white(path: Path) -> bool:
    image = as_picture(path)
    return contrast(tuple(round(v) for v in ImageStat.Stat(image.convert("RGB"), image.getchannel("A")).mean), "#ffffff") >= 1.6


def code(address: str) -> bytes:
    """An address as a code to scan."""
    import segno

    out = io.BytesIO()
    try:
        drawn = segno.make(address, micro=False, error="m")
    except ValueError:
        raise SystemExit(f"the address {address[:60]!r}... is too long for a code to scan. Use a shorter one") from None
    drawn.save(out, kind="svg", border=2, xmldecl=False, svgns=True, scale=4)
    return out.getvalue()


@contextmanager
def folder_with(files: dict[str, bytes], church: bool = False):
    """A folder for one printing, which holds these files and, where the church's own templates
    may read them, copies of the folders they live in. Nothing outside it can be read."""
    with tempfile.TemporaryDirectory(prefix="bulletin-", ignore_cleanup_errors=True) as made:
        folder = Path(made).resolve()
        for place in ([ROOT / "design", CUSTOM / "blocks", RESOURCES / "make-bulletin"] if church else ()):
            if place.is_dir() and place.is_relative_to(ROOT):
                shutil.copytree(place, folder / place.relative_to(ROOT), dirs_exist_ok=True, ignore=shutil.ignore_patterns("approved", "examples", "dropped", "*.md"))
        for name, held in files.items():
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_bytes(held)
        yield folder


# Pages ------------------------------------------------------------------------------------------------


def sheet_of(settings: dict) -> tuple[float, float]:
    """The paper as it lies in the printer: on its side for whatever is folded or cut."""
    a, b = bulletins.paper(settings["paper"])
    return (a, b) if settings["layout"] == "flat" else (max(a, b), min(a, b))


def shape(design: dict, settings: dict) -> tuple[dict, list[float], dict]:
    """The page: its size and margins, the sizes of type to try on it, and the style with
    every length in points."""
    wide, high = sheet_of(settings)
    wide /= LAYOUTS[settings["layout"]][0]
    name = "wide" if wide >= 540 else "half" if wide >= 330 else "narrow"
    style = dict(design["style"])
    of = lambda value: value.get(name, next(iter(value.values()))) if isinstance(value, dict) else value
    sizes = of(style.pop("size"))
    margin = bulletins.length(of(style.pop("margin")))
    if margin * 2 > min(wide, high) - 72:
        raise SystemExit(f"The bulletin's margin is {margin:g} points, which leaves no room for words on a page {wide / 72:.3g} by {high / 72:.3g} inches. Make `margin` under [style] in design/bulletin.toml smaller.")
    style |= {k: bulletins.length(style[k]) for k in ("column_gap", "radius")}
    page = {"width": wide, "height": high, "margin": margin, "bottom": margin + (FOOT if style["page_number"] != "none" else 0), "folded": settings["layout"] in ("folded", "threefold")}
    return page, sorted(sizes if isinstance(sizes, list) else [sizes], reverse=True), style


@dataclass
class Printed:
    pages: bytes  # the pages one after another, as a PDF
    count: int
    size: float
    said: list
    warned: list = ()  # what Typst itself warned of, among what is said
    ground: bytes | None = None  # the same pages with no words on them: what is behind the words


def _named(path: Path) -> str:
    return bulletins._where(path)


def _main(sheets: list[Path]) -> tuple[str, list[tuple[int, str]]]:
    """The file Typst begins at: the kit's look, the stylesheets over it, and the pages. With
    the line each stylesheet begins at, so that a fault in one is said of the right line."""
    text, begins = '#import "/kit.typ": *;#show: _base;#show text: it => if sys.inputs.at("ground", default: "") == "1" { hide(it) } else { it };', []
    for sheet in sheets:
        begins.append((text.count("\n"), _named(sheet)))
        text += sheet.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip() + "\n"
    begins.append((text.count("\n") + 1, ""))
    return text + '\n#include "/pages.typ"\n', begins


def _plainly(err: typst.TypstError, begins: list[tuple[int, str]], folder: Path) -> str:
    """What Typst says is wrong, said of the file and the line the church knows."""
    text = err.diagnostic
    shift, out = 0, []
    for line in text.rstrip().split("\n"):
        if place := re.search(r"\u250c\u2500 (.+?):(\d+):(\d+)$", line):
            shift, name, at = 0, place[1].replace("\\", "/").rpartition(folder.name + "/")[2], int(place[2])
            if name == "main.typ":
                start, sheet = next(((a, s) for a, s in reversed(begins) if at > a), begins[0])
                shift, name = start, sheet or "the kit's own page"
            line = line[: place.start()] + f"\u250c\u2500 {name}:{at - shift}:{place[3]}"
        elif shift and (number := re.match(r"(\s*)(\d+)( \u2502.*)", line)):
            line = f"{number[1]}{int(number[2]) - shift}{number[3]}"
        out.append(line)
    hints = "".join(f"\nhint: {h}" for h in err.hints if h not in text)
    return "\n".join(out) + hints


def print_pages(data: dict, body: str, extra: dict[str, bytes], templates: list[Path], sheets: list[Path], sizes: list[float], layout: str, fonts: typst.Fonts, quick: bool = False, ground: bool = False) -> Printed:
    """Print the pages, in the largest type that takes no more paper than the smallest does."""
    main, begins = _main(sheets)
    files = {"main.typ": main.encode(), "kit.typ": (HERE / "kit.typ").read_bytes(), "pages.typ": body.encode(), "bulletin.json": json.dumps(data, ensure_ascii=False).encode(), **extra,
             **{_named(p): p.read_bytes() for p in templates}}
    # A template of the church's own may import others beside it.
    files |= {_named(p): p.read_bytes() for t in templates for p in t.parent.glob("*.typ")}
    _, to_sheet = LAYOUTS[layout]
    with folder_with(files, church=True) as folder:
        def press(size: float, more: dict) -> typst.Compiler:
            return typst.Compiler(str(folder / "main.typ"), root=str(folder), font_paths=fonts, ignore_system_fonts=True, sys_inputs={"size": str(size), **more})

        def ask(size: float, **more) -> dict[str, list]:
            """What the pages say of themselves, laid out so: where each run of them ends, and more."""
            def question() -> str:
                try:
                    return press(size, more).query("<kit-told>", field="value")
                except RuntimeError:  # a question does not say where the fault is; printing does
                    press(size, more).compile()
                    raise

            told = json.loads(steady(question))
            return {what: [t for t in told if t["what"] == what] for what in ("end", "said", "fill", "lacks")}

        try:
            return _best(ask, lambda size, more: steady(lambda: press(size, more).compile_with_warnings(format="pdf")), sizes[-1:] if quick else sizes, to_sheet, quick, ground)
        except typst.TypstError as err:
            raise SystemExit("The bulletin could not be printed:\n" + _plainly(err, begins, folder)) from None


def _best(ask, write, sizes: list[float], to_sheet: int, quick: bool, ground: bool = False) -> Printed:
    """The largest type that takes no more sheets than the smallest does, with what would be an
    empty page filled, and the columns level."""
    pages = lambda told: told["end"][-1]["page"]
    tries = []
    for size in sizes:
        tries.append((size, ask(size)))
        if -(-pages(tries[-1][1]) // to_sheet) == 1:
            break
    fewest = min(-(-pages(told) // to_sheet) for _, told in tries)
    size, told = next((s, t) for s, t in tries if -(-pages(t) // to_sheet) == fewest)
    if told["lacks"]:
        raise SystemExit(cannot_print(told["lacks"][0]["letter"]) + " It is in a template, a stylesheet or a block of the church's own.")
    empty, more = -pages(told) % to_sheet, {}
    if empty and (told["fill"] or told["end"][-1]["kind"] == "back"):
        more["empty" if told["fill"] else "blank"] = str(empty)
        told = ask(size, **more)
    if short := {} if quick else _level(ask, size, more, told):
        more["short"] = json.dumps(short)
        told = ask(size, **more)
    made, warned = write(size, more)
    said, before = [t["words"] for t in told["said"]], 0
    for end in told["end"]:
        if end["kind"] == "cover" and end["page"] - before > 1:
            said.append("the cover has more on it than one page holds, so it runs on to the next. Give it fewer words or a smaller picture")
        before = end["page"]
    return Printed(made, pages(told), size, list(dict.fromkeys([*said, *(w.message for w in warned)])), [w.message for w in warned],
                   write(size, {**more, "ground": "1"})[0] if ground else None)


def _level(ask, size: float, more: dict, told: dict) -> dict[str, float]:
    """How much shorter to make each run of columns that is one page long, so that its columns
    end level. A shorter page that spills on to another is too short."""
    out: dict[str, float] = {}
    ends, filled = told["end"], {t["page"] for t in told["fill"]}
    for before, end in zip([{"page": 0}, *ends], ends):
        if end["columns"] < 2 or end["page"] - before["page"] != 1 or end["page"] in filled or end["kind"] == "blank":
            continue
        fits, spills = 0.0, end["high"] - size * 4
        while spills - fits > size:
            half = (fits + spills) / 2
            tried = ask(size, short=json.dumps({**out, str(end["n"]): half}), **more)["end"]
            fits, spills = (half, spills) if tried[-1]["page"] == ends[-1]["page"] else (fits, half)
        out[str(end["n"])] = fits
    return out


# Sheets -------------------------------------------------------------------------------------------------


def sides(count: int, layout: str) -> list[list[int]]:
    """The pages on each side of each sheet, from left to right. 0 is an empty place."""
    across, to_sheet = LAYOUTS[layout]
    if layout == "flat":
        return [[n] for n in range(1, count + 1)]
    if layout == "half":
        return [[n, n] for n in range(1, count + 1)]
    there = lambda n: n if n <= count else 0
    if layout == "threefold":
        return [[there(n + k) for k in side] for n in range(0, count, 6) for side in ((5, 6, 1), (2, 3, 4))]
    whole = count + -count % 4
    out = []
    for n in range(whole // 2):
        pair = [whole - n, n + 1]
        out.append([there(p) for p in (pair if n % 2 == 0 else pair[::-1])])
    return out


def on_sheets(printed: Printed, settings: dict, page: dict, title: str, form: str = "pdf", ppi: int = 110):
    """The pages on their sheets. As a PDF, or as pictures of each side."""
    wide, high = sheet_of(settings)
    layout = settings["layout"]
    lines = [f"#set document(title: {json.dumps(title, ensure_ascii=False)})", f"#set page(width: {wide}pt, height: {high}pt, margin: 0pt)"]
    for n, side in enumerate(sides(printed.count, layout)):
        lines.append("#pagebreak()" if n else "")
        widths = [page["width"]] * len(side)
        if layout == "threefold":  # the panel that folds inside is a little narrower
            flap = 0 if n % 2 == 0 else 2
            widths = [w - FLAP if k == flap else w + FLAP / 2 for k, w in enumerate(widths)]
        x = 0.0
        for number, room in zip(side, widths):
            if number:
                lines.append(f"#place(top + left, dx: {x}pt, box(width: {room}pt, height: {high}pt, clip: true, place(top + left, dx: {(room - page['width']) / 2}pt, "
                             f"image(\"/pages.pdf\", page: {number}, width: {page['width']}pt, height: {page['height']}pt))))")
            x += room
    with folder_with({"main.typ": "\n".join(lines).encode(), "pages.pdf": printed.pages}) as folder:
        made = steady(lambda: typst.compile(str(folder / "main.typ"), root=str(folder), ignore_system_fonts=True, format=form, ppi=ppi if form == "png" else None))
    return [made] if form == "png" and isinstance(made, bytes) else made
