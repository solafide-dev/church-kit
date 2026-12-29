"""Finding what a transcript is missing: the stretches of a recording with sound and no
words (kit.unheard), the transcriber filling them as it goes, `churchkit check` warning about
an older transcript that lacks them, and `churchkit transcripts` measuring and transcribing
again."""

from __future__ import annotations

import json
import subprocess

from conftest import says, file, gave, needs_ffmpeg, put_file, tool, tool_file

from kit import unheard


def tenths(*stretches: tuple[float, float], length: float = 60.0) -> list[bool]:
    """Which tenths of a second have sound: sound in each (start, end), quiet elsewhere."""
    return [any(a <= i / 10 < b for a, b in stretches) for i in range(int(length * 10))]


def spoken(start: float, end: float, rate: float = 2.5) -> list[tuple[float, float, str]]:
    """Words said evenly from start to end."""
    count = int((end - start) * rate)
    return [(start + i / rate, start + (i + 0.8) / rate, " word") for i in range(count)]


def test_a_stretch_of_sound_with_no_words_is_found():
    heard = tenths((0, 60))
    words = spoken(0, 20) + spoken(32, 60)
    assert unheard.find(words, heard) == [[20.0, 32.0, 12.0]]


def test_quiet_and_short_stretches_are_not():
    heard = tenths((0, 20), (32, 60))  # the gap in the words is a quiet one
    assert unheard.find(spoken(0, 20) + spoken(32, 60), heard) == []
    heard = tenths((0, 60))
    assert unheard.find(spoken(0, 20) + spoken(23, 60), heard) == []  # three seconds is a pause


def test_a_word_stretched_over_dropped_speech_does_not_hide_it():
    heard = tenths((0, 60))
    words = spoken(0, 20) + [(20.0, 35.0, " In")] + spoken(35, 60)
    found = unheard.find(words, heard)
    assert len(found) == 1 and found[0][0] == 20.0 and found[0][1] >= 33.5


def test_a_sentence_covers_only_as_long_as_its_words_take():
    heard = tenths((0, 60))
    sentences = [[0.0, 20.0, "fifty " * 50], [20.5, 45.0, "And it says, Now a herd of pigs."], [45.0, 60.0, "word " * 37]]
    found = unheard.find(sentences, heard)
    assert len(found) == 1 and 20 <= found[0][0] <= 21 and found[0][2] >= 15


def test_describe_says_how_long_and_where():
    assert unheard.describe([[51.6, 84.7, 21.0], [3700.0, 3712.0, 12.0]]) == "21 seconds at 0:51, 12 seconds at 1:01:40"


def test_the_transcriber_fills_what_its_first_pass_left_out():
    from kit import hearing

    heard = tenths((0, 60))
    first = spoken(0, 20) + spoken(32, 60)
    asked = []

    def again(start, end):
        asked.append((start, end))
        return [(t, t + 0.3, " again") for t in (20.5, 25.0, 30.0)]

    words, filled, left = hearing.fill(first, heard, again)
    assert asked == [(20.0, 32.0)] and filled == [[20.5, 30.3]] and left == []  # where the new words are (K33)
    assert [w[2] for w in words].count(" again") == 3 and words == sorted(words)


def test_a_single_sentence_dropped_is_transcribed_again_and_a_pause_is_not_reported():
    """K6: Whisper drops one sentence of two or three seconds; that stretch is transcribed
    again. One that gives nothing back is not reported: three seconds may be a pause."""
    from kit import hearing

    heard = tenths((0, 60))
    asked = []

    def again(start, end):
        asked.append((start, end))
        return [(20.6, 21.0, " There"), (21.0, 22.4, " reach.")] if start < 30 else []

    words, filled, left = hearing.fill(spoken(0, 20) + spoken(23, 40) + spoken(43, 60), heard, again)
    assert [round(a) for a, _ in asked] == [20, 40] and filled == [[20.6, 22.4]] and left == []
    assert " reach." in [w[2] for w in words]


def test_what_cannot_be_filled_is_kept_as_unheard():
    from kit import hearing

    heard = tenths((0, 60))
    words, filled, left = hearing.fill(spoken(0, 20) + spoken(32, 60), heard, lambda start, end: [])
    assert filled == [] and left == [[20.0, 32.0, 12.0]]


def test_a_stretched_word_is_moved_to_where_it_was_said():
    from kit import hearing

    assert hearing.settle((20.0, 35.0, " In")) == (33.9, 35.0, " In")
    assert hearing.settle((20.0, 20.4, " In")) == (20.0, 20.4, " In")


def test_the_transcript_file_keeps_what_was_measured(church):
    record = church.sermon()
    value = {"model": "test", "duration": 60.0, "filled": [[20.0, 32.0]], "unheard": [[40.0, 47.0, 6.0]],
             "segments": [[0.0, 4.0, "Good morning."]]}
    assert church.contracts.validate("transcript", value) == []
    church.records.put(record, "transcript", value, by="tool", tool="transcribe")
    church.records.save(record)
    stored = json.loads((church.home / "data" / "transcripts" / f"{record['id']}.json").read_text(encoding="utf-8"))
    assert stored == value
    assert church.check.check().warnings == []  # made by the transcriber that fills: nothing to warn about


def test_check_notes_older_transcripts_never_measured(church, capsys):
    church.sermon(transcript=True)
    report = church.check.check()
    assert report.notes == ["1 transcript was made before 0.6 and has not been measured for short stretches of words "
                            "left out. To measure them: churchkit transcripts"]
    assert report.warnings == [] and report.errors == []  # a note, not a warning
    code, said = church.kit("check", capsys=capsys)
    assert code == 0 and "note: 1 transcript was made before 0.6" in said and "0 errors, 0 warnings" in said


def test_check_warns_about_an_older_transcript_missing_words(church):
    record = church.sermon(transcript=True)
    path = church.home / "data" / "transcripts" / f"{record['id']}.json"
    transcript = json.loads(path.read_text(encoding="utf-8"))
    church.records.write_transcript(record["id"], {**transcript, "unheard": [], "measured": 2.0})
    assert church.check.check().warnings == [] and church.check.check().notes == []
    church.records.write_transcript(record["id"], {**transcript, "unheard": [[9.0, 70.0, 23.0]]})
    warnings = "\n".join(church.check.check().warnings)
    assert "is missing what was said where the recording has sound: 23 seconds at 0:09" in warnings
    assert f"churchkit transcripts --fix {record['id']}" in warnings


def test_cutting_moves_what_was_measured():
    cut = tool("cut-recording")
    transcript = {"model": "test", "duration": 300.0, "segments": [[100.0, 104.0, "Hello."]],
                  "filled": [[50.0, 60.0], [120.0, 130.0]], "refill": 2.0, "unheard": [[250.0, 270.0, 15.0]]}
    out = cut.shifted(transcript, 100.0, 260.0)
    assert out["filled"] == [[20.0, 30.0]] and out["unheard"] == [[150.0, 160.0, 15.0]] and out["refill"] == 2.0


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


@needs_ffmpeg
def test_loudness_is_measured_a_tenth_of_a_second_at_a_time(tmp_path):
    sound = tmp_path / "sound.wav"
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=330:duration=4", "-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono:d=3",
           "-filter_complex", "[0][1]concat=n=2:v=0:a=1", sound)
    heard = unheard.sound(unheard.loudness(sound))
    assert 69 <= len(heard) <= 71
    assert all(heard[2:38]) and not any(heard[42:])


@needs_ffmpeg
def test_kit_transcripts_measures_and_transcribes_again(church, capsys, monkeypatch):
    record = church.sermon(transcript=True)  # sentences at 0-9 s, 70 s, 140 s and 200 s
    folder = church.home / "work" / record["id"]
    folder.mkdir(parents=True)
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=330:duration=204", "-c:a", "libmp3lame", "-b:a", "32k", folder / "sermon.mp3")
    put_file(record, "recording", {"file": "sermon.mp3", "kind": "audio"})
    church.records.save(record)

    code, said = church.kit("transcripts", capsys=capsys)
    assert code == 0 and "measured, missing words" in said and "To transcribe them again: churchkit transcripts --fix" in said
    stored = json.loads((church.home / "data" / "transcripts" / f"{record['id']}.json").read_text(encoding="utf-8"))
    assert stored["unheard"] and stored["unheard"][0][0] >= 9 and "filled" not in stored and stored["measured"] == 2.0
    assert any("is missing what was said" in w for w in church.check.check().warnings)

    module = church.tools.module(church.tools.get("transcribe"))
    from kit import tools as kit_tools

    monkeypatch.setattr(kit_tools.importlib.util, "find_spec", lambda name: object())  # as if Whisper were installed
    kit_tools._lacking.cache_clear()
    monkeypatch.setattr(module, "run", lambda job: {"transcript": {
        "model": "test", "duration": 204.0, "filled": [[9.0, 70.0]], "unheard": [], "refill": 2.0,
        "segments": [[float(t), float(t) + 2.0, "Words said here."] for t in range(0, 204, 3)]}})
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert code == 0 and "transcribed 1 again" in said
    assert church.check.check().warnings == []
    code, said = church.kit("transcripts", capsys=capsys)
    assert "No transcript is missing words" in said


def test_kit_transcripts_says_what_it_cannot_measure(church, capsys):
    church.sermon(transcript=True)
    code, said = church.kit("transcripts", capsys=capsys)
    assert code == 0 and "1 could not be measured" in said and "nowhere it is posted" in said


# Transcripts made by 0.6.0 to 0.6.2, and what --fix may replace (K22 to K25) ----------


def test_what_is_known_of_a_transcript():
    from kit.transcripts import condition

    made = {"model": "large-v3-turbo", "duration": 60.0, "segments": [[0.0, 4.0, "Hello."]]}
    assert condition({**made, "filled": [], "refill": 2.0}) == "whole"
    assert condition({**made, "filled": []}) == "older"  # 0.6.0 to 0.6.2 looked for five seconds
    assert condition({**made, "filled": []}, (0, 6, 2)) == "older"
    assert condition({**made, "filled": []}, (0, 6, 3)) == "whole"  # 0.6.3 already looked for two
    assert condition(made) == "unmeasured"
    assert condition({**made, "unheard": []}) == "unmeasured"  # measured at five seconds: measured again
    assert condition({**made, "unheard": [], "measured": 2.0}) == "measured"


def git(home, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *args], cwd=home, check=True,
                   capture_output=True)


def test_the_version_that_saved_each_transcript_comes_from_git(church):
    home = church.home
    git(home, "init", "-q")
    first, second = church.sermon("2026-03-01-first", transcript=True), church.sermon("2026-03-08-second", transcript=True)
    church.write("pyproject.toml", '[project]\nname = "church-kit"\nversion = "0.6.2"\n')
    git(home, "add", "pyproject.toml", f"data/transcripts/{first['id']}.json")
    git(home, "commit", "-q", "-m", "0.6.2")
    church.write("pyproject.toml", '[project]\nname = "church-kit"\nversion = "0.6.3"\n')
    git(home, "add", "-A")
    git(home, "commit", "-q", "-m", "0.6.3")
    assert church.transcripts.made_in() == {first["id"]: (0, 6, 2), second["id"]: (0, 6, 3)}


def recorded(church, record, name="sermon.mp3"):
    folder = church.home / "work" / record["id"]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_bytes(b"sound")
    put_file(record, "recording", {"file": name, "kind": "audio"})
    church.records.save(record)


def transcriber(church, monkeypatch, run=None):
    """The tool transcribe, as if Whisper were installed, giving `run`'s transcript."""
    from kit import tools as kit_tools

    monkeypatch.setattr(kit_tools.importlib.util, "find_spec", lambda name: object())
    kit_tools._lacking.cache_clear()
    module = church.tools.module(church.tools.get("transcribe"))
    monkeypatch.setattr(module, "run", run or (lambda job: {"transcript": {
        "model": "large-v3-turbo", "duration": 204.0, "filled": [], "unheard": [], "refill": 2.0,
        "segments": [[0.0, 4.0, "Words said again."]]}}))
    return module


def made_by_0_6_2(church, record, model="large-v3-turbo"):
    church.records.put(record, "transcript", {"model": model, "duration": 204.0, "filled": [], "unheard": [],
                                              "segments": [[0.0, 4.0, "Words said once."]]}, by="tool", tool="transcribe")
    record["transcript"].pop("made")  # 0.6.2 kept no fingerprint
    church.records.save(record)


def test_a_transcript_made_by_0_6_2_is_transcribed_again(church, capsys, monkeypatch):
    record = church.sermon()
    made_by_0_6_2(church, record)
    recorded(church, record)
    assert any("made by 0.6.0 to 0.6.2" in n for n in church.check.check().notes)
    code, said = church.kit("transcripts", capsys=capsys)
    assert code == 0 and "made by 0.6.0 to 0.6.2" in said and "churchkit transcripts --fix" in said
    transcriber(church, monkeypatch)
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert code == 0 and "transcribed 1 again" in said
    stored = church.records.read_transcript(church.records.read(record["id"]))
    assert stored["refill"] == 2.0 and stored["segments"][0][2] == "Words said again."
    code, said = church.kit("transcripts", capsys=capsys)
    assert "No transcript is missing words (0 measured now, 1 already known)" in said
    assert not any("0.6.0 to 0.6.2" in n for n in church.check.check().notes)


def test_a_transcript_a_person_corrected_is_not_replaced_unless_asked(church, capsys, monkeypatch):
    record = church.sermon()
    church.records.put(record, "transcript", {"model": "large-v3-turbo", "duration": 204.0, "filled": [], "unheard": [],
                                              "segments": [[0.0, 4.0, "the lord bless you"]]}, by="tool", tool="transcribe")
    church.records.save(record)
    recorded(church, record)
    assert church.records.corrected(record) is False
    transcript = church.records.read_transcript(record)
    transcript["segments"][0][2] = "The LORD bless you"  # a person corrects it by hand
    church.records.write_transcript(record["id"], transcript)
    assert church.records.corrected(record) is True
    transcriber(church, monkeypatch)

    code, said = church.kit("transcripts", "--fix", capsys=capsys)  # not measured, not offered (K26)
    assert "1 transcript is a person's, and left as they are" in said and "transcribed" not in said
    assert church.transcripts.may_replace(record) == (False, "its words were changed by hand since the kit wrote it")
    assert church.records.read_transcript(church.records.read(record["id"]))["segments"][0][2] == "The LORD bless you"

    # Done in the flow, the tool's transcript is not put in its place either, and the
    # record says from then on that the transcript is a person's.
    outcome = church.records.put(record, "transcript", {"model": "large-v3-turbo", "duration": 204.0,
                                                        "segments": [[0.0, 4.0, "the lord bless you"]]}, by="tool", tool="transcribe")
    assert outcome == "kept" and church.records.who_gave(record, "transcript") == "person"
    church.records.save(record)

    code, said = church.kit("transcripts", "--fix", "--replace", record["id"], capsys=capsys)
    assert code == 0 and "transcribed 1 again" in said
    record = church.records.read(record["id"])
    assert church.records.read_transcript(record)["segments"][0][2] == "Words said again."
    assert church.records.who_gave(record, "transcript") == "tool" and church.records.corrected(record) is False


def test_a_transcript_made_outside_the_kit_is_not_replaced_without_asking(church, capsys, monkeypatch):
    record = church.sermon()
    made_by_0_6_2(church, record, model="small (spans recovered with large-v3-turbo; mis-hearings corrected)")
    recorded(church, record)
    transcriber(church, monkeypatch)
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert "not by the kit's transcriber alone" in said and "transcribed 0 again" in said
    assert church.records.read_transcript(church.records.read(record["id"]))["segments"][0][2] == "Words said once."


def fetcher(church, monkeypatch, seen):
    """fetch-recording, as if it downloaded the feed's MP3 into the sermon's working folder."""
    module = church.tools.module(church.tools.get("fetch-recording"))

    def run(job):
        file = job.work / "recording.mp3"
        file.write_bytes(b"feed")
        seen.append(file)
        return {"recording": {"file": str(file), "original": file.name, "kind": "audio", "duration": 204.0}}

    monkeypatch.setattr(module, "run", run)


def test_transcribing_again_keeps_the_record_s_own_recording(church, capsys, monkeypatch):
    record = church.sermon(places={"podcast": {"audio": "https://example.org/sermon.mp3"}})
    made_by_0_6_2(church, record)
    put_file(record, "recording", {"file": "2026-12-13 10.50.24.wav", "original": "2026-12-13 10.50.24.wav", "kind": "audio"})
    says(record, "recording", "agent")
    church.records.save(record)
    before = {"recording": file(church.records.read(record["id"]), "recording")}, gave(church.records.read(record["id"]), "recording")
    seen = []
    fetcher(church, monkeypatch, seen)
    used = []
    transcriber(church, monkeypatch, lambda job: used.append(job.needs["recording"]["file"]) or {"transcript": {
        "model": "large-v3-turbo", "duration": 204.0, "filled": [], "unheard": [], "refill": 2.0,
        "segments": [[0.0, 4.0, "Words said again."]]}})
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert code == 0 and "transcribed 1 again" in said
    after = church.records.read(record["id"])
    assert ({"recording": file(after, "recording")}, gave(after, "recording")) == before
    assert used == [str(seen[0])] and not seen[0].exists()  # transcribed from the feed's copy, which is gone


def test_a_run_stopped_part_way_leaves_the_record_as_it_was(church, capsys, monkeypatch):
    record = church.sermon(places={"podcast": {"audio": "https://example.org/sermon.mp3"}})
    made_by_0_6_2(church, record)
    seen, on_disk = [], []
    fetcher(church, monkeypatch, seen)

    def stopped(job):
        on_disk.append(church.records.read(record["id"]).get("recording"))
        raise KeyboardInterrupt  # the run is stopped while it transcribes

    transcriber(church, monkeypatch, stopped)
    try:
        church.kit("transcripts", "--fix", capsys=capsys)
    except KeyboardInterrupt:
        pass
    assert on_disk == [None]  # even killed outright, the record never named the fetched file
    assert "recording" not in church.records.read(record["id"]) and not seen[0].exists()


def test_a_hint_is_tried_with_and_without(church, capsys, monkeypatch):
    record = church.sermon()
    recorded(church, record)

    def run(job):
        hinted = bool(job.settings["hint"])
        words = "Pastor Okafor read Numbers six." if hinted else "Pastor Okafer read Numbers six."
        return {"transcript": {"model": "large-v3-turbo", "duration": 204.0, "unheard": [], "refill": 2.0,
                               "filled": [[10.0, 13.0]] if hinted else [], "segments": [[0.0, 4.0, words]]}}

    transcriber(church, monkeypatch, run)
    code, said = church.kit("transcripts", "--hint", "--words", "Okafor", record["id"], capsys=capsys)
    assert code == 0 and '"Okafor": 1 times with the hint, 0 without' in said
    assert "left without words: 1 with the hint, 0 without" in said and "without: okafer  |  with: okafor" in said
    assert "but the first pass left out more" in said

    monkeypatch.setattr(church.tools.module(church.tools.get("transcribe")), "run", lambda job: {"transcript": {
        "model": "large-v3-turbo", "duration": 204.0, "unheard": [], "refill": 2.0, "filled": [],
        "segments": [[0.0, 4.0, "Pastor Okafor read." if job.settings["hint"] else "Pastor Okafer read."]]}})
    church.write("config/transcribe.toml", 'hint = "Okafor"\n')
    church.tools.config.cache_clear()
    code, said = church.kit("transcripts", "--hint", record["id"], capsys=capsys)
    assert "Keep the hint: with it, Okafor came out as written" in said
    church.write("config/transcribe.toml", "")
    church.tools.config.cache_clear()
    code, said = church.kit("transcripts", "--hint", record["id"], capsys=capsys)
    assert code == 1 and "The church has no hint" in said


# Punctuation, and fetching once (K28 to K33) --------------------------------------------


RUN_ON = ("and he said that we should " * 12).split()  # 72 words, no sentence end


def test_a_run_without_a_sentence_end_is_measured_from_the_text():
    from kit import punctuation

    tokens = ["Amen."] + RUN_ON + ["him."] + ["Short", "one."]
    assert punctuation.runs(tokens) == [(1, 74)]
    assert punctuation.runs(["Go", "home.\u201d"] * 40) == []  # a closing quote after the full stop
    transcript = {"segments": [[0.0, 30.0, " ".join(RUN_ON)], [30.0, 32.0, "Amen."]]}
    assert punctuation.unpunctuated(transcript) == (73, 73) and punctuation.harmed(transcript)
    assert not punctuation.harmed({**transcript, "punctuated": 40})  # read again by 0.6.5: listed no more
    mostly = {"segments": [[0.0, 2.0, "We pray together. Amen."]] * 400 + transcript["segments"]}
    assert punctuation.unpunctuated(mostly) == (73, 1673) and not punctuation.harmed(mostly)  # under a twentieth


def test_the_transcriber_takes_punctuation_from_a_second_reading_and_keeps_every_word():
    """K28: a run with no sentence end is read again, going on from the text before it.
    Only punctuation and capitals are taken; a word the second reading drops stays."""
    from kit import hearing

    first = [(0.0, 1.0, " Welcome."), (1.0, 1.5, " Please"), (1.5, 2.0, " sit.")]
    said = "all i do is i read a chapter or two a day unless i feel like i need to read more " * 3
    first += [(2.0 + i * 0.4, 2.3 + i * 0.4, " " + w) for i, w in enumerate(said.split())]
    asked = []

    def reread(start, end, before):
        asked.append((start, end, before))
        again = ("All I do is I read a chapter or two a day, unless I feel like I need to read more. " * 3).split()
        del again[5]  # the second reading drops "read" the first time
        again.insert(3, "really")  # and hears a word that is not in the first
        return again

    words, read = hearing.punctuate(first, reread)
    assert read == 1 and asked == [(2.0, first[-1][1], "Welcome. Please sit.")]
    assert [w[0] for w in words] == [w[0] for w in first]  # the same words at the same times
    text = "".join(w[2] for w in words)
    assert "really" not in text and text.count("read") == 6 and text.count(".") == 5
    assert " All I do is I read a chapter or two a day, unless I feel" in text  # "read" kept, though dropped
    assert hearing.punctuate(first[:3], reread) == (first[:3], 1 - 1)  # nothing to read again


def test_a_long_pause_ends_a_segment():
    """K33: words said before a long song and after it are not one sentence across it."""
    from kit import hearing

    rows = hearing.sentences([(94.0, 94.5, " Amen."), (730.0, 730.5, " Isaiah"), (730.6, 731.0, " 35.")])
    assert rows == [[94.0, 94.5, "Amen."], [730.0, 731.0, "Isaiah 35."]]


def test_cutting_keeps_how_long_a_run_was_read_again():
    cut = tool("cut-recording")
    transcript = {"model": "m", "duration": 100.0, "punctuated": 40, "segments": [[10.0, 12.0, "Hello."]]}
    assert cut.shifted(transcript, 5.0, 50.0)["punctuated"] == 40


def run_on(church, record):
    church.records.put(record, "transcript", {"model": "large-v3-turbo", "duration": 204.0, "filled": [], "unheard": [],
                                              "refill": 2.0, "segments": [[0.0, 40.0, " ".join(RUN_ON)]]},
                       by="tool", tool="transcribe")
    church.records.save(record)


def test_kit_transcripts_lists_a_transcript_without_full_stops_and_transcribes_it_again(church, capsys, monkeypatch):
    record = church.sermon(places={"podcast": {"audio": "https://example.org/sermon.mp3"}})
    run_on(church, record)
    assert any("1 transcript runs on for a minute or more" in n for n in church.check.check().notes)
    seen = []
    fetcher(church, monkeypatch, seen)
    code, said = church.kit("transcripts", capsys=capsys)
    assert code == 0 and seen == []  # measured from the text: nothing fetched
    assert "72 of its 72 words are in passages of 60 words or more without a full stop" in said
    transcriber(church, monkeypatch, lambda job: {"transcript": {
        "model": "large-v3-turbo", "duration": 204.0, "filled": [], "unheard": [], "refill": 2.0, "punctuated": 40,
        "segments": [[0.0, 4.0, "And he said that we should."]]}})
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert code == 0 and "transcribed 1 again" in said and len(seen) == 1
    stored = church.records.read_transcript(church.records.read(record["id"]))
    assert stored["punctuated"] == 40
    code, said = church.kit("transcripts", capsys=capsys)
    assert "No transcript is missing words" in said
    assert not any("runs on" in n for n in church.check.check().notes)


def test_a_person_s_transcript_without_full_stops_is_left_alone(church, capsys):
    record = church.sermon()
    run_on(church, record)
    church.kit("transcripts", "--corrected", record["id"], capsys=capsys)
    code, said = church.kit("transcripts", capsys=capsys)
    assert "is a person's, and left as they are" in said and "without a full stop" not in said
    assert not any("runs on" in n for n in church.check.check().notes)


@needs_ffmpeg
def test_fix_measures_and_transcribes_from_one_download(church, capsys, monkeypatch):
    """K29: --fix does not fetch a recording to measure it and then again to transcribe it."""
    record = church.sermon(transcript=True, places={"podcast": {"audio": "https://example.org/sermon.mp3"}})
    module = church.tools.module(church.tools.get("fetch-recording"))
    seen = []

    def run(job):
        file = job.work / "recording.mp3"
        ffmpeg("-f", "lavfi", "-i", "sine=frequency=330:duration=204", "-c:a", "libmp3lame", "-b:a", "32k", file)
        seen.append(file)
        return {"recording": {"file": str(file), "original": file.name, "kind": "audio", "duration": 204.0}}

    monkeypatch.setattr(module, "run", run)
    used = []
    transcriber(church, monkeypatch, lambda job: used.append(job.needs["recording"]["file"]) or {"transcript": {
        "model": "large-v3-turbo", "duration": 204.0, "filled": [], "unheard": [], "refill": 2.0, "punctuated": 40,
        "segments": [[float(t), float(t) + 2.0, "Words said here."] for t in range(0, 204, 3)]}})
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert code == 0 and "transcribing again, from the same download" in said and "transcribed 1 again" in said
    assert len(seen) == 1 and used == [str(seen[0])] and not seen[0].exists()
    assert [p.name for p in (church.home / "work" / "_kit").iterdir() if p.name != "transcripts-written.json"] == ["locks"]  # nothing left in work/


def test_a_failed_download_is_tried_once_more(church, capsys, monkeypatch):
    """K30: YouTube refuses a download now and then (HTTP 403); the next try works."""
    record = church.sermon(places={"podcast": {"audio": "https://example.org/sermon.mp3"}})
    made_by_0_6_2(church, record)
    monkeypatch.setattr(church.transcripts, "RETRY_AFTER", 0)
    module = church.tools.module(church.tools.get("fetch-recording"))
    tries = []

    def run(job):
        tries.append(1)
        if len(tries) == 1:
            raise RuntimeError("HTTP Error 403: Forbidden")
        file = job.work / "recording.mp3"
        file.write_bytes(b"feed")
        return {"recording": {"file": str(file), "original": file.name, "kind": "audio", "duration": 204.0}}

    monkeypatch.setattr(module, "run", run)
    transcriber(church, monkeypatch)
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert code == 0 and "trying once more" in said and "transcribed 1 again" in said and len(tries) == 2

    monkeypatch.setattr(module, "run", lambda job: (_ for _ in ()).throw(RuntimeError("HTTP Error 403: Forbidden")))
    made_by_0_6_2(church, church.records.read(record["id"]))
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert "could not fetch the recording, twice: RuntimeError: HTTP Error 403" in said


def test_what_a_stopped_run_fetched_is_removed_by_the_next(church, capsys, monkeypatch):
    """K32: a run stopped while it measured left the recording in work/."""
    record = church.sermon()
    made_by_0_6_2(church, record)
    left = church.home / "work" / "_kit" / "transcripts" / record["id"] / "recording.webm"
    left.parent.mkdir(parents=True)
    left.write_bytes(b"79 MB")
    own = church.home / "work" / record["id"] / "recording.webm"  # the church's own copy is never touched
    own.parent.mkdir(parents=True)
    own.write_bytes(b"theirs")
    church.kit("transcripts", capsys=capsys)
    assert not left.exists() and own.exists()


# Lines Whisper makes up (K34) -----------------------------------------------------------


def test_a_line_whisper_is_unsure_of_is_taken_to_be_made_up():
    from kit import invented

    assert invented.unsure(-0.57, [0.9, 0.48, 0.6, 0.92])  # "We'll be right back." over music
    assert not invented.unsure(-0.05, [0.99, 0.97, 0.98])  # speech
    assert not invented.unsure(-0.57, [0.96])  # "Savior.": Whisper unsure of the line, sure of the word
    assert invented.unsure(-0.1, [0.99], 2.6) and not invented.unsure(-0.1, [0.99], 1.2)  # a loop is made up
    assert not invented.unsure(-1.0, [])


def test_the_well_known_made_up_lines_are_known_by_their_words():
    from kit import invented

    for line in ("We'll be right back.", "I'll see you next time.", "And I'll see you next time.", "See you next time.",
                 "I'm going to see you next time.", "Thanks for listening.", "Thank you for watching!",
                 "This is a production of the U.S. Department of Education."):
        assert invented.stock(line) == line, line
    for line in ("They go right back into not treating one another correctly.", "See you next time, Lord willing.",
                 "Thank you.", "If you did, like and subscribe.", "So be listening for more information on that."):
        assert invented.stock(line) == "", line
    assert invented.stock("For more information, visit www.fema.org Lord, to hear with spiritual ears.") == \
        "For more information, visit www.fema.org"
    assert invented.stock("Transcription by CastingWords Paul in this passage compares") == "Transcription by CastingWords"


def test_the_transcriber_leaves_out_a_line_it_is_unsure_of_and_notes_it():
    from types import SimpleNamespace as N

    whisper = tool_file("transcribe", "whisper")
    word = lambda start, text, p: N(start=start, end=start + 0.3, word=text, probability=p)
    segments = [N(start=0.0, end=1.0, text=" Amen.", avg_logprob=-0.1, compression_ratio=0.5, words=[word(0.0, " Amen.", 0.99)]),
                N(start=5.0, end=6.5, text=" We'll be right back.", avg_logprob=-0.57, compression_ratio=0.7,
                  words=[word(5.0, " We'll", 0.9), word(5.4, " be", 0.5), word(5.8, " right", 0.6), word(6.2, " back.", 0.9)])]
    reading = whisper.Reading(None, [], "en", "")
    lines = list(reading._lines(segments, 100.0))
    assert [line.unsure for line in lines] == [False, True] and lines[0].words[0][0] == 100.0

    from kit import hearing

    reading.length, reading.on = 200.0, lambda start, before: lines
    words, left_out, _ = hearing.in_order(reading)
    assert [w[2] for w in words] == [" Amen."] and left_out == [[105.0, 106.5, "We'll be right back."]]


def made_up(church, record, **more):
    church.records.put(record, "transcript", {
        "model": "large-v3-turbo", "duration": 600.0, "filled": [[20.0, 25.0], [300.0, 301.0]], "unheard": [], "refill": 2.0,
        "punctuated": 40, "segments": [[0.0, 4.0, "Good morning."], [20.0, 26.0, "We'll be right back. Lord, we thank you."],
                                       [24.5, 30.0, "For more information, visit www.fema.gov Psalm 37."],
                                       [299.5, 301.0, "We'll see you next time."], [590.0, 592.0, "We'll see you next time."]],
        **more}, by="tool", tool="transcribe")
    church.records.save(record)


def test_the_well_known_lines_in_a_stretch_read_on_its_own_are_taken_out_word_for_word(church):
    from kit import invented

    record = church.sermon()
    made_up(church, record)
    transcript = church.records.read_transcript(record)
    assert [part for _, part in invented.found(transcript)] == [
        "We'll be right back.", "For more information, visit www.fema.gov", "We'll see you next time."]
    new, removed = invented.take_out(transcript)
    assert [s[2] for s in new["segments"]] == ["Good morning.", "Lord, we thank you.", "Psalm 37.", "We'll see you next time."]
    assert new["segments"][-1][0] == 590.0  # said in the first pass, at the end: the preacher's own
    assert removed == new["invented"] and [r[2] for r in removed] == [
        "We'll be right back.", "For more information, visit www.fema.gov", "We'll see you next time."]
    assert invented.found(new) == [] and church.contracts.validate("transcript", new) == []
    assert invented.found({**transcript, "invented": []}) == []  # the transcriber already left out what it was unsure of


def test_kit_transcripts_lists_made_up_lines_and_takes_them_out_without_fetching(church, capsys, monkeypatch):
    record = church.sermon(places={"podcast": {"audio": "https://example.org/sermon.mp3"}})
    made_up(church, record)
    assert any("1 transcript has lines Whisper made up" in n for n in church.check.check().notes)
    seen = []
    fetcher(church, monkeypatch, seen)
    code, said = church.kit("transcripts", capsys=capsys)
    assert code == 0 and seen == [] and "3 lines: 0:20 \"We'll be right back.\"" in said
    assert "To take the made-up lines out: churchkit transcripts --fix" in said
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert code == 0 and seen == [] and "took out 3 made-up lines" in said
    again = church.records.read(record["id"])
    assert church.records.corrected(again) is False  # still the kit's own transcript
    assert len(church.records.read_transcript(again)["invented"]) == 3
    code, said = church.kit("transcripts", capsys=capsys)
    assert "made up" not in said
    assert not any("made up" in n for n in church.check.check().notes)


def test_a_person_s_transcript_keeps_its_lines(church, capsys):
    record = church.sermon()
    made_up(church, record)
    church.kit("transcripts", "--corrected", record["id"], capsys=capsys)
    code, said = church.kit("transcripts", "--fix", capsys=capsys)
    assert "made up" not in said and "We'll be right back." in str(church.records.read_transcript(church.records.read(record["id"])))
    assert not any("made up" in n for n in church.check.check().notes)


def test_cutting_keeps_the_lines_left_out():
    cut = tool("cut-recording")
    transcript = {"model": "m", "duration": 100.0, "invented": [[2.0, 3.0, "Thank you."], [60.0, 61.0, "We'll be right back."]],
                  "segments": [[10.0, 12.0, "Hello."]]}
    assert cut.shifted(transcript, 5.0, 50.0)["invented"] == []  # none inside: still the transcriber's, checked
    assert cut.shifted(transcript, 50.0, 90.0)["invented"] == [[10.0, 11.0, "We'll be right back."]]


def test_a_real_line_beside_a_sliver_of_filling_is_kept():
    """K36: the stretch must reach the line itself, not merely the segment."""
    from kit import invented

    near = {"filled": [[30.2, 30.3]], "segments": [[25.0, 30.0, "Be blessed, my friends. See you next time."]]}
    assert invented.found(near) == []  # within half a second, but not in the segment
    first = {"filled": [[25.0, 25.3]], "segments": [[25.0, 30.0, "Amen. Be blessed, my friends. See you next time."]]}
    assert invented.found(first) == []  # the filled words are at its start, the line at its end
    last = {"filled": [[29.7, 30.0]], "segments": [[25.0, 30.0, "Be blessed, my friends. See you next time."]]}
    assert invented.found(last) == [(0, "See you next time.")]
    inside = {"filled": [[27.0, 27.2]], "segments": [[25.0, 30.0, "It makes me sad. We'll be right back. And it does."],
                                                       [31.0, 33.0, "We'll be right back. See you next time."]]}
    assert invented.found(inside) == [(0, "We'll be right back.")]


def test_a_line_taken_out_is_put_back_where_it_was(church):
    from kit import invented

    record = church.sermon()
    made_up(church, record)
    transcript = church.records.read_transcript(record)
    out, removed = invented.take_out(transcript)
    for which in range(len(removed)):
        back, line = invented.put_back(out, 0) if which == 0 else invented.put_back(back, 0)
    assert back["segments"] == transcript["segments"] and back["invented"] == []
    left = {"invented": [[300.0, 301.0, "Thank you."]], "segments": [[0.0, 4.0, "Hi."], [400.0, 401.0, "Bye."]]}
    assert invented.put_back(left, 0)[0]["segments"][1] == [300.0, 301.0, "Thank you."]  # left out by the transcriber


def test_kit_transcripts_puts_a_line_back_and_the_transcript_stays_the_kit_s(church, capsys):
    record = church.sermon()
    made_up(church, record)
    church.kit("transcripts", "--fix", capsys=capsys)
    code, said = church.kit("transcripts", record["id"], "--put-back", capsys=capsys)
    assert code == 0 and "3 lines left out as made up" in said and "0:20  We'll be right back." in said
    code, said = church.kit("transcripts", record["id"], "--put-back", "we'll SEE you next time", capsys=capsys)
    assert code == 0 and "put back \"We'll see you next time.\" at 4:59" in said
    again = church.records.read(record["id"])
    assert church.records.corrected(again) is False
    stored = church.records.read_transcript(again)
    assert [299.5, 301.0, "We'll see you next time."] in stored["segments"] and len(stored["invented"]) == 2
    code, said = church.kit("transcripts", record["id"], "--put-back", "0:20", capsys=capsys)
    assert code == 0 and "We'll be right back. Lord, we thank you." in str(church.records.read_transcript(church.records.read(record["id"])))
    code, said = church.kit("transcripts", record["id"], "--put-back", "Thank you.", capsys=capsys)
    assert code == 1 and "No line left out is" in said
    code, said = church.kit("transcripts", capsys=capsys)
    assert "made up" not in said  # a line put back is not taken out again


def test_check_names_the_transcripts_that_were_joined_badly_and_no_others(church, capsys):
    """0.8.0 to 0.8.4 could write a sentence wrong where two pieces of the hearing met."""
    for n, (version, by) in enumerate((("0.6.4", "tool"), ("0.8.0", "tool"), ("0.8.4", "tool"), ("0.8.4", "person"), ("0.8.5", "tool")), 1):
        record = church.sermon(f"2026-03-0{n}-s", title=f"S{n}", date=f"2026-03-0{n}", transcript=True)
        record["sources"]["transcript"].update(kit=version, by=by)
        church.records.save(record)
    code, said = church.kit("check", capsys=capsys)
    assert "2 transcripts were made by 0.8.0 to 0.8.4" in said and "churchkit transcripts --again 2026-03-03-s 2026-03-02-s" in said, said
    for n in range(10, 22):
        record = church.sermon(f"2026-04-{n}-s", title=f"T{n}", date=f"2026-04-{n}", transcript=True)
        record["sources"]["transcript"].update(kit="0.8.4", by="tool")
        church.records.save(record)
    code, said = church.kit("check", capsys=capsys)
    line = next(l for l in said.splitlines() if "0.8.0 to 0.8.4" in l)
    assert "14 transcripts" in line and "2026-04-21-s" in line and line.count("-s ") == 10 and "2026-04-11-s" not in line and "4 more" in line, line
