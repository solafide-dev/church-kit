"""What the GitHub Action is to do about the website: run by .github/workflows/site.yml before
anything is installed, so it needs Python alone.

It says one of: `send` (make it, and send it to the website's own repository), `here` (serve
it from this repository, as before version 0.8), or `nothing`, and why.
"""

from __future__ import annotations

import os
import sys
import tomllib
from pathlib import Path


def _read(home: Path, name: str) -> dict:
    try:
        return tomllib.loads((home / "config" / f"{name}.toml").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def decide(home: Path, private: bool) -> tuple[str, str]:
    site = _read(home, "make-website") or _read(home, "sermon-index")
    if site.get("made_by") == "agent":
        return "nothing", 'The church\'s agent makes and sends the website (made_by = "agent" in config/make-website.toml), so there is nothing to do here.'
    if to := _read(home, "github-pages").get("repository"):
        return "send", f"The website is made here and sent to {to}."
    if private:
        return "nothing", ("The website has no repository of its own yet, and GitHub serves none from a private one. "
                           "Run `uv run kit setup website` in the church's folder.")
    return "here", "The website is served from this repository, until it has one of its own (`uv run kit setup website`)."


def main() -> int:
    how, why = decide(Path.cwd(), os.environ.get("PRIVATE") == "true")
    print(why)
    for name, line in (("GITHUB_OUTPUT", f"how={how}"), ("GITHUB_STEP_SUMMARY", why)):
        if os.environ.get(name):
            with open(os.environ[name], "a", encoding="utf-8") as out:
                print(line, file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
