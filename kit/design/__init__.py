"""The church's look: one folder, design/, that every tool reads.

    design/design.toml     colours, fonts and the logo, said once; and for each item (the
                           sermon's card, the slides, the bulletin, the website) which way it
                           is made and what only that item has
    design/language.md     the look in words: what the church said, and has said since
    design/templates/      card.typ, slides.typ and clip.py: what draws them
    design/bulletin.toml   the bulletin's shape; design/bulletin/ holds its templates
    design/website/        the website's own files: icons, a stylesheet, page templates
    design/fonts/, art/    the church's fonts, its logo and its pictures
    design/collection/     what the church has said yes to of an item made new each week, with what drew each
    design/approved/       each yes to a design that code fills, written by the kit alone

This module reads the folder and says nothing of what anything looks like. Drawing is
engine.py, what is wrong with a drawing is checks.py. An item that code fills has a design with
a yes and a lock (lock.py); one that is made new each week has a collection (collection.py).
"""

from __future__ import annotations

import copy
import tomllib
from pathlib import Path

from .. import KIT, ROOT

HERE = Path(__file__).parent
FOLDER = ROOT / "design"
KIT_FONTS = KIT / "tools" / "make-bulletin" / "fonts"

# What is made in the church's look. The website is always made by code.
ITEMS = ("card", "slides", "bulletin", "clip", "website")
DRAWN = ("card", "slides", "bulletin", "clip")
SOURCE = {"clip": "clip.py"}  # the file that draws it; of the others, ITEM.typ
WAYS = ("template", "weekly")
WAY = {"card": "weekly", "slides": "template", "bulletin": "template", "clip": "weekly", "website": "template"}
NAMES = {"card": "the sermon's card", "slides": "the slides", "bulletin": "the bulletin", "clip": "the clip", "website": "the website"}

# The colours every item can count on, as the website has them when a church says nothing.
COLOURS = {"bg": "#f5f6f8", "surface": "#ffffff", "text": "#15171a", "muted": "#626975", "line": "#e2e5ea", "accent": "#1a7fc8", "accent-soft": "#e4f1fb",
           "band": "#0a0a0b", "band-text": "#ffffff", "band-muted": "#a3a8b0", "band-line": "#26282c", "on-accent": "#ffffff"}
# And in dark mode, where the website's style.css has another: tests/test_design.py holds this to it.
DARK = {"bg": "#111214", "surface": "#1a1c1f", "text": "#eceef1", "muted": "#9ba2ad", "line": "#2b2e33", "accent": "#56b4f2", "accent-soft": "#152c3d", "band": "#000000"}
FONTS = {"display": "Figtree", "body": "Figtree"}
KITS_FAMILIES = ("Figtree", "EB Garamond", "Bebas Neue", "Anton")  # what comes with the kit in KIT_FONTS; tests/test_design.py holds this to the files

CARD = {"way": "weekly", "picture": "weekly", "options": 1, "width": 1920, "height": 1080}
SLIDES = {"way": "template", "size": 1080, "readings": "words", "lines": "all"}
SIZES = {1080: 1.0, 1440: 4 / 3, 2160: 2.0}


class Stop(SystemExit):
    """Something a person or an agent has to put right, said plainly."""


class Busy(Stop):
    """The machine could not draw just now. It says nothing of the design, and nothing is kept of it."""


def folder(at: Path | None = None) -> Path:
    return (at or ROOT) / "design"


def exists(at: Path | None = None) -> bool:
    return (folder(at) / "design.toml").is_file()


def read(at: Path | None = None) -> dict:
    """design/design.toml as it is written; {} when there is none yet."""
    path = folder(at) / "design.toml"
    if not path.is_file():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as err:
        raise Stop(f"design/design.toml cannot be read: {err}") from None


def _first(family: str) -> str:
    """The first font of a list as a web page names them: '"Lora", Georgia, serif' is Lora."""
    return str(family or "").split(",")[0].strip().strip("\"'")


def branding(look: dict, at: Path | None = None) -> dict:
    """The look as the website reads it: what was [branding] in church.toml before 0.8, built
    from the design folder, so that every page comes out as it did."""
    web = look.get("website") or {}
    out = {k: web[k] for k in ("wordmark_bold", "wordmark_plain", "theme", "stylesheet", "templates", "style") if k in web}
    if web.get("assets"):  # a folder of the church's own choosing, which holds more than the website's files
        out["assets"] = str(web["assets"])
    elif (folder(at) / "website").is_dir():
        out["assets"] = "design/website"
    if "logo" in web:  # the website's own, in its own folder; the logo for what is drawn (design/art/) is another file
        out["logo"] = web["logo"]
    if look.get("colors"):
        out["colors"] = copy.deepcopy(look["colors"])
    # A web page has to load a font from somewhere, which [fonts] does not say: so the website's fonts are
    # [website.fonts] alone, and with none said it keeps its theme's.
    fonts = dict(web.get("fonts") or {})
    if fonts:
        out["fonts"] = fonts
    return out


def look(at: Path | None = None, church: dict | None = None, said: dict | None = None) -> dict:
    """The design whole, with what is left unsaid filled in: every colour, a font for each
    role, each item's way. `church` is the church's settings, for one that has not moved
    its [branding] to the folder yet. `said` is another design.toml than the church's, read
    already: a starting point's."""
    given = said is not None
    said = read(at) if said is None else said
    if church is None and not said and not given:
        try:  # a church that has not moved its look to the folder yet
            from ..settings import load

            church = load((at or ROOT) / "church.toml")
        except (SystemExit, OSError):
            church = {}
    old = (church or {}).get("branding") or {}
    colours = {**COLOURS, **{k: v for k, v in (old.get("colors") or {}).items() if isinstance(v, str)}, **{k: v for k, v in (said.get("colors") or {}).items() if isinstance(v, str)}}
    fonts = {**FONTS, **{k: _first(v) for k, v in (old.get("fonts") or {}).items() if k in FONTS and _first(v)}, **{k: v for k, v in (said.get("fonts") or {}).items() if isinstance(v, str)}}
    chosen = {**((church or {}).get("branding") or {}).get("colors", {}), **(said.get("colors") or {})}
    out = {**said, "colors": colours, "dark": _dark(colours, chosen), "fonts": fonts, "logo": said.get("logo", "")}
    out["card"] = {**CARD, **(said.get("card") or {})}
    out["slides"] = {**SLIDES, **(said.get("slides") or {})}
    out["bulletin"] = {"way": "template", **(said.get("bulletin") or {})}
    out["clip"] = {"way": WAY["clip"], **(said.get("clip") or {})}
    out["website"] = {"way": "template", **(said.get("website") or {})}
    return out


def _dark(colours: dict, chosen: dict) -> dict:
    """The church's colours for a dark ground, whole: what it says under [colors.dark], and for a
    name it does not say there the kit's own for the dark. A colour the church chose for
    itself, its accent above all, is never the kit's blue in the dark: it stays the church's.
    Where the church's page is dark already, its colours are the dark ones."""
    from ..colours import contrast

    said = {k: v for k, v in (chosen.get("dark") if isinstance(chosen.get("dark"), dict) else {}).items() if isinstance(v, str)}
    try:
        if contrast("#ffffff", colours["bg"]) >= contrast("#000000", colours["bg"]):
            return {**colours, **said}
    except ValueError:  # not a colour: `problems` says so
        pass
    kits = {k: v for k, v in DARK.items() if k not in ("accent", "band") or k not in chosen}
    if "accent" in chosen or "accent" in said:  # the kit's wash is a wash of the kit's blue
        kits["accent-soft"] = said.get("surface", DARK["surface"])
    return {**colours, **kits, **said}


GROUNDS = {"band-text": ("band",), "band-muted": ("band",), "on-accent": ("accent",), "text": ("bg", "surface"), "muted": ("bg", "surface")}
INK = 4.7  # a little over the 4.5 that is asked, since the edge of a drawn letter is softer than its colour


def inks(held: dict) -> tuple[dict, list[str]]:
    """Each colour that words are set in, as it can be read on the ground it is meant for: the
    church's own where that can be read, and otherwise the nearest to it that can. And what
    to say of each that was passed over. `held` is the look, whole."""
    from ..colours import contrast

    colours, out, said = held["colors"], {}, []
    for name, grounds in GROUNDS.items():
        own = colours.get(name)
        behind = [colours[g] for g in grounds if isinstance(colours.get(g), str)]
        if not isinstance(own, str) or not behind:
            continue
        try:
            worst = min(behind, key=lambda g: contrast(own, g))
            if contrast(own, worst) >= INK:
                out[name] = own
                continue
            rgb = tuple(int(own.lstrip("#")[n:n + 2], 16) for n in (0, 2, 4)) if len(own) == 7 else None
            if rgb is None:
                continue
            pole = (0, 0, 0) if contrast("#000000", worst) >= contrast("#ffffff", worst) else (255, 255, 255)
            for step in range(1, 21):  # towards black or white, a twentieth at a time, as far as it has to go
                near = "#%02x%02x%02x" % tuple(round(c + (p - c) * step / 20) for c, p in zip(rgb, pole))
                if all(contrast(near, g) >= INK for g in behind):
                    break
            out[name] = near
            if name == "on-accent":
                continue  # the kit's own starting points set no words on the accent, and the website's buttons are its own affair
            said.append(f"`{name}` ({own}) is {contrast(own, worst):.1f} to 1 on `{grounds[behind.index(worst)]}` ({worst}), and words need 4.5: where a design sets words in it with "
                        f"ink(\"{name}\"), {near} is drawn, the nearest to it that can be read. Nothing has to be done. Only if the church wants its own colour there, make it darker or lighter under [colors] in design/design.toml")
        except ValueError:  # not a colour: `problems` says so
            continue
    return out, said


def can_draw() -> bool:
    """Whether the programs that draw and check are on this machine (`uv sync --extra services`).
    The machine that only checks the data and makes the website has none of them, and nothing
    it runs may need them."""
    try:
        import numpy  # noqa: F401
        import pypdfium2  # noqa: F401
        import typst  # noqa: F401
    except ImportError:
        return False
    return True


AS_SHIPPED = False  # set while the kit's own pages are written: they say what the kit does out of the box, in every church's copy


def way(item: str, at: Path | None = None) -> str:
    """How an item is made: "template", designed once and filled by code each week, or
    "weekly", made new each week by the agent."""
    if item == "website":
        return "template"
    if AS_SHIPPED:
        return WAY[item]
    return str((read(at).get(item) or {}).get("way") or WAY[item])


def problems(at: Path | None = None) -> list[str]:
    """What is wrong with design/design.toml, in plain words."""
    try:
        said = read(at)
    except Stop as err:
        return [str(err)]
    out = []
    for item in ITEMS:
        given = said.get(item)
        if given is not None and not isinstance(given, dict):
            out.append(f"design/design.toml: [{item}] is a table of settings")
            continue
        chosen = (given or {}).get("way", WAY[item])
        if chosen not in WAYS or item == "website" and chosen != "template":
            out.append(f"design/design.toml: [{item}] way is {chosen!r}. It is " + ("\"template\": the website is always made by code" if item == "website"
                       else "\"template\" (designed once, filled by code each week) or \"weekly\" (made new each week by the agent)"))
    card = said.get("card") or {}
    if not isinstance(card, dict):
        return out
    if "picture" in card and card["picture"] not in ("weekly", "none") and Path(str(card["picture"])).name != str(card["picture"]):
        out.append(f"design/design.toml: [card] picture is {card['picture']!r}. One picture for every week is a file in design/art/, named by its name alone: the church's yes is to what is in that folder")
    elif "picture" in card and card["picture"] not in ("weekly", "none") and not (folder(at) / "art" / str(card["picture"])).is_file():
        out.append(f"design/design.toml: [card] picture is {card['picture']!r}. It is \"weekly\" (a new one each week), \"none\", or a file in design/art/")
    if (said.get("slides") or {}).get("size", 1080) not in SIZES:
        out.append(f"design/design.toml: [slides] size is {said['slides']['size']!r}. It is 1080, 1440 or 2160: how many pixels high each slide is")
    for key, values in (("readings", ("words", "reference")), ("lines", ("all", "words"))):
        if (said.get("slides") or {}).get(key, values[0]) not in values:
            out.append(f"design/design.toml: [slides] {key} is {said['slides'][key]!r}. It is one of: {', '.join(values)}")
    for name, colour in (said.get("colors") or {}).items():
        if name in COLOURS and not (isinstance(colour, str) and len(colour) in (4, 7) and colour.startswith("#")):
            out.append(f"design/design.toml: [colors] {name} is {colour!r}. A colour is written \"#8a2f2f\"")
    return out


PLAIN = HERE / "starts" / "plain"
WERE_PLAIN = {"card": ("a2cd16879a4b23a8c6c3", "c0760b1331d924bdc280")}  # the kit's plain card as it was in 0.8.0 to 0.8.2, and in 0.8.3: a church's copy of it is still no design of the church's


def source_of(item: str) -> str:
    """The name of the file that draws an item: card.typ, slides.typ, clip.py."""
    return SOURCE.get(item, f"{item}.typ")


def is_plain(item: str, path: Path) -> bool:
    """Whether a template is the kit's plain one to the letter, as it is now or as it was."""
    import hashlib

    held = path.read_bytes().replace(b"\r\n", b"\n")
    return held == (PLAIN / "templates" / source_of(item)).read_bytes().replace(b"\r\n", b"\n") or hashlib.sha256(held).hexdigest()[:20] in WERE_PLAIN.get(item, ())


WERE_BLANK = """For people and for models. Programs do not read this file: what a program needs is in
design.toml and the templates. Keep it short enough to read every time.
(The look in words: what it should feel like, and what it must never be.)
(Newest first. Each with its date and who said it, in their own words where you can.
`uv run kit design remark` writes here.)
(What follows from that: colours, letters, where things go, what pictures suit. Name the
colour and the font as design.toml does.)
(For whoever makes the card's picture: where it comes from, what it shows, in what manner,
and what is never in it.)
(For the agent. What I tried, what the checks said, what I would do differently, how each
template is put together. Newest first.)"""  # what design/language.md had in it before a church wrote there, in 0.8.0 to 0.8.3


def in_words(at: Path | None = None) -> list[str]:
    """What a church has of its look beside a design: its look in words and the cards it chose,
    each as it is said in a sentence. Nothing for a church that has only the empty page."""
    from .commands import LANGUAGE

    out, page, chosen = [], folder(at) / "language.md", folder(at) / "examples"
    try:
        blank = {line.strip() for line in (LANGUAGE + WERE_BLANK).splitlines()}
        if page.is_file() and any(line.strip() and line.strip() not in blank and not line.startswith("#") for line in page.read_text(encoding="utf-8").splitlines()):
            out.append("its look in words (design/language.md)")
    except UnicodeDecodeError:
        pass
    if chosen.is_dir() and (n := sum(p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") for p in chosen.iterdir())):
        out.append(f"{n} card{'s' if n > 1 else ''} it chose (design/examples/)")
    return out


def begins_plain(item: str, at: Path | None = None) -> bool:
    """Whether a card or the slides made for a week begin from the kit's plain one: the church
    has no template of its own, or one that is the kit's to the letter and that nobody has
    said yes to."""
    own = folder(at) / "templates" / f"{item}.typ"
    if item not in ("card", "slides"):
        return False
    if not own.is_file():
        return True
    return is_plain(item, own) and not (folder(at) / "approved" / f"{item}.json").is_file()


def by_template(item: str) -> bool:
    """Whether code fills the church's design of an item anywhere: everywhere, or in one step of a
    flow that says so (`with = { way = "template" }`). Only then has the item a design with a yes and a lock."""
    if way(item) == "template":
        return True
    from .. import flows

    return any(tool.item == item and flows.settings(step).get("way") == "template" for flow in flows.every().values() for step in flow.steps.values() if (tool := flows.tool_of(step)))


def make_first(at: Path | None = None) -> str:
    """What to do before the next card, where a church has said how it looks and has no card made
    from that; "" where there is nothing to say."""
    has = in_words(at)
    if way("card", at) == "weekly":
        from . import collection

        if not has or collection.members("card") or collection.left_over():
            return ""
        return (f"This church has {' and '.join(has)}, and no card in its collection yet. Before the next card, talk with the church about how it wants its cards, and make a "
                "sketch or a few to talk over (`uv run kit design sketch NAME`, `uv run kit design show card --sketch NAME`), and keep each that a person likes "
                "(`uv run kit design keep --sketch NAME --by \"WHO\"`). docs/design-language.md, \"The first talk\".")
    if not has or not begins_plain("card", at):
        return ""
    there = (folder(at) / "templates" / "card.typ").is_file()
    return (f"This church has {' and '.join(has)}, and no card of its own made from {'them' if len(has) > 1 else 'it'}: " + ("design/templates/card.typ is still the kit's plain card, unchanged"
            if there else "there is no design/templates/card.typ") + ". So its card is the kit's plain one, which does not look like this church. Make the church's card, once: "
            + ("" if there else "`uv run kit design start card` puts a template there; ") + "change design/templates/card.typ until it is what the words say; look at it "
            "(`uv run kit design show card`); show it to the church; and when a person has said yes, `uv run kit design approve card --by \"WHO\"`.")


def by_code(item: str, at: Path | None = None) -> bool:
    """Whether code alone makes it this week: a template the church said yes to, and for a
    card no picture that has to be found each week."""
    if way(item, at) != "template":
        return False
    if AS_SHIPPED:
        return True
    return item != "card" or look(at)["card"]["picture"] != "weekly"


def item_of(tool) -> str:
    """Which item a tool makes, or ""."""
    return {"make-card": "card", "make-presentation": "slides", "make-bulletin": "bulletin", "make-clip": "clip", "make-website": "website"}.get(getattr(tool, "name", tool), "")
