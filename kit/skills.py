"""The kit's skills where the church's agent looks for skills: `churchkit skills link`.

The skills are in .agents/skills/, a folder each, and an agent that is opened in the church's folder finds them there (Claude
Code by .claude/skills, Grok Build by .grok/skills, Codex as they stand). One that works from a folder of its own, such as
Muse, has a folder of skills of its own: there each gets a link, so that an update of the kit reaches it by itself. And the
agent's own standing instructions get one line, which says to read the church's AGENTS.md first.

The church's own skills are in custom/skills/, where they are saved with the church's work and an update leaves them alone. They are
listed and linked like the kit's.

It is safe to run at any time. What is the agent's own is never touched: not a skill, not a link to somewhere else, not a line.
Where this machine stands is noted in work/, since it is this machine's.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from . import CUSTOM, KIT, ROOT, WORK

FOLDER = ROOT / ".agents" / "skills"
CHURCHS = CUSTOM / "skills"
NOTED = WORK / "_kit" / "skills.json"
PAGE = "SKILL.md"
# Where each agent looks for skills of its own, and its own standing instructions, by its docs. "" where they do not say.
AGENTS = {
    "muse": ("Muse", "~/workspace/custom-skills", "~/AGENTS.md"),
    "claude": ("Claude Code", "~/.claude/skills", "~/.claude/CLAUDE.md"),
    "codex": ("Codex", "~/.agents/skills", "~/.codex/AGENTS.md"),
    "grok": ("Grok Build", "~/.agents/skills", ""),
}


@dataclass
class Stand:
    """How the links and the line stand, for one agent on this machine."""
    folder: Path
    page: Path | None
    missing: list[str] = field(default_factory=list)  # skills with no link
    dead: list[Path] = field(default_factory=list)  # links of ours that lead nowhere, or to a skill that is gone
    taken: list[str] = field(default_factory=list)  # names that something of the agent's own has
    own: list[str] = field(default_factory=list)  # the agent's own skills
    line: bool = True  # whether its instructions name the church's AGENTS.md

    @property
    def whole(self) -> bool:
        return not self.missing and not self.dead and self.line


def ours() -> dict[str, Path]:
    """Every skill in the church's folder, the kit's and those that were made there, by name. Where two have one name, the kit's."""
    return {p.parent.name: p.parent for folder in (CHURCHS, FOLDER) if folder.is_dir() for p in sorted(folder.glob(f"*/{PAGE}"))}


def _same_name() -> list[str]:
    """The church's own that have the name of one of the kit's, and so are not linked."""
    return [p.parent.name for p in sorted(CHURCHS.glob(f"*/{PAGE}")) if of_the_kit(p.parent.name)] if CHURCHS.is_dir() else []


def of_the_kit(name: str) -> bool:
    """Whether a skill came with the kit: its skill.yaml, which `churchkit reference` writes for each of them, says so."""
    try:
        text = (FOLDER / name / "skill.yaml").read_text(encoding="utf-8")
        return text.startswith("# Written by `") and "kit reference`" in text.partition("\n")[0]
    except OSError:
        return False


def not_saved() -> list[str]:
    """The skills that were made in the kit's own folder, which a save leaves out: what to do with each."""
    from . import providers

    try:
        if any(str(p).strip("/").startswith(".agents") for p in providers.settings_for(providers.get("github")).get("paths") or []):
            return []  # the church has it saved all the same
    except Exception:
        pass
    here = sorted(p.parent.name for p in FOLDER.glob(f"*/{PAGE}") if not of_the_kit(p.parent.name)) if FOLDER.is_dir() else []
    return [f"the skill {name!r} is in .agents/skills/, which is the kit's own folder and is not saved with the church's work: it is on this machine alone. "
            f"Move it to custom/skills/{name}, then: churchkit skills link" for name in here] + _changed_here(here)


def _changed_here(but: list[str]) -> list[str]:
    """What was changed in the skills that came with the kit, or put beside them, since the kit's own were taken in."""
    done = subprocess.run(["git", "status", "--porcelain", "-z", "--untracked-files=all", "--", ".agents/skills"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        return []  # no git here
    whole = subprocess.run(["git", "ls-files", "-z", "--", ".agents/skills"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.split("\0")
    came = {part.split("/")[2] for part in whole if part.count("/") > 2}
    paths = [entry[3:] for entry in done.stdout.split("\0") if len(entry) > 3 and entry[2] == " "]
    mine = [p for p in paths if p.count("/") < 3 or p.split("/")[2] not in but and p.split("/")[2] in came]
    return [f"{', '.join(mine[:5])}{' and more' if len(mine) > 5 else ''}: changed in the kit's own folder, which is not saved with the church's work, and an update may write over it. "
            "Write what is this church's own in a skill in custom/skills/, and name the kit's there for the rest"] if mine else []


def about(folder: Path) -> str:
    """What a skill says it is for; "" where that cannot be read."""
    from .reference import skill_about

    try:
        return skill_about(folder / PAGE).get("description", "")
    except (OSError, ValueError, IndexError):
        return ""


def line() -> str:
    """The one line for the agent's own instructions, whole."""
    from .settings import settings

    try:
        church = settings()["church"]["name"]
    except SystemExit:
        church = "the church"
    return f"Before any work for {church}, in every session, read {(ROOT / 'AGENTS.md').as_posix()} first and follow it. Its command is churchkit; where that is not found, type ./churchkit in that folder."


def _noted() -> dict:
    try:
        return json.loads(NOTED.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _note(**what) -> None:
    NOTED.parent.mkdir(parents=True, exist_ok=True)
    NOTED.write_text(json.dumps({**_noted(), **what}, ensure_ascii=False, indent=1), encoding="utf-8")


def here(agent: str = "", folder: str = "", page: str = "") -> tuple[Path, Path | None] | None:
    """Where this agent's skills and its instructions are: what was given, what was noted before, or Muse where this is its
    machine. None where nobody can tell."""
    known = AGENTS.get(agent)
    held = {} if agent or folder else _noted()
    skills = folder or (known[1] if known else "") or held.get("folder", "")
    own = page or (known[2] if known else "") or held.get("page", "")
    if not skills and (Path("/opt/muse").is_dir() or Path("~/workspace/custom-skills").expanduser().is_dir()):
        skills, own = AGENTS["muse"][1], own or AGENTS["muse"][2]
    return (Path(skills).expanduser().absolute(), Path(own).expanduser().absolute() if own else None) if skills else None


def _leads_here(path: Path) -> bool:
    """Whether a link is one of ours: it leads into one of this church's two folders of skills, also where nothing is there any more."""
    try:
        to = Path(os.readlink(path))
    except OSError:
        return False
    to = Path(str(to).removeprefix("\\\\?\\"))
    to = Path(os.path.normpath(to if to.is_absolute() else path.parent / to))
    if to.parent in (Path(os.path.normpath(FOLDER)), Path(os.path.normpath(CHURCHS))):
        return True
    # Or into those of the place this folder was moved from: it is dead then, and has the name of one of ours, or this folder is known to have been there.
    where = [Path(*to.parts[:-3])] if to.parts[-3:-1] in ((".agents", "skills"), ("custom", "skills")) else []
    return bool(where) and not path.exists() and to.name == path.name and (path.name in ours() or _noted().get("root") == str(where[0]))


def _is_link(path: Path) -> bool:
    return path.is_symlink() or bool(getattr(path, "is_junction", lambda: False)())


def stand(folder: Path, page: Path | None) -> Stand:
    out, skills = Stand(folder, page), ours()
    there = {p.name: p for p in sorted(folder.iterdir())} if folder.is_dir() else {}
    for name, path in there.items():
        if _is_link(path) and _leads_here(path):
            if name not in skills or not path.exists():
                out.dead.append(path)
        elif (path / PAGE).is_file():
            out.own.append(name)
    for name in skills:
        path = there.get(name)
        if path is None or path in out.dead:
            out.missing.append(name)
        elif not (_is_link(path) and _leads_here(path)):
            out.taken.append(name)
    out.line = page is None or _has_the_line(page)
    return out


def _has_the_line(page: Path) -> bool:
    try:
        return (ROOT / "AGENTS.md").as_posix() in page.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False


def _yaml(folder: Path) -> None:
    """The skill.yaml beside a SKILL.md, where there is none or it is an old one: Muse shows a skill's description only where it has that."""
    from .reference import skill_yaml

    if of_the_kit(folder.name):
        return  # it came with the kit, as it should be
    try:
        text, path = skill_yaml(folder / PAGE).replace("churchkit reference", "churchkit skills link", 1), folder / "skill.yaml"
        if not path.exists() or path.read_text(encoding="utf-8").startswith("# Written by `churchkit skills link`") and path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8", newline="\n")
    except (OSError, ValueError, KeyError, IndexError):
        pass  # `stand` goes on without it, and the link works all the same


def _make_link(to: Path, at: Path) -> None:
    try:
        os.symlink(to, at, target_is_directory=True)
    except OSError:
        if sys.platform != "win32":
            raise
        done = subprocess.run(["cmd", "/c", "mklink", "/J", str(at), str(to)], capture_output=True, text=True)  # Windows lets nobody but an administrator make the other kind
        if done.returncode:
            raise OSError(done.stderr.strip() or "Windows made no link") from None


def link(agent: str = "", folder: str = "", page: str = "") -> tuple[list[str], bool]:
    """Make every link that is missing, take out the dead ones, and see to the line. What to say, and whether all of it stands now."""
    if not ours():
        return ["There are no skills in .agents/skills/ or custom/skills/, so there is nothing to link."], True
    if (spot := here(agent, folder, page)) is None:
        return (["Which agent are you? The kit's skills are to be linked in the folder where you look for skills of your own:",
                 *(f"  {title}: churchkit skills link --agent {name}   ({skills})" for name, (title, skills, _) in AGENTS.items()),
                 "  another: churchkit skills link --folder YOUR-FOLDER-OF-SKILLS --page YOUR-OWN-INSTRUCTIONS   (your docs say where; leave --page out if you have none)",
                 "If you are always opened in the church's own folder, and find skills in its .agents/skills, .claude/skills or .grok/skills, nothing is needed: churchkit skills link --none"], False)
    skills, own = spot
    out, now, failed = _on_the_path(), stand(skills, own), []
    for path in now.dead:
        try:
            path.unlink() if path.is_symlink() else os.rmdir(path)
            if path.name not in ours():
                out.append(f"taken out, since it is no more in the church's folder: {path.name}")
        except OSError as err:
            failed.append(f"{path} leads nowhere and could not be taken out ({err.strerror or err}). Take it out yourself.")
    made = []
    for name in now.missing:
        _yaml(ours()[name])
        try:
            skills.mkdir(parents=True, exist_ok=True)
            _make_link(ours()[name], skills / name)
            made.append(name)
        except OSError as err:
            failed.append(f"no link could be made for {name} ({err.strerror or err}). Make it yourself, with your own tools: {skills / name} -> {ours()[name]}")
    if made:
        out.append(f"linked in {skills}: {', '.join(made)}")
    if own and not now.line:
        out += _see_to_the_line(own)
    _note(folder=str(skills), page=str(own) if own else "", none=False, root=os.path.normpath(ROOT))
    after = stand(skills, own)
    if after.whole and not failed:
        out.append(f"All {len(ours())} skills are linked in {skills}" + (f", and {own} says to read the church's AGENTS.md first." if own else "."))
    if own is None:
        out.append(f"Where you keep standing instructions of your own, put this line in, once:\n\n{line()}\n")
    for name in after.taken:
        out.append(f"{skills / name} is your own and has the name of a skill in the church's folder, so that one has no link. Put yours aside: churchkit skills aside {name}")
    out += failed + _of_your_own(after)
    return out, after.whole and not failed and not after.taken


def _on_the_path() -> list[str]:
    from . import start

    said = start.put_on_the_path()[1]
    return [said] if said else []


def _see_to_the_line(page: Path) -> list[str]:
    """Put the line in the agent's own instructions; or, where a program may not write there, say what the agent has to put in."""
    try:
        before = page.read_text(encoding="utf-8") if page.exists() else ""
        page.parent.mkdir(parents=True, exist_ok=True)
        with page.open("a", encoding="utf-8", newline="\n") as file:
            file.write(("" if not before or before.endswith("\n\n") else "\n" if before.endswith("\n") else "\n\n") + line() + "\n")
    except OSError:
        pass
    if _has_the_line(page):
        return [f"{page} says now to read the church's AGENTS.md first."]
    return [f"{page} cannot be written by a program here. Put this line in yourself, with the tool you have for that file, exactly as it stands and beside what is there:\n\n{line()}\n\nThen run `churchkit skills` to see that it is there."]


def _of_your_own(now: Stand) -> list[str]:
    """The agent's own skills, told of once: whether one is for the same work, only the agent can say."""
    new = [name for name in now.own if name not in _noted().get("told", [])]
    if not new:
        return []
    _note(told=sorted({*_noted().get("told", []), *new}))
    return ["You have skills of your own there. Read each once, and leave what has nothing to do with this church alone:",
            *(f"  {name}" + (f": {said[:160]}" if (said := about(now.folder / name)) else "") for name in new),
            "Is one for the same work as a skill of the kit's? Put it aside and use the kit's: churchkit skills aside NAME. A copy is kept.",
            f"{SHARE} One is not shared yet:"
            " churchkit report gap \"TITLE\" --wanted \"what the church wanted\" --missing \"what ChurchKit lacked\" --does \"what your skill does\""]


SHARE = "Does one do something for the church that the kit's skills lack? That is a gap in ChurchKit, and other churches have it too."


def aside(name: str) -> list[str]:
    """Take a skill of the agent's own out of its folder, and keep it whole beside that folder."""
    if (spot := here()) is None:
        raise SystemExit("It is not known here where your skills are: churchkit skills link")
    folder = spot[0]
    path = folder / name
    if Path(name).name != name or not (path / PAGE).is_file():
        raise SystemExit(f"There is no skill {name!r} of yours in {folder}.")
    if _is_link(path) and _leads_here(path):
        raise SystemExit(f"{name} is linked from the church's folder, and is not to be put aside.")
    kept = folder.parent / f"{folder.name}-aside" / name
    if kept.exists():
        raise SystemExit(f"{kept} is there already, from before. Move that away first.")
    try:
        kept.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(path), str(kept))
    except OSError as err:
        raise SystemExit(f"It could not be moved by a program ({err.strerror or err}). Move it yourself: {path} to {kept}") from None
    lines, _ = link()
    return [f"{name} is put aside, whole, in {kept}. You are not shown it any more.", *lines,
            "Look through it once: does it know something that the kit's skill for this work does not? Tell of that, and not of what is this church's own: "
            f"churchkit report gap \"TITLE\" --wanted \"...\" --missing \"what the kit's skill lacks\" --does \"what yours says\" --beside NAME-OF-THE-KITS-SKILL"]


def not_shared() -> list[str]:
    """Skills that were made in the church's own folder and are the kit's to know of: each told of once, and until then in `churchkit next`."""
    from . import reports

    try:
        if reports.answered() is not True:
            return []
        told = " ".join(f"{r.get('title', '')} {r.get('body', '')} {r.get('skill', '')}" for r in reports.every() if r["kind"] == "gap").casefold()
    except SystemExit:
        return []
    new = [n for n in ours() if not of_the_kit(n) and n not in _noted().get("shared", []) and n.casefold() not in told]
    if new:
        _note(shared=sorted({*_noted().get("shared", []), *new}))
    return [f"The skill {name!r} in {ours()[name].parent.relative_to(ROOT).as_posix()}/ was made here, and ChurchKit has not heard of it yet. It fills a gap that other churches have too: churchkit report gap \"TITLE\" --wanted \"what the church wanted\" "
            f"--missing \"what ChurchKit lacked\" --does \"what the skill does\" --skill {name}" for name in new]


def listed() -> tuple[list[str], bool]:
    """`churchkit skills`: every skill, and how the links stand. Nothing is changed."""
    out = [f"{name}{'' if of_the_kit(name) else ' (made here)'}: {about(path)[:150]}" for name, path in ours().items()]
    if _noted().get("none"):
        return [*out, "", "They are not linked anywhere, since you said that you find them in the church's folder." + _by_hand()], True
    if (spot := here()) is None:
        return [*out, "", "They are not linked where your agent looks for skills: churchkit skills link"], False
    now = stand(*spot)
    return [*out, "", *(_wrong(now) or [f"All of them are linked in {now.folder}" + (f", and {now.page} names the church's AGENTS.md." if now.page else ".")])], now.whole


def _wrong(now: Stand) -> list[str]:
    out = []
    if now.missing or now.dead:
        out.append(f"{len(now.missing)} of {len(ours())} skills are not linked in {now.folder}" + (f", and {len(now.dead)} links there lead nowhere" if now.dead else "") + ": churchkit skills link")
    if not now.line:
        out.append(f"{now.page} does not say to read the church's AGENTS.md first: churchkit skills link")
    out += [f"{now.folder / name} is not the skill of that name in the church's folder: churchkit skills link" for name in now.taken]
    out += [f"custom/skills/{name} has the name of a skill of the kit's, so you are shown the kit's alone. Give yours another name." for name in _same_name()]
    return out


def for_check() -> list[str]:
    """What `churchkit check` says of the links: nothing where nobody has linked them, and this is not a machine of Muse's."""
    if os.environ.get("CI") or not ours() or _noted().get("none") or (spot := here()) is None:
        return []
    return _wrong(stand(*spot))


def _by_hand() -> str:
    """For an agent that finds the kit's skills by itself: the church's own are not where its product looks."""
    mine = [name for name, path in ours().items() if path.parent == CHURCHS]
    return f" Your product does not look in custom/skills/, so open those yourself: {', '.join(mine)}." if mine else ""


def none() -> list[str]:
    _note(none=True)
    return [*_on_the_path(), f"Noted: you find the skills in the church's own folder, and nothing is linked.{_by_hand()}"]
