"""What the review of 0.8 found, each as it was met: pages that went out without a yes, work
that was written over, files that got out, and moves that stopped half way."""

import json
import re
import subprocess

import pytest

from conftest import git
from test_saving import elsewhere, provider, save

WAITS = '''title = "Weekly"
[steps.take]
tool = "hand-over"
[steps.read]
tool = "read-transcript"
after = ["take"]
[steps.approve]
pause = "The pastor says yes."
after = ["read"]
[steps.save]
tool = "save"
after = ["approve"]
'''
ASKS_NOTHING = 'title = "Site"\n[steps.read]\ntool = "read-transcript"\n[steps.save]\ntool = "save"\nafter = ["read"]\n'
SITE = 'title = "Sermons"\nurl = "https://sermons.grace.example"\n'
SERVICE = "2026-12-27-morning-worship"


def old_service(led_by="Before"):
    return {"id": SERVICE, "type": "service", "date": "2026-12-27", "name": "Morning Worship", "lines": [{"label": "Welcome", "led_by": led_by}],
            "flow": {"name": "service", "steps": {"read": {"at": "2026-12-20T00:00:00+00:00", "tool": "service-from-a-person", "by": "agent"}}},
            "filled": {"lines": {"by": "agent", "tool": "service-from-a-person", "at": "2026-12-20T00:00:00+00:00"}}}


def old_sermon(name, title):
    return {"id": name, "title": title, "date": name[:10], "filled": {},
            "places": {"youtube": {"id": "abcdefghijk", "url": "https://www.youtube.com/watch?v=abcdefghijk"}}}


def put(church, where, held):
    church.write(where, json.dumps(held, indent=1))


# On the website only by a yes ------------------------------------------------------------


@pytest.fixture
def waiting(church):
    church.flow("weekly", WAITS)
    church.name = church.sermon(flow="weekly", transcript=True)["id"]
    return church


def shown(church) -> bool:
    return church.records.is_public(church.records.read(church.name))


@pytest.mark.parametrize("broken", [WAITS.replace("[steps.read]", "[steps.read"), WAITS.replace("pause =", "puase ="), None])
def test_a_flow_that_cannot_be_read_lets_nothing_out(waiting, capsys, broken):
    church = waiting
    if broken is None:
        (church.home / "flows/weekly.toml").unlink()
    else:
        church.write("flows/weekly.toml", broken)
    church.kit("set", church.name, "speaker", "John Smith", capsys=capsys)
    church.kit("go", capsys=capsys)
    assert not shown(church) and "nobody knows whether it waits for a yes" in church.kit("show", church.name, capsys=capsys)[1]
    church.write("flows/weekly.toml", WAITS)
    church.kit("set", church.name, "speaker", "Sam Lee", capsys=capsys)
    assert not shown(church)
    church.write("flows/weekly.toml", ASKS_NOTHING)  # read, and it asks for none
    church.kit("go", capsys=capsys)
    assert shown(church)


def test_leaving_a_flow_that_waits_for_a_yes_is_not_one(waiting, capsys):
    church = waiting
    code, said = church.kit("leave", "weekly", church.name, capsys=capsys)
    assert code == 0 and "stays off the website" in said and f"uv run kit set {church.name} public true" in said
    church.kit("set", church.name, "speaker", "John Smith", capsys=capsys)
    assert not shown(church) and "before anyone said yes" in church.kit("show", church.name, capsys=capsys)[1]
    church.kit("set", church.name, "public", "true", capsys=capsys)
    assert shown(church)


def test_a_yes_in_another_flow_puts_it_there_and_another_flow_alone_does_not(waiting, capsys):
    church = waiting
    church.flow("site", ASKS_NOTHING)
    church.flow("again", WAITS.replace('[steps.take]\ntool = "hand-over"\n', "").replace('after = ["take"]\n', ""))
    code, said = church.kit("join", "site", church.name, "--instead", capsys=capsys)
    church.kit("set", church.name, "speaker", "John Smith", capsys=capsys)
    assert code == 0 and "stays off the website" in said and not shown(church)
    record = church.records.read(church.name)
    church.records.put(record, "summary", "Jesus knows his sheep.", by="person")
    church.records.save(record)
    church.kit("join", "again", church.name, "--instead", capsys=capsys)
    assert not shown(church)
    code, said = church.kit("pass", church.name, "approve", "--by", "the pastor", capsys=capsys)
    assert code == 0 and shown(church), said


def test_the_move_waits_for_a_flow_that_cannot_be_read(church, capsys):
    church.write("flows/weekly.toml", WAITS.replace("pause =", "puase ="))
    put(church, "data/kit.json", {"format": 2})
    old = {**old_sermon("2026-03-08-a", "A"), "flow": {"name": "weekly", "steps": {}}}
    put(church, "data/sermons/2026-03-08-a.json", old)
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 1 and "flows/weekly.toml" in said and json.loads(church.read("data/sermons/2026-03-08-a.json")) == old


# What is sent is what the data says now ----------------------------------------------------


@pytest.fixture
def folder(church, tmp_path, capsys):
    church.write("config/make-website.toml", SITE)
    church.place = tmp_path / "place"
    church.place.mkdir()
    church.write("config/folder.toml", f'path = "{church.place.as_posix()}"\n')
    for n in range(1, 8):
        church.sermon(f"2026-03-0{n}-day-{n}", title=f"Day {n}", date=f"2026-03-0{n}", transcript=True)
    assert church.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    return church


def pages(church) -> int:
    return len(list((church.place / "sermon").glob("*/index.html"))) if (church.place / "sermon").is_dir() else 0


def test_a_sermon_hidden_since_the_website_was_made_is_not_sent(folder, capsys):
    church = folder
    assert "made again" not in church.kit("send", "website", "--to", "folder", capsys=capsys)[1] and pages(church) == 7
    church.kit("set", "2026-03-03", "public", "false", capsys=capsys)
    code, said = church.kit("send", "website", "--to", "folder", capsys=capsys)
    assert code == 0 and "made again" in said and pages(church) == 6 and not (church.place / "sermon/2026-03-03-day-3/index.html").exists()
    church.write("config/make-website.toml", SITE.replace("Sermons", "What we preach"))  # and not only a sermon
    church.tools.config.cache_clear()
    assert "made again" in church.kit("send", "website", "--to", "folder", capsys=capsys)[1]


def test_a_website_with_far_fewer_sermons_waits_for_a_word(folder, capsys):
    church = folder
    church.kit("send", "website", "--to", "folder", capsys=capsys)
    for n in range(1, 6):
        church.kit("set", f"2026-03-0{n}", "public", "false", capsys=capsys)
    code, said = church.kit("send", "website", "--to", "folder", capsys=capsys)
    assert code == 1 and "has 2 sermons, and the one that is there has 7" in said and "--fewer" in said and pages(church) == 7
    assert church.kit("send", "website", "--to", "folder", "--fewer", capsys=capsys)[0] == 0 and pages(church) == 2


# Nothing before the move ------------------------------------------------------------------


def test_every_command_but_those_that_lead_there_waits_for_the_move(church, capsys):
    """A command added later is refused too, until somebody says that it is safe."""
    put(church, "data/sermons/2026-03-08-a.json", old_sermon("2026-03-08-a", "A"))
    parser = church.cli.commands()
    every = next(a for a in parser._actions if a.dest == "command").choices
    for name, command in every.items():
        if name in church.cli.BEFORE_THE_MOVE:
            continue
        needed = [("website" if a.choices else "x") for a in command._actions if not a.option_strings and a.required for _ in range(1)]
        needed += [w for a in command._actions if a.option_strings and a.required for w in (a.option_strings[0], "x")]
        code, said = church.kit(name, *needed, capsys=capsys)
        assert code == 1 and "uv run kit migrate" in said, (name, code, said)
    assert "uv run kit migrate" in church.kit("ask", "--missing", "x", capsys=capsys)[1]


@pytest.mark.parametrize("where, held", [
    (f"work/service/{SERVICE}/record.json", old_service()),
    ("data/flows/rota.json", {"id": "flow-rota", "title": "Rota", "run": "2026-12-20T00:00:00+00:00", "flow": {"name": "rota", "steps": {}}}),
])
def test_what_is_no_sermon_waits_for_the_move_as_well(church, capsys, where, held):
    church.write("flows/rota.toml", 'title = "Rota"\non = "church"\n[steps.ok]\npause = "Yes?"\n')
    put(church, where, held)
    for command in (("next",), ("run", "rota"), ("songs",)):
        code, said = church.kit(*command, capsys=capsys)
        assert code == 1 and "uv run kit migrate" in said, said
    assert church.kit("migrate", capsys=capsys)[0] == 0 and church.kit("next", capsys=capsys)[0] == 0


@pytest.mark.parametrize("where, text", [
    ("data/sermons/2026-03-09-b.json", '{"id": "2026-03-09-b", <<<'), ("data/flows/rota.json", '{"id": <<<'), ("data/sermons/2026-03-09-b.json", "[1]"),
    ("work/2026-03-08-a/notes.json", "{"), ("config/save.toml", "a = "),
])
def test_a_file_that_cannot_be_read_is_named_before_anything_is_moved(church, capsys, where, text):
    put(church, "data/kit.json", {"format": 2})
    put(church, "data/sermons/2026-03-08-a.json", old_sermon("2026-03-08-a", "A"))
    church.write(where, text)
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 1 and "Nothing was moved" in said and where in said
    assert json.loads(church.read("data/sermons/2026-03-08-a.json")) == old_sermon("2026-03-08-a", "A")


# The move writes over nothing --------------------------------------------------------------


def test_what_another_machine_moved_and_went_on_with_is_kept_and_both_are_named(church, capsys):
    now = church.records.new("service", SERVICE, date="2026-12-27", name="Morning Worship", lines=[{"label": "Welcome", "led_by": "Since"}, {"label": "Added since"}])
    church.records.save(now)
    put(church, f"work/service/{SERVICE}/record.json", old_service())
    before = church.read(f"data/services/{SERVICE}.json")
    code, said = church.kit("migrate", capsys=capsys)
    aside = f"work/service/{SERVICE}/record-format-2.json"
    assert code == 0 and church.read(f"data/services/{SERVICE}.json") == before
    assert f"data/services/{SERVICE}.json" in said and aside in said and "(lines)" in said
    assert json.loads(church.read(aside)) == old_service()
    assert church.kit("next", capsys=capsys)[0] == 0  # and that is settled


def test_two_files_that_say_one_id_are_both_left(church, capsys):
    put(church, "data/kit.json", {"format": 2})
    put(church, "data/sermons/2026-03-08-a.json", old_sermon("2026-03-08-a", "A"))
    put(church, "data/sermons/2026-03-08-b.json", old_sermon("2026-03-08-a", "B, copied from A by hand"))
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 1 and "2026-03-08-a.json" in said and "2026-03-08-b.json" in said
    assert "copied from A" in church.read("data/sermons/2026-03-08-b.json") and '"A"' in church.read("data/sermons/2026-03-08-a.json")


@pytest.mark.parametrize("runs", [1, 2])
def test_a_run_begun_since_does_not_take_the_place_of_the_one_before(church, capsys, runs):
    church.write("flows/rota.toml", 'title = "Rota"\non = "church"\n[steps.ok]\npause = "Yes?"\n')
    put(church, "data/flows/rota.json", {"id": "flow-rota", "title": "Rota", "run": "2026-12-20T00:00:00+00:00",
                                         "flow": {"name": "rota", "steps": {"ok": {"at": "2026-12-21T00:00:00+00:00", "by": "the pastor"}}}})
    for _ in range(runs):
        record = church.records.begin_run("rota", "Rota")
        record.work["flows"]["rota"]["ok"] = {"done": "2026-12-23T00:00:00+00:00", "by": "an elder"}
        church.records.save(record)
    code, said = church.kit("migrate", capsys=capsys)
    held = "".join(p.read_text(encoding="utf-8") for p in church.home.rglob("*rota*.json"))
    assert code == 0 and "the pastor" in held and "an elder" in held, said


# Nothing is written from an old reading ------------------------------------------------------


def test_go_keeps_what_was_set_while_it_was_reading(waiting, capsys, monkeypatch):
    church = waiting
    church.write("flows/weekly.toml", ASKS_NOTHING)  # with no pause left, `go` writes down that it may be shown
    real = church.runner.on_flow

    def on_flow(flow):
        read = real(flow)
        other = church.records.read(church.name)
        church.records.put(other, "speaker", "Set meanwhile", by="person")
        church.records.save(other)
        return read

    monkeypatch.setattr(church.runner, "on_flow", on_flow)
    church.kit("go", capsys=capsys)
    assert church.records.read(church.name)["speaker"] == "Set meanwhile" and shown(church)


# Saving and bringing in -----------------------------------------------------------------------


@pytest.mark.parametrize("stop, committed", [("merge --quiet", False), ("rebase", True), ("stash apply", False)])
def test_a_pull_that_was_stopped_loses_nothing_and_the_next_command_says_so(pushed, tmp_path, capsys, monkeypatch, stop, committed):
    church = pushed
    git(church.home, "add", "-A")
    git(church.home, "commit", "-q", "-m", "The way")
    git(church.home, "push", "-q")
    save(elsewhere(church, tmp_path), agent__setup_dot_md="Theirs\n")
    if committed:
        church.write("agent/log/one.md", "one\n")
        git(church.home, "add", "agent")
        git(church.home, "commit", "-q", "-m", "Mine")
    church.write("church.toml", church.read("church.toml") + "\n# NOT SAVED\n")
    reading = provider(church).reading
    real = reading.run

    def run(*args, **more):
        if " ".join(args).startswith(stop):
            raise KeyboardInterrupt
        return real(*args, **more)

    monkeypatch.setattr(reading, "run", run)
    with pytest.raises(KeyboardInterrupt):
        church.cli.main(["pull"])
    assert "NOT SAVED" not in church.read("church.toml") and "not saved yet" in git(church.home, "stash", "list")
    monkeypatch.setattr(reading, "run", real)
    church.kit("next", capsys=capsys)
    assert "stopped half way" in church.err and "uv run kit pull" in church.err
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and "put back" in said and "NOT SAVED" in church.read("church.toml") and church.read("agent/setup.md") == "Theirs\n", said
    assert git(church.home, "stash", "list") == ""
    church.kit("next", capsys=capsys)
    assert "stopped half way" not in church.err


def test_what_was_done_after_a_pull_was_stopped_is_kept_too(pushed, capsys):
    church = pushed
    before = church.read("church.toml")
    church.write("church.toml", before + "# FIRST\n")
    church.unsaved.keep(git(church.home, "rev-parse", "HEAD"))
    git(church.home, "checkout", "-q", "--", "church.toml")
    church.write("church.toml", before + "# SECOND\n")
    git(church.home, "add", "-A")
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and "FIRST" in church.read("church.toml")
    assert "SECOND" in git(church.home, "stash", "show", "-p", "stash@{0}"), said


def test_a_pull_where_git_has_no_name(sending, tmp_path, capsys, monkeypatch):
    church = sending
    git(church.home, "add", "-A")
    git(church.home, "commit", "-q", "-m", "Mine")
    save(elsewhere(church, tmp_path), agent__setup_dot_md="Theirs\n")
    for key in ("user.name", "user.email"):
        git(church.home, "config", "--unset", key)
    git(church.home, "config", "user.useConfigOnly", "true")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", "/dev/null")
    church.signing._nameless.cache_clear()
    code, said = church.kit("pull", capsys=capsys)
    assert code == 0 and church.read("agent/setup.md") == "Theirs\n", said


@pytest.mark.parametrize("way", ["token", "git-push"])
def test_only_what_the_church_names_is_sent(sending, capsys, way):
    church = sending
    if way == "git-push":
        church.write("config/github.toml", church.read("config/github.toml").replace('"token"', '"git-push"').replace("can_send", "can_push"))
        church.providers.config.cache_clear()
    church.write("agent/kit.json", "{}")
    church.write("kit/new.py", "one\n")  # as `kit update` saves the kit's own files
    git(church.home, "add", "agent/kit.json", "kit")
    git(church.home, "commit", "-q", "-m", "Take in a newer kit")
    church.write("volunteers.csv", "Jane Doe,555-0100\n")
    church.write("kit/new.py", "changed here and not saved\n")
    church.write("agent/setup.md", "Words\n")
    git(church.home, "add", "volunteers.csv")  # ready for a saving of somebody's own
    code, said = church.kit("save", "One", capsys=capsys)
    there = git(church.remote, "ls-tree", "-r", "--name-only", "main").split()
    assert code == 0 and "volunteers.csv" not in there and {"kit/new.py", "agent/setup.md"} <= set(there), said
    assert git(church.remote, "show", "main:kit/new.py") == "one" and church.read("volunteers.csv") and "changed here" in church.read("kit/new.py")
    # Saved here by hand: it is named, and nothing goes.
    before = git(church.remote, "rev-parse", "main")
    git(church.home, "add", "volunteers.csv")
    git(church.home, "commit", "-q", "-m", "By hand", "--", "volunteers.csv")
    church.write("agent/setup.md", "More words\n")
    code, said = church.kit("save", "Two", capsys=capsys)
    assert code != 0 and "volunteers.csv" in said and "`paths`" in said and git(church.remote, "rev-parse", "main") == before, said


def test_every_file_of_the_kits_is_known_for_one():
    from kit import KIT, update

    listed = subprocess.run(["git", "ls-files"], cwd=KIT, capture_output=True, text=True).stdout.split("\n")
    assert [p for p in listed if p and not update.of_the_kit(p) and update.whose(p) == "kit"] == []
    assert not update.of_the_kit("volunteers.csv") and not update.of_the_kit("office/notes.md")


def test_a_save_by_git_that_meets_anothers_change_leaves_the_files_whole(pushed, tmp_path, capsys, monkeypatch):
    church = pushed
    monkeypatch.setattr(provider(church), "is_private", lambda *a: True)
    name = church.sermon()["id"]
    assert church.kit("save", "One", capsys=capsys)[0] == 0
    other = elsewhere(church, tmp_path)
    where = f"data/sermons/{name}.json"
    (other / where).write_text((other / where).read_text(encoding="utf-8").replace("The Good Shepherd", "Theirs"), encoding="utf-8")
    save(other)
    church.kit("set", name, "title", "Mine", capsys=capsys)
    code, said = church.kit("save", "Two", capsys=capsys)
    assert code != 0 and "change the same lines" in said and "Nothing was sent" in said, said
    assert json.loads(church.read(where))["title"] == "Mine" and not (church.home / ".git/rebase-merge").exists()
    assert re.search(r"git merge [0-9a-f]{7}", said)


def test_two_machines_that_save_at_one_moment(sending, tmp_path, capsys):
    church = sending
    other = elsewhere(church, tmp_path)
    church.github.meanwhile = lambda: save(other, agent__theirs_dot_md="Theirs\n")
    church.write("agent/mine.md", "Mine\n")
    code, said = church.kit("save", "Mine", capsys=capsys)
    assert code != 0 and "uv run kit pull" in said and "422" not in said, said
    assert church.kit("pull", capsys=capsys)[0] == 0 and church.kit("save", "Mine", capsys=capsys)[0] == 0
    assert {"agent/mine.md", "agent/theirs.md"} <= set(git(church.remote, "ls-tree", "-r", "--name-only", "main").split())
