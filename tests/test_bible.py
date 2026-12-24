"""Finding Scripture references in transcripts, titles and descriptions."""

import pytest

from kit import bible
from kit.bible import find_refs, narrows, passage_refs, read_passage, written
from kit.details import parse_description


def labels(text, strict=False):
    return [r.label for r in find_refs(text, strict=strict)]


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Turn to Romans 8:28 with me", ["Romans 8:28"]),
        ("Matthew 12:15-21", ["Matthew 12:15-21"]),
        ("in Romans chapter 8, verse 28 through 30", ["Romans 8:28-30"]),
        ("Romans chapter eight verse twenty-eight", ["Romans 8:28"]),
        ("look at First Corinthians chapter 13", ["1 Corinthians 13"]),
        ("first John 4:7 says", ["1 John 4:7"]),
        ("Psalm 23 and Psalm 119:105", ["Psalm 23", "Psalm 119:105"]),
        ("as John 316 says", ["John 3:16"]),
        ("Judges 10:6-11:1", ["Judges 10:6-11:1"]),
        ("the sermon on the mount, Matthew 5-7", ["Matthew 5-7"]),
        ("Jude 17-25", ["Jude 1:17-25"]),
        ("John 18: 33-38", ["John 18:33-38"]),
        ("Matthew 5:38–48", ["Matthew 5:38-48"]),
        ("Romans 8, verse 1", ["Romans 8:1"]),
        ("Romans 8:28 and 2 Corinthians 5:17", ["Romans 8:28", "2 Corinthians 5:17"]),
        ("Ephesians 2, verses 8 and 9", ["Ephesians 2:8-9"]),
        ("I do want to read Matthew 28, 18 through 20.", ["Matthew 28:18-20"]),
        ("Romans 8, 12 people came", ["Romans 8"]),
    ],
)
def test_transcript_refs(text, expected):
    assert labels(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "John said to Mark that he would go",
        "the Acts 29 network",
        "Mark 5 times in your notes",
        "it was the job of every believer",
        "he acts like nothing happened",
        "I John saw these things",
        "Mark one day will understand",
    ],
)
def test_no_false_positives(text):
    assert labels(text) == []


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Rev 19:1-5", ["Revelation 19:1-5"]),
        ("Revelations 14:6-13", ["Revelation 14:6-13"]),
        ("Matthew 11-25-20", ["Matthew 11:25"]),
        ("Ephesians 3-14-19", ["Ephesians 3:14-19"]),
        ("2 John", ["2 John"]),
        ("Psalms 107:1-3", ["Psalm 107:1-3"]),
    ],
)
def test_strict_refs(text, expected):
    assert labels(text, strict=True) == expected


@pytest.mark.parametrize(
    "html,speaker,passage",
    [
        ("<p>John Smith - Matthew 12:15-21</p>", "John Smith", "Matthew 12:15-21"),
        ("<p>Matthew 15:32-39 - John Smith</p>", "John Smith", "Matthew 15:32-39"),
        ("<p>Ephesians 3:20</p><p>John Smith</p>", "John Smith", "Ephesians 3:20"),
        ("<p><strong>Pastor John Smith - Acts 7:9-22</strong></p>", "John Smith", "Acts 7:9-22"),
        ("<p>John Smith - A look at Matthew 2:13-23</p>", "John Smith", "Matthew 2:13-23"),
        ("<p>Chase Comeaux</p>", "Chase Comeaux", ""),
        ("<p>Mark Smith - Romans 5:6-8</p>", "Mark Smith", "Romans 5:6-8"),
        ("<p>Phil Jones - Revelation 20:15</p>", "Phil Jones", "Revelation 20:15"),
        ("<p>Mike Stewart - 1 Peter</p>", "Mike Stewart", "1 Peter"),
        ("", "", ""),
    ],
)
def test_parse_description(html, speaker, passage):
    got = parse_description(html)
    assert (got["speaker"], got["passage"]) == (speaker, passage)


def test_what_follows_the_speaker_and_passage_is_the_description():
    got = parse_description(
        "<p><strong>Chris Price - 1 Kings 19:1-18</strong></p><p>In this sermon on 1 Kings 19, "
        "we see Elijah's journey from fear and discouragement to restoration.</p>"
    )
    assert got["speaker"] == "Chris Price"
    assert got["passage"] == "1 Kings 19:1-18"
    assert got["description"].startswith("In this sermon on 1 Kings 19")


def test_period_between_chapter_and_verse():
    # Whisper often writes a period where a colon belongs.
    assert labels("as John 3.16 says, and Romans 8.34 too.") == ["John 3:16", "Romans 8:34"]
    assert labels("We read Acts 2. 16 people came.") == ["Acts 2"]
    assert labels("Look at Psalm 107.9-10 with me") == ["Psalm 107:9-10"]


def test_a_more_exact_passage_narrows_a_whole_chapter():
    assert narrows("Ephesians 6:10-20", "Ephesians 6")
    assert narrows("Romans 8:28", "Romans")
    assert narrows("Matthew 5:3-12", "Matthew 5-7")
    assert not narrows("Ephesians 5:1-2", "Ephesians 6")  # another chapter
    assert not narrows("Ephesians 6:10-20", "Ephesians 6:10-18")  # already has verses
    assert not narrows("Ephesians 6", "Ephesians 6")  # no more exact
    assert not narrows("Mark 4:1-34", "Ephesians 6")  # another book
    assert not narrows("", "Ephesians 6")


# --- A passage, read whole -------------------------------------------------------------------


def verses(passage: str, version: str = "bsb") -> list[str]:
    return [w["verse"] for w in bible.passage_words(passage, version)]


@pytest.mark.parametrize(
    "passage,given",
    [
        ("Isaiah 54:7-8, 10", "7 8 10"),
        ("Psalm 25:4-5, 6-7, 8-9", "4 5 6 7 8 9"),
        ("Romans 8:1, 3-4", "1 3 4"),
        ("John 1:(1\u20139) 10\u201318", " ".join(map(str, range(1, 19)))),
        ("Luke 2:1-3 [4-5], 7", "1 2 3 4 5 7"),
        ("Zep 2:3; 3:12-13", "3 3:12 13"),
        ("Ps 146:6-7, 8-9, 9-10", "6 7 8 9 10"),
        ("Exodus 12:1-2 and 11", "1 2 11"),
        ("1 John 1:9, 10-2:2", "9 10 2:1 2"),
        ("Psalm 104:33-34, 35b", "33 34 35"),
        ("Psalm 23:1-3a, 3b-4", "1 2 3 4"),
        ("Philippians 2:5f", "5 6"),
        ("Romans 8:38-end", "38 39"),
        ("Psalm 117, 134", "1 2 134:1 2 3"),
        ("Matthew 28, 18-20", "18 19 20"),
        ("Jude 3, 24-25", "3 24 25"),
        ("Romans 8:1, 3 John 4", "1 1:4"),
        ("I Cor. 13:12-13", "12 13"),
        ("1Cor 13:13", "13"),
        ("Romans 8:1 (KJV)", "1"),
        ("Romans 8:39; 16:27", "39 16:27"),
    ],
)
def test_every_range_of_a_passage_is_read(passage, given):
    assert verses(passage) == given.split()


@pytest.mark.parametrize(
    "passage,why",
    [
        ("Sirach 27:30-28:7", "names Sirach, which is not in the Bibles the kit carries"),
        ("Philippians 2:5ff", "does not say where it stops"),
        ("Romans 8:1; 3", 'Write "Romans 8:1, 3" or "Romans 8:1; Romans 3"'),
        ("Isaiah 54:7-8; 10", 'Write "Isaiah 54:7-8, 10" or'),
        ("Romans 8, 12-14", 'Write "Romans 8:12-14" or'),
        ("Romans 8:10-5", "runs backwards"),
        ("Matthew 11-25-20", "only dashes between"),
        ("Romans 8:3 4", "nothing that joins it"),
        ("Psalm 100 responsively", "'responsively'"),
        ("John 1:(1-9", "does not close it"),
        ("Psalm 25:4-", "no verse after it"),
        ("Psalm 151", "which has 150 chapters"),
        ("the usual", "does not begin with a book"),
    ],
)
def test_what_cannot_be_read_is_refused_with_the_reason(passage, why):
    with pytest.raises(ValueError, match=".*") as err:
        bible.passage_words(passage)
    assert why in str(err.value)
    assert passage_refs(passage) == []


def test_one_or_the_other_is_two_references_and_no_words_until_somebody_says_which():
    either = "Acts 10:34-43 or Isaiah 25:6-9"
    assert [r.label for r in read_passage(either).refs] == ["Acts 10:34-43", "Isaiah 25:6-9"]
    with pytest.raises(ValueError, match="does not say which is read"):
        bible.passage_words(either)


def test_words_that_are_not_just_what_the_reference_says_are_told():
    assert bible.passage_notes("Isaiah 54:7-8, 10") == []
    assert "does not have 17:21" in bible.passage_notes("Matthew 17:20-22")[0]
    assert "2:4a is part of a verse, and the whole verse is given" in bible.passage_notes("Genesis 1:1-2:4a")[0]
    assert "John 1:1-9 is in brackets" in bible.passage_notes("John 1:(1-9) 10-18")[0]
    assert "the whole of Jude" in bible.passage_notes("Jude 1")[0]


@pytest.mark.parametrize("passage", ["Isaiah 54:7-8, 10", "Genesis 1:1-2:4a", "Romans 8:28; 2 Corinthians 5:17", "Psalm 104:24-34, 35b",
                                     "Luke 1:46b-55", "Isaiah; Isaiah 1", "2 Peter 2:4-10; 2 Peter 2:4-10", "Matthew 5:1-12a; Matthew 6:1"])
def test_a_passage_is_written_as_it_was_read(passage):
    assert written(read_passage(passage).refs) == passage


@pytest.mark.parametrize(
    "text,passage",
    [
        ("John Smith - Isaiah 54:7-8, 10", "Isaiah 54:7-8, 10"),
        ("Psalm 25:4-5, 6-7, 8-9 | John Smith", "Psalm 25:4-5, 6-7, 8-9"),
        ("Romans 8:1, 3 Reasons for Hope", "Romans 8:1"),
        ("Romans 8:1-4, 12 May 2019", "Romans 8:1-4"),
        ("Romans 8:28 - 12/24", "Romans 8:28"),
        ("Romans 8:28 and Acts 2:1", "Romans 8:28; Acts 2:1"),
    ],
)
def test_a_title_or_a_description_keeps_every_range(text, passage):
    assert written(find_refs(text, strict=True)) == passage
    if "John Smith" in text:
        got = parse_description(text)
        assert (got["speaker"], got["passage"]) == ("John Smith", passage)
