"""What a church makes for itself, in custom/: pieces of sermon data, tasks, tools, checks
each called with "custom-" in front; and the three ways it shapes what an
agent is asked."""

import json

from conftest import gave

QUESTIONS = {"title": "Questions", "about": "Questions for small groups to talk over.",
             "schema": {"type": "array", "items": {"type": "string"}, "minItems": 1}}
WRITE = {"title": "Write the questions", "about": "Write questions for small groups from the sermon.",
         "needs": ["title"], "gives": ["custom-questions"]}
ASK = '''task = "custom-write-questions"
kind = "program"
title = "Stock questions"
about = "Gives the same two questions for every sermon."
'''
ASK_CODE = '''
def run(job):
    return {"custom-questions": ["What did you hear?", "What will you do?"]}
'''
SITE = 'title = "Grace Chapel Sermons"\nurl = "https://sermons.example.org"\n'
PLACES = {"podcast": {"id": "abc", "url": "https://example.org/a", "audio": "https://example.org/a.mp3"}}


def make(church):
    church.write("custom/pieces/questions.json", json.dumps(QUESTIONS))
    church.write("custom/tasks/write-questions.json", json.dumps(WRITE))
    church.own_tool("ask", ASK, ASK_CODE)


def test_a_church_makes_a_piece_a_task_and_a_tool_of_its_own(church, capsys):
    make(church)
    assert church.contracts.problems() == []
    assert church.contracts.pieces()["custom-questions"].kept == "record"
    assert church.contracts.tasks()["custom-write-questions"].gives == ("custom-questions",)
    assert church.tools.get("custom-ask").contract.name == "custom-write-questions"
    record = church.sermon()
    code, said = church.kit("use", "custom-ask", record["id"], capsys=capsys)
    assert code == 0, said
    saved = church.records.read(record["id"])
    assert saved["custom-questions"] == ["What did you hear?", "What will you do?"]
    assert gave(saved, "custom-questions")["tool"] == "custom-ask"
    assert church.check.check().errors == []
    for command, name in (("pieces", "custom-questions"), ("tasks", "custom-write-questions"), ("tools", "custom-ask")):
        assert name in church.kit(command, capsys=capsys)[1]


def test_a_churchs_piece_is_held_to_its_shape(church, capsys):
    make(church)
    record = church.sermon()
    code, said = church.kit("set", record["id"], "custom-questions", '["One?", 2]', capsys=capsys)
    assert code != 0 and "custom-questions" in said
    record["custom-questions"] = "not a list"
    church.records.save(record)
    assert any("custom-questions" in line for line in church.check.check().errors)


def test_a_broken_piece_or_task_is_said_plainly(church):
    church.write("custom/pieces/questions.json", json.dumps({**QUESTIONS, "name": "custom-questions"}))
    church.write("custom/pieces/notes.json", json.dumps({"title": "Notes", "about": "Notes.", "colour": "red"}))
    church.write("custom/tasks/write-questions.json", json.dumps({**WRITE, "gives": ["no-such-piece"]}))
    problems = "\n".join(church.contracts.problems())
    assert "custom/pieces/questions.json: 'name' should be 'questions'" in problems
    assert "custom/pieces/notes.json" in problems and "'colour'" in problems
    assert "custom/tasks/write-questions.json" in problems and "no-such-piece" in problems


def test_a_tool_left_in_the_kits_folder_is_an_error(church):
    church.write("tools/my-slide/tool.toml", 'name = "my-slide"\n')
    errors = "\n".join(church.check.check().errors)
    assert "tools/my-slide: did not come with the kit" in errors and "custom-my-slide" in errors and "churchkit migrate" in errors


def test_migrate_moves_a_churchs_tools_into_custom(church, capsys):
    from test_runner import SLIDE, SLIDE_CODE

    church.write("tools/my-slide/tool.toml", 'name = "my-slide"\n' + SLIDE)
    church.write("tools/my-slide/tool.py", SLIDE_CODE)
    church.write("tools/mover/move.py", "print('moved')\n")  # code with no tool.toml yet
    church.write("tools/sermon-index/.venv/pyvenv.cfg", "home = somewhere\n")  # left behind by the earlier layout
    church.write("config/make-website.toml", 'title = "Grace Chapel Sermons"\nurl = "https://sermons.example.org"\n')
    church.write("config/my-slide.toml", 'host = "https://pictures.example.org"\n')
    church.write("resources/my-slide/logo.txt", "A logo.\n")
    church.write("flows/week.toml", 'title = "Week"\nexpects = ["title", "transcript"]\n\n[steps.slide]\ntool = "my-slide"\n\n[steps.subtitles]\ntool = "make-subtitles"\n')
    record = church.sermon(flow="week")
    church.records.put(record, "picture", {"url": "https://pictures.example.org/a.jpg"}, by="tool", tool="my-slide")
    church.records.save(record)

    code, said = church.kit("migrate", "--dry-run", capsys=capsys)
    assert code == 0 and "would: move tools/my-slide/" in said and (church.home / "tools" / "my-slide").exists()
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and "custom-my-slide" in said and "tools/mover/ has no tool.toml" in said
    home = church.home
    assert (home / "custom/tools/my-slide/tool.py").exists() and (home / "custom/tools/mover/move.py").exists()
    assert not (home / "tools/my-slide").exists() and not (home / "tools/mover").exists()
    assert (home / "config/custom-my-slide.toml").exists() and not (home / "config/my-slide.toml").exists()
    assert (home / "config/make-website.toml").exists() and not (home / "custom/tools/sermon-index").exists()  # the website is not the church's tool
    assert (home / "resources/custom-my-slide/logo.txt").exists()
    flow = (home / "flows/week.toml").read_text(encoding="utf-8")
    assert 'tool = "custom-my-slide"' in flow and 'tool = "make-subtitles"' in flow
    assert gave(church.records.read(record["id"]), "picture")["tool"] == "custom-my-slide"
    import conftest

    conftest._forget_the_kit()
    assert church.tools.settings_for(church.tools.get("custom-my-slide"))["host"] == "https://pictures.example.org"
    assert church.check.check().errors == []
    assert "Nothing to move" in church.kit("migrate", capsys=capsys)[1]


# Checks -------------------------------------------------------------------------------


def test_a_church_adds_a_check_of_its_own(church, capsys):
    church.write("custom/checks/has-passage.toml", 'title = "Every sermon has a passage"\nlevel = "error"\nsermons = "all"\nneeds = ["passage"]\n')
    church.write("custom/checks/short-title.toml", 'title = "Titles fit on a slide"\nlevel = "warning"\nsermons = "all"\n\n[shape.title]\nmaxLength = 10\n')
    church.write("custom/checks/named.toml", 'title = "The speaker is named in full"\nsermons = "all"\nsince = "2026-01-01"\n')
    church.write("custom/checks/named.py", 'def check(record):\n    return [] if " " in record.get("speaker", "") else ["the speaker is not named in full"]\n')
    church.sermon()
    church.sermon("2025-03-08-older", date="2025-03-08", speaker="Smith")  # before the day the last check begins
    report = church.check.check()
    errors, warnings = "\n".join(report.errors), "\n".join(report.warnings)
    assert "2026-03-08-the-good-shepherd.json: has no passage (custom-has-passage: Every sermon has a passage)" in errors
    assert "2026-03-08-the-good-shepherd.json: the speaker is not named in full (custom-named" in errors
    assert "2025-03-08-older.json: the speaker" not in errors
    assert "custom-short-title" in warnings and "custom-short-title" not in errors
    code, said = church.kit("checks", capsys=capsys)
    assert code == 0 and "custom-has-passage" in said and "warning" in said
    church.sermon(passage="John 10:1-18", speaker="John Smith")
    church.sermon("2025-03-08-older", date="2025-03-08", speaker="Smith", passage="John 1:1")
    assert church.check.check().errors == []


def test_a_check_with_a_mistake_in_it_is_said_plainly(church):
    church.write("custom/checks/odd.toml", 'title = "Odd"\nlevel = "loud"\nneeds = ["no-such-piece"]\n')
    church.write("custom/checks/empty.toml", 'title = "Empty"\n')
    errors = "\n".join(church.check.check().errors)
    assert "custom/checks/odd.toml: 'level' is 'loud'" in errors and "no-such-piece" in errors
    assert "custom/checks/empty.toml: has no rule" in errors


# What an agent is asked ---------------------------------------------------------------


def asked(church, record) -> str:
    """The job the kit writes for the agent tool write-posts."""
    import conftest

    conftest._forget_the_kit()  # each run of the kit reads the church's files afresh
    runner, tools = church.runner, church.tools
    tool = tools.get("write-posts")
    job = runner.Job(tool=tool, record=record, settings=tools.settings_for(tool), church=church.settings.settings())
    return runner.prepare(job)["instructions"]


def test_a_church_shapes_what_an_agent_is_asked_three_ways(church, capsys):
    record = church.sermon(transcript=True, summary="Jesus knows his sheep.")
    plain = asked(church, record)
    assert "For this church" not in plain
    # 1. A setting that fills a blank in the tool's prompt.
    assert "per_place" in church.tools.blanks(church.tools.get("write-posts"))
    # 2. More, added after the tool's prompt.
    church.write("config/write-posts.toml", 'instructions = "Never use an exclamation mark."\n')
    added = asked(church, record)
    assert added.startswith(plain.rstrip()) and added.rstrip().endswith("### For this church\n\nNever use an exclamation mark.")
    # 3. A whole prompt of the church's own, in place of the tool's.
    church.write("config/write-posts.prompt.md", "Write one line for $church. Nothing else.\n")
    own = asked(church, record)
    assert own.startswith("Write one line for Grace Chapel.") and "Never use an exclamation mark." in own
    code, said = church.kit("tool", "write-posts", "--prompt", capsys=capsys)
    assert code == 0 and "Write one line for $church." in said and "Never use an exclamation mark." in said
    code, said = church.kit("tool", "write-posts", capsys=capsys)
    assert "config/write-posts.prompt.md" in said
    assert church.check.check().errors == []
    church.write("config/transcribe.prompt.md", "Listen well.\n")  # a tool no agent does
    assert any("config/transcribe.prompt.md" in line for line in church.check.check().errors)


# Products -----------------------------------------------------------------------------

LIST = '''name = "make-list"
task = "custom-list"
kind = "program"
title = "A plain list"
about = "Every sermon's title in a text file."
reads = ["title", "date"]

[settings.heading]
about = "The first line of the list."
default = "Sermons"
'''
LIST_CODE = '''
from kit import records

def run_all(job):
    job.out.mkdir(parents=True, exist_ok=True)
    lines = [job.settings["heading"], *(r["title"] for r in records.every() if records.is_public(r))]
    (job.out / "list.txt").write_text("\\n".join(lines), encoding="utf-8")
    return {}
'''


def test_a_block_shows_a_churchs_piece_on_the_sermons_page(church, capsys):
    make(church)
    church.write("config/make-website.toml", SITE + '\n[[blocks]]\ntitle = "For small groups"\npiece = "custom-questions"\nafter = "summary"\n\n'
                 '[[blocks]]\ntitle = "The handout"\npiece = "custom-handout"\n')
    church.write("custom/pieces/handout.json", json.dumps({"title": "Handout", "about": "The printed handout.", "schema": {
        "type": "object", "required": ["url"], "properties": {"url": {"type": "string"}, "label": {"type": "string"}}}}))
    church.sermon(places=PLACES, summary="Jesus knows his sheep.", **{"custom-questions": ["What did you hear?"],
                  "custom-handout": {"url": "https://example.org/handout.pdf", "label": "This week's handout"}})
    church.sermon("2026-03-15-the-vine", places=PLACES)  # has neither piece
    code, said = church.kit("make", "website", "--quick", capsys=capsys)
    assert code == 0, said
    page = (church.home / "dist/sermon/2026-03-08-the-good-shepherd/index.html").read_text(encoding="utf-8")
    assert "For small groups" in page and "<li>What did you hear?</li>" in page
    assert 'href="https://example.org/handout.pdf"' in page and "This week&#39;s handout" in page
    other = (church.home / "dist/sermon/2026-03-15-the-vine/index.html").read_text(encoding="utf-8")
    assert "For small groups" not in other and "The handout" not in other
    import conftest

    conftest._forget_the_kit()
    church.write("config/make-website.toml", SITE + '\n[[blocks]]\ntitle = "Odd"\npiece = "no-such-piece"\n')
    code, said = church.kit("make", "website", "--quick", capsys=capsys)
    assert code != 0 and "no-such-piece" in said


def test_a_church_makes_something_of_its_own_from_the_data(church, capsys):
    church.write("custom/tasks/list.json", '{"name": "list", "title": "List", "about": "A list.", "scope": "collection"}')
    church.write("custom/tools/make-list/tool.toml", LIST)
    church.write("custom/tools/make-list/tool.py", LIST_CODE)
    church.write("config/custom-make-list.toml", 'heading = "Preached here"\n')
    church.sermon(places=PLACES)
    code, said = church.kit("make", capsys=capsys)
    assert code == 0 and "website" in said and "custom-list" in said
    assert church.check.check().errors == []
    code, said = church.kit("make", "list", capsys=capsys)
    assert code == 0, said
    assert (church.home / "dist/list.txt").read_text(encoding="utf-8") == "Preached here\nThe Good Shepherd"
    assert "flow" not in church.records.read("2026-03-08-the-good-shepherd")
    code, said = church.kit("make", "cake", capsys=capsys)
    assert code != 0 and "no tool that makes 'cake'" in said and "website" in said
    # Where a church still has the folder this used to live in, it is told what became of it.
    church.write("custom/products/list/product.toml", "title = 'x'\n")
    assert any("custom/products" in e and "custom/tools/" in e for e in church.check.check().errors)



# The kit's own checks ----------------------------------------------------------------


def test_a_check_that_comes_with_the_kit_is_off_until_the_church_turns_it_on(church, capsys):
    import conftest

    def say(text):  # each run of the kit reads the church's files afresh
        church.write("config/posted-everywhere.toml", text)
        conftest._forget_the_kit()

    church.sermon(speaker="John Smith", places={"youtube": {"url": "https://youtu.be/abc"}})
    assert church.check.check().warnings == []
    assert "posted-everywhere            off" in church.kit("checks", capsys=capsys)[1]

    say("on = true\n")
    assert any("checks/posted-everywhere.toml: is on, but config/posted-everywhere.toml does not say where" in e for e in church.check.check().errors)

    say('on = true\nsermons = "all"\nplaces = ["youtube", "podcast"]\n')
    report = church.check.check()
    said = "\n".join(report.warnings)
    assert report.errors == []
    assert "the-good-shepherd.json: has no passage (posted-everywhere:" in said
    assert "the-good-shepherd.json: is not posted to podcast (posted-everywhere:" in said
    assert "not posted to youtube" not in said and "has no speaker" not in said
    assert "posted-everywhere            warning" in church.kit("checks", capsys=capsys)[1]

    # The church may make it stop the website, and begin it on a day.
    say('on = true\nsermons = "all"\nlevel = "error"\nsince = "2026-06-01"\nplaces = ["youtube", "podcast"]\n')
    assert church.check.check().errors == [] and church.check.check().warnings == []
    church.sermon("2026-06-07-later", date="2026-06-07", speaker="John Smith", passage="John 1:1", places={"youtube": {"url": "https://youtu.be/def"}, "podcast": {"id": "ep-1"}})
    assert church.check.check().errors == []
    church.sermon("2026-06-14-half", date="2026-06-14", speaker="John Smith", passage="John 1:2", places={"youtube": {"url": "https://youtu.be/ghi"}})
    assert any("2026-06-14-half.json: is not posted to podcast" in e for e in church.check.check().errors)

    say('on = true\nplaces = ["youtube"]\nshape = 1\n')
    assert any("config/posted-everywhere.toml has 'shape'" in e for e in church.check.check().errors)


def test_a_check_of_the_church_s_own_can_name_places(church):
    church.write("custom/checks/on-youtube.toml", 'title = "On YouTube"\nsermons = "all"\nplaces = ["youtube"]\n')
    church.sermon()
    assert any("is not posted to youtube (custom-on-youtube" in e for e in church.check.check().errors)


def test_the_kits_own_pages_say_nothing_of_the_churchs_tools(church):
    """`churchkit reference` in a church writes docs/ again, and an update would then meet a change there."""
    before = {p: t for p, t in church.reference.pages().items() if "docs" in p.parts}
    church.own_tool("slide-by-book", 'task = "make-a-slide"\nkind = "program"\ntitle = "T"\nabout = "A"\n', "def run(job):\n    return {}\n")
    assert {p: t for p, t in church.reference.pages().items() if "docs" in p.parts} == before
