"""Facebook: putting a sermon's video, or a clip of one, up on the church's Page with a Page token.

The way "token" posts through Meta's Graph API. A sermon is a full-length widescreen video: it goes
to the Page's videos in parts, Facebook processes it, and the post's address comes back.
Facebook may still show it among the Page's Reels. A clip goes up in the same way, with its cover:
Facebook makes a Reel of it. Only a clip whose sermon is marked as made by AI goes the way
Meta has for Reels alone, because the label for that can be given nowhere else; its file goes to another
address, which a token in a secure store may not be allowed to reach.

The token is never printed, and never written anywhere by this code.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from kit.providers import MayYetCome
from kit.web import NoRedirect, trust

GRAPH = "https://graph.facebook.com/v27.0"
HOSTS = ["graph.facebook.com", "graph-video.facebook.com", "rupload.facebook.com"]
PART = 8 * 1024 * 1024  # how much of the video goes in one request
WAIT = 15  # seconds between looks at a video Facebook is still processing
PATIENCE = 30 * 60  # how long processing is waited for
LONG_ENOUGH = 60 * 60  # after this a post that is not out, and whose last request is refused, is given up
REEL = (3, 90)  # seconds, least and most, that Meta takes as a Reel from a program
REEL_SMALLEST = (540, 960)


class Failed(SystemExit):
    """Facebook refused, or could not be reached. `status` is its HTTP answer (None when
    it was not reached); `said` what it sent back."""

    def __init__(self, message: str, status: int | None = None, said: str = ""):
        super().__init__(message)
        self.status, self.said = status, said

    def passing(self) -> bool:
        """A failure that goes by: the connection dropped, Facebook was busy, or the video
        just uploaded cannot be read yet (code 100, subcode 33)."""
        if self.status is None or self.status >= 500:
            return True
        return self.status == 400 and '"error_subcode":33' in self.said.replace(" ", "")

    def refused(self) -> bool:
        """A plain no: Facebook read the request and did not do it. Not so when it did not answer,
        was busy, or says itself that the trouble goes by (its codes 1 and 2)."""
        if self.passing() or self.status == 408 or not 400 <= (self.status or 0) < 500:
            return False
        said = self.said.replace(" ", "")
        return '"is_transient":true' not in said and not re.search(r'"code":[12]\b', said)


@contextmanager
def asking(what: str):
    """Name the request that failed, in front of what Facebook said of it."""
    try:
        yield
    except Failed as failure:
        raise Failed(f"The request that failed: {what}. {failure}", failure.status, failure.said) from None


def page_id(settings: dict) -> str:
    found = str(settings.get("page_id") or "").strip()
    if not found.isdigit():
        raise SystemExit("The Page's id is not set. Write page_id = \"...\" in config/facebook.toml: it is the long number "
                         "in the Page's own address, or under About, then Page transparency.")
    return found


def authorise(request: urllib.request.Request, settings: dict) -> None:
    """Put the Page's token on a request: FACEBOOK_PAGE_TOKEN on this machine, or the one
    named in `credential` in an agent's own secure store."""
    from kit import credentials

    credentials.authorise(request, settings, provider="facebook", key_name="FACEBOOK_PAGE_TOKEN", hosts=HOSTS, missing=(
        "There is no Page token. Set FACEBOOK_PAGE_TOKEN in this machine's .env or environment (docs/providers/facebook.md says how "
        "to make one), or, on an agent with a secure store of its own, name the stored token as 'credential' in config/facebook.toml."))
    held = request.get_header("Authorization") or ""
    if (request.host or "").startswith("rupload.") and held.startswith("Bearer "):  # where a Reel's file goes asks for it in these words
        request.add_header("Authorization", f"OAuth {held.removeprefix('Bearer ')}")


def send(settings: dict, request: urllib.request.Request) -> dict:
    """One request to Facebook, with the token on it."""
    authorise(request, settings)
    opener = urllib.request.build_opener(NoRedirect("Facebook", HOSTS), urllib.request.HTTPSHandler(context=trust()))
    try:
        with opener.open(request, timeout=600) as answer:
            return json.loads(answer.read().decode() or "{}")
    except urllib.error.HTTPError as err:
        said = err.read().decode(errors="replace")[:400]
        hint = {400: " If it speaks of the session or the token, the token has run out or was withdrawn: make it again. If it says the "
                     "object does not exist, page_id may be the number in the Page's address: use the id Business settings show.",
                401: " The token was refused: it has run out or was withdrawn.",
                403: " The token may not do this: it needs pages_manage_posts and pages_read_engagement for this Page."}.get(err.code, "")
        if (request.host or "").startswith("rupload.") and err.code in (400, 401, 403):
            hint = (" This address is not the one that everything else goes to. Where the token is in an agent's secure store, the store has to allow it "
                    "for rupload.facebook.com too, and to fill it in behind the word OAuth. A token in this machine's .env needs neither.")
        raise Failed(f"Facebook answered {err.code}.{hint} {said}", err.code, said) from None
    except (urllib.error.URLError, TimeoutError, ConnectionError) as err:  # a reset connection is a ConnectionError
        raise Failed(f"Facebook could not be reached ({getattr(err, 'reason', err)}).") from None


def graph(settings: dict, path: str, fields: dict | None = None, files: dict | None = None, method: str = "") -> dict:
    """Ask the Graph API. `fields` are sent as a form; with `files` ({name: (file name,
    bytes)}) it is a multipart form."""
    url = f"{GRAPH}/{path}"
    if files:
        mark = uuid.uuid4().hex
        body = b""
        for name, value in (fields or {}).items():
            body += f"--{mark}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode()
        for name, (filename, data) in files.items():
            body += (f"--{mark}\r\nContent-Disposition: form-data; name=\"{name}\"; filename=\"{filename}\"\r\n"
                     "Content-Type: application/octet-stream\r\n\r\n").encode() + data + b"\r\n"
        body += f"--{mark}--\r\n".encode()
        kind = f"multipart/form-data; boundary={mark}"
    elif fields is not None:
        body, kind = urllib.parse.urlencode(fields).encode(), "application/x-www-form-urlencoded"
    else:
        return send(settings, urllib.request.Request(url, method=method or "GET"))
    return send(settings, urllib.request.Request(url, data=body, method="POST", headers={"Content-Type": kind, "Content-Length": str(len(body))}))


def _when(text: str) -> str:
    """Facebook's time (2026-03-08T19:00:00+0000) as an ISO time with its zone."""
    try:
        return datetime.strptime(text, "%Y-%m-%dT%H:%M:%S%z").isoformat()
    except (TypeError, ValueError):
        return datetime.now(timezone.utc).isoformat()


def _address(permalink: str) -> str:
    return permalink if permalink.startswith("http") else f"https://www.facebook.com{permalink}"


def one_of(video: dict, others) -> bool:
    """Whether it is the post of something else, by its id or by the number in its address."""
    return any(str(video["id"]) in (str(o), *re.findall(r"\d{4,}|(?<=/reel/)\d+|(?<=/videos/)\d+|(?<=v=)\d+", str(o))) for o in others)


def already_there(settings: dict, title: str, words: str, others: list | tuple = ()) -> dict | None:
    """This sermon among the Page's newest videos: one with the same title, or the same
    words. So that a second try never posts it twice. `others` are the ids and the addresses of the posts
    of clips, which stand among the videos too and may have the sermon's title."""
    newest = graph(settings, f"{page_id(settings)}/videos?fields=id,title,description,permalink_url,created_time&limit=25")
    for video in newest.get("data", []):
        same_title = title and (video.get("title") or "").strip().lower() == title.strip().lower()
        same_words = words and (video.get("description") or "").strip() == words.strip()
        if (same_title or same_words) and video.get("permalink_url") and not one_of(video, others):
            return {"id": str(video["id"]), "url": _address(video["permalink_url"]), "at": _when(video.get("created_time"))}
    return None


def wait_until_ready(settings: dict, video: str, log=print) -> dict:
    """Look at the video until Facebook has processed it. A look that fails in passing
    (the video not readable yet, a dropped connection) is tried again: the video is
    already on the Page, and the captions still have to go on it."""
    until = time.time() + PATIENCE
    while True:
        try:
            about = graph(settings, f"{video}?fields=status,permalink_url")
        except Failed as failure:
            if not failure.passing() or time.time() > until:
                raise
            log(f"Facebook did not answer the look at the video this time; trying again ({str(failure)[:120]})")
            time.sleep(WAIT)
            continue
        status = about.get("status") or {}
        state = status.get("video_status")
        if state == "ready":
            return about
        wrong = next((p for n in ("uploading", "processing", "publishing") if (p := status.get(f"{n}_phase") or {}) and (p.get("status") == "error" or p.get("error"))), None)
        if wrong or state in ("error", "upload_failed", "expired"):
            why = ((wrong or {}).get("error") or {}).get("message") or state or "no reason given"
            raise SystemExit(f"Facebook took the video and then could not process it ({why}). Look at the Page before trying again.")
        if time.time() > until:
            raise SystemExit("Facebook is still processing the video after half an hour. It may yet appear. Do the step again later: it asks after this one, and posts no other.")
        time.sleep(WAIT)


# What was begun and may be out ----------------------------------------------------------
#
# The last request of a post is the one that puts it out. Its answer can be lost, or the kit stopped
# while Facebook is at work, and the Page's own lists may not have the post yet. So the id Facebook
# gave is written down before that request goes, and the next try asks after it: nothing new is
# begun while the one before may still appear.


def begun(kept: str) -> dict:
    try:
        said = json.loads(Path(kept).read_text(encoding="utf-8")) if kept else {}
        return said if isinstance(said, dict) and said.get("id") else {}
    except (OSError, ValueError):
        return {}


def note(kept: str, **said) -> None:
    if kept:
        Path(kept).parent.mkdir(parents=True, exist_ok=True)
        Path(kept).write_text(json.dumps({**said, "at": datetime.now(timezone.utc).isoformat()}), encoding="utf-8")


def mark_of(file: Path) -> str:
    """Which file it is, by what is in it."""
    with Path(file).open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def another(held: dict, file: Path) -> bool:
    """Whether the video was made again since the one that was sent off."""
    return bool(held.get("file")) and held["file"] != mark_of(file)


OLDER = "caution: what Facebook has is the video as it was before it was made again. Tell the church: to have the new one there, a person takes that post down first"


@contextmanager
def may_yet_come(kept: str):
    """While a post was sent off and it is not known whether it is out, a failure says so to the kit,
    which then sends nobody to post it by another way."""
    try:
        yield
    except SystemExit as failure:
        if begun(kept):
            raise MayYetCome(str(failure)) from None
        raise


class NotOut(Failed):
    """Facebook refused the last request of a post, the one that puts it out."""


@contextmanager
def last():
    try:
        with asking("the last one, which puts the post out"):
            yield
    except Failed as failure:
        if failure.refused():
            raise NotOut(str(failure), failure.status, failure.said) from None
        raise


@contextmanager
def put_out(kept: str, since: str = ""):
    """What a refusal of the last request means. Made for the first time, the post is not out, and
    nothing is left to wait for. Made again for a post of `since`, the first may have arrived after all and be
    the reason: that is waited for an hour, and then the post is given up."""
    try:
        yield
    except NotOut:
        if not since or _age(since) > LONG_ENOUGH:
            over(kept)
        raise


def _age(at: str) -> float:
    try:
        return (datetime.now(timezone.utc) - datetime.fromisoformat(at)).total_seconds()
    except (TypeError, ValueError):
        return 0.0


def over(kept: str) -> None:
    if kept:
        Path(kept).unlink(missing_ok=True)


def asked_after(settings: dict, held: dict, kept: str) -> dict:
    """How a post stands that an earlier try may have put out. Stops when Facebook does not say."""
    try:
        return graph(settings, f"{held['id']}?fields=status,permalink_url")
    except Failed as failure:
        raise SystemExit(f"An earlier try ({held.get('at', '')[:16]}) may have put this out, and Facebook does not say how it stands: {failure}\n"
                         f"Nothing new was posted. Look at the Page. If it is there, note its address with `uv run kit set`; if it is not there after an hour, delete {kept} and do the step again.") from None


def upload(settings: dict, file: Path, title: str, words: str, picture: Path | None, log=print, kept: str = "") -> dict:
    """Send the video in parts, finish the post, and wait for Facebook to process it."""
    page, size = page_id(settings), file.stat().st_size
    with asking("the start of the upload"):
        began = graph(settings, f"{page}/videos", {"upload_phase": "start", "file_size": str(size)})
    session, video = began["upload_session_id"], began.get("video_id")
    start, end = int(began.get("start_offset", 0)), int(began.get("end_offset", size))
    with file.open("rb") as source:
        while start < size:
            source.seek(start)
            part = source.read(min(end - start, PART) or PART)
            if not part:
                break
            with asking(f"sending the file, from byte {start} of {size}"):
                said = graph(settings, f"{page}/videos", {"upload_phase": "transfer", "upload_session_id": session, "start_offset": str(start)},
                             files={"video_file_chunk": ("part.mp4", part)})
            start, end = int(said.get("start_offset", start + len(part))), int(said.get("end_offset", size))
    if video:
        note(kept, id=str(video), session=str(session), file=mark_of(file))
    with put_out(kept):
        return finished(settings, session, video, title, words, picture, log)


def finished(settings: dict, session: str, video, title: str, words: str, picture: Path | None, log=print) -> dict:
    """The last request of a sermon's post, and the wait for it."""
    page = page_id(settings)
    finish = {"upload_phase": "finish", "upload_session_id": session, "description": words}
    if title:
        finish["title"] = title
    cover = {"thumb": (picture.name, picture.read_bytes())} if picture else None
    with last():
        done = graph(settings, f"{page}/videos", finish, files=cover)
    if not done.get("success", True):
        raise SystemExit(f"Facebook did not finish the post: {json.dumps(done)[:300]}")
    video = str(video or done.get("id") or done.get("video_id") or "")
    log("uploaded; waiting for Facebook to process it")
    return up(settings, video, log)


def up(settings: dict, video: str, log=print) -> dict:
    page = page_id(settings)
    about = wait_until_ready(settings, video, log=log)
    return {"id": video, "url": _address(about.get("permalink_url") or f"/{page}/videos/{video}"), "at": datetime.now(timezone.utc).isoformat()}


def taken_up(settings: dict, file: Path, kept: str, title: str, words: str, picture: Path | None, log=print) -> dict | None:
    """The sermon's post that an earlier try sent off and did not see through, or None when there
    is none, Facebook has given it up, or its
    last request never arrived and the video was made again since: nobody has seen that one, so it is left where it is."""
    if not (held := begun(kept)):
        return None
    state = (asked_after(settings, held, kept).get("status") or {}).get("video_status")
    if state in ("error", "upload_failed", "expired"):
        over(kept)
        return None
    unfinished, newer = state in ("uploading", "upload_complete") and held.get("session"), another(held, file)
    if unfinished and newer:
        log("an earlier try sent an older video to Facebook, which was never put out. The video was made again since, so this one is sent in its place")
        over(kept)
        return None
    log("an earlier try sent this to Facebook and did not see it through; that one is taken up, and nothing is sent twice")
    if newer:
        log(OLDER)
    if unfinished:  # the last request never arrived: it is made again, for the same video
        with put_out(kept, held.get("at") or ""):
            return finished(settings, held["session"], held["id"], title, words, picture, log)
    return up(settings, held["id"], log)


def has_captions(settings: dict, video: str) -> bool:
    try:
        return bool(graph(settings, f"{video}/captions").get("data"))
    except SystemExit:
        return False


def captions(settings: dict, video: str, file: Path, log=print) -> None:
    """Add the subtitle file as captions. The post is already up, so a failure here is
    said and the post stands."""
    locale = settings.get("captions_locale") or "en_US"
    try:
        graph(settings, f"{video}/captions", {"default_locale": locale}, files={"captions_file": (f"{file.stem}.{locale}.srt", file.read_bytes())})
        log("captions added")
    except SystemExit as failure:
        log(f"the post is up, but its captions were not added: {failure}")


# A clip -------------------------------------------------------------------------------
#
# It goes up as a sermon does (`upload`), and Facebook makes a Reel of it. What is below that sends to
# `video_reels` is for a clip that has to carry Meta's label for what AI made.


def reel_there(settings: dict, words: str, others: list | tuple = ()) -> dict | None:
    """This clip among the Page's newest Reels and videos, by its words: Meta gives back no title
    for a Reel. `others` are the ids and the addresses of posts known to be something else."""
    def plain(text) -> str:
        return " ".join(str(text or "").split())

    for edge in ("video_reels", "videos"):
        newest = graph(settings, f"{page_id(settings)}/{edge}?fields=id,description,permalink_url,created_time&limit=25")
        for video in newest.get("data", []):
            if words and plain(video.get("description")) == plain(words) and not one_of(video, others):
                return {"id": str(video["id"]), "url": _address(video.get("permalink_url") or f"/reel/{video['id']}/"), "at": _when(video.get("created_time"))}
    return None


def fits_a_reel(file: Path) -> None:
    """Stop before anything is sent when Meta would refuse the file as a Reel."""
    from kit import media

    about = media.probe(file)
    wide, high, long = about.get("width") or 0, about.get("height") or 0, about["duration"]
    if about["kind"] != "video" or abs(wide * 16 - high * 9) > high * 0.2:
        raise SystemExit(f"{file.name} is not an upright video, 9 wide to 16 high ({wide} by {high}), so Facebook does not take it as a Reel. Nothing was posted.")
    if wide < REEL_SMALLEST[0] or high < REEL_SMALLEST[1]:
        raise SystemExit(f"{file.name} is {wide} by {high}. A Reel is at least {REEL_SMALLEST[0]} by {REEL_SMALLEST[1]}. Nothing was posted.")
    if not REEL[0] <= long <= REEL[1]:
        raise SystemExit(f"{file.name} is {long:.0f} seconds long. By its web address for programs, Facebook takes a Reel of {REEL[0]} to {REEL[1]} seconds. "
                         "Nothing was posted. Make the clip shorter, or post it in a browser.")


def upload_reel(settings: dict, file: Path, title: str, words: str, ai: bool, log=print, kept: str = "") -> dict:
    """Begin, send the file, publish, and wait until Facebook has it on the Page. Until it is
    published nobody sees it, so a try that stops before that leaves nothing on the Page."""
    page = page_id(settings)
    with asking("the start of the upload"):
        began = graph(settings, f"{page}/video_reels", {"upload_phase": "start"})
    video = str(began["video_id"])
    to = began.get("upload_url") or f"https://rupload.facebook.com/video-upload/{GRAPH.rpartition('/')[2]}/{video}"
    if urllib.parse.urlsplit(to).scheme != "https" or urllib.parse.urlsplit(to).hostname not in HOSTS:
        raise SystemExit(f"Facebook named an address for the upload that is not one of its own known ones ({urllib.parse.urlsplit(to).hostname}). Nothing was sent.")
    data = file.read_bytes()
    with asking(f"sending the file, to {urllib.parse.urlsplit(to).hostname}"):
        said = send(settings, urllib.request.Request(to, data=data, method="POST", headers={
            "offset": "0", "file_size": str(len(data)), "Content-Type": "application/octet-stream", "Content-Length": str(len(data))}))
    if not said.get("success", True):
        raise SystemExit(f"Facebook did not take the clip's file: {json.dumps(said)[:300]}. Nothing was posted.")
    note(kept, id=video, file=mark_of(file))
    with put_out(kept):
        return publish_reel(settings, video, title, words, ai, log)


def publish_reel(settings: dict, video: str, title: str, words: str, ai: bool, log=print) -> dict:
    """The last request of a clip's post, and the wait for it."""
    page = page_id(settings)
    with last():
        done = graph(settings, f"{page}/video_reels", {"video_id": video, "upload_phase": "finish", "video_state": "PUBLISHED", "description": words,
                                                       **({"title": title} if title else {}), **({"is_ai_generated": "true"} if ai else {})})
    if not done.get("success", True):
        raise SystemExit(f"Facebook did not finish the post: {json.dumps(done)[:300]}. Look at the Page before trying again.")
    log("uploaded; waiting for Facebook to put it on the Page")
    return reel_out(settings, video, log)


def reel_taken_up(settings: dict, file: Path, kept: str, title: str, words: str, ai: bool, log=print) -> dict | None:
    """The clip's post that an earlier try sent off and did not see through, or None when there is
    none, Facebook has given it up, or its
    last request never arrived and the video was made again since: nobody has seen that one, so it is left where it is."""
    if not (held := begun(kept)):
        return None
    status = asked_after(settings, held, kept).get("status") or {}
    phases = [status.get(f"{name}_phase") or {} for name in ("uploading", "processing", "publishing")]
    if status.get("video_status") in ("error", "upload_failed", "expired") or any(p.get("status") == "error" or p.get("error") for p in phases):
        over(kept)
        return None
    unfinished, newer = phases[2].get("status") == "not_started" and status.get("video_status") != "processing", another(held, file)
    if unfinished and newer:
        log("an earlier try sent an older video of this clip to Facebook, which was never put out. The clip was made again since, so this one is sent in its place")
        over(kept)
        return None
    log("an earlier try sent this clip to Facebook and did not see it through; that one is taken up, and nothing is sent twice")
    if newer:
        log(OLDER)
    if unfinished:  # the last request never arrived: it is made again, for the same video
        with put_out(kept, held.get("at") or ""):
            return publish_reel(settings, held["id"], title, words, ai, log)
    return reel_out(settings, held["id"], log)


def reel_out(settings: dict, video: str, log=print) -> dict:
    about = wait_until_out(settings, video, log=log)
    return {"id": video, "url": _address(about.get("permalink_url") or f"/reel/{video}/"), "at": datetime.now(timezone.utc).isoformat()}


def wait_until_out(settings: dict, video: str, log=print) -> dict:
    """Look at a Reel until Facebook has published it."""
    until = time.time() + PATIENCE
    while True:
        about, status = {}, {}
        try:
            about = graph(settings, f"{video}?fields=status,permalink_url")
            status = about.get("status") or {}
        except Failed as failure:
            if not failure.passing() or time.time() > until:
                raise
            log(f"Facebook did not answer the look at the clip this time; trying again ({str(failure)[:120]})")
        phases = {name: status.get(f"{name}_phase") or {} for name in ("uploading", "processing", "publishing")}
        out = phases["publishing"]
        if out.get("publish_status") == "published" or str(out.get("status", "")).startswith("complete"):
            return about
        wrong = next((p for p in phases.values() if p.get("status") == "error" or p.get("error")), None)
        if wrong or status.get("video_status") in ("error", "upload_failed", "expired"):
            why = ((wrong or {}).get("error") or {}).get("message") or status.get("video_status") or "no reason given"
            raise SystemExit(f"Facebook took the clip and then could not put it out ({why}). Look at the Page before trying again.")
        if time.time() > until:
            raise SystemExit("Facebook is still processing the clip after half an hour. It may yet appear. Do the step again later: it asks after this one, and posts no other.")
        time.sleep(WAIT)


# The way "token" ---------------------------------------------------------------------


def token_posting_clip(settings: dict, log=print, title: str = "", words: str = "", file: str = "", cover: str = "", ai: bool = False, others=(), kept: str = "", **_) -> dict:
    if there := reel_there(settings, words, others):
        log(f"already on the Page, so it was not posted again: {there['url']}")
        return there
    video = Path(file)
    if not file or not video.is_file():
        raise SystemExit("There is no video file to post. A step that makes the clip has to come first.")
    fits_a_reel(video)
    picture = Path(cover) if cover and Path(cover).is_file() else None
    with may_yet_come(kept):
        # A post begun earlier is seen through on the road it was begun on: only the sermon's has a session.
        again = (taken_up(settings, video, kept, title, words, picture, log) if begun(kept).get("session")
                 else reel_taken_up(settings, video, kept, title, words, ai, log))
        posted = again or (upload_reel(settings, video, title, words, ai, log=log, kept=kept) if ai
                           else upload(settings, video, title, words, picture, log=log, kept=kept))
    over(kept)
    log(f"posted to Facebook: {posted['url']}")
    return posted


def token_posting_find_clip(settings: dict, log=print, words: str = "", others=(), **_) -> dict:
    """This clip among the Page's newest Reels, by its words. Reads only."""
    there = reel_there(settings, words, others)
    if there:
        log(f"found on the Page: {there['url']}")
    return there or {}


def token_posting_post(settings: dict, log=print, title: str = "", words: str = "", file: str = "",
                       picture: str = "", subtitles: str = "", others=(), kept: str = "", **_) -> dict:
    there = already_there(settings, title, words, others)
    srt = Path(subtitles) if subtitles and Path(subtitles).is_file() and Path(subtitles).suffix.lower() == ".srt" else None
    if there:
        log(f"already on the Page, so it was not posted again: {there['url']}")
        # A try that stopped after the upload left the video up without its captions.
        if srt and not has_captions(settings, there["id"]):
            captions(settings, there["id"], srt, log=log)
        return there
    video = Path(file)
    if not file or not video.is_file():
        raise SystemExit("There is no video file to post. A step that makes the video has to come first.")
    cover = Path(picture) if picture and Path(picture).is_file() else None
    with may_yet_come(kept):
        posted = taken_up(settings, video, kept, title, words, cover, log) or upload(settings, video, title, words, cover, log=log, kept=kept)
    over(kept)
    if srt:
        captions(settings, posted["id"], srt, log=log)
    log(f"posted to Facebook: {posted['url']}")
    return posted


def token_posting_find(settings: dict, log=print, title: str = "", words: str = "", others=(), **_) -> dict:
    """This sermon among the Page's newest videos, by its title or its words. Reads only."""
    there = already_there(settings, title, words, others)
    if there:
        log(f"found on the Page: {there['url']}")
    return there or {}


def token_check(settings: dict) -> str:
    """Read the Page back with the token. Changes nothing."""
    page = graph(settings, f"{page_id(settings)}?fields=id,name")
    newest = graph(settings, f"{page_id(settings)}/videos?fields=id&limit=5").get("data", [])
    named = settings.get("page") or ""
    lines = [f"Page: {page.get('name')} ({page.get('id')})",
             f"the token reads the Page's videos: yes ({len(newest)} of its newest seen)"]
    if named and named.strip().lower() != str(page.get("name") or "").strip().lower():
        lines.append(f"config/facebook.toml names the Page \"{named}\". Make sure this is the same Page.")
    lines.append("Whether it can post is only shown by posting: do the trial post (docs/providers/facebook.md).")
    return "\n".join(lines)
