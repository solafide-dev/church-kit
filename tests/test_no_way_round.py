"""Ways round what was agreed to, or round what somebody said, that nobody would see: each is closed
here. A yes covers what was shown, whole; what was taken away counts until somebody who may says yes;
and what a person said plainly stands until they plainly say the other. The church is that of test_people.py."""

import json
import re
import subprocess
from datetime import datetime, timedelta, timezone

import pytest

from test_people import FLOW, ID, agree, begin, folk, later, said_by  # noqa: F401  (folk is a fixture)

ALL = 'who = { title = "elder" }\nyes = "all"'
PLAYS = [{"id": "youtube", "at": "youtube", "url": "https://www.youtube.com/watch?v=abcdefghijk"}]


def state(folk, step="approve"):
    return folk.flows.state(folk.flows.get("sunday"), folk.records.read(ID))[step]["state"]


def plays(folk):
    record = folk.records.read(ID)
    record["media"] = PLAYS
    folk.records.save(record)
    assert not folk.records.is_public(folk.records.read(ID))


def without_the_pause(folk):
    path = folk.home / "flows/sunday.toml"
    path.write_text(re.sub(r"\[steps\.approve\].*?(?=\[steps\.keep\])", "", path.read_text(encoding="utf-8"), flags=re.S).replace('after = ["approve"]', 'after = ["look"]'), encoding="utf-8")


# 169: a page that slips out --------------------------------------------------------------------------


@pytest.mark.parametrize("does", [("note", ID, "A remark"), ("set", ID, "passage", "Ephesians 2:9"), ("go",), ("leave", "sunday", ID)])
def test_a_flow_that_lost_its_pause_without_a_word_lets_no_page_out(folk, does):
    begin(folk)
    plays(folk)
    without_the_pause(folk)
    folk.do(*does)
    folk.do("note", ID, "And another")
    assert not folk.records.is_public(folk.records.read(ID))


def test_nor_does_it_finish_by_it_and_the_word_lets_it_out(folk):
    begin(folk)
    plays(folk)
    path = folk.home / "flows/sunday.toml"
    path.write_text(path.read_text(encoding="utf-8").split("[steps.approve]")[0], encoding="utf-8")  # only what is done is left
    folk.do("go")
    folk.do("note", ID, "x")
    assert not folk.records.is_public(folk.records.read(ID)) and not folk.history.finished(folk.records.read(ID))
    agree(folk)
    folk.do("go")
    assert folk.records.is_public(folk.records.read(ID))


def test_a_page_that_is_out_stays_while_a_flow_waits_for_a_word(folk):
    begin(folk)
    plays(folk)
    said_by(folk, "paul-reed")
    assert folk.records.is_public(folk.records.read(ID))
    record = folk.records.read(ID)
    folk.flows.join(folk.flows.get("sunday"), record)
    folk.records.save(record)
    without_the_pause(folk)
    folk.do("note", ID, "x")
    assert folk.records.is_public(folk.records.read(ID))


def test_shown_by_a_word_takes_somebody_who_may_settle_it(folk):
    begin(folk)
    plays(folk)
    code, said = folk.do("set", ID, "public", "true")
    assert code == 1 and "waits for the answer at 'approve'" in said and "Ada Vale" in said
    assert folk.do("set", ID, "public", "true", "--by", "paul-reed")[0] == 1
    folk.do("leave", "sunday", ID)
    assert folk.do("set", ID, "public", "true")[0] == 1
    for part in ([], ["--way", "chat"], ["--words", "Let it go out."]):
        code, said = folk.do("set", ID, "public", "true", "--by", "ada-vale", *part)
        assert code == 1 and "Ask them first" in said and "--words" in said and not folk.records.is_public(folk.records.read(ID)), said
    assert folk.do("set", ID, "public", "true", "--by", "ada-vale", "--way", "email", "--words", "Let it go out.")[0] == 1, "she is not reached that way"
    assert folk.do("set", ID, "public", "true", "--by", "ada-vale", "--way", "chat", "--words", "Let it go out.")[0] == 0
    assert "Let it go out." in json.dumps(folk.records.read(ID)["history"])
    assert "By Ada Vale" in json.dumps(folk.records.read(ID)["history"]) and folk.records.is_public(folk.records.read(ID))


def test_a_step_after_the_pause_is_not_done_by_name_either(folk):
    begin(folk)
    code, said = folk.do("do", ID, "keep", "--again")
    assert code == 1 and "waits for the answer at 'approve'" in said, said
    said_by(folk, "paul-reed")
    folk.do("go")
    assert folk.do("do", ID, "keep", "--again")[0] == 0


def test_nor_is_a_post_by_a_tool_that_is_run_by_itself(folk):
    begin(folk)
    folk.flow("sunday", FLOW.format(who="", missing="").replace('[steps.keep]\ntool = "custom-look"', '[steps.youtube]\ntool = "post"\nwith = { place = "youtube" }'))
    folk.write("config/youtube.toml", 'way = "website"\n')
    folk.providers.config.cache_clear()
    agree(folk)
    code, said = folk.do("use", "post", ID, "--place", "youtube")
    assert code == 1 and "waits for the answer at 'approve'" in said, said


def test_where_github_makes_the_website_a_setting_without_a_word_does_not_count(folk, monkeypatch):
    begin(folk)
    folk.write("config/make-website.toml", 'made_by = "github"\nreadable = false\n')
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    assert "readable" not in folk.tools.config("make-website") and "made_by" not in folk.tools.config("make-website")
    with folk.agreed.as_written():
        assert folk.tools.config("make-website")["made_by"] == "github"


def test_a_check_that_was_turned_off_without_a_word_goes_on_holding(folk):
    begin(folk)
    check = next(iter(folk.rules.every()))
    folk.write(f"config/{check}.toml", "on = true\n")
    agree(folk)
    folk.write(f"config/{check}.toml", "on = false\n")
    folk.agreed._read_again()
    assert folk.rules.every()[check].on
    (folk.home / f"config/{check}.toml").unlink()
    folk.agreed._read_again()
    assert folk.rules.every()[check].on


# 170, 179: settling, and when nobody answers -----------------------------------------------------------


def test_nothing_is_settled_while_those_who_are_asked_can_answer(folk):
    begin(folk, who=ALL)
    code, said = said_by(folk, "ada-vale", "settled", "chat", "Just do it")
    assert code == 1 and "nothing to settle" in said and state(folk) == "ready"
    said_by(folk, "john-carter")
    assert said_by(folk, "ada-vale", "settled", "chat", "Two are enough")[0] == 1
    said_by(folk, "paul-reed", "no", "email", "Not this one")
    assert "passed" in said_by(folk, "ada-vale", "settled", "chat", "We talked about it")[1]


def test_when_nobody_answers_an_admin_is_told_once_also_where_nothing_is_said_of_it(folk, monkeypatch):
    begin(folk)
    for who in ("john-carter", "paul-reed"):
        folk.do("asked", ID, "approve", "--of", who, "--way", "email")
    later(folk, monkeypatch, 48)
    assert "once" not in folk.do("next", ID)[1] and said_by(folk, "ada-vale", "settled", "chat", "Go")[0] == 1
    later(folk, monkeypatch, 80)
    assert "tell Ada Vale, once, by chat: everybody was asked, and nobody has answered" in folk.do("next", ID)[1]
    folk.do("asked", ID, "approve", "--of", "ada-vale", "--way", "chat", "--told")
    assert "once" not in folk.do("next", ID)[1]
    assert "passed" in said_by(folk, "ada-vale", "settled", "chat", "I will answer for it")[1]


# 171: what was said stands ----------------------------------------------------------------------------


@pytest.mark.parametrize("then", ["unclear", "found"])
def test_a_no_stands_until_they_plainly_say_yes(folk, then):
    begin(folk)
    said_by(folk, "john-carter", "no", "email", "No, the title is wrong")
    said_by(folk, "john-carter", then, "email", "Let me think")
    assert "no still holds it" in said_by(folk, "paul-reed")[1]
    said = folk.do("next", ID)[1]
    assert "A no holds it" in said and "the title is wrong" in said and "Let me think" in said
    assert "passed" in said_by(folk, "john-carter", "yes", "email", "I see it now. Yes.")[1]


def test_a_yes_stands_too(folk):
    begin(folk, who=ALL)
    said_by(folk, "john-carter")
    code, said = said_by(folk, "john-carter", "unclear", "email", "Is Paul in?")
    assert "Their yes stands" in said and "John Carter (elder)" not in folk.do("next", ID)[1]
    assert "passed" in said_by(folk, "paul-reed")[1]


def test_a_no_is_not_got_rid_of_by_changing_the_title_there_and_back(folk):
    begin(folk)
    said_by(folk, "john-carter", "no", "email", "Not like this")
    folk.do("set", ID, "title", "Something Else")
    assert "A no holds it" not in folk.do("next", ID)[1]
    folk.do("set", ID, "title", "Saved by Grace")
    assert "A no holds it" in folk.do("next", ID)[1]
    assert "no still holds it" in said_by(folk, "paul-reed")[1]


# 172, 176: what was taken away counts until somebody says yes to that --------------------------------------


def test_an_elder_who_was_taken_off_without_a_word_is_still_waited_for(folk):
    begin(folk, who=ALL)
    folk.do("next", ID)
    said_by(folk, "john-carter")
    folk.do("people", "remove", "paul-reed")
    code, said = said_by(folk, "john-carter")
    assert "1 of 2" in said and state(folk) == "ready"
    said = folk.do("next", ID)[1]
    assert "paul-reed was taken off, and nobody who may has said yes to that" in said and "They can settle it" not in said
    assert "nothing to settle" in said_by(folk, "ada-vale", "settled", "chat", "John is enough")[1]
    agree(folk)
    assert "That is enough now" in folk.do("next", ID)[1]
    assert "passed" in folk.do("pass", ID, "approve", "--by", "john-carter")[1]


def test_nor_is_somebody_else_asked_in_their_place_at_once(folk):
    begin(folk, who=ALL + '\nno_answer = [{ after = "3 days", who = { title = "admin" } }]')
    said_by(folk, "john-carter")
    folk.do("people", "remove", "paul-reed")
    assert "Ada Vale (admin)" not in folk.do("next", ID)[1]
    assert said_by(folk, "ada-vale", way="chat")[0] == 1


def test_also_when_the_question_is_put_after_that(folk):
    begin(folk, who=ALL)
    folk.do("people", "remove", "paul-reed")
    folk.do("set", ID, "title", "Grace Alone")
    folk.do("next", ID)
    assert "1 of 2" in said_by(folk, "john-carter")[1]


def test_somebody_whose_address_was_changed_is_asked_where_they_were(folk):
    begin(folk, who='who = { title = "elder" }\nno_answer = [{ after = "3 days", who = { title = "admin" } }]')
    folk.do("people", "change", "paul-reed", "--email", "x@example.org")
    folk.do("people", "change", "john-carter", "--no-reach", "muse-network", "--email", "y@example.org")
    said = folk.do("next", ID)[1]
    assert "Paul Reed (elder): by email (by email where it was before" in said and "Ada Vale (admin)" not in said and "example.org" not in said, said
    assert said_by(folk, "ada-vale", way="chat")[0] == 1
    said = folk.do("ask", "--at", ID, "approve")[1]
    assert "paul@example.org" in said and "john@example.org" in said and "x@example.org" not in said and "y@example.org" not in said
    said = said_by(folk, "paul-reed")[1]
    assert "passed" in said and "counts only from where Paul Reed was reached by email before" in said


def test_a_name_that_was_taken_away_counts_until_then(folk):
    begin(folk, who='who = { role = "preacher" }')
    folk.do("people", "change", "tom-hale", "--no-also", "Pastor Tom", "--name", "Thomas Hale")
    assert "Tom Hale (preacher that day)" in folk.do("next", ID)[1]


def test_an_id_is_never_given_twice(folk):
    begin(folk, who='who = { title = "elder" }\nyes = 2')
    said_by(folk, "john-carter")
    folk.do("people", "remove", "john-carter")
    agree(folk)
    folk.do("people", "add", "John Carter", "--title", "elder", "--email", "another@example.org")
    agree(folk)
    assert "1 of 2" in said_by(folk, "paul-reed")[1]
    assert (folk.home / "data/people/john-carter-2.json").exists()


# 173: a yes covers what was shown --------------------------------------------------------------------------


def test_a_long_text_is_shown_where_it_differs(folk):
    begin(folk)
    long = "Write in plain words. " * 12
    folk.write("config/custom-look.toml", f'instructions = "{long}Never name a child."\n')
    agree(folk)
    folk.write("config/custom-look.toml", f'instructions = "Do write. {long}Name every child."\n')
    said = folk.do("agree")[1]
    assert "Never name a" in said and "Name every" in said and "Do write." in said, said


def test_what_is_in_something_new_is_shown_and_who_else_somebody_is(folk):
    begin(folk)
    folk.flow("other", 'title = "Other"\n[steps.keep]\ntool = "custom-look"\nneeds = ["title"]\n')
    folk.write("config/custom-look.toml", 'instructions = "Name them all."\n')
    folk.do("people", "add", "Sam Oak", "--also", "Pastor Tom", "--email", "sam@example.org")
    said = folk.do("agree")[1]
    assert "“Look” (“Look”)" in said and "Name them all." in said and "also called Pastor Tom" in said, said


def test_true_is_not_one(folk):
    begin(folk)
    folk.write("config/custom-look.toml", "many = 1\n")
    agree(folk)
    folk.write("config/custom-look.toml", "many = true\n")
    assert "many: 1 is now true" in folk.do("agree")[1]


def test_a_prompt_of_the_churchs_own_is_held(folk):
    begin(folk)
    folk.write("config/read-transcript.prompt.md", "Write kindly.\n")
    said = folk.do("agree")[1]
    assert "Write kindly." in said
    assert "Write kindly." not in folk.tools.prompt(folk.tools.get("read-transcript"))


# 174: what was agreed to is lost ------------------------------------------------------------------------------


def test_nobody_is_made_admin_because_a_file_is_gone(folk):
    begin(folk)
    next(p for p in (folk.home / "data/agreed").glob("*.json") if p.name in ("table.json", "agreed.json")).unlink()
    for does in (("next",), ("people", "admin", "mia-lund"), ("pass", ID, "approve", "--by", "the pastor")):
        code, said = folk.do(*does)
        assert code == 1 and "is gone, and it is what the church agreed to" in said, said
    assert any("is gone" in e for e in folk.check.before_sending())


def test_nor_because_all_of_it_is(folk):
    import shutil

    for args in (("init", "-q"), ("config", "user.email", "t@example.org"), ("config", "user.name", "T")):
        subprocess.run(["git", *args], cwd=folk.home, check=True)
    begin(folk)
    subprocess.run(["git", "add", "-A"], cwd=folk.home, check=True)
    subprocess.run(["git", "commit", "-qm", "x"], cwd=folk.home, check=True)
    shutil.rmtree(folk.home / "data/agreed")
    code, said = folk.do("people", "admin", "mia-lund")
    assert code == 1 and "is gone" in said


# 175, 182: the files ---------------------------------------------------------------------------------------------


def test_a_word_for_the_website_has_github_make_it_again(folk):
    """GitHub begins when a file of data/ itself changes, and not for one in a folder of it."""
    from conftest import REPO

    begin(folk)
    before = {p: p.read_bytes() for p in (folk.home / "data").glob("*.json")}
    folk.write("config/make-website.toml", "readable = false\n")
    agree(folk)
    assert {p: p.read_bytes() for p in (folk.home / "data").glob("*.json")} != before
    assert "- data/*.json" in (REPO / ".github/workflows/site.yml").read_text(encoding="utf-8")


def test_two_machines_that_each_took_a_word_are_put_together_by_git(folk):
    git = lambda *a: subprocess.run(["git", *a], cwd=folk.home, check=True, capture_output=True, text=True).stdout
    begin(folk)
    folk.write(".gitignore", "work/\n")
    for args in (("init", "-qb", "main"), ("config", "user.email", "t@example.org"), ("config", "user.name", "T"), ("add", "-A"), ("commit", "-qm", "x"), ("checkout", "-qb", "other")):
        git(*args)
    folk.write("config/post.toml", 'provider = "a"\n')
    agree(folk)
    git("add", "-A"), git("commit", "-qm", "other"), git("checkout", "-q", "main")
    folk.write("config/post-clip.toml", 'provider = "b"\n')
    agree(folk, words="And that")
    git("add", "-A"), git("commit", "-qm", "main"), git("merge", "-q", "other")
    folk.people.forget()
    assert folk.agreed.changes() == []


# 177: a file with another name ---------------------------------------------------------------------------------------


def test_what_waited_still_waits_when_its_file_gets_another_name(folk, monkeypatch):
    begin(folk)
    folk.write("config/post.toml", 'provider = "x"\n')
    from kit import migrate

    monkeypatch.setattr(migrate, "main", lambda dry_run: (folk.home / "config/post.toml").rename(folk.home / "config/post-clip.toml") and 0)
    folk.do("migrate")
    assert [c.key for c in folk.agreed.changes()] == ["setting config/post-clip.toml"]


# 180, 181, 183 ----------------------------------------------------------------------------------------------------------


def test_an_answer_about_what_is_missing_stops_the_asking_until_it_is_put_in(folk, monkeypatch):
    begin(folk, missing='[missing]\nwho = { role = "preacher" }\nno_answer = [{ after = "3 hours", who = { role = "media" } }]')
    folk.do("unset", ID, "passage", "--replace")
    folk.do("unset", ID, "title", "--replace")
    folk.do("asked", ID, "--missing", "--of", "tom-hale", "--way", "email")
    folk.do("answer", ID, "--missing", "found", "--by", "tom-hale", "--way", "email", "--words", "Grace Alone")
    later(folk, monkeypatch, 4)
    said = folk.do("next", ID)[1]
    assert "Put in what they gave" in said and "Mia Lund" not in said and "nobody has answered" not in said, said
    folk.do("set", ID, "title", "Grace Alone")
    assert "Mia Lund" in folk.do("next", ID)[1]  # the passage is still missing


def test_taking_a_piece_off_takes_a_name_too(folk):
    begin(folk, table='approve = { title = "elder" }\ncorrect = { title = "elder" }\n')
    assert "Say whose word this is" in folk.do("unset", ID, "passage", "--replace")[1] and folk.records.read(ID).get("passage")
    assert folk.do("unset", ID, "passage", "--replace", "--by", "paul-reed")[0] == 0


def test_two_at_one_address_are_told_of(folk):
    begin(folk)
    folk.do("people", "add", "Jon Carter", "--title", "elder", "--email", "john@example.org")
    said = folk.do("agree")[1]
    assert "are reached at the same place" in said and "example.org" not in said
    assert any("are reached at the same place" in n for n in folk.check.check().notes)


def test_whoever_is_sent_to_find_out_says_no_neither_before_nor_after(folk, monkeypatch):
    begin(folk, who='who = { title = "elder" }\nno_answer = [{ after = "3 hours", who = { role = "media" }, to = "find out" }]')
    said_by(folk, "john-carter")
    code, said = said_by(folk, "mia-lund", "no")
    assert code == 1 and "not one of those who are asked" in said


@pytest.mark.parametrize("words", ["Yes, write me at somebody@church-mail.net", "Yes. Call 555-123-4567 when it is up"])
def test_an_address_in_an_answer_is_not_kept(folk, words):
    begin(folk)
    code, said = said_by(folk, "paul-reed", "yes", "email", words)
    assert code == 1 and "Write [left out] in its place" in said and "church-mail" not in said and "555" not in said


def test_a_congregation_is_one_line_with_everybody_in_it(folk, tmp_path):
    begin(folk)
    path = tmp_path / "all.csv"
    path.write_text("Name,Email\n" + "".join(f"Member {n},m{n}@example.org\n" for n in range(40)), encoding="utf-8")
    folk.do("people", "take-in", str(path))
    lines = [line for line in folk.do("agree")[1].splitlines() if "Member" in line]
    assert len(lines) == 1 and "40 people with no title are new" in lines[0] and "Member 39" in lines[0]


def test_people_who_are_kept_elsewhere_now_are_to_be_moved_first(folk):
    begin(folk)
    folk.write("config/data.toml", '[kept]\nperson = "machine"\n')
    folk.contracts._church_kept.cache_clear()
    code, said = folk.do("agree")
    assert code == 1 and "churchkit migrate" in said
    folk.do("migrate")
    assert [p.id for p in folk.agreed.those_who("change_this")] == ["ada-vale"]


# All the elders, for something that is no sermon ---------------------------------------------------------------------------

BELIEF = 'approve = { title = ["elder", "admin"] }\n"change what the church believes" = { title = "elder", yes = "all" }\n'


def test_a_sentence_of_the_table_takes_the_word_of_several(folk):
    begin(folk, table=BELIEF)
    code, said = folk.do("may", "change what the church believes", "--by", "paul-reed")
    assert code == 1 and "one word is not enough" in said
    assert "Say what it is, whole" in folk.do("run", "change what the church believes")[1]
    assert folk.do("run", "change what the church believes", "--about", "We add the Definition of Chalcedon.")[0] == 0
    said = folk.do("next")[1]
    assert "every elder" in said and "what is put to them: We add the Definition of Chalcedon." in said and "John Carter" in said and "Paul Reed" in said
    name = "change-what-the-church-believes"
    assert "We add the Definition of Chalcedon." in folk.do("ask", "--at", name, "agreed")[1]
    yes = lambda who: folk.do("answer", name, "agreed", "yes", "--by", who, "--way", "email", "--words", "Gladly")
    assert "1 of 2" in yes("john-carter")[1]
    assert folk.do("run", "change what the church believes", "--about", "We add the Definition of Chalcedon.", "--again")[0] == 1
    said = yes("paul-reed")[1]
    assert "passed" in said and "ask the owner before you do it" in said
    held = json.loads(folk.read(f"data/progress/church/{name}.json"))
    assert held["about"].startswith("We add") and [a["name"] for a in held["flows"][name]["agreed"]["answers"]] == ["John Carter", "Paul Reed"]
    assert folk.do("check")[0] == 0 and "yes from everyone" not in folk.do("requests")[1] and "every elder" in folk.do("requests")[1]


def test_a_flow_for_the_church_may_begin_with_a_pause(folk):
    begin(folk)
    flow = folk.flow("belief", 'title = "What we believe"\non = "church"\n[steps.elders]\npause = "Every elder agrees."\nwho = { title = "elder" }\nyes = 2\n')
    assert folk.flows.problems(flow) == []
    agree(folk)
    folk.do("run", "belief", "--about", "The new wording")
    folk.do("answer", "belief", "elders", "yes", "--by", "john-carter", "--way", "email", "--words", "Yes")
    assert "passed" in folk.do("answer", "belief", "elders", "yes", "--by", "paul-reed", "--way", "email", "--words", "Yes")[1]
    assert any("needs 'after'" in p for p in folk.flows.problems(folk.flow("late", 'title = "S"\n[steps.a]\npause = "Look."\n')))


def test_people_whose_folder_is_gone_are_to_be_put_back(folk):
    import shutil

    begin(folk)
    shutil.rmtree(folk.home / "data/people")
    folk.people.forget()
    code, said = folk.do("pass", ID, "approve", "--by", "the pastor")
    assert code == 1 and "put back the last one that was saved" in said


# 184, 185: taken off a flow before its answer --------------------------------------------------------------


PLAIN = 'title = "Plain"\n[steps.keep]\ntool = "custom-look"\n'
POST = '[steps.youtube]\ntool = "post"\nwith = { place = "youtube" }\n'


def public(folk):
    return folk.records.is_public(folk.records.read(ID))


def posting(folk):
    """The flow posts after its pause, and there is another that posts and asks nobody."""
    folk.flow("sunday", FLOW.format(who="", missing="").replace('[steps.keep]\ntool = "custom-look"\n', POST))
    folk.flow("plain", 'title = "Plain"\n' + POST)
    folk.write("config/youtube.toml", 'way = "website"\n')
    folk.providers.config.cache_clear()
    agree(folk)


@pytest.mark.parametrize("does", [[("leave", "sunday", ID), ("join", "plain", ID)], [("join", "plain", ID, "--instead")], [("join", "plain", ID), ("leave", "sunday", ID)],
                                  [("set", ID, "hidden", "true"), ("leave", "sunday", ID), ("join", "plain", ID), ("set", ID, "hidden", "false")]])
def test_a_sermon_that_left_before_its_answer_is_let_out_by_no_other_flow(folk, does):
    begin(folk)
    plays(folk)
    folk.flow("plain", PLAIN)
    agree(folk)
    for each in does:
        assert folk.do(*each)[0] == 0
    folk.do("go")
    folk.do("note", ID, "x")
    assert not public(folk) and "before it had its answer" in folk.do("show", ID)[1]
    assert folk.do("set", ID, "public", "true")[0] == 1
    assert folk.do("set", ID, "public", "true", "--by", "ada-vale", "--way", "chat", "--words", "Let it go out.")[0] == 0 and public(folk)
    folk.do("join", "plain", ID)
    assert public(folk)


def test_a_yes_on_another_flow_lets_it_out(folk):
    begin(folk)
    plays(folk)
    folk.flow("other", FLOW.format(who="", missing=""))
    agree(folk)
    folk.do("leave", "sunday", ID)
    folk.do("join", "other", ID)
    folk.do("go")
    assert not public(folk)
    assert "passed" in said_by(folk, "paul-reed")[1]
    assert public(folk) and not folk.flows.left_unanswered(folk.records.read(ID))


@pytest.mark.parametrize("how", ["dropped", "gone"])
def test_whatever_the_flows_say_by_then(folk, how):
    begin(folk)
    plays(folk)
    without_the_pause(folk) if how == "dropped" else (folk.home / "flows/sunday.toml").unlink()
    assert folk.do("set", ID, "public", "true")[0] == 1
    folk.do("leave", "sunday", ID)
    code, said = folk.do("set", ID, "public", "true")
    assert code == 1 and "before it had its answer" in said and not public(folk)


@pytest.mark.parametrize("after", [("leave", "sunday", ID), None])
def test_nor_is_it_posted_by_a_tool_run_by_itself(folk, after):
    begin(folk)
    posting(folk)
    if after:
        folk.do(*after)
    else:
        (folk.home / "flows/sunday.toml").unlink()
    code, said = folk.do("use", "post", ID, "--place", "youtube")
    assert code == 1 and ("before it had its answer" in said or "waits for the answer at 'approve'" in said), said


def test_nor_by_a_flow_that_posts_and_asks_nobody(folk):
    begin(folk)
    posting(folk)
    folk.do("leave", "sunday", ID)
    folk.do("join", "plain", ID)
    where = folk.flows.state(folk.flows.get("plain"), folk.records.read(ID))["youtube"]
    assert "before it had its answer" in where["why"]
    code, said = folk.do("do", ID, "youtube", "--again")
    assert code == 1 and "before it had its answer" in said


def test_a_no_stands_also_when_it_is_put_on_the_flow_again(folk):
    begin(folk)
    for does in ([("join", "sunday", ID)], [("leave", "sunday", ID), ("join", "sunday", ID)]):
        said_by(folk, "john-carter", "no", "email", "Not like this")
        for each in does:
            folk.do(*each)
        folk.do("go")
        assert "no still holds it" in said_by(folk, "paul-reed")[1]


def test_where_nobody_is_written_down_leaving_is_as_it_was(folk):
    folk.flow("sunday", FLOW.format(who="", missing=""))
    folk.flow("plain", PLAIN)
    folk.sermon(ID, flow="sunday", title="Saved by Grace", date="2027-01-03", passage="Ephesians 2:8")
    plays(folk)
    folk.do("leave", "sunday", ID)
    folk.do("join", "plain", ID)
    assert public(folk) and "waits" not in folk.records.read(ID)["sources"]


def test_a_mark_is_no_fault_in_the_data(folk):
    begin(folk)
    folk.do("leave", "sunday", ID)
    report = folk.check.check()
    assert not report.errors and not [w for w in report.warnings if "'sources' names" in w]


# 187: what was decided is kept -------------------------------------------------------------------------------


def put(folk, about, *more):
    return folk.do("run", "change what the church believes", "--about", about, *more)


def says(folk, who, said, words):
    return folk.do("answer", "change-what-the-church-believes", "agreed", said, "--by", who, "--way", "email", "--words", words)[1]


def test_every_decision_is_kept_and_shown(folk):
    begin(folk, table=BELIEF)
    for n in ("one", "two", "three"):
        assert put(folk, f"Line {n}")[0] == 0
        says(folk, "john-carter", "yes", f"Yes to {n}")
        assert "passed" in says(folk, "paul-reed", "yes", f"And I to {n}")
    said = folk.do("show", "change-what-the-church-believes")[1]
    for n in ("one", "two", "three"):
        assert f"Line {n}" in said and f'John Carter, yes, by email: "Yes to {n}"' in said and f"And I to {n}" in said, said
    assert folk.do("check")[0] == 0


def test_a_no_stands_when_the_same_is_put_again_later(folk):
    begin(folk, table=BELIEF)
    put(folk, "We baptise believers.")
    says(folk, "john-carter", "no", "No, not so")
    put(folk, "We baptise believers. All.", "--again")
    assert put(folk, "We baptise believers.", "--again")[0] == 0
    assert "A no holds it" in folk.do("next", "change-what-the-church-believes")[1]
    assert "no still holds it" in says(folk, "paul-reed", "yes", "Good")
    assert "passed" in says(folk, "john-carter", "yes", "I see it now")
    put(folk, "We baptise believers.")  # passed, and put again: everybody is asked again
    assert "1 of 2" in says(folk, "paul-reed", "yes", "Still good")


def test_a_no_that_was_settled_and_not_taken_back_stands_too(folk):
    begin(folk, table=BELIEF)
    put(folk, "We sell the hall.")
    says(folk, "john-carter", "no", "Never")
    assert "passed" in folk.do("answer", "change-what-the-church-believes", "agreed", "settled", "--by", "ada-vale", "--way", "chat", "--words", "We talked")[1]
    put(folk, "We sell the hall.")
    assert "A no holds it" in folk.do("next", "change-what-the-church-believes")[1]


# 188, 189, 190 ----------------------------------------------------------------------------------------------------


def test_on_a_second_machine_nobody_is_written_down(folk):
    import shutil

    folk.write("config/data.toml", '[kept]\nperson = "machine"\n')
    folk.contracts._church_kept.cache_clear()
    begin(folk)
    shutil.rmtree(folk.home / "work/person")
    shutil.rmtree(folk.home / "work/_kit/agreed-people")
    folk.agreed._forget()
    before = {p for p in folk.home.rglob("*") if p.is_file()}
    import platform

    for does in (("people", "add", "Eve Hill", "--title", "admin", "--reach", "chat"), ("people", "admin", "Eve Hill", "--reach", "chat", "--instead-of", "ada-vale", "--why", "x")):
        code, said = folk.do(*does)
        assert code == 1 and "are kept on the machine" in said and platform.node() in said, said
    assert {p for p in folk.home.rglob("*") if p.is_file()} == before
    assert platform.node() in folk.do("people")[1] and platform.node() in folk.do("next", ID)[1]
    assert folk.check.check().errors == []


def test_two_at_one_address_are_noted_also_once_that_is_agreed_to(folk):
    begin(folk)
    folk.do("people", "add", "Jon Carter", "--title", "elder", "--email", "john@example.org")
    agree(folk)
    report = folk.check.check()
    assert any("John Carter and Jon Carter are reached at the same place" in n for n in report.notes) and report.errors == []


def test_the_guide_says_which_numbers_are_refused(folk):
    from conftest import REPO

    assert "It can't recognize other phone numbers" in " ".join((REPO / "docs/people.md").read_text(encoding="utf-8").split()) and "settle = { title = \"elder\" }" in (REPO / "docs/people.md").read_text(encoding="utf-8")
    begin(folk)
    assert said_by(folk, "paul-reed", "yes", "email", "Call 0171 555 0100, Psalm 119:105-112")[0] == 0


def test_people_and_what_was_agreed_both_gone_are_asked_of_git(folk):
    import shutil

    for args in (("init", "-q"), ("config", "user.email", "t@example.org"), ("config", "user.name", "T")):
        subprocess.run(["git", *args], cwd=folk.home, check=True)
    begin(folk)
    subprocess.run(["git", "add", "-A"], cwd=folk.home, check=True)
    subprocess.run(["git", "commit", "-qm", "x"], cwd=folk.home, check=True)
    shutil.rmtree(folk.home / "data/agreed")
    shutil.rmtree(folk.home / "data/people")
    folk.agreed._forget()
    code, said = folk.do("pass", ID, "approve", "--by", "the pastor")
    assert code == 1 and "is gone" in said
    assert any("is gone" in e for e in folk.check.check().errors)


# 191: a second flow that posts and asks nobody, put beside the one that waits -----------------------------


QUICK = 'title = "Quick"\nexpects = ["title", "recording", "wording"]\n[steps.youtube]\ntool = "post"\nwith = { place = "youtube" }\n'
WAITS = FLOW.format(who='who = { title = "elder" }', missing="").replace('[steps.keep]\ntool = "custom-look"', '[steps.youtube]\ntool = "post"\nwith = { place = "youtube" }')


def beside(folk, first=WAITS, second=QUICK):
    begin(folk)
    folk.write("config/youtube.toml", 'way = "website"\n[setup]\ntrial_post = true\n')
    folk.write("flows/sunday.toml", first)
    folk.write("flows/quick.toml", second)
    folk.providers.config.cache_clear()
    agree(folk)
    assert folk.do("join", "quick", ID)[0] == 0


def quick(folk, step="youtube"):
    return folk.flows.state(folk.flows.get("quick"), folk.records.read(ID))[step]["why"]


def test_a_flow_that_asks_nobody_is_no_way_round_one_that_waits(folk):
    beside(folk)
    assert "waits for the answer at 'approve' on the flow sunday" in quick(folk)
    for how in ([], ["--again"]):
        code, said = folk.do("do", ID, "quick.youtube", *how)
        assert code == 1 and "waits for the answer at 'approve'" in said, said
    said_by(folk, "john-carter", "no", words="Do not post this")
    assert "waits for the answer" in quick(folk)
    path = folk.home / "flows/sunday.toml"
    path.rename(folk.home / "flows/sunday.off")
    assert "waits for the answer" in quick(folk)  # a file that is gone lets nothing out: what was agreed to goes on
    (folk.home / "flows/sunday.off").rename(path)
    assert said_by(folk, "john-carter", "yes", words="Now it may be posted.")[0] == 0
    assert "waits for the answer" not in quick(folk)


def test_it_holds_the_same_place_alone_and_two_that_ask_each_other_come_to_an_end(folk):
    both = lambda paused, free: (FLOW.format(who='who = { title = "elder" }', missing="").split("[steps.keep]")[0].replace("[steps.look]", 'expects = ["recording", "wording"]\n[steps.look]', 1)
                                 + f'[steps.{paused}]\ntool = "post"\nafter = ["approve"]\nwith = {{ place = "{paused}" }}\n[steps.{free}]\ntool = "post"\nafter = ["look"]\nwith = {{ place = "{free}" }}\n')
    beside(folk, both("youtube", "facebook"), both("facebook", "youtube").replace("Sunday", "Quick"))
    folk.do("go")
    assert "on the flow sunday" in quick(folk)
    state = folk.flows.state(folk.flows.get("sunday"), folk.records.read(ID))
    assert "on the flow quick" in state["facebook"]["why"]
    folk.write("flows/quick.toml", QUICK.replace("youtube", "spotify"))
    agree(folk)
    assert "waits for the answer" not in quick(folk, "spotify")


def test_a_church_with_nobody_written_down_has_its_flows_as_they_were(church, capsys):
    church.write("custom/tasks/look.json", json.dumps({"title": "Look", "about": "Look.", "needs": ["title"]}))
    church.own_tool("look", 'task = "custom-look"\nkind = "program"\ntitle = "Look"\nabout = "Look."\n', "def run(job):\n    return {}\n")
    church.flow("sunday", WAITS.replace('who = { title = "elder" }', ""))
    church.flow("quick", QUICK)
    church.sermon(ID, flow="sunday", title="Saved by Grace", date="2027-01-03")
    church.kit("join", "quick", ID, capsys=capsys)
    assert "waits for the answer" not in church.flows.state(church.flows.get("quick"), church.records.read(ID))["youtube"]["why"]


def test_a_clip_is_held_beside_another_flow_too_and_kit_show_says_when_it_is_held(folk):
    begin(folk)
    folk.write("config/facebook.toml", 'way = "website"\n[setup]\ntrial_clip = true\n')
    post = '[steps.facebook]\ntool = "post-clip"\nwith = { place = "facebook" }\n'
    folk.write("flows/clips.toml", 'title = "C"\non = "clip"\nahead = true\nexpects = ["stretch", "video", "wording"]\n[steps.words]\ntool = "custom-see"\n[steps.look]\npause = "Is it right?"\nafter = ["words"]\nwho = { title = "elder" }\n' + post + 'after = ["look"]\n')
    folk.write("custom/tasks/see.json", json.dumps({"title": "See", "about": "See.", "scope": "clip", "needs": ["title"]}))
    folk.own_tool("see", 'task = "custom-see"\nkind = "program"\ntitle = "See"\nabout = "See."\n', "def run(job):\n    return {}\n")
    folk.write("flows/fast.toml", 'title = "F"\non = "clip"\nahead = true\nexpects = ["stretch", "video", "wording"]\n' + post)
    folk.providers.config.cache_clear()
    agree(folk)
    clip = folk.records.new("clip", "2027-01-03-a-gift", sermon=ID, title="A gift", stretch={"start": 1.0, "end": 9.0})
    clip.work["flows"] = {"clips": {}, "fast": {}}
    folk.records.save(clip)
    ref = "clip/2027-01-03-a-gift"
    assert "waits for the answer at 'look' on the flow clips" in folk.flows.state(folk.flows.get("fast"), folk.records.read(ref))["facebook"]["why"]
    assert "held back" not in folk.do("show", ref)[1]
    folk.do("leave", "clips", ref)
    code, said = folk.do("show", ref)
    assert "held back: it was taken off the flow 'clips' before it had its answer" in said and "Ask them first" in said, said
    assert folk.do("set", ref, "public", "true", "--by", "ada-vale")[0] == 1
    assert folk.do("set", ref, "public", "true", "--by", "ada-vale", "--way", "chat", "--words", "It may go.")[0] == 0
    assert "held back" not in folk.do("show", ref)[1]


def test_a_clip_that_was_left_and_joined_again_goes_out_with_its_yes(folk):
    """The road a church took to have a stuck clip go on: it is held until there is a yes, and not for good."""
    begin(folk)
    folk.write("config/facebook.toml", 'way = "website"\n[setup]\ntrial_clip = true\n')
    folk.write("custom/tasks/see.json", json.dumps({"title": "See", "about": "See.", "scope": "clip", "needs": ["title"]}))
    folk.own_tool("see", 'task = "custom-see"\nkind = "program"\ntitle = "See"\nabout = "See."\n', "def run(job):\n    return {}\n")
    folk.write("flows/clips.toml", 'title = "C"\non = "clip"\nahead = true\nexpects = ["stretch", "video", "wording"]\n[steps.words]\ntool = "custom-see"\n[steps.look]\npause = "Is it right?"\nafter = ["words"]\nwho = { title = "elder" }\n'
               '[steps.facebook]\ntool = "post-clip"\nwith = { place = "facebook" }\nafter = ["look"]\n')
    folk.providers.config.cache_clear()
    agree(folk)
    ref = "clip/2027-01-03-a-gift"
    clip = folk.records.new("clip", "2027-01-03-a-gift", sermon=ID, title="A gift", stretch={"start": 1.0, "end": 9.0})
    clip.work["flows"] = {"clips": {}}
    folk.records.save(clip)
    folk.do("leave", "clips", ref)
    assert folk.flows.left_unanswered(folk.records.read(ref))
    assert folk.do("join", "clips", ref)[0] == 0
    folk.do("go")
    folk.do("next", ref)
    code, said = folk.do("answer", ref, "look", "yes", "--by", "john-carter", "--way", "email", "--words", "It is good.")
    assert code == 0 and not folk.flows.left_unanswered(folk.records.read(ref)), said
    assert "before it had its answer" not in folk.flows.state(folk.flows.get("clips"), folk.records.read(ref))["facebook"]["why"]


# 192 --------------------------------------------------------------------------------------------------


def test_words_given_in_one_second_keep_their_order_and_old_ones_are_read(folk, monkeypatch):
    begin(folk)
    at = (datetime.now(timezone.utc) + timedelta(hours=1)).replace(microsecond=0).isoformat()  # after what the church was begun with, whatever day this runs
    monkeypatch.setattr(folk.history, "now", lambda: at)
    folk.write(f"data/agreed/words/{at[:19].replace(':', '-')}-ffffff.json", json.dumps({"at": at, "words": "old"}))
    for n in range(8):
        folk.write("config/transcribe.toml", f"much = {n + 6}\n")
        folk.tools.config.cache_clear() if hasattr(folk.tools.config, "cache_clear") else None
        agree(folk, words=f"Word {n}.")
    given = [w.get("words") for w in folk.agreed.words()]
    assert given[-9:] == ["old", *(f"Word {n}." for n in range(8))]


# 194: a clip whose sermon was refused ------------------------------------------------------------------


@pytest.mark.parametrize("how", ["left", "changed"])
def test_a_clip_does_not_go_out_when_its_sermon_was_refused_and_left_or_its_flow_lost_the_pause(folk, how):
    begin(folk)
    folk.write("config/facebook.toml", 'way = "website"\n[setup]\ntrial_clip = true\n')
    folk.write("flows/clips.toml", 'title = "C"\non = "clip"\nexpects = ["stretch", "video", "wording"]\n[steps.facebook]\ntool = "post-clip"\nwith = { place = "facebook" }\n')
    folk.providers.config.cache_clear()
    agree(folk)
    clip = folk.records.new("clip", "2027-01-03-a-gift", sermon=ID, title="A gift", stretch={"start": 1.0, "end": 9.0})
    clip.work["flows"] = {"clips": {}}
    folk.records.save(clip)
    said_by(folk, "john-carter", "no", words="Do not post this")
    folk.do("leave", "sunday", ID) if how == "left" else without_the_pause(folk)
    first = folk.days.sermon_first(folk.flows.get("clips"), folk.records.read("clip/2027-01-03-a-gift"))
    assert "a clip does not go out before its sermon" in first, first
    code, said = folk.do("use", "post-clip", "clip/2027-01-03-a-gift", "--place", "facebook")
    assert code == 1 and "before its sermon" in said, said
