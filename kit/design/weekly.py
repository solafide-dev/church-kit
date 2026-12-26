"""What a tool that makes an item of the church's look does for one week, either way: by
code, from the design the church said yes to; or with the agent, new each week, through
the same checks."""

from __future__ import annotations

from pathlib import Path
from string import Template

from . import FOLDER, NAMES, begins_plain, in_words, look, make_first, way
from . import commands, engine, lock


def week(job, item: str) -> dict:
    """The week a job is for, as the engine draws it."""
    from .. import services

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
    for line in dict.fromkeys(made.notes):
        job.tell(line) if item == "bulletin" else job.log(f"note: {line}")


def _settings(job, item: str) -> dict | None:
    return dict(job.settings) if item == "bulletin" else None


def _mode(item: str, values: dict) -> str:
    """How the agent makes it this week: "new" (its own design for the week) or "picture"
    (the church's design, with a picture found for the week)."""
    return "new" if (values.get("way") or way(item)) == "weekly" else "picture"


def prepare(job, item: str, prompt: str) -> dict:
    from .. import records, runner

    held, ref, mode = look(), job.record["id"] if item == "card" else records.ref(job.record), _mode(item, job.settings)
    folder = commands.week_folder(job.record, item)
    folder.mkdir(parents=True, exist_ok=True)
    options = max(1, int(held["card"].get("options", 1))) if item == "card" else 1
    if mode == "new":
        first = make_first() if item == "card" else ""
        wait = bool(first) and not lock.has_own(item) and commands.weeks_own(job.record, item) is None
        kept = [path.name for n in (range(1, options + 1) if not wait else ()) for path in commands.begin_week(job.record, item, n)[1]]
        if item == "bulletin":
            mine = f"`{folder}` (bulletin.toml, and its templates in bulletin/)"
        else:
            mine = f"`{folder / (item + '.typ')}`" + (f" (and {item}-2.typ{' to ' + item + '-' + str(options) + '.typ' if options > 2 else ''}, one for each card you make)" if options > 1 else "")
        how = f"This church has {NAMES[item]} made new each week. "
        if wait:  # the kit's plain one is not put before the agent as if it were the church's
            how += (f"**Do this first. {first[0].lower()}{first[1:]}** If nobody can say yes to it in time, go on from it all the same: this week's card has a yes of its own.\n\n"
                    f"Then begin this week's from it: `uv run kit design week card {ref}`" + (f" (and with `--option 2`{' to ' + str(options) if options > 2 else ''})" if options > 1 else "")
                    + f". It is then {mine}, yours to change for this week. The church's own design in design/ stays as it is.")
        else:
            how += (f"This week's own design is {mine}, yours to change for this week. " + (
                "**It began as the kit's plain one, and not as a design of the church's**, which has none for it yet: do not hand it in looking like that. " if begins_plain(item) else
                "It began as a copy of the church's. ") + "The church's own design in design/ stays as it is." + (f"\n\n{first} Then begin this week's again from it: `uv run kit design week card {ref} --again`." if first else ""))
            if kept and not first:
                how += (f" It was begun before, and is kept as it was: {', '.join(kept)} may lack what has changed in design/ since. To begin it again from the design as it is now: "
                        f"`uv run kit design week {item} {ref} --again`.")
    else:
        how = (("This church has no card of its own yet, so its card is the kit's plain one, in the church's colours, with a new picture each week. " + make_first() if begins_plain(item) else
                "This church's card is designed once (design/templates/card.typ) and has a new picture each week.") + " Beyond that, your part this week is the picture alone: "
               "do not change the design. If the design itself should change, that is a change to the church's look, with a yes of its own (docs/design-language.md).")
    path = FOLDER / "language.md"
    language = path.read_text(encoding="utf-8").strip() if path.is_file() else "Nothing is written yet. docs/design-language.md says how the first talk with the church goes: have it before you make anything."
    examples = sorted(p.name for p in (FOLDER / "examples").glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg")) if (FOLDER / "examples").is_dir() else []
    values = {"how": how, "language": language, "ref": ref, "folder": str(folder), "options": options, "church": job.church["church"]["name"],
              "examples": (f"Look at the pictures in `{FOLDER / 'examples'}` first ({len(examples)}): they are ones the church chose. Match what they have in common."
                           if examples else "There are no examples yet: the church has not chosen any. What it says at approval is how they come."),
              "picture": {"weekly": "new each week", "none": "none: words alone"}.get(held["card"]["picture"], f"design/art/{held['card']['picture']}, every week"),
              "width": held["card"]["width"], "height": held["card"]["height"]}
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
    for n in range(1, options + 1):
        this = dict(base)
        if item == "card":
            art = commands.art_of(record, n)
            if art is None and n > 1:
                break
            if art is None and mode == "picture":
                raise runner.Refused([f"there is no picture for this sermon yet. Bring one in: uv run kit design picture FILE --for {record['id']} --is made|found|ours --from \"...\""])
            this["art"] = str(art) if art else None
        own = commands.weeks_own(record, item, n) if mode == "new" else None
        if mode == "new" and own is None:
            if n > 1:
                break
            raise runner.Refused([f"this week's own design is not there. Begin it: uv run kit design week {item} {record['id']}"])
        try:
            made = lock.make(item, this, template=own, settings=_settings(job, item))
        except engine.Stop as stop:
            raise runner.Refused([str(stop)]) from None
        if made.faults:
            raise runner.Refused([*((f"option {n}: {line}" if options > 1 else line) for line in made.faults),
                                  f"See it as it is, with every fault: uv run kit design show {item} --week {record['id']}"])
        out.append(made)
    if out[0].which == "instead":
        job.tell(out[0].said(item))
    if item == "card" and make_first():  # the person who says yes is the one who can see it
        job.tell(f"this church has {' and '.join(in_words())}, and no card of its own that each week's begins from, so this one was not made from any. Look whether it looks like the church: `uv run kit design status` says what to do")
    if words := list(dict.fromkeys(word for made in out for word in made.standing)):
        job.tell(f"these words on {NAMES[item]} are in none of the week's data: they are the agent's own, and the yes is to them too: " + ", ".join(f"\u201c{w}\u201d" for w in words[:30]))
    _say(job, item, out[0])
    return out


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
