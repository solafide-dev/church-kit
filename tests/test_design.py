"""The church's look: one folder, the checks of what is drawn from it, the yes and what it
holds, the kit's plain item in its place, both ways of making an item, and the week's
picture. Every church here is made up."""

from __future__ import annotations

import json

import conftest
import pytest
from PIL import Image

pytest.importorskip("typst")
pytest.importorskip("pypdfium2")

DESIGN = '''[colors]
accent = "#8a2f2f"
band = "#1d2a3a"
band-text = "#f4efe6"

[fonts]
display = "EB Garamond"
body = "Figtree"

[card]
way = "template"
picture = "none"
'''
CARD_FLOW = 'title = "C"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "make-card"\n[steps.look]\npause = "Look at the card."\nafter = ["slide"]\n'


def design(church):
    for name in ("kit.design", "kit.design.engine", "kit.design.lock", "kit.design.commands", "kit.design.checks"):
        __import__(name)
    return church.design


@pytest.fixture
def looked(church, capsys):
    """A church with a design folder begun from the plain starting point."""
    church.write("design/design.toml", DESIGN)
    code, said = church.kit("design", "start", capsys=capsys)
    assert code == 0, said
    church.tools.every.cache_clear()
    return church


def test_the_plain_start_is_shown_without_a_fault_and_approved(looked, capsys):
    code, said = looked.kit("design", "show", "card", capsys=capsys)
    assert code == 0 and "No faults" in said and "approve card" in said, said
    assert (looked.home / "work" / "design" / "card" / "all.png").is_file()
    code, said = looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    assert code == 0 and "Approved" in said, said
    held = json.loads(looked.read("design/approved/card.json"))
    assert held["by"] == "the pastor" and set(held["samples"]) >= {"plain", "long", "bare"} and all(s["marks"] and s["small"] for s in held["samples"].values())
    code, said = looked.kit("design", "status", capsys=capsys)
    assert "the sermon's card: the church's own design, approved by the pastor" in said, said


def test_a_card_is_made_by_code_from_the_churchs_design(looked, capsys):
    looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    flow = looked.flow("c", CARD_FLOW)
    record = looked.sermon(flow="c", passage="John 10:1-18", speaker="Ruth Okafor")
    assert looked.flows.doer(flow.steps["slide"]) == "code"
    code, said = looked.kit("go", capsys=capsys)
    assert code == 0, said
    record = looked.records.read(record["id"])
    picture = Image.open(looked.records.get(record, "picture")["file"])
    assert picture.size == (1920, 1080)
    assert "plain version" not in said


def test_a_design_that_changed_after_its_yes_is_not_used_and_the_person_hears_it(looked, capsys):
    looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    template = looked.read("design/templates/card.typ")
    looked.write("design/templates/card.typ", template.replace("dx: 140pt, block(width: 1640pt", "dx: 300pt, block(width: 1400pt"))
    flow = looked.flow("c", CARD_FLOW)
    record = looked.sermon(flow="c")
    code, said = looked.kit("go", capsys=capsys)
    assert code == 0 and "kit's plain version of the sermon's card" in said and "design/templates/card.typ changed since" in said, said
    code, said = looked.kit("next", capsys=capsys)
    assert "tell them as you ask: this is the kit's plain version" in said, said
    code, said = looked.kit("design", "status", capsys=capsys)
    assert "NOT USED" in said, said


def test_a_change_that_draws_the_same_pictures_keeps_the_yes(looked, capsys):
    looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    looked.write("design/templates/card.typ", "// a remark, and nothing drawn differently\n" + looked.read("design/templates/card.typ"))
    lock = design(looked).lock
    assert lock.holds("card") == (True, "")


def test_a_week_that_does_not_fit_gets_the_plain_one_and_is_heard_before_it_is_made(looked, capsys):
    # A card with room for a short title only, and no smaller size to fall to.
    template = looked.read("design/templates/card.typ")
    looked.write("design/templates/card.typ", template.replace("sizes: (132pt, 116pt, 100pt, 84pt, 72pt, 60pt)", "sizes: (240pt,)").replace("height: 560pt", "height: 2000pt"))
    assert "sizes: (240pt,)" in looked.read("design/templates/card.typ") and "height: 2000pt" in looked.read("design/templates/card.typ")  # a title that cannot shrink
    lock, engine = design(looked).lock, design(looked).engine
    weeks = {k: v for k, v in engine.samples("card").items() if k in ("plain", "bare")}
    shown = lock.show("card", weeks)
    assert not any(s.faults for s in shown), [s.faults for s in shown]
    lock.write("card", "the pastor", shown)
    flow = looked.flow("c", CARD_FLOW)
    record = looked.sermon("2026-03-15-long", flow="c", title="The Unsearchable Riches of the Incomprehensibility of Our Covenant-Keeping God in Transubstantiation Controversies")
    why = lock.fits("card", record)
    assert why and "does not fit" in why[0], why
    code, said = looked.kit("next", capsys=capsys)
    assert "tell    the sermon's card of this one will be the kit's plain version" in said, said
    code, said = looked.kit("go", capsys=capsys)
    assert code == 0 and "kit's plain version" in said and "this week does not fit it" in said, said


def test_check_knows_a_design_with_no_yes_and_one_whose_yes_no_longer_holds(looked, capsys):
    code, said = looked.kit("check", capsys=capsys)
    assert "The church has not said yes to its design of the sermon's card" in said and "would go out in its place" in said, said
    looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    code, said = looked.kit("check", capsys=capsys)
    assert "design of the sermon's card" not in said, said
    looked.write("design/design.toml", DESIGN.replace('band = "#1d2a3a"', 'band = "#5a1d1d"'))
    code, said = looked.kit("check", capsys=capsys)
    assert "is not what the pastor said yes to" in said and "design/design.toml changed since" in said, said


@pytest.mark.parametrize("line, said", [
    ('[card]\nway = "sometimes"', "[card] way is 'sometimes'"),
    ('[slides]\nsize = 720', "[slides] size is 720"),
    ('[card]\npicture = "cover.jpg"', "[card] picture is 'cover.jpg'"),
    ('[website]\nway = "weekly"', "the website is always made by code"),
    ('[colors]\naccent = "red"', "[colors] accent is 'red'"),
])
def test_check_says_what_is_wrong_with_the_design_file(church, capsys, line, said):
    church.write("design/design.toml", line + "\n")
    code, printed = church.kit("check", capsys=capsys)
    assert code != 0 and said in printed, printed


# New each week --------------------------------------------------------------------------------------

WEEKLY = DESIGN.replace('way = "template"\npicture = "none"', 'way = "weekly"\npicture = "weekly"')
ART = conftest.REPO / "kit" / "design" / "samples" / "art"


@pytest.fixture
def weekly(church, capsys):
    church.write("design/design.toml", WEEKLY)
    church.kit("design", "start", capsys=capsys)
    church.tools.every.cache_clear()
    flow = church.flow("c", CARD_FLOW)
    record = church.sermon(flow="c", passage="John 10:1-18", speaker="Ruth Okafor")
    return church, flow, record


def test_a_card_new_each_week_is_the_agents_and_goes_through_the_same_checks(weekly, capsys, tmp_path):
    church, flow, record = weekly
    assert church.flows.doer(flow.steps["slide"]) == "agent"
    church.kit("design", "remark", "Quiet, please. Nothing that shouts.", "--by", "the pastor", "--about", "card", capsys=capsys)
    code, said = church.kit("do", record["id"], "slide", capsys=capsys)
    job = (church.home / "work" / record["id"] / "slide" / "job.md").read_text(encoding="utf-8")
    assert "Nothing that shouts" in job and f"churchkit design picture FILE --for {record['id']}" in job and "made new each week" in job, job
    own = church.home / "work" / record["id"] / "design" / "card" / "card.typ"
    assert not own.exists() and "--from WHAT" in job
    code, said = church.kit("design", "week", "card", record["id"], capsys=capsys)
    assert code != 0 and "Say what to begin from" in said and "blank" in said and "classic" in said, said
    assert church.kit("design", "week", "card", record["id"], "--from", "plain", capsys=capsys)[0] == 0 and own.is_file()
    # The week's picture: what a program can refuse, it refuses.
    small = tmp_path / "small.jpg"
    Image.new("RGB", (640, 360), "#335").save(small)
    code, said = church.kit("design", "picture", small, "--for", record["id"], "--is", "made", "--from", "painted for this sermon", capsys=capsys)
    assert code != 0 and "640 by 360" in said, said
    code, said = church.kit("design", "picture", ART / "dark.jpg", "--for", record["id"], "--is", "found", "--from", "a picture site", capsys=capsys)
    assert code != 0 and "--licence" in said, said
    code, said = church.kit("design", "picture", ART / "dark.jpg", "--for", record["id"], "--is", "found", "--from", "a picture site", "--licence", "CC0", capsys=capsys)
    assert code == 0 and "design/pictures.md" in said, said
    assert "found: a picture site" in church.read("design/pictures.md") and "CC0" in church.read("design/pictures.md")
    code, said = church.kit("design", "show", "card", "--week", record["id"], capsys=capsys)
    assert code == 0 and "this week's own design" in said, said
    # A week's own design that loses the passage is not taken.
    good = own.read_text(encoding="utf-8")
    assert 'if "passage" in shown and has(sermon.passage) {' in good
    own.write_text(good.replace('if "passage" in shown and has(sermon.passage) {', "if false {"), encoding="utf-8")
    (own.parent.parent.parent / "slide" / "answer.md").write_text("A lamp on a dark hill.", encoding="utf-8")
    code, said = church.kit("do", record["id"], "slide", capsys=capsys)
    assert "Refused" in said and "The sermon's passage is missing" in said, said
    said = church.kit("next", capsys=capsys)[1]
    assert "tell    the sermon's card of this one is not made yet: what was handed in has a fault" in said and "plain version" not in said, said
    # 61: words that are in none of the week's data are the agent's own, and the person who approves is told which.
    own.write_text(good.replace("// The church's logo, small", '#place(bottom + left, dx: 140pt, dy: -90pt, text(size: 40pt, fill: plain("words"))[Vote on Tuesday])\n// The church\'s logo, small'), encoding="utf-8")
    (own.parent.parent.parent / "slide" / "answer.md").write_text("A lamp on a dark hill.", encoding="utf-8")
    code, said = church.kit("do", record["id"], "slide", capsys=capsys)
    assert "are in none of the week's data, so the yes is to them too" in church.kit("next", capsys=capsys)[1] and "Vote" in church.kit("next", capsys=capsys)[1], said
    church.kit("do", record["id"], "slide", "--again", capsys=capsys)
    own.write_text(good, encoding="utf-8")
    (own.parent.parent.parent / "slide" / "answer.md").write_text("A lamp on a dark hill.", encoding="utf-8")
    code, said = church.kit("do", record["id"], "slide", capsys=capsys)
    assert code == 0, said
    record = church.records.read(record["id"])
    assert Image.open(church.records.get(record, "picture")["file"]).size == (1920, 1080)
    # A week whose design a check refused is said to wait, until it is mended.
    assert "is not made yet" not in church.kit("next", capsys=capsys)[1]


def test_the_church_switches_an_item_either_way(weekly, capsys):
    church, flow, record = weekly
    code, said = church.kit("design", "way", "card", "template", capsys=capsys)
    assert code == 0 and "filled by code" in said, said
    # Designed once, with a picture new each week: the picture is still the agent's to bring.
    assert church.flows.doer(church.flows.get("c").steps["slide"]) == "agent"
    church.write("design/design.toml", church.read("design/design.toml").replace('picture = "weekly"', 'picture = "none"'))
    assert church.flows.doer(church.flows.get("c").steps["slide"]) == "code"
    church.kit("design", "way", "card", "weekly", capsys=capsys)
    assert church.flows.doer(church.flows.get("c").steps["slide"]) == "agent"
    # A flow that works through many old sermons says so on its step, whatever the church chose.
    bulk = church.flow("bulk", CARD_FLOW.replace('tool = "make-card"', 'tool = "make-card"\nwith = { way = "template" }'))
    assert church.flows.doer(bulk.steps["slide"]) == "code"
    # And a flow written before 0.8 means what it meant.
    old = church.flow("old", CARD_FLOW.replace("make-card", "slide-plain"))
    assert old.steps["slide"].tool == "make-card" and church.flows.doer(old.steps["slide"]) == "code"
    old = church.flow("older", CARD_FLOW.replace("make-card", "slide-designed"))
    assert old.steps["slide"].tool == "make-card" and church.flows.doer(old.steps["slide"]) == "agent"


# Slides and the bulletin ---------------------------------------------------------------------------

SERVICE = "service/2099-01-04-morning"
SERVICE_FLOW = '''title = "S"
on = "service"
[steps.read]
tool = "service-from-a-person"
[steps.slides]
tool = "make-presentation"
after = ["read"]
[steps.bulletin]
tool = "make-bulletin"
after = ["read"]
[steps.approve]
pause = "Is it right?"
after = ["slides", "bulletin"]
'''


def service(church, capsys, lines=None):
    song = church.records.new("song", "rock")
    song.update({"title": "Rock of Ages", "copyright": "Public domain", "parts": [{"id": "v1", "kind": "verse", "lines": ["Rock of ages, cleft for me,", "Let me hide myself in Thee."]}]})
    church.records.save(song)
    flow = church.flow("service", SERVICE_FLOW)
    assert church.flows.problems(flow) == [], church.flows.problems(flow)
    lines = lines or [{"label": "Welcome"}, {"label": "Hymn", "kind": "song", "title": "Rock of Ages", "song": "rock"},
                      {"label": "Sermon", "kind": "sermon", "title": "The Cleft Rock", "passage": "Exodus 33:18-23", "led_by": "Ruth Okafor"}]
    church.runner.take_things(flow, [{"pieces": {"date": "2099-01-04", "name": "Morning", "lines": lines}}], church.tools.get("service-from-a-person"), flow.steps["read"])
    return church.kit("go", capsys=capsys)


def test_slides_are_pictures_in_three_forms_at_the_size_the_church_chose(church, capsys):
    pptx = pytest.importorskip("pptx")
    church.write("design/design.toml", DESIGN + "\n[slides]\nsize = 1440\n")
    code, said = service(church, capsys)
    assert code == 0, said
    folder = church.home / "work" / SERVICE / "slides"
    pictures = sorted((folder / "pictures").glob("*.png"))
    assert len(pictures) >= 3 and Image.open(pictures[0]).size == (2560, 1440)
    assert (folder / "presentation.pdf").read_bytes().startswith(b"%PDF")
    deck = pptx.Presentation(str(folder / "presentation.pptx"))
    assert len(deck.slides) == len(pictures) and all(len(slide.shapes) == 1 and slide.shapes[0].shape_type == 13 for slide in deck.slides)
    assert any("Rock of ages cleft for me" in slide.notes_slide.notes_text_frame.text for slide in deck.slides)
    record = church.records.read(SERVICE)
    assert church.records.get(record, "presentation")["file"].endswith("presentation.pptx")
    code, said = church.kit("next", capsys=capsys)
    assert "the slides are pictures: a word cannot be changed in them at the desk" in said, said
    # Another form handed on, for what the church shows them with.
    church.write("config/make-presentation.toml", 'hand_on = "pictures"\n')
    code, said = church.kit("do", SERVICE, "slides", "--again", capsys=capsys)
    record = church.records.read(SERVICE)
    assert church.records.get(record, "presentation")["file"].endswith("pictures.zip"), said


def test_a_bulletin_is_printed_in_the_churchs_design_once_it_has_a_yes(church, capsys):
    church.write("design/design.toml", DESIGN)
    church.write("design/bulletin.toml", '[colors]\naccent = "#8a2f2f"\n[style]\nheading_case = "normal"\n')
    code, said = service(church, capsys)
    assert code == 0 and "kit's plain version of the bulletin" in said and "has not said yes" in said, said
    code, said = church.kit("design", "approve", "bulletin", "--by", "the elder", capsys=capsys)
    assert code == 0, said
    code, said = church.kit("do", SERVICE, "bulletin", "--again", capsys=capsys)
    assert code == 0 and "plain version" not in said, said
    assert (church.home / "work" / SERVICE / "bulletin" / "bulletin.pdf").read_bytes().startswith(b"%PDF")


# The move ------------------------------------------------------------------------------------------

OLD_CHURCH = '''schema = 2

[church]
name = "Emberfall Chapel"
timezone = "America/Chicago"

# How the pages look.
[branding]
wordmark_bold = "Emberfall"
wordmark_plain = "Chapel"
assets = "branding"
logo = "mark.svg"
theme = "paper"
stylesheet = "custom.css"

[branding.style]
sermon_list = "cards"

[branding.colors]
accent = "#b5532a"
band = "#22201c"
band-text = "#f5efe4"

[branding.colors.dark]
accent = "#e08a5b"

[branding.fonts]
stylesheet = "https://fonts.example/css?family=Lora"
display = \'"Lora", Georgia, serif\'
body = \'"Figtree", system-ui, sans-serif\'

[work]
at_once = 1
'''
OLD_FLOW = 'title = "W"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "slide-designed"\n[steps.look]\npause = "Look."\nafter = ["slide"]\n'


@pytest.fixture
def old(church):
    church.write("church.toml", OLD_CHURCH)
    church.write("branding/custom.css", "body { margin: 0 }\n")
    church.write("branding/mark.svg", "<svg xmlns='http://www.w3.org/2000/svg'/>")
    church.write("config/slide-designed.toml", 'options = 3\ndesign = """\nNavy and gold. A painting from the anchor verse, with no words in it.\n"""\n')
    church.write("resources/slide-designed/learned.md", "- 2026-12-20, the pastor: the title was too small.\n")
    Image.new("RGB", (64, 36), "#123").save(church.home / "resources" / "slide-designed" / "example-joy.png")
    church.write("flows/weekly.toml", OLD_FLOW)
    return church


def test_migrate_moves_the_look_to_one_folder_and_the_website_reads_the_same(old, capsys):
    before = old.settings.load(old.home / "church.toml")["branding"]
    code, said = old.kit("migrate", "--dry-run", capsys=capsys)
    assert code == 0 and "would: design/design.toml" in said and not (old.home / "design").exists(), said
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0, said
    church = old.read("church.toml")
    assert "schema = 3" in church and "[branding" not in church and "[work]\nat_once = 1" in church and 'name = "Emberfall Chapel"' in church
    old.settings.settings.cache_clear()
    after = old.settings.load(old.home / "church.toml")["branding"]
    assert after == {**before, "assets": "design/website"}
    assert old.read("design/website/custom.css") == "body { margin: 0 }\n" and not (old.home / "branding").exists()
    look = old.design.look()
    assert look["fonts"] == {"display": "Lora", "body": "Figtree"} and look["card"]["way"] == "weekly" and look["card"]["options"] == 3
    language = old.read("design/language.md")
    assert "Navy and gold. A painting from the anchor verse" in language and "the title was too small" in language
    assert "(Newest first." not in language and [line for line in language.splitlines() if line.startswith("## ")] == ["## What the church said", "## What the church agreed"]  # no empty headings
    assert "schema = 3\n\n[church]" in church  # the blank line is as the church had it
    assert "No program can draw in Lora (`display`) yet" in said and "Figtree (`" not in said, said
    assert "BEFORE THE NEXT CARD" in said and "churchkit design status" in said and "made as it was" not in said, said
    assert held(old) == ["joy"] and not (old.home / "design" / "examples").exists()  # the cards it chose are the first of its collection
    assert 'tool = "make-card"' in old.read("flows/weekly.toml") and not (old.home / "config" / "slide-designed.toml").exists()
    assert old.flows.doer(old.flows.get("weekly").steps["slide"]) == "agent"
    # Run again: there is nothing left to move.
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "Nothing to move" in said, said
    code, said = old.kit("check", capsys=capsys)
    assert "error" not in said.lower() or "0 errors" in said, said


def test_migrate_writes_over_nothing_and_can_be_run_again_after_a_stop(old, capsys):
    """A design folder that was there already, with other contents: the church's look stays
    where it is and is laid over nothing, and the kit says what is to be done."""
    old.write("design/design.toml", '[colors]\naccent = "#000000"\n')
    old.write("design/website/custom.css", "body { margin: 1px }\n")
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "both are kept" in said and "[branding] stays in church.toml" in said, said
    assert old.read("design/design.toml") == '[colors]\naccent = "#000000"\n'
    assert 'accent = "#b5532a"' in old.read("design/moved-in-0.8/design.toml") and "[branding]" in old.read("church.toml")
    assert old.read("design/website/custom.css") == "body { margin: 1px }\n" and old.read("branding/custom.css") == "body { margin: 0 }\n"
    again = old.kit("migrate", capsys=capsys)[1]
    assert "[branding] stays in church.toml" in again and old.read("design/design.toml") == '[colors]\naccent = "#000000"\n'
    # Put in its place, as it says: the move is made, and the stylesheet that was in the way is kept beside the church's.
    old.write("design/design.toml", old.read("design/moved-in-0.8/design.toml"))
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "[branding" not in old.read("church.toml"), said
    assert old.read("design/website/custom.css") == "body { margin: 1px }\n" and old.read("design/moved-in-0.8/website/custom.css") == "body { margin: 0 }\n"


def test_a_church_that_made_its_picture_by_code_goes_on_making_it_by_code(church, capsys):
    church.write("church.toml", OLD_CHURCH)
    church.write("config/slide-plain.toml", 'show = ["passage", "date"]\naccent = "#ffcc00"\n')
    church.write("flows/weekly.toml", OLD_FLOW.replace("slide-designed", "slide-plain"))
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and "config/slide-plain.toml had `accent" in said, said
    card = church.design.look()["card"]
    assert card["way"] == "template" and card["picture"] == "none" and card["show"] == ["passage", "date"]
    flow = church.flows.get("weekly")
    assert flow.steps["slide"].tool == "make-card" and church.flows.doer(flow.steps["slide"]) == "code"
    record = church.sermon(flow="weekly", passage="John 10:1-18", speaker="Ruth Okafor")
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and church.records.get(church.records.read(record["id"]), "picture"), said


PRINTED_FLOW = '''title = "S"
on = "service"
[steps.read]
tool = "service-from-a-person"
[steps.print]
tool = "make-bulletin"
after = ["read"]
[steps.approve]
pause = "Is it right?"
after = ["print"]
'''


@pytest.mark.parametrize("passed", [True, False], ids=["a yes that was given", "a question that is out"])
def test_what_was_approved_before_the_move_is_not_asked_again(church, capsys, passed):
    """The look moves to other files, and the marks of what a person saw are worked out from
    those files: they are written afresh, so that the move asks nobody anything."""
    church.write("church.toml", OLD_CHURCH)
    church.write("branding/mark.svg", "<svg xmlns='http://www.w3.org/2000/svg'/>")
    church.write("config/make-bulletin.toml", 'design = "modern"\n\n[colors]\naccent = "#7a1f1f"\n\n[[blocks]]\nblock = "order"\n')
    church.settings.settings.cache_clear()
    flow = church.flow("service", PRINTED_FLOW)
    found = [{"pieces": {"date": "2099-01-04", "name": "Morning", "lines": [{"label": "Welcome"}]}}]
    church.runner.take_things(flow, found, church.tools.get("service-from-a-person"), flow.steps["read"])
    assert church.kit("go", capsys=capsys)[0] == 0
    if passed:
        assert church.kit("pass", "service/2099-01-04-morning", "approve", "--by", "the elder", capsys=capsys)[0] == 0
    before = church.kit("next", capsys=capsys)[1]
    assert ("Nothing is waiting" if passed else "ready   approve") in before and "changed since" not in before, before
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and "design/bulletin.toml" in said, said
    assert 'like = "modern"' in church.read("design/bulletin.toml") and '"#7a1f1f"' in church.read("design/bulletin.toml")
    held = church.read("config/make-bulletin.toml")
    assert "design" not in held and "[colors]" not in held and 'block = "order"' in held
    assert church.kit("next", capsys=capsys)[1] == before
    assert church.kit("go", capsys=capsys)[0] == 0 and church.kit("next", capsys=capsys)[1] == before
    if not passed:
        assert church.kit("pass", "service/2099-01-04-morning", "approve", "--by", "the elder", capsys=capsys)[0] == 0
    # And a change to the look after the move is still seen.
    church.write("design/bulletin.toml", church.read("design/bulletin.toml").replace("#7a1f1f", "#1f1f7a"))
    assert "changed since it was approved" in church.kit("next", capsys=capsys)[1]


# Each check, broken on purpose ----------------------------------------------------------------------

CARD_BROKEN = {
    "the page's size": (('#show: screen.with(fill: plain("ground"))', '#set page(width: 1000pt, height: 600pt, margin: 0pt, fill: black)'), "It is not 1920 by 1080"),
    "a word of the week left out": (('if "passage" in shown and has(sermon.passage) {', "if false {"), "The sermon's passage is missing"),
    "type too small to read": (('block(text(size: 46pt, font: font("body"), sermon.speaker))', 'block(text(size: 20pt, font: font("body"), sermon.speaker))'), "and the least that can be read is 36"),
    "words at the edge": (("#place(left + horizon, dx: 140pt, block(width: 1640pt, {", "#place(left + horizon, dx: 6pt, block(width: 1640pt, {"), "nearer the edge than 48"),
    "words that cannot be read against the ground": (('set text(font: font("display"), fill: plain("words"))', 'set text(font: font("display"), fill: plain("ground").lighten(14%))'), "cannot be read surely against what is behind"),
    "words over other words": (("  fit(width: 1640pt, height: 560pt,", "  place(text(size: 110pt, sermon.speaker))\n  fit(width: 1640pt, height: 560pt,"), "words are drawn over other words"),
    "a title cut by a box that clips": (("  fit(width: 1640pt, height: 560pt, sizes: (132pt, 116pt, 100pt, 84pt, 72pt, 60pt), s => block(inset: (bottom: 0.14 * s), text(size: s, weight: \"bold\", sermon.title)))",
                                         '  block(width: 900pt, height: 60pt, clip: true, text(size: 100pt, weight: "bold", sermon.title))'), "cut off: only a part of each is drawn"),
    "a speaker drawn at a third of the size": (('block(text(size: 46pt, font: font("body"), sermon.speaker))', 'scale(x: 30%, y: 30%, origin: left, reflow: true, block(text(size: 46pt, font: font("body"), sermon.speaker)))'), "and the least that can be read is 36"),
    "letters squeezed thin": (('block(text(size: 46pt, font: font("body"), sermon.speaker))', 'scale(x: 15%, y: 100%, origin: left, reflow: true, block(text(size: 46pt, font: font("body"), sermon.speaker)))'), "and the least that can be read is 36"),
    "a speaker upside down": (('block(text(size: 46pt, font: font("body"), sermon.speaker))', 'rotate(180deg, block(text(size: 46pt, font: font("body"), sermon.speaker)))'), "drawn upside down"),
    "a speaker mirrored": (('block(text(size: 46pt, font: font("body"), sermon.speaker))', 'scale(x: -100%, block(text(size: 46pt, font: font("body"), sermon.speaker)))'), "drawn mirrored"),
    "more than one page": (("// The church's logo, small", '#pagebreak()\n#text(size: 80pt, fill: plain("words"), sermon.title)\n// The church\'s logo, small'), "A card is one picture, and this drew 2 pages"),
}


@pytest.mark.parametrize("what", CARD_BROKEN)
def test_each_check_of_a_card_finds_what_was_broken_on_purpose(looked, what):
    (was, now), said = CARD_BROKEN[what]
    template = looked.read("design/templates/card.typ")
    assert was in template, was
    lock, engine = design(looked).lock, design(looked).engine
    weeks = {k: v for k, v in engine.samples("card").items() if k == "plain"}
    assert not lock.show("card", weeks)[0].faults  # as it came, it has none
    looked.write("design/templates/card.typ", template.replace(was, now))
    faults = lock.show("card", weeks)[0].faults
    assert any(said in fault for fault in faults), faults


SLIDES_BROKEN = {
    "what everyone says not marked off": (("if u.all { strong(u.text) } else { u.text }", "u.text"), "what everyone says looks the same as what one person says"),
    "a sung line that takes too many rows": (('#set text(font: font("body"), fill: plain("words"), size: 76pt)', '#set text(font: font("body"), fill: plain("words"), size: 150pt)'), "One sung line takes"),
    "words too small for the back row": (('#set text(font: font("body"), fill: plain("words"), size: 76pt)', '#set text(font: font("body"), fill: plain("words"), size: 40pt)'), "and the least that can be read is 60"),
    "a note for those who serve": (("    let head = (slide.title, slide.part).filter(has).join", '    place(bottom + right, dx: -80pt, dy: -80pt, text(size: 30pt, data.never.join(" ")))\n    let head = (slide.title, slide.part).filter(has).join'), "A note for those who serve is shown"),
}


@pytest.mark.parametrize("what", SLIDES_BROKEN)
def test_each_check_of_the_slides_finds_what_was_broken_on_purpose(looked, what, capsys):
    (was, now), said = SLIDES_BROKEN[what]
    assert looked.kit("design", "start", "slides", capsys=capsys)[0] == 0
    template = looked.read("design/templates/slides.typ")
    assert was in template, was
    lock, engine = design(looked).lock, design(looked).engine
    weeks = engine.samples("slides")
    looked.write("design/templates/slides.typ", template.replace(was, now))
    faults = [fault for shown in lock.show("slides", weeks) for fault in shown.faults]
    assert any(said in fault for fault in faults), faults


@pytest.mark.parametrize("name", ["plain", "classic", "modern", "magazine", "side-panel", "three-fold"])
def test_every_starting_point_is_a_whole_look_without_a_fault(church, capsys, name):
    """A church that takes one has a card, slides and a bulletin that pass the checks as they come."""
    code, said = church.kit("design", "start", "--from", name, capsys=capsys)
    assert code == 0 and "card" in said and "slides" in said and "bulletin" in said, said
    lock, engine = design(church).lock, design(church).engine
    for item in ("card", "slides", "bulletin"):
        samples = engine.samples(item)
        weeks = {k: v for k, v in samples.items() if k in ("plain", "long", "bare")} if item == "card" else {"plain": samples["plain"]}
        for shown in lock.show(item, weeks):
            assert not shown.faults, (name, item, shown.name, shown.faults)
    code, said = church.kit("design", "status", capsys=capsys)
    assert code == 0 and said.count("NOT USED") == 2, said  # the slides and the bulletin wait for a yes; the card is made new each week, with that week's own


def test_the_move_says_where_a_churchs_own_tool_still_names_what_moved(old, capsys):
    old.write("custom/tools/handout/make.py", 'LOGO = "branding/mark.svg"\n')
    old.write("config/github.toml", 'paths = ["data", "branding", "config"]\n')
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "custom/tools/handout/make.py (line 1)" in said and "branding/ is design/website/ now" in said, said
    assert old.read("custom/tools/handout/make.py") == 'LOGO = "branding/mark.svg"\n'  # what the church made is not changed
    assert '"design"' in old.read("config/github.toml") and '"branding"' not in old.read("config/github.toml")


# What the data worker found, following the guides -------------------------------------------------


def test_the_move_leaves_no_folder_named_for_a_tool_that_is_gone(old, capsys):
    old.write("resources/slide-plain/sanctuary.txt", "a note about the picture\n")
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0, said
    assert not (old.home / "resources" / "slide-designed").exists() and not (old.home / "resources" / "slide-plain").exists()
    assert old.read("design/moved-in-0.8/resources/slide-plain/sanctuary.txt") == "a note about the picture\n"
    code, said = old.kit("check", capsys=capsys)
    assert "slide-designed" not in said and "slide-plain" not in said, said


def test_choosing_a_way_changes_no_page_that_is_the_kits_own(looked, capsys):
    """The examples' pages are the kit's files: the same in every church's copy, whatever the
    church chose, so that an update never collides with one."""
    import shutil

    shutil.copytree(conftest.REPO / "flows" / "examples", looked.home / "flows" / "examples")
    looked.flow("c", CARD_FLOW)
    before = {p.name: p.read_bytes() for p in (looked.home / "flows" / "examples").glob("*.md")}
    looked.flows.write_pages()
    before = {p.name: p.read_bytes() for p in (looked.home / "flows" / "examples").glob("*.md")}
    assert before == {p.name: p.read_bytes() for p in (conftest.REPO / "flows" / "examples").glob("*.md")}  # as the kit ships them
    for how in ("weekly", "template"):
        for item in ("card", "slides", "bulletin"):
            code, said = looked.kit("design", "way", item, how, capsys=capsys)
            assert code == 0 and "flows/examples" not in said, said
            assert {p.name: p.read_bytes() for p in (looked.home / "flows" / "examples").glob("*.md")} == before
    assert looked.flows.stale() == []
    assert "code" in looked.read("flows/c.md") or "program" in looked.read("flows/c.md")  # the church's own page does follow its choice


def test_status_and_remark_say_what_is_there(church, capsys):
    church.write("design/design.toml", DESIGN)
    code, said = church.kit("design", "status", capsys=capsys)
    assert code == 0 and "nothing yet of the look in words" in said and "the look in words in language.md" not in said, said
    assert church.kit("design", "remark", "Nothing flashy.", "--by", "the pastor", capsys=capsys)[0] == 0
    assert church.kit("design", "remark", "The title is too small.", "--by", "the pastor", "--about", "card", capsys=capsys)[0] == 0
    text = church.read("design/language.md")
    first, second = text.index("The title is too small."), text.index("Nothing flashy.")
    assert first < second and text.endswith("flashy.\u201d\n"), text
    church.write("design/language.md", text + "\n## How they like it\n\nQuiet.\n")  # and what an agent wrote after it stays apart from it
    church.kit("design", "remark", "Yes.", "--by", "the pastor", capsys=capsys)
    assert "flashy.\u201d\n\n## How they like it\n\nQuiet.\n" in church.read("design/language.md")
    assert "the look in words in language.md" in church.kit("design", "status", capsys=capsys)[1]


def test_the_starters_design_file_names_every_font_the_kit_has():
    from kit.design import engine

    text = (conftest.REPO / "design" / "design.toml").read_text(encoding="utf-8")
    comment = next(line for line in text.splitlines() if "the kit's own (" in line)
    assert all(family in comment for family in ("Figtree", "EB Garamond", "Bebas Neue", "Anton"))
    assert {"figtree", "ebgaramond", "bebasneue", "anton"} <= {name.replace(" ", "").casefold() for name in engine.families()}


# The worst place a word can stand, found on the day of the design ---------------------------------


def test_words_are_measured_over_the_worst_part_of_where_their_kind_is_drawn(looked, capsys):
    """Emberfall, in the trial: a verse's number in the church's orange was 4.3 to 1 over the
    brightest part of a drawn haze. No sample put a number there, so the design had its yes,
    and a real week fell back to the plain deck for it. Now the design is refused that day."""
    assert looked.kit("design", "start", "slides", capsys=capsys)[0] == 0
    template = looked.read("design/templates/slides.typ")
    patch = '    place(top + left, dx: 1150pt, dy: 300pt, rect(width: 600pt, height: 420pt, fill: rgb("#666666")))\n    let head = (slide.title, slide.part).filter(has).join'
    was = ('text(size: 0.55em, fill: plain("accent"), baseline: -0.5em, u.verse)', "    let head = (slide.title, slide.part).filter(has).join")
    assert all(part in template for part in was)
    # A grey patch to the right, where the ends of lines come and a verse's number never has yet; and the numbers in a grey of their own.
    looked.write("design/templates/slides.typ", template.replace(was[0], 'text(size: 0.55em, fill: rgb("#b0b0b0"), baseline: -0.5em, u.verse)').replace(was[1], patch))
    lock, engine = design(looked).lock, design(looked).engine
    shown = lock.show("slides", engine.samples("slides"))
    assert not any(s.faults for s in shown), [s.faults for s in shown]  # where each sample's words happen to stand, all can be read
    between = lock.across(shown)
    assert len(between) == 1 and "#b0b0b0" in between[0] and "over the brightest part of where words of that kind are drawn" in between[0] and "they need 4.5 to 1" in between[0], between
    code, said = looked.kit("design", "approve", "slides", "--by", "the pastor", capsys=capsys)
    assert code != 0 and "over the brightest part" in said and "Not approved" in said, said
    # Mended (the numbers in the colour of the words), it has its yes.
    looked.write("design/templates/slides.typ", template.replace(was[0], 'text(size: 0.55em, fill: plain("words"), baseline: -0.5em, u.verse)').replace(was[1], patch))
    code, said = looked.kit("design", "approve", "slides", "--by", "the pastor", capsys=capsys)
    assert code == 0, said


def test_a_card_is_tried_over_the_lightest_and_the_darkest_picture(looked):
    """Next week's picture is not known on the day of the design: words set straight on it
    are found out by a white one and a black one."""
    lock, engine = design(looked).lock, design(looked).engine
    weeks = {k: v for k, v in engine.samples("card").items() if k in ("over-white", "over-black")}
    assert len(weeks) == 2
    looked.write("design/design.toml", DESIGN.replace('picture = "none"', 'picture = "weekly"'))
    assert not any(s.faults for s in lock.show("card", weeks))  # the plain card washes the picture
    template = looked.read("design/templates/card.typ")
    wash = "  place(rect(width: 100%, height: 100%, fill: plain(\"ground\").transparentize(15%)))\n"
    assert wash in template
    looked.write("design/templates/card.typ", template.replace(wash, ""))
    faults = {s.name: s.faults for s in lock.show("card", weeks)}
    assert any("cannot be read surely" in fault for fault in faults["over-white"]) and not faults["over-black"], faults


# What the reviewer found (53 to 56): the move proves its own work ---------------------------------

BARE = 'schema = 2\n\n[church]\nname = "Emberfall Chapel"\ntimezone = "America/Chicago"\n\n'
LOOKS = {
    "nothing said": "",
    "a theme alone": '[branding]\ntheme = "classic"\n',
    "another theme alone": '[branding]\ntheme = "midnight"\n',
    "a theme and one colour": '[branding]\ntheme = "paper"\n[branding.colors]\naccent = "#b5532a"\n',
    "a theme and one font": '[branding]\ntheme = "bold"\n[branding.fonts]\nbody = \'"Lora", serif\'\n',
    "a font with no quotation marks": '[branding]\n[branding.fonts]\ndisplay = "Georgia, serif"\n',
    "its files in a folder that holds other things": '[branding]\nassets = "resources"\nlogo = "mark.svg"\nstylesheet = "custom.css"\n',
    "its files at the top of the repository": '[branding]\nassets = "."\nstylesheet = "custom.css"\n',
}


def _site(church, capsys) -> dict:
    import hashlib

    code, said = church.kit("make", "website", capsys=capsys)
    assert code == 0, said
    return {p.relative_to(church.home / "dist").as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted((church.home / "dist").rglob("*")) if p.is_file() and p.name != "made.json" and "pagefind" not in p.parts}


@pytest.mark.parametrize("what", LOOKS)
def test_the_website_is_the_same_after_the_move_whatever_the_church_had_said(church, capsys, what):
    """A church that never chose a font has its theme's on the website, before and after;
    one whose [branding] named a folder with other things in it keeps that folder whole."""
    church.write("church.toml", BARE + LOOKS[what])
    church.write("config/make-website.toml", 'title = "S"\nurl = "https://example.org"\n')
    for where in ("resources", "."):
        church.write(f"{where}/custom.css", "body { margin: 0 }\n")
    church.write("resources/mark.svg", "<svg xmlns='http://www.w3.org/2000/svg'/>")
    church.write("resources/transcribe/words.txt", "Emberfall\n")
    church.settings.settings.cache_clear()
    church.tools.config.cache_clear()
    church.sermon(speaker="Ruth Okafor")
    wide = "top of the repository" in what  # such a website copies the whole folder, itself included: it is not made twice here
    before, here = {} if wide else _site(church, capsys), sorted(p.relative_to(church.home).as_posix() for p in church.home.rglob("*") if p.is_file() and "dist" not in p.parts and "work" not in p.parts)
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0, said
    church.settings.settings.cache_clear()
    after = {} if wide else _site(church, capsys)
    assert "Compared: the website reads the same look as before the move" in said, said
    assert {k for k in {*before, *after} if before.get(k) != after.get(k)} == set(), said
    now = {p.relative_to(church.home).as_posix() for p in church.home.rglob("*") if p.is_file()}
    assert "resources/transcribe/words.txt" in now and "church.toml" in now and "custom.css" in now  # nothing that is not the website's was moved
    if "holds other things" in what or "top of the repository" in what:
        assert all(path in now for path in here if not path.startswith("branding/")), sorted(set(here) - now)
        assert "holds other things as well: it was left where it is" in said and not (church.home / "design" / "website").exists(), said
    if what in ("nothing said", "a theme alone"):
        assert "display" not in (church.design.read().get("fonts") or {}) and "fonts" not in (church.design.read().get("website") or {})


def test_a_step_with_settings_of_its_own_is_still_a_flow_after_the_move(old, capsys):
    """`with` is written once. Every flow the move writes is read back before it is written."""
    import tomllib

    old.write("config/slide-designed.toml", "options = 2\n")
    old.write("flows/old.toml", 'title = "O"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "slide-plain"\nwith = { show = ["passage"] }\nnote = "Ours."\n')
    old.write("flows/inline.toml", 'title = "I"\nexpects = ["title", "date"]\nsteps = { slide = { tool = "slide-plain" } }\n')
    old.write("flows/table.toml", 'title = "T"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "slide-plain"\n[steps.slide.with]\nshow = ["passage"]\n')
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0, said
    assert old.design.look()["card"]["way"] == "weekly"  # the church's own flow has the agent make it
    for name in ("old", "inline", "weekly"):
        held = tomllib.loads(old.read(f"flows/{name}.toml"))
        assert held["steps"]["slide"]["tool"] == "make-card", (name, held)
    assert tomllib.loads(old.read("flows/old.toml"))["steps"]["slide"] == {"tool": "make-card", "with": {"way": "template"}, "note": "Ours."}
    assert tomllib.loads(old.read("flows/inline.toml"))["steps"]["slide"] == {"tool": "make-card", "with": {"way": "template"}}
    assert "show = [\"passage\"] was a setting of the old tool" in said
    assert tomllib.loads(old.read("flows/table.toml"))["steps"]["slide"] == {"tool": "make-card", "with": {"way": "template"}}
    # One written in a way a program does not change is left whole, said, and goes on working.
    old.write("flows/odd.toml", 'title = "D"\nexpects = ["title", "date"]\n[steps]\nslide.tool = "slide-plain"\nslide.with.show = ["passage"]\n')
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "flows/odd.toml: the step slide still names a tool that is gone" in said and "slide-plain" in old.read("flows/odd.toml"), said
    for name in ("old", "inline", "table", "odd"):
        assert old.flows.doer(old.flows.get(name).steps["slide"]) == "code", name
    assert old.kit("check", capsys=capsys)[1].count("error:") == 0


def test_a_design_begun_before_the_move_takes_nothing_from_the_website(old, capsys):
    code, said = old.kit("design", "start", capsys=capsys)
    assert code != 0 and "churchkit migrate" in said and not (old.home / "design").exists(), said
    assert old.kit("design", "starts", capsys=capsys)[0] == 0  # looking is allowed
    # One made by hand all the same: the church's look stays where it is, and the kit says the truth.
    before = old.settings.load(old.home / "church.toml")["branding"]
    old.write("design/design.toml", '[card]\nway = "template"\n')
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "[branding] stays in church.toml and the website goes on reading it" in said, said
    old.settings.settings.cache_clear()
    assert old.settings.load(old.home / "church.toml")["branding"] == before and (old.home / "branding" / "custom.css").is_file()
    assert 'accent = "#b5532a"' in old.read("design/moved-in-0.8/design.toml")
    # Finished as it says, the move is made.
    old.write("design/design.toml", old.read("design/moved-in-0.8/design.toml"))
    code, said = old.kit("migrate", capsys=capsys)
    old.settings.settings.cache_clear()
    assert code == 0 and "[branding" not in old.read("church.toml") and old.settings.load(old.home / "church.toml")["branding"] == {**before, "assets": "design/website"}, said


def test_what_the_church_wrote_beside_its_settings_is_kept_and_a_long_text_is_not_a_table(old, capsys):
    import tomllib

    text = OLD_CHURCH.replace('accent = "#b5532a"\nband', 'accent = "#b5532a"  # the elders chose this on 3 May: do not change\n# text = "#333333"  ask Ruth\nband', 1)
    text = text.replace('timezone = "America/Chicago"', 'timezone = "America/Chicago"\nlocation = """\n[branding]\nTown"""')
    old.write("church.toml", text)
    before = tomllib.loads(text)
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0, said
    after = tomllib.loads(old.read("church.toml"))
    assert after["church"] == before["church"] and after["work"] == before["work"] and "branding" not in after and after["schema"] == 3
    kept = old.read("design/moved-in-0.8/branding-as-it-was.toml")
    assert "do not change" in kept and "ask Ruth" in kept and "branding-as-it-was.toml" in said


# 63: the road a church takes. The update first, and then the move ----------------------------------

from test_updating import apart, release  # noqa: E402, F401


@conftest.needs_git
@pytest.mark.parametrize("had", ["a look of its own", "nothing said"])
def test_the_kits_example_that_an_update_brings_is_never_taken_for_the_churchs_look(apart, capsys, had):
    """An older church updates: the kit's design/design.toml, which is there for a new church,
    comes into its folder. The move must put the church's own look in its place, and the
    website must read what it read before the update."""
    church = apart
    starter = (conftest.REPO / "design" / "design.toml").read_text(encoding="utf-8")
    church.write("church.toml", OLD_CHURCH if had == "a look of its own" else BARE)
    church.write("branding/custom.css", "body { margin: 0 }\n")
    church.write("branding/mark.svg", "<svg xmlns='http://www.w3.org/2000/svg'/>")
    conftest.git(church.home, "add", "-A")
    conftest.git(church.home, "commit", "-q", "-m", "Ours")
    church.settings.settings.cache_clear()
    before = church.settings.load(church.home / "church.toml")["branding"]
    release(church.upstream, "1.4.0", design__design_dot_toml=starter, design__website__README_dot_md="The kit's page.\n")
    code, said = church.kit("update", "--to", "1.4.0", capsys=capsys)
    assert code == 0, said
    assert church.read("design/design.toml") == starter  # this is what the update does, and why the move has to know the kit's example
    church.settings.settings.cache_clear()
    assert church.settings.load(church.home / "church.toml")["branding"] == before  # and until the move, the website reads what it read
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and "design/design.toml was the kit's example for a new church" in said and "Compared: the website reads the same look as before the move" in said, said
    church.settings.settings.cache_clear()
    after = church.settings.load(church.home / "church.toml")["branding"]
    assert {**after, "assets": before["assets"]} == before, {k: (before.get(k), after.get(k)) for k in {*before, *after} if before.get(k) != after.get(k)}
    assert "Grace" not in church.read("design/design.toml") and not (church.home / "design" / "moved-in-0.8" / "design.toml").exists()
    code, said = church.kit("check", capsys=capsys)
    assert "starter's example" not in said or had == "nothing said", said
    assert "Nothing to move" in church.kit("migrate", capsys=capsys)[1]


def test_the_list_of_the_kits_examples_holds_the_one_it_ships():
    """When design/design.toml is changed, its new mark is added to kit/design/move.py SHIPPED, and none is taken out:
    a church may update from any version that shipped one."""
    import hashlib

    from kit.design import move

    text = (conftest.REPO / "design" / "design.toml").read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(text).hexdigest() in move.SHIPPED and "bb255627c2881c3069dc3351bc46f60a097fd0e9afd5e1adf70a5a2271e3beb1" in move.SHIPPED


# 64: a machine without the drawing programs ---------------------------------------------------------

HIDE = '''
import sys
HIDDEN = {"typst", "pypdfium2", "numpy", "fontTools", "pptx", "reportlab", "segno", "faster_whisper", "av", "yt_dlp"}
class Without:
    def __init__(self, finder):
        self.finder = finder
    def find_spec(self, name, path=None, target=None):
        return None if name.split(".")[0] in HIDDEN else self.finder.find_spec(name, path, target)
    def invalidate_caches(self):
        pass
sys.meta_path[:] = [Without(finder) for finder in sys.meta_path]
from kit.cli import main
main(sys.argv[1:])
'''


@pytest.mark.parametrize("command", [("check",), ("next",), ("version",), ("flows",), ("make", "website", "--quick"), ("migrate", "--dry-run"), ("migrate",), ("design", "status")],
                         ids=lambda c: " ".join(c))
def test_a_machine_with_no_drawing_programs_runs_what_github_and_a_saving_machine_run(looked, command):
    """GitHub runs `uv sync --locked` and `churchkit check`, with no extras, before it makes
    any church's website; `churchkit save` runs the same check. None of these may need the programs
    that draw. Each is run here in a process of its own with those programs hidden."""
    import os
    import subprocess
    import sys

    church = looked  # it has a design folder, with a card of its own that has no yes
    church.write("config/make-website.toml", 'title = "S"\nurl = "https://example.org"\n')
    church.flow("c", CARD_FLOW)
    church.sermon(flow="c", speaker="Ruth Okafor", passage="John 10:1-18")
    env = {**os.environ, "KIT_HOME": str(church.home), "PYTHONPATH": str(conftest.REPO), "CI": ""}
    done = subprocess.run([sys.executable, "-c", HIDE, *command], cwd=church.home, env=env, capture_output=True, text=True)
    assert "Traceback" not in done.stderr and "ModuleNotFoundError" not in done.stderr, done.stderr[-1500:]
    assert done.returncode in (0, 1), (done.returncode, done.stdout[-600:], done.stderr[-600:])
    if command == ("check",):
        assert "0 errors" in done.stdout, done.stdout
    if command == ("make", "website", "--quick"):
        assert (church.home / "dist" / "index.html").is_file()


def test_the_logo_for_what_is_drawn_is_not_asked_of_the_website(church, capsys):
    """A church names its logo for the card and the slides (a file in design/art/). The
    website has its own, in its own folder, and is still made."""
    church.write("church.toml", 'schema = 3\n\n[church]\nname = "Harbour Street Church"\ntimezone = "America/Chicago"\n')
    church.write("design/design.toml", 'logo = "anchor.svg"\n' + DESIGN)
    church.write("design/art/anchor.svg", "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'><circle cx='5' cy='5' r='4'/></svg>")
    church.write("config/make-website.toml", 'title = "S"\nurl = "https://example.org"\n')
    church.settings.settings.cache_clear()
    church.tools.config.cache_clear()
    assert "logo" not in church.design.branding(church.design.read()) or church.design.branding(church.design.read())["logo"] != "anchor.svg"
    church.sermon(speaker="Ruth Okafor")
    code, said = church.kit("make", "website", "--quick", capsys=capsys)
    assert code == 0, said


def test_the_old_folder_keeps_a_page_so_that_no_update_moves_a_churchs_files_by_itself():
    """The Pursuit's copy, on the road from 0.6.8: when the kit only renamed branding/README.md to
    design/website/README.md, git took the whole folder for renamed, the older kit's update (which did
    not forbid that) carried the church's logo and stylesheet along to a place it then held to be the
    kit's, and they were gone. So the old page stays where it was, and the new one is another page."""
    import difflib

    old, new = (conftest.REPO / "branding" / "README.md").read_text(encoding="utf-8"), (conftest.REPO / "design" / "website" / "README.md").read_text(encoding="utf-8")
    assert difflib.SequenceMatcher(None, old, new).ratio() < 0.3  # git calls a file renamed when half of it is the same
    assert [p.name for p in (conftest.REPO / "branding").iterdir()] == ["README.md"]


# 59 and 62: a busy machine, and what else the lock hangs on ---------------------------------------


def test_a_machine_too_busy_to_draw_is_not_a_no(looked, capsys, monkeypatch):
    """Right after an update the lock looks at the design again. When the program that draws
    cannot be run just then, nothing is kept of it: the design is not held to have changed."""
    lock, engine = design(looked).lock, design(looked).engine
    weeks = {k: v for k, v in engine.samples("card").items() if k in ("plain", "bare")}
    lock.write("card", "the pastor", lock.show("card", weeks))
    assert lock.holds("card")[0]
    monkeypatch.setattr(lock, "kit_mark", lambda item: "another kit")  # as after an update
    real = engine.draw

    def busy(*args, **more):
        raise design(looked).Busy("The program that draws stopped twice, and not for anything in the design: no threads.")

    monkeypatch.setattr(engine, "draw", busy)
    with pytest.raises(design(looked).Busy):  # neither yes nor no
        lock.holds("card")
    record = looked.sermon("2026-03-15-quiet", title="Quiet")
    assert lock.fits("card", record) == []  # and nothing is foreseen of a week from it
    monkeypatch.setattr(engine, "draw", real)
    assert lock.holds("card") == (True, "")  # the machine is quiet again: the yes holds, with nothing done


def test_the_lock_sees_colour_and_keeps_a_fixed_picture_in_its_folder(looked, capsys):
    lock = design(looked).lock
    red, green = Image.new("RGB", (1920, 1080), "#101010"), Image.new("RGB", (1920, 1080), "#101010")
    red.paste((200, 30, 30), (0, 500, 1920, 560))
    green.paste((30, 140, 30), (0, 500, 1920, 560))  # as bright as the red, to an eye that sees no colour
    assert lock._alike(lock._small(red), lock._small(red)) and not lock._alike(lock._small(red), lock._small(green))
    looked.write("design/design.toml", DESIGN.replace('picture = "none"', 'picture = "../../church.toml"'))
    assert any("named by its name alone" in line for line in looked.design.problems())
    before = lock.kit_mark("card")
    assert before == lock.kit_mark("card")


# 58, 60, 61: what nobody would see ------------------------------------------------------------------


@pytest.mark.parametrize("title, speaker", [("우리를 용서하소서", "김요한"), ("赦免我们的债", "李明"), ("اغفر لنا ذنوبنا", "يوحنا")], ids=["Korean", "Chinese", "Arabic"])
def test_a_title_no_font_can_draw_is_not_sent_out_as_empty_boxes(church, capsys, title, speaker):
    """Code makes the card and nobody looks at how it is laid out. A title in letters that no
    font here has would be a row of boxes: the step stops, and says which letters and what to do."""
    church.write("design/design.toml", DESIGN)
    church.flow("c", 'title = "C"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "make-card"\n')  # with no pause after it
    record = church.sermon(flow="c", title=title, speaker=speaker, passage="Matthew 6:12")
    code, said = church.kit("go", capsys=capsys)
    assert "was not made" in said and "No font here has the letters" in said and title[0] in said and "churchkit design take" in said, said
    assert not church.records.get(church.records.read(record["id"]), "picture")
    code, said = church.kit("check", capsys=capsys)
    assert "No font here has the letters" in said and "the church's own sermons have" in said, said


def test_letters_the_kits_fonts_do_have_are_drawn(church, capsys):
    church.write("design/design.toml", DESIGN)
    church.flow("c", CARD_FLOW)
    for n, (title, speaker) in enumerate((("Прости нам долги наши", "Иван Петров"), ("Συγχώρησε", "Νίκος"), ("Tha thứ cho chúng con", "Nguyễn Văn Ứng"))):
        church.sermon(f"2026-03-{8 + n:02d}-x{n}", flow="c", title=title, speaker=speaker, passage="Matthew 6:12", date=f"2026-03-{8 + n:02d}")
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and "was not made" not in said and said.count("picture: saved") == 3, said
    assert "No font here has" not in church.kit("check", capsys=capsys)[1]


def test_the_plain_ones_own_fault_is_told_to_the_person_who_approves(looked, capsys, monkeypatch):
    lock = design(looked).lock
    real = lock.make

    def with_a_fault(item, week, *args, **more):
        made = real(item, week, *args, **more)
        made.plain_faults = ["On the card, “Wait” cannot be read surely against what is behind."]
        return made

    monkeypatch.setattr(lock, "make", with_a_fault)
    looked.flow("c", CARD_FLOW)
    looked.sermon(flow="c")
    code, said = looked.kit("go", capsys=capsys)
    assert code == 0, said
    assert "tell them as you ask: the kit's plain version of the sermon's card has a fault this week: On the card, “Wait” cannot be read" in looked.kit("next", capsys=capsys)[1]


def test_a_card_that_cannot_be_read_over_its_picture_is_foreseen(looked, capsys):
    """60: `churchkit next` drew the words alone, so it could not foresee what cannot be read. A card is drawn whole."""
    lock, engine = design(looked).lock, design(looked).engine
    Image.new("RGB", (1920, 1080), "#f4efe6").save(looked.home / "design" / "art" / "pale.png")  # the colour of the words
    looked.write("design/design.toml", DESIGN.replace('picture = "none"', 'picture = "pale.png"'))
    template = looked.read("design/templates/card.typ")
    looked.write("design/templates/card.typ", template.replace("  place(rect(width: 100%, height: 100%, fill: plain(\"ground\").transparentize(15%)))\n", ""))
    weeks = {k: v for k, v in engine.samples("card").items() if k == "plain"}
    shown = lock.show("card", weeks)
    lock.write("card", "the pastor", [lock.Shown(s.name, s.week, s.drawn, [], [], s.own, s.read, s.pages) for s in shown])  # a yes it should never have had
    looked.flow("c", CARD_FLOW)
    record = looked.sermon(flow="c", title="Grace")
    why = lock.fits("card", looked.records.read(record["id"]))
    assert why and "cannot be read surely" in why[0], why
    assert "will be the kit's plain version" in looked.kit("next", capsys=capsys)[1]


# 65: every starting point, in any church's colours ---------------------------------------------------

PALETTES = {
    "bone and gold": {"bg": "#e8e4da", "surface": "#f1eee6", "text": "#070707", "muted": "#6b685f", "accent": "#7d6019", "band": "#e8e4da", "band-text": "#070707", "band-muted": "#6b685f"},
    "black and gold": {"bg": "#0b0b0c", "surface": "#151517", "text": "#f3ead7", "muted": "#a59c88", "accent": "#d4a94a", "band": "#000000", "band-text": "#f3ead7", "band-muted": "#a59c88"},
    "navy and blue": {"bg": "#ffffff", "surface": "#f5f7fa", "text": "#1a1d21", "muted": "#8a94a3", "accent": "#1a7fc8", "band": "#0f2740", "band-text": "#ffffff", "band-muted": "#7f93ab"},
    "a pale yellow": {"bg": "#fffbe6", "surface": "#fff7cc", "text": "#3a3520", "muted": "#b3a86a", "accent": "#f2d94e", "band": "#f2d94e", "band-text": "#3a3520", "band-muted": "#8f8540"},
    "a mid grey": {"bg": "#8c8c8c", "surface": "#9a9a9a", "text": "#111111", "muted": "#5c5c5c", "accent": "#777777", "band": "#808080", "band-text": "#ffffff", "band-muted": "#b0b0b0"},
    "near white": {"bg": "#ffffff", "surface": "#fdfdfd", "text": "#222222", "muted": "#c9c9c9", "accent": "#f4f4f4", "band": "#fafafa", "band-text": "#eeeeee", "band-muted": "#e0e0e0"},
    "near black": {"bg": "#0a0a0a", "surface": "#101010", "text": "#dddddd", "muted": "#3a3a3a", "accent": "#141414", "band": "#050505", "band-text": "#1c1c1c", "band-muted": "#161616"},
}


@pytest.mark.parametrize("palette", PALETTES)
def test_every_starting_point_can_be_read_in_any_churchs_colours(church, palette):
    """A church sees a starting point in its own colours before it takes one. Where one of its
    colours is too faint for words on its ground, the nearest that can be read is drawn, and
    the kit says which: no starting point fails its own check for a church's colours."""
    said = "[colors]\n" + "".join(f'{k} = "{v}"\n' for k, v in PALETTES[palette].items()) + '\n[fonts]\ndisplay = "EB Garamond"\nbody = "Figtree"\n\n[card]\nway = "template"\npicture = "none"\n'
    church.write("design/design.toml", said)
    lock, engine, commands = design(church).lock, design(church).engine, design(church).commands
    cards = {k: v for k, v in engine.samples("card").items() if k == "long"}
    slides = {k: v for k, v in engine.samples("slides").items() if k == "plain"}
    for name, start in commands.starts().items():
        for item, weeks in (("card", cards), ("slides", slides)):
            for shown in lock.show(item, weeks, template=start["folder"] / "templates" / f"{item}.typ"):
                assert not shown.faults, (name, item, shown.name, shown.faults)
    faint = church.design.inks(church.design.look())[1]
    assert bool(faint) == (palette != "black and gold"), faint  # "bone and gold" is 4.4 to 1 in one place: what the review found
    if faint:
        assert all("the nearest to it that can be read. Nothing has to be done" in line for line in faint)


# Pages that come out empty --------------------------------------------------------------------------


def test_show_names_the_pages_a_short_service_leaves_empty_and_says_where_the_answer_is(church, capsys):
    """Linden, in the trial: one folded sheet, a short service, and two whole pages of ruled
    lines. And a service that did not reach the last page at all."""
    church.write("design/design.toml", DESIGN)
    church.write("design/bulletin.toml", 'like = "classic"\n')
    lock, engine = design(church).lock, design(church).engine
    short = {"plain": engine.samples("bulletin")["plain"]}
    church.write("config/make-bulletin.toml", 'layout = "folded"\nsongs = "title"\nreadings = "reference"\n[[blocks]]\nblock = "order"\n[[blocks]]\nblock = "notes"\n')
    church.tools.config.cache_clear()
    notes = [n for s in lock.show("bulletin", short) for n in s.notes]
    assert any("nothing but lines to write on" in n and "When pages come out empty" in n for n in notes), notes
    church.write("config/make-bulletin.toml", 'layout = "folded"\nsongs = "title"\nreadings = "reference"\n[[blocks]]\nblock = "order"\n[[blocks]]\nblock = "text"\ntext = "Give at the door."\npage = "back"\n')
    church.tools.config.cache_clear()
    notes = [n for s in lock.show("bulletin", short) for n in s.notes]
    assert any(" empty. A folded sheet has its pages in fours" in n and "When pages come out empty" in n for n in notes), notes
    guide = (conftest.REPO / "docs" / "bulletin.md").read_text(encoding="utf-8")
    assert "### When pages come out empty" in guide and all(word in guide for word in ('layout = "half"', "notes` block fills", "announcements"))
    assert "When pages come out empty" in (conftest.REPO / "tools" / "make-bulletin" / "prompt.md").read_text(encoding="utf-8")


def test_show_names_how_full_the_fullest_slide_is(looked, capsys):
    """Linden, in the trial: eight lines of a hymn on one slide, for a small television in a
    bright room. It passes every check, and only a person can say whether it will do."""
    assert looked.kit("design", "start", "slides", capsys=capsys)[0] == 0
    code, said = looked.kit("design", "show", "slides", "--sample", "full", capsys=capsys)
    assert code == 0, said
    line = next(l for l in said.splitlines() if l.startswith("The fullest slide has"))
    rows = int(line.split(" rows of words")[0].split()[-1])
    assert rows >= 4 and "each 76 pixels tall: one 14th of the screen's height" in line and "No check judges that" in line, line
    lock, engine = design(looked).lock, design(looked).engine
    shown = lock.show("slides", {"full": engine.samples("slides")["full"]})
    most = lock.fullest(shown)
    page = [w for w in shown[0].read.words if w.page == most["slide"] - 1 and w.size >= 60]
    assert most["rows"] == rows == len({round(w.base) for w in page}), (most, sorted({round(w.base) for w in page}))
    # Larger words: fewer rows to a slide, and it says so.
    template = looked.read("design/templates/slides.typ")
    looked.write("design/templates/slides.typ", template.replace("size: 76pt)", "size: 108pt)"))
    said = looked.kit("design", "show", "slides", "--sample", "full", capsys=capsys)[1]
    line = next(l for l in said.splitlines() if l.startswith("The fullest slide has"))
    assert int(line.split(" rows of words")[0].split()[-1]) < rows and "108 pixels tall: one 10th" in line, line


# Checking, without doing it all twice ---------------------------------------------------------------


def test_the_yes_after_a_clean_showing_draws_nothing_again(looked, capsys, monkeypatch):
    """`show`, then the pictures to a person, then `approve`: the second used to draw and
    check every sample again, half a minute to several minutes for the same pictures."""
    lock = design(looked).lock
    code, said = looked.kit("design", "show", "card", capsys=capsys)
    assert code == 0, said
    real, calls = lock.show, []
    monkeypatch.setattr(lock, "show", lambda *a, **k: calls.append(a) or real(*a, **k))
    code, said = looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    assert code == 0 and "As it was shown at" in said and calls == [], said
    assert lock.holds("card") == (True, "") and lock.read("card")["samples"]["plain"]["marks"]
    # Anything it hangs on changed since the showing: it is drawn and checked again.
    looked.write("design/templates/card.typ", looked.read("design/templates/card.typ").replace("size: 58pt", "size: 60pt"))
    code, said = looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    assert code == 0 and "As it was shown at" not in said and len(calls) == 1, said
    # And a showing that found a fault is never kept.
    looked.write("design/templates/card.typ", looked.read("design/templates/card.typ").replace('if "passage" in shown and has(sermon.passage) {', "if false {"))
    assert looked.kit("design", "show", "card", capsys=capsys)[0] != 0
    code, said = looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    assert code != 0 and "Not approved" in said and len(calls) == 3, said  # the showing, and the yes that drew it again


# The last five (69 to 73) ----------------------------------------------------------------------------


def test_a_machine_too_busy_on_the_day_stops_the_step_and_does_not_make_the_plain_one(looked, capsys, monkeypatch):
    """69: the plain one is for a week that does not fit. A machine that could not draw just
    then says nothing of the week: the step stops, and is run again."""
    lock, engine = design(looked).lock, design(looked).engine
    assert looked.kit("design", "show", "card", capsys=capsys)[0] == 0 and looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)[0] == 0
    looked.flow("c", 'title = "C"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "make-card"\n')  # with no pause: nobody would hear of a plain one
    record = looked.sermon(flow="c", passage="John 10:1-18", speaker="Ruth Okafor")
    real = engine.draw

    def busy(item, week, *args, **more):
        if not more.get("plain"):
            raise design(looked).Busy("The program that draws stopped twice, and not for anything in the design: no threads. A machine that is very busy does this. Do it again when it is less so.")
        return real(item, week, *args, **more)

    monkeypatch.setattr(engine, "draw", busy)
    code, said = looked.kit("go", capsys=capsys)
    assert "stopped twice" in said and "plain version" not in said and not looked.records.get(looked.records.read(record["id"]), "picture"), said
    monkeypatch.setattr(engine, "draw", real)
    code, said = looked.kit("go", capsys=capsys)
    assert code == 0 and "picture: saved" in said and "plain version" not in looked.kit("next", capsys=capsys)[1], said


def test_a_machine_too_busy_to_look_at_the_yes_stops_the_step_too(looked, capsys, monkeypatch):
    """After an update the kit first draws the samples again, to see whether the yes still holds.
    A machine too busy for that says nothing of the design: no plain one is made in its place."""
    lock, engine = design(looked).lock, design(looked).engine
    assert looked.kit("design", "show", "card", capsys=capsys)[0] == 0 and looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)[0] == 0
    looked.flow("c", 'title = "C"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "make-card"\n')
    record = looked.sermon(flow="c", passage="John 10:1-18", speaker="Ruth Okafor")
    monkeypatch.setattr(lock, "kit_mark", lambda item: "another kit")  # as after an update
    real = engine.draw

    def busy(item, week, *args, **more):
        if not more.get("plain"):
            raise design(looked).Busy("The program that draws stopped twice, and not for anything in the design: no threads.")
        return real(item, week, *args, **more)

    monkeypatch.setattr(engine, "draw", busy)
    code, said = looked.kit("go", capsys=capsys)
    assert "stopped twice" in said and "plain version" not in said and not looked.records.get(looked.records.read(record["id"]), "picture"), said
    monkeypatch.setattr(engine, "draw", real)
    code, said = looked.kit("go", capsys=capsys)
    assert code == 0 and "picture: saved" in said and "plain version" not in said, said


class Panic(BaseException):
    """What the program that draws raises when the machine gives it no threads."""


@pytest.mark.parametrize("updated", [False, True], ids=["as approved", "after an update"])
def test_a_machine_too_busy_to_print_the_bulletin_stops_the_step_and_keeps_no_wrong_no(church, capsys, monkeypatch, updated):
    """The bulletin is printed by its own tool, which says "too busy" by another road. The plain
    one is not made in place of the approved design, and the yes is not held to be lost."""
    import typst

    church.write("design/design.toml", DESIGN)
    church.write("design/bulletin.toml", '[colors]\naccent = "#8a2f2f"\n[style]\nheading_case = "normal"\n')
    service(church, capsys)
    assert church.kit("design", "approve", "bulletin", "--by", "the elder", capsys=capsys)[0] == 0
    lock, engine = design(church).lock, design(church).engine
    if updated:
        monkeypatch.setattr(lock, "kit_mark", lambda item: "another kit")
    real, compiler, now = engine.draw, typst.Compiler, {"busy": True, "own": False}

    def draw(item, week, *args, **more):
        now["own"] = not more.get("plain")  # the plain one could be drawn: it must not be
        return real(item, week, *args, **more)

    def starved(*args, **more):
        if now["busy"] and now["own"]:
            raise Panic("The global thread pool has not been initialized")
        return compiler(*args, **more)

    monkeypatch.setattr(engine, "draw", draw)
    monkeypatch.setattr(typst, "Compiler", starved)
    code, said = church.kit("do", SERVICE, "bulletin", "--again", capsys=capsys)
    assert code == 1 and "stopped twice" in said and "plain version" not in said, said
    now["busy"] = False
    assert lock.holds("bulletin") == (True, "")
    code, said = church.kit("do", SERVICE, "bulletin", "--again", capsys=capsys)
    assert code == 0 and "plain version" not in said, said


def test_a_machine_too_busy_is_told_as_that_by_every_command_that_looks_at_a_design(looked, capsys, monkeypatch):
    """`next`, `check`, `design status`, `way`, `show` and `approve`: none says that the design has
    faults, that its yes is lost, or that the plain one goes out."""
    lock, engine = design(looked).lock, design(looked).engine
    assert looked.kit("design", "show", "card", capsys=capsys)[0] == 0 and looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)[0] == 0
    looked.flow("c", 'title = "C"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "make-card"\n')
    looked.sermon(flow="c", passage="John 10:1-18", speaker="Ruth Okafor")
    monkeypatch.setattr(lock, "kit_mark", lambda item: "another kit")

    def busy(*args, **more):
        raise design(looked).Busy("The program that draws stopped twice, and not for anything in the design: no threads.")

    monkeypatch.setattr(engine, "draw", busy)
    wrong = ("plain version", "plain one goes out", "has faults", "FAULT", "record the yes")
    for command, right in ((["next"], ""), (["check"], "too busy"), (["design", "status"], "too busy"), (["design", "way", "card", "template"], "too busy"),
                           (["design", "show", "card"], "stopped twice"), (["design", "approve", "card", "--by", "the pastor"], "stopped twice"),
                           (["design", "show", "card", "--week", "the-good-shepherd"], "stopped twice")):
        code, said = looked.kit(*command, capsys=capsys)
        told = "\n".join(line for line in said.splitlines() if "slides" not in line and "bulletin" not in line)  # this church has said yes to its card alone
        assert right in told and not any(line in told for line in wrong), (command, said)
        if command == ["check"]:
            assert "0 errors" in said, said  # it holds nobody's save up
    assert lock.read("card")["by"] == "the pastor"


def test_the_refusal_over_the_worst_place_says_what_it_measured(looked, capsys):
    """70: a verse's number is measured over all the room that words of the verse's colour and
    size take. A heading on a ribbon in that very colour and size is counted with them, and
    the message says so, and that another size tells them apart."""
    assert looked.kit("design", "start", "slides", capsys=capsys)[0] == 0
    template = looked.read("design/templates/slides.typ")
    patch = '    place(top + left, dx: 1150pt, dy: 300pt, rect(width: 600pt, height: 420pt, fill: rgb("#666666")))\n    let head = (slide.title, slide.part).filter(has).join'
    looked.write("design/templates/slides.typ", template.replace('text(size: 0.55em, fill: plain("accent"), baseline: -0.5em, u.verse)', 'text(size: 0.55em, fill: rgb("#b0b0b0"), baseline: -0.5em, u.verse)')
                 .replace("    let head = (slide.title, slide.part).filter(has).join", patch))
    lock, engine = design(looked).lock, design(looked).engine
    between = lock.across(lock.show("slides", engine.samples("slides")))
    assert len(between) == 1 and "What was measured: these words stand in a line with words of #" in between[0] and "76 pixels" in between[0], between
    assert "give those another size, and the two kinds are told apart" in between[0]


def test_a_psalm_that_is_sung_keeps_its_passage_beside_its_first_line():
    """71: where the line's label already holds the title, the passage was the only thing beside it, and the first line took its place."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("prepare_for_test", conftest.REPO / "tools" / "make-bulletin" / "prepare.py")
    prepare = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prepare)
    settings = {"hymnal": "", "leaders": False, "posture": "none", "postures": {}}
    psalm = {"kind": "song", "label": "Sing Psalm 23", "title": "Psalm 23", "passage": "Psalm 23:1-6", "sings": {"parts": [({"lines": ["The Lord's my Shepherd, I'll not want;"]}, False)]}}
    line = prepare._line(psalm, settings, "first-line", "reference")
    assert line["detail"] == "The Lord's my Shepherd, I'll not want" and "Psalm 23:1-6" in line["beside"], line
    hymn = {"kind": "song", "label": "Hymn", "title": "Nicaea", "sings": {"parts": [({"lines": ["Holy, holy, holy!"]}, False)]}}
    made = prepare._line(hymn, settings, "first-line", "reference")
    assert made["detail"] == "Holy, holy, holy!" and "Nicaea" not in made["beside"]


def test_a_yes_after_a_showing_sees_that_the_churchs_name_changed(looked, capsys, monkeypatch):
    """72: some cards print the church's name."""
    lock = design(looked).lock
    assert looked.kit("design", "show", "card", capsys=capsys)[0] == 0
    weeks = lock.weeks_for("card")
    assert lock.kept_shown("card", weeks) is not None
    looked.write("church.toml", looked.read("church.toml").replace("Grace Chapel", "Hope Chapel"))
    assert "Hope Chapel" in looked.read("church.toml") and lock.kept_shown("card", weeks) is None
    code, said = looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    assert code == 0 and "As it was shown at" not in said, said


@pytest.mark.parametrize("palette", PALETTES)
def test_every_starting_points_bulletin_can_be_approved_in_any_churchs_colours(church, palette):
    """73: the magazine set its headings in the church's `band` colour on white paper, which for
    a church with a pale band is 1.3 to 1. No starting point's bulletin fails for a church's colours."""
    church.write("design/design.toml", "[colors]\n" + "".join(f'{k} = "{v}"\n' for k, v in PALETTES[palette].items()))
    church.settings.settings.cache_clear()
    lock, engine, commands = design(church).lock, design(church).engine, design(church).commands
    weeks = {"plain": engine.samples("bulletin")["plain"]}
    for name, start in commands.starts().items():
        folder = start["folder"]
        how = {"template": folder, "settings": commands._bulletin_of(folder), **({"resources": folder / "resources"} if (folder / "resources").is_dir() else {})}
        for shown in lock.show("bulletin", weeks, **how):
            assert not shown.faults, (name, shown.faults)


def test_a_font_taken_in_says_where_its_licence_is_and_what_to_call_it(looked, capsys, tmp_path):
    source = tmp_path / "PlayfairDisplay-Bold.ttf"
    source.write_bytes(next(design(looked).KIT_FONTS.glob("*.ttf")).read_bytes())
    code, said = looked.kit("design", "take", str(source), capsys=capsys)
    assert code == 0 and "--as OFL-PlayfairDisplay.txt" in said and "google/fonts/main/ofl/" in said, said
    licence = tmp_path / "OFL.txt"
    licence.write_text("A licence.")
    code, said = looked.kit("design", "take", str(licence), "--as", "OFL-PlayfairDisplay.txt", capsys=capsys)
    assert code == 0 and "Put in design/fonts/OFL-PlayfairDisplay.txt." in said and "licence beside it" not in said, said


def test_a_licence_that_is_there_is_not_asked_for_again(looked, capsys, tmp_path):
    font = next(design(looked).KIT_FONTS.glob("*.ttf")).read_bytes()
    looked.write("design/fonts/OFL-PlayfairDisplay.txt", "A licence.")
    for name, there in (("PlayfairDisplay-Bold.ttf", True), ("PlayfairDisplay[wght].ttf", True), ("Lora-Bold.ttf", False)):
        (tmp_path / name).write_bytes(font)
        said = looked.kit("design", "take", str(tmp_path / name), capsys=capsys)[1]
        assert ("Its licence is there already: design/fonts/OFL-PlayfairDisplay.txt" in said) is there and ("Keep its licence beside it" in said) is not there, said


def test_the_families_that_come_with_the_kit_are_the_ones_it_names(church):
    made = design(church)
    import typst

    assert {f.family.replace(" ", "") for f in typst.Fonts(include_system_fonts=False, include_embedded_fonts=False, font_paths=[str(made.KIT_FONTS)]).fonts()} == {name.replace(" ", "") for name in made.KITS_FAMILIES}


@pytest.fixture
def in_words(church, capsys):
    """A church after the move, which had its look in words and cards it chose, and never a card
    of its own: the agent drew each one."""
    church.write("design/design.toml", WEEKLY)
    church.write("design/language.md", "# How this church looks\n\n## Settled\n\nGold on navy, an arch, and a painting.\n")
    church.tools.every.cache_clear()
    church.flow("c", CARD_FLOW)
    return church, church.sermon(flow="c", passage="John 10:1-18", speaker="Ruth Okafor")


def test_a_reading_of_the_fonts_that_fails_is_tried_again_and_then_said_plainly(looked, capsys, monkeypatch):
    """74: two readings of the fonts were tried once alone, and `churchkit go` could end on a raw error."""
    import typst

    assert looked.kit("design", "show", "card", capsys=capsys)[0] == 0 and looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)[0] == 0
    looked.flow("c", 'title = "C"\nexpects = ["title", "date"]\n[steps.slide]\ntool = "make-card"\n')
    record = looked.sermon(flow="c", passage="John 10:1-18", speaker="Ruth Okafor")
    real, checks = typst.Fonts, design(looked).checks
    fails = {"left": 1}

    def fonts(*args, **more):
        import sys

        if sys._getframe(1).f_code.co_filename.endswith(("checks.py", "commands.py")) and fails["left"]:
            fails["left"] -= 1
            raise Panic("The global thread pool has not been initialized")
        return real(*args, **more)

    monkeypatch.setattr(typst, "Fonts", fonts)
    assert checks.church_fonts([design(looked).KIT_FONTS])[1] and fails["left"] == 0  # once: it is tried again
    fails["left"] = 1000
    code, said = looked.kit("go", capsys=capsys)
    assert "stopped twice" in said and "plain version" not in said and not looked.records.get(looked.records.read(record["id"]), "picture"), said
    code, said = looked.kit("design", "fonts", capsys=capsys)
    assert code == 1 and "stopped twice" in said, said
    fails["left"] = 0
    code, said = looked.kit("go", capsys=capsys)
    assert code == 0 and "picture: saved" in said, said


# 0.8.3: a weekly card that keeps a feel and is not a copy ---------------------------------------------

BOTH = '''[colors]
bg = "#e8e4da"
text = "#070707"
muted = "#6b685f"
accent = "#7d6019"

[colors.dark]
bg = "#070707"
text = "#e8e4da"
muted = "#99958c"
accent = "#c9a24a"

[fonts]
display = "EB Garamond"
body = "Figtree"

[card]
way = "weekly"
picture = "weekly"
'''
BASE = '''#import "/kit.typ": *
#let ground = color("bg", on: "light")
#show: screen.with(fill: ground)
#if art != none { place(right + top, image(art, width: 700pt, height: 1080pt, fit: "cover")) }
#place(left + horizon, dx: 140pt, block(width: 950pt, {
  set text(font: font("body"), size: 44pt, fill: ink("muted", on: ground))
  if has(sermon.passage) { block(text(fill: ink("accent", on: ground), sermon.passage)) }
  fit(width: 950pt, height: 560pt, sizes: (150pt, 120pt, 96pt, 80pt, 66pt), s => text(size: s, font: font("display"), fill: ink("text", on: ground), sermon.title))
  if has(sermon.speaker) { block(sermon.speaker) }
}))
'''
WEEK = {"name": "w", "sermon": {"title": "The Vine", "passage": "John 15:1-8", "speaker": "Ruth Okafor", "date": "2026-03-15"}, "art": None}


@pytest.fixture
def based(church, capsys):
    """A church with a card made new each week, light and dark colours, and nothing in its collection."""
    church.write("design/design.toml", BOTH)
    church.write("design/language.md", "# How this church looks\n\n## Settled\n\nGaramond and gold.\n")
    church.tools.every.cache_clear()
    church.flow("c", CARD_FLOW)
    return church


def _card(church, day: str, title: str, change=None, art=None, capsys=None, yes=True):
    """One week, from its beginning to the yes."""
    record = church.sermon(f"{day}-{title.split()[-1].lower()}", flow="c", title=title, date=day, passage="John 15:1-8", speaker="Ruth Okafor")
    ID = record["id"]
    church.kit("do", ID, "slide", capsys=capsys)
    own = church.home / "work" / ID / "design" / "card" / "card.typ"
    own.write_text(BASE, encoding="utf-8")
    if change:
        own.write_text(change(own.read_text(encoding="utf-8")), encoding="utf-8")
    if art:
        assert church.kit("design", "picture", art, "--for", ID, "--is", "made", "--from", "a test", capsys=capsys)[0] == 0
    (church.home / "work" / ID / "slide" / "answer.md").write_text("Done.", encoding="utf-8")
    code, said = church.kit("do", ID, "slide", capsys=capsys)
    assert "picture: saved" in said, said
    if yes:
        church.kit("next", ID, capsys=capsys)
        code, said = church.kit("pass", ID, "look", "--by", "the pastor", "--note", f"Yes to {title}.", capsys=capsys)
        assert code == 0 and f"has joined the church's collection: design/collection/card/{ID}" in said, said
    return ID


def _dark(text: str) -> str:
    return text.replace('on: "light")', 'on: "dark")').replace("left + horizon, dx: 140pt", "left + top, dx: 140pt, dy: 160pt")


def test_a_dark_ground_is_drawn_in_the_churchs_own_dark_colours(based, tmp_path):
    """1: `design.colors.dark` could not be read, so a card turned dark was refused for contrast."""
    kit = design(based)
    dark = tmp_path / "dark.typ"
    dark.write_text(BASE.replace('on: "light")', 'on: "dark")') + '#assert(design.colors.dark.accent == "#c9a24a")\n', encoding="utf-8")
    made = kit.lock.make("card", WEEK, template=dark)
    assert not made.faults, made.faults
    colours = {w.text: "#%02x%02x%02x" % w.colour[:3] for w in kit.checks.read(made.drawn.pdf).words}
    assert colours["john"] == "#c9a24a" and colours["vine"] == "#e8e4da" and colours["ruth"] == "#99958c", colours
    assert made.drawn.pages[0].getpixel((5, 5)) == (7, 7, 7)
    # With the light set's gold on the dark ground it is what it was: refused.
    dark.write_text(BASE.replace('on: "light")', 'on: "dark")').replace('ink("accent", on: ground)', 'color("accent")'), encoding="utf-8")
    assert any("cannot be read surely" in f for f in kit.lock.make("card", WEEK, template=dark).faults)


@pytest.mark.parametrize("palette", PALETTES)
def test_the_starting_points_can_be_turned_dark_in_any_churchs_colours(church, palette, tmp_path):
    church.write("design/design.toml", "[colors]\n" + "".join(f'{k} = "{v}"\n' for k, v in PALETTES[palette].items()) + '\n[fonts]\ndisplay = "EB Garamond"\nbody = "Figtree"\n\n[card]\npicture = "none"\n')
    kit = design(church)
    for name in ("classic", "magazine", "side-panel"):
        text = (kit.engine.STARTS / name / "templates" / "card.typ").read_text(encoding="utf-8")
        light = next(line for line in text.splitlines() if line.startswith("#let ground = "))
        turned = tmp_path / f"{name}.typ"
        turned.write_text(text.replace(light, light.replace('")', '", on: "dark")')), encoding="utf-8")
        made = kit.lock.make("card", kit.engine.samples("card")["long"], template=turned)
        assert not made.faults, (name, made.faults)
        assert sum(made.drawn.pages[0].getpixel((1900, 1060))) < 3 * 128, name


def test_the_kits_dark_colours_are_the_websites_and_a_churchs_accent_is_never_the_kits_blue(church):
    import re

    css = (conftest.REPO / "tools" / "make-website" / "static" / "style.css").read_text(encoding="utf-8")
    block = css[css.index("@media (prefers-color-scheme: dark)"):]
    held = dict(re.findall(r"--([\w-]+):\s*(#[0-9a-f]{6});", block[:block.index("}")]))
    kit = design(church)
    assert kit.DARK == {k: held[k] for k in kit.DARK} and set(held) - set(kit.DARK) <= {"mark", "reading"}
    assert kit.look(said={"colors": {"accent": "#8a2f2f"}})["dark"]["accent"] == "#8a2f2f"
    assert kit.look(said={})["dark"]["accent"] == "#56b4f2"
    assert kit.look(said={"colors": {"bg": "#0b0b0c", "text": "#f3ead7"}})["dark"]["bg"] == "#0b0b0c"  # its page is dark already


def test_a_yes_from_before_hangs_on_the_dark_colours_only_where_the_template_asks_for_them(looked, capsys):
    lock = design(looked).lock
    template = looked.read("design/templates/card.typ")
    looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    before = lock.files("card")
    looked.write("design/design.toml", DESIGN + '\n[colors.dark]\naccent = "#ffcc00"\n')
    assert lock.files("card") == before and lock.holds("card") == (True, "")  # nothing it draws is dark
    looked.write("design/templates/card.typ", template.replace('fill: plain("accent")))', 'fill: color("accent", on: "dark")))'))
    held = lock.files("card")
    looked.write("design/design.toml", DESIGN + '\n[colors.dark]\naccent = "#00ccff"\n')
    assert lock.files("card")["design/design.toml"] != held["design/design.toml"]


def test_the_weeks_card_is_shown_beside_the_last_few_that_were_approved(based, capsys):
    """3 and 4: from the records, with no command to remember, and none that nobody said yes to."""
    first = _card(based, "2026-03-01", "The Vine", capsys=capsys)
    second = _card(based, "2026-03-08", "The Gate", _dark, capsys=capsys)
    unasked = _card(based, "2026-03-15", "The Door", capsys=capsys, yes=False)
    weeks = design(based).collection
    ID = _card(based, "2026-03-22", "The Shepherd", _dark, capsys=capsys, yes=False)
    assert [name for name, _ in weeks.last(based.records.read(ID))] == [second, first], unasked
    job = (based.home / "work" / ID / "slide" / "job.md").read_text(encoding="utf-8")
    folder = based.home / "work" / ID / "design" / "card"
    assert str(folder / "the-collection.png") in job and f"newest first ({second}, {first})" in job and "Whose design it is" in job and "the-last-few" not in job, job
    assert "Yes to The Gate." in job and (folder / "the-collection.png").is_file()
    said = based.kit("next", ID, capsys=capsys)[1]
    assert f"{(folder / 'beside-the-last-few.png').relative_to(based.home).as_posix()} has this week's card beside the last 2 that were approved" in said, said
    said = based.kit("design", "show", "card", "--week", ID, capsys=capsys)[1]
    assert "beside the last 2 that were approved" in said and (based.home / "work" / "design" / "card" / "week" / "beside" / f"{ID}.png").is_file(), said
    # An older sermon done late is put beside those before it, and not beside later ones.
    assert [name for name, _ in weeks.last({"id": "x", "date": "2026-03-05"})] == [first]


def test_how_many_cards_there_are_to_choose_from_is_said(based, capsys):
    """5."""
    based.write("design/design.toml", BOTH + "options = 2\n")
    record = based.sermon("2026-03-15-vine", flow="c", passage="John 15:1-8", speaker="Ruth Okafor")
    ID = record["id"]
    based.kit("do", ID, "slide", capsys=capsys)
    folder = based.home / "work" / ID / "design" / "card"
    answer = based.home / "work" / ID / "slide" / "answer.md"

    # The second was never begun: there is one card, and that is said.
    (folder / "card.typ").write_text(_dark(BASE), encoding="utf-8")
    answer.write_text("Done.", encoding="utf-8")
    based.kit("do", ID, "slide", capsys=capsys)
    said = based.kit("next", ID, capsys=capsys)[1]
    assert "chooses from 2 cards each week, and 1 was made" in said, said
    for option in ("1", "2"):
        based.kit("design", "picture", ART / "dark.jpg", "--for", ID, "--is", "made", "--from", "a test", "--option", option, capsys=capsys)
    # A second one drawn with no picture of its own is a card too: it was left out without a word.
    (folder / "art-2.jpg").unlink()
    (folder / "card-2.typ").write_text(BASE.replace("left + horizon", "left + bottom").replace("dx: 140pt", "dx: 140pt, dy: -140pt"), encoding="utf-8")
    based.kit("do", ID, "slide", "--again", capsys=capsys)
    answer.write_text("Done.", encoding="utf-8")
    based.kit("do", ID, "slide", capsys=capsys)
    said = based.kit("next", ID, capsys=capsys)[1]
    assert "2 cards were made to choose from" in said and "1 was made" not in said, said


def test_a_church_whose_card_is_made_by_a_tool_of_its_own_is_not_told_to_make_one_first(in_words, capsys):
    """85."""
    church, _ = in_words
    church.write("custom/tools/our-card/tool.toml", 'name = "our-card"\ntask = "make-a-slide"\nkind = "code"\ntitle = "Our card"\nabout = "Ours."\nbest = "Us."\n')
    church.write("custom/tools/our-card/tool.py", "def run(job):\n    return {}\n")
    church.flow("c", CARD_FLOW.replace("make-card", "custom-our-card"))
    church.tools.every.cache_clear()
    said = church.kit("design", "status", capsys=capsys)[1]
    assert "DO THIS FIRST" not in said and "make the card with custom-our-card" in said, said


@pytest.mark.parametrize("what, line, noted", [
    ("through the title", 'place(top + left, dx: 100pt, dy: 540pt, line(length: 900pt, stroke: 3pt + color("accent")))', True),
    ("a ring against the speaker", 'place(left + horizon, dx: -120pt, dy: 60pt, circle(radius: 300pt, stroke: 3pt + color("accent")))', True),
    ("clear of every word", 'place(top + left, dx: 140pt, dy: 100pt, line(length: 900pt, stroke: 3pt + color("accent")))', False),
    ("a frame round them all", 'place(top + left, dx: 40pt, dy: 40pt, rect(width: 1840pt, height: 1000pt, stroke: 3pt + color("accent")))', False),
    ("a wash behind them", 'place(top + left, rect(width: 100%, height: 100%, fill: gradient.linear(white, color("bg"))))', False),
])
def test_a_drawn_line_through_words_is_noted_and_refuses_nothing(based, tmp_path, what, line, noted):
    kit = design(based)
    path = tmp_path / "card.typ"
    path.write_text(BASE.replace("#place(left + horizon", f"#{line}\n#place(left + horizon", 1), encoding="utf-8")
    for art in (None, str(ART / "busy.jpg")):  # and what is in a picture is not taken for a line of the design
        made = kit.lock.make("card", {**WEEK, "art": art}, template=path)
        assert not made.faults, made.faults
        assert any("runs through" in n for n in made.notes) == noted, (what, made.notes)


def test_no_starting_point_draws_a_line_through_its_words(church):
    kit = design(church)
    for name, start in kit.commands.starts().items():
        for shown in kit.lock.show("card", {k: v for k, v in kit.engine.samples("card").items() if k in ("plain", "long", "bare")}, template=start["folder"] / "templates" / "card.typ"):
            assert not any("runs through" in n or "nearly touch" in n for n in shown.notes), (name, shown.name, shown.notes)


@pytest.mark.parametrize("title, room, noted", [("Joy", 66, True), ("Joy", 110, False), ("Grace", 66, False)])
def test_two_lines_that_nearly_touch_are_noted(based, tmp_path, title, room, noted):
    """The tail of the y in a title stood on the passage under it, and nothing was said."""
    kit = design(based)
    path = tmp_path / "card.typ"
    path.write_text(f'''#import "/kit.typ": *
#show: screen.with(fill: color("bg"))
#place(left + top, dx: 140pt, dy: 300pt, block(width: 1500pt, {{
  set block(spacing: {room}pt)
  block(text(size: 200pt, font: font("display"), fill: ink("text"), sermon.title))
  block(text(size: 60pt, font: font("display"), style: "italic", fill: ink("text"), sermon.passage))
  block(above: 60pt, text(size: 40pt, font: font("body"), fill: ink("text"), sermon.speaker))
}}))
''', encoding="utf-8")
    made = kit.lock.make("card", {**WEEK, "sermon": {**WEEK["sermon"], "title": title}}, template=path)
    assert any("nearly touch" in n for n in made.notes) == noted and not made.faults, (made.notes, made.faults)


# The collection -------------------------------------------------------------------------------------


def held(church, item="card") -> list[str]:
    return [m["name"] for m in design(church).collection.members(item)]


def test_an_approved_card_joins_the_collection_with_all_that_draws_it(based, capsys):
    ID = _card(based, "2026-03-01", "The Vine", art=ART / "dark.jpg", capsys=capsys)
    folder = based.home / "design" / "collection" / "card" / ID
    said = json.loads((folder / "about.json").read_text(encoding="utf-8"))
    assert (folder / "card.typ").read_text(encoding="utf-8") == BASE and (folder / "art.jpg").is_file() and Image.open(folder / "card.jpg").size == (1920, 1080)
    assert said["sermon"]["title"] == "The Vine" and said["by"] == "the pastor" and said["said"] == "Yes to The Vine." and said["picture_from"].startswith("From: made for this sermon: a test. Licence:")
    assert said["fonts"]["display"] == "EB Garamond" and said["colors"]["dark"]["accent"] == "#c9a24a" and said["layout"]["dark"] is False
    # What was looked at is what joined, and not what the week's file became since; nothing of it is locked.
    assert not (based.home / "design" / "approved").exists() and "approve" not in based.kit("design", "status", capsys=capsys)[1]
    code, said = based.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    assert code != 0 and "made new each week, so there is no one design to approve" in said, said
    # The next week may begin from it, or from nothing; and it says which.
    record = based.sermon("2026-03-08-gate", flow="c", title="The Gate", date="2026-03-08", passage="John 10:7", speaker="Ruth Okafor")
    code, said = based.kit("design", "week", "card", record["id"], "--from", ID, capsys=capsys)
    assert code == 0 and f"begun from {ID}" in said and (based.home / "work" / record["id"] / "design" / "card" / "card.typ").read_text(encoding="utf-8") == BASE, said
    code, said = based.kit("design", "week", "card", record["id"], "--from", "blank", capsys=capsys)
    assert code != 0 and "left as it is" in said, said
    assert based.kit("design", "week", "card", record["id"], "--from", "blank", "--again", capsys=capsys)[0] == 0
    code, said = based.kit("design", "show", "card", "--week", record["id"], capsys=capsys)
    assert code == 0 and "No faults" in said and "over again" not in said, said


def test_a_card_that_nobody_said_yes_to_does_not_join_and_options_only_when_asked(based, capsys):
    based.write("design/design.toml", BOTH + "options = 2\n")
    record = based.sermon("2026-03-15-vine", flow="c", title="The Vine", passage="John 15:1-8", speaker="Ruth Okafor")
    ID = record["id"]
    folder = based.home / "work" / ID / "design" / "card"
    based.kit("do", ID, "slide", capsys=capsys)
    (folder / "card.typ").write_text(BASE, encoding="utf-8")
    (folder / "card-2.typ").write_text(_dark(BASE), encoding="utf-8")
    (based.home / "work" / ID / "slide" / "answer.md").write_text("Done.", encoding="utf-8")
    based.kit("do", ID, "slide", capsys=capsys)
    assert held(based) == []
    # What is changed after it was looked at is not what the yes was to.
    (folder / "card.typ").write_text("broken", encoding="utf-8")
    based.kit("next", ID, capsys=capsys)
    based.kit("pass", ID, "look", "--by", "the pastor", capsys=capsys)
    assert held(based) == [ID] and "broken" not in based.read(f"design/collection/card/{ID}/card.typ")
    assert based.kit("design", "keep", ID, "--option", "2", capsys=capsys)[0] != 0  # whose yes?
    code, said = based.kit("design", "keep", ID, "--option", "2", "--by", "the pastor", "--note", "This one too.", capsys=capsys)
    assert code == 0 and set(held(based)) == {ID, f"{ID}-option-2"}, said
    # Out of it by one command, and nothing is lost.
    code, said = based.kit("design", "drop", f"collection/card/{ID}-option-2", capsys=capsys)
    assert code == 0 and held(based) == [ID] and list((based.home / "design" / "dropped").rglob("card.typ")), said


def test_nothing_says_that_a_card_is_like_another(based, capsys):
    """101: a church with one design that stays heard every week that its card was another over again."""
    based.write("design/design.toml", BOTH + "options = 2\n")
    first = _card(based, "2026-03-01", "The Vine", art=ART / "dark.jpg", capsys=capsys)
    ID = based.sermon("2026-03-08-gate", flow="c", title="The Gate", passage="John 15:1-8", speaker="Ruth Okafor", date="2026-03-08")["id"]
    based.kit("do", ID, "slide", capsys=capsys)
    folder = based.home / "work" / ID / "design" / "card"
    for option in ("1", "2"):
        based.kit("design", "week", "card", ID, "--from", first, "--option", option, capsys=capsys)
        based.kit("design", "picture", ART / "dark.jpg", "--for", ID, "--is", "made", "--from", "a test", "--option", option, capsys=capsys)
    said = based.kit("design", "show", "card", "--week", ID, capsys=capsys)[1]
    (based.home / "work" / ID / "slide" / "answer.md").write_text("Done.", encoding="utf-8")
    said += based.kit("do", ID, "slide", capsys=capsys)[1] + based.kit("next", ID, capsys=capsys)[1] + based.kit("design", "show", "card", capsys=capsys)[1]
    assert "2 cards were made to choose from" in said and (folder / "beside-the-last-few.png").is_file(), said
    for word in ("over again", "the same picture", "arrangement", "one card twice", "one like it"):
        assert word not in said, (word, said)


def test_the_first_talk_ends_in_sketches_and_the_ones_the_church_likes_are_its_first_members(in_words, capsys):
    church, record = in_words
    said = church.kit("design", "status", capsys=capsys)[1]
    assert "DO THIS FIRST" in said and "no card in its collection yet" in said and "empty yet" in said, said
    church.kit("do", record["id"], "slide", capsys=capsys)
    job = (church.home / "work" / record["id"] / "slide" / "job.md").read_text(encoding="utf-8")
    assert "Do this first" in job and "The collection is empty" in job, job
    for name, start in (("arch", "classic"), ("field", "blank")):
        assert church.kit("design", "sketch", name, "--from", start, capsys=capsys)[0] == 0
        code, said = church.kit("design", "show", "card", "--sketch", name, capsys=capsys)
        assert code == 0 and "sketch.png" in said and "FAULT" not in said, said
    assert church.kit("design", "keep", "--sketch", "arch", capsys=capsys)[0] != 0
    code, said = church.kit("design", "keep", "--sketch", "arch", "--by", "the pastor", "--note", "Like a hymn book.", capsys=capsys)
    assert code == 0 and held(church) == ["arch"], said
    said = church.kit("design", "status", capsys=capsys)[1]
    assert "DO THIS FIRST" not in said and "1 in it, the newest arch" in said, said
    said = church.kit("design", "show", "card", capsys=capsys)[1]
    assert "arch: a sketch, for no sermon: the pastor liked it, " in said and "Like a hymn book." in said and (church.home / "work" / "design" / "collection-card.png").is_file(), said
    assert "Make its first ones" not in church.kit("check", capsys=capsys)[1]


@pytest.mark.parametrize("approved", [True, False], ids=["with a yes", "with none"])
def test_what_a_church_had_before_is_its_first_members_and_nothing_is_lost(based, capsys, approved):
    based.write("church.toml", based.read("church.toml").replace("schema = 2", "schema = 3"))
    based.write("design/templates/card.typ", BASE)
    based.sermon("2026-02-01-joy", title="Joy", date="2026-02-01")
    (based.home / "design" / "examples").mkdir()
    for name in ("example-2026-02-01-joy", "an-old-one"):
        Image.new("RGB", (64, 36), "#123").save(based.home / "design" / "examples" / f"{name}.png")
    kept = (based.home / "design" / "examples" / "an-old-one.png").read_bytes()
    if approved:
        based.write("design/approved/card.json", '{"item": "card", "by": "the pastor", "on": "2026-12-25", "note": "Consistent feel, not a copy."}')
    assert "from before there was a collection" in based.kit("check", capsys=capsys)[1]
    code, said = based.kit("migrate", "--dry-run", capsys=capsys)
    assert "would: design/templates/card.typ" in said and held(based) == [], said
    code, said = based.kit("migrate", capsys=capsys)
    assert code == 0 and set(held(based)) == {"2026-02-01-joy", "an-old-one", "first-card"}, said
    assert "Moving from 0.7" not in said, said
    folder = based.home / "design" / "collection" / "card"
    about = {name: json.loads((folder / name / "about.json").read_text(encoding="utf-8")) for name in held(based)}
    assert about["2026-02-01-joy"]["sermon"]["title"] == "Joy" and (folder / "an-old-one" / "card.png").read_bytes() == kept
    assert (folder / "first-card" / "card.typ").read_text(encoding="utf-8") == BASE and (about["first-card"].get("by") == "the pastor") == approved == (folder / "first-card" / "approved.json").is_file()
    assert not any((based.home / "design" / old).exists() for old in ("examples", "approved", "templates/card.typ"))
    assert "Nothing to move" in based.kit("migrate", capsys=capsys)[1] and "before there was a collection" not in based.kit("check", capsys=capsys)[1]
    said = based.kit("design", "show", "card", capsys=capsys)[1]  # the one with no picture yet is drawn
    assert (folder / "first-card" / "card.jpg").is_file() and said.count("; a picture alone") == 2, said
    assert "first-card: taken in from before 0.8.3, the design that weeks were begun from: " + ("the pastor said yes to it on 2026-12-25" if approved else "nobody has said yes to it") in said, said
    assert "an-old-one: taken in from before 0.8.3, a card that was kept as an example" in said, said


def test_what_code_fills_keeps_its_design_its_yes_and_its_lock(looked, capsys):
    """7. And one step of a flow that code fills is enough for that."""
    looked.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    looked.kit("migrate", capsys=capsys)
    assert (looked.home / "design" / "approved" / "card.json").is_file() and held(looked) == []
    looked.flow("old", CARD_FLOW.replace('tool = "make-card"', 'tool = "make-card"\nwith = { way = "template" }'))
    looked.write("design/design.toml", DESIGN.replace('way = "template"', 'way = "weekly"'))
    looked.kit("migrate", capsys=capsys)
    assert (looked.home / "design" / "approved" / "card.json").is_file() and held(looked) == []


def test_a_church_goes_over_to_one_design_from_its_collection_and_back(based, capsys):
    ID = _card(based, "2026-03-01", "The Vine", capsys=capsys)
    said = based.kit("design", "way", "card", "template", capsys=capsys)[1]
    assert "design start card --from WHAT" in said and "is then locked" in said, said
    based.write("design/design.toml", based.read("design/design.toml").replace('picture = "weekly"', 'picture = "none"'))
    code, said = based.kit("design", "start", "card", "--from", ID, capsys=capsys)
    assert code == 0 and based.read("design/templates/card.typ") == BASE and "wants a yes" in said, said
    assert based.kit("design", "show", "card", capsys=capsys)[0] == 0
    code, said = based.kit("design", "approve", "card", "--by", "the pastor", capsys=capsys)
    assert code == 0 and "It is used from now on" in said, said
    based.kit("design", "way", "card", "weekly", capsys=capsys)
    assert "first-card" in held(based) and ID in held(based)


def test_a_large_collection_is_still_seen_at_a_glance(based):
    """The newest few, and one of each clearly different arrangement."""
    kit = design(based)
    left, right, low = [0.07, 0.3, 0.5, 0.6], [0.5, 0.3, 0.93, 0.6], [0.07, 0.75, 0.8, 0.9]
    for n in range(60):
        where = low if n == 3 else right if n in (10, 11, 12) else left
        based.write(f"design/collection/card/2026-{n // 28 + 1:02d}-{n % 28 + 1:02d}-x/about.json", json.dumps({"on": f"2026-{n // 28 + 1:02d}-{n % 28 + 1:02d}", "layout": {"title": where, "dark": n == 20}}))
    names = [m["on"] for m in kit.collection.chosen_for_a_sheet("card")]
    assert len(kit.collection.members("card")) == 60 and names[:6] == [m["on"] for m in kit.collection.members("card")[:6]]
    assert names[6:] == ["2026-01-21", "2026-01-13", "2026-01-04"], names


def test_a_yes_given_on_a_machine_without_the_weeks_files_is_still_kept(based, capsys):
    ID = _card(based, "2026-03-01", "The Vine", capsys=capsys, yes=False)
    import shutil

    shutil.rmtree(based.home / "work" / ID)
    code, said = based.kit("pass", ID, "look", "--by", "the pastor", "--seen", capsys=capsys)
    assert code == 0 and "what drew it is not on this machine" in said and held(based) == [ID], said


def test_a_yes_is_recorded_whatever_is_wrong_with_the_design_folder(based, capsys):
    ID = _card(based, "2026-03-01", "The Vine", capsys=capsys, yes=False)
    based.kit("next", ID, capsys=capsys)
    based.write("design/design.toml", "[colors\n")
    code, said = based.kit("pass", ID, "look", "--by", "the pastor", "--seen", capsys=capsys)
    assert "the yes is recorded" in said and "look: passed" in said, said
    based.write("design/design.toml", BOTH)
    assert based.kit("design", "keep", ID, "--by", "the pastor", capsys=capsys)[0] == 0 and held(based) == [ID]


@pytest.mark.parametrize("item, step, start", [("slides", "slides", "modern"), ("bulletin", "bulletin", "classic")])
def test_slides_and_a_bulletin_made_new_each_week_have_a_collection_too(church, capsys, item, step, start):
    church.write("design/design.toml", DESIGN + f'\n[{item}]\nway = "weekly"\n')
    service(church, capsys)
    short = SERVICE.partition("/")[2]
    assert church.kit("design", "approve", item, "--by", "the elder", capsys=capsys)[0] != 0
    code, said = church.kit("do", SERVICE, step, capsys=capsys)
    assert "--from WHAT" in said + "".join(p.read_text(encoding="utf-8") for p in (church.home / "work").rglob("job.md")), said
    code, said = church.kit("design", "week", item, short, "--from", start, capsys=capsys)
    assert code == 0, said
    code, said = church.kit("design", "show", item, "--week", short, capsys=capsys)
    assert code == 0 and "No faults" in said, said
    folder = next((church.home / "work").rglob(f"{step}/job.md")).parent
    (folder / "answer.md").write_text("Done.", encoding="utf-8")
    code, said = church.kit("do", SERVICE, step, capsys=capsys)
    assert code == 0, said
    other = "bulletin" if item == "slides" else "slides"
    church.kit("go", capsys=capsys)
    church.kit("next", capsys=capsys)
    code, said = church.kit("pass", SERVICE, "approve", "--by", "the elder", "--note", "Good.", capsys=capsys)
    assert code == 0 and "joined the church's collection" in said and len(held(church, item)) == 1 and held(church, other) == [], said
    code, said = church.kit("design", "show", item, capsys=capsys)
    assert code == 0 and "the elder said yes to it on" in said, said
    name = held(church, item)[0]
    code, said = church.kit("design", "week", item, short, "--from", name, "--again", capsys=capsys)
    assert code == 0 and f"begun from {name}" in said, said


# What the review of 0.8.3 found -----------------------------------------------------------------------


def _two(church, capsys):
    """A week with two cards to choose from: the first light, the second dark."""
    church.write("design/design.toml", BOTH + "options = 2\n")
    ID = church.sermon("2026-03-15-vine", flow="c", title="The Vine", passage="John 15:1-8", speaker="Ruth Okafor", date="2026-03-15")["id"]
    church.kit("do", ID, "slide", capsys=capsys)
    folder = church.home / "work" / ID / "design" / "card"
    (folder / "card.typ").write_text(BASE, encoding="utf-8")
    (folder / "card-2.typ").write_text(_dark(BASE), encoding="utf-8")
    (church.home / "work" / ID / "slide" / "answer.md").write_text("Done.", encoding="utf-8")
    church.kit("do", ID, "slide", capsys=capsys)
    church.kit("next", ID, capsys=capsys)
    return ID


def _yes(church, capsys, ID, step="look"):
    church.kit("next", ID, capsys=capsys)
    code, said = church.kit("pass", ID, step, "--by", "the pastor", "--note", "This one.", "--seen", capsys=capsys)
    assert code == 0, said
    return said


@pytest.mark.parametrize("sent", ["as it is", "smaller, by email"])
def test_the_option_the_person_chose_is_the_one_that_joins(based, capsys, tmp_path, sent):
    """86: the first joined, with the person's yes and words on it."""
    ID = _two(based, capsys)
    path = based.home / "work" / ID / "slide" / "option-2.png"
    if sent != "as it is":
        path = tmp_path / "from-the-email.jpg"
        Image.open(based.home / "work" / ID / "slide" / "option-2.png").save(path, quality=80)
    assert based.kit("set", ID, "picture", path, capsys=capsys)[0] == 0
    _yes(based, capsys, ID)
    (one,) = design(based).collection.members("card")
    assert one["name"] == ID and one["option"] == 2 and one["layout"]["dark"] and one["said"] == "This one.", one
    assert (one["folder"] / "card.typ").read_text(encoding="utf-8") == _dark(BASE)
    # The other joins only when somebody asks, and is not said to be the sermon's.
    code, said = based.kit("design", "keep", ID, "--option", "1", "--by", "the pastor", capsys=capsys)
    assert code == 0 and set(held(based)) == {ID, f"{ID}-option-1"}, said
    said = based.kit("design", "show", "card", capsys=capsys)[1]
    assert f"{ID}-option-1: a card made for {ID} and not used: the pastor liked it" in said and f"{ID}: the card for {ID}: the pastor said yes to it" in said, said


def test_a_picture_of_the_persons_own_joins_alone(based, capsys, tmp_path):
    """86, the same: their yes was to their own picture, and to none of the agent's cards."""
    ID = _two(based, capsys)
    Image.new("RGB", (1920, 1080), "#aa2211").save(tmp_path / "ours.png")
    based.kit("set", ID, "picture", tmp_path / "ours.png", capsys=capsys)
    said = _yes(based, capsys, ID)
    (one,) = design(based).collection.members("card")
    assert "it is none of the cards that were made for this week" in said and design(based).collection.source_of(one, "card") is None, said
    red = Image.open(design(based).collection.picture_of(one, "card")).convert("RGB").getpixel((900, 500))
    assert red[0] > 150 and red[1] < 60


def test_a_card_with_a_small_change_of_the_persons_own_is_not_taken_for_the_agents(based, capsys, tmp_path):
    from PIL import ImageDraw

    ID = _two(based, capsys)
    card = Image.open(based.home / "work" / ID / "slide" / "card.png").convert("RGB")
    ImageDraw.Draw(card).rectangle((1500, 900, 1640, 940), fill="#aa2211")
    card.save(tmp_path / "changed.png")
    based.kit("set", ID, "picture", tmp_path / "changed.png", capsys=capsys)
    _yes(based, capsys, ID)
    (one,) = design(based).collection.members("card")
    assert design(based).collection.source_of(one, "card") is None


CUT_FLOW = CARD_FLOW.replace("[steps.look]", '[steps.trim]\npause = "Is the cut right?"\nafter = ["slide"]\n[steps.look]').replace('pause = "Look at the card."\nafter = ["slide"]', 'pause = "Look at the card."\nafter = ["trim"]')


def test_a_yes_to_the_cut_is_no_yes_to_the_card(based, capsys):
    """92."""
    based.flow("c", CUT_FLOW)
    ID = _two(based, capsys)
    assert "has joined" not in _yes(based, capsys, ID, "trim") and held(based) == []
    # And the sermon after it does not see that card among the approved ones.
    assert design(based).collection.last({"id": "x", "date": "2026-04-01"}) == []
    assert "has joined the church's collection" in _yes(based, capsys, ID) and held(based) == [ID]
    # Where no pause speaks of the card, it is the first one after it.
    flow = based.flow("d", CUT_FLOW.replace("Look at the card.", "All well?"))
    assert design(based).collection.pause_for(flow, "slide", "card") == "trim"


@pytest.mark.parametrize("finished", [False, True], ids=["under way", "the flow finished"])
def test_a_card_made_again_takes_the_place_of_the_first_at_its_own_yes(based, capsys, finished):
    """92: it joined as a second member, and the first stayed."""
    if not finished:
        based.flow("c", CARD_FLOW + '[steps.last]\npause = "Is it all out?"\nafter = ["look"]\n')
    ID = _card(based, "2026-03-01", "The Vine", capsys=capsys)
    based.kit("do", ID, "slide", "--again", capsys=capsys)
    (based.home / "work" / ID / "design" / "card" / "card.typ").write_text(_dark(BASE), encoding="utf-8")
    (based.home / "work" / ID / "slide" / "answer.md").write_text("Done.", encoding="utf-8")
    based.kit("do", ID, "slide", capsys=capsys)
    (one,) = design(based).collection.members("card")
    assert one["name"] == ID and not one["layout"]["dark"]  # until the new one has its yes
    if finished:  # no pause asks again
        assert based.kit("design", "keep", ID, "--by", "the pastor", capsys=capsys)[0] == 0
    else:
        assert "it takes the place of the one this week had before, which is kept in design/dropped/" in _yes(based, capsys, ID)
        assert "joined" not in _yes(based, capsys, ID, "last")
    (one,) = design(based).collection.members("card")
    assert one["name"] == ID and one["layout"]["dark"] and one["kind"] == "approved"
    assert [p.read_text(encoding="utf-8") for p in (based.home / "design" / "dropped").rglob("card.typ")] == [BASE]


def test_the_job_says_nothing_of_how_a_card_should_look_and_says_what_each_member_is(based, capsys):
    """89 and 93."""
    based.write("design/templates/card.typ", BASE)
    based.kit("migrate", capsys=capsys)
    first = _card(based, "2026-03-01", "The Vine", _dark, capsys=capsys)
    ID = _card(based, "2026-03-08", "The Gate", _dark, capsys=capsys, yes=False)
    job = " ".join((based.home / "work" / ID / "slide" / "job.md").read_text(encoding="utf-8").split())
    assert "yours to make, with the church" in job and "Garamond and gold." in job, job
    for word in ("vary", "Vary", "same church", "another week", "from something else", "Bring it in with"):  # what a church wants of its cards is not the kit's to say
        assert word not in job, word
    assert "The art is yours to make" in job and "is brought in with" in job and "$" not in job.replace("$ref", ""), job
    assert "- first-card: taken in from before 0.8.3, the design that weeks were begun from: nobody has said yes to it" in job and f"- {first}: the card for {first}: the pastor said yes to it on" in job, job
    assert "Every card a person said yes to" not in job


@pytest.mark.parametrize("how, why", [("cut", "card.jpg is not a picture that can be opened"), ("sermon", "`sermon` in its about.json is not a record of a sermon"),
                                      ("layout", "`layout` in its about.json"), ("by", "`by` in its about.json is not a text"), ("list", "its about.json is not a record of a member"),
                                      ("empty", "it has no about.json")])
def test_a_member_that_cannot_be_used_is_passed_over_and_named(based, capsys, how, why):
    """87: one bad file ended the job, and `design show`, `design status` and `churchkit check`, in a raw error."""
    bad, good = _card(based, "2026-03-01", "The Vine", capsys=capsys), _card(based, "2026-03-08", "The Gate", _dark, capsys=capsys)
    folder = based.home / "design" / "collection" / "card" / bad
    about = json.loads((folder / "about.json").read_text(encoding="utf-8"))
    if how == "cut":
        (folder / "card.jpg").write_bytes((folder / "card.jpg").read_bytes()[:900])
    elif how == "empty":
        (folder / "about.json").unlink()
    else:
        (folder / "about.json").write_text(json.dumps([] if how == "list" else {**about, how: ["the pastor"] if how == "by" else "The Vine"}), encoding="utf-8")
    ID = based.sermon("2026-03-22-door", flow="c", title="The Door", date="2026-03-22", passage="John 10:9", speaker="Ruth Okafor")["id"]
    for command in (("do", ID, "slide"), ("design", "show", "card"), ("design", "status"), ("check",)):
        code, said = based.kit(*command, capsys=capsys)
        assert f"design/collection/card/{bad} is passed over in the collection: {why}" in said, (command, said)
        assert command[0] == "do" or code == 0, (command, said)
    assert held(based) == [good] and why in (based.home / "work" / ID / "slide" / "job.md").read_text(encoding="utf-8")
    assert based.kit("design", "drop", f"collection/card/{bad}", capsys=capsys)[0] == 0 and "passed over" not in based.kit("check", capsys=capsys)[1]


@pytest.mark.parametrize("ground", ["light", "dark"])
@pytest.mark.parametrize("palette", PALETTES)
def test_the_blank_file_passes_the_kits_own_checks(church, palette, ground, tmp_path):
    """90: it was refused as soon as it had a dark picture."""
    church.write("design/design.toml", "[colors]\n" + "".join(f'{k} = "{v}"\n' for k, v in PALETTES[palette].items()) + '\n[fonts]\ndisplay = "EB Garamond"\nbody = "Figtree"\n')
    kit = design(church)
    text = (kit.engine.BLANK / "card.typ").read_text(encoding="utf-8")
    assert 'on: "light")' in text
    path = tmp_path / "card.typ"
    path.write_text(text.replace('on: "light")', f'on: "{ground}")'), encoding="utf-8")
    weeks = dict(kit.engine.samples("card"))
    weeks |= {name: {**weeks["plain"], "name": name, "art": str(ART / f"{name}.jpg")} for name in ("dark", "bright", "busy", "black", "white")}
    for shown in kit.lock.show("card", weeks, template=path):
        assert not shown.faults, (shown.name, shown.faults)
        assert not any("runs through" in n or "nearly touch" in n for n in shown.notes), (shown.name, shown.notes)


@pytest.mark.parametrize("name", ["plain", "classic", "modern", "magazine", "side-panel", "three-fold"])
def test_no_starting_point_is_noted_with_a_title_that_has_a_tail(church, name):
    """91: Classic drew its line through the y of "Joy". Its slides are looked at too."""
    import copy

    kit = design(church)
    folder = kit.commands.starts()[name]["folder"]
    look = kit.look(said=kit.commands._toml(folder / "design.toml"))
    where = lambda page: f"page {page + 1}"
    for title in ("Joy", "Hope", "Every Good and Perfect Gift"):
        for art in (None, str(ART / "dark.jpg")):
            week = {**WEEK, "art": art, "sermon": {**WEEK["sermon"], "title": title, "passage": "Philippians 4:4-7", "series": "Living by Hope"}}
            drawn = kit.engine.draw("card", week, template=folder / "templates" / "card.typ", look=look)
            assert kit.checks.by_eye(drawn, kit.checks.read(drawn.pdf).words, where) == [], (title, art)
    week = copy.deepcopy(kit.engine.samples("slides")["full"])
    for line in week["service"]["lines"]:
        if line.get("title"):
            line["title"] = "Joy"
    drawn = kit.engine.draw("slides", week, template=folder / "templates" / "slides.typ", look=look, shapes=True)
    assert drawn.shapes and kit.checks.by_eye(drawn, kit.checks.read(drawn.pdf).words, where) == []


# 0.8.4: the card is the agent's to make ------------------------------------------------------------------


def _changed(church, tmp_path, was: str, now: str, wide: int = 1920):
    """The light card of `_two` with a letter or a digit of it put right by a person, as it is sent back."""
    path = tmp_path / "changed.typ"
    path.write_text(BASE.replace("sermon.passage)) }", f'sermon.passage.replace("{was}", "{now}"))) }}').replace("block(sermon.speaker)", f'block(sermon.speaker.replace("{was}", "{now}"))'), encoding="utf-8")
    page = design(church).engine.draw("card", WEEK, template=path).pages[0]
    page.resize((wide, wide * 9 // 16), Image.LANCZOS).save(tmp_path / "sent.jpg", quality=80)
    return tmp_path / "sent.jpg"


def test_a_card_with_one_letter_changed_is_not_the_agents(based, capsys, tmp_path):
    """94: it joined with the source that has the old one."""
    record = based.records.read(_two(based, capsys))
    chosen = design(based).collection.chosen_option
    for was, now in (("15:1-8", "15:1-9"), ("15:1-8", "15:1-3"), ("Okafor", "Okafer"), ("Ruth", "Rutb")):
        for wide in (1920, 1024):
            assert chosen(record, _changed(based, tmp_path, was, now, wide)) == 0, (was, now, wide)
    for wide in (1920, 1280, 1024):  # and the same card sent back is still known
        assert chosen(record, _changed(based, tmp_path, "x", "x", wide)) == 1, wide


def test_of_two_that_look_the_same_a_copy_is_neither_and_the_file_itself_is_the_right_one(based, capsys, tmp_path):
    """96."""
    based.write("design/design.toml", BOTH + "options = 2\n")
    ID = based.sermon("2026-03-15-vine", flow="c", title="The Vine", passage="John 15:1-8", speaker="Ruth Okafor", date="2026-03-15")["id"]
    based.kit("do", ID, "slide", capsys=capsys)
    folder = based.home / "work" / ID / "design" / "card"
    for name, colour in (("card.typ", "#e8e4da"), ("card-2.typ", "#e7e3d9")):
        (folder / name).write_text(BASE.replace('color("bg", on: "light")', f'rgb("{colour}")'), encoding="utf-8")
    (based.home / "work" / ID / "slide" / "answer.md").write_text("Done.", encoding="utf-8")
    based.kit("do", ID, "slide", capsys=capsys)
    second, chosen = based.home / "work" / ID / "slide" / "option-2.png", design(based).collection.chosen_option
    Image.open(second).resize((1280, 720)).save(tmp_path / "sent.jpg", quality=60)
    assert chosen(based.records.read(ID), tmp_path / "sent.jpg") == 0
    based.kit("set", ID, "picture", second, capsys=capsys)
    record = based.records.read(ID)
    assert chosen(record, based.home / "data" / record["picture"]["file"]) == 2


LOW = BASE.replace("left + horizon, dx: 140pt", "left + bottom, dx: 700pt, dy: -140pt")


def _handed_in(church, capsys, ID):
    """The week's cards as they are now, handed in afresh."""
    church.kit("do", ID, "slide", "--again", capsys=capsys)
    (church.home / "work" / ID / "slide" / "answer.md").write_text("Done.", encoding="utf-8")
    said = church.kit("do", ID, "slide", capsys=capsys)[1]
    assert "picture: saved" in said, said


def _sent(church, capsys, ID, picture) -> str:
    church.kit("set", ID, "picture", picture, capsys=capsys)
    return church.kit("pass", ID, "look", "--by", "the pastor", capsys=capsys)[1]


def test_an_option_made_after_the_question_and_kept_is_asked_about(based, capsys, tmp_path):
    """98: `design keep` put it among the week's cards, and it passed on a yes to the others."""
    ID = _two(based, capsys)
    path = based.home / "work" / ID / "design" / "card" / "card-3.typ"
    path.write_text(LOW, encoding="utf-8")
    assert based.kit("design", "keep", ID, "--option", "3", "--by", "a deacon", capsys=capsys)[0] == 0
    design(based).engine.draw("card", WEEK, template=path).pages[0].save(tmp_path / "third.png")
    assert "not passed" in _sent(based, capsys, ID, tmp_path / "third.png")
    assert not any(m["kind"] == "approved" for m in design(based).collection.members("card"))
    assert "passed" in _sent(based, capsys, ID, based.home / "work" / ID / "slide" / "option-2.png")  # and one that was offered still is the answer
    assert next(m for m in design(based).collection.members("card") if m["kind"] == "approved")["option"] == 2


@pytest.mark.parametrize("was, now", [("Price", "Prico"), ("Clark", "Clerk"), ("Jos\u00e9", "Jose")])
def test_an_option_with_a_small_letter_changed_is_asked_about(based, capsys, tmp_path, was, now):
    """99: in small type it looked like the option that was offered, and passed."""
    small = BASE.replace("size: 44pt", "size: 36pt")
    ID = based.sermon("2026-03-15-vine", flow="c", title="The Vine", passage="John 15:1-8", speaker=f"Chris {was}", date="2026-03-15")["id"]
    based.write("design/design.toml", BOTH + "options = 2\n")
    based.kit("do", ID, "slide", capsys=capsys)
    folder = based.home / "work" / ID / "design" / "card"
    (folder / "card.typ").write_text(small, encoding="utf-8")
    (folder / "card-2.typ").write_text(_dark(small), encoding="utf-8")
    (based.home / "work" / ID / "slide" / "answer.md").write_text("Done.", encoding="utf-8")
    based.kit("do", ID, "slide", capsys=capsys)
    based.kit("next", ID, capsys=capsys)
    week = {**WEEK, "sermon": {**WEEK["sermon"], "speaker": f"Chris {now}"}}
    design(based).engine.draw("card", week, template=folder / "card-2.typ").pages[0].save(tmp_path / "changed.png")
    assert "not passed" in _sent(based, capsys, ID, tmp_path / "changed.png")


def test_a_question_is_put_anew_when_another_card_is_there_to_choose(based, capsys):
    """100: a new second option was shown and chosen, and refused, since the first had stayed the same."""
    ID = _two(based, capsys)
    assert "asked afresh" not in based.kit("next", ID, capsys=capsys)[1]
    (based.home / "work" / ID / "design" / "card" / "card-2.typ").write_text(LOW, encoding="utf-8")
    _handed_in(based, capsys, ID)
    assert "The cards to choose from are not the ones the question was put with, so it must be asked afresh" in based.kit("next", ID, capsys=capsys)[1]
    assert "asked afresh" not in based.kit("next", ID, capsys=capsys)[1]
    assert "not passed" not in _sent(based, capsys, ID, based.home / "work" / ID / "slide" / "option-2.png")
    (one,) = design(based).collection.members("card")
    assert one["option"] == 2 and (one["folder"] / "card.typ").read_text(encoding="utf-8") == LOW


def test_a_question_an_older_kit_put_does_not_take_a_card_for_offered(based, capsys):
    ID = _two(based, capsys)
    path = based.home / "data" / "progress" / "sermon" / f"{ID}.json"
    held = json.loads(path.read_text(encoding="utf-8"))
    assert held["flows"]["c"]["look"].pop("offered")
    path.write_text(json.dumps(held), encoding="utf-8")
    option = based.home / "work" / ID / "slide" / "option-2.png"
    assert "not passed" in _sent(based, capsys, ID, option)
    based.kit("next", ID, capsys=capsys)
    assert "not passed" not in _sent(based, capsys, ID, option)


@pytest.mark.parametrize("option", [1, 2])
def test_a_finished_picture_of_the_churchs_script_goes_to_the_yes_and_joins(based, capsys, tmp_path, option):
    """105: it was refused, since its words could not be read."""
    based.write("design/design.toml", BOTH + "options = 2\n")
    ID = based.sermon("2026-03-15-vine", flow="c", title="The Vine", passage="John 15:1-8", speaker="Ruth Okafor", date="2026-03-15")["id"]
    job = based.kit("do", ID, "slide", capsys=capsys) and (based.home / "work" / ID / "slide" / "job.md").read_text(encoding="utf-8")
    assert f"churchkit design picture FILE --for {ID} --whole" in job, job
    Image.new("RGB", (1920, 1080), "#224466").save(tmp_path / "by-script.png")
    Image.new("RGB", (1920, 1200), "#224466").save(tmp_path / "tall.png")
    if option == 2:
        (based.home / "work" / ID / "design" / "card" / "card.typ").write_text(BASE, encoding="utf-8")
    whole = ("--for", ID, "--whole", "--is", "made", "--from", "custom/our-card.py", "--option", str(option))
    code, said = based.kit("design", "picture", tmp_path / "tall.png", *whole, capsys=capsys)
    assert code != 0 and "1920 by 1200" in said, said
    code, said = based.kit("design", "picture", tmp_path / "by-script.png", *whole, capsys=capsys)
    assert code == 0 and "checks nothing" in said, said
    code, said = based.kit("design", "show", "card", "--week", ID, capsys=capsys)
    assert code == 0 and "a finished picture, handed in whole" in said and "checked nothing" in said, said
    (based.home / "work" / ID / "slide" / "answer.md").write_text("Our script.", encoding="utf-8")
    assert "picture: saved" in based.kit("do", ID, "slide", capsys=capsys)[1]
    said = based.kit("next", ID, capsys=capsys)[1]
    assert "tell them as you ask" in said and "could not read the words in it, and so checked nothing" in said and "custom/our-card.py" in said, said
    if option == 2:
        based.kit("set", ID, "picture", based.home / "work" / ID / "slide" / "option-2.png", capsys=capsys)
    assert "not passed" not in based.kit("pass", ID, "look", "--by", "the pastor", capsys=capsys)[1]
    (one,) = design(based).collection.members("card")
    kit = design(based)
    assert one["kind"] == "approved" and one["option"] == option and kit.collection.source_of(one, "card") is None and "custom/our-card.py" in one["picture_from"], one
    assert "custom/our-card.py" in based.kit("design", "show", "card", capsys=capsys)[1]
    # Begun again from a template, it is the kit's to draw and to check as before.
    assert based.kit("design", "week", "card", ID, "--from", "blank", "--option", str(option), capsys=capsys)[0] != 0
    assert based.kit("design", "week", "card", ID, "--from", "blank", "--option", str(option), "--again", capsys=capsys)[0] == 0
    assert "handed in whole" not in based.kit("design", "show", "card", "--week", ID, capsys=capsys)[1]


@pytest.mark.parametrize("sent, asked", [("option", False), ("option and a title", True), ("her own", True), ("made again", True), ("from an email", True)])
def test_to_choose_an_option_answers_the_question_that_offered_it(based, capsys, tmp_path, sent, asked):
    """`churchkit pass` refused it, as a change since the question was put."""
    ID = _two(based, capsys)
    option = based.home / "work" / ID / "slide" / "option-2.png"
    if sent == "her own":
        option = tmp_path / "hers.png"
        Image.new("RGB", (1920, 1080), "#224466").save(option)
    if sent == "made again":  # the options are other ones than the question was about
        (based.home / "work" / ID / "design" / "card" / "card-2.typ").write_text(LOW, encoding="utf-8")
        _handed_in(based, capsys, ID)
    if sent == "from an email":
        Image.open(option).resize((1280, 720)).save(tmp_path / "small.jpg", quality=80)
        option = tmp_path / "small.jpg"
    said = based.kit("set", ID, "picture", option, capsys=capsys)[1]
    assert ("must be asked afresh" in said) == (asked and sent != "option and a title"), said
    if sent == "option and a title":
        based.kit("set", ID, "title", "The True Vine", capsys=capsys)
    code, said = based.kit("pass", ID, "look", "--by", "the pastor", capsys=capsys)
    assert ("not passed" in said) == asked and ("and passed" not in said), said
    if not asked:
        (one,) = design(based).collection.members("card")
        assert one["option"] == 2, one


@pytest.mark.parametrize("trim, look, right", [
    ("Is the cut right? The slide comes later.", "Look at the card.", "look"),
    ("Which of the two trim options is right?", "Look at the card.", "look"),
    ("Is the cut right?", "The card is with it. All well?", "look"),
    ("Is the cut right?", "Which option do you like?", "look"),
    ("The card is attached. Is all this right?", "Is it all out?", "trim")])
def test_a_pause_that_only_mentions_the_card_is_not_the_one_that_asks_about_it(based, trim, look, right):
    """95."""
    flow = based.flow("d", CUT_FLOW.replace("Is the cut right?", trim).replace("Look at the card.", look))
    assert design(based).collection.pause_for(flow, "slide", "card") == right


@pytest.mark.parametrize("name", ["plain", "modern"])
@pytest.mark.parametrize("title", ["Joy", "Every Good and Perfect Gift"])
def test_plain_and_modern_keep_clear_of_a_tail_in_a_font_with_long_ones(church, name, title):
    """97."""
    kit = design(church)
    folder = kit.commands.starts()[name]["folder"]
    look = kit.look(said={**kit.commands._toml(folder / "design.toml"), "fonts": {"display": "EB Garamond", "body": "Figtree"}})
    drawn = kit.engine.draw("card", {**WEEK, "sermon": {**WEEK["sermon"], "title": title, "passage": "Luke 2:10-11"}}, template=folder / "templates" / "card.typ", look=look)
    assert kit.checks.by_eye(drawn, kit.checks.read(drawn.pdf).words, str) == []


def test_a_card_is_shown_beside_what_it_was_begun_from_and_each_note_says_its_option(based, capsys):
    """The one it was begun from was on no sheet when it was of no recent sermon; and of two options
    nothing said which a note was about, and the second's were not given."""
    based.write("design/design.toml", BOTH + "options = 2\n")
    based.write("design/templates/card.typ", BASE)
    based.kit("migrate", capsys=capsys)
    ID = based.sermon("2026-03-15-vine", flow="c", title="The Vine", passage="John 15:1-8", speaker="Ruth Okafor", date="2026-03-15")["id"]
    based.kit("do", ID, "slide", capsys=capsys)
    based.kit("design", "week", "card", ID, "--from", "first-card", capsys=capsys)
    based.kit("design", "week", "card", ID, "--from", "blank", "--option", "2", capsys=capsys)
    folder = based.home / "work" / ID / "design" / "card"
    crossed = _dark(BASE) + '#place(top + left, dx: 100pt, dy: 300pt, line(length: 900pt, stroke: 3pt + color("accent")))\n'
    (folder / "card.typ").write_text(_dark(BASE), encoding="utf-8")
    (folder / "card-2.typ").write_text(crossed, encoding="utf-8")
    shown = based.kit("design", "show", "card", "--week", ID, capsys=capsys)[1]
    assert "beside what it was begun from (first-card)" in shown and "note: option 2: A line" in shown and "option 1: A line" not in shown, shown
    (based.home / "work" / ID / "slide" / "answer.md").write_text("Done.", encoding="utf-8")
    said = based.kit("do", ID, "slide", capsys=capsys)[1]
    assert "option 1: begun from first-card" in said and "made into another" not in said and "note: option 2: A line" in said, said
    said = based.kit("next", ID, capsys=capsys)[1]
    assert "beside-the-last-few.png has this week's card beside what it was begun from (first-card)" in said, said
    weeks = design(based).collection
    assert [(name, which) for name, _, which in weeks.begun_from({"1": "first-card", "2": "blank"}, [])] == [("first-card", ["1"])]
    with Image.open(folder / "beside-the-last-few.png") as sheet:  # two options in a row, and under them the member
        assert sheet.height > 2 * 427


def test_a_note_on_every_option_is_said_once(based):
    say = design(based).collection.of_which
    assert say([["font", "line"], ["font", "line", "near"]]) == ["every option: font", "every option: line", "option 2: near"] and say([["font", "font"]]) == ["font"]


def test_a_new_churchs_page_asks_for_no_headings_and_an_old_empty_one_is_still_empty(church, capsys):
    kit = design(church)
    church.write("design/design.toml", BOTH)
    church.write("design/language.md", kit.commands.LANGUAGE)
    assert "\n## " not in kit.commands.LANGUAGE and kit.in_words() == []
    church.write("design/language.md", "# How this church looks\n\n## Settled\n\n" + kit.WERE_BLANK + "\n")
    assert kit.in_words() == []
    church.kit("design", "remark", "Nothing flashy.", "--by", "the pastor", capsys=capsys)
    assert "Nothing flashy." in church.read("design/language.md") and len(kit.in_words()) == 1


def test_a_hash_that_is_missing_is_said_to_be_that(based, tmp_path):
    kit = design(based)
    path = tmp_path / "card.typ"
    path.write_text(BASE.replace("#place(left + horizon", "#place(top + left, dx: 100pt, dy: 100pt)[place(top + left, circle(radius: 90pt))]\n#place(left + horizon", 1), encoding="utf-8")
    made = kit.lock.make("card", WEEK, template=path)
    assert any("a # is missing" in line for line in [*made.faults[:1], *made.notes]), (made.faults, made.notes)
    for own in ("A place to show mercy", "Set your text and show the image in line (place: the hall)"):  # 103: a church's own words, and no code
        path.write_text(BASE + f"#place(bottom + left, dx: 140pt, dy: -90pt, text(size: 36pt, fill: ink(\"text\", on: ground))[{own}])\n", encoding="utf-8")
        made = kit.lock.make("card", WEEK, template=path)
        assert made.standing and not any("a # is missing" in line for line in [*made.faults, *made.notes]), (made.faults, made.notes)


def test_status_says_where_no_flow_makes_a_card(based, capsys):
    based.flow("c", 'title = "C"\nexpects = ["title"]\n[steps.website]\ntool = "make-website"\n')
    assert "No flow of this church makes a card" in based.kit("design", "status", capsys=capsys)[1]
    based.flow("c", CARD_FLOW)
    assert "No flow of this church makes a card" not in based.kit("design", "status", capsys=capsys)[1]
