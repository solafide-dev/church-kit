"""The sermon's card, in the church's look: filled by code from the design the church said
yes to, or made new for the week by the agent and checked the same way."""

from __future__ import annotations

from kit import tools
from kit.design import weekly


def _keep(job, made) -> dict:
    target = job.folder / "card.png"
    made[0].drawn.pages[0].save(target)
    job.log(f"the card: {target}")
    for old in job.folder.glob("option-*.png"):
        old.unlink()
    others = []
    for n, other in enumerate(made[1:], 2):
        others.append(job.folder / f"option-{n}.png")
        other.drawn.pages[0].save(others[-1])
    if others:
        job.tell(f"{len(others) + 1} cards were made to choose from. The first is the sermon's; the other{'s are' if len(others) > 1 else ' is'} "
                 + ", ".join(str(p) for p in others) + f". When the person chooses another, that one is made the sermon's, and is the one that joins the collection: uv run kit set {job.record['id']} picture PATH")
    return {"picture": {"file": str(target)}}


def run(job) -> dict:
    return _keep(job, [weekly.by_code(job, "card")])


def prepare(job) -> dict:
    return weekly.prepare(job, "card", tools.prompt(job.tool))


def finish(job, text: str) -> dict:
    return _keep(job, weekly.finish(job, "card"))
