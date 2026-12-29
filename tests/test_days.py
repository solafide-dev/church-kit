"""The day something goes out: what waits for it, what is said of it, and what happens when it went by."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from test_clips import CLIP, ID, STORIES, Reels, a_sermon, answer, by_token, ready_to_post

TWO = """title = "Trial"
on = "clip"
expects = ["video", "wording", "stretch", "timed_words"]
[steps.look]
pause = "Is it right?"
after = "words"
[steps.words]
tool = "write-clip-posts"
[steps.facebook]
tool = "post-clip"
after = "look"
with = { place = "facebook" }
"""
SEEN = 'way = "token"\npage_id = "1234567890"\n[setup]\ntoken_reads = true\ntrial_clip = true\ntrial_post = true\n'


@pytest.fixture
def clock(church, monkeypatch):
    """The church's clock, set by hand. 2026-12-27 is a Sunday."""
    def at(text):
        monkeypatch.setattr(church.days, "now", lambda: datetime.fromisoformat(text))
    at("2026-12-27T15:00")
    return at


def three(church, monkeypatch, there):
    """Three clips of one sermon, ready on Sunday, for Monday, Wednesday and Friday."""
    by_token(church, monkeypatch, there)
    ready_to_post(church, way="token", name="two", start=25.0, end=30.0, words="Two.")
    ready_to_post(church, way="token", name="three", start=40.0, end=44.0, words="Three.")
    church.write("config/facebook.toml", SEEN)
    church.providers.config.cache_clear()
    refs = [CLIP, f"clip/{ID}-two", f"clip/{ID}-three"]
    for ref, day in zip(refs, ("monday", "wednesday", "2027-01-01 18:00")):
        church.kit("set", ref, "goes_out", day)
    return refs


def out(church, refs):
    return ["facebook" in [p["at"] for p in church.records.read(r).get("posts") or []] for r in refs]


@pytest.mark.parametrize("typed, kept", [("today", "2026-12-27"), ("Tomorrow", "2026-12-28"), ("friday", "2027-01-01"), ("sunday", "2027-01-03"), ("Monday 9:05", "2026-12-28 09:05"),
                                         ("2026-12-28T18:00", "2026-12-28 18:00"), ("2026-12-30", "2026-12-30")])
def test_a_day_is_typed_as_people_say_it(church, clock, typed, kept):
    assert church.days.read(typed) == kept and church.contracts.validate("goes_out", kept) == []


@pytest.mark.parametrize("typed", ["soon", "2026-02-30", "2026-12-26", "monday 25:00", ""])
def test_what_is_no_day_or_is_over_is_refused(church, clock, typed):
    with pytest.raises(ValueError):
        church.days.read(typed)


@pytest.mark.parametrize("value", ["2026-02-30", "2026-12-28 9:00", "2026-12-28 24:30", "monday", "20261228"])
def test_a_record_holds_a_day_in_one_way_only(church, value):
    assert church.contracts.validate("goes_out", value)


def test_each_goes_out_on_its_day_and_none_before(church, capsys, monkeypatch, clock):
    refs = three(church, monkeypatch, Reels())
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and out(church, refs) == [False] * 3 and "it goes out on Monday 28 December" in said and "Friday 1 January 2027 from 18:00" in said, said
    code, said = church.kit("next", capsys=capsys)
    assert "later   facebook" in said and "it goes out on Wednesday 30 December" in said, said
    code, said = church.kit("clips", capsys=capsys)
    assert "goes out on Monday 28 December: facebook" in said, said
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 1 and "it goes out on Monday" in said
    code, said = church.kit("do", CLIP, "facebook", "--again", capsys=capsys)
    assert code == 1 and "it goes out on Monday" in said and not out(church, refs)[0]
    clock("2026-12-28T00:01")
    church.kit("go", capsys=capsys)
    assert out(church, refs) == [True, False, False]
    clock("2027-01-01T17:59")
    church.kit("go", capsys=capsys)
    assert out(church, refs) == [True, False, False]


def test_a_machine_that_slept_puts_out_what_is_due_and_tells_what_it_missed(church, capsys, monkeypatch, clock):
    refs = three(church, monkeypatch, Reels())
    clock("2027-01-01T19:00")  # asleep since Sunday
    for _ in range(2):
        code, said = church.kit("go", capsys=capsys)
        assert out(church, refs) == [False, False, True], said
        assert said.count("to tell the church:") == 2 and "was to go out on Monday 28 December 2026" in said and "It was not put out late" in said, said
    code, said = church.kit("next", capsys=capsys)
    assert "missed  facebook" in said and "went by without it" in said, said
    code, said = church.kit("clips", capsys=capsys)
    assert "went by, and it is not out: facebook" in said, said
    code, said = church.kit("set", CLIP, "goes_out", "today", capsys=capsys)
    assert code == 0 and "goes out today: facebook" in said, said
    code, said = church.kit("go", capsys=capsys)
    assert out(church, refs) == [True, False, True] and said.count("to tell the church:") == 1, said


def test_a_yes_holds_when_the_day_is_moved(church, capsys, monkeypatch, clock):
    by_token(church, monkeypatch, Reels())
    church.write("config/facebook.toml", SEEN)
    church.write("config/write-clip-posts.toml", 'places = ["facebook"]\n')
    church.providers.config.cache_clear()
    church.flow("posting", TWO)
    church.kit("set", CLIP, "goes_out", "monday", capsys=capsys)
    code, said = church.kit("next", CLIP, capsys=capsys)
    assert "tell them as you ask: goes out on Monday 28 December: facebook" in said, said
    church.kit("set", CLIP, "goes_out", "tuesday", capsys=capsys)
    code, said = church.kit("pass", CLIP, "look", "--by", "the pastor", capsys=capsys)
    assert code == 0 and "passed" in said, said
    code, said = church.kit("set", CLIP, "goes_out", "wednesday", capsys=capsys)
    assert "asked again" not in said
    clock("2026-12-30T09:00")
    code, said = church.kit("go", capsys=capsys)
    assert out(church, [CLIP]) == [True], said


def test_with_no_day_nothing_waits(church, capsys, monkeypatch, clock):
    by_token(church, monkeypatch, Reels())
    church.write("config/facebook.toml", SEEN)
    church.providers.config.cache_clear()
    church.kit("set", CLIP, "goes_out", "friday", capsys=capsys)
    church.kit("unset", CLIP, "goes_out", "--replace", capsys=capsys)
    church.kit("go", capsys=capsys)
    assert out(church, [CLIP]) == [True]


def test_what_was_sent_off_on_its_day_is_asked_after_the_day_after(church, capsys, monkeypatch, clock):
    there = Reels()
    _, code_of = by_token(church, monkeypatch, there)
    church.write("config/facebook.toml", SEEN)
    church.providers.config.cache_clear()
    church.kit("set", CLIP, "goes_out", "monday", capsys=capsys)
    clock("2026-12-28T23:59")
    with monkeypatch.context() as now:
        now.setattr(code_of, "wait_until_ready", lambda *a, **k: (_ for _ in ()).throw(SystemExit("still at work")))
        church.kit("go", capsys=capsys)
    assert out(church, [CLIP]) == [False]
    clock("2026-12-29T09:00")
    code, said = church.kit("go", capsys=capsys)
    assert out(church, [CLIP]) == [True] and sum(b"upload_phase=start" in a[2] for a in there.asked) == 1, said


def test_what_an_agent_posted_on_its_day_is_taken_in_later(church, capsys, clock):
    ready_to_post(church)
    church.kit("set", CLIP, "goes_out", "monday", capsys=capsys)
    clock("2026-12-28T09:00")
    church.kit("do", CLIP, "facebook", capsys=capsys)
    answer(church, f"{CLIP}/facebook", {"posts": [{"at": "facebook", "url": "https://www.facebook.com/reel/9/", "id_there": "9"}]})
    clock("2026-12-29T09:00")
    code, said = church.kit("do", CLIP, "facebook", capsys=capsys)
    assert code == 0 and out(church, [CLIP]) == [True], said


def test_the_day_is_the_churchs_own_whatever_the_machine_says(church, monkeypatch):
    class Late(datetime):
        @classmethod
        def now(cls, zone=None):
            return datetime.fromisoformat("2026-12-29T03:30:00+00:00").astimezone(zone)  # still Monday evening in Chicago

    monkeypatch.setattr(church.days, "datetime", Late)
    assert church.days.now().isoformat() == "2026-12-28T21:30:00" and church.days.stands({"goes_out": "2026-12-28"}) == "here"
    assert church.days.stands({"goes_out": "2026-12-29"}) == "to come" and church.days.stands({"goes_out": "2026-12-27 23:00"}) == "over"


def test_a_sermon_has_a_day_too(church, capsys, clock):
    a_sermon(church)
    church.write("config/facebook.toml", SEEN)
    church.flow("week", 'title = "Week"\nexpects = ["title", "video", "wording"]\n[steps.facebook]\ntool = "post"\nwith = { place = "facebook" }\n')
    record = church.records.read(ID)
    record.work["flows"] = {"week": {}}
    church.records.put(record, "video", {"file": str(church.write(f"work/{ID}/film.mp4", "x"))}, by="tool")
    church.records.put(record, "recording", {"file": str(church.write(f"work/{ID}/film2.mp4", "x")), "kind": "video"}, by="tool")
    church.records.put(record, "wording", {"facebook": {"title": "T", "words": "W"}}, by="agent")
    church.records.save(record)
    code, said = church.kit("set", ID, "goes_out", "tuesday", capsys=capsys)
    assert code == 0 and "goes out on Tuesday 29 December: facebook" in said, said
    assert church.flows.state(church.flows.get("week"), church.records.read(ID))["facebook"]["day"] == "to come"


def test_the_words_for_a_phone_say_the_day(church, capsys, tmp_path, clock):
    clip = ready_to_post(church)
    church.kit("set", CLIP, "goes_out", "monday 18:00", capsys=capsys)
    church.write("config/folder.toml", f"path = {json.dumps(str(tmp_path))}\n")
    church.providers.config.cache_clear()
    code, said = church.kit("send", "video", CLIP, "--to", "folder", capsys=capsys)
    assert code == 0 and next(tmp_path.rglob("*.txt")).read_text(encoding="utf-8").startswith("Goes out on Monday 28 December from 18:00\n"), said


# The save that carries it ----------------------------------------------------------------------


def saving(church, monkeypatch, send):
    ready_to_post(church)
    church.flow("posting", STORIES.split("[steps.story]")[0] + '[steps.publish]\ntool = "save"\nafter = "reel"\n')
    church.write("config/github.toml", 'way = "token"\nrepository = "grace/sermons"\n')
    church.providers.config.cache_clear()
    monkeypatch.setenv("GITHUB_TOKEN", "x")
    for name in ("before_sending",):
        monkeypatch.setattr(church.check, name, lambda: [])
    monkeypatch.setattr(church.private, "make_sure", lambda *a, **k: None)
    monkeypatch.setattr(church.providers, "lacking", lambda *a, **k: [])
    monkeypatch.setattr(church.providers, "call", send)
    clip = church.records.read(CLIP)
    church.records.put(clip, "posts", [{"at": "facebook", "url": "https://www.facebook.com/reel/9/"}], by="agent", tool="post-clip")
    church.records.save(clip)
    return church.flows.get("posting")


def test_a_save_by_hand_does_the_step_that_only_saves(church, capsys, monkeypatch):
    seen = []
    flow = saving(church, monkeypatch, lambda *a, **k: seen.append(church.flows.closed(flow, church.records.read(CLIP))) or True)
    assert church.flows.state(flow, church.records.read(CLIP))["publish"]["state"] == "ready"
    code, said = church.kit("save", "Two clips", capsys=capsys)
    assert code == 0 and "publish is done by this save" in said and seen == [True], said  # what was sent says so already
    code, said = church.kit("next", capsys=capsys)
    assert "publish" not in said, said


def test_a_save_that_fails_leaves_the_step_to_be_done(church, capsys, monkeypatch):
    def broken(*a, **k):
        raise SystemExit("no line")

    flow = saving(church, monkeypatch, broken)
    code, said = church.kit("save", "Two clips", capsys=capsys)
    assert code and church.flows.state(flow, church.records.read(CLIP))["publish"]["state"] == "ready", said


def test_a_save_does_no_step_that_still_waits(church, capsys, monkeypatch):
    flow = saving(church, monkeypatch, lambda *a, **k: True)
    clip = church.records.read(CLIP)
    church.records.take_off(clip, "posts.facebook")
    church.records.save(clip)
    code, said = church.kit("save", "Two clips", capsys=capsys)
    assert code == 0 and "publish" not in said and church.flows.state(flow, church.records.read(CLIP))["publish"]["state"] == "waiting", said


# Where it goes -----------------------------------------------------------------------------------


LOOKED = """title = "Trial"
on = "clip"
expects = ["video", "wording", "stretch", "timed_words"]
[steps.words]
tool = "write-clip-posts"
[steps.look]
pause = "Is it right?"
after = "words"
[steps.reel]
tool = "post-clip"
after = "look"
with = { place = "facebook" }
"""
STORY = '[steps.story]\ntool = "post-story"\nafter = "look"\n'


def by_flow(church, monkeypatch, text, approved=True):
    """A clip on a flow, with the yes, and a Facebook that takes a Reel and a story."""
    from test_clips import Stories

    stories = Stories()
    clip, code_of = by_token(church, monkeypatch, Reels())
    stories.failed = code_of.Failed
    monkeypatch.setattr(code_of, "ask", stories.ask)
    reels = code_of.send

    def send(settings, request):
        if "_stories" in request.full_url or "/55?" in request.full_url or "/stories?" in request.full_url:
            code_of.authorise(request, settings)
            return stories.ask(request)
        return reels(settings, request)

    monkeypatch.setattr(code_of, "send", send)
    church.write("config/facebook.toml", SEEN + "trial_story = true\n")
    church.write("config/write-clip-posts.toml", 'places = ["facebook"]\n')
    church.providers.config.cache_clear()
    church.flow("posting", text)
    if approved:
        code, said = church.kit("pass", CLIP, "look", "--by", "the pastor")
        assert code == 0, said
    return stories


def at(church):
    return [p["at"] for p in church.records.read(CLIP).get("posts") or []]


@pytest.mark.parametrize("when", ["the yes was given", "it was posted"])
def test_a_step_that_is_new_does_not_reach_back(church, capsys, monkeypatch, clock, when):
    """At one church, 0.9.2: with the story's step in the flow, the next `churchkit go` was about to put up every old clip."""
    end = '[steps.keep]\npause = "Is it there?"\nafter = "reel"\n'
    stories = by_flow(church, monkeypatch, LOOKED + end)
    if when == "it was posted":
        church.kit("go", capsys=capsys)
        assert at(church) == ["facebook"]
    church.flow("posting", LOOKED + STORY + end)
    code, said = church.kit("next", CLIP, capsys=capsys)
    assert "note    story: facebook-story was not among its places when it had its yes" in said and 'goes_to "also facebook-story"' in said, said
    church.kit("go", capsys=capsys)
    assert at(church) == ["facebook"] and not stories.asked
    code, said = church.kit("set", CLIP, "goes_to", "also facebook-story", capsys=capsys)
    assert code == 0 and church.records.read(CLIP)["goes_to"] == ["facebook", "facebook-story"], said
    code, said = church.kit("go", capsys=capsys)
    assert at(church) == ["facebook", "facebook-story"], said


def test_the_last_yes_is_the_one_that_covers_a_step(church, capsys, monkeypatch, clock):
    by_flow(church, monkeypatch, LOOKED)
    second = LOOKED.replace('[steps.reel]', '[steps.again]\npause = "And now?"\nafter = "look"\n[steps.reel]').replace('after = "look"\nwith', 'after = "again"\nwith') + STORY.replace('"look"', '"again"')
    church.flow("posting", second)
    state = lambda: church.flows.state(church.flows.get("posting"), church.records.read(CLIP))["story"]
    assert state()["state"] == "waiting"  # a yes is still to come, and will say
    church.kit("pass", CLIP, "again", "--by", "the pastor", capsys=capsys)
    assert state()["state"] == "ready", state()


def test_a_new_step_does_not_reach_back_where_nobody_is_asked(church, capsys, monkeypatch, clock):
    plain = LOOKED.replace('[steps.look]\npause = "Is it right?"\nafter = "words"\n', "").replace('after = "look"\n', "")
    stories = by_flow(church, monkeypatch, plain + '[steps.keep]\npause = "Is it there?"\nafter = "reel"\n', approved=False)
    church.kit("go", capsys=capsys)
    church.flow("posting", plain + STORY.replace('after = "look"\n', "") + '[steps.keep]\npause = "Is it there?"\nafter = "reel"\n')
    code, said = church.kit("go", capsys=capsys)
    assert at(church) == ["facebook"] and not stories.asked, said


def test_a_yes_of_an_older_kit_covers_every_place_but_a_story(church, capsys, monkeypatch, clock):
    by_flow(church, monkeypatch, LOOKED + STORY)
    clip = church.records.read(CLIP)
    del clip.work["flows"]["posting"]["look"]["places"]
    church.records.save(clip)
    now = church.flows.state(church.flows.get("posting"), church.records.read(CLIP))
    assert now["reel"]["state"] == "ready" and now["story"]["state"] == "skipped" and now["story"]["new"] == "facebook-story"


def test_a_step_that_was_there_at_the_yes_is_done(church, capsys, monkeypatch, clock):
    by_flow(church, monkeypatch, LOOKED + STORY)
    code, said = church.kit("go", capsys=capsys)
    assert at(church) == ["facebook", "facebook-story"] and not church.flows.names_on(church.records.read(CLIP)) == [] and church.flows.closed("posting", church.records.read(CLIP)), said


def test_a_step_for_those_that_are_named_asks_and_settles_the_rest(church, capsys, monkeypatch, clock):
    stories = by_flow(church, monkeypatch, LOOKED + STORY + "only_when_named = true\n", approved=False)
    code, said = church.kit("next", CLIP, capsys=capsys)
    assert "it is not put out at facebook-story unless that is said: ask" in said, said
    church.kit("pass", CLIP, "look", "--by", "the pastor", capsys=capsys)
    church.kit("go", capsys=capsys)
    assert at(church) == ["facebook"] and not stories.asked and church.flows.closed("posting", church.records.read(CLIP))  # and nothing of it stands ready for ever
    code, said = church.kit("set", CLIP, "goes_to", "also facebook-story", capsys=capsys)
    assert code == 0 and f"churchkit do {CLIP} story --again" in said, said
    code, said = church.kit("do", CLIP, "story", "--again", capsys=capsys)
    assert code == 0 and at(church) == ["facebook", "facebook-story"], said


def test_not_this_one_is_said_once_and_the_yes_holds(church, capsys, monkeypatch, clock):
    stories = by_flow(church, monkeypatch, LOOKED + STORY)
    code, said = church.kit("set", CLIP, "goes_to", "not facebook-story", capsys=capsys)
    assert code == 0 and "goes to facebook alone" in said and "asked again" not in said, said
    church.kit("go", capsys=capsys)
    assert at(church) == ["facebook"] and not stories.asked and church.flows.closed("posting", church.records.read(CLIP))


@pytest.mark.parametrize("typed, kept", [("facebook", ["facebook"]), ("facebook, facebook-story", ["facebook", "facebook-story"]), ('["facebook"]', ["facebook"]), ("facebok", None), ("not facebook facebook-story", None), ("also", None)])
def test_places_are_typed_by_their_names(church, capsys, monkeypatch, clock, typed, kept):
    by_flow(church, monkeypatch, LOOKED + STORY, approved=False)
    code, said = church.kit("set", CLIP, "goes_to", typed, capsys=capsys)
    assert (code == 0) is (kept is not None) and church.records.read(CLIP).get("goes_to") == kept, said


def test_what_was_sent_off_is_asked_after_though_it_goes_elsewhere_now(church, capsys, monkeypatch, clock):
    by_flow(church, monkeypatch, LOOKED + STORY)
    church.write(f"work/{CLIP}/begun-facebook-story.json", json.dumps({"id": "55", "at": "2026-12-27T14:00:00+00:00"}))
    church.kit("set", CLIP, "goes_to", "not facebook-story", capsys=capsys)
    church.kit("go", capsys=capsys)
    assert "facebook-story" in at(church)


def test_the_flag_is_for_a_step_that_posts(church):
    church.flow("posting", LOOKED + 'only_when_named = "yes"\n[steps.send]\ntool = "send"\nwhat = "video"\nto = "folder"\nonly_when_named = true\n')
    said = " ".join(church.flows.problems(church.flows.get("posting")))
    assert "is true or false" in said and "is for a step that posts to a place" in said


# What was sent off and never put out ----------------------------------------------------------------


def broken_off(church, monkeypatch, text, step):
    """A post whose last request never arrived on Monday. Returns the requests that put something out, or begin to, since."""
    stories = by_flow(church, monkeypatch, text)
    code_of = church.providers.module(church.providers.get("facebook"))
    before, tried, line = code_of.send, [], {"down": True}

    def send(settings, request):
        body = request.data or b""
        if b"upload_phase=finish" in body and line["down"]:
            raise code_of.Failed("Facebook could not be reached (timed out).")
        if b"upload_phase" in body:
            tried.append(body)
        if request.full_url.endswith("?fields=status,permalink_url") and not any(b"finish" in b and (b"_id=55" in b) is ("/55?" in request.full_url) for b in tried):
            return {"status": {"video_status": "upload_complete", "publishing_phase": {"status": "not_started"}}}
        return before(settings, request)

    monkeypatch.setattr(code_of, "send", send)
    church.kit("set", CLIP, "goes_out", "monday")
    return stories, tried, line


def kept_for(church, place, hours):
    path = church.home / f"work/{CLIP}/begun-{place}.json"
    path.write_text(json.dumps({**json.loads(path.read_text()), "at": (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()}))
    return path


@pytest.mark.parametrize("step, place", [("reel", "facebook"), ("story", "facebook-story")])
@pytest.mark.parametrize("since", ["the day went by", "it was moved", "it does not go there"])
@pytest.mark.parametrize("hours", [0, 2])
def test_a_post_that_never_went_out_goes_out_on_no_other_day_and_to_no_other_place(church, capsys, monkeypatch, clock, step, place, since, hours):
    """157: the last request was made again, there and then."""
    stories, tried, line = broken_off(church, monkeypatch, LOOKED + STORY, step)
    clock("2026-12-28T09:00")
    church.kit("do", CLIP, step, capsys=capsys)
    note = kept_for(church, place, hours)
    line["down"] = False
    tried.clear()
    if since == "the day went by":
        clock("2026-12-29T09:00")
    elif since == "it was moved":
        church.kit("set", CLIP, "goes_out", "friday", capsys=capsys)
    else:
        church.kit("set", CLIP, "goes_to", f"not {place}", capsys=capsys)
    other = "facebook-story" if place == "facebook" else "facebook"
    for command in (("do", CLIP, step), ("go",), ("do", CLIP, step)):
        code, said = church.kit(*command, capsys=capsys)
        assert place not in at(church), said
        assert "Do not post it by another way" not in said and "failed" not in said, said
    assert note.exists() is (hours == 0)  # after an hour that request is no longer on its way
    if since == "it does not go there":
        return
    assert other not in at(church) and not tried
    clock("2027-01-01T09:00")
    church.kit("set", CLIP, "goes_out", "today", capsys=capsys)
    for _ in range(2):
        code, said = church.kit("go", capsys=capsys)
    assert at(church).count(place) == 1, said


def test_what_was_sent_off_is_put_up_by_no_other_way_on_another_day(church, capsys, monkeypatch, clock):
    broken_off(church, monkeypatch, LOOKED, "reel")
    clock("2026-12-28T09:00")
    church.kit("do", CLIP, "reel", capsys=capsys)
    clock("2026-12-29T09:00")
    (church.home / f"work/{CLIP}/reel/job.md").unlink()
    church.write("config/facebook.toml", 'way = "website"\npage = "Grace Chapel"\n')
    church.providers.config.cache_clear()
    code, said = church.kit("do", CLIP, "reel", capsys=capsys)
    assert code == 1 and "Put up no other" in said and not (church.home / f"work/{CLIP}/reel/job.md").exists(), said


@pytest.mark.parametrize("asked", [True, False])
def test_a_flag_that_is_taken_off_does_not_reach_back(church, capsys, monkeypatch, clock, asked):
    """158: a yes kept the place of a step that was only for those that are named."""
    end = '[steps.keep]\npause = "Is it there?"\nafter = "reel"\n'
    text = LOOKED if asked else LOOKED.replace('[steps.look]\npause = "Is it right?"\nafter = "words"\n', "").replace('after = "look"\n', "")
    story = STORY if asked else STORY.replace('after = "look"\n', "")
    stories = by_flow(church, monkeypatch, text + story + "only_when_named = true\n" + end, approved=asked)
    church.kit("go", capsys=capsys)
    church.flow("posting", text + story + end)
    code, said = church.kit("go", capsys=capsys)
    assert at(church) == ["facebook"] and not stories.asked, said


def test_a_day_that_goes_by_while_the_yes_is_wanted_is_told(church, capsys, monkeypatch, clock):
    by_flow(church, monkeypatch, LOOKED, approved=False)
    church.kit("set", CLIP, "goes_out", "monday", capsys=capsys)
    clock("2026-12-29T09:00")
    code, said = church.kit("go", capsys=capsys)
    assert "to tell the church:" in said and "waits for something else too" in said, said


def test_also_on_a_finished_clip_names_no_place_nobody_asked_for(church, capsys, monkeypatch, clock):
    by_flow(church, monkeypatch, LOOKED)
    church.kit("go", capsys=capsys)
    church.flow("posting", LOOKED + STORY + '[steps.tube]\ntool = "post-clip"\nafter = "look"\nwith = { place = "youtube" }\n')
    code, said = church.kit("set", CLIP, "goes_to", "also facebook-story", capsys=capsys)
    assert church.records.read(CLIP)["goes_to"] == ["facebook", "facebook-story"] and "youtube" not in said, said


# Not before its sermon ----------------------------------------------------------------------------------


SUBTITLED = 'title = "Week"\nexpects = ["transcript"]\n[steps.subtitles]\ntool = "make-subtitles"\n'
APPROVED = SUBTITLED + '[steps.approve]\npause = "Is it good?"\nafter = "subtitles"\n'


def waiting_sermon(church, capsys, text=APPROVED):
    church.flow("week", text)
    code, said = church.kit("join", "week", ID, capsys=capsys)
    assert code == 0, said
    record = church.records.read(ID)
    record.pop("public", None)  # nowhere to be seen yet
    church.records.save(record)


def test_a_clip_does_not_go_out_before_its_sermon(church, capsys, monkeypatch, clock):
    refs = three(church, monkeypatch, Reels())
    waiting_sermon(church, capsys)
    clock("2026-12-28T09:00")  # the first one's day
    code, said = church.kit("go", capsys=capsys)
    assert out(church, refs) == [False] * 3 and "has not had its own yes yet (it waits at 'approve')" in said and "to tell the church" not in said, said
    code, said = church.kit("next", CLIP, capsys=capsys)
    assert "later   facebook" in said and "a clip does not go out before its sermon" in said and "Its day is Monday 28 December" in said, said
    assert "not out yet: its sermon" in church.kit("clips", capsys=capsys)[1]
    code, said = church.kit("do", CLIP, "facebook", "--again", capsys=capsys)
    assert code == 1 and "before its sermon" in said, said
    clock("2026-12-29T09:00")
    code, said = church.kit("go", capsys=capsys)
    assert "was to go out on Monday 28 December" in said and "It waits for something else too: its sermon" in said and out(church, refs) == [False] * 3, said
    church.flow("week", APPROVED + "[steps.broken")
    assert "cannot be read" in church.kit("next", f"clip/{ID}-two", capsys=capsys)[1], "nobody knows then whether it had its yes"
    church.flow("week", APPROVED)
    code, said = church.kit("pass", ID, "approve", "--by", "the pastor", capsys=capsys)
    assert code == 0, said
    clock("2026-12-30T09:00")  # the second one's day
    church.kit("go", capsys=capsys)
    assert out(church, refs) == [False, True, False]


def test_a_sermon_that_is_to_be_seen_already_holds_nothing_when_it_is_asked_again(church, capsys, monkeypatch, clock):
    refs = three(church, monkeypatch, Reels())
    waiting_sermon(church, capsys)
    record = church.records.read(ID)
    record["public"] = True
    church.records.save(record)
    clock("2026-12-28T09:00")
    church.kit("go", CLIP, capsys=capsys)
    assert out(church, refs) == [True, False, False]


def test_a_church_may_have_its_clips_go_ahead(church, capsys, monkeypatch, clock):
    refs = three(church, monkeypatch, Reels())
    waiting_sermon(church, capsys)
    clock("2026-12-28T09:00")
    name = next(iter(church.records.read(CLIP).work["flows"]))
    path = church.home / "flows" / f"{name}.toml"
    path.write_text("ahead = true\n" + path.read_text(encoding="utf-8"), encoding="utf-8")
    church.kit("go", capsys=capsys)
    assert out(church, refs) == [True, False, False]
    church.flow("bad", 'title = "B"\nahead = true\n[steps.a]\npause = "?"\n')
    assert "is for a flow of clips" in church.kit("flows", capsys=capsys)[1]


def test_a_clip_waits_too_when_its_sermon_was_taken_off_its_flow_without_a_yes(church, capsys, monkeypatch, clock):
    refs = three(church, monkeypatch, Reels())
    waiting_sermon(church, capsys)
    church.kit("leave", "week", ID, capsys=capsys)
    assert church.records.read(ID)["public"] is False
    clock("2026-12-28T09:00")
    church.kit("go", CLIP, capsys=capsys)
    assert out(church, refs) == [False] * 3
    assert "was taken off a flow before it had its yes" in church.kit("next", CLIP, capsys=capsys)[1]
    code, said = church.kit("use", "post-clip", CLIP, "--place", "facebook", capsys=capsys)
    assert code == 1 and "before its sermon" in said and out(church, refs) == [False] * 3, said
    church.kit("set", ID, "public", "true", capsys=capsys)
    church.kit("go", CLIP, capsys=capsys)
    assert out(church, refs) == [True, False, False]


def test_a_tool_that_is_run_by_itself_waits_for_the_sermon_too(church, capsys, monkeypatch, clock):
    refs = three(church, monkeypatch, Reels())
    waiting_sermon(church, capsys)
    code, said = church.kit("use", "post-clip", CLIP, "--place", "facebook", capsys=capsys)
    assert code == 1 and "it waits at 'approve'" in said and out(church, refs) == [False] * 3, said


@pytest.mark.parametrize("sermons_flow", [None, SUBTITLED])
def test_a_sermon_on_no_flow_or_with_no_pause_holds_nothing(church, capsys, monkeypatch, clock, sermons_flow):
    refs = three(church, monkeypatch, Reels())
    if sermons_flow:
        waiting_sermon(church, capsys, sermons_flow)
    clock("2026-12-28T09:00")
    church.kit("go", CLIP, capsys=capsys)
    assert out(church, refs) == [True, False, False]
