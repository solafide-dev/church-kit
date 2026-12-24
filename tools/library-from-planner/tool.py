"""Take in songs as the planning system has them, through the provider."""

from __future__ import annotations

import json
from pathlib import Path

from kit import songs, tools
from kit.runner import AgentsJob

FIELDS = ("id", "title", "lyrics", "key", "tempo", "composers", "copyright", "ccli", "notes", "tags", "links", "files")


def _titles(job) -> list[str]:
    return [t.strip() for t in str(job.args.get("titles") or "").split(";") if t.strip()]


def _asked(job) -> str:
    return ", ".join(f'"{t}"' for t in _titles(job)) or "every song in the library there"


def hand_back(job) -> str:
    return f"""## What to hand back

Songs asked for: {_asked(job)}.

Write the songs to a file, `{(job.folder / "songs.json").as_posix()}`: a JSON list with an object for each song. Each has

- `id`: the song's own number there, as text. It is how the same song is known next time, so never leave it out or make one up.
- `title`, and `lyrics`: the words exactly as they are typed there, headings, blank lines, the order and all. Do not tidy them, and do not divide them: the kit does.
- where the library has them: `key`, `tempo`, `composers`, `copyright`, `ccli`, `notes` (the memo), `tags` (a list), `links` (a list of addresses) and `files` (a list of `{{"name", "id", "url"}}`).

Then run

    uv run kit start songs --file "{(job.folder / "songs.json").as_posix()}"

A long library can be handed over in several goes: a song that is not in the file is left as it is.
"""


def start(job) -> list[dict]:
    if job.args.get("file"):
        path = Path(str(job.args["file"])).expanduser()
        try:
            handed = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as err:
            raise SystemExit(f"{path} cannot be read as JSON ({err}).") from None
    else:
        titles = _titles(job)
        if tools.does(job.tool, job.settings) != "program":
            raise AgentsJob(hand_back(job))
        handed = job.through(titles=titles)
    if not isinstance(handed, list) or not all(isinstance(s, dict) for s in handed):
        raise SystemExit("The songs should be a JSON list with an object for each.")
    wrong = []
    for n, song in enumerate(handed, 1):
        spot = f"song {n} ({song.get('title') or 'no title'})"
        wrong += [f"{spot}: has no {key}" for key in ("id", "title") if not str(song.get(key) or "").strip()]
        wrong += [f"{spot}: has {key!r}, which is not one of: {', '.join(FIELDS)}" for key in song if key not in FIELDS]
    if wrong:
        raise SystemExit("\n".join(wrong))
    found = []
    for song in handed:
        pieces, said = songs.from_planner(song, job.provider.name)
        found.append({"pieces": pieces, "copy": {"at": job.provider.name, "id": str(song["id"])}, "said": said})
    return found
