"""read-transcript: the answer is read strictly. A title may be trimmed but not reworded,
a time must be one that was shown, and a new title is kept only when the church asked for
one to be written."""

import pytest

from conftest import SEGMENTS, gave, tool

rt = tool("read-transcript")
details_from_output, split_tags, sermon_bounds = rt.details_from_output, rt.split_tags, rt.sermon_bounds


def test_title_is_trimmed_and_anchor_read():
    text = "Title: How to Defend Yourself Against Spiritual Attacks\nAnchor: Ephesians 6:10-18\nMain: Prayer"
    out = details_from_output(text, "How to Defend Yourself Against Spiritual Attacks (Ephesians 6)")
    assert out == {"title": "How to Defend Yourself Against Spiritual Attacks", "anchor": "Ephesians 6:10-18"}


def test_topical_sermon():
    assert details_from_output("Title: Rest\nAnchor: topical\n", "Rest") == {"topical": True}


def test_a_rewritten_title_is_refused():
    # The reader may remove words, never add or change them.
    assert "title" not in details_from_output("Title: Finding True Rest in God", "The Formula for Rest")


def test_an_anchor_that_is_not_a_reference_is_dropped():
    assert details_from_output("Anchor: the armour of God", "Any") == {}


def test_summary_is_split_before_the_title_line():
    summary, tags = split_tags("A summary.\n\nTitle: Rest\nAnchor: topical\nMain: Prayer")
    assert summary == "A summary." and tags.lstrip().startswith("Title:")


def test_a_title_read_from_the_picture_replaces_the_given_one():
    text = "Title: Worship Service\nPicture title: The Merciful King\nAnchor: Matthew 20:29-34"
    out = details_from_output(text, "Worship Service - Matthew 20:29-34 - Nov. 15, 2026", with_picture=True)
    assert out == {"title": "The Merciful King", "title_from": "picture", "anchor": "Matthew 20:29-34"}


def test_no_picture_title_keeps_the_trimmed_title():
    text = "Title: Christmas Letters\nPicture title: none\nAnchor: topical"
    out = details_from_output(text, "Worship Service - Christmas Letters (1 John)", with_picture=True)
    assert out == {"title": "Christmas Letters", "topical": True}


def test_a_picture_title_is_ignored_when_no_picture_was_shown():
    out = details_from_output("Title: Rest\nPicture title: Something Else\nAnchor: topical", "Rest")
    assert out == {"topical": True}


def test_a_title_is_written_only_when_none_was_given_and_the_church_asked():
    text = "Title: Children, Obey Your Parents\nAnchor: Colossians 3:20"
    assert "title" not in details_from_output(text, "")  # nobody asked: the sermon waits for a person
    out = details_from_output(text, "", write=True)
    assert out["title"] == "Children, Obey Your Parents" and out["title_from"] == "transcript"
    assert "title" not in details_from_output("Title: none", "", write=True)
    # A sermon that came with a title keeps it, whatever the setting.
    assert "title" not in details_from_output("Title: Something New", "The Formula for Rest", write=True)


def test_sermon_bounds_must_be_times_that_were_shown():
    said = [[0.0, 4.0, "a"], [95.2, 99.0, "b"], [200.0, 203.0, "c"], [1684.6, 1690.0, "d"], [4373.1, 4380.4, "e"], [5070.0, 5078.0, "f"]]
    assert sermon_bounds("Anchor: topical\nSermon: 28:04 | 1:12:53", said, 5079) == {"start": 1684, "end": 4380.4}
    assert sermon_bounds("Sermon: [28:04] | end", said, 5079.4) == {"start": 1684, "end": 5079}
    assert sermon_bounds("Sermon: (28:04) | (1:12:53).", said, 5079) == {"start": 1684, "end": 4380.4}
    assert sermon_bounds("Sermon: 0:00 | 1:35", said, 5079) == {"start": 0, "end": 99.0}
    assert sermon_bounds("Sermon: none", said, 5079) is None
    for line, why in (("28:05 | 1:12:53", 'no sentence begins at 28:05. The nearest: 1:35 "b"; 3:20 "c"; 28:04 "d".'), ("28:04 | 1:13:00", 'no sentence begins at 1:13:00'),
                      ("1:12:53 | 28:04", "end before it begins"), ("28:04", "two times"), ("28:04 | the end", "not a time such as"),
                      ("28:05 | end", "no sentence begins at 28:05")):
        with pytest.raises(rt.Refused) as refused:
            sermon_bounds(f"Sermon: {line}", said, 5079)
        assert why in " ".join(refused.value.reasons)
    assert sermon_bounds("Main: Prayer", said, 5079) is None


def a_service() -> list[list]:
    """The welcome, a prayer and the notices are seconds away from the sermon on each side."""
    teaching = [[20.5 + 8 * n, 27.5 + 8 * n, f"The shepherd knows his sheep, point {n}."] for n in range(50)]
    return [[0.0, 4.0, "Good morning and welcome."], [5.0, 9.0, "Lord, meet with us. Amen."], [10.0, 14.0, "Lunch is at noon."],
            [16.3, 20.0, "Turn with me to John 10."], *teaching,
            [420.9, 424.0, "Let us pray."], [424.5, 429.0, "Father, keep us."], [429.2, 430.4, "Amen."],
            [431.9, 434.0, "Thank you, John."], [434.5, 440.0, "The offering is next."]]


def test_a_whole_service_is_cut_at_the_sentence(church, capsys):
    church.flow("read", 'title = "Read"\nexpects = ["transcript"]\n[steps.read]\ntool = "read-transcript"\nwith = { whole_service = true }\n')
    record = church.sermon(flow="read")
    church.records.put(record, "transcript", {"model": "test", "duration": 441.0, "segments": a_service()}, by="tool", tool="transcribe")
    church.records.save(record)
    church.kit("do", record["id"], "read", capsys=capsys)
    job = church.home / "work" / record["id"] / "read" / "job.md"
    text = job.read_text(encoding="utf-8")
    assert "[0:00] Good morning and welcome." in text and "(0:16) Turn with me to John 10." in text and "(7:09) Amen." in text
    marker = church.text.clock(church.text.paragraphs(a_service())[1]["t"])
    answer = lambda line: job.with_name("answer.md").write_text(f"In this sermon we see the shepherd.\n\nMain: Grace\nSermon: {line}\n", encoding="utf-8")
    # The time the last sentence ends, where the job shows when it begins: nothing is saved, and the right one is named.
    answer("0:16 | 7:10")
    code, said = church.kit("do", record["id"], "read", capsys=capsys)
    assert code == 1 and '7:09 "Amen."' in said and "sermon_bounds '{" in said and not church.records.read(record["id"]).get("summary"), said
    job.with_name("answer.md").write_text(f"In this sermon we see the shepherd.\n\nMain: Grace\nSermon: 0:16 | 7:09\n"
                                          f"Section: Prayer | {marker} | 7:00 | how to pray\n", encoding="utf-8")
    code, said = church.kit("do", record["id"], "read", capsys=capsys)
    assert code == 0, said
    record = church.records.read(record["id"])
    assert church.records.get(record, "sermon_bounds") == {"start": 16, "end": 430.4}
    sermon = church.text.paragraphs(a_service(), church.text.within(a_service(), church.records.get(record, "sermon_bounds")))
    assert record["sections"][0]["start"] in [p["t"] for p in sermon]  # so the website shows it there
    cut = church.tool("cut-recording").shifted({"model": "test", "segments": a_service()}, 16, 430.4)["segments"]
    assert cut[0][2] == "Turn with me to John 10." and cut[-1] == [413.2, 414.4, "Amen."]


def test_a_wrong_time_from_a_program_costs_only_the_time(church, capsys, monkeypatch):
    """The agent corrects its answer (above). A program is not asked the same again."""
    church.flow("read", 'title = "Read"\nexpects = ["transcript", "recording"]\n[steps.read]\ntool = "read-transcript"\nwith = { whole_service = true }\n'
                '[steps.check]\npause = "Where."\nafter = ["read"]\n[steps.cut]\ntool = "cut-recording"\nafter = ["check"]\n')
    church.write("config/read-transcript.toml", 'answered_by = "gemini"\n')
    church.write("config/gemini.toml", 'way = "key"\n')
    record = church.sermon(flow="read")
    church.records.put(record, "transcript", {"model": "test", "duration": 441.0, "segments": a_service()}, by="tool", tool="transcribe")
    church.records.save(record)
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    church.tools._lacking.cache_clear()
    asked = []
    text = "In this sermon we see the shepherd.\n\nMain: Grace\nSermon: 0:16 | 7:10\n"
    monkeypatch.setattr(church.providers, "call", lambda *a, **k: asked.append(1) or {"text": text, "model": "m"})
    said = church.kit("go", capsys=capsys)[1]
    assert "no sentence begins at 7:10" in said and '7:09 "Amen."' in said, said
    assert f"uv run kit set {record['id']} sermon_bounds '{{\"start\": START, \"end\": END}}'" in said and "the rest was" in said, said
    church.kit("go", capsys=capsys)
    record = church.records.read(record["id"])
    assert len(asked) == 1 and record["summary"] == "In this sermon we see the shepherd." and record["topics"] and not church.records.has(record, "sermon_bounds")
    states = lambda: {s: w["state"] for s, w in church.flows.state(church.flows.get("read"), church.records.read(record["id"])).items()}
    assert states() == {"read": "done", "check": "ready", "cut": "waiting"}
    church.kit("set", record["id"], "sermon_bounds", '{"start": 16, "end": 430.4}', capsys=capsys)
    church.kit("go", capsys=capsys)
    assert len(asked) == 1 and states()["check"] == "ready"


def test_a_sermon_under_five_minutes_is_not_taken_and_the_kit_says_why(church, capsys):
    church.flow("read", 'title = "Read"\nexpects = ["transcript"]\n[steps.read]\ntool = "read-transcript"\nwith = { whole_service = true }\n')
    record = church.sermon(flow="read")
    church.records.put(record, "transcript", {"model": "test", "duration": 441.0, "segments": a_service()}, by="tool", tool="transcribe")
    church.records.save(record)
    answer = church.home / "work" / record["id"] / "read" / "answer.md"
    church.kit("do", record["id"], "read", capsys=capsys)
    answer.write_text("In this sermon we see the shepherd.\n\nMain: Grace\nSermon: 0:16 | 0:20\n", encoding="utf-8")
    code, said = church.kit("do", record["id"], "read", capsys=capsys)
    by_hand = f"uv run kit set {record['id']} sermon_bounds '{{\"start\": 16, \"end\": 27.5}}'"
    assert code == 0 and "under 5 minutes" in said and by_hand in said and not church.records.has(church.records.read(record["id"]), "sermon_bounds"), said
    # Once a person has given it, a wrong time in an answer stops nothing.
    church.kit("set", record["id"], "sermon_bounds", '{"start": 16, "end": 27.5}', capsys=capsys)
    church.kit("do", record["id"], "read", "--again", capsys=capsys)
    answer.write_text("In this sermon we see him.\n\nMain: Grace\nSermon: 0:16 | 0:26\n", encoding="utf-8")
    assert church.kit("do", record["id"], "read", capsys=capsys)[0] == 0
    assert church.records.get(church.records.read(record["id"]), "sermon_bounds") == {"start": 16, "end": 27.5}


def test_without_a_whole_service_only_paragraphs_have_times(church):
    segments = a_service()
    assert church.text.marked(segments).count("(") == 0
    assert church.text.marked(segments, sentences=True).count("(") == len(segments) - len(church.text.paragraphs(segments))


ANSWER = """In this sermon on John 10, we see the shepherd who knows his sheep.

Title: The Good Shepherd
Anchor: John 10:1-18
Main: Grace
Section: Prayer | [3:20] | [3:20] | how the sermon closes in prayer
"""


def test_the_whole_job_through_the_kit(church, capsys):
    """An agent's job is written, its answer is checked against the contract and saved."""
    church.flow("read", 'title = "Read"\nexpects = ["transcript"]\n[steps.read]\ntool = "read-transcript"\n')
    church.sermon(flow="read", transcript=True, title="The Good Shepherd (John 10)", passage="John 10")
    code, said = church.kit("do", "2026-03-08-the-good-shepherd", "read", capsys=capsys)
    job = church.home / "work" / "2026-03-08-the-good-shepherd" / "read" / "job.md"
    assert "Waiting." in said and job.exists()
    text = job.read_text(encoding="utf-8")
    assert "[1:10] The shepherd knows his sheep." in text and "- Grace (God's undeserved favour.)" in text
    job.with_name("answer.md").write_text(ANSWER, encoding="utf-8")
    code, said = church.kit("do", "2026-03-08-the-good-shepherd", "read", capsys=capsys)
    assert code == 0 and "summary: saved" in said
    record = church.records.read("2026-03-08-the-good-shepherd")
    assert record["summary"].startswith("In this sermon on John 10")
    assert record["topics"] == ["Grace"]
    assert record["passage"] == "John 10"  # a person gave it; the reader's narrower one does not replace a person's word
    assert record["title"] == "The Good Shepherd (John 10)"  # likewise
    assert gave(record, "summary")["by"] == "agent" and "title" not in record["sources"]
    assert church.flows.state(church.flows.get("read"), record)["read"]["state"] == "done"
