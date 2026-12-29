"""The church's songs: reading the words as churches type them, telling whether two are the
same song, joining two that are, and how one is sung.

A song (contracts/types/song.json) holds its words once, in `parts`, and each way of singing
it in `arrangements`, which name the parts by their ids. Nothing here guesses: what the words
do not settle is said, and what has no place in a song is put in its notes.
"""

from __future__ import annotations

import html
import re
import unicodedata
from itertools import combinations

from .text import slugify

# Reading the words as they are typed -----------------------------------------------------

_KINDS = {
    "verse": "verse", "v": "verse", "vs": "verse", "vrs": "verse", "stanza": "verse", "chorus": "chorus", "c": "chorus", "ch": "chorus",
    "cho": "chorus", "refrain": "chorus", "prechorus": "pre-chorus", "pre": "pre-chorus", "pc": "pre-chorus", "prec": "pre-chorus", "p": "pre-chorus",
    "bridge": "bridge", "b": "bridge", "br": "bridge", "tag": "tag", "t": "tag", "ending": "ending", "end": "ending", "e": "ending",
    "outro": "ending", "coda": "ending", "intro": "other", "i": "other", "interlude": "other", "instrumental": "other", "vamp": "other",
    "turnaround": "other", "other": "other", "o": "other",
}
LETTERS = {"verse": "v", "chorus": "c", "pre-chorus": "p", "bridge": "b", "tag": "t", "ending": "e", "other": "o"}
NAMES = {"verse": "Verse", "chorus": "Chorus", "pre-chorus": "Pre-Chorus", "bridge": "Bridge", "tag": "Tag", "ending": "Ending", "other": "Other"}
# Headings that say more than their kind does.
_OWN_NAME = {"intro": "Intro", "i": "Intro", "interlude": "Interlude", "instrumental": "Instrumental", "vamp": "Vamp", "turnaround": "Turnaround",
             "refrain": "Refrain", "outro": "Outro", "coda": "Coda", "stanza": "Stanza"}
_WORD = r"(pre[\s\-]?chorus|pre[\s\-]?c|pre|" + "|".join(sorted((k for k in _KINDS if not k.startswith("pre")), key=len, reverse=True)) + ")"
_TIMES = r"(?:\s*[\(\[]?\s*(?:x\s*\d+|\d+\s*x|repeat(?:\s+\d+x?)?)\s*[\)\]]?)"
_HEADING = re.compile(rf"^\s*[\[\(\{{]?\s*{_WORD}\.?\s*#?\s*(\d*)\s*([a-d]?)\s*(?P<a>{_TIMES})?\s*[\]\)\}}]?\s*:?\s*(?P<b>{_TIMES})?\s*$", re.I)
_TOKEN = re.compile(rf"^{_WORD}\.?\s*(\d*)\s*([a-d]?)(?P<times>{_TIMES})?$", re.I)
_CHORD_NAME = r"[A-G][#b\u266d\u266f]?(?:m|maj|min|sus|dim|aug|add|[0-9]|[#b+()\-])*(?:/[A-G][#b\u266d\u266f]?)?"
_CHORD = re.compile(rf"\[\s*({_CHORD_NAME})\s*\]")


def _clean(text: str) -> str:
    text = html.unescape(text or "")
    text = re.sub(r"(?i)<br\s*/?>|</(p|div)>", "\n", text)
    text = re.sub(r"<[a-zA-Z/][^<>\n]{0,200}>", "", text)
    return text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ").replace("\u200b", "")


def _tidy(text: str) -> str:
    return " ".join(text.split())


def _times(mark: str | None) -> int:
    if not mark:
        return 1
    n = re.search(r"\d+", mark)
    return max(int(n.group()), 1) if n else 2


def _head(word: str, number: str, half: str, times: int, written: str) -> dict:
    word = re.sub(r"[\s\-]", "", word.lower())
    return {"kind": _KINDS[word], "own": _OWN_NAME.get(word, ""), "number": int(number) if number and int(number) else None,
            "half": half.lower(), "times": times, "written": written.strip()}


def _heading(line: str) -> dict | None:
    """A line that is a heading: "Verse 1", "(CHORUS)", "V2:", "Bridge x2"."""
    if numbered := re.match(r"^\s*(\d{1,2})[.)]\s*$", line):
        return _head("verse", numbered[1], "", 1, line)
    m = _HEADING.match(line)
    if not m:
        return None
    # A letter alone is a heading only with a number or in brackets: "O" and "I" can be sung.
    if len(m[1]) == 1 and not m[2] and (m[1].lower() in "ioe" or m[1] != m[1].upper()) and not re.match(r"^\s*[\[({]", line):
        return None
    return _head(m[1], m[2], m[3], _times(m["a"] or m["b"]), line)


def _named_order(line: str) -> tuple[list[dict], list[str]] | None:
    """The parts an order such as "V1, C, V2, C" names, and the words in it that name none.
    None when the line is not an order."""
    if _CHORD.search(line):
        return None
    line = re.sub(r"(?i)^\s*(song order|order|arrangement|arr|roadmap)\s*[:\-]\s*", "", line.strip())
    bits = [b.strip() for b in re.split(r"\s*(?:,|;|/|\||>|\u2192|\u2022|\u00b7|\u2013|\u2014| - |(?<![Pp][Rr][Ee])-(?=\s*[A-Z]))\s*", line) if b.strip()]
    if len(bits) == 1:
        bits = line.split()
    if len(bits) < 2:
        return None
    tokens, unknown = [], []
    for bit in bits:
        m = _TOKEN.match(bit)
        if m:
            tokens.append(_head(m[1], m[2], m[3], _times(m["times"]), bit))
        else:
            unknown.append(bit)
    if unknown and (len(bits) < 4 or len(unknown) > 2):
        return None
    return tokens, unknown


def _only_chords(line: str) -> bool:
    bits = line.replace("|", " ").split()
    return bool(bits) and all(re.fullmatch(_CHORD_NAME, b) for b in bits) and (len(bits) > 1 or len(line) - len(line.lstrip()) > 2)


def _over(chords: str, words: str) -> str:
    """A line of chord names typed over a line of words, as one line in ChordPro."""
    out, at = "", 0
    for m in re.finditer(r"\S+", chords.replace("|", " ")):
        words = words.ljust(m.start())
        out += words[at:m.start()] + f"[{m.group()}]"
        at = m.start()
    return _tidy(out + words[at:])


def _find(parts: list[dict], token: dict) -> dict | None:
    """The one part a name in an order means. None when there is none, or more than one."""
    if token["kind"] == "other":  # an intro is not an interlude
        parts = [p for p in parts if p.get("kind") == "other" and p.get("label", "").startswith(token["own"] or NAMES["other"])]
    alike = [p for p in parts if (token["kind"], token["number"], token["half"]) in p["heads"]]
    if not alike and not token["half"]:
        same = [p for p in parts if any(kind == token["kind"] for kind, _, _ in p["heads"])]
        if token["number"] is None or token["number"] == 1 and all(p["heads"][0][1] is None for p in same):
            alike = same
    if token["own"] and len(alike) > 1:
        alike = [p for p in alike if p.get("label") == token["own"]] or alike
    return alike[0] if len(alike) == 1 else None


def from_typed(text: str, title: str = "") -> dict:
    """Words typed under headings, as planning systems and documents keep them: `parts`;
    `orders`, each a list of part ids, those stated first; `beside`, the lines that are not
    sung (the title, who recorded it, an order that does not fit); and `said`, what the words
    leave unclear."""
    orders: list[tuple[str, list[dict], list[str]]] = []
    beside: list[str] = []
    said: list[str] = []
    blocks: list[dict] = []
    current: dict | None = None
    above = ""  # a line of chords waiting for the words under it
    for line in _clean(text).split("\n"):
        if _only_chords(line):
            above = line.rstrip()
            continue
        if not line.strip():
            if current:
                current["closed"] = bool(current["rows"])
            continue
        if head := _heading(line):
            current = {"head": head, "rows": [], "breaks": [], "closed": False}
            blocks.append(current)
            continue
        if numbered := re.match(r"^\s*(\d{1,2})[.)]\s+(\S.*)$", line):
            current = {"head": _head("verse", numbered[1], "", 1, f"{numbered[1]}."), "rows": [], "breaks": [], "closed": False}
            blocks.append(current)
            line = numbered[2]
        elif found := _named_order(line):
            orders.append((line.strip(), *found))
            continue
        elif not blocks and (title and plain(line) == plain(title) or re.match(
                r"(?i)^\s*(by|words|music|artist|recorded by|ccli|key|tempo|\u00a9|\(c\)|copyright)\b.*[:\w]", line) and len(line) < 80
                and re.match(r"(?i)^\s*(by\s+[A-Z]|[a-z ]+:|\u00a9|\(c\)|copyright|ccli)", line)
                or re.match(rf"^\s*[A-Z][a-z]+\s*[-\u2013]\s*[A-G][#b]?\s*$", line)):
            beside.append(line.strip())
            continue
        if current is None or current["closed"] and current["head"] is None:
            current = {"head": None, "rows": [], "breaks": [], "closed": False}
            blocks.append(current)
        elif current["closed"]:  # a blank line inside a part: a new slide there
            current["breaks"].append(len(current["rows"]))
            current["closed"] = False
        current["rows"].append(_over(above, line) if above else _tidy(line))
        above = ""
    headed = any(b["head"] for b in blocks)
    if headed and blocks[0]["head"] is None and len(blocks[0]["rows"]) <= 2:
        beside += blocks.pop(0)["rows"]  # the title or who recorded it, over the first heading

    parts: list[dict] = []
    written: list[str] = []
    ids: set[str] = set()
    for n, block in enumerate(blocks):
        head, rows = block["head"], block["rows"]
        if not rows:  # a heading alone says to sing it again here
            again = _find(parts, head)
            if again:
                written += [again["id"]] * head["times"]
            else:
                said.append(f"{head['written']!r} has no words under it")
                beside.append(head["written"])
            continue
        bare = [_tidy(_CHORD.sub("", row)) for row in rows]
        same = next((p for p in parts if plain(" ".join(p["lines"])) == plain(" ".join(bare)) and plain(" ".join(bare))), None)
        key = (head["kind"], head["number"], head["half"]) if head else (None, None, "")
        if same and (not head or not parts):
            head = None
        if same:
            if head and key not in same["heads"]:
                same["heads"].append(key)  # an order may call it by either heading
                said.append(f"{head['written']!r} has the words of an earlier part, and is kept once")
            written += [same["id"]] * (head["times"] if head else 1)
            continue
        if head:
            base = f"{LETTERS[head['kind']]}{head['number'] or (1 if head['kind'] == 'verse' else '')}{head['half']}"
            if head["own"] and head["kind"] == "other":
                base = slugify(head["own"]) + str(head["number"] or "")
        else:
            base = f"part{n + 1}"
        name = next(c for c in (base, *(f"{base}-{k}" for k in range(2, 99))) if c not in ids)
        if name != base:
            said.append(f"two parts are headed {head['written']!r}, with different words" if head else "")
        ids.add(name)
        part: dict = {"id": name, "heads": [key]}
        if head:
            part["kind"] = head["kind"]
            if head["number"]:
                part["number"] = head["number"]
            if head["own"] or head["half"]:
                part["label"] = _tidy(f"{head['own'] or NAMES[head['kind']]} {head['number'] or ''}{head['half']}")
        elif headed:
            said.append("some words are under no heading, beside parts that have one")
        part["lines"] = bare
        if block["breaks"]:
            part["breaks"] = block["breaks"]
        if bare != rows:
            part["chords"] = rows
        parts.append(part)
        written += [name] * (head["times"] if head else 1)
    if parts and not headed:
        said.append("no part has a heading, so none has a name")

    out_orders: list[list[str]] = []
    for line, tokens, unknown in orders:
        found = [(_find(parts, t), t) for t in tokens]
        wrong = [*unknown, *(t["written"] for part, t in found if part is None)]
        if wrong or not parts:
            beside.append(line)
            if parts:
                said.append(f"the order {line!r} is kept in the notes: {', '.join(dict.fromkeys(map(repr, wrong)))} does not name one part")
            continue
        order = [part["id"] for part, t in found for _ in range(t["times"])]
        if order not in out_orders:
            out_orders.append(order)
    if not out_orders and len(written) != len(parts):
        out_orders = [written]
    for part in parts:
        del part["heads"]
    return {"parts": parts, "orders": out_orders, "beside": beside, "said": [s for s in dict.fromkeys(said) if s]}


# What a planning system holds ----------------------------------------------------------------


def from_planner(held: dict, at: str) -> tuple[dict, list[str]]:
    """A song as a planning system has it (`lyrics` as they are typed there, and its fields),
    in the library's shape, and what a person should know. What has no place of its own in a
    song is kept in its notes."""
    typed = from_typed(held.get("lyrics") or "", held["title"])
    said, notes = typed["said"], [held["notes"].strip()] if (held.get("notes") or "").strip() else []
    song: dict = {"title": _tidy(held["title"])}
    if held.get("composers"):  # who wrote it, or a band, or "Traditional": such a field says no more
        song["authors"] = [{"name": _tidy(held["composers"]), "role": "unknown"}]
    if held.get("copyright"):
        song["copyright"] = _tidy(held["copyright"])
    if number := str(held.get("ccli") or "").strip():
        if number.isdecimal():
            song["ccli"] = number
        else:
            notes.append(f"CCLI: {number}")
    if typed["parts"]:
        song["parts"] = typed["parts"]
    way: dict = {}
    if typed["orders"]:
        way["order"] = typed["orders"][0]
    if key := str(held.get("key") or "").strip():
        way["key"] = key
    if tempo := str(held.get("tempo") or "").strip():
        if re.fullmatch(r"\d+(\.\d+)?", tempo) and float(tempo) > 0:
            way["tempo"] = float(tempo) if "." in tempo else int(tempo)
        elif tempo.casefold() in ("slow", "medium", "fast"):
            way["tempo"] = tempo.casefold()
        else:
            notes.append(f"Tempo: {tempo}")
    ways = [{"id": "main", **way}] if way else []
    ways += [{"id": f"order-{n}", "name": f"Another order ({n})", "order": order} for n, order in enumerate(typed["orders"][1:], 2)]
    if ways:
        song["arrangements"] = ways
    if held.get("links"):
        song["links"] = [{"url": link} if isinstance(link, str) else link for link in held["links"]]
    if held.get("files"):
        song["files"] = [{"name": f} if isinstance(f, str) else {**f, "at": f.get("at") or at} for f in held["files"]]
    if typed["beside"]:
        notes.append("Beside the words:\n" + "\n".join(typed["beside"]))
    if held.get("tags"):
        notes.append("Tags: " + ", ".join(held["tags"]))
    if notes:
        song["notes"] = "\n\n".join(notes)
    return song, said


# Whether two are the same song --------------------------------------------------------------------


def plain(text: str) -> str:
    """Words alone, for comparing: no capitals, punctuation or line breaks."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).casefold().replace("&", " and ")
    text = re.sub(r"['`\u2018\u2019]", "", text)
    return " ".join("o" if w == "oh" else w for w in re.sub(r"[\W_]+", " ", text).split())


def plain_title(title: str) -> str:
    """A title for comparing: "The Solid Rock (Live)" is "solid rock"."""
    bare = plain(re.sub(r"[\(\[].*?[\)\]]", " ", title))
    return re.sub(r"^(the|a|an) (?=.)", "", bare) or plain(title)


def titles(song: dict) -> set[str]:
    # A second title often holds a note: who recorded it, or an order.
    names = {plain(a["name"]) for a in song.get("authors") or []} | {plain(p) for p in song.get("performers") or []} | {"traditional hymn", "hymn", "traditional"}
    return {plain_title(song["title"]), *(plain_title(t) for t in song.get("other_titles") or [] if plain(t) not in names and not _named_order(t))}


def _runs(song: dict, n: int = 4) -> set[str]:
    """Every run of four words, within a part: the order of the parts makes no difference."""
    out = set()
    for part in song.get("parts") or []:
        words = plain(" ".join(part["lines"])).split()
        out |= {" ".join(words[i:i + n]) for i in range(max(1, len(words) - n + 1))} if words else set()
    return out


def alike(songs: list[dict], new: list[dict] | None = None) -> list[tuple[dict, dict, str]]:
    """The pairs that may be one song, each with why, the likeliest first. A pair a person
    has said are two songs (`apart`) is not among them. With `new`, only pairs that have one
    of those in them. A person says; nothing is joined by this."""
    held = {s["id"]: (s, titles(s), _runs(s)) for s in songs}
    fresh = None if new is None else {s["id"] for s in new}
    marks: dict[tuple, list[str]] = {}  # what a song can be met by, and the songs that have it
    for name, (song, called, runs) in held.items():
        for mark in (*(("title", t) for t in called), *(("run", r) for r in runs), *([("ccli", song["ccli"])] if song.get("ccli") else []),
                     *(("book", plain(h["book"]), h["number"]) for h in song.get("hymnals") or [])):
            marks.setdefault(mark, []).append(name)
    met: dict[tuple[str, str], dict[str, int]] = {}
    for mark, names in marks.items():
        for pair in combinations(names, 2):
            if fresh is None or pair[0] in fresh or pair[1] in fresh:
                counts = met.setdefault(pair, {})
                counts[mark[0]] = counts.get(mark[0], 0) + 1
    found = []
    for (name_a, name_b), counts in met.items():
        (a, _, runs_a), (b, _, runs_b) = held[name_a], held[name_b]
        if name_b in (a.get("apart") or []) or name_a in (b.get("apart") or []):
            continue
        both, title, number = counts.get("run", 0), "title" in counts, "ccli" in counts
        inside = both / min(len(runs_a), len(runs_b)) if runs_a and runs_b else 0
        shared = both / len(runs_a | runs_b) if both else 0
        if inside >= 0.6 and shared >= 0.5:
            why = "the same title and the same words" if title and shared > 0.97 else "the same title and nearly the same words" if title else "nearly the same words, under two titles"
        elif inside >= 0.6:
            why = "the words of one are in the other: a shorter copy, a medley, or a new song made from an old one"
        elif title:
            why = "the same title, and " + ("no words in one of them" if not runs_a or not runs_b else "different words")
        elif number:
            why = f"the same CCLI number, {a['ccli']}"
        elif "book" in counts:
            why = "the same number in the same hymnal"
        else:
            continue
        found.append((shared + title + number, a, b, why))
    found.sort(key=lambda f: -f[0])
    return [(a, b, why) for _, a, b, why in found]


def differences(a: dict, b: dict) -> list[str]:
    """Where two copies of a song differ, in short lines a person can decide by. No words of
    the song are in them."""
    out = []
    if a["title"] != b["title"]:
        out.append(f"title: {a['title']!r}, and {b['title']!r}")
    texts = lambda s: {plain(" ".join(p["lines"])): p for p in s.get("parts") or []}
    ta, tb = texts(a), texts(b)
    if ta and tb:
        only_a, only_b = [part_name(p) or p["id"] for t, p in ta.items() if t not in tb], [part_name(p) or p["id"] for t, p in tb.items() if t not in ta]
        if only_a or only_b:
            out.append(f"words: {', '.join(only_a) or 'none'} of {a['id']} and {', '.join(only_b) or 'none'} of {b['id']} are not the same in the other")
        elif {tuple(p["lines"]) for p in ta.values()} != {tuple(p["lines"]) for p in tb.values()}:
            out.append("words: the same, but for capitals, punctuation or how the lines are parted")
    elif ta or tb:
        out.append(f"words: only {a['id'] if ta else b['id']} has any")
    by_text = {p["id"]: t for t, p in (*ta.items(), *tb.items())} if not (set(p["id"] for p in ta.values()) & set(p["id"] for p in tb.values())) else None
    order = lambda s, t: [next((text for text, p in t.items() if p["id"] == i), i) for i in ((s.get("arrangements") or [{}])[0].get("order") or [p["id"] for p in s.get("parts") or []])]
    if ta and tb and order(a, ta) != order(b, tb):
        out.append("the order they are sung in")
    for piece, name in (("ccli", "CCLI number"), ("copyright", "copyright")):
        if a.get(piece) != b.get(piece):
            out.append(f"{name}: {a.get(piece) or 'none'}, and {b.get(piece) or 'none'}")
    key = lambda s: ", ".join(dict.fromkeys(w["key"] for w in s.get("arrangements") or [] if w.get("key"))) or "none"
    if key(a) != key(b):
        out.append(f"key: {key(a)}, and {key(b)}")
    return out


# How it is sung -----------------------------------------------------------------------------------


def part_name(part: dict) -> str:
    """A part's heading, as it is printed: "Verse 1", "Chorus", or the church's own."""
    if part.get("label"):
        return part["label"]
    return _tidy(f"{NAMES[part['kind']]} {part.get('number', '')}") if part.get("kind") else ""


def arrangement(song: dict, wanted: str | None = None) -> dict:
    """The arrangement named, or the song's first; {} when it has none."""
    from .openlyrics import arrangement_of

    return arrangement_of(song, wanted)


def sung(song: dict, order: list[str] | None = None) -> list[tuple[dict, bool]]:
    """Its parts in the order they are sung, each with whether it has come before."""
    parts = {p["id"]: p for p in song.get("parts") or []}
    names = [i for i in order or list(parts) if i in parts]
    return [(parts[name], name in names[:n]) for n, name in enumerate(names)]


def credits(song: dict) -> list[str]:
    """The lines that say whose a song is."""
    roles = {"words": "Words", "music": "Music", "translation": "Translated by", "arrangement": "Arranged by"}
    by: dict[str, list[str]] = {}
    for author in song.get("authors") or []:
        by.setdefault(author["name"], []).append(author.get("role", "unknown"))
    said = []
    for name, had in by.items():
        had = [r for r in roles if r in had]
        what = "Words and music" if had[:2] == ["words", "music"] else roles[had[0]] if had else ""
        said.append(f"{what}{'' if what.endswith(' by') else ':'} {name}" if what else name)
    return [text for text in ("; ".join(said), song.get("copyright"), song.get("ccli") and f"CCLI Song No. {song['ccli']}") if text]


def problems(song: dict) -> list[str]:
    """What is wrong with a song whose pieces each fit their shape."""
    out = []
    ids = [p["id"] for p in song.get("parts") or []]
    ways = [w["id"] for w in song.get("arrangements") or []]
    if twice := sorted({i for i in ids if ids.count(i) > 1}):
        out.append(f"parts: two have the id {', '.join(twice)}. Give each its own.")
    if twice := sorted({i for i in ways if ways.count(i) > 1}):
        out.append(f"arrangements: two have the id {', '.join(twice)}. Give each its own.")
    for way in song.get("arrangements") or []:
        if missing := [i for i in dict.fromkeys(way.get("order") or []) if i not in ids]:
            out.append(f"arrangements: {way['id']!r} names the part {', '.join(map(repr, missing))}, and `parts` has none called that. It has: {', '.join(ids) or 'none'}.")
    for part in song.get("parts") or []:
        if part.get("chords") and len(part["chords"]) != len(part["lines"]):
            out.append(f"parts: {part['id']!r} has {len(part['lines'])} lines and {len(part['chords'])} lines with chords. They should be the same lines.")
    return out
