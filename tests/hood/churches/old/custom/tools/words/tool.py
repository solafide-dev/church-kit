
def run(job):
    return {"wording": {p: {"title": job.needs["title"], "words": "Hear " + job.needs["title"]} for p in ("youtube", "facebook")}}
