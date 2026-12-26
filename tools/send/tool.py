"""Send something the kit made to where it is needed, through the place's provider.

This is the church's side: which files are meant, and that they are there. Getting them to
the place is the provider's (`delivery.send`).
"""

from __future__ import annotations

from kit import DIST, contracts, live, records


def files(job) -> list[dict]:
    """What is to be sent: [{"name", "file"}], one for the website (a folder), or one for
    each thing the step is for."""
    what = str(job.settings.get("what") or "")
    if what == "website":
        wrong = live.unfit(DIST)
        if wrong:
            raise SystemExit(wrong)
        if different := live.stale(DIST):  # a sermon may have been hidden since, or a yes taken back
            from kit import making

            others = live.stale(DIST, but=[r["id"] for r in job.batch])  # these are on it by the yes that was just given
            job.log(f"the website was made again first, since something changed after it was made ({different})")
            making.make("website", {})
            seen_as_it_is(job, others)
        return [{"name": "the website", "file": DIST}]
    piece = contracts.pieces().get(what)
    if piece is None or piece.kept not in ("work", "file"):
        kinds = ", ".join(p.name for p in contracts.pieces().values() if p.kept in ("work", "file"))
        raise SystemExit(f"'what' is {what!r}. It is \"website\", or a piece that is a file: {kinds}.")
    found = []
    for record in job.batch:
        path = records.file_of(record, what)
        if path is None:
            raise SystemExit(f"{records.ref(record)} has no {piece.title.lower()} on this machine. Make it first, or send it from the machine that made it.")
        found.append({"name": records.called(record), "file": path})
    return found


def seen_as_it_is(job, different: str) -> None:
    """Where somebody said yes to the website that was made, what goes is what they saw, and
    the sermons they said yes to. If anything else in it is different, nothing goes until they
    have seen this one."""
    from kit import flows, progress, records, runner

    pauses = flows.looked_at(job.flow, job.flow.steps[job.step]) if job.in_flow and job.flow and job.step in job.flow.steps else []
    if not pauses:
        return
    with records.BOOKS:
        for record in job.batch:
            runner._freshen(record)
            for pause, made in pauses:
                if different:
                    progress.step(record, job.flow.name, made.id)["told"] = [f"The website was made again after the last yes: {different}."]
                elif "website" in (showed := progress.step(record, job.flow.name, pause.id).get("showed") or {}):
                    showed["website"] = live.made()
            records.save(record)
    if different:
        raise runner.NotYet(f"the website is not the one that was said yes to ({different}). It was made again, and '{pauses[0][0].id}' asks about it anew")


def run_all(job) -> dict:
    what = job.settings["what"]
    try:
        _send(job, what)
    except live.TooEarly as early:
        instead_of_moving(job, str(early))
    return {}


def _send(job, what: str) -> None:
    for each in files(job):
        job.through(what=what, name=each["name"], file=each["file"], **({"fewer": True} if job.args.get("fewer") else {}))
    if what == "website" and job.args.get("build", True):
        from kit import making

        making.have_it_built(job.log)


def instead_of_moving(job, why: str) -> None:
    """The old address is not to lead on yet. The website goes out as it was before the move, so
    that nothing waits, a sermon taken down least of all; and the run fails, for somebody to hear why.
    The one that was made, and that somebody may have said yes to, is put back afterwards."""
    from kit import making

    job.log("the old address does not lead on yet, so the website is made and sent as it is before the move")
    with making.put_aside(DIST):
        try:
            making.make("website", {"moved": False})
            job.through(what="website", name="the website", file=DIST, **({"fewer": True} if job.args.get("fewer") else {}))
        except SystemExit as stop:
            raise SystemExit(f"{why}\nAnd the website as it is before the move was not sent either: {stop}") from None
        why = f"The website was sent as it is before the move, with what is new and without what was taken down. BUT THE SERMONS HAVE NOT MOVED: {why}"
        try:
            if job.args.get("build", True):
                making.have_it_built(job.log)
        except SystemExit as stop:
            why += f"\nAnd: {stop}"
    raise SystemExit(why)


def prepare(job) -> dict:
    """The job for an agent, where the way in to the place is its own."""
    from string import Template

    from kit import tools

    asked = Template(tools.prompt(job.tool)).safe_substitute({k: v for k, v in job.settings.items()})
    return {"instructions": asked, "material": "\n".join(f"- {each['name']}: `{each['file']}`" for each in files(job))}
