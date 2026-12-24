"""GitHub: sending what changed in the church's folder to its repository.

Two ways in that are programs. "git-push" has git commit and push. "token" sends the
changed files to GitHub's web address (its Git Data API) as one commit, for a machine
where git cannot be given the church's token; git is still used there, on the machine
only, to see what has changed and to bring the folder level with GitHub afterwards.

The token is never printed, and never written anywhere by this code.
"""

from __future__ import annotations

import base64
import json
import re
import subprocess
import time
import urllib.error
import urllib.request

from kit import ROOT
from kit.web import NoRedirect, trust

API = "https://api.github.com"


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0:
        raise SystemExit(f"git {args[0]} failed: {(done.stderr or done.stdout).strip()[-400:]}")
    return done.stdout


def repository(settings: dict) -> str:
    """owner/name, from the settings or from the folder's own origin."""
    named = settings.get("repository") or ""
    if not named:
        found = re.search(r"github\.com[:/]+([^/\s]+)/([^/\s]+?)(?:\.git)?/?\s*$", git("remote", "get-url", "origin"))
        if not found:
            raise SystemExit("This folder's `origin` is not a GitHub repository. Write repository = \"owner/name\" in config/github.toml.")
        named = f"{found[1]}/{found[2]}"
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


def call(settings: dict, method: str, path: str, payload: dict | None = None) -> dict:
    """One request to GitHub about the church's repository."""
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(f"{API}/repos/{repository(settings)}{path}", data=data, method=method)
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("X-GitHub-Api-Version", "2022-11-28")
    request.add_header("User-Agent", "church-kit")
    if data:
        request.add_header("Content-Type", "application/json")
    authorise(request, settings)
    moved = NoRedirect("GitHub", ["api.github.com"], "The repository was renamed or moved: put its new name in 'repository' in config/github.toml.")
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
        raise SystemExit(f"GitHub answered {err.code} to {method} {path}.{hint} {said}") from None
    except (urllib.error.URLError, TimeoutError) as err:
        raise SystemExit(f"GitHub could not be reached ({getattr(err, 'reason', err)}). Nothing was sent.") from None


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


def ahead(there: str) -> tuple[list[str], list[str], list[str]]:
    """When this folder has saved changes GitHub has not (a merge of the kit's newer
    version, made by `uv run kit update`): every file that differs from GitHub's, the kit's
    own included, the files removed, and the kit's commits the merge brought in, so the
    change sent carries the kit's history."""
    diff = git("diff", "--name-status", "--no-renames", "-z", there).split("\0")
    send, remove = [], []
    while len(diff) > 1:
        status, path = diff.pop(0), diff.pop(0)
        (remove if status == "D" else send).append(path)
    untracked, _ = changed(["."])
    send += [p for p in untracked if p not in send]
    brought = [git("rev-parse", f"{merge}^2").strip() for merge in git("rev-list", "--merges", f"{there}..HEAD").split()]
    return sorted(set(send)), sorted(set(remove) - set(send)), brought


def send(settings: dict, message: str, log=print) -> str:
    """Send what changed as one commit. Returns the commit's name, or "" when nothing had
    changed. After `uv run kit update`, the merge and the church's changes go as one
    commit, whose parents are GitHub's last and the kit's version that was merged."""
    branch = settings.get("branch") or "main"
    here = git("rev-parse", "HEAD").strip()
    files, removed = changed(list(settings["paths"]))
    brought: list[str] = []
    last_known = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"origin/{branch}"], cwd=ROOT,
                                capture_output=True, text=True).stdout.strip()
    if not files and not removed and last_known in ("", here):
        log("nothing has changed since the last time")  # and nothing is asked of GitHub
        return ""
    there = call(settings, "GET", f"/git/ref/heads/{branch}")["object"]["sha"]
    if here != there:
        if subprocess.run(["git", "merge-base", "--is-ancestor", there, "HEAD"], cwd=ROOT, capture_output=True).returncode != 0:
            raise SystemExit(f"GitHub has changes this folder does not ({there[:7]} there, {here[:7]} here), so nothing was sent. "
                             "Run `git pull` first, then send again.")
        files, removed, brought = ahead(there)
        log(f"this folder has saved changes GitHub does not have yet ({git('rev-list', '--count', f'{there}..HEAD').strip()} "
            "commit(s)); they go with this one" + (", with the kit's history" if brought else ""))
    if not files and not removed:
        log("nothing has changed since the last time")
        return ""
    tree = call(settings, "GET", f"/git/commits/{there}")["tree"]["sha"]
    entries = []
    for path in files:
        blob = call(settings, "POST", "/git/blobs", {"content": base64.b64encode((ROOT / path).read_bytes()).decode(), "encoding": "base64"})
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    entries += [{"path": path, "mode": "100644", "type": "blob", "sha": None} for path in removed]
    new_tree = call(settings, "POST", "/git/trees", {"base_tree": tree, "tree": entries})
    try:
        commit = call(settings, "POST", "/git/commits", {"message": message, "tree": new_tree["sha"], "parents": [there, *brought]})["sha"]
    except SystemExit as refused:
        if not brought:
            raise
        raise SystemExit(f"GitHub would not take the kit's history with this change ({refused}). Nothing was sent. On the "
                         "church's repository on GitHub, press Sync fork, then run `git pull` here and send again: the kit's "
                         "history is then on GitHub already.") from None
    call(settings, "PATCH", f"/git/refs/heads/{branch}", {"sha": commit})
    log(f"sent {len(files)} file(s)" + (f", removed {len(removed)}" if removed else "") + f": {commit[:7]}")
    level(commit, branch, log)
    return commit


def level(commit: str, branch: str, log=print) -> None:
    """Bring this folder level with GitHub, so git here knows what was sent. Its files are
    already what was sent, so none is touched."""
    try:
        git("fetch", "--quiet", "origin", branch)
        git("reset", "--quiet", commit)
    except SystemExit as err:
        log(f"sent, but this folder could not be brought level with GitHub ({err}). Run `git fetch` and `git reset {commit[:7]}` before the next send.")


# The way "token" ---------------------------------------------------------------------


def token_repository_send(settings: dict, message: str = "", log=print, **_) -> str:
    return send(settings, message or "Saved from the church's folder", log=log)


def token_check(settings: dict) -> str:
    """Read the repository back. Changes nothing."""
    name = repository(settings)
    about = call(settings, "GET", "")
    branch = settings.get("branch") or "main"
    head = call(settings, "GET", f"/git/ref/heads/{branch}")["object"]["sha"]
    files, removed = changed(list(settings["paths"]))
    can = (about.get("permissions") or {}).get("push")
    return (f"repository: {name} ({'private' if about.get('private') else 'public'})\n"
            f"can write: {'yes' if can else 'no' if can is False else 'GitHub did not say'}\n"
            f"branch: {branch} at {head[:7]}\n"
            f"waiting: {len(files)} file(s) to send, {len(removed)} to remove")


# The way "git-push" ------------------------------------------------------------------


def git_push_repository_send(settings: dict, message: str = "", log=print, **_) -> str:
    paths = [p for p in settings["paths"] if (ROOT / p).exists()]
    git("add", "--", *paths)
    quiet = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT)
    if quiet.returncode == 0:
        log("nothing has changed since the last push")
    else:
        git("commit", "-m", message or "Saved from the church's folder")
    git("pull", "--rebase=merges", "--autostash")  # a merge of the kit's newer version stays a merge
    git("push")
    log("pushed")
    return git("rev-parse", "HEAD").strip()


def git_push_check(settings: dict) -> str:
    """Ask GitHub whether a push would be accepted. Pushes nothing."""
    branch = settings.get("branch") or "main"
    git("push", "--dry-run", "origin", f"HEAD:{branch}")
    return f"`git push` to {git('remote', 'get-url', 'origin').strip()} would be accepted (nothing was pushed)"
