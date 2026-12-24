"""A record in data format 2 made one in format 3. `uv run kit migrate` calls it for each.

What each thing becomes (docs/data-format.md has the new shape):

- `places` becomes `media`, the copies that exist, and `posts`, what was put out. Words that
  were never posted go to the work.
- `bounds`, `duration` and each place's `offset` become where the sermon is in each copy, and
  which copy the transcript is timed on.
- the flow, the working files, their loudness and what waited become the work's file. A flow
  that has finished becomes a line of history, with who approved it.
- `filled` becomes `sources`, and `hidden` a person's `public: false`.
- whether a sermon is on the website is worked out as format 2 did, and written down.

Nothing is guessed. `left_out` holds the old record against the new and says what of it is
not there. What git proves of the past (kit.past) is added by the caller.
"""

from __future__ import annotations

import copy

from . import contracts, copies, format2, history, progress, records

SAME = ("title", "name", "date", "time", "speaker", "passage", "topical", "description", "summary", "topics", "sections", "picture", "note")
FILES = ("recording", "video", "subtitles", "bulletin", "presentation")
NOTES = ("asked", "told", "not_yet", "left")
STEP = {"at": "done"}
WORK_PIECES = (*FILES, "loudness", "filed")


def is_old(record: dict) -> bool:
    """Whether a record is in format 2."""
    if record.get("type") in (None, "") or any(k in record for k in ("flow", "filled", "source", "places", "bounds", "hidden")):
        return True
    return "run" in record


def _source(entry: dict, kits) -> dict:
    """What was noted of a piece in `filled`, as a source. `kits` says which version of the kit
    wrote it, where that is proven."""
    out = {"by": entry.get("by") or "person", **({"tool": entry["tool"]} if entry.get("tool") else {}), **({"at": entry["at"]} if entry.get("at") else {})}
    if version := kits(entry):
        out["kit"] = version
    out.update({k: v for k, v in entry.items() if k not in ("by", "tool", "at", "place") and v not in (None, "")})
    return out


def _carried(place: str, entry: dict, gave: dict) -> bool:
    """Whether an entry of `places` is a copy of the recording, and not only a post: sound or
    video that plays there, or what a step that posts the recording put up."""
    url = entry.get("url") or ""
    if entry.get("audio") or copies.on_youtube(url) or place in ("youtube", *copies.SOUND, "vimeo"):
        return True
    if (gave.get(f"places.{place}") or {}).get("tool") or "vimeo.com/" in url:
        return True
    return any(part in url for part in ("facebook.com/reel/", "/videos/", "facebook.com/watch"))


def convert(old: dict, notes: dict | None = None, kits=lambda entry: "", public: bool | None = None, at: str = "") -> records.Record:
    """The record, with the work on it. `notes` is what this machine alone kept of it
    (work/<id>/notes.json), and `public` whether format 2 had it on the website."""
    old, notes = copy.deepcopy(old), notes or {}
    kind = old.get("type") or contracts.SERMON
    new = records.new(kind, old["id"], **{k: old[k] for k in SAME if k in old})
    gave, sources = old.get("filled") or {}, {}
    known = {*SAME, "id", "type", "flow", "filled", "source", "places", "bounds", "hidden", "altered", "transcript", "duration", "published", *WORK_PIECES}
    new.update({k: v for k, v in old.items() if k not in known})
    if "altered" in old:
        new["ai_content"] = old["altered"]
    if "transcript" in old:
        new["transcript"] = old["transcript"]
    for piece, entry in gave.items():
        if piece.partition(".")[0] not in ("places", "wording", "bounds", "duration", "published", *WORK_PIECES):
            sources[contracts.called_now(piece) or piece] = _source(entry, kits)
    if source := old.get("source"):
        new["from"] = {"at": source.get("from", ""), **{k: source[k] for k in ("id", "tool", "fetched") if source.get(k)},
                       **{k: v for k, v in source.items() if k not in ("from", "id", "tool", "fetched")}}

    work, flow = new.work, old.get("flow") or {}
    files = {piece: dict(old[piece]) for piece in FILES if isinstance(old.get(piece), dict)}
    if "loudness" in old:
        files.setdefault("recording", {})["loudness"] = old["loudness"]
    if files:
        work["files"] = files
    if old.get("filed"):
        work["filed"] = old["filed"]
    held = {piece: _source(gave[piece], kits) for piece in WORK_PIECES if piece in gave}

    if kind == contracts.SERMON:
        _places(old, new, gave, sources, held, kits)
    if held:
        work["sources"] = held
    if sources:
        new["sources"] = sources
    _flow(old, new, notes, at)
    if kind == contracts.SERMON:
        if old.get("hidden"):
            new["public"] = False
            new.setdefault("sources", {})["public"] = {"by": "person"}
        elif public is not None:
            new["public"] = public
            new.setdefault("sources", {})["public"] = {"by": "tool", "tool": "migrate", "at": at or history.now(), "kit": history.kit()}
    if flow.get("finished") and flow.get("name"):
        from . import flows

        new.kept = {**copy.deepcopy(new.work), "ended": {"flow": flow["name"], "at": flow["finished"]}}  # for the machine that has its files
        flows.end(flow["name"], new, at=flow["finished"], keep=False)
        line = history.finished(new, flow["name"])
        if version := kits({"finished": flow["finished"]}):
            line["kit"] = version
        else:
            line.pop("kit", None)
    return new


def _places(old: dict, new: records.Record, gave: dict, sources: dict, held: dict, kits) -> None:
    """`places`, `bounds` and `duration` as media, posts and words to come."""
    work, transcript = new.work, new.get("transcript") if isinstance(new.get("transcript"), dict) else None
    recording = (work.get("files") or {}).get("recording") or {}
    finished = bool((old.get("flow") or {}).get("finished"))
    media, posts, offsets = [], [], {}
    for place, entry in (old.get("places") or {}).items():
        m, post = format2.media_and_post(place, entry, _carried(place, entry, gave))
        if post is None:
            if words := {k: entry[k] for k in ("title", "words") if k in entry}:
                work.setdefault("words", {})[place] = words
                if f"wording.{place}" in gave:
                    held[f"words.{place}"] = _source(gave[f"wording.{place}"], kits)
            continue
        if m is not None:
            offsets[m["id"]] = entry.get("offset") or 0
            media.append(m)
            if f"places.{place}" in gave:
                sources[f"media.{m['id']}"] = _source(gave[f"places.{place}"], kits)
        posts.append(post)
        if f"places.{place}" in gave:
            sources[f"posts.{place}"] = _source(gave[f"places.{place}"], kits)
        if f"wording.{place}" in gave:
            sources[f"posts.{place}.words"] = _source(gave[f"wording.{place}"], kits)
    if media:
        new["media"] = media
    if posts:
        new["posts"] = posts

    # How long each whole file is. What came with the sermon from where it was imported is that
    # copy's; what a step posted was the recording, as it was then.
    brought = (gave.get("duration") or {}).get("tool")
    from_there = [m for m in media if brought and (sources.get(f"media.{m['id']}") or {}).get("tool") == brought] or (media if len(media) == 1 else [])
    if old.get("duration") and from_there:
        from_there[0]["duration"] = old["duration"]
    for m in media:
        if "duration" not in m and recording.get("duration") and not offsets[m["id"]] and (sources.get(f"media.{m['id']}") or {}).get("tool"):
            m["duration"] = recording["duration"]

    # The copy the transcript is timed on: one whose times are its own (no offset).
    bounds = old.get("bounds") or None
    if bounds and bounds.get("of") == "whole":  # set for a cut that is still to be made, counted in the longer recording
        work["cut_again"] = {"start": bounds["start"], "end": bounds["end"]}
        held["cut_again"] = _source(gave.get("bounds") or {}, kits)
        bounds = None
    given = {"start": bounds["start"], "end": bounds["end"]} if bounds else None
    level = [m for m in media if not offsets[m["id"]]]
    level.sort(key=lambda m: (m.get("play") is False, not m.get("file_url"), not copies.youtube_id(m)))
    clock = None
    if recording.get("file") and not finished:
        clock, on = recording, copies.WORKING
    elif level:
        clock, on = level[0], level[0]["id"]
    elif transcript is not None:
        clock, on = transcript, ""
    else:
        clock, on = recording or None, copies.WORKING
    if transcript is not None and on:
        transcript["timed_on"] = on
    if clock is None:
        return
    length = clock.get("duration") or (transcript or {}).get("duration") or old.get("duration")
    if clock is not transcript and length and "duration" not in clock and clock is not recording:
        clock["duration"] = length
    measured = lambda: {"by": "tool", "tool": copies.MEASURED, **{k: v for k, v in _source(gave.get("duration") or gave.get("transcript") or {}, kits).items() if k in ("at", "kit")}}
    says = _source(gave["bounds"], kits) if "bounds" in gave else {"by": "person"}
    spot = lambda m: f"media.{m['id']}.sermon_bounds"
    if given or length:
        clock["sermon_bounds"] = given or copies.whole_file(length)
        where = held if clock is recording else sources
        where[f"{copies.WORKING}.sermon_bounds" if clock is recording else "transcript.sermon_bounds" if clock is transcript else spot(clock)] = says if given else measured()
    new_sources, new["sources"] = new.get("sources"), sources
    for m in media:
        if m is clock:
            continue
        begins = clock.get("sermon_bounds")
        if begins:
            copies._carry(new, m, begins["start"] + offsets[m["id"]], begins["end"] + offsets[m["id"]], (gave.get(f"places.{m['id']}") or {}).get("at") or "")
            if (entry := sources.get(spot(m))) and entry.get("tool") == copies.CARRIED:
                if not given and not offsets[m["id"]]:
                    sources[spot(m)] = measured()  # the same whole recording
                elif not (gave.get(f"places.{m['id']}") or {}).get("at"):
                    entry.pop("at", None)
                sources[spot(m)].pop("kit", None)
        copies._keep_apart(new, m, offsets[m["id"]])
    for m in media:
        tidy = copies._in_order(m, copies.MEDIA_KEYS)
        m.clear()
        m.update(tidy)
    if new_sources is None:
        new.pop("sources")


# The flow --------------------------------------------------------------------------------


_NOW = {"bounds": "sermon_bounds", "altered": "ai_content"}


def _showed(old: dict, new: dict, showed: dict, values: dict) -> dict:
    """The digests a step or a question kept, as they are of the same things now. One that no
    longer fitted the old record is kept as it was, so that it does not fit the new one."""
    from . import flows

    out = {}
    for what, was in showed.items():
        if what in ("duration", "published", "plays_at", "places"):
            continue  # no piece any more, and none that was asked about
        name = _NOW.get(what, what)
        if "/" in what or format2.digest(old, what, values) != was:
            out[name] = was
        else:
            out[name] = flows.digest(new, name, values)
    return out


def _flow(old: dict, new: records.Record, notes: dict, at: str) -> None:
    from . import flows

    held, work = old.get("flow") or {}, new.work
    if held.get("stand_in_id"):
        work["stand_in_id"] = True
    if held.get("page"):
        work["page_stays"] = True
    for was in held.get("was") or []:
        history.add(new, "changed", at=(held.get("steps") or {}).get(next(iter(held.get("steps") or {}), ""), {}).get("at", "") or at, by="tool", tool="kit",
                    parts=["id"], was={"id": was}).pop("kit")
    if not held.get("name"):
        return
    flow = flows.every().get(held["name"])
    values = lambda step: flows.settings(flow.steps[step]) if flow and step in flow.steps and not flow.steps[step].is_pause else {}
    steps = {}
    for step, entry in (held.get("steps") or {}).items():
        steps[step] = {STEP.get(k, k): v for k, v in entry.items() if v != ""}
        for key in ("showed", "old"):
            if entry.get(key):
                steps[step][key] = _showed(old, new, entry[key], values(step))
    work["flows"] = {held["name"]: steps}
    fold(old, new, held["name"], notes)


def fold(old: dict, new: records.Record, name: str, notes: dict) -> None:
    """Put what one machine kept beside the working files (work/<id>/notes.json) into the work
    on a flow: what was asked at a pause, what was told, and why a tool said "not yet"."""
    from . import flows

    flow, steps = flows.every().get(name), new.work["flows"][name]
    values = lambda step: flows.settings(flow.steps[step]) if flow and step in flow.steps and not flow.steps[step].is_pause else {}
    for kind in NOTES:
        for step, said in (notes.get(kind) or {}).items():
            entry = steps.setdefault(step, {})
            if kind == "asked":
                entry.update(waits_for="a person", asked=said.get("at") or history.now(), asked_about=_showed(old, new, said.get("showed") or {}, {}))
            elif kind == "left":
                entry["left"] = _showed(old, new, said, values(step)) if isinstance(said, dict) else said
            else:
                entry[kind] = said


# What is not carried over --------------------------------------------------------------------


def left_out(old: dict, new: records.Record) -> dict[str, object]:
    """What of the old record is not in the new one, by where it was: found by writing the old
    one again from the new, and holding the two against each other."""
    again, out = format2.record(new), {}
    work, done = new.work, history.finished(new)
    recording = (work.get("files") or {}).get("recording") or (done or {}).get("recording") or {}
    lengths = [m.get("duration") for m in copies.media(new)] + [recording.get("duration"), (new.get("transcript") or {}).get("duration")]
    lost = lambda key, value: out.__setitem__(key, value)
    for key, value in old.items():
        if key in ("filled", "flow"):
            continue
        if key == "places":
            for place, entry in value.items():
                there = again.get("places", {}).get(place, {})
                words = (done or {}).get("unsent", {}).get(place, {})
                for k, v in entry.items():
                    if there.get(k) != v and words.get(k) != v and not (k == "offset" and not v) and not (k == "hidden" and not v) and v not in ("", None):
                        lost(f"places.{place}.{k}", v)
        elif key == "bounds":
            now = work.get("cut_again") if value.get("of") == "whole" else copies.bounds(new)
            if not now or (now["start"], now["end"]) != (value["start"], value["end"]):
                lost(key, value)
        elif key == "duration":
            if value not in lengths:
                lost(key, value)
        elif key == "published":
            if value not in [p.get("when") for p in copies.posts(new)]:
                lost(key, value)
        elif key in FILES:
            for k, v in value.items():
                now = (work.get("files") or {}).get(key, {}).get(k, recording.get(k) if key == "recording" else None)
                if now != v:
                    lost(f"{key}.{k}", v)
        elif key == "loudness":
            if recording.get("loudness") != value:
                lost(key, value)
        elif key == "filed":
            if work.get("filed") != value and recording.get("filed") != value.get("at"):
                lost(key, value)
        elif key == "hidden":
            if value and not records.hidden(new):
                lost(key, value)
        elif again.get(key) != value and not (key == "type" and value == new["type"]):
            lost(key, value)
    flow = old.get("flow") or {}
    kept = progress.steps(new, flow.get("name", ""))
    passed = {a["step"]: a for a in (done or {}).get("approved") or []}
    for key, value in flow.items():
        if key == "steps":
            for step, entry in value.items():
                now = kept.get(step) or {}
                told = passed.get(step) or {}
                for k, v in entry.items():
                    if k in ("showed", "old") and now.get(k) or v in ("", None):
                        continue
                    if now.get(STEP.get(k, k), told.get(k)) != v:
                        lost(f"flow.steps.{step}.{k}", v)
                if not now and not told and step not in ((done or {}).get("steps") or []):
                    lost(f"flow.steps.{step}", entry)
        elif key == "name" and value not in progress.flows(new) and value != (done or {}).get("flow"):
            lost("flow.name", value)
        elif key == "finished" and value != (done or {}).get("at"):
            lost("flow.finished", value)
        elif key == "was" and list(value) != records.ids_before(new):
            lost("flow.was", value)
        elif key in ("stand_in_id", "page") and value and not work.get({"page": "page_stays"}.get(key, key)):
            lost(f"flow.{key}", value)
    sources = {**(new.get("sources") or {}), **(work.get("sources") or {})}
    for part, entry in (old.get("filled") or {}).items():
        name, _, place = part.partition(".")
        names = {"places": [f"media.{contracts.slug(place)}", f"posts.{place}"] if place else [], "wording": [f"posts.{place}.words", f"words.{place}"],
                 "bounds": ["cut_again", f"{copies.WORKING}.sermon_bounds", "transcript.sermon_bounds", *(f"media.{m['id']}.sermon_bounds" for m in copies.media(new))],
                 "altered": ["ai_content"]}.get(name, [part])
        if not any((sources.get(n) or {}).get("at") == entry.get("at") and (sources.get(n) or {}).get("by") == entry.get("by") for n in names):
            lost(f"filled.{part}", entry)
    return out
