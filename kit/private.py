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


def make_sure(provider, way, log=print, on_purpose: bool = False) -> None:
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
