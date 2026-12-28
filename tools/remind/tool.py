"""Who is reminded, and in what words: looked up when the reminder is due."""

from __future__ import annotations

from datetime import date

from kit import agreed, asking, people, records, tools
from kit.who_may import fold

ROLE = "Hi {name}, just a reminder that you're on {role} on {day}. Can't make it? Let me know."


def whom(settings: dict, record: dict) -> tuple[list[tuple[str, object]], dict, list[str]]:
    """Each one's name with the person who is written down by it (None: nobody is), what the blanks are, and what is missing."""
    services = asking._services(record)
    service = services[0] if services else {}
    day = date.fromisoformat(service["date"]) if service.get("date") else None
    blanks = {"role": settings["role"], "service": service.get("name", ""), "day": f"{day:%A}, {day:%B} {day.day}" if day else "", "time": service.get("time", "")}
    if settings["role"]:
        names = asking.on_the_day(settings["role"], record)
        if not names:
            when = f"on {blanks['day']}" if day else "at the next service"
            return [], blanks, [f"Nobody is written down for {settings['role']} {when}. Ask the church who it is, and then: uv run kit serving {service.get('date') or 'YYYY-MM-DD'} \"{settings['role']}\" \"NAME\""]
        found = [(n, match[0] if len(match := people.called(n)) == 1 else None) for n in names]
    elif settings["title"]:
        rules = agreed.table()
        found = [(p.name, p) for p in people.every() if fold(settings["title"]) in rules.counts(p.titles)]
    else:
        found = [(settings["person"], match[0] if len(match := people.called(settings["person"])) == 1 else None)]
    return found, blanks, [] if found else [f"Nobody has the title {settings['title']}."]


def prepare(job) -> dict:
    settings = job.settings
    if sum(bool(settings[k]) for k in ("role", "title", "person")) != 1:
        raise SystemExit("A reminder goes to one of these: a role, a title or a person. Write it on the step: with = { role = \"slides\" }")
    text = settings["message"].strip() or (ROLE if settings["role"] else "")
    if not text:
        raise SystemExit("Say what the reminder says: with = { person = \"...\", message = \"...\" }")
    found, blanks, lacks = whom(settings, job.record)
    if not found:
        raise SystemExit("\n".join(lacks))
    parts = []
    for name, person in found:
        said = text
        for blank, value in {**blanks, "name": name.split()[0]}.items():
            said = said.replace(f"{{{blank}}}", value)
        said = " ".join(said.split())
        parts.append(f"### {name}\n\n> {said}\n\n" + (f"uv run kit tell --to {person.id} \"{said}\"" if person and (person.ways or agreed.is_owner(person))
                                                      else f"There is no way to reach {name}: {'none is written down' if person else 'nobody is written down by that name'}. Tell the church, and ask how to reach them."))
    return {"instructions": tools.prompt(job.tool), "material": "\n\n".join(parts)}
