"""What the templates are given: the service, with everything about each line worked out, and
what the blocks without code show. A template then only says where things go."""

from __future__ import annotations

import re
from datetime import date, timedelta

from kit import contracts, records, services, songs

TOGETHER = ("creed", "confession", "prayer")  # kept on one page from the leader's first word, when they fit on one


def _words(parts: list[dict]) -> list[dict]:
    return [{"who": services.who(p), "all": services.peoples(p), "text": p.get("text", "").strip(), "verse": str(p.get("verse", "")), "direction": p.get("direction", "")} for p in parts]


def _line(line: dict, settings: dict, how: str, readings: str) -> dict:
    said = [v for v in (line.get("title"), line.get("passage")) if v and v.casefold() not in line["label"].casefold()]
    beside = said[1:]
    song = line.get("sings") or {}
    if how != "title":
        beside.append(services.in_hymnals(line, settings["hymnal"]))
    if settings["leaders"] or line.get("kind") == "sermon":
        beside.append(line.get("led_by"))
    posture, note = line.get("posture", ""), ""
    if posture and settings["posture"] == "words":
        note = f"({settings['postures'].get(posture, posture)})"
    elif posture == "stand" and settings["posture"] == "star":
        note = "*"
    words = line.get("words") or []
    if not (readings == "words" or not line.get("passage") or any(services.peoples(p) for p in words)):
        words = []
    parts = song.get("parts") or [] if how == "words" else []
    kept = {k: v for k, v in line.items() if isinstance(v, (str, int, float, bool)) and k != "notes"}
    return {**{k: "" for k in ("kind", "when", "title", "passage", "led_by", "direction", "posture", "version", "minutes")}, **kept,
            "detail": services.detail(line) if line.get("kind") == "section" else "".join(said[:1]),
            "beside": " \u00b7 ".join(filter(None, beside)), "note": note, "words": _words(words), "after": _words(line.get("after") or []),
            "parts": [{"name": songs.part_name(part), "lines": [] if again else part["lines"], "again": again} for part, again in parts],
            "credits": list(song.get("credits") or []) if parts else [],
            "together": line.get("kind") in TOGETHER and any(services.peoples(p) for p in words)}


def service_for(service: dict, settings: dict, how: str = "", readings: str = "") -> dict:
    """The service as a template has it. `lines` have everything worked out; every key is
    there, empty when nothing is known. The notes for those who serve are left out."""
    how, readings = how or settings["songs"], readings or settings["readings"]
    lines = [_line(line, settings, how, readings) for line in service["lines"]]
    small = []
    if any(line["note"] == "*" for line in lines):
        small.append("* " + settings["postures"].get("star", "Please stand, if you are able."))
    if named := services.translations([raw for raw, line in zip(service["lines"], lines) if line["words"]]):
        small.append(f"Scripture is from the {' and the '.join(named)}.")
    if how == "words" and (licence := services.licence(service, settings["ccli_licence"])):
        small.append(licence)
    return {"name": service["name"], "date": service["date"], "day": services.long_date(service["date"]), "times": services.times(service),
            **{k: service.get(k) or "" for k in ("place", "season", "theme")}, "serving": service.get("serving") or [],
            "lines": lines, "sermons": [line for line in lines if line["kind"] == "sermon"], "small": small}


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
    chosen = [without_notes(dict(r)) for r in held if not r.get("hidden")]
    if given["days"]:
        begin, end = sorted((date.fromisoformat(day), date.fromisoformat(day) + timedelta(days=given["days"])))
        chosen = [r for r in chosen if re.fullmatch(r"\d{4}-\d\d-\d\d", str(r.get(by, ""))) and begin <= date.fromisoformat(r[by]) <= end]
    chosen.sort(key=lambda r: (r.get(by) is None, str(r.get(by, "")), str(r.get("time", ""))), reverse=given["days"] < 0)
    chosen = chosen[:given["many"]] if given["many"] else chosen
    out = [{"label": filled(given["label"], r), "detail": filled(given["detail"], r), "words": filled(given["words"], r)} for r in chosen]
    return [{"kind": "rows", "rows": out}] if out else []


def sermon_of(service: dict) -> dict | None:
    """The sermon preached at a service: the one its line names, or the only one of its day."""
    named = [line["sermon"] for line in service["lines"] if line.get("sermon")]
    held = [r for r in records.every() if (r["id"] in named if named else r.get("date") == service["date"])]
    return held[0] if len(held) == 1 or named and held else None


def example(name: str, kind: str = "service"):
    """Something made up for a piece, in the shape its contract gives, so that a block that
    shows it can be looked at before the church has any."""
    about = contracts.pieces()[name]
    return _made_up(about.schema, about.title)


def _made_up(schema: dict, title: str):
    if "enum" in schema:
        return schema["enum"][0]
    for key in ("anyOf", "oneOf"):
        if schema.get(key):
            return _made_up(schema[key][0], title)
    kind = schema.get("type")
    kind = kind[0] if isinstance(kind, list) else kind
    if kind == "array":
        return [_made_up(schema.get("items", {}), f"{title} {n}") for n in (1, 2, 3)]
    if kind == "object":
        return {k: _made_up(v, k.replace("_", " ").capitalize()) for k, v in schema.get("properties", {}).items()}
    if kind in ("integer", "number"):
        return schema.get("minimum", 1)
    if kind == "boolean":
        return True
    if "^https" in schema.get("pattern", "") or title == "Url":
        return "https://example.org/example"
    if schema.get("format") == "date" or r"\d{4}-\d{2}" in schema.get("pattern", ""):
        return "2027-01-06"
    return f"{title}, made up"
