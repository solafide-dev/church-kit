"""Take a sermon's title, passage and speaker from the order of service on its date."""

from __future__ import annotations

from kit import records, services


def run(job) -> dict:
    day, wanted = job.needs["date"], job.settings["service"].strip()
    held = [(service["name"], services.sermon_details(line)) for service in records.on_date("service", day) for line in services.sermons(service)]
    if wanted:
        held = [(name, details) for name, details in held if name.casefold() == wanted.casefold()]
    if not held:
        named = f" named {wanted!r}" if wanted else ""
        raise SystemExit(f"There is no order of service{named} on {day} with a sermon in it yet. The sermon's details are read from it once it is here.")
    # What the sermon already has can say which it is: a title given when it was planned.
    agrees = [sum(bool(v) and v == job.record.get(piece) for piece, v in details.items()) for _, details in held]
    choices = {tuple(details.values()): name for (name, details), n in zip(held, agrees) if n == max(agrees)}
    if len(choices) > 1:
        lines = "\n".join(f"  {name}: {', '.join(v for v in values if v) or 'no details'}" for values, name in choices.items())
        raise SystemExit(f"The services on {day} have different sermons. Ask the church which this one is:\n{lines}\n"
                         f'Then: uv run kit use details-from-service {job.record["id"]} --service "{next(iter(choices.values()))}"')
    (values, name), = choices.items()
    job.log(f"from the order of service: {name}")
    return dict(zip(("title", "passage", "speaker"), values))
