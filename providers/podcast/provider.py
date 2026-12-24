"""A podcast's feed: a public address, fetched as it is, and the audio files it lists."""

from __future__ import annotations

import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from kit.media import AGENT, download
from kit.web import trust


def _web(address: str, what: str) -> str:
    if not address.startswith("https://") and not address.startswith("http://"):
        raise SystemExit(f"{what} is {address!r}. It should be a web address, beginning https://.")
    return address


def feed_importing_list(settings: dict, **_) -> bytes:
    feed = _web(settings.get("feed") or "", "The feed's address (`feed` in config/podcast.toml)")
    request = urllib.request.Request(feed, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=60, context=trust()) as resp:
        return resp.read()


def feed_importing_fetch(settings: dict, url: str = "", folder: str = "", **_) -> str:
    ending = Path(urlparse(_web(url, "The episode's audio address")).path).suffix.lower()
    file = Path(folder) / f"recording{ending if 2 <= len(ending) <= 5 else '.mp3'}"
    download(url, file)
    return str(file)


def feed_check(settings: dict) -> str:
    if not settings.get("feed"):
        return "A feed is public: there is nothing to sign in to. No feed's address is set (`feed`), so none was read."
    return f"Read the feed: {len(feed_importing_list(settings)):,} bytes. Nothing changed."
