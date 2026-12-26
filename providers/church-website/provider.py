"""The church's own website: having it built again, so that it takes the new sermon pages in.

By the key, git puts one tag in the website's repository: a new one of the same name each time, on
the newest saved change of its main branch. GitHub starts what listens for that tag. A
workflow's own token may start another workflow there, so no person's token is needed anywhere.
By the hook, the host's address is called. Neither the key nor the address is ever in a message.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request

from kit import providers
from kit.settings import secret

TAG = "sermon-pages"
GUIDE = "tools/make-website/docs/inside.md, \"Having the website built again\", has it to copy"
_pages = providers.module(providers.get("github-pages"))


class Place(_pages.Place):
    """The repository of the church's own website, reached with a key of its own."""

    KEY = "CHURCH_WEBSITE_KEY"
    NO_KEY = "There is no key for the repository of the church's own website: CHURCH_WEBSITE_KEY is not set. `uv run kit setup website` makes it."

    def named(self, settings: dict) -> str:
        name = str(settings.get("repository") or "")
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", name):
            raise SystemExit(f"config/church-website.toml: 'repository' is {name!r}. It is the church's own website's, written owner/name.")
        return name

    def what_to_do(self, said: str) -> str:
        if re.search(r"Permission denied|read only|marked as read|Repository not found", said):
            return (f"\nGitHub did not take the key for {self.name}. `uv run kit setup website --new-key --yes`, where an owner is signed in to GitHub, makes a new "
                    "one. First `uv run kit pull` there, in a folder with nothing unsaved.")
        return ""

    def newest(self) -> str:
        """The newest saved change of the website, brought here, once it is sure that something there listens."""
        first = self.git("ls-remote", self.address, "HEAD").split()
        if not first:
            raise SystemExit(f"{self.name} is empty, so there is no website to build.")
        self.git("fetch", "--quiet", "--depth", "1", self.address, first[0])
        if not self.git("grep", "-l", "-F", TAG, first[0], "--", ".github/workflows", check=False).strip():
            raise SystemExit(f"Nothing in {self.name} listens: no file in its .github/workflows/ names the tag {TAG}, so a build would not start. {GUIDE}.")
        return first[0]

    def put_tag(self, *how: str) -> None:
        self.git("tag", "--annotate", "--force", "--message", "New sermon pages, from ChurchKit", TAG, self.newest())
        self.git("push", "--quiet", "--force", *how, self.address, f"refs/tags/{TAG}")


def key_building_start(settings: dict, log=print, **_) -> None:
    place = Place(settings, "key")
    try:
        place.put_tag()
    finally:
        place.close()
    log(f"GitHub was told to build {place.name} again. What came of it is in that repository's Actions tab")


def key_check(settings: dict) -> str:
    place = Place(settings, "key")
    try:
        place.put_tag("--dry-run")
        return f"repository: {place.name}\nsomething there listens, and the key opens it (no build was started)"
    finally:
        place.close()


def _hook() -> str:
    address = secret("CHURCH_WEBSITE_HOOK").strip()
    if not address.startswith("https://"):
        raise SystemExit("CHURCH_WEBSITE_HOOK is not an address that begins with https://." if address else "There is no build hook here: CHURCH_WEBSITE_HOOK is not set.")
    return address


def hook_building_start(settings: dict, log=print, **_) -> None:
    from kit.web import trust

    request = urllib.request.Request(_hook(), data=b"", method="POST", headers={"User-Agent": "church-kit"})
    try:
        with urllib.request.urlopen(request, timeout=30, context=trust()) as answer:
            text = answer.read(20_000).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        gone = " The hook may have been deleted: make a new one there, and put it in the place of the old." if err.code in (401, 403, 404, 410) else ""
        raise SystemExit(f"The host answered {err.code} to the build hook.{gone}") from None
    except (OSError, ValueError) as err:
        raise SystemExit(f"The host of the build hook could not be reached ({type(getattr(err, 'reason', None) or err).__name__}).") from None
    try:
        said = json.loads(text)
    except ValueError:
        said = {}
    if isinstance(said, dict) and said.get("success") is False:
        raise SystemExit("The host answered the build hook, and said that it started nothing. Look at the website's builds there.")
    log("the host was told to build the church's own website again. What came of it is in its list of builds")


def hook_check(settings: dict) -> str:
    _hook()
    return "the hook's address is here. Trying it would start a build, so it was not called"
