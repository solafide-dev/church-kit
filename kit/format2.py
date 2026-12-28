"""Data format 2, as it was until 0.8: what it called things, and how to go from one to the
other. Three things need it.

- A tool of a church's own, written before 0.8, is handed what it was handed then (`piece`),
  and what it hands back is taken (`answer`).
- `churchkit migrate` converts a record (kit.format3), and shows that nothing of it was
  lost by writing the old one again from the new (`record`).
- A question that was put, and a step that was done, kept a digest of what it was about
  (`digest`), so that a yes given before the move is not asked for again.

In format 2 a sermon had `places`: one entry for each place, which was both the copy of the
recording there and the post. Where the sermon was in the recording was `bounds`; the flow it
was on, the working files and the words of posts to come were in the record itself.
"""

from __future__ import annotations

import hashlib
import json

from . import contracts, copies, history, progress

NAMES = {"sermon_bounds": "bounds", "ai_content": "altered"}


# From format 3 to format 2 -----------------------------------------------------------------


def places(record: dict) -> dict:
    """`places`, as format 2 had it: by the copy's id, or, for a post alone, by its place."""
    out: dict[str, dict] = {}
    carried = {p["media"]: p for p in reversed(copies.posts(record)) if p.get("media")}
    for post in copies.posts(record):
        if not post.get("media"):
            out.setdefault(post["at"], _entry(None, post, 0))
    for m in copies.media(record):
        out[m["id"]] = _entry(m, carried.get(m["id"]), copies.shift(record, m["id"]))
    for place, words in ((history.finished(record) or {}).get("unsent") or {}).items():
        out.setdefault(place, dict(words))
    for place, words in (progress.words(record) if hasattr(record, "work") else {}).items():
        out[place] = {**out.get(place, {}), **words}
    return {place: entry for place, entry in out.items() if entry}


def _entry(m: dict | None, post: dict | None, offset: float) -> dict:
    m, post = m or {}, post or {}
    entry = {"id": m.get("id_there") or post.get("id_there"), "url": m.get("url") or post.get("url"), "audio": m.get("file_url"), "bytes": m.get("bytes"),
             "offset": offset or None, "at": post.get("when"), "hidden": m.get("play") is False or None, "title": post.get("title"), "words": post.get("words")}
    return {k: v for k, v in entry.items() if v is not None}


def piece(record: dict, name: str):
    """A piece by the name and in the shape it had, as a task received it; None when there is none."""
    from . import records

    if name == "places":
        return places(record) or None
    if name == "plays_at":
        return (records.playable(record) or [None])[0]
    if name == "duration":
        return copies.length(record) or None
    if name == "published":
        return copies.first_out(record) or None
    now = contracts.called_now(name)
    return records.get(record, now) if now != name else None


# From format 2 to format 3 -----------------------------------------------------------------


def where(place: str, url: str) -> str:
    """Where a copy is: the place, or YouTube, for a place of the church's own naming that is
    there ("stream")."""
    return "youtube" if copies.on_youtube(url) else place


def media_and_post(place: str, entry: dict, is_copy: bool = True) -> tuple[dict | None, dict | None]:
    """One entry of `places` as the copy that is there and the post that put it there. An
    entry with words alone is neither: nothing is out yet."""
    there = {k: entry[old] for k, old in (("url", "url"), ("id_there", "id")) if entry.get(old)}
    if not there and not entry.get("audio"):
        return None, None
    post = {"at": place, **{k: entry[old] for k, old in (("when", "at"), ("title", "title"), ("words", "words")) if entry.get(old)}}
    if not is_copy:
        return None, {**post, **there}
    kind = "audio" if entry.get("audio") or place in copies.SOUND else "video"
    m = {"id": contracts.slug(place), "at": where(place, there.get("url", "")), "kind": kind, **there, **({"file_url": entry["audio"]} if entry.get("audio") else {}),
         **{k: entry[k] for k in ("bytes",) if entry.get(k) is not None}, **({"play": False} if entry.get("hidden") else {})}
    return m, {**post, "media": m["id"]}


def answer(output: dict, record: dict | None, settings: dict) -> dict:
    """What a tool or an agent hands back, with the pieces of format 2 in it as they are now."""
    if not any(name in output for name in contracts.WAS_CALLED):
        return output
    out = {k: v for k, v in output.items() if k not in contracts.WAS_CALLED}
    for old in ("bounds", "altered"):
        if old in output:
            out[contracts.called_now(old)] = output[old]
    if "places" in output and output["places"] is None:
        out.setdefault("posts", None)
    elif isinstance(output.get("places"), dict):
        media, posts = [], []
        for place, entry in output["places"].items():
            if not isinstance(entry, dict) or contracts.validate("posts", [{"at": place, **({"url": entry["url"]} if "url" in entry else {})}]):
                return output  # refused with its own words
            m, post = media_and_post(place, entry)
            held = copies.one(record, contracts.slug(place)) if record else None
            if m is None and held is not None:  # a word about a copy that is there: hidden, or not
                media.append({"id": held["id"], "at": held["at"], **({"play": not entry["hidden"]} if "hidden" in entry else {})})
                continue
            if m is None:
                continue
            if output.get("duration"):
                m["duration"] = output["duration"]
            media.append(m)
            if entry.get("at") or entry.get("words") or entry.get("title") or not (held or record is None):
                posts.append(post)
        out.update({k: v for k, v in (("media", media), ("posts", posts)) if v})
        if not posts:
            out.setdefault("posts", None) if not media else None
    return out


# The digests of format 2 --------------------------------------------------------------------


def _short(held) -> str:
    return "" if held in (None, "", [], {}) else hashlib.sha256(json.dumps(held, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:10]


def digest(old: dict, what: str, values: dict | None = None) -> str:
    """A piece of a record in format 2 as the few letters a step kept of it (kit.flows.digest,
    as it was in 0.7)."""
    from . import DATA, records

    name, _, part = what.partition(".")
    held, filled = old.get(name), (old.get("filled") or {}).get(name) or {}
    files = ("recording", "video", "subtitles", "bulletin", "presentation")
    if part:
        held = held.get(part) if isinstance(held, dict) else None
    elif name == "wording":
        only = (values or {}).get("place")
        held = {p: [e.get("title"), e.get("words")] for p, e in (old.get("places") or {}).items() if e.get("words") and only in (None, "", p)}
    elif name in files and held and filled.get("of"):
        held = filled["of"]
    elif name == "recording" and held:
        held = [held.get("file"), held.get("fingerprint"), held.get("duration"), old.get("loudness")]
    elif name == "picture" and held and held.get("file"):
        path = DATA / held["file"]
        held = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else held["file"]
    elif name == "transcript" and held:
        words = records.read_transcript(old)
        held = records.words_fingerprint(words) if words else None
    elif name in files and held:
        held = [held.get("file"), filled.get("at")]
    return _short(held)


# Writing the old record again ----------------------------------------------------------------


def record(new: dict) -> dict:
    """A record as format 2 had it, from one in format 3, as far as it is still known: for
    `churchkit migrate`, which holds it against the one it converted. What it names that is not
    here is what was left out."""
    out = {k: v for k, v in new.items() if k not in ("type", "media", "posts", "public", "sources", "history", "ai_content", "from")}
    if new.get("type") not in (None, contracts.SERMON):
        out["type"] = new["type"]
    if new.get("from"):
        out["source"] = {"from": new["from"]["at"], **{k: v for k, v in new["from"].items() if k != "at"}}
    if "ai_content" in new:
        out["altered"] = new["ai_content"]
    if new.get("public") is False and history.given_by(new, "public") == "person":
        out["hidden"] = True
    if isinstance(out.get("transcript"), dict):
        out["transcript"] = {k: v for k, v in out["transcript"].items() if k not in ("timed_on", "sermon_bounds")}
    if found := places(new):
        out["places"] = found
    return out
