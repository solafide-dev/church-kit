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
    for _ in range(2):  # however often it is run
        code, said = sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
        assert code == 1 and "that yes does not count" in said and "--seen" in said, said
    for command in (("next",), ("next", ID), ("show", ID), ("do", ID, "approve")):
        assert WHY in (said := sunday.kit(*command, capsys=capsys)[1]), said
    from kit import draw

    look, words = draw.standing(sunday.flows.get("sunday"), sunday.records.read(ID))["approve"]
    assert look == "person" and "asked afresh: the title, wording and picture changed since the last yes" in words
    assert sunday.kit("map", ID, capsys=capsys)[0] == 0
    # The question has now been put about what is there.
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0


def test_a_yes_to_what_was_there_before_is_refused_until_the_question_is_put_anew(sunday, capsys):  # noqa: F811
    sunday.kit("go", capsys=capsys)
    sunday.kit("next", capsys=capsys)  # the question is put
    code, said = sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    assert "the question at 'approve' is out, and the title changed since it was put. It must be asked afresh" in said, said
    sunday.kit("go", capsys=capsys)
    for _ in range(3):
        code, said = sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
        assert code == 1 and "The title, wording and picture changed since the question was put" in said and where(sunday)["approve"] == "ready", said
    assert "changed since the question was put, so it must be asked afresh" in sunday.kit("next", capsys=capsys)[1]
    assert "must be asked afresh" not in sunday.kit("next", capsys=capsys)[1]  # it has been put, about what is there now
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
                f'[steps.send]\ntool = "save"\nafter = {"[\"look\"]" if waits else "[\"slide\"]"}\n')
    assert church.flows.unapproved(church.sermon(flow="s")) == ("look" if waits else "")


def test_go_puts_the_first_question_and_never_a_new_one(sunday, capsys):  # noqa: F811
    """`go` may run on a schedule, with nobody reading what it prints."""
    assert f"uv run kit next {ID}` says what to ask" in sunday.kit("go", capsys=capsys)[1]
    sunday.kit("set", ID, "wording", json.dumps({"youtube": {"title": "T", "words": "New words nobody saw."}}), capsys=capsys)
    sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    for _ in range(2):
        assert "must be asked afresh" in sunday.kit("go", capsys=capsys)[1]
        assert sunday.kit("map", ID, capsys=capsys)[0] == 0
        assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 1
    sunday.kit("go", capsys=capsys)
    assert posted(sunday) == []
    sunday.kit("next", ID, capsys=capsys)
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0


@pytest.mark.parametrize("look", [("next",), ("next", ID), ("show", ID), ("do", ID, "approve")])
def test_a_question_shown_with_what_changed_is_a_new_one(sunday, capsys, look):  # noqa: F811
    sunday.kit("go", capsys=capsys)
    sunday.kit("set", ID, "summary", "Better, before anyone was asked.", capsys=capsys)
    sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    assert "The title, wording and picture changed" in sunday.kit(*look, capsys=capsys)[1]
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0


def test_a_question_that_was_out_before_the_kit_kept_note_of_it(sunday, capsys):  # noqa: F811
    """Asked under 0.6.12, or on another machine: what is there when something is changed is what was asked."""
    sunday.kit("go", capsys=capsys)
    (sunday.home / "work" / ID / "notes.json").unlink()
    sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 1


def test_a_step_done_by_hand_that_brings_the_pause_up_puts_the_question(sunday, capsys):  # noqa: F811
    sunday.kit("do", ID, "slide", capsys=capsys)
    sunday.kit("do", ID, "words", capsys=capsys)
    sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    sunday.kit("do", ID, "slide", capsys=capsys)
    sunday.kit("do", ID, "words", capsys=capsys)
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 1


def test_a_pause_is_spared_only_from_steps_after_it(sunday, capsys):  # noqa: F811
    """A step that is neither before nor after the pause changes the title: it is asked again."""
    from test_changes import own

    own(sunday, "retitle", "from kit import ROOT\ndef run(job):\n    return {'title': (ROOT / 'new').read_text()}\n",
        needs=["date"], changes=["title"], shows=["description"])
    sunday.flow("sunday", 'title = "S"\nexpects = ["title", "date", "recording", "summary"]\n[steps.retitle]\ntool = "custom-retitle"\n'
                '[steps.level]\ntool = "custom-level"\n[steps.approve]\npause = "The title."\nafter = ["level"]\n[steps.words]\ntool = "custom-words"\nafter = ["approve"]\n'
                '[steps.youtube]\ntool = "custom-post"\nwith = { place = "youtube" }\nafter = ["approve", "words"]\n')
    sunday.write("new", "Grace")
    sunday.kit("do", ID, "retitle", capsys=capsys)
    sunday.kit("do", ID, "level", capsys=capsys)
    sunday.kit("next", capsys=capsys)
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0
    sunday.write("new", "Something else entirely")
    sunday.kit("set", ID, "description", "D", capsys=capsys)  # the step is open again
    assert "That yes does not count" in sunday.kit("go", capsys=capsys)[1]
    assert sunday.records.read(ID)["title"] == "Something else entirely" and posted(sunday) == []


READ = '[steps.read]\ntool = "read-transcript"\n'
APPROVE = '[steps.approve]\npause = "Look."\nafter = ["read"]\n'
SITE = 'title = "S"\nexpects = ["title", "date", "transcript"]\n' + READ + '%s[steps.publish]\ntool = "save"\nafter = ["%s"]\n'


def read_only(church, *steps, **flow):
    """A sermon on the flow "site" that can only be read, with these steps done."""
    record = church.sermon(flow="site", transcript=True, summary="S")
    record["filled"]["summary"] = {"by": "agent", "tool": "read-transcript", "at": "2026-03-08T18:00:00+00:00"}
    record["flow"].update(steps={s: {"at": "2026-03-08T18:00:00+00:00", "by": "tool"} for s in steps}, **flow)
    church.records.save(record)
    return lambda: church.records.is_public(church.records.read(ID))


@pytest.mark.parametrize("command", [("unset", ID, "summary"), ("join", "site", ID)])
@pytest.mark.parametrize("finished", [True, False])
def test_a_page_stays_when_its_sermon_is_opened_again(church, capsys, command, finished):
    church.flow("site", SITE % (APPROVE, "approve"))
    done = ("read", "approve", "publish") if finished else ("read", "approve")
    shown = read_only(church, *done, **({"finished": "2026-03-08T19:00:00+00:00"} if finished else {}))
    assert shown()
    code, said = church.kit(*command, capsys=capsys)
    assert code == 0 and shown() and "website" not in said, said
    steps = church.flows.state(church.flows.get("site"), church.records.read(ID))
    assert steps["approve"]["state"] != "done"  # and its questions are open


def test_the_command_that_takes_a_page_off_the_website_says_so(church, capsys):
    church.flow("site", SITE % (APPROVE, "approve"))
    shown = read_only(church, "read")
    church.kit("next", capsys=capsys)
    assert church.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0 and shown()
    code, said = church.kit("set", ID, "title", "The Vine", capsys=capsys)
    assert "its page comes off the website until someone says yes at 'approve'" in said and not shown(), said
    church.kit("next", capsys=capsys)
    assert church.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0 and shown()
    assert "comes off the website, because it is hidden" in church.kit("set", ID, "hidden", "true", capsys=capsys)[1]
    church.kit("set", ID, "hidden", "false", capsys=capsys)
    assert "comes off the website until it has a title, a date" in church.kit("unset", ID, "transcript", capsys=capsys)[1]
    # One never approved is held back when it could first be read.
    record = church.sermon("2026-03-15-the-gate", flow="site")
    words = church.home / "words.json"
    words.write_text(json.dumps({"model": "t", "duration": 9.0, "segments": [[0.0, 4.0, "Good morning."]]}))
    said = church.kit("set", record["id"], "transcript", words.read_text(), capsys=capsys)[1]
    assert "its page is held back from the website until someone says yes at 'approve'" in said, said


def test_a_pause_added_after_everything_was_done_is_not_asked(church, capsys):
    church.flow("site", SITE % (APPROVE, "approve"))
    shown = read_only(church, "read", "publish")  # from before the pause, and never noted as finished
    assert shown() and "Nothing is waiting" in church.kit("next", capsys=capsys)[1]
    church.kit("go", capsys=capsys)
    assert church.records.read(ID)["flow"]["finished"] and "Nothing is waiting" in church.kit("next", capsys=capsys)[1]
    shown = read_only(church, "read")  # one part-way through is asked
    assert not shown()


def test_a_step_beside_a_pause_opens_it_again_for_a_detail_only(sunday, capsys):  # noqa: F811
    """What it draws, the person was not shown: the pause does not wait for it."""
    from test_changes import own

    own(sunday, "redraw", "from PIL import Image\ndef run(job):\n    file = job.folder / 's.png'\n"
        "    Image.new('RGB', (64, 36), (1, 2, 3)).save(file)\n    return {'picture': {'file': str(file)}}\n", needs=["title"], changes=["picture"])
    sunday.flow("sunday", 'title = "S"\nexpects = ["title", "recording"]\n[steps.slide]\ntool = "custom-slide"\n[steps.check]\npause = "The slide."\n'
                'after = ["slide"]\n[steps.redraw]\ntool = "custom-redraw"\nafter = ["slide"]\n[steps.words]\ntool = "custom-words"\nafter = ["check"]\n')
    sunday.kit("do", ID, "slide", capsys=capsys)
    if_asked_first = sunday.records.read(ID)
    sunday.kit("next", capsys=capsys)
    assert "picture: saved" in sunday.kit("do", ID, "redraw", capsys=capsys)[1]
    code, said = sunday.kit("pass", ID, "check", "--by", "the pastor", capsys=capsys)  # asked before it, answered after
    assert code == 0, said
    sunday.records.save(if_asked_first)
    (sunday.home / "work" / ID / "notes.json").unlink()
    sunday.kit("do", ID, "slide", "--again", capsys=capsys)
    sunday.kit("next", capsys=capsys)
    sunday.kit("pass", ID, "check", "--by", "the pastor", capsys=capsys)
    assert "picture: saved" in sunday.kit("do", ID, "redraw", capsys=capsys)[1]  # done after the yes
    assert where(sunday)["check"] == "done"
    sunday.kit("do", ID, "slide", "--again", capsys=capsys)  # a step before it opens it again, as ever
    assert where(sunday)["check"] == "ready"


def test_a_page_is_kept_only_by_a_sermon_that_has_one(church, capsys):
    church.flow("old", 'title = "O"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "slide-plain"\n')
    church.flow("site", SITE % (APPROVE, "approve"))
    church.sermon(flow="old")
    record = church.records.read(ID)
    record["flow"]["finished"] = "2026-03-08T19:00:00+00:00"
    church.records.save(record)
    assert not church.records.is_public(record)  # nothing to play or to read
    church.kit("join", "site", ID, capsys=capsys)
    assert "page" not in church.records.read(ID)["flow"]
    words = json.dumps({"model": "t", "duration": 9.0, "segments": [[0.0, 4.0, "Good morning."]]})
    assert "held back" in church.kit("set", ID, "transcript", words, capsys=capsys)[1]
    assert not church.records.is_public(church.records.read(ID))


def test_a_question_that_was_put_keeps_the_sermon_open(church, capsys):
    church.flow("site", SITE % (APPROVE, "approve"))
    read_only(church, "publish")  # the reading is still to do when the pause is added
    flow = church.flows.get("site")
    record = church.records.read(ID)
    church.flows.put_question(flow, flow.steps["approve"], record)
    record["flow"]["steps"]["read"] = {"at": "2026-03-08T18:00:00+00:00", "by": "agent"}
    church.records.save(record)
    church.kit("go", capsys=capsys)
    assert "finished" not in church.records.read(ID)["flow"]
    assert "ready   approve" in church.kit("next", capsys=capsys)[1]
    assert church.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0
    church.kit("go", capsys=capsys)
    assert church.records.read(ID)["flow"]["finished"]
