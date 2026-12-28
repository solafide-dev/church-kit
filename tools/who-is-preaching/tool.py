"""Say who is preaching in a clip's video: a picture of each shot for the agent, and its answer as points."""

from __future__ import annotations

import json
import re
from pathlib import Path

from kit import clips, following, media, records
from kit.text import clock


def models_here(values) -> bool:
    return following.have_models()


def _video(job) -> tuple[Path, float]:
    sermon = clips.sermon_of(job.record)
    if sermon is None:
        raise SystemExit(f"The clip's sermon, {job.record.get('sermon')}, is not there.")
    return clips.source(sermon, "video", job.log, job.settings["height"])


def looked(job) -> tuple[dict, Path, Path, float]:
    """What is in the clip's stretch of the video: that, its folder, the video, and where it begins there."""
    video, shift = _video(job)
    stretch = job.record["stretch"]
    folder, start = job.work / "looked", max(stretch["start"] + shift, 0.0)
    if start >= media.probe(video)["duration"]:
        raise SystemExit(f"{video.name} ends before this clip begins ({clock(start)}). It is not the recording the transcript was made from.")
    return following.look(video, start, stretch["end"] - stretch["start"], folder, job.log), folder, video, start


SHAPE = """A JSON object: `{"shots": [...], "remarks": "..."}`, with one entry in `shots` for each shot below, in the forms above. Leave out `remarks` when there is nothing to say."""


def prepare(job) -> dict:
    from string import Template

    from kit import tools

    held, folder, _, _ = looked(job)
    seen = following.pictures(held, folder)
    records.write_json(folder / "people.json", seen)
    rows = []
    for shot in seen:
        rows.append(f"### Shot {shot['shot']}: from {shot['start']:.1f} to {shot['end']:.1f} seconds\n\nThe picture `{shot['file']}`. Open it.\n")
        rows += [f"- number {p['who']}: at x {p['x']:.2f}, y {p['y']:.2f}, {p['high'] * 100:.0f}% of the picture's height{', the face is seen' if p['face'] else ', no face is seen'}" for p in shot["people"]]
        if not shot["people"]:
            rows.append("Nobody was found in it: point at the preacher.")
        rows.append("")
    return {"instructions": Template(tools.prompt(job.tool)).safe_substitute(job.settings), "shape": SHAPE, "material": "\n".join(rows)}


def finish(job, text: str) -> dict:
    from kit.runner import Refused

    held, folder, _, _ = looked(job)
    kept = folder / "people.json"
    seen = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else following.pictures(held, folder)
    try:
        said = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip()))
    except json.JSONDecodeError as err:
        raise Refused([f"the answer is not valid JSON ({err})."]) from None
    given = said.get("shots") if isinstance(said, dict) else None
    if not isinstance(given, list) or not all(isinstance(g, dict) for g in given):
        raise Refused(["the answer should be {\"shots\": [...]}, with one entry for each shot."])
    by, reasons, out = {g.get("shot"): g for g in given}, [], []
    for shot in seen:
        answer, name = by.get(shot["shot"]), f"shot {shot['shot']}"
        row = {"start": shot["start"], "end": shot["end"]}
        near = {"closer": answer["closer"]} if answer and "closer" in answer else {}
        if answer is None:
            reasons.append(f"{name}: there is no entry for it.")
        elif answer.get("nobody") is True:
            out.append(row)
        elif "closer" in answer and not (isinstance(answer["closer"], (int, float)) and not isinstance(answer["closer"], bool) and 1 <= answer["closer"] <= 4):
            reasons.append(f"{name}: `closer` is a number from 1 to 4.")
        elif "who" in answer:
            person = next((p for p in shot["people"] if p["who"] == answer["who"]), None)
            if person is None:
                reasons.append(f"{name}: there is no number {answer['who']!r} in its picture.")
            else:
                out.append({**row, "x": min(max(person["x"], 0), 1), "y": min(max(person["y"], 0), 1), **near})
        elif all(isinstance(answer.get(k), (int, float)) and not isinstance(answer.get(k), bool) and 0 <= answer[k] <= 1 for k in ("x", "y")):
            out.append({**row, "x": round(answer["x"], 3), "y": round(answer["y"], 3), **near})
        else:
            reasons.append(f"{name}: say \"who\", or \"x\" and \"y\" from 0 to 1, or \"nobody\": true.")
    if not reasons and not any("x" in row for row in out):
        reasons.append("nobody is preaching in any shot, so there is no clip of the preacher to be made from this video. Make it from the sound.")
    if reasons:
        raise Refused(reasons)
    if remark := str(said.get("remarks") or "").strip():
        job.tell(f"of the picture: {remark}")
    return {"preacher": out}
