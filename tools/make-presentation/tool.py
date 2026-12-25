"""The slides of a service, in the church's look: every slide a picture, handed on as a
folder of pictures, a PDF and a PowerPoint file that holds the pictures."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

from kit import services, tools
from kit.design import weekly

FORMS = {"powerpoint": "presentation.pptx", "pdf": "presentation.pdf", "pictures": "pictures.zip"}


def powerpoint(pictures: list[Path], words: list[str], target: Path) -> Path:
    """A PowerPoint file with one picture to a slide, filling it. Each slide's words are in
    its notes, so that the person at the desk can find a slide by a word."""
    from pptx import Presentation
    from pptx.util import Emu

    deck = Presentation()
    deck.slide_width, deck.slide_height = Emu(12192000), Emu(6858000)  # 16 to 9
    blank = deck.slide_layouts[6]
    for path, said in zip(pictures, words):
        slide = deck.slides.add_slide(blank)
        slide.shapes.add_picture(str(path), 0, 0, deck.slide_width, deck.slide_height)
        if said:
            slide.notes_slide.notes_text_frame.text = said
    deck.save(str(target))
    return target


def write(made, folder: Path) -> dict[str, Path]:
    """Write what was drawn in each form. Returns the form's name and its file."""
    from kit.design import checks

    pictures = folder / "pictures"
    pictures.mkdir(parents=True, exist_ok=True)
    for old in pictures.glob("*.png"):
        old.unlink()
    paths = []
    for n, page in enumerate(made.drawn.pages, 1):
        paths.append(pictures / f"{n:03d}.png")
        page.save(paths[-1])
    (folder / FORMS["pdf"]).write_bytes(made.drawn.pdf)
    got = checks.read(made.drawn.pdf)
    words = [" ".join(w.seen for w in got.words if w.page == n and not w.shadow) for n in range(len(paths))]
    powerpoint(paths, words, folder / FORMS["powerpoint"])
    with zipfile.ZipFile(folder / FORMS["pictures"], "w", zipfile.ZIP_STORED) as held:
        for path in paths:
            held.write(path, path.name)
    return {name: folder / file for name, file in FORMS.items()}


def _first_slides(job) -> bool:
    """Whether this church has had no slides made for any other service yet."""
    from kit import records

    try:
        return not any(r.get("id") != job.record.get("id") and records.get(r, "presentation") for r in records.every(on="service"))
    except Exception:  # what cannot be read is said elsewhere; the reminder is then given
        return True


def _hand_on(job, made) -> dict:
    wanted = job.settings["hand_on"]
    if wanted not in FORMS:
        raise SystemExit(f"config/make-presentation.toml: `hand_on` is {wanted!r}. It is one of: {', '.join(FORMS)}.")
    files = write(made, job.folder)
    library = services.library_for(job.needs)
    service = services.whole(job.needs, library)
    high = made.drawn.pages[0].height
    job.log(f"{len(made.drawn.pages)} slides, each {made.drawn.pages[0].width} by {high}: the pictures in {job.folder / 'pictures'}, {files['pdf'].name} and {files['powerpoint'].name} beside them")
    said = ("the slides are pictures: a word cannot be changed in them at the desk. Put it right in the order of service or the song "
            "(uv run kit set, docs/orders-of-service.md) and the slides are made again in seconds")
    if _first_slides(job):  # the person who approves hears it once, and not every week
        job.tell(said)
    else:
        job.log(said)
    for line in (*services.not_in_library(job.needs, library), *services.gaps(service), *services.rights(service, job.settings["ccli_licence"], "config/make-presentation.toml")):
        job.tell(line)
    return {"presentation": {"file": str(files[wanted])}}


def run(job) -> dict:
    return _hand_on(job, weekly.by_code(job, "slides"))


def prepare(job) -> dict:
    return weekly.prepare(job, "slides", tools.prompt(job.tool))


def finish(job, text: str) -> dict:
    return _hand_on(job, weekly.finish(job, "slides")[0])
