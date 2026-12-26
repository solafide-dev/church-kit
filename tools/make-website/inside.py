"""The pages without a frame, for the church's own website to hold: `dist/inside/`.

The church's website puts its own header, menu and footer around them, and gives them its colours
and fonts. docs/form.md describes the form for whoever builds that website; FORM is its number.

The pages come from the same templates, stylesheet and scripts as the website that stands alone,
so there is one of each to keep right. What is different here:

- `_inside.html` stands in for `base.html`, and a page is kept as its parts and the facts about it;
- every class, id and variable has `ck-` in front, so that none is the website's own;
- the stylesheet names nothing but ChurchKit's own parts, and takes every colour from a variable;
- the scripts find out for themselves where they are, and keep to ChurchKit's own parts.
"""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from urllib.parse import urlsplit

from kit.bible import slug

HERE = Path(__file__).parent
FORM = 1  # goes up when a website that knew the last one would come out wrong. A fact more is not that
FOLDER = "inside"
P = "ck-"
CUT = f"[cut {uuid.uuid4().hex}]"  # between the parts of a page: another each time, so no page has it
KINDS = {"index.html": "search", "all.html": "all", "speakers.html": "speakers", "scripture.html": "scripture", "book.html": "book",
         "topics.html": "topics", "topic.html": "topic", "sermon.html": "sermon"}
SECTIONS = (("search", "Search", ""), ("scripture", "Scripture", "scripture/"), ("topics", "Topics", "topics/"), ("all", "Sermons", "all/"),
            ("speakers", "Speakers", "speakers/"))
UNDER = {"sermon": "all", "book": "scripture", "topic": "topics"}
SCRIPTS = {"search": "search.js", "sermon": "sermon.js"}


def base_of(url: str) -> str:
    return f"/{urlsplit(url).path.strip('/')}/"


def wrong(address, moved, url: str, looked=False) -> str:
    """What is wrong with where the pages are said to go, or ""."""
    if not isinstance(address, str) or not isinstance(moved, bool) or not isinstance(looked, bool):
        return "'inside' is an address in quotes, and 'moved' and 'looked' are each true or false."
    if not address:
        return "'moved' is true, and 'inside' does not say where the pages are now." if moved else ""
    parts = urlsplit(address)
    if parts.scheme != "https" or not parts.hostname or not re.fullmatch(r"[a-z0-9.-]+(:\d+)?", parts.netloc.lower()) or not re.fullmatch(r"(/(?!\.+(/|$))[A-Za-z0-9_.~-]+)+/?", parts.path) or parts.query or parts.fragment:
        return f"'inside' is {address!r}. It is the place in the church's own website where the sermon pages go, such as https://yourchurch.org/sermons, in plain letters and digits."
    place, old = (urlsplit(a.rstrip("/").lower()) for a in (address, url))
    site = lambda parts: parts.netloc.removesuffix(":443").removeprefix("www.")  # one website, by either name
    if site(place) == site(old) and f"{place.path}/".startswith(f"{old.path}/") and place.path != old.path:
        return (f"'inside' is {address!r}, which is below 'url' ({url}). What is at 'url' is to lead there one day, and would then lead to itself without end. "
                "'inside' is in the church's main website, at that website's own address.")
    if site(place) == site(old) and place.path == old.path:
        return "'inside' and 'url' are the same address. 'url' is where the sermon website is, or was, by itself; 'inside' is its place in the church's own website."
    return ""


# Names --------------------------------------------------------------------------------

TAG = re.compile(r"""<(script|style)\b.*?</\1\s*>|<[a-zA-Z](?:[^<>"']|"[^"]*"|'[^']*')*>""", re.S | re.I)
NAMING = re.compile(r"""(\s(?:class|id|for|list|aria-controls|aria-labelledby|aria-describedby)=)(["'])(.*?)\2""", re.S)
LINK = re.compile(r"""(\shref=)(["'])(.*?)\2""", re.S)
SEARCHES = re.compile(r"""\sdata-pagefind-(?!ignore\b)[\w-]+(?:=(?:"[^"]*"|'[^']*'))?""")
TOOK_OVER = re.compile(r"""\sautofocus(?=[\s>])|\sonsubmit="return false\"""")


def named(name: str) -> str:
    return name if name.startswith(P) or not name else P + name


def marked(page: str, base: str) -> str:
    """A page's HTML with every class and id called ck-..., and the links to a place on a page with them."""
    def link(m):
        to, _, place = m[3].partition("#")
        return f"{m[1]}{m[2]}{to}#{named(place)}{m[2]}" if place and (not to or to.startswith(base)) else m[0]

    def tag(m):
        if m[1]:
            return m[0]
        out = NAMING.sub(lambda a: a[1] + a[2] + " ".join(map(named, a[3].split())) + a[2], TOOK_OVER.sub("", m[0]))
        return LINK.sub(link, out)

    return re.sub(rf'<span class="{P}pill">\s*</span>', "", TAG.sub(tag, page))  # a label with nothing in it would be an empty box


def unsearched(page: str) -> str:
    """Without what the search index was made from. A website that makes a search of its own with
    the same program would otherwise find its own pages left out, since these ask to be the only ones."""
    return TAG.sub(lambda m: m[0] if m[1] else SEARCHES.sub("", m[0]), page)


# The stylesheet -----------------------------------------------------------------------

# What each variable is until the website says otherwise: it follows the text around it.
UNSAID = {
    "text": "currentColor", "muted": "var(--ck-text, currentColor)", "line": "color-mix(in srgb, currentColor 25%, transparent)",
    "surface": "transparent", "accent": "currentColor", "accent-soft": "color-mix(in srgb, currentColor 9%, transparent)", "on-accent": "currentColor",
    "mark": "Mark", "reading": "color-mix(in srgb, currentColor 7%, transparent)", "shadow": "none", "display": "inherit", "sans": "inherit",
    "radius": "0px", "pill-radius": "0px", "heading-case": "none", "heading-spacing": "normal",
}
SAME = {"band": "surface", "band-text": "text", "band-muted": "muted", "band-line": "line"}  # there is no band here
# The website's own, or the frame's: a bare element, and the parts of base.html.
LEFT_OUT = re.compile(r"^(\*|html|body|:root|:focus-visible|h1|h2|a|a:hover|select|mark|mark\.current|\.(wrap|bar|brand|mark|wordmark|site-footer|hero|band)\b.*)$")
# Every element the pages have but headings, paragraphs and plain links, which are the website's to
# style. Not what is in a drawing (circle, path): that would lose its shape.
OWN = ("article", "aside", "audio", "b", "button", "details", "div", "footer", "form", "header", "iframe", "img", "input", "label", "li", "mark", "nav", "ol", "option",
       "section", "select", "small", "span", "summary", "sup", "svg", "time", "ul")
START = f"""/* ChurchKit's sermon pages, inside a website. Made by ChurchKit: it is replaced each time.
   Say your colours and fonts with the --ck- variables, and change a part with a rule that begins `body .ck`. */
.ck, .ck *, .ck *::before, .ck *::after {{ box-sizing: border-box; }}
.ck :is([class], {", ".join(OWN)}) {{ all: revert; box-sizing: border-box; }}
"""


def _blocks(css: str) -> list[tuple[str, str]]:
    """The stylesheet as (what stands before the braces, what is in them), in order."""
    out, at, depth, start, head = [], 0, 0, 0, ""
    for at, c in enumerate(css):
        if c == "{":
            if not depth:
                head, start = css[start:at].strip(), at + 1
            depth += 1
        elif c == "}":
            depth -= 1
            if not depth:
                out.append((head, css[start:at].strip()))
                start = at + 1
    return out


def _names_in(selector: str) -> str:
    return re.sub(r"([.#])([a-zA-Z][\w-]*)", lambda m: m[1] + (m[2] if m[2] == P[:-1] else named(m[2])), selector)


def _selector(one: str) -> str:
    return f".ck {_names_in(one)}"


def _said(line: str) -> str:
    """One declaration: a font said one part at a time, so that it can be the website's own, and
    every variable with what it is until the website says it."""
    if m := re.fullmatch(r"font:\s*(\d+) ([\d.]+rem) var\(--(\w+)\)", line):
        line = f"font-weight: {m[1]}; font-size: {m[2]}; font-family: var(--{m[3]})"
    return re.sub(r"var\(--([\w-]+)\)", lambda m: (lambda n: f"var(--{P}{n}, {UNSAID[n]})")(SAME.get(m[1], m[1])), line)


def _rules(css: str) -> str:
    out = []
    for head, body in _blocks(css):
        if head.startswith("@media"):
            if "print" not in head and "prefers-color-scheme" not in head and (inner := _rules(body)):
                out.append(f"{head} {{\n{inner}\n}}")
            continue
        kept = [_selector(s) for s in (one.strip() for one in head.split(",")) if not LEFT_OUT.match(s)]
        if kept:
            out.append(f"{', '.join(kept)} {{ {'; '.join(_said(d.strip()) for d in body.split(';') if d.strip())}; }}")
    return "\n".join(out)


def stylesheet() -> str:
    css = re.sub(r"/\*.*?\*/", "", (HERE / "static" / "style.css").read_text(encoding="utf-8"), flags=re.S)
    return START + _rules(css) + "\n" + (HERE / "inside.css").read_text(encoding="utf-8")


# The scripts --------------------------------------------------------------------------

# What a script does differently here: each line as it is in static/, how often, and what stands
# in its place. A line that is not there any more stops the making, and tests/test_inside.py.
BASE = ('const base = window.SITE_BASE || "/";', 1, 'const base = new URL("../", import.meta.url).pathname; // the scripts are in assets/, wherever the website has that')
CHANGES = {
    "search.js": [
        BASE,
        ("window.TOPICS || []", 1, "about.topics"),
        ("(window.BOOKS || {})", 1, "about.books"),
        ("let pagefind;", 1, "let pagefind;\nlet about = { topics: [], books: {} };"),
        ("async function init() {\n  readState();", 1,
         'async function init() {\n  $("search-form").addEventListener("submit", (event) => event.preventDefault());\n  readState();\n'
         "  try {\n    about = await (await fetch(`${base}assets/ck-search.json`)).json();\n  } catch (err) {\n    /* the words are still searched, without topics and references */\n  }"),
        ("\ninit();", 1, '\nif (input) init(); // with no sermon yet, there is nothing to search'),
    ],
    "sermon.js": [
        BASE,
        ('box.querySelector("#youtube")', 1, 'box.querySelector("[data-video]")'),
        # The website may have a video of its own, by the same program of YouTube's.
        ("  window.onYouTubeIframeAPIReady = () => {", 1, "  const begin = () => {"),
        ('  const script = document.createElement("script");\n  script.src = "https://www.youtube.com/iframe_api";\n  document.head.append(script);', 1,
         "  if (window.YT?.Player) begin();\n  else {\n    const before = window.onYouTubeIframeAPIReady;\n    window.onYouTubeIframeAPIReady = () => {\n      before?.();\n      begin();\n    };\n"
         '    if (!document.querySelector(\'script[src^="https://www.youtube.com/iframe_api"]\')) {\n      const script = document.createElement("script");\n'
         '      script.src = "https://www.youtube.com/iframe_api";\n      document.head.append(script);\n    }\n  }'),
        ('[...document.querySelectorAll("[data-player]")]', 1, '[...document.querySelectorAll(".ck [data-player]")]'),
        ('closest("button[data-t]")', 2, 'closest(".ck button[data-t]")'),
        ('closest("a[data-r]")', 1, 'closest(".ck a[data-r]")'),
        ('new window.PagefindHighlight({ highlightParam: "highlight" })', 1, 'new window.PagefindHighlight({ highlightParam: "highlight", markContext: ".ck-transcript" })'),
        ('const pop = document.getElementById("verse-pop");', 1,
         'const pop = document.getElementById("verse-pop");\nif (pop && "popover" in pop) pop.popover = "manual"; // over everything of the website\'s\n'
         'const closePop = () => {\n  if (pop.popover && pop.matches(":popover-open")) pop.hidePopover();\n  pop.hidden = true;\n};'),
        ("  pop.hidden = false;\n", 1, '  pop.hidden = false;\n  if (pop.popover && !pop.matches(":popover-open")) pop.showPopover();\n'),
        ("      pop.hidden = true;\n", 1, "      closePop();\n"),
        ('if (event.key === "Escape") pop.hidden = true;', 1, 'if (event.key === "Escape") closePop();'),
        ("  aboutWasOpen = null;\n});", 1, '  aboutWasOpen = null;\n  document.documentElement.classList.remove("printing");\n});'),
        ('addEventListener("click", () => window.print())', 1,
         'addEventListener("click", () => {\n  document.documentElement.classList.add("printing"); // the sermon alone, without what the website has around it\n  window.print();\n})'),
    ],
}


def script(name: str, text: str = "") -> str:
    text = text or (HERE / "static" / name).read_text(encoding="utf-8")
    for was, times, now in CHANGES[name]:
        if text.count(was) != times:
            raise SystemExit(f"The pages without a frame could not be made: static/{name} no longer has {was.strip()!r} {times} time(s), which inside.py changes for them.")
        text = text.replace(was, now)
    text = re.sub(r'((?:\$|getElementById)\(")([\w-]+)(?="\))', lambda m: m[1] + named(m[2]), text)
    text = re.sub(r'((?:querySelector(?:All)?|closest)\(")([^"]+)(?="\))', lambda m: m[1] + _names_in(m[2]), text)
    text = re.sub(r'(classList\.\w+\(")([\w-]+)(?="\))', lambda m: m[1] + named(m[2]), text)
    text = re.sub(r'(target\.id === ")([\w-]+)(?=")', lambda m: m[1] + named(m[2]), text)
    return re.sub(r'(\bel\("\w+", ")([^"]+)(?=")', lambda m: m[1] + " ".join(map(named, m[2].split())), text)


# Making it ----------------------------------------------------------------------------


def _json(path: Path, what) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(what, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def _plain(markup: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", markup)).split())


def listed(sermon: dict, base: str) -> dict:
    """What a website may want to say of a sermon outside its own page, such as a card on its first page."""
    ref = next(iter(sermon["passage_refs"]), None)
    return {
        "id": sermon["id"], "href": f"{base}sermon/{sermon['id']}/", "title": sermon["title"], "date": sermon["date"], "date_text": sermon["date_long"],
        "speaker": sermon["speaker"], "passage": sermon["passage"],
        "passage_href": f"{base}scripture/{slug(ref.book)}/" + (f"#{P}c{ref.chapter}" if ref.chapter else "") if ref else "",
        "summary": sermon["summary"], "topics": sermon["topics"], "picture": sermon["image"].replace("%BASE%", base),
        "minutes": round(sermon["duration"] / 60) if sermon["duration"] else None, **plays(sermon),
        "players": [{"kind": p["kind"], "id": p.get("id") or "", "url": p["url"], "offset": p["offset"], "label": p["label"]} for p in sermon["players"]],
    }


def plays(sermon: dict) -> dict:
    """What its page plays: "video", "audio", or "" for a sermon only to read (posted nowhere yet),
    so a card can say "Watch", "Listen" or "Read" and never promise sound."""
    kind = sermon["players"][0]["kind"] if sermon["players"] else ""
    return {"plays": {"youtube": "video", "audio": "audio"}.get(kind, ""), "action": {"youtube": "Watch", "audio": "Listen"}.get(kind, "Read")}


def make(to: Path, env, pages: list[tuple[str, str, dict]], chosen: dict, facts: dict, common, search: bool) -> None:
    """Everything in `to`. `pages` is (template, address, what the template is given) for each page; `common`
    puts in a folder what is the same whether the pages have a frame or not (the Bible, the pictures, the references)."""
    address = chosen["inside"].rstrip("/")
    base, sermons = base_of(address), facts["sermons"]
    # While the pages are in two places, a search engine is told of one: where people find them now.
    leading = address if chosen["moved"] else chosen["url"].rstrip("/")
    env.globals.update(base=base, site_url=address, cut=CUT)
    files, whole, about = to / "files", Path(tempfile.mkdtemp(prefix="kit-inside-")), []
    try:
        for template, out, ctx in pages:
            place = out.removesuffix("index.html")
            made = env.get_template(template).render(**ctx, page_url=f"{address}/{place}").replace("%BASE%", base).split(CUT)
            if len(made) != 6:
                raise SystemExit(f"The website was not made: the page {out}, by the template {template}, does not begin with {{% extends \"base.html\" %}}, so for the "
                                 "church's own website it cannot be taken out of its frame. Put that right (design/design.toml, `templates` under [website]) and make it again.")
            _, title, description, top, main, _ = made
            top, main = (f'<div class="ck {P}{part}" data-ck-page="/{place}">\n{marked(said, base).strip()}\n</div>\n' for part, said in (("top", top), ("main", main)))
            for name, said in (("top", top), ("main", main)):
                path = to / "pages" / place / f"{name}.html"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(unsearched(said), encoding="utf-8", newline="\n")
            (whole / place).mkdir(parents=True, exist_ok=True)
            (whole / out).write_text(f'<!doctype html><html lang="en"><body>\n{top}{main}</body></html>\n', encoding="utf-8")
            kind = KINDS[template]
            sermon = ctx.get("s") if kind == "sermon" else None
            picture = ((sermon or {}).get("picture") or {}).get("file") or ""
            about.append({
                "path": place, "href": base + place, "canonical": f"{leading}/{place}", "kind": kind, "section": UNDER.get(kind, kind), **({"sermon": sermon["id"]} if sermon else {}),
                "title": "Sermons" if kind == "search" else _plain(title).removesuffix(f"· {chosen['title']}").strip(), "description": _plain(description),
                "picture": base + picture if picture else "", "scripts": [f"{base}assets/{P}{SCRIPTS[kind]}"] if kind in SCRIPTS and sermons else [],
            })
        common(files, base)
        (files / "assets").mkdir(parents=True, exist_ok=True)
        (files / "assets" / f"{P[:-1]}.css").write_text(stylesheet(), encoding="utf-8", newline="\n")
        for name in CHANGES:
            (files / "assets" / f"{P}{name}").write_text(script(name), encoding="utf-8", newline="\n")
        (files / "assets" / f"{P}search.json").write_text(json.dumps({"topics": facts["topic_index"], "books": facts["book_aliases"]}, ensure_ascii=False), encoding="utf-8")
        notes = env.get_template("_notes.html").make_module(vars={})
        must = [("bible", notes.bible_credit()), ("transcripts", notes.machine_made())] + ([("credit", notes.made_with())] if chosen["credit"] else [])
        there = {a["kind"] for a in about}
        _json(to / "site.json", {
            "form": FORM, "kit": facts["kit"], "url": address, "base": base, "title": chosen["title"], "church": facts["church"], "language": "en", "count": len(sermons),
            "styles": [f"{base}assets/{P[:-1]}.css"],
            "sections": [{"kind": kind, "label": label, "href": base + at} for kind, label, at in SECTIONS if kind in there],
            "listen": {"label": _plain(str(notes.listen())), "href": chosen["listen_url"]} if chosen["listen_url"] else None,
            "must_show": [{"about": of, "html": str(line), "text": _plain(str(line))} for of, line in must],
            "topics": [{"name": t["name"], "group": g["name"], "about": t["about"], "href": f"{base}topics/{t['slug']}/", "sermons": len(t["sermons"]), "sections": len(t["parts"])}
                       for g in facts["groups"] for t in g["topics"]],
        })
        _json(to / "pages.json", about)
        _json(to / "sermons.json", [listed(s, base) for s in sermons])
        if search:
            subprocess.run([sys.executable, "-m", "pagefind", "--site", str(whole), "--output-path", str(files / "pagefind")], check=True)
    finally:
        shutil.rmtree(whole, ignore_errors=True)


# The old address ----------------------------------------------------------------------

LEADS_ON = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="canonical" href="{to}">
  <meta property="og:url" content="{to}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">{picture}
  <script>location.replace({js} + location.search + location.hash.replace(/^#(?!ck-)(?=.)/, "#ck-"));</script>
  <noscript><meta http-equiv="refresh" content="0; url={to}"></noscript>
</head>
<body><p>This page has moved to <a href="{to}">{to}</a>.</p></body>
</html>
"""
# Any other address: a page that is gone, or was never there. The church's own website says so.
NO_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="robots" content="noindex">
  <script>
    var base = {base}, at = location.pathname;
    location.replace({js} + (at.indexOf(base) === 0 ? at.slice(base.length) : "") + location.search + location.hash.replace(/^#(?!ck-)(?=.)/, "#ck-"));
  </script>
</head>
<body><p>The sermons have moved to <a href="{to}">{to}</a>.</p></body>
</html>
"""


def lead_on(to: Path, pages: Path, chosen: dict, old_base: str) -> None:
    """What the old address serves once the pages are in the church's own website: each old page
    leads to its new one, with what stands behind it (`?t=`, `?q=`, a place on the page)."""
    address = chosen["inside"].rstrip("/") + "/"
    safe = lambda text: json.dumps(text).replace("<", "\\u003c")
    for page in json.loads((pages / "pages.json").read_text(encoding="utf-8")):
        new = address + page["path"]
        picture = f'\n  <meta property="og:image" content="{html.escape(address + page["picture"].removeprefix(base_of(address)))}">' if page["picture"] else ""
        path = to / page["path"] / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(LEADS_ON.format(to=html.escape(new), js=safe(new), title=html.escape(page["title"]), description=html.escape(page["description"]), picture=picture),
                        encoding="utf-8", newline="\n")
    (to / "404.html").write_text(NO_PAGE.format(to=html.escape(address), js=safe(address), base=safe(old_base), title=html.escape(chosen["title"])), encoding="utf-8", newline="\n")
