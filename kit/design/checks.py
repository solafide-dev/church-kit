"""What is wrong with something drawn, found from what came out and never from how the
template is written: so a template may be anything. None of it is taste. Each fault says
where it is and what would put it right; a note is said and does not stop anything."""

from __future__ import annotations

import ctypes
import math
import re
import threading
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pypdfium2
import pypdfium2.raw as raw
from PIL import Image, ImageFilter

JOINS = "'\u2019\u02bc\u00ad"  # inside a word, and not a letter of it


def fold(text: str) -> str:
    """Letters as they are compared: "Dvo\u0159\u00e1k" and "DVO\u0158\u00c1K" are the same, "Dvorak" is not."""
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def words_of(text: str) -> list[str]:
    text = unicodedata.normalize("NFKC", text).casefold()
    for mark in JOINS:
        text = text.replace(mark, "")
    return ["".join(found) for found in re.findall(r"[^\W_]+", text)]


@dataclass
class Word:
    text: str  # folded
    seen: str  # as it is on the page
    page: int
    box: list  # left, top, right, bottom, in points from the top left
    size: float
    fonts: set
    colour: tuple
    base: float
    at: int  # where its letters begin in the stream
    row: int = -1
    shadow: bool = False
    from_data: bool = True
    turned: str = ""  # "upside down", or "mirrored": which way it was drawn, when not the way it is read
    letters: list = field(default_factory=list)  # each letter's own box: where its ink is, tails and all


@dataclass
class Read:
    words: list[Word]
    stream: str  # every letter drawn, folded, in the order drawn
    owner: list[int]  # for each letter of the stream, its word
    sizes: list[tuple]  # each page's width and height, in points
    rows: list[list[int]] = field(default_factory=list)


PDFIUM = threading.RLock()  # the program that reads a PDF is not safe in two threads at once: it crashes Python whole


def read(pdf: bytes) -> Read:
    """Every word drawn, with where it is, how large, in which font and colour."""
    with PDFIUM:
        return _read(pdf)


def _read(pdf: bytes) -> Read:
    doc = pypdfium2.PdfDocument(pdf)
    words: list[Word] = []
    stream: list[str] = []
    owner: list[int] = []
    sizes = []
    name, flags = ctypes.create_string_buffer(256), ctypes.c_int()
    l, r, b, t = (ctypes.c_double() for _ in range(4))
    x, y = ctypes.c_double(), ctypes.c_double()
    R, G, B, A = (ctypes.c_uint() for _ in range(4))
    matrix = raw.FS_MATRIX()
    for number in range(len(doc)):
        page = doc[number]
        width, height = page.get_size()
        sizes.append((width, height))
        text = page.get_textpage()
        # Runs of letters with nothing between them but a gap that the PDF's reader took for a space.
        # Letters set wide apart have such a gap after every letter, and so does a space that was
        # moved over and not drawn: which it is, the widths of the gaps in the run say.
        runs: list[list] = [[]]
        for i in range(raw.FPDFText_CountChars(text.raw)):
            code = raw.FPDFText_GetUnicode(text.raw, i)
            char = chr(code) if code else ""
            generated = bool(raw.FPDFText_IsGenerated(text.raw, i))
            if generated and char == " ":
                if runs[-1]:
                    runs[-1].append(None)
                continue
            if char in JOINS and runs[-1] and runs[-1][-1] is not None:
                runs[-1][-1]["seen"] += char
                continue
            letters = "".join(c for c in unicodedata.normalize("NFKC", char).casefold() if c.isalnum()) if not generated else ""
            if not letters:
                runs.append([])
                continue
            raw.FPDFText_GetCharBox(text.raw, i, l, r, b, t)
            raw.FPDFText_GetCharOrigin(text.raw, i, x, y)
            loose = raw.FS_RECTF()
            raw.FPDFText_GetLooseCharBox(text.raw, i, loose)
            raw.FPDFText_GetFontInfo(text.raw, i, name, 256, ctypes.byref(flags))
            raw.FPDFText_GetFillColor(text.raw, i, R, G, B, A)
            # The size is what was drawn, not what the font was asked for: a template may scale, squeeze or turn what it sets.
            drawn_as, turned = 1.0, ""
            if raw.FPDFText_GetMatrix(text.raw, i, ctypes.byref(matrix)):
                wide, tall = math.hypot(matrix.a, matrix.b), math.hypot(matrix.c, matrix.d)
                drawn_as = min(wide, tall) or 1.0
                if matrix.a * matrix.d - matrix.b * matrix.c < 0:
                    turned = "mirrored"
                elif abs(math.degrees(math.atan2(matrix.b, matrix.a))) > 120:
                    turned = "upside down"
            runs[-1].append({"letters": letters, "seen": char, "box": [l.value, height - t.value, r.value, height - b.value], "size": raw.FPDFText_GetFontSize(text.raw, i) * drawn_as, "turned": turned,
                             "font": name.value.decode("utf-8", "replace").split("+")[-1], "colour": (R.value, G.value, B.value, A.value), "base": height - y.value,
                             "from": x.value, "to": max(loose.right, loose.left)})
        for run in runs:
            # From where one letter's own width ends to where the next begins: the same after every letter of a word set wide, and a space wider.
            between = lambda n: run[n + 1]["from"] - run[n - 1]["to"]
            gaps = [between(n) for n in range(1, len(run) - 1) if run[n] is None and run[n - 1] and run[n + 1]]
            size = max((c["size"] for c in run if c), default=0)
            cut = (min(gaps) + max(gaps)) / 2 if gaps and max(gaps) - min(gaps) > 0.12 * size else (0.0 if gaps and len(gaps) == 1 and gaps[0] > 0.2 * size else float("inf"))
            now: Word | None = None
            for n, c in enumerate(run):
                if c is None:
                    if run[n - 1] and n + 1 < len(run) and run[n + 1] and between(n) > cut:
                        now = None
                    continue
                if now is not None and (abs(c["size"] - now.size) > 0.08 * max(c["size"], now.size) or abs(c["base"] - now.base) > 0.5 * c["size"]):
                    now = None  # a verse's number, set small against its first word; or the next row
                if now is None:
                    now = Word("", "", number, list(c["box"]), c["size"], set(), c["colour"], c["base"], len(stream))
                    words.append(now)
                else:
                    now.box = [min(now.box[0], c["box"][0]), min(now.box[1], c["box"][1]), max(now.box[2], c["box"][2]), max(now.box[3], c["box"][3])]
                now.letters.append(c["box"])
                now.text += c["letters"]
                now.seen += c["seen"]
                now.turned = now.turned or c["turned"]
                now.fonts.add(c["font"])
                stream.extend(c["letters"])
                owner.extend([len(words) - 1] * len(c["letters"]))
    out = Read(words, "".join(stream), owner, sizes)
    _rows(out)
    _shadows(out)
    return out


def _rows(read: Read) -> None:
    for n, word in enumerate(read.words):
        before = read.words[n - 1] if n else None
        if before is None or before.page != word.page or abs(before.base - word.base) > 0.25 * max(word.size, before.size) or word.box[0] < before.box[0] - 1:
            read.rows.append([])
        read.rows[-1].append(n)
        word.row = len(read.rows) - 1


def _shadows(read: Read) -> None:
    """The same word drawn twice, a little apart, is a shadow under a word: one is checked."""
    by: dict = {}
    for n, word in enumerate(read.words):
        by.setdefault((word.page, word.text), []).append(n)
    for found in by.values():
        for a in found:
            for b in found:
                one, two = read.words[a], read.words[b]
                near = 0.2 * one.size
                if a < b and abs(one.box[0] - two.box[0]) <= near and abs(one.base - two.base) <= near and abs(one.size - two.size) < 0.5:
                    one.shadow = True  # the one drawn first is underneath


# The checks ---------------------------------------------------------------------------------------------


def _luminance(rgb: np.ndarray) -> np.ndarray:
    c = rgb.astype(np.float64) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def _grow(mask: np.ndarray, by: int) -> np.ndarray:
    return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(by))) > 0


def _whole(word: Word, full: np.ndarray, ground: np.ndarray, scale: float) -> float:
    """How much of a word was drawn, of the room its letters take: all of it is 1. A word cut
    by a box that clips is there in the PDF, whole, and half of it is on the picture."""
    left, top = max(0, int(word.box[0] * scale)), max(0, int(word.box[1] * scale))
    right, bottom = min(full.shape[1], int(word.box[2] * scale) + 1), min(full.shape[0], int(word.box[3] * scale) + 1)
    if right - left < 6 or bottom - top < 6:
        return 1.0  # too small to tell
    drawn = np.abs(full[top:bottom, left:right].astype(np.int16) - ground[top:bottom, left:right].astype(np.int16)).max(axis=2) > 20
    rows, cols = np.flatnonzero(drawn.any(axis=1)), np.flatnonzero(drawn.any(axis=0))
    if not len(rows):
        return 1.0  # nothing of it stands out at all: that is said as words that cannot be read
    high, wide = bottom - top, right - left
    gone_high, gone_wide = high - (rows[-1] - rows[0] + 1), wide - (cols[-1] - cols[0] + 1)
    if gone_high <= max(3, 0.12 * high) and gone_wide <= max(3, 0.12 * wide):
        return 1.0  # a dot or two at the edge of a letter is how it is drawn, and nothing cut
    return min(1 - gone_high / high, 1 - gone_wide / wide)


def contrast(word: Word, full: np.ndarray, ground: np.ndarray, scale: float, others: np.ndarray | None = None, own: int = 0) -> tuple[float, float] | None:
    """How a word stands against what is round it, as it was drawn: the share of what is
    round it that is too near its colour is found by the caller from (the ratio that a
    tenth of it is under, the worst). None when the word cannot be found in the picture at
    all: it is the colour of what is behind it."""
    reach = max(2, round(0.07 * word.size * scale))
    left, top = max(0, int(word.box[0] * scale) - reach - 1), max(0, int(word.box[1] * scale) - reach - 1)
    right, bottom = min(full.shape[1], int(word.box[2] * scale) + reach + 2), min(full.shape[0], int(word.box[3] * scale) + reach + 2)
    if right - left < 2 or bottom - top < 2:
        return None
    here, behind = full[top:bottom, left:right].astype(np.int16), ground[top:bottom, left:right].astype(np.int16)
    drawn = np.abs(here - behind).max(axis=2) > 20
    inside = np.zeros_like(drawn)
    inside[max(0, int(word.box[1] * scale) - top):int(word.box[3] * scale) - top + 1, max(0, int(word.box[0] * scale) - left):int(word.box[2] * scale) - left + 1] = True
    if not (drawn & inside).any():
        return None
    colour = np.array(word.colour[:3], dtype=np.int16)
    body = drawn & (np.abs(here - colour).max(axis=2) <= 48)
    if word.colour[3] < 250 or (body & inside).sum() < 0.2 * (drawn & inside).sum():
        # A colour of its own making, or letters so thin that no dot of them is whole: see what
        # was drawn, where it is fullest (the middle of a stroke, and not its soft edge).
        far = np.abs(here - behind).sum(axis=2)
        fullest = drawn & inside & (far >= np.percentile(far[drawn & inside], 80))
        colour = np.median(here[fullest], axis=0).astype(np.int16)
        body = drawn & (np.abs(here - colour).max(axis=2) <= 48)
    if not (body & inside).any():
        return None
    round_it = _grow(body & inside, reach + 1) & ~_grow(body, 1)
    span = (colour - behind).astype(np.float64)
    along = ((here - behind) * span).sum(axis=2) / np.maximum((span * span).sum(axis=2), 1)
    off = np.abs((here - behind) - along[..., None] * span).max(axis=2)
    round_it &= ~(drawn & (along > 0.02) & (off < 24))  # the soft edge of a letter, its colour thinned over the ground; and of thin letters, their darker middle
    if others is not None:
        theirs = others[top:bottom, left:right]
        round_it &= (theirs == 0) | (theirs == own)  # another word beside it is not what is behind it
    if not round_it.any():
        return None
    ink = float(_luminance(colour.astype(np.float64)[None, :])[0])
    lum = _luminance(here[round_it])
    ratio = (np.maximum(lum, ink) + 0.05) / (np.minimum(lum, ink) + 0.05)
    return float(np.percentile(ratio, 12)), float(ratio.min())


def _crossed(word: Word, full: np.ndarray, ground: np.ndarray, edges: np.ndarray, scale: float) -> bool:
    """Whether a line, or the edge of a shape, that the template draws runs through a word's
    letters or touches them. `edges` is where one begins or ends."""
    left, top = max(0, int(word.box[0] * scale)), max(0, int(word.box[1] * scale))
    right, bottom = min(full.shape[1], int(word.box[2] * scale) + 1), min(full.shape[0], int(word.box[3] * scale) + 1)
    if right - left < 2 or bottom - top < 2 or not edges[top:bottom, left:right].any():
        return False
    letters = np.abs(full[top:bottom, left:right].astype(np.int16) - ground[top:bottom, left:right].astype(np.int16)).max(axis=2) > 20
    return int((edges[top:bottom, left:right] & _grow(letters, max(2, round(0.04 * word.size * scale)))).sum()) > 0.3 * word.size * scale


def _close(words: list[Word]) -> list[tuple[str, str, float]]:
    """Two lines of different kinds (a title, and the passage under it) with next to no room
    between the ink of one and of the other: (the upper word, the lower one, the room). It is
    measured from letter to letter, since a line's own height says nothing of the tail of a y."""
    out = []
    for one in words:
        for two in words:
            small = min(one.size, two.size)
            if one.page != two.page or two.base - one.base < 0.6 * small or max(one.size, two.size) < 1.15 * small and one.fonts == two.fonts:
                continue
            near = CLOSE * small
            if two.box[1] - one.box[3] >= near or two.box[0] - one.box[2] > near or one.box[0] - two.box[2] > near:
                continue
            rooms = [b[1] - a[3] for a in one.letters for b in two.letters if a[0] - near < b[2] and b[0] - near < a[2] and b[3] > a[3]]
            if rooms and min(rooms) < near:
                out.append((one.seen, two.seen, max(0.0, min(rooms))))
    return out


CLOSE = 0.2  # of the smaller line's size


def _edges(shapes: np.ndarray) -> np.ndarray:
    """Where the colour of what is drawn changes at once: a wash or a gradient has none."""
    drawn = shapes.astype(np.int16)
    out = np.zeros(drawn.shape[:2], dtype=bool)
    out[:, 1:-1] |= np.abs(drawn[:, 2:] - drawn[:, :-2]).max(axis=2) > 24
    out[1:-1, :] |= np.abs(drawn[2:] - drawn[:-2]).max(axis=2) > 24
    return out


def by_eye(drawn, words: list[Word], where) -> list[str]:
    """What a person should look at, of words that can all be read: a line drawn through them,
    and two lines of words that nearly touch."""
    notes, words, scale = [], [w for w in words if not w.shadow], drawn.scale
    if close := _close(words):
        page, tightest = next(w.page for w in words if w.seen == min(close, key=lambda found: found[2])[1]), min(close, key=lambda found: found[2])
        notes.append(f"On {where(page)} \u201c{tightest[1]}\u201d stands {tightest[2]:.0f} pixels under \u201c{tightest[0]}\u201d, from the ink of one to the ink of the other: they nearly touch. "
                     "Look at it. A block's room is measured from the line the letters stand on, so the tail of a y or a g takes from it: give the upper line more room under it, and try a title with a tail and a long one.")
    for page, picture in enumerate(drawn.shapes):
        full, ground, edges = np.asarray(drawn.pages[page]), np.asarray(drawn.grounds[page]), _edges(np.asarray(picture))
        if seen := [w.seen for w in words if w.page == page and _crossed(w, full, ground, edges, scale)]:
            notes.append(f"A line, or the edge of a shape, that the design draws runs through {_named(seen)} on {where(page)}, or touches {'it' if len(set(seen)) == 1 else 'them'}. "
                         "Look at it. Unless it is meant, move the line or the words. (A line inside a picture is not measured: look for that yourself.)")
    return notes


def church_fonts(folders: list) -> tuple[set, list[str], list[str]]:
    """The names a font the church may draw with has in a PDF, the families, and what is
    wrong with the files: the kit's own fonts, and the church's in design/fonts/."""
    from fontTools.ttLib import TTFont

    import typst

    from .engine import steady

    names, families, wrong = set(), [], []
    folders = [Path(f) for f in folders if Path(f).is_dir()]
    if folders:
        for info in steady(lambda: typst.Fonts(include_system_fonts=False, include_embedded_fonts=False, font_paths=[str(f) for f in folders]).fonts()):
            names.add(fold(info.family))
            if info.family not in families:
                families.append(info.family)
    for path in sorted(p for folder in folders for p in folder.glob("*")):
        if path.suffix.lower() not in (".ttf", ".otf"):
            continue
        try:
            font = TTFont(str(path), lazy=True)
        except Exception:
            wrong.append(f"design/fonts/{path.name} is not a font that can be read.")
            continue
        for number in (1, 4, 6, 16):
            if name := font["name"].getDebugName(number):
                names.add(fold(name))
        if "fvar" in font:
            wrong.append(f"design/fonts/{path.name} is a variable font (one file for every weight). Only its plain weight can be drawn, so bold words will be faked or missing. "
                         "Put the font's separate files there instead: one for regular, one for bold (the `static` folder, where the font comes from Google Fonts). "
                         "docs/design-language.md, \"Fonts\", says where a Google font's separate files are.")
    return names, families, wrong


def _broken(stream: str, needle: str, cursor: int) -> list:
    """Where words that run over from one page to the next are: in two parts, with no more
    between them than the foot of one page and the head of the next."""
    low, high = 1, len(needle) - 1
    while low < high:  # the longest beginning that is there
        middle = (low + high + 1) // 2
        low, high = (middle, high) if stream.find(needle[:middle], cursor) >= 0 or stream.find(needle[:middle]) >= 0 else (low, middle - 1)
    at = stream.find(needle[:low], cursor)
    at = at if at >= 0 else stream.find(needle[:low])
    if at < 0 or low < 8:
        return []
    rest = stream.find(needle[low:], at + low)
    return [(at, at + low), (rest, rest + len(needle) - low)] if 0 <= rest - (at + low) <= 120 else []


def _named(words: list[str], most: int = 6) -> str:
    seen = list(dict.fromkeys(words))
    return ", ".join(f"\u201c{w}\u201d" for w in seen[:most]) + (f" and {len(seen) - most} more" if len(seen) > most else "")


def _short(text: str, most: int = 60) -> str:
    text = " ".join(text.split())
    return text if len(text) <= most else text[:most - 1].rstrip() + "\u2026"


def check(drawn, rules: dict, fonts: list, approved: set | None = None, own: list | None = None) -> dict:
    """Everything wrong with what was drawn. `fonts` are the folders of the fonts it may be
    drawn in. `approved` is the words the church said yes to that are not the week's data:
    given, any other word is a fault."""
    if drawn.item == "clip":
        from . import clips

        return clips.check(drawn, rules, approved)
    checks = rules["checks"]
    item = drawn.item
    page_name = {"card": "the card", "slides": "slide {n}", "bulletin": "page {n}"}[item]
    where = lambda page: page_name.format(n=page + 1)
    faults: list[str] = []
    lost: list[str] = []  # what the week must show and is not there, whole and as it is spelled
    notes: list[str] = list(drawn.notes)
    got = read(drawn.pdf)
    words = got.words
    scale = drawn.scale
    for text in drawn.told:
        faults.append(f"Typst warned: {text}")

    if item == "bulletin" and drawn.pages:  # a page with nothing on it is no fault, and nobody means one
        count: dict = {}
        for w in words:
            count[w.page] = count.get(w.page, 0) + 1
        empty, ruled = [], []
        for n, page in enumerate(drawn.pages):
            if count.get(n, 0) > 3:  # a page's number alone is not something to read
                continue
            spread = float(np.asarray(page.convert("L").resize((64, 64))).std())
            (empty if spread < 0.8 else ruled if spread < 6 else []).append(n + 1)  # a picture that fills a page is neither
        pages = lambda held: ("page " if len(held) == 1 else "pages ") + ", ".join(map(str, held))
        if empty:
            notes.append(f"{pages(empty).capitalize()} of {len(drawn.pages)} {'is' if len(empty) == 1 else 'are'} empty. A folded sheet has its pages in fours, and this service does not fill them: "
                         "docs/bulletin.md, \"When pages come out empty\", has what to do (a smaller fold or paper, the notes on one page, something of the week's).")
        if len(ruled) > 1 or ruled and len(drawn.pages) <= 4 and len(ruled) * 2 >= len(drawn.pages):
            notes.append(f"{pages(ruled).capitalize()} of {len(drawn.pages)} {'has' if len(ruled) == 1 else 'have'} nothing but lines to write on: the notes fill what the service leaves. "
                         "docs/bulletin.md, \"When pages come out empty\", has what to do.")

    # The right number of pages, of the right size.
    if item != "bulletin":
        if any(abs(w - 1920) > 1 or abs(h - 1080) > 1 for w, h in got.sizes):
            faults.append("It is not 1920 by 1080. Begin the template with `#show: screen` and do not set the page's size.")
        if item == "card" and len(got.sizes) != 1:
            faults.append(f"A card is one picture, and this drew {len(got.sizes)} pages: something is too large for the page and ran on to the next.")

    # Fonts: every letter in one of the church's own.
    names, families, wrong = church_fonts(fonts)
    faults += wrong
    strangers: dict = {}
    for word in words:
        for font in word.fonts:
            if not any(fold(font) == n or fold(font).startswith(n) or n.startswith(fold(font)) for n in names):
                strangers.setdefault(font, []).append(word.seen)
    for font, seen in strangers.items():
        faults.append(f"{_named(seen)} {'was' if len(set(seen)) == 1 else 'were'} drawn in {font}, which is not one of the church's fonts ({', '.join(families) or 'design/fonts/ is empty'}). "
                      "Either the template names a font that is not in design/fonts/ (`uv run kit design fonts` lists them as they must be written), or the church's font lacks some of these letters: "
                      "then use a font that has them, for those words or for all.")

    # Everything that must be there is there, spelled as given, and large enough.
    cursor = 0
    placed: list[tuple[dict, list[tuple[int, int]]]] = []  # each must, with the runs of the stream it was found at
    for must in drawn.must:
        needle = fold(must["text"])
        if not needle:
            continue
        least = checks.get(must["role"], checks["small"])
        every, at = [], got.stream.find(needle)
        while at >= 0:
            every.append(at)
            at = got.stream.find(needle, at + 1)
        size_at = lambda a: min(words[n].size for n in {got.owner[i] for i in range(a, a + len(needle))})
        after = [a for a in every if a >= cursor] or every
        at = next((a for a in after if size_at(a) >= least - 0.01), after[0] if after else -1)  # a song's title may be its first line: the line is the one set large
        runs = [(at, at + len(needle))] if at >= 0 else []
        if not runs and len(pieces := [fold(p) for p in must.get("pieces") or [] if fold(p)]) > 1:
            start = cursor
            for piece in pieces:
                found = got.stream.find(piece, start)
                if found < 0:
                    found = got.stream.find(piece)
                if found < 0:
                    runs = []
                    break
                runs.append((found, found + len(piece)))
                start = found + len(piece)
        if not runs and must.get("breaks"):
            runs = _broken(got.stream, needle, cursor)
        if not runs:
            bare = lambda s: "".join(c for c in unicodedata.normalize("NFKD", s) if c.isalnum() and not unicodedata.combining(c))
            if bare(needle) in bare(got.stream):
                lost.append(must["text"])
                faults.append(f"{must['what'].capitalize()}, \u201c{_short(must['text'])}\u201d, is there with letters changed: an accent or a mark is lost. Look at the fault about fonts.")
            elif must.get("pieces"):
                lost.append(must["text"])
                faults.append(f"{must['what'].capitalize()} are not whole: \u201c{_short(must['text'])}\u201d is missing, or is cut where no sentence ends.")
            else:
                lost.append(must["text"])
                faults.append(f"{must['what'].capitalize()} is missing, or not as it is spelled: \u201c{_short(must['text'])}\u201d. Everything in the week's data that the item must show has to be drawn, whole.")
            continue
        cursor = runs[-1][1]
        placed.append((must, runs))
        its = [words[n] for n in dict.fromkeys(got.owner[i] for a, b in runs for i in range(a, b))]
        small = min(w.size for w in its)
        if small < least - 0.01:
            unit = "points" if item == "bulletin" else "pixels"
            faults.append(f"{must['what'].capitalize()}, \u201c{_short(must['text'], 40)}\u201d, is {small:g} {unit} on {where(its[0].page)}, and the least that can be read is {least:g}.")

    faults = _once(faults)

    # Songs and readings, cut only where they may be.
    by_page: dict = {}
    for must, runs in placed:
        its = list(dict.fromkeys(got.owner[i] for a, b in runs for i in range(a, b)))
        pages = sorted({words[n].page for n in its})
        if must.get("kind") == "sung":
            if len(pages) > 1:
                faults.append(f"A sung line is cut between {where(pages[0])} and {where(pages[-1])}: \u201c{_short(must['text'])}\u201d.")
            by_page.setdefault((pages[0], must["group"]), []).append(must)
            rows = list(dict.fromkeys(words[n].row for n in its))
            if item == "slides" and len(rows) > checks.get("rows", 2):
                faults.append(f"One sung line takes {len(rows)} rows on {where(pages[0])}: \u201c{_short(must['text'])}\u201d. Smaller type or more room for the words would keep a line to {checks.get('rows', 2)}.")
            elif item == "slides" and len(rows) > 1 and len(its) >= 4 and sum(1 for n in its if words[n].row == rows[-1]) == 1:
                notes.append(f"On {where(pages[0])} the line \u201c{_short(must['text'])}\u201d leaves its last word alone on a row.")
        elif len(runs) == 1 and len(pages) > 1 and item == "slides":
            faults.append(f"{must['what'].capitalize()} run from {where(pages[0])} to {where(pages[-1])} with no cut the kit made: \u201c{_short(must['text'])}\u201d.")
    if item == "slides":
        for (page, _group), found in by_page.items():
            if len(found) == 1 and found[0]["of"] >= 3:
                faults.append(f"{where(page).capitalize()} has one sung line by itself, \u201c{_short(found[0]['text'])}\u201d, of a verse of {found[0]['of']}. The words have too little room: give them more, or make them smaller.")
    else:
        groups: dict = {}
        for (page, group), found in by_page.items():
            groups.setdefault(group, []).append((page, found[0]))
        # A verse printed twice (a chorus) is in the stream twice: only a verse found on two pages running is cut.
        for group, found in groups.items():
            pages = sorted(p for p, _ in found)
            if len(pages) > 1 and item == "bulletin" and pages[-1] - pages[0] == 1 and sum(len(v) for (p, g), v in by_page.items() if g == group) <= found[0][1]["of"]:
                faults.append(f"A verse is cut between {where(pages[0])} and {where(pages[-1])}: \u201c{_short(found[0][1]['text'])}\u201d. Keep each verse whole: block(breakable: false).")

    # What everyone says is marked off from what one person says.
    looks: dict = {}
    for must, runs in placed:
        if must.get("kind") == "said" and "everyone" in must:
            its = [words[got.owner[i]] for a, b in runs for i in range(a, b)]
            looks.setdefault(must["group"], {}).setdefault(must["everyone"], set()).update((frozenset(w.fonts), w.colour[:3]) for w in its)
    for group, both in looks.items():
        if True in both and False in both and both[True] & both[False]:
            label = next(m["what"] for m, _ in placed if m.get("group") == group and m.get("kind") == "said")
            faults.append(f"In {label}, what everyone says looks the same as what one person says: the same font, weight and colour. Mark it off (bold, or another colour).")
            break

    # Nothing that must never be shown.
    for text in drawn.data.get("never") or []:
        if fold(text) and fold(text) in got.stream:
            faults.append(f"A note for those who serve is shown: \u201c{_short(text)}\u201d. Notes are never drawn.")

    # Nothing cut off at an edge, and no words over other words.
    edge = checks["edge"]
    over: dict = {}
    for word in words:
        width, height = got.sizes[word.page]
        if word.box[0] < edge - 0.5 or word.box[1] < edge - 0.5 or word.box[2] > width - edge + 0.5 or word.box[3] > height - edge + 0.5:
            over.setdefault(word.page, []).append(word.seen)
    unit = "points" if item == "bulletin" else "pixels"
    for page, seen in over.items():
        gone = any(w.page == page and (w.box[2] > got.sizes[page][0] or w.box[3] > got.sizes[page][1] or w.box[0] < 0 or w.box[1] < 0) for w in words)
        faults.append(f"On {where(page)}, {_named(seen)} {'run off the edge' if gone else f'come nearer the edge than {edge} {unit}'}. "
                      + ("The words are too many or too large for their place: " if item != "bulletin" else "")
                      + ("use fit() for words whose length changes, or give them less room than the whole width." if item != "bulletin" else "Widen the margin."))
    clash: dict = {}
    for page in range(len(got.sizes)):
        here = [w for w in words if w.page == page and not w.shadow]
        for a, one in enumerate(here):
            for two in here[a + 1:]:
                wide = min(one.box[2], two.box[2]) - max(one.box[0], two.box[0])
                tall = min(one.box[3], two.box[3]) - max(one.box[1], two.box[1])
                if wide > 0 and tall > 0 and wide * tall > 0.25 * min((w.box[2] - w.box[0]) * (w.box[3] - w.box[1]) for w in (one, two)):
                    if not (one.text == two.text and abs(one.size - two.size) < 0.5):
                        clash.setdefault(page, []).append(f"{one.seen} / {two.seen}")
    for page, seen in clash.items():
        faults.append(f"On {where(page)} words are drawn over other words: {_named(seen, 4)}. Something grew into the place of something else: put them in one block, one under the other, "
                      "so that what grows pushes the rest along, or use fit().")

    # Words that are not the week's data: shown to the church at its yes, and none after it.
    known = set()

    def gather(value) -> None:
        if isinstance(value, dict):
            for key, inner in value.items():
                if key not in ("design", "fonts", "letters", "plain"):
                    gather(inner)
        elif isinstance(value, list):
            for inner in value:
                gather(inner)
        elif isinstance(value, str):
            known.update(words_of(value))

    gather(drawn.data)
    standing: list[str] = []
    for word in words:
        if word.text in known or word.text.isdigit() or _made_of(word.text, known):
            continue
        word.from_data = False
        if not word.shadow:
            standing.append(word.seen.strip(JOINS))
    if own is not None:
        standing = list(own)
        for word in words:
            word.from_data = fold(word.seen) not in {fold(w) for w in own}
    if approved is not None:
        new = [w for w in standing if fold(w) not in approved]
        if new:
            faults.append(f"Words are drawn that are not in this week's data and were not there when the church said yes: {_named(new, 10)}.")

    if standing and (code := _code_as_words(drawn.pdf)):  # said first, since what else is wrong comes of it
        said = f"The template's own code is drawn as words (\u201c{code}\u201d): a # is missing in front of it, where it stands outside of any other code."
        faults.insert(0, said) if faults else notes.append(said)

    # Small, or lost against what is behind them.
    tiny: dict = {}
    for word in words:
        if word.size < checks["small"] - 0.01 and not word.shadow:
            tiny.setdefault(word.page, []).append(word.seen)
    for page, seen in tiny.items():
        faults.append(f"On {where(page)}, {_named(seen)} {'is' if len(set(seen)) == 1 else 'are'} smaller than {checks['small']:g} {unit}, the least that can be read.")
    for how in ("upside down", "mirrored"):
        if seen := [w.seen for w in words if w.turned == how and not w.shadow]:
            faults.append(f"{_named(seen)} {'is' if len(set(seen)) == 1 else 'are'} drawn {how}. Words are drawn the way they are read.")
    weak: dict = {}
    cut: dict = {}
    for page in range(len(got.sizes) if drawn.pages else 0):  # with no pictures (a week tried before it is made), the words alone are checked
        full, ground = np.asarray(drawn.pages[page]), np.asarray(drawn.grounds[page])
        others = np.zeros(full.shape[:2], dtype=np.int32)
        for n, word in enumerate(words):
            if word.page == page and not word.shadow:
                others[max(0, int(word.box[1] * scale)):int(word.box[3] * scale) + 1, max(0, int(word.box[0] * scale)):int(word.box[2] * scale) + 1] = n + 1
        for n, word in enumerate(words):
            if word.page != page or word.shadow:
                continue
            need = checks["contrast_large"] if word.size * (1 if item != "bulletin" else 4) >= 72 else checks["contrast"]
            found = contrast(word, full, ground, scale, others, n + 1)
            if found is not None and (part := _whole(word, full, ground, scale)) < 1.0:
                cut.setdefault(page, []).append((word.seen, part))
            if found is None:
                weak.setdefault(page, []).append((word.seen, 1.0, need))
            elif found[0] < need:
                weak.setdefault(page, []).append((word.seen, found[0], need))
    if item == "card":
        notes += by_eye(drawn, words, where)  # no fault: it may be meant, and every word can be read
    for page, seen in cut.items():
        faults.append(f"On {where(page)}, {_named([s[0] for s in seen])} {'is' if len(seen) == 1 else 'are'} cut off: only a part of each is drawn (about {min(s[1] for s in seen):.0%} of “{min(seen, key=lambda s: s[1])[0]}”). "
                      "Something clips it, or lies over it: a box that is too small with `clip: true`, or a shape drawn after the words. Give the words room (fit()), or take the clip away.")
    for page, seen in weak.items():
        worst = min(seen, key=lambda s: s[1])
        faults.append(f"On {where(page)}, {_named([s[0] for s in seen])} cannot be read surely against what is behind: {worst[1]:.1f} to 1 at \u201c{worst[0]}\u201d, and it needs {worst[2]:g} to 1 "
                      "all round each word. Darken or lighten what is behind the words (a panel, a wash over the picture), change their colour, or move them.")
    return {"faults": _once(faults), "notes": _once(notes), "standing": list(dict.fromkeys(standing)), "read": got, "pages": len(got.sizes), "lost": _once(lost)}


CODE = re.compile(r"\b(?:place|text|block|rect|line|circle|image|path|polygon|curve|ellipse|stack|grid|align|fit)\([^()]{0,120}?(?:\w:\s|\w \+ \w)")


def _code_as_words(pdf: bytes) -> str:
    """The beginning of a piece of the template that is drawn as words: a call as Typst writes it, with a named
    value in it, which no church's sentence is. "" when there is none."""
    with PDFIUM:
        doc = pypdfium2.PdfDocument(pdf)
        words = " ".join(" ".join(page.get_textpage().get_text_range() for page in doc).split())
    found = CODE.search(words)
    return found[0][:40] if found else ""


def _made_of(text: str, known: set) -> bool:
    """Two of the week's words drawn so close that they read as one."""
    if len(text) < 4:
        return False
    ok = [True] + [False] * len(text)
    for end in range(1, len(text) + 1):
        ok[end] = any(ok[begin] and text[begin:end] in known for begin in range(max(0, end - 30), end))
    return ok[-1]


def _once(lines: list[str]) -> list[str]:
    return list(dict.fromkeys(lines))


def _root(joined: dict, kind):
    while joined[kind] != kind:
        kind = joined[kind]
    return kind


def worst_places(shown: list, rules: dict) -> list[str]:
    """Across the samples: each kind of words measured over the brightest and the darkest
    part of everywhere words of that kind are drawn, on the same background. A sample puts
    a word where its week happens to; another week puts one like it somewhere else on the
    same slide, and it has to be readable there too. So a design is refused for it on the
    day it is made, and not on a Sunday. `shown` is what was drawn of each sample."""
    checks = rules["checks"]
    joined: dict = {}
    areas: dict = {}  # (the background, the kind of words) -> where they are drawn, on which background, and one of them
    for s in shown:
        drawn, got = getattr(s, "drawn", None), getattr(s, "read", None)
        if drawn is None or got is None or not drawn.grounds or drawn.item in ("card", "clip"):
            continue  # a card is one picture: its samples are drawn over the lightest and the darkest picture instead
        item = drawn.item
        for page, ground in enumerate(drawn.grounds):
            words = [w for w in got.words if w.page == page and not w.shadow and len(w.colour) > 3 and w.colour[3] >= 250]
            if not words:
                continue
            small = np.asarray(ground.convert("RGB").resize((480, round(480 * ground.height / ground.width))))
            if int(small.max()) - int(small.min()) < 24:
                continue  # one colour behind everything: each word was measured where it stands, and that is everywhere
            behind = (ground.size, (small // 8).tobytes())
            by = small.shape[1] / (ground.width / drawn.scale)  # points to this small picture
            kind_of = lambda word: (behind, tuple(int(c) for c in word.colour[:3]), round(word.size))
            for word in words:
                held = areas.setdefault(kind_of(word), {"mask": np.zeros(small.shape[:2], dtype=bool), "ground": small, "word": word.seen, "sample": s.name, "page": page, "item": item})
                held["mask"][max(0, int(word.box[1] * by)):int(word.box[3] * by) + 1, max(0, int(word.box[0] * by)):int(word.box[2] * by) + 1] = True
            for a, one in enumerate(words):  # words set in one line with others (a verse's number in a reading) may stand wherever those do
                for two in words[a + 1:]:
                    if kind_of(one) == kind_of(two):
                        continue
                    reach = min(one.size, two.size)
                    level = min(one.box[3], two.box[3]) - max(one.box[1], two.box[1]) > 0.25 * reach  # on one line, as a raised number is
                    near = -0.2 * reach < max(one.box[0], two.box[0]) - min(one.box[2], two.box[2]) < 0.7 * reach  # and a space apart
                    if level and near:
                        for kind in (kind_of(one), kind_of(two)):
                            joined.setdefault(kind, kind)
                        joined[_root(joined, kind_of(one))] = _root(joined, kind_of(two))
    whole: dict = {}  # the kinds that are set in one line together, and all the room they take
    for kind, held in areas.items():
        root = _root(joined, kind) if kind in joined else kind
        whole[root] = whole[root] | held["mask"] if root in whole else held["mask"].copy()
    found: dict = {}  # each kind of words once, at its worst
    for kind, held in areas.items():
        _, colour, size = kind
        lum = _luminance(held["ground"][whole[_root(joined, kind) if kind in joined else kind]].astype(np.float64))
        ink = float(_luminance(np.array(colour, dtype=np.float64)[None, :])[0])
        need = checks["contrast_large"] if size * (1 if held["item"] != "bulletin" else 4) >= 72 else checks["contrast"]
        ends = {"brightest": float(lum.max()), "darkest": float(lum.min())}  # the picture is small already: a dot of it is a patch a small word could stand on
        ratios = {name: (max(at, ink) + 0.05) / (min(at, ink) + 0.05) for name, at in ends.items()}
        which = min(ratios, key=ratios.get)
        if ratios[which] < need - 0.005 and ratios[which] < found.get((colour, size), (99,))[0]:
            with_them = sorted({(k[1], k[2]) for k in areas if k in joined and kind in joined and _root(joined, k) == _root(joined, kind) and k != kind})
            found[(colour, size)] = (ratios[which], which, need, held, with_them)
    faults = []
    for (colour, size), (ratio, which, need, held, with_them) in found.items():
        thing = {"slides": "slide", "bulletin": "page"}[held["item"]]
        unit = "pixels" if held["item"] != "bulletin" else "points"
        faults.append(f"Words like \u201c{held['word']}\u201d ({'#%02x%02x%02x' % colour}, {size} {unit}; see {thing} {held['page'] + 1} of \u201c{held['sample']}\u201d) are {ratio:.{1 if round(ratio, 1) < need else 2}f} to 1 "
                      f"over the {which} part of where words of that kind are drawn on that background, and they need {need:g} to 1. In these samples they may miss that part; "
                      "another week's words will not. Make the background even behind the words (a panel, a darker wash), change that colour, or keep those words to a part where they can be read."
                      + ((" What was measured: these words stand in a line with words of " + " and ".join(f"{'#%02x%02x%02x' % c}, {n} {unit}" for c, n in with_them[:3])
                          + ", so they were measured over all the room words of that colour and size take on this background. Words that only look the same and stand somewhere else "
                          "(a heading on a ribbon, in the size and colour of the verse) are counted with them: give those another size, and the two kinds are told apart.") if with_them else ""))
    return _once(faults)


def labels_alone(reads: dict) -> list[str]:
    """Across the samples: words of the template's own that stand beside a piece of the data
    in one sample, and stand there alone in another, where the piece is missing. ("with",
    and no speaker.)"""
    beside: dict = {}
    alone: dict = {}
    for sample, got in reads.items():
        for row in got.rows:
            run: list[int] = []
            for place, n in enumerate([*row, None]):
                word = got.words[n] if n is not None else None
                if word is not None and not word.from_data and not word.shadow:
                    run.append(place)
                    continue
                if run:
                    said = " ".join(got.words[row[p]].seen for p in run)
                    left = run[0] > 0 and got.words[row[run[0] - 1]].from_data
                    right = word is not None and word.from_data
                    (beside if left or right else alone).setdefault(said.casefold(), (sample, said))
                run = []
    return [f"In the sample \u201c{alone[key][0]}\u201d the words \u201c{alone[key][1]}\u201d stand by themselves; in \u201c{beside[key][0]}\u201d they go with a piece of the week's data. "
            "When a piece is not there, its label goes too: draw both inside `if has(...)`."
            for key in alone if key in beside]
