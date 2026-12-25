"""What was made from an order of service and approved: a yes is for what was seen. One rule for
every tool (`flows.made`), tried here with the slides alone and with a church's own tools."""

import json
import time

import pytest

SERVICE = "service/2099-01-04-morning"
SONG = '[{"id": "v1", "kind": "verse", "lines": ["Cleft for me"]}]'
FLOW = '''title = "S"
on = "service"
[steps.read]
tool = "service-from-a-person"
[steps.make]
tool = "%s"
after = ["read"]
[steps.approve]
pause = "Is it right?"
after = ["make"]
'''
HANDOUT = {"title": "Make a handout", "about": "A sheet for the children.", "scope": "service", "needs": ["name", "lines"], "gives": ["custom-handout"], "shows": ["name", "lines"]}
TOOL = 'task = "custom-%s"\nkind = "program"\ntitle = "H"\nabout = "H."\n[settings.words]\nabout = "Words over it."\ndefault = "For children"\n'
CODE = '''from kit import library, records, services
def run(job):
    held = services.whole(job.needs, services.library_for(job.needs))
    sung = [l for line in held["lines"] for part, _ in (line.get("sings") or {}).get("parts", []) for l in part["lines"]]
    target = job.folder / "handout.txt"
    target.write_text("\\n".join([job.settings["words"], job.church["church"]["name"], held["name"], *(l["label"] for l in held["lines"]), *sung]), encoding="utf-8")
    return %s
'''


def slides(church) -> str:
    pytest.importorskip("pptx")
    pytest.importorskip("reportlab")
    from pptx import Presentation

    deck = Presentation(str(next((church.home / "work/service").rglob("*.pptx"))))
    return "\n".join(slide.notes_slide.notes_text_frame.text for slide in deck.slides)  # each slide is a picture, with its words in its notes


def handout(church) -> str:
    return next((church.home / "work/service").rglob("handout.txt")).read_text(encoding="utf-8")


WAYS = {"the slides": ("make-presentation", slides), "a church's own tool": ("custom-handout", handout), "one that hands nothing back": ("custom-quiet", handout)}


@pytest.fixture(params=WAYS)
def made(request, church, capsys):
    """A service from which one thing was made, by one tool and no bulletin, waiting for a yes."""
    tool, church.read_it = WAYS[request.param]
    church.write("custom/pieces/handout.json", json.dumps({"title": "Handout", "about": "The sheet.", "on": "service", "schema": {"type": "object"}}))
    church.write("custom/tasks/handout.json", json.dumps(HANDOUT))
    church.write("custom/tasks/quiet.json", json.dumps({**HANDOUT, "gives": []}))
    church.own_tool("handout", TOOL % "handout", CODE % '{"custom-handout": {"file": str(target)}}')
    church.own_tool("quiet", TOOL % "quiet", CODE % "{}")
    song = church.records.new("song", "rock")
    song.update({"title": "Rock of Ages", "copyright": "Public domain", "parts": [{"id": "v1", "kind": "verse", "lines": ["Rock of ages"]}]})
    church.records.save(song)
    flow = church.flow("service", FLOW % tool)
    assert church.contracts.problems() == [] and church.flows.problems(flow) == []
    lines = [{"label": "Welcome"}, {"label": "Hymn", "kind": "song", "title": "Rock of Ages", "song": "rock"}]
    church.runner.take_things(flow, [{"pieces": {"date": "2099-01-04", "name": "Morning", "lines": lines}}], church.tools.get("service-from-a-person"), flow.steps["read"])
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and "ready   approve" in church.kit("next", capsys=capsys)[1], said
    assert "Rock of ages" in church.read_it(church)

    def yes():
        said = church.kit("pass", SERVICE, "approve", "--by", "the elder", capsys=capsys)
        time.sleep(1.1)  # what is made after a yes is told by its time, in seconds
        return said

    church.yes = yes
    church.settings_of = f"config/{tool}.toml"
    return church


LINE = json.dumps([{"label": "Baptism"}, {"label": "Hymn", "kind": "song", "title": "Rock of Ages", "song": "rock"}])
CHANGES = {
    "a song's words": (lambda c, k: k("set", "song/rock", "parts", SONG), "Cleft for me"),
    "a line": (lambda c, k: k("set", SERVICE, "lines", LINE), "Baptism"),
    "the church's name": (lambda c, k: c.write("church.toml", c.read("church.toml").replace("Grace Chapel", "Hope Chapel")), "Hope Chapel"),
}


@pytest.mark.parametrize("finished", [True, False], ids=["finished", "a step still open"])
@pytest.mark.parametrize("what", CHANGES)
def test_what_was_approved_is_made_again_and_asked_about_again(made, what, finished, capsys):
    if not finished:
        made.flow("service", made.read("flows/service.toml") + '[steps.shown]\npause = "Shown?"\nafter = ["approve"]\n')
    assert made.yes()[0] == 0 and "approve" not in made.kit("next", capsys=capsys)[1]
    change, wanted = CHANGES[what]
    said = change(made, lambda *a: made.kit(*a, capsys=capsys)[1])
    if what == "a song's words":
        assert f"{SERVICE}: something was made from it with what this said before" in said, said
    if what == "a line" and finished:
        assert "makes it again, and the yes is asked for again" in said and "nothing is done again by itself" not in said, said
    code, said = made.kit("go", capsys=capsys)
    assert code == 0 and wanted in made.read_it(made), said
    assert "ready   approve" in made.kit("next", capsys=capsys)[1]
    assert made.yes()[0] == 0 and "approve" not in made.kit("next", capsys=capsys)[1]


def test_on_another_machine_too(made, capsys):
    import shutil

    made.yes()
    shutil.rmtree(made.home / "work/service")
    made.kit("set", "song/rock", "parts", SONG, capsys=capsys)
    assert "changed since it was approved. What shows it is made again, and asked about again." in made.kit("go", capsys=capsys)[1]
    assert "Cleft for me" in made.read_it(made) and "ready   approve" in made.kit("next", capsys=capsys)[1]


@pytest.mark.parametrize("finished", [True, False], ids=["finished", "a step still open"])
def test_after_the_day_nothing_is_made_again_and_that_is_said(made, finished, capsys, monkeypatch):
    if not finished:
        made.flow("service", made.read("flows/service.toml") + '[steps.shown]\npause = "Shown?"\nafter = ["approve"]\n')
    made.yes()
    before = made.read_it(made)
    monkeypatch.setattr(made.flows, "to_come", lambda record: False)
    said = made.kit("set", SERVICE, "lines", LINE, capsys=capsys)[1]
    assert f"The day is over, so nothing is made again by itself. To make it again: uv run kit do {SERVICE} make --again" in said, said
    made.kit("set", "song/rock", "parts", SONG, capsys=capsys)
    made.kit("go", capsys=capsys)
    assert made.read_it(made) == before and "ready   approve" not in made.kit("next", capsys=capsys)[1]
    assert "The day is over" in made.kit("next", SERVICE, capsys=capsys)[1]


def test_a_tools_own_settings_files_and_code_count_and_a_stray_file_does_not(made, capsys):
    if "custom" not in made.settings_of:
        made.write(made.settings_of, 'font = "Georgia"\n')
    else:
        made.write(made.settings_of, 'words = "For the young"\n')
        made.yes()
        made.kit("go", capsys=capsys)
    made.kit("go", capsys=capsys)
    made.kit("next", capsys=capsys)
    assert made.yes()[0] == 0
    made.write("resources/README.md", "x")
    made.write("branding/other.svg", "<svg/>")
    assert "Nothing is waiting" in made.kit("next", capsys=capsys)[1]
    folder = "resources/" + made.settings_of.removeprefix("config/").removesuffix(".toml")
    made.write(f"{folder}/picture.txt", "new")
    assert "the settings or the look of it changed since it was approved" in made.kit("next", capsys=capsys)[1]


def test_a_persons_own_is_never_made_again_nor_taken_up_for_ever(church, capsys, tmp_path):
    pytest.importorskip("pptx")
    flow = church.flow("service", FLOW % "make-presentation")
    church.runner.take_things(flow, [{"pieces": {"date": "2099-01-04", "name": "Morning", "lines": [{"label": "Welcome"}]}}], church.tools.get("service-from-a-person"), flow.steps["read"])
    church.kit("go", capsys=capsys)
    (tmp_path / "ours.pptx").write_bytes(b"ours")
    church.kit("set", SERVICE, "presentation", str(tmp_path / "ours.pptx"), capsys=capsys)
    church.kit("next", capsys=capsys)
    assert church.kit("pass", SERVICE, "approve", "--by", "the elder", capsys=capsys)[0] == 0
    files = lambda: {p.name: (p.read_bytes() == b"ours", p.stat().st_mtime_ns) for p in (church.home / "work/service").rglob("*.pptx")}
    before = files()
    assert any(ours for ours, _ in before.values())
    church.kit("set", SERVICE, "theme", "Light", capsys=capsys)
    said = church.kit("go", capsys=capsys)[1]  # the yes was for another theme, but nothing of theirs is made over
    assert "It is asked about again." in said and "made again" not in said, said
    assert files() == before  # neither theirs nor the tool's was written again
    church.kit("next", capsys=capsys)
    assert church.kit("pass", SERVICE, "approve", "--by", "the elder", capsys=capsys)[0] == 0
    lines = len(church.records.every(on="service")[0]["history"])
    for _ in range(3):
        assert "again" not in church.kit("go", capsys=capsys)[1]
    assert len(church.records.every(on="service")[0]["history"]) == lines


@pytest.mark.parametrize("finished", [True, False], ids=["finished", "a step still open"])
def test_what_was_sent_is_sent_again_once_the_new_one_has_its_yes(church, capsys, tmp_path, finished):
    """The office prints what is in its folder: after a second yes, that is the new one."""
    pytest.importorskip("pptx")
    office = tmp_path / "office"
    office.mkdir()
    church.write("config/folder.toml", f'path = "{office.as_posix()}"\n')
    after = '[steps.shown]\npause = "Shown?"\nafter = ["office"]\n' if not finished else ""
    flow = church.flow("service", FLOW % "make-presentation" + '[steps.office]\ntool = "send"\nafter = ["approve"]\nwith = { what = "presentation", to = "folder" }\n' + after)
    assert church.flows.problems(flow) == []
    church.runner.take_things(flow, [{"pieces": {"date": "2099-01-04", "name": "Morning", "lines": [{"label": "Welcome"}]}}], church.tools.get("service-from-a-person"), flow.steps["read"])

    def yes():
        church.kit("next", capsys=capsys)
        assert church.kit("pass", SERVICE, "approve", "--by", "the elder", capsys=capsys)[0] == 0
        time.sleep(1.1)
        return church.kit("go", capsys=capsys)[1]

    church.kit("go", capsys=capsys)
    yes()
    (sent,) = office.rglob("*.pptx")
    first = sent.read_bytes()
    church.kit("go", capsys=capsys)
    assert sent.read_bytes() == first
    time.sleep(1.1)
    church.kit("set", SERVICE, "lines", '[{"label": "Baptism"}]', capsys=capsys)
    church.kit("go", capsys=capsys)
    assert sent.read_bytes() == first  # nobody has said yes to the new one
    said = yes()
    assert sent.read_bytes() != first and list(office.rglob("*.pptx")) == [sent], said
    mark = sent.stat().st_mtime_ns
    church.kit("go", capsys=capsys)
    assert sent.stat().st_mtime_ns == mark  # and once is enough
