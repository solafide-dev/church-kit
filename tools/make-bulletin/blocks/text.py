"""Words that stay the same from week to week: a welcome, giving, contacts."""

TITLE = "Standing text"
ABOUT = "The church's own words, the same every week: a welcome, how to give, whom to call. As many of these as the church wants."
SETTINGS = {
    "text": {"default": "", "about": "The words. An empty line begins a paragraph, `**two stars**` are bold, `*one*` is italic, `- ` begins an item of a list and `# ` a small heading."},
    "file": {"default": "", "about": "The words, in a file in resources/make-bulletin/ instead: \"welcome.md\"."},
    "picture": {"default": "", "about": "A picture under the words, such as a code to scan for giving: a file in resources/make-bulletin/."},
}


def draw(page, service, settings, job):
    text = job.file(settings["file"]).read_text(encoding="utf-8") if settings["file"] else settings["text"]
    if not text.strip() and not settings["picture"]:
        raise SystemExit("a block of standing text has neither `text` nor `file`, so there is nothing to print")
    page.heading(settings["title"])
    if text.strip():
        page.paragraph(job.printable(text))
    if settings["picture"]:
        page.picture(job.file(settings["picture"]), tall=9)
