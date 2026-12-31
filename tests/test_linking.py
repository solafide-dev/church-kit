"""The kit's skills, linked where the church's agent looks for skills of its own."""

import os
from pathlib import Path

import pytest

PAGE = '---\nname: {0}\ndescription: "Use when {0} is wanted."\n---\n\n# {0}\n'


@pytest.fixture
def muse(church, capsys, monkeypatch, tmp_path):
    home = tmp_path / "home"
    (home / "workspace/custom-skills").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.delenv("CI", raising=False)
    for name in ("church-people", "church-flows"):
        church.write(f".agents/skills/{name}/SKILL.md", PAGE.format(name))
        church.write(f".agents/skills/{name}/skill.yaml", "# Written by `churchkit reference` from SKILL.md. Change that, and run it again.\n")
    church.write("AGENTS.md", "# AGENTS.md\n")
    church.mine, church.page = home / "workspace/custom-skills", home / "AGENTS.md"
    church.do = lambda *a: church.kit(*a, capsys=capsys)
    return church


def test_every_skill_gets_a_link_and_the_agents_own_page_its_line(muse):
    muse.page.write_text("My own words.\n")
    assert any("2 of 2 skills are not linked" in w for w in muse.check.check().warnings)
    code, said = muse.do("skills", "link")
    assert code == 0 and "All 2 skills are linked" in said, said
    assert (muse.mine / "church-people/SKILL.md").read_text().startswith("---") and (muse.mine / "church-people").is_symlink()
    page = muse.page.read_text()
    assert page.startswith("My own words.\n") and page.count((muse.home / "AGENTS.md").as_posix()) == 1
    assert muse.do("skills", "link")[0] == 0 and muse.page.read_text() == page  # at any time, and nothing twice
    assert not any("skills" in w for w in muse.check.check().warnings)


def test_new_ones_come_dead_ones_go_and_nothing_of_the_agents_own_is_touched(muse, tmp_path):
    muse.do("skills", "link")
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (muse.mine / "not-ours").symlink_to(elsewhere / "gone")  # dead, and somebody else's
    muse.write(".agents/skills/church-songs/SKILL.md", PAGE.format("church-songs"))
    (muse.home / ".agents/skills/church-flows/SKILL.md").unlink()
    (muse.home / ".agents/skills/church-flows/skill.yaml").unlink()
    (muse.home / ".agents/skills/church-flows").rmdir()
    (muse.mine / "own").mkdir()
    (muse.mine / "own/SKILL.md").write_text(PAGE.format("own"))
    code, said = muse.do("skills", "link")
    assert code == 0 and "linked in" in said and "church-songs" in said and "no more in the church's folder: church-flows" in said
    assert sorted(p.name for p in muse.mine.iterdir()) == ["church-people", "church-songs", "not-ours", "own"]
    assert "own: Use when own is wanted." in said and "churchkit skills aside NAME" in said
    assert "  own" not in muse.do("skills", "link")[1]  # told of once
    assert (muse.home / ".agents/skills/church-songs/skill.yaml").read_text().count("include_in_prompt: true") == 1  # made here: it gets one too


def test_where_a_program_may_not_write_the_line_is_given_and_checked_afterwards(muse, monkeypatch):
    import builtins

    kept = Path.open
    monkeypatch.setattr(Path, "open", lambda self, mode="r", *a, **k: (_ for _ in ()).throw(PermissionError(13, "Permission denied")) if self == muse.page and "a" in mode else kept(self, mode, *a, **k))
    code, said = muse.do("skills", "link")
    line = next(part for part in said.split("\n\n") if part.startswith("Before any work for Grace Chapel"))
    assert code == 1 and "Put this line in yourself" in said and not muse.page.exists()
    assert "does not say to read the church's AGENTS.md" in muse.do("skills")[1]
    muse.page.write_text(line.strip() + "\n")
    assert muse.do("skills")[0] == 0 and builtins


def test_a_skill_of_the_agents_own_is_put_aside_whole(muse):
    (muse.mine / "church-people").mkdir()
    (muse.mine / "church-people/SKILL.md").write_text("mine")
    code, said = muse.do("skills", "link")
    assert code == 1 and "is your own and has the name of a skill in the church's folder" in said and (muse.mine / "church-people/SKILL.md").read_text() == "mine"
    code, said = muse.do("skills", "aside", "church-people")
    assert code == 0 and "churchkit report gap" in said and (muse.mine / "church-people").is_symlink()
    assert (muse.mine.parent / "custom-skills-aside/church-people/SKILL.md").read_text() == "mine"
    assert muse.do("skills", "aside", "church-people")[0] == 1  # that one is the kit's
    assert muse.do("skills", "aside", "../x")[0] == 1


def test_an_agent_that_is_not_known_says_where_its_skills_are(muse, tmp_path):
    os.rmdir(muse.mine)
    code, said = muse.do("skills", "link")
    assert code == 1 and "Which agent are you?" in said and "--agent claude" in said
    code, said = muse.do("skills", "link", "--folder", tmp_path / "s", "--page", tmp_path / "me.md")
    assert code == 0 and (tmp_path / "s/church-flows").is_symlink() and "AGENTS.md" in (tmp_path / "me.md").read_text()
    assert muse.do("skills", "link")[0] == 0  # it is noted for the next time
    assert muse.do("skills", "link", "--none")[0] == 0 and muse.skills.for_check() == []


def test_a_skill_made_here_that_nobody_was_told_of_is_named_once(muse, monkeypatch):
    muse.write(".agents/skills/our-lawn/SKILL.md", PAGE.format("our-lawn"))
    assert "our-lawn" not in muse.do("next")[1]  # the church was not asked about reports
    monkeypatch.setattr(muse.reports, "answered", lambda: True)
    said = muse.do("next")[1]
    assert "'our-lawn'" in said and "--skill our-lawn" in said and "church-people" not in said
    assert "our-lawn" not in muse.do("next")[1]


def test_a_churchs_own_skill_is_listed_linked_and_named_like_the_kits(muse, monkeypatch):
    muse.do("skills", "link")
    muse.write("custom/skills/two-services/SKILL.md", PAGE.format("two-services"))
    assert "two-services (made here): Use when two-services is wanted." in muse.do("skills")[1]
    assert any("1 of 3 skills are not linked" in w for w in muse.check.check().warnings)
    code, said = muse.do("skills", "link")
    assert code == 0 and "All 3 skills are linked" in said, said
    assert (muse.mine / "two-services/SKILL.md").read_text().startswith("---") and "include_in_prompt: true" in (muse.home / "custom/skills/two-services/skill.yaml").read_text()
    assert muse.do("skills", "aside", "two-services")[0] == 1  # it is the church's, and stays
    monkeypatch.setattr(muse.reports, "answered", lambda: True)
    said = muse.do("next")[1]
    assert "'two-services' in custom/skills/" in said and "--skill two-services" in said
    # Gone from the church's folder, its link goes too.
    for name in ("SKILL.md", "skill.yaml"):
        (muse.home / "custom/skills/two-services" / name).unlink()
    assert "no more in the church's folder: two-services" in muse.do("skills", "link")[1] and not (muse.mine / "two-services").is_symlink()


def test_a_churchs_own_skill_with_a_name_of_the_kits_is_said_and_one_that_is_not_linked_is_named(muse):
    muse.do("skills", "link")
    muse.write("custom/skills/church-people/SKILL.md", PAGE.format("ours"))
    assert "Give yours another name" in muse.do("skills")[1] and Path(os.readlink(muse.mine / "church-people")).parent.parent.name == ".agents"
    muse.write("custom/skills/two-services/SKILL.md", PAGE.format("two-services"))
    assert "open those yourself: two-services" in muse.do("skills", "link", "--none")[1]


def test_an_update_links_what_it_brought(muse, monkeypatch):
    monkeypatch.setattr(muse.update, "update", lambda **_: {"merged": True, "ref": "refs/tags/v9", "version": "9", "commit": "abc", "from": "there"})
    monkeypatch.setenv("KIT_HOME", str(muse.home))
    code, said = muse.do("update")
    assert code == 0 and "All 2 skills are linked" in said and (muse.mine / "church-flows").is_symlink(), said
