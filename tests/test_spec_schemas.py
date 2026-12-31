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

ROLES = {"roles": {"elder": {"called": "Elder", "may": ["change-sermon"]}, "pastor": {"called": "Pastor"},
                   "flow-manager": {"called": "Flow manager", "may": ["change-flow", "run-flow"]}}}
MARK = {"id": "mark-jones", "type": "person", "name": "Mark Jones", "roles": ["elder", "flow-manager"], "may": ["change-song"]}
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
    roles(retreats={"called": "Retreats", "may": ["change-retreat"]}),  # a kind that the church added
    roles(helper={"called": "Helper", "may": ["post", "change-setting", "change-person", "change-look", "override"]}),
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
    roles(deacon={"called": "Deacon", "may": ["change-"]}),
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
    {**MARK, "may": "change-song"},
    {**MARK, "may": ["sing"]},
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


def test_a_clip_can_say_that_it_goes_out_ahead_of_its_sermon():
    clip = SCHEMAS["clip.schema.json"]["examples"][0]
    assert fits("clip.schema.json", {**clip, "ahead": True})
    assert not fits("clip.schema.json", {**clip, "ahead": "Sunday"})


def test_a_message_has_its_id_before_it_is_sent():
    question = copy.deepcopy(SCHEMAS["question.schema.json"]["examples"][0])
    question["asked"] = [{"message": "5e1c", "person": "person.john-carter", "by": "gmail"}]
    assert fits("question.schema.json", question)
    del question["asked"][0]["message"]
    assert not fits("question.schema.json", question)


def test_a_task_that_failed_is_not_said_in_its_answer():
    assert fits("answer.schema.json", {"task": "4f2a", "result": "not-yet"})
    assert not fits("answer.schema.json", {"task": "4f2a", "result": "failed"})


def test_who_serves_is_said_with_does():
    service = SCHEMAS["service.schema.json"]["examples"][0]
    assert fits("service.schema.json", service)
    assert not fits("service.schema.json", {**service, "serving": [{"role": "slides", "names": ["Mia Lund"]}]})
