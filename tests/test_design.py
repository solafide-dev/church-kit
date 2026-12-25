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
    assert "Nothing that shouts" in job and f"uv run kit design picture FILE --for {record['id']}" in job and "made new each week" in job, job
    own = church.home / "work" / record["id"] / "design" / "card" / "card.typ"
    assert own.is_file()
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
    own.write_text(good, encoding="utf-8")
    (own.parent.parent.parent / "slide" / "answer.md").write_text("A lamp on a dark hill.", encoding="utf-8")
    code, said = church.kit("do", record["id"], "slide", capsys=capsys)
    assert code == 0, said
    record = church.records.read(record["id"])
    assert Image.open(church.records.get(record, "picture")["file"]).size == (1920, 1080)
    # What the church says at the pause is kept where next week's agent reads it.
    code, said = church.kit("design", "keep", record["id"], capsys=capsys)
    assert code == 0 and list((church.home / "design" / "examples").glob(f"{record['id']}.*")), said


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
    assert (old.home / "design" / "examples" / "example-joy.png").is_file()
    assert 'tool = "make-card"' in old.read("flows/weekly.toml") and not (old.home / "config" / "slide-designed.toml").exists()
    assert old.flows.doer(old.flows.get("weekly").steps["slide"]) == "agent"
    # Run again: there is nothing left to move.
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "Nothing to move" in said, said
    code, said = old.kit("check", capsys=capsys)
    assert "error" not in said.lower() or "0 errors" in said, said


def test_migrate_writes_over_nothing_and_can_be_run_again_after_a_stop(old, capsys):
    old.write("design/design.toml", '[colors]\naccent = "#000000"\n')
    old.write("design/website/custom.css", "body { margin: 1px }\n")
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "both are kept" in said, said
    assert old.read("design/design.toml") == '[colors]\naccent = "#000000"\n'
    assert 'accent = "#b5532a"' in old.read("design/moved-in-0.8/design.toml")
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
