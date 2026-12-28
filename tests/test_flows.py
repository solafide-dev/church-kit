"""Flows: what is wrong with one, and where a sermon stands in one."""

import pytest

from conftest import end, says, ended, put_file, steps

WEBSITE = '''title = "Website"
expects = ["title", "date", "media"]

[steps.fetch]
tool = "fetch-recording"

[steps.transcribe]
tool = "transcribe"
after = ["fetch"]

[steps.read]
tool = "read-transcript"
after = ["transcribe"]
'''
PODCAST = {"podcast": {"id": "g", "audio": "https://example.org/a.mp3"}}


def states(church, flow, record):
    return {step: where["state"] for step, where in church.flows.state(flow, record).items()}


def test_the_example_flows_have_no_problems():
    from kit import FLOWS, flows

    examples = flows.every(FLOWS / "examples")
    assert set(examples) == {"sunday", "weekly", "from-drive", "website", "live-stream", "podcast-to-video", "service", "archive", "fill-gaps", "from-a-file", "songs"}
    for flow in examples.values():
        assert flows.problems(flow) == [], flow.name
    assert flows.stale() == []  # every written page matches its flow


@pytest.mark.parametrize(
    "text, message",
    [
        ('title = "T"\n[steps.a]\ntool = "no-such-tool"\n', "does not exist"),
        ('title = "T"\n[steps.a]\ntool = "transcribe"\n', "needs the recording"),
        ('title = "T"\nexpects = ["recording"]\n[steps.a]\ntool = "transcribe"\nafter = ["b"]\n[steps.b]\ntool = "make-subtitles"\nafter = ["a"]\n', "round in a loop"),
        ('title = "T"\nexpects = ["recording"]\n[steps.a]\ntool = "transcribe"\nafter = ["z"]\n', "not a step in this flow"),
        ('title = "T"\nexpects = ["recording"]\n[steps.a]\ntool = "transcribe"\npause = "wait"\n', "either 'tool' or 'pause'"),
        ('title = "T"\n[steps.a]\npause = "wait"\n', "it needs 'after'"),
        ('title = "T"\nexpects = ["transcript"]\n[steps.a]\ntool = "read-transcript"\ngives = ["video"]\n', "does not give"),
        ('title = "T"\nexpects = ["transcript"]\n[steps.a]\ntool = "read-transcript"\nwith = { colour = "red" }\n', "is not a setting"),
        ('title = "T"\nexpects = ["recording"]\n[steps.a]\ntool = "transcribe"\n[steps.b]\ntool = "take-in"\nafter = ["a"]\n', "cannot come after"),
        ('[steps.a]\ntool = "take-in"\n', "missing 'title'"),
        ('title = "T"\nschedule = "weekly"\n[steps.a]\ntool = "take-in"\n', "unknown key 'schedule'"),
    ],
)
def test_what_is_wrong_with_a_flow(church, text, message):
    flow = church.flow("broken", text)
    assert any(message in problem for problem in church.flows.problems(flow)), church.flows.problems(flow)


def test_a_step_is_skipped_when_the_sermon_has_what_it_gives(church):
    flow = church.flow("website", WEBSITE)
    record = church.sermon(flow="website", places=PODCAST, summary="Already written.")
    assert states(church, flow, record) == {"fetch": "ready", "transcribe": "waiting", "read": "skipped"}


def test_a_fetch_is_skipped_when_nothing_after_it_needs_doing(church):
    flow = church.flow("website", WEBSITE)
    record = church.sermon(flow="website", places=PODCAST, summary="Already written.", transcript=True)
    # The recording is only a means to the transcript, and the sermon has that.
    where = church.flows.state(flow, record)
    assert {s: w["state"] for s, w in where.items()} == {"fetch": "skipped", "transcribe": "skipped", "read": "skipped"}
    assert "nothing after it" in where["fetch"]["why"]
    assert church.flows.finished(flow, record)


def test_a_later_step_that_gives_the_same_piece_is_there_to_better_it(church):
    flow = church.flow("better", '''title = "Better"
expects = ["title", "recording"]
[steps.frame]
tool = "grab-frame"
[steps.slide]
tool = "slide-plain"
after = ["frame"]
''')
    record = church.sermon(flow="better", picture={"url": "https://example.org/thumb.jpg"})
    steps(record)["frame"] = {"done": "2026-03-08T18:00:00+00:00", "tool": "grab-frame", "by": "tool"}
    says(record, "picture", "tool", "grab-frame")
    # The sermon has a picture, but the slide comes after the frame to replace it.
    assert states(church, flow, record) == {"frame": "done", "slide": "ready"}
    del record["sources"]  # a person's picture: there is nothing for the slide to give
    assert states(church, flow, record) == {"frame": "done", "slide": "skipped"}


def test_a_step_waits_for_what_comes_before_and_is_blocked_without_what_it_needs(church):
    flow = church.flow("website", WEBSITE)
    assert states(church, flow, church.sermon(flow="website", places=PODCAST)) == {"fetch": "ready", "transcribe": "waiting", "read": "waiting"}
    record = church.sermon("2026-03-15-nowhere", flow="website")
    where = church.flows.state(flow, record)["fetch"]
    assert where["state"] == "blocked" and "needs somewhere to play it, which" in where["why"]


def test_a_step_whose_tool_lacks_set_up_is_blocked(church):
    flow = church.flow("post", '''title = "Post"
expects = ["title", "recording", "wording"]
[steps.youtube]
tool = "post"
with = { place = "youtube" }
''')
    record = church.sermon(flow="post", places={"youtube": {"title": "T", "words": "W"}})
    work = church.home / "work" / record["id"]
    work.mkdir(parents=True)
    (work / "a.mp3").write_bytes(b"sound")
    put_file(record, "recording", {"file": "a.mp3", "original": "a.mp3", "kind": "audio"})
    where = church.flows.state(flow, record)["youtube"]
    # The church has not chosen how it gets in to YouTube.
    assert where["state"] == "blocked" and "Choose how this church gets in to YouTube" in where["why"] and "config/youtube.toml" in where["why"]
    church.write("config/youtube.toml", 'way = "website"\n')
    church.providers.config.cache_clear()
    church.tools._lacking.cache_clear()
    assert church.flows.state(flow, record)["youtube"]["state"] == "ready"
    assert church.flows.doer(flow.steps["youtube"]) == "agent"  # the website is instructions, so the agent does it
    # A trial the church has seen is for a person to vouch for: it is reported, and does not block.
    assert any("still to be confirmed (youtube)" in line and "trial_post = true" in line and "config/youtube.toml" in line
               for line in church.flows.unready(flow))
    # A step that does not say which place cannot run.
    bare = church.flow("bare", 'title = "Bare"\nexpects = ["title", "recording", "wording"]\n[steps.put]\ntool = "post"\n')
    assert any("'place' is filled in" in line for line in church.flows.unready(bare))


def test_a_pause_holds_back_what_follows_and_is_asked_again_when_its_work_is_redone(church):
    church.write("config/github.toml", 'way = "git-push"\n')
    flow = church.flow("approve", '''title = "Approve"
expects = ["title"]
[steps.slide]
tool = "slide-plain"
[steps.approve]
pause = "The church looks at the slide."
after = ["slide"]
[steps.publish]
tool = "save"
after = ["approve"]
''')
    record = church.sermon(flow="approve")
    assert states(church, flow, record) == {"slide": "ready", "approve": "waiting", "publish": "waiting"}
    record["picture"] = {"url": "https://example.org/slide.jpg"}
    steps(record)["slide"] = {"done": "2026-03-08T18:00:00+00:00", "tool": "slide-plain", "by": "tool"}
    assert states(church, flow, record) == {"slide": "done", "approve": "ready", "publish": "waiting"}
    assert church.runner.pass_pause(flow, flow.steps["approve"], record, by="the pastor", note="by email") == "passed"
    assert states(church, flow, record) == {"slide": "done", "approve": "done", "publish": "ready"}
    assert steps(record)["approve"]["by"] == "the pastor"
    # The slide is made again afterwards, so the church has not seen what would go out.
    steps(record)["slide"]["done"] = "2999-01-01T00:00:00+00:00"
    where = church.flows.state(flow, record)
    assert where["approve"]["state"] == "ready" and "needs passing again" in where["approve"]["why"]
    assert where["publish"]["state"] == "waiting"


def test_the_page_draws_the_flow_and_says_each_step_in_words(church):
    flow = church.flow("website", WEBSITE)
    page = church.flows.page(flow)
    assert "```mermaid" in page and "fetch --> transcribe" in page and "transcribe --> read" in page
    assert "Transcribe with Whisper" in page and "the agent" in page
    written = church.flows.write_pages()
    assert {p.name for p in written} == {"website.md", "README.md"}
    assert church.flows.stale() == []
    church.write("flows/website.toml", WEBSITE.replace('title = "Website"', 'title = "The website"'))
    assert {p.name for p in church.flows.stale()} == {"website.md", "README.md"}


SLIDE_FLOW = '''title = "Slide"
[steps.slide]
tool = "slide-designed"
[steps.video]
tool = "make-video"
after = ["slide"]
[steps.approve]
pause = "The pastor looks at it."
after = ["video"]
[steps.youtube]
tool = "post"
with = { place = "youtube" }
after = ["approve"]
'''


def test_taking_a_piece_off_opens_its_step_again_and_the_files_made_from_it(church, capsys):
    """K14: `churchkit unset SERMON picture` opens the slide step again, and the video made from
    the old picture; the approval is asked again; a posting step is never opened."""
    church.write("config/youtube.toml", 'way = "website"\nchannel = "Grace Chapel"\n')
    church.flow("slide", SLIDE_FLOW)
    record = church.sermon(flow="slide", recording={"file": "a.mp4", "kind": "video"})
    church.records.put(record, "picture", {"url": "https://example.org/a.jpg"}, by="agent", tool="slide-designed")
    put_file(record, "video", {"file": "video.mp4"})
    at = "2026-03-09T10:00:00+00:00"
    steps(record).update({s: {"done": at, "by": "x", **({} if s == "approve" else {"tool": "x"})} for s in ("slide", "video", "approve", "youtube")})
    end(record, at)
    church.records.save(record)

    code, said = church.kit("unset", record["id"], "picture", capsys=capsys)
    assert code == 0 and "opened again, to be done afresh: slide, video" in said, said
    record = church.records.read(record["id"])
    assert "again" in steps(record)["slide"] and "again" in steps(record)["video"]
    assert "again" not in steps(record)["youtube"] and not ended(record)
    state = church.flows.state(church.flows.get("slide"), record)
    assert state["slide"]["state"] == "ready" and state["youtube"]["state"] == "done"


def test_the_examples_pages_are_written_as_the_kit_ships_them_whatever_the_church_chose(church):
    """K4: a church's ways in (`send` by the token) must not change the kit's own example
    pages, or every update would collide with them."""
    import shutil

    from kit import KIT

    shutil.copytree(KIT / "flows" / "examples", church.home / "flows" / "examples", dirs_exist_ok=True)
    church.write("config/github.toml", 'way = "token"\n')
    church.write("config/youtube.toml", 'way = "website"\n')
    church.flows.write_pages()
    for page in (church.home / "flows" / "examples").glob("*.md"):
        assert page.read_text(encoding="utf-8") == (KIT / "flows" / "examples" / page.name).read_text(encoding="utf-8"), page.name
    assert church.providers.config("github") == {"way": "token"}  # the church's settings are read again afterwards


def test_a_sermons_files_on_another_machine_are_named_and_never_stood_in_for(church, capsys):
    """K10: work/ is never saved, so a sermon made on one machine and posted from another
    finds no video there. The kit says so, and never posts the recording in its place; the
    machine that has the files is told, when it saves, which steps still need them."""
    church.write("config/youtube.toml", 'way = "website"\nchannel = "Grace Chapel"\n\n[setup]\nverified = true\n')
    church.flow("slide", SLIDE_FLOW)
    record = church.sermon(flow="slide")
    work = church.home / "work" / record["id"]
    work.mkdir(parents=True)
    for name in ("a.mp4", "video.mp4"):
        (work / name).write_bytes(b"x")
    put_file(record, "recording", {"file": "a.mp4", "kind": "video"})
    put_file(record, "video", {"file": "video.mp4"})
    church.records.put(record, "wording", {"youtube": {"title": "T", "words": "W"}}, by="agent", tool="write-posts")
    at = "2026-03-09T10:00:00+00:00"
    steps(record).update({s: {"done": at, "by": "x", **({} if s == "approve" else {"tool": "x"})} for s in ("slide", "video", "approve")})
    church.records.save(record)
    lines = church.runner.only_here()
    assert len(lines) == 1 and "work/2026-03-08-the-good-shepherd/video.mp4" in lines[0] and "youtube" in lines[0]

    (work / "video.mp4").unlink()  # the other machine: the record names it, and it is not here
    assert church.records.elsewhere(church.records.read(record["id"])) == {"video": f"work/{record['id']}/video.mp4"}
    code, said = church.kit("do", record["id"], "youtube", capsys=capsys)
    assert code != 0 and "made on another machine" in said and "video.mp4" in said, said
    assert not (work / "youtube" / "job.md").exists()


def test_what_is_said_of_the_whole_flow_is_sent_to_the_top_and_plan_is_named(church, capsys):
    wrong = church.flow("w", 'title = "W"\n[steps.slide]\ntool = "make-card"\nexpects = ["title"]\n')
    assert any("put it at the top of the file" in p for p in wrong.problems), wrong.problems
    church.flow("w", 'title = "W"\nexpects = ["title"]\n[steps.slide]\ntool = "make-card"\n')
    code, said = church.kit("start", "w", "--date", "2027-01-03", capsys=capsys)
    assert code != 0 and "`plan`" in said, said
