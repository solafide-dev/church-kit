"""spec/play.py plays the flows of The Design through by the contracts of their tools. Each test breaks one of them
in one way, and says what the program has to answer. That the pages' own flows go through is in test_docs.py."""

from __future__ import annotations

import copy
import sys

import pytest

from kit import KIT

sys.path.insert(0, str(KIT / "spec"))
import play  # noqa: E402

FLOWS = list(play.flows_of(play.PAGES / "the-whole-picture.md"))
CARD, SERMON, EPISODES, SERVICE = range(4)
LATE = ("see it through.\"", "see it through. If it isn't done by Wednesday, tell an admin.\"")


def step(flow: dict, name: str) -> dict:
    return next(s for s in flow["steps"] if s["name"] == name)


def without(name: str):
    return lambda flow: flow["steps"].remove(step(flow, name))


def with_(name: str, /, **more):
    return lambda flow: step(flow, name).update(more)


def words(said: str):
    return lambda flow: step(flow, "tell-ada")["settings"].update(words=said)


@pytest.mark.parametrize("which", [CARD, SERMON, EPISODES, SERVICE])
def test_the_flows_go_through(which):
    _, flow, page, others = FLOWS[which]
    told, wrong = play.play(flow, play.the_kit(), page, others)
    assert wrong == []
    assert len(told) == len(flow["steps"]) + 1


@pytest.mark.parametrize("which, change, says", [
    (SERMON, without("card"), "video: it can't work without sermon.title_card, and nothing in the flow makes it"),
    (SERMON, with_("texts", settings={}), "cut: it can't work without sermon.bounds, and nothing in the flow makes it"),
    (EPISODES, with_("texts", settings={}), "episodes only may find that"),
    (SERMON, with_("subtitles", requires=["sermon.transcript"]), "subtitles: it uses sermon.cut_transcript, which cut makes, and doesn't wait"),
    (SERMON, with_("video", requires=["step.recording"]), "video: it uses sermon.leveled, which sound makes, and doesn't wait for it"),
    (SERMON, without("spotify"), "posts: it makes sermon.posts.spotify.post-audio.words, and nobody uses that"),
    (SERMON, with_("tell-ada", settings={"who": ["person.ada-vale"]}), "can't work without the setting 'words'"),
    (SERMON, words("On {day}"), "its message has {day} in it, which is no field"),
    (SERMON, words("{sermon.posts.vimeo.post-video.link}"), "nothing in the flow makes it or asks for it"),
    (SERMON, words("{sermon.title} is up"), "the page doesn't show the message"),
    (SERMON, with_("sound", name="louder"), "the status doesn't have each step of the flow once"),
    (EPISODES, without("episodes"), "transcript: it can't work without sermon.recording"),
    (EPISODES, without("page"), "texts: it makes sermon.summary, and nobody uses that"),
    (SERVICE, with_("bulletin", requires=["step.songs"]), "bulletin: it uses service.passage_words, which readings makes, and doesn't wait"),
    (SERVICE, with_("order", requires=["step.slides"]), "wait for each other"),
    (SERVICE, with_("songs", requires=["step.nope"]), "it waits for step.nope, which isn't in the flow"),
])
def test_a_flow_that_cannot_run_is_refused(which, change, says):
    _, flow, page, others = FLOWS[which]
    flow = copy.deepcopy(flow)
    change(flow)
    assert says in "\n".join(play.play(flow, play.the_kit(), page, others)[1])


def test_only_one_place_says_when_something_is_late():
    _, flow, page, _ = FLOWS[SERMON]
    assert "two places say when something is late" in "\n".join(play.play(flow, play.the_kit(), page.replace(*LATE))[1])


def test_a_message_waits_for_the_step_that_posts_and_not_for_the_link():
    _, flow, _, _ = FLOWS[SERMON]
    assert any("tell-ada" in t and "step.youtube" in t and ".link" not in t for t in play.play(flow, play.the_kit())[0])


def test_what_a_flow_makes_can_be_for_another_flow_of_the_same_church_and_not_for_nobody():
    _, flow, page, others = FLOWS[CARD]
    assert "nobody uses that" in "\n".join(play.play(flow, play.the_kit(), page)[1])
    assert play.play(flow, play.the_kit(), page, others)[1] == []
