"""What the tests share.

`church` is a church's folder made fresh for one test. The kit works out its paths when it
is first imported, so the fixture points KIT_HOME at the new folder and imports the kit
again; a test reaches the freshly imported modules through the fixture (`church.records`,
`church.flows`) and a tool's code with `church.tool("make-subtitles")`.

Tests of plain functions that touch no files import the kit in the ordinary way.
"""

from __future__ import annotations

import importlib
import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent

CHURCH_TOML = '''schema = 2

[church]
name = "Grace Chapel"
location = "Springfield, Ohio"
timezone = "America/Chicago"
'''

TOPICS = [
    {"group": "Knowing God", "topics": [
        {"name": "Grace", "about": "God's undeserved favour.", "synonyms": ["mercy"]},
        {"name": "Prayer", "about": "Why and how we pray.", "synonyms": []},
    ]},
]

SEGMENTS = [
    [0.0, 4.0, "Good morning, church."],
    [4.5, 9.0, "Turn with me to John 10."],
    [70.0, 75.0, "The shepherd knows his sheep."],
    [140.0, 146.0, "And his sheep know his voice."],
    [200.0, 204.0, "Let us pray."],
]


def _forget_the_kit() -> None:
    for name in [n for n in sys.modules if n == "kit" or n.startswith(("kit.", "kit_tool_", "kit_check_", "kit_provider_", "kit_block_"))]:
        del sys.modules[name]


def tool(name: str):
    """A tool's own code (its tool.py), loaded the way the kit loads it."""
    from kit import tools

    return tools.module(tools.get(name))


def tool_file(name: str, file: str):
    """Another code file of a tool, beside its tool.py: tool_file("make-website", "build")."""
    return importlib.import_module(f"{tool(name).__name__}.{file}")


# What a test reads of the work on a record, from the record in hand.


def steps(record, flow: str = "") -> dict:
    """What is noted of each step of the flow it is on, or of the one it finished last."""
    from kit import flows, history, progress

    names = progress.flows(record)
    if names or flow:
        return progress.steps(record, flow or names[0])
    line = history.finished(record)
    known = flows.every().get((line or {}).get("flow", ""))
    return known and flows._kept(known, record) or flows._from_history(line)


def loudness(record) -> float | None:
    return (file(record) or {}).get("loudness")


def ended(record) -> bool:
    """Whether it has finished every flow it was on, or the one it is on."""
    from kit import flows, history, progress

    names = progress.flows(record)
    return all(flows.closed(n, record) for n in names) if names else bool(history.finished(record))


def file(record, piece: str = "recording") -> dict | None:
    from kit import flows, progress, records

    kept = records.work_folder(record) / flows.LAST  # of a sermon whose work is finished, this machine keeps it
    held = progress.file(record, piece)
    return held if held or not kept.exists() else (json.loads(kept.read_text(encoding="utf-8")).get("files") or {}).get(piece)


def put_file(record, piece: str, held: dict) -> None:
    from kit import progress

    progress.of(record).setdefault("files", {})[piece] = held


def places(record) -> dict:
    """Where it is and what was posted, by place, in one table: as format 2 had it."""
    from kit import format2

    return format2.places(record)


def put_places(record, held: dict, by: str = "person", tool: str = "") -> None:
    """Say where it is and what was posted, by place, as format 2 had it."""
    from kit import format2, records

    for piece, value in format2.answer({"places": held}, record, {}).items():
        records.put(record, piece, value, by=by, tool=tool)


def end(record, at: str = "2026-03-08T19:00:00+00:00") -> None:
    """It has finished the flow it is on."""
    from kit import flows, progress

    flows.end(progress.flows(record)[0], record, at=at)


def says(record, piece: str, by: str, tool: str = "") -> None:
    """Note who gave a piece."""
    from kit import history, progress, records

    held = progress.of(record) if piece in records.IN_THE_WORK or piece in records.work_files() else record
    history.set_source(held, piece, by, tool, at="2026-03-08T18:00:00+00:00")


def forget_questions(church, record_id: str) -> None:
    """As if nobody had kept note of what was asked."""
    record = church.records.read(record_id)
    for held in record.work["flows"].values():
        for step in [s for s, entry in held.items() if "asked" in entry]:
            for key in ("asked", "asked_about", "waits_for"):
                del held[step][key]
            if not held[step]:
                del held[step]
    church.records.save(record)


def gave(record, piece: str) -> dict:
    """What is noted of who gave a piece."""
    from kit import records

    return records.source_of(record, piece)


OLD = ("places", "recording", "video", "subtitles", "loudness", "bounds", "hidden", "altered", "duration", "published", "filled", "filed")


class Church:
    def __init__(self, home: Path):
        self.home = home

    def __getattr__(self, name: str):
        return importlib.import_module(f"kit.{name}")

    def tool(self, name: str):
        return tool(name)

    def tool_file(self, name: str, file: str):
        return tool_file(name, file)

    def write(self, where: str, text: str) -> Path:
        path = self.home / where
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        if where.startswith("custom/"):  # each kit command reads these afresh; one test is many commands
            for forget in (self.contracts.types, self.contracts.pieces, self.contracts.tasks, self.tools.every, self.providers.every):
                forget.cache_clear()
        if where == "church.toml":
            self.settings.settings.cache_clear()
        if where.startswith("config/"):
            self.tools.config.cache_clear()
        return path

    def read(self, where: str) -> str:
        return (self.home / where).read_text(encoding="utf-8")

    def flow(self, name: str, text: str):
        self.write(f"flows/{name}.toml", text)
        return self.flows.get(name)

    def own_tool(self, name: str, toml: str, code: str = "", prompt: str = "") -> None:
        """A tool of the church's own, in custom/tools/. It is called custom-<name>."""
        self.write(f"custom/tools/{name}/tool.toml", f'name = "{name}"\n' + toml)
        if code:
            self.write(f"custom/tools/{name}/tool.py", code)
        if prompt:
            self.write(f"custom/tools/{name}/prompt.md", prompt)
        self.tools.every.cache_clear()

    def sermon(self, sermon_id: str = "2026-03-08-the-good-shepherd", flow: str = "", transcript: bool = False, work: dict | None = None, **pieces):
        """A sermon's record, saved. Pieces given here are a person's word. `work` is what is
        noted of the work on it (kit.progress)."""
        pieces = {"title": "The Good Shepherd", "date": "2026-03-08", **pieces}
        if any(key in pieces for key in OLD):  # written as format 2 had it, and moved
            record = self.format3.convert({"id": sermon_id, **pieces})
        else:
            record = self.records.new("sermon", sermon_id, **pieces)
        record.work.update(work or {})
        if flow:
            record.work.setdefault("flows", {}).setdefault(flow, {})
        self.records.save(record)
        if transcript:
            self.records.put(record, "transcript", {"model": "test", "duration": 204.0, "segments": SEGMENTS}, by="tool", tool="transcribe")
            self.records.save(record)
        return record

    def steps(self, record, flow: str = "") -> dict:
        """What is noted of each step of the flow it is on, as it is on disk."""
        record = self.records.read(self.records.ref(record))
        return self.progress.steps(record, flow or self.progress.flows(record)[0])

    def kit(self, *args: str, capsys=None) -> tuple[int, str]:
        """Run a kit command in this church. Returns its exit code and what it printed."""
        try:
            self.cli.main([str(a) for a in args])
        except SystemExit as stop:
            code = stop.code if isinstance(stop.code, int) else (1 if stop.code else 0)
            said = "" if isinstance(stop.code, int) or stop.code is None else str(stop.code)
        else:
            code, said = 0, ""
        if capsys:
            caught = capsys.readouterr()
            printed, self.err = caught.out, caught.err
        else:
            printed = ""
        return code, printed + said


@pytest.fixture
def church(tmp_path, monkeypatch):
    home = tmp_path / "church"
    (home / "data").mkdir(parents=True)
    (home / "church.toml").write_text(CHURCH_TOML, encoding="utf-8")
    (home / "data" / "topics.json").write_text(json.dumps(TOPICS), encoding="utf-8")
    (home / "data" / "kit.json").write_text('{"format": 3}', encoding="utf-8")
    (home / "agent").mkdir()
    version = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    (home / "agent" / "kit-version").write_text(version + "\n", encoding="utf-8")
    monkeypatch.setenv("KIT_HOME", str(home))
    for name in ("CI", "GITHUB_ACTIONS", "KIT_QUIET"):  # the kit's own runs must not hide what a church sees
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    _forget_the_kit()
    # No test hears a recording with Whisper, whatever this machine has: a test that needs words gives them.
    from kit import edges

    monkeypatch.setattr(edges, "hear", lambda *args: None)
    # And none asks GitHub what is there, or posts there: a test that needs an answer gives it.
    from kit import reports, reports_app

    def nobody(*args, **_):
        raise AssertionError(f"a test asked GitHub: {args}")

    monkeypatch.setattr(reports, "_open", nobody)
    monkeypatch.setattr(reports_app, "_post", nobody)
    yield Church(home)
    _forget_the_kit()


needs_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
                                  reason="ffmpeg is not installed")


needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")


@pytest.fixture
def pushed(church, tmp_path):
    """The church's folder as a git repository, with somewhere on this machine to push to."""
    remote = tmp_path / "remote.git"
    begin(remote, "--bare")
    church.write(".gitignore", "work/\ndist/\n.env\n")
    begin(church.home)
    git(church.home, "config", "user.name", "A Test")
    git(church.home, "config", "user.email", "test@example.org")
    git(church.home, "config", "commit.gpgsign", "false")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-m", "The church's folder")
    git(church.home, "remote", "add", "origin", str(remote))
    git(church.home, "push", "-u", "origin", "main")
    church.write("config/github.toml", "way = \"git-push\"\n\n[setup]\ncan_push = true\n")
    church.remote = remote
    return church


@pytest.fixture
def sending(pushed, monkeypatch):
    """The same church, saving by a token to `church.github`, a GitHub on this machine."""
    from github_here import TOKEN, GitHubHere

    church = pushed
    church.write("config/github.toml", 'way = "token"\nrepository = "grace-chapel/sermons"\n\n[setup]\ncan_send = true\n')
    monkeypatch.setenv("GITHUB_TOKEN", TOKEN)
    _forget_the_kit()
    church.github = GitHubHere(church.remote)
    code = church.providers.module(church.providers.get("github"))
    monkeypatch.setattr(code, "API", church.github.address)
    monkeypatch.setattr(code, "SITE", church.github.address)
    yield church
    church.github.close()


def begin(where, *how) -> None:
    """A new repository on the branch main, in a way every git can make one."""
    subprocess.run(["git", "init", "-q", *how, str(where)], check=True, capture_output=True)
    git(where, "symbolic-ref", "HEAD", "refs/heads/main")


def git(where, *args) -> str:
    done = subprocess.run(["git", *args], cwd=where, capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()
