"""How a recording sounds (kit.sound): a quiet one made louder for the transcriber in a copy, and
what is wrong with one said to a person before it is posted."""

from __future__ import annotations

import math

import pytest

from conftest import needs_ffmpeg
from test_tools import ffmpeg

from kit import sound, unheard


def speech(seconds: float, loud: float = -15.0) -> list[float]:
    """Loudness as of somebody speaking: half a second of it, then a moment of the room."""
    return [loud if i % 7 < 5 else loud - 28 for i in range(int(seconds * 10))]


def quiet(seconds: float, level: float = -math.inf) -> list[float]:
    return [level] * int(seconds * 10)


def test_a_long_silence_is_found_at_the_ends_and_within():
    assert sound.silences(quiet(1060) + speech(600)) == [(0, 1060.0)]
    assert sound.silences(speech(600) + quiet(45, -70)) == [(600.0, 645.0)]
    assert sound.silences(speech(300) + quiet(90, -60) + speech(300)) == [(300.0, 390.0)]
    door = quiet(40) + [-20.0] * 3 + quiet(40)
    assert sound.silences(door + speech(300)) == [(0, 80.3)]
    # However long it was, it ends where somebody begins to speak, pauses and all.
    pausing = (speech(3) + quiet(2, -50)) * 100 + speech(1) + quiet(6, -50) + speech(300)
    assert sound.silences(quiet(1060) + pausing) == [(0, 1060.0)]
    # A pause, a short wait before the first word, and a minute's quiet prayer in a room that is heard are none.
    assert sound.silences(quiet(20) + speech(300) + quiet(40) + speech(300) + quiet(20)) == []
    assert sound.silences([]) == [] and sound.silences(quiet(100)) == [(0, 100.0)]


def found(**what) -> dict:
    return {"length": 2000.0, "loud": -15.0, "silences": [], "empty": "", **what}


def test_what_is_said_of_it():
    assert sound.cautions(found()) == []
    assert "begins with 17 minutes 40 seconds of silence: the first sound is at 17:40" in sound.cautions(found(silences=[(0, 1060.0)]))[0]
    assert "ends with 1 minute 40 seconds of silence, from 31:40" in sound.cautions(found(silences=[(1900.0, 2000.0)]))[0]
    assert "silent for 1 minute 30 seconds, from 5:00 to 6:30" in sound.cautions(found(silences=[(300.0, 390.0)]))[0]
    assert "far too quiet, about 45 dB below" in sound.cautions(found(loud=-63.0))[0]
    assert sound.cautions(found(loud=-31.0)) == []  # louder for the transcriber, and nothing a listener would not mend
    assert "in its left channel only" in sound.cautions(found(empty="right"))[0]
    assert sound.cautions(found(loud=None)) == ["the recording is silent from its start to its end"]


def test_a_transcript_broken_into_bits_for_long_is_told():
    bits = {"segments": [[i * 2.0, i * 2.0 + 1.5, "By a love."] for i in range(150)]}
    whole = [[300.0 + i * 5, 304.0 + i * 5, "We were brought in by such a great love that we ought to love."] for i in range(60)]
    line, = sound.broken({"segments": bits["segments"] + whole})
    assert line.startswith("from 0:00 to 4:59 ") and "read through before it is shown" in line, line
    assert sound.broken({"segments": bits["segments"][:20] + whole}) == []  # a preacher does, for a minute
    assert sound.broken(bits, {"start": 280.0, "end": 900.0}) == [] and sound.broken(None) == []


def test_of_a_sermon_still_to_be_cut_only_what_will_be_in_it():
    whole = found(silences=[(0, 1060.0), (1300.0, 1400.0)])
    assert sound.cautions(whole, {"start": 1060.0, "end": 1290.0}) == []
    assert sound.cautions(whole, {"start": 1000.0, "end": 1900.0}) == [
        "the sermon has 1 minute of silence in it, from 16:40 to 17:40 of the longer recording",
        "the sermon has 1 minute 40 seconds of silence in it, from 21:40 to 23:20 of the longer recording"]


@needs_ffmpeg
def test_a_quiet_recording_is_made_louder_in_a_copy_and_an_ordinary_one_is_left(tmp_path):
    faint, plain = tmp_path / "faint.wav", tmp_path / "plain.wav"
    # Very quiet speech, with one clap a hundred times as loud, which must not hold it down.
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=20,volume=-40dB,volume=40dB:enable='between(t,5,5.2)'", "-c:a", "pcm_s24le", faint)
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=20", plain)
    before = faint.read_bytes()
    copy, louder = sound.for_hearing(faint, unheard.loudness(faint), tmp_path)
    assert copy != faint and 35 < louder < 50 and faint.read_bytes() == before
    assert sound.loud(unheard.loudness(copy)) == pytest.approx(sound.AIM, abs=1.5)
    assert sound.for_hearing(plain, unheard.loudness(plain), tmp_path) == (plain, 0.0)
    assert sound.for_hearing(plain, quiet(20), tmp_path) == (plain, 0.0)  # silence stays silence


@needs_ffmpeg
def test_an_empty_channel_is_found(tmp_path):
    for name, pan, empty in (("right", "stereo|c0=c0|c1=0*c0", "right"), ("left", "stereo|c0=0*c0|c1=c0", "left"),
                             ("both", "stereo|c0=c0|c1=0.5*c0", ""), ("one", "mono|c0=c0", "")):
        file = tmp_path / f"{name}.wav"
        ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=5", "-af", f"pan={pan}", file)
        about = sound.measured(file)
        assert about["empty"] == empty and not about["cancel"], name


@needs_ffmpeg
def test_two_channels_that_cancel_each_other_are_no_silence(tmp_path):
    """Each has sound, and mixed into one next to nothing is left: it was called silent."""
    file = tmp_path / "turned.wav"
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=5", "-af", "pan=stereo|c0=0.9*c0|c1=-1*c0", "-c:a", "pcm_s24le", file)
    exact = tmp_path / "exact.wav"
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=5", "-af", "pan=stereo|c0=c0|c1=-1*c0", "-c:a", "pcm_s24le", exact)
    for each in (file, exact):
        about = sound.measured(each)
        told = sound.cautions(about)
        assert about["cancel"] and about["loud"] > -30 and not about["empty"] and not about["silences"], about
        assert len(told) == 1 and "two channels cancel each other" in told[0], told
        alone = sound.one_channel(each, about["cancel"], tmp_path)
        assert sound.loud(unheard.loudness(alone)) > -30 > sound.loud(unheard.loudness(each))
    assert sound.measured(file)["cancel"] == "right"  # the louder of the two


FLOW = """title = "Post it"
[steps.take-in]
tool = "take-in"
{level}
[steps.words]
tool = "write-posts"
with = {{ places = ["spotify"] }}
after = ["take-in"]
[steps.approve]
pause = "It can go out."
after = ["words"]
[steps.post]
tool = "post"
with = {{ place = "spotify" }}
after = ["approve"{after}]
"""
LEVEL = '[steps.level]\ntool = "level-audio"\nafter = ["take-in"]\n'


@needs_ffmpeg
def test_a_person_is_told_when_they_are_asked_whether_it_can_go_out(church, capsys, tmp_path):
    from kit import flows
    from kit import sound as own

    file = tmp_path / "2026-03-08 sermon.wav"
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=60,volume=-40dB", "-af", "adelay=40000,pan=stereo|c0=c0|c1=0*c0", "-c:a", "pcm_s24le", file)
    church.flow("plain", FLOW.format(level="", after=""))
    church.kit("start", "plain", "--file", file, "--title", "The Good Shepherd", capsys=capsys)
    record = church.records.read("2026-03-08-the-good-shepherd")
    flow = flows.get("plain")
    said = flows.at_the_question(flow, flow.steps["approve"], record)
    assert all(line.startswith("tell them as you ask: the recording ") for line in said) and len(said) == 3, said
    assert "begins with 40 seconds of silence" in said[0] and "will hardly hear it" in said[1] and "left channel only" in said[2]
    # Measured once, and again only for another recording.
    (church.home / "work" / record["id"] / own.KEPT).stat()
    held = own.of(record)
    assert held == own.of(record)
    # Where the flow levels it before it is posted, that is said too.
    church.flow("plain", FLOW.format(level=LEVEL, after=', "level"'))
    flow = flows.get("plain")
    said = flows.at_the_question(flow, flow.steps["approve"], record)
    assert "the flow makes it louder before it is posted" in said[1], said
    # A flow that asks nobody has it printed as it posts, and one that asks does not say it twice.
    assert own.unasked(flow, flow.steps["post"], record) == []
    church.flow("unasked", FLOW.format(level="", after="").replace('[steps.approve]\npause = "It can go out."\nafter = ["words"]\n', "").replace('"approve"', '"words"'))
    church.kit("join", "unasked", record["id"], capsys=capsys)
    (church.home / "config").mkdir(exist_ok=True)
    said = church.kit("set", record["id"], "wording", '{"spotify": {"title": "The Good Shepherd", "words": "Words."}}', capsys=capsys)[1]
    said += church.kit("do", record["id"], "unasked.post", capsys=capsys)[1]
    assert "to tell the church, since this flow asks nobody before it posts: the recording begins with 40 seconds of silence" in said, said
    # Nothing is posted after the last pause of a flow that posts nothing.
    church.flow("none", 'title = "N"\n[steps.take-in]\ntool = "take-in"\n[steps.ok]\npause = "Yes?"\nafter = ["take-in"]\n')
    flow = flows.get("none")
    assert own.to_tell(flow, flow.steps["ok"], record) == []
