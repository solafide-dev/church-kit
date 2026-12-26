"""What the website that was made holds, and what of it is live.

Saved is not live: a sermon is saved in the church's own repository, and its page is live
once a website made from it has been sent and is being served. Every website the kit makes
carries `made.json`: which kit made it, when, and for each sermon a few letters that change
when its page would (`as`), and since when it has been there like that (`since`). `kit show`
asks the website itself for it.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import subprocess
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from . import CONFIG, DATA, DIST, ROOT, records, tools, version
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
    files += [p for folder in (ROOT / "design" / "website", ROOT / "branding", here) if folder.is_dir() for p in sorted(folder.rglob("*")) if p.is_file() and p.suffix not in (".pyc", ".md")]
    out = hashlib.sha256()
    for path in files:
        if path.is_file():
            out.update(path.name.encode("utf-8") + b"\0" + path.read_bytes())
    return out.hexdigest()[:12]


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
    if said.get("of") != around():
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


def too_early(before: str, after: str) -> str:
    """Why the old address is not to lead on yet, or "": it does not so far, and the pages are
    not where it would lead. Once it does, a website that is away for an hour stops nothing. Where
    the church's own website does not let this machine ask, that is no reason either."""
    was, now = _read(before), _read(after)
    if not now.get("moved") or was.get("moved") and was.get("inside_at") == now["inside_at"] or has_pages(now["inside_at"])[0] is not False:
        return ""
    up = still_up(was)
    return (f"`moved` is true, and the church's own website has no sermon pages at {now['inside_at']}: every old link would lead to a page that is not there. Nothing was sent, and "
            "what is at the old address stays as it was" + (f", with what is not to be shown any more: {', '.join(up)}" if up else "") + ". Write `moved = false` in config/make-website.toml and save. When the church's own website "
            "has been built with the pages, and they answer there, turn it on again (tools/make-website/docs/inside.md).")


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
            "Look at what is missing: `uv run kit check`. If it is meant to be so: uv run kit send website --fewer "
            "(or, where GitHub sends it: the repository's page on GitHub, Actions, \"Make the website and send it\", Run workflow, and tick the box).")


def mark(folder: Path, base: str) -> None:
    """Write what the website in this folder was made from into it."""
    commit = subprocess.run(["git", "rev-parse", "--short=10", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    said = {"base": base, "kit": version.current(), "at": records.now(), "from": commit.stdout.strip() if commit.returncode == 0 else "",
            "of": around(), "sermons": _now()}
    if (folder / INSIDE).is_dir():
        said["form"] = json.loads((folder / INSIDE / "site.json").read_text(encoding="utf-8"))["form"]
        said["inside"] = _as_it_is(folder / INSIDE)
        said["inside_at"] = in_the_churchs_own()
        if _site().get("moved"):
            said["moved"] = True
    for name in marks(folder):
        (folder / name).write_text(json.dumps(said, indent=1) + "\n", encoding="utf-8", newline="\n")


def marks(folder: Path) -> list[str]:
    """Every place in this folder that says what was made: its top, and the pages for the
    church's own website, which serves it so that it can be asked what it has."""
    return [MADE, *([ITS_COPY] if (folder / INSIDE).is_dir() else [])]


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
        return "The website has not been made yet, so there is nothing to send. Run `uv run kit make website` first."
    base = tools.module(tools.get(WEBSITE)).base_of(str(_site().get("url") or ""))
    if said.get("base") != base:
        return (f"The website in {folder.name}/ was made to be looked at under {said.get('base')}, and it is served under {base} "
                "(`url` in config/make-website.toml), so its links would lead nowhere. Run `uv run kit make website` again, without --base.")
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


def ask(url: str) -> str:
    """What a page of a live website says."""
    from .web import trust

    request = urllib.request.Request(url, headers={"User-Agent": "church-kit", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(request, timeout=6, context=trust() if url.startswith("https:") else None) as answer:
        return answer.read().decode("utf-8", errors="replace")


def serves(url: str) -> bool | None:
    """Whether one of the pages without a frame is at an address of the church's own website, or
    None when that cannot be told. A website may answer every address with a page of its own."""
    try:
        return 'class="ck ck-' in ask(url)
    except urllib.error.HTTPError as err:
        return False if err.code in (404, 410) else None
    except (OSError, ValueError, http.client.HTTPException):
        return None


def has_pages(url: str) -> tuple[bool | None, dict | None]:
    """Whether the church's own website has the sermon pages at this address, or None when that
    cannot be told; and what it says that it has."""
    held = there(url)[0]
    return (True if held else serves(f"{url}/")), held


def not_taken_down(url: str) -> list[str]:
    """The sermons a person has said are not to be shown whose page the church's own website serves all
    the same, by name. It may have the newest pages and still keep an old one, where its build only adds."""
    hidden = [r for r in records.every() if records.hidden(r)]
    with ThreadPoolExecutor(4) as asking:
        up = list(asking.map(lambda r: serves(f"{url}/sermon/{r['id']}/"), hidden))
    return [r.get("title") or r["id"] for r, there in zip(hidden, up) if there]


def there(url: str = "") -> tuple[dict | None, str]:
    """What the live website holds, asked of the website; or None, and why it is not known."""
    url = url or address()
    try:
        held = _read(ask(f"{url}/{MADE}"))
        return held or None, (f"what came from {url}/{MADE} is not what the kit writes there. A network that lets only some addresses through may have "
                              "answered in its place")
    except urllib.error.HTTPError as err:
        if err.code in (404, 410) and url == in_the_churchs_own():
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
    website to ask. While the pages are in two places, both are asked."""
    url, own = address(), in_the_churchs_own()
    if not url or url == "https://sermons.example.org":
        return ""
    held, why = there(url)
    line = _said_of(record, url, held, why)
    if own and own != url:
        line += f"\n    in the church's own website: {_said_of(record, own, *there(own))}"
    for gone in (held or {}).get("left") or []:  # the pages were there once, and may be still
        if gone != own and serves(f"{gone}/sermon/{record['id']}/"):
            line += f"\n    in the church's own website, which is to have no sermon pages any more: yes, at {gone}/sermon/{record['id']}/. Take them out of that website"
    return line


KEPT = "That website was built with the newest pages, and kept an old one: its build has to empty its folder of sermon pages first (tools/make-website/docs/form.md)"


def _next(url: str) -> str:
    return "the website is next made and sent" + (", and the church's own website is built again" if url == in_the_churchs_own() else "")


def _said_of(record: dict, url: str, held: dict | None, why: str) -> str:
    if held is None:
        return f"not known: {why}"
    about, public = held["sermons"].get(record["id"]), records.is_public(record)
    if not about and not public and url == in_the_churchs_own() and serves(f"{url}/sermon/{record['id']}/"):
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
