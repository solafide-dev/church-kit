"""Whisper, run on this machine with faster-whisper: the model, and how it is asked. What is
done with what it says, and would be with what any other program says, is in kit.hearing.

Uses a graphics card when CUDA is available (`uv sync --extra transcribe --extra gpu`),
otherwise the processor.
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path

from kit import invented, machine
from kit.hearing import Line, settle

# Hugging Face's newer downloader ("Xet") fetches a model in dozens of pieces at once,
# from several hosts. An agent whose machine asks its person to approve each network
# request then raises a card for every piece, and the cards never end. With it off, the
# model's few files come one at a time from huggingface.co and one download server.
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

# The files of a CTranslate2 model that faster-whisper reads (its own list).
MODEL_FILES = ["config.json", "preprocessor_config.json", "model.bin", "tokenizer.json", "vocabulary.*"]

GET_MODEL = ("faster-whisper downloads the model by itself the first time `transcribe` runs: let it. "
             "It comes one file at a time from huggingface.co and one Hugging Face download server "
             "(a name ending in hf.co): about 1.6 GB for the default, large-v3-turbo. On a machine "
             "that asks its person to approve network requests, ask them once to always allow "
             "huggingface.co and hf.co, then run the step again.")


SIZES = {"large-v3-turbo": "about 1.6 GB", "turbo": "about 1.6 GB", "large-v3": "about 3 GB", "large": "about 3 GB",
         "large-v2": "about 3 GB", "medium": "about 1.5 GB", "medium.en": "about 1.5 GB", "small": "about 0.5 GB",
         "small.en": "about 0.5 GB", "base": "about 150 MB", "base.en": "about 150 MB", "tiny": "about 75 MB", "tiny.en": "about 75 MB"}


def _repo(model_name: str) -> str:
    from faster_whisper.utils import _MODELS

    return model_name if "/" in model_name else _MODELS.get(model_name, model_name)


def model_path(model_name: str) -> str | None:
    """Where the model is on this machine, or None when it is not here yet. Makes no
    network request."""
    if Path(model_name).is_dir():
        return model_name
    from faster_whisper.utils import download_model

    try:
        return download_model(model_name, local_files_only=True)
    except ValueError:
        raise SystemExit(f"There is no Whisper model called {model_name!r}. Set `model` in config/transcribe.toml "
                         "to one faster-whisper knows, such as large-v3-turbo (`uv run kit tool transcribe`).")
    except Exception:  # not in the Hugging Face cache
        return None


def get_model(model_name: str) -> str:
    """Download the model, one file at a time, saying first what comes from where. Any
    failure ends with what to do, not a traceback."""
    import huggingface_hub
    from huggingface_hub import constants

    constants.HF_HUB_DISABLE_XET = True  # in case huggingface_hub was imported before the line above
    repo = _repo(model_name)
    machine.say(f"The Whisper model {model_name} is not on this machine yet. faster-whisper downloads it now, once, "
                f"from huggingface.co ({repo}), one file at a time: {SIZES.get(model_name, 'up to 3 GB')}.")
    try:
        return huggingface_hub.snapshot_download(repo, allow_patterns=MODEL_FILES, max_workers=1)
    except Exception as failure:
        said = str(failure).strip().splitlines()[0] if str(failure).strip() else type(failure).__name__
        raise SystemExit(f"The Whisper model could not be downloaded ({said}). {GET_MODEL} A download that "
                         "stopped part way carries on from where it stopped.") from None


def _add_cuda_dlls() -> None:
    """Make pip-installed cuBLAS/cuDNN DLLs loadable on Windows."""
    if os.name != "nt":
        return
    for pkg in ("nvidia.cublas", "nvidia.cudnn"):
        try:
            spec = importlib.util.find_spec(pkg)
        except ModuleNotFoundError:
            continue
        if not spec or not spec.submodule_search_locations:
            continue
        bin_dir = Path(list(spec.submodule_search_locations)[0]) / "bin"
        if bin_dir.is_dir():
            os.add_dll_directory(str(bin_dir))
            os.environ["PATH"] = f"{bin_dir}{os.pathsep}{os.environ['PATH']}"


def load_model(model_name: str, device: str):
    _add_cuda_dlls()
    import ctranslate2
    from faster_whisper import BatchedInferencePipeline, WhisperModel

    chosen = device
    if device == "auto":
        try:
            device = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        except Exception:  # no graphics card's libraries on this machine
            device = "cpu"
    compute_type = "float16" if device == "cuda" else "int8"
    path = model_path(model_name) or get_model(model_name)
    machine.say(f"loading {model_name} on {device} ({compute_type})")
    threads = machine.threads(most=True)  # faster-whisper uses 4 unless told
    try:
        model = WhisperModel(path, device=device, compute_type=compute_type, cpu_threads=threads)  # from disk: no requests
    except Exception as failed:
        if chosen != "auto" or device == "cpu":
            raise
        # "auto" is the church's setting on every machine: one whose graphics card cannot
        # be used (its libraries are missing) works on the processor instead.
        machine.say(f"the graphics card could not be used ({str(failed)[:160]}); loading on the processor instead")
        device, compute_type = "cpu", "int8"
        model = WhisperModel(path, device=device, compute_type=compute_type, cpu_threads=threads)
    return BatchedInferencePipeline(model), device


OPENING = "Good morning, everyone. Let's begin."  # punctuated text to read on from, when nothing comes before
PART = 600.0  # seconds read at a time: an hour and a half prepared at once takes 4 GB beside the model
CRUMBS = 12  # lines one after another of a word or two each, after which it is taken to be stuck in that form
RATE = 16000  # samples in a second, as Whisper takes them


def words_only(model) -> None:
    """Give each window the text before it without its time marks. Whisper is otherwise handed
    back all it wrote, marks and all, and over a long recording it copies their form sooner or
    later: each word a line of its own between two marks. That is slow, leaves less room for
    the words, and has each of them judged as a line."""
    whole = model.get_prompt

    def get_prompt(tokenizer, previous_tokens, *more, **named):
        return whole(tokenizer, [t for t in previous_tokens if t < tokenizer.timestamp_begin], *more, **named)

    model.get_prompt = get_prompt


class Whisper:
    """The model, loaded. On a graphics card a church can have it read `batch_size` stretches at
    once, each with nothing before it: several times as quick there, for the lines it loses where
    two stretches meet. On a processor that gains no time, so there it is always in order."""

    def __init__(self, model: str, device: str = "auto", batch_size: int | None = None):
        self.model = model
        self.pipeline, self.device = load_model(model, device)
        words_only(self.pipeline.model)
        self.batch_size = batch_size if batch_size and batch_size > 1 and self.device == "cuda" else 0

    def reading(self, recording, language: str = "en", hint: str = "") -> "Reading":
        """An audio or a video file, open to be heard (kit.hearing.Reading)."""
        from faster_whisper.audio import decode_audio

        return Reading(self, decode_audio(str(recording)), language, hint)


class Reading:
    def __init__(self, whisper: Whisper, audio, language: str, hint: str):
        self.whisper, self.audio, self.language, self.hint = whisper, audio, language, hint
        self.length = len(audio) / RATE

    def _part(self, start: float, end: float | None = None):
        return self.audio[max(int(start * RATE), 0): None if end is None else int(end * RATE)]

    def _lines(self, segments, shift: float):
        for s in segments:
            got = s.words or []
            yield Line(s.start + shift, s.end + shift, s.text, [settle((w.start + shift, w.end + shift, w.word)) for w in got],
                       invented.unsure(s.avg_logprob, [w.probability for w in got], s.compression_ratio))

    def on(self, start: float, before: str):
        if self.whisper.batch_size:
            segments, _ = self.whisper.pipeline.transcribe(
                self._part(start), language=self.language, vad_filter=True, word_timestamps=True,
                batch_size=self.whisper.batch_size, initial_prompt=self.hint or None,
            )
            yield from self._lines(segments, start)
            return
        stuck_at, text = None, before.split()
        while start < self.length:
            end = start + PART
            held: list = []  # what is not given out yet: the last line, which the end of the part may cut, or crumbs
            for line in self._in_order(start, end, " ".join(text[-50:])):
                if held and not (len(line.words) <= 2 and all(len(each.words) <= 2 for each in held)):
                    text += [w for each in held for w in each.text.split()]
                    yield from held
                    held = []
                held.append(line)
                if len(held) == CRUMBS:
                    break
            if len(held) == CRUMBS:
                # Stuck in the form of what it wrote: read on from there afresh. Where that comes to
                # the same, half a minute is read with nothing before it, and it goes on after that.
                start = held[0].start
                if stuck_at is not None and start < stuck_at + 1:
                    yield from self.alone(start, start + 30)
                    start, text = start + 30, []
                stuck_at = start
                continue
            cut = end < self.length and held and held[-1].end > end - 2 and held[-1].start > start + 1
            again = held.pop() if cut else None  # said across the end of the part: read whole with the next
            text += [w for each in held for w in each.text.split()]
            yield from held
            start = again.start if again else max(end - 5, held[-1].end if held else 0) if end < self.length else end

    def _in_order(self, start: float, end: float, before: str):
        """The hint is said again with each window, since what is given once is soon pushed out
        by the text that comes after it."""
        segments, _ = self.whisper.pipeline.model.transcribe(
            self._part(start, end), language=self.language, vad_filter=True, word_timestamps=True, condition_on_previous_text=True,
            initial_prompt=before or None, hotwords=self.hint or None,
        )
        return self._lines(segments, start)

    def alone(self, start: float, end: float) -> list:
        """Without the hint and one window at a time, the way that drops least."""
        segments, _ = self.whisper.pipeline.model.transcribe(
            self._part(start, end), language=self.language, vad_filter=True, word_timestamps=True, condition_on_previous_text=False,
        )
        return list(self._lines(segments, start))

    def unfiltered(self, start: float, end: float) -> list:
        """Without the filter that looks for speech first: it finds none in what is said between
        songs or over music, not even where Whisper hears every word."""
        segments, _ = self.whisper.pipeline.model.transcribe(
            self._part(start, end), language=self.language, vad_filter=False, word_timestamps=True, condition_on_previous_text=False,
        )
        return list(self._lines(segments, start))

    def again(self, start: float, end: float, before: str) -> list[str]:
        segments, _ = self.whisper.pipeline.model.transcribe(
            self._part(start - 0.5, end + 0.5), language=self.language, initial_prompt=before or self.hint or OPENING,
            condition_on_previous_text=True, vad_filter=True, without_timestamps=True,
        )
        return [token for s in segments for token in s.text.split()]
