"""An order of service holds people's names. Where the church keeps them on its machine only,
nothing of one leaves work/ but the title, passage and speaker of the one sermon taken from it."""

import json
import re
import subprocess

import pytest

from conftest import REPO, SEGMENTS, steps
from test_build import SITE

DAY = "2026-12-27"
SUNDAY = '''title = "Sunday"
ask = ["title"]
[steps.plan]
tool = "plan"
[steps.details]
tool = "details-from-service"
[steps.slide]
tool = "slide-plain"
[steps.approve]
pause = "The pastor looks."
after = ["slide"]
[steps.send]
tool = "save"
after = ["approve"]
'''
SERVICE = '''title = "Service"
on = "service"
ask = ["lines"]
[steps.check]
tool = "custom-look"
[steps.look]
pause = "Someone looks."
after = ["check"]
'''


def planted(schema: dict, name: str, made: list):
    """A value for a piece's shape with a name nobody else has in every field that takes words."""
    if "anyOf" in schema and "type" not in schema:
        return planted(schema["anyOf"][-1], name, made)
    if "enum" in schema:
        return schema["enum"][0]
    if schema.get("type") == "object" or "properties" in schema:
        return {k: planted(s, f"{name} {k}", made) for k, s in schema.get("properties", {}).items()}
    if schema.get("type") == "array":
        return [planted(schema["items"], name, made)]
    if "0-9" in schema.get("pattern", ""):
        return "1"
    if schema.get("type") == "string":
        made.append(f"Quillfern{len(made)}x")
        return made[-1]
    return {"integer": 1, "number": 1.0, "boolean": True}.get(schema.get("type"), 1)


@pytest.fixture
def home(church, tmp_path, capsys):
    git = lambda *a, cwd=church.home: subprocess.run(["git", *map(str, a)], cwd=cwd, capture_output=True, text=True, check=True).stdout
    church.write("config/data.toml", '[kept]\nservice = "machine"\n')
    church.bare = tmp_path / "bare.git"
    git("init", "-q", "--bare", "-b", "main", church.bare, cwd=tmp_path)
    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.org")
    git("config", "user.name", "T")
    church.git = git
    church.write(".gitignore", (REPO / ".gitignore").read_text(encoding="utf-8"))
    church.write("config/make-website.toml", SITE)
    church.write("config/github.toml", 'way = "git-push"\n')
    church.write("custom/tasks/look.json", json.dumps({"title": "L", "about": "L.", "scope": "service", "needs": ["lines"]}))
    church.own_tool("look", 'task = "custom-look"\nkind = "program"\ntitle = "L"\nabout = "L."\n',
                    "def run(job):\n    job.tell('The words of ' + json(job) + ' are missing')\n    return {}\n"
                    "def json(job):\n    return job.needs['lines'][0]['led_by']\n")
    church.flow("sunday", SUNDAY)
    church.flow("service", SERVICE)
    git("add", "-A")
    git("commit", "-qm", "x")
    git("remote", "add", "origin", church.bare)
    git("push", "-qu", "origin", "main")
    return church


def test_a_name_in_a_service_reaches_nothing_but_its_own_sermon(home, capsys):
    pieces, made = home.contracts.pieces(), []
    fields = {p: pieces[p] for p in home.contracts.types()["service"].pieces}
    ours = {"label": "Sermon", "kind": "sermon", "title": "Grace Upon Grace", "passage": "John 1:16", "led_by": "Our Preacher"}

    def service(name, sermon):
        """One service, with a name in every field that a person or a planner can fill."""
        rest = {p: planted(piece.schema, p, made) for p, piece in fields.items()
                if p not in ("date", "name", "time", "lines") and piece.kept not in ("work", "file", "derived")}
        line = {k: v for k, v in planted(pieces["lines"].schema, "line", made)[0].items() if k != "kind"}
        line["passage"] = "Nahum 1:7"
        line["song"]["order"] = [line["song"]["verses"][0]["name"]]
        lines = [line, sermon]
        given = {"date": DAY, "name": name, "lines": lines, **rest}
        good = {p: v for p, v in given.items() if not home.contracts.validate(p, v)}
        assert "lines" in good, home.contracts.validate("lines", lines)
        return home.runner.take_things(home.flows.get("service"), [{"pieces": good}])["records"][0]

    service("Morning worship", ours)
    other = {**ours, "title": "Quillfern-other-title", "led_by": "Quillfern-other-preacher", "passage": "Nahum 1:7",
             "notes": "Quillfern-other-notes"}
    held = service("Farewell of Quillfern-in-the-name", {k: v for k, v in other.items() if k in pieces["lines"].schema["items"]["properties"]})
    assert len(made) > 10 and "Quillfern" in json.dumps(held)

    printed = []

    def kit(*args):
        code, said = home.kit(*args, capsys=capsys)
        printed.append(said + home.err)
        return code, said

    kit("start", "sunday", "--date", DAY)
    sermon = lambda: home.records.every()[0]["id"]
    kit("go", "--flow", "sunday")
    said = kit("next", sermon())[1]
    assert "have different sermons" in said and "Quillfern" not in said, said  # which they are is said as the step is done, and not kept
    assert "Farewell of Quillfern-in-the-name" in "".join(printed)
    kit("show", sermon()), kit("do", sermon(), "details"), kit("map", sermon())
    home.kit("go", "--flow", "service", capsys=capsys)  # it says who is on the service, on this machine only
    assert "Quillfern" in home.kit("next", "--flow", "service", capsys=capsys)[1]
    assert home.kit("flows", "write", capsys=capsys)[0] == 0

    def pushed():
        everything = home.git("log", "--all", "-p", "--format=%B", cwd=home.bare) + home.git("ls-tree", "-r", "--name-only", "main", cwd=home.bare)
        assert not (found := re.findall(r".*(?:Quillfern|Nahum).*", everything)), found[:3]
        assert "work/" not in home.git("ls-tree", "-r", "--name-only", "main", cwd=home.bare)
        return everything

    code, said = kit("save", "The week")
    assert code == 0, said
    assert DAY in pushed()

    kit("use", "details-from-service", sermon(), "--service", "Morning worship")
    kit("go", "--flow", "sunday"), kit("next", sermon()), kit("show", sermon())
    assert (record := home.records.read(sermon()))["speaker"] == "Our Preacher" and "service" in json.dumps(steps(record)["details"])
    record = home.records.read(sermon())
    home.records.put(record, "transcript", {"model": "test", "duration": 204.0, "segments": SEGMENTS}, by="tool", tool="transcribe")
    home.records.save(record)
    code, said = kit("pass", sermon(), "approve", "--by", "the pastor")
    assert code == 0, said
    code, said = kit("go", "--flow", "sunday")
    assert code == 0, said
    assert "Our Preacher" in pushed()

    # What the kit says of the sermon names the services it may be from, and no one in them.
    for said in printed:
        assert not re.search("Quillfern|Nahum", said.replace("Farewell of Quillfern-in-the-name", "")), said

    code, said = home.kit("make", "website", "--quick", capsys=capsys)
    assert code == 0, said + home.err
    built = [p for p in (home.home / "dist").rglob("*") if p.is_file()]
    assert any(b"Our Preacher" in p.read_bytes() for p in built)
    assert not [p for p in built if b"Quillfern" in p.read_bytes() or "quillfern" in p.as_posix().lower()]


def test_the_sermon_is_still_followed_when_its_line_changes(home, capsys):
    """The service is known again though its name is not written down."""
    line = lambda title: {"label": "Sermon", "kind": "sermon", "title": title, "passage": "John 1:16", "led_by": "Our Preacher"}
    put = lambda title: home.runner.take_things(home.flows.get("service"), [{"pieces": {"date": DAY, "name": "Morning", "lines": [line(title)]}}])
    put("Grace")
    home.kit("start", "sunday", "--date", DAY, capsys=capsys)
    home.kit("go", "--flow", "sunday", capsys=capsys)
    sermon = home.records.every()[0]["id"]
    assert "morning" not in home.records.path_for(sermon).read_text().lower()
    put("Grace and Truth")
    home.kit("go", "--flow", "sunday", capsys=capsys)
    assert home.records.read(sermon)["title"] == "Grace and Truth"
