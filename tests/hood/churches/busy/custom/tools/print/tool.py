"""A step that cannot be done today, and says why."""

from kit import ROOT


def run(job) -> dict:
    if not (ROOT / "work" / "printer-is-on").exists():
        raise SystemExit("The printer is off.")
    return {}
