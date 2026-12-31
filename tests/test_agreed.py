"""What somebody who may has agreed to: a change without a word, whose word it takes, where people
are kept, and that an address gets nowhere. The church is the one of test_people.py."""

import json
from datetime import datetime, timedelta

import pytest

from test_people import FLOW, ID, PREACHER, agree, begin, folk, said_by  # noqa: F401  (folk is a fixture)


# What was agreed to -------------------------------------------------------------------------------


def test_a_flow_that_is_changed_without_a_word_goes_on_as_it_was_until_there_is_one(folk):
    begin(folk)
    path = folk.home / "flows/sunday.toml"
    path.write_text("# a comment\n" + path.read_text(encoding="utf-8"), encoding="utf-8")
    assert folk.agreed.changes() == []  # nobody is asked about a comment
    path.write_text(path.read_text(encoding="utf-8").replace("The card is right.", "Whatever."), encoding="utf-8")
    said = folk.do("next", ID)[1]
    assert "ready   approve: a pause for a person. The card is right." in said and "a change waits for a yes: the flow “Sunday”" in said, said
    code, said = folk.do("agree", "--by", "ada-vale", "--way", "chat", "--words", "Yes")
    assert code == 1 and "had not been shown" in said  # a word is about something they were shown
    code, said = folk.do("agree", "--by", "john-carter", "--way", "email", "--words", "Yes")
    assert code == 1 and "may agree to none of this" in said and "Ada Vale (chat)" in said
    assert "agreed to by Ada Vale" in folk.do("agree", "--by", "ada-vale", "--way", "chat", "--words", "Yes, change the question")[1]
    assert folk.flows.get("sunday").steps["approve"].pause == "Whatever."  # from the yes on
    assert "passed" in said_by(folk, "john-carter")[1]
    assert folk.agreed.words()[-1]["words"] == "Yes, change the question"


def test_a_setting_that_was_changed_counts_from_the_yes_on_and_stops_nothing(folk):
    begin(folk)
    folk.write("config/custom-look.toml", "")
    folk.write("config/email.toml", 'way = "built-in"\nsubject = "Church"\n[setup]\nround_trip = true\n')
    said = folk.do("next", ID)[1]
    assert "blocked" not in said and "new settings for “Email” (email)" in said and folk.providers.config("email") == {"setup": {"round_trip": True}}
    agree(folk)
    folk.write("config/email.toml", 'way = "built-in"\nsubject = "Church"\n[setup]\nround_trip = false\n')
    assert folk.agreed.changes() == []  # what somebody has seen to work is no setting
    folk.write("config/email.toml", 'way = "built-in"\nsubject = "Another"\n')
    folk.agreed._read_again()
    assert folk.providers.config("email")["subject"] == "Church"
    with folk.agreed.as_written():
        assert folk.providers.config("email")["subject"] == "Another"
    agree(folk)
    assert folk.providers.config("email")["subject"] == "Another"
    assert folk.check.check().errors == []  # saving is never stopped by it


def test_a_new_title_or_way_counts_for_nothing_until_it_is_agreed_to(folk):
    begin(folk)
    folk.do("people", "change", "mia-lund", "--title", "elder")
    assert "not one of those" in said_by(folk, "mia-lund")[1]
    folk.do("people", "change", "paul-reed", "--email", "somebody.else@example.org")
    code, said = folk.do("agree")
    assert "Paul Reed is reached by email in another place than before" in said and "example.org" not in said and "Mia Lund has the title elder now" in said
    assert "so paul@example.org is where they are asked" in folk.do("people", "show", "paul-reed")[1]
    # His own word by the way he had is enough for where he is reached, and for nothing else.
    code, said = folk.do("agree", "--by", "paul-reed", "--way", "email", "--words", "Yes, that is my new address")
    assert code == 0 and "agreed to by Paul Reed" in said and "still waits: Mia Lund has the title elder" in said, said
    assert "passed" in said_by(folk, "paul-reed")[1]


def test_the_table_is_judged_by_the_one_agreed_to(folk):
    begin(folk)
    folk.write("config/who-may.toml", 'approve = { title = "elder" }\nchange_this = { title = "elder" }\n')
    folk.do("agree")
    code, said = folk.do("agree", "--by", "john-carter", "--way", "email", "--words", "Yes")
    assert code == 1 and "may agree to none" in said


def test_there_is_always_an_admin(folk):
    begin(folk)
    code, said = folk.do("people", "remove", "ada-vale")
    assert code == 1 and "there is always one" in said
    folk.do("people", "change", "ada-vale", "--no-title", "admin")
    folk.do("agree")
    code, said = folk.do("agree", "--by", "ada-vale", "--way", "chat", "--words", "Take it off me")
    assert code == 1 and "Nothing was recorded" in said
    folk.do("people", "change", "john-carter", "--title", "admin")
    agree(folk)
    assert [p.id for p in folk.agreed.those_who("change_this")] == ["john-carter"]


def test_an_admin_who_has_gone(folk):
    begin(folk)
    assert folk.do("people", "admin", "john-carter")[0] == 1
    code, said = folk.do("people", "admin", "john-carter", "--instead-of", "ada-vale", "--why", "Ada moved away and cannot be reached.")
    assert code == 0 and "took nobody's word" in said
    assert "John Carter is an admin in the place of Ada Vale" in folk.read("agent/decisions.md")
    folk.do("people", "change", "ada-vale", "--no-title", "admin")
    agree(folk, "john-carter", "email")
    assert folk.do("people", "remove", "ada-vale")[0] == 0


def test_somebody_taken_off_is_gone_and_their_yes_stays_by_name(folk):
    begin(folk, who='who = { title = "elder" }\nyes = 2')
    said_by(folk, "john-carter")
    folk.do("people", "remove", "john-carter")
    agree(folk)
    assert not folk.records.path_for("person/john-carter").exists() and json.loads(folk.read("data/agreed/people/john-carter.json")) == {"gone": True}
    assert "John Carter said yes" in folk.do("next", ID)[1]


def test_kit_migrate_carries_what_was_agreed_over(folk, monkeypatch):
    begin(folk)
    from kit import migrate

    monkeypatch.setattr(migrate, "main", lambda dry_run: folk.write("config/make-card.toml", 'x = 1\n') and 0 or 0)
    folk.do("migrate")
    assert folk.agreed.changes() == []
    folk.write("config/post.toml", 'provider = "x"\n')
    folk.do("migrate")
    assert [c.key for c in folk.agreed.changes()] == ["setting config/post.toml"]  # what waited before still waits


def test_correcting_takes_a_name_only_where_the_church_wrote_the_line(folk):
    begin(folk)
    assert folk.do("set", ID, "title", "Grace")[0] == 0
    folk.write("config/who-may.toml", 'approve = { title = "elder" }\ncorrect = { title = "elder" }\n')
    agree(folk)
    code, said = folk.do("set", ID, "title", "Grace Alone")
    assert code == 1 and "Say whose word this is" in said
    assert folk.do("set", ID, "title", "Grace Alone", "--by", "mia-lund")[0] == 1
    assert folk.do("set", ID, "title", "Grace Alone", "--by", "paul-reed")[0] == 0
    assert folk.records.read(ID)["history"][-1]["note"] == "By Paul Reed"


def test_a_churchs_own_action(folk):
    begin(folk, table='approve = { title = "elder" }\n"change the wording on the website" = { title = "elder", then = "propose" }\n')
    assert "any elder: change the wording on the website. Then: prepare it" in folk.do("requests")[1]
    assert folk.do("may", "change the wording on the website", "--by", "paul-reed", "--way", "email") == (0, "yes. Prepare it, and ask the owner before you do it.\n")
    assert folk.do("may", "change the wording on the website", "--by", "mia-lund")[0] == 1
    assert folk.do("may", "sing", "--by", "paul-reed")[0] == 1


# Where they are kept -------------------------------------------------------------------------------


@pytest.mark.parametrize("private, own, good", [((True, "a/b"), "", True), ((False, "a/b"), "", False), ((None, ""), "", False), ((None, ""), "repository", True), ((False, "a/b"), "repository", False), ((False, "a/b"), "machine", True)])
def test_nobody_is_written_down_where_others_can_read(folk, private, own, good):
    folk.private_is = private
    if own:
        folk.write("config/data.toml", f'[kept]\nperson = "{own}"\n')
        folk.contracts._church_kept.cache_clear()
    code, said = folk.do("people", "add", "Ada Vale", "--title", "admin", "--reach", "chat")
    assert (code == 0) is good, said
    assert (folk.home / "data/people").exists() is (good and own != "machine")
    assert not list(folk.home.rglob("*.tmp"))


@pytest.mark.parametrize("private, stops", [(True, False), (False, True), (None, True)])
def test_nothing_is_saved_once_the_repository_has_turned_public(folk, private, stops):
    begin(folk)
    assert bool(folk.people.why_not_saved(private)) is stops
    code = type("C", (), {"is_private": staticmethod(lambda s, w: private), "repository": staticmethod(lambda s: "grace/church")})
    folk.providers.module, keep = (lambda provider: code), folk.providers.module
    try:
        github = folk.providers.get("github")
        if stops:
            with pytest.raises(folk.private.NotSaved, match="how people are reached"):
                folk.private.make_sure(github, github.ways[0], on_purpose=2)
        else:
            folk.private.make_sure(github, github.ways[0])
    finally:
        folk.providers.module = keep


def test_a_list_is_taken_in_and_one_that_is_read_when_needed_is_kept_nowhere(folk, tmp_path):
    begin(folk)
    path = tmp_path / "list.csv"
    path.write_text("First name;Last name;E-mail;Giving\nRuth;Lee;ruth@example.org;40\nJohn;Carter;x@example.org;1\nBad;One;no address;2\n", encoding="utf-8")
    code, said = folk.do("people", "take-in", str(path))
    assert code == 1 and "1 written down, 1 there already" in said and "number 3" in said and "not read, since nothing uses it: Giving" in said, said
    assert "example.org" not in said and "no address" not in said.replace("is no address", "")
    folk.write("config/people.toml", f'from = "{path.as_posix()}"\n')
    agree(folk)
    assert "3 people are on the church's list" in folk.do("people", "everyone")[1]
    before = {p for p in folk.home.rglob("*") if p.is_file()}
    assert "Ruth Lee, email: ruth@example.org" in folk.do("people", "everyone", "ruth")[1]
    assert {p for p in folk.home.rglob("*") if p.is_file()} == before


def test_an_address_gets_into_nothing_the_kit_makes_or_keeps_elsewhere(folk):
    begin(folk, who=PREACHER)
    folk.do("asked", ID, "approve", "--of", "tom-hale", "--way", "email")
    said_by(folk, "tom-hale")
    folk.do("people", "change", "tom-hale", "--email", "tom.new@example.org")
    out = "".join(folk.do(*c)[1] for c in (("next",), ("next", ID), ("show", ID), ("people",), ("agree",), ("check",), ("go",), ("flows",), ("requests",), ("providers",)))
    assert "example.org" not in out
    folk.do("flows", "write")
    agree(folk)
    held = [p for p in folk.home.rglob("*") if p.is_file() and b"example.org" in p.read_bytes()]
    assert held and all(p.parent == folk.home / "data/people" for p in held), held


def test_a_bulletin_reads_no_people(folk):
    assert folk.bulletins._data_problems("records", {"type": "person", "label": "{name}"}) and folk.bulletins._data_problems("piece", {"of": "person", "piece": "reach"})


def test_where_people_or_services_stay_on_the_machine_a_sermons_work_names_nobody(folk):
    folk.write("config/data.toml", '[kept]\nservice = "machine"\n')
    folk.contracts._church_kept.cache_clear()
    begin(folk, who=PREACHER)
    folk.do("asked", ID, "approve", "--of", "tom-hale", "--way", "email")
    assert "Tom Hale" in folk.do("next", ID)[1]
    said_by(folk, "tom-hale")
    held = (folk.home / f"data/sermons/{ID}.json").read_text() + "".join(p.read_text() for p in (folk.home / "data/progress").rglob("*.json"))
    assert "tom-hale" not in held and "Tom Hale" not in held and "person/" in held


# What is wrong with what was written ------------------------------------------------------------------


@pytest.mark.parametrize("lines, says", [
    ('yes = 2', "'yes' needs 'who'"), ('who = "elder"', "says whom like this"), ('who = { titel = "elder" }', "'titel' is not known"), ('who = { title = "elder" }\nyes = 0', "'yes' is 0"),
    ('who = { title = "elder" }\nyes = true', "'yes' is True"), ('who = { title = "elder" }\nin_turn = "soon"', "'in_turn' is 'soon'"),
    ('who = { title = "elder" }\nno_answer = [{ after = "later", who = { title = "admin" } }]', "'after' is how long"),
    ('who = { title = "elder" }\nno_answer = [{ after = "1 day" }]', "either 'who'"), ('who = { title = "elder" }\nno_answer = [{ after = "1 day", way = "next", to = "sign" }]', "'to' is 'sign'"),
])
def test_a_pause_that_does_not_say_whom_is_told_so(folk, lines, says):
    flow = folk.flow("sunday", FLOW.format(who=lines, missing=""))
    assert any(says in p for p in folk.flows.problems(flow)), folk.flows.problems(flow)


def test_who_is_for_a_pause(folk):
    flow = folk.flow("sunday", 'title = "S"\n[steps.look]\ntool = "custom-look"\nwho = { title = "elder" }\n')
    assert any("this step is no pause" in p for p in folk.flows.problems(flow))


@pytest.mark.parametrize("text, says", [('aprove_posts = { title = "elder" }', "not something of the kit's to do"), ('approve = "elder"', "is written like this"), ('settle = { role = "media" }', "'role' is not known here"),
                                        ('settle = { title = "elder", then = "do" }', "'then' is for a thing"), ('"sing" = { title = "elder", then = "always" }', "'then' is 'always'")])
def test_what_is_wrong_with_the_table(folk, text, says):
    folk.write("config/who-may.toml", text + "\n")
    assert any(says in e for e in folk.check.check().errors), folk.check.check().errors


def test_a_flows_page_says_whom_it_asks(folk):
    flow = folk.flow("sunday", FLOW.format(who=PREACHER, missing='[missing]\nwho = { role = "preacher" }\n'))
    page = folk.flows.page(flow)
    assert "whoever is preacher that day" in page and "With no answer after 3 hours: whoever is media that day, to find out." in page and "Whom to ask for what is missing" in page


def test_a_run_for_the_church_takes_the_next_service(folk):
    begin(folk)
    folk.write("custom/tasks/ring.json", json.dumps({"title": "Ring", "about": "Ring.", "scope": "church"}))
    folk.own_tool("ring", 'task = "custom-ring"\nkind = "program"\ntitle = "Ring"\nabout = "Ring."\n', "def run(job):\n    return {}\n")
    folk.flow("saturday", 'title = "Saturday"\non = "church"\n[steps.ring]\ntool = "custom-ring"\n[steps.answered]\npause = "The preacher has answered."\nafter = ["ring"]\nwho = { role = "media" }\n')
    agree(folk)
    for days in (400, 7):
        day = (datetime.now() + timedelta(days=days)).date().isoformat()
        folk.records.save(folk.records.new("service", f"{day}-m", date=day, name="M", serving=[{"role": "media", "names": ["Paul Reed" if days == 7 else "Mia Lund"]}]))
    folk.records.path_for("service/2027-01-03-morning").unlink()
    folk.do("run", "saturday")
    folk.do("do", "saturday", "ring")
    assert "Paul Reed (media that day)" in folk.do("next", "saturday")[1]
    assert "passed" in folk.do("answer", "saturday", "answered", "yes", "--by", "paul-reed", "--way", "email", "--words", "Here it is")[1]


def test_a_yes_to_a_design_takes_somebody_who_may(folk):
    begin(folk, table='approve_design = { title = "elder" }\n')
    for by, way, words, why in (("the pastor", "email", "Good", "Nobody is written down"), ("mia-lund", "email", "Good", "may not say yes to a design"), ("paul-reed", "chat", "Good", "not written down with the way"),
                                ("paul-reed", "email", " ", "in their own words")):
        with pytest.raises(SystemExit, match=why):
            folk.agreed.word_of(by, way, words, "approve_design")
    assert folk.agreed.word_of("paul-reed", "email", "Good", "approve_design").id == "paul-reed"


def test_the_website_shows_nobody_who_is_written_down(folk):
    from test_build import SITE

    begin(folk)
    folk.write("config/make-website.toml", SITE)
    agree(folk)
    assert "passed" in said_by(folk, "paul-reed", "yes", "email", "Zanzibar is fine")[1]
    record = folk.records.read(ID)
    record["media"] = [{"id": "podcast", "at": "podcast", "kind": "audio", "url": "https://example.com/1", "file_url": "https://example.com/1.mp3"}]
    folk.records.save(record)
    code, said = folk.do("make", "website", "--quick")
    assert code == 0, said
    pages = b"".join(p.read_bytes() for p in (folk.home / "dist").rglob("*") if p.is_file())
    assert b"Saved by Grace" in pages
    for word in (b"paul@", b"tom@", b"Paul Reed", b"paul-reed", b"Zanzibar", b"Mia Lund"):
        assert word not in pages, word


def test_a_congregation_is_read_quickly(folk, tmp_path):
    import time

    begin(folk)
    path = tmp_path / "all.csv"
    path.write_text("Name,Email\n" + "".join(f"Member {n},m{n}@example.org\n" for n in range(400)), encoding="utf-8")
    assert folk.do("people", "take-in", str(path))[0] == 0
    agree(folk)
    began = time.monotonic()
    folk.do("next", ID)
    assert time.monotonic() - began < 3


@pytest.mark.parametrize("answer, says", [(True, "written down"), (False, "anyone can read grace/church"), (None, "Do this one thing: open https://github.com/grace/church")])
def test_github_is_asked_whether_the_repository_is_private(church, capsys, monkeypatch, answer, says):
    church.write("config/github.toml", 'way = "git-push"\n')
    github = church.providers.module(church.providers.get("github"))
    asked = []
    monkeypatch.setattr(github, "repository", lambda settings: "grace/church")
    monkeypatch.setattr(github, "is_private", lambda settings, way: asked.append(way) or answer)
    code, said = church.kit("people", "add", "Ada Vale", "--title", "admin", "--reach", "chat", capsys=capsys)
    assert says in said and asked == ["git-push"] and (code == 0) is (answer is True)
