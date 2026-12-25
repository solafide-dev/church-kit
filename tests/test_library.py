"""The library of songs, from files and from a planning system to a service's bulletin and
back. The songs are in the public domain; the churches and people are made up."""

import json

import pytest

OL = """<?xml version="1.0" encoding="UTF-8"?>
<song xmlns="http://openlyrics.info/namespace/2009/song" version="0.8" createdIn="OpenLP 3.1.7" modifiedIn="OpenLP 3.1.7" modifiedDate="2025-03-16T14:40:12">
<properties><titles><title>{title}</title></titles><verseOrder>{order}</verseOrder><authors><author>{author}</author></authors></properties>
<lyrics>{verses}</lyrics></song>"""
ONE = ["My hope is built on nothing less", "Than Jesus' blood and righteousness;"]
CHORUS = ["On Christ, the solid Rock, I stand;", "All other ground is sinking sand."]
TWO = ["When darkness veils His lovely face,", "I rest on His unchanging grace;"]
OTHER = ["Come, Thou Fount of every blessing,", "Tune my heart to sing Thy grace;"]


def openlp(church, name, title, parts, order="", author="Edward Mote"):
    verses = "".join(f'<verse name="{n}"><lines>{"<br/>".join(lines)}</lines></verse>' for n, lines in parts.items())
    church.write(f"openlp/{name}.xml", OL.format(title=title, order=order or " ".join(parts), author=author, verses=verses))


def read_in(church, capsys, folder="openlp"):
    return church.kit("start", "songs", "--folder", church.home / folder, capsys=capsys)


@pytest.fixture
def library(church, capsys):
    church.flow("songs", 'title = "Songs"\non = "song"\n[steps.read]\ntool = "library-from-openlp"\n')
    openlp(church, "rock", "The Solid Rock", {"v1": ONE, "c1": CHORUS, "v2": TWO}, "v1 c1 v2 c1")
    openlp(church, "fount", "Come, Thou Fount", {"v1": OTHER}, author="Robert Robinson")
    code, said = read_in(church, capsys)
    assert code == 0 and "2 new" in said, said
    return church


def song(church, name):
    return church.records.read(f"song/{name}")


def test_songs_are_read_in_and_the_same_ones_are_found_again(library, capsys):
    rock = song(library, "the-solid-rock")
    assert rock["arrangements"] == [{"id": "main", "order": ["v1", "c1", "v2", "c1"]}] and rock["parts"][1]["kind"] == "chorus"
    assert (rock["copies"][0]["at"], rock["copies"][0]["id"]) == ("openlp", "rock.xml")
    assert rock["history"][0]["what"] == "made" and library.history.source(rock, "parts")["tool"] == "library-from-openlp"
    path = library.home / "data/songs/the-solid-rock.json"
    before = path.read_bytes()
    code, said = read_in(library, capsys)
    assert code == 0 and "0 new" in said and path.read_bytes() == before and len(library.library.every()) == 2, said
    # What changed there is taken, and the song is still the same one after its title changed.
    openlp(library, "rock", "My Hope Is Built", {"v1": ONE, "c1": CHORUS}, "v1 c1")
    read_in(library, capsys)
    rock = song(library, "the-solid-rock")
    assert rock["title"] == "My Hope Is Built" and len(rock["parts"]) == 2 and len(library.library.every()) == 2
    assert rock["history"][-1]["what"] == "changed" and rock["history"][-1]["was"] == {"title": "The Solid Rock"}
    code, said = library.kit("check", capsys=capsys)
    assert code == 0, said


def test_what_a_person_changed_is_not_written_over_in_silence(library, capsys):
    rock = song(library, "the-solid-rock")
    rock["title"] = "The Solid Rock (Mote)"
    library.history.set_source(rock, "title", "person")
    library.records.save(rock)
    assert "not the same" not in read_in(library, capsys)[1]  # nothing changed there, so there is nothing to say
    openlp(library, "rock", "Solid Rock", {"v1": ONE, "c1": CHORUS, "v2": TWO}, "v1 c1 v2 c1")
    said = read_in(library, capsys)[1]
    assert "its title is not the same at openlp (rock.xml)" in said and "given by a person" in said and "kit unset song/the-solid-rock title" in said, said
    assert song(library, "the-solid-rock")["title"] == "The Solid Rock (Mote)"
    assert "not the same" not in read_in(library, capsys)[1]  # said once


def test_a_song_sent_to_openlp_comes_back_to_itself(library, capsys):
    rock = song(library, "the-solid-rock")
    rock["performers"] = ["A Choir"]
    rock["parts"][1]["label"] = "Refrain"
    rock["arrangements"] = [{"id": "sunday", "name": "Sunday", "order": ["v1", "c1", "v2", "c1"], "key": "G"}, {"id": "short", "order": ["v1", "c1"], "key": "F"}]
    for piece in ("parts", "arrangements"):
        library.history.set_source(rock, piece, "tool", "library-from-openlp")
    library.records.save(rock)
    code, said = library.kit("songs", "--openlp", library.home / "out", "solid", capsys=capsys)
    assert code == 0 and "2 files for 1 song" in said and "for 1: who recorded it" in said, said
    before = {k: v for k, v in song(library, "the-solid-rock").items() if k not in ("copies", "sources", "history")}
    said = read_in(library, capsys, "out")[1]
    after = {k: v for k, v in song(library, "the-solid-rock").items() if k not in ("copies", "sources", "history")}
    assert after == before and "0 new" in said and len(library.library.every()) == 2, said
    # Somebody corrects a word and the order in OpenLP: that is taken, and nothing else is touched.
    path = library.home / "out/the-solid-rock--short.xml"
    path.write_text(path.read_text().replace("sinking sand", "shifting sand").replace("<verseOrder>v1 c1<", "<verseOrder>c1 v1 c1<"))
    read_in(library, capsys, "out")
    rock = song(library, "the-solid-rock")
    assert rock["parts"][1] == {"id": "c1", "kind": "chorus", "label": "Refrain", "lines": [CHORUS[0], "All other ground is shifting sand."]}
    assert rock["arrangements"][1] == {"id": "short", "order": ["c1", "v1", "c1"], "key": "F"} and rock["arrangements"][0] == before["arrangements"][0]
    assert rock["title"] == "The Solid Rock" and rock["performers"] == ["A Choir"]


def test_two_that_may_be_one_are_asked_about_and_joined_only_on_a_word(library, capsys):
    openlp(library, "rock2", "Solid Rock", {"v1": ONE, "c1": CHORUS, "v2": TWO, "b1": ["Holy, holy"]}, "v1 c1 b1")
    said = read_in(library, capsys)[1]
    assert "1 new" in said and "may be one song: nearly the same words, under two titles" not in said and "the same title and nearly the same words" in said, said
    assert "kit songs --same the-solid-rock solid-rock" in said or "kit songs --same solid-rock the-solid-rock" in said
    assert len(library.library.every()) == 3  # asked, and not joined
    assert "songs: 1 pair in the library may be one song" in library.kit("next", capsys=capsys)[1]
    said = library.kit("songs", "--same", "the-solid-rock", "solid-rock", capsys=capsys)[1]
    assert "Their words are not the same (none of the-solid-rock and Bridge of solid-rock" in said and "--words" in said, said
    service = library.records.Record({"id": "2027-01-03-morning", "type": "service", "date": "2027-01-03", "name": "Morning", "lines": [{"label": "Hymn", "kind": "song", "song": "solid-rock"}]})
    library.records.save(service)
    code, said = library.kit("songs", "--same", "the-solid-rock", "solid-rock", "--words", "solid-rock", "--note", "The elder said so.", capsys=capsys)
    assert code == 0 and "is now one song" in said and "1 order of service" in said, said
    rock = song(library, "the-solid-rock")
    assert [p["id"] for p in rock["parts"]] == ["v1", "c1", "v2", "b1"] and [w["order"] for w in rock["arrangements"]] == [["v1", "c1", "b1"], ["v1", "c1", "v2", "c1"]]
    assert [c["id"] for c in rock["copies"]] == ["rock.xml", "rock2.xml"] and "Joined with solid-rock (openlp rock2.xml). The elder said so." in rock["history"][-1]["note"]
    assert library.records.read("service/2027-01-03-morning")["lines"][0]["song"] == "the-solid-rock"
    said = read_in(library, capsys)[1]
    assert "0 new" in said and len(library.library.every()) == 2, said  # either file is this song now


def test_two_a_person_told_apart_are_not_asked_about_again(library, capsys):
    openlp(library, "rock2", "Solid Rock", {"v1": OTHER + ["and more words of its own here"]})
    assert "may be one song" in read_in(library, capsys)[1]
    assert "may be one song" in library.kit("songs", "--alike", capsys=capsys)[1]
    assert library.kit("songs", "--apart", "the-solid-rock", "solid-rock", capsys=capsys)[0] == 0
    assert "the-solid-rock) and" not in library.kit("songs", "--alike", capsys=capsys)[1]


def test_songs_from_the_planning_system_are_handed_over_as_they_are_typed(church, capsys):
    church.flow("songs", 'title = "Songs"\non = "song"\n[steps.read]\ntool = "library-from-planner"\n')
    church.write("config/churchtrac.toml", 'way = "website"\n[setup]\nread_once = true\n')
    code, said = church.kit("start", "songs", capsys=capsys)
    assert code == 1 and "agent's" in said, said
    job = (church.home / "work/_kit/read/job.md").read_text(encoding="utf-8")
    assert "every song in the library" in job and "Do not tidy them" in job and "song_id" in job
    held = [{"id": "7", "title": "The Solid Rock", "lyrics": "V1, C, V2, C\n\nVerse 1\n" + "\n".join(ONE) + "\nChorus\n" + "\n".join(CHORUS) + "\nVerse 2\n" + "\n".join(TWO), "key": "G"}]
    path = church.write("work/_kit/read/songs.json", json.dumps(held))
    code, said = church.kit("start", "songs", "--file", path, capsys=capsys)
    assert code == 0 and "1 new" in said, said
    rock = song(church, "the-solid-rock")
    assert rock["arrangements"] == [{"id": "main", "order": ["v1", "c", "v2", "c"], "key": "G"}] and rock["copies"][0]["at"] == "churchtrac"
    path.write_text(json.dumps([{"title": "No number"}, {"id": "8", "title": "A", "words": "x"}]))
    code, said = church.kit("start", "songs", "--file", path, capsys=capsys)
    assert code == 1 and "has no id" in said and "'words', which is not one of" in said and len(church.library.every()) == 1, said


SERVICE = {"date": "2026-01-04", "name": "Morning worship", "lines": [
    {"label": "Hymn", "kind": "song", "title": "The Solid Rock", "song": {"key": "A"}}, {"label": "Come, Thou Fount", "kind": "song"},
    {"label": "Closing", "kind": "song", "title": "A Song Nobody Has"}]}


def test_a_services_songs_come_from_the_library(library, capsys):
    pytest.importorskip("typst")
    pytest.importorskip("pptx")
    flow = library.flow("service", 'title = "S"\non = "service"\nexpects = ["date", "name", "lines"]\n[steps.songs]\ntool = "songs-from-library"\n[steps.presentation]\ntool = "make-presentation"\nafter = ["songs"]\n'
                                   '[steps.sung]\ntool = "keep-what-was-sung"\nafter = ["presentation"]\n')
    library.runner.take_things(flow, [{"pieces": SERVICE}])
    who = library.records.ref(library.records.every(on="service")[0])
    code, said = library.kit("go", capsys=capsys)
    assert code == 0 and "The song 'A Song Nobody Has' is not in the library" in said, said
    service = library.records.read(who)
    entry = service["songs"]["The Solid Rock"]
    assert entry["song"] == "the-solid-rock" and service["lines"] == SERVICE["lines"]
    assert entry["sung"]["key"] == "A" and entry["sung"]["order"] == ["v1", "c1", "v2", "c1"]
    slides = __import__("pptx").Presentation(library.home / "work" / who / "presentation.pptx").slides
    words = [slide.notes_slide.notes_text_frame.text for slide in slides]  # each slide is a picture, with its words in its notes
    assert [name for text in words if "The Solid Rock" in text for name in ("Verse 1", "Verse 2", "Chorus") if name in text] == ["Verse 1", "Chorus", "Verse 2", "Chorus"], words
    # What was sung stays when the song changes, and is found from the song.
    rock = song(library, "the-solid-rock")
    rock["arrangements"][0]["order"] = ["v2"]
    library.records.save(rock)
    assert [p["id"] for p, _ in library.services.whole(service, library.library.by_id())["lines"][0]["sings"]["parts"]] == ["v1", "c1", "v2", "c1"]
    assert "2026-01-04  Morning worship" in library.kit("songs", "solid rock", capsys=capsys)[1]
    # A person says which song a title is.
    code, said = library.kit("songs", "--for", who, "A Song Nobody Has", "come-thou-fount", capsys=capsys)
    assert code == 0 and library.records.read(who)["songs"]["A Song Nobody Has"] == {"song": "come-thou-fount", "chosen": True}, said


def test_slides_are_made_again_when_a_songs_words_change(library, capsys):
    held = {"The Solid Rock": {"song": "the-solid-rock"}}
    record = library.records.new("service", "x", songs=held)
    before = library.flows.digest(record, "songs")
    rock = song(library, "the-solid-rock")
    rock["parts"][0]["lines"][0] = "My hope is founded on nothing less"
    library.records.save(rock)
    assert library.flows.digest(record, "songs") != before


def test_a_songs_file_for_openlp_is_made_sent_and_made_again_when_the_song_changes(library, capsys):
    library.flow("songs", 'title = "Songs"\non = "song"\n[steps.read]\ntool = "library-from-openlp"\n[steps.file]\ntool = "make-openlp"\nafter = ["read"]\n')
    openlp(library, "rock", "The Solid Rock", {"v1": ONE, "c1": CHORUS}, "v1 c1")
    openlp(library, "holy", "Holy, Holy, Holy", {"v1": ["Holy, holy, holy! Lord God Almighty!"]}, author="Reginald Heber")
    assert "1 new, 1 updated" in read_in(library, capsys)[1]
    code, said = library.kit("go", capsys=capsys)
    assert code == 0, said
    made = library.home / "work/song/the-solid-rock/the-solid-rock.xml"
    assert library.openlyrics.read(made.read_bytes())["id"] == "the-solid-rock"
    openlp(library, "rock", "The Solid Rock", {"v1": ONE, "c1": CHORUS, "v2": TWO}, "v1 c1 v2")
    read_in(library, capsys)
    assert library.kit("go", capsys=capsys)[0] == 0 and "darkness" in made.read_text(encoding="utf-8")
    (library.home / "shared").mkdir()
    library.write("config/folder.toml", f'path = "{(library.home / "shared").as_posix()}"\n')
    code, said = library.kit("send", "openlp", "song/the-solid-rock", "--to", "folder", capsys=capsys)
    assert code == 0 and [p.name for p in (library.home / "shared").rglob("*.xml")] == ["the-solid-rock.xml"], said


def test_what_a_person_changed_in_a_song_stands_when_the_songs_are_read_again(library, capsys):
    openlp(library, "rock", "The Solid Rock", {"v1": ONE, "c1": CHORUS}, "v1 c1")
    read_in(library, capsys)
    parts = song(library, "the-solid-rock")["parts"]
    parts[0]["lines"][0] = "My hope is built, as our hymnal has it"
    code, said = library.kit("set", "song/the-solid-rock", "parts", json.dumps(parts), "--note", "As the hymnal has it.", capsys=capsys)
    assert code == 0, said
    now = song(library, "the-solid-rock")
    assert library.records.who_gave(now, "parts") == "person" and now["history"][-1]["note"] == "As the hymnal has it."
    openlp(library, "rock", "The Solid Rock", {"v1": TWO, "c1": CHORUS, "v2": ONE}, "v1 c1 v2")
    read_in(library, capsys)
    assert song(library, "the-solid-rock")["parts"] == parts


def test_songs_read_again_with_nothing_new_are_not_taken_up_again(library, capsys):
    library.flow("songs", 'title = "Songs"\non = "song"\n[steps.read]\ntool = "library-from-openlp"\n[steps.file]\ntool = "make-openlp"\nafter = ["read"]\n')
    openlp(library, "rock", "The Solid Rock", {"v1": ONE, "c1": CHORUS}, "v1 c1")
    read_in(library, capsys)
    library.kit("go", capsys=capsys)
    before = song(library, "the-solid-rock")
    assert library.flows.closed("songs", before) and before.work == {}
    read_in(library, capsys)
    after = song(library, "the-solid-rock")
    assert after.work == {} and [line["what"] for line in after["history"]] == [line["what"] for line in before["history"]]


@pytest.mark.parametrize("words", ["rock", "rock-2"])
def test_two_songs_joined_are_sung_as_each_service_had_them(church, capsys, words):
    """Both had an arrangement called "main", and they are not the same."""
    parts = [{"id": "v1", "kind": "verse", "number": 1, "lines": ["Rock of Ages, cleft for me"]}, {"id": "c", "kind": "chorus", "lines": ["Let me hide myself in Thee"]}]
    for name, order, key in (("rock", ["v1", "c"], "D"), ("rock-2", ["v1"], "G")):
        church.records.save(church.records.new("song", name, title="Rock of Ages", parts=parts, arrangements=[{"id": "main", "order": order, "key": key}]))
        church.records.save(church.records.new("service", f"2026-03-08-{name}", date="2026-03-08", name=name,
                                               lines=[{"label": "Rock of Ages", "kind": "song", "song": name, "arrangement": "main"}]))
    assert church.kit("songs", "--same", "rock", "rock-2", "--words", words, capsys=capsys)[0] == 0
    ways = {w["id"]: w["key"] for w in church.records.read("song/rock")["arrangements"]}
    keys = [ways[church.records.read(f"service/2026-03-08-{name}")["lines"][0]["arrangement"]] for name in ("rock", "rock-2")]
    assert keys == ["D", "G"]


def test_a_service_is_named_as_everywhere_when_a_song_is_said_for_it(church, capsys):
    church.records.save(church.records.new("song", "rock", title="Rock of Ages"))
    church.records.save(church.records.new("service", "2026-12-27-morning-worship", date="2026-12-27", name="Morning worship", lines=[{"label": "Rock of Ages", "kind": "song"}]))
    code, said = church.kit("songs", "--for", "service/2026-12-27", "Rock of Ages", "rock", capsys=capsys)
    assert code == 0 and "service/2026-12-27-morning-worship" in said, said


def test_two_files_of_one_name_are_two_songs(church):
    """Two exports, in two folders under the one given; and another folder another day."""
    def export(folder, title, words):
        song = {"id": f"x-{folder}", "title": title, "parts": [{"id": "v1", "kind": "verse", "number": 1, "lines": [words]}]}
        text = church.openlyrics.write(song, None, when="2026-01-01T00:00:00+00:00", program="OpenLP").replace("ChurchKit song: ", "")
        church.write(f"work/songs/{folder}/Rock.xml", text)

    def take_in(folder):
        job = type("Job", (), {"args": {"folder": church.home / folder}, "log": staticmethod(print)})
        return church.library.take_in(church.tool("library-from-openlp").start(job), "library-from-openlp")

    export("old", "Rock of Ages", "Rock of Ages, cleft for me")
    export("new", "The Solid Rock", "My hope is built on nothing less")
    assert take_in("work/songs")["added"] == 2 and take_in("work/songs")["updated"] == 0
    church.write("work/other/new/Rock.xml", church.read("work/songs/new/Rock.xml").replace("The Solid Rock", "A Mighty Fortress").replace("My hope is built on nothing less", "A mighty fortress is our God"))
    assert take_in("work/other")["added"] == 1
    assert sorted(s["title"] for s in church.library.every()) == ["A Mighty Fortress", "Rock of Ages", "The Solid Rock"]
