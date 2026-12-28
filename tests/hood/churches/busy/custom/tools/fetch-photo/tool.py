"""A step that waits for something that has not come."""

from kit import ROOT, runner


def run(job) -> dict:
    if not (ROOT / "work" / "photo.jpg").exists():
        raise runner.NotYet("nobody has sent the photo")
    return {}
