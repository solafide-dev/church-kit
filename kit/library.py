"""The library of songs: taking songs in from where the church keeps them, finding the same
one again, and what a person says of two that may be one.

A song is known again by where it was read from and its id there (`copies`), and by nothing
else. Each copy remembers what it gave when it was last read (`seen`), so that reading again
changes only what has changed there: what a tool took from there is taken again, and what
anybody else gave here is left, and said.
"""

from __future__ import annotations

import hashlib
import json

from . import contracts, history, openlyrics, records, songs
from .text import slugify

KIND = "song"
KEPT = ("copies", "apart")  # what the library writes for itself


def every() -> list[dict]:
    return records.every(on=KIND)


def by_id() -> dict[str, dict]:
    return {s["id"]: s for s in every()}


def get(name: str) -> dict:
    """The song called this: its id, or a title only one song has."""
    held = by_id()
    name = name.removeprefix(f"{KIND}/")
    if name in held:
        return held[name]
    found = search(name, list(held.values()))
    exact = [s for s in found if songs.plain_title(name) in songs.titles(s)]
    if len(exact or found) == 1:
        return (exact or found)[0]
    raise SystemExit(f"There is no song {name!r} in the library. `uv run kit songs` lists them." if not found else
                     f"{name!r} may be any of: {', '.join(s['id'] for s in found[:12])}. Use the id.")


def search(text: str, among: list[dict] | None = None) -> list[dict]:
    """The songs with all of these words in a title, a writer's name, a hymnal's number or
    the words sung; those with them in the title come first."""
    wanted = songs.plain(text)
    title, rest = [], []
    for song in every() if among is None else among:
        if wanted in songs.plain(" ".join([song["id"].replace("-", " "), song["title"], *song.get("other_titles", [])])):
            title.append(song)
        elif wanted in songs.plain(" ".join([*(a["name"] for a in song.get("authors") or []), *(f"{h['book']} {h['number']}" for h in song.get("hymnals") or []),
                                             *(" ".join(p["lines"]) for p in song.get("parts") or [])])):
            rest.append(song)
    return title + rest


def _digest(value) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]


def _name(piece: str) -> str:
    return contracts.pieces()[piece].title.lower()


def _copy(song: dict, source: dict) -> dict | None:
    return next((c for c in song.get("copies") or [] if (c["at"], c["id"]) == (source["at"], source["id"])), None)


# Taking songs in ----------------------------------------------------------------------------


def _came_back(song: dict, item: dict) -> dict:
    """What has changed in a song's own file since it was made from the library: only the
    pieces a file can hold and that are not what it was given, with the parts called by their
    own ids again."""
    wanted = item.get("arrangement")
    if wanted not in [w["id"] for w in song.get("arrangements") or []]:
        wanted = None
    given = openlyrics.read(openlyrics.write({k: v for k, v in song.items()}, wanted, when="2000-01-01T00:00:00+00:00", program="-"))["song"]
    got = dict(item["pieces"])
    way, was = dict((got.get("arrangements") or [{}])[0]), dict((given.get("arrangements") or [{}])[0])
    for gone in ("key", "tempo"):  # OpenLP lets these go: a file without them says nothing of them
        if gone not in way and gone in was:
            way[gone] = was[gone]
    if way.get("order") or was.get("order") or way != was:
        got["arrangements"] = [{**was, **way}] if way else []
    if "language" not in got and "language" in given:
        got["language"] = given["language"]
    if len(given.get("other_titles") or []) > 1 and got.get("other_titles") == given["other_titles"][-1:]:
        got["other_titles"] = given["other_titles"]
    changed = {k: v for k, v in got.items() if v != given.get(k)}
    ours = {there: here for here, there in openlyrics.names_for(song.get("parts") or []).items()}
    if "parts" in changed:
        held = {p["id"]: p for p in song.get("parts") or []}
        parts = []
        for part in changed["parts"]:
            mine = held.get(ours.get(part["id"], ""))
            same = next((p for p in given.get("parts") or [] if p["id"] == part["id"]), None)
            if mine and same:  # what the file says differently of it, over what we have
                told = {k: v for k, v in part.items() if k != "id" and v != same.get(k)}
                parts.append({**{k: v for k, v in mine.items() if k in part or k not in same}, **told})
            else:
                parts.append({**part, "id": _free(part["id"], {*held, *(p["id"] for p in parts)})})
                ours[part["id"]] = parts[-1]["id"]
        changed["parts"] = parts
    if "arrangements" in changed and changed["arrangements"]:
        new = dict(changed["arrangements"][0])
        if new.get("order"):
            new["order"] = [ours.get(i, i) for i in new["order"]]
        ways = [dict(w) for w in song.get("arrangements") or []]
        at = next((n for n, w in enumerate(ways) if w["id"] == (wanted or w["id"])), None)
        if at is None:
            ways.append(new)
        else:
            ways[at] = {**ways[at], **{k: v for k, v in new.items() if k not in ("id", "name")}}
        changed["arrangements"] = ways
    return changed


def _free(base: str, used) -> str:
    return next(c for c in (base, *(f"{base}-{n}" for n in range(2, len(used) + 3))) if c not in used)


def take_in(found: list[dict], tool: str, by: str = "tool") -> dict:
    """Write a record for each song found, or take what is new for the one it is. Each found
    has `pieces`, in the shape of a song; `copy`, {"at", "id"}: where it was read from and
    its id there; `said`, what a person should know of how it was read; and, for a file that
    was made from the library, `song` and `arrangement`, which it says it is of."""
    for item in found:  # everything is checked before anything is written
        item["pieces"] = {k: v for k, v in item["pieces"].items() if v not in (None, "", [], {})}
        spot = f"{item['copy']['id']} ({item['pieces'].get('title') or 'no title'})"
        reasons = [] if item["pieces"].get("title") else [f"{spot}: has no title"]
        for piece, value in item["pieces"].items():
            reasons += [f"{spot}: {r}" for r in ([f"{piece!r} is not something a song has."] if piece not in contracts.types()[KIND].pieces or piece in KEPT
                                                 else contracts.validate(piece, value))]
        if reasons:
            raise ValueError("\n".join([*reasons, *(f"{spot}: {p}" for p in songs.problems(item["pieces"]))]))
    held, at = by_id(), history.now()
    result: dict = {"added": 0, "updated": 0, "records": [], "changed": {}, "said": [], "asked": []}
    added = []
    for item in found:
        pieces, source = item["pieces"], item["copy"]
        song = next((s for s in held.values() if _copy(s, source)), None)
        own = song is None and item.get("song") in held or song is not None and item.get("song") == song["id"]
        if song is None and own:
            song = held[item["song"]]
        for text in item.get("said") or []:
            if song is None:
                result["said"].append(f"{pieces['title']}: {text}")
        if song is None:
            song = records.new(KIND, _free(slugify(pieces["title"]) or "song", held))
            for piece, value in pieces.items():
                song[piece] = value
                history.set_source(song, piece, by, tool, at=at)
            song["copies"] = [{**source, "fetched": at, "seen": {p: _digest(v) for p, v in pieces.items()}}]
            history.add(song, "made", by=by, tool=tool, at=at)
            records.save(song)
            held[song["id"]] = song
            added.append(song)
            result["added"] += 1
            result["records"].append(song)
            continue
        copy = _copy(song, source)
        before = json.dumps(song, sort_keys=True)
        if copy is None:
            copy = {**source, "fetched": at, "seen": {}}
            song.setdefault("copies", []).append(copy)
        seen, changed, left = copy.setdefault("seen", {}), [], []
        news = _came_back(song, item) if own else pieces
        for piece, value in news.items():
            if piece in song and seen.get(piece) == _digest(pieces[piece]):
                continue  # it says there what it said before
            if piece in song and song[piece] == value:
                continue
            if piece in song and history.source(song, piece).get("tool") != tool:
                left.append(piece)  # somebody else's word, or another collection's
                continue
            was = song.get(piece)
            song[piece] = value
            history.set_source(song, piece, by, tool, at=at)
            history.changed(song, piece, was, by=by, tool=tool, at=at)
            changed.append(piece)
        gone = [p for p in seen if p not in pieces and p in song] if not own else []
        for piece in gone:
            result["said"].append(f"{KIND}/{song['id']}: its {_name(piece)} is no longer at {source['at']}. It is kept here.")
        copy["seen"] = {p: _digest(v) for p, v in pieces.items()}
        if wrong := songs.problems(song):  # an order from one place over parts from another
            song.clear()
            song.update(json.loads(before))
            result["said"].append(f"{KIND}/{song['id']}: what is new at {source['at']} was not taken, because it does not fit what is here: {' '.join(wrong)}")
            continue
        if left:
            result["said"].append(f"{KIND}/{song['id']}: its {' and '.join(map(_name, left))} {'is' if len(left) == 1 else 'are'} not the same at {source['at']} ({source['id']}). "
                                  f"What is here was given by {_who(song, left[0])}, and is left. To have what is there: "
                                  + "; ".join(f"uv run kit unset {KIND}/{song['id']} {p}" for p in left) + ", and read again.")
        if json.dumps(song, sort_keys=True) != before:
            if changed:
                copy["fetched"] = at
            records.save(song)
        result["records"].append(song)
        if changed:
            result["updated"] += 1
            result["changed"][records.ref(song)] = changed
    if added:
        result["asked"] = [question(a, b, why) for a, b, why in songs.alike(list(held.values()), added)]
    return result


def _who(song: dict, piece: str) -> str:
    note = history.source(song, piece)
    return "a person" if note.get("by", "person") == "person" else f"the tool {note.get('tool', '')}"


# Two that may be one -------------------------------------------------------------------------


def question(a: dict, b: dict, why: str) -> str:
    """What a person is asked of two songs, with a command for each answer."""
    told = "; ".join(songs.differences(a, b))
    return (f"{a['title']} ({a['id']}) and {b['title']} ({b['id']}) may be one song: {why}." + (f" They differ in {told}." if told else "")
            + f" If they are one: uv run kit songs --same {a['id']} {b['id']}. If not: uv run kit songs --apart {a['id']} {b['id']}")


def _matched(keep: dict, other: dict) -> dict[str, str] | None:
    """The other's parts by the ids of the same words here. None when one has no match."""
    here = {songs.plain(" ".join(p["lines"])): p["id"] for p in keep.get("parts") or []}
    out = {p["id"]: here.get(songs.plain(" ".join(p["lines"]))) for p in other.get("parts") or []}
    return None if None in out.values() else out


def join(keep: dict, other: dict, words: dict | None = None, note: str = "") -> list[str]:
    """Make two songs one, on a person's word: `keep` stays, with what only the other had, and
    the services that pointed to the other point to it. `words` is the one of them whose words
    are used, when they are not the same. Returns what was done, in lines to print."""
    if keep["id"] == other["id"]:
        raise SystemExit(f"{keep['id']} is one song already.")
    said, at = [], history.now()
    words = words or keep
    if words is other or not keep.get("parts") and other.get("parts"):
        # The other's words and orders, and ours beside them where the words are the same.
        text, beside = other, keep
    else:
        text, beside = keep, other
    ids = _matched(text, beside)
    if beside.get("parts") and ids is None:
        said.append(f"The words of {text['id']} are used. Those of {beside['id']} that are not the same are not in the song any more; the repository's history has them.")
    ways = [dict(w) for w in text.get("arrangements") or []]
    for way in beside.get("arrangements") or []:
        way = dict(way)
        if way.get("order"):
            if ids is None:
                said.append(f"The order of {beside['id']}'s arrangement {way['id']!r} is not kept, because its words are not.")
                del way["order"]
            else:
                way["order"] = [ids[i] for i in way["order"]]
        same = next((w for w in ways if all(w.get(k) == v or w.get(k) is None for k, v in way.items() if k not in ("id", "name"))), None)
        if same is not None:
            same.update({k: v for k, v in way.items() if k not in ("id", "name") and same.get(k) is None})
        elif set(way) - {"id", "name"}:
            way["id"] = _free(way["id"], {w["id"] for w in ways})
            ways.append(way)
    before = {p: keep.get(p) for p in contracts.types()[KIND].pieces}
    source = lambda song, piece: history.source(song, piece) or {"by": "person", "at": at, "kit": history.kit()}
    if text is not keep and other.get("parts"):
        keep["parts"] = other["parts"]
        keep.setdefault("sources", {})["parts"] = dict(source(other, "parts"))
    if ways and ways != keep.get("arrangements"):
        keep["arrangements"] = ways
        history.set_source(keep, "arrangements", "person", at=at)
    for piece in contracts.types()[KIND].pieces:
        if piece in (*KEPT, "parts", "arrangements") or piece not in other:
            continue
        if piece not in keep:
            keep[piece] = other[piece]
            keep.setdefault("sources", {})[piece] = dict(source(other, piece))
        elif isinstance(keep[piece], list):
            if more := [v for v in other[piece] if v not in keep[piece]]:
                keep[piece] = [*keep[piece], *more]
                history.set_source(keep, piece, "person", at=at)
        elif piece == "notes" and other["notes"] not in keep["notes"]:
            keep["notes"] = f"{keep['notes']}\n\n{other['notes']}"
            history.set_source(keep, "notes", "person", at=at)
        elif piece != "title" and keep[piece] != other[piece]:
            said.append(f"Its {_name(piece)} stays {json.dumps(keep[piece], ensure_ascii=False)}; {other['id']} had {json.dumps(other[piece], ensure_ascii=False)}.")
    if songs.plain(other["title"]) != songs.plain(keep["title"]) and other["title"] not in keep.get("other_titles", []):
        keep["other_titles"] = [*keep.get("other_titles", []), other["title"]]
        history.set_source(keep, "other_titles", "person", at=at)
    keep["copies"] = [*(keep.get("copies") or []), *(other.get("copies") or [])]
    if not keep["copies"]:
        del keep["copies"]
    if apart := sorted({*(keep.get("apart") or []), *(other.get("apart") or [])} - {keep["id"], other["id"]}):
        keep["apart"] = apart
    parts = [p for p, was in before.items() if keep.get(p) != was and p not in KEPT]
    was_at = ", ".join(f"{c['at']} {c['id']}" for c in other.get("copies") or [])
    history.add(keep, "changed", by="person", at=at, parts=parts,
                note=" ".join(filter(None, [f"Joined with {other['id']}{f' ({was_at})' if was_at else ''}.", note])))
    if wrong := songs.problems(keep):
        raise SystemExit("\n".join(["They were not joined:", *wrong]))
    moved = _point(other["id"], keep["id"], {w["id"] for w in keep.get("arrangements") or []})
    records.save(keep)
    records.remove(other)
    for song in every():
        if other["id"] in (song.get("apart") or []):
            song["apart"] = sorted({keep["id"] if i == other["id"] else i for i in song["apart"]} - {song["id"]})
            records.save(song)
    said.insert(0, f"{keep['title']} ({KIND}/{keep['id']}) is now one song, and {other['id']} is part of it."
                + (f" {len(moved)} order{'s' if len(moved) > 1 else ''} of service that had {other['id']} now {'have' if len(moved) > 1 else 'has'} {keep['id']}." if moved else ""))
    return said


def _point(old: str, new: str, ways: set[str]) -> list[str]:
    """Point every service and saved order from one song to another."""
    moved = []
    for kind in [k for k, t in contracts.types().items() if "lines" in t.pieces]:
        for record in records.every(on=kind):
            hit = False
            for entry in (*(record.get("lines") or []), *(record.get("songs") or {}).values()):
                if entry.get("song") == old:
                    entry["song"], hit = new, True
                    if entry.get("arrangement") and entry["arrangement"] not in ways:
                        del entry["arrangement"]
            if hit:
                records.save(record)
                moved.append(records.ref(record))
    return moved


def apart(a: dict, b: dict) -> None:
    """Write down that a person said these are two songs, so that nobody is asked again."""
    for song, other in ((a, b), (b, a)):
        if other["id"] not in (song.get("apart") or []):
            song["apart"] = sorted([*(song.get("apart") or []), other["id"]])
            history.set_source(song, "apart", "person")
            records.save(song)


def sung_on(song_id: str) -> list[tuple[str, dict]]:
    """The services it is in, each with the line: the newest first."""
    out = []
    for service in records.every(on="service"):
        for entry in (*(service.get("lines") or []), *(service.get("songs") or {}).values()):
            if entry.get("song") == song_id:
                out.append((service.get("date", ""), {**entry, "service": records.ref(service), "name": service.get("name", "")}))
    return sorted(out, key=lambda o: o[0], reverse=True)
