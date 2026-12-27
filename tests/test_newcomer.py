"""What somebody who had the kit and its guides alone found hard (0.9.0)."""

import os
import subprocess
import sys
from types import SimpleNamespace

import pytest

from kit import machine


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="threads are counted in /proc")
def test_the_programs_that_draw_open_no_thread_for_every_processor(tmp_path):
    (tmp_path / "a.typ").write_text("Hello")
    many = subprocess.run([sys.executable, "-c", "import kit, numpy, typst, sys; typst.compile(sys.argv[1], format='pdf'); "
                           "print(next(l.split()[1] for l in open('/proc/self/status') if l.startswith('Threads')))", str(tmp_path / "a.typ")],
                          capture_output=True, text=True, env={k: v for k, v in os.environ.items() if k not in ("RAYON_NUM_THREADS", "OPENBLAS_NUM_THREADS")}, check=True)
    assert int(many.stdout) <= 3


def test_a_thread_is_waited_for_and_its_lack_is_said_with_the_figures(monkeypatch, tmp_path):
    real, fails = machine.threading.Thread, [2]

    def starved(*args, **more):
        if fails[0]:
            fails[0] -= 1
            raise RuntimeError("can't start new thread")
        return real(*args, **more)

    monkeypatch.setattr(machine, "threading", SimpleNamespace(Thread=starved))
    monkeypatch.setattr(machine.time, "sleep", lambda s: None)
    assert machine.room_for_a_thread() and fails == [0]
    fails[0] = 10 ** 9
    assert not machine.room_for_a_thread(wait=0)
    monkeypatch.setattr(machine, "CGROUP", tmp_path)
    assert "no thread to spare. The kit" in machine.too_busy("It could not begin")
    (tmp_path / "pids.max").write_text("2048\n")
    (tmp_path / "pids.current").write_text("2047\n")
    assert "2047 of the 2048 threads" in machine.too_busy("It could not begin")
    (tmp_path / "pids.max").write_text("max\n")
    assert machine.crowded() == ""


@pytest.mark.parametrize("line, there", [
    ("This is AI-generated content for development testing.", True), ("This sermon is read by an AI voice.", True), ("What you hear was made with artificial intelligence.", True),
    ("He said that we are made by a Father who loves us.", False), ("The words are read by Ai's own king.", False), ("Many worry about AI today.", False)])
def test_a_recording_that_says_it_is_made_is_asked_about(church, line, there):
    from kit import records, sound

    record = {"id": "2027-01-03-x"}
    rows = [[0.0, 5.0, line], [400.0, 900.0, "The sermon."]]
    import unittest.mock as mock

    with mock.patch.object(records, "read_transcript", lambda r: {"segments": rows}):
        got = sound.says_it_is_made(record)
        assert bool(got) == there, got
        assert not sound.says_it_is_made({**record, "ai_content": False}) and not sound.says_it_is_made(None)
        rows[0], rows[1] = [0.0, 5.0, "Good morning."], [400.0, 405.0, line]
        rows.append([1000.0, 1500.0, "The end."])
        assert not sound.says_it_is_made(record)  # in the middle, it is what he speaks of
