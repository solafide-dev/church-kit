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
    """A church with an admin, in which `churchkit clips` falls over with something of the church's in the error."""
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
    assert "Ask once: churchkit report ask" in said  # the church was not asked yet
    broken.do("report", "answer", "yes", "--by", "abe-vale", "--way", "chat", "--words", "Yes, go ahead.")
    said = fall(broken, "clips")
    assert "The church has said yes to reports, and that yes covers this one: ask nobody. Report it now: churchkit report fault" in said
    assert "Traceback" not in said and "Paul Reed" not in said
    assert "ChurchKit broke on" in broken.do("next")[1] and "churchkit report fault" in broken.do("next")[1]


def test_one_command_writes_it_with_nothing_of_the_churchs_and_next_names_it_until_it_is_posted(broken):
    broken.do("report", "answer", "yes", "--by", "abe-vale", "--way", "chat", "--words", "Yes, go ahead.")
    fall(broken, "clips", typed=["clips", "Saved by Grace"])
    code, said = broken.do("report", "fault")
    assert code == 0 and "# Read this once before it is posted" in said and "Title: churchkit clips falls over: KeyError in kit/cli.py, cmd_clips" in said, said
    assert 'in cmd_clips' in said and "churchkit clips ..." in said and "Paul Reed" not in said and "Saved by Grace" not in said and "may be the church's own" in said
    report = broken.reports.every()[-1]
    assert f"churchkit report again {report['id']}" in broken.do("next")[1]
    broken.do("report", "post", report["id"])
    broken.reports._is_posted(broken.reports.get(report["id"]), "https://github.com/solafide-dev/church-kit/issues/9")
    assert "ChurchKit broke" not in broken.do("next")[1]
    assert "It is reported already: https://github.com/solafide-dev/church-kit/issues/9" in fall(broken, "clips")


def test_a_no_is_kept_to_and_one_can_be_dropped(broken):
    broken.do("report", "answer", "no", "--by", "abe-vale", "--way", "chat", "--words", "No, please don't.")
    said = fall(broken, "clips")
    assert "The church said no to reports" in said and "report fault" not in said and "ChurchKit broke" not in broken.do("next")[1]
    broken.do("report", "answer", "yes", "--by", "abe-vale", "--way", "chat", "--words", "All right then.")
    assert "ChurchKit broke" in broken.do("next")[1]
    assert "Dropped" in broken.do("report", "fault", "--drop")[1] and "ChurchKit broke" not in broken.do("next")[1]
    assert "Nothing of ChurchKit's has broken" in broken.do("report", "fault")[1]


def test_a_slip_in_a_tool_is_the_kits_and_in_the_churchs_own_tool_it_is_not(folk, monkeypatch):
    from kit import faults, tools

    begin(folk)
    folk.write("custom/tools/look/tool.py", "def run(job):\n    return {}['x']\n")
    ref = folk.records.every()[0]["id"]
    folk.do("report", "answer", "yes", "--by", "abe-vale", "--way", "chat", "--words", "Yes, go ahead.")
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
    """The kit's launcher in a copy of its own, with nothing on the path and no way to the internet."""
    (tmp_path / "church/kit").mkdir(parents=True)
    (tmp_path / "church/kit/start.py").write_text("")
    script = tmp_path / "church/churchkit"
    script.write_bytes((REPO / "churchkit").read_bytes())
    script.chmod(0o755)
    (tmp_path / "bin").mkdir()
    program(tmp_path / "bin/curl", "exit 7")
    program(tmp_path / "bin/wget", "exit 4")
    return tmp_path


def run(where, script, **env):
    return subprocess.run([str(script), "next", "a b"], cwd=where, env={"PATH": f"{where}/bin:/usr/bin:/bin", "HOME": str(where), **env}, capture_output=True, text=True)


def program(path, does='for a in "$@"; do echo "<$a>"; done'):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!/bin/sh\n{does}\n")
    path.chmod(0o755)


unix = pytest.mark.skipif(sys.platform == "win32", reason="Windows has churchkit.cmd")


@unix
def test_churchkit_starts_where_uv_is_not_on_the_path(bare):
    script = bare / "church/churchkit"
    said = run(bare, script)
    assert said.returncode == 127 and "could not get uv" in said.stderr
    program(bare / "uv/uv")  # in a folder of its own beside the church's
    assert run(bare, script).stdout.splitlines()[-3:] == ["<kit>", "<next>", "<a b>"]
    program(bare / "far/away/uv")
    (bare / "uv/uv").unlink()
    (bare / "church/.venv").mkdir()
    (bare / "church/.venv/uv-was-here").write_text(str(bare / "far/away/uv"))
    (bare / "church/.venv/kit-extras").write_text("--extra services --extra youtube")
    assert run(bare, script).stdout.splitlines()[-7:] == ["<--extra>", "<services>", "<--extra>", "<youtube>", "<kit>", "<next>", "<a b>"]  # where it was seen last, with what was fetched
    (bare / "far/away/uv").unlink()
    program(bare / "church/.venv/bin/python")
    assert run(bare, script).stdout.splitlines() == ["<-m>", "<kit>", "<next>", "<a b>"]


@unix
def test_churchkit_gets_uv_where_there_is_none(bare):
    program(bare / "bin/curl", """echo 'mkdir -p "$UV_UNMANAGED_INSTALL"; printf "#!/bin/sh\\necho got \\$*\\n" > "$UV_UNMANAGED_INSTALL/uv"; chmod +x "$UV_UNMANAGED_INSTALL/uv"'""")
    said = run(bare, bare / "church/churchkit")
    assert said.returncode == 0 and "kit next a b" in said.stdout and "This happens once" in said.stderr
    assert (bare / "church/work/_kit/uv/uv").exists() and "getting" not in run(bare, bare / "church/churchkit").stderr


@pytest.fixture
def path(monkeypatch, tmp_path):
    from kit import start

    home = tmp_path / "home"
    (home / ".local/bin").mkdir(parents=True)
    monkeypatch.setattr(start.Path, "home", classmethod(lambda cls: home))
    monkeypatch.setenv("PATH", f"/usr/bin{os.pathsep}/bin")
    monkeypatch.chdir(tmp_path)
    start.command.cache_clear()
    yield home / ".local/bin"
    start.command.cache_clear()


@unix
def test_churchkit_is_put_on_a_path_that_is_there_and_printed_as_it_can_be_typed(path, monkeypatch, tmp_path):
    from kit import start

    assert "No folder of yours is on the path" in start.put_on_the_path()[1]
    assert start.as_typed("Run churchkit next, or `churchkit people add`; never ./churchkit twice.") == "Run ./churchkit next, or `./churchkit people add`; never ./churchkit twice."
    shown = f"Title: churchkit map falls over\n{'~' * 60}\nchurchkit map ...\n{'~' * 60}\nchurchkit report post 1"
    assert start.as_typed(shown) == shown.replace("churchkit report", "./churchkit report")  # a report is shown as it is posted
    monkeypatch.setenv("PATH", f"/usr/bin{os.pathsep}{path}")
    where, said = start.put_on_the_path()
    assert where == path / "churchkit" and "works from any folder" in said and start.as_typed("churchkit next") == "churchkit next"
    assert start.put_on_the_path() == (where, "")  # at any time
    other = tmp_path / "other"  # another church's folder: there it is that church's
    (other / "kit").mkdir(parents=True)
    (other / "kit/start.py").write_text("")
    (other / "sub").mkdir()
    program(other / "churchkit")
    assert subprocess.run([str(where), "next"], cwd=other / "sub", env={"PATH": "/usr/bin:/bin"}, capture_output=True, text=True).stdout == "<next>\n"
    where.write_text("#!/bin/sh\necho mine\n")
    assert start.put_on_the_path()[0] is None and "mine" in where.read_text()  # another program of that name stays


def test_what_a_job_needs_is_fetched_once_and_kept(monkeypatch, tmp_path):
    from kit import start

    here, ran = {"yt_dlp"}, []
    (tmp_path / "uv").write_text("")
    (tmp_path / ".venv").mkdir()
    monkeypatch.setattr(start, "_here", lambda module: module in here)
    monkeypatch.setattr(start, "VENV", tmp_path / ".venv")
    monkeypatch.setattr(start, "EXTRAS", tmp_path / ".venv/kit-extras")
    monkeypatch.setenv("UV", str(tmp_path / "uv"))
    monkeypatch.delenv("CI", raising=False)

    def runs(command, **_):
        ran.append(command)
        here.add("typst")
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(start.subprocess, "run", runs)
    assert not start.need("typst") and not ran  # a test, or a program that uses the kit, fetches nothing
    monkeypatch.setattr(start, "running", True)
    monkeypatch.setattr(start.sys, "stderr", open(tmp_path / "err", "w"))
    assert start.need("typst") and start.need("typst") and len(ran) == 1
    assert "--inexact" in ran[0] and ran[0][-4:] == ["--extra", "youtube", "--extra", "services"]
    assert (tmp_path / ".venv/kit-extras").read_text() == "--extra services --extra youtube"
    assert not start.need("nothing_of_ours")


def test_no_command_that_falls_over_prints_a_page_of_code(church):
    out = subprocess.run([sys.executable, "-m", "kit", "people"], cwd=REPO, env={**os.environ, "KIT_HOME": str(church.home), "PYTHONPATH": str(REPO)}, capture_output=True, text=True)
    assert "uv run kit" not in out.stdout and "churchkit people add" in out.stdout
    out = subprocess.run([sys.executable, "-m", "kit", "show", "nothing"], cwd=REPO, env={**os.environ, "KIT_HOME": str(church.home), "PYTHONPATH": str(REPO)}, capture_output=True, text=True)
    assert out.returncode == 1 and "Traceback" not in out.stderr


def test_the_launcher_can_be_run_and_the_one_for_windows_is_beside_it():
    mode = subprocess.run(["git", "ls-files", "-s", "churchkit"], cwd=REPO, capture_output=True, text=True).stdout
    assert not mode or mode.startswith("100755")
    assert "%*" in (REPO / "churchkit.cmd").read_text()
