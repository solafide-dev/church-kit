"""What the blocks of a bulletin show of the church's data without code: a piece, or a list of
records. It is worked out here and not in the tool, because the kit also goes by it: when any
of it changes, what was printed is out of date (`digests`)."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import date, timedelta

from . import RESOURCES, contracts, records, services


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


def piece(given: dict, holder: dict | None) -> list[dict]:
    """What a block with `piece` shows: the same shapes as on the website, and tables."""
    value = without_notes(holder or {}).get(given["piece"])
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
    chosen = [without_notes(dict(r)) for r in held if not records.hidden(r)]
    if given["days"]:
        begin, end = sorted((date.fromisoformat(day), date.fromisoformat(day) + timedelta(days=given["days"])))
        chosen = [r for r in chosen if re.fullmatch(r"\d{4}-\d\d-\d\d", str(r.get(by, ""))) and begin <= date.fromisoformat(r[by]) <= end]
    chosen.sort(key=lambda r: (r.get(by) is None, str(r.get(by, "")), str(r.get("time", ""))), reverse=given["days"] < 0)
    chosen = chosen[:given["many"]] if given["many"] else chosen
    out = [{"label": filled(given["label"], r), "detail": filled(given["detail"], r), "words": filled(given["words"], r)} for r in chosen]
    return [{"kind": "rows", "rows": out}] if out else []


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


def _digest(held) -> str:
    return hashlib.sha256(json.dumps(held, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()[:10]


def _blocks(values: dict) -> list[tuple]:
    from . import bulletins

    try:
        return bulletins.listed(values)
    except ValueError:  # `kit check` says what is wrong with them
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
            paths = [RESOURCES / "make-bulletin" / name for name in files]
            held.append([{k: v for k, v in given.items() if v != block.settings[k]["default"]}, block.name, [hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "" for p in paths]])
        return _digest(held) if held else ""
    kind = what.partition("/")[0]
    for block, given in _blocks(values):
        if block.name == "piece" and given["of"] == contracts.SERMON == kind:
            held.append(piece(given, sermon_of(service)))
        elif block.name == "records" and given["type"] == kind:
            held.append(rows(given, service["date"], records.every(on=kind)) if service.get("date") else [])
        elif kind in block.reads:  # its template may print anything of them
            held.append([without_notes({p: r[p] for p in ("id", *contracts.types()[kind].pieces) if p in r}) for r in records.every(on=kind)])
    return _digest(held) if any(held) else ""


def of_others(showed: dict | None) -> dict:
    """Of what a step noted that it showed, what is not on the record itself."""
    return {p: d for p, d in (showed or {}).items() if p == WORDS or p.endswith("/*")}


def known(what: str) -> bool:
    """Whether what is on this machine can say that it changed. Records of a type that is kept
    on one machine alone are not here on another."""
    kind = what.partition("/")[0]
    return what == WORDS or contracts.kept(kind) == "repository" or bool(records.files(kind))
