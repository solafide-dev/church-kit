"""What a tool that makes an item of the church's look does for one week, either way: by
code, from the design the church said yes to; or with the agent, new each week, through
the same checks."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from string import Template

from . import DRAWN, FOLDER, NAMES, begins_plain, look, make_first, way
from . import collection, commands, engine, lock


def week(job, item: str) -> dict:
    """The week a job is for, as the engine draws it."""
    from .. import services

    if item == "clip":
        return engine.of_record(job.record, item)
    if item == "card":
        sermon = {k: job.needs.get(k) or "" for k in ("title", "passage", "speaker", "date")}
        return {"name": job.record["id"], "sermon": {**sermon, "series": str(job.record.get("custom-series") or "")}, "art": None}
    held = {**{k: v for k, v in job.record.items() if k.startswith("custom-")}, **job.needs}
    return {"name": job.record["id"], "service": services.whole(held, services.library_for(held))}


def by_code(job, item: str, held: dict | None = None) -> lock.Made:
    """Make it from the church's design; the kit's plain one when that cannot be used, and
    the person who approves hears which it is."""
    try:
        made = lock.make(item, held or week(job, item), settings=_settings(job, item))
    except engine.Stop as stop:
        raise SystemExit(str(stop)) from None
    if made.lost:
        # Nobody looks at what code makes, and this would go out saying something else than the week does. It is not made.
        lacking = engine.lacking(" ".join(made.lost))
        raise SystemExit(f"{NAMES[item].capitalize()} was not made: the kit's plain one cannot show " + "; ".join(f"\u201c{text[:60]}\u201d" for text in made.lost[:3])
                         + (f". No font here has the letters {' '.join(lacking[:24])}{' ...' if len(lacking) > 24 else ''}: bring in one that has them (uv run kit design take FILE-OR-ADDRESS; "
                            "the Noto fonts are free and cover most writing), name it under [fonts] in design/design.toml, and run this step again." if lacking else
                            ". " + " ".join(made.plain_faults[:2])))
    if made.which == "instead":
        job.tell(made.said(item))
    for line in made.plain_faults:  # the person who approves is the only one who will see it
        job.tell(f"the kit's plain version of {NAMES[item]} has a fault this week: {line}")
    _say(job, item, made)
    return made


def _say(job, item: str, made: lock.Made) -> None:
    """What was noted while it was made. Of a bulletin, the person who approves hears it
    (its type made smaller to fit, a page left empty); of the rest, it is for the agent."""
    for line in made.told():
        job.tell(line)
    for line in dict.fromkeys(made.notes):
        job.tell(line) if item == "bulletin" else job.log(f"note: {line}")


def _settings(job, item: str) -> dict | None:
    return dict(job.settings) if item == "bulletin" else None


def _mode(item: str, values: dict) -> str:
    """How the agent makes it this week: "new" (its own design for the week) or "picture"
    (the church's design, with a picture found for the week)."""
    return "new" if (values.get("way") or way(item)) == "weekly" else "picture"


YOURS = """## Whose design it is

This church's cards are yours to make, with the church. Its words, above, and its
collection, below, are what the two of you have so far. A church may want every week
different, or one design that stays, or a script of yours that draws it the same each week.
All of these are fine. A script can write the card's own file, which is checked as any is. Or
it draws the whole card itself, words and all, and you hand in the finished picture:
`uv run kit design picture FILE --for $ref --whole --is made --from "the script's name"`.
The kit cannot read the words in it, so it checks nothing on it, and says so to the person
who approves. Where you do not know what this church wants, talk with it. (To have
code fill one design with nobody looking, the kit keeps a template with a yes and a lock:
docs/design-language.md, "Which way, for each item".)

What the kit has is tools you can reach for: it draws, checks that the words can be read,
keeps and shows what was approved, and writes down where a file came from. The starting
points that come with it are examples, to begin from, or to stop at if the church likes one.
A dark ground in the church's own colours: `#let ground = color("bg", on: "dark")`, then `ink("text", on: ground)` for
words and `color("accent", on: ground)` for lines.
"""
ART = {
    "weekly": """The art is yours to make. What you draw in the card's own file needs nothing more. A
   file, whatever made it, is brought in with
   `uv run kit design picture FILE --for $ref --is made|found|ours --from "..."`
   (and `--licence "..."` for one that is somebody else's): it writes down where the file is
   from, and refuses one that is too small. The kit cannot see what is in it: a
   word or a letter there is checked by nobody but you.""",
    "none": """This church's cards are words alone (`picture = "none"` under [card] in design/design.toml).""",
    "": """The picture is the same every week, and is there already: $picture.""",
}


def prepare(job, item: str, prompt: str) -> dict:
    from .. import records, runner

    held, ref, mode = look(), job.record["id"] if item == "card" else records.ref(job.record), _mode(item, job.settings)
    folder = commands.week_folder(job.record, item)
    folder.mkdir(parents=True, exist_ok=True)
    options = max(1, int(held["card"].get("options", 1))) if item == "card" else 1
    if mode == "new":
        collection.take_in(say=job.log)
        first = make_first() if item == "card" else ""
        begin = f"uv run kit design week {item} {ref} --from WHAT"
        how = (f"This church has {NAMES[item]} made new each week, from its look in words and its collection. " + (f"**Do this first. {first}** If nobody can answer in time, go on all the same: this week's has a yes of its own.\n\n" if first else "")
               + f"**Begin it from what suits this week:** `{begin}`" + (f", and again with `--option 2`{' to ' + str(options) if options > 2 else ''} for the other card{'s' if options > 2 else ''} to choose from" if options > 1 else "")
               + ". WHAT is any one of the collection, by its name; " + ("`blank`, a file with the church's colours, fonts and mark at hand and nothing decided; " if item in ("card", "clip") else "")
               + f"or one of the kit's starting points ({', '.join(commands.starts())}). None of them is the church's one design. "
               + f"It is then in `{folder}`, yours to change. ")
        if there := [p.name for n in range(1, options + 1) if (p := (commands.finished_of(job.record, n) if item == "card" else None) or commands.weeks_own(job.record, item, n))]:
            how += f"This week has {' and '.join(there)} already, begun before: go on with it, or add `--again` to begin afresh."
        if item == "clip":  # it belongs to no week
            how = how.replace("has the clip made new each week", "has each clip made new").replace("what suits this week", "what suits this clip").replace("This week has", "This clip has")
    else:
        how = (("This church has no card of its own yet, so its card is the kit's plain one, in the church's colours, with a new picture each week. " + make_first() if begins_plain(item) else
                "This church's card is designed once (design/templates/card.typ) and has a new picture each week.") + " Beyond that, your part this week is the picture alone: "
               "do not change the design. If the design itself should change, that is a change to the church's look, with a yes of its own (docs/design-language.md).")
    recent = ""
    if item in DRAWN and mode == "new":
        collection.draw_missing(item)
        seen, on_it = collection.sheet(folder / "the-collection.png", item)
        wrong = collection.problems(item)
        for line in wrong:
            job.log(f"note: {line}")
        if seen:
            every = collection.members(item)
            recent = (f"Open `{seen}` before you design anything: the church's collection, newest first ({', '.join(m['name'] for m in on_it)}"
                      + (f"; {len(every) - len(on_it)} more are not on it: `uv run kit design show {item}` lists all" if len(every) > len(on_it) else "") + "). "
                      "What each is:\n" + "".join(f"\n- {m['name']}: {collection.is_what(m, item)}" + (f". \u201c{m['said']}\u201d" if m.get("said") else "") for m in on_it)
                      + "\n\nA picture alone has nothing to begin from.")
        else:
            recent = f"The collection is empty. {'This one' if item == 'clip' else 'This week'}{'' if item == 'clip' else chr(39) + 's'} joins it when it has its yes."
        recent += "".join(f"\n\n{line}." for line in wrong)
    if item == "card":  # the last weeks, where they are not in the collection: they were made before there was one
        before, held_there = collection.last(job.record), {(m.get("sermon") or {}).get("id") for m in collection.members(item)}
        if any(name not in held_there for name, _ in before) or mode != "new":
            if seen := collection.beside(folder / "the-last-few.png", [], before):
                recent = f"{recent}\n\nOpen `{seen}` too: the last {len(before)} card{'s' if len(before) > 1 else ''} approved, newest first ({', '.join(name for name, _ in before)}).".strip()
    path = FOLDER / "language.md"
    language = path.read_text(encoding="utf-8").strip() if path.is_file() else "Nothing is written yet. docs/design-language.md says how the first talk with the church goes: have it before you make anything."
    values = {"how": how, "language": language, "ref": ref, "folder": str(folder), "options": options, "church": job.church["church"]["name"],
              "recent": recent,
              "examples": recent,  # what a prompt of the church's own, written before 0.8.3, calls it
              "vary": Template(YOURS).safe_substitute(ref=ref) if mode == "new" else "",  # the name it had in 0.8.3, which a prompt of a church's own may use
              "picture": {"weekly": "of its own each week", "none": "none: words alone"}.get(held["card"]["picture"], f"design/art/{held['card']['picture']}, every week"),
              "width": held["card"]["width"], "height": held["card"]["height"]}
    values["art"] = Template(ART.get(held["card"]["picture"], ART[""])).safe_substitute(values)
    material = runner._material(job)
    if item == "card" and (series := str(job.record.get("custom-series") or "")):
        material = f"{material.rstrip()}\n\n## Series\n\n{series}\n"  # a piece of the church's own, which its card may show
    return {"instructions": Template(prompt).safe_substitute(values), "material": material}


def finish(job, item: str) -> list[lock.Made]:
    """Draw what the agent made for the week, and take it only when nothing is wrong with it."""
    from .. import runner

    held, mode, record = look(), _mode(item, job.settings), job.record
    base = week(job, item)
    options = max(1, int(held["card"].get("options", 1))) if item == "card" else 1
    out: list[lock.Made] = []
    given: list[tuple] = []
    for n in range(1, options + 1):
        this = dict(base)
        if mode == "new" and item == "card" and (whole := commands.finished_of(record, n)):
            made = commands.as_finished(whole)
            job.tell((f"option {n}: " if options > 1 else "") + commands.UNREAD + f". {collection.picture_said(record, n)}")
            out.append(made)
            given.append((None, None))
            continue
        if item == "card":
            art = commands.art_of(record, n)
            if art is None and n > 1 and (mode == "picture" or commands.weeks_own(record, item, n) is None):
                break  # nobody has made this one
            if art is None and mode == "picture":
                raise runner.Refused([f"there is no picture for this sermon yet. Bring one in: uv run kit design picture FILE --for {record['id']} --is made|found|ours --from \"...\""])
            this["art"] = str(art) if art else None
        own = commands.weeks_own(record, item, n) if mode == "new" else None
        if own is None and n > 1 and mode == "new":  # the first one's design, with another picture
            own = commands.weeks_own(record, item)
        if mode == "new" and own is None:
            if n > 1:
                break
            raise runner.Refused([f"this week's own design is not there. Begin it: uv run kit design week {item} {record['id']} --from WHAT (one of the collection, blank, or a starting point)"])
        try:
            made = lock.make(item, this, template=own, settings=_settings(job, item))
        except engine.Stop as stop:
            raise runner.Refused([str(stop)]) from None
        if made.faults:
            if mode == "new":
                _wrong(record, item).write_text(json.dumps(made.faults), encoding="utf-8")
            raise runner.Refused([*((f"option {n}: {line}" if options > 1 else line) for line in made.faults),
                                  f"See it as it is, with every fault: uv run kit design show {item} --week {record['id']}"])
        out.append(made)
        given.append((own, this.get("art")))
    if out[0].which == "instead":
        job.tell(out[0].said(item))
    if mode == "new":
        _wrong(record, item).unlink(missing_ok=True)
        _hand_in(job, item, out, given)
    if item == "card":
        if len(out) < options:
            job.tell(f"the church chooses from {options} cards each week, and {len(out)} {'was' if len(out) == 1 else 'were'} made")
        before = collection.last(record)
        begun = collection.begun_from(commands.began(record, item), before) if mode == "new" else []
        if sheet := collection.beside(commands.week_folder(record, item) / "beside-the-last-few.png", [(f"option {n}", made.drawn.pages[0]) for n, made in enumerate(out, 1)], before, begun):
            job.tell(f"{sheet} has this week's card beside {collection.beside_what(before, begun)}. Send it with the card")
    if words := list(dict.fromkeys(word for made in out for word in made.standing)):
        job.tell(f"these words on {NAMES[item]} are in none of the week's data, so the yes is to them too: " + ", ".join(f"\u201c{w}\u201d" for w in words[:30]))
    for line in collection.of_which([made.told() for made in out]):
        job.tell(line)
    for line in collection.of_which([made.notes for made in out]):
        job.tell(line) if item == "bulletin" else job.log(f"note: {line}")
    return out


def _wrong(record: dict, item: str) -> Path:
    """What was wrong with a week's design when it was last handed in, for `next` to say."""
    return commands.week_folder(record, item) / "wrong.json"


def _hand_in(job, item: str, out: list, given: list) -> None:
    """Keep each as it was drawn: it joins the collection when it has its yes."""
    from ..history import kit

    record, began = job.record, commands.began(job.record, item)
    for old in collection.waiting(record, item).parent.glob("*"):
        shutil.rmtree(old) if old.is_dir() else old.unlink()  # of an earlier handing in: what had its yes is in the collection
    for n, (made, (own, art)) in enumerate(zip(out, given), 1):
        which, begun = f"option {n}: " if len(out) > 1 else "", began.get(str(n), "")
        if begun:
            job.log(f"{which}begun from {begun}")
        collection.stage(collection.waiting(record, item, n), item, source=own, art=art if isinstance(art, list) else Path(art) if art else None, drawn=made.drawn,
                         about={"sermon": collection.of_sermon(record), "began_from": begun, "picture_from": collection.picture_said(record, n) if item != "clip" and (art or own is None) else "", "kit": kit()})
        if item == "card":
            collection.mark(record, n, made.drawn.pages[0])


def will_be_plain(flow, record: dict) -> list[str]:
    """Before anything is made: each item of this record that will come out in the kit's
    plain look and not the church's own, and why. The church hears it when the week's data
    is known, while there is still time to put the design or the week right."""
    from .. import flows, tools
    from . import can_draw

    if not can_draw():  # nothing is drawn on this machine, so nothing is foreseen here
        return []
    out = []
    where = flows.state(flow, record)
    for step in flow.steps.values():  # a week's own design that a check refused: nothing is put in its place, so the person hears that it waits
        tool = flows.tool_of(step)
        if tool is not None and tool.item and where.get(step.id, {}).get("state") == "ready" and (wrong := _wrong(record, tool.item)).is_file():
            out.append(f"{NAMES[tool.item]} of this one is not made yet: what was handed in has a fault, and it waits until the agent has mended it. {json.loads(wrong.read_text(encoding='utf-8'))[0]}")
    for step in flow.steps.values():
        tool = flows.tool_of(step)
        if tool is None or not tool.item or where.get(step.id, {}).get("state") in ("done", "skipped") or not tools.by_design(tool, flows.settings(step)):
            continue
        try:
            why = lock.fits(tool.item, record)
        except (engine.Stop, SystemExit) as stop:
            why = [str(stop)]
        if why:
            out.append(f"{NAMES[tool.item]} of this one will be the kit's plain version, not the church's own design, because {'; '.join(why)}. "
                       f"See it: uv run kit design show {tool.item} --week {record['id']}")
    return out
