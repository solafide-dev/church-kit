"""Find transcripts that are missing what was said, and transcribe them again.

    churchkit transcripts                 # find the transcripts that may be missing words, and list them
    churchkit transcripts SERMON ...      # only these sermons
    churchkit transcripts --fix           # and transcribe again each one that is missing words, and take made-up lines out
    churchkit transcripts --again SERMON  # transcribe these again, whatever is known of them, and compare
    churchkit transcripts --hint SERMON   # transcribe a sermon with the church's hint (or --words) and without, and compare
    churchkit transcripts --corrected SERMON   # a person has corrected this transcript by hand: it is theirs
    churchkit transcripts SERMON --put-back    # the lines left out as made up; SERMON --put-back "LINE" puts one back

Whisper sometimes leaves a stretch of a recording without words, often a reading of
Scripture. The transcriber finds such stretches and transcribes them again as it goes,
and notes in the transcript what it filled (`filled`) and how short a stretch it looked
for (`refill`). Three kinds of transcript can still be missing words:

- one made before 0.6, with no `filled`. This measures it against its recording
  (kit.unheard): each stretch of `unheard.REFILL` seconds or more with sound and no words
  is written into the transcript as `unheard`, and `churchkit check` warns about it until
  it is transcribed again;
- one made by 0.6.0 to 0.6.2, which looked only for stretches of five seconds and sent
  Whisper a hint that made it drop single sentences. Measuring does not find those (the
  sentence on either side covers the gap), so each is transcribed again. A transcript
  with `filled` and no `refill` is taken to be one of these unless git shows it was last
  saved with 0.6.3, which already looked for two seconds and sent no hint;
- one whose `unheard` was measured at five seconds, before 0.6.4: measured again.

And one kind runs on without full stops: made by 0.6.3 or 0.6.4, whose batched
transcriber, given no hint, could write a minute of speech as one lowercase sentence
(kit.punctuation). That is measured from the text alone, with nothing fetched: a
transcript with a twentieth of its words in such runs, made before the transcriber read
them again (`punctuated`), is listed and transcribed again with the rest.

And one has lines Whisper made up in music or a pause ("We'll be right back."), made
before the transcriber left out the lines Whisper was unsure of (`invented`): a
well-known such line in a stretch the transcriber filled (kit.invented) is listed, from
the text alone, and `--fix` takes it out, word for word, with nothing fetched.

A transcript a person has corrected is never replaced without being asked (`--replace`):
the record keeps a fingerprint of the sentences the kit wrote (`made`), and a transcript
made before that is taken to be the kit's own only when its model is a plain model name.
A person's transcript is not measured either: what it lacks is theirs to add.

A recording that is not on this computer is fetched from where the sermon is posted
(the tool fetch-recording), into `work/_kit/transcripts/`, and removed again afterwards;
a failed download is tried once more. With `--fix`, a sermon measured and found missing
words is transcribed at once from the same download. The sermon's record is never changed
to name it, so a run that is stopped part-way leaves the record as it was, and what a
stopped run left in that folder is removed when the next one starts.
"""

from __future__ import annotations

import difflib
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from . import DATA, TRANSCRIPT_DIR, WORK, aside, flows, history, invented, punctuation, records, runner, tools, unheard

FETCHED = WORK / "_kit" / "transcripts"  # recordings fetched for this command, removed when done
RETRY_AFTER = 5.0  # seconds before a failed download is tried once more

FIRST_SHORT_REFILL = (0, 6, 3)  # the first version whose transcriber looked for two seconds and sent no hint


def _version(text: str) -> tuple[int, ...]:
    return tuple(int(n) for n in re.findall(r"\d+", text)[:3])


def made_in() -> dict[str, tuple[int, ...]]:
    """The kit's version in the commit that last saved each transcript, by sermon id.
    Empty when git cannot say (no repository, or git not installed)."""
    def git(*args: str, given: bytes | None = None) -> bytes:
        return subprocess.run(["git", *args], cwd=TRANSCRIPT_DIR, input=given, capture_output=True, check=True).stdout

    if not TRANSCRIPT_DIR.is_dir():
        return {}
    try:
        log = git("log", "--format=%x01%H", "--name-only", "--", ".").decode("utf-8", "replace")
        last: dict[str, str] = {}
        commit = ""
        for line in log.splitlines():
            if line.startswith("\x01"):
                commit = line[1:].strip()
            elif line.strip().endswith(".json"):
                last.setdefault(Path(line.strip()).stem, commit)
        wanted = sorted(set(last.values()))
        shown = git("cat-file", "--batch", given="".join(f"{c}:pyproject.toml\n" for c in wanted).encode()) if wanted else b""
    except (OSError, subprocess.CalledProcessError):
        return {}
    versions: dict[str, tuple[int, ...]] = {}
    at = 0
    for commit in wanted:  # each answer: "<id> blob <size>\n<size bytes>\n", or "<what> missing\n"
        end = shown.find(b"\n", at)
        if end < 0:
            break
        header = shown[at:end].split()
        at = end + 1
        if len(header) == 3 and header[1] == b"blob":
            size = int(header[2])
            got = re.search(r'^version\s*=\s*"([^"]+)"', shown[at:at + size].decode("utf-8", "replace"), flags=re.M)
            at += size + 1
            if got:
                versions[commit] = _version(got.group(1))
    return {sermon: versions[c] for sermon, c in last.items() if c in versions}


def condition(transcript: dict, version: tuple[int, ...] | None = None) -> str:
    """What is known of a transcript: "whole" (made by a transcriber that looks for short
    stretches), "older" (made by 0.6.0 to 0.6.2: to be transcribed again), "measured"
    (measured against its recording for short stretches: `unheard` says what it lacks) or
    "unmeasured". `version` is the kit's version when it was last saved, from `made_in`."""
    if "filled" in transcript:
        if transcript.get("refill", unheard.LONGEST) <= unheard.REFILL:
            return "whole"
        return "whole" if version and version >= FIRST_SHORT_REFILL else "older"
    if transcript.get("measured", unheard.LONGEST) <= unheard.REFILL and "unheard" in transcript:
        return "measured"
    return "unmeasured"


def made_whole(transcript: dict) -> bool:
    """Made by a transcriber that fills what its first pass missed."""
    return "filled" in transcript


def measured(transcript: dict, version: tuple[int, ...] | None = None) -> bool:
    """Nothing more to find out: made whole, or measured since against its recording."""
    return condition(transcript, version) in ("whole", "measured")


def missing(transcript: dict) -> list:
    """The stretches of an older transcript that were measured to have sound and no words."""
    return [] if made_whole(transcript) else list(transcript.get("unheard") or [])


def unsure() -> tuple[int, int, int, int]:
    """For `churchkit check`: how many transcripts are still to be measured, how many were made
    by 0.6.0 to 0.6.2 and are to be transcribed again, how many run on without full
    stops, and how many have lines Whisper is known to make up. A person's transcript is
    counted for none: it is theirs."""
    import json

    if not TRANSCRIPT_DIR.is_dir():
        return 0, 0, 0, 0
    versions = None
    to_measure = older = unpunctuated = made_up = 0
    try:
        theirs = {r["id"] for r in records.every() if persons(r)}
    except (OSError, ValueError, SystemExit):  # a record that cannot be read is reported elsewhere
        theirs = set()
    for path in TRANSCRIPT_DIR.glob("*.json"):
        if path.stem in theirs:
            continue
        try:
            transcript = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue  # check_transcript reports it
        if "filled" in transcript and transcript.get("refill", unheard.LONGEST) > unheard.REFILL and versions is None:
            versions = made_in()
        state = condition(transcript, (versions or {}).get(path.stem))
        to_measure += state == "unmeasured"
        older += state == "older"
        unpunctuated += punctuation.harmed(transcript)
        made_up += bool(invented.found(transcript))
    return to_measure, older, unpunctuated, made_up


def badly_joined() -> list[str]:
    """For `churchkit check`: the sermons whose transcript was made by 0.8.0 to 0.8.4. A few sentences in it
    may be wrong where two pieces of the hearing met. Most of those read like any others, so they
    are not told from the text, and these are told by the version alone. A person's is left out."""
    try:
        return [r["id"] for r in records.every() if r.get("transcript") and not persons(r)
                and (0, 8, 0) <= _version(str(history.source(r, "transcript").get("kit") or "")) < (0, 8, 5)]
    except (OSError, ValueError, SystemExit):  # a record that cannot be read is reported elsewhere
        return []


# Fetching a recording ------------------------------------------------------------------


def _fetch(record: dict) -> tuple[dict | None, float, str]:
    """A recording fetched from where the sermon is posted, as a task receives one. Returns
    it (None when there is none to be had), how far into it the transcript's times start,
    and why there is none. The record is not changed: the caller removes the file."""
    ways = records.playable(record)
    if not ways:
        return None, 0.0, "no recording on this computer and nowhere it is posted to fetch one from"
    job = runner.make_job(flows.Step(id="fetch", tool="fetch-recording"), record)
    job.in_flow = False
    job.work_in = FETCHED / record["id"]
    for attempt in (1, 2):  # a download that fails once (YouTube's 403 now and then) often works the next time
        try:
            got = tools.module(job.tool).run(job)
            break
        except (SystemExit, Exception) as exc:  # a download failed; say so and go on to the next sermon
            said = str(exc) if isinstance(exc, SystemExit) else f"{type(exc).__name__}: {exc}"
            shutil.rmtree(job.work_in, ignore_errors=True)
            if attempt == 2:
                return None, 0.0, f"could not fetch the recording, twice: {said}"
            print(f"  could not fetch the recording ({said[:200]}); trying once more", flush=True)
            time.sleep(RETRY_AFTER)
    recording = dict(got["recording"])
    file = Path(recording["file"])
    recording["file"] = str(file if file.is_absolute() else Path.cwd() / file)
    way = sorted(ways, key=lambda w: w["kind"] != "audio")[0]
    return recording, float(way.get("offset") or 0), ""


def _recording(record: dict) -> tuple[dict | None, bool, float, str]:
    """The sermon's recording as a task receives it: the one here, or one fetched. Returns
    it, whether it was fetched (and so is to be removed), the offset, and why there is none."""
    if records.recording_path(record) is not None:
        return records.get(record, "recording"), False, 0.0, ""
    recording, offset, why = _fetch(record)
    return recording, recording is not None, offset, why


def _remove(recording: dict | None, fetched: bool) -> None:
    if fetched and recording:
        Path(recording["file"]).unlink(missing_ok=True)
        folder = Path(recording["file"]).parent
        if folder.parent == FETCHED:
            shutil.rmtree(folder, ignore_errors=True)
            for empty in (FETCHED, FETCHED.parent):  # nothing left behind in work/
                try:
                    empty.rmdir()
                except OSError:  # not empty: something else is kept there
                    break


def _clear() -> None:
    """Remove what a run that was stopped part-way left fetched."""
    shutil.rmtree(FETCHED, ignore_errors=True)


# Measuring ----------------------------------------------------------------------------


def measure(record: dict, got: tuple | None = None) -> tuple[list | None, str]:
    """Measure an older transcript against its recording and write what it lacks into the
    transcript file. Returns the stretches, or None and why it could not be measured.
    `got` is the recording already to hand (from `_recording`), which the caller removes."""
    transcript = records.read_transcript(record)
    recording, fetched, offset, why = got or _recording(record)
    if got:
        fetched = False  # the caller's to remove
    if recording is None:
        return None, why
    try:
        path = Path(recording["file"])
        spans = [[s[0] + offset, s[1] + offset, s[2]] for s in transcript["segments"]]
        heard = unheard.sound(unheard.loudness(path))
        if offset:  # the recording is the longer one the sermon was cut from
            first, last = int(offset / unheard.HOP), int((offset + transcript["duration"]) / unheard.HOP)
            heard = [False] * first + heard[first:last]
        found = [[round(a - offset, 1), round(b - offset, 1), s]
                 for a, b, s in unheard.find(spans, heard, longest=unheard.REFILL)]
    finally:
        _remove(recording, fetched)
    with records.BOOKS:
        now = records.read_transcript(record)
        if not now or records.words_fingerprint(now) != records.words_fingerprint(transcript):
            return None, "its transcript was changed while it was being measured. Run this again"
        now["unheard"] = found
        now["measured"] = unheard.REFILL
        records.write_transcript(record["id"], now)
    return found, ""


# Transcribing again -------------------------------------------------------------------


def plain_model(name: str) -> bool:
    """A model's name as the kit's transcriber writes it (large-v3-turbo, or an
    organisation/model): not a description of how a transcript was made by hand."""
    return bool(re.fullmatch(r"[\w.\-]+(/[\w.\-]+)?", name or ""))


def persons(record: dict) -> bool:
    """The transcript is a person's: they gave it, or corrected the kit's since it was
    written (`churchkit transcripts --corrected` says so for one made before 0.6.4)."""
    return records.who_gave(record, "transcript") == "person" or bool(records.corrected(record))


def may_replace(record: dict) -> tuple[bool, str]:
    """May the kit put a new transcript in place of this one without asking? Not when a
    person gave it or corrected it since, nor when the kit cannot tell that they did not."""
    if records.who_gave(record, "transcript") == "person":
        return False, "a person gave this transcript"
    changed = records.corrected(record)
    if changed:
        return False, "its words were changed by hand since the kit wrote it"
    if changed is None:
        model = str((record.get("transcript") or {}).get("model") or "")
        if not plain_model(model):
            return False, (f"it was made before 0.6.4 by \"{model}\", not by the kit's transcriber alone, "
                           "so it may have been corrected by hand")
    return True, ""


def transcribe_again(record: dict, replace: bool = False, got: tuple | None = None, note: str = "") -> tuple[bool, list[str]]:
    """Transcribe the sermon again with the tool `transcribe`, outside its flow, fetching
    the recording when it is not here (or using `got`, from `_recording`, which the caller
    removes). Only the transcript changes on the record, and its history says why, in `note`."""
    if records.recording_path(record) is None and any(way["offset"] for way in records.playable(record)):
        return False, ["its recording was cut from a longer one. Do the flow's steps that fetch and cut the "
                       "recording again, then `churchkit do SERMON STEP --again` for the transcribing step."]
    step = flows.Step(id="transcribe", tool="transcribe")
    job = runner.make_job(step, record)
    job.in_flow = False
    unset = tools.lacking(job.tool, step.settings)
    if unset:
        return False, [f"{job.tool.name} is not set up.", *unset]
    recording, fetched, offset, why = got or _recording(record)
    if got:
        fetched = False
    if recording is None:
        return False, [why]
    if offset:
        _remove(recording, fetched)
        return False, ["its recording was cut from a longer one. Do the flow's steps that fetch and cut the "
                       "recording again, then `churchkit do SERMON STEP --again` for the transcribing step."]
    try:
        job.needs["recording"] = recording
        runner.say_how_long(job)
        output = tools.module(job.tool).run(job)
    except SystemExit as stop:
        return False, [str(stop)]
    finally:
        _remove(recording, fetched)
    with records.BOOKS:
        runner._freshen(record)  # as it is now: the transcribing took a while
        if replace:  # asked for by name: the new transcript is the kit's from here on
            if records.persons_own(record, "transcript"):
                aside.keep(DATA / record["transcript"]["file"])
            (record.setdefault("transcript", {})).pop("made", None)
            history.set_source(record, "transcript", "tool", "transcribe")
        job.what, job.note = "repaired", note or "Transcribed again."
        notes = runner.accept(job, output or {}, by="tool", in_flow=False)
    return not any("not changed" in note for note in notes), notes


# Trying a hint ------------------------------------------------------------------------


def _words(transcript: dict) -> list[str]:
    return [w for s in transcript["segments"] for w in re.findall(r"[\w'’-]+", s[2])]


def try_hint(record: dict, hint: str) -> list[str]:
    """Transcribe the sermon with the hint and without, and say which is better: whether
    each name in the hint comes out as written only with it, and whether the first pass
    leaves out more with it. Nothing is saved, nor written to the sermon's folder in work/, which later cuts go by."""
    step = flows.Step(id="transcribe", tool="transcribe")
    job = runner.make_job(step, record)
    job.in_flow = False
    unset = tools.lacking(job.tool, step.settings)
    if unset:
        return [f"{job.tool.name} is not set up.", *unset]
    recording, fetched, offset, why = _recording(record)
    if recording is None:
        return [why]
    module = tools.module(job.tool)
    made = {}
    WORK.mkdir(parents=True, exist_ok=True)
    trial = tempfile.TemporaryDirectory(dir=WORK, prefix="trying-a-hint-")
    job.work_in = Path(trial.name)
    try:
        job.needs["recording"] = recording
        for label, text in (("with", hint), ("without", "")):
            job.settings = {**job.settings, "hint": text}
            made[label] = module.run(job)["transcript"]
    finally:
        trial.cleanup()
        _remove(recording, fetched)
    names = sorted({w for w in re.findall(r"[\w'’-]+", hint) if w[:1].isupper()})
    said = {label: [w.lower() for w in _words(t)] for label, t in made.items()}
    lines = []
    helps = []
    for name in names:
        counts = {label: said[label].count(name.lower()) for label in made}
        lines.append(f"\"{name}\": {counts['with']} times with the hint, {counts['without']} without")
        if counts["with"] > counts["without"]:
            helps.append(name)
    left = {label: len(t.get("filled") or []) for label, t in made.items()}
    lines.append(f"stretches the first pass left without words: {left['with']} with the hint, {left['without']} without")
    shown = 0
    matcher = difflib.SequenceMatcher(a=said["without"], b=said["with"], autojunk=False)
    for op, a1, a2, b1, b2 in matcher.get_opcodes():
        if op == "equal" or shown >= 15:
            continue
        shown += 1
        lines.append(f"  without: {' '.join(said['without'][a1:a2]) or '(nothing)'}  |  with: {' '.join(said['with'][b1:b2]) or '(nothing)'}")
    if helps and left["with"] <= left["without"]:
        lines.append(f"Keep the hint: with it, {', '.join(helps)} came out as written, and nothing more was left out.")
    elif helps:
        lines.append(f"With the hint, {', '.join(helps)} came out as written, but the first pass left out more. "
                     "Try another sermon before keeping it; a word left out costs more than a name misspelt.")
    else:
        lines.append("Leave the hint out: no name in it came out better with it.")
    return lines


# The command --------------------------------------------------------------------------


def run_on_why(transcript: dict) -> str:
    long, every = punctuation.unpunctuated(transcript)
    return (f"{long} of its {every} words are in passages of {punctuation.LONG} words or more without a full stop "
            "(Whisper left out the punctuation, most often in 0.6.3 and 0.6.4; transcribed again, it keeps it)")


def made_up_why(lines: list[tuple[int, str]], transcript: dict) -> str:
    shown = "; ".join(f"{unheard.clock(transcript['segments'][i][0])} \"{part.strip()}\"" for i, part in lines[:4])
    return f"{len(lines)} line{'s' if len(lines) != 1 else ''}: {shown}" + (" and more" if len(lines) > 4 else "")


def take_out_made_up(record: dict, note: str = "") -> list[list]:
    """Take the well-known made-up lines out of a sermon's transcript (kit.invented), and
    keep the record's fingerprint of it, so it is still the kit's. Returns what was taken out."""
    with records.BOOKS:
        runner._freshen(record)
        return _take_out_made_up(record, note)


def _take_out_made_up(record: dict, note: str) -> list[list]:
    transcript = records.read_transcript(record)
    new, removed = invented.take_out(transcript)
    if not removed:
        return []
    theirs = records.persons_own(record, "transcript")  # it stays a person's, and as it was it is kept
    if theirs:
        aside.keep(DATA / record["transcript"]["file"])
    records.write_transcript(record["id"], new, kits=not theirs)
    pointer = record.get("transcript")
    if isinstance(pointer, dict) and pointer.get("made") and not theirs:
        pointer["made"] = records.words_fingerprint(new)
    many = len(removed)
    history.changed(record, "transcript", by="tool", tool="transcripts", at=records.now(), what="repaired",
                    note=note or f"{many} line{'s' if many != 1 else ''} Whisper made up, taken out.")
    records.save(record)
    return removed


def put_back(record: dict, line: str) -> tuple[int, list[str]]:
    """List the lines left out of a sermon's transcript as made up, or put one back: the one
    whose words are `line` (any case, punctuation aside) or that was at that time (12:34).
    The transcript stays the kit's: the record's fingerprint follows the change."""
    with records.BOOKS:
        runner._freshen(record)
        return _put_back(record, line)


def _put_back(record: dict, line: str) -> tuple[int, list[str]]:
    transcript = records.read_transcript(record)
    lines = (transcript or {}).get("invented") or []
    if not lines:
        return 0, [f"{record['id']}: no line was left out of its transcript as made up."]
    listing = [f"  {unheard.clock(a)}  {text}" for a, _b, text in lines]
    if not line:
        return 0, [f"{record['id']}: {len(lines)} line{'s' if len(lines) != 1 else ''} left out as made up:", *listing,
                   f"To put one back: churchkit transcripts {record['id']} --put-back \"LINE\""]
    wanted = invented.plain(line)
    chosen = [i for i, (a, _b, text) in enumerate(lines) if invented.plain(text) == wanted or unheard.clock(a) == line.strip()]
    if len(chosen) != 1:
        said = "No line" if not chosen else f"{len(chosen)} lines"
        return 1, [f"{record['id']}: {said} left out {'is' if not chosen else 'are'} \"{line}\". Name one by its words "
                   "or its time:", *listing]
    new, back = invented.put_back(transcript, chosen[0])
    theirs = records.persons_own(record, "transcript")
    records.write_transcript(record["id"], new, kits=not theirs)
    pointer = record.get("transcript")
    if isinstance(pointer, dict) and pointer.get("made") and not theirs:
        pointer["made"] = records.words_fingerprint(new)
    history.changed(record, "transcript", by="person", tool="transcripts", at=records.now(), what="repaired",
                    note="A line that had been left out as made up was said, and is put back.")
    records.save(record)
    return 0, [f"{record['id']}: put back \"{back[2]}\" at {unheard.clock(back[0])}. The transcript is still "
               f"{'a person' if theirs else 'the kit'}'s, and the line is not taken out again."]


def main(args) -> int:
    from .cli import _sermon

    args.note = getattr(args, "note", "") or ""

    chosen = [_sermon(s) for s in args.sermons] if args.sermons else records.every()
    if not getattr(args, "hint", False):
        chosen = [r for r in chosen if records.has(r, "transcript")]
    if not chosen:
        print("No sermon has a transcript.")
        return 0
    if getattr(args, "put_back", None) is not None:
        if len(args.sermons) != 1:
            print("Name one sermon, then the line: churchkit transcripts SERMON --put-back \"LINE\" (without LINE, it lists them)")
            return 1
        code, said = put_back(chosen[0], args.put_back)
        print("\n".join(said))
        return code
    if getattr(args, "corrected", False):
        if not args.sermons:
            print("Name the sermons whose transcripts a person corrected: churchkit transcripts --corrected SERMON ...")
            return 1
        for record in chosen:
            with records.BOOKS:
                runner._freshen(record)
                history.set_source(record, "transcript", "person")
                history.changed(record, "transcript", by="person", at=records.now(), note=args.note or "A person has corrected it by hand.")
                records.save(record)
            print(f"{record['id']}: the transcript is a person's now. The kit will not measure it or put another in its place "
                  "unless asked by name (--fix --replace).")
        return 0
    if getattr(args, "hint", False):
        hint = args.words or str(tools.settings_for(tools.get("transcribe")).get("hint") or "")
        if not hint.strip():
            print("The church has no hint (`hint` in config/transcribe.toml). Give words to try: --hint --words \"WORDS\"")
            return 1
        if not args.sermons:
            print("Name the sermons to try it on: churchkit transcripts --hint SERMON ...")
            return 1
        for record in chosen:
            print(f"{record['id']}: transcribing with the hint and without", flush=True)
            for line in try_hint(record, hint):
                print(f"  {line}")
        return 0

    _clear()
    if getattr(args, "again", False):
        if not args.sermons:
            print("Name the sermons to transcribe again: churchkit transcripts --again SERMON ...")
            return 1
        return _again([(record, "") for record in chosen], args.replace, args.note)
    versions = made_in()
    flagged, unmeasured, known, measured_now, theirs = [], [], 0, 0, []
    made_up: list[tuple[dict, str]] = []  # well-known made-up lines, to be taken out (when not transcribed again)
    done_now: dict[str, tuple[bool, list[str]]] = {}  # with --fix: transcribed at once, from the download that measured it
    for record in sorted(chosen, key=records.sort_key, reverse=True):
        if persons(record) and not (args.replace and args.sermons):
            theirs.append(record["id"])
            continue
        transcript = records.read_transcript(record)
        state = condition(transcript, versions.get(record["id"]))
        run_on = punctuation.harmed(transcript)
        lines = invented.found(transcript)
        if lines:
            made_up.append((record, made_up_why(lines, transcript)))
        if state == "whole":
            known += 1
            if run_on:
                flagged.append((record, run_on_why(transcript)))
            continue
        if state == "older":
            flagged.append((record, "made by 0.6.0 to 0.6.2, which could leave out a sentence that measuring does not find"))
            continue
        if state == "measured":
            known += 1
            stretches = missing(transcript)
        elif args.limit is not None and measured_now >= args.limit:
            unmeasured.append((record["id"], "not measured this time (--limit)"))
            continue
        else:
            got = _recording(record)
            try:
                stretches, why = measure(record, got)
                if stretches is None:
                    unmeasured.append((record["id"], why))
                    continue
                measured_now += 1
                print(f"{record['id']}: measured" + (f", missing words: {unheard.describe(stretches)}" if stretches else ", nothing missing"), flush=True)
                if args.fix and stretches and (args.replace or may_replace(record)[0]):
                    print(f"{record['id']}: transcribing again, from the same download", flush=True)
                    done_now[record["id"]] = transcribe_again(record, replace=args.replace, got=got, note=args.note or "Transcribed again: it was missing words where the recording has sound.")
            finally:
                _remove(got[0], got[1])
        if stretches:
            flagged.append((record, f"missing words where the recording has sound: {unheard.describe(stretches)}"))
        elif run_on:
            flagged.append((record, run_on_why(transcript)))

    if theirs:
        print(f"{len(theirs)} transcript{'s are' if len(theirs) != 1 else ' is'} a person's, and left as they are: "
              f"{', '.join(theirs[:5])}{' and more' if len(theirs) > 5 else ''}")
    if unmeasured:
        print(f"\n{len(unmeasured)} could not be measured:")
        for sermon_id, why in unmeasured:
            print(f"  {sermon_id}: {why}")
    again = {record["id"] for record, _ in flagged}
    made_up = [(record, why) for record, why in made_up if record["id"] not in again]  # a new transcript leaves them out
    if not flagged:
        print(f"\nNo transcript is missing words ({measured_now} measured now, {known} already known).")
    else:
        print(f"\n{len(flagged)} transcript{'s' if len(flagged) != 1 else ''} to be transcribed again:")
        for record, why in flagged:
            print(f"  {record['id']}: {why}")
    if made_up:
        print(f"\n{len(made_up)} transcript{'s have' if len(made_up) != 1 else ' has'} lines Whisper made up in music or "
              "a pause (lines from the captions it was trained on, in a stretch it read on its own), to be taken out:")
        for record, why in made_up:
            print(f"  {record['id']}: {why}")
    if not flagged and not made_up:
        return 0
    if not args.fix:
        print("\nTo " + ("transcribe them again" if flagged else "") + (" and " if flagged and made_up else "")
              + ("take the made-up lines out" if made_up else "") + ": churchkit transcripts --fix"
              + (f" {' '.join(args.sermons)}" if args.sermons else ""))
        return 0
    if made_up:
        taken = 0
        for record, _ in made_up:
            ok, why = may_replace(record)
            if not ok and not args.replace:
                print(f"  {record['id']}: left as it is, as {why}")
                continue
            removed = take_out_made_up(record, args.note)
            taken += len(removed)
            print(f"  {record['id']}: took out " + "; ".join(f'"{text}"' for _a, _b, text in removed))
        print(f"\ntook out {taken} made-up line{'s' if taken != 1 else ''}; every other word is as it was. "
              "Each is kept in the transcript's `invented`, with its times.")
        if not flagged:
            return 0
    return _again([(record, f"Transcribed again: {reason}.") for record, reason in flagged], args.replace, args.note, done_now)


def _again(chosen: list[tuple[dict, str]], replace: bool, note: str = "", done_now: dict | None = None) -> int:
    """Transcribe each again, but for one a person gave or corrected. With each is the reason,
    for its history, unless `note` gives one for all; `done_now` are done already."""
    failed, held = 0, []
    for record, reason in chosen:
        ok, why = may_replace(record)
        if not ok and not replace:
            held.append((record["id"], why))
            continue
        if done_now and record["id"] in done_now:
            done, notes = done_now[record["id"]]
        else:
            print(f"\n{record['id']}: transcribing again", flush=True)
            done, notes = transcribe_again(record, replace=replace, note=note or reason)
        for line in notes:
            print(f"  {line}")
        failed += not done
    tried = len(chosen) - len(held)
    print(f"\ntranscribed {tried - failed} again" + (f", {failed} did not finish" if failed else "") + ".")
    if tried > failed:
        print("Where much changed, the summary, topics and sections are to be written again, and `churchkit next` lists them. "
              "Subtitles, and a post that is up, stay as they were: docs/fixing-things.md says when to do those steps again.")
    if held:
        print(f"\n{len(held)} not transcribed again, so that what a person wrote is not lost:")
        for sermon_id, why in held:
            print(f"  {sermon_id}: {why}")
        print("Ask the church before replacing one; a person's corrections would have to be made again. "
              "To replace them: churchkit transcripts --again --replace " + " ".join(s for s, _ in held))
    return 1 if failed else 0
