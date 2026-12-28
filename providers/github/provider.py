"""GitHub: sending what changed in the church's folder to its repository, and bringing in
what was saved there by someone else.

Two ways in that are programs. "git-push" has git do both. "token" does both through
GitHub's web address (its Git Data API), for a machine where git cannot be given the
church's token; git is still used there, on the machine only, to see what has changed and
to keep what was brought. A private repository can be read no other way on such a machine
(reading.py).

The token is never printed, and never written anywhere by this code.
"""

from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from kit import ROOT, signing
from kit.web import NoRedirect, trust

from . import reading

API = "https://api.github.com"
SITE = "https://github.com"


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", env=signing.env())
    if done.returncode != 0:
        raise SystemExit(f"git {args[0]} failed: {(done.stderr or done.stdout).strip()[-400:]}")
    return done.stdout


def named_in(address: str) -> str:
    """owner/name, where git's address is one of GitHub's, also by a name ssh was given for it
    on this machine; "" for a place that is not GitHub."""
    web = re.fullmatch(r"(?:https?|ssh|git)://(?:[^@/]*@)?(?:www\.|ssh\.)?github\.com(?::\d+)?/+([\w.-]+/[\w.-]+?)(?:\.git)?/?", address, re.I)
    short = re.fullmatch(r"(?:[\w.-]+@)?(?:(?:ssh\.)?github\.com|[\w-]{2,}):/?([\w.-]+/[\w.-]+?)(?:\.git)?/?", address, re.I)
    found = web or short
    return found[1] if found else ""


def repository(settings: dict) -> str:
    """owner/name, from the settings or from the folder's own origin."""
    named = settings.get("repository") or ""
    if not named:
        named = named_in(git("remote", "get-url", "origin").strip())
        if not named:
            raise SystemExit("This folder's `origin` is not a GitHub repository. Write repository = \"owner/name\" in config/github.toml.")
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", named):
        raise SystemExit(f"'repository' is {named!r}. It is written owner/name.")
    return named


def authorise(request: urllib.request.Request, settings: dict) -> None:
    """Put the church's token on a request: GITHUB_TOKEN on this machine, or the one named
    in `credential` in an agent's own secure store."""
    from kit import credentials

    credentials.authorise(request, settings, provider="github", key_name="GITHUB_TOKEN", hosts=["api.github.com"], missing=(
        "There is no token. Set GITHUB_TOKEN in this machine's .env or environment (docs/saving.md says how to make one), "
        "or, on an agent with a secure store of its own, name the stored token as 'credential' in config/github.toml."))


class Answered(SystemExit):
    """GitHub answered, and not with what was asked for. `code` is what it answered with."""

    def __init__(self, status: int, said: str):
        super().__init__(said)
        self.status = status


def call(settings: dict, method: str, path: str, payload: dict | None = None) -> dict:
    """One request to GitHub about the church's repository."""
    return ask(method, f"/repos/{repository(settings)}{path}", payload, lambda request: authorise(request, settings), path)


def ask(method: str, address: str, payload: dict | None, sign, path: str = "") -> dict:
    """One request to GitHub. `sign` puts the key on it; `path` is what a message calls it."""
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(f"{API}{address}", data=data, method=method)
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("X-GitHub-Api-Version", "2022-11-28")
    request.add_header("User-Agent", "church-kit")
    if data:
        request.add_header("Content-Type", "application/json")
    sign(request)
    moved = NoRedirect("GitHub", [urllib.parse.urlsplit(API).hostname], "The repository was renamed or moved: put its new name in 'repository' in config/github.toml.")
    opener = urllib.request.build_opener(moved, urllib.request.HTTPSHandler(context=trust()))
    try:
        for attempt in (1, 2, 3):
            try:
                with opener.open(request, timeout=120) as answer:
                    return json.loads(answer.read().decode() or "{}")
            except urllib.error.HTTPError:
                raise
            except (urllib.error.URLError, TimeoutError):  # the line dropped: nothing was changed, so ask again
                if attempt == 3:
                    raise
                time.sleep(2 * attempt)
    except urllib.error.HTTPError as err:
        said = err.read().decode(errors="replace")[:300]
        hint = {401: " The token was refused: it may have run out, or been made for another repository.",
                403: " The token may not write here: it needs Contents set to read and write for this repository.",
                404: " GitHub does not show this repository to the token: check 'repository', and that the token is for it."}.get(err.code, "")
        raise Answered(err.code, f"GitHub answered {err.code} to {method} {path or address}.{hint} {said}") from None
    except (urllib.error.URLError, TimeoutError) as err:
        raise SystemExit(f"GitHub could not be reached ({getattr(err, 'reason', err)}). Nothing was sent.") from None


def is_private(settings: dict, way: str) -> bool | None:
    """Whether only those the church has let in can read its repository. None when GitHub
    does not say. With the token GitHub is asked by it; otherwise it is asked as anyone would
    ask, with no key: what it shows then is what anyone can read."""
    if way == "token":
        said = call(settings, "GET", "").get("private")
        return said if isinstance(said, bool) else None
    name = repository(settings)
    for address in (f"{API}/repos/{name}", f"{SITE}/{name}"):
        request = urllib.request.Request(address, headers={"User-Agent": "church-kit"})
        try:
            with urllib.request.urlopen(request, timeout=20, context=trust() if address.startswith("https:") else None):
                return False
        except urllib.error.HTTPError as err:
            if err.code == 404:
                return True
        except OSError:
            pass  # not reached, or too slow: the other address may answer
    return None


def saves_where_it_was_asked(settings: dict, way: str, log=print) -> None:
    """Stop where git would save to another repository than the one the kit asks about. git
    has an address it reads from, may have others it pushes to, and the settings name one
    too: a repository that was renamed leaves the old name in any of them."""
    from kit import private

    if way == "token":  # it writes to the very address that is asked about
        return
    remote = (_where() or ("origin",))[0]
    listed = subprocess.run(["git", "remote", "get-url", "--push", "--all", remote], cwd=ROOT, capture_output=True, text=True)
    if listed.returncode != 0:  # there is no such remote, and what saves says so
        return
    read, pushes = git("remote", "get-url", remote).strip(), listed.stdout.split("\n")
    try:
        asked = repository(settings)
    except SystemExit:
        asked = ""
    for address in dict.fromkeys(a.strip() for a in pushes if a.strip()):
        name = named_in(address)
        if address != read and (not name or name.lower() != named_in(read).lower()):
            raise private.NotSaved(
                f"Nothing was saved: this folder reads from {_told(read)} and would push to {_told(address)}. They have to be one repository, the "
                "church's own. If it was renamed, one of them still has the old name, which the website's repository may have now, and anyone can "
                f"read that. `git remote -v` shows both. Then, with the right address: git remote set-url {remote} ADDRESS, and "
                f"git remote set-url --push {remote} ADDRESS. (More than one to push to: git config --unset-all remote.{remote}.pushurl)")
        if name and name.lower() != asked.lower():
            raise private.NotSaved(
                f"Nothing was saved: git would push to {name} ({remote}), and " + (f"the church's repository is {asked} by config/github.toml or by origin"
                if asked else "nothing says that this is the church's own") + ". Find on GitHub which one is the church's own. Then make both say it: "
                f"git remote set-url {remote} https://github.com/OWNER/NAME.git, and `repository` in config/github.toml. {private.PUSHES}")
        if not name and asked:
            log(f"note: git saves to {_told(address)}, which is not on GitHub, so nobody looked whether others can read it")


def _told(address: str) -> str:
    """An address as it may be shown: a password or a token in it is left out."""
    return named_in(address) or re.sub(r"(?<=://)[^@/]*@", "", address)


def is_the_website(settings: dict) -> bool:
    """Whether the repository named is one that holds the website the kit made: it may have
    taken the name that the church's own had."""
    request = urllib.request.Request(f"{API}/repos/{repository(settings)}/contents/made.json", headers={"User-Agent": "church-kit"})
    try:
        with urllib.request.urlopen(request, timeout=20, context=trust() if API.startswith("https:") else None):
            return True
    except OSError:
        return False


def cautions(through: str, settings: dict, confirmed: dict, needs: dict) -> list[str]:
    """Before the agent is given a job that saves: the repository is private, or it stops."""
    if through != "repository.send":
        return []
    from kit import private, providers

    provider, said = providers.get("github"), []
    try:
        private.make_sure(provider, providers.chosen(provider, "repository"), log=said.append)
    except private.NotSaved:
        raise
    except SystemExit:  # the way in is what failed, and the job is how to repair it
        said.append("Look first at the repository's page on GitHub. If it says Public beside its name, send nothing, and tell the church.")
    return said


def changed(paths: list[str]) -> tuple[list[str], list[str]]:
    """The files to send and the files to remove, among the folders that are sent."""
    paths = [p for p in paths if (ROOT / p).exists() or git("ls-files", "--", p).strip()]
    if not paths:
        return [], []
    parts = git("status", "--porcelain", "-z", "--untracked-files=all", "--", *paths).split("\0")
    send, remove = [], []
    while parts:
        entry = parts.pop(0)
        if not entry:
            continue
        status, path = entry[:2], entry[3:]
        if status[0] in "RC" or status[1] in "RC":  # renamed or copied: the old name comes next
            old = parts.pop(0)
            if "R" in status:
                remove.append(old)
        if "D" in status and not (ROOT / path).is_file():
            remove.append(path)
        elif (ROOT / path).is_file():
            send.append(path)
    return sorted(set(send)), sorted(set(remove) - set(send))


def _named(path: str, paths: list[str]) -> bool:
    """Whether a file is one of those the church has sent, or in a folder of them."""
    return any(path == p or path.startswith(f"{p}/") or p == "." for p in (str(p).strip("/") or "." for p in paths))


def only_what_is_named(there: str, paths: list[str]) -> None:
    """Stop when the changes that were saved here with git, and are not on GitHub yet, hold a
    file that is neither the kit's nor in what the church has sent (`paths`)."""
    from kit import private, update

    names = [n for n in git("diff", "--name-only", "--no-renames", "--diff-filter=d", "-z", f"{there}...HEAD").split("\0") if n]
    others = [n for n in names if not _named(n, paths) and n != update.HAS and not update.of_the_kit(n)]
    if others:
        some = ", ".join(others[:5]) + (f" and {len(others) - 5} more" if len(others) > 5 else "")
        raise private.NotSaved(
            f"Nothing was sent: a change that was saved here with git, and is not on GitHub yet, holds {some}. That is not among what this church "
            "has sent (`paths` in config/github.toml).\n"
            f"  If it is meant to go: write it in `paths`, and save again.\n"
            f"  If it is not: `git reset --soft {there[:10]}` opens the changes that wait here, with every file as it is; `git restore --staged .` "
            "leaves them unsaved, and the next `uv run kit save` sends only what `paths` names. (After `uv run kit update`, do that before the update, not after it.)")


def ahead(there: str, paths: list[str]) -> tuple[list[str], list[str]]:
    """When this folder has saved changes GitHub has not (the kit's newer version, taken in
    by `uv run kit update`): the files those changed, the kit's own included, and what has
    changed since in the folders that are sent; and the files removed."""
    only_what_is_named(there, paths)
    send, remove = [], []
    for named, how in ((False, f"{there}..HEAD"), (True, there)):  # outside those folders, as it was saved and not as it is now
        diff = git("diff", "--name-status", "--no-renames", "-z", how).split("\0")
        while len(diff) > 1:
            status, path = diff.pop(0), diff.pop(0)
            if _named(path, paths) == named:
                (remove if status == "D" else send).append(path)
    send += changed(paths)[0]  # and what git does not know yet
    return sorted(set(send)), sorted(set(remove) - set(send))


def modes() -> dict[str, str]:
    """How git keeps each file it knows here: "100755" for one that can be run, "120000" for a link."""
    out = {}
    for line in git("ls-files", "-s", "-z").split("\0"):
        if line:
            about, _, path = line.partition("\t")
            out[path] = about.split(" ")[0]
    return out


AT_ONCE = 3_000_000  # letters of text in one request


def lay_down(settings: dict, tree: str, entries: list[tuple[dict, bytes]], removed: list[str]) -> str:
    """Make a folder on GitHub from the one named `tree`, with these files put in and those
    taken out. Text goes many files to a request, since GitHub takes only so many requests an
    hour; anything else goes by itself. Returns the new folder's name."""
    waiting = [{"path": path, "mode": "100644", "type": "blob", "sha": None} for path in removed]
    size = 0

    def hand_over() -> None:
        nonlocal tree, waiting, size
        tree = call(settings, "POST", "/git/trees", {"base_tree": tree, "tree": waiting})["sha"]
        waiting, size = [], 0

    for entry, content in entries:
        try:
            text = content.decode("utf-8") if b"\0" not in content else None
        except UnicodeDecodeError:
            text = None
        if text is None:
            made = call(settings, "POST", "/git/blobs", {"content": base64.b64encode(content).decode(), "encoding": "base64"})
            waiting.append({**entry, "sha": made["sha"]})
            continue
        if waiting and size + len(text) > AT_ONCE:
            hand_over()
        waiting.append({**entry, "content": text})
        size += len(text)
    if waiting:
        hand_over()
    return tree


def _workflows_too(files: list[str]) -> str:
    """What to do where GitHub does not take a change to a workflow from this machine."""
    return (f"This change has {', '.join(files)} in it, and GitHub takes that only from somebody who may also change workflows. Two ways: give the token "
            "\"Workflows: Read and write\" as well, and save again; or have a machine where an owner is signed in to GitHub send that one file ahead, "
            "then here `uv run kit pull`, and save again. Both are in docs/providers/github.md, \"A change to a workflow\".")


def send(settings: dict, message: str, log=print) -> str:
    """Send what changed as one commit on top of GitHub's last. Returns the commit's name, or
    "" when nothing had changed. After `uv run kit update`, the kit's new files and the
    church's changes go together, as one ordinary commit: nothing of the kit's own history
    goes with it, which GitHub would take only from a fork."""
    from kit import private

    branch = settings.get("branch") or "main"
    here = git("rev-parse", "HEAD").strip()
    files, removed = changed(list(settings["paths"]))
    last_known = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"origin/{branch}"], cwd=ROOT,
                                capture_output=True, text=True).stdout.strip()
    if not files and not removed and last_known in ("", here):
        log("nothing has changed since the last time")  # and nothing is asked of GitHub
        return ""
    there = call(settings, "GET", f"/git/ref/heads/{branch}")["object"]["sha"]
    if here != there:
        if not reading.holds(there) or not reading.leads_to(there, "HEAD"):
            raise SystemExit(f"GitHub has changes this folder does not ({there[:7]} there, {here[:7]} here), so nothing was sent. "
                             "Run `uv run kit pull` first, then send again.")
        files, removed = ahead(there, list(settings["paths"]))
        log(f"this folder has saved changes GitHub does not have yet ({git('rev-list', '--count', f'{there}..HEAD').strip()} "
            "commit(s)); they go with this one")
    if not files and not removed:
        log("nothing has changed since the last time")
        return ""
    tree = call(settings, "GET", f"/git/commits/{there}")["tree"]["sha"]
    known, names, entries = modes(), {}, []
    for path in files:
        here_now = _named(path, list(settings["paths"]))
        link = (ROOT / path).is_symlink() if here_now else known.get(path) == "120000"
        content = (os.readlink(ROOT / path).encode() if here_now and link else (ROOT / path).read_bytes() if here_now else
                   subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT, capture_output=True, check=True).stdout)
        names[path] = reading.keep("blob", content)  # so that nothing just sent is asked for again
        entry = {"path": path, "mode": "120000" if link else "100755" if known.get(path) == "100755" else "100644", "type": "blob"}
        entries.append((entry, content))
    try:
        new_tree = lay_down(settings, tree, entries, removed)
        arrived = call(settings, "GET", f"/git/trees/{new_tree}?recursive=1")
        there_now = {e["path"]: e["sha"] for e in arrived["tree"]}
        wrong = [p for p, name in names.items() if there_now.get(p) != name] if not arrived.get("truncated") else []
        if wrong:
            raise SystemExit(f"GitHub did not take {', '.join(wrong[:3])} as they are here, so nothing was saved. Run it again.")
        commit = call(settings, "POST", "/git/commits", {"message": message, "tree": new_tree, "parents": [there]})["sha"]
        try:
            call(settings, "PATCH", f"/git/refs/heads/{branch}", {"sha": commit})
        except Answered as refused:  # it has more than one way of saying that the branch has moved
            if refused.status != 422 or call(settings, "GET", f"/git/ref/heads/{branch}")["object"]["sha"] == there:
                raise
            raise private.NotSaved("Somebody else saved to GitHub at the same moment, so nothing was sent. What is waiting here is as it was. "
                                   "Run `uv run kit pull` first, then save again.") from None
    except SystemExit as refused:
        if isinstance(refused, private.NotSaved):
            raise
        workflows = [p for p in (*files, *removed) if p.startswith(".github/workflows/")]
        if not workflows or not re.search(r"answered (403|404|422)", str(refused)):
            raise
        raise SystemExit(f"{refused}\n{_workflows_too(workflows)} Nothing was saved on GitHub.") from None
    log(f"sent {len(files)} file(s)" + (f", removed {len(removed)}" if removed else "") + f": {commit[:7]}")
    level(settings, commit, branch, log)
    return commit


def level(settings: dict, commit: str, branch: str, log=print) -> None:
    """Bring this folder level with GitHub, so git here knows what was sent. Its files are
    already what was sent, so none is touched."""
    try:
        reading.bring(lambda path: call(settings, "GET", path), commit, log=log)
        git("reset", "--quiet", commit)
        git("update-ref", f"refs/remotes/origin/{branch}", commit)
    except SystemExit as err:
        log(f"sent, but this folder could not be brought level with GitHub ({err}). Run `uv run kit pull` before the next save.")


def _look_whose(settings: dict) -> None:
    """Stop where the repository named is the website's."""
    from kit import private

    if is_the_website(settings):
        raise SystemExit("Nothing was brought in or sent: " + private.the_websites(repository(settings)))


def _head(settings: dict, branch: str) -> str:
    """The saved change the branch is at on GitHub."""
    try:
        return call(settings, "GET", f"/git/ref/heads/{branch}")["object"]["sha"]
    except Answered as said:
        if said.status == 404:
            _look_whose(settings)
        raise


def pull(settings: dict, log=print) -> str:
    """Bring in what was saved to GitHub since, through GitHub's web address. Returns the
    commit this folder is then at."""
    settings, branch = {**settings, "repository": repository(settings)}, settings.get("branch") or "main"
    there = _head(settings, branch)
    reading.bring(lambda path: call(settings, "GET", path), there, log=log)
    git("update-ref", f"refs/remotes/origin/{branch}", there)
    return reading.take_in(there, log=log)


def copy(settings: dict, folder: Path, whole: bool = False, log=print) -> str:
    """A fresh copy of the church's repository in an empty folder, by the token alone: the
    files as they are now, and with `whole` every saved change before them too."""
    name, branch = repository(settings), settings.get("branch") or "main"
    there = call(settings, "GET", f"/git/ref/heads/{branch}")["object"]["sha"]
    folder.mkdir(parents=True, exist_ok=True)
    was, reading.ROOT = reading.ROOT, folder
    try:
        reading.git("init", "--quiet")
        reading.git("symbolic-ref", "HEAD", f"refs/heads/{branch}")
        reading.git("remote", "add", "origin", f"{SITE}/{name}.git")
        reading.bring(lambda path: call({**settings, "repository": name}, "GET", path), there, log=log, alone=not whole)
        reading.git("reset", "--quiet", "--hard", there)
        reading.git("update-ref", f"refs/remotes/origin/{branch}", there)
    finally:
        reading.ROOT = was
    return there


# The way "token" ---------------------------------------------------------------------


def token_repository_send(settings: dict, message: str = "", log=print, **_) -> str:
    return send(settings, message or "Saved from the church's folder", log=log)


def token_repository_fetch(settings: dict, log=print, **_) -> str:
    return pull(settings, log=log)


def token_check(settings: dict) -> str:
    """Read the repository back. Changes nothing."""
    name = repository(settings)
    about = call(settings, "GET", "")
    branch = settings.get("branch") or "main"
    head = _head(settings, branch)
    files, removed = changed(list(settings["paths"]))
    can = (about.get("permissions") or {}).get("push")
    return (f"repository: {name} ({'private' if about.get('private') else 'public'})\n"
            f"can write: {'yes' if can else 'no' if can is False else 'GitHub did not say'}\n"
            f"branch: {branch} at {head[:7]}\n"
            f"waiting: {len(files)} file(s) to send, {len(removed)} to remove")


# The way "git-push" ------------------------------------------------------------------


def _where() -> tuple[str, str] | None:
    """Where this folder's branch is pushed to: the remote and the branch there."""
    done = subprocess.run(["git", "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"], cwd=ROOT, capture_output=True, text=True)
    remote, _, branch = done.stdout.strip().partition("/")
    return (remote, branch) if done.returncode == 0 and branch else None


def _fetch(settings: dict, remote: str, branch: str) -> str:
    """What is saved there now, brought here and not yet into the folder."""
    try:
        git("fetch", "--quiet", remote, branch)
    except SystemExit as said:
        if "remote ref" in str(said):  # there is no such branch, as in the website's repository
            name = named_in(git("remote", "get-url", remote).strip())
            _look_whose({**settings, "repository": name} if name else settings)
        raise
    there = git("rev-parse", "FETCH_HEAD").strip()
    reading.one_church(there)
    git("update-ref", f"refs/remotes/{remote}/{branch}", there)
    return there


def git_push_repository_send(settings: dict, message: str = "", log=print, **_) -> str:
    from kit import private

    saves_where_it_was_asked(settings, "git-push", log)
    paths = [p for p in settings["paths"] if (ROOT / p).exists() or git("ls-files", "--", p).strip()]
    remote, branch = _where() or ("origin", settings.get("branch") or "main")
    there = _fetch(settings, remote, branch)
    only_what_is_named(there, list(settings["paths"]))
    git("add", "--", *paths)
    staged = [n for n in git("diff", "--cached", "--name-only", "--no-renames", "-z").split("\0") if n]
    if others := [n for n in staged if not _named(n, list(settings["paths"]))]:
        git("reset", "--quiet", "--", *others)  # somebody had it ready for a saving of their own: it stays as it is here
    quiet = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT)
    if quiet.returncode == 0:
        log("nothing has changed since the last push")
    else:
        git("commit", "--quiet", "-m", message or "Saved from the church's folder")
    if not reading.leads_to(there, "HEAD"):
        try:
            reading.take_in(there, log=log)
        except SystemExit as clash:
            raise private.NotSaved(f"{clash}\nNothing was sent. What you saved is kept in this folder, and goes with the next `uv run kit save` once that is settled.") from None
    if reading.leads_to("HEAD", there):
        return ""  # nothing new here, and nothing left from before to push
    try:
        git("push", "--quiet", *(["--set-upstream"] if _where() is None else []), remote, f"HEAD:refs/heads/{branch}")
    except SystemExit as refused:
        if not re.search(r"workflow.*\b(scope|permission)|refusing to allow .*workflow", str(refused), re.S):
            raise
        named = [n for n in git("diff", "--name-only", "-z", there, "HEAD", "--", ".github/workflows").split("\0") if n]
        raise SystemExit(f"{refused}\n{_workflows_too(named)} What you saved is kept in this folder.") from None
    git("update-ref", f"refs/remotes/{remote}/{branch}", "HEAD")
    log("pushed")
    return git("rev-parse", "HEAD").strip()


def git_push_repository_fetch(settings: dict, log=print, **_) -> str:
    from kit import private

    try:
        saves_where_it_was_asked(settings, "git-push", log=lambda line: None)
    except private.NotSaved as said:  # what is there can be read all the same
        log(f"note: a save from this folder would stop. {said}")
    return reading.take_in(_fetch(settings, *(_where() or ("origin", settings.get("branch") or "main"))), log=log)


def git_push_check(settings: dict) -> str:
    """Ask GitHub whether a push would be accepted. Pushes nothing."""
    saves_where_it_was_asked(settings, "git-push", log=lambda line: None)
    remote, branch = _where() or ("origin", settings.get("branch") or "main")
    git("push", "--dry-run", remote, f"HEAD:refs/heads/{branch}")
    return f"`git push` to {_told(git('remote', 'get-url', '--push', remote).strip())} would be accepted (nothing was pushed)"
