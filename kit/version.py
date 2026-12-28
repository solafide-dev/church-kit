"""Which version of the kit this is, what the church's agent has taken in, and what it has
still to do about it.

The kit's version is in pyproject.toml, and CHANGELOG.md has an entry for every one. Each
entry since 0.6 carries a prompt for the church's agent ("For the church's agent"): what to
do now, what to check, what to leave alone. The church records the version it has taken in
in agent/kit-version, and the entries of agent/decisions.md its agent has read in
agent/decisions-read, both with `uv run kit version --read`, so that the record holds on
every machine and for every agent.

Until then, every `kit` command begins by printing what is still to be done (`banner`): the
prompt of each version since the one taken in, oldest first (from 0.8.0 on: `ENOUGH`), and each entry of
agent/decisions.md not yet marked as read, which is how an agent learns of work someone
else did in the church's repository. Each is printed whole once on a machine (`SHOWN` keeps which),
and from then on in a line or two that names what is left, so that what a command says of its
own is not lost under it. It goes to the error stream, so what a command prints
for a script is unchanged, and it is not printed where CI runs.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import tomllib
from collections import Counter

from . import KIT, ROOT, SERMON_DIR, WORK

SEEN = ROOT / "agent" / "kit-version"
DECISIONS = ROOT / "agent" / "decisions.md"
DECISIONS_READ = ROOT / "agent" / "decisions-read"
SHOWN = WORK / "_kit" / "notice.json"  # what was printed whole on this machine
CHANGELOG = KIT / "CHANGELOG.md"
HEADING = re.compile(r"^## (\d+(?:\.\d+)+)\b.*$", re.MULTILINE)
PROMPT = "### For the church's agent"
OLDER = "### Still to be done from earlier versions"
# This version's entry holds everything that is still to be done from those before it. A church
# that comes from an older one is shown it, and what came since, and the names of the rest: some
# of what those asked is refused by now, or no longer so.
ENOUGH = "0.8.0"
READ_HEAD = ("# The entries of agent/decisions.md this church's agent has read, one heading to a line.\n"
             "# Written by `uv run kit version --read`; do not write it by hand.\n")


def current() -> str:
    return tomllib.loads((KIT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


def seen() -> str | None:
    """The version the church has taken in, or None when nothing is recorded."""
    if not SEEN.exists():
        return None
    return SEEN.read_text(encoding="utf-8-sig").strip() or None


def _order(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version))


def entries() -> list[tuple[str, str]]:
    """Each version's entry in CHANGELOG.md, newest first: (version, the entry's text)."""
    if not CHANGELOG.exists():
        return []
    text = CHANGELOG.read_text(encoding="utf-8")
    found = list(HEADING.finditer(text))
    return [(m.group(1), text[m.start():(found[n + 1].start() if n + 1 < len(found) else len(text))].strip())
            for n, m in enumerate(found)]


def prompt(entry: str, heading: str = PROMPT) -> str | None:
    """The entry's prompt for the church's agent, without its heading, or None."""
    start = entry.find("\n" + heading)
    if start < 0:
        return None
    body = entry[start + 1 + len(heading):]
    end = re.search(r"^#{2,3} ", body, re.MULTILINE)
    return (body[:end.start()] if end else body).strip() or None


def unread(since: str | None = None) -> list[tuple[str, str]]:
    """The entries newer than `since`, or than the version the church has taken in. With
    neither, this version's alone: nothing says how far back the church has read."""
    was = since or seen()
    if was is None:
        return [entry for entry in entries() if entry[0] == current()]
    return [entry for entry in entries() if _order(was) < _order(entry[0]) <= _order(current())]


def to_do(since: str | None = None) -> tuple[list[tuple[str, str]], list[str]]:
    """What the church's agent is to do, in order: the entries not taken in, oldest first; and
    the headings of those that are in a later one (`ENOUGH`)."""
    left = sorted(unread(since), key=lambda e: _order(e[0]))
    if not any(number == ENOUGH for number, _ in left):
        return left, []
    return ([e for e in left if _order(e[0]) >= _order(ENOUGH)],
            [text.splitlines()[0].removeprefix("## ") for number, text in left if _order(number) < _order(ENOUGH)])


def passed_over(headings: list[str]) -> str:
    """What to say of the versions whose entries need not be done one by one."""
    left = next((prompt(text, OLDER) for number, text in entries() if number == ENOUGH), None)
    return (f"The move of {ENOUGH} comes first. This church has not taken in these versions either. Do not do their entries one by one: "
            "some of what they ask is refused until the move is made, and where two versions disagree, the newer one holds.\n"
            + "\n".join(f"  - {h}" for h in headings) + (f"\n\nWhat is still to be done from them, after the move:\n\n{left}" if left else ""))


def earlier() -> list[str]:
    """The heading of every entry before this version's, newest first."""
    return [text.splitlines()[0].removeprefix("## ") for number, text in entries() if _order(number) < _order(current())]


def notice() -> str | None:
    """One line for `kit check` when the kit has changed under the church."""
    was, now = seen(), current()
    if was == now:
        return None
    if was is None:
        if not any(SERMON_DIR.glob("*.json")):
            return None  # a church that has not begun has nothing to compare
        return (f"The kit is at version {now}, and nothing records which version this church has taken in. "
                "Run `uv run kit version`.")
    return (f"The kit is now version {now}; this church last took in {was}. "
            "Run `uv run kit version` to see what changed.")


# What someone else wrote in agent/decisions.md -------------------------------------------


def decisions() -> list[tuple[str, str]]:
    """Each entry of agent/decisions.md, in the order written: (its heading, its text)."""
    if not DECISIONS.exists():
        return []
    found: list[list[str]] = []
    fenced = False
    for line in DECISIONS.read_text(encoding="utf-8-sig").splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            found.append([line])
        elif found:
            found[-1].append(line)
    return [(lines[0][3:].strip(), "\n".join(lines).strip()) for lines in found]


def decisions_read() -> Counter | None:
    """The headings of the entries marked as read, or None when nothing is recorded."""
    if not DECISIONS_READ.exists():
        return None
    lines = DECISIONS_READ.read_text(encoding="utf-8-sig").splitlines()
    return Counter(line.strip() for line in lines if line.strip() and not line.startswith("#"))


def decisions_unread() -> list[tuple[str, str]] | None:
    """The entries of agent/decisions.md not yet marked as read, in order, or None when
    nothing records which were read (and there is something to read)."""
    entries_now = decisions()
    left = decisions_read()
    if left is None:
        return None if entries_now else []
    out = []
    for heading, text in entries_now:
        if left[heading] > 0:
            left[heading] -= 1
        else:
            out.append((heading, text))
    return out


def _quiet() -> bool:
    """Where nobody reads it: GitHub's runs and other CI, or `KIT_QUIET` set."""
    return any(os.environ.get(name) for name in ("CI", "GITHUB_ACTIONS", "KIT_QUIET"))


def _shown() -> set[str]:
    try:
        return set(json.loads(SHOWN.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        return set()


def _mark(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def banner() -> str | None:
    """What every `kit` command prints first while the church's agent has something to take
    in: the prompt of each version since the one recorded, oldest first, and the entries of
    agent/decisions.md not marked as read. What was printed whole on this machine before is
    named, and no more. None when there is nothing."""
    if _quiet():
        return None
    was, now = seen(), current()
    before, showing = _shown(), set()
    parts: list[str] = []
    changed = was != now and (was is not None or any(SERMON_DIR.glob("*.json")))
    if changed and was is None:
        parts.append(f"ChurchKit is at version {now}, and nothing records which version this church last took in.\n"
                     "Run `uv run kit version`, and do what it says before the week's work.")
    elif changed:
        entries_now, passed = to_do()
        head = f"YOU ARE NOW ON CHURCHKIT {now}; this church last took in {was}."
        whole = []
        for number, text in entries_now:
            title = text.splitlines()[0].removeprefix("## ")
            said = prompt(text) or "Read its entry: `uv run kit version`, and do what it says a church has to do."
            whole.append(f"--- {title}\n\n{said}")
            if passed and number == ENOUGH:
                whole.insert(0, passed_over(passed))
        from . import reports

        whole += [f"--- {line}" for line in reports.to_try()]
        showing.add(mark_ := _mark("\n".join([head, *whole])))
        if mark_ in before:
            parts.append(f"{head} What that asks comes before the week's work: uv run kit version")
        else:
            parts += [f"{head} Do this first, before the week's work,\nversion by version (docs/for-the-agent.md, \"Know which version you are on\"):", *whole]
    unseen = decisions_unread()
    if unseen is None:
        parts.append("Nothing records which entries of agent/decisions.md you have read. Read it all: it is how the\n"
                     "church's work is done, and someone else may have changed it.")
    elif unseen:
        new = [text for _, text in unseen if _mark(text) not in before]
        old = [heading for heading, text in unseen if _mark(text) in before]
        showing |= {_mark(text) for _, text in unseen}
        if new:
            parts.append(f"In agent/decisions.md, {len(new)} entr{'y' if len(new) == 1 else 'ies'} not yet marked as read "
                         "(written by a person, another agent, the\npeople who maintain ChurchKit, or you since you last "
                         "marked it). Read each; it stands as written:\n\n"
                         + "\n\n".join(new))
        if old:
            parts.append(f"In agent/decisions.md, {len(old)} entr{'y' if len(old) == 1 else 'ies'} shown before and not yet marked as read: "
                         + "; ".join(f"\u201c{h}\u201d" for h in old[:3]) + (f"; and {len(old) - 3} more" if len(old) > 3 else ""))
    if not parts:
        return None
    if not showing <= before:
        try:
            SHOWN.parent.mkdir(parents=True, exist_ok=True)
            SHOWN.write_text(json.dumps(sorted(showing)), encoding="utf-8")
        except OSError:  # then it is shown whole again
            pass
        if changed:
            end = ("When every step above is done, the church told and its answer written in agent/decisions.md:\n"
                   "    uv run kit version --read\n"
                   "Every kit command says this in short until then. `uv run kit version` says it whole. Do not run it with --read only to quiet this.")
        else:
            end = "Once you have read them:\n    uv run kit version --read"
        return "\n\n".join(parts + [end])
    return "\n".join(parts + ["Every command says this until it is done and recorded: uv run kit version --read"])


def mark() -> str:
    """Record this version as taken in, and every entry of agent/decisions.md as read."""
    SEEN.parent.mkdir(parents=True, exist_ok=True)
    SEEN.write_text(current() + "\n", encoding="utf-8", newline="\n")
    if DECISIONS.exists() or DECISIONS_READ.exists():
        DECISIONS_READ.write_text(READ_HEAD + "".join(f"{heading}\n" for heading, _ in decisions()),
                                  encoding="utf-8", newline="\n")
    return current()
