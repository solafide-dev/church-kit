"""Saving to the church's repository and bringing in what others saved: by the token alone
to a private repository, by git, and never to one the public can read."""

import json
import os
import subprocess
import time

import pytest

import conftest
from conftest import git, needs_git, steps
from github_here import TOKEN, GitHubHere

pytestmark = needs_git

SEND = '''title = "Send"
expects = ["summary"]

[steps.publish]
tool = "save"
'''


def provider(church):
    return church.providers.module(church.providers.get("github"))


def elsewhere(church, tmp_path, name="other"):
    """Another machine's copy of the church's repository, where git can push."""
    there = tmp_path / name
    subprocess.run(["git", "clone", "-q", str(church.remote), str(there)], check=True, capture_output=True)
    for key, value in (("user.name", "Someone Élse"), ("user.email", "else@example.org"), ("commit.gpgsign", "false")):
        git(there, "config", key, value)
    return there


def save(there, message="Elsewhere", zone="-0600", **files):
    for path, text in files.items():
        file = there / path.replace("__", "/").replace("_dot_", ".")
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text) if isinstance(text, bytes) else file.write_text(text, encoding="utf-8")
    git(there, "add", "-A")
    subprocess.run(["git", "commit", "-q", "-m", message], cwd=there, check=True,
                   env={**os.environ, "GIT_AUTHOR_DATE": f"1772000000 {zone}", "GIT_COMMITTER_DATE": "1772000500 +0000"})
    git(there, "push", "-q")


@pytest.fixture
def cut_off(sending, monkeypatch):
    """git on the church's machine cannot read or push to the repository: only the token can."""
    git(sending.home, "remote", "set-url", "origin", "https://127.0.0.1:1/grace-chapel/sermons.git")
    return sending


def test_the_data_is_sent_without_git_push_and_the_folder_is_left_level(cut_off, capsys):
    church = cut_off
    flow = church.flow("send", SEND)
    church.sermon(flow="send", summary="Jesus knows his sheep.")
    church.write("custom/tools/our own/read me.md", "A name with spaces in it.\n")
    church.write("custom/run.sh", "#!/bin/sh\n").chmod(0o755)
    (church.home / "branding").mkdir(exist_ok=True)
    (church.home / "branding" / "mark.png").write_bytes(bytes(range(256)))
    church.write("work/recording.txt", "never sent")
    git(church.home, "add", "custom/run.sh")
    code, said = church.kit("go", capsys=capsys)
    assert code == 0, said
    assert git(church.remote, "log", "-1", "--format=%s") == "Sermon data: The Good Shepherd"
    sent = json.loads(git(church.remote, "show", "main:data/sermons/2026-03-08-the-good-shepherd.json"))
    assert "publish" in sent["history"][-1]["steps"]  # what was sent already says so
    picture = subprocess.run(["git", "show", "main:branding/mark.png"], cwd=church.remote, capture_output=True).stdout
    assert picture == bytes(range(256))  # a picture arrives whole
    assert git(church.remote, "show", "main:custom/tools/our own/read me.md") == "A name with spaces in it."
    assert git(church.remote, "ls-tree", "main", "custom/run.sh").startswith("100755")  # a program stays one
    assert "work" not in git(church.remote, "ls-tree", "--name-only", "main").split()
    assert git(church.home, "status", "--porcelain") == ""  # git here knows what was sent
    assert git(church.home, "rev-parse", "HEAD") == git(church.remote, "rev-parse", "main") == git(church.home, "rev-parse", "origin/main")
    assert git(church.home, "fsck", "--strict") == ""
    assert church.flows.finished(flow, church.records.read("2026-03-08-the-good-shepherd"))

    # A file removed, and one renamed, go the same way.
    (church.home / "custom" / "tools" / "our own" / "read me.md").unlink()
    git(church.home, "mv", "branding/mark.png", "branding/logo.png")
    church.sermon("2026-03-15-the-vine", flow="send", summary="Abide in him.")
    assert church.kit("go", capsys=capsys)[0] == 0
    there = git(church.remote, "ls-tree", "-r", "--name-only", "main")
    assert "branding/logo.png" in there and "branding/mark.png" not in there and "read me.md" not in there
    assert git(church.home, "status", "--porcelain") == ""

    # Nothing changed: nothing is asked of GitHub.
    before = len(church.github.asked)
    assert provider(church).send(church.providers.settings_for(church.providers.get("github")), "Again") == ""
    assert len(church.github.asked) == before


def test_many_files_go_in_few_requests_and_arrive_as_they_are(cut_off, capsys, monkeypatch):
    church = cut_off
    monkeypatch.setattr(provider(church), "AT_ONCE", 2000)
    odd = {"accents": "Él dijo: “gracia” 恵み\n", "windows": "one\r\ntwo\r\n", "bom": "\ufeffone\n", "empty": "", "no-end": "one", "tabs": "\ta \x0b\x7f\n"}
    for name, text in odd.items():
        (church.home / "resources").mkdir(exist_ok=True)
        (church.home / "resources" / f"{name}.txt").write_bytes(text.encode())
    (church.home / "resources" / "latin.txt").write_bytes(b"caf\xe9\n")  # not text as GitHub takes it
    (church.home / "resources" / "picture.png").write_bytes(bytes(range(256)))
    for n in range(60):
        church.write(f"agent/log/{n}.md", f"Day {n}\n" * 20)
    code, said = church.kit("save", "Many", capsys=capsys)
    assert code == 0, said
    asked = [a for a in church.github.asked if a.startswith("POST")]
    assert asked.count("POST /git/blobs") == 2 and len(asked) < 15, asked
    for file in (church.home / "resources").iterdir():
        there = subprocess.run(["git", "show", f"main:resources/{file.name}"], cwd=church.remote, capture_output=True).stdout
        assert there == file.read_bytes(), file.name
    assert git(church.home, "status", "--porcelain") == "" and git(church.home, "rev-parse", "HEAD") == git(church.remote, "rev-parse", "main")
    # What arrives is looked at before it counts.
    before = git(church.remote, "rev-parse", "main")
    church.github.garbles = True
    church.write("agent/notes.md", "One\n")
    code, said = church.kit("save", "Garbled", capsys=capsys)
    assert code != 0 and "agent/notes.md" in said and "nothing was saved" in said and git(church.remote, "rev-parse", "main") == before


def test_what_others_saved_is_brought_in_by_the_token_alone(cut_off, tmp_path, capsys):
    church = cut_off
    assert church.kit("save", "Begin", capsys=capsys)[0] == 0
    there = elsewhere(church, tmp_path)
    save(there, "A picture, and a title with an accent: é", "+0545", data__pictures__a_dot_png=bytes(range(256)) * 9, agent__notes_dot_md="One\n")
    git(there, "checkout", "-q", "-b", "side")
    (there / "agent" / "notes.md").write_text("Two\n", encoding="utf-8")
    git(there, "commit", "-q", "-am", "On the side\n\nWith more to say.\n")
    git(there, "checkout", "-q", "main")
    git(there, "merge", "-q", "--no-ff", "side", "-m", "Together")
    git(there, "rm", "-q", "data/topics.json")
    git(there, "commit", "-q", "-m", "Gone")
    git(there, "push", "-q")
    # What is not saved here is kept, and what is new here too.
    church.write("church.toml", church.read("church.toml") + "\n# not saved yet\n")
    church.write("agent/mine.md", "New here\n")
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and "brought in" in said and "not saved kept" in said, said
    assert git(church.home, "rev-parse", "HEAD") == git(church.remote, "rev-parse", "main")  # the very same saved changes
    assert git(church.home, "log", "--format=%H") == git(church.remote, "log", "--format=%H", "main")
    assert (church.home / "data" / "pictures" / "a.png").read_bytes() == bytes(range(256)) * 9
    assert church.read("agent/notes.md") == "Two\n" and not (church.home / "data" / "topics.json").exists()
    assert "# not saved yet" in church.read("church.toml") and church.read("agent/mine.md") == "New here\n"
    assert git(church.home, "status", "--porcelain").splitlines() == ["M church.toml", "?? agent/mine.md"]  # git() strips the first space
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and "already has everything" in said


def test_a_signed_change_is_brought_in_as_it_is(cut_off, tmp_path, capsys):
    church = cut_off
    assert church.kit("save", "Begin", capsys=capsys)[0] == 0
    tree, parent = git(church.remote, "rev-parse", "main^{tree}"), git(church.remote, "rev-parse", "main")
    text = (f"tree {tree}\nparent {parent}\nauthor A <a@example.org> 1772000000 -0600\ncommitter GitHub <noreply@example.org> 1772000000 -0600\n"
            "gpgsig -----BEGIN PGP SIGNATURE-----\n \n made up\n -----END PGP SIGNATURE-----\n \n\nEdited on the website\n")
    from github_here import git as given

    commit = given(church.remote, "hash-object", "-w", "-t", "commit", "--stdin", given=text.encode())
    git(church.remote, "update-ref", "refs/heads/main", commit)
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and git(church.home, "rev-parse", "HEAD") == commit, said


@pytest.mark.parametrize("way", ["token", "git-push"])
def test_the_same_lines_changed_in_both_places_leave_the_folder_as_it_was(sending, tmp_path, capsys, way):
    church = sending
    church.write("agent/notes.md", "One\n")
    assert church.kit("save", "Begin", capsys=capsys)[0] == 0
    church.write("config/github.toml", church.read("config/github.toml").replace('way = "token"', f'way = "{way}"').replace("can_send", "can_push" if way == "git-push" else "can_send"))
    git(church.home, "commit", "-q", "--allow-empty", "-am", "The way")
    git(church.home, "push", "-q", "origin", "main")
    conftest._forget_the_kit()
    provider(church).API = provider(church).SITE = church.github.address
    save(elsewhere(church, tmp_path), agent__notes_dot_md="Theirs\n", agent__new_dot_md="Theirs\n")
    church.write("agent/notes.md", "Mine\n")
    code, said = church.kit("pull", capsys=capsys)
    assert code != 0 and "agent/notes.md" in said and "as it was" in said, said
    assert church.read("agent/notes.md") == "Mine\n" and not (church.home / "agent" / "new.md").exists()
    # Saved here and not sent: the same.
    git(church.home, "commit", "-qam", "Mine")
    before = git(church.home, "rev-parse", "HEAD")
    code, said = church.kit("pull", capsys=capsys)
    assert code != 0 and "change the same lines" in said and git(church.home, "rev-parse", "HEAD") == before, said
    assert git(church.home, "status", "--porcelain") == ""
    # New here and there, and not the same: named, and neither is lost.
    git(church.home, "reset", "-q", "--hard", "HEAD~1")
    church.write("agent/new.md", "Mine\n")
    code, said = church.kit("pull", capsys=capsys)
    assert code != 0 and "agent/new.md" in said and church.read("agent/new.md") == "Mine\n", said
    church.write("agent/new.md", "Theirs\n")  # the same words: nothing to settle
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and git(church.home, "status", "--porcelain") == "", said


def by_way(church, way):
    church.write("config/github.toml", church.read("config/github.toml").replace('way = "token"', f'way = "{way}"').replace("can_send", "can_push" if way == "git-push" else "can_send"))
    git(church.home, "add", "config")
    git(church.home, "commit", "-q", "--allow-empty", "-m", "The way")
    git(church.home, "push", "-q", "origin", "main")
    conftest._forget_the_kit()
    provider(church).API = provider(church).SITE = church.github.address


SAME = {".github/workflows/site.yml": "name: newer\n", "kit/one.py": "newer\n", "kit/new.py": "newer\n"}


def in_two_steps(church):
    """The files of SAME come to be what they are by a change in between, saved here with git."""
    for text in ("in between\n", None):
        for path, last in SAME.items():
            church.write(path, text or last)
        git(church.home, "add", "-A")
        git(church.home, "commit", "-qm", "A step")


@pytest.mark.parametrize("way", ["token", "git-push"])
def test_a_file_that_is_the_same_on_both_sides_is_no_conflict(sending, tmp_path, capsys, way):
    church = sending
    for path in list(SAME)[:2]:
        church.write(path, "older\n")
    church.write("agent/notes.md", "One\n")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "As it was")
    by_way(church, way)
    begun = git(church.home, "rev-parse", "HEAD")
    there = elsewhere(church, tmp_path)
    save(there, "Sent ahead", **{p.replace("/", "__").replace(".", "_dot_"): text for p, text in SAME.items()})
    in_two_steps(church)
    church.write("agent/mine.md", "Not saved yet\n")
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and "brought in" in said, said
    assert all(church.read(path) == text for path, text in SAME.items()) and church.read("agent/mine.md") == "Not saved yet\n"
    assert git(church.home, "rev-list", "--count", "HEAD..origin/main") == "0" and git(church.home, "status", "--porcelain") == "?? agent/mine.md"
    code, said = church.kit("save", "Both", capsys=capsys)
    assert code == 0 and git(church.remote, "show", "main:agent/mine.md") == "Not saved yet", said

    # Not saved here, and the same there.
    save(elsewhere(church, tmp_path, "third"), kit__one_dot_py="newest\n", agent__notes_dot_md="Two\n")
    church.write("kit/one.py", "newest\n")
    church.write("agent/notes.md", "Two\n")
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and git(church.home, "status", "--porcelain") == "", said

    # Beside a file that does differ: that one is named, it alone, and nothing is brought in.
    git(church.home, "reset", "-q", "--hard", begun)
    save(elsewhere(church, tmp_path, "fourth"), agent__notes_dot_md="Theirs\n", **{"kit__one_dot_py": SAME["kit/one.py"]})
    in_two_steps(church)
    church.write("agent/notes.md", "Mine\n")
    git(church.home, "commit", "-qam", "Mine")
    before = git(church.home, "rev-parse", "HEAD")
    code, said = church.kit("pull", capsys=capsys)
    assert code != 0 and "change the same lines of agent/notes.md. This folder is as it was" in said, said
    assert git(church.home, "rev-parse", "HEAD") == before and git(church.home, "status", "--porcelain") == "" and church.read("agent/notes.md") == "Mine\n"
    assert not (church.home / ".git" / "MERGE_HEAD").exists()


@pytest.mark.parametrize("joined", [False, True], ids=["changes one after another", "a join of an older kit's"])
def test_a_new_file_in_a_folder_the_move_emptied_is_no_conflict(sending, tmp_path, capsys, joined):
    """76: git guesses that a new file belongs where its neighbours went, and calls it a conflict
    on a path nobody has."""
    church = sending
    for name in ("one", "two", "three"):
        church.write(f"resources/slide-designed/{name}.txt", f"{name}\n" * 9)
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "As it was")
    by_way(church, "git-push")
    (church.home / "design").mkdir(exist_ok=True)
    git(church.home, "mv", "resources/slide-designed", "design/examples")
    git(church.home, "commit", "-qm", "The move")
    if joined:
        git(church.home, "checkout", "-q", "-b", "kits", "HEAD~1")
        church.write("kit/one.py", "newer\n")
        git(church.home, "add", "-A")
        git(church.home, "commit", "-qm", "The kit's")
        git(church.home, "checkout", "-q", "main")
        git(church.home, "merge", "-q", "--no-ff", "-m", "Take in", "kits")
    save(elsewhere(church, tmp_path), **{"resources__slide-designed__new_dot_txt": "A new one\n"})
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and "brought in" in said, said
    assert church.read("resources/slide-designed/new.txt") == "A new one\n" and church.read("design/examples/one.txt").startswith("one")


def test_what_an_older_kits_update_settled_is_not_asked_or_lost_when_others_changes_come(sending, tmp_path, capsys):
    """A kit older than 0.8 took a new version in by joining the two histories, and settled there what both had
    changed. One file sent ahead by another machine does not make that join be made again."""
    church = sending
    for path in ("church.toml", "README.md", "kit/one.py"):
        church.write(path, church.read("church.toml") if path == "church.toml" else "older\n")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "As it was")
    by_way(church, "token")
    begun, ours = git(church.home, "rev-parse", "HEAD"), church.read("church.toml")
    git(church.home, "checkout", "-q", "-b", "kits")
    church.write("church.toml", "the kit's example\n")
    church.write("README.md", "newer\n")
    church.write("kit/one.py", "newer\n")
    git(church.home, "commit", "-qam", "The kit's newer version")
    git(church.home, "checkout", "-q", "main")
    church.write("church.toml", ours + "\n# the church's\n")
    git(church.home, "commit", "-qam", "The church's")
    subprocess.run(["git", "merge", "-q", "--no-commit", "--no-ff", "kits"], cwd=church.home, capture_output=True)
    church.write("church.toml", ours + "\n# the church's\n")  # both had changed it: settled
    church.write("README.md", "older\n")  # git would have taken the kit's: settled too
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "Take in the kit's newest version")
    save(elsewhere(church, tmp_path), "Sent ahead", kit__one_dot_py="newer\n")
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and "brought in" in said, said
    assert church.read("church.toml") == ours + "\n# the church's\n" and church.read("README.md") == "older\n" and church.read("kit/one.py") == "newer\n"
    assert git(church.home, "merge-base", "HEAD", begun) == begun and git(church.home, "rev-list", "--count", "HEAD..origin/main") == "0"


def test_nothing_is_sent_when_github_has_changes_this_folder_does_not(cut_off, tmp_path, capsys):
    church = cut_off
    flow = church.flow("send", SEND)
    save(elsewhere(church, tmp_path), elsewhere_dot_txt="someone else's change")
    church.sermon(flow="send", summary="Jesus knows his sheep.")
    code, said = church.kit("go", capsys=capsys)
    assert "GitHub has changes this folder does not" in said and "uv run kit pull" in said
    assert git(church.remote, "log", "-1", "--format=%s") == "Elsewhere"
    record = church.records.read("2026-03-08-the-good-shepherd")
    assert "publish" not in steps(record) and not church.flows.finished(flow, record)
    assert church.kit("pull", capsys=capsys)[0] == 0 and church.kit("save", "Both", capsys=capsys)[0] == 0
    assert {"elsewhere.txt", "flows"} <= set(git(church.remote, "ls-tree", "--name-only", "main").split())


def test_a_fresh_copy_is_made_by_the_token_alone(cut_off, tmp_path, capsys):
    church = cut_off
    church.sermon(summary="Jesus knows his sheep.")
    assert church.kit("save", "One", capsys=capsys)[0] == 0
    church.write("agent/notes.md", "Two\n")
    assert church.kit("save", "Two", capsys=capsys)[0] == 0
    fresh = tmp_path / "fresh"
    code, said = church.kit("pull", "--new", str(fresh), capsys=capsys)
    assert code == 0 and ".env" in said, said
    assert git(fresh, "rev-parse", "HEAD") == git(church.remote, "rev-parse", "main") and git(fresh, "status", "--porcelain") == ""
    assert git(fresh, "log", "--format=%s") == "Two"  # as it is now; the rest when asked for
    assert (fresh / "data" / "sermons" / "2026-03-08-the-good-shepherd.json").read_bytes() == (
        church.home / "data" / "sermons" / "2026-03-08-the-good-shepherd.json").read_bytes()
    code, said = church.kit("pull", "--new", str(fresh), capsys=capsys)
    assert code != 0 and "there already" in said
    whole = tmp_path / "whole"
    assert church.kit("pull", "--new", str(whole), "--history", capsys=capsys)[0] == 0
    assert git(whole, "log", "--format=%H") == git(church.remote, "log", "--format=%H", "main")


def test_the_token_is_in_no_address_argument_log_or_message(cut_off, tmp_path, capsys, monkeypatch):
    church = cut_off
    seen, really = [], subprocess.run
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: (seen.append((a, k.get("input"))), really(*a, **k))[1])
    church.write("agent/notes.md", "One\n")
    said = church.kit("save", "One", capsys=capsys)[1] + church.err
    save(elsewhere(church, tmp_path), agent__notes_dot_md="Two\n")
    said += church.kit("pull", capsys=capsys)[1] + church.err
    church.github.down = True
    said += church.kit("pull", capsys=capsys)[1] + church.err
    assert "GitHub answered 503" in said and TOKEN not in said
    assert TOKEN not in repr(seen) and all(TOKEN not in asked for asked in church.github.asked) and church.github.asked
    kept = [p for p in church.home.rglob("*") if p.is_file() and TOKEN.encode() in p.read_bytes()]
    assert kept == []


def test_a_change_to_a_workflow_a_token_may_not_send_says_what_the_token_lacks(cut_off, tmp_path, capsys):
    church = cut_off
    assert church.kit("save", "Begin", capsys=capsys)[0] == 0
    church.github.workflows = False
    before = git(church.remote, "rev-parse", "main")
    church.write(".github/workflows/site.yml", "name: x\n")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "Take in the kit")
    code, said = church.kit("save", "Take in the kit", capsys=capsys)
    assert code != 0 and "Workflows: Read and write" in said and ".github/workflows/site.yml" in said and "one file ahead" in said, said
    assert git(church.remote, "rev-parse", "main") == before
    # Sent ahead by a machine that may, it is brought in, and the rest goes by the same token.
    save(elsewhere(church, tmp_path), "Ahead [skip ci]", _dot_github__workflows__site_dot_yml="name: x\n")
    church.write("agent/notes.md", "The rest\n")
    assert church.kit("pull", capsys=capsys)[0] == 0
    code, said = church.kit("save", "Take in the kit", capsys=capsys)
    assert code == 0 and git(church.remote, "show", "main:agent/notes.md") == "The rest", said


def test_a_push_that_may_not_change_a_workflow_says_the_two_ways(sending, capsys):
    church = sending
    by_way(church, "git-push")
    hook = church.remote / "hooks" / "update"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\necho 'refusing to allow a Personal Access Token to create or update workflow `.github/workflows/site.yml` without `workflow` scope' >&2\nexit 1\n")
    hook.chmod(0o755)
    church.write(".github/workflows/site.yml", "name: x\n")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "Take in the kit")
    code, said = church.kit("save", "Take in the kit", capsys=capsys)
    assert code != 0 and "This change has .github/workflows/site.yml in it" in said and "one file ahead" in said and "kept in this folder" in said, said


def test_when_the_way_in_fails_the_agent_is_given_the_next_way_and_does_the_work(sending, capsys):
    """The church chose the token and set up its agent's own connection to fall back on.
    The token fails: the step becomes the agent's, with the fallback's instructions and
    this church's notes; the agent does it and hands it in, and the step is done."""
    church = sending
    church.write("config/github.toml", church.read("config/github.toml").replace("\n\n[setup]", '\nfallback = ["built-in"]\n\n[setup]'))
    church.write("resources/github/notes.md", "The connection is under Settings, then Apps.\n")
    conftest._forget_the_kit()
    provider(church).API = church.github.address
    church.github.private = True
    os.environ["GITHUB_TOKEN"] = "one-that-has-run-out"  # the fixture puts it back
    church.sermon(flow="send", summary="Jesus knows his sheep.")
    flow = church.flow("send", SEND)
    code, said = church.kit("go", capsys=capsys)
    assert "GitHub answered 404" in said and "Look" not in said, said
    record = church.records.read("2026-03-08-the-good-shepherd")
    assert "publish" not in steps(record)
    job = (church.home / "work" / record["id"] / "publish" / "job.md").read_text(encoding="utf-8")
    assert 'the way "token" failed' in job and "GitHub answered 404" in job
    assert "If it says Public beside its name, send nothing" in job
    assert "fall back" in job and 'Getting in to GitHub: the way "built-in"' in job
    assert "The connection is under Settings, then Apps." in job  # this church's notes
    assert "never do it twice" in job and "costs money" in job and "uv run kit tell" in job
    # The agent did it by the other way, and hands it in.
    (church.home / "work" / record["id"] / "publish" / "answer.json").write_text("{}", encoding="utf-8")
    code, said = church.kit("do", record["id"], "publish", capsys=capsys)
    assert code == 0, said
    record = church.records.read("2026-03-08-the-good-shepherd")
    assert steps(record)["publish"]["by"] == "agent" and church.flows.finished(flow, record)


# --- Private, or not saved -----------------------------------------------------------------


def reached(church, way: str):
    """The church saves by this way, and the question goes to the GitHub on this machine."""
    church.write("config/github.toml", f'way = "{way}"\nrepository = "grace-chapel/sermons"\n\n[setup]\ncan_send = true\ncan_push = true\n')
    conftest._forget_the_kit()
    provider(church).API = provider(church).SITE = church.github.address


@pytest.mark.parametrize("way", ["token", "git-push", "built-in"])
def test_nothing_is_saved_where_the_public_can_read_it_but_on_purpose(sending, capsys, way):
    church = sending
    church.write("data/kit.json", '{"format": 2}')
    reached(church, way)
    church.github.private = False
    church.write("agent/notes.md", "One\n")
    code, said = church.kit("save", "One", capsys=capsys)  # the kit is newer than the data: the data is moved first, and then saved
    assert code != 0 and "uv run kit migrate" in said, said

    church.write("data/kit.json", '{"format": 3}')
    before = git(church.remote, "rev-parse", "main")
    church.write("agent/notes.md", "Two\n")
    code, said = church.kit("save", "Two", capsys=capsys)
    assert code != 0 and "Nothing was saved" in said and "Change to private" in said and "kit setup website" in said and "--still-public" in said, said
    church.flow("send", SEND)
    church.sermon(flow="send", summary="Jesus knows his sheep.")
    code, said = church.kit("do", "latest", "publish", capsys=capsys)
    assert code == 1 and "Nothing was saved" in said, said
    assert not (church.home / "work/2026-03-08-the-good-shepherd/publish/job.md").exists()
    assert git(church.remote, "rev-parse", "main") == before
    code, said = church.kit("save", "--still-public", "Two", capsys=capsys)
    assert code != 0 and "data/progress/" in said and git(church.remote, "rev-parse", "main") == before  # named first
    code, said = church.kit("save", "--still-public", "--still-public", "Two", capsys=capsys)
    assert code == 0 and (way == "built-in" or git(church.remote, "log", "-1", "--format=%s") == "Two"), said

    church.github.private = True
    church.write("agent/notes.md", "Three\n")
    code, said = church.kit("save", "Three", capsys=capsys)
    assert code == 0 and "anyone can read" not in said, said


def test_when_github_cannot_be_asked_the_work_is_saved_and_it_says_nobody_looked(sending, capsys):
    church = sending
    reached(church, "git-push")
    provider(church).API = provider(church).SITE = "http://127.0.0.1:1"  # git reaches the repository, the question does not
    church.write("data/kit.json", '{"format": 3}')
    church.write("agent/notes.md", "One\n")
    code, said = church.kit("save", "One", capsys=capsys)
    assert code == 0 and "nobody looked" in said and git(church.remote, "log", "-1", "--format=%s") == "One", said


@pytest.mark.parametrize("way", ["token", "git-push"])
def test_a_save_with_nothing_to_save_does_not_say_saved(sending, capsys, way):
    church = sending
    church.write("config/make-website.toml", 'title = "T"\nurl = "https://sermons.gracechapel.example"\n')
    reached(church, way)
    code, said = church.kit("save", "One", capsys=capsys)
    assert code == 0 and "Saved. GitHub now makes the website" in said, said
    code, said = church.kit("save", "Two", capsys=capsys)
    assert code == 0 and "nothing has changed" in said and "Saved" not in said and "pushed" not in said, said
    # A change kept here that never reached GitHub still goes, with nothing new beside it.
    church.write("agent/notes.md", "One\n")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "By hand")
    code, said = church.kit("save", "Three", capsys=capsys)
    assert code == 0 and "Saved" in said and git(church.remote, "show", "main:agent/notes.md") == "One", said


def test_what_came_from_elsewhere_never_writes_over_a_file_git_does_not_keep(sending, tmp_path, capsys):
    church = sending
    save(elsewhere(church, tmp_path), agent__a_dot_txt="theirs")
    church.write(".git/info/exclude", "agent/a.txt\n")
    church.write("agent/a.txt", "mine")
    code, said = church.kit("pull", capsys=capsys)
    assert code != 0 and "agent/a.txt" in said and church.read("agent/a.txt") == "mine", said


# --- A newer version is out ----------------------------------------------------------------


@pytest.fixture
def released(church, tmp_path, monkeypatch):
    """The kit's list of versions, at a web address on this machine."""
    import functools
    import threading
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    kit = tmp_path / "kit.git"
    subprocess.run(["git", "init", "-q", "--bare", str(kit)], check=True)
    empty = subprocess.run(["git", "mktree"], cwd=kit, input=b"", capture_output=True, check=True).stdout.decode().strip()
    commit = git(kit, "-c", "user.name=K", "-c", "user.email=k@example.org", "commit-tree", empty, "-m", "x")
    for tag in ("v0.7.3", "v99.9.0", "v99.10.1", "other"):
        git(kit, "tag", tag, commit)
    git(kit, "update-server-info")
    church.asked = []

    class Quiet(SimpleHTTPRequestHandler):
        def do_GET(self):
            church.asked.append((self.path, dict(self.headers)))
            time.sleep(church.wait)
            super().do_GET()

        def log_message(self, *args):
            pass

    church.wait = 0
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(tmp_path)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    church.upstream = f'upstream = "http://127.0.0.1:{server.server_port}/kit.git"\n'
    church.write("config/github.toml", church.upstream)
    yield church
    server.shutdown()
    server.server_close()


def test_a_newer_version_is_told_of_once_a_day_with_one_request_that_says_nothing(released, capsys):
    church = released
    church.sermon("2026-03-08-a-secret-title")
    church.kit("next", capsys=capsys)
    lines = [line for line in church.err.splitlines() if "is out" in line]
    assert len(lines) == 1 and "ChurchKit 99.10.1 is out" in lines[0] and "uv run kit update" in lines[0], church.err
    ((path, headers),) = church.asked
    assert path == "/kit.git/info/refs?service=git-upload-pack"
    assert headers["User-Agent"] == "church-kit" and set(headers) <= {"Host", "User-Agent", "Accept-Encoding", "Connection"}
    church.kit("next", capsys=capsys)
    assert "is out" not in church.err and len(church.asked) == 1
    assert "ChurchKit 99.10.1 is out" in church.kit("version", capsys=capsys)[1] and len(church.asked) == 1
    kept = church.newer.KEPT
    kept.write_text(kept.read_text().replace(church.newer._today(), "2020-01-01"))
    church.kit("next", capsys=capsys)
    assert "is out" in church.err and len(church.asked) == 2


@pytest.mark.parametrize("setting, out", [("look_for_updates = false\n", ""), ('hold = "99.9.0"\n', "99.9.0"), ('hold = "0.7.3"\n', "")])
def test_the_notice_can_be_turned_off_and_a_version_held(released, capsys, setting, out):
    church = released
    church.write("config/github.toml", church.upstream + setting)
    church.kit("next", capsys=capsys)
    assert (f"ChurchKit {out} is out" in church.err) if out else ("is out" not in church.err)
    assert bool(church.asked) == ("false" not in setting)


@pytest.mark.parametrize("how", ["none", "slow", "page"])
def test_no_network_is_no_error_and_no_wait(released, capsys, how):
    church = released
    if how == "none":
        church.write("config/github.toml", 'upstream = "http://127.0.0.1:1/kit.git"\n')
    elif how == "page":
        church.write("config/github.toml", church.upstream.replace("kit.git", "nothing-here"))
    church.wait = 4 if how == "slow" else 0
    began = time.monotonic()
    code, said = church.kit("next", capsys=capsys)
    assert code == 0 and "Nothing is waiting" in said and church.err == "", church.err
    assert time.monotonic() - began < 2.5
    church.kit("next", capsys=capsys)
    assert len(church.asked) <= 1  # and not tried again the same day


def test_a_new_file_given_to_git_and_not_saved_is_no_conflict_either(sending, tmp_path, capsys):
    """83: the same guess of git's, when what was not saved is put back after a pull."""
    church = sending
    for name in ("one", "two", "three"):
        church.write(f"resources/slide-designed/{name}.txt", f"{name}\n" * 9)
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "As it was")
    by_way(church, "git-push")
    other = elsewhere(church, tmp_path)
    (other / "design").mkdir(exist_ok=True)
    git(other, "mv", "resources/slide-designed", "design/examples")
    git(other, "commit", "-qm", "The move")
    git(other, "push", "-q")
    church.write("resources/slide-designed/new.txt", "A new one\n")
    git(church.home, "add", "resources/slide-designed/new.txt")
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and "with what was not saved kept" in said, said
    assert church.read("resources/slide-designed/new.txt") == "A new one\n" and church.read("design/examples/one.txt").startswith("one")
    assert git(church.home, "stash", "list") == ""
