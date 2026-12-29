"""Bringing a newer version of the kit into the church's folder: `churchkit update`.

A church's repository shares no history with the kit's: it may be private, and GitHub
keeps the two apart. So the folder records which commit of the kit it has
(agent/kit.json, written here and nowhere else), and an update lays the difference
between that commit and the new version's over the church's files, as one ordinary saved
change. git does the laying: it is shown the church's files and the kit's new ones as two
changes made to the commit the folder had, and merges them. That is done in a folder of
its own, so that the church's is changed only once everything has come out right, and in
the same way by every version of git.

What a church wrote in its own files is never changed. What it changed in the kit's files
is kept where the kit did not change the same lines; where it did, the kit's stands, and it
is said (docs/updating.md, "Whose files are whose"). Nothing is sent: the church's own way
of saving sends the update, with whatever it asks the church to change, as one saved
change (`churchkit save`).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path, PurePosixPath

from . import ROOT, signing

UPSTREAM = "https://github.com/solafide-dev/church-kit.git"
CHURCH_FOLDERS = ("config", "data", "resources", "design", "branding", "custom", "agent")  # branding/: a church that has not moved to design/ yet
HAS = "agent/kit.json"  # which kit this folder has: {"version", "commit"}
TAG = re.compile(r"refs/tags/v(\d+(?:\.\d+)+)(?:\^\{\})?$")


def whose(path: str) -> str:
    """"church" or "kit": who a file in the church's folder belongs to."""
    parts = PurePosixPath(path).parts
    if not parts:
        return "kit"
    if path == "church.toml":
        return "church"
    if parts[0] in CHURCH_FOLDERS:
        return "kit" if len(parts) == 2 and parts[1] == "README.md" else "church"
    if parts[0] == "flows":
        return "kit" if len(parts) > 2 and parts[1] == "examples" else "church"
    if parts[:2] == (".github", "workflows"):
        return "kit" if parts[-1] == "site.yml" else "church"
    return "kit"


OF_THE_KIT = ("kit/", "contracts/", "docs/", "tests/", "tools/", "providers/", "checks/", "flows/examples/", ".agents/skills/")
ITS_FILES = ("AGENTS.md", "CLAUDE.md", "README.md", "CHANGELOG.md", "LICENSE", "pyproject.toml", "uv.lock", ".gitignore", ".gitattributes", ".env.example", ".claude/skills", ".grok/skills", "churchkit", "churchkit.cmd")


def of_the_kit(path: str) -> bool:
    """Whether a file is one the kit comes with. `whose` says who a file belongs to when both
    have it; a file that neither knows is nobody's here."""
    return path in ITS_FILES or path.startswith(OF_THE_KIT) or whose(path) == "kit" and (path.count("/") == 1 and path.endswith("/README.md") or path.startswith(".github/workflows/"))


def git(*args: str, check: bool = True, at: Path | None = None, given: str | None = None) -> subprocess.CompletedProcess:
    done = subprocess.run(["git", *args], cwd=at or ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          input=given, env=signing.env())
    if check and done.returncode != 0:
        raise SystemExit(f"git {args[0]} failed: {(done.stderr or done.stdout).strip()[-400:]}")
    return done


def _settings() -> dict:
    from . import providers

    try:
        return providers.settings_for(providers.get("github"))
    except Exception:  # a church with no GitHub provider still updates from the kit
        return {}


def upstream() -> str:
    """Where the kit's new versions come from: the setting `upstream` in
    config/github.toml, or the kit's own repository."""
    return str(_settings().get("upstream") or UPSTREAM)


def held() -> str:
    """The version this church has chosen to stay at (`hold` in config/github.toml), or ""."""
    return str(_settings().get("hold") or "").lstrip("v")


def order(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version))


def versions_in(listing: str) -> dict[str, str]:
    """Each released version in a list of a repository's names, with its commit: every
    release has a tag, v0.8.0."""
    out = {}
    for line in listing.splitlines():
        name, _, ref = line.partition("\t")
        if found := TAG.search(ref.strip()):
            if found[1] not in out or ref.strip().endswith("^{}"):  # the commit a signed tag stands for
                out[found[1]] = name.strip()
    return out


# Which kit is here -------------------------------------------------------------------


def _version_in(text: str) -> str:
    try:
        return str(tomllib.loads(text)["project"]["version"])
    except (tomllib.TOMLDecodeError, KeyError, TypeError):
        return ""


def _version_at(commit: str) -> str:
    done = git("show", f"{commit}:pyproject.toml", check=False)
    return _version_in(done.stdout) if done.returncode == 0 else ""


def recorded() -> dict:
    """What agent/kit.json says, or {} when it is not there or says nothing."""
    try:
        said = json.loads((ROOT / HAS).read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}
    return said if isinstance(said, dict) and re.fullmatch(r"[0-9a-f]{40,64}", str(said.get("commit") or "")) else {}


def _have(commit: str) -> bool:
    return git("cat-file", "-e", f"{commit}^{{commit}}", check=False).returncode == 0


def base(theirs: str, source: str) -> str:
    """The commit of the kit this folder has. It is recorded by each update. A folder that
    was never updated this way (a new church's, or one brought here by an older kit) has
    nothing recorded, or an older one: then it is the commit of the kit both histories
    have, or the one of the same version whose files are most like the ones here."""
    here = _version_at("HEAD")
    said = recorded()
    if said and said.get("version") == here:
        if not _have(said["commit"]):
            git("fetch", "--quiet", "--no-tags", source, said["commit"], check=False)
        if _have(said["commit"]):
            return said["commit"]
    shared = git("merge-base", "HEAD", theirs, check=False).stdout.strip()
    if shared and _version_at(shared) == here:
        return shared
    commits = git("rev-list", theirs).stdout.split()
    alike = []
    for commit in commits:
        if here and _version_at(commit) == here:
            differ = [p for p in git("diff", "--name-only", "-z", commit, "HEAD").stdout.split("\0") if p and whose(p) == "kit"]
            alike.append((len(differ), len(alike), commit))
    if alike:
        return min(alike)[2]
    if shared:
        return shared
    raise SystemExit(f"This folder says it has ChurchKit {here or '(no version)'}, and the kit's repository ({source}) has no such version, so "
                     "what changed since cannot be worked out. Nothing was changed. Look at `version` in pyproject.toml, and at "
                     "`upstream` in config/github.toml.")


# The update --------------------------------------------------------------------------


def _tree(commit: str) -> dict[str, tuple[str, str]]:
    """Every file of a commit: {path: (mode, name)}."""
    out = {}
    for line in git("ls-tree", "-r", "-z", commit).stdout.split("\0"):
        if line:
            about, _, path = line.partition("\t")
            mode, _, name = about.split(" ")
            out[path] = (mode, name)
    return out


def _index(at: Path) -> dict[str, tuple[str, str]]:
    """Every file as the merge left it, but for those it could not settle."""
    out = {}
    for line in git("ls-files", "-s", "-z", at=at).stdout.split("\0"):
        if line:
            about, _, path = line.partition("\t")
            mode, name, stage = about.split(" ")
            if stage == "0":
                out[path] = (mode, name)
    return out


TURNS = 5  # how often it is worked out afresh, when somebody saves in the meantime


def _put(at: Path, path: str, entry: tuple[str, str] | None) -> None:
    """Make one file of the update what `entry` says, or take it out."""
    if entry is None:
        git("update-index", "--force-remove", "--", path, at=at)
    else:
        git("update-index", "--add", "--cacheinfo", f"{entry[0]},{entry[1]},{path}", at=at)


def lay_over(at_first: str, was: str, theirs: str, version: str) -> tuple[str, dict[str, str]]:
    """The saved change that brings this folder, as it is at its commit `at_first`, from the kit's commit `was` to `theirs`, and
    {path: whose} for each file both had changed in the same place. The folder itself is not
    touched."""
    ours = git("commit-tree", f"{at_first}^{{tree}}", "-p", was, "-m", "The church's files").stdout.strip()
    new = git("commit-tree", f"{theirs}^{{tree}}", "-p", was, "-m", "The kit's files").stdout.strip()
    before, church, kit = _tree(was), _tree(ours), _tree(new)
    settled: dict[str, str] = {}
    place = Path(tempfile.mkdtemp(prefix="kit-update-"))
    at = place / "folder"
    try:
        git("worktree", "add", "--quiet", "--detach", str(at), ours)
        done = git("-c", "merge.directoryRenames=false", "merge", "--quiet", "--no-commit", "--no-ff", new, at=at, check=False)
        both = [p for p in git("diff", "--name-only", "--diff-filter=U", "-z", at=at).stdout.split("\0") if p]
        if done.returncode != 0 and not both:
            raise SystemExit(f"git could not lay the kit's new version over this folder: {(done.stderr or done.stdout).strip()[-400:]}")
        for path in both:
            if whose(path) == "kit":
                _put(at, path, kit.get(path))
                settled[path] = "kit"
        now = _index(at)
        for path in sorted({*before, *church, *kit, *now}):
            if whose(path) != "church" or church.get(path) == before.get(path) and not (path.startswith("data/") and path in church):
                continue  # but nothing in data/ is ever the kit's to change: data/kit.json says which format the church's data is in
            if now.get(path) != church.get(path):
                _put(at, path, church.get(path))  # what a church wrote, or took away, is as it left it
            if kit.get(path) not in (before.get(path), church.get(path)):
                settled[path] = "church"
        for path in both:  # what is left had the kit's name for one of the church's files
            if path not in settled:
                _put(at, path, church.get(path))
                settled[path] = "church"
        record = json.dumps({"version": version, "commit": theirs}, indent=1) + "\n"
        _put(at, HAS, ("100644", git("hash-object", "-w", "--stdin", given=record).stdout.strip()))
        tree = git("write-tree", at=at).stdout.strip()
        return git("commit-tree", tree, "-p", at_first, "-m", f"Take in ChurchKit {version}").stdout.strip(), settled
    finally:
        git("worktree", "remove", "--force", str(at), check=False)
        shutil.rmtree(place, ignore_errors=True)
        git("worktree", "prune", check=False)


def _wanted(source: str, to: str, branch: str) -> str:
    """The name, in the kit's repository, of what is to be taken."""
    if branch:
        return f"refs/heads/{branch}"
    released = versions_in(git("ls-remote", "--tags", source).stdout)
    to = to.lstrip("v") or held()
    if to and to not in released:
        raise SystemExit(f"There is no ChurchKit {to}. Nothing was changed. The versions that can be taken: "
                         + (", ".join(sorted(released, key=order, reverse=True)[:8]) or "none is marked") + ".")
    if not released:
        return "refs/heads/main"
    return f"refs/tags/v{to or max(released, key=order)}"


def update(to: str = "", branch: str = "", log=print) -> dict:
    """Bring this folder to a version of the kit: `to`, or the one the church holds at, or
    the newest. Returns {"merged": bool, "version", "settled": {path: whose}}. Changes
    nothing when the folder already has it."""
    if git("status", "--porcelain", "--untracked-files=no").stdout.strip():
        raise SystemExit("This folder has changes that are not saved yet. Save them first (`churchkit save \"...\"`), so "
                         "that the update arrives by itself and nothing of the church's is mixed into it.")
    source = upstream()
    log(f"fetching the kit from {source}")
    wanted = _wanted(source, to, branch)
    git("fetch", "--quiet", "--no-tags", source, wanted)
    theirs = git("rev-parse", "FETCH_HEAD^{commit}").stdout.strip()
    here, there = _version_at("HEAD"), _version_at(theirs)
    if here and there and order(there) < order(here):
        raise SystemExit(f"This folder has ChurchKit {here}, which is newer than {there}. An update only goes forward. Nothing was changed.")
    nothing = {"merged": False, "version": here, "settled": {}}
    if here and here == there and not branch:
        log(f"this folder already has {'ChurchKit ' + there if to or held() else 'the kit' + chr(39) + 's newest version, ' + there}")
        return nothing
    was = base(theirs, source)
    if was == theirs or git("merge-base", "--is-ancestor", theirs, was, check=False).returncode == 0:
        log("this folder already has the kit's newest version" + (f", {here}" if here else ""))
        return nothing
    for turn in range(TURNS):
        at_first = git("rev-parse", "HEAD").stdout.strip()
        made, settled = lay_over(at_first, was, theirs, there)
        taken = git("merge", "--quiet", "--ff-only", "--no-overwrite-ignore", made, check=False)
        if taken.returncode == 0 or git("rev-parse", "HEAD").stdout.strip() == at_first:
            break
        log("something was saved here in the meantime, so the new version is laid over that")  # it is only put in where nothing was saved since it was worked out
        was = base(theirs, source)
    old = git("rev-parse", "--short", at_first).stdout.strip()
    if taken.returncode != 0:
        raise SystemExit("The new version was not put in this folder, which is as it was. Something in it is in the way: "
                         f"{(taken.stderr or taken.stdout).strip()[-600:]}")
    log(f"this folder now has ChurchKit {there or theirs[:7]}" + (f"; it had {here}" if here and here != there else ""))
    for path, side in settled.items():
        if side == "church":
            log(f"  {path} (church's): kept as you have it. The kit's own copy changed too: git show {theirs[:10]}:{path}")
        else:
            log(f"  {path} (kit's): both had changed the same place in it, and it is now as the kit has it. "
                f"As it was here: git show {old}:{path}")
    return {"merged": True, "version": there, "commit": theirs, "ref": wanted, "from": source, "settled": settled}
