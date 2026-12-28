"""kit check: what would break the website, lose a sermon or stop a flow is an error;
anything odd but harmless is a warning. And nothing private in a folder anyone can read."""

import json

import pytest

from conftest import SEGMENTS

ID = "2026-03-08-the-good-shepherd"
GAVE = {"by": "tool", "tool": "import-podcast", "at": "2026-03-08T18:00:00+00:00", "kit": "0.8.0"}
RECORD = {
    "id": ID,
    "type": "sermon",
    "title": "The Good Shepherd",
    "date": "2026-03-08",
    "speaker": "John Smith",
    "passage": "John 10:1-18",
    "summary": "A sermon.",
    "topics": ["Grace"],
    "sections": [{"topic": "Prayer", "start": 70, "end": 140, "note": ""}],
    "public": True,
    "media": [{"id": "podcast", "at": "podcast", "kind": "audio", "url": "https://example.org/a", "file_url": "https://example.org/a.mp3",
               "id_there": "abc", "duration": 204, "sermon_bounds": {"start": 0, "end": 204}}],
    "transcript": {"file": f"transcripts/{ID}.json", "model": "test", "duration": 204.0, "timed_on": "podcast"},
    "posts": [{"at": "podcast", "when": "2026-03-08T17:30:00+00:00", "media": "podcast"}],
    "sources": {"title": GAVE, "media.podcast": GAVE, "posts.podcast": GAVE, "summary": {**GAVE, "by": "agent", "tool": "read-transcript"}},
    "history": [{"at": "2026-03-08T18:00:00+00:00", "kit": "0.8.0", "what": "made", "by": "tool", "tool": "import-podcast"}],
}
PODCAST = RECORD["media"][0]
TRANSCRIPT = {"model": "test", "duration": 204.0, "segments": SEGMENTS}


def put(church, where: str, value) -> None:
    church.write(where, value if isinstance(value, str) else json.dumps(value))


def add(church, record=RECORD, transcript=TRANSCRIPT, name: str = "") -> None:
    name = name or record["id"]
    put(church, f"data/sermons/{name}.json", record)
    if transcript is not None:
        put(church, f"data/transcripts/{name}.json", transcript)


def test_good_data_passes(church, capsys):
    add(church)
    report = church.check.check()
    assert report.errors == [] and report.warnings == []
    code, said = church.kit("check", capsys=capsys)
    assert code == 0 and "checked 1 sermons (1 on the website), 1 transcripts" in said and "0 errors, 0 warnings" in said


def test_an_empty_church_passes(church):
    report = church.check.check()
    assert report.errors == [] and report.warnings == []


@pytest.mark.parametrize(
    "change, message",
    [
        ({"id": "other"}, "but the file is named"),
        ({"date": "March 8"}, "'March 8' is not a date"),
        ({"posts": [{"at": "podcast", "when": "soon"}]}, "'soon' is not a date-time"),
        ({"title": " "}, "title: is empty"),
        ({"summary": ""}, "summary: is empty"),
        ({"media": [{**PODCAST, "duration": "204"}]}, "'204' should be a number"),
        ({"media": [{**PODCAST, "url": "youtu.be/x"}]}, "'youtu.be/x' is not an https address"),
        ({"media": [{**PODCAST, "sermon_bounds": {"start": 500, "end": 100}}]}, "should start before it ends"),
        ({"sections": [{"topic": "Grace", "start": 300, "end": 60}]}, "sections[0]: 'start' must come before 'end'"),
        ({"transcript": "yes"}, "'transcript' should point to its file"),
        ({"transcript": {"file": "transcripts/nowhere.json"}}, "which is not in data/"),
        ({"picture": {"file": "pictures/none.jpg"}}, "'picture' points to pictures/none.jpg, which is not in data/"),
        ({"picture": {"url": "http://example.org/p.jpg"}}, "'picture' should hold either"),
        ({"recording": {"file": "a.mp3", "kind": "audio"}}, "is part of the work on it and not of what it is"),
        ({"public": "yes"}, "'public' should be true or false"),
        ({"places": {}}, "has 'places', which was in data format 2"),
        ({"type": "song"}, "what is in data/sermons/ is a"),
        ({"posts": [{"at": "youtube", "media": "gone"}]}, "`media` has no copy called that"),
        ({"transcript": {**RECORD["transcript"], "timed_on": "gone"}}, "it is timed on 'gone'"),
        ({"history": [{"what": "sung", "at": "2026-03-08T18:00:00+00:00"}]}, "line 1 of 'history' should say what happened"),
        ({"history": [{"what": "repaired", "at": "2026-03-08T18:00:00+00:00"}]}, "does not say why"),
        ({"sources": {"title": {"by": "robot"}}}, "should say who gave 'title'"),
    ],
)
def test_a_broken_record_is_an_error(church, capsys, change, message):
    add(church, {**RECORD, **change}, name=ID)
    errors = church.check.check().errors
    assert any(message in line for line in errors), errors
    assert all(line.startswith(f"data/sermons/{ID}.json: ") for line in errors)
    assert church.kit("check", capsys=capsys)[0] == 1


@pytest.mark.parametrize(
    "change, message",
    [
        ({"passage": "the whole Bible"}, "is not read as a Scripture reference"),
        ({"topics": ["Unlisted"]}, "topic 'Unlisted' is not in data/topics.json"),
        ({"sections": [{"topic": "Unlisted", "start": 70, "end": 140, "note": ""}]}, "section topic 'Unlisted' is not in data/topics.json"),
        ({"sources": {"shoe": {"by": "person"}}}, "'sources' names 'shoe'"),
        ({"media": [PODCAST, {**PODCAST, "id": "stream", "id_there": "x", "sermon_bounds": {"start": 100, "end": 250}}]}, "is not as long in each copy: podcast 3:24, stream 2:30"),
        ({"colour": "red"}, "has a key 'colour' that the kit does not know"),
        ({"id": "sermon-one"}, "'id' does not start with the sermon's date"),
    ],
)
def test_a_harmless_oddity_is_a_warning(church, change, message):
    record = {**RECORD, **change}
    add(church, {**record, "transcript": {**RECORD["transcript"], "file": f"transcripts/{record['id']}.json"}})
    report = church.check.check()
    assert any(message in line for line in report.warnings), report.warnings
    assert [e for e in report.errors if "should look like" not in e] == []


def test_a_record_from_the_earlier_format_is_named(church, capsys):
    church.records.MARKER.unlink()
    put(church, f"data/sermons/{ID}.json", {"id": ID, "guid": "abc", "title": "T", "date": "2026-03-08", "audio_url": "https://example.org/a.mp3"})
    report = church.check.check()
    assert report.errors == ["data: is in the earlier data format. Run `churchkit migrate`."]
    church.records.mark_format()
    assert any("is in the earlier data format (it has 'guid')" in e for e in church.check.check().errors)
    put(church, "data/kit.json", {"format": 4})
    assert any("says format 4; this version of the kit reads format 3. Take in the newest" in e for e in church.check.check().errors)
    put(church, "data/kit.json", {"format": 2})
    assert any("says format 2" in e and "churchkit migrate" in e for e in church.check.check().errors)
    for command in (("next",), ("go",), ("show", ID), ("build",), ("set", ID, "title", "T")):  # none works on data it would not know again
        code, said = church.kit(*command, capsys=capsys)
        assert code == 1 and "Nothing was done" in said and "churchkit migrate" in said, said


def test_the_work_on_a_sermon_is_checked(church):
    add(church)
    put(church, f"data/progress/sermon/{ID}.json", {"for": f"sermon/{ID}", "flows": {"gone": {"a": {"done": "x"}}}, "words": {"podcast": {"words": "W"}}})
    put(church, "data/progress/sermon/2020-01-01-nobody.json", {"for": "sermon/2020-01-01-nobody", "flows": {"gone": {}}})
    report = church.check.check()
    warnings = "\n".join(report.warnings)
    assert report.errors == [] and "is on the flow 'gone', which is not in flows/" in warnings and "is the work on a sermon that is not there" in warnings
    assert "has words waiting for podcast, and the sermon is posted there" in warnings
    put(church, f"data/progress/sermon/{ID}.json", {"for": "sermon/another", "flows": []})
    errors = "\n".join(church.check.check().errors)
    assert "is the work on 'sermon/another', by what it says" in errors and "'flows' should be a group" in errors


def test_summaries_left_from_the_earlier_format_stop_the_check(church):
    add(church)
    put(church, f"data/summaries/{ID}.json", {"model": "m", "summary": "A sermon."})
    assert church.check.check().errors == ["data: is in the earlier data format. Run `churchkit migrate`."]


def test_one_sermon_recorded_twice_is_an_error(church):
    second = "2026-03-08-the-good-shepherd-2"
    own = {"id": second, "transcript": {**RECORD["transcript"], "file": f"transcripts/{second}.json", "timed_on": "youtube"}}
    video = {"id": "youtube", "at": "youtube", "kind": "video", "id_there": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}
    done = {"at": "2026-03-08T19:00:00+00:00", "what": "finished", "flow": "x", "recording": {"original": "a.mp4"}}
    add(church, {**RECORD, "history": [done]})
    add(church, {**RECORD, **own, "media": [video], "posts": [{"at": "youtube", "media": "youtube"}]})
    put(church, f"data/progress/sermon/{second}.json", {"for": f"sermon/{second}", "files": {"recording": {"file": "b.mp4", "original": "a.mp4", "kind": "video"}}})
    errors = church.check.check().errors
    assert errors == [f"data/sermons/{ID}.json: has the same original recording as {second}.json, so one sermon is recorded twice."]
    (church.home / f"data/progress/sermon/{second}.json").unlink()
    add(church, {**RECORD, "id": second, "transcript": {**RECORD["transcript"], "file": f"transcripts/{second}.json"}})
    assert church.check.check().errors == [f"data/sermons/{ID}.json: has the same id in place podcast as {second}.json, so one sermon is recorded twice."]


def test_unreadable_json_is_an_error(church):
    put(church, "data/sermons/2026-03-08-x.json", "{")
    put(church, "data/sermons/2026-03-15-y.json", "[]")
    errors = "\n".join(church.check.check().errors)
    assert "2026-03-08-x.json: cannot be read as JSON" in errors and "2026-03-15-y.json: should hold an object" in errors


@pytest.mark.parametrize(
    "transcript, message",
    [
        ({"duration": 10, "segments": [[0, 1, "Hi."]]}, "missing 'model'"),
        ({"model": "m", "segments": [[0, 1, "Hi."]]}, "missing 'duration'"),
        ({"model": "m", "duration": 10, "segments": []}, "and not empty"),
        ({"model": "m", "duration": 10, "segments": [[0, "1", "Hi."]]}, "segment 0 should be [start seconds, end seconds, text]"),
        ({"model": "m", "duration": 10, "segments": [[5, 2, "Backwards."]]}, "segment 0 ends before it starts"),
    ],
)
def test_a_broken_transcript_is_an_error(church, transcript, message):
    add(church, transcript=transcript)
    assert any(message in line for line in church.check.check().errors)


def test_files_nothing_points_to_are_warnings(church):
    add(church)
    put(church, "data/transcripts/2020-01-01-gone.json", {"model": "m", "duration": 3, "segments": [[2, 3, "Hi."], [0, 1, "Out of order."]]})
    (church.home / "data" / "pictures").mkdir()
    (church.home / "data" / "pictures" / "2020-01-01-gone.jpg").write_bytes(b"\xff\xd8" + b"0" * 100)
    report = church.check.check()
    warnings = "\n".join(report.warnings)
    assert report.errors == []
    assert "transcripts/2020-01-01-gone.json: no sermon's record points to it" in warnings
    assert "segment 1 starts before the one before it" in warnings
    assert "pictures/2020-01-01-gone.jpg: no sermon's record points to it" in warnings


def test_a_picture_too_large_to_keep_is_an_error(church):
    (church.home / "data" / "pictures").mkdir()
    (church.home / "data" / "pictures" / f"{ID}.jpg").write_bytes(b"\xff\xd8" + b"0" * 450_000)
    add(church, {**RECORD, "picture": {"file": f"pictures/{ID}.jpg"}})
    assert any("is larger than 400 KB" in line for line in church.check.check().errors)


def test_the_topic_list_is_checked(church):
    put(church, "data/topics.json", [{"group": "Knowing God", "topics": [{"name": "Grace"}, {"name": "Grace"}, {"about": "No name."}]}, "odd"])
    errors = "\n".join(church.check.check().errors)
    assert "topic 'Grace' is listed twice" in errors and "has no 'name'" in errors and 'each entry should be {"group": name' in errors
    (church.home / "data" / "topics.json").unlink()
    assert any("data/topics.json: not found" in line for line in church.check.check().errors)


def test_tool_settings_and_files_are_checked(church):
    put(church, "config/transcribe.toml", 'colour = "red"\n')
    put(church, "config/no-such-tool.toml", "a = 1\n")
    put(church, "config/notes.txt", "Remember the milk.\n")
    put(church, "resources/no-such-tool/logo.txt", "A logo.\n")
    report = church.check.check()
    errors, warnings = "\n".join(report.errors), "\n".join(report.warnings)
    assert "config/transcribe.toml: 'colour' is not a setting of transcribe" in errors
    assert "config/no-such-tool.toml: is named for 'no-such-tool', which is not a tool or a provider" in errors
    assert "config/notes.txt: is not a settings file" in warnings
    assert "resources/no-such-tool: is named for 'no-such-tool', which is not a tool or a provider" in warnings


def test_flows_are_checked(church, capsys):
    church.flow("good", 'title = "Good"\nexpects = ["transcript"]\n[steps.subtitles]\ntool = "make-subtitles"\n')
    report = church.check.check()
    assert report.errors == []
    assert any("flows/good.md" in line and "Run `churchkit flows write`" in line for line in report.warnings)  # no page yet
    assert church.kit("flows", "write", capsys=capsys)[0] == 0
    assert church.check.check().warnings == []
    put(church, "flows/bad.toml", 'title = "Bad"\n[steps.a]\ntool = "no-such-tool"\n')
    assert any(line.startswith("flows/bad.toml: ") and "no-such-tool" in line for line in church.check.check().errors)


def test_a_broken_church_toml_stops_the_check_with_a_plain_message(church, capsys):
    church.write("church.toml", 'schema = 2\n[church]\nname = ""\n')
    church.settings.settings.cache_clear()
    code, said = church.kit("check", capsys=capsys)
    assert code == 1 and "church.toml" in said


# --- Nothing private in a folder anyone can read ----------------------------------------

PRIVATE_LINES = [
    "Gemini key AIza" + "x" * 35,
    "token ghp_" + "a1" * 20,
    "The sign-in code is 483920",
    "password: hunter2024",
    "API_KEY=abc123def456",
    "Codes arrive at pastor.john@firstchurch.org",
    "Call 256-555-0143 if it fails",
    "Call (256) 555-0143 if it fails",
    "Upload folder: https://drive.google.com/drive/folders/1gNAtExample",
    "The form is https://forms.gle/abc123",
]
PLAIN_LINES = [
    "Posted to YouTube: https://youtu.be/eGIWKk1LMQ0",
    "Publish run 49166781387 succeeded on 2026-12-13 at 20:09:24.",
    "The sign-in code is read from the church mailbox; it is never written here.",
    "The key is in .env as GEMINI_API_KEY. The token is stored by the connector.",
    "Co-Authored-By: An Agent <noreply@example.com>",
    "Transcribe took 1844 s for 378 segments (large-v3-turbo, int8).",
    "Spotify episode 621ZTYxLyQrl5zmdGTnqvx; guid 3da887a3-c8ad-47c1-bec1-22acfdfb8d4d.",
]


@pytest.mark.parametrize("line", PRIVATE_LINES)
def test_a_private_detail_in_the_agents_notes_is_an_error(church, line):
    church.write(f"agent/log/{ID}.md", f"# A run\n\n{line}\n")
    report = church.check.check()
    assert len(report.errors) == 1
    assert f"agent/log/{ID}.md: line 3" in report.errors[0]
    # The report says where and what kind, and never repeats the thing itself.
    assert line.split()[-1] not in report.errors[0]


@pytest.mark.parametrize("where", ["config/youtube.toml", "flows/weekly.toml", "resources/slide-designed/brief.md"])
def test_every_folder_a_church_writes_in_is_read(church, where):
    comment = "# " if where.endswith(".toml") else ""
    church.write(where, f"{comment}Codes arrive at pastor.john@firstchurch.org\n")
    assert any(line.startswith(f"{where}: line 1 has an email address") for line in church.check.check().errors)


def test_ordinary_notes_pass(church):
    church.write("agent/flow.md", "\n".join(PLAIN_LINES) + "\n")
    (church.home / "agent" / "tools").mkdir()
    (church.home / "agent" / "tools" / "slide.png").write_bytes(b"\x89PNG\xff\xfe\x00")  # not text: skipped
    assert church.check.check().errors == []


def test_a_kit_that_changed_under_the_church_is_noticed(church, capsys):
    """The church records the version it has taken in. When the kit's differs, `churchkit check`
    and `churchkit next` say so, `churchkit version` shows the changelog's entries since, and
    `churchkit version --read` records the new one."""
    now = church.version.current()
    assert church.version.notice() is None

    church.write("agent/kit-version", "0.3.0\n")
    assert "this church last took in 0.3.0" in church.version.notice()
    assert [v for v, _ in church.version.unread()][-1] == "0.4.0" and church.version.unread()[0][0] == now
    assert any("churchkit version" in line for line in church.check.check().warnings)
    code, said = church.kit("next", capsys=capsys)
    assert code == 0 and f"YOU ARE NOW ON CHURCHKIT {now}" in church.err and "YOU ARE NOW" not in said
    code, said = church.kit("version", capsys=capsys)
    assert code == 0 and "This church has taken in: 0.3.0" in said and "## 0.4.0" in said and "## 0.3.0" not in said

    code, said = church.kit("version", "--read", capsys=capsys)
    assert code == 0 and (church.home / "agent" / "kit-version").read_text(encoding="utf-8").strip() == now
    assert church.version.notice() is None and church.check.check().warnings == []
    code, said = church.kit("version", capsys=capsys)
    assert "Nothing has changed since." in said


def test_a_church_with_no_version_recorded(church):
    """A church that has not begun is told nothing; one with sermons is told to look."""
    (church.home / "agent" / "kit-version").unlink()
    assert church.version.notice() is None
    add(church)
    assert "nothing records which version" in church.version.notice()
    assert [v for v, _ in church.version.unread()] == [church.version.current()]
    assert [v for v, _ in church.version.unread("0.3.0")][-1] == "0.4.0"


def test_with_no_version_recorded_the_earlier_entries_are_named(church, capsys):
    """Only the newest entry is printed in full, so the command says so, lists the ones
    before it, and `--since` prints from any of them."""
    (church.home / "agent" / "kit-version").unlink()
    code, said = church.kit("version", capsys=capsys)
    assert "only the newest entry is shown" in said and "    0.4.0: " in said and "## 0.4.0" not in said
    assert "churchkit version --since VERSION" in said
    code, said = church.kit("version", "--since", "0.3.0", capsys=capsys)
    assert "## 0.4.0" in said and "## 0.3.0" not in said and "only the newest entry" not in said


def test_every_version_has_an_entry_in_the_changelog():
    """An agent learns what changed from CHANGELOG.md alone, so the version in
    pyproject.toml always has an entry there, and it is the newest."""
    from kit import version

    assert version.entries()[0][0] == version.current()


def test_every_command_says_first_what_the_agent_has_still_to_take_in(church, capsys, monkeypatch):
    """When the kit is newer than the version the church took in, every command begins
    with the prompt of each version since the last that holds what came before, on the error stream, and goes
    on to do its work. `churchkit version --read` stops it. CI hears nothing."""
    older = "0.6.5"
    church.write("agent/kit-version", older + "\n")
    code, said = church.kit("next", capsys=capsys)
    banner = church.err
    assert code == 0 and "Nothing is waiting" in said and "YOU ARE NOW ON CHURCHKIT" not in said
    assert f"YOU ARE NOW ON CHURCHKIT {church.version.current()}; this church last took in {older}" in banner
    to_do, passed = church.version.to_do()
    assert to_do[0][0] == "0.8.0" and len(passed) == 11, "the move comes first, and what came before it need not be done one by one"
    prompts = [church.version.prompt(text) for _, text in to_do]
    assert all(p and p in banner for p in prompts), "every version to be taken in carries a prompt"
    assert sorted(prompts, key=banner.index) == prompts, "in the order they are to be done"
    assert "The move of 0.8.0 comes first" in banner and "the newer one holds" in banner
    assert all(heading in banner for heading in passed) and "kit transcripts --corrected" in banner  # what is left of them
    assert "It stays in `work/`: never" not in banner  # what an older one said, and is no longer so
    assert "churchkit version --read" in banner

    code, said = church.kit("check", capsys=capsys)
    assert "YOU ARE NOW ON CHURCHKIT" in church.err  # and the command still ran
    assert "checked 0 sermons" in said
    assert len(church.err.strip().splitlines()) == 2 and "churchkit version" in church.err  # whole once, and then in short

    code, said = church.kit("show", "no-such-sermon", capsys=capsys)
    assert code != 0 and "no-such-sermon" in church.err.strip().splitlines()[-1] + said

    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    church.kit("check", capsys=capsys)
    assert church.err == ""
    monkeypatch.delenv("GITHUB_ACTIONS")

    church.kit("version", "--read", capsys=capsys)
    church.kit("next", capsys=capsys)
    assert church.err == ""


def test_a_version_is_not_recorded_as_taken_in_before_the_data_is_moved(church, capsys):
    """An older kit's last words after its update go from the check to `version --read`, and never
    name `churchkit migrate`. Recorded then, the notice that does would be gone."""
    church.sermon()
    church.write("data/kit.json", '{"format": 2}')
    church.write("agent/kit-version", "0.6.8\n")
    code, said = church.kit("version", "--read", capsys=capsys)
    assert code != 0 and "Not recorded" in said and "churchkit migrate" in said and church.read("agent/kit-version") == "0.6.8\n", said


def test_a_decision_someone_else_wrote_is_shown_until_it_is_marked_read(church, capsys):
    """Work someone else did in the church's repository is in agent/decisions.md. Each entry
    not yet marked as read is printed by every command, and `churchkit version --read` marks it."""
    church.write("agent/decisions.md", "# Decisions\n\n## 2026-12-13: The owner approves every post\n\nDecided by: the owner.\n")
    church.kit("next", capsys=capsys)
    assert "Nothing records which entries of agent/decisions.md you have read" in church.err
    code, said = church.kit("version", "--read", capsys=capsys)
    assert code == 0 and "agent/decisions-read" in said
    church.kit("next", capsys=capsys)
    assert church.err == ""

    church.write("agent/decisions.md", church.read("agent/decisions.md")
                 + "\n## 2026-12-20: ChurchKit 0.6.5 taken in\n\nDone by an agent working for the owner.\n"
                 "\n```md\n## not an entry, an example in a fence\n```\n")
    church.kit("tools", capsys=capsys)
    assert "1 entry not yet marked as read" in church.err
    assert "## 2026-12-20: ChurchKit 0.6.5 taken in" in church.err and "Done by an agent" in church.err
    assert "approves every post" not in church.err and "YOU ARE NOW" not in church.err
    church.kit("tools", capsys=capsys)  # said whole once; then by its name, until it is marked
    assert "Done by an agent" not in church.err and "ChurchKit 0.6.5 taken in" in church.err and "churchkit version --read" in church.err
    church.write("agent/decisions.md", church.read("agent/decisions.md") + "\n## 2026-12-21: Another\n\nThe elder said so.\n")
    church.kit("tools", capsys=capsys)  # a new one is whole, though the other was shown
    assert "The elder said so." in church.err and "Done by an agent" not in church.err
    church.write("agent/decisions.md", church.read("agent/decisions.md").partition("\n## 2026-12-21")[0] + "\n")
    code, said = church.kit("version", capsys=capsys)
    assert "Nothing has changed since." in said and "ChurchKit 0.6.5 taken in" in said
    church.kit("version", "--read", capsys=capsys)
    church.kit("next", capsys=capsys)
    assert church.err == ""
    assert church.read("agent/decisions-read").splitlines()[2:] == [
        "2026-12-13: The owner approves every post", "2026-12-20: ChurchKit 0.6.5 taken in"]


def test_the_notice_never_stops_a_command(church, capsys, monkeypatch):
    """A changelog or a decisions file the kit cannot read leaves the command to do its work."""
    church.write("agent/kit-version", "0.3.0\n")

    def broken():
        raise ValueError("unreadable")

    monkeypatch.setattr(church.version, "banner", broken)
    code, said = church.kit("next", capsys=capsys)
    assert code == 0 and "Nothing is waiting" in said


def test_every_version_since_0_6_has_a_prompt_for_the_churchs_agent():
    """Each entry carries its own prompt for the church's agent, which every command prints
    until it is taken in. It says what to do now, and stands alone."""
    from kit import version

    for number, text in version.entries():
        if version._order(number) >= (0, 6, 0):
            said = version.prompt(text)
            assert said, f"{number} has no part \"For the church's agent\""
            assert len(said) < 2500, f"{number}'s prompt is long for a notice every command prints"
            assert text.index("### What a church has to do") < text.index(version.PROMPT)
