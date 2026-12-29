"""What the website that was made holds, and what of it is live.

Saved is not live: a sermon is saved in the church's own repository, and its page is live
once a website made from it has been sent and is being served. Every website the kit makes
carries `made.json`: which kit made it, when, and for each sermon a few letters that change
when its page would (`as`), and since when it has been there like that (`since`). `churchkit show`
asks the website itself for it.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import re
import subprocess
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from . import CONFIG, DATA, DIST, ROOT, private, records, tools, version
from .settings import settings

MADE = "made.json"
INSIDE = "inside"  # the pages without a frame, for the church's own website
ITS_COPY = f"{INSIDE}/files/{MADE}"  # which that website serves
WEBSITE = "make-website"


ITS_SEARCH = f"{INSIDE}/files/pagefind/"


def _site() -> dict:
    return tools.settings_for(tools.get(WEBSITE))


def _pieces() -> list[str]:
    tool = tools.get(WEBSITE)
    own = [str(b.get("piece")) for b in _site().get("blocks") or [] if isinstance(b, dict)]
    return list(dict.fromkeys((*tool.reads, *own)))


def _shows(record: dict, piece: str):
    """What the page shows of one piece."""
    from .flows import digest

    if piece == "media":  # never one the church keeps to itself
        return [copy for copy in record.get("media") or [] if copy.get("play") is not False]
    if piece == "transcript":  # and which copy its times are counted on
        return [digest(record, piece), (record.get("transcript") or {}).get("timed_on")]
    return digest(record, piece)


def page(record: dict) -> str:
    """A few letters that change when the sermon's page would."""
    held = {piece: _shows(record, piece) for piece in _pieces()}
    if record.get("note"):  # the line under the transcript
        held["note"] = record["note"]
    return hashlib.sha256(json.dumps(held, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]


def around() -> str:
    """A few letters that change when something the whole website is made from does: the
    church's settings and look, its topics, and the kit's own part."""
    here = Path(__file__).resolve().parent.parent / "tools" / WEBSITE
    files = [ROOT / "church.toml", ROOT / "design" / "design.toml", CONFIG / f"{WEBSITE}.toml", DATA / "topics.json"]
    own = settings()["branding"].get("templates")  # the church's page templates, which may be in any folder of its own
    folders = dict.fromkeys(f.resolve() for f in (ROOT / "design" / "website", ROOT / "branding", here, *([ROOT / own] if own else [])))
    files += [p for folder in folders if folder.is_dir() for p in sorted(folder.rglob("*")) if p.is_file() and p.suffix not in (".pyc", ".md")]
    out = hashlib.sha256()
    for path in files:
        if path.is_file():
            out.update(path.name.encode("utf-8") + b"\0" + path.read_bytes())
    return out.hexdigest()[:12]


def not_saved() -> list[str]:
    """The folders that the website is made from and `churchkit save` leaves out, so that GitHub makes it without them."""
    from . import providers, update

    look = settings()["branding"]
    try:
        paths = [str(p).strip("/") for p in providers.settings_for(providers.get("github")).get("paths") or []]
    except Exception:
        return []
    out = []
    for key in ("templates", "assets"):
        where = str(look.get(key) or "").strip("/").removeprefix("./")
        saved = any(p in ("", ".") or where == p or where.startswith(f"{p}/") for p in paths)
        if where and not saved and not update.of_the_kit(f"{where}/") and (ROOT / where).is_dir():
            out.append(f"the website's `{key}` are in {where}/ (design/design.toml), and that folder is not saved with the church's work, so the website that GitHub makes is without them. "
                       f"Move it to design/website/{key if key == 'templates' else ''} and name that, or add {where!r} to `paths` in config/github.toml.")
    return out


def _now() -> dict:
    return {r["id"]: {"as": page(r)} for r in records.every() if records.is_public(r)}


def _held(folder: Path) -> dict:
    return _read((folder / MADE).read_text(encoding="utf-8")) if (folder / MADE).is_file() else {}


def stale(folder: Path, but: list[str] = ()) -> str:
    """What has changed since the website in this folder was made, in words, or "". `but`
    names sermons whose coming on it is no news."""
    said, now = _held(folder), _now()
    was = said.get("sermons", {})
    titles = {r["id"]: r.get("title") or r["id"] for r in records.every()}
    named = lambda ids: ", ".join(titles.get(i, i) for i in ids[:3]) + (f" and {len(ids) - 3} more" if len(ids) > 3 else "")
    told = [f"{what}: {named(ids)}" for what, ids in (
        ("on it now", [i for i in now if i not in was and i not in but]), ("off it now", [i for i in was if i not in now]),
        ("changed", [i for i in now if i in was and was[i].get("as") != now[i]["as"]])) if ids]
    if said.get("of") != around() or bool(said.get("moved")) != bool(_site().get("moved")):  # the latter after a refused move that was cut off
        told.append("its settings or its look")
    return "; ".join(told)


def made(folder: Path = DIST) -> str:
    """A few letters that change when the website that was made does; "" where none is here."""
    said = _held(folder)
    held = [said.get("of"), {name: about.get("as") for name, about in said.get("sermons", {}).items()}]
    return hashlib.sha256(json.dumps(held, sort_keys=True).encode("utf-8")).hexdigest()[:10] if said else ""


def left(folder: Path = DIST) -> list[str]:
    """Where the pages were in the church's own website, and still may be, when the website in this folder was sent."""
    return [str(url) for url in _held(folder).get("left") or []]


class TooEarly(private.NotSaved):
    """The old address is not to lead on yet, and why."""


def too_early(before: str, after: str) -> None:
    """Stops where the old address does not lead on so far, and it is not known that the pages are
    where it would lead. Once it does, a website that is away for an hour stops nothing. A person
    who has looked can say so where the church's own website does not let this machine ask."""
    was, now = _read(before), _read(after)
    if not now.get("moved") or was.get("moved") and was.get("inside_at") == now["inside_at"]:
        return
    own = now["inside_at"]
    has, held, why = has_pages(own)
    if held and not (has := serves(own)):  # the rest may be there, and an old redirect be left on the first page
        why = "the rest answers there, but the first page itself " + ("is another page, or leads to another place" if has is False else "could not be asked")
    if has or has is None and str(_site().get("looked") or "").rstrip("/") == own:
        return
    raise TooEarly((f"`moved` is true, and there are no sermon pages at {own} ({why}). Every old link would lead to a page that is not there." if has is False else
                    f"`moved` is true, and whether the sermon pages are at {own} could not be asked ({why}). Look at that very address in a browser. If the sermons are there, with the menu of the church's own website, "
                    f"write `looked = \"{own}\"` beside `moved` in config/make-website.toml and save.")
                   + " Until the pages are there, write `moved = false`, or every run ends like this one (tools/make-website/docs/inside.md, \"Move\").")


def pages_made(folder: Path = DIST) -> str:
    """The letters of the pages that were made for the church's own website."""
    return str(_held(folder).get("inside") or "")


def fewer(before: str, after: str) -> str:
    """Why this website is not to be sent over the one that is there, or "": it has no
    sermons, or fewer than half, which is more often a mistake than meant."""
    was, now = (len(_read(text).get("sermons", {})) for text in (before, after))
    if not was or now and (was - now < 3 or now * 2 >= was):
        return ""
    return (f"The website to be sent has {now or 'no'} sermon{'' if now == 1 else 's'}, and the one that is there has {was}, so nothing was sent. "
            "Look at what is missing: `churchkit check`. If it is meant to be so: churchkit send website --fewer "
            "(or, where GitHub sends it: the repository's page on GitHub, Actions, \"Make the website and send it\", Run workflow, and tick the box).")


def mark(folder: Path, base: str, moved: bool = False) -> None:
    """Write what the website in this folder was made from into it."""
    commit = subprocess.run(["git", "rev-parse", "--short=10", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    said = {"base": base, "kit": version.current(), "at": records.now(), "from": commit.stdout.strip() if commit.returncode == 0 else "",
            "of": around(), "sermons": _now()}
    if (folder / INSIDE).is_dir():
        said["form"] = json.loads((folder / INSIDE / "site.json").read_text(encoding="utf-8"))["form"]
        said["inside"] = _as_it_is(folder / INSIDE)
        said["inside_at"] = in_the_churchs_own()
        if moved:
            said["moved"] = True
    for name, text in marked(folder, (json.dumps(said, indent=1) + "\n").encode("utf-8")).items():
        (folder / name).write_bytes(text)


def marks(folder: Path) -> list[str]:
    """Every place in this folder that says what was made: its top, and the pages for the
    church's own website, which serves it so that it can be asked what it has."""
    return [MADE, *([ITS_COPY] if (folder / INSIDE).is_dir() else [])]


def marked(folder: Path, said: bytes) -> dict[str, bytes]:
    """What each of those places says. The one for the church's own website says that it is that one, so
    that the old website is not taken for it where the new address leads there."""
    own = (json.dumps({"for": INSIDE, **json.loads(said)}, indent=1) + "\n").encode("utf-8")
    return {name: own if name == ITS_COPY else said for name in marks(folder)}


def _as_it_is(folder: Path) -> str:
    """A few letters that change when anything of the pages for the church's own website does. Not
    the search index, whose files have other names each time, though it finds the same."""
    out = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        name = path.relative_to(folder).as_posix()
        if not f"{INSIDE}/{name}".startswith(ITS_SEARCH) and path.name != MADE:
            out.update(name.encode("utf-8") + b"\0" + path.read_bytes())
    return out.hexdigest()[:12]


def _read(text: str) -> dict:
    try:
        said = json.loads(text)
    except ValueError:
        return {}
    return said if isinstance(said, dict) and isinstance(said.get("sermons"), dict) else {}


def unfit(folder: Path) -> str:
    """Why what is in this folder is not to be sent as the website, or ""."""
    said = _read((folder / MADE).read_text(encoding="utf-8")) if (folder / MADE).is_file() else {}
    if not said:
        return "The website has not been made yet, so there is nothing to send. Run `churchkit make website` first."
    base = tools.module(tools.get(WEBSITE)).base_of(str(_site().get("url") or ""))
    if said.get("base") != base:
        return (f"The website in {folder.name}/ was made to be looked at under {said.get('base')}, and it is served under {base} "
                "(`url` in config/make-website.toml), so its links would lead nowhere. Run `churchkit make website` again, without --base.")
    return ""


def carried_on(folder: Path, before: str) -> bytes:
    """`made.json` for sending: each page that is there already as it is now keeps the time
    it has been there since."""
    said = _read((folder / MADE).read_text(encoding="utf-8"))
    old, now = _read(before).get("sermons", {}), records.now()
    for name, about in said.get("sermons", {}).items():
        was = old.get(name) or {}
        about["since"] = was["since"] if was.get("as") == about["as"] and was.get("since") else now
    # Where the pages were in the church's own website and are not to be any more, the address is
    # kept until they are gone from there: nothing else would remember to look.
    held, noted = _read(before), said.pop("left", None)
    left = [url for url in dict.fromkeys([str(held.get("inside_at") or ""), *(held.get("left") or [])]) if url and url != said.get("inside_at") and has_pages(url)[0] is not False]
    if left:
        said["left"] = left
    if left or noted:
        (folder / MADE).write_text(json.dumps(said, indent=1) + "\n", encoding="utf-8", newline="\n")
    return (json.dumps(said, indent=1) + "\n").encode("utf-8")


def same(before: str, after: str) -> bool:
    """Whether two websites hold the same sermons, as they were."""
    one, other = ({name: about.get("as") for name, about in _read(text).get("sermons", {}).items()} for text in (before, after))
    return one == other


def own_address(url: str) -> str:
    """The church's own address for the website ("sermons.example.org"), or "" for one of GitHub's."""
    host = (urlsplit(url).hostname or "").lower()
    return "" if host.endswith(".github.io") or "." not in host else host


def in_the_churchs_own() -> str:
    """The address of the sermon pages in the church's own website, or "" where they are not to be there."""
    return str(_site().get("inside") or "").rstrip("/")


def address() -> str:
    """Where people find the sermons: the website by itself, until they have moved."""
    site = _site()
    return (in_the_churchs_own() if site.get("moved") else "") or str(site.get("url") or "").rstrip("/")


class Elsewhere(Exception):
    """An answer that came from another place than the one that was asked."""

    def __init__(self, to: str):
        self.to = to
        super().__init__(to)


PATIENCE = 6.0  # seconds for one answer to begin
WHOLE = 12.0  # and for all of it to come
ALTOGETHER = 45.0  # for all the sermons that were taken down
MOST = 8_000_000  # no page is longer


def _same_place(asked: str, came: str) -> bool:
    """Whether an answer is from the address that was asked, whatever led there: a website may lead on
    to its name with www or without, to https, to a slash at the end."""
    def place(url: str) -> tuple:
        parts = urlsplit(url)
        host = (parts.hostname or "").removeprefix("www.").rstrip(".")
        return host, parts.port or {"http": 80, "https": 443}.get(parts.scheme), parts.path.removesuffix("index.html").rstrip("/")

    one, other = place(asked), place(came)
    if urlsplit(asked).scheme != urlsplit(came).scheme and {one[1], other[1]} == {80, 443}:
        other = (other[0], one[1], other[2])
    return one == other


def _by_itself(url: str) -> bool:
    """Whether this is an address of the website that stands by itself. That one may lead where it
    likes: GitHub leads from its own address for it to the church's."""
    old = str(_site().get("url") or "").rstrip("/")
    return bool(old) and f"{url}/".startswith(f"{old}/")


def ask(url: str) -> str:
    """What a page of a live website says. Of the church's own website only an answer from the address
    itself counts: `yourchurch.org/sermons` may lead to the old website, which has sermons too."""
    from .web import trust

    request = urllib.request.Request(url, headers={"User-Agent": "church-kit", "Cache-Control": "no-cache"})
    end, text = time.monotonic() + WHOLE, b""
    with urllib.request.urlopen(request, timeout=PATIENCE, context=trust() if url.startswith("https:") else None) as answer:
        if not _by_itself(url) and not _same_place(url, answer.geturl()):
            raise Elsewhere(answer.geturl())
        while len(text) < MOST and (more := answer.read1(65536)):
            text += more
            if time.monotonic() > end:
                raise TimeoutError("it did not end")
    return text.decode("utf-8", errors="replace")


def serves(url: str, page: str = "/") -> bool | None:
    """Whether one of the pages without a frame is at its address in the church's own website, or None
    when that cannot be told. It is known by what it says it is: a website may answer every
    address with some page of its own, or with its page of sermons."""
    try:
        return bool(re.search(rf"""data-ck-page=["']?{re.escape(page)}(?=["'\s>])""", ask(url + page)))
    except Elsewhere:
        return False
    except urllib.error.HTTPError as err:
        return False if err.code in (404, 410) or 300 <= err.code < 400 else None  # one that leads round in a ring has no page
    except (OSError, ValueError, http.client.HTTPException):
        return None


def has_pages(url: str) -> tuple[bool | None, dict | None, str]:
    """Whether the church's own website has the sermon pages at this address, or None when that
    cannot be told; what it says that it has; and why that is not known."""
    held, why = there(url)
    return (True if held else serves(url)), held, why


def not_taken_down(url: str) -> tuple[list[str], list[str]]:
    """The sermons a person has said are not to be shown, by name: those whose page the church's own website
    serves all the same, and those it could not be asked about in the time there is. It may have the newest
    pages and still keep an old one, where its build only adds."""
    hidden = [r for r in reversed(records.every()) if records.hidden(r)]
    asking = ThreadPoolExecutor(8)
    asked = [asking.submit(serves, url, f"/sermon/{r['id']}/") for r in hidden]
    wait(asked, timeout=ALTOGETHER)
    asking.shutdown(wait=False, cancel_futures=True)
    said = [one.result() if one.done() and not one.cancelled() else None for one in asked]
    named = lambda what: [r.get("title") or r["id"] for r, there in zip(hidden, said) if there is what]
    return named(True), named(None)


def there(url: str = "") -> tuple[dict | None, str]:
    """What the live website holds, asked of the website; or None, and why it is not known."""
    url = url or address()
    try:
        held = _read(ask(f"{url}/{MADE}"))
        if held and not _by_itself(url) and held.get("for") != INSIDE:
            return None, f"what is at {url}/{MADE} is from the sermon website that stands by itself, and not from these pages"
        return held or None, (f"what came from {url}/{MADE} is not what the kit writes there. A network that lets only some addresses through may have "
                              "answered in its place")
    except Elsewhere as led:
        return None, f"{url}/{MADE} leads to {led.to}, which is another place"
    except urllib.error.HTTPError as err:
        if err.code in (404, 410) and not _by_itself(url):
            return None, f"{url} has no {MADE}. The church's own website has not been built with the sermon pages yet, or leaves that file out"
        if err.code in (404, 410):
            return None, f"{url} has no {MADE} (the website may not be there yet, or was made by a kit older than 0.8)"
        return None, f"{url} answered {err.code} to this machine, which may not be let through to it"
    except (OSError, ValueError, http.client.HTTPException) as err:
        return None, (f"{url} could not be reached from this machine ({getattr(err, 'reason', None) or err}). That says nothing about the page: look at it in "
                      "a browser. An agent's machine may have to be allowed to reach that address")


def still_up(held: dict | None) -> list[str]:
    """The sermons that a website still has and is not to have any more, by name."""
    now = _now()
    titles = {r["id"]: r.get("title") or r["id"] for r in records.every()}
    return [titles.get(name, name) for name in (held or {}).get("sermons", {}) if name not in now]


def said(record: dict) -> str:
    """Whether a sermon's page is live, and since when, in a line; "" where there is no
    website to ask. Where the pages are in two places, or were to have moved, both are asked."""
    old, own = str(_site().get("url") or "").rstrip("/"), in_the_churchs_own()
    if not old or old == "https://sermons.example.org":
        return ""
    held, why = there(old)
    lines = []
    if own:
        has, there_now, reason = has_pages(own)
        lines.append("in the church's own website: " + (f"no. There are no sermon pages there now: {reason}" if has is False else _said_of(record, own, there_now, reason)))
    if not (held or {}).get("moved"):
        waits = own and held and _site().get("moved")
        lines.insert(0, ("at the old address, which does not lead on yet though `moved` is true: " if waits else "at the old address: " if own and _site().get("moved") else "") + _said_of(record, old, held, why))
    for gone in (held or {}).get("left") or []:  # the pages were there once, and may be still
        if gone != own and serves(gone, f"/sermon/{record['id']}/"):
            lines.append(f"in the church's own website, which is to have no sermon pages any more: yes, at {gone}/sermon/{record['id']}/. Take them out of that website")
    return "\n    ".join(lines)


KEPT = "That website was built with the newest pages, and kept an old one: its build has to empty its folder of sermon pages first (tools/make-website/docs/form.md)"


def _next(url: str) -> str:
    return "the website is next made and sent" + (", and the church's own website is built again" if url == in_the_churchs_own() else "")


def _said_of(record: dict, url: str, held: dict | None, why: str) -> str:
    if held is None:
        return f"not known: {why}"
    about, public = held["sermons"].get(record["id"]), records.is_public(record)
    if not about and not public and url == in_the_churchs_own() and serves(url, f"/sermon/{record['id']}/"):
        return f"yes, though it is not to be. {KEPT}"
    if not about:
        return f"not yet. It goes live when {_next(url)}" if public else "no"
    since = str(about.get("since") or held.get("at") or "")
    try:
        at = datetime.fromisoformat(since).astimezone(ZoneInfo(settings()["church"]["timezone"]))
        since = f"{at:%Y-%m-%d} at {at:%H:%M}"
    except ValueError:
        pass
    if not public:
        return f"yes, since {since}, until {_next(url)}: it is to come off"
    if about.get("as") != page(record):
        return f"yes, as it was on {since}. What changed since is not live until {_next(url)}"
    return f"yes, as it is now, since {since}"
