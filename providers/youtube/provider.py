"""YouTube, read with yt-dlp: the way "yt-dlp", for the service "importing".

Listing a playlist or a channel is one cheap request. Then the details of each video
that is not already known are asked for, with a short pause between requests. A video
that is private, deleted, members-only, upcoming or still live is skipped, and tried
again on the next run.

YouTube blocks requests for a video's details, and downloads, from datacenter addresses
such as GitHub's: listing works there, the rest does not. This way needs a home or
office connection. It reads only what anyone could see, so there is nothing to sign in
to.

Posting to YouTube is not here: its ways in are instructions for the agent.
"""

from __future__ import annotations

import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

_PLAYLIST_ID = re.compile(r"^[A-Za-z0-9_-]{10,}$")
_GONE_TITLES = {"[Private video]", "[Deleted video]", "[Unavailable video]"}
_CHANNEL = re.compile(r"^(?:https?://)?(?:www\.|m\.)?youtube\.com/(@[^/?#]+|channel/[^/?#]+|c/[^/?#]+|user/[^/?#]+)(/[^?#]*)?", re.I)
_VIDEO = re.compile(r"^(?:https?://)?(?:youtu\.be/|(?:www\.|m\.)?youtube\.com/(?:live|shorts|embed)/)([A-Za-z0-9_-]{11})(?:[/?#].*)?$|^(?:https?://)?(?:www\.|m\.)?youtube\.com/watch\?([^#]+)", re.I)


LONGEST_UNVERIFIED = 15 * 60  # seconds: the longest video a channel that is not verified can put up


def cautions(need: str, settings: dict, confirmed: dict, needs: dict) -> list[str]:
    """What YouTube will refuse this sermon, said in the posting job before anything is
    uploaded. A channel that has not verified a phone number cannot put up a video longer
    than 15 minutes (YouTube takes the upload, then abandons it as "Video is too long")
    and cannot set a custom thumbnail."""
    if need != "posting.post" or confirmed.get("verified"):
        return []
    out = []
    length = float((needs.get("recording") or {}).get("duration") or 0)  # the video is the whole recording
    if length > LONGEST_UNVERIFIED:
        out.append(f"**Do not upload this sermon yet.** It is {length / 60:.0f} minutes long, and the church's channel is not "
                   "verified (config/youtube.toml does not say `verified = true` under [setup]). YouTube would take the upload "
                   "and then abandon it as \"Video is too long\", leaving a draft behind. Verifying is a code sent to the "
                   "church's phone, so it is a person's to do: in YouTube Studio, Settings, Channel, Feature eligibility. Tell the "
                   "church that (`churchkit tell`), leave this step waiting, and post it once they have. When the channel is "
                   "verified, write verified = true under [setup] in config/youtube.toml.")
    if needs.get("picture"):
        out.append("The channel is not verified, so YouTube refuses a custom thumbnail (\"To add custom thumbnails, verify "
                   "your phone number\"). Post without one: the video shows its own first frame, which is the sermon's "
                   "picture. Say so when you tell the church the sermon is up.")
    return out


def playlist_id(value: str) -> str:
    """The id from a playlist id or a playlist address, or "" if it is neither."""
    value = (value or "").strip()
    if "/" in value or "list=" in value:
        url = value if "://" in value else f"https://{value}"
        value = parse_qs(urlparse(url).query).get("list", [""])[0]
    return value if _PLAYLIST_ID.match(value) else ""


def one_video(value: str) -> str:
    """The id of a video from its address, or "" where it is not the address of one alone."""
    value = (value or "").strip()
    if "list=" in value or not (found := _VIDEO.match(value)):
        return ""
    return found[1] or parse_qs(found[2]).get("v", [""])[0]


def sources(value: str) -> list[str]:
    """The addresses to list for what the church imports from: a playlist, a channel's
    videos and its past live streams, or one video. [] when it is none of them."""
    value = (value or "").strip()
    if video_id := one_video(value):
        return [watch_url(video_id)]
    found = _CHANNEL.match(value)
    if found and "list=" not in value:
        base = f"https://www.youtube.com/{found.group(1)}"
        tab = (found.group(2) or "").strip("/").split("/")[0]
        return [f"{base}/{tab}"] if tab in ("videos", "streams", "live") else [f"{base}/videos", f"{base}/streams"]
    playlist = playlist_id(value)
    return [f"https://www.youtube.com/playlist?list={playlist}"] if playlist else []


def watch_url(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"


def skip_reason(info: dict) -> str:
    """Why a video (a listed entry or its full details) cannot be used yet, or "" if it can."""
    if not info.get("title") or info["title"] in _GONE_TITLES:
        return "unavailable"
    availability = info.get("availability")
    if availability == "private":
        return "private"
    if availability in ("premium_only", "subscriber_only"):
        return "members-only"
    if availability == "needs_auth":
        return "sign-in required"
    live = info.get("live_status")
    if live == "is_upcoming":
        return "upcoming"
    if live in ("is_live", "post_live"):
        return "live"
    return ""


def error_reason(message: str) -> str:
    """Sort a yt-dlp error into a skip reason. "blocked" means YouTube refused this address
    (a bot check or rate limit), so asking about more videos now is pointless."""
    m = message.lower()
    if "not a bot" in m or "sign in to confirm" in m or "try again later" in m or "429" in m:
        return "blocked"
    if "member" in m:
        return "members-only"
    if "private" in m:
        return "private"
    if "premiere" in m or "live event" in m or "will begin" in m or "scheduled" in m:
        return "upcoming"
    if "unavailable" in m or "removed" in m or "terminated" in m or "deleted" in m:
        return "unavailable"
    return "error"


def first_line(exc: BaseException) -> str:
    text = str(exc).strip()
    return text.splitlines()[0].removeprefix("ERROR: ") if text else repr(exc)


def video(info: dict) -> dict:
    """One video's details from yt-dlp, in the shape `importing.list` hands back."""
    stamp = info.get("release_timestamp") or info.get("timestamp")
    upload = info.get("upload_date") or ""
    return {
        "id": info["id"],
        "title": (info.get("title") or "").strip(),
        "url": watch_url(info["id"]),
        # When it went up (a stream's start), or only its day when YouTube gives no time.
        "published": datetime.fromtimestamp(stamp, timezone.utc).isoformat() if stamp else "",
        "day": f"{upload[:4]}-{upload[4:6]}-{upload[6:]}" if len(upload) == 8 else "",
        "description": info.get("description") or "",
        "duration": int(info.get("duration") or 0),
        "picture": f"https://i.ytimg.com/vi/{info['id']}/hqdefault.jpg",
    }


class _Log:
    """yt-dlp's messages: warnings are shown, errors are raised and reported by the caller."""

    def debug(self, msg: str) -> None:
        pass

    info = debug
    error = debug

    def warning(self, msg: str) -> None:
        print(f"yt-dlp: {msg.removeprefix('WARNING: ')}", file=sys.stderr, flush=True)


def ydl(**options):
    from kit import start

    start.need("yt_dlp")
    try:
        import yt_dlp
    except ImportError:
        raise SystemExit("yt-dlp, the program that reads YouTube, is not installed here. Run `churchkit fetch youtube`.") from None
    return yt_dlp.YoutubeDL({"quiet": True, "noprogress": True, "logger": _Log(), **options})


def listing(address: str) -> list[dict]:
    """The entries at one address (a playlist, or a channel's tab), without asking about
    each video. One video's own address needs no list."""
    if video_id := one_video(address):
        return [{"id": video_id, "title": video_id}]  # what it is called, and whether it can be had, is asked next
    with ydl(extract_flat="in_playlist") as reader:
        info = reader.extract_info(address, download=False)
    return [e for e in info.get("entries") or [] if e and e.get("id")]


def details(video_id: str) -> dict:
    with ydl(skip_download=True) as reader:
        return reader.extract_info(watch_url(video_id), download=False)


def yt_dlp_importing_list(settings: dict, skip=(), limit=None, log=print, one="", **_) -> dict:
    where = one or settings.get("import_from") or ""
    addresses = sources(where)
    if not addresses:
        raise SystemExit(f"{'--video' if one else 'config/youtube.toml: ' + repr('import_from')} is {where!r}, which is not a playlist, a channel or a video. "
                         "Write the playlist's address (or its id), the channel's, such as https://www.youtube.com/@church, or one video's.")
    from yt_dlp.utils import DownloadError

    entries, seen = [], set()
    for n, address in enumerate(addresses):
        try:
            found = listing(address)
        except DownloadError:
            if n == 0 or len(addresses) == 1:
                raise
            continue  # a channel with no past live streams has no such tab
        for entry in found:
            if entry["id"] not in seen:
                seen.add(entry["id"])
                entries.append(entry)
    skip = set(skip)
    todo, skipped = [], Counter()
    for entry in entries:
        if entry["id"] in skip:
            continue
        if reason := skip_reason(entry):
            skipped[reason] += 1
        else:
            todo.append(entry["id"])
    held = max(len(todo) - int(limit), 0) if limit is not None else 0
    todo = todo[: len(todo) - held]
    videos, left = [], 0
    for n, video_id in enumerate(todo):
        if n:
            time.sleep(float(settings.get("pause") or 0))
        try:
            info = details(video_id)
        except DownloadError as exc:
            if error_reason(str(exc)) == "blocked":
                left = len(todo) - n
                log(f"stopped: YouTube refused a request ({first_line(exc)}). {left} new videos are left "
                    "for the next run. This needs a home connection.")
                break
            skipped[error_reason(str(exc))] += 1
            continue
        if reason := skip_reason(info):
            skipped[reason] += 1
            continue
        videos.append(video(info))
    return {"listed": [e["id"] for e in entries], "videos": videos, "skipped": dict(skipped), "left": left, "held": held}


def yt_dlp_importing_fetch(settings: dict, url: str = "", want: str = "audio", height: int = 1080, folder: str = "", **_) -> str:
    wanted = f"bv*[height<={height}]+ba/b[height<={height}]/b" if want == "video" else "bestaudio/best"
    options = {"format": wanted, "outtmpl": str(Path(folder) / "recording.%(ext)s"), "retries": 3, "overwrites": True}
    if want == "video":
        options["merge_output_format"] = "mp4"
    # yt-dlp has an ffmpeg join picture and sound under this name. One that a stopped run left
    # behind may still be writing: with its file gone, it cannot write into this run's.
    for left in Path(folder).glob("recording.temp.*"):
        try:
            left.unlink()
        except OSError:
            raise SystemExit("An earlier download is still being put together. Run this step again in a few minutes.") from None
    with ydl(**options) as reader:
        info = reader.extract_info(url, download=True)
        downloads = info.get("requested_downloads") or [{}]
        return str(downloads[0].get("filepath") or reader.prepare_filename(info))


def yt_dlp_check(settings: dict) -> str:
    where = settings.get("import_from") or ""
    if not where:
        ydl()  # says so when yt-dlp is not installed
        return "yt-dlp is installed. Nothing to import from is set ('import_from'), so no list was read."
    addresses = sources(where)
    if not addresses:
        raise SystemExit(f"'import_from' is {where!r}, which is not a playlist, a channel or a video.")
    found = listing(addresses[0])
    return f"Read {where}: {len(found)} videos listed. Nothing was downloaded and nothing changed."
