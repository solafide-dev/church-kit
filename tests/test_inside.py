"""The sermon pages inside the church's own website: made without a frame and with names of their
own, sent beside the website that stands alone, and the old address leading on once they have moved."""

import json
import re
import shutil
import subprocess
import sys
import threading
import time
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from conftest import begin, git, needs_git, tool_file
from test_build import AUDIO, SITE, STREAM, site  # noqa: F401
from test_sending import OPENS, SITE as SENT, URL, account, files, needs_keygen, public, put  # noqa: F401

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
    assert json.loads(both["inside/files/made.json"]) == {"for": "inside", **json.loads(both["made.json"])}  # and so the one is not taken for the other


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
    ('inside = "https://sermons.example.org/sermons"\nmoved = true\n', "would then lead to itself without end"),
    ('inside = "https://Sermons.example.org:443/sermons/"\n', "would then lead to itself without end"),
    ('inside = "https://www.sermons.example.org/sermons"\n', "would then lead to itself without end"),
    ('inside = "https://gracechapel.example/.."\n', "in plain letters and digits"),
    ('inside = "https://gracechapel.example/predigten-f\u00fcr"\n', "in plain letters and digits"),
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
        self.pages, self.away = {}, False  # its pages by their address below the place; and whether it lets nobody ask
        self.leads, self.slow, self.old = {}, 0, lambda path: None  # where an address leads (or every one: "*"); how long it takes; and the old website

        class Answer(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path.startswith("/old/"):
                    found = here.old(self.path[5:])
                    self.send_response(200 if found is not None else 404)
                    self.end_headers()
                    return self.wfile.write(found or b"")
                time.sleep(here.slow if self.path != "/made.json" else 0)
                if to := here.leads.get(self.path, here.leads.get("*")):
                    self.send_response(302)
                    self.send_header("Location", to.replace("{path}", self.path))
                    return self.end_headers()
                found = here.made if self.path == "/made.json" else here.pages.get(self.path)
                status, body = (503, b"") if here.away else (200, found) if found else (404, b"")
                self.send_response(status)
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                here.called += 1
                status, body = here.answers
                self.send_response(status)
                if status == 302:
                    self.send_header("Location", "/sign-in")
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
    ask = church.live.ask
    monkeypatch.setattr(church.live, "ask", lambda url: ask(url.replace(OWN, church.host.address).replace(URL, church.host.address + "/old")))

    def old(path):  # what is in the public repository, as GitHub serves it
        done = subprocess.run(["git", "--git-dir", str(church.hub), "show", f"site:{path}{'index.html' if not path or path.endswith('/') else ''}"], capture_output=True)
        return None if done.returncode else done.stdout

    church.host.old = old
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
    real, web = church.building._call, church.building.urllib.request
    monkeypatch.setattr(church.building, "_call", lambda request: real(web.Request(church.host.address + "/hook/a-secret-part", data=b"", method="POST")))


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
    church.host.away = True  # and where it cannot be asked, that is said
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
    time.sleep(1.1)  # a tag has its second in it
    assert church.kit("send", "website", capsys=capsys)[0] == 0
    assert git(theirs, "rev-parse", "sermon-pages") != first and git(theirs, "rev-parse", "main") == main


@needs_git
@needs_keygen
def test_the_set_up_makes_the_key_to_the_churchs_own_website_and_leaves_that_alone(account, capsys, monkeypatch, tmp_path):  # noqa: F811
    church, there = account, account.account
    church.write("config/make-website.toml", SENT + f'inside = "{OWN}"\nmoved = true\n')
    church.write("config/church-website.toml", 'way = "key"\nrepository = "grace-chapel/website"\n')
    church.providers.config.cache_clear()
    church.tools.config.cache_clear()
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code != 0 and "grace-chapel/website" in said and "cannot see it" in said, said
    there.repos["grace-chapel/website"] = {"private": True, "size": 3, "pages": None, "keys": []}
    monkeypatch.setattr(church.live, "ask", lambda url: '<div class="ck ck-top" data-ck-page="/">')  # the pages are there already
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
    assert json.loads((to / "inside" / "files" / "made.json").read_text()) == {"for": "inside", **json.loads((to / "made.json").read_text())} and "since" in (to / "made.json").read_text()


def test_a_place_beside_the_old_one_at_the_same_host_is_let_through():
    wrong = tool_file("make-website", "inside").wrong
    assert wrong("https://grace.github.io/website/sermons", True, "https://grace.github.io/sermons") == ""
    assert wrong("https://grace.github.io/sermons-new", True, "https://grace.github.io/sermons") == ""  # its name begins the same, and it is not below it
    assert "without end" in wrong("https://grace.github.io/sermons/new", True, "https://grace.github.io/sermons/")


@needs_git
@pytest.mark.parametrize("address", [
    "https://host.example/hook/ a-secret-part", "https://host.example/hook/x\nhttps://host.example/hook/a-secret-part", "https://host.example:a-secret-part/x",
    "https://host.example/hook/\u2013a-secret-part", "https://[a-secret-part/x", "https://u:a-secret-part@/x", "https://a-secret-part.invalid/x"])
def test_no_message_has_the_hooks_address_in_it(parent, capsys, monkeypatch, address):
    church = parent
    church.write("config/church-website.toml", 'way = "hook"\n')
    church.providers.config.cache_clear()
    monkeypatch.setenv("CHURCH_WEBSITE_HOOK", address)
    said = []
    with pytest.raises(SystemExit) as stop:
        church.making._built(OWN, said.append)
    assert "no build of the church's own website was started" in str(stop.value) and "a-secret-part" not in str(stop.value) + "".join(said)
    # And what nobody thought of: an error whose own words have the address in them.
    monkeypatch.setenv("CHURCH_WEBSITE_HOOK", "https://host.example/hook/a-secret-part")

    def broken(*_, **__):
        raise RuntimeError("https://host.example/hook/a-secret-part")

    for where in ("_call", "hook_building_start"):
        monkeypatch.setattr(church.building, where, broken)
        with pytest.raises(SystemExit) as stop:
            church.making._built(OWN, said.append)
        assert "RuntimeError" in str(stop.value) and "a-secret-part" not in str(stop.value)


@needs_git
def test_a_hook_that_leads_elsewhere_started_nothing(parent, capsys, monkeypatch):
    church = parent
    hook(church, monkeypatch)
    church.host.answers, church.host.pages["/sign-in"] = (302, b""), b"<h1>Sign in</h1>"
    assert church.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "with a redirect" in said and "was told to build" not in said and "a-secret-part" not in said and church.host.called == 1, said


@needs_git
@pytest.mark.parametrize("workflow, does", [
    ("on:\n  push:\n    tags: [sermon-pages]\n", True),
    ("on:\n  push:\n    branches: [main]\n    tags:\n    - 'v*'\n    - \"sermon-pages\"  # ours\n  workflow_dispatch:\n", True),
    ("'on': {push: {branches: [main], tags: ['sermon-*']}}\n", True),
    ("on:\n  push: {tags: sermon-pages}\n", True),
    ("on:\n  push:\n    tags: ['**', '!sermon-pages']\n", False),
    ("on:\n  push:\n    # tags: [sermon-pages]\n    tags: [v1]\n", False),
    ("on:\n  push:\n    tags-ignore: [sermon-pages]\n", False),
    ("on:\n  push:\n    branches: [sermon-pages]\n", False),
    ("on:\n  push:\n    branches: [main]\n  workflow_dispatch:\njobs:\n  build:\n    steps:\n      - run: rm -rf sermon-pages && git clone --quiet https://github.com/OWNER/sermons sermon-pages\n", False),
    ("name: sermon-pages\non: [push]\njobs:\n  push:\n    tags: [sermon-pages]\n", False),
])
def test_what_listens_for_the_tag(parent, workflow, does):
    assert parent.building.listens(workflow) is does


def test_the_workflow_in_the_guide_listens(parent):
    guide = (tool_file("make-website", "inside").HERE / "docs" / "inside.md").read_text(encoding="utf-8")
    first, second = re.findall(r"```yaml\n(.*?)```", guide, re.S)
    assert parent.building.listens(first) and not parent.building.listens(second)


def built(church, web, lines) -> None:
    """The church's own website, built by the lines of the guide in a folder that is kept from one build to the next."""
    web.mkdir(exist_ok=True)
    shutil.rmtree(web / "inside", ignore_errors=True)
    subprocess.run(f"git --git-dir={church.hub} archive site inside | tar -x -C {web}", shell=True, check=True)
    (web / "build.py").write_text("def my_layout(page, site, top, main):\n    return top + main\n" + lines, encoding="utf-8")
    subprocess.run([sys.executable, "build.py"], cwd=web, check=True)
    there = web / "public" / "sermons"
    church.host.made = (there / "made.json").read_bytes()
    church.host.pages = {"/" + p.parent.relative_to(there).as_posix().removeprefix(".") + "/" * (p.parent != there): p.read_bytes() for p in there.rglob("index.html")}


@needs_git
def test_the_lines_of_the_guide_take_a_page_away_and_one_that_is_kept_is_named(parent, capsys, monkeypatch, tmp_path):
    church = parent
    guide = (tool_file("make-website", "inside").HERE / "docs" / "form.md").read_text(encoding="utf-8")
    lines = re.search(r"```python\n(.*?)```", guide, re.S)[1]
    hook(church, monkeypatch)
    put(church, capsys)
    built(church, tmp_path / "web", lines)
    built(church, tmp_path / "keeps", lines)
    vine = "/sermon/2026-03-15-the-vine/"
    assert vine in church.host.pages and (tmp_path / "web" / "public" / "sermons" / "assets" / "ck.css").is_file()
    assert church.kit("set", "2026-03-15-the-vine", "public", "false", capsys=capsys)[0] == 0
    put(church, capsys)
    built(church, tmp_path / "web", lines)
    assert vine not in church.host.pages and "has these pages already" in put(church, capsys)
    assert "in the church's own website: no" in church.kit("show", "2026-03-15-the-vine", capsys=capsys)[1]
    # A website that was built some other way, and only adds: it says that it has the newest, and is not believed.
    adds = lines.replace("shutil.rmtree(sermons)", "pass").replace('"files", sermons)', '"files", sermons, dirs_exist_ok=True)')
    assert adds != lines
    built(church, tmp_path / "keeps", adds)
    assert vine in church.host.pages
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "STILL UP" in said and "The Vine" in said and "kept an old one" in said, said
    assert "in the church's own website: yes, though it is not to be" in church.kit("show", "2026-03-15-the-vine", capsys=capsys)[1]


VINE_PAGE = b'<main><div class="ck ck-top" data-ck-page="/sermon/2026-03-15-the-vine/">'


@needs_git
def test_going_back_to_before_is_not_done_until_the_pages_are_gone(parent, capsys, monkeypatch):
    church = parent
    hook(church, monkeypatch)
    put(church, capsys)
    church.host.made, church.host.called = sent(church), 0
    church.write("config/make-website.toml", SENT)
    church.tools.config.cache_clear()
    assert church.kit("set", "2026-03-15-the-vine", "public", "false", capsys=capsys)[0] == 0
    assert church.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    for _ in range(2):  # the second time nothing new is sent, and it is said again
        code, said = church.kit("send", "website", capsys=capsys)
        assert code != 0 and "The website was sent" in said and OWN in said and "The Vine" in said and "Take them out" in said and church.host.called == 0, said
        assert not any(f.startswith("inside/") or "the-vine" in f for f in files(church))
    church.host.pages["/sermon/2026-03-15-the-vine/"] = VINE_PAGE
    assert f"yes, at {OWN}/sermon/2026-03-15-the-vine/" in church.kit("show", "2026-03-15-the-vine", capsys=capsys)[1]
    church.host.away = True
    code, said = church.kit("send", "website", capsys=capsys)
    assert code == 0 and "could not be asked: look" in said, said
    church.host.away, church.host.made, church.host.pages = False, None, {}
    code, said = church.kit("send", "website", capsys=capsys)
    assert code == 0 and OWN not in said and church.live.left(church.home / "dist") == [], said
    assert church.kit("set", "2026-03-15-the-vine", "public", "true", capsys=capsys)[0] == 0
    put(church, capsys)
    assert "left" not in json.loads(git(church.hub, "show", "site:made.json"))


@needs_git
def test_a_sermon_still_up_where_nobody_starts_builds_fails_the_run(parent, capsys):
    church = parent
    put(church, capsys)
    church.host.made = sent(church)
    assert church.kit("set", "2026-03-15-the-vine", "public", "false", capsys=capsys)[0] == 0
    assert church.kit("make", "website", "--quick", capsys=capsys)[0] == 0
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "NOBODY STARTS A BUILD" in said and "STILL UP THERE" in said and "The Vine" in said, said
    assert not any("the-vine" in f for f in files(church))


@needs_git
@pytest.mark.parametrize("to", ["github-pages", "folder"])
def test_the_old_address_leads_nowhere_until_the_pages_are_there(parent, capsys, monkeypatch, tmp_path, to):
    church, served = parent, tmp_path / "served"
    served.mkdir()
    monkeypatch.setenv("FOLDER_PATH", str(served))
    church.write("config/folder.toml", 'way = "copy"\n')
    church.providers.config.cache_clear()
    page = lambda: (served / "index.html").read_text(encoding="utf-8") if to == "folder" else git(church.hub, "show", "site:index.html")

    def turn(moved, more=""):
        church.write("config/make-website.toml", SENT + f'inside = "{OWN}"\nmoved = {moved}\n{more}')
        church.tools.config.cache_clear()
        assert church.kit("make", "website", "--quick", capsys=capsys)[0] == 0
        return church.kit("send", "website", "--to", to, capsys=capsys)

    code, said = turn("true")  # also by the first website that is sent: one from before 0.8 says nothing of itself
    assert code != 0 and "HAVE NOT MOVED" in said and "moved = false" in said and "location.replace" not in page(), said
    church.host.pages["/"] = b"<h1>Every address of ours says this</h1>"  # a website that answers 200 to everything
    assert turn("true")[0] != 0 and "location.replace" not in page()
    church.host.pages["/"] = b'<main><div class="ck ck-top" data-ck-page="/">'  # the pages are there, without made.json
    code, said = turn("true")
    assert code == 0 and "location.replace" in page(), said
    church.host.pages = {}  # away for an hour, after the move: nothing is held up by that
    code, said = turn("true")
    assert code == 0, said
    assert turn("false")[0] == 0 and "location.replace" not in page()
    church.host.away = True  # it does not let this machine ask: a person has to have looked
    code, said = turn("true")
    assert code != 0 and "could not be asked" in said and f'looked = "{OWN}"' in said and "location.replace" not in page(), said
    church.host.away = False  # and what a person says does not stand against an answer
    assert turn("true", f'looked = "{OWN}"\n')[0] != 0 and "location.replace" not in page()
    church.host.away = True
    assert turn("true", f'looked = "{OWN}"\n')[0] == 0 and "location.replace" in page()


def test_the_passage_that_opens_takes_nothing_from_a_websites_plain_rules(site, capsys):  # noqa: F811
    inside = make(site, capsys, INSIDE) / "inside"
    line = next(row for row in (inside / "files" / "assets" / "ck.css").read_text(encoding="utf-8").splitlines() if "all: revert" in row)
    named = set(re.split(r"[,\s]+", re.search(r":is\((.*?)\)", line)[1]))
    drawn = set(re.findall(r"<([a-z][a-z0-9]*)", "".join(p.read_text(encoding="utf-8") for p in (inside / "pages").rglob("*.html"))))
    assert {"header", "footer"} <= drawn and drawn - named <= {"h1", "h2", "h3", "p", "a", "circle", "path"}, drawn - named


def test_a_control_character_in_a_sermon_is_no_fault_of_a_template(site, capsys):  # noqa: F811
    record = site.records.read(AUDIO)
    record["summary"] = "Before\x1eafter"
    site.records.save(record)
    inside = make(site, capsys, INSIDE) / "inside"
    assert "Before" in (inside / "pages" / "sermon" / AUDIO / "main.html").read_text(encoding="utf-8")
    assert not any("[cut " in p.read_text(encoding="utf-8") for p in inside.rglob("*.html"))


def test_the_guide_says_what_is_text_and_what_is_html():
    guide = (tool_file("make-website", "inside").HERE / "docs" / "form.md").read_text(encoding="utf-8")
    assert "Everything in `site.json`, `pages.json` and `sermons.json` is plain text" in guide


def config(church, more=""):
    church.write("config/make-website.toml", SENT + f'inside = "{OWN}"\n{more}')
    church.tools.config.cache_clear()


def send(church, capsys):
    return church.kit("make", "website", "--quick", capsys=capsys)[0] or church.kit("send", "website", capsys=capsys)


@needs_git
def test_a_place_that_leads_to_the_old_website_does_not_have_the_pages(parent, capsys, monkeypatch):
    church = parent
    hook(church, monkeypatch)
    church.host.leads["*"] = "/old{path}"
    put(church, capsys)
    code, said = send(church, capsys)
    assert code == 0 and "has these pages already" not in said and "There are no sermon pages there now" in said and church.host.called == 2, said
    shown = church.kit("show", "2026-03-15-the-vine", capsys=capsys)[1]
    assert "in the church's own website: no. There are no sermon pages" in shown and "another place" in shown, shown
    config(church, f'moved = true\nlooked = "{OWN}"\n')
    code, said = send(church, capsys)
    assert code != 0 and "HAVE NOT MOVED" in said and "location.replace" not in git(church.hub, "show", "site:index.html"), said
    # Back to before, with the short address leading to the old website so that links to it live on: nothing is up there.
    church.write("config/make-website.toml", SENT)
    church.tools.config.cache_clear()
    code, said = send(church, capsys)
    assert code == 0 and "STILL UP" not in said, said
    assert "left" not in json.loads(git(church.hub, "show", "site:made.json"))


@needs_git
def test_the_old_websites_own_word_is_not_taken_for_the_new_places(parent, capsys):
    """Also where nothing says that the answer came from elsewhere, such as a host that fetches the old website itself."""
    church = parent
    put(church, capsys)
    church.host.made, church.host.pages["/"] = church.host.old("made.json"), church.host.old("")
    assert church.live.has_pages(OWN)[0] is False
    church.host.made = sent(church)
    assert church.live.has_pages(OWN)[0] is True


@pytest.mark.parametrize("asked, came, same", [
    ("https://church.example/sermons/", "https://www.church.example/sermons/", True), ("https://church.example/sermons", "https://church.example/sermons/", True),
    ("https://church.example/sermons/", "http://church.example/sermons/index.html", True), ("https://www.church.example/sermons/", "https://church.example:443/sermons/", True),
    ("https://church.example/sermons/", "https://sermons.church.example/", False), ("https://church.example/sermons/made.json", "https://sermons.church.example/made.json", False),
    ("https://church.example/sermons/sermon/x/", "https://church.example/sermons/", False), ("https://church.example/sermons/", "https://church.example/", False),
    ("https://church.example/sermons/", "https://church.example:8443/sermons/", False), ("https://church.example/sermons/", "https://church.example.other.example/sermons/", False),
])
def test_which_answers_come_from_the_place_itself(church, asked, came, same):
    assert church.live._same_place(asked, came) is same


@needs_git
def test_a_redirect_within_the_website_is_followed_and_one_in_a_ring_is_no_page(parent, capsys):
    church = parent
    put(church, capsys)
    church.host.made = sent(church)
    church.host.pages["/real"] = b'data-ck-page="/"'
    church.host.leads["/x"] = "/x/"
    church.host.pages["/x/"] = b"here"
    assert church.live.ask(f"{OWN}/x") == "here"
    church.host.leads["/"] = "/"
    assert church.live.serves(OWN) is False
    church.host.leads["/"] = "/real"
    assert church.live.serves(OWN) is False


@needs_git
def test_a_website_that_shows_its_sermons_page_for_everything_keeps_no_sermon_up(parent, capsys, monkeypatch):
    church, vine = parent, "/sermon/2026-03-15-the-vine/"
    hook(church, monkeypatch)
    assert church.kit("set", "2026-03-15-the-vine", "public", "false", capsys=capsys)[0] == 0
    put(church, capsys)
    church.host.made = sent(church)
    church.host.pages["/"] = church.host.pages[vine] = b'<div class="ck ck-top" data-ck-page="/">'
    code, said = send(church, capsys)
    assert code == 0 and "has these pages already" in said, said
    church.host.pages[vine] = b"<div class=ck data-ck-page=/sermon/2026-03-15-the-vine/>"  # made small by its host, and still that page
    code, said = send(church, capsys)
    assert code != 0 and "STILL UP" in said and "The Vine" in said, said


@needs_git
def test_a_refused_move_lets_everything_else_through(parent, capsys, monkeypatch):
    church, there = parent, lambda path: git(church.hub, "show", f"site:{path}")
    hook(church, monkeypatch)
    put(church, capsys)
    config(church, "moved = true\n")
    assert church.kit("set", "2026-03-15-the-vine", "public", "false", capsys=capsys)[0] == 0
    church.sermon("2026-03-22-the-way", title="The Way", date="2026-03-22", places={"youtube": {"id": "way12345678", "url": "https://www.youtube.com/watch?v=way12345678"}})
    church.host.called = 0
    code, said = send(church, capsys)
    assert code != 0 and "The website was sent" in said and "HAVE NOT MOVED" in said and "moved = false" in said, said
    assert not any("the-vine" in f for f in files(church)) and "sermon/2026-03-22-the-way/index.html" in files(church)
    assert "moved" not in json.loads(there("made.json")) and json.loads(there("inside/pages.json"))[0]["canonical"] == f"{URL}/" and church.host.called == 1  # and the pages can get there
    # What was made, and may have been said yes to, is as it was; nothing is left lying about.
    assert json.loads(church.read("dist/made.json"))["moved"] is True and "location.replace" in church.read("dist/index.html")
    assert not list((church.home / "work" / "_kit").glob("aside-*"))
    shown = church.kit("show", "2026-03-22-the-way", capsys=capsys)[1]
    assert "at the old address, which does not lead on yet though `moved` is true: yes, as it is now" in shown and "in the church's own website: no. There are no sermon pages" in shown, shown
    assert ": no\n" in church.kit("show", "2026-03-15-the-vine", capsys=capsys)[1]
    assert church.kit("send", "website", capsys=capsys)[0] != 0  # each time, until somebody sees to it
    # A build that could not be started is said with it.
    church.host.answers = (404, b"")
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "HAVE NOT MOVED" in said and "answered 404" in said, said
    church.host.made, church.host.answers, church.host.pages["/"] = sent(church), (200, b""), b'data-ck-page="/"'
    code, said = church.kit("send", "website", capsys=capsys)
    assert code == 0 and "location.replace" in there("index.html"), said
    shown = church.kit("show", "2026-03-22-the-way", capsys=capsys)[1]
    assert "old address" not in shown and "in the church's own website: yes" in shown, shown


@needs_git
def test_a_host_that_does_not_exist_is_no_place_to_move_to(parent, capsys, monkeypatch):
    church, ask = parent, parent.live.ask
    put(church, capsys)

    def asked(url):
        if url.startswith(OWN):
            raise church.live.urllib.error.URLError("[Errno -2] Name or service not known")
        return ask(url)

    monkeypatch.setattr(church.live, "ask", asked)
    config(church, "moved = true\n")
    code, said = send(church, capsys)
    assert code != 0 and "Name or service not known" in said and f'looked = "{OWN}"' in said and "location.replace" not in git(church.hub, "show", "site:index.html"), said


@needs_git
def test_the_asking_has_an_end_and_what_was_not_asked_is_said(parent, capsys, monkeypatch):
    church = parent
    put(church, capsys)
    for n in range(20):
        church.sermon(f"2025-01-{n + 1:02d}-old", title=f"Old {n}", date=f"2025-01-{n + 1:02d}")
        record = church.records.read(f"2025-01-{n + 1:02d}-old")
        church.records.put(record, "public", False, by="person")
        church.records.save(record)
    monkeypatch.setattr(church.live, "ALTOGETHER", 1.0)
    monkeypatch.setattr(church.live, "PATIENCE", 3.0)
    church.host.slow = 5
    begun = time.monotonic()
    up, unasked = church.live.not_taken_down(OWN)
    assert time.monotonic() - begun < 3 and not up and len(unasked) == 20
    put(church, capsys)
    church.host.made = sent(church)
    code, said = church.kit("send", "website", capsys=capsys)
    assert code == 0 and "20 could not be asked about" in said and "Old 19" in said, said


@needs_git
def test_a_redirect_left_on_the_first_page_alone_holds_the_move(parent, capsys):
    church = parent
    put(church, capsys)
    church.host.made, church.host.leads["/"] = sent(church), "/old/"
    config(church, f'moved = true\nlooked = "{OWN}"\n')
    code, said = send(church, capsys)
    assert code != 0 and "the first page itself is another page, or leads to another place" in said and "location.replace" not in git(church.hub, "show", "site:index.html"), said
    church.host.leads, church.host.pages["/"] = {}, b'data-ck-page="/"'
    assert send(church, capsys)[0] == 0 and "location.replace" in git(church.hub, "show", "site:index.html")


@needs_git
def test_a_persons_word_is_for_the_address_it_was_said_of(parent, capsys):
    church = parent
    put(church, capsys)
    church.host.away = True
    config(church, 'moved = true\nlooked = "https://gracechapel.example/messages"\n')
    assert send(church, capsys)[0] != 0 and "location.replace" not in git(church.hub, "show", "site:index.html")
    config(church, f'moved = true\nlooked = "{OWN}/"\n')
    assert send(church, capsys)[0] == 0 and "location.replace" in git(church.hub, "show", "site:index.html")


@needs_git
def test_a_refused_move_that_was_cut_off_is_still_a_refused_move(parent, capsys):
    church = parent
    put(church, capsys)
    config(church, "moved = true\n")
    church.making.make("website", {"moved": False, "quick": True})  # what lies there when the machine stops half way
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "HAVE NOT MOVED" in said, said
