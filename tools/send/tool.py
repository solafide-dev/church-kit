"""Send something the kit made to where it is needed, through the place's provider.

This is the church's side: which files are meant, and that they are there. Getting them to
the place is the provider's (`delivery.send`).
"""

from __future__ import annotations

from kit import DIST, contracts, live, records


def files(job) -> list[dict]:
    """What is to be sent: [{"name", "file"}], one for the website (a folder), or one for
    each thing the step is for, with the name it is to have there (`under`), and those it had before (`was`)."""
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
        held = _a_clip(job, record, path) if records.kind_of(record) == "clip" and what == "video" else [{"name": records.called(record), "file": path}]
        found += [{**each, **named(record, what, each["file"].name)} for each in held]
    return found


def named(record: dict, what: str, file: str) -> dict:
    """What a file is called where it is sent: its date and what it is of, and then what it is, as in
    2026-12-27-morning-worship-bulletin.pdf. So nothing of another week takes its place, nor of another service that day.
    It goes by this record alone, so that a new version always has the name that the one before it had."""
    def called(name: str) -> str:
        return file.replace(record["id"], name, 1) if file.startswith(record["id"]) else f"{name}-{file}"

    def whole(name: str) -> str:
        name = f"{record['date']}-{name}" if record.get("date") and not records.ID.fullmatch(name) else name
        # A sermon and its service may have one id. Where both kinds have such a file, the other kind is named in it.
        shared = kind != contracts.SERMON and what in contracts.types()[contracts.SERMON].pieces and kind != "clip"
        return f"{name}-{kind}" if shared else name

    kind = records.kind_of(record)
    return {"under": called(whole(record["id"])), "was": tuple(called(whole(old)) for old in records.ids_before(record)), "of": records.first_known(record)}


def _a_clip(job, record: dict, video) -> list[dict]:
    """A clip as somebody posts it from a phone: its video, its cover, and its words in a text to be
    copied, all under the clip's own name, since a folder may hold many."""
    from kit import clips, copies, days

    if why := clips.may_go(record):
        raise SystemExit(f"Nothing was sent: {why}")
    folder = records.work_folder(record) / "to-send"
    folder.mkdir(parents=True, exist_ok=True)
    name, out = records.called(record), []
    for piece, path in (("video", video), ("cover", records.file_of(record, "cover"))):
        if path is not None:
            named = folder / f"{record['id']}{path.suffix.lower()}"
            named.unlink(missing_ok=True)
            records._bring(path, named)
            out.append({"name": name if piece == "video" else f"{name}: its cover", "file": named})
    words = {place: w for place, w in records.written_words(record).items() if not copies.posted(record, place)}
    if words:
        text = folder / f"{record['id']}.txt"
        when = f"Goes out on {days.said(record[days.PIECE])}\n\n" if record.get(days.PIECE) else ""
        text.write_text(when + "\n\n".join(f"== {place} ==\n\n" + "\n\n".join(filter(None, [w.get("title"), w["words"]])) for place, w in words.items()) + "\n", encoding="utf-8", newline="\n")
        out.append({"name": f"{name}: its words", "file": text})
    elif not copies.posts(record):
        job.log(f"{records.ref(record)} has no words written for a post, so its video goes without any")
    return out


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


def _takes_a_name(job) -> bool:
    """Whether the provider's program takes `under`, `was` and `of`. One of the church's own, from before they were handed over, may not."""
    import inspect

    from kit import providers

    held = inspect.signature(getattr(providers.module(job.provider), providers._fn(job.way.name, "delivery", "send"))).parameters
    return {"under", "was", "of"} <= set(held) or any(p.kind is p.VAR_KEYWORD for p in held.values())


def _send(job, what: str) -> None:
    for each in files(job):
        job.through(what=what, name=each["name"], file=each["file"], **({k: each[k] for k in ("under", "was", "of") if k in each} if _takes_a_name(job) else {}), **({"fewer": True} if job.args.get("fewer") else {}))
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
    return {"instructions": asked, "material": "\n".join(f"- {each['name']}: `{each['file']}`" + (f", to be called `{each['under']}` there" if each.get("under") else "") for each in files(job))}
