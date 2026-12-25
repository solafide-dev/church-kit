"""Fill a church's template with a week's data, by code alone: a card, a deck of slides or a
bulletin. The template is the church's (design/templates/<item>.typ); what goes into it is
worked out here, the same way for every church, with a list of what has to be found on what
comes out. Nothing here knows what anything looks like."""

from __future__ import annotations

import importlib.util
import io
import json
import re
import shutil
import tempfile
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import typst
from PIL import Image

from kit import services, songs

HERE = Path(__file__).parent
ITEMS = ("card", "slides", "bulletin")
PAPERS = {"half-letter": (396, 612), "letter": (612, 792), "a5": (419.53, 595.28), "a4": (595.28, 841.89), "legal": (612, 1008)}
MAIN = """#show text: it => if sys.inputs.at("ground", default: "") == "1" { hide(it) } else { it }
#include "/design/templates/%s.typ"
"""


class Stop(SystemExit):
    """Something a person or an agent has to put right, said plainly."""


def rules(item: str) -> dict:
    return tomllib.loads((HERE / "items" / f"{item}.toml").read_text(encoding="utf-8"))


def _prepare():
    """The bulletin's own working-out of a service's lines, which 0.8 has already."""
    spec = importlib.util.spec_from_file_location("bulletin_prepare", HERE.parent.parent / "tools" / "make-bulletin" / "prepare.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def church(at: Path) -> dict:
    return tomllib.loads((at / "church.toml").read_text(encoding="utf-8"))


def design(at: Path) -> dict:
    path = at / "design" / "design.toml"
    if not path.exists():
        raise Stop(f"There is no {path}. Begin with: ./kit design start")
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as err:
        raise Stop(f"design/design.toml cannot be read: {err}")


def week(path: Path) -> dict:
    """A week as it is kept: {"service": an order of service, "sermon": a sermon's details,
    "art": a picture for the card}. The words of its passages are found here."""
    held = json.loads(path.read_text(encoding="utf-8"))
    if held.get("service"):
        service = held["service"]
        service = {**service, "passage_words": services.find_words(service["lines"], "bsb")[0]}
        held["service"] = services.whole(service)
    if not held.get("sermon") and held.get("service"):
        line = next((l for l in held["service"]["lines"] if l.get("kind") == "sermon"), None)
        if line:
            held["sermon"] = {"title": line.get("title", ""), "passage": line.get("passage", ""), "speaker": line.get("led_by", ""),
                              "date": held["service"]["date"], "series": line.get("series", "")}
    if held.get("art"):
        held["art"] = str((path.parent / held["art"]).resolve())
    return held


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
    text = part.get("text", "").strip()
    return {"text": text, "who": services.who(part), "all": services.peoples(part), "verse": str(part.get("verse", "")),
            "direction": part.get("direction", ""), "sentences": _sentences(text), "more": False}


def card(week: dict) -> tuple[dict, list[dict]]:
    sermon = week.get("sermon")
    if not sermon or not sermon.get("title"):
        raise Stop("A card needs a sermon with a title, and this week has none.")
    held = {k: sermon.get(k) or "" for k in ("title", "passage", "speaker", "date", "series")}
    held["day"] = services.long_date(held["date"]) if held["date"] else ""
    must: list[dict] = []
    _must(must, held["title"], "title", "the sermon's title")
    _must(must, held["passage"], "detail", "the sermon's passage")
    _must(must, held["speaker"], "detail", "the sermon's speaker")
    return {"sermon": held}, must


def slides(week: dict, look: dict) -> tuple[dict, list[dict]]:
    service = week["service"]
    shown = (look.get("slides") or {}).get("readings", "words") == "words"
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
                continue
            units = [_unit(p) for p in said]
            for unit in units:
                _must(must, unit["text"], "words", f"the words of {line['label']}", kind="said" if not line.get("passage") else "read", everyone=unit["all"], pieces=unit["sentences"], group=str(n))
            moments.append({**blank, "kind": "reading" if line.get("passage") else "words", "label": line["label"], "title": line.get("passage") or line["label"], "units": units})
    never = [text for line in service["lines"] if (text := line.get("notes"))] + ([service["notes"]] if service.get("notes") else [])
    return {"moments": moments, "never": never}, must


def bulletin(week: dict, look: dict) -> tuple[dict, list[dict]]:
    given = {"songs": "words", "readings": "reference", "hymnal": "", "leaders": False, "posture": "words", "ccli_licence": "", "paper": "half-letter", "fold": True,
             "postures": {"stand": "stand", "sit": "sit", "kneel": "kneel", "star": "Please stand, if you are able."}, **(look.get("bulletin") or {})}
    if given["paper"] not in PAPERS:
        raise Stop(f"design.toml names the paper {given['paper']!r}. There are: {', '.join(PAPERS)}.")
    raw = week["service"]
    service = _prepare().service_for(raw, given)
    must: list[dict] = []
    _must(must, service["name"], "small", "the service's name")
    _must(must, service["day"], "small", "the service's day")
    for n, line in enumerate(service["lines"]):
        _must(must, line["label"], "words", "a line of the order of service")
        _must(must, line["detail"], "words", f"what {line['label']} is")
        if line["kind"] == "sermon":
            _must(must, line["led_by"], "words", "who preaches")
        for part in (*line["words"], *line["after"]):
            _must(must, part["text"], "words", f"the words of {line['label']}", kind="said", everyone=part["all"], group=str(n))
        for p, part in enumerate(line["parts"]):
            for text in part["lines"]:
                _must(must, text, "words", f"a line of {line['title'] or line['label']} ({part['name']})", kind="sung", group=f"{n}.{p}", of=len(part["lines"]))
    width, height = PAPERS[given["paper"]]
    never = [text for line in raw["lines"] if (text := line.get("notes"))] + ([raw["notes"]] if raw.get("notes") else [])
    return {"service": service, "paper": {"width": width, "height": height}, "fold": bool(given["fold"]), "never": never}, must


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


def fonts(at: Path) -> typst.Fonts:
    return typst.Fonts(include_system_fonts=False, include_embedded_fonts=True, font_paths=[str(at / "design" / "fonts")])


def _plainly(err: Exception, root: Path) -> str:
    said = str(getattr(err, "message", "") or err)
    where = ""
    for diagnostic in (getattr(err, "diagnostic", None), err):
        text = str(diagnostic or "")
        if (found := re.search(r"([\w./\\-]+\.typ):(\d+):(\d+)", text)):
            path = found[1].replace("\\", "/")
            where = f" ({path[path.find('design/templates'):] if 'design/templates' in path else path.split('/')[-1]}, line {found[2]})"
            break
    hints = getattr(err, "hints", None) or []
    return f"The template cannot be drawn{where}: {said}" + "".join(f"\n  hint: {h}" for h in hints)


STRUCTURE = {"kind", "item", "art", "date", "when", "posture"}


def scrambled(value, made: set, key: str = ""):
    """The same data with every word replaced by one nobody would write, so that the words a
    template draws of its own can be told from the week's."""
    if isinstance(value, dict):
        return {k: v if k in ("design", "paper") else scrambled(v, made, k) for k, v in value.items()}
    if isinstance(value, list):
        return [scrambled(v, made, key) for v in value]
    if not isinstance(value, str) or key in STRUCTURE:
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


def own_words(at: Path, item: str, week: dict) -> list[str]:
    """The words the church's template draws that are not data: found by drawing it with
    data in which every word is nonsense."""
    from . import checks

    made: set = set()
    drawn = draw(at, item, week, scramble=made)
    out = []
    for word in checks.read(drawn.pdf).words:
        if not (word.text in made or word.text.isdigit() or checks._made_of(word.text, made) or word.shadow):
            out.append(word.seen.strip(checks.JOINS))
    return list(dict.fromkeys(out))


def draw(at: Path, item: str, week: dict, plain: bool = False, scramble: set | None = None) -> Drawn:
    """One item for one week. `plain` draws the kit's own plain template in the church's
    place: what goes out when the church's cannot."""
    look = tomllib.loads((HERE / "plain" / "design.toml").read_text(encoding="utf-8")) if plain else design(at)
    held, must = {"card": lambda: card(week), "slides": lambda: slides(week, look), "bulletin": lambda: bulletin(week, look)}[item]()
    template = (HERE / "plain" if plain else at / "design" / "templates") / f"{item}.typ"
    if not template.exists():
        raise Stop(f"There is no design/templates/{item}.typ. Begin with: ./kit design start {item}")
    root = Path(tempfile.mkdtemp(prefix="design-"))
    try:
        if plain:
            (root / "design" / "templates").mkdir(parents=True)
            shutil.copy(template, root / "design" / "templates" / template.name)
            found = typst.Fonts(include_system_fonts=False, include_embedded_fonts=True, font_paths=[str(HERE.parent.parent / "tools" / "make-bulletin" / "fonts")])
        else:
            shutil.copytree(at / "design", root / "design", ignore=shutil.ignore_patterns("approved", "liked", "dropped", "*.md"))
            found = fonts(at)
        shutil.copy(HERE / "kit.typ", root / "kit.typ")
        art = None
        if item == "card" and week.get("art") and (look.get("card") or {}).get("art", "weekly") != "none":
            source = Path(week["art"])
            if not source.is_file():
                raise Stop(f"This week's picture is not there: {source}")
            (root / "week").mkdir()
            shutil.copy(source, root / "week" / f"art{source.suffix.lower()}")
            art = f"/week/art{source.suffix.lower()}"
        data = {"item": item, "church": church(at), "design": look, "art": art, **held}
        if scramble is not None:
            data = scrambled(data, scramble)
        (root / "data.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        (root / "main.typ").write_text(MAIN % item, encoding="utf-8")
        screen = item != "bulletin"
        scale = 1.0 if screen else 3.0

        def press(fmt: str, **inputs):
            compiler = typst.Compiler(str(root / "main.typ"), root=str(root), font_paths=found, ignore_system_fonts=True, sys_inputs={k: str(v) for k, v in inputs.items()})
            return compiler.compile_with_warnings(format=fmt, ppi=72 * scale if fmt == "png" else None)

        try:
            size, more = None, {}
            if not screen:
                sizes = sorted((look.get("bulletin") or {}).get("sizes") or [10], reverse=True)
                missing = lambda n: -n % 4 if data["fold"] else 0
                counted = {s: len(_pages(press("pdf", size=s)[0])) for s in sizes}
                fewest = min(n + missing(n) for n in counted.values())
                size = next(s for s in sizes if counted[s] + missing(counted[s]) == fewest)
                more = {"size": size, "pad": missing(counted[size])}
            pdf, warned = press("pdf", **more)
            if scramble is not None:
                return Drawn(item, pdf, [], [], data, must, scale, [], size)
            pages = press("png", **more)[0]
            grounds = press("png", ground=1, **more)[0]
        except typst.TypstError as err:
            raise Stop(_plainly(err, root))
        as_list = lambda made: made if isinstance(made, list) else [made]
        told = list(dict.fromkeys(str(getattr(w, "message", w)) for w in warned or []))
        return Drawn(item, pdf, [Image.open(io.BytesIO(p)).convert("RGB") for p in as_list(pages)],
                     [Image.open(io.BytesIO(p)).convert("RGB") for p in as_list(grounds)], data, must, scale, told, size)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def _pages(pdf: bytes) -> list:
    import pypdfium2

    return list(range(len(pypdfium2.PdfDocument(pdf))))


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
