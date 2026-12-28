"""The handout, as text."""


def run(job) -> dict:
    lines = [job.needs["title"], job.needs.get("passage") or "", ""]
    lines += [f"{n}. {question}" for n, question in enumerate(job.needs["custom-questions"], 1)]
    return {"custom-handout": "\n".join(lines)}
