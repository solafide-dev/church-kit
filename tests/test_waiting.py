"""While a change waits for a yes everything goes on as it was; each can be taken or refused by itself; and the owner's word
in the agent's own chat counts, whatever ways they are asked by."""

import pytest

from tests.test_people import ID, agree, begin, folk, said_by  # noqa: F401 (a fixture)

FIRST = ("people", "add", "Ada Vale", "--title", "admin", "--email", "ada@example.org", "--reach", "muse-network=Ada Vale", "--at-once")


def test_the_owners_word_in_the_agents_own_chat_counts_and_nobody_elses_does(folk):
    folk.do(*FIRST)
    assert folk.agreed.owner().name == "Ada Vale" and "The owner: whoever writes in your own chat" in folk.do("people")[1]
    code, said = folk.do("people", "add", "John Carter", "--title", "elder", "--email", "john@example.org", "--by", "ada-vale", "--way", "chat", "--words", "Add John Carter, he's an elder.")
    assert code == 0 and "agreed to by Ada Vale, by chat: John Carter is new" in said and "It counts from now on" in said and "churchkit people hello john-carter" in said
    assert folk.people.find("john-carter").titles == ("elder",)
    code, said = folk.do("people", "change", "john-carter", "--title", "deacon", "--by", "john-carter", "--way", "chat", "--words", "I'm a deacon too")
    assert code == 1 and folk.people.find("john-carter").record["titles"] == ["elder"]  # and nothing was written
    with pytest.raises(SystemExit, match="own chat is Ada Vale's"):
        folk.agreed.check_way(folk.people.find("john-carter"), "chat")
    assert folk.do("may", "change_flows", "--by", "ada-vale", "--way", "chat")[1].startswith("yes")


def test_with_several_admins_it_is_written_down_who_writes_in_the_chat(folk):
    folk.do(*FIRST)
    folk.do("people", "add", "Paul Reed", "--title", "admin", "--email", "paul@example.org", "--by", "ada-vale", "--way", "chat", "--words", "Add Paul as an admin too")
    assert folk.agreed.owner().name == "Ada Vale"
    record = folk.people.find("ada-vale").record
    assert record["owner"] is True
    folk.do("people", "change", "paul-reed", "--owner", "--by", "paul-reed", "--way", "email", "--words", "It's me in the chat from now on")
    assert folk.agreed.owner().name == "Paul Reed"
    with pytest.raises(SystemExit):
        folk.agreed.check_way(folk.people.find("ada-vale"), "chat")


def test_a_church_from_before_with_two_admins_and_no_owner_is_told_to_say_who_it_is(folk):
    folk.do(*FIRST)
    folk.do("people", "add", "Paul Reed", "--title", "admin", "--email", "paul@example.org", "--by", "ada-vale", "--way", "chat", "--words", "Add Paul")
    for who in ("ada-vale", "paul-reed"):  # as they were written before 0.12
        record = folk.people.find(who).record
        record.pop("owner", None)
        folk.records.save(record)
    folk.people.forget()
    folk.do("agree")
    folk.do("agree", "--by", "paul-reed", "--way", "email", "--words", "Yes")
    assert folk.agreed.owner() is None
    with pytest.raises(SystemExit, match="several admins"):
        folk.agreed.check_way(folk.people.find("ada-vale"), "chat")


def test_the_owner_is_asked_in_the_chat_they_are_in(folk):
    begin(folk, table='approve = { title = "admin" }\n')
    folk.do("people", "change", "ada-vale", "--reach", "muse-network=Ada Vale", "--email", "ada@example.org", "--no-reach", "chat", "--at-once", "--by", "ada-vale", "--way", "chat", "--words", "Use my email")
    assert folk.people.find("ada-vale").ways == ["muse-network", "email"]
    assert "Ada Vale (admin): in your chat, if you are talking with them now, and that is enough; or else by muse-network and email" in folk.do("next", ID)[1]
    assert "If you are talking with Ada Vale in your own chat now, ask there, and by no other way." in folk.do("ask", "--at", ID, "approve")[1]
    folk.do("asked", ID, "approve", "--of", "ada-vale", "--way", "chat")
    assert "Ask now" not in folk.do("next", ID)[1]  # nor by the other ways, since they were asked where they are
    assert "passed" in said_by(folk, "ada-vale", way="chat")[1]


def test_each_change_is_taken_or_refused_by_itself(folk):
    begin(folk)
    flow, table = folk.home / "flows/sunday.toml", folk.home / "config/who-may.toml"
    before = flow.read_text(encoding="utf-8")
    flow.write_text(before.replace('[steps.keep]\ntool = "custom-look"\nafter = ["approve"]\n', ""), encoding="utf-8")
    table.write_text('# ours\napprove = { title = ["elder", "admin"] }\nsettle = { title = "elder" }\n', encoding="utf-8")
    said = folk.do("agree")[1]
    assert "1. The flow “Sunday”" in said and "“Look” goes away." in said and "--was agreed" in said
    assert "2. Who may say yes where a question names nobody" in said and "Before: any elder says yes. After: any elder, or the admin says yes." in said
    assert "3. Who may settle" in said and "Each can be taken or refused by itself" in said and "flows/sunday.toml:" not in said
    code, said = folk.do("agree", "--refuse", "1", "--by", "ada-vale", "--way", "chat", "--words", "No, keep that step")
    assert code == 0 and flow.read_text(encoding="utf-8").count("[steps.") == 3 and folk.flows.get("sunday").steps.keys() >= {"keep"}, said
    assert "still waiting for a yes" in said and folk.agreed.words()[-1]["refused"] == ["flow sunday"]
    folk.do("agree")
    folk.do("agree", "--only", "2", "--by", "ada-vale", "--way", "chat", "--words", "Elders can settle it")
    assert folk.agreed.table().whose("settle") == ((("title", "elder"),),) and folk.agreed.table().approve.who == ((("title", "elder"),),)
    folk.do("agree")
    folk.do("agree", "--refuse", "1", "--by", "ada-vale", "--way", "chat", "--words", "No")
    assert folk.agreed.changes() == [] and folk.who_may.written() == {"approve": {"title": "elder"}, "settle": {"title": "elder"}}


def test_a_refused_file_comes_back_as_it_was_saved_and_a_new_one_goes(folk):
    import subprocess

    begin(folk)
    folk.write("config/email.toml", '# how we write\nway = "built-in"\n')
    agree(folk)
    for command in (["init", "-q"], ["add", "config", "flows"], ["-c", "user.name=a", "-c", "user.email=a@example.org", "commit", "-qm", "a"]):
        subprocess.run(["git", *command], cwd=folk.home, check=True)
    folk.write("config/email.toml", 'way = "built-in"\nsubject = "X"\n')
    folk.write("config/youtube.toml", 'way = "website"\n')
    folk.do("agree")
    folk.do("agree", "--refuse", "1,2", "--by", "ada-vale", "--way", "chat", "--words", "No to both")
    assert (folk.home / "config/email.toml").read_text(encoding="utf-8") == '# how we write\nway = "built-in"\n'
    assert not (folk.home / "config/youtube.toml").exists() and (folk.home / "work/_kit/refused/youtube.toml").exists()


def test_a_new_flow_does_nothing_and_one_that_was_taken_out_goes_on_until_the_yes(folk):
    begin(folk)
    folk.write("flows/more.toml", 'title = "More"\nexpects = ["title"]\n[steps.look]\ntool = "custom-look"\n')
    folk.do("join", "more", ID)
    assert "is new, and nobody who may has said yes to it yet" in folk.do("go", ID)[1] + folk.do("next", ID)[1]
    (folk.home / "flows/sunday.toml").unlink()
    assert "sunday" in folk.flows.every() and "approve: a pause for a person" in folk.do("next", ID)[1]
    said = folk.do("agree")[1]
    assert "The flow “More” is new" in said and "The flow “Sunday” goes away" in said


def test_a_changed_prompt_and_the_churchs_own_name_wait_too(folk):
    begin(folk)
    folk.write("config/write-posts.prompt.md", "Ours.\n")
    assert "Ours." not in folk.tools.prompt(folk.tools.get("write-posts"))
    toml = (folk.home / "church.toml").read_text(encoding="utf-8")
    folk.write("church.toml", toml.replace("Grace Chapel", "Another Chapel"))
    assert folk.settings.settings()["church"]["name"] == "Grace Chapel"
    agree(folk)
    assert folk.settings.settings()["church"]["name"] == "Another Chapel" and folk.tools.prompt(folk.tools.get("write-posts")) == "Ours.\n"


# What a short sentence asks for --------------------------------------------------------------------


def test_who_has_to_say_yes_is_one_command(folk):
    begin(folk, who='who = { title = "elder" }\nyes = "all"')
    said = folk.do("who", "a", "sermon")[1]
    assert "Sunday: before a sermon goes on, every elder must say yes (John Carter and Paul Reed): “Is it all okay?”." in said and "no answer is never a yes" in said
    assert "No flow here works on" in folk.do("who", "wedding")[1]


def test_a_reminder_is_a_few_lines_and_the_schedule_is_said(folk, monkeypatch):
    begin(folk)
    code, said = folk.do("remind", "--role", "Media", "--every", "Saturday 09:00", "--by", "ada-vale", "--way", "chat", "--words", "Remind whoever is on media every Saturday morning")
    assert code == 0 and "It counts from now on" in said and "Set this on your own schedule now" in said and "churchkit run remind-media --again" in said
    assert len((folk.home / "flows/remind-media.toml").read_text(encoding="utf-8").splitlines()) < 9
    from datetime import datetime

    monkeypatch.setattr(folk.days, "now", lambda: datetime(2027, 1, 2, 9, 30))
    assert "due since Saturday 09:00: churchkit run remind-media --again" in folk.do("next")[1]
    folk.do("run", "remind-media", "--again")
    folk.do("do", "remind-media", "remind")
    job = next((folk.home / "work").rglob("remind/job.md")).read_text(encoding="utf-8")
    assert "Hi Mia, just a reminder that you're on Media on Sunday, January 3." in job and "churchkit tell --to mia-lund" in job and "@" not in job
    folk.do("serving", "2027-01-03", "media", "Nora Quill")
    assert folk.records.read("service/2027-01-03-morning")["serving"] == [{"role": "media", "names": ["Nora Quill"]}]
    assert folk.do("remind", "--role", "x", "--every", "sometimes")[0] == 1


@pytest.mark.parametrize("text, days", [("Saturday 09:00", {5}), ("every monday and thursday at 18:30", {0, 3}), ("day 7:00", set(range(7))), ("Someday 09:00", None), ("Saturday 25:00", None)])
def test_when_something_comes_around(church, text, days):
    said = church.days.comes_around(text)
    assert (said[0] if said else None) == days


def test_a_place_is_seen_whole_when_it_is_taken_out(folk):
    begin(folk)
    posting = 'title = "Out"\nexpects = ["title", "wording", "recording"]\n[steps.words]\ntool = "write-posts"\nwith = {{ places = [{}"youtube"] }}\n{}[steps.youtube]\ntool = "post"\nwith = {{ place = "youtube" }}\nafter = ["words"]\n'
    folk.write("flows/out.toml", posting.format('"spotify", ', '[steps.spotify]\ntool = "post"\nwith = { place = "spotify" }\nafter = ["words"]\n'))
    folk.write("config/posted-everywhere.toml", 'on = true\nplaces = ["youtube", "spotify"]\n')
    agree(folk)
    said = folk.do("place", "Spotify")[1]
    assert "the step 'spotify' posts there" in said and "the step 'words': places" in said and "config/posted-everywhere.toml: places" in said and "What is posted there stays" in said
    folk.write("flows/out.toml", posting.format('"spotify", ', ""))
    said = folk.do("agree")[1]
    assert "Spotify goes out of this flow, and is still named in: the step 'words' (places); config/posted-everywhere.toml: places" in said


def test_what_somebody_asked_for_is_their_yes_and_only_changed_steps_have_to_be_seen_first(folk):
    begin(folk, table='approve = { title = "admin" }\n')
    flow = next(p for p in (folk.home / "flows").glob("*.toml") if "[steps.approve]" in p.read_text())
    was = flow.read_text()
    flow.write_text(was.replace("[steps.approve]\n", '[steps.approve]\nwho = { title = "elder" }\n', 1) if "who =" not in was else was.replace("who =", 'yes = 2\nwho =', 1))
    folk.flows.forget() if hasattr(folk.flows, "forget") else None
    said = folk.do("agree")[1]
    assert "Then those words are the yes" in said and "have to have seen it" not in said, said
    flow.write_text(was.replace("[steps.approve]\n", '[steps.approve]\nnote = "Something else"\n', 1))
    assert f"have to have seen it before their yes counts: churchkit map {flow.stem} --was agreed" in folk.do("agree")[1]
