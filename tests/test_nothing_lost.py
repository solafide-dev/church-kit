"""No command deletes a church's work, or writes over it, without a word: what a person made or corrected is asked about, a copy
of it is kept, and what is wrong or will not be kept is said."""

import json

import pytest

from conftest import REPO, SEGMENTS, git, put_file
from test_clips import CLIP, ID, a_sermon, ready_to_post
from test_edges import _asks, cut, cutting  # noqa: F401
from test_library import CHORUS, ONE, library, openlp, read_in, song  # noqa: F401
from test_linking import PAGE, muse  # noqa: F401
from test_reports import FAULT, hub  # noqa: F401
from test_tools import needs_ffmpeg
from test_transcripts import recorded, transcriber
from test_updating import apart  # noqa: F401

SAID = {"model": "large-v3-turbo", "duration": 204.0, "filled": [], "unheard": [], "refill": 2.0, "segments": [*SEGMENTS[:4], [200.0, 204.0, "Let us give thanks."]]}


def kept(church, name: str) -> list:
    """The copies the kit kept of a file, oldest first."""
    folder = church.home / "work/dropped"
    return sorted(p for p in folder.rglob("*") if p.is_file() and p.name.startswith(name)) if folder.is_dir() else []


def correct(church, record, was="The shepherd knows his sheep.", now="The Shepherd knows His sheep."):
    """A person corrects a transcript by hand, in its file."""
    path = church.home / "data" / record["transcript"]["file"]
    text = path.read_text(encoding="utf-8")
    assert was in text
    path.write_text(text.replace(was, now), encoding="utf-8")
    return path


def picture(church, name, colour):
    from PIL import Image

    path = church.home / name
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (1920, 1080), colour).save(path)
    return path


# What is set (45) --------------------------------------------------------------------------


@pytest.mark.parametrize("piece", ["public", "hidden"])
def test_a_word_that_is_no_yes_and_no_no_hides_nothing(church, capsys, piece):
    record = church.sermon()
    before = church.read(f"data/sermons/{record['id']}.json")
    for word in ("maybe", "", "ture", "on the website"):
        code, said = church.kit("set", record["id"], piece, word, capsys=capsys)
        assert code == 1 and "true or false" in said and "Nothing was set" in said, said
    assert church.read(f"data/sermons/{record['id']}.json") == before
    assert church.kit("set", record["id"], piece, "No", capsys=capsys)[0] == 0
    assert church.records.read(record["id"])["public"] is (False if piece == "public" else None) or piece == "hidden"


# A transcript and a picture that are taken off, or replaced (46) ------------------------------


def test_a_corrected_transcript_is_not_taken_off_without_asking_and_a_copy_is_kept(church, capsys):
    record = church.sermon(transcript=True)
    path = correct(church, record)
    corrected = path.read_text(encoding="utf-8")
    code, said = church.kit("unset", record["id"], "transcript", capsys=capsys)
    assert code == 1 and "a person" in said and "--replace" in said and path.read_text(encoding="utf-8") == corrected, said
    assert "transcript" in church.records.read(record["id"])
    code, said = church.kit("unset", record["id"], "transcript", "--replace", capsys=capsys)
    copy = kept(church, record["id"])
    assert code == 0 and not path.exists() and [c.read_text(encoding="utf-8") for c in copy] == [corrected], said
    assert copy[0].relative_to(church.home).as_posix() in said, said
    # And it can be put back from there, as a person's.
    assert church.kit("set", record["id"], "transcript", church.home / "not-there.json", capsys=capsys)[0] == 1
    code, said = church.kit("set", record["id"], "transcript", copy[0], capsys=capsys)
    assert code == 0 and path.read_text(encoding="utf-8") == corrected and church.transcripts.persons(church.records.read(record["id"])), said


def test_a_picture_a_person_gave_is_asked_about_and_the_kits_own_only_kept(church, capsys):
    record = church.sermon()
    church.kit("set", record["id"], "picture", picture(church, "ours.png", "#1a7fc8"), capsys=capsys)
    path = church.home / f"data/pictures/{record['id']}.jpg"
    was = path.read_bytes()
    code, said = church.kit("unset", record["id"], "picture", capsys=capsys)
    assert code == 1 and "a person gave" in said and path.read_bytes() == was, said
    assert church.kit("unset", record["id"], "picture", "--replace", capsys=capsys)[0] == 0
    assert not path.exists() and [c.read_bytes() for c in kept(church, record["id"])] == [was]
    # One that a tool made goes at once, as before, and a copy of it is kept too.
    record = church.records.read(record["id"])
    church.records.put(record, "picture", {"file": str(picture(church, "made.png", "#aa3300"))}, by="tool", tool="make-card")
    church.records.save(record)
    code, said = church.kit("unset", record["id"], "picture", capsys=capsys)
    assert code == 0 and "work/dropped/" in said and len(kept(church, record["id"])) == 2, said


def test_what_a_person_gave_is_kept_when_another_takes_its_place(church, capsys, monkeypatch):
    record = church.sermon(transcript=True)
    corrected = correct(church, record).read_text(encoding="utf-8")
    # A person hands in another.
    church.kit("set", record["id"], "picture", picture(church, "one.png", "#1a7fc8"), capsys=capsys)
    was = (church.home / f"data/pictures/{record['id']}.jpg").read_bytes()
    said = church.kit("set", record["id"], "picture", picture(church, "two.png", "#aa3300"), capsys=capsys)[1]
    assert was in [c.read_bytes() for c in kept(church, record["id"])] and "work/dropped/" in said, said
    # The church said that the kit's may take its place.
    recorded(church, church.records.read(record["id"]))
    transcriber(church, monkeypatch)
    code, said = church.kit("transcripts", "--again", "--replace", record["id"], capsys=capsys)
    assert code == 0 and corrected in [c.read_text(encoding="utf-8") for c in kept(church, record["id"]) if c.suffix == ".json"], said
    assert "Words said again." in church.read(f"data/transcripts/{record['id']}.json")


def test_two_copies_on_one_day_stand_beside_each_other(church, capsys):
    record = church.sermon()
    for colour in ("#1a7fc8", "#aa3300", "#00aa33"):
        church.kit("set", record["id"], "picture", picture(church, "p.png", colour), capsys=capsys)
    assert len({c.read_bytes() for c in kept(church, record["id"])}) == 2


# Sent to a folder (155) ---------------------------------------------------------------------


def test_every_file_in_a_folder_has_its_date_and_what_it_is_of_in_its_name(church, capsys):
    office = church.home / "office"
    office.mkdir()
    church.write("config/folder.toml", f'path = "{office.as_posix()}"\n')

    def made(record, what):
        church.write(f"work/{church.records.ref(record)}/video.mp4", what)
        put_file(record, "video", {"file": "video.mp4"})
        church.records.save(record)
        return church.records.ref(record)

    one, two = made(church.sermon("2026-03-08-the-good-shepherd"), "one"), made(church.sermon("2026-03-08-the-vine", title="The Vine"), "two")  # on one day
    there = lambda: {p.name: p.read_text() for p in office.iterdir() if not p.name.startswith(".")}
    for name in (one, two):
        code, said = church.kit("send", "video", name, "--to", "folder", capsys=capsys)
        assert code == 0, said
    assert there() == {f"{one}-video.mp4": "one", f"{two}-video.mp4": "two"}
    # A new version takes the place of its own.
    made(church.records.read(one), "one, better")
    assert church.kit("send", "video", one, "--to", "folder", capsys=capsys)[0] == 0
    assert there() == {f"{one}-video.mp4": "one, better", f"{two}-video.mp4": "two"}
    # Also when the sermon has taken its real id since.
    record = church.records.read(two)
    church.records.rename(record, "2026-03-08-the-true-vine")
    assert church.kit("send", "video", record["id"], "--to", "folder", capsys=capsys)[0] == 0
    assert there() == {f"{one}-video.mp4": "one, better", "2026-03-08-the-true-vine-video.mp4": "two"}
    # One that somebody else has put under that name is never written over.
    (office / f"{one}-video.mp4").write_text("theirs")
    made(church.records.read(one), "one, once more")
    code, said = church.kit("send", "video", one, "--to", "folder", capsys=capsys)
    assert code != 0 and "Nothing was sent" in said and there()[f"{one}-video.mp4"] == "theirs", said


def test_a_sermon_and_a_service_of_one_name_and_day_do_not_share_a_file(church):
    named = church.tool("send").named
    sermon, service_ = church.sermon("2026-12-27-morning-worship", date="2026-12-27"), church.records.new("service", "2026-12-27-morning-worship", name="Morning worship", date="2026-12-27", lines=[])
    church.records.save(service_)
    assert named(sermon, "video", "video.mp4")["under"] == "2026-12-27-morning-worship-video.mp4"
    assert named(service_, "video", "video.mp4")["under"] == "2026-12-27-morning-worship-service-video.mp4"  # a piece that both kinds may have


def test_a_churchs_own_place_that_knows_nothing_of_whose_it_is_still_takes_a_file(church, capsys):
    church.write("custom/providers/shelf/provider.toml", (REPO / "providers/folder/provider.toml").read_text(encoding="utf-8").replace('name = "folder"', 'name = "shelf"', 1))
    church.write("custom/providers/shelf/provider.py", "def copy_delivery_send(settings, file, what='', name='', log=print):\n    log(f'took {name}')\n")
    record = church.sermon()
    church.write(f"work/{record['id']}/video.mp4", "one")
    put_file(record, "video", {"file": "video.mp4"})
    church.records.save(record)
    code, said = church.kit("send", "video", record["id"], "--to", "custom-shelf", capsys=capsys)
    assert code == 0 and "took The Good Shepherd" in said, said


# The website's own templates (158) ------------------------------------------------------------


def test_a_change_to_the_churchs_page_templates_is_news_wherever_they_are(church):
    church.write("church.toml", church.read("church.toml").replace("schema = 2", "schema = 3"))
    church.write("design/design.toml", '[website]\ntemplates = "resources/pages"\n')
    church.write("resources/pages/sermon.html", "one")
    church.settings.settings.cache_clear()
    before = church.live.around()
    church.write("resources/pages/sermon.html", "two")
    assert church.live.around() != before
    workflow = (REPO / ".github/workflows/site.yml").read_text(encoding="utf-8")
    assert "- resources/**" in workflow.partition("workflow_dispatch:")[0]


# Transcribed again (204, 210, 211) --------------------------------------------------------------


def test_each_transcript_made_again_says_its_own_reason(church, capsys, monkeypatch):
    ids = ["2026-03-01-one", "2026-03-08-two", "2026-03-15-three"]
    for name in ids:
        recorded(church, church.sermon(name, date=name[:10], transcript=True))
    transcriber(church, monkeypatch)
    code, said = church.kit("transcripts", "--again", *ids, capsys=capsys)
    assert code == 0, said
    notes = [next(line["note"] for line in church.records.read(i)["history"] if "transcript" in line.get("parts", [])) for i in ids]
    assert len(set(notes)) == 1 and notes[0].startswith("Transcribed again."), notes


def test_a_stop_before_the_record_is_saved_leaves_the_transcript_the_kits(church):
    record = church.sermon(transcript=True)
    church.records.put(record, "transcript", SAID, by="tool", tool="transcribe")  # and the machine stops here
    again = church.records.read(record["id"])
    assert church.records.corrected(again) is False and church.transcripts.may_replace(again)[0] and not church.transcripts.persons(again)
    assert church.records.put(again, "transcript", {**SAID, "duration": 203.0}, by="tool", tool="transcribe") == "set"
    church.records.save(again)
    # A person's correction after such a stop is theirs all the same.
    church.records.put(again, "transcript", SAID, by="tool", tool="transcribe")
    correct(church, again)
    assert church.records.corrected(church.records.read(record["id"])) is True


def test_taking_a_made_up_line_out_leaves_a_persons_transcript_theirs(church, capsys):
    record = church.sermon()
    church.records.put(record, "transcript", {**SAID, "filled": [[60.0, 72.0]], "segments": [[0.0, 4.0, "The shepherd knows his sheep."], [62.0, 64.0, "We'll be right back."],
                                                                                              [80.0, 84.0, "Let us pray."]]}, by="tool", tool="transcribe")
    church.records.save(record)
    corrected = correct(church, record).read_text(encoding="utf-8")
    code, said = church.kit("transcripts", "--fix", "--replace", record["id"], capsys=capsys)
    assert code == 0 and "took out" in said and corrected in [c.read_text(encoding="utf-8") for c in kept(church, record["id"])], said
    assert church.transcripts.persons(church.records.read(record["id"]))
    church.kit("transcripts", record["id"], "--put-back", "We'll be right back.", capsys=capsys)
    assert church.transcripts.persons(church.records.read(record["id"])) and "The Shepherd knows" in church.read(f"data/transcripts/{record['id']}.json")


def test_a_transcript_a_person_handed_in_is_not_taken_for_the_kits_after_a_stop(church):
    record = church.sermon(transcript=True)
    theirs = {**SAID, "segments": [[0.0, 4.0, "Written down by hand."]]}
    church.records.put(record, "transcript", theirs, by="person")  # and the machine stops here
    again = church.records.read(record["id"])
    assert church.transcripts.persons(again) and church.records.put(again, "transcript", SAID, by="tool", tool="transcribe") == "kept"


def test_trying_a_hint_leaves_the_sermons_own_files_as_they_are(church, capsys, monkeypatch):
    record = church.sermon()
    recorded(church, record)
    files = {name: church.write(f"work/{record['id']}/{name}", f"the {name} of the sermon") for name in ("words.json", "sound.json")}

    def run(job):
        for name in files:
            (job.work / name).write_text("of the trial", encoding="utf-8")
        assert church.records.recording_path(record).exists()
        return {"transcript": SAID}

    transcriber(church, monkeypatch, run)
    code, said = church.kit("transcripts", "--hint", "--words", "Okafor", record["id"], capsys=capsys)
    assert code == 0, said
    assert {name: path.read_text(encoding="utf-8") for name, path in files.items()} == {name: f"the {name} of the sermon" for name in files}


# The church's look (205) --------------------------------------------------------------------------


def test_a_picture_brought_in_under_a_name_that_is_there_keeps_the_one_before(church, capsys):
    church.write("design/design.toml", "")
    first, second = picture(church, "a/l.png", "#1a7fc8"), picture(church, "b/l.png", "#aa3300")
    take = lambda path, *more: church.kit("design", "take", path, "--as", "l.png", "--from", "Ann", *more, capsys=capsys)
    was = first.read_bytes()
    assert take(first)[0] == 0
    code, said = take(second)
    dropped = [p for p in (church.home / "design/dropped").rglob("*") if p.is_file()]
    assert code == 0 and (church.home / "design/art/l.png").read_bytes() == second.read_bytes(), said
    assert [p.read_bytes() for p in dropped] == [was] and dropped[0].relative_to(church.home).as_posix() in said, said
    take(second)  # the same once more: nothing is replaced, so nothing is kept
    assert len([p for p in (church.home / "design/dropped").rglob("*") if p.is_file()]) == 1
    # One that cannot be brought in leaves the one that is there.
    assert take(first, "--trim", "99")[0] == 1 and (church.home / "design/art/l.png").read_bytes() == second.read_bytes()


def test_a_weeks_picture_is_kept_when_another_takes_its_place(church, capsys):
    church.write("design/design.toml", '[card]\npicture = "weekly"\n')
    record = church.sermon()
    first, second = picture(church, "a/x.png", "#1a7fc8"), picture(church, "b/x.png", "#aa3300")
    bring = lambda path: church.kit("design", "picture", path, "--for", record["id"], "--is", "ours", "--from", "Ann", capsys=capsys)
    assert bring(first)[0] == 0
    code, said = bring(second)
    assert code == 0 and [c.read_bytes() for c in kept(church, "art")] == [first.read_bytes()] and "work/dropped/" in said, said


# Saved orders (206, 207) ----------------------------------------------------------------------------


def service(church, *labels, day="2026-12-27"):
    record = church.records.new("service", f"{day}-morning", name="Morning", date=day, lines=[{"label": label, "kind": "other"} for label in labels])
    church.records.save(record)
    return church.records.ref(record)


def test_a_saved_order_is_not_replaced_without_asking(church, capsys):
    one, two = service(church, "Welcome", "Prayer"), service(church, "Welcome", "Sermon", "Blessing", day="2027-01-03")
    assert church.kit("save-order", one, "Morning worship", capsys=capsys)[0] == 0
    path = church.home / "data/saved-orders/morning-worship.json"
    was = path.read_text(encoding="utf-8")
    code, said = church.kit("save-order", two, "MORNING worship", capsys=capsys)
    assert code == 1 and "Morning worship" in said and "--replace" in said and path.read_text(encoding="utf-8") == was, said
    assert church.kit("save-order", one, "Morning worship", capsys=capsys)[0] == 0  # the very same: nothing is replaced
    code, said = church.kit("save-order", two, "MORNING worship", "--replace", capsys=capsys)
    order = church.records.read("saved-order/morning-worship")
    assert code == 0 and [line["label"] for line in order["lines"]] == ["Welcome", "Sermon", "Blessing"], said
    assert [c.read_text(encoding="utf-8") for c in kept(church, "morning-worship")] == [was] and "work/dropped/" in said, said
    assert order["history"][-1]["parts"] == ["lines"] and two in order["history"][-1]["note"], order


def test_two_saved_orders_are_never_one_file(church, capsys):
    one, two = service(church, "Welcome"), service(church, "Prayer", day="2027-01-03")
    names = ["First Sunday", "First, Sunday!", "主日", "晚祷"]
    for name, which in zip(names, (one, two, one, two)):
        code, said = church.kit("save-order", which, name, capsys=capsys)
        assert code == 0, said
    held = {r["name"]: r["lines"][0]["label"] for r in church.records.every(on="saved-order")}
    assert held == dict(zip(names, ("Welcome", "Prayer", "Welcome", "Prayer"))), held
    assert not (church.home / "data/saved-orders/sermon.json").exists()


# The check itself (208) --------------------------------------------------------------------------------


@pytest.mark.parametrize("where, text", [
    ("data/songs/harbor-lamp.json", "{"), ("data/songs/harbor-lamp.json", "[1]"), ("data/people/ann.json", "{"), ("data/kit.json", "{"), ("data/kit.json", "[]"),
    ("data/sermons/2026-03-01-x.json", "[]"), ("data/sermons/2026-03-01-x.json", "{"), ("data/sermons/2026-03-01-x.json", "{}"), ("data/services/2026-03-01-x.json", "{"),
    ("data/progress/church/lawn.json", "{"), ("data/progress/church/lawn.json", "[]"), (f"data/progress/sermon/{ID}.json", "{"), (f"data/transcripts/{ID}.json", "{"),
    ("data/clips/x.json", "{")])
def test_check_names_a_broken_file_and_goes_on_to_the_rest(church, capsys, where, text):
    church.flow("lawn", 'title = "Lawn"\non = "church"\n[steps.ask]\npause = "Who mows?"\n')
    record = church.sermon(ID, transcript=True)
    record["picture"] = {"file": "pictures/not-there.jpg"}  # another error, which is to be named too
    church.records.save(record)
    song = church.records.new("song", "a-lamp", title="A Lamp", parts=[{"id": "v1", "kind": "verse", "lines": ["Shine on."]}])
    church.records.save(song)
    church.records.save(church.records.new("service", "2026-03-08-morning", name="Morning", date="2026-03-08", lines=[{"label": "Song", "kind": "song", "title": "A Lamp", "song": "a-lamp"}]))
    church.records.save(church.records.new("clip", f"{ID}-voice", sermon=ID, title="Voice", stretch={"start": 70.0, "end": 75.0, "said": "The shepherd knows his sheep."}))
    church.write(where, text)
    church.people.forget()
    code, said = church.kit("check", capsys=capsys)
    assert code == 1 and f"error: {where}: " in said and "not-there.jpg" in said, said
    code, said = church.kit("save", "x", capsys=capsys)
    assert code != 0, said


def test_a_whole_run_of_a_church_flow_is_no_error(church, capsys):
    church.flow("lawn", 'title = "Lawn"\non = "church"\n[steps.ask]\npause = "Who mows?"\n')
    church.records.begin_run("lawn", "Lawn")
    assert not [e for e in church.check.check().errors if "progress" in e]


# Songs (209) ----------------------------------------------------------------------------------------------


def test_two_songs_with_other_words_are_asked_about_whatever_they_are_called(library, capsys):  # noqa: F811
    openlp(library, "only", "Only the Rock", {"v1": ["Another line altogether,", "And one more after it."], "c1": CHORUS})
    read_in(library, capsys)
    code, said = library.kit("songs", "--same", "the-solid-rock", "only-the-rock", capsys=capsys)
    path = library.home / "data/songs/only-the-rock.json"
    assert code == 1 and "Their words are not the same" in said and path.exists(), said
    was = path.read_text(encoding="utf-8")
    code, said = library.kit("songs", "--same", "the-solid-rock", "only-the-rock", "--words", "the-solid-rock", capsys=capsys)
    assert code == 0 and not path.exists() and [c.read_text(encoding="utf-8") for c in kept(library, "only-the-rock")] == [was], said
    assert " ".join(ONE) in " ".join(line for p in song(library, "the-solid-rock")["parts"] for line in p["lines"])


# Posted already (212, 213) -----------------------------------------------------------------------------------


@needs_ffmpeg
def test_a_sermon_posted_by_hand_is_not_cut_again_without_a_word(cut, capsys):  # noqa: F811
    cut.kit("set", cut.id, "posts", '{"at": "youtube", "url": "https://www.youtube.com/watch?v=abc12345678"}', capsys=capsys)
    before = cut.records.get(cut.records.read(cut.id), "sermon_bounds")
    code, said = _asks(cut, capsys, 22, 146)
    assert code == 1 and "posted as it is (youtube)" in said and "Nothing was set" in said, said
    assert cut.records.get(cut.records.read(cut.id), "sermon_bounds") == before
    assert _asks(cut, capsys, 3, 100, "--further")[0] == 0


def test_a_clip_whose_words_nobody_can_compare_does_not_go_out(church, capsys):
    ready_to_post(church)
    assert church.kit("unset", ID, "transcript", capsys=capsys)[0] == 0
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 1 and "Nothing was posted" in said and "no transcript" in said, said
    assert any("no transcript" in w for w in church.check.check().warnings)


def test_a_clip_of_a_sermon_that_never_had_a_transcript_still_goes(church, capsys):
    church.sermon(ID)
    ready_to_post(church)
    assert "said" not in church.records.read(CLIP)["stretch"]
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert "Nothing was posted" not in said and "The job is written" in said, said


# The agent's skills (270, 276) ----------------------------------------------------------------------------------


def test_a_skill_in_the_kits_folder_is_said_not_to_be_saved(pushed, capsys):
    church = pushed
    church.write(".agents/skills/snow/SKILL.md", PAGE.format("snow"))
    church.write("agent/hurdles.md", "Something to save.\n")
    code, said = church.kit("save", "Snow", capsys=capsys)
    assert code == 0 and "snow" in said and "custom/skills/snow" in said and "not saved" in said, said
    assert "snow" not in git(church.home, "ls-files")
    assert any("custom/skills/snow" in w for w in church.check.check().warnings)
    (church.home / "custom/skills").mkdir(parents=True)
    (church.home / ".agents/skills/snow").rename(church.home / "custom/skills/snow")
    said = church.kit("save", "Snow", capsys=capsys)[1]
    assert "not saved" not in said and "custom/skills/snow/SKILL.md" in git(church.home, "ls-files"), said


def test_the_skills_are_linked_again_after_the_folder_was_moved(muse, tmp_path):  # noqa: F811
    muse.write("custom/skills/two-services/SKILL.md", PAGE.format("two-services"))
    old = tmp_path / "old place"
    for at, name in ((".agents/skills", "church-people"), (".agents/skills", "church-flows"), ("custom/skills", "two-services")):
        (muse.mine / name).symlink_to(old / at / name)  # as they are once the church's folder was moved away from there
    (muse.mine / "theirs").symlink_to(tmp_path / "elsewhere/skills/theirs")  # dead too, and none of ours
    assert "links there lead nowhere" in muse.do("skills")[1]
    code, said = muse.do("skills", "link")
    assert code == 0 and "All 3 skills are linked" in said and "is your own" not in said, said
    assert (muse.mine / "church-people").resolve() == (muse.home / ".agents/skills/church-people").resolve()
    assert (muse.mine / "theirs").is_symlink()


# An update (274) ---------------------------------------------------------------------------------------------------


def test_what_is_saved_while_an_update_runs_stays(apart, capsys, monkeypatch):  # noqa: F811
    church, whole, times = apart, apart.update._index, []

    def meanwhile(at):
        times.append(1)
        if len(times) == 1:  # a reminder, or another agent, saves
            church.write("agent/hurdles.md", "A hurdle\n")
            git(church.home, "add", "agent/hurdles.md")
            git(church.home, "commit", "-q", "-m", "A hurdle")
        return whole(at)

    monkeypatch.setattr(church.update, "_index", meanwhile)
    code, said = church.kit("update", capsys=capsys)
    assert code == 0 and "now has ChurchKit 1.2.0" in said, said
    assert (church.home / "agent/hurdles.md").read_text() == "A hurdle\n" and "agent/hurdles.md" in git(church.home, "ls-tree", "-r", "--name-only", "HEAD")
    assert git(church.home, "log", "-1", "--format=%s", "HEAD^") == "A hurdle" and git(church.home, "status", "--porcelain") == ""


# A report (275) --------------------------------------------------------------------------------------------------------


def test_a_report_stays_when_the_one_in_its_place_is_refused(hub):  # noqa: F811
    hub.do(*FAULT)
    first = hub.asked()[0]
    other = (*FAULT[:-1], "It stopped with an error, and no file was made.\nOSError: 28 no space for pictures")
    hub.hub.down = True
    assert hub.do(*other)[0] == 1 and hub.asked() == [first]
    hub.hub.down = False
    hub.hub.put(12, FAULT[1], first["body"])
    hub.do(*other, "--same", "99")
    assert hub.asked() == [first]
    hub.hub.issues.clear()
    assert hub.do(*other)[0] == 0 and len(hub.asked()) == 1 and hub.asked()[0]["id"] != first["id"]


# Anything else that a person wrote (46, for every piece) ------------------------------------------------------------------

LONG = "The shepherd knows his sheep, and lays down his life for them. " * 8


def test_what_a_person_wrote_is_not_taken_off_without_asking(church, capsys):
    record = church.sermon()
    church.kit("set", record["id"], "summary", LONG, capsys=capsys)
    church.records.put(record := church.records.read(record["id"]), "description", "Written by the agent.", by="agent", tool="read-transcript")
    church.records.save(record)
    before = church.read(f"data/sermons/{record['id']}.json")
    code, said = church.kit("unset", record["id"], "summary", capsys=capsys)
    assert code == 1 and "a person gave" in said and "--replace" in said and church.read(f"data/sermons/{record['id']}.json") == before, said
    code, said = church.kit("unset", record["id"], "summary", "--replace", capsys=capsys)
    copy = kept(church, "summary")
    assert code == 0 and [c.read_text(encoding="utf-8").strip() for c in copy] == [LONG.strip()] and copy[0].relative_to(church.home).as_posix() in said, said
    assert "summary" not in church.records.read(record["id"])
    code, said = church.kit("unset", record["id"], "description", capsys=capsys)  # an agent's goes at once, as before
    assert code == 0 and not kept(church, "description"), said


def test_the_words_for_a_place_are_held_to_the_same(church, capsys):
    record = church.sermon(work={"words": {"facebook": {"title": "T", "words": LONG}}})
    code, said = church.kit("unset", record["id"], "wording.facebook", capsys=capsys)
    assert code == 1 and "a person gave" in said and church.records.read(record["id"]).work["words"], said
    church.kit("set", record["id"], "wording", json.dumps({"facebook": {"title": "T", "words": "Shorter."}}), capsys=capsys)
    assert [json.loads(c.read_text(encoding="utf-8"))["words"] for c in kept(church, "wording.facebook")] == [LONG]
    assert church.kit("unset", record["id"], "wording.facebook", "--replace", capsys=capsys)[0] == 0
    assert "Shorter." in "".join(c.read_text(encoding="utf-8") for c in kept(church, "wording.facebook"))


def test_a_person_who_writes_anew_is_not_asked_and_the_old_words_are_kept(church, capsys):
    record = church.sermon()
    for piece in ("summary", "description", "note"):
        church.kit("set", record["id"], piece, LONG, capsys=capsys)
        code, said = church.kit("set", record["id"], piece, "Other words.", capsys=capsys)
        assert code == 0 and "work/dropped/" in said and [c.read_text(encoding="utf-8").strip() for c in kept(church, piece)] == [LONG.strip()], said
        assert church.kit("set", record["id"], piece, "Other words.", capsys=capsys)[0] == 0 and len(kept(church, piece)) == 1  # nothing replaced
        assert church.records.read(record["id"])[piece] == "Other words."
    clip = church.records.new("clip", f"{ID}-a", sermon=ID, title="First", stretch={"start": 1.0, "end": 9.0})
    church.records.save(clip)
    assert church.kit("set", f"clip/{ID}-a", "title", "Second", capsys=capsys)[0] == 0
    assert [c.read_text(encoding="utf-8").strip() for c in kept(church, "title") if "clip" in c.as_posix()] == ["First"]


def test_adding_to_what_a_person_gave_loses_nothing_and_keeps_no_copy(church, capsys):
    record = church.sermon()
    church.kit("set", record["id"], "media", '{"at": "youtube", "kind": "video", "url": "https://www.youtube.com/watch?v=abc12345678"}', capsys=capsys)
    church.kit("set", record["id"], "media", '{"at": "youtube", "play": false}', capsys=capsys)
    assert not kept(church, "media")


def test_a_file_a_person_handed_in_is_kept_when_another_has_its_name(church, capsys):
    record = church.sermon()
    for folder, what in (("a", "one"), ("b", "two")):
        path = church.write(f"{folder}/ours.srt", what)
        code, said = church.kit("set", record["id"], "subtitles", path, capsys=capsys)
        assert code == 0, said
    assert [c.read_text() for c in kept(church, "ours")] == ["one"] and church.read(f"work/{record['id']}/ours.srt") == "two"
