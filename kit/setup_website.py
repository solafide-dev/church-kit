"""`uv run kit setup website`: a public repository of its own for the website, the key that
lets the church's GitHub Action send it there, GitHub Pages, and the address.

Run where someone is signed in to GitHub (`gh auth login`) as an owner. It looks first, says
what is still to be done, and does nothing until it is run with `--yes`, since it makes
something public. Each step looks whether it is done already, so it can be run again after a
stop, and does only what is left. Where a command cannot do it, a person can:
`uv run kit setup website --by-hand` prints the steps.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import textwrap
from dataclasses import dataclass
from pathlib import Path
from string import Template
from typing import Callable
from urllib.parse import urlsplit

from . import CONFIG, ROOT, live, making, private, providers, tools
from .web import Redirected

TITLE = "ChurchKit: the website"  # what the key is called on GitHub
SECRET = "WEBSITE_DEPLOY_KEY"
TAGS = "ChurchKit: the sermon pages are new"  # the key to the church's own website, where the pages are inside it
TAGS_SECRET = "CHURCH_WEBSITE_KEY"
EXAMPLE = "https://sermons.example.org"
ELSEWHERE = ("On a machine that has only a token, that is not the way: a token for the church's repository cannot do this. The owner runs this command on their own "
             "computer (docs/updating.md, \"Step 4 on the owner's computer\"). Only where that cannot be: `uv run kit setup website --by-hand` prints the steps "
             "for a browser, and a website that is up already is away while they are done.")


@dataclass
class Step:
    says: str
    do: Callable[[], None]


class Site:
    """The website's repository to be, the church's own, and GitHub, asked as whoever is
    signed in here."""

    def __init__(self, repository: str, address: str, own_name: str = ""):
        self.github = providers.module(providers.get("github"))
        about = providers.settings_for(providers.get("github"))
        self.church = self.github.repository(about)
        here = self.github.named_in(_git("remote", "get-url", "origin"))
        if here and here.lower() != self.church.lower():  # one is renamed, or given a secret, and the other is saved to
            raise SystemExit(f"config/github.toml says that the church's repository is {self.church}, and this folder's git remote says {here}. Find on "
                             f"GitHub which one is the church's own, and make both say it (git remote set-url origin https://github.com/OWNER/NAME.git). {private.PUSHES}")
        owner, _, own = self.church.partition("/")
        now = providers.settings_for(providers.get("github-pages")).get("repository") or ""
        given = str(tools.settings_for(tools.get(making.WEBSITE)).get("url") or "").rstrip("/")
        given = "" if given == EXAMPLE else given
        address = address.rstrip("/")
        # An address of GitHub's own goes with a repository's name. Where the website is at the one
        # of the church's own repository, that one takes another name, and the website's takes this.
        self.renamed = ""
        if not repository and not now and address in ("", given) and _named_in(given, owner).lower() == own.lower():
            repository = self.church
            self.renamed = f"{owner}/{own_name or ('church-kit' if own.lower() != 'church-kit' else 'church-records')}"
        elif not repository and not now and address in ("", given) and _named_in(given, owner):
            repository = f"{owner}/{_named_in(given, owner)}"
        self.name = repository or now or f"{owner}/{'sermons' if own.lower() != 'sermons' else 'sermon-website'}"
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", self.name) or self.renamed and not re.fullmatch(r"[\w.-]+/[\w.-]+", self.renamed):
            raise SystemExit(f"--repository is {self.name!r}. It is written owner/name, and --own-name is a name alone.")
        if self.name.lower() == (self.renamed or self.church).lower():
            raise SystemExit(f"{self.church} is the church's own repository, with everything in it. The website needs one of its own.")
        self.owner, _, self.repo = self.name.partition("/")
        self.url = address or given or self.githubs_address
        if live.own_address(self.url) == "" and self.url.lower() != self.githubs_address.lower():
            self.url = self.githubs_address
        if not self.url.startswith("https://"):
            raise SystemExit(f"The website's address is {self.url!r}. It begins with https://.")
        self.before = given  # where people find it now, as far as this folder knows
        self.branch = providers.settings_for(providers.get("github-pages"))["branch"]
        self.token, self.new_key, self.church_is_public, self.issues = "", False, False, False

    @property
    def ours(self) -> str:
        """The church's own repository, as it is called when all is done."""
        return self.renamed or self.church

    def of_the_address(self, by_hand: bool = False) -> str:
        """Whether people find the website where they do now, said before anybody says yes. By hand
        it is away for a while whatever its address, and those steps say so."""
        if not self.before:
            return ""
        if self.before.lower() == self.url.lower():
            return ("The address stays as it is, and with it every link to a sermon." + (
                f" For that, the church's own repository, {self.church}, is renamed to {self.renamed}, and the website's new one takes the "
                f"name {self.name}: an address of GitHub's own goes with the name. The website may not answer for some minutes in between."
                if self.renamed else "" if by_hand else " The website goes on answering there meanwhile."))
        return (f"THE ADDRESS CHANGES, from {self.before} to {self.url}. Every link to the website, and to a sermon on it, that people have "
                f"now stops working when {self.ours} turns private. Tell whoever looks after the church's main website: a link there, or "
                f"what it reads from {self.before}/latest.json, has to be changed.")

    def privacy_page(self) -> str:
        """What a church that posts to Facebook with an app of its own does before its repository
        takes another name or turns private, or ""."""
        if not posts_with_an_app():
            return ""
        return (f"BEFORE {self.church} IS {'RENAMED OR ' if self.renamed else ''}MADE PRIVATE: {APP}, and Meta asks a live app for a privacy "
                f"policy that anyone can open. Look what address the app has (at Meta: App settings, Basic, Privacy policy URL). If it is PRIVACY.md in {self.church}, nobody can "
                f"open it afterwards. Put that page in a small public repository of its own first, and give Meta the new address: docs/providers/facebook.md, \"The privacy page\".")

    def other_machines(self) -> str:
        """What to find out before the church's own repository is renamed, or ""."""
        return "" if not self.renamed else (
            f"BEFORE ANYTHING ELSE: which other machines have a copy of the church's folder? A person's computer, an agent's, one that saves on a "
            f"schedule: ask, and stop whatever runs there by itself. {self.church} is the name they save to, and it is the website's from then on, "
            f"which anyone can read. On each, once this is done and before anything else is run there: {remote_command(self.renamed)}\n{private.PUSHES}")

    @property
    def githubs_address(self) -> str:
        root = self.repo.lower() == f"{self.owner.lower()}.github.io"
        return f"https://{self.owner.lower()}.github.io" + ("" if root else f"/{self.repo}")

    @property
    def host(self) -> str:
        return live.own_address(self.url)

    # Asking GitHub ------------------------------------------------------------------

    def signed_in(self) -> None:
        if shutil.which("gh") is None:
            raise SystemExit("This needs GitHub's own program, `gh`, signed in as an owner of the church's organisation: install it from "
                             f"https://cli.github.com, then `gh auth login`. {ELSEWHERE}")
        done = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
        self.token = done.stdout.strip()
        if done.returncode != 0 or not self.token:
            raise SystemExit("Nobody is signed in to GitHub here. An owner of the church's organisation runs `gh auth login` and signs in in "
                             f"the browser. {ELSEWHERE}")

    def ask(self, method: str, address: str, payload: dict | None = None) -> dict:
        return self.github.ask(method, address, payload, lambda request: request.add_header("Authorization", f"Bearer {self.token}"))

    def find(self, address: str) -> dict | None:
        """What is at an address, or None when nothing is. A name that a repository had once
        leads on to it, and is free for another."""
        try:
            return self.ask("GET", address)
        except Redirected as on:
            if not on.path:
                raise
            return None
        except self.github.Answered as said:
            if said.status == 404:
                return None
            raise

    def gave_its_name(self) -> bool:
        """Whether the website's name was the church's own repository's: a set-up that was stopped
        right after the renaming. GitHub leads on from the old name until another has it."""
        try:
            self.ask("GET", f"/repos/{self.name}")
        except Redirected as on:
            return bool(on.path) and str(self.ask("GET", on.path).get("full_name", "")).lower() == self.church.lower()
        except self.github.Answered:
            pass
        return False

    def own(self) -> dict | None:
        """The church's own repository. Where it was renamed and this folder does not know, that
        is said: another may have its old name by now, or soon."""
        try:
            return self.ask("GET", f"/repos/{self.church}")
        except Redirected as on:
            if not on.path:
                raise
            name = self.ask("GET", on.path).get("full_name", "")
            raise SystemExit(f"{self.church} is called {name} on GitHub now, and this folder still has the old name. Run: {remote_command(name)}\n"
                             f"and where config/github.toml says `repository`, write \"{name}\". Then run this again: it does what is left.") from None
        except self.github.Answered as said:
            if said.status == 404:
                return None
            raise

    # What is still to be done -------------------------------------------------------

    def steps(self) -> list[Step]:
        out: list[Step] = []
        own = self.own()
        self.issues = bool(own) and bool(own.get("has_issues")) and (bool(self.renamed) or self.gave_its_name())
        self.church_is_public = bool(own) and own.get("private") is False
        if own is None:
            raise SystemExit(f"Whoever is signed in here cannot see {self.church}. Sign in as an owner: `gh auth login`.")
        pages = self.find(f"/repos/{self.church}/pages") or {}
        if pages.get("html_url") and not self.before:  # it is served there, and the settings do not say so
            self.before = pages["html_url"].rstrip("/").replace("http://", "https://")
        there = None if self.renamed else self.find(f"/repos/{self.name}")
        if self.renamed:
            if self.find(f"/repos/{self.renamed}"):
                raise SystemExit(f"{self.renamed} is there already, so {self.church} cannot be called that. Name another with --own-name NAME.")
            out.append(Step(f"rename the church's own repository, {self.church}, to {self.renamed}, and have this folder follow (its git remote, "
                            "and config/github.toml)", self.rename))
        people = self.find(f"/users/{self.owner}")
        if people is None:
            raise SystemExit(f"GitHub knows no {self.owner!r}. Look at --repository.")
        organisation = people.get("type") == "Organization"
        if there is None:
            out.append(Step(f"make a new PUBLIC repository, {self.name}, for the finished pages. Anyone can read it. " + (
                f"Its issues are on, as they are on {self.church}: a link that people have to that page goes on working, and what stands there now stays with {self.ours}" if self.issues else
                f"Its issues are off: where the church asks people to write there, turn them on in its settings"), lambda: self.make(organisation)))
        elif there.get("private"):
            raise SystemExit(f"{self.name} is there already, and private. The kit does not make something public that exists: name a new one "
                             "with --repository owner/name.")
        elif there.get("size") and not self.is_a_website():
            raise SystemExit(f"{self.name} is there already, and holds something that is not a website the kit made. Sending the website would "
                             "replace it. Name a new one with --repository owner/name.")
        if organisation:
            about = self.find(f"/orgs/{self.owner}") or {}
            if about.get("deploy_keys_enabled_for_repositories") is False:
                out.append(Step(f"let the repositories of {self.owner} have keys of their own (GitHub turns that off in a new organisation). {self.older_keys()}",
                                lambda: self.ask("PATCH", f"/orgs/{self.owner}", {"deploy_keys_enabled_for_repositories": True})))
        keys = (self.find(f"/repos/{self.name}/keys") or []) if there else []
        ours = [k for k in keys if k.get("title") == TITLE and not k.get("read_only")]
        if self.new_key or not ours or not there or self.find(f"/repos/{self.church}/actions/secrets/{SECRET}") is None:
            out.append(Step(f"make a key that opens {self.name} and nothing else, and keep it as the secret {SECRET} of {self.ours}, "
                            "for the Action alone", lambda: self.key(ours)))
        if self.unwritten():
            out.append(Step(f"write the repository and the address, {self.url}, in config/github-pages.toml and config/make-website.toml", self.write))
        out.append(Step(f"make the website, and send it to {self.name}" + ("" if there is None else ", if it is not there as it is now"), self.send))
        pages = (self.find(f"/repos/{self.name}/pages") if there else None) or {}
        if (pages.get("source") or {}).get("branch") != self.branch or pages.get("build_type") == "workflow":
            out.append(Step(f"have GitHub Pages serve {self.name}", lambda: self.serve(bool(pages))))
        old = [b["name"] for b in (self.find(f"/repos/{self.name}/branches") if there else None) or [] if b["name"] in ("main", "master")]
        if old and self.branch not in old:
            out.append(Step(f"keep the pages on the branch {self.branch} alone, and take {' and '.join(old)} away from {self.name}: a machine that still "
                            "saves the church's work to that name then finds nowhere to put it", lambda: self.one_branch(old)))
        if self.host:
            if pages.get("cname") != self.host:
                old = (self.find(f"/repos/{self.church}/pages") or {}).get("cname") == self.host
                if old:
                    out.append(Step(f"take the address {self.host} off {self.church}, which serves the website now, so that the next step can "
                                    "give it to the new one", lambda: self.ask("PUT", f"/repos/{self.church}/pages", {"cname": None})))
                out.append(Step(f"give the address {self.host} to {self.name}" + ("" if old else f". Whoever manages the church's domain adds "
                                f"one record, once: {self.host} CNAME {self.owner.lower()}.github.io"),
                                lambda: self.ask("PUT", f"/repos/{self.name}/pages", {"cname": self.host})))
            if not pages.get("https_enforced"):
                out.append(Step(f"turn on https for {self.host}, once GitHub has its certificate", self.https))
        # GitHub writes there where it serves a repository, and again when that takes another name. What the church wrote itself stays.
        shown = str(own.get("homepage") or "").rstrip("/")
        if _named_in(shown, self.owner).lower() == self.church.partition("/")[2].lower() and (self.renamed or shown.lower() != self.url.lower()):
            out.append(Step(f"have the page of {self.ours} on GitHub name the website where it is, {self.url}, and not an address that nothing answers at",
                            lambda: self.ask("PATCH", f"/repos/{self.church}", {"homepage": self.url})))
        out += self.church_website()
        return out

    def church_website(self) -> list[Step]:
        """The key by which the church's own website is built again, where the sermon pages are
        inside it and GitHub Actions builds it."""
        about = providers.config("church-website")
        name = str(about.get("repository") or "")
        if about.get("way") != "key" or not name:
            return []
        if name.lower() in (self.name.lower(), self.church.lower(), self.renamed.lower()):
            raise SystemExit(f"config/church-website.toml: {name} is not the church's own website's repository. It is the one that builds the website with the menu and the rest.")
        if self.find(f"/repos/{name}") is None:
            raise SystemExit(f"config/church-website.toml names {name}, and whoever is signed in here cannot see it on GitHub.")
        ours = [k for k in self.find(f"/repos/{name}/keys") or [] if k.get("title") == TAGS and not k.get("read_only")]
        if ours and not self.new_key and self.find(f"/repos/{self.church}/actions/secrets/{TAGS_SECRET}") is not None:
            return []
        return [Step(f"make a key that opens {name}, the church's own website, and nothing else, and keep it as the secret {TAGS_SECRET} of {self.ours}, so that the Action "
                     "can have that website built again when the sermon pages are new", lambda: self.key(ours, name, TAGS, TAGS_SECRET))]

    def older_keys(self) -> str:
        """The keys that may write to a repository here and were turned off with the rest: they
        work again once keys are allowed. Said before anybody says yes."""
        found, unknown, page = [], False, 1
        while True:
            try:
                some = self.find(f"/orgs/{self.owner}/repos?per_page=100&page={page}")
            except self.github.Answered:
                some = None
            for repo in some or []:
                try:
                    keys = self.find(f"/repos/{repo['full_name']}/keys")
                except self.github.Answered:
                    keys = None
                if keys is None:  # GitHub says "not found" of what one may not look at, too
                    unknown = True
                    continue
                found += [f"\"{k.get('title')}\" of {repo['full_name']}" + (f", made on {k['created_at'][:10]}" if k.get("created_at") else "") for k in keys if not k.get("read_only")]
            if not isinstance(some, list) or len(some) < 100:
                unknown = unknown or some is None
                break
            page += 1
        return ("EVERY OLDER KEY WORKS AGAIN BY THIS, and these may write: " + "; ".join(found) + ". Ask the church which are still needed. One that is not is deleted in that repository's "
                "settings, under Deploy keys" if found else "Every older key works again by this. GitHub lists none now that may write: look once more afterwards, under Deploy keys in the settings of each repository" if not unknown else
                "Every older key works again by this") + (". Not every repository's keys could be seen: look under Deploy keys in the settings of each" if unknown else "")

    def is_a_website(self) -> bool:
        return any(self.find(f"/repos/{self.name}/contents/{name}") for name in ("made.json", "latest.json"))

    # Doing it -----------------------------------------------------------------------

    def make(self, organisation: bool) -> None:
        self.ask("POST", f"/orgs/{self.owner}/repos" if organisation else "/user/repos", {
            "name": self.repo, "private": False, "homepage": self.url, "has_issues": self.issues, "has_wiki": False, "has_projects": False,
            "description": "The church's sermon website: finished pages, made by ChurchKit."})

    def rename(self) -> None:
        old, self.church = self.church, self.renamed
        self.ask("PATCH", f"/repos/{old}", {"name": self.church.partition("/")[2]})
        follow(old, self.church)
        print(f"    On every other machine with a copy, before anything else is run there: {remote_command(self.church)}\n"
              f"    {private.PUSHES}\n"
              f"    There the old name, {old}, now leads to the website's repository, which anyone can read.")
        if files := naming(old):
            print(f"    These files name the old one. Look at each, and put the new name where the church's own repository is meant: {', '.join(files)}")

    def key(self, before: list[dict], name: str = "", title: str = TITLE, secret: str = SECRET) -> None:
        """A new key each time: the half that opens is never kept where it could be read again."""
        name = name or self.name
        folder = Path(tempfile.mkdtemp(prefix="kit-key-"))
        try:
            made = subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "church-kit", "-f", str(folder / "key")], capture_output=True, text=True)
            if made.returncode != 0:
                raise SystemExit(f"The key could not be made: {made.stderr.strip()[-300:]}")
            new = self.ask("POST", f"/repos/{name}/keys", {"title": title, "key": (folder / "key.pub").read_text().strip(), "read_only": False})
            kept = subprocess.run(["gh", "secret", "set", secret, "--repo", self.church], input=(folder / "key").read_text(), capture_output=True, text=True)
            if kept.returncode != 0:
                self.ask("DELETE", f"/repos/{name}/keys/{new['id']}")
                raise SystemExit(f"The key could not be kept as a secret of {self.church}, so it was taken back: {kept.stderr.strip()[-300:]}")
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        for old in before:
            self.ask("DELETE", f"/repos/{name}/keys/{old['id']}")

    def unwritten(self) -> bool:
        return (providers.config("github-pages").get("repository") != self.name
                or tools.config(making.WEBSITE).get("url") != self.url)

    def write(self) -> None:
        _write(CONFIG / "github-pages.toml", "repository", self.name,
               "# Where the church's website is served from: a public repository of its own.\n"
               "# `uv run kit provider github-pages` says everything about it.\n")
        _write(tools._file(making.WEBSITE), "url", self.url, "")
        providers.config.cache_clear()
        tools.config.cache_clear()

    def send(self) -> None:
        making.make("website", {})
        had = os.environ.get("WEBSITE_TOKEN")
        os.environ["WEBSITE_TOKEN"] = self.token  # for git, which asks for it; never on a command line
        try:
            making.send("website", "github-pages", None, way="token", build=False)  # a build is the Action's to start: it has the key
        finally:
            os.environ.pop("WEBSITE_TOKEN") if had is None else os.environ.update(WEBSITE_TOKEN=had)

    def serve(self, there: bool) -> None:
        self.ask("PUT" if there else "POST", f"/repos/{self.name}/pages", {"build_type": "legacy", "source": {"branch": self.branch, "path": "/"}})

    def one_branch(self, old: list[str]) -> None:
        """After the pages were sent and are served from their own branch. What was on the old
        one was looked at then: a church's work there stops the sending."""
        self.ask("PATCH", f"/repos/{self.name}", {"default_branch": self.branch})
        for name in old:
            self.ask("DELETE", f"/repos/{self.name}/git/refs/heads/{name}")

    def https(self) -> None:
        try:
            self.ask("PUT", f"/repos/{self.name}/pages", {"https_enforced": True})
        except self.github.Answered as said:
            if said.status not in (400, 404, 422):
                raise
            print("    GitHub has no certificate for it yet, which takes up to an hour. Run this command again then: it does what is left.")


APP = "this church seems to post to Facebook with an app of its own at Meta (config/facebook.toml says so, or there is a PRIVACY.md here, which such an app asks for)"


def posts_with_an_app() -> bool:
    """Whether this church posts to Facebook with a token, which an app of its own at Meta gives: by
    the kit's way, or by a tool of the church's own, of which only the page Meta asks for is known."""
    said = providers.config("facebook")
    return (ROOT / "PRIVACY.md").is_file() or "token" in (said.get("way"), *(said.get("fallback") or [])) or bool(said.get("page_id"))


def _named_in(address: str, owner: str) -> str:
    """The repository that an address of GitHub's own belongs to, by its name; "" for another address."""
    parts = urlsplit(address)
    if (parts.hostname or "").lower() != f"{owner.lower()}.github.io":
        return ""
    return parts.path.strip("/").partition("/")[0] or f"{owner}.github.io"


def _git(*args: str) -> str:
    if shutil.which("git") is None:  # the steps for a person need none
        return ""
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def remote_command(name: str) -> str:
    was = _git("remote", "get-url", "origin")
    return f"git remote set-url origin {'git@github.com:' if was.startswith('git@') else 'https://github.com/'}{name}.git"


def follow(old: str, new: str) -> None:
    """Have this folder go by the church's own repository's new name. GitHub sends the old one
    on only until another repository has it."""
    named_in = providers.module(providers.get("github")).named_in
    for key in _git("config", "--local", "--name-only", "--get-regexp", r"^remote\..*\.(push)?url$").splitlines():  # each address, of each remote
        was = _git("config", "--local", "--get-all", key).splitlines()
        now = [re.sub(rf"{re.escape(old)}(?=(\.git)?/?$)", lambda _: new, a, flags=re.I) if named_in(a).lower() == old.lower() else a for a in was]
        if now != was:
            _git("config", "--local", "--unset-all", key)
            for address in now:
                _git("config", "--local", "--add", key, address)
    if str(providers.config("github").get("repository") or "").lower() == old.lower():
        _write(CONFIG / "github.toml", "repository", new, "")
    providers.config.cache_clear()


def naming(old: str) -> list[str]:
    """The church's own files that name a repository."""
    found = _git("grep", "-l", "-i", "-F", old, "--", "agent", "config", "custom", "flows", "resources", ".github/workflows", "church.toml").splitlines()
    return [f for f in found if f not in ("config/github.toml", "config/github-pages.toml")]


def indented(text: str) -> str:
    return "\n".join(f"   {line}" for line in textwrap.wrap(text, 110, break_long_words=False, break_on_hyphens=False))


def _write(path: Path, key: str, value: str, head: str) -> None:
    """Set one line of a settings file, and leave the rest as the church wrote it."""
    text = path.read_text(encoding="utf-8") if path.exists() else head
    line = f'{key} = "{value}"'
    first = re.search(r"^\[", text, re.M)
    top, rest = (text[:first.start()], text[first.start():]) if first else (text, "")
    top, found = re.subn(rf"^{key}\s*=.*$", lambda _: line, top, count=1, flags=re.M)
    if not found:
        top = top.rstrip("\n") + ("\n" if top.strip() else "") + line + "\n" + ("\n" if rest else "")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(top + rest, encoding="utf-8", newline="\n")


def main(repository: str = "", address: str = "", yes: bool = False, by_hand: bool = False, new_key: bool = False, own_name: str = "") -> int:
    site = Site(repository, address, own_name)
    if by_hand:
        folder = providers.get("github-pages").folder
        text = (folder / "by-hand.md").read_text(encoding="utf-8")
        privacy = indented(site.privacy_page())  # said before the first step that takes the old address away: the renaming, where there is one
        rename = Template((folder / "by-hand-rename.md").read_text(encoding="utf-8")).safe_substitute(
            church=site.church, ours=site.ours, new=site.ours.partition("/")[2], pushes=private.PUSHES, remote=remote_command(site.ours),
            privacy=f"{privacy.strip()}\n\n" if privacy else "") if site.renamed else ""
        print(Template(text).safe_substitute(website=site.name, owner=site.owner, name=site.repo, church=site.ours, url=site.url,
                                             rename=rename, branch=site.branch, address="\n\n".join(s for s in (site.of_the_address(by_hand=True), site.other_machines()) if s),
                                             privacy=f"\n{privacy}\n" if privacy and not site.renamed else "", host=site.host or "(none: the address is one of GitHub's own)", github=f"{site.owner.lower()}.github.io",
                                             secret=SECRET, title=TITLE))
        return 0
    site.signed_in()
    site.new_key = new_key
    steps = site.steps()
    if not yes:
        print(f"The website, at {site.url}, from a repository of its own: {site.name}.\n"
              + "".join(f"\n{said}\n" for said in (site.of_the_address(), site.other_machines(), site.privacy_page() if site.church_is_public else "") if said) + "\nStill to be done:")
        for n, step in enumerate(steps, 1):
            print(f"  {n}. {step.says}")
        print("\nNothing has been done yet. The pages, and nothing else, can then be read by anyone, on GitHub as on the website.\n"
              "Show the church this, and when it has said yes, run it again with --yes. (--repository, --own-name and --address change the names.)")
        return 0
    for n, step in enumerate(steps, 1):
        print(f"{n}. {step.says}", flush=True)
        try:
            step.do()
        except SystemExit as stop:
            raise SystemExit(f"{stop}\n\nIt stopped at step {n}, and what came before is done. Put that right and run the same command again: "
                             "it does what is left. `uv run kit setup website --by-hand` prints the steps for a person.") from None
    key = any(step.says.startswith("make a key") for step in steps)
    changed = key or any(step.says.startswith(("rename", "write the repository")) for step in steps)  # something of the church's own files, or of what it has to know
    print(f"\nDone. {site.url} answers within some minutes." + (" Write in agent/setup.md that the key was made by `uv run kit setup website --yes`, which makes it again too." if key else ""))
    if site.church_is_public:
        print(f"Next, once the website answers there: an owner makes {site.church} private, which is still public (docs/updating.md, "
              "\"Moving from 0.7 to 0.8\", step 5). Save after that and not before: until then anyone could read what is saved. GitHub then stops serving pages from that repository, "
              "which is as it should be: the website is served from the other one.")
        if said := site.privacy_page():
            print(f"\n{said}")
    elif changed:
        print('Then: uv run kit save "The website has a repository of its own"')
    return 0
