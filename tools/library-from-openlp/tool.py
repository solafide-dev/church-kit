"""Read songs from OpenLyrics files."""

from __future__ import annotations

from pathlib import Path

from kit import openlyrics


def start(job) -> list[dict]:
    given = Path(str(job.args["folder"])).expanduser().resolve()
    if not given.exists():
        raise SystemExit(f"There is nothing at {given}.")
    files = sorted(p for p in given.rglob("*") if p.suffix.lower() == ".xml") if given.is_dir() else [given]
    found = []
    for path in files:
        try:
            held = openlyrics.read(path.read_bytes())
        except openlyrics.NotOpenLyrics as why:
            job.log(f"passed over {path.name}: {why}")
            continue
        found.append({"pieces": held["song"], "copy": {"at": "openlp", "id": path.relative_to(given).as_posix() if given.is_dir() else path.name}, "by_name": True, "song": held["id"], "arrangement": held["arrangement"],
                      "said": [f"its file also has {', '.join(held['said'])}, which a song here does not hold"] if held["said"] else []})
    if not found:
        raise SystemExit(f"No song was found in {given}. In OpenLP, export them: File, Export, Song. Each becomes a file that ends in .xml.")
    return found
