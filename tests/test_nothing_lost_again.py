"""What somebody who did not build it found in the mending that tests/test_nothing_lost.py holds, by its number in CK-114."""

import json

import pytest

from conftest import REPO, git, put_file
from test_clips import CLIP, ID, a_sermon, ready_to_post
from test_edges import _asks, cut, cutting  # noqa: F401
from test_linking import PAGE
from test_nothing_lost import SAID, correct, kept, picture
from test_people import begin, folk  # noqa: F401
from test_tools import needs_ffmpeg
from test_transcripts import recorded, transcriber


def texts(church, name):
    return [c.read_text(encoding="utf-8") for c in kept(church, name)]


def a_song(church, name, *lines, **more):
    song = church.records.new("song", name, title=name.replace("-", " ").title(), parts=[{"id": f"v{n}", "kind": "verse", "number": n, "lines": [line]} for n, line in enumerate(lines, 1)], **more)
    church.records.save(song)
    return church.home / f"data/songs/{name}.json"


# 1 and 13: songs


def test_the_words_of_the_song_that_stays_are_kept_when_the_others_are_used(church, capsys):
    path = a_song(church, "harbor-lamp", "A verse that Ann wrote.")
    a_song(church, "only-the-lamp", "Quite another verse.")
    was = path.read_text(encoding="utf-8")
    code, said = church.kit("songs", "--same", "harbor-lamp", "only-the-lamp", "--words", "only-the-lamp", capsys=capsys)
    assert code == 0 and was in texts(church, "harbor-lamp") and "history has them" not in said and "work/dropped/" in said, said


def test_words_that_differ_only_in_capitals_are_asked_about_too(church, capsys):
    a_song(church, "harbor-lamp", "I know His voice.")
    a_song(church, "the-lamp", "i know his voice")
    code, said = church.kit("songs", "--same", "harbor-lamp", "the-lamp", capsys=capsys)
    assert code == 1 and "capitals" in said and "--words" in said, said
    assert church.kit("songs", "--same", "harbor-lamp", "the-lamp", "--words", "harbor-lamp", capsys=capsys)[0] == 0


# 2: files in work/


FLOW = 'title = "S"\nexpects = ["title", "transcript"]\n[steps.subtitles]\ntool = "make-subtitles"\n'


def test_a_persons_captions_are_never_written_over_by_the_kits(church, capsys):
    church.flow("subs", FLOW)
    record = church.sermon(flow="subs", transcript=True)
    theirs = church.write("ours/subtitles.srt", "written by hand")
    here = church.home / f"work/{record['id']}/subtitles.srt"
    church.kit("set", record["id"], "subtitles", theirs, capsys=capsys)
    # Done again while theirs stands: theirs stays, in its file too.
    church.kit("do", record["id"], "subtitles", "--again", capsys=capsys)
    assert here.read_text() == "written by hand" and church.records.who_gave(church.records.read(record["id"]), "subtitles") == "person"
    # Taken off, and then made: theirs is kept.
    code, said = church.kit("unset", record["id"], "subtitles", "--replace", capsys=capsys)
    assert code == 0 and texts(church, "subtitles") == ["written by hand"] and "work/dropped/" in said, said
    church.kit("do", record["id"], "subtitles", "--again", capsys=capsys)
    assert "shepherd" in here.read_text() and texts(church, "subtitles") == ["written by hand"]
    # The kit's own, corrected in its file, is kept too when the kit makes it again.
    here.write_text("corrected by hand")
    church.kit("do", record["id"], "subtitles", "--again", capsys=capsys)
    assert "shepherd" in here.read_text() and "corrected by hand" in texts(church, "subtitles")
    before = len(kept(church, "subtitles"))
    church.kit("do", record["id"], "subtitles", "--again", capsys=capsys)
    assert len(kept(church, "subtitles")) == before  # the kit's own, as it wrote it, leaves nothing behind


def test_a_persons_file_is_put_back_when_the_tool_fails(church, capsys, monkeypatch):
    church.flow("subs", FLOW)
    record = church.sermon(flow="subs", transcript=True)
    church.kit("set", record["id"], "subtitles", church.write("ours/subtitles.srt", "written by hand"), capsys=capsys)
    module = church.tool("make-subtitles")

    def run(job):
        (job.work / "subtitles.srt").write_text("half")
        raise RuntimeError("stopped")

    monkeypatch.setattr(module, "run", run)
    church.kit("do", record["id"], "subtitles", "--again", capsys=capsys)
    assert (church.home / f"work/{record['id']}/subtitles.srt").read_text() == "written by hand"


# 3: whose a transcript is


def old_and_corrected(church):
    record = church.sermon()
    church.records.put(record, "transcript", {**SAID, "model": "large-v3-turbo + gemini"}, by="tool", tool="transcribe")
    record["transcript"].pop("made")
    church.records.save(record)
    return record, correct(church, record).read_text(encoding="utf-8")


def test_a_transcript_that_may_have_been_corrected_before_0_6_4_is_a_persons_everywhere(church, capsys, monkeypatch):
    record, corrected = old_and_corrected(church)
    recorded(church, church.records.read(record["id"]))
    code, said = church.kit("unset", record["id"], "transcript", capsys=capsys)
    assert code == 1 and "corrected by hand" in said, said
    assert church.records.put(church.records.read(record["id"]), "transcript", SAID, by="tool", tool="transcribe") == "kept"
    transcriber(church, monkeypatch)
    code, said = church.kit("transcripts", "--again", "--replace", record["id"], capsys=capsys)
    assert code == 0 and texts(church, record["id"]) == [corrected] and "Words said again." in church.read(f"data/transcripts/{record['id']}.json"), said


# 4 and 11: whose a file in a folder is


def test_no_sermon_takes_away_or_writes_over_the_file_of_another(church, capsys):
    church.flow("one", 'title = "O"\n[steps.take-in]\ntool = "take-in"\n[steps.look]\npause = "Fine?"\nafter = ["take-in"]\n')
    office = church.home / "office"
    office.mkdir()
    church.write("config/folder.toml", f'path = "{office.as_posix()}"\n')
    named = "2026-12-27-sermon"

    def begun(name, what):
        import struct
        import wave

        path = church.home / name / "recording.wav"
        path.parent.mkdir()
        with wave.open(str(path), "wb") as out:
            out.setnchannels(1), out.setsampwidth(2), out.setframerate(8000)
            out.writeframes(struct.pack("<h", what) * 16000)
        before = {r["id"] for r in church.records.every()}
        code, said = church.kit("start", "one", "--file", path, "--date", "2026-12-27", capsys=capsys)
        assert code == 0, said
        return next(r["id"] for r in church.records.every() if r["id"] not in before), path.read_bytes()

    send = lambda name: church.kit("send", "recording", name, "--to", "folder", capsys=capsys)
    morning, am = begun("am", 100)
    assert morning == named and send(morning)[0] == 0
    church.kit("set", morning, "title", "Living Hope", capsys=capsys)
    evening, pm = begun("pm", 900)
    assert evening != morning  # an id that another had is not given again
    assert send(evening)[0] == 0 and send("2026-12-27-living-hope")[0] == 0
    there = [p.read_bytes() for p in office.iterdir() if not p.name.startswith(".")]
    assert sorted(map(hash, there)) == sorted(map(hash, (am, pm)))
    # Two that had one id, from before: the other's is neither written over nor taken away.
    listed = json.loads((office / ".churchkit.json").read_text())
    entry = next(k for k in listed if "living-hope" in k)
    listed[entry]["of"] = "somebody else"
    (office / ".churchkit.json").write_text(json.dumps(listed))
    (church.home / "work/2026-12-27-living-hope/recording.wav").write_bytes(pm)
    code, said = send("2026-12-27-living-hope")
    assert code != 0 and "Nothing was sent" in said and (office / entry).read_bytes() == am, said


def test_a_bulletin_keeps_its_name_when_a_sermon_gets_the_same_id(church):
    named = church.tool("send").named
    service = church.records.new("service", "2026-12-27-morning-worship", name="Morning worship", date="2026-12-27", lines=[])
    church.records.save(service)
    before = named(service, "bulletin", "bulletin.pdf")["under"]
    church.sermon("2026-12-27-morning-worship", date="2026-12-27")
    assert named(service, "bulletin", "bulletin.pdf")["under"] == before == "2026-12-27-morning-worship-bulletin.pdf"


# 5: what counts as lost


def test_an_order_put_in_another_order_is_kept(church, capsys):
    lines = lambda *names: [{"label": n, "kind": "other"} for n in names]
    service = church.records.new("service", "2026-12-20-eve", name="Eve", date="2026-12-20", lines=lines("Hymn", "Prayer", "Hymn"))
    church.records.save(service)
    for number, order in enumerate((("Prayer", "Hymn"), ("Hymn", "Prayer")), 1):
        church.kit("set", "service/2026-12-20-eve", "lines", json.dumps(lines(*order)), capsys=capsys)
        assert len(kept(church, "lines")) == number
    church.kit("set", "service/2026-12-20-eve", "lines", json.dumps(lines("Hymn", "Welcome", "Prayer")), capsys=capsys)
    assert len(kept(church, "lines")) == 2  # one put in between: all that was there is there


def test_what_a_command_writes_past_put_is_kept_too(church):
    """Every record is saved in one place, and what a person wrote is looked at there."""
    record = church.sermon(summary="By hand.")
    record["summary"] = "Another."
    church.records.save(record)
    assert texts(church, "summary") == ["By hand.\n"]


# 6: a picture that cannot be used


def test_a_picture_that_cannot_be_used_leaves_the_one_that_is_there(church, capsys):
    church.write("design/design.toml", '[card]\npicture = "weekly"\n')
    record = church.sermon()
    bring = lambda path, *more: church.kit("design", "picture", path, "--for", record["id"], "--is", "ours", "--from", "Ana", *more, capsys=capsys)
    first = picture(church, "a/a.png", "#1a7fc8")
    assert bring(first)[0] == 0
    here = church.home / f"work/{record['id']}/design/card/art.png"
    assert bring(picture(church, "b/b.png", "#aa3300"), "--trim", "junk")[0] == 1 and here.read_bytes() == first.read_bytes() and not kept(church, "art")
    assert bring(here, "--trim", "40")[0] == 1 and here.read_bytes() == first.read_bytes()
    assert not [p for p in here.parent.iterdir() if p.name.startswith(".")]


def test_a_clips_picture_that_cannot_be_used_leaves_the_one_that_is_there(church, capsys):
    church.write("design/design.toml", "")
    a_sermon(church)
    from test_clips import a_clip

    a_clip(church)
    bring = lambda path, *more: church.kit("design", "picture", path, "--for", CLIP, "--is", "ours", "--from", "Ana", *more, capsys=capsys)
    first = picture(church, "a/a.png", "#1a7fc8")
    assert bring(first)[0] == 0
    here = church.home / f"work/{CLIP}/design/clip/art.png"
    assert bring(picture(church, "b/b.png", "#aa3300"), "--trim", "junk")[0] == 1 and here.read_bytes() == first.read_bytes()


# 7: check


@pytest.mark.parametrize("where, text", [
    ("data/kit.json", '{"format": "three"}'), ("data/kit.json", '{"format": true}'), (f"data/transcripts/{ID}.json", '{"segments": 3}'), (f"data/transcripts/{ID}.json", '{"segments": [3]}'),
    ("flows/bad.toml", "steps = 3"), ("flows/bad.toml", 'title = 3\n[steps.a]\ntool = 4\nafter = 5\n'), ("flows/bad.toml", 'title = "B"\n[steps.a]\ntool = "post"\nwith = 3\n'),
    ("flows/bad.toml", "title = "), ("config/make-bulletin.toml", "a = "), ("data/topics.json", "3"), (f"data/progress/sermon/{ID}.json", '{"flows": 3}'), ("data/clips/x.json", '{"id": "x", "type": "clip", "stretch": 3, "sermon": 4}')])
def test_check_names_whatever_is_broken_and_goes_on(church, capsys, where, text):
    record = church.sermon(ID, transcript=True)
    record["picture"] = {"file": "pictures/not-there.jpg"}
    church.records.save(record)
    church.write(where, text)
    church.people.forget()
    code, said = church.kit("check", capsys=capsys)
    assert code == 1 and "not-there.jpg" in said and any(line.startswith("error:") and where.rpartition("/")[2] in line for line in said.splitlines()), said


def test_a_flow_that_is_no_flow_stops_no_other_command(church, capsys):
    church.flow("subs", FLOW)
    church.write("flows/bad.toml", "steps = 3")
    code, said = church.kit("flows", capsys=capsys)
    assert "bad" in said and "subs" in said and "broke here" not in said, said


# 8: which post is the livestream's


@needs_ffmpeg
def test_a_post_with_an_opening_is_a_post(cut, capsys):  # noqa: F811
    cut.kit("set", cut.id, "media", json.dumps({"id": "ours", "at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abc12345678", "duration": 134, "sermon_bounds": {"start": 4, "end": 133.5}}), capsys=capsys)
    code, said = cut.kit("set", cut.id, "posts", '{"at": "youtube", "media": "ours"}', capsys=capsys)
    assert code == 0, said
    code, said = _asks(cut, capsys, 22, 146)
    assert code == 1 and "posted as it is (youtube)" in said, said


# 9: a clip with nothing to hold it against


def test_a_clip_given_other_ends_while_there_is_no_transcript_does_not_go_out(church, capsys):
    ready_to_post(church)
    church.kit("unset", ID, "transcript", capsys=capsys)
    church.kit("set", CLIP, "stretch", "11-23", "--note", "x", capsys=capsys)
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 1 and "Nothing was posted" in said and "no transcript" in said, said


# 10: beside every --replace, that somebody is asked first


def test_wherever_replace_is_printed_it_says_to_ask_first():
    import re

    wrong = []
    for path in [*(REPO / "kit").rglob("*.py"), *(REPO / "tools").rglob("*.py")]:
        text = path.read_text(encoding="utf-8")
        for found in re.finditer(r"churchkit [^\n]*--replace|with --replace", text):
            around = text[max(0, found.start() - 900):found.end() + 300].casefold()
            if "ask" not in around and "said so" not in around:
                wrong.append(f"{path.name}: {found[0][:90]}")
    for path in [*(REPO / "docs").rglob("*.md")]:
        text = path.read_text(encoding="utf-8")
        for found in re.finditer(r"--replace", text):
            if "ask" not in text[max(0, found.start() - 500):found.end() + 400].casefold():
                wrong.append(f"{path.name}: {text[found.start() - 60:found.end()]}")
    assert not wrong, wrong


def test_the_command_for_an_old_address_says_to_ask_first(church, capsys):
    record = church.sermon()
    for which in ("abc12345678", "xyz12345678"):
        said = church.kit("set", record["id"], "media", json.dumps({"at": "youtube", "kind": "video", "url": f"https://www.youtube.com/watch?v={which}"}), capsys=capsys)[1]
    assert "--replace" in said and "ask first" in said, said


# 12 and 13: what is not saved


def test_page_templates_in_a_folder_that_is_not_saved_are_said(pushed, capsys):
    church = pushed
    church.write("church.toml", church.read("church.toml").replace("schema = 2", "schema = 3"))
    church.write("design/design.toml", '[website]\ntemplates = "pages"\n')
    church.write("pages/sermon.html", "ours")
    church.settings.settings.cache_clear()
    code, said = church.kit("save", "Pages", capsys=capsys)
    assert code == 0 and "pages/" in said and "not saved" in said, said
    assert any("pages/" in w and "not saved" in w for w in church.check.check().warnings)
    church.write("design/design.toml", '[website]\ntemplates = "resources/pages"\n')
    church.write("resources/pages/sermon.html", "ours")
    church.settings.settings.cache_clear()
    assert not any("not saved" in w for w in church.check.check().warnings)


def test_a_page_of_the_kits_own_skills_that_was_changed_is_said(pushed, capsys):
    church = pushed
    church.write(".agents/skills/church-songs/SKILL.md", PAGE.format("church-songs"))
    church.write(".agents/skills/church-songs/skill.yaml", "# Written by `churchkit reference` from SKILL.md. Change that, and run it again.\n")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-q", "-m", "The kit's")
    git(church.home, "push", "-q")
    assert not any("church-songs" in w for w in church.check.check().warnings)
    church.write(".agents/skills/church-songs/SKILL.md", PAGE.format("church-songs") + "Ours too.\n")
    church.write(".agents/skills/church-songs/notes.md", "Ours.\n")
    church.write("agent/hurdles.md", "Something to save.\n")
    said = church.kit("save", "x", capsys=capsys)[1]
    assert ".agents/skills/church-songs/SKILL.md" in said and "notes.md" in said and "not saved" in said, said


# 13: people, and a picture replaced in its file


def test_an_address_is_kept_nowhere_but_with_the_person(folk, capsys):  # noqa: F811
    begin(folk)
    person = folk.records.path_for("person/john-carter")
    assert "john@example.org" in person.read_text(encoding="utf-8")
    folk.do("set", "person/john-carter", "reach", '[{"by": "email", "at": "new@example.org"}]')
    code, said = folk.do("people", "remove", "john-carter", "--by", "Ada Vale", "--way", "chat", "--words", "Take John off")
    assert code == 0 and not person.exists() and "work/dropped/" in said, said
    everything = "".join(p.read_text(encoding="utf-8") for p in (folk.home / "work/dropped").rglob("*") if p.is_file())
    assert "John Carter" in everything and "@" not in everything


def test_a_picture_replaced_in_its_file_is_a_persons(church, capsys):
    record = church.sermon()
    church.records.put(record, "picture", {"file": str(picture(church, "a.png", "#1a7fc8"))}, by="tool", tool="make-card")
    church.records.save(record)
    path = church.home / f"data/pictures/{record['id']}.jpg"
    assert not church.records.persons_own(record, "picture")
    path.write_bytes(b"by hand")
    code, said = church.kit("unset", record["id"], "picture", capsys=capsys)
    assert code == 1 and "by hand" in said, said
    assert church.records.put(church.records.read(record["id"]), "picture", {"file": str(picture(church, "b.png", "#aa3300"))}, by="tool", tool="make-card") == "kept" and path.read_bytes() == b"by hand"


def test_an_email_is_told_of_one_name_for_the_file():
    assert "under its own name" not in (REPO / "providers/email/built-in.md").read_text(encoding="utf-8")


# Found while looking for other cases of the same


def test_a_change_that_was_refused_before_stays_beside_the_next(folk):  # noqa: F811
    begin(folk)
    path = folk.home / "flows/sunday.toml"
    as_agreed = path.read_text(encoding="utf-8")
    for words in ("The first idea.", "The second idea."):
        path.write_text(as_agreed.replace("The card is right.", words), encoding="utf-8")
        folk.agreed._read_again()
        folk.do("agree")
        code, said = folk.do("agree", "--refuse", "1", "--by", "ada-vale", "--way", "chat", "--words", "No, leave it")
        assert code == 0, said
    copies = "".join(p.read_text(encoding="utf-8") for p in (folk.home / "work/_kit/refused").iterdir())
    assert "The first idea." in copies and "The second idea." in copies
