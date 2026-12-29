"""Check everything the church keeps: its settings, its sermon data, its tools' settings
and its flows.

Run it after anything changes, and before a commit:

    churchkit check

A problem that would break the website, lose a sermon or stop a flow is an error, and
the command exits with 1. Anything odd but harmless is a warning. Nothing is changed.

It also holds every sermon to the church's own checks in custom/checks/, and reads every
text file in agent/, config/, custom/, flows/ and resources/ for things that
must never be in a public repository: keys, passwords, sign-in codes, email addresses,
phone numbers and links to private files. Each one found is an error. It finds the
obvious ones only, so it does not replace care.
"""

from __future__ import annotations

import difflib
import importlib
import json
import re
import subprocess
from contextlib import contextmanager
from pathlib import Path

from . import CONFIG, CUSTOM, CUSTOM_PREFIX, DATA, FLOWS, FORMAT, KIT, PICTURE_DIR, RESOURCES, ROOT, SERMON_DIR, TRANSCRIPT_DIR
from . import agreed, asking, bulletins, contracts, copies, flows, history, live, notify, people, private, progress, providers, records, reports, rules, skills, services, tools, unheard, version, who_may
from .settings import CHURCH_TOML, settings
from .text import clock, slugify

# What was on a sermon's record in data format 2 and is not on it now.
WAS_ON_RECORD = (*contracts.WAS_CALLED, "flow", "filled", "source", "hidden", "filed")
# Keys from the earlier data format. A record that still has one has not been migrated.
OLD_KEYS = ("guid", "audio_url", "audio_bytes", "link", "image", "youtube_id", "published_to", "source_file", "sermon")

# What must not be written where anyone can read it once it is pushed. Each is a name for
# the report and a pattern. The report never repeats what was found.
_VALUE = r"(?=\S*\d)\S{6,}"  # six or more characters with a digit among them
PRIVATE = (
    ("a key or token", re.compile(
        r"AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{20,}"
        r"|sk-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|ya29\.[\w-]{20,}"
        r"|EAA[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("what looks like a password, key or sign-in code", re.compile(
        r"(?i)\b(?:password|passcode|passwd|pass phrase|passphrase|pin|otp|secret|token"
        r"|api[ _-]?key|(?:sign[ -]?in|log[ -]?in|verification|security|one[ -]time|2fa) code)\b"
        r"\s*(?:is|was|[:=])\s*[\"'`]?" + _VALUE)),
    ("an email address", re.compile(
        r"(?i)\b(?!no-?reply@)[\w.+-]+@(?!example\.(?:org|com|net)\b)[\w-]+(?:\.[\w-]+)+")),
    ("a phone number", re.compile(
        r"(?<![\w-])(?:\+?1[-. ])?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?![\w-])|(?<!\w)\+\d[\d ()-]{8,}\d")),
    ("a link to a private file or folder", re.compile(
        r"(?i)https?://(?:(?:drive|docs|sheets|forms|photos)\.google\.com|forms\.gle"
        r"|(?:www\.)?dropbox\.com|1drv\.ms|onedrive\.live\.com|[\w-]+\.sharepoint\.com"
        r"|(?:app\.)?box\.com)/\S+")),
)
# Folders a church or its agent writes in, which are saved to its repository.
PUBLIC_FOLDERS = ("agent", "config", "custom", "design", "flows", "resources")

# The tools that come with the kit. Anything else in tools/ is a church's own from before
# custom/ existed, and `churchkit migrate` moves it there. tests/test_contracts.py holds
# this list to the folder.
KIT_TOOLS = (
    "clip-from-video", "cut-recording", "details-from-service", "fetch-recording", "file-in-storage", "find-clips", "find-post", "grab-frame",
    "hand-over", "hide-stream", "import-archive", "import-podcast", "import-youtube", "keep-what-was-sung", "level-audio", "library-from-openlp",
    "library-from-planner", "make-bulletin", "make-card", "make-clip", "make-openlp", "make-presentation", "make-subtitles", "make-video", "make-website",
    "plan", "post", "post-clip", "post-story", "read-picture", "read-transcript", "remind", "save", "send", "service-from-a-person", "service-from-planner",
    "service-from-saved-order", "songs-from-library", "songs-from-planner", "take-from-storage", "take-in", "time-words", "transcribe",
    "who-is-preaching", "words-for-service", "words-in-lines", "write-clip-posts", "write-posts",
)


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.notes: list[str] = []  # worth knowing, and neither an error nor a warning

    def error(self, path: Path | str, message: str) -> None:
        self.errors.append(f"{_name(path)}: {message}")

    def warn(self, path: Path | str, message: str) -> None:
        self.warnings.append(f"{_name(path)}: {message}")


def _name(path: Path | str) -> str:
    if isinstance(path, str):
        return path
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def _read(path: Path, report: Report, kind: type = dict):
    """The file's JSON, or None (with an error reported) when it can't be used."""
    try:
        found = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as err:
        report.error(path, f"cannot be read as JSON ({err}).")
        return None
    if not isinstance(found, kind):
        report.error(path, f"should hold {'an object' if kind is dict else 'a list'}.")
        return None
    return found


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_record(path: Path, known_topics: set[str], known_flows: dict, report: Report) -> dict | None:
    record = _read(path, report)
    if record is None:
        return None
    old = [key for key in OLD_KEYS if key in record]
    if old:
        report.error(path, f"is in the earlier data format (it has '{old[0]}'). Run `churchkit migrate`.")
        return None
    if record.get("id") != path.stem:
        report.error(path, f"'id' is {record.get('id')!r} but the file is named {path.name}.")
        return None
    if not records.ID.fullmatch(record["id"]):
        report.error(path, "'id' should look like 2026-03-08-the-good-shepherd.")
    if record.get("type") != contracts.SERMON:
        report.error(path, f"'type' is {record.get('type')!r}, and what is in data/sermons/ is a \"{contracts.SERMON}\".")
        return None
    whole = _check_pieces(path, record, contracts.types()[contracts.SERMON], report)
    if isinstance(record.get("date"), str) and not record["id"].startswith(record["date"]):
        report.warn(path, "'id' does not start with the sermon's date.")
    for topic in record.get("topics") or []:
        if isinstance(topic, str) and topic not in known_topics:
            report.warn(path, f"topic {topic!r} is not in data/topics.json, so the site leaves it out.")
    for section in record.get("sections") or []:
        if isinstance(section, dict) and section.get("topic") not in known_topics:
            report.warn(path, f"section topic {section.get('topic')!r} is not in data/topics.json, so the site leaves it out.")

    pointer = record.get("transcript")
    if pointer is not None:
        if not isinstance(pointer, dict) or not isinstance(pointer.get("file"), str):
            report.error(path, "'transcript' should point to its file: {\"file\": \"transcripts/<id>.json\", ...}.")
            whole = False
        elif not (DATA / pointer["file"]).exists():
            report.error(path, f"'transcript' points to {pointer['file']}, which is not in data/.")
    picture = record.get("picture")
    if picture is not None:
        if not isinstance(picture, dict) or contracts.validate("picture", picture):
            report.error(path, "'picture' should hold either \"file\" (in data/pictures/) or \"url\" (an https address).")
        elif picture.get("file") and not (DATA / picture["file"]).exists():
            report.error(path, f"'picture' points to {picture['file']}, which is not in data/.")
    if "public" in record and not isinstance(record["public"], bool):
        report.error(path, "'public' should be true or false: whether the website may show it.")
    if not whole:
        return None
    record = records.Record(record, _work_of(path, record, known_flows, report))
    if apart := copies.lengths_differ(record):
        report.warn(path, "is not as long in each copy: " + ", ".join(f"{name} {clock(seconds)}" for name, seconds in apart)
                    + ". It is one sermon, so where it starts or ends is wrong in one of them, or a copy was edited. "
                    f"`churchkit show {record['id']}` has where it is in each.")
    return record


def _check_pieces(path: Path, record: dict, kind: contracts.Type, report: Report) -> bool:
    """What every type's record is held to: its pieces, what is between them, who gave each and
    what has happened to it. Returns whether it is whole enough to be worked with."""
    whole = True
    for piece in record:
        if piece in records.BESIDE:
            continue
        if piece not in contracts.pieces():
            if piece.startswith(CUSTOM_PREFIX):
                report.warn(path, f"has '{piece}', but {contracts.where(piece, 'pieces')} is not there to say what it is.")
            elif piece in WAS_ON_RECORD:
                report.error(path, f"has '{piece}', which was in data format 2. Take in what `churchkit version` says of 0.8, and run `churchkit migrate`.")
            else:
                report.warn(path, f"has a key '{piece}' that the kit does not know.")
        elif piece not in kind.pieces:
            report.warn(path, f"has '{piece}', which {contracts.one(kind.name)} does not have.")
        elif contracts.pieces()[piece].kept in ("work", "progress"):
            report.error(path, f"has '{piece}', which is part of the work on it and not of what it is. It is kept in data/progress/.")
        elif contracts.pieces()[piece].kept == "record":
            for problem in contracts.validate(piece, record[piece]):
                # A passage the kit cannot read still shows on the page; it just is not linked.
                if "Scripture reference" in problem and kind.name == contracts.SERMON:
                    report.warn(path, problem)
                else:
                    report.error(path, problem)
                    whole = whole and piece not in ("media", "posts")
    if whole:
        for problem in contracts.together(record):
            report.error(path, problem)
    gave = record.get("sources", {})
    if not isinstance(gave, dict):
        report.error(path, "'sources' should map each part to what gave it.")
        whole = False
    else:
        for part, entry in gave.items():
            if part.partition(".")[0] not in (*contracts.pieces(), "public", flows.MARK):
                report.warn(path, f"'sources' names {part!r}, which is not a piece of data.")
            if not isinstance(entry, dict) or entry.get("by") not in history.BY:
                report.error(path, f"'sources' should say who gave {part!r}: \"person\", \"tool\" or \"agent\".")
                whole = False
    lines = record.get("history", [])
    if not isinstance(lines, list) or not all(isinstance(line, dict) for line in lines):
        report.error(path, "'history' should be a list of what has happened to it, oldest first.")
        return False
    for n, line in enumerate(lines, 1):
        if line.get("what") not in history.WHAT or not line.get("at"):
            report.error(path, f"line {n} of 'history' should say what happened ({', '.join(history.WHAT)}) and when (`at`).")
            whole = False
        elif line["what"] == "repaired" and not line.get("note"):
            report.error(path, f"line {n} of 'history' is a repair, and does not say why (`note`).")
    return whole


def _work_of(path: Path, record: dict, known_flows: dict, report: Report, where: Path | None = None) -> dict:
    """The work on a record, after checking it. `where` is for a run of a flow of the church's, which has no record."""
    run, where = where is not None, where or progress.path_for(records.ref(record))
    if not where.exists():
        return {}
    work = _read(where, report)
    if work is None:
        return {}
    if work.get("for") != f"{records.kind_of(record)}/{record['id'].removeprefix(records.RUN_ID) if run else record['id']}":
        report.error(where, f"is the work on {work.get('for')!r}, by what it says, and is kept as the work on {records.ref(record)}.")
    for key, shape in (("flows", dict), ("files", dict), ("words", dict), ("sources", dict), ("finished", dict)):
        if not isinstance(work.get(key, shape()), shape):
            report.error(where, f"'{key}' should be a group of named values.")
            return {}
    for name, steps in (work.get("flows") or {}).items():
        if not isinstance(steps, dict) or not all(isinstance(entry, dict) for entry in steps.values()):
            report.error(where, f"the flow {name!r} should hold what is noted of each step.")
            return {}
        if name not in known_flows and run:
            report.warn(where, f"is a run of the flow {name!r}, which is not in flows/.")
            continue
        if name not in known_flows:
            report.warn(where, f"is on the flow {name!r}, which is not in flows/. To take it off: churchkit leave {name} {records.ref(record)}")
            continue
        for step in steps:
            if step not in known_flows[name].steps and step != asking.MISSING:
                report.warn(where, f"notes a step '{step}' that the flow {name!r} no longer has. If it was taken out: churchkit flows tidy {name} (what was done there, and any yes, stays in the history). "
                                   "If it only has another name now: give it its old one back, or it is done again.")
    for place in work.get("words") or {}:
        if copies.posted(record, place):
            report.warn(where, f"has words waiting for {place}, and the sermon is posted there. To take them off: "
                        f"churchkit unset {records.ref(record)} wording.{place}")
    return work


def _check_strays(report: Report) -> None:
    """Work on something that is not there, and records that are where their type is not kept."""
    for kind in contracts.types():
        held = {p.stem if p.name != "record.json" else p.parent.name for p in records.files(kind, broken=True)}
        folder = progress.FOLDER / kind
        for path in sorted(folder.glob("*.json")) if folder.is_dir() else ():
            if path.stem not in held:
                report.warn(path, f"is the work on {contracts.one(kind)} that is not there.")
        if kind != contracts.SERMON and (wrong := records.misplaced(kind)):
            many = f"{len(wrong)} records of the type {kind!r}" if len(wrong) > 1 else f"a record of the type {kind!r}"
            report.error(wrong[0].parent if contracts.kept(kind) == "machine" else wrong[0].parent.parent,
                         f"holds {many}, and the church has them kept {'on this machine' if contracts.kept(kind) == 'machine' else 'in the repository'} "
                         "(config/data.toml), so they are not seen. `churchkit migrate` moves them.")


def check_things(known_flows: dict, report: Report) -> None:
    """The records of every type that is not a sermon."""
    for kind in contracts.types().values():
        if kind.name == contracts.SERMON:
            continue
        seen: dict[tuple, str] = {}
        paths = records.files(kind.name, broken=True)
        for path in paths:
            _part(report, path, lambda path=path: _check_thing(path, kind, seen, known_flows, report))
        if contracts.kept(kind.name) == "machine" and paths:
            ignored = subprocess.run(["git", "check-ignore", "-q", str(paths[0])], cwd=ROOT, capture_output=True).returncode
            tracked = subprocess.run(["git", "ls-files", "--", str(paths[0].parent.parent)], cwd=ROOT, capture_output=True, text=True).stdout.strip()
            if ignored == 1 or tracked:
                report.error(paths[0].parent.parent, f"holds {contracts.one(kind.name)}, which stays on this machine and is never sent, and git "
                             "would send it. Put the line `work/` back in .gitignore, and take these files out of git with "
                             f"`git rm -r --cached work/{kind.name}`.")


def _check_thing(path: Path, kind: contracts.Type, seen: dict[tuple, str], known_flows: dict, report: Report) -> None:
    record = _read(path, report)
    if record is None:
        return
    if not isinstance(record.get("id"), str) or record.get("type") != kind.name or records.path_for(records.ref(record)) != path:
        report.error(path, "its 'type' and 'id' should match where it is kept.")
        return
    for piece in kind.told_by:
        if not record.get(piece):
            report.error(path, f"has no {piece}, which {contracts.one(kind.name)} is told by.")
    if _check_pieces(path, record, kind, report):
        _work_of(path, record, known_flows, report)
    if kind.told_apart == "source":  # two songs may share a title, and none the place they were read from
        for copy in record.get("copies") or []:
            if (held := (copy.get("at"), copy.get("id"))) in seen:
                report.error(path, f"was read from {held[0]} {held[1]}, and so was {seen[held]}. One song is recorded twice.")
            seen[held] = records.ref(record)
    else:
        told = tuple(str(record.get(p)).casefold() for p in kind.told_by)
        if told in seen:
            report.error(path, f"has the same {' and '.join(kind.told_by)} as {seen[told]}, so one is recorded twice.")
        seen[told] = records.ref(record)
    if kind.name == "clip" and not contracts.validate("sermon", record.get("sermon")):
        from . import clips

        sermon = clips.sermon_of(record)
        if sermon is not None and records.hidden(sermon) and record.get("posts"):
            report.warn(path, f"is posted ({', '.join(p['at'] for p in record['posts'])}), and {clips.told(record)} Take it down there, by hand.")
        elif not history.finished(record) and (changed := clips.told(record)):
            report.warn(path, changed)
    if "lines" in kind.pieces and record.get("lines"):
        for problem in services.not_in_library(record, services.library_for(record)):
            report.warn(path, f"{problem}.")


def check_people(known_flows: dict, report: Report) -> None:
    """The church's people, whom its flows ask, and who may do what."""
    rules = who_may.table(who_may.written())
    report.errors += [*rules.problems, *people.settings_problems()]
    here = people.all_records()
    for record in here:
        for problem in people.wrong_with([e for e in record.get("reach", ()) if isinstance(e, dict)], record.get("titles", ())):
            report.error(records.path_for(records.ref(record)), problem)
    for flow in known_flows.values():
        if not flow.action and any(slugify(a) == flow.name for a in rules.asked):
            report.errors.append(f"flows/{flow.name}.toml has the name of a sentence in config/{who_may.FILE}, and both are asked by that name. Give the flow another.")
    asked = {**{f"flows/{f.name}.toml, step '{s.id}'": s.rule for f in known_flows.values() if not f.action for s in f.steps.values() if s.rule},
             **{f"flows/{f.name}.toml, [missing]": f.missing for f in known_flows.values() if f.missing},
             **{f"config/{who_may.FILE}, {key}": rule for key, rule in (("approve", rules.approve), ("missing", rules.missing), *((repr(a), r) for a, r in rules.asked.items())) if rule}}
    if not here:
        if asked and not agreed.begun():
            report.warnings.append(f"{next(iter(asked))} says whom to ask, and nobody is written down, so it is passed as before. The first is an admin: churchkit people add \"NAME\" --title admin --reach chat")
        return
    if not agreed.begun():
        report.warnings.append("people are written down, and the church has no admin yet, so nobody's titles count: churchkit people admin NAME")
    for one, other in agreed._at_one_place(here):
        report.notes.append(f"{one['name']} and {other['name']} are reached at the same place, so a yes from there may be either's, and the kit counts one for each. Give each a way of their own.")
    titles = rules.counts([t for r in here for t in r.get("titles", ())])
    everybody = people.every()
    able = {p.name for p in providers.offering("notify", "ask")}
    for where, rule in asked.items():
        for kind, name in dict.fromkeys(who_may.named(rule)):
            if kind == "title" and who_may.fold(name) not in titles:
                report.warnings.append(f"{where}: asks for the title {name!r}, which nobody has.")
            elif kind == "person" and not any(p.id == name for p in everybody) and not people.called(name, everybody):
                report.warnings.append(f"{where}: asks for {name!r}, who is not written down.")
        for after in rule.no_answer:
            if after.way not in ("", "next", *able):
                report.errors.append(f"{where}: 'no_answer' has the way {after.way!r}. It is \"next\", or one of: {', '.join(sorted(able))}.")
    for action, who in rules.may.items():
        for kind, name in (n for slot in who for n in slot):
            if kind == "title" and who_may.fold(name) not in titles:
                report.warnings.append(f"config/{who_may.FILE}, {action}: names the title {name!r}, which nobody has.")
    if rules.approve is None and not all(s.rule for f in known_flows.values() for s in f.steps.values() if s.is_yes):
        from .people_commands import first_line

        report.notes.append(first_line())
    report.warnings += agreed.in_short()


def check_transcript(path: Path, report: Report) -> None:
    transcript = _read(path, report)
    if transcript is None:
        return
    if not isinstance(transcript.get("model"), str):
        report.error(path, "missing 'model' (the name of what transcribed it).")
    if not _is_number(transcript.get("duration")):
        report.error(path, "missing 'duration' in seconds.")
    segments = transcript.get("segments")
    if not isinstance(segments, list) or not segments:
        report.error(path, "'segments' should be a list of [start, end, text], and not empty.")
        return
    last = 0.0
    for n, seg in enumerate(segments):
        good = (
            isinstance(seg, list)
            and len(seg) == 3
            and _is_number(seg[0])
            and _is_number(seg[1])
            and isinstance(seg[2], str)
        )
        if not good:
            report.error(path, f"segment {n} should be [start seconds, end seconds, text].")
            return
        if seg[1] < seg[0]:
            report.error(path, f"segment {n} ends before it starts.")
            return
        if seg[0] < last:
            report.warn(path, f"segment {n} starts before the one before it.")
            return
        last = seg[0]
    from .transcripts import missing

    if lacking := missing(transcript):
        from .transcripts import persons

        try:
            theirs = persons(records.read(path.stem))
        except (OSError, ValueError, KeyError, SystemExit):
            theirs = False
        if theirs:  # a person's transcript is never replaced unless they ask
            report.warn(path, f"is missing what was said where the recording has sound: {unheard.describe(lacking)}. "
                              "It is a person's transcript, so the kit leaves it: listen there and add what is missing by hand.")
        else:
            report.warn(path, f"is missing what was said where the recording has sound: {unheard.describe(lacking)}. "
                              f"Transcribe it again: churchkit transcripts --fix {path.stem}")


def check_topics(path: Path, report: Report) -> set[str]:
    """The topic names, after checking the list's shape."""
    names: set[str] = set()
    if not path.exists():
        report.error(path, "not found. The starter repo ships one; copy it back.")
        return names
    groups = _read(path, report, list)
    for group in groups or []:
        if not isinstance(group, dict) or not isinstance(group.get("group"), str) or not isinstance(group.get("topics"), list):
            report.error(path, "each entry should be {\"group\": name, \"topics\": [...]}.")
            continue
        for topic in group["topics"]:
            if not isinstance(topic, dict) or not isinstance(topic.get("name"), str) or not topic["name"].strip():
                report.error(path, f"a topic in {group['group']!r} has no 'name'.")
                continue
            if topic["name"] in names:
                report.error(path, f"topic {topic['name']!r} is listed twice.")
            names.add(topic["name"])
            if not isinstance(topic.get("synonyms", []), list):
                report.error(path, f"topic {topic['name']!r}: 'synonyms' should be a list.")
    return names


def check_private(folder: Path, report: Report) -> None:
    """Report anything in a folder that should not be in a repository."""
    if not folder.is_dir():
        return
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        if path.suffix.lower() == ".svg":
            continue  # a drawing: the numbers of its lines are no key
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue  # not a text file
        for number, line in enumerate(text.splitlines(), 1):
            for what, pattern in PRIVATE:
                if pattern.search(line):
                    report.error(
                        path,
                        f"line {number} has {what}. This folder is saved to the church's repository, and stays in its history. "
                        "Take it out and describe it in words (\"the church mailbox\", "
                        "\"the upload folder\").",
                    )


# What was once a folder in tools/ and is the kit's still, somewhere else. A machine that
# worked in the earlier layout can have files git ignores left behind there (a .venv, a
# cache); they are not a tool of the church's own.
WAS_A_TOOL = ("sermon-index",)


def check_tools(report: Report) -> None:
    for tool in tools.every().values():
        for problem in tool.problems:
            report.error(f"{tool.where}/tool.toml", problem)
    if (CUSTOM / "products").is_dir() and any((CUSTOM / "products").iterdir()):
        report.error("custom/products", "is read by nothing since version 0.8. What makes something from the church's data is a tool of the "
                     "church's own in custom/tools/, called make-<what it makes>, and `churchkit make` runs it (docs/custom.md).")
    for provider in providers.every().values():
        for problem in provider.problems:
            report.error(f"{provider.where}/provider.toml", problem)
        for problem in providers.config_problems(provider):
            report.errors.append(problem)
        for line in tools.below_a_section(provider.settings, providers.config(provider.name), ("way", "fallback")):
            report.warn(f"config/{provider.name}.toml", line)
        if providers.config(provider.name):
            # The way chosen is reported with its step where a flow reaches the provider.
            for line in providers.unconfirmed(provider, fallbacks_only=provider.name in providers.in_flows()):
                report.warnings.append(line)
    for problem in providers.title_problems():
        report.error("providers", problem)
    for tool in tools.every().values():  # a tool's own settings file may name a provider that is not one
        if tool.kind == "provider" and tools.config(tool.name).get("provider"):
            for problem in tools.provider_problems(tool, tools.settings_for(tool), f"config/{tool.name}.toml"):
                report.errors.append(problem)
    for problem in (*notify.problems(), *reports.problems()):
        report.errors.append(problem)
    known = tools.every()
    was = {old: new for new, old in tools.WAS.items() if not private.moved()}
    clash = sorted(set(providers.every()) & set(known))
    for name in clash:
        report.error(f"{providers.every()[name].where}", f"shares the name {name!r} with a tool, and they share config/{name}.toml. Rename one.")
    kit_checks = {name for name, rule in rules.every().items() if rule.kit}
    if (ROOT / "tools").is_dir():
        for folder in sorted(p for p in (ROOT / "tools").iterdir() if p.is_dir() and p.name not in KIT_TOOLS and p.name not in WAS_A_TOOL and p.name != "__pycache__"):
            if all("__pycache__" in f.parts for f in folder.rglob("*") if f.is_file()):
                continue  # what is left of a folder that has moved
            report.error(f"tools/{folder.name}", "did not come with the kit. What a church makes for itself lives in custom/tools/, "
                         f"and is called {CUSTOM_PREFIX}{folder.name}. Run `churchkit migrate` to move it.")
    if CONFIG.is_dir():
        for path in sorted(CONFIG.glob("*.toml")):
            tool = known.get(path.stem)
            if path.stem in was and tools._file(was[path.stem]) == path:  # as it was called until the church's data is moved
                tool = known[was[path.stem]]
            if tool is None and path.stem in kit_checks:
                continue  # what the church says of one of the kit's checks; rules.py reads it
            if tool is None and path.stem in providers.every():
                continue  # how the church gets in to a provider; checked above
            if tool is None and path.stem in ("notify", "requests", "data", "who-may", "people", "reports"):
                continue  # how the church is told and asked, whether its agent may post reports, who may do what, where each type is kept, and where its people are listed; read elsewhere
            if tool is None:
                hint = (f" A tool of the church's own is called {CUSTOM_PREFIX}{path.stem}, so its settings are in "
                        f"config/{CUSTOM_PREFIX}{path.stem}.toml." if (CUSTOM_PREFIX + path.stem) in known else "")
                if path.stem in ("post-youtube", "post-podcast", "post-facebook", "push-to-github", "send-to-github"):
                    hint = " Posting and saving work through providers now: run `churchkit migrate`."
                if path.stem in tools.WAS.values():
                    hint = " It has another name since version 0.8: run `churchkit migrate`."
                report.error(path, f"is named for {path.stem!r}, which is not a tool or a provider. `churchkit tools` lists the tools, `churchkit providers` the providers, and `churchkit checks` the checks.{hint}")
                continue
            for problem in tools.settings_problems(tool, tools.config(tool.name), _name(path)):
                report.errors.append(problem)
            for line in tools.below_a_section(tool.settings, tools.config(tool.name)):
                report.warn(path, line)
        for path in sorted(p for p in CONFIG.iterdir() if p.is_file() and p.suffix != ".toml" and p.name != "README.md"):
            if path.name.endswith(".prompt.md"):
                tool = tools.every().get(path.name[: -len(".prompt.md")])
                if tool is None or tool.kind not in ("agent", "provider"):
                    report.error(path, "is a prompt for a tool that is not there, or that no agent does. A prompt of the "
                                 "church's own is config/<tool>.prompt.md, for a tool an agent does.")
                continue
            report.warn(path, "is not a settings file (config/<tool>.toml) or a prompt (config/<tool>.prompt.md), so nothing reads it.")
    if (CONFIG / "make-bulletin.toml").is_file() and not tools.settings_problems(known["make-bulletin"], tools.config("make-bulletin"), "") \
            or (CUSTOM / "blocks").is_dir() or (ROOT / "design" / "bulletin.toml").is_file() or (ROOT / "design" / "bulletin").is_dir():
        wrong, look = bulletins.checked(tools.settings_for(known["make-bulletin"]))
        for problem in wrong:
            report.error("the bulletin" if problem.startswith(("custom/", "config/", "The bulletin")) else CONFIG / "make-bulletin.toml", problem if "\n" in problem else f"{problem}.")
        for line in look:
            report.warn("the bulletin", f"{line}.")
    if RESOURCES.is_dir():
        for folder in sorted(p for p in RESOURCES.iterdir() if p.is_dir()):
            if folder.name not in known and folder.name not in providers.every():
                report.warn(folder, f"is named for {folder.name!r}, which is not a tool or a provider.")


def check_rules(found: dict[str, dict], report: Report) -> None:
    """Hold every sermon to the church's own checks, and to those of the kit's it has
    turned on."""
    for rule in rules.every().values():
        for problem in rule.problems:
            report.error(rule.where, problem)
        if not rule.on:
            continue
        say = report.error if rule.level == "error" else report.warn
        for sermon_id, record in found.items():
            for line in rules.run(rule, record):
                say(SERMON_DIR / f"{sermon_id}.json", f"{line} ({rule.name}: {rule.title})")


def check_branding(report: Report) -> None:
    """A church's copy begins with the starter's example look. Until the church has
    chosen its own, the website, the slides and the posts would wear someone else's."""
    from .themes import unchosen

    reasons = unchosen(settings())
    if reasons:
        said = "; and ".join(reasons)
        report.warn(CHURCH_TOML, f"{said[0].upper()}{said[1:]}. The website and the slides would look like the "
                    "example, not the church. Choose the church's look with the person: docs/start.md, Stage 6, "
                    "\"The church's look\".")


def check_website(report: Report) -> None:
    """What would stop the website from being made: said here, before a save, and not by the
    GitHub Action after it. Making it is quick to stop on one line of its settings."""
    from . import design, making

    tool = tools.get(making.WEBSITE)
    if tool.problems:  # said above
        return
    has_one = bool(providers.config("github-pages").get("repository")) or tools.config(tool.name).get("made_by") == "agent"
    build = importlib.import_module(f"{tools.module(tool).__name__}.build")
    for line in build.stops(has_one):
        if line not in report.errors:
            report.errors.append(line)
    try:
        said = design.read().get("colors") or {}
        named = {name for held in (said, said.get("dark") or {}) for name, value in held.items() if isinstance(value, str)}
    except (design.Stop, AttributeError):  # said with the rest of the design
        return
    known = build.colour_names()
    for name in sorted(named - known):
        near = [k for k in difflib.get_close_matches(name, known, 1, 0.85) if k not in named]
        if near:
            report.warn(design.FOLDER / "design.toml", f"[colors] has {name!r}, which is no colour the kit draws with. A church may name colours of its own for its templates. "
                        f"If {near[0]!r} was meant, it is spelled so.")


def check_design(report: Report) -> None:
    """The church's look (design/): what is wrong with what it says, a font it names that no
    program can draw in, and each design of the church's own that is not used because nobody
    has said yes to it as it is now."""
    from . import design

    path = design.FOLDER / "design.toml"
    for line in design.problems():
        report.error(path, line.removeprefix("design/design.toml: "))
    if not design.exists():
        return
    from .design import collection

    for line in collection.problems():
        report.warn(path, f"{line}.")
    if left := collection.left_over():
        report.warn(path, f"{', '.join(where.relative_to(ROOT).as_posix() for _, _, where in left[:4])}{' and more' if len(left) > 4 else ''}: from before there was a collection, and not in it yet. "
                    "Run `churchkit migrate`: they become its first members, and nothing is asked again.")
    for line in design.inks(design.look())[1]:
        report.warn(path, line[0].upper() + line[1:] + ".")
    if any(tool.item == "card" for flow in flows.every().values() for step in flow.steps.values() if (tool := flows.tool_of(step))) and (first := design.make_first()):
        report.warn(path, first)
    if not design.can_draw():  # the programs that draw are not on this machine (the one that only makes the website): the fonts and the yes are checked where they are
        return
    from .design import engine, lock
    used = {tool.item for flow in flows.every().values() for step in flow.steps.values() if (tool := flows.tool_of(step)) and tool.item}
    try:
        notes: list[str] = []
        engine._fonts_for(design.look(), None, notes)
        for line in notes:
            report.warn(path, line[0].upper() + line[1:] + ".")
        try:  # letters of the church's own weeks that no font here can draw: said now, and not on the day a card is all empty boxes
            said = " ".join(str(v) for week in engine.past("card", 24).values() for v in (week.get("sermon") or {}).values() if isinstance(v, str))
        except Exception:
            said = ""
        if lacking := engine.lacking(said):
            report.warn(path, f"No font here has the letters {' '.join(lacking[:24])}{' ...' if len(lacking) > 24 else ''}, which the church's own sermons have in a title, a passage or a "
                        "speaker's name. A card or a slide with them is not made until one is brought in: churchkit design take FILE-OR-ADDRESS (the Noto fonts are free, and "
                        "cover most writing), then name it under [fonts] in design/design.toml.")
        for item in design.DRAWN:
            if not lock.has_own(item) or design.way(item) != "template":
                continue
            try:
                good, why = lock.holds(item)
            except design.Busy:
                report.warn(path, f"{lock.not_now(item)[0].upper()}{lock.not_now(item)[1:]}.")
                continue
            if not good:
                report.warn(lock.path(item) if lock.read(item) else path, f"{why[0].upper()}{why[1:]}. Until a person has, the kit's plain version of {design.NAMES[item]} "
                            f"{'goes out' if item in used else 'would go out'} in its place. Show it (churchkit design show {item}) and record the yes (churchkit design approve {item} --by WHO).")
    except design.Busy as busy:  # the machine's, and nothing that is wrong here: it holds nobody's save up
        report.warn(path, str(busy))
    except (design.Stop, SystemExit) as stop:
        report.error(path, str(stop))


def check_flows(report: Report) -> dict:
    found = flows.every()
    for flow in [*found.values(), *flows.every(FLOWS / "examples").values()]:
        for problem in flows.problems(flow):
            report.error(flow.path, problem)
    for flow in found.values():
        for line in flows.cautions(flow) if not flows.problems(flow) else ():
            report.warn(flow.path, line)
        for line in flows.unready(flow):
            report.warn(flow.path, line)
    for path in flows.stale():
        # A warning, not an error: an update to the kit can change a tool's description,
        # and that must not stop a church's website from being built.
        report.warn(path, "no longer matches its flow or the tools it names. Run `churchkit flows write`.")
    from . import reference

    for path in reference.stale(kit=False):
        # A church's own provider with a guide.md: its page is written beside it.
        report.warn(path, "is not there or no longer matches the provider's guide.md and provider.toml. Run `churchkit reference`.")
    return found


def check(report: Report | None = None) -> Report:
    """Everything as it is written: also what waits for a yes, and does not count yet."""
    with agreed.as_written():
        return _check(report)


def _unusable() -> set[Path]:
    """The files that hold no record, no work and no transcript that could be read. Each is named where its kind is
    checked; in the reading of all the rest they are passed over, so that one of them hides nothing."""
    def usable(path: Path, record: bool) -> bool:
        try:
            held = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return False
        return isinstance(held, dict) and (not record or isinstance(held.get("id"), str) and isinstance(held.get("type", ""), str))

    kinds = contracts.types()
    held = {p for kind in kinds for p in records.files(kind, broken=True) if not usable(p, True)}
    work = [*progress.FOLDER.rglob("*.json"), *(p.parent / "progress.json" for kind in kinds if kind != contracts.SERMON and contracts.kept(kind) == "machine" for p in records.files(kind, broken=True))]
    held |= {p for p in work if p.exists() and not usable(p, False)}
    return held | {p for p in TRANSCRIPT_DIR.glob("*.json") if not _is_transcript(p)}


def _is_transcript(path: Path) -> bool:
    quiet = Report()
    try:
        held = _read(path, quiet)
    except RecursionError:
        return False
    rows = (held or {}).get("segments")
    return isinstance(rows, list) and all(isinstance(r, list) and len(r) == 3 and _is_number(r[0]) and _is_number(r[1]) and isinstance(r[2], str) for r in rows)


@contextmanager
def _passing_over():
    """While this lasts, the files that cannot be used are passed over by whatever reads them all."""
    before = set(progress.PASSED)
    try:
        progress.PASSED |= _unusable()
        people.forget()
        yield
    finally:
        progress.PASSED.clear()
        progress.PASSED.update(before)
        people.forget()


def _part(report: Report, where: Path | str, look, otherwise=None):
    """One part of the check. Where the data in it is not what the kit expects, that is an error like any other, and the
    parts after it are still looked at."""
    try:
        return look()
    except SystemExit as stop:  # said in plain words already, by what could not go on
        report.errors.append(str(stop.code) if isinstance(where, str) or _name(where) in str(stop.code) else f"{_name(where)}: {stop.code}")
        return otherwise
    except Exception as err:
        report.error(where, f"could not be checked to the end, since something in it is not as it should be ({type(err).__name__}: {err}).")
        return otherwise


def check_runs(known_flows: dict, report: Report) -> None:
    """The current run of each flow that works for the church as a whole."""
    folder = progress.FOLDER / records.RUN
    for path in sorted(folder.glob("*.json")) if folder.is_dir() else ():
        _work_of(path, {"id": records.RUN_ID + path.stem, "type": records.RUN}, known_flows, report, path)


def _check(report: Report | None = None) -> Report:
    settings()  # stops with a plain message if church.toml has a problem
    with _passing_over():
        return _look_at_all(report or Report())


def _look_at_all(report: Report) -> Report:
    if gone := agreed.lost():
        report.errors.append(gone)
        return report
    for problem in (*contracts.problems(), *contracts.kept_problems()):
        report.errors.append(problem)

    try:
        marker = records.data_format()
    except SystemExit as stop:
        report.errors.append(str(stop.code).replace("data/kit.json cannot", "data/kit.json: cannot", 1))
        marker = 2 if records._old_ones() else FORMAT
    has_data = any(SERMON_DIR.glob("*.json"))
    if (DATA / "summaries").is_dir() or (DATA / "overrides.json").exists() or (marker is None and has_data):
        report.error(DATA, "is in the earlier data format. Run `churchkit migrate`.")
        return report
    if marker is not None and marker != FORMAT:
        report.error(records.MARKER, f"says format {marker}; this version of the kit reads format {FORMAT}."
                     + (" Run `churchkit migrate`: it moves the data, and says what it did." if marker < FORMAT else " Take in the newest version of the kit: churchkit update."))
        return report

    known_topics = _part(report, DATA / "topics.json", lambda: check_topics(DATA / "topics.json", report), set())
    _part(report, "the tools and their settings", lambda: check_tools(report))
    known_flows = _part(report, "the flows", lambda: check_flows(report), {})

    found: dict[str, dict] = {}
    for path in sorted(SERMON_DIR.glob("*.json")):
        record = _part(report, path, lambda path=path: check_record(path, known_topics, known_flows, report))
        if record:
            found[path.stem] = record
    seen: dict[tuple, str] = {}
    for sermon_id, record in found.items():
        # Two sermons may arrive as files of the same name; only the same bytes are the same recording.
        keys = [("recording", held.get("fingerprint") or held.get("original")) for held in records.recordings(record)[:1]]
        keys += [(f"place {m['at']}", m.get("id_there")) for m in copies.media(record)]
        for key in keys:
            if not key[1]:
                continue
            if key in seen:
                what = "the same original recording" if key[0] == "recording" else f"the same id in {key[0]}"
                report.error(SERMON_DIR / f"{sermon_id}.json", f"has {what} as {seen[key]}.json, so one sermon is recorded twice.")
            else:
                seen[key] = sermon_id

    _part(report, "the church's own checks", lambda: check_rules(found, report))
    check_things(known_flows, report)
    _part(report, "the church's people", lambda: check_people(known_flows, report))
    report.warnings += _part(report, "the agent's skills", lambda: [*skills.for_check(), *skills.not_saved()], [])
    report.warnings += _part(report, "the website", live.not_saved, [])
    _part(report, progress.FOLDER / records.RUN, lambda: check_runs(known_flows, report))
    _part(report, progress.FOLDER, lambda: _check_strays(report))

    pointed = {(r.get("transcript") or {}).get("file") for r in found.values() if isinstance(r.get("transcript"), dict)}
    for path in sorted(TRANSCRIPT_DIR.glob("*.json")):
        if f"transcripts/{path.name}" not in pointed:
            report.warn(path, "no sermon's record points to it, so it is not used.")
        _part(report, path, lambda path=path: check_transcript(path, report))
    pictured = {(r.get("picture") or {}).get("file") for r in found.values() if isinstance(r.get("picture"), dict)}
    if PICTURE_DIR.is_dir():
        for path in sorted(p for p in PICTURE_DIR.iterdir() if p.is_file()):
            if f"pictures/{path.name}" not in pictured:
                report.warn(path, "no sermon's record points to it, so it is not used.")
            if path.stat().st_size > records.PICTURE_BYTES:
                report.error(path, f"is larger than {records.PICTURE_BYTES // 1000} KB. A sermon's picture is kept as a compressed copy.")
    for name in PUBLIC_FOLDERS:
        _part(report, name, lambda name=name: check_private(ROOT / name, report))
    _part(report, "the church's look", lambda: check_branding(report))
    _part(report, "the website", lambda: check_website(report))
    _part(report, "the church's look", lambda: check_design(report))
    _part(report, "the transcripts", lambda: _worth_knowing(found, report))
    if version.notice():
        report.warnings.append(version.notice())
    return report


def _worth_knowing(found: dict[str, dict], report: Report) -> None:
    from .transcripts import badly_joined, unsure

    unmeasured, older, unpunctuated, made_up = unsure()
    try:
        none_ready = not any(records.is_public(r) for r in found.values())
    except (OSError, ValueError):
        none_ready = False  # a record that cannot be read is reported above
    if none_ready:
        report.notes.append(records.NONE_READY + " The website is still built, with a home page that says sermons will appear there.")
    from .moving import notes_here

    if kept := notes_here():
        report.notes.append(f"this machine noted what was asked and said about {len(kept)} sermon{'s' if len(kept) > 1 else ''} before the data was moved "
                            "to format 3 on another. To take it in: churchkit migrate")
    if unmeasured:
        report.notes.append(f"{unmeasured} transcript{' was' if unmeasured == 1 else 's were'} made before 0.6 and "
                            f"{'has' if unmeasured == 1 else 'have'} not been measured for short stretches of words left out. "
                            "To measure them: churchkit transcripts")
    if older:
        report.notes.append(f"{older} transcript{' was' if older == 1 else 's were'} made by 0.6.0 to 0.6.2, whose transcriber "
                            "could leave out a sentence of two or three seconds. To transcribe them again: "
                            "churchkit transcripts --fix")
    if joined := badly_joined():
        newest = sorted(joined, reverse=True)[:10]  # each takes many minutes: some at a time, and those that are looked at most
        report.notes.append(f"{len(joined)} transcript{' was' if len(joined) == 1 else 's were'} made by 0.8.0 to 0.8.4, which could write a few sentences wrong where two "
                            f"pieces of what was heard met. To transcribe {'it' if len(joined) == 1 else 'them' if len(joined) <= 10 else 'the newest ten'} again: churchkit transcripts --again {' '.join(newest)}"
                            + (f" (and {len(joined) - 10} more, named here when these are done)" if len(joined) > 10 else ""))
    if unpunctuated:
        report.notes.append(f"{unpunctuated} transcript{' runs' if unpunctuated == 1 else 's run'} on for a minute or more "
                            "without a full stop (Whisper left out the punctuation, most often in 0.6.3 and 0.6.4). "
                            "To list them: churchkit transcripts; to transcribe them again: churchkit transcripts --fix")
    if made_up:
        report.notes.append(f"{made_up} transcript{' has' if made_up == 1 else 's have'} lines Whisper made up in music or a "
                            "pause, such as \"We'll be right back.\" or \"For more information, visit www...\". "
                            "To list them: churchkit transcripts; to take them out: churchkit transcripts --fix")


def before_sending() -> list[str]:
    """What stops the church's work being sent: every error `churchkit check` finds, a settings
    file that cannot be read among them. The website's run would stop on the same errors
    once it had arrived, so it is said here, before anything leaves the machine."""
    try:
        return check().errors
    except SystemExit as stop:  # a settings file that cannot be read, said plainly
        return [str(stop.code)]


def main() -> int:
    report = check()
    for line in report.notes:
        print(f"note: {line}")
    for line in report.warnings:
        print(f"warning: {line}")
    for line in report.errors:
        print(f"error: {line}")
    sermons = records.every() if not report.errors else []
    counted = len(list(SERMON_DIR.glob("*.json")))
    public = sum(records.is_public(s) for s in sermons) if sermons else None
    shown = f" ({public} on the website)" if public is not None else ""
    print(
        f"checked {counted} sermons{shown}, {len(list(TRANSCRIPT_DIR.glob('*.json')))} transcripts, "
        f"{len(flows.every())} flows, {len(tools.every())} tools"
        + (f", {len(rules.in_force())} check{'' if len(rules.in_force()) == 1 else 's'} in force" if rules.in_force() else "") + ": "
        f"{len(report.errors)} errors, {len(report.warnings)} warnings"
    )
    return 1 if report.errors else 0
