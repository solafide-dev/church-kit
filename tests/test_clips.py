"""Clips: found in a sermon, timed, put in lines, cut from video, written for, posted and sent."""

from __future__ import annotations

import json
import math
import struct
import subprocess
import wave
from datetime import datetime, timedelta, timezone

import pytest

from conftest import needs_ffmpeg, put_file

ID = "2026-03-08-the-good-shepherd"
CLIP = f"clip/{ID}-his-voice"
ROWS = [[0.0, 4.0, "Good morning, church."], [10.0, 14.0, "Imagine a man with a hundred sheep."], [14.5, 18.0, "One of them is gone."],
        [18.5, 24.0, "He leaves the rest and goes after it."], [25.0, 30.0, "But why does he go?"], [40.0, 44.0, "Let us pray."]]
FLOW = '''title = "Trial"
on = "clip"
[steps.find]
tool = "find-clips"
[steps.time]
tool = "time-words"
[steps.lines]
tool = "words-in-lines"
'''
POSTING = '''title = "Trial"
on = "clip"
expects = ["video", "wording", "stretch"]
[steps.facebook]
tool = "post-clip"
with = { place = "facebook" }
'''


def a_sermon(church, rows=ROWS, **more):
    record = church.sermon(ID, speaker="John Doe", passage="John 10:1-18", **more)
    church.records.put(record, "transcript", {"model": "test", "duration": 60.0, "segments": rows}, by="tool", tool="transcribe")
    church.records.save(record)
    return record


def a_clip(church, start=10.0, end=24.0, name="his-voice", flow="", **pieces):
    sermon = church.records.read(ID)
    record = church.records.new("clip", f"{ID}-{name}", sermon=ID, title=name.replace("-", " ").capitalize(), stretch=church.clips.filled({"start": start, "end": end}, sermon), **pieces)
    if flow:
        record.work["flows"] = {flow: {}}
    church.records.save(record)
    return record


def answer(church, where, value) -> None:
    text = value if isinstance(value, str) else json.dumps(value)
    church.write(f"work/{where}/{'answer.md' if isinstance(value, str) else 'answer.json'}", text)


# Finding them ----------------------------------------------------------------------------


GOOD = {"title": "His voice", "stretch": {"start": 10.4, "end": 23.6}, "why": "A whole story.", "misheard": []}


def begun(church, *found, capsys, settings="shortest = 5\n"):
    church.write("config/find-clips.toml", settings)
    church.flow("clips", FLOW)
    a_sermon(church)
    code, said = church.kit("start", "clips", "--sermon", "latest", capsys=capsys)
    assert code == 1 and "This one is the agent's" in said
    answer(church, "_kit/find", list(found))
    return church.kit("start", "clips", "--sermon", ID, capsys=capsys)


def test_what_the_agent_finds_becomes_clips_with_the_words_that_are_there(church, capsys):
    code, said = begun(church, GOOD, capsys=capsys)
    assert code == 0 and CLIP in said and "Imagine a man with a hundred" in said, said
    job = church.read("work/_kit/find/job.md")
    assert "[10.0 - 14.0] Imagine a man with a hundred sheep." in job and "John 10:1-18" in job and f"--sermon \"{ID}\"" in job  # not "latest", which may be another by then
    clip = church.records.read(CLIP)
    assert clip["sermon"] == ID and clip["stretch"]["start"] == 10.0 and clip["stretch"]["end"] == 24.0  # where a sentence begins and ends
    assert clip["stretch"]["said"] == "Imagine a man with a hundred sheep. One of them is gone. He leaves the rest and goes after it."
    assert church.records.who_gave(clip, "stretch") == "agent" and list(church.steps(clip)) == ["find"]
    assert "found nothing" in church.clips.to_tell(clip)[0]
    code, said = church.kit("clips", ID, capsys=capsys)
    assert code == 0 and "0:10 to 0:24" in said


@pytest.mark.parametrize("piece, why", [
    ({**GOOD, "stretch": {"start": 10, "end": 12}}, "asks for 5 to 60"),
    ({**GOOD, "stretch": {"start": 24, "end": 10}}, "start"),
    ({**GOOD, "stretch": {"start": 50, "end": 70}}, "after the end"),
    ({k: v for k, v in GOOD.items() if k != "misheard"}, "missing misheard"),
])
def test_a_piece_that_cannot_be_one_is_refused_and_the_answer_kept(church, capsys, piece, why):
    code, said = begun(church, piece, capsys=capsys)
    assert code == 1 and why in said and not church.records.every(on="clip")
    assert (church.home / "work/_kit/find/answer.json").exists()


def test_more_than_asked_for_and_the_same_piece_twice_are_refused(church, capsys):
    code, said = begun(church, GOOD, {**GOOD, "title": "Again"}, capsys=capsys, settings="shortest = 5\nhow_many = 1\n")
    assert code == 1 and "asks for 1 at most" in said and "is the same piece as piece 1" in said


def test_a_piece_that_is_a_clip_already_is_not_begun_again(church, capsys):
    begun(church, GOOD, capsys=capsys)
    church.kit("start", "clips", "--sermon", ID, capsys=capsys)
    assert "clips already" in church.read("work/_kit/find/job.md")
    answer(church, "_kit/find", [{**GOOD, "title": "Another name"}])
    code, said = church.kit("start", "clips", "--sermon", ID, capsys=capsys)
    assert code == 0 and "is a clip already" in said and len(church.records.every(on="clip")) == 1
    assert not (church.home / "work/_kit/find/answer.json").exists()  # taken: it is not looked at again


def test_the_closing_card_is_counted_when_a_piece_is_found(church, capsys):
    """`longest = 90` had pieces found, timed and put in lines that were too long with their closing card."""
    from kit.stage.clip import AFTER

    find = church.tool("find-clips")
    assert church.clips.CARD == AFTER, "what a design comes with"
    assert find._longest({"longest": 90}) == find._longest({"longest": 400}) == 90 - AFTER and find._longest({"longest": 60}) == 60 - AFTER
    code, said = begun(church, GOOD, capsys=capsys, settings="shortest = 5\nlongest = 14\n")  # 13.2 seconds of words
    assert code == 1 and "the closing card takes about 3 of them: 11 at the most" in said, said
    church.write("config/find-clips.toml", "shortest = 5\nlongest = 17\n")
    code, said = church.kit("start", "clips", "--sermon", ID, capsys=capsys)
    assert code == 0 and "1 new" in said, said


def test_nothing_found_is_an_answer(church, capsys):
    code, said = begun(church, capsys=capsys)
    assert code == 0 and "0 new" in said and not (church.home / "work/_kit/find/answer.json").exists()


def test_a_person_can_choose_the_piece(church, capsys):
    church.flow("clips", FLOW)
    a_sermon(church)
    code, said = church.kit("start", "clips", "--sermon", ID, "--start", "0:10", "--end", "0:24", "--title", "His voice", capsys=capsys)
    assert code == 0 and CLIP in said, said
    assert church.records.who_gave(church.records.read(CLIP), "stretch") == "person"
    code, said = church.kit("start", "clips", "--sermon", ID, "--start", "0:11", "--end", "0:24", capsys=capsys)
    assert code == 1 and "is a clip already" in said


def test_no_clip_is_made_of_a_sermon_that_is_not_to_be_shown(church, capsys):
    church.flow("clips", FLOW)
    a_sermon(church)
    church.kit("set", ID, "public", "false", capsys=capsys)
    code, said = church.kit("start", "clips", "--sermon", ID, capsys=capsys)
    assert code == 1 and "not to be shown" in said


# The sermon under it ---------------------------------------------------------------------


def rewrite(church, rows) -> None:
    sermon = church.records.read(ID)
    church.records.write_transcript(ID, {"model": "test", "duration": 60.0, "segments": rows})
    church.records.save(sermon)


def test_a_clip_notices_when_the_sermon_changes_under_it(church):
    a_sermon(church)
    clip = a_clip(church)
    assert church.clips.under(clip)["state"] == "same"
    before = church.flows.digest(clip, "stretch")
    rewrite(church, [[a - 5, b - 5, t] for a, b, t in ROWS[1:]])  # it was cut
    held = church.clips.under(clip)
    assert held["state"] == "moved" and held["to"] == {"start": 5.0, "end": 19.0} and "are now at 5.0" in church.clips.told(clip)
    assert church.flows.digest(clip, "stretch") != before
    rewrite(church, [ROWS[0], [10.0, 24.0, "Something else is said here now, and nothing of what was."]])
    assert church.clips.under(clip)["state"] == "changed" and "other words there now" in church.clips.told(clip)
    rewrite(church, ROWS)
    assert church.flows.digest(clip, "stretch") == before


def test_a_word_put_right_elsewhere_in_the_sermon_changes_nothing(church):
    a_sermon(church)
    clip = a_clip(church)
    before = church.flows.digest(clip, "stretch")
    rewrite(church, [*ROWS[:-1], [40.0, 44.0, "Let us all pray."]])
    assert church.flows.digest(clip, "stretch") == before


def test_another_recording_under_a_clip_is_noticed(church):
    sermon = a_sermon(church)
    put_file(sermon, "recording", {"file": "a.mp3", "kind": "audio", "fingerprint": "sha256:" + "a" * 64})
    church.records.save(sermon)
    clip = a_clip(church)
    assert clip["stretch"]["of"].endswith("a" * 64)
    before = church.flows.digest(clip, "stretch")
    put_file(sermon, "recording", {"file": "a.mp3", "kind": "audio", "fingerprint": "sha256:" + "b" * 64})
    church.records.save(sermon)
    assert church.flows.digest(clip, "stretch") != before


def test_the_end_of_a_clip_in_the_quiet_takes_no_word_of_the_next_sentence(church):
    a_sermon(church)
    transcript = church.records.read_transcript(church.records.read(ID))
    assert church.clips.said_in(transcript, 18.4, 25.4) == "He leaves the rest and goes after it."


def test_what_shows_the_sermon_is_made_again_when_its_title_changes(church):
    a_sermon(church)
    clip = a_clip(church)
    before = church.flows.digest(clip, "sermon")
    sermon = church.records.read(ID)
    sermon["title"] = "The Shepherd"
    church.records.save(sermon)
    assert church.flows.digest(clip, "sermon") != before


def test_a_clip_goes_with_its_sermon_to_another_id(church):
    record = a_sermon(church)
    a_clip(church)
    church.records.rename(record, "2026-03-08-the-shepherd")
    clip = church.records.read(CLIP)
    assert clip["sermon"] == "2026-03-08-the-shepherd" and church.clips.sermon_of(clip)["id"] == clip["sermon"]


def test_a_person_moves_a_clip_with_one_command(church, capsys):
    a_sermon(church)
    a_clip(church)
    code, said = church.kit("set", CLIP, "stretch", "0:14.5-0:24", capsys=capsys)
    clip = church.records.read(CLIP)
    assert code == 0 and "One of them is gone" in said and clip["stretch"]["start"] == 14.5 and clip["stretch"]["said"].startswith("One of them")
    code, said = church.kit("set", CLIP, "stretch", "soon", capsys=capsys)
    assert code == 1 and "7:27-8:02" in said


def test_a_sermon_that_is_taken_down_names_its_clips_that_are_out(church, capsys):
    a_sermon(church)
    a_clip(church, posts=[{"at": "facebook", "url": "https://www.facebook.com/reel/9/", "id_there": "9"}])
    church.kit("set", ID, "public", "true", capsys=capsys)
    code, said = church.kit("set", ID, "public", "false", capsys=capsys)
    assert "stay where they are" in said and "reel/9" in said, said
    code, said = church.kit("check", capsys=capsys)
    assert "Take it down there, by hand" in said


def test_check_says_what_changed_under_a_clip(church, capsys):
    a_sermon(church)
    a_clip(church)
    rewrite(church, [[0.0, 24.0, "Nothing of it is left."]])
    code, said = church.kit("check", capsys=capsys)
    assert "other words there now" in said


def test_a_clip_that_moved_with_its_sermon_is_timed_where_its_words_are_now(church):
    a_sermon(church)
    clip = a_clip(church)
    rewrite(church, [[a - 5, b - 5, t] for a, b, t in ROWS[1:]])
    tool = church.tool("time-words")
    said = []

    class Job:
        record, needs = clip, {"stretch": clip["stretch"]}
        log, tell = said.append, said.append

    now = tool.where(Job, church.records.read(ID))
    assert (now["start"], now["end"]) == (5.0, 19.0) and now["said"] == clip["stretch"]["said"] and "moved there" in said[0]
    rewrite(church, [*ROWS[:2], [14.5, 18.0, "One of them has gone."], *ROWS[3:]])  # put right, and the same piece still
    assert "has gone" in tool.where(Job, church.records.read(ID))["said"] and "was corrected" in said[1]
    rewrite(church, [ROWS[0], [10.0, 24.0, "Something else is said here now, and nothing of what was."]])
    with pytest.raises(SystemExit, match="other words there now"):
        tool.where(Job, church.records.read(ID))


def test_the_sound_is_found_where_the_sermon_is_however_long_ago_it_was(church, monkeypatch):
    sermon = a_sermon(church, media=[{"id": "podcast", "at": "podcast", "kind": "audio", "url": "https://example.org/1", "file_url": "https://example.org/1.mp3?x=1",
                                      "duration": 100.0, "sermon_bounds": {"start": 12.0, "end": 72.0}}])
    sermon["transcript"].update(timed_on="podcast")
    church.records.save(sermon)
    asked = []
    monkeypatch.setattr(church.media, "download", lambda url, to: (asked.append(url), to.write_bytes(b"sound"))[0])
    for _ in range(2):  # fetched once, and kept
        path, shift = church.clips.source(church.records.read(ID), log=lambda *_: None)
        assert path.name == "audio-podcast.mp3" and shift == 0 and path.read_bytes() == b"sound"
    assert len(asked) == 1
    church.write(f"work/{ID}/a.mp3", "the recording")  # cut to begin two seconds before the sermon does
    put_file(sermon, "recording", {"file": "a.mp3", "kind": "audio", "duration": 64.0, "sermon_bounds": {"start": 2.0, "end": 62.0}})
    church.records.save(sermon)
    assert church.clips.source(church.records.read(ID))[1] == -10.0
    with pytest.raises(SystemExit, match="made from its sound"):
        church.clips.source(church.records.read(ID), "video")


def test_with_no_recording_anywhere_it_says_what_to_do(church):
    a_sermon(church)
    with pytest.raises(SystemExit, match="not on this machine"):
        church.clips.source(church.records.read(ID))


# When each word is said --------------------------------------------------------------------


def loudness(*parts) -> list[float]:
    """Levels from (seconds, decibels)."""
    return [db for seconds, db in parts for _ in range(round(seconds / 0.02))]


def test_silences_are_measured_against_the_voice_and_the_room(church):
    quiet = church.clip_words.quiet
    assert quiet(loudness((1, -20), (0.3, -70), (1, -20), (0.1, -70), (1, -20))) == [(1.0, 1.3)]
    assert quiet(loudness((2, -20), (0.5, -40), (2, -20))) == [(2.0, 2.5)]  # a room that is never still
    assert quiet([]) == []


def test_no_word_is_lit_in_a_silence(church):
    fix = church.clip_words.out_of_the_quiet
    silences = [(2.0, 2.6)]
    assert fix([[1.0, 1.9, "for,"], [1.92, 3.0, "even"]], silences)[1][0] == 2.6  # begins a moment before it, ends after it
    assert fix([[1.0, 1.5, "for,"], [2.1, 3.0, "even"]], silences)[1][0] == 2.6  # begins in it
    assert fix([[1.0, 2.2, "gift,"], [2.6, 3.0, "wrapped"]], silences)[0][1] == 2.0  # runs on into it
    assert fix([[1.0, 1.5, "a"], [1.5, 1.8, "b"]], silences) == [[1.0, 1.5, "a"], [1.5, 1.8, "b"]]


def test_a_long_pause_always_parts_what_is_heard_by_itself(church):
    parts = church.clip_words.stretches([(4.0, 4.5), (8.0, 11.0), (12.0, 12.6)], 20.0)
    assert parts == [(0.0, 8.0), (11.0, 20.0)]  # short pauses are heard across, and a bit of speech goes with what is beside it


def test_a_word_put_into_a_pause_is_put_right_by_hearing_the_piece_by_itself(church):
    whole = [[0.0, 0.5, "Come"], [0.5, 1.0, "with"], [1.2, 1.6, "empty"], [4.5, 5.0, "hands."]]  # "empty" is said after the pause

    def alone(a, b):
        return [w for w in ([0.0, 0.5, "Come"], [0.5, 1.0, "with"], [4.0, 4.4, "empty"], [4.5, 5.0, "hands."]) if a <= w[0] < b]

    got = church.clip_words.hear(alone, [(1.0, 4.0)], 5.2, "Come with empty hands.", whole)
    assert [w[0] for w in got if w[2] == "empty"] == [4.0]


def test_what_was_heard_is_written_as_the_transcript_has_it_and_each_difference_listed(church):
    words, differ = church.clip_words.beside([[0, 1, "imagine"], [1, 2, "a"], [2, 3, "a"], [3, 4, "man"]], "Imagine a man.")
    assert [w[2] for w in words] == ["Imagine", "a", "a", "man."] and len(differ) == 1 and differ[0]["heard"] == "a" and differ[0]["transcript"] == ""


HEARD = [[0.0, 0.5, "What"], [0.5, 1.0, "a"], [1.0, 1.5, "a"], [1.5, 2.0, "friend"], [2.0, 2.4, "we'll"], [2.4, 3.0, "hear."]]


def timed(church, text, said="What a friend will hear."):
    return church.clip_words.timed(church.clip_words.in_lines(text), HEARD, said)


def test_the_agent_writes_words_and_the_kit_gives_them_their_times(church):
    phrases, notes = timed(church, "What a a / “friend”\nwill hear.")
    assert phrases == [[[[0.0, 0.5, "What"], [0.5, 1.0, "a"], [1.0, 1.5, "a"]], [[1.5, 2.0, "“friend”"]]], [[[2.0, 2.4, "will"], [2.4, 3.0, "hear."]]]]
    assert not church.contracts.validate("timed_words", phrases)
    # Each place where the two hearings differ is told, with the one that was chosen.
    assert len(notes) == 2 and '"we\'ll" was heard, the transcript has "will", and the clip has "will". Listen there' in notes[1]
    assert timed(church, "What a friend / we'll hear.")[1][0].endswith('"a" was heard, the transcript has nothing, and the clip has nothing. Listen there')


GRACE = "We are saved by grace and not by works, so that no one may boast."


@pytest.mark.parametrize("handed", [
    GRACE.replace("saved", "not saved"),  # "not" is in the transcript, and in another place
    GRACE.replace("not ", ""), GRACE.replace("not", "now"), GRACE.replace("no one", "every one"),
    GRACE.replace("grace", "#").replace("works", "grace").replace("#", "works"),
    GRACE.replace("by grace", "by grace by grace"), GRACE + " works", "Now " + GRACE, GRACE.replace(" may boast.", ""),
])
def test_a_clip_never_says_what_he_did_not_nor_leaves_out_what_he_did(church, handed):
    heard = [[i * 0.5, i * 0.5 + 0.4, w] for i, w in enumerate(GRACE.split())]
    with pytest.raises(church.clip_words.Wrong, match="what was said is"):
        church.clip_words.timed(church.clip_words.in_lines(handed), heard, GRACE)


def test_a_word_that_only_one_of_the_two_has_is_told_whichever_is_chosen(church):
    heard = [[i * 0.5, i * 0.5 + 0.4, w] for i, w in enumerate(GRACE.replace("not ", "").split())]
    for handed, has in ((GRACE, '"not"'), (GRACE.replace("not ", ""), "nothing")):
        phrases, notes = church.clip_words.timed(church.clip_words.in_lines(handed), heard, GRACE)
        assert " ".join(w[2] for w in church.clips.words(phrases)) == handed
        assert notes == [f'after "by grace and", nothing was heard, the transcript has "not", and the clip has {has}. Listen there']
    heard = [[i * 0.5, i * 0.5 + 0.4, w] for i, w in enumerate(GRACE.replace("not", "now").split())]
    assert church.clip_words.timed(church.clip_words.in_lines(GRACE), heard, GRACE)[1]
    with pytest.raises(church.clip_words.Wrong):  # and nothing in place of both
        church.clip_words.timed(church.clip_words.in_lines(GRACE.replace("not ", "")), heard, GRACE)


def with_heard(church, **pieces):
    a_sermon(church)
    church.flow("clips", FLOW)
    clip = a_clip(church, flow="clips", **pieces)
    path = church.write(f"work/{CLIP}/heard.json", json.dumps({"words": HEARD, "quiet": [[2.9, 3.0]], "differ": [{"at": 2.0, "heard": "we'll", "transcript": "will"}], "transcript": "What a a friend will hear."}))
    church.records.put(clip, "heard", {"file": str(path)}, by="tool", tool="time-words")
    church.records.save(clip)
    return clip


def test_the_words_step_from_job_to_record(church, capsys):
    with_heard(church)
    code, said = church.kit("use", "words-in-lines", CLIP, capsys=capsys)
    job = church.read(f"work/{CLIP}/words-in-lines/job.md")
    assert "heard \"we'll\", the transcript \"will\"" in job and "John 10:1-18" in job
    answer(church, f"{CLIP}/words-in-lines", "What a a friend\nwill / hear.\n\nListen: \"will hear\": it was also heard as \"we'll hear\".")
    code, said = church.kit("use", "words-in-lines", CLIP, capsys=capsys)
    assert code == 0 and "listen to this place in the clip" in said, said
    clip = church.records.read(CLIP)
    assert len(clip["timed_words"]) == 2 and [w[2] for w in church.clips.words(clip["timed_words"])] == ["What", "a", "a", "friend", "will", "hear."]
    assert church.read(f"data/clips/{ID}-his-voice.json").count("\n") < 60  # a phrase to a line, not a number to a line
    code, said = church.kit("show", CLIP, capsys=capsys)
    assert "What a a friend | will / hear." in said and "0:10 to 0:24 of the sermon's recording, 14.0 seconds" in said
    held = church.clips.material(clip)
    assert held["length"] == 14.0 and held["sermon"]["speaker"] == "John Doe" and held["quiet"] == [[2.9, 3.0]] and held["sound"] is None


# Hearing it: the whole step, with a transcriber that is told what to hear ---------------------


def tone(path, seconds, spans, rate=16000) -> None:
    """A sound with a tone in these spans, and silence elsewhere."""
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1), out.setsampwidth(2), out.setframerate(rate)
        out.writeframes(b"".join(struct.pack("<h", int(9000 * math.sin(i / 8)) if any(a <= i / rate < b for a, b in spans) else 0) for i in range(int(seconds * rate))))


@needs_ffmpeg
def test_a_clips_words_are_timed_from_the_sermons_recording(church, capsys, monkeypatch):
    pytest.importorskip("numpy")
    sermon = a_sermon(church, [[3.0, 5.0, "Come with empty hands."], [6.0, 8.0, "But why?"]])
    folder = church.home / "work" / ID
    folder.mkdir(parents=True)
    tone(folder / "a.wav", 10, [(1.0, 2.0), (3.2, 4.0), (4.5, 5.0), (6.0, 8.0)])
    put_file(sermon, "recording", {"file": "a.wav", "kind": "audio", "duration": 10.0})
    church.records.save(sermon)
    clip = a_clip(church, 3.0, 5.2)
    said = [[1.0, 2.0, "Amen."], [3.2, 3.6, "Come"], [3.6, 4.0, "with"], [4.05, 4.8, "empty"], [4.8, 5.0, "hands."], [6.0, 7.0, "But"], [7.0, 8.0, "why?"]]
    transcribe = church.tools.module(church.tools.get("transcribe"))

    def open_for(settings, file):
        whole = church.media.probe(file)["duration"]
        begin = 0.5 if whole > 4 else held["start"]  # what is around the clip, and then the clip by itself
        return lambda a, b: [[w[0] - begin, w[1] - begin, w[2]] for w in said if begin + a <= (w[0] + w[1]) / 2 < begin + b]

    held = {"start": 3.05}
    monkeypatch.setattr(transcribe, "open_for", open_for, raising=False)
    monkeypatch.setattr(church.tools, "lacking", lambda *a, **k: [])
    code, printed = church.kit("use", "time-words", CLIP, capsys=capsys)
    assert code == 0, printed
    clip = church.records.read(CLIP)
    assert abs(clip["stretch"]["start"] - 3.05) < 0.05 and 5.2 < clip["stretch"]["end"] < 5.5 and clip["stretch"]["said"] == "Come with empty hands."
    heard = json.loads(church.records.file_of(clip, "heard").read_text())
    assert [w[2] for w in heard["words"]] == ["Come", "with", "empty", "hands."]
    assert abs(heard["words"][2][0] - (4.5 - clip["stretch"]["start"])) < 0.06  # after the pause it was put into
    with wave.open(str(church.records.file_of(clip, "sound"))) as sound:
        assert sound.getframerate() == 48000 and sound.getnchannels() == 2
        assert abs(sound.getnframes() / 48000 - (clip["stretch"]["end"] - clip["stretch"]["start"])) < 0.002


def timed_and_drawn(church, monkeypatch, capsys):
    """A clip on a flow, timed, put in lines, and its sermon's transcript put right in one word since."""
    pytest.importorskip("numpy")
    sermon = a_sermon(church, [[3.0, 5.0, "Come with empty hands."], [6.0, 8.0, "But why?"]])
    folder = church.home / "work" / ID
    folder.mkdir(parents=True)
    tone(folder / "a.wav", 10, [(1.0, 2.0), (3.2, 4.0), (4.5, 5.0), (6.0, 8.0)])
    put_file(sermon, "recording", {"file": "a.wav", "kind": "audio", "duration": 10.0})
    church.records.save(sermon)
    church.flow("clips", FLOW + '[steps.look]\npause = "Is it right?"\nafter = ["lines"]\n[steps.facebook]\ntool = "post-clip"\nwith = { place = "facebook" }\nafter = ["look"]\n')
    a_clip(church, 3.0, 5.2, flow="clips")
    said, hearings = [[3.2, 3.6, "Come"], [3.6, 4.0, "with"], [4.05, 4.8, "empty"], [4.8, 5.0, "hands."]], []
    transcribe = church.tools.module(church.tools.get("transcribe"))

    def open_for(settings, file):  # heard anew it comes out a little otherwise, as a transcriber does
        hearings.append(file)
        whole, late = church.media.probe(file)["duration"], 0.1 * (len(hearings) > 2)
        begin = 0.5 if whole > 4 else 3.05 - late
        return lambda a, b: [[w[0] - begin - late, w[1] - begin - late, w[2]] for w in said if begin + a <= (w[0] + w[1]) / 2 < begin + b]

    monkeypatch.setattr(transcribe, "open_for", open_for, raising=False)
    monkeypatch.setattr(church.tools, "lacking", lambda *a, **k: [])
    assert church.kit("do", CLIP, "time", capsys=capsys)[0] == 0
    church.kit("do", CLIP, "lines", capsys=capsys)
    answer(church, f"{CLIP}/lines", "Come with\nempty hands.")
    assert church.kit("do", CLIP, "lines", capsys=capsys)[0] == 0
    before = church.records.read(CLIP)
    rewrite(church, [[3.0, 5.0, "Come now with empty hands."], [6.0, 8.0, "But why?"]])
    return before, hearings


def test_a_word_put_right_moves_neither_the_ends_nor_the_times_of_a_clip(church, capsys, monkeypatch):
    before, hearings = timed_and_drawn(church, monkeypatch, capsys)
    sound = church.records.file_of(before, "sound").read_bytes()
    many = len(hearings)
    code, said = church.kit("do", CLIP, "time", capsys=capsys)
    assert code == 0 and "stays where it is" in said, said
    church.kit("do", CLIP, "lines", capsys=capsys)
    answer(church, f"{CLIP}/lines", "Come now with\nempty hands.")
    assert church.kit("do", CLIP, "lines", capsys=capsys)[0] == 0
    now = church.records.read(CLIP)
    ends = lambda clip: (clip["stretch"]["start"], clip["stretch"]["end"])
    assert ends(now) == ends(before) and len(hearings) == many and church.records.file_of(now, "sound").read_bytes() == sound
    was, is_ = ({w[2]: w[:2] for w in church.clips.words(clip["timed_words"])} for clip in (before, now))
    assert {w: is_[w] for w in was if w != "with"} == {w: t for w, t in was.items() if w != "with"} and is_["Come"][0] <= is_["now"][0] <= is_["with"][0]
    assert now["stretch"]["said"] == "Come now with empty hands."
    code, said = church.kit("do", CLIP, "time", "--again", capsys=capsys)
    assert code == 0 and len(hearings) > many, "somebody asked for new ones"


def as_an_older_version_left_it(church, given_at):
    """Timed before 0.10.1, which did not write down the stretch it heard, with ends that a person gave."""
    clip = church.records.read(CLIP)
    path = church.records.file_of(clip, "heard")
    path.write_text(json.dumps({k: v for k, v in json.loads(path.read_text(encoding="utf-8")).items() if k != "stretch"}), encoding="utf-8")
    clip["sources"]["stretch"] = {"by": "person", "tool": "find-clips", "at": given_at, "kit": "0.9.1"}
    church.records.save(clip)


@pytest.mark.parametrize("given_at, anew", [("2026-12-20T10:00:00+00:00", False), ("2099-01-01T10:00:00+00:00", True)])
def test_a_clip_that_an_older_version_timed_is_not_heard_anew_for_a_word(church, capsys, monkeypatch, given_at, anew):
    before, hearings = timed_and_drawn(church, monkeypatch, capsys)
    as_an_older_version_left_it(church, given_at)
    many = len(hearings)
    code, said = church.kit("do", CLIP, "time", capsys=capsys)
    assert code == 0 and (len(hearings) > many) == anew, said  # ends that were given after it was timed are other ends, as far as is known
    if not anew:
        now = church.records.read(CLIP)
        assert now["stretch"]["start"] == before["stretch"]["start"] and now["stretch"]["end"] == before["stretch"]["end"]


def test_a_clip_is_not_timed_anew_where_its_files_are_on_another_machine(church, capsys, monkeypatch):
    before, hearings = timed_and_drawn(church, monkeypatch, capsys)
    rewrite(church, [[3.0, 5.0, "Come with empty hands."], [6.0, 8.0, "But why?"]])  # nothing changed
    church.kit("next", CLIP, capsys=capsys)
    assert church.kit("leave", "clips", CLIP, capsys=capsys)[0] == 0 and church.kit("join", "clips", CLIP, capsys=capsys)[0] == 0
    church.kit("next", CLIP, capsys=capsys)
    assert church.kit("pass", CLIP, "look", "--by", "the pastor", capsys=capsys)[0] == 0
    clip = church.records.read(CLIP)
    for piece in ("sound", "heard"):
        church.records.file_of(clip, piece).unlink()
    many, state = len(hearings), lambda: church.flows.state(church.flows.get("clips"), church.records.read(CLIP))
    assert state()["time"]["state"] == "skipped" and "another machine" in state()["time"]["why"] and state()["look"]["state"] == "done", state()
    church.kit("go", CLIP, capsys=capsys)
    assert len(hearings) == many and state()["look"]["state"] == "done"
    rewrite(church, [[3.0, 5.0, "Come now with empty hands."], [6.0, 8.0, "But why?"]])
    church.records.jot(church.records.read(CLIP), "clips", "time", done="2026-12-27T10:00:00+00:00", by="tool", showed={"stretch": "another"})
    code, said = church.kit("do", CLIP, "time", capsys=capsys)
    assert code == 1 and "made on another machine" in said and "--again" in said and len(hearings) == many, said
    assert church.kit("do", CLIP, "time", "--again", capsys=capsys)[0] == 0 and len(hearings) > many, "asked for by name, it is made here"


def test_a_machine_without_the_sermons_folder_takes_nothing_for_changed(church):
    """The times of its words are in work/, on the machine that transcribed it. A clip that has its yes keeps it elsewhere."""
    rows = [[0.0, 20.0, "One two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty."]]
    a_sermon(church, rows)
    words = [[n * 0.5, n * 0.5 + 0.4, w] for n, w in enumerate(rows[0][2].split())]  # said twice as quickly as the sentence would have it
    church.write(f"work/{ID}/words.json", json.dumps({"of": church.records.words_fingerprint(church.records.read_transcript(church.records.read(ID))), "words": words}))
    assert church.edges.words_in(church.home / "work" / ID) == words
    clip = a_clip(church, 2.0, 4.95)
    assert clip["stretch"]["said"] == "five six seven eight nine ten"
    mark = church.flows.digest(clip, "stretch")
    assert church.clips.under(clip)["state"] == "same"
    (church.home / "work" / ID / "words.json").unlink()
    assert church.clips.under(clip)["state"] == "same" and church.flows.digest(clip, "stretch") == mark and church.clips.may_go(clip) == ""
    rewrite(church, [[0.0, 20.0, rows[0][2].replace("seven ", "heaven ")]])
    assert church.clips.under(church.records.read(CLIP))["state"] == "changed", "another word is a change on any machine"
    rewrite(church, [[30.0, 50.0, rows[0][2]]])
    assert church.clips.under(church.records.read(CLIP))["state"] != "same"


def test_other_ends_are_heard_anew(church, capsys, monkeypatch):
    before, hearings = timed_and_drawn(church, monkeypatch, capsys)
    many = len(hearings)
    church.kit("set", CLIP, "stretch", "3.3-5.1", capsys=capsys)
    church.kit("do", CLIP, "time", capsys=capsys)
    assert len(hearings) > many


def test_a_clip_whose_stretch_a_person_gives_does_not_wait_to_be_found_again(church, capsys, monkeypatch):
    before, _ = timed_and_drawn(church, monkeypatch, capsys)
    church.kit("unset", CLIP, "stretch", "--replace", capsys=capsys)
    code, said = church.kit("set", CLIP, "stretch", f"{before['stretch']['start']}-{before['stretch']['end']}", capsys=capsys)
    assert code == 0, said
    assert church.kit("do", CLIP, "time", capsys=capsys)[0] == 0
    church.kit("do", CLIP, "lines", capsys=capsys)
    answer(church, f"{CLIP}/lines", "Come now with\nempty hands.")
    assert church.kit("do", CLIP, "lines", capsys=capsys)[0] == 0
    clip = church.records.read(CLIP)
    state = church.flows.state(church.flows.get("clips"), clip)
    assert state["find"]["state"] == "done" and state["look"]["state"] == "ready", state
    church.kit("next", CLIP, capsys=capsys)  # the question is put afresh, about what is there now
    assert church.kit("pass", CLIP, "look", "--by", "the pastor", capsys=capsys)[0] == 0
    assert clip["stretch"]["start"] == before["stretch"]["start"] and clip["stretch"]["end"] == before["stretch"]["end"]


# Words and posts --------------------------------------------------------------------------


def ready_to_post(church, way="website", name="his-voice", start=10.0, end=24.0, words="Hear his voice."):
    if not church.records.path_for(ID).exists():
        a_sermon(church)
    church.write("config/facebook.toml", f'way = "{way}"\npage = "Grace Chapel"\npage_id = "1234567890"\n')
    church.flow("posting", POSTING)
    clip = a_clip(church, start, end, name=name, flow="posting")
    video = church.write(f"work/clip/{clip['id']}/clip.mp4", "a video")
    church.records.put(clip, "video", {"file": str(video)}, by="tool", tool="make-clip")
    church.records.put(clip, "wording", {"facebook": {"title": "His voice", "words": words}}, by="agent", tool="write-clip-posts")
    church.records.save(clip)
    return clip


def test_the_words_of_the_posts_are_kept_with_the_clip(church, capsys):
    a_sermon(church)
    a_clip(church, timed_words=[[[[0.0, 1.0, "Imagine"], [1.0, 2.0, "a"], [2.0, 3.0, "man."]]]], misheard=["That he has only one sheep."])
    church.write("config/write-clip-posts.toml", 'places = ["facebook", "instagram"]\n')
    church.kit("use", "write-clip-posts", CLIP, capsys=capsys)
    job = church.read(f"work/{CLIP}/write-clip-posts/job.md")
    assert "Imagine a man." in job and "That he has only one sheep." in job and "facebook, instagram" in job
    answer(church, f"{CLIP}/write-clip-posts", {"wording": {"facebook": {"title": "x" * 101, "words": "W"}}})
    code, said = church.kit("use", "write-clip-posts", CLIP, capsys=capsys)
    assert code == 1 and "longer than 100" in said
    answer(church, f"{CLIP}/write-clip-posts", {"wording": {p: {"title": "His voice", "words": f"For {p}."} for p in ("facebook", "instagram")}})
    code, said = church.kit("use", "write-clip-posts", CLIP, capsys=capsys)
    assert code == 0 and church.records.written_words(church.records.read(CLIP))["instagram"]["words"] == "For instagram.", said


def test_by_the_website_the_agent_is_told_which_button_is_right_for_a_clip(church, capsys):
    ready_to_post(church)
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    job = church.read(f"work/{CLIP}/facebook/job.md")
    assert "**Create reel** is the right button" in job and "clip.mp4" in job and "Hear his voice." in job
    assert "do not use **Create reel**" not in job and "Other clips" in job.replace("other clips", "Other clips")
    answer(church, f"{CLIP}/facebook", {"posts": [{"at": "facebook", "url": "https://www.facebook.com/reel/9/", "id_there": "9"}]})
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    clip = church.records.read(CLIP)
    assert code == 0 and clip["posts"][0]["words"] == "Hear his voice." and "media" not in clip, said


def test_a_clip_is_never_posted_twice_nor_another_that_is_the_same_piece(church, capsys):
    clip = ready_to_post(church)
    church.records.put(clip, "posts", [{"at": "facebook", "url": "https://www.facebook.com/reel/9/", "id_there": "9"}], by="agent", tool="post-clip")
    church.records.save(clip)
    code, said = church.kit("do", CLIP, "facebook", "--again", capsys=capsys)
    assert code == 1 and "already posted to facebook" in said
    ready_to_post(church, name="the-same", start=11.0, end=24.4)
    code, said = church.kit("do", f"clip/{ID}-the-same", "facebook", capsys=capsys)
    assert code == 1 and "is the same piece" in said and "reel/9" in said
    ready_to_post(church, name="another", start=25.0, end=30.0)
    code, said = church.kit("do", f"clip/{ID}-another", "facebook", capsys=capsys)
    assert "same piece" not in said  # another piece of the same sermon goes
    ready_to_post(church, name="short", start=18.5, end=24.0)
    code, said = church.kit("do", f"clip/{ID}-short", "facebook", capsys=capsys)
    assert "same piece" not in said and "The job is written" in said  # and so does a short one inside a longer one


def test_a_clip_does_not_go_out_when_its_sermon_was_taken_down_or_changed(church, capsys):
    ready_to_post(church)
    rewrite(church, [[0.0, 24.0, "Nothing of it is left."]])
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 1 and "Nothing was posted" in said and "other words there now" in said
    rewrite(church, ROWS)
    church.kit("set", ID, "public", "false", capsys=capsys)
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 1 and "not to be shown" in said


class Reels:
    """Facebook's side of the conversation, for a clip."""

    def __init__(self, reels=(), broken="", refuse=""):
        self.reels, self.broken, self.refuse, self.asked, self.looks = list(reels), broken, refuse, [], 0

    def roads(self):
        return {a[1].split("?")[0].rpartition("/")[2] for a in self.asked if a[0] == "POST"}

    def __call__(self, settings, request):
        url, body = request.full_url, request.data or b""
        self.asked.append((request.get_method(), url, body, dict(request.header_items())))
        if "/video_reels?fields=" in url:
            return {"data": self.reels}
        if "/videos?fields=" in url:
            return {"data": []}
        if self.refuse and self.refuse.encode() in body:
            raise self.failed("Facebook answered 403. (#200) Not allowed.", 403, '{"error":{"code":200}}')
        if url.endswith("/1234567890/videos"):
            return {"upload_session_id": "s1", "video_id": "9", "start_offset": "0", "end_offset": "7"} if b"upload_phase=start" in body else {"start_offset": "1000", "end_offset": "1000"} if b"transfer" in body else {"success": True}
        if "/9?fields=status" in url:
            self.looks += 1
            if self.broken:
                return {"status": {"video_status": "processing", "processing_phase": {"status": "error", "error": {"message": self.broken}}}}
            return {"status": {"video_status": "ready", "publishing_phase": {"status": "complete", "publish_status": "published"}}, "permalink_url": "/reel/9/"} if self.looks > 1 else {"status": {"video_status": "processing"}}
        raise AssertionError(url)


def made_by_ai(church):
    church.kit("set", ID, "ai_content", "true")


def by_token(church, monkeypatch, there, size=(1080, 1920), seconds=35.0):
    monkeypatch.setenv("FACEBOOK_PAGE_TOKEN", "a-secret")
    clip = ready_to_post(church, way="token")
    code_of = church.providers.module(church.providers.get("facebook"))
    there.failed = code_of.Failed
    monkeypatch.setattr(code_of, "send", there)
    monkeypatch.setattr(code_of, "WAIT", 0)
    monkeypatch.setattr(church.media, "probe", lambda path: {"kind": "video", "width": size[0], "height": size[1], "duration": seconds})
    return clip, code_of


def test_a_clip_goes_up_by_the_road_of_a_sermon_with_its_cover(church, capsys, monkeypatch):
    """The address a Reel's file goes to is another, which a token in a secure store may not be allowed to reach."""
    there = Reels()
    clip, _ = by_token(church, monkeypatch, there)
    cover = church.write(f"work/{CLIP}/cover.jpg", "a cover")
    church.records.put(clip, "cover", {"file": str(cover)}, by="tool", tool="make-clip")
    church.records.save(clip)
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0, said
    assert there.roads() == {"videos"} and not any("rupload" in a[1] for a in there.asked)
    start, part, finish = [a[2] for a in there.asked if a[0] == "POST"]
    assert b"file_size=7" in start and b"a video" in part
    assert all(w in finish for w in (b"finish", b"Hear his voice.", b"His voice", b'name="thumb"; filename="cover.jpg"', b"a cover")) and b"is_ai_generated" not in finish
    assert church.records.read(CLIP)["posts"][0]["url"] == "https://www.facebook.com/reel/9/"
    assert not (church.home / f"work/{CLIP}/begun-facebook.json").exists()


class Labels(Reels):
    """Facebook's side, with its label for AI: `how` is what it does with one."""

    def __init__(self, how, **more):
        super().__init__(**more)
        self.how, self.label = how, []

    def __call__(self, settings, request):
        url, body = request.full_url, request.data or b""
        if url.endswith("/9?fields=post_id"):
            if self.how == "names no post":
                raise self.failed("Facebook answered 400.", 400, '{"error":{"code":100}}')
            return {"post_id": "1234567890_77"}
        if b"is_ai_generated=true" in body:
            self.label.append(url.rpartition("/")[2])
            if self.how == "refuses" or self.how == "not yet" and len(self.label) == 1:
                raise self.failed("Facebook answered 400. Content editing is not supported.", 400, '{"error":{"code":100%s}}' % (',"error_subcode":33' if self.how == "not yet" else ""))
            return {"success": True}
        if url.endswith("?fields=is_ai_generated"):
            if self.how == "reads back":
                return {"is_ai_generated": True}
            raise self.failed("Facebook answered 400.", 400, '{"error":{"code":100}}')
        return super().__call__(settings, request)


@pytest.mark.parametrize("how, tried, told", [
    ("reads back", ["1234567890_77"], "gave it back when asked"), ("not yet", ["1234567890_77"] * 2, "does not say that people see it"), ("names no post", ["1234567890_9"], "does not say that people see it"),
    ("refuses", ["1234567890_77", "1234567890_9"], "could not be put on it")])
def test_a_clip_made_by_ai_has_the_label_put_on_once_it_is_up(church, capsys, monkeypatch, how, tried, told):
    there = Labels(how)
    by_token(church, monkeypatch, there)
    made_by_ai(church)
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and told in said and there.label == tried, said
    assert church.records.read(CLIP)["posts"][0]["id_there"] == "9"  # up, and noted, whatever came of the label
    uploads = lambda: sum(b"upload_phase=start" in a[2] for a in there.asked)
    code, said = church.kit("do", CLIP, "facebook", "--again", capsys=capsys)
    assert uploads() == 1 and len(there.label) > len(tried) and len(church.records.read(CLIP)["posts"]) == 1, said


def test_a_post_that_is_up_has_the_label_put_on_when_its_record_says_ai_later(church, capsys, monkeypatch):
    there = Labels("reads back")
    by_token(church, monkeypatch, there)
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and not there.label, said
    made_by_ai(church)
    code, said = church.kit("do", CLIP, "facebook", "--again", capsys=capsys)
    assert code == 0 and there.label == ["1234567890_77"] and "only its label" in said and "not found" not in said and "posts: as before" in said, said
    assert sum(b"upload_phase=start" in a[2] for a in there.asked) == 1 and church.records.read(CLIP)["posts"][0]["id_there"] == "9"
    code, said = church.kit("next", capsys=capsys)
    assert "facebook" not in said, said


@pytest.mark.parametrize("phase, named", [("start", "the start of the upload"), ("transfer", "sending the file, from byte 0 of 7"), ("finish", "the last one, which puts the post out")])
def test_the_request_that_facebook_refused_is_named_and_the_next_try_begins_afresh(church, capsys, monkeypatch, phase, named):
    """148: a plain no to the last request is not a post that may still come."""
    there = Reels(refuse=phase)
    by_token(church, monkeypatch, there)
    church.write("config/facebook.toml", SET.replace("\n", '\nfallback = ["website"]\n', 1))
    church.providers.config.cache_clear()
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    job = church.read(f"work/{CLIP}/facebook/job.md")
    assert f"The request that failed: {named}. Facebook answered 403" in job and "Do not post it by another way" not in job and "fall back" in job, job
    assert not (church.home / f"work/{CLIP}/begun-facebook.json").exists() and "posts" not in church.records.read(CLIP)
    there.refuse, there.asked = "", []
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and sum(b"upload_phase=start" in a[2] for a in there.asked) == 1, said


def test_a_post_facebook_could_not_process_is_begun_afresh(church, capsys, monkeypatch):
    there = Reels(broken="Resolution too low.")
    by_token(church, monkeypatch, there)
    church.kit("do", CLIP, "facebook", capsys=capsys)
    there.broken = ""
    monkeypatch.setattr(church.providers.module(church.providers.get("facebook")), "asked_after",
                        lambda *_: {"status": {"video_status": "processing", "processing_phase": {"status": "error", "error": {"message": "Resolution too low."}}}})
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and sum(b"upload_phase=start" in a[2] for a in there.asked) == 2, said


def test_a_label_that_breaks_leaves_the_post_noted(church, capsys, monkeypatch):
    by_token(church, monkeypatch, Reels())
    made_by_ai(church)
    monkeypatch.setattr(church.providers.module(church.providers.get("facebook")), "_posts_of", lambda *_: 1 / 0)
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and "could not be put on it" in said and church.records.read(CLIP)["posts"][0]["id_there"] == "9", said


@pytest.mark.parametrize("status, said, out", [(403, "{}", True), (400, '{"error":{"code":100}}', True), (400, '{"error": {"code": 190, "error_subcode": 463}}', True),
                                              (None, "", False), (500, "", False), (408, "", False), (400, '{"error":{"code":1}}', False), (400, '{"error":{"code":2,"message":"x"}}', False),
                                              (400, '{"error":{"code": 368, "is_transient": true}}', False), (400, '{"error":{"code":100,"error_subcode":33}}', False)])
def test_what_counts_as_a_plain_no(church, status, said, out):
    code_of = church.providers.module(church.providers.get("facebook"))
    assert code_of.Failed("x", status, said).refused() is out


def test_a_clip_is_not_taken_for_its_sermon_nor_the_sermon_for_the_clip(church, capsys, monkeypatch):
    """Both stand among the Page's videos, and a clip may have its sermon's title."""
    there = Reels()
    by_token(church, monkeypatch, there)
    code_of = church.providers.module(church.providers.get("facebook"))
    church.kit("do", CLIP, "facebook", capsys=capsys)
    sermon = church.records.read(ID)
    others = church.copies.others_there(sermon, "facebook", ("clip",))
    assert others == ["9", "https://www.facebook.com/reel/9/"]
    there.reels = []
    page = {"data": [{"id": "9", "title": sermon["title"], "description": "Hear his voice.", "permalink_url": "/reel/9/", "created_time": "2026-03-09T10:00:00+0000"}]}
    monkeypatch.setattr(code_of, "send", lambda settings, request: page)
    look = {"page_id": "1234567890"}
    assert code_of.token_posting_find(look, title=sermon["title"], words="W", others=others) == {}
    assert code_of.token_posting_find(look, title=sermon["title"], words="W")["id"] == "9"
    church.kit("set", ID, "posts", '[{"at": "facebook", "url": "https://www.facebook.com/reel/9/"}]', capsys=capsys)
    assert church.copies.others_there({"id": f"{ID}-new", "type": "clip"}, "facebook", ("sermon",)) == ["https://www.facebook.com/reel/9/"]


def test_a_reel_that_is_there_already_is_taken_and_not_made_again(church, capsys, monkeypatch):
    there = Reels(reels=[{"id": "4", "description": "Hear  his voice.", "permalink_url": "/reel/4/", "created_time": "2026-03-09T10:00:00+0000"}])
    by_token(church, monkeypatch, there)
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and "not posted again" in said and not any(a[0] == "POST" for a in there.asked)
    assert church.records.read(CLIP)["posts"][0]["id_there"] == "4"
    # Another clip with the very same words is not that one.
    ready_to_post(church, way="token", name="another", start=25.0, end=30.0)
    code, said = church.kit("do", f"clip/{ID}-another", "facebook", capsys=capsys)
    assert code == 0 and church.records.read(f"clip/{ID}-another")["posts"][0]["id_there"] == "9", said


@pytest.mark.parametrize("size, seconds, why", [((1920, 1080), 35, "not an upright video"), ((1080, 1920), 95, "3 to 90 seconds"), ((360, 640), 35, "at least 540")])
def test_what_facebook_would_refuse_is_not_sent(church, capsys, monkeypatch, size, seconds, why):
    there = Reels()
    by_token(church, monkeypatch, there, size, seconds)
    church.kit("do", CLIP, "facebook", capsys=capsys)
    assert why in church.read(f"work/{CLIP}/facebook/job.md") and not any(a[0] == "POST" for a in there.asked)
    assert "posts" not in church.records.read(CLIP)


def test_a_clip_facebook_cannot_process_says_why(church, capsys, monkeypatch):
    by_token(church, monkeypatch, Reels(broken="Resolution too low."))
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert "Resolution too low." in said and "Look at the Page before trying again" in said


def test_go_posts_no_clip_until_a_trial_clip_was_seen(church, capsys, monkeypatch):
    """A sermon that was posted as a trial says nothing of a clip."""
    there = Reels()
    by_token(church, monkeypatch, there)
    settings = 'way = "token"\npage = "Grace Chapel"\npage_id = "1234567890"\n\n[setup]\ntoken_reads = true\ntrial_post = true\n'
    church.write("config/facebook.toml", settings)
    church.providers.config.cache_clear()
    code, said = church.kit("go", capsys=capsys)
    assert "trial clip is not confirmed yet" in said and "trial_clip = true" in said and not there.asked, said
    church.write("config/facebook.toml", settings + "trial_clip = true\n")
    church.providers.config.cache_clear()
    code, said = church.kit("go", capsys=capsys)
    assert church.records.read(CLIP)["posts"], said


# As a story -------------------------------------------------------------------------------


STORIES = """title = "Trial"
on = "clip"
expects = ["video", "wording", "stretch"]
[steps.reel]
tool = "post-clip"
with = { place = "facebook" }
[steps.story]
tool = "post-story"
"""


class Stories:
    """Facebook's side of a story, by Meta's page on them. `keys` are the ways it takes the file: "" with
    no token, or how the header begins."""

    def __init__(self, keys=("Bearer",), refuse="", last="", state="out"):
        self.keys, self.refuse, self.last, self.state, self.asked, self.files = keys, refuse, last, state, [], []

    def count(self, phase):
        return sum(f"upload_phase={phase}".encode() in a for a in self.asked)

    def ask(self, request):
        url, body, key = request.full_url, request.data or b"", (request.get_header("Authorization") or "")
        if request.host == "rupload.facebook.com":
            self.files.append((key, body, dict(request.header_items())))
            if key.partition(" ")[0] not in self.keys:
                raise self.failed("Facebook answered 400. User not authorized", 400, '{"debug_info":{"type":"NotAuthorizedError"}}')
            return {"success": True}
        assert request.host == "graph.facebook.com" and key.startswith("Bearer "), url
        self.asked.append(body)
        if url.endswith("/1234567890/video_stories"):
            if b"start" in body:
                if self.refuse == "start":
                    raise self.failed("Facebook answered 403. (#200) Permissions error", 403, '{"error":{"code":200}}')
                return {"video_id": "55", "upload_url": "https://rupload.facebook.com/video-upload/v27.0/55"}
            if self.last == "refused":
                raise self.failed("Facebook answered 403.", 403, '{"error":{"code":200}}')
            if self.last == "lost":
                raise self.failed("Facebook could not be reached (timed out).")
            return {"success": True, "post_id": 777}
        if "/55?fields=status" in url:
            return {"status": {"out": {"video_status": "ready", "publishing_phase": {"status": "complete", "publish_status": "published"}},
                               "at work": {"video_status": "processing", "publishing_phase": {"status": "in_progress"}},
                               "never": {"video_status": "ready", "publishing_phase": {"status": "not_started", "publish_status": "not_published"}},
                               "over": {"video_status": "expired"},
                               "broken": {"video_status": "error", "processing_phase": {"status": "error", "error": {"message": "Resolution too low."}}}}[self.state]}
        if "/stories?" in url:
            return {"data": [{"post_id": "1234567890_777", "media_id": "55", "url": "https://www.facebook.com/stories/1/", "status": "PUBLISHED"}]}
        raise AssertionError(url)


def a_story(church, monkeypatch, there, seconds=17.0, size=(1080, 1920), more="", token="a-secret", start=10.0, end=24.0):
    clip = ready_to_post(church, way="token", start=start, end=end)
    church.write("config/facebook.toml", f'way = "token"\npage_id = "1234567890"\n{more}[setup]\ntoken_reads = true\ntrial_story = true\n')
    church.flow("posting", STORIES)
    church.providers.config.cache_clear()
    monkeypatch.setenv("FACEBOOK_PAGE_TOKEN", token)
    code_of = church.providers.module(church.providers.get("facebook"))
    there.failed = code_of.Failed
    monkeypatch.setattr(code_of, "ask", there.ask)
    monkeypatch.setattr(code_of, "WAIT", 0)
    monkeypatch.setattr(code_of, "PATIENCE", -1)
    monkeypatch.setattr(church.media, "probe", lambda path: {"kind": "video", "width": size[0], "height": size[1], "duration": seconds})
    return clip, code_of


def of_the_story(church):
    return church.copies.posted(church.records.read(CLIP), "facebook-story")


def test_a_clip_goes_up_as_a_story_beside_its_reel_and_never_twice(church, capsys, monkeypatch):
    there = Stories()
    a_story(church, monkeypatch, there)
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert code == 0, said
    post = of_the_story(church)
    assert post["id_there"] == "777" and post["url"] == "https://www.facebook.com/stories/1/" and post["when"]
    [(key, body, headers)] = there.files
    assert key == "Bearer a-secret" and body == b"a video" and {k.lower(): v for k, v in headers.items()}["file_size"] == "7"
    assert b"is_ai_generated" not in b"".join(there.asked) and church.copies.posted(church.records.read(CLIP), "facebook") is None
    code, said = church.kit("do", CLIP, "story", "--again", capsys=capsys)
    assert code == 1 and "already posted to facebook-story" in said and there.count("start") == 1
    assert not (church.home / f"work/{CLIP}/begun-facebook-story.json").exists()


def test_a_story_made_by_ai_says_so_with_its_last_request(church, capsys, monkeypatch):
    there = Stories()
    a_story(church, monkeypatch, there)
    made_by_ai(church)
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert code == 0 and b"is_ai_generated=true" in there.asked[1] and "label" not in said, said


def test_a_storys_file_goes_with_the_stored_key_and_a_refusal_says_what_the_store_lacks(church, capsys, monkeypatch):
    there = Stories()
    a_story(church, monkeypatch, there, more='credential = "custom.facebook-page"\n', token="")
    monkeypatch.setattr(church.credentials, "_store", lambda: lambda request, name, allowed_hosts: request.add_header("Authorization", "Bearer the-stored-one"))
    there.keys = ()
    church.kit("do", CLIP, "story", capsys=capsys)
    job = church.read(f"work/{CLIP}/story/job.md")
    assert "The request that failed: the story's file, sent to rupload.facebook.com" in job and "has to be told of rupload.facebook.com" in job
    assert "the-stored-one" not in job and "Do not post it by another way" not in job and there.count("finish") == 0 and not of_the_story(church), job
    there.keys = ("Bearer",)
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert code == 0 and there.files[-1][0] == "Bearer the-stored-one" and len(there.files) == 2 and of_the_story(church), said


def test_the_start_of_a_story_that_is_refused_is_named(church, capsys, monkeypatch):
    a_story(church, monkeypatch, Stories(refuse="start"))
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert "the start of the story" in said and not of_the_story(church)


def test_a_story_whose_last_answer_was_lost_is_asked_after(church, capsys, monkeypatch):
    there = Stories(last="lost", state="at work")
    a_story(church, monkeypatch, there)
    for _ in range(2):
        church.kit("do", CLIP, "story", capsys=capsys)
        assert "Do not post it by another way" in church.read(f"work/{CLIP}/story/job.md")
    assert there.count("start") == there.count("finish") == 1 and not of_the_story(church)
    there.state = "over"  # a day has gone by, and nobody knows
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert "may have put this story out" in said and there.count("start") == 1
    there.state = "out"
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert code == 0 and there.count("start") == 1 and of_the_story(church)["id_there"] == "55", said


def test_a_last_request_of_a_story_that_never_arrived_is_made_again(church, capsys, monkeypatch):
    there = Stories(last="lost", state="never")
    a_story(church, monkeypatch, there)
    church.kit("do", CLIP, "story", capsys=capsys)
    there.last = ""
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert code == 0 and there.count("start") == 1 and there.count("finish") == 2 and of_the_story(church), said


def test_a_story_that_facebook_said_yes_to_is_noted_however_slow_it_is(church, capsys, monkeypatch):
    a_story(church, monkeypatch, Stories(state="at work"))
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert code == 0 and "has not said yet" in said and of_the_story(church)["id_there"] == "777"


def test_a_story_facebook_cannot_process_or_plainly_refused_is_not_out(church, capsys, monkeypatch):
    there = Stories(state="broken")
    a_story(church, monkeypatch, there)
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert "Resolution too low." in said and not of_the_story(church) and not (church.home / f"work/{CLIP}/begun-facebook-story.json").exists()
    there.state, there.last = "out", "refused"
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert "the last one, which puts the post out" in said and not (church.home / f"work/{CLIP}/begun-facebook-story.json").exists()


@pytest.mark.parametrize("said, long, ends", [(14, 17.2, 17.2), (57.5, 60.7, 59.9), (56, 60.4, 59.9), (59.5, 62.7, 59.6), (59.9, 63.1, 59.9), (60.2, 63.4, 0), (70, 73.2, 0)])
def test_a_story_ends_in_its_closing_card_and_never_in_what_is_said(church, said, long, ends):
    assert round(church.clips.story_ends({"stretch": {"start": 100.0, "end": 100.0 + said}}, long), 2) == ends


@needs_ffmpeg
def test_a_clip_of_a_minute_and_its_card_fits_a_story(church, tmp_path):
    film = tmp_path / "clip.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=navy:s=90x160:r=30:d=60.7", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "60.7", "-threads", "2", str(film)], check=True)
    short = church.clips.as_a_story({"stretch": {"start": 0, "end": 57.5}}, film, tmp_path / "story", log=lambda _: None)
    assert short != film and 59.5 < church.media.probe(short)["duration"] <= 60 and church.media.probe(film)["duration"] > 60


def test_who_is_asked_hears_that_the_story_ends_sooner(church, capsys, monkeypatch):
    a_story(church, monkeypatch, Stories(), seconds=61.0)
    clip = church.records.read(CLIP)
    clip["stretch"].update(start=0.0, end=57.8)
    church.records.save(clip)
    church.flow("posting", STORIES.replace("[steps.reel]", '[steps.look]\npause = "Is it right?"\nafter = "words"\n[steps.words]\ntool = "write-clip-posts"\n[steps.reel]').replace('tool = "post-story"', 'tool = "post-story"\nafter = "look"'))
    church.write("config/write-clip-posts.toml", 'places = ["facebook"]\n')
    code, said = church.kit("next", CLIP, capsys=capsys)
    assert "as a story it ends 1.1 seconds sooner, in its closing card" in said, said


def test_go_puts_up_no_story_until_a_trial_story_was_seen(church, capsys, monkeypatch):
    there = Stories()
    a_story(church, monkeypatch, there)
    church.write("config/facebook.toml", 'way = "token"\npage_id = "1234567890"\n[setup]\ntoken_reads = true\ntrial_post = true\n')
    church.providers.config.cache_clear()
    code, said = church.kit("go", capsys=capsys)
    assert "trial story is not confirmed yet" in said and "trial_story = true" in said and not there.asked, said


def test_by_the_website_a_story_has_its_own_lines(church, capsys, monkeypatch):
    a_story(church, monkeypatch, Stories())
    church.write("config/facebook.toml", 'way = "website"\npage = "Grace Chapel"\n')
    church.providers.config.cache_clear()
    church.kit("do", CLIP, "story", capsys=capsys)
    job = church.read(f"work/{CLIP}/story/job.md")
    assert "**Create story**" in job and "clip.mp4" in job and "Hear his voice." not in job and "Create reel" not in job, job
    answer(church, f"{CLIP}/story", {"posts": [{"at": "facebook-story", "when": "2026-12-28T09:00:00-06:00"}]})
    code, said = church.kit("do", CLIP, "story", capsys=capsys)
    assert code == 0 and of_the_story(church)["when"], said


def test_an_answer_that_breaks_off_at_the_end_sends_nobody_to_post_by_hand(church, capsys, monkeypatch):
    """155: only the kit's own errors were taken for a post that may yet come."""
    there = cut_off(church, monkeypatch, "answer lost")
    church.write("config/facebook.toml", SET.replace("\n", '\nfallback = ["website"]\n', 1))
    church.providers.config.cache_clear()
    code_of = church.providers.module(church.providers.get("facebook"))

    def broken(settings, request):
        if b"upload_phase=finish" in (request.data or b""):
            raise json.JSONDecodeError("Expecting value", "", 0)
        return Reels.__call__(there, settings, request)

    monkeypatch.setattr(code_of, "send", broken)
    church.kit("do", CLIP, "facebook", capsys=capsys)
    job = church.read(f"work/{CLIP}/facebook/job.md")
    assert "Do not post it by another way" in job and "could not be read" in job and "fall back" not in job, job


# To a phone ---------------------------------------------------------------------------------


def test_a_clip_is_sent_to_a_folder_with_its_words_and_under_its_own_name(church, capsys, tmp_path):
    folder = tmp_path / "phone"
    folder.mkdir()
    church.write("config/folder.toml", f'path = "{folder.as_posix()}"\n')
    ready_to_post(church)
    ready_to_post(church, name="another", start=25.0, end=30.0)
    for clip in (CLIP, f"clip/{ID}-another"):
        code, said = church.kit("send", "video", clip, "--to", "folder", capsys=capsys)
        assert code == 0, said
    names = sorted(p.name for p in folder.iterdir() if not p.name.startswith("."))
    assert names == [f"{ID}-another.mp4", f"{ID}-another.txt", f"{ID}-his-voice.mp4", f"{ID}-his-voice.txt"]
    assert "== facebook ==\n\nHis voice\n\nHear his voice." in (folder / f"{ID}-his-voice.txt").read_text(encoding="utf-8")


# After the review of 0.9.0 --------------------------------------------------------------------

SET = 'way = "token"\npage = "Grace Chapel"\npage_id = "1234567890"\n\n[setup]\ntoken_reads = true\ntrial_post = true\ntrial_clip = true\n'


class CutOff(Reels):
    """Takes the Reel, and lists it only once it is published, as Meta says of its list."""

    def __init__(self, how):
        super().__init__()
        self.how, self.starts, self.finished = how, 0, []

    def __call__(self, settings, request):
        url, body = request.full_url, request.data or b""
        self.starts += b"upload_phase=start" in body
        if b"upload_phase=finish" in body:
            self.finished.append(body)
            if self.how == "answer lost":
                raise self.failed("Facebook could not be reached (timed out).")
            if self.how == "never arrived" and len(self.finished) == 1:
                raise self.failed("Facebook could not be reached (timed out).")
        if "?fields=status" in url:
            if self.how == "never arrived" and len(self.finished) == 1:
                return {"status": {"video_status": "upload_complete", "publishing_phase": {"status": "not_started"}}}
            if self.how != "out at last" and self.how != "never arrived":
                return {"status": {"video_status": "expired" if self.how == "given up" else "processing"}}
            return {"status": {"video_status": "ready", "publishing_phase": {"status": "complete", "publish_status": "published"}}, "permalink_url": "/reel/9/"}
        return super().__call__(settings, request)


def cut_off(church, monkeypatch, how):
    there = CutOff(how)
    _, code_of = by_token(church, monkeypatch, there)
    there.failed = code_of.Failed
    monkeypatch.setattr(code_of, "PATIENCE", -1)
    church.write("config/facebook.toml", SET)
    church.providers.config.cache_clear()
    return there


@pytest.mark.parametrize("how", ["answer lost", "still at work"])
def test_a_clip_that_was_cut_off_at_the_end_is_asked_after_and_never_put_up_again(church, capsys, monkeypatch, how):
    there = cut_off(church, monkeypatch, how)
    for _ in range(3):
        church.kit("go", capsys=capsys)
        (church.home / f"work/{CLIP}/facebook/answer.json").unlink(missing_ok=True)
    assert there.starts == 1 and len(there.finished) == 1  # one, however often it is tried
    there.how = "out at last"
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and there.starts == 1 and church.records.read(CLIP)["posts"][0]["id_there"] == "9", said
    assert not (church.home / f"work/{CLIP}/begun-facebook.json").exists()


def test_a_last_request_that_never_arrived_is_made_again_for_the_same_reel(church, capsys, monkeypatch):
    there = cut_off(church, monkeypatch, "never arrived")
    church.kit("go", capsys=capsys)
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and there.starts == 1 and len(there.finished) == 2 and all(b"upload_session_id=s1" in f for f in there.finished), said


@pytest.mark.parametrize("hours, given_up", [(0, False), (2, True)])
def test_a_last_request_made_again_and_refused_is_waited_for_an_hour(church, capsys, monkeypatch, hours, given_up):
    """The first may have arrived after all, and be why the second is refused."""
    there = cut_off(church, monkeypatch, "never arrived")
    church.kit("go", capsys=capsys)
    kept = church.home / f"work/{CLIP}/begun-facebook.json"
    held = json.loads(kept.read_text(encoding="utf-8"))
    kept.write_text(json.dumps({**held, "at": (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()}), encoding="utf-8")
    there.finished.clear()

    def refused(settings, request):
        if b"upload_phase=finish" in (request.data or b""):
            raise there.failed("Facebook answered 403.", 403, "{}")
        if "?fields=status" in request.full_url:
            return {"status": {"video_status": "upload_complete", "publishing_phase": {"status": "not_started"}}}
        return Reels.__call__(there, settings, request)

    monkeypatch.setattr(church.providers.module(church.providers.get("facebook")), "send", refused)
    church.kit("do", CLIP, "facebook", capsys=capsys)
    assert kept.exists() is not given_up
    assert ("Do not post it by another way" in church.read(f"work/{CLIP}/facebook/job.md")) is not given_up


@pytest.mark.parametrize("phase", ["processing_phase", "publishing_phase"])
def test_a_post_that_is_ready_is_out_whatever_is_said_of_its_phases(church, capsys, monkeypatch, phase):
    """149: it was given up for an error in a phase, and put up a second time."""
    there = cut_off(church, monkeypatch, "answer lost")
    church.kit("do", CLIP, "facebook", capsys=capsys)
    monkeypatch.setattr(church.providers.module(church.providers.get("facebook")), "send", lambda settings, request: (
        {"status": {"video_status": "ready", phase: {"status": "error", "error": {"message": "Low sound."}}}, "permalink_url": "/reel/9/"}
        if "?fields=status" in request.full_url else there(settings, request)))
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and there.starts == 1 and church.records.read(CLIP)["posts"][0]["id_there"] == "9", said


def test_the_hour_begins_anew_with_a_last_request_made_again(church, capsys, monkeypatch):
    """150: the first never arrives; a day later the second does, and its answer is lost; so the third is refused."""
    there = cut_off(church, monkeypatch, "never arrived")
    kept, tries = church.home / f"work/{CLIP}/begun-facebook.json", []

    def send(settings, request):
        if b"upload_phase=finish" in (request.data or b""):
            tries.append(1)
            raise there.failed("Facebook answered 403.", 403, "{}") if len(tries) > 2 else there.failed("Facebook could not be reached (timed out).")
        if "?fields=status" in request.full_url:
            return {"status": {"video_status": "upload_complete"}}
        return there(settings, request)

    def earlier(**time):
        held = json.loads(kept.read_text(encoding="utf-8"))
        kept.write_text(json.dumps({**held, "at": (datetime.fromisoformat(held["at"]) - timedelta(**time)).isoformat()}), encoding="utf-8")

    monkeypatch.setattr(church.providers.module(church.providers.get("facebook")), "send", send)
    church.kit("do", CLIP, "facebook", capsys=capsys)
    earlier(days=1)
    for _ in range(3):
        church.kit("do", CLIP, "facebook", capsys=capsys)
    assert len(tries) == 4 and there.starts == 1 and json.loads(kept.read_text(encoding="utf-8"))["id"] == "9"
    earlier(minutes=50)
    church.kit("do", CLIP, "facebook", capsys=capsys)
    earlier(minutes=20)  # a refusal does not put it off: that one was not the one that arrived
    church.kit("do", CLIP, "facebook", capsys=capsys)
    assert not kept.exists() and there.starts == 1


def test_a_post_that_is_out_is_known_until_it_is_in_the_record(church, capsys, monkeypatch):
    """153: stopped while the label is put on, with a list that does not show the post yet."""
    there = Reels()
    _, code_of = by_token(church, monkeypatch, there)
    made_by_ai(church)

    def stopped(*_):
        raise KeyboardInterrupt

    with monkeypatch.context() as now:
        now.setattr(code_of, "_posts_of", stopped)
        with pytest.raises(KeyboardInterrupt):
            church.kit("do", CLIP, "facebook", capsys=capsys)
    kept = church.home / f"work/{CLIP}/begun-facebook.json"
    assert kept.exists() and "posts" not in church.records.read(CLIP)
    monkeypatch.setattr(code_of, "_posts_of", lambda *_: [])
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and sum(b"upload_phase=start" in a[2] for a in there.asked) == 1 and not kept.exists(), said
    assert church.records.read(CLIP)["posts"][0]["id_there"] == "9"


def test_a_reel_that_facebook_gave_up_is_begun_afresh(church, capsys, monkeypatch):
    there = cut_off(church, monkeypatch, "still at work")
    church.kit("go", capsys=capsys)
    there.how = "given up"
    church.kit("go", capsys=capsys)
    assert there.starts == 2


def test_a_piece_that_is_posted_is_known_again_after_its_sermon_was_cut(church, capsys):
    church.write("config/find-clips.toml", "shortest = 5\n")
    church.flow("clips", FLOW)
    a_sermon(church)
    old = a_clip(church, posts=[{"at": "facebook", "url": "https://www.facebook.com/reel/9/", "id_there": "9"}])
    rewrite(church, [[round(a - 9.5, 2), round(b - 9.5, 2), t] for a, b, t in ROWS[1:]])
    code, said = church.kit("start", "clips", "--sermon", ID, "--start", "0:00.5", "--end", "0:14.5", capsys=capsys)
    assert code == 1 and "is a clip already" in said and len(church.records.every(on="clip")) == 1
    new = church.records.new("clip", f"{ID}-new", sermon=ID, title="New", stretch=church.clips.filled({"start": 0.5, "end": 14.5}, church.records.read(ID)))
    assert church.clips.twin(new, "facebook")["id"] == old["id"]


def test_a_short_piece_inside_a_longer_one_is_a_clip_when_somebody_asks_for_it(church, capsys):
    church.flow("clips", FLOW)
    a_sermon(church)
    a_clip(church)
    code, said = church.kit("start", "clips", "--sermon", ID, "--start", "0:18.5", "--end", "0:24", capsys=capsys)
    assert code == 0 and "1 new" in said, said


def test_a_word_put_right_at_the_very_end_asks_for_the_yes_again(church):
    a_sermon(church)
    clip = a_clip(church)
    before = church.flows.digest(clip, "stretch")
    for n, words in ((3, "He leaves the rest and goes after her."), (1, "Imagined a man with a hundred sheep.")):
        rows = [list(r) for r in ROWS]
        rows[n][2] = words
        rewrite(church, rows)
        assert church.flows.digest(clip, "stretch") != before and "other words there now" in church.clips.told(clip)
    for n, words in ((3, "He leaves the rest and goes after."), (1, "A man with a hundred sheep.")):  # a word taken away: it could be a "not"
        rows = [list(r) for r in ROWS]
        rows[n][2] = words
        rewrite(church, rows)
        assert church.flows.digest(clip, "stretch") != before and "other words there now" in church.clips.told(clip)
    rows = [list(r) for r in ROWS]
    rows[3][0] = rows[2][1] = 18.2  # the same words, and an end that is timed a little otherwise
    rewrite(church, rows)
    assert church.flows.digest(clip, "stretch") == before


def test_a_clip_made_again_since_it_was_cut_off_goes_out_as_it_is_now(church, capsys, monkeypatch):
    there = cut_off(church, monkeypatch, "never arrived")
    church.kit("go", capsys=capsys)
    film = next(p for p in (church.home / "work").rglob("*.mp4"))
    film.write_bytes(film.read_bytes() + b"MADE AGAIN")
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and there.starts == 2 and "never put out" in said and "nothing is sent twice" not in said, said


def test_a_clip_that_facebook_has_already_is_said_to_be_the_older_one(church, capsys, monkeypatch):
    there = cut_off(church, monkeypatch, "answer lost")
    church.kit("go", capsys=capsys)
    film = next(p for p in (church.home / "work").rglob("*.mp4"))
    film.write_bytes(film.read_bytes() + b"MADE AGAIN")
    there.how = "out at last"
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and there.starts == 1 and "as it was before it was made again" in said, said


def test_nobody_is_sent_to_post_by_hand_what_may_yet_come(church, capsys, monkeypatch):
    there = cut_off(church, monkeypatch, "answer lost")
    church.write("config/facebook.toml", SET.replace("\n", '\nfallback = ["website"]\n', 1))
    church.providers.config.cache_clear()
    for _ in range(2):
        church.kit("go", capsys=capsys)
        job = church.read(f"work/{CLIP}/facebook/job.md")
        assert "Do not post it by another way" in job and "fall back" not in job and 'the way "website"' not in job, job
    there.failed, there.how = None, "x"


def test_nothing_more_is_done_with_a_clip_whose_sermon_was_taken_down(church, capsys):
    with_heard(church)
    church.write("config/folder.toml", f'path = "{(church.home / "phone").as_posix()}"\n')
    (church.home / "phone").mkdir()
    ready_to_post(church, name="another", start=25.0, end=30.0)
    church.kit("set", ID, "public", "false", capsys=capsys)
    answer(church, f"{CLIP}/words-in-lines", "What a a friend\nwill / hear.")
    code, said = church.kit("use", "words-in-lines", CLIP, capsys=capsys)
    assert code == 1 and "nothing more is done with this clip" in said and "timed_words" not in church.records.read(CLIP)
    code, said = church.kit("next", capsys=capsys)
    assert "ready" not in said and "not to be shown" in said
    code, said = church.kit("send", "video", f"clip/{ID}-another", "--to", "folder", capsys=capsys)
    assert code == 1 and "Nothing was sent" in said and not list((church.home / "phone").iterdir())
    church.kit("set", ID, "public", "true", capsys=capsys)
    rewrite(church, [[0.0, 60.0, "Nothing of it is left."]])
    code, said = church.kit("send", "video", f"clip/{ID}-another", "--to", "folder", capsys=capsys)
    assert code == 1 and "other words there now" in said


def test_who_is_asked_about_a_clip_hears_that_its_sermon_waits_for_its_own_yes(church):
    sermon = a_sermon(church)
    church.flow("week", 'title = "W"\nexpects = ["title", "date", "transcript"]\n[steps.make]\ntool = "make-subtitles"\n[steps.yes]\npause = "ok?"\nafter = ["make"]\n')
    sermon.work["flows"] = {"week": {}}
    sermon.pop("public", None)  # one that has not been on the website yet
    church.records.save(sermon)
    clip = a_clip(church)
    assert any("has not had its own yes yet (it waits at 'yes')" in line for line in church.clips.to_tell(clip))


def test_a_post_that_was_noted_by_hand_is_not_taken_for_another_clips(church, capsys, monkeypatch):
    there = Reels(reels=[{"id": "123456", "description": "Hear his voice.", "permalink_url": "/reel/123456/", "created_time": "2026-03-09T10:00:00+0000"}])
    by_token(church, monkeypatch, there)
    church.kit("set", CLIP, "posts", '[{"at": "facebook", "url": "https://www.facebook.com/reel/123456/"}]', capsys=capsys)
    ready_to_post(church, way="token", name="another", start=25.0, end=30.0)
    code, said = church.kit("do", f"clip/{ID}-another", "facebook", capsys=capsys)
    assert code == 0 and church.records.read(f"clip/{ID}-another")["posts"][0]["id_there"] == "9", said


def test_a_churchs_own_tool_may_have_a_function_called_take(church, capsys):
    church.own_tool("begin", 'task = "plan-a-sermon"\nkind = "program"\ntitle = "x"\nabout = "x"\nbest = "x"\ncost = "x"\n',
                    code='def take(url, folder):\n    return url\ndef given(a, b, c):\n    return a\ndef start(job):\n    return [{"pieces": {"title": "A", "date": "2026-03-08"}}]\n')
    church.flow("own", 'title = "O"\n[steps.b]\ntool = "custom-begin"\n')
    code, said = church.kit("start", "own", capsys=capsys)
    assert code == 0 and "1 new" in said, said


def test_each_pause_is_shown_once_and_before_the_word_that_comes_after_it(church, capsys):
    a_sermon(church)
    a_clip(church)
    words = [[0.0, 0.5, "coins."], [1.2, 1.5, "Suppose"], [1.5, 1.7, "he"], [1.7, 2.0, "says"]]
    path = church.write(f"work/{CLIP}/heard.json", json.dumps({"words": words, "quiet": [[0.5, 1.2]], "differ": [], "transcript": "coins. Suppose he says"}))
    clip = church.records.read(CLIP)
    church.records.put(clip, "heard", {"file": str(path)}, by="tool", tool="time-words")
    church.records.save(clip)
    church.kit("use", "words-in-lines", CLIP, capsys=capsys)
    assert "coins. [0.7 s] Suppose he says" in church.read(f"work/{CLIP}/words-in-lines/job.md")


# From video -----------------------------------------------------------------------------------


def looks(count, person, others=()):
    """Looks at a picture of 1920 by 1080: `person(i)` is where the preacher's face is across it, or None."""
    out = []
    for i in range(count):
        people, faces = [[*box, 0.9] for box in others], []
        if (x := person(i)) is not None:
            people.append([x - 100, 300, x + 100, 900, 0.8])
            faces.append([x - 40, 320, x + 40, 420, 0.9])
        out.append({"people": people, "faces": faces})
    return {"size": [1920, 1080], "shots": [[0.0, count / 5]], "looks": out}


def test_the_frame_stands_still_for_a_preacher_who_stands(church):
    f = church.following
    seen = f.camera(looks(50, lambda i: 960 + (i % 3) * 10, others=[[0, 500, 500, 1080]]), [{"start": 0.0, "end": 10.0, "x": 0.5, "y": 0.34}], True)
    shot = seen["shots"][0]
    assert not seen["moves"] and len(shot["path"]) == 1 and abs(shot["path"][0][1] + shot["width"] / 2 - 970) < 5
    assert (shot["width"], shot["height"]) == (606, 1080) and seen["found"] == 1.0 and 140 < seen["face"] < 145
    assert seen["outside"] == seen["lost"] == [] and f.told(seen) == [] and len(seen["faces"]) == 50


def test_the_frame_goes_after_one_who_walks_and_not_after_somebody_else(church):
    f = church.following
    held = looks(100, lambda i: 400 + i * 8 if i % 7 else None, others=[[0, 500, 500, 1080]])  # not found in every look
    seen = f.camera(held, [{"start": 0.0, "end": 20.0, "x": 800 / 1920, "y": 0.34}], True)
    path = seen["shots"][0]["path"]
    lefts = [p[1] for p in path]
    assert seen["moves"] and lefts[0] < lefts[-1] and seen["found"] > 0.8 and seen["outside"] == []
    for t, left, _ in path:
        assert left <= 400 + t * 5 * 8 <= left + seen["width"]
    steps = [(b[1] - a[1]) / max(b[0] - a[0], 1e-6) for a, b in zip(path, path[1:])]
    assert max(steps) <= f.QUICK * 1.5 + 8  # gently
    assert not f.camera(held, [{"start": 0.0, "end": 20.0, "x": 800 / 1920, "y": 0.34}], False)["moves"]


def test_a_shot_nobody_preaches_in_and_a_machine_without_the_finders(church):
    f = church.following
    held = {"size": [1920, 1080], "shots": [[0.0, 4.0]], "looks": None}
    assert f.camera(held, [{"start": 0.0, "end": 4.0}], True)["shots"][0]["path"][0][1] == (1920 - 606) / 2
    seen = f.camera(held, [{"start": 0.0, "end": 4.0, "x": 0.9, "y": 0.3}], True)
    assert seen["shots"][0]["path"][0][1] == 1920 - 606 and seen["face"] == 0  # stays inside the picture


def test_a_recording_that_is_upright_already_is_taken_whole(church):
    assert church.following.frame([1080, 1920]) == (1080, 1920) and church.following.frame([1920, 1080], 2.0)[0] == 302


TURNS = [731, 715, 722, 735, 762, 809, 857, 924, 997, 1089, 1160, 1230, 1290, 1330, 1335, 1290, 1200, 1118, 1040, 960, 909, 880, 870]  # one who swings round, five looks to a second


def test_one_who_turns_quickly_is_not_let_go_of(church):
    f = church.following
    held = looks(63, lambda i: 780 if i < 20 else 870 if i >= 43 else TURNS[i - 20], others=[[1500, 300, 1700, 900]])
    shot = [{"start": 0.0, "end": 12.6, "x": TURNS[11] / 1920, "y": 0.34}]
    seen = f.camera(held, shot, True)
    assert seen["found"] == 1.0 and seen["lost"] == [] and seen["moves"], "their face was found in every look"
    assert seen["outside"] == [] and f.told(seen) == []


def test_a_face_that_leaves_the_frame_is_told_of_whatever_the_reason(church):
    f = church.following
    held = looks(63, lambda i: 780 if i < 20 else 870 if i >= 43 else TURNS[i - 20])
    shot = [{"start": 0.0, "end": 12.6, "x": TURNS[11] / 1920, "y": 0.34}]
    still = f.camera(held, shot, False)  # a church that has it never move
    assert not still["moves"] and len(still["outside"]) == 1 and 5.5 < still["outside"][0][0] < 6.5
    assert "leaves the frame" in f.told(still)[0] and "0:06" in f.told(still)[0]
    low = looks(20, lambda i: 960)  # down out of a frame that comes close
    for look in low["looks"][10:]:
        look["people"], look["faces"] = [[860, 700, 1060, 1080, 0.8]], [[920, 760, 1000, 860, 0.9]]
    assert f.camera(low, [{"start": 0.0, "end": 4.0, "x": 0.5, "y": 0.34, "closer": 2}], True)["outside"] or f.camera(low, [{"start": 0.0, "end": 4.0, "x": 0.5, "y": 0.34, "closer": 2}], True)["lost"]
    gone = f.camera(looks(50, lambda i: 960 if i < 20 or i > 30 else None), [{"start": 0.0, "end": 10.0, "x": 0.5, "y": 0.34}], True)
    assert gone["lost"] == [[4.0, 6.0]] and "did not find the preacher" in f.told(gone)[0] and "0:04 to 0:06" in f.told(gone)[0]


def test_one_shot_may_come_closer_than_another(church):
    held = looks(50, lambda i: 960)
    held["shots"] = [[0.0, 5.0], [5.0, 10.0]]
    seen = church.following.camera(held, [{"start": 0.0, "end": 5.0, "x": 0.5, "y": 0.34}, {"start": 5.0, "end": 10.0, "x": 0.5, "y": 0.34, "closer": 2}], True)
    assert [s["width"] for s in seen["shots"]] == [606, 302] and seen["width"] == 302 and 140 < seen["face"] < 145
    first, second = seen["faces"][0], seen["faces"][-1]
    assert second[3] - second[1] == pytest.approx(2 * (first[3] - first[1]), rel=0.02)


def two_cameras(path, at=37, rate="24000/1001", many=72):
    """A made-up video: red at the left until picture `at`, and then blue at the right."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=gray:s=640x360:r={rate}:d=4", "-vf",
                    f"drawbox=0:0:300:360:red:fill:enable='lt(n,{at})',drawbox=340:0:300:360:blue:fill:enable='gte(n,{at})'", "-frames:v", str(many), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], check=True)


@needs_ffmpeg
def test_a_change_of_camera_is_cut_at_the_very_picture(church, tmp_path, monkeypatch):
    f, source, sound = church.following, tmp_path / "two.mp4", tmp_path / "a.wav"
    two_cameras(source)
    tone(sound, 2.5, [(0, 2.5)], 48000)
    monkeypatch.setattr(f, "_finders", lambda log: None)
    held = f.look(source, 0.0, 2.5, tmp_path / "looked")
    assert held["rate"] == 24 and len(held["shots"]) == 2 and math.ceil(held["shots"][1][0] * 24) == 37, held["shots"]
    seen = f.camera(held, [{"start": a, "end": b, "x": x, "y": 0.3, **more} for (a, b), x, more in zip(held["shots"], (0.2, 0.8), ({}, {"closer": 1.5}))], True)
    f.upright(source, 0.0, 2.5, held, seen, sound, tmp_path / "out.mp4", tmp_path, held["rate"])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(tmp_path / "out.mp4"), "-vf", "scale=1:1:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    reds = [raw[n * 3] > 150 for n in range(len(raw) // 3)]
    assert len(reds) == 60 and all(reds[:37]) and not any(reds[37:]), "no picture of one camera is cut where the other's preacher stands"


@needs_ffmpeg
def test_a_video_of_24_pictures_a_second_stays_one_and_is_the_same_looked_up_and_read_through(church, tmp_path):
    from kit.stage.film import Reader

    f, source, sound = church.following, tmp_path / "wide.mp4", tmp_path / "a.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=24000/1001:d=3", "-pix_fmt", "yuv420p", str(source)], check=True)
    tone(sound, 2.0, [(0, 2)], 48000)
    assert f.rate_of(source) == 24
    for start in (0.5, 0.513, 0.53):  # wherever it begins between two pictures
        f.upright(source, start, 2.0, {"size": [640, 360]}, {"shots": [{"start": 0.0, "end": 2.0, "width": 202, "height": 358, "path": [[0.0, 200.0, 0.0]]}]}, sound, tmp_path / "out.mp4", tmp_path, 24)
        assert church.media._pictures_of(tmp_path / "out.mp4") == (24.0, 0.0)
        through, pictures = Reader(str(tmp_path / "out.mp4"), 108, 192, 24, 2.0), {}
        for n in range(48):
            pictures[n] = through.frame(n / 24).tobytes()
        assert all(Reader(str(tmp_path / "out.mp4"), 108, 192, 24, 2.0).frame(n / 24).tobytes() == pictures[n] for n in (1, 20, 40)), start
        assert len(set(pictures.values())) == 48, "none is shown twice"


@needs_ffmpeg
def test_a_video_whose_first_picture_is_late_is_looked_up_rightly(church, tmp_path):
    """As the kit's own upright clips were before: the sound at 0, and the first picture a thirtieth later."""
    from kit.stage.film import Reader

    late = tmp_path / "late.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=d=2", "-itsoffset", "0.033334", "-f", "lavfi", "-i", "testsrc2=s=108x192:r=30:d=1.9", "-map", "1:v", "-map", "0:a", "-pix_fmt", "yuv420p", str(late)], check=True)
    assert church.media._pictures_of(late)[1] > 0.02
    through = Reader(str(late), 108, 192, 30, 1.9)
    pictures = [through.frame(n / 30).tobytes() for n in range(50)]
    assert all(Reader(str(late), 108, 192, 30, 1.9).frame(n / 30).tobytes() == pictures[n] for n in (1, 25, 49))


@pytest.mark.parametrize("own, given", [(24000 / 1001, 24), (25, 25), (30000 / 1001, 30), (50, 25), (60000 / 1001, 30), (0, 30), (15, 30)])
def test_how_many_pictures_a_second_a_clip_has(church, monkeypatch, own, given):
    monkeypatch.setattr(church.media, "pictures_a_second", lambda path: own)
    assert church.following.rate_of("a.mp4") == given


def test_a_machine_without_a_thread_to_spare_is_said_in_plain_words(church):
    media = church.media
    wrong = media.failed("[vf#0:0 @ 0x55] pthread_create() failed: Resource temporarily unavailable\nError sending frames")
    assert isinstance(wrong, media.Crowded) and "too busy just now" in str(wrong) and "Nothing is wrong with the recording" in str(wrong) and "0x55" not in str(wrong)
    assert not isinstance(media.failed("Invalid data found"), media.Crowded) and "Invalid data found" in str(media.failed("Invalid data found"))


def test_cuts_are_found_and_a_moving_preacher_is_none(church):
    a, b = [40] * 2304, [150] * 2304
    f = church.following
    assert f.shots([a] * 20 + [b] * 30, None, 10.0) == [[0.0, 4.0], [4.0, 10.0]]
    assert f.shots([[40 + (i % 5)] * 2304 for i in range(50)], None, 10.0) == [[0.0, 10.0]]


def test_the_same_person_found_twice_is_one(church):
    pytest.importorskip("numpy")
    assert len(church.following._once([[0, 0, 100, 200], [5, 5, 102, 205], [400, 0, 500, 200]], [0.9, 0.8, 0.7])) == 2


def test_a_finder_that_is_not_the_file_it_should_be_is_thrown_away(church, monkeypatch):
    f = church.following
    monkeypatch.setattr(church.media, "download", lambda url, to: to.write_bytes(b"something else"))
    with pytest.raises(church.media.MediaError, match="is not the file the kit knows"):
        f.get_models(lambda *_: None)
    assert not list(f.models_folder().iterdir())


VIDEO_FLOW = FLOW + '''[steps.preacher]
tool = "who-is-preaching"
after = ["time"]
[steps.cut]
tool = "clip-from-video"
'''


def test_whoever_finds_clips_for_video_is_shown_where_the_cameras_change(church, capsys, monkeypatch):
    church.write("config/find-clips.toml", "shortest = 5\n")
    a_sermon(church)
    seen = {"views": [{"file": "view-1.jpg", "people": 1, "face": 250, "looked": True, "at": [[10.0, 60.0]]}, {"file": "view-2.jpg", "people": 14, "face": 57, "looked": True, "at": [[0.0, 10.0]]}], "more": 0}
    __import__("kit.filmed")
    monkeypatch.setattr(church.filmed, "cameras", lambda sermon, log=print: seen)
    church.flow("sound", FLOW)
    church.kit("start", "sound", "--sermon", ID, capsys=capsys)
    assert "### The picture" not in church.read("work/_kit/find/job.md"), "a flow that makes its clips from sound has no use for it"
    church.flow("filmed", VIDEO_FLOW)
    church.kit("start", "filmed", "--sermon", ID, capsys=capsys)
    job = church.read("work/_kit/find/job.md")
    assert "250 pixels wide in a clip: good; seconds 10 to 60" in job and "57 pixels wide in a clip: too small" in job and "after the words" in job
    monkeypatch.setattr(church.filmed, "cameras", lambda sermon, log=print: 1 / 0)
    code, said = church.kit("start", "filmed", "--sermon", ID, capsys=capsys)
    assert "could not be looked at" in church.read("work/_kit/find/job.md") and "agent's" in said, "it stops nobody from choosing"


@needs_ffmpeg
def test_the_cameras_of_a_sermon_are_found(church, tmp_path, monkeypatch):
    __import__("kit.filmed")
    f = church.filmed
    video = tmp_path / "service.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=gray:s=320x180:r=10:d=60", "-vf", "drawbox=0:0:160:180:red:fill:enable='between(t,20,40)'", "-g", "10", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(video)], check=True)
    monkeypatch.setattr(church.following, "_finders", lambda log: None)
    monkeypatch.setattr(church.clips, "video_here", lambda sermon: (video, 0.0))
    sermon = a_sermon(church)
    seen = f.cameras(sermon, lambda line: None)
    assert len(seen["views"]) == 2 and len(seen["views"][0]["at"]) == 2 and seen["more"] == 0
    (a, b), = seen["views"][1]["at"]
    assert abs(a - 20) <= 5 and abs(b - 40) <= 5 and (tmp_path / seen["views"][0]["file"]).is_file()
    assert "seconds 0 to" in f.told(sermon)
    monkeypatch.setattr(church.clips, "video_here", lambda sermon: None)
    assert "not on this machine" in f.told(sermon)


def filmed(church, monkeypatch):
    a_sermon(church)
    a_clip(church)
    tool = church.tools.module(church.tools.get("who-is-preaching"))
    folder = church.home / "work" / CLIP / "looked"
    folder.mkdir(parents=True)
    seen = [{"shot": 1, "start": 0.0, "end": 6.0, "file": "shot-1.jpg", "people": [{"who": 1, "x": 0.2, "y": 0.6, "high": 0.5, "face": False}, {"who": 2, "x": 0.5, "y": 0.3, "high": 0.4, "face": True}]},
            {"shot": 2, "start": 6.0, "end": 14.0, "file": "shot-2.jpg", "people": []}]
    monkeypatch.setattr(tool, "looked", lambda job: ({}, folder, folder / "a.mp4", 0.0))
    monkeypatch.setattr(church.following, "pictures", lambda held, where: seen)
    monkeypatch.setattr(church.tools, "lacking", lambda *a, **k: [])


def test_the_agent_says_who_is_preaching_in_each_shot(church, capsys, monkeypatch):
    filmed(church, monkeypatch)
    church.kit("use", "who-is-preaching", CLIP, capsys=capsys)
    job = church.read(f"work/{CLIP}/who-is-preaching/job.md")
    assert "number 2: at x 0.50, y 0.30" in job and "Nobody was found in it" in job and "If you cannot see pictures" in job
    answer(church, f"{CLIP}/who-is-preaching", {"shots": [{"shot": 1, "who": 5}]})
    code, said = church.kit("use", "who-is-preaching", CLIP, capsys=capsys)
    assert code == 1 and "no number 5" in said and "shot 2: there is no entry" in said
    answer(church, f"{CLIP}/who-is-preaching", {"shots": [{"shot": 1, "nobody": True}, {"shot": 2, "nobody": True}]})
    code, said = church.kit("use", "who-is-preaching", CLIP, capsys=capsys)
    assert code == 1 and "Make it from the sound" in said
    answer(church, f"{CLIP}/who-is-preaching", {"shots": [{"shot": 1, "who": 2, "closer": 9}, {"shot": 2, "x": 0.4, "y": 0.2}]})
    assert "from 1 to 4" in church.kit("use", "who-is-preaching", CLIP, capsys=capsys)[1]
    answer(church, f"{CLIP}/who-is-preaching", {"shots": [{"shot": 1, "who": 2}, {"shot": 2, "x": 0.4, "y": 0.2, "closer": 1.5}], "remarks": "A child is beside him."})
    code, said = church.kit("use", "who-is-preaching", CLIP, capsys=capsys)
    assert code == 0 and "A child is beside him." in said, said
    assert church.records.read(CLIP)["preacher"] == [{"start": 0.0, "end": 6.0, "x": 0.5, "y": 0.3}, {"start": 6.0, "end": 14.0, "x": 0.4, "y": 0.2, "closer": 1.5}]


@needs_ffmpeg
@pytest.mark.parametrize("path", [[[0.0, 100.0, 0.0]], [[0.0, 0.0, 0.0], [0.5, 200.0, 0.0]]])
def test_a_video_is_cut_upright_with_the_clips_sound(church, tmp_path, path):
    source, sound = tmp_path / "it's wide.mp4", tmp_path / "a.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=25:duration=2", "-pix_fmt", "yuv420p", str(source)], check=True)
    tone(sound, 1.0, [(0, 1)], 48000)
    folder = tmp_path / "it's here"
    folder.mkdir()
    f = church.following
    f.upright(source, 0.5, 1.0, {"size": [640, 360]}, {"shots": [{"start": 0.0, "end": 1.0, "width": 202, "height": 358, "path": path}]}, sound, folder / "out.mp4", folder)
    about = church.media.probe(folder / "out.mp4")
    assert (about["width"], about["height"]) == (1080, 1920) and abs(about["duration"] - 1.0) < 0.05


@pytest.mark.parametrize("names", [{"id_there": "9", "when": "2026-12-28T09:00:00+00:00"}, {"id": "9", "at": "2026-12-28T09:00:00+00:00"}, {"id_there": 9, "when": "2026-12-28T09:00:00+00:00", "at": "facebook"}])
def test_a_program_of_the_churchs_own_may_use_the_names_of_the_record_or_the_older_ones(church, capsys, monkeypatch, names):
    """A post whose id is dropped is one that may be put up twice."""
    ready_to_post(church, way="token")
    monkeypatch.setattr(church.tools, "lacking", lambda *a, **k: [])
    monkeypatch.setattr(church.runner.Job, "also", lambda self, action, **what: None)
    monkeypatch.setattr(church.runner.Job, "through", lambda self, **what: {"url": "https://www.facebook.com/reel/9/", **names})
    code, said = church.kit("do", CLIP, "facebook", "--again", capsys=capsys)
    post = church.records.read(CLIP)["posts"][0]
    assert code == 0 and (post["id_there"], post["when"]) == ("9", "2026-12-28T09:00:00+00:00") and "did not say" not in said, (said, post)


def test_what_a_place_does_not_say_of_a_post_is_told(church):
    said = []
    assert church.copies.handed_back("vimeo", {"url": "https://vimeo.com/1", "at": "vimeo"}, said.append) == {"at": "vimeo", "url": "https://vimeo.com/1"}
    assert "id_there" in said[0] and "when it went up" in said[0]
    assert church.copies.handed_back("vimeo", None, said.append) == {"at": "vimeo"} and "not to be put up again" in said[1]


@pytest.mark.parametrize("tool", ["post", "post-clip", "post-story", "find-post"])
def test_every_tool_that_notes_a_post_reads_it_in_one_place(tool):
    from conftest import REPO

    code = (REPO / f"tools/{tool}/tool.py").read_text(encoding="utf-8")
    assert "copies.handed_back(" in code and '("id_there", "id")' not in code


def test_what_a_tool_notes_for_a_person_is_kept_without_paths_and_addresses(church):
    job = church.runner.Job.__new__(church.runner.Job)
    job.told = []
    job.tell(f"{church.runner.WORK / 'a' / 'option-2.png'} is the other card. Ask jo@church-mail.net or +1 555 010 2000")
    kept = job.told[0].replace("\\", "/")
    assert kept.startswith("work/a/option-2.png is the other card") and "jo@" not in kept and "555" not in kept and kept.count("[left out]") == 2
