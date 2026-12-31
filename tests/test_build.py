"""The website, built from a small church's data and read back as pages."""

import json
import re

import pytest

from conftest import end, put_places, places

AUDIO, STREAM, HIDDEN, UNREADY = "2026-03-08-the-good-shepherd", "2026-03-15-the-vine", "2026-03-22-hidden", "2026-03-29-not-yet"
SITE = 'title = "Grace Chapel Sermons"\nurl = "https://sermons.example.org"\nlisten_label = "Spotify"\nlisten_url = "https://open.spotify.com/show/abc"\n'
SHEPHERD = [
    [0.0, 4.0, "Good morning, church."],
    [4.5, 9.0, "Turn with me to John 10, and then to Psalm 23."],
    [70.0, 78.0, "I am the good shepherd. The good shepherd lays down his life for the sheep."],
    [140.0, 146.0, "Grace is a gift, and we pray because we trust the one who gives it."],
    [200.0, 204.0, "Let us pray."],
]
SERVICE = [
    [0.0, 5.0, "Welcome to our service."],
    [100.0, 108.0, "Our sermon this morning is from John 15."],
    [400.0, 409.0, "Abide in me, and I in you."],
    [900.0, 905.0, "Please stand for the closing hymn."],
]


@pytest.fixture
def site(church):
    church.write("config/make-website.toml", SITE)
    records = church.records

    def add(sermon_id, title, segments, **pieces):
        record = church.format3.convert({"id": sermon_id, "title": title, "date": sermon_id[:10], **pieces})
        if segments:
            records.put(record, "transcript", {"model": "test", "duration": segments[-1][1], "segments": segments}, by="tool", tool="transcribe")
        records.save(record)
        return record

    add(AUDIO, "The Good Shepherd", SHEPHERD, speaker="John Smith", passage="John 10:1-18", summary="Jesus knows his sheep.",
        topics=["Grace"], sections=[{"topic": "Prayer", "start": 140, "end": 200, "note": "Why we pray."}],
        places={"podcast": {"id": "abc", "url": "https://example.org/a", "audio": "https://example.org/a.mp3"},
                "youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}})
    stream = add(STREAM, "The Vine", SERVICE, speaker="James Doe", passage="John 15:1-11", description="The words the church posted with it.",
                 bounds={"start": 100, "end": 900},
                 places={"youtube": {"id": "xyz12345678", "url": "https://www.youtube.com/watch?v=xyz12345678"}})
    from PIL import Image

    slide = church.home / "slide.png"
    Image.new("RGB", (1920, 1080), "#1a7fc8").save(slide)
    records.put(stream, "picture", {"file": str(slide)}, by="tool", tool="slide-plain")
    records.save(stream)
    add(HIDDEN, "Hidden", None, hidden=True, places={"youtube": {"id": "hid12345678", "url": "https://www.youtube.com/watch?v=hid12345678"}})
    add(UNREADY, "Not Yet", None)  # nowhere to play
    return church


def page(church, where: str) -> str:
    return (church.home / "dist" / where).read_text(encoding="utf-8")


def players(html: str) -> list[tuple[str, bool]]:
    """Each player on a sermon's page: its kind, and whether it starts hidden."""
    return [(kind, bool(hidden)) for kind, hidden in re.findall(r'<div class="player[^"]*" data-player="(\w+)" data-offset="[^"]*"( hidden)?>', html)]


def test_the_site_is_built(site, capsys):
    code, said = site.kit("make", "website", "--base", "/sermons/", "--quick", capsys=capsys)
    assert code == 0, said
    dist = site.home / "dist"
    for where in ("index.html", "all/index.html", "scripture/index.html", "scripture/john/index.html", "topics/index.html",
                  "topics/grace/index.html", "topics/prayer/index.html", "speakers/index.html", f"sermon/{AUDIO}/index.html",
                  f"sermon/{STREAM}/index.html", "refs/john.json", "bible/john/10.json", "assets/style.css", "assets/sermon.js"):
        assert (dist / where).is_file(), where
    assert not (dist / "sermon" / HIDDEN).exists() and not (dist / "sermon" / UNREADY).exists()

    home = page(site, "index.html")
    assert "Grace Chapel Sermons" in home and 'href="/sermons/sermon/2026-03-15-the-vine/"' in home
    assert "Hidden" not in home and "Not Yet" not in home
    assert "Listen on Spotify" in home or "Spotify" in home

    sermon = page(site, f"sermon/{AUDIO}/index.html")
    assert "<h1" in sermon and "The Good Shepherd" in sermon and "John Smith" in sermon
    assert players(sermon) == [("audio", False), ("youtube", True)]  # audio first, and a way to change to the video
    assert 'src="https://example.org/a.mp3"' in sermon and 'data-video="abc12345678"' in sermon
    assert "Watch the video" in sermon and "Listen to the audio" in sermon
    assert "Jesus knows his sheep." in sermon and 'href="/sermons/topics/grace/"' in sermon
    assert 'href="/sermons/scripture/john/' in sermon
    assert "Why we pray." in sermon  # a section, marked in the transcript and listed above it
    assert '<button class="ts" data-t="70"' in sermon and "I am the good shepherd." in sermon
    assert 'class="reading"' in sermon  # Scripture read aloud is tinted
    assert "Psalm 23" in sermon  # a passage that was only mentioned
    assert "%BASE%" not in sermon

    # A recording of a whole service: only the sermon is shown, and the rest is folded away.
    stream = page(site, f"sermon/{STREAM}/index.html")
    assert players(stream) == [("youtube", False)]
    assert 'data-start="100"' in stream and "The words the church posted with it." in stream
    before, _, rest = stream.partition('id="t100"')
    assert "Welcome to our service." in before and "Please stand for the closing hymn." in rest
    assert (dist / "pictures" / f"{STREAM}.jpg").is_file()
    assert f'content="https://sermons.example.org/pictures/{STREAM}.jpg"' in stream  # what a shared link shows

    # Who preached from each chapter, for a search like "John 10".
    refs = json.loads(page(site, "refs/john.json"))
    assert "10" in refs and "15" in refs
    assert len(json.loads(page(site, "bible/john/10.json"))) == 42
    topic = page(site, "topics/prayer/index.html")
    assert "The Good Shepherd" in topic and "Why we pray." in topic
    assert "James Doe" in page(site, "speakers/index.html")


def test_the_church_chooses_which_player_comes_first(site, capsys):
    site.write("config/make-website.toml", SITE + 'player = "video"\n')
    assert site.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    assert players(page(site, f"sermon/{AUDIO}/index.html")) == [("youtube", False), ("audio", True)]
    assert 'href="/sermon/2026-03-15-the-vine/"' in page(site, "index.html")  # served from the top of a domain


def test_the_switch_can_be_turned_off(site, capsys):
    site.write("config/make-website.toml", SITE + "switch = false\n")
    assert site.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    sermon = page(site, f"sermon/{AUDIO}/index.html")
    assert players(sermon) == [("audio", False)] and "Watch the video" not in sermon


def test_a_place_holding_a_longer_recording_plays_from_its_offset(site, capsys):
    record = site.records.read(AUDIO)
    record["media"][1]["sermon_bounds"] = {"start": 600, "end": 1500}
    record["transcript"]["sermon_bounds"] = {"start": 0, "end": 900}
    record["transcript"].pop("timed_on", None)
    site.records.save(record)
    assert site.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    assert 'data-player="youtube" data-offset="600"' in page(site, f"sermon/{AUDIO}/index.html")


READ = "2026-04-05-the-door"


def test_a_sermon_with_a_transcript_and_nowhere_to_play_is_shown_to_read(site, capsys):
    site.records.put(record := site.records.new("sermon", READ, title="The Door", date="2026-04-05", passage="John 10:1-10",
                                                summary="Jesus is the door.", topics=["Grace"]),
                     "transcript", {"model": "test", "duration": 204.0, "segments": SHEPHERD}, by="tool", tool="transcribe")
    site.records.save(record)
    assert site.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    sermon = page(site, f"sermon/{READ}/index.html")
    assert players(sermon) == [] and "<audio" not in sermon and "data-video" not in sermon
    assert "This sermon is here to read. It has no recording to play." in sermon
    assert "I am the good shepherd." in sermon and "Jesus is the door." in sermon and 'href="/scripture/john/' in sermon
    assert 'aria-label="Go to 1:10"' in sermon and "Click a time" not in sermon
    assert "The Door" in page(site, "index.html") and "The Door" in page(site, "all/index.html")
    assert "The Door" in page(site, "topics/grace/index.html")
    assert any(e["id"] == READ for e in json.loads(page(site, "refs/john.json"))["10"]["preached"])
    latest = json.loads(page(site, "latest.json"))
    assert latest["id"] == READ and latest["plays"] == "" and latest["action"] == "Read"  # the newest, and nothing to play (K12)
    assert "Not Yet" not in page(site, "index.html")  # no transcript and nowhere to play: not shown
    code, said = site.kit("show", READ, capsys=capsys)
    assert "on the website: yes, to read (nowhere to play yet)" in said

    # A place to play arrives: the same address, now with the player.
    record = site.records.read(READ)
    put_places(record, {"youtube": {"id": "doo12345678", "url": "https://www.youtube.com/watch?v=doo12345678"}})
    site.records.save(record)
    assert site.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    sermon = page(site, f"sermon/{READ}/index.html")
    assert players(sermon) == [("youtube", False)] and "here to read" not in sermon


def test_a_sermon_nobody_has_approved_is_not_on_the_website(site, capsys):
    pause = '[steps.approve]\npause = "Yes?"\nafter = ["read"]\n'
    flow = 'title = "S"\nexpects = ["transcript"]\n[steps.read]\ntool = "read-transcript"\n'
    site.flow("sunday", flow + pause)
    record = site.records.new("sermon", READ, title="The Door", date="2026-04-05", summary="Jesus is the door.")
    site.progress.of(record)["flows"] = {"sunday": {}}
    site.records.put(record, "transcript", {"model": "test", "duration": 204.0, "segments": SHEPHERD}, by="tool", tool="transcribe")
    site.records.save(record)
    shown = lambda: site.records.is_public(site.records.read(READ))
    assert not shown() and "on the website: not yet, not before someone says yes at 'approve'" in site.kit("show", READ, capsys=capsys)[1]
    assert site.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    assert not (site.home / "dist" / "sermon" / READ).exists() and "The Door" not in page(site, "all/index.html")

    site.flow("sunday", flow)  # no pause: shown as soon as it can be read
    site.records.save(site.records.read(READ))  # as with anything that is done for it
    assert shown()
    site.flow("sunday", flow + pause)
    site.records.save(site.records.read(READ))
    assert site.kit("pass", READ, "approve", "--by", "the pastor", capsys=capsys)[0] == 0
    assert shown()

    # Asked again: off, unless it can be played. Finished: a later pause is not its to pass.
    record = site.records.read(READ)
    site.flows.open_again(site.flows.get("sunday"), record)
    site.flows.goes_on(site.flows.get("sunday"), record)
    record["history"] = []
    record["title"] = "I Am the Door"
    site.records.save(record)
    assert site.flows.unapproved(record) == "approve" and not shown()
    put_places(record, {"youtube": {"id": "doo12345678", "url": "https://www.youtube.com/watch?v=doo12345678"}})
    site.records.save(record)
    assert not shown()  # the yes decides, of one that plays as well
    site.kit("next", capsys=capsys)
    assert site.kit("pass", READ, "approve", "--by", "the pastor", capsys=capsys)[0] == 0 and shown()
    record = site.records.read(READ)
    assert site.flows.closed("sunday", record)  # finished: a later pause is not its to pass
    site.flow("sunday", flow + pause + '[steps.more]\npause = "And this?"\nafter = ["approve"]\n')
    site.records.save(record)
    assert shown()


def test_a_sermon_that_is_out_and_plays_stays_though_its_words_are_to_be_approved_again(church, capsys):
    church.flow("sunday", 'title = "S"\nexpects = ["transcript"]\n[steps.read]\ntool = "read-transcript"\n[steps.approve]\npause = "Yes?"\nafter = ["read"]\n'
                '[steps.more]\npause = "And this?"\nafter = ["approve"]\n')
    record = church.sermon(flow="sunday", transcript=True, summary="S", places={"youtube": {"id": "doo12345678", "url": "https://www.youtube.com/watch?v=doo12345678"}})
    shown = lambda: church.records.is_public(church.records.read(record["id"]))
    assert not shown()
    for pause in ("approve", "more"):
        church.kit("next", capsys=capsys)
        if pause == "more":
            break
        assert church.kit("pass", record["id"], pause, "--by", "the pastor", capsys=capsys)[0] == 0
    now = church.records.read(record["id"])
    now["public"] = True  # both are before nothing that publishes, so the second would hold it: it was let out
    church.records.save(now)
    church.kit("set", record["id"], "title", "Another", capsys=capsys)
    assert shown() and church.flows.unapproved(church.records.read(record["id"])) == "approve"


def test_the_church_can_show_only_sermons_that_play(site, capsys):
    site.records.put(record := site.records.new("sermon", READ, title="The Door", date="2026-04-05"),
                     "transcript", {"model": "test", "duration": 204.0, "segments": SHEPHERD}, by="tool", tool="transcribe")
    site.records.save(record)
    site.write("config/make-website.toml", SITE + "readable = false\n")
    assert site.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    assert not (site.home / "dist" / "sermon" / READ).exists()


def test_with_no_sermon_ready_the_site_is_still_built(church, capsys):
    church.write("config/make-website.toml", SITE)
    church.write("church.toml", church.home.joinpath("church.toml").read_text(encoding="utf-8") + 'url = "https://grace.example.org"\n')
    church.sermon()  # a title and a date, and nowhere to play or read
    code, said = church.kit("make", "website", "--quick", capsys=capsys)
    assert code == 0 and "No sermon is ready for the website yet" in said and "the site was built" in said.lower()
    home = page(church, "index.html")
    assert "Sermons from Grace Chapel will appear here" in home and 'href="https://grace.example.org"' in home
    assert 'id="search-form"' not in home and "search.js" not in home
    for where in ("assets/style.css", "assets/sermon.js", "assets/favicon.svg", "all/index.html", "scripture/index.html",
                  "topics/index.html", "refs/john.json", "bible/john/3.json", ".nojekyll"):
        assert (church.home / "dist" / where).is_file(), where
    assert "Sermons will appear here." in page(church, "all/index.html")
    assert json.loads(page(church, "refs/john.json")) == {}
    latest = json.loads(page(church, "latest.json"))
    assert latest["count"] == 0 and latest["id"] is None and latest["topics"] == []
    report = church.check.check()
    assert report.errors == [] and any("No sermon is ready for the website yet" in n for n in report.notes)
    assert not any("No sermon is ready" in w for w in report.warnings)


def test_the_website_needs_its_title_and_address(church, capsys):
    church.sermon(places={"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}})
    code, said = church.kit("make", "website", "--quick", capsys=capsys)
    assert code == 1 and "config/make-website.toml" in said and "'title' is filled in" in said


def test_a_colour_name_of_the_churchs_own_stops_neither_the_website_nor_the_check(site, capsys):
    """docs/design-language.md lets a church name colours of its own for its templates."""
    site.write("design/design.toml", '[colors]\naccent = "#8a2f2f"\ncard-navy = "#1b2a49"\nwidth = "#222222"\n\n[colors.dark]\ncard-navy = "#0b1220"\naccent = "#d98a7a"\nsurface = "#101010"\n')
    site.write("church.toml", site.read("church.toml").replace("schema = 2", "schema = 3"))
    report = site.check.check()
    assert report.errors == [] and not any("card-navy" in line for line in report.warnings), report.warnings
    code, said = site.kit("make", "website", "--quick", capsys=capsys)
    assert code == 0, said
    css = page(site, "assets/style.css")
    assert "--accent: #8a2f2f;" in css and "--accent: #d98a7a;" in css and "card-navy" not in css and "--width: 56rem;" in css
    # A name that is nearly one of the kit's is said, and stops nothing.
    site.write("design/design.toml", '[colors]\nacent = "#8a2f2f"\n')
    site.settings.settings.cache_clear()
    report = site.check.check()
    assert report.errors == [] and any("'acent'" in line and "'accent' was meant" in line for line in report.warnings), report.warnings


BREAKS = {
    "a logo that is not there": ('[website]\nlogo = "gone.svg"\n', {}, "logo is 'gone.svg'"),
    "a stylesheet that is not there": ('[website]\nstylesheet = "gone.css"\n', {}, "stylesheet is 'gone.css'"),
    "a folder of templates that is not there": ('[website]\ntemplates = "design/website/templates"\n', {}, "templates for the website"),
    "a template that cannot be read": ('[website]\ntemplates = "design/website/templates"\n', {"design/website/templates/sermon.html": "{% if s %}\n"}, "sermon.html, line"),
    "a template that asks for one that is not there": ('[website]\ntemplates = "design/website/templates"\n', {"design/website/templates/sermon.html": '{% extends "ours.html" %}'}, "ours.html"),
    "a test that there is none of": ('[website]\ntemplates = "design/website/templates"\n', {"design/website/templates/sermon.html": "{% if s is loud %}x{% endif %}\n"}, "no test named 'loud'"),
    "a list of templates, none of them there": ('[website]\ntemplates = "design/website/templates"\n', {"design/website/templates/sermon.html": '{% include ["x.html", "y.html"] %}'}, "x.html"),
    "a style.css of its own with no place for the colours": ('[colors]\naccent = "#8a2f2f"\n', {"design/website/style.css": "body { margin: 0 }\n"}, "no matching :root block"),
    "colours that are no table": ('[colors]\ndark = "#000000"\n', {}, "[colors.dark] are tables"),
}


@pytest.mark.parametrize("what", BREAKS)
def test_the_check_finds_what_would_stop_the_website_before_a_save_does(site, capsys, what):
    design, files, said_so = BREAKS[what]
    site.write("church.toml", site.read("church.toml").replace("schema = 2", "schema = 3"))
    site.write("design/design.toml", design)
    for path, text in files.items():
        site.write(path, text)
    errors = site.check.before_sending()
    assert len(errors) == 1 and said_so in errors[0], errors
    code, said = site.kit("make", "website", "--quick", capsys=capsys)
    assert code != 0 and "Traceback" not in said, said


def test_a_template_that_fails_only_on_a_real_sermon_is_said_plainly(site, capsys):
    """84: the check cannot know it, and making the website ended in a raw error."""
    site.write("church.toml", site.read("church.toml").replace("schema = 2", "schema = 3"))
    site.write("design/design.toml", '[website]\ntemplates = "design/website/templates"\n')
    site.write("design/website/templates/sermon.html", "{{ s.nothing.more }}")
    assert site.check.before_sending() == []
    code, said = site.kit("make", "website", "--quick", capsys=capsys)
    assert code != 0 and "The website was not made" in said and "by the template sermon.html" in said and "The one that is online stays as it is" in said, said


def test_a_template_of_the_churchs_own_that_is_right_passes(site, capsys):
    site.write("church.toml", site.read("church.toml").replace("schema = 2", "schema = 3"))
    site.write("design/design.toml", '[website]\ntemplates = "design/website/templates"\n')
    site.write("design/website/templates/topics.html", '{% extends "base.html" %}{% block main %}{% include "perhaps.html" ignore missing %}Ours{% endblock %}')
    site.write("design/website/templates/notes.html", "{% if left half done")  # nothing reads it, so it stops nothing
    assert site.check.check().errors == []
    assert site.kit("make", "website", "--quick", capsys=capsys)[0] == 0


def test_a_sermon_with_no_speaker_names_no_one(church, capsys):
    church.write("config/make-website.toml", SITE)
    record = church.format3.convert({"id": AUDIO, "title": "The Good Shepherd", "date": AUDIO[:10], "passage": "John 10:1-18",
              "places": {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}}})
    church.records.put(record, "transcript", {"model": "test", "duration": 204.0, "segments": SHEPHERD}, by="tool", tool="transcribe")
    church.records.save(record)
    code, said = church.kit("make", "website", "--quick", capsys=capsys)
    assert code == 0, said
    html = page(church, f"sermon/{AUDIO}/index.html")
    assert '<meta property="og:title" content="The Good Shepherd · John 10:1-18">' in html
    assert "The Good Shepherd, John 10:1-18." in html  # the description, with no dash for a missing name
    assert "speakers/" not in html and not re.search(r"\b[Bb]y\s*<", html)
    latest = json.loads((church.home / "dist" / "latest.json").read_text(encoding="utf-8"))
    assert latest.get("speaker", "") == "" and latest["plays"] == "video" and latest["action"] == "Watch"


def test_a_passage_of_several_ranges_has_them_all_and_one_that_is_not_read_is_still_shown(site, capsys):
    for sermon_id, passage in ((AUDIO, "Isaiah 54:7-8, 10"), (STREAM, "Philippians 2:5ff")):
        record = site.records.read(sermon_id)
        record["passage"] = passage
        site.records.save(record)
    code, said = site.kit("make", "website", "--quick", capsys=capsys)
    assert code == 0, said
    sermon = page(site, f"sermon/{AUDIO}/index.html")
    assert "Isaiah 54:7-8</a>" in sermon and "Isaiah 54:10</a>" in sermon
    isaiah = page(site, "scripture/isaiah/index.html")
    assert "Isaiah 54:7-8, 10" in isaiah and "1 preached" in isaiah  # one sermon, once in the chapter
    preached = json.loads(page(site, "refs/isaiah.json"))["54"]["preached"]
    assert [entry["v"] for entry in preached] == [[7, 8], [10, 10]]
    assert '<span class="pill" data-pagefind-meta="passage">Philippians 2:5ff</span>' in page(site, f"sermon/{STREAM}/index.html")
    code, said = site.kit("check", capsys=capsys)
    assert "does not say where it stops" in said and "0 errors" in said, said
