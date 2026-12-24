"""Who serves that day."""

TITLE = "Who serves"
ABOUT = "Each task and who does it that day, as the order of service has them under `serving`. Nothing is printed when it has none."
SETTINGS: dict = {}


def draw(page, service, settings, job):
    if not service.get("serving"):
        return
    page.heading(settings["title"])
    for task in service["serving"]:
        page.item(task["role"], ", ".join(task["names"]))
