"""The shape of what the kit keeps, data format 3: the three types and the work on them, by
one made-up example of each (tests/shapes/), and the functions that read and write them."""

import copy
import json
from pathlib import Path

import pytest

SHAPES = Path(__file__).parent / "shapes"
BESIDE = ("id", "type", "from", "public", "note", "sources", "history")  # what is no piece


def shape(name: str) -> dict:
    return json.loads((SHAPES / f"{name}.json").read_text(encoding="utf-8"))


def sermon(church, **more):
    return church.records.Record({**shape("sermon"), **more}, shape("progress"))


@pytest.mark.parametrize("name", ["sermon", "service", "song"])
def test_an_example_of_each_type_fits_its_contract(church, name):
    record, kind = shape(name), church.contracts.types()[name]
    for piece, value in record.items():
        if piece in BESIDE:
            continue
        assert piece in kind.pieces, piece
        if piece != "transcript":  # the record points to it; the contract is of the file
            assert church.contracts.validate(piece, value) == [], piece
    assert church.contracts.together(record) == []
    assert all(s["by"] in church.history.BY and s["kit"] for s in record["sources"].values())
    assert all(line["what"] in church.history.WHAT and line["at"] and line["kit"] for line in record["history"])


def test_a_record_and_the_work_on_it_are_read_and_saved_together(church):
    record = sermon(church)
    church.records.save(record)
    where = church.home / "data" / "progress" / "sermon" / "2026-11-29-faith-alone.json"
    assert json.loads(where.read_text(encoding="utf-8")) == shape("progress")
    again = church.records.read(record["id"])
    assert again == shape("sermon") and again.work == shape("progress")
    assert church.progress.flows(again) == ["weekly", "midweek"]
    assert church.progress.steps(again, "weekly")["approve"]["by"] == "the church's owner"
    assert copy.deepcopy(again).work == again.work
    church.progress.step(again, "midweek", "look").update(done="2026-12-25T09:00:00+00:00")
    church.records.save(again)
    assert church.progress.steps(church.records.read(record["id"]), "midweek")["look"]["done"]
    again.work = {}
    church.records.save(again)
    assert not where.exists() and church.records.read(record["id"]).work == {}


def test_where_each_type_is_kept_is_a_setting(church):
    song = church.records.new("song", "holy-holy-holy", title="Holy, Holy, Holy")
    church.records.save(song)
    assert (church.home / "data" / "songs" / "holy-holy-holy.json").exists() and church.records.ref(song) == "song/holy-holy-holy"
    church.write("config/data.toml", '[kept]\nsong = "machine"\n')
    church.contracts._church_kept.cache_clear()
    church.progress.step(song, "f", "s")["done"] = "2026-12-25T09:00:00+00:00"
    church.records.save(song)
    assert (church.home / "work" / "song" / "holy-holy-holy" / "record.json").exists()
    assert (church.home / "work" / "song" / "holy-holy-holy" / "progress.json").exists()
    assert church.contracts.kept_problems() == []
    church.write("config/data.toml", '[kept]\nsong = "there"\nsermon = "machine"\npsalm = "machine"\n')
    assert len(church.contracts.kept_problems()) == 3


def test_a_time_in_the_transcript_is_shifted_for_each_copy(church):
    copies, record = church.copies, sermon(church)
    assert [(w["kind"], w["media"], w["offset"]) for w in copies.playable(record)] == [("youtube", "stream", 2465), ("audio", "episode", 0)]
    assert copies.length(record) == 1531.7 and copies.trims(record) is None and copies.lengths_differ(record) == []
    record["transcript"]["timed_on"] = "stream"
    assert [w["offset"] for w in copies.playable(record)] == [0, -2465]
    assert copies.trims(record) == {"start": 2465, "end": 3996.7}
    record["media"][1]["sermon_bounds"]["end"] = 1500
    assert dict(copies.lengths_differ(record))["episode"] == 1500


def test_where_the_sermon_is_moves_in_every_copy_but_one_a_person_gave(church):
    copies, record = church.copies, sermon(church)
    record["transcript"]["timed_on"] = "stream"
    for name in ("episode", "original"):
        church.history.set_source(record, f"media.{name}.sermon_bounds", "tool", "measure")
    copies.set_bounds(record, {"start": 2475, "end": 3990}, by="person")
    assert copies.one(record, "stream")["sermon_bounds"] == {"start": 2475, "end": 3990}
    assert copies.one(record, "original")["sermon_bounds"] == {"start": 2476, "end": 3991}
    assert [w["offset"] for w in copies.playable(record)] == [0, -2465]
    # Ten seconds earlier than the episode begins: its start cannot say so, and the shift does.
    copies.set_bounds(record, {"start": 2455, "end": 3990}, by="agent", tool="read-transcript")
    assert copies.one(record, "episode")["sermon_bounds"]["start"] == 0 and copies.one(record, "episode")["shift"] == -2465
    record["sources"]["media.original.sermon_bounds"] = {"by": "person", "at": "2027-01-01T00:00:00+00:00", "kit": "0.8.0"}
    held = copies.one(record, "original")["sermon_bounds"]
    copies.set_bounds(record, {"start": 2465, "end": 3996}, by="agent")
    assert copies.one(record, "original")["sermon_bounds"] == held and copies.shift(record, "original") == 1


def test_a_copy_is_measured_until_somebody_says_where_the_sermon_is(church):
    copies = church.copies
    record = church.records.new("sermon", "2026-03-08-x", title="X", date="2026-03-08")
    put = church.records.put
    assert put(record, "media", [{"at": "youtube", "id_there": "bbbbbbbbbbb", "url": "https://youtu.be/bbbbbbbbbbb", "duration": 4000}], by="tool", tool="import-youtube") == "set"
    (held,) = record["media"]
    assert held["id"] == "youtube" and held["sermon_bounds"] == {"start": 0, "end": 4000} and copies.measured_only(record, "youtube")
    # The same video found again is the same copy; another in the same place is another.
    assert put(record, "media", [{"at": "youtube", "id_there": "bbbbbbbbbbb", "duration": 4000}], by="tool", tool="import-youtube") == "same"
    put(record, "media", {"at": "youtube", "id_there": "ccccccccccc"}, by="tool", tool="post")
    assert [m["id"] for m in record["media"]] == ["youtube", "youtube-2"] and copies.known_there(record, "youtube", "ccccccccccc")
    record["transcript"] = {"file": "x", "timed_on": "youtube"}
    copies.set_bounds(record, {"start": 100, "end": 2000}, by="agent", tool="read-transcript")
    assert not copies.measured_only(record, "youtube") and copies.length(record) == 1900


def test_a_post_is_known_by_what_it_carried_or_its_address(church):
    copies = church.copies
    record = church.records.new("sermon", "2026-03-08-x")
    put = church.records.put
    put(record, "posts", {"at": "facebook", "url": "https://www.facebook.com/1", "when": "2026-03-09T09:00:00-06:00"}, by="agent", tool="post")
    put(record, "posts", {"at": "facebook", "url": "https://www.facebook.com/1", "words": "W"}, by="agent", tool="post")
    put(record, "posts", {"at": "youtube", "media": "youtube", "when": "2026-03-08T13:00:00-06:00"}, by="agent", tool="post")
    assert len(record["posts"]) == 2 and copies.posted(record, "facebook")["words"] == "W" and copies.posted(record, "spotify") is None
    assert copies.first_out(record) == "2026-03-08T13:00:00-06:00"
    assert church.contracts.together(record) == ["posts: the post at youtube says it carried 'youtube', and `media` has no copy called that."]


def test_history_says_what_one_piece_of_work_changed_in_one_line(church):
    history = church.history
    record = church.records.new("song", "x")
    history.changed(record, "title", "Old", by="person", at="T1", note="Why.")
    history.changed(record, "parts", ["long"], by="person", at="T1", note="Why.")
    history.changed(record, "title", "New", by="person", at="T2")
    assert [(line["parts"], line.get("was")) for line in record["history"]] == [(["title", "parts"], {"title": "Old"}), (["title"], {"title": "New"})]
    with pytest.raises(ValueError, match="why"):
        history.add(record, "repaired", by="tool")
    history.set_source(record, "media.a", "tool", "post")
    history.set_source(record, "media.a.sermon_bounds", "tool", "measure")
    assert history.given_by(record, "media.a") == "tool" and history.given_by(record, "title") == "person"
    history.drop_source(record, "media.a")
    assert "sources" not in record


def test_an_arrangement_names_parts_that_are_there(church):
    song = shape("song")
    song["arrangements"][0]["order"].append("c")
    assert church.contracts.together(song) == ["arrangements: 'sunday' names the part 'c', and `parts` has none called that. It has: v1, v2."]
    song["parts"].append(dict(song["parts"][0]))
    assert church.contracts.validate("parts", song["parts"]) == ["parts: two are called 'v1'. Give each an id of its own."]


def test_a_person_says_more_of_a_copy_by_its_place_or_its_address(church, capsys):
    name = church.sermon()["id"]
    church.kit("set", name, "media", '{"at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abcdefghijk"}', capsys=capsys)
    held = lambda: church.records.read(name)["media"]
    assert church.kit("set", name, "media", '{"at": "youtube", "play": false}', capsys=capsys)[0] == 0
    assert held() == [{"id": "youtube", "at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abcdefghijk", "play": False}]
    church.kit("set", name, "media", '{"at": "youtube", "url": "https://youtu.be/abcdefghijk", "play": true, "sermon_bounds": {"start": 60, "end": 900}}', capsys=capsys)
    assert len(held()) == 1 and held()[0]["sermon_bounds"] == {"start": 60, "end": 900} and held()[0]["play"] is True
    church.kit("set", name, "media", '{"at": "youtube", "url": "https://www.youtube.com/watch?v=zyxwvutsrqp"}', capsys=capsys)
    assert [m["id"] for m in held()] == ["youtube", "youtube-2"]  # another video is another copy
    code, said = church.kit("set", name, "media", '{"at": "youtube", "play": false}', capsys=capsys)
    assert code == 1 and "youtube, youtube-2" in said and len(held()) == 2
