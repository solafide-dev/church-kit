"""A newer version of the kit is brought into a church's folder that shares no history with
the kit's: as one ordinary saved change, with what the church wrote kept."""

import json

import pytest

from conftest import begin, git, needs_git

pytestmark = needs_git

PROJECT = '[project]\nname = "church-kit"\nversion = "{}"\n'
CODE = "".join(f"line {n}\n" for n in range(1, 30))


def release(kit, version: str, tag: bool = True, gone: tuple = (), **files) -> str:
    for path in gone:
        (kit / path).unlink()
    for path, text in {"pyproject_dot_toml": PROJECT.format(version), **files}.items():
        file = kit / path.replace("__", "/").replace("_dot_", ".")
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
    git(kit, "add", "-A")
    git(kit, "commit", "-q", "-m", f"ChurchKit {version}")
    if tag:
        git(kit, "tag", "-a", f"v{version}", "-m", version)
    return git(kit, "rev-parse", "HEAD")


@pytest.fixture
def apart(sending, tmp_path):
    """A church whose folder was made from the kit's 1.0.0 as a template: the same files, and
    not one commit in common. The kit then has 1.1.0 and 1.2.0."""
    church, kit = sending, tmp_path / "kit"
    begin(kit)
    for key, value in (("user.name", "The Kit"), ("user.email", "kit@example.org"), ("commit.gpgsign", "false"), ("tag.gpgsign", "false")):
        git(kit, "config", key, value)
    release(kit, "0.9.0", tag=False, kit__code_dot_py=CODE)
    church.first = release(kit, "1.0.0", tag=False, kit__code_dot_py=CODE + "one\n", kit__old_dot_py="going\n", docs__guide_dot_md="Guide\n",
                           church_dot_toml="# the kit's sample\n", config__README_dot_md="Kit\n", flows__examples__x_dot_md="x\n",
                           data__topics_dot_json="[]\n", config__sample_dot_toml="a = 1\n")
    git(kit, "commit", "-q", "--allow-empty", "-m", "Nothing to do with a version")
    for path in git(kit, "ls-files").splitlines():
        if not path.startswith(("church.toml", "data/")):
            church.write(path, (kit / path).read_text(encoding="utf-8"))
    church.write("config/github.toml", church.read("config/github.toml").replace("\n\n[setup]", f'\nupstream = "{kit.as_posix()}"\n\n[setup]'))
    git(church.home, "add", "-A")
    git(church.home, "commit", "-q", "-m", "Initial commit")
    git(church.home, "push", "-q", "origin", "main")
    church.upstream = kit
    church.one = release(kit, "1.1.0", kit__code_dot_py=CODE.replace("line 3\n", "line 3, better\n") + "one\n", kit__new_dot_py="new\n", gone=("kit/old.py",))
    church.two = release(kit, "1.2.0", kit__code_dot_py=CODE.replace("line 3\n", "line 3, better\n") + "two\n", docs__guide_dot_md="Guide, again\n",
                         church_dot_toml="# the kit's sample, changed\n", flows__examples__x_dot_md="x of the kit's\n",
                         data__topics_dot_json='["new"]\n', config__sample_dot_toml="a = 2\n")
    release(kit, "1.3.0", tag=False, kit__new_dot_py="not released\n")
    return church


def test_an_update_is_one_ordinary_change_and_the_churchs_edits_stay(apart, capsys):
    church = apart
    church.write("kit/code.py", church.read("kit/code.py").replace("line 25\n", "line 25, ours\n"))
    church.write("flows/examples/x.md", "changed here\n")
    church.write("flows/weekly.toml", 'title = "Ours"\n')
    git(church.home, "add", "-A")
    git(church.home, "commit", "-q", "-m", "Ours")
    before, church_toml, topics = git(church.home, "rev-parse", "HEAD"), church.read("church.toml"), church.read("data/topics.json")
    code, said = church.kit("update", "--to", "1.1.0", capsys=capsys)
    assert "churchkit migrate" in said and "one change in this folder's own history" in said, said  # it named neither, and said that all goes as one change
    assert f"tag v1.1.0, commit {church.one}" in said and said.index("What was brought in") < said.index("How to compare it") < said.index("kit version")
    assert not any(line.strip().startswith("uv ") for line in said.splitlines()), "it reports, and gives an agent no list of orders"
    assert code == 0 and "ChurchKit 1.1.0; it had 1.0.0" in said, said
    assert git(church.home, "rev-parse", "HEAD^") == before and git(church.home, "rev-list", "--count", f"{before}..HEAD") == "1"
    assert git(church.home, "status", "--porcelain") == "" and git(church.home, "worktree", "list").count("\n") == 0
    assert json.loads(church.read("agent/kit.json")) == {"version": "1.1.0", "commit": church.one}
    now = church.read("kit/code.py")
    assert "line 3, better" in now and "line 25, ours" in now and (church.home / "kit/new.py").exists() and not (church.home / "kit/old.py").exists()
    assert "Guide\n" == church.read("docs/guide.md")

    # Then the newest that is released, counted from the one just taken.
    code, said = church.kit("update", capsys=capsys)
    assert code == 0 and "ChurchKit 1.2.0; it had 1.1.0" in said, said
    assert "line 25, ours" in church.read("kit/code.py") and church.read("kit/new.py") == "new\n" and church.read("docs/guide.md") == "Guide, again\n"
    assert church.read("flows/examples/x.md") == "x of the kit's\n" and "flows/examples/x.md (kit's)" in said and "As it was here: git show" in said
    assert church.read("church.toml") == church_toml and "church.toml (church's)" in said
    assert church.read("data/topics.json") == topics and church.read("flows/weekly.toml") == 'title = "Ours"\n'
    assert church.read("config/sample.toml") == "a = 2\n"  # one the church never touched
    assert json.loads(church.read("agent/kit.json"))["commit"] == church.two

    # It is saved by the token to a repository that knows nothing of the kit's.
    church.write("agent/kit-version", "1.2.0\n")
    git(church.home, "commit", "-qam", "Taken in")
    assert church.providers.module(church.providers.get("github")).send(
        church.providers.settings_for(church.providers.get("github")), "Take in ChurchKit 1.2.0", log=lambda *_: None)
    assert [len(p) for p in church.github.parents] == [1]
    assert git(church.home, "rev-parse", "HEAD") == git(church.remote, "rev-parse", "main") and git(church.home, "status", "--porcelain") == ""
    code, said = church.kit("update", capsys=capsys)
    assert code == 0 and "already has the kit's newest version, 1.2.0" in said, said


def test_the_churchs_data_is_never_said_to_be_moved_by_an_update(apart, capsys):
    """The kit's own data/kit.json says the newest format. A church that has the one it began with
    has not changed that file, and its data is still in the format it says."""
    church, kit = apart, apart.upstream
    church.write("data/kit.json", '{"format": 3}')
    git(church.home, "commit", "-qam", "As it began", "--allow-empty")
    (kit / "data").mkdir(exist_ok=True)
    (kit / "data/kit.json").write_text('{"format": 3}')
    git(kit, "add", "-A")
    git(kit, "commit", "-qm", "Three")
    base = git(kit, "rev-parse", "HEAD")
    release(kit, "2.0.0", data__kit_dot_json='{"format": 4}')
    church.write("agent/kit.json", json.dumps({"version": "1.0.0", "commit": base}))
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "Recorded")
    code, said = church.kit("update", capsys=capsys)
    assert code == 0 and "2.0.0" in said, said
    assert church.read("data/kit.json") == '{"format": 3}'


def test_a_church_is_held_and_never_taken_back(apart, capsys):
    church = apart
    church.write("config/github.toml", church.read("config/github.toml").replace("\n\n[setup]", '\nhold = "1.1.0"\n\n[setup]'))
    git(church.home, "commit", "-qam", "Hold")
    church.providers.config.cache_clear()
    code, said = church.kit("update", capsys=capsys)
    assert code == 0 and "now has ChurchKit 1.1.0" in said, said
    assert "already has ChurchKit 1.1.0" in church.kit("update", capsys=capsys)[1]
    assert "now has ChurchKit 1.2.0" in church.kit("update", "--to", "v1.2.0", capsys=capsys)[1]  # told to, it goes
    code, said = church.kit("update", "--to", "1.1.0", capsys=capsys)
    assert code != 0 and "only goes forward" in said, said
    code, said = church.kit("update", "--to", "7.7.7", capsys=capsys)
    assert code != 0 and "There is no ChurchKit 7.7.7" in said and "1.2.0, 1.1.0" in said, said


def test_an_update_waits_for_the_churchs_unsaved_changes_and_for_what_is_in_the_way(apart, capsys):
    church = apart
    before = git(church.home, "rev-parse", "HEAD")
    church.write("church.toml", church.read("church.toml") + "\n# not saved\n")
    code, said = church.kit("update", capsys=capsys)
    assert code != 0 and "not saved yet" in said
    git(church.home, "checkout", "-q", "church.toml")
    church.write("kit/new.py", "a file git has never seen\n")
    code, said = church.kit("update", capsys=capsys)
    assert code != 0 and "as it was" in said and "kit/new.py" in said, said
    assert git(church.home, "rev-parse", "HEAD") == before and church.read("kit/new.py") == "a file git has never seen\n"
    assert git(church.home, "worktree", "list").count("\n") == 0


def test_a_machine_whose_git_was_given_no_name_can_still_update(apart, capsys, monkeypatch, tmp_path):
    church = apart
    git(church.home, "config", "--unset", "user.name")
    git(church.home, "config", "--unset", "user.email")
    git(church.home, "config", "user.useConfigOnly", "true")
    monkeypatch.setenv("HOME", str(tmp_path / "nobody"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    code, said = church.kit("update", capsys=capsys)
    assert code == 0 and git(church.home, "log", "-1", "--format=%an") == "ChurchKit", said


def test_a_fork_brought_here_by_an_older_kit_goes_on_without_one(apart, capsys):
    """0.7's own `churchkit update` merges, as a fork does, and records nothing."""
    church = apart
    git(church.home, "fetch", "-q", "--no-tags", str(church.upstream), "refs/tags/v1.1.0")
    git(church.home, "merge", "-q", "--allow-unrelated-histories", "-X", "theirs", "-m", "Take in the kit's newest version", "FETCH_HEAD")
    assert not (church.home / "agent/kit.json").exists()
    code, said = church.kit("update", capsys=capsys)
    assert code == 0 and "ChurchKit 1.2.0; it had 1.1.0" in said, said
    assert json.loads(church.read("agent/kit.json"))["commit"] == church.two and git(church.home, "rev-list", "--count", "--merges", "HEAD~1..HEAD") == "0"
    # A record left behind by a merge made by hand since is not gone by.
    church.write("agent/kit.json", json.dumps({"version": "1.0.0", "commit": church.first}))
    assert church.update.base(church.two, str(church.upstream)) == church.two


def test_whose_each_file_is():
    from kit.update import whose

    church = ["church.toml", "config/youtube.toml", "data/sermons/a.json", "flows/weekly.toml", "flows/weekly.md",
              "flows/README.md", "agent/decisions.md", "custom/tools/x/tool.py", ".github/workflows/weekly.yml"]
    kit = ["kit/cli.py", "docs/updating.md", "flows/examples/from-a-file.md", "config/README.md", "agent/README.md",
           ".github/workflows/site.yml", "pyproject.toml", "tools/post/tool.py"]
    assert {p: whose(p) for p in church} == {p: "church" for p in church}
    assert {p: whose(p) for p in kit} == {p: "kit" for p in kit}
