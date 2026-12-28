"""The Hall: each post is a line in work/hall/wall.txt. work/hall/weather says what goes wrong, one word:
`shut` (it does not answer), `lost` (it is posted, and the answer is lost), `cut` (it is posted, and the kit is killed)."""

import os

from kit import WORK

FOLDER = WORK / "hall"


def wire_posting_post(settings, title="", log=print, **what):
    FOLDER.mkdir(parents=True, exist_ok=True)
    weather = (FOLDER / "weather").read_text().strip() if (FOLDER / "weather").exists() else ""
    if weather == "shut":
        raise SystemExit("The Hall answered 503.")
    with (FOLDER / "wall.txt").open("a") as wall:
        wall.write(f"{title}, by wire\n")
    if weather == "lost":
        raise SystemExit("The Hall's answer did not arrive.")
    if weather == "cut":
        os._exit(9)
    return {"id": "7", "url": "https://hall.example.org/7", "at": "2026-12-28T15:00:00+00:00"}


def wire_check(settings):
    return "the Hall answers"
