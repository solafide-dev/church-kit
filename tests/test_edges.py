"""Where a sermon is cut out of a longer recording: the words at its two ends, the cut, and
cutting it again."""

import json

import pytest

from conftest import end, file, steps, tool_file
from test_tools import ffmpeg, needs_ffmpeg

# What Whisper wrote as one sentence across a silence (12.0 to 16.0 here), with the time of
# each word: "Thank" begun in the silence, as Whisper does.
SAID = [(0.5, 1.0, " Please"), (1.0, 1.6, " sit."), (5.0, 5.4, " The"), (5.4, 6.0, " shepherd"), (6.0, 6.8, " knows."),
        (10.0, 10.4, " Glory"), (10.4, 10.9, " forever."), (11.0, 11.9, " Amen."), (11.9, 12.8, " Thank"), (16.5, 16.8, " you,"), (16.8, 17.2, " John.")]


def heard(length, *silent):
    return [not any(a <= i / 10 < b for a, b in silent) for i in range(int(length * 10))]


def test_no_word_is_left_in_a_silence_and_a_silence_after_a_full_stop_ends_a_sentence():
    from kit import hearing

    placed = hearing.place(SAID, heard(18, (1.8, 4.9), (12.0, 16.0)))
    assert [w[2] for w in placed] == [w[2] for w in SAID]
    assert placed[8][0] >= 15.7 and placed[8][1] <= 16.5 and 11.9 <= placed[7][1] <= 12.2, placed
    rows = [r[2] for r in hearing.sentences(placed)]
    assert "Glory forever. Amen." in rows and "Thank you, John." in rows and "Please sit." in rows, rows
    # A last word with nothing said after it stays before the silence.
    assert hearing.place([(1.0, 1.4, " All"), (1.4, 5.0, " things.")], heard(8, (2.0, 8.0)))[1][1] <= 2.2
    assert hearing.place(SAID, []) == SAID


def test_a_preachers_pause_inside_a_sentence_does_not_divide_it():
    from kit import hearing

    grace = [(0.0, 0.3, " It"), (0.3, 0.5, " is"), (0.5, 0.7, " by"), (0.7, 1.2, " grace"), (1.2, 1.5, " you")]
    for pause in (4, 12):
        saved = [(1.5 + pause, 1.8 + pause, " have"), (1.8 + pause, 2.0 + pause, " been"), (2.0 + pause, 2.6 + pause, " saved.")]
        assert hearing.sentences(grace + saved) == [[0.0, round(2.6 + pause, 2), "It is by grace you have been saved."]]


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
    assert file(record, "recording")["file"].startswith("leveled"), said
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
    code, said = church.kit("set", sermon, "sermon_bounds", '{"start": 3, "end": 126}', "--further", capsys=capsys)
    assert code == 0 and "nothing is transcribed or read again" in said and "is to be 23 to 146" in said and "w145\", until" in said, said
    assert church.records.get(church.records.read(sermon), "sermon_bounds") == {"start": 23.0, "end": 146.0, "of": "whole"}
    record, words = _yes(church, capsys)
    assert (words[0], words[-1]) == ("w23", "w145") and record["sections"][0]["start"] == 7

    # A word put right by a person, then two words more at each end than the first time.
    path = church.home / "data" / record["transcript"]["file"]
    path.write_text(path.read_text().replace("w100 ", "wHundred "))
    code, said = church.kit("set", sermon, "sermon_bounds", '{"start": 18, "end": 152}', capsys=capsys)
    assert code == 0 and "the sermon was 23 to 146 seconds, and is to be 18 to 152" in said, said
    record, words = _yes(church, capsys)
    assert (words[0], words[-1], len(words)) == ("w18", "w151", 134) and "wHundred" in words
    assert media.probe(church.work / file(record, "recording")["file"])["duration"] == pytest.approx(134, abs=1)
    segments = church.records.get(record, "transcript")["segments"]
    assert segments[1][2].startswith("w20 w21 w22 w23") and segments[1][0] == 2.0  # one sentence again
    assert record["sections"] == [{"topic": "Grace", "start": 12, "end": 102, "note": ""}]
    assert church.kit("check", capsys=capsys)[0] == 0

    # Without the longer recording: where to put it back, and it is still trimmed from what is here.
    whole = next(church.work.glob("2026-03-08*.mp3"))
    away = whole.rename(church.home / "away.mp3")
    code, said = church.kit("set", sermon, "sermon_bounds", '{"start": 17, "end": 152}', capsys=capsys)
    assert code == 1 and f"put it back at work/{sermon}/{whole.name}" in said and "--further" in said, said
    church.kit("set", sermon, "sermon_bounds", '{"start": 0, "end": 130}', "--further", capsys=capsys)
    assert church.records.get(church.records.read(sermon), "sermon_bounds") == {"start": 0, "end": 130}
    record, words = _yes(church, capsys)
    assert (words[0], words[-1]) == ("w18", "w147")
    assert away.exists()


@needs_ffmpeg
def test_an_end_inside_a_sentence_is_heard_again_or_said_to_be_a_guess(cutting, capsys, monkeypatch):
    from kit import edges

    church, sermon = cutting, cutting.id
    (church.work / "words.json").unlink()  # transcribed by a version before 0.7.2
    code, said = church.kit("set", sermon, "sermon_bounds", '{"start": 20, "end": 145}', capsys=capsys)
    assert "only guessed" in said and f"churchkit edges {sermon}" in said, said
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
             '[steps.publish]\ntool = "save"\nafter = ["post"]\n')
    cut = ('title = "S"\nexpects = ["title", "date", "bounds", "recording"]\n[steps.check]\npause = "Where."\n[steps.cut]\ntool = "cut-recording"\nafter = ["check"]\n'
           '[steps.level]\ntool = "level-audio"\nafter = ["cut"]\n')
    own = cut.replace('tool = "level-audio"', 'tool = "custom-tellall"')
    # The approval beside the check, after the posts and not after the cut; and two that both let the cut through.
    beside = ('[steps.slide]\ntool = "slide-plain"\n[steps.approve]\npause = "All of it."\nafter = ["slide"]\n[steps.post]\ntool = "post"\n'
              'after = ["approve", "level"]\nwith = { place = "youtube" }\n[steps.publish]\ntool = "save"\nafter = ["post"]\n')
    both = beside.replace('[steps.post]', '[steps.trim]\ntool = "cut-recording"\nafter = ["approve"]\n[steps.post]')
    church.own_tool("tellall", 'task = "level-the-audio"\nkind = "program"\ntitle = "T"\nabout = "T."\n', "def run(job):\n    return {}\n")
    flows = church.flows
    for name, text, about in (("two", cut + later, False), ("one", cut + later.replace('[steps.approve]\npause = "All of it."\nafter = ["level"]\n', "").replace('"approve"', '"level"'), True),
                              ("bare", cut, True), ("own", own + later, True), ("beside", cut + beside, False), ("both", cut + both, True)):
        flow = church.flow(name, text)
        record = church.sermon(id=f"2026-01-04-{name}", flow=name, title="T", date="2026-01-04")
        showed = flows.shown(flow, flow.steps["check"], record)
        assert ("speaker" in showed, "title" in showed) == (about, about), name
        if "approve" in flow.steps:
            showed = flows.shown(flow, flow.steps["approve"], record)
            assert {"title", "speaker", "passage", "date", "picture" if name in ("beside", "both") else "recording"} <= set(showed)


@needs_ffmpeg
def test_the_name_and_the_yes_to_the_cut_in_one_message(cutting, capsys):
    """With the approval beside the cut, whichever is answered first: the approval is asked again, and nothing goes out before it."""
    church, sermon = cutting, cutting.id
    beside = ('[steps.look]\npause = "All of it."\nafter = ["read"]\n[steps.publish]\ntool = "save"\nafter = ["look", "level", "subtitles"]\n')
    flow = church.flow("cutting", FLOW.replace('[steps.propose]\ntool = "custom-propose"\nafter = ["read"]\n', "").replace('["propose"]', '["read"]') + beside)
    states = lambda: {s: w["state"] for s, w in church.flows.state(flow, church.records.read(sermon)).items()}
    church.kit("next", capsys=capsys)
    assert church.kit("pass", sermon, "look", "--by", "the pastor", capsys=capsys)[0] == 0
    church.kit("set", sermon, "speaker", "John Smith", capsys=capsys)
    code, said = church.kit("pass", sermon, "check", "--by", "the pastor", capsys=capsys)
    assert code == 0 and states()["look"] == "ready", said
    code, said = church.kit("pass", sermon, "look", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "speaker changed" in said, said
    for step in ("cut", "level", "subtitles"):
        church.kit("do", sermon, step, capsys=capsys)
    assert states() == {**dict.fromkeys(flow.steps, "done"), "look": "ready", "publish": "waiting"}
    church.kit("set", sermon, "title", "Another", capsys=capsys)
    assert states()["check"] == "done"


@pytest.fixture
def cut(cutting, capsys):
    """The same, cut once: words 20 to 149."""
    (cutting.work / "propose/answer.json").write_text('{"custom-proposed": "yes"}')
    cutting.kit("do", cutting.id, "propose", capsys=capsys)
    _yes(cutting, capsys)
    return cutting


def _asks(church, capsys, start, end, *more):
    return church.kit("set", church.id, "sermon_bounds", json.dumps({"start": start, "end": end}), *more, capsys=capsys)


@needs_ffmpeg
def test_a_move_is_not_lost_to_a_cut_that_is_running_and_can_be_taken_back(cut, capsys, monkeypatch):
    from kit import edges, locks, runner

    church, sermon = cut, cut.id
    was = church.records.read(sermon)
    code, said = _asks(church, capsys, 22, 146)
    assert code == 0 and f"Ask first. Run `churchkit next {sermon}`" in said, said
    asked = church.records.read(sermon)
    # What was printed is not all there is to tell them: the question is put by `next`.
    assert church.kit("pass", sermon, "check", "--by", "the pastor", capsys=capsys)[0] == 1
    running = locks.take(sermon, "cut")
    for more in ((), ("--further",)):
        code, said = _asks(church, capsys, 5, 90, *more)
        assert code == 1 and "is being cut just now. Nothing was set" in said, said
    code, said = church.kit("unset", sermon, "sermon_bounds", capsys=capsys)
    assert code == 1 and "being cut just now. Nothing was taken off" in said, said
    locks.let_go(running)
    assert church.records.read(sermon) == asked

    # No to the move: all is as it was, and nobody is asked again.
    said = church.kit("unset", sermon, "sermon_bounds", capsys=capsys)[1]
    assert "the sermon stays as it is cut now" in said and church.records.read(sermon) == was, said
    church.kit("go", capsys=capsys)
    assert church.records.read(sermon) == was

    # A cut that was made and not written down leaves nothing behind for the next one.
    _asks(church, capsys, 30, 159.5)
    real = runner.accept
    monkeypatch.setattr(runner, "accept", lambda job, *a, **k: (_ for _ in ()).throw(SystemExit("the disk is full")) if job.step == "cut" else real(job, *a, **k))
    church.kit("next", capsys=capsys)
    church.kit("pass", sermon, "check", "--by", "the pastor", capsys=capsys)
    assert "the disk is full" in church.kit("go", capsys=capsys)[1]
    monkeypatch.setattr(runner, "accept", real)
    church.kit("go", capsys=capsys)
    segments = church.records.get(church.records.read(sermon), "transcript")["segments"]
    assert segments[0] == [0.0, 9.5, SEGMENTS[3][2]] and segments[-1][2].endswith("w159")
    assert not (church.work / "cut-aside.json").exists()

    # Stopped when the record had it, and before what was left out was put in its place: the next move finds it.
    _asks(church, capsys, 40, 139.5)
    was = church.records.read(sermon)
    with monkeypatch.context() as stopped:
        stopped.setattr(edges, "cut_is_written", lambda record: (_ for _ in ()).throw(KeyboardInterrupt()))
        church.kit("next", capsys=capsys)
        church.kit("pass", sermon, "check", "--by", "the pastor", capsys=capsys)
        with pytest.raises(KeyboardInterrupt):
            church.kit("go", capsys=capsys)
    assert edges.whole(was)[0]["start"] == 30  # not taken up for the sermon as it was before that cut
    assert (church.work / "cut-aside.json").exists()
    code, said = _asks(church, capsys, 35, 149.5)
    assert code == 0 and "the sermon was 40 to 139.5 seconds" in said, said
    assert not (church.work / "cut-aside.json").exists()
    record, words = _yes(church, capsys)
    assert (words[0], words[-1]) == ("w35", "w149")


@needs_ffmpeg
def test_what_a_person_gave_after_the_cut_is_not_dropped_for_the_old_one(cut, capsys, tmp_path):
    from kit import edges

    church, sermon = cut, cut.id
    transcript = church.records.get(church.records.read(sermon), "transcript")
    record = church.records.read(sermon)
    given = {**transcript, "segments": [[a, b, t.replace("w", "x")] for a, b, t in transcript["segments"]]}
    church.records.put(record, "transcript", given, by="person")
    assert "transcript is not the one the cut left" in edges.whole(record)[1]
    church.records.put(record, "transcript", transcript, by="person")
    assert edges.whole(record)[0]

    # Its video: it would go out with the ends it has.
    clip = tmp_path / "clip.mp4"
    clip.write_bytes(b"x")
    record = church.records.read(sermon)
    church.records.put(record, "video", {"file": str(clip)}, by="person")
    church.records.save(record)
    for more in ((), ("--further",)):
        code, said = _asks(church, capsys, 1, 120, *more)
        assert code == 1 and "a person gave its video" in said and f"churchkit unset {sermon} video" in said, said
    church.kit("unset", sermon, "video", "--replace", capsys=capsys)

    # Nor is one taken while a move waits: it would keep the ends the sermon has now.
    for more in ((), ("--further",)):
        assert _asks(church, capsys, 1 if more else 22, 120, *more)[0] == 0
        for piece in ("subtitles", "video"):
            code, said = church.kit("set", sermon, piece, clip, capsys=capsys)
            assert code == 1 and "is being moved" in said and "Nothing was set" in said and f"unset {sermon} sermon_bounds" in said, said
        church.kit("unset", sermon, "sermon_bounds", capsys=capsys)
    assert church.kit("set", sermon, "video", clip, capsys=capsys)[0] == 0
    church.kit("unset", sermon, "video", "--replace", capsys=capsys)

    # Its recording, as long as the one before: a move waiting is said to be impossible, and a trim is of the new one.
    better = tmp_path / "better.mp3"
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=3000:duration=129.5", "-c:a", "libmp3lame", better)
    assert _asks(church, capsys, 22, 146)[0] == 0
    church.kit("set", sermon, "recording", better, capsys=capsys)
    said = church.kit("next", capsys=capsys)[1]
    assert "it cannot be cut as was asked. Its recording is not the one the cut left" in said, said
    church.kit("unset", sermon, "sermon_bounds", capsys=capsys)
    code, said = _asks(church, capsys, 22, 146)
    assert code == 1 and "Its recording is not the one the cut left" in said and "--further" in said and "Nothing was set" in said, said
    code, said = _asks(church, capsys, 0, 120, "--further")
    assert code == 0 and "Its recording is not the one" in said and church.records.get(church.records.read(sermon), "sermon_bounds") == {"start": 0, "end": 120}, said
    _yes(church, capsys)
    assert json.loads((church.work / "cut.json").read_text())["recording"]["file"] == "better.mp3"


def test_on_a_posted_sermon_the_saving_waits_for_the_cut_and_its_yes(church):
    flows = church.flows
    flow = church.flow("posted", 'title = "P"\nexpects = ["title", "date", "bounds", "recording", "transcript", "wording"]\n'
                       '[steps.check]\npause = "Where."\n[steps.cut]\ntool = "cut-recording"\nafter = ["check"]\n'
                       '[steps.post]\ntool = "post"\nafter = ["cut"]\nwith = { place = "youtube" }\n[steps.publish]\ntool = "save"\nafter = ["post"]\n')
    record = church.sermon(flow="posted", transcript=True)
    steps(record).update({s: {"done": "2026-03-08T00:00:00+00:00", "by": "x", **({} if s == "check" else {"tool": "x"})} for s in flow.steps})
    end(record, "2026-03-09T00:00:00+00:00")
    before = json.dumps([record, record.work], sort_keys=True)
    assert flows.cut_again(flow, record, flow.steps["cut"], "moved") == ["check"]
    church.records.put(record, "sermon_bounds", {"start": 1, "end": 90, "of": "whole"}, by="person")
    states = lambda: {s: w["state"] for s, w in flows.state(flow, record).items()}
    assert states() == {"check": "ready", "cut": "waiting", "post": "done", "publish": "waiting"}
    steps(record)["check"].pop("again")
    assert states()["publish"] == "waiting"
    steps(record)["cut"].pop("again")
    assert states()["publish"] != "waiting"
    flows.cut_stays(flow, record)
    record["history"] = record["history"][:1]  # but for the line that says what was asked for
    assert json.dumps([record, record.work], sort_keys=True) == before


# What is true of an end -------------------------------------------------------------------


def test_what_is_left_out_after_a_song_is_said_however_far_off_it_is(church):
    """B: "Nothing said after them is left out" was said when much was, four minutes on."""
    from kit import edges

    segments = [[0.0, 3.0, "Our first song."], [300.0, 304.0, "Turn to John 10."], [900.0, 902.0, "Glory forever. Amen."],
                [1164.0, 1167.0, "This is our closing hymn."], [1300.0, 1303.0, "Go in peace."]]
    first, last = edges.lines(segments, [], 299.0, 903.0)
    assert 'left out before them: "Our first song.", until 0:03' in first and "Between the two are 4 minutes 57 seconds with no words" in first, first
    assert 'left out after them: "This is our closing hymn.", from 19:24' in last and "4 minutes 22 seconds" in last and "Go in peace" not in last, last
    # And where there is nothing, only that is said.
    first, last = edges.lines(segments[1:3], [], 299.0, 903.0)
    assert first.endswith("The transcript has no words before them.") and last.endswith("The transcript has no words after them.")


def test_a_song_kept_at_an_end_does_not_hide_the_sermons_own_words(church):
    """An end over a minute from the sermon's last word: the words nearest the other end were given for it."""
    from kit import edges

    segments = [[10.0, 14.0, "Good morning and welcome."], [600.0, 604.0, "Let us stand and sing."], [900.0, 904.0, "Now for the notices."]]
    last = edges.lines(segments, [], 5.0, 800.0)[1]
    assert 'Let us stand and sing.", until 10:04' in last and "Now for the notices." in last, last
    segments = [[10.0, 14.0, "Good morning."], [600.0, 604.0, "Let us open our Bibles."], [1900.0, 1904.0, "Amen and amen."]]
    first = edges.lines(segments, [], 300.0, 1910.0)[0]
    assert 'First words kept: "Let us open our Bibles.' in first and "from 10:00" in first and "Good morning." in first, first


@pytest.fixture
def room(tmp_path):
    """Half a minute of somebody speaking (a word each half second, 0.35 s long), in a room whose
    noise is only 28 dB below them, with a pause from 14 to 16 seconds and a song from 24 on."""
    file = tmp_path / "room.wav"
    voice = "0.3*sin(2*PI*200*t)*lt(mod(t\\,0.5)\\,0.35)*(lt(t\\,14)+between(t\\,16\\,21))"
    song = "0.25*sin(2*PI*330*t)*(0.75+0.25*sin(2*PI*0.7*t))*gte(t\\,24)"
    ffmpeg("-f", "lavfi", "-i", f"aevalsrc={voice}+{song}+0.0146*(random(0)*2-1):s=16000:d=40", file)
    words = [[t / 2, t / 2 + 0.35, f"w{t}"] for t in (*range(28), *range(32, 42))]
    segments = [[0.0, 13.85, " ".join(w[2] for w in words[:28])], [16.0, 20.85, " ".join(w[2] for w in words[28:])]]
    return str(file), segments, words


@needs_ffmpeg
def test_a_pause_in_a_noisy_room_is_a_pause_and_a_song_is_not_called_a_word(church, room):
    """C: the room's noise was taken for sound, so a word was said to be cut short at true pauses."""
    from kit import edges

    file, segments, words = room
    said = lambda start, end: edges.lines(segments, words, start, end, file)
    first, last = said(15.0, 21.8)
    assert "no pause" not in first + last and "no words (music" not in first + last, (first, last)
    # Within a word it is still said, at either end.
    assert "a word may be cut short" in said(18.15, 21.8)[0] and "a word may be cut short" in said(0.0, 12.2)[1]
    # A soft word, no louder over the room than a pause is, is still one when its times say so.
    soft = [*words, [21.5, 22.4, "amen"]]
    assert "a word may be cut short" in edges.lines([*segments, [21.5, 22.4, "amen"]], soft, 15.0, 22.0, file)[1]
    # In the song it is a song: no word is cut, and some of it is kept.
    last = said(15.0, 28.5)[1]
    assert "cut short" not in last and "of sound with no words (music, most often) follow the last of them, and are kept" in last, last
    assert "though no word is near" in said(15.0, 24.6)[1]
