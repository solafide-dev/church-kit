"""`churchkit map`: the picture of a flow, of where a sermon stands in it, of all of them, and of a change;
and the words in it, which a person at church is to know."""

import json

import pytest
from PIL import Image

from conftest import REPO

EXAMPLES = REPO / "flows" / "examples"
LONG = 'title = "L"\nexpects = ["title"]\n' + "".join(f'[steps.s{n}]\npause = "P."\nafter = ["{"s0" if n else "x"}"]\n' for n in range(8)).replace('after = ["x"]\n', "", 1)
SUNDAY = '''title = "Sunday"
[steps.plan]
tool = "plan"
[steps.slide]
tool = "custom-slide"
[steps.recording]
tool = "hand-over"
[steps.words]
tool = "custom-words"
after = ["recording"]
[steps.approve]
pause = "Yes?"
after = ["words"]
'''


def sunday(church, text=SUNDAY):
    church.own_tool("slide", 'task = "make-a-slide"\nkind = "program"\ntitle = "S"\nabout = "S."\n', "def run(job): return {}")
    church.own_tool("words", 'task = "write-the-posts"\nkind = "agent"\ntitle = "W"\nabout = "W."\n', prompt="W.")
    return church.flow("sunday", text)


def test_every_box_is_below_what_it_comes_after_and_no_arrow_is_lost(church):
    from kit import draw, plainly

    assert len(church.flows.every(EXAMPLES)) > 5
    for flow in church.flows.every(EXAMPLES).values():
        boxes = plainly.boxes(flow)
        assert sorted(s for b in boxes for s in b.steps) == sorted(flow.steps)  # every step is in one box
        table, arrows = draw.rows(boxes)
        row = {name: n for n, names in enumerate(table) for name in names}
        assert sorted(n for n in row if "|" not in n) == sorted(b.id for b in boxes)
        assert all(sum("|" not in n for n in names) <= draw.ABREAST for names in table)
        assert all(row[b] == row[a] + 1 for a, b in arrows)  # each arrow goes down one row
        inside = {s: b.id for b in boxes for s in b.steps}
        known = {b.id: b for b in boxes}

        def above(name):
            return {name} | {x for a in known[name].after for x in above(a)}

        for step in flow.steps.values():
            assert {inside[a] for a in step.after} <= above(inside[step.id])
        spans = draw.lay(boxes, 76, 1004).spans
        for names in table:  # nothing in a row stands on anything else
            assert all(spans[a][1] <= spans[b][0] for a, b in zip(names, names[1:]))
            assert all(76 <= spans[n][0] and spans[n][1] <= 1004 for n in names)


def test_the_words_are_a_persons_and_not_the_files(church):
    from kit import contracts, plainly

    assert all(t.says for t in contracts.tasks().values())
    for flow in church.flows.every(EXAMPLES).values():
        for box in plainly.boxes(flow):
            assert box.title and "{" not in box.title and "`" not in box.title + box.under
    boxes = {b.id: b for b in plainly.boxes(church.flows.every(EXAMPLES)["weekly"])}
    assert boxes["approve"].title == "Is it all okay?" and boxes["approve"].look == "you" and boxes["approve"].back
    assert "transcribe" in boxes and boxes["transcribe"].title


def test_steps_that_belong_together_are_one_box_and_a_church_can_say_it_its_own_way(church):
    from kit import plainly

    text = 'title = "T"\nexpects = ["recording", "title"]\n[steps.type]\ntool = "transcribe"\n[steps.read]\ntool = "read-transcript"\n{}[steps.approve]\npause = "Yes?"\nafter = ["read"]\n'
    one, yes = plainly.boxes(church.flow("t", text.format("")))
    assert one.steps == ["type", "read"] and one.title == "It's typed out and read" and yes.back == one.id
    three = plainly.boxes(church.flow("t", text.format('says = ["We read it", "all of it"]\n')))
    assert [(b.title, b.under) for b in three][1] == ("We read it", "all of it") and len(three) == 3
    assert any("few words" in p for p in church.flow("t", text.format('says = 3\n')).problems)


def test_a_sermons_picture_says_where_each_step_stands(church, capsys):
    from kit import plainly

    flow = sunday(church)
    church.kit("start", "sunday", "--date", "2027-01-03", capsys=capsys)
    record = church.records.every()[0]
    says = plainly.standing(flow, record)
    assert says["plan"] == ("done", "Done") and says["slide"] == ("waits", "Waiting for a person to give the title")
    assert says["recording"][0] == "waits" and says["words"] == ("later", "") and says["approve"] == ("later", "")
    assert plainly.boxes_of(flow, record)[1]["approve"] == "to come"  # a person's, and not yet
    church.kit("set", record["id"], "title", "Saved by Grace", capsys=capsys)
    code, said = church.kit("map", "2027-01-03", capsys=capsys)
    path = church.home / "work/2027-01-03-saved-by-grace/map.png"
    assert code == 0, said
    assert str(path) in said and "Never draw or describe a flow" in said
    with Image.open(path) as image:
        assert image.width == 1080 and image.height > 800 and path.stat().st_size < 300_000
    assert plainly.standing(flow, church.records.every()[0])["slide"] == ("now", "Can be done now")
    code, said = church.kit("map", "sunday", capsys=capsys)
    assert code == 0, said
    assert (church.home / "work/_kit/map-sunday.png").exists()
    church.write("flows/examples/mine.toml", SUNDAY)
    assert church.kit("map", "examples/mine", capsys=capsys)[0] == 0


def test_a_type_of_the_churchs_own_has_a_picture_too_and_many_steps_abreast_go_on_the_next_row(church, capsys):
    from kit import draw, plainly

    from tests.test_types import retreats

    retreats(church)
    church.kit("start", "retreats", "--title", "A retreat with a very long name that goes on for more than one line of the picture", capsys=capsys)
    assert church.kit("map", "custom-retreat/latest", capsys=capsys)[0] == 0
    flow = church.flow("long", LONG)
    boxes = plainly.boxes(flow)
    assert [len([n for n in row if "|" not in n]) for row in draw.rows(boxes)[0]] == [1, 3, 3, 1]
    assert draw.of_flow(flow.title, boxes).width == 1080


def test_places_are_named_as_people_write_them(church):
    from kit import plainly

    assert [plainly.place(s) for s in ("youtube", "spotify", "facebook", "church-app")] == ["YouTube", "Spotify", "Facebook", "Church app"]


@pytest.mark.parametrize("who, said", [
    ('who = { title = "elder" }', "any elder says yes"),
    ('who = { title = "admin" }', "the admin says yes"),  # there is one
    ('who = { title = ["elder", "admin"] }', "any elder, or the admin says yes"),
    ('who = { person = "John Carter" }', "John Carter says yes"),
    ('who = { role = "preacher" }', "the preacher says yes"),
    ('who = { role = "media" }', "whoever does media that day says yes"),
    ('who = { title = "elder" }\nyes = 2', "two elders say yes"),
    ('who = { title = "elder" }\nyes = "all"', "every elder must say yes"),
    ('who = [{ title = "elder" }, { title = "admin" }]\nyes = "each"', "an elder and the admin must each say yes"),
    ('who = { title = "elder" }\nin_turn = "1 day"', "any elder says yes\none after the other, 1 day each"),
    ('who = { title = "elder" }\nin_turn = true', "any elder says yes\none after the other"),
    ('who = { role = "preacher" }\nno_answer = [{ after = "3 hours", who = { role = "media" }, to = "find out" }, { after = "1 day", who = { title = "elder" } }, { after = "2 days", way = "next" }]',
     "the preacher says yes\nno answer in 3 hours: whoever does media that day finds out\nno answer in 1 day: any elder is asked\nno answer in 2 days: asked again, another way"),
    ("", "you say yes"),
])
def test_a_box_says_who_is_asked(church, capsys, monkeypatch, who, said):
    from kit import plainly

    monkeypatch.setattr(church.people, "_looked", lambda: (True, "grace/church"))
    for name, title in (("Abe Vale", "admin"), ("John Carter", "elder"), ("Paul Reed", "elder")):
        assert church.kit("people", "add", name, "--title", title, "--reach", "chat", capsys=capsys)[0] == 0
    church.kit("agree", capsys=capsys)
    church.kit("agree", "--by", "abe-vale", "--way", "chat", "--words", "Yes, all of that.", capsys=capsys)
    flow = church.flow("asks", f'title = "A"\nexpects = ["title"]\n[steps.first]\npause = "Is it there?"\n[steps.approve]\npause = "Yes?"\nafter = ["first"]\n{who}\n')
    assert flow.problems == [] and plainly.boxes(flow)[1].under == said
    assert plainly.named(flow) is bool(who)


def test_the_churchs_table_says_who_where_the_step_does_not(church):
    from kit import plainly

    church.write("config/who-may.toml", 'approve = { title = "elder" }\nmissing = { role = "preacher" }\n')
    flow = church.flow("t", 'title = "T"\nask = ["title", "passage"]\n[steps.plan]\ntool = "plan"\n[steps.recording]\ntool = "hand-over"\n[steps.approve]\npause = "Yes?"\nafter = ["recording"]\n')
    boxes = {b.id: b for b in plainly.boxes(flow)}
    assert boxes["approve"].under == "any elder says yes" and boxes["plan"].title == "The preacher gives the title"
    assert boxes["recording"].title == "The recording is handed over"  # nothing says by whom


# A change, before and after ------------------------------------------------------------


def test_a_change_leaves_nothing_out(church, capsys):
    from kit import difference

    sunday(church, SUNDAY.replace('pause = "Yes?"', 'pause = "Yes? One reminder the next morning."') + '[steps.keep]\npause = "Kept?"\nafter = ["approve"]\n')
    church.write("work/draft.toml", SUNDAY.replace('title = "Sunday"', 'title = "Sunday"\nabout = "Another."\nstarts = "Later."') + '[steps.look]\npause = "Seen?"\nafter = ["slide"]\n')
    before = (church.home / "flows/sunday.toml").read_bytes()
    code, said = church.kit("map", "sunday", "--to", "work/draft.toml", capsys=capsys)
    assert code == 0, said
    assert "goes away: keep" in said and "new: look" in said
    assert "One reminder the next morning." in said and "is gone" in said and "different in starts" in said and "`about` says is different too" in said
    assert (church.home / "work/_kit/map-sunday-change.png").exists() and (church.home / "flows/sunday.toml").read_bytes() == before
    code, said = church.kit("map", "sunday", "--to", "work/draft.toml", "--means", "approve: You were reminded. | Nobody reminds you.", "--means", "starts: x | y", capsys=capsys)
    assert code == 0, said
    assert "stand as they are in the file" not in said
    assert church.kit("map", "sunday", "--to", "work/draft.toml", "--means", "slide: a | b", capsys=capsys)[0] != 0
    old, new = church.flows.get("sunday"), church.flows.load(church.home / "work/draft.toml")
    change = difference.between(old, new)
    assert (change.goes, change.comes) == (["keep"], ["look"]) and set(change.words) == {"about", "starts", "approve"}


@pytest.mark.parametrize("was, now, where", [
    ('after = ["words"]\n', 'after = ["words"]\nwho = { title = "elder" }\n', "approve"),
    ('title = "Sunday"\n', 'title = "Sunday"\nask = ["title"]\n', "ask"),
    ('title = "Sunday"\n', 'title = "Sunday"\n[missing]\nwho = { role = "preacher" }\n', "missing"),
    ('tool = "hand-over"\n', 'tool = "hand-over"\nnote = "By email."\n', "recording"),
])
def test_whatever_is_different_is_said(church, was, now, where):
    from kit import difference

    old = sunday(church)
    new = sunday(church, SUNDAY.replace(was, now))
    change = difference.between(old, new)
    assert list(change.words) == [where] and change.words[where]
    assert difference.draw(old, new).width == 1080


def test_a_flow_beside_what_was_saved_and_beside_nothing(church, capsys):
    import subprocess

    sunday(church)
    for command in (["init", "-q"], ["add", "flows"], ["-c", "user.name=a", "-c", "user.email=a@example.org", "commit", "-qm", "a"]):
        subprocess.run(["git", *command], cwd=church.home, check=True)
    assert "Nothing in how sunday works is different" in church.kit("map", "sunday", "--was", "HEAD", capsys=capsys)[1]
    sunday(church, SUNDAY.replace("Yes?", "All right?"))
    code, said = church.kit("map", "sunday", "--was", "HEAD", capsys=capsys)
    assert code == 0, said
    assert "All right?" in said
    church.write("work/other.toml", SUNDAY)
    code, said = church.kit("map", "other", "--to", "work/other.toml", capsys=capsys)
    assert code == 0, said
    assert "would be new" in said
    assert church.kit("map", "sunday", "--was", "agreed", capsys=capsys)[0] != 0


def test_a_color_that_means_something_is_not_lost_where_there_is_little_of_it(church):
    from kit import draw

    sheet = draw.Sheet()
    for _ in range(12):
        sheet.box((60, sheet.y, 1000, sheet.y + 120), "you", round_=True)
        sheet.words(500, sheet.y + 60, "Is it all okay?", 34, "#ffffff", True, "mm")
        sheet.y += 150
    sheet.para("There is no way to reach them yet", 30, draw.RED)
    colors = {c for _, c in draw.fewer(sheet.done()).convert("RGB").getcolors(1 << 24)}
    assert {(179, 38, 30), (33, 122, 85), (255, 255, 255)} <= colors
