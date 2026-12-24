"""Download a sermon's recording from a place it is posted.

This is the sermon side: which of the places the sermon plays at to fetch from. The
download is a provider's (`importing.fetch`): `youtube` for a YouTube video, `podcast`
for a podcast episode's audio, or the provider named like the place. An address that
belongs to no provider (an audio file on the church's own site) is downloaded directly.
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse

from kit import media, providers, records


def provider_for(way: dict, named: str = "") -> str:
    """The provider to fetch one way of playing through, or "" for none."""
    service, action = "importing", "fetch"
    found = providers.every()
    for name in (named, *(n for at in (way["media"], way["place"]) for n in (at, "custom-" + at))):
        if name and name in found and found[name].offers(service, action):
            return name
    return "youtube" if way["kind"] == "youtube" and "youtube" in found else ""


def run(job) -> dict:
    want, place = job.settings["want"], job.settings["place"]
    ways = [w for w in records.playable(job.record) if not place or place in (w["media"], w["place"])]
    if not ways:
        raise SystemExit(f"This sermon has nowhere to fetch from{f' called {place!r}' if place else ''}.")
    ways.sort(key=lambda w: w["kind"] != ("youtube" if want == "video" else "audio"))
    way = ways[0]
    if want == "video" and way["kind"] != "youtube":
        job.log(f"only audio is posted at {way['media']}; fetching that")
    name = provider_for(way, job.settings.get("provider") or "")
    if name:
        provider = job.use(name)
        job.log(f"from {way['media']}, through the provider {provider.name} (the way \"{job.way.name}\")")
        file = Path(job.through(url=way["url"], want=want, height=job.settings["height"], folder=str(job.work)))
    else:
        job.log(f"from {way['media']}: {way['url']} belongs to no provider, so it is downloaded directly")
        ending = Path(urlparse(way["url"]).path).suffix.lower()
        file = job.work / f"recording{ending if 2 <= len(ending) <= 5 else '.mp3'}"
        media.download(way["url"], file)
    info = media.probe(file)
    job.log(f"fetched {file.name} from {way['media']}: {info['kind']}, {info['duration'] / 60:.0f} minutes")
    return {"recording": {"file": str(file), "original": file.name, "kind": info["kind"], "duration": info["duration"],
                          "fingerprint": media.fingerprint(file), "copy_of": way["media"]}}
