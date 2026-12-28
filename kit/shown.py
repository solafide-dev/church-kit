"""What the blocks of a bulletin show of the church's data without code: a piece, or a list of
records. It is worked out here and not in the tool, because the kit also goes by it: when any
of it changes, what was printed is out of date (`digests`)."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from . import CONFIG, CUSTOM, CUSTOM_PREFIX, RESOURCES, ROOT, contracts, records, services


def without_notes(value):
    """What the church keeps, without the notes for those who prepare and serve, wherever they
    are in it: they are private, and never printed."""
    if isinstance(value, dict):
        return {k: without_notes(v) for k, v in value.items() if k != "notes"}
    return [without_notes(v) for v in value] if isinstance(value, list) else value


# Data shown without code ----------------------------------------------------------------------------


def written(value) -> str:
    """A value as it is printed: a date and a time written out, a list with commas."""
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, list):
        return ", ".join(written(v) for v in value)
    if isinstance(value, dict):
        return str(value.get("label") or value.get("title") or value.get("name") or value.get("url") or ", ".join(written(v) for v in value.values()))
    text = str(value)
    if re.fullmatch(r"\d{4}-\d\d-\d\d", text):
        try:
            return services.long_date(text)
        except ValueError:
            return text
    return services.clock(text) if re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", text) else text


def filled(pattern: str, held: dict) -> str:
    """"{date}, {place}" with what is held in place of each name. The commas and dots round one
    that is not there go with it."""
    def one(m) -> str:
        value = held
        for key in m[1].split("."):
            value = value.get(key) if isinstance(value, dict) else None
        return written(value) if value not in (None, "", [], {}) else "\0"

    text = re.sub(r"\{([^{}]*)\}", one, pattern)
    between = r"[ ,;:\u00b7\-]*"
    text = re.sub(rf"(?:{between}\(?\0\)?)+{between}$|^(?:{between}\(?\0\)?)+{between}", "", text)
    text = re.sub(rf"\(?\0\)?{between}", "", text)
    return text.replace("\0", "").strip()


def _link(value) -> dict | None:
    if isinstance(value, dict) and isinstance(value.get("url"), str):
        return {"url": value["url"], "label": str(value.get("label") or value.get("title") or value["url"])}
    return None


def seen(record: dict) -> dict:
    """A record as a block may show it. Of a sermon that is what the website shows of it: never a
    copy the church keeps to itself, nor what the kit notes for itself, and nothing at all of one
    that a person has hidden. Of anything else, all but the notes."""
    if not records.is_sermon(record):
        return without_notes({k: v for k, v in record.items() if k not in ("sources", "history", "from")})
    if records.hidden(record):
        return {}
    held = {k: v for k, v in record.items() if k == "id" or k in of_a_sermon() or k.startswith(CUSTOM_PREFIX)}
    if "media" in held:
        held["media"] = [copy for copy in held["media"] if copy.get("play") is not False]
    return without_notes(held)


def of_a_sermon() -> tuple[str, ...]:
    """The kit's own pieces of a sermon that may be shown: those the website reads, and what
    was posted for everyone."""
    from . import tools

    return (*tools.get("make-website").reads, "posts", "ai_content")


def piece(given: dict, holder: dict | None) -> list[dict]:
    """What a block with `piece` shows: the same shapes as on the website, and tables."""
    held = {} if not holder else seen(holder) if given["of"] == contracts.SERMON else without_notes(dict(holder))
    value = held.get(given["piece"])
    if value in (None, "", [], {}):
        return []
    if _link(value):
        return [{"kind": "links", "links": [_link(value)]}]
    if isinstance(value, dict):
        value = [value] if given["label"] else [{"name": k.replace("_", " ").capitalize(), "value": v} for k, v in value.items()]
    if not isinstance(value, list):
        return [{"kind": "text", "paragraphs": [p.strip() for p in written(value).split("\n\n") if p.strip()]}]
    if all(_link(v) for v in value):
        return [{"kind": "links", "links": [_link(v) for v in value]}]
    if not all(isinstance(v, dict) for v in value):
        return [{"kind": "list", "items": [written(v) for v in value]}]
    first = next(iter(value[0]))
    label = given["label"] or "{" + first + "}"
    used = re.findall(r"\{([^{}]*)\}", label)
    detail = lambda v: filled(given["detail"], v) if given["detail"] else ", ".join(written(x) for k, x in v.items() if k not in used)
    return [{"kind": "rows", "rows": [{"label": filled(label, v), "detail": detail(v), "words": ""} for v in value]}]


def rows(given: dict, day: str, held: list[dict]) -> list[dict]:
    """What a block with `type` lists: the records of that type, in order."""
    by = given["by"]
    chosen = [seen(r) for r in held if not records.hidden(r)]
    if given["days"]:
        begin, end = sorted((date.fromisoformat(day), date.fromisoformat(day) + timedelta(days=given["days"])))
        chosen = [r for r in chosen if re.fullmatch(r"\d{4}-\d\d-\d\d", str(r.get(by, ""))) and begin <= date.fromisoformat(r[by]) <= end]
    chosen.sort(key=lambda r: (r.get(by) is None, str(r.get(by, "")), str(r.get("time", ""))), reverse=given["days"] < 0)
    chosen = chosen[:given["many"]] if given["many"] else chosen
    out = [{"label": filled(given["label"], r), "detail": filled(given["detail"], r), "words": filled(given["words"], r)} for r in chosen]
    return [{"kind": "rows", "rows": out}] if out else []


def read(kind: str) -> list[dict]:
    """The records of a type as a block's template has them (`reads`)."""
    return [seen(r) for r in records.every(on=kind) if not records.hidden(r)]


def sermon_of(service: dict) -> dict | None:
    """The sermon preached at a service: the one its line names, or the only one of its day."""
    named = [line["sermon"] for line in service.get("lines") or [] if line.get("sermon")]
    if named:
        path = records.path_for(named[0])
        return records.read(named[0]) if path.exists() else None
    held = [r for r in records.every() if service.get("date") and r.get("date") == service["date"]]
    return held[0] if len(held) == 1 else None


# When it changes --------------------------------------------------------------------------------------

WORDS = "blocks"  # the words, files and settings the church gave its blocks
LOOK = "look:"  # and the tool's name: its settings, and what else of the church's own decides how it looks


def is_own(what: str) -> bool:
    """Whether a mark is of what the church chose, and of nothing that any record holds."""
    return what == WORDS or what.startswith(LOOK)


def look_of(tool) -> list[str]:
    """What a step on a service notes of how the thing it makes looks: [] for a job the
    agent does by the kit's own words, which has no look of its own."""
    return [LOOK + tool.name] if tool.kind == "program" or tool.custom or tool.item else []


def _digest(held) -> str:
    return hashlib.sha256(json.dumps(held, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()[:10]


def _blocks(values: dict) -> list[tuple]:
    """The blocks of these settings, each with its own whole. A command asks this many times over,
    so what was read is kept for as long as nothing it was read from changes."""
    own = CUSTOM / "blocks"
    stamp = tuple((p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in sorted(own.glob("*.t*"))) if own.is_dir() else ()
    return _listed(json.dumps(values.get("blocks") or [], sort_keys=True, default=str), stamp, id(contracts.types()), id(contracts.pieces()))


@lru_cache(maxsize=16)
def _listed(blocks: str, *_stamp) -> list[tuple]:
    from . import bulletins

    try:
        return bulletins.listed({"blocks": json.loads(blocks)})
    except ValueError:  # `churchkit check` says what is wrong with them
        return []


def others(values: dict) -> list[str]:
    """What the blocks of these settings show beside the service's own pieces, each as a step
    notes it: "custom-event/*" for records of a type, "sermon/*" for the sermon preached that
    day, and `WORDS`."""
    out = [WORDS] if values.get("blocks") else []
    for block, given in _blocks(values):
        out += [f"{given['type']}/*"] if block.name == "records" else []
        out += ["sermon/*"] if block.name == "piece" and given["of"] == contracts.SERMON else []
        out += [f"{kind}/*" for kind in block.reads]
    return list(dict.fromkeys(out))


def digest(service: dict, what: str, values: dict) -> str:
    """A mark of that which changes when what is printed of it does. An event that no block
    prints for this service, moved, changes nothing."""
    held: list = []
    if what == WORDS:
        for block, given in _blocks(values):
            files = [given[key] for key, spec in block.settings.items() if given.get(key) and (spec.get("is") == "file" or block.name == "text" and key == "file")]
            paths = [next((p for p in (RESOURCES / "make-bulletin" / name, ROOT / "design" / "art" / name) if p.is_file()), RESOURCES / "make-bulletin" / name) for name in files]
            held.append([{k: v for k, v in given.items() if v != block.settings[k]["default"]}, block.name, [_file(p) for p in paths]])
        return _digest(held) if held else ""
    if what.startswith(LOOK):
        return _digest(_look(what.removeprefix(LOOK), values))
    kind = what.partition("/")[0]
    for block, given in _blocks(values):
        if block.name == "piece" and given["of"] == contracts.SERMON == kind:
            held.append(piece(given, sermon_of(service)))
        elif block.name == "records" and given["type"] == kind:
            held.append(rows(given, service["date"], records.every(on=kind)) if service.get("date") else [])
        elif kind in block.reads:  # its template may print anything of them
            held.append([{p: r[p] for p in ("id", *contracts.types()[kind].pieces) if p in r} for r in read(kind)])
    return _digest(held) if any(held) else ""


def _file(path: Path) -> str:
    """A file as a few letters; "" for one that is not there."""
    return _bytes(path, path.stat().st_mtime_ns, path.stat().st_size) if path.is_file() else ""


@lru_cache(maxsize=256)
def _bytes(path: Path, when: int, size: int) -> str:
    held = path.read_bytes()
    if path.suffix in (".typ", ".py", ".toml", ".md", ".txt", ".svg"):  # git may end its lines another way on another machine
        held = held.replace(b"\r\n", b"\n")
    return hashlib.sha256(held).hexdigest()[:16]


def _look(name: str, values: dict) -> list:
    """All that the church chose or made for how a tool's work looks, but the words of a
    bulletin's blocks: the tool's settings, and, for one that makes a file or is the church's
    own, the church's name, colours and logo, and its own files for it. What comes with the
    kit is not in it: an update makes nothing again that was approved."""
    from . import bulletins, tools
    from .settings import settings as church

    tool = tools.every().get(name)
    if tool is None:
        return [name]
    spec = tool.settings
    chosen = {k: v for k, v in values.items() if k in spec and k != "blocks" and v != spec[k].get("default")}
    known = contracts.pieces()
    if not tool.custom and not any(known[p].kept == "work" for p in tool.contract.can_give if p in known):
        return [chosen]  # it finds words, and nothing of the church's look is in them
    held = church()
    branding = held.get("branding") or {}
    from . import design as look, services

    item = look.item_of(name)
    try:
        logo = services.logo(held, values.get("logo") or "", (".svg", ".png", ".jpg", ".jpeg"), item)[0]
    except SystemExit:
        logo = None
    files = {logo} if logo else set()
    if item in ("card", "slides", "clip"):
        files |= {look.folder() / "design.toml", look.folder() / "templates" / look.source_of(item)}
    if name == "make-bulletin":
        files |= _bulletins(values)
    else:
        folders = [RESOURCES / name, *([tool.folder] if tool.custom else [])]
        files |= {CONFIG / f"{name}.prompt.md", *(p for f in folders if f.is_dir() for p in f.rglob("*") if p.is_file() and "__pycache__" not in p.parts)}
    own = _with_what_they_read({p for p in files if p.is_relative_to(ROOT) and not p.is_relative_to(bulletins.TOOL)})
    return [chosen, {k: v for k, v in (held.get("church") or {}).items() if k != "timezone"}, branding.get("colors") or {},
            sorted((p.relative_to(ROOT).as_posix(), _file(p)) for p in own)]


def _bulletins(values: dict) -> set[Path]:
    """The files that draw a bulletin: its design, stylesheets, templates, blocks and fonts."""
    from . import bulletins

    files: set[Path] = set()
    try:
        design = bulletins.design(values.get("design") or bulletins.chosen(), values)
        files |= {ROOT / "design" / "bulletin.toml", *bulletins.stylesheets(values, design), *bulletins.templates(values, design).values(), *(block.template for block, _ in _blocks(values))}
    except ValueError:  # `churchkit check` says what is wrong
        pass
    fonts = ROOT / "design" / "fonts"
    return {p for p in files if p.is_file()} | ({p for p in fonts.glob("*") if p.suffix.lower() in (".ttf", ".otf", ".ttc", ".otc")} if fonts.is_dir() else set())


def _with_what_they_read(files: set[Path]) -> set[Path]:
    """The files, and each file that a template or a stylesheet among them names."""
    out, new = set(), {p.resolve() for p in files}
    while new:
        path = new.pop()
        out.add(path)
        if path.suffix != ".typ" or not path.is_file():
            continue
        for name in re.findall(r'"([^"\n]+\.[A-Za-z0-9]{2,5})"', path.read_text(encoding="utf-8", errors="replace")):
            other = (ROOT / name.lstrip("/") if name.startswith("/") else path.parent / name).resolve()
            if other.is_file() and other.is_relative_to(ROOT.resolve()) and other not in out:
                new.add(other)
    root = ROOT.resolve()
    return {ROOT / p.relative_to(root) for p in out if p.is_relative_to(root)}


def known(what: str) -> bool:
    """Whether what is on this machine can say that it changed. Records of a type that is kept
    on one machine alone are not here on another."""
    kind = what.partition("/")[0]
    return is_own(what) or contracts.kept(kind) == "repository" or bool(records.files(kind))
