"""A clip from its sound, in the church's look: filled by code from the design the church said
yes to, or designed for this clip by the agent and checked the same way; then drawn whole."""

from __future__ import annotations

from kit import tools
from kit.design import clips, weekly


def _whole(job, made) -> dict:
    video, cover = job.folder / "clip.mp4", job.folder / "cover.jpg"
    whole = clips.make(weekly.week(job, "clip"), made.drawn.source, video, job.folder, say=job.log, cover=cover)
    for line in whole.notes:
        job.log(f"note: {line}")
    return {"video": {"file": str(video)}, "cover": {"file": str(cover)}}


def run(job) -> dict:
    return _whole(job, weekly.by_code(job, "clip"))


def _timeline(phrases: list) -> str:
    """The words with their times, a phrase to a line, as a person reads them."""
    return "\n".join(f"{phrase[0][0][0]:6.2f} to {phrase[-1][-1][1]:6.2f}   {' / '.join(' '.join(word[2] for word in line) for line in phrase)}" for phrase in phrases)


def prepare(job) -> dict:
    week = weekly.week(job, "clip")
    made = weekly.prepare(job, "clip", tools.prompt(job.tool))
    sermon = {k: v for k, v in week["sermon"].items() if v}
    made["material"] = "\n\n".join([
        "## The clip\n\n" + "\n".join([f"- its title: {week['clip']['title']}", f"- how long: {week['clip']['length']:.1f} seconds", *(f"- the sermon's {k}: {v}" for k, v in sermon.items())]),
        "## What is said, and when\n\nIn seconds from where the clip begins. A line is a phrase that is seen together, / is where a row ends.\n\n" + _timeline(week["clip"]["phrases"]),
        "## Pictures there are\n\n" + ("\n".join([*([f"- the sermon's card: {week['card']} (clip.card)"] if week.get("card") else []), *(f"- {p} (clip.art[{n}])" for n, p in enumerate(week["art"]))]) or "None. A clip needs none.")])
    return made


def finish(job, text: str) -> dict:
    return _whole(job, weekly.finish(job, "clip")[0])
