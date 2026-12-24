"""`kit map`: a picture of a flow, or of where a sermon stands in it."""

from PIL import Image

LONG = 'title = "L"\nexpects = ["title"]\n' + "".join(f'[steps.s{n}]\npause = "P."\nafter = ["{"s0" if n else "x"}"]\n' for n in range(8)).replace('after = ["x"]\n', "", 1)


def test_every_step_is_below_what_it_comes_after_and_no_arrow_is_lost(church):
    from kit import draw

    for flow in church.flows.every(church.flows.FLOWS / "examples").values():
        table, arrows = draw.rows(flow)
        row = {name: n for n, names in enumerate(table) for name in names}
        assert sorted(n for n in row if "|" not in n) == sorted(flow.steps)
        assert all(sum("|" not in n for n in names) <= draw.ABREAST for names in table)
        assert all(row[b] == row[a] + 1 for a, b in arrows)  # each arrow goes down one row
        reached = {s: {a.partition("|")[0] for a, b in arrows if b == s} for s in flow.steps}
        for step in flow.steps.values():
            above = set(reached[step.id])
            for a in reached[step.id]:
                above |= set(church.flows.ancestors(flow, a))
            assert set(step.after) <= above


def test_a_sermons_picture_says_in_words_where_each_step_stands(church, capsys):
    from kit import draw

    church.own_tool("slide", 'task = "make-a-slide"\nkind = "program"\ntitle = "S"\nabout = "S."\n', "def run(job): return {}")
    church.own_tool("words", 'task = "write-the-posts"\nkind = "agent"\ntitle = "W"\nabout = "W."\n', prompt="W.")
    flow = church.flow("sunday", '''title = "Sunday"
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
''')
    church.kit("start", "sunday", "--date", "2027-01-03", capsys=capsys)
    record = church.records.every()[0]
    says = {s: look for s, look in draw.standing(flow, record).items()}
    assert says["plan"] == ("done", "Done") and says["slide"] == ("person", "Waiting for a person to give the title")
    assert says["recording"][0] == "person" and says["words"] == ("later", "Later. It needs the title") and says["approve"] == ("later", "Later")
    church.kit("set", record["id"], "title", "Saved by Grace", capsys=capsys)
    code, said = church.kit("map", "2027-01-03", capsys=capsys)
    path = church.home / "work/2027-01-03-saved-by-grace/map.png"
    assert code == 0 and str(path) in said
    with Image.open(path) as image:
        assert image.width == 1080 and image.height > 800 and path.stat().st_size < 300_000
    assert draw.standing(flow, church.records.every()[0])["slide"] == ("now", "Can be done now, by the kit")
    code, said = church.kit("map", "sunday", capsys=capsys)
    assert code == 0 and (church.home / "work/_kit/map-sunday.png").exists()
    assert draw.standing(flow, None)["approve"] == ("person", "Waits for a person's yes")


def test_a_type_of_the_churchs_own_has_a_picture_too_and_many_steps_abreast_go_on_the_next_row(church, capsys):
    from kit import draw

    from tests.test_types import retreats

    retreats(church)
    church.kit("start", "retreats", "--title", "A retreat with a very long name that goes on for more than one line of the picture", capsys=capsys)
    assert church.kit("map", "custom-retreat/latest", capsys=capsys)[0] == 0
    flow = church.flow("long", LONG)
    assert [len([n for n in row if "|" not in n]) for row in draw.rows(flow)[0]] == [1, 3, 3, 1]
    assert draw.picture(flow).width == 1080


def test_places_are_named_as_people_write_them(church):
    from kit import draw

    assert [draw._name(s) for s in ("youtube", "post-to-youtube", "spotify", "email-the-pastor", "take-in")] == \
        ["YouTube", "Post to YouTube", "Spotify", "Email the pastor", "Take in"]
