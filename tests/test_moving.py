"""The move from data format 2 to 3. tests/format2/church was made by ChurchKit 0.7.3 itself,
of made-up sermons in the middle of a week; expected.json is what that version said of each."""

import json
import re
import shutil
import subprocess

import pytest

from conftest import REPO, Church, _forget_the_kit, places

HALF, ASKED, VOID, MOVED = "2026-03-08-half-posted", "2026-03-01-asked", "2026-03-15-changed-since", "2026-03-22-changed-while-asked"
FINISHED, HIDDEN, CUT, STREAM = "2026-03-29-finished", "2026-04-05-hidden", "2026-04-19-to-be-cut", "2026-04-26-cut-from-a-stream"
SERVICE = "service/2026-03-08-morning-worship"
EXPECTED = json.loads((REPO / "tests/format2/expected.json").read_text(encoding="utf-8"))


@pytest.fixture
def week(church):
    shutil.rmtree(church.home)
    shutil.copytree(REPO / "tests/format2/church", church.home)
    (church.home / "work-folder").rename(church.home / "work")
    _forget_the_kit()
    yield Church(church.home)


def moved(church, capsys):
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0, said
    _forget_the_kit()
    return Church(church.home)


def everything(church) -> dict:
    return {p.relative_to(church.home).as_posix(): p.read_bytes() for p in church.home.rglob("*") if p.is_file() and "__pycache__" not in p.parts
            and p.name != "notice.json"}  # which notice was printed whole on this machine


def without_times(files: dict) -> dict:
    """But for when the move itself was made."""
    return {name: re.sub(rb'"at": "2026-[^"]+", "kit": "[^"]+", "what": "moved"|"tool": "migrate", "at": "[^"]+"|"at": "2026-[^"]+", "what": "changed", "by": "tool", "tool": "kit"', b"", held)
            for name, held in files.items() if not name.endswith(".pyc") and "/locks/" not in name}


def test_every_sermon_stands_where_it_stood(week, capsys):
    church = moved(week, capsys)
    flows, records = church.flows, church.records
    for ref, before in EXPECTED["states"].items():
        record = records.run_of("saturday") if ref == "flow-saturday" else records.read(ref)
        (flow,) = [flows.get(n) for n in flows.names_on(record)]
        assert {s: w["state"] for s, w in flows.state(flow, record).items()} == before, ref
        if records.is_sermon(record):
            assert records.is_public(record) == EXPECTED["public"][ref], ref
    report = church.check.check()
    assert report.errors == [] and not [w for w in report.warnings if "data/" in w], report.warnings


def test_what_a_person_is_asked_is_word_for_word_what_it_was(week, capsys):
    church = moved(week, capsys)
    plain = lambda said: re.sub(r"(uv run kit (?:set|unset) \S+ )(?:sermon_)?bounds", r"\1bounds", said).replace("saturday  ", "flow-saturday  ")
    for ref, before in EXPECTED["next"].items():
        said = church.kit("next", ref.removeprefix("flow-"), capsys=capsys)[1]
        assert plain(said).replace("church/flow-", "flow-") == plain(before), ref


def test_a_yes_is_not_asked_for_again_nor_taken_for_what_it_was_not_given_to(week, capsys):
    church = moved(week, capsys)
    # Asked before the move, answered after it, with nobody shown anything again.
    assert church.kit("pass", ASKED, "approve", "--by", "the pastor", capsys=capsys)[0] == 0
    # Given to another title, or asked about one: it does not count for the new one.
    assert church.kit("pass", VOID, "approve", "--by", "the pastor", capsys=capsys)[0] == 1
    church.kit("go", MOVED, capsys=capsys)
    code, said = church.kit("pass", MOVED, "approve", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "title" in said and "changed since the question was put" in said, said
    held = church.progress.steps(church.records.read(HALF), "sunday")["approve"]
    assert (held["by"], held["note"]) == ("the pastor", "by email") and "asked" not in held


def test_nothing_is_posted_twice_and_what_waited_is_posted_once(week, capsys):
    before = (week.home / "posted.txt").read_text(encoding="utf-8").splitlines()
    church = moved(week, capsys)
    assert (church.home / "posted.txt").read_text(encoding="utf-8").splitlines() == before
    church.kit("go", capsys=capsys)
    after = (church.home / "posted.txt").read_text(encoding="utf-8").splitlines()
    assert after[len(before):] == ["facebook: Half Posted"]
    record = church.records.read(HALF)
    assert [p["at"] for p in record["posts"]] == ["youtube", "facebook"] and "words" not in record.work
    assert places(record)["facebook"]["words"] == "Hear Half Posted"
    church.kit("go", capsys=capsys)
    assert (church.home / "posted.txt").read_text(encoding="utf-8").splitlines() == after


def test_a_second_run_changes_nothing_and_a_dry_run_changes_nothing(week, capsys):
    before = everything(week)
    code, said = week.kit("migrate", "--dry-run", capsys=capsys)
    assert code == 0 and "would: move to data format 3: 9 sermons, 1 of the type order of service" in said, said
    assert everything(week) == before
    church = moved(week, capsys)
    before = everything(church)
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and "Nothing to move" in said and everything(church) == before


@pytest.mark.parametrize("after", [1, 4, 9])
def test_a_run_that_is_stopped_half_way_is_finished_by_the_next(week, capsys, monkeypatch, after, tmp_path):
    shutil.copytree(week.home, tmp_path / "whole")
    monkeypatch.setenv("KIT_HOME", str(tmp_path / "whole"))
    _forget_the_kit()
    whole = moved(Church(tmp_path / "whole"), capsys)
    want = without_times(everything(whole))
    monkeypatch.setenv("KIT_HOME", str(week.home))
    _forget_the_kit()
    real, done = week.records._write, []

    def stops(path, text):  # the machine goes off while a file is written
        if len(done) == after:
            raise KeyboardInterrupt
        done.append(path)
        real(path, text)

    monkeypatch.setattr(week.records, "_write", stops)
    with pytest.raises(KeyboardInterrupt):
        week.cli.main(["migrate"])
    _forget_the_kit()
    church = Church(week.home)
    code, said = church.kit("next", capsys=capsys)  # and nothing works on data that is half moved
    assert code == 1 and "uv run kit migrate" in said, said
    church = moved(church, capsys)
    got = without_times(everything(church))
    assert got.keys() == want.keys()
    assert [n for n in got if got[n] != want[n] and "moved-to-format-3" not in n] == []


def test_nothing_is_written_when_one_record_cannot_be_moved(week, capsys):
    path = week.home / "data" / "sermons" / f"{HALF}.json"
    path.write_text(path.read_text(encoding="utf-8").replace('"places": {', '"places": [], "was": {'), encoding="utf-8")
    before = everything(week)
    code, said = week.kit("migrate", capsys=capsys)
    assert code == 1 and "Nothing was moved" in said and HALF in said and everything(week) == before


def test_every_old_value_is_in_the_new_record_or_on_the_list(week, capsys):
    old = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (week.home / "data" / "sermons").glob("*.json")}
    church = moved(week, capsys)
    for sermon_id, record in old.items():
        new = church.records.read(sermon_id)
        now = places(new)
        for place, entry in (record.get("places") or {}).items():
            assert {k: v for k, v in now[place].items()} == {k: v for k, v in entry.items() if v not in ("", None)}, (sermon_id, place)
        for key in ("title", "date", "passage"):
            assert new.get(key) == record.get(key)
    listed = (church.home / "work/_kit/moved-to-format-3.md").read_text(encoding="utf-8")
    assert listed.split("## Not expected")[1].strip() == "Nothing." and "when and by which tool each ordinary step" in listed
    # A value of a kind the kit has never written is said, and not dropped in silence.
    odd = {**old[FINISHED], "loudness": -16.0, "duration": 12345}
    assert church.format3.left_out(odd, church.format3.convert(old[FINISHED]))["duration"] == 12345


def test_what_each_thing_became(week, capsys):
    church = moved(week, capsys)
    records, copies = church.records, church.copies
    done = records.read(FINISHED)
    line = church.history.finished(done, "sunday")
    assert done.work == {} and not church.progress.path_for(FINISHED).exists()
    assert [(a["step"], a["by"]) for a in line["approved"]] == [("approve", "the pastor"), ("last", "the office")]
    assert line["recording"]["original"] == "2026-03-29.mp3" and line["recording"]["loudness"] == -16.0
    assert church.progress.steps(records.read(ASKED), "sunday")["approve"]["waits_for"] == "a person"
    assert records.hidden(records.read(HIDDEN)) and not records.hidden(records.read(ASKED))
    (stand_in,) = [r for r in records.every() if r.work.get("stand_in_id")]
    assert records.known_as("2026-04-11-sermon", records.every())["id"] == stand_in["id"]
    # To be cut: the start and stop are of the recording and of the stream it is, and not of nothing.
    cut = records.read(CUT)
    assert records.get(cut, "sermon_bounds") == {"start": 10, "end": 50} and cut["transcript"]["timed_on"] == "recording"
    assert copies.one(cut, "stream")["at"] == "youtube" and copies.one(cut, "stream")["sermon_bounds"] == {"start": 10, "end": 50}
    # Cut already: the stream still holds the longer one, and plays from where the sermon is in it.
    cut = records.read(STREAM)
    assert not records.has(cut, "sermon_bounds") and copies.shift(cut, "stream") == 600
    assert church.progress.words(cut)["vimeo"]["words"] == "A person's words." and records.who_gave(cut, "wording.vimeo") == "person"
    service = records.read(SERVICE)
    assert (church.home / "data/services/2026-03-08-morning-worship.json").exists() and service["from"]["at"] == "planner"
    assert church.flows.told(church.flows.get("service"), "look", service) == ["the band has no music for one song"]


def test_a_services_place_on_this_machine_stands_where_the_church_says_so(week, capsys):
    week.write("config/data.toml", '[kept]\nservice = "machine"\n')
    church = moved(week, capsys)
    assert church.records.read(SERVICE)["name"] == "Morning worship" and not (church.home / "data/services").exists()
    # Said otherwise later: it is told, and moved.
    (church.home / "config/data.toml").unlink()
    church.contracts._church_kept.cache_clear()
    assert any("so they are not seen" in e for e in church.check.check().errors)
    church = moved(church, capsys)
    assert church.records.read(SERVICE).work["flows"]["service"]["look"] and church.check.check().errors == []


def test_what_one_machine_kept_of_a_question_is_taken_in_where_another_moved_the_data(week, capsys):
    notes = {p.parent.name: p.read_bytes() for p in (week.home / "work").glob("*/notes.json")}
    for name in notes:
        (week.home / "work" / name / "notes.json").unlink()
    church = moved(week, capsys)
    assert church.flows.asked(church.flows.get("sunday"), church.records.read(MOVED)) == {}
    for name, held in notes.items():
        (church.home / "work" / name / "notes.json").write_bytes(held)
    assert any("this machine noted what was asked" in n and "uv run kit migrate" in n for n in church.check.check().notes)
    church = moved(church, capsys)
    assert not any("this machine noted" in n for n in church.check.check().notes)
    church.kit("go", MOVED, capsys=capsys)
    code, said = church.kit("pass", MOVED, "approve", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "changed since the question was put" in said, said
    assert church.kit("pass", ASKED, "approve", "--by", "the pastor", capsys=capsys)[0] == 0


def test_the_past_is_taken_from_git_only_where_git_proves_it(week, capsys):
    home, git = week.home, lambda *a: subprocess.run(["git", *a], cwd=week.home, check=True, capture_output=True)
    git("init", "-q", "-b", "main")
    git("config", "user.email", "x@example.org")
    git("config", "user.name", "x")
    path = home / "data" / "sermons" / f"{FINISHED}.json"

    def save(version, said, **change):
        week.write("pyproject.toml", f'[project]\nname = "church-kit"\nversion = "{version}"\n')
        path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), **change}), encoding="utf-8")
        git("add", "-A", "data", "pyproject.toml")
        git("commit", "-qm", said)

    save("0.7.3", "The week")
    save("0.7.4", "The pastor's correction", title="Finished Well")
    church = moved(week, capsys)
    history = church.records.read(FINISHED)["history"]
    assert [(line["what"], line.get("kit"), line.get("from")) for line in history][:3] == [
        ("made", "0.7.3", "git"), ("finished", "0.7.3", None), ("changed", "0.7.4", "git")]
    assert history[2]["parts"] == ["title"] and history[2]["was"] == {"title": "Finished"} and history[2]["note"] == "The pastor's correction"
    assert church.records.read(FINISHED)["sources"]["picture"]["kit"] == "0.7.3"
    # The record as it is now was never saved: nothing proves which version wrote what is only here.
    assert "kit" not in church.format3.convert({**json.loads(path.read_text()), "id": "x", "type": "sermon", "filled": {"title": {"by": "tool", "tool": "t", "at": "2026-01-01T00:00:00+00:00"}}},
                                               None, church.past.read().kits("x"))["sources"]["title"]


def test_a_churchs_own_tools_and_words_from_before_go_on_working(week, capsys):
    week.write("custom/tasks/file.json", json.dumps({"title": "File", "about": "F.", "needs": ["title"], "uses": ["places", "bounds"], "gives": ["altered"]}))
    week.write("custom/tools/file/tool.toml", 'name = "file"\ntask = "custom-file"\nkind = "program"\ntitle = "F"\nabout = "F."\n')
    week.write("custom/tools/file/tool.py", "import json\nfrom kit import ROOT\ndef run(job):\n    (ROOT / 'got.json').write_text(json.dumps(job.needs))\n    return {'altered': True}\n")
    church = moved(week, capsys)
    code, said = church.kit("use", "custom-file", HALF, capsys=capsys)
    assert code == 0 and "altered or ai-made: saved" in said, said
    assert json.loads((church.home / "got.json").read_text())["places"]["youtube"]["url"] == "https://example.org/youtube"
    assert church.records.read(HALF)["ai_content"] is True
    church.kit("use", "custom-file", CUT, capsys=capsys)
    assert json.loads((church.home / "got.json").read_text())["bounds"] == {"start": 10, "end": 50}


def test_the_marker_that_comes_with_a_new_kit_is_not_taken_for_the_move(week, capsys):
    """Taking the kit in brings its own data/kit.json, which says format 3, before anything is moved."""
    week.write("data/kit.json", '{\n "format": 3\n}\n')
    for command in (("next",), ("go",), ("start", "sunday")):
        code, said = week.kit(*command, capsys=capsys)
        assert code == 1 and "uv run kit migrate" in said, said
    assert any("says format 2" in e and "uv run kit migrate" in e for e in week.check.check().errors) and not week.private.moved()
    church = moved(week, capsys)
    assert church.records.data_format() == 3 and church.private.moved() and church.check.check().errors == []
    assert church.records.is_public(church.records.read(FINISHED))
