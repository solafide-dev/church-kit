"""Print an order of service: a PDF, flat or as a folded booklet, in black on white."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageStat
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from kit import services
from kit.colours import contrast

BUILT_IN = {"plain": "Times-Roman", "bold": "Times-Bold", "italic": "Times-Italic"}
SIZES = {"flat": (12, 11.5, 11, 10.5), "folded": (11, 10.5, 10, 9.5)}
LEADING = 1.25
TOGETHER = ("creed", "confession", "prayer")  # kept on one page from the leader's first word, when they fit on one


@dataclass
class Row:
    """One printed row: pieces of text at their places, and what it asks of the page."""
    pieces: list = field(default_factory=list)  # (x, font, size, rise, text)
    height: float = 0
    before: float = 0  # white space above, left out at the top of a page
    keep: bool = False  # stays on the page of the row after it
    whole: bool = False  # stays with the row after it too, unless that is more than a page
    rule: bool = False  # a thin line above
    picture: tuple | None = None  # (path, x, width, height)


class Setting:
    """One try at laying the service out: a column's width and a size of type."""

    def __init__(self, fonts: dict, width: float, size: float):
        self.fonts, self.width, self.size = fonts, width, size
        self.rows: list[Row] = []

    def wide(self, text: str, style: str, size: float) -> float:
        return pdfmetrics.stringWidth(text, self.fonts[style], size)

    def flow(self, runs: list[tuple], x: float = 0, width: float | None = None, before: float = 0,
             centre: bool = False, hang: float = 0) -> list[Row]:
        """Runs of (text, style, size, rise) broken into rows. A line break in the text is kept."""
        width = self.width - x if width is None else width
        rows, current, at = [], [], 0.0

        def end() -> None:
            nonlocal current, at
            while current and not current[-1][4].strip():
                at -= self.wide(current[-1][4], current[-1][1], current[-1][2])
                current.pop()
            shift = x + (width - at) / 2 if centre else x
            tall = max((p[2] for p in current), default=self.size) * LEADING
            rows.append(Row([(px + shift, self.fonts[style], size, rise, text) for px, style, size, rise, text in current], tall))
            current, at = [], hang

        for text, style, size, rise in runs:
            for token in re.findall(r"\n|[ \t]+|[^ \t\n]+", text):
                if token == "\n":
                    end()
                    at = 0.0
                    continue
                wide = self.wide(token, style, size)
                if token.strip() and at + wide > width and at > hang:
                    number = current.pop() if current[-1][3] else None  # a verse's number goes with its first word
                    if number:
                        at = number[0]
                    if current:
                        end()
                    if number:
                        current.append((at, *number[1:]))
                        at += self.wide(number[4], number[1], number[2])
                while at + wide > width and len(token) > 1:  # one word wider than the column
                    cut = max(next((n for n in range(len(token), 0, -1) if at + self.wide(token[:n], style, size) <= width), 1), 1)
                    current.append((at, style, size, rise, token[:cut]))
                    end()
                    token = token[cut:]
                    wide = self.wide(token, style, size)
                if token.strip() or current:
                    current.append((at, style, size, rise, token))
                    at += wide
        end()
        rows[0].before = before
        return rows

    def add(self, rows: list[Row], keep_next: bool = False) -> None:
        """Rows that belong together: a short block is never split, and a long one leaves
        at least two rows on each page."""
        for n, row in enumerate(rows[:-1]):
            row.keep = row.keep or len(rows) <= 4 or n == 0 or n == len(rows) - 2
        rows[-1].keep = keep_next
        self.rows += rows


def fonts_for(job) -> dict:
    if not job.settings["font"]:
        return dict(BUILT_IN)
    out = {}
    for style, name in (("plain", job.settings["font"]), ("bold", job.settings["font_bold"] or job.settings["font"])):
        path = job.resources / name
        if not path.is_file():
            raise SystemExit(f"config/make-bulletin.toml names the font {name!r}, which is not in {job.resources}.")
        pdfmetrics.registerFont(TTFont(f"church-{style}", str(path)))
        out[style] = f"church-{style}"
    return {**out, "italic": out["plain"]}


def writable(value, fonts: dict):
    """The service with every letter one the font can print: an accent the font lacks is
    left off, and a letter it lacks stops the bulletin, with what to do."""
    if isinstance(value, dict):
        return {k: writable(v, fonts) for k, v in value.items()}
    if isinstance(value, list):
        return [writable(v, fonts) for v in value]
    if not isinstance(value, str):
        return value
    face = pdfmetrics.getFont(fonts["plain"]).face

    def has(letter: str) -> bool:
        if letter in "\n ":
            return True
        if hasattr(face, "charToGlyph"):
            return ord(letter) in face.charToGlyph
        try:
            return bool(letter.encode("cp1252"))
        except UnicodeEncodeError:
            return False

    out = []
    for letter in value.replace("\r\n", "\n").replace("\t", " ").replace("\u00a0", " "):
        if not has(letter):
            plain = "".join(c for c in unicodedata.normalize("NFKD", letter) if not unicodedata.combining(c))
            if not all(has(c) for c in plain):
                raise SystemExit(f"The bulletin's font cannot print {letter!r}. Put a font that has it (a .ttf file, and its bold) in "
                                 "resources/make-bulletin/, and name them as `font` and `font_bold` in config/make-bulletin.toml.")
            letter = plain
        out.append(letter)
    return "".join(out)


def heading(page: Setting, service: dict, church: str, picture: Path | None) -> None:
    size = page.size
    if picture:
        with Image.open(picture) as image:
            tall = size * 4.5
            wide = image.width * tall / image.height
            if wide > page.width * 0.7:
                wide, tall = page.width * 0.7, image.height * page.width * 0.7 / image.width
        page.rows.append(Row(height=tall + size * 0.6, keep=True, picture=(picture, (page.width - wide) / 2, wide, tall)))
    page.add(page.flow([(church, "plain", size * 1.15, 0)], centre=True), keep_next=True)
    page.add(page.flow([(service["name"], "bold", size * 1.9, 0)], centre=True, before=size * 0.2), keep_next=True)
    about = [services.when(service), *(service[k] for k in ("place", "season") if service.get(k))]
    for n, text in enumerate(about):
        page.add(page.flow([(text, "plain", size, 0)], centre=True, before=size * 0.3 if not n else 0), keep_next=True)
    if service.get("theme"):
        page.add(page.flow([(service["theme"], "italic", size * 1.15, 0)], centre=True, before=size * 0.4), keep_next=True)


def spoken(page: Setting, words: list[dict]) -> None:
    """The words of a line. Each voice is named at the left, and what everyone says is bold."""
    size = page.size
    voices = [services.who(p) for p in words]
    gutter = min(max((page.wide(v, "italic", size * 0.9) for v in voices), default=0) + size * 0.9, page.width * 0.24) if any(voices) else 0
    n = 0
    while n < len(words):  # verses that one voice reads run on in one paragraph
        last = n + 1
        while last < len(words) and words[last].get("verse") and words[last - 1].get("verse") and voices[last] == voices[n]:
            last += 1
        style = "bold" if services.peoples(words[n]) else "plain"
        runs = []
        for part in words[n:last]:
            if part.get("verse"):
                runs.append((part["verse"] + "\u00a0", style, size * 0.62, size * 0.3))
            runs.append((part["text"].strip() + ("" if part is words[last - 1] else " "), style, size, 0))
        rows = page.flow(runs, x=gutter, before=size * 0.35)
        if voices[n] and (n == 0 or voices[n] != voices[n - 1]):
            named = page.flow([(voices[n], "italic", size * 0.9, 0)], width=gutter - size * 0.4)
            for k, row in enumerate(named):
                if k < len(rows):
                    rows[k].pieces += row.pieces
                else:
                    rows.append(row)
        page.add(rows)
        if services.peoples(words[n]):  # what everyone says together is not split over two pages
            for row in rows[:-1]:
                row.whole = True
        n = last


def lyrics(page: Setting, song: dict) -> None:
    size = page.size
    for verse, again in services.sung(song):
        if again:
            page.add(page.flow([(f"({verse['name']})", "italic", size * 0.9, 0)], x=size * 1.5, before=size * 0.4))
            continue
        page.add(page.flow([(verse["name"], "italic", size * 0.85, 0)], x=size * 1.5, before=size * 0.45), keep_next=True)
        page.add(page.flow([(verse["text"].strip(), "plain", size, 0)], x=size * 1.5, hang=size))


def lay_out(service: dict, church: str, settings: dict, fonts: dict, picture: Path | None, width: float, size: float) -> list[Row]:
    page = Setting(fonts, width, size)
    heading(page, service, church, picture)
    printed = []  # the lines whose words are printed
    for line in service["lines"]:
        detail = services.detail(line)
        if line.get("kind") == "section":
            rows = page.flow([(line["label"].upper(), "bold", size * 0.95, 0)] + ([("   " + detail, "plain", size, 0)] if detail else []), before=size * 1.5)
            rows[0].rule = True
            page.add(rows, keep_next=True)
        else:
            left = [(line["label"], "bold", size, 0)]
            if line.get("posture"):
                left.append((f"  ({line['posture']})", "italic", size * 0.9, 0))
            named = line.get("led_by") if settings["leaders"] or line.get("kind") == "sermon" else ""
            right = " \u2013 ".join(filter(None, [detail, named]))
            rows = page.flow(left, before=size * 0.85)
            wide = page.wide(right, "plain", size)
            used = sum(page.wide(*run[:3]) for run in left)
            if right and len(rows) == 1 and used + wide + size * 2 <= width:
                rows[0].pieces.append((width - wide, fonts["plain"], size, 0, right))
            elif right:
                rows += page.flow([(right, "plain", size, 0)], x=size * 1.5)
            song = line.get("song") or {}
            show_song = settings["lyrics"] and song.get("verses")
            words = line.get("words") or []
            show_words = words and (settings["passages"] or not line.get("passage") or any(services.peoples(p) for p in words))
            page.add(rows, keep_next=bool(show_song or show_words))
            if show_words:
                begin = len(page.rows)
                spoken(page, words)
                if line.get("kind") in TOGETHER and any(services.peoples(p) for p in words):
                    for row in page.rows[begin:-1]:
                        row.whole = True
                printed.append(line)
            if show_song:
                lyrics(page, song)
                if whose := services.credits(song):
                    page.rows[-1].keep = True
                    page.add(page.flow([("\n".join(whose), "plain", size * 0.72, 0)], x=size * 1.5, before=size * 0.4))
    named = services.translations(printed)
    last = [f"Scripture is from the {' and the '.join(named)}."] if named else []
    if settings["lyrics"]:
        last += filter(None, [services.licence(service, settings["ccli_licence"])])
    if last:
        page.rows[-1].keep = True  # never alone on a page
        page.add(page.flow([("\n".join(last), "plain", size * 0.72, 0)], before=size * 1.6))
    return page.rows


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
        if page and used + need > height:
            pages.append(page)
            page, used = [], 0.0
            need -= group[0].before
        if need > height:  # more than a page even by itself: let it break where it must
            group = group[:1]
            need = group[0].height + (group[0].before if page else 0)
        page += group
        used += need
        n += len(group)
    return [*pages, page] if page else pages


def draw(canvas: Canvas, page: list[Row], x: float, top: float, width: float) -> None:
    y = top
    for n, row in enumerate(page):
        y -= row.before if n else 0
        if row.rule:
            canvas.setLineWidth(0.6)
            canvas.line(x, y + 3, x + width, y + 3)
        if row.picture:
            path, px, wide, tall = row.picture
            canvas.drawImage(ImageReader(str(path)), x + px, y - tall, wide, tall, mask="auto")
        tallest = max((p[2] for p in row.pieces), default=0)
        for px, font, size, rise, text in row.pieces:
            canvas.setFont(font, size)
            canvas.drawString(x + px, y - tallest + rise, text)
        y -= row.height


def shows_on_white(path: Path) -> bool:
    with Image.open(path) as image:
        image = image.convert("RGBA")
        image.thumbnail((200, 200))
        return contrast(tuple(round(v) for v in ImageStat.Stat(image.convert("RGB"), image.getchannel("A")).mean), "#ffffff") >= 1.6


def booklet(count: int) -> list[tuple[int, int]]:
    """The pages on each side of each sheet, left and right, for a booklet of `count` pages."""
    count += -count % 4
    sides = []
    for n in range(count // 2):
        outer, inner = count - 1 - n, n
        sides.append((outer, inner) if n % 2 == 0 else (inner, outer))
    return sides


def bulletin(service: dict, church: dict, settings: dict, fonts: dict, target: Path, log=print) -> Path:
    """Write the service's bulletin to `target`."""
    name = church["church"]["name"]
    service, name = writable(service, fonts), writable(name, fonts)
    picture, said = services.logo(church, settings["logo"])
    if picture and not shows_on_white(picture):
        picture, said = None, f"no logo: {picture.name} is too light to show on white paper. Put a dark one in the branding folder and name it in the setting 'logo'"
    if said:
        log(said)
    folded = settings["layout"] == "folded"
    sheet = letter if settings["paper"] == "letter" else A4
    paper = (sheet[1] / 2, sheet[0]) if folded else sheet
    margin = 36 if folded else 60
    foot = 16
    width, height = paper[0] - 2 * margin, paper[1] - 2 * margin - foot
    tries = [paginate(lay_out(service, name, settings, fonts, picture, width, size), height) for size in SIZES[settings["layout"]]]
    sheets = lambda pages: -(-len(pages) // (4 if folded else 1))
    fewest = min(map(sheets, tries))
    pages = next(t for t in tries if sheets(t) == fewest)  # the largest type that takes no more paper

    canvas = Canvas(str(target), pagesize=(sheet[1], sheet[0]) if folded else sheet)
    canvas.setTitle(f"{service['name']}, {services.long_date(service['date'])}")
    canvas.setAuthor(name)

    def one(n: int, x: float) -> None:
        if n >= len(pages):
            return
        draw(canvas, pages[n], x + margin, paper[1] - margin, width)
        if len(pages) > 1:
            canvas.setFont(fonts["plain"], 9)
            canvas.drawCentredString(x + paper[0] / 2, margin - 6, str(n + 1))

    if folded:
        for left, right in booklet(len(pages)):
            one(left, 0)
            one(right, paper[0])
            canvas.showPage()
    else:
        for n in range(len(pages)):
            one(n, 0)
            canvas.showPage()
    canvas.save()
    log(f"{len(pages)} page{'s' if len(pages) != 1 else ''}" + (f", on {fewest} sheet{'s' if fewest != 1 else ''}: print on both sides, flipped on the short edge, and fold" if folded else ""))
    return target


def run(job) -> dict:
    target = job.folder / "bulletin.pdf"
    service, lyrics = services.whole(job.needs), job.settings["lyrics"]
    bulletin(service, job.church, job.settings, fonts_for(job), target, job.log)
    for line in (*services.gaps(service, songs=lyrics), *(services.rights(service, job.settings["ccli_licence"], "config/make-bulletin.toml") if lyrics else ())):
        job.tell(line)
    return {"bulletin": {"file": str(target)}}
