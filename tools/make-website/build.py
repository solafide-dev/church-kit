"""Build the static site into dist/ from the church's sermon data, and index it with Pagefind."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from jinja2 import ChoiceLoader, DictLoader, Environment, FileSystemLoader, TemplateAssertionError, TemplateError, nodes, select_autoescape
from markupsafe import Markup, escape

from kit import DATA, DIST, ROOT
from kit import contracts, copies, live, records, tools, topics, version
from kit.bible import BOOK_NAMES, CHAPTERS, TESTAMENT, Ref, book_aliases, find_refs, passage_refs, slug, written
from kit.settings import ConfigError, settings
from kit.text import clock, paragraphs, within
from kit.themes import LENGTHS, STYLE, style_variables

from . import inside
from .readings import bible, find_readings

HERE = Path(__file__).parent
# What style.css keeps among its variables that is no colour.
NO_COLOURS = {"display", "sans", *LENGTHS.values(), *(name for choices in STYLE.values() for made in choices.values() for name in made)}


def site() -> dict:
    """The website's settings in force: its defaults, then config/make-website.toml."""
    found = tools.settings_for(tools.get("make-website"))
    for key in ("title", "url"):
        if not found.get(key):
            raise ConfigError(f"missing '{key}'. The website needs its title and its address.", "config/make-website.toml")
    if not found["bible"].get("match"):
        raise ConfigError("[bible] match needs at least one translation.", "config/make-website.toml")
    for n, block in enumerate(found.get("blocks") or [], 1):
        if not isinstance(block, dict) or not block.get("title") or not block.get("piece"):
            raise ConfigError(f"block {n} needs a 'title' and the 'piece' it shows.", "config/make-website.toml")
        if block["piece"] not in contracts.pieces():
            raise ConfigError(f"block {n} shows {block['piece']!r}, which is not a piece of sermon data. "
                              "`churchkit pieces` lists them.", "config/make-website.toml")
        if block.get("after", "summary") not in BLOCK_PLACES:
            raise ConfigError(f"block {n}: 'after' is {block['after']!r}. It is one of: {', '.join(BLOCK_PLACES)}.",
                              "config/make-website.toml")
    if said := inside.wrong(found["inside"], found["moved"], found["url"], found["looked"]):
        raise ConfigError(said, "config/make-website.toml")
    return found


# Where on a sermon's page a block of the church's own can go: after this part of it.
BLOCK_PLACES = ("player", "scripture", "summary", "transcript")


def _link(value) -> dict | None:
    if isinstance(value, dict) and isinstance(value.get("url"), str) and value["url"].startswith("https://"):
        return {"url": value["url"], "label": str(value.get("label") or value.get("title") or value["url"])}
    return None


def blocks_for(record: dict, chosen: dict) -> dict[str, list[dict]]:
    """The church's own sections for one sermon's page, by the part each comes after. A
    block shows one piece of the sermon's data: text, a list, a link or a list of links.
    A sermon without the piece does not get the block."""
    out: dict[str, list[dict]] = {place: [] for place in BLOCK_PLACES}
    for block in chosen.get("blocks") or []:
        value = record.get(block["piece"])
        if value in (None, "", [], {}):
            continue
        shown: dict = {"title": block["title"]}
        if isinstance(value, bool):
            shown.update(kind="text", paragraphs=["Yes" if value else "No"])
        elif isinstance(value, (str, int, float)):
            shown.update(kind="text", paragraphs=[p.strip() for p in str(value).split("\n\n") if p.strip()])
        elif _link(value):
            shown.update(kind="links", links=[_link(value)])
        elif isinstance(value, list) and all(_link(v) for v in value):
            shown.update(kind="links", links=[_link(v) for v in value])
        elif isinstance(value, list) and all(isinstance(v, (str, int, float)) for v in value):
            shown.update(kind="list", items=[str(v) for v in value])
        else:
            continue  # a shape a block cannot show; a page template of the church's own can
        out[block.get("after", "summary")].append(shown)
    return out


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d:%B} {d.day}, {d.year}"


def transcript_refs(segments: list[list]) -> list[tuple[Ref, int]]:
    """Scripture references spoken in a transcript, each with its timestamp."""
    text, starts = "", []
    for seg in segments:
        starts.append((len(text), seg[0]))
        text += seg[2] + " "
    found = []
    idx = 0
    for ref in find_refs(text):
        while idx + 1 < len(starts) and starts[idx + 1][0] <= ref.start:
            idx += 1
        found.append((ref, int(starts[idx][1])))
    return found


def ref_attrs(ref: Ref) -> Markup:
    """Link + data attributes that let the page show the passage in a popover."""
    anchor = f"#c{ref.chapter}" if ref.chapter else ""
    packed = "|".join(
        str(x or "") for x in (slug(ref.book), ref.chapter, ref.verse, ref.end_chapter, ref.end_verse)
    )
    return Markup('href="%BASE%scripture/{}/{}" data-r="{}" data-label="{}"').format(
        slug(ref.book), anchor, packed, ref.label
    )


def linkify(text: str) -> Markup:
    """Wrap each reference found in the text in a link that opens the passage."""
    out, pos = [], 0
    for ref in find_refs(text):
        out.append(escape(text[pos : ref.start]))
        out.append(
            Markup('<a class="ref" {}>{}</a>').format(ref_attrs(ref), text[ref.start : ref.end])
        )
        pos = ref.end
    out.append(escape(text[pos:]))
    return Markup("").join(out)


def paragraph_html(indexes: list[int], segments: list[list], readings: dict[int, Ref]) -> Markup:
    """Paragraph text with references linked and Scripture readings tinted."""
    runs: list[list] = []  # [reading Ref or None, text]
    for i in indexes:
        ref, text = readings.get(i), segments[i][2]
        last = runs[-1] if runs else None
        if last and ref is None and last[0] is None:
            last[1] += " " + text
        elif last and ref and last[0] and (last[0].book, last[0].chapter) == (ref.book, ref.chapter):
            first = min(last[0].verse, ref.verse)
            end = max(last[0].end_verse or last[0].verse, ref.end_verse or ref.verse)
            last[0] = Ref(ref.book, ref.chapter, first, None, end if end > first else None)
            last[1] += " " + text
        else:
            runs.append([ref, text])
    parts = []
    for ref, text in runs:
        if ref is None:
            parts.append(linkify(text))
        else:
            parts.append(
                Markup(
                    '<span class="reading">{}</span>'
                    '<a class="rtag" data-pagefind-ignore title="Scripture reading" {}>{}</a>'
                ).format(linkify(text), ref_attrs(ref), ref.label)
            )
    return Markup(" ").join(parts)


def passage_text(refs: list[Ref], limit: int = 60) -> list[dict]:
    """Text of a sermon's passage in the displayed translation, as blocks of numbered verses."""
    text = bible(site()["bible"]["display"])
    blocks = []
    for ref in refs:
        verses = []
        for ch in ref.chapters:
            chapter = text.get(ref.book, [])[ch - 1 : ch]
            for n, verse in enumerate(chapter[0] if chapter else [], 1):
                if ref.verse is not None:
                    last_chapter = ref.end_chapter or ref.chapter
                    if ch == ref.chapter and n < ref.verse:
                        continue
                    end = ref.end_verse or (ref.verse if not ref.end_chapter else None)
                    if ch == last_chapter and end and n > end:
                        continue
                if verse:
                    verses.append({"n": n if len(ref.chapters) == 1 else f"{ch}:{n}", "text": verse})
        if verses:
            blocks.append(
                {"ref": ref, "verses": verses[:limit], "truncated": len(verses) > limit, "link": passage_link(ref)}
            )
    return blocks


def passage_link(ref: Ref) -> str:
    """Where to read the passage elsewhere (the tool's bible.link setting), or "" for none."""
    pattern = site()["bible"].get("link", {}).get("url", "")
    return pattern.replace("{ref}", ref.label.replace(" ", "+")) if pattern else ""


def themed_css(css: str, branding: dict) -> str:
    """style.css with the colours, fonts and style settings from church.toml put into its two
    :root blocks (the first for light mode, the one inside prefers-color-scheme: dark for
    dark mode). A dark-mode value for a variable that only the first block lists is added
    to the dark block. A colour the website has no use for is one the church named for its own
    templates (docs/design-language.md): it is passed over."""
    fonts = {"display": branding["fonts"].get("display"), "sans": branding["fonts"].get("body")}
    style = style_variables(branding.get("style", {}))
    if not isinstance(branding["colors"], dict) or not isinstance(branding["colors"]["dark"], dict):
        raise ConfigError("[colors] and [colors.dark] are tables: a name and a colour on each line.", "design/design.toml")
    # What the church calls `width` is a colour of its own, and never how wide a page is.
    own, dark = ({k: v for k, v in held.items() if k not in NO_COLOURS and v} for held in (branding["colors"], branding["colors"]["dark"]))
    own.pop("dark", None)
    light = {**own, **{k: v for k, v in {**fonts, **style}.items() if v}}

    def block_at(which: str) -> tuple[int, int]:
        start = css.find(":root {")
        if which == "dark":
            media = css.find("@media (prefers-color-scheme: dark)")
            start = css.find(":root {", media) if media >= 0 else -1
        if start < 0:
            raise ConfigError("it sets colours, but the website's style.css has no matching :root block.", "design/design.toml")
        return start, css.index("}", start)

    known = css[slice(*block_at("light"))] if light or dark else ""
    for which, values in (("light", light), ("dark", dark)):
        if not values:
            continue
        start, end = block_at(which)  # found afresh: the first block's edits move the second
        block = css[start:end]
        for name, value in values.items():
            pattern = rf"(\n\s*--{re.escape(name)}:\s*)[^;]*;"
            block, found = re.subn(pattern, lambda m: f"{m.group(1)}{value};", block)
            if not found and which == "dark" and re.search(rf"\n\s*--{re.escape(name)}:", known):
                block = block.rstrip() + f"\n    --{name}: {value};\n  "
            elif not found and name not in own and name not in dark:
                raise ConfigError(f"the website's style.css has no '--{name}:' in its {which} :root block, so this cannot be set.", "design/design.toml")
        css = css[:start] + block + css[end:]
    return css


def look_stops() -> None:
    """Stop where the church's look would stop the website: a folder, a logo or a stylesheet that
    is not there, or a style.css of the church's own that has no place for what is said. Nothing
    is made, so `churchkit check` asks it before a save as `copy_static` does before the pages."""
    branding = settings()["branding"]
    own = ROOT / branding["assets"] if branding["assets"] else None
    if own and not own.is_dir():
        raise ConfigError(f"The folder of the website's own files, {own}, was not found.", "design/design.toml")

    def there(name: str) -> Path | None:
        return next((f / name for f in (own, HERE / "static") if f and (f / name).is_file()), None)

    for key in ("logo", "stylesheet"):
        if branding[key] and not there(branding[key]):
            raise ConfigError(f"[website] {key} is {branding[key]!r}, and there is no such file in {branding['assets'] or 'design/website'}/ or among the website's own.", "design/design.toml")
    themed_css(there("style.css").read_bytes().decode("utf-8"), branding)


def colour_names() -> set[str]:
    """The names under [colors] that the website draws with."""
    css = (HERE / "static" / "style.css").read_text(encoding="utf-8")
    start = css.index(":root {")
    return {*re.findall(r"\n\s*--([\w-]+):", css[start:css.index("}", start)])} - NO_COLOURS


def template_stops() -> None:
    """Stop where a page template, the church's own among them, cannot be read, or asks for
    another that is not there. What a template does with a sermon shows only when it is made."""
    env = environment()
    waiting, seen = [p.name for p in sorted((HERE / "templates").glob("*.html")) if not p.name.startswith("_")], set()
    while waiting:
        name = waiting.pop()
        if name in seen:
            continue
        seen.add(name)
        env.get_template(name)
        tree = env.parse(env.loader.get_source(env, name)[0])
        for kind, known in ((nodes.Test, env.tests), (nodes.Filter, env.filters)):  # in an `if`, one that is not there is met only when the page is made
            if unknown := next((node for node in tree.find_all(kind) if node.name not in known), None):
                raise TemplateAssertionError(f"there is no {'test' if kind is nodes.Test else 'filter'} named {unknown.name!r}", unknown.lineno, name)
        for node in tree.find_all(nodes.Include):  # a list of templates: the first that is there is taken
            if isinstance(node.template, (nodes.List, nodes.Tuple)) and not node.ignore_missing and all(isinstance(n, nodes.Const) for n in node.template.items):
                env.select_template([n.value for n in node.template.items])
        waiting += [node.template.value for node in tree.find_all((nodes.Extends, nodes.Include, nodes.Import, nodes.FromImport))
                    if isinstance(node.template, nodes.Const) and isinstance(node.template.value, str) and not getattr(node, "ignore_missing", False)]


def stops(whole: bool = True) -> list[str]:
    """What would stop the website from being made, as far as its settings, its look and its
    templates say, each in plain words. Nothing is made: `churchkit check` asks this, so that it is
    known before a save. `whole` is whether the church has a website already: until then, one
    with no title or address is not a fault."""
    found, out = tools.settings_for(tools.get("make-website")), []
    if not whole and not (found.get("title") and found.get("url")):
        return []
    for look in (site, look_stops, template_stops):
        try:
            look()
        except SystemExit as stop:
            out.append(str(stop.code))
        except TemplateError as err:
            where = next((str(at) for at in (getattr(err, "filename", None), getattr(err, "name", None)) if at), "one of them")
            out.append(f"design/design.toml: the website's page templates cannot be used, by {where}"
                       + (f", line {err.lineno}" if getattr(err, "lineno", None) else "") + f": {err.message or type(err).__name__}")
        except Exception as err:  # whatever it is, making the website would end on it too
            out.append(f"design/design.toml: the website cannot be made with what this church has said of its look ({type(err).__name__}: {err})")
    return out


def copy_static() -> None:
    """static/ into dist/assets/, then the church's own assets over it, then the colours
    and fonts from church.toml into style.css."""
    look_stops()
    branding = settings()["branding"]
    assets = DIST / "assets"
    shutil.copytree(HERE / "static", assets)
    if branding["assets"]:
        folder = ROOT / branding["assets"]
        # Notes and the church's own page templates may sit in the same folder; neither is served.
        skip = shutil.ignore_patterns("*.md", "templates")
        shutil.copytree(folder, assets, dirs_exist_ok=True, ignore=skip)
    shutil.copy(assets / "favicon.ico", DIST / "favicon.ico")  # browsers ask for /favicon.ico
    css = assets / "style.css"
    css.write_bytes(themed_css(css.read_bytes().decode("utf-8"), branding).encode("utf-8"))


def own_files(assets: Path) -> None:
    """The church's own files that a page may name, such as a map or a handout, for pages inside
    a website. What belongs to the frame or to the look stays behind: the website has its own."""
    branding = settings()["branding"]
    if not branding["assets"]:
        return
    kits = {p.name for p in (HERE / "static").iterdir()} | {branding["logo"], branding["stylesheet"]}
    shutil.copytree(ROOT / branding["assets"], assets, dirs_exist_ok=True,
                    ignore=lambda folder, names: {n for n in names if n.endswith(".md") or n == "templates" or Path(folder) == ROOT / branding["assets"] and n in kits})


PLACE_LABELS = {"youtube": "YouTube", "facebook": "Facebook", "vimeo": "Vimeo", "spotify": "Spotify"}


def players(record: dict, chosen: dict) -> list[dict]:
    """The ways the page can play a sermon: at most one audio and one video, the one the
    church prefers first. Each has the place's own offset, so a time in the transcript
    lands on the same words wherever it is played."""
    ways = records.playable(record)
    first = "youtube" if chosen["player"] == "video" else "audio"
    picked = []
    for kind in (first, "audio" if first == "youtube" else "youtube"):
        # Of two places of one kind, the one whose recording is the sermon itself (no
        # offset) is played before one that holds a longer recording, such as a stream.
        way = min((w for w in ways if w["kind"] == kind), key=lambda w: abs(w["offset"]), default=None)
        if way is None:
            continue
        label = PLACE_LABELS.get(way["place"], "YouTube" if kind == "youtube" else chosen["listen_label"] or "the podcast site")
        picked.append({**way, "label": label})
    return picked if chosen["switch"] else picked[:1]


def whole_length(record: dict, transcript: dict | None) -> float:
    """How long the recording the page's times are counted on is, the whole of it. Of a
    sermon in a service that is all of the service; how long the sermon is, is beside it."""
    return copies.timed_by(record).get("duration") or (transcript or {}).get("duration") or copies.length(record)


def load() -> list[dict]:
    """Every sermon that is ready for the website, newest first, with everything a page
    shows worked out from its record."""
    chosen = site()
    found = [r for r in records.every(include_hidden=False) if records.is_public(r)]
    sermons = sorted(found, key=records.sort_key, reverse=True)
    valid_topics = set(topics.names())
    synonyms = topics.synonyms()
    for s in sermons:
        s.setdefault("speaker", "")
        s.setdefault("passage", "")
        s["topical"] = bool(s.get("topical")) and not s["passage"]
        s["year"] = s["date"][:4]
        s["date_long"] = long_date(s["date"])
        d = date.fromisoformat(s["date"])
        s["date_short"] = f"{d:%b} {d.day}"
        s["players"] = players(s, chosen)
        s["blocks"] = blocks_for(s, chosen)
        # The names the page templates have always used, kept for a church's own templates.
        # A sermon shown to read has no player: these are empty.
        main = s["players"][0] if s["players"] else {"kind": "", "id": "", "url": "", "link": ""}
        s["youtube_id"] = main["id"] if main["kind"] == "youtube" else ""
        s["audio_url"] = main["url"] if main["kind"] == "audio" else ""
        s["link"] = main["link"]
        picture = s.get("picture") or {}
        s["image"] = f"%BASE%{picture['file']}" if picture.get("file") else picture.get("url", "")
        # A picture the church keeps with the sermon is what a shared link shows. A picture
        # that is only an address (a thumbnail, a podcast's art) leaves the site's own.
        s["image_url"] = f"{chosen['url'].rstrip('/')}/{picture['file']}" if picture.get("file") else ""
        transcript = records.read_transcript(s)
        s["duration"] = whole_length(s, transcript)
        s["duration_text"] = clock(s["duration"]) if s["duration"] else ""
        # A sermon with no summary written from its transcript shows the church's own words.
        s["summary"] = s.get("summary") or s.get("description") or ""
        s["passage_refs"] = passage_refs(s["passage"])
        s["books"] = list(dict.fromkeys(r.book for r in s["passage_refs"]))
        s["topics"] = [t for t in s.get("topics") or [] if t in valid_topics]
        s["sections"] = [
            {**sec, "note": sec.get("note", ""), "minutes": max(1, round((sec["end"] - sec["start"]) / 60))}
            for sec in s.get("sections") or []
            if sec["topic"] in valid_topics and sec["topic"] not in s["topics"]
        ]
        s["topic_synonyms"] = []
        s["paragraphs"], s["mentions"], s["reading_count"] = [], [], 0
        s["before"], s["after"], s["sermon_start"] = [], [], 0
        # Where the sermon sits in a recording of a whole service.
        bounds = copies.trims(s)
        s["passage_text"] = passage_text(s["passage_refs"])
        s["passage_verses"] = sum(len(b["verses"]) for b in s["passage_text"])
        if transcript:
            segments = transcript["segments"]
            spoken = transcript_refs(segments)
            readings = find_readings(segments, s["passage_refs"] + [r for r, _ in spoken], tuple(chosen["bible"]["match"]))
            s["reading_count"] = len(readings)
            s["paragraphs"] = paragraphs(segments)
            if bounds:
                # Only the sermon is searched, indexed and shown; the rest is folded away.
                inside = within(segments, bounds)
                s["before"] = paragraphs(segments, range(0, inside.start))
                s["after"] = paragraphs(segments, range(inside.stop, len(segments)))
                s["paragraphs"] = paragraphs(segments, inside)
                times = {int(segments[i][0]) for i in inside}
                spoken = [(ref, t) for ref, t in spoken if t in times]
                s["sections"] = [sec for sec in s["sections"] if bounds["start"] <= sec["start"] < bounds["end"]]
                s["sermon_start"] = bounds["start"]
                s["service_text"], s["duration"] = s["duration_text"], bounds["end"] - bounds["start"]
                s["duration_text"] = clock(s["duration"])
            s["topic_synonyms"] = [w for t in s["topics"] for w in synonyms.get(t, [])]
            starts = {sec["start"]: sec for sec in s["sections"]}
            for p in s["before"] + s["paragraphs"] + s["after"]:
                p["section"] = starts.get(p["t"])
                p["html"] = paragraph_html(p["segs"], segments, readings)
            # Collapse repeats: one entry per distinct reference, first time it's heard.
            seen: dict[str, dict] = {}
            for ref, t in spoken:
                entry = seen.setdefault(ref.label, {"ref": ref, "t": t, "count": 0})
                entry["count"] += 1
            s["mentions"] = sorted(seen.values(), key=lambda m: m["ref"].sort_key)
        s["has_transcript"] = bool(s["paragraphs"])
        # What is the church's own to know never reaches a page, not even by a template of its own.
        for key in ("sources", "history"):
            s.pop(key, None)
        s["media"] = [m for m in copies.media(s) if m.get("play") is not False]
    return sermons


def scripture_index(sermons: list[dict]) -> dict:
    """book -> {'whole': [...], 'chapters': {n: {'primary': [...], 'mentions': [...]}}}"""
    index = {
        b: {"whole": [], "chapters": defaultdict(lambda: {"primary": [], "mentions": []})}
        for b in BOOK_NAMES
    }
    for s in sermons:
        primary_chapters = set()
        for ref in s["passage_refs"]:
            if ref.chapter is None:
                index[ref.book]["whole"].append({"sermon": s, "ref": ref})
            for ch in ref.chapters:
                if (ref.book, ch) in primary_chapters:
                    continue  # another range in the same chapter: one entry names them all
                primary_chapters.add((ref.book, ch))
                here = list(dict.fromkeys(r for r in s["passage_refs"] if r.book == ref.book and ch in r.chapters))
                index[ref.book]["chapters"][ch]["primary"].append({"sermon": s, "ref": ref, "refs": here, "label": written(here)})
        by_chapter: dict[tuple, list] = defaultdict(list)
        for m in s["mentions"]:
            for ch in m["ref"].chapters:
                if (m["ref"].book, ch) not in primary_chapters:
                    by_chapter[(m["ref"].book, ch)].append(m)
        for (book, ch), mentions in by_chapter.items():
            index[book]["chapters"][ch]["mentions"].append(
                {"sermon": s, "items": mentions, "t": min(m["t"] for m in mentions)}
            )
    for book in index.values():
        for ch in book["chapters"].values():
            ch["primary"].sort(key=lambda e: (e["ref"].verse or 0, e["sermon"]["date"]))
            ch["mentions"].sort(key=lambda e: e["sermon"]["date"], reverse=True)
    return index


def chapter_refs(entry: dict) -> dict:
    """One book's references in the compact form search uses: for each chapter, the sermons
    preached from it and the ones that mention it, each with the verses covered in that
    chapter ([first, last]; the whole chapter is [1, 999])."""

    def span(ref: Ref, chapter: int) -> list[int]:
        if ref.verse is None:
            return [1, 999]
        last_chapter = ref.end_chapter or ref.chapter
        lo = ref.verse if ref.chapter == chapter else 1
        hi = (ref.end_verse or ref.verse) if last_chapter == chapter else 999
        return [lo, hi]

    def who(s: dict) -> dict:
        return {"id": s["id"], "title": s["title"], "date": s["date_long"], "speaker": s["speaker"]}

    out = {}
    for n, ch in entry["chapters"].items():
        out[n] = {
            "preached": [{**who(e["sermon"]), "label": e["label"], "v": span(ref, n)} for e in ch["primary"] for ref in e["refs"]],
            "mentioned": [
                {**who(e["sermon"]), "label": m["ref"].label, "v": span(m["ref"], n), "t": m["t"]}
                for e in ch["mentions"]
                for m in e["items"]
                if n in m["ref"].chapters
            ],
        }
    return out


def template_loader():
    """The built-in templates, with the church's own (`templates` under [website] in design/design.toml) looked in first.
    A file there with the same name as a built-in one replaces it."""
    folder = settings()["branding"]["templates"]
    if not folder:
        return FileSystemLoader(HERE / "templates")
    if not (ROOT / folder).is_dir():
        raise ConfigError(f"The folder of the church's own templates for the website, {ROOT / folder}, was not found (`templates` under [website] in design/design.toml).")
    return ChoiceLoader([FileSystemLoader(ROOT / folder), FileSystemLoader(HERE / "templates")])


def environment(frame: bool = True) -> Environment:
    """What reads the page templates, the church's own among them. Without a frame, a page
    that asks for base.html is given one that has none."""
    loader = template_loader()
    if not frame:
        loader = ChoiceLoader([DictLoader({"base.html": (HERE / "templates" / "_inside.html").read_text(encoding="utf-8")}), loader])
    env = Environment(
        loader=loader,
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["clock"] = clock
    env.filters["bookslug"] = slug
    env.filters["topicslug"] = topics.topic_slug
    return env


def build(base: str = "/", run_pagefind: bool = True, moved: bool | None = None) -> None:
    """`moved` is given where the website is to be as before the move, though the setting says otherwise."""
    base = "/" + base.strip("/") + "/" if base.strip("/") else "/"
    if wrong := stops():  # before anything of the last one is taken away
        raise SystemExit("\n".join(wrong))
    chosen = site()
    chosen["moved"] = chosen["moved"] if moved is None else moved
    sermons = load()
    # With no sermon ready, the site is still built: a home page in the church's look that
    # says sermons will appear there, every asset, and empty lists and files, so a new
    # church's first push publishes something.
    # What the page templates see as `cfg`: the church, its look, and this tool's settings.
    # `source` holds the "listen on" link under the name templates have always used.
    listen = {"listen_label": chosen["listen_label"], "listen_url": chosen["listen_url"]}
    cfg = {**settings(), "site": chosen, "bible": chosen["bible"], "source": listen}
    cfg["bible"].setdefault("link", {"label": "", "url": "", "note": ""})
    site_url = chosen["url"].rstrip("/")
    watched = sum(bool(s["players"]) and s["players"][0]["kind"] == "youtube" for s in sermons)
    shared = dict(
        cut="",
        base=base,
        cfg=cfg,
        site_title=chosen["title"],
        church_name=cfg["church"]["name"],
        site_url=site_url,
        # Most sermons are watched rather than listened to: changes a few words on the site.
        video=watched * 2 > len(sermons),
    )

    whole = not chosen["moved"]  # the website that stands by itself. Once the pages are in the church's own, its address leads there

    # Empty dist/ rather than deleting it, so a preview server running in it keeps working.
    DIST.mkdir(exist_ok=True)
    for child in DIST.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    look_stops()
    if whole:
        copy_static()
    env = environment()
    pages: list[tuple[str, str, dict]] = []

    def render(template: str, out: str, **ctx) -> None:
        pages.append((template, out, ctx))
        if not whole:
            return
        path = DIST / out
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            html = env.get_template(template).render(**ctx, page_url=f"{site_url}/{out.removesuffix('index.html')}").replace("%BASE%", base)
        except TemplateError as err:  # what a template does with a sermon shows only now
            raise SystemExit(f"The website was not made: the page {out} could not be, by the template {template} ({err.message or type(err).__name__}). "
                             "Put that right (design/design.toml, `templates` under [website]) and make it again. The one that is online stays as it is.") from None
        path.write_text(html, encoding="utf-8")

    index = scripture_index(sermons)
    transcribed = sum(s["has_transcript"] for s in sermons)

    speakers: dict[str, list] = defaultdict(list)
    years: dict[str, list] = defaultdict(list)
    for s in sermons:
        years[s["year"]].append(s)
        if s["speaker"]:
            speakers[s["speaker"]].append(s)
    speaker_list = sorted(speakers.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    shared["first_year"] = min(years) if years else ""
    # With one preacher (or none named) a Speakers page says nothing: leave it out.
    show_speakers = len(speakers) > 1
    shared["show_speakers"] = show_speakers
    env.globals.update(shared)

    by_topic: dict[str, list] = defaultdict(list)
    for s in sermons:
        for t in s["topics"]:
            by_topic[t].append(s)
    parts: dict[str, list] = defaultdict(list)
    for s in sermons:
        for sec in s["sections"]:
            parts[sec["topic"]].append({"sermon": s, **sec})
    groups = [
        {
            "name": g["group"],
            "topics": [
                {
                    "name": t["name"],
                    "about": t.get("about", ""),
                    "synonyms": t.get("synonyms", []),
                    "slug": topics.topic_slug(t["name"]),
                    "sermons": by_topic[t["name"]],
                    "parts": parts[t["name"]],
                }
                for t in g["topics"]
                if by_topic[t["name"]] or parts[t["name"]]
            ],
        }
        for g in topics.groups()
    ]
    groups = [g for g in groups if g["topics"]]

    book_stats = []
    for name in BOOK_NAMES:
        entry = index[name]
        preached = {e["sermon"]["id"] for c in entry["chapters"].values() for e in c["primary"]}
        preached |= {e["sermon"]["id"] for e in entry["whole"]}
        mentioned = {e["sermon"]["id"] for c in entry["chapters"].values() for e in c["mentions"]}
        book_stats.append(
            {
                "name": name,
                "testament": TESTAMENT[name],
                "preached": len(preached),
                "mentioned": len(mentioned - preached),
            }
        )

    book_names = {alias.lower(): [name, slug(name)] for alias, name in book_aliases().items()}
    topic_index = [
        {
            "name": t["name"],
            "about": t["about"],
            "synonyms": t["synonyms"],
            "url": f"topics/{t['slug']}/",
            "sermons": len(t["sermons"]),
            "sections": len(t["parts"]),
        }
        for g in groups
        for t in g["topics"]
    ]
    render(
        "index.html",
        "index.html",
        recent=sermons[:12],
        total=len(sermons),
        transcribed=transcribed,
        first_year=min(years) if years else "",
        book_aliases=book_names,
        topic_index=topic_index,
    )
    render("all.html", "all/index.html", years=sorted(years.items(), reverse=True), total=len(sermons))
    if show_speakers:
        render("speakers.html", "speakers/index.html", speakers=speaker_list)
    render("scripture.html", "scripture/index.html", books=book_stats)
    render(
        "topics.html",
        "topics/index.html",
        groups=groups,
        tagged=sum(bool(s["topics"]) for s in sermons),
        total=len(sermons),
    )
    for g in groups:
        for t in g["topics"]:
            render("topic.html", f"topics/{t['slug']}/index.html", t=t, group=g["name"])
    for i, s in enumerate(sermons):
        render(
            "sermon.html",
            f"sermon/{s['id']}/index.html",
            s=s,
            newer=sermons[i - 1] if i else None,
            older=sermons[i + 1] if i + 1 < len(sermons) else None,
        )
    for name in BOOK_NAMES:
        entry = index[name]
        chapters = [
            {"n": n, **entry["chapters"][n]}
            for n in range(1, CHAPTERS[name] + 1)
            if n in entry["chapters"]
        ]
        render(
            "book.html",
            f"scripture/{slug(name)}/index.html",
            book=name,
            whole=entry["whole"],
            chapters=chapters,
            chapter_word="Psalm" if name == "Psalms" else "Chapter",
        )

    def beside_the_pages(to: Path) -> None:
        """What the pages fetch, and their pictures: the same with a frame and without."""
        # Each sermon's own picture, where the church keeps one with its data.
        for s in sermons:
            picture = (s.get("picture") or {}).get("file")
            if picture and (DATA / picture).exists():
                (to / "pictures").mkdir(parents=True, exist_ok=True)
                shutil.copy(DATA / picture, to / picture)
        # One file per book of who preached from or mentioned each chapter, fetched when someone
        # searches for a reference like "Matthew 12" or "John 1:23".
        for name in BOOK_NAMES:
            path = to / "refs" / f"{slug(name)}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(chapter_refs(index[name]), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        # One small file per chapter, fetched when a reader opens a passage.
        for name, chapters in bible(chosen["bible"]["display"]).items():
            folder = to / "bible" / slug(name)
            folder.mkdir(parents=True, exist_ok=True)
            for n, verses in enumerate(chapters, 1):
                (folder / f"{n}.json").write_text(
                    json.dumps(verses, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
                )

    def latest(address: str) -> str:
        """The newest sermon, for the church website's "Latest sermon" card. With none yet,
        every key is there and empty, and `count` is 0."""
        newest = sermons[0] if sermons else None
        return json.dumps({
            "id": newest["id"] if newest else None,
            "title": newest["title"] if newest else None,
            "date": newest["date_long"] if newest else None,
            "speaker": newest["speaker"] if newest else None,
            "passage": newest["passage"] if newest else None,
            "minutes": round(newest["duration"] / 60) if newest and newest["duration"] else None,
            "summary": newest.get("summary", "") if newest else None,
            "topics": newest["topics"] if newest else [],
            "url": f"{address}/sermon/{newest['id']}/" if newest else None,
            **(inside.plays(newest) if newest else {"plays": "", "action": None}),
            "count": len(sermons),
        }, ensure_ascii=False)

    if whole:
        beside_the_pages(DIST)
    (DIST / "latest.json").write_text(latest(site_url if whole else chosen["inside"].rstrip("/")), encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    if whole and run_pagefind:
        subprocess.run(
            [sys.executable, "-m", "pagefind", "--site", str(DIST)], check=True
        )
    if chosen["inside"]:
        to = DIST / inside.FOLDER

        def files(folder: Path, _base: str) -> None:
            beside_the_pages(folder)
            (folder / "latest.json").write_text(latest(chosen["inside"].rstrip("/")), encoding="utf-8")
            own_files(folder / "assets")

        bare = environment(frame=False)
        bare.globals.update(shared)
        try:
            inside.make(to, bare, pages, chosen, {"sermons": sermons, "groups": groups, "topic_index": topic_index, "book_aliases": book_names,
                                                  "church": cfg["church"]["name"], "kit": version.current()}, files, run_pagefind)
        except TemplateError as err:
            raise SystemExit(f"The website was not made: a page without its frame could not be, by the template {getattr(err, 'name', None) or 'of the church'} "
                             f"({err.message or type(err).__name__}). Put that right (design/design.toml, `templates` under [website]) and make it again.") from None
        if chosen["moved"]:
            inside.lead_on(DIST, to, chosen, base)

    live.mark(DIST, base, chosen["moved"])
    if not sermons:
        print(f"{records.NONE_READY} The site was built with a home page that says sermons will appear there -> {DIST}")
    else:
        print(f"built {len(sermons)} sermon pages ({transcribed} with transcripts) -> {DIST}")

    if chosen["inside"]:
        print(f"The pages for {chosen['inside']} are in {DIST / inside.FOLDER}" + ("; what is at the old address leads there" if chosen["moved"] else ""))

