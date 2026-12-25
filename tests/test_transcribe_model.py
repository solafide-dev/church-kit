"""The transcriber's model: fetched by faster-whisper's own download on the first run,
one file at a time, never asked of the network once it is here, and a refusal ends in
what to do, not a traceback. The network and the libraries are stood in for."""

from __future__ import annotations

import sys
import types

import pytest

from conftest import needs_ffmpeg, tool, tool_file
from test_tools import ffmpeg


class Hub:
    """Stand-ins for faster_whisper.utils, huggingface_hub and ctranslate2, recording
    every call that would reach the network."""

    def __init__(self, here: str | None = None, refuse: Exception | None = None):
        self.here, self.refuse, self.fetches, self.loaded = here, refuse, [], []

    def install(self, monkeypatch) -> None:
        hub = self

        def download_model(name, local_files_only=False, **_):
            assert local_files_only, "the tool looks on disk only; downloading is snapshot_download's"
            if name not in ("large-v3-turbo", "small"):
                raise ValueError(f"Invalid model size '{name}'")
            if hub.here is None:
                raise FileNotFoundError("not in the cache")
            return hub.here

        def snapshot_download(repo, allow_patterns=None, max_workers=8, **_):
            hub.fetches.append({"repo": repo, "patterns": allow_patterns, "workers": max_workers})
            if hub.refuse:
                raise hub.refuse
            hub.here = f"/cache/{repo}"
            return hub.here

        class WhisperModel:
            def __init__(self, path, **_):
                hub.loaded.append(path)

        utils = types.SimpleNamespace(download_model=download_model,
                                      _MODELS={"large-v3-turbo": "mobiuslabsgmbh/faster-whisper-large-v3-turbo"})
        fw = types.SimpleNamespace(utils=utils, WhisperModel=WhisperModel, BatchedInferencePipeline=lambda m: m)
        constants = types.SimpleNamespace(HF_HUB_DISABLE_XET=False)
        hf = types.SimpleNamespace(snapshot_download=snapshot_download, constants=constants)
        ct2 = types.SimpleNamespace(get_cuda_device_count=lambda: 0)
        for name, module in {"faster_whisper": fw, "faster_whisper.utils": utils, "huggingface_hub": hf,
                             "huggingface_hub.constants": constants, "ctranslate2": ct2}.items():
            monkeypatch.setitem(sys.modules, name, module)
        self.constants = constants


def test_a_model_already_here_is_loaded_from_disk_with_no_request(monkeypatch):
    whisper = tool_file("transcribe", "whisper")
    hub = Hub(here="/cache/turbo")
    hub.install(monkeypatch)
    pipeline, device = whisper.load_model("large-v3-turbo", "auto")
    assert hub.fetches == []
    assert hub.loaded == ["/cache/turbo"]  # a path, so faster-whisper asks the hub nothing
    assert device == "cpu"


def test_the_first_run_downloads_one_file_at_a_time_without_xet(monkeypatch, capsys):
    whisper = tool_file("transcribe", "whisper")
    hub = Hub()
    hub.install(monkeypatch)
    whisper.load_model("large-v3-turbo", "cpu")
    assert len(hub.fetches) == 1
    fetch = hub.fetches[0]
    assert fetch["repo"] == "mobiuslabsgmbh/faster-whisper-large-v3-turbo"
    assert fetch["workers"] == 1  # one file after another, not eight at once
    assert "model.bin" in fetch["patterns"] and "tokenizer.json" in fetch["patterns"]
    assert hub.constants.HF_HUB_DISABLE_XET is True  # Xet fetches one file in dozens of pieces
    assert hub.loaded == ["/cache/mobiuslabsgmbh/faster-whisper-large-v3-turbo"]
    said = capsys.readouterr().out
    assert "huggingface.co" in said and "about 1.6 GB" in said


def test_xet_is_off_before_huggingface_hub_is_imported():
    import os

    tool_file("transcribe", "whisper")
    assert os.environ.get("HF_HUB_DISABLE_XET") == "1"


def test_a_refused_download_says_what_to_do(monkeypatch):
    whisper = tool_file("transcribe", "whisper")
    hub = Hub(refuse=ConnectionError("Connection refused by the proxy\nmore detail"))
    hub.install(monkeypatch)
    with pytest.raises(SystemExit) as stop:
        whisper.load_model("large-v3-turbo", "cpu")
    said = str(stop.value)
    assert "could not be downloaded (Connection refused by the proxy)" in said
    assert "always allow huggingface.co and hf.co" in said
    assert "run the step again" in said
    assert "Traceback" not in said and "more detail" not in said


def test_an_unknown_model_is_named_plainly(monkeypatch):
    whisper = tool_file("transcribe", "whisper")
    Hub().install(monkeypatch)
    with pytest.raises(SystemExit, match="no Whisper model called 'huge'"):
        whisper.model_path("huge")


def test_the_setup_check_says_the_first_run_downloads_it_and_does_not_stop_a_run(church, monkeypatch):
    from kit import tools

    tool = tools.get("transcribe")
    code = tools.module(tool)
    monkeypatch.setattr(code, "model_here", lambda settings: False)
    monkeypatch.setattr(tools.importlib.util, "find_spec", lambda name: object())
    item = next(i for i in tools.setup_state(tool) if i["check"] == "tool:model_here")
    assert item["done"] is None and item["itself"]
    assert "downloads the model" in item["how"] and "huggingface.co and hf.co" in item["how"]
    tools._lacking.cache_clear()
    assert tools.lacking(tool) == []  # the run itself fetches it
    assert tools.ready(tool)
    monkeypatch.setattr(code, "model_here", lambda settings: True)
    item = next(i for i in tools.setup_state(tool) if i["check"] == "tool:model_here")
    assert item["done"] is True and not item["itself"]


def threads_given(monkeypatch, tmp_path, processors, files=None, affinity=None) -> int:
    """The threads the model is loaded with, on a machine made up of `processors`, the
    cgroup `files` and, where `affinity` is given, the processors the process may run on."""
    whisper = tool_file("transcribe", "whisper")
    Hub(here="/cache/turbo").install(monkeypatch)
    from kit import machine

    given = []
    monkeypatch.setattr(sys.modules["faster_whisper"], "WhisperModel", lambda path, **how: given.append(how["cpu_threads"]))
    monkeypatch.setattr(machine.os, "cpu_count", lambda: processors)
    if affinity is None:
        monkeypatch.delattr(machine.os, "sched_getaffinity", raising=False)
    else:
        monkeypatch.setattr(machine.os, "sched_getaffinity", lambda _: set(range(affinity)), raising=False)
    cgroup = tmp_path / "cgroup"
    for name, text in (files or {}).items():
        (cgroup / name).parent.mkdir(parents=True, exist_ok=True)
        (cgroup / name).write_text(text)
    monkeypatch.setattr(machine, "CGROUP", cgroup)
    whisper.load_model("large-v3-turbo", "cpu")
    return given[0]


@pytest.mark.parametrize("processors, threads", [(2, 2), (8, 8), (32, 16), (None, 4)])
def test_the_processor_is_given_a_thread_each_up_to_sixteen(monkeypatch, tmp_path, processors, threads):
    assert threads_given(monkeypatch, tmp_path, processors) == threads


V1 = ("cpu/cpu.cfs_quota_us", "cpu/cpu.cfs_period_us")


@pytest.mark.parametrize("files, threads", [
    ({"cpu.max": "200000 100000\n"}, 2),
    ({"cpu.max": "150000 100000\n"}, 2),  # rounded up
    ({"cpu.max": "50000 100000\n"}, 1),
    ({"cpu.max": "max 100000\n"}, 16),
    ({V1[0]: "200000\n", V1[1]: "100000\n"}, 2),
    ({V1[0]: "-1\n", V1[1]: "100000\n"}, 16),
    ({V1[0]: "200000\n"}, 16),
    ({"cpu.max": "nonsense\n"}, 16),
    ({"cpu.max": ""}, 16),
    ({"cpu.max": "200000 0\n"}, 16),
    ({"cpu.max/in-the-way": ""}, 16),  # cannot be read
])
def test_a_containers_quota_limits_the_threads(monkeypatch, tmp_path, files, threads):
    assert threads_given(monkeypatch, tmp_path, 64, files) == threads


@pytest.mark.parametrize("affinity, quota, threads", [(3, None, 3), (3, "200000 100000", 2), (3, "800000 100000", 3)])
def test_only_the_processors_it_may_run_on_are_counted(monkeypatch, tmp_path, affinity, quota, threads):
    files = {"cpu.max": quota} if quota else None
    assert threads_given(monkeypatch, tmp_path, 64, files, affinity) == threads


def test_auto_falls_back_to_the_processor_where_the_graphics_card_cannot_be_used(monkeypatch, capsys):
    """K8: the church's `device = "auto"` is the same on every machine. On one that reports
    a graphics card whose libraries are missing, the model is loaded on the processor."""
    whisper = tool_file("transcribe", "whisper")
    hub = Hub(here="/cache/turbo")
    hub.install(monkeypatch)
    monkeypatch.setattr(sys.modules["ctranslate2"], "get_cuda_device_count", lambda: 1)
    tried = []

    class Picky:
        def __init__(self, path, device, compute_type, cpu_threads):
            tried.append(device)
            if device == "cuda":
                raise RuntimeError("Library cublas64_12.dll is not found")

    monkeypatch.setattr(sys.modules["faster_whisper"], "WhisperModel", Picky)
    _, device = whisper.load_model("large-v3-turbo", "auto")
    assert tried == ["cuda", "cpu"] and device == "cpu" and "on the processor instead" in capsys.readouterr().out
    with pytest.raises(RuntimeError):
        whisper.load_model("large-v3-turbo", "cuda")  # asked for by name: said, not hidden


def asked(monkeypatch, cards: int, **how) -> list[tuple[str, dict]]:
    """How the model is asked to read a recording, on a machine with so many graphics cards."""
    whisper = tool_file("transcribe", "whisper")
    Hub(here="/cache/turbo").install(monkeypatch)
    monkeypatch.setattr(sys.modules["ctranslate2"], "get_cuda_device_count", lambda: cards)
    calls = []

    class Side:
        def __init__(self, model=None, **_):
            self.model = self if model is None else types.SimpleNamespace(get_prompt=None, transcribe=lambda audio, **k: (calls.append(("in order", k)), ([], None))[1])

        def transcribe(self, audio, **k):
            calls.append(("side by side", k))
            return [], None

    monkeypatch.setattr(sys.modules["faster_whisper"], "BatchedInferencePipeline", Side)
    reading = whisper.Reading(whisper.Whisper("large-v3-turbo", **how), [0.0] * 16000, "en", "Hakkore")
    assert list(reading.on(0.0, "The text before.")) == []
    return calls


def test_it_reads_in_order_with_the_text_before_and_side_by_side_only_where_a_card_is_asked_to(monkeypatch):
    for cards, how in ((0, {}), (0, {"batch_size": 8}), (1, {}), (1, {"batch_size": 1})):
        (way, given), = asked(monkeypatch, cards, **how)
        assert way == "in order" and given["condition_on_previous_text"] and given["initial_prompt"] == "The text before.", (cards, how)
        assert given["hotwords"] == "Hakkore"  # with every window, and not only the first
    (way, given), = asked(monkeypatch, 1, batch_size=8)
    assert way == "side by side" and given["batch_size"] == 8 and given["initial_prompt"] == "Hakkore"


def test_a_stretch_of_songs_is_heard_without_the_filter_that_looks_for_speech():
    whisper, asked = tool_file("transcribe", "whisper"), []
    model = types.SimpleNamespace(transcribe=lambda audio, **how: (asked.append(how) or [], None))
    reading = whisper.Reading(types.SimpleNamespace(batch_size=0, pipeline=types.SimpleNamespace(model=model)), [0.0] * 16000, "en", "")
    assert reading.unfiltered(0, 1) == [] and reading.alone(0, 1) == []
    assert [how["vad_filter"] for how in asked] == [False, True]


def test_whisper_is_given_the_words_before_and_not_their_time_marks():
    """Handed its own time marks, it came to write each word as a line between two of them, for
    the rest of the recording. With the library itself, so that a newer one that asks in
    another way is noticed here."""
    pytest.importorskip("faster_whisper")
    from faster_whisper import WhisperModel

    whisper = tool_file("transcribe", "whisper")
    model = WhisperModel.__new__(WhisperModel)
    model.max_length = 448
    marks = types.SimpleNamespace(timestamp_begin=50365, sot_prev=50362, sot_sequence=[50258], no_timestamps=50364)
    said = [50365, 1042, 50516, 50549, 492, 50600]
    assert 50516 in model.get_prompt(marks, said)
    whisper.words_only(model)
    assert model.get_prompt(marks, said, without_timestamps=False, prefix=None, hotwords=None) == [50362, 1042, 492, 50258]


def crumbs(words: list[str], start: float) -> list:
    """Each word as a line of its own, as Whisper writes them when it is stuck."""
    return [types.SimpleNamespace(start=start + i, end=start + i + 0.5, text=f" {w}", avg_logprob=-0.1, compression_ratio=1.0,
                                  words=[types.SimpleNamespace(start=start + i, end=start + i + 0.5, word=f" {w}", probability=0.9)])
            for i, w in enumerate(words)]


def whole(text: str, start: float):
    parts = crumbs(text.split(), start)
    return types.SimpleNamespace(start=start, end=parts[-1].end, text=f" {text}", avg_logprob=-0.1, compression_ratio=1.0,
                                 words=[w for p in parts for w in p.words])


@pytest.mark.parametrize("again", [False, True])
def test_a_whisper_stuck_in_lines_of_one_word_is_begun_afresh(again):
    """Once it is begun afresh, it reads on; and where that comes to the same it still gets to the end."""
    whisper = tool_file("transcribe", "whisper")
    asked = []

    def transcribe(audio, condition_on_previous_text, initial_prompt=None, **_):
        at = 100 - len(audio) / whisper.RATE if condition_on_previous_text else None
        asked.append((at, initial_prompt))
        if at is None:
            return [whole("read alone", 0.0)], None
        first = [whole("We have peace with God.", 0.0)] if at == 0 else []
        if at < 10 or again and at < 40:
            return first + crumbs([f"w{n}" for n in range(20)], 10.0 - at if at < 10 else 0.0), None
        return [whole("Let us pray.", 5.0)], None

    reading = whisper.Reading(types.SimpleNamespace(batch_size=0, pipeline=types.SimpleNamespace(model=types.SimpleNamespace(transcribe=transcribe))),
                              [0.0] * 100 * whisper.RATE, "en", "")
    said = "".join(line.text for line in reading.on(0.0, "")).strip()
    assert asked[1] == (10.0, "We have peace with God.")  # the text before, without the crumbs
    assert said == ("We have peace with God. read alone Let us pray." if again else "We have peace with God. Let us pray."), said


@pytest.mark.parametrize("lines", [
    [("One.", 0, 5), ("Two goes on over the end.", 595, 604), ("Three.", 606, 610), ("Four.", 1300, 1303)],
    [("One.", 0, 5), ("After a very long song.", 1900, 1903)],
    [("One.", 590, 597), ("Two.", 598.5, 599.9), ("Three.", 600.2, 602)],
])
def test_a_long_recording_is_read_in_parts_and_nothing_is_lost_or_said_twice_where_they_meet(lines):
    """Prepared all at once, an hour and a half takes 4 GB beside the model."""
    whisper = tool_file("transcribe", "whisper")
    length, asked = 2000, []

    def transcribe(audio, initial_prompt=None, **_):
        at = audio.start / whisper.RATE
        end = min(audio.stop / whisper.RATE, length)
        asked.append((at, end, initial_prompt))
        out = []
        for text, a, b in lines:
            if b > at and a < end:  # what is cut is heard as half of what it is
                heard = text if a >= at and b <= end else text.split()[0] if b > end else text.split()[-1]
                out.append(types.SimpleNamespace(start=max(a, at) - at, end=min(b, end) - at, text=f" {heard}", avg_logprob=-0.1, compression_ratio=1.0,
                                                 words=[types.SimpleNamespace(start=max(a, at) - at, end=min(b, end) - at, word=f" {heard}", probability=0.9)]))
        return out, None

    class Sound:  # says which part was asked for
        def __len__(self):
            return length * whisper.RATE

        def __getitem__(self, part):
            return slice(part.start, part.stop if part.stop is not None else len(self))

    reading = whisper.Reading(types.SimpleNamespace(batch_size=0, pipeline=types.SimpleNamespace(model=types.SimpleNamespace(transcribe=transcribe))), Sound(), "en", "")
    assert [(line.text.strip(), line.start) for line in reading.on(0.0, "")] == [(text, a) for text, a, _ in lines], asked
    assert all(end - at <= whisper.PART for at, end, _ in asked) and all(a[0] < b[0] for a, b in zip(asked, asked[1:]))
    assert asked[1][2] == "One." if lines[0][0] == "One." else True


@needs_ffmpeg
def test_of_two_channels_that_cancel_each_other_one_is_transcribed(church, monkeypatch, tmp_path):
    from kit import sound, unheard

    code = tool("transcribe")
    file, loud, told = tmp_path / "turned.wav", [], []
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=300:duration=5", "-af", "pan=stereo|c0=c0|c1=-1*c0", file)

    class Stop(Exception):
        pass

    def reading(copy, *_):
        loud.append(sound.loud(unheard.loudness(copy)))
        raise Stop

    monkeypatch.setattr(code, "_model", lambda _: types.SimpleNamespace(reading=reading))
    job = types.SimpleNamespace(settings={"language": "en"}, needs={"recording": {"file": str(file)}}, work=tmp_path, log=told.append)
    with pytest.raises(Stop):
        code.run(job)
    with pytest.raises(Stop):
        code.words_in(job.settings, file)
    assert len(loud) == 2 and min(loud) > -30, loud
    assert "cancel each other" in told[0] and "channel alone is transcribed" in told[1], told


def test_how_long_it_takes_is_said_by_the_processors_it_will_have(monkeypatch):
    code = tool("transcribe")
    job = types.SimpleNamespace(settings={"device": "cpu"})
    for processors, took in ((4, 39), (12, 22)):  # minutes for an hour of sound, as measured
        monkeypatch.setattr(code.machine, "threads", lambda most=False, n=processors: n)
        least, most = code.minutes_for_an_hour(job)
        assert least < took < most and most < 2 * took + 1, (processors, least, most)
