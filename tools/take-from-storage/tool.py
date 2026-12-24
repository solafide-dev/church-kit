"""Begin a sermon from the newest recording in the church's storage.

The sermon side is here: which recordings are already taken in, where the download
goes, and what the record begins with. Finding and downloading the file is the storage
provider's, by the way in the church chose. Where that way is a program, the kit runs
it. Where it is the website or the agent's own connection, the runner gives the agent
a job (work/_kit/<step>/job.md): it downloads the file and writes
work/from-storage/fetched.json, and this tool, run again, begins the sermon from that.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from kit import ROOT, WORK, media, records, runner, tools
from kit.media import date_in

FOLDER = WORK / "from-storage"
NOTE = FOLDER / "fetched.json"


def hand_back(job) -> str:
    """What the agent hands back when it fetches the recording itself: by the way in the
    church chose, or by falling back when the program way failed. The runner adds it to
    the agent's job."""
    taken = _taken(job)
    listed = "\n".join(f"- {name}" for name in taken) or "- (none yet)"
    where = FOLDER.relative_to(ROOT).as_posix()
    return (
        f"## Already taken in, and not filed away yet\n\n{listed}\n\n"
        f"## What to hand back\n\n"
        f"Download the recording into the folder `{where}/`. Then write `{where}/fetched.json`:\n\n"
        f"    {{\"file\": \"{where}/<its name>\", \"original\": \"<its name in the folder>\"}}\n\n"
        f"If no recording is waiting, write `{{\"none\": true}}` instead. Then run the same "
        f"`uv run kit start ...` command again, and the kit begins the sermon from it.\n"
    )


def _taken(job) -> list[str]:
    """The names to leave out in the arrivals folder: recordings taken in and not yet
    filed away. One that was filed is no longer in that folder, so a new recording that
    arrives under the same name (every week's "Sunday service.mp3") is a new sermon."""
    return sorted({str(held.get("original") or "") for r in job.records for held in records.recordings(r) if not held.get("filed")} - {""})


def start(job) -> list[dict]:
    FOLDER.mkdir(parents=True, exist_ok=True)
    taken = _taken(job)
    noted = NOTE.exists()  # the agent fetched it, by the way in the church chose or by falling back
    spent = lambda: NOTE.replace(FOLDER / "fetched-taken.json") if noted else None
    if noted:
        handed = json.loads(NOTE.read_text(encoding="utf-8"))
    elif tools.does(job.tool, job.settings) == "program":
        handed = job.through(skip=taken, into=str(FOLDER))  # a failure becomes the agent's job, written by the runner
    else:
        raise runner.AgentsJob(hand_back(job))
    if not handed or handed.get("none"):
        spent()
        job.log("no recording is waiting that has not been taken in")
        return []
    file = Path(str(handed.get("file") or ""))
    if not file.is_absolute():
        file = ROOT / file
    if not file.is_file():
        spent()
        raise SystemExit(f"The recording was to be at {file}, and there is nothing there. Fetch it again.")
    original = str(handed.get("original") or file.name)
    info = media.probe(file)
    fingerprint = media.fingerprint(file)
    match = {"original": original, "fingerprint": fingerprint, "duration": info["duration"]}
    for record in job.records:
        if any(runner.same_recording(held, match) for held in records.recordings(record)):
            spent()
            raise SystemExit(f"{original} is the recording of {record['id']}, taken in already. Nothing was begun twice.")
    day = date_in(original)
    guessed = not day  # nothing says it: the kit asks which sermon it is, when one is waiting for its recording
    if guessed and job.settings["date_when_missing"] != "ask":
        today = datetime.now(ZoneInfo(job.church["church"]["timezone"])).date()
        if job.settings["date_when_missing"] == "last-sunday":
            today -= timedelta(days=(today.weekday() + 1) % 7)
        day = today.isoformat()
    match["guessed"] = guessed
    pieces = {"recording": {"file": str(file), "original": original, "kind": info["kind"], "duration": info["duration"],
                            "fingerprint": fingerprint}, "date": day, "speaker": job.settings["speaker"].strip()}
    # The note is spent once the sermon has it: when the kit has to ask which sermon it is,
    # the same recording is still here for the next try.
    return [{"pieces": pieces, "match": match, "taken": spent}]
