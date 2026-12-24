"""The bulletin: put together from blocks, in the look of a design, flat or folded. The
orders of service in tests/services/ are invented."""

import json
import tomllib
from types import SimpleNamespace

import pytest

from conftest import REPO, tool, tool_file
from kit import bulletins, services
from test_services import CHURCH, LONG, every, example, filled

pytest.importorskip("reportlab")
LIBRARY = {"holy-holy-holy": json.loads((REPO / "tests/shapes/song.json").read_text(encoding="utf-8"))}
FULL = [{"block": "cover", "size": "page"}, {"block": "text", "title": "Welcome", "page": "new", "text": "**Welcome.** Stay for *coffee*.\n\n# This week\n- Supper\n- Study"},
        {"block": "order", "page": "new"}, {"block": "serving", "title": "Serving today"}, {"block": "notes", "title": "Notes"}, {"block": "text", "title": "Contact", "page": "back", "text": "12 Example Street"}]
BLOCKS = [{"block": "cover"}, {"block": "order"}]


def settings(**given) -> dict:
    raw = tomllib.loads((REPO / "tools/make-bulletin/tool.toml").read_text(encoding="utf-8"))["settings"]
    return {**{k: v["default"] for k, v in raw.items()}, **given}


def whole(service: dict) -> dict:
    return services.whole({**service, "passage_words": services.find_words(service["lines"], "bsb")[0]}, LIBRARY)


def lay_out(service, tmp_path, size=11, width=480, **given):
    """(the words as they are printed, row by row; the rows; the pages)"""
    maker, chosen = tool("make-bulletin"), settings(**given)
    design = bulletins.design(chosen["design"])
    fonts = maker.fonts_for(design, chosen, tmp_path)
    design = {**design, "colours": maker.colours_for(design, CHURCH)}
    job = SimpleNamespace(settings=chosen, church="Grace Chapel", logo=None, file=lambda name: tmp_path / name, printable=lambda t: t, log=print)
    segments = maker.lay_out(service, bulletins.listed(chosen), job, design, fonts, width, size)
    rows = [row for s in segments for row in s.rows]
    return "\n".join("".join(p[2] for p in sorted(row.pieces, key=lambda p: p[0])) for row in rows), rows, maker.pages_of(segments, 600, chosen["layout"] == "folded")


def make(service, tmp_path, church=CHURCH, **given):
    maker, said = tool("make-bulletin"), []
    target = maker.bulletin(service, church, settings(**given), tmp_path, tmp_path / "b.pdf", said.append)
    return target.read_bytes(), said


@pytest.mark.parametrize("design", ["classic", "modern"])
@pytest.mark.parametrize("layout", ["flat", "folded"])
@pytest.mark.parametrize("service", every(), ids=lambda s: f"{s['date']} {s['name']}")
def test_a_bulletin_is_made_and_nothing_runs_off_it(service, layout, design, tmp_path):
    made, said = make(whole(service), tmp_path, layout=layout, design=design, songs="words", leaders=True, blocks=FULL)
    assert made.startswith(b"%PDF") and "page" in said[-1]
    page = tool_file("make-bulletin", "page")
    _, rows, _ = lay_out(whole(service), tmp_path, width=320, design=design, songs="words", leaders=True, blocks=FULL)
    assert all(x + look.wide(text.rstrip()) - look.track <= 320.5 for row in rows for x, look, text in row.pieces)
    for row in rows:  # and no words stand on others
        ends = sorted((x, x + look.wide(text)) for x, look, text in row.pieces)
        assert all(a[1] <= b[0] + 0.6 for a, b in zip(ends, ends[1:])), row.pieces
    rows = [row for row in rows if not row.grow]
    pages = page.paginate(rows, 400)
    assert [row for p in pages for row in p] == rows  # nothing lost, nothing twice
    assert all(page.tall(p) <= 400.1 for p in pages)


def test_what_a_bulletin_prints_and_what_it_leaves_out(tmp_path):
    service = whole(example("sunday-with-sermon"))
    plain, _, _ = lay_out(service, tmp_path)
    assert "Holy, Holy, Holy" in plain and "Early in the morning" not in plain  # songs by title
    assert "Sam Lee" in plain and "Ana Bell" not in plain  # the preacher, and no one else
    assert "lectern" not in plain and "Projector" not in plain  # notes are never printed
    assert "Serve the LORD" in plain and "Berean Standard Bible" in plain
    full, _, _ = lay_out(service, tmp_path, songs="words", leaders=True, readings="reference")
    assert "Early in the morning" in full and "Ana Bell" in full and "Serve the LORD" not in full
    assert full.count("On Christ, the solid Rock") == 1 and full.count("(Chorus)") == 3  # a chorus is printed once


@pytest.mark.parametrize("design", ["classic", "modern"])
def test_songs_by_title_by_number_or_in_words(design, tmp_path):
    service = whole(example("with-hymnals"))
    title = lay_out(service, tmp_path, songs="title", design=design)[0]
    assert "Holy, Holy, Holy" in title and "Example Hymnal" not in title and "NICAEA" not in title
    number = lay_out(service, tmp_path, songs="number", design=design)[0]
    assert "Example Hymnal 64 (NICAEA)" in number  # from the library
    assert "Example Hymnal 815 (OLD HUNDREDTH)" in number  # from the line itself
    assert "Early in the morning" not in number
    words = lay_out(service, tmp_path, songs="words", design=design)[0]
    assert "Example Hymnal 64" in words and "Early in the morning" in words and "Words: Reginald Heber" in words


def test_the_hymnal_the_people_hold_is_the_one_printed():
    line = {"sings": {"hymnals": [{"book": "Red", "number": "1"}, {"book": "Blue", "number": "2"}]}}
    assert services.in_hymnals(line) == "Red 1, Blue 2" and services.in_hymnals(line, "blue") == "Blue 2"
    assert services.in_hymnals(line, "Green") == "Red 1, Blue 2"


def test_times_directions_who_serves_and_what_is_outside_the_service(tmp_path):
    text, _, _ = lay_out(whole(example("full-liturgy")), tmp_path, blocks=FULL)
    order = [text.index(words) for words in ("BEFORE THE SERVICE", "Lighting of the candles", "ENTRANCE RITE", "Silence is kept.", "All bow.", "AFTER THE SERVICE", "Coffee", "SERVING TODAY")]
    assert order == sorted(order)
    assert "8:00 am and 10:30 am" in text and "Thanks be to God." in text and "Ana Bell, Tom Reed" in text
    assert "54:7-8, 10" in text and "10Though the mountains" in text.replace("\u00a0", "")  # verse 10, once lost
    assert "microphone" not in text
    without = lay_out(whole(example("full-liturgy")), tmp_path, blocks=[{"block": "order", "outside": False}])[0]
    assert "Coffee" not in without and "BEFORE" not in without
    star = lay_out(whole(example("full-liturgy")), tmp_path, posture="star")[0]
    assert "(stand)" not in star and "* Please stand, if you are able." in star


def test_what_everyone_says_is_bold(tmp_path):
    _, rows, _ = lay_out(example("liturgy"), tmp_path)
    fonts = {text.strip(): look.font for row in rows for _, look, text in row.pieces}
    assert fonts["Leader"] == fonts["All"] == "bulletin-EBGaramond-Italic"
    said = lambda words: {look.font for row in rows for _, look, _ in row.pieces if words in "".join(p[2] for p in row.pieces) and "Italic" not in look.font}
    assert said("who made heaven and earth.") == {"bulletin-EBGaramond-Bold"} and said("Our help is in") == {"bulletin-EBGaramond-Regular"}


@pytest.mark.parametrize("design", ["classic", "modern"])
def test_what_is_said_together_is_not_split_over_two_pages_when_it_fits_on_one(design, tmp_path):
    page = tool_file("make-bulletin", "page")
    words = lambda rows: " ".join("".join(p[2] for p in row.pieces) for row in rows)
    _, rows, _ = lay_out(whole(example("liturgy")), tmp_path, design=design)
    for height in range(330, 700, 10):  # wherever the page happens to end
        pages = [words(p) for p in page.paginate(rows, height)]
        for first, last in (("The Apostles", "life everlasting"), ("Confession of sin", "thy holy Name. Amen"), ("Collect", "Jesus Christ. Amen")):
            begins, ends = next(p for p in pages if first in p), next(p for p in pages if last.casefold() in p.casefold())
            assert begins == ends, (height, first)
    _, rows, _ = lay_out(LONG, tmp_path)  # one longer than a page is split, and fills the page it begins on
    pages = page.paginate(rows, 200)
    assert len(pages) > 2 and page.tall(pages[0]) > 150


def test_a_folded_bulletin_has_its_pages_where_they_belong(tmp_path):
    page = tool_file("make-bulletin", "page")
    assert page.booklet(3) == [(3, 0), (1, 2)] and page.booklet(8) == [(7, 0), (1, 6), (5, 2), (3, 4)]
    text = lambda rows: " ".join("".join(p[2] for p in row.pieces) for row in rows)
    _, _, pages = lay_out(whole(example("sunday-with-sermon")), tmp_path, width=320, layout="folded", blocks=FULL)
    assert len(pages) % 4 == 0 and "12 Example Street" in text(pages[-1][0]) and "GRACE CHAPEL" in text(pages[0][0])
    assert all(rows for rows, _ in pages)  # a page that would be empty has lines to write on
    assert sum(len(rows) > 15 and not text(rows).strip() for rows, _ in pages) == -len([1 for rows, _ in pages if text(rows).strip()]) % 4


def test_a_letter_the_font_lacks_is_never_a_blank_box(tmp_path):
    page, maker = tool_file("make-bulletin", "page"), tool("make-bulletin")
    fonts = lambda name: maker.fonts_for(bulletins.design(name), settings(), tmp_path)
    assert page.writable("Dvo\u0159\u00e1k \u2013 \u201cS\u00e3o\u201d \u039a\u03cd\u03c1\u03b9\u03b5 \u0413\u043e\u0441\u043f\u043e\u0434\u0438", fonts("classic")) == "Dvo\u0159\u00e1k \u2013 \u201cS\u00e3o\u201d \u039a\u03cd\u03c1\u03b9\u03b5 \u0413\u043e\u0441\u043f\u043e\u0434\u0438"
    with pytest.raises(SystemExit, match="cannot print"):
        page.writable("\u4e3b", fonts("classic"))


# --- What a church chooses, and what it makes itself ------------------------------------------


@pytest.mark.parametrize("blocks, said", [
    ([{"block": "ordre"}], "there is no block 'ordre'. The blocks: cover, notes, order, serving, text"),
    ([{"title": "x"}], "block 1 does not say which block it is"),
    ([{"block": "order", "sings": "x"}], "'sings' is not one of its settings. It takes: title, page, songs"),
    ([{"block": "cover", "size": "big"}], "must be one of: head, page"),
    ([], "no blocks are listed"),
])
def test_a_block_that_is_not_right_is_said_plainly(blocks, said):
    assert said in bulletins.problems(settings(blocks=blocks))[0]


BLOCK = '''TITLE = "News"
ABOUT = "What is coming."
SETTINGS = {"many": {"default": 2, "about": "How many."}}
def draw(page, service, settings, job):
    page.heading(settings["title"])
    for n in range(settings["many"]):
        page.item(f"Event {n + 1}", "Saturday")
'''


def test_a_church_adds_a_block_and_a_design_of_its_own(church, tmp_path, capsys):
    church.write("custom/blocks/news.py", BLOCK)
    church.write("custom/designs/ours.toml", 'title = "Ours"\nlike = "modern"\n[sizes]\nflat = [14]\n[looks]\nlabel = { font = "italic", colour = "accent" }\n')
    assert church.bulletins.design("custom-ours")["looks"]["label"] == {"font": "italic", "colour": "accent"}
    assert church.bulletins.design("custom-ours")["item"]["layout"] == "column" and church.bulletins.design("custom-ours")["sizes"]["folded"] == [10, 9.5, 9, 8.75]
    own = settings(design="custom-ours", blocks=[{"block": "custom-news", "title": "News", "many": 3}, {"block": "order"}])
    made = church.tool("make-bulletin").bulletin(example("plain-sunday"), CHURCH, own, tmp_path, tmp_path / "b.pdf", lambda _: None)
    assert made.read_bytes().startswith(b"%PDF")
    church.write("config/make-bulletin.toml", 'design = "custom-ours"\n[[blocks]]\nblock = "custom-news"\nhow_many = 3\n')
    code, said = church.kit("check", capsys=capsys)
    assert code == 1 and "block 1 (custom-news): 'how_many' is not one of its settings" in said, said
    church.write("custom/designs/ours.toml", '[looks]\nlabel = { colour = "red" }\n')
    church.write("config/make-bulletin.toml", 'design = "custom-ours"\n')
    assert "the look 'label' has the colour 'red'. [colours] has:" in church.kit("check", capsys=capsys)[1]
    church.write("custom/blocks/news.py", "def draw(page, service, settings, job):\n    page.item(service['nothing'])\n")
    church.sys = __import__("sys").modules.pop("kit_block_custom_news", None)
    with pytest.raises(SystemExit, match="The bulletin's block 'custom-news'"):
        church.tool("make-bulletin").bulletin(example("plain-sunday"), CHURCH, settings(blocks=[{"block": "custom-news"}]), tmp_path, tmp_path / "b.pdf", lambda _: None)


def test_standing_text_from_a_file_and_one_that_is_not_there(tmp_path):
    (tmp_path / "welcome.md").write_text("Welcome, **friend**.", encoding="utf-8")
    make(example("plain-sunday"), tmp_path, blocks=[{"block": "text", "file": "welcome.md"}])
    with pytest.raises(SystemExit, match="block 'text': there is no file 'giving.md'"):
        make(example("plain-sunday"), tmp_path, blocks=[{"block": "text", "file": "giving.md"}])


def test_the_churchs_colour_is_used_only_where_it_can_be_read():
    maker, design = tool("make-bulletin"), bulletins.design("modern")
    of = lambda colour: maker.colours_for(design, {"branding": {"colors": {"accent": colour}}})["accent"]
    assert of("#8a2f2f") == "#8a2f2f" and of("#ffee88") == "#000000"


def test_the_settings_of_0_7_are_moved_and_none_is_lost():
    text, said = bulletins.moved('layout = "folded"\nlyrics = true\npassages = false\nleaders = true\nccli_licence = "1"\n')
    assert tomllib.loads(text) == {"layout": "folded", "songs": "words", "readings": "reference", "leaders": True, "ccli_licence": "1"} and len(said) == 2
    assert bulletins.moved(text) == (text, [])
    assert bulletins.problems(settings(**tomllib.loads(text))) == []
    assert 'with = { songs = "title", layout' in bulletins.moved('with = { lyrics = false, layout = "flat" }')[0]


def test_migrate_moves_the_bulletins_settings_once(church, capsys):
    church.write("config/make-bulletin.toml", 'layout = "folded"\nlyrics = true\n')
    church.write("flows/service.toml", 'title = "S"\non = "service"\n[steps.read]\ntool = "service-from-a-person"\n[steps.b]\ntool = "make-bulletin"\nwith = { passages = false }\n')
    assert "would: config/make-bulletin.toml" in church.kit("migrate", "--dry-run", capsys=capsys)[1] and "lyrics" in church.read("config/make-bulletin.toml")
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and church.read("config/make-bulletin.toml") == 'layout = "folded"\nsongs = "words"\n', said
    assert 'with = { readings = "reference" }' in church.read("flows/service.toml")
    assert church.kit("check", capsys=capsys)[0] == 0
    assert "Nothing to move" in church.kit("migrate", capsys=capsys)[1]
