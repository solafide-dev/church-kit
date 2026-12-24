"""The transcriber's model: fetched by faster-whisper's own download on the first run,
one file at a time, never asked of the network once it is here, and a refusal ends in
what to do, not a traceback. The network and the libraries are stood in for."""

from __future__ import annotations

import sys
import types

import pytest

from conftest import tool_file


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


@pytest.mark.parametrize("processors, threads", [(2, 2), (8, 8), (32, 16), (None, 4)])
def test_the_processor_is_given_a_thread_each_up_to_sixteen(monkeypatch, processors, threads):
    whisper = tool_file("transcribe", "whisper")
    Hub(here="/cache/turbo").install(monkeypatch)
    given = []
    monkeypatch.setattr(sys.modules["faster_whisper"], "WhisperModel", lambda path, **how: given.append(how["cpu_threads"]))
    monkeypatch.setattr(whisper.os, "cpu_count", lambda: processors)
    whisper.load_model("large-v3-turbo", "cpu")
    assert given == [threads]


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
