"""Whisper, run on this machine with faster-whisper.

Uses a graphics card when CUDA is available (`uv sync --extra transcribe --extra gpu`),
otherwise the processor.
"""

from __future__ import annotations

import difflib
import importlib.util
import os
from pathlib import Path

from kit import invented, machine, punctuation, unheard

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


PAUSE = 30.0  # seconds between two words that end a segment, sentence or not: a song, and not a preacher's pause
SILENCE = 1.5  # seconds after a full stop that end a segment, however short: an "Amen." and the next speaker are two
QUIET = 1.0  # seconds with no sound that no word is said in
OPENING = "Good morning, everyone. Let's begin."  # punctuated text to read on from, when nothing comes before


def sentences(words: list[tuple[float, float, str]], max_chars: int = 400) -> list[list]:
    """Regroup word timings into sentence-sized segments: [start, end, text]. A silence of
    `SILENCE` seconds after a full stop ends one, so that a sermon can end at its "Amen." and
    not after the thanks of whoever speaks next. A pause inside a sentence does not, however
    a preacher pauses: a cut there goes by the times of the words. Only `PAUSE` seconds do, so
    that a word said before a long song and the words after it are not one sentence."""
    rows: list[list] = []
    current: list[tuple[float, float, str]] = []

    def flush() -> None:
        text = "".join(w[2] for w in current).strip()
        if text:
            rows.append([round(current[0][0], 2), round(current[-1][1], 2), text])
        current.clear()

    for i, word in enumerate(words):
        if current and word[0] - current[-1][1] > PAUSE:
            flush()
        current.append(word)
        token = word[2].strip()
        length = sum(len(w[2]) for w in current)
        nxt = words[i + 1][2].strip() if i + 1 < len(words) else ""
        ends_sentence = token.endswith((".", "?", "!", '."', '?"', '!"')) and not token.endswith("...")
        # Don't split on abbreviations/initials like "Dr." or "v." followed by lowercase.
        silence = words[i + 1][0] - word[1] if i + 1 < len(words) else 0
        if (ends_sentence and (length >= 40 or silence >= SILENCE) and (not nxt or not nxt[0].islower())) or (
            length >= max_chars and token.endswith((",", ";", ":", "..."))
        ) or length >= max_chars * 2:
            flush()
    if current:
        flush()
    return rows


def silences(heard: list[bool]) -> list[tuple[float, float]]:
    """Each stretch of `QUIET` seconds or more with no sound: (start, end)."""
    out, i = [], 0
    while i < len(heard):
        j = i
        while j < len(heard) and heard[j] == heard[i]:
            j += 1
        if not heard[i] and (j - i) * unheard.HOP >= QUIET:
            out.append((round(i * unheard.HOP, 2), round(j * unheard.HOP, 2)))
        i = j
    return out


def place(words: list[tuple[float, float, str]], heard: list[bool]) -> list[tuple[float, float, str]]:
    """Whisper times the words on either side of a silence badly: it ends the last one
    early, or stretches it, and begins the next one in the silence, seconds before it is
    said. The silence is measured (`heard`, a tenth of a second at a time), so no word is
    left in it. One that begins in it, or a moment before it and runs on into it, goes after it when there is sound there with no word,
    and before it otherwise. The last word before it ends where the sound does. A little of
    the silence is left on each side, since a word begins and ends more softly than it is said."""
    words = [(float(w[0]), float(w[1]), w[2]) for w in words]
    for a, b in ((a + 0.2, b - 0.2) for a, b in silences(heard)):
        late = [k for k, (start, end, _) in enumerate(words) if a <= start < b or a - 0.45 <= start < a and end > a + 0.3]
        following = next((w[0] for w in words if w[0] >= b), len(heard) * unheard.HOP)
        room = following - b - 0.2  # sound after it with no word
        if late and words[late[-1]][1] <= b + 0.3 and room >= 0.05 * len(late):
            each = min((following - b) / len(late), 0.5)
            for n, k in enumerate(late):
                words[k] = (b + n * each, b + (n + 1) * each, words[k][2])
        for k, (start, end, text) in enumerate(words):
            if start < b < end and end - b > a - start:  # said after it
                words[k] = (b if start < b - 0.5 else start, end, text)
            elif start < b and end > a:
                words[k] = (min(start, a), a, text)
        before = [k for k, w in enumerate(words) if w[0] < a]
        if before and a - 0.8 <= words[before[-1]][1] < a:
            words[before[-1]] = (words[before[-1]][0], a, words[before[-1]][2])
    return [(round(start, 2), round(end, 2), text) for start, end, text in words]


def settle(word: tuple[float, float, str]) -> tuple[float, float, str]:
    """Whisper sometimes stretches a word back over speech it dropped. The word was said
    at the end of that stretch, so it is moved there."""
    start, end, text = word
    return (max(start, end - unheard.PER_WORD - 0.5), end, text)


class Whisper:
    def __init__(self, model: str, device: str = "auto", batch_size: int | None = None):
        self.model = model
        self.pipeline, self.device = load_model(model, device)
        self.batch_size = batch_size or (8 if self.device == "cuda" else 4)
        self.words: list = []  # each word of the last transcription, with its times
        self.invented: list[list] = []  # lines left out as made up, in this transcription

    def _heard(self, segments, shift: float = 0.0) -> list:
        """The words of the segments Whisper is sure enough of; each line it is unsure of
        (kit.invented) is noted in `invented` and left out."""
        words = []
        for s in segments:
            got = s.words or []
            if invented.unsure(s.avg_logprob, [w.probability for w in got], s.compression_ratio):
                if s.text.strip():
                    self.invented.append([round(s.start + shift, 2), round(s.end + shift, 2), s.text.strip()])
                continue
            words.extend(settle((w.start + shift, w.end + shift, w.word)) for w in got)
        return words

    def _words(self, audio, prompt: str, language: str) -> tuple[list, float]:
        segments, info = self.pipeline.transcribe(
            audio,
            language=language,
            batch_size=self.batch_size,
            initial_prompt=prompt or None,
            vad_filter=True,
            word_timestamps=True,
        )
        return self._heard(segments), info.duration

    def _again(self, audio, language: str, start: float) -> list:
        """One stretch transcribed again on its own, without the hint and one window at a
        time, the way that drops least."""
        try:
            segments, _ = self.pipeline.model.transcribe(
                audio, language=language, vad_filter=True, word_timestamps=True, condition_on_previous_text=False,
            )
            return self._heard(segments, start)
        except RuntimeError:  # nothing the voice-activity filter takes for speech
            return []

    def _reread(self, audio, language: str, start: float, end: float, before: str) -> list[str]:
        """A run of words with no sentence end, read again one window at a time, going on
        from the punctuated text before it. Only its words come back; their times are
        not needed."""
        cut = audio[max(int((start - 0.5) * 16000), 0): int((end + 0.5) * 16000)]
        try:
            segments, _ = self.pipeline.model.transcribe(
                cut, language=language, initial_prompt=before or OPENING, condition_on_previous_text=True,
                vad_filter=True, without_timestamps=True,
            )
            return [token for s in segments for token in s.text.split()]
        except RuntimeError:  # nothing the voice-activity filter takes for speech
            return []

    def transcribe(self, recording, prompt: str = "", language: str = "en", heard: list[bool] | None = None) -> dict:
        """{"duration": seconds, "segments": [[start, end, text], ...], "filled": [[start,
        end], ...], "unheard": [[start, end, seconds of sound], ...]}, each segment about a
        sentence long. `recording` is an audio or a video file.

        Whisper works through the recording a stretch of up to 30 seconds at a time and
        sometimes stops a stretch's text early. With `heard` (which tenths of a second
        have sound, from kit.unheard), every stretch of sound that has no words is
        transcribed again on its own and put in its place ("filled"). What still has no
        words after that is "unheard": music, or noise, or speech Whisper cannot make out.

        The batched first pass reads each stretch with nothing before it, and on some
        recordings writes a minute of speech with no full stop. Each run of
        `punctuation.AGAIN` words or more with no sentence end is read again, going on
        from the text before it, and its punctuation and capitals are taken onto the
        words of the first pass ("punctuated" says how long a run it looked for).

        In a stretch of music, noise or a pause, Whisper sometimes writes a line it was
        trained on ("We'll be right back."), and is unsure of it. Each line it is unsure
        of is left out, and noted in "invented" with its times (kit.invented)."""
        from faster_whisper.audio import decode_audio

        audio = decode_audio(str(recording))
        self.invented = []
        words, duration = self._words(audio, prompt, language)
        filled: list = []
        left: list = []
        if heard is not None:
            words, filled, left = fill(words, heard, lambda start, end: self._again(audio[int(start * 16000): int(end * 16000)], language, start))
        words, _read = punctuate(words, lambda start, end, before: self._reread(audio, language, start, end, before or prompt))
        words = self.words = place(words, heard or [])
        out = {"duration": round(duration, 2), "segments": sentences(words), "filled": filled, "unheard": left,
               "punctuated": punctuation.AGAIN, "invented": sorted(self.invented)}
        if heard is not None:
            out["refill"] = unheard.REFILL  # how short a stretch without words it looked for
        return out


    def words_in(self, part, language: str = "en", heard: list[bool] | None = None) -> list:
        """The words of a few seconds of sound, with their times."""
        from faster_whisper.audio import decode_audio

        return place(self._again(decode_audio(str(part)), language, 0.0), heard or [])


def fill(words: list, heard: list[bool], again) -> tuple[list, list, list]:
    """Transcribe again each stretch with sound and no words, and put what comes back in
    its place. `again(start, end)` gives the words for one stretch, timed from the start
    of the recording. Returns the words, the stretches filled, and what still has no words."""
    filled: list[list[float]] = []
    tried: list[tuple[float, float]] = []
    for _ in range(2):  # a second round for what the first one shows up
        todo = [g for g in unheard.find(words, heard, longest=unheard.REFILL)
                if not any(a <= g[0] + 0.5 and g[1] - 0.5 <= b for a, b in tried)]
        if not todo:
            break
        for start, end, _seconds in todo:
            tried.append((start, end))
            new = again(start, end)
            if new:
                words = [w for w in words if not start <= w[0] < end] + new
                # what was filled is where the new words are, not the whole stretch: a
                # word said between songs is not the whole of the singing
                filled.append([round(max(start, min(w[0] for w in new)), 2), round(min(end, max(w[1] for w in new)), 2)])
        words = sorted(words, key=lambda w: w[0])
    return words, filled, unheard.find(words, heard)


def punctuate(words: list, reread) -> tuple[list, int]:
    """Read again each run of `punctuation.AGAIN` words or more with no sentence end, and
    take the punctuation and capitals of that reading onto the words it shares with the
    first pass. A word the second reading leaves out or hears otherwise stays as it was,
    so no word is lost and none is changed but for its punctuation and capitals.
    `reread(start, end, before)` gives the words for one stretch, read on from `before`.
    Returns the words and how many runs were read again."""
    words = list(words)
    read = 0
    for first, last in punctuation.runs([w[2].strip() for w in words], punctuation.AGAIN):
        before = "".join(w[2] for w in words[max(first - 50, 0):first]).strip()
        new = reread(words[first][0], words[last - 1][1], before)
        if not new:
            continue
        read += 1
        old = [punctuation.plain(w[2]) for w in words[first:last]]
        matcher = difflib.SequenceMatcher(None, old, [punctuation.plain(t) for t in new], autojunk=False)
        for tag, i1, i2, j1, _j2 in matcher.get_opcodes():
            if tag != "equal":
                continue
            for k in range(i2 - i1):
                start, end, text = words[first + i1 + k]
                words[first + i1 + k] = (start, end, text[: len(text) - len(text.lstrip())] + new[j1 + k])
    return words, read
