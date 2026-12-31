"""The first person, and each one after: written down in a sentence, tried by a short message, and asked by the ways that are theirs."""

import re

from tests.test_people import ID, agree, begin, folk  # noqa: F401 (a fixture)


def job(words):
    """The message that is to be sent, and what is said round it."""
    return re.search(r"~~~text\n(.*?)\n~~~", words, re.S)[1], words


def test_with_nobody_written_down_it_says_to_ask_the_person_in_the_chat_once(folk):
    said = folk.do("people")[1]
    assert "Ask the person you are talking with, once" in said and "--title admin" in said and "don't ask again" in said


def test_the_first_admin_is_written_down_and_each_way_is_tried(folk):
    code, said = folk.do("people", "add", "Abe Vale", "--title", "admin", "--reach", "chat", "--email", "office@example.org", "--at-once")
    assert code == 0 and "first admin" in said and "shared inbox" in said and "anyone who reads it can answer as Abe Vale" in said
    assert "Nobody has seen an answer from Abe Vale by chat or email yet" in said and "offer a second admin" in said and "skip it" in said
    message, whole = job(folk.do("people", "hello", "abe-vale")[1])
    assert message.startswith("Hi Abe! This is the AI agent that helps Grace Chapel.") and "I have you down as an admin." in message and len(message) < 350
    assert "2. email: office@example.org" in whole and "no message is needed" in whole
    assert "not tried yet: chat, email" in folk.do("people")[1]
    assert "Still to be tried: email" in folk.do("people", "hello", "abe-vale", "--answered", "chat")[1]
    assert "1. chat" not in folk.do("people", "hello", "abe-vale")[1]
    folk.do("people", "hello", "abe-vale", "--answered", "email")
    assert "not tried" not in folk.do("people")[1]
    folk.do("people", "change", "abe-vale", "--email", "abe@example.org")  # another address is to be tried anew
    assert folk.people.untried(folk.people.find("abe-vale").record) == ["email"]


def test_add_john_he_is_an_elder(folk):
    folk.do("people", "add", "Abe Vale", "--title", "admin", "--reach", "chat")
    said = folk.do("people", "add", "John Carter", "--title", "elder")[1]
    assert "There is no way to reach John Carter yet" in said and "churchkit people change john-carter --email ADDRESS" in said
    folk.do("people", "change", "john-carter", "--email", "john@example.org")
    code, said = folk.do("people", "hello", "john-carter")
    assert code != 0 and "an admin has to say yes" in said  # nobody is written to before that
    said = folk.do("agree")[1]
    assert "those words are the yes" in said and said.index("yes:  churchkit agree") < said.index("wait for their answer")  # what they asked for comes first
    said = folk.do("agree", "--by", "abe-vale", "--way", "chat", "--words", "Add John, he's an elder. Email is best.")[1]
    assert "say hello to John Carter" in said and "churchkit people hello john-carter" in said
    message, whole = job(folk.do("people", "hello", "john-carter")[1])
    assert "I have you down as an elder. If that's wrong, tell me." in message and "no yes to anything" in whole
    assert "@" not in message
    code, said = folk.do("people", "hello", "john-carter", "--answered", "muse-network")
    assert code != 0  # it is no way of his


def test_an_answer_to_any_question_shows_that_the_way_works(folk):
    begin(folk)
    assert folk.people.untried(folk.people.find("paul-reed").record) == ["email"]
    folk.do("ask", "--at", ID, "approve")
    folk.do("asked", ID, "approve", "--of", "paul-reed", "--way", "email")
    folk.do("answer", ID, "approve", "yes", "--by", "paul-reed", "--way", "email", "--words", "Good, go ahead.")
    assert folk.people.untried(folk.people.find("paul-reed").record) == []


def test_a_whole_directory_gets_no_hello_and_one_from_before_is_not_called_untried(folk):
    folk.do("people", "add", "Abe Vale", "--title", "admin", "--reach", "chat")
    folk.write("work/list.csv", "Name,Email\n" + "".join(f"Member {n},m{n}@example.org\n" for n in range(9)))
    folk.do("people", "take-in", folk.home / "work/list.csv")
    folk.do("agree")
    assert "say hello" not in folk.do("agree", "--by", "abe-vale", "--way", "chat", "--words", "Yes.")[1].replace("say hello to Abe", "")
    record = folk.people.find("abe-vale").record
    record["history"] = [{**line, "kit": "0.11.1"} for line in record["history"] if line["what"] == "made"]
    folk.records.save(record)
    folk.people.forget()
    assert folk.people.untried(folk.people.find("abe-vale").record) == []


def test_a_plain_question_goes_to_the_admin_by_the_ways_that_are_theirs(folk):
    folk.write("config/notify.toml", 'ask = "chat"\n')
    before = folk.do("ask", "May I update?")[1]
    assert "Whom" not in before and "Write in the conversation" in before  # nobody is written down: as it was
    folk.do("people", "add", "Abe Vale", "--title", "admin", "--reach", "muse-network=Abe Vale", "--email", "abe@example.org", "--at-once")
    said = folk.do("ask", "May I update?")[1]
    assert "May I update?" in said and "**Abe Vale**, the church's admin. **By each of these, now:**" in said
    assert "1. muse-network: Abe Vale" in said and "2. email: abe@example.org" in said and "only what they really wrote" in said
    folk.do("people", "change", "abe-vale", "--one-by-one")
    assert "By the first of these" in folk.do("ask", "May I update?")[1]


def test_only_what_they_really_wrote_is_kept_as_their_words(folk):
    begin(folk)
    rule = "only what they really wrote"
    assert rule in folk.do("next", ID)[1] and rule in folk.do("ask", "--at", ID, "approve")[1] and "Summary:" in folk.do("ask", "--at", ID, "approve")[1]
    folk.do("people", "change", "mia-lund", "--title", "deacon")
    assert "Only what they really wrote" in folk.do("agree")[1]
