"""The schemas of The Design (spec/schemas/) take what is right and refuse what isn't: roles, permissions,
who is asked, a run with its id, and a step that works on several records. The names behind them, like a
role that is on no list, are looked up by spec/make.py."""

from __future__ import annotations

import copy
import json

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from kit import KIT

SCHEMAS = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in (KIT / "spec" / "schemas").glob("*.schema.json")}
REGISTRY = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in SCHEMAS.values()])

ROLES = {"roles": {"elder": {"called": "Elder"}, "pastor": {"called": "Pastor"},
                   "flow-manager": {"called": "Flow manager", "may": ["change-flow", "run-flow"]}}}
MARK = {"id": "mark-jones", "type": "person", "name": "Mark Jones", "roles": ["elder", "flow-manager"], "may": ["post"]}
CLIP = "clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680"


def fits(name: str, value) -> bool:
    return Draft202012Validator({"$ref": name}, registry=REGISTRY).is_valid(value)


def roles(**more) -> dict:
    return {"roles": {**copy.deepcopy(ROLES["roles"]), **more}}


def run(**more) -> dict:
    return {**copy.deepcopy(SCHEMAS["run.schema.json"]["examples"][0]), **more}


@pytest.mark.parametrize("value", [
    ROLES,
    roles(deacon={"called": "Deacon", "may": []}),
    roles(deacon={"called": "Deacon", "may": ["change-sermon"]}),  # whoever the church allows
    roles(retreats={"called": "Retreats", "may": ["change-retreat"]}),  # a kind that the church added
    roles(helper={"called": "Helper", "may": ["post", "change-setting", "change-person"]}),
])
def test_a_list_of_roles_fits(value):
    assert fits("people-settings.schema.json", value)


@pytest.mark.parametrize("value", [
    {},
    {"titles": {"elder": {"called": "Elder"}}},
    roles(admin={"called": "Admin"}),  # built in, and never a church's to write
    roles(pastor={"called": "Pastor", "counts_as": ["elder"]}),
    roles(Elder={"called": "Elder"}),
    roles(deacon={"may": ["post"]}),
    roles(deacon={"called": "Deacon", "may": "post"}),
    roles(deacon={"called": "Deacon", "may": True}),
    roles(deacon={"called": "Deacon", "may": ["everything"]}),
    roles(deacon={"called": "Deacon", "may": ["sermon"]}),
    roles(deacon={"called": "Deacon", "may": ["override"]}),  # only an admin goes over a no
    roles(deacon={"called": "Deacon", "may": ["post", "post"]}),
])
def test_a_list_of_roles_that_is_wrong_is_refused(value):
    assert not fits("people-settings.schema.json", value)


@pytest.mark.parametrize("value", [
    MARK,
    {**MARK, "roles": ["admin"]},
    {**MARK, "roles": ["pastor", "elder"]},
    {"id": "tom-park", "type": "person", "name": "Tom Park"},
])
def test_a_person_fits(value):
    assert fits("person.schema.json", value)


@pytest.mark.parametrize("value", [
    {**MARK, "titles": ["elder"]},
    {**MARK, "roles": "elder"},
    {**MARK, "roles": ["role.elder"]},
    {**MARK, "roles": ["elder", "elder"]},
    {**MARK, "may": "post"},
    {**MARK, "may": ["sing"]},
    {**MARK, "owner": True},
])
def test_a_person_that_is_wrong_is_refused(value):
    assert not fits("person.schema.json", value)


@pytest.mark.parametrize("who, right", [
    (["role.elder"], True), (["role.admin"], True), (["role.elder", "person.ada-vale"], True),
    (["title.elder"], False), (["serving.slides"], False), (["elder"], False), ("role.elder", False), ([], False), (["role.elder", "role.elder"], False),
])
def test_who_is_a_list_of_roles_and_people(who, right):
    assert fits("asking.schema.json", {"who": who}) is right


def test_a_run_is_named_by_its_id():
    assert fits("run.schema.json", run())
    assert not fits("run.schema.json", run(id="sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6"))


def test_a_step_can_keep_track_of_several_records():
    one = {"state": "waiting", "since": "2026-03-09T15:20:11Z"}
    right = {**one, "each": {CLIP: {**one, "tries": 1, "codes": ["d04b"], "made": {"clip.video": 1}}}}
    assert fits("run.schema.json", run(steps={"clip": right}))
    for wrong in ({"0b7d": one}, {CLIP: {"state": "waiting"}}, {CLIP: {**one, "each": {CLIP: one}}}, {CLIP: {**one, "state": "ready"}}):
        assert not fits("run.schema.json", run(steps={"clip": {**one, "each": wrong}}))


def test_what_a_flow_command_answers_has_the_id_of_the_run():
    answer = SCHEMAS["flow-answer.schema.json"]["examples"][0]
    assert fits("flow-answer.schema.json", answer)
    assert not fits("flow-answer.schema.json", {k: v for k, v in answer.items() if k != "run"})


def test_a_run_and_its_answer_can_wait_for_a_record():
    """A flow that was started with `--record new` has none until its first step has brought one."""
    assert fits("run.schema.json", {k: v for k, v in run().items() if k != "record"})
    answer = SCHEMAS["flow-answer.schema.json"]["examples"][0]
    assert fits("flow-answer.schema.json", {k: v for k, v in answer.items() if k not in ("record", "name")})
    assert not fits("flow-answer.schema.json", {k: v for k, v in answer.items() if k != "name"})  # a record has a name


def test_a_clip_can_say_that_it_goes_to_fewer_places_and_never_that_it_goes_ahead_of_its_sermon():
    """A clip whose sermon has no yes is asked about each time. No switch turns that off (decision-95)."""
    clip = SCHEMAS["clip.schema.json"]["examples"][0]
    assert fits("clip.schema.json", clip) and fits("clip.schema.json", {**clip, "goes_to": ["church-page.post-story"]})
    assert not fits("clip.schema.json", {**clip, "ahead": True}) and not fits("clip.schema.json", {**clip, "goes_to": []})
    assert not fits("sermon.schema.json", {**SCHEMAS["sermon.schema.json"]["examples"][0], "goes_to": ["main-channel"]})


@pytest.mark.parametrize("value, right", [("5m", True), ("3h", True), ("5h30m", True), ("2d", True), ("2d12h", True), ("PT5M", False), ("", False), ("m", False), ("30m5h", False), ("5 m", False), ("10M", False)])
def test_a_length_of_time_is_a_number_and_a_letter(value, right):
    assert fits("common.schema.json#/$defs/duration", value) is right


def test_a_flow_has_no_end_of_its_own():
    flow = SCHEMAS["flow.schema.json"]["examples"][0]
    assert fits("flow.schema.json", flow)
    for gone in ({"max_copies": 1}, {"when_full": "replace"}, {"give_up_after": "6d"}, {"ahead": True}):
        assert not fits("flow.schema.json", {**flow, **gone})


def test_one_yes_can_cover_what_another_step_made():
    flow = SCHEMAS["flow.schema.json"]["examples"][0]
    step = {"name": "posts", "tool": "churchkit.write-clip-posts", "approval": {"who": ["role.elder"], "covers": ["clip.video"]}}
    assert fits("flow.schema.json", {**flow, "steps": [step]})
    assert not fits("flow.schema.json", {**flow, "steps": [{**step, "approval": {"covers": ["clip.video"]}}]})
    assert not fits("asking.schema.json", {"who": ["role.elder"], "covers": ["clip.video"]})  # only a yes covers something


def test_a_run_can_be_on_hold_and_says_who_held_it():
    held = {"since": "2026-03-08T21:10:00Z", "by": "agent", "why": "The name in the transcript is wrong"}
    assert fits("run.schema.json", run(on_hold=held)) and fits("run.schema.json", run(on_hold={**held, "by": "person.ada-vale"}))
    for wrong in ({**held, "by": "role.admin"}, {k: v for k, v in held.items() if k != "why"}):
        assert not fits("run.schema.json", run(on_hold=wrong))
    for state in ("queued", "ended"):
        assert not fits("run.schema.json", run(state=state))


def test_each_copy_says_where_the_sermon_is_in_it():
    sermon = SCHEMAS["sermon.schema.json"]["examples"][0]
    copy_ = sermon["media"][0]
    assert fits("sermon.schema.json", {**sermon, "media": [{**copy_, "sermon_bounds": {"start": 0}}]})  # nobody knows yet how long it is
    assert not fits("sermon.schema.json", {**sermon, "media": [{k: v for k, v in copy_.items() if k != "sermon_bounds"}]})
    assert not fits("sermon.schema.json", {**sermon, "sermon_bounds": {"start": 0, "end": 10}})


def test_a_message_has_its_id_before_it_is_sent():
    question = copy.deepcopy(SCHEMAS["question.schema.json"]["examples"][0])
    message = {"message": "5e1c", "person": "person.john-carter", "by": "gmail"}
    for state, right in (({"state": "to-send"}, True), ({"state": "handed-over", "handed_over": "2026-03-08T21:06:31Z"}, True),
                         ({"state": "sent", "at": "2026-03-08T21:06:40Z"}, True), ({"state": "failed", "failed": "The mailbox can't be reached"}, True),
                         ({}, False), ({"state": "handed-over"}, False), ({"state": "sent"}, False), ({"state": "failed"}, False), ({"state": "lost"}, False)):
        question["asked"] = [{**message, **state}]
        assert fits("question.schema.json", question) is right, state
    question["asked"] = [{"person": "person.john-carter", "by": "gmail", "state": "to-send"}]
    assert not fits("question.schema.json", question)


def test_each_field_that_a_question_is_about_is_settled_by_itself():
    question = copy.deepcopy(SCHEMAS["question.schema.json"]["examples"][0])
    question["about"] = [{"thing": CLIP, "field": f"posts.{p}.post-short.words", "version": 1, "state": s} for p, s in (("main-channel", "answered"), ("church-page", "withdrawn"))]
    question["state"] = "answered"
    assert fits("question.schema.json", question)
    del question["about"][1]["state"]
    assert not fits("question.schema.json", question)


def test_someone_can_be_asked_to_look():
    question = copy.deepcopy(SCHEMAS["question.schema.json"]["examples"][0])
    assert fits("question.schema.json", {**question, "kind": "look", "about": [{"thing": "outbox/c2d8", "state": "open"}]})
    assert not fits("question.schema.json", {**question, "kind": "not-sure"})


@pytest.mark.parametrize("by, right", [("schedule.sunday", True), ("person.ada-vale", True), ("schedule", False), ("sunday", False), ("role.elder", False)])
def test_a_run_says_which_task_or_which_person_started_it(by, right):
    assert fits("run.schema.json", run(started={"at": "2026-03-08T20:00:04Z", "by": by})) is right


def test_a_worker_can_say_that_the_design_cannot_be_used():
    status = {**SCHEMAS["worker-status.schema.json"]["examples"][0], "state": "failed", "why": "The title runs off the edge"}
    assert fits("worker-status.schema.json", {**status, "problem": "unusable"})
    assert not fits("worker-status.schema.json", {**status, "problem": "ugly"})


def test_a_task_knows_what_the_agent_has_been_told():
    task = SCHEMAS["agent-task.schema.json"]["examples"][0]
    assert fits("agent-task.schema.json", {**task, "wanted": [{"person": "person.paul-reed", "words": "The title is too small.", "version": 1}], "told": 0})
    assert not fits("agent-task.schema.json", {**task, "told": "all"})
    assert not fits("agent-task.schema.json", {**task, "begun_before": {"at": "2026-03-08T22:20:05Z"}})  # whoever takes it up looks first


def test_an_answer_can_hand_a_task_back_and_can_be_about_a_question_alone():
    answer = SCHEMAS["flow-answer.schema.json"]["examples"][0]
    task = {"code": "4f2a", "read": "/a/task.md", "write": "/a/answer.json", "then": ["churchkit", "task", "finished", "4f2a"], "until": "2026-03-08T18:20:05-05:00"}
    assert fits("flow-answer.schema.json", {**answer, "task": {**task, "why": "The title runs off the edge."}})
    assert not fits("flow-answer.schema.json", {**answer, "task": {**task, "why": ""}})
    alone = {"needs_you": [], "asked": answer["asked"], "wait": ["churchkit", "flow", "wait"], "come_back": answer["come_back"]}
    assert fits("flow-answer.schema.json", alone)
    assert not fits("flow-answer.schema.json", {k: v for k, v in alone.items() if k != "asked"})


def test_a_provider_says_whether_its_messages_have_an_id():
    provider = copy.deepcopy(SCHEMAS["provider.schema.json"]["examples"][0])
    provider["tools"]["send-message"] = {"done_by": "agent", "takes": "use-a-connection", "message_ids": True}
    assert fits("provider.schema.json", provider)
    provider["tools"]["send-message"]["message_ids"] = "sometimes"
    assert not fits("provider.schema.json", provider)


def test_a_message_in_the_outbox_says_since_when_the_agent_has_it():
    entry = {**SCHEMAS["outbox-entry.schema.json"]["examples"][0], "state": "sending"}
    assert fits("outbox-entry.schema.json", {**entry, "handed_over": "2026-03-08T22:20:05Z"})
    assert not fits("outbox-entry.schema.json", {**entry, "handed_over": "10:30"})


def test_a_task_that_failed_is_not_said_in_its_answer():
    assert fits("answer.schema.json", {"task": "4f2a", "result": "not-yet"})
    assert not fits("answer.schema.json", {"task": "4f2a", "result": "failed"})


def test_who_serves_is_said_with_does():
    service = SCHEMAS["service.schema.json"]["examples"][0]
    assert fits("service.schema.json", service)
    assert not fits("service.schema.json", {**service, "serving": [{"role": "slides", "names": ["Mia Lund"]}]})


@pytest.mark.parametrize("says, right", [
    ({"means": "yes"}, True), ({"means": "change", "about": "posts.church-page.post-short.words"}, True), ({"means": "yes", "chose": [1, 3]}, True),
    ({"means": "yes", "about": 1}, False), ({"means": "yes", "about": "A"}, False), ({"means": "yes", "chose": ["A"]}, False), ({"means": "yes", "chose": [1, 1]}, False), ({"means": "yes", "chose": [0]}, False),
])
def test_an_answer_names_a_field_or_the_number_of_a_choice(says, right):
    question = copy.deepcopy(SCHEMAS["question.schema.json"]["examples"][0])
    question["answers"][0]["says"] = [says]
    assert fits("question.schema.json", question) is right


def test_a_question_keeps_what_each_number_meant():
    question = SCHEMAS["question.schema.json"]["examples"][0]
    pictures = [{"words": "This picture", "means": "yes", "chose": 1}, {"words": "This picture", "means": "yes", "chose": 2}, {"words": "None of them, try again", "means": "change"}]
    assert fits("question.schema.json", {**question, "answers_offered": pictures})
    assert not fits("question.schema.json", {**question, "answers_offered": [{**pictures[0], "chose": "A"}, pictures[2]]})
    offered = [{"words": "Yes", "means": "yes"}, {"words": "Yes, and let it go out without that yes", "means": "yes", "override": True}, {"words": "No", "means": "no"}]
    assert fits("question.schema.json", {**question, "answers_offered": offered})
    assert not fits("question.schema.json", {**question, "answers_offered": [{**offered[0], "override": "yes"}, offered[2]]})


def test_an_entry_keeps_which_check_a_person_has_settled():
    entry = SCHEMAS["outbox-entry.schema.json"]["examples"][0]
    settled = {"check": "hidden", "person": "person.ada-vale", "at": "2026-03-11T17:00:00Z", "sends": {"sermon.video": 1}}
    assert fits("outbox-entry.schema.json", {**entry, "go_ahead": [settled, {**settled, "check": "rule", "rule": "passage-on-every-sermon"}]})
    for wrong in ({k: v for k, v in settled.items() if k != "sends"}, {**settled, "check": "waiting-for-a-yes"}, {**settled, "check": "rule"}):
        assert not fits("outbox-entry.schema.json", {**entry, "go_ahead": [wrong]})


def test_a_message_can_wait_in_the_outbox_for_a_step():
    """Ada hears that the sermon is online once the website is up again, also if her flow is long finished."""
    entry = SCHEMAS["outbox-entry.schema.json"]["examples"][0]
    assert fits("outbox-entry.schema.json", {**entry, "waits_for": ["step.website"]})
    assert fits("outbox-entry.schema.json", {**entry, "waits_for": ["sermon.posts.main-channel.post-video.link"]})
    assert not fits("outbox-entry.schema.json", {**entry, "waits_for": ["website"]}) and not fits("outbox-entry.schema.json", {**entry, "waits_for": []})


def test_a_gap_says_which_flow_did_not_start_and_on_which_day():
    state = SCHEMAS["schedule-state.schema.json"]["examples"][0]
    gap = {"seen": "2026-03-23T13:00:04Z", "missed": [{"task": "sunday", "day": "2026-03-15"}, {"task": "sunday", "day": "2026-03-22"}]}
    assert fits("schedule-state.schema.json", {**state, "gap": gap})
    for wrong in ({**gap, "missed": []}, {**gap, "missed": [{"task": "sunday"}]}, {"missed": gap["missed"]}):
        assert not fits("schedule-state.schema.json", {**state, "gap": wrong})


def test_a_church_says_where_its_services_and_songs_are_kept():
    church = SCHEMAS["church-settings.schema.json"]["examples"][0]
    assert fits("church-settings.schema.json", {**church, "kept": {"service": "computer", "song": "repository"}})
    assert not fits("church-settings.schema.json", {**church, "kept": {"sermon": "computer"}})
    assert not fits("church-settings.schema.json", {**church, "kept": {"service": "somewhere"}})
