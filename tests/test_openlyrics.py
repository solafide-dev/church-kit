"""Songs as OpenLyrics files: what OpenLP reads and writes. The songs are in the public
domain, and what is said of them beyond their words is partly invented."""

import copy
import hashlib
import urllib.request

import pytest

from kit import openlyrics

HOLY = {
    "id": "holy-holy-holy",
    "title": "Holy, Holy, Holy",
    "other_titles": ["Nicaea & more"],
    "authors": [{"name": "Reginald Heber", "role": "words"}, {"name": "John B. Dykes", "role": "music"},
                {"name": "A. Translator", "role": "translation"}, {"name": "Traditional Hymn", "role": "unknown"}],
    "copyright": "Public domain",
    "ccli": "1156",
    "hymnals": [{"book": "A \"Red\" Hymnal", "number": "64a"}, {"book": "Another <Hymnal>", "number": "100"}],
    "themes": ["The Trinity", "Praise"],
    "language": "en",
    "notes": "Slow the last line.\nNo drums.",
    "parts": [
        {"id": "v1", "kind": "verse", "number": 1, "breaks": [2],
         "lines": ["Holy, holy, holy! Lord God Almighty!", "Early in the morning our song shall rise to Thee;",
                   "Holy, holy, holy, merciful and mighty!", "God in three Persons, blessed Trinity!"]},
        {"id": "v2", "kind": "verse", "number": 2,
         "lines": ["Holy, holy, holy! All the saints adore Thee,", "", "Casting down their golden crowns around the glassy sea;"],
         "chords": ["[D]Holy, [Bm]holy, [A/C#]holy! All the saints adore [\"D\"]Thee,", "", "Casting down their golden crowns around the glassy sea;"]},
        {"id": "o1", "kind": "other", "label": "Intro", "lines": ["Amen"]},
        {"id": "c1", "kind": "chorus", "number": 1, "lines": ["Holy"]},
        {"id": "c2", "kind": "chorus", "number": 2, "lines": ["Holy, holy"]},
        {"id": "b1", "kind": "bridge", "lines": ["Holy, holy, holy"]},
        {"id": "p1", "kind": "pre-chorus", "lines": ["Lord God Almighty [twice]"]},
        {"id": "e1", "kind": "ending", "lines": ["Blessed Trinity"]},
    ],
    "arrangements": [
        {"id": "sunday", "name": "Sunday", "order": ["o1", "v1", "c1", "v2", "c1", "c2", "e1"], "key": "D", "tempo": 72},
        {"id": "short", "name": "Short (one verse)", "order": ["v1"], "key": "Eb", "tempo": "slow"},
    ],
}
WHEN = "2026-12-24T10:00:00+00:00"


def file_of(song, arrangement=None):
    return openlyrics.write(song, arrangement, when=WHEN, program="ChurchKit 0.8.0")


def back(song, arrangement=None):
    return openlyrics.read(file_of(song, arrangement))


def only(song, arrangement):
    """The song with one arrangement, and without its id: what a file of it holds. An intro is called i1 there."""
    want = copy.deepcopy(song)
    del want["id"]
    want["arrangements"] = [a for a in want["arrangements"] if a["id"] == arrangement]
    names = openlyrics.names_for(want["parts"])
    for part in want["parts"]:
        part["id"] = names[part["id"]]
    for way in want["arrangements"]:
        way["order"] = [names[p] for p in way["order"]]
    return want


@pytest.mark.parametrize("arrangement", ["sunday", "short"])
def test_a_song_comes_back_whole(arrangement):
    got = back(HOLY, arrangement)
    assert got["song"] == only(HOLY, arrangement)
    assert (got["id"], got["arrangement"], got["said"]) == ("holy-holy-holy", arrangement, [])
    assert openlyrics.left_out(HOLY, by_openlp=False) == ["arrangements"]
    assert openlyrics.left_out(HOLY) == ["arrangements", "key", "tempo", "language"]


def test_a_second_way_of_singing_it_has_a_title_of_its_own_in_openlp():
    assert "<title lang=\"en\">Holy, Holy, Holy (Short (one verse))</title>" in file_of(HOLY, "short")
    assert "<title lang=\"en\">Holy, Holy, Holy</title>" in file_of(HOLY)
    with pytest.raises(ValueError, match="no arrangement 'long'. It has: sunday, short"):
        file_of(HOLY, "long")


def test_what_a_file_cannot_hold_is_on_the_list():
    song = {**copy.deepcopy(HOLY), "performers": ["A Band"], "tune": {"name": "NICAEA"}, "scripture": ["Revelation 4:8"],
            "links": [{"url": "https://example.org"}], "files": [{"name": "chart.pdf"}], "other_titles": ["One", "Two"]}
    song["authors"].append({"name": "An Arranger", "role": "arrangement"})
    song["arrangements"][0] |= {"meter": "4/4", "notes": "Softly"}
    song["parts"][3] |= {"label": "Refrain", "number": 1}
    song["parts"][4] |= {"kind": "tag"}
    song["parts"][5]["number"] = 1
    song["parts"][1]["lines"] = ["Holy, holy, holy! All the saints praise Thee,", "", "Casting down their golden crowns"]
    out = openlyrics.left_out(song)
    assert set(out) == {*openlyrics.NOT_IN_A_FILE, *openlyrics.NOT_KEPT_BY_OPENLP}
    got = back(song)["song"]  # and nothing else is lost
    want = only(song, "sunday")
    for gone in ("performers", "tune", "scripture", "links", "files"):
        del want[gone]
    want["authors"][-1]["role"] = "unknown"
    del want["arrangements"][0]["meter"], want["arrangements"][0]["notes"]
    del want["parts"][3]["label"], want["parts"][5]["number"], want["parts"][1]["chords"]
    del want["parts"][3]["number"]  # the second chorus became an ending, so this is the only one
    want["parts"][4]["kind"] = "ending"
    want["parts"][7]["number"] = 1  # and one of two endings now
    assert got == want
    assert got["parts"][1]["lines"][0] == "Holy, holy, holy! All the saints praise Thee,"  # the words, not the chords' old ones


def test_two_parts_of_one_heading_are_told_apart():
    song = {"title": "A", "parts": [{"id": "v2", "kind": "verse", "number": 2, "lines": ["One"]}, {"id": "other-v2", "kind": "verse", "number": 2, "lines": ["Two"]},
                                    {"id": "c", "kind": "chorus", "lines": ["Three"]}, {"id": "x", "lines": ["Four"]}],
            "arrangements": [{"id": "main", "order": ["other-v2", "c", "v2", "x"]}]}
    assert openlyrics.names_for(song["parts"]) == {"v2": "v2", "other-v2": "v3", "c": "c1", "x": "o1"}
    got = back(song)["song"]
    assert [next(p["lines"][0] for p in got["parts"] if p["id"] == i) for i in got["arrangements"][0]["order"]] == ["Two", "Three", "One", "Four"]
    assert openlyrics.left_out(song) == ["number"]


def test_a_song_with_only_a_title():
    assert back({"title": "Be Thou My Vision"})["song"] == {"title": "Be Thou My Vision"}


FROM_OPENLP = """<?xml version='1.0' encoding='UTF-8'?>
<song xmlns="http://openlyrics.info/namespace/2009/song" version="0.8" createdIn="OpenLP 3.1.7" modifiedIn="OpenLP 3.1.7" modifiedDate="2025-03-16T14:40:12">
  <properties>
    <titles><title>Doxology</title></titles>
    <verseOrder>v1 c v2 %s</verseOrder>
    <released>1674</released>
    <authors><author>Thomas Ken</author><author type="words"> </author><author>Author Unknown</author></authors>
  </properties>
  <lyrics>
    <verse name="v1a"><lines>Praise God, from <tag name="it">whom</tag> all blessings flow;<br/><p style="page-break-after: always;"/><br/>Praise
      Him, all creatures here below;</lines></verse>
    <verse name="v1b"><lines break="optional">Praise Him above,</lines><lines>ye heavenly host;</lines></verse>
    <verse name="c1"><lines><chord name="G"/>Praise <chord name="D/F#"/>Father, <chord name="Em"/> Son</lines></verse>
    <verse name="v2"><lines part="men">Amen <chord name="Refrain"/><comment>twice</comment></lines></verse>
    <verse name="v2" lang="la"><lines>Amen</lines></verse>
  </lyrics>
</song>"""


def test_what_openlp_writes_is_read():
    got = openlyrics.read((FROM_OPENLP % "").encode())
    song = got["song"]
    assert [p["id"] for p in song["parts"]] == ["v1a", "v1b", "c1", "v2"]
    first, second, chorus, last = song["parts"]
    assert last["lines"] == ["Amen [Refrain]"] and "chords" not in last  # OpenLP takes any word in brackets for a chord
    assert first["lines"] == ["Praise God, from whom all blessings flow;", "Praise Him, all creatures here below;"] and first["breaks"] == [1]
    assert second["lines"] == ["Praise Him above,", "ye heavenly host;"] and second["breaks"] == [1]
    assert chorus == {"id": "c1", "kind": "chorus", "lines": ["Praise Father, Son"], "chords": ["[G]Praise [D/F#]Father, [Em] Son"]}
    assert song["arrangements"] == [{"id": "main", "order": ["v1a", "v1b", "c1", "v2"]}]
    assert song["authors"] == [{"name": "Thomas Ken", "role": "unknown"}] and got["id"] is None
    said = " | ".join(got["said"])
    for left in ("formatting", "1674", "men", "comment", "another language (la)"):
        assert left in said, left
    assert "arrangements" not in openlyrics.read(FROM_OPENLP % "b7")["song"]
    assert "names a part that is not there (b7)" in " ".join(openlyrics.read(FROM_OPENLP % "b7")["said"])


@pytest.mark.parametrize("text, why", [
    ("not a song", "not whole XML"), ("<html/>", "begins with <html>"), ("<song><properties/></song>", "no title"),
    ('<!DOCTYPE song [<!ENTITY a "b">]><song/>', "never needs"), ("", "not whole XML"),
])
def test_a_file_that_is_no_song_is_refused_plainly(text, why):
    with pytest.raises(openlyrics.NotOpenLyrics, match=why):
        openlyrics.read(text)


# OpenLyrics' own schema. It is fetched and not kept here: nothing in its repository says it may be copied.
SCHEMA = "https://raw.githubusercontent.com/openlyrics/openlyrics/master/openlyrics-0.8.rng"
SCHEMA_IS = "b5d754c98f074ca294a6f4015e57d24fc2fadb530874160032dfca489384fe7b"


@pytest.fixture(scope="module")
def schema():
    etree = pytest.importorskip("lxml.etree")
    try:
        with urllib.request.urlopen(SCHEMA, timeout=10) as answer:
            text = answer.read()
    except OSError as err:
        pytest.skip(f"OpenLyrics' schema could not be fetched: {err}")
    assert hashlib.sha256(text).hexdigest() == SCHEMA_IS, "OpenLyrics' schema has changed: look at what changed, and put its new sum here"
    rules = etree.RelaxNG(etree.fromstring(text))

    def check(written: str) -> None:
        assert rules.validate(etree.fromstring(written.encode())), rules.error_log.last_error

    return check


def test_what_is_written_fits_openlyrics_own_schema(schema):
    for song, way in ((HOLY, "sunday"), (HOLY, "short"), ({"title": "Only a title"}, None),
                      ({"title": "A\u0001B & <C>", "authors": [{"name": "Someone", "role": "translation"}], "arrangements": [{"id": "main", "tempo": 12.5}],
                        "parts": [{"id": "v1", "lines": ["", "x"], "breaks": [1, 9]}]}, None)):
        schema(file_of(song, way))
