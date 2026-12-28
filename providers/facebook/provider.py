"""Facebook: putting a sermon's video, or a clip of one, up on the church's Page with a Page token.

The way "token" posts through Meta's Graph API. A sermon is a full-length widescreen video: it goes
to the Page's videos in parts, Facebook processes it, and the post's address comes back.
Facebook may still show it among the Page's Reels. A clip goes up in the same way, with its cover:
Facebook makes a Reel of it. The way Meta has for Reels alone is not used: it wants the file at another
address, which a token in a secure store may not be allowed to reach. Meta's label for what AI made
cannot be sent with a video either, so it is put on the post once that is up (`token_posting_label`).
A story has no other way than that one (`token_posting_story`): its file goes to rupload.facebook.com.

The token is never printed, and never written anywhere by this code.
"""

from __future__ import annotations

import hashlib
import json
import os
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
HOSTS = ["graph.facebook.com", "graph-video.facebook.com"]
FILES = "rupload.facebook.com"  # where the file of a story goes, and nothing else
PART = 8 * 1024 * 1024  # how much of the video goes in one request
WAIT = 15  # seconds between looks at a video Facebook is still processing
PATIENCE = 30 * 60  # how long processing is waited for
LONG_ENOUGH = 60 * 60  # after this a post that is not out, and whose last request is refused, is given up
REEL = (3, 90)  # seconds, least and most, that Meta takes as a Reel from a program
STORY = (3, 60)  # and as a story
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


def send(settings: dict, request: urllib.request.Request) -> dict:
    """One request to Facebook, with the token on it."""
    authorise(request, settings)
    return ask(request)


def ask(request: urllib.request.Request) -> dict:
    """One request to Facebook, as it is."""
    opener = urllib.request.build_opener(NoRedirect("Facebook", [*HOSTS, FILES]), urllib.request.HTTPSHandler(context=trust()))
    try:
        with opener.open(request, timeout=600) as answer:
            return json.loads(answer.read().decode() or "{}")
    except urllib.error.HTTPError as err:
        said = err.read().decode(errors="replace")[:400]
        about = said.replace(" ", "").lower()
        hint = {400: " The token has run out or was withdrawn: make it again." if '"code":190' in about or "accesstoken" in about else
                     " page_id may be the number in the Page's address: use the id Business settings show." if "doesnotexist" in about else
                     " This does not speak of the token, so leave the token as it is.",
                401: " The token was refused: it has run out or was withdrawn.",
                403: " The token may not do this: it needs pages_manage_posts and pages_read_engagement for this Page."}.get(err.code, "")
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


def given_up(status: dict) -> str:
    """Why Facebook will not put a video out that it took, or "" while it may. One that is ready is out, whatever
    is said of its phases."""
    if status.get("video_status") == "ready":
        return ""
    wrong = next((p for n in ("uploading", "processing", "publishing") if (p := status.get(f"{n}_phase") or {}) and (p.get("status") == "error" or p.get("error"))), None)
    if wrong or status.get("video_status") in ("error", "upload_failed", "expired"):
        return ((wrong or {}).get("error") or {}).get("message") or status.get("video_status") or "no reason given"
    return ""


class StillAtWork(SystemExit):
    """Facebook has the video, and has not said in all this time that it is out."""


class NotTaken(SystemExit):
    """Facebook had the video, and cannot process it."""


def is_ready(status: dict) -> bool:
    return status.get("video_status") == "ready"


def wait_until_ready(settings: dict, video: str, log=print, out=is_ready) -> dict:
    """Look at the video until Facebook has processed it, or until `out` says of its status that it is out. A look that fails in passing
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
        if out(status):
            return about
        if why := given_up(status):
            raise NotTaken(f"Facebook took the video and then could not process it ({why}). Look at the Page before trying again.")
        if time.time() > until:
            raise StillAtWork("Facebook is still processing the video after half an hour. It may yet appear. Do the step again later: it asks after this one, and posts no other.")
        time.sleep(WAIT)


# What was begun and may be out ----------------------------------------------------------
#
# The last request of a post is the one that puts it out. Its answer can be lost, or the kit stopped
# while Facebook is at work, and the Page's own lists may not have the post yet. So the id Facebook
# gave is written down before that request goes, and the next try asks after it: nothing new is
# begun while the one before may still appear. The kit takes the note away once the post is in the record
# (`runner._write_down`): stopped before that, the next try finds the post by it.


def begun(kept: str) -> dict:
    try:
        said = json.loads(Path(kept).read_text(encoding="utf-8")) if kept else {}
        return said if isinstance(said, dict) and said.get("id") else {}
    except (OSError, ValueError):
        return {}


def note(kept: str, **said) -> None:
    """Write down what was begun, with the time of now unless `at` is given. It is written beside the one
    before and put in its place, so that a full disk loses neither."""
    if kept:
        Path(kept).parent.mkdir(parents=True, exist_ok=True)
        fresh = Path(f"{kept}.new")
        fresh.write_text(json.dumps({"at": datetime.now(timezone.utc).isoformat(), **said}), encoding="utf-8")
        os.replace(fresh, kept)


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
    which then sends nobody to post it by another way. An answer that breaks off is such a failure too."""
    try:
        yield
    except (SystemExit, Exception) as failure:
        if begun(kept):
            raise MayYetCome(str(failure) if isinstance(failure, SystemExit) else f"Facebook's answer could not be read ({type(failure).__name__}: {failure}).") from None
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
def put_out(kept: str, before: dict | None = None):
    """What a refusal of the last request means. Made for the first time, the post is not out, and
    nothing is left to wait for. Made again, an earlier one may have arrived after all and be the reason: `before`
    is what was noted of it. That is waited for an hour from the last one that was not refused, and then the post is given up."""
    since = (before or {}).get("at")
    if since:  # this one may arrive too, and its answer be lost: the hour begins anew with it
        note(kept, **{k: v for k, v in before.items() if k != "at"})
    try:
        yield
    except NotOut:
        if not since or _age(since) > LONG_ENOUGH:
            over(kept)
        else:
            note(kept, **before)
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
    status = asked_after(settings, held, kept).get("status") or {}
    state = status.get("video_status")
    if given_up(status):
        over(kept)
        return None
    unfinished, newer = state in ("uploading", "upload_complete"), another(held, file)
    if unfinished and not held.get("session"):  # begun by 0.9.0 in the way for Reels alone, and never put out
        over(kept)
        return None
    if unfinished and newer:
        log("an earlier try sent an older video to Facebook, which was never put out. The video was made again since, so this one is sent in its place")
        over(kept)
        return None
    log("an earlier try sent this to Facebook and did not see it through; that one is taken up, and nothing is sent twice")
    if newer:
        log(OLDER)
    if unfinished:  # the last request never arrived: it is made again, for the same video
        with put_out(kept, held):
            return finished(settings, held["session"], held["id"], title, words, picture, log)
    return up(settings, held["id"], log)


def has_captions(settings: dict, video: str) -> bool:
    try:
        return bool(graph(settings, f"{video}/captions").get("data"))
    except (SystemExit, Exception):
        return False


def captions(settings: dict, video: str, file: Path, log=print) -> None:
    """Add the subtitle file as captions. The post is already up, so a failure here is
    said and the post stands."""
    locale = settings.get("captions_locale") or "en_US"
    try:
        graph(settings, f"{video}/captions", {"default_locale": locale}, files={"captions_file": (f"{file.stem}.{locale}.srt", file.read_bytes())})
        log("captions added")
    except (SystemExit, Exception) as failure:  # an answer that cannot be read is no reason to stop either
        log(f"the post is up, but its captions were not added: {failure}")


# A clip -------------------------------------------------------------------------------
#
# It goes up as a sermon does (`upload`), and Facebook makes a Reel of it.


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


def fits(file: Path, what: str = "Reel", seconds: tuple[int, int] = REEL) -> None:
    """Stop before anything is sent when Meta would refuse the file as a Reel, or as a story."""
    from kit import media

    about = media.probe(file)
    wide, high, long = about.get("width") or 0, about.get("height") or 0, about["duration"]
    if about["kind"] != "video" or abs(wide * 16 - high * 9) > high * 0.2:
        raise SystemExit(f"{file.name} is not an upright video, 9 wide to 16 high ({wide} by {high}), so Facebook does not take it as a {what}. Nothing was posted.")
    if wide < REEL_SMALLEST[0] or high < REEL_SMALLEST[1]:
        raise SystemExit(f"{file.name} is {wide} by {high}. A {what} is at least {REEL_SMALLEST[0]} by {REEL_SMALLEST[1]}. Nothing was posted.")
    if not seconds[0] <= long <= seconds[1]:
        raise SystemExit(f"{file.name} is {long:.0f} seconds long. By its web address for programs, Facebook takes a {what} of {seconds[0]} to {seconds[1]} seconds. "
                         "Nothing was posted. Make the clip shorter, or post it in a browser.")


# A story ------------------------------------------------------------------------------
#
# https://developers.facebook.com/docs/page-stories-api/ : begin, send the file to an address of its
# own, and finish. It is gone after a day and carries no words, so the Page cannot be asked whether a
# clip was a story once: the record says it, and, until the post is in the record, the note (`begun`).


def _story_is_out(status: dict) -> bool:
    phase = status.get("publishing_phase") or {}
    if phase.get("publish_status") == "published" or phase.get("status") == "complete":
        return True
    return is_ready(status) and phase.get("status") != "not_started" and phase.get("publish_status") != "not_published"


def _ways_with_the_file(settings: dict) -> list[tuple[str, str]]:
    """How the file of a story is sent, in the order they are tried. Meta shows its upload with no token, and
    a Reel's, to the same address, with one. A token held here is put on as for a Reel. A secure store fills its
    key in only for the addresses and the header it was told of, so there it is tried without first."""
    from kit.settings import secret

    none = ("none", "with no token, as Meta shows it for a story")
    if secret("FACEBOOK_PAGE_TOKEN"):
        return [("own", "with the Page's token"), none]
    return [none, ("stored", f"with the stored key {settings.get('credential')!r}")]


def send_the_file(settings: dict, to: str, file: Path, log=print) -> None:
    """Send a story's file to the address Facebook gave for it. Nothing is out by this. Stops with what
    Facebook said to each way it was tried."""
    from kit import credentials

    address = urllib.parse.urlsplit(to)
    if address.scheme != "https" or address.hostname != FILES:
        raise Failed(f"Facebook named an address for the file that is not the one it is known to use ({address.hostname}). The file was not sent.")
    data, said, last_one = file.read_bytes(), [], None
    for way, words in _ways_with_the_file(settings):
        request = urllib.request.Request(to, data=data, method="POST", headers={
            "offset": "0", "file_size": str(len(data)), "Content-Type": "application/octet-stream", "Content-Length": str(len(data))})
        try:
            if way != "none":
                try:
                    credentials.authorise(request, settings, provider="facebook", key_name="FACEBOOK_PAGE_TOKEN", hosts=[*HOSTS, FILES])
                except (SystemExit, Exception) as failure:
                    raise Failed(f"The store did not put its key on it ({failure}).", 401) from None
            if way == "own":  # this address asks for it in these words
                request.add_header("Authorization", f"OAuth {(request.get_header('Authorization') or '').removeprefix('Bearer ')}")
            answer = ask(request)
            if answer.get("success") is not True:
                raise Failed(f"Facebook did not say that it has it: {json.dumps(answer)[:300]}", 400)
        except Failed as failure:
            if way == "own" and failure.passing():
                raise
            said.append(f"{words}: {failure}")
            last_one = failure
            continue
        log(f"Facebook took the file, sent {words}")
        return
    raise Failed("Each way was tried:\n" + "\n".join(f"- {line}" for line in said) + (f"\n{THE_STORE.format(key=settings.get('credential'))}" if settings.get("credential") and way == "stored" else ""),
                 last_one.status, last_one.said)


THE_STORE = ("The key itself is right, and stays: it only has to be let through to one more address. The owner opens the entry {key} in the agent's secure store, "
             "and beside graph.facebook.com, where the addresses it may go to are listed, adds: rupload.facebook.com . The header stays as it is, Authorization, with Bearer. Then do this step again. "
             "Where that address is there already, the store cannot do this: post the story in a browser (docs/providers/facebook.md, \"A story\").")
MAY_NOT = (" Meta's page on stories asks a token of a system user for business_management as well, beside pages_manage_posts, pages_read_engagement and pages_show_list. "
           "If this speaks of a permission, make the token again with that one ticked too (docs/providers/facebook.md, \"A story\").")


def _finish_the_story(settings: dict, video: str, ai: bool, kept: str, held: dict, log=print) -> dict:
    with last():
        done = graph(settings, f"{page_id(settings)}/video_stories", {"video_id": video, "upload_phase": "finish", **({"is_ai_generated": "true"} if ai else {})})
    if done.get("success") is not True:
        raise SystemExit(f"Facebook did not say that the story is out: {json.dumps(done)[:300]}")
    post = str(done.get("post_id") or "")
    note(kept, **{k: v for k, v in held.items() if k != "at"}, taken=True, post=post)
    log("Facebook took the story; waiting for it to be on the Page")
    return _story_up(settings, video, post, kept, log)


def _story_up(settings: dict, video: str, post: str, kept: str, log=print) -> dict:
    """A story that Facebook has said yes to. It is out, or will be, and is noted as posted also when
    Facebook is slow to say so. One that it cannot process is not."""
    try:
        wait_until_ready(settings, video, log=log, out=lambda status: _story_is_out(status) or status.get("video_status") == "expired")  # its day is over
    except NotTaken:
        over(kept)
        raise
    except Failed as failure:
        log(f"Facebook took the story, and does not answer when it is asked how it stands ({str(failure)[:160]}). Look at the Page")
    except StillAtWork:
        log("Facebook took the story, and has not said yet that it is on the Page. Look at the Page")
    return {"id": post or video, "url": _story_address(settings, video, post), "at": datetime.now(timezone.utc).isoformat()}


def _story_address(settings: dict, video: str, post: str) -> str:
    """The story's own address, where the Page's list has it by now; else ""."""
    try:
        for story in graph(settings, f"{page_id(settings)}/stories?limit=25").get("data", []):
            if str(story.get("media_id") or "") == video or post and str(story.get("post_id") or "").rpartition("_")[2] == post.rpartition("_")[2]:
                return story["url"] if str(story.get("url") or "").startswith("https://") else ""
    except (SystemExit, Exception):  # the story is out, whatever comes of this
        pass
    return ""


def _story_taken_up(settings: dict, file: Path, kept: str, ai: bool, log=print) -> dict | None:
    """The story that an earlier try sent off and did not see through, or None when there is none, or it is
    known not to be out."""
    if not (held := begun(kept)):
        return None
    if held.get("taken"):  # Facebook said yes to it: it only was not written down
        return _story_up(settings, held["id"], held.get("post") or "", kept, log)
    status = asked_after(settings, held, kept).get("status") or {}
    never = (status.get("publishing_phase") or {}).get("status") == "not_started"
    if not _story_is_out(status):
        if status.get("video_status") == "expired" and not never:
            raise SystemExit(f"An earlier try ({held.get('at', '')[:16]}) may have put this story out, and Facebook says only that it is over. Nothing new was posted. "
                             f"Ask whoever looks after the Page whether it was there. If it was: uv run kit set clip/... posts '[{{\"at\": \"facebook-story\"}}]'. If not, delete {kept} and do the step again.")
        if given_up(status) or never and another(held, file):
            over(kept)
            return None
    log("an earlier try sent this story to Facebook and did not see it through; that one is taken up, and nothing is sent twice")
    if another(held, file):
        log(OLDER)
    if never and not _story_is_out(status):
        with put_out(kept, held):
            return _finish_the_story(settings, held["id"], ai, kept, held, log)
    return _story_asked_after(settings, held["id"], kept, log)


def _story_asked_after(settings: dict, video: str, kept: str, log=print) -> dict:
    """A story whose last answer was lost: it is not noted as posted until Facebook says that it is out."""
    try:
        wait_until_ready(settings, video, log=log, out=_story_is_out)
    except NotTaken:
        over(kept)
        raise
    return {"id": video, "url": _story_address(settings, video, ""), "at": datetime.now(timezone.utc).isoformat()}


def token_posting_story(settings: dict, log=print, file: str = "", ai: bool = False, kept: str = "", **_) -> dict:
    video = Path(file)
    if not file or not video.is_file():
        raise SystemExit("There is no video file to post. A step that makes the clip has to come first.")
    fits(video, "story", STORY)
    with may_yet_come(kept):
        if posted := _story_taken_up(settings, video, kept, ai, log):
            return posted
        try:
            with asking("the start of the story"):
                began = graph(settings, f"{page_id(settings)}/video_stories", {"upload_phase": "start"})
        except Failed as failure:
            raise Failed(f"{failure}{MAY_NOT if failure.refused() else ''}", failure.status, failure.said) from None
        story = str(began["video_id"])
        with asking("the story's file, sent to " + FILES):
            send_the_file(settings, began.get("upload_url") or f"https://{FILES}/video-upload/{GRAPH.rpartition('/')[2]}/{story}", video, log)
        held = {"id": story, "file": mark_of(video)}
        note(kept, **held)
        with put_out(kept):
            posted = _finish_the_story(settings, story, ai, kept, held, log)
    log(f"a story on Facebook, for a day{': ' + posted['url'] if posted['url'] else ''}")
    return posted


# The way "token" ---------------------------------------------------------------------


def token_posting_clip(settings: dict, log=print, title: str = "", words: str = "", file: str = "", cover: str = "", others=(), kept: str = "", **_) -> dict:
    if there := reel_there(settings, words, others):
        log(f"already on the Page, so it was not posted again: {there['url']}")
        return there
    video = Path(file)
    if not file or not video.is_file():
        raise SystemExit("There is no video file to post. A step that makes the clip has to come first.")
    fits(video)
    picture = Path(cover) if cover and Path(cover).is_file() else None
    with may_yet_come(kept):
        posted = taken_up(settings, video, kept, title, words, picture, log) or upload(settings, video, title, words, picture, log=log, kept=kept)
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
        earlier = taken_up(settings, video, kept, title, words, cover, log)
        posted = earlier or upload(settings, video, title, words, cover, log=log, kept=kept)
    if srt and not (earlier and has_captions(settings, posted["id"])):
        captions(settings, posted["id"], srt, log=log)
    log(f"posted to Facebook: {posted['url']}")
    return posted


def token_posting_find(settings: dict, log=print, title: str = "", words: str = "", others=(), **_) -> dict:
    """This sermon among the Page's newest videos, by its title or its words. Reads only."""
    there = already_there(settings, title, words, others)
    if there:
        log(f"found on the Page: {there['url']}")
    return there or {}


def token_posting_label(settings: dict, log=print, id: str = "", url: str = "", **_) -> dict:
    """Put Meta's label for what AI made on a post that is up. The post stands whatever comes of it, so
    nothing here stops a step: what came of it is said, and handed back as `labelled`, and `read_back` where
    Facebook also shows the label. Doing it again changes nothing."""
    video = str(id or "") or next(iter(re.findall(r"(?:/reel/|/videos/(?:[^/]+/)?|[?&]v=)(\d+)", str(url or ""))), "")
    if not video:
        log(f"to tell the church: {NO_LABEL}, because its record has no number for the post. {BY_HAND}")
        return {"labelled": False}
    page, why = page_id(settings), None
    for post in _posts_of(settings, page, video):
        for left in (2, 1, 0):  # a post just made may not be there to change yet
            try:
                if graph(settings, post, {"is_ai_generated": "true"}).get("success") is not True:
                    raise Failed("Facebook did not say that it was done.", 400)
            except Failed as failure:
                why = failure
                if not failure.passing() or not left:
                    break
                time.sleep(WAIT)
                continue
            if _reads_as_ai(settings, post):
                log("Facebook has its label for AI on the post, and gave it back when asked. It may still show only in its app, or not at all: the words of the post are what tells people")
                return {"labelled": True, "read_back": True}
            log("Facebook took its label for AI for this post. That does not say that people see it: it may show only in Facebook's app, or not at all. The words of the post are what tells them")
            return {"labelled": True, "read_back": False}
    log(f"to tell the church: {NO_LABEL}. {BY_HAND} Facebook's reason: {why}")
    return {"labelled": False}


NO_LABEL = "the post is up, and Facebook's own label for AI could not be put on it"
BY_HAND = "A person may be able to put it on in the post's own settings on Facebook. Do not post it again for that."


def _posts_of(settings: dict, page: str, video: str) -> list[str]:
    """What a video's post may be called: as Facebook says, where it says so, and as it names a Page's posts."""
    try:
        said = str(graph(settings, f"{video}?fields=post_id").get("post_id") or "")
    except Failed:
        said = ""
    return list(dict.fromkeys(p for p in (said if "_" in said or not said else f"{page}_{said}", f"{page}_{video}") if p))


def _reads_as_ai(settings: dict, post: str) -> bool:
    """Meta's pages name no way to read the label. Where Facebook answers all the same, that is worth having."""
    try:
        return graph(settings, f"{post}?fields=is_ai_generated").get("is_ai_generated") is True
    except Failed:
        return False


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
