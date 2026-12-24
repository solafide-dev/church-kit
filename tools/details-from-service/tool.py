"""Take a sermon's title, passage and speaker from the order of service on its date."""

from __future__ import annotations

from kit import flows, records, runner, services


def run(job) -> dict:
    day, wanted = job.needs["date"], job.settings["service"].strip()
    held = [(records.ref(service), service["name"], services.sermon_details(line)) for service in records.on_date("service", day) for line in services.sermons(service)]
    if wanted:
        held = [h for h in held if h[1].casefold() == wanted.casefold()]
    if not held:
        named = f" named {wanted!r}" if wanted else ""
        raise runner.NotYet(f"there is no order of service{named} on {day} with a sermon in it")
    # The service it was read from before, if it was; or the one that what the sermon
    # already has points to: a title given when it was planned.
    before = (flows.ledger(job.record).get(job.step) or {}).get("showed") or {}
    if again := [h for h in held if h[0] in before]:
        held = again
    agrees = [sum(bool(v) and v == job.record.get(piece) for piece, v in details.items()) for _, _, details in held]
    choices = {tuple(details.values()): (ref, name) for (ref, name, details), n in zip(held, agrees) if n == max(agrees)}
    if len(choices) > 1:
        lines = "\n".join(f"  {name}: {', '.join(v for v in values if v) or 'no details'}" for values, (_, name) in choices.items())
        raise runner.NotYet(f"the services on {day} have different sermons. Ask the church which this one is:\n{lines}\n"
                            f'Then: uv run kit use details-from-service {job.record["id"]} --service "{next(iter(choices.values()))[1]}"')
    (values, (ref, name)), = choices.items()
    job.showed[ref] = flows.digest(job.record, ref)  # so the details are taken again when that line changes
    job.log(f"from the order of service: {name}")
    return dict(zip(("title", "passage", "speaker"), values))
