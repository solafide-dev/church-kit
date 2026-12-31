"""What every command about a flow answers: where it stands now, what can be done now, and when to look again."""

from __future__ import annotations

from datetime import datetime, timedelta

from . import Refused, clock, files, locks, runs, saving, workers
from .church import Church
from .runs import OVER, View
from .shapes import Broken

SKILL = "Use the skill churchkit-flows."


def wait_lock(church: Church, run: str = "") -> str:
    return str(church.path(f"work/locks/wait-{run or 'all'}"))


def about(church: Church, run: dict) -> dict:
    """The answer about one run."""
    view = View(church, run)
    ref = run.get("record")
    out: dict = {"run": run["id"], "flow": run["flow"], **({"record": ref, "name": church.called(ref)} if ref else {}), "state": run["state"],
                 "do_now": more_there(church, view), "steps": steps(church, view)}
    if run["state"] not in OVER:
        if any(locks.held(church.path(f"work/locks/wait-{w}")) for w in (run["id"], "all")):
            out["another_has_it"] = True
        out["wait"] = ["churchkit", "flow", "wait", run["id"]]
        what = f"flow {run['flow']}" + (f" for {church.called(ref)}" if ref else "")
        out["come_back"] = {"at": come_back(church, [view], out["steps"]),
                            "prompt": f"Go on with ChurchKit's {what}, until it's over. Its run is {run['id']}. {SKILL}"}
    out["watch"] = str(church.path(runs.file_of(church, run)))
    return out


def everything(church: Church) -> dict:
    """The answer about everything that's open, the newest sermon first."""
    held = sorted((r for r in runs.every(church).values() if r["state"] not in OVER), key=lambda r: church.day_of(r.get("record")), reverse=True)
    views, out = [View(church, r) for r in held], {"do_now": [], "open": []}
    for run, view in zip(held, views):
        ref, why = run.get("record"), waits_for(church, view)
        out["open"].append({"run": run["id"], "flow": run["flow"], **({"record": ref, "name": church.called(ref)} if ref else {}), "state": run["state"],
                            **({"why": why} if why else {})})
    for run in runs.every(church).values():
        out["do_now"] += more_there(church, View(church, run))
    if held:
        out["wait"] = ["churchkit", "flow", "wait"]
        out["come_back"] = {"at": come_back(church, views, [s for v in views for s in steps(church, v)]),
                            "prompt": f"Look after everything that ChurchKit has open, until there's nothing left that you can do now. {SKILL}"}
    out["watch"] = str(church.path("data/runs"))
    return out


def steps(church: Church, view: View) -> list[dict]:
    if view.trouble:
        names = [s["name"] for s in view.flow.written["steps"]] if view.flow else list(view.run["steps"])
        return [{"name": n, "who": "code", "state": view.run["steps"].get(n, {}).get("state", "waiting"), "why": view.trouble[:500]} for n in dict.fromkeys(names)]
    out = []
    for step in view.flow.steps.values():
        held, over = view.of(step), view.run["state"] in OVER
        one: dict = {"name": step.name, "who": "code", "state": held["state"]}
        if over and held["state"] == "ready":
            one["state"] = "not-yet"
        if held["state"] == "not-yet" and held.get("needs"):
            one["needs"] = [n.replace("step.", "step.") for n in held["needs"]]
        if held["state"] == "working" and (seen := _worker(church, held)):
            if when := expected(church, seen):
                one["expected"] = when
            if seen["state"] == "waiting":  # it's there, and looks again by itself
                one["state"], one["why"] = "waiting", seen.get("why", "There's nothing there yet")[:500]
        elif held["state"] == "waiting" and held.get("looks_again"):
            one["expected"] = church.local(clock.read(held["looks_again"]))
        why = next((church.known["trouble"][c] for c in held.get("codes", []) if c in church.known.get("trouble", {})), held.get("why"))
        if why and one["state"] in ("working", "waiting", "skipped", "failed"):
            one.setdefault("why", why[:500])
        if one["state"] == "done" and view.only_picked and (old := shows_old(church, view, step)):
            one["why"] = f"It still shows an older {old}. `churchkit flow redo {view.run['id']} --step {step.name}` does it over"
        out.append(one)
    return out


def shows_old(church: Church, view: View, step) -> str | None:
    for ref in filter(None, view.units(step)):
        for f in step.gives:
            source = view.source(ref, f)
            for n, was in source.get("made_from", {}).items():
                if source.get("by") == "tool" and runs.fields.mark(church, view.about(step, ref, n), n, step.tool.id) != was:
                    return n
    return None


def _worker(church: Church, held: dict) -> dict | None:
    for code in held.get("codes", []) if held.get("computer") == church.computer else []:
        try:
            return workers.status(church, code)
        except (Broken, FileNotFoundError):
            return None
    return None


def expected(church: Church, seen: dict) -> str | None:
    """When it should be done, or looks again, if it can tell."""
    if seen.get("looks_again"):
        return church.local(clock.read(seen["looks_again"]))
    if not 0 < seen.get("progress", 0) <= 100:
        return None
    took = clock.read(seen["updated"]) - clock.read(seen["started"])
    return church.local(max(clock.now(), clock.read(seen["started"]) + took * 100 / seen["progress"]))


def waits_for(church: Church, view: View) -> str | None:
    if view.run["state"] == "queued":
        return f"It waits until there's room: {view.run['flow']} can run {church.flow(view.run['flow'])['max_copies']} at a time" if not view.trouble else view.trouble[:500]
    for s in steps(church, view) if view.run["state"] == "waiting" else []:
        if s.get("why") and s["state"] in ("waiting", "failed"):
            return f"{s['name']}: {s['why']}"[:500]
    lacks = [n for s in steps(church, view) for n in s.get("needs", []) if not n.startswith("step.")] if view.run["state"] == "waiting" else []
    return f"Nobody has given {lacks[0]} yet, and no step makes it" if lacks else None


def more_there(church: Church, view: View) -> list[dict]:
    """A run that began without a record takes one new thing. If its step saw more of them, the flow runs again for the next."""
    if view.trouble or view.flow.kind == "church" or view.run["state"] != "finished":
        return []
    newest = max((r["started"]["at"] for r in runs.every(church).values() if r["flow"] == view.run["flow"]), default="")
    if view.run["started"]["at"] != newest:
        return []
    for held in workers.all_of(church):
        step = view.flow.steps.get(held.get("step", ""))
        if held.get("run") != view.run["id"] or held["state"] != "done" or "record" in held or not step or step.begins != view.flow.kind:
            continue
        found = church.read(f"work/workers/{held['worker']}/result.json").get("begins", [])
        left = [one for one in found if one.get("id_there") and not saving.is_here(church, step.begins, step.tool.id, one["id_there"])]
        if left:
            title = left[0]["fields"].get("title", left[0]["id_there"])
            return [{"step": step.name, "instructions": f"There's {len(left)} more that's new, the next one is \"{title}\". Run the flow again for it.",
                     "command": ["churchkit", "flow", "start", view.run["flow"], "--record", "new"]}]
    return []


def come_back(church: Church, views: list[View], shown: list[dict]) -> str:
    """The next moment that takes the agent. If nothing says when, it's a day from now."""
    at = [clock.now() + timedelta(days=1)]
    at += [clock.read(s["expected"]) for s in shown if s["state"] in ("working", "waiting") and "expected" in s and "folder" not in s and not _looks_by_itself(s)]
    for view in views:
        if view.flow and "give_up_after" in view.flow.written and view.run["state"] != "queued":
            at.append(clock.read(view.run["started"]["at"]) + clock.length(view.flow.written["give_up_after"]))
    return church.local(after_night(church, max(min(at), clock.now())))


def _looks_by_itself(step: dict) -> bool:
    return step["who"] == "code" and step["state"] == "waiting" and step.get("by_worker", False)


def after_night(church: Church, moment: datetime) -> datetime:
    """Nobody is woken at night: what would be then is at its end."""
    hours = church.settings.get("quiet_hours", {})
    begins, ends = hours.get("from", "20:00"), hours.get("to", "08:00")
    local = moment.astimezone(church.zone)
    clock_ = f"{local:%H:%M}"
    if not (begins <= clock_ < ends if begins < ends else clock_ >= begins or clock_ < ends):
        return moment
    day = local + timedelta(days=1) if clock_ >= ends else local
    return day.replace(hour=int(ends[:2]), minute=int(ends[3:]), second=0, microsecond=0)


def plain(answer: dict) -> str:
    """The same in plain text, for a person who's driving."""
    out = []
    if "refused" in answer:
        out.append(answer["refused"])
    if "flow" in answer:
        out.append(f"{answer['flow']}" + (f", {answer['name']}" if "name" in answer else "") + f": {answer['state']} (run {answer['run']})")
        for s in answer["steps"]:
            more = s.get("why") or ("needs " + ", ".join(s["needs"]) if s.get("needs") else "")
            out.append(f"  {s['name']}: {s['state']}" + (f", {more}" if more else "") + (f" ({s['expected'][:16].replace('T', ' ')})" if "expected" in s else ""))
    for r in answer.get("open", []):
        out.append(f"{r['flow']}" + (f", {r['name']}" if "name" in r else "") + f": {r['state']} (run {r['run']})" + (f". {r['why']}" if "why" in r else ""))
    if answer.get("open") == []:
        out.append("Nothing is open.")
    for d in answer["do_now"]:
        out.append(f"To do now: {d['instructions']}\n  {' '.join(d['command'])}")
    if "come_back" in answer:
        out.append(f"Look again at {answer['come_back']['at'][:16].replace('T', ' ')}.")
    if answer.get("nothing_new"):
        out.append("There's nothing new.")
    return "\n".join(out)


def refused(why: str) -> dict:
    return {"refused": why[:2000], "do_now": []}


__all__ = ["Refused", "files"]
