"""What a block writes on: rows of words in the looks of a design, and how rows become pages.

A block (blocks/<name>.py, or custom/blocks/<name>.py) says what is printed, by calling the
methods of a `Page`: `heading`, `section`, `item`, `spoken`, `sung`, `paragraph` and the
rest. How each of them looks is the design's (designs/<name>.toml): a block never names a
font, a size or a colour, so it is right in every design.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image
from reportlab.pdfbase import pdfmetrics


@dataclass(frozen=True)
class Look:
    """How one sort of words is printed. Sizes are in points once a page has one."""
    font: str
    size: float
    colour: str = "#000000"
    track: float = 0  # space added after each letter
    rise: float = 0
    upper: bool = False
    align: str = "left"
    before: float = 0

    def wide(self, text: str) -> float:
        return pdfmetrics.stringWidth(text, self.font, self.size) + self.track * len(text)


@dataclass
class Row:
    """One printed row: pieces of words and marks at their places, and what it asks of the page."""
    pieces: list = field(default_factory=list)  # (x, look, text)
    height: float = 0
    before: float = 0  # white space above, left out at the top of a page
    keep: bool = False  # stays on the page of the row after it
    whole: bool = False  # stays with the row after it too, unless that is more than a page
    marks: list = field(default_factory=list)  # (kind, x, down from the row's top, width, height, colour)
    picture: tuple | None = None  # (path, x, width, height)
    grow: bool = False  # as many of these as the page has room for


@dataclass
class Segment:
    """Rows that follow one another. A new segment begins a new page."""
    rows: list = field(default_factory=list)
    place: str = "next"  # "next", or "back": the last page of all
    down: float = 0  # a page by itself: how far down its empty space the words begin, from 0 to 1
    frame: bool = False  # a page the design may put a frame or a band on
    number: bool = True


class Page:
    """One try at laying the bulletin out, at one width and one size of type."""

    def __init__(self, design: dict, fonts: dict, width: float, size: float, leading: float):
        self.design, self.fonts, self.width, self.size, self.leading = design, fonts, width, size, leading
        self.segments: list[Segment] = [Segment()]
        self.column = width * design["item"]["column"] if design["item"]["layout"] == "column" else 0
        self._looks: dict[str, Look] = {}

    @property
    def rows(self) -> list[Row]:
        return self.segments[-1].rows

    # Looks -----------------------------------------------------------------------------

    def look(self, name: str) -> Look:
        """A look of the design by its name, at this page's size."""
        if name not in self._looks:
            said = self.design["looks"].get(name) or self.design["looks"]["text"]
            size = self.size * said.get("size", 1)
            self._looks[name] = Look(self.fonts[said.get("font", "plain")], size, self.design["colours"][said.get("colour", "text")], size * said.get("track", 0),
                                     self.size * said.get("rise", 0), said.get("upper", False), said.get("align", "left"), self.size * said.get("before", 0))
        return self._looks[name]

    # Rows ------------------------------------------------------------------------------

    def flow(self, runs: list[tuple[str, str]], x: float = 0, width: float | None = None, before: float | None = None, hang: float = 0, align: str = "") -> list[Row]:
        """Runs of (text, look) broken into rows. A line break in the text is kept."""
        width = self.width - x if width is None else width
        rows, current, at = [], [], 0.0
        first = self.look(runs[0][1])
        align = align or first.align

        def end() -> None:
            nonlocal current, at
            while current and not current[-1][2].strip():
                at -= current[-1][1].wide(current[-1][2])
                current.pop()
            spare = width - at + (current[-1][1].track if current else 0)
            shift = x + {"left": 0, "centre": spare / 2, "right": spare}[align]
            tall = max((look.size for _, look, _ in current), default=first.size) * self.leading
            rows.append(Row([(px + shift, look, text) for px, look, text in current], tall))
            current, at = [], hang

        for text, name in runs:
            look = self.look(name)
            for token in re.findall(r"\n|[ \t]+|[^ \t\n]+", text.upper() if look.upper else text):
                if token == "\n":
                    end()
                    at = 0.0
                    continue
                wide = look.wide(token)
                if token.strip() and at + wide > width and at > hang:
                    number = current.pop() if current and current[-1][1].rise else None  # a verse's number goes with its first word
                    if number:
                        at = number[0]
                    if current:
                        end()
                    if number:
                        current.append((at, *number[1:]))
                        at += number[1].wide(number[2])
                while at + wide > width and len(token) > 1:  # one word wider than the column
                    cut = max(next((n for n in range(len(token), 0, -1) if at + look.wide(token[:n]) <= width), 1), 1)
                    current.append((at, look, token[:cut]))
                    end()
                    token = token[cut:]
                    wide = look.wide(token)
                if token.strip() or current:
                    current.append((at, look, token))
                    at += wide
        end()
        rows[0].before = first.before if before is None else before
        return rows

    def add(self, rows: list[Row], keep_next: bool = False) -> list[Row]:
        """Rows that belong together: a short run is never split, and a long one leaves at
        least two rows on each page."""
        for n, row in enumerate(rows[:-1]):
            row.keep = row.keep or len(rows) <= 4 or n == 0 or n == len(rows) - 2
        rows[-1].keep = keep_next
        self.rows.extend(rows)
        return rows

    # What a block writes -----------------------------------------------------------------

    def new_page(self, place: str = "next", down: float = 0, frame: bool = False, number: bool = True) -> None:
        """What follows begins a page: the next one, or the "back" one."""
        if not self.rows:
            self.segments.pop()
        self.segments.append(Segment(place=place, down=down, frame=frame, number=number))

    def line(self, text: str, look: str = "text", keep_next: bool = False, before: float | None = None, x: float = 0) -> None:
        """Words in one of the design's looks, over the page's whole width."""
        if text.strip():
            self.add(self.flow([(text.strip(), look)], x=x, before=None if before is None else before * self.size), keep_next)

    def heading(self, text: str) -> None:
        """The heading of a block: "Welcome", "Notes"."""
        if text:
            self._ruled(self.flow([(text, "heading")]), "heading")

    def section(self, text: str, detail: str = "") -> None:
        """A heading in the order of service, over the lines after it."""
        self._ruled(self.flow([(text, "section"), *([("   " + detail, "detail")] if detail else [])]), "section")

    def _ruled(self, rows: list[Row], name: str) -> None:
        rule, colour = self.design["rules"].get(name, "none"), self.design["colours"]["rule"]
        first, last, look = rows[0], rows[-1], self.look(name)
        weight = self.design["rules"].get("weight", 0.6)
        if rule in ("above", "both"):
            first.marks.append(("line", 0, -look.size * 0.35, self.width, weight, colour))
        if rule in ("under", "both"):
            last.marks.append(("line", 0, last.height + look.size * 0.1, self.width, weight, colour))
            last.height += look.size * 0.35
        if rule == "sides":  # a line at each side of the words
            for row in rows:
                left, right = row.pieces[0][0], row.pieces[-1][0] + row.pieces[-1][1].wide(row.pieces[-1][2])
                gap, y = look.size * 0.9, look.size * 0.72
                if left > gap * 2:
                    row.marks += [("line", 0, y, left - gap, weight, colour), ("line", right + gap, y, self.width - right - gap, weight, colour)]
        if rule == "bar":  # a short thick bar over the words
            first.marks.append(("box", 0, -look.size * 0.5, look.size * 2.2, look.size * 0.2, colour))
        self.add(rows, keep_next=True)

    def ornament(self, share: float = 0.3) -> None:
        """The design's small rule between two things, in the middle or at the left."""
        wide, size, colour = self.width * share, self.size, self.design["colours"]["rule"]
        row = Row([], size * 1.1, size * 0.9, keep=True)
        if self.design["rules"].get("ornament") == "diamond":
            mid, y = self.width / 2, size * 0.55
            row.marks = [("line", mid - wide / 2, y, wide / 2 - size * 0.7, 0.6, colour), ("line", mid + size * 0.7, y, wide / 2 - size * 0.7, 0.6, colour),
                         ("diamond", mid, y, size * 0.32, size * 0.32, colour)]
        elif self.design["rules"].get("ornament") == "bar":
            row.marks = [("box", 0, size * 0.3, size * 4, size * 0.32, colour)]
        else:
            row.marks = [("line", (self.width - wide) / 2, size * 0.55, wide, 0.6, colour)]
        self.rows.append(row)

    def item(self, label: str, detail: str = "", note: str = "", beside: str = "", more: bool = False) -> None:
        """A line of the order: what it is, what stands beside it (a song's title, a
        passage), a small word after the label, such as "(stand)", and what is said of the
        detail: where it is in the hymnal, who preaches. `more` says that its words come next."""
        left = [(label, "label"), *([("  " + note, "note")] if note else [])]
        right = [*([(detail, "detail")] if detail else []), *([(("\n" if self.column else "   ") * bool(detail) + beside, "beside")] if beside else [])]
        before = self.look("label").before
        self._beside = 0
        if self.column:
            rows = self.flow(left, width=self.column - self.size, before=before)
            for n, row in enumerate(self.flow(right, x=self.column, before=0) if right else []):  # the first line of both stands on one height
                if n < len(rows):
                    rows[n].pieces += row.pieces
                    rows[n].height = max(rows[n].height, row.height)
                else:
                    rows.append(row)
            self._beside = len(rows) if not right else 0
            self.add(rows, keep_next=more)
            return
        rows = self.flow(left, before=before)
        wide = sum(self.look(name).wide(text) for text, name in right)
        used = rows[0].pieces[-1][0] + rows[0].pieces[-1][1].wide(rows[0].pieces[-1][2]) if rows[0].pieces else 0
        if right and len(rows) == 1 and used + wide + self.size * 2 <= self.width:
            at = self.width - wide
            for text, name in right:
                rows[0].pieces.append((at, self.look(name), text))
                at += self.look(name).wide(text)
            if self.design["item"].get("dots"):
                rows[0].marks.append(("dots", used + self.size * 0.6, self.look("label").size * 0.93, self.width - wide - used - self.size * 1.2, 0, self.design["colours"]["quiet"]))
        elif right:
            rows += self.flow(right, x=self.size * 1.5, before=0)
        self.add(rows, keep_next=more)

    def _body(self, rows: list[Row]) -> list[Row]:
        """The first words under a label that has a column of its own begin beside it, and
        not below it."""
        free = getattr(self, "_beside", 0)
        if not self.column or not free:
            return rows
        for n, row in enumerate(self.rows[-free:]):
            if n >= len(rows):
                self._beside = free - n
                return []
            row.pieces += rows[n].pieces
            row.marks += rows[n].marks
            row.height = max(row.height, rows[n].height)
            row.before = max(row.before, rows[n].before)
            row.keep, row.whole = True, rows[n].whole
        self._beside = 0
        return rows[free:]

    def direction(self, text: str, x: float = 0) -> None:
        """What the people are asked to do: "All bow"."""
        self._put(self.flow([(text, "direction")], x=self.column + x))

    def _put(self, rows: list[Row], keep_next: bool = False) -> None:
        if left := self._body(rows):
            self.add(left, keep_next)
        elif keep_next:
            self.rows[-1].keep = True
        else:
            self.rows[-1].keep = False

    def spoken(self, words: list[dict], together: bool = False) -> None:
        """What is said, in parts: each voice is named, and what everyone says stands out.
        `together` keeps the whole of it on one page, when it fits on one."""
        from kit import services

        begin, voices = len(self.rows), [services.who(p) for p in words]
        who, room = self.look("who"), self.width - self.column
        gutter = min(max((who.wide(v) for v in voices), default=0) + self.size * 0.9, room * 0.26) if any(voices) else 0
        n = 0
        while n < len(words):  # verses that one voice reads run on in one paragraph
            if words[n].get("direction"):
                self.direction(words[n]["direction"], gutter)
                n += 1
                continue
            last = n + 1
            while last < len(words) and words[last].get("verse") and words[last - 1].get("verse") and voices[last] == voices[n]:
                last += 1
            style, runs = "people" if services.peoples(words[n]) else "text", []
            for part in words[n:last]:
                if part.get("verse"):
                    runs.append((part["verse"] + "\u00a0", "people-verse" if style == "people" else "verse"))
                runs.append((part["text"].strip() + ("" if part is words[last - 1] else " "), style))
            broken = any("\n" in p["text"].strip() for p in words[n:last])  # said line by line: what runs over is set in
            rows = self.flow(runs, x=self.column + gutter, before=self.size * 0.35, hang=self.size * 0.9 if broken else 0)
            if voices[n] and (n == 0 or voices[n] != voices[n - 1]):
                for k, row in enumerate(self.flow([(voices[n], "who")], x=self.column, width=gutter - self.size * 0.4)):
                    if k < len(rows):
                        rows[k].pieces += row.pieces
                    else:
                        rows.append(row)
            if services.peoples(words[n]):  # what everyone says together is not split over two pages
                for row in rows[:-1]:
                    row.whole = True
            self._put(rows)
            n = last
        if together:
            for row in self.rows[max(begin - 1, 0):-1]:
                row.whole = True

    def sung(self, parts: list[tuple[dict, bool]], name) -> None:
        """A song's parts in the order they are sung; one that comes back is only named."""
        x = self.column + (0 if self.column else self.size * 1.5)
        for part, again in parts:
            called = name(part)
            if again:
                self._put(self.flow([(f"({called})", "again")], x=x, before=self.size * 0.4))
                continue
            if called:
                self._put(self.flow([(called, "part")], x=x, before=self.size * 0.45), keep_next=True)
            self._put(self.flow([("\n".join(part["lines"]), "sung")], x=x, hang=self.size, before=0 if called else self.size * 0.45))

    def small(self, text: str, before: float = 0.4, x: float | None = None) -> None:
        """Small print that belongs to what is above it: whose a song is."""
        if self.rows:
            self.rows[-1].keep = True
        self.add(self.flow([(text, "small")], x=self.column if x is None else x, before=self.size * before))

    def paragraph(self, text: str) -> None:
        """The church's own words: paragraphs with an empty line between, `**bold**` and
        `*italic*`, a line that begins with `- ` in a list, and `# ` for a small heading."""
        for block in re.split(r"\n\s*\n", text.strip()):
            for n, chunk in enumerate(re.split(r"\n(?=\s*[-#] )", block.strip("\n"))):
                chunk = chunk.strip()
                if chunk.startswith("# "):
                    self.line(chunk[2:], "subheading", keep_next=True)
                    continue
                bullet = chunk.startswith("- ")
                runs = []
                for piece in re.split(r"(\*\*[^*\n]+\*\*|\*[^*\n]+\*)", chunk[2:] if bullet else chunk):
                    if piece:
                        strong, soft = piece.startswith("**") and len(piece) > 4, piece.startswith("*") and piece.endswith("*") and len(piece) > 2
                        runs.append((piece.strip("*"), "strong") if strong else (piece[1:-1], "soft") if soft else (piece, "standing"))
                rows = self.flow(runs, x=self.size * 1.1 if bullet else 0, before=self.size * (0.2 if bullet and n else 0.6))
                if bullet:
                    rows[0].pieces.insert(0, (self.size * 0.3, self.look("standing"), "\u2022"))
                self.add(rows)

    def picture(self, path: Path, tall: float = 0, share: float = 0.7, align: str = "", keep_next: bool = False) -> None:
        """A picture, at most `tall` times the size of the type high and `share` of the page wide."""
        with Image.open(path) as image:
            w, h = image.width, image.height
        scale = min(self.width * share / w, (tall * self.size / h) if tall else 1e9)
        w, h = w * scale, h * scale
        align = align or self.look("name").align
        x = {"left": 0, "centre": (self.width - w) / 2, "right": self.width - w}[align]
        self.rows.append(Row(height=h + self.size * 0.6, before=self.size * 0.6, keep=keep_next, picture=(path, x, w, h)))

    def lines_to_write_on(self, count: int = 0) -> None:
        """Ruled lines: so many, or as many as the page has room for."""
        row = lambda: Row(height=self.size * 2.1, marks=[("line", 0, self.size * 2.1, self.width, 0.5, self.design["colours"]["faint"])])
        self.rows.extend([row() for _ in range(count)] if count else [Row(**{**row().__dict__, "grow": True})])

    def space(self, much: float = 1) -> None:
        self.rows.append(Row(height=self.size * much))


# Letters ------------------------------------------------------------------------------------


def writable(value, fonts: dict):
    """What is to be printed, with every letter one the fonts have: an accent they lack is
    left off, and a letter they lack stops the bulletin, with what to do."""
    if isinstance(value, dict):
        return {k: writable(v, fonts) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(writable(v, fonts) for v in value)
    if not isinstance(value, str):
        return value
    faces = [pdfmetrics.getFont(name).face for name in dict.fromkeys(fonts.values())]

    def has(letter: str) -> bool:
        if letter in "\n ":
            return True
        return all(ord(letter) in face.charToGlyph if hasattr(face, "charToGlyph") else _western(letter) for face in faces)

    out = []
    for letter in value.replace("\r\n", "\n").replace("\t", " ").replace("\u00a0", " "):
        if not has(letter):
            plain = "".join(c for c in unicodedata.normalize("NFKD", letter) if not unicodedata.combining(c))
            if not plain or not all(has(c) for c in plain):
                raise SystemExit(f"The bulletin's font cannot print {letter!r}. The design \"classic\" has Greek and Cyrillic letters. For any other, put a font "
                                 "that has it (a .ttf file, and its bold) in resources/make-bulletin/, and name them as `font` and `font_bold` in config/make-bulletin.toml.")
            letter = plain
        out.append(letter)
    return "".join(out)


def _western(letter: str) -> bool:
    try:
        return bool(letter.encode("cp1252"))
    except UnicodeEncodeError:
        return False


# Rows onto pages ------------------------------------------------------------------------------


def paginate(rows: list[Row], height: float) -> list[list[Row]]:
    """Rows onto pages. Rows that must stay together move to the next page together."""
    pages, page, used, n = [], [], 0.0, 0
    split = 0  # rows before this one are in a part longer than a page, which has to be split
    while n < len(rows):
        last = n
        while (rows[last].keep or rows[last].whole) and last + 1 < len(rows):
            last += 1
        if n < split or sum(r.height + r.before for r in rows[n:last + 1]) - rows[n].before > height:
            split = max(split, last + 1)
            last = n
            while rows[last].keep and last + 1 < len(rows):
                last += 1
        group = rows[n:last + 1]
        need = sum(r.height + r.before for r in group) - (0 if page else group[0].before)
        if page and used + need > height + 0.01:
            pages.append(page)
            page, used = [], 0.0
            need -= group[0].before
        if need > height + 0.01:  # more than a page even by itself: let it break where it must
            group = group[:1]
            need = group[0].height + (group[0].before if page else 0)
        page += group
        used += need
        n += len(group)
    return [*pages, page] if page else pages


def tall(page: list[Row]) -> float:
    return sum(r.height + (r.before if n else 0) for n, r in enumerate(page))


def filled(page: list[Row], height: float) -> list[Row]:
    """A page with its ruled lines to write on repeated until it is full."""
    if not any(row.grow for row in page):
        return page
    at = next(n for n, row in enumerate(page) if row.grow)
    room = height - tall(page)
    more = max(int(room // page[at].height), 0)
    return [*page[:at], *[page[at]] * (more + 1), *page[at + 1:]]


def booklet(count: int) -> list[tuple[int, int]]:
    """The pages on each side of each sheet, left and right, for a booklet of `count` pages."""
    count += -count % 4
    sides = []
    for n in range(count // 2):
        outer, inner = count - 1 - n, n
        sides.append((outer, inner) if n % 2 == 0 else (inner, outer))
    return sides
