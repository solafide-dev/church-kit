"""The church's own website: having it built again, so that it takes the new sermon pages in.

By the key, git puts one tag in the website's repository: a new one of the same name each time, on
the newest saved change of its main branch. GitHub starts what listens for that tag. A
workflow's own token may start another workflow there, so no person's token is needed anywhere.
By the hook, the host's address is called. Neither the key nor the address is ever in a message.
"""

from __future__ import annotations

import fnmatch
import json
import re
import urllib.error
import urllib.request

from kit import providers
from kit.settings import secret
from kit.web import NoRedirect, Redirected, trust

TAG = "sermon-pages"
GUIDE = "tools/make-website/docs/inside.md, \"Having the website built again\", has it to copy"
_pages = providers.module(providers.get("github-pages"))


def listens(workflow: str) -> bool:
    """Whether a workflow is started by the tag: it stands under `on`, `push`, `tags`. That the
    name is somewhere else in the file says nothing: a website may keep the pages in a folder called so."""
    lines = [re.sub(r"(^|\s)#.*", "", line).rstrip() for line in workflow.splitlines()]
    lines = [line for line in lines if line]

    def under(key: str, found: list[str], top: bool = False) -> list[str]:
        """What stands under a key: the rest of its line, and the lines further in (a list may stand level with its key)."""
        for n, line in enumerate(found):
            if m := re.match(rf"""(\s*)["']?{key}["']?\s*:(.*)$""", line):
                if top and m[1]:
                    continue
                more = []
                for below in found[n + 1:]:
                    far = len(below) - len(below.lstrip())
                    if far < len(m[1]) or far == len(m[1]) and not below.lstrip().startswith("- "):
                        break
                    more.append(below)
                return [m[2], *more]
            if inline := re.search(rf"""[{{,]\s*["']?{key}["']?\s*:\s*(\[[^]]*\]|\{{.*\}}|[^,}}]*)""", line):
                return [inline[1]]
        return []

    named = " ".join(under("tags", under("push", under("on", lines, top=True))))
    said = False
    for name in re.findall(r"""[^\s,\[\]"']+""", named):  # the last that fits decides, as at GitHub
        if name != "-" and fnmatch.fnmatchcase(TAG, name.lstrip("!").replace("**", "*")):
            said = not name.startswith("!")
    return said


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
        there = [f for f in self.git("ls-tree", "-z", "--name-only", first[0], ".github/workflows/").split("\0") if f.endswith((".yml", ".yaml"))]
        if not any(listens(self.git("show", f"{first[0]}:{f}")) for f in there):
            raise SystemExit(f"Nothing in {self.name} listens: no workflow in its .github/workflows/ has the tag {TAG} under `on`, `push`, `tags`, so a build would not start. {GUIDE}.")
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
    if not address:
        raise SystemExit("There is no build hook here: CHURCH_WEBSITE_HOOK is not set.")
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+(:\d{1,5})?/[!-~]*", address):
        raise SystemExit("What CHURCH_WEBSITE_HOOK holds is not one web address: it begins with https://, and has no space and no second line in it. Copy it from the host again.")
    return address


def _call(request: urllib.request.Request):
    """A call that is not led on: one that was would arrive as a visit to a page, and start nothing."""
    ways = [NoRedirect("the host", []), urllib.request.HTTPSHandler(context=trust())]
    return urllib.request.build_opener(*ways).open(request, timeout=30)


def hook_building_start(settings: dict, log=print, **_) -> None:
    request = urllib.request.Request(_hook(), data=b"", method="POST", headers={"User-Agent": "church-kit"})
    try:
        with _call(request) as answer:
            text = answer.read(20_000).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        gone = " The hook may have been deleted: make a new one there, and put it in the place of the old." if err.code in (401, 403, 404, 410) else ""
        raise SystemExit(f"The host answered {err.code} to the build hook.{gone}") from None
    except Redirected:  # it says where from, and that is the hook's address
        raise SystemExit("The host answered the build hook with a redirect to another address, so nothing was started. The hook may have been deleted, or its address "
                         "copied wrongly: make a new one there, and put it in the place of the old.") from None
    except Exception as err:  # whatever it is, its own words may have the address in them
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
