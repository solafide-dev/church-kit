"""Begin sermons from a podcast feed, through the provider `podcast`.

This is the sermon side: reading each episode of the feed as a sermon. Fetching the feed
is the provider's (`importing.list`), from the address in config/podcast.toml. If that
fails, the runner gives the agent a job: repair the way in, or fall back.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from kit import contracts, copies
from kit.details import https, parse_description, since_day

ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"


def _duration(value: str | None) -> int:
    if not value:
        return 0
    seconds = 0
    for part in value.split(":"):
        seconds = seconds * 60 + int(float(part))
    return seconds


def parse_feed(xml: bytes, timezone: str, place: str = "podcast", speaker: str = "") -> list[dict]:
    """Each episode of a feed as {"pieces": ..., "match": ...}, the way a tool that
    begins sermons hands them to the kit."""
    channel = ET.fromstring(xml).find("channel")
    tz = ZoneInfo(timezone)
    found = []
    for item in channel.iter("item"):
        enclosure = item.find("enclosure")
        if enclosure is None or not enclosure.get("url"):
            continue
        published = parsedate_to_datetime(item.findtext("pubDate"))
        image = item.find(f"{ITUNES}image")
        guid = (item.findtext("guid") or enclosure.get("url")).strip()
        described = parse_description(item.findtext("description") or "")
        entry = {"id": contracts.slug(place), "at": place, "kind": "audio", "id_there": guid, "file_url": https(enclosure.get("url")),
                 "duration": _duration(item.findtext(f"{ITUNES}duration")) or None}
        if link := https(item.findtext("link") or ""):
            entry["url"] = link
        if size := int(enclosure.get("length") or 0):
            entry["bytes"] = size
        picture = https(image.get("href")) if image is not None and image.get("href") else ""
        found.append({
            "match": {"place": place, "id": guid},
            "pieces": {
                "title": (item.findtext("title") or "").strip(),
                "date": published.astimezone(tz).date().isoformat(),
                "speaker": described["speaker"] or speaker,
                "passage": described["passage"],
                "description": described["description"],
                "picture": {"url": picture} if picture.startswith("https://") else None,
                "media": [{k: v for k, v in entry.items() if v is not None}],
                "posts": [{"at": place, "when": published.isoformat(), "media": entry["id"]}],
            },
        })
    return found


def _when(found: dict) -> float:
    return datetime.fromisoformat(found["pieces"]["posts"][0]["when"]).timestamp()


def start(job) -> list[dict]:
    settings, args = job.settings, job.args
    place = settings["place"]
    xml = Path(args["feed_file"]).read_bytes() if args.get("feed_file") else job.through()
    found = parse_feed(xml, job.church["church"]["timezone"], place, settings["speaker"])
    known = {f["match"]["id"] for f in found if any(copies.known_there(r, place, f["match"]["id"]) for r in job.records)}
    if since := since_day(settings["since"], "config/import-podcast.toml"):
        # What is already recorded is still refreshed; nothing older is begun.
        early = [f for f in found if f["match"]["id"] not in known and f["pieces"]["date"] < since]
        found = [f for f in found if f not in early]
        if early:
            job.log(f"{len(early)} left out: posted before {since}")
    limit = args.get("limit")
    if limit is not None:
        # Keep what is already recorded, and only the newest `limit` of the rest.
        new = sorted((f for f in found if f["match"]["id"] not in known), key=_when, reverse=True)
        keep = {f["match"]["id"] for f in new[: int(limit)]}
        found = [f for f in found if f["match"]["id"] in known or f["match"]["id"] in keep]
    # Oldest first, so two sermons with one title get the same ids on every run.
    return sorted(found, key=_when)
