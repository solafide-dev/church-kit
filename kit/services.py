"""An order of service: what every tool that reads or makes one shares.

A service is a dictionary with a date, a name and `lines`, each line in the shape
contracts/pieces/lines.json gives. Nothing here guesses: what a line does not say is
reported as a gap, never filled in.
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from . import ROOT
from .bible import VERSIONS, passage_notes, passage_words

# Translations whose publishers forbid their words being kept or worked on by a program.
# See AGENTS.md, "No ESV text, anywhere".
NEVER = ("esv", "english standard version")

PEOPLE = "all"  # who says a part, when it is everyone


def long_date(iso: str) -> str:
    day = date.fromisoformat(iso)
    return f"{day:%A}, {day:%B} {day.day}, {day.year}"


def clock(time: str) -> str:
    """"18:30" as "6:30 pm"."""
    hour, minute = map(int, time.split(":"))
    return f"{hour % 12 or 12}:{minute:02} {'am' if hour < 12 else 'pm'}"


def times(service: dict) -> str:
    """When it begins, each time it is held: "9:00 am and 10:30 am"."""
    at = [clock(t) for t in sorted({service.get("time"), *(service.get("also_at") or [])} - {None})]
    return " and ".join(filter(None, [", ".join(at[:-1]), at[-1]])) if at else ""


def when(service: dict) -> str:
    return ", ".join(filter(None, [long_date(service["date"]), times(service)]))


def detail(line: dict) -> str:
    """What stands beside a line's label: its title and its passage, unless the label
    already says so."""
    label = line["label"].casefold()
    return ", ".join(v for v in (line.get("title"), line.get("passage")) if v and v.casefold() not in label)


def who(part: dict) -> str:
    """Who says a part, as it is printed: "Leader", "All", "Reader 2". Empty when nobody is named."""
    name = part.get("who", "").strip()
    return name[:1].upper() + name[1:]


def peoples(part: dict) -> bool:
    return part.get("who", "").strip().casefold() == PEOPLE


def known(line: dict) -> dict:
    """What a line itself says of its song. {} for one that names a song of the library."""
    song = line.get("song")
    return song if isinstance(song, dict) else {}


def in_hymnals(line: dict, book: str = "") -> str:
    """Where a song is in the hymnals the people hold, with its tune, as it is printed:
    "Trinity Hymnal 100 (NICAEA)". Its line's own come before the library's; `book` names the
    one hymnal the church uses, for a song that is in several."""
    song = line.get("sings") or {}
    held = line.get("hymnals") or song.get("hymnals") or []
    held = [h for h in held if h["book"].casefold() == book.strip().casefold()] or held if book.strip() else held
    tune = (line.get("tune") or song.get("tune") or {}).get("name", "")
    return " ".join(filter(None, [", ".join(f"{h['book']} {h['number']}" for h in held), f"({tune})" if tune else ""]))


def part_name(name: str) -> str:
    """The heading of a part of a song, written one way: "VERSE 1" is "Verse 1"."""
    name = " ".join(name.split())
    return re.sub(r"[^\W\d_][\w'\u2019]*", lambda word: word[0].capitalize(), name) if name.isupper() or name.islower() else name


def sings(line: dict, library: dict[str, dict] | None = None) -> dict:
    """What is sung at a line, wherever its song is kept: `parts`, in the order they are
    sung, each with whether it has come before; `credits`, whose it is; and its `copyright`,
    `ccli`, `hymnals` and `tune`. {} for a line with nothing known of a song. A song of the
    library is `song` on the line (its id), with the arrangement of the day."""
    from . import songs

    if isinstance(line.get("song"), str):
        held = (library or {}).get(line["song"])
        if held is None:
            return {}
        day = line.get("sung") or {}
        try:
            way = songs.arrangement(held, day.get("arrangement") or line.get("arrangement"))
        except ValueError:  # `problems` has said so
            way = songs.arrangement(held)
        order = day.get("order") or way.get("order")
        return {"parts": songs.sung(held, order), "credits": songs.credits(held), "key": day.get("key") or line.get("key") or way.get("key", ""),
                **{k: held[k] for k in ("copyright", "ccli", "hymnals", "tune") if held.get(k)}}
    song = known(line)
    if not song:
        return {}
    parts = [{"id": part_name(v["name"]).casefold(), "label": part_name(v["name"]), "lines": v["text"].strip().splitlines()} for v in song.get("verses") or []]
    credits = [text for text in (song.get("composers"), song.get("copyright"), song.get("ccli") and f"CCLI Song No. {song['ccli']}") if text]
    return {"parts": songs.sung({"parts": parts}, [part_name(n).casefold() for n in song.get("order") or []]), "credits": credits,
            **{k: song[k] for k in ("copyright", "ccli", "key") if song.get(k)}}


def licence(service: dict, number: str) -> str:
    """The church's licence line, when a song here is under one."""
    under = any((line.get("sings") or {}).get("ccli") for line in service["lines"])
    return f"CCLI Licence No. {number}" if number and under else ""


def translations(lines: list[dict]) -> list[str]:
    """The full names of the translations whose words these lines hold."""
    used = dict.fromkeys(line["version"] for line in lines if line.get("words") and line.get("version"))
    return [VERSIONS.get(v.casefold(), v) for v in used]


def problems(lines: list[dict]) -> list[str]:
    """What is wrong with lines that fit their shape. Whether a song they name is in the
    library is another matter: see `not_in_library`."""
    out = []
    for n, line in enumerate(lines, 1):
        spot = f"line {n} ({line['label']})"
        if line.get("words") and line.get("version", "").strip().casefold() in NEVER:
            out.append(f"{spot}: holds the words of the ESV, which its publisher does not allow. Take the words out and "
                       "keep the passage: the tool words-for-service finds it in a free translation.")
        song = known(line)
        named = [part_name(v["name"]).casefold() for v in song.get("verses") or []]
        if len(set(named)) != len(named):
            out.append(f"{spot}: two parts of the song have the same heading. Give each its own.")
        for name in song.get("order") or []:
            if part_name(name).casefold() not in named:
                out.append(f"{spot}: the order names {name!r}, and the song has no part headed that.")
    return out


def not_in_library(service: dict, library: dict[str, dict]) -> list[str]:
    """The songs and arrangements a service names and the library does not have."""
    out = []
    for name, entry in (*((song_name(line), line) for line in service.get("lines") or []), *(service.get("songs") or {}).items()):
        song = entry.get("song")
        if not isinstance(song, str):
            continue
        ways = [w["id"] for w in library[song].get("arrangements") or []] if song in library else []
        if song not in library:
            out.append(f"{name}: the library has no song {song!r}. `churchkit songs` lists them")
        for way in (entry.get("arrangement"), (entry.get("sung") or {}).get("arrangement")):
            if song in library and way and way not in ways:
                out.append(f"{name}: {song} has no arrangement {way!r}. It has: {', '.join(ways) or 'none'}")
        if song in library and (missing := [i for i in (entry.get("sung") or {}).get("order") or [] if i not in [p["id"] for p in library[song].get("parts") or []]]):
            out.append(f"{name}: what was sung names {', '.join(map(repr, dict.fromkeys(missing)))}, and {song} has no such part")
    return out


def gaps(service: dict, songs: bool = True) -> list[str]:
    """What a person may still want to give, in plain words. `songs` is whether the words of
    the songs are shown, so that a song without any is a gap."""
    out = []
    for line in service.get("lines") or []:
        label, kind, song = line["label"], line.get("kind"), line.get("sings") or sings(line)
        if kind == "sermon":
            missing = [word for key, word in (("title", "title"), ("passage", "passage"), ("led_by", "preacher")) if not line.get(key)]
            if missing:
                out.append(f"{label} has no {' or '.join(missing)}")
        elif kind == "song" and not song.get("parts"):
            if songs:
                out.append(f"The song \"{song_name(line)}\" has no words, so only its title is shown. The church can add its words "
                           "where it keeps its songs and have the service read again, give them to you, or leave it as it is")
        elif kind in ("scripture", "reading") and not (line.get("passage") or line.get("words") or line.get("title")):
            out.append(f"{label} has no passage")
        elif kind in ("creed", "confession", "response") and not line.get("words"):
            out.append(f"{label} has no words")
    return out


def rights(service: dict, number: str, setting: str) -> list[str]:
    """What the slides or pages that show the words of songs do not say about whose they
    are. `number` is the church's licence number, and `setting` where it would be written."""
    shown = {song_name(line): line["sings"] for line in service["lines"] if (line.get("sings") or {}).get("parts")}
    out = []
    if unsaid := [f'"{name}"' for name, song in shown.items() if not song.get("copyright")]:
        out.append(f"No copyright line is shown with {', '.join(unsaid)}, because none is known. The church can add it where it keeps "
                   "its songs, or write \"Public domain\" there for a song that is, and have the service read again")
    if not number and any("public domain" not in song.get("copyright", "").casefold() for song in shown.values()):
        out.append("No licence number is shown with the songs, because none is set. Showing the words of a song in copyright needs a "
                   f"licence. If the church has one, write its number as `ccli_licence` in {setting}")
    return out


def lines_apart(here: list[dict], there: list[dict], place: str) -> str:
    """How two orders differ, line by line, in the words of their labels."""
    from difflib import SequenceMatcher

    names = lambda lines: ", ".join(f'"{line["label"]}"' for line in lines)
    out = []
    for what, a, b, c, d in SequenceMatcher(None, [x["label"] for x in here], [x["label"] for x in there], autojunk=False).get_opcodes():
        if what == "equal":
            if other := [x for x, y in zip(here[a:b], there[c:d]) if x != y]:
                out.append(f"not the same in {names(other)}")
            continue
        out += [f"only here: {names(here[a:b])}"] if b > a else []
        out += [f"only at {place}: {names(there[c:d])}"] if d > c else []
    return "; ".join(out)


def song_name(line: dict) -> str:
    """What a song's words are kept under: its title, or its label when it has none."""
    return line.get("title") or line["label"]


def find_words(lines: list[dict], version: str) -> tuple[dict, list[str]]:
    """The words of each passage, by passage, from a free translation, and what a person
    should know of them: each that could not be found, with the reason, and each that has
    more or fewer verses than its reference seems to say. A line that has its words already is passed over, and so is the sermon's: its
    passage is shown as a reference."""
    found, said = {}, []
    for line in lines:
        if line.get("passage") and not line.get("words") and line.get("kind") != "sermon":
            try:
                found[line["passage"]] = {"version": version.upper(), "words": passage_words(line["passage"], version)}
                said += [f"{line['label']} ({line['passage']}): {note}" for note in passage_notes(line["passage"], version)]
            except ValueError as err:
                said.append(f"{line['label']} has no words, because {err}")
    return found, list(dict.fromkeys(said))


def whole(service: dict, library: dict[str, dict] | None = None) -> dict:
    """The service with what was found put into its lines: the words of its passages, and
    under `sings` what is sung at each (`sings`), from the church's library of songs when its
    song is there. Words a line has of its own always stand."""
    passages, songs, linked = (service.get(k) or {} for k in ("passage_words", "song_words", "songs"))
    lines = []
    for line in service["lines"]:
        if not line.get("words") and line.get("kind") != "sermon" and line.get("passage") in passages:
            line = {**line, **passages[line["passage"]]}
        name = song_name(line)
        song = is_song(line)
        if song and name in linked and line.get("song") in (None, linked[name]["song"], known(line)):
            its = {k: known(line)[k] for k in ("key",) if known(line).get(k)}  # what the plan said of it that day
            line = {**linked[name], **its, **line, "song": linked[name]["song"]}
        if song and name in songs and not isinstance(line.get("song"), str):
            line = {**line, "song": {**songs[name], **known(line)}}
        if held := sings(line, library):
            line = {**line, "sings": held}
        lines.append(line)
    return {**service, "lines": lines}


def is_song(line: dict) -> bool:
    return line.get("kind") == "song" or any(k in line for k in ("song", "hymnals", "tune"))


def library_for(service: dict) -> dict[str, dict]:
    """The songs of the library that a service names, by id."""
    from . import records

    wanted = {entry["song"] for entry in (*(service.get("lines") or []), *(service.get("songs") or {}).values()) if isinstance(entry.get("song"), str)}
    return {s["id"]: s for s in records.every(on="song") if s["id"] in wanted} if wanted else {}


def sermons(service: dict) -> list[dict]:
    """The lines a sermon is preached at."""
    return [line for line in service.get("lines") or [] if line.get("kind") == "sermon"]


def sermon_details(line: dict) -> dict:
    """A sermon's title, passage and speaker as its line has them; None for each it has not."""
    return {"title": line.get("title"), "passage": line.get("passage"), "speaker": line.get("led_by")}


def logo(church: dict, given: str, kinds: tuple = (".png", ".jpg", ".jpeg"), item: str = "") -> tuple[Path | None, str]:
    """The church's logo as a picture that can be drawn, and what to say when there is
    none: the one the item's own part of design/design.toml names, or the church's. It is
    looked for in design/art/, then among the website's files."""
    from . import design

    look = design.read() if design.exists() else {}
    given = given or str((look.get(item) or {}).get("logo") or "")
    branding = church.get("branding", {})
    name = given or look.get("logo") or branding.get("logo") or ""
    places = [ROOT / "design" / "art", ROOT / (branding.get("assets") or "branding")]
    path = next((p / name for p in places if name and (p / name).is_file()), places[0] / name)
    if not name or not given and not path.is_file():
        return None, ""  # no logo, or the starter's own, which is not the church's
    if not path.is_file():
        raise SystemExit(f"The logo {given!r} is not in design/art/. Bring it in with `churchkit design take FILE`.")
    if path.suffix.lower() not in kinds:
        return None, f"no logo: {name} is not {'an SVG, ' if '.svg' in kinds else 'a '}PNG or JPG. Put one in design/art/ and name it as `logo` in design/design.toml"
    return path, ""


# An order to begin others from --------------------------------------------------------------


def to_save(service: dict, bare: bool = False) -> dict:
    """What of a service is worth keeping to begin others from: its lines, without what was
    of that day (the sermon's title and passage, notes, what was sung). `bare` leaves out its
    songs and readings as well, where the line has a name of its own."""
    lines = []
    for line in service["lines"]:
        gone = {"notes", "sung", "sermon"}
        if line.get("kind") == "sermon":
            gone |= {"title", "passage", "led_by"}
        elif bare and line["label"] not in (line.get("title"), line.get("passage")):
            gone |= {"title", "passage", "song", "arrangement", "key", "hymnals", "tune", "led_by"} if is_song(line) or line.get("passage") else set()
        lines.append({k: v for k, v in line.items() if k not in gone})
    return {**{k: service[k] for k in ("time", "also_at", "place") if service.get(k)}, "lines": lines}


def free_id(name: str) -> str:
    """A file's name for a new saved order: from what it is called, and one that no other has."""
    from . import records
    from .text import slugify

    base = slugify(name) if re.search(r"[a-z0-9]", name.lower()) else "order"
    used = {p.stem if p.name != "record.json" else p.parent.name for p in records.files("saved-order")}
    return next(c for c in (base, *(f"{base}-{n}" for n in range(2, len(used) + 3))) if c not in used)


def begun_from(saved: dict, day: str, name: str = "") -> dict:
    """The pieces of a new service, from a saved order."""
    return {"date": day, "name": name or saved["name"], **{k: saved[k] for k in ("time", "also_at", "place", "notes", "lines") if saved.get(k)}}
