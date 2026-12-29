"""Running a page of docs/under-the-hood. What a page may say, and how, stands in tests/hood/__init__.py."""

from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PAGES = REPO / "docs" / "under-the-hood"
SHOWN = "/home/you/church"  # what a page has in place of the folder it was run in
BEGINS = "2026-12-28 15:00"
MARK = re.compile(r"^<!-- (church|hidden|clock):(.*?)-->[ \t]*$|^```console\n(.*?)^```[ \t]*$", re.S | re.M)
HASH = re.compile(r"\b[0-9a-f]{7,64}\b")  # a commit's short name may be all digits, or all letters
LONGEST = 120  # seconds for one command


class Wrong(Exception):
    """A page that is not written as tests/hood says."""


@dataclass
class Church:
    """A made-up church in a folder of its own, for as long as a page is run."""
    top: Path
    home: Path
    env: dict

    def run(self, command: str) -> tuple[str, int]:
        done = subprocess.run(["sh", "-c", command], cwd=self.home, env=self.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, encoding="utf-8", errors="replace", timeout=LONGEST)
        self.later(minutes=1)
        return self.plain(done.stdout), done.returncode

    def plain(self, text: str) -> str:
        """As it stands on a page: the folder has a name of its own, and the command is typed as in every guide."""
        for path in (str(self.home), os.path.realpath(self.home)):
            text = text.replace(path, SHOWN)
        text = text.replace(str(self.top), "/home/you")
        return "\n".join(line.rstrip() for line in re.sub(r"(?<![\w/.])\./churchkit\b", "churchkit", text).splitlines())

    def later(self, **much) -> None:
        clock = Path(self.env["HOOD"]) / "clock"
        now = datetime.datetime.fromisoformat(clock.read_text()) + datetime.timedelta(**much)
        clock.write_text(now.isoformat())
        self.env["GIT_AUTHOR_DATE"] = self.env["GIT_COMMITTER_DATE"] = f"{now.isoformat()}+0000"


def kit_files() -> list[str]:
    """The kit, as this working folder has it: what is saved, and what is new and not ignored."""
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=REPO, capture_output=True, text=True, check=True).stdout.split("\0")
    leave = ("tests/", "docs/pictures/", "docs/under-the-hood/", "branding/", "data/", "church.toml")
    return [p for p in out if p and not p.startswith(leave) and (REPO / p).is_file()]


def make(name: str, top: Path, at: str = BEGINS, git: bool = False) -> Church:
    """A fresh copy of one of tests/hood/churches/, with the kit in the same folder, as at a real church."""
    given = HERE / "churches" / name
    if not given.is_dir():
        raise Wrong(f"there is no church {name!r} in tests/hood/churches/")
    home, hood, own = top / "church", top / "hood", top / "home"
    for folder in (home, hood / "bin", own):
        folder.mkdir(parents=True)
    for path in kit_files():
        (home / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / path, home / path, follow_symlinks=False)
    chain = [given]  # a church with a file `like` has all that the church it names has, and its own over it
    while (chain[0] / "like").exists():
        chain.insert(0, HERE / "churches" / (chain[0] / "like").read_text(encoding="utf-8").strip())
    for one in chain:
        shutil.copytree(one, home, dirs_exist_ok=True, ignore=shutil.ignore_patterns("like"))
    import tomllib

    for path, text in {"data/kit.json": (REPO / "data/kit.json").read_text(encoding="utf-8"),
                       "agent/kit-version": tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"] + "\n",
                       "data/topics.json": "[]\n"}.items():
        if not any((one / path).exists() for one in chain):
            (home / path).parent.mkdir(parents=True, exist_ok=True)
            (home / path).write_text(text, encoding="utf-8")
    for word, script in {"churchkit": "run.py", "written": "look.py written", "opened": "look.py opened"}.items():
        file, *more = script.split()
        (hood / "bin" / word).write_text(f'#!/bin/sh\nexec "{sys.executable}" "{HERE / "bin" / file}" {" ".join(more)} "$@"\n')
        (hood / "bin" / word).chmod(0o755)
    (own / ".gitconfig").write_text("[user]\n\tname = Church Agent\n\temail = agent@example.org\n[init]\n\tdefaultBranch = main\n[commit]\n\tgpgsign = false\n[advice]\n\tdetachedHead = false\n")
    nowhere = "http://127.0.0.1:9"  # where nobody answers
    path = os.pathsep.join([str(hood / "bin"), *(p for p in os.environ.get("PATH", "").split(os.pathsep) if p and not (Path(p) / "churchkit").exists())])
    env = {"PATH": path, "HOME": str(own), "HOOD": str(hood), "HOOD_CHURCH": str(home), "GIVEN": str(HERE / "given"), "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "TZ": "UTC",
           "COLUMNS": "100", "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1", "UV": "/nowhere/uv", "TMPDIR": str(top), "GH_CONFIG_DIR": str(own), "GIT_TERMINAL_PROMPT": "0",
           "http_proxy": nowhere, "https_proxy": nowhere, "HTTPS_PROXY": nowhere, "HTTP_PROXY": nowhere, "HF_HUB_OFFLINE": "1"}
    (hood / "clock").write_text(datetime.datetime.fromisoformat(at).isoformat())
    church = Church(top, home, env)
    church.later(minutes=0)
    if git:
        for command in (f"git init -q --bare {top}/github.git", "git init -q", "git add -A", "git commit -qm 'The church'", f"git remote add origin {top}/github.git", "git push -q -u origin main"):
            said, code = church.run(command)
            if code:
                raise Wrong(f"{command}: {said}")
        (hood / "clock").write_text(datetime.datetime.fromisoformat(at).isoformat())
    subprocess.run([sys.executable, str(HERE / "bin/look.py"), "begin"], env=env, check=True)
    return church


def _wanted(text: str) -> dict:
    name, *more = [part.strip() for part in text.split(",")]
    out = {"name": name}
    for one in more:
        if one == "git":
            out["git"] = True
        elif one.startswith("at "):
            out["at"] = one[3:].strip()
        else:
            raise Wrong(f"<!-- church: {text.strip()} -->: {one!r} is not known. It takes `git` and `at YYYY-MM-DD HH:MM`")
    return out


def commands(block: str) -> list[str]:
    """The commands of a block, each whole: with the lines it goes on over, and those of a <<'END'."""
    out, lines = [], iter(block.splitlines())
    for line in lines:
        if not line.startswith("$ "):
            if not out:
                raise Wrong(f"a console block begins with a command, and this one with {line!r}")
            continue
        whole = [line[2:]]
        while whole[-1].endswith("\\"):
            whole.append(next(lines))
        if ends := re.search(r"<<\s*'?(\w+)'?", whole[0]):
            for more in lines:
                whole.append(more)
                if more == ends[1]:
                    break
        out.append("\n".join(whole))
    return out


def rendered(text: str) -> str:
    """The page with what really comes out in each block."""
    out, end, church, tops = [], 0, None, []
    try:
        for found in MARK.finditer(text):
            kind, said, block = found[1], (found[2] or "").strip(), found[3]
            out.append(text[end:found.start()])
            end = found.end()
            if kind == "church":
                tops.append(Path(tempfile.mkdtemp(prefix="hood-")))
                wanted = _wanted(said)
                church = make(wanted.pop("name"), tops[-1], **wanted)
            elif church is None:
                raise Wrong("the page has no <!-- church: NAME --> before its first command")
            elif kind == "clock":
                much = re.fullmatch(r"\+(\d+) (minute|hour|day)s?", said)
                if not much:
                    raise Wrong(f"<!-- clock: {said} --> is written like `+3 days`")
                church.later(**{f"{much[2]}s": int(much[1])})
            elif kind == "hidden":
                for command in filter(None, map(str.strip, said.splitlines())):
                    church.run(command)
            if kind:
                out.append(found[0])
                continue
            shown = []
            for command in commands(block):
                said, code = church.run(command)
                shown += [f"$ {command}", *([said] if said else []), *([f"[exit {code}]"] if code else [])]
            if any(line.startswith("```") for part in shown for line in part.splitlines()):
                raise Wrong(f"what comes out has a line with ``` in it, which would end the block: {commands(block)}. Show a part of it, with sed or grep")
            out.append("```console\n" + "\n".join(shown) + "\n```")
        out.append(text[end:])
        return "".join(out)
    finally:
        for top in tops:
            shutil.rmtree(top, ignore_errors=True)


def alike(text: str) -> str:
    return HASH.sub("(hash)", text)


def differs(page: Path) -> str:
    """What the page says and is not so, as a diff; "" when it is true."""
    import difflib

    was = page.read_text(encoding="utf-8")
    if not re.search(r"^```console$", was, re.M):
        return ""
    now = rendered(was)
    if alike(was) == alike(now):
        return ""
    return "\n".join(difflib.unified_diff(alike(was).splitlines(), alike(now).splitlines(), "the page", "what comes out", lineterm="", n=2))


INDEX = REPO / "docs" / "under-the-hood.md"
KINDS = (("Concepts", ""), ("Commands", "commands"), ("Providers", "providers"))


def index() -> str:
    """docs/under-the-hood.md: every page, by its heading and the line below it."""
    out = [INDEX.read_text(encoding="utf-8").partition("## Concepts")[0].rstrip() if INDEX.exists() else "# Under the hood", ""]
    for title, folder in KINDS:
        out += [f"## {title}", ""]
        for page in sorted((PAGES / folder).glob("*.md")):
            lines = [line for line in page.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("<!--")]
            if len(lines) < 2 or not lines[0].startswith("# "):
                raise Wrong(f"{page.relative_to(REPO)} begins with `# Title`, and then a line that says what it is about")
            out.append(f"- [{lines[0][2:].strip()}](under-the-hood/{page.relative_to(PAGES).as_posix()}): {lines[1].strip()}")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def _called(page: Path) -> str:
    return page.relative_to(REPO).as_posix() if page.is_relative_to(REPO) else str(page)


def main(args: list[str]) -> int:
    if args == ["--index"]:
        INDEX.write_text(index(), encoding="utf-8", newline="\n")
        print(f"wrote {_called(INDEX)}")
        return 0
    if args[:1] == ["--try"]:
        top = Path(tempfile.mkdtemp(prefix="hood-"))
        church = make(top=top, **_wanted(" ".join(args[1:]) or "small"))
        (top / "env").write_text("".join(f"export {k}={json.dumps(v)}\n" for k, v in church.env.items()) + f"cd {church.home}\n")
        print(f"A church to look around in. In a shell of its own:\n  . {top}/env\nThe clock stands still at {church.env['GIT_AUTHOR_DATE']}: write another time in $HOOD/clock. It is in the machine's folder for temporary things, and can stay there.")
        return 0
    write = "--write" in args
    pages = [Path(a).resolve() for a in args if not a.startswith("--")] or sorted(PAGES.rglob("*.md"))
    bad = 0
    for page in pages:
        try:
            if write:
                was = page.read_text(encoding="utf-8")
                now = rendered(was) if re.search(r"^```console$", was, re.M) else was
                if alike(now) != alike(was):  # a digest alone is no reason to write a page again
                    page.write_text(now, encoding="utf-8", newline="\n")
                print(f"{_called(page)}: {'written' if alike(now) != alike(was) else 'as it was'}")
            elif said := differs(page):
                bad += 1
                print(f"{_called(page)} is not true any more. To put in what comes out: uv run python -m tests.hood --write {_called(page)}\n{said}\n")
            else:
                print(f"{_called(page)}: true")
        except (Wrong, subprocess.TimeoutExpired) as wrong:
            bad += 1
            print(f"{_called(page)}: {wrong}")
    return 1 if bad else 0
