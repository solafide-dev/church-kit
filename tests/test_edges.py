"""Where a sermon is cut out of a longer recording: the words at its two ends, the cut, and
cutting it again."""

import json

import pytest

from conftest import tool_file
from test_tools import ffmpeg, needs_ffmpeg

# What Whisper wrote as one sentence across a silence (12.0 to 16.0 here), with the time of
# each word: "Thank" begun in the silence, as Whisper does.
SAID = [(0.5, 1.0, " Please"), (1.0, 1.6, " sit."), (5.0, 5.4, " The"), (5.4, 6.0, " shepherd"), (6.0, 6.8, " knows."),
        (10.0, 10.4, " Glory"), (10.4, 10.9, " forever."), (11.0, 11.9, " Amen."), (11.9, 12.8, " Thank"), (16.5, 16.8, " you,"), (16.8, 17.2, " John.")]


def heard(length, *silent):
    return [not any(a <= i / 10 < b for a, b in silent) for i in range(int(length * 10))]


def test_no_word_is_left_in_a_silence_and_a_silence_after_a_full_stop_ends_a_sentence():
    whisper = tool_file("transcribe", "whisper")
    placed = whisper.place(SAID, heard(18, (1.8, 4.9), (12.0, 16.0)))
    assert [w[2] for w in placed] == [w[2] for w in SAID]
    assert placed[8][0] >= 15.7 and placed[8][1] <= 16.5 and 11.9 <= placed[7][1] <= 12.2, placed
    rows = [r[2] for r in whisper.sentences(placed)]
    assert "Glory forever. Amen." in rows and "Thank you, John." in rows and "Please sit." in rows, rows
    # A last word with nothing said after it stays before the silence.
    assert whisper.place([(1.0, 1.4, " All"), (1.4, 5.0, " things.")], heard(8, (2.0, 8.0)))[1][1] <= 2.2
    assert whisper.place(SAID, []) == SAID


def test_a_sentence_is_divided_by_the_times_of_its_words(church):
    from kit import edges

    segments = [[0.5, 6.8, "Please sit. The shepherd knows."], [10.0, 17.2, "Glory forever. Amen. Thank you, John."]]
    words = edges.joined(SAID[:8] + [(16.2, 16.5, " Thank"), *SAID[9:]])
    before, inside, after = edges.divided(segments, 4.5, 12.5, words)
    assert [r[2] for r in before] == ["Please sit."] and [r[2] for r in after] == ["Thank you, John."]
    assert inside == [[5.0, 6.8, "The shepherd knows."], [10.0, 11.9, "Glory forever. Amen."]]
    assert not edges.crossing(segments, 4.5, 12.5, words)
    said = edges.lines(segments, words, 4.5, 12.5)
    assert 'Last words left out before them: "Please sit.", until 0:01 (1.6 s)' in said[0] and "guess" not in "".join(said), said
    assert 'Glory forever. Amen.", until 0:11 (11.9 s). First words left out after them: "Thank you, John.", from 0:16 (16.2 s)' in said[1], said
    # A person's correction keeps the words' times; times of other words are not taken.
    corrected = [segments[0], [10.0, 17.2, "Glory for ever. Amen. Thank you, Jon."]]
    assert edges.divided(corrected, 4.5, 12.5, words)[1][-1][2] == "Glory for ever. Amen."
    assert edges.crossing(segments, 4.5, 12.5, [[t, t + 0.2, "other"] for t in range(18)]) == segments
    assert "only guessed" in edges.lines(segments, [], 4.5, 12.5)[1]
    # With an end outside every sentence, nothing is divided and no text is touched.
    assert edges.divided(segments, 0, 18, [])[1] == segments


FLOW = """title = "Cut"
[steps.take-in]
tool = "take-in"
[steps.transcribe]
tool = "custom-hear"
after = ["take-in"]
[steps.read]
tool = "custom-reader"
after = ["transcribe"]
[steps.propose]
tool = "custom-propose"
after = ["read"]
[steps.check]
pause = "Where it starts and stops."
after = ["propose"]
[steps.cut]
tool = "cut-recording"
after = ["check"]
[steps.level]
tool = "level-audio"
after = ["cut"]
[steps.subtitles]
tool = "make-subtitles"
after = ["cut"]
"""
WORDS = [[float(t), t + 0.5, f"w{t}"] for t in range(0, 180)]
SEGMENTS = [[float(t), t + 9.5, " ".join(f"w{n}" for n in range(t, t + 10))] for t in range(0, 180, 10)]


@pytest.fixture
def cutting(church, capsys, tmp_path):
    """A church whose cut is put to a person in a message the agent writes, up to that job."""
    sound = tmp_path / "2026-03-08 service.mp3"
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=330:duration=180", "-c:a", "libmp3lame", "-b:a", "64k", sound)
    church.own_tool("hear", 'task = "transcribe"\nkind = "program"\ntitle = "H"\nabout = "H."\n',
                    f"from kit import edges\ndef run(job):\n    edges.keep_words(job.work, {WORDS!r})\n"
                    f"    return {{'transcript': {{'model': 't', 'duration': 180.0, 'segments': {SEGMENTS!r}}}}}\n")
    church.own_tool("reader", 'task = "read-the-transcript"\nkind = "program"\ntitle = "R"\nabout = "R."\n',
                    "def run(job):\n    return {'summary': 'S', 'topics': [], 'bounds': {'start': 20, 'end': 149.5}, "
                    "'sections': [{'topic': 'Grace', 'start': 30, 'end': 120, 'note': ''}]}\n")
    church.write("custom/pieces/proposed.json", json.dumps({"title": "Proposed", "about": "When it was sent.", "schema": {"type": "string"}}))
    church.write("custom/tasks/propose.json", json.dumps({"title": "Propose", "about": "Send it.", "needs": ["bounds"], "uses": [], "gives": ["custom-proposed"]}))
    church.write("custom/tools/propose/tool.toml", 'name = "propose"\ntask = "custom-propose"\nkind = "agent"\ntitle = "P"\nabout = "P."\n')
    church.write("custom/tools/propose/prompt.md", "Send it.")
    church.flow("cutting", FLOW)
    church.kit("start", "cutting", "--file", sound, "--title", "The Good Shepherd", capsys=capsys)
    church.kit("go", capsys=capsys)
    church.id, church.work = "2026-03-08-the-good-shepherd", church.home / "work/2026-03-08-the-good-shepherd"
    church.kit("do", church.id, "propose", capsys=capsys)
    return church


def _yes(church, capsys):
    church.kit("next", capsys=capsys)
    code, said = church.kit("pass", church.id, "check", "--by", "the pastor", capsys=capsys)
    assert code == 0, said
    said = church.kit("go", capsys=capsys)[1]
    record = church.records.read(church.id)
    words = " ".join(s[2] for s in church.records.get(record, "transcript")["segments"]).split()
    subtitles = [w for w in (church.work / "subtitles.srt").read_text().split() if w.startswith("w")]
    assert subtitles == words, said
    assert record["recording"]["file"].startswith("leveled"), said
    return record, words


@needs_ffmpeg
def test_the_words_at_each_end_are_said_before_a_cut_and_it_is_cut_again_without_transcribing(cutting, capsys):
    from kit import media

    church, sermon = cutting, cutting.id
    job = next(church.work.glob("propose/job.md")).read_text()
    assert "First words kept: \"w20 w21" in job and "w149\", until 2:29 (149.5 s). First words left out after them: \"w150" in job, job
    (church.work / "propose/answer.json").write_text('{"custom-proposed": "yes"}')
    church.kit("do", sermon, "propose", capsys=capsys)
    said = church.kit("next", capsys=capsys)[1]
    assert "tell them as you ask: it ends at 2:29" in said and "Last words left out before them: \"w8 w9" in said, said

    record, words = _yes(church, capsys)
    assert (words[0], words[-1], len(words)) == ("w20", "w149", 130)
    # Trimmed on the cut recording, inside a sentence: the words cut off go from everything.
    code, said = church.kit("set", sermon, "bounds", '{"start": 3, "end": 126}', "--further", capsys=capsys)
    assert code == 0 and "nothing is transcribed or read again" in said and "is to be 23 to 146" in said and "w145\", until" in said, said
    assert church.records.read(sermon)["bounds"] == {"start": 23.0, "end": 146.0, "of": "whole"}
    record, words = _yes(church, capsys)
    assert (words[0], words[-1]) == ("w23", "w145") and record["sections"][0]["start"] == 7

    # A word put right by a person, then two words more at each end than the first time.
    path = church.home / "data" / record["transcript"]["file"]
    path.write_text(path.read_text().replace("w100 ", "wHundred "))
    code, said = church.kit("set", sermon, "bounds", '{"start": 18, "end": 152}', capsys=capsys)
    assert code == 0 and "the sermon was 23 to 146 seconds, and is to be 18 to 152" in said, said
    record, words = _yes(church, capsys)
    assert (words[0], words[-1], len(words)) == ("w18", "w151", 134) and "wHundred" in words
    assert media.probe(church.work / record["recording"]["file"])["duration"] == pytest.approx(134, abs=1)
    segments = church.records.get(record, "transcript")["segments"]
    assert segments[1][2].startswith("w20 w21 w22 w23") and segments[1][0] == 2.0  # one sentence again
    assert record["sections"] == [{"topic": "Grace", "start": 12, "end": 102, "note": ""}]
    assert church.kit("check", capsys=capsys)[0] == 0

    # Without the longer recording: where to put it back, and it is still trimmed from what is here.
    whole = next(church.work.glob("2026-03-08*.mp3"))
    away = whole.rename(church.home / "away.mp3")
    code, said = church.kit("set", sermon, "bounds", '{"start": 17, "end": 152}', capsys=capsys)
    assert code == 1 and f"put it back at work/{sermon}/{whole.name}" in said and "--further" in said, said
    church.kit("set", sermon, "bounds", '{"start": 0, "end": 130}', "--further", capsys=capsys)
    assert church.records.read(sermon)["bounds"] == {"start": 0, "end": 130}
    record, words = _yes(church, capsys)
    assert (words[0], words[-1]) == ("w18", "w147")
    assert away.exists()


@needs_ffmpeg
def test_an_end_inside_a_sentence_is_heard_again_or_said_to_be_a_guess(cutting, capsys, monkeypatch):
    from kit import edges

    church, sermon = cutting, cutting.id
    (church.work / "words.json").unlink()  # transcribed by a version before 0.7.2
    code, said = church.kit("set", sermon, "bounds", '{"start": 20, "end": 145}', capsys=capsys)
    assert "only guessed" in said and f"uv run kit edges {sermon}" in said, said
    with pytest.raises(SystemExit, match="not set up on this machine"):
        edges.main(church.records.read(sermon))
    asked = []
    monkeypatch.setattr(edges, "hear", lambda file, a, b: asked.append((a, b)) or [w for w in WORDS if a <= w[0] and w[1] <= b])
    said = church.kit("edges", sermon, capsys=capsys)[1]
    assert "w144\", until 2:24" in said and "guess" not in said and "|145.0 end|  145.0 w145" in said, said
    assert all(b - a <= 24 for a, b in asked), asked
    (church.work / "words.json").unlink()
    asked.clear()
    (church.work / "propose/answer.json").write_text('{"custom-proposed": "yes"}')
    church.kit("do", sermon, "propose", capsys=capsys)
    words = _yes(church, capsys)[1]
    assert words[-1] == "w144" and len(asked) == 1, asked


def test_a_pause_that_only_lets_a_cut_through_is_not_asked_again_for_a_speaker(church, capsys):
    """And one with no pause after it is, since what it lets out names the speaker."""
    later = ('[steps.approve]\npause = "All of it."\nafter = ["level"]\n[steps.post]\ntool = "post"\nafter = ["approve"]\nwith = { place = "youtube" }\n'
             '[steps.publish]\ntool = "send"\nafter = ["post"]\n')
    cut = ('title = "S"\nexpects = ["title", "date", "bounds", "recording"]\n[steps.check]\npause = "Where."\n[steps.cut]\ntool = "cut-recording"\nafter = ["check"]\n'
           '[steps.level]\ntool = "level-audio"\nafter = ["cut"]\n')
    own = cut.replace('tool = "level-audio"', 'tool = "custom-tellall"')
    church.own_tool("tellall", 'task = "level-the-audio"\nkind = "program"\ntitle = "T"\nabout = "T."\n', "def run(job):\n    return {}\n")
    flows = church.flows
    for name, text, about in (("two", cut + later, False), ("one", cut + later.replace('[steps.approve]\npause = "All of it."\nafter = ["level"]\n', "").replace('"approve"', '"level"'), True),
                              ("bare", cut, True), ("own", own + later, True)):
        flow = church.flow(name, text)
        record = church.sermon(id=f"2026-01-04-{name}", flow=name, title="T", date="2026-01-04")
        showed = flows.shown(flow, flow.steps["check"], record)
        assert ("speaker" in showed, "title" in showed) == (about, about), name
        if "approve" in flow.steps:
            showed = flows.shown(flow, flow.steps["approve"], record)
            assert {"title", "speaker", "passage", "date", "recording"} <= set(showed)
