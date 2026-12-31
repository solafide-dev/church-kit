"""The folder of a worker, seen from outside: how one is started, whether it's still there, and how one that's stuck is ended."""

from __future__ import annotations

import os
import signal
import subprocess
from datetime import timedelta
from pathlib import Path

from . import START, Refused, clock, fields, files, locks
from .church import Church, processors
from .flows import Step
from .shapes import Broken
from .tools import Tool

STARTS_WITHIN = 30  # seconds until a new worker has to hold its lock


def lock_of(church: Church, code: str) -> Path:
    return church.path(f"work/locks/worker-{code}")


def nudge_of(church: Church, code: str) -> Path:
    """Somebody came back to the flow: the worker looks right away, and doesn't wait for its time."""
    return church.path(f"work/locks/worker-{code}-now")


def status(church: Church, code: str) -> dict:
    return church.read(f"work/workers/{code}/status.json")


def write_status(church: Church, held: dict) -> None:
    church.write(f"work/workers/{held['worker']}/status.json", "worker-status", {**held, "updated": clock.stamp()})


def all_of(church: Church) -> list[dict]:
    """The status of every worker that has a folder here."""
    out = []
    for p in sorted(church.path("work/workers").glob("*/status.json")):
        try:
            out.append(church.read(church.shown(p)))
        except (Broken, FileNotFoundError):
            continue
    return out


def is_live(church: Church, code: str) -> bool:
    return locks.held(lock_of(church, code))


def at_once(church: Church) -> int:
    return church.settings.get("at_once") or (2 if processors() >= 4 else 1)


# Starting ---------------------------------------------------------------------------------
def write_down(church: Church, run: dict, step: Step, ref: str | None, code: str, tries: int) -> None:
    """What the worker has to do. It's there before the run says that somebody has the step."""
    now, data = clock.stamp(), {}
    for name in step.works_from:
        if fields.lacks(church, ref, name) is None or name.startswith("church."):
            held, there = fields.value(church, ref, name), fields.file_of(church, ref, name) if ref else None
            version = fields.mark(church, ref, name)
            one = {"file": church.shown(there)} if there else {"value": held}
            if there or held is not None:
                data[name] = ({"version": version} if isinstance(version, int) else {}) | one
    about = {"worker": code, "run": run["id"], "step": step.name, "tool": step.tool.name} | ({"record": ref} if ref else {})
    todo = {**about, "settings": step.settings, "data": data}
    for name in step.gives if ref else ():
        if (there := fields.file_of(church, ref, name)) and there.exists():
            source = church.record(ref).get("sources", {}).get(name.partition(".")[2], {})
            todo["before"] = {"version": source.get("version", 1), "file": church.shown(there)}
            todo["before"] |= {"source_files": source["source_files"]} if source.get("source_files") else {}
            break
    church.path(f"work/workers/{code}/files").mkdir(parents=True, exist_ok=True)
    church.write(f"work/workers/{code}/step.json", "worker-step", {**todo, "made": now})
    write_status(church, {**about, "try": tries, "state": "working", "started": now})


def launch(church: Church, code: str) -> None:
    """Starts the program, and waits until it holds its lock. From then on, everybody can see that it's there."""
    apart = {"start_new_session": True} if os.name != "nt" else {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
    program = subprocess.Popen([*START, "--worker", str(church.root), code], cwd=church.root, stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **apart)
    until = clock.real() + STARTS_WITHIN
    while clock.real() < until and program.poll() is None and not is_live(church, code):
        clock.sleep(0.005)


# Ending one that's stuck --------------------------------------------------------------------
def quiet_for(church: Church, tool: str) -> timedelta:
    try:
        return clock.length(Tool(church, tool).offer.get("quiet_for", "PT10M"))
    except (Refused, Broken):
        return timedelta(minutes=10)


def is_stuck(church: Church, held: dict) -> bool:
    """Whether a worker that's there has gone without progress for too long. It counts its own seconds, and none while the computer sleeps."""
    path = lock_of(church, held["worker"])
    said, most = locks.words(path).split(), quiet_for(church, held["tool"]).total_seconds()
    if len(said) == 3 and held["state"] == "working" and float(said[1]) >= most:
        return True
    if clock.real() - path.stat().st_mtime < max(most, 5):
        return False
    until = clock.real() + 3  # it hasn't counted for as long. Either the computer just woke up, or nothing in it moves anymore
    while clock.real() < until:
        clock.sleep(0.1)
        if locks.words(path).split() != said:
            return False
    return is_live(church, held["worker"])


def end(church: Church, code: str) -> None:
    """Ends a worker, and every program that it started."""
    said = locks.words(lock_of(church, code)).split()
    if said and said[0].isdigit():
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", said[0]], capture_output=True, check=False)
            else:
                os.killpg(int(said[0]), signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    until = clock.real() + 5
    while is_live(church, code) and clock.real() < until:
        clock.sleep(0.02)


def write_stopped(church: Church, held: dict) -> dict | None:
    """Writes down that a worker is gone. It holds that worker's lock meanwhile, so one that's only slow to begin sees it and ends."""
    if (lock := locks.take(lock_of(church, held["worker"]))) is None:
        return None
    try:
        now = status(church, held["worker"])
        if now["state"] in ("working", "waiting"):
            now = {k: v for k, v in now.items() if k != "looks_again"} | {"state": "stopped", "ended": clock.stamp(), "why": "It was cut off before it was done"}
            write_status(church, now)
        return now
    finally:
        lock.let_go()


def clean_up(church: Church) -> None:
    """Takes away the folders of workers whose result was saved 30 days ago, and of old ones that never began."""
    before = clock.now() - timedelta(days=30)
    for held in all_of(church):
        if held.get("saved") and clock.read(held["saved"]) < before and held["state"] != "failed":
            files.remove(church.path(f"work/workers/{held['worker']}"))
            for p in (lock_of(church, held["worker"]), nudge_of(church, held["worker"])):
                p.unlink(missing_ok=True)
