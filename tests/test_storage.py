"""Storage: a flow that starts from the newest recording in the church's Drive folder and
ends by filing it in the done folder.

Nothing here reaches Google: the Drive script's one request is replaced by a fake
script that keeps two folders in memory.
"""

import base64
import shlex

import pytest

from conftest import file, needs_ffmpeg

FLOW = '''title = "From Drive"

[steps.take]
tool = "take-from-storage"

[steps.file]
tool = "file-in-storage"
after = ["take"]
'''
DRIVE = 'way = "apps-script"\ninbox = "Sermon uploads"\ndone = "Sermon uploads/Done"\n\n[setup]\nscript_works = true\n'


class FakeScript:
    """The church's Drive script, as providers/drive/apps-script.gs answers."""

    def __init__(self, files: dict[str, bytes]):
        self.inbox = {f"id-{n}": (name, data, f"2026-03-0{n}T12:00:00Z") for n, (name, data) in enumerate(files.items(), 1)}
        self.done: dict = {}
        self.asked: list[str] = []

    def __call__(self, settings, **what):
        self.asked.append(what["action"])
        if what["action"] == "check":
            return {"ok": True, "inbox": "Sermon uploads", "done": "Done"}
        if what["action"] == "list":
            return {"ok": True, "files": [{"id": i, "name": n, "size": len(d), "modified": m} for i, (n, d, m) in self.inbox.items()]}
        if what["id"] not in self.inbox:
            raise SystemExit("The church's Drive script refused: that file is not in the arrivals folder.")
        if what["action"] == "read":
            data = self.inbox[what["id"]][1][what["start"]:what["start"] + 4]  # small parts, so it takes several
            return {"ok": True, "data": base64.b64encode(data).decode()}
        if what["action"] == "file":
            self.done[what["id"]] = self.inbox.pop(what["id"])
            return {"ok": True}
        raise AssertionError(what)


def set_up(church, monkeypatch, files):
    church.write("config/drive.toml", DRIVE)
    monkeypatch.setenv("DRIVE_SCRIPT_URL", "https://script.google.com/macros/s/test/exec")
    script = FakeScript(files)
    drive = church.providers.module(church.providers.get("drive"))
    monkeypatch.setattr(drive, "ask", script)
    monkeypatch.setattr(church.media, "probe", lambda path: {"kind": "audio", "duration": 1800.0})
    return church.flow("drive", FLOW), script


def test_drive_offers_storage_and_needs_its_folders_named(church, capsys):
    drive = church.providers.get("drive")
    assert drive.problems == [] and drive.offers("storage", "fetch") and drive.offers("storage", "file")
    assert [w.name for w in drive.ways] == ["built-in", "website", "apps-script"]
    church.write("config/drive.toml", 'way = "website"\n')
    lacking = "\n".join(church.providers.lacking(drive, None, "storage", "storage.fetch"))
    assert "The setting 'inbox' is filled in" in lacking and "The setting 'done' is filled in" in lacking
    # Both tools find the one provider that offers storage by themselves.
    for name in ("take-from-storage", "file-in-storage"):
        tool = church.tools.get(name)
        assert tool.problems == [] and church.tools.provider_of(tool).name == "drive"


@needs_ffmpeg
def test_a_week_starts_from_the_newest_recording_in_drive_and_ends_by_filing_it(church, capsys, monkeypatch):
    flow, script = set_up(church, monkeypatch, {"2026-03-01 Old one.mp3": b"old sermon", "2026-03-08 Sunday.mp3": b"new sermon!",
                                                 "notes.txt": b"not a recording"})
    code, said = church.kit("start", "drive", capsys=capsys)
    assert code == 0 and "1 new" in said, said
    record = church.records.every()[0]
    assert file(record, "recording")["original"] == "2026-03-08 Sunday.mp3" and record["date"] == "2026-03-08"
    assert (church.home / "work" / "from-storage" / "2026-03-08 Sunday.mp3").read_bytes() == b"new sermon!"
    assert script.asked.count("read") == 3  # in parts

    # Run again: the newest is taken in already, so the next newest is the one.
    code, said = church.kit("start", "drive", capsys=capsys)
    assert "1 new" in said and {file(r, "recording")["original"] for r in church.records.every()} == {
        "2026-03-08 Sunday.mp3", "2026-03-01 Old one.mp3"}
    code, said = church.kit("start", "drive", capsys=capsys)
    assert "0 new" in said  # nothing left waiting

    code, said = church.kit("do", record["id"], "file", capsys=capsys)
    assert code == 0, said
    record = church.records.read(record["id"])
    assert church.records.recordings(record)[0]["filed"] and [n for n, _, _ in script.done.values()] == ["2026-03-08 Sunday.mp3"]
    assert church.flows.state(flow, record)["file"]["state"] == "done"

    # `churchkit providers` says Drive is how this church's storage is reached, and why.
    code, said = church.kit("providers", capsys=capsys)
    assert "storage      drive" in said and "the only provider that offers storage.fetch" in said


def test_a_recording_already_filed_is_not_moved_twice(church, capsys, monkeypatch):
    _, script = set_up(church, monkeypatch, {"a.mp3": b"x"})
    drive = church.providers.module(church.providers.get("drive"))
    settings = church.providers.settings_for(church.providers.get("drive"))
    drive.apps_script_storage_file(settings, name="a.mp3", log=lambda *_: None)
    with pytest.raises(SystemExit, match="may have been filed already"):
        drive.apps_script_storage_file(settings, name="a.mp3", log=lambda *_: None)


@needs_ffmpeg
def test_with_the_website_the_agent_fetches_and_the_kit_begins_the_sermon(church, capsys, monkeypatch):
    church.write("config/drive.toml", 'way = "website"\ninbox = "Sermon uploads"\ndone = "Sermon uploads/Done"\n')
    church.write("resources/drive/notes.md", "The uploads folder is under Shared with me.\n")
    monkeypatch.setattr(church.media, "probe", lambda path: {"kind": "video", "duration": 1800.0})
    church.flow("drive", FLOW)
    code, said = church.kit("start", "drive", capsys=capsys)
    assert code != 0 and "This one is the agent's" in said
    job = (church.home / "work" / "_kit" / "take" / "job.md").read_text(encoding="utf-8")
    assert "Never take in the same recording twice." in job  # the sermon side
    assert "drive.google.com" in job and "\"Sermon uploads\"" in job and "Download anyway" in job  # the way in
    assert "Shared with me." in job and "fetched.json" in job  # the church's notes, and what to hand back

    (church.home / "work" / "from-storage" / "Sunday.mp4").write_bytes(b"video")
    church.write("work/from-storage/fetched.json", '{"file": "work/from-storage/Sunday.mp4", "original": "Sunday.mp4"}')
    code, said = church.kit("start", "drive", capsys=capsys)
    assert code == 0 and "1 new" in said, said
    assert file(church.records.every()[0], "recording")["original"] == "Sunday.mp4"

    # Filing is then the agent's job too, with the recording's name in it.
    record = church.records.every()[0]
    code, said = church.kit("do", record["id"], "file", capsys=capsys)
    job = (church.home / "work" / record["id"] / "file" / "job.md").read_text(encoding="utf-8")
    assert "`Sunday.mp4`" in job and "never copy it" in job and "Move to bin" in job


@needs_ffmpeg
def test_when_the_script_fails_the_agent_is_given_the_repair_and_the_fallback(church, capsys, monkeypatch):
    church.write("config/drive.toml", DRIVE.replace('[setup]', 'fallback = ["website"]\n\n[setup]') + "trial = true\n")
    monkeypatch.setenv("DRIVE_SCRIPT_URL", "https://script.google.com/macros/s/test/exec")
    drive = church.providers.module(church.providers.get("drive"))

    def broken(settings, **what):
        raise SystemExit("The church's Drive script answered 404. The address is wrong.")

    monkeypatch.setattr(drive, "ask", broken)
    church.flow("drive", FLOW)
    code, said = church.kit("start", "drive", capsys=capsys)
    assert code != 0 and "failed: The church's Drive script answered 404" in said
    job = (church.home / "work" / "_kit" / "take" / "job.md").read_text(encoding="utf-8")
    assert "Repair it." in job and "website" in job and "drive.google.com" in job


def test_the_check_asks_the_script_and_changes_nothing(church, capsys, monkeypatch):
    _, script = set_up(church, monkeypatch, {"a.mp3": b"x"})
    code, said = church.kit("provider", "drive", "--check", capsys=capsys)
    assert code == 0 and "arrivals folder \"Sermon uploads\"" in said and "recordings waiting in it: 1" in said
    assert "file" not in script.asked and "read" not in script.asked
    monkeypatch.delenv("DRIVE_SCRIPT_URL")
    church.providers.config.cache_clear()
    assert "DRIVE_SCRIPT_URL" in "\n".join(church.providers.lacking(church.providers.get("drive")))


@needs_ffmpeg
def test_next_weeks_recording_with_the_same_name_is_a_new_sermon_once_last_weeks_is_filed(church, capsys, monkeypatch):
    church.write("config/take-from-storage.toml", 'speaker = "The pastor"\ndate_when_missing = "today"\n')
    _, script = set_up(church, monkeypatch, {"Sunday service.mp3": b"week one"})
    code, said = church.kit("start", "drive", capsys=capsys)
    assert "1 new" in said, said
    first = church.records.every()[0]
    assert first["speaker"] == "The pastor"  # the church's usual preacher
    code, said = church.kit("start", "drive", capsys=capsys)
    assert "0 new" in said  # not filed yet, so it is still in the folder and left out
    church.kit("do", first["id"], "file", capsys=capsys)

    script.inbox["id-9"] = ("Sunday service.mp3", b"week two", "2026-03-15T12:00:00Z")
    code, said = church.kit("start", "drive", capsys=capsys)
    assert "1 new" in said, said
    assert len(church.records.every()) == 2


@needs_ffmpeg
def test_the_same_bytes_under_a_name_already_filed_are_not_begun_twice(church, capsys, monkeypatch):
    church.write("config/take-from-storage.toml", 'date_when_missing = "today"\n')
    _, script = set_up(church, monkeypatch, {"Sunday service.mp3": b"week one"})
    church.kit("start", "drive", capsys=capsys)
    first = church.records.every()[0]
    church.kit("do", first["id"], "file", capsys=capsys)
    script.inbox["id-9"] = ("Sunday service.mp3", b"week one", "2026-03-15T12:00:00Z")  # uploaded again by mistake
    code, said = church.kit("start", "drive", capsys=capsys)
    assert "taken in already" in said and len(church.records.every()) == 1


def test_files_uploaded_together_are_taken_in_a_set_order(church):
    drive = church.providers.module(church.providers.get("drive"))
    at = "2026-12-18T10:00:00Z"
    files = [{"name": f"2026-11-{d} Sunday.mp3", "modified": at} for d in ("15", "29", "22")]
    assert drive.newest_of(files)["name"] == "2026-11-29 Sunday.mp3"
    assert drive.newest_of(list(reversed(files)))["name"] == "2026-11-29 Sunday.mp3"


def test_a_guessed_date_never_joins_a_sermon_that_is_begun(church, tmp_path, capsys, monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from kit import media

    monkeypatch.setattr(media, "probe", lambda path: {"kind": "audio", "duration": 60.0})
    from kit import tools

    monkeypatch.setattr(tools, "lacking", lambda *a, **k: [])
    church.flow("planned", 'title = "P"\nask = ["title"]\n[steps.plan]\ntool = "plan"\n[steps.slide]\ntool = "slide-plain"\n')
    church.flow("weekly", 'title = "W"\n[steps.take-in]\ntool = "take-in"\nwith = { date_when_missing = "today" }\n')
    today = datetime.now(ZoneInfo("America/Chicago")).date().isoformat()
    handed = tmp_path / "bible study.mp3"
    handed.write_bytes(b"one")
    start = ("start", "weekly", "--file", str(handed))
    assert church.kit("start", "planned", "--date", today, "--title", "Joy", capsys=capsys)[0] == 0
    code, said = church.kit(*start, capsys=capsys)
    assert code == 1 and f"so {today} is a guess. A sermon is begun and waiting for a recording: {today}-joy" in said, said
    assert all(f" {way}\n" in said for way in (f"--for {today}-joy", "--date YYYY-MM-DD", "--another")), said
    (record,) = church.records.every()
    assert "recording" not in record
    # Another day, or another sermon that day: each begins one of its own.
    assert church.kit(*start, "--date", "2026-01-07", capsys=capsys)[0] == 0
    handed.write_bytes(b"two")
    assert church.kit(*start, "--another", capsys=capsys)[0] == 0
    assert len(church.records.every()) == 3 and "recording" not in church.records.read(f"{today}-joy")
    # Told which, it joins; and with nothing begun for the day, a guess begins one as before.
    handed.write_bytes(b"three")
    code, said = church.kit(*start, "--for", f"{today}-joy", capsys=capsys)
    assert code == 0 and "the recording joins" in said and file(church.records.read(f"{today}-joy"), "recording"), said


@pytest.mark.parametrize("when_missing", ["ask", "last-sunday"])
def test_an_undated_recording_is_asked_about_when_a_sermon_of_another_day_waits(church, tmp_path, capsys, monkeypatch, when_missing):
    from kit import media, tools

    monkeypatch.setattr(media, "probe", lambda path: {"kind": "audio", "duration": 60.0})
    monkeypatch.setattr(tools, "lacking", lambda *a, **k: [])
    church.flow("planned", 'title = "P"\n[steps.plan]\ntool = "plan"\n[steps.slide]\ntool = "slide-plain"\n')
    church.flow("weekly", f'title = "W"\n[steps.take-in]\ntool = "take-in"\nwith = {{ date_when_missing = "{when_missing}" }}\n')
    handed = tmp_path / "sunday-sermon.mp3"
    handed.write_bytes(b"one")
    start = ("start", "weekly", "--file", str(handed))

    # Nobody waits for one: it begins a sermon, and says what is not known.
    code, said = church.kit(*start, capsys=capsys)
    (first,) = church.records.every()
    assert code == 0 and "nothing says what day the recording of" in said and f"churchkit set {first['id']} date YYYY-MM-DD" in said, said
    assert ("is a guess" in said) == bool(first.get("date")) == (when_missing != "ask"), said
    code, said = church.kit(*start, capsys=capsys)  # the same one again is the same sermon
    assert code == 0 and "0 new" in said and "nothing says" not in said, said

    for day, title in (("2031-01-05", "Joy"), ("2031-01-26", "Peace")):
        assert church.kit("start", "planned", "--date", day, "--title", title, capsys=capsys)[0] == 0
    handed.write_bytes(b"two")
    code, said = church.kit(*start, capsys=capsys)
    assert code == 1 and "2 sermons are begun and waiting for a recording" in said and "Nothing was taken in" in said, said
    assert all(f" {way}\n" in said for way in ("--for 2031-01-05-joy", "--for 2031-01-26-peace", "--date YYYY-MM-DD", "--another")), said
    assert len(church.records.every()) == 3
    code, said = church.kit(*start, "--for", "2031-01-26-peace", capsys=capsys)
    joined = church.records.read("2031-01-26-peace")
    assert code == 0 and file(joined, "recording") and joined["date"] == "2031-01-26", said
    # One that says its day is not asked about.
    handed.write_bytes(b"three")
    code, said = church.kit(*start, "--date", "2031-02-02", capsys=capsys)
    assert code == 0 and "nothing says" not in said and len(church.records.every()) == 4, said


def _commands(said: str) -> list[list[str]]:
    """Each command the question gives, as a shell reads it, without `churchkit`."""
    return [shlex.split(line[line.index("churchkit"):])[1:] for line in said.splitlines() if "churchkit start" in line]


@pytest.mark.parametrize("day", ["", "2031-01-05 "])
@pytest.mark.parametrize("tool, by", [("take-in", "start"), ("take-from-storage", "start"), ("take-from-storage", "go")])
def test_each_answer_to_which_sermon_is_a_whole_command_that_works(church, tmp_path, capsys, monkeypatch, tool, by, day):
    from kit import tools

    name = f"{day}Peter's $5 talk.mp3"
    _, script = set_up(church, monkeypatch, {name: b"zero"})
    monkeypatch.setattr(tools, "lacking", lambda *a, **k: [])
    church.flow("planned", 'title = "P"\n[steps.plan]\ntool = "plan"\n[steps.approve]\npause = "Look."\nafter = ["plan"]\n')
    church.flow("drive", f'title = "D"\n[steps.take]\ntool = "{tool}"\nwith = {{ date_when_missing = "last-sunday" }}\n')
    handed = tmp_path / name
    given = ["--file", str(handed)] if tool == "take-in" else []
    for number, answer in enumerate(("--for", "--another", *(("--date",) if tool == "take-in" and not day else ()))):
        for record in church.records.every():  # as it was before any answer
            church.records.path_for(record["id"]).unlink()
        for title in ("Joy", "Peace"):
            assert church.kit("start", "planned", "--date", "2031-01-05", "--title", title, "--another", capsys=capsys)[0] == 0
        handed.write_bytes(b"talk %d" % number)
        script.inbox = {"id-1": (name, b"talk %d" % number, "2026-03-01T12:00:00Z")}
        code, said = church.kit(*(("go", "--start") if by == "go" else ("start", "drive", *given)), capsys=capsys)
        assert code == (0 if by == "go" else 1) and "Nothing was taken in" in said, said
        # The question is one piece, and the last thing printed.
        last = said[said.index("2031-01-05 has 2 sermons" if day else "Nothing says what day"):].rstrip().splitlines()
        assert "churchkit start" in last[-1] and last[-1].endswith("--another") and "ran " not in "".join(last), said
        assert len(last) == len(_commands(said)) + 1 == 4 + (tool == "take-in" and not day), said
        command = next(c for c in _commands(said) if answer in c)
        command = ["2031-02-02" if word == "YYYY-MM-DD" else word for word in command]
        code, said = church.kit(*command, capsys=capsys)
        assert code == 0, (command, said)
        (taken,) = [r for r in church.records.every() if r.work.get("files")]
        assert len(church.records.every()) == (2 if answer == "--for" else 3), said
        if answer == "--for":
            assert taken["id"] == command[-1], said
        if answer == "--date":
            assert taken["date"] == "2031-02-02", said


def test_go_does_not_begin_what_a_person_hands_over(church, capsys):
    church.flow("weekly", 'title = "W"\n[steps.take-in]\ntool = "take-in"\n')
    code, said = church.kit("go", "--start", capsys=capsys)
    assert code == 0 and "take-in" not in said, said
