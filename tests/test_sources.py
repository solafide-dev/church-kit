"""Sermons coming in through providers (0.6): fetching a recording through `youtube` or
`podcast`, or directly when its address belongs to neither; what a failed fetch becomes;
and the services' titles. No network: downloads are canned."""

from __future__ import annotations

import pytest

from conftest import file


def provider(name: str):
    from kit import providers

    return providers.module(providers.get(name))


FLOW = '''title = "Fetch"
expects = ["title"]
[steps.fetch]
tool = "fetch-recording"
'''


@pytest.fixture
def downloads(church, monkeypatch):
    """Every download, canned: each writes a small file and notes how it was fetched."""
    seen = []

    def youtube(settings, url="", want="audio", height=1080, folder="", **_):
        seen.append(("youtube", url, want))
        path = church.home / "work" / "_fetched.m4a"
        path.write_bytes(b"audio")
        return str(path)

    def podcast(settings, url="", folder="", **_):
        seen.append(("podcast", url))
        path = church.home / "work" / "_fetched.mp3"
        path.write_bytes(b"audio")
        return str(path)

    def direct(url, dest):
        seen.append(("direct", url))
        dest.write_bytes(b"audio")

    monkeypatch.setattr(provider("youtube"), "yt_dlp_importing_fetch", youtube)
    monkeypatch.setattr(provider("podcast"), "feed_importing_fetch", podcast)
    monkeypatch.setattr(church.media, "download", direct)
    monkeypatch.setattr(church.media, "probe", lambda path: {"kind": "audio", "duration": 1500.0})
    (church.home / "work").mkdir(exist_ok=True)
    return seen


def fetch(church, capsys, places: dict, **settings):
    with_ = ", ".join(f'{k} = "{v}"' for k, v in settings.items())
    church.flow("fetch", FLOW + (f"with = {{ {with_} }}\n" if with_ else ""))
    record = church.sermon(flow="fetch", places=places)
    code, said = church.kit("do", record["id"], "fetch", capsys=capsys)
    return code, said, church.records.read(record["id"])


def test_a_youtube_video_is_fetched_through_the_youtube_provider(church, capsys, downloads, monkeypatch):
    pytest.importorskip("yt_dlp")
    code, said, record = fetch(church, capsys, {"stream": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}})
    assert code == 0, said
    assert downloads == [("youtube", "https://www.youtube.com/watch?v=abc12345678", "audio")]
    assert 'through the provider youtube (the way "yt-dlp")' in said  # it says which case it is in
    assert file(record, "recording")["kind"] == "audio"


def test_a_podcast_episode_is_fetched_through_the_podcast_provider(church, capsys, downloads):
    code, said, record = fetch(church, capsys, {"podcast": {"id": "g1", "audio": "https://example.org/e/1.mp3"}})
    assert code == 0, said
    assert downloads == [("podcast", "https://example.org/e/1.mp3")]
    assert 'through the provider podcast (the way "feed")' in said


def test_an_address_that_belongs_to_no_provider_is_downloaded_directly(church, capsys, downloads):
    code, said, record = fetch(church, capsys, {"church-site": {"id": "s1", "audio": "https://example.org/sermons/1.mp3"}})
    assert code == 0, said
    assert downloads == [("direct", "https://example.org/sermons/1.mp3")]
    assert "belongs to no provider, so it is downloaded directly" in said
    assert file(record, "recording")["file"].endswith("recording.mp3")


def test_youtube_not_set_up_stops_the_fetch_and_says_why(church, capsys, downloads, monkeypatch):
    import importlib.util

    real = importlib.util.find_spec
    monkeypatch.setattr(importlib.util, "find_spec", lambda name, *a: None if name == "yt_dlp" else real(name, *a))
    code, said, record = fetch(church, capsys, {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}})
    assert downloads == [] and "yt-dlp" in said and "churchkit fetch youtube" in said
    assert "recording" not in record


def test_a_failed_download_becomes_the_agents_repair_job(church, capsys, downloads, monkeypatch):
    def broken(settings, **_):
        raise OSError("HTTP Error 403: Forbidden")

    monkeypatch.setattr(provider("podcast"), "feed_importing_fetch", broken)
    code, said, record = fetch(church, capsys, {"podcast": {"id": "g1", "audio": "https://example.org/e/1.mp3"}})
    assert 'A podcast\'s feed, the way "feed", failed: HTTP Error 403' in said and "now the agent's" in said
    job = (church.home / "work" / record["id"] / "fetch" / "job.md").read_text(encoding="utf-8")
    assert "Repair it." in job and "Fetch this sermon's recording for Grace Chapel" in job
    assert "recording" not in record


def test_every_service_has_one_title():
    from kit import providers

    assert providers.title_problems() == []
    titles = {service: next(iter(given)) for service, given in providers.titles().items()}
    assert titles["importing"] == "Importing" and titles["posting"] == "Publishing"
    assert {p.name for p in providers.offering("importing", "list")} >= {"youtube", "podcast"}


def test_two_titles_for_one_service_are_an_error(church):
    church.write("custom/providers/vimeo/provider.toml", '''title = "Vimeo"
about = "Vimeo."
[services.posting]
title = "Posting"
about = "Putting a sermon up."
[services.posting.actions.post]
about = "Post it."
[[ways]]
name = "website"
kind = "agent"
about = "In a browser."
''')
    church.write("custom/providers/vimeo/website.md", "Post it.\n")
    report = church.check.check()
    assert any("'posting' has more than one title" in e and "'Posting' in custom-vimeo" in e for e in report.errors)


def test_a_way_may_only_serve_services_its_provider_offers(church):
    church.write("custom/providers/vimeo/provider.toml", '''title = "Vimeo"
about = "Vimeo."
[services.posting]
title = "Posting"
about = "Putting a sermon up."
[services.posting.actions.post]
about = "Post it."
[[ways]]
name = "website"
kind = "agent"
services = ["importing"]
about = "In a browser."
''')
    church.write("custom/providers/vimeo/website.md", "Post it.\n")
    assert any("serves 'importing', which this provider does not offer" in p for p in church.providers.get("custom-vimeo").problems)


def test_a_way_can_name_another_providers_setting(church):
    """Spotify's `also_feed` reads the feed's address the podcast provider holds."""
    church.write("config/podcast.toml", 'feed = "https://example.org/show.xml"\n')
    spotify = church.providers.get("spotify")
    told = church.providers.instructions(spotify, spotify.way("website"), "posting", "post")
    assert "https://example.org/show.xml" in told and "$podcast_feed" not in told


def test_the_youtube_list_asks_only_about_new_videos_and_stops_when_refused(monkeypatch):
    yt_dlp = pytest.importorskip("yt_dlp")
    yt = provider("youtube")
    entries = [{"id": f"vid0000000{n}", "title": "x"} for n in range(4)]
    asked = []

    def details(video_id):
        asked.append(video_id)
        if video_id == "vid00000002":
            raise yt_dlp.utils.DownloadError("ERROR: [youtube] vid00000002: Sign in to confirm you're not a bot")
        return {"id": video_id, "title": "A Sermon", "timestamp": 1_800_000_000, "duration": 60}

    monkeypatch.setattr(yt, "listing", lambda address: entries)
    monkeypatch.setattr(yt, "details", details)
    said = []
    handed = yt.yt_dlp_importing_list({"import_from": "PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13", "pause": 0},
                                      skip=["vid00000000"], log=said.append)
    assert asked == ["vid00000001", "vid00000002"]
    assert handed["listed"] == [e["id"] for e in entries] and handed["left"] == 2
    assert [v["id"] for v in handed["videos"]] == ["vid00000001"]
    assert handed["videos"][0]["published"].startswith("2027-01-15") and "stopped" in said[0]


def test_a_channel_without_past_streams_is_still_listed(monkeypatch):
    yt_dlp = pytest.importorskip("yt_dlp")
    yt = provider("youtube")

    def listing(address):
        if address.endswith("/streams"):
            raise yt_dlp.utils.DownloadError("This channel does not have a streams tab")
        return [{"id": "vid00000001", "title": "x"}]

    monkeypatch.setattr(yt, "listing", listing)
    monkeypatch.setattr(yt, "details", lambda video_id: {"id": video_id, "title": "x", "upload_date": "20261206"})
    handed = yt.yt_dlp_importing_list({"import_from": "https://www.youtube.com/@church", "pause": 0})
    assert handed["listed"] == ["vid00000001"] and handed["videos"][0]["day"] == "2026-12-06"


@pytest.mark.parametrize("address, there", [
    ("https://youtu.be/vid00000001?si=abc", "vid00000001"), ("https://www.youtube.com/watch?v=vid00000001&t=5s", "vid00000001"), ("youtube.com/live/vid00000001", "vid00000001"),
    ("https://www.youtube.com/watch?v=vid00000001&list=PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13", ""), ("https://www.youtube.com/@church", ""), ("PLZ2Jz8reqsJx9ZHCdwHuTA4zqzcMwAR13", "")])
def test_one_video_is_brought_in_by_its_address(monkeypatch, address, there):
    pytest.importorskip("yt_dlp")
    yt = provider("youtube")
    assert yt.one_video(address) == there
    monkeypatch.setattr(yt, "details", lambda video_id: {"id": video_id, "title": "A Sermon", "upload_date": "20261206"})
    if there:
        for handed in (yt.yt_dlp_importing_list({"import_from": address}), yt.yt_dlp_importing_list({"import_from": "https://www.youtube.com/@church"}, one=address)):
            assert handed["listed"] == [there] and [v["title"] for v in handed["videos"]] == ["A Sermon"]


def test_every_provider_of_the_kits_has_a_page_written_from_its_guide():
    from kit import KIT, providers, reference

    for provider in providers.every().values():
        if provider.custom:
            continue
        assert (provider.folder / "guide.md").exists(), f"{provider.where} has no guide.md"
        page = reference.provider_page(provider)
        assert page.startswith(f"# {provider.title}\n") and "## Reference" in page
        for part in ("## Which way in to choose", "## What to have ready", "## What to ask your agent to do",
                     "## What only a person can do", "## Traps"):
            assert part in page, f"{provider.name}'s guide.md has no {part!r}"
        assert (KIT / "docs" / "providers" / f"{provider.name}.md").exists()


def test_a_churchs_own_provider_with_a_guide_gets_a_page_beside_it(church):
    church.write("custom/providers/vimeo/provider.toml", '''title = "Vimeo"
about = "Vimeo."
[services.posting]
title = "Publishing"
about = "Putting a sermon up where people watch or listen, or finding one put up already, and bringing back its link."
[services.posting.actions.post]
about = "Post it."
[[ways]]
name = "website"
kind = "agent"
about = "In a browser."
''')
    church.write("custom/providers/vimeo/website.md", "Post it.\n")
    assert not church.reference.stale(kit=False)  # no guide.md, no page
    church.write("custom/providers/vimeo/guide.md", "Where the church's videos go.\n\n## Traps\n\nNone yet.\n")
    page = church.home / "custom" / "providers" / "vimeo" / "README.md"
    assert church.reference.stale(kit=False) == [page]
    assert any("custom/providers/vimeo/README.md" in w and "kit reference" in w for w in church.check.check().warnings)
    for path, text in church.reference.pages(kit=False).items():
        path.write_text(text, encoding="utf-8")
    written = page.read_text(encoding="utf-8")
    assert written.startswith("# Vimeo\n\nWhere the church's videos go.") and "`custom/providers/vimeo/provider.toml`" in written
    assert not church.reference.stale(kit=False)
