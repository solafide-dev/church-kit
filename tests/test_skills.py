"""The skills, and the map to them: what an agent has in front of it before it opens anything."""

import os
import re

import pytest

from conftest import git, needs_git
from kit import KIT, reference, update
from test_updating import apart, release  # noqa: F401  (apart is a fixture)

SKILLS = KIT / ".agents" / "skills"
PAGES = sorted(SKILLS.glob("*/SKILL.md"))
PATH = re.compile(r"`((?:docs|tools|flows|agent)/[\w./-]+\.(?:md|toml))`(?:, \"([^\"]+)\")?")


def test_each_skill_is_as_the_format_asks():
    for page in PAGES:
        about = reference.skill_about(page)
        assert about["name"] == page.parent.name and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", about["name"]) and len(about["name"]) <= 64
        assert about["description"].startswith("Use ") and len(about["description"]) <= 1024, page
        assert len(page.read_text(encoding="utf-8").splitlines()) < 500


def test_the_map_names_every_skill_once_and_no_other():
    rows = re.findall(r"^\| .+ \| `([a-z-]+)` \|$", (KIT / "AGENTS.md").read_text(encoding="utf-8"), re.M)
    assert sorted(rows) == [page.parent.name for page in PAGES]


def test_every_page_and_heading_a_skill_names_is_there():
    wrong = []
    for page in [KIT / "AGENTS.md", *SKILLS.rglob("*.md")]:
        text = page.read_text(encoding="utf-8")
        for path, heading in PATH.findall(text):
            if path.startswith("agent/") and path != "agent/README.md" or "NAME" in path or "FLOW" in path:
                continue  # the church's own
            if not (KIT / path).exists():
                wrong.append(f"{page.relative_to(KIT)}: {path}")
            elif heading and not re.search(rf"^#+ {re.escape(heading)}$", (KIT / path).read_text(encoding="utf-8"), re.M):
                wrong.append(f"{page.relative_to(KIT)}: {path} has no heading {heading!r}")
        for name in re.findall(r"`(church-[a-z-]+)`", text):
            if not (SKILLS / name).is_dir():
                wrong.append(f"{page.relative_to(KIT)}: no skill {name}")
    assert wrong == []


def test_the_other_agents_folders_lead_to_the_same_skills():
    kept = {line.split("\t")[1]: line.split(" ")[0] for line in git(KIT, "ls-files", "-s", ".claude", ".grok").splitlines()}
    assert kept == {".claude/skills": "120000", ".grok/skills": "120000"}  # as git keeps them, whatever this machine makes of a link


@needs_git
@pytest.mark.skipif(os.name == "nt", reason="making a link takes a right that Windows does not give everybody")
def test_a_link_comes_by_an_update_and_goes_on_by_the_token_as_a_link(apart, capsys):  # noqa: F811
    church, kit = apart, apart.upstream
    (kit / ".agents/skills/church-x").mkdir(parents=True)
    (kit / ".agents/skills/church-x/SKILL.md").write_text("x\n")
    (kit / ".claude").mkdir()
    (kit / ".claude/skills").symlink_to("../.agents/skills")
    release(kit, "1.4.0")
    church.write("custom/skills/ours/SKILL.md", "ours\n")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "Ours")
    code, said = church.kit("update", capsys=capsys)
    assert code == 0 and (church.home / ".claude/skills").is_symlink() and church.read(".claude/skills/church-x/SKILL.md") == "x\n", said
    assert church.read("custom/skills/ours/SKILL.md") == "ours\n"
    church.write("agent/kit-version", "1.4.0\n")
    church.providers.module(church.providers.get("github")).send(
        church.providers.settings_for(church.providers.get("github")), "Take it in", log=lambda *_: None)
    assert git(church.remote, "ls-tree", "main", ".claude/skills").startswith("120000 blob"), "it arrived as an ordinary file"
    assert (church.home / ".claude/skills").is_symlink() and git(church.home, "status", "--porcelain") == ""


@needs_git
@pytest.mark.skipif(os.name == "nt", reason="making a link takes a right that Windows does not give everybody")
def test_a_church_with_skills_where_the_link_would_stand_keeps_them(apart, capsys):  # noqa: F811
    church, kit = apart, apart.upstream
    church.write(".claude/skills/theirs/SKILL.md", "theirs\n")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-qm", "Theirs")
    (kit / ".claude").mkdir()
    (kit / ".claude/skills").symlink_to("../.agents/skills")
    release(kit, "1.4.0")
    code, said = church.kit("update", capsys=capsys)
    assert church.read(".claude/skills/theirs/SKILL.md") == "theirs\n", said
    assert code == 0 and "1.4.0" in said, said


def test_the_skills_are_the_kits_and_a_churchs_own_are_the_churchs():
    assert update.whose(".agents/skills/church-people/SKILL.md") == "kit" and update.of_the_kit(".agents/skills/church-people/SKILL.md")
    assert update.whose("custom/skills/ours/SKILL.md") == "church"
