"""GitHub Pages: putting the finished website in the public repository it is served from.

All three ways are git, told how to get in: with a key, with a token, or as the machine is
signed in. The website is laid down as one saved change with nothing before it, in place of
the one that was there. The key and the token are never in an address, an argument or a
message: the key is in a file only this run can read, gone when it ends, and git asks a
small script for the token.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from kit import live, private
from kit.settings import secret

SITE = "https://github.com/"
SSH = "ssh://git@github.com/"
META = "https://api.github.com/meta"
OURS = ("made.json", "latest.json")  # one of these is in every website the kit has made
BESIDE = {"README.md", ".nojekyll", "CNAME", "LICENSE", ".gitignore"}  # what a repository may have before its first website
# What a church's own folder has at its top, and a website never has. A machine that was not told that the
# church's repository was renamed may have saved these here, since the website's has its old name.
CHURCHS = {"data", "agent", "config", "flows", "custom", "resources", "church.toml"}
USUAL = ("main", "master")  # where such a machine saves
README = """# {title}

The finished pages of {url}, made by [ChurchKit](https://solafide.dev/church-kit/) from the
church's own records. Nothing here is written by hand: each new website replaces the last.
"""


class Place:
    """The public repository, reached one way, from a folder of its own that is gone afterwards."""

    KEY = "WEBSITE_DEPLOY_KEY"  # church-website reaches the church's own website the same way, with a key of its own
    NO_KEY = ("There is no key for the website's repository: WEBSITE_DEPLOY_KEY is not set. In the church's repository on "
              "GitHub it is a secret the Action is given; `uv run kit setup website` makes it.")

    def __init__(self, settings: dict, way: str):
        self.name, self.branch, self.way = self.named(settings), settings.get("branch") or "site", way
        self.folder = Path(tempfile.mkdtemp(prefix="kit-website-"))
        self.env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1"}
        for role in ("AUTHOR", "COMMITTER"):
            self.env[f"GIT_{role}_NAME"] = "ChurchKit"
            self.env[f"GIT_{role}_EMAIL"] = "41898282+github-actions[bot]@users.noreply.github.com"
        self.how: list[str] = []
        self.address = f"{SITE}{self.name}.git"
        try:
            getattr(self, "_by_" + way.replace("-", "_"))()
            self.git("init", "--quiet", "--bare", str(self.folder / "git"), at=self.folder)
        except BaseException:
            self.close()
            raise

    def named(self, settings: dict) -> str:
        return _repository(settings)

    def close(self) -> None:
        shutil.rmtree(self.folder, ignore_errors=True)

    def _by_git_push(self) -> None:
        pass

    def _by_token(self) -> None:
        token = secret("WEBSITE_TOKEN") or secret("GITHUB_TOKEN")
        if not token:
            raise SystemExit("There is no token for the website's repository. Put one in this machine's .env as WEBSITE_TOKEN "
                             "(docs/providers/github-pages.md says how to make it).")
        ask = self.folder / "ask"
        ask.write_text('#!/bin/sh\ncase "$1" in Username*) echo x-access-token;; *) printf \'%s\\n\' "$KIT_WEBSITE_TOKEN";; esac\n',
                       encoding="ascii", newline="\n")
        ask.chmod(0o700)
        self.env.update(GIT_ASKPASS=str(ask), KIT_WEBSITE_TOKEN=token)
        self.how = ["-c", "credential.helper="]

    def _by_key(self) -> None:
        key = secret(self.KEY)
        if not key:
            raise SystemExit(self.NO_KEY)
        file = self.folder / "key"
        with os.fdopen(os.open(file, os.O_WRONLY | os.O_CREAT, 0o600), "w", encoding="ascii", newline="\n") as to:
            to.write(key.replace("\\n", "\n").replace("\r", "").strip() + "\n")  # .env keeps it on one line
        known = self.folder / "known"
        known.write_text("".join(f"github.com {line}\n" for line in _githubs_keys()), encoding="ascii")
        self.address = f"{SSH}{self.name}.git"
        self.env["GIT_SSH_COMMAND"] = (f'ssh -i "{file.as_posix()}" -o IdentitiesOnly=yes -o BatchMode=yes '
                                       f'-o UserKnownHostsFile="{known.as_posix()}" -o StrictHostKeyChecking=yes')

    def git(self, *args: str, at: Path | None = None, check: bool = True, given: bytes | None = None, **more) -> str:
        done = subprocess.run(["git", *self.how, *args], cwd=at or self.folder / "git", env={**self.env, **more}, input=given, capture_output=True)
        if check and done.returncode != 0:
            said = (done.stderr or done.stdout).decode(errors="replace").strip()[-400:]
            raise SystemExit(f"git could not reach {self.name} ({args[0]}): {said}{self.what_to_do(said)}")
        return done.stdout.decode(errors="replace") if done.returncode == 0 else ""

    def what_to_do(self, said: str) -> str:
        """When it was the key or the token that was refused: how to get one that works."""
        if self.way == "key" and re.search(r"Permission denied|read only|marked as read|Repository not found", said):
            return (f"\nGitHub did not take the key for {self.name}, so nothing was sent. `uv run kit setup website --new-key --yes`, where an owner "
                    "is signed in to GitHub, makes a new one, and puts it where the Action finds it. First `uv run kit pull` there, in a folder with nothing unsaved: "
                    "the command also makes the website from that folder, and sends it. Then run the Action again.")
        if self.way == "token" and re.search(r"Authentication failed|403|401|could not read|not found", said):
            return (f"\nGitHub did not take the token for {self.name}, so nothing was sent. It may have run out, or not open this repository: "
                    "docs/providers/github-pages.md says how to make one.")
        return ""

    def there(self) -> dict[str, str]:
        """The saved change that each branch is at, brought here with those before it: the
        website's branch, and the ones a church's own folder would be saved to."""
        names = dict.fromkeys((self.branch, *USUAL))
        listed = self.git("ls-remote", self.address, *(f"refs/heads/{n}" for n in names)).splitlines()
        found = {ref.removeprefix("refs/heads/"): commit for commit, ref in (line.split("\t") for line in listed)}
        if found:
            self.git("fetch", "--quiet", "--depth", "50", self.address, *(f"refs/heads/{n}" for n in found))
        return {n: found[n] for n in names if n in found}

    def tops(self, commit: str) -> set[str]:
        return {p for p in self.git("ls-tree", "-z", "--name-only", commit).split("\0") if p}

    def saved_here(self, heads: dict[str, str], site: set[str]) -> None:
        """Stop where a machine has saved the church's work in the website's repository: the next
        website would replace the only copy that is not on that machine. `site` is what a
        website has at its top."""
        for branch, tip in heads.items():
            tops, saved = self.tops(tip), []
            for line in self.git("log", "--format=%h %P", tip).splitlines():
                commit, *before = line.split()
                if before and {p.split("/")[0] for p in self.git("diff-tree", "-r", "-z", "--name-only", before[0], commit).split("\0") if p} - site - BESIDE - set(OURS):
                    saved.append(commit)
            if not tops & CHURCHS and not (site and saved and tops - site - BESIDE - set(OURS)):
                continue
            new = [c for c in saved if not _here(c)]  # a whole history may have been pushed, most of which the church has
            which = [self.git("show", "-s", "--format=%h, %cs, by %an: %s", c).strip() for c in new[:5]] or [
                "all of it is in this folder already" if _here(tip) else self.git("show", "-s", "--format=%h, %cs, by %an: %s", tip).strip()]
            raise SystemExit(
                f"A machine is saving the church's work to the wrong repository. {self.name} is the website's, which anyone can read, and on its "
                f"branch {branch} there is more than a website:\n" + "\n".join(f"  {w}" for w in which)
                + (f"\n  and others before these. The church's own repository may have some already" if len(new) > 5 else "")
                + "\nNothing was sent, since a new website would replace it, and it may be nowhere else but on that machine. The machine was "
                  "probably not told that the church's own repository has another name. How to bring the work home, and to have the website "
                  "sent again: docs/fixing-things.md, \"A machine saved to the website's repository\".")

    def files(self, tree: str) -> dict[str, str]:
        out = {}
        for line in self.git("ls-tree", "-r", "-z", tree).split("\0"):
            if line:
                about, _, path = line.partition("\t")
                out[path] = about.split(" ")[2]
        return out

    def lay_down(self, folder: Path, extra: dict[str, bytes]) -> str:
        """The website as git keeps it: the folder's files, and `extra` in place of or beside them."""
        index = {"GIT_INDEX_FILE": str(self.folder / "index")}
        plain = ("-c", "core.autocrlf=false", "-c", "core.excludesFile=", f"--work-tree={folder}")
        self.git(*plain, "add", "--all", "--force", ".", at=self.folder / "git", GIT_DIR=str(self.folder / "git"), **index)
        for path, content in extra.items():
            name = self.git("hash-object", "-w", "--stdin", given=content).strip()
            self.git("update-index", "--add", "--cacheinfo", f"100644,{name},{path}", **index)
        return self.git("write-tree", **index).strip()


def _here(commit: str) -> bool:
    """Whether the church's own folder has that saved change. A copy without its history cannot say."""
    from kit import ROOT

    return subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=ROOT, capture_output=True).returncode == 0


def _githubs_keys() -> list[str]:
    """The keys GitHub's own machines answer with, from GitHub, so that the church's key is shown to no one else."""
    from kit.web import trust

    request = urllib.request.Request(META, headers={"User-Agent": "church-kit"})
    if token := os.environ.get("GITHUB_TOKEN"):  # in an Action GitHub refuses the question without it
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=30, context=trust() if META.startswith("https:") else None) as answer:
            return json.loads(answer.read())["ssh_keys"]
    except (OSError, ValueError, KeyError) as err:
        raise SystemExit(f"GitHub did not say which keys its machines answer with ({err}), so the church's key was shown to no one. Nothing was sent.") from None


def _repository(settings: dict) -> str:
    from kit import providers

    name = str(settings.get("repository") or "")
    if not name:
        raise SystemExit("The website has no repository of its own yet. Run `uv run kit setup website`, which makes one and writes "
                         "its name in config/github-pages.toml.")
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", name):
        raise SystemExit(f"config/github-pages.toml: 'repository' is {name!r}. It is written owner/name.")
    try:
        github = providers.get("github")
        own = providers.module(github).repository(providers.settings_for(github))
    except (SystemExit, Exception):
        own = ""
    if own.lower() == name.lower():
        raise SystemExit(f"config/github-pages.toml: {name} is the church's own repository, with everything in it. The website goes to one "
                         "that holds nothing else, since what is there is replaced. Nothing was sent.")
    return name


def _send(settings: dict, way: str, file: Path, what: str = "website", log=print, fewer: bool = False) -> str:
    if what != "website":
        raise SystemExit(f"GitHub Pages takes the website, and {what!r} is not that. Nothing was sent.")
    from kit import tools

    site = tools.settings_for(tools.get("make-website"))
    place = Place(settings, way)
    try:
        heads = place.there()
        place.saved_here(heads, {p.name for p in file.iterdir()})
        now = heads.get(place.branch, "")
        last = now or next(iter(heads.values()), "")  # a website from before it had this branch
        old = place.files(last) if last else {}
        if old and not any(name in old for name in OURS) and set(old) - BESIDE:
            raise SystemExit(f"{place.name} holds something that is not a website the kit made ({', '.join(sorted(set(old) - BESIDE)[:3])}), and "
                             "sending would replace it. Nothing was sent. Give the website a repository of its own.")
        before = place.git("cat-file", "blob", old["made.json"]) if "made.json" in old else ""
        stamped = live.carried_on(file, before)
        extra = {**{name: stamped for name in live.marks(file)}, ".nojekyll": b"",
                 "README.md": README.format(title=site["title"], url=site["url"]).encode()}
        if why := live.too_early(before, stamped.decode("utf-8")):
            raise private.NotSaved(why)
        if not fewer and (why := live.fewer(before, stamped.decode())):
            raise private.NotSaved(why)
        if last and not now:
            log(f"the website goes on the branch {place.branch} from now on. `uv run kit setup website` has GitHub serve that one")
        if host := live.own_address(site["url"]):
            extra["CNAME"] = f"{host}\n".encode()
        tree = place.lay_down(file, extra)
        new = place.files(tree)
        different = [p for p in {*old, *new} if old.get(p) != new.get(p) and p not in live.marks(file) and not p.startswith(("pagefind/", live.ITS_SEARCH))]
        if now and not different and live.same(before, stamped.decode()):
            log("the website is as it was, so nothing was sent")
            return now
        commit = place.git("commit-tree", tree, "-m", "The website").strip()
        # In place of what was seen there, and of nothing that came since.
        place.git("push", "--quiet", f"--force-with-lease=refs/heads/{place.branch}:{now}", place.address, f"{commit}:refs/heads/{place.branch}")
        log(f"sent the website to {place.name}: {len(different)} file(s) are different, besides the search index. GitHub shows it at "
            f"{site['url']} within a few minutes")
        return commit
    finally:
        place.close()


def _check(settings: dict, way: str) -> str:
    place = Place(settings, way)
    try:
        heads = place.there()
        place.saved_here(heads, set())
        now = heads.get(place.branch, "")
        empty = place.git("mktree", given=b"").strip()
        commit = place.git("commit-tree", empty, "-m", "Would this be taken?").strip()
        place.git("push", "--quiet", "--dry-run", "--force", place.address, f"{commit}:refs/heads/{place.branch}")
        return f"repository: {place.name}\nthere now: {now[:7] or 'nothing yet'}\na website would be taken (nothing was sent)"
    finally:
        place.close()


def by_itself(settings: dict) -> tuple[str, str]:
    """The way the website goes with nobody choosing one, and that in words: GitHub's Action sends
    it, by the key. ("", "") where there is no website of its own yet, or the church's agent sends it."""
    from kit import tools

    if not settings.get("repository") or tools.config("make-website").get("made_by") == "agent":
        return "", ""
    return "key", (f"No way has to be chosen: GitHub's Action makes the website and sends it to {settings['repository']} each time something it shows is saved, by the way \"key\". "
                   "That key is a secret of the church's own repository, which cannot be read back, so this machine does not have it and cannot try it. Whether what was sent is live: "
                   "`uv run kit show latest`. What the Action did: the Actions tab of the church's repository on GitHub.")


def key_delivery_send(settings, file, what="website", name="", log=print, fewer=False, **_):
    return _send(settings, "key", file, what, log, fewer)


def token_delivery_send(settings, file, what="website", name="", log=print, fewer=False, **_):
    return _send(settings, "token", file, what, log, fewer)


def git_push_delivery_send(settings, file, what="website", name="", log=print, fewer=False, **_):
    return _send(settings, "git-push", file, what, log, fewer)


def key_check(settings):
    return _check(settings, "key")


def token_check(settings):
    return _check(settings, "token")


def git_push_check(settings):
    return _check(settings, "git-push")
