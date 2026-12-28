"""Taking a church out of a text that anybody will be able to read (kit.reports): a report of a fault, an idea,
or the code of something the church built.

What is surely the church's is taken out, and a word in square brackets stands in its place: its people and its
name, addresses, phone numbers, keys, links, paths on this machine, and whatever is said in its sermons and songs.
What only may be private is not guessed: `clean` names it, and nothing is posted until whoever wrote the text has
put it another way or said that it is nobody's. It finds a great deal, and it is no proof: whoever writes the text
still leaves people out of it.

It reads the church's files as they are and not through kit.records, so that a fault in the data, or a move that is
not made yet, can be reported too.
"""

from __future__ import annotations

import getpass
import json
import os
import platform
import re
import subprocess
import tomllib
import unicodedata
import urllib.parse
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from . import CONFIG, DATA, KIT, ROOT, WORK
from .settings import ConfigError, secret
from .text import slugify

RUN = 6  # words in a row that also stand in a sermon, a song or a service: they are from there
# Links that say nothing about a church.
OPEN_HOSTS = ("solafide.dev", "docs.github.com", "python.org", "docs.python.org", "pypi.org", "ffmpeg.org", "typst.app", "git-scm.com", "developers.google.com", "developers.facebook.com")
KNOWN_HOSTS = ("youtube.com", "youtu.be", "spotify.com", "facebook.com", "instagram.com", "google.com", "dropbox.com", "github.com", "vimeo.com", "churchtrac.com", "planningcenteronline.com")
# Words in many churches' names, which alone name none of them.
COMMON = {"church", "chapel", "the", "of", "at", "in", "and", "a", "on", "for", "fellowship", "community", "baptist", "bible", "first", "second", "saint", "st", "presbyterian", "lutheran", "methodist",
          "reformed", "evangelical", "assembly", "assemblies", "god", "christ", "christian", "center", "centre", "ministries", "ministry", "house", "new", "city", "free", "united", "anglican", "church's", "sermon", "sermons", "church-kit", "website"}
SAID_BY = r"(?:Pastor|Elder|Deacon|Deaconess|Reverend|Rev\.?|Brother|Sister|Bishop|Father|Mr\.?|Mrs\.?|Ms\.?|Miss|Dr\.?)"
STREET = r"(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Drive|Dr|Boulevard|Blvd|Court|Ct|Highway|Hwy|Way|Place|Pl|Circle|Parkway|Pkwy)"
WEAK = re.compile(r"(?i)\b(?:vulnerab\w+|exploit\w*|security (?:hole|flaw|bug|issue)|leak(?:s|ed|ing)?|expos(?:es|ed|ing)|(?:shell|code|command|prompt|sql) injection|bypass\w*|any(?:one|body) (?:can|could) (?:read|see|write|post|change|get|open|run|use))\b")


@dataclass
class Cleaned:
    text: str
    out: dict[str, int] = field(default_factory=dict)  # what was taken out, and how often
    unsure: list[tuple[str, str]] = field(default_factory=list)  # (the words, why they may be private)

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
    known.parts |= {w for w in re.findall(r"[^\W\d_][^\W\d_'\u2019-]{2,}", name) if w[0].isupper() and w.lower() not in COMMON}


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
            continue
        for key, text in _strings(record) if top != "transcripts" else ():
            if key in ("speaker", "names", "preacher", "person", "leader") and len(text.split()) <= 5:
                _add_name(out, text)
            elif len(_words(text)) >= RUN:
                out.texts.append(text)
            elif folder != top and 2 <= len(text.split()):  # of a type of the church's own nobody knows which is a name
                out.titles.add(text)
            elif key in ("title", "name", "called", "place") and len(text.split()) >= 2:
                out.titles.add(text)
        if top == "transcripts":  # a sentence there may be in pieces
            segments = record.get("segments") if isinstance(record, dict) else None
            out.texts.append(" ".join(str(s[2]) for s in segments or () if isinstance(s, list) and len(s) > 2))
    out.keys = _keys()
    out.church.discard("")
    out.titles = {t for t in out.titles if len(t) > 7 and not _in_the_guides(t)}
    return out


def _keys() -> set[str]:
    """Every value this machine holds as a key: in .env, and in its environment under a name that says so."""
    out = set()
    for env in {ROOT / ".env", KIT / ".env"}:
        if env.exists():
            raw = env.read_bytes()
            for line in raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="replace").splitlines():
                name, found, _ = line.partition("=")
                if found and not line.lstrip().startswith("#"):
                    out |= {secret(name.strip()), line.partition("=")[2].strip().strip("\"'")}
    out |= {value for name, value in os.environ.items() if re.search(r"(?i)token|secret|passw|api_?key|credential|private_?key", name)}
    return {value for value in out if len(value) >= 6 and not value.isalpha()}


@lru_cache(maxsize=1)
def _guides() -> str:
    pages = [KIT / "AGENTS.md", KIT / "README.md", KIT / "CHANGELOG.md", *(KIT / "docs").rglob("*.md"), *(KIT / "tools").glob("*/tool.toml"), *(KIT / "providers").glob("*/*.*")]
    return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in pages if p.is_file() and p.suffix in (".md", ".toml"))


def _in_the_guides(words: str) -> bool:
    """Whether the kit's own guides say it: then it names nobody."""
    return re.search(rf"(?<!\w){re.escape(words)}(?!\w)", _guides()) is not None


def _of(host: str, hosts) -> str:
    host = host.lower().removeprefix("www.")
    return next((h for h in hosts if host == h or host.endswith("." + h)), "")


def _link(m: re.Match) -> str:
    address = m[0]
    try:
        parts = urllib.parse.urlsplit(address)
        host = parts.hostname or ""
    except ValueError:
        return "[a link]"
    if host in ("localhost", "127.0.0.1", "example.org", "example.com"):
        return address
    if parts.username or parts.password:
        return "[a link]"
    if _of(host, OPEN_HOSTS) or host in ("github.com", "raw.githubusercontent.com") and parts.path.lower().startswith(("/solafide-dev/", "/orgs/solafide-dev/")):
        return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, "", parts.fragment))
    known_host = _of(host, KNOWN_HOSTS)
    return f"[a link to {known_host}]" if known_host else "[a link]"


def _either(names, flags: str = "(?i)") -> re.Pattern | None:
    """Any of these as whole words, the longest first, with any space between their words."""
    forms = {f for n in names for f in (n, _plain(n)) if len(f) > 2}
    if not forms:
        return None
    each = [r"[\s_]+".join(re.escape(w) for w in f.split()) for f in sorted(forms, key=len, reverse=True)]
    return re.compile(rf"{flags}(?<![^\W_])(?:{'|'.join(each)})(?![^\W_])")


def _from_texts(text: str, texts: list[str]) -> list[tuple[int, int]]:
    """Where in a text at least `RUN` words in a row stand as they do in one of `texts`."""
    found = [(m.start(), m.end(), m[0].lower().replace("\u2019", "'")) for m in re.finditer(r"[^\W_]+(?:['\u2019][^\W_]+)?", text)]
    wanted: dict[tuple, list[int]] = {}
    for i in range(len(found) - RUN + 1):
        wanted.setdefault(tuple(w for *_, w in found[i:i + RUN]), []).append(i)
    if not wanted:
        return []
    firsts, hit = {k[0] for k in wanted}, set()
    for source in texts:
        words = _words(source)
        for i, word in enumerate(words):
            if word in firsts and (at := wanted.get(tuple(words[i:i + RUN]))):
                hit |= {n for start in at for n in range(start, start + RUN)}
    spans: list[list[int]] = []
    for n in sorted(hit):
        if spans and spans[-1][1] == n - 1:
            spans[-1][1] = n
        else:
            spans.append([n, n])
    return [(found[a][0], found[b][1]) for a, b in spans]


def clean(text: str, held: Known, fine: tuple[str, ...] = (), code: bool = False, weakness: bool = False) -> Cleaned:
    """A text without what is the church's. `fine` are words that whoever wrote it has said name nobody: they count only
    for what is not sure. `weakness`: it is a private report, so that it tells of one is no surprise."""
    from .check import PRIVATE

    done = Cleaned(unicodedata.normalize("NFC", text).replace("\r\n", "\n"))
    done.text = re.sub(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\x00-\x08\x0b-\x1f\x7f]", "", re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", done.text))

    def take(pattern, what: str, new=None) -> None:
        if pattern is None:
            return
        count = 0

        def one(m: re.Match) -> str:
            nonlocal count
            put = new(m) if new else f"[{what}]"
            count += put != m[0]
            return put

        done.text = pattern.sub(one, done.text)
        if count:
            done.out[what] = done.out.get(what, 0) + count

    # Keys first and as they are, before any other change could hide a part of one.
    take(re.compile("|".join(re.escape(k) for k in sorted(held.keys, key=len, reverse=True))) if held.keys else None, "a key")
    for what, pattern in PRIVATE[:2]:
        take(pattern, "a key")
    take(re.compile(r"(?i)\b(?:bearer|basic)\s+[\w.+/=-]{12,}"), "a key")
    take(re.compile(r"(?:https?|ftp|ssh|git)://[^\s<>\"'`)\]}]+"), "a link", _link)
    take(re.compile(r"\bgit@[\w.-]+:[\w./-]+"), "a link")
    if held.hosts:
        take(_either(held.hosts), "the church's website")
    # Paths: the church's folder and the kit's are named, and any other on this machine is not.
    for folder, name in ((ROOT, "."), (KIT, ".")):
        for form in {str(folder), str(folder.resolve()), str(folder).replace("\\", "\\\\")}:
            if len(form) > 3:
                done.text = done.text.replace(form, name)
    take(re.compile(r"(?<![\w.:/\]\[])(?:/(?:home|Users|root|tmp|var|mnt|media|opt|srv|usr|private|Volumes|data|work|workspace|app)|~)/[^\s\"'`<>|:;,)]+|\b[A-Za-z]:\\{1,2}[^\s\"'`<>|;,)]+|\\\\[\w.-]+\\[^\s\"'`]+"), "a path",
         lambda m: m[0] if re.match(r"/(?:usr/(?:bin|lib|local/bin)|tmp/?$)", m[0]) else "[a path]")
    take(PRIVATE[2][1], "an email address")
    take(PRIVATE[3][1], "a phone number")
    take(re.compile(rf"\b\d{{1,6}}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][\w'.-]*\s+){{1,4}}{STREET}\b\.?|\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)*,?\s+[A-Z]{{2}}\s+\d{{5}}(?:-\d{{4}})?\b"), "an address")
    take(re.compile(r"(?<![\w.])(?!127\.0\.0\.1|0\.0\.0\.0)(?:\d{1,3}\.){3}\d{1,3}(?![\w.])"), "a machine's address")
    take(re.compile(r"(?<![\w-])(?=[\w-]*\d)(?=[\w-]*[A-Za-z])(?=[\w-]*[A-Z])[\w-]{20,}(?![\w-])|(?<![\w.-])\d{10,}(?![\w-])"), "an id")
    take(_either(held.ids), "a record")
    # What is said in a sermon, a song or a service.
    if spans := _from_texts(done.text, held.texts):
        for start, end in reversed(spans):
            done.text = done.text[:start] + "[words of the church's own]" + done.text[end:]
        done.out["words of the church's own"] = len(spans)
    take(_either(held.church), "the church")
    if joined := [c for c in held.church if len(c) >= 8 and c.isalnum() and c.islower()]:  # as it stands in an address or an account: gracechapelmedia
        take(re.compile("|".join(rf"[\w-]*{re.escape(c)}[\w-]*" for c in joined), re.I), "the church")
    take(_either({*held.people, *(slugify(n) for n in held.people if " " in n)}), "a person")
    take(_either(held.titles), "a title")
    # One part of a name, with a capital. "Mark 4" and "John 3:16" are Scripture and no person.
    take(_either({p for p in held.parts}, ""), "a person", lambda m: m[0] if re.match(r"\s+\d", m.string[m.end():]) else "[a person]")
    for name in {_user(), platform.node()} - {""}:
        take(re.compile(rf"(?<![\w-]){re.escape(name)}(?![\w-])"), "this machine")

    ok = {" ".join(f.split()).casefold() for f in fine}

    def ask(words: str, why: str) -> None:
        words = " ".join(words.split())
        if words.casefold() not in ok and words not in [w for w, _ in done.unsure]:
            done.unsure.append((words, why))

    if alone := _either(held.alone, ""):
        for m in alone.finditer(done.text):
            ask(m[0], "stands in the church's name, or its place")
    for m in re.finditer(rf"\b{SAID_BY}\s+(?!\[)[A-Z][a-z]+", done.text):
        ask(m[0], "looks like somebody")
    if not code:
        for m in re.finditer(r"(?<![\w.\[/-])[A-Z][a-z]+(?:\s[A-Z]\.)?\s[A-Z][a-z]+\b(?![\w/-])", done.text):
            begins = re.search(r"(?:^|[.?!:\n*]\s*)$", done.text[:m.start()])
            if not _in_the_guides(m[0]) and not (begins and _in_the_guides(m[0].split()[0].lower()) and _in_the_guides(m[0].split()[-1])):
                ask(m[0], "may be somebody's name, or a place's")
        if not weakness:
            for m in WEAK.finditer(done.text):
                ask(m[0], "sounds like something that could be used against a church. If it could: uv run kit report security, which is private")
    return done


def _user() -> str:
    try:
        name = getpass.getuser()
    except (KeyError, OSError, ImportError):
        return ""
    return name if name not in ("root", "user", "app", "runner", "agent", "ubuntu") and len(name) > 2 else ""
