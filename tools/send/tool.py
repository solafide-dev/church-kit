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
        if live.stale(DIST):  # a sermon may have been hidden since, or a yes taken back
            from kit import making

            job.log("the church's data has changed since the website was made, so it is made again first")
            making.make("website", {})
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


def run_all(job) -> dict:
    what = job.settings["what"]
    for each in files(job):
        job.through(what=what, name=each["name"], file=each["file"], fewer=job.args.get("fewer", False))
    return {}


def prepare(job) -> dict:
    """The job for an agent, where the way in to the place is its own."""
    from string import Template

    from kit import tools

    asked = Template(tools.prompt(job.tool)).safe_substitute({k: v for k, v in job.settings.items()})
    return {"instructions": asked, "material": "\n".join(f"- {each['name']}: `{each['file']}`" for each in files(job))}
