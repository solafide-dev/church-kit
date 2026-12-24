"""Moving a church's data from format 2 to format 3, once. `uv run kit migrate` does it.

Every record is converted in memory first, and nothing is written unless all of them can be.
Then each is written: the work on it first, and the record after it, whole or not at all. So
a run that is stopped half way is run again: what is moved is left alone, and what is not is
moved. The mark that says which format the data is in is written last.

What of the old records is not in the new ones is written to work/_kit/moved-to-format-3.md.
Nothing is sent, posted or asked. The old files are in git.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from . import DATA, FORMAT, ROOT, SERMON_DIR, WORK
from . import contracts, copies, flows, format3, history, past, progress, records

RUNS = DATA / "flows"
REPORT = WORK / "_kit" / "moved-to-format-3.md"
NOTES = "notes.json"

ORDINARY = {  # what is left behind on purpose, and why
    r"flow\.steps\..+": "when and by which tool each ordinary step of a finished flow was done. Who approved it, and which steps were done, is in its history",
    r"filled\.(duration|published)": "who gave the length and the time it went out: each is part of a copy or a post now, which says who gave it",
    r"filled\.(recording|video|subtitles|loudness|filed|bulletin|presentation)": "which tool made a working file of a sermon whose work is finished",
    r"(recording\.(file|kind)|video\.file|subtitles\.file|bulletin\.file|presentation\.file)": "the names of working files of a sermon whose work is finished. What the recording was is in its history, and the machine that has the files keeps the names beside them",
}


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _old_files() -> list[tuple[str, Path]]:
    """Every record that is in format 2, by type."""
    found = [(contracts.SERMON, p) for p in sorted(SERMON_DIR.glob("*.json"))]
    for kind in contracts.types().values():
        if kind.name != contracts.SERMON:
            found += [(kind.name, p) for p in [*sorted((WORK / kind.name).glob("*/record.json")), *sorted((DATA / kind.name).glob("*.json")),
                                              *(sorted((DATA / kind.folder).glob("*.json")) if kind.folder != kind.name else [])]]
    return found


def _allowed(record: records.Record) -> bool:
    """Whether format 2 let the website show it: anything that plays, and otherwise what no
    pause of its flow held back."""
    return bool(copies.playable(record)) or bool(record.work.get("page_stays")) or not flows.unapproved(record)


def _run(path: Path) -> tuple[str, dict]:
    """The current run of a flow that works for the church as a whole, as its work."""
    old = _read(path)
    name = (old.get("flow") or {}).get("name") or path.stem
    now = lambda steps: {s: {format3.STEP.get(k, k): v for k, v in e.items()} for s, e in steps.items()}
    work = {"for": f"{records.RUN}/{name}", "title": old.get("title", name), "run": old.get("run", ""), "flows": {name: now((old.get("flow") or {}).get("steps") or {})}}
    if ended := (old.get("flow") or {}).get("finished"):
        work["finished"] = {name: ended}
    if last := old.get("last"):
        work["last"] = {**last, "steps": now(last.get("steps") or {})}
    notes = WORK / f"{records.RUN_ID}{name}" / NOTES
    for kind, said in (_read(notes) if notes.exists() else {}).items():
        for step, value in said.items():
            work["flows"][name].setdefault(step, {}).update({"waits_for": "a person", "asked": value.get("at", ""), "asked_about": value.get("showed") or {}}
                                                             if kind == "asked" else {kind: value})
    return name, work


def _fold_notes(record: records.Record, notes: dict) -> bool:
    """What this machine alone kept of a sermon that another machine moved: put into the work,
    where nothing is noted since."""
    names = progress.flows(record)
    if len(names) != 1:
        return False
    from . import format2

    old = {**format2.record(record), "filled": {p: records.source_of(record, p) for p in records.work_files()}}
    held = progress.file(record, "recording") or {}
    old.update({p: progress.file(record, p) for p in records.work_files() if progress.file(record, p)}, **({"loudness": held["loudness"]} if "loudness" in held else {}))
    if copies.bounds(record) and records.bounds_given(record):
        old["bounds"] = copies.bounds(record)
    fresh = records.Record(record, {"flows": {names[0]: {}}, **{k: v for k, v in record.work.items() if k != "flows"}})
    format3.fold(old, fresh, names[0], notes)
    did = False
    for step, entry in progress.steps(fresh, names[0]).items():
        there = progress.steps(record, names[0]).setdefault(step, {})
        if "asked" in entry and ("done" in there and "again" not in there or "asked" in there):
            entry = {k: v for k, v in entry.items() if k not in ("asked", "asked_about", "waits_for")}
        for key, value in entry.items():
            if key not in there:
                there[key], did = value, True
        if not there:
            del progress.steps(record, names[0])[step]
    return did


def notes_here() -> list[Path]:
    """What this machine kept beside the working files of sermons that are in format 3
    already: another machine moved them, and did not have it."""
    kept = [p for p in WORK.glob(f"*/{NOTES}") if (SERMON_DIR / f"{p.parent.name}.json").exists()] if WORK.is_dir() else []
    return [p for p in sorted(kept) if not format3.is_old(_read(SERMON_DIR / f"{p.parent.name}.json"))]


def move(dry_run: bool, say) -> bool:
    """Move everything that is in format 2. Returns whether there was anything to do."""
    marker = records.data_format()
    old = [(kind, path, record) for kind, path in _old_files() if format3.is_old(record := _read(path))]
    runs = sorted(RUNS.glob("*.json")) if RUNS.is_dir() else []
    misplaced = [(kind, p) for kind in contracts.types() if kind != contracts.SERMON for p in records.misplaced(kind) if not any(p == q for _, q, _ in old)]
    noted = notes_here()
    if not old and not runs and not misplaced and not noted and marker == FORMAT:
        return False

    proven = past.read() if old else past.Past()
    at, ready, lost, faults = history.now(), [], {}, []
    for kind, path, record in old:
        try:
            ready.append((path, _convert(kind, record, proven, at, lost)))
        except Exception as err:  # nothing is written while one cannot be moved
            faults.append(f"{path.relative_to(ROOT).as_posix()}: {type(err).__name__}: {err}")
    if faults:
        raise SystemExit("Nothing was moved, because these cannot be read as data format 2:\n  " + "\n  ".join(faults[:20])
                         + "\nPut them right, or tell the people who maintain ChurchKit what this says. Then run it again.")
    many = lambda n, one, more: f"{n} {one if n == 1 else more}"
    if ready:
        kinds = Counter(contracts.types()[records.kind_of(r)].title.lower() for _, r in ready)
        say("move to data format 3: " + ", ".join(f"{n} of the type {k}" if k != "sermon" else many(n, "sermon", "sermons") for k, n in kinds.items()))
        going = [r for _, r in ready if progress.flows(r)]
        say(f"write the work on {many(len(going), 'one', 'of them')} that {'has' if len(going) == 1 else 'have'} not finished a flow to data/progress/; "
            f"{len(ready) - len(going)} have finished, and keep a line in their history")
        if past_lines := sum(line.get("from") == "git" for _, r in ready for line in r.get("history") or []):
            say(f"take {many(past_lines, 'line', 'lines')} of history from git, where it proves them")
        if proven.shallow:
            print("note: this copy of the repository has only its newest commits, so little of the past is proven. For all of it, first run: git fetch --unshallow")
    begun = REPORT.exists() and any(not format3.is_old(_read(p)) for p in SERMON_DIR.glob("*.json"))
    unexpected = _report(lost, dry_run or begun)  # an earlier run, stopped half way, wrote the whole of it
    if not dry_run:
        for path, record in ready:
            _write(path, record)
    if runs:
        say(f"move {many(len(runs), 'run', 'runs')} of flows that work for the church as a whole from data/flows/ to data/progress/church/")
        for path in runs if not dry_run else ():
            name, work = _run(path)
            there = progress.path_for(f"{records.RUN}/{name}")
            if not there.exists():
                records._write(there, progress.text(work))
            path.unlink()
            notes = WORK / f"{records.RUN_ID}{name}" / NOTES
            if notes.exists():
                notes.replace(notes.with_name("notes-format-2.json"))
        if not dry_run and not any(RUNS.iterdir()):
            RUNS.rmdir()
    for kind, path in misplaced:
        say(f"move {path.relative_to(ROOT).as_posix()} to where the church has the type {kind!r} kept")
        if not dry_run:
            _put_in_place(kind, path)
    for path in noted:
        if dry_run:
            say(f"put what this machine noted of {path.parent.name} into the work on it")
            continue
        with records.BOOKS:
            record = records.read(path.parent.name)
            if _fold_notes(record, _read(path)):
                records.save(record)
                print(f"put what this machine noted of {path.parent.name} into the work on it")
        path.replace(path.with_name("notes-format-2.json"))
    if not dry_run:
        records.mark_format()
        print("The data is in format 3 now.")
    for line in unexpected:
        print(f"note: {line}")
    return True


def _convert(kind: str, old: dict, proven: past.Past, at: str, lost: dict) -> records.Record:
    name = old["id"]
    folder = WORK / (name if kind == contracts.SERMON else f"{kind}/{name}")
    notes = _read(folder / NOTES) if (folder / NOTES).exists() else {}
    kits = proven.kits(name) if kind == contracts.SERMON else lambda entry: ""
    new = format3.convert(old, notes, kits, at=at)
    if kind == contracts.SERMON:
        past.weave(new, past.lines(proven, name))
        if not records.hidden(new):
            new["public"] = _allowed(new)
            new.setdefault("sources", {})["public"] = {"by": "tool", "tool": "migrate", "at": at, "kit": history.kit()}
    history.add(new, "moved", by="tool", tool="migrate", at=at, note="To data format 3.")
    for what, value in format3.left_out(old, new).items():
        lost.setdefault(what, []).append((name, value))
    return new


def _write(path: Path, record: records.Record) -> None:
    """One record: the work on it first, so that a record in the new format always has it."""
    with records.BOOKS:
        there, folder = records.path_for(records.ref(record)), records.work_folder(record)
        if record.kept and folder.is_dir():
            records.write_json(folder / flows.LAST, record.kept)
        records._save_work(record)
        records._write(there, records.record_text(record))
        if there != path:
            path.replace(path.with_name("record-format-2.json")) if path.name == "record.json" else path.unlink()
        if (folder / NOTES).exists():
            (folder / NOTES).replace(folder / "notes-format-2.json")


def _put_in_place(kind: str, path: Path) -> None:
    """A record that is not where its type is kept, with the work on it."""
    record = _read(path)
    there, work = records.path_for(records.ref(record)), progress.path_for(records.ref(record))
    if there.exists():
        raise SystemExit(f"{there.relative_to(ROOT).as_posix()} is there already, and so is {path.relative_to(ROOT).as_posix()}. "
                         "Nothing more was moved. Look at both, take away the one that is not right, and run this again.")
    old_work = path.with_name("progress.json") if path.name == "record.json" else progress.FOLDER / kind / path.name
    if old_work.exists():
        records._write(work, old_work.read_text(encoding="utf-8"))
    records._write(there, path.read_text(encoding="utf-8"))
    path.unlink()
    old_work.unlink(missing_ok=True)


def _report(lost: dict, dry_run: bool) -> list[str]:
    """Write what was left out. Returns what of it was not left out on purpose."""
    if not lost:
        return []
    groups: dict[str, list] = {}
    odd = {}
    for what, found in lost.items():
        why = next((why for pattern, why in ORDINARY.items() if re.fullmatch(pattern, what)), "")
        if why:
            groups.setdefault(why, []).extend(name for name, _ in found)
        else:
            odd[what] = found
    text = ["# What was left out in the move to data format 3", "",
            "Written by `uv run kit migrate`. Everything else of the old records is in the new ones. The old files are in git.", "", "## Left out on purpose", ""]
    text += [f"- Of {len(set(names))} records: {why}." for why, names in groups.items()] or ["Nothing."]
    text += ["", "## Not expected", ""]
    text += [f"- `{what}`: " + "; ".join(f"{name}: {json.dumps(value, ensure_ascii=False)}" for name, value in found) for what, found in odd.items()] or ["Nothing."]
    if not dry_run:
        records._write(REPORT, "\n".join(text) + "\n")
        print(f"What was left out, and why, is in {REPORT.relative_to(ROOT).as_posix()}")
    return [f"{what} of {', '.join(name for name, _ in found[:5])} has no place in the new format"
            f"{f', and is in {REPORT.relative_to(ROOT).as_posix()}' if not dry_run else ''}" for what, found in odd.items()]
