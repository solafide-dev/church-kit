
from kit import ROOT
def run(job):
    place = job.settings["place"]
    if place == "facebook" and (ROOT / "facebook-is-down").exists():
        raise SystemExit("Facebook did not answer.")
    with open(ROOT / "posted.txt", "a") as log:
        log.write(place + ": " + job.needs["wording"][place]["title"] + "\n")
    return {"places": {place: {"id": job.record["id"], "url": f"https://example.org/{place}"}}}
