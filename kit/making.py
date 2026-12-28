"""Make and send, by hand: `uv run kit make website`, `uv run kit send website`.

Make reads the church's data and gives files, and never changes what it read. Send takes
what was made to a place. Both are tools, and steps in a flow like any other; these two
commands run the same tools outside a flow.
"""

from __future__ import annotations

import os
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path

from . import CUSTOM_PREFIX, contracts, flows, records, runner, tools

WEBSITE = "make-website"


def makers() -> dict[str, tools.Tool]:
    """Every tool that makes something, by what it is called on the command line."""
    out = {}
    for name, tool in tools.every().items():
        plain = name.removeprefix(CUSTOM_PREFIX)
        if plain.startswith("make-"):
            out.setdefault(plain.removeprefix("make-") if not tool.custom else CUSTOM_PREFIX + plain.removeprefix("make-"), tool)
    return out


def _maker(what: str) -> tools.Tool:
    found = makers()
    tool = found.get(what) or found.get(CUSTOM_PREFIX + what)
    if tool is None:
        raise SystemExit(f"There is no tool that makes {what!r}. What can be made: {', '.join(found)}.")
    return tool


def _ready(tool: tools.Tool, values: dict) -> None:
    if tool.problems or tool.contract is None:
        raise SystemExit("\n".join(tool.problems or [f"{tool.name} has no task"]))
    wrong = tools.settings_problems(tool, tools.config(tool.name), f"config/{tool.name}.toml")
    if wrong or (wrong := tools.lacking(tool, values)):
        raise SystemExit("\n".join(wrong))


def make(what: str, args: dict) -> None:
    """Make something from everything the church has: the website, or something of its own."""
    if what == "website" and os.environ.get("GITHUB_ACTIONS"):  # there it is served as soon as it is made
        from . import agreed

        if stopped := agreed.stops(None, flows.Step(id="website", tool="make-website")):
            raise SystemExit(f"Nothing was made. {stopped}")
    tool = _maker(what)
    _ready(tool, {})
    if tool.kind != "program" and not tools.by_design(tool, tools.settings_for(tool)):
        raise SystemExit(f"{tool.name} is not a program, so it is done as a step of a flow.")
    job = runner.make_job(flows.Step(id=tool.name, tool=tool.name), None, args)
    job.in_flow, job.batch = False, records.every(on=tool.contract.on)
    tools.module(tool).run_all(job)


def example(what: str, which: str = "full") -> None:
    """Make it from something made up, to look at while its design is changed."""
    from .settings import settings

    tool = _maker(what)
    try:
        module = tools.module(tool) if tool.kind == "program" or tool.item else None
    except ImportError:  # its code needs something that is not installed here, and its set-up says what
        _ready(tool, tools.settings_for(tool))
        raise
    if not hasattr(module, "example"):
        raise SystemExit(f"{tool.name} has no example to make. A bulletin has: uv run kit make bulletin --example")
    values = tools.settings_for(tool)
    _ready(tool, values)
    made = module.example(values, settings(), which, lambda line: print(f"  {line}"))
    print("Look at:\n" + "\n".join(f"  {path}" for path in made))


def one_at_a_time(what: str) -> bool:
    """Whether it is made for one sermon, or one of another type, at a time."""
    contract = _maker(what).contract
    return bool(contract and contract.single)


def send(what: str, to: str, record: dict | None, way: str = "", fewer: bool = False, build: bool = True) -> None:
    """Send what was made to a place, now."""
    from . import providers

    tool = tools.get("send")
    if not to:
        to = str(tools.config("send").get("to") or "") or ("github-pages" if what == "website" else "")
    if not to:
        able = ", ".join(p.name for p in providers.offering("delivery", "send"))
        raise SystemExit(f"Say where: uv run kit send {what} ... --to PLACE. The places: {able}.")
    values = {"what": what, "to": to}
    from . import agreed

    also = [flows.Step(id="website", tool="make-website")] if what == "website" else []
    if stopped := next(filter(None, (agreed.stops(None, s) for s in (flows.Step(id="send", tool="send", settings=values), *also))), ""):
        raise SystemExit(f"Nothing was sent. {stopped}")
    if wrong := tools.provider_problems(tool, values, "--to"):
        raise SystemExit("\n".join(wrong))
    if what != "website" and record is None:
        raise SystemExit(f"Say whose: uv run kit send {what} SERMON --to {to} (or service/..., for an order of service).")
    job = runner.make_job(flows.Step(id="send", tool="send", settings=values), record)
    job.in_flow, job.args = False, {"fewer": fewer, "build": build}
    if way:
        job.way = job.provider.way(way)
        if job.way is None or not job.way.serves("delivery"):
            raise SystemExit(f"{job.provider.title} has no way {way!r}. Its ways in: "
                             f"{', '.join(w.name for w in providers.ways_for(job.provider, 'delivery'))}.")
    if job.way is None and (alone := providers.by_itself(job.provider)[1]):
        raise SystemExit(f"Nothing was sent. {alone}\nTo send it from this machine all the same, say how this machine gets in: `uv run kit send {what} --way git-push` where it is signed in to "
                         "GitHub, or `--way token` where it has a token for that repository. For a church whose agent is to send it each time, write `made_by = \"agent\"` in config/make-website.toml.")
    if lacking := providers.lacking(job.provider, job.way, "delivery", "delivery.send"):
        raise SystemExit("\n".join(lacking))
    if job.way.kind == "program":
        try:
            tools.module(tool).run_all(job)
        except runner.WayFailed as failure:
            raise SystemExit(str(failure)) from None
        return
    asked = runner.prepare(job)
    print(f"# Send what was made\n\n{asked['instructions'].strip()}\n\n## The material\n\n{asked['material']}")


@contextmanager
def put_aside(folder: Path):
    """What is in this folder, out of the way for a time, and back as it was."""
    from . import WORK

    (WORK / "_kit").mkdir(parents=True, exist_ok=True)
    aside = Path(tempfile.mkdtemp(prefix="aside-", dir=WORK / "_kit"))
    for path in list(folder.iterdir()):
        shutil.move(path, aside / path.name)
    try:
        yield
    finally:
        for path in list(folder.iterdir()):
            shutil.rmtree(path) if path.is_dir() else path.unlink()
        for path in list(aside.iterdir()):
            shutil.move(path, folder / path.name)
        aside.rmdir()


def have_it_built(log) -> None:
    """After the website was sent: have the church's own website built again, where the sermon
    pages are in it and it does not have these yet. It is asked what it has, so a build that could
    not be started is tried again the next time, though nothing new was sent by then. Whatever leaves
    a sermon up that is not to be shown ends as a failure, since a run that went well is read by nobody."""
    from . import DIST, live

    own = live.in_the_churchs_own()
    if own:
        _built(own, log)
    still = []
    for url in live.left(DIST):
        has, held, _ = live.has_pages(url)
        if has is None:
            log(f"the sermon pages were at {url} in the church's own website, and are not to be there any more. Whether they still are could not be asked: look")
        elif has:
            still.append(url + (f" (among them, not to be shown any more: {_names(up)})" if (up := live.still_up(held)) else ""))
    if still:
        raise SystemExit(f"The website was sent. But the sermon pages are STILL UP in the church's own website, where they are not to be any more: {'; '.join(still)}. The kit no longer makes pages for "
                         "that place, so what is there stays as it is, also when a sermon is taken down. Take them out of that website and build it "
                         "(tools/make-website/docs/inside.md, \"Back to before\"). This is said each time until they are gone.")


def _names(titles: list[str]) -> str:
    return ", ".join(titles[:10]) + (f" and {len(titles) - 10} more" if len(titles) > 10 else "")


def _built(own: str, log) -> None:
    from . import DIST, live, providers

    has, held, why = live.has_pages(own)
    if held and held.get("inside") == live.pages_made(DIST):
        kept, unasked = live.not_taken_down(own)
        silent = (f"Of the sermons taken down, {len(unasked)} could not be asked about there, and may still be up: {_names(unasked)}. `uv run kit show SERMON` asks again" if unasked else "")
        if kept:
            raise SystemExit(f"The website was sent. But STILL UP in the church's own website ({own}), though not to be shown any more: {_names(kept)}. {live.KEPT}." + (f" {silent}." if silent else ""))
        if silent:
            log(silent)
        log(f"the church's own website has these pages already ({own})")
        return
    up = live.still_up(held)
    until = f" STILL UP THERE until it is built, though not to be shown any more: {_names(up)}." if up else ""
    if has is False:
        until = f" There are no sermon pages there now ({why})."
    elif held is None:  # what is there is not known, and a sermon taken down may be among it
        until = f" What it has now could not be asked ({why}). A sermon that was taken down may still be up there: look at {own}."
    provider = providers.get("church-website")
    way = providers.chosen(provider, "building")
    if not providers.config(provider.name).get("way"):
        nobody = (f"NOBODY STARTS A BUILD of the church's own website, which takes these pages in when it is next built.{until} "
                  "docs/inside.md of the website's guides (tools/make-website/) says how the kit can start it")
        if up:
            raise SystemExit(f"The website was sent. But {nobody}. Until then, build that website by hand.")
        log(nobody)
        return
    failed = f"The pages were sent, but no build of the church's own website was started, so {own} stays as it is.{until}\nWhat stopped it: "
    after = "\nPut that right and send the website again (where GitHub sends it: Actions, \"Make the website and send it\", Run workflow), or build the church's own website by hand."
    if way is None or (lacking := providers.lacking(provider, way, "building", "building.start")):
        raise SystemExit(failed + ("config/church-website.toml names no way there is" if way is None else " ".join(lacking)) + after)
    try:
        providers.call(provider, way, "building", "start", log=log)
    except SystemExit as failure:
        raise SystemExit(f"{failed}{failure}{after}") from None
    except Exception as failure:  # its own words may have a key or an address in them
        raise SystemExit(f"{failed}something that was not expected ({type(failure).__name__}){after}") from None
    if until:
        log(until.strip())


def the_website_is_made() -> str:
    """After a save: what happens to the website now, in a line. Nothing when there is none."""
    values = tools.settings_for(tools.get(WEBSITE))
    if not values.get("url") or values["url"] == "https://sermons.example.org":
        return ""
    if values.get("made_by") == "agent":
        return "Saved. That is not live yet: `uv run kit make website`, then `uv run kit send website` (steps in a flow do the same)."
    return ("Saved. GitHub now makes the website, if what was saved shows on it, and it is live some minutes later. "
            "`uv run kit show SERMON` says when.")


def used_by(flow: flows.Flow) -> list[flows.Step]:
    """The steps of a flow that send the website."""
    return [s for s in flow.steps.values() if (t := flows.tool_of(s)) and t.contract and t.contract.name == "send-what-was-made"
            and flows.settings(s).get("what") == "website"]
