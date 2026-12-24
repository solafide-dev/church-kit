"""A sermon's record: what is written, who wrote it, and whose word stands."""

import json

from conftest import SEGMENTS, put_places


def test_a_persons_word_is_not_replaced_by_a_tools(church):
    records = church.records
    record = church.sermon(passage="John 10")
    assert records.who_gave(record, "passage") == "person"
    assert records.put(record, "passage", "John 10:1-18", by="agent", tool="read-transcript") == "kept"
    assert record["passage"] == "John 10" and "passage" not in record.get("sources", {})


def test_a_tools_piece_is_replaced_and_says_what_filled_it(church):
    records = church.records
    record = church.sermon()
    assert records.put(record, "summary", "First.", by="agent", tool="read-transcript", model="m1") == "set"
    assert records.put(record, "summary", "First.", by="agent", tool="read-transcript", model="m1") == "same"
    assert records.put(record, "summary", "Second.", by="agent", tool="read-transcript", model="m2") == "set"
    assert record["summary"] == "Second."
    gave = record["sources"]["summary"]
    assert (gave["tool"], gave["model"], gave["kit"], gave["was"]) == ("read-transcript", "m2", church.history.kit(), "First.")
    # A person then gives it, and that is said as well. With nothing noted at all it is a person's too.
    assert records.put(record, "summary", "Mine.", by="person") == "set"
    assert record["sources"]["summary"]["by"] == "person" and "tool" not in record["sources"]["summary"]
    assert records.put(record, "summary", "A tool's again.", by="agent", tool="read-transcript") == "kept"


def test_nothing_found_changes_nothing_unless_the_task_clears(church):
    records = church.records
    record = church.sermon(transcript=True)
    bounds = lambda: records.get(record, "sermon_bounds")
    assert bounds() is None  # measured, and nobody has said
    records.put(record, "sermon_bounds", {"start": 60, "end": 600}, by="agent", tool="read-transcript")
    assert records.put(record, "sermon_bounds", None, by="agent", tool="read-transcript") == "none"
    assert bounds() == {"start": 60, "end": 600}
    assert records.put(record, "sermon_bounds", None, by="tool", tool="cut-recording", clear=True) == "cleared"
    assert bounds() is None and church.copies.bounds(record) == {"start": 0, "end": 204.0}


def test_a_changing_task_changes_a_persons_piece_and_it_stays_theirs(church):
    records = church.records
    record = church.sermon(loudness=-23.0, recording={"file": "a.mp3", "kind": "audio"})
    assert records.put(record, "loudness", -16.0, by="tool", tool="level-audio") == "kept"
    assert records.put(record, "loudness", -16.0, by="tool", tool="level-audio", change=True) == "set"
    assert record.work["files"]["recording"]["loudness"] == -16.0 and records.who_gave(record, "loudness") == "person"


def test_words_wait_in_the_work_until_the_post_is_out_and_are_the_posts_own_from_then_on(church):
    records, copies = church.records, church.copies
    record = church.sermon(flow="weekly")
    records.put(record, "wording", {"youtube": {"title": "T", "words": "W"}, "podcast": {"title": "T", "words": "P"}}, by="agent", tool="write-posts")
    assert not records.has(record, "posts", {"place": "youtube"}) and "posts" not in record  # words are written, nothing is posted
    assert records.has(record, "wording", {"places": ["youtube", "podcast"]})
    records.put(record, "posts", {"at": "youtube", "url": "https://www.youtube.com/watch?v=abc12345678", "when": "2026-03-08T19:00:00+00:00"}, by="agent", tool="post")
    assert records.has(record, "posts", {"place": "youtube"}) and not records.has(record, "posts", {"place": "podcast"})
    assert copies.posted(record, "youtube")["words"] == "W" and list(record.work["words"]) == ["podcast"]
    assert records.who_gave(record, "wording.youtube") == "agent" and record["sources"]["posts.youtube.words"]["tool"] == "write-posts"
    assert records.get(record, "wording")["podcast"] == {"title": "T", "words": "P"} and records.get(record, "wording")["youtube"]["words"] == "W"
    # What it went out with is what it went out with: words written again are for what is still to come.
    assert records.put(record, "wording", {"youtube": {"title": "T2", "words": "W2"}}, by="agent", tool="write-posts") == "kept"
    assert records.put(record, "wording", {"youtube": {"words": "Put right there by hand."}}, by="person") == "set"
    assert copies.posted(record, "youtube")["words"] == "Put right there by hand."


def test_where_a_sermon_plays(church):
    records = church.records
    record = church.sermon(places={
        "stream": {"id": "aaaaaaaaaaa", "url": "https://www.youtube.com/watch?v=aaaaaaaaaaa", "hidden": True},
        "podcast": {"id": "g", "audio": "https://example.org/a.mp3", "offset": 0},
        "youtube": {"id": "bbbbbbbbbbb", "url": "https://www.youtube.com/watch?v=bbbbbbbbbbb", "offset": -1684},
        "facebook": {"id": "1", "url": "https://www.facebook.com/x/videos/1"},
    })
    ways = records.playable(record)
    assert [(w["kind"], w["media"], w["offset"]) for w in ways] == [("audio", "podcast", 0), ("youtube", "youtube", -1684)]
    assert records.is_public(record) and records.has(record, "media")
    church.kit("set", record["id"], "public", "false")
    assert not records.is_public(records.read(record["id"])) and records.hidden(records.read(record["id"]))


def test_a_change_after_a_sermon_is_finished_has_a_line_of_history(church, capsys):
    record = church.sermon(flow="weekly", summary="S")
    church.kit("set", record["id"], "speaker", "John Doe", capsys=capsys)
    assert "history" not in church.records.read(record["id"])  # a week's ordinary work has none
    record = church.records.read(record["id"])
    church.flows.end("weekly", record)
    church.records.save(record)
    church.kit("set", record["id"], "title", "The Vine", "--note", "The pastor's correction.", capsys=capsys)
    church.kit("note", record["id"], "Listened", "to", "again.", "--part", "transcript", capsys=capsys)
    lines = church.records.read(record["id"])["history"]
    assert [line["what"] for line in lines] == ["finished", "changed", "noted"]
    assert (lines[1]["parts"], lines[1]["was"], lines[1]["note"]) == (["title"], {"title": "The Good Shepherd"}, "The pastor's correction.")
    said = church.kit("show", record["id"], capsys=capsys)[1]
    assert 'changed: title (person), kit' in said and 'it was "The Good Shepherd". The pastor\'s correction' in said and "noted: transcript (agent)" in said, said


def test_what_an_older_kit_made_is_found(church, capsys):
    for n, version in enumerate(("0.6.3", "0.7.1", "")):
        record = church.sermon(f"2026-03-0{n + 1}-x", transcript=True)
        record["sources"]["transcript"]["kit"] = version
        church.records.save(record)
    code, said = church.kit("find", "--part", "transcript", "--before", "0.7.1", capsys=capsys)
    assert code == 0 and "2026-03-01-x" in said and "2026-03-02-x" not in said and "1 sermons; 1 more were made by a version that is not known" in said, said
    assert "2026-03-02-x" in church.kit("find", "--part", "transcript", "--since", "0.7.1", "--tool", "transcribe", capsys=capsys)[1]
    assert church.kit("find", "--part", "shoe", capsys=capsys)[0] == 1 and church.kit("find", "--part", "title", "--before", "last", capsys=capsys)[0] == 1


def test_a_record_is_written_in_a_fixed_order_with_bookkeeping_on_one_line(church):
    records = church.records
    church.flow("weekly", 'title = "W"\n[steps.import]\ntool = "import-podcast"\n[steps.read]\ntool = "read-transcript"\n')
    record = church.sermon(flow="weekly", summary="S", passage="John 10", topics=["Grace"],
                           sections=[{"topic": "Prayer", "start": 200, "end": 204, "note": ""}])
    records.put(record, "speaker", "John Smith", by="tool", tool="import-podcast", at="2026-03-08T18:00:00+00:00")
    church.progress.step(record, "weekly", "import").update(done="2026-03-08T18:00:00+00:00", tool="import-podcast", by="tool")
    church.history.add(record, "noted", note="N", at="2026-03-08T18:00:00+00:00")
    records.save(record)
    text, kit = records.path_for(record["id"]).read_text(encoding="utf-8"), church.history.kit()
    keys = list(json.loads(text))
    assert keys == ["id", "type", "title", "date", "speaker", "passage", "summary", "topics", "sections", "public", "sources", "history"]
    assert f'  "speaker": {{"by": "tool", "tool": "import-podcast", "at": "2026-03-08T18:00:00+00:00", "kit": "{kit}"}}' in text
    assert '  {"topic": "Prayer", "start": 200, "end": 204, "note": ""}' in text
    assert f'  {{"at": "2026-03-08T18:00:00+00:00", "kit": "{kit}", "what": "noted", "note": "N"}}' in text
    work = church.progress.path_for(record["id"]).read_text(encoding="utf-8")
    assert '   "import": {"done": "2026-03-08T18:00:00+00:00", "tool": "import-podcast", "by": "tool"}' in work
    assert records.read(record["id"]) == json.loads(text)


def test_a_transcript_is_a_file_of_its_own_with_a_sentence_on_each_line(church):
    records = church.records
    record = church.sermon(transcript=True)
    made = record["transcript"].pop("made")  # a fingerprint of the sentences as the kit wrote them
    assert record["transcript"] == {"file": "transcripts/2026-03-08-the-good-shepherd.json", "model": "test", "duration": 204.0,
                                    "sermon_bounds": {"start": 0, "end": 204.0}}  # of a recording that is kept nowhere
    assert made == records.words_fingerprint({"segments": SEGMENTS}) and made.startswith("sha256:")
    lines = (church.home / "data" / record["transcript"]["file"]).read_text(encoding="utf-8").splitlines()
    assert '  [70.0, 75.0, "The shepherd knows his sheep."],' in lines
    assert records.get(record, "transcript")["segments"] == SEGMENTS
    (church.home / "data" / record["transcript"]["file"]).unlink()
    assert not records.has(record, "transcript")  # a pointer to a file that is gone is not a transcript


def test_renaming_a_sermon_moves_everything_kept_under_its_id(church):
    records = church.records
    record = church.sermon("2026-03-08-sermon", transcript=True)
    work = church.home / "work" / "2026-03-08-sermon"
    work.mkdir(parents=True)
    (work / "recording.mp3").write_bytes(b"sound")
    records.rename(record, "2026-03-08-the-good-shepherd")
    assert record["id"] == "2026-03-08-the-good-shepherd"
    assert not records.path_for("2026-03-08-sermon").exists() and records.path_for(record["id"]).exists()
    assert record["transcript"]["file"] == "transcripts/2026-03-08-the-good-shepherd.json" and records.has(record, "transcript")
    assert (church.home / "work" / record["id"] / "recording.mp3").exists() and not work.exists()


def test_new_ids_do_not_collide(church):
    records = church.records
    assert records.new_id("2026-03-08", "The Good Shepherd!", set()) == "2026-03-08-the-good-shepherd"
    assert records.new_id("2026-03-08", "The Good Shepherd", {"2026-03-08-the-good-shepherd"}) == "2026-03-08-the-good-shepherd-2"


def test_a_tool_that_works_on_one_place_is_given_the_wording_for_that_place(church):
    """A sermon cut from a live stream has a place with no wording (the stream), and that
    must not stand in the way of posting it elsewhere."""
    record = church.sermon()
    put_places(record, {"stream": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}}, by="tool", tool="import-youtube")
    church.records.put(record, "wording", {"youtube": {"title": "T", "words": "W"}, "facebook": {"title": "F", "words": "X"}}, by="agent", tool="write-posts")
    get = church.records.get
    assert get(record, "wording", {"place": "youtube"}) == {"youtube": {"title": "T", "words": "W"}}
    assert get(record, "wording", {"place": "vimeo"}) is None  # nothing was written for that place
    assert get(record, "wording", {"place": "stream"}) is None
    assert set(get(record, "wording", {"places": ["youtube", "facebook"]})) == {"youtube", "facebook"}

    step = church.flows.Step(id="youtube", tool="post", settings={"place": "youtube"})
    assert church.runner.make_job(step, record).needs["wording"] == {"youtube": {"title": "T", "words": "W"}}


def test_the_history_is_told_by_the_churchs_own_days(church, capsys):
    record = church.sermon()
    church.history.add(record, "noted", note="Late on Sunday.", at="2026-03-09T02:00:00+00:00")
    church.history.add(record, "noted", note="After it.", at="2026-03-08T21:30:00-05:00")
    church.records.save(record)
    said = church.kit("show", record["id"], capsys=capsys)[1]
    assert "2026-03-08  noted" in said and "2026-03-09" not in said, said
