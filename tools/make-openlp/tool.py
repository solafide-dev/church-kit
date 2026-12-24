"""Make a song's OpenLyrics file."""

from __future__ import annotations

from kit import library


def run(job) -> dict:
    song = {**job.record}
    wanted = job.settings["arrangement"] or None
    if wanted and wanted not in [w["id"] for w in song.get("arrangements") or []]:
        wanted = None  # a song without that one is made in its first
    path, left = library.write_openlp(song, job.folder, wanted)
    if left:
        job.log(f"not in the file, or not kept by OpenLP: {', '.join(left)}")
    return {"openlp": {"file": str(path)}}
