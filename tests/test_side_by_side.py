"""Steps done at the same time: both land, one failing does not lose the other, and what
reaches outside is done by itself."""

import json
import os
import re
import subprocess
import sys
import threading
import time

import pytest

from conftest import loudness, REPO, ended, file, put_file, steps

FLOW = '''title = "S"
expects = ["title", "recording", "picture"]
[steps.level]
tool = "level-audio"
[steps.transcribe]
tool = "transcribe"
[steps.subtitles]
tool = "make-subtitles"
[steps.video]
tool = "make-video"
after = ["level"]
'''
WORDS = {"model": "m", "duration": 60.0, "segments": [[0.0, 4.0, "Good morning, church."]]}


@pytest.fixture
def two(church, monkeypatch):
    """A sermon whose level and transcribe steps each wait for the other to have begun."""
    from kit import machine, runner, tools

    monkeypatch.setattr(machine, "at_once", lambda: 2)
    monkeypatch.setattr(tools, "lacking", lambda *a, **k: [])
    church.flow("s", FLOW)
    record = church.sermon(flow="s", picture={"url": "https://example.org/a.jpg"})
    work = church.home / "work" / record["id"]
    work.mkdir(parents=True)
    (work / "a.mp3").write_bytes(b"sound")
    put_file(record, "recording", {"file": "a.mp3", "original": "a.mp3", "kind": "audio", "duration": 60.0, "fingerprint": "sha256:1"})
    church.records.save(record)
    church.met = threading.Barrier(2, timeout=20)
    church.does = {}
    church.at_the_time = []

    def module(tool):
        class Module:
            @staticmethod
            def run(job):
                church.at_the_time.append((job.step, threading.current_thread() is threading.main_thread()))
                job.log("at work")
                return church.does[job.step](job)
        return Module

    monkeypatch.setattr(runner.tools, "module", module)

    def level(job):
        church.met.wait()
        file = job.work / "leveled.mp3"
        file.write_bytes(b"level")
        return {"loudness": -16.0, "recording": {"file": str(file), "kind": "audio", "duration": 60.0}}

    def video(job):
        file = job.work / "video.mp4"
        file.write_text(job.needs["recording"]["file"])
        return {"video": {"file": str(file)}}

    def subtitles(job):
        file = job.work / "subtitles.srt"
        file.write_text("1")
        return {"subtitles": {"file": str(file)}}

    church.does.update(level=level, transcribe=lambda job: (church.met.wait(), {"transcript": WORDS})[1], video=video, subtitles=subtitles)
    church.id = record["id"]
    return church


def test_two_steps_finishing_together_both_land_in_the_record(two, capsys):
    from kit import runner

    together, real = threading.Barrier(2, timeout=20), runner.accept

    def accept(job, *args, **how):  # both hand in at the same moment
        if job.step in ("level", "transcribe"):
            together.wait()
        return real(job, *args, **how)

    runner.accept = accept
    try:
        code, said = two.kit("go", capsys=capsys)
    finally:
        runner.accept = real
    assert code == 0 and "ran 4 steps" in said, said
    record = two.records.read(two.id)
    assert set(steps(record)) == {"level", "transcribe", "subtitles", "video"} and ended(record)
    assert file(record, "recording")["file"] == "leveled.mp3" and record["transcript"] and loudness(record) == -16.0
    # Every line says which step it is from.
    assert "  level: at work" in said and "  transcribe: at work" in said and re.search(r"  transcribe: transcript: saved", said), said


def test_one_failing_does_not_lose_the_other(two, capsys):
    def broken(job):
        two.met.wait()
        raise RuntimeError("the disk is full")

    two.does["level"] = broken
    code, said = two.kit("go", capsys=capsys)
    record = two.records.read(two.id)
    assert code == 1 and "level: RuntimeError: the disk is full" in said and "1 did not finish" in said, said
    assert record["transcript"] and file(record, "recording")["file"] == "a.mp3" and "level" not in steps(record)
    assert "subtitles" in steps(record)


def test_what_a_person_gives_meanwhile_is_kept(two, capsys):
    from kit import records

    def level(job):
        other = records.read(two.id)  # another window: a person corrects the title
        records.put(other, "title", "The Vine", by="person")
        records.save(other)
        two.met.wait()  # the transcribing has begun, and neither has handed in
        return {"loudness": -16.0, "recording": {"file": job.needs["recording"]["file"], "kind": "audio", "duration": 60.0}}

    two.does["level"] = level
    two.kit("go", capsys=capsys)
    record = two.records.read(two.id)
    assert record["title"] == "The Vine" and record["transcript"] and loudness(record) == -16.0


def test_a_churchs_own_program_and_anything_that_reaches_outside_is_done_by_itself(two, capsys):
    from kit import runner

    two.met = threading.Barrier(1)
    two.write("custom/tasks/look.json", '{"title": "Look", "about": "L.", "needs": ["recording"]}')
    two.own_tool("send-it", 'task = "custom-look"\nkind = "program"\ntitle = "Own"\nabout = "O."\n', "def run(job): return {}")
    two.flow("s", FLOW + '[steps.own]\ntool = "custom-send-it"\n')
    two.does["own"] = lambda job: {}
    two.kit("go", capsys=capsys)
    assert ("own", True) in two.at_the_time and ("level", False) in two.at_the_time
    steps = two.flows.get("s").steps
    assert not runner._beside(steps["own"])
    assert runner._in_the_way(steps["level"], steps["video"]) and not runner._in_the_way(steps["level"], steps["transcribe"])


def test_how_many_at_once_is_the_machines_unless_the_church_says(church, monkeypatch):
    from kit import machine, settings

    monkeypatch.setattr(machine, "processors", lambda: 4)
    assert (machine.at_once(), machine.threads()) == (2, 4)
    with machine.doing("level"), machine.doing("transcribe"):
        assert (machine.threads(), machine.threads(most=True)) == (2, 3)
    monkeypatch.setattr(machine, "processors", lambda: 3)
    assert machine.at_once() == 1
    toml = church.home / "church.toml"
    toml.write_text(toml.read_text() + "\n[work]\nat_once = 3\n")
    settings.settings.cache_clear()
    assert machine.at_once() == 3
    toml.write_text(toml.read_text().replace("at_once = 3", "at_once = 0"))
    with pytest.raises(SystemExit, match="a whole number such as 1 or 2"):
        settings.load(toml)


def test_ffmpeg_is_given_its_share_of_the_processors_and_no_more(church, monkeypatch, tmp_path):
    import subprocess

    from kit import machine, media

    told = []
    real = subprocess.Popen
    monkeypatch.setattr(media, "need", lambda name: name)
    monkeypatch.setattr(media.subprocess, "Popen", lambda args, **how: told.append(args) or real(["true"], **how))
    monkeypatch.setattr(machine, "processors", lambda: 6)
    media.run_ffmpeg("-i", "a.mp3", str(tmp_path / "b.mp3"))
    with machine.doing("level"), machine.doing("video"):
        media.run_ffmpeg("-i", "a.mp3", str(tmp_path / "b.mp3"))
    for args, share in zip(told, ("6", "3"), strict=True):
        assert args[args.index("-filter_threads") + 1] == share and args[-3:-1] == ["-threads", share] and args[-1].endswith(".mp3")


def slow(church, name, task, code):
    church.own_tool(name, f'task = "{task}"\nkind = "program"\ntitle = "{name}"\nabout = "A."\n',
                    "import time\nfrom kit import ROOT, runner\ndef wait():\n    (ROOT / 'began').write_text('')\n"
                    "    for _ in range(400):\n        if (ROOT / 'set').exists():\n            return\n        time.sleep(0.05)\n" + code)


@pytest.mark.parametrize("name, task, code", [
    ("reply", "custom-reply", "def run(job):\n    wait()\n    raise runner.NotYet('nobody has answered')\n"),
    ("push", "save-the-work", "def run_all(job):\n    job.mark_done()\n    wait()\n    return {}\n"),
    ("broken", "save-the-work", "def run_all(job):\n    job.mark_done()\n    wait()\n    job.unmark()\n    raise SystemExit('no')\n"),
])
def test_what_a_person_sets_in_another_window_is_never_written_over(church, capsys, name, task, code):
    """A step that says "not yet", or sends, writes only its own entry, on the record as it is then."""
    church.write("custom/tasks/reply.json", json.dumps({"title": "R", "about": "R.", "needs": ["date"], "may_give": ["description"]}))
    slow(church, name, task, code)
    church.flow("s", f'title = "S"\nexpects = ["date"]\n[steps.it]\ntool = "custom-{name}"\n')
    sermon = church.sermon(flow="s")["id"]
    going = subprocess.Popen([sys.executable, "-m", "kit", "go"], cwd=REPO, env={**os.environ, "KIT_HOME": str(church.home), "PYTHONPATH": str(REPO)},
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        for _ in range(400):
            if (church.home / "began").exists() or going.poll() is not None:
                break
            time.sleep(0.05)
        assert church.kit("set", sermon, "title", "The Vine", capsys=capsys)[0] == 0
    finally:
        (church.home / "set").write_text("")
        said = going.communicate(timeout=30)[0]
    record = church.records.read(sermon)
    assert record["title"] == "The Vine", said
    assert ("done" in steps(record).get("it", {})) == (name == "push"), said
    assert ("nobody has answered" in church.kit("next", capsys=capsys)[1]) == (name == "reply")


def test_a_sermon_is_not_renamed_while_a_step_works_in_its_folder(two, capsys):
    record = two.records.read(two.id)
    record.work["stand_in_id"] = True
    del record["title"]
    two.records.save(record)

    def level(job):
        two.met.wait()
        for _ in range(200):  # the transcribing has been written down
            if "transcript" in two.records.read(two.id):
                break
            time.sleep(0.05)
        code, said = two.kit("set", two.id, "title", "The Vine")
        assert code == 0 and job.work.is_dir()
        file = job.work / "leveled.mp3"
        file.write_bytes(b"level")
        return {"loudness": -16.0, "recording": {"file": str(file), "kind": "audio", "duration": 60.0}}

    two.does.update(level=level)
    code, said = two.kit("go", capsys=capsys)
    assert code == 0, said
    (record,) = two.records.every()
    assert record["id"] == "2026-03-08-the-vine" and two.records.ids_before(record) == [two.id] and "its id is now" in said, said
    assert [p.name for p in (two.home / "work").iterdir() if p.name not in ("_kit", "dropped")] == [record["id"]]
    assert two.records.recording_path(record) and two.records.has(record, "transcript") and two.records.has(record, "video")


def kit_process(church, *args):
    return subprocess.Popen([sys.executable, *args], cwd=REPO, env={**os.environ, "KIT_HOME": str(church.home), "PYTHONPATH": str(REPO)},
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def until(true):
    for _ in range(600):
        if true():
            return
        time.sleep(0.05)
    raise AssertionError("waited too long")


@pytest.mark.parametrize("together", [False, True])
def test_two_runs_at_once_never_do_a_step_twice(church, capsys, together):
    """The second says that it is being done elsewhere, and goes on with the rest."""
    log = "    with open(ROOT / 'did.txt', 'a') as log:\n        log.write(job.step + '\\n')\n"
    if together:
        slow(church, "post", "save-the-work", f"def run_all(job):\n{log}    wait()\n    return {{}}\n")
    else:
        church.write("custom/tasks/post.json", json.dumps({"title": "P", "about": "P.", "needs": ["date"]}))
        slow(church, "post", "custom-post", f"def run(job):\n{log}    wait()\n    return {{}}\n")
    church.write("custom/tasks/other.json", json.dumps({"title": "O", "about": "O.", "needs": ["title"]}))
    church.own_tool("other", 'task = "custom-other"\nkind = "program"\ntitle = "O"\nabout = "O."\n',
                    f"from kit import ROOT\ndef run(job):\n    if not (ROOT / 'may').exists():\n        raise SystemExit('not now')\n{log}    return {{}}\n")
    church.flow("s", 'title = "S"\nexpects = ["date", "title"]\n[steps.post]\ntool = "custom-post"\n[steps.other]\ntool = "custom-other"\n')
    sermon = church.sermon(flow="s")["id"]
    first = kit_process(church, "-m", "kit", "go")
    try:
        until(lambda: (church.home / "began").exists() or first.poll() is not None)
        (church.home / "may").write_text("")
        code, said = church.kit("go", capsys=capsys)
        assert code == 0 and "post: being done just now by another run" in said and "ran 1 steps" in said, said
        code, said = church.kit("do", sermon, "post", capsys=capsys)
        assert code == 1 and "being done just now by another run" in said, said
    finally:
        (church.home / "set").write_text("")
        said = first.communicate(timeout=60)[0]
    assert sorted((church.home / "did.txt").read_text().split()) == ["other", "post"], said
    done = steps(church.records.read(sermon))
    assert "post" in done and "other" in done, said


def test_a_lock_goes_when_its_process_is_killed(church):
    from kit import locks

    code = "from kit import locks\nimport time\nheld = locks.take('a sermon', 'post')\nprint('has it', flush=True)\ntime.sleep(60)\n"
    other = kit_process(church, "-c", code)
    try:
        assert "has it" in other.stdout.readline()
        assert locks.take("a sermon", "post") is None and locks.busy("a sermon") and not locks.busy("another")
        assert (held := locks.take("a sermon", "slide")) is not None
        locks.let_go(held)
    finally:
        other.kill()
        other.communicate()
    assert (held := locks.take("a sermon", "post")) is not None
    assert locks.busy("a sermon")  # held by this process: another thread is kept out as well
    locks.let_go(held)
    assert not locks.busy("a sermon")


def test_the_lock_on_windows(church, monkeypatch):
    """The same calls through msvcrt, with a stand-in that behaves as Windows' own does."""
    from types import SimpleNamespace

    from kit import locks

    taken = {}

    def locking(fd, mode, size):
        at = os.fstat(fd).st_ino
        assert size == 1 and os.lseek(fd, 0, os.SEEK_CUR) == 0  # the same byte each time
        if mode == "unlock":
            assert taken.pop(at) == fd
        elif at in taken:
            raise OSError(13, "Permission denied")
        else:
            taken[at] = fd

    monkeypatch.setattr(locks, "fcntl", None)
    monkeypatch.setattr(locks, "msvcrt", SimpleNamespace(locking=locking, LK_NBLCK="take", LK_UNLCK="unlock"), raising=False)
    held = locks.take("a sermon", "post")
    assert locks.take("a sermon", "post") is None and locks.busy("a sermon")
    locks.let_go(held)
    assert not locks.busy("a sermon") and not taken


def test_two_processes_writing_one_sermon_lose_nothing(church):
    church.sermon(work={"flows": {"weekly": {}}})
    code = ("import sys\nfrom kit import records\nID = '2026-03-08-the-good-shepherd'\nfor i in range(100):\n"
            "    records.jot(records.read(ID), 'weekly', sys.argv[1] + str(i), asked='x')\n"
            "    with records.BOOKS:\n        record = records.read(ID)\n        record.setdefault('topics', []).append(sys.argv[1] + str(i))\n"
            "        records.save(record)\n")
    both = [kit_process(church, "-c", code, name) for name in "ab"]
    said = [p.communicate(timeout=60)[0] for p in both]
    record = church.records.read("2026-03-08-the-good-shepherd")
    assert said == ["", ""] and len(steps(record)) == 200 and len(record["topics"]) == 200
    assert not list(church.home.rglob("*.tmp"))


def test_two_people_setting_two_pieces_at_once_both_count(church):
    sermon = church.sermon()["id"]
    pieces = {"title": "The Vine", "speaker": "The guest", "passage": "John 15:1-11", "description": "D", "summary": "S"}
    said = [p.communicate(timeout=60)[0] for p in [kit_process(church, "-m", "kit", "set", sermon, k, v) for k, v in pieces.items()]]
    record = church.records.read(sermon)
    assert {k: record.get(k) for k in pieces} == pieces, said


def test_a_long_wait_says_what_it_waits_for(church, monkeypatch, capsys):
    from kit import locks

    monkeypatch.setattr(locks, "SAYS", 0.2)
    held = locks.take("the records", "books")
    other = threading.Timer(1.0, locks.let_go, [held])
    other.start()
    locks.let_go(locks.wait("the records", "books"))
    said = capsys.readouterr().err
    assert 2 <= said.count("Waiting for the records") <= 4 and "end it" in said


@pytest.mark.skipif(sys.platform == "win32", reason="flock")
def test_a_disk_whose_locks_fail_in_a_way_not_known_is_gone_on_without(church, monkeypatch, capsys):
    import errno

    from kit import locks

    def fails(*_):
        raise OSError(errno.EINVAL, "Invalid argument")

    monkeypatch.setattr(locks.fcntl, "flock", fails)
    for _ in range(3):
        locks.let_go(locks.wait("the records", "books"))
    assert capsys.readouterr().err.count("locks do not work here") == 1
