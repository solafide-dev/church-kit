"""Time a clip's words: its sound cut out and evened, and its words heard again by themselves."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from kit import clip_words, clips, history, media, records, sound, tools
from kit.text import clock

AROUND = 2.5  # seconds before and after the stretch that are looked at for the quiet beside its ends
BEFORE, AFTER = 0.15, 0.30  # seconds of quiet kept before the first word and after the last
RUNS_ON = 0.08  # with less quiet than this beside an end, he runs straight on
STILL_IT = 0.5  # how alike the words there now must be to the ones it was chosen for, to be the same piece corrected


def model_here(values) -> bool:
    tool = tools.get("transcribe")
    return bool(tools.module(tool).model_here(tools.settings_for(tool)))


def where(job, sermon: dict) -> dict:
    """The clip's stretch in the sermon as it is now."""
    clip, stretch = job.record, job.needs["stretch"]
    held = clips.under(clip, sermon)
    if held["state"] == "gone":
        raise SystemExit(f"{sermon['id']} has no transcript, so it cannot be told what is said in this clip.")
    if held["state"] == "moved":
        job.log(f"the sermon's times have changed since this clip was begun. The same words are now at {clock(held['to']['start'])}, and the clip is moved there")
        return {**held["to"], "said": stretch["said"]}
    if held["state"] == "changed" and clip_words.alike(_plain(stretch["said"]), _plain(held["now"])) < STILL_IT:
        raise SystemExit(f"{clips.told(clip)[:1].upper()}{clips.told(clip)[1:]}")
    if held["state"] == "changed":
        job.tell(f"the sermon's transcript was corrected in this clip since it was begun. It has now: \"{clips.ends(held['now'])}\"")
    if not held["now"]:
        raise SystemExit("The transcript has no words in this stretch.")
    # Its words as it was begun with them: its ends may since have been moved into the quiet beside the next sentence.
    return {"start": stretch["start"], "end": stretch["end"], "said": stretch["said"] if held["state"] == "same" and stretch.get("said") else held["now"]}


def _plain(text: str) -> list[str]:
    return clip_words.tokens([[0, 0, w] for w in text.split()])


def one_channel(file: Path, folder: Path) -> str:
    """ffmpeg's filter for a recording with nothing in one of its channels, or whose two cancel
    each other: the good one for both. "" for any other."""
    from kit import unheard

    each = sound.channels(file)
    if len(each) != 2 or max(each) == float("-inf"):
        return ""
    if max(each) - min(each) >= sound.EMPTY or sound.cancelling(each, unheard.loudness(file)):
        return f"pan=stereo|c0=c{each.index(max(each))}|c1=c{each.index(max(each))}"
    return ""


def _ends(words: list, silences: list, said: str, begin: float, end: float) -> tuple[int, int]:
    """Which of the words heard are the clip's first and last: those the transcript begins and
    ends with, near where it said; else the first and last inside the two times."""
    heard, wanted = [clip_words.plain(w[2]) for w in words], _plain(said)
    middle = [n for n, w in enumerate(words) if begin <= (w[0] + w[1]) / 2 <= end]
    if not middle:
        raise SystemExit("No words were heard in this stretch of the sound. If the transcript was made from another recording than the one that is here, "
                         "the two do not belong together.")
    def near(run: list[str], at: float, which: int) -> int | None:
        found = [n for n in range(len(heard) - len(run) + 1) if heard[n:n + len(run)] == run]
        found = [n for n in found if abs(words[n + which][0] - at) < 4]
        return min(found, key=lambda n: abs(words[n + which][0] - at)) + which if found else None

    size = min(3, len(wanted))
    first = next((f for k in range(size, 0, -1) if (f := near(wanted[:k], begin, 0)) is not None), middle[0])
    last = next((f for k in range(size, 0, -1) if (f := near(wanted[-k:], end, k - 1)) is not None), middle[-1])
    return (first, last) if first <= last else (middle[0], middle[-1])


def as_timed(job, sermon: dict, stretch: dict) -> dict | None:
    """The clip as it was timed before, when only its words were put right since: the same ends, the same sound and the
    same times, with the transcript's words as they are now beside what was heard. A word that is new gets its time among
    the others when the words are put in lines. None where it has to be heard: it never was, its ends are others now, the
    recording is another, or somebody asked for this step by name."""
    if job.by_name or not job.in_flow:
        return None
    clip, given = job.record, job.needs["stretch"]
    heard, there = records.file_of(clip, "heard"), records.file_of(clip, "sound")
    mark = clips.recording_mark(sermon)
    if heard is None or there is None or (stretch["start"], stretch["end"]) != (given["start"], given["end"]) or given.get("of") and mark and given["of"] != mark:
        return None
    was = json.loads(Path(heard).read_text(encoding="utf-8"))
    if "stretch" in was:
        same = was["stretch"] == [given["start"], given["end"]]
    else:  # timed before 0.10.1, which did not write it down: nobody gave other ends since it was timed, whoever gave them before, and the sound is as long as they say
        same = history.source(clip, "stretch").get("at", "") <= records.source_of(clip, "sound").get("at", "") and abs(media.probe(Path(there))["duration"] - (given["end"] - given["start"])) < 0.02
    if not same or not was["words"] or clip_words.alike(clip_words.tokens(was["words"]), _plain(stretch["said"])) < STILL_IT:
        return None
    words, differ = clip_words.beside(was["words"], stretch["said"])
    new = job.folder / "heard.json"
    new.write_text(json.dumps({**was, "words": words, "differ": differ, "transcript": stretch["said"], "stretch": [given["start"], given["end"]]}, ensure_ascii=False), encoding="utf-8", newline="\n")
    job.log(f"only its words were put right, so it stays where it is, with its sound and the times it has. To have it heard again: uv run kit do {records.ref(clip)} {job.step} --again")
    return {"stretch": {"start": given["start"], "end": given["end"], "said": stretch["said"], **({"of": mark} if mark else {})}, "sound": {"file": str(there)}, "heard": {"file": str(new)}}


def run(job) -> dict:
    sermon = clips.sermon_of(job.record)
    if sermon is None:
        raise SystemExit(f"The clip's sermon, {job.record.get('sermon')}, is not there.")
    stretch = where(job, sermon)
    said = stretch["said"]
    if kept := as_timed(job, sermon, stretch):
        return kept
    file, shift = clips.source(sermon, "audio", job.log)
    length = media.probe(file)["duration"]
    a = max(stretch["start"] + shift - AROUND, 0.0)
    b = min(stretch["end"] + shift + AROUND, length)
    if b - a < 1:
        raise SystemExit(f"{file.name} is {clock(length)} long, and this clip is at {clock(stretch['start'] + shift)}. It is not the recording the transcript was made from.")
    transcribe = tools.get("transcribe")
    settings = tools.settings_for(transcribe)
    with tempfile.TemporaryDirectory(dir=job.folder) as folder:
        around = Path(folder) / "around.wav"
        media.ffmpeg("-ss", f"{a:.3f}", "-i", file, "-t", f"{b - a:.3f}", "-vn", "-ar", "48000", "-c:a", "pcm_s16le", around)
        pan = one_channel(around, Path(folder))
        mono = Path(folder) / "mono.wav"
        # For hearing: one channel, and brought to a usual loudness when it is very quiet.
        gain = clip_words.levels(around)
        louder = max(0.0, -18.0 - sorted(gain)[int(len(gain) * 0.95)]) if gain else 0.0
        media.ffmpeg("-i", around, "-af", ",".join(filter(None, [pan, f"volume={louder:.1f}dB" if louder > 12 else ""])) or "anull", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", mono)
        silences = clip_words.quiet(clip_words.levels(mono))
        alone = tools.module(transcribe).open_for(settings, mono)
        rough = clip_words.out_of_the_quiet(alone(0.0, b - a), silences)
        first, last = _ends(rough, silences, said, stretch["start"] + shift - a, stretch["end"] + shift - a)
        low = _open(rough, first, silences, b - a)
        high, on = _shut(rough, last, silences, b - a)
        if on:
            job.tell(f"he runs straight on after this clip's last word, \"{rough[last][2]}\", with no breath between. Listen to how it ends")
        # The piece by itself, and each stretch of speech in it by itself.
        piece = Path(folder) / "piece.wav"
        media.ffmpeg("-ss", f"{low:.3f}", "-i", mono, "-t", f"{high - low:.3f}", "-c:a", "pcm_s16le", piece)
        size = round(high - low, 2)
        whole = [[max(w[0] - low, 0.0), w[1] - low, w[2]] for w in rough if low <= (w[0] + w[1]) / 2 < high]
        inside = clip_words.quiet(clip_words.levels(piece))
        words = clip_words.out_of_the_quiet(clip_words.hear(tools.module(transcribe).open_for(settings, piece), inside, size, said, whole), inside)
        words = [w for w in words if w[0] < size - 0.02]
        words[-1:] = [[words[-1][0], min(words[-1][1], size), words[-1][2]]] if words else []
        if not words or clip_words.alike(clip_words.tokens(words), _plain(said)) < STILL_IT:
            raise SystemExit(f"What is heard in this stretch is not what the transcript has there. Heard: \"{clips.ends(' '.join(w[2] for w in words))}\". The transcript: "
                             f"\"{clips.ends(said)}\". The recording here is not the one the transcript was made from, or its times have shifted.")
        out = job.folder / "sound.wav"
        _even(around, low, size, pan, float(job.settings["loudness"]), out)
    words, differ = clip_words.beside(words, said)
    now = {"start": round(a + low - shift, 2), "end": round(a + low - shift + size, 2)}
    heard = job.folder / "heard.json"
    heard.write_text(json.dumps({"words": words, "quiet": [list(s) for s in inside], "differ": differ, "transcript": said, "stretch": [now["start"], now["end"]]}, ensure_ascii=False), encoding="utf-8", newline="\n")
    job.log(f"{len(words)} words in {size:.1f} seconds, from {clock(now['start'])}. " + (f"In {len(differ)} place{'s' if len(differ) != 1 else ''} what was heard differs from the transcript" if differ
            else "What was heard is what the transcript has"))
    mark = clips.recording_mark(sermon)
    return {"stretch": {**now, "said": said, **({"of": mark} if mark else {})}, "sound": {"file": str(out)}, "heard": {"file": str(heard)}}


def _open(words: list, first: int, silences: list, length: float) -> float:
    """Where the clip begins: a little before its first word, in the quiet that is there."""
    begins, before = words[first][0], words[first - 1][1] if first else 0.0
    gap = next((s for s in reversed(silences) if s[0] < begins and s[1] >= begins - 0.25 and s[1] <= begins + 0.1), None)
    if gap:
        return round(max(gap[0] + 0.02, gap[1] - BEFORE), 2)
    return round(max(before, begins - 0.06, 0.0), 2)


def _shut(words: list, last: int, silences: list, length: float) -> tuple[float, bool]:
    """Where it ends: in the quiet after its last word; and whether there is none."""
    ends, after = words[last][1], words[last + 1][0] if last + 1 < len(words) else length
    gap = next((s for s in silences if s[1] > ends and s[0] <= after + 0.05 and s[0] >= words[last][0]), None)
    if gap and gap[1] - gap[0] >= RUNS_ON:
        return round(min(gap[0] + AFTER, gap[1] - 0.02, length), 2), False
    return round(min(max(ends, words[last][0] + 0.1), after, length), 2), last + 1 < len(words)


def _even(source: Path, start: float, length: float, pan: str, aim: float, out: Path) -> None:
    """The clip's own sound: its loudness brought to where the church has it, a breath of a fade at
    each end, and exactly as long as the stretch."""
    import re

    cut = ["-ss", f"{start:.3f}", "-i", source, "-t", f"{length:.3f}"]
    norm = f"loudnorm=I={aim}:TP=-1.5:LRA=11"
    first = media.ffmpeg(*cut, "-af", ",".join(filter(None, [pan, f"{norm}:print_format=json"])), "-f", "null", "-")
    found = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", first)
    known = json.loads(found[-1]) if found else {}
    if known and "inf" not in known["input_i"]:
        norm += (f":measured_I={known['input_i']}:measured_TP={known['input_tp']}:measured_LRA={known['input_lra']}:measured_thresh={known['input_thresh']}"
                 f":offset={known['target_offset']}:linear=true")
    samples = round(length * 48000)
    fades = f"afade=t=in:d=0.03,afade=t=out:st={max(length - 0.1, 0):.3f}:d=0.1"
    media.ffmpeg(*cut, "-af", ",".join(filter(None, [pan, norm, "aresample=48000", fades, f"apad=whole_len={samples}", f"atrim=end_sample={samples}"])),
                 "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", out)


def minutes_for_an_hour(job) -> None:
    """Said here by itself, since it goes by the clip and not by the recording's length."""
    from kit import machine

    each = 5 if machine.processors() <= 4 else 2
    job.log(f"this step may take about {each} minutes. It prints little while it works. Do not stop it.")
