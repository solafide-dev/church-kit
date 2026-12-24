"""When something changes, what was made from it is made again, and approval is asked again."""

import json

import pytest

from conftest import says, REPO, ended, file, gave, put_file, steps

SLIDE = '''task = "make-a-slide"
kind = "program"
title = "Slide"
about = "A slide."
'''
SLIDE_CODE = '''
from PIL import Image
def run(job):
    file = job.folder / "slide.png"
    n = sum(map(ord, str(sorted((k, str(v)) for k, v in job.needs.items()))))
    Image.new("RGB", (64, 36), (n % 256, n // 256 % 256, 90)).save(file)
    job.log("slide for " + job.needs["title"])
    return {"picture": {"file": str(file)}}
'''
VIDEO = 'task = "make-a-video"\nkind = "program"\ntitle = "Video"\nabout = "A video."\n'
VIDEO_CODE = '''
def run(job):
    file = job.work / "video.mp4"
    file.write_text(job.needs["recording"]["file"])
    return {"video": {"file": str(file)}}
'''
LEVEL = 'task = "level-the-audio"\nkind = "program"\ntitle = "Level"\nabout = "Levels."\n'
LEVEL_CODE = '''
def run(job):
    file = job.work / "leveled.mp3"
    file.write_bytes(b"level")
    return {"loudness": -16.0, "recording": {"file": str(file), "kind": "audio", "duration": 60.0}}
'''
POST = '''task = "post-to-a-place"
kind = "program"
title = "Post"
about = "Posts."
[settings.place]
about = "Where."
default = ""
'''
POST_CODE = '''
from kit import ROOT
def run(job):
    place = job.settings["place"]
    with open(ROOT / "posted.txt", "a") as log:
        log.write(place + ": " + job.needs["wording"][place]["title"] + "\\n")
    return {"places": {place: {"id": "x", "url": f"https://example.org/{place}"}}}
'''
WORDS = 'task = "write-the-posts"\nkind = "program"\ntitle = "Words"\nabout = "Words."\n'
WORDS_CODE = '''
def run(job):
    return {"wording": {p: {"title": job.needs["title"], "words": "Hear " + job.needs["title"]} for p in ("youtube", "facebook")}}
'''
FLOW = '''title = "Sunday"
ask = ["title", "recording"]
[steps.slide]
tool = "custom-slide"
[steps.words]
tool = "custom-words"
[steps.approve]
pause = "The pastor looks."
after = ["slide", "words"]
[steps.level]
tool = "custom-level"
after = ["approve"]
[steps.video]
tool = "custom-video"
after = ["level"]
[steps.youtube]
tool = "custom-post"
with = { place = "youtube" }
after = ["approve", "video"]
[steps.facebook]
tool = "custom-post"
with = { place = "facebook" }
after = ["youtube"]
[steps.last]
pause = "The office files the paper."
after = ["facebook"]
'''
ID = "2026-03-08-the-good-shepherd"


@pytest.fixture
def sunday(church):
    for name, toml, code in (("slide", SLIDE, SLIDE_CODE), ("video", VIDEO, VIDEO_CODE), ("level", LEVEL, LEVEL_CODE),
                             ("post", POST, POST_CODE), ("words", WORDS, WORDS_CODE)):
        church.own_tool(name, toml, code)
    flow = church.flow("sunday", FLOW)
    assert church.flows.problems(flow) == []
    church.sermon(flow="sunday", passage="John 10")
    work = church.home / "work" / ID
    work.mkdir(parents=True)
    (work / "a.mp3").write_bytes(b"sound")
    record = church.records.read(ID)
    put_file(record, "recording", {"file": "a.mp3", "original": "a.mp3", "kind": "audio", "fingerprint": "sha256:1"})
    church.records.save(record)
    return church


def where(church):
    flow, record = church.flows.get("sunday"), church.records.read(ID)
    return {s: w["state"] for s, w in church.flows.state(flow, record).items()}


def why(church, step):
    return church.flows.state(church.flows.get("sunday"), church.records.read(ID))[step]["why"]


def posted(church):
    path = church.home / "posted.txt"
    return path.read_text().splitlines() if path.exists() else []


def test_a_change_before_approval_makes_the_slide_again_and_nothing_else(sunday, capsys):
    sunday.kit("go", capsys=capsys)
    first = sunday.records.read(ID)
    assert where(sunday)["slide"] == "done" and where(sunday)["approve"] == "ready"
    assert set(steps(first)["slide"]["showed"]) == {"title", "passage", "speaker", "date"}
    code, said = sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    assert "to be done again: slide, words" in said, said
    assert where(sunday)["slide"] == "ready" and where(sunday)["approve"] == "waiting"
    assert why(sunday, "slide") == "the title changed since this was done"
    code, said = sunday.kit("go", capsys=capsys)
    assert "slide for The Vine" in said and "ran 2 steps" in said, said
    assert where(sunday)["approve"] == "ready"
    assert "ran 0 steps" in sunday.kit("go", capsys=capsys)[1]
    # A detail that was not there, and now is, shows on the slide too; one that shows nowhere does not.
    sunday.kit("set", ID, "speaker", "The pastor", capsys=capsys)
    assert where(sunday)["slide"] == "ready"
    sunday.kit("go", capsys=capsys)
    sunday.kit("set", ID, "description", "Our own words.", capsys=capsys)
    assert where(sunday)["slide"] == "done"


def test_a_change_after_approval_asks_again_and_nothing_goes_out_meanwhile(sunday, capsys):
    sunday.kit("go", capsys=capsys)
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    code, said = sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    assert "approve" in said and "asked again" in said, said
    assert [where(sunday)[s] for s in ("slide", "approve", "level", "youtube")] == ["ready", "waiting", "waiting", "waiting"]
    sunday.kit("go", capsys=capsys)
    assert where(sunday)["approve"] == "ready" and posted(sunday) == []
    code, said = sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    assert code == 1 and "The title, wording and picture changed since it was passed before, and that yes does not count" in said, said
    sunday.kit("pass", ID, "approve", "--by", "the pastor", "--seen", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    assert posted(sunday) == ["youtube: The Vine", "facebook: The Vine"]


def test_what_an_approval_lets_through_does_not_ask_for_it_again(sunday, capsys):
    flow = sunday.flow("sunday", FLOW.replace('after = ["slide", "words"]', 'after = ["slide", "words", "level"]').replace(
        '[steps.level]\ntool = "custom-level"\nafter = ["approve"]', '[steps.level]\ntool = "custom-level"\n').replace(
        'after = ["level"]', 'after = ["again"]') + '[steps.again]\ntool = "custom-level"\nafter = ["approve"]\n')
    assert sunday.flows.problems(flow) == []
    sunday.kit("go", capsys=capsys)
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    sunday.own_tool("level", LEVEL, LEVEL_CODE.replace("leveled.mp3", "cut.mp3"))
    import sys
    sys.modules.pop("kit_tool_custom_level", None)
    code, said = sunday.kit("go", capsys=capsys)  # levels again after the approval, which looked at the recording
    assert file(sunday.records.read(ID), "recording")["file"] == "cut.mp3"
    assert where(sunday)["approve"] == "done" and len(posted(sunday)) == 2, said
    # The same change by a person's hand is not something the approval let through.
    record = sunday.records.read(ID)
    file(record, "recording")["fingerprint"] = "sha256:2"
    sunday.records.save(record)
    assert where(sunday)["approve"] == "waiting" and where(sunday)["level"] == "ready"


def test_a_change_while_a_step_is_being_done_still_counts(sunday, capsys):
    sunday.own_tool("words", WORDS.replace('"program"', '"agent"'), prompt="Write them.")
    sunday.kit("go", capsys=capsys)
    sunday.kit("do", ID, "words", capsys=capsys)  # the agent has the job, with the old title in it
    sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    (sunday.home / "work" / ID / "words" / "answer.json").write_text(
        json.dumps({"wording": {p: {"title": "The Good Shepherd", "words": "W"} for p in ("youtube", "facebook")}}), encoding="utf-8")
    code, said = sunday.kit("do", ID, "words", capsys=capsys)
    assert code == 0, said
    assert where(sunday)["words"] == "ready" and "title changed" in why(sunday, "words")
    assert not (sunday.home / "work" / ID / "words" / "answer.json").exists()
    sunday.kit("do", ID, "words", capsys=capsys)
    assert "The Vine" in (sunday.home / "work" / ID / "words" / "job.md").read_text(encoding="utf-8")


def test_after_one_place_is_posted_it_is_never_posted_again_and_the_kit_says_it_is_old(sunday, capsys):
    sunday.own_tool("post", POST, POST_CODE.replace("    with open", "    if place == 'facebook' and not (ROOT / 'up').exists():\n        raise SystemExit('Facebook is down')\n    with open"))
    sunday.kit("go", capsys=capsys)
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    assert posted(sunday) == ["youtube: The Good Shepherd"]
    code, said = sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    assert "youtube still has it as it was: the title changed since it was posted" in said, said
    assert where(sunday)["youtube"] == "done" and where(sunday)["facebook"] == "waiting"
    assert "youtube still has it" in sunday.kit("next", ID, capsys=capsys)[1]
    (sunday.home / "up").write_text("")
    sunday.kit("go", capsys=capsys)
    assert posted(sunday) == ["youtube: The Good Shepherd"]  # facebook waits for the new approval
    sunday.kit("pass", ID, "approve", "--by", "the pastor", "--seen", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    assert posted(sunday) == ["youtube: The Good Shepherd", "facebook: The Vine"]


def through(church, capsys):
    church.kit("go", capsys=capsys)
    church.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    church.kit("go", capsys=capsys)
    church.kit("pass", ID, "last", "--by", "the office", capsys=capsys)
    assert ended(church.records.read(ID))


def test_a_finished_sermon_stays_finished_and_the_kit_says_what_is_old(sunday, capsys):
    through(sunday, capsys)
    code, said = sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    assert set(where(sunday).values()) == {"done"} and ended(sunday.records.read(ID))
    assert "slide is as it was" in said and "youtube still has it" in said and f"uv run kit do {ID} slide --again" in said, said
    assert "ran 0 steps" in sunday.kit("go", capsys=capsys)[1]
    assert "Nothing is waiting" in sunday.kit("next", capsys=capsys)[1]
    sunday.kit("do", ID, "slide", "--again", capsys=capsys)
    said = sunday.kit("show", ID, capsys=capsys)[1]
    assert "slide is as it was" not in said and "video is as it was: the picture changed" in said, said


def test_a_piece_a_person_gave_is_not_made_again_but_the_video_from_it_is(sunday, capsys, tmp_path):
    from PIL import Image

    sunday.kit("go", capsys=capsys)
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    sunday.own_tool("post", POST, "def run(job):\n    raise SystemExit('not now')\n")
    sunday.kit("go", capsys=capsys)
    assert where(sunday)["video"] == "done"
    Image.new("RGB", (64, 36), "white").save(tmp_path / "mine.png")
    sunday.kit("set", ID, "picture", str(tmp_path / "mine.png"), capsys=capsys)
    # The video shows the old picture, and the picture was looked at when it was approved.
    assert where(sunday)["slide"] == "done" and where(sunday)["approve"] == "ready"
    assert where(sunday)["video"] == "waiting" or where(sunday)["video"] == "ready"
    code, said = sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    assert where(sunday)["slide"] == "done" and "a person gave is kept as it is" in said, said


def test_an_old_record_with_no_digests_is_never_out_of_date(sunday, capsys):
    sunday.kit("go", capsys=capsys)
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    record = sunday.records.read(ID)
    for entry in steps(record).values():
        entry.pop("showed", None)
    record["title"] = "The Vine"
    sunday.records.save(record)
    assert where(sunday)["slide"] == "done" and where(sunday)["approve"] == "done"
    assert sunday.flows.still_old(sunday.flows.get("sunday"), record) == []


def test_another_recording_is_worked_from_again_and_a_levelled_one_is_the_same(church):
    flow = church.flow("f", '''title = "F"
ask = ["recording", "title"]
[steps.transcribe]
tool = "transcribe"
[steps.read]
tool = "read-transcript"
''')
    assert flow.steps["read"].after == ("transcribe",)
    record = church.sermon(flow="f", transcript=True, summary="S")
    says(record, "summary", "agent")
    says(record, "transcript", "tool", "transcribe")
    put_file(record, "recording", {"file": "a.mp3", "fingerprint": "sha256:1"})
    for step in ("transcribe", "read"):
        steps(record)[step] = {"done": "2026-03-08T18:00:00+00:00", "showed": church.flows.shown(flow, flow.steps[step], record)}
    ok = lambda: {s: w["state"] for s, w in church.flows.state(flow, record).items()}
    file(record, "recording")["file"] = "leveled.mp3"
    record["title"] = "Another"
    assert ok() == {"transcribe": "done", "read": "done"}
    # A corrected transcript does not write the summary again.
    words = church.records.read_transcript(record)
    words["segments"][0][2] = "Good evening, church."
    church.records.write_transcript(record["id"], words)
    assert ok() == {"transcribe": "done", "read": "done"}
    file(record, "recording")["fingerprint"] = "sha256:2"
    assert ok()["transcribe"] != "done" and ok()["read"] == "waiting"


MAIL = '''
from kit import ROOT
def run(job):
    with open(ROOT / "mail.txt", "a") as log:
        log.write(job.step + ": " + job.needs["title"] + "\\n")
    return {}
'''


def own(church, name, code=MAIL, **task):
    church.write(f"custom/tasks/{name}.json", json.dumps({"title": name, "about": "A.", "scope": "sermon", **task}))
    church.own_tool(name, f'task = "custom-{name}"\nkind = "program"\ntitle = "{name}"\nabout = "A."\n', code)


def test_a_churchs_own_task_that_says_nothing_of_shows_is_done_once(sunday, capsys):
    own(sunday, "announce", needs=["title", "places"])
    own(sunday, "programme", needs=["title"], shows=["title"])
    sunday.flow("sunday", FLOW.replace("[steps.last]", '[steps.programme]\ntool = "custom-programme"\n[steps.announce]\ntool = "custom-announce"\n'
                                       'after = ["facebook"]\n[steps.last]'))
    sunday.kit("go", capsys=capsys)
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    sunday.kit("set", ID, "title", "The Vine", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    sunday.kit("pass", ID, "approve", "--by", "the pastor", "--seen", capsys=capsys)
    sunday.kit("go", capsys=capsys)
    assert (sunday.home / "mail.txt").read_text().splitlines() == [
        "programme: The Good Shepherd", "announce: The Good Shepherd", "programme: The Vine"]


CUT_CODE = '''
def run(job):
    file = job.work / "cut.mp3"
    file.write_bytes(b"cut")
    words = {**job.needs["transcript"], "segments": [[1.0, 4.0, "Good morning."]]}
    return {"recording": {"file": str(file), "kind": "audio", "duration": 60.0}, "bounds": None,
            "sections": [{"start": 0, "end": 20, "topic": "A"}], "transcript": words}
'''


@pytest.mark.parametrize("shows", [["title", "bounds"], ["picture", "sections"], ["recording", "transcript"], ["wording"]])
def test_what_an_approval_lets_through_opens_nothing_before_it(sunday, capsys, shows):
    own(sunday, "propose", needs=["title", "bounds"], shows=shows)
    sunday.own_tool("cut", 'task = "cut-the-recording"\nkind = "program"\ntitle = "Cut"\nabout = "Cuts."\n', CUT_CODE)
    flow = sunday.flow("sunday", FLOW.replace('ask = ["title", "recording"]', 'ask = ["title", "recording"]\nexpects = ["bounds", "sections", "transcript"]')
                       .replace("[steps.approve]", '[steps.propose]\ntool = "custom-propose"\nafter = ["slide", "words"]\n[steps.approve]')
                       .replace('pause = "The pastor looks."\nafter = ["slide", "words"]', 'pause = "The pastor looks."\nafter = ["propose"]')
                       .replace('tool = "custom-level"\nafter = ["approve"]', 'tool = "custom-level"\nafter = ["cut"]\n[steps.cut]\ntool = "custom-cut"\nafter = ["approve"]'))
    assert sunday.flows.problems(flow) == []
    record = sunday.records.read(ID)
    record.update(sections=[{"start": 10, "end": 30, "topic": "A"}])
    sunday.records.put(record, "transcript", {"model": "t", "duration": 60.0, "segments": [[0.0, 4.0, "Good morning."]]}, by="tool", tool="transcribe")
    sunday.records.put(record, "sermon_bounds", {"start": 10, "end": 50}, by="person")
    sunday.records.save(record)
    sunday.kit("go", capsys=capsys)
    assert sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)[0] == 0
    code, said = sunday.kit("go", capsys=capsys)
    assert not sunday.records.has(sunday.records.read(ID), "sermon_bounds") and where(sunday)["last"] == "ready", said
    assert len(posted(sunday)) == 2 and (sunday.home / "mail.txt").read_text() == "propose: The Good Shepherd\n"


def test_a_file_is_known_by_what_is_in_it_not_by_its_name(sunday, capsys, tmp_path):
    sunday.flow("sunday", FLOW.replace('after = ["slide", "words"]', 'after = ["slide", "words", "video"]').replace('after = ["approve"]', "")
                .replace('after = ["approve", "video"]', 'after = ["approve"]'))
    sunday.kit("go", capsys=capsys)
    video = tmp_path / "final.mp4"
    video.write_bytes(b"one")
    sunday.kit("set", ID, "video", str(video), capsys=capsys)
    sunday.kit("next", capsys=capsys)
    sunday.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    sunday.kit("set", ID, "video", str(video), capsys=capsys)
    assert where(sunday)["approve"] == "done"  # the same file again
    video.write_bytes(b"two")
    sunday.kit("set", ID, "video", str(video), capsys=capsys)
    assert where(sunday)["approve"] == "ready" and why(sunday, "approve").startswith("the video changed")
    # A record from before the kit noted this is not changed by being read.
    record = sunday.records.read(ID)
    del record.work["sources"]["video"]
    before = sunday.flows.digest(record, "video")
    assert before and sunday.flows.digest(record, "video") == before


def test_steps_that_keep_opening_one_another_are_warned_of_and_left_until_something_changes(sunday, capsys):
    own(sunday, "one", 'def run(job):\n    return {"description": job.needs["title"] + "."}\n', needs=["title"], changes=["description"], shows=["title"])
    own(sunday, "two", 'def run(job):\n    return {"title": job.needs["description"] + "."}\n', needs=["description"], changes=["title"], shows=["description"])
    sunday.flow("sunday", 'title = "S"\nexpects = ["title", "description", "recording"]\n[steps.one]\ntool = "custom-one"\n[steps.two]\ntool = "custom-two"\nafter = ["one"]\n')
    sunday.kit("set", ID, "description", "D", capsys=capsys)
    for command in ("flows", "check"):
        assert "'one' and 'two' each change what another of them works from" in sunday.kit(command, capsys=capsys)[1]
    assert "three times" in sunday.kit("go", capsys=capsys)[1]
    for _ in range(2):
        code, said = sunday.kit("go", capsys=capsys)
        assert "ran 0 steps" in said and "left as it is" in said, said
    assert "left as it is" in sunday.kit("next", capsys=capsys)[1]
    sunday.kit("set", ID, "title", "Another", capsys=capsys)
    assert "ran 0 steps" not in sunday.kit("go", capsys=capsys)[1]


def test_the_kits_own_flows_have_no_loop(church):
    for flow in church.flows.every(REPO / "flows" / "examples").values():
        assert church.flows.loops(flow) == [], flow.name


def test_a_step_that_gives_only_what_a_person_gave_is_skipped(church, capsys):
    church.flow("s", 'title = "S"\nexpects = ["date"]\n[steps.details]\ntool = "details-from-service"\n')
    church.sermon(flow="s", passage="John 10")
    state = lambda: church.flows.state(church.flows.get("s"), church.records.read(ID))["details"]["state"]
    assert state() == "ready"  # the speaker may still come from the service
    church.kit("set", ID, "speaker", "The pastor", capsys=capsys)
    assert state() == "skipped" and "Nothing is waiting" in church.kit("next", capsys=capsys)[1]
