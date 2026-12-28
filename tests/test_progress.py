"""The work on a sermon is a file beside its record: several flows for one sermon, each fact in
one place, and a line of history when a flow is finished."""

import json

import pytest

from conftest import steps
from test_changes import ID, posted, sunday  # noqa: F401

MIDWEEK = '''title = "Midweek"
ask = ["title", "recording"]
[steps.words]
tool = "custom-words"
[steps.approve]
pause = "The office looks."
after = ["words"]
[steps.youtube]
tool = "custom-post"
with = { place = "youtube" }
after = ["approve"]
[steps.facebook]
tool = "custom-post"
with = { place = "facebook" }
after = ["approve"]
'''


@pytest.fixture
def two(sunday, capsys):  # noqa: F811
    sunday.flow("midweek", MIDWEEK)
    code, said = sunday.kit("join", "midweek", ID, capsys=capsys)
    assert sunday.flows.problems(sunday.flows.get("midweek")) == []
    assert code == 0 and "still on sunday as well" in said and "churchkit leave sunday" in said, said
    return sunday


def read(church):
    return church.records.read(ID)


def test_one_sermon_is_on_two_flows_and_each_has_its_own_yes(two, capsys):
    two.kit("go", capsys=capsys)
    said = two.kit("next", ID, capsys=capsys)[1]
    assert f"churchkit pass {ID} sunday.approve --by WHO" in said and f"churchkit pass {ID} midweek.approve --by WHO" in said, said
    code, said = two.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "Say which: sunday.approve or midweek.approve" in said, said
    assert two.kit("pass", ID, "midweek.approve", "--by", "the office", capsys=capsys)[0] == 0
    assert steps(read(two), "midweek")["approve"]["by"] == "the office" and "done" not in steps(read(two), "sunday")["approve"]
    # Only one is still to be passed: its name alone is enough.
    assert two.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0
    assert steps(read(two), "sunday")["approve"]["by"] == "the pastor"


def test_what_one_flow_posted_the_other_does_not_post_again(two, capsys):
    two.kit("go", capsys=capsys)
    two.kit("pass", ID, "midweek.approve", "--by", "the office", capsys=capsys)
    two.kit("go", capsys=capsys)
    assert posted(two) == ["youtube: The Good Shepherd", "facebook: The Good Shepherd"]
    record = read(two)
    # The one is finished: its steps are gone, and the history has who said yes. The other goes on.
    line = two.history.finished(record, "midweek")
    assert two.progress.flows(record) == ["sunday"] and line["approved"][0]["by"] == "the office" and "recording" not in line
    assert two.progress.file(record, "recording")
    two.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    two.kit("go", capsys=capsys)
    assert len(posted(two)) == 2
    two.kit("next", ID, capsys=capsys)  # the recording was levelled since that question first stood open: it is put again
    assert two.kit("pass", ID, "last", "--by", "the office", capsys=capsys)[0] == 0
    record = read(two)
    assert record.work == {} and not two.progress.path_for(ID).exists()
    assert [line["flow"] for line in two.history.lines(record, "finished")] == ["midweek", "sunday"]
    assert two.history.finished(record)["recording"]["original"] == "a.mp3"


def test_a_sermon_is_taken_off_a_flow_and_keeps_what_was_done(two, capsys):
    two.kit("go", capsys=capsys)
    code, said = two.kit("leave", "midweek", ID, capsys=capsys)
    assert code == 0 and "What was done stays done" in said
    record = read(two)
    assert two.progress.flows(record) == ["sunday"] and two.history.finished(record) is None and two.progress.words(record)
    assert two.kit("leave", "midweek", ID, capsys=capsys)[0] == 1
    two.kit("join", "midweek", ID, "--instead", capsys=capsys)
    assert two.progress.flows(read(two)) == ["midweek"] and two.progress.file(read(two), "recording")


def test_an_agents_job_in_two_flows_is_two_jobs(church, capsys):
    flow = 'title = "%s"\nexpects = ["transcript"]\n[steps.read]\ntool = "read-transcript"\n'
    church.flow("one", flow % "One")
    church.flow("two", flow % "Two")
    record = church.sermon(flow="one", transcript=True, work={"flows": {"one": {}, "two": {}}})
    for name in ("one", "two"):
        assert church.kit("do", record["id"], f"{name}.read", capsys=capsys)[0] == 0
    assert {p.parent.name for p in (church.home / "work" / record["id"]).glob("*/job.md")} == {"one--read", "two--read"}


def test_a_fact_is_in_one_place_only(two, capsys):
    two.kit("go", capsys=capsys)
    two.kit("pass", ID, "midweek.approve", "--by", "the office", capsys=capsys)
    two.kit("go", capsys=capsys)
    record = json.loads(two.records.path_for(ID).read_text(encoding="utf-8"))
    work = json.loads(two.progress.path_for(ID).read_text(encoding="utf-8"))
    assert not {"flow", "filled", "places", "recording", "video", "words"} & set(record)
    assert [p["at"] for p in record["posts"]] == ["youtube", "facebook"] and "words" not in work and "posts" not in work
    assert record["public"] is False and "public" not in work  # the other flow's yes is still to come, and its page waits for it


def test_a_kit_that_stopped_after_a_post_does_not_post_again(two, capsys):
    """The record is written before the work: what was posted is known though the step is not noted."""
    two.kit("leave", "midweek", ID, capsys=capsys)
    two.kit("go", capsys=capsys)
    two.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    before = two.progress.path_for(ID).read_text(encoding="utf-8")
    two.kit("go", capsys=capsys)
    two.records._write(two.progress.path_for(ID), before)  # as if the machine had gone off just then
    two.kit("go", capsys=capsys)
    assert posted(two) == ["youtube: The Good Shepherd", "facebook: The Good Shepherd"]


def test_a_tool_is_tried_on_a_sermon_that_has_finished(church, capsys):
    """`churchkit use` takes up the files this machine kept of it, and puts them back."""
    church.flow("weekly", 'title = "W"\n[steps.take]\ntool = "hand-over"\n')
    record = church.sermon(flow="weekly")
    church.write("work/x.mp3", "sound")
    church.records.put(record, "recording", {"file": str(church.home / "work/x.mp3"), "kind": "audio", "duration": 60.0, "original": "x.mp3"}, by="person")
    church.progress.step(record, "weekly", "take").update(done="2026-03-08T18:00:00+00:00", tool="hand-over", by="tool")
    church.flows.close(church.flows.get("weekly"), record)
    church.records.save(record)
    where = church.progress.path_for(record["id"])
    assert church.history.finished(record) and not where.exists()
    church.own_tool("louder", 'task = "level-the-audio"\nkind = "program"\ntitle = "T"\nabout = "A"\n',
                    "def run(job):\n    out = job.work / 'louder.mp3'\n    out.write_text('louder')\n    return {'recording': {**job.needs['recording'], 'file': str(out)}, 'loudness': -14.0}\n")
    code, said = church.kit("use", "custom-louder", record["id"], capsys=capsys)
    assert code == 0, said
    now = church.records.read(record["id"])
    assert not where.exists() and church.records.recording_path(now).name == "louder.mp3"
    assert len(church.history.lines(now, "finished")) == 1 and "every step" in church.kit("show", record["id"], capsys=capsys)[1]
