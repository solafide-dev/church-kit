"""A sermon begins at its date: planning, recordings that join it, and what to ask for."""

import json

import pytest

from tests.test_tools import ffmpeg, needs_ffmpeg

from conftest import file as work_file, put_places

SUNDAY = '''title = "Sunday"
ask = ["title", "speaker"]
[steps.plan]
tool = "plan"
[steps.slide]
tool = "custom-slide"
needs = ["speaker"]
[steps.recording]
tool = "hand-over"
[steps.level]
tool = "custom-level"
'''
SLIDE = 'task = "make-a-slide"\nkind = "agent"\ntitle = "Slide"\nabout = "A slide."\n'
LEVEL = 'task = "level-the-audio"\nkind = "agent"\ntitle = "Level"\nabout = "Levels."\n'
WEEKLY = 'title = "Weekly"\n[steps.take-in]\ntool = "take-in"\n[steps.level]\ntool = "custom-level"\n'
FOUND = '''task = "take-in-a-recording"
kind = "program"
title = "Fetch"
about = "Fetches."
'''


@pytest.fixture
def planned(church, capsys):
    church.own_tool("slide", SLIDE, prompt="Draw it.")
    church.own_tool("level", LEVEL, prompt="Level it.")
    church.flow("sunday", SUNDAY)
    church.flow("weekly", WEEKLY)
    for flow in church.flows.every().values():
        assert church.flows.problems(flow) == []
    return church


def sound(folder, name="a.mp3", pitch=330):
    file = folder / name
    ffmpeg("-f", "lavfi", "-i", f"sine=frequency={pitch}:duration=2", "-c:a", "libmp3lame", "-b:a", "32k", file)
    return file


def ids(church):
    return sorted(r["id"] for r in church.records.every())


def test_planning_a_day_again_fills_what_is_empty_and_never_replaces_the_title(planned, capsys):
    start = lambda *args: planned.kit("start", "sunday", "--date", "2027-01-03", *args, capsys=capsys)
    assert start("--title", "Saved by Grace")[0] == 0
    code, said = start("--passage", "Ephesians 2:1-10", "--title", "saved by  grace")
    assert code == 0 and "0 new, 1 updated" in said and len(ids(planned)) == 1
    code, said = start("--title", "Evening: Rest")
    assert code == 1 and "Nothing was changed" in said, said
    assert 'uv run kit set 2027-01-03-saved-by-grace title "Evening: Rest"' in said and "--another" in said
    assert planned.records.every()[0]["title"] == "Saved by Grace"
    code, said = start("--passage", "Romans 8")  # another passage is not taken either, and it says so
    assert planned.records.every()[0]["passage"] == "Ephesians 2:1-10" and "its passage is left as it was" in said, said
    assert start("--title", "Evening: Rest", "--another")[0] == 0
    assert ids(planned) == ["2027-01-03-evening-rest", "2027-01-03-saved-by-grace"]
    code, said = start("--speaker", "The pastor")
    assert code == 1 and "--for 2027-01-03-evening-rest" in said and "--for 2027-01-03-saved-by-grace" in said, said
    assert start("--speaker", "The pastor", "--for", "2027-01-03-evening-rest")[0] == 0
    assert start("--title", "Saved by Grace", "--speaker", "The elder")[0] == 0  # the title says which
    assert [planned.records.read(i)["speaker"] for i in ids(planned)] == ["The pastor", "The elder"]


@needs_ffmpeg
def test_a_recording_joins_the_one_sermon_begun_for_its_day_and_asks_where_there_are_two(planned, capsys, tmp_path):
    file = sound(tmp_path)
    planned.kit("start", "sunday", "--date", "2027-01-03", "--title", "Saved by Grace", capsys=capsys)
    code, said = planned.kit("start", "weekly", "--file", file, "--date", "2027-01-03", "--title", "Rest", capsys=capsys)
    assert code == 1 and "then: uv run kit start" in said and "recording" not in planned.records.every()[0]
    code, said = planned.kit("start", "weekly", "--file", file, "--date", "2027-01-03", capsys=capsys)
    assert code == 0 and "the recording joins the sermon begun for 2027-01-03" in said and "is on weekly from here on" in said, said
    record = planned.records.read("2027-01-03-saved-by-grace")
    assert ids(planned) == [record["id"]] and work_file(record, "recording") and planned.records.who_gave(record, "title") == "person"
    # Handed over again it is the same recording; another that day is another sermon, as before.
    assert "0 new, 0 updated" in planned.kit("start", "weekly", "--file", file, "--date", "2027-01-03", capsys=capsys)[1]
    assert "1 new" in planned.kit("start", "weekly", "--file", sound(tmp_path, "b.mp3", 440), "--date", "2027-01-03", capsys=capsys)[1]
    # Two waiting for a recording that day: it stops and asks.
    for title in ("Morning", "Evening"):
        planned.kit("start", "sunday", "--date", "2027-01-10", "--title", title, "--another", capsys=capsys)
    third = sound(tmp_path, "c.mp3", 550)
    code, said = planned.kit("start", "weekly", "--file", third, "--date", "2027-01-10", capsys=capsys)
    assert code == 1 and "Nothing was taken in" in said and "--for 2027-01-10-evening" in said, said
    assert planned.kit("start", "weekly", "--file", third, "--for", "2027-01-10-evening", capsys=capsys)[0] == 0
    assert work_file(planned.records.read("2027-01-10-evening"), "recording") and "recording" not in planned.records.read("2027-01-10-morning")


@needs_ffmpeg
def test_a_recording_a_program_or_the_agent_fetched_joins_too_and_is_not_lost_when_it_must_ask(planned, capsys, tmp_path):
    file = sound(tmp_path)
    planned.own_tool("fetch", FOUND, f'''
def start(job):
    return [{{"pieces": {{"recording": {{"file": {str(file)!r}, "original": "a.mp3", "kind": "audio", "duration": 2.0}}, "date": "2027-01-03"}},
             "match": {{"original": "a.mp3"}}}}]
''')
    planned.flow("fetched", 'title = "F"\n[steps.fetch]\ntool = "custom-fetch"\n')
    planned.kit("start", "sunday", "--date", "2027-01-03", capsys=capsys)
    assert "joins the sermon" in planned.kit("start", "fetched", capsys=capsys)[1] and len(ids(planned)) == 1
    planned.flow("drive", 'title = "D"\n[steps.fetch]\ntool = "take-from-storage"\n')
    for title in ("Morning", "Evening"):
        planned.kit("start", "sunday", "--date", "2027-01-10", "--title", title, "--another", capsys=capsys)
    storage = planned.home / "work/from-storage"
    storage.mkdir(parents=True, exist_ok=True)
    new = sound(storage, "2027-01-10.mp3", 440)
    planned.write("config/drive.toml", 'way = "website"\ninbox = "In"\ndone = "Done"\n')
    planned.providers.config.cache_clear()
    (storage / "fetched.json").write_text(json.dumps({"file": str(new), "original": "2027-01-10.mp3"}))
    flow = planned.flows.get("drive")
    result = planned.runner.start(flow, flow.steps["fetch"], {})
    assert result["asked"] and (storage / "fetched.json").exists()
    result = planned.runner.start(flow, flow.steps["fetch"], {"for": "2027-01-10-morning"})
    assert not result["asked"] and work_file(planned.records.read("2027-01-10-morning"), "recording") and not (storage / "fetched.json").exists()


@needs_ffmpeg
def test_an_id_that_changes_is_said_and_the_old_one_finds_the_sermon_until_it_is_public(planned, capsys, tmp_path):
    planned.kit("start", "sunday", "--date", "2027-01-03", capsys=capsys)
    assert ids(planned) == ["2027-01-03-sermon"]
    code, said = planned.kit("set", "2027-01-03-sermon", "title", "Saved by Grace", capsys=capsys)
    assert "its id is now 2027-01-03-saved-by-grace. It was 2027-01-03-sermon" in said, said
    code, said = planned.kit("do", "2027-01-03-sermon", "recording", "--file", sound(tmp_path), capsys=capsys)
    assert code == 0 and work_file(planned.records.read("2027-01-03-saved-by-grace"), "recording"), said
    record = planned.records.read("2027-01-03-saved-by-grace")
    put_places(record, {"youtube": {"id": "abcdefghijk", "url": "https://www.youtube.com/watch?v=abcdefghijk"}})
    planned.records.save(record)
    assert planned.records.is_public(record)
    assert "No sermon's id contains" in planned.kit("show", "2027-01-03-sermon", capsys=capsys)[1]


@needs_ffmpeg
def test_a_file_that_is_no_recording_is_said_plainly(planned, capsys, tmp_path):
    (tmp_path / "notes.mp3").write_text("not a recording")
    planned.kit("start", "sunday", "--date", "2027-01-03", capsys=capsys)
    for args in (("do", "latest", "recording", "--file", tmp_path / "notes.mp3"), ("start", "weekly", "--file", tmp_path / "notes.mp3")):
        code, said = planned.kit(*args, capsys=capsys)
        assert code == 1 and "notes.mp3 cannot be read as audio or video" in said and "Traceback" not in said and "MediaError" not in said, said


def test_next_begins_with_one_line_to_send_and_which_jobs_wait_for_it(planned, capsys):
    planned.kit("start", "sunday", "--date", "2027-01-03", capsys=capsys)
    said = planned.kit("next", capsys=capsys)[1].splitlines()
    assert said[1] == "  ask     For the sermon on Sunday 3 January, please send the title, the speaker and the recording."
    assert "title: slide waits for it. uv run kit set 2027-01-03-sermon title" in said[2] and "speaker: slide waits" in said[3]
    assert "recording: level waits for it. uv run kit do 2027-01-03-sermon recording --file PATH" in said[4]
    code, said = planned.kit("ask", "--missing", "2027-01-03", capsys=capsys)
    assert code == 0 and "Ask the church this" in said and "please send the title, the speaker and the recording." in said
    planned.kit("set", "2027-01-03", "title", "Saved by Grace", capsys=capsys)
    assert 'For the sermon "Saved by Grace" on Sunday 3 January, please send the speaker and the recording.' in planned.kit("next", capsys=capsys)[1]
    assert planned.kit("ask", capsys=capsys)[0] == 1


def test_a_recording_on_another_machine_and_a_text_for_one_place_are_not_asked_for(planned, capsys):
    planned.own_tool("post", 'task = "post-to-a-place"\nkind = "agent"\ntitle = "Post"\nabout = "Posts."\n[settings.place]\nabout = "Where."\ndefault = ""\n', prompt="Post.")
    planned.flow("posting", 'title = "P"\nexpects = ["title", "wording", "recording"]\n[steps.ok]\ntool = "custom-slide"\n[steps.post]\ntool = "custom-post"\nwith = { place = "youtube" }\n')
    planned.sermon(flow="posting", places={"youtube": {"title": "T", "words": "W"}},
                   recording={"file": "gone.mp3", "original": "gone.mp3", "kind": "audio", "duration": 60.0})
    assert "  ask " not in planned.kit("next", capsys=capsys)[1]


def test_what_a_later_step_can_fill_is_said_to_be_so_only_when_it_is_set_to(planned, capsys):
    flow = 'title = "S"\nask = ["title"]\n[steps.plan]\ntool = "plan"\n[steps.recording]\ntool = "hand-over"\n[steps.transcribe]\ntool = "transcribe"\n[steps.read]\ntool = "read-transcript"\n%s'
    planned.flow("sunday", flow % 'with = { title_when_missing = "write" }\n')
    planned.kit("start", "sunday", "--date", "2027-01-03", capsys=capsys)
    said = planned.kit("next", capsys=capsys)[1]
    assert "the title (if there is one; if not, it is filled in later) and the recording" in said and "If nobody gives it, read can." in said, said
    planned.flow("sunday", flow % "")
    assert "filled in later" not in planned.kit("next", capsys=capsys)[1]


def test_what_a_step_waits_for_is_asked_for_plainly(planned, capsys):
    """The slide insists on the passage, so "if not, it is filled in later" would hold it up."""
    flow = '''title = "S"
ask = ["title", "passage"]
[steps.plan]
tool = "plan"
[steps.recording]
tool = "hand-over"
[steps.transcribe]
tool = "transcribe"
[steps.read]
tool = "read-transcript"
with = { title_when_missing = "write" }
[steps.slide]
tool = "slide-plain"
after = ["read"]
%s'''
    planned.flow("sunday", flow % 'needs = ["passage"]\n')
    planned.kit("start", "sunday", "--date", "2027-01-03", capsys=capsys)
    assert "the title (if there is one; if not, it is filled in later), the passage and the recording" in planned.kit("next", capsys=capsys)[1]
    planned.flow("sunday", flow % "")
    assert "the passage (if there is one" in planned.kit("next", capsys=capsys)[1]
    planned.flow("sunday", (flow % "").replace('after = ["read"]', 'after = ["plan"]'))  # the slide is made before the reading
    assert "please send the title, the passage (if there is one" in planned.kit("next", capsys=capsys)[1]
