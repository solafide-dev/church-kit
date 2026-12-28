"""Looking after a church's flows: all of them in one look, those that look left over, keeping one,
putting one away and taking it back, and what is noted of a step that a flow no longer has."""

import json

FLOW = 'title = "{title}"\nexpects = ["title"]\n[steps.look]\ntool = "custom-look"\n[steps.approve]\npause = "Yes?"\nafter = ["look"]\n{more}'
OLD = "2026-01-04T12:00:00+00:00"


def looks(church, *names, more=""):
    church.write("custom/tasks/look.json", json.dumps({"title": "Look", "about": "Look.", "needs": ["title"]}))
    church.own_tool("look", 'task = "custom-look"\nkind = "program"\ntitle = "Look"\nabout = "Look."\n', "def run(job):\n    return {}\n")
    for name in names:
        church.flow(name, FLOW.format(title=name.title(), more=more))


def ran(church, flow, name, at):
    """A sermon that finished a flow at a time."""
    church.sermon(name, title=name.title(), date="2026-01-04")
    record = church.records.read(name)
    church.history.add(record, "finished", at=at, flow=flow, steps=["look", "approve"])
    church.records.save(record)


def of(church, name):
    from kit import overview

    return next(s for s in overview.seen() if s.flow.name == name)


def test_all_flows_in_one_look_as_a_picture_and_in_words(church, capsys):
    looks(church, "weekly")
    ran(church, "weekly", "a", OLD)
    church.sermon("b", flow="weekly", title="Bread", date="2026-01-11")
    code, said = church.kit("map", capsys=capsys)
    assert code == 0 and (church.home / "work/_kit/map-all.png").exists()
    assert "Weekly." in said and "January 4" in said and "Bread" in said and "Still needed?" not in said
    code, said = church.kit("flows", capsys=capsys)
    assert said.index("uv run kit map") < said.index("weekly ")  # the way to the picture comes first
    church.kit("flows", "write", capsys=capsys)
    for page in ("flows/README.md", "flows/weekly.md"):
        assert "uv run kit map" in (church.home / page).read_text(encoding="utf-8")


def test_what_looks_left_over_is_asked_about_once(church, capsys):
    looks(church, "weekly", "once")
    ran(church, "once", "a", OLD)
    ran(church, "weekly", "b", "2026-02-01T12:00:00+00:00")
    ran(church, "weekly", "c", "2026-02-08T12:00:00+00:00")
    assert of(church, "weekly").why == []
    why = " ".join(of(church, "once").why)
    assert "used once" in why and "the same steps" in why
    code, said = church.kit("flows", capsys=capsys)
    assert "once: It was used once" in said and "flows keep once" in said
    assert "Still needed? Once." in church.kit("map", capsys=capsys)[1]
    assert church.kit("flows", "keep", "once", capsys=capsys)[0] != 0  # it is the church's to say
    assert church.kit("flows", "keep", "once", "--by", "the pastor", capsys=capsys)[0] == 0
    assert "left over" not in church.kit("flows", capsys=capsys)[1] and "Still needed?" not in church.kit("map", capsys=capsys)[1]


def test_a_new_flow_and_one_in_use_are_not_left_over(church):
    looks(church, "weekly", "new")
    ran(church, "weekly", "a", OLD)
    ran(church, "weekly", "b", OLD)
    assert of(church, "new").why == []  # nobody can tell that it has been here long
    church.sermon("c", flow="new", title="C", date="2026-01-18")
    assert of(church, "new").why == []


def test_a_flow_is_put_away_only_when_nothing_is_left_on_it_and_comes_back(church, capsys):
    looks(church, "weekly", "once")
    ran(church, "once", "a", OLD)
    church.sermon("b", flow="once", title="Bread", date="2026-01-11")
    church.kit("go", capsys=capsys)
    code, said = church.kit("flows", "away", "once", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "Bread" in said and "approve" in said and "uv run kit leave once b" in said and (church.home / "flows/once.toml").exists()
    assert church.kit("leave", "once", "b", capsys=capsys)[0] == 0
    line = church.history.lines(church.records.read("b"), "left")[-1]
    assert line["flow"] == "once" and line["steps"] == ["look"]  # what was done there is still known
    church.kit("flows", "write", capsys=capsys)
    code, said = church.kit("flows", "away", "once", "--by", "the pastor", capsys=capsys)
    assert code == 0, said
    assert not (church.home / "flows/once.toml").exists() and not (church.home / "flows/once.md").exists() and (church.home / "flows/put-away/once.toml").exists()
    assert "finished the flow once" in church.kit("show", "a", capsys=capsys)[1]
    said = church.kit("check", capsys=capsys)[1]
    assert "once.toml" not in said and "the flow 'once'" not in said, said
    assert "put away: once" in church.kit("flows", capsys=capsys)[1]
    assert "flows back once" in str(church.kit("start", "once", capsys=capsys)[1])
    code, said = church.kit("flows", "back", "once", "--by", "the pastor", capsys=capsys)
    assert code == 0 and (church.home / "flows/once.toml").exists() and (church.home / "flows/once.md").exists()
    assert of(church, "once").why == []  # they wanted it back


def test_a_step_that_was_taken_out_is_settled_and_its_yes_stays_known(church, capsys):
    """Issue 3: a pause added for a trial and taken out again warned at every check."""
    looks(church, "weekly", more='[steps.trial]\npause = "Is the trial right?"\nafter = ["approve"]\n[steps.last]\npause = "Done?"\nafter = ["trial"]\n')
    church.sermon("a", flow="weekly", title="A", date="2026-01-04")
    church.kit("go", capsys=capsys)
    for step in ("approve", "trial"):
        assert church.kit("pass", "a", step, "--by", "the pastor", "--note", "Good.", capsys=capsys)[0] == 0
    looks(church, "weekly", more='[steps.last]\npause = "Done?"\nafter = ["approve"]\n')
    said = church.kit("check", capsys=capsys)[1]
    assert "notes a step 'trial'" in said and "uv run kit flows tidy weekly" in said
    code, said = church.kit("flows", "tidy", "weekly", capsys=capsys)
    assert code == 0 and "a: trial" in said
    assert "trial" not in church.kit("check", capsys=capsys)[1]
    record = church.records.read("a")
    assert set(church.progress.steps(record, "weekly")) >= {"look", "approve"} and "trial" not in church.progress.steps(record, "weekly")
    line = church.history.lines(record, "left")[-1]
    assert line["approved"][0]["step"] == "trial" and line["approved"][0]["by"] == "the pastor" and line["approved"][0]["note"] == "Good."
    assert "trial passed by the pastor" in church.kit("show", "a", capsys=capsys)[1]
    assert "Nothing is noted" in church.kit("flows", "tidy", "weekly", capsys=capsys)[1]


def test_taking_one_off_a_flow_keeps_the_yes_it_had(church, capsys):
    looks(church, "weekly", more='[steps.last]\npause = "Done?"\nafter = ["approve"]\n')
    church.sermon("a", flow="weekly", title="A", date="2026-01-04")
    church.kit("go", capsys=capsys)
    church.kit("pass", "a", "approve", "--by", "the pastor", capsys=capsys)
    church.kit("leave", "weekly", "a", capsys=capsys)
    assert "approve passed by the pastor" in church.kit("show", "a", capsys=capsys)[1]
