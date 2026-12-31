"""kit migrate: a church in the earlier layout is brought to this one, and nothing it had
is lost. The church here is a small one written the way the earlier version wrote it."""

import json
import tomllib

import conftest

import pytest

from conftest import places, steps

OLD_CHURCH = '''# This church's settings.
schema = 1

# Who the church is.
[church]
name = "Grace Chapel"
location = "Springfield, Ohio"
timezone = "America/Chicago"

# Who runs the weekly job.
[weekly]
run_by = "actions"

[site]
title = "Grace Chapel Sermons"
url = "https://sermons.example.org"

# How the site looks.
[branding]
wordmark_bold = "Grace"
wordmark_plain = "Chapel"
templates = "tools/sermon-index/sermons/templates/"

[source]
type = "rss"
feed_url = "https://example.org/podcast/feed.xml"
listen_label = "Spotify"
listen_url = "https://open.spotify.com/show/abc"
speaker = "John Smith"

[bible]
display = "kjv"

[bible.link]
label = "ESV"
url = "https://www.esv.org/{ref}/"

[transcription]
model = "medium"
hint = "Pastor John preaches."

[summarize]
preacher = "as Pastor John"
'''
FIRST, SECOND, THIRD = "2026-03-01-the-door", "2026-03-08-the-good-shepherd", "2026-03-15-untitled"


def old_record(sermon_id: str, **more) -> dict:
    return {
        "id": sermon_id, "guid": f"guid-{sermon_id}", "title": "The Good Shepherd", "date": sermon_id[:10],
        "published": f"{sermon_id[:10]}T17:30:00+00:00", "speaker": "", "passage": "John 10", "summary": "From the feed.",
        "duration": 1800, "audio_url": f"https://example.org/{sermon_id}.mp3", "audio_bytes": 1234,
        "link": f"https://example.org/{sermon_id}", "image": "http://example.org/art.jpg", **more,
    }


@pytest.fixture
def old(church):
    """The church as the earlier version left it."""
    church.records.MARKER.unlink()
    church.write("church.toml", OLD_CHURCH)
    put = lambda where, value, **how: church.write(where, json.dumps(value, **how))  # noqa: E731
    put(f"data/sermons/{FIRST}.json", old_record(FIRST, title="The Door", speaker="James Doe", youtube_id="abc12345678",
                                                 published_to={"youtube": "https://youtu.be/abc12345678", "facebook": "https://www.facebook.com/x/videos/1"},
                                                 source_file="2026-03-01_The-Door.mp4", campus="North"))
    put(f"data/sermons/{SECOND}.json", old_record(SECOND, title="Good Shepherd (corrected)", transcript_note="The first minute is missing."))
    put(f"data/sermons/{THIRD}.json", old_record(THIRD, title="Untitled", passage="", hidden=True))
    # Transcripts as the earlier version wrote them: every number on its own line.
    segments = [[0.0, 2.5, "Good morning."], [3.0, 5.0, "Turn to John 10."]]
    for sermon_id in (FIRST, SECOND):
        put(f"data/transcripts/{sermon_id}.json", {"model": "large-v3-turbo", "duration": 1800.0, "segments": segments}, indent=2)
    put(f"data/summaries/{FIRST}.json", {"model": "gemini-4-hydrogen", "summary": "Jesus is the door.", "topics": ["Grace"],
                                         "anchor": "John 10:1-10", "title": "I Am the Door",
                                         "sections": [{"topic": "Prayer", "start": 60, "end": 300, "note": ""}, {"topic": "Grace", "start": 9, "end": 9}]})
    put(f"data/summaries/{SECOND}.json", {"model": "gemini-4-hydrogen", "summary": "Jesus is the shepherd.", "topics": ["Grace"],
                                          "anchor": "John 10:11-18", "title": "A Title The Reader Wrote", "sermon": {"start": 10, "end": 900}})
    put("data/overrides.json", {SECOND: {"title": "Good Shepherd (corrected)"}, "2020-01-01-gone": {"hidden": True}})
    # What merging the newer kit brings with it: the kit's example settings for the website.
    church.write("config/make-website.toml", 'title = "Grace Community Church Sermons"\nurl = "https://sermons.example.org"\n'
                                             'listen_url = "https://open.spotify.com/show/your-show-id"\n')
    church.write("agent/flow.md", "# How the work is done\n")
    church.write("agent/tools/post.py", "print('posted')\n")
    church.write("tools/make-website/templates/base.html", "<html></html>\n")  # a church's folder has the kit in it
    return church


def reload(church):
    """The kit read the settings before they moved; read them again."""
    church.settings.settings.cache_clear()
    church.tools.config.cache_clear()
    return church


def test_the_earlier_layout_is_refused_until_it_is_moved(old, capsys):
    code, said = old.kit("check", capsys=capsys)
    assert code == 1 and "Run `churchkit migrate`" in said


def test_a_dry_run_says_what_would_change_and_changes_nothing(old, capsys):
    before = {p: p.read_bytes() for p in old.home.rglob("*") if p.is_file()}
    code, said = old.kit("migrate", "--dry-run", capsys=capsys)
    assert code == 0
    assert "would: replace config/make-website.toml, which holds the kit's examples" in said and "would: write config/import-podcast.toml" in said
    assert "would: move 3 sermon records to the new format (2 with their summary folded in)" in said
    assert "would: rewrite 2 transcripts" in said and "Nothing was changed." in said
    assert {p: p.read_bytes() for p in old.home.rglob("*") if p.is_file()} == before


def as_if_set_up(monkeypatch):
    """What the moved church's flow needs from the machine it runs on, given, so that the
    check below sees the move and not this machine: the Whisper extra (transcribe), and a
    Gemini key (read-transcript is answered by Gemini). Neither is part of the move."""
    import importlib.util

    find_spec = importlib.util.find_spec
    monkeypatch.setattr(importlib.util, "find_spec", lambda name, *a: object() if name == "faster_whisper" else find_spec(name, *a))
    monkeypatch.setenv("GEMINI_API_KEY", "a stand-in key")


def test_a_church_is_moved(old, capsys, monkeypatch):
    as_if_set_up(monkeypatch)
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0, said
    assert "note: data/overrides.json names 2020-01-01-gone, which has no record" in said
    assert "docs/on-a-schedule.md" in said  # GitHub ran the weekly job, and the kit ships no schedule now
    assert "note: agent/flow.md described the work step by step" in said and "note: agent/tools/ holds tools the agent wrote" in said
    church = reload(old)
    home = church.home

    # Settings: the church and its look stay; each tool's settings are its own file.
    text = (home / "church.toml").read_text(encoding="utf-8")
    moved = tomllib.loads(text)
    assert moved["schema"] == 3 and set(moved) == {"schema", "church"}  # the look is in design/, since 0.8
    assert "# Who the church is." in text and "weekly" not in text
    look = tomllib.loads((home / "design" / "design.toml").read_text(encoding="utf-8"))
    assert look["website"]["templates"] == "tools/make-website/templates/" and church.settings.load(home / "church.toml")["branding"]["templates"] == "tools/make-website/templates/"
    config = lambda tool: tomllib.loads((home / "config" / f"{tool}.toml").read_text(encoding="utf-8"))  # noqa: E731
    assert config("make-website") == {
        "title": "Grace Chapel Sermons", "url": "https://sermons.example.org", "listen_label": "Spotify",
        "listen_url": "https://open.spotify.com/show/abc",
        "bible": {"display": "kjv", "link": {"label": "ESV", "url": "https://www.esv.org/{ref}/"}},
    }
    assert config("import-podcast") == {"speaker": "John Smith"}
    assert config("podcast") == {"feed": "https://example.org/podcast/feed.xml"}  # the feed is the provider's
    assert config("transcribe") == {"model": "medium", "hint": "Pastor John preaches."}
    assert config("read-transcript") == {"preacher": "as Pastor John", "answered_by": "gemini"}
    assert not (home / "config" / "import-youtube.toml").exists()

    # The job the church was doing is a flow, with its page.
    flow = church.flows.get("website")
    assert [step.tool for step in flow.steps.values()] == ["import-podcast", "fetch-recording", "transcribe", "read-transcript", "save"]
    assert (home / "flows" / "website.md").exists() and (home / "flows" / "README.md").exists()

    # Data: summaries folded in, corrections applied as a person's word, the old files gone.
    assert not (home / "data" / "summaries").exists() and not (home / "data" / "overrides.json").exists()
    assert church.records.data_format() == 3

    first = church.records.read(FIRST)
    assert first["title"] == "I Am the Door"  # the reader's title, and the record says what it replaced
    assert first["sources"]["title"] == {"by": "agent", "tool": "read-transcript", "at": first["sources"]["title"]["at"],
                                        "model": "gemini-4-hydrogen", "was": "The Door"}
    assert first["speaker"] == "James Doe"
    assert first["passage"] == "John 10:1-10" and first["sources"]["passage"]["was"] == "John 10"  # narrowed from the transcript
    assert first["description"] == "From the feed." and first["summary"] == "Jesus is the door."
    assert first["topics"] == ["Grace"]
    assert first["sections"] == [{"topic": "Prayer", "start": 60, "end": 300, "note": ""}]  # the empty one is dropped
    assert first["picture"] == {"url": "https://example.org/art.jpg"}
    assert places(first) == {
        "podcast": {"id": f"guid-{FIRST}", "url": f"https://example.org/{FIRST}", "audio": f"https://example.org/{FIRST}.mp3",
                    "bytes": 1234, "at": "2026-03-01T17:30:00+00:00"},
        "youtube": {"id": "abc12345678", "url": "https://youtu.be/abc12345678"},
        "facebook": {"url": "https://www.facebook.com/x/videos/1"},
    }
    assert first["sources"]["media.podcast"]["tool"] == "import-podcast" and first["sources"]["posts.youtube"]["by"] == "agent"
    assert first["history"][0]["recording"] == {"original": "2026-03-01_The-Door.mp4"}
    assert first["transcript"] == {"file": f"transcripts/{FIRST}.json", "model": "large-v3-turbo", "duration": 1800.0, "timed_on": "podcast"}
    assert first["campus"] == "North"  # a key the kit does not know is carried over
    assert not any(key in first for key in ("guid", "audio_url", "link", "image", "youtube_id", "published_to", "source_file"))
    assert set(first["history"][0]["steps"]) == {"import", "fetch", "transcribe", "read", "publish"}
    assert church.flows.closed(flow, first) and first.work == {}  # so a step added to the flow later does not reach back to it

    second = church.records.read(SECOND)
    assert second["title"] == "Good Shepherd (corrected)"  # a person's word beats the reader's title
    assert "title" not in second["sources"] and church.records.who_gave(second, "title") == "person"
    assert second["speaker"] == "John Smith" and second["note"] == "The first minute is missing."
    assert not church.records.has(second, "sermon_bounds")  # finding the sermon in a whole service was off

    third = church.records.read(THIRD)
    assert church.records.hidden(third) and "summary" not in third and "transcript" not in third
    assert set(steps(third)) == {"import"}
    assert {step: where["state"] for step, where in church.flows.state(flow, third).items()}["fetch"] == "ready"

    # Transcripts have one sentence on a line, and hold what they held.
    written = (home / "data" / "transcripts" / f"{FIRST}.json").read_text(encoding="utf-8")
    assert '  [0.0, 2.5, "Good morning."],\n' in written
    assert json.loads(written)["segments"] == [[0.0, 2.5, "Good morning."], [3.0, 5.0, "Turn to John 10."]]

    report = church.check.check()
    assert report.errors == []
    assert [w for w in report.warnings if "campus" not in w and "to be confirmed" not in w and "on its first run" not in w] == []


def test_a_second_run_does_nothing(old, capsys):
    assert old.kit("migrate", capsys=capsys)[0] == 0
    church = reload(old)
    before = {p: p.read_bytes() for p in church.home.rglob("*") if p.is_file()}
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and "Nothing to move: this church is already in the new layout." in said
    assert {p: p.read_bytes() for p in church.home.rglob("*") if p.is_file()} == before


def test_a_church_with_nothing_to_move_has_its_flow_pages_brought_up_to_date(old, capsys):
    """An update can change a tool a flow names; the flow's page is the church's, and the
    move writes it again even when nothing else has to move."""
    assert old.kit("migrate", capsys=capsys)[0] == 0
    church = reload(old)
    page = church.home / "flows" / "website.md"
    page.write_text(page.read_text(encoding="utf-8") + "\nAn older page.\n", encoding="utf-8")
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0 and "wrote flows/website.md" in said and "Nothing to move" in said
    assert church.flows.stale() == []


def test_a_run_that_stopped_after_the_settings_is_finished_by_the_next(old, capsys):
    """church.toml is rewritten last, so this is the other way round: the settings files are
    there from a first try, and the data is still to be moved."""
    old.write("config/import-podcast.toml", 'feed = "https://example.org/other.xml"\n')
    code, said = old.kit("migrate", capsys=capsys)
    assert code == 0 and "leave config/import-podcast.toml as it is (it already exists)" in said
    # Its feed, the one setting it held, is the podcast provider's now.
    assert not (old.home / "config" / "import-podcast.toml").exists()
    assert tomllib.loads((old.home / "config" / "podcast.toml").read_text(encoding="utf-8")) == {"feed": "https://example.org/other.xml"}
    assert reload(old).records.read(FIRST)["title"] == "I Am the Door"


def test_the_settings_file_the_kit_comes_with_is_known_as_its_example(church):
    """The migration replaces that file with the church's own settings, and no other."""
    from kit import KIT, migrate

    assert migrate.is_example("make-website", KIT / "config" / "make-website.toml")
    church.write("config/make-website.toml", 'title = "Grace Chapel Sermons"\nurl = "https://sermons.example.org"\n')
    assert not migrate.is_example("make-website", church.home / "config" / "make-website.toml")
    assert not migrate.is_example("import-podcast", church.home / "config" / "make-website.toml")


def test_a_youtube_church_is_moved(old, capsys):
    church = old
    church.write("church.toml", OLD_CHURCH.replace('type = "rss"', 'type = "youtube"\nplaylist = "https://www.youtube.com/playlist?list=PLabc123"')
                 .replace('listen_label = "Spotify"\nlisten_url = "https://open.spotify.com/show/abc"\n', "")
                 + "\n[features]\nsermon_only = true\n\n[inference]\nprovider = \"agent\"\n")
    for sermon_id in (FIRST, THIRD):
        (church.home / "data" / "sermons" / f"{sermon_id}.json").unlink()
    (church.home / "data" / "overrides.json").write_text(json.dumps({SECOND: {"sermon": {"start": 30, "end": 1000}}}), encoding="utf-8")
    record = old_record(SECOND, guid="abc12345678", audio_url="", audio_bytes=0, link="https://www.youtube.com/watch?v=abc12345678")
    church.write(f"data/sermons/{SECOND}.json", json.dumps(record))
    assert church.kit("migrate", capsys=capsys)[0] == 0
    church = reload(church)
    config = lambda tool: tomllib.loads((church.home / "config" / f"{tool}.toml").read_text(encoding="utf-8"))  # noqa: E731
    assert config("import-youtube") == {"speaker": "John Smith"}
    assert config("youtube") == {"import_from": "https://www.youtube.com/playlist?list=PLabc123"}  # the provider's now
    assert config("make-website")["listen_label"] == "YouTube"
    assert config("make-website")["listen_url"] == "https://www.youtube.com/playlist?list=PLabc123"
    assert config("read-transcript") == {"preacher": "as Pastor John", "whole_service": True}
    moved = church.records.read(SECOND)
    assert places(moved) == {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678", "at": "2026-03-08T17:30:00+00:00"}}
    assert church.records.get(moved, "sermon_bounds") == {"start": 30, "end": 1000} and church.records.who_gave(moved, "sermon_bounds") == "person"
    assert moved["title"] == "A Title The Reader Wrote"
    assert church.flows.get("website").steps["import"].tool == "import-youtube"
    assert church.check.check().errors == []


def test_a_church_is_moved_from_the_tools_that_have_gone_to_providers(church, capsys):
    """0.4 to 0.5: post-youtube, post-podcast and post-facebook become `post` for a place,
    the two tools that saved to GitHub become `send`, and what each tool's settings said
    of getting in becomes the provider's settings and the church's notes."""
    church.write("flows/weekly.toml", '''title = "Weekly"
expects = ["title", "recording"]

[steps.posts]
tool = "write-posts"
with = { places = ["youtube", "podcast"] }

[steps.youtube]
tool = "post-youtube"
after = ["posts"]

[steps.podcast]
tool = "post-podcast"
after = ["posts"]
with = { send = "video" }

[steps.publish]
tool = "send-to-github"
after = ["youtube", "podcast"]
''')
    church.write("config/post-youtube.toml", 'place = "youtube"\nvisibility = "unlisted"\nhow = "In the browser, as the church."\n\n[setup]\ntrial_post = true\n')
    church.write("config/post-podcast.toml", 'send = "video"\nhow = "Spotify for Creators, in the browser."\n')
    church.write("config/send-to-github.toml", 'credential = "custom.github-sermons"\nmessage = "Saved: {title}"\n\n[setup]\ncan_send = true\n')
    church.write("config/write-posts.toml", 'places = ["youtube", "podcast"]\n\n[per_place.podcast]\ntitle = "{title}"\n')
    waiting = {"id": "2026-03-08-the-good-shepherd", "title": "The Good Shepherd", "date": "2026-03-08", "flow": {"name": "weekly", "steps": {}},
               "places": {"podcast": {"title": "T", "words": "W"}}}
    church.write(f"data/sermons/{waiting['id']}.json", json.dumps(waiting))
    assert "churchkit migrate" in "\n".join(church.check.check().errors)
    wrong = "\n".join(church.flows.problems(church.flows.get("weekly")))
    assert "names the tool 'post-youtube', which does not exist. It has another name now: run `churchkit migrate`" in wrong

    church.write("data/kit.json", '{"format": 2}')
    code, said = church.kit("migrate", "--dry-run", capsys=capsys)
    assert code == 0 and "would: flows/weekly.toml" in said and (church.home / "config" / "post-youtube.toml").exists()
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0, said
    conftest._forget_the_kit()
    flow = church.flows.get("weekly")
    assert church.flows.problems(flow) == []
    assert [(s.tool, s.settings) for s in flow.steps.values()] == [
        ("write-posts", {"places": ["youtube", "spotify"]}), ("post", {"place": "youtube"}),
        ("post", {"place": "spotify"}), ("save", {})]
    assert flow.steps["podcast"].after == ("posts",)  # the step keeps its name, so a sermon half way through carries on
    read = lambda name: tomllib.loads((church.home / "config" / name).read_text(encoding="utf-8"))
    assert read("youtube.toml") == {"way": "website", "visibility": "unlisted", "setup": {"trial_post": True}}
    assert read("spotify.toml") == {"way": "website", "send": "video"}
    assert read("github.toml") == {"way": "token", "credential": "custom.github-sermons", "setup": {"can_send": True}}
    assert read("save.toml") == {"message": "Saved: {title}"}
    assert read("write-posts.toml") == {"places": ["youtube", "spotify"], "per_place": {"spotify": {"title": "{title}"}}}
    for gone in ("post-youtube", "post-podcast", "send-to-github"):
        assert not (church.home / "config" / f"{gone}.toml").exists()
    assert "In the browser, as the church." in (church.home / "resources" / "youtube" / "notes.md").read_text(encoding="utf-8")
    assert "Spotify for Creators, in the browser." in (church.home / "resources" / "spotify" / "notes.md").read_text(encoding="utf-8")
    # A sermon half way through keeps the wording it was given, now for Spotify.
    assert church.progress.words(church.records.read(waiting["id"]))["spotify"] == {"title": "T", "words": "W"}
    report = church.check.check()
    assert report.errors == []
    code, said = church.kit("migrate", capsys=capsys)
    assert "Nothing to move" in said  # run again, it finds nothing to do


def test_where_sermons_come_from_moves_to_the_providers(church, capsys):
    """0.6: the playlist and pause import-youtube kept, and the feed import-podcast and
    Spotify each kept, are their providers' settings. A step that gave one gives it no
    more, and the provider's settings file keeps what it had."""
    church.write("config/import-youtube.toml", 'playlist = "PLabc1234567"\npause = 3.0\nspeaker = "Sam Lee"\n')
    church.write("config/youtube.toml", 'way = "website"\nplaylist = "https://www.youtube.com/playlist?list=PLposted"\n\n[setup]\ntrial_post = true\n')
    church.write("config/import-podcast.toml", 'feed = "https://example.org/feed.xml"\n')
    church.write("config/spotify.toml", 'way = "website"\nfeed = "https://example.org/feed.xml"\nshow = "Grace"\n')
    church.flow("old", 'title = "Old"\n[steps.import]\ntool = "import-youtube"\nwith = { playlist = "PLabc1234567", speaker = "Sam Lee" }\n')
    code, said = church.kit("migrate", "--dry-run", capsys=capsys)
    assert "would: config/youtube.toml: `import_from`" in said and "would: config/podcast.toml: `feed`" in said
    assert "playlist = \"PLabc1234567\"" in (church.home / "config" / "import-youtube.toml").read_text(encoding="utf-8")
    code, said = church.kit("migrate", capsys=capsys)
    assert code == 0, said
    config = lambda name: tomllib.loads((church.home / "config" / f"{name}.toml").read_text(encoding="utf-8"))  # noqa: E731
    assert config("youtube") == {"way": "website", "playlist": "https://www.youtube.com/playlist?list=PLposted",
                                 "import_from": "PLabc1234567", "pause": 3.0, "setup": {"trial_post": True}}
    assert config("import-youtube") == {"speaker": "Sam Lee"}
    assert config("podcast") == {"feed": "https://example.org/feed.xml"}
    assert not (church.home / "config" / "import-podcast.toml").exists()
    assert config("spotify") == {"way": "website", "show": "Grace"}
    step = tomllib.loads((church.home / "flows" / "old.toml").read_text(encoding="utf-8"))["steps"]["import"]
    assert step["with"] == {"speaker": "Sam Lee"}
    code, said = church.kit("migrate", capsys=capsys)
    assert "Nothing to move" in said  # it can be run again


def test_two_different_feeds_are_not_merged_silently(church, capsys):
    church.write("config/import-podcast.toml", 'feed = "https://example.org/feed.xml"\n')
    church.write("config/spotify.toml", 'way = "website"\nfeed = "https://anchor.fm/s/other/podcast/rss"\n')
    code, said = church.kit("migrate", capsys=capsys)
    assert "config/podcast.toml keeps the second. Check it is the right one." in said
    assert tomllib.loads((church.home / "config" / "podcast.toml").read_text(encoding="utf-8")) == {"feed": "https://example.org/feed.xml"}


def test_a_settings_file_calls_its_tool_by_its_name(church, capsys):
    """`churchkit update` renames config/sermon-index.toml by itself, and leaves what is written in it."""
    church.write("config/make-website.toml", "# This church's settings for the tool `sermon-index`. Anything left out takes the default.\n"
                 "# `churchkit tool sermon-index` shows every setting.\n# It was called sermon-index until 0.8, at https://grace.example/sermon-index/.\n\ntitle = \"The sermon-index of Grace\"\nurl = \"https://example.org\"\n")
    church.write("config/save.toml", "# This church's settings for the tool `send`. `churchkit tool send` shows them; send me a note.\nmessage = \"Saved\"\n")
    before = church.read("config/make-website.toml")
    assert "would: config/make-website.toml" in church.kit("migrate", "--dry-run", capsys=capsys)[1] and church.read("config/make-website.toml") == before
    assert church.kit("migrate", capsys=capsys)[0] == 0
    text = church.read("config/make-website.toml")
    assert "# It was called sermon-index until 0.8, at https://grace.example/sermon-index/." in text  # 82: what the church wrote of its past
    assert "the tool `make-website`" in text and "kit tool make-website" in text and 'title = "The sermon-index of Grace"' in text
    assert church.read("config/save.toml").startswith("# This church's settings for the tool `save`. `churchkit tool save` shows them; send me a note.")
    assert "Nothing to move" in church.kit("migrate", capsys=capsys)[1]
