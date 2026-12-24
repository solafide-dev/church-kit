"""Trim a recording to the sermon and move every time that was measured on the longer one."""

from __future__ import annotations

from pathlib import Path

from kit import edges, media, records


STRETCHES = ("filled", "unheard", "invented")  # stretches measured on the longer recording


def shifted(transcript: dict, start: float, end: float, words: list | None = None) -> dict:
    """What is said inside [start, end), with its times counted from start. A sentence that
    either end falls inside is divided there, by the times of its words."""
    kept = [[round(max(s[0] - start, 0), 2), round(min(s[1], end) - start, 2), s[2]]
            for s in edges.divided(transcript["segments"], start, end, words or [])[1]]
    out = {"model": transcript["model"], "duration": round(end - start, 2), "segments": kept}
    for key in STRETCHES:
        if key in transcript:
            out[key] = [[round(max(s[0] - start, 0), 1), round(min(s[1], end) - start, 1), *s[2:]]
                        for s in transcript[key] if s[1] > start and s[0] < end]
    for key in ("refill", "measured", "punctuated"):
        if key in transcript:
            out[key] = transcript[key]
    return out


def from_the_whole(job, held: dict) -> tuple[dict | None, list, dict]:
    """The longer recording's transcript, its sections, and how far into it each place's
    times were counted, put together again from the sermon as it is now and what the last
    cut left out."""
    by = held["start"]
    transcript = job.needs.get("transcript")
    if transcript:
        transcript = {**transcript, "duration": held["length"], "segments": edges.put_back(transcript["segments"], held),
                      **{key: sorted([*edges.moved(transcript.get(key, []), by), *held["stretches"].get(key, [])])
                         for key in STRETCHES if key in transcript or key in held["stretches"]}}
    sections = [{**s, "start": round(s["start"] + by, 2), "end": round(s["end"] + by, 2)} for s in job.needs.get("sections") or []]
    # One the last cut shortened is whole again where it is still as the cut left it.
    for old in held["sections"]:
        same = next((s for s in sections if s["topic"] == old["topic"] and s["start"] < old["end"] and s["end"] > old["start"]), None)
        if same:
            same.update(start=min(same["start"], old["start"]), end=max(same["end"], old["end"]))
        else:
            sections.append(old)
    places = {name: {**entry, "offset": entry.get("offset", 0) - by} for name, entry in (job.needs.get("places") or {}).items()}
    return transcript, sorted(sections, key=lambda s: s["start"]), places


def minutes_for_an_hour(job) -> tuple | None:
    return (3, 30) if job.needs["recording"]["kind"] == "video" and not job.settings["copy"] else None


def run(job) -> dict:
    recording, bounds = job.needs["recording"], job.needs["bounds"]
    transcript, sections, places = job.needs.get("transcript"), job.needs.get("sections") or [], job.needs.get("places") or {}
    words = edges.words_in(job.work)
    if bounds.get("of") == "whole":  # cut again, from what the last cut was made from
        held, why = edges.whole(job.record)
        if held is None:
            raise SystemExit(f"Nothing was cut. {why} To leave the sermon as it is cut now: uv run kit unset {job.record['id']} bounds")
        recording, words = {**held["recording"], "file": held["path"]}, held["words"]
        transcript, sections, places = from_the_whole(job, held)
    source = Path(recording["file"])
    length = recording.get("duration") or media.probe(source)["duration"]
    start = max(bounds["start"] - float(job.settings["lead_in"]), 0)
    end = min(bounds["end"] + float(job.settings["lead_out"]), length) if length else bounds["end"] + float(job.settings["lead_out"])
    if end - start < 60:
        raise SystemExit(f"The sermon's bounds leave only {end - start:.0f} seconds. Nothing was cut.")
    target = job.work / f"sermon{source.suffix.lower()}"
    if target.resolve() == source.resolve():
        target = job.work / f"sermon-cut{source.suffix.lower()}"
    if job.settings["copy"]:
        codecs = ["-c", "copy"]
    elif recording["kind"] == "video":
        codecs = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", *media.AAC_CODER,
                  "-b:a", "192k", "-movflags", "+faststart"]
    else:
        codecs = media.AAC_CODER  # ffmpeg picks the usual codec for the kind of file; for .m4a that is AAC
    if transcript:  # where an end falls inside a sentence, its words are heard again: seconds, and not the whole
        for sentence in edges.crossing(transcript["segments"], start, end, words):
            a, b = max(sentence[0] - 5, 0), min(sentence[1] + 5, length or end)  # with what is around it, it is heard better
            heard = edges.hear(source, a, b)
            if heard:
                words = edges.with_heard(words, heard, a, b)
        for sentence in edges.crossing(transcript["segments"], start, end, words):
            job.tell(f"an end of the sermon falls inside \"{sentence[2]}\", and the kit could not hear which of its words are kept: "
                     "it guessed by their length. Listen there, and put the transcript right if it says more or less than the sound")
    media.ffmpeg("-ss", f"{start:.2f}", "-i", source, "-t", f"{end - start:.2f}", *codecs, target)
    info = media.probe(target)
    # A copied video starts at the key frame before the cut, so it runs a little long at the front.
    early = max(info["duration"] - (end - start), 0) if job.settings["copy"] and recording["kind"] == "video" else 0
    start -= early
    out: dict = {
        "recording": {"file": str(target), "original": recording.get("original") or source.name, "kind": info["kind"], "duration": info["duration"]},
        "bounds": None,  # the recording is the sermon now
    }
    if transcript:
        out["transcript"] = shifted(transcript, start, end, words)
        if not out["transcript"]["segments"]:
            raise SystemExit("No sentence of the transcript falls inside the sermon's bounds. Nothing was cut.")
    if sections:
        # One that began before the sermon does is kept when most of it is in the sermon.
        kept = [s for s in sections if start <= s["start"] < end or s["start"] < start < (s["start"] + s["end"]) / 2]
        out["sections"] = [{**s, "start": round(max(s["start"] - start, 0), 2), "end": round(min(s["end"], end) - start, 2)} for s in kept]
    if places:
        # Those places still hold the longer recording: a time in the sermon is that much later there.
        out["places"] = {name: {"offset": round(entry.get("offset", 0) + start, 2)} for name, entry in places.items()}
    said = transcript["segments"] if transcript else []
    before, _, after = edges.divided(said, start, end, words)
    edges.set_aside(job.work, {
        "at": job.at,
        "of": (job.record.get("recording") or {}).get("fingerprint"),
        "made": records.words_fingerprint(out["transcript"]) if transcript else None,
        "start": round(start, 2), "end": round(end, 2), "length": length or end, "size": source.stat().st_size,
        "recording": {"file": str(source.relative_to(job.work)) if source.is_relative_to(job.work) else str(source),
                      "original": recording.get("original") or source.name, "kind": recording["kind"], "duration": length},
        "before": before, "after": after, "words": words,
        "divided": [bool(before) and before[-1] not in said, bool(after) and after[0] not in said],
        "sections": [s for s in sections if s["start"] < start or s["end"] > end],
        "stretches": {key: [s for s in transcript[key] if s[1] <= start or s[0] >= end] for key in STRETCHES if key in transcript} if transcript else {},
    }, edges.moved([w for w in words if start <= (w[0] + w[1]) / 2 < end], -start))
    job.log(f"cut to {info['duration'] / 60:.1f} minutes, starting {start / 60:.1f} minutes into the recording")
    return out
