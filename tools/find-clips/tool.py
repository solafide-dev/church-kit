"""Find clips in a sermon: what the agent is given to read, and what it hands back made into clips."""

from __future__ import annotations

import json
from string import Template

from kit import clips, contracts, edges, filmed, records, sound, tools
from kit.text import clock


def _sermon(job) -> dict:
    from kit.cli import _sermon as find

    sermon = find(str(job.args.get("sermon") or ""))
    if not records.is_sermon(sermon):
        raise SystemExit(f"{records.ref(sermon)} is not a sermon.")
    if records.hidden(sermon):
        raise SystemExit(f"A person has said that {sermon['id']} is not to be shown, so no clip is made of it.")
    if not records.has(sermon, "transcript"):
        raise SystemExit(f"{sermon['id']} has no transcript yet. A clip is found in what was said, so it is transcribed first.")
    return sermon


def given(job) -> list[dict] | None:
    """A piece that a person chose, or None. The sermon is named by its id from here on, since
    "latest" may be another one when the answer is handed in."""
    from kit.runner import Refused

    sermon = _sermon(job)
    job.args["sermon"] = sermon["id"]
    if job.args.get("start") in (None, "") and job.args.get("end") in (None, ""):
        if extra := [k for k in ("title", "why") if job.args.get(k)]:
            raise Refused([f"--{extra[0]} goes with --start and --end, for a piece that a person has chosen."])
        return None
    try:
        stretch = {"start": clips.seconds(job.args.get("start")), "end": clips.seconds(job.args.get("end"))}
    except ValueError as wrong:
        raise Refused([str(wrong)]) from None
    if wrong := _wrong(sermon, stretch):
        raise Refused([wrong])
    stretch = clips.filled(clips.to_sentences(stretch, sermon), sermon)
    title = str(job.args.get("title") or "") or " ".join(stretch["said"].split()[:6]).strip(" ,.;:?!\"'")
    if there := _there(sermon, stretch):
        raise Refused([f"That piece is a clip already: {records.ref(there)}. To move its ends: uv run kit set {records.ref(there)} stretch {stretch['start']}-{stretch['end']}"])
    job.log(f"the words there: {clips.ends(stretch['said'])}")
    if long := _too_long(stretch, clips.MOST - clips.CARD):  # a person chose it, and it may be for another place
        job.log(f"caution: it {long}. Facebook takes no more than {clips.MOST} from a program")
    return [{"by": "person", "pieces": {"sermon": sermon["id"], "title": title, "stretch": stretch, **({"why": str(job.args["why"])} if job.args.get("why") else {})}}]


def _wrong(sermon: dict, stretch: dict) -> str:
    transcript = records.read_transcript(sermon)
    if not stretch["start"] < stretch["end"]:
        return f"{stretch['start']} to {stretch['end']}: it should begin before it ends."
    if stretch["end"] > transcript["duration"] + 1:
        return f"{clock(stretch['end'])} is after the end of the recording, {clock(transcript['duration'])}."
    if not clips.said_in(transcript, stretch["start"], stretch["end"]):
        return f"The transcript has no words between {clock(stretch['start'])} and {clock(stretch['end'])}."
    return ""


def _longest(settings: dict) -> float:
    """The most seconds that a piece may take to say: the clip goes on after it, for its closing card."""
    return min(settings["longest"], clips.MOST) - clips.CARD


def _too_long(stretch: dict, most: float) -> str:
    long = stretch["end"] - stretch["start"]
    return f"is {long:.0f} seconds long, and {long + clips.CARD:.0f} with its closing card" if long > most else ""


def _there(sermon: dict, stretch: dict) -> dict | None:
    return clips.twin({"sermon": sermon["id"], "stretch": stretch})


SHAPE = """A JSON list, the best first, and `[]` when there is none. Each is an object with all of these keys:

- `title`: a short name for the piece, three to six words, by which it is known here and in its post. Not a sentence of his in other words.
- `stretch`: `{"start": 447.0, "end": 481.9}`, in seconds as they stand in the transcript below. Begin where its first sentence begins, and end where its last ends. The kit finds the exact breath afterwards.
- `why`: why it is good by itself, in a sentence or two.
- `misheard`: a list of what could be taken wrongly, one line each. `[]` when you looked and found nothing."""


def prepare(job) -> dict:
    sermon, values = _sermon(job), dict(job.settings)
    values["church"] = job.church["church"]["name"]
    values["longest"] = int(_longest(job.settings))  # of what is said
    look = str(values.get("look_for") or "").strip()
    values["look_for"] = f"What this church looks for:\n\n> {look}" if look else ""
    transcript = records.read_transcript(sermon)
    about = "\n".join(f"- {contracts.pieces()[k].title}: {v}" for k, v in clips.details(sermon).items())
    have = "\n".join(f"- {c['stretch']['start']} to {c['stretch']['end']}: {c.get('title', '')}" for c in clips.of_sermon(sermon["id"]) if c.get("stretch"))
    rows = "\n".join(f"[{s[0]:.1f} - {s[1]:.1f}] {s[2]}" for s in clips.sentences(transcript, edges.words_in(records.work_folder(sermon))))
    return {"instructions": Template(tools.prompt(job.tool)).safe_substitute(values), "shape": SHAPE,
            "material": f"### The sermon\n\n{about}\n\n" + "".join(f"**Tell the person you work with:** {line}\n\n" for line in sound.says_it_is_made(sermon)) + (f"### Pieces of it that are clips already\n\nDo not hand these back.\n\n{have}\n\n" if have else "")
            + (filmed.told(sermon, job.log) if filmed.wanted(job.flow) else "") + f"### Transcript\n\nEach sentence begins with when it begins and ends, in seconds.\n\n{rows}"}


def take(job, found: list[dict]) -> list[dict]:
    """What was handed back, made ready to be clips: the sermon named, and the words there kept."""
    from kit.runner import Refused

    sermon, out, reasons = _sermon(job), [], []
    high = _longest(job.settings)
    low = min(job.settings["shortest"], high)
    if len(found) > job.settings["how_many"]:
        reasons.append(f"{len(found)} pieces, and this church asks for {job.settings['how_many']} at most (`how_many`). Hand back the best.")
    for n, item in enumerate(found, 1):
        pieces = item["pieces"]
        name = f"piece {n}" + (f" ({json.dumps(pieces['title'], ensure_ascii=False)})" if pieces.get("title") else "")
        if missing := [k for k in ("title", "stretch", "why", "misheard") if k not in pieces]:
            reasons.append(f"{name}: is missing {', '.join(missing)}.")
            continue
        stretch = pieces["stretch"]
        if wrong := contracts.validate("stretch", stretch):
            reasons += [f"{name}: {w}" for w in wrong]
            continue
        if wrong := _wrong(sermon, stretch):
            reasons.append(f"{name}: {wrong}")
            continue
        long = stretch["end"] - stretch["start"]
        spare = 1 if high + 1 + clips.CARD <= clips.MOST else 0  # a second more is no matter, but where a place would not take it
        if not low - 1 <= long <= high + spare:
            reasons.append(f"{name}: is {long:.0f} seconds long. This church asks for {low} to {job.settings['longest']} (`shortest`, `longest`), and the closing card takes about {clips.CARD:.0f} of them: {high:.0f} at the most.")
            continue
        for m, other in enumerate(out, 1):
            if clips.the_same(stretch, other["pieces"]["stretch"]):
                reasons.append(f"{name}: is the same piece as piece {m}.")
        whole = clips.filled(clips.to_sentences(stretch, sermon), sermon)
        if wrong := _too_long(whole, clips.MOST - clips.CARD):  # taken to the ends of its sentences, it may be longer
            reasons.append(f"{name}: taken to the ends of its sentences it {wrong}. Facebook takes no more than {clips.MOST}.")
            continue
        out.append({**item, "pieces": {**pieces, "sermon": sermon["id"], "stretch": whole}})
    if reasons:
        raise Refused(reasons)
    kept, spent = [], [i["taken"] for i in found if i.get("taken")]
    for item in out:
        if there := _there(sermon, item["pieces"]["stretch"]):
            job.log(f"\"{item['pieces']['title']}\" is {records.ref(there)}, which is a clip already, so it was not begun again")
        else:
            job.log(f"\"{item['pieces']['title']}\": {clips.ends(item['pieces']['stretch']['said'])}")
            kept.append(item)
    if spent and not kept:
        spent[0]()
    return kept
