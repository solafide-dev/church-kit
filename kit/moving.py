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


def _said(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _aside(path: Path, name: str, folder: Path | None = None) -> Path:
    """Give an old file another name, beside where it is or in a folder, one that nothing has."""
    stem, _, end = name.rpartition(".")
    to, n = (folder or path.parent) / name, 2
    while to.exists():
        to, n = to.with_name(f"{stem}-{n}.{end}"), n + 1
    path.replace(to)
    return to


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
            entry = {k: v for k, v in entry.items() if k not in ("asked", "asked_about", "offered", "waits_for")}
        for key, value in entry.items():
            if key not in there:
                there[key], did = value, True
        if not there:
            del progress.steps(record, names[0])[step]
    return did


def here_only() -> str:
    """What only this machine has that is not moved, in words, or "": another machine moved
    what is saved, and this one kept some of its own."""
    kept = [_said(p) for kind, p in _old_files() if kind != contracts.SERMON and p.name == "record.json" and records._old(p)]
    kept += [_said(p) for p in notes_here()]
    return ", ".join(kept[:3]) + (f" and {len(kept) - 3} more" if len(kept) > 3 else "")


def unreadable() -> list[str]:
    """Every file the move has to read that cannot be read, with what is wrong and where."""
    import tomllib

    from . import CONFIG, FLOWS

    out = []
    for path in [*sorted(DATA.rglob("*.json")), *(sorted(WORK.glob(f"*/{NOTES}")) + [p for _, p in _old_files() if p.name == "record.json"] if WORK.is_dir() else [])]:
        try:
            held = _read(path)
        except (OSError, ValueError) as err:
            out.append(f"{_said(path)}: is not JSON that can be read ({err})")
            continue
        if not isinstance(held, dict) and path.parent != DATA:
            out.append(f"{_said(path)}: should be a table ({{...}}), and is not")
    for path in [ROOT / "church.toml", *sorted(CONFIG.glob("*.toml")), *sorted(FLOWS.glob("*.toml"))]:
        try:
            tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as err:
            out.append(f"{_said(path)}: is not TOML that can be read ({err})")
    return out


def notes_here() -> list[Path]:
    """What this machine kept beside the working files of sermons that are in format 3
    already: another machine moved them, and did not have it."""
    kept = [p for p in WORK.glob(f"*/{NOTES}") if (SERMON_DIR / f"{p.parent.name}.json").exists()] if WORK.is_dir() else []
    return [p for p in sorted(kept) if not format3.is_old(_read(SERMON_DIR / f"{p.parent.name}.json"))]


def move(dry_run: bool, say) -> bool:
    """Move everything that is in format 2. Returns whether there was anything to do."""
    marker = records.data_format()
    found = _old_files()
    texts = {path: path.read_text(encoding="utf-8") for _, path in found}
    old = [(kind, path, record) for kind, path in found if format3.is_old(record := json.loads(texts[path]))]
    runs = sorted(RUNS.glob("*.json")) if RUNS.is_dir() else []
    misplaced = [(kind, p) for kind in contracts.types() if kind != contracts.SERMON for p in records.misplaced(kind) if not any(p == q for _, q, _ in old)]
    noted = notes_here()
    if not old and not runs and not misplaced and not noted and marker == FORMAT:
        return False

    proven = past.read() if old else past.Past()
    at, ready, lost, faults, clash = history.now(), [], {}, [], []
    into: dict[Path, Path] = {}  # where each goes, and the file it comes from
    for kind, path, record in old:
        try:
            new = _convert(kind, record, proven, at, lost)
        except Exception as err:  # nothing is written while one cannot be moved
            faults.append(f"{_said(path)}: {type(err).__name__}: {err}")
            continue
        there = records.path_for(records.ref(new))
        other = into.setdefault(there, path)
        if other == path and there != path and there.exists() and not any(p == there for _, p, _ in old) and path.name != "record.json":
            other = there
        if other != path:
            clash.append(f"{_said(path)} and {_said(other)} both say that their id is {new['id']!r}")
        ready.append((path, new))
    if faults:
        raise SystemExit("Nothing was moved, because these cannot be read as data format 2:\n  " + "\n  ".join(faults[:20])
                         + "\nPut them right, or tell the people who maintain ChurchKit what this says. Then run it again.")
    if clash:
        raise SystemExit("Nothing was moved, because one would be written over another:\n  " + "\n  ".join(clash[:20])
                         + "\nLook at both. If they are two things, give one an id of its own, which is also its file's name. If one is a copy, take it away. Then run it again.")
    if broken := sorted({name for _, r in ready for name in flows.unread(r) if name in flows.every()}):
        raise SystemExit("Nothing was moved, because what these flows ask for cannot be read, and sermons are on them:\n  "
                         + "\n  ".join(f"flows/{name}.toml: {flows.every()[name].problems[0]}" for name in broken)
                         + "\nPut them right (`uv run kit flows` says how), and run it again.")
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
    for path, record in ready:
        there = records.path_for(records.ref(record))
        if there != path and there.exists():  # another machine moved it, and this one still had its own copy
            _already_there(path, there, record, dry_run)
        elif not dry_run:
            _write(path, record, texts[path])
    if runs:
        say(f"move {many(len(runs), 'run', 'runs')} of flows that work for the church as a whole from data/flows/ to data/progress/church/")
        for path in runs if not dry_run else ():
            with records.BOOKS:
                name, work = _run(path)
                there = progress.path_for(f"{records.RUN}/{name}")
                if not there.exists():
                    records._write(there, progress.text(work))
                    path.unlink()
                else:
                    _run_already_there(path, there, name, work)
            notes = WORK / f"{records.RUN_ID}{name}" / NOTES
            if notes.exists():
                _aside(notes, "notes-format-2.json")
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
        _aside(path, "notes-format-2.json")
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


def _already_there(path: Path, there: Path, record: records.Record, dry_run: bool) -> None:
    """A record that is there in the new format already, and this machine's old copy of it. The
    one that is there is kept as it is: work may have gone on with it. The old one is put
    aside, and where they differ a person is told of both."""
    held = _read(there)
    of = lambda r: {k: v for k, v in r.items() if k in contracts.pieces()}
    differ = sorted(k for k in {*of(held), *of(record)} if held.get(k) != record.get(k))
    if dry_run:
        print(f"note: {_said(there)} is there already, in data format 3, and would be kept as it is. {_said(path)} would be put aside.")
        return
    aside = _aside(path, "record-format-2.json")
    if (path.parent / NOTES).exists():
        _aside(path.parent / NOTES, "notes-format-2.json")
    if differ:
        print(f"note: {_said(there)} was moved already, on another machine, and is kept as it is. This machine's own copy is not the same "
              f"({', '.join(differ)}), and is kept in {_said(aside)}. Look at both. What is missing from the first is put in with "
              f"`uv run kit set {records.ref(record)} PIECE VALUE`; if nothing is, there is nothing to do.")


def _run_already_there(path: Path, there: Path, name: str, work: dict) -> None:
    """A run of a flow for the church as a whole that was begun since: the old one is the run
    before it, and is kept as that, or beside it where another is."""
    held = _read(there)
    if (held.get("flows") or {}).get(name) == work["flows"][name] and held.get("run") == work.get("run"):
        path.unlink()  # this one, moved by a run that was stopped
        return
    if not held.get("last"):
        held["last"] = {"run": work.get("run", ""), "steps": work["flows"][name], **({"finished": work["finished"][name]} if work.get("finished") else {})}
        records._write(there, progress.text(held))
        path.unlink()
        return
    (WORK / "_kit").mkdir(parents=True, exist_ok=True)
    to = _aside(path, f"run-{name}-format-2.json", WORK / "_kit")
    print(f"note: {_said(there)} holds a run that was begun since, and is kept. The run that was in {_said(path)} is kept in {_said(to)}.")


def _write(path: Path, record: records.Record, read: str) -> None:
    """One record: the work on it first, so that a record in the new format always has it.
    `read` is what its file said when it was converted."""
    with records.BOOKS:
        if path.read_text(encoding="utf-8") != read:
            raise SystemExit(f"{_said(path)} was changed while the data was being moved, so it was left as it is. Run `uv run kit migrate` again.")
        there, folder = records.path_for(records.ref(record)), records.work_folder(record)
        if record.kept and folder.is_dir():
            records.write_json(folder / flows.LAST, record.kept)
        records._save_work(record)
        records._write(there, records.record_text(record))
        if there != path:
            _aside(path, "record-format-2.json") if path.name == "record.json" else path.unlink()
        if (folder / NOTES).exists():
            _aside(folder / NOTES, "notes-format-2.json")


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
