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
SERMON, EPISODES, SERVICE = range(3)
LATE = ("see it through.\"", "see it through. If it isn't done by Wednesday, tell an admin.\"")


def step(flow: dict, name: str) -> dict:
    return next(s for s in flow["steps"] if s["name"] == name)


def without(name: str):
    return lambda flow: flow["steps"].remove(step(flow, name))


def with_(name: str, /, **more):
    return lambda flow: step(flow, name).update(more)


def words(said: str):
    return lambda flow: step(flow, "tell-ada")["settings"].update(words=said)


@pytest.mark.parametrize("which", [SERMON, EPISODES, SERVICE])
def test_the_flows_go_through(which):
    _, flow, page = FLOWS[which]
    told, wrong = play.play(flow, play.the_kit(), page)
    assert wrong == []
    assert len(told) == len(flow["steps"]) + 1


@pytest.mark.parametrize("which, change, says", [
    (SERMON, without("card"), "video: it can't work without sermon.title_card, and nothing in the flow makes it"),
    (SERMON, with_("texts", settings={}), "recording only may find that"),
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
    _, flow, page = FLOWS[which]
    flow = copy.deepcopy(flow)
    change(flow)
    assert says in "\n".join(play.play(flow, play.the_kit(), page)[1])


def test_only_one_place_says_when_something_is_late():
    _, flow, page = FLOWS[SERMON]
    assert "two places say when something is late" in "\n".join(play.play(flow, play.the_kit(), page.replace(*LATE))[1])
