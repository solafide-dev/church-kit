"""A transcript made again is compared with the one before it (kit.remade): when much changed,
what an agent wrote from the old one is to be written again; what a person wrote always stays."""

from __future__ import annotations

import json

import pytest

from conftest import end, needs_ffmpeg, put_file, steps
from test_tools import ffmpeg

SAID = [f"w{n}" for n in range(1000)]


def transcript(words: list[str]) -> dict:
    rows = [words[i:i + 10] for i in range(0, len(words), 10)]
    return {"model": "large-v3-turbo", "duration": 600.0, "filled": [], "refill": 2.0, "punctuated": 40, "invented": [],
            "segments": [[i * 5.0, i * 5.0 + 4, " ".join(r) + "."] for i, r in enumerate(rows)]}


def instead(count: int, every: int) -> list[str]:
    """The words with `count` of them heard otherwise, `every` so many."""
    return [f"x{i}" if i % every == 0 and i < count * every else w for i, w in enumerate(SAID)]


def test_how_much_changed():
    from kit.remade import changed

    assert changed(transcript(SAID), transcript(SAID)) == (0.0, 0)
    assert changed(transcript(SAID), transcript(instead(30, 20))) == (3.0, 1)
    assert changed(transcript(SAID[:600] + SAID[700:]), transcript(SAID)) == (10.0, 100)
    capitals = [[a, b, t.upper().replace(".", "")] for a, b, t in transcript(SAID)["segments"]]
    assert changed(transcript(SAID), {"segments": capitals}) == (0.0, 0)
    assert changed({"segments": []}, transcript(SAID)) == (100.0, 1000)


FLOW = """title = "F"
[steps.take-in]
tool = "take-in"
[steps.transcribe]
tool = "custom-hear"
after = ["take-in"]
[steps.read]
tool = "custom-read"
after = ["transcribe"]
"""


@pytest.fixture
def sermon(church):
    """A sermon that has finished its flow, with a summary and topics an agent wrote."""
    church.own_tool("hear", 'task = "transcribe"\nkind = "program"\ntitle = "H"\nabout = "H."\n',
                    "import json, pathlib\ndef run(job):\n    return {'transcript': json.loads((pathlib.Path(job.work) / 'heard.json').read_text())}\n")
    church.own_tool("read", 'task = "read-the-transcript"\nkind = "agent"\ntitle = "R"\nabout = "R."\n', prompt="Read it.")
    church.flow("f", FLOW)
    record = church.sermon(flow="f")
    folder = church.home / "work" / record["id"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "sermon.mp3").write_bytes(b"sound")
    put_file(record, "recording", {"file": "sermon.mp3", "kind": "audio"})
    put = church.records.put
    put(record, "transcript", transcript(SAID), by="tool", tool="custom-hear")
    put(record, "summary", "The old summary.", by="agent", tool="custom-read")
    put(record, "topics", ["Grace"], by="agent", tool="custom-read")
    steps(record).update({s: {"done": "2026-03-09T00:00:00+00:00", "tool": "t", "by": "tool"} for s in ("take-in", "transcribe", "read")})
    end(record, "2026-03-09T00:00:00+00:00")
    church.records.save(record)
    church.id, church.folder = record["id"], folder
    return church


def again(church, words, capsys) -> tuple[str, dict]:
    (church.folder / "heard.json").write_text(json.dumps(transcript(words)))
    code, said = church.kit("do", church.id, "transcribe", "--again", capsys=capsys)
    assert code == 0, said
    return said, church.records.read(church.id)


def test_when_little_changed_what_was_written_stays(sermon, capsys):
    said, record = again(sermon, instead(30, 20), capsys)
    assert "3 words in 100 differ" in said and "what was written from it stays as it is (summary, topics)" in said, said
    assert "again" not in steps(record)["read"]
    line, = [each for each in record["history"] if each["what"] == "repaired"]
    assert line["parts"] == ["transcript"] and line["note"] == "Transcribed again. 3 words in 100 differ from the transcript before it."
    assert "every step is done" in sermon.kit("next", sermon.id, capsys=capsys)[1]


@pytest.mark.parametrize("words", [instead(70, 14), SAID[:500] + [f"new{n}" for n in range(45)] + SAID[500:], ])
def test_a_little_over_the_mark_and_a_little_under_it(sermon, capsys, words):
    said, record = again(sermon, words, capsys)
    assert ("again" in steps(record)["read"]) == (len(words) == 1000), said


def test_when_much_changed_the_agent_writes_its_own_parts_again_and_nothing_else(sermon, capsys):
    record = sermon.records.read(sermon.id)
    sermon.records.put(record, "topics", ["Prayer"], by="person")
    sermon.records.save(record)
    said, record = again(sermon, instead(200, 5), capsys)
    assert "20 words in 100 differ" in said and "is to be written again (summary)" in said, said
    assert f"churchkit do {sermon.id} read" in said and "What a person wrote stays (topics)" in said, said
    assert steps(record)["read"]["only"] == ["summary", "sections"]
    assert "read" in sermon.kit("next", capsys=capsys)[1]
    sermon.kit("do", sermon.id, "read", capsys=capsys)
    job = (sermon.folder / "read" / "job.md").read_text()
    assert "- `summary`" in job and "- `sections`" in job and "- `title`" not in job and "- `topics`" not in job
    (sermon.folder / "read" / "answer.json").write_text(json.dumps({"summary": "The new summary."}))
    code, said = sermon.kit("do", sermon.id, "read", capsys=capsys)
    record = sermon.records.read(sermon.id)
    assert code == 0 and record["summary"] == "The new summary." and record["topics"] == ["Prayer"] and record["title"] == "The Good Shepherd", said
    assert "again" not in steps(record)["read"] and "every step is done" in sermon.kit("next", sermon.id, capsys=capsys)[1]


def test_a_passage_the_old_one_lacked_is_much_however_long_the_sermon(church):
    from kit import remade

    long = [f"w{n}" for n in range(6000)]
    record = church.sermon()
    church.records.put(record, "summary", "S.", by="agent", tool="read-transcript")
    said, = remade.follow(record, remade.compared(transcript(long[:3000] + long[3120:]), transcript(long)))
    assert "2 words in 100" in said and "120 of them in one place" in said and "churchkit use read-transcript" in said, said


def test_the_church_says_what_much_is(sermon, capsys):
    sermon.write("config/transcribe.toml", "much = 25\n")
    assert "again" not in steps(again(sermon, instead(200, 5), capsys)[1])["read"]


def test_one_a_person_corrected_is_not_made_again(sermon, capsys):
    path = sermon.home / "data" / "transcripts" / f"{sermon.id}.json"
    path.write_text(path.read_text().replace("w7 ", "seven "))
    said, record = again(sermon, instead(200, 5), capsys)
    assert "seven" in path.read_text() and "again" not in steps(record)["read"] and not [x for x in record["history"] if x["what"] == "repaired"], said
    code, said = sermon.kit("transcripts", "--again", sermon.id, capsys=capsys)
    assert "1 not transcribed again" in said and "--again --replace" in said, said


def test_a_sermon_named_is_transcribed_again_whatever_is_known_of_it(sermon, capsys, monkeypatch):
    from test_transcripts import transcriber

    assert sermon.kit("transcripts", "--again", capsys=capsys)[0] == 1  # not every sermon there is
    transcriber(sermon, monkeypatch, lambda job: {"transcript": transcript(instead(200, 5))})
    assert "No transcript is missing words" in sermon.kit("transcripts", "--fix", sermon.id, capsys=capsys)[1]
    code, said = sermon.kit("transcripts", "--again", sermon.id, capsys=capsys)
    assert code == 0 and "transcribed 1 again" in said and "20 words in 100 differ" in said, said
    assert sermon.records.read(sermon.id)["history"][-1]["note"].startswith("Transcribed again. 20 words")
    assert "again" in steps(sermon.records.read(sermon.id))["read"]


# Another recording ----------------------------------------------------------------------

WHOLE = """title = "W"
[steps.take-in]
tool = "take-in"
[steps.transcribe]
tool = "custom-hear"
after = ["take-in"]
[steps.read]
tool = "read-transcript"
after = ["transcribe"]
with = { whole_service = true }
[steps.ok]
pause = "Is that where it is?"
after = ["read"]
[steps.cut]
tool = "cut-recording"
after = ["ok"]
"""


@pytest.fixture
def service(sermon, tmp_path):
    """A whole service that has been read, and is not cut yet."""
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=600", "-b:a", "32k", tmp_path / "first.mp3")
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=400:duration=600", "-b:a", "32k", tmp_path / "better.mp3")
    sermon.flow("whole", WHOLE)
    sermon.id = "2026-03-15-rest"
    record = sermon.sermon(sermon.id, flow="whole", title="Rest", date="2026-03-15")
    put = sermon.records.put
    put(record, "recording", {"file": str(tmp_path / "first.mp3"), "kind": "audio", "duration": 600.0, "fingerprint": "sha256:" + "1" * 64}, by="tool", tool="take-in")
    put(record, "transcript", transcript(SAID), by="tool", tool="custom-hear")
    put(record, "summary", "The old summary.", by="agent", tool="read-transcript")
    put(record, "sermon_bounds", {"start": 100, "end": 400}, by="agent", tool="read-transcript")
    flow = sermon.flows.get("whole")
    steps(record).update({s: {"done": "2026-03-15T00:00:00+00:00", "tool": "t", "by": "tool", "showed": sermon.flows.shown(flow, flow.steps[s], record)}
                          for s in ("take-in", "transcribe", "read")})
    sermon.records.save(record)
    sermon.folder, sermon.better = sermon.home / "work" / sermon.id, tmp_path / "better.mp3"
    return sermon


def asked_for(church) -> tuple:
    record, flow = church.records.read(church.id), church.flows.get("whole")
    assert church.flows.state(flow, record)["read"]["state"] == "ready"
    return church.runner.make_job(flow.steps["read"], record, None, flow).gives


@needs_ffmpeg
@pytest.mark.parametrize("first", ["the transcript", "the recording"])
def test_of_another_recording_everything_is_read_again_where_the_sermon_is_too(service, capsys, first):
    """Only the summary, topics and sections were asked for, and the cut had nothing to go by."""
    if first == "the transcript":  # made again of the same one: only what was written from it
        again(service, instead(200, 5), capsys)
        assert asked_for(service) == ("summary", "topics", "sections")
    said = service.kit("set", service.id, "recording", service.better, capsys=capsys)[1]
    assert "to be done again: transcribe" in said, said
    (service.folder / "heard.json").write_text(json.dumps(transcript(instead(400, 2))))
    code, said = service.kit("do", service.id, "transcribe", capsys=capsys)
    assert code == 0, said
    assert "sermon_bounds" in asked_for(service) and "summary" in asked_for(service)


@needs_ffmpeg
def test_what_a_person_said_of_the_recording_before_is_told_and_asked(service, capsys):
    service.kit("set", service.id, "sermon_bounds", '{"start": 120, "end": 380}', capsys=capsys)
    said = service.kit("set", service.id, "recording", service.better, capsys=capsys)[1]
    line = "another recording has come since a person said where the sermon is. They said from 2:00 (120.0 s) to 6:20 (380.0 s)"
    assert line in said and "churchkit set 2026-03-15-rest sermon_bounds" in said, said
    record, flow = service.records.read(service.id), service.flows.get("whole")
    ask = lambda: " ".join(service.flows.at_the_question(flow, flow.steps["ok"], record))
    assert not service.records.has(record, "sermon_bounds") and line in ask()
    # The agent's answer for the new one does not hide it; the person's own does.
    service.records.put(record, "sermon_bounds", {"start": 90, "end": 390}, by="agent", tool="read-transcript")
    assert line in ask() and service.check.check().errors == []
    service.records.put(record, "sermon_bounds", {"start": 95, "end": 390}, by="person")
    assert line not in ask()


@needs_ffmpeg
@pytest.mark.parametrize("words", [instead(400, 2), instead(20, 40)], ids=["much", "little"])
@pytest.mark.parametrize("wrote", ["a person", "nobody"])
def test_the_sermon_is_looked_for_in_another_recording_whoever_wrote_the_summary(service, capsys, wrote, words):
    """The reading stayed done, so nobody was asked where the sermon is, and it stopped at the cut."""
    record = service.records.read(service.id)
    if wrote == "nobody":
        service.records.take_off(record, "summary")
    else:
        service.records.put(record, "summary", "What the pastor wrote.", by="person")
    service.records.save(record)
    service.kit("set", service.id, "recording", service.better, capsys=capsys)
    (service.folder / "heard.json").write_text(json.dumps(transcript(words)))
    code, said = service.kit("do", service.id, "transcribe", capsys=capsys)
    assert code == 0 and "the recording is another one" in said and f"churchkit do {service.id} read" in said, said
    assert "sermon_bounds" in asked_for(service)
    if wrote == "a person":
        assert "What a person wrote stays (summary)" in said and service.records.read(service.id)["summary"] == "What the pastor wrote."


@pytest.mark.parametrize("others", [True, False], ids=["the reading had been skipped", "the reading is still to be done"])
def test_a_summary_given_outside_the_flow_is_written_again_too(sermon, capsys, others):
    """One given with `churchkit use`: the step of the flow was never done, and only the figure was said."""
    sermon.flow("g", FLOW.replace('title = "F"', 'title = "G"').replace('after = ["transcribe"]', 'after = ["transcribe"]\n[steps.end]\npause = "Is it well?"\nafter = ["read"]'))
    record = sermon.sermon("2026-03-22-use", flow="g", title="Use", date="2026-03-22")
    sermon.id, sermon.folder = record["id"], sermon.home / "work" / record["id"]
    sermon.folder.mkdir(parents=True, exist_ok=True)
    (sermon.folder / "sermon.mp3").write_bytes(b"sound")
    put_file(record, "recording", {"file": "sermon.mp3", "kind": "audio"})
    put = sermon.records.put
    put(record, "transcript", transcript(SAID), by="tool", tool="custom-hear")
    put(record, "summary", "The old summary.", by="agent", tool="read-transcript")
    if others:
        for piece, value in (("topics", ["Grace"]), ("sections", [{"start": 0, "title": "One"}, {"start": 100, "title": "Two"}, {"start": 200, "title": "Three"}])):
            put(record, piece, value, by="agent", tool="read-transcript")
    steps(record).update({s: {"done": "2026-03-22T00:00:00+00:00", "tool": "t", "by": "tool"} for s in ("take-in", "transcribe")})
    sermon.records.save(record)
    said, record = again(sermon, instead(200, 5), capsys)
    assert "is to be written again (summary" in said and f"churchkit do {sermon.id} read" in said, said
    state = sermon.flows.state(sermon.flows.get("g"), record)
    assert state["read"]["state"] == "ready" and state["end"]["state"] == "waiting", state
