"""Take a sermon's title, passage and speaker from the order of service on its date."""

from __future__ import annotations

from kit import contracts, flows, records, runner, services


def run(job) -> dict:
    day, wanted = job.needs["date"], job.settings["service"].strip()
    held = [(records.sealed(records.ref(service)), service["name"], services.sermon_details(line)) for service in records.on_date("service", day) for line in services.sermons(service)]
    if wanted:
        held = [h for h in held if h[1].casefold() == wanted.casefold()]
    if not held:
        named = f" named {wanted!r}" if wanted else ""
        raise runner.NotYet(f"there is no order of service{named} on {day} with a sermon in it")
    # The service it was read from before, if it was; or the one that what the sermon
    # already has points to: a title given when it was planned.
    before = (flows.ledger(job.flow, job.record).get(job.step) or {}).get("showed") or {}
    if again := [h for h in held if h[0] in before]:
        held = again
    agrees = [sum(bool(v) and v == job.record.get(piece) for piece, v in details.items()) for _, _, details in held]
    choices = {tuple(details.values()): (ref, name) for (ref, name, details), n in zip(held, agrees) if n == max(agrees)}
    if len(choices) > 1:
        if contracts.kept("service") == "machine":  # what they are called stays on this machine: it is said, and not kept
            job.log(f"the services on {day} with a sermon: {', '.join(dict.fromkeys(name for _, name in choices.values()))}")
            raise runner.NotYet(f"the services on {day} have different sermons. Ask the church which this one is preached at, or for its title. "
                                f'Then: uv run kit set {job.record["id"]} title "..."')
        # The services by name, and nothing they say of anyone.
        names = list(dict.fromkeys(name for _, name in choices.values()))
        if len(names) == 1:
            raise runner.NotYet(f"{names[0]} on {day} has more than one sermon. Ask the church for this one's title, and give it as it is "
                                f'written there: uv run kit set {job.record["id"]} title "..."')
        raise runner.NotYet(f"the services on {day} have different sermons: {', '.join(names)}. Ask the church which this one is preached at. "
                            f'Then: uv run kit use details-from-service {job.record["id"]} --service "{names[0]}"')
    (values, (ref, name)), = choices.items()
    job.showed[ref] = flows.digest(job.record, ref)  # so the details are taken again when that line changes
    job.log(f"from the order of service: {name}")
    return dict(zip(("title", "passage", "speaker"), values))
