"""Bringing a repository's saved changes here through GitHub's web address, with git used
on this machine only.

git names everything it keeps by what is in it. So each file, folder and commit GitHub
hands over is kept here under the name git works out for it, and one that comes out with
another name than GitHub's is not what GitHub has, and is refused. What is here afterwards
is what `git fetch` would have brought.
"""

from __future__ import annotations

import base64
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from kit import ROOT, locks, records, signing, unsaved

TOGETHER = 6  # files asked for at once


def run(*args: str, given: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, input=given, capture_output=True, env=signing.env(ROOT))


def git(*args: str, given: bytes | None = None) -> str:
    done = run(*args, given=given)
    if done.returncode != 0:
        raise SystemExit(f"git {args[0]} failed: {(done.stderr or done.stdout).decode(errors='replace').strip()[-400:]}")
    return done.stdout.decode(errors="replace")


def holds(name: str) -> bool:
    """Whether git here has the thing of that name."""
    return run("cat-file", "-e", name).returncode == 0


def leads_to(older: str, newer: str) -> bool:
    """Whether the commit `newer` was made on top of `older`."""
    return run("merge-base", "--is-ancestor", older, newer).returncode == 0


def keep(kind: str, content: bytes) -> str:
    """Keep one thing in this folder's git, and return its name."""
    return git("hash-object", "-w", *(["--no-filters"] if kind == "blob" else []), "-t", kind, "--stdin", given=content).strip()


# A commit ----------------------------------------------------------------------------


def _zones() -> list[str]:
    """Every distance from Greenwich a clock may be set to, the likeliest first."""
    minutes = [0] + [sign * m for m in range(15, 14 * 60 + 1, 15) for sign in (-1, 1)]
    minutes.sort(key=lambda m: (m % 60 != 0, abs(m)))
    return [f"{'-' if m < 0 else '+'}{abs(m) // 60:02d}{abs(m) % 60:02d}" for m in minutes]


def written(about: dict):
    """The ways a commit's own text may have stood, from what GitHub says of it. GitHub
    gives times as Greenwich has them, so the clock it was made by has to be tried."""
    signed = about.get("verification") or {}
    if signed.get("payload") and signed.get("signature"):
        head, _, message = signed["payload"].partition("\n\n")
        for signature in dict.fromkeys((signed["signature"], signed["signature"].rstrip("\n"), signed["signature"].rstrip("\n") + "\n")):
            yield f"{head}\ngpgsig " + signature.replace("\n", "\n ") + f"\n\n{message}"
        return
    who = {}
    for role in ("author", "committer"):
        person = about[role]
        who[role] = (f"{role} {person['name']} <{person['email']}> "
                     f"{int(datetime.fromisoformat(person['date'].replace('Z', '+00:00')).timestamp())}")
    head = f"tree {about['tree']['sha']}\n" + "".join(f"parent {p['sha']}\n" for p in about["parents"])
    zones = _zones()
    for one, other in [(z, z) for z in zones] + [(a, b) for a in zones for b in zones if a != b]:
        for end in ("\n", ""):
            yield f"{head}{who['author']} {one}\n{who['committer']} {other}\n\n{about['message']}{end}"


def keep_commit(about: dict) -> None:
    import hashlib

    for text in written(about):
        content = text.encode()
        if hashlib.sha1(b"commit %d\0" % len(content) + content).hexdigest() == about["sha"]:
            keep("commit", content)
            return
    raise SystemExit(f"The saved change {about['sha'][:7]} cannot be read through GitHub's web address as git keeps it, so nothing was "
                     "brought in. Make a fresh copy of the repository beside this folder instead (`churchkit pull --new FOLDER`), "
                     "and move `work/` and `.env` into it.")


# What is in it -----------------------------------------------------------------------


def _files(ask, tree: str, log) -> None:
    """Keep a commit's whole tree here: its files first, then the folders that name them."""
    if holds(tree):  # a folder is kept only after everything in it
        return
    folders: dict[str, list[dict]] = {}

    def look(name: str, whole: bool, under: str) -> None:
        answer = ask(f"/git/trees/{name}" + ("?recursive=1" if whole else ""))
        if whole and answer.get("truncated"):  # too much for one answer: folder by folder
            return look(name, False, under)
        folders.setdefault(under, [])
        for entry in answer["tree"]:
            path = f"{under}/{entry['path']}" if under else entry["path"]
            parent, _, last = path.rpartition("/")
            folders.setdefault(parent, []).append({**entry, "path": last})
            if entry["type"] == "tree":
                folders.setdefault(path, [])
                if not whole:
                    look(entry["sha"], True, path)

    look(tree, True, "")
    wanted = {e["sha"] for entries in folders.values() for e in entries if e["type"] == "blob"}
    here = git("cat-file", "--batch-check=%(objectname) %(objecttype)", given="".join(f"{s}\n" for s in sorted(wanted)).encode())
    missing = [line.split()[0] for line in here.splitlines() if line.endswith(" missing")]
    if len(missing) > 50:
        log(f"bringing {len(missing)} files; this may take a few minutes")

    def fetch(name: str) -> None:
        content = base64.b64decode(ask(f"/git/blobs/{name}")["content"])
        if keep("blob", content) != name:
            raise SystemExit("A file did not arrive as GitHub has it. Nothing was brought in. Run it again.")

    with ThreadPoolExecutor(TOGETHER) as pool:
        for _ in pool.map(fetch, missing):
            pass
    for path in sorted(folders, key=lambda p: p.count("/") + bool(p), reverse=True):  # the deepest first
        lines = "".join(f"{e['mode'].zfill(6)} {e['type']} {e['sha']}\t{e['path']}\0" for e in folders[path])
        # A folder's own name is not asked for again: the one above it, and at last the
        # commit's, come out right only when every one below did.
        made = git("mktree", "--missing", "-z", given=lines.encode()).strip()
        if not path and made != tree:
            raise SystemExit("The folder did not arrive as GitHub has it. Nothing was brought in. Run it again.")


def bring(ask, commit: str, log=print, alone: bool = False) -> None:
    """Keep a commit here, and every one before it that is not here yet. `ask(path)` reads
    from the repository's web address. `alone` brings that one without what came before."""
    waiting, found = [commit], []
    seen = set()
    while waiting:
        name = waiting.pop()
        if name in seen or holds(f"{name}^{{commit}}"):
            continue
        seen.add(name)
        about = ask(f"/git/commits/{name}")
        found.append(about)
        if not alone:
            waiting += [p["sha"] for p in about["parents"]]
    before = {about["sha"]: [p["sha"] for p in about["parents"]] for about in found}
    if found and not alone and holds("HEAD") and all(p in before for ps in before.values() for p in ps):
        _another()  # it goes back to its beginning without meeting what is here, and no file of it is needed to say so
    if alone:
        shallow = ROOT / git("rev-parse", "--git-path", "shallow").strip()
        shallow.write_text(f"{commit}\n", encoding="ascii", newline="\n")
        before = {commit: []}
    left = {about["sha"]: about for about in found}
    while left:  # a commit is kept only once those before it are, so a stop half way leaves nothing broken
        ready = [name for name in left if not any(p in left for p in before[name])]
        for name in ready:
            _files(ask, left[name]["tree"]["sha"], log)
            keep_commit(left.pop(name))


# Into the folder ---------------------------------------------------------------------


def take_in(there: str, log=print) -> str:
    """Bring this folder to the commit `there`, which git already has here, keeping what was
    changed here and not yet saved. Where the same lines were changed in both, nothing is
    changed, and it says so. Nothing else of the kit's writes to the folder meanwhile."""
    with records.BOOKS:
        held = locks.wait("the folder", "pull")
        try:
            _put_back(log)
            return _take_in(there, log)
        finally:
            locks.let_go(held)


def _put_back(log) -> None:
    """After a pull that was stopped half way: this folder as it was, with what was not saved."""
    was = unsaved.waiting()
    if not was:
        return
    if (ROOT / git("rev-parse", "--git-path", "rebase-merge").strip()).exists():
        run("rebase", "--abort")
    since = git("stash", "create").strip()  # the files as they are now: half brought in, or worked on since
    if since and run("diff", "--quiet", was["at"], since).returncode != 0 and run("diff", "--quiet", was["stash"], since).returncode != 0:
        git("stash", "store", "-m", "ChurchKit: the files as a pull that was stopped left them", since)
        log(f"the files were not as the pull that was stopped found them. As they were just now is kept too: git stash show -p {since[:10]}")
    now = git("rev-parse", "HEAD").strip()
    git("reset", "--quiet", "--hard", "HEAD")
    if run("stash", "apply", "--quiet", was["stash"]).returncode != 0:
        git("reset", "--quiet", "--hard", "HEAD")
        if now != was["at"] and leads_to(was["at"], now) and not git("rev-list", "HEAD", "--not", "--remotes").strip():
            git("reset", "--quiet", "--hard", was["at"])  # what had come is brought in again, and what clashes is said then
            git("stash", "apply", "--quiet", was["stash"])
        else:
            unsaved.NOTE.unlink(missing_ok=True)
            raise SystemExit("What was not saved when a pull was stopped half way cannot be put back by itself, because the same lines were "
                             f"changed since. It is kept in git: `git stash apply {was['stash'][:10]}` shows each place, to be settled by hand.")
    unsaved.let_go(was["stash"])
    log("put back what was not saved when a pull was stopped half way")


def one_church(there: str) -> None:
    """Stop where what is saved there has nothing in common with this folder. A website's
    repository may have taken the name that the church's own had."""
    if run("merge-base", "HEAD", there).returncode != 0:
        _another()


def _another() -> None:
    from kit import private

    raise SystemExit("Nothing was brought in or sent: the repository there has nothing in common with this folder, so it is another one. The church's own "
                     "may have been renamed, and its website's taken the old name. Find its name on GitHub, then: git remote set-url origin "
                     "https://github.com/OWNER/NAME.git, and the same in `repository` in config/github.toml where that is written. " + private.PUSHES)


NO_GUESS = ("-c", "merge.directoryRenames=false")


def _together(there: str) -> tuple[subprocess.CompletedProcess, list[str]]:
    """What was saved here and not yet sent, put together with what came, and the files that
    could not be. It goes on top of what came, one change after another, where that works.
    Where it does not, the two are joined as they stand now: only a file that differs in both
    can clash then, and not one that came to be the same by another road. A join that was made
    here (an update by a kit older than 0.8) is never made again, since what was settled in it
    would be lost. git is told not to guess that a new file belongs in the folder its neighbours
    went to: a file stays where whoever saved it put it, as `churchkit update` has it too."""
    if not git("rev-list", "--merges", f"{there}..HEAD").strip():
        done = run(*NO_GUESS, "rebase", "--quiet", there)
        if done.returncode == 0:
            return done, []
        run("rebase", "--abort")
    done = run(*NO_GUESS, "merge", "--quiet", "--no-ff", "--no-edit", "-m", "What was saved here, and what others saved", there)
    clash = [p for p in git("diff", "--name-only", "--diff-filter=U", "-z").split("\0") if p]
    if done.returncode != 0:
        run("merge", "--abort")
    return done, clash


def _take_in(there: str, log) -> str:
    one_church(there)
    here = git("rev-parse", "HEAD").strip()
    if leads_to(there, "HEAD"):
        log("this folder already has everything that is saved")
        return here
    names = [n for n in git("diff", "--name-only", "-z", f"HEAD...{there}").split("\0") if n]
    # Here and not kept by git. One that git is told to ignore it would write over without a word.
    kept_here = set(git("ls-files", "-z").split("\0"))
    if both := sorted(n for n in names if n not in kept_here and (ROOT / n).is_file()):
        same = [p for p in both if git("hash-object", "--", p).strip() == run("rev-parse", f"{there}:{p}").stdout.decode().strip()]
        if len(same) < len(both):
            raise SystemExit("Nothing was brought in: these files are new here and new on GitHub too, and differ: "
                             f"{', '.join(p for p in both if p not in same)}. Move yours aside, run `churchkit pull`, and put into the "
                             "one that came what yours had.")
    aside = {path: (ROOT / path).read_bytes() for path in both}
    for path in aside:
        (ROOT / path).unlink()  # the same file arrives
    kept = unsaved.keep(here)
    if kept:
        git("reset", "--quiet", "--hard", "HEAD")

    def back() -> None:
        git("reset", "--quiet", "--hard", here)
        for path, content in aside.items():
            (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / path).write_bytes(content)
        if kept:
            git("stash", "apply", "--quiet", kept)
            unsaved.let_go(kept)

    if leads_to("HEAD", there):
        done = run("merge", "--quiet", "--ff-only", there)
    else:
        done, clash = _together(there)
        if done.returncode != 0 and not clash:
            back()
            raise SystemExit("Nothing was brought in, and this folder is as it was: git could not put what was saved here together with what came.\n"
                             + (done.stderr or done.stdout).decode(errors="replace").strip()[-400:])
    if done.returncode != 0:
        back()
        raise SystemExit("Nothing was brought in: what was saved here and what was saved on GitHub change the same lines"
                         + (f" of {', '.join(clash[:5])}" + (f" and {len(clash) - 5} more" if len(clash) > 5 else "") if clash else "") + ". "
                         f"This folder is as it was. The change on GitHub is {there[:7]}; `git merge {there[:7]}` shows each place, "
                         "to be settled by hand.\n" + (done.stderr or done.stdout).decode(errors="replace").strip()[-400:])
    if kept and run(*NO_GUESS, "stash", "apply", "--quiet", kept).returncode != 0:
        both = [p for p in git("diff", "--name-only", "--diff-filter=U", "-z").split("\0") if p]
        back()
        raise SystemExit("Nothing was brought in: these files were changed here, and not saved, in the same places as on GitHub: "
                         f"{', '.join(both) or 'see git status'}. This folder is as it was. Put your change to each aside, run "
                         "`churchkit pull`, and make it again on what came.")
    if kept:
        unsaved.let_go(kept)
    now = git("rev-parse", "HEAD").strip()
    log(f"brought in {len(names)} changed file(s): this folder is now at {now[:7]}" + (", with what was not saved kept" if kept else ""))
    return now
