"""Show an order of service: a PowerPoint file, with words large enough for the back of a room."""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt
from reportlab.pdfbase.pdfmetrics import stringWidth

from kit import services, songs
from kit.colours import READABLE, colours, readable

WIDE, TALL = 960, 540  # points: a 16:9 slide
SIDE = 54
ROOM = WIDE - 2 * SIDE
TOP, BOTTOM = 84, 42  # above and below the words
SIZE = 44  # the words' size, for songs, readings and prayers alike
SMALLEST = 40  # for a song whose lines are then each on one row
MOST = 7  # rows to a slide
SPACING = 1.15
SPARE = 0.94  # of the width: another computer's font may run a little wider

# A run is (text, look); a look is "text", "people", "who" or "verse". A paragraph is a
# list of runs, and a slide's words are a list of paragraphs.


def wide(text: str, look: str, size: float) -> float:
    """Measured in Helvetica, whose letters are as wide as Arial's."""
    size = size * 0.6 if look == "verse" else size * 0.7 if look == "direction" else size
    return stringWidth(text, "Helvetica-Bold" if look in ("people", "who") else "Helvetica", size)


def rows_of(paragraph: list, size: float) -> list[list]:
    """A paragraph's runs, broken into the rows they will take on the slide."""
    rows, at = [[]], 0.0
    for text, look in paragraph:
        for token in re.findall(r"[ \n\t]+|[^ \n\t]+", text):
            width = wide(token, look, size)
            if token.strip() and at and at + width > ROOM * SPARE:
                rows.append([])
                at = 0.0
            if token.strip() or rows[-1]:
                rows[-1].append((token, look))
                at += width
    return rows


def height(paragraphs: list, size: float) -> int:
    return sum(len(rows_of(p, size)) for p in paragraphs)


def most_rows(size: float) -> int:
    return min(MOST, int((TALL - TOP - BOTTOM) / (size * SPACING * 1.05)))


def split(piece: tuple, size: float, most: int) -> list[tuple]:
    """A piece too long for one slide, cut after a sentence where one ends, at the
    comma nearest the middle of a longer one, and by rows where there is neither."""
    joined, runs = piece
    if height([runs], size) <= most:
        return [piece]
    head, (text, look) = runs[:-1], runs[-1]
    parts = re.findall(r".+?(?:[.!?;:][\u201d\u2019\"')]*(?=\s)\s*|$)", text, re.S)
    if len(parts) == 1 and (commas := [m.end() for m in re.finditer(r",\s+", text)]):
        cut = min(commas, key=lambda c: abs(c - len(text) / 2))
        parts = [text[:cut], text[cut:]]
    if len(parts) > 1:
        out = []
        for n, part in enumerate(parts):
            out += split((joined if not n else True, [*(head if not n else []), (part, look)]), size, most)
        return out
    rows = rows_of(runs, size)
    return [(joined if not n else True, _together(sum(rows[n:n + most], []))) for n in range(0, len(rows), most)]


def _together(tokens: list) -> list:
    out = []
    for text, look in tokens:
        if out and out[-1][1] == look:
            out[-1] = (out[-1][0] + text, look)
        else:
            out.append((text, look))
    return out


def fill(pieces: list[tuple], size: float, most: int) -> list[list]:
    """Pieces onto slides. A piece is (joined, runs): `joined` runs on from the one before
    it in the same paragraph. A new slide begins where the next piece does not fit."""
    slides, here = [], []
    for joined, runs in pieces:
        trial = [*here[:-1], here[-1] + runs] if joined and here else [*here, list(runs)]
        if here and height(trial, size) > most:
            slides.append(here)
            here = [[(runs[0][0].lstrip(" "), runs[0][1]), *runs[1:]]]
        else:
            here = trial
    return [*slides, here] if here else slides


def arrange(pieces: list[tuple], size: float) -> list[list]:
    """The fewest slides that hold the pieces, filled as evenly as that allows, so none is
    left with one last line."""
    most = most_rows(size)
    pieces = [part for piece in pieces for part in split(piece, size, most)]
    best = fill(pieces, size, most)
    for fewer in range(most - 1, 0, -1):
        trial = fill(pieces, size, fewer)
        if len(trial) > len(best) or any(height(s, size) > fewer for s in trial):
            break
        best = trial
    return best


def song_size(song: dict) -> int:
    """The words' size, or a little less when every sung line then stays on one row. A song
    with a line too long even for that has the full size, and its long lines broken."""
    lines = [line.strip() for part, _ in song["parts"] for line in part["lines"]]
    return next((s for s in range(SIZE, SMALLEST - 1, -2) if all(wide(line, "text", s) <= ROOM * SPARE for line in lines)), SIZE)


def evenly(rows: list[int], count: int, most: int) -> list[int] | None:
    """Where to divide a verse's lines, each so many rows, between `count` slides of at most
    `most` rows. None when they do not fit."""
    even = sum(rows) / max(count, 1)
    best: dict[int, tuple] = {0: (0, [])}  # after so many lines: how uneven so far, and the cuts
    for _ in range(count):
        ways: dict[int, list] = {}
        for a, (cost, cuts) in best.items():
            for b in range(a + 1, len(rows) + 1):
                if sum(rows[a:b]) > most:
                    break
                ways.setdefault(b, []).append((cost + (sum(rows[a:b]) - even) ** 2 + (b % 2 and b < len(rows)), [*cuts, b]))
        best = {b: min(found) for b, found in ways.items()}
    return best[len(rows)][1][:-1] if len(rows) in best else None if rows else []


def sung(text: str, size: int) -> list[list]:
    """A verse's slides. A line too long for one row is broken near its middle, and a verse
    too long for one slide is divided as evenly as it can be, where a couplet ends if that
    is as good."""
    lines = []
    for line in filter(None, map(str.strip, text.splitlines())):
        rows = [line]
        if wide(line, "text", size) > ROOM * SPARE:
            gaps = [m.start() for m in re.finditer(" ", line)]
            fits = [g for g in gaps if max(wide(line[:g], "text", size), wide(line[g + 1:], "text", size)) <= ROOM * SPARE]
            if fits:
                cut = min(fits, key=lambda g: abs(g - len(line) / 2) - (8 if line[g - 1] in ",;:.!?" else 0))
                rows = [line[:cut], line[cut + 1:]]
        lines.append([[(row, "text")] for row in rows])
    most, rows = most_rows(size), [height(line, size) for line in lines]
    if max(rows, default=0) > most:
        return arrange([(False, row) for line in lines for row in line], size)
    count = -(-sum(rows) // most)
    while (cuts := evenly(rows, count, most)) is None:
        count += 1
    return [sum(lines[a:b], []) for a, b in zip([0, *cuts], [*cuts, len(lines)])] if lines else []


def sung_part(part: dict, size: int) -> list[list]:
    """The slides of one part of a song. One too long for a slide is divided where the song
    says a slide may end, when it says so, and otherwise as evenly as it can be."""
    lines, cuts = part["lines"], [b for b in part.get("breaks") or [] if 0 < b < len(part["lines"])]
    whole = sung("\n".join(lines), size)
    if len(whole) < 2 or not cuts:
        return whole
    out: list[list] = []
    for a, b in zip([0, *cuts], [*cuts, len(lines)]):
        here = sung("\n".join(lines[a:b]), size)
        if out and len(here) == 1 and height(out[-1] + here[0], size) <= most_rows(size):
            out[-1] = out[-1] + here[0]
        else:
            out += here
    return out


def spoken(words: list[dict]) -> list[tuple]:
    """The pieces of a line's words: verses by one voice run on, a new voice or a line
    break begins a new paragraph, and each voice is named where it begins."""
    pieces, before = [], None
    for part in words:
        if part.get("direction"):
            pieces.append((False, [(part["direction"], "direction")]))
            before = None
            continue
        look = "people" if services.peoples(part) else "text"
        voice = services.who(part)
        runs_on = bool(before and part.get("verse") and before.get("verse") and services.who(before) == voice)
        for n, line in enumerate(filter(str.strip, part["text"].splitlines())):
            runs = []
            if voice and not n and not runs_on:
                runs.append((f"{voice}: ", "who"))
            if part.get("verse") and not n:
                runs.append(((" " if runs_on else "") + part["verse"] + "\u00a0", "verse"))
            pieces.append((runs_on and not n, [*runs, (line.strip(), look)]))
        before = part
    return pieces


class Deck:
    def __init__(self, settings: dict, colors: dict):
        self.file = Presentation()
        self.file.slide_width, self.file.slide_height = Pt(WIDE), Pt(TALL)
        self.font = settings["font"]
        self.behind = settings["background"] or colors.get("band") or "#0a0a0b"
        chosen = colours(settings, colors, self.behind)
        dark = colors.get("dark") or {}
        heading = readable(self.behind, [settings["accent"], colors.get("accent"), dark.get("accent"), chosen["text"]], READABLE)
        self.colour = {"text": chosen["text"], "people": chosen["text"], "who": heading, "verse": heading, "direction": heading}

    def slide(self):
        slide = self.file.slides.add_slide(self.file.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string(self.behind.lstrip("#").upper())
        return slide

    def write(self, slide, paragraphs: list, size: float, top: float, tall: float, centre: bool = False, anchor=MSO_ANCHOR.MIDDLE) -> None:
        frame = slide.shapes.add_textbox(Pt(SIDE), Pt(top), Pt(ROOM), Pt(tall)).text_frame
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
        frame.word_wrap, frame.vertical_anchor = True, anchor
        for n, runs in enumerate(paragraphs):
            paragraph = frame.paragraphs[0] if not n else frame.add_paragraph()
            paragraph.alignment = PP_ALIGN.CENTER if centre else PP_ALIGN.LEFT
            paragraph.line_spacing = SPACING * 0.9
            if n and runs[0][1] == "who":
                paragraph.space_before = Pt(6)  # a little air where the voice changes
            for text, look in runs:
                run = paragraph.add_run()
                run.text = text
                run.font.name, run.font.size = self.font, Pt(size)
                run.font.bold = look in ("people", "who")
                if look == "direction":
                    run.font.italic, run.font.size = True, Pt(size * 0.7)
                run.font.color.rgb = RGBColor.from_string(self.colour[look].lstrip("#").upper())
                if look == "verse":
                    run.font._element.set("baseline", "30000")

    def small(self, slide, text: str, top: float, tall: float, size: float = 24, look: str = "who", anchor=MSO_ANCHOR.TOP, centre=False) -> None:
        if text:
            self.write(slide, [[(line, look)] for line in text.splitlines()], size, top, tall, centre, anchor)

    def title(self, title: str, over: str = "", under: str = "", foot: str = "", logo: Path | None = None) -> None:
        """A slide with one thing said large."""
        slide = self.slide()
        size = next((s for s in range(66, 34, -4) if height([[(title, "people")]], s) <= 3), 36)
        rows = height([[(title, "people")]], size)
        tall = rows * size * 1.2
        top = (TALL - tall) / 2
        if logo:
            with Image.open(logo) as image:
                share = min(ROOM * 0.5 / image.width, 100 / image.height)
                w, h = image.width * share, image.height * share
            slide.shapes.add_picture(str(logo), Pt((WIDE - w) / 2), Pt(36), Pt(w), Pt(h))
            top += 40
        self.small(slide, over, top - 62, 50, 28, anchor=MSO_ANCHOR.BOTTOM, centre=True)
        self.write(slide, [[(title, "people")]], size, top, tall, True)
        self.small(slide, under, top + tall + 14, 110, 28, "text", centre=True)
        self.small(slide, foot, TALL - 92, 70, 16, "text", MSO_ANCHOR.BOTTOM, True)

    def words(self, slides: list[list], size: float, head: str, centre: bool = False) -> None:
        for paragraphs in slides:
            slide = self.slide()
            self.small(slide, head, 26, 32)
            self.write(slide, paragraphs, size, TOP, TALL - TOP - BOTTOM, centre, MSO_ANCHOR.MIDDLE if centre else MSO_ANCHOR.TOP)


def presentation(service: dict, church: dict, settings: dict, target: Path, log=print) -> Path:
    """Write the service's slides to `target`."""
    deck = Deck(settings, church.get("branding", {}).get("colors", {}))
    logo, said = services.logo(church, settings["logo"])
    if said:
        log(said)
    under = "\n".join([services.when(service), *(service[k] for k in ("season", "theme") if service.get(k))])
    deck.title(service["name"], church["church"]["name"], under, logo=logo)
    for line in service["lines"]:
        label, detail, song = line["label"], services.detail(line), line.get("sings") or {}
        stand = {"stand": "Please stand", "sit": "Please be seated", "kneel": "Please kneel"}.get(line.get("posture"), "")
        asked = "\n".join(filter(None, [line.get("direction"), stand]))
        words = line.get("words")
        if not words:
            preacher = line.get("led_by", "") if line.get("kind") == "sermon" else ""
            passage = line.get("passage", "") if line.get("title") else ""
            main = line.get("title") or line.get("passage") or label
            whose = list(song.get("credits") or [])
            if song.get("ccli") and settings["ccli_licence"]:
                whose.append(f"CCLI Licence No. {settings['ccli_licence']}")
            deck.title(main, label if main != label else "", "\n".join(filter(None, [passage, preacher, asked])), "\n".join(whose))
        else:
            version = f"({line['version']})" if line.get("version") else ""
            head = " \u00b7 ".join(filter(None, [label, " ".join(filter(None, [detail, version])), stand]))
            deck.words(arrange(spoken([*([{"direction": line["direction"]}] if line.get("direction") else []), *words]), SIZE), SIZE, head)
        if line.get("after"):
            deck.words(arrange(spoken(line["after"]), SIZE), SIZE, label)
        if song.get("parts"):
            size = song_size(song)
            for part, _ in song["parts"]:
                called = songs.part_name(part)
                deck.words(sung_part(part, size), size, " \u00b7 ".join(filter(None, [line.get("title") or label, called])), True)
    deck.file.core_properties.title = f"{service['name']}, {services.long_date(service['date'])}"
    deck.file.core_properties.author = church["church"]["name"]
    deck.file.save(str(target))
    log(f"{len(deck.file.slides)} slides")
    return target


def run(job) -> dict:
    target = job.folder / "presentation.pptx"
    library = services.library_for(job.needs)
    service = services.whole(job.needs, library)
    presentation(service, job.church, job.settings, target, job.log)
    for line in (*services.not_in_library(job.needs, library), *services.gaps(service), *services.rights(service, job.settings["ccli_licence"], "config/make-presentation.toml")):
        job.tell(line)
    return {"presentation": {"file": str(target)}}
