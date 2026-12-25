"""What the templates are given: the service, with everything about each line worked out, and
what the blocks without code show. A template then only says where things go."""

from __future__ import annotations

from kit import contracts, services, songs

TOGETHER = ("creed", "confession", "prayer")  # kept on one page from the leader's first word, when they fit on one


def _words(parts: list[dict]) -> list[dict]:
    return [{"who": services.who(p), "all": services.peoples(p), "text": p.get("text", "").strip(), "verse": str(p.get("verse", "")), "direction": p.get("direction", "")} for p in parts]


def _line(line: dict, settings: dict, how: str, readings: str) -> dict:
    said = [v for v in (line.get("title"), line.get("passage")) if v and v.casefold() not in line["label"].casefold()]
    beside = said[1:]
    song = line.get("sings") or {}
    if how == "first-line" and (song.get("parts") or line.get("hymnals") or song.get("hymnals")):
        # As a hymn board has it: the number in the book the people hold, and the song's first line, from its own words.
        first = next((text.strip() for part, _ in song.get("parts") or [] for text in part["lines"] if text.strip()), "")
        if first:  # in the place of the song's title; a passage beside it (a psalm that is sung) stays
            if said and said[0] != line.get("title"):
                beside.insert(0, said[0])  # the passage, where the label already holds the title
            said[:1] = [first.rstrip(",;:\u2014\u2013- ")]
        held = line.get("hymnals") or song.get("hymnals") or []
        book = settings["hymnal"].strip().casefold()
        mine = [h for h in held if h["book"].casefold() == book] if book else []
        beside.append(", ".join(str(h["number"]) for h in mine) if mine else ", ".join(f"{h['book']} {h['number']}" for h in held))
    elif how != "title":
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


# Something made up, to look at -------------------------------------------------------------------------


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
