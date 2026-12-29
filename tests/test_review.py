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
    assert code == 0 and "stays off the website" in said and f"churchkit set {church.name} public true" in said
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
        assert code == 1 and "churchkit migrate" in said, (name, code, said)
    assert "churchkit migrate" in church.kit("ask", "--missing", "x", capsys=capsys)[1]


@pytest.mark.parametrize("where, held", [
    (f"work/service/{SERVICE}/record.json", old_service()),
    ("data/flows/rota.json", {"id": "flow-rota", "title": "Rota", "run": "2026-12-20T00:00:00+00:00", "flow": {"name": "rota", "steps": {}}}),
])
def test_what_is_no_sermon_waits_for_the_move_as_well(church, capsys, where, held):
    church.write("flows/rota.toml", 'title = "Rota"\non = "church"\n[steps.ok]\npause = "Yes?"\n')
    put(church, where, held)
    for command in (("next",), ("run", "rota"), ("songs",)):
        code, said = church.kit(*command, capsys=capsys)
        assert code == 1 and "churchkit migrate" in said, said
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
        if " ".join(args[2:] if args[0] == "-c" else args).startswith(stop):  # what git is told for this once comes before the command
            raise KeyboardInterrupt
        return real(*args, **more)

    monkeypatch.setattr(reading, "run", run)
    with pytest.raises(KeyboardInterrupt):
        church.cli.main(["pull"])
    assert "NOT SAVED" not in church.read("church.toml") and "not saved yet" in git(church.home, "stash", "list")
    monkeypatch.setattr(reading, "run", real)
    church.kit("next", capsys=capsys)
    assert "stopped half way" in church.err and "churchkit pull" in church.err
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
    church.write("kit/new.py", "one\n")  # as `churchkit update` saves the kit's own files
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


@pytest.mark.parametrize("words", ["Update is not a fast forward", "Reference cannot be updated"])
def test_two_machines_that_save_at_one_moment(sending, tmp_path, capsys, words):
    church = sending
    church.github.refuses = words
    other = elsewhere(church, tmp_path)
    church.github.meanwhile = lambda: save(other, agent__theirs_dot_md="Theirs\n")
    church.write("agent/mine.md", "Mine\n")
    code, said = church.kit("save", "Mine", capsys=capsys)
    assert code != 0 and "churchkit pull" in said and "422" not in said, said
    assert church.kit("pull", capsys=capsys)[0] == 0 and church.kit("save", "Mine", capsys=capsys)[0] == 0
    assert {"agent/mine.md", "agent/theirs.md"} <= set(git(church.remote, "ls-tree", "-r", "--name-only", "main").split())


def test_a_first_save_by_git_of_a_branch_that_was_never_pushed(pushed, capsys, monkeypatch):
    church = pushed
    monkeypatch.setattr(provider(church), "is_private", lambda *a: True)
    git(church.home, "branch", "--unset-upstream")
    church.sermon()
    code, said = church.kit("save", "The first", capsys=capsys)
    assert code == 0 and "pushed" in said and git(church.remote, "log", "-1", "--format=%s", "main") == "The first", said
    assert git(church.home, "rev-parse", "--abbrev-ref", "@{upstream}") == "origin/main"


def test_hidden_and_shown_again_is_no_yes(waiting, capsys):
    church = waiting
    church.kit("leave", "weekly", church.name, capsys=capsys)
    church.kit("set", church.name, "hidden", "true", capsys=capsys)
    code, said = church.kit("set", church.name, "hidden", "false", capsys=capsys)
    assert not shown(church) and "public true" in said
    church.kit("set", church.name, "public", "true", capsys=capsys)
    assert shown(church)


def test_another_address_is_another_copy_and_it_is_said(church, capsys):
    name = church.sermon()["id"]
    church.kit("set", name, "media", '{"at": "youtube", "url": "https://www.youtube.com/watch?v=aaaaaaaaaaa"}', capsys=capsys)
    code, said = church.kit("set", name, "media", '{"at": "youtube", "url": "https://www.youtube.com/watch?v=bbbbbbbbbbb"}', capsys=capsys)
    assert f"churchkit unset {name} media.youtube" in said
    church.kit("unset", name, "media.youtube", "--replace", capsys=capsys)
    assert [m["url"][-1] for m in church.records.read(name)["media"]] == ["b"]


CUT = '''title = "W"
[steps.take]
tool = "take-in"
[steps.transcribe]
tool = "transcribe"
[steps.read]
tool = "read-transcript"
with = { whole_service = true }
[steps.ok]
pause = "Right?"
after = ["read"]
[steps.cut]
tool = "cut-recording"
after = ["ok"]
'''


@pytest.fixture
def service_recorded(church, capsys):
    """A whole service that was read, and waits for a word on where the sermon is."""
    church.flow("weekly", CUT)
    church.write("work/a.mp3", "sound")
    record = church.sermon(flow="weekly")
    church.name = record["id"]
    sound = {"file": str(church.home / "work/a.mp3"), "kind": "audio", "duration": 600.0, "original": "a.mp3", "fingerprint": "sha256:a"}
    church.records.put(record, "recording", sound, by="tool", tool="take-in")
    church.records.put(record, "transcript", words(0), by="tool", tool="transcribe")
    church.records.put(record, "summary", "S", by="agent", tool="read-transcript")
    church.records.put(record, "sermon_bounds", {"start": 100, "end": 500}, by="agent", tool="read-transcript")
    flow = church.flows.get("weekly")
    for step in ("take", "transcribe", "read"):
        church.progress.step(record, "weekly", step).update(done=church.records.now(), tool="x", by="tool", showed=church.flows.shown(flow, flow.steps[step], record))
    church.records.save(record)
    church.sound = sound
    return church


def words(changed):
    return {"model": "m", "duration": 600.0, "segments": [[i * 10.0, i * 10 + 8.0, f"Sentence {i} of the morning" + (" is another." if i < changed else ".")] for i in range(60)]}


@pytest.mark.parametrize("by, bounds", [("agent", {"start": 100, "end": 500}), ("person", {"start": 120, "end": 480})])
def test_the_same_recording_handed_over_again_keeps_where_the_sermon_is(service_recorded, by, bounds):
    church = service_recorded
    record = church.records.read(church.name)
    church.records.put(record, "sermon_bounds", bounds, by=by)
    assert church.records.put(record, "recording", church.sound, by="tool", tool="take-in") == "same"
    assert church.records.get(record, "sermon_bounds") == bounds and church.records.who_gave(record, "sermon_bounds") == by
    church.write("work/b.mp3", "another")  # another one is another one
    church.records.put(record, "recording", {**church.sound, "file": str(church.home / "work/b.mp3"), "fingerprint": "sha256:b"}, by="tool", tool="take-in")
    assert church.records.get(record, "sermon_bounds") is None


def test_a_better_recording_has_the_reader_find_the_sermon_in_it_again(service_recorded, capsys):
    church = service_recorded
    record, flow = church.records.read(church.name), church.flows.get("weekly")
    church.write("work/b.mp3", "better")
    church.records.put(record, "recording", {**church.sound, "file": str(church.home / "work/b.mp3"), "fingerprint": "sha256:b"}, by="person")
    church.records.save(record)
    job = church.runner.make_job(flow.steps["transcribe"], record, None, flow)
    church.runner.accept(job, {"transcript": words(60)}, by="tool")
    record = church.records.read(church.name)
    assert church.flows.state(flow, record)["read"]["state"] == "ready"
    assert "sermon_bounds" in church.runner.make_job(flow.steps["read"], record, None, flow).gives


def test_the_website_somebody_said_yes_to_is_the_one_that_goes(folder, capsys):
    church = folder
    church.flow("site", 'title = "S"\n[steps.made]\ntool = "make-website"\n[steps.look]\npause = "Somebody looks at the website."\nafter = ["made"]\n'
                        '[steps.live]\ntool = "send"\nwhat = "website"\nto = "folder"\nafter = ["look"]\n')
    name = church.sermon("2026-03-08-new", title="New", date="2026-03-08", transcript=True, flow="site")["id"]
    church.kit("go", capsys=capsys)
    church.kit("next", capsys=capsys)
    # Its own page comes on by the yes, which is no reason to ask again.
    church.kit("set", "2026-03-02", "speaker", "Sam Lee", capsys=capsys)
    assert church.kit("pass", name, "look", "--by", "the pastor", capsys=capsys)[0] == 0
    code, said = church.kit("go", capsys=capsys)
    assert "changed: Day 2" in said and "asks about it anew" in said and pages(church) == 0, said
    said = church.kit("next", name, capsys=capsys)[1]
    assert "website changed since" in said and "after the last yes: changed: Day 2" in said, said
    church.kit("pass", name, "look", "--by", "the pastor", capsys=capsys)
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and pages(church) == 8, said
    assert church.history.finished(church.records.read(name))


def test_two_services_of_a_day_are_told_apart_by_what_they_are_called_there(church):
    flow = church.flow("service", 'title = "S"\non = "service"\n[steps.read]\ntool = "service-from-planner"\n')
    tool = church.tools.get("service-from-planner")

    def read(name, *labels):
        return church.runner.take_things(flow, [{"pieces": {"date": "2026-12-27", "name": name, "lines": [{"label": label} for label in labels]},
                                                 "source": {"from": "churchtrac"}}], tool, flow.steps["read"])["records"][0]["id"]

    early, late = read("Early", "A"), read("Late", "X")
    record = church.records.read(f"service/{early}")
    church.records.put(record, "name", "Late", by="person")
    church.records.save(record)
    assert read("Late", "X", "Y") == late and read("Early", "A", "B") == early
    assert [len(church.records.read(f"service/{i}")["lines"]) for i in (early, late)] == [2, 2]


# The move, followed as a church's agent would -----------------------------------------------------


def test_orders_of_service_do_not_go_where_anyone_can_read_on_one_word(sending, capsys):
    church = sending
    church.github.private = False
    old = old_service()
    old["lines"] = [{"label": "Prayer", "led_by": "Jane Doe", "notes": "Only for those who lead"}]
    put(church, f"work/service/{SERVICE}/record.json", old)
    church.sermon()
    assert church.kit("migrate", capsys=capsys)[0] == 0
    before = git(church.remote, "rev-parse", "main")
    code, said = church.kit("save", "--still-public", "One", capsys=capsys)
    assert code != 0 and "1 of the type 'order of service'" in said and "docs/updating.md" in said and git(church.remote, "rev-parse", "main") == before, said
    # As the guide says for a church that cannot be private yet.
    church.write("config/data.toml", '[kept]\nservice = "machine"\nsong = "machine"\nsaved-order = "machine"\n')
    church.contracts._church_kept.cache_clear()  # each command is a process of its own
    assert church.kit("migrate", capsys=capsys)[0] == 0
    code, said = church.kit("save", "--still-public", "Two", capsys=capsys)
    if code:  # only what the guide says may still be named
        assert "of the type" not in said and "data/progress/" in said, said
        code, said = church.kit("save", "--still-public", "--still-public", "Two", capsys=capsys)
    there = git(church.remote, "log", "-p", "main")
    assert code == 0 and "The Good Shepherd" in there and "Jane Doe" not in there and "Only for those" not in there, said
    church.github.private = True
    (church.home / "config/data.toml").unlink()
    church.contracts._church_kept.cache_clear()
    assert church.kit("migrate", capsys=capsys)[0] == 0 and church.kit("save", "Three", capsys=capsys)[0] == 0
    assert "Jane Doe" in git(church.remote, "log", "-p", "main")


def test_twice_said_everything_goes(sending, capsys):
    church = sending
    church.github.private = False
    church.records.save(church.records.new("song", "rock", title="Rock of Ages"))
    assert church.kit("save", "--still-public", "One", capsys=capsys)[0] != 0
    assert church.kit("save", "--still-public", "--still-public", "One", capsys=capsys)[0] == 0


@pytest.mark.parametrize("way", ["token", "git-push"])
def test_the_websites_repository_is_not_taken_for_the_churchs_own(sending, tmp_path, capsys, way):
    """The church's was renamed, the website's has its old name, and this machine was not told."""
    church = sending
    if way == "git-push":
        church.write("config/github.toml", church.read("config/github.toml").replace('"token"', '"git-push"').replace("can_send", "can_push"))
        church.providers.config.cache_clear()
    site = tmp_path / "site"
    from conftest import begin

    begin(site)
    (site / "index.html").write_text("The website")
    (site / "made.json").write_text("{}")
    git(site, "add", "-A")
    git(site, "-c", "user.name=x", "-c", "user.email=x@example.org", "commit", "-qm", "The website")
    git(site, "push", "-q", "--force", str(church.remote), "HEAD:main")
    before = git(church.remote, "rev-parse", "main")
    church.write("agent/setup.md", "Mine\n")
    for command in (("pull",), ("save", "Mine")):
        code, said = church.kit(*command, capsys=capsys)
        assert code != 0 and ("nothing in common" in said or "churchkit pull" in said), said
    church.github.private = False  # as a website's repository is: it is not to be made private, and nothing goes on any word
    for words in ((), ("--still-public",), ("--still-public", "--still-public")):
        code, said = church.kit("save", *words, "Mine", capsys=capsys)
        assert code != 0 and "website is served from" in said and "Change to private" not in said, said
    assert not [a for a in church.github.asked if "/git/blobs/" in a]  # no page of it was brought here to find that out
    # And as a website is kept since: on a branch that is not main.
    git(church.remote, "branch", "-m", "main", "site")
    git(church.remote, "symbolic-ref", "HEAD", "refs/heads/site")
    code, said = church.kit("pull", capsys=capsys)
    assert code != 0 and "website is served from" in said and "git remote set-url origin" in said, said
    git(church.remote, "branch", "-m", "site", "main")
    assert church.read("agent/setup.md") == "Mine\n" and not (church.home / "index.html").exists() and git(church.remote, "rev-parse", "main") == before


def test_what_a_missing_program_stops_is_said_plainly(church, capsys, monkeypatch):
    monkeypatch.setattr(church.tools, "lacking", lambda *a: ["Run `uv sync --extra services`."])
    monkeypatch.setattr(church.tools, "module", lambda tool: (_ for _ in ()).throw(ModuleNotFoundError("No module named 'typst'")))
    code, said = church.kit("make", "bulletin", "--example", capsys=capsys)
    assert code == 1 and "uv sync --extra services" in said


def test_what_people_were_told_and_the_notes_are_named_before_they_go(sending, capsys):
    church = sending
    church.github.private = False
    church.flow("w", 'title = "W"\nexpects = ["date"]\n[steps.t]\ntool = "hand-over"\n[steps.a]\npause = "ok?"\nafter = ["t"]\n')
    record = church.sermon(flow="w")
    church.history.add(record, "noted", by="agent", note="He was ill that day")
    church.records.save(record)
    church.records.jot(record, "w", "t", told=["Jane Doe was told"])
    code, said = church.kit("save", "--still-public", "One", capsys=capsys)
    assert code != 0 and "1 work file(s) in data/progress/" in said and "the notes in the history of 1 sermon(s)" in said, said
    there = git(church.remote, "log", "-p", "main")
    assert "Jane Doe" not in there and "He was ill" not in there


# The repository that is asked about is the one that is written to -----------------------------------


def by_git(church, repository=None) -> None:
    church.write("config/github.toml", 'way = "git-push"\n' + (f'repository = "{repository}"\n' if repository else "") + "[setup]\ncan_push = true\n")
    church.providers.config.cache_clear()


def test_a_push_address_of_its_own_stops_the_save(sending, capsys, tmp_path):
    from conftest import begin

    church, other = sending, tmp_path / "website.git"
    begin(other, "--bare")
    by_git(church)
    provider = church.providers.module(church.providers.get("github"))
    here, before = git(church.home, "rev-parse", "HEAD"), git(church.remote, "rev-parse", "main")
    church.write("agent/log/x.md", "Only for us\n")
    for how in (("remote", "set-url", "--push", "origin", str(other)), ("remote", "set-url", "--add", "--push", "origin", str(church.remote))):
        git(church.home, *how)  # one address to push to, and then two, of which one is right
        code, said = church.kit("save", "x", capsys=capsys)
        assert code != 0 and "reads from" in said and "git remote set-url --push origin" in said, said
        with pytest.raises(church.private.NotSaved):  # also by one that did not ask first
            provider.git_push_repository_send(church.providers.settings_for(church.providers.get("github")), message="x")
        with pytest.raises(church.private.NotSaved):
            provider.git_push_check(church.providers.settings_for(church.providers.get("github")))
        assert git(other, "for-each-ref") == "" and git(church.remote, "rev-parse", "main") == before and git(church.home, "rev-parse", "HEAD") == here
        assert "a save from this folder would stop" in church.kit("pull", capsys=capsys)[1]
    git(church.home, "config", "--unset-all", "remote.origin.pushurl")
    assert church.kit("save", "x", capsys=capsys)[0] == 0 and git(church.remote, "rev-parse", "main") != before


@pytest.mark.parametrize("way", ["git-push", "built-in"])
def test_a_name_in_the_settings_that_git_does_not_push_to_stops_the_save(sending, capsys, way):
    church = sending
    by_git(church, "grace-chapel/church-kit")
    church.write("config/github.toml", church.read("config/github.toml").replace("git-push", way).replace("can_push", "can_send"))
    church.providers.config.cache_clear()
    git(church.home, "remote", "set-url", "origin", "https://a-token@github.com/grace-chapel/sermons.git")
    code, said = church.kit("save", "x", capsys=capsys)
    assert code != 0 and "would push to grace-chapel/sermons" in said and "grace-chapel/church-kit" in said and "a-token" not in said, said
    # The branch follows another remote than origin, which is the one that is asked about.
    git(church.home, "remote", "set-url", "origin", "https://github.com/grace-chapel/church-kit.git")
    git(church.home, "remote", "add", "old", "git@github.com:grace-chapel/sermons.git")
    git(church.home, "config", "branch.main.remote", "old")
    git(church.home, "update-ref", "refs/remotes/old/main", "HEAD")
    code, said = church.kit("save", "x", capsys=capsys)
    assert code != 0 and "would push to grace-chapel/sermons (old)" in said, said


def test_githubs_address_is_known_however_it_is_written(church):
    named = church.providers.module(church.providers.get("github")).named_in
    for address in ("https://github.com/a-b/c.d.git", "https://x:secret@github.com/a-b/c.d", "git@github.com:a-b/c.d.git", "ssh://git@github.com/a-b/c.d.git",
                    "ssh://git@ssh.github.com:443/a-b/c.d.git", "git@church:a-b/c.d.git", "https://github.com/a-b/c.d/"):
        assert named(address) == "a-b/c.d", address
    for address in ("https://gitlab.com/a/b.git", "/srv/a/b.git", "https://github.com.example.org/a/b", "C:/work/a/b", "git@gitlab.com:a/b.git", "../a/b",
                    "https://host/repo.git", "ssh://nas/repo.git", "file:///a/b.git"):
        assert named(address) == "", address
