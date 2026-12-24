"""That the church's repository is private, asked of the place that keeps it before anything
is sent there.

Everything the kit keeps for a church is in its repository: names, notes, orders of
service, the words of songs. So a repository the public can read is not sent to, and no
setting turns that off. A church that has not yet moved its data to format 3 came from a
version whose repository was public, and is let through until it has.

When the place does not answer, the last answer had on this machine stands for thirty days.
With none, a person or the agent looks at the repository's own page, and says what it says
(`uv run kit save --private`). So nobody is locked out of saving by a question that was not
answered, and nothing is sent on a guess.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from . import DATA, WORK

SINCE = 3  # the data format from which a church's repository is private
SEEN = WORK / "_kit" / "private.json"
STANDS = timedelta(days=30)


class NotSent(SystemExit):
    """Nothing is to be sent there, and why. Not a way in that failed."""


def moved() -> bool:
    """Whether the church's data is in the format that came with a private repository."""
    try:
        return int(json.loads((DATA / "kit.json").read_text(encoding="utf-8")).get("format") or 0) >= SINCE
    except (OSError, ValueError, AttributeError):
        return False


def _seen(name: str) -> str:
    """The day this repository was last seen to be private, if that still stands."""
    try:
        said = json.loads(SEEN.read_text(encoding="utf-8"))
        at = datetime.fromisoformat(said["at"])
        return at.date().isoformat() if said["repository"] == name and datetime.now(timezone.utc) - at < STANDS else ""
    except (OSError, ValueError, KeyError, TypeError):
        return ""


def note(name: str, by: str) -> None:
    SEEN.parent.mkdir(parents=True, exist_ok=True)
    SEEN.write_text(json.dumps({"repository": name, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "by": by}, indent=1) + "\n",
                    encoding="utf-8")


def make_sure(provider, way, log=print, looked: bool = False) -> None:
    """Stop, with what to do, when the public can read the church's repository. `looked`:
    somebody has looked at its page, for when the place does not answer."""
    from . import providers

    code = providers.module(provider)
    if code is None or not hasattr(code, "is_private"):  # a place of the church's own that has no way to say
        return
    settings = providers.settings_for(provider)
    try:
        name = code.repository(settings)
    except SystemExit:  # kept somewhere the provider does not know, by git alone: nobody can be asked
        name, answer = "", None
    else:
        answer = code.is_private(settings, way.name)
    if answer:
        note(name, provider.name)
        return
    if answer is False:
        SEEN.unlink(missing_ok=True)
        if not moved():
            log(f"note: anyone can read {name}. That is right until the church's data is moved to the new format; from then on "
                "its repository is private (docs/updating.md).")
            return
        raise NotSent(
            f"Nothing was sent: anyone can read {name}, and the church's repository must be private. Names, notes and orders of service "
            "are kept in it.\n"
            "  1. If the church's website is still served from this repository, move the website to its own first "
            "(`uv run kit setup website`): GitHub takes the old one down when this turns private.\n"
            f"  2. An owner opens https://github.com/{name}/settings, and at the bottom, under \"Danger Zone\", chooses \"Leave fork network\" "
            "if it is there, then \"Change visibility\", \"Change to private\".\n"
            "  3. Save again.")
    if not moved():
        return
    if looked:
        note(name, "a person")
        return
    if day := _seen(name):
        log(f"note: {provider.title} did not say whether {name or 'the repository'} is private. It was on {day}, so this is sent.")
        return
    if not name:
        raise NotSent("Nothing was sent: the church's repository must be private, and the place this folder is saved to (`git remote get-url "
                      "origin`) is one the kit cannot ask. What you changed is still here. Look at the repository's own page. If only those the "
                      "church has let in can read it, run `uv run kit save --private \"...\"`, and this machine goes by that for thirty days.")
    raise NotSent(f"Nothing was sent: {provider.title} did not say whether {name} is private, and nothing on this machine says it was. "
                     f"What you changed is still here. Open https://github.com/{name}: beside its name it says Private or Public. If it says "
                     "Private, run `uv run kit save --private \"...\"`, and this machine goes by that for thirty days.")
