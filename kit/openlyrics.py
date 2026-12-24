"""Songs as OpenLyrics files, which OpenLP reads and writes (https://openlyrics.org).

`read` gives a song of the library's shape from a file, and `write` a file from a song. A
file holds one order of singing, so one arrangement. What a song has and a file cannot
hold is in NOT_IN_A_FILE, and what OpenLP itself lets go when it takes the file in is in
NOT_KEPT_BY_OPENLP: `left_out` says which of them a song has.

Version 0.8 of the format is written, because it is the one OpenLP reads. 0.7, 0.8 and
0.9 are read.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, quoteattr

SPACE = "http://openlyrics.info/namespace/2009/song"
VERSION = "0.8"

# The letters OpenLP knows a part by. A tag is an ending there: it has no letter of its own.
LETTERS = {"verse": "v", "chorus": "c", "pre-chorus": "p", "bridge": "b", "tag": "e", "ending": "e", "other": "o"}
KINDS = {"v": "verse", "c": "chorus", "p": "pre-chorus", "b": "bridge", "e": "ending", "o": "other", "i": "other"}
NOBODY = "Author Unknown"  # what OpenLP writes for a song that has no author
INTRO = "intro"  # OpenLP's "i": a part of the kind "other", with this heading

NOT_IN_A_FILE = {
    "performers": "who recorded it",
    "tune": "the tune",
    "scripture": "its Scripture passages",
    "links": "its links",
    "files": "its files",
    "arrangements": "its other arrangements (each can have a file of its own)",
    "meter": "the time signature",
    "arrangement notes": "the arrangement's notes",
    "arranger": "that somebody arranged the music (the name is there, with no role)",
    "label": "a heading of the church's own over a part",
    "tag": "that a part is a tag (it is an ending)",
    "number": "exactly how some parts are numbered",
    "chords": "chords that no longer fit the words",
}
NOT_KEPT_BY_OPENLP = {
    "key": "the key",
    "tempo": "the tempo",
    "language": "the language",
    "other_titles": "every other title but the last",
}

_MARK = "ChurchKit song: "
_MARKED = re.compile(r"^ChurchKit song: (?P<id>[a-z0-9-]+)(?:, arrangement (?P<arrangement>[a-z0-9-]+)(?: \((?P<name>.+)\))?)?$")
_NAME = re.compile(r"^(?P<letter>[a-z])(?P<number>\d+)?(?P<half>[a-z])?$")
_CHORD = re.compile(r"\[[^\]\n]*\]")
_UNWRITABLE = re.compile("[^\t\n\r\u0020-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")


class NotOpenLyrics(ValueError):
    """The file is not a song in OpenLyrics. The message says why, in plain words."""


# Reading ------------------------------------------------------------------------------


def _tag(element) -> str:
    return element.tag.rpartition("}")[2] if isinstance(element.tag, str) else ""


def _tidy(text: str) -> str:
    return " ".join(text.split())


def _texts(properties, group: str, one: str) -> list:
    """The elements of a list such as <titles><title>, that have something in them."""
    return [e for g in properties if _tag(g) == group for e in g if _tag(e) == one and _tidy(e.text or "")]


def _chord(element) -> str:
    if element.get("name"):
        return element.get("name")
    root, structure, bass = (element.get(k) or "" for k in ("root", "structure", "bass"))  # as 0.9 has it
    return root + re.sub(r"^min", "m", structure) + (f"/{bass}" if bass else "")


BREAK, OPEN, CLOSE = "\f", "\x0e", "\x0f"  # a slide's end, and what stands round a chord until the line is whole


def _mixed(element, said: set) -> str:
    """What is inside <lines>, with "\\n" for a new line and a form feed for a slide's end. A new line in the file itself is only layout."""
    flat = lambda text: re.sub(r"\s+", " ", text or "")
    out = flat(element.text)
    for child in element:
        kind = _tag(child)
        if kind == "br":
            out += "\n"
        elif kind == "chord" and re.fullmatch(r"[A-Z]?[a-z]{4,}.*", _chord(child)):  # "[Refrain]", which OpenLP took for one
            out += f"[{_chord(child)}]" + _mixed(child, said)
        elif kind == "chord":
            out += f"{OPEN}{_chord(child)}{CLOSE}" + _mixed(child, said)
        elif kind == "p":
            out += BREAK + _mixed(child, said)
        elif kind == "comment":
            said.add("a comment inside the words")
        elif kind == "line":  # 0.7
            out += ("" if not out.strip() else "\n") + _mixed(child, said).strip()
        else:
            if kind == "tag":
                said.add("the formatting of some words (bold, colours)")
            out += _mixed(child, said)
        out += flat(child.tail)
    return out


def _part_lines(verse, said: set) -> tuple[list[str], list[int], list[str] | None]:
    """A part's lines, where a slide may end, and the lines with chords when it has any."""
    text = ""
    for block in (b for b in verse if _tag(b) == "lines"):
        if block.get("part"):
            said.add(f"who sings some lines ({block.get('part')})")
        here = _mixed(block, said)
        here = "\n".join([here] * max(int(block.get("repeat") or 1), 1))
        text += ("\n" if text else "") + here + (BREAK if block.get("break") else "")
    rows, breaks = [], []
    for row in text.split("\n"):
        pieces = [_tidy(p) for p in row.split(BREAK)]
        for n, piece in enumerate(pieces):
            if n and rows and any(rows):
                breaks.append(len(rows))
            if piece or len(pieces) == 1:  # a row that is only a break is not an empty line
                rows.append(piece)
    first = next((n for n, r in enumerate(rows) if r), len(rows))
    last = next((n for n in range(len(rows), 0, -1) if rows[n - 1]), 0)
    rows = rows[first:last]
    breaks = sorted({b - first for b in breaks if 0 < b - first < len(rows)})
    if not any(OPEN in row for row in rows):
        return rows, breaks, None  # "[Refrain]" is words here
    # Where there are chords, "[/]" and "[(G/B)]" are more of them, as OpenLP lets them be typed.
    rows = [row.replace(OPEN, "[").replace(CLOSE, "]") for row in rows]
    return [plain(row) for row in rows], breaks, rows


def plain(line: str) -> str:
    """A line without its chords."""
    return _tidy(_CHORD.sub("", line))


def _order(names: list[str], ids: list[str]) -> tuple[list[str], list[str]]:
    """An order's names as the ids of parts, and the names that fit none. OpenLP files say
    "c" for "c1", and "v1" for "v1a" and "v1b" together."""
    out, missing = [], []
    for name in names:
        halves = [i for i in ids if re.fullmatch(re.escape(name) + "[a-z]", i)]
        alike = [i for i in ids if re.fullmatch(re.escape(name) + r"\d+", i)] if not re.search(r"\d", name) else []
        if name in ids:
            out.append(name)
        elif halves:
            out += halves
        elif f"{name}1" in ids:
            out.append(f"{name}1")
        elif len(alike) == 1:
            out += alike
        elif name.endswith("1") and name[:-1] in ids:
            out.append(name[:-1])
        else:
            missing.append(name)
    return out, missing


def read(source: bytes | str) -> dict:
    """The song in an OpenLyrics file: `song`, in the library's shape; `id` and
    `arrangement`, when the file says which song of a church's library it was made from; and
    `said`, what the file has that a song's record does not hold. Raises NotOpenLyrics."""
    if isinstance(source, str):
        source = re.sub(r"^\s*<\?xml[^>]*\?>", "", source.lstrip("\ufeff")).encode("utf-8")
    if b"<!DOCTYPE" in source[:4096] or b"<!ENTITY" in source:
        raise NotOpenLyrics("it holds a document type or entities, which a song's file never needs")
    try:
        root = ET.fromstring(source)
    except (ET.ParseError, LookupError, ValueError) as err:
        raise NotOpenLyrics(f"it is not whole XML ({err})") from None
    if _tag(root) != "song":
        raise NotOpenLyrics(f"it begins with <{_tag(root)}>, and a song in OpenLyrics begins with <song>")
    properties = next((e for e in root if _tag(e) == "properties"), None)
    titles = _texts(properties, "titles", "title") if properties is not None else []
    if not titles:
        raise NotOpenLyrics("it has no title")
    said: set[str] = set()
    song: dict = {"title": _tidy(titles[0].text)}
    one = {_tag(e): _tidy(e.text or "") for e in properties}

    # Which song of the library it came from, and what else its comments say.
    comments, came_from = [], None
    for comment in _texts(properties, "comments", "comment"):
        kept = []
        for line in comment.text.strip().splitlines():
            if found := _MARKED.match(line.strip()):
                came_from = found
            else:
                kept.append(line.rstrip())
        if text := "\n".join(kept).strip():
            comments.append(text)
    if came_from and came_from["name"]:
        song["title"] = song["title"].removesuffix(f" ({came_from['name']})")

    if others := list(dict.fromkeys(_tidy(t.text) for t in titles[1:])):
        song["other_titles"] = others
    roles = ("words", "music", "translation", "arrangement")
    if authors := [{"name": _tidy(a.text), "role": a.get("type") if a.get("type") in roles else "unknown"}
                   for a in _texts(properties, "authors", "author") if _tidy(a.text) != NOBODY]:
        song["authors"] = authors
    if one.get("copyright"):
        song["copyright"] = one["copyright"]
    if one.get("ccliNo"):
        if one["ccliNo"].isdecimal():
            song["ccli"] = one["ccliNo"]
        else:
            said.add(f"a CCLI number that is not a number ({one['ccliNo']})")
    books = [e for g in properties if _tag(g) == "songbooks" for e in g if _tag(e) == "songbook" and _tidy(e.get("name") or "")]
    if numbered := [{"book": _tidy(b.get("name")), "number": _tidy(b.get("entry"))} for b in books if _tidy(b.get("entry") or "")]:
        song["hymnals"] = numbered
    said.update(f"that it is in {_tidy(b.get('name'))}, which gives no number" for b in books if not _tidy(b.get("entry") or ""))
    if themes := list(dict.fromkeys(_tidy(t.text) for t in _texts(properties, "themes", "theme"))):
        song["themes"] = themes
    language = titles[0].get("lang") or titles[0].get("{http://www.w3.org/XML/1998/namespace}lang")
    if language and language != "und":
        song["language"] = language
    for tag, name in (("released", "when it was released"), ("publisher", "its publisher"), ("version", "its version"),
                      ("keywords", "its keywords"), ("transposition", "its transposition"), ("variant", "its variant")):
        if one.get(tag) and not (tag == "variant" and came_from):
            said.add(f"{name} ({one[tag]})")

    # Its parts.
    lyrics = next((e for e in root if _tag(e) == "lyrics"), None)
    verses = [v for v in (lyrics if lyrics is not None else ()) if _tag(v) == "verse"]
    tongues = list(dict.fromkeys(v.get("lang") for v in verses))
    if len(tongues) > 1:
        said.add(f"its words in another language ({', '.join(filter(None, tongues[1:]))})")
        verses = [v for v in verses if v.get("lang") == tongues[0]]
    if any(v.get("translit") for v in verses):
        said.add("its words in other letters")
        verses = [v for v in verses if not v.get("translit")]
    parts: list[dict] = []
    for verse in verses:
        name = re.sub(r"[^a-z0-9]+", "-", (verse.get("name") or "o").lower()).strip("-") or "o"
        lines, breaks, chords = _part_lines(verse, said)
        if not lines:
            continue
        ids, wanted = {p["id"] for p in parts}, name
        while name in ids:  # two of one name, which the format does not allow and files have
            name = f"{wanted}-{len([i for i in ids if i.startswith(wanted)]) + 1}"
        known = _NAME.match(wanted)
        part: dict = {"id": name}
        if known and known["letter"] in KINDS:
            part["kind"] = KINDS[known["letter"]]
            if known["number"]:
                part["number"] = int(known["number"])
            if known["letter"] == "i":
                part["label"] = "Intro"
        else:
            part |= {"kind": "other", "label": _tidy(verse.get("name") or "Other")}
        part["lines"] = lines
        if breaks:
            part["breaks"] = breaks
        if chords:
            part["chords"] = chords
        parts.append(part)
    alone = lambda p: len([q for q in parts if q["kind"] == p["kind"] and q.get("label") == p.get("label")]) == 1
    for part in parts:
        if part.get("number") == 1 and part["kind"] != "verse" and alone(part):
            del part["number"]  # every part has a number there; "Chorus 1" with no second is "Chorus"
        if part.get("number") == 0:
            del part["number"]
    if parts:
        song["parts"] = parts

    # How it is sung.
    way: dict = {}
    names = (one.get("verseOrder") or "").lower().split()
    if names:
        order, missing = _order(names, [p["id"] for p in parts])
        if missing:
            said.add(f"the order it is sung in ({' '.join(names)}), which names a part that is not there ({', '.join(dict.fromkeys(missing))})")
        elif order:
            way["order"] = order
    if one.get("key"):
        way["key"] = one["key"]
    if tempo := one.get("tempo"):
        if re.fullmatch(r"\d+(\.\d+)?", tempo) and float(tempo) > 0:
            way["tempo"] = float(tempo) if "." in tempo else int(tempo)
        elif tempo.casefold() in ("slow", "medium", "fast"):
            way["tempo"] = tempo.casefold()
        else:
            said.add(f"its tempo ({tempo})")
    if one.get("timeSignature"):
        way["meter"] = one["timeSignature"]
    if way:
        named = {"id": came_from["arrangement"], **({"name": came_from["name"]} if came_from["name"] else {})} if came_from and came_from["arrangement"] else {"id": "main"}
        song["arrangements"] = [{**named, **way}]
    if comments:
        song["notes"] = "\n".join(comments)
    return {"song": song, "id": came_from["id"] if came_from else None,
            "arrangement": came_from["arrangement"] if came_from else None, "said": sorted(said)}


# Writing ------------------------------------------------------------------------------


def arrangement_of(song: dict, wanted: str | None = None) -> dict:
    """One of a song's arrangements: the one named, or its first. {} when it has none."""
    ways = song.get("arrangements") or []
    if wanted is None:
        return ways[0] if ways else {}
    for way in ways:
        if way["id"] == wanted:
            return way
    known = ", ".join(w["id"] for w in ways) or "none"
    raise ValueError(f"{song['title']} has no arrangement {wanted!r}. It has: {known}")


def names_for(parts: list[dict]) -> dict[str, str]:
    """What each part is called in the file, by its id: "v1", "c1". OpenLP follows a letter
    and a number in an order and nothing more, so each part has a pair of its own."""
    letter = lambda p: "i" if p.get("kind") == "other" and p.get("label", "").casefold() == INTRO else LETTERS[p.get("kind", "other")]
    names: dict[str, str] = {}
    for exactly in (True, False):  # those with a number of their own first, so they keep it
        for part in parts:
            first = f"{letter(part)}{part.get('number', 1)}"
            if part["id"] in names or exactly and ("number" not in part or first in names.values()):
                continue
            number = part.get("number", 1)
            while f"{letter(part)}{number}" in names.values():
                number += 1
            names[part["id"]] = f"{letter(part)}{number}"
    return names


def _fits(part: dict) -> bool:
    """Whether a part's chords are still over the words it has."""
    chords = part.get("chords")
    return bool(chords) and [plain(c) for c in chords] == [_tidy(line) for line in part["lines"]]


def left_out(song: dict, arrangement: str | None = None, by_openlp: bool = True) -> list[str]:
    """What this song has that its file does not hold, by the names in NOT_IN_A_FILE, and,
    with `by_openlp`, what OpenLP then lets go, by those in NOT_KEPT_BY_OPENLP."""
    way, parts = arrangement_of(song, arrangement), song.get("parts") or []
    names = names_for(parts)
    letters = [name[0] for name in names.values()]

    def number(part: dict) -> int | None:
        """The number `read` gives the part."""
        letter, n = names[part["id"]][0], int(names[part["id"]][1:])
        return None if n == 1 and letter != "v" and letters.count(letter) == 1 else n

    out = [field for field in ("performers", "tune", "scripture", "links", "files") if song.get(field)]
    checks = {
        "arrangements": len(song.get("arrangements") or []) > 1,
        "meter": bool(way.get("meter")),
        "arrangement notes": bool(way.get("notes")),
        "arranger": any(a.get("role") == "arrangement" for a in song.get("authors") or []),
        "label": any(p.get("label") and not (p.get("kind") == "other" and p["label"] == "Intro") for p in parts),
        "tag": any(p.get("kind") == "tag" for p in parts),
        "number": any(p.get("number") != number(p) for p in parts),
        "chords": any(p.get("chords") and not _fits(p) for p in parts),
    }
    out += [name for name, true in checks.items() if true]
    if by_openlp:
        out += [name for name in ("key", "tempo") if way.get(name)]
        out += ["language"] if song.get("language") else []
        out += ["other_titles"] if len(song.get("other_titles") or []) > 1 else []
    return out


def write(song: dict, arrangement: str | None = None, *, when: str, program: str) -> str:
    """The song as an OpenLyrics file, in the arrangement named, or its first. `when` is the
    time it was last changed ("2026-12-24T10:00:00+00:00") and `program` who wrote the file.
    A song that has an id carries it in a comment, which OpenLP keeps: when the file comes
    back from there, `read` says which song it is."""
    way, parts = arrangement_of(song, arrangement), song.get("parts") or []
    first = way == arrangement_of(song)
    clean = lambda text: _UNWRITABLE.sub("", str(text))
    text = lambda value: escape(clean(value))
    attribute = lambda value: quoteattr(clean(value))
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<song xmlns="{SPACE}" version="{VERSION}" createdIn={attribute(program)} modifiedIn={attribute(program)} modifiedDate={attribute(when)}>',
           "  <properties>"]

    def group(name: str, rows: list[str]) -> None:
        if rows:
            out.extend([f"    <{name}>", *(f"      {row}" for row in rows), f"    </{name}>"])

    # A second way of singing it is told from the first by its title: OpenLP shows no more.
    called = way.get("name") or way.get("id")
    title = song["title"] + ("" if first else f" ({called})")
    language = f" lang={attribute(song['language'])}" if song.get("language") else ""
    group("titles", [f"<title{language}>{text(title)}</title>", *(f"<title>{text(t)}</title>" for t in song.get("other_titles") or [])])
    notes = [song["notes"]] if song.get("notes") else []
    if song.get("id"):
        named = way.get("name") if first else called
        notes.append(_MARK + song["id"] + (f", arrangement {way['id']}" + (f" ({_tidy(named)})" if named else "") if way else ""))
    group("comments", [f"<comment>{text(note)}</comment>" for note in notes])
    if song.get("copyright"):
        out.append(f"    <copyright>{text(song['copyright'])}</copyright>")
    names = names_for(parts)
    if way.get("order"):
        out.append(f"    <verseOrder>{' '.join(names[part] for part in way['order'])}</verseOrder>")
    if song.get("ccli"):
        out.append(f"    <ccliNo>{text(song['ccli'])}</ccliNo>")
    authors = []
    for author in song.get("authors") or []:
        role = author.get("role")
        kind = f' type="{role}"' if role in ("words", "music") else ""
        if role == "translation":  # the format wants the language it was put into; "und" is "not known"
            kind = f' type="translation" lang={attribute(song.get("language") or "und")}'
        authors.append(f"<author{kind}>{text(author['name'])}</author>")
    group("authors", authors)
    group("songbooks", [f"<songbook name={attribute(h['book'])} entry={attribute(h['number'])}/>" for h in song.get("hymnals") or []])
    group("themes", [f"<theme>{text(theme)}</theme>" for theme in song.get("themes") or []])
    if way.get("key"):
        out.append(f"    <key>{text(way['key'])}</key>")
    if way.get("tempo"):
        beats = isinstance(way["tempo"], int) and 30 <= way["tempo"] <= 250
        out.append(f'    <tempo type="{"bpm" if beats else "text"}">{text(way["tempo"])}</tempo>')
    out += ["  </properties>", "  <lyrics>"]

    def sung(line: str) -> str:
        """A line with its chords: every other piece is the name of one."""
        pieces = re.split(r"\[([^\]\n]*)\]", line)
        return "".join((f"<chord name={attribute(p)}/>" if p.strip() else "") if n % 2 else text(p) for n, p in enumerate(pieces))

    for part in parts:
        out.append(f'    <verse name="{names[part["id"]]}">')
        lines = part["chords"] if _fits(part) else part["lines"]
        cuts = [0, *(b for b in part.get("breaks") or [] if 0 < b < len(lines)), len(lines)]
        for n, (a, b) in enumerate(zip(cuts, cuts[1:])):
            last = n == len(cuts) - 2
            inside = "<br/>".join(sung(line) if _fits(part) else text(line) for line in lines[a:b])
            out.append(f"      <lines{'' if last else ' break=\"optional\"'}>{inside}</lines>")
        out.append("    </verse>")
    if not parts:  # the format wants one; `read` passes it over
        out += ['    <verse name="v1">', "      <lines></lines>", "    </verse>"]
    return "\n".join([*out, "  </lyrics>", "</song>", ""])
