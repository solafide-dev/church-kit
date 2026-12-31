"""`churchkit map people`: who is who, and who gets asked what, as two pictures and in words. Everybody here is made up."""

import pytest
from PIL import Image

from tests.test_people import FLOW, ID, agree, begin, folk  # noqa: F401 (a fixture)

NEXT = 'no_answer = [{ after = "3 hours", way = "next" }, { after = "1 day", who = { title = "admin" } }]'


def said(church):
    code, words = church.do("map", "people")
    assert code == 0, words
    return words


def blocks(church):
    """What is said of each question, by its first line."""
    from kit import people_picture

    return {b.splitlines()[0]: b for b in people_picture.words_asked().split("\n\n")}


def test_who_is_who_and_how_each_is_reached_with_no_address(folk):
    begin(folk, table='approve = { title = "elder" }\n"order flowers" = { title = "office", then = "do" }\n[counts_as]\npastor = "elder"\n')
    folk.do("people", "add", "Sam Ortiz", "--title", "pastor")
    agree(folk)
    words = said(folk)
    assert "John Carter: elder. Reached by Muse Network, then email." in words
    assert "Sam Ortiz: pastor (counts as elder). There is no way to reach them yet." in words
    assert "Any elder: John Carter, Paul Reed and Sam Ortiz. They may say yes where a question names nobody." in words
    assert "The admin: Ada Vale. They may say yes to how things look; settle a no" in words
    assert "Correct a title, a name or a passage: nobody is named for this" in words
    assert "Order flowers: Any office. The agent does it, and tells the owner. Nobody has the title office." in words
    assert "@" not in words and "example.org" not in words
    mend = words.partition("(for you, and not to send)")[2]
    assert "There is no way to reach Sam Ortiz." in mend and "Correct a title" in mend and "Order flowers" in mend
    for name in ("who-is-who.png", "who-gets-asked.png"):
        with Image.open(folk.home / "work/_kit" / name) as image:
            assert image.width == 1080


def test_a_question_in_several_flows_is_said_once_with_who_says_yes(folk):
    begin(folk, missing='[missing]\nwho = { role = "preacher" }\n')
    folk.flow("midweek", FLOW.format(who="", missing="").replace("Sunday", "Midweek").replace('ask = ["title", "passage"]', 'expects = ["title"]'))
    agree(folk)
    words = said(folk)
    assert words.count("Is it all okay?") == 1 and "Is it all okay? (Midweek; Sunday)" in words
    asked = blocks(folk)["Is it all okay? (Midweek; Sunday)"]
    assert "Any elder says yes. John Carter and Paul Reed." in asked and "The agent tells Ada Vale, once. They may settle it." in asked
    details = blocks(folk)["What are the title and the Bible passage? (Sunday)"]
    assert "The preacher." in details and "yes" not in details


def test_what_comes_when_nobody_answers(folk):
    begin(folk, who='who = { title = "elder" }\n' + NEXT, table='settle = { title = "elder" }\n')
    lines = blocks(folk)["Is it all okay? (Sunday)"].splitlines()
    assert lines[2:] == ["No answer in 3 hours: They are asked again, another way. Only John Carter has one.", "No answer in 1 day: The admin is asked. Ada Vale.",
                         "Still no answer in 1 day: The agent tells John Carter, once. They may settle it. Until then it waits. No answer is never a yes."]
    folk.do("people", "change", "john-carter", "--at-once")
    lines = blocks(folk)["Is it all okay? (Sunday)"].splitlines()
    assert lines[2:4] == ["No answer in 3 hours: They would be asked again, another way. But nobody has one.", "Right away: The admin is asked. Ada Vale."]


def test_who_is_told_is_who_the_kit_really_tells(folk):
    from kit import asking

    begin(folk, table='approve = { title = "deacon" }\nsettle = { title = "elder" }\n')
    asked = blocks(folk)["Is it all okay? (Sunday)"]
    assert "Nobody has the title deacon." in asked and "Right away: The agent tells John Carter, once." in asked
    flow = folk.flows.get("sunday")
    really = " ".join(asking.lines(flow, flow.steps["approve"], folk.records.read(ID), "approve"))
    assert "tell John Carter, once" in really


@pytest.mark.parametrize("who, first, lacks", [
    ('who = { title = "elder" }\nyes = 3', "Three elders say yes.", "There aren't enough people who can say yes to this."),
    ('who = { person = "Nora Quill" }', "Nora Quill says yes.", "Nora Quill isn't written down, so there is no way to ask them."),
    ('who = { title = "elder" }\nin_turn = "1 day"', "One after the other, 1 day each.", ""),
    ('who = { role = "media" }', "Whoever does media that day says yes.", ""),
])
def test_who_cannot_be_asked_is_pointed_out_and_what_hangs_on_a_day_is_not_guessed(folk, who, first, lacks):
    begin(folk, who=who)
    asked = blocks(folk)["Is it all okay? (Sunday)"]
    assert first in asked and (lacks in asked if lacks else "There is no way" not in asked and "Nobody has" not in asked)
    assert ("Right away: The agent tells Ada Vale" in asked) is bool(lacks)
    assert ("3 days after the last was asked" in asked) is ("in_turn" in who)
    assert "Mia Lund" not in asked  # who does media, only that day's order of service says


def test_where_nobody_is_named_it_says_so_and_no_more(church, capsys):
    church.flow("sunday", 'title = "Sunday"\nexpects = ["title", "wording", "recording"]\n[steps.look]\ntool = "transcribe"\n[steps.ok]\npause = "Good?"\nafter = ["look"]\n[steps.post]\ntool = "post"\nwith = { place = "spotify" }\nafter = ["look"]\n')
    church.write("flows/bad.toml", 'title = "Bad"\n[steps.a\n')
    code, words = church.kit("map", "people", capsys=capsys)
    assert code == 0 and "Nobody is written down yet" in words and "Whoever the agent asks says yes." in words and "The agent tells" not in words
    assert "Who's who" not in words and "One clear no" not in words
    assert "Sunday: Goes out without a yes: Spotify." in words and "What “bad” asks isn't here, since there is a mistake in its file." in words


def test_peoples_names_stay_out_of_everything_that_is_saved(folk):
    begin(folk)
    folk.do("flows", "write")
    files = lambda: {p: p.read_bytes() for p in folk.home.rglob("*") if p.is_file() and "work" not in p.relative_to(folk.home).parts}
    before = files()
    assert "never" in said(folk) and "John Carter" in said(folk)
    assert files() == before
    assert not any("John Carter" in p.read_text(encoding="utf-8") for p in (folk.home / "flows").rglob("*.md"))


def test_a_flow_that_is_called_people_can_still_be_shown(church, capsys):
    church.flow("people", 'title = "New people"\non = "church"\n[steps.ask]\npause = "Did they get a mug?"\n')
    assert "who gets asked what" in church.kit("map", "people", capsys=capsys)[1]
    assert "map-people.png\na picture of the flow people" in church.kit("map", "flows/people", capsys=capsys)[1]
