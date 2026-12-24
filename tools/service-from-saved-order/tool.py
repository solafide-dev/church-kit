"""Begin an order of service from one the church has saved."""

from __future__ import annotations

from kit import records, services


def start(job) -> list[dict]:
    saved = records.every(on="saved-order")
    if not saved:
        raise SystemExit("The church has no saved order yet. Save one from a service: uv run kit save-order SERVICE \"Sunday morning\".")
    wanted = str(job.args.get("order") or "").strip().casefold()
    found = [s for s in saved if not wanted or wanted in (s["name"].casefold(), s["id"])]
    if len(found) != 1:
        raise SystemExit(f"Say which saved order, with --order: {', '.join(s['name'] for s in saved)}.")
    pieces = services.begun_from(found[0], str(job.args["date"]), str(job.args.get("name") or "").strip())
    name = " ".join(pieces["name"].split()).casefold()
    if any(r.get("date") == pieces["date"] and " ".join(str(r.get("name")).split()).casefold() == name for r in job.records):
        raise SystemExit(f"{pieces['name']} on {pieces['date']} is begun already, and is left as it is. For another that day, give it a --name.")
    return [{"pieces": pieces}]
