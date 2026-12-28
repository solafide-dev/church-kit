"""Taking a church out of a text that anybody will be able to read (kit.reports): a report of a fault, an idea,
or the code of something the church built.

In what the agent wrote, whatever is surely the church's is taken out, and a word in square brackets stands in its
place: its people, its name and its town, in any case, alone or glued to another word, addresses, phone numbers, links,
paths on this machine, and what is said in its sermons, songs and services. In a file of code nothing is taken out: what
would be is told of with its line, and stops the post, since half a file helps nobody. A key stops it wherever it is.

What only may be private is not guessed: `clean` asks about it (`Cleaned.unsure`), and nothing is posted until whoever
wrote the text has put it another way or, where that may be (`Cleaned.never`), has said that it is nobody's. A word is
an ordinary one where the Bibles that come with the kit, its guides, or a list of words of programs have it in small
letters. It finds a great deal and it is no proof, so the agent reads the finished text once before it is posted.

It reads the church's files as they are and not through kit.records, so that a fault in the data, or a move that is
not made yet, can be reported too.
"""

from __future__ import annotations

import builtins
import getpass
import html
import json
import os
import platform
import re
import subprocess
import sys
import tomllib
import unicodedata
import urllib.parse
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import CONFIG, DATA, KIT, ROOT, WORK
from . import keys
from .settings import ConfigError
from .text import slugify

RUN = 6  # words in a row that also stand in a sermon: they are from there
SUNG = 5  # the same, for a song or a service
OFTEN = 25  # a word that the guides have so often in small letters names nobody in small letters: will, may, page
# Links that say nothing about a church.
OPEN_HOSTS = ("solafide.dev", "docs.github.com", "python.org", "docs.python.org", "pypi.org", "ffmpeg.org", "typst.app", "git-scm.com", "developers.google.com", "developers.facebook.com")
KNOWN_HOSTS = ("youtube.com", "youtu.be", "spotify.com", "facebook.com", "instagram.com", "google.com", "dropbox.com", "github.com", "vimeo.com", "churchtrac.com", "planningcenteronline.com")
# Words in many churches' names, which alone name none of them.
COMMON = {"church", "chapel", "the", "of", "at", "in", "and", "a", "on", "for", "fellowship", "community", "baptist", "bible", "first", "second", "saint", "st", "presbyterian", "lutheran", "methodist",
          "reformed", "evangelical", "assembly", "assemblies", "god", "christ", "christian", "center", "centre", "ministries", "ministry", "house", "new", "city", "free", "united", "anglican", "church's", "sermon", "sermons", "church-kit", "website"}
SAID_BY = r"(?:Pastor|Elder|Deacon|Deaconess|Reverend|Rev\.?|Brother|Sister|Bishop|Father|Minister|Mr\.?|Mrs\.?|Ms\.?|Miss|Dr\.?)"
STREET = r"(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Drive|Dr|Boulevard|Blvd|Court|Ct|Highway|Hwy|Way|Place|Pl|Circle|Parkway|Pkwy)"
_THING = r"(?:keys?|passwords?|tokens?|secrets?|credentials?|sign-ins?|private|addresses|emails?|names|phone|accounts?|personal)"
WEAK = re.compile(rf"(?i)\b(?:vulnerab\w+|exploit\w*|security (?:hole|flaw|bug|issue|problem)|(?:leak|expos)\w*\W+(?:\w+\W+){{0,5}}{_THING}\b|{_THING}\W+(?:\w+\W+){{0,3}}(?:leaks?|leaked|exposed)\b"
                  r"|(?:shell|code|command|prompt|sql) injection|bypass\w*\W+(?:\w+\W+){0,4}(?:yes|approval|admin|pause|check|password|sign-in|login)\b|(?:any|no)(?:one|body) (?:can|could|may) (?:read|see|write|post|change|get|open|run|use|say|sign)\b)")
AFTER_A_VERB = frozenset("the a an it its this that these those you your we our they their i he she there here not no any all every each one some be".split())  # "Will it print", "May I": the word, and not Will or May
HOLD = re.compile(r"\[(?:a person|the church|a key|a path|a record|a title|a link(?: to [\w.-]+)?|an id|an address|an email address|a phone number|a machine's address|this machine|words of the church's own|the church's website)\]")
DAYS = frozenset("monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december easter christmas advent lent pentecost".split())
HOLY = frozenset("jesus christ god lord holy spirit scripture bible psalm psalms israel jerusalem christian christians gospel testament".split())
MAILS = ("gmail.com", "outlook.com", "hotmail.com", "yahoo.com", "icloud.com", "aol.com", "example.org", "example.com")
SENT = (".py", ".toml", ".json", ".md", ".typ", ".css", ".js", ".html", ".sh")  # what is sent of something that was built: no table, and nothing that is no text


@dataclass
class Cleaned:
    text: str
    out: dict[str, int] = field(default_factory=dict)  # what was taken out, and how often
    unsure: list[tuple[str, str]] = field(default_factory=list)  # (the words, why they may be private)
    never: set[str] = field(default_factory=set)  # those of them that nobody can say are fine: they are put another way

    def said(self) -> str:
        return ", ".join(f"{what} ({n}x)" if n > 1 else what for what, n in self.out.items())


def _json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _strings(value, key: str = ""):
    """Every text in a value, with the name it stands under. What the kit itself notes is left out: it is the kit's words."""
    if isinstance(value, dict):
        for name, held in value.items():
            if name not in ("history", "sources", "work", "from", "type", "id", "file"):
                yield from _strings(held, name)
    elif isinstance(value, list):
        for held in value:
            yield from _strings(held, key)
    elif isinstance(value, str) and value.strip():
        yield key, value


def _words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+(?:['\u2019][^\W_]+)?", text.lower().replace("\u2019", "'"))


def _plain(text: str) -> str:
    """Without accents, so that a name is found however it was typed."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def _records() -> list[tuple[str, dict]]:
    """Everything the church keeps a record of, as (folder, record): in data/, and what is kept on this machine alone."""
    out = []
    for path in sorted(DATA.rglob("*.json")) if DATA.is_dir() else ():
        top = path.relative_to(DATA).parts[0]
        if top not in ("progress", "agreed", "topics.json", "kit.json") and not top.startswith("agreed-"):
            out.append((top, path))
    if WORK.is_dir():  # config/data.toml may keep a type on one machine
        from . import contracts

        try:
            for kind in contracts.types():
                if contracts.kept(kind) == "machine":
                    from . import records

                    out += [(kind, p) for p in records.files(kind)]
        except (Exception, SystemExit):  # settings that cannot be read: `known` stops for those that matter
            pass
    return [(top, held) for top, path in out if isinstance(held := _json(path), (dict, list))]


@dataclass
class Known:
    """What is the church's, gathered once for a report."""

    people: set[str] = field(default_factory=set)
    parts: set[str] = field(default_factory=set)  # one word of somebody's name
    church: set[str] = field(default_factory=set)
    alone: set[str] = field(default_factory=set)  # one word of the church's name or place, which may be a plain word too
    titles: set[str] = field(default_factory=set)
    ids: set[str] = field(default_factory=set)
    keys: set[str] = field(default_factory=set)
    hosts: set[str] = field(default_factory=set)
    texts: list[str] = field(default_factory=list)
    sung: list[str] = field(default_factory=list)  # of songs and services
    lines: set[tuple] = field(default_factory=set)  # short lines of these, as their words
    handles: set[str] = field(default_factory=set)  # how people are called where they are reached
    mentioned: set[str] = field(default_factory=set)  # words with a capital in what the church notes of its services and its own things


def _toml(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as err:
        raise ConfigError(f"cannot be read ({err}), so what is private to this church is not known, and nothing is posted. Put it right first.", path.name) from None


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _add_name(known: Known, name: str) -> None:
    name = re.sub(rf"^{SAID_BY}\s+", "", " ".join(name.split()))
    if len(name) < 3 or "@" in name:
        return
    if " " in name:
        known.people.add(name)
    known.parts |= {w for w in re.findall(r"[^\W\d_][^\W\d_'\u2019-]+", name) if w[0].isupper() and w.lower() not in COMMON}


def known() -> Known:
    """What is the church's own, from its settings, its records and this machine."""
    out = Known()
    church = _toml(ROOT / "church.toml").get("church", {})
    website, github, pages = _toml(CONFIG / "make-website.toml"), _toml(CONFIG / "github.toml"), _toml(CONFIG / "github-pages.toml")
    look = _toml(ROOT / "design" / "design.toml")
    names = [church.get("name"), church.get("short_name"), church.get("location"), website.get("title")]
    names += [v for _, v in _strings(look.get("name", {}))]
    for name in filter(None, (str(n).strip() for n in names if n)):
        out.church |= {name, slugify(name), slugify(name).replace("-", "")}
        for part in re.split(r"[,;]\s*", name):
            if len(part) > 3 and part.lower() not in COMMON and " " in part:
                out.church.add(part)
        out.alone |= {w for w in re.findall(r"[^\W\d_]{3,}", name) if w.lower() not in COMMON}
        if len(first := [w for w in re.findall(r"[^\W\d_]+", name) if w.lower() not in COMMON]) > 1 and "," not in name:
            out.church.add(" ".join(first))  # "Hollow Creek"
        if len(letters := "".join(w[0] for w in re.findall(r"[^\W\d_]+", name) if w.lower() not in ("the", "of", "at", "in", "and"))) > 2 and "," not in name and not _in_the_guides(letters.upper()):
            out.church.add(letters.upper())
    for repository in (github.get("repository"), pages.get("repository"), *re.findall(r"github\.com[:/]+([\w.-]+/[\w.-]+?)(?:\.git)?(?:\s|$)", _git("remote", "-v"))):
        owner, _, name = str(repository or "").partition("/")
        if owner and owner != "solafide-dev":
            out.church |= {f"{owner}/{name}", owner}
            if name.lower() not in COMMON:
                out.church.add(name)
    for _, value in (*_strings(church), *_strings(website), *_strings(pages)):
        for host in re.findall(r"(?:https?://|^)((?:[\w-]+\.)+[a-z]{2,})(?=[/:\s]|$)", value):
            if not _of(host, (*OPEN_HOSTS, *KNOWN_HOSTS)):
                out.hosts.add(host.removeprefix("www."))
    for name in (_git("config", "user.name"),):
        _add_name(out, name)
    for top, record in _records():
        folder = top.removeprefix("custom-")
        record_id = record.get("id") if isinstance(record, dict) else None
        if isinstance(record_id, str) and len(record_id) > 5 and top not in ("people", "person"):
            out.ids.add(record_id)
        if top in ("people", "person"):
            _add_name(out, str(record.get("name") or ""))
            for also in record.get("also_called") or ():
                _add_name(out, str(also))
            for entry in record.get("reach") or ():
                _add_handle(out, str(entry.get("at") or "") if isinstance(entry, dict) else "")
            continue
        for key, text in _strings(record) if top != "transcripts" else ():
            if key in ("speaker", "names", "preacher", "person", "leader") and len(text.split()) <= 5:
                _add_name(out, text)
            elif len(_words(text)) >= SUNG:
                (out.sung if top in ("songs", "song", "services", "service", "saved-orders") or folder != top else out.texts).append(text)
            elif folder != top and 2 <= len(text.split()):  # of a type of the church's own nobody knows which is a name
                out.titles.add(text)
            elif key in ("title", "name", "called", "place") and len(text.split()) >= 2:
                out.titles.add(text)
            if top in ("songs", "song", "services", "service"):
                out.lines |= {tuple(w) for line in re.split(r"[\n/]", text) if 3 <= len(w := _words(line)) < SUNG and key not in ("title", "name", "role")}
            if top in ("services", "service") or folder != top:
                out.mentioned |= {w for w in re.findall(r"[^\W\d_]{3,}", text) if w[0].isupper() and w.lower() not in _guide_words() and w.lower() not in HOLY | DAYS}
        if top == "transcripts":  # a sentence there may be in pieces
            segments = record.get("segments") if isinstance(record, dict) else None
            out.texts.append(" ".join(str(s[2]) for s in segments or () if isinstance(s, list) and len(s) > 2))
    out.keys = _keys()
    out.church.discard("")
    out.titles = {t for t in out.titles if len(t) > 7 and not _in_the_guides(t)}
    out.ids |= {rest for i in out.ids if (rest := re.sub(r"^\d{4}-\d\d-\d\d-", "", i)).count("-") > 1}
    out.ids |= {slug for t in out.titles if (slug := slugify(t)).count("-") > 1}
    return out


def _add_handle(known: Known, at: str) -> None:
    name, _, host = at.strip().lstrip("@").partition("@")
    if len(name) > 3:
        if " " in name:
            _add_name(known, name)
        elif name.isalpha() and len(name) < 7:  # "john" of an address is a name, and is looked for as one
            known.parts.add(name.capitalize())
        else:
            known.handles.add(name)
    if host and host.lower() not in MAILS:
        known.hosts.add(host.lower())


def _keys() -> set[str]:
    """Every value this machine holds as a key: in .env, and in its environment under a name that says so."""
    out = set()
    for env in {ROOT / ".env", KIT / ".env"}:
        if env.exists():
            raw = env.read_bytes()
            for line in raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="replace").splitlines():
                if "=" in line and not line.lstrip().startswith("#"):
                    out.add(line.partition("=")[2].strip().strip("\"'"))
    out |= {value for name, value in os.environ.items() if len(value) > 5 and re.search(r"(?i)token|secret|passw|api_?key|credential|private_?key", name)}
    return {value for value in out if len(value) > 3 and not value.isdigit() and value.lower() not in _ordinary() | {"true", "false", "none"} and not value.startswith(("/", "~", "./"))}


@lru_cache(maxsize=1)
def _guides() -> str:
    pages = [KIT / "AGENTS.md", KIT / "README.md", KIT / "CHANGELOG.md", *(KIT / "docs").rglob("*.md"), *(KIT / "tools").glob("*/tool.toml"), *(KIT / "providers").glob("*/*.*")]
    return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in pages if p.is_file() and p.suffix in (".md", ".toml"))


def _in_the_guides(words: str) -> bool:
    """Whether the kit's own guides say it: then it names nobody."""
    return words in _guides() and re.search(rf"(?<!\w){re.escape(words)}(?!\w)", _guides()) is not None


@lru_cache(maxsize=1)
def _in_small() -> Counter:
    """The words the guides have in small letters in a sentence, and how often. What stands in code is left out: people's names are there too."""
    prose = re.sub(r"```.*?```|`[^`\n]*`|\]\([^)]*\)|<[^>\n]*>", " ", _guides(), flags=re.S)
    return Counter(re.findall(r"(?<![\w./@-])[a-z]{2,}(?![\w/@-]|\.\w)", prose))


@lru_cache(maxsize=1)
def _in_the_bible() -> frozenset[str]:
    from .bible import _bible

    text = " ".join(verse for version in ("bsb", "kjv") for book in _bible(version).values() for chapter in book for verse in chapter if isinstance(verse, str))
    return frozenset(re.findall(r"(?<![\w'\u2019-])[a-z]{2,}\b", text))


@lru_cache(maxsize=1)
def _ordinary() -> frozenset[str]:
    """Words that are no name, or are not only one: grace, hope, mark, hollow."""
    return frozenset({w for w, n in _in_small().items() if n > 1} | _in_the_bible() | keys.words())


@lru_cache(maxsize=1)
def _guide_words() -> frozenset[str]:
    """What a report may well speak of: the words of the guides, those with a capital where several pages have them, and those of the code."""
    pages: Counter = Counter()
    for page in (KIT / "docs").rglob("*.md"):
        pages.update(set(re.findall(r"(?<![^\W\d_])[A-Z][A-Za-z]+", page.read_text(encoding="utf-8", errors="replace"))))
    code: Counter = Counter()
    for folder in ("kit", "tools", "providers"):
        for path in (KIT / folder).rglob("*.py"):
            code.update(set(re.findall(r"[a-z]{3,}", path.read_text(encoding="utf-8", errors="replace"))))
    python = {w.lower() for name in (*dir(builtins), *sys.stdlib_module_names) for w in _split(name)}
    return frozenset({w.lower() for w, n in pages.items() if n > 2} | {w for w, n in code.items() if n > 2} | {w for w, n in _in_small().items() if n > 1} | python)


@lru_cache(maxsize=1)
def _books() -> frozenset[str]:
    from .bible import _BOOKS

    return frozenset(w.lower() for name, *_ in _BOOKS for w in name.split() if w.isalpha())


@lru_cache(maxsize=1)
def _no_name() -> frozenset[str]:
    return _ordinary() | _guide_words() | _books() | HOLY | DAYS


def _split(word: str) -> list[str]:
    """The words in a word: JohnCarterFile, HTTPError."""
    return re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])", word)


def _of(host: str, hosts) -> str:
    host = host.lower().removeprefix("www.")
    return next((h for h in hosts if host == h or host.endswith("." + h)), "")


def _link(m: re.Match, code: bool = False, before: str = "") -> str:
    """A link as it may stand there. In code, one that says nothing of a church stays; another stops it."""
    address = m[0].rstrip(".,;:")
    rest = m[0][len(address):]
    try:
        parts = urllib.parse.urlsplit(before + address)
        host = parts.hostname or ""
    except ValueError:
        return "[a link]" + rest
    if parts.scheme not in ("http", "https"):
        return "[a link]" + rest
    if host in ("localhost", "127.0.0.1", "example.org", "example.com"):
        return m[0]
    if parts.username or parts.password:
        return "[a link]" + rest
    if _of(host, OPEN_HOSTS) or host in ("github.com", "raw.githubusercontent.com") and parts.path.lower().startswith(("/solafide-dev/", "/orgs/solafide-dev/")):
        return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, "", parts.fragment)).removeprefix(before) + rest
    if code and not parts.query and (host.startswith(("api.", "oauth2.", "accounts.google.", "www.googleapis.", "graph.")) or (_of(host, KNOWN_HOSTS) or _in_the_guides(host)) and len(parts.path.strip("/")) < 2):
        return m[0]  # where a program asks
    known_host = _of(host, KNOWN_HOSTS)
    return (f"[a link to {known_host}]" if known_host else "[a link]") + rest


def _either(names, flags: str = "(?i)") -> re.Pattern | None:
    """Any of these as whole words, the longest first, with any space between their words."""
    forms = {f for n in names for f in (n, _plain(n)) if len(f) > 2}
    if not forms:
        return None
    each = [r"[\s_]+".join(re.escape(w) for w in f.split()) for f in sorted(forms, key=len, reverse=True)]
    return re.compile(rf"{flags}(?<![^\W_])(?:{'|'.join(each)})(?![^\W_])")


def _from_texts(text: str, texts: list[str], run: int = RUN) -> list[tuple[int, int]]:
    """Where in a text at least `run` words in a row stand as they do in one of `texts`. Numbers between them, such as times, are passed over."""
    found = [(m.start(), m.end(), m[0].lower().replace("\u2019", "'")) for m in re.finditer(r"[^\W_]+(?:['\u2019][^\W_]+)?", text) if not m[0].isdigit()]
    wanted: dict[tuple, list[int]] = {}
    for i in range(len(found) - run + 1):
        wanted.setdefault(tuple(w for *_, w in found[i:i + run]), []).append(i)
    if not wanted:
        return []
    firsts, hit = {k[0] for k in wanted}, set()
    for source in texts:
        words = [w for w in _words(source) if not w.isdigit()]
        for i, word in enumerate(words):
            if word in firsts and (at := wanted.get(tuple(words[i:i + run]))):
                hit |= {n for start in at for n in range(start, start + run)}
    spans: list[list[int]] = []
    for n in sorted(hit):
        if spans and spans[-1][1] == n - 1:
            spans[-1][1] = n
        else:
            spans.append([n, n])
    return [(found[a][0], found[b][1]) for a, b in spans]


def _fold(text: str) -> str:
    """The same text in small letters without accents, each letter in its place."""
    return "".join(((unicodedata.normalize("NFKD", c)[:1] or c).lower() or c)[:1] for c in text)


def _joined(names: set[str], people: bool) -> re.Pattern | None:
    """Names of more than one word, in any case, with anything or nothing between their words: John Carter, john_carter,
    johncarter, Carter, John, J. Carter."""
    each = set()
    for name in names:
        for form in {name, name.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue").replace("\u00df", "ss")}:
            words = re.findall(r"[^\W\d_]+", _fold(form).replace("'", "").replace("\u2019", ""))
            if len(words) < 2 or sum(map(len, words)) < 4:
                continue
            free = sum(map(len, words)) >= 8  # long enough to be nothing else, also inside a word
            edge = ("", "") if free else (r"(?<![^\W\d_])", r"(?![^\W\d_])")
            between = r"[\s_.,'\u2019&-]{0,3}"
            each.add(edge[0] + between.join(map(re.escape, words)) + edge[1])
            if people:
                each.add(edge[0] + between.join(map(re.escape, (words[-1], words[0]))) + edge[1])
                if len(words[-1]) > 3:
                    each.add(rf"(?<![^\W\d_]){words[0][0]}[\s_.]{{0,2}}{re.escape(words[-1])}(?![^\W\d_])")
                    each.add(rf"(?<![^\W\d_]){re.escape(words[0])}[\s_]{words[-1][0]}(?![^\W\d_])\.?")
    return re.compile("|".join(sorted(each, key=len, reverse=True))) if each else None


LINK = re.compile(r"(?:\b[a-z][a-z0-9+.-]{1,12})://[^\s<>\"'`)\]{}]+")
BARE_LINK = re.compile(r"(?i)(?<![\w@/.:-])(?:[\w-]+\.)+(?:com|org|net|io|gov|edu|church|us|co|uk|ca|app|me|tv|info|dev|google|ms|gle|ly)/[^\s<>\"'`)\]}]*")
BARE_HOST = re.compile(r"(?i)(?<![\w@/.:-])(?:[\w-]+\.)+(?:com|org|net|gov|edu|church|co\.uk|ca|info)(?![\w/.-]\w|/)")
_REST = r"[^\s\"'`<>|:;,)]+(?:(?: [A-Z][\w.'-]*)+[\\/][^\s\"'`<>|:;,)]*)*"  # a folder's name may have a space in it
HOME = re.compile(rf"(?i:file:/*)?(?<![\w.:/\]\[])(?:(?:/(?:home|Users|root|Volumes|media|mnt)|~|\$HOME|%USERPROFILE%)[\\/]{_REST}|\b[A-Za-z]:[\\/]+{_REST}|(?:\\\\|//)[\w.-]+[\\/]{_REST})")
PATH = re.compile(rf"(?<![\w.:/\]\[}}])/(?!usr/(?:bin|lib|local|share)\b|etc/|bin/|dev/|tmp/?(?:\s|$)|proc/)[\w.-]+/{_REST}")
PROMPT = re.compile(r"(?<![\w.-])[\w.-]+@[\w-]+:(?=[~/$])\S*")
PHONES = re.compile(r"(?<![\w.:/-])(?:\d{3}[-. ]\d{4}|0\d{1,4}[ /-]\d{3,8}(?:[ -]\d{2,5})*|\d{3}/\d{3}-\d{4}|\d{10})(?![\w:/-]|\.\d)")
STREETS = re.compile(r"(?i)\b\d{1,6}\s+(?:[^\W\d_][\w'.-]*\s+){1,4}(?:road|street|avenue|lane|boulevard|highway|parkway|circle)\b(?:\s+\d+)?|\b(?:p\.?\s?o\.?\s+box|postfach)\s+\d+|\b[^\W\d_]+(?:stra(?:\u00df|ss)e|weg|platz|gasse)\s+\d+")
COORDINATES = re.compile(r"-?\d{1,3}\.\d{4,}\s*,\s*-?\d{1,3}\.\d{4,}")
SPOKEN_MAIL = re.compile(r"(?i)\b[\w.-]+ (?:at|\(at\)|\[at\]) [\w-]+ (?:dot|\(dot\)|\[dot\]) [a-z]{2,6}\b|[\w.+-]+%40[\w-]+(?:\.[\w-]+)+")
LONG = re.compile(r"[\w.+/=-]{1000,}")
IDS = re.compile(r"(?<![\w+/=-])(?=[\w+/=-]*\d)(?=[\w+/=-]*[a-z])(?=[\w+/=-]*[A-Z])[\w+/=-]{20,}(?![\w-])|(?<![\w.-])\d{10,}(?:-\w+)?(?![\w-])")
STRINGS = re.compile(r"\"\"\".*?\"\"\"|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|(?:#|//)[^\n]*|/\*.*?\*/", re.S)
LISTED = re.compile(r"[\"']([A-Z][a-z]+)[\"']\s*,\s*[\"']([A-Z][a-z]+)[\"']")


def clean(text: str, held: Known, fine: tuple[str, ...] = (), code: bool = False, weakness: bool = False, whole: bool = False) -> Cleaned:
    """A text without what is the church's. `fine` are words that whoever wrote it has said name nobody: they count only
    for what may be so. `code`: it is a file, so nothing is taken out of it, and what would be stops it; `whole`: a file of plain words, and not only
    its strings and remarks. `weakness`: it is a
    private report, so that it tells of one is no surprise."""
    from .check import PRIVATE

    done = Cleaned(unicodedata.normalize("NFC", html.unescape(text) if "&nbsp;" in text else text).replace("\r\n", "\n"))
    done.text = re.sub(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\x00-\x08\x0b-\x1f\x7f]", "", re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", done.text))
    ok = {" ".join(f.split()).casefold() for f in fine}

    told: list[tuple[int, int]] = []  # places in a file that were told of: one word there is not told of again

    def ask(words: str, why: str, never: bool = False) -> None:
        words = " ".join(words.split())
        if not never and words.casefold() in ok:
            return
        if never:
            done.never.add(words)
        if words not in [w for w, _ in done.unsure]:
            done.unsure.append((words, why))

    def place(at: int) -> str:
        return f"line {done.text.count(chr(10), 0, at) + 1}"

    def take(pattern, what: str, new=None, asks: bool = False, never: bool = True) -> None:
        """Take out what a pattern finds. In a file it is told of instead; `asks`: in a text of the agent's too, as it need not be what it looks like."""
        if pattern is None:
            return

        def one(m: re.Match) -> str:
            put = new(m) if new else f"[{what}]"
            if put == m[0]:
                return put
            if code and any(a < m.end() and m.start() < b for a, b in told):
                return m[0]
            if code:
                told.append(m.span())
            if code or asks:
                ask(m[0] if len(m[0]) < 60 and "\n" not in m[0] else place(m.start()), f"looks like {what}" + (f" ({place(m.start())})" if code else ""), never and not asks)
                return m[0]
            done.out[what] = done.out.get(what, 0) + 1
            return put + "\n" * m[0].count("\n")

        done.text = pattern.sub(one, done.text)

    # A word without an end cannot be looked through, and takes very long to try: a font in a stylesheet, say.
    for m in reversed(list(LONG.finditer(done.text))):
        if code:
            ask(place(m.start()), f"has one word of {len(m[0])} letters, which cannot be looked through")
        else:
            done.out["an id"] = done.out.get("an id", 0) + 1
        done.text = done.text[:m.start()] + "[an id]" + done.text[m.end():]

    # A key, whatever else is there: nothing is posted, and what it is is not said again.
    if found := keys.find(done.text, sorted(held.keys), _no_name(), code and not whole):
        for start, _, what in found:
            ask(place(start), f"has {what}. Take it out there. If it was ever shown to anybody, it is to be made anew", True)
        spans: list[list[int]] = []
        for start, end, _ in found:
            if spans and start <= spans[-1][1]:
                spans[-1][1] = max(end, spans[-1][1])
            else:
                spans.append([start, end])
        for start, end in reversed(spans):
            if "PRIVATE KEY" in done.text[start:end + 40]:
                close = re.compile(r"-----END[^\n]*KEY-----").search(done.text, start)
                end = close.end() if close else len(done.text)
            done.text = done.text[:start] + "[a key]" + "\n" * done.text.count("\n", start, end) + done.text[end:]

    # The church's folder and the kit's are named, and no other place on this machine.
    for folder in (ROOT, KIT):
        for form in {str(folder), str(folder.resolve()), str(folder).replace("\\", "\\\\")}:
            if len(form) > 3:
                done.text = done.text.replace(form, ".")
    take(HOME, "a path")
    take(LINK, "a link", lambda m: _link(m, code))
    take(re.compile(r"\bgit@[\w.-]+:[\w./-]+"), "a link")
    take(BARE_LINK, "a link", lambda m: _link(m, code, "https://"))
    take(PROMPT, "this machine")
    if held.hosts:
        take(re.compile("|".join(rf"(?:[\w-]+\.)*{re.escape(h)}" for h in sorted(held.hosts, key=len, reverse=True)), re.I), "the church's website")
    if not code:
        take(PATH, "a path")
    take(PRIVATE[2][1], "an email address")
    take(SPOKEN_MAIL, "an email address")
    take(PRIVATE[3][1], "a phone number")
    take(PHONES, "a phone number", asks=True)
    take(re.compile(rf"\b\d{{1,6}}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][\w'.-]*\s+){{1,4}}{STREET}\b\.?|\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*,?\s+[A-Z]{{2}}\s+\d{{5}}(?:-\d{{4}})?\b"), "an address")
    take(COORDINATES, "an address")
    take(STREETS, "an address", asks=True)
    take(re.compile(r"(?<![\w.])(?!127\.0\.0\.1|0\.0\.0\.0)(?:\d{1,3}\.){3}\d{1,3}(?![\w.])"), "a machine's address", never=False)
    take(IDS, "an id", lambda m: m[0] if keys.COMMIT.search(m.string[max(0, m.start() - 24):m.start()]) else "[an id]", never=False)
    for m in keys.MIXED.finditer(done.text):
        if not keys.COMMIT.search(done.text[max(0, m.start() - 24):m.start()]) and not (code and any(a < m.end() and m.start() < b for a, b in told)):
            ask(m[0], "may be a key")
    take(_either(held.ids), "a record")
    if held.handles:
        take(re.compile("|".join(rf"[\w.-]*{re.escape(h)}[\w.-]*" for h in sorted(held.handles, key=len, reverse=True)), re.I), "a person")
    # What is said in a sermon, a song or a service.
    for texts, run in ((held.texts, RUN), (held.sung, SUNG)):
        for start, end in reversed(_from_texts(done.text, texts, run)):
            if code:
                ask(place(start), "has words that also stand in the church's sermons, songs or services", True)
            else:
                done.out["words of the church's own"] = done.out.get("words of the church's own", 0) + 1
                done.text = done.text[:start] + "[words of the church's own]" + "\n" * done.text.count("\n", start, end) + done.text[end:]
    _names(done, held, code, ask, take, told)
    take(_either({t for t in held.titles if len(t.split()) > 3}), "a title", never=False)
    take(_either({t for t in held.titles if len(t.split()) <= 3}, ""), "a title", never=False)
    if held.lines:
        flat = [(m.start(), m.end(), m[0].lower().replace("\u2019", "'")) for m in re.finditer(r"[^\W_]+(?:['\u2019][^\W_]+)?", done.text)]
        for i in range(len(flat)):
            for n in (3, 4):
                if len(flat) >= i + n and tuple(w for *_, w in flat[i:i + n]) in held.lines and not _in_the_guides(done.text[flat[i][0]:flat[i + n - 1][1]]):
                    ask(done.text[flat[i][0]:flat[i + n - 1][1]], "is a line of a song or a service of the church's")
    for name in {_user(), platform.node()} - {""}:
        take(re.compile(rf"(?<![\w-]){re.escape(name)}(?![\w-])"), "this machine", never=False)
    _may_be_somebody(done, held, code, ask, whole or not code)
    if not code and not weakness:
        for m in WEAK.finditer(done.text):
            ask(m[0], "sounds like something that could be used against a church. If it could: uv run kit report security, which is private. If not, say it another way", True)
    return done


def _names(done: Cleaned, held: Known, code: bool, ask, take, told: list) -> None:
    """The church's people, its name and its town: whole, glued together, and one word of them alone, in every case."""
    for names, what in ((held.church, "the church"), (held.people, "a person")):
        pattern = _joined(names, what == "a person")
        if pattern is None:
            continue
        for m in reversed(list(pattern.finditer(_fold(done.text)))):
            start, end = m.span()
            if code and any(a < end and start < b for a, b in told):
                continue
            if code:
                told.append((start, end))
                ask(done.text[start:end], f"looks like {what} (line {done.text.count(chr(10), 0, start) + 1})", True)
            else:
                done.out[what] = done.out.get(what, 0) + 1
                done.text = done.text[:start] + f"[{what}]" + "\n" * done.text.count("\n", start, end) + done.text[end:]
    take(_either({c for c in held.church if c.isupper() and " " not in c and len(c) > 2 or "/" in c}, ""), "the church")
    of = {**{_fold(w): "the church" for w in held.alone}, **{_fold(w): "a person" for w in held.parts}}
    of |= {w.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue").lower(): "a person" for w in held.parts if re.search("[\u00e4\u00f6\u00fc]", w)}
    glued = [w for w in of if len(w) > 5 and w not in _ordinary()]
    kept = [*(m.span() for m in HOLD.finditer(done.text)), *told]
    put: list[tuple[int, int, str]] = []
    asked: dict[tuple[str, str], tuple[bool, list[str]]] = {}
    for token in re.finditer(r"[^\W\d_]+(?:['\u2019][^\W\d_]+)?", done.text):
        if any(a <= token.start() < b for a, b in kept):
            continue
        whole = _fold(token[0]).replace("\u2019", "'")
        spans = [(token.start(), token.end(), w) for w in (whole, whole.replace("'", ""), whole.removesuffix("'s"), whole.removesuffix("s")) if w in of][:1]
        if not spans:
            spans = [(token.start() + m.start(), token.start() + m.end(), w) for m in re.finditer(r"[^\W\d_a-z]?[^\W\d_A-Z]+|[A-Z]+(?![a-z])", token[0]) if (w := _fold(m[0])) in of]
        if not spans and whole not in _no_name():
            spans = [(token.start(), token.end(), w) for w in glued if w in whole][:1]
        for start, end, word in spans:
            here, what = done.text[start:end], of[word]
            if len(word) < 3 and (here[0].islower() or word in _ordinary()):
                continue  # "Jo", and not every "jo"
            # "Doe's" and "Does'" are somebody's; "does" is a word of its own, and counts as that word and not as Doe.
            form = _fold(here).replace("\u2019", "'")
            owns = form == word + "'s"
            if form == word + "s" and done.text[end:end + 1] in ("'", "\u2019") and not re.search(r"(?:^|[^\w'\u2019])['\u2018][^'\u2018\u2019\n]*$", done.text[:start]):
                owns, here = True, done.text[start:end + 1]
            itself = not owns and form != word and form in _ordinary()
            small, often = here[:1].islower(), _in_small()[form if itself else word] >= OFTEN
            begins = re.search(r"(?:^|[.?!:]\s+|\n\W*|[\"\u201c(]\s*)$", done.text[:start]) is not None
            if word in _books() and re.match(r"\s+\d", done.text[end:]):
                continue  # John 3:16
            if often and small and (not owns or _in_the_guides(form)):
                continue  # "will", "may", "the page's title"
            if often and begins and not owns and (itself or what == "the church" or (after := re.match(r"\s+([^\W\d_]+)", done.text[end:])) and after[1].lower() in AFTER_A_VERB):
                continue  # "Will it print?", and not "Will asked for it"
            if itself or word in _ordinary() or word in _books():
                line = done.text[done.text.rfind("\n", 0, start) + 1:].partition("\n")[0]
                at = start - (done.text.rfind("\n", 0, start) + 1)
                near = " ".join([*line[:at].split()[-3:], line[at:].split(" ")[0], *line[at:].split()[1:4]])
                asked.setdefault((here, what), (what == "the church" and not small, []))[1].append(near)
            elif code:
                ask(here, f"looks like {what} (line {done.text.count(chr(10), 0, start) + 1})", True)
            else:
                put.append((start, end, what))
    for (here, what), (never, near) in asked.items():
        places = ", and in ".join(f"'{n}'" for n in dict.fromkeys(near[:3])) + (f", and {len(near) - 3} more" if len(near) > 3 else "")
        ask(here, f"stands in the church's name, or its place (in {places})" if what == "the church" else
            f"is a word, and may be somebody at the church too (in {places}). If it is them, write \"an elder\" or \"someone\" there. If it is only the word: --fine \"{here}\"", never)
    for start, end, what in reversed(put):
        done.out[what] = done.out.get(what, 0) + 1
        done.text = done.text[:start] + f"[{what}]" + done.text[end:]


def _may_be_somebody(done: Cleaned, held: Known, code: bool, ask, whole: bool) -> None:
    """Names of somebody who is written down nowhere, as far as a word can show it."""
    text, people = done.text, {_fold(p) for p in held.parts if len(p) > 2}
    for m in re.finditer(rf"\b(?i:{SAID_BY})\s+([^\W\d_]{{2,}})", text):
        word = m[1].lower()
        if m[1][0].isupper() and _in_small()[word] < OFTEN or word not in _no_name() or _fold(word) in people:
            ask(m[0], "looks like somebody", True)
    parts = [(m.start(), m[0]) for m in STRINGS.finditer(text)] if not whole else [(0, text)]
    for m in LISTED.finditer(text) if code else ():
        if not {w.lower() for w in m.groups()} & (DAYS | keys.words() | _guide_words()):
            ask(f"{m[1]}, {m[2]}", "looks like a list of people")
    known = _no_name() | {"mrs", "miss", "deacon", "deaconess", "reverend"}
    mentioned = {w.lower() for w in held.mentioned}
    for offset, part in parts:
        kept = [m.span() for m in HOLD.finditer(part)]
        for m in re.finditer(r"(?<![\w./\\@-])[^\W\d_]{3,}(?![\w/\\@]|\.\w|\()", part):
            word = m[0]
            if any(a <= m.start() < b for a, b in kept) or not (word[0].isupper() and word[1:].islower() or word.isupper() and len(word) > 3 and len(set(word)) > 1 and whole or not re.match(r"[A-Za-z\u00c0-\u024f]", word)):
                continue
            low = _fold(word)
            if word.lower() in mentioned and _in_small()[word.lower()] < OFTEN:
                ask(word, "stands in what the church notes of its services")
            elif not {low, *(low.removesuffix(end) for end in ("s", "ed", "ing", "ly")), re.sub(r"^(?:un|re|dis|mis|non)", "", low)} & known:
                ask(word, "may be somebody's name, or a place's")
        for m in re.finditer(r"(?<![\w.\[/-])([A-Z][a-z]+)(?:\s[A-Z]\.)?\s([A-Z][a-z]+)\b(?![\w/-])", part):
            pair = {m[1].lower(), m[2].lower()}
            if not pair & (DAYS | HOLY | keys.words()) and all(_in_small()[w] < OFTEN for w in pair) and pair <= known and not _in_the_guides(m[0]):
                ask(m[0], "may be somebody's name, or a place's")
        for m in re.finditer(r"(?<![\w/])\w+:[A-Z][\w .-]*/[\w.-]+", part):
            ask(m[0], "looks like a folder somewhere else")
        for m in re.finditer(r"(?:\b[^\W\d_] ){3,}[^\W\d_]\b", part):
            ask(m[0], "is a word with its letters set apart")
        for m in re.finditer(r"[^\W\d_]*(?:[a-zA-Z][\u0370-\u052f]|[\u0370-\u052f][a-zA-Z])[^\W\d_]*", part):
            ask(m[0], "is written in letters of two alphabets")
    if not code:
        for m in BARE_HOST.finditer(text):
            if not _of(m[0], (*OPEN_HOSTS, *KNOWN_HOSTS)) and not _in_the_guides(m[0]):
                ask(m[0], "is a website, and may be the church's")


def _user() -> str:
    try:
        name = getpass.getuser()
    except (KeyError, OSError, ImportError):
        return ""
    return name if name not in ("root", "user", "app", "runner", "agent", "ubuntu") and len(name) > 2 else ""
