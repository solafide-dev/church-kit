"""Draw an item for one week: a sermon's card, a service's slides, its bulletin. What draws
it is the church's (its design folder), or the week's own when the church has it made new
each week, or the kit's plain one. What goes into it is worked out here, the same way for
every church, with a list of what has to be found on what comes out. Nothing here knows
what anything looks like."""

from __future__ import annotations

import io
import json
import re
import shutil
import tempfile
import threading
import tomllib
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from PIL import Image

from .. import ROOT
from . import DRAWN, HERE, KIT_FONTS, SIZES, Busy, Stop, folder, inks, look as whole_look, source_of

SAMPLES = HERE / "samples"
STARTS = HERE / "starts"
PLAIN = STARTS / "plain"
BLANK = HERE / "blank"
MAIN = """#show text: it => if sys.inputs.at("ground", default: "") == "1" { hide(it) } else { it }
#include "/design/templates/%s.typ"
"""
# The same with no words and no pictures: what the template itself draws, its lines and its shapes.
SHAPES = """#show text: hide
#show image: hide
#include "/design/templates/%s.typ"
"""
THING = {"card": "card", "slides": "slide", "bulletin": "page", "clip": "moment"}


def rules(item: str) -> dict:
    return tomllib.loads((HERE / "items" / f"{item}.toml").read_text(encoding="utf-8"))


def steady(work):
    """Do something with Typst. A machine that is very busy may not give it the thread it asks
    for, and it then stops in a way that is no fault of the template: that is waited for, and any
    other stop of its own is tried once more."""
    import time

    import typst

    from .. import machine

    if not machine.room_for_a_thread():
        raise Busy(machine.too_busy("The program that draws could not begin"))
    for last in (False, True):
        try:
            return work()
        except (typst.TypstError, SystemExit, KeyboardInterrupt, GeneratorExit):
            raise
        except BaseException as err:
            if last:
                raise Busy(machine.too_busy("The program that draws stopped twice, and not for anything in the design", str(err).strip()[:300] or type(err).__name__)) from None
            time.sleep(1)


# A week -----------------------------------------------------------------------------------------------
#
# What an item is drawn from: {"name", "service": an order of service, whole; "sermon": a
# sermon's details; "art": the picture for its card}.


def _service(service: dict) -> dict:
    from .. import services

    if "passage_words" not in service:
        service = {**service, "passage_words": services.find_words(service["lines"], "bsb")[0]}
    return services.whole(service)


def week(path: Path) -> dict:
    """A week kept as a file, as the kit's samples are."""
    held = json.loads(Path(path).read_text(encoding="utf-8"))
    if held.get("service"):
        held["raw"] = held["service"]  # as it was written down: what a lock keeps
        held["service"] = _service(held["service"])
    if not held.get("sermon") and held.get("service"):
        line = next((l for l in held["service"]["lines"] if l.get("kind") == "sermon"), None)
        if line:
            held["sermon"] = {"title": line.get("title", ""), "passage": line.get("passage", ""), "speaker": line.get("led_by", ""),
                              "date": held["service"]["date"], "series": line.get("series", "")}
    if held.get("art"):
        held["art"] = str((Path(path).parent / held["art"]).resolve())
    return {"name": Path(path).stem, "made_up": True, **held}


@lru_cache(maxsize=4)
def _samples(item: str) -> tuple:
    if item == "card":
        return tuple({"name": held["name"], "made_up": True, "sermon": held["sermon"], "art": str(SAMPLES / "art" / held["art"]) if held.get("art") else None}
                     for held in json.loads((SAMPLES / "cards.json").read_text(encoding="utf-8")))
    return tuple(week(SAMPLES / f"{name}.json") for name in ("plain", "full", "awkward"))


def samples(item: str) -> dict[str, dict]:
    """The kit's made-up weeks, some of them awkward on purpose."""
    if item == "clip":
        from . import clips

        return clips.samples()
    return {held["name"]: dict(held) for held in _samples(item)}


def of_record(record: dict, item: str) -> dict:
    """A week from what the church keeps: a sermon for a card, an order of service for the rest."""
    from .. import records, services

    if item == "clip":
        from . import clips

        return clips.of_record(record)
    if item == "card":
        held = {k: records.get(record, k) or "" for k in ("title", "passage", "speaker", "date")}
        return {"name": record["id"], "sermon": {**held, "series": str(record.get("custom-series") or "")}, "art": None}  # a series is a piece of the church's own
    pieces = {k: v for k in ("date", "name", "time", "also_at", "place", "season", "theme", "serving", "lines", "passage_words", "songs", "song_words", "notes")
              if (v := records.get(record, k)) is not None}
    pieces |= {k: v for k, v in record.items() if k.startswith("custom-")}
    return {"name": record["id"], "service": services.whole(pieces, services.library_for(pieces))}


def past(item: str, most: int = 4) -> dict[str, dict]:
    """The church's own last weeks, newest first: what its design really has to hold."""
    from .. import contracts, records

    if item == "clip":
        from . import clips

        return clips.past(most)
    kind = contracts.SERMON if item == "card" else "service"
    if kind not in contracts.types():
        return {}
    out = {}
    for record in sorted(records.every(on=kind), key=lambda r: str(r.get("date") or r.get("id")), reverse=True):
        try:
            held = of_record(record, item)
        except (SystemExit, Exception):
            continue
        if item == "card" and not held["sermon"]["title"] or item != "card" and not held["service"].get("lines"):
            continue
        out[f"ours-{record['id']}"] = held
        if len(out) >= most:
            break
    return out


# What a template is given, and what must be found on what it draws --------------------------------


def _must(out: list, text, role: str, what: str, **more) -> None:
    if text and str(text).strip():
        out.append({"text": str(text).strip(), "role": role, "what": what, **more})


def _sentences(text: str) -> list[str]:
    if "\n" in text.strip():
        return [line.strip() for line in text.strip().splitlines() if line.strip()]
    parts = re.findall(r".+?(?:[.!?;:][\u201d\u2019\"')]*(?=\s)\s*|$)", text.strip(), re.S)
    return [p.strip() for p in parts if p.strip()]


def _unit(part: dict) -> dict:
    from .. import services

    text = part.get("text", "").strip()
    return {"text": text, "who": services.who(part), "all": services.peoples(part), "verse": str(part.get("verse", "")),
            "direction": part.get("direction", ""), "sentences": _sentences(text), "more": False}


def card(week: dict, look: dict | None = None) -> tuple[dict, list[dict]]:
    from .. import services

    sermon = week.get("sermon")
    if not sermon or not sermon.get("title"):
        raise Stop("A card needs a sermon with a title, and this one has none.")
    held = {k: sermon.get(k) or "" for k in ("title", "passage", "speaker", "date", "series")}
    held["day"] = services.long_date(held["date"]) if held["date"] else ""
    must: list[dict] = []
    _must(must, held["title"], "title", "the sermon's title")
    shown = ((look or {}).get("card") or {}).get("show") or ("passage", "speaker")  # which details the church has on its card
    if "passage" in shown:
        _must(must, held["passage"], "detail", "the sermon's passage")
    if "speaker" in shown:
        _must(must, held["speaker"], "detail", "the sermon's speaker")
    return {"sermon": held}, must


def _licence(settings: dict | None) -> str:
    """The church's licence number for showing songs' words, from the slides' settings."""
    if settings is None:
        from .. import tools

        tool = tools.every().get("make-presentation")
        settings = tools.settings_for(tool) if tool else {}
    return str(settings.get("ccli_licence") or "")


def slides(week: dict, look: dict, settings: dict | None = None) -> tuple[dict, list[dict]]:
    from .. import services, songs

    service = week["service"]
    number = _licence(settings)
    shown = look["slides"].get("readings", "words") == "words"
    blank = {"label": "", "title": "", "detail": "", "credits": [], "units": [], "parts": []}
    moments = [{**blank, "kind": "title", "title": service["name"], "detail": " \u00b7 ".join(filter(None, (services.long_date(service["date"]), service.get("season"))))}]
    must: list[dict] = []
    for n, line in enumerate(service["lines"]):
        sings = line.get("sings") or {}
        if sings.get("parts"):
            parts = []
            for p, (part, _again) in enumerate(sings["parts"]):
                name = songs.part_name(part)
                parts.append({"name": name, "units": [{**_unit({"text": text}), "sentences": []} for text in part["lines"] if text.strip()]})
                for text in part["lines"]:
                    _must(must, text, "words", f"a line of {line.get('title') or line['label']} ({name})", kind="sung", group=f"{n}.{p}", of=len(part["lines"]))
            credits = list(sings.get("credits") or [])
            if number and sings.get("ccli"):  # the church's licence, with a song that is under one
                credits.append(f"CCLI Licence No. {number}")
            for text in credits:
                _must(must, text, "small", f"whose {line.get('title') or line['label']} is")
            moments.append({**blank, "kind": "song", "label": line["label"], "title": line.get("title") or line["label"], "credits": credits, "parts": parts})
        elif line.get("kind") == "sermon":
            title = line.get("title") or line["label"]
            moments.append({**blank, "kind": "sermon", "label": line["label"], "title": title, "detail": " \u00b7 ".join(filter(None, (line.get("passage"), line.get("led_by"))))})
            _must(must, line.get("title"), "title", "the sermon's title")
            _must(must, line.get("passage"), "small", "the sermon's passage")
            _must(must, line.get("led_by"), "small", "the sermon's speaker")
        else:
            read, after = line.get("words") or [], line.get("after") or []
            if line.get("passage") and not shown and not any(services.peoples(p) for p in read):
                read = []  # the reading is not on the screen; what all say after it is
                after = after if any(services.peoples(p) for p in after) else []
            said = [*read, *after]
            if not said:
                # A line with nothing to show has a slide with its name, so that the words before it do not
                # stay up through it; a church that would rather have none says so ([slides] lines = "words").
                if look["slides"].get("lines", "all") == "all" and not line.get("when"):
                    moments.append({**blank, "kind": "title", "label": line["label"], "title": line["label"], "detail": line.get("title") or line.get("passage") or ""})
                    _must(must, line["label"], "small", "a line of the order of service")
                continue
            units = [_unit(p) for p in said]
            for unit in units:
                _must(must, unit["text"], "words", f"the words of {line['label']}", kind="said" if not line.get("passage") else "read", everyone=unit["all"], pieces=unit["sentences"], group=str(n))
            moments.append({**blank, "kind": "reading" if line.get("passage") else "words", "label": line["label"], "title": line.get("passage") or line["label"], "units": units})
    never = [text for line in service["lines"] if (text := line.get("notes"))] + ([service["notes"]] if service.get("notes") else [])
    return {"moments": moments, "never": never}, must


def bulletin_must(data: dict) -> list[dict]:
    """What a bulletin has to show, from what its templates were given."""
    must: list[dict] = []
    orders = [block for block in data["blocks"] if block.get("is") == "order"]
    if not orders:
        return must  # it prints no order of service: a sheet of the church's own words
    outside = any(block.get("outside", True) for block in orders)  # whether what is before and after the service is printed is the church's choice
    service = data["services"][0]
    for n, line in enumerate(service["lines"]):
        if line.get("when") and not outside:
            continue
        _must(must, line["label"], "words", "a line of the order of service")
        for part in (*line["words"], *line["after"]):
            # What one voice says or reads may run over a page; what everyone says is kept whole.
            _must(must, part["text"], "words", f"the words of {line['label']}", kind="said", everyone=part["all"], group=str(n), breaks=not part["all"])
        for p, part in enumerate(line["parts"]):
            for text in part["lines"]:
                _must(must, text, "words", f"a line of {line['title'] or line['label']} ({part['name']})", kind="sung", group=f"{n}.{p}", of=len(part["lines"]))
    return must


# Drawing ------------------------------------------------------------------------------------------------


@dataclass
class Drawn:
    item: str
    pdf: bytes
    pages: list  # PIL pictures, as they are
    grounds: list  # the same without any words: what is behind them
    data: dict
    must: list[dict]
    scale: float  # pixels to a point, in the pictures
    told: list[str] = field(default_factory=list)  # what Typst warned of
    size: float | None = None
    notes: list[str] = field(default_factory=list)  # what a person should know, and is no fault
    sheets: bytes | None = None  # a bulletin on its sheets of paper, ready to print
    seen: object = None  # of a clip: its moments, and every word of it (kit/stage/run.py)
    source: Path | None = None  # of a clip: what draws it
    shapes: list = field(default_factory=list)  # of a card: the lines and shapes alone, without words and pictures


def font_places(at: Path | None = None) -> list[str]:
    return [str(p) for p in (KIT_FONTS, folder(at) / "fonts") if p.is_dir()]


def fonts(at: Path | None = None):
    import typst

    return steady(lambda: typst.Fonts(include_system_fonts=False, include_embedded_fonts=False, font_paths=font_places(at)))


def families(at: Path | None = None) -> dict[str, set]:
    """Each family there is to draw with, and the weights it has."""
    held: dict = {}
    for info in fonts(at).fonts():
        held.setdefault(info.family, set()).add(f"{info.weight}{' italic' if 'talic' in str(info.style) else ''}")
    return held


def _plainly(err: Exception, root: Path) -> str:
    said = str(getattr(err, "message", "") or err)
    where = ""
    for diagnostic in (getattr(err, "diagnostic", None), err):
        text = str(diagnostic or "")
        if found := re.search(r"([\w./\\-]+\.typ):(\d+):(\d+)", text):
            path = found[1].replace("\\", "/")
            where = f" ({path[path.find('design/templates'):] if 'design/templates' in path else path.split('/')[-1]}, line {found[2]})"
            break
    hints = getattr(err, "hints", None) or []
    return f"The template cannot be drawn{where}: {said}" + "".join(f"\n  hint: {h}" for h in hints)


STRUCTURE = {"kind", "item", "art", "logo", "date", "when", "posture", "page", "block", "is", "size", "file", "picture", "picture_place", "qr", "service", "layout", "align", "id"}
FREE = {"title", "text", "words", "label", "detail", "qr_words", "name", "note", "beside", "who", "direction", "day", "times", "place", "season", "theme", "credits", "lines", "shown",
        "serving", "role", "people", "location", "led_by"}


def scrambled(value, made: set, key: str = "", free: bool = True):
    """The same data with every word replaced by one nobody would write, so that the words a
    template draws of its own can be told from the week's. `free` false: only what is known
    to be words is changed, in data that holds a template's own switches as well."""
    if isinstance(value, dict):
        return {k: v if k in ("design", "paper", "fonts", "letters", "plain", "ink", "page") and isinstance(v, (dict, str))
                else scrambled(v, made, k, free and k not in ("settings", "blocks") or k in ("postures", "shown")) for k, v in value.items()}
    if isinstance(value, list):
        return [scrambled(v, made, key, free) for v in value]
    if not isinstance(value, str) or key in STRUCTURE or value.startswith("/") or not free and key not in FREE and " " not in value.strip():
        return value

    def one(found) -> str:
        n, word = len(made), "zq"
        while True:
            word += "bcdfghjklmnp"[n % 12]
            n //= 12
            if not n:
                break
        made.add(word + "x")
        return word + "x"

    return re.sub(r"[^\W\d_]+", one, value)


def own_words(item: str, week: dict, at: Path | None = None, **how) -> list[str]:
    """The words the template draws that are not data: found by drawing it with data in
    which every word is nonsense. Of a clip every text it draws is known, with what it is."""
    from . import checks

    if item == "clip":
        from ..stage.checks import standing

        drawn = draw(item, week, at, **{**how, "quick": True})
        return standing(drawn.seen, drawn.data["held"])
    made: set = set()
    drawn = draw(item, week, at, scramble=made, **{**how, "quick": True})  # the words alone: no picture of it is looked at
    out = []
    for word in checks.read(drawn.pdf).words:
        if not (word.text in made or word.text.isdigit() or checks._made_of(word.text, made) or word.shadow):
            out.append(word.seen.strip(checks.JOINS))
    return list(dict.fromkeys(out))


def _readable(look: dict) -> dict:
    """Colours for the kit's plain items that can always be read, from the church's own."""
    from ..colours import READABLE, readable

    colours = look["colors"]
    ground = colours["band"]
    words = readable(ground, [colours.get("band-text")], READABLE)
    return {"ground": ground, "words": words, "accent": readable(ground, [colours.get("accent"), (colours.get("dark") or {}).get("accent"), words], READABLE),
            "quiet": readable(ground, [colours.get("band-muted"), words], READABLE)}


def _church(at: Path | None) -> dict:
    """Who the church is, for a template: its name, town and address."""
    path = (at or ROOT) / "church.toml"
    held = tomllib.loads(path.read_text(encoding="utf-8")).get("church", {}) if path.is_file() else {}
    return {"name": "", "location": "", "url": "", **{k: v for k, v in held.items() if isinstance(v, (str, int, float, bool))}}


def _fonts_for(look: dict, at: Path | None, notes: list[str]) -> dict:
    """The church's fonts, each one that there are files for. One the website has and a
    program has no file of is drawn in the kit's own, and that is said."""
    have = families(at)
    plain = {re.sub(r"[\s_-]", "", name).casefold(): name for name in have}
    out = dict(look["fonts"])
    for role, name in look["fonts"].items():
        found = plain.get(re.sub(r"[\s_-]", "", str(name)).casefold())
        if found is None:
            notes.append(f"the church's font {name} (`{role}` under [fonts] in design/design.toml) has no file in design/fonts/, so Figtree is drawn in its place. "
                         "Bring its files in: uv run kit design take FILE-OR-ADDRESS. docs/design-language.md, \"Fonts\", says where a Google font's separate files are")
        out[role] = found or "Figtree"
    return out


@lru_cache(maxsize=8)
def _letters(places: tuple) -> frozenset:
    """Every letter that some font here can draw."""
    from fontTools.ttLib import TTCollection, TTFont

    have: set = set()
    for place in places:
        for path in sorted(Path(place).glob("*")):
            try:
                if path.suffix.lower() in (".ttf", ".otf"):
                    have |= set(TTFont(str(path), lazy=True).getBestCmap() or ())
                elif path.suffix.lower() in (".ttc", ".otc"):
                    for font in TTCollection(str(path), lazy=True).fonts:
                        have |= set(font.getBestCmap() or ())
            except Exception:  # not a font that can be read: `uv run kit design fonts` says so
                continue
    return frozenset(have)


def lacking(text: str, at: Path | None = None) -> list[str]:
    """The letters of a text that no font here can draw, each once: the kit's fonts and the
    church's have the Latin, Greek and Cyrillic letters, and none of Chinese, Korean or Arabic."""
    have = _letters(tuple(font_places(at)))
    return list(dict.fromkeys(c for c in text if not c.isspace() and ord(c) > 0x20 and ord(c) not in have and unicodedata.category(c)[0] in "LN"))


def template_of(item: str, at: Path | None = None) -> Path:
    """The church's template for a card or the slides; the kit's plain one until it has one."""
    own = folder(at) / "templates" / source_of(item)
    return own if own.is_file() else PLAIN / "templates" / source_of(item)


def draw(item: str, week: dict, at: Path | None = None, template: Path | None = None, plain: bool = False, scramble: set | None = None, look: dict | None = None,
         settings: dict | None = None, quick: bool = False, resources: Path | None = None, shapes: bool = False, times: list[float] | None = None) -> Drawn:
    """One item for one week. `template` draws with another file than the church's: the
    week's own (for a bulletin, the week's own design folder). `plain` draws the kit's plain
    one, in the church's colours: what goes out when the church's cannot. `quick` leaves out
    the pictures. `shapes` draws the lines and shapes alone of slides too, as is always done of a card. `times`: of a clip, the moments to draw."""
    if item not in DRAWN:
        raise Stop(f"There is nothing to draw of {item!r}. The items: {', '.join(DRAWN)}.")
    if look is None:
        look = whole_look(at)
    if item == "clip":
        from . import clips

        source = PLAIN / "templates" / "clip.py" if plain else Path(template) if template else template_of(item, at)
        if not source.is_file():
            raise Stop(f"There is no {source}.")
        drawn = clips.draw(week, look, at, source, quick=quick, times=times)
        drawn.source = source
        return drawn
    if item == "bulletin":
        return _bulletin(week, at, plain, scramble, settings, template, quick, resources, look if template is not None else None)
    import typst

    notes: list[str] = []
    held, must = card(week, look) if item == "card" else slides(week, look, settings)
    source = PLAIN / "templates" / f"{item}.typ" if plain else Path(template) if template else template_of(item, at)
    if not source.is_file():
        raise Stop(f"There is no {source}.")
    root = Path(tempfile.mkdtemp(prefix="design-"))
    try:
        if folder(at).is_dir():
            shutil.copytree(folder(at), root / "design", ignore=shutil.ignore_patterns("approved", "collection", "examples", "dropped", "website", "bulletin", "fonts", "*.md"))
        (root / "design" / "templates").mkdir(parents=True, exist_ok=True)
        if plain or template or not (folder(at) / "templates" / f"{item}.typ").is_file():
            for beside in source.parent.glob("*.typ"):  # a template may import others beside it
                if beside.stem not in DRAWN:
                    shutil.copy(beside, root / "design" / "templates" / beside.name)
            shutil.copy(source, root / "design" / "templates" / f"{item}.typ")
        shutil.copy(HERE / "kit.typ", root / "kit.typ")
        art = None
        wanted = look["card"].get("picture", "weekly")
        picture = week.get("art") if item == "card" and wanted != "none" else None
        if item == "card" and wanted not in ("weekly", "none"):
            # One picture for every week: a made-up week is drawn over it too, and not over the kit's own.
            picture = str(folder(at) / "art" / wanted)
        if picture:
            path = Path(picture)
            if not path.is_file():
                raise Stop(f"The card's picture is not there: {path}")
            (root / "week").mkdir()
            shutil.copy(path, root / "week" / f"art{path.suffix.lower()}")
            art = f"/week/art{path.suffix.lower()}"
        logo = look.get(item, {}).get("logo") or look.get("logo") or ""
        logo = f"/design/art/{logo}" if logo and (root / "design" / "art" / logo).is_file() and Path(logo).suffix.lower() in (".svg", ".png", ".jpg", ".jpeg") else None
        data = {"item": item, "church": _church(at), "design": {**look, "colors": {**look["colors"], "dark": look["dark"]}, "fonts": _fonts_for(look, at, notes)}, "plain": _readable(look), "ink": inks(look)[0], "art": art, "logo": logo, **held}
        if scramble is not None:
            data = scrambled(data, scramble)
        (root / "data.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        (root / "main.typ").write_text(MAIN % item, encoding="utf-8")
        (root / "shapes.typ").write_text(SHAPES % item, encoding="utf-8")
        scale = SIZES.get(look["slides"].get("size", 1080), 1.0) if item == "slides" else look["card"].get("width", 1920) / 1920
        found = fonts(at)

        def press(fmt: str, main: str = "main.typ", **inputs):
            compiler = typst.Compiler(str(root / main), root=str(root), font_paths=found, ignore_system_fonts=True, sys_inputs={k: str(v) for k, v in inputs.items()})
            return compiler.compile_with_warnings(format=fmt, ppi=72 * scale if fmt == "png" else None)

        try:
            pdf, warned = steady(lambda: press("pdf"))
            if scramble is not None or quick:
                return Drawn(item, pdf, [], [], data, must, scale, [], None, notes)
            pages = steady(lambda: press("png"))[0]
            grounds = steady(lambda: press("png", ground=1))[0]
            lines = steady(lambda: press("png", "shapes.typ"))[0] if item == "card" or shapes else []
        except typst.TypstError as err:
            raise Stop(_plainly(err, root)) from None
        as_list = lambda made: made if isinstance(made, list) else [made]
        told = list(dict.fromkeys(str(getattr(w, "message", w)) for w in warned or []))
        opened = lambda made: [Image.open(io.BytesIO(p)).convert("RGB") for p in as_list(made)]
        return Drawn(item, pdf, opened(pages), opened(grounds), data, must, scale, told, None, notes, shapes=opened(lines))
    finally:
        shutil.rmtree(root, ignore_errors=True)


_LOADING = threading.Lock()


def pictures(pdf: bytes, scale: float) -> list:
    """Each page of a PDF as a picture."""
    import pypdfium2

    from .checks import PDFIUM

    with PDFIUM:
        doc = pypdfium2.PdfDocument(pdf)
        return [doc[n].render(scale=scale).to_pil().convert("RGB") for n in range(len(doc))]


def _bulletin(week: dict, at: Path | None, plain: bool, scramble: set | None, settings: dict | None, design: Path | None, quick: bool, resources: Path | None = None,
              look: dict | None = None) -> Drawn:
    """The bulletin, by the tool that prints it, with what the checks need of it."""
    from .. import RESOURCES, bulletins, tools
    from ..settings import settings as church

    if at is not None and Path(at).resolve() != ROOT.resolve():
        raise Stop("A bulletin is drawn for the church this copy of the kit is working in.")
    tool = tools.get("make-bulletin")
    with _LOADING:  # several weeks are drawn at once, and a tool's code is loaded once
        maker = tools.module(tool)
    given = dict(settings or tools.settings_for(tool))
    try:
        if plain:
            given["design"] = bulletins.design("classic")
        elif design is not None:
            given["design"] = bulletins.chosen(Path(design))
    except ValueError as err:
        raise Stop(str(err)) from None
    kept: dict = {}
    whose = church()
    if look is not None:  # another look than the church's: a starting point seen in its own colours
        whose = {**whose, "branding": {**(whose.get("branding") or {}), "colors": look["colors"]}}

    def alter(data: dict) -> dict:
        kept["data"] = scrambled(data, scramble, free=False) if scramble is not None else data
        return kept["data"]

    with tempfile.TemporaryDirectory(prefix="design-") as made:
        try:
            _, told, printed = maker.bulletin(week["service"], whose, given, resources or RESOURCES / "make-bulletin", Path(made) / "bulletin.pdf", lambda line: kept.setdefault("log", []).append(line),
                                              made_up=bool(week.get("made_up")), alter=alter, ground=scramble is None and not quick)
        except Busy:
            raise
        except SystemExit as err:
            raise Stop(str(err)) from None
        sheets = (Path(made) / "bulletin.pdf").read_bytes()
    never = [text for line in week["service"]["lines"] if (text := line.get("notes"))] + ([week["service"]["notes"]] if week["service"].get("notes") else [])
    data = {**kept["data"], "never": never}
    scale, notes = 3.0, [t for t in told if t not in printed.warned]  # three dots to a point: at two, the small print and a page's number measure fainter than they are
    if scramble is not None or quick:
        return Drawn("bulletin", printed.pages, [], [], data, bulletin_must(data), scale, [], printed.size, notes, sheets)
    return Drawn("bulletin", printed.pages, pictures(printed.pages, scale), pictures(printed.ground, scale), data, bulletin_must(data), scale, list(printed.warned), printed.size, notes, sheets)


def sheet(pictures: list, across: int, wide: int, names: list[str] | None = None) -> Image.Image:
    """Many pictures on one, small, to look over at once."""
    from PIL import ImageDraw

    if not pictures:
        return Image.new("RGB", (wide, wide // 2), "white")
    gap, label = 10, 22 if names else 0
    thumbs = [p.resize((wide, round(p.height * wide / p.width))) for p in pictures]
    tall = max(t.height for t in thumbs)
    down = -(-len(thumbs) // across)
    out = Image.new("RGB", (across * (wide + gap) + gap, down * (tall + gap + label) + gap), "#808080")
    pen = ImageDraw.Draw(out)
    for n, thumb in enumerate(thumbs):
        x, y = gap + (n % across) * (wide + gap), gap + (n // across) * (tall + gap + label)
        out.paste(thumb, (x, y + label))
        if names:
            pen.text((x + 2, y + 4), names[n], fill="white")
    return out
