"""The order of service, line by line."""

from kit import services, songs

TITLE = "The order of service"
ABOUT = "Every line of the service in order, with what the leader says and what everyone says told apart. Notes for those who serve are never printed."
SETTINGS = {
    "songs": {"default": "", "choices": ["", "title", "number", "words"], "about": "How songs are printed in this block. Empty: as the tool's own setting `songs` says."},
    "readings": {"default": "", "choices": ["", "reference", "words"], "about": "How readings are printed in this block. Empty: as the tool's own setting `readings` says."},
    "before": {"default": "Before the service", "about": "The heading over the lines that come before the service. Empty for none."},
    "after": {"default": "After the service", "about": "The heading over the lines that come after it. Empty for none."},
    "outside": {"default": True, "about": "Whether what comes before and after the service is printed."},
}
TOGETHER = ("creed", "confession", "prayer")  # kept on one page from the leader's first word, when they fit on one


def draw(page, service, settings, job):
    how, readings = settings["songs"] or job.settings["songs"], settings["readings"] or job.settings["readings"]
    page.heading(settings["title"])
    now, printed, stars = None, [], False
    for line in service["lines"]:
        when = line.get("when")
        if when and not settings["outside"]:
            continue
        if when != now:
            if when and settings[when]:
                page.section(settings[when])
            elif now == "before" and settings["before"] and line.get("kind") != "section":
                page.ornament()
            now = when
        detail = services.detail(line)
        if line.get("kind") == "section":
            page.section(line["label"], detail)
            if line.get("direction"):
                page.direction(line["direction"])
            continue
        song = line.get("sings") or {}
        if how != "title" and (where := services.in_hymnals(line, job.settings["hymnal"])):
            detail = "\n".join(filter(None, [detail, where])) if page.column else ", ".join(filter(None, [detail, where]))
        named = line.get("led_by") if job.settings["leaders"] or line.get("kind") == "sermon" else ""
        detail = (("\n" if page.column else " \u2013 ") if detail and named else "").join(filter(None, [detail, named]))
        note, posture = "", line.get("posture")
        if posture and job.settings["posture"] == "words":
            note = f"({job.settings['postures'].get(posture, posture)})"
        elif posture == "stand" and job.settings["posture"] == "star":
            note, stars = "*", True
        show_song = how == "words" and song.get("parts")
        words = line.get("words") or []
        show_words = words and (readings == "words" or not line.get("passage") or any(services.peoples(p) for p in words))
        after = line.get("after") or []
        page.item(line["label"], detail, note, more=bool(show_song or show_words or after or line.get("direction")))
        if line.get("direction"):
            page.direction(line["direction"])
        if show_words:
            page.spoken(words, together=line.get("kind") in TOGETHER and any(services.peoples(p) for p in words))
            printed.append(line)
        if after:
            page.spoken(after)
        if show_song:
            page.sung(song["parts"], songs.part_name)
            if song.get("credits"):
                page.small("\n".join(song["credits"]))
    small = []
    if stars:
        small.append("* " + job.settings["postures"].get("star", "Please stand, if you are able."))
    if named := services.translations(printed):
        small.append(f"Scripture is from the {' and the '.join(named)}.")
    if how == "words" and (licence := services.licence(service, job.settings["ccli_licence"])):
        small.append(licence)
    if small:
        page.small("\n".join(small), before=1.6, x=0)  # never alone on a page
