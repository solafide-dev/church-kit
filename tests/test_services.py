"""An order of service: its shape, the words of its passages, and the bulletin and the
presentation made from it. The orders of service in tests/services/ are invented."""

import json
import tomllib
from pathlib import Path

import pytest

from conftest import file, end, put_places, REPO, places, tool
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
    return services.whole({**service, "passage_words": services.find_words(service["lines"], "bsb")[0]})


# --- The shape --------------------------------------------------------------------------


@pytest.mark.parametrize("service", every(), ids=lambda s: f"{s['date']} {s['name']}")
def test_the_examples_fit_the_shape(service):
    for piece, value in {**service, **({"passage_words": found} if (found := services.find_words(service["lines"], "bsb")[0]) else {})}.items():
        assert contracts.validate(piece, value) == []
    assert services.problems(service["lines"]) == []


def test_only_a_label_is_needed_and_a_wrong_line_is_said_plainly():
    assert contracts.validate("lines", [{"label": "Welcome"}]) == []
    assert "is missing 'label'" in contracts.validate("lines", [{"title": "Holy, Holy, Holy"}])[0]
    assert "does not know: 'leader'" in contracts.validate("lines", [{"label": "Hymn", "leader": "Ana"}])[0]
    assert "Scripture reference: 'the usual' does not begin with a book" in contracts.validate("lines", [{"label": "Reading", "passage": "the usual"}])[0]


def test_a_songs_parts_are_headed_one_way():
    assert [services.part_name(n) for n in ("VERSE 1", "PRE-CHORUS", "chorus", "Verse 2 ", "THE LORD'S PRAYER")] == [
        "Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "The Lord's Prayer"]
    song = {"verses": [{"name": "VERSE 1", "text": "La"}, {"name": "Chorus", "text": "Lo"}], "order": ["Verse 1", "CHORUS", "verse 1"]}
    assert [(v["name"], again) for v, again in services.sung(song)] == [("Verse 1", False), ("Chorus", False), ("Verse 1", True)]
    assert services.problems([{"label": "Song", "song": song}]) == []


def test_what_is_not_known_of_whose_a_song_is():
    song = lambda title, **more: {"label": title, "kind": "song", "title": title, "song": {"verses": [{"name": "Verse 1", "text": "La"}], **more}}
    service = {"lines": [song("Old", copyright="Public domain"), song("New", copyright="2020 A Publisher")]}
    assert services.rights(service, "1234567", "x") == []
    assert ["No licence number" in line for line in services.rights(service, "", "config/make-presentation.toml")] == [True]
    assert services.rights({"lines": [song("Old", copyright="Public Domain")]}, "", "x") == []  # none is needed
    service["lines"] += [song("Unsaid"), {"label": "Wordless", "kind": "song"}]
    said = services.rights(service, "1234567", "x")
    assert len(said) == 1 and '"Unsaid"' in said[0] and "Wordless" not in said[0] and "New" not in said[0]


def test_the_words_of_the_esv_are_refused():
    line = {"label": "Reading", "passage": "John 11:35", "version": "ESV", "words": [{"text": "(words)"}]}
    assert "its publisher does not allow" in contracts.validate("lines", [line])[0]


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


def test_words_are_found_only_for_a_passage_that_has_none():
    service = example("liturgy")
    found, missed = services.find_words(service["lines"], "kjv")
    assert list(found) == ["1 John 1:8-9", "Mark 1:1-8", "2 Corinthians 13:14"] and missed == []
    by = {line["label"]: line for line in services.whole({**service, "passage_words": found})["lines"]}
    assert by["Psalm, read responsively"] == next(l for l in service["lines"] if l["label"] == "Psalm, read responsively")
    assert by["Gospel reading"]["version"] == "KJV" and len(by["Gospel reading"]["words"]) == 8
    assert "words" not in by["Sermon"]  # the same passage, shown as a reference


def test_a_reading_whose_words_are_missing_or_not_what_it_says_is_told():
    lines = [{"label": "First reading", "passage": "Sirach 27:30-28:7"}, {"label": "Gospel", "passage": "Matthew 17:20-22"},
             {"label": "Psalm", "passage": "Psalm 25:4-5, 6-7, 8-9"}]
    found, said = services.find_words(lines, "bsb")
    assert [w["verse"] for w in found["Psalm 25:4-5, 6-7, 8-9"]["words"]] == ["4", "5", "6", "7", "8", "9"]
    assert "First reading has no words, because" in said[0] and "Gospel (Matthew 17:20-22)" in said[1] and len(said) == 2


def test_a_songs_own_words_stand_over_those_found():
    song = lambda text: {"verses": [{"name": "Verse 1", "text": text}]}
    service = {"lines": [{"label": "Song", "kind": "song", "title": "A", "song": {"key": "G"}}, {"label": "B", "kind": "song", "song": song("ours")}],
               "song_words": {"A": {"key": "D", **song("found")}, "B": song("found")}}
    a, b = services.whole(service)["lines"]
    assert a["song"] == {"key": "G", **song("found")} and b["song"] == song("ours")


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
        assert len(pages[-1]) > 1, height  # the last page is never the translation's name alone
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
    assert maker.most_rows(maker.SIZE) == maker.most_rows(maker.SMALLEST) == 7
    # Every word of the service is there, in order.
    shown = " ".join(p.text for frames in slides for frame in frames for p in frame.paragraphs)
    for line in filled(service)["lines"]:
        for part in line.get("words", []):
            assert part["text"].split()[-1] in shown


def test_a_sentence_longer_than_a_slide_is_cut_at_a_comma(tmp_path):
    _, slides = _slides(tmp_path, example("liturgy"))
    collect = [frames[1].text for frames in slides if frames[0].text.startswith("Collect")]
    assert len(collect) > 1 and all(text.rstrip()[-1] in ",:." for text in collect)


def test_a_verse_is_divided_evenly():
    pytest.importorskip("pptx")
    maker = tool("make-presentation")
    assert maker.evenly([1] * 4, 1, 7) == [] and maker.evenly([1] * 8, 2, 7) == [4]
    assert maker.evenly([2, 2, 2, 1, 1], 2, 7) == [2]  # not seven rows and one
    assert maker.evenly([2, 2, 1, 1, 2], 2, 7) == [2]  # where a couplet ends
    assert maker.evenly([5, 5, 5], 2, 7) is None
    slides = maker.sung("Holy, holy, holy! All the saints adore Thee,\n" * 2, maker.SIZE)
    assert ["".join(t for t, _ in row) for row in slides[0]][:2] == ["Holy, holy, holy!", "All the saints adore Thee,"]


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


# --- From start to finish ---------------------------------------------------------------


def begin(church, capsys, service: dict, flow: str = "service", *more: str) -> tuple[int, str]:
    """Hand a service in the way an agent does: ask for the job, answer it, run it again."""
    given = ("start", flow, "--date", service["date"], *more)
    if not (church.home / "work/_kit/read/answer.json").exists():  # one that was refused is still there to correct
        code, said = church.kit(*given, capsys=capsys)
        assert code == 1 and "the agent's" in said, said
    church.write("work/_kit/read/answer.json", json.dumps(service))
    return church.kit(*given, capsys=capsys)


def set_up(church, flow: str = "service", source: str = "planner") -> None:
    church.write(".gitignore", "work/\n")
    text = (REPO / "flows/examples/service.toml").read_text(encoding="utf-8")
    if source == "person":  # as the note on its first step says
        head, tail = text.split("[steps.songs]")
        text = head.replace("service-from-planner", "service-from-a-person") + "[steps.passages]" + tail.split("[steps.passages]")[1].replace('after = ["songs"]', 'after = ["read"]')
    church.flow(flow, text)
    church.write("config/churchtrac.toml", 'way = "website"\n[setup]\nread_once = true\n')


def test_the_example_flow_from_the_planner_to_a_yes(church, capsys):
    pytest.importorskip("reportlab")
    pytest.importorskip("pptx")
    set_up(church)
    service = {**example("sunday-with-sermon"), "source": {"id": "41"}}
    for line in service["lines"]:  # as a planner gives it: the songs' words are in its library
        line.pop("song", None)
    code, said = begin(church, capsys, service)
    assert code == 0 and "1 new" in said, said
    job = (church.home / "work/_kit/read/job.md").read_text(encoding="utf-8")
    assert "names of this church's services there: (none named). Where none" in job
    record, = church.records.every(on="service")
    record["from"]["fetched"] = church.records.now()
    who = church.records.ref(record)
    assert record["from"] == {**record["from"], "at": "churchtrac", "id": "41"}
    code, said = church.kit("do", who, "songs", capsys=capsys)
    job = (church.home / "work" / who / "songs/job.md").read_text(encoding="utf-8")
    assert "Never write a song's words from memory" in job
    title = next(line["title"] for line in service["lines"] if line.get("kind") == "song")
    wordless = [line["title"] for line in service["lines"] if line.get("kind") == "song"][1]
    church.write(f"work/{who}/songs/answer.json", json.dumps({"song_words": {
        title: {"verses": [{"name": "VERSE 1", "text": "From the library"}]}, wordless: {"composers": "A Writer", "ccli": "123"}}}))
    assert church.kit("do", who, "songs", capsys=capsys)[0] == 0
    code, said = church.kit("go", capsys=capsys)
    assert code == 0, said
    record, = church.records.every(on="service")
    assert record["lines"] == service["lines"] and record["passage_words"]  # the copy is as it was read
    folder = church.home / "work" / who
    assert (folder / file(record, "bulletin")["file"]).read_bytes()[:4] == b"%PDF"
    pptx = __import__("pptx").Presentation(folder / file(record, "presentation")["file"])
    assert "From the library" in " ".join(s.text_frame.text for slide in pptx.slides for s in slide.shapes if s.has_text_frame)
    shown = " ".join(s.text_frame.text for slide in pptx.slides for s in slide.shapes if s.has_text_frame)
    assert "A Writer" in shown and "VERSE" not in shown
    asked = church.kit("next", capsys=capsys)[1]
    for line in (f'tell them as you ask: The song "{wordless}" has no words', f'No copyright line is shown with "{title}"', "No licence number"):
        assert line in asked and line.removeprefix("tell them as you ask: ") in said, asked
    assert asked.count(f'The song "{wordless}"') == 1 and "tell them" in church.kit("do", who, "approve", capsys=capsys)[1]
    assert church.kit("pass", who, "approve", "--by", "the elder", capsys=capsys)[0] == 0
    code, said = church.kit("check", capsys=capsys)
    assert code == 0, said


def test_a_plan_that_changed_is_made_again_and_approved_again(church, capsys):
    pytest.importorskip("reportlab")
    pytest.importorskip("pptx")
    set_up(church, source="person")
    service = example("two-in-a-day")[1]
    begin(church, capsys, service)
    church.kit("go", capsys=capsys)
    record, = church.records.every(on="service")
    who = church.records.ref(record)
    bulletin = church.home / "work" / who / file(record, "bulletin")["file"]
    before = bulletin.read_bytes()
    assert church.kit("pass", who, "approve", "--by", "the elder", capsys=capsys)[0] == 0
    psalm = next(line for line in service["lines"] if line.get("passage"))
    psalm["passage"] = "Psalm 117"
    code, said = begin(church, capsys, service)
    assert code == 0 and "1 updated" in said, said
    said = church.kit("next", capsys=capsys)[1]
    assert "again" in said and "passages" in said, said
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and "bulletin" in said, said
    record, = church.records.every(on="service")
    assert "Psalm 117" in record["passage_words"] and bulletin.read_bytes() != before
    said = church.kit("next", capsys=capsys)[1]
    assert "ready   approve" in said, said


def test_a_service_with_a_sermon_not_begun_is_mentioned(church, capsys):
    set_up(church, source="person")
    begin(church, capsys, {**example("sunday-with-sermon"), "date": "2099-03-08"})
    said = church.kit("next", capsys=capsys)[1]
    assert "no sermon is begun" in said and "2099-03-08" in said, said
    church.sermon("2099-03-08-peace", date="2099-03-08")
    assert "no sermon is begun" not in church.kit("next", capsys=capsys)[1]


def test_the_flow_from_a_person_and_a_wrong_line_is_refused(church, capsys):
    pytest.importorskip("reportlab")
    pytest.importorskip("pptx")
    set_up(church, source="person")
    service = example("liturgy")
    code, said = begin(church, capsys, {**service, "lines": [{"title": "Holy, Holy, Holy"}]})
    assert code == 1 and "is missing 'label'" in said and "Correct it in" in said and church.records.every(on="service") == []
    code, said = begin(church, capsys, service)
    assert code == 0, said
    code, said = church.kit("go", capsys=capsys)
    record, = church.records.every(on="service")
    assert code == 0 and file(record, "bulletin") and file(record, "presentation") and "from" not in record, said


DETAILS = """title = "Sunday"
expects = ["date"]
[steps.details]
tool = "details-from-service"
"""


def test_a_sermons_details_come_from_the_service_on_its_date(church, capsys):
    line = lambda title: {"label": "Sermon", "kind": "sermon", "title": title, "passage": "John 10:1-18", "led_by": "Sam Lee"}
    set_up(church, source="person")
    flow = church.flows.get("service")
    church.flow("sunday", DETAILS)
    put = lambda name, *lines: church.runner.take_things(flow, [{"pieces": {"date": "2026-03-08", "name": name, "lines": list(lines)}}])
    church.sermon("2026-03-08", flow="sunday", title=None, speaker="The guest")
    church.records.save(church.records.Record({k: v for k, v in church.records.read("2026-03-08").items() if v is not None}, {"flows": {"sunday": {}}}))
    sermon = lambda: church.records.every()[0]
    said = church.kit("do", "2026-03-08", "details", capsys=capsys)[1]
    assert "no order of service on 2026-03-08" in said and "title" not in sermon()
    code, said = church.kit("go", capsys=capsys)
    assert code == 0, said  # waiting is not a failure
    put("Hymn sing", {"label": "Song", "kind": "song"})
    put("Morning worship", line("The Good Shepherd"))
    put("Evening worship", line("The Door"))
    said = church.kit("do", "2026-03-08", "details", capsys=capsys)[1]
    assert "Evening worship, Morning worship. Ask the church which" in said and "Sam Lee" not in said and "The Door" not in said, said
    assert church.kit("use", "details-from-service", "2026-03-08", "--service", "Morning worship", capsys=capsys)[0] == 0
    assert church.kit("do", sermon()["id"], "details", capsys=capsys)[0] == 0
    record = sermon()
    assert (record["title"], record["passage"]) == ("The Good Shepherd", "John 10:1-18")
    assert record["speaker"] == "The guest"  # a person's word stands


FOLLOWS = """title = "Sunday"
expects = ["date"]
[steps.details]
tool = "details-from-service"
[steps.slide]
tool = "slide-plain"
[steps.approve]
pause = "The pastor looks at the slide."
after = ["slide"]
[steps.done]
pause = "It is used."
after = ["approve"]
"""


def test_a_changed_sermon_line_changes_the_sermon_until_it_is_posted_or_finished(church, capsys):
    import shutil

    line = lambda title, who: {"label": "Sermon", "kind": "sermon", "title": title, "passage": "John 10:1-18", "led_by": who}
    set_up(church, source="person")
    flow = church.flows.get("service")
    church.flow("sunday", FOLLOWS)
    put = lambda name, title, who="Sam Lee": church.runner.take_things(
        flow, [{"pieces": {"date": "2026-03-08", "name": name, "lines": [{"label": "Welcome"}, line(title, who)]}}])
    church.records.save(church.records.Record({"id": "2026-03-08-sermon", "type": "sermon", "date": "2026-03-08"}, {"flows": {"sunday": {}}}))
    sermon = lambda: church.records.every()[0]
    states = lambda: {s: w["state"] for s, w in church.flows.state(church.flows.get("sunday"), sermon()).items()}
    put("Morning worship", "The Good Shepherd")
    assert church.kit("go", "2026-03-08", capsys=capsys)[0] == 0
    church.kit("pass", "2026-03-08", "approve", "--by", "the pastor", capsys=capsys)
    assert states() == {"details": "done", "slide": "done", "approve": "done", "done": "ready"}
    slide = lambda: (church.home / "data" / sermon()["picture"]["file"]).read_bytes()
    first = slide()

    # Another service that day, and another line of this one, change nothing.
    put("Evening worship", "The Door", "Ruth Cole")
    record, = [r for r in church.records.every(on="service") if r["name"] == "Morning worship"]
    record["lines"][0]["label"] = "Greeting"
    church.records.save(record)
    assert states()["details"] == "done"

    # The line changes so far that the other service's is nearer: it is still the first one's.
    put("Morning worship", "One Flock", "Ruth Cole")
    said = church.kit("next", capsys=capsys)[1]
    assert "order of service changed since this was done" in said and states()["approve"] == "waiting", said
    assert church.kit("go", "2026-03-08", capsys=capsys)[0] == 0
    assert (sermon()["title"], sermon()["speaker"]) == ("One Flock", "Ruth Cole") and slide() != first
    assert states() == {"details": "done", "slide": "done", "approve": "ready", "done": "waiting"}

    # On a machine that does not have the service, nothing is out of date.
    kept, away = church.home / "data/services", church.home / "elsewhere"
    shutil.move(kept, away)
    assert states()["details"] == "done"
    shutil.move(away, kept)

    # A person's word stands, and what the line says of the rest is taken.
    church.kit("set", "2026-03-08", "title", "He Lays Down His Life", capsys=capsys)
    put("Morning worship", "The Hireling", "Ana Bell")
    church.kit("go", "2026-03-08", capsys=capsys)
    assert (sermon()["title"], sermon()["speaker"]) == ("He Lays Down His Life", "Ana Bell")

    # Posted, it is left as it is, and that is said.
    posted = sermon()
    put_places(posted, {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}})
    church.records.save(posted)
    put("Morning worship", "The Hireling", "Tom Reed")
    assert states()["details"] == "done" and "posted already" in church.kit("show", "2026-03-08", capsys=capsys)[1]
    # So is one that has finished.
    for part in ("media.youtube", "posts.youtube"):
        church.records.take_off(posted, part)
    end(posted, at=church.records.now())
    church.records.save(posted)
    assert states()["details"] == "done" and "finished its flow" in church.kit("show", "2026-03-08", capsys=capsys)[1]
    church.kit("go", capsys=capsys)
    assert sermon()["speaker"] == "Ana Bell"
