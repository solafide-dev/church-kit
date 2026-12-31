"""The Design's schemas take what is right and refuse what isn't, and spec/make.py refuses a rule that nobody
decided. That the pages and the lists fit together is in test_docs.py."""

from __future__ import annotations

import copy
import json
import shutil
import subprocess

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from kit import KIT

SCHEMAS = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in (KIT / "spec" / "schemas").glob("*.schema.json")}
REGISTRY = Registry().with_resources([(s["$id"], Resource.from_contents(s)) for s in SCHEMAS.values()])


def with_(name: str, **more) -> tuple[str, dict]:
    return name, {**copy.deepcopy(SCHEMAS[f"{name}.schema.json"]["examples"][0]), **more}


def fits(name: str, value) -> bool:
    return Draft202012Validator({"$ref": f"{name}.schema.json"}, registry=REGISTRY).is_valid(value)


CLIP = "clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680"
SINCE = "2026-03-08T17:00:00-05:00"
STEP = {"name": "texts", "tool": "churchkit.write-summary"}


@pytest.mark.parametrize("name, value", [
    with_("flow", works_on="retreat"),  # a kind that a church made
    with_("flow", steps=[{**STEP, "requires": ["sermon.leveled", "step.sound"], "approval": {"who": ["role.elder"], "yeses": 3}}]),
    with_("run", state="held", why="The transcript stops after 12 minutes."),
    with_("person", roles=["elder", "group-leader"], may=["change-flows"]),
    with_("sermon", title="Changed"),
    with_("message", choices=[{"sermon.title_card": 1}, {"sermon.title_card": 2}], answer={"from": "person.john-carter", "words": "2", "means": "yes", "chose": 2}),
    with_("run", steps={"clip-texts": {"state": "working", "since": SINCE, "records": {CLIP: {"state": "asked", "since": SINCE}}}}),  # each record stands somewhere of its own
    with_("answer", done=True, choices=[{"sermon.title": "The Good Shepherd"}, {"sermon.title": "I Know My Own"}]),
])
def test_what_is_right_fits(name, value):
    assert fits(name, value)


@pytest.mark.parametrize("name, value", [
    with_("flow", max_copies=1),  # no flow says how many of it may run
    with_("flow", steps=[{**STEP, "approval": True}]),  # one type each
    with_("flow", steps=[{**STEP, "approval": {"who": "role.elder"}}]),
    with_("flow", steps=[{**STEP, "requires": ["summary"]}]),  # a name says its kind first
    with_("message", to="role.elder"),  # one message, one person
    with_("message", answer={"from": "person.john-carter", "means": "yes"}),  # no yes without the words
    with_("message", choices=[{"sermon.title_card": 1}]),  # one is nothing to choose from
    with_("run", steps={"clip-texts": {"state": "working", "since": SINCE, "records": {CLIP: "asked"}}}),
    with_("status", runs=[{k: v for k, v in SCHEMAS["status.schema.json"]["examples"][0]["runs"][0].items() if k != "watch"}]),  # it always names the file to watch
    with_("status", needs_you={"steps": [{"run": "7c31", "step": "texts"}]}),  # what needs the agent comes with its command
    with_("person", may=["override"]),
    with_("person", owner=True),
    with_("sermon", picture="a.jpg"),
    ("sermon", {"title": "No id and no date"}),
    ("schedule", {"tasks": [{"name": "both", "cron": "0 7 * * *", "at": "2026-05-01T09:00:00-05:00", "prompt": "x"}]}),
    ("schedule", {"tasks": [{"name": "neither", "prompt": "x"}]}),
])
def test_what_is_wrong_is_refused(name, value):
    assert not fits(name, value)


GOOD = "\n".join(["", "It's true. <!-- d110 -->", ""])


@pytest.mark.parametrize("added, says", [
    (GOOD, ""),
    ("\nNobody decided this.\n", "no mark"),
    ("\n- One. <!-- d110 -->\n- Two.\n", "no mark"),
    ("\nOld. <!-- d1 -->\n", "d1 was replaced"),
    ("\nMade up. <!-- d9999 -->\n", "there's no decision d9999"),
    ("\nRun `churchkit go now`. <!-- d110 -->\n", "there's no command"),
    ("\nRun `churchkit flow wait 7c31 --at-most 10m`. <!-- d128 -->\n", ""),
    ("\nRun `churchkit flow stop 7c31`. <!-- d110 -->\n", "lacks --reason"),
    ("\n<!-- fits: flow -->\n```yaml\nworks_on: sermon\nsteps:\n  - {name: a, tool: podcast.ingest-recording, help_after: PT3H}\n```\n", "'PT3H' is not a 'duration'"),
    ("\n```yaml\na: 1\n```\n", "says neither which schema it fits"),
    ("\n<!-- fits: flow -->\n```yaml\nworks_on: sermon\nsteps:\n  - {name: a, tool: whisper.transcribe}\n  - {name: b, tool: whisper.transcribe}\n```\n", "both always make sermon.transcript"),
    ("\n<!-- fits: flow -->\n```yaml\nworks_on: sermon\nsteps:\n  - {name: a, tool: whisper.guess}\n```\n", "has no tool 'guess'"),
])
def test_make_refuses_what_nobody_decided_and_what_leads_nowhere(tmp_path, added, says):
    shutil.copytree(KIT / "spec", tmp_path / "spec", ignore=shutil.ignore_patterns("before"))
    shutil.copytree(KIT / "docs" / "the-design", tmp_path / "docs" / "the-design", ignore=shutil.ignore_patterns("before"))
    page = tmp_path / "docs" / "the-design" / "safe.md"
    page.write_text(page.read_text(encoding="utf-8") + added, encoding="utf-8")
    done = subprocess.run(["uv", "run", "--script", str(tmp_path / "spec" / "make.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    assert (done.returncode == 0) == (says == ""), done.stdout
    assert says in done.stdout
