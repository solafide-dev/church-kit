"""That the church's repository is private, asked before anything is saved there.

From 0.8 it holds names, notes, orders of service and the words of songs, so `kit save` stops
where the public can read it, and says what to do. A church on its way from an earlier version
is let through until its data has been moved to format 3; for the few saves it needs after
that and before its repository is private, `uv run kit save --still-public` lets one through on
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
    except (OSError, ValueError, AttributeError):
        return False


def the_websites(name: str) -> str:
    """What to say to a machine that takes the website's repository for the church's own."""
    return (f"{name} is the repository the church's website is served from, which anyone can read, and not the church's own. The church's own was "
            "probably renamed, and this one has its old name. Find the new name on GitHub, then: git remote set-url origin "
            "https://github.com/OWNER/NAME.git, and the same in `repository` in config/github.toml where that is written.")


def _for_the_church_alone() -> str:
    """What is saved and is not a sermon, which the website shows anyway: "2 orders of service and 40 songs"."""
    from . import contracts, records

    told = []
    for kind in contracts.types().values():
        if kind.name != contracts.SERMON and contracts.kept(kind.name) == "repository" and (many := len(records.files(kind.name))):
            told.append(f"{many} of the type {kind.title.lower()!r}")
    return ", ".join(told)


def make_sure(provider, way, log=print, on_purpose: int = 0) -> None:
    """Stop, with what to do, where the public can read the church's repository."""
    from . import providers

    code = providers.module(provider)
    if code is None or not hasattr(code, "is_private"):  # a place of the church's own that has no way to say
        return
    settings = providers.settings_for(provider)
    try:
        name = code.repository(settings)
    except SystemExit:  # git saves it somewhere the provider does not know
        return
    private = code.is_private(settings, way.name)
    if private:
        return
    if private is None:
        log(f"note: {provider.title} could not be asked whether {name} is private, so nobody looked. Its page says so beside its name: https://github.com/{name}")
        return
    if hasattr(code, "is_the_website") and code.is_the_website(settings):
        raise NotSaved("Nothing was saved: " + the_websites(name))
    if on_purpose == 1 and moved() and (would := _for_the_church_alone()):
        raise NotSaved(
            f"Nothing was saved: anyone can read {name}, and {would} would go there with the rest: names, notes to those who serve, and the words of "
            "songs. What is saved once stays in the repository's history, also after it turns private.\n"
            "  Best: make the repository private first. It takes an owner a few minutes (docs/updating.md, step 5).\n"
            "  Or keep them on this machine until it is: docs/updating.md, \"If it cannot be private yet\".\n"
            "To send them there all the same: uv run kit save --still-public --still-public \"...\"")
    if on_purpose or not moved():
        log(f"note: anyone can read {name}, and what is saved there. It is to be private from version 0.8 (docs/updating.md).")
        return
    raise NotSaved(
        f"Nothing was saved: anyone can read {name}, and the church's repository is to be private, since names, notes and orders of service "
        "are kept in it.\n"
        "  1. If the church's website is still served from it, give the website its own first (`uv run kit setup website`): GitHub "
        "takes the old one down when this turns private.\n"
        f"  2. An owner opens https://github.com/{name}/settings, and at the bottom, under \"Danger Zone\", chooses \"Leave fork network\" "
        "if it is there, then \"Change visibility\", \"Change to private\".\n"
        "  3. Save again.\n"
        "To save this once while it is still public, on purpose: uv run kit save --still-public \"...\"")
