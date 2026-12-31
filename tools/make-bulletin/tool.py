"""Print an order of service: a PDF, flat or folded, put together from the blocks the church
lists, in the look of the design it chose and what the church changed of it."""

from __future__ import annotations

import io
import json
from pathlib import Path

from kit import RESOURCES, WORK, bulletins, records, services, shown
from kit.design import Busy

from . import prepare as preparing, press


def _file(resources: Path, name: str) -> Path:
    """A file a block names: in resources/make-bulletin/, or a picture of the church's look in design/art/."""
    from kit import ROOT

    for folder in (resources, ROOT / "design" / "art"):
        if (folder / name).is_file() and (folder / name).resolve().is_relative_to(folder.resolve()):
            return folder / name
    raise SystemExit(f"there is no file {name!r} in resources/make-bulletin/ or in design/art/")


def _given(block: bulletins.Block, given: dict, service: dict, settings: dict, church: dict, resources: Path, extra: dict, made_up: bool) -> dict:
    """A block's settings as its template has them: files and codes as pictures it can print,
    and the data that a block without code shows."""
    out = dict(given)
    for key, spec in block.settings.items():
        if spec.get("is") == "file" and given[key]:
            path = _file(resources, given[key])
            name = "files/" + given[key].replace("\\", "/").removeprefix("./")
            extra[name] = path.read_bytes()
            out[key] = f"/{name}"
        elif spec.get("is") == "qr" and given[key]:
            name = f"made/code-{len(extra)}.svg"
            extra[name] = press.code(given[key])
            out[key] = f"/{name}"
    if block.name == "text":
        if not (given["text"].strip() or given["file"] or given["picture"] or given["qr"]):
            raise SystemExit("a block of standing text has no `text`, `file`, `picture` or `qr`, so there is nothing to print")
        out["text"] = _file(resources, given["file"]).read_text(encoding="utf-8") if given["file"] else given["text"]
    if block.name == "piece":
        holder = service if given["of"] == "service" else shown.sermon_of(service)
        if made_up and not (holder or {}).get(given["piece"]):
            holder = {given["piece"]: preparing.example(given["piece"])}
        out["shown"] = shown.piece(given, holder)
    if block.name == "records":
        held = records.every(on=given["type"])
        out["shown"] = shown.rows(given, service["date"], held)
        if made_up and not out["shown"]:
            from kit import contracts

            pieces = [p for p in contracts.types()[given["type"]].pieces if contracts.pieces()[p].schema]
            out["shown"] = shown.rows({**given, "days": 0}, service["date"], [{p: preparing.example(p) for p in pieces}] * 2)
    return out


def _segments(blocks: list[tuple[bulletins.Block, dict]], usual: int) -> list[dict]:
    """The blocks as runs of pages. A cover that is a page by itself, a block that begins one
    and a block with another number of columns each begin a run."""
    out: list[dict] = []
    begin = lambda kind, columns: out.append({"kind": kind, "columns": columns, "blocks": [], "side": []})
    for n, (block, given) in enumerate(blocks):
        columns = given["columns"] or usual
        cover = block.name == "cover" and given["size"] == "page"
        if cover:
            begin("cover", 1)
        elif given["page"] == "side":
            if not out or out[-1]["kind"] == "cover":
                begin("page", next((g["columns"] or usual for _, g in blocks[n + 1:] if g["page"] != "side"), usual))
            out[-1]["side"].append(n)
            continue
        elif given["page"] == "back" and not (out and out[-1]["kind"] == "back" and out[-1]["columns"] == columns):
            begin("back", columns)
        elif given["page"] == "new" or not out or out[-1]["kind"] == "cover" or given["page"] == "" and out[-1]["columns"] != columns:
            # What only stands beside the page so far is beside this block.
            if not (out and out[-1]["kind"] == "page" and out[-1]["side"] and not out[-1]["blocks"]):
                begin("page", columns)
        out[-1]["blocks"].append(n)
    return [s for s in out if s["kind"] != "back"] + [s for s in out if s["kind"] == "back"]


def _body(segments: list[dict], paths: list[str], paper: str) -> str:
    """The file that puts the blocks on their pages."""
    lines = ['#import "/kit.typ": *', f"#import {json.dumps('/' + paper)} as _paper",
             *(f"#import {json.dumps('/' + path)} as _t{n}" for n, path in enumerate(dict.fromkeys(paths))), "#let _blocks = _data.blocks"]
    at = {path: n for n, path in enumerate(dict.fromkeys(paths))}
    call = lambda n, columns: f"_placed(_blocks.at({n}), {columns}, _t{at[paths[n]]}.draw(_data.services.at(_blocks.at({n}).service), _blocks.at({n}), church))"
    blanks = '#for _ in range(int(sys.inputs.at("blank", default: "0"))) { _segment(_paper, kind: "blank", []) }'
    for number, s in enumerate(segments, 1):
        if s["kind"] == "back" and blanks not in lines:
            lines.append(blanks)
        side = "none" if not s["side"] else "{ " + "; v(1.5 * size); ".join(call(n, 1) for n in s["side"]) + " }"
        lines.append(f"#_segment(_paper, n: {number}, kind: \"{s['kind']}\", columns: {s['columns']}, side: {side}, {{\n  " + "\n  ".join(call(n, s["columns"]) for n in s["blocks"]) + "\n})")
    return "\n".join(lines) + "\n"


def bulletin(service: dict, church: dict, settings: dict, resources: Path, target: Path, log=print, made_up: bool = False, quick: bool = False,
             alter=None, ground: bool = False) -> tuple[Path, list[str], press.Printed]:
    """Write the service's bulletin to `target`. Hands back what a person should know of it.
    `alter` changes what the templates are given, and `ground` prints the pages a second time
    without their words: both are for the checks of a design (kit/design/)."""
    try:
        design, blocks = bulletins.design(settings.get("design") or bulletins.chosen(), settings), bulletins.listed(settings)
        sheets, templates = bulletins.stylesheets(settings, design), bulletins.templates(settings, design)
        page, sizes, style = press.shape(design, settings)
    except ValueError as err:
        raise SystemExit(str(err) if str(err).startswith(("custom/", "config/", "design/", "the bulletin")) else f"config/make-bulletin.toml: {err}") from None
    fonts, letters, told = press.families(design["fonts"], resources)
    colours, more = press.colours(design, church, settings)
    told += more
    extra: dict[str, bytes] = {}
    picture, said = services.logo(church, settings.get("logo") or "", (".svg", ".png", ".jpg", ".jpeg"), "bulletin")
    if picture and not press.shows_on_white(picture):
        picture, said = None, f"no logo: {picture.name} is too light to show on white paper. Put a dark one in design/art/ and name it as `logo` under [bulletin] in design/design.toml"
    if said:
        log(said)
    if picture:
        extra["made/logo" + picture.suffix.lower()] = picture.read_bytes()

    ready, versions, kept, begins = [], {}, [], ""
    for block, given in blocks:
        try:
            laid = _given(block, given, service, settings, church, resources, extra, made_up)
        except Busy:
            raise
        except SystemExit as err:
            raise SystemExit(f"The bulletin's block {block.name!r}: {err}") from None
        if block.name in ("piece", "records") and not laid["shown"] or block.name == "serving" and not service.get("serving"):
            begins = begins or (given["page"] if given["page"] == "new" else "")  # nothing to print, and no empty page for it: what follows begins the page
            continue
        if begins and given["page"] != "side":
            given, begins = {**given, "page": given["page"] or begins}, ""
        kept.append((block, given))
        which = (given.get("songs", ""), given.get("readings", "")) if block.name == "order" else ("", "")
        versions.setdefault(which, len(versions))
        ready.append({**laid, "service": versions[which], "is": block.name})
    if not kept:
        raise SystemExit("The bulletin was not made: none of its blocks has anything to print for this service.")
    blocks = kept
    prepared = [preparing.service_for(service, settings, *which) for which in versions or {("", ""): 0}]
    segments = _segments(blocks, style["columns"])
    paths = [bulletins._where(templates.get(block.name, block.template)) for block, _ in blocks]
    title = f"{service['name']}, {services.long_date(service['date'])}"
    reads = {kind: shown.read(kind) for block, _ in blocks for kind in block.reads}
    data = {"title": title, "service": prepared[0], "services": prepared, "blocks": ready, "records": reads, "page": page,
            "church": {**{k: v for k, v in church["church"].items() if isinstance(v, (str, int, float, bool))}, "logo": f"/made/logo{picture.suffix.lower()}" if picture else ""},
            "settings": {k: v for k, v in settings.items() if k not in ("blocks", "design", *bulletins.PARTS)},
            "design": {"colors": colours, "style": style, "looks": design["looks"]}, "fonts": fonts, "letters": press.ranges(letters) if bulletins.own(settings) else ""}
    text = {k: press.writable(data[k], letters) for k in ("title", "church", "service", "services", "blocks", "records")}
    whole = {**data, **text}
    if alter is not None:
        whole = alter(whole)
    printed = press.print_pages(whole, _body(segments, paths, bulletins._where(templates["page"])), extra,
                                [templates["page"], *(templates.get(b.name, b.template) for b, _ in blocks)], sheets, sizes, settings["layout"], press.fonts_in(resources)[0], quick, ground)
    count, (_, to_sheet) = printed.count, press.LAYOUTS[settings["layout"]]
    if settings["layout"] == "threefold" and count > 6:
        raise SystemExit(f"The bulletin's words take {count} panels, and a sheet folded in three has 6. Print fewer words (`songs = \"title\"`, `readings = \"reference\"`), leave out a block, "
                         "let the type be smaller (`size` in [style]), use larger paper (`paper = \"legal\"`), or make it a booklet (`layout = \"folded\"`).")
    target.write_bytes(printed.pages if settings["layout"] == "flat" else press.on_sheets(printed, settings, page, title))
    many = lambda n, what: f"{n} {what}{'s' if n != 1 else ''}"
    paper = -(-count // to_sheet)
    log(many(count, "panel" if settings["layout"] == "threefold" else "page") + {
        "flat": "", "folded": f", on {many(paper, 'sheet')}: print on both sides, flipped on the short edge, and fold",
        "threefold": f", on {many(paper, 'sheet')}: print on both sides, flipped on the short edge, and fold in three, the left panel of the outside inwards",
        "half": ", each twice on its side of the sheet: print on both sides, flipped on the short edge, and cut down the middle"}[settings["layout"]])
    return target, [*told, *printed.said], printed


def prints_songs(settings: dict) -> bool:
    """Whether any block prints the words of the songs."""
    return any(given.get("block") == "order" and (given.get("songs") or settings["songs"]) == "words" for given in settings["blocks"])


def run(job) -> dict:
    """By code: the church's design when its yes holds and the week fits it, else the kit's own."""
    from kit.design import weekly

    return _keep(job, weekly.by_code(job, "bulletin"))


def prepare(job) -> dict:
    from kit import tools
    from kit.design import weekly

    return weekly.prepare(job, "bulletin", tools.prompt(job.tool))


def finish(job, text: str) -> dict:
    from kit.design import weekly

    return _keep(job, weekly.finish(job, "bulletin")[0])


def _keep(job, made) -> dict:
    target = job.folder / "bulletin.pdf"
    # What a block shows of the church's own is on the record, whatever the task itself needs.
    held = {**{k: v for k, v in job.record.items() if k.startswith("custom-")}, **job.needs}
    service = services.whole(held, services.library_for(held))
    lyrics = prints_songs(job.settings)
    target.write_bytes(made.drawn.sheets)
    for line in (*services.not_in_library(job.needs, services.library_for(job.needs)), *services.gaps(service, songs=lyrics),
                 *(services.rights(service, job.settings["ccli_licence"], "config/make-bulletin.toml") if lyrics else ())):
        job.tell(line)
    return {"bulletin": {"file": str(target)}}


# Looking at a design before there is a service -----------------------------------------------------------


def made_up(which: str = "full") -> dict:
    """A service nobody held: a full liturgy, with something of every sort in it, or a short one."""
    service = json.loads((Path(__file__).parent / "examples" / f"{which}.json").read_text(encoding="utf-8"))
    return services.whole({**service, "passage_words": services.find_words(service["lines"], "bsb")[0]})


def example(settings: dict, church: dict, which: str = "full", log=print) -> list[Path]:
    """`churchkit make bulletin --example`: the bulletin of a made-up service, and a picture
    of each side of it."""
    from PIL import Image

    folder = WORK / "_example"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("bulletin*"):
        old.unlink()
    target, told, printed = bulletin(made_up(which), church, settings, RESOURCES / "make-bulletin", folder / "bulletin.pdf", log, made_up=True)
    page, _, _ = press.shape(bulletins.design(settings.get("design") or bulletins.chosen(), settings), settings)
    out = [target]
    for n, picture in enumerate(press.on_sheets(printed, settings, page, "Example", form="png"), 1):
        out.append(folder / f"bulletin-{n}.png")
        Image.open(io.BytesIO(picture)).convert("RGB").save(out[-1])
    for line in told:
        log(f"note: {line}")
    return out


def trial(settings: dict) -> list[str]:
    """For `churchkit check`: print what the church made with the made-up service. Raises SystemExit
    with what is wrong. A block or a design that is made and not used yet is tried too."""
    import tempfile

    from kit.settings import settings as church

    used = {b.get("block") for b in settings["blocks"]}
    ways = [settings, *({**settings, "blocks": [{"block": n}], "layout": "flat"} for n in bulletins.blocks() if n.startswith("custom-") and n not in used)]
    said: list[str] = []
    with tempfile.TemporaryDirectory() as folder:
        for way in ways:
            _, told, _ = bulletin(made_up(), church(), way, RESOURCES / "make-bulletin", Path(folder) / "trial.pdf", lambda _: None, made_up=True, quick=True)
            said += told
    return list(dict.fromkeys(said))
