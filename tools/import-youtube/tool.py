"""Begin sermons from YouTube, through the provider `youtube`.

This is the sermon side: which videos are new, which are from before `since`, and what
each video says about its sermon. Reading YouTube is the provider's (`importing.list`):
it lists the playlist or channel set in config/youtube.toml, and asks about each video
not already known. If that fails, the runner gives the agent a job: repair the way in,
or fall back.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone as dt_timezone
from zoneinfo import ZoneInfo

from kit import contracts, copies
from kit.bible import find_refs, written
from kit.details import parse_description, since_day


def found(video: dict, timezone: str, speaker: str = "", place: str = "youtube") -> dict:
    """One video, as the provider hands it back, as {"pieces": ..., "match": ...}."""
    tz = ZoneInfo(timezone)
    if video.get("published"):
        published = datetime.fromisoformat(video["published"]).astimezone(dt_timezone.utc)
        day = published.astimezone(tz).date()
    else:  # only a day; take it as midnight in the church's time zone
        day = datetime.strptime(video["day"], "%Y-%m-%d").date()
        published = datetime(day.year, day.month, day.day, tzinfo=tz).astimezone(dt_timezone.utc)
    title = video["title"].strip()
    described = parse_description(video.get("description") or "")
    passage = written(find_refs(title, strict=True)) or described["passage"]
    return {
        "match": {"place": place, "id": video["id"]},
        "pieces": {
            "title": title,
            "date": day.isoformat(),
            "speaker": described["speaker"] or speaker,
            "passage": passage,
            # A YouTube description is not the church's words about the sermon (links,
            # chapters, promotion), so it is not kept.
            "picture": {"url": video["picture"]} if video.get("picture") else None,
            "media": [{"id": contracts.slug(place), "at": "youtube", "kind": "video", "url": video["url"], "id_there": video["id"],
                       **({"duration": int(video["duration"])} if video.get("duration") else {})}],
            "posts": [{"at": place, "when": published.isoformat(), "media": contracts.slug(place)}],
        },
    }


def start(job) -> list[dict]:
    """A record for each video that has none yet. Videos already recorded cost no
    request and are left as they are."""
    settings = job.settings
    place = settings["place"]
    known = {m.get("id_there") for r in job.records for m in copies.media(r) if place in (m["id"], m["at"])}
    since = since_day(settings["since"], "config/import-youtube.toml")
    # A video's day is only known once it has been asked about. The ones found to be
    # from before 'since' are noted on this machine, so each is asked about only once.
    note = job.folder / "before-since.json"
    early: set[str] = set()
    if since and note.exists():
        kept = json.loads(note.read_text(encoding="utf-8"))
        early = set(kept["ids"]) if kept.get("since") == since else set()
    one = {"one": str(job.args["video"])} if job.args.get("video") else {}
    handed = job.through(skip=sorted((known | early) - {None}), limit=job.args.get("limit"), **one)
    listed = handed["listed"]
    skipped = dict(handed.get("skipped") or {})
    if before := len(early & set(listed)):
        skipped[f"posted before {since}"] = before
    out = []
    for video in handed["videos"]:
        item = found(video, job.church["church"]["timezone"], settings["speaker"], place)
        if since and item["pieces"]["date"] < since:
            early.add(video["id"])
            skipped[f"posted before {since}"] = skipped.get(f"posted before {since}", 0) + 1
            continue
        out.append(item)
    if since:
        note.write_text(json.dumps({"since": since, "ids": sorted(early)}), encoding="utf-8")
    why = ", ".join(f"{count} {reason}" for reason, count in sorted(skipped.items(), key=lambda kv: -kv[1]))
    left, held = handed.get("left", 0), handed.get("held", 0)
    job.log(
        f"{len(listed)} there: {len(known & set(listed))} known, {len(out)} new, "
        f"{sum(skipped.values())} skipped{f' ({why})' if why else ''}"
        f"{f', {left} not fetched yet' if left else ''}{f', {held} left for later (limit)' if held else ''}"
    )
    return sorted(out, key=lambda f: f["pieces"]["posts"][0]["when"])
