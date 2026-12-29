"""Data types: a flow that works on something other than a sermon."""

import json
from datetime import timedelta

import pytest

from conftest import ended, gave

RETREAT = {"title": "Retreat", "about": "A weekend away.", "told_by": ["title"], "pieces": ["title", "date", "speaker", "custom-packing"],
           "kept": "repository"}
PACKING = {"title": "Packing list", "about": "What to bring.", "schema": {"type": "string"}}
WRITE = {"title": "Write the packing list", "about": "Write it.", "scope": "custom-retreat", "needs": ["title", "date"], "gives": ["custom-packing"]}
WRITE_TOOL = '''task = "custom-write-packing"
kind = "program"
title = "Write the list"
about = "Writes the packing list."
'''
WRITE_CODE = '''
def run(job):
    (job.work / "scratch.txt").write_text("x")
    return {"custom-packing": f"For {job.needs['title']}: a Bible and a coat."}
'''
RETREATS = '''title = "Retreats"
on = "custom-retreat"
ask = ["date"]
[steps.write]
tool = "custom-write"
[steps.approve]
pause = "The organiser reads the list."
after = ["write"]
'''
FETCH = {"title": "Fetch a service", "about": "Fetch one.", "on": "service", "scope": "start", "gives": ["date", "name"], "may_give": ["custom-theme"]}
FETCH_TOOL = '''task = "custom-fetch"
kind = "program"
title = "Fetch the service"
about = "Reads the service from the planner."

[takes.date]
about = "The day."
required = true
'''
FETCH_CODE = '''
import json
from kit import ROOT
def start(job):
    return [{"pieces": json.loads((ROOT / "planner.json").read_text()), "source": {"from": "planner", "id": "7"}}]
'''
SERVICES = '''title = "Services"
on = "service"
[steps.fetch]
tool = "custom-fetch-it"
[steps.theme]
tool = "custom-check-it"
after = ["fetch"]
'''


def retreats(church):
    church.write("custom/types/retreat.json", json.dumps(RETREAT))
    church.write("custom/pieces/packing.json", json.dumps(PACKING))
    church.write("custom/tasks/write-packing.json", json.dumps(WRITE))
    church.own_tool("write", WRITE_TOOL, WRITE_CODE)
    return church.flow("retreats", RETREATS)


def services(church):
    church.write("custom/pieces/theme.json", json.dumps({"title": "Theme", "about": "The theme.", "on": "service", "schema": {"type": "string"}}))
    church.write("custom/pieces/checked.json", json.dumps({"title": "Checked", "about": "Checked.", "on": "service", "schema": {"type": "string"}}))
    church.write("custom/tasks/fetch.json", json.dumps(FETCH))
    church.write("custom/tasks/check-it.json", json.dumps({"title": "Check", "about": "Check.", "scope": "service", "needs": ["name"], "gives": ["custom-checked"], "shows": ["name"]}))
    church.own_tool("fetch-it", FETCH_TOOL, FETCH_CODE)
    church.own_tool("check-it", 'task = "custom-check-it"\nkind = "program"\ntitle = "C"\nabout = "C."\n',
                    'def run(job):\n    return {"custom-checked": job.needs["name"]}\n')
    return church.flow("services", SERVICES)


def test_the_kit_ships_a_sermon_and_a_service_and_every_piece_belongs_to_one():
    from kit import contracts

    kinds = {n: t for n, t in contracts.types().items() if not contracts.is_custom(n)}
    assert set(kinds) == {"sermon", "service", "song", "saved-order", "clip", "person"} and contracts.problems() == []
    listed = {p for t in kinds.values() for p in t.pieces}
    assert {n for n in contracts.pieces() if not contracts.is_custom(n)} == listed
    assert {contracts.kept(n) for n in kinds} == {"repository"}


def test_a_churchs_own_type_goes_through_every_command(church, capsys):
    flow = retreats(church)
    assert church.contracts.problems() == [] and church.flows.problems(flow) == []
    code, said = church.kit("start", "retreats", "--date", "2026-05-01", capsys=capsys)
    assert code == 1 and "none was given" in said
    code, said = church.kit("start", "retreats", "--title", "Spring Retreat", capsys=capsys)
    assert code == 0 and "custom-retreat/spring-retreat: begun" in said, said
    assert (church.home / "data/custom-retreat/spring-retreat.json").exists() and church.records.every() == []
    code, said = church.kit("next", capsys=capsys)
    assert "custom-retreat/spring-retreat" in said and "needs the date" in said and "retreat does not have" in said, said
    code, said = church.kit("set", "custom-retreat/spring-retreat", "summary", "x", capsys=capsys)
    assert code == 1 and "is not something a retreat has" in said
    assert church.kit("set", "spring-retreat", "date", "2026-05-01", capsys=capsys)[0] == 0
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and "packing list: saved" in said, said
    assert (church.home / "work/custom-retreat/spring-retreat/scratch.txt").exists()
    code, said = church.kit("pass", "spring-retreat", "approve", "--by", "the organiser", capsys=capsys)
    assert code == 0 and "passed" in said
    code, said = church.kit("show", "custom-retreat/latest", capsys=capsys)
    assert "a Bible and a coat" in said and "every step of its flow is done" in said and "website" not in said
    code, said = church.kit("check", capsys=capsys)
    assert code == 0, said
    # Begun again by the same name, it is the same one.
    code, said = church.kit("start", "retreats", "--title", "spring retreat", "--speaker", "The pastor", capsys=capsys)
    assert "there already" in said and len(church.records.every(on="custom-retreat")) == 1


def test_two_services_on_a_day_are_told_apart_by_name_and_neither_is_sent_when_kept_on_the_machine(church, capsys):
    import subprocess

    church.write("config/data.toml", '[kept]\nservice = "machine"\n')

    church.flow("order", 'title = "Order"\non = "service"\n[steps.look]\ntool = "custom-look"\n')
    church.write("custom/tasks/look.json", json.dumps({"title": "Look", "about": "Look.", "scope": "service", "needs": ["name"]}))
    church.own_tool("look", 'task = "custom-look"\nkind = "agent"\ntitle = "Look"\nabout = "Look."\n', prompt="Look.")
    for name in ("Morning worship", "Hymn sing"):
        assert church.kit("start", "order", "--date", "2026-12-24", "--name", name, capsys=capsys)[0] == 0
    assert [r["id"] for r in church.records.every(on="service")] == ["2026-12-24-hymn-sing", "2026-12-24-morning-worship"]
    code, said = church.kit("do", "service/2026-12-24-hymn", "look", capsys=capsys)
    job = (church.home / "work/service/2026-12-24-hymn-sing/look/job.md").read_text(encoding="utf-8")
    assert "# Look: Hymn sing" in job and "churchkit do service/2026-12-24-hymn-sing look" in job
    subprocess.run(["git", "init", "-q"], cwd=church.home, check=True)
    assert any("never sent" in e and "`work/`" in e for e in church.check.check().errors)  # git would carry it
    church.write(".gitignore", "work/\n")
    assert church.check.check().errors == []
    subprocess.run(["git", "add", "-f", "work"], cwd=church.home, check=True)
    assert any("never sent" in e for e in church.check.before_sending())


def test_a_sermon_is_found_before_a_service_on_its_day(church, capsys):
    services(church)
    church.write("planner.json", json.dumps({"date": "2026-03-08", "name": "Morning worship"}))
    church.kit("start", "services", "--date", "2026-03-08", capsys=capsys)
    church.sermon()
    assert church.cli._sermon("2026-03-08")["id"] == "2026-03-08-the-good-shepherd"
    assert church.cli._sermon("morning")["type"] == "service"


def test_a_copy_of_an_outside_record_is_fetched_again(church, capsys):
    flow = services(church)
    assert church.contracts.problems() == [] and church.flows.problems(flow) == []
    church.write("planner.json", json.dumps({"date": "2026-12-27", "name": "Morning worship", "custom-theme": "Light"}))
    code, said = church.kit("start", "services", "--date", "2026-12-27", capsys=capsys)
    assert code == 0 and "1 new" in said, said
    church.kit("go", capsys=capsys)
    (record,) = church.records.every(on="service")
    assert record["from"]["at"] == "planner" and record["custom-checked"] == "Morning worship"
    # The planner renamed it and dropped the theme: the same record, known by its id there.
    church.write("planner.json", json.dumps({"date": "2026-12-27", "name": "Lessons and carols"}))
    church.kit("start", "services", "--date", "2026-12-27", capsys=capsys)
    (record,) = church.records.every(on="service")
    assert record["name"] == "Lessons and carols" and "custom-theme" not in record
    assert record["custom-checked"]  # what our own steps made stays with it
    # A copy from an earlier day is fetched again before it is worked from.
    record["from"]["fetched"] = "2020-01-01T12:00:00+00:00"
    record.work["flows"] = {"services": {}}
    del record["custom-checked"]
    where = church.flows.state(flow, record)["theme"]
    assert where["state"] == "blocked" and 'churchkit start services --date "2026-12-27"' in where["why"]


def test_a_persons_change_to_a_copy_is_kept_and_what_differs_is_said(church, capsys):
    services(church)
    there = {"date": "2026-12-27", "name": "Morning worship", "time": "10:30", "lines": [{"label": "Welcome"}, {"label": "Hymn"}, {"label": "Prayer"}]}
    read = lambda **new: (church.write("planner.json", json.dumps({**there, **new})), church.kit("start", "services", "--date", "2026-12-27", capsys=capsys))[1][1]
    service = lambda: church.records.every(on="service")[0]
    read()
    code, said = church.kit("set", "morning", "time", "10:00", capsys=capsys)
    assert code == 0 and "It was read from planner. What you gave stands here" in said, said
    assert service()["time"] == "10:00" and church.records.who_gave(service(), "time") == "person"
    assert "its time stays as a person changed it here ('10:30' there, '10:00' here)" in read()  # nothing is new there
    said = read(time="11:00", place="The hall")  # changed there, and something else is new
    assert "its time was changed at planner since it was last read" in said and "'11:00' there, '10:00' here" in said
    assert service()["time"] == "10:00" and service()["place"] == "The hall"
    church.kit("set", "morning", "lines", json.dumps([{"label": "Welcome"}, {"label": "Hymn", "title": "Doxology"}, {"label": "Baptism"}]), capsys=capsys)
    said = read(lines=[{"label": "Call to worship"}, *there["lines"]])
    assert 'only at planner: "Call to worship"; not the same in "Hymn"; only here: "Baptism"; only at planner: "Prayer"' in said, said
    church.kit("unset", "morning", "time", "--replace", capsys=capsys)  # the command it gives takes theirs
    read(time="11:00")
    assert service()["time"] == "11:00" and church.records.who_gave(service(), "time") != "person"
    del there["lines"]
    assert "is no longer at planner. A person gave the one here, and it is kept." in read(time="11:00")
    assert [line["label"] for line in service()["lines"]] == ["Welcome", "Hymn", "Baptism"]


def test_a_service_whose_name_was_changed_here_is_still_the_same_one(church, capsys):
    services(church)
    church.write("planner.json", json.dumps({"date": "2026-12-27", "name": "Morning worship", "id": ""}))
    church.kit("start", "services", "--date", "2026-12-27", capsys=capsys)
    church.kit("set", "morning", "name", "Lessons and carols", capsys=capsys)
    church.kit("start", "services", "--date", "2026-12-27", capsys=capsys)
    (only,) = church.records.every(on="service")
    assert only["name"] == "Lessons and carols"


@pytest.mark.parametrize("change, message", [
    ({"told_by": []}, "needs 'told_by'"),
    ({"kept": "cloud"}, "'kept' is 'cloud'"),
    ({"pieces": ["title", "packing"]}, "custom-"),
    ({"pieces": ["title", "transcript"]}, "only a sermon has"),
])
def test_what_is_wrong_with_a_type(church, change, message):
    retreats(church)
    church.write("custom/types/retreat.json", json.dumps({**RETREAT, **change}))
    church.contracts.types.cache_clear()
    assert any(message in p for p in church.contracts.problems()), church.contracts.problems()


def test_a_flow_holds_only_tools_for_its_type(church):
    retreats(church)
    assert any("works on a sermon, and this flow is for a retreat" in p for p in church.flows.problems(
        church.flow("mixed", RETREATS.replace("custom-write", "slide-plain"))))
    assert any("'on' is 'picnic'" in p for p in church.flows.problems(church.flow("odd", RETREATS.replace("custom-retreat", "picnic"))))


def test_a_starting_tool_may_be_the_agents_and_its_answer_is_taken_by_the_same_command(church, capsys):
    services(church)
    church.write("custom/tasks/take.json", json.dumps({"title": "Take a service", "about": "T.", "on": "service", "scope": "start",
                                                       "gives": ["date", "name"], "may_give": ["custom-theme"]}))
    church.own_tool("ask", 'task = "custom-take"\nkind = "agent"\ntitle = "Take what was typed"\nabout = "T."\n[takes.date]\nabout = "Day."\n[takes.text]\nabout = "Text."\n',
                    prompt="Read what was given.")
    flow = church.flow("typed", 'title = "Typed"\non = "service"\n[steps.take]\ntool = "custom-ask"\n')
    assert church.flows.problems(flow) == []
    given = ("start", "typed", "--date", "2026-12-27", "--text", "Songs, then a sermon")
    code, said = church.kit(*given, capsys=capsys)
    folder = church.home / "work/_kit/take"
    job = (folder / "job.md").read_text(encoding="utf-8")
    assert code == 1 and "the agent's" in said and "Read what was given." in job and "text: Songs, then a sermon" in job and "`name`" in job
    (folder / "answer.json").write_text('{"date": "2026-12-27"}', encoding="utf-8")
    code, said = church.kit(*given, capsys=capsys)
    assert code == 1 and "none was given" in said and church.records.every(on="service") == []
    church.kit(*given, capsys=capsys)
    (folder / "answer.json").write_text('{"date": "2026-12-27", "name": "Morning worship", "custom-theme": null}', encoding="utf-8")
    # An answer for one day is never taken for another.
    code, said = church.kit("start", "typed", "--date", "2027-01-03", capsys=capsys)
    assert code == 1 and church.records.every(on="service") == []
    church.kit(*given, capsys=capsys)
    (folder / "answer.json").write_text('{"date": "2026-12-27", "name": "Morning worship", "custom-theme": null}', encoding="utf-8")
    code, said = church.kit(*given, capsys=capsys)
    assert code == 0 and "1 new" in said, said
    (record,) = church.records.on_date("service", "2026-12-27")
    assert gave(record, "name")["by"] == "agent" and "from" not in record
    assert church.records.on_date("service", "2026-12-28") == []


def test_a_service_read_by_the_agent_through_a_provider_is_a_copy_of_it(church, capsys):
    services(church)
    church.write("custom/providers/planner/provider.toml", """title = "The planner"
about = "Where services are planned."
[services.service-planning]
title = "Service planning"
about = "Services."
[services.service-planning.actions.read]
about = "Read one."
[[ways]]
name = "website"
kind = "agent"
about = "By hand."
""")
    church.write("custom/providers/planner/website.md", "Sign in.\n\n## service-planning.read\n\nOpen the day.\n\n## Check\n\nLook.\n")
    church.write("config/custom-planner.toml", 'way = "website"\n')
    church.write("config/custom-from-planner.toml", 'provider = "custom-planner"\n')  # the kit has another that offers this
    church.own_tool("from-planner", 'task = "custom-fetch"\nkind = "provider"\nthrough = "service-planning.read"\ntitle = "From the planner"\nabout = "F."\n[takes.date]\nabout = "Day."\n',
                    prompt="Copy the service as it is written.")
    church.flow("services", SERVICES.replace("custom-fetch-it", "custom-from-planner"))
    folder = church.home / "work/_kit/fetch"
    for turn, name in enumerate(("Morning worship", "Lessons and carols")):  # renamed there in between
        code, said = church.kit("start", "services", "--date", "2026-12-27", capsys=capsys)
        job = (folder / "job.md").read_text(encoding="utf-8")
        assert "Open the day." in job and "Copy the service" in job and "`source`" in job, said
        (folder / "answer.json").write_text(json.dumps({"date": "2026-12-27", "name": name, "source": {"id": "7"}}), encoding="utf-8")
        code, said = church.kit("start", "services", "--date", "2026-12-27", capsys=capsys)
        assert code == 0 and ("1 new" if turn == 0 else "0 new, 1 updated") in said, said
        church.kit("go", capsys=capsys)
    (record,) = church.records.every(on="service")
    assert record["name"] == "Lessons and carols" and record["from"]["at"] == "custom-planner" and record["custom-checked"]


def test_a_finished_service_that_changed_at_its_source_is_open_again_and_an_unchanged_one_is_not(church, capsys):
    services(church)
    day = (church.days.now().date() + timedelta(days=7)).isoformat()  # still to come: one whose day is over is not opened again
    ref = f"service/{day}-morning-worship"
    church.write("planner.json", json.dumps({"date": day, "name": "Morning worship"}))
    church.kit("start", "services", "--date", day, capsys=capsys)
    church.kit("go", capsys=capsys)
    assert ended(church.records.read(ref)) and church.records.read(ref)["custom-checked"] == "Morning worship"
    church.kit("start", "services", "--date", day, capsys=capsys)
    assert ended(church.records.read(ref))  # nothing changed
    church.write("planner.json", json.dumps({"date": day, "name": "Lessons and carols"}))
    church.kit("start", "services", "--date", day, capsys=capsys)
    assert not ended(church.records.read(ref))
    assert "the name changed" in church.kit("next", capsys=capsys)[1]
    church.kit("go", capsys=capsys)
    record = church.records.read(ref)
    assert record["custom-checked"] == "Lessons and carols" and ended(record)


def test_a_tool_may_say_not_yet_and_is_tried_again_and_it_is_no_failure(church, capsys):
    retreats(church)
    church.own_tool("write", WRITE_TOOL, "from kit import ROOT, runner\ndef run(job):\n    if not (ROOT / 'came').exists():\n"
                    "        raise runner.NotYet('the list has not come')\n    return {'custom-packing': 'A coat.'}\n")
    church.kit("start", "retreats", "--title", "Spring", "--date", "2026-05-01", capsys=capsys)
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and "not yet: the list has not come" in said and "did not finish" not in said and "ran 0 steps" in said, said
    assert "later   write" in (said := church.kit("next", capsys=capsys)[1]) and "not yet: the list has not come" in said
    assert "has not come" not in church.records.path_for("custom-retreat/spring").read_text()  # said in work/, never in the record
    church.write("came", "")
    assert "ran 1 steps" in church.kit("go", capsys=capsys)[1]
    assert "later" not in church.kit("next", capsys=capsys)[1]


def test_next_says_which_service_to_come_has_a_sermon_nobody_has_begun(church, capsys):
    church.flow("sunday", 'title = "S"\n[steps.plan]\ntool = "plan"\n')
    line = {"label": "Sermon", "kind": "sermon"}
    for day, lines in (("2099-01-04", [line]), ("2099-01-11", [{"label": "Hymn", "kind": "song"}]), ("2020-01-05", [line])):
        church.records.save(church.records.new("service", f"{day}-morning", date=day, name="Morning", lines=lines))
    said = church.kit("next", capsys=capsys)[1]
    assert "churchkit start sunday --date 2099-01-04" in said and "2099-01-11" not in said and "2020-01-05" not in said, said
    church.kit("start", "sunday", "--date", "2099-01-04", capsys=capsys)
    assert "no sermon is begun" not in church.kit("next", capsys=capsys)[1]
