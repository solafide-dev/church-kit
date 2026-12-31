"""Running flows: where each step stands, what can run now, and what every command and every worker does before it ends."""

from __future__ import annotations

import copy
from datetime import timedelta

from . import Refused, clock, fields, files, log, saving, tools, workers
from .church import Church
from .flows import Flow, Step
from .shapes import Broken

OVER = ("finished", "stopped", "ended")
HOUR = timedelta(hours=1)
_still: dict = {}  # runs that are over, by path and time of the file, so that a command that waits doesn't read them each second


# The files of the runs -----------------------------------------------------------------------
def file_of(church: Church, run: dict) -> str:
    kind = run["record"].partition("/")[0] if "record" in run else ""
    return f"{'private' if kind and church.stays_here(kind) else 'data'}/runs/{run['id']}.json"


def every(church: Church) -> dict[str, dict]:
    """Every run, by its id. One command reads each file once, and what it changes is changed here too."""
    if "runs" not in church.known:
        out = {}
        for p in sorted([*church.path("data/runs").glob("*.json"), *church.path("private/runs").glob("*.json")]):
            key = (p, p.stat().st_mtime_ns, p.stat().st_size)
            try:
                held = _still.get(key) or church.read(church.shown(p))
            except Broken:
                continue
            if church.problems("run", held) if key not in _still else False:
                continue
            if held["state"] in OVER and not any(True for _ in working(held)):
                _still[key] = copy.deepcopy(held)
            out[p.stem] = held
        church.known["runs"] = out
    return church.known["runs"]


def flow_of(church: Church, name: str) -> Flow:
    if ("flow_of", name) not in church.known:
        church.known["flow_of", name] = Flow(church, name)
    return church.known["flow_of", name]


def one(church: Church, code: str) -> dict:
    if code in every(church):
        return every(church)[code]
    for top in ("data", "private"):
        if church.path(f"{top}/runs/{code}.json").exists():
            raise Refused(f"{top}/runs/{code}.json can't be read. `churchkit check` says what's wrong with it.")
    raise Refused(f"There's no run {code}. `churchkit flow status` lists everything that's open.")


def keep(church: Church, run: dict) -> None:
    run["changed"] = clock.stamp()
    name = file_of(church, run)
    church.write(name, "run", run)
    if name.startswith("private/"):
        church.path(f"data/runs/{run['id']}.json").unlink(missing_ok=True)  # it had no record yet when it began
    every(church)[run["id"]] = run


def working(run: dict):
    """Each step of a run that somebody has, with the record that it's about."""
    for name, held in run["steps"].items():
        for ref, one_ in (held["each"].items() if "each" in held else [(run.get("record"), held)]):
            if one_["state"] == "working":
                yield name, ref, one_


# Where the steps of one run stand ---------------------------------------------------------------
class View:
    """One run, worked out from what's there now. `came_back` says that the agent has come back to it."""

    def __init__(self, church: Church, run: dict, came_back: bool = False):
        self.church, self.run, self.came_back = church, run, came_back
        self.trouble: str | None = None
        self.flow: Flow | None = None
        self.known: dict = {}
        try:
            self.flow = flow_of(church, run["flow"])
            self.flow.must_be_right()
            for ref in filter(None, [run.get("record")]):
                church.record(ref)
        except (Refused, Broken) as err:
            self.trouble = str(err)

    @property
    def only_picked(self) -> bool:
        """After it's finished, only what someone picks is done again."""
        return "finished" in self.run

    def units(self, step: Step) -> list[str | None]:
        """The records that a step works on: the one of the flow, or each one that belongs to it."""
        if step.kind == self.flow.kind:
            return [self.run.get("record")]
        which = (self.run.get("record") or "/").partition("/")[2]
        return [r for r, v in self.church.records(step.kind) if v.get(self.flow.kind) == which]

    def entry(self, step: Step, ref: str | None) -> dict:
        held = self.run["steps"].get(step.name, {})
        return held if step.kind == self.flow.kind else held.get("each", {}).get(ref, {})

    def set(self, step: Step, ref: str | None, entry: dict | None) -> None:
        steps = self.run["steps"]
        if step.kind != self.flow.kind:
            each = steps.get(step.name, {}).get("each", {}) | {ref: entry}
            each = {r: e for r, e in each.items() if e}
            state, _ = whole_state([e["state"] for e in each.values()] or ["waiting"])
            entry = {"state": state, "since": clock.stamp(), "each": each} if each else None
        steps.pop(step.name, None) if entry is None else steps.update({step.name: entry})
        self.known.clear()

    def about(self, step: Step, ref: str | None, name: str) -> str | None:
        """The record that a field in a step is about: its own, or the flow's."""
        return ref if name.partition(".")[0] == step.kind else self.run.get("record")

    # What it made ------------------------------------------------------------------------------
    def is_made(self, step: Step, ref: str | None, entry: dict) -> bool:
        """Whether everything it always makes is there, or it did its work and nothing that counts has changed."""
        if "looks_again" in entry or entry.get("state") == "waiting":  # begun already: only something newer than before will do
            return bool(step.gives) and all(self.version(ref, f) > entry.get("made", {}).get(f, 0) and self.stands(step, ref, f) for f in step.gives)
        if step.gives and self.flow.kind != "church" and ref:
            return all(self.stands(step, ref, f) for f in step.gives)
        if entry.get("state") == "done":
            return all(self.stands(step, ref, f) for f in step.gives) and not self.changed(entry, ref, step)
        looked = [f for f in step.may_give if self.source(ref, f).get("tool") == step.tool.name]
        if step.may_give and looked and not (step.changes or step.adds or step.begins) and self.flow.kind != "church":
            return not any(fields.out_of_date(self.church, ref, f.partition(".")[2]) for f in looked) \
                and all(f in looked or fields.value(self.church, ref, f) is not None for f in step.may_give)
        return False

    def stands(self, step: Step, ref: str | None, name: str) -> bool:
        why = fields.lacks(self.church, ref, name, for_its_maker=True)
        return why is None or why == fields.NO_FILE and fields.only_here(self.church, name) and self.entry(step, ref).get("state") == "done" and not self.is_wanted(step, ref)

    def source(self, ref: str | None, name: str) -> dict:
        home = "church/church" if name.startswith("church.") else ref
        return self.church.record(home).get("sources", {}).get(name.partition(".")[2], {}) if home else {}

    def version(self, ref: str | None, name: str) -> int:
        return self.source(ref, name).get("version", 0)

    def changed(self, entry: dict, ref: str | None, step: Step) -> bool:
        return any(fields.mark(self.church, self.about(step, ref, n), n, step.tool.id) != was for n, was in entry.get("made_from", {}).items())

    def is_wanted(self, step: Step, ref: str | None) -> bool:
        """Whether something that's left to do needs what this step makes. If no step ever does, it's made for its own sake."""
        if not step.gives or not all(fields.only_here(self.church, f) for f in step.gives):
            return True
        after = [s for s in self.flow.steps.values() if s is not step and (set(step.gives) & set(s.works_from) or step.name in s.after)]
        return not after or any(self.state(s, r)["state"] not in ("done", "skipped") for s in after for r in (self.units(s) if s.kind != step.kind else [ref]))

    # Where it stands ----------------------------------------------------------------------------
    def state(self, step: Step, ref: str | None) -> dict:
        key = (step.name, ref)
        if key not in self.known:
            self.known[key] = {"state": "not-yet", "needs": [], "why": ""}  # while it's being worked out
            self.known[key] = self._state(step, ref)
        return self.known[key]

    def _state(self, step: Step, ref: str | None) -> dict:
        try:
            return self._from_what_is_there(step, ref, self.entry(step, ref))
        except Broken as err:
            return {"state": "waiting", "why": str(err)}

    def _from_what_is_there(self, step: Step, ref: str | None, entry: dict) -> dict:
        saved = entry.get("state")
        if saved in ("working", "outbox") or self.only_picked and saved in ("done", "skipped"):
            return entry
        if saved == "failed" and not self.changed(entry, ref, step):
            return entry
        if saved == "waiting" and entry.get("codes"):
            return entry  # somebody has to answer
        if ref is None and self.flow.kind != "church":
            first = [s for s in self.flow.steps.values() if s.begins == self.flow.kind]
            if step not in first and any(self.entry(s, None).get("state") == "done" for s in first):
                return {"state": "skipped", "why": "There was nothing new"}
            if saved == "done":
                return entry
        if self.is_made(step, ref, entry):
            return {"state": "done"}
        if self.only_picked and saved is None:
            return {"state": "skipped", "why": "It came after the flow was finished"}
        if saved != "waiting" and not self.is_wanted(step, ref):
            return {"state": "skipped", "why": "Nothing that's left to do needs it"}
        if missing := self.missing(step, ref):
            return {"state": "not-yet", "needs": missing}
        if saved == "waiting":
            if "looks_again" in entry and clock.read(entry["looks_again"]) > clock.now():
                return entry
            if "looks_again" not in entry and not self.came_back:
                return entry
        if other := self.somebody_else(step, ref):
            return {"state": "waiting", "why": other}
        doing = tools.doing(self.church, step.tool.id)
        if doing["state"] == "off":
            return {"state": "waiting", "why": f"{step.tool.id} is turned off"}
        if doing["state"] == "broken" and (due := clock.read(doing["last_check"]) + HOUR) > clock.now():
            return {"state": "waiting", "why": doing.get("why", f"{step.tool.id} isn't working"), "looks_again": clock.stamp(due)}
        if gone := step.tool.missing():
            how = next(i.get("how", "") for i in step.tool.offer["installed"] if i["name"] == gone[0])
            return {"state": "waiting", "why": f"{gone[0]} isn't on this computer" + (f". To get it: {how}" if how else "")}
        return {"state": "ready"}

    def missing(self, step: Step, ref: str | None) -> list[str]:
        """What a step still waits for: fields that aren't there, steps that aren't done, and steps that change what it works from."""
        out = [f for f in [*step.needs, *step.requires] if fields.lacks(self.church, self.about(step, ref, f), f)]
        for name in step.after:
            if self.of(self.flow.steps[name], ref if self.flow.steps[name].kind == step.kind else None)["state"] not in ("done", "skipped"):
                out.append(f"step.{name}")
        for other, _ in self.flow.changers(step):
            if self.of(other, ref if other.kind == step.kind else None)["state"] not in ("done", "skipped"):
                out.append(f"step.{other.name}")
        if ref is None and step.begins != step.kind and self.flow.kind != "church":
            out = out or [f"step.{s.name}" for s in self.flow.steps.values() if s.begins == self.flow.kind][:1]
        return list(dict.fromkeys(out))

    def somebody_else(self, step: Step, ref: str | None) -> str | None:
        """The same field is never made twice at the same time, whichever flow it's for."""
        mine = {*step.gives, *step.changes}
        if ref is None and any(True for _ in working(self.run)):
            return "Another step is bringing something in"
        for run in every(self.church).values():
            for name, about, held in working(run):
                if about == ref and ref and (run["id"], name) != (self.run["id"], step.name) and mine & self._makes(run, name):
                    return f"The flow {run['flow']} is making the same thing right now" if run["id"] != self.run["id"] else f"The step {name} has it right now"
        return None

    def _makes(self, run: dict, name: str) -> set[str]:
        try:
            flow = self.flow if run["flow"] == self.flow.name else flow_of(self.church, run["flow"])
        except (Refused, Broken):
            return set()
        return {*flow.steps[name].gives, *flow.steps[name].changes} if name in flow.steps else set()

    def of(self, step: Step, ref: str | None = None) -> dict:
        """A step as a whole, or for one record if there's one."""
        units = [ref] if ref else self.units(step)
        states = [self.state(step, r) for r in units]
        if step.kind != self.flow.kind and not ref:
            first = [s.name for s in self.flow.steps.values() if s.begins == step.kind and self.of(s)["state"] not in ("done", "skipped")]
            if first and all(s["state"] in ("done", "skipped") for s in states):
                return {"state": "not-yet", "needs": [f"step.{n}" for n in first]}
            if not states:
                return {"state": "skipped", "why": f"There's no {step.kind} here that belongs to it"}
        return states[whole_state([s["state"] for s in states])[1]]


def whole_state(states: list[str]) -> tuple[str, int]:
    """Where a step stands that works on several, and which of them says so. It's done when each one is."""
    order = ("working", "ready", "waiting", "outbox", "failed", "not-yet", "done", "skipped")
    state = min(states, key=order.index)
    return state, states.index(state)


# What every command does, and every worker at its end ----------------------------------------------
def look_after(church: Church, came_back: set[str] | None = None, me: str = "") -> None:
    """Catches up with what happened, ends what's over, and starts every step that can run now. Whoever calls it has the church's lock."""
    for held in workers.all_of(church):
        if not held.get("saved"):
            catch_up(church, held, me)
    for run in list(every(church).values()):
        if run["state"] in ("running", "waiting"):
            _by_hand(church, run)
            _end_in_time(church, run)
    _check_again(church)
    while _go_on(church, came_back or set()):
        came_back = set()
    workers.clean_up(church)


def catch_up(church: Church, held: dict, me: str) -> None:
    """Takes in what a worker left. One that's still there is left alone, unless it's stuck."""
    code = held["worker"]
    if code != me and workers.is_live(church, code):
        if not workers.is_stuck(church, held):
            return
        workers.end(church, code)
    if code != me and (held := workers.write_stopped(church, held)) is None:
        return
    if held["state"] not in ("working", "waiting") and not held.get("saved"):
        saving.take_in(church, held)


def _by_hand(church: Church, run: dict) -> None:
    try:
        view = View(church, run)
        for ref in {run.get("record"), *(r for s in (view.flow.steps.values() if view.flow else ()) if not view.trouble for r in view.units(s))} - {None}:
            fields.by_hand(church, ref)
    except Broken:
        pass  # its steps wait, and say why


def _end_in_time(church: Church, run: dict) -> None:
    try:
        flow = church.flow(run["flow"])
    except (Refused, Broken):
        return
    if "give_up_after" in flow and "finished" not in run and clock.read(run["started"]["at"]) + clock.length(flow["give_up_after"]) <= clock.now():
        end(church, run, "ended", "Its time was up", why="time")


def _check_again(church: Church) -> None:
    """What waits for a provider that's broken: its check is done again, once an hour at most."""
    due = set()
    for run in every(church).values():
        view = View(church, run) if run["state"] in ("running", "waiting") else None
        for step in view.flow.steps.values() if view and not view.trouble else ():
            doing = tools.doing(church, step.tool.id)
            if doing["state"] == "broken" and clock.read(doing["last_check"]) + HOUR <= clock.now() and any(
                    view.entry(step, r).get("state") != "done" for r in view.units(step)):
                due.add(step.tool.id)
    if due:
        tools.check(church, sorted(due))


def _go_on(church: Church, came_back: set[str]) -> bool:
    """One round: settles what's done, and starts what there's room for. True if there's more to settle."""
    _make_room(church)
    can, again = [], False
    for run in list(every(church).values()):
        if run["state"] not in ("running", "waiting"):
            continue
        view = View(church, run, run["id"] in came_back or "*" in came_back)
        if view.trouble:
            _set_state(church, run, "running" if any(True for _ in working(run)) else "waiting")
            continue
        settle(church, view)
        again |= run["state"] == "finished"
        for n, step in enumerate(view.flow.steps.values()):
            can += [(church.day_of(run.get("record")), -n, run["id"], view, step, r) for r in view.units(step) if view.state(step, r)["state"] == "ready"]
    busy = [h for h in workers.all_of(church) if h["state"] == "working" and not h.get("saved") and workers.is_live(church, h["worker"])]
    room, heavy = workers.at_once(church) - len(busy), any(_heavy(church, h["tool"]) for h in busy)
    for _, _, _, view, step, ref in sorted(can, key=lambda c: c[:3], reverse=True):  # the newest sermon first, and in it the order of the list
        if room <= 0:
            break
        if heavy and step.tool.offer.get("heavy"):
            continue
        view.known.clear()
        if view.state(step, ref)["state"] == "ready":
            begin(church, view, step, ref)
            room, heavy = room - 1, heavy or step.tool.offer.get("heavy", False)
    return again


def _heavy(church: Church, tool: str) -> bool:
    try:
        return tools.Tool(church, tool).offer.get("heavy", False)
    except (Refused, Broken):
        return False


def settle(church: Church, view: View) -> None:
    """Writes down which steps are done, which won't be, and which have to be done over. Then where the run stands."""
    run, before = view.run, copy.deepcopy(view.run)
    if view.flow.written and run["flow_print"] != (now := files.mark(view.flow.written)):
        run["flow_print"] = now
        run["steps"] = {n: held for n, held in run["steps"].items() if n in view.flow.steps or held["state"] == "working"}
    for step in view.flow.steps.values():
        for ref in view.units(step):
            entry, now = view.entry(step, ref), view.state(step, ref)
            if now["state"] in ("done", "skipped") and entry.get("state") != now["state"]:
                view.set(step, ref, {"state": now["state"], "since": clock.stamp(), **({"why": now["why"]} if now.get("why") else {})})
            elif entry.get("state") in ("done", "skipped", "failed") and now["state"] in ("ready", "not-yet", "waiting") and entry is not now:
                view.set(step, ref, None)
    states = [view.of(s)["state"] for s in view.flow.steps.values()]
    states += ["working" for n, _, _ in working(run) if n not in view.flow.steps]
    state = "finished" if set(states) <= {"done", "skipped"} else "running" if {"working", "ready"} & set(states) else "waiting"
    if state == "finished":
        run["finished"] = clock.stamp()
        _tell(church, run, "finished")
    if run != before or state != run["state"]:
        run["state"] = state
        keep(church, run)


def _tell(church: Church, run: dict, what: str, who: str = "churchkit", words: str | None = None) -> None:
    """The line in the log about a run. If the last one says it already, the computer stopped right after it."""
    if log.last(church, f"flow/{run['flow']}", run["id"]) != what:
        log.add(church, f"flow/{run['flow']}", what, who, run=run["id"], words=words)


def _set_state(church: Church, run: dict, state: str) -> None:
    if run["state"] != state:
        run["state"] = state
        keep(church, run)


def begin(church: Church, view: View, step: Step, ref: str | None) -> None:
    """Gives a step to a new worker. It's written down before anything begins, so nobody else takes it."""
    entry, code = view.entry(step, ref), church.new_code()
    tries = entry.get("tries", 0) + 1 if entry.get("state") == "waiting" else 1
    workers.write_down(church, view.run, step, ref, code, tries)
    outputs = [*step.gives, *step.may_give, *step.changes, *step.adds]
    from_ = {n: fields.mark(church, view.about(step, ref, n), n, step.tool.id) for n in dict.fromkeys([*step.works_from, *step.remade_with])}
    view.set(step, ref, {"state": "working", "since": clock.stamp(), "tries": tries, "codes": [code], "computer": church.computer,
                         "made": {f: v for f in outputs if (v := view.version(ref, f))}, "made_from": from_})
    view.run["state"] = "running"
    keep(church, view.run)
    workers.launch(church, code)


# Starting, stopping, doing over ------------------------------------------------------------------------
def counts(run: dict) -> bool:
    """Whether a run takes one of the places in `max_copies`."""
    return run["state"] in ("running", "waiting") and "finished" not in run


def _begin_now(church: Church, run: dict) -> None:
    _tell(church, run, "started", run["started"]["by"])
    run["state"], run["started"] = "running", {**run["started"], "at": clock.stamp()}
    keep(church, run)


def _make_room(church: Church) -> None:
    """Runs that wait in line go on when there's room, the newest sermon first."""
    queued = sorted((r for r in every(church).values() if r["state"] == "queued"), key=lambda r: church.day_of(r.get("record")), reverse=True)
    for run in queued:
        try:
            most = church.flow(run["flow"])["max_copies"]
        except (Refused, Broken):
            continue
        if sum(counts(r) for r in every(church).values() if r["flow"] == run["flow"]) < most:
            _begin_now(church, run)


def end(church: Church, run: dict, state: str, words: str, who: str = "churchkit", why: str = "", by: str = "") -> None:
    """Ends a run that isn't finished. What's being made at that moment is still finished and saved."""
    _tell(church, run, state, who, words)
    run["state"] = state
    if state == "ended":
        run["ended"] = {"at": clock.stamp(), "why": why, **({"by": by} if by else {})}
    keep(church, run)


def start(church: Church, name: str, ref: str | None, who: str, replace_oldest: bool = False) -> dict:
    """Starts a flow on a record, or goes on with the run that's there. `ref` is None if its first step has to bring one."""
    flow = Flow(church, name)
    flow.must_be_right()
    if ref is None and not any(s.begins == flow.kind and not s.needs for s in flow.steps.values()):
        raise Refused(f"No step of {name} brings in a new {flow.kind}, so say what it is: `--record new` takes fields, like --date 2026-03-08 --title \"The Good Shepherd\".")
    runs = [r for r in every(church).values() if r["flow"] == name]
    run = next((r for r in runs if flow.kind != "church" and r.get("record") == ref and (ref or r["state"] not in OVER)), None)
    if run and run["state"] in ("running", "waiting"):
        return run
    if not run or run["state"] != "queued":
        old = run or {"id": church.new_code(), "steps": {}}
        run = {"id": old["id"], "flow": name, "flow_print": files.mark(flow.written), **({"record": ref} if ref else {}), "state": "queued",
               "started": {"at": clock.stamp(), "by": who}, "changed": clock.stamp(), "steps": old["steps"], **({"notes": old["notes"]} if "notes" in old else {})}
        keep(church, run)  # it's in line from here on, so nothing is lost if the computer stops before the others have ended
    others = sorted((r for r in runs if counts(r) and r is not run), key=lambda r: r["started"]["at"])
    earlier = ref is not None and all(church.day_of(ref) < church.day_of(r.get("record")) for r in others)
    if replace_oldest or flow.written["when_full"] == "replace" and not earlier:
        for old in others[:max(0, len(others) - flow.written["max_copies"] + 1)]:
            end(church, old, "ended", "A newer one took its place", why="replaced", by=run["id"])
        _begin_now(church, run)
    else:
        _make_room(church)
    tools.check(church, [s.tool.id for s in flow.steps.values()])
    return run


def redo(church: Church, run: dict, name: str, reason: str, who: str) -> None:
    """Does a step over, when nobody wants it different."""
    view = View(church, run)
    if view.trouble:
        raise Refused(view.trouble)
    if name not in view.flow.steps:
        raise Refused(f"The flow {run['flow']} has no step {name}. It has: {', '.join(view.flow.steps)}.")
    if run["state"] in ("queued", "stopped", "ended"):
        raise Refused(f"The run {run['id']} is {run['state']}, so nothing of it is done now. `churchkit flow start {run['flow']} --record {run.get('record', 'new')}` goes on with it.")
    step = view.flow.steps[name]
    units = view.units(step)
    if any(view.entry(step, r).get("state") == "working" for r in units):
        raise Refused(f"The step {name} is being done right now. Its result will be new anyway.")
    given = [f for r in units for f in step.gives if view.source(r, f).get("by") == "person"]
    if given:
        raise Refused(f"A person gave {given[0]}, and no tool replaces that. After `churchkit record unset`, the step makes it.")
    for ref in units:
        if (missing := view.missing(step, ref)):
            raise Refused(f"The step {name} can't be done over now: {', '.join(missing)} isn't there.")
    log.add(church, run.get("record", f"flow/{run['flow']}"), "noted", who, run=run["id"], words=f"The step {name} is done over: {reason}")
    for ref in units:
        for f in step.gives:
            if view.source(ref, f).get("by") == "hand":
                fields.give(church, ref, f, None, who)
        made = {f: v for f in [*step.gives, *step.may_give, *step.changes, *step.adds] if (v := view.version(ref, f))}
        view.set(step, ref, {"state": "waiting", "since": clock.stamp(), "looks_again": clock.stamp(), "made": made, "why": f"Someone wants it done over: {reason}"[:500]})
    run["state"] = "running"
    keep(church, run)
