"""Room to write."""

TITLE = "Notes"
ABOUT = "Ruled lines to write on, under the sermon's title and passage. They fill the page they are on, and in a folded bulletin any page that would be left empty."
SETTINGS = {
    "sermon": {"default": True, "about": "Whether the sermon's title, passage and preacher stand over the lines."},
    "lines": {"default": 0, "about": "How many lines. 0: as many as the page has room for."},
}


def draw(page, service, settings, job):
    page.heading(settings["title"])
    for line in service["lines"] if settings["sermon"] else ():
        if line.get("kind") == "sermon":
            page.line(line.get("title", ""), "subheading", keep_next=True)
            page.line(" \u00b7 ".join(filter(None, [line.get("passage"), line.get("led_by")])), "soft", keep_next=True, before=0)
    page.lines_to_write_on(settings["lines"])
