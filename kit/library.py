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

from . import aside, contracts, history, openlyrics, progress, records, services, songs
from .text import slugify

KIND = "song"
MANY = 10  # pairs asked about as songs are read in; the rest are a command away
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
    raise SystemExit(f"There is no song {name!r} in the library. `churchkit songs` lists them." if not found else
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


def _alike(song: dict, pieces: dict) -> bool:
    """Whether what a file holds can be this song, changed since: it has its title or some of its words."""
    words = lambda s: {songs.plain(line) for p in s.get("parts") or [] for line in p["lines"] if line.strip()}
    return songs.plain(song["title"]) == songs.plain(pieces["title"]) or bool(words(song) & words(pieces))


def take_in(found: list[dict], tool: str, by: str = "tool") -> dict:
    """Write a record for each song found, or take what is new for the one it is. Each found
    has `pieces`, in the shape of a song; `copy`, {"at", "id"}: where it was read from and
    its id there; `by_name`, when that id is only the name of a file; `said`, what a person should know of how it was read; and, for a file that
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
    result: dict = {"added": 0, "updated": 0, "records": [], "changed": {}, "said": []}
    added = []
    for item in found:
        pieces, source = item["pieces"], item["copy"]
        song = next((s for s in held.values() if _copy(s, source)), None)
        if song and item.get("by_name") and item.get("song") != song["id"] and not _alike(song, pieces):
            song = None  # another song, in a file of the same name
            source = item["copy"] = {**source, "id": _free(source["id"], {c["id"] for s in held.values() for c in s.get("copies") or [] if c["at"] == source["at"]})}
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
                                  f"What is here was given by {_who(song, left[0])}, and is left. To have what is there, ask first, and when they have said yes: "
                                  + "; ".join(f"churchkit unset {KIND}/{song['id']} {p} --replace" for p in left) + ", and read again.")
        if json.dumps(song, sort_keys=True) != before:
            if changed:
                copy["fetched"] = at
            records.save(song)
        if changed:
            result["records"].append(song)
            result["updated"] += 1
            result["changed"][records.ref(song)] = changed
    if added:
        pairs = songs.alike(list(held.values()), added)
        result["said"] += [question(a, b, why) for a, b, why in pairs[:MANY]]
        if len(pairs) > MANY:
            result["said"].append(f"{len(pairs) - MANY} more pairs may be one song. `churchkit songs --alike` lists them all, with how they differ")
    return result


def _who(song: dict, piece: str) -> str:
    note = history.source(song, piece)
    return "a person" if note.get("by", "person") == "person" else f"the tool {note.get('tool', '')}"


# Two that may be one -------------------------------------------------------------------------


def question(a: dict, b: dict, why: str) -> str:
    """What a person is asked of two songs, with a command for each answer."""
    told = "; ".join(songs.differences(a, b))
    return (f"{a['title']} ({a['id']}) and {b['title']} ({b['id']}) may be one song: {why}." + (f" They differ in {told}." if told else "")
            + f" If they are one: churchkit songs --same {a['id']} {b['id']}. If not: churchkit songs --apart {a['id']} {b['id']}")


def to_ask() -> list[str]:
    """What `churchkit next` says of the library: that pairs wait for a person's word."""
    many = len(songs.alike(every()))
    return [f"songs: {many} pair{'s' if many > 1 else ''} in the library may be one song, and a person says. `churchkit songs --alike` lists them, with a command for each answer."] if many else []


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
        said.append(f"The words of {text['id']} are used. Those of {beside['id']} that are not the same are not in the song any more; as it was, it is kept in work/dropped/.")
        if beside is keep:
            aside.keep(records.path_for(records.ref(keep)))
    ways = [dict(w) for w in text.get("arrangements") or []]
    called = {text["id"]: {w["id"]: w["id"] for w in ways}, beside["id"]: {}}  # each song's arrangements, by what they are called now
    for way in beside.get("arrangements") or []:
        way, was = dict(way), way["id"]
        if way.get("order"):
            if ids is None:
                said.append(f"The order of {beside['id']}'s arrangement {way['id']!r} is not kept, because its words are not.")
                del way["order"]
            else:
                way["order"] = [ids[i] for i in way["order"]]
        same = next((w for w in ways if all(w.get(k) == v or w.get(k) is None for k, v in way.items() if k not in ("id", "name"))), None)
        if same is not None:
            same.update({k: v for k, v in way.items() if k not in ("id", "name") and same.get(k) is None})
            called[beside["id"]][was] = same["id"]
        elif set(way) - {"id", "name"}:
            way["id"] = _free(way["id"], {w["id"] for w in ways})
            ways.append(way)
            called[beside["id"]][was] = way["id"]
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
    records.save(keep)
    moved = _point(other["id"], keep["id"], called)
    aside.keep(records.path_for(records.ref(other)))
    records.path_for(records.ref(other)).unlink(missing_ok=True)  # git keeps it, and the history says so
    progress.path_for(records.ref(other)).unlink(missing_ok=True)
    for song in every():
        if other["id"] in (song.get("apart") or []):
            song["apart"] = sorted({keep["id"] if i == other["id"] else i for i in song["apart"]} - {song["id"]})
            records.save(song)
    said.insert(0, f"{keep['title']} ({KIND}/{keep['id']}) is now one song, and {other['id']} is part of it."
                + (f" {len(moved)} order{'s' if len(moved) > 1 else ''} of service that had {other['id']} now {'have' if len(moved) > 1 else 'has'} {keep['id']}." if moved else ""))
    return said


def _point(old: str, new: str, called: dict[str, dict[str, str]]) -> list[str]:
    """Point every service and saved order from one song to another, and each line to the
    arrangement it had: `called` says what each song's arrangements are called now. Returns
    those that had the old one."""
    moved = []
    for kind in [k for k, t in contracts.types().items() if "lines" in t.pieces]:
        for record in records.every(on=kind):
            hit = had = False
            for entry in (*(record.get("lines") or []), *(record.get("songs") or {}).values()):
                if entry.get("song") not in (old, new):
                    continue
                way = called[entry["song"]].get(entry.get("arrangement"))
                if entry["song"] == new and way in (None, entry.get("arrangement")):
                    continue
                hit, had, entry["song"] = True, had or entry["song"] == old, new
                if way:
                    entry["arrangement"] = way
                else:
                    entry.pop("arrangement", None)
            if hit:
                records.save(record)
            if had:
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


# A service's songs ------------------------------------------------------------------------------


def find_for(lines: list[dict], before: dict | None, held: list[dict]) -> tuple[dict, list[str]]:
    """Which song of the library each song in an order of service is, by its title there, and
    what a person should know. A title that more than one song has is asked about."""
    out: dict[str, dict] = {}
    said: list[str] = []
    ids = {s["id"] for s in held}
    for line in lines:
        name = services.song_name(line)
        if not services.is_song(line) or name in out:
            continue
        had = (before or {}).get(name) or {}
        if isinstance(line.get("song"), str):
            out[name] = {**{k: line[k] for k in ("song", "arrangement", "key") if line.get(k)}, **({"sung": had["sung"]} if had.get("sung") and had["song"] == line["song"] else {})}
            continue
        if had.get("chosen") and had["song"] in ids:
            out[name] = had
            continue
        alike = [s for s in held if songs.plain_title(name) in songs.titles(s)]
        exact = [s for s in alike if songs.plain(name) == songs.plain(s["title"])]
        one = exact if len(exact) == 1 else alike
        if len(one) == 1:
            day = {"key": services.known(line)["key"]} if services.known(line).get("key") else {}
            out[name] = {**(had if had.get("song") == one[0]["id"] else {}), "song": one[0]["id"], **day}
        elif one:
            said.append(f"The library has {len(one)} songs called {name!r}: {', '.join(s['id'] for s in one)}. Ask which is sung, then: "
                        f"churchkit songs --for SERVICE \"{name}\" ID")
        elif not services.known(line).get("verses"):
            said.append(f"The song {name!r} is not in the library, so only what the order says of it is used. To add it, read it in "
                        "(churchkit start songs), or say which song it is, if it has another title there: "
                        f"churchkit songs --for SERVICE \"{name}\" ID")
    return out, said


def as_sung(line_songs: dict, held: dict[str, dict]) -> dict:
    """The songs of a service with what was sung written down in each that does not have it."""
    out = {}
    for name, entry in line_songs.items():
        song = held.get(entry["song"])
        if song and not entry.get("sung"):
            way = next((w for w in song.get("arrangements") or [] if w["id"] == entry.get("arrangement")), songs.arrangement(song))
            sung = {k: v for k, v in (("arrangement", way.get("id")), ("order", way.get("order") or [p["id"] for p in song.get("parts") or []]),
                                      ("key", entry.get("key") or way.get("key"))) if v}
            entry = {**entry, **({"sung": sung} if sung else {})}
        out[name] = entry
    return out


def marks(held: dict | list) -> dict[str, str]:
    """A mark for each song of the library that a service names, which changes when what is
    printed or shown of the song does."""
    wanted = sorted({e["song"] for e in (held.values() if isinstance(held, dict) else held) if isinstance(e, dict) and isinstance(e.get("song"), str)})
    if not wanted:
        return {}
    out = {}
    for name in wanted:
        path = records.path_for(f"{KIND}/{name}")
        if path.exists():
            song = records.read(f"{KIND}/{name}")
            out[name] = _digest([song.get(p) for p in ("title", "authors", "copyright", "ccli", "hymnals", "tune", "parts", "arrangements")])
    return out


# OpenLP -----------------------------------------------------------------------------------------


def write_openlp(song: dict, folder, wanted: str | None = None):
    """Write a song's file for OpenLP in a folder. Returns its path, and what the song has
    that the file, or OpenLP, does not keep."""
    way = songs.arrangement(song, wanted)
    first = not way or way == songs.arrangement(song)
    when = (history.lines(song) or [{}])[-1].get("at") or history.now()
    path = folder / f"{song['id']}{'' if first else '--' + way['id']}.xml"
    folder.mkdir(parents=True, exist_ok=True)
    path.write_text(openlyrics.write(song, way.get("id"), when=when, program=f"ChurchKit {history.kit()}"), encoding="utf-8", newline="\n")
    said = {**openlyrics.NOT_IN_A_FILE, **openlyrics.NOT_KEPT_BY_OPENLP}
    return path, [said[name] for name in openlyrics.left_out(song, way.get("id"))]


def openlp_folder(folder, chosen: list[dict]) -> tuple[int, dict[str, int]]:
    """Write a file for every arrangement of these songs. Returns how many files, and for how
    many songs each thing is left out."""
    count, left = 0, {}
    for song in chosen:
        lost: set[str] = set()
        for way in song.get("arrangements") or [{}]:
            _, out = write_openlp(song, folder, way.get("id"))
            count += 1
            lost.update(out)
        for name in lost - {openlyrics.NOT_IN_A_FILE["arrangements"]}:
            left[name] = left.get(name, 0) + 1
    return count, left


# The command ---------------------------------------------------------------------------------------


def _row(song: dict) -> str:
    who = ", ".join(dict.fromkeys(a["name"] for a in song.get("authors") or []))
    ways = [w.get("name") or w["id"] for w in song.get("arrangements") or []]
    told = [who, f"{len(song['parts'])} part{'s' if len(song['parts']) > 1 else ''}" if song.get("parts") else "no words", f"sung {len(ways)} ways: {', '.join(ways)}" if len(ways) > 1 else ""]
    return f"{song['id']:<44} {song['title']}" + "".join(f" \u00b7 {t}" for t in told if t)


def command(args) -> int:
    """`churchkit songs`: list them, find one, and answer what is asked of two that may be one."""
    if args.same:
        a, b = map(get, args.same)
        words = get(args.words) if args.words else None
        if words is not None and words["id"] not in (a["id"], b["id"]):
            raise SystemExit("--words names one of the two: the one whose words are used.")
        told = [d for d in songs.differences(a, b) if d.startswith("words: ")] if a.get("parts") and b.get("parts") else []  # where one alone has words, those are used
        if told and words is None:
            raise SystemExit(f"Their words are not the same ({told[0].removeprefix('words: ')}). Say whose are used, with --words {a['id']} or --words {b['id']}. "
                             f"`churchkit show song/{a['id']}` shows one of them.")
        print("\n".join(join(a, b, (b if words is not None and words["id"] == b["id"] else a), args.note or "")))
        return 0
    if args.apart:
        a, b = map(get, args.apart)
        apart(a, b)
        print(f"{a['id']} and {b['id']} are two songs. Nobody is asked about them again.")
        return 0
    if args.alike:
        pairs = songs.alike(every())
        for a, b, why in pairs:
            print(f"- {question(a, b, why)}")
        print(f"{len(pairs)} pair{'s' if len(pairs) != 1 else ''} may be one song. A person says." if pairs else "No two songs look like one.")
        return 0
    if args.service:
        reference, title, name = args.service
        return _say_which(reference, title, name, args.arrangement)
    chosen = search(" ".join(args.words_to_find)) if args.words_to_find else every()
    if args.openlp:
        from pathlib import Path

        folder = Path(args.openlp).expanduser().resolve()
        count, left = openlp_folder(folder, chosen)
        print(f"{count} file{'s' if count != 1 else ''} for {len(chosen)} song{'s' if len(chosen) != 1 else ''} in {folder}. In OpenLP: File, Import, Song, OpenLyrics.")
        for name, many in sorted(left.items(), key=lambda i: -i[1]):
            print(f"  not in the files, or not kept by OpenLP, for {many}: {name}")
        return 0
    if len(chosen) == 1 and args.words_to_find:
        song = chosen[0]
        print(_row(song))
        for day, line in sung_on(song["id"]):
            key = (line.get("sung") or {}).get("key") or line.get("key")
            print(f"  {day}  {line['name']}{f', in {key}' if key else ''}")
        return 0
    for song in sorted(chosen, key=lambda s: songs.plain_title(s["title"])):
        print(_row(song))
    print(f"{len(chosen)} song{'s' if len(chosen) != 1 else ''}." if chosen else "No song in the library has that." if args.words_to_find else
          "The library has no songs yet. To read some in, copy flows/examples/songs.toml to flows/, and run `churchkit start songs`.")
    return 0


def _say_which(reference: str, title: str, name: str, way: str | None) -> int:
    """Write down a person's word for which song a line of a service is."""
    from .cli import _sermon

    service = _sermon(reference if "/" in reference else f"service/{reference}")
    song = get(name)
    lines = [line for line in service.get("lines") or [] if services.song_name(line) == title]
    if not lines:
        there = ", ".join(repr(services.song_name(line)) for line in service.get("lines") or [] if services.is_song(line))
        raise SystemExit(f"{records.ref(service)} has no line called {title!r}. Its songs: {there or 'none'}.")
    if way and way not in [w["id"] for w in song.get("arrangements") or []]:
        raise SystemExit(f"{song['id']} has no arrangement {way!r}. It has: {', '.join(w['id'] for w in song.get('arrangements') or []) or 'none'}.")
    entry = {"song": song["id"], **({"arrangement": way} if way else {}), "chosen": True}
    service["songs"] = {**(service.get("songs") or {}), title: entry}
    history.set_source(service, "songs", "tool", "songs-from-library")
    records.save(service)
    print(f"{records.ref(service)}: {title!r} is {song['title']} ({song['id']}){f', {way}' if way else ''}. `churchkit go` makes again what shows it.")
    return 0
