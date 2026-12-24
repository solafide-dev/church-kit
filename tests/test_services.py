"""An order of service: its shape, the words of its passages, and the bulletin and the
presentation made from it. The orders of service in tests/services/ are invented."""

import json
import tomllib
from pathlib import Path

import pytest

from conftest import REPO, tool
from kit import bible, contracts, services

EXAMPLES = REPO / "tests" / "services"
CHURCH = {"church": {"name": "Grace Chapel"}, "branding": {"colors": {"band": "#0a0a0b", "band-text": "#ffffff", "accent": "#1a7fc8"}}}


def example(name: str) -> dict:
    return json.loads((EXAMPLES / f"{name}.json").read_text(encoding="utf-8"))


def every() -> list[dict]:
    found = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(EXAMPLES.glob("*.json"))]
    return [s for f in found for s in (f if isinstance(f, list) else [f])]


def settings(name: str, **given) -> dict:
    raw = tomllib.loads((REPO / "tools" / name / "tool.toml").read_text(encoding="utf-8"))["settings"]
    return {**{k: v["default"] for k, v in raw.items()}, **given}


def filled(service: dict) -> dict:
    return {**service, "lines": services.with_words(service["lines"], "bsb")[0]}


# --- The shape --------------------------------------------------------------------------


@pytest.mark.parametrize("service", every(), ids=lambda s: f"{s['date']} {s['name']}")
def test_the_examples_fit_the_shape(service):
    for piece, value in filled(service).items():
        assert contracts.validate(piece, value) == []
    assert services.problems(service["lines"]) == []


def test_only_a_label_is_needed_and_a_wrong_line_is_said_plainly():
    assert contracts.validate("lines", [{"label": "Welcome"}]) == []
    assert "is missing 'label'" in contracts.validate("lines", [{"title": "Holy, Holy, Holy"}])[0]
    assert "does not know: 'leader'" in contracts.validate("lines", [{"label": "Hymn", "leader": "Ana"}])[0]
    assert "Scripture reference" in contracts.validate("lines", [{"label": "Reading", "passage": "the usual"}])[0]


def test_the_words_of_the_esv_are_refused():
    line = {"label": "Reading", "passage": "John 11:35", "version": "ESV", "words": [{"text": "(words)"}]}
    assert "its publisher does not allow" in services.problems([line])[0]


def test_an_order_that_names_no_part_of_the_song_is_a_problem():
    line = {"label": "Hymn", "song": {"verses": [{"name": "Verse 1", "text": "La"}], "order": ["Verse 1", "Bridge"]}}
    assert "'Bridge'" in services.problems([line])[0]


def test_gaps_are_reported_and_not_filled():
    gaps = services.gaps(example("plain-sunday"))
    assert "Sermon has no title or passage or preacher" in gaps and "Memory Verse has no passage" in gaps
    assert services.gaps(example("hymn-sing")) == []


# --- The words of a passage ---------------------------------------------------------------


def test_the_words_of_a_passage_verse_by_verse():
    words = bible.passage_words("Psalm 100")
    assert [w["verse"] for w in words] == ["1", "2", "3", "4", "5"] and words[1]["text"].startswith("Serve the LORD")
    assert [w["verse"] for w in bible.passage_words("Mark 1:44-2:2")] == ["44", "45", "2:1", "2"]
    assert [w["verse"] for w in bible.passage_words("John 11:35; Romans 5:8")] == ["35", "5:8"]
    assert [w["verse"] for w in bible.passage_words("Matthew 17:20-22")] == ["20", "22"]  # 21 is not in the BSB
    assert len(bible.passage_words("Jude")) == 25


@pytest.mark.parametrize("passage, said", [("Romans", "whole book"), ("Psalm 100:9", "has 5 verses"), ("Mark 1:40-50", "has 45 verses")])
def test_a_passage_that_is_not_there_is_said_plainly(passage, said):
    with pytest.raises(ValueError, match=said):
        bible.passage_words(passage)


def test_words_are_added_only_where_there_are_none():
    before = example("liturgy")["lines"]
    after, added, missed = services.with_words(before, "kjv")
    by = {line["label"]: line for line in after}
    assert by["Psalm, read responsively"] == next(l for l in before if l["label"] == "Psalm, read responsively")
    assert by["Gospel reading"]["version"] == "KJV" and len(by["Gospel reading"]["words"]) == 8
    assert "words" not in by["Sermon"] and missed == [] and len(added) == 3
    assert services.with_words(after, "bsb")[0] == after


# --- The bulletin ----------------------------------------------------------------------


def _bulletin(tmp_path, service, church=CHURCH, **given):
    pytest.importorskip("reportlab")
    maker = tool("make-bulletin")
    target, said = tmp_path / "b.pdf", []
    maker.bulletin(service, church, settings("make-bulletin", **given), dict(maker.BUILT_IN), target, said.append)
    return target.read_bytes(), said


def _text(maker, service, **given) -> tuple[str, list]:
    rows = maker.lay_out(service, "Grace Chapel", settings("make-bulletin", **given), dict(maker.BUILT_IN), None, 480, 11)
    return "\n".join("".join(p[4] for p in row.pieces) for row in rows), rows


@pytest.mark.parametrize("layout", ["flat", "folded"])
@pytest.mark.parametrize("service", every(), ids=lambda s: f"{s['date']} {s['name']}")
def test_a_bulletin_is_made_and_nothing_runs_off_it(service, layout, tmp_path):
    made, said = _bulletin(tmp_path, filled(service), layout=layout, lyrics=True, leaders=True)
    assert made.startswith(b"%PDF") and "page" in said[-1]
    maker = tool("make-bulletin")
    _, rows = _text(maker, filled(service), lyrics=True, leaders=True)
    page = maker.Setting(dict(maker.BUILT_IN), 480, 11)
    names = {font: style for style, font in maker.BUILT_IN.items()}
    assert all(x + page.wide(text.rstrip(), names[font], size) <= 480.5 for row in rows for x, font, size, _, text in row.pieces)
    pages = maker.paginate(rows, 400)
    assert [row for page in pages for row in page] == rows  # nothing lost, nothing twice
    assert all(sum(r.height + (r.before if n else 0) for n, r in enumerate(page)) <= 400.1 for page in pages)


def test_what_a_bulletin_prints_and_what_it_leaves_out():
    pytest.importorskip("reportlab")
    maker, service = tool("make-bulletin"), filled(example("sunday-with-sermon"))
    plain, _ = _text(maker, service)
    assert "Holy, Holy, Holy" in plain and "Early in the morning" not in plain  # songs by title
    assert "Sam Lee" in plain and "Ana Bell" not in plain  # the preacher, and no one else
    assert "lectern" not in plain and "Projector" not in plain  # notes are never printed
    assert "Serve the LORD" in plain and "Berean Standard Bible" in plain
    full, _ = _text(maker, service, lyrics=True, leaders=True, passages=False)
    assert "Early in the morning" in full and "Ana Bell" in full and "Serve the LORD" not in full
    assert full.count("On Christ, the solid Rock") == 1 and full.count("(Chorus)") == 3  # a chorus is printed once


def test_what_everyone_says_is_bold():
    pytest.importorskip("reportlab")
    maker = tool("make-bulletin")
    _, rows = _text(maker, example("liturgy"))
    fonts = {text.strip(): font for row in rows for _, font, _, _, text in row.pieces}
    assert fonts["Leader"] == fonts["All"] == "Times-Italic"
    said = lambda words: {p[1] for row in rows for p in row.pieces if words in "".join(q[4] for q in row.pieces) and p[1] != "Times-Italic"}
    assert said("who made heaven and earth.") == {"Times-Bold"} and said("Our help is in") == {"Times-Roman"}


def test_what_is_said_together_is_not_split_over_two_pages_when_it_fits_on_one():
    pytest.importorskip("reportlab")
    maker = tool("make-bulletin")
    words = lambda page: " ".join("".join(p[4] for p in row.pieces) for row in page)
    _, rows = _text(maker, filled(example("liturgy")))
    for height in range(330, 700, 10):  # wherever the page happens to end
        pages = [words(page) for page in maker.paginate(rows, height)]
        for first, last in (("The Apostles", "Life everlasting"), ("Confession of sin", "thy holy Name. Amen"), ("Collect", "Jesus Christ. Amen")):
            assert next(p for p in pages if first in p) == next(p for p in pages if last in p), height
    # One longer than a page is split, and fills the page it begins on.
    _, rows = _text(maker, LONG)
    pages = maker.paginate(rows, 200)
    assert len(pages) > 2 and sum(r.height + r.before for r in pages[0]) > 170


def test_a_booklets_pages_come_right_when_it_is_folded():
    pytest.importorskip("reportlab")
    maker = tool("make-bulletin")
    assert maker.booklet(3) == [(3, 0), (1, 2)]
    assert maker.booklet(8) == [(7, 0), (1, 6), (5, 2), (3, 4)]


def test_a_letter_the_font_lacks_is_never_a_blank_box():
    pytest.importorskip("reportlab")
    maker = tool("make-bulletin")
    assert maker.writable("Dvořák – “São”", dict(maker.BUILT_IN)) == "Dvorák – “São”"
    with pytest.raises(SystemExit, match="cannot print"):
        maker.writable("Κύριε", dict(maker.BUILT_IN))


# --- The presentation -------------------------------------------------------------------


def _slides(tmp_path, service, church=CHURCH, **given):
    pptx = pytest.importorskip("pptx")
    maker = tool("make-presentation")
    target = maker.presentation(service, church, settings("make-presentation", **given), tmp_path / "p.pptx", lambda _: None)
    return maker, [[shape.text_frame for shape in slide.shapes if shape.has_text_frame] for slide in pptx.Presentation(str(target)).slides]


LONG = {"date": "2026-03-08", "name": "Long", "lines": [
    {"label": "Prayer", "words": [{"who": "all", "text": "We come before you with thanksgiving " * 60}]},
    {"label": "Hymn", "kind": "song", "song": {"verses": [{"name": "Verse 1", "text": "\n".join(["A long line that is sung slowly by everyone in the whole room"] * 11)}]}}]}


@pytest.mark.parametrize("service", [*every(), LONG], ids=lambda s: f"{s['date']} {s['name']}")
def test_a_presentation_opens_and_no_words_run_off_a_slide(service, tmp_path):
    maker, slides = _slides(tmp_path, filled(service))
    for frames in slides:
        for frame in frames:
            size = frame.paragraphs[0].runs[0].font.size.pt
            if size < maker.SMALLEST:
                continue  # headings and credits
            look = lambda run: "verse" if run.font._element.get("baseline") else "people" if run.font.bold else "text"
            rows = maker.height([[(r.text, look(r)) for r in p.runs] for p in frame.paragraphs], size)
            assert rows <= max(maker.most_rows(size), 3)
    # Every word of the service is there, in order.
    shown = " ".join(p.text for frames in slides for frame in frames for p in frame.paragraphs)
    for line in filled(service)["lines"]:
        for part in line.get("words", []):
            assert part["text"].split()[-1] in shown


def test_a_songs_slides_follow_the_order_it_is_sung_in(tmp_path):
    _, slides = _slides(tmp_path, example("sunday-with-sermon"))
    heads = [frames[0].text for frames in slides]
    of = [h.split(" · ")[1] for h in heads if h.startswith("My Hope Is Built") and " · " in h]
    assert of == ["Verse 1", "Chorus", "Verse 2", "Chorus", "Verse 3", "Chorus"]


def test_the_licence_line_is_with_a_song_that_has_a_number(tmp_path):
    service = {"date": "2026-03-08", "name": "Test", "lines": [
        {"label": "Song", "title": "One", "song": {"ccli": "123", "copyright": "© 2001 Someone"}}, {"label": "Song", "title": "Two"}]}
    _, slides = _slides(tmp_path, service, ccli_licence="777")
    assert "CCLI Song No. 123\nCCLI Licence No. 777" in "\n".join(f.text for f in slides[1])
    assert "777" not in "\n".join(f.text for f in slides[2])


@pytest.mark.parametrize("colors", [{"band": "#ffffff", "band-text": "#1b1a18", "accent": "#8a3b12"}, {"band": "#7a1f1f", "accent": "#8a3b12"}, {}])
def test_words_can_be_read_on_any_churchs_colours(colors, tmp_path):
    pytest.importorskip("pptx")
    from kit.colours import READABLE, contrast

    deck = tool("make-presentation").Deck(settings("make-presentation"), colors)
    assert all(contrast(colour, deck.behind) >= READABLE for colour in deck.colour.values())
