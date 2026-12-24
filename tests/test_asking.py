"""What a person is told when they are asked for a yes, and when a yes counts."""

import json

import pytest

from test_changes import ID, posted, sunday, where  # noqa: F401  (sunday is a fixture)

WHY = "It was passed before, and the title, wording and picture changed since. That yes does not count: ask again."


def test_why_an_approval_is_asked_again_is_said_wherever_it_is_shown(sunday, capsys):  # noqa: F811
    sunday.kit("go", capsys=capsys)
    assert "does not count" not in sunday.kit("next", capsys=capsys)[1]
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    assert "The yes that was given does not count for it" in sunday.kit("set", ID, "title", "The Vine", capsys=capsys)[1]
    assert WHY in sunday.kit("go", capsys=capsys)[1]
    code, said = sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "that yes does not count" in said and "--seen" in said, said
    for command in (("next",), ("next", ID), ("show", ID), ("do", ID, "approve")):
        assert WHY in (said := sunday.kit(*command, capsys=capsys)[1]), said
    from kit import draw

    look, words = draw.standing(sunday.flows.get("sunday"), sunday.records.read(ID))["approve"]
    assert look == "person" and "asked afresh: the title, wording and picture changed since the last yes" in words
    assert sunday.kit("map", ID, capsys=capsys)[0] == 0
    # Refused once: the question has now been put about what is there.
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0


def test_a_yes_to_what_was_there_before_is_refused_once_and_says_what_changed(sunday, capsys):  # noqa: F811
    sunday.kit("go", capsys=capsys)
    sunday.kit("next", capsys=capsys)  # the question is put
    code, said = sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    assert "the question at 'approve' is out, and the title changed since it was put. It must be asked afresh" in said, said
    sunday.kit("go", capsys=capsys)
    assert "changed since the question was put, so it must be asked afresh" in sunday.kit("next", capsys=capsys)[1]
    code, said = sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "The title, wording and picture changed since the question was put" in said and where(sunday)["approve"] == "ready", said
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0
    # Told that they have seen it, it is not refused.
    sunday.kit("set", ID, "title", "The Gate", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", "--seen", capsys=capsys)[0] == 0


def test_a_yes_to_what_is_still_there_counts(sunday, capsys):  # noqa: F811
    sunday.kit("go", capsys=capsys)
    sunday.kit("next", capsys=capsys)
    sunday.kit("set", ID, "description", "Shown nowhere.", capsys=capsys)
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0


def test_words_a_person_wrote_are_named_at_the_approval_when_the_title_changes(sunday, capsys):  # noqa: F811
    sunday.kit("go", capsys=capsys)
    sunday.kit("set", ID, "wording", json.dumps({"youtube": {"title": "The Good Shepherd", "words": "Mine."}}), capsys=capsys)
    assert "a person's" not in sunday.kit("next", capsys=capsys)[1]
    sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    old = "tell them as you ask: the words for youtube are a person's, and the title changed since they were given"
    for command in (("next",), ("do", ID, "approve"), ("show", ID)):
        said = sunday.kit(*command, capsys=capsys)[1]
        assert old in said and f"uv run kit set {ID} wording" in said and "facebook are a person's" not in said, said
    # It is theirs to decide: it stops nothing.
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    assert posted(sunday) == ["youtube: The Good Shepherd", "facebook: The Vine"]


def test_new_words_from_the_person_settle_it(sunday, capsys):  # noqa: F811
    words = lambda title: json.dumps({"youtube": {"title": title, "words": "Mine."}})
    sunday.kit("go", capsys=capsys)
    sunday.kit("set", ID, "wording", words("The Good Shepherd"), capsys=capsys)
    sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    sunday.kit("set", ID, "wording", words("The Good Shepherd"), capsys=capsys)  # the same again: right as they are
    assert "a person's" not in sunday.kit("next", capsys=capsys)[1]


def test_what_was_made_before_0_7_0_is_named_and_not_made_again(sunday, capsys):  # noqa: F811
    sunday.kit("go", capsys=capsys)
    record = sunday.records.read(ID)
    for entry in record["flow"]["steps"].values():
        entry.pop("showed", None)
    sunday.records.save(record)
    assert "0.7.0" not in sunday.kit("next", capsys=capsys)[1]
    sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    said = sunday.kit("next", capsys=capsys)[1]
    for step in ("slide", "words"):
        assert f"{step} was done before ChurchKit 0.7.0, and the title changed since then" in said, said
        assert f"uv run kit do {ID} {step} --again" in said
    assert where(sunday)["approve"] == "ready"
    sunday.kit("do", ID, "slide", "--again", capsys=capsys)
    said = sunday.kit("next", capsys=capsys)[1]
    assert "slide was done before" not in said and "words was done before" in said, said


@pytest.mark.parametrize("after, waits", [('["send"]', False), ('["slide"]', True)])
def test_only_a_pause_before_the_step_that_publishes_keeps_a_sermon_off_the_website(church, after, waits):
    church.flow("s", f'title = "S"\n[steps.slide]\ntool = "slide-plain"\n[steps.look]\npause = "Look at the page."\nafter = {after}\n'
                f'[steps.send]\ntool = "send"\nafter = {"[\"look\"]" if waits else "[\"slide\"]"}\n')
    assert church.flows.unapproved(church.sermon(flow="s")) == ("look" if waits else "")
