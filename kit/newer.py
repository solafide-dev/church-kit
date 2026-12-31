"""Whether a newer version of the kit is out: one line from `churchkit next`, at most once
a day.

What leaves the machine is one request for the public list of the kit's versions, the same
that git makes, with nothing about the church in it. It is asked while `churchkit next` does its
own work, and is never in the way: with no network, or a slow one, nothing is said, and it
is asked again the next day. Nothing is ever updated by it. `look_for_updates = false` in
config/github.toml turns it off, and `hold = "0.8.0"` keeps a church at that version.
"""

from __future__ import annotations

import json
import threading
import time
import urllib.request
from datetime import datetime, timezone

from . import WORK, update, version

KEPT = WORK / "_kit" / "newer.json"
LONGEST = 1.0  # seconds `churchkit next` may take longer for it, once a day
PATIENCE = 5.0  # seconds the request itself may take, when `churchkit next` takes as long anyway


def _kept() -> dict:
    try:
        said = json.loads(KEPT.read_text(encoding="utf-8"))
        return said if isinstance(said, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _keep(said: dict) -> None:
    try:
        KEPT.parent.mkdir(parents=True, exist_ok=True)
        KEPT.write_text(json.dumps(said, indent=1) + "\n", encoding="utf-8")
    except OSError:
        pass


def _today() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _ask(source: str) -> list[str]:
    from .web import trust

    request = urllib.request.Request(f"{source.rstrip('/')}/info/refs?service=git-upload-pack", headers={"User-Agent": "church-kit"})
    with urllib.request.urlopen(request, timeout=PATIENCE, context=trust() if source.startswith("https:") else None) as answer:
        listing = answer.read(4_000_000).decode("utf-8", errors="replace")
    return sorted({found[1] for found in map(update.TAG.search, listing.splitlines()) if found}, key=update.order)


class Look:
    """Begin to ask, if it is time to. `line()` says what there is to say."""

    def __init__(self) -> None:
        self.began, self.asking = time.monotonic(), None
        if version._quiet():
            return
        settings = update._settings()
        self.source = update.upstream()
        if settings.get("look_for_updates", True) is False or not self.source.startswith(("https://", "http://")):
            return
        if _kept().get("asked") == _today():
            return
        _keep({**_kept(), "asked": _today()})  # whatever comes of it, not again today
        self.asking = threading.Thread(target=self._go, daemon=True)
        self.asking.start()

    def _go(self) -> None:
        try:
            found = _ask(self.source)
        except Exception:  # no network, a proxy, a page in place of the list: nothing to say
            return
        if found:
            _keep({"asked": _today(), "newest": found[-1], "versions": found})

    def line(self) -> str:
        if self.asking is None:
            return ""
        self.asking.join(max(0.0, LONGEST - (time.monotonic() - self.began)))
        return "" if self.asking.is_alive() else newer()


def newer() -> str:
    """One line when the kit's list, as it was last read, has a version this folder lacks."""
    now, hold = version.current(), update.held()
    there = [v for v in _kept().get("versions") or [] if update.order(v) > update.order(now) and (not hold or update.order(v) <= update.order(hold))]
    if not there:
        return ""
    newest = there[-1]
    return (f"ChurchKit {newest} is out; this church has {now}. `churchkit update` brings it in, when the church wants it "
            "(docs/updating.md).")
