"""Doing the steps of a flow, and keeping the books.

The kit never calls an agent. Whoever is awake calls the kit: an agent, a person at a
terminal, or a script. For a step that is a program, the kit runs it. For a step that is
the agent's, the kit writes the job down (what to do, the material, the shape of the
answer), the agent does it and writes its answer, and the kit checks the answer against
the task's contract before any of it reaches the sermon's record.
"""

from __future__ import annotations

import copy
import json
import os
import re
import shlex
import traceback
from contextlib import contextmanager
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from string import Template
from zoneinfo import ZoneInfo

from . import DIST, WORK
from . import agreed, asking, contracts, copies, days, edges, flows, format2, history, locks, machine, media, private, progress, question, records, remade, shown, sound, tools, who_may
from . import start as starting
from .settings import settings as church_settings
from .text import marked, slugify


_BOOKS = records.BOOKS  # held while a record is read afresh, written to and saved
ELSEWHERE = "being done just now by another run of the kit"


class WayFailed(Exception):
    """The provider's way in failed while doing the work. The tool's own checks did not. `may_come`: what
    it was putting up was sent off, and may appear yet."""

    def __init__(self, why, may_come: bool = False):
        super().__init__(why)
        self.may_come = may_come


class AgentsJob(Exception):
    """A tool that begins sermons, whose way in is instructions, has work for the agent:
    the exception carries what the agent is to hand back. The runner writes the job."""


class NotYet(Exception):
    """Raised by a tool that is a program when what it works from is not there yet, with
    the reason: the recording has not arrived, nobody has answered. It is no failure. The
    step waits, says why, and is tried again on the next run."""


class Refused(Exception):
    """An answer did not fit its contract. `reasons` says why, one line each."""

    def __init__(self, reasons: list[str]):
        super().__init__("; ".join(reasons))
        self.reasons = reasons


@dataclass
class Job:
    """Everything a tool is given for one piece of work."""

    tool: tools.Tool
    settings: dict
    church: dict
    record: dict | None = None  # the sermon; None for a tool that begins sermons or works on all of them
    needs: dict = field(default_factory=dict)  # each piece the task needs or may use, where the sermon has it
    gives: tuple[str, ...] = ()  # the pieces this run is asked for
    args: dict = field(default_factory=dict)  # what the caller passed, for a tool that begins sermons
    records: list = field(default_factory=list)  # every sermon, for a tool that begins sermons
    batch: list = field(default_factory=list)  # the sermons this run is for, when the task works on many at once
    step: str = ""
    provider: object = None  # for a tool that works through a provider: the provider, and the way in chosen
    way: object = None
    at: str = ""  # when this run began: the time written beside everything it saves
    in_flow: bool = True
    afresh: bool = False  # whether the record is read again before the answer is written to it, outside a flow too
    showed: dict = field(default_factory=dict)  # a digest of each piece that shows in what is made, as it was when the work began
    told: list = field(default_factory=list)  # what `tell` was given
    flow: object = None  # the flow this step is one of; None outside a flow
    what: str = "changed"  # what the record's history calls it: "repaired" for a repair
    note: str = ""  # why it is done, where that was said: kept in the record's history
    by_program: bool = False  # whether the answer is a program's, which cannot correct it and hand it in again
    by_name: bool = False  # whether this step was asked for by itself, to be done again
    work_in: Path | None = None  # a working folder of the caller's, in place of the sermon's own

    def mark_done(self) -> None:
        """Write this step into each sermon's record as done, before the tool has finished.
        For a tool whose work is to send the records somewhere: what it sends should
        already say the step is done. Call `unmark` if the tool then fails."""
        if not (self.in_flow and self.step):
            return
        self._before = []
        with _BOOKS:
            for record in self.batch:
                _freshen(record)
                self._before.append((record, copy.deepcopy(record)))
                _done(self, record, "tool")
                flows.close(self.flow, record)
                records.save(record)

    def unmark(self) -> None:
        """Take that back: the step is still to be done, and the flow not finished by it."""
        with _BOOKS:
            for record, was in getattr(self, "_before", []):
                name, after = self.flow.name, copy.deepcopy(record)
                _freshen(record)
                if name not in progress.flows(record):  # it was finished by this step: the work is as it was before
                    record.work = copy.deepcopy(was.work)
                    if (line := history.finished(record, name)) and line == history.finished(after, name):
                        record["history"].remove(line)
                        if not record["history"]:
                            del record["history"]
                    if (record.get("transcript") or {}).get("timed_on") != (was.get("transcript") or {}).get("timed_on"):
                        record["transcript"] = was["transcript"]
                else:
                    entry = progress.steps(was, name).get(self.step)
                    if entry is None:
                        progress.steps(record, name).pop(self.step, None)
                    else:
                        progress.steps(record, name)[self.step] = copy.deepcopy(entry)
                records.save(record)
        self._before = []

    @property
    def work(self) -> Path:
        """The sermon's working folder, where recordings and other large files stay."""
        folder = self.work_in or (records.work_folder(self.record) if self.record else WORK / "_kit")
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    @property
    def folder(self) -> Path:
        """This step's own folder inside the working folder."""
        name = self.step or self.tool.name
        if self.flow is not None and self.record is not None and any(
                f != self.flow.name and name in getattr(flows.every().get(f), "steps", {}) for f in progress.flows(self.record)):
            name = f"{self.flow.name}--{name}"  # another flow it is on has a step called the same: each has its own job and answer
        folder = self.work / name
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    @property
    def out(self) -> Path:
        """Where what is made from everything the church has is put, such as the website."""
        return DIST

    @property
    def resources(self) -> Path:
        return tools.resources(self.tool)

    def log(self, message: str) -> None:
        machine.say(message)

    def tell(self, message: str) -> None:
        """Say something a person should know before they approve what is being made. It is
        printed now, and again with the next pause. Until then it is kept with the work on the record, in
        data/progress/, which is saved to the church's repository: so a file is named from the church's folder on, and
        an address, a phone number or a key is left out of what is kept."""
        self.log(message)
        self.told.append(to_keep(message))

    def use(self, name: str):
        """For a tool that chooses its provider sermon by sermon: go through this one, by
        the way the church chose for the tool's service. Stops when it is not set up."""
        from . import providers

        service = self.tool.through.split(".", 1)[0]
        self.provider = providers.get(name)
        self.way = providers.chosen(self.provider, service)
        lacking = providers.lacking(self.provider, self.way, service, self.tool.through)
        if lacking:
            raise SystemExit(f"{self.provider.title} is not set up: " + " ".join(lacking))
        return self.provider

    @property
    def only_ask(self) -> str:
        """Why the way in may only ask after a post that was sent off, and put nothing out; "" when it may."""
        step = self.flow.steps.get(self.step) if self.flow is not None and self.record is not None else None
        return days.only_ask(self.flow, step, self.record, self.by_name) if step else ""

    def through(self, **what):
        """Have the provider do this tool's action by the way in the church chose, which
        is a program. Returns what the provider hands back."""
        from . import providers

        service, action = self.tool.through.split(".", 1)
        only_ask = self.only_ask
        try:
            return providers.call(self.provider, self.way, service, action, log=self.log, **what, **({"only_ask": only_ask} if only_ask else {}))
        except private.NotSaved:  # the way in works, and what it was given is not to go
            raise
        except providers.NotNow as later:
            raise NotYet(str(later)) from None
        except (SystemExit, Exception) as failure:  # what may only be asked after is not put up by another way either
            raise WayFailed(str(failure) or type(failure).__name__, bool(only_ask) or isinstance(failure, providers.MayYetCome)) from None

    def also(self, action: str, **what):
        """Have the provider do another action of the same service by the same way, when
        that way has a program for it (a post looks first with `find`). Returns what the
        provider hands back, or None when the way has no program for the action."""
        from . import providers

        service = self.tool.through.split(".", 1)[0]
        code = providers.module(self.provider) if self.provider.offers(service, action) else None
        if code is None or not hasattr(code, providers._fn(self.way.name, service, action)):
            return None
        try:
            return providers.call(self.provider, self.way, service, action, log=self.log, **what)
        except (SystemExit, Exception) as failure:
            raise WayFailed(str(failure) or type(failure).__name__, bool(self.only_ask)) from None


def _done(job: Job, record: dict, by: str) -> None:
    """Note in the work that a job's step is done, in place of what was noted of it before."""
    progress.of(record).setdefault("flows", {}).setdefault(job.flow.name, {})[job.step] = {
        "done": job.at or records.now(), "tool": job.tool.name, "by": by, **_showed(job), **({"told": job.told} if job.told else {}),
        **({"places": days.places(job.flow, record)} if job.step in job.flow.steps and flows.is_posting(job.flow.steps[job.step]) else {})}


def _asked_for(step: flows.Step, record: dict | None, flow: flows.Flow | None) -> tuple[str, ...]:
    """The pieces a step is to hand back: all it gives, or, where it was opened again for some
    of them only (kit.remade), those. When the recording is another one since, all again."""
    entry = flows.ledger(flow, record).get(step.id) or {} if record is not None else {}
    only = None if any(p.partition(".")[0] == "recording" for p in flows.changed(step, record, entry)) else entry.get("only")
    return tuple(p for p in flows.gives(step) if not only or p in only)


def make_job(step: flows.Step, record: dict | None, args: dict | None = None, flow: flows.Flow | None = None) -> Job:
    tool = tools.get(step.tool)
    task = tool.contract
    settings = tools.settings_for(tool, step.settings)
    needs = {}
    if record is not None and task is not None:
        for piece in dict.fromkeys((*flows.needs(step), *task.uses)):
            value = records.get(record, piece, settings)
            if value is not None:
                needs[piece] = value
        for piece in task.old_names:  # a church's own tool, written before 0.8, is handed what it was handed then
            if (value := format2.piece(record, piece)) is not None:
                needs[piece] = value
    job = Job(tool=tool, settings=settings, church=church_settings(), record=record,
              needs=needs, gives=_asked_for(step, record, flow), args=args or {}, step=step.id, at=records.now(),
              batch=[record] if record is not None else [], flow=flow)
    if record is not None and task is not None and task.single:
        job.showed = flows.shown(None, step, record)
    if tool.kind == "provider":
        from . import providers

        job.provider = tools.provider_of(tool, settings)
        job.way = providers.chosen(job.provider, tool.through.split(".", 1)[0]) if job.provider else None
    return job


def to_keep(message: str) -> str:
    """Something a tool says, as it may stand in the repository."""
    from .check import PRIVATE

    for folder in dict.fromkeys((str(WORK.parent), str(WORK.parent.resolve()))):
        message = message.replace(folder + os.sep, "")
    for _, pattern in PRIVATE:
        message = pattern.sub("[left out]", message)
    return message


# Taking an answer --------------------------------------------------------------------


def check_output(task: contracts.Task, asked: tuple[str, ...], output) -> list[str]:
    """What is wrong with a task's output. Every piece must be one the task gives or
    changes, in that piece's shape, or null for "not found"."""
    if not isinstance(output, dict):
        return ["the answer should be a JSON object with one key for each piece."]
    allowed = {*task.can_give, *task.changes}
    reasons = []
    for piece, value in output.items():
        if piece in task.follows:
            reasons += contracts.validate(piece, value) if value is not None else []
        elif piece not in allowed:
            reasons.append(f"{piece!r} is not something {task.title!r} gives. It gives: {', '.join(sorted(allowed))}.")
        elif value is not None:
            reasons += contracts.validate(piece, value)
    return reasons


class NotDone(Exception):
    """The answer fitted, and what it held is saved, but a piece the task always gives did
    not come back. The step stays to be done."""

    def __init__(self, notes: list[str]):
        super().__init__("; ".join(notes))
        self.notes = notes


def accept(job: Job, output: dict, by: str, model: str = "", in_flow: bool = True) -> list[str]:
    """Check a task's output against its contract and write it to the sermon's record.
    Returns a line for each piece saying what happened. Raises Refused if it does not fit;
    nothing is written then. Raises NotDone when a piece the task always gives is still
    missing afterwards: "not found" is an answer for a piece a task may give, never for
    one it is there to give."""
    task, record = job.tool.contract, job.record
    if isinstance(output, dict):
        output = _as_now(job, output)
    reasons = check_output(task, job.gives, output)
    if reasons:
        raise Refused(reasons)
    with _BOOKS:
        if in_flow or job.afresh:  # another step, or a person, may have written to them since this one began
            for each in {id(r): r for r in (record, *job.batch) if r is not None}.values():
                _freshen(each)
        return _write_down(job, output, by, model, in_flow)


def _as_now(job: Job, output: dict) -> dict:
    """An answer in the pieces there are now. One in the shape from before 0.8 is taken from a
    tool of the church's own, and from an agent that wrote it before the kit was updated. For
    a post, the kit adds what it knows itself: the copy of the recording that it is."""
    output = format2.answer(output, job.record, job.settings)
    recording = output.get("recording")
    if isinstance(recording, dict) and "cut" not in recording and output.get("sermon_bounds", "") is None and job.record is not None:
        # A tool of the church's own that cuts, and does not say where: it cut to where the sermon was said to be.
        cut = records.get(job.record, "sermon_bounds")
        if cut and "of" not in cut:
            output["recording"] = {**recording, "cut": cut, "copy_of": ""}
    if "media" not in job.tool.contract.follows or not isinstance(output.get("posts"), list) or contracts.validate("posts", output["posts"]):
        return output
    recording, video = progress.file(job.record, copies.WORKING) or {}, job.needs.get("video")
    made, posts = [m for m in output.get("media") or []], []
    for post in output["posts"]:
        post = {"at": job.settings.get("place") or post.get("at"), **post}
        if not post.get("media") and (post.get("url") or post.get("id_there")):
            there = next((m for m in [*copies.media(job.record), *made] if post.get("id_there") and m.get("id_there") == post["id_there"]
                          or post.get("url") and m.get("url") == post["url"]), None)
            if there is None:
                there = {"id": copies.free_id(job.record, contracts.slug(post["at"])), "at": format2.where(post["at"], post.get("url", "")),
                         "kind": "audio" if post["at"] in copies.SOUND else "video" if video else recording.get("kind") or "video",
                         **({"duration": recording["duration"]} if recording.get("duration") else {}),
                         **({} if copies.measured_only(job.record, copies.WORKING) else {k: recording[k] for k in ("sermon_bounds",) if k in recording})}
                made.append({**there, **{k: post[k] for k in ("url", "id_there") if post.get(k)}})
            post = {**{k: v for k, v in post.items() if k not in ("url", "id_there")}, "media": there["id"]}
        posts.append(post)
    return {**({"media": made} if made else {}), **{k: v for k, v in output.items() if k != "media"}, "posts": posts}


def _write_down(job: Job, output: dict, by: str, model: str, in_flow: bool) -> list[str]:
    task, record = job.tool.contract, job.record
    at, flow = job.at or records.now(), job.flow
    step = flow.steps.get(job.step) if flow and in_flow and task.single else None
    undated = flows.undated(flow, record, step)
    before = flows.out_of_date(flow, record) if step else {}
    notes = []
    # A transcript in place of another one is compared with it; a cut one is the same, and shorter.
    before_it = records.read_transcript(record) if output.get("transcript") and "transcript" in job.gives and record.get("transcript") else None
    remake = remade.compared(before_it, output["transcript"]) if before_it else None
    first = [p for p in ("recording",) if "sermon_bounds" in task.changes]  # a cut says where the rest is by the old times
    for piece in dict.fromkeys([*first, *(p for p in output if p in task.follows), *job.gives, *task.changes, *output]):
        value = output.get(piece)
        if piece not in output and piece in task.changes:
            continue  # a piece it may change, left as it was
        if piece == "sermon_bounds" and value is None and piece in task.changes and "recording" in output:
            progress.of(record).pop("cut_again", None)  # the recording is the sermon now, and was measured as it came
            history.drop_source(progress.of(record), "cut_again")
            notes.append("where the sermon is: cleared")
            continue
        again = remake if piece == "transcript" else None
        outcome = records.put(record, piece, value, by=by, tool=job.tool.name, model=model, at=at,
                              clear=piece in task.changes, change=piece in task.changes,
                              note=again.note(job.note) if again else job.note, what="repaired" if again else job.what)
        if piece in task.follows:
            continue
        title = contracts.pieces()[piece].title.lower()
        notes.append({
            "set": f"{title}: saved",
            "same": f"{title}: unchanged",
            "kept": f"{title}: not changed, because a person gave what is there",
            "none": f"{title}: as before" if records.has(record, piece) else f"{title}: not found",
            "cleared": f"{title}: cleared",
        }[outcome])
        if again and outcome == "set":
            notes += remade.follow(record, again)
    owed = [p for p in task.gives if p in job.gives and task.single and not records.has(record, p, job.settings)]
    flows.mark_old(record, undated)
    if in_flow and job.step and not owed:
        # A task that works on many sermons at once is done for every one it was run for.
        everyone = job.batch if task.scope == "collection" else [record]
        for each in everyone:
            if getattr(job, "_before", None) and flow.name not in progress.flows(each):
                continue  # `mark_done` noted it, and it was the last thing to do: the flow is finished
            _done(job, each, by)
        if step:
            flows.level(flow, step, record, before)
        for each in everyone:
            flows.close(flow, each)
            if each is not record:
                records.save(each)
    if renamed := settle_id(record):
        notes.append(renamed)
    records.save(record)
    if (place := job.settings.get("place")) and any(p.get("at") == place for p in output.get("posts") or []):
        (records.work_folder(record) / f"begun-{place}.json").unlink(missing_ok=True)  # what the way in noted of a post not seen through
    if "sermon_bounds" in task.changes:
        edges.cut_is_written(record)
    if owed:
        names = ", ".join(contracts.pieces()[p].title.lower() for p in owed)
        raise NotDone(notes + [f"Not done: nothing came back for the {names}, which this step is there to give. "
                               "Put right what stopped it, then do the step again."])
    return notes


def _showed(job: Job) -> dict:
    """What a step's entry keeps of what showed in what it made. A piece the step itself
    hands back is kept as it left it; the rest as they were when the work began, so a
    change made while it was being done still counts."""
    task = job.tool.contract
    if not job.showed:
        return {}
    own = {p for p in job.showed if p.partition(".")[0] in (*job.gives, *task.changes) and "." not in p}
    return {"showed": {p: flows.digest(job.record, p, job.settings) if p in own else was for p, was in job.showed.items()}}


def settle_id(record: dict) -> str:
    """A sermon taken in before its title was known got a stand-in id. Once it has a
    title, and before it is public, it takes its real one, but not while a step works in
    its folder. Returns a line saying so, or "". The old id goes on finding the sermon
    until it is public."""
    work = progress.of(record)
    if not work.get("stand_in_id") or not record.get("title") or not record.get("date"):
        return ""
    if locks.busy(records.ref(record)):  # it takes it when that step is done (`do`)
        return ""
    old = record["id"]
    used = records.used_ids([r for r in records.every() if r["id"] != old])
    work.pop("stand_in_id")
    new = records.new_id(record["date"], record["title"], used)
    if new == old:
        records.save(record)
        return ""
    records.rename(record, new)
    return f"its id is now {new}. It was {old}, which still finds it until it is public"


# An agent's job ----------------------------------------------------------------------


def _material(job: Job) -> str:
    parts = []
    for piece, value in job.needs.items():
        title = contracts.pieces()[piece].title if piece in contracts.pieces() else piece.replace("_", " ").capitalize()
        if piece == "transcript":
            parts.append(f"### {title}\n\nEach paragraph starts with its time marker.\n\n{marked(value['segments'])}")
        elif piece in ("recording", "video", "picture", "subtitles") and isinstance(value, dict) and value.get("file"):
            parts.append(f"### {title}\n\nThe file `{value['file']}`. Open it.")
        elif piece == "sermon_bounds" and (said := edges.said(job.record)):
            parts.append(f"### {title}\n\n```json\n{json.dumps(value)}\n```\n\nThe words at each end. Whoever is asked about the cut is given "
                         "these words with their times, and not the times alone:\n\n" + "\n".join(f"- {line}" for line in said))
        elif isinstance(value, (dict, list)):
            parts.append(f"### {title}\n\n```json\n{json.dumps(value, ensure_ascii=False, indent=1)}\n```")
        else:
            parts.append(f"### {title}\n\n{value}")
    return "\n\n".join(parts)


def _instructions(job: Job) -> str:
    values = {k: (", ".join(map(str, v)) if isinstance(v, list) else v) for k, v in job.settings.items()}
    values.update(church=job.church["church"]["name"], gives=", ".join(job.gives), resources=str(job.resources))
    return Template(tools.prompt(job.tool)).safe_substitute(values)


def _shape(job: Job) -> str:
    known = contracts.pieces()
    asked = [*job.gives, *[c for c in job.tool.contract.changes if c not in job.gives]]
    if not asked:
        return "There is nothing to hand back but the fact that it is done: write `{}`."
    lines = ["A JSON object with these keys. Use `null` for anything you could not find or do; never guess.", ""]
    for piece in asked:
        lines.append(f"- `{piece}`: {known[piece].about}")
        lines.append(f"  Shape: `{json.dumps(known[piece].schema, ensure_ascii=False)}`")
    return "\n".join(lines)


def prepare(job: Job) -> dict:
    """What an agent or a service is asked: {"instructions", "material", "image"}. A tool
    may build its own in a `prepare(job)` function."""
    module = tools.module(job.tool)
    if module is not None and hasattr(module, "prepare"):
        asked = {"image": None, **module.prepare(job)}
    else:
        asked = {"instructions": _instructions(job), "material": _material(job), "image": None}
    more = str(job.settings.get("instructions") or "").strip()
    if more:  # what this church adds, after what the tool asks
        asked["instructions"] = f"{asked['instructions'].rstrip()}\n\n### For this church\n\n{more}"
    if job.provider is not None and job.way is not None:  # how to get in, from the provider
        from . import providers

        service, action = job.tool.through.split(".", 1)
        values = {k: (", ".join(map(str, v)) if isinstance(v, list) else v) for k, v in job.settings.items()}
        failure = getattr(job, "failure", "")
        way = (providers.repair(job.provider, job.way, service, action, failure, values, getattr(job, "may_come", False)) if failure
               else providers.instructions(job.provider, job.way, service, action, values))
        asked["instructions"] = f"{asked['instructions'].rstrip()}\n\n{way}"
        # What the place will refuse, said before anything is done (a provider's `cautions`).
        code = providers.module(job.provider)
        if code is not None and hasattr(code, "cautions"):
            said = code.cautions(job.tool.through, providers.settings_for(job.provider),
                                 providers.config(job.provider.name).get("setup", {}), job.needs)
            if said:
                asked["instructions"] = "### Before you begin\n\n" + "\n\n".join(said) + "\n\n" + asked["instructions"]
    return asked


def write_job(job: Job, asked: dict) -> Path:
    """Write an agent's job into the step's folder and return the job file's path."""
    answer = "answer.md" if job.tool.answer == "text" else "answer.json"
    sermon = job.record or {}
    look = ""
    if asked.get("image"):
        mime, data = asked["image"]
        picture = job.folder / f"picture.{mime.rpartition('/')[2].replace('jpeg', 'jpg')}"
        picture.write_bytes(data)
        look = f"\nThe picture the instructions mention is the file `{picture.name}` in this folder. Look at it.\n"
    shape = "" if job.tool.answer == "text" else f"\n## What to hand back\n\n{asked.get('shape') or _shape(job)}\n"
    # A step of a flow is handed back with `do`; a tool run by itself, with `use` again.
    name = records.ref(sermon) if sermon else ""
    again = f"churchkit do {name} {job.step}" if job.in_flow else f"churchkit use {job.tool.name} {name}"
    text = (
        f"# {job.tool.title}: {records.called(sermon)}\n\n"
        f"Write your answer, and nothing else, to the file `{answer}` in this folder. "
        f"Then run `{again}` so the kit can check it and save it.\n{look}\n"
        f"## What to do\n\n{asked['instructions'].strip()}\n{shape}\n"
        f"## The material\n\n{asked['material'].strip()}\n"
    )
    path = job.folder / "job.md"
    path.write_text(starting.as_typed(text) if starting.running else text, encoding="utf-8", newline="\n")
    # What the job was written from: something may change before the answer is handed in.
    records.write_json(job.folder / "showed.json", job.showed)
    return path


def read_answer(job: Job) -> str | None:
    for name in ("answer.md", "answer.json"):
        path = job.folder / name
        if path.exists() and path.read_text(encoding="utf-8").strip():
            return path.read_text(encoding="utf-8").strip()
    return None


def parse_answer(job: Job, text: str) -> dict:
    """Turn an answer into the task's output. A tool whose answers are text has a
    `finish(job, text)` function that reads it; otherwise the answer is the JSON itself."""
    module = tools.module(job.tool)
    if module is not None and hasattr(module, "finish"):
        return module.finish(job, text)
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as err:
        raise Refused([f"the answer is not valid JSON ({err})."]) from None


# Doing a step ------------------------------------------------------------------------


def do(flow: flows.Flow | None, step: flows.Step, record: dict, again: bool = False, done: bool = False,
       batch: list[dict] | None = None, args: dict | None = None, note: str = "") -> dict:
    """Do one step for one sermon, as `_do` says, with a lock on that sermon and step from
    the look at where it stands to the writing down, so that no other run of the kit does it
    too: the state is then "elsewhere". Then give the sermon its real id if it can have it."""
    if step.is_pause:
        return _do(flow, step, record, again, done, batch, args, note)
    together = bool(batch) or bool((tool := flows.tool_of(step)) and tool.contract and tool.contract.scope == "collection")
    with _BOOKS:
        for each in batch or [record]:
            _freshen(each)
        # What is done for many at once is done by one run at a time, whichever they are.
        names = [*([f"flow {flow.name}"] if flow and together else []), *(records.ref(r) for r in batch or [record])]
        held = []
        for name in names:
            if (lock := locks.take(name, step.id)) is None:
                break
            held.append(lock)
    try:
        if len(held) < len(names):
            return {"state": "elsewhere", "notes": [f"{ELSEWHERE}, so it is left to that one"]}
        if batch and flow and not again:  # another run may have done some of them meanwhile
            batch = [r for r in batch if flows.state(flow, r)[step.id]["state"] == "ready"]
            if not batch:
                return {"state": "done", "already": True, "notes": ["already done"]}
            record = batch[0]
        result = _do(flow, step, record, again, done, batch, args, note)
    finally:
        with _BOOKS:
            for lock in held:
                locks.let_go(lock)
    for each in batch or [record]:
        if progress.of(each).get("stand_in_id"):
            with _BOOKS:
                _freshen(each)
                if renamed := settle_id(each):
                    result["notes"].append(renamed)
    return result


def say_how_long(job: Job) -> None:
    """Before a step that may take many minutes begins: that it may, and that it must be left
    to finish. A tool says so with a function `minutes_for_an_hour`, which returns the least
    and the most it takes for an hour of the recording, or None when this one is quick. It is
    only a word beforehand: whatever goes wrong with it, the step is done."""
    try:
        each = tools.module(job.tool).minutes_for_an_hour(job)
        if not each:
            return
        hours = float((job.needs.get("recording") or {}).get("duration") or 0) / 3600
        low, high = (max(round(n * hours), 1) for n in each)
    except (Exception, SystemExit):  # most tools have none
        return
    if hours and high < 2:
        return
    long = f": from about {low} to {high} for this recording, by the machine, and longer on a slow one" if hours else ""
    job.log(f"this step may take many minutes{long}. It prints nothing while it works. Give this command no time limit, and do not stop it.")


def reaches_outside(step: flows.Step) -> bool:
    """Whether a tool that is run by itself puts something out."""
    return flows.is_posting(step) or step.tool == "send"


def _unanswered(flow: flows.Flow | None, step: flows.Step, record: dict) -> str:
    """Why a step that is asked for by name is not done all the same: a pause before it, that says whom it asks, has not
    had its answer. For a tool run by itself, that puts something out: a pause before a step for the same place."""
    if unasked := flows.goes_out_unasked(flow, step, record):
        return unasked
    if flow is None or flows.closed(flow, record):
        return ""
    where = None
    for a in flows.ancestors(flow, step.id):
        if flow.steps[a].is_pause and asking.look(flow, flow.steps[a], record):
            where = where or flows.state(flow, record)
            if where[a]["state"] not in ("done", "skipped"):
                return f"it waits for the answer at '{a}': churchkit next {records.ref(record)}"
    return ""


def _handed_in(flow: flows.Flow, step: flows.Step, record: dict, done: bool) -> bool:
    """Whether an agent says that it has done this step: that is taken in on any day."""
    return done or read_answer(make_job(step, record, None, flow)) is not None


def _do(flow: flows.Flow | None, step: flows.Step, record: dict, again: bool, done: bool, batch: list[dict] | None, args: dict | None, note: str) -> dict:
    """Do one step for one sermon. Returns {"state": "done" | "waiting" | "refused" |
    "failed" | "not ready", "notes": [...], "job": path of an agent's job file}.

    `batch` is for a task that works on many sermons at once (pushing, building): the
    sermons this one run is for, `record` among them."""
    in_flow = flow is not None
    if (again or not in_flow and reaches_outside(step)) and (stopped := agreed.stops(flow, step)):  # the state of a step says it for the rest
        return {"state": "not ready", "notes": [stopped]}
    if (again or not in_flow and flows.is_posting(step)) and record is not None and (waits := _unanswered(flow, step, record)):
        return {"state": "not ready", "notes": [waits]}
    if in_flow and not again:
        where = flows.state(flow, record)[step.id]
        if where["state"] in ("done", "skipped"):
            return {"state": "done", "already": True, "notes": [f"already {where['state']}" + (f": {where['why']}" if where["why"] else ""),
                                                             *([f"to do it again: churchkit do {records.ref(record)} {step.id} --again"] if where["state"] == "done" and not step.is_pause else [])]}
        if where["state"] != "ready" and not (where.get("day") and _handed_in(flow, step, record, done)):
            return {"state": "not ready", "notes": [where["why"]]}
    elif in_flow and (first := [a for a in flows.ancestors(flow, step.id) if "again" in (flows.ledger(flow, record).get(a) or {}) and flow.steps[a].is_pause]):
        return {"state": "not ready", "notes": [f"after {', '.join(first)}, which must be asked again first: `churchkit next {records.ref(record)}` says what to tell them"]}
    if in_flow and again and (held := days.holds(step, record, flow=flow)) and not copies.posted(record, flows.settings(step).get("place") or "") and not _handed_in(flow, step, record, done):
        return {"state": "not ready", "notes": [held["why"]]}
    if in_flow and again:
        with _BOOKS:
            _freshen(record)
            if flows.open_again(flow, record):  # finished before: its files and notes are taken up again for this
                records.save(record)
    if step.by_agent:
        return {"state": "waiting", "notes": [f"you check this yourself: {step.pause.strip()}", *question.for_the_agent(step), *flows.put_question(flow, step, record), looked_up(record, step.id)]}
    if step.is_pause:
        said = flows.put_question(flow, step, record)
        whom = asking.lines(flow, step, record, step.id)
        return {"state": "waiting", "notes": [f"a pause: {step.pause.strip()}", *question.for_the_agent(step), *said,
                                               *(whom or ["to ask the church, in the way it chose: churchkit ask \"...\"",
                                                          f"when it has happened: churchkit pass {records.ref(record)} {step.id} --by WHO"]),
                                               *(f"and with what they say, {line}" for line in flows.at_approval(flow, step.id))]}
    if record is not None and records.kind_of(record) == "clip":
        from . import clips

        if why := clips.stopped(record):
            return {"state": "not ready", "notes": [f"nothing more is done with this clip: {why}"]}
    job = make_job(step, record, args, flow)
    job.by_name = again
    if again:
        job.gives = flows.gives(step)  # asked for by name: all of it
    job.in_flow, job.afresh, job.note = in_flow, True, note
    if batch:
        job.batch = batch
    tool, task = job.tool, job.tool.contract
    if tool.problems or task is None:
        return {"state": "failed", "notes": tool.problems or [f"{tool.name} has no task"]}
    missing = [p for p in flows.needs(step) if p not in job.needs]
    # A file the record names that is on another machine: the step is not done here with
    # less (the recording posted in place of the video), but said plainly.
    away = {p: f for p, f in records.elsewhere(record).items() if p in (*flows.needs(step), *task.uses)} if record else {}
    if away:
        return {"state": "not ready", "notes": [f"needs {', '.join(away.values())}, {records.AWAY}"]}
    if missing:
        return {"state": "not ready", "notes": [f"needs {', '.join(missing)}, which this sermon does not have"]}
    if starting.running and any([starting.need(item["check"].removeprefix("python:")) for item in tools.setup_state(tool, step.settings) if item["done"] is False and item["check"].startswith("python:")]):
        tools._lacking.cache_clear()  # what was missing has been fetched
    unset = tools.lacking(tool, step.settings)
    if unset:
        return {"state": "not ready", "notes": [f"{tool.name} is not set up.", *unset]}
    if tool.kind == "person" and task.single:
        # A person hands something over for this sermon: it waits until they do.
        wanted = [name for name, spec in tool.takes.items() if spec.get("required") and job.args.get(name) in (None, "")]
        unknown = [name for name in job.args if name not in tool.takes]
        if unknown:
            return {"state": "failed", "notes": [f"{tool.name} does not take '{unknown[0]}'. It takes: {', '.join(tool.takes) or 'nothing'}."]}
        if wanted:
            how = " ".join(f"--{name} PATH" if name == "file" else f"--{name} ..." for name in wanted)
            return {"state": "waiting", "notes": [f"this one is a person's: {tool.takes[wanted[0]]['about']}",
                                                   f"hand it over with: churchkit do {records.ref(record)} {step.id} {how}"]}
    if in_flow and record is not None:
        for line in sound.unasked(flow, step, record):
            job.log(f"to tell the church, since this flow asks nobody before it posts: {line}")
    if (why := job.only_ask) and tools.does(tool, job.settings) == "agent" and not done and read_answer(job) is None:
        # A program sent it off, and the way in is another now: an agent would put up a second one, and on the wrong day.
        return {"state": "not ready", "notes": [f"it was sent off by a program, and nobody saw the end of it: look at {job.provider.title if job.provider else 'the place'}. If it is there, note it with `churchkit set`. Put up no other: {why}"]}
    module = tools.module(tool)
    makes = [p for p in flows.gives(step) if p not in (*task.needs, *task.uses, *task.changes)] if task.single else []
    try:
        if tool.kind == "provider" and tools.does(tool, job.settings) == "program" and not done and read_answer(job) is None:
            # The church's way in is a program. If it fails, the work still has to be
            # done: the agent is given what failed, how to repair it, and the next way.
            try:
                with records.held_from_a_tool(record, makes):
                    if module is not None:
                        output = module.run_all(job) if task.scope == "collection" else module.run(job)
                    else:
                        output = job.through()
                    notes = accept(job, output if isinstance(output, dict) else {}, by="tool", in_flow=in_flow)
                return {"state": "done", "notes": notes}
            except WayFailed as failure:
                job.failure, job.may_come = str(failure), failure.may_come
                path = write_job(job, prepare(job))
                return {"state": "waiting", "job": str(path),
                        "notes": [f"{job.provider.title}, the way \"{job.way.name}\", failed: {job.failure}",
                                  f"so this one is now the agent's. What to do is written in {path}"]}
        if tool.kind in ("program", "person") or tools.by_design(tool, job.settings):
            say_how_long(job)
            with records.held_from_a_tool(record, makes):
                output = module.run_all(job) if task.scope == "collection" else module.run(job)
                notes = accept(job, output or {}, by="tool", in_flow=in_flow)
            return {"state": "done", "notes": notes}
        from . import providers

        if providers.answers_by_program(tool, job.settings) and not done and read_answer(job) is None:
            # The answering provider is a program (a model the kit asks). If it fails, the
            # job falls back to the church's own agent, the default answering provider.
            asked = prepare(job)
            answerer = providers.answerer_of(tool, job.settings)
            way = providers.chosen(answerer, "answering") if answerer else None
            try:
                if way is None or way.kind != "program":
                    raise SystemExit(f"{job.settings['answered_by']!r} has no way in that a program can use to answer.")
                handed = providers.call(answerer, way, "answering", "answer", log=job.log, model=job.settings.get("model") or "",
                                        system=asked["instructions"] + ("" if tool.answer == "text" else "\n\n" + _shape(job)
                                                                        + "\n\nReply with the JSON object and nothing else."),
                                        prompt=asked["material"], image=asked.get("image"))
            except (SystemExit, Exception) as failure:
                said = str(failure) or type(failure).__name__
                title = answerer.title if answerer else job.settings["answered_by"]
                asked["instructions"] = (f"{asked['instructions'].rstrip()}\n\n### {title} could not answer this\n\n"
                                         f"This church has {title} answer this step, and it failed just now:\n\n    {said}\n\n"
                                         "Answer it yourself, as above. Then tell the church (`churchkit tell`) what failed, so "
                                         "the key or the setting can be put right; the next run asks it again.")
                path = write_job(job, asked)
                return {"state": "waiting", "job": str(path),
                        "notes": [f"{title} failed: {said}", f"so this one is now the agent's. The job is written in {path}"]}
            job.by_program = True
            notes = accept(job, parse_answer(job, handed["text"]), by="agent", model=handed.get("model") or "", in_flow=in_flow)
            return {"state": "done", "notes": notes}
        text = "{}" if done else read_answer(job)
        if text is None:
            if in_flow and again:  # reopen the step, so it waits for the new answer
                with _BOOKS:
                    _freshen(record)
                    progress.of(record).setdefault("flows", {}).setdefault(flow.name, {})[step.id] = {"again": records.now()}
                    records.save(record)
            path = write_job(job, prepare(job))
            before = next((p for name in ("answer.md", "answer.json") if (p := job.folder / f"accepted-{name}").exists()), None)
            return {"state": "waiting", "job": str(path),
                    "notes": [f"this one is the agent's. The job is written in {path}",
                              *([f"what was handed in before is kept as {before.name}. To change it, copy it to {before.name.removeprefix('accepted-')} and work on that"] if before else [])]}
        written = job.folder / "showed.json"
        if written.exists() and not done:
            job.showed = json.loads(written.read_text(encoding="utf-8"))
        model = job.settings.get("model") or "agent"
        notes = accept(job, parse_answer(job, text), by="agent", model=model, in_flow=in_flow)
        for name in ("answer.md", "answer.json"):  # taken: a later run asks afresh
            answer = job.folder / name
            if answer.exists():
                answer.replace(job.folder / f"accepted-{name}")
        return {"state": "done", "notes": notes}
    except Refused as refused:
        return {"state": "refused", "notes": refused.reasons}
    except NotYet as later:
        if in_flow:
            with _BOOKS:
                for each in job.batch:
                    _freshen(each)
                    records.jot(each, flow.name, step.id, not_yet=str(later))
        return {"state": "waiting", "notes": [f"not yet: {later}"]}
    except NotDone as short:
        for name in ("answer.md", "answer.json"):  # that answer is spent; the next run asks afresh
            answer = job.folder / name
            if answer.exists():
                answer.replace(job.folder / f"accepted-{name}")
        return {"state": "failed", "notes": short.notes}
    except (SystemExit, media.MediaError) as stop:
        return {"state": "failed", "notes": [str(stop)]}
    except Exception as exc:  # a tool failed; say so and let the caller go on to other work
        from . import faults

        if ours := faults.in_a_step(exc, tool, step.id):
            return {"state": "failed", "notes": ours}
        return {"state": "failed", "notes": [f"{type(exc).__name__}: {exc}", traceback.format_exc(limit=3)]}


def looked_up(record: dict, step_id: str) -> str:
    """How an agent writes down what it looked up itself."""
    return f"when you have looked, and it is so: churchkit pass {records.ref(record)} {step_id} --by \"the agent\" --note \"what you saw, and where\". While it is not so, leave it, and look again later"


def pass_pause(flow: flows.Flow, step: flows.Step, record: dict, by: str, note: str = "", seen: bool = False) -> str:
    """Record a person's yes. Refused when something changed since the question was put, until
    it is put anew (`flows.put_question`), or `seen` says that the person has seen it as it is
    now. The caller holds the books, from reading the record on."""
    where = flows.state(flow, record)[step.id]
    if where["state"] == "done":
        return "already passed"
    if where["state"] != "ready":
        return f"not reached yet: {where['why']}"
    if step.by_agent and (first := days.sermon_first(flow, record)):  # the agent looks up a fact, and this one is known here
        return f"not passed. {first[0].upper()}{first[1:]}. So it is not so yet: leave it, and look again when the sermon has its yes"
    if it := asking.look(flow, step, record):
        if it.enough and (seen or not flows.since_asked(flow, step, record)):  # whom it asks was changed, and what was said is enough for that
            return asking.close(flow, step, record, it)[0]
        return (f"not passed. {it.stopped}" if it.stopped else f"not passed. This pause says whom it asks, so it takes the answer of somebody who is written down: "
                f"churchkit answer {records.ref(record)} {step.id} yes --by WHO --way WAY --words \"their own words\""
                + ("" if step.rule else f"\nIt names nobody itself, and `approve` in config/{who_may.FILE} holds for every such pause. Where this one asks for no yes, and is only something that you look up yourself, "
                   f"the church can say so in the flow: who = \"{who_may.AGENT}\" (docs/people.md, \"What the agent checks itself\")"))
    if not seen and (different := flows.since_asked(flow, step, record)):
        since = "the question was put" if step.id in flows.asked(flow, record) else "it was passed before, and that yes does not count for what is there now"
        return (f"not passed. The {flows.names(different)} changed since {since}. Show the person what is there now and ask again "
                f"(`churchkit next {records.ref(record)}` says what to tell them). When they have seen it and said yes: churchkit pass {records.ref(record)} {step.id} --by {json.dumps(by, ensure_ascii=False)} --seen")
    return write_yes(flow, step, record, by, note)


def write_yes(flow: flows.Flow, step: flows.Step, record: dict, by: str, note: str = "", said: dict | None = None) -> str:
    """Write down that a pause is passed, by whom, and, where it says whom it asks, what was asked and answered."""
    entry = {"done": records.now(), "by": by, "showed": flows.shown(flow, step, record), **({"places": there} if (there := days.places(flow, record)) else {}), **(said or {})}
    if note:
        entry["note"] = note
    progress.of(record).setdefault("flows", {}).setdefault(flow.name, {})[step.id] = entry
    flows.by_the_yes(flow, record)
    _join_the_collection(flow, step, record, by, note)
    flows.close(flow, record)
    records.save(record)
    return "passed"


def _join_the_collection(flow: flows.Flow, step: flows.Step, record: dict, by: str, note: str) -> None:
    """What was made new for the week, now that a person has said yes to it (kit/design/collection.py)."""
    try:
        from .design import collection

        for line in collection.at_the_yes(flow, step, record, by, note):
            machine.say(line)
    except ImportError:  # the programs that draw are not on this machine, and what it made was made on another
        pass
    except (Exception, SystemExit) as err:  # a person has said yes, and that is written down whatever else is wrong
        machine.say(f"the yes is recorded. What it was given to could not be put in the church's collection ({err}): churchkit design keep {record.get('id')} --by \"{by}\"")


# Beginning sermons -------------------------------------------------------------------


def start_step(flow: flows.Flow) -> flows.Step | None:
    for step in flows.order(flow):
        tool = flows.tool_of(step)
        if tool and tool.contract and tool.contract.scope == "start":
            return step
    return None


def same_recording(recording: dict, match: dict) -> bool:
    """Whether a recording on a record is the one a tool found. By its fingerprint where
    both have one, so a recording that keeps the same name every week is never taken for
    last week's. A record from before fingerprints is matched by its name only when its
    length is the same too."""
    if match.get("fingerprint") and recording.get("fingerprint"):
        return recording["fingerprint"] == match["fingerprint"]
    if not match.get("original") or recording.get("original") != match["original"]:
        return False
    if match.get("fingerprint") and recording.get("duration") is not None and match.get("duration") is not None:
        return abs(float(recording["duration"]) - float(match["duration"])) < 1.0
    return True


def _find(known: list[dict], match: dict | None) -> dict | None:
    """The record a found sermon already has: by the place it came from, by the recording
    it arrived as (its fingerprint, not its name)."""
    if not match:
        return None
    for record in known:
        if match.get("place") and copies.known_there(record, match["place"], match.get("id") or ""):
            return record
        if (match.get("original") or match.get("fingerprint")) and any(same_recording(r, match) for r in records.recordings(record)):
            return record
    return None


def _plain(value) -> str:
    return " ".join(str(value or "").split()).casefold()


def _planned(known: list[dict], day: str, again: bool) -> list[dict]:
    """The sermons a day's recording may belong to: begun, and with no recording yet. For
    a day that is planned again, every sermon planned for it."""
    return [r for r in known if (not day or r.get("date") == day) and not records.hidden(r) and (
        not (any(r.get(p) for p in ("media", "posts", "transcript")) or records.recordings(r))
        or again and records.source_of(r, "date").get("tool") == "plan")]


def _begun(known: list[dict], item: dict, pieces: dict, flow: flows.Flow, which: str, another: bool,
           typed: str, can_date: bool = False) -> tuple[dict | None, str]:
    """The sermon that what was found belongs to, when its day has one begun already; or
    why that cannot be told, for a person to say, with each answer as the whole command to
    type. `typed` is the command that begins it. (None, "") begins a new sermon."""
    again = bool((item.get("match") or {}).get("planned"))
    guessed = bool((item.get("match") or {}).get("guessed"))  # nothing says the day: a person says which sermon it is
    if another or not again and "recording" not in pieces or not which and not pieces.get("date") and not guessed:
        return None, ""
    day = "" if guessed and which else pieces.get("date", "")
    there = _planned(known, day, again) if day or which else []
    if guessed and not which:  # it may be any sermon's that is begun and has no recording, whatever its day
        there += [r for r in _planned(known, "", again) if r not in there and progress.flows(r)]
    if which:
        there = [r for r in there if which in (r["id"], *records.ids_before(r))] or [r for r in there if which in r["id"]]
        if len(there) != 1:
            return None, f"No single sermon waiting for a recording{f' on {day}' if day else ''} has an id with {which!r} in it. Nothing was taken in."
    if not there:
        return None, ""
    title = pieces.get("title", "")
    if len(there) > 1:
        there = [r for r in there if title and _plain(r.get("title")) == _plain(title)] or there
    named = lambda r: f"{r['id']} ({json.dumps(r['title'], ensure_ascii=False) if r.get('title') else 'no title yet'})"
    if guessed and not which:
        return None, (f"Nothing says what day this recording is from{f', so {day} is a guess' if day else ''}. "
                      f"{'A sermon is' if len(there) == 1 else f'{len(there)} sermons are'} begun and waiting for a recording: "
                      f"{', '.join(map(named, there))}. Nothing was taken in. Ask which sermon it is, and run the command beside the answer:\n"
                      + "\n".join(f"  {r['id']}: {typed} --for {r['id']}" for r in there)
                      + (f"\n  a sermon of another day: {typed} --date YYYY-MM-DD" if can_date else "")
                      + f"\n  another sermon{f' on {day}' if day else ', with no date yet'}: {typed} --another")
    if len(there) > 1:
        return None, (f"{day} has {len(there)} sermons this may be: {', '.join(map(named, there))}. Nothing was taken in. "
                      "Ask which sermon it is, and run the command beside the answer:\n"
                      + "\n".join(f"  {r['id']}: {typed} --for {r['id']}" for r in there) + f"\n  another sermon that day: {typed} --another")
    record = there[0]
    if title and record.get("title") and _plain(title) != _plain(record["title"]):
        return None, (f"{day or record.get('date')} already has a sermon begun, {named(record)}, and this gives the title {json.dumps(title, ensure_ascii=False)}. "
                      "Nothing was changed.\n"
                      f"  If it is the same sermon under a new title: churchkit set {record['id']} title {json.dumps(title, ensure_ascii=False)}"
                      + ("" if again else f", then: {typed}") + "\n"
                      f"  If it is another sermon that day: {typed} --another")
    return record, ""


def _start_job(flow: flows.Flow, job: Job, head: str, hand_back: str) -> Path:
    """Write the agent's job for a tool that begins sermons, in work/_kit/<step>/job.md."""
    asked = prepare(job)
    path = job.folder / "job.md"
    path.write_text(head + f"## What to do\n\n{asked['instructions'].strip()}\n"
                    + (f"\n{hand_back.strip()}\n" if hand_back.strip() else ""), encoding="utf-8", newline="\n")
    return path


def _again(flow: flows.Flow, args: dict) -> str:
    """The command that begins it, as it is typed."""
    def quoted(value) -> str:
        text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
        special = '"$`!' + ("" if os.name == "nt" else "\\")
        return shlex.quote(text) if any(c in text for c in special) else f'"{text}"'

    return " ".join([f"churchkit start {flow.name}", *(f"--{k} {quoted(v)}" for k, v in args.items())])


def _ask_to_begin(flow: flows.Flow, job: Job) -> Path:
    """Write the agent's job for a starting tool that is the agent's to do: what was
    given, what to do, and the shape of the answer. The same command, run again, takes it."""
    job.needs = {}
    asked = prepare(job)
    given = "\n".join(f"- {name}: {value}" for name, value in job.args.items()) or "Nothing."
    source = ('\n- `source`: `{"id": "..."}`, the id it has in ' + job.provider.title + ", so that it is known again next time. "
              "Leave it out if it has none." if job.provider else "")
    material = f"## The material\n\n{asked['material'].strip()}\n" if asked.get("material", "").strip() else ""
    path = job.folder / "job.md"
    path.write_text(
        f"# {job.tool.title}\n\nWrite your answer, and nothing else, to the file `answer.json` in this folder. Then run this, "
        f"so the kit can check it and save it:\n\n    {_again(flow, job.args)}\n\n## What to do\n\n{asked['instructions'].strip()}\n\n"
        f"## What to hand back\n\n{asked.get('shape') or _shape(job)}{source}\n\n## What was given\n\n{given}\n\n{material}".rstrip() + "\n", encoding="utf-8", newline="\n")
    records.write_json(job.folder / "asked.json", job.args)
    return path


def _handed_back(flow: flows.Flow, job: Job) -> list[dict]:
    """What a starting tool with no `start` of its own found: from the provider's program,
    or from the agent's answer to the job. An answer to a job for something else (another
    date) is not taken."""
    asked, text, handed = job.folder / "asked.json", read_answer(job), False
    if text is not None and asked.exists() and json.loads(asked.read_text(encoding="utf-8")) == job.args:
        output = parse_answer(job, text)
        output = [output] if isinstance(output, dict) else output
        handed = True
    elif tools.does(job.tool, job.settings) == "program":
        output = job.through(**job.args) or []
        output = [output] if isinstance(output, dict) else output
    else:
        for name in ("answer.md", "answer.json"):
            if (job.folder / name).exists():
                (job.folder / name).replace(job.folder / f"not-taken-{name}")
        raise Refused(["This one is the agent's.", f"What to do is written in {_ask_to_begin(flow, job)}"])
    def spent() -> None:
        for name in ("answer.md", "answer.json"):
            if (job.folder / name).exists():
                (job.folder / name).replace(job.folder / f"accepted-{name}")

    if handed and not output:  # looked for, and nothing there: that is an answer too
        spent()
    found = []
    for pieces in output:
        if not isinstance(pieces, dict):
            raise Refused(["the answer should be a JSON object with one key for each piece."])
        source = pieces.pop("source", None)
        if job.provider is not None:
            source = {"from": job.provider.name, "id": str((source or {}).get("id") or "")}
        found.append({"pieces": pieces, **({"taken": spent} if handed else {}), **({"source": source} if job.provider is not None else {})})
    return found


def start(flow: flows.Flow, step: flows.Step, args: dict | None = None) -> dict:
    """Run a tool that begins sermons, as `_start` says, in one run of the kit at a time."""
    if (held := locks.take(f"flow {flow.name}", step.id)) is None:
        raise NotYet(f"{ELSEWHERE}. Run this again when that one is done")
    try:
        return _start(flow, step, args)
    finally:
        locks.let_go(held)


def _start(flow: flows.Flow, step: flows.Step, args: dict | None) -> dict:
    """Run a tool that begins sermons, and write a record for each one it found. A sermon
    that already has a record is refreshed, but only in the pieces this same tool gave."""
    if stopped := agreed.stops(flow, step):
        raise Refused([stopped])
    args = dict(args or {})
    sermon = flow.on == contracts.SERMON  # which of a day's sermons this is, when a person says
    takes = flows.tool_of(step).takes if flows.tool_of(step) else {}
    which = str(args.pop("for", "")) if sermon and "for" not in takes else ""
    another = bool(args.pop("another", False)) if sermon and "another" not in takes else False
    job = make_job(step, None, args, flow)
    job.records = records.every(on=flow.on)
    tool, task = job.tool, job.tool.contract
    reasons = [f"{tool.name} does not take '{name}'. It takes: {', '.join(tool.takes) or 'nothing'}."
               for name in job.args if name not in tool.takes]
    reasons += [f"{tool.name} needs --{name}: {spec['about']}" for name, spec in tool.takes.items()
                if spec.get("required") and job.args.get(name) in (None, "")]
    if starting.running and any([starting.need(item["check"].removeprefix("python:")) for item in tools.setup_state(tool, step.settings) if item["done"] is False and item["check"].startswith("python:")]):
        tools._lacking.cache_clear()  # what was missing has been fetched
    unset = tools.lacking(tool, step.settings)
    if unset:
        reasons += [f"{tool.name} is not set up."] + unset
    if reasons:
        raise Refused(reasons)
    module = tools.module(tool)
    # A tool that begins sermons may let the agent do the provider's part only when it
    # says how the agent hands the result back (`hand_back`). Otherwise its way in must be a program.
    hand_back = getattr(module, "hand_back", None)
    own = module is not None and hasattr(module, "start")
    if own and tool.kind == "provider" and tools.does(tool, job.settings) != "program" and hand_back is None:
        raise Refused([f"{tool.name} begins sermons, so its way in to {job.provider.title} must be a program. The way "
                       f"chosen, {job.way.name if job.way else 'none'}, is not: `churchkit provider {job.provider.name}` lists the ways."])
    # A tool with no `start` of its own may take what a person gave with the command (`given`),
    # and look at what was handed back before it is taken in (`take`).
    given = module.given(job) if not own and hasattr(module, "given") else None
    try:
        found = module.start(job) if own else given if given is not None else _handed_back(flow, job)
    except media.MediaError as unreadable:
        raise Refused([str(unreadable)]) from None
    except AgentsJob as asked_of_agent:
        path = _start_job(flow, job, f"# {tool.title}\n\n", str(asked_of_agent))
        raise Refused([f"This one is the agent's: {tool.name} goes through {job.provider.title} by the way \"{job.way.name}\".",
                       f"What to do is written in {path}"]) from None
    except WayFailed as failure:
        # The work still has to be done: the agent is told what failed, how to repair it,
        # and the next way the church set up.
        job.failure = str(failure)
        if not own:
            raise Refused([f"{job.provider.title}, the way \"{job.way.name}\", failed: {job.failure}",
                           f"so this one is now the agent's. What to do is written in {_ask_to_begin(flow, job)}"]) from None
        path = _start_job(flow, job, f"# {tool.title}: the way in failed\n\n"
                          f"Nothing was brought in. When it works again, run `churchkit start {flow.name}`: it brings in what is new.\n\n",
                          hand_back(job) if hand_back else "")
        raise Refused([f"{job.provider.title}, the way \"{job.way.name}\", failed: {job.failure}",
                       f"so this is now the agent's. What to do is written in {path}"]) from None
    kept = ([f"The answer is still there. Correct it in {job.folder / 'answer.json'}, and run the same command again."]
            if not own and any(item.get("taken") for item in found) else [])
    if not own and given is None and hasattr(module, "take"):
        try:
            found = module.take(job, found)
        except Refused as refused:
            raise Refused([*refused.reasons, *kept]) from None
    if flow.on == "song":
        from . import library

        try:
            with _BOOKS:
                result = library.take_in(found, tool.name)
                if len(flow.steps) > 1:  # there is more to do with each song than read it
                    for song in result["records"]:
                        flows.take_up(flow, song)
                        if flow.name in progress.flows(song):
                            progress.steps(song, flow.name)[step.id] = {"done": records.now(), "tool": tool.name, "by": "tool"}
                        records.save(song)
                return result
        except ValueError as wrong:
            raise Refused([*str(wrong).splitlines(), "Nothing was taken in."]) from None
    if flow.on != contracts.SERMON:
        try:
            return take_things(flow, found, tool=tool, step=step)
        except Refused as refused:
            raise Refused([*refused.reasons, *kept]) from None
    with _BOOKS:  # finding them may have taken a while: the records as they are now
        job.records = records.every(on=flow.on)
        return _take_in(flow, step, job, found, which, another, kept)


def _take_in(flow: flows.Flow, step: flows.Step, job: Job, found: list[dict], which: str, another: bool, kept: list[str]) -> dict:
    """Write a record for each sermon found, or refresh the one it has."""
    tool, task = job.tool, job.tool.contract
    used = records.used_ids(job.records)
    added = updated = 0
    touched: list[dict] = []
    changed: dict[str, list[str]] = {}
    said: list[str] = []
    asked: list[str] = []
    at = records.now()
    for item in found:
        pieces = {k: v for k, v in format2.answer(item["pieces"], None, job.settings).items() if v not in (None, "", [], {})}
        reasons = check_output(task, task.gives, pieces)
        if reasons:
            raise Refused([*(f"{tool.name}: {r}" for r in reasons), *kept])
        record, joined = _find(job.records, item.get("match")), False
        if record is None:
            record, unsure = _begun(job.records, item, pieces, flow, which, another, _again(flow, job.args), can_date="date" in tool.takes)
            if unsure:
                asked.append(unsure)
                continue
            joined = record is not None
            if joined and (item.get("match") or {}).get("guessed"):
                pieces.pop("date", None)  # it has its own, and this was a guess
        fresh = record is None
        if not fresh:
            flows.note_all_waiting(record)
        if joined and flow.name not in progress.flows(record):
            for before_it in progress.flows(record):  # begun on one that waits for the same recording
                said.append(f"{record['id']} was on the flow {before_it}, and is on {flow.name} from here on")
                flows.leave(before_it, record)
            flows.join(flow, record)
        if joined and "recording" in pieces:
            said.append(f"the recording joins the sermon begun for {record.get('date') or 'it'}: {record['id']}")
            progress.steps(record, flow.name).setdefault(step.id, {"done": at, "tool": tool.name, "by": "tool"})
        if fresh:
            # With no date or title yet, the id is a stand-in (today's date) until both are known.
            day = pieces.get("date") or datetime.now(ZoneInfo(job.church["church"]["timezone"])).date().isoformat()
            record = records.new(contracts.SERMON, records.new_id(day, pieces.get("title") or "sermon", used))
            record.work["flows"] = {flow.name: {step.id: {"done": at, "tool": tool.name, "by": "tool"}}}
            history.add(record, "made", at=at, by="person" if tool.kind == "person" else "tool", tool=tool.name)
            if not pieces.get("title") or not pieces.get("date"):
                record.work["stand_in_id"] = True
            if (item.get("match") or {}).get("guessed"):
                guess = f"{pieces['date']} is a guess. If it is another day" if pieces.get("date") else "it has no date yet. When you know it"
                said.append(f"nothing says what day the recording of {record['id']} is from: {guess}: churchkit set {record['id']} date YYYY-MM-DD")
            used.add(record["id"])
            job.records.append(record)
        before = json.dumps([record, record.work], sort_keys=True)
        by = "person" if tool.kind == "person" else "tool"
        for piece, value in pieces.items():
            mine = records.source_of(record, piece).get("tool") == tool.name
            if joined and records.has(record, piece):
                if _plain(record.get(piece)) != _plain(value):
                    said.append(f"its {contracts.pieces()[piece].title.lower()} is left as it was, {json.dumps(record.get(piece), ensure_ascii=False)}. "
                                f"To change it: churchkit set {record['id']} {piece} {json.dumps(value, ensure_ascii=False)}")
                continue
            if not fresh and piece not in ("media", "posts") and records.has(record, piece) and not mine:
                continue  # someone else's: a person's word, or another tool's work
            was = json.dumps(record.get(piece), sort_keys=True)
            if records.put(record, piece, value, by=by, tool=tool.name, at=at) == "set" and not fresh \
                    and json.dumps(record.get(piece), sort_keys=True) != was:
                changed.setdefault(records.ref(record), []).append(piece)
        if fresh or json.dumps([record, record.work], sort_keys=True) != before:
            records.save(record)
            touched.append(record)
            added, updated = added + fresh, updated + (not fresh)
            if not fresh and (renamed := settle_id(record)):
                changed[records.ref(record)] = changed.pop(records.ids_before(record)[-1], [])
                said.append(renamed)
        if item.get("taken"):
            item["taken"]()  # what the tool was handed is spent only now that it is in
    return {"added": added, "updated": updated, "records": touched, "changed": changed, "said": said, "asked": asked}


# Things of any type but a sermon --------------------------------------------------------


def _same(kind: contracts.Type, record: dict, pieces: dict) -> bool:
    plain = lambda value: " ".join(str(value or "").split()).casefold()
    return all(plain(record.get(p)) == plain(pieces.get(p)) for p in kind.told_by)


def take_things(flow: flows.Flow, found: list[dict], tool: tools.Tool | None = None, step: flows.Step | None = None) -> dict:
    with _BOOKS:
        return _take_things(flow, found, tool, step)


def _take_things(flow: flows.Flow, found: list[dict], tool: tools.Tool | None, step: flows.Step | None) -> dict:
    """Write a record for each thing found, or refresh the one it already has: known by its
    id where it came from, and otherwise by the pieces its type is told by. Each found is
    {"pieces": {...}}, with "source": {"from": provider, "id": its id there} for one made
    from an outside system: every piece the tool gave before is taken from there again, and one
    no longer there is taken off. What a person changed here stays, and `said` tells how it
    differs. What other steps made stays. With no tool, the pieces are a person's word."""
    kind = contracts.types()[flow.on]
    known = records.every(on=flow.on)
    told_apart = lambda r, pieces: kind.told_apart != "source" and _same(kind, r, pieces)
    from .library import _digest as digest
    at, by = records.now(), "person" if tool is None or tool.kind == "person" else "agent" if tool.kind == "agent" else "tool"
    name = tool.name if tool else ""
    for item in found:  # everything is checked before anything is written
        item["pieces"] = {k: v for k, v in item["pieces"].items() if v not in (None, "", [], {})}
        reasons = [f"a {kind.title.lower()} is told from another by its {contracts.pieces()[p].title.lower()} ({p}), and none was given."
                   for p in kind.told_by if p not in item["pieces"]]
        for piece, value in item["pieces"].items():
            reasons += ([f"{piece!r} is not something {contracts.one(kind.name)} has. It has: {', '.join(kind.pieces)}."] if piece not in kind.pieces
                        else contracts.validate(piece, value))
        if reasons:
            raise Refused([f"{name}: {r}" if name else r for r in reasons])
    result = {"added": 0, "updated": 0, "records": [], "changed": {}, "said": []}
    for item in found:
        pieces, source = item["pieces"], item.get("source")
        seen = {p: digest(v) for p, v in pieces.items()}
        # One whose name or day a person changed here is known by what was read there before.
        was_there = lambda r: source and (r.get("from") or {}).get("at") == source["from"] and all(
            (r["from"].get("seen") or {}).get(p) == seen[p] for p in kind.told_by)
        same = lambda r: source and source.get("id") and any(c.get("at") == source["from"] and c.get("id") == source["id"]
                                                             for c in ([r["from"]] if r.get("from") else []) + (r.get("copies") or []))
        # By its id there; by what it was called there when it was read last, whatever a person calls it here; and
        # by what it is called here, unless it is known to be another one there.
        another = lambda r: source and (r.get("from") or {}).get("at") == source["from"] and bool(r["from"].get("seen")) and not was_there(r)
        record = next((r for r in known if same(r)), None) or next((r for r in known if kind.told_apart != "source" and was_there(r)), None) \
            or next((r for r in known if told_apart(r, pieces) and not another(r)), None)
        fresh = record is None
        if fresh:
            used = records.used_ids(known)
            first, *more = [str(pieces[p]) for p in kind.told_by]
            record = records.new(kind.name, records.new_id(slugify(first), " ".join(more), used) if more else _free(slugify(first), used))
            history.add(record, "made", at=at, by=item.get("by", by), tool=name)
            known.append(record)
        elif flow.name in progress.flows(record):
            flows.note_waiting(flow, record)
        if not flows.open_again(flow, record) and flow.name not in progress.flows(record):
            flows.join(flow, record)
        if step:
            progress.steps(record, flow.name)[step.id] = {"done": at, "tool": name, "by": by}
        changed = []
        if source:
            for piece in [p for p, note in (record.get("sources") or {}).items() if note.get("tool") == name and p not in pieces and p in kind.pieces]:
                records.put(record, piece, None, by=by, tool=name, clear=True, at=at)
                changed.append(piece)
            before = (record.get("from") or {}).get("seen") or {}
            record["from"] = {"at": source["from"], **{k: v for k, v in source.items() if k != "from" and v}, "tool": name, "fetched": at, "seen": seen}
        for piece, value in pieces.items():
            outcome = records.put(record, piece, value, by=item.get("by", by), tool=name, at=at)
            if outcome == "set":
                changed.append(piece)
            elif outcome == "kept" and source and record.get(piece) != value:
                result["said"].append(_differs(flow, record, piece, value, source["from"], before.get(piece) not in (None, seen[piece])))
        if source:
            result["said"] += [f"{records.ref(record)}: its {contracts.pieces()[p].title.lower()} is no longer at {source['from']}. A person gave the one here, and it is kept."
                               for p in before if p not in pieces and record.get(p) not in (None, "", [], {})]
        if changed and not flows.day_is_over(flow, record):  # what shows the change is made again, and asked about again
            flows.goes_on(flow, record)
        else:
            flows.close(flow, record)
        records.save(record)
        result["records"].append(record)
        result["added"] += fresh
        result["updated"] += not fresh and bool(changed)
        if changed and not fresh:
            result["changed"][records.ref(record)] = changed
    for item in found:
        if item.get("taken"):
            item["taken"]()  # an answer is spent only once it is in: one that was refused is still there to correct
    return result


def _differs(flow: flows.Flow, record: dict, piece: str, there, place: str, new: bool) -> str:
    """That a person's word here is not what the outside system says, and how to have that."""
    here, ref, called = record[piece], records.ref(record), contracts.pieces()[piece].title.lower()
    if isinstance(here, str) and isinstance(there, str):
        how = f"{there!r} there, {here!r} here"
    elif piece == "lines":
        from .services import lines_apart

        how = lines_apart(here, there, place)
    else:
        how = "`churchkit show` has the one here"
    if not new:
        return f"{ref}: its {called} stays as a person changed it here ({how})."
    return (f"{ref}: its {called} was changed at {place} since it was last read, and a person had changed it here ({how}). What is here is kept. To have what is there, ask first, and when they have said yes: "
            f"churchkit unset {ref} {piece} --replace, then read it again: churchkit start {flow.name}")


def _free(base: str, used: set[str]) -> str:
    return next(c for c in (base, *(f"{base}-{n}" for n in range(2, len(used) + 3))) if c not in used)


# Running what code can ---------------------------------------------------------------


def on_flow(flow: flows.Flow) -> list[dict]:
    """The sermons on a flow, or whatever the flow works on. A hidden sermon is left out:
    nobody is working on it. For a flow that runs for the church as a whole, its current run."""
    if flow.on == "church":
        run = records.run_of(flow.name)
        return [run] if run else []
    return [r for r in records.every(include_hidden=False, on=flow.on) if flow.name in progress.flows(r)]


def take_up_changed(flow: flows.Flow) -> list[str]:
    """Take up again each that has finished this flow, and of which something that was made
    (`flows.made`) shows what has changed since, whichever way: a line, a song's words, an
    event, a setting, the design. Returns what to say of each."""
    out = []
    if not flows.made(flow):
        return out
    with records.BOOKS:
        for record in records.every(include_hidden=False, on=flow.on):
            if different := flows.shows_the_old(flow, record):
                asked = bool((history.finished(record, flow.name) or {}).get("approved"))
                flows.open_again(flow, record)
                flows.goes_on(flow, record)
                now = flows.state(flow, record)
                if all(where["state"] in ("done", "skipped") for where in now.values()):
                    continue  # what shows it is a person's own, which is never made again, and somebody has said yes to it since
                anew = any(now[s]["state"] not in ("done", "skipped") for s in flows.made(flow))
                records.save(record)
                out.append(f"{records.ref(record)}: the {flows.names(different)} changed since it was {'approved' if asked else 'made'}. "
                           + ("It is asked about again." if not anew else f"What shows it is made again{', and asked about again' if asked else ''}."))
    return out


def shown_elsewhere(other: dict) -> list[str]:
    """After a record was changed: each order of service that something was made from with what
    it said before, and what happens now."""
    from . import library

    out, kind = [], records.kind_of(other)
    for flow in flows.every().values():
        for record in records.every(include_hidden=False, on=flow.on) if flows.made(flow) else ():
            if flows.day_is_over(flow, record):
                continue
            held = flows.ledger(flow, record) if flow.name in progress.flows(record) else {}
            different = {*flows.shows_the_old(flow, record), *(p for s in flows.made(flow) for p in flows.changed(flow.steps[s], record, held.get(s) or {}))}
            if kind == library.KIND:  # a song's words are in the lines that name it
                named = {**library.marks(record.get("lines") or []), **library.marks(record.get("songs") or {})}
                hit = other["id"] in named and different & {"lines", "songs"}
            else:
                hit = f"{kind}/*" in different
            if hit:
                out.append(_printed_before(record))
    return list(dict.fromkeys(out))


def _printed_before(record: dict) -> str:
    return f"{records.ref(record)}: something was made from it with what this said before. `churchkit go` makes it again, and the yes is asked for again."


def awaiting_trial(step: flows.Step) -> str:
    """Why `churchkit go` leaves a posting step alone: the place's way in is a program, and the
    church has not yet seen a trial post there. Without this, once several sermons are
    approved, one `churchkit go` would post every one of them before anyone had looked at the
    first. The trial is posted on purpose, one sermon, with `churchkit do`. Empty when the
    step may run."""
    tool = flows.tool_of(step)
    if tool is None or tool.kind != "provider" or flows.doer(step) != "code":
        return ""
    for item in tools.setup_state(tool, step.settings):
        name = item["check"].removeprefix("confirm:")
        if name in ("trial_post", "trial_clip", "trial_story") and item["done"] is None and item.get("provider"):
            kind = "sermon" if name == "trial_post" else "clip"
            what = name.removeprefix("trial_")
            look = "look at it on the same day, signed in" if what == "story" else "look at it signed out"
            return (f"{item['provider']}'s trial {what} is not confirmed yet, so `churchkit go` posts {'nothing' if what == 'post' else f'no {what}'} there. Post the one "
                    f"{kind} chosen for the trial with `churchkit do {kind.upper()} {step.id}`, {look}, and when the "
                    f"church has seen it write {name} = true under [setup] in config/{item['provider']}.toml.")
    return ""


def only_here() -> list[str]:
    """For a save: each sermon part-way through its flow whose working files are on this
    machine alone and are needed by a step still to do. The repository never holds them, so
    another machine that picks the sermon up cannot do those steps without them."""
    lines = []
    for record in records.every(include_hidden=False):
        files = records.here(record)
        if not files:
            continue
        later = []
        for flow in flows.under_way(record):
            for step_id, where in flows.state(flow, record).items():
                tool = flows.tool_of(flow.steps[step_id])
                if where["state"] in ("done", "skipped") or tool is None or tool.contract is None:
                    continue
                if any(p in (*tool.contract.needs, *tool.contract.uses) for p in files):
                    later.append(step_id)
        if later:
            lines.append(f"{records.ref(record)}: {', '.join(files.values())} are on this machine only, and {', '.join(later)} "
                         "still need them. Do those steps here, or copy the folder to the machine that will "
                         "(docs/fixing-things.md, \"A sermon's files on another machine\").")
    from . import live, skills

    return lines + skills.not_saved() + live.not_saved()


@contextmanager
def saved_with_the_rest():
    """Around a save that is no step of a flow (`churchkit save`). It sends all there is, so every step that is ready and
    only saves is done by it, and what is sent says so already. When nothing was sent, they are as they were."""
    jobs = []
    for flow in flows.every().values():
        for step in flow.steps.values():
            if step.tool != "save" or flow.problems or flow.on == "church" or tools.settings_for(tools.get("save"), step.settings).get("provider") != tools.settings_for(tools.get("save")).get("provider"):
                continue
            if there := [r for r in on_flow(flow) if flows.state(flow, r)[step.id]["state"] == "ready"]:
                job = make_job(step, there[0], None, flow)
                job.batch = there
                jobs.append(job)
    begun = []
    try:
        for job in jobs:
            begun.append(job)
            job.mark_done()
        yield [(job.step, records.ref(r)) for job in jobs for r in job.batch]
    except BaseException:
        for job in reversed(begun):
            job.unmark()
        raise


def missing_from_feed(record: dict) -> bool:
    """A sermon put up on Spotify with no entry for it in the show's feed, while the church
    has the feed read (`also_feed`): one posted before the feed was turned on, or before
    the feed had caught up. Its page then has nothing to play its sound from."""
    if copies.posted(record, "spotify") is None or any(m.get("file_url") for m in copies.media(record)):
        return False
    from . import providers

    try:
        spotify, podcast = providers.get("spotify"), providers.get("podcast")
    except Exception:
        return False
    return bool(providers.settings_for(spotify).get("also_feed")) and bool(providers.settings_for(podcast).get("feed"))


def fill_from_feed(sermons: list[dict], show=print) -> int:
    """Read the show's feed once, and add the feed's entry to each sermon on Spotify that
    has none, found by the title it was posted with. Returns how many were added."""
    waiting = [r for r in sermons if missing_from_feed(r)]
    if not waiting:
        return 0
    from . import providers

    podcast = providers.get("podcast")
    way = providers.chosen(podcast, "importing")
    try:
        xml = providers.call(podcast, way, "importing", "list", log=show)
        episodes = tools.module(tools.get("import-podcast")).parse_feed(xml, church_settings()["church"]["timezone"])
    except (SystemExit, Exception) as failed:
        show(f"the show's feed could not be read, so sermons posted to Spotify still have no entry from it: {failed}")
        return 0
    by_title: dict[str, list[dict]] = {}
    for episode in episodes:
        by_title.setdefault(episode["pieces"]["title"].strip().casefold(), []).append(episode)
    added = 0
    for record in waiting:
        names = {str(record.get("title") or ""), str((copies.posted(record, "spotify") or {}).get("title") or "")}
        found = [e for n in names if n.strip() for e in by_title.get(n.strip().casefold(), [])]
        if not found:
            continue
        nearest = min(found, key=lambda e: abs(date.fromisoformat(e["pieces"]["date"]) - date.fromisoformat(record.get("date") or e["pieces"]["date"])))
        with _BOOKS:
            _freshen(record)
            feed = nearest["pieces"]
            shown = next((m for m in copies.media(record, "spotify")), {})  # the same episode, by the show's own feed: the sermon is in it where it is there
            records.put(record, "media", [{**feed["media"][0], **{k: shown[k] for k in ("sermon_bounds",) if k in shown}}], by="tool", tool="import-podcast")
            records.put(record, "posts", feed["posts"], by="tool", tool="import-podcast")
            records.save(record)
        show(f"{records.ref(record)}: its entry in the show's feed was added, so its page plays the sound")
        added += 1
    return added


def _beside(step: flows.Step) -> bool:
    """Whether a step may be done beside others: a program of the kit's that works on this
    machine only. A church's own program may reach outside, and the kit cannot tell."""
    tool = flows.tool_of(step)
    return bool(tool and (tool.kind == "program" or tools.by_design(tool, flows.settings(step))) and tool.contract and tool.contract.single and not contracts.is_custom(tool.name))


def _in_the_way(one: flows.Step, other: flows.Step) -> bool:
    """Whether two steps on one sermon touch the same thing: one hands back a piece the
    other hands back too, or one that shows in what the other makes."""
    hands = lambda s: {*flows.gives(s), *flows.changes(s)}
    shows = lambda s: set(flows.tool_of(s).contract.shows)
    return bool(hands(one) & (hands(other) | shows(other)) or hands(other) & shows(one))


def go(flow: flows.Flow, sermons: list[dict], show=print) -> dict:
    """Do every step that is ready and that code can do, for each sermon, until nothing
    more can run without an agent or a person. Steps that work on this machine only are
    done side by side, as many as `machine.at_once` says; anything that reaches outside is
    done by itself. A step that works on many sermons at once (pushing them, building the
    website) runs once, for all that are ready for it. Returns what is left waiting."""
    ran = failed = 0
    turns: dict[tuple[str, str], int] = {}  # how often each step has been done in this run
    stuck: set[tuple[int, str]] = set()  # (which sermon, step) that did not finish in this run
    elsewhere: set[tuple[int, str]] = set()  # those of them that another run of the kit was doing
    current = list(sermons)
    for record in current:
        flows.note_waiting(flow, record)
    held = {step_id: why for step_id, step in flow.steps.items() if (why := awaiting_trial(step))}
    limit = machine.at_once()
    running: dict[Future, tuple[int, flows.Step]] = {}
    idle: set[int] = set()  # sermons with nothing ready, until something is done for them

    def ready(index: int, together: bool) -> list[flows.Step]:
        with _BOOKS:
            record = current[index] = _reread(current[index])
            where = flows.state(flow, record)
        return [flow.steps[s] for s, w in where.items()
                if w["state"] == "ready" and not w.get("left") and (index, s) not in stuck and s not in held and flows.doer(flow.steps[s]) == "code"
                and (flows.tool_of(flow.steps[s]).contract.scope == "collection") == together]

    def finish(index: int, step: flows.Step, result: dict, named: bool) -> None:
        nonlocal ran, failed
        for note in result["notes"]:
            show(f"  {step.id}: {note}" if named else f"  {note}")
        idle.discard(index)
        if result["state"] != "done":
            stuck.add((index, step.id))
            if result["state"] == "elsewhere":
                elsewhere.add((index, step.id))
            failed += result["state"] in ("failed", "refused")
            return
        if result.get("already"):  # another run did it since this one looked
            return
        ran += 1
        turns[index, step.id] = turns.get((index, step.id), 0) + 1
        if turns[index, step.id] == 3:  # steps that each change what another of them shows
            stuck.add((index, step.id))
            show(f"  {step.id} has now been done three times in this run, because what it works from keeps changing. It is left "
                 "as it is until something else changes. `churchkit check` says which steps keep changing it.")

    def beside(step: flows.Step, record: dict) -> dict:
        with machine.doing(step.id):
            return do(flow, step, record)

    def next_one() -> bool:
        """Begin the next step there is room for, or do it now. False when there is none."""
        for index in range(len(current)):
            if index in idle:
                continue
            mine = [s for i, s in running.values() if i == index]
            steps = [s for s in ready(index, together=False) if s not in mine]
            if not steps and not mine:
                idle.add(index)
            for step in steps:
                side = limit > 1 and _beside(step)
                if running and (not side or any(s.tool == step.tool for _, s in running.values()) or any(_in_the_way(step, s) for s in mine)):
                    continue
                show(f"{records.ref(current[index])}: {flows._label(step)}")
                if side:
                    running[pool.submit(beside, step, copy.deepcopy(current[index]))] = (index, step)
                else:
                    finish(index, step, do(flow, step, current[index]), named=False)
                return True
        return False

    pool = ThreadPoolExecutor(limit)
    while True:
        while len(running) < limit and next_one():
            pass
        if running:
            for future in wait(running, return_when=FIRST_COMPLETED).done:
                index, step = running.pop(future)
                finish(index, step, future.result(), named=True)
            continue
        batches: dict[str, list[int]] = {}
        for index in range(len(current)):
            for step in ready(index, together=True):
                batches.setdefault(step.id, []).append(index)
        if not batches:
            break
        step_id, chosen = next(iter(batches.items()))
        batch = [current[i] for i in chosen]
        idle.clear()
        step = flow.steps[step_id]
        show(f"{batch[0]['id'] if len(batch) == 1 else f'{len(batch)} sermons'}: {flows._label(step)}")
        result = do(flow, step, batch[0], batch=batch)
        for note in result["notes"]:
            show(f"  {note}")
        if result["state"] == "done":
            ran += not result.get("already")
        else:
            stuck.update((i, step_id) for i in chosen)
            if result["state"] == "elsewhere":
                elsewhere.update((i, step_id) for i in chosen)
            failed += result["state"] in ("failed", "refused")
    pool.shutdown()
    for (index, step_id), times in turns.items():
        if times >= 3:
            record = current[index] = _reread(current[index])
            records.jot(record, flow.name, step_id, left=flows.shown(flow, flow.steps[step_id], record))
    waiting: list[tuple[str, str, str]] = []
    for index, record in enumerate(current):
        record = current[index] = _reread(record)
        flows.note_waiting(flow, record)
        for step_id, where in flows.state(flow, record).items():
            if where.get("day"):
                waiting.append((records.ref(record), step_id, where["why"]))
            elif where["state"] in ("ready", "blocked"):
                step = flow.steps[step_id]
                who = "code (it did not finish)" if flows.doer(step) == "code" and where["state"] == "ready" else flows._DOERS[flows.doer(step)]
                if where["state"] == "ready" and (index, step_id) in elsewhere:
                    who = ELSEWHERE
                elif where["state"] == "ready" and step_id in held:
                    who = held[step_id]
                elif where.get("not_yet"):
                    who = f"not yet: {where['not_yet']}"
                elif where.get("left"):
                    who = flows.LEFT
                elif where["state"] == "ready" and step.is_yes:
                    again = flows.asked_again(flow, step, record)
                    who += f"{f'. {again}' if again else ''} (`churchkit next {records.ref(record)}` says what to ask them)"
                waiting.append((records.ref(record), step_id, where["why"] if where["state"] == "blocked" else who))
    return {"ran": ran, "failed": failed, "waiting": waiting, "missed": days.missed(current)}


def _freshen(record: dict) -> None:
    """Make a record in hand what it is on disk now, so that only what a step made is added to it."""
    fresh = _reread(record)
    if fresh is not record:
        record.clear()
        record.update(fresh)
        record.work = fresh.work


def _reread(record: dict) -> dict:
    """The record as it is on disk now. Its id may have changed when it got its title."""
    if records.is_run(record):
        return records.run_of(record["id"].removeprefix(records.RUN_ID)) or record
    if records.path_for(records.ref(record)).exists():
        return records.read(records.ref(record))
    if not records.is_sermon(record):
        return record
    everyone = records.every()
    if other := records.known_as(record["id"], everyone):
        return other
    held = next(iter(records.recordings(record)), {})
    for other in everyone:
        if held.get("original") and any(same_recording(r, held) for r in records.recordings(other)):
            return other
    return record
