"""The sermon pages inside the church's own website: made without a frame and with names of their
own, sent beside the website that stands alone, and the old address leading on once they have moved."""

import json
import re
import threading
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from conftest import begin, git, needs_git, tool_file
from test_build import AUDIO, SITE, STREAM, site  # noqa: F401
from test_sending import OPENS, SITE as SENT, account, files, needs_keygen, public, put  # noqa: F401

OWN = "https://gracechapel.example/sermons"
INSIDE = SITE + f'inside = "{OWN}"\n'


def make(church, capsys, text, *how):
    church.write("config/make-website.toml", text)
    church.tools.config.cache_clear()
    code, said = church.kit("make", "website", *(how or ("--quick",)), capsys=capsys)
    assert code == 0, said
    return church.home / "dist"


def held(folder) -> dict:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


class Names(HTMLParser):
    """Every class and id of a page, and every link."""

    def __init__(self, text):
        super().__init__()
        self.names, self.links, self.given = set(), set(), set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            self.given.add(key)
            if key in ("class", "id"):
                self.names |= set((value or "").split())
            if key in ("href", "src"):
                self.links.add(value)


def test_the_website_that_stands_alone_is_the_same_beside_them(site, capsys):  # noqa: F811
    alone = held(make(site, capsys, SITE))
    both = held(make(site, capsys, INSIDE))
    assert {k for k in alone if alone[k] != both.get(k)} == {"made.json"}
    assert {k for k in both if k not in alone} == {k for k in both if k.startswith("inside/")} != set()
    assert "inside" not in json.loads(alone["made.json"]) and json.loads(both["made.json"])["form"] == 1
    assert both["inside/files/made.json"] == both["made.json"]


def test_every_page_is_there_without_a_frame_and_with_names_of_its_own(site, capsys):  # noqa: F811
    dist = make(site, capsys, INSIDE)
    inside = dist / "inside"
    about, pages, sermons = (json.loads((inside / f"{n}.json").read_text(encoding="utf-8")) for n in ("site", "pages", "sermons"))
    assert (about["form"], about["base"], about["url"], about["count"]) == (1, "/sermons/", OWN, 2)
    assert {p["path"] for p in pages} == {p.parent.relative_to(dist).as_posix().removeprefix(".") + "/" * (p.parent != dist)
                                          for p in dist.rglob("index.html") if "inside" not in p.parts}
    served = {"/sermons/" + p.relative_to(inside / "files").as_posix() for p in (inside / "files").rglob("*") if p.is_file()} | {p["href"] for p in pages}
    for page in pages:
        text = "".join((inside / "pages" / page["path"] / f"{n}.html").read_text(encoding="utf-8") for n in ("top", "main"))
        seen = Names(text)
        assert all(n == "ck" or n.startswith("ck-") for n in seen.names), (page["path"], seen.names)
        assert not {g for g in seen.given if g.startswith("data-pagefind") and g != "data-pagefind-ignore"} and not {"autofocus", "onsubmit"} & seen.given
        assert "<html" not in text and "<h1" in text and "%BASE%" not in text and "\x1e" not in text and "site-footer" not in text
        for link in seen.links:
            to, _, place = link.partition("#")
            assert link.startswith(("https://", "#")) or to.partition("?")[0] in served, (page["path"], link)
            assert not place or place.startswith("ck-"), link
        assert set(page["scripts"]) <= served and "Grace Chapel Sermons" not in page["title"]
        assert page["canonical"] == f"https://sermons.example.org/{page['path']}"  # until people are led to the new one, that is the page
    assert set(about["styles"]) | {s["href"] for s in about["sections"]} | {t["href"] for t in about["topics"]} <= served
    assert [s["label"] for s in about["sections"]] == ["Search", "Scripture", "Topics", "Sermons", "Speakers"]
    assert [m["about"] for m in about["must_show"]] == ["bible", "transcripts", "credit"] and "Berean" in about["must_show"][0]["text"]
    assert about["listen"] == {"label": "Listen on Spotify", "href": "https://open.spotify.com/show/abc"}
    assert [s["id"] for s in sermons] == [STREAM, AUDIO]
    shepherd = sermons[1]
    assert shepherd["passage_href"] == "/sermons/scripture/john/#ck-c10" and (shepherd["plays"], shepherd["action"]) == ("audio", "Listen")
    assert [p["kind"] for p in shepherd["players"]] == ["audio", "youtube"] and sermons[0]["picture"] == f"/sermons/pictures/{STREAM}.jpg"
    page = next(p for p in pages if p.get("sermon") == STREAM)
    assert page["kind"] == "sermon" and page["section"] == "all" and page["title"] == "The Vine" and page["picture"] == sermons[0]["picture"]


def test_the_stylesheet_and_the_scripts_keep_to_their_own(site, capsys):  # noqa: F811
    inside = make(site, capsys, INSIDE) / "inside"
    assets = inside / "files" / "assets"
    css = re.sub(r"/\*.*?\*/", "", (assets / "ck.css").read_text(encoding="utf-8"), flags=re.S)
    own = tool_file("make-website", "inside")
    for head, body in own._blocks(css):
        for one, said in own._blocks(body) if head.startswith("@media") else [(head, body)]:
            assert one.startswith((".ck", "html.ck-printing")), one
            assert all(n == "ck" or n.startswith("ck-") for n in re.findall(r"[.#]([a-zA-Z][\w-]*)", re.sub(r"\[[^]]*\]", "", one))), one
            assert not re.findall(r"var\(--(?!ck-)", said), said
            assert not re.findall(r"var\(--ck-[\w-]+\)", said), ("a variable with nothing in its place", said)
    known = Names("".join(p.read_text(encoding="utf-8") for p in (inside / "pages").rglob("*.html"))).names | set(re.findall(r"[.#](ck[\w-]*)", css))
    for name in ("ck-search.js", "ck-sermon.js"):
        code = (assets / name).read_text(encoding="utf-8")
        assert "SITE_BASE" not in code and "window.TOPICS" not in code and "window.BOOKS" not in code
        named = re.findall(r'(?:\$|getElementById|classList\.\w+)\("([^"]+)"', code) + re.findall(r'\bel\("\w+", "([^"]+)"', code)
        chosen = [n for found in re.findall(r'(?:querySelector|querySelectorAll|closest)\("([^"]+)"', code) for n in re.findall(r"[.#]([\w-]+)", found)]
        assert named and all(n == "ck" or n.startswith("ck-") for found in [*named, *chosen] for n in found.split()), (name, named, chosen)
    assert {"ck-row", "ck-player", "ck-verse-pop", "ck-q"} <= known
    assert json.loads((assets / "ck-search.json").read_text(encoding="utf-8"))["books"]["rom"] == ["Romans", "romans"]


def test_a_line_that_the_scripts_no_longer_have_stops_the_making(site):  # noqa: F811
    own = tool_file("make-website", "inside")
    with pytest.raises(SystemExit, match="static/search.js no longer has"):
        own.script("search.js", "nothing of what was there")


def test_the_search_finds_every_sermon_at_its_place_in_the_website(site, capsys):  # noqa: F811
    dist = make(site, capsys, INSIDE, "--base", "/")
    entry = lambda at: json.loads((at / "pagefind" / "pagefind-entry.json").read_text(encoding="utf-8"))["languages"]["en"]["page_count"]
    assert entry(dist) == entry(dist / "inside" / "files") == 2
    assert "pagefind" not in " ".join(p.name for p in (dist / "inside" / "pages").rglob("*"))


def test_the_old_address_leads_each_page_to_its_new_one(site, capsys):  # noqa: F811
    old = {p.relative_to(site.home / "dist").as_posix() for p in make(site, capsys, INSIDE).rglob("index.html") if "inside" not in p.parts}
    dist = make(site, capsys, INSIDE + "moved = true\n")
    assert {p.relative_to(dist).as_posix() for p in dist.rglob("index.html")} == old
    for where in old:
        text, new = (dist / where).read_text(encoding="utf-8"), f"{OWN}/{where.removesuffix('index.html')}"
        assert f'<link rel="canonical" href="{new}">' in text and f'content="0; url={new}"' in text and f'location.replace("{new}" + location.search' in text, where
    assert "location.search" in (dist / "404.html").read_text(encoding="utf-8")
    assert not {"bible", "refs", "assets", "pictures"} & {p.name for p in dist.iterdir()}
    assert json.loads((dist / "latest.json").read_text(encoding="utf-8"))["url"] == f"{OWN}/sermon/{STREAM}/"  # what reads it at the old address goes on working
    assert json.loads((dist / "inside" / "pages.json").read_text(encoding="utf-8"))[0]["canonical"] == f"{OWN}/"
    assert site.live.unfit(dist) == "" and site.live.address() == OWN
    # An address of GitHub's own has a folder in it, which is not part of the page's place.
    text = (make(site, capsys, INSIDE.replace("https://sermons.example.org", "https://grace.github.io/sermons") + "moved = true\n") / "404.html").read_text(encoding="utf-8")
    assert 'var base = "/sermons/"' in text


@pytest.mark.parametrize("lines, says", [
    ('moved = true\n', "does not say where the pages are now"),
    ('inside = "https://gracechapel.example"\n', "the place in the church's own website"),
    ('inside = "http://gracechapel.example/sermons"\n', "the place in the church's own website"),
    ('inside = "https://sermons.example.org/x?y=1"\n', "the place in the church's own website"),
])
def test_a_place_that_cannot_be_is_said_before_a_save(church, capsys, lines, says):
    church.write("config/make-website.toml", SITE + 'made_by = "agent"\n' + lines)
    code, said = church.kit("check", capsys=capsys)
    assert code != 0 and says in said, said


def test_a_churchs_own_template_is_taken_out_of_its_frame_too(site, capsys):  # noqa: F811
    site.write("church.toml", 'schema = 3\n\n[church]\nname = "Grace Chapel"\ntimezone = "America/Chicago"\n')
    site.write("design/design.toml", '[website]\ntemplates = "design/website/templates"\n')
    site.write("design/website/map.pdf", "a map")
    site.write("design/website/style.css", (tool_file("make-website", "inside").HERE / "static" / "style.css").read_text(encoding="utf-8"))
    site.write("design/website/templates/topics.html", '{% extends "base.html" %}{% block hero %}<h1 class=\'ours wide\'>Ours</h1>{% endblock %}'
               '{% block main %}<p id="ours">x</p><a href="#ours">y</a>{% endblock %}{% block scripts %}<script>1</script>{% endblock %}')
    site.settings.settings.cache_clear()
    inside = make(site, capsys, INSIDE) / "inside"
    page = "".join((inside / "pages" / "topics" / f"{n}.html").read_text(encoding="utf-8") for n in ("top", "main"))
    assert "<h1 class='ck-ours ck-wide'>Ours</h1>" in page and '<p id="ck-ours">x</p><a href="#ck-ours">y</a>' in page
    assert {p.name for p in (inside / "files" / "assets").iterdir()} == {"map.pdf", "ck.css", "ck-search.js", "ck-sermon.js", "ck-search.json"}
    site.write("design/website/templates/topics.html", "<html><body>alone</body></html>")
    code, said = site.kit("make", "website", "--quick", capsys=capsys)
    assert code != 0 and "topics/index.html" in said and "cannot be taken out of its frame" in said, said


# --- Arriving -------------------------------------------------------------------------------


class Host:
    """The church's own website, and its host's build hook."""

    def __init__(self):
        self.made, self.called, self.answers, here = None, 0, (200, b'{"success": true}'), self

        class Answer(BaseHTTPRequestHandler):
            def do_GET(self):
                status, body = (200, here.made) if here.made else (404, b"")
                self.send_response(status)
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                here.called += 1
                status, body = here.answers
                self.send_response(status)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Answer)
        self.address = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()


@pytest.fixture
def parent(public, monkeypatch):  # noqa: F811
    church = public
    church.write("config/make-website.toml", SENT + f'inside = "{OWN}"\n')
    church.tools.config.cache_clear()
    church.host = Host()
    there = church.live.there
    monkeypatch.setattr(church.live, "in_the_churchs_own", lambda: OWN)

    def asked(url=""):
        if url != OWN:
            return there(url)
        monkeypatch.setattr(church.live, "in_the_churchs_own", lambda: church.host.address)
        try:
            return there(church.host.address)
        finally:
            monkeypatch.setattr(church.live, "in_the_churchs_own", lambda: OWN)

    monkeypatch.setattr(church.live, "there", asked)
    church.building = church.providers.module(church.providers.get("church-website"))
    yield church
    church.host.server.shutdown()
    church.host.server.server_close()


def sent(church) -> bytes:
    return git(church.hub, "show", "site:inside/files/made.json").encode()


def hook(church, monkeypatch):
    church.write("config/church-website.toml", 'way = "hook"\n')
    church.providers.config.cache_clear()
    monkeypatch.setenv("CHURCH_WEBSITE_HOOK", "https://host.example/hook/a-secret-part")
    real = church.building.urllib.request.urlopen
    monkeypatch.setattr(church.building.urllib.request, "urlopen", lambda request, **more: real(
        church.building.urllib.request.Request(church.host.address, data=b"", method="POST"), timeout=5) if getattr(request, "full_url", "").startswith("https://host.example") else real(request, **more))


@needs_git
def test_a_build_is_started_by_the_hook_until_the_website_has_the_pages(parent, capsys, monkeypatch):
    church = parent
    assert "NOBODY STARTS A BUILD" in put(church, capsys)  # said, and no fault: somebody may build it by hand
    assert {"inside/site.json", "inside/files/made.json", "CNAME"} <= files(church) and git(church.hub, "show", "site:CNAME") == "sermons.gracechapel.example"
    hook(church, monkeypatch)
    said = put(church, capsys)  # nothing new is sent, and still the website does not have them
    assert "nothing was sent" in said and "the host was told to build" in said and church.host.called == 1
    church.host.made = sent(church)
    assert "has these pages already" in put(church, capsys) and church.host.called == 1


@needs_git
def test_a_build_that_is_not_started_is_said_and_names_who_is_still_up_there(parent, capsys, monkeypatch):
    church = parent
    hook(church, monkeypatch)
    put(church, capsys)
    church.host.made = sent(church)
    assert church.kit("set", "2026-03-15-the-vine", "public", "false", capsys=capsys)[0] == 0
    assert church.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    church.host.answers = (404, b"")
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "no build of the church's own website was started" in said and "STILL UP THERE" in said and "The Vine" in said, said
    assert "answered 404" in said and "a-secret-part" not in said
    assert not any("the-vine" in f for f in files(church))  # it is off the public repository all the same
    _, shown = church.kit("show", "2026-03-15-the-vine", capsys=capsys)
    assert "in the church's own website: yes" in shown and "is built again: it is to come off" in shown, shown
    # Again, with nothing new to send: it is tried again, and still named. A host may also say no in words.
    church.host.answers = (200, b'{"success": false}')
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "started nothing" in said and "The Vine" in said
    church.host.answers = (200, b"")
    code, said = church.kit("send", "website", capsys=capsys)
    assert code == 0 and "The Vine" in said and "told to build" in said
    church.host.made = None  # and where it cannot be asked, that is said
    code, said = church.kit("send", "website", capsys=capsys)
    assert code == 0 and "may still be up there" in said
    monkeypatch.delenv("CHURCH_WEBSITE_HOOK")
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "CHURCH_WEBSITE_HOOK" in said


@needs_git
def test_a_build_is_started_by_a_tag_and_only_where_something_listens(parent, capsys, monkeypatch, tmp_path):
    church, theirs = parent, parent.hub.parent / "website.git"
    begin(theirs, "--bare")
    git(theirs, "config", "http.receivepack", "true")
    work = tmp_path / "work"
    begin(work)
    (work / "index.html").write_text("ours")
    git(work, "add", ".")
    git(work, "commit", "-q", "-m", "Ours")
    git(work, "push", "-q", str(theirs), "HEAD:refs/heads/main")
    git(theirs, "symbolic-ref", "HEAD", "refs/heads/main")
    church.write("config/church-website.toml", 'way = "key"\nrepository = "grace-chapel/website"\n')
    church.providers.config.cache_clear()
    monkeypatch.setenv("CHURCH_WEBSITE_KEY", "a key")

    def by_key(place):  # over the web here, where the key goes over ssh
        monkeypatch.setenv("WEBSITE_TOKEN", OPENS)
        place._by_token()
        place.address = f"{church.web.address}{place.name}.git"

    monkeypatch.setattr(church.building.Place, "_by_key", by_key)
    assert church.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "listens" in said and "The pages were sent" in said and git(theirs, "tag") == "", said
    (work / ".github" / "workflows").mkdir(parents=True)
    (work / ".github" / "workflows" / "sermons.yml").write_text("on:\n  push:\n    tags: [sermon-pages]\n")
    git(work, "add", ".")
    git(work, "commit", "-q", "-m", "It listens")
    git(work, "push", "-q", str(theirs), "HEAD:refs/heads/main")
    main = git(theirs, "rev-parse", "main")
    code, said = church.kit("provider", "church-website", "--check", capsys=capsys)
    assert code == 0 and "no build was started" in said and git(theirs, "tag") == "", said
    code, said = church.kit("send", "website", capsys=capsys)
    assert code == 0 and "GitHub was told to build grace-chapel/website" in said, said
    first = git(theirs, "rev-parse", "sermon-pages")
    assert git(theirs, "rev-parse", "sermon-pages^{commit}") == main == git(theirs, "rev-parse", "main") and first != main
    import time
    time.sleep(1.1)  # a tag has its second in it
    assert church.kit("send", "website", capsys=capsys)[0] == 0
    assert git(theirs, "rev-parse", "sermon-pages") != first and git(theirs, "rev-parse", "main") == main


@needs_git
@needs_keygen
def test_the_set_up_makes_the_key_to_the_churchs_own_website_and_leaves_that_alone(account, capsys, tmp_path):  # noqa: F811
    church, there = account, account.account
    church.write("config/make-website.toml", SENT + f'inside = "{OWN}"\nmoved = true\n')
    church.write("config/church-website.toml", 'way = "key"\nrepository = "grace-chapel/website"\n')
    church.providers.config.cache_clear()
    church.tools.config.cache_clear()
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code != 0 and "grace-chapel/website" in said and "cannot see it" in said, said
    there.repos["grace-chapel/website"] = {"private": True, "size": 3, "pages": None, "keys": []}
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code == 0 and "make a key that opens grace-chapel/website" in said and there.did == [], said
    there.secrets.add(("grace-chapel/church-kit", "WEBSITE_DEPLOY_KEY"))
    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code == 0, said
    assert [(k["title"], k["read_only"]) for k in there.repos["grace-chapel/website"]["keys"]] == [("ChurchKit: the sermon pages are new", False)]
    assert (tmp_path / "secret").read_text().startswith("CHURCH_WEBSITE_KEY grace-chapel/church-kit\n-----BEGIN OPENSSH PRIVATE KEY-----")
    assert [d for d in there.did if "/website" in d] == ["POST /repos/grace-chapel/website/keys"]
    # The address that GitHub serves stays the old one, whose pages lead on.
    assert there.repos["grace-chapel/sermons"]["pages"]["cname"] == "sermons.gracechapel.example" == git(church.hub, "show", "site:CNAME")
    there.secrets.add(("grace-chapel/church-kit", "CHURCH_WEBSITE_KEY"))
    assert "grace-chapel/website" not in church.kit("setup", "website", capsys=capsys)[1]


def test_a_folder_gets_them_too(parent, capsys, monkeypatch, tmp_path):
    church, to = parent, tmp_path / "served"
    to.mkdir()
    monkeypatch.setenv("FOLDER_PATH", str(to))
    church.write("config/folder.toml", 'way = "copy"\n')
    church.providers.config.cache_clear()
    assert "NOBODY STARTS A BUILD" in put(church, capsys, "--to", "folder")
    assert (to / "made.json").read_bytes() == (to / "inside" / "files" / "made.json").read_bytes() and "since" in (to / "made.json").read_text()
