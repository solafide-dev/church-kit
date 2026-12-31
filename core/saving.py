"""Saving what a worker made: the field, the log, the run, and at the very end the worker's own status.

If the computer stops in between, the next command finds a result that isn't marked as saved, and does the rest.
For each thing, it looks first whether it's there already.
"""

from __future__ import annotations

import copy
import uuid
from datetime import timedelta
from pathlib import Path

from . import clock, faults, fields, files, log, runs, tools, workers
from .church import OWN_FILES, Church
from .shapes import Broken

PLACES = ("media", "copies")  # lists whose lines say where something is, and which id it has there


def take_in(church: Church, status: dict) -> None:
    """Takes in what a worker left, whichever way it ended."""
    code = status["worker"]
    run, held = runs.every(church).get(status.get("run", "")), None
    if run:
        held = next((h for h in runs.working(run) if code in h[2].get("codes", [])), None)
    if held:  # otherwise the run has it already, and only the last line was missing
        name, ref, entry = held
        try:
            new = _outcome(church, run, name, ref, entry, status)
        except (Broken, OSError) as err:
            church.known.setdefault("trouble", {})[code] = f"It's done, and it can't be saved: {err}"
            return  # nothing is lost: it's saved as soon as that is put right
        except Exception as err:  # noqa: BLE001 - one result that ChurchKit can't handle must not stop every other flow
            fault = faults.keep(church.root, err, "take in a result")
            new = failed(church, run, name, ref, entry, status, f"ChurchKit itself broke here ({fault['kind']} in {fault['where']}). It's kept as {fault['id']}")
        _set(run, name, ref, new)
        runs.keep(church, run)
        if status["state"] in ("done", "not-yet", "asks"):
            tools.note(church, status["tool"].partition(".")[0], True)
    workers.write_status(church, {**status, "saved": clock.stamp()})


def _set(run: dict, name: str, ref: str | None, entry: dict) -> None:
    held = run["steps"][name]
    if "each" not in held:
        run["steps"][name] = entry
        return
    held["each"][ref] = entry
    held["state"], held["since"] = runs.whole_state([e["state"] for e in held["each"].values()])[0], clock.stamp()


def _outcome(church: Church, run: dict, name: str, ref: str | None, entry: dict, status: dict) -> dict:
    """What the run says about the step from now on."""
    state, why = status["state"], status.get("why", "")[:500]
    held = {k: v for k, v in entry.items() if k in ("made", "made_from")}
    wait = {"state": "waiting", "since": clock.stamp(), "tries": status["try"], **held}
    if state == "done":
        return _save(church, run, name, ref, entry, status)
    if state == "stopped":
        if status["try"] >= 3:
            return failed(church, run, name, ref, entry, status, "It was cut off three times before it was done")
        again = clock.now() + (timedelta(0) if status["try"] == 1 else runs.HOUR)
        return {**wait, "looks_again": clock.stamp(again), "why": why}
    if state == "not-yet":
        return {**wait, "tries": 0, "why": why or "There's nothing there yet"}
    if state == "asks":
        asks = church.read(f"work/workers/{status['worker']}/result.json")["asks"]
        return {**wait, "codes": [status["worker"]], "why": asks["words"][:500]}
    if status.get("problem") == "provider":
        tools.note(church, status["tool"].partition(".")[0], False, status.get("why", ""))
        return {**wait, "tries": 0, "looks_again": clock.stamp(clock.now() + runs.HOUR), "why": why}
    if status.get("problem") == "computer":
        return {**wait, "tries": 0, "looks_again": clock.stamp(clock.now() + runs.HOUR), "why": why}
    return failed(church, run, name, ref, entry, status, why)


def failed(church: Church, run: dict, name: str, ref: str | None, entry: dict, status: dict, why: str) -> dict:
    if not log.is_there(church, what="step-failed", code=status["worker"]):
        log.add(church, ref or f"flow/{run['flow']}", "step-failed", "churchkit", tool=status["tool"], code=status["worker"], run=run["id"],
                words=f"{name}: {why}")
    return {"state": "failed", "since": clock.stamp(), "tries": status["try"], "why": why[:500], "made": entry.get("made", {}), "made_from": entry.get("made_from", {})}


# A result ------------------------------------------------------------------------------------
class _Result:
    """What one worker brought, while it's being saved."""

    def __init__(self, church: Church, run: dict, name: str, entry: dict, status: dict):
        self.church, self.run, self.name, self.status = church, run, name, status
        self.tool, self.at, self.code = status["tool"], status["ended"], status["worker"]
        self.folder = church.path(f"work/workers/{self.code}/files")
        self.held = church.read(f"work/workers/{self.code}/result.json")
        self.was: dict = entry.get("made", {})
        contract = tools.Tool(church, self.tool)
        kind = (status.get("record") or f"{contract.contract.get('begins')}/").partition("/")[0]
        settings = church.read(f"work/workers/{self.code}/step.json")["settings"]
        self.always, self.changes, self.adds = (contract.names(p, kind, settings) for p in ("gives", "changes", "adds"))
        self.may = contract.names("may_give", kind, settings)
        self.remade_with = contract.made_from(kind, settings)
        self.made_from = {n: v for n, v in entry.get("made_from", {}).items() if n in self.remade_with}
        self.notes: list[dict] = [{"step": name, **n} for n in self.held.get("notes", [])]
        self.made: dict[str, int] = {}

    def source(self, version: int, **more) -> dict:
        return fields.came_from("tool", version, self.at, tool=self.tool, made_from=self.made_from, **more)

    def is_mine(self, name: str, source: dict) -> bool:
        """Whether this very result was written before the computer stopped."""
        return source.get("version") == self.was.get(name, 0) + 1 and source.get("at") == self.at and (source.get("tool") == self.tool or name in self.changes)


def _save(church: Church, run: dict, name: str, ref: str | None, entry: dict, status: dict) -> dict:
    result = _Result(church, run, name, entry, status)
    gives = {**{f: None for f in result.may if ref}, **result.held.get("gives", {})}
    kind = ref.partition("/")[0] if ref else ""
    moved = [f for f in result.changes if f in gives and (s := _source(church, ref, f)).get("version", 0) != result.was.get(f, 0) and not result.is_mine(f, s)]
    if moved:  # someone changed it meanwhile, so what was made of the old one doesn't fit anymore
        return {"state": "waiting", "since": clock.stamp(), "tries": 0, "looks_again": clock.stamp(), "made": {}, "made_from": {}, "why": f"{moved[0]} changed meanwhile"}
    if ref:
        for home in dict.fromkeys(["church/church" if f.startswith("church.") else ref for f in gives]):
            _save_on(church, home, {f: v for f, v in gives.items() if f.startswith(home.partition("/")[0] + ".")}, result)
    if "begins" in result.held and (result.held["begins"] or not ref):
        _begin(church, ref, result, tools.Tool(church, result.tool).contract["begins"], church.flow(run["flow"]).get("ahead"))
    for note in result.notes:
        if note not in run.setdefault("notes", []):
            run["notes"].append(note)
    if not run.get("notes"):
        run.pop("notes", None)
    made_from = result.made_from | {n: result.made[n] for n in result.remade_with if n in result.changes and n in result.made and n.startswith(f"{kind}.")}
    return {"state": "done", "since": clock.stamp(), "tries": status["try"], **({"made": result.made} if result.made else {}),
            **({"made_from": made_from} if made_from else {})}


def _source(church: Church, ref: str | None, name: str) -> dict:
    home = "church/church" if name.startswith("church.") else ref
    return church.record(home).get("sources", {}).get(name.partition(".")[2], {}) if home else {}


def _save_on(church: Church, ref: str, gives: dict, result: _Result) -> None:
    """Saves the fields of one record. They're written all at once, and then each gets its line in the log."""
    record, lines = copy.deepcopy(church.record(ref)), {}
    sources, changed = record.setdefault("sources", {}), False
    for name, new in gives.items():
        key = name.partition(".")[2]
        now, source = fields.value(church, ref, name), sources.get(key, {})
        if result.is_mine(name, source):
            lines[key] = ("made" if now is not None else "taken-off" if name in result.was else "", source["version"])
            result.made[name] = source["version"]
            continue
        if name in result.adds:
            if new:
                changed |= _add_lines(record, key, new, result, lines)
            continue
        version, theirs = source.get("version", 0) + 1, source.get("by") in ("person", "hand")
        ours = source.get("tool") == result.tool and not theirs
        if new is None:  # it looked, and it wasn't there
            if now is not None and not ours or name not in result.held.get("not_found", []) and not ours:
                continue
            if now is None and source.get("found") is False:
                version -= 1
            if now is not None:
                fields.keep_old(church, ref, key)
                lines[key] = ("taken-off", version)
            fields.put(record, key.split("."), None)
            sources[key] = result.source(version, found=False, print=files.mark(None))
            changed = True
            continue
        if now is not None and name not in result.changes and (theirs or name in result.may and not ours):
            if _plain(now) != _plain(new):
                words = f"{result.tool} found something else for {name}: {_short(new)}. What was there stays: {_short(now)}."
                result.notes.append({"words": words[:2000], "field": name, "step": result.name})
            continue
        same = now is not None and _is_same(church, ref, name, now, new, source, result.folder)
        if not same:
            fields.keep_old(church, ref, key)
            if isinstance(new, dict) and new.get("file") and "x-kept" in church.field(name):
                new = fields.place_file(church, ref, key, new, result.folder / new["file"], version)
            fields.put(record, key.split("."), new)
            lines[key] = ("made", version)
        version = source["version"] if same and source else version
        if name in result.changes and source:  # it's still theirs, or the tool's that made it. Only what it says is new
            sources[key] = {**source, "version": version, "at": result.at}
        else:
            sources[key] = result.source(version)
        result.made[name], changed = version, True
        sources[key]["print"] = _print_of(church, ref, record, key)
    if changed:
        church.keep(ref, record)
    for key, (what, version) in lines.items():
        if what and not log.is_there(church, about=ref, field=key, version=version, code=result.code):
            log.add(church, ref, what, "churchkit", field=key, version=version, tool=result.tool, code=result.code, run=result.run["id"])
    _sweep(church, ref, record)


def _print_of(church: Church, ref: str, record: dict, key: str) -> str:
    """The mark of a field as it's about to be written."""
    before, church._records[ref] = church._records.get(ref), record
    try:
        return fields.print_of(church, ref, key)
    finally:
        church._records.pop(ref) if before is None else church._records.update({ref: before})


def _plain(held):
    return {k: v for k, v in held.items() if k != "file"} if isinstance(held, dict) else held


def _short(held) -> str:
    text = held if isinstance(held, str) else files.show(held)
    return text if len(text) < 200 else text[:200] + "..."


def _is_same(church: Church, ref: str, name: str, now, new, source: dict, folder: Path) -> bool:
    """Whether what came out is exactly what's there. Then it's no new version, and nothing that was made from it is done over."""
    if not isinstance(new, dict) or not new.get("file") or "x-kept" not in church.field(name):
        return now == new
    if name in OWN_FILES:
        before = OWN_FILES[name][1]
        placed = {**new, "file": f"{before}{ref.partition('/')[2]}{Path(new['file']).suffix}"}
        return source.get("print") == files.mark([placed, files.mark_file(folder / new["file"])])
    there = fields.file_of(church, ref, name)
    return _plain(now) == _plain(new) and there is not None and files.same(there, folder / new["file"])


def _add_lines(record: dict, key: str, new: list, result: _Result, lines: dict) -> bool:
    """Adds lines to a list that several tools add to. One with the same id there, or the same address, is the same line."""
    rows, changed = record.setdefault(key, []), False
    for line in new:
        same = next((r for r in rows if any(line.get(k) and r.get(k) == line[k] and (k != "id_there" or r.get("at") == line.get("at"))
                                            for k in ("id", "id_there", "link", "file_link"))), None)
        if same is not None and {**same, **line} == same:
            continue
        if same is not None:
            same.update(line)
            line = same
        else:
            if key in PLACES and "id" in result.church.shape_of(result.status["record"].partition("/")[0], [key, "0"]).get("properties", {}) and "id" not in line:
                line["id"] = next(n for n in (line["at"] if i == 1 else f"{line['at']}-{i}" for i in range(1, 1000)) if n not in [r.get("id") for r in rows])
            rows.append(line)
        source_key = f"{key}.{line['id']}" if key == "media" else key
        version = record["sources"].get(source_key, {}).get("version", 0) + 1
        record["sources"][source_key] = result.source(version, print=files.mark(line if key == "media" else rows))
        lines[source_key], changed = ("made", version), True
    if not rows:
        del record[key]
    return changed


def _begin(church: Church, ref: str | None, result: _Result, kind: str, ahead: bool | None) -> None:
    """Begins the records that a tool found. Their ids come from the worker, so the same result never begins one twice."""
    made = church.read(f"work/workers/{result.code}/step.json")["made"]
    provider, properties = result.tool.partition(".")[0], church.shape(kind)["properties"]
    for n, one in enumerate(result.held["begins"]):
        new = f"{kind}/{uuid.uuid5(uuid.NAMESPACE_OID, f'{result.code} {made} {n}')}"
        if not church.path(church.record_file(new)).exists():
            if one.get("id_there") and is_here(church, kind, provider, one["id_there"]):
                continue
            given = dict(one["fields"])
            if ref and church.link(kind, ref.partition("/")[0]):
                given.setdefault(ref.partition("/")[0], ref.partition("/")[2])
            if ahead is not None and "ahead" in properties:
                given.setdefault("ahead", ahead)
            if one.get("id_there") and "recording" in given:
                given["recording"] = {**given["recording"], "got_from": {"at": provider, "id_there": one["id_there"]}}
            record = {"id": new.partition("/")[2], "type": kind, "sources": {}}
            for key, held in given.items():
                if isinstance(held, dict) and held.get("file") and "x-kept" in properties[key]:
                    held = fields.place_file(church, new, key, held, result.folder / held["file"], 1)
                record[key] = held
            for key in given:
                record["sources"][key] = result.source(1, print=_print_of(church, new, record, key))
            church.keep(new, record)
        for key, source in church.record(new)["sources"].items():
            if source["at"] == result.at and not log.is_there(church, about=new, field=key, code=result.code):
                log.add(church, new, "made", "churchkit", field=key, version=1, tool=result.tool, code=result.code, run=result.run["id"])
        if ref is None:
            result.run["record"] = new  # each run takes one. The next one is for the next run
            return


def is_here(church: Church, kind: str, provider: str, id_there: str) -> bool:
    """Whether something with this id at this provider is in a record already."""
    def names_it(held) -> bool:
        if isinstance(held, dict):
            return held.get("at") == provider and held.get("id_there") == id_there or any(names_it(v) for v in held.values())
        return isinstance(held, list) and any(names_it(v) for v in held)
    return any(names_it({k: v for k, v in record.items() if k != "sources"}) for _, record in church.records(kind))


def _sweep(church: Church, ref: str, record: dict) -> None:
    """Takes away the big files of older versions, if no worker is reading them."""
    folder = church.path(f"work/{ref}")
    if not folder.is_dir():
        return
    in_use = {v["file"] for v in record.values() if isinstance(v, dict) and isinstance(v.get("file"), str)}
    for held in workers.all_of(church):
        if held["state"] == "working" and not held.get("saved"):
            step = church.read(f"work/workers/{held['worker']}/step.json")
            in_use |= {Path(d["file"]).name for d in [*step["data"].values(), step.get("before", {})] if "file" in d}
    for p in folder.iterdir():
        parts = p.name.split(".")
        key = parts[0].replace("-", ".")
        if p.is_file() and p.name not in in_use and church.shape(ref.partition("/")[0])["properties"].get(key, {}).get("x-kept") == "this computer":
            p.unlink(missing_ok=True)
