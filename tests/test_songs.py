"""The church's songs: words as they are typed, two that may be one, and how one is sung.
The words are in the public domain, or made up."""

import pytest

from kit import contracts, songs

ROCK = """The Solid Rock
V1, C, V2, Cx2, Tag

VERSE 1
My hope is built on nothing less
Than Jesus\u2019 blood and righteousness;

I dare not trust the sweetest frame,
But wholly lean on Jesus\u2019 name.

(Chorus)
On Christ, the solid Rock, I stand;
All other ground is sinking sand.

Verse2:
When darkness veils His lovely face,<br>I rest on His unchanging grace;

Tag
All other ground is sinking sand.
"""


def ids(typed):
    return [p["id"] for p in typed["parts"]]


def test_typed_words_become_parts_and_an_order():
    typed = songs.from_typed(ROCK, "The Solid Rock")
    assert ids(typed) == ["v1", "c", "v2", "t"]
    one, chorus, two, tag = typed["parts"]
    assert one == {"id": "v1", "kind": "verse", "number": 1, "breaks": [2], "lines": [
        "My hope is built on nothing less", "Than Jesus\u2019 blood and righteousness;", "I dare not trust the sweetest frame,", "But wholly lean on Jesus\u2019 name."]}
    assert chorus["kind"] == "chorus" and "number" not in chorus and two["lines"][1] == "I rest on His unchanging grace;" and tag["kind"] == "tag"
    assert typed["orders"] == [["v1", "c", "v2", "c", "c", "t"]]
    assert typed["beside"] == ["The Solid Rock"] and typed["said"] == []


@pytest.mark.parametrize("text, order, parts", [
    ("Verse 1\nOne\nChorus\nTwo\nVerse 2\nThree\nChorus", ["v1", "c", "v2", "c"], 3),  # a heading alone: again
    ("V1\nOne\nC\nTwo\nV2\nThree\nC\nTwo", ["v1", "c", "v2", "c"], 3),  # written out again
    ("1. One\n2. Two", None, 2),
    ("[Verse 1]\nOne\nBridge (x3)\nTwo", ["v1", "b", "b", "b"], 2),
    ("V1, PreC, C\nVerse 1\nOne\nPre-Chorus\nTwo\nChorus\nThree", ["v1", "p", "c"], 3),
    ("Intro, V1\nIntro\nLa\nVerse 1\nOne", ["intro", "v1"], 2),
])
def test_the_ways_churches_write_an_order(text, order, parts):
    typed = songs.from_typed(text)
    assert (typed["orders"] or [None])[0] == order and len(typed["parts"]) == parts and typed["said"] == []


def test_what_is_unclear_is_said_and_kept_and_never_guessed():
    two = songs.from_typed("V1, C, V1\nVerse 1\nOne\nChorus 1\nTwo\nChorus 2\nThree")
    assert two["orders"] == [] and two["beside"] == ["V1, C, V1"] and "'C' does not name one part" in two["said"][0]  # which chorus?
    missing = songs.from_typed("V1, B\nVerse 1\nOne\nVerse 2\nTwo")
    assert missing["orders"] == [] and "'B' does not name one part" in missing["said"][0]
    bare = songs.from_typed("One\nTwo\n\nThree")
    assert ids(bare) == ["part1", "part2"] and all("kind" not in p for p in bare["parts"]) and "no part has a heading" in bare["said"][0]
    same = songs.from_typed("Verse 2\nOne\nVerse 2\nTwo")
    assert ids(same) == ["v2", "v2-2"] and "two parts are headed" in same["said"][0]


def test_chords_are_kept_beside_the_words():
    typed = songs.from_typed("Verse 1\nG        D/F#\nMy hope is built\nOn [C]nothing [G]less")
    part = typed["parts"][0]
    assert part["lines"] == ["My hope is built", "On nothing less"]
    assert part["chords"] == ["[G]My hope i[D/F#]s built", "On [C]nothing [G]less"]


def test_a_song_from_a_planning_system_keeps_everything_it_had():
    song, said = songs.from_planner({"title": "The Solid Rock", "lyrics": ROCK, "key": "G,C", "tempo": "72", "composers": "Edward Mote", "copyright": "Public Domain",
                                     "ccli": "none", "notes": "Slowly.", "tags": ["Hope"], "links": ["https://example.org/a"], "files": [{"name": "chart.pdf", "id": "7"}]}, "churchtrac")
    assert said == [] and song["arrangements"] == [{"id": "main", "order": ["v1", "c", "v2", "c", "c", "t"], "key": "G,C", "tempo": 72}]
    assert song["authors"] == [{"name": "Edward Mote", "role": "unknown"}] and "ccli" not in song
    assert song["files"] == [{"name": "chart.pdf", "id": "7", "at": "churchtrac"}] and song["links"] == [{"url": "https://example.org/a"}]
    for kept in ("Slowly.", "CCLI: none", "Tags: Hope", "The Solid Rock"):
        assert kept in song["notes"]
    for piece, value in song.items():
        assert piece == "notes" or contracts.validate(piece, value) == [], piece
    assert songs.problems(song) == []


def song(name, title, *parts, **more):
    return {"id": name, "title": title, "parts": [{"id": f"v{n}", "kind": "verse", "number": n, "lines": [p]} for n, p in enumerate(parts, 1)], **more}


ONE = "My hope is built on nothing less than Jesus' blood and righteousness"
TWO = "When darkness veils His lovely face I rest on His unchanging grace"
THREE = "When He shall come with trumpet sound oh may I then in Him be found"
OTHER = "Come Thou fount of every blessing tune my heart to sing Thy grace"


@pytest.mark.parametrize("other, why", [
    (song("b", "Solid Rock (Live)", TWO.upper() + "!", ONE), "the same title and the same words"),
    (song("b", "My Hope Is Built", ONE, TWO), "nearly the same words, under two titles"),
    (song("b", "Hope Medley", ONE, TWO, THREE, OTHER, OTHER.replace("o", "a"), OTHER.replace("e", "i")), "the words of one are in the other"),
    (song("b", "The Solid Rock", OTHER), "the same title, and different words"),
    ({"id": "b", "title": "The Solid Rock"}, "no words in one of them"),
    ({"id": "b", "title": "Another", "ccli": "123"}, "the same CCLI number, 123"),
    ({"id": "b", "title": "Another", "hymnals": [{"book": "red hymnal", "number": "9"}]}, "the same number in the same hymnal"),
])
def test_two_that_may_be_one_are_found_with_the_reason(other, why):
    rock = song("a", "The Solid Rock", ONE, TWO, ccli="123", hymnals=[{"book": "Red Hymnal", "number": "9"}])
    (a, b, said), = songs.alike([rock, other])
    assert (a["id"], b["id"]) == ("a", "b") and why in said
    assert songs.alike([{**rock, "apart": ["b"]}, other]) == []  # a person has said
    assert songs.alike([rock, other], new=[]) == [] and len(songs.alike([rock, other], new=[other])) == 1


def test_two_songs_that_have_nothing_in_common_are_not_asked_about():
    assert songs.alike([song("a", "The Solid Rock", ONE), song("b", "Come Thou Fount", OTHER)]) == []


def test_differences_name_the_parts_and_never_the_words():
    a, b = song("a", "The Solid Rock", ONE, TWO, ccli="1"), song("b", "Solid Rock", ONE, THREE)
    told = " | ".join(songs.differences(a, b))
    assert "Verse 2 of a and Verse 2 of b" in told and "CCLI number: 1, and none" in told and "darkness" not in told


def test_how_a_song_is_sung_and_whose_it_is():
    rock = song("a", "The Solid Rock", ONE, TWO, copyright="Public domain", ccli="9",
                authors=[{"name": "A", "role": "words"}, {"name": "B", "role": "music"}, {"name": "C", "role": "words"}, {"name": "C", "role": "music"}, {"name": "D"}])
    assert [(p["id"], again) for p, again in songs.sung(rock, ["v2", "v1", "v2"])] == [("v2", False), ("v1", False), ("v2", True)]
    assert songs.credits(rock) == ["Words: A; Music: B; Words and music: C; D", "Public domain", "CCLI Song No. 9"]


def test_an_order_that_names_no_part_is_a_problem():
    rock = song("a", "A", ONE, arrangements=[{"id": "main", "order": ["v1", "c"]}, {"id": "main"}])
    said = " ".join(songs.problems(rock))
    assert "two have the id main" in said and "names the part 'c', and `parts` has none called that. It has: v1" in said
