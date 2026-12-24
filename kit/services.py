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


def when(service: dict) -> str:
    return ", ".join([long_date(service["date"]), *([clock(service["time"])] if service.get("time") else [])])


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


def part_name(name: str) -> str:
    """The heading of a part of a song, written one way: "VERSE 1" is "Verse 1"."""
    name = " ".join(name.split())
    return re.sub(r"[^\W\d_][\w'\u2019]*", lambda word: word[0].capitalize(), name) if name.isupper() or name.islower() else name


def sung(song: dict) -> list[tuple[dict, bool]]:
    """A song's parts in the order they are sung, each with whether it has come before."""
    verses = [{**v, "name": part_name(v["name"])} for v in song.get("verses") or []]
    named = {v["name"].casefold(): v for v in verses}
    order = [named[key] for name in song.get("order") or [] if (key := part_name(name).casefold()) in named] or verses
    return [(verse, any(verse is before for before in order[:n])) for n, verse in enumerate(order)]


def credits(song: dict) -> list[str]:
    """The lines that say whose a song is."""
    return [text for text in (
        song.get("composers"),
        song.get("copyright"),
        song.get("ccli") and f"CCLI Song No. {song['ccli']}",
    ) if text]


def licence(service: dict, number: str) -> str:
    """The church's licence line, when a song here is under one."""
    under = any(known(line).get("ccli") for line in service["lines"])
    return f"CCLI Licence No. {number}" if number and under else ""


def translations(lines: list[dict]) -> list[str]:
    """The full names of the translations whose words these lines hold."""
    used = dict.fromkeys(line["version"] for line in lines if line.get("words") and line.get("version"))
    return [VERSIONS.get(v.casefold(), v) for v in used]


def problems(lines: list[dict]) -> list[str]:
    """What is wrong with lines that fit their shape."""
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


def gaps(service: dict, songs: bool = True) -> list[str]:
    """What a person may still want to give, in plain words. `songs` is whether the words of
    the songs are shown, so that a song without any is a gap."""
    out = []
    for line in service.get("lines") or []:
        label, kind, song = line["label"], line.get("kind"), known(line)
        if kind == "sermon":
            missing = [word for key, word in (("title", "title"), ("passage", "passage"), ("led_by", "preacher")) if not line.get(key)]
            if missing:
                out.append(f"{label} has no {' or '.join(missing)}")
        elif kind == "song" and not song.get("verses"):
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
    shown = {song_name(line): known(line) for line in service["lines"] if known(line).get("verses")}
    out = []
    if unsaid := [f'"{name}"' for name, song in shown.items() if not song.get("copyright")]:
        out.append(f"No copyright line is shown with {', '.join(unsaid)}, because none is known. The church can add it where it keeps "
                   "its songs, or write \"Public domain\" there for a song that is, and have the service read again")
    if not number and any("public domain" not in song.get("copyright", "").casefold() for song in shown.values()):
        out.append("No licence number is shown with the songs, because none is set. Showing the words of a song in copyright needs a "
                   f"licence. If the church has one, write its number as `ccli_licence` in {setting}")
    return out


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


def whole(service: dict) -> dict:
    """The service with the words that were found put into its lines. Words a line has of
    its own always stand."""
    passages, songs = service.get("passage_words") or {}, service.get("song_words") or {}
    lines = []
    for line in service["lines"]:
        if not line.get("words") and line.get("kind") != "sermon" and line.get("passage") in passages:
            line = {**line, **passages[line["passage"]]}
        if line.get("kind") == "song" and song_name(line) in songs:
            line = {**line, "song": {**songs[song_name(line)], **known(line)}}
        lines.append(line)
    return {**service, "lines": lines}


def sermons(service: dict) -> list[dict]:
    """The lines a sermon is preached at."""
    return [line for line in service.get("lines") or [] if line.get("kind") == "sermon"]


def sermon_details(line: dict) -> dict:
    """A sermon's title, passage and speaker as its line has them; None for each it has not."""
    return {"title": line.get("title"), "passage": line.get("passage"), "speaker": line.get("led_by")}


def logo(church: dict, given: str) -> tuple[Path | None, str]:
    """The church's logo as a picture that can be drawn, and what to say when there is
    none: the file named in the tool's settings, or the website's logo."""
    branding = church.get("branding", {})
    name = given or branding.get("logo") or ""
    path = ROOT / (branding.get("assets") or "branding") / name
    if not name or not given and not path.is_file():
        return None, ""  # no logo, or the starter's own, which is not the church's
    if not path.is_file():
        raise SystemExit(f"The setting 'logo' names {given!r}, which is not in {path.parent}.")
    if path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        return None, f"no logo: {name} is not a PNG or JPG. Put one in {path.parent.name}/ and name it in the setting 'logo'"
    return path, ""
