"""Print an order of service: a PDF, flat or as a folded booklet, put together from the
blocks the church lists, in the look of the design it chose."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageStat
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from kit import bulletins, services
from kit.colours import READABLE, contrast, readable

from .page import Page, Row, Segment, booklet, filled, paginate, tall, writable  # noqa: F401

FOOT = 20  # room under the words for the page's number


def fonts_for(design: dict, settings: dict, resources: Path) -> dict:
    """The design's fonts, or the church's own in their place, ready to be drawn with."""
    named = dict(design["fonts"])
    if settings["font"]:
        named = {name: settings["font"] for name in named} | {"bold": settings["font_bold"] or settings["font"]}
    out = {}
    for style, name in named.items():
        path = next((p for p in (resources / name, bulletins.FONTS / name) if p.is_file()), None)
        if path is None:
            raise SystemExit(f"The bulletin's font {name!r} is not in {resources}." + (" It is named in config/make-bulletin.toml." if settings["font"] else " The design names it."))
        out[style] = f"bulletin-{path.stem}"
        pdfmetrics.registerFont(TTFont(out[style], str(path)))
    return out


def colours_for(design: dict, church: dict) -> dict:
    """The design's colours, with the church's own where it says "church": the accent of its
    website, when that can be read on white paper."""
    own = church.get("branding", {}).get("colors", {})
    said = readable("#ffffff", [own.get("accent"), (own.get("dark") or {}).get("accent"), own.get("band")], READABLE)
    return {name: said if colour == "church" else colour for name, colour in design["colours"].items()}


def shows_on_white(path: Path) -> bool:
    with Image.open(path) as image:
        image = image.convert("RGBA")
        image.thumbnail((200, 200))
        return contrast(tuple(round(v) for v in ImageStat.Stat(image.convert("RGB"), image.getchannel("A")).mean), "#ffffff") >= 1.6


def lay_out(service: dict, blocks: list, job, design: dict, fonts: dict, width: float, size: float) -> list[Segment]:
    """Every block's rows, in one width and one size of type."""
    page = Page(design, fonts, width, size, design["sizes"]["leading"])
    for block, given in blocks:
        if given["page"]:
            page.new_page(place="back" if given["page"] == "back" else "next")
        try:
            block.draw(page, service, given, job)
        except (SystemExit, Exception) as err:
            if isinstance(err, SystemExit) or block.name.startswith("custom-"):
                raise SystemExit(f"The bulletin's block {block.name!r}: {err}") from None
            raise
        if given["page"] == "back":
            page.new_page()
    return [s for s in page.segments if s.rows]


def pages_of(segments: list[Segment], height: float, folded: bool) -> list[tuple[list[Row], Segment]]:
    """The pages, in the order they are read. In a folded bulletin the back page is the last
    of its sheet, and a page that would be empty is given to the lines to write on."""
    front = [(page, s) for s in segments if s.place != "back" for page in paginate(s.rows, height)]
    back = [(page, s) for s in segments if s.place == "back" for page in paginate(s.rows, height)]
    if folded:
        empty = -(len(front) + len(back)) % 4
        write = next((n for n in range(len(front) - 1, -1, -1) if any(r.grow for r in front[n][0])), None)
        if write is not None:
            row = next(r for r in front[write][0] if r.grow)
            front[write + 1:write + 1] = [([row], Segment())] * empty
        elif back:
            front += [([], Segment(number=False))] * empty
    return [(filled(page, height), s) for page, s in (*front, *back)]


def draw(canvas: Canvas, page: list[Row], x: float, top: float) -> None:
    y = top
    for n, row in enumerate(page):
        y -= row.before if n else 0
        for kind, mx, down, wide, weight, colour in row.marks:
            canvas.setStrokeColor(HexColor(colour))
            canvas.setFillColor(HexColor(colour))
            at = y - down
            if kind == "line":
                canvas.setLineWidth(weight)
                canvas.line(x + mx, at, x + mx + wide, at)
            elif kind == "box":
                canvas.rect(x + mx, at - weight, wide, weight, stroke=0, fill=1)
            elif kind == "diamond":
                shape = canvas.beginPath()
                shape.moveTo(x + mx - wide, at)
                for px, py in ((mx, at + weight), (mx + wide, at), (mx, at - weight)):
                    shape.lineTo(x + px, py)
                shape.close()
                canvas.drawPath(shape, stroke=0, fill=1)
            elif kind == "dots" and wide > 6:
                canvas.setLineWidth(0.9)
                canvas.setLineCap(1)
                canvas.setDash([0, 5])
                # The dots of every line stand under one another.
                begin = (mx // 5 + 1) * 5
                canvas.line(x + begin, at, x + mx + wide, at)
                canvas.setDash()
                canvas.setLineCap(0)
        if row.picture:
            path, px, wide, high = row.picture
            canvas.drawImage(ImageReader(str(path)), x + px, y - high, wide, high, mask="auto")
        tallest = max((look.size for _, look, _ in row.pieces), default=0)
        for px, look, text in row.pieces:
            words = canvas.beginText(x + px, y - tallest + look.rise)
            words.setFont(look.font, look.size)
            words.setFillColor(HexColor(look.colour))
            words.setCharSpace(look.track)
            words.textOut(text)
            canvas.drawText(words)
        y -= row.height


def frame(canvas: Canvas, kind: str, colour: str, x: float, paper: tuple[float, float]) -> None:
    """What a design puts round, or across, a page by itself."""
    canvas.setStrokeColor(HexColor(colour))
    canvas.setFillColor(HexColor(colour))
    if kind in ("double", "single"):
        for inset, weight in ((26, 1.1), (30, 0.4)) if kind == "double" else ((26, 0.8),):
            canvas.setLineWidth(weight)
            canvas.rect(x + inset, inset, paper[0] - 2 * inset, paper[1] - 2 * inset, stroke=1, fill=0)
    elif kind == "band":  # inside what an office printer can reach
        canvas.rect(x + 18, 18, 7, paper[1] - 36, stroke=0, fill=1)


def bulletin(service: dict, church: dict, settings: dict, resources: Path, target: Path, log=print) -> Path:
    """Write the service's bulletin to `target`."""
    try:
        design, blocks = bulletins.design(settings["design"]), bulletins.listed(settings)
    except ValueError as err:
        raise SystemExit(f"config/make-bulletin.toml: {err}") from None
    fonts = fonts_for(design, settings, resources)
    design = {**design, "colours": colours_for(design, church)}
    name = church["church"]["name"]
    picture, said = services.logo(church, settings["logo"])
    if picture and not shows_on_white(picture):
        picture, said = None, f"no logo: {picture.name} is too light to show on white paper. Put a dark one in the branding folder and name it in the setting 'logo'"
    if said:
        log(said)

    def file(name: str) -> Path:
        if not (resources / name).is_file():
            raise SystemExit(f"there is no file {name!r} in {resources}")
        return resources / name

    job = SimpleNamespace(settings=writable(settings, fonts), church=writable(name, fonts), logo=picture, file=file, printable=lambda text: writable(text, fonts), log=log)
    shown = writable(service, fonts)
    blocks = [(block, {k: v if k in ("file", "picture") else writable(v, fonts) for k, v in given.items()}) for block, given in blocks]
    folded = settings["layout"] == "folded"
    sheet = letter if settings["paper"] == "letter" else A4
    paper = (sheet[1] / 2, sheet[0]) if folded else sheet
    margin = design["margins"][settings["layout"]]
    width, height = paper[0] - 2 * margin, paper[1] - 2 * margin - FOOT
    tries = [(size, pages_of(lay_out(shown, blocks, job, design, fonts, width, size), height, folded)) for size in design["sizes"][settings["layout"]]]
    sheets = lambda pages: -(-len(pages) // (4 if folded else 1))
    fewest = min(sheets(pages) for _, pages in tries)
    size, pages = next(t for t in tries if sheets(t[1]) == fewest)  # the largest type that takes no more paper

    canvas = Canvas(str(target), pagesize=(sheet[1], sheet[0]) if folded else sheet)
    canvas.setTitle(f"{service['name']}, {services.long_date(service['date'])}")
    canvas.setAuthor(name)
    look = design["looks"]["number"]

    def one(n: int, x: float) -> None:
        if n >= len(pages):
            return
        rows, segment = pages[n]
        if segment.frame and design["cover"]["frame"] != "none":
            frame(canvas, design["cover"]["frame"], design["colours"]["rule"], x, paper)
            x += 10 if design["cover"]["frame"] == "band" else 0
        spare = max(height + FOOT - tall(rows), 0) if segment.down else 0
        draw(canvas, rows, x + margin, paper[1] - margin - spare * segment.down)
        if len(pages) > 1 and segment.number and design["page"]["number"] != "none":
            font, small = fonts[look.get("font", "plain")], size * look.get("size", 0.85)
            canvas.setFont(font, small)
            canvas.setFillColor(HexColor(design["colours"][look.get("colour", "text")]))
            text, at = str(n + 1), {"middle": x + paper[0] / 2}.get(design["page"]["number"])
            at = at if at is not None else x + paper[0] - margin if n % 2 == 0 or not folded else x + margin
            {True: canvas.drawCentredString, False: canvas.drawRightString if n % 2 == 0 or not folded else canvas.drawString}[design["page"]["number"] == "middle"](at, margin - 8, text)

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


def prints_songs(settings: dict) -> bool:
    """Whether any block prints the words of the songs."""
    return any(given["block"] == "order" and (given.get("songs") or settings["songs"]) == "words" for given in settings["blocks"])


def run(job) -> dict:
    target = job.folder / "bulletin.pdf"
    service = services.whole(job.needs, services.library_for(job.needs))
    lyrics = prints_songs(job.settings)
    bulletin(service, job.church, job.settings, job.resources, target, job.log)
    for line in (*services.not_in_library(job.needs, services.library_for(job.needs)), *services.gaps(service, songs=lyrics),
                 *(services.rights(service, job.settings["ccli_licence"], "config/make-bulletin.toml") if lyrics else ())):
        job.tell(line)
    return {"bulletin": {"file": str(target)}}
