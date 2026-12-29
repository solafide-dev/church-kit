"""People, their titles and ways, the roles of a day, whom a pause asks, and who may do what.
Everybody here is made up, with addresses at example.org."""

import json
from datetime import datetime, timedelta, timezone

import pytest

ID = "2027-01-03-saved-by-grace"
STEP = '[steps.approve]\npause = "The card is right."\nafter = ["look"]\n'
FLOW = '''title = "Sunday"
ask = ["title", "passage"]
{missing}
[steps.look]
tool = "custom-look"
[steps.approve]
pause = "The card is right."
after = ["look"]
{who}
[steps.keep]
tool = "custom-look"
after = ["approve"]
'''


@pytest.fixture
def folk(church, capsys, monkeypatch):
    """A church with an admin, two elders, a preacher and somebody at the media desk, whose repository is private."""
    church.write("custom/tasks/look.json", json.dumps({"title": "Look", "about": "Look.", "needs": ["title"]}))
    church.own_tool("look", 'task = "custom-look"\nkind = "program"\ntitle = "Look"\nabout = "Look."\n', "def run(job):\n    return {}\n")
    monkeypatch.setattr(church.people, "_looked", lambda: church.private_is)
    church.private_is = (True, "grace/church")
    church.capsys = capsys
    church.do = lambda *a: church.kit(*a, capsys=capsys)
    return church


def begin(church, *flows, table='approve = { title = "elder" }\n', **asks):
    """People written down and agreed to, a flow, and a sermon on it with its first step done."""
    church.write("config/who-may.toml", table)
    church.flow("sunday", FLOW.format(who=asks.get("who", ""), missing=asks.get("missing", "")))
    for name, *more in (("Ada Vale", "--title", "admin", "--reach", "chat"), ("John Carter", "--title", "elder", "--reach", "muse-network=John Carter", "--email", "john@example.org"),
                        ("Paul Reed", "--title", "elder", "--email", "paul@example.org"), ("Mia Lund", "--email", "mia@example.org"), ("Tom Hale", "--email", "tom@example.org", "--also", "Pastor Tom")):
        code, said = church.do("people", "add", name, *more)
        assert code == 0, said
    agree(church)
    service = church.records.new("service", "2027-01-03-morning", date="2027-01-03", name="Morning", serving=[{"role": "Media", "names": ["Mia Lund"]}])
    church.records.save(service)
    church.sermon(ID, flow="sunday", title="Saved by Grace", date="2027-01-03", speaker="Pastor Tom", passage="Ephesians 2:8")
    church.do("go")


def agree(church, by="ada-vale", way="chat", words="Yes, all of that."):
    church.do("agree")
    code, said = church.do("agree", "--by", by, "--way", way, "--words", words)
    assert code == 0, said
    return said


def said_by(church, who, said="yes", way="email", words="Good, go ahead.", *more):
    return church.do("answer", ID, "approve", said, "--by", who, "--way", way, "--words", words, *more)


def later(church, monkeypatch, hours):
    real = church.asking._now
    monkeypatch.setattr(church.asking, "_now", lambda: datetime.now(timezone.utc) + timedelta(hours=hours))
    return real


def test_any_elder(folk):
    begin(folk)
    code, said = folk.do("next", ID)
    print(said)
    assert "one yes is enough, from any elder" in said and "john-carter" in said and "example.org" not in said
    code, said = said_by(folk, "ada-vale", way="chat")
    assert code == 1 and "not one of those who are asked" in said
    assert folk.do("asked", ID, "approve", "--of", "john-carter", "--way", "email")[0] == 0
    assert folk.do("asked", ID, "approve", "--of", "paul-reed", "--way", "email")[0] == 0
    print(folk.do("next", ID)[1])
    code, said = said_by(folk, "paul-reed")
    print(said)
    assert code == 0 and "passed" in said and "tell John Carter (by email), who was asked too" in said


def test_a_church_with_nobody_written_down_has_nothing_different(folk):
    folk.flow("sunday", FLOW.format(who="", missing=""))
    folk.sermon(ID, flow="sunday", title="Saved by Grace", date="2027-01-03")
    folk.do("go")
    code, said = folk.do("next", ID)
    assert f"            when it has happened: churchkit pass {ID} approve --by WHO\n" in said and "who may" not in said
    folk.write("config/post.toml", 'visibility = "x"\n')
    assert folk.agreed.changes() == [] and "agree" not in folk.do("next")[1]
    code, said = folk.do("pass", ID, "approve", "--by", "the pastor", "--note", "by email")
    assert said == f"{ID} approve: passed\n"
    line = folk.history.finished(folk.records.read(ID)) or {}
    entry = (line.get("approved") or [None])[0] or folk.steps(folk.records.read(ID))["approve"]
    assert entry["by"] == "the pastor" and not {"answers", "asked_of", "earlier"} & set(entry)
    assert not (folk.home / "data/agreed").exists() and not (folk.home / "data/people").exists()


def test_a_flow_that_names_somebody_is_passed_as_before_while_nobody_is_written_down(folk):
    folk.flow("sunday", FLOW.format(who='who = { title = "elder" }', missing=""))
    folk.sermon(ID, flow="sunday", title="Saved by Grace", date="2027-01-03")
    folk.do("go")
    assert "says whom to ask, and nobody is written down" in folk.do("check")[1]
    assert folk.do("pass", ID, "approve", "--by", "the pastor")[0] == 0


def test_people_without_a_line_for_approving_change_no_pause(folk):
    begin(folk, table="")
    assert "nobody is named for approving yet" in folk.do("check")[1]
    assert "--by WHO" in folk.do("next", ID)[1]
    assert folk.do("pass", ID, "approve", "--by", "the pastor")[1].strip().endswith("passed")


def test_the_first_is_an_admin_and_the_line_about_approving_is_said(folk):
    code, said = folk.do("people", "add", "John Carter", "--title", "elder", "--email", "john@example.org")
    assert code == 1 and "The first person to be written down is the church's admin" in said and not folk.people.any_here()
    code, said = folk.do("people", "add", "Ada Vale", "--title", "admin", "--reach", "chat")
    assert code == 0 and "first admin" in said and "nobody is named for approving yet" in said and "approve = {" in said


def test_a_yes_is_taken_only_from_who_may_by_a_way_that_is_theirs(folk):
    begin(folk)
    for args, why in ((("mia-lund",), "not one of those who are asked"), (("nobody",), "Nobody is written down"), (("paul-reed", "yes", "chat"), "not written down with the way 'chat'"),
                      (("paul-reed", "yes", "email", " "), "in their own words"), (("ada-vale", "settled", "carrier"), "not written down with the way")):
        code, said = said_by(folk, *args)
        assert code == 1 and why in said, said
    code, said = folk.do("pass", ID, "approve", "--by", "the pastor")
    assert code == 1 and "takes the answer of somebody who is written down" in said
    assert folk.do("pass", ID, "approve", "--by", "John Carter", "--way", "email", "--words", "Ship it")[1].strip().endswith("passed")
    (entry,) = folk.history.finished(folk.records.read(ID))["approved"] if folk.history.finished(folk.records.read(ID)) else [folk.steps(folk.records.read(ID))["approve"]]
    assert entry["by"] == "John Carter" and entry["note"] == "Ship it" and entry["answers"][0]["words"] == "Ship it"


def test_all_the_elders_are_counted_when_the_question_is_put(folk):
    begin(folk, who='who = { title = "elder" }\nyes = "all"')
    folk.do("next", ID)
    folk.do("people", "add", "Sam Oak", "--title", "elder", "--email", "sam@example.org")
    agree(folk)
    said = folk.do("next", ID)[1]
    assert "every elder" in said and "Sam Oak" not in said, said
    assert "1 of 2 that are needed" in said_by(folk, "john-carter")[1]
    assert "passed" in said_by(folk, "paul-reed")[1]


def test_put_afresh_everybody_is_counted_again_and_what_was_said_is_kept_apart(folk):
    begin(folk, who='who = { title = "elder" }\nyes = "all"')
    folk.do("next", ID)
    said_by(folk, "john-carter")
    folk.do("people", "add", "Sam Oak", "--title", "elder", "--email", "sam@example.org")
    agree(folk)
    folk.do("set", ID, "title", "Grace Alone")
    code, said = said_by(folk, "paul-reed")
    assert code == 1 and "changed since the question was put" in said
    said = folk.do("next", ID)[1]
    assert "Sam Oak" in said and "John Carter said yes" not in said
    entry = folk.steps(folk.records.read(ID))["approve"]
    assert entry["earlier"][0]["answers"][0]["name"] == "John Carter" and "answers" not in entry
    for who, needed in (("john-carter", "1 of 3"), ("paul-reed", "2 of 3"), ("sam-oak", "passed")):
        assert needed in said_by(folk, who)[1]


def test_a_yes_to_what_changed_wipes_what_the_others_said_of_the_old(folk):
    begin(folk, who='who = { title = "elder" }\nyes = 2')
    folk.do("next", ID)
    said_by(folk, "john-carter")
    folk.do("set", ID, "title", "Grace Alone")
    code, said = said_by(folk, "paul-reed", "yes", "email", "Better.", "--seen")
    assert code == 0 and "1 of 2" in said, said


def test_one_of_each_takes_two_people(folk):
    begin(folk, who='who = [{ title = "elder" }, { title = "admin" }]\nyes = "each"')
    folk.do("people", "change", "ada-vale", "--title", "elder")
    agree(folk)
    assert "1 of 2" in said_by(folk, "ada-vale", way="chat")[1]
    said = folk.do("next", ID)[1]
    assert "John Carter" in said and "Ada Vale (" not in said  # she is not asked twice
    assert "passed" in said_by(folk, "john-carter")[1]


def test_when_one_person_is_both_and_there_is_nobody_else_it_cannot_be_met_and_the_admin_is_told_once(folk):
    begin(folk, who='who = [{ title = "elder" }, { title = "admin" }]\nyes = "each"')
    for who in ("john-carter", "paul-reed"):
        folk.do("people", "change", who, "--no-title", "elder")
    folk.do("people", "change", "ada-vale", "--title", "elder")
    agree(folk)
    said_by(folk, "ada-vale", way="chat")
    said = folk.do("next", ID)[1]
    assert "tell Ada Vale, once, by chat: it cannot be met as it is written" in said and "2 different people have to say yes, and there are 1" in said, said
    assert folk.do("asked", ID, "approve", "--of", "ada-vale", "--way", "chat", "--told")[0] == 0
    said = folk.do("next", ID)[1]
    assert "once" not in said and "it waits for" in said and "settled" in said
    assert said_by(folk, "john-carter", "settled")[0] == 1
    assert "passed" in said_by(folk, "ada-vale", "settled", "chat", "My word is enough this week.")[1]


def test_any_of_these(folk):
    begin(folk, who='who = { title = ["elder", "admin"] }')
    assert "from any elder, or any admin" in folk.do("next", ID)[1]
    assert "passed" in said_by(folk, "ada-vale", way="chat")[1]


PREACHER = 'who = { role = "preacher" }\nno_answer = [{ after = "3 hours", who = { role = "media" }, to = "find out" }]'


def test_the_preacher_and_after_three_hours_media_to_find_it_out(folk, monkeypatch):
    begin(folk, who=PREACHER)
    said = folk.do("next", ID)[1]
    assert "Tom Hale (preacher that day)" in said and "Mia" not in said, said
    assert said_by(folk, "mia-lund", "found")[0] == 1  # not yet
    folk.do("asked", ID, "approve", "--of", "tom-hale", "--way", "email")
    assert "if nobody answers, from" in folk.do("next", ID)[1]
    later(folk, monkeypatch, 4)
    said = folk.do("next", ID)[1]
    assert "Send now, to find out" in said and "Mia Lund (media that day)" in said and "3 hours ago" in said or "4 hours ago" in said, said
    code, said = said_by(folk, "mia-lund", "yes")
    assert code == 1 and "no yes" in said
    code, said = said_by(folk, "mia-lund", "found", "email", "He says the title is wrong.")
    assert code == 0 and "no yes" in said and "He says the title is wrong" in folk.do("next", ID)[1]
    assert folk.flows.state(folk.flows.get("sunday"), folk.records.read(ID))["approve"]["state"] == "ready"
    assert "passed" in said_by(folk, "tom-hale")[1]


def test_a_role_that_nobody_has_goes_on_at_once(folk):
    begin(folk, who=PREACHER)
    folk.do("unset", ID, "speaker", "--replace")
    said = folk.do("next", ID)[1]
    assert "nobody has the role preacher that day" in said and "Send now, to find out" in said and "Mia Lund" in said, said


def test_a_name_that_is_nobody_yet_is_said_with_the_command(folk):
    begin(folk, who=PREACHER)
    folk.do("set", ID, "speaker", "Guest Speaker")
    assert 'Guest Speaker has the role preacher that day, and is not written down by that name: churchkit people add "Guest Speaker"' in folk.do("next", ID)[1]


def test_when_all_are_through_the_admin_is_told_once_and_silence_is_no_yes(folk, monkeypatch):
    begin(folk, who='who = { title = "elder" }\nno_answer = [{ after = "1 hour", who = { title = "admin" } }]')
    for who in ("john-carter", "paul-reed"):
        folk.do("asked", ID, "approve", "--of", who, "--way", "email")
    later(folk, monkeypatch, 2)
    folk.do("asked", ID, "approve", "--of", "ada-vale", "--way", "chat")
    later(folk, monkeypatch, 5)
    said = folk.do("next", ID)[1]
    assert "tell Ada Vale, once, by chat: everybody was asked, and nobody has answered" in said, said
    folk.do("asked", ID, "approve", "--of", "ada-vale", "--way", "chat", "--told")
    assert ", once," not in folk.do("next", ID)[1]
    assert folk.flows.state(folk.flows.get("sunday"), folk.records.read(ID))["approve"]["state"] == "ready"
    assert "passed" in said_by(folk, "ada-vale", way="chat")[1]  # a fallback who may approve


def test_the_same_people_another_way(folk, monkeypatch):
    begin(folk, who='who = { person = "John Carter" }\nno_answer = [{ after = "1 hour", way = "next" }]')
    assert "by muse-network, then email" in folk.do("next", ID)[1]
    folk.do("asked", ID, "approve", "--of", "john-carter", "--way", "muse-network")
    assert "Ask now" not in folk.do("next", ID)[1]
    later(folk, monkeypatch, 2)
    said = folk.do("next", ID)[1]
    assert "Ask now" in said and "John Carter: by email\n" in said, said


def test_in_turn(folk, monkeypatch):
    begin(folk, who='who = { title = "elder" }\nyes = "all"\nin_turn = "1 day"')
    said = folk.do("next", ID)[1]
    assert "John Carter" in said and "Paul Reed" not in said
    folk.do("asked", ID, "approve", "--of", "john-carter", "--way", "email")
    assert "Paul Reed" not in folk.do("next", ID)[1]
    later(folk, monkeypatch, 25)
    assert "Paul Reed (elder): by email" in folk.do("next", ID)[1]


def test_one_clear_no_holds_it_until_it_is_settled(folk):
    begin(folk, who='who = { title = "elder" }\nyes = 2')
    said_by(folk, "john-carter")
    code, said = said_by(folk, "paul-reed", "no", "email", "Not that picture.")
    assert code == 0 and "held" in said and "tell John Carter (by email), who said yes" in said
    said = folk.do("next", ID)[1]
    assert "A no holds it" in said and "Not that picture." in said and "Ask now" not in said and "Tell John Carter" in said
    assert "a no still holds it" in said_by(folk, "john-carter")[1]
    assert "passed" in said_by(folk, "paul-reed", "yes", "email", "On second thought, fine.")[1]


def test_a_no_is_settled_by_somebody_who_may_or_by_a_new_question(folk):
    begin(folk)
    said_by(folk, "paul-reed", "no")
    folk.do("set", ID, "title", "Grace Alone")
    assert "A no holds it" not in folk.do("next", ID)[1]  # what he said no to is not there any more
    said_by(folk, "paul-reed", "no")
    assert "may not settle it" in said_by(folk, "john-carter", "settled")[1]
    assert "passed" in said_by(folk, "ada-vale", "settled", "chat", "We talked. It stays.")[1]


def test_an_unclear_answer_is_no_yes(folk):
    begin(folk)
    code, said = said_by(folk, "paul-reed", "unclear", "email", "Paul accepted the picture")
    assert code == 0 and "It is no yes" in said
    assert "it is not clear" in folk.do("next", ID)[1]


def test_a_no_after_enough_had_said_yes_holds_what_has_not_gone_out(folk):
    begin(folk)
    text = FLOW.format(who="", missing="").replace('[steps.keep]\ntool = "custom-look"', '[steps.keep]\ntool = "hand-over"')
    folk.flow("sunday", text)
    agree(folk)
    assert "passed" in said_by(folk, "john-carter")[1]
    code, said = said_by(folk, "paul-reed", "no", "email", "Stop, the date is wrong.")
    assert code == 0 and "what has not gone out waits" in said, said
    where = folk.flows.state(folk.flows.get("sunday"), folk.records.read(ID))
    assert where["approve"]["state"] == "ready" and where["keep"]["state"] == "waiting"
    said = folk.do("next", ID)[1]
    assert "Stop, the date is wrong." in said and "John Carter said yes" in said and "A no holds it" in said, said
    assert "passed" in said_by(folk, "paul-reed", "yes", "email", "I misread it. Go.")[1]


def test_a_no_after_it_is_out_says_where_and_to_whom_to_go(folk):
    begin(folk)
    folk.flow("sunday", FLOW.format(who="", missing="").replace('[steps.keep]\ntool = "custom-look"', '[steps.youtube]\ntool = "post"\nwith = { place = "youtube" }'))
    folk.write("config/youtube.toml", 'way = "website"\n')
    agree(folk)
    said_by(folk, "john-carter")
    record = folk.records.read(ID)
    record["posts"] = [{"at": "youtube", "id_there": "abcdefghijk", "when": "2027-01-03T12:00:00+00:00"}]
    folk.records.save(record)
    code, said = said_by(folk, "paul-reed", "no", "email", "Take it down.")
    assert code == 0 and "it is out already: youtube" in said and "Go to Ada Vale (chat)" in said, said


def test_what_is_missing_is_asked_of_whom_the_flow_names(folk):
    begin(folk, missing='[missing]\nwho = { role = "preacher" }\nno_answer = [{ after = "3 hours", who = { role = "media" } }]')
    folk.do("unset", ID, "passage", "--replace")
    said = folk.do("next", ID)[1]
    assert "Tom Hale (preacher that day)" in said and f"kit ask --missing {ID}" in said, said
    code, said = folk.do("ask", "--missing", ID)
    assert code == 0 and "please send the passage" in said and "email: tom@example.org" in said and "Look where an answer came from" in said, said
    assert folk.do("asked", ID, "--missing", "--of", "tom-hale", "--way", "email")[0] == 0
    code, said = folk.do("answer", ID, "--missing", "found", "--by", "tom-hale", "--way", "email", "--words", "Ephesians 2:8")
    assert code == 0 and "put in what they gave" in said
    assert "Tom Hale answered, by email" in folk.do("next", ID)[1]
    assert not [w for w in folk.check.check().warnings if "(missing)" in w]
    folk.do("set", ID, "passage", "Ephesians 2:8")
    assert "Tom Hale" not in folk.do("next", ID)[1]


def test_how_to_ask_gives_the_address_and_asks_for_their_words(folk):
    begin(folk)
    code, said = folk.do("ask", "--at", ID, "approve")
    assert code == 0, said
    assert "Please check this: The card is right." in said and "1. muse-network: John Carter\n2. email: john@example.org" in said
    assert 'and not for "a yes"' in said and "no yes to what is in it" in said and "Getting in to Muse Network" in said and "Getting in to Email" in said
    code, said = folk.do("ask", "--at", ID, "approve", "--of", "paul-reed")
    assert "paul@example.org" in said and "john@example.org" not in said


def test_titles_that_count_as_another_and_a_title_before_a_name(folk):
    begin(folk, table='approve = { title = "elder" }\n[counts_as]\npastor = "elder"\n')
    folk.do("people", "change", "tom-hale", "--title", "pastor", "--no-also", "Pastor Tom")
    agree(folk)
    assert [p.id for p in folk.people.called("Pastor  tom hale")] == ["tom-hale"]
    assert "passed" in said_by(folk, "tom-hale")[1]


def test_all_waits_for_somebody_who_cannot_be_reached_and_not_for_one_who_came_later(folk):
    begin(folk, who='who = { title = "elder" }\nyes = "all"')
    folk.do("people", "add", "Sam Oak", "--title", "elder")
    agree(folk)
    folk.do("set", ID, "title", "Grace Alone")
    folk.do("next", ID)  # the question is put afresh, and Sam is one of all
    assert "1 of 3" in said_by(folk, "john-carter")[1] and "2 of 3" in said_by(folk, "paul-reed")[1]
    said = folk.do("next", ID)[1]
    assert "no way to reach Sam Oak is written down" in said and "tell Ada Vale, once" in said, said
    folk.do("people", "add", "Eli Ash", "--title", "elder")
    folk.do("people", "change", "sam-oak", "--email", "sam@example.org")
    agree(folk)
    assert "Eli Ash (elder)" not in folk.do("next", ID)[1]
    assert "passed" in said_by(folk, "sam-oak")[1]
    folk.do("go")
    assert 'Paul Reed, yes, by email: "Good, go ahead."' in folk.do("show", ID)[1]


def test_every_line_the_guide_shows_is_read_as_it_stands(church):
    """The TOML in docs/people.md, and the lines in its table of wishes."""
    import re
    import tomllib

    from conftest import REPO

    text = (REPO / "docs/people.md").read_text(encoding="utf-8")
    seen = 0
    for block in re.findall(r"^```toml\n(.*?)^```", text, re.S | re.M):
        raw = tomllib.loads(block)
        for name, step in raw.pop("steps", {}).items():
            flow = church.flow("guide", f'title = "G"\n[steps.card]\ntool = "make-card"\n{block}')
            assert not [p for p in flow.problems if name in p] and (flow.steps[name].rule or flow.steps[name].by_agent), flow.problems
            seen += 1
        if "missing" in raw and "ask" in raw:
            flow = church.flow("guide", f'title = "G"\n{block}')
            assert flow.missing.no_answer and not flow.problems
            seen += 1
        elif "from" not in raw and raw:
            assert church.who_may.table(raw).problems == []
            seen += 1
    for lines in re.findall(r"^\| [^|]+ \| (`(?:who|in_turn) = .+?) \|$", text, re.M):
        given = "\n".join(re.findall(r"`([a-z_]+ = [^`]+)`", lines))
        given = given if "who" in given else f'who = {{ title = "elder" }}\n{given}'
        out = []
        assert church.who_may.read_rule(tomllib.loads(given), "x", out) and out == [], lines
        seen += 1
    assert seen >= 12


# What the agent checks itself ---------------------------------------------------------------------------


OUT = """title = "Out"
[steps.look]
tool = "custom-look"
[steps.approve]
pause = "The card is right."
after = ["look"]
[steps.sermon-out]
pause = "The sermon can be watched."
after = ["approve"]
{who}
[steps.keep]
tool = "custom-look"
after = ["sermon-out"]
"""


def test_a_pause_may_say_that_the_agent_checks_it_itself(folk):
    begin(folk)
    folk.flow("sunday", OUT.format(who=""))
    agree(folk)
    folk.do("go")
    said_by(folk, "john-carter")
    code, said = folk.do("pass", ID, "sermon-out", "--by", "the agent")
    assert code == 1 and "`approve` in config/who-may.toml holds for every such pause" in said and 'who = "agent"' in said, said
    folk.flow("sunday", OUT.format(who='who = "agent"'))
    assert "agree" in folk.do("next", ID)[1], "it is a change to a flow, and takes a word"
    agree(folk)
    code, said = folk.do("next", ID)
    assert "sermon-out: you check this yourself. The sermon can be watched." in said and '--by "the agent"' in said and "Ask now" not in said, said
    code, said = folk.do("do", ID, "sermon-out")
    assert "you check this yourself" in said and "when you have looked" in said, said
    code, said = folk.do("pass", ID, "sermon-out", "--by", "the agent", "--note", "It is on the channel.")
    assert code == 0 and "passed" in said, said
    page = folk.flows.page(folk.flows.get("sunday"))
    assert "- **Who:** the agent checks this itself." in page and page.count("the agent checks this itself") == 1


def test_what_the_kit_knows_to_be_untrue_is_not_passed_and_nobody_is_told(folk, monkeypatch):
    """A clip's `who = "agent"` pause that its sermon is out, while the sermon has no yes."""
    begin(folk)
    folk.own_tool("look", 'task = "custom-look"\nkind = "agent"\ntitle = "Look"\nabout = "Look."\nat_approval = "Keep what they say about how it looks."\n', prompt="Look.")
    folk.flow("clips", 'title = "Clips"\non = "clip"\n' + OUT.format(who='who = "agent"').split("\n", 1)[1])
    agree(folk)
    clip = folk.records.new("clip", "2027-01-05-grace", title="Grace", sermon=f"sermon/{ID}")
    done = {"done": "2027-01-04T10:00:00+00:00", "by": "tool"}
    clip.work["flows"] = {"clips": {"look": {**done, "told": ["the sound is quiet"]}, "approve": {**done, "by": "John Carter"}}}
    folk.records.save(clip)
    monkeypatch.setattr(folk.clips, "sermon_of", lambda clip: folk.records.read(ID))
    said = folk.do("next", "clip/2027-01-05-grace")[1]
    assert "you check this yourself" in said and "has not had its own yes yet" in said and "the sound is quiet" in said and "tell them as you ask" not in said, said
    code, said = folk.do("pass", "clip/2027-01-05-grace", "sermon-out", "--by", "the agent", "--note", "It is out.")
    assert code == 1 and "not passed" in said and "has not had its own yes yet" in said, said
    sermon = folk.records.read(ID)
    folk.records.put(sermon, "public", True, by="person")
    folk.records.save(sermon)
    code, said = folk.do("pass", "clip/2027-01-05-grace", "sermon-out", "--by", "the agent", "--note", "It is out.")
    assert code == 0 and "passed" in said and "with what they said" not in said, said


def test_the_agent_never_gives_the_yes_to_what_goes_out(folk):
    begin(folk)

    def as_written(text):
        as_written.last = folk.flows.load(folk.write("flows/sunday.toml", text))

    for text in (OUT.format(who="").replace('pause = "The card is right."', 'pause = "The card is right."\nwho = "agent"'),
                 OUT.format(who='who = "agent"').replace('after = ["approve"]', 'after = ["look"]')):
        as_written(text)
        assert any("only after somebody has said yes" in p for p in as_written.last.problems), text
    as_written(OUT.format(who='who = "agent"\nyes = 2'))
    assert any("asks nobody, so 'yes'" in p for p in as_written.last.problems)
    as_written(OUT.format(who=""))
    assert not as_written.last.steps["sermon-out"].by_agent, "never what is meant when nothing is said"


def test_what_the_agent_checked_is_no_yes_that_a_new_place_goes_by(folk):
    """A posting step that came into the flow after the yes is not let out by the agent's own check after that."""
    begin(folk)
    folk.flow("sunday", OUT.format(who='who = "agent"').split("[steps.keep]")[0] + '[steps.youtube]\ntool = "post"\nafter = ["sermon-out"]\nwith = { place = "youtube" }\n')
    agree(folk)
    folk.do("go")
    said_by(folk, "john-carter")
    path = folk.home / "flows/sunday.toml"
    path.write_text(path.read_text(encoding="utf-8") + '[steps.facebook]\ntool = "post"\nafter = ["sermon-out"]\nwith = { place = "facebook" }\n', encoding="utf-8")
    agree(folk)
    folk.do("pass", ID, "sermon-out", "--by", "the agent")
    now = folk.flows.state(folk.flows.get("sunday"), folk.records.read(ID))
    assert now["facebook"].get("new") == "facebook" and not now["youtube"].get("new"), now


def test_every_command_that_next_prints_for_the_church_as_a_whole_can_be_run_as_printed(folk):
    import re
    import shlex

    begin(folk, table='approve = { title = "elder" }\n"choose the trial mug" = { title = "admin", yes = 1 }\n"paint the hall" = { title = "elder" }\n')
    code, said = folk.do("run", "paint the hall", "--about", "Green.")
    assert code == 1 and "without `yes`" in said and "yes = 1 means that one is enough" in said, said
    assert folk.do("run", "choose the trial mug", "--about", "The blue one, for the welcome table.")[0] == 0
    _, said = folk.do("next")
    seen = []
    for _ in range(4):  # what one prints is typed, and what comes of it is looked at again
        for line in re.findall(r"churchkit ((?:ask|asked|answer|show|next|pass) [^\n(]*church/flow-[^\n(]*)", said):
            typed = [w.replace("their own words", "The blue one is good.") for w in shlex.split(line.split(" (or")[0].strip())]
            typed = ["ada-vale" if w == "WHO" else "chat" if w == "WAY" else w for w in typed]
            if typed in seen:
                continue
            seen.append(typed)
            code, out = folk.do(*typed)
            assert code == 0 and "There is no type" not in out, (typed, out)
            said += "\n" + out
    assert {t[0] for t in seen} >= {"ask", "asked", "answer"}, seen
    record = folk.records.run_of("choose-the-trial-mug")
    assert folk.flows.closed(folk.flows.every()["choose-the-trial-mug"], record) or folk.flows.state(folk.flows.every()["choose-the-trial-mug"], record), seen


def test_a_question_that_is_asked_elsewhere_stands_by_itself(folk):
    begin(folk)
    folk.do("next", ID)
    code, said = folk.do("ask", "--at", ID, "approve")
    assert code == 0 and "stands by itself" in said and "for which church" in said and "A yes with a change in it" in said, said


# By all of their ways at once ------------------------------------------------------------------------------


JOHN = 'who = { person = "John Carter" }\nno_answer = [{ after = "1 day", who = { person = "Paul Reed" } }]'


def asked(folk, way, *more, of="john-carter"):
    return folk.do("asked", ID, "approve", "--of", of, "--way", way, *more)


def test_somebody_is_asked_by_all_of_their_ways_at_once_and_answers_once(folk):
    begin(folk, who=JOHN)
    assert "by muse-network, then email" in folk.do("next", ID)[1], "one after the other, where nothing is said"
    assert folk.do("people", "change", "john-carter", "--at-once")[0] == 0
    assert "muse-network and email, at the same time" in folk.do("people")[1] and not folk.agreed.changes(), "no title and no address: it takes no word"
    code, said = folk.do("next", ID)
    assert "John Carter: by muse-network and email, at the same time" in said and "--way muse-network" in said and "--way email" in said, said
    job = folk.do("ask", "--at", ID, "approve")[1]
    assert "By each of these, now" in job and "john@example.org" in job and "muse-network: John Carter" in job, job
    assert asked(folk, "muse-network")[0] == 0
    said = folk.do("next", ID)[1]
    assert "asked John Carter by muse-network" in said and "Ask now:\n              John Carter: by email" in said, said
    assert asked(folk, "email")[0] == 0
    said = folk.do("next", ID)[1]
    assert "asked John Carter by muse-network and email" in said and "Ask now" not in said, said
    code, said = said_by(folk, "john-carter", way="email")
    assert code == 0 and "passed" in said and "say so to John Carter by muse-network too" in said and "Answered by email, nothing more to do" in said, said
    entry = folk.records.read(ID).work["flows"]["sunday"]["approve"]
    assert entry["by"] == "John Carter" and [a["way"] for a in entry["asked_of"]] == ["muse-network", "email"]


def test_two_ways_are_one_person_where_two_yeses_are_needed(folk):
    begin(folk, who='who = { title = "elder" }\nyes = 2')
    folk.do("people", "change", "john-carter", "--at-once")
    for way in ("muse-network", "email"):
        asked(folk, way)
    said_by(folk, "john-carter", way="muse-network")
    code, said = said_by(folk, "john-carter", way="email")
    assert "passed" not in said and "1 of 2" in said, said


def test_another_answer_by_another_way_holds_it(folk):
    begin(folk, who=JOHN)
    folk.do("people", "change", "john-carter", "--at-once")
    for way in ("muse-network", "email"):
        asked(folk, way)
    assert "passed" in said_by(folk, "john-carter", way="muse-network")[1]
    said = said_by(folk, "john-carter", "no", way="email", words="Wait, the passage is wrong.")[1]
    assert "held" in said
    assert folk.flows.state(folk.flows.get("sunday"), folk.records.read(ID))["keep"]["state"] != "ready"


def test_a_way_that_fails_is_said_and_the_other_counts_with_its_time(folk, monkeypatch):
    begin(folk, who=JOHN)
    folk.do("people", "change", "john-carter", "--at-once")
    asked(folk, "muse-network")
    later(folk, monkeypatch, 5)
    code, said = asked(folk, "email", "--failed", "The mailbox refused it")
    assert code == 0 and "What goes by another way counts" in said, said
    assert asked(folk, "email", "--failed", "john@gracechapel.net bounced")[0] == 1, "no address is kept"
    said = folk.do("next", ID)[1]
    assert "could not be sent to John Carter by email: The mailbox refused it. What went by another way counts" in said and "Ask now" not in said, said
    later(folk, monkeypatch, 25)  # a day after the one that went, and not after the one that did not
    assert "Paul Reed" in folk.do("next", ID)[1].partition("Ask now")[2]
    assert "say so to" not in said_by(folk, "john-carter", way="muse-network")[1], "nothing went by email"


def test_the_time_runs_from_the_last_that_was_sent(folk, monkeypatch):
    begin(folk, who=JOHN)
    folk.do("people", "change", "john-carter", "--at-once")
    asked(folk, "muse-network")
    record = folk.records.read(ID)
    entry = record.work["flows"]["sunday"]["approve"]
    entry["asked_of"][0]["at"] = (datetime.now(timezone.utc) - timedelta(hours=20)).isoformat()
    folk.records.save(record)
    asked(folk, "email")
    later(folk, monkeypatch, 10)
    assert "Ask now" not in folk.do("next", ID)[1]
    later(folk, monkeypatch, 25)
    assert "Paul Reed" in folk.do("next", ID)[1].partition("Ask now")[2]


def test_one_who_was_reached_by_no_way_is_tried_by_the_next(folk):
    begin(folk, who=JOHN)  # one after the other
    asked(folk, "muse-network", "--failed", "No connection of that name")
    said = folk.do("next", ID)[1]
    assert "John Carter: by email" in said.partition("Ask now")[2], said


def test_asking_by_the_next_way_goes_on_where_there_is_none(folk, monkeypatch):
    begin(folk, who='who = { person = "Paul Reed" }\nno_answer = [{ after = "1 hour", way = "next" }, { after = "1 hour", who = { person = "John Carter" } }]')
    asked(folk, "email", of="paul-reed")
    later(folk, monkeypatch, 2)
    assert "John Carter" in folk.do("next", ID)[1].partition("Ask now")[2]


def test_one_by_one_again(folk):
    begin(folk, who=JOHN)
    folk.do("people", "change", "john-carter", "--at-once")
    folk.do("people", "change", "john-carter", "--one-by-one")
    assert "muse-network, then email" in folk.do("people")[1] and "at_once" not in folk.records.read("person/john-carter")
    assert folk.do("people", "add", "Eve Stone", "--title", "elder", "--reach", "chat", "--email", "eve@example.org", "--at-once")[0] == 0
    assert folk.records.read("person/eve-stone")["at_once"] is True


# The question as one text ----------------------------------------------------------------------------------


def test_the_question_for_a_clip_is_one_text_with_all_that_goes_out(folk):
    begin(folk)
    folk.write("custom/tasks/see.json", json.dumps({"title": "See", "about": "See.", "scope": "clip", "needs": ["video", "cover", "wording"]}))
    folk.own_tool("see", 'task = "custom-see"\nkind = "program"\ntitle = "See"\nabout = "See."\n', "def run(job):\n    return {}\n")
    post = lambda place: f'[steps.{place}]\ntool = "post-clip"\nafter = ["approve"]\nwith = {{ place = "{place}" }}\n'
    folk.write("flows/clips.toml", 'title = "C"\non = "clip"\nexpects = ["stretch", "video", "wording", "cover"]\n[steps.words]\ntool = "custom-see"\n[steps.approve]\npause = "The clip and its words are right."\nafter = ["words"]\n' + post("facebook") + post("youtube"))
    agree(folk)
    sermon = folk.records.read(ID)
    folk.records.put(sermon, "transcript", {"model": "test", "duration": 20.0, "segments": [[1.0, 9.0, "Come with empty hands."]]}, by="tool", tool="transcribe")
    folk.records.save(sermon)
    clip = folk.records.new("clip", "2027-01-03-a-gift", sermon=ID, title="A gift", stretch={"start": 1.0, "end": 9.0, "said": "Come with empty hands."})
    clip.work["flows"] = {"clips": {}}
    for piece, name, size in (("video", "clip.mp4", 2_340_000), ("cover", "cover.jpg", 41_000)):
        path = folk.write(f"work/clip/{clip['id']}/{name}", "x" * size)
        folk.records.put(clip, piece, {"file": str(path)}, by="tool", tool="make-clip")
    same = {"title": "A gift", "words": "Hear it.\n\nThe whole sermon is on our channel."}
    folk.records.put(clip, "wording", {"facebook": same, "youtube": dict(same)}, by="agent", tool="write-clip-posts")
    folk.records.save(clip)
    ref = "clip/2027-01-03-a-gift"
    folk.do("go", ref)
    far = (datetime.now() + timedelta(days=5)).date().isoformat()
    folk.do("set", ref, "goes_out", f"{far} 12:00")
    code, said = folk.do("ask", "--at", ref, "approve")
    assert code == 0, said
    text = said.partition("~~~text\n")[2].partition("\n~~~")[0]
    church = folk.settings.settings()["church"]["name"]
    for part in (f"the AI agent that helps {church}", "Before I go ahead, I need a yes from an elder, so I'm asking you.", "Can this clip go out like this? Please watch it to the end with the sound on", "The clip and its words are right.", "I'm writing about the clip \u201cA gift\u201d, from the sermon \u201cSaved by Grace\u201d on Ephesians 2:8", "Come with empty hands.",
                 "Here's the post for Facebook and YouTube:\n\nA gift\n\nHear it.\n\nThe whole sermon is on our channel.", "I've attached the video and the cover picture.", "If you say yes, it goes out on Facebook and YouTube on", ", from noon.", "Just reply in your own words"):
        assert part in text, (part, text)
    assert text.count("The whole sermon is on our channel.") == 1 and "example.org" not in text and "churchkit" not in text and "uv run" not in text and ID not in text, text
    assert "Subject, for an email: Sermons: Can this clip go out like this? \u201cA gift\u201d\n" in said, "with what the church finds these emails by"
    assert "clip.mp4` (2.3 MB)" in said and "cover.jpg` (41 KB)" in said
    assert said.count("~~~text") == 1, "one text, whichever ways there are"
    (folk.home / "work" / ref / "clip.mp4").unlink()
    assert "on the machine that made it and not here" in folk.do("ask", "--at", ref, "approve")[1]
    assert folk.do("set", ref, "goes_to", "facebook")[0] == 0
    text = folk.do("ask", "--at", ref, "approve")[1].partition("~~~text\n")[2].partition("\n~~~")[0]
    assert "Here's the post for Facebook:" in text and "YouTube" not in text, text


def test_the_question_for_a_sermon_and_for_the_church_as_a_whole(folk):
    begin(folk, table='approve = { title = "elder" }\n"choose the trial mug" = { title = "admin", yes = 1 }\n')
    text = folk.do("ask", "--at", ID, "approve", "Mind the second line. To change it: churchkit set X title Y")[1].partition("~~~text\n")[2].partition("\n~~~")[0]
    assert "the sermon \u201cSaved by Grace\u201d on Ephesians 2:8, by Pastor Tom, " in text and "The card is right." in text and "- Mind the second line.\n" in text and "churchkit" not in text and "uv run" not in text and "If you say yes" in text, text
    folk.do("run", "choose the trial mug", "--about", "The blue one, for the welcome table.")
    text = folk.do("ask", "--at", "choose-the-trial-mug", "agreed")[1].partition("~~~text\n")[2].partition("\n~~~")[0]
    assert "I'd like your okay on something: choose the trial mug. Here's the plan:\n\nThe blue one, for the welcome table." in text and "a yes from an admin" in text and "If you say yes, I'll" in text, text


# One short note, in the order somebody reads it -----------------------------------------------------------


def in_order(text, *parts):
    at = [text.find(p) for p in parts]
    assert -1 not in at and at == sorted(at), (at, text)


def test_what_it_is_comes_first_then_the_one_question_then_what_a_yes_does(folk):
    begin(folk, table='approve = { title = "elder" }\n"choose the trial mug" = { title = "admin", yes = 1 }\n')
    text = the_text(folk.do("ask", "--at", ID, "approve", "Mind the second line.")[1])
    in_order(text, "Hi! This is the AI agent that helps", "Saved by Grace", "Mind the second line.", "I need a yes from an elder", "The card is right.", "If you say yes", "Just reply in your own words.")
    folk.do("run", "choose the trial mug", "--about", "The blue one, for the welcome table.")
    text = the_text(folk.do("ask", "--at", "choose-the-trial-mug", "agreed")[1])
    in_order(text, "Hi! This is", "choose the trial mug", "The blue one", "I need a yes from an admin", "Can I go ahead with this?", "If you say yes, I'll", "check with you once more before I do it", "I won't do anything until I hear from you.")


def test_what_is_said_holds_where_somebody_else_has_a_say_too(folk):
    begin(folk, table='approve = { title = "elder" }\n"paint the hall" = { title = "elder", yes = 1 }\n')
    folk.do("run", "paint the hall", "--about", "Green.")
    text = the_text(folk.do("ask", "--at", "paint-the-hall", "agreed")[1])
    assert "until I hear from you" not in text and "I won't do anything without a yes." in text, "another elder's yes is enough"
    assert "check once more before I do it" in text and "check with you" not in text, "it is the owner who is asked again"


def test_what_to_do_where_something_is_not_right_is_said_once(folk):
    two_pauses(folk, first="Is this the card you want? If something isn't right, what should be different?")
    text = the_text(folk.do("ask", "--at", ID, "card-yes")[1])
    assert "what should be different" not in text and text.count("isn't right") == 1 and "I'll show you again before it goes further." in text, text
    folk.do("answer", ID, "card-yes", "yes", "--by", "paul-reed", "--way", "email", "--words", "I like it.")
    assert "I'll show you again before it goes out." in the_text(folk.do("ask", "--at", ID, "approve")[1])


# A question that is only a question ------------------------------------------------------------------------


def test_a_question_is_not_put_as_something_to_say_yes_to(folk):
    begin(folk, table='approve = { title = "elder" }\n"choose the trial mug" = { title = "admin", yes = 1 }\n')
    code, said = folk.do("run", "choose the trial mug", "--about", "This is a trial. Can you see the card? What would you change?")
    assert code == 1 and "kit ask --to WHO" in said and "Can you see the card?" in said and folk.records.run_of("choose-the-trial-mug") is None, said
    assert folk.do("run", "choose the trial mug", "--about", 'The catechism begins: "What is the chief end of man?"')[0] == 0


def test_an_open_question_goes_to_somebody_by_their_ways_and_asks_for_no_yes(folk):
    begin(folk)
    code, said = folk.do("ask", "--to", "john-carter", "This is a trial. Can you see the card? What would you change?")
    text = the_text(said)
    assert code == 0 and "muse-network: John Carter" in said and "email: john@example.org" in said and "example.org" not in text, said
    in_order(text, "Hi! This is the AI agent that helps", "This is a trial. Can you see the card? What would you change?", "Just reply in your own words.", "I won't take it as a yes to anything.")
    assert "say yes" not in text and "needs a yes" not in text and "get it ready" not in text, text
    assert "kit answer" not in said and "agent/log/" in said, said
    assert folk.do("ask", "--to", "john-carter")[0] == 1 and folk.do("ask", "--to", "nobody-here", "What?")[0] == 1
    assert folk.do("ask", "--to", "john-carter", "--at", ID, "approve")[0] == 1, "one that waits for a yes is put with --at alone"


def test_an_open_question_says_that_the_same_person_is_asked_at_a_pause_too(folk):
    begin(folk)
    ask = ("ask", "--to", "john-carter", "Does the video play?")
    assert "also being asked" not in folk.do(*ask)[1]
    folk.do("asked", ID, "approve", "--of", "john-carter", "--way", "email")
    said = folk.do(*ask)[1]
    assert "also being asked" in said and f"{ID} approve" in said and "apart" in said and "also being asked" not in the_text(said), said
    assert "also being asked" not in folk.do("ask", "--to", "paul-reed", "Does the video play?")[1]
    said_by(folk, "john-carter", "unclear", words="Let me think.")
    assert "also being asked" in folk.do(*ask)[1]
    said_by(folk, "john-carter")
    assert "also being asked" not in folk.do(*ask)[1]


def test_a_place_that_has_no_words_is_named(folk):
    two_pauses(folk)
    flow = folk.home / "flows/week.toml"
    flow.write_text(flow.read_text(encoding="utf-8") + '[steps.facebook]\ntool = "post"\nwith = { place = "facebook" }\nafter = ["card-yes", "approve"]\n', encoding="utf-8")
    agree(folk)
    text = the_text(folk.do("ask", "--at", ID, "approve")[1])
    assert "Here's the post for YouTube:" in text and "That's the whole post." not in text and "Facebook has no words of its own." in text, text
    record = folk.records.read(ID)
    folk.records.put(record, "wording", {"youtube": {"title": "Saved", "words": "Hear it."}, "facebook": {"title": "", "words": "Come and hear."}}, by="agent", tool="write-posts")
    folk.records.save(record)
    text = the_text(folk.do("ask", "--at", ID, "approve")[1])
    assert "Those are all the posts." in text and "no words" not in text, text


# What a person gets, on a phone ---------------------------------------------------------------------------


def the_text(said):
    return said.partition("~~~text\n")[2].partition("\n~~~")[0]


def two_pauses(folk, first="Is this the card you want?", more=""):
    """A sermon whose card has a pause of its own, beside the one for the rest: as a church makes its card early."""
    begin(folk)
    folk.write("custom/tasks/card.json", json.dumps({"title": "Card", "about": "C.", "needs": ["title"], "gives": ["picture"]}))
    folk.own_tool("card", 'task = "custom-card"\nkind = "program"\ntitle = "Card"\nabout = "C."\n', "def run(job):\n    return {}\n")
    folk.write("custom/tasks/posts.json", json.dumps({"title": "Words", "about": "W.", "needs": ["title"], "gives": ["wording"]}))
    folk.own_tool("posts", 'task = "custom-posts"\nkind = "program"\ntitle = "Words"\nabout = "W."\n', "def run(job):\n    return {}\n")
    folk.flow("week", f'title = "W"\n[steps.slide]\ntool = "custom-card"\n[steps.card-yes]\npause = "{first}"\nafter = ["slide"]\n{more}[steps.posts]\ntool = "custom-posts"\nafter = ["slide"]\n'
                      '[steps.approve]\npause = "May this sermon go out as it is here?"\nafter = ["posts"]\n[steps.youtube]\ntool = "post"\nwith = { place = "youtube" }\nafter = ["card-yes", "approve"]\n')
    agree(folk)
    record = folk.records.read(ID)
    record.work["flows"] = {"week": {"slide": {"done": "2026-12-02T10:00:00+00:00", "by": "tool"}, "posts": {"done": "2026-12-02T10:00:00+00:00", "by": "tool"}}}
    folk.records.put(record, "wording", {"youtube": {"title": "Saved", "words": "Hear it."}}, by="agent", tool="write-posts")
    folk.records.save(record)


def test_a_yes_that_is_not_the_last_is_not_said_to_send_the_sermon_out(folk):
    two_pauses(folk)
    text = the_text(folk.do("ask", "--at", ID, "card-yes")[1])
    assert "A yes here doesn't post anything yet. There will be one more question before anything goes out, about the words of each post." in text, text
    assert "it goes out" not in text and "website" not in text and "as soon as" not in text and "Hear it." not in text, text
    text = the_text(folk.do("ask", "--at", ID, "approve")[1])
    assert "doesn't post anything yet" in text and "about the picture" in text and "Hear it." in text, text
    assert folk.do("answer", ID, "card-yes", "yes", "--by", "paul-reed", "--way", "email", "--words", "I like it.")[0] == 0
    text = the_text(folk.do("ask", "--at", ID, "approve")[1])
    assert "If you say yes, it goes out on YouTube and the church's website as soon as it's ready." in text, text


def test_the_note_of_a_pause_is_shown_to_the_agent_and_is_not_sent(folk):
    two_pauses(folk, more='note = "For the agent: ask before the service, and send a reminder."\n')
    for args in (("next", ID), ("do", ID, "card-yes")):
        assert "for you, and not to be sent: ask before the service, and send a reminder." in folk.do(*args)[1], args
    said = folk.do("ask", "--at", ID, "card-yes")[1]
    assert "reminder" not in the_text(said) and "## For you, and not to be sent\n\nask before the service, and send a reminder." in said, said
    assert "worded to you" not in said


@pytest.mark.parametrize("pause", ["The owner says yes or no to the card, and `churchkit set` is run alone.", "Somebody from the church has looked at the card and says it can go out.", "No reply means nothing is posted; send one reminder."])
def test_a_pause_that_is_worded_to_the_agent_is_not_sent_and_the_agent_is_told(folk, pause):
    two_pauses(folk, first=pause)
    said = folk.do("ask", "--at", ID, "card-yes")[1]
    assert pause not in the_text(said) and "Is this the picture you want for this sermon?" in the_text(said), said
    assert "This pause is worded to you" in said and pause in said


def test_what_was_noted_for_the_agent_is_put_in_a_persons_words_or_left_out(folk):
    question = folk.question
    plain = question._plain
    for line in ("/home/x/work/a/beside-the-last-few.png has this week's card beside the last 4 that were approved. Send it with the card", "posts is as it was: the title changed since it was made. `churchkit go` makes it again.",
                 "before you ask, run `churchkit edges X`: it hears those few seconds again", "Look at C:\\\\church\\\\work\\\\a.png"):
        assert plain(line) == "", line
    assert plain('the sermon starts at 0:35 (35.0 s). First words kept: "Verse 17.", from 0:36 (36.1 s). Last words left out before them: "Let us pray.", until 0:34 (34.0 s).') == \
        'The sermon will start at 0:35. Its first words: "Verse 17." Cut off just before that: "Let us pray."'
    assert plain('after "a lot of", "It\'s" was heard, the transcript has "is", and the clip has "is". Listen there.') == \
        'Please listen right after "a lot of". It sounded like "It\'s", but the transcript has "is". The clip follows the transcript.'
    assert plain('at the beginning, "Oh" was heard, the transcript has nothing, and the clip has "Oh". Listen there.').endswith("the transcript has nothing there. The clip shows what it sounded like.")
    know, mine = question._to_know(["words that are said stand at the foot, where the apps lay their own buttons and words, at 0.6 seconds. Clear of them: 210", "\u201cPsalm 1\u201d stands at the foot, where the apps lay their own buttons and words, at 9 seconds. Clear of them: 210"], "")
    assert know == ["On a phone, the app's own buttons may cover part of this: the words being said and \u201cPsalm 1\u201d."] and not mine


def test_a_picture_that_a_note_names_by_its_path_is_attached(folk):
    begin(folk)
    folk.write(f"work/{ID}/design/card/beside-the-last-few.png", "x")
    line = f"/home/other machine/church/work/{ID}/design/card/beside-the-last-few.png has this week's card beside the last one that was approved. Send it with the card"
    folk.records.jot(folk.records.read(ID), "sunday", "look", told=[line])
    said = folk.do("ask", "--at", ID, "approve")[1]
    assert "other machine" not in the_text(said) and "this week's card next to the last few" in the_text(said) and f"{ID}/design/card/beside-the-last-few.png` (" in said, said
    (folk.home / f"work/{ID}/design/card/beside-the-last-few.png").unlink()
    assert "beside-the-last-few.png, which is on the machine that made it" in folk.do("ask", "--at", ID, "approve")[1]


def test_somebody_who_is_sent_to_find_out_is_not_asked_for_a_yes(folk, monkeypatch):
    begin(folk, who='who = { role = "preacher" }\nno_answer = [{ after = "1 hour", who = { role = "media" }, to = "find out" }, { after = "2 hours", who = { title = "elder" } }]\n')
    text = the_text(folk.do("ask", "--at", ID, "approve")[1])
    assert "I need a yes from the preacher" in text, text
    folk.do("asked", ID, "approve", "--of", "tom-hale", "--way", "email")
    later(folk, monkeypatch, 2)
    text = the_text(folk.do("ask", "--at", ID, "approve")[1])
    assert "I'm hoping you can find it out for me" in text and "Could you ask the preacher" in text and "I can't count a yes from you" in text and "If you say yes" not in text and "Can this" not in text.split("asking the preacher")[0], text
    folk.do("asked", ID, "approve", "--of", "mia-lund", "--way", "email")
    later(folk, monkeypatch, 9)
    said = folk.do("ask", "--at", ID, "approve")[1]
    assert "I haven't been able to get an answer from the preacher, so I'm asking you." in the_text(said) and "If you say yes" in the_text(said), said


# Two answers of one person -----------------------------------------------------------------------------


def at_once(folk):
    begin(folk)
    folk.do("people", "change", "john-carter", "--at-once")
    for way in ("email", "muse-network"):
        assert asked(folk, way)[0] == 0


def where(folk):
    return folk.flows.state(folk.flows.get("sunday"), folk.records.read(ID))["approve"]["state"]


def test_a_yes_by_another_way_than_their_own_no_is_asked_about(folk):
    at_once(folk)
    said_by(folk, "john-carter", "no", "email", "Please wait")
    said = said_by(folk, "john-carter", "yes", "muse-network", "Good")[1]
    assert "which came last is not known" in said and "Ask John Carter which one stands" in said and where(folk) == "ready", said
    said = said_by(folk, "john-carter", "yes", "muse-network", "Good")[1]  # typed twice, it is still the same old yes, and it says so
    assert "same words" in said and "or to answer by email" in said and "Ada Vale" in said and "which came last" not in said and where(folk) == "ready", said
    assert '"Good"' in folk.do("next", ID)[1], "their words are kept"
    code, said = said_by(folk, "john-carter", "yes", "muse-network", "The yes. I had looked again.")
    assert "passed" in said and where(folk) == "done", said


def test_the_no_may_stand_and_a_yes_where_they_said_no_is_a_yes(folk):
    at_once(folk)
    said_by(folk, "john-carter", "no", "email", "Please wait")
    said_by(folk, "john-carter", "yes", "muse-network", "Good")
    assert "held" in said_by(folk, "john-carter", "no", "muse-network", "No, wait please.")[1] and where(folk) == "ready"
    assert "passed" in said_by(folk, "john-carter", "yes", "muse-network", "Now it is good.")[1]


def test_what_somebody_says_after_the_pause_was_passed_is_kept(folk):
    at_once(folk)
    said_by(folk, "john-carter", "yes", "email")
    code, said = said_by(folk, "john-carter", "unclear", "muse-network", "Yes, but make the title larger")
    assert "already passed" in said and "kept" in said and "nothing of it is out yet" in said and "that is a no for now" in said, said
    assert any("make the title larger" in p.read_text(encoding="utf-8") for p in (folk.home / "data").rglob("*.json")) and where(folk) == "done"


# A yes that lets one post out and not the other ---------------------------------------------------------

TWO = '''title = "Week"
[steps.look]
tool = "custom-look"
[steps.first]
pause = "Can the posts go out?"
after = ["look"]
[steps.youtube]
tool = "post"
with = { place = "youtube" }
after = ["first"]
[steps.second]
pause = "Can it go on Facebook too?"
after = ["AFTER"]
[steps.facebook]
tool = "post"
with = { place = "facebook" }
after = ["second"]
'''


@pytest.mark.parametrize("after", ["first", "look", "youtube"])
def test_a_yes_that_posts_to_one_place_and_not_to_the_other_says_so(folk, after):
    begin(folk)
    folk.flow("week", TWO.replace("AFTER", after))
    agree(folk)
    record = folk.records.read(ID)
    record.work["flows"] = {"week": {"look": {"done": "2026-12-02T10:00:00+00:00", "by": "tool"}}}
    folk.records.put(record, "wording", {p: {"title": f"Title for {p}", "words": f"Words for {p}"} for p in ("youtube", "facebook")}, by="agent")
    folk.records.save(record)
    text = the_text(folk.do("ask", "--at", ID, "first")[1])
    assert "doesn't post anything yet" not in text and "it goes out on YouTube as soon as" in text, text
    # Beside this pause, and not behind it, Facebook is no matter of this yes at all.
    assert ("The church's website waits for another question." if after == "look" else "Facebook and the church's website wait for another question.") in text, text
    assert "Words for youtube" in text, text


@pytest.mark.parametrize("line, kept", [
    ('listen to this place in the clip: "sow the kit and go. Then `x` rest": it was also heard as "so"', '"sow the kit and go. Then `x` rest"'),
    ('this could be misheard by somebody who did not hear the sermon: "is it work/life or life" and more', '"is it work/life or life"'),
    ('It has now: "He is risen." Run `churchkit next`.', '"He is risen."'),
])
def test_what_was_said_stays_whole_in_the_question(folk, line, kept):
    text = folk.question._plain(line)
    assert kept in text and "churchkit" not in text and "uv run" not in text, text


def test_a_command_or_a_path_in_quotes_is_still_left_out(folk):
    for line in ('Do this: "churchkit go now".', 'It is in "/home/a/church folder/card.png".', 'Look at "work/x/card.png".', "the kit found nothing. See `x`."):
        text = folk.question._plain(line)
        assert "churchkit" not in text and "uv run" not in text and "card.png" not in text and "`" not in text and "the kit" not in text, text
