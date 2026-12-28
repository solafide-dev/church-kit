"""What the pictures and the words of a flow say is true: above all who says yes, and to what. Each of these was wrong once."""

import itertools
import json
import random
import subprocess
from datetime import datetime, timedelta, timezone

import pytest

from conftest import REPO

ADMIN = 'approve = { title = "admin" }\n'
WEEK = '''title = "Week"
ask = ["title", "passage"]
[steps.plan]
tool = "plan"
[steps.card]
tool = "make-card"
[steps.card-yes]
pause = "Is the card right?"
after = ["card"]
[steps.recording]
tool = "hand-over"
[steps.level]
tool = "level-audio"
[steps.posts]
tool = "write-posts"
after = ["recording"]
with = { places = ["spotify"] }
[steps.approve]
pause = "The posts and the page are right."
after = ["posts", "card-yes"]
[steps.spotify]
tool = "post"
with = { place = "spotify" }
after = ["level", "approve"]
[steps.publish]
tool = "save"
after = ["spotify"]
'''


def ago(days):
    return (datetime.now(timezone.utc) - timedelta(days=days)).replace(microsecond=0).isoformat()


def looks(church, name, title, begin=""):
    church.write("custom/tasks/look.json", json.dumps({"title": "Look", "about": "Look.", "needs": ["title"]}))
    church.own_tool("look", 'task = "custom-look"\nkind = "program"\ntitle = "Look"\nabout = "Look."\n', "def run(job):\n    return {}\n")
    church.flow(name, f'title = "{title}"\nexpects = ["title"]\n{begin}[steps.look]\ntool = "custom-look"\n[steps.keep]\ntool = "save"\nafter = ["look"]\n')


def ran(church, flow, name, days):
    church.sermon(name, title=name.title(), date="2026-01-04")
    record = church.records.read(name)
    church.history.add(record, "finished", at=ago(days), flow=flow, steps=["look", "keep"])
    church.records.save(record)


def why(church, name):
    from kit import overview

    return " ".join(next(s for s in overview.seen() if s.flow.name == name).why)


def boxes(flow):
    from kit import plainly

    return {b.id: b for b in plainly.boxes(flow)}


# Who says yes, and to what ------------------------------------------------------------------


@pytest.mark.parametrize("table, said", [("", "your yes twice"), (ADMIN, "a yes from any admin, twice")])
def test_every_yes_is_counted_with_what_it_is_to(church, table, said):
    from kit import plainly

    church.write("config/who-may.toml", table)
    needs = plainly.wanted(church.flow("week", WEEK))
    assert said in needs and "“Is the card right?”" in needs and "“Is it all okay?”" in needs, needs


def test_what_goes_out_without_a_yes_is_said(church, capsys):
    from kit import plainly

    flow = church.flow("week", WEEK.replace('after = ["level", "approve"]', 'after = ["level", "posts"]').replace('after = ["spotify"]', 'after = ["spotify", "approve"]'))
    assert church.flows.problems(flow) == [] and "before it goes out" not in plainly.wanted(flow)
    assert plainly.unasked(flow) == "Goes out without a yes: Spotify."
    assert "Goes out without a yes: Spotify." in church.kit("map", capsys=capsys)[1]
    assert plainly.unasked(church.flow("week", WEEK)) == ""
    stream = church.flows.every(REPO / "flows" / "examples")["live-stream"]  # its one yes is to where the sermon is cut
    assert "Does the sermon start and end in the right place?" in plainly.wanted(stream)
    assert plainly.unasked(stream) == "Nobody is asked about the words of the post for YouTube."


@pytest.mark.parametrize("line, was, now", [
    ('who = { person = "Mia Lund" }', "any admin says yes", "Mia Lund says yes"),
    ('who = "agent"', "any admin says yes", "nobody is asked, and the agent checks it itself"),
])
def test_a_change_of_who_says_yes_counts_the_churchs_table_in(church, line, was, now):
    from kit import difference

    church.write("config/who-may.toml", ADMIN)
    old = church.flow("week", WEEK)
    new = church.flows.load(church.write("work/week.toml", WEEK.replace('after = ["posts", "card-yes"]', f'after = ["posts", "card-yes"]\n{line}')))
    said = difference.between(old, new).words["approve"]
    assert said == f"Who says yes. Before: {was}. After: {now}."
    same = church.flows.load(church.write("work/week.toml", WEEK.replace('after = ["card"]', 'after = ["card"]\nwho = { title = "admin" }')))
    assert "the same as before: any admin says yes" in difference.between(old, same).words["card-yes"]


@pytest.mark.parametrize("was, now, said", [
    ('with = { place = "spotify" }', 'with = { place = "spotify" }\nonly_when_named = true', "When it is done. Before: every time. After: only where it is asked for."),
    ('tool = "make-card"', 'tool = "make-card"\nneeds = ["passage"]', "What has to be there first. Before: only what it always needs. After: the passage."),
    ('with = { place = "spotify" }', 'with = { place = "facebook" }', "The setting “place”. Before: spotify. After: facebook."),
    ('tool = "hand-over"', 'tool = "hand-over"\nnote = "Remind them the next morning."', 'The note for the agent: "Remind them the next morning." is new.'),
    ('tool = "level-audio"', 'pause = "Is it level?"\nafter = ["recording"]', "What happens here. Before: “Level the audio” does it, and nobody is asked. After: whoever the agent asks says yes."),
])
def test_each_thing_that_changed_is_a_sentence_of_its_own(church, was, now, said):
    from kit import difference

    old = church.flow("week", WEEK)
    words = " ".join(difference.between(old, church.flows.load(church.write("work/week.toml", WEEK.replace(was, now)))).words.values())
    assert said in words and ".." not in words, words


BULLETIN = '''title = "Bulletin"
on = "service"
[steps.take]
tool = "service-from-a-person"
[steps.bulletin]
tool = "make-bulletin"
after = ["take"]
[steps.ok]
pause = "Is the bulletin right?"
after = ["{ok}"]
[steps.send]
tool = "send"
what = "bulletin"
to = "{to}"
after = ["bulletin"{after}]
'''


@pytest.mark.parametrize("ok, to, after, said", [
    ("bulletin", "folder", "", "Goes out without a yes: the bulletin (to a folder)."),
    ("bulletin", "drive", "", "Goes out without a yes: the bulletin (to Google Drive)."),
    ("bulletin", "folder", ', "ok"', ""),
    ("take", "email", ', "ok"', "Nobody is asked about the bulletin (to somebody by email) before it is sent."),
])
def test_what_is_sent_before_the_yes_is_named_like_a_post(church, ok, to, after, said):
    from kit import plainly

    flow = church.flow("bulletin", BULLETIN.format(ok=ok, to=to, after=after))
    assert flow.problems == [] and plainly.unasked(flow) == said


@pytest.mark.parametrize("pause, more", [
    ("Is the card right? Did the treasurer pay? May it go out?", "and two more questions"),
    ("Is the card right? Did the treasurer pay for the license?", "and one more question"),
    ("Is the card right? If something isn't right, what should be different?", ""),
    ("Is the card right? It goes on the website.", ""),
])
def test_a_pause_that_asks_more_than_one_thing_does_not_look_as_if_it_asked_one(church, pause, more):
    from kit import plainly

    flow = church.flow("week", WEEK.replace("Is the card right?", pause))
    box = boxes(flow)["card-yes"]
    assert box.title == "Is the card right?" and box.under == "\n".join(filter(None, [more, "you say yes"]))
    assert " ".join(filter(None, ["“Is the card right?”", more])) + " and “Is it all okay?”" in plainly.wanted(flow)


def test_a_pause_in_the_churchs_own_words_still_says_that_it_takes_a_yes(church):
    text = WEEK.replace('pause = "Is the card right?"', 'pause = "Is the card right?"\nsays = ["The card is shown", "by email"]')
    assert boxes(church.flow("week", text))["card-yes"].under == "by email\nyou say yes"


# Whose box it is, and what it asks --------------------------------------------------------------


def test_what_the_agent_fetches_is_the_agents_and_names_what_somebody_puts_there(church):
    from kit import plainly

    flow = church.flows.every(REPO / "flows" / "examples")["from-drive"]
    box = boxes(flow)["take-in"]
    assert box.look == "agent" and box.title == "The recording is picked up" and box.under.startswith("from the church's")
    assert "Google Drive" in plainly.wanted(flow) and "a new recording is in" in plainly.starting(flow)
    church.own_tool("form", 'task = "take-in-a-recording"\nkind = "program"\ntitle = "F"\nabout = "F."\n', "def run(job): return {}")
    flow = church.flow("form", 'title = "F"\n[steps.take]\ntool = "custom-form"\n')
    assert "put where the agent looks for it" in plainly.wanted(flow)  # where that is, the kit can't tell


def test_what_was_not_part_of_it_then_has_no_check_mark(church):
    from kit import plainly

    church.flow("week", WEEK)
    church.sermon("2026-01-04-a", title="A", date="2026-01-04")
    record = church.records.read("2026-01-04-a")
    church.history.add(record, "finished", at=ago(40), flow="week", steps=["card", "approve"], approved=[{"step": "approve", "by": "x", "at": ago(40)}])
    church.records.save(record)
    out, looks_ = plainly.boxes_of(church.flows.get("week"), church.records.read("2026-01-04-a"))
    under = {b.id: b.under for b in out}
    assert looks_["card-yes"] == looks_["plan"] == "apart" and looks_["approve"] == looks_["card"] == "done"
    assert under["card-yes"] == under["plan"] == "Not a step of its own then"
    renamed = church.flow("week", WEEK.replace("approve", "the-yes"))  # its yes is in the history, under the old name
    out, looks_ = plainly.boxes_of(renamed, church.records.read("2026-01-04-a"))
    assert looks_["the-yes"] == "apart" and {b.id: b.under for b in out}["the-yes"] == "Not a step of its own then"


@pytest.mark.parametrize("pause, title", [
    ("Did the treasurer pay for the song license?", "Did the treasurer pay for the song license?"),
    ("Is this the card? If something isn't right, what should be different?", "Is this the card?"),
    ("The treasurer has paid for the song license, and says so in writing.", "Is it okay to go on?"),
    ("The owner says yes or no to the card by itself, before the service where the title came early.", "Is the card okay?"),
])
def test_the_churchs_question_is_not_replaced_by_another(church, pause, title):
    assert boxes(church.flow("week", WEEK.replace("Is the card right?", pause)))["card-yes"].title == title


def test_what_is_done_only_where_it_is_asked_for_says_so(church):
    from kit import plainly

    flow = church.flow("clips", '''title = "Clips"
on = "clip"
expects = ["video", "wording", "stretch"]
[steps.ok]
pause = "Is it right?"
[steps.facebook]
tool = "post-clip"
with = { place = "facebook" }
after = ["ok"]
[steps.story]
tool = "post-story"
only_when_named = true
after = ["ok"]
[steps.youtube]
tool = "post-clip"
with = { place = "youtube" }
after = ["ok"]
''')
    assert "only where it's asked for" in boxes(flow)["story"].under and boxes(flow)["story"].title == "Facebook"
    assert plainly.purpose(flow) == "Posts a finished clip on Facebook and YouTube, and as a Facebook story where that's asked for."


def test_a_persons_own_task_is_among_what_is_needed(church):
    from kit import plainly

    church.write("custom/tasks/photo.json", json.dumps({"title": "Hand in a photo", "about": "P.", "needs": ["title"]}))
    church.own_tool("photo", 'task = "custom-photo"\nkind = "person"\ntitle = "Hand in a photo"\nabout = "P."\n')
    flow = church.flow("photo", 'title = "P"\nexpects = ["title"]\n[steps.photo]\ntool = "custom-photo"\n[steps.ok]\npause = "Good?"\nafter = ["photo"]\n')
    assert plainly.wanted(flow) == "“Hand in a photo” and your yes (“Good?”)"


def test_the_agents_own_check_says_what_and_when_it_is_its_turn(church):
    from kit import plainly

    church.write("custom/tasks/look.json", json.dumps({"title": "Look", "about": "Look.", "needs": ["title"]}))
    flow = church.flow("check", 'title = "C"\nexpects = ["title"]\n[steps.ok]\npause = "Good?"\n[steps.out]\npause = "The whole sermon can be watched."\nafter = ["ok"]\nwho = "agent"\n')
    assert boxes(flow)["out"].under == "The whole sermon can be watched\nnobody is asked"
    church.sermon("a", flow="check", title="A", date="2026-01-04")
    assert church.kit("pass", "a", "ok", "--by", "the pastor")[0] == 0
    out, look = plainly.boxes_of(flow, church.records.read("a"))
    assert look["out"] == "now" and {b.id: b.under for b in out}["out"] == "The whole sermon can be watched\nCan be checked now"


def test_waiting_for_a_yes_does_not_read_as_if_it_was_given(church):
    from kit import plainly

    church.write("config/who-may.toml", 'approve = { title = "elder" }\n')
    flow = church.flow("ok", 'title = "O"\nexpects = ["title"]\n[steps.ok]\npause = "Good?"\n')
    church.sermon("a", flow="ok", title="A", date="2026-01-04")
    assert plainly.standing(flow, church.records.read("a"))["ok"] == ("waits", "Waiting for a yes from any elder")
    assert plainly.purpose(flow) == ""  # with nothing to say of it, its title is not said twice


# Arrows -------------------------------------------------------------------------------------------


def made_up(seed):
    from kit.plainly import Box

    chance, out, above = random.Random(seed), [], {}
    for n in range(chance.randint(4, 16)):
        after = [f"s{i}" for i in chance.sample(range(n), min(n, chance.choice([1, 1, 1, 2, 2, 3])))]
        above[f"s{n}"] = {*after}.union(*(above[a] for a in after))
        after = [a for a in after if not any(a in above[o] for o in after if o != a)]
        look = chance.choice(["you", "agent"])
        out.append(Box(f"s{n}", [f"s{n}"], "A few words", "more", look, after, after[0] if after and look == "you" and chance.random() < .5 else ""))
    return out


def test_no_two_arrows_from_different_steps_share_a_stretch_and_none_goes_through_a_box(church):
    from kit import draw, plainly

    examples = [plainly.boxes(f) for f in church.flows.every(REPO / "flows" / "examples").values()]
    assert len(examples) > 5
    for number, some in enumerate([*examples, *map(made_up, range(300))]):
        it = draw.plan(some)
        pieces = [(a.partition("|")[0], p, q) for (a, b), path in it.paths.items() for p, q in zip(path, path[1:])]
        pieces += [(a.partition("|")[0], (path[-1][0], it.top[b]), (path[-1][0], it.bottom[b])) for (a, b), path in it.paths.items() if "|" in b]
        for (one, p, q), (other, r, s) in itertools.combinations(pieces, 2):
            if one != other:
                for along, across in ((0, 1), (1, 0)):
                    if p[across] == q[across] and r[across] == s[across] and abs(p[across] - r[across]) < 8:
                        assert min(max(p[along], q[along]), max(r[along], s[along])) - max(min(p[along], q[along]), min(r[along], s[along])) <= 1, (number, one, other)
        for one, p, q in pieces:
            for name in it.known:
                left, right = it.laid.spans[name]
                assert not (max(p[0], q[0]) > left + 2 and min(p[0], q[0]) < right - 2 and min(p[1], q[1]) < it.bottom[name] - 2 and max(p[1], q[1]) > it.top[name] + 2), (number, one, name)


# Left over, put away, broken ------------------------------------------------------------------------


def test_nothing_used_or_set_up_in_the_last_month_is_left_over(church):
    looks(church, "sundays", "Sundays")
    looks(church, "wednesdays", "Wednesdays")
    for week in range(6):
        ran(church, "sundays", f"s{week}", 3 + 7 * week)
        ran(church, "wednesdays", f"w{week}", 7 * week)
    assert why(church, "sundays") == why(church, "wednesdays") == ""  # in turn, each week
    looks(church, "new", "New")
    ran(church, "new", "n", 2)
    assert why(church, "new") == ""


def test_a_job_that_was_done_in_one_go_is_named_at_once_where_another_flow_does_more(church, capsys):
    looks(church, "weekly", "Weekly")
    text = (church.home / "flows/weekly.toml").read_text()
    church.flow("weekly", text + '[steps.words]\ntool = "write-posts"\nafter = ["look"]\nwith = { places = ["youtube"] }\n')
    ran(church, "weekly", "w", 1)
    looks(church, "once", "Once")
    ran(church, "once", "o", 1)
    looks(church, "archive", "Archive", '[steps.bring]\ntool = "import-podcast"\n')
    for n in range(3):
        ran(church, "archive", f"a{n}", 13)
    assert "used once" in why(church, "once") and "the same steps, and more" in why(church, "once")
    assert "brought in 3 sermons" in why(church, "archive") and why(church, "weekly") == ""
    church.kit("flows", "keep", "archive", "--by", "x", capsys=capsys)
    assert why(church, "archive") == ""  # that stands
    ran(church, "once", "p", 3)
    assert why(church, "once") == ""  # on two days: it is in use
    church.sermon("q", flow="once", title="Q", date="2026-01-04")
    assert why(church, "once") == ""


def test_a_flow_that_brings_things_in_is_left_over_only_where_another_in_use_does_it_too(church):
    looks(church, "website", "Website", '[steps.bring]\ntool = "import-podcast"\n')
    for n in range(5):
        ran(church, "website", f"a{n}", 1)
    assert why(church, "website") == ""
    looks(church, "old", "Old", '[steps.bring]\ntool = "import-podcast"\n')
    for n in range(5):
        ran(church, "old", f"b{n}", 60)
    church.kit("flows", "keep", "website", "--by", "x")
    said = why(church, "old")
    assert "brought in 5 sermons" in said and "“Website” does the same steps." in said
    (church.home / "flows/website.toml").unlink()
    assert why(church, "old") == ""  # nothing else brings in what is posted next


def test_a_run_that_is_under_way_is_not_put_away(church, capsys):
    church.flow("mug", 'title = "Mug"\non = "church"\n[steps.ask]\npause = "Did they get a mug?"\n')
    assert church.kit("run", "mug", capsys=capsys)[0] == 0
    code, said = church.kit("flows", "away", "mug", "--by", "x", capsys=capsys)
    assert code == 1 and "kit next mug" in said and (church.home / "flows/mug.toml").exists()


def test_a_flow_with_a_mistake_in_it_is_named_among_the_rest(church, capsys):
    looks(church, "good", "Good")
    church.write("flows/bad.toml", 'title = "Bad"\n[steps.a\n')
    church.write("flows/loop.toml", 'title = "Round and round"\n[steps.a]\npause = "A?"\nafter = ["b"]\n[steps.b]\npause = "B?"\nafter = ["a"]\n')
    code, said = church.kit("map", capsys=capsys)
    assert code == 0 and "bad. There is a mistake in its file" in said and "Round and round. There is a mistake in its file" in said and "Good." in said


def test_a_flow_that_was_edited_while_it_was_away_is_not_said_to_be_as_it_was(church, capsys):
    looks(church, "good", "Good")
    church.kit("flows", "away", "good", "--by", "x", capsys=capsys)
    assert "as it was" in church.kit("flows", "back", "good", "--by", "x", capsys=capsys)[1]
    church.kit("flows", "away", "good", "--by", "x", capsys=capsys)
    path = church.home / "flows/put-away/good.toml"
    path.write_text(path.read_text() + "\n# more\n")
    said = church.kit("flows", "back", "good", "--by", "x", capsys=capsys)[1]
    assert "was changed while it was put away" in said and "as it was" not in said


def test_what_would_be_done_a_second_time_is_said(church, capsys):
    church.write("custom/tasks/tell.json", json.dumps({"title": "Tell", "about": "Tell.", "needs": ["title"]}))
    church.own_tool("tell", 'task = "custom-tell"\nkind = "program"\ntitle = "Tell"\nabout = "Tell."\n', "def run(job):\n    return {}\n")
    church.flow("week", 'title = "W"\nexpects = ["title"]\n[steps.tell]\ntool = "custom-tell"\n[steps.ok]\npause = "Good?"\nafter = ["tell"]\n')
    church.sermon("a", flow="week", title="A", date="2026-01-04")
    church.kit("go", capsys=capsys)
    church.kit("leave", "week", "a", capsys=capsys)
    said = church.kit("join", "week", "a", capsys=capsys)[1]
    assert "tell was done on this flow before, and is done again now" in said and "1 sermon is now on the flow" in said


# The picture of a change --------------------------------------------------------------------------------


def test_only_the_step_that_goes_is_struck_out(church):
    from kit import difference

    text = 'title = "T"\nexpects = ["recording", "title"]\n[steps.type]\ntool = "transcribe"\n[steps.read]\ntool = "read-transcript"\n[steps.ok]\npause = "Good?"\nafter = ["{}"]\n'
    old = church.flow("t", text.format("read"))
    new = church.flows.load(church.write("work/t.toml", text.format("type").replace('[steps.read]\ntool = "read-transcript"\n', "")))
    change = difference.between(old, new)
    drawn = difference._near(old, difference._around(old, new, change), {*change.goes, *change.comes, *change.moved})
    assert {b.id: b.steps for b in drawn if "read" in b.steps or "type" in b.steps} == {"type": ["type"], "read": ["read"]}


def test_a_change_is_never_cut_off_and_its_label_stands_beside_the_words(church, monkeypatch):
    from kit import difference, draw

    put = []
    monkeypatch.setattr(draw.Sheet, "words", lambda self, x, y, text, size, colour="", bold=False, *a, _w=draw.Sheet.words, **k: (put.append((id(self), x, y, text, size, bold)), _w(self, x, y, text, size, colour or draw.INK, bold, *a, **k))[1])
    old = church.flow("t", 'title = "T"\nexpects = ["title"]\n[steps.ok]\npause = "Good?"\n')
    new = church.flows.load(church.write("work/t.toml", 'title = "T"\nabout = "Another."\nexpects = ["title"]\n[steps.ok]\npause = "Good?"\nnote = "' + "many words " * 800 + 'the end"\n'))
    image = difference.draw(old, new)
    last = [p for p in put if "the end" in p[3]][-1]
    assert image.height > last[2] + 30
    label = [p for p in put if p[3] == "Changed"][-1]
    beside = [p for p in put if p[0] == label[0] and abs(p[2] - label[2]) < 5 and p[3] != "Changed"][0]
    assert beside[1] >= label[1] + draw.font(label[4], True).getlength("Changed") + 10
    assert any("described" in p[3] or "except for how" in p[3] for p in put)  # `about` changed, and is not shown
