"""That the church's repository is private, asked before anything is saved there.

From 0.8 it holds names, notes, orders of service and the words of songs, so `churchkit save` stops
where the public can read it, and says what to do. A church on its way from an earlier version
is let through until its data has been moved to format 3; for the few saves it needs after
that and before its repository is private, `churchkit save --still-public` lets one through on
purpose. When the place cannot be asked, the work is saved, and it is said that nobody looked.
"""

from __future__ import annotations

import json

from . import DATA

SINCE = 3  # the data format from which a church's repository is private


class NotSaved(SystemExit):
    """Nothing is to be saved there, and why. Not a way in that failed."""


def moved() -> bool:
    """Whether the church's data is in the format that came with 0.8."""
    from . import records

    try:
        return int(records.data_format() or 0) >= SINCE  # by the records themselves: the marker comes with the kit
    except SystemExit:  # the marker cannot be read, which `churchkit check` says
        return not records._old_ones()
    except (OSError, ValueError, AttributeError):
        return False


# A folder may have an address of its own to push to, which `git remote set-url` leaves as it was.
PUSHES = "Then `git remote -v`: if its (push) line still has the old name, the same with --push: git remote set-url --push origin ..."


def the_websites(name: str) -> str:
    """What to say to a machine that takes the website's repository for the church's own."""
    return (f"{name} is the repository the church's website is served from, which anyone can read, and not the church's own. The church's own was "
            "probably renamed, and this one has its old name. Find the new name on GitHub, then: git remote set-url origin "
            f"https://github.com/OWNER/NAME.git, and the same in `repository` in config/github.toml where that is written. {PUSHES}")


def _for_the_church_alone() -> str:
    """What is saved and is on no website: all that is not a sermon, the work on each, and the
    notes in the sermons' histories."""
    from . import contracts, records

    told = []
    for kind in contracts.types().values():
        if kind.name != contracts.SERMON and contracts.kept(kind.name) == "repository" and (many := len(records.files(kind.name))):
            told.append(f"{many} of the type {kind.title.lower()!r}")
    if work := len(list((DATA / "progress").rglob("*.json"))):
        told.append(f"{work} work file(s) in data/progress/, with what people were told and asked")
    noted = sum(any(entry.get("note") for entry in json.loads(p.read_text(encoding="utf-8")).get("history") or []) for p in records.files(contracts.SERMON))
    if noted:
        told.append(f"the notes in the history of {noted} sermon(s)")
    return "; ".join(told)


def make_sure(provider, way, log=print, on_purpose: int = 0) -> None:
    """Stop, with what to do, where the public can read the church's repository."""
    from . import providers, setup_website

    from . import people

    def stop_for_people(private: bool | None) -> None:
        if why := people.why_not_saved(private):
            raise NotSaved(f"Nothing was saved: {why}")

    code = providers.module(provider)
    if code is None or not hasattr(code, "is_private"):  # a place of the church's own that has no way to say
        stop_for_people(None)
        return
    settings = providers.settings_for(provider)
    if hasattr(code, "saves_where_it_was_asked"):
        code.saves_where_it_was_asked(settings, way.name, log=log)
    try:
        name = code.repository(settings)
    except SystemExit:  # git saves it somewhere the provider does not know
        stop_for_people(None)
        return
    private = code.is_private(settings, way.name)
    if private:
        return
    stop_for_people(private)
    if private is None:
        log(f"note: {provider.title} could not be asked whether {name} is private, so nobody looked. Its page says so beside its name: https://github.com/{name}")
        return
    if hasattr(code, "is_the_website") and code.is_the_website(settings):
        raise NotSaved("Nothing was saved: " + the_websites(name))
    if on_purpose == 1 and moved() and (would := _for_the_church_alone()):
        raise NotSaved(
            f"Nothing was saved: anyone can read {name}, and this would go there with the sermons: {would}. What is saved once stays in the repository's history, also after it turns private.\n"
            "  Best: make the repository private first. It takes an owner a few minutes (docs/updating.md, step 5).\n"
            "  Or keep orders of service, songs and the like on this machine until it is: docs/updating.md, \"If it cannot be private yet\".\n"
            "To send them there all the same: churchkit save --still-public --still-public \"...\"")
    if on_purpose or not moved():
        log(f"note: anyone can read {name}, and what is saved there. It is to be private from version 0.8 (docs/updating.md).")
        return
    raise NotSaved(
        f"Nothing was saved: anyone can read {name}, and the church's repository is to be private, since names, notes and orders of service "
        "are kept in it.\n"
        "  1. If the church's website is still served from it, give the website its own first (`churchkit setup website`): GitHub "
        "takes the old one down when this turns private.\n"
        f"  2. An owner opens https://github.com/{name}/settings, and at the bottom, under \"Danger Zone\", chooses \"Leave fork network\" "
        "if it is there, then \"Change visibility\", \"Change to private\".\n"
        + (f"     First: {setup_website.APP}. The app's privacy page has to be one that anyone can open. If it is PRIVACY.md in this "
           "repository, it is not, from then on: docs/providers/facebook.md, \"The privacy page\".\n" if setup_website.posts_with_an_app() else "") +
        "  3. Save again.\n"
        "To save this once while it is still public, on purpose: churchkit save --still-public \"...\"")
