"""Answering: a provider that does a thinking step's job in the agent's place.

A thinking tool's `answered_by` is "agent" (the default) or a provider that offers
`answering.answer`; the kit ships `gemini`. Nothing here reaches Gemini: its program's
one request is replaced by the test.
"""

import json

from test_runner import BEGIN, BEGIN_CODE

from conftest import places

POSTS = '''task = "write-the-posts"
kind = "agent"
service = true
title = "Fake posts"
about = "Writes the posts."
'''
FLOW = '''title = "Test"

[steps.begin]
tool = "custom-fake-begin"

[steps.posts]
tool = "custom-fake-posts"
after = ["begin"]
'''
SERMON = "2026-03-08-the-good-shepherd"


def set_up(church):
    church.own_tool("fake-posts", POSTS, prompt="Write what $church posts with this sermon.")
    church.own_tool("fake-begin", BEGIN, BEGIN_CODE)
    flow = church.flow("test", FLOW)
    church.kit("start", "test", "--name", "a.mp3", "--title", "The Good Shepherd")
    return flow


def gemini(church):
    return church.providers.module(church.providers.get("gemini"))


def test_the_agent_answers_unless_a_provider_is_named(church, capsys):
    set_up(church)
    tool = church.tools.get("custom-fake-posts")
    assert tool.settings["answered_by"]["default"] == "agent"
    assert tool.settings["answered_by"]["choices"] == ["agent", "gemini"]  # each provider that offers answering
    code, said = church.kit("do", SERMON, "posts", capsys=capsys)
    assert "this one is the agent's" in said


def test_gemini_answers_in_the_agents_place(church, capsys, monkeypatch):
    flow = set_up(church)
    church.write("config/custom-fake-posts.toml", 'answered_by = "gemini"\n')
    church.tools.config.cache_clear()

    # Without a key, the step is not ready, and says what is needed.
    code, said = church.kit("do", SERMON, "posts", capsys=capsys)
    assert "not set up" in said and "A Gemini key is available to this machine" in said

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    church.tools._lacking.cache_clear()
    sent = {}

    def ask(settings, path, body=None, timeout=180):
        sent.update(path=path, body=body)
        reply = json.dumps({"wording": {"youtube": {"title": "T", "words": "W"}}})
        return {"candidates": [{"content": {"parts": [{"text": reply}]}}]}

    monkeypatch.setattr(gemini(church), "ask", ask)
    code, said = church.kit("do", SERMON, "posts", capsys=capsys)
    assert code == 0 and "wording: saved" in said
    assert sent["path"] == "/gemini-4-hydrogen:generateContent"  # the provider's own model setting
    assert "Write what Grace Chapel posts" in sent["body"]["systemInstruction"]["parts"][0]["text"]
    record = church.records.read(SERMON)
    assert places(record)["youtube"] == {"title": "T", "words": "W"}
    assert church.flows.state(flow, record)["posts"]["state"] == "done"

    # A tool's own `model` is asked instead of the provider's.
    church.write("config/custom-fake-posts.toml", 'answered_by = "gemini"\nmodel = "gemini-test"\n')
    church.tools.config.cache_clear()
    church.kit("do", SERMON, "posts", "--again", capsys=capsys)
    assert sent["path"] == "/gemini-test:generateContent"

    # The church's work uses Gemini, so `churchkit providers` says so, and why.
    code, said = church.kit("providers", capsys=capsys)
    assert "answering" in said and "`answered_by` in config/custom-fake-posts.toml" in said
    assert [line for line in said.splitlines() if line.startswith("gemini")][0].split()[1:3] == ["set", "up"]


def test_when_gemini_fails_the_job_is_the_agents(church, capsys, monkeypatch):
    flow = set_up(church)
    church.write("config/custom-fake-posts.toml", 'answered_by = "gemini"\n')
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    def ask(settings, path, body=None, timeout=180):
        raise SystemExit("Gemini answered 403. The key was refused.")

    monkeypatch.setattr(gemini(church), "ask", ask)
    code, said = church.kit("do", SERMON, "posts", capsys=capsys)
    assert "Google Gemini failed: Gemini answered 403" in said and "now the agent's" in said
    folder = church.home / "work" / SERMON / "posts"
    job = (folder / "job.md").read_text(encoding="utf-8")
    assert "Google Gemini could not answer this" in job and "Answer it yourself" in job and "churchkit tell" in job

    # The agent's answer is taken, and Gemini is not asked over it.
    (folder / "answer.json").write_text(json.dumps({"wording": {"youtube": {"title": "T", "words": "W"}}}), encoding="utf-8")
    code, said = church.kit("do", SERMON, "posts", capsys=capsys)
    assert code == 0 and "wording: saved" in said
    assert church.flows.state(flow, church.records.read(SERMON))["posts"]["state"] == "done"


def test_answered_by_must_name_a_provider_that_answers(church):
    set_up(church)
    church.write("config/custom-fake-posts.toml", 'answered_by = "github"\n')
    errors = "\n".join(church.check.check().errors)
    assert "'answered_by' is 'github'; it must be one of: agent, gemini" in errors


def test_the_key_can_be_named_in_an_agents_own_store(church, capsys, monkeypatch):
    church.write("config/gemini.toml", 'credential = "custom.gemini"\n')
    provider = church.providers.get("gemini")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    from kit import credentials

    monkeypatch.setattr(credentials, "store_here", lambda: True)
    assert church.providers.lacking(provider) == []  # the store holds the key, so nothing is missing here
    monkeypatch.setattr(credentials, "store_here", lambda: False)
    church.providers.config.cache_clear()
    assert "A Gemini key is available to this machine" in church.providers.lacking(provider)[0]  # named, but not on this machine
    monkeypatch.undo()
    monkeypatch.setattr(credentials, "store_here", lambda: True)
    church.write("config/gemini.toml", "")
    church.providers.config.cache_clear()
    assert "A Gemini key is available to this machine" in church.providers.lacking(provider)[0]

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(gemini(church), "ask", lambda settings, path, body=None, timeout=60: {"displayName": "Gemini Test"})
    code, said = church.kit("provider", "gemini", "--check", capsys=capsys)
    assert code == 0 and "the key works" in said and "Gemini Test" in said


# The church's agent is the answering provider the kit uses unless the church chooses another.


def test_the_agent_is_a_provider_and_the_default_for_answering(church):
    agent = church.providers.get("agent")
    assert agent.problems == [] and agent.offers("answering", "answer")
    assert agent.services["answering"]["title"] == church.providers.get("gemini").services["answering"]["title"]
    assert church.providers.default("answering") == "agent"
    assert church.providers.lacking(agent) == []  # nothing to set up
    from kit import notify
    assert church.providers.default("notify") == notify.DEFAULT == "chat"  # the chat, marked the same way
    assert church.providers.title_problems() == []


def test_an_empty_answered_by_means_the_agent(church, capsys):
    flow = set_up(church)
    tool = church.tools.get("custom-fake-posts")
    for given in ({}, {"answered_by": ""}, {"answered_by": "agent"}):
        values = church.tools.settings_for(tool, given)
        assert church.providers.answerer_of(tool, values).name == "agent"
        assert church.providers.answers_by_program(tool, values) is False
    assert church.flows.doer(flow.steps["posts"]) == "agent"

    # `churchkit providers` shows the agent filling answering, and why.
    code, said = church.kit("providers", capsys=capsys)
    rows = [line.split(None, 2) for line in said.splitlines() if line.strip().startswith("answering")]
    assert rows == [["answering", "agent", "the kit's own, for every thinking step whose `answered_by` is not set"]]
    assert [line for line in said.splitlines() if line.startswith("agent ")][0].split()[1:3] == ["set", "up"]

    # Gemini named for the tool: the step is a program's, and Gemini fills answering instead.
    church.write("config/custom-fake-posts.toml", 'answered_by = "gemini"\n')
    church.tools.config.cache_clear()
    assert church.flows.doer(flow.steps["posts"]) == "code"
    code, said = church.kit("providers", capsys=capsys)
    assert "gemini" in [line.split()[1] for line in said.splitlines() if line.strip().startswith("answering")]


def test_a_name_that_answers_nothing_falls_back_to_the_agent(church, capsys):
    set_up(church)
    tool = church.tools.get("custom-fake-posts")
    assert church.providers.answers_by_program(tool, {"answered_by": "nobody"}) is True
    church.write("config/custom-fake-posts.toml", 'answered_by = "nobody"\n')
    church.tools.config.cache_clear()
    code, said = church.kit("do", SERMON, "posts", capsys=capsys)
    assert "'nobody' has no way in that a program can use to answer" in said and "now the agent's" in said


def test_a_churchs_own_answering_provider_with_instructions_is_the_agents_job(church, capsys):
    set_up(church)
    church.write("custom/providers/helper/provider.toml", '''title = "A helper"
about = "Another agent the church has."

[services.answering]
title = "Answering"
about = "Doing a thinking step's job."

[services.answering.actions.answer]
about = "Answer it."

[[ways]]
name = "ask"
kind = "agent"
about = "Ask the helper."
''')
    church.write("custom/providers/helper/ask.md", "Ask the helper.\n")
    church.providers.every.cache_clear()
    tool = church.tools.get("custom-fake-posts")
    assert church.providers.answers_by_program(tool, {"answered_by": "custom-helper"}) is False
    church.write("config/custom-fake-posts.toml", 'answered_by = "custom-helper"\n')
    church.tools.config.cache_clear()
    code, said = church.kit("do", SERMON, "posts", capsys=capsys)
    assert "this one is the agent's" in said


def test_only_the_kits_providers_say_what_they_are_the_default_for(church):
    church.write("custom/providers/loud/provider.toml", '''title = "Loud"
about = "Says it is the default."
default_for = ["notify"]

[services.notify]
title = "Notifying"
about = "Telling."

[services.notify.actions.tell]
about = "Tell."

[[ways]]
name = "say"
kind = "agent"
about = "Say it."
''')
    church.write("custom/providers/loud/say.md", "Say it.\n")
    church.providers.every.cache_clear()
    loud = church.providers.get("custom-loud")
    assert any("'default_for' is for the kit's own providers" in p for p in loud.problems)
    assert church.providers.default("notify") == "chat"


def test_the_providers_page_puts_the_default_first(church):
    page = church.reference.providers_page()
    answering = page.split("### Answering", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in answering.splitlines() if line.startswith("| [")]
    assert rows[0].startswith("| [The church's agent](providers/agent.md) (the default)")
    assert rows[1].startswith("| [Google Gemini](providers/gemini.md) |")
    assert "The kit uses [the church's agent](providers/agent.md) unless the church chooses another" in answering
