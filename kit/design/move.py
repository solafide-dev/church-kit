"""The move to one folder for the church's look, as a part of `uv run kit migrate`.

Until 0.8 a church's look was said in four places: [branding] in church.toml and the folder
it named (the website), the bulletin's own settings in config/make-bulletin.toml, and the two
tools that made the sermon's picture (config/slide-plain.toml; config/slide-designed.toml
with resources/slide-designed/). All of it goes to design/, and nothing of it is lost:

    [branding]                     -> design/design.toml: [colors], [fonts], [website]
    the folder [branding] named    -> design/website/
    the bulletin's look            -> design/bulletin.toml, design/bulletin/
    the design language for slides -> design/language.md, design/examples/
    slide-plain, slide-designed    -> one tool, make-card; [card] in design/design.toml says which way

It can be run again after a stop half way, and it writes over nothing: where a file is
already in design/ with other contents, both are kept and it says where each is. Every
yes that was given stands: the marks of what was approved are written afresh for where the
look is kept now."""

from __future__ import annotations

import json
import re
import shutil
import tomllib
from pathlib import Path

from .. import CONFIG, CUSTOM, RESOURCES, ROOT
from . import FOLDER, KITS_FAMILIES, make_first
from .commands import LANGUAGE, set_value

CHURCH = ROOT / "church.toml"
MOVED = FOLDER / "moved-in-0.8"  # what could not go to its place, because something else was there
PICTURES = (".png", ".jpg", ".jpeg", ".webp")
BULLETIN_LOOK = ("design", "colors", "fonts", "style", "looks", "stylesheet", "templates", "logo")
PRESENTATION_LOOK = ("background", "text", "accent", "font", "logo")


def _emit(value) -> str:
    """A value as TOML writes it."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(_emit(v) for v in value) + "]"
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{_key(k)} = {_emit(v)}" for k, v in value.items()) + " }" if value else "{ }"
    return json.dumps(str(value), ensure_ascii=False)


def _key(name: str) -> str:
    return name if re.fullmatch(r"[A-Za-z0-9_-]+", name) else json.dumps(name)


def _table(name: str, held: dict, note: str = "") -> str:
    plain = {k: v for k, v in held.items() if not isinstance(v, dict)}
    lines = [f"[{name}]", *([f"# {line}" for line in note.splitlines()] if note else []), *(f"{_key(k)} = {_emit(v)}" for k, v in plain.items())]
    return "\n".join(lines) + "\n"


def _read(path: Path) -> dict:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (tomllib.TOMLDecodeError, UnicodeDecodeError):
        return {}


def _first(family: str) -> str:
    return str(family or "").split(",")[0].strip().strip("\"'")


class Move:
    def __init__(self, dry_run: bool, say):
        self.dry, self.did = dry_run, False
        self._say = say

    def say(self, line: str) -> None:
        self.did = True
        self._say(line)

    def note(self, line: str) -> None:
        """Something to know that is no change by itself."""
        self._say(line)

    def put(self, path: Path, text: str, what: str) -> Path:
        """Write a file of the design folder. One that is there already with other contents
        is left, and this one is written beside the others that could not go to their place."""
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            return path
        if path.is_file():
            aside = MOVED / path.relative_to(FOLDER)
            if aside.is_file() and aside.read_text(encoding="utf-8") == text:
                return aside
            self.say(f"{_rel(path)} is there already with other contents, so {what} is written to {_rel(aside)}: both are kept. Bring into the first what the church wants of the second.")
            path = aside
        else:
            self.say(f"{_rel(path)}: {what}")
        if not self.dry:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def carry(self, source: Path, target: Path, copy: bool = False) -> None:
        """Move one file to its place in the design folder; keep both when another is there."""
        if not source.is_file():
            return
        if target.is_file():
            if target.read_bytes() == source.read_bytes():
                if not copy and not self.dry:
                    source.unlink()
                return
            aside = MOVED / target.relative_to(FOLDER)
            self.say(f"{_rel(target)} is there already and is another file than {_rel(source)}, which goes to {_rel(aside)}: both are kept.")
            target = aside
        else:
            self.say(f"{_rel(source)} -> {_rel(target)}" + (" (a copy)" if copy else ""))
        if not self.dry:
            target.parent.mkdir(parents=True, exist_ok=True)
            (shutil.copy2 if copy else shutil.move)(str(source), str(target))

    def folder(self, source: Path, target: Path, only=None) -> None:
        if not source.is_dir():
            return
        for path in sorted(p for p in source.rglob("*") if p.is_file()):
            if only is None or only(path):
                self.carry(path, target / path.relative_to(source))
        if not self.dry:
            for path in sorted((p for p in [*source.rglob("*"), source] if p.is_dir()), key=lambda p: -len(p.parts)):
                if not any(path.iterdir()):
                    path.rmdir()


def _rel(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


# [branding] -----------------------------------------------------------------------------------------


def _lines(text: str):
    """Each line of a TOML text, and whether it begins inside a text written over several
    lines (three quotation marks): what looks like a table's name there is only words."""
    inside = ""
    for line in text.splitlines():
        yield line, bool(inside)
        rest = line
        while rest:
            if inside:
                end = rest.find(inside)
                if end < 0:
                    break
                rest, inside = rest[end + 3:], ""
                continue
            starts = [(rest.find(mark), mark) for mark in ('"""', "'''") if mark in rest]
            hash_at = rest.find("#")
            if not starts or 0 <= hash_at < min(starts)[0] and rest[:hash_at].count('"') % 2 == 0 and rest[:hash_at].count("'") % 2 == 0:
                break
            at, inside = min(starts)
            rest = rest[at + 3:]


def _without_tables(text: str, wanted) -> str:
    """A TOML file's text without the tables whose name `wanted` says yes to, and the remarks
    that stand directly over them."""
    out: list[str] = []
    dropping = False
    for line, in_text in _lines(text):
        found = None if in_text else re.match(r"\s*\[\[?\s*([^\]]+?)\s*\]\]?\s*(#.*)?$", line)
        if found:
            dropping = bool(wanted(found[1]))
            if dropping:
                while out and out[-1].lstrip().startswith("#"):
                    out.pop()
        if not dropping:
            out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).rstrip("\n") + "\n"


def _only_tables(text: str, wanted) -> str:
    """The tables themselves, as they were written, with every remark in them."""
    out, keeping = [], False
    for line, in_text in _lines(text):
        found = None if in_text else re.match(r"\s*\[\[?\s*([^\]]+?)\s*\]\]?\s*(#.*)?$", line)
        if found:
            keeping = bool(wanted(found[1]))
        if keeping:
            out.append(line)
    return "\n".join(out).rstrip("\n") + "\n"


def _without_keys(text: str, keys) -> str:
    """A TOML file's text without these keys of its first part (before any table)."""
    out, top, skipping = [], True, False
    for line, in_text in _lines(text):
        if in_text and not skipping:
            out.append(line)
            continue
        if re.match(r"\s*\[", line) and not skipping:
            top = False
        if skipping:  # the rest of a value written over several lines
            skipping = not re.search(r'("""|\'\'\'|\]|\})\s*(#.*)?$', line)
            continue
        found = re.match(r"\s*([A-Za-z0-9_-]+)\s*=\s*(.*)$", line) if top else None
        if found and found[1] in keys:
            value = found[2].strip()
            opened = value.startswith(('"""', "'''")) and not (len(value) > 5 and value.rstrip().endswith(value[:3])) or value.startswith(("[", "{")) and not re.search(r"[\]\}]\s*(#.*)?$", value)
            skipping = bool(opened)
            while out and out[-1].lstrip().startswith("#"):
                out.pop()
            continue
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).rstrip("\n") + "\n"


def _design_text(branding: dict, card: dict | None = None) -> str:
    # What the church left to its theme is written out, so that the card and the slides are in
    # the colours and fonts the website has, and the website's pages come out as they did.
    from ..themes import THEMES

    theme = THEMES.get(str(branding.get("theme") or "classic")) or {}
    said, of_theme = branding.get("colors") or {}, theme.get("colors") or {}
    colours = {k: v for k, v in {**of_theme, **said}.items() if isinstance(v, str)}
    dark = {**(of_theme.get("dark") or {}), **(said.get("dark") or {})}
    fonts = {**(theme.get("fonts") or {}), **(branding.get("fonts") or {})}
    named = {role: _first(fonts.get(role, "")) for role in ("display", "body") if _first(fonts.get(role, ""))}
    web = {k: branding[k] for k in ("wordmark_bold", "wordmark_plain", "logo", "theme", "stylesheet", "templates") if k in branding}
    if branding.get("assets") and not _nobody_elses(ROOT / str(branding["assets"])) and (ROOT / str(branding["assets"])).resolve() != FOLDER.resolve() / "website":
        web["assets"] = str(branding["assets"])  # not the website's alone: it stays where it is, and is read from there
    assets = str(branding.get("assets") or "").strip("/")
    if assets and _nobody_elses(ROOT / assets) and str(web.get("templates") or "").startswith(assets + "/"):
        web["templates"] = "design/website/" + web["templates"][len(assets) + 1:]
    parts = ["# This church's look, said once, for everything the kit makes: the sermon's card, the\n"
             "# slides, the bulletin and the website. docs/design-language.md is the guide, and\n"
             "# `uv run kit design status` says where each stands.\n"
             "# Moved here from [branding] in church.toml by `uv run kit migrate`.\n",
             "# The logo for what is drawn (the card, the slides, the bulletin): a file in design/art/.\n"
             "# Left empty, the website's own logo is used where it can be drawn.\nlogo = \"\"\n",
             _table("colors", colours, "The church's colours, by name. Every item draws with these names."),
             *([_table("colors.dark", dark, "The website in dark mode: the same names, where they differ.")] if dark else []),
             _table("fonts", named,
                    "The church's fonts, by family name. A program draws only in a font whose files it has: the\n"
                    "kit's own, or the church's in design/fonts/ (`uv run kit design fonts` lists them, and\n"
                    "`uv run kit design take` brings one in). The website loads them its own way: [website.fonts].\n"
                    "Left unsaid, as here when the church never chose one: what is drawn is in the kit's Figtree, and the\n"
                    "website keeps its theme's fonts." if not named else
                    "The church's fonts, by family name. A program draws only in a font whose files it has: the\n"
                    "kit's own, or the church's in design/fonts/ (`uv run kit design fonts` lists them, and\n"
                    "`uv run kit design take` brings one in). The website loads them its own way: [website.fonts]."),
             _table("card", card or {}, "The sermon's card. way: \"weekly\", the agent makes it new for each sermon and a person says\n"
                                        "yes to it each week; or \"template\", designed once, approved once, and filled by code.\n"
                                        "picture: \"weekly\", \"none\", or one file in design/art/ for every week."),
             _table("slides", {"way": "template", "size": 1080}, "The slides for a service. size: 1080, 1440 or 2160 pixels high."),
             _table("bulletin", {"way": "template"}, "The printed bulletin. Its shape is in design/bulletin.toml."),
             _table("website", web, "What only the website has. It is always made by code, from this folder."),
             *([_table("website.style", branding["style"])] if branding.get("style") else []),
             *([_table("website.fonts", fonts, "How a web page gets the fonts.")] if fonts else [])]
    return "\n".join(parts)


# The kit's own design/design.toml, for a new church: every one it has shipped, by its mark. An update brings it
# into an older church's folder, where it is nobody's look: the church's own, from [branding], takes its place.
# tests/test_design.py holds this list to the file: add the new mark when the file is changed, and take none out.
SHIPPED = (
    "bb255627c2881c3069dc3351bc46f60a097fd0e9afd5e1adf70a5a2271e3beb1",
    "1fa60877a3471a8fe4402bf15b077f9ba2e754d87ec6a4ae6a1463f7d7fe026a",
)


def the_kits_own(path: Path) -> bool:
    """Whether a design file is, to the letter, the example the kit ships."""
    import hashlib

    return path.is_file() and hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() in SHIPPED


OTHERS = ("data", "config", "resources", "flows", "custom", "agent", "kit", "tools", "docs", "contracts", "providers", "checks", "tests", "work", "design", ".github", ".git")
WEBSITE_FILES = ("favicon.svg", "favicon.ico", "apple-touch-icon.png", "share.png")


def _nobody_elses(assets: Path) -> bool:
    """Whether the folder [branding] named is the website's alone: not the church's whole
    folder, and not one that holds, or is inside, something else of the church's or the kit's."""
    here, root = assets.resolve(), ROOT.resolve()
    if here == root or root not in here.parents:
        return False
    first = here.relative_to(root).parts[0]
    return first not in OTHERS


def _drawable(family: str) -> bool:
    """Whether a font's files are here, by their names: this runs also where no program that draws is."""
    plain = lambda name: re.sub(r"[^a-z0-9]", "", str(name).casefold())
    return plain(family) in map(plain, KITS_FAMILIES) or any(plain(family) in plain(p.stem) for p in (FOLDER / "fonts").glob("*") if p.suffix.lower() in (".ttf", ".otf"))


def _same_but(old: dict, new: dict, gone: tuple) -> bool:
    return {k: v for k, v in old.items() if k not in gone and k != "schema"} == {k: v for k, v in new.items() if k != "schema"}


def branding(move: Move, card: dict) -> None:
    """[branding] in church.toml, and the folder it names."""
    text = CHURCH.read_text(encoding="utf-8")
    raw = tomllib.loads(text)
    old = raw.get("branding")
    if old is None and raw.get("schema") == 3:
        return
    old = old or {}
    assets = ROOT / str(old.get("assets") or "branding")
    target = FOLDER / "design.toml"
    if target.is_file() and not the_kits_own(target) and isinstance(_read(target).get("card"), dict):
        card = _read(target)["card"]  # said already, here or on a run before this one
    wanted = _design_text(old, card)
    there = target.is_file() and target.read_text(encoding="utf-8") != wanted
    if there and the_kits_own(target):
        # The update brought the kit's example for a new church. It is not this church's look: its own takes its place.
        move.say("design/design.toml was the kit's example for a new church, which the update brought: the church's own look takes its place")
        if not move.dry:
            target.write_text(wanted, encoding="utf-8", newline="\n")
        there = False
    elif there and old:
        # A design folder was begun before the move. What the church had in [branding] is not laid over it, and
        # not lost: church.toml keeps it, the website goes on reading it, and the kit says what to do.
        aside = move.put(target, wanted, "the church's colours, fonts and what the website has of its own, from [branding] in church.toml")
        move.note(f"design/design.toml was there already, so [branding] stays in church.toml and the website goes on reading it: nothing of the church's look has changed. "
                  f"To finish: bring what the church wants from {_rel(aside)} into design/design.toml (or put that file in its place), then run `uv run kit migrate` again.")
        return
    if not there and not (target.is_file() and target.read_text(encoding="utf-8") == wanted) and not (move.dry and the_kits_own(target)):
        move.put(target, wanted, "the church's colours, fonts and what the website has of its own, from [branding] in church.toml")
    if missing := [f"{name} (`{role}`)" for role, name in (tomllib.loads(wanted).get("fonts") or {}).items() if not _drawable(name)]:
        move.note(f"No program can draw in {' or '.join(missing)} yet: the website loads its fonts from the web, and what is drawn (the card, the slides, the bulletin) needs a font's own files. Until they "
                  "are in design/fonts/, the kit's Figtree is drawn in place of each. Bring them in, with their licence: uv run kit design take FILE-OR-ADDRESS (docs/design-language.md, \"Fonts\").")
    said = _only_tables(text, lambda name: name == "branding" or name.startswith("branding."))
    if re.search(r"(?m)#", said):  # what the church wrote beside its settings is kept as it was written
        move.put(MOVED / "branding-as-it-was.toml", said, "[branding] as the church wrote it, with its remarks, which a settings file made anew cannot carry: read them, and write beside the settings in design/design.toml what still holds")
    if FOLDER.resolve() not in (assets.resolve(), *assets.resolve().parents):
        if _nobody_elses(assets):
            move.folder(assets / "bulletin", FOLDER / "bulletin")
            move.folder(assets, FOLDER / "website", only=lambda p: p != assets / "README.md")  # that page is the kit's own, and says where the folder went
        elif assets.is_dir():
            move.note(f"[branding] named `{str(old.get('assets'))}` as the folder of the website's files, and that folder holds other things as well: it was left where it is, "
                      "and the website goes on reading it (`assets` under [website] in design/design.toml). Everything in it is published with the website, as before.")
    new = _without_tables(text, lambda name: name == "branding" or name.startswith("branding."))
    new = re.sub(r"(?m)^schema[ \t]*=[ \t]*\d+[ \t]*$", "schema = 3", new, count=1) if re.search(r"(?m)^schema\s*=", new) else "schema = 3\n\n" + new
    new = new.replace("who the church is, and how its pages and pictures look.", "who the church is. How its pages and pictures look is in design/.")
    if new != text:
        try:  # read back before it is written: everything but [branding] as it was
            right = _same_but(raw, tomllib.loads(new), ("branding",)) and tomllib.loads(new).get("schema") == 3
        except tomllib.TOMLDecodeError:
            right = False
        if not right:
            move.note("church.toml: [branding] could not be taken out safely by a program. Take the tables [branding], [branding.colors], [branding.colors.dark], [branding.fonts] and "
                      "[branding.style] out by hand, and write `schema = 3`: the look is in design/design.toml.")
            return
        move.say("church.toml: [branding] is taken out, since it is in design/design.toml now, and `schema` is 3")
        if not move.dry:
            CHURCH.write_text(new, encoding="utf-8", newline="\n")


# The sermon's card ------------------------------------------------------------------------------------


def _flows() -> dict[Path, str]:
    return {p: p.read_text(encoding="utf-8") for p in sorted((ROOT / "flows").glob("*.toml"))}


def card_settings() -> tuple[dict, list[str]]:
    """[card] of design/design.toml, from the settings of the two tools that made the
    sermon's picture and from which of them the church's flows use; and what cannot be
    carried over, to be said."""
    plain, designed = _read(CONFIG / "slide-plain.toml"), _read(CONFIG / "slide-designed.toml")
    used = " ".join(_flows().values())
    by_agent = 'tool = "slide-designed"' in used or bool(designed) and 'tool = "slide-plain"' not in used
    by_code = 'tool = "slide-plain"' in used
    said: list[str] = []
    if not (by_agent or by_code or plain or designed or (RESOURCES / "slide-designed").is_dir()):
        return {"way": "weekly", "picture": "weekly", "options": 1}, said
    card: dict = {"way": "weekly" if by_agent else "template"}
    if by_agent:
        card |= {"picture": "weekly", "options": int(designed.get("options", 2))}
    else:
        card["picture"] = str(plain.get("background_picture") or "none")
    for key in ("width", "height"):
        value = (designed if by_agent else plain).get(key)
        if isinstance(value, int) and value != {"width": 1920, "height": 1080}[key]:
            card[key] = value
    if isinstance(plain.get("show"), list) and not by_agent:
        card["show"] = plain["show"]
    for key in ("background", "text", "accent", "font", "font_bold", "darken", "logo"):
        if plain.get(key) not in (None, ""):
            said.append(f"config/slide-plain.toml had `{key} = {_emit(plain[key])}`. The kit's plain card takes the church's colours and fonts from design/design.toml; "
                        "for a card that keeps this, design the church's own (uv run kit design start card) and set it there")
    return card, said


def cards(move: Move, said: list[str]) -> None:
    """The two tools' settings, the design language and its examples, and the flows."""
    plain, designed = CONFIG / "slide-plain.toml", CONFIG / "slide-designed.toml"
    held = _read(designed)
    if (name := _read(plain).get("background_picture")) and (RESOURCES / "slide-plain" / str(name)).is_file():
        move.carry(RESOURCES / "slide-plain" / str(name), FOLDER / "art" / str(name), copy=True)
    old = RESOURCES / "slide-designed"
    words = []
    if str(held.get("design") or "").strip():
        words.append(("## Settled", "The design language the church agreed for the sermon's card (it was `design` in config/slide-designed.toml until 0.8):\n\n" + str(held["design"]).strip()))
    for name, about in (("brief.md", "What the church said when it was asked (it was resources/slide-designed/brief.md):"),
                        ("learned.md", "What the church has said about its cards since, newest first (it was resources/slide-designed/learned.md):")):
        if (old / name).is_file() and (text := (old / name).read_text(encoding="utf-8").strip()):
            words.append(("## What the church said", f"{about}\n\n{text}"))
    text = LANGUAGE
    if words:  # what the church said, under its headings, and no empty ones round it
        text = (LANGUAGE.split("\n## ", 1)[0] + "\nOther headings it may have, once there is something to write there: In a few sentences; Each week's picture (where\n"
                "it comes from, what it shows and what is never in it); Notes to myself. docs/design-language.md says what each is for.\n")
        for head in ("## What the church said", "## Settled"):
            if said_here := [body for under, body in reversed(words) if under == head]:
                text += f"\n{head}\n\n" + "\n\n".join(said_here) + "\n"
    chosen = [p for p in old.glob("*") if p.suffix.lower() in PICTURES] if old.is_dir() else []
    if words or not (FOLDER / "language.md").is_file():
        move.put(FOLDER / "language.md", text, "the church's design language for its cards, and what it has said since" if words else "a page for the church's look in words, empty until it is talked through")
    move.folder(old, FOLDER / "examples", only=lambda p: p.suffix.lower() in PICTURES)
    for path in (old / "brief.md", old / "learned.md"):
        if path.is_file() and (FOLDER / "language.md").is_file() or move.dry:
            move.carry(path, MOVED / "slide-designed" / path.name)
    move.folder(RESOURCES / "slide-plain", MOVED / "resources" / "slide-plain")  # what the plain slide's settings named: kept, for a design of the church's own
    if not move.dry:
        for left in (old, RESOURCES / "slide-plain"):  # a folder named for a tool that is gone, with nothing left in it
            if left.is_dir() and not any(left.iterdir()):
                left.rmdir()
    for path in (plain, designed, CONFIG / "slide-plain.prompt.md", CONFIG / "slide-designed.prompt.md"):
        if path.is_file():
            move.carry(path, MOVED / "config" / path.name)
            if path.suffix == ".md":
                move.note(f"{_rel(path)} was a prompt of the church's own for a tool that is gone. One tool makes the card now (make-card), and what the church wants of its cards is "
                          f"said in design/language.md: bring over what the prompt said. It is kept in {_rel(MOVED / 'config' / path.name)}.")
    for line in said:
        move.note(line)
    card = (_read(FOLDER / "design.toml").get("card") or {}) if not move.dry else card_settings()[0]
    weekly = card.get("way", "weekly") == "weekly"
    for path, text in _flows().items():
        try:
            was = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            continue  # `kit check` says what is wrong with it
        steps = {name: step for name, step in (was.get("steps") or {}).items() if isinstance(step, dict) and step.get("tool") in ("slide-plain", "slide-designed")}
        if not steps:
            continue
        wanted, new, dropped = json.loads(json.dumps(was)), text, []
        for name, step in steps.items():
            given = step.get("with") if isinstance(step.get("with"), dict) else {}
            now = {k: v for k, v in given.items() if k == "way"}
            if step["tool"] == "slide-plain" and weekly:
                now["way"] = "template"  # a step that was a program stays one
            dropped += [f"{name}: {k} = {_emit(v)}" for k, v in given.items() if k != "way"]
            wanted["steps"][name] = {**{k: v for k, v in step.items() if k != "with"}, "tool": "make-card", **({"with": now} if now else {})}
            new = _step_renamed(new, name, step["tool"], now, bool(given))
        try:
            right = tomllib.loads(new) == wanted
        except tomllib.TOMLDecodeError:
            right = False
        if not right:  # written in a way a program cannot change safely: it goes on working under the old name
            move.note(f"{_rel(path)}: the step{'s' if len(steps) > 1 else ''} {', '.join(steps)} still name{'s' if len(steps) == 1 else ''} a tool that is gone, and the kit could not rewrite this file safely. "
                      "It goes on working as it did. When you next change it, write: " + "; ".join(f"[steps.{n}] tool = \"make-card\"" + (f", with = {_emit(wanted['steps'][n]['with'])}" if wanted["steps"][n].get("with") else "") for n in steps))
            continue
        move.say(f"{_rel(path)}: the step that makes the sermon's picture names the tool `make-card`, and " + ("the agent makes it new for each sermon, as before" if weekly else "code makes it, as before"))
        for line in dropped:
            move.note(f"{_rel(path)}, step {line} was a setting of the old tool for that step alone, and the new one has none like it: the card's look is the church's design (design/). It was taken out.")
        if not move.dry:
            path.write_text(new, encoding="utf-8", newline="\n")
    if (words or chosen) and not (FOLDER / "templates" / "card.typ").is_file():
        # The words and the examples are carried over, and what draws a card is not among them: the agent drew each one itself.
        move.note("BEFORE THE NEXT CARD: " + (make_first() or "this church has its look in words, or cards it chose, and no card of its own made from them (design/templates/card.typ). "
                  "Once this is moved, make that card first: `uv run kit design status` says how."))


def _step_renamed(text: str, name: str, tool: str, settings: dict, had: bool) -> str:
    """A flow's text with one step's tool renamed and its `with` made what it is now. The
    caller reads the result back, and keeps the file as it was when that is not what was meant."""
    lines = text.splitlines(keepends=True)
    begin = next((n for n, line in enumerate(lines) if re.match(rf"\s*\[\s*steps\.(\"{re.escape(name)}\"|{re.escape(name)})\s*\]", line)), None)
    if begin is None:  # a step written in one line with the others
        said = f'tool = "make-card"' + (f", with = {_emit(settings)}" if settings and not had else "")
        return text.replace(f'tool = "{tool}"', said, 1) if text.count(f'tool = "{tool}"') == 1 and not had else text
    end = next((n for n in range(begin + 1, len(lines)) if re.match(r"\s*\[", lines[n])), len(lines))
    block = lines[begin:end]
    for n, line in enumerate(block):
        if re.match(rf"\s*tool\s*=\s*\"{re.escape(tool)}\"", line):
            block[n] = re.sub(rf"\"{re.escape(tool)}\"", '"make-card"', line, count=1)
    under = next((n for n in range(end, len(lines)) if re.match(rf"\s*\[\s*steps\.(\"{re.escape(name)}\"|{re.escape(name)})\.with\s*\]", lines[n])), None)
    if under is not None:  # its settings written as a table of their own: they become one line of the step
        stop = next((n for n in range(under + 1, len(lines)) if re.match(r"\s*\[", lines[n])), len(lines))
        del lines[under:stop]
        had = False
    at = next((n for n, line in enumerate(block) if re.match(r"\s*with\s*=\s*\{.*\}\s*(#.*)?$", line)), None)
    if at is not None:
        indent = re.match(r"\s*", block[at])[0]
        block[at:at + 1] = [f"{indent}with = {_emit(settings)}\n"] if settings else []
    elif settings and not had:
        tool_at = next(n for n, line in enumerate(block) if "make-card" in line)
        block.insert(tool_at + 1, re.match(r"\s*", block[tool_at])[0] + f"with = {_emit(settings)}\n")
    return "".join(lines[:begin] + block + lines[end:])


# The bulletin and the slides ----------------------------------------------------------------------


def bulletin(move: Move) -> None:
    """The bulletin's look, out of config/make-bulletin.toml."""
    path = CONFIG / "make-bulletin.toml"
    held = _read(path)
    mine = {k: held[k] for k in BULLETIN_LOOK if k in held}
    if not mine:
        return
    name = str(mine.get("design") or "classic")
    own = _read(CUSTOM / "designs" / f"{name.removeprefix('custom-')}.toml") if name.startswith("custom-") else {}
    like = str(own.get("like") or "classic") if own else name
    parts = {part: {**(own.get(part) or {}), **(mine.get(part) or {})} for part in ("colors", "fonts", "style", "looks")}
    for part in ("colors", "fonts", "style"):
        parts[part] = {k: v for k, v in parts[part].items()}
    text = ("# The bulletin's look. What is said here is laid over the kit's design it names with `like`\n"
            "# (tools/make-bulletin/designs/ has them, with every setting there is; docs/bulletin.md\n"
            "# explains them). Moved here from config/make-bulletin.toml by `uv run kit migrate`.\n"
            + (f"title = {_emit(own['title'])}\n" if own.get("title") else "") + f"like = {_emit(like)}\n\n"
            + "\n".join(f"[{part}]\n" + "".join(f"{_key(k)} = {_emit(v)}\n" for k, v in parts[part].items()) for part in parts if parts[part]))
    move.put(FOLDER / "bulletin.toml", text, "the bulletin's design, colours, fonts, style and looks, from config/make-bulletin.toml")
    assets = ROOT / str((_read(CHURCH).get("branding") or {}).get("assets") or "branding")
    if mine.get("templates"):
        move.folder(ROOT / str(mine["templates"]), FOLDER / "bulletin")
    if mine.get("stylesheet"):
        sheets = [mine["stylesheet"]] if isinstance(mine["stylesheet"], str) else list(mine["stylesheet"])
        for n, sheet in enumerate(sheets):
            source = next((p for p in (assets / sheet, FOLDER / "website" / sheet, RESOURCES / "make-bulletin" / sheet) if p.is_file()), None)
            if source:
                move.carry(source, FOLDER / "bulletin" / ("style.typ" if n == 0 else f"style-{n + 1}.typ"))
            if n:
                move.note(f"The bulletin had more than one stylesheet, and has one now (design/bulletin/style.typ): bring {sheet} into it with #include, or by hand.")
    if mine.get("logo"):
        source = next((p for p in (assets / str(mine["logo"]), FOLDER / "website" / str(mine["logo"])) if p.is_file()), None)
        if source:
            move.carry(source, FOLDER / "art" / str(mine["logo"]), copy=True)
        if not move.dry and (FOLDER / "design.toml").is_file():
            set_value(FOLDER / "design.toml", "bulletin", "logo", str(mine["logo"]))
    _take_out(move, path, BULLETIN_LOOK, ("colors", "fonts", "style", "looks"), "the bulletin's look is in design/bulletin.toml now")


def _take_out(move: Move, path: Path, keys: tuple, tables: tuple, why: str) -> None:
    text = path.read_text(encoding="utf-8")
    new = _without_keys(_without_tables(text, lambda name: name in tables or name.split(".")[0] in tables), keys)
    try:
        left, was = tomllib.loads(new), tomllib.loads(text)
        right = all(k not in left for k in keys) and all(left.get(k) == v for k, v in was.items() if k not in keys)
    except tomllib.TOMLDecodeError:
        right = False
    if not right:
        move.note(f"{_rel(path)}: take out {', '.join('`' + k + '`' for k in keys if k in tomllib.loads(text))} by hand: {why}, and the kit could not take them out of this file safely.")
        return
    move.say(f"{_rel(path)}: {', '.join('`' + k + '`' for k in keys if k in was)} taken out: {why}")
    if not move.dry:
        path.write_text(new, encoding="utf-8", newline="\n")


def presentation(move: Move) -> None:
    """The slides took their colours and a font from settings of their own; they are the
    church's design now."""
    path = CONFIG / "make-presentation.toml"
    held = _read(path)
    mine = {k: held[k] for k in PRESENTATION_LOOK if held.get(k) not in (None, "")}
    if not any(k in held for k in PRESENTATION_LOOK):
        return
    for key, value in mine.items():
        move.note(f"config/make-presentation.toml had `{key} = {_emit(value)}`. The slides take the church's colours and fonts from design/design.toml now; "
                  "for slides that keep this, design the church's own (uv run kit design start slides) and set it there.")
    _take_out(move, path, PRESENTATION_LOOK, (), "the slides are drawn in the church's design (design/)")


# Every yes stands -----------------------------------------------------------------------------------


def marks() -> list[tuple]:
    """Each mark of how something looked when it was made or approved, on every record: where
    it is kept, and the mark the kit works out for it now."""
    from .. import contracts, flows, history, progress, records, shown, tools

    found = []
    every = flows.every()
    for kind in contracts.types():
        for record in records.every(on=kind):
            for name in progress.flows(record):
                flow = every.get(name)
                for step_id, entry in (progress.steps(record, name) or {}).items():
                    step = flow.steps.get(step_id) if flow else None
                    for field in ("showed", "asked_about"):
                        for key in list((entry or {}).get(field) or {}):
                            if key.startswith(shown.LOOK):
                                found.append((record, ("flows", name, step_id, field), key, step))
            for n, line in enumerate(history.lines(record, "finished")):
                flow = every.get(line.get("flow", ""))
                for step_id, held in (line.get("showed") or {}).items():
                    for key in list(held or {}):
                        if key.startswith(shown.LOOK):
                            found.append((record, ("finished", n, step_id), key, flow.steps.get(step_id) if flow else None))
    return found


def restamp(move: Move) -> None:
    """Write each mark afresh for where the look is kept now, so that what was approved
    stays approved. The kit before this one worked its marks out from other files, so it
    cannot be told whether one was still right on the day of the move: each is taken to
    be, but one the kit had already found changed, which is left to be asked about."""
    from .. import flows, history, progress, records, shown, tools

    changed: dict = {}
    for record, where, key, step in marks():
        tool = tools.now_called(key.removeprefix(shown.LOOK), {})
        held = (progress.steps(record, where[1])[where[2]][where[3]] if where[0] == "flows" else history.lines(record, "finished")[where[1]]["showed"][where[2]])
        was = held[key]
        now = was if was == "changed" else shown.digest(record, shown.LOOK + tool, flows.settings(step) if step else tools.settings_for(tools.get(tool)) if tool in tools.every() else {})
        if was != now or key != shown.LOOK + tool:
            held.pop(key)
            held[shown.LOOK + tool] = now
            changed[records.ref(record)] = record
    for record in changed.values():
        records.save(record)
    if changed:
        move.say(f"what was approved stays approved: the marks of how {len(changed)} of the church's records looked when a person said yes are written for where the look is kept now")


def _forget() -> None:
    """What was read of the church's settings before they moved."""
    from .. import contracts, flows, settings, tools

    for cached in (settings.settings, tools.config, tools.every, contracts.types, contracts.pieces, contracts.tasks):
        if hasattr(cached, "cache_clear"):
            cached.cache_clear()
    for name in ("every", "get"):
        if hasattr(getattr(flows, name, None), "cache_clear"):
            getattr(flows, name).cache_clear()


def saved(move: Move) -> None:
    """A church that lists what `kit save` sends has branding/ on its list: design/ takes its place."""
    path = CONFIG / "github.toml"
    paths = _read(path).get("paths")
    if not isinstance(paths, list) or "design" in paths:
        return
    text = path.read_text(encoding="utf-8")
    found = re.search(r"(?ms)^paths\s*=\s*\[.*?\]", text)
    new = found[0].replace('"branding"', '"design"') if found and '"branding"' in found[0] else found[0].replace("[", '["design", ', 1) if found else ""
    if not found or tomllib.loads(new).get("paths") != [("design" if p == "branding" else p) for p in paths] and "branding" in paths:
        move.note("config/github.toml lists what `uv run kit save` sends (`paths`), and design/ is not on it: add \"design\" there, or the church's look is not saved.")
        return
    move.say("config/github.toml: `paths` names design/, so that the church's look is saved with the rest")
    if not move.dry:
        path.write_text(text.replace(found[0], new, 1), encoding="utf-8", newline="\n")


OLD_NAMES = re.compile(r"\bbranding/|\[branding|slide-designed|slide-plain")


def still_named(move: Move) -> None:
    """What the church made for itself is not changed by the kit; where it names something
    that moved, the kit says where, once, on the run that moved it."""
    found = []
    for path in sorted([*CUSTOM.rglob("*"), *CONFIG.glob("*.prompt.md")] if CUSTOM.is_dir() or CONFIG.is_dir() else []):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix in (".pyc", ".png", ".jpg", ".ttf", ".otf"):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        hits = [n for n, line in enumerate(lines, 1) if OLD_NAMES.search(line)]
        if hits:
            found.append(f"{_rel(path)} (line {', '.join(map(str, hits[:6]))}{' and more' if len(hits) > 6 else ''})")
    if found:
        move.note("What the church made for itself was not changed, and these still name something that moved: " + "; ".join(found) + ". "
                  "branding/ is design/website/ now; the church's colours, fonts and logo are in design/design.toml (a program reads them with "
                  "`from kit import design; design.look()`); the tools slide-plain and slide-designed are one tool, make-card. Put each right before it is next used.")


def _website_look() -> dict | None:
    """The look as the website reads it now, whole (its theme's part included)."""
    from ..settings import load, settings

    try:
        if hasattr(settings, "cache_clear"):
            settings.cache_clear()
        return json.loads(json.dumps(load(CHURCH)["branding"], sort_keys=True))
    except (SystemExit, Exception):
        return None


def needed() -> bool:
    raw = _read(CHURCH)
    return ("branding" in raw or raw.get("schema") in (1, 2) or any(k in _read(CONFIG / "make-bulletin.toml") for k in BULLETIN_LOOK)
            or any(k in _read(CONFIG / "make-presentation.toml") for k in PRESENTATION_LOOK)
            or isinstance(paths := _read(CONFIG / "github.toml").get("paths"), list) and "branding" in paths and "design" not in paths
            or any((CONFIG / f"{n}.toml").is_file() for n in ("slide-plain", "slide-designed")) or (RESOURCES / "slide-designed").is_dir()
            or any(re.search(r'tool\s*=\s*"slide-(plain|designed)"', text) for text in _flows().values()))


def move(dry_run: bool = False, say=None) -> bool:
    """Move the church's look to design/. Returns whether there was anything to move."""
    if not CHURCH.is_file() or not needed():
        return False
    move = Move(dry_run, say or (lambda line: print(("would: " if dry_run else "") + line)))
    before = _website_look()
    card, said = card_settings()
    bulletin(move)  # while [branding] still says where the church's files are
    presentation(move)
    branding(move, card)
    cards(move, said)
    saved(move)
    if move.did and not dry_run:
        _forget()
        after = _website_look()
        if before is None or after is None:
            move.note("The website's look could not be compared before and after the move: make the website (uv run kit make website) and look at it before anything is saved.")
        elif differs := sorted(k for k in {*before, *after} if before.get(k) != after.get(k) and k != "assets"):
            move.note("NOT THE SAME: the website's look is not what it was before the move, in: " + ", ".join(differs) + ". Nothing is saved yet. Do not save: tell the people who maintain "
                      "ChurchKit what this says, and put church.toml and design/ back as git has them (git status shows what changed).")
        else:
            move.note("Compared: the website reads the same look as before the move, setting for setting.")
    if move.did:
        still_named(move)
    if not dry_run and move.did:
        _forget()
        try:
            restamp(move)
        except (SystemExit, Exception) as err:  # data in a format this kit does not read yet has no such marks
            move.note(f"The marks of what was approved could not be written afresh ({str(err).splitlines()[0] if str(err) else type(err).__name__}): "
                      "`uv run kit next` may ask again about something that was approved. Nothing was posted or sent.")
    return move.did
