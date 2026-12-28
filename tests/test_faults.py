"""Where the kit itself falls over: caught, kept without what is the church's, said in a few lines, and reported by one command;
and the kit's command, from a shell that has nothing on its path."""

import json
import os
import subprocess
import sys

import pytest

from conftest import REPO
from test_reports import Hub
from tests.test_people import begin, folk  # noqa: F401 (a fixture)


@pytest.fixture
def broken(folk, monkeypatch):
    """A church with an admin, in which `kit clips` falls over with something of the church's in the error."""
    begin(folk)
    hub = Hub()
    monkeypatch.setattr(folk.reports, "_open", hub.open)

    def falls(clip):
        return {"John Carter": 1}[clip["title"]]

    from kit import clips

    monkeypatch.setattr(clips, "line", falls)
    sermon = folk.records.every()[0]
    clip = folk.records.new("clip", f"{sermon['id']}-x", sermon=sermon["id"], title="Paul Reed", stretch={"start": 1.0, "end": 9.0})
    folk.records.save(clip)
    folk.hub = hub
    return folk


def fall(church, *given, typed=None):
    """What a person sees of a command that falls over. `typed`: what stood on the line, where that is more."""
    from kit import faults

    try:
        church.cli.main(list(given))
    except SystemExit:
        raise
    except Exception as err:
        church.capsys.readouterr()
        return "\n".join(faults.fell_over(err, typed or list(given)))
    raise AssertionError("it did not fall over")


def test_it_is_said_that_it_is_the_kits_and_what_to_run(broken):
    said = fall(broken, "clips")
    assert "ChurchKit itself broke here (KeyError in kit/cli.py, cmd_clips)" in said and "nothing to look for in the files" in said
    assert "Ask once: uv run kit report ask" in said  # the church was not asked yet
    broken.do("report", "answer", "yes", "--by", "ada-vale", "--way", "chat", "--words", "Yes, go ahead.")
    said = fall(broken, "clips")
    assert "The church has said yes to reports, and that yes covers this one: ask nobody. Report it now: uv run kit report fault" in said
    assert "Traceback" not in said and "Paul Reed" not in said
    assert "ChurchKit broke on" in broken.do("next")[1] and "uv run kit report fault" in broken.do("next")[1]


def test_one_command_writes_it_with_nothing_of_the_churchs_and_next_names_it_until_it_is_posted(broken):
    broken.do("report", "answer", "yes", "--by", "ada-vale", "--way", "chat", "--words", "Yes, go ahead.")
    fall(broken, "clips", typed=["clips", "Saved by Grace"])
    code, said = broken.do("report", "fault")
    assert code == 0 and "# Read this once before it is posted" in said and "Title: kit clips falls over: KeyError in kit/cli.py, cmd_clips" in said, said
    assert 'in cmd_clips' in said and "uv run kit clips ..." in said and "Paul Reed" not in said and "Saved by Grace" not in said and "may be the church's own" in said
    report = broken.reports.every()[-1]
    assert f"uv run kit report again {report['id']}" in broken.do("next")[1]
    broken.do("report", "post", report["id"])
    broken.reports._is_posted(broken.reports.get(report["id"]), "https://github.com/solafide-dev/church-kit/issues/9")
    assert "ChurchKit broke" not in broken.do("next")[1]
    assert "It is reported already: https://github.com/solafide-dev/church-kit/issues/9" in fall(broken, "clips")


def test_a_no_is_kept_to_and_one_can_be_dropped(broken):
    broken.do("report", "answer", "no", "--by", "ada-vale", "--way", "chat", "--words", "No, please don't.")
    said = fall(broken, "clips")
    assert "The church said no to reports" in said and "report fault" not in said and "ChurchKit broke" not in broken.do("next")[1]
    broken.do("report", "answer", "yes", "--by", "ada-vale", "--way", "chat", "--words", "All right then.")
    assert "ChurchKit broke" in broken.do("next")[1]
    assert "Dropped" in broken.do("report", "fault", "--drop")[1] and "ChurchKit broke" not in broken.do("next")[1]
    assert "Nothing of ChurchKit's has broken" in broken.do("report", "fault")[1]


def test_a_slip_in_a_tool_is_the_kits_and_in_the_churchs_own_tool_it_is_not(folk, monkeypatch):
    from kit import faults, tools

    begin(folk)
    folk.write("custom/tools/look/tool.py", "def run(job):\n    return {}['x']\n")
    ref = folk.records.every()[0]["id"]
    folk.do("report", "answer", "yes", "--by", "ada-vale", "--way", "chat", "--words", "Yes, go ahead.")
    tool = tools.get("custom-look")
    try:
        tools.module(tool).run(None)
    except KeyError as err:
        assert faults.in_a_step(err, tool, "look") == [] and "the church's own custom/tools/look/tool.py" in faults.fell_over(err, ["do", ref])[0]
    kits = tools.get("level-audio")
    try:
        tools.module(kits).run(None)
    except AttributeError as err:
        assert "ChurchKit itself broke here (AttributeError in tools/level-audio/tool.py" in faults.in_a_step(err, kits, "level")[0]
    try:
        raise OSError("ffmpeg stopped")
    except OSError as err:
        assert faults.in_a_step(err, kits, "level") == []  # a program that failed is told of as it is


# Starting ----------------------------------------------------------------------------------------


@pytest.fixture
def bare(tmp_path):
    """The kit's launcher in a copy of its own, with a uv that says what it was asked."""
    (tmp_path / "church/bin").mkdir(parents=True)
    script = tmp_path / "church/bin/kit"
    script.write_bytes((REPO / "bin/kit").read_bytes())
    script.chmod(0o755)
    return tmp_path


def run(where, script, **env):
    return subprocess.run([str(script), "next", "a b"], cwd=where, env={"PATH": "/usr/bin:/bin", "HOME": str(where), **env}, capture_output=True, text=True)


def uv(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('#!/bin/sh\nfor a in "$@"; do echo "<$a>"; done\n')
    path.chmod(0o755)


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has bin/kit.cmd")
def test_the_kit_starts_where_uv_is_not_on_the_path(bare):
    script = bare / "church/bin/kit"
    said = run(bare, script)
    assert said.returncode == 127 and "Install it" in said.stderr
    uv(bare / "uv/uv")  # in a folder of its own beside the church's
    assert run(bare, script).stdout.splitlines()[-3:] == ["<kit>", "<next>", "<a b>"]
    uv(bare / "far/away/uv")
    (bare / "uv/uv").unlink()
    (bare / "church/.venv").mkdir()
    (bare / "church/.venv/uv-was-here").write_text(str(bare / "far/away/uv"))
    assert "<next>" in run(bare, script).stdout  # where it was seen last
    (bare / "far/away/uv").unlink()
    uv(bare / "church/.venv/bin/python")
    assert run(bare, script).stdout.splitlines() == ["<-m>", "<kit>", "<next>", "<a b>"]


def test_what_the_kit_prints_names_the_command_that_works_here(church, tmp_path):
    out = subprocess.run([sys.executable, "-m", "kit", "people"], cwd=REPO, env={**os.environ, "KIT_HOME": str(church.home), "PYTHONPATH": str(REPO)}, capture_output=True, text=True)
    assert "uv run kit" not in out.stdout and ("bin/kit people add" in out.stdout or "bin\\kit people add" in out.stdout)
    out = subprocess.run([sys.executable, "-m", "kit", "show", "nothing"], cwd=REPO, env={**os.environ, "KIT_HOME": str(church.home), "PYTHONPATH": str(REPO)}, capture_output=True, text=True)
    assert out.returncode == 1 and "Traceback" not in out.stderr


def test_the_launcher_can_be_run_and_the_one_for_windows_is_beside_it():
    mode = subprocess.run(["git", "ls-files", "-s", "bin/kit"], cwd=REPO, capture_output=True, text=True).stdout
    assert not mode or mode.startswith("100755")
    assert "%*" in (REPO / "bin/kit.cmd").read_text()
