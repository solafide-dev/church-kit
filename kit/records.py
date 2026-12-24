"""The records: reading them, writing them, and the rules for filling them.

Most of this is about sermons, the first type of thing the kit kept. A record of any
other type (contracts/types/) says its `type`, and is kept in data/<type>/<id>.json, or
in work/<type>/<id>/record.json for a type that stays on this machine. Its reference,
which every command takes and prints, is "<type>/<id>"; a sermon's is its id.

A record (data/sermons/<id>.json) holds everything about one sermon, or points to the
file that does: the transcript in data/transcripts/, the picture in data/pictures/, the
recording in work/<id>/ on the machine that holds it.

Every piece records what filled it, under `filled`. A piece with no entry there is a
person's word. No tool replaces a person's word.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from . import DATA, FORMAT, PICTURE_DIR, SERMON_DIR, TRANSCRIPT_DIR, WORK
from . import contracts, copies, locks, progress
from .text import slugify

ID = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")
MARKER = DATA / "kit.json"

# The order keys are written in, so every record reads the same way.
KEYS = (
    "id", "type", "title", "name", "date", "speaker", "passage", "topical", "description", "summary",
    "topics", "sections", "duration", "published", "bounds", "recording", "video", "loudness",
    "transcript", "picture", "subtitles", "places", "altered", "hidden", "note", "source", "flow", "filled", "sources", "history",
)
PLACE_KEYS = ("id", "url", "audio", "bytes", "offset", "at", "hidden", "title", "words")

# A sermon's picture is kept as a compressed copy no larger than this.
PICTURE_BYTES = 400_000
PICTURE_SIZE = (1920, 1080)

_YOUTUBE = re.compile(r"^https://(?:www\.|m\.)?(?:youtube\.com/|youtu\.be/)")


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class _Books:
    """Held while a record or its notes are read afresh, written to and saved, so that no
    other thread or process writes in between. Taken again by whoever has it."""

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


def data_format() -> int | None:
    """The format the data folder is in, or None when there is no marker (version 1 had
    none)."""
    if not MARKER.exists():
        return None
    return json.loads(MARKER.read_text(encoding="utf-8")).get("format")


def mark_format() -> None:
    write_json(MARKER, {"format": FORMAT})


# Reading and writing -----------------------------------------------------------------


class Record(dict):
    """A record as it is in its file, with the work on it beside it (`kit.progress`): its
    own file, read with the record and saved with it."""

    def __init__(self, held: dict = (), work: dict | None = None):
        super().__init__(held)
        self.work: dict = work if work is not None else {}


def new(kind: str, record_id: str, **pieces) -> Record:
    """A record that is not on disk yet. `save` writes it."""
    return Record({"id": record_id, "type": kind, **pieces})


def _load(path: Path) -> Record:
    record = Record(json.loads(path.read_text(encoding="utf-8")))
    record.work = progress.read(ref(record)) if isinstance(record.get("id"), str) else {}
    return record


# A flow that works for the church as a whole, and not on one sermon, keeps the state of
# its current run in data/flows/<flow>.json. Its "record" has this id, and no pieces.
RUNS = DATA / "flows"
RUN_ID = "flow-"


def ref(record: dict) -> str:
    """What a record is called on the command line: a sermon's id, or "service/<id>"."""
    kind = record.get("type") or contracts.SERMON
    return record["id"] if kind == contracts.SERMON else f"{kind}/{record['id']}"


def called(record: dict) -> str:
    """What a person calls it: its title, or its name."""
    return record.get("title") or record.get("name") or record.get("id", "")


def work_folder(record: dict) -> Path:
    return WORK / ref(record)


# What only the machine doing the work needs to know of a record is kept in its working
# folder, and never in the record, which may be saved where anyone can read it: why a tool
# says "not yet" (`not_yet`), what a question at a pause was asked about (`asked`), and a
# step that `kit go` leaves alone (`left`). Each is by step.


def noted(record: dict, kind: str) -> dict:
    path = work_folder(record) / "notes.json"
    return json.loads(path.read_text(encoding="utf-8")).get(kind, {}) if path.exists() else {}


def note(record: dict, kind: str, step: str, value) -> None:
    """Keep one of these notes, or take it away with None."""
    path = work_folder(record) / "notes.json"
    with BOOKS:
        held = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        if held.get(kind, {}).get(step) == value:
            return
        held.setdefault(kind, {})[step] = value
        if value is None:
            del held[kind][step]
        write_json(path, held)


def sealed(reference: str) -> str:
    """Another record's reference as a sermon's record may keep it. An order of service is
    named in its own ("Funeral of ..."), so the name is made into letters that say nothing."""
    import hashlib

    kind, _, name = reference.rpartition("/")
    return f"{kind}/{hashlib.sha256(name.encode('utf-8')).hexdigest()[:12]}"


def unsealed(kept: str) -> dict | None:
    """The record a sealed reference is of, when it is on this machine."""
    return next((r for r in every(on=kept.partition("/")[0]) if sealed(ref(r)) == kept), None)


def path_for(sermon_id: str) -> Path:
    """The file a record is kept in, by its reference."""
    kind, _, name = sermon_id.rpartition("/")
    if kind:
        known = contracts.types().get(kind)
        return (DATA / known.folder / f"{name}.json" if known and contracts.kept(kind) == "repository"
                else WORK / kind / name / "record.json")
    if sermon_id.startswith(RUN_ID) and (RUNS / f"{sermon_id[len(RUN_ID):]}.json").exists():
        return RUNS / f"{sermon_id[len(RUN_ID):]}.json"
    return SERMON_DIR / f"{sermon_id}.json"


def run_of(flow_name: str) -> dict | None:
    """The current run of a flow that works for the church as a whole, or None."""
    path = RUNS / f"{flow_name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def begin_run(flow_name: str, title: str = "") -> dict:
    """Begin a fresh run of such a flow. The run before it is kept as `last`."""
    before = run_of(flow_name) or {}
    record = {"id": RUN_ID + flow_name, "title": title or flow_name, "run": now(),
              "flow": {"name": flow_name, "steps": {}}}
    if before.get("flow", {}).get("steps"):
        record["last"] = {"run": before.get("run", ""), "steps": before["flow"]["steps"],
                          **({"finished": before["flow"]["finished"]} if before["flow"].get("finished") else {})}
    write_json(RUNS / f"{flow_name}.json", record)
    return record


def read(sermon_id: str) -> dict:
    path = path_for(sermon_id)
    if not path.exists():
        raise SystemExit(f"There is no sermon with the id {sermon_id!r} in data/sermons/." if "/" not in sermon_id
                         else f"There is no record {sermon_id!r}.")
    return _load(path)


def files(on: str) -> list[Path]:
    """Every record's file, of one type."""
    if on == contracts.SERMON:
        return sorted(SERMON_DIR.glob("*.json"))
    kind = contracts.types()[on]
    return sorted((DATA / kind.folder).glob("*.json") if contracts.kept(on) == "repository" else (WORK / on).glob("*/record.json"))


def every(include_hidden: bool = True, on: str = contracts.SERMON) -> list[dict]:
    """Every sermon's record, or every record of another type, oldest id first."""
    sermons = [_load(p) for p in files(on)]
    return [s for s in sermons if include_hidden or not s.get("hidden")]


def on_date(on: str, day: str) -> list[dict]:
    """The records of one type with this date: the services on a sermon's day."""
    return [r for r in every(include_hidden=False, on=on) if day and r.get("date") == day]


def ordered(record: dict) -> dict:
    out = {key: record[key] for key in KEYS if key in record}
    out.update({key: value for key, value in record.items() if key not in out})
    if "places" in out:
        out["places"] = {
            place: {**{k: entry[k] for k in PLACE_KEYS if k in entry},
                    **{k: v for k, v in entry.items() if k not in PLACE_KEYS}}
            for place, entry in out["places"].items()
        }
    return out


def record_text(record: dict) -> str:
    """A record as it is written to its file. The sermon's own details are spread out
    one to a line. The bookkeeping (each section, each step done, what filled each
    piece) is kept to one line an entry, so the file stays short enough to read."""
    dump = lambda value: json.dumps(value, ensure_ascii=False)

    def rows(table: dict, indent: str) -> str:
        return "{\n" + ",\n".join(f"{indent} {dump(k)}: {dump(v)}" for k, v in table.items()) + f"\n{indent}}}"

    parts = []
    for key, value in ordered(record).items():
        if key == "filled" and isinstance(value, dict) and value:
            text = rows(value, " ")
        elif key == "flow" and isinstance(value, dict) and isinstance(value.get("steps"), dict) and value["steps"]:
            inner = [f"  {dump(k)}: {rows(v, '  ') if k == 'steps' else dump(v)}" for k, v in value.items()]
            text = "{\n" + ",\n".join(inner) + "\n }"
        elif key == "sections" and isinstance(value, list) and value:
            text = "[\n" + ",\n".join(f"  {dump(v)}" for v in value) + "\n ]"
        else:
            text = json.dumps(value, ensure_ascii=False, indent=1).replace("\n", "\n ")
        parts.append(f" {dump(key)}: {text}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def save(record: dict) -> None:
    _write(path_for(ref(record)), json.dumps(record, ensure_ascii=False, indent=1) + "\n" if "run" in record else record_text(record))
    if isinstance(record, Record):
        _save_work(record)


def _save_work(record: Record) -> None:
    """Write the work on a record, or take its file away when nothing is left of it."""
    path = progress.path_for(ref(record))
    if progress.empty(record.work):
        path.unlink(missing_ok=True)
        return
    record.work["for"] = f"{record.get('type') or contracts.SERMON}/{record['id']}"
    _write(path, progress.text(record.work))


def new_id(day: str, title: str, used: set[str]) -> str:
    base = f"{day}-{slugify(title)}"
    candidate, n = base, 2
    while candidate in used:
        candidate, n = f"{base}-{n}", n + 1
    return candidate


def known_as(old: str, among: list[dict]) -> dict | None:
    """The sermon that had this id before it took its real one, until it is public."""
    return next((r for r in among if old in ((r.get("flow") or {}).get("was") or []) and not is_public(r)), None)


def rename(record: dict, new: str) -> None:
    """Give a sermon a new id, moving every file that is named after it. Only for a
    sermon that is not public yet: its page's address comes from the id."""
    old = record["id"]
    if old == new:
        return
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
    path_for(old).unlink(missing_ok=True)
    save(record)


# Transcripts -------------------------------------------------------------------------


def transcript_text(transcript: dict) -> str:
    """A transcript as it is written to its file: one sentence on each line, so a person
    can read it and a change to one sentence shows as one changed line."""
    dump = lambda value: json.dumps(value, ensure_ascii=False)
    lines = [
        "{",
        f' "model": {dump(transcript["model"])},',
        f' "duration": {dump(transcript["duration"])},',
        *(f' "{key}": {dump(transcript[key])},' for key in ("filled", "refill", "punctuated", "invented", "unheard", "measured") if key in transcript),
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
    return transcript is not None and words_fingerprint(transcript) != pointer["made"]


def write_transcript(sermon_id: str, transcript: dict) -> Path:
    path = TRANSCRIPT_DIR / f"{sermon_id}.json"
    _write(path, transcript_text(transcript))
    return path


def read_transcript(record: dict) -> dict | None:
    pointer = record.get("transcript")
    if not isinstance(pointer, dict) or not pointer.get("file"):
        return None
    path = DATA / pointer["file"]
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


# What a record has -------------------------------------------------------------------


def is_youtube(place: str, entry: dict) -> bool:
    return bool(entry.get("id")) and (place == "youtube" or bool(_YOUTUBE.match(entry.get("url", ""))))


def playable(record: dict) -> list[dict]:
    """Every way the sermon can be played, in the order its places are written: each is
    {"kind": "audio" | "youtube", "place", "offset", "url", and "id" for YouTube}."""
    out = []
    for place, entry in (record.get("places") or {}).items():
        if entry.get("hidden"):
            continue
        offset = entry.get("offset", 0)
        if is_youtube(place, entry):
            url = entry.get("url") or f"https://www.youtube.com/watch?v={entry['id']}"
            out.append({"kind": "youtube", "place": place, "id": entry["id"], "url": url, "offset": offset})
        if entry.get("audio"):
            out.append({"kind": "audio", "place": place, "url": entry["audio"], "offset": offset})
    return out


NONE_READY = ("No sermon is ready for the website yet. A sermon is shown once it has a title, a date, and "
              "somewhere to play or a transcript to read, and has been approved where its flow has a pause. "
              "`uv run kit next` says what each one is waiting for.")


def is_public(record: dict, readable: bool | None = None) -> bool:
    """A sermon is on the website once it has a title, a date, and somewhere to play or a
    transcript to read. A sermon with nowhere to play is shown to read unless the website's
    setting `readable` is off; `readable` given here stands in for that setting. While its
    flow has a pause nobody has passed, or one to be passed again, it is not shown to read."""
    if record.get("hidden") or not (record.get("title") and record.get("date")):
        return False
    return bool(playable(record)) or _readable(record, readable) and not held_back(record, readable)


def _readable(record: dict, readable: bool | None) -> bool:
    return bool(shown_to_read() if readable is None else readable) and has(record, "transcript")


def held_back(record: dict, readable: bool | None = None) -> str:
    """The pause that alone keeps a sermon off the website, or ""."""
    if record.get("hidden") or not (record.get("title") and record.get("date")) or playable(record) or not _readable(record, readable):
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


def recording_path(record: dict) -> Path | None:
    """Where the sermon's recording is on this machine, or None when it is not held here."""
    held = record.get("recording")
    if not isinstance(held, dict) or not held.get("file"):
        return None
    path = work_folder(record) / held["file"]
    return path if path.exists() else None


def work_files() -> list[str]:
    """The pieces kept as files in work/, which git never holds."""
    return [p.name for p in contracts.pieces().values() if p.kept == "work"]


def file_of(record: dict, piece: str) -> Path | None:
    """Where a piece that is a file is on this machine, or None when it is not here."""
    held, kept = record.get(piece), contracts.pieces()[piece].kept
    if not isinstance(held, dict) or not held.get("file"):
        return None
    path = (work_folder(record) if kept == "work" else DATA) / held["file"]
    return path if path.is_file() else None


def elsewhere(record: dict) -> dict[str, str]:
    """The sermon's working files that its record names and this machine does not have:
    {piece: "work/<id>/<file>"}. Made on another machine, they stay there: work/ is never
    saved to the repository."""
    out = {}
    for piece in work_files():
        pointer = record.get(piece)
        if isinstance(pointer, dict) and pointer.get("file") and not (work_folder(record) / pointer["file"]).exists():
            out[piece] = f"work/{ref(record)}/{pointer['file']}"
    return out


def here(record: dict) -> dict[str, str]:
    """The sermon's working files that are on this machine: {piece: "work/<id>/<file>"}."""
    out = {}
    for piece in work_files():
        pointer = record.get(piece)
        if isinstance(pointer, dict) and pointer.get("file") and (work_folder(record) / pointer["file"]).exists():
            out[piece] = f"work/{ref(record)}/{pointer['file']}"
    return out


AWAY = ("made on another machine and not on this one. Do this step on that machine, or copy the sermon's "
        "folder in work/ from there to here (docs/fixing-things.md, \"A sermon's files on another machine\")")


def has(record: dict, piece: str, settings: dict | None = None) -> bool:
    """Whether the sermon has a piece. For `places` and `wording` the tool's own settings
    say which place is meant (`place`, or a list in `places`)."""
    settings = settings or {}
    places = record.get("places") or {}
    if piece == "plays_at":
        return bool(playable(record))
    if piece == "recording":
        return recording_path(record) is not None
    if piece == "places":
        wanted = [settings["place"]] if settings.get("place") else list(places)
        return bool(wanted) and all(
            any(places.get(p, {}).get(k) for k in ("id", "url", "audio")) for p in wanted
        )
    if piece == "wording":
        wanted = settings.get("places") or ([settings["place"]] if settings.get("place") else list(places))
        return bool(wanted) and all(places.get(p, {}).get("words") for p in wanted)
    if piece == "transcript":
        pointer = record.get("transcript")
        return isinstance(pointer, dict) and (DATA / pointer.get("file", "-")).exists()
    if piece in work_files():
        pointer = record.get(piece)
        return isinstance(pointer, dict) and (work_folder(record) / pointer.get("file", "-")).exists()
    if piece == "topical":
        return "topical" in record
    value = record.get(piece)
    return value is not None and value != "" and value != [] and value != {}


def get(record: dict, piece: str, settings: dict | None = None):
    """A piece as a task receives it: the transcript's sentences, the recording's full
    path, and so on. None when the sermon does not have it. A tool's settings say which
    place it works on, as for `has`: a tool that posts to one place needs the wording
    for that place, and is given that wording only."""
    if not has(record, piece, settings) and piece != "topical":
        return None
    if piece == "plays_at":
        return playable(record)[0]
    if piece == "transcript":
        return read_transcript(record)
    if piece == "recording":
        return {**record["recording"], "file": str(recording_path(record))}
    if piece == "picture":
        picture = record["picture"]
        return {"file": str(DATA / picture["file"])} if picture.get("file") else dict(picture)
    if piece in work_files():
        return {"file": str(work_folder(record) / record[piece]["file"])}
    if piece == "wording":
        only = (settings or {}).get("place")
        return {
            place: {"title": entry.get("title", ""), "words": entry["words"]}
            for place, entry in record["places"].items()
            if entry.get("words") and only in (None, "", place)
        }
    return record.get(piece)


def filled_by(record: dict, piece: str) -> str:
    """Who gave a piece: "person", "tool" or "agent". With no note of it, a person did."""
    return (record.get("filled") or {}).get(piece, {}).get("by", "person")


# Filling a record --------------------------------------------------------------------


def _note(record: dict, key: str, by: str, tool: str, model: str, at: str, was=None) -> None:
    filled = record.setdefault("filled", {})
    if by == "person" and not tool:
        filled.pop(key, None)  # the default: no note means a person
        return
    entry = {"by": by, "tool": tool, "at": at}
    if model:
        entry["model"] = model
    if isinstance(was, (str, int, float, bool)) and was != "" and len(str(was)) <= 300:
        entry["was"] = was
    filled[key] = entry


def _stands(record: dict, key: str, present: bool, by: str) -> bool:
    """True when a person's word is already there and something else is offering to
    replace it."""
    return present and by != "person" and filled_by(record, key) == "person"


def store_picture(sermon_id: str, source: Path) -> dict:
    """Keep a compressed copy of a picture with the sermon and return the pointer to it."""
    from PIL import Image

    PICTURE_DIR.mkdir(parents=True, exist_ok=True)
    target = PICTURE_DIR / f"{sermon_id}.jpg"
    with Image.open(source) as image:
        image = image.convert("RGB")
        image.thumbnail(PICTURE_SIZE)
        for quality in (86, 80, 72, 64, 56, 48, 40):
            image.save(target, "JPEG", quality=quality, optimize=True, progressive=True)
            if target.stat().st_size <= PICTURE_BYTES:
                break
    return {"file": f"pictures/{sermon_id}.jpg"}


def _bring(source: Path, target: Path) -> None:
    """Put a file in a sermon's working folder. A file from outside `work/` (a recording
    someone handed over, or one from a folder of old recordings) is copied, so the
    church's copy cannot change when the original is changed or remade. A file the kit
    made itself in `work/` is linked where the disk allows it, to save space, as nothing
    else writes to it."""
    if target.exists():
        if target.samefile(source):
            return
        target.unlink()
    if WORK.resolve() in source.resolve().parents:
        try:
            os.link(source, target)
            return
        except OSError:
            pass
    shutil.copy2(source, target)


def put(record: dict, piece: str, value, *, by: str, tool: str = "", model: str = "",
        at: str | None = None, clear: bool = False, change: bool = False) -> str:
    """Write one piece to a record, keeping the rules. Returns what happened: "set",
    "same", "kept" (a person's word stands), "none" (nothing was found) or "cleared".

    `change` is for a task that takes a piece and hands it back changed (a levelled
    recording, a transcript moved to match a cut). That is the task's whole purpose, so
    it goes ahead even on a piece a person gave, and the piece stays that person's.

    `value` is the piece as a task gives it. The transcript is written to its own file,
    a picture file is copied in compressed, and a recording is noted by its name in
    work/<id>/; the record then points to each."""
    at = at or now()
    sermon_id = record["id"]
    if value is None:
        if clear and piece in record:
            del record[piece]
            (record.get("filled") or {}).pop(piece, None)
            return "cleared"
        return "none"

    if piece == "media":
        before = json.dumps(record.get("media"), sort_keys=True)
        for entry in value if isinstance(value, list) else [value]:
            copies.add_media(record, entry, by=by, tool=tool, model=model, at=at)
        return "same" if json.dumps(record.get("media"), sort_keys=True) == before else "set"
    if piece == "posts":
        before = json.dumps(record.get("posts"), sort_keys=True)
        for entry in value if isinstance(value, list) else [value]:
            copies.add_post(record, entry, by=by, tool=tool, model=model, at=at)
        return "same" if json.dumps(record.get("posts"), sort_keys=True) == before else "set"

    if piece in ("places", "wording"):
        prefix = "places" if piece == "places" else "wording"
        places = record.setdefault("places", {})
        outcome = "same"
        for place, given in value.items():
            entry = places.setdefault(place, {})
            keys = ("title", "words") if piece == "wording" else [k for k in given if k not in ("title", "words")]
            changes = {k: given[k] for k in keys if k in given and given[k] is not None and entry.get(k) != given[k]}
            if not changes:
                if by == "person" and filled_by(record, f"{prefix}.{place}") == "person":
                    _note(record, f"{prefix}.{place}", by, tool, model, at)  # looked at, and right as they are
                continue
            persons = _stands(record, f"{prefix}.{place}", any(entry.get(k) for k in changes), by)
            if persons and not change:
                outcome = "kept" if outcome == "same" else outcome
                continue
            entry.update(changes)
            if not persons:
                _note(record, f"{prefix}.{place}", by, tool, model, at)
            outcome = "set"
        return outcome

    present = has(record, piece) if piece != "recording" else "recording" in record
    persons = _stands(record, piece, present, by)
    if piece == "transcript" and present and by != "person" and corrected(record):
        # Its words were corrected by hand since the kit wrote them: the transcript is a
        # person's now, and the record says so from here on.
        (record.get("filled") or {}).pop("transcript", None)
        persons = True
    if persons and not change:
        return "kept"

    if piece == "transcript":
        write_transcript(sermon_id, value)
        stored = {"file": f"transcripts/{sermon_id}.json", "model": value["model"], "duration": value["duration"],
                  "made": words_fingerprint(value)}
    elif piece == "picture":
        stored = store_picture(sermon_id, Path(value["file"])) if value.get("file") else {"url": value["url"]}
    elif piece == "recording":
        source = Path(value["file"])
        folder = work_folder(record)
        if source.is_absolute() and source.parent.resolve() != folder.resolve():
            folder.mkdir(parents=True, exist_ok=True)
            _bring(source, folder / source.name)
        old = record.get("recording") or {}
        stored = {"file": source.name, "original": value.get("original") or old.get("original") or source.name,
                  "kind": value["kind"]}
        if value.get("duration") is not None:
            stored["duration"] = value["duration"]
        # The fingerprint is the recording as it arrived: a levelled or cut copy keeps it.
        if fingerprint := value.get("fingerprint") or old.get("fingerprint"):
            stored["fingerprint"] = fingerprint
    elif piece in work_files():
        source, folder = Path(value["file"]), work_folder(record)
        if source.is_absolute() and source.parent.resolve() != folder.resolve():
            folder.mkdir(parents=True, exist_ok=True)
            _bring(source, folder / source.name)
        stored = {"file": source.name}
    else:
        stored = value

    was = record.get(piece)
    held_of = (record.get("filled") or {}).get(piece, {}).get("of", "")
    of = ""
    if piece in work_files() and (work_folder(record) / stored["file"]).is_file():
        from . import media

        of = media.fingerprint(work_folder(record) / stored["file"])[7:23]
    # A file can be new under the same name, so a piece kept as a file is always written.
    in_a_file = piece == "transcript" or piece in work_files() and piece != "recording" or (piece == "picture" and "file" in stored)
    if was == stored and not in_a_file and (not held_of or of == held_of):
        return "same"
    record[piece] = stored
    if not persons:
        _note(record, piece, by, tool, model, at, was=was if by != "person" else None)
    if of:  # what is in the file: another one may come under the same name
        record.setdefault("filled", {}).setdefault(piece, {"by": "person", "tool": "", "at": at})["of"] = of
    return "set"


def sort_key(record: dict) -> str:
    return record.get("published") or f"{record.get('date', '')}T12:00:00+00:00"
