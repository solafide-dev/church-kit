"""How the kit runs ffmpeg: one that has got stuck is stopped, one that is only slow is
left alone, and AAC is never asked for in the way that hangs ffmpeg 9.1. The ffmpeg in
most of these is a pretend one."""

import re
import sys
import time
from pathlib import Path

import pytest
from conftest import needs_ffmpeg

from kit import media

ROOT = Path(__file__).resolve().parent.parent
pretend = pytest.mark.skipif(sys.platform == "win32", reason="the pretend ffmpeg is a script with a first line that names its program")

# As ffmpeg 9.1 does: it goes on reporting its progress, with the same figures each time,
# and does not stop when it is asked to.
SCRIPT = """#!{python}
import signal, sys, time
if "-version" in sys.argv:
    print("ffmpeg version 9.1-pretend Copyright (c) the FFmpeg developers")
    sys.exit()
signal.signal(signal.SIGTERM, signal.SIG_IGN)
told, target = open(sys.argv[sys.argv.index("-progress") + 1], "a"), sys.argv[-1]
def say(frame, size, speed):
    print(f"frame={{frame}}\\ntotal_size={{size}}\\nout_time=00:00:0{{frame}}\\nspeed={{speed}}x\\nprogress=continue", file=told, flush=True)
{body}
"""
HANGS = """
if target != "-":
    open(target, "wb").write(b"0" * 48)
for n in range(100):
    say(0, 48, n)
    time.sleep(0.3)
"""
SLOW = """
for n in range(4):
    say(n, 48, 0.01)
    time.sleep(1.8)
open(target, "wb").write(b"whole")
print("measured", file=sys.stderr)
"""
FINISHING = """
say(9, 48, 1)
for n in range(4):
    open(target, "ab").write(b"0")
    time.sleep(1.8)
"""
NEVER_BEGINS = "time.sleep(30)"


@pytest.fixture
def an_ffmpeg(tmp_path, monkeypatch):
    def make(body: str):
        folder = tmp_path / "bin"
        folder.mkdir()
        program = folder / "ffmpeg"
        program.write_text(SCRIPT.format(python=sys.executable, body=body), encoding="utf-8")
        program.chmod(0o755)
        monkeypatch.setenv("PATH", str(folder), prepend=":")
        monkeypatch.setattr(media, "STUCK", 3)
    return make


@pretend
def test_an_ffmpeg_that_hangs_is_killed_and_its_file_removed(an_ffmpeg, tmp_path):
    an_ffmpeg(HANGS)
    target, began = tmp_path / "video.mp4", time.monotonic()
    with pytest.raises(media.MediaError) as stopped:
        media.ffmpeg("-i", "sermon.mp3", target)
    assert time.monotonic() - began < 15
    assert not target.exists()
    said = str(stopped.value)
    assert "got stuck" in said and "ffmpeg version 9.1-pretend." in said and "half-made file removed" in said


@pretend
def test_a_file_the_stuck_ffmpeg_had_not_touched_is_kept(an_ffmpeg, tmp_path):
    an_ffmpeg(NEVER_BEGINS)
    target = tmp_path / "video.mp4"
    target.write_bytes(b"last week's")
    with pytest.raises(media.MediaError, match="got stuck") as stopped:
        media.ffmpeg("-i", "sermon.mp3", target)
    assert target.read_bytes() == b"last week's" and "removed" not in str(stopped.value)


@pretend
@pytest.mark.parametrize("body", [SLOW, FINISHING])
def test_an_ffmpeg_that_is_only_slow_is_left_alone(an_ffmpeg, tmp_path, body):
    an_ffmpeg(body)  # each runs for more than twice as long as a stuck one is given
    target = tmp_path / "video.mp4"
    said = media.ffmpeg("-i", "sermon.mp3", target)
    assert target.exists() and (body != SLOW or said == "measured\n")


@pretend
@needs_ffmpeg
def test_a_step_whose_ffmpeg_hangs_fails_in_plain_words(church, an_ffmpeg, capsys, tmp_path, monkeypatch):
    sound = tmp_path / "2026-03-08.mp3"
    media.ffmpeg("-f", "lavfi", "-i", "sine=frequency=330:duration=3", "-c:a", "libmp3lame", sound)
    church.flow("level", 'title = "Level"\n[steps.take-in]\ntool = "take-in"\n[steps.level]\ntool = "level-audio"\nafter = ["take-in"]\n')
    church.kit("start", "level", "--file", sound, "--title", "T", capsys=capsys)
    an_ffmpeg(HANGS)
    monkeypatch.setattr(sys.modules["kit.media"], "STUCK", 3)  # the church's own copy of the kit
    code, said = church.kit("go", capsys=capsys)
    assert code == 1 and "ffmpeg got stuck" in said and "9.1-pretend" in said and "Traceback" not in said


def test_the_kit_runs_ffmpeg_in_one_place_and_never_asks_for_aac_without_its_coder():
    for folder in ("kit", "tools", "providers", "products"):
        for file in (ROOT / folder).rglob("*.py"):
            code = file.read_text(encoding="utf-8")
            if file != ROOT / "kit" / "media.py":
                assert 'need("ffmpeg")' not in code, f"{file} runs ffmpeg by itself; use media.run_ffmpeg"
            for asked in re.finditer(r'"-c:a", "aac"', code):
                assert code[asked.end():].startswith(", *media.AAC_CODER"), f"{file} asks for AAC without media.AAC_CODER"
