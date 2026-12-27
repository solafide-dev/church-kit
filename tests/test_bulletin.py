"""The bulletin: put together from blocks, in the look of a design, on paper that is flat,
folded or cut, and changed by a church one step at a time. The orders of service in
tests/services/ are invented."""

import json
import re
import tomllib
from collections import Counter

import pytest

from conftest import REPO, tool, tool_file
from kit import bulletins, services
from test_services import CHURCH, LONG, every, example

pytest.importorskip("typst")
pdfium = pytest.importorskip("pypdfium2")
LIBRARY = {"holy-holy-holy": json.loads((REPO / "tests/shapes/song.json").read_text(encoding="utf-8"))}
FULL = [{"block": "cover", "size": "page"}, {"block": "text", "title": "Welcome", "page": "new", "text": "**Welcome.** Stay for *coffee*.\n\n# This week\n- Supper\n- Study"},
        {"block": "order", "page": "new"}, {"block": "serving", "title": "Serving today"}, {"block": "notes", "title": "Notes"}, {"block": "text", "title": "Contact", "page": "back", "text": "12 Example Street"}]


def settings(**given) -> dict:
    raw = tomllib.loads((REPO / "tools/make-bulletin/tool.toml").read_text(encoding="utf-8"))["settings"]
    # The look is the church's design folder's; a test names one of the kit's designs and what it changes of it.
    return {"design": "classic", "colors": {}, "fonts": {}, "style": {}, "looks": {}, **{k: v["default"] for k, v in raw.items()}, **given}


def whole(service: dict) -> dict:
    return services.whole({**service, "passage_words": services.find_words(service["lines"], "bsb")[0]}, LIBRARY)


def make(service, tmp_path, church=CHURCH, maker=None, **given):
    """(the pages as they are read, before they go on their sheets; what was logged; what a
    person is told). The type is one size unless the test is about it: each size is a try."""
    maker, said = maker or tool("make-bulletin"), []
    given = {**given, "style": {"size": 11, **given.get("style", {})}}
    close = {look: {"track": 0, **given.get("looks", {}).get(look, {})} for look in ("heading", "section", "wordmark", "cover-wordmark")}  # spaced letters are read back one by one
    given["looks"] = {**given.get("looks", {}), **close}
    target, told, printed = maker.bulletin(service, church, settings(**given), tmp_path, tmp_path / "b.pdf", said.append)
    assert target.read_bytes().startswith(b"%PDF")
    return pdfium.PdfDocument(printed.pages), said, told


def words_of(pdf) -> list[str]:
    return [re.sub(r"\s+", " ", page.get_textpage().get_text_range().replace("\ufffe", "").replace("\u00a0", " ")) for page in pdf]


def text_of(service, tmp_path, **given) -> str:
    return " ".join(words_of(make(service, tmp_path, **given)[0]))


def font_of(pdf, words: str) -> set[str]:
    """The names of the fonts some words are printed in."""
    import ctypes

    out = set()
    for page in pdf:
        text = page.get_textpage()
        finder = text.search(words)
        while found := finder.get_next():
            for n in range(found[0], found[0] + found[1]):
                held, flags = ctypes.create_string_buffer(200), ctypes.c_int()
                pdfium.raw.FPDFText_GetFontInfo(text, n, held, 200, flags)
                if name := held.value.decode():
                    out.add(name.partition("+")[2] or name)
    return out


@pytest.mark.parametrize("design", ["classic", "modern"])
@pytest.mark.parametrize("layout", ["flat", "folded"])
@pytest.mark.parametrize("service", every(), ids=lambda s: f"{s['date']} {s['name']}")
def test_a_bulletin_loses_no_word_and_nothing_runs_off_it(service, layout, design, tmp_path):
    held = whole(service)
    pdf, said, _ = make(held, tmp_path, layout=layout, design=design, songs="words", leaders=True, blocks=FULL)
    assert "page" in said[-1]
    margin = tool("make-bulletin").press.shape(bulletins.design(design), settings(layout=layout, design=design))[0]["margin"]
    for page in pdf:  # a slanted letter leans out a little, and a space at the end of a line may stand outside
        text = page.get_textpage()
        for n in range(text.count_rects()):
            left, _, right, _ = text.get_rect(n)
            assert left >= margin - 4 and right <= page.get_width() - margin + 5, text.get_text_bounded(*text.get_rect(n))
    split = lambda t: Counter(re.findall(r"[^\W\d_]+", t.casefold()))
    wanted = " ".join(p["text"] for line in held["lines"] for p in [*(line.get("words") or []), *(line.get("after") or [])] if p.get("text"))
    wanted += " " + " ".join(line["label"] for line in held["lines"])
    lost = split(wanted) - split(" ".join(words_of(pdf)))
    assert not lost, lost


def test_what_a_bulletin_prints_and_what_it_leaves_out(tmp_path):
    service = whole(example("sunday-with-sermon"))
    plain = text_of(service, tmp_path)
    assert "Holy, Holy, Holy" in plain and "Early in the morning" not in plain  # songs by title
    assert "Sam Lee" in plain and "Ana Bell" not in plain  # the preacher, and no one else
    assert "lectern" not in plain and "Projector" not in plain  # notes are never printed
    assert "Serve the LORD" in plain and "Berean Standard Bible" in plain
    full = text_of(service, tmp_path, songs="words", leaders=True, readings="reference")
    assert "Early in the morning" in full and "Ana Bell" in full and "Serve the LORD" not in full
    assert full.count("On Christ, the solid Rock") == 1 and full.count("(Chorus)") == 3  # a chorus is printed once


def test_the_notes_never_reach_a_template():
    prepared = json.dumps(tool_file("make-bulletin", "prepare").service_for(whole(example("full-liturgy")), settings()))
    assert "Coffee" in prepared and "microphone" not in prepared


@pytest.mark.parametrize("design", ["classic", "modern"])
def test_songs_by_title_by_number_or_in_words(design, tmp_path):
    service = whole(example("with-hymnals"))
    title = text_of(service, tmp_path, songs="title", design=design)
    assert "Holy, Holy, Holy" in title and "Example Hymnal" not in title and "NICAEA" not in title
    number = text_of(service, tmp_path, songs="number", design=design)
    assert "Example Hymnal 64 (NICAEA)" in number  # from the library
    assert "Example Hymnal 815 (OLD HUNDREDTH)" in number  # from the line itself
    assert "Early in the morning" not in number
    words = text_of(service, tmp_path, songs="words", design=design)
    assert "Example Hymnal 64" in words and "Early in the morning" in words and "Words: Reginald Heber" in words


def test_the_hymnal_the_people_hold_is_the_one_printed():
    line = {"sings": {"hymnals": [{"book": "Red", "number": "1"}, {"book": "Blue", "number": "2"}]}}
    assert services.in_hymnals(line) == "Red 1, Blue 2" and services.in_hymnals(line, "blue") == "Blue 2"
    assert services.in_hymnals(line, "Green") == "Red 1, Blue 2"


def test_times_directions_who_serves_and_what_is_outside_the_service(tmp_path):
    text = text_of(whole(example("full-liturgy")), tmp_path, blocks=FULL)
    order = [text.index(words) for words in ("BEFORE THE SERVICE", "Lighting of the candles", "ENTRANCE RITE", "Silence is kept.", "All bow.", "AFTER THE SERVICE", "Coffee", "SERVING TODAY")]
    assert order == sorted(order)
    assert "8:00 am and 10:30 am" in text and "Thanks be to God." in text and "Ana Bell, Tom Reed" in text
    assert "54:7-8, 10" in text and re.search(r"10 ?Though the mountains", text)  # verse 10, once lost
    without = text_of(whole(example("full-liturgy")), tmp_path, blocks=[{"block": "order", "outside": False}])
    assert "Coffee" not in without and "BEFORE" not in without
    star = text_of(whole(example("full-liturgy")), tmp_path, posture="star")
    assert "(stand)" not in star and "* Please stand, if you are able." in star


def test_what_everyone_says_is_bold(tmp_path):
    pdf, _, _ = make(example("liturgy"), tmp_path)
    assert font_of(pdf, "who made heaven and earth") == {"EBGaramond-Bold"} and font_of(pdf, "Our help is in") == {"EBGaramond-Regular"}
    assert font_of(pdf, "Leader") == {"EBGaramond-Italic"}


@pytest.mark.parametrize("design", ["classic", "modern"])
def test_what_is_said_together_is_not_split_over_two_pages_when_it_fits_on_one(design, tmp_path):
    for high in range(6, 12):  # wherever the page happens to end
        pages = words_of(make(whole(example("liturgy")), tmp_path, design=design, paper=f"7in x {high}in", style={"margin": 36, "size": 10})[0])
        for first, last in (("The Apostles", "life everlasting"), ("Confession of sin", "thy holy Name. Amen"), ("Collect", "Jesus Christ. Amen")):
            begins, ends = (next(n for n, p in enumerate(pages) if words.casefold() in p.casefold()) for words in (first, last))
            assert begins == ends, (high, first)
    pages = words_of(make(LONG, tmp_path, design=design, paper="5in x 4in", style={"margin": 36, "size": 10})[0])
    assert len(pages) > 2 and len(pages[0]) > 150  # one longer than a page is split, and fills the page it begins on


def test_a_response_stays_with_what_it_answers(tmp_path):
    lines = [{"label": f"Line {n}"} for n in range(40)] + [{"label": "Dismissal", "words": [{"who": "Presider", "text": "Go in peace."}, {"who": "all", "text": "Thanks be to God."}]}]
    for before in range(12, 30):
        pages = words_of(make({"date": "2027-01-03", "name": "S", "lines": lines[-before:]}, tmp_path, paper="5in x 6in", style={"margin": 36, "size": 10}, blocks=[{"block": "order"}])[0])
        assert any("Dismissal" in p and "Go in peace" in p and "Thanks be to God" in p for p in pages), before


def test_the_type_is_the_largest_that_takes_no_more_paper(tmp_path):
    maker = tool("make-bulletin")
    size = lambda service, **given: maker.bulletin(whole(example(service)), CHURCH, settings(**given), tmp_path, tmp_path / "b.pdf", lambda _: None)[2]
    assert size("hymn-sing").size == 13.5  # there is room for the largest
    chosen = size("full-liturgy")
    assert chosen.count == size("full-liturgy", style={"size": 12}).count and chosen.size >= 12


# --- Paper -----------------------------------------------------------------------------------------


def test_a_folded_bulletin_has_its_pages_where_they_belong(tmp_path):
    sides = tool_file("make-bulletin", "press").sides
    assert sides(3, "folded") == [[0, 1], [2, 3]] and sides(8, "folded") == [[8, 1], [2, 7], [6, 3], [4, 5]]
    assert sides(6, "threefold") == [[5, 6, 1], [2, 3, 4]] and sides(2, "half") == [[1, 1], [2, 2]] and sides(2, "flat") == [[1], [2]]
    pdf, _, _ = make(whole(example("sunday-with-sermon")), tmp_path, layout="folded", blocks=FULL)
    pages = words_of(pdf)
    assert len(pages) % 4 == 0 and "12 Example Street" in pages[-1] and "GRACE CHAPEL" in pages[0]
    lines = [sum(o.type == pdfium.raw.FPDF_PAGEOBJ_PATH for o in page.get_objects()) for page in pdf]
    assert all(n > 10 for n, text in zip(lines, pages) if len(text) < 10)  # a page that would be empty has lines to write on
    sheets = pdfium.PdfDocument(tmp_path / "b.pdf")
    assert len(sheets) == len(pages) // 2 and tuple(map(round, sheets[0].get_size())) == (792, 612)
    first = words_of(sheets)[0]
    assert "12 Example Street" in first and "GRACE CHAPEL" in first


def test_the_back_page_is_the_back_when_there_are_no_lines_to_fill_with(tmp_path):
    pages = words_of(make(whole(example("plain-sunday")), tmp_path, layout="folded", blocks=[{"block": "order"}, {"block": "text", "text": "Goodbye.", "page": "back"}])[0])
    assert len(pages) == 4 and "Goodbye." in pages[3] and not pages[2].strip()


@pytest.mark.parametrize("layout, size, sheets", [("half", (792, 612), 2), ("threefold", (792, 612), 2)])
def test_half_sheets_and_a_sheet_folded_in_three(layout, size, sheets, tmp_path):
    blocks = [{"block": "order"}] if layout == "half" else [{"block": "cover", "size": "page"}, {"block": "order", "page": "new"}, {"block": "text", "title": "Giving", "text": "Box.", "page": "back"}]
    _, said, _ = make(whole(example("hymn-sing")), tmp_path, layout=layout, blocks=blocks, style={"size": 9})
    made = pdfium.PdfDocument(tmp_path / "b.pdf")
    assert tuple(map(round, made[0].get_size())) == size and len(made) == sheets
    assert "cut down the middle" in said[-1] if layout == "half" else "fold in three" in said[-1]
    if layout == "half":
        assert words_of(made)[0].count("Isaiah 9:2-7") == 2
    else:
        assert "GIVING" in words_of(made)[0] and "GRACE CHAPEL" in words_of(made)[0]


def test_what_does_not_fit_a_sheet_folded_in_three_is_said_with_what_to_do(tmp_path):
    with pytest.raises(SystemExit, match=r"take \d+ panels, and a sheet folded in three has 6. Print fewer words"):
        make(whole(example("full-liturgy")), tmp_path, layout="threefold", style={"size": 17})


@pytest.mark.parametrize("paper, size", [("legal", (612, 1008)), ("a5", (420, 595)), ("6in x 9in", (432, 648)), ("210mm x 297mm", (595, 842))])
def test_any_paper(paper, size, tmp_path):
    assert tuple(map(round, make(example("hymn-sing"), tmp_path, paper=paper)[0][0].get_size())) == size


def test_paper_and_margins_that_cannot_be(tmp_path):
    assert "`paper` is 'foolscap'. It is one of letter" in bulletins.problems(settings(paper="foolscap"))[0][0]
    with pytest.raises(SystemExit, match="leaves no room for words"):
        make(example("hymn-sing"), tmp_path, style={"margin": "4in"})


# --- Letters and colours --------------------------------------------------------------------------------


def test_a_letter_the_fonts_lack_is_never_a_blank_box(tmp_path):
    press = tool_file("make-bulletin", "press")
    _, letters, _ = press.families({"body": "EB Garamond", "display": "EB Garamond"}, tmp_path)
    text = "Dvo\u0159\u00e1k \u2013 \u201cS\u00e3o\u201d \u039a\u03cd\u03c1\u03b9\u03b5 \u0413\u043e\u0441\u043f\u043e\u0434\u0438"
    assert press.writable(text, letters) == text and press.writable("e\u0301", letters) == "\u00e9"
    with pytest.raises(SystemExit, match="cannot print '\u4e3b'"):
        press.writable("\u4e3b", letters)
    # The clean letters have no Greek: a letter they lack is printed in the other font, and not lost.
    assert "\u039a\u03cd\u03c1\u03b9\u03b5" in text_of({"date": "2027-01-03", "name": "S", "lines": [{"label": "\u039a\u03cd\u03c1\u03b9\u03b5"}]}, tmp_path, design="modern")


def test_the_churchs_colour_is_used_only_where_it_can_be_read():
    press, design = tool_file("make-bulletin", "press"), bulletins.design("modern")
    of = lambda colour: press.colours(design, {"branding": {"colors": {"accent": colour}}}, settings())[0]["accent"]
    assert of("#8a2f2f") == "#8a2f2f" and of("#ffee88") == "#000000"
    own = settings(design="modern", colors={"accent": "#ffee88"})  # one it asked for itself is used, and said
    colours, said = press.colours(bulletins.design("modern", own), {}, own)
    assert colours["accent"] == "#ffee88" and "`accent` (#ffee88) is hard to read" in said[0]
    assert press.colours(design, {"branding": {"colors": {"band": "#ffffff"}}}, settings())[0]["band-text"] == "#000000"


def test_a_font_of_the_churchs_own(tmp_path):
    fonts = REPO / "tools/make-bulletin/fonts"
    (tmp_path / "Ours.ttf").write_bytes((fonts / "Figtree-Regular.ttf").read_bytes())
    pdf, _, told = make(example("plain-sunday"), tmp_path, fonts={"body": "Ours.ttf"})
    assert font_of(pdf, "Response") <= {"Figtree-Bold"}
    with pytest.raises(SystemExit, match="font 'Garamond Pro' .* is not here. There are: Anton, Bebas Neue, EBGaramond, Figtree. To use another, put its files"):
        make(example("plain-sunday"), tmp_path, fonts={"body": "Garamond Pro"})


# --- What a church chooses, one step at a time --------------------------------------------------------


@pytest.mark.parametrize("blocks, said", [
    ([{"block": "ordre"}], "there is no block 'ordre'. The blocks: cover, notes, order, piece, records, serving, text"),
    ([{"block": "season"}], "A block that shows a piece says `piece` = \"season\", and no `block`"),
    ([{"title": "x"}], "block 1 does not say which block it is"),
    ([{"block": "order", "sings": "x"}], "'sings' is not one of its settings. It takes: title, page, columns"),
    ([{"block": "order", "after": "summary"}, {"piece": "season", "after": "summary"}], "Blocks are printed in the order they are listed"),
    ([{"block": "cover", "size": "big"}], "must be one of: head, page"),
    ([{"block": "order", "columns": 9}], "'columns' is 9. A page has 1 to 4"),
    ([{"piece": "speaker"}], "an order of service has no piece 'speaker'. It has: date, name"),
    ([{"piece": "notes"}], "are never printed"),
    ([{"type": "custom-event"}], "`type` is 'custom-event', which is not a type of data. The types: "),
    ([{"type": "sermon"}], "it does not say what is printed of each. For example: label = \"{"),
    ([{"type": "service", "label": "{name}", "detail": "{notes}"}], "are never printed"),
    ([{"type": "sermon", "label": "{titel}"}], "a sermon has no 'titel'. It has: "),
    ([], "no blocks are listed"),
])
def test_a_block_that_is_not_right_is_said_plainly(blocks, said):
    assert any(said in p for p in bulletins.problems(settings(blocks=blocks))[0]), bulletins.problems(settings(blocks=blocks))


@pytest.mark.parametrize("given, said", [
    ({"colors": {"acent": "#000000"}}, "[colors] has no 'acent'. It has: bg, text"),
    ({"colors": {"accent": "red"}}, "A colour is written \"#8a2f2f\""),
    ({"style": {"heading_case": "small"}}, "[style] heading_case is 'small'. It is one of: upper, normal"),
    ({"style": {"margin": "wide"}}, "[style] margin is 'wide'. It is the white space round the page"),
    ({"style": {"columns": 9}}, "[style] columns is 9. It is how many columns a page has"),
    ({"looks": {"label": {"weight": 3}}}, "the look 'label' has no 'weight'. A look has: font, bold"),
    ({"looks": {"label": {"color": "red"}}}, "the look 'label' has the colour 'red'. [colors] has:"),
    ({"looks": {"label": {"size": "big"}}}, "the look 'label' has size = 'big'. It is a number"),
    ({"design": "ours"}, "there is no design 'ours'. The designs: classic, modern"),
])
def test_a_change_over_the_design_that_is_not_right_is_said_plainly(given, said):
    assert any(said in p for p in bulletins.problems(settings(**given))[0]), bulletins.problems(settings(**given))


def test_a_design_is_changed_without_being_copied(tmp_path):
    given = {"colors": {"accent": "#224466"}, "style": {"heading_case": "normal", "section_rule": "none"}, "looks": {"label": {"italic": True}}}
    design = bulletins.design("classic", settings(**given))
    assert design["colors"]["accent"] == "#224466" and design["colors"]["muted"] == "#555555" and design["looks"]["label"] == {"bold": True, "italic": True}
    assert "ENTRANCE RITE" in text_of(example("full-liturgy"), tmp_path)
    assert "Entrance Rite" in text_of(example("full-liturgy"), tmp_path, **given)


def test_columns_side_panels_boxes_pictures_and_codes_to_scan(tmp_path):
    from PIL import Image

    Image.new("RGB", (60, 90), "#7a9a86").save(tmp_path / "field.jpg")
    blocks = [{"block": "cover", "size": "page", "picture": "field.jpg", "picture_place": "across"}, {"block": "order"},
              {"block": "text", "title": "Give", "page": "side", "text": "By the door.", "qr": "https://example.org/give", "qr_words": "Scan"}, {"piece": "season", "title": "Season", "box": True}]
    pdf, _, _ = make(whole(example("full-liturgy")), tmp_path, blocks=blocks, style={"columns": 2, "column_line": True})
    cover, first = pdf[0], pdf[1]
    placed = [o.get_bounds() for o in cover.get_objects() if o.type == pdfium.raw.FPDF_PAGEOBJ_IMAGE]
    assert any(left <= 0 and bottom <= 0 and right >= 612 and top >= 792 for left, bottom, right, top in placed), placed
    side = first.get_textpage().search("By the door").get_next()
    x = first.get_textpage().get_charbox(side[0])[0]
    assert x > 612 * 0.7 and "The Second Sunday of Christmas" in " ".join(words_of(pdf)[1:])
    long = [{"block": "order"}, {"block": "text", "page": "side", "text": "Word. " * 900}]
    assert "the words of the side panel are longer than the page" in make(example("plain-sunday"), tmp_path, blocks=long)[2][0]


def test_the_code_to_scan_says_the_address():
    svg = tool_file("make-bulletin", "press").code("https://example.org/give").decode()
    assert svg.startswith("<svg") and "path" in svg


def test_pieces_and_records_are_shown_without_code(church, tmp_path):
    church.write("custom/pieces/hymn-count.json", json.dumps({"title": "Attendance", "about": "How many came.", "on": "service", "schema": {"type": "object"}}))
    church.write("custom/pieces/where.json", json.dumps({"title": "Where", "about": "Where.", "schema": {"type": "string"}}))
    church.write("custom/pieces/questions.json", json.dumps({"title": "Questions", "about": "Q.", "schema": {"type": "array", "items": {"type": "string"}}}))
    church.write("custom/types/event.json", json.dumps({"title": "Event", "about": "Something coming.", "told_by": ["title"], "pieces": ["title", "date", "custom-where"]}))
    
    def event(title, day, **more):
        record = church.records.new("custom-event", title.lower().replace(" ", "-"))
        record.update({"title": title, "date": day, **more})
        church.records.save(record)

    event("Supper", "2027-01-06", **{"custom-where": "The hall"})
    event("Work day", "2027-01-09")
    event("Picnic", "2027-06-01")
    church.sermon("2027-01-03-grace", date="2027-01-03", **{"custom-questions": ["What did you hear?", "What will you do?"]})
    service = {**example("full-liturgy"), "custom-hymn-count": {"adults": 80, "children": 12}}
    blocks = [{"type": "custom-event", "title": "This week", "label": "{title}", "detail": "{date}, {custom-where}", "days": 7}, {"piece": "custom-questions", "of": "sermon", "title": "Talk it over"},
              {"piece": "serving"}, {"piece": "custom-hymn-count"}]
    assert church.bulletins.problems(settings(blocks=blocks)) == ([], [])
    text = text_of(service, tmp_path, maker=church.tool("make-bulletin"), blocks=blocks)
    assert "Wednesday, January 6, 2027, The hall" in text and re.search(r"Work day[ .]*Saturday, January 9, 2027(?!,)", text) and "Picnic" not in text
    assert "What did you hear?" in text and re.search(r"Readers[ .]*Ana Bell, Tom Reed", text) and re.search(r"Adults[ .]*80", text)
    none = text_of({k: v for k, v in service.items() if k != "serving"}, tmp_path, maker=church.tool("make-bulletin"), blocks=[{"piece": "serving", "title": "Serving"}, {"block": "order"}])
    assert "SERVING" not in none  # no such piece that week, and no heading over nothing


def test_the_notes_are_not_printed_by_a_block_that_shows_the_lines_or_lists_services(church, tmp_path):
    service = whole(example("full-liturgy"))  # one of its lines has a note on a microphone
    record = church.records.new("service", "2027-01-03-holy-communion")
    record.update({k: example("full-liturgy")[k] for k in ("date", "name", "lines")} | {"notes": "Call the sexton."})
    church.records.save(record)
    church.write("custom/blocks/all.typ", '#let draw(service, settings, church) = [Everything ]\n#import "/kit.typ": records\n#let draw(service, settings, church) = [Everything #repr(records("service"))]\n')
    church.write("custom/blocks/all.toml", 'reads = ["service"]\n')
    blocks = [{"piece": "lines"}, {"type": "service", "label": "{name}", "detail": "{lines}"}, {"block": "custom-all"}]
    text = text_of({**service, "notes": "Call the sexton."}, tmp_path, maker=church.tool("make-bulletin"), blocks=blocks)
    assert "Everything" in text and "Offertory" in text and "microphone" not in text and "sexton" not in text


def test_two_pictures_of_one_name_in_two_folders_are_two_pictures(tmp_path):
    from PIL import Image

    for folder, wide in (("a", 40), ("b", 80)):
        (tmp_path / folder).mkdir()
        Image.new("RGB", (wide, 40), "#336699").save(tmp_path / folder / "x.png")
    pdf, _, _ = make(example("plain-sunday"), tmp_path, blocks=[{"block": "text", "picture": "a/x.png"}, {"block": "text", "picture": "b/x.png"}])
    shapes = [round((r - left) / (t - b), 1) for o in pdf[0].get_objects() if o.type == pdfium.raw.FPDF_PAGEOBJ_IMAGE for left, b, r, t in [o.get_bounds()]]
    assert sorted(shapes) == [1.0, 2.0]


def test_a_block_with_nothing_to_show_leaves_no_empty_page(tmp_path):
    service = {"date": "2027-01-03", "name": "S", "lines": [{"label": "Welcome"}]}
    blocks = [{"block": "order"}, {"piece": "season", "title": "Season", "page": "new"}, {"block": "serving", "title": "Serving"}, {"block": "text", "text": "Goodbye."}, {"piece": "theme", "page": "back"}]
    pages = words_of(make(service, tmp_path, blocks=blocks)[0])
    assert len(pages) == 2 and "Welcome" in pages[0] and "Goodbye." in pages[1]  # what followed them still begins the page
    pages = words_of(make({**service, "season": "Advent"}, tmp_path, blocks=blocks)[0])
    assert len(pages) == 2 and "Advent" in pages[1] and "Goodbye." in pages[1]
    with pytest.raises(SystemExit, match="none of its blocks has anything to print"):
        make(service, tmp_path, blocks=[{"piece": "season"}])


def test_what_is_left_out_of_a_pattern_takes_its_commas_with_it():
    filled = __import__("kit.shown", fromlist=["filled"]).filled
    held = {"title": "Supper", "time": "18:30", "date": "2027-01-06"}
    assert filled("{date}, {time}", held) == "Wednesday, January 6, 2027, 6:30 pm"
    assert filled("{where}, {time}", held) == "6:30 pm" and filled("{title} ({where})", held) == "Supper" and filled("{title}, {where}, {time}", held) == "Supper, 6:30 pm"
    assert filled("{where}", held) == ""


# --- What a church makes itself ---------------------------------------------------------------------


NEWS = '''#import "/kit.typ": *
#let draw(service, settings, church) = {
  headline(settings.title)
  for n in range(settings.many) { item("Event " + str(n + 1), detail: church.name) }
}
'''


def test_a_block_and_a_design_of_the_churchs_own(church, tmp_path, capsys):
    church.write("custom/blocks/news.typ", NEWS)
    church.write("custom/blocks/news.toml", 'title = "News"\nabout = "What is coming."\n[settings.many]\nabout = "How many."\ndefault = 2\n')
    church.write("design/bulletin.toml", 'title = "Ours"\nlike = "modern"\n[style]\nsize = 14\n[looks]\nlabel = { italic = true, color = "accent" }\n')
    own = church.bulletins.chosen()
    assert own["looks"]["label"] == {"bold": True, "size": 0.96, "italic": True, "color": "accent"} and own["style"]["item"] == "column"
    church.write("config/make-bulletin.toml", '[[blocks]]\nblock = "custom-news"\ntitle = "News"\nmany = 3\n')
    code, said = church.kit("check", capsys=capsys)
    assert "error" not in said.replace("0 errors", ""), said
    text = text_of(example("plain-sunday"), tmp_path, maker=church.tool("make-bulletin"), design="", blocks=[{"block": "custom-news", "title": "News", "many": 3}])
    assert "Event 3 Grace Chapel" in text
    church.write("config/make-bulletin.toml", '[[blocks]]\nblock = "custom-news"\nhow_many = 3\n')
    assert "block 1 (custom-news): 'how_many' is not one of its settings" in church.kit("check", capsys=capsys)[1]


@pytest.mark.parametrize("files, said", [
    ({"custom/blocks/news.typ": NEWS.replace("church.name", "church.nam").replace("settings.many", "3")}, ["custom/blocks/news.typ:4:", "does not contain key \"nam\""]),  # not used by anything yet, and tried all the same
    ({"custom/blocks/news.typ": NEWS.replace("range(", "range[")}, ["custom/blocks/news.typ:4:"]),
    ({"custom/blocks/news.typ": "hello"}, ["custom/blocks/news.typ has no `#let draw(service, settings, church)"]),
    ({"custom/blocks/news.typ": NEWS, "custom/blocks/news.toml": "[settings.many]\ndefault = 1\n"}, ["custom/blocks/news.toml: [settings.many] needs an `about`"]),
    ({"design/bulletin.toml": '[looks]\nlabel = { color = "red" }\n'}, ["design/bulletin.toml: the look 'label' has the colour 'red'"]),
    ({"design/bulletin.toml": 'like = "ours"\n'}, ["`like` is 'ours'. It names one of the kit's designs to lay this one over: classic, modern"]),
    ({"design/bulletin.toml": 'stylesheet = "x.typ"\n'}, ["design/bulletin.toml: 'stylesheet' is not part of a design. Its parts: colors, fonts, style, looks"]),
    ({"design/bulletin/style.typ": "#show <section>: set text(red)\n\n#show <label>: set txt(blue)\n"}, ["design/bulletin/style.typ:3:19", "3 \u2502 #show <label>"]),
    ({"design/bulletin/ordr.typ": ""}, ["design/bulletin/ordr.typ is in place of nothing: the kit has no template ordr.typ. Its templates: cover.typ"]),
    ({"design/bulletin/order.typ": '// order.typ, version 1\n#import "/kit.typ": *\n#let draw(service, settings) = []\n'}, ["unexpected argument"]),
])
def test_check_says_what_is_wrong_with_what_a_church_made(church, files, said, capsys):
    for where, text in files.items():
        church.write(where, text)
    code, printed = church.kit("check", capsys=capsys)
    assert code == 1 and all(s in printed for s in said), printed


def test_a_stylesheet_and_a_template_of_the_churchs_own(church, tmp_path):
    church.write("design/bulletin/style.typ", '#show <section>: it => [#it #align(center)[The people of #church.name]]\n#set text(font: "Figtree")\n')
    church.write("design/bulletin/_shared.typ", '#let greeting = "Peace be with you"\n')
    church.write("design/bulletin/serving.typ", '// serving.typ, version 1\n#import "/kit.typ": *\n#import "_shared.typ": greeting\n#let draw(service, settings, church) = [#greeting, #service.serving.len() serve]\n')
    given = {"design": "", "blocks": [{"block": "order"}, {"block": "serving"}]}
    pdf, _, _ = make(whole(example("full-liturgy")), tmp_path, maker=church.tool("make-bulletin"), **given)
    text = " ".join(words_of(pdf))
    assert "The people of Grace Chapel" in text and "Peace be with you, 3 serve" in text  # the two of its own
    assert "Opening Acclamation" in text and font_of(pdf, "Opening Acclamation") == {"Figtree-Bold"}  # and the kit's for the rest


def test_a_letter_typed_in_a_template_that_no_font_has_is_refused(church, tmp_path):
    church.write("custom/blocks/cross.typ", '#import "/kit.typ": *\n#let draw(service, settings, church) = [#sym.maltese Peace]\n')
    with pytest.raises(SystemExit, match="cannot print '\u2720'.* It is in a template"):
        make(example("plain-sunday"), tmp_path, maker=church.tool("make-bulletin"), blocks=[{"block": "custom-cross"}])
    church.write("custom/blocks/cross.typ", '#import "/kit.typ": *\n#let draw(service, settings, church) = [#sym.dagger Peace \u2013 \u201cyes\u201d]\n')
    assert "\u2020 Peace" in text_of(example("plain-sunday"), tmp_path, maker=church.tool("make-bulletin"), blocks=[{"block": "custom-cross"}])


def test_columns_on_a_page_that_is_not_full_end_level(tmp_path):
    lines = [{"label": f"Line {n}"} for n in range(10)]
    pdf, _, _ = make({"date": "2027-01-03", "name": "S", "lines": lines}, tmp_path, blocks=[{"block": "order"}], style={"columns": 2})
    text = pdf[0].get_textpage()
    at = [text.get_charbox(text.search(f"Line {n}").get_next()[0])[0] for n in range(10)]
    assert len(pdf) == 1 and sum(x < 300 for x in at) == 5


def test_a_week_may_have_a_design_of_its_own_laid_over_another_of_the_kits(church, tmp_path):
    """Another design folder than the church's is drawn the same way: a week's own, or a starting point."""
    church.write("design/bulletin.toml", 'like = "classic"\n')
    church.write("elsewhere/bulletin.toml", 'title = "This week"\nlike = "modern"\n')
    church.write("elsewhere/bulletin/serving.typ", '// serving.typ, version 1\n#let draw(service, settings, church) = [From the design]\n')
    church.write("elsewhere/bulletin/style.typ", "#show <label>: upper\n")
    own = church.bulletins.chosen(church.home / "elsewhere")
    assert own["title"] == "This week" and own["style"]["item"] == "column" and len(own["folders"]) == 1 and len(own["sheets"]) == 1
    text = text_of(example("full-liturgy"), tmp_path, maker=church.tool("make-bulletin"), design=own, blocks=[{"block": "order"}, {"block": "serving"}])
    assert "From the design" in text and "OPENING ACCLAMATION" in text


def test_a_template_made_from_an_older_one_is_said_with_what_changed(church, monkeypatch, tmp_path):
    kits = tmp_path / "templates"
    kits.mkdir()
    for path in church.bulletins.TEMPLATES.glob("*.typ"):
        (kits / path.name).write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    (kits / "serving.typ").write_text("// serving.typ, version 3\n// 2: names are links\n// 3: a line may be `starred`\n", encoding="utf-8")
    church.write("design/bulletin/serving.typ", "// serving.typ, version 1\n#let draw(service, settings, church) = []\n")
    monkeypatch.setattr(church.bulletins, "TEMPLATES", kits)
    wrong, look = church.bulletins.problems(settings(design=""))
    assert wrong == [] and "was made from version 1 of the kit's, which is now version 3. What changed: 2: names are links" not in look[0]
    assert "which is now version 3. What changed: names are links; a line may be `starred`. Compare it with" in look[0]


def test_an_update_does_not_break_what_a_church_made(church, tmp_path):
    """A block written for the first version of kit.typ, using every name it offers. When this
    fails, a church's own blocks fail as well: keep the old name, or its old meaning."""
    church.write("custom/blocks/all.typ", (REPO / "tests/shapes/bulletin-block.typ").read_text(encoding="utf-8"))
    church.write("custom/blocks/all.toml", 'title = "All"\nreads = ["sermon"]\n[settings.code]\nabout = "A code."\ndefault = "https://example.org"\nis = "qr"\n')
    text = text_of(whole(example("full-liturgy")), tmp_path, maker=church.tool("make-bulletin"), blocks=[{"block": "custom-all"}])
    assert "The end" in text


def test_a_changed_template_has_a_new_number():
    """A church that replaced a template is told of a change by its number alone. After changing
    one, raise the number in its first line, say under it what changed (`// 2: ...`), and
    write the new mark here."""
    import hashlib

    marks = json.loads((REPO / "tests/shapes/bulletin-templates.json").read_text(encoding="utf-8"))
    now = {p.name: [bulletins.template_version(p.read_text(encoding="utf-8"))[0], hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]] for p in sorted(bulletins.TEMPLATES.glob("*.typ"))}
    assert now == marks, json.dumps(now, indent=1)


def test_an_example_is_made_to_look_at(church, capsys):
    church.write("custom/pieces/questions.json", json.dumps({"title": "Question", "about": "Q.", "schema": {"type": "array", "items": {"type": "string"}}}))
    church.write("config/make-bulletin.toml", 'layout = "folded"\n[[blocks]]\nblock = "cover"\nsize = "page"\n[[blocks]]\nblock = "order"\n[[blocks]]\npiece = "custom-questions"\nof = "sermon"\ntitle = "Talk"\n[[blocks]]\nblock = "notes"\n')
    code, said = church.kit("make", "bulletin", "--example", capsys=capsys)
    folder = church.home / "work/_example"
    assert code == 0 and "bulletin-1.png" in said and (folder / "bulletin.pdf").is_file() and (folder / "bulletin-2.png").is_file(), said
    assert "Question 1, made up" in " ".join(words_of(pdfium.PdfDocument(folder / "bulletin.pdf")))
    assert "has no example" in church.kit("make", "website", "--example", capsys=capsys)[1]


def test_a_piece_that_a_block_shows_makes_the_bulletin_again_when_it_changes(church):
    church.write("custom/pieces/verse.json", json.dumps({"title": "Verse", "about": "V.", "on": "service", "schema": {"type": "string"}}))
    church.write("config/make-bulletin.toml", '[[blocks]]\nblock = "order"\n[[blocks]]\npiece = "custom-verse"\n')
    flow = church.flow("service", 'title = "S"\non = "service"\n[steps.b]\ntool = "make-bulletin"\n')
    record = church.records.new("service", "a-service") | {"custom-verse": "One"}
    showed = church.flows.shown(flow, flow.steps["b"], record)
    assert church.flows.changed(flow.steps["b"], record, {"showed": showed}) == []
    record["custom-verse"] = "Two"
    assert church.flows.changed(flow.steps["b"], record, {"showed": showed}) == ["custom-verse"]


def test_standing_text_from_a_file_and_one_that_is_not_there(tmp_path):
    (tmp_path / "welcome.md").write_text("Welcome, **friend**.", encoding="utf-8")
    assert "Welcome, friend." in text_of(example("plain-sunday"), tmp_path, blocks=[{"block": "text", "file": "welcome.md"}])
    with pytest.raises(SystemExit, match="block 'text': there is no file 'giving.md'"):
        make(example("plain-sunday"), tmp_path, blocks=[{"block": "text", "file": "giving.md"}])


# --- From 0.7 -----------------------------------------------------------------------------------------


def test_the_settings_of_0_7_are_moved_and_none_is_lost():
    text, said = bulletins.moved('layout = "folded"\nlyrics = true\npassages = false\nleaders = true\nccli_licence = "1"\n')
    assert tomllib.loads(text) == {"layout": "folded", "songs": "words", "readings": "reference", "leaders": True, "ccli_licence": "1"} and len(said) == 2
    assert bulletins.moved(text) == (text, [])
    assert bulletins.problems(settings(**tomllib.loads(text))) == ([], [])
    assert 'with = { songs = "title", layout' in bulletins.moved('with = { lyrics = false, layout = "flat" }')[0]


def test_the_fonts_of_0_7_are_moved():
    text, said = bulletins.moved('font = "A.ttf"\nfont_bold = "B.ttf"\nlayout = "flat"\n')
    assert tomllib.loads(text) == {"fonts": {"body": "A.ttf", "bold": "B.ttf"}, "layout": "flat"} and len(said) == 1
    assert bulletins.moved(text) == (text, [])
    assert tomllib.loads(bulletins.moved('with = { font = "A.ttf", font_bold = "B.ttf", layout = "flat" }')[0]) == {"with": {"fonts": {"body": "A.ttf", "bold": "B.ttf"}, "layout": "flat"}}
    assert tomllib.loads(bulletins.moved('font = ""\nlayout = "flat"\n')[0]) == {"layout": "flat"} == tomllib.loads(bulletins.moved('with = { font = "", layout = "flat" }')[0])["with"]


def test_migrate_moves_the_bulletins_settings_once(church, capsys):
    church.write("config/make-bulletin.toml", 'layout = "folded"\nlyrics = true\n')
    church.write("flows/service.toml", 'title = "S"\non = "service"\n[steps.read]\ntool = "service-from-a-person"\n[steps.b]\ntool = "make-bulletin"\nwith = { passages = false }\n')
    assert "would: config/make-bulletin.toml" in church.kit("migrate", "--dry-run", capsys=capsys)[1] and "lyrics" in church.read("config/make-bulletin.toml")
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and church.read("config/make-bulletin.toml") == 'layout = "folded"\nsongs = "words"\n', said
    assert 'with = { readings = "reference" }' in church.read("flows/service.toml")
    assert church.kit("check", capsys=capsys)[0] == 0
    assert "Nothing to move" in church.kit("migrate", capsys=capsys)[1]


def test_the_guide_names_everything_a_church_may_change():
    guide = (REPO / "docs/bulletin.md").read_text(encoding="utf-8")
    design, raw = bulletins.design("classic"), settings()
    raw = {k: v for k, v in raw.items() if k not in ("design", "way")}  # the look is the design folder's; `way` is said in design/design.toml
    names = [*design["colors"], *design["fonts"], *design["style"], *design["looks"], *bulletins.LOOK, *raw, *bulletins.COMMON, *(p.name for p in bulletins.TEMPLATES.glob("*.typ"))]
    names += [key for name in bulletins.blocks() for key in (name, *bulletins.block(name).settings)]
    missing = [n for n in dict.fromkeys(names) if f"`{n}`" not in guide and f"`[{n}]`" not in guide and f"\n{n} = " not in guide and f"[[{n}]]" not in guide]
    assert not missing, missing
    offered = re.findall(r"(?m)^#let ([a-z][\w-]*)", (REPO / "tools/make-bulletin/kit.typ").read_text(encoding="utf-8"))
    assert not [n for n in offered if n not in ("service", "settings") and not re.search(rf"`{re.escape(n)}[`(]", guide)]


# --- What a block shows of other records counts, before the yes and after it -------------------------

SHOWN = '''title = "S"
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


@pytest.fixture
def printed(church, capsys):
    """A church whose bulletin shows its events and the sermon's questions, with one service
    printed and waiting for a yes."""
    church.write("custom/pieces/questions.json", json.dumps({"title": "Questions", "about": "Q.", "schema": {"type": "array", "items": {"type": "string"}}}))
    church.write("custom/types/event.json", json.dumps({"title": "Event", "about": "Something coming.", "told_by": ["title"], "pieces": ["title", "date", "time"]}))
    church.write("config/make-bulletin.toml", '[[blocks]]\nblock = "order"\n[[blocks]]\ntype = "custom-event"\nlabel = "{title}"\ndetail = "{date}, {time}"\ndays = 7\n'
                 '[[blocks]]\npiece = "custom-questions"\nof = "sermon"\n[[blocks]]\nblock = "text"\nfile = "giving.md"\n')
    church.write("resources/make-bulletin/giving.md", "By the door.")
    for title, day in (("Supper", "2099-01-07"), ("Picnic", "2099-06-01")):
        record = church.records.new("custom-event", title.lower())
        record.update({"title": title, "date": day, "time": "18:30"})
        church.records.save(record)
    church.sermon("2099-01-04-grace", date="2099-01-04", title="Grace", **{"custom-questions": ["What did you hear?"]})
    flow = church.flow("service", SHOWN)
    found = [{"pieces": {"date": "2099-01-04", "name": "Morning", "lines": [{"label": "Welcome"}]}}]
    church.runner.take_things(flow, found, church.tools.get("service-from-a-person"), flow.steps["read"])
    assert church.kit("go", capsys=capsys)[0] == 0 and "ready   approve" in church.kit("next", capsys=capsys)[1]
    church.text = lambda: " ".join(words_of(pdfium.PdfDocument(next((church.home / "work/service").glob("*/bulletin.pdf")))))
    church.step = lambda: church.flows.state(flow, church.records.every(on="service")[0])
    assert "6:30 pm" in church.text() and "What did you hear?" in church.text()
    return church


CHANGES = [(("set", "custom-event/supper", "time", "19:00"), "event", "7:00 pm"), (("set", "2099-01-04-grace", "custom-questions", '["What will you do?"]'), "sermon", "What will you do?")]


@pytest.mark.parametrize("command, called, wanted", CHANGES, ids=["an event", "the sermon's piece"])
def test_a_change_before_the_yes_is_printed_and_asked_about_again(printed, command, called, wanted, capsys):
    code, said = printed.kit(*command, capsys=capsys)
    assert code == 0 and "was made from it with what this said before" in said, said
    assert printed.step()["print"]["state"] == "ready" and f"the {called} changed since this was done" in printed.step()["print"]["why"]
    code, said = printed.kit("pass", "service/2099-01-04-morning", "approve", "--by", "the elder", capsys=capsys)
    assert code == 1, said  # a yes to what was there before does not count
    printed.kit("go", capsys=capsys)
    assert wanted in printed.text()
    code, said = printed.kit("pass", "service/2099-01-04-morning", "approve", "--by", "the elder", capsys=capsys)
    assert code == 1 and "changed since" in said, said  # nobody has been shown the new one yet
    assert "ready   approve" in printed.kit("next", capsys=capsys)[1]
    assert printed.kit("pass", "service/2099-01-04-morning", "approve", "--by", "the elder", capsys=capsys)[0] == 0


@pytest.mark.parametrize("by", ["go", "next"])
@pytest.mark.parametrize("here", [True, False], ids=["on the machine that made it", "on another"])
@pytest.mark.parametrize("command, called, wanted", CHANGES, ids=["an event", "the sermon's piece"])
def test_a_change_after_the_yes_opens_it_again(printed, command, called, wanted, here, by, capsys):
    assert printed.kit("pass", "service/2099-01-04-morning", "approve", "--by", "the elder", capsys=capsys)[0] == 0
    service = printed.records.every(on="service")[0]
    assert printed.history.finished(service, "service") and "Nothing is waiting" in printed.kit("next", capsys=capsys)[1]
    if not here:
        import shutil

        shutil.rmtree(printed.home / "work/service")
    assert "was made from it with what this said before" in printed.kit(*command, capsys=capsys)[1]
    code, said = printed.kit(by, capsys=capsys)
    assert f"the {called} changed since it was approved" in said, said
    printed.kit("go", capsys=capsys)
    assert wanted in printed.text() and "ready   approve" in printed.kit("next", capsys=capsys)[1]
    assert printed.kit("pass", "service/2099-01-04-morning", "approve", "--by", "the elder", capsys=capsys)[0] == 0
    assert "Nothing is waiting" in printed.kit("next", capsys=capsys)[1]  # and it stays finished


def test_what_no_block_prints_changes_nothing_and_the_blocks_own_words_do(printed, capsys):
    assert "was made from it" not in printed.kit("set", "custom-event/picnic", "time", "12:00", capsys=capsys)[1]  # not in that week
    assert printed.step()["print"]["state"] == "done"
    printed.write("resources/make-bulletin/giving.md", "By the font.")
    assert "the words of its blocks changed" in printed.step()["print"]["why"]
    printed.kit("go", capsys=capsys)
    assert "By the font." in printed.text()


def test_a_service_whose_day_is_over_is_left_as_it_was(printed, capsys, monkeypatch):
    printed.kit("pass", "service/2099-01-04-morning", "approve", "--by", "the elder", capsys=capsys)
    monkeypatch.setattr(printed.flows, "to_come", lambda record: False)
    printed.kit("set", "custom-event/supper", "time", "19:00", capsys=capsys)
    assert "Nothing is waiting" in printed.kit("next", capsys=capsys)[1]


# --- Any way that what is printed changes, after the yes -----------------------------------------------

DESIGNED = {
    "a line": lambda c, k: k("set", "service/2099-01-04-morning", "lines", json.dumps([{"label": "Welcome"}, {"label": "Doxology", "kind": "song", "song": "rock"}, {"label": "Baptism"}])),
    "a song's words": lambda c, k: k("set", "song/rock", "parts", '[{"id": "v1", "kind": "verse", "lines": ["Cleft for me"]}]'),
    "the tool's settings": lambda c, k: c.write("config/make-bulletin.toml", c.read("config/make-bulletin.toml").replace('songs = "words"', 'songs = "title"')),
    "the design": lambda c, k: c.write("design/bulletin.toml", 'like = "modern"\n'),
    "a colour over it": lambda c, k: c.write("design/bulletin.toml", c.read("design/bulletin.toml") + '[colors]\ntext = "#224466"\n'),
    "the stylesheet": lambda c, k: c.write("design/bulletin/style.typ", "#show <label>: upper\n"),
    "what the stylesheet imports": lambda c, k: c.write("design/bulletin/_shared.typ", "#let shade = navy\n"),
    "a template": lambda c, k: c.write("design/bulletin/serving.typ", "// serving.typ, version 1\n#let draw(service, settings, church) = [Thanks]\n"),
    "the church's name": lambda c, k: c.write("church.toml", c.read("church.toml").replace("Grace Chapel", "Hope Chapel")),
}


@pytest.fixture
def dressed(printed, capsys):
    """The same church, with a song of its library and files of its own that draw the bulletin."""
    song = printed.records.new("song", "rock")
    song.update({"title": "Rock of Ages", "copyright": "Public domain", "parts": [{"id": "v1", "kind": "verse", "lines": ["Rock of ages"]}]})
    printed.records.save(song)
    printed.write("design/bulletin.toml", 'like = "classic"\n')
    printed.write("design/bulletin/_shared.typ", "#let shade = maroon\n")
    printed.write("design/bulletin/style.typ", '#import "/design/bulletin/_shared.typ": shade\n#show <label>: set text(shade)\n')
    printed.write("design/bulletin/serving.typ", "// serving.typ, version 1\n#let draw(service, settings, church) = []\n")
    printed.write("config/make-bulletin.toml", 'songs = "words"\n' + printed.read("config/make-bulletin.toml") + '[[blocks]]\nblock = "serving"\n')
    printed.kit("set", "service/2099-01-04-morning", "serving", json.dumps([{"role": "Welcome", "names": ["Jane Doe"]}]), capsys=capsys)
    code, said = printed.kit("design", "approve", "bulletin", "--by", "the elder", capsys=capsys)  # the church's own design is used once somebody has said yes to it
    assert code == 0, said
    printed.kit("set", "service/2099-01-04-morning", "lines", json.dumps([{"label": "Welcome"}, {"label": "Doxology", "kind": "song", "song": "rock"}]), capsys=capsys)
    printed.kit("go", capsys=capsys)
    printed.kit("next", capsys=capsys)
    assert "Rock of ages" in printed.text()
    printed.bulletin = lambda: next((printed.home / "work/service").glob("*/bulletin.pdf"))
    printed.yes = lambda: printed.kit("pass", "service/2099-01-04-morning", "approve", "--by", "the elder", capsys=capsys)
    printed.last = lambda: printed.flow("service", SHOWN + '[steps.handed]\npause = "Handed out?"\nafter = ["approve"]\n')
    return printed


def as_drawn(church) -> bytes:
    """The bulletin without the time it was made, which alone makes two that are the same differ."""
    return re.sub(rb"D:\d{14}[^)]*|<\?xpacket begin.*<\?xpacket end|/ID\[.*?\]", b"", church.bulletin().read_bytes(), flags=re.S)


def fresh(church) -> None:
    """As the next command finds it: each reads the settings anew."""
    church.tools.config.cache_clear()
    for forget in (church.settings.settings, church.settings.load):
        getattr(forget, "cache_clear", lambda: None)()


@pytest.mark.parametrize("finished", [True, False], ids=["finished", "a step still open"])
@pytest.mark.parametrize("what", DESIGNED)
def test_whatever_changes_what_is_printed_opens_the_yes_again(dressed, what, finished, capsys):
    if not finished:
        dressed.last()
    assert dressed.yes()[0] == 0
    assert "approve" not in dressed.kit("next", capsys=capsys)[1]
    before = as_drawn(dressed)
    said = DESIGNED[what](dressed, lambda *a: dressed.kit(*a, capsys=capsys)[1])
    fresh(dressed)
    if what == "a song's words":
        assert "service/2099-01-04-morning: something was made from it with what this said before" in said
    if what == "a line":
        assert "nothing is done again by itself" not in said and ("makes it again, and the yes is asked for again" in said if finished else "to be done again: print" in said), said
    code, said = dressed.kit("go", capsys=capsys)
    assert code == 0 and as_drawn(dressed) != before, said
    assert "ready   approve" in dressed.kit("next", capsys=capsys)[1]


def test_nothing_is_made_again_when_nothing_that_is_printed_changed(dressed, capsys):
    assert dressed.yes()[0] == 0
    before = dressed.bulletin().stat().st_mtime_ns
    dressed.write("design/website/other.svg", "<svg/>")
    dressed.write("design/bulletin/style.typ", dressed.read("design/bulletin/style.typ").replace("\n", "\r\n"))  # as git writes it on Windows
    fresh(dressed)
    assert "Nothing is waiting" in dressed.kit("next", capsys=capsys)[1]
    dressed.kit("go", capsys=capsys)
    assert dressed.bulletin().stat().st_mtime_ns == before


@pytest.mark.parametrize("finished", [True, False], ids=["finished", "a step still open"])
def test_after_the_day_nothing_is_made_again_and_that_is_said(dressed, finished, capsys, monkeypatch):
    if not finished:
        dressed.last()
    assert dressed.yes()[0] == 0
    before = dressed.bulletin().stat().st_mtime_ns
    monkeypatch.setattr(dressed.flows, "to_come", lambda record: False)
    said = DESIGNED["a line"](dressed, lambda *a: dressed.kit(*a, capsys=capsys)[1])
    assert "The day is over, so nothing is made again by itself. To make it again: uv run kit do service/2099-01-04-morning print --again" in said, said
    DESIGNED["the design"](dressed, None)
    fresh(dressed)
    dressed.kit("go", capsys=capsys)
    assert dressed.bulletin().stat().st_mtime_ns == before and "ready   approve" not in dressed.kit("next", capsys=capsys)[1]


def test_a_block_shows_of_a_sermon_only_what_the_website_would(church, tmp_path):

    record = church.sermon("2027-01-03-grace", date="2027-01-03", title="Grace")
    record["media"] = [{"id": "o", "at": "drive", "kind": "audio", "url": "https://drive.example/PRIVATE", "play": False}, {"id": "y", "at": "youtube", "kind": "video", "url": "https://youtube.example/open"}]
    church.records.save(record)
    church.write("custom/blocks/all.typ", '#import "/kit.typ": records\n#let draw(service, settings, church) = [Everything #repr(records("sermon"))]\n')
    church.write("custom/blocks/all.toml", 'reads = ["sermon"]\n')
    blocks = [{"piece": "media", "of": "sermon"}, {"type": "sermon", "label": "{title}", "detail": "{media}"}, {"block": "custom-all"}, {"block": "order"}]
    print_it = lambda: text_of(whole(example("full-liturgy")), tmp_path, maker=church.tool("make-bulletin"), blocks=blocks)
    text = print_it()
    assert "youtube.example/open" in text and "PRIVATE" not in text and "sources" not in text and "history" not in text
    assert "is not something the website shows" in church.bulletins.problems(settings(blocks=[{"piece": "recording", "of": "sermon"}]))[0][0]
    assert "is not something the website shows" in church.bulletins.problems(settings(blocks=[{"type": "sermon", "label": "{wording}"}]))[0][0]
    record["public"] = False  # a person hides it
    church.history.set_source(record, "public", "person")
    church.records.save(record)
    assert "youtube" not in print_it()


class Panic(BaseException):
    """What Typst raises when it panics: no ordinary exception."""


def test_a_printing_program_that_stops_is_one_failed_step_with_plain_words(printed, capsys, monkeypatch):
    press = printed.tool_file("make-bulletin", "press")
    monkeypatch.setattr(press.time, "sleep", lambda s: None)
    real, tries = press.typst.Compiler, []

    def stops(*args, **more):
        tries.append(1)
        if len(tries) <= stops.times:
            raise Panic("The global thread pool has not been initialized")
        return real(*args, **more)

    monkeypatch.setattr(press.typst, "Compiler", stops)
    stops.times = 1  # once: it is tried again, and nobody hears of it
    code, said = printed.kit("do", "service/2099-01-04-morning", "print", "--again", capsys=capsys)
    assert code == 0 and "stopped" not in said and len(tries) > 1, said
    tries.clear()
    stops.times = 10 ** 6
    printed.write("resources/make-bulletin/giving.md", "By the font.")
    code, said = printed.kit("go", capsys=capsys)
    assert code == 1 and "stopped twice, and not for anything in the bulletin: this machine has no thread to spare" in said and "The global thread pool" in said and "Traceback" not in said, said
    assert len(tries) == 2


def test_a_picture_that_cannot_be_read_is_said(tmp_path):
    (tmp_path / "logo.svg").write_text("not a picture", encoding="utf-8")
    with pytest.raises(SystemExit, match="The picture logo.svg cannot be read"):
        tool_file("make-bulletin", "press").as_picture(tmp_path / "logo.svg")


def test_a_hymn_by_its_number_and_its_first_line(tmp_path):
    """A parish whose people hold a hymn book asked for its hymns "by number and first line"."""
    service = {"date": "2027-01-03", "name": "Sung Eucharist", "lines": [
        {"label": "Hymn", "kind": "song", "title": "Nicaea", "hymnals": [{"book": "The Parish Hymnal", "number": 362}, {"book": "Another Book", "number": 12}],
         "song": {"verses": [{"name": "Verse 1", "text": "Holy, holy, holy! Lord God Almighty,\nEarly in the morning our song shall rise to Thee;"}]}},
        {"label": "Offertory hymn", "kind": "song", "title": "A Song With No Words Here"}]}
    text = text_of(whole(service), tmp_path, songs="first-line", hymnal="The Parish Hymnal")
    assert "Holy, holy, holy! Lord God Almighty" in text and "362" in text and "Early in the morning" not in text and "Nicaea" not in text and "Another Book" not in text
    assert "A Song With No Words Here" in text  # one whose words the church does not keep has its title, as before
    other = text_of(whole(service), tmp_path, songs="number", hymnal="The Parish Hymnal")
    assert "Nicaea" in other and "The Parish Hymnal 362" in other and "Lord God Almighty" not in other
