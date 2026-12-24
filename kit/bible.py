"""Scripture reference parsing.

Two modes:

* strict=False (transcripts): full, capitalised book names only, and a chapter
  number is required. Tuned to avoid false positives in ordinary speech.
* strict=True (episode descriptions): also accepts abbreviations ("Rev 19:1-5"),
  bare books ("2 John") and dash-separated forms ("Matthew 11-25-20").
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, replace
from functools import lru_cache

from . import KIT

# (name, chapters, testament, extra full-name aliases, abbreviations)
_BOOKS = [
    ("Genesis", 50, "OT", [], ["Gen"]),
    ("Exodus", 40, "OT", [], ["Ex", "Exod"]),
    ("Leviticus", 27, "OT", [], ["Lev"]),
    ("Numbers", 36, "OT", [], ["Num"]),
    ("Deuteronomy", 34, "OT", [], ["Deut"]),
    ("Joshua", 24, "OT", [], ["Josh"]),
    ("Judges", 21, "OT", [], ["Judg"]),
    ("Ruth", 4, "OT", [], []),
    ("1 Samuel", 31, "OT", [], ["Sam"]),
    ("2 Samuel", 24, "OT", [], ["Sam"]),
    ("1 Kings", 22, "OT", [], ["Kgs"]),
    ("2 Kings", 25, "OT", [], ["Kgs"]),
    ("1 Chronicles", 29, "OT", [], ["Chron", "Chr"]),
    ("2 Chronicles", 36, "OT", [], ["Chron", "Chr"]),
    ("Ezra", 10, "OT", [], []),
    ("Nehemiah", 13, "OT", [], ["Neh"]),
    ("Esther", 10, "OT", [], ["Esth"]),
    ("Job", 42, "OT", [], []),
    ("Psalms", 150, "OT", ["Psalm"], ["Ps", "Psa"]),
    ("Proverbs", 31, "OT", [], ["Prov"]),
    ("Ecclesiastes", 12, "OT", [], ["Eccl", "Ecc"]),
    ("Song of Solomon", 8, "OT", ["Song of Songs"], ["Song"]),
    ("Isaiah", 66, "OT", [], ["Isa"]),
    ("Jeremiah", 52, "OT", [], ["Jer"]),
    ("Lamentations", 5, "OT", [], ["Lam"]),
    ("Ezekiel", 48, "OT", [], ["Ezek"]),
    ("Daniel", 12, "OT", [], ["Dan"]),
    ("Hosea", 14, "OT", [], ["Hos"]),
    ("Joel", 3, "OT", [], []),
    ("Amos", 9, "OT", [], []),
    ("Obadiah", 1, "OT", [], ["Obad"]),
    ("Jonah", 4, "OT", [], []),
    ("Micah", 7, "OT", [], ["Mic"]),
    ("Nahum", 3, "OT", [], ["Nah"]),
    ("Habakkuk", 3, "OT", [], ["Hab"]),
    ("Zephaniah", 3, "OT", [], ["Zeph"]),
    ("Haggai", 2, "OT", [], ["Hag"]),
    ("Zechariah", 14, "OT", [], ["Zech"]),
    ("Malachi", 4, "OT", [], ["Mal"]),
    ("Matthew", 28, "NT", [], ["Matt", "Mt"]),
    ("Mark", 16, "NT", [], ["Mk"]),
    ("Luke", 24, "NT", [], ["Lk"]),
    ("John", 21, "NT", [], ["Jn"]),
    ("Acts", 28, "NT", [], []),
    ("Romans", 16, "NT", [], ["Rom"]),
    ("1 Corinthians", 16, "NT", [], ["Cor"]),
    ("2 Corinthians", 13, "NT", [], ["Cor"]),
    ("Galatians", 6, "NT", [], ["Gal"]),
    ("Ephesians", 6, "NT", [], ["Eph"]),
    ("Philippians", 4, "NT", [], ["Phil"]),
    ("Colossians", 4, "NT", [], ["Col"]),
    ("1 Thessalonians", 5, "NT", [], ["Thess"]),
    ("2 Thessalonians", 3, "NT", [], ["Thess"]),
    ("1 Timothy", 6, "NT", [], ["Tim"]),
    ("2 Timothy", 4, "NT", [], ["Tim"]),
    ("Titus", 3, "NT", [], []),
    ("Philemon", 1, "NT", [], ["Phlm"]),
    ("Hebrews", 13, "NT", [], ["Heb"]),
    ("James", 5, "NT", [], ["Jas"]),
    ("1 Peter", 5, "NT", [], ["Pet"]),
    ("2 Peter", 3, "NT", [], ["Pet"]),
    ("1 John", 5, "NT", [], ["Jn"]),
    ("2 John", 1, "NT", [], ["Jn"]),
    ("3 John", 1, "NT", [], ["Jn"]),
    ("Jude", 1, "NT", [], []),
    ("Revelation", 22, "NT", ["Revelations"], ["Rev"]),
]

BOOK_NAMES = [b[0] for b in _BOOKS]
CHAPTERS = {b[0]: b[1] for b in _BOOKS}
TESTAMENT = {b[0]: b[2] for b in _BOOKS}
BOOK_ORDER = {name: i for i, name in enumerate(BOOK_NAMES)}
MAX_VERSE = 176  # Psalm 119

_PREFIXES = {
    "1": ["1", "1st", "First", "first", "I"],
    "2": ["2", "2nd", "Second", "second", "II"],
    "3": ["3", "3rd", "Third", "third", "III"],
}


def _aliases(strict: bool) -> dict[str, str]:
    out: dict[str, str] = {}
    for name, _, _, extra, abbrevs in _BOOKS:
        names = [name, *extra]
        if strict:
            names += abbrevs
        if name[0].isdigit():
            num, base = name.split(" ", 1)
            bases = [base] + (abbrevs if strict else [])
            for prefix in _PREFIXES[num]:
                for b in bases:
                    out[f"{prefix} {b}"] = name
        else:
            for n in names:
                out[n] = name
    return out


def _book_regex(aliases: dict[str, str]) -> re.Pattern:
    alts = sorted(aliases, key=len, reverse=True)
    body = "|".join(re.escape(a).replace(r"\ ", r"\s+") for a in alts)
    return re.compile(rf"(?<![A-Za-z0-9])(?:{body})(?![A-Za-z])\.?")


_ALIASES = {False: _aliases(False), True: _aliases(True)}
_BOOK_RE = {k: _book_regex(v) for k, v in _ALIASES.items()}
_ALIAS_LOOKUP = {
    k: {re.sub(r"\s+", " ", a): name for a, name in v.items()} for k, v in _ALIASES.items()
}

_UNITS = "one two three four five six seven eight nine".split()
_TEENS = (
    "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
)
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
_U, _TE, _T = "|".join(_UNITS), "|".join(_TEENS), "|".join(_TENS)
_SMALL = rf"(?:(?:{_T})(?:[-\s](?:{_U}))?|{_TE}|{_U})"
_WORDNUM = rf"(?:(?:(?:one|a)\s+)?hundred(?:\s+and)?(?:\s+{_SMALL})?|{_SMALL})"
_NUM = rf"(?:\d{{1,3}}(?!\d)|{_WORDNUM}\b)"
_NUMBERED_BASES = "Samuel|Kings|Chronicles|Corinthians|Thessalonians|Timothy|Peter|John"
_NOT_A_COUNT = (
    r"(?!\s*(?:%|percent|years?|times|days?|weeks?|months?|hours?|minutes?|people|"
    r"o'clock|dollars|hundred|thousand|million)\b)"
)

_TAIL = re.compile(
    rf"""
    (?:
        ,?\s+(?:chapters?|ch\.)\s+(?P<cw>{_NUM})
      |
        \s*(?P<cd>\d{{1,5}})(?!\d){_NOT_A_COUNT}
    )
    (?:
        (?:
            \s*:\s*
          |
            \.(?=\d)  # speech-to-text often writes "John 3.16"
          |
            ,?\s+(?:and\s+)?(?:(?:starting|beginning)\s+(?:in|at|with)\s+)?(?:verses?|vv?\.)\s+
        )
        (?P<v>{_NUM})
        (?:
            \s*(?:[-–—]|through|thru|to|and)\s*
            (?:(?P<c2>\d{{1,3}})\s*:\s*)?
            (?P<v2>{_NUM})(?![\d:])
            (?!\s+(?:{_NUMBERED_BASES})\b)
        )?
      |
        ,\s*(?P<cv>\d{{1,3}})\s*(?:[-–—]|through|thru|to)\s*(?P<cv2>\d{{1,3}})(?![\d:])
      |
        \s*[-–—]\s*(?P<cend>\d{{1,3}})(?![\d:]|\s*[-–—])
    )?
    """,
    re.X | re.I,
)

# "Matthew 11-25-20" meaning 11:25-20 (seen in a few episode descriptions).
_DASHED = re.compile(r"\s*(?P<c>\d{1,3})\s*-\s*(?P<v>\d{1,3})\s*-\s*(?P<v2>\d{1,3})(?![\d:-])")


def _to_int(token: str | None) -> int | None:
    if token is None:
        return None
    token = token.lower().strip()
    if token.isdigit():
        return int(token)
    total = 0
    for word in re.split(r"[-\s]+", token):
        if word in ("and", "a"):
            continue
        if word == "hundred":
            total = max(total, 1) * 100
        elif word in _UNITS:
            total += _UNITS.index(word) + 1
        elif word in _TEENS:
            total += _TEENS.index(word) + 10
        elif word in _TENS:
            total += (_TENS.index(word) + 2) * 10
    return total or None


@dataclass(frozen=True)
class Ref:
    book: str
    chapter: int | None = None
    verse: int | None = None
    end_chapter: int | None = None  # set for chapter ranges and cross-chapter passages
    end_verse: int | None = None
    start: int = 0  # character span in the source text
    end: int = 0
    half: str = ""  # "b" of "2:4b": which part of its first verse, and of its last, was named
    end_half: str = ""
    optional: bool = False  # written in brackets: "John 1:(1-9) 10-18"

    @property
    def label(self) -> str:
        name = "Psalm" if self.book == "Psalms" and self.chapter and not self.end_chapter else self.book
        if self.chapter is None:
            return name
        out = f"{name} {self.chapter}"
        if self.verse is None:
            return out + (f"-{self.end_chapter}" if self.end_chapter else "")
        out += f":{self.verse}{self.half}"
        if self.end_chapter:
            out += f"-{self.end_chapter}:{self.end_verse}{self.end_half}"
        elif self.end_verse:
            out += f"-{self.end_verse}{self.end_half}"
        return out

    @property
    def verses(self) -> str:
        """Verse part only, e.g. '15-21' (empty when the whole chapter)."""
        return self.label.split(":", 1)[1] if self.verse is not None else ""

    @property
    def chapters(self) -> list[int]:
        if self.chapter is None:
            return []
        return list(range(self.chapter, (self.end_chapter or self.chapter) + 1))

    @property
    def sort_key(self) -> tuple:
        return (BOOK_ORDER[self.book], self.chapter or 0, self.verse or 0)


def _split_run_together(book: str, digits: str) -> tuple[int, int] | None:
    """'John 316' -> (3, 16) when exactly one chapter/verse split is plausible."""
    options = []
    if len(digits) < 3:  # "Acts 29" is a church network, not Acts 2:9
        return None
    for i in range(1, len(digits)):
        c, v = digits[:i], digits[i:]
        if v[0] == "0":
            continue
        if 1 <= int(c) <= CHAPTERS[book] and 1 <= int(v) <= MAX_VERSE:
            options.append((int(c), int(v)))
    return options[0] if len(options) == 1 else None


def _build(book: str, m: re.Match, start: int) -> Ref | None:
    g = m.groupdict()
    chapter = _to_int(g.get("cw") or g.get("cd") or g.get("c"))
    verse, verse2 = _to_int(g.get("v") or g.get("cv")), _to_int(g.get("v2") or g.get("cv2"))
    chapter2, chapter_end = _to_int(g.get("c2")), _to_int(g.get("cend"))
    if chapter is None:
        return None
    limit = CHAPTERS[book]

    if verse is None and limit == 1 and (chapter > 1 or chapter_end):
        # Single-chapter books: "Jude 17-25" is verses, not chapters.
        verse, verse2, chapter, chapter_end = chapter, chapter_end, 1, None
    if chapter > limit:
        split = _split_run_together(book, g.get("cd") or "") if verse is None else None
        if not split:
            return None
        chapter, verse = split
        chapter_end = None
    if verse is not None and not 1 <= verse <= MAX_VERSE:
        return None

    end_chapter = end_verse = None
    if verse is None:
        if chapter_end and chapter < chapter_end <= limit:
            end_chapter = chapter_end
    elif verse2 is not None and verse2 <= MAX_VERSE:
        if chapter2 and chapter < chapter2 <= limit:
            end_chapter, end_verse = chapter2, verse2
        elif not chapter2 and verse2 > verse:
            end_verse = verse2
    return Ref(book, chapter, verse, end_chapter, end_verse, start, m.end())


def find_refs(text: str, strict: bool = False) -> list[Ref]:
    refs: list[Ref] = []
    pos = 0
    book_re, lookup = _BOOK_RE[strict], _ALIAS_LOOKUP[strict]
    while True:
        bm = book_re.search(text, pos)
        if not bm:
            break
        alias = re.sub(r"\s+", " ", bm.group().rstrip("."))
        book = lookup[alias]
        ref = None
        if strict and (dm := _DASHED.match(text, bm.end())):
            ref = _build(book, dm, bm.start())
        if ref is None and (tm := _TAIL.match(text, bm.end())):
            ref = _build(book, tm, bm.start())
        # A bare book ("2 John") counts only when spelled out and not a person's
        # first name ("Mark Smith", "Philip Jones").
        if (
            ref is None
            and strict
            and alias in _ALIAS_LOOKUP[False]
            and not re.match(r"\s+[A-Z][a-z]", text[bm.end() :])
        ):
            ref = Ref(book, start=bm.start(), end=bm.end())
        if strict and ref and (longer := _list_of_verses(book, text, bm, ref)):
            refs += longer
            pos = longer[0].end
        elif ref:
            refs.append(ref)
            pos = ref.end
        else:
            pos = bm.end()
    return refs


_LISTED = re.compile(r"[\s.]*\d+(?:[\s\d:.,;&()\[\]\u2010-\u2015-]|\band\b|(?<=\d)[a-d](?![A-Za-z]))*", re.I)


def _list_of_verses(book: str, text: str, begins: re.Match, ref: Ref) -> list[Ref]:
    """The ranges after a book's name in a title or a description, when there are more than
    the one `ref` holds: "Isaiah 54:7-8, 10". Empty when there are no more. A number with a
    word straight after it ("Romans 8:1, 3 Reasons") is not a verse."""
    found = _LISTED.match(text, begins.end())
    stop = found.end() if found else 0
    while stop > ref.end:
        given = text[begins.end():stop]
        if re.search(r"[\d)\]a-d]$", given) and not re.match(r"[\w/%]|\s+(?!and\b|or\b)[A-Za-z]", text[stop:]):
            try:
                refs = read_passage(f"{book} {given.strip()}").refs
            except ValueError:
                refs = ()
            if len(refs) > 1 and all(r.verse is not None for r in refs):
                return [replace(r, start=begins.start() if not n else stop, end=stop) for n, r in enumerate(refs)]
        stop -= 1
    return []


def book_aliases() -> dict[str, str]:
    """Every accepted spelling of a book name (full names and abbreviations) -> book."""
    return dict(_ALIAS_LOOKUP[True])


def slug(book: str) -> str:
    return book.lower().replace(" ", "-")


def narrows(exact: str, given: str) -> bool:
    """True when `exact` is a more exact form of the passage a sermon was given: the given
    passage names only a book or whole chapters ("Ephesians 6"), and the other gives
    verses inside them ("Ephesians 6:10-20")."""
    wide, close = find_refs(given, strict=True), find_refs(exact, strict=True)
    if not wide or not close or any(g.verse is not None for g in wide):
        return False

    def inside(ref: Ref) -> bool:
        if ref.verse is None:
            return False
        last = ref.end_chapter or ref.chapter
        return any(
            g.book == ref.book and (g.chapter is None or g.chapter <= ref.chapter and last <= (g.end_chapter or g.chapter))
            for g in wide
        )

    return all(inside(r) for r in close)


# A passage, read whole -------------------------------------------------------------------

# Short names seen on printed sheets that are ordinary words, or too short to look for in a
# title. They are read only where the whole text is known to be a passage.
_ON_SHEETS = {
    "Genesis": ["Gn"], "Exodus": ["Exo"], "Leviticus": ["Lv"], "Numbers": ["Nm", "Nu"], "Deuteronomy": ["Dt", "Deu"],
    "Joshua": ["Jos"], "Judges": ["Jgs", "Jdg"], "Ruth": ["Ru", "Rt"], "Ezra": ["Ezr"], "Nehemiah": ["Ne"], "Esther": ["Est"],
    "Job": ["Jb"], "Psalms": ["Pss", "Pslm"], "Proverbs": ["Prv", "Pr"], "Ecclesiastes": ["Eccles", "Qoh"],
    "Song of Solomon": ["The Song of Songs", "The Song of Solomon", "Canticles", "SS", "Sg"], "Isaiah": ["Is"],
    "Lamentations": ["La"], "Ezekiel": ["Ez", "Eze"], "Daniel": ["Dn"], "Joel": ["Jl"], "Amos": ["Am"], "Obadiah": ["Ob"],
    "Jonah": ["Jon"], "Micah": ["Mi"], "Nahum": ["Na"], "Habakkuk": ["Hb"], "Zephaniah": ["Zep"], "Haggai": ["Hg"],
    "Zechariah": ["Zec"], "Malachi": ["Ml"], "Matthew": ["Mat"], "Mark": ["Mar", "Mrk"], "Luke": ["Luk"], "John": ["Joh", "Jhn"],
    "Acts": ["Act", "The Acts", "Acts of the Apostles"], "Romans": ["Rm", "Ro"], "Galatians": ["Ga"], "Philippians": ["Php"],
    "Philemon": ["Phm", "Philem"], "James": ["Jm"], "Jude": ["Jud"], "Revelation": ["Rv", "The Revelation", "Apocalypse"],
    "1 Samuel": ["Sm", "Sa"], "1 Kings": ["Kg", "Ki", "Kin"], "1 Chronicles": ["Ch"], "1 Corinthians": ["Co"],
    "1 Thessalonians": ["Thes", "Th", "Ths"], "1 Timothy": ["Tm", "Ti"], "1 Peter": ["Pt", "Pe"], "1 John": ["Jhn", "Joh"],
}
_WHOLE_ALIASES = {re.sub(r"[\s.]+", "", a).casefold(): book for a, book in _ALIAS_LOOKUP[True].items()}
for _book, _short in _ON_SHEETS.items():
    for _number in _PREFIXES if _book[0].isdigit() else ("",):
        _name = f"{_number} {_book[2:]}" if _number else _book
        if _name in CHAPTERS:
            for _prefix in _PREFIXES.get(_number, [""]):
                for _s in _short:
                    _WHOLE_ALIASES[re.sub(r"\s+", "", _prefix + _s).casefold()] = _name
_NOT_CARRIED = re.compile(
    r"(?:the\s+)?(?:(?:[1-4]|I{1,3}|IV|first|second|third|fourth)\s*)?(?:Sirach|Sir|Ecclesiasticus|Tobit|Tob|Judith|Jdt|Wisdom|Wis|Baruch|Bar|"
    r"Maccabees|Macc?|Esdras|Esd|Susanna|Bel and the Dragon|Prayer of (?:Manasseh|Azariah)|Song of the Three)\b", re.I)
_TRANSLATION = re.compile(r"[\s,]*(?:\(\s*(?P<a>[A-Z]{2,5}\d{0,4})\s*\)|\[\s*(?P<b>[A-Z]{2,5}\d{0,4})\s*\]|(?P<c>ESV|KJV|NKJV|NIV|NASB|NLT|CSB|HCSB|NRSV|NRSVUE|RSV|ASV|BSB|NET|NAB|NABRE|WEB|LSB|MSG|CEV|GNT))\s*$")
_BOOK_AT = re.compile(r"(?:(?:[1-3]|I{1,3}|1st|2nd|3rd|first|second|third)(?![A-Za-z0-9])\s*\.?\s*|[1-3](?=[A-Za-z]))?[A-Za-z]+(?:\s+[A-Za-z]+)*\.?", re.I)
_PART = re.compile(r"(?P<n>\d+)(?P<more>ff|f)?(?P<half>[a-d]{1,3})?(?![A-Za-z\d])")
_JOINS = re.compile(r"\s*(?P<sep>[,;]\s*(?:and\b|or\b|&)|[,;+&]|\band\b|\bor\b)?\s*", re.I)


@dataclass(frozen=True)
class Passage:
    """A passage as it was written, every range of it, in order."""
    refs: tuple[Ref, ...]
    choice: bool = False  # it says "or": one of these is read, and it does not say which
    notes: tuple[str, ...] = ()  # what the reference does not settle, in plain words


class NotCarried(ValueError):
    """A passage from a book that some churches read and the kit's Bibles do not have: right
    as a reference, and with no words to be found."""


class _Reader:
    """Reads one passage from its first letter to its last. What it does not know stops it:
    nothing of a reference is passed over."""

    def __init__(self, given: str):
        self.given = given
        text = re.sub(r"[\u2010-\u2015\u2212]", "-", given.replace("\u00a0", " ").replace("\u2009", " ").replace("\u202f", " "))
        self.text = " ".join(text.split()).rstrip(" .;,")
        self.at = 0
        self.refs: list[Ref] = []
        self.notes: list[str] = []
        self.choice = False
        self.book: str | None = None
        self.chapter: int | None = None  # the chapter a bare number is a verse of; None when whole chapters are being listed
        self.last = 0  # the last chapter or verse read
        self.open = ""  # the bracket that is open

    def fail(self, why: str) -> ValueError:
        return ValueError(f"{self.given!r} {why}")

    def take(self, pattern: str) -> re.Match | None:
        found = re.compile(pattern, re.I).match(self.text, self.at)
        if found:
            self.at = found.end()
        return found

    def rest(self) -> str:
        return self.text[self.at:].strip()

    # A book ---------------------------------------------------------------------------

    def a_book(self) -> bool:
        """Read a book's name, if one begins here."""
        if refused := _NOT_CARRIED.match(self.text, self.at):
            raise NotCarried(f"{self.given!r} names {refused.group().strip()}, which is not in the Bibles the kit carries. To print its words, write them in the line itself")
        found = _BOOK_AT.match(self.text, self.at)
        if not found:
            return False
        words = found.group().split()
        for count in range(len(words), 0, -1):  # the longest name that is a book: "Song of Songs"
            name = re.sub(r"[\s.]+", "", "".join(words[:count])).casefold()
            if name in _WHOLE_ALIASES:
                self.book, self.chapter, self.last = _WHOLE_ALIASES[name], None, 0
                spelled = r"\s+".join(map(re.escape, words[:count]))
                self.at = re.compile(spelled).match(self.text, self.at).end()
                self.take(r"\s*,?\s*")
                return True
        return False

    # Numbers --------------------------------------------------------------------------

    def number(self) -> tuple[int, str, str] | None:
        """A number with what is written against it: (54, "b", "ff")."""
        found = _PART.match(self.text, self.at)
        if not found:
            return None
        self.at = found.end()
        value = int(found["n"])
        if value < 1:
            raise self.fail("has a chapter or a verse numbered 0")
        return value, (found["half"] or "").lower(), (found["more"] or "").lower()

    def chapters(self, *found: int) -> None:
        for n in found:
            if n > CHAPTERS[self.book]:
                raise self.fail(f"names chapter {n} of {self.book}, which has {CHAPTERS[self.book]} chapter{'s' if CHAPTERS[self.book] > 1 else ''}")

    def verses(self, *found: int) -> None:
        for n in found:
            if n > MAX_VERSE:
                raise self.fail(f"names verse {n}; no chapter has more than {MAX_VERSE}")

    def add(self, chapter: int | None, verse: int | None = None, end_chapter: int | None = None, end_verse: int | None = None,
            half: str = "", end_half: str = "") -> None:
        self.refs.append(Ref(self.book, chapter, verse, end_chapter, end_verse, 0, 0, half, end_half, bool(self.open)))

    def range_of_verses(self, chapter: int, first: tuple[int, str, str]) -> None:
        """What follows "54:7": nothing, "-8", "-55:2", "f" or "-end"."""
        verse, half, more = first
        self.verses(verse)
        self.chapter, self.last = chapter, verse
        if more == "ff":
            raise self.fail("ends in \"ff\", which does not say where it stops. Write the last verse")
        if more == "f":
            self.last = verse + 1
            return self.add(chapter, verse, None, verse + 1)
        if not self.take(r"\s*(?:-|\bthrough\b|\bthru\b|\bto\b)\s*"):
            return self.add(chapter, verse, half=half)
        if self.take(r"(?:the\s+)?end\b"):
            count = len(_bible("kjv")[self.book][chapter - 1])
            if verse >= count:
                raise self.fail(f"begins at verse {verse}, and {self.book} {chapter} has {count}")
            self.last = count
            return self.add(chapter, verse, None, count, half)
        end = self.number()
        if not end:
            raise self.fail("has a dash with no verse after it")
        if end[2]:
            raise self.fail(f"ends in \"{end[2]}\", which does not say where it stops. Write the last verse")
        if self.take(r"\s*[:.]\s*(?=\d)"):  # over the end of a chapter
            last = self.number()
            if not last or last[2]:
                raise self.fail("does not say which verse it stops at")
            self.chapters(end[0])
            self.verses(last[0])
            if end[0] < chapter or end[0] == chapter and last[0] <= verse:
                raise self.fail(f"runs backwards, from {chapter}:{verse} to {end[0]}:{last[0]}")
            self.chapter, self.last = end[0], last[0]
            if end[0] == chapter:
                return self.add(chapter, verse, None, last[0], half, last[1])
            return self.add(chapter, verse, end[0], last[0], half, last[1])
        self.verses(end[0])
        if end[0] < verse or end[0] == verse and not (half and end[1]):
            raise self.fail(f"runs backwards, from verse {verse} to {end[0]}" if end[0] < verse else f"begins and ends at verse {verse}")
        self.last = end[0]
        self.add(chapter, verse, None, None if end[0] == verse else end[0], half + ("" if end[0] != verse else end[1]), "" if end[0] == verse else end[1])

    def range_of_chapters(self, first: int) -> None:
        """What follows "Psalm 23": nothing, "-24", or "-24:3"."""
        if not self.take(r"\s*(?:-|\bthrough\b|\bthru\b|\bto\b)\s*"):
            self.chapters(first)
            self.last = first
            return self.add(first)
        end = self.number()
        if not end or end[1] or end[2]:
            raise self.fail("has a dash with no chapter after it")
        if self.take(r"\s*:\s*(?=\d)"):
            last = self.number()
            self.chapters(first, end[0])
            self.verses(last[0])
            if end[0] <= first or last[2]:
                raise self.fail(f"is not clear between {first} and {end[0]}:{last[0]}")
            self.chapter, self.last = end[0], last[0]
            return self.add(first, 1, end[0], last[0], "", last[1])
        if self.take(r"\s*-\s*(?=\d)"):  # "Ephesians 3-14-19", with dashes for the colon too
            last = self.number()
            if last[0] <= end[0] or last[2]:
                raise self.fail(f"is not clear: {first}, {end[0]} and {last[0]} with only dashes between. Write it as {self.book} {first}:{end[0]} and the last verse")
            self.chapters(first)
            self.verses(end[0], last[0])
            self.chapter, self.last = first, last[0]
            return self.add(first, end[0], None, last[0], end[1], last[1])
        self.chapters(first, end[0])
        if end[0] <= first:
            raise self.fail(f"runs backwards, from chapter {first} to {end[0]}")
        self.last = end[0]
        self.add(first, None, end[0])

    def numbers(self, joined: str) -> None:
        """One item of the list: a chapter, or verses. `joined` is what stands before it."""
        spelled = self.take(r"(?:chapters?|chs?\.|ch(?=\s))\s*")
        named = self.take(r"(?:verses?|vv?\.|vv?(?=\s*\d))\s*")
        begin = self.at
        first = self.number()
        if not first:
            raise self.fail(f"has {self.rest()!r}, which is not part of a reference" if self.rest() else "stops before the reference is whole")
        n, half, more = first
        if not named and self.take(r"\s*:\s*(?=[\d(\[])|\.(?=\d)|,?\s*(?:and\s+)?(?:verses?|vv?\.|vv?(?=\s*\d))\s*"):
            if half or more:
                raise self.fail(f"has {self.text[begin:self.at].strip()!r}, which is not a chapter")
            self.chapters(n)
            self.chapter, self.last = n, 0
            if re.compile(r"[(\[]").match(self.text, self.at):
                return  # "John 1:(1-9) 10-18": the verses come next
            verse = self.number()
            if not verse:
                raise self.fail(f"has no verse after {self.book} {n}:")
            return self.range_of_verses(n, verse)
        one = CHAPTERS[self.book] == 1
        if self.chapter is not None and not self.last:  # inside the bracket of "John 1:(1-9) 10-18"
            return self.range_of_verses(self.chapter, first)
        if named or half or more:
            chapter = self.chapter or (1 if one else None)
            if not chapter:
                raise self.fail("names a verse and no chapter")
            return self.range_of_verses(chapter, first)
        if spelled:
            self.chapter = None
            return self.range_of_chapters(n)
        if self.chapter is None and not self.last:  # the first number after the book
            if one and (n > 1 or re.compile(r"\s*[-,]\s*\d").match(self.text, self.at)):
                return self.range_of_verses(1, first)
            if one:
                self.notes.append(f"\"{self.book} {n}\" is read as the whole of {self.book}. For its first verse alone, write \"{self.book} 1:1\"")
            return self.range_of_chapters(n)
        # A bare number after another: a verse of the chapter named last, or a chapter?
        upto = re.compile(r"\d+[a-d]*\s*(?:-|through|thru|to)\s*(\d+)(?!\s*:|\d)", re.I).match(self.text, begin)
        last = int(upto[1]) if upto else n
        crossing = re.compile(r"\d+\s*-\s*\d+\s*:").match(self.text, begin)
        if self.chapter is not None:
            if ";" not in joined or one:
                return self.range_of_verses(self.chapter, first)
            as_verse = n > self.last and max(n, last) <= len(_bible("kjv")[self.book][self.chapter - 1]) and not crossing
            as_chapter = max(n, last) <= CHAPTERS[self.book]
            if as_verse and as_chapter:
                so_far = written(self.refs)
                raise self.fail(f"is not clear after the semicolon: {n} may be verse {n} of chapter {self.chapter}, or chapter {n}. "
                                f"Write \"{so_far}, {n}\" or \"{so_far}; {self.book} {n}\"")
            if as_verse:
                return self.range_of_verses(self.chapter, first)
            self.chapter = None
            return self.range_of_chapters(n)
        # Whole chapters so far: "Psalm 23, 24", or a comma where a colon belongs: "Matthew 28, 18-20".
        before, one_so_far = self.last, len([r for r in self.refs if r.book == self.book]) == 1 and not self.refs[-1].end_chapter
        as_chapter = n > before and max(n, last) <= CHAPTERS[self.book]
        as_verse = one_so_far and ";" not in joined and max(n, last) <= len(_bible("kjv")[self.book][before - 1])
        if as_chapter and as_verse and upto:
            raise self.fail(f"is not clear: {n}-{last} may be verses of chapter {before}, or chapters. "
                            f"Write \"{self.book} {before}:{n}-{last}\" or \"{self.book} {before}; {self.book} {n}-{last}\"")
        if as_verse and not as_chapter:
            self.refs.pop()
            return self.range_of_verses(before, first)
        self.range_of_chapters(n)

    # The whole ------------------------------------------------------------------------

    def read(self) -> Passage:
        if self.text and self.text[0] in "([" and self.text[-1] in ")]" and not re.search(r"[()\[\]]", self.text[1:-1]):
            self.text = self.text[1:-1].strip()  # the whole of it is in brackets
        if translation := _TRANSLATION.search(self.text):
            if translation.start():
                self.text = self.text[:translation.start()]
        self.text = self._digits(self.text)
        if not self.text:
            raise ValueError("is empty")
        joined = ","  # what stands between this item and the one before it
        while True:
            if opened := self.take(r"\s*([(\[])\s*"):
                if self.open:
                    raise self.fail("has a bracket inside a bracket")
                self.open = opened[1]
            new_book = self.a_book()
            if not self.book:
                raise self.fail("does not begin with a book of the Bible the kit knows")
            if not joined and not opened and not new_book:
                raise self.fail(f"has {self.rest()!r}, with nothing that joins it to what is before it")
            if new_book and re.compile(r"\s*$|\s*[;)\]]|\s*(?:and\b|or\b|&)", re.I).match(self.text, self.at):
                self.add(None)
            else:
                self.numbers(joined or ",")
                if self.chapter is not None and not self.last:
                    continue  # its verses begin in a bracket
            closed = self.take(r"\s*[)\]]")
            if closed:
                if not self.open:
                    raise self.fail("closes a bracket that was not opened")
                self.open = ""
            if not self.rest():
                break
            found = _JOINS.match(self.text, self.at)
            self.at = found.end()
            joined = found["sep"] or ("," if closed else "")
            if "or" in joined.lower():
                self.choice = True
            if not self.rest():
                raise self.fail("stops before the reference is whole")
        if self.open:
            raise self.fail("opens a bracket and does not close it")
        return Passage(tuple(self.refs), self.choice, tuple(self.notes))

    @staticmethod
    def _digits(text: str) -> str:
        """"Romans eight" with its number in figures."""
        return re.sub(rf"(?<![A-Za-z]){_WORDNUM}(?![A-Za-z])", lambda m: str(_to_int(m.group()) or m.group()), text, flags=re.I)


@lru_cache(maxsize=4096)
def read_passage(passage: str) -> Passage:
    """Every range of verses a passage names, in order. Raises ValueError, with the reason,
    for anything it does not know how to read: a part of a reference is never passed over.
    To look for references in ordinary writing, use find_refs."""
    return _Reader(passage).read()


def passage_refs(passage: str) -> list[Ref]:
    """The ranges a passage names, or none when it cannot be read."""
    try:
        return list(read_passage(passage).refs)
    except ValueError:
        return []


def written(refs) -> str:
    """References as one passage: "Isaiah 54:7-8, 10; Romans 5:8"."""
    out, before = "", None
    for ref in refs:
        same = (before and ref.verse is not None and before.verse is not None and ref.book == before.book
                and ref.chapter == (before.end_chapter or before.chapter) and ref.verse > (before.end_verse or before.verse)
                and ref.optional == before.optional == False)
        out += (", " + ref.verses if same else ("; " if out else "") + (f"({ref.label})" if ref.optional else ref.label))
        before = ref
    return out


# The words of a passage ---------------------------------------------------------------

# The translations the kit carries. All are free to print and to show.
VERSIONS = {"bsb": "Berean Standard Bible", "kjv": "King James Version", "asv": "American Standard Version"}
BIBLES = KIT / "products" / "sermon-index" / "bible"


@lru_cache(maxsize=None)
def _bible(version: str) -> dict:
    return json.loads((BIBLES / f"{version}.json").read_text(encoding="utf-8"))


def passage_words(passage: str, version: str = "bsb") -> list[dict]:
    """The words of a passage, a part for each verse: [{"verse": "1", "text": "..."}]. A
    verse is numbered "2:1" where a chapter begins, or where another passage does. Raises
    ValueError, in plain words, when the passage is not one the translation has, or does
    not say which verses are read. What the words cannot show is in passage_notes."""
    return _words(passage, version)[0]


def passage_notes(passage: str, version: str = "bsb") -> list[str]:
    """What a person should know of the words passage_words gives: a verse the translation
    leaves out, half a verse given whole, verses that may be read or not."""
    return _words(passage, version)[1]


def _words(passage: str, version: str) -> tuple[list[dict], list[str]]:
    read = read_passage(passage)
    if read.choice:
        raise ValueError(f"{passage!r} says \"or\", so it does not say which is read. Write the one that is")
    out, notes, left, halves = [], list(read.notes), [], []
    before = None  # the last verse given: (book, chapter, verse)
    for ref in read.refs:
        chapters = _bible(version)[ref.book]
        if ref.chapter is None and len(chapters) > 1:
            raise ValueError(f"{ref.label} names a whole book; say which chapter and verses")
        first, last = ref.chapter or 1, ref.end_chapter or ref.chapter or 1
        for chapter in range(first, last + 1):
            verses = chapters[chapter - 1]
            begin = ref.verse if ref.verse and chapter == first else 1
            end = len(verses)
            if ref.verse and chapter == last:
                end = ref.end_verse or (ref.verse if not ref.end_chapter else end)
            if max(begin, end) > len(verses):
                raise ValueError(f"{ref.book} {chapter} has {len(verses)} verses in the {VERSIONS[version]}, and {passage!r} names verse {max(begin, end)}")
            for verse in range(begin, end + 1):
                here = (ref.book, chapter, verse)
                if here == before:
                    continue  # "1-3a, 3b-5": the verse is given whole, once
                if not verses[verse - 1]:  # a few verses are not in every translation
                    left.append(f"{chapter}:{verse}")
                    continue
                new = before and before[:2] != here[:2]
                out.append({"verse": f"{chapter}:{verse}" if new else str(verse), "text": verses[verse - 1]})
                before = here
        if ref.half:
            halves.append(f"{first}:{ref.verse}{ref.half}")
        if ref.end_half:
            halves.append(f"{last}:{ref.end_verse}{ref.end_half}")
    if not out:
        raise ValueError(f"{passage} is not in the {VERSIONS[version]}")
    if left:
        notes.append(f"The {VERSIONS[version]} does not have {passage_list(left)}, so the words go on without {'it' if len(left) == 1 else 'them'}")
    if halves:
        notes.append(f"{passage_list(halves)} {'is' if len(halves) == 1 else 'are'} part of a verse, and the whole verse is given")
    if optional := [r.label for r in read.refs if r.optional]:
        notes.append(f"{passage_list(optional)} {'is' if len(optional) == 1 else 'are'} in brackets, so may be read or not, and the words are given. "
                     "To leave them out, take that part out of the passage")
    return out, notes


def passage_list(items: list[str]) -> str:
    return " and ".join(filter(None, [", ".join(items[:-1]), items[-1]]))
