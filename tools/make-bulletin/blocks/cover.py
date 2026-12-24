"""The church, the service and its day."""

from kit import services

TITLE = "Cover"
ABOUT = "The church's logo and name, the service's name, its date and times, and its place, season and theme. A page of its own, or the head of the first page."
SETTINGS = {
    "size": {"default": "head", "choices": ["head", "page"], "about": "\"head\": at the top of the first page, with the rest after it. \"page\": a page of its own."},
    "logo": {"default": True, "about": "Whether the church's logo is on it."},
    "picture": {"default": "", "about": "A picture for a cover that is a page of its own: a file in resources/make-bulletin/."},
    "text": {"default": "", "about": "Words of the church's own under the rest: a verse, or a line of welcome."},
}


def draw(page, service, settings, job):
    whole = settings["size"] == "page"
    if whole:
        page.new_page(down=page.design["cover"]["down"], frame=True, number=False)
    if settings["logo"] and job.logo:
        page.picture(job.logo, tall=7 if whole else 4.5, keep_next=True)
    big = "cover-" if whole else ""
    page.line(job.church, f"{big}church", keep_next=True)
    page.line(service["name"], f"{big}name", keep_next=True)
    if whole or page.design["cover"].get("ornament"):
        page.ornament()
    page.line(services.long_date(service["date"]), f"{big}date", keep_next=True)
    page.line(services.times(service), "date", keep_next=True, before=0)
    page.line(" \u00b7 ".join(service[k] for k in ("place", "season") if service.get(k)), "date", keep_next=True, before=0)
    page.line(service.get("theme", ""), "theme", keep_next=bool(settings["text"] or settings["picture"]))
    if whole and settings["picture"]:
        page.picture(job.file(settings["picture"]), share=0.9)
    if settings["text"]:
        page.space(0.6)
        page.line(settings["text"], "theme")
    if whole:
        page.new_page()
    else:
        page.space(0.8)
