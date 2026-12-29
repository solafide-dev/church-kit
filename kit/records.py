"""The records: reading them, writing them, and the rules for filling them. Data format 3.

A record of any type (contracts/types/) is a file of its own: a sermon's in data/sermons/, a
song's in data/songs/, or, for a type the church keeps on this machine only, in
work/<type>/<id>/record.json. Its reference, which every command takes and prints, is
"<type>/<id>"; a sermon's is its id.

A record holds what lasts: what the thing is, its transcript and picture (each a file of its
own that the record points to), where its recording exists and what was posted (kit.copies),
who gave each part and what has happened to it (kit.history). The work on it, its flows, its
working files and the words of posts to come, is beside it in a file of its own
(kit.progress), and is read and saved with it.

A part with nothing noted of who gave it is a person's word. No tool replaces a person's word.
"""

from __future__ import annotations

import filecmp
import json
import os
import re
import shutil
import threading
import time
from contextlib import contextmanager
from pathlib import Path

from . import DATA, FORMAT, PICTURE_DIR, SERMON_DIR, TRANSCRIPT_DIR, WORK
from . import aside, contracts, copies, history, locks, progress
from .copies import WORKING, playable
from .history import given_by, now
from .text import slugify

ID = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")
MARKER = DATA / "kit.json"
LEFT = "leave"  # what gave `public` when a sermon was taken off a flow that waited for a yes

# The order keys are written in, so every record reads the same way. What is not named here
# (the pieces of the other types, a church's own) comes before the last two.
KEYS = (
    "id", "type", "sermon", "title", "name", "date", "time", "speaker", "passage", "topical", "description", "summary",
    "topics", "sections", "picture", "ai_content", "public", "note", "from", "media", "transcript", "goes_out", "goes_to", "posts",
)
LAST = ("sources", "history")
BESIDE = ("id", "type", "public", "note", "from", "transcript", "picture", *LAST)  # what a record has that is no piece of it by itself

# A sermon's picture is kept as a compressed copy no larger than this.
PICTURE_BYTES = 400_000
PICTURE_SIZE = (1920, 1080)

IN_THE_WORK = ("recording", "video", "subtitles", "loudness", "wording", "filed")  # a sermon's pieces that are no part of its record


class _Books:
    """Held while a record is read afresh, written to and saved, so that no other thread or
    process writes in between. Taken again by whoever has it."""

    def __init__(self):
        self._thread, self._depth, self._held = threading.RLock(), 0, None

    def __enter__(self):
        self._thread.acquire()
        try:
            if not self._depth:
                self._held = locks.wait("the records", "books")
        except BaseException:
            self._thread.release()
            raise
        self._depth += 1

    def __exit__(self, *_):
        self._depth -= 1
        if not self._depth:
            locks.let_go(self._held)
        self._thread.release()


BOOKS = _Books()


def _write(path: Path, text: str) -> None:
    """Write a file whole or not at all, by way of a temporary one no other writer has."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}-{threading.get_ident()}.tmp")
    try:
        tmp.write_text(text, encoding="utf-8", newline="\n")
        for turn in range(40):
            try:
                tmp.replace(path)
                break
            except PermissionError:  # Windows, while another process reads the file
                if turn == 39:
                    raise
                time.sleep(0.05)
    finally:
        tmp.unlink(missing_ok=True)


def write_json(path: Path, obj) -> None:
    _write(path, json.dumps(obj, ensure_ascii=False, indent=1) + "\n")


_judged: dict[tuple, bool] = {}


def _old(path: Path) -> bool:
    """Whether a file holds a record that is still in format 2."""
    from . import format3

    try:
        text = path.read_text(encoding="utf-8")
        if '"type": "sermon"' in text[:400]:  # as the kit writes it, and format 2 had no such line
            return False
        held = json.loads(text)
    except ValueError:
        return False  # `churchkit check` says what is wrong with it
    return isinstance(held, dict) and (format3.is_old(held) if held.get("type") else any(k in held for k in ("flow", "filled", "places")))


def _old_ones() -> bool:
    """Whether anything the church saves is still in format 2, whatever the marker says: a
    sermon, a record of another type, a run of a flow for the church as a whole. The marker is
    one of the files the kit comes with, so taking a new kit in brings the new one with it,
    before anything of the church's has been moved."""
    others = [folder for kind in contracts.types().values() if kind.name != contracts.SERMON for folder in {DATA / kind.folder, DATA / kind.name}]
    folders = [f for f in (SERMON_DIR, *others) if f.is_dir()]
    if any((DATA / "flows").glob("*.json")):
        return True
    key = tuple((str(f), f.stat().st_mtime_ns) for f in folders)
    if key not in _judged:
        _judged.clear()
        _judged[key] = any(_old(p) for f in folders for p in f.glob("*.json"))
    return _judged[key]


def data_format() -> int | None:
    """The format the data folder is in, or None when there is no marker (version 1 had
    none)."""
    if not MARKER.exists():
        return None
    try:
        said = json.loads(MARKER.read_text(encoding="utf-8"))["format"]
        if not isinstance(said, int) or isinstance(said, bool):
            raise ValueError(f"its format is {said!r}, and should be a number such as {FORMAT}")
    except (OSError, ValueError, KeyError, TypeError) as err:
        raise SystemExit(f"data/kit.json cannot be read ({err or type(err).__name__}). It says which format the church's data is in, so nothing is done without it. "
                         "Put it back as it was saved last: git checkout -- data/kit.json") from None
    return 2 if said > 2 and _old_ones() else said


def mark_format() -> None:
    write_json(MARKER, {"format": FORMAT})


# Reading and writing -----------------------------------------------------------------


class Record(dict):
    """A record as it is in its file, with the work on it beside it in `work`."""

    def __init__(self, held: dict = (), work: dict | None = None):
        super().__init__(held)
        self.work: dict = work if work is not None else {}
        self.timed: set[str] = set()  # the pieces a tool moved to match a cut, or heard more exactly: their times are other ones, and nothing of them is lost
        self.kept: dict | None = None  # the work as it was, for one that was converted when its flow had finished


def new(kind: str, record_id: str, **pieces) -> Record:
    """A record that is not on disk yet. `save` writes it."""
    return Record({"id": record_id, "type": kind, **pieces})


def _load(path: Path) -> Record:
    record = Record(json.loads(path.read_text(encoding="utf-8")))
    record.work = progress.read(ref(record)) if isinstance(record.get("id"), str) else {}
    return record


def kind_of(record: dict) -> str:
    return record.get("type") or contracts.SERMON


def is_sermon(record: dict) -> bool:
    return kind_of(record) == contracts.SERMON


def ref(record: dict) -> str:
    """What a record is called on the command line: a sermon's id, or "service/<id>"."""
    kind = kind_of(record)
    return record["id"] if kind == contracts.SERMON else f"{kind}/{record['id']}"


def called(record: dict) -> str:
    """What a person calls it: its title, or its name."""
    return record.get("title") or record.get("name") or record.get("id", "")


def work_folder(record: dict) -> Path:
    return WORK / (record["id"] if kind_of(record) == RUN else ref(record))


# A flow that works for the church as a whole, and not on one thing, keeps its current run in
# data/progress/church/<flow>.json. There is no record then: only the work.
RUN = "church"
RUN_ID = "flow-"


def is_run(record: dict) -> bool:
    return kind_of(record) == RUN


def run_of(flow_name: str) -> Record | None:
    """The current run of a flow that works for the church as a whole, or None."""
    work = progress.read(f"{RUN}/{flow_name}")
    return Record({"id": RUN_ID + flow_name, "type": RUN, "title": work.get("title") or flow_name}, work) if work else None


def begin_run(flow_name: str, title: str = "", about: str = "") -> Record:
    """Begin a fresh run of such a flow. The run before it is kept as `last`; and every run that put something to people
    and had an answer, in `kept`. `about` is what is put to people in it, whole."""
    before = progress.read(f"{RUN}/{flow_name}")
    work = {"title": title or flow_name, "run": now(), **({"about": about} if about else {}), "flows": {flow_name: {}}}
    if before.get("kept"):
        work["kept"] = before["kept"]
    steps = (before.get("flows") or {}).get(flow_name)
    if steps and before.get("about") and any(e.get("answers") for e in steps.values()):  # a decision: every one is kept
        work["kept"] = [*work.get("kept", []), {"run": before.get("run", ""), "about": before["about"], "steps": steps,
                                               **({"finished": done} if (done := (before.get("finished") or {}).get(flow_name)) else {})}]
    elif steps:
        work["last"] = {"run": before.get("run", ""), **({"about": before["about"]} if before.get("about") else {}), "steps": steps,
                        **({"finished": done} if (done := (before.get("finished") or {}).get(flow_name)) else {})}
    record = Record({"id": RUN_ID + flow_name, "type": RUN, "title": title or flow_name}, work)
    save(record)
    return record


def sealed(reference: str) -> str:
    """Another record's reference as a sermon's work may keep it. An order of service is named
    in its own ("Funeral of ..."), and may be kept on one machine only, so the name is made
    into letters that say nothing."""
    import hashlib

    kind, _, name = reference.rpartition("/")
    return f"{kind}/{hashlib.sha256(name.encode('utf-8')).hexdigest()[:12]}"


def unsealed(kept: str) -> dict | None:
    """The record a sealed reference is of, when it is on this machine."""
    return next((r for r in every(on=kept.partition("/")[0]) if sealed(ref(r)) == kept), None)


def path_for(reference: str) -> Path:
    """The file a record is kept in, by its reference."""
    kind, _, name = reference.rpartition("/")
    if kind == RUN:
        return progress.path_for(f"{RUN}/{name.removeprefix(RUN_ID)}")
    if kind and kind != contracts.SERMON:
        known = contracts.types().get(kind)
        return (DATA / known.folder / f"{name}.json" if known and contracts.kept(kind) == "repository"
                else WORK / kind / name / "record.json")
    return SERMON_DIR / f"{name}.json"


def read(reference: str) -> Record:
    kind, _, name = reference.rpartition("/")
    if kind == RUN and (run := run_of(name.removeprefix(RUN_ID))):
        return run
    path = path_for(reference)
    if not path.exists():
        raise SystemExit(f"There is no sermon with the id {reference!r} in data/sermons/." if "/" not in reference
                         else f"There is no record {reference!r}.")
    return _load(path)


def files(on: str, broken: bool = False) -> list[Path]:
    """Every record's file, of one type. `broken` is for `churchkit check`: with those it passes over elsewhere."""
    if on == contracts.SERMON:
        found = SERMON_DIR.glob("*.json")
    else:
        kind = contracts.types()[on]
        found = (DATA / kind.folder).glob("*.json") if contracts.kept(on) == "repository" else (WORK / on).glob("*/record.json")
    return sorted(p for p in found if broken or p not in progress.PASSED)


def misplaced(on: str) -> list[Path]:
    """The records of a type that are where it is not kept now: the church's setting was
    changed, and they were not moved."""
    kind = contracts.types()[on]
    return sorted((WORK / on).glob("*/record.json") if contracts.kept(on) == "repository" else (DATA / kind.folder).glob("*.json"))


def hidden(record: dict) -> bool:
    """A person has said that it is not to be shown. Nobody is working on it either."""
    return record.get("public") is False and given_by(record, "public") == "person"


def every(include_hidden: bool = True, on: str = contracts.SERMON) -> list[Record]:
    """Every sermon's record, or every record of another type, oldest id first."""
    found = [_load(p) for p in files(on)]
    return [r for r in found if include_hidden or not hidden(r)]


def on_date(on: str, day: str) -> list[dict]:
    """The records of one type with this date: the services on a sermon's day."""
    return [r for r in every(include_hidden=False, on=on) if day and r.get("date") == day]


def ordered(record: dict) -> dict:
    first = {key: record[key] for key in KEYS if key in record}
    last = {key: record[key] for key in LAST if key in record}
    return {**first, **{key: value for key, value in record.items() if key not in first and key not in last}, **last}


_LISTED = ("media", "posts", "sections", "history", "lines", "parts", "arrangements", "timed_words")


def record_text(record: dict) -> str:
    """A record as it is written to its file. Its own details are spread out one to a line.
    What there are many of (each section, each copy, each source, each line of history) is
    kept to one line an entry, so that the file stays short enough to read and a change to
    one is one changed line."""
    dump = lambda value: json.dumps(value, ensure_ascii=False)
    parts = []
    for key, value in ordered(record).items():
        if key == "sources" and isinstance(value, dict) and value:
            text = "{\n" + ",\n".join(f"  {dump(k)}: {dump(v)}" for k, v in value.items()) + "\n }"
        elif key in _LISTED and isinstance(value, list) and value:
            text = "[\n" + ",\n".join(f"  {dump(v)}" for v in value) + "\n ]"
        else:
            text = json.dumps(value, ensure_ascii=False, indent=1).replace("\n", "\n ")
        parts.append(f" {dump(key)}: {text}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def save(record: dict) -> None:
    """Write a record and the work on it. The record goes first: what was posted is then known
    even if the machine stops before the step that posted it is noted."""
    if not isinstance(record, Record):
        raise TypeError("A record to be saved is one that kit.records read or made (records.read, records.every, records.new).")
    if not is_run(record):
        if kind_of(record) == "person":
            from . import people

            if not path_for(ref(record)).exists():
                people.make_sure_private()  # however it came to be written down
            people.forget()
        settle_public(record)
        _keep_what_goes(record, path_for(ref(record)))
        _write(path_for(ref(record)), record_text(record))
    _save_work(record)


def _keep_what_goes(record: Record, path: Path) -> None:
    """What a person wrote in the record as it is on disk, and is not in it any more, is kept (kit.aside) before the file is
    written over. Every record is saved through here, whichever command changed it. Of a person no address is kept: it
    stands with them alone."""
    if not path.exists():
        return
    try:
        was = _load(path)
        pieces = [*(contracts.types()[kind_of(was)].pieces), "note"]
        old = {part: value for piece in pieces if piece != "sermon_bounds" and not (piece == "reach" and kind_of(was) == "person") for part, value in written_by_a_person(was, piece).items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):  # nobody can say what is in it: the file whole
        aside.keep(path)
        return
    for part, value in old.items():
        piece = part.partition(".")[0]
        if piece not in record.timed and _lost(value, _values(record, part).get(part), ("sermon_bounds", "duration", "shift") if piece == "media" else ()):
            aside.keep_value(ref(was), part, value)
    record.timed.clear()


def _save_work(record: Record) -> None:
    """Write the work on a record, or take its file away when nothing is left of it."""
    name = record["id"].removeprefix(RUN_ID) if is_run(record) else record["id"]
    path = progress.path_for(f"{kind_of(record)}/{name}")
    if progress.empty(record.work):
        path.unlink(missing_ok=True)
        return
    record.work["for"] = f"{kind_of(record)}/{name}"
    text = progress.text(record.work)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        _write(path, text)


def jot(record: dict, flow: str, step: str, **said) -> None:
    """Keep something of one step that is no change to the record: why a tool says "not yet",
    what a question was asked about. It is written to the file at once, and to the record in
    hand. None takes a thing away. Nothing is written for a flow it is not on."""
    with BOOKS:
        held = progress.read(f"{RUN}/{flow}" if is_run(record) else ref(record))
        before = json.dumps(held, sort_keys=True)
        for work in (held, progress.of(record)):
            steps = (work.get("flows") or {}).get(flow)
            if steps is None:
                continue
            entry = steps.setdefault(step, {})
            for key, value in said.items():
                if value is None:
                    entry.pop(key, None)
                else:
                    entry[key] = value
            if not entry:
                del steps[step]
        if json.dumps(held, sort_keys=True) != before:
            _save_work(Record(record, held))


def new_id(day: str, title: str, used: set[str]) -> str:
    base = f"{day}-{slugify(title)}"
    candidate, n = base, 2
    while candidate in used:
        candidate, n = f"{base}-{n}", n + 1
    return candidate


def used_ids(among: list[dict]) -> set[str]:
    """The ids that are taken: also one that a record had before. What was named after it, and sent somewhere, is that one's."""
    return {i for r in among for i in (r["id"], *ids_before(r))}


def first_known(record: dict) -> str:
    """What tells one record from every other for good, whatever id it takes: a few letters that say nothing."""
    import hashlib

    begun = next((str(line.get("at")) for line in history.lines(record, "made")), "")
    return hashlib.sha256(f"{kind_of(record)}/{(ids_before(record) or [record['id']])[0]} {begun}".encode("utf-8")).hexdigest()[:16]


def ids_before(record: dict) -> list[str]:
    """The ids a record had before it took the one it has, oldest first."""
    return [line["was"]["id"] for line in history.lines(record, "changed") if (line.get("was") or {}).get("id")]


def known_as(old: str, among: list[dict]) -> dict | None:
    """The sermon that had this id before it took its real one, until it is public."""
    return next((r for r in among if old in ids_before(r) and not is_public(r)), None)


def rename(record: dict, new: str) -> None:
    """Give a sermon a new id, moving every file that is named after it. Only for a
    sermon that is not public yet: its page's address comes from the id."""
    old = record["id"]
    if old == new:
        return
    _keep_what_goes(record, path_for(old))
    for noted in (WROTE, STORED):
        if mark := _kits_own(noted).get(old):
            _note_kits_own(noted, old, "")
            _note_kits_own(noted, new, mark)
    for folder, suffix in ((TRANSCRIPT_DIR, ".json"), (PICTURE_DIR, ".jpg")):
        if (folder / f"{old}{suffix}").exists():
            (folder / f"{old}{suffix}").replace(folder / f"{new}{suffix}")
    if (WORK / old).is_dir() and not (WORK / new).exists():
        (WORK / old).rename(WORK / new)
    for key, folder in (("transcript", "transcripts"), ("picture", "pictures")):
        pointer = record.get(key)
        if isinstance(pointer, dict) and pointer.get("file", "").startswith(f"{folder}/{old}."):
            pointer["file"] = pointer["file"].replace(f"{folder}/{old}.", f"{folder}/{new}.", 1)
    record["id"] = new
    history.add(record, "changed", by="tool", tool="kit", parts=["id"], was={"id": old})
    save(record)
    path_for(old).unlink(missing_ok=True)
    progress.path_for(old).unlink(missing_ok=True)
    if is_sermon(record) and "clip" in contracts.types():
        from . import clips

        clips.moved_with(old, new)


# Transcripts -------------------------------------------------------------------------


def transcript_text(transcript: dict) -> str:
    """A transcript as it is written to its file: one sentence on each line, so a person
    can read it and a change to one sentence shows as one changed line."""
    dump = lambda value: json.dumps(value, ensure_ascii=False)
    lines = [
        "{",
        f' "model": {dump(transcript["model"])},',
        f' "duration": {dump(transcript["duration"])},',
        *(f' "{key}": {dump(value)},' for key, value in transcript.items() if key not in ("model", "duration", "segments")),
        ' "segments": [',
        ",\n".join(f"  [{dump(s[0])}, {dump(s[1])}, {dump(s[2])}]" for s in transcript["segments"]),
        " ]",
        "}",
    ]
    return "\n".join(lines) + "\n"


def words_fingerprint(transcript: dict) -> str:
    """A fingerprint of a transcript's sentences: their times and words, nothing measured."""
    import hashlib

    said = json.dumps([[s[0], s[1], s[2]] for s in transcript["segments"]], ensure_ascii=False)
    return "sha256:" + hashlib.sha256(said.encode("utf-8")).hexdigest()


def corrected(record: dict) -> bool | None:
    """Has the transcript's file been changed since the kit wrote it (a person corrected
    it)? None when the kit cannot tell: it was written before 0.6.4, which kept no
    fingerprint of it."""
    pointer = record.get("transcript")
    if not isinstance(pointer, dict) or not pointer.get("made"):
        return None
    transcript = read_transcript(record)
    if transcript is None:
        return False
    now = words_fingerprint(transcript)
    if now != pointer["made"] and now == _kits_own(WROTE).get(record["id"]):
        pointer["made"] = now  # the kit wrote it, and was stopped before it had saved the record
    return now != pointer["made"]


# The sentences the kit wrote last into each transcript, by sermon: noted before the file is written. The record says
# the same (`made`) once it is saved. A stop between the two would make the kit's own words a person's.
WROTE = WORK / "_kit" / "transcripts-written.json"


# And the pictures it stored last, by the bytes of the file: one that is another now was replaced by hand.
STORED = WORK / "_kit" / "pictures-written.json"


def plain_model(name: str) -> bool:
    """A model's name as the kit's transcriber writes it (large-v3-turbo, or an
    organisation/model): not a description of how a transcript was made by hand."""
    return bool(re.fullmatch(r"[\w.\-]+(/[\w.\-]+)?", name or ""))


def _note_kits_own(noted: Path, record_id: str, mark: str) -> None:
    with BOOKS:
        held = _kits_own(noted)
        if held.get(record_id, "") != mark:
            write_json(noted, {**{k: v for k, v in held.items() if k != record_id}, **({record_id: mark} if mark else {})})


def _kits_own(noted: Path) -> dict[str, str]:
    try:
        held = json.loads(noted.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return held if isinstance(held, dict) else {}


def write_transcript(sermon_id: str, transcript: dict, kits: bool | None = None) -> Path:
    """Write a transcript's file. `kits` says whether the words in it are the kit's own; None that nothing is known."""
    path = TRANSCRIPT_DIR / f"{sermon_id}.json"
    if kits is not None:
        _note_kits_own(WROTE, sermon_id, words_fingerprint(transcript) if kits else "")
    _write(path, transcript_text(transcript))
    return path


def read_transcript(record: dict) -> dict | None:
    pointer = record.get("transcript")
    if not isinstance(pointer, dict) or not pointer.get("file"):
        return None
    path = DATA / pointer["file"]
    return json.loads(path.read_text(encoding="utf-8")) if path not in progress.PASSED and path.exists() else None


# Whether it is on the website ----------------------------------------------------------


NONE_READY = ("No sermon is ready for the website yet. A sermon is shown once it has a title, a date, and "
              "somewhere to play or a transcript to read, and has been approved where its flow has a pause. "
              "`churchkit next` says what each one is waiting for.")


def settle_public(record: dict) -> None:
    """Write down whether the sermon may be shown, which the website goes by (`public`). A
    flow's approval lets it out, and so does a flow that asks for none. It is taken back
    only while the sermon is there to be read alone and what was approved has changed: one
    that plays somewhere is out already, and one that was there before stays. What a person
    said of it stands. While a flow it is on cannot be read, nobody knows whether it asks for
    a yes, and nothing is written. One that was taken off a flow while it waited for a yes
    (`flows.leave`) stays off until there is one."""
    if not is_sermon(record) or "public" in record and given_by(record, "public") == "person":
        return
    from . import flows

    if flows.unread(record):
        return
    waits, before = flows.unapproved(record), record.get("public")
    if before:
        out = not waits or bool(playable(record)) or not flows.approval_withdrawn(record, waits)
    elif (why := flows.kept_back(record)) and not waits:
        return  # nothing is asked of it now, and it is held all the same: it was taken off a flow, or that was changed and nobody who may has said yes to it
    else:
        out = not why
    if before != out:
        record["public"] = out
        history.set_source(record, "public", "tool", "approval" if out else "kit")


def left_waiting(record: dict) -> bool:
    """Whether it was taken off a flow while it waited for a yes there, and nobody has said
    since that it may be shown."""
    return not record.get("public") and history.source(record, "public").get("tool") == LEFT


def is_public(record: dict, readable: bool | None = None) -> bool:
    """A sermon is on the website once it may be shown and has a title, a date, and
    somewhere to play or a transcript to read. One with nowhere to play is shown to read
    unless the website's setting `readable` is off; `readable` given here stands in for it."""
    return bool(record.get("public")) and _showable(record, readable)


def _showable(record: dict, readable: bool | None) -> bool:
    return bool(record.get("title") and record.get("date")) and (bool(playable(record)) or _readable(record, readable))


def _readable(record: dict, readable: bool | None) -> bool:
    return bool(shown_to_read() if readable is None else readable) and has(record, "transcript")


def held_back(record: dict, readable: bool | None = None) -> str:
    """The pause that alone keeps a sermon off the website, or ""."""
    if record.get("public") or hidden(record) or not _showable(record, readable):
        return ""
    from . import flows

    return flows.unapproved(record)


def to_read_only(record: dict) -> bool:
    """On the website to be read, with nowhere to play yet."""
    return is_public(record) and not playable(record)


def shown_to_read() -> bool:
    """The website's setting `readable`: whether a sermon with a transcript and nowhere to
    play is shown, to be read. On unless the church turned it off."""
    from . import tools

    try:
        return bool(tools.settings_for(tools.get("make-website")).get("readable", True))
    except Exception:  # no website, or its settings cannot be read: the default
        return True


# What a record has -------------------------------------------------------------------


def _file(record: dict, piece: str) -> dict:
    """What the work notes of a working file; {} when there is none. The work on a sermon that
    has finished is gone, and the machine that has its files keeps what was noted of them."""
    if not isinstance(record, Record):
        return {}
    held = progress.file(record, piece)
    if held is None and not record.work and history.finished(record):
        held = (_kept_work(record).get("files") or {}).get(piece)
    return held if isinstance(held, dict) else {}


def _kept_work(record: dict) -> dict:
    """The whole of the work on a sermon that has finished, as this machine kept it."""
    from . import flows

    path = work_folder(record) / flows.LAST
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def recording_path(record: dict) -> Path | None:
    """Where the sermon's recording is on this machine, or None when it is not held here."""
    held = _file(record, WORKING)
    path = work_folder(record) / held["file"] if held.get("file") else None
    return path if path and path.exists() else None


def recordings(record: dict) -> list[dict]:
    """Each recording that was taken in for this one, as it arrived: {"original",
    "fingerprint", "duration", "filed"}. The one being worked on is in the work; one whose
    flow has finished is in the history."""
    held = progress.file(record, WORKING) or {}
    now_ = [{**{k: held[k] for k in ("original", "fingerprint", "duration") if held.get(k)}, "filed": progress.of(record).get("filed")}] if held.get("file") else []
    return now_ + [line["recording"] for line in reversed(history.lines(record, "finished")) if line.get("recording")]


def work_files() -> list[str]:
    """The pieces kept as files in work/, which git never holds."""
    return [p.name for p in contracts.pieces().values() if p.kept == "work"]


def file_of(record: dict, piece: str) -> Path | None:
    """Where a piece that is a file is on this machine, or None when it is not here."""
    kept = contracts.pieces()[piece].kept
    held = _file(record, piece) if kept == "work" else record.get(piece)
    if not isinstance(held, dict) or not held.get("file"):
        return None
    path = (work_folder(record) if kept == "work" else DATA) / held["file"]
    return path if path.is_file() else None


def elsewhere(record: dict) -> dict[str, str]:
    """The working files that the work names and this machine does not have:
    {piece: "work/<id>/<file>"}. Made on another machine, they stay there: work/ is never
    saved to the repository."""
    return {p: f"work/{ref(record)}/{held['file']}" for p in work_files()
            if (held := _file(record, p)).get("file") and not (work_folder(record) / held["file"]).exists()}


def here(record: dict) -> dict[str, str]:
    """The working files that are on this machine: {piece: "work/<id>/<file>"}."""
    return {p: f"work/{ref(record)}/{held['file']}" for p in work_files()
            if (held := _file(record, p)).get("file") and (work_folder(record) / held["file"]).exists()}


AWAY = ("made on another machine and not on this one. Do this step on that machine, or copy the sermon's "
        "folder in work/ from there to here (docs/fixing-things.md, \"A sermon's files on another machine\")")


def unsent(record: dict) -> dict:
    """The words that were written and never posted when its last flow finished."""
    return (history.finished(record) or {}).get("unsent") or {}


def written_words(record: dict) -> dict:
    """The title and words written for each place, by place: those still to be posted, and
    for a place with none waiting, those it was posted with."""
    out = {p["at"]: {"title": p.get("title", ""), "words": p["words"]} for p in reversed(copies.posts(record)) if p.get("words")}
    out = {**{place: {"title": w.get("title", ""), "words": w["words"]} for place, w in unsent(record).items() if w.get("words")}, **out}
    waiting = progress.words(record) if isinstance(record, Record) else {}
    return {**out, **{place: {"title": w.get("title", ""), "words": w["words"]} for place, w in waiting.items() if w.get("words")}}


def has(record: dict, piece: str, settings: dict | None = None) -> bool:
    """Whether it has a piece. For `posts` and `wording` the tool's own settings say which
    place is meant (`place`, or a list in `places`). It has `media` when there is a copy that
    can be played or fetched."""
    settings = settings or {}
    if piece == "media":
        return bool(playable(record))
    if piece == "posts":
        return bool(copies.posted(record, settings["place"]) if settings.get("place") else copies.posts(record))
    if piece == "wording":
        written = written_words(record)
        wanted = settings.get("places") or ([settings["place"]] if settings.get("place") else [*written, *(p["at"] for p in copies.posts(record))])
        return bool(wanted) and all(written.get(p) for p in wanted)
    if piece == "sermon_bounds":
        return get(record, piece) is not None
    if piece == "loudness":
        return _file(record, WORKING).get("loudness") is not None
    if piece == "filed":
        return bool(isinstance(record, Record) and record.work.get("filed"))
    if piece == "transcript":
        pointer = record.get("transcript")
        return isinstance(pointer, dict) and (DATA / pointer.get("file", "-")).exists()
    if piece in work_files():
        held = _file(record, piece)
        return bool(held.get("file")) and (work_folder(record) / held["file"]).exists()
    if piece in ("topical", "ai_content"):
        return piece in record
    value = record.get(piece)
    return value is not None and value != "" and value != [] and value != {}


def get(record: dict, piece: str, settings: dict | None = None):
    """A piece as a task receives it: the transcript's sentences, the recording's full
    path, and so on. None when there is none. A tool's settings say which place it works on,
    as for `has`: a tool that posts to one place is given the wording for that place only.
    Where the sermon is counts as known once somebody has said so, and not while a file is
    only measured."""
    if piece == "sermon_bounds":
        if isinstance(record, Record) and (again := record.work.get("cut_again")):
            return {**again, "of": "whole"}
        return dict(copies.bounds(record)) if copies.bounds(record) and bounds_given(record) else None
    if not has(record, piece, settings) and piece != "topical":
        return None
    if piece == "transcript":
        return read_transcript(record)
    if piece == "recording":
        held = _file(record, WORKING)
        return {**{k: v for k, v in held.items() if k not in ("sermon_bounds", "loudness", "before")}, "file": str(recording_path(record))}
    if piece == "loudness":
        return _file(record, WORKING)["loudness"]
    if piece == "filed":
        return progress.of(record)["filed"]
    if piece == "picture":
        picture = record["picture"]
        return {"file": str(DATA / picture["file"])} if picture.get("file") else dict(picture)
    if piece in work_files():
        return {"file": str(work_folder(record) / _file(record, piece)["file"])}
    if piece == "wording":
        only = (settings or {}).get("place")
        return {place: words for place, words in written_words(record).items() if only in (None, "", place)}
    return record.get(piece)


def bounds_given(record: dict) -> bool:
    """Whether somebody has said where the sermon is in the recording its transcript is timed
    on. A cut makes the recording the sermon itself, and it is then measured again."""
    on = (record.get("transcript") or {}).get("timed_on") or (WORKING if not record.get("transcript") else "")
    if on:
        return not copies.measured_only(record, on)
    return history.source(record, "transcript.sermon_bounds").get("tool") != copies.MEASURED


def source_of(record: dict, piece: str) -> dict:
    """What gave a piece, wherever it is noted: in the record, or in the work for a working
    file or the words of a post to come (`wording.<place>`)."""
    name, _, place = piece.partition(".")
    work = progress.of(record) if isinstance(record, Record) else {}
    if name == "wording" and place:
        return history.source(work, f"words.{place}") or history.source(record, f"posts.{place}.words")
    if name == "sermon_bounds":
        on = (record.get("transcript") or {}).get("timed_on") or (WORKING if not record.get("transcript") else "")
        if work.get("cut_again"):
            return history.source(work, "cut_again")
        return (history.source(work, f"{WORKING}.sermon_bounds") if on == WORKING
                else history.source(record, f"media.{on}.sermon_bounds" if on else "transcript.sermon_bounds"))
    if name in IN_THE_WORK or name in work_files():
        return history.source(work, piece) or (history.source(_kept_work(record), piece) if not work and history.finished(record) else {})
    return history.source(record, piece)


def who_gave(record: dict, piece: str) -> str:
    """Who gave a piece: "person", "tool" or "agent". With nothing noted, a person."""
    return source_of(record, piece).get("by", "person")


# Filling a record --------------------------------------------------------------------


def _mark_of(data: bytes) -> str:
    import hashlib

    return hashlib.sha256(data).hexdigest()[:16]


def store_picture(sermon_id: str, source: Path, persons: bool = False, kits: bool = False) -> dict:
    """Keep a compressed copy of a picture with the sermon and return the pointer to it. `persons`: the one that is there is a
    person's, and is kept (kit.aside). So is one that this machine cannot tell to be the kit's. `kits`: the new one is."""
    from PIL import Image

    PICTURE_DIR.mkdir(parents=True, exist_ok=True)
    path = PICTURE_DIR / f"{sermon_id}.jpg"
    with Image.open(source) as image:
        made = as_stored(image)
    if persons or sermon_id not in _kits_own(STORED):
        aside.keep(path, made)
    _note_kits_own(STORED, sermon_id, _mark_of(made) if kits else "")
    path.write_bytes(made)
    return {"file": f"pictures/{sermon_id}.jpg"}


def as_stored(image) -> bytes:
    """A picture as it is kept with a sermon: the same bytes each time for the same picture."""
    import io

    image = image.convert("RGB")
    image.thumbnail(PICTURE_SIZE)
    for quality in (86, 80, 72, 64, 56, 48, 40):
        out = io.BytesIO()
        image.save(out, "JPEG", quality=quality, optimize=True, progressive=True)
        if out.tell() <= PICTURE_BYTES:
            break
    return out.getvalue()


def _bring(source: Path, target: Path, persons: bool = False) -> None:
    """Put a file in a sermon's working folder. A file from outside `work/` (a recording
    someone handed over, or one from a folder of old recordings) is copied, so the
    church's copy cannot change when the original is changed or remade. A file the kit
    made itself in `work/` is linked where the disk allows it, to save space, as nothing
    else writes to it. `persons`: the one of that name that is there is a person's, and is
    kept (kit.aside)."""
    if target.exists():
        if target.samefile(source):
            return
        if persons and not filecmp.cmp(source, target, shallow=False):
            aside.move(target)
        else:
            target.unlink()
    if WORK.resolve() in source.resolve().parents:
        try:
            os.link(source, target)
            return
        except OSError:
            pass
    shutil.copy2(source, target)


def _bring_in(record: dict, value: dict, persons: bool = False) -> str:
    """Bring a working file into the record's folder in work/. Returns its name there."""
    source, folder = Path(value["file"]), work_folder(record)
    if source.is_absolute() and source.parent.resolve() != folder.resolve():
        folder.mkdir(parents=True, exist_ok=True)
        _bring(source, folder / source.name, persons)
    return source.name


def put(record: dict, piece: str, value, *, by: str, tool: str = "", model: str = "", at: str | None = None,
        clear: bool = False, change: bool = False, note: str = "", what: str = "changed") -> str:
    """Write one piece to a record, keeping the rules. Returns what happened: "set",
    "same", "kept" (a person's word stands), "none" (nothing was found) or "cleared".

    `change` is for a task that takes a piece and hands it back changed (a levelled
    recording, a transcript moved to match a cut). That is the task's whole purpose, so
    it goes ahead even on a piece a person gave, and the piece stays that person's.

    `value` is the piece as a task gives it. The transcript is written to its own file,
    a picture file is copied in compressed, and a working file is brought into work/ and
    noted in the work; a post's words are taken from those that were waiting for it.

    What changes in a record that has finished its flow gets a line of history, with the
    reason in `note`. `what` is "repaired" for a repair, which has to say why."""
    at = at or now()
    said = {"by": by, "tool": tool, "model": model, "at": at}
    before = _part(record, piece)
    theirs = written_by_a_person(record, piece) if by == "person" and piece in ("sermon_bounds", "media") else {}  # the rest is looked at when it is saved
    outcome = _put(record, piece, value, clear, change, **said)
    if change and by != "person" and piece in ("sections", "stretch") and isinstance(record, Record):
        record.timed.add(piece)
    left = _values(record, piece) if theirs else {}
    for part, was in theirs.items():
        if _lost(was, left.get(part)):
            aside.keep_value(ref(record), part, was)
    if outcome in ("set", "cleared") and piece not in ("wording", "loudness", "filed", "recording") and (note or what != "changed" or kept_history(record)):
        after = _part(record, piece)
        if piece in ("media", "posts"):
            keys = [k for k in after if after[k] != before.get(k)]
            parts = {f"{piece}.{k}": None for k in keys}
        else:
            parts = {} if before == after and piece != "transcript" and piece not in work_files() and not (piece == "picture" and "file" in (after or {})) else {piece: before}
        for part, was in parts.items():
            history.changed(record, part, was, by=by, tool=tool, at=at, what=what, note=note)
    return outcome


def _values(record: dict, piece: str) -> dict:
    """What a piece holds, part by part: each copy, each post, the words for each place; {} for a piece that is a file."""
    name, _, which = piece.partition(".")
    if name in ("transcript", "picture", *IN_THE_WORK[:-2], "filed") or name in work_files():
        return {}
    if name == "media":
        found = {f"media.{m['id']}": m for m in copies.media(record)}
    elif name == "posts":
        found = {f"posts.{p['at']}": p for p in copies.posts(record)}
    elif name == "wording":
        found = {f"wording.{place}": words for place, words in written_words(record).items()}
    else:
        held = _part(record, name) if name != "note" else record.get("note")
        return {name: held} if held not in (None, "", [], {}) else {}
    return json.loads(json.dumps({k: v for k, v in found.items() if not which or k == piece}))


def written_by_a_person(record: dict, piece: str) -> dict:
    """Those of them that a person gave."""
    return {part: value for part, value in _values(record, piece).items() if who_gave(record, part) == "person"}


def _lost(was, now, but: tuple[str, ...] = ()) -> bool:
    """Whether anything of a value is not in the one that is there now: a word of it, one of a list as often as it was
    there, or the order they stood in. What was only added to is all there. `but` names keys that do not count."""
    if isinstance(was, dict) and isinstance(now, dict):
        return any(k not in now or _lost(v, now[k]) for k, v in was.items() if k not in but)
    if isinstance(was, list) and isinstance(now, list):
        rest = iter(now)
        return not all(any(not _lost(v, w) for w in rest) for v in was)
    return was != now


def kept_history(record: dict) -> bool:
    """Whether a change is to have a line of its own: it has been through a flow, or is on none.
    What a flow does the first time is a week's ordinary work."""
    return bool(history.finished(record)) or bool(record.get("history")) and not (isinstance(record, Record) and progress.flows(record))


def _part(record: dict, piece: str):
    """A piece as it stands, to be compared after a change."""
    if piece == "media":
        return {m["id"]: json.dumps(m, sort_keys=True) for m in copies.media(record)}
    if piece == "posts":
        return {p["at"]: json.dumps(p, sort_keys=True) for p in copies.posts(record)}
    if piece == "sermon_bounds":
        return dict(copies.bounds(record) or {}) or None
    return json.loads(json.dumps(record.get(piece)))


def _stands(record: dict, piece: str, by: str) -> bool:
    """A person's word is there already, and something else is offering to replace it."""
    return by != "person" and who_gave(record, piece) == "person"


def persons_own(record: dict, piece: str) -> str:
    """Why a piece that is there is a person's, or "": they gave it, or corrected the transcript that the kit wrote."""
    if piece not in ("transcript", "picture") and piece not in work_files():
        return f"a person gave its {piece}" if written_by_a_person(record, piece) else ""
    if not has(record, piece):
        return ""
    if who_gave(record, piece) == "person":
        return f"a person gave this {piece}"
    if piece == "transcript":
        if corrected(record):
            return "its words were changed by hand since the kit wrote it"
        model = str(record["transcript"].get("model") or "")
        if corrected(record) is None and not plain_model(model):
            return (f"it was made before 0.6.4 by \"{model}\", not by the kit's transcriber alone, "
                    "so it may have been corrected by hand")
    path = file_of(record, piece)
    if piece == "picture" and path and _kits_own(STORED).get(record["id"], "") not in ("", _mark_of(path.read_bytes())):
        return "it was replaced by hand in its file since the kit put it there"
    return ""


def _put(record: dict, piece: str, value, clear: bool, change: bool, *, by: str, tool: str, model: str, at: str) -> str:
    said = {"by": by, "tool": tool, "model": model, "at": at}
    work = progress.of(record)
    if value is None:
        return ("cleared" if take_off(record, piece) else "none") if clear else "none"

    if piece in ("media", "posts"):
        kept = False
        before = json.dumps(record.get(piece), sort_keys=True)
        for entry in value if isinstance(value, list) else [value]:
            place = entry["at"]
            there = (copies.the_same(record, entry) or entry.get("id_there") and next((m for m in copies.media(record, place) if m.get("id_there") == entry["id_there"]), None)
                     if piece == "media" else copies.posted(record, place))
            spot = f"media.{there['id']}" if piece == "media" and there else f"posts.{place}"
            if there and not change and _stands(record, spot, by) and any(there.get(k) not in (None, v) for k, v in entry.items() if k not in ("id", "at")):
                kept = True
                continue
            if piece == "media":
                copies.add_media(record, entry, **said)
            else:
                _went_out(record, entry, **said)
        return "set" if json.dumps(record.get(piece), sort_keys=True) != before else "kept" if kept else "same"

    if piece == "wording":
        outcome = "same"
        for place, given in value.items():
            entry = {k: given[k] for k in ("title", "words") if given.get(k) is not None}
            post = copies.posted(record, place)
            held = post or (work.get("words") or {}).get(place) or {}
            changes = {k: v for k, v in entry.items() if held.get(k) != v}
            if not changes:
                if by == "person" and held and who_gave(record, f"wording.{place}") == "person":
                    _words_given(record, place, bool(post), **said)  # looked at, and right as they are
                continue
            if (held.get("words") or held.get("title")) and _stands(record, f"wording.{place}", by) or post and by != "person":
                outcome = "kept" if outcome == "same" else outcome  # a person's, or what it went out with
                continue
            if post:
                post.update(changes)
            else:
                work.setdefault("words", {}).setdefault(place, {}).update(changes)
            _words_given(record, place, bool(post), **said)
            outcome = "set"
        return outcome

    if piece == "sermon_bounds":
        if value.get("of") == "whole":
            work["cut_again"] = {"start": value["start"], "end": value["end"]}
            history.set_source(work, "cut_again", **said)
            return "set"
        if get(record, piece) is not None and _stands(record, piece, by) and not change:
            return "kept"
        if get(record, piece) == {"start": value["start"], "end": value["end"]}:
            return "same"
        copies.set_bounds(record, value, **said)
        return "set"

    if piece in IN_THE_WORK or piece in work_files():
        return _put_in_the_work(record, piece, value, change, **said)

    persons = has(record, piece) and _stands(record, piece, by)
    if not persons and by != "person" and piece in ("transcript", "picture") and persons_own(record, piece):
        # It was corrected by hand since the kit wrote it, or put in its place: it is a
        # person's now, and the record says so from here on.
        history.set_source(record, piece, "person", at=at)
        persons = True
    if persons and not change:
        return "kept"
    theirs = persons_own(record, piece)
    if piece == "transcript":
        if theirs:
            aside.keep(DATA / record[piece]["file"], transcript_text(value).encode("utf-8"))
        write_transcript(record["id"], value, kits=by != "person" and not persons)
        old = record.get("transcript") or {}
        plays = sorted((w for w in playable(record) if not w["offset"]), key=lambda w: w["kind"] != "audio")
        on = (old.get("timed_on") or _file(record, WORKING).get("copy_of") or (WORKING if _file(record, WORKING) else "")
              or (plays[0]["media"] if plays and not old else ""))
        stored = {"file": f"transcripts/{record['id']}.json", "model": value["model"], "duration": value["duration"],
                  "made": words_fingerprint(value), **({"timed_on": on} if on else {})}
        if old.get("sermon_bounds"):
            stored["sermon_bounds"] = old["sermon_bounds"]
        elif not on:
            stored["sermon_bounds"] = copies.whole_file(value["duration"])
            history.set_source(record, "transcript.sermon_bounds", "tool", copies.MEASURED, at=at)
    elif piece == "picture":
        stored = store_picture(record["id"], Path(value["file"]), bool(theirs), by != "person" and not persons) if value.get("file") else {"url": value["url"]}
    else:
        stored = value
    was = record.get(piece)
    if was == stored and piece != "transcript" and not (piece == "picture" and "file" in stored):  # a file can be new under the same name
        return "same"
    record[piece] = stored
    if not persons:
        history.set_source(record, piece, **said, was=was if by != "person" and history.short(was) else None)
    return "set"


def _words_given(record: dict, place: str, out: bool, *, by: str, tool: str, model: str, at: str) -> None:
    history.set_source(record if out else progress.of(record), f"posts.{place}.words" if out else f"words.{place}", by, tool, model, at)


def _went_out(record: dict, post: dict, *, by: str, tool: str, model: str, at: str) -> None:
    """Write down a post. The words that were waiting for that place went out with it, so they
    are its own from now on."""
    work = progress.of(record)
    waiting = (work.get("words") or {}).pop(post["at"], None)
    if waiting:
        if not work["words"]:
            del work["words"]
        post = {**waiting, **{k: v for k, v in post.items() if v not in (None, "")}}
        if gave := history.source(work, f"words.{post['at']}"):
            record.setdefault("sources", {})[f"posts.{post['at']}.words"] = gave
            history.drop_source(work, f"words.{post['at']}")
    copies.add_post(record, post, by=by, tool=tool, model=model, at=at)


HELD = ".a-persons-"  # goes before the name of a person's file while a tool that makes its own of that name runs


@contextmanager
def held_from_a_tool(record: dict | None, pieces):
    """While a tool makes these pieces, a person's own file of one is out of its way: it writes straight into the folder,
    before anybody has looked whether its own is taken. Then it is back where it was, unless the tool's was put in its place;
    and that one is kept (kit.aside). One of the kit's that was changed by hand in its file stays, since a tool may read what
    it made before, and a copy of it is kept."""
    away = []
    if record is not None and not is_run(record):
        from . import media

        for held in work_folder(record).glob(f"{HELD}*") if work_folder(record).is_dir() else ():  # from a run that was ended in the middle
            held.replace(held.with_name(held.name.removeprefix(HELD)))
        for piece in pieces:
            path = file_of(record, piece) if piece in work_files() else None
            if path is None or path.parent != work_folder(record) or any(file_of(record, p) == path for p in work_files() if p != piece):
                continue  # not here, or the recording itself, which is the video as well
            wrote = source_of(record, piece).get("of")
            if who_gave(record, piece) != "person":
                if wrote and media.fingerprint(path)[7:23] != wrote:
                    aside.keep(path)
                continue
            hidden_ = path.with_name(HELD + path.name)
            path.replace(hidden_)
            if hidden_.stat().st_nlink > 1:  # it shares its bytes with a file that the tool may write into
                own = path.with_name(f"{HELD}{path.name}.part")
                shutil.copy2(hidden_, own)
                own.replace(hidden_)
            away.append((piece, path, hidden_))
    went_well = False
    try:
        yield
        went_well = True
    finally:
        for piece, path, held in away:
            if went_well and who_gave(record, piece) != "person" and path.exists():
                made = path.with_name(f"{path.name}.made")  # the copy has the name that it had
                path.replace(made)
                held.replace(path)
                aside.move(path)
                made.replace(path)
            else:
                held.replace(path)


def _put_in_the_work(record: dict, piece: str, value, change: bool, *, by: str, tool: str, model: str, at: str) -> str:
    """A working file, or what is noted of the recording."""
    said = {"by": by, "tool": tool, "model": model, "at": at}
    work, held = progress.of(record), _file(record, piece)
    files = work.setdefault("files", {}) if piece != "filed" else {}
    try:
        if piece == "filed":
            work["filed"] = value
            history.set_source(work, piece, **said)
            return "set"
        if piece == "loudness":
            there = files.get(WORKING)
            if there is None:
                raise SystemExit(f"{ref(record)} has no recording in work/, so there is nothing its loudness is of.")
            if "loudness" in there and _stands(record, piece, by) and not change:
                return "kept"
            if there.get("loudness") == value:
                return "same"
            persons = "loudness" in there and _stands(record, piece, by)
            there["loudness"] = value
            if not persons:
                history.set_source(work, piece, **said)
            return "set"
        persons = bool(held) and _stands(record, piece, by)
        if persons and not change:
            return "kept"
        stored = {"file": _bring_in(record, value, bool(held) and who_gave(record, piece) == "person" and held.get("file") == Path(value["file"]).name)}
        if piece == WORKING:
            stored.update(original=value.get("original") or held.get("original") or stored["file"], kind=value["kind"])
            # The fingerprint is the recording as it arrived: a levelled or cut copy keeps it.
            for key, given in (("duration", value.get("duration")), ("fingerprint", value.get("fingerprint") or held.get("fingerprint")),
                               ("copy_of", value.get("copy_of", held.get("copy_of") if change else None)),
                               ("loudness", held.get("loudness") if change else None)):
                if given not in (None, ""):
                    stored[key] = given
        of = ""
        if (work_folder(record) / stored["file"]).is_file():
            from . import media

            of = media.fingerprint(work_folder(record) / stored["file"])[7:23]
        before = history.source(work, piece).get("of", "")
        same = piece == WORKING and {k: v for k, v in held.items() if k not in ("sermon_bounds", "before")} == stored and (not before or of == before)
        if piece == WORKING:
            _measure(record, held, stored, value.get("cut"), change, at)
        if same:
            return "same"
        files[piece] = stored
        if not persons:
            history.set_source(work, piece, **said)
        if of:  # what is in the file: another one may come under the same name
            work.setdefault("sources", {}).setdefault(piece, {"by": "person", "at": at, "kit": history.kit()})["of"] = of
        return "set"
    finally:
        if not work.get("files"):
            work.pop("files", None)


def _measure(record: dict, held: dict, stored: dict, cut: dict | None, change: bool, at: str) -> None:
    """Say where the sermon is in a recording that has just come: as it was, when the same
    recording was only levelled, or is handed over once more; the whole of it, when it was cut
    (`cut` is where the new file begins and ends, in seconds of the transcript as it was) or is
    another one. What a person had said of the one before is then no longer so, and is kept as
    `before`, so that they are told, and asked again (kit.edges)."""
    if cut:
        copies.cut_to(record, cut["start"], cut["end"], at=at)
    spot = f"{WORKING}.sermon_bounds"
    same = change or (held.get("fingerprint") and held["fingerprint"] == stored.get("fingerprint")  # handed over once more, and not cut since
                      and abs((held.get("duration") or 0) - (stored.get("duration") or 0)) <= 1)
    persons = held.get("file") and held.get("sermon_bounds") and history.given_by(progress.of(record), spot) == "person"
    if not cut and (said := held["sermon_bounds"] if persons and not same else held.get("before")):
        stored["before"] = said
    if held.get("sermon_bounds") and not cut and (same or not held.get("file")):  # said already, before there was a file
        stored["sermon_bounds"] = held["sermon_bounds"]
        return
    history.drop_source(progress.of(record), spot)
    if stored.get("duration"):
        stored["sermon_bounds"] = copies.whole_file(stored["duration"])
        history.set_source(progress.of(record), spot, "tool", copies.MEASURED, at=at)


def take_off(record: dict, piece: str) -> bool:
    """Take a piece off, with what is noted of who gave it. For one copy or one place it is
    `media.<id>`, `posts.<place>` or `wording.<place>`. Returns whether there was anything."""
    name, _, which = piece.partition(".")
    work = progress.of(record)
    if name == "media" and which:
        found = copies.one(record, which)
        if found:
            record["media"].remove(found)
            history.drop_source(record, piece)
            for post in copies.posts(record):
                if post.get("media") == which:
                    del post["media"]
                    post.update({k: found[k] for k in ("url", "id_there") if k in found and k not in post})
            if not record["media"]:
                del record["media"]
            transcript = record.get("transcript") or {}
            if transcript.get("timed_on") == which:
                copies.untie(record, found)
        return bool(found)
    if name == "posts" and which:
        found = copies.posts(record, which)
        record["posts"] = [p for p in copies.posts(record) if p not in found]
        history.drop_source(record, piece)
        if not record["posts"]:
            del record["posts"]
        return bool(found)
    if name == "wording" and which:
        found = (work.get("words") or {}).pop(which, None)
        history.drop_source(work, f"words.{which}")
        if not work.get("words"):
            work.pop("words", None)
        return found is not None
    if name == "sermon_bounds":
        if work.pop("cut_again", None) is not None:
            history.drop_source(work, "cut_again")
            return True
        if get(record, name) is None:
            return False
        copies.forget_bounds(record)
        return True
    if name == "loudness":
        history.drop_source(work, name)
        return _file(record, WORKING).pop("loudness", None) is not None
    if name == "filed":
        history.drop_source(work, name)
        return work.pop("filed", None) is not None
    if name in work_files():
        if name == WORKING and (record.get("transcript") or {}).get("timed_on", WORKING) == WORKING:
            copies.forget_carried(record)
        if (path := file_of(record, name)) and who_gave(record, name) == "person":
            aside.move(path)  # or the kit's own would be written over it, under the same name
        history.drop_source(work, name)
        found = (work.get("files") or {}).pop(name, None)
        if not work.get("files"):
            work.pop("files", None)
        return found is not None
    if name not in record:
        return False
    value = record.pop(name)
    history.drop_source(record, name)
    if name in ("transcript", "picture") and isinstance(value, dict) and value.get("file"):
        path = DATA / value["file"]  # its own file in data/ goes with it, and a copy stays on this machine
        aside.keep(path)
        path.unlink(missing_ok=True)
    return True


def sort_key(record: dict) -> str:
    """Newest first is by the day it was preached, and on one day by when it went out."""
    return f"{record.get('date') or str(record.get('sermon') or '')[:10]} {copies.first_out(record)}"
