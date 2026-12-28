"""A step with a mistake in its code."""


def run(job) -> dict:
    return {"custom-handout": job.settings["paper"]}
