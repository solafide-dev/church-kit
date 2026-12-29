"""What was made is sent where it is needed: the website to a public repository of its own, by
each way in and by the Action, and a file to a folder. And the command that sets that up."""

import base64
import json
import os
import re
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

import conftest
from conftest import begin, git, needs_git, put_file

pytestmark = needs_git

URL = "https://sermons.gracechapel.example"
SITE = f'title = "Grace Chapel Sermons"\nurl = "{URL}"\n'
PLACES = {"youtube": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}}
OPENS = "a-token-that-opens"


class GitServer:
    """git over the web, as GitHub serves it: anyone may read, and a key is asked for to write."""

    def __init__(self, home: Path):
        self.asked, here = [], self

        class Answer(BaseHTTPRequestHandler):
            def do_GET(self):
                path, _, query = self.path.partition("?")
                signed = self.headers.get("Authorization") == "Basic " + base64.b64encode(f"x-access-token:{OPENS}".encode()).decode()
                here.asked.append(self.path)
                if "receive-pack" in self.path and not signed:
                    self.send_response(401)
                    self.send_header("WWW-Authenticate", 'Basic realm="here"')
                    self.end_headers()
                    return
                length = self.headers.get("Content-Length")
                body = self.rfile.read(int(length)) if length else b""
                if "chunked" in self.headers.get("Transfer-Encoding", ""):  # how git sends much at once
                    while size := int(self.rfile.readline(), 16):
                        body += self.rfile.read(size)
                        self.rfile.readline()
                    self.rfile.readline()
                    length = str(len(body))
                env = {**os.environ, "GIT_PROJECT_ROOT": str(home), "GIT_HTTP_EXPORT_ALL": "1", "PATH_INFO": path, "QUERY_STRING": query,
                       "REQUEST_METHOD": self.command, "CONTENT_TYPE": self.headers.get("Content-Type", ""), "CONTENT_LENGTH": length or "",
                       "REMOTE_USER": "church" if signed else "", "HTTP_CONTENT_ENCODING": self.headers.get("Content-Encoding", ""),
                       "GIT_PROTOCOL": self.headers.get("Git-Protocol", "")}
                out = subprocess.run(["git", "http-backend"], input=body, env=env, capture_output=True).stdout
                head, _, content = out.partition(b"\r\n\r\n")
                fields = dict(line.split(": ", 1) for line in head.decode().split("\r\n"))
                self.send_response(int(fields.pop("Status", "200").split()[0]))
                for name, value in fields.items():
                    self.send_header(name, value)
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)

            do_POST = do_GET

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Answer)
        self.address = f"http://127.0.0.1:{self.server.server_port}/"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()


@pytest.fixture
def public(church, tmp_path, monkeypatch):
    """A church with two sermons, and an empty public repository for its website."""
    home = tmp_path / "hub"
    church.hub = home / "grace-chapel" / "sermons.git"
    begin(church.hub, "--bare")
    git(church.hub, "config", "http.receivepack", "true")
    church.write("config/make-website.toml", SITE)
    church.write("config/github.toml", 'way = "token"\nrepository = "grace-chapel/church-kit"\n')
    church.write("config/github-pages.toml", 'way = "token"\nrepository = "grace-chapel/sermons"\n')
    church.sermon(places=PLACES)
    church.sermon("2026-03-15-the-vine", title="The Vine", date="2026-03-15", places=PLACES)
    church.web = GitServer(home)
    monkeypatch.setenv("WEBSITE_TOKEN", OPENS)
    church.pages = church.providers.module(church.providers.get("github-pages"))
    monkeypatch.setattr(church.pages, "SITE", church.web.address)
    yield church
    church.web.server.shutdown()
    church.web.server.server_close()


def files(church) -> set[str]:
    return set(git(church.hub, "ls-tree", "-r", "--name-only", "site").splitlines())


def put(church, capsys, *how) -> str:
    code, said = church.kit("make", "website", "--quick", capsys=capsys)
    assert code == 0, said
    code, said = church.kit("send", "website", *how, capsys=capsys)
    assert code == 0, said
    return said


def test_the_website_is_sent_whole_and_a_page_taken_down_is_gone(public, capsys, monkeypatch):
    church = public
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "has not been made yet" in said and "kit make website" in said
    assert "sent the website to grace-chapel/sermons" in put(church, capsys)
    there = files(church)
    assert {"index.html", "latest.json", "made.json", ".nojekyll", "README.md", "CNAME", "sermon/2026-03-15-the-vine/index.html"} <= there
    assert git(church.hub, "show", "site:CNAME") == "sermons.gracechapel.example"
    assert not {"church.toml", "data", "config"} & {p.split("/")[0] for p in there}
    first, made = git(church.hub, "rev-parse", "site"), json.loads(git(church.hub, "show", "site:made.json"))
    assert set(made["sermons"]) == {"2026-03-08-the-good-shepherd", "2026-03-15-the-vine"} and made["base"] == "/"

    # As it was: nothing is sent, though the search index would have other names.
    code, said = church.kit("make", "website", "--quick", capsys=capsys)
    church.write("dist/pagefind/new-name.txt", "x")
    code, said = church.kit("send", "website", capsys=capsys)
    assert code == 0 and "nothing was sent" in said and git(church.hub, "rev-parse", "site") == first

    # One sermon changes, and one comes off: what is there is one saved change, with nothing before it.
    monkeypatch.setattr(church.records, "now", lambda: "2031-01-01T00:00:00+00:00")
    assert church.kit("set", "2026-03-15-the-vine", "hidden", "true", capsys=capsys)[0] == 0
    church.sermon("2026-03-22-the-way", title="The Way", date="2026-03-22", places=PLACES)
    put(church, capsys)
    assert "sermon/2026-03-15-the-vine/index.html" not in files(church) and "sermon/2026-03-22-the-way/index.html" in files(church)
    assert git(church.hub, "rev-list", "--count", "site") == "1"
    now = json.loads(git(church.hub, "show", "site:made.json"))["sermons"]
    assert now["2026-03-08-the-good-shepherd"] == made["sermons"]["2026-03-08-the-good-shepherd"]  # there since the first time
    assert now["2026-03-22-the-way"]["since"].startswith("2031")


def test_the_token_reaches_git_and_no_command_line_address_or_message(public, capsys, monkeypatch):
    church, seen, really = public, [], subprocess.run
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: (seen.append(a), really(*a, **k))[1])
    said = put(church, capsys)
    assert OPENS not in said + church.err + repr(seen) + "".join(church.web.asked)
    monkeypatch.setenv("WEBSITE_TOKEN", "one-that-has-run-out")
    church.sermon("2026-03-22-the-way", title="The Way", date="2026-03-22", places=PLACES)
    church.kit("make", "website", "--quick", capsys=capsys)
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "git could not reach grace-chapel/sermons (push)" in said and "run-out" not in said + repr(seen), said


def test_the_key_is_used_by_the_action_and_shown_only_to_github(public, capsys, monkeypatch, tmp_path):
    church = public
    held = json.dumps({"ssh_keys": ["ssh-ed25519 AAAAgithubs"]})
    (tmp_path / "meta").write_text(held)
    monkeypatch.setattr(church.pages, "META", (tmp_path / "meta").as_uri())
    monkeypatch.setattr(church.pages, "SSH", f"ssh://git@here{church.hub.parent.parent}/")
    # In place of ssh: it looks at what it was given, and runs git's other half here.
    log = tmp_path / "ssh.json"
    stand_in = tmp_path / "bin" / "ssh"
    stand_in.parent.mkdir()
    stand_in.write_text(f"""#!{sys.executable}
import json, os, stat, subprocess, sys
args = sys.argv[1:]
key = args[args.index("-i") + 1]
known = next(a for a in args if a.startswith("UserKnownHostsFile=")).split("=", 1)[1]
json.dump({{"key": open(key).read(), "mode": stat.S_IMODE(os.stat(key).st_mode), "where": key, "known": open(known).read(), "args": args}}, open({str(log)!r}, "w"))
sys.exit(subprocess.run(["sh", "-c", args[-1]]).returncode)
""")
    stand_in.chmod(0o755)
    monkeypatch.setenv("PATH", f"{stand_in.parent}{os.pathsep}{os.environ['PATH']}")
    code, said = church.kit("make", "website", "--quick", capsys=capsys)
    code, said = church.kit("send", "website", "--to", "github-pages", "--way", "key", capsys=capsys)
    assert code != 0 and "WEBSITE_DEPLOY_KEY" in said and "kit setup website --new-key --yes" in said  # what the Action prints with no secret
    key = "-----BEGIN MADE-UP KEY-----\nabc\n-----END MADE-UP KEY-----\n"
    monkeypatch.setenv("WEBSITE_DEPLOY_KEY", key.strip())  # a secret loses its last line's end
    code, said = church.kit("send", "website", "--to", "github-pages", "--way", "key", capsys=capsys)
    assert code == 0 and "index.html" in files(church), said
    given = json.loads(log.read_text())
    assert given["key"] == key and given["mode"] == 0o600 and given["known"] == "github.com ssh-ed25519 AAAAgithubs\n"
    assert "StrictHostKeyChecking=yes" in given["args"] and "abc" not in " ".join(given["args"]) and not Path(given["where"]).exists()
    # A key GitHub does not take, in GitHub's own words (the trial of 2026-12-24): what to do about it is said.
    works = stand_in.read_text()
    stand_in.write_text("#!/bin/sh\necho 'git@github.com: Permission denied (publickey).' >&2\nexit 255\n")
    code, said = church.kit("send", "website", "--way", "key", capsys=capsys)
    assert code != 0 and "did not take the key" in said and "kit setup website --new-key --yes" in said, said
    assert "First `churchkit pull` there, in a folder with nothing unsaved" in said  # the command sends the website too
    stand_in.write_text(works)
    # GitHub does not say which keys are its own: the church's key is shown to nobody.
    log.unlink()
    monkeypatch.setattr(church.pages, "META", (tmp_path / "gone").as_uri())
    code, said = church.kit("send", "website", "--way", "key", capsys=capsys)
    assert code != 0 and "shown to no one" in said and not log.exists()


def test_the_website_never_replaces_something_else(public, capsys, tmp_path):
    church = public
    there = tmp_path / "there"
    subprocess.run(["git", "clone", "-q", str(church.hub), str(there)], check=True, capture_output=True)
    (there / "letters.txt").write_text("somebody's")
    git(there, "add", "-A")
    git(there, "-c", "user.name=A", "-c", "user.email=a@example.org", "commit", "-qm", "Letters")
    git(there, "push", "-q", "origin", "HEAD:main")
    church.kit("make", "website", "--quick", capsys=capsys)
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "letters.txt" in said and "Nothing was sent" in said and git(church.hub, "ls-tree", "--name-only", "main") == "letters.txt"
    church.write("config/github-pages.toml", 'way = "token"\nrepository = "grace-chapel/church-kit"\n')
    church.providers.config.cache_clear()
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "the church's own repository" in said


def test_a_website_made_to_be_looked_at_elsewhere_is_not_sent(public, capsys):
    church = public
    assert church.kit("make", "website", "--quick", "--base", "/look/", capsys=capsys)[0] == 0
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "under /look/" in said and "without --base" in said
    church.write("config/make-website.toml", SITE.replace(URL, "https://grace-chapel.github.io/sermons"))
    church.tools.config.cache_clear()
    put(church, capsys)
    assert "CNAME" not in files(church) and '"/sermons/' in git(church.hub, "show", "site:index.html")


def test_a_flow_makes_and_sends_and_kit_show_says_when_it_is_live(public, capsys, tmp_path):
    church = public
    church.write("config/make-website.toml", SITE + 'made_by = "agent"\n')
    church.tools.config.cache_clear()
    flow = church.flow("weekly", 'title = "W"\nexpects = ["title"]\n[steps.website]\ntool = "make-website"\n'
                                 '[steps.live]\ntool = "send"\nwhat = "website"\nto = "github-pages"\nafter = ["website"]\n')
    assert church.flows.problems(flow) == [] and church.flows.cautions(flow) == []
    church.kit("join", "weekly", "2026-03-15-the-vine", capsys=capsys)
    code, said = church.kit("go", capsys=capsys)
    assert code == 0 and "sent the website" in said, said
    assert church.flows.finished(flow, church.records.read("2026-03-15-the-vine"))

    # The website itself is asked.
    import functools
    from http.server import SimpleHTTPRequestHandler

    served = tmp_path / "served"
    subprocess.run(["git", "clone", "-q", "-b", "site", str(church.hub), str(served)], check=True, capture_output=True)
    quiet = type("Quiet", (SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(quiet, directory=str(served)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    church.write("config/make-website.toml", SITE.replace(URL, f"http://127.0.0.1:{server.server_port}"))
    church.tools.config.cache_clear()
    vine = "2026-03-15-the-vine"
    assert re.search(r"live: yes, as it is now, since \d{4}-\d\d-\d\d at \d\d:\d\d", church.kit("show", vine, capsys=capsys)[1])
    church.kit("set", vine, "title", "The True Vine", capsys=capsys)
    assert "live: yes, as it was on" in church.kit("show", vine, capsys=capsys)[1]
    church.sermon("2026-03-22-the-way", title="The Way", date="2026-03-22", places=PLACES)
    assert "live: not yet" in church.kit("show", "2026-03-22-the-way", capsys=capsys)[1]
    # When it does not say, the line tells why.
    (served / "made.json").write_text("<html>This network does not allow that address</html>")
    assert re.search("live: not known: .* is not what the kit writes there", church.kit("show", vine, capsys=capsys)[1])
    (served / "made.json").unlink()
    assert re.search("live: not known: .* has no made.json .*older than 0.8", church.kit("show", vine, capsys=capsys)[1])
    quiet.send_head = lambda self: self.send_error(403)
    assert re.search("live: not known: .* answered 403 to this machine", church.kit("show", vine, capsys=capsys)[1])
    server.shutdown()
    server.server_close()
    code, said = church.kit("show", vine, capsys=capsys)
    assert code == 0 and re.search("live: not known: .* could not be reached from this machine .*refused", said) and "older than 0.8" not in said, said


def test_two_that_make_the_website_are_warned_of_and_the_action_does_as_the_church_chose(public, capsys, tmp_path):
    church = public
    flow = church.flow("weekly", 'title = "W"\nexpects = ["title"]\n[steps.live]\ntool = "send"\nwhat = "website"\nto = "github-pages"\n')
    assert "GitHub makes and sends it too" in church.flows.cautions(flow)[0]
    action = Path(church.flows.__file__).parent / "for_github.py"

    def does(private="true"):
        out = tmp_path / "out"
        out.write_text("")
        subprocess.run([sys.executable, "-I", str(action)], cwd=church.home, check=True, capture_output=True,
                       env={**os.environ, "GITHUB_OUTPUT": str(out), "PRIVATE": private})
        return out.read_text().strip()

    assert does() == "how=send"
    church.write("config/make-website.toml", SITE + 'made_by = "agent"\n')
    assert does() == "how=nothing"
    church.write("config/make-website.toml", SITE)
    church.write("config/github-pages.toml", "")
    assert does() == "how=nothing" and does("false") == "how=here"  # one on its way from before 0.8 is served as it was


@pytest.mark.parametrize("step, says", [
    ('what = "website"\nto = "the-moon"', "not a place anything can be sent to"),
    ('what = "title"\nto = "folder"', "a piece that is a file"), ('to = "folder"', "The setting 'what' is filled in"), ("", "What saves the church's work is `save`")])
def test_a_step_that_sends_is_checked(church, step, says):
    church.private.SINCE = 2  # the data has moved, so `send` has its one meaning
    flow = church.flow("weekly", f'title = "W"\nexpects = ["title", "video"]\n[steps.live]\ntool = "send"\n{step}\n')
    assert says in "\n".join(church.flows.problems(flow) + church.flows.unready(flow))


def test_a_file_is_copied_to_a_folder_and_nobody_elses_is_touched(church, capsys, tmp_path):
    office = tmp_path / "office"
    office.mkdir()
    church.write("config/folder.toml", f'path = "{office.as_posix()}"\n')
    record = church.sermon()
    work = church.records.work_folder(record)
    work.mkdir(parents=True)
    (work / "video.mp4").write_bytes(b"one")
    put_file(record, "video", {"file": "video.mp4"})
    church.records.save(record)
    send = ("send", "video", record["id"], "--to", "folder")
    code, said = church.kit(*send, capsys=capsys)
    assert code == 0 and (office / "2026-03-08-the-good-shepherd-video.mp4").read_bytes() == b"one", said
    (work / "video.mp4").write_bytes(b"two")
    assert church.kit(*send, capsys=capsys)[0] == 0 and (office / "2026-03-08-the-good-shepherd-video.mp4").read_bytes() == b"two"  # the kit's own is replaced
    (office / "2026-03-08-the-good-shepherd-video.mp4").write_bytes(b"theirs")
    code, said = church.kit(*send, capsys=capsys)
    assert code != 0 and "video.mp4" in said and (office / "2026-03-08-the-good-shepherd-video.mp4").read_bytes() == b"theirs"
    assert "Say where" in church.kit("send", "video", record["id"], capsys=capsys)[1]
    code, said = church.kit("send", "video", record["id"], "--to", "email", capsys=capsys)
    assert code != 0 and "made_to" in said
    church.write("config/email.toml", 'made_to = "the church office"\n')
    church.providers.config.cache_clear()
    code, said = church.kit("send", "video", record["id"], "--to", "email", capsys=capsys)
    assert code == 0 and "the church office" in said and "video.mp4" in said and "delivery.send" not in said


def test_the_old_names_go_on_until_the_data_is_moved_and_are_then_changed(church, capsys):
    church.write("data/kit.json", '{"format": 2}')
    church.write("config/sermon-index.toml", SITE)
    church.write("config/send.toml", 'message = "Saved: {title}"\n')
    church.write("church.toml", church.read("church.toml") + '\n[branding]\ntemplates = "products/sermon-index/templates"\n')
    flow = church.flow("weekly", 'title = "W"\nexpects = ["title"]\n[steps.publish]\ntool = "send"\nnote = "Ours."\n')
    church.write("data/sermons/2026-03-08-x.json", json.dumps({"id": "2026-03-08-x", "title": "X", "date": "2026-03-08", "places": PLACES}))
    assert flow.steps["publish"].tool == "save" and church.flows.problems(flow) == []
    assert church.tools.settings_for(church.tools.get("save"))["message"] == "Saved: {title}"
    assert church.tools.settings_for(church.tools.get("make-website"))["title"] == "Grace Chapel Sermons"
    assert [e for e in church.check.check().errors if "branding" not in e and "says format 2" not in e] == []
    code, said = church.kit("migrate", "--dry-run", capsys=capsys)
    assert "would: rename config/send.toml to config/save.toml" in said and (church.home / "config/send.toml").exists()
    assert church.kit("migrate", capsys=capsys)[0] == 0
    conftest._forget_the_kit()
    assert 'tool = "save"' in church.read("flows/weekly.toml") and 'note = "Ours."' in church.read("flows/weekly.toml")
    assert church.read("config/save.toml") == 'message = "Saved: {title}"\n' and church.read("config/make-website.toml") == SITE
    assert "tools/make-website/templates" in church.read("design/design.toml") and not (church.home / "config/sermon-index.toml").exists()  # the look is in design/ since 0.8
    before = {p: p.read_bytes() for p in church.home.rglob("*") if p.is_file()}
    assert "Nothing to move" in church.kit("migrate", capsys=capsys)[1]
    assert {p: p.read_bytes() for p in church.home.rglob("*") if p.is_file()} == before


# --- Setting the website up ------------------------------------------------------------------


class Account:
    """A church's organisation on GitHub: what the set-up asks for and changes."""

    def __init__(self, hub: Path):
        self.hub, self.did, self.secrets, here = hub, [], set(), self
        self.repos = {"grace-chapel/church-kit": {"private": False, "size": 9, "pages": {"cname": "sermons.gracechapel.example"}, "keys": []}}
        self.keys_allowed, self.certificate, self.once = False, False, {}

        class Answer(BaseHTTPRequestHandler):
            def do_GET(self):
                length = int(self.headers.get("Content-Length") or 0)
                payload = json.loads(self.rfile.read(length)) if length else None
                assert self.headers["Authorization"] == f"Bearer {OPENS}"
                if self.command != "GET":
                    here.did.append(f"{self.command} {self.path}")
                status, said = here.answer(self.command, self.path, payload)
                body = json.dumps(said).encode()
                self.send_response(status)
                if status == 301:
                    self.send_header("Location", said["to"])
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            do_POST = do_PATCH = do_PUT = do_DELETE = do_GET

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Answer)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def answer(self, method, path, payload):
        if path == "/users/grace-chapel":
            return 200, {"type": "Organization"}
        if path.startswith("/repositories/"):
            return 200, {"full_name": f"grace-chapel/{path.rpartition('/')[2]}"}
        if path == "/orgs/grace-chapel":
            if method == "PATCH":
                self.keys_allowed = payload["deploy_keys_enabled_for_repositories"]
            return 200, {"deploy_keys_enabled_for_repositories": self.keys_allowed}
        if path.startswith("/orgs/grace-chapel/repos?"):
            return 200, [{"full_name": name} for name in self.repos]
        if path == "/orgs/grace-chapel/repos":
            assert payload["private"] is False
            self.repos[f"grace-chapel/{payload['name']}"] = {"private": False, "size": 0, "pages": None, "keys": [], "homepage": payload["homepage"], "has_issues": payload["has_issues"]}
            begin(self.hub / "grace-chapel" / f"{payload['name']}.git", "--bare")
            git(self.hub / "grace-chapel" / f"{payload['name']}.git", "config", "http.receivepack", "true")
            return 201, {}
        name, rest = re.fullmatch(r"/repos/([^/]+/[^/]+)(.*)", path).groups()
        repo = self.repos.get(name)
        if repo is None and name in self.once:  # a name a repository had: GitHub leads on to it
            return 301, {"to": f"/repositories/{self.once[name]}"}
        if repo is None:
            return 404, {}
        hub = self.hub / f"{name}.git"
        if rest == "" and method == "PATCH" and "default_branch" in payload:
            git(hub, "symbolic-ref", "HEAD", f"refs/heads/{payload['default_branch']}")
            return 200, {}
        if rest == "/branches":
            return 200, [{"name": n} for n in git(hub, "for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()] if hub.is_dir() else []
        if rest.startswith("/git/refs/heads/") and method == "DELETE":
            assert git(hub, "symbolic-ref", "HEAD") != rest.removeprefix("/git/")  # GitHub refuses to take the default branch away
            git(hub, "update-ref", "-d", rest.removeprefix("/git/"))
            return 204, {}
        if rest == "" and method == "PATCH" and "homepage" in payload:
            repo["homepage"] = payload["homepage"]
            return 200, {}
        if rest == "" and method == "PATCH":
            self.repos[f"grace-chapel/{payload['name']}"] = self.repos.pop(name)
            if repo.get("homepage"):  # GitHub writes where it would serve the repository under its new name
                repo["homepage"] = f"https://grace-chapel.github.io/{payload['name']}/"
            self.once[name] = payload["name"]
            return 200, {}
        if rest == "":
            return 200, {"private": repo["private"], "size": repo["size"], "homepage": repo.get("homepage"), "has_issues": repo.get("has_issues", False)}
        if rest == "/keys" and method == "POST":
            if not self.keys_allowed:
                return 422, {"message": "Deploy keys are disabled for this repository"}
            assert payload["key"].startswith("ssh-ed25519 ")
            repo["keys"].append({"id": len(self.did), "title": payload["title"], "read_only": payload["read_only"]})
            return 201, repo["keys"][-1]
        if rest == "/keys":
            return 200, repo["keys"]
        if rest.startswith("/keys/"):
            repo["keys"] = [k for k in repo["keys"] if str(k["id"]) != rest.rpartition("/")[2]]
            return 200, {}
        if rest.startswith("/actions/secrets/"):
            return (200, {}) if (name, rest.rpartition("/")[2]) in self.secrets else (404, {})
        if rest.startswith("/contents/"):
            there = hub.is_dir() and subprocess.run(["git", "cat-file", "-e", f"HEAD:{rest.removeprefix('/contents/')}"], cwd=hub, capture_output=True).returncode == 0
            return (200, {"path": rest}) if there else (404, {})
        if rest == "/pages":
            if method == "GET":
                return (200, repo["pages"]) if repo["pages"] else (404, {})
            if (payload.get("cname") and any(r["pages"] and r["pages"].get("cname") == payload["cname"] for n, r in self.repos.items() if n != name)):
                return 400, {"message": "The custom domain is already taken."}
            if payload.get("https_enforced") and not self.certificate:
                return 404, {"message": "The certificate does not exist yet"}
            repo["pages"] = {**(repo["pages"] or {}), **payload}
            return 200, {}
        raise AssertionError((method, path))


@pytest.fixture
def account(public, tmp_path, monkeypatch):
    church = public
    church.write("config/github-pages.toml", "# Ours.\n")
    church.write("config/make-website.toml", "# Our own words.\n" + SITE + "\n[bible]\ndisplay = \"bsb\"\n")
    church.providers.config.cache_clear()
    church.tools.config.cache_clear()
    monkeypatch.delenv("WEBSITE_TOKEN")
    church.hub.rename(church.hub.with_name("unused.git"))
    church.account = Account(church.hub.parent.parent)
    code = church.providers.module(church.providers.get("github"))
    monkeypatch.setattr(code, "API", f"http://127.0.0.1:{church.account.server.server_port}")
    # GitHub's own program, for the two things it is used for.
    program = tmp_path / "bin" / "gh"
    program.parent.mkdir()
    program.write_text(f"""#!{sys.executable}
import pathlib, sys
if sys.argv[1:] == ["auth", "token"]:
    print({OPENS!r})
elif sys.argv[1:3] == ["secret", "set"]:
    pathlib.Path({str(tmp_path / "secret")!r}).write_text(sys.argv[3] + " " + sys.argv[5] + "\\n" + sys.stdin.read())
else:
    sys.exit(2)
""")
    program.chmod(0o755)
    monkeypatch.setenv("PATH", f"{program.parent}{os.pathsep}{os.environ['PATH']}")
    yield church
    church.account.server.shutdown()
    church.account.server.server_close()


needs_keygen = pytest.mark.skipif(__import__("shutil").which("ssh-keygen") is None, reason="ssh-keygen is not installed")


@needs_keygen
def test_the_website_is_set_up_only_on_a_yes_and_twice_does_no_harm(account, capsys, tmp_path):
    church, there = account, account.account
    before = {p: p.read_bytes() for p in church.home.rglob("*") if p.is_file()}
    code, said = church.kit("setup", "website", capsys=capsys)
    assert "GitHub lists none now that may write: look once more afterwards" in said  # an empty list is no promise
    assert "goes on answering" in said and code == 0 and "PUBLIC repository, grace-chapel/sermons" in said and "Nothing has been done yet" in said and "--yes" in said, said
    assert there.did == [] and {p: p.read_bytes() for p in church.home.rglob("*") if p.is_file()} == before

    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code == 0 and "no certificate for it yet" in said and OPENS not in said, said
    site = there.repos["grace-chapel/sermons"]
    assert there.keys_allowed and [k["read_only"] for k in site["keys"]] == [False]
    assert site["pages"] == {"build_type": "legacy", "source": {"branch": "site", "path": "/"}, "cname": "sermons.gracechapel.example"}
    assert there.repos["grace-chapel/church-kit"]["pages"]["cname"] is None
    secret = (tmp_path / "secret").read_text()
    assert secret.startswith("WEBSITE_DEPLOY_KEY grace-chapel/church-kit\n-----BEGIN OPENSSH PRIVATE KEY-----")
    private = secret.splitlines()[2]
    assert private not in said and not any(private.encode() in p.read_bytes() for p in church.home.rglob("*") if p.is_file())
    assert "index.html" in files(church)
    assert church.read("config/github-pages.toml") == '# Ours.\nrepository = "grace-chapel/sermons"\n'
    assert church.read("config/make-website.toml").startswith("# Our own words.") and "WEBSITE_TOKEN" not in os.environ

    # Again: only what is left is done.
    there.secrets.add(("grace-chapel/church-kit", "WEBSITE_DEPLOY_KEY"))
    there.did.clear()
    there.certificate = True
    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code == 0 and there.did == ["PUT /repos/grace-chapel/sermons/pages"] and "nothing was sent" in said, (there.did, said)
    assert there.repos["grace-chapel/sermons"]["pages"]["https_enforced"] is True
    # The secret is lost: a new key takes the old one's place.
    there.secrets.clear()
    old = site["keys"][0]["id"]
    assert church.kit("setup", "website", "--yes", capsys=capsys)[0] == 0
    assert len(there.repos["grace-chapel/sermons"]["keys"]) == 1 and there.repos["grace-chapel/sermons"]["keys"][0]["id"] != old
    # The secret is there, and is not the right one, which GitHub never tells: a new key is made when asked for.
    there.secrets.add(("grace-chapel/church-kit", "WEBSITE_DEPLOY_KEY"))
    old, secret = there.repos["grace-chapel/sermons"]["keys"][0]["id"], (tmp_path / "secret").read_text()
    code, said = church.kit("setup", "website", "--new-key", "--yes", capsys=capsys)
    assert code == 0 and [k["id"] for k in there.repos["grace-chapel/sermons"]["keys"]] != [old] and (tmp_path / "secret").read_text() != secret
    assert "still public" in said
    there.repos["grace-chapel/church-kit"]["private"] = True
    said = church.kit("setup", "website", "--yes", capsys=capsys)[1]
    assert "still public" not in said and "the key was made" not in said and "kit save" not in said, said  # nothing was made and nothing written, so nothing is said of it
    said = church.kit("setup", "website", "--new-key", "--yes", capsys=capsys)[1]
    assert "the key was made by" in said and 'kit save "The website has a repository of its own"' in said, said


@needs_keygen
def test_a_set_up_says_which_older_keys_work_again_and_leaves_no_dead_address(at_githubs_address, capsys):
    """Turning keys on for the organisation makes every older one work again; renaming the church's
    repository leaves an address on its page that nothing answers at, and a link to its issues
    would lead nowhere."""
    church, there = at_githubs_address, at_githubs_address.account
    own = there.repos["grace-chapel/sermons"]
    own.update(homepage="https://grace-chapel.github.io/sermons/", has_issues=True)
    own["keys"] = [{"id": 7, "title": "an old agent's", "read_only": False, "created_at": "2026-01-14T10:00:00Z"}, {"id": 8, "title": "reads alone", "read_only": True}]
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code == 0 and "EVERY OLDER KEY WORKS AGAIN" in said and '"an old agent\'s" of grace-chapel/sermons, made on 2026-01-14' in said and "reads alone" not in said, said
    assert "Its issues are on, as they are on grace-chapel/sermons" in said and there.did == []
    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code == 0 and "GitHub then stops serving pages from that repository" in said, said
    assert there.repos["grace-chapel/church-kit"]["homepage"] == "https://grace-chapel.github.io/sermons" and there.repos["grace-chapel/sermons"]["has_issues"] is True
    # A church that did this with 0.8.1 has the dead address still: the command finds it, once.
    there.repos["grace-chapel/church-kit"]["homepage"] = "https://grace-chapel.github.io/church-kit/"
    there.secrets.add(("grace-chapel/church-kit", "WEBSITE_DEPLOY_KEY"))
    # And one that wrote an address of its own there keeps it.
    for does in (["PATCH /repos/grace-chapel/church-kit"], [], []):
        if not does:
            there.repos["grace-chapel/church-kit"]["homepage"] = "https://gracechapel.example"
        there.did.clear()
        assert church.kit("setup", "website", "--yes", capsys=capsys)[0] == 0 and there.did == does


@needs_keygen
def test_a_set_up_stopped_right_after_the_renaming_still_knows_that_issues_were_on(at_githubs_address, capsys, monkeypatch):
    """80."""
    church, there = at_githubs_address, at_githubs_address.account
    there.repos["grace-chapel/sermons"].update(has_issues=True)
    real = there.answer
    monkeypatch.setattr(there, "answer", lambda method, path, payload: (500, {"message": "try later"}) if path == "/orgs/grace-chapel/repos" else real(method, path, payload))
    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code != 0 and "It stopped at step" in said and "grace-chapel/church-kit" in there.repos, said
    monkeypatch.setattr(there, "answer", real)
    church.providers.config.cache_clear()
    church.tools.config.cache_clear()
    assert "Its issues are on, as they are on grace-chapel/church-kit" in church.kit("setup", "website", capsys=capsys)[1]
    assert church.kit("setup", "website", "--yes", capsys=capsys)[0] == 0 and there.repos["grace-chapel/sermons"]["has_issues"] is True


@needs_keygen
def test_keys_that_github_hides_are_not_counted_as_none(at_githubs_address, capsys, monkeypatch):
    """81: GitHub answers "not found" where one may not look."""
    church, there = at_githubs_address, at_githubs_address.account
    there.repos["grace-chapel/other"] = {"private": True, "size": 1, "pages": None, "keys": []}
    real = there.answer
    monkeypatch.setattr(there, "answer", lambda method, path, payload: (404, {}) if path == "/repos/grace-chapel/other/keys" else real(method, path, payload))
    said = church.kit("setup", "website", capsys=capsys)[1]
    assert "Not every repository's keys could be seen" in said and "GitHub lists none" not in said, said


def test_a_church_that_posts_with_an_app_hears_of_its_privacy_page_before_anything_is_private(at_githubs_address, capsys, monkeypatch):
    church = at_githubs_address
    assert "Privacy policy" not in church.kit("setup", "website", capsys=capsys)[1] + church.kit("setup", "website", "--by-hand", capsys=capsys)[1]
    church.write("config/facebook.toml", 'way = "website"\n')
    church.providers.config.cache_clear()
    assert "Privacy policy" not in church.kit("setup", "website", capsys=capsys)[1]  # nobody made an app for that way
    church.write("config/facebook.toml", 'way = "token"\npage_id = "1"\n')
    church.providers.config.cache_clear()
    said = church.kit("setup", "website", capsys=capsys)[1]
    assert "BEFORE grace-chapel/sermons IS RENAMED OR MADE PRIVATE" in said and said.index("Privacy policy URL") < said.index("Still to be done"), said
    (church.home / "config" / "facebook.toml").unlink()  # a tool of the church's own posts: only the page Meta asks for says so
    church.providers.config.cache_clear()
    assert "Privacy policy URL" not in church.kit("setup", "website", capsys=capsys)[1]
    church.write("PRIVACY.md", "# Privacy\n")
    assert "Privacy policy URL" in church.kit("setup", "website", capsys=capsys)[1]
    said = church.kit("setup", "website", "--by-hand", capsys=capsys)[1]
    assert said.index("Privacy policy URL") < said.index("0. **Give its name to the website") < said.index("Change to private") and "$" not in said, said  # 79: the renaming takes the address away
    assert said.count("Privacy policy URL") == 1
    # The save that stops because anyone can read the repository says it too, where it says to make it private.
    github = church.providers.module(church.providers.get("github"))
    monkeypatch.setattr(github, "is_private", lambda settings, way: False)
    monkeypatch.setattr(github, "is_the_website", lambda settings: False)
    with pytest.raises(church.private.NotSaved, match="privacy page has to be one that anyone can open"):
        church.private.make_sure(church.providers.get("github"), church.providers.get("github").way("token"))


def test_a_finished_set_up_does_not_read_as_unfinished(public, capsys, monkeypatch):
    """The Action sends the website by its key, and no way has to be chosen for that."""
    church = public
    church.write("config/github-pages.toml", 'repository = "grace-chapel/website"\n')
    church.providers.config.cache_clear()
    code, said = church.kit("provider", "github-pages", capsys=capsys)
    assert "No way has to be chosen" in said and "No way is chosen" not in said and "[TO DO]" not in said and "how it goes by itself" in said, said
    code, said = church.kit("provider", "github-pages", "--check", capsys=capsys)
    assert code == 0 and "No way has to be chosen" in said, said
    line = next(line for line in church.kit("providers", capsys=capsys)[1].splitlines() if line.startswith("github-pages"))
    assert "set up" in line and "key (by itself)" in line, line
    church.kit("make", "website", "--quick", capsys=capsys)
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "Nothing was sent" in said and "--way git-push" in said and "choose how this church gets in" not in said, said
    # Where the church's agent is to send it, a way is to be chosen, and that is said.
    church.write("config/make-website.toml", SITE + 'made_by = "agent"\n')
    church.tools.config.cache_clear()
    assert "No way is chosen" in church.kit("provider", "github-pages", capsys=capsys)[1]


def test_nothing_that_exists_is_made_public_or_replaced(account, capsys, monkeypatch):
    church, there = account, account.account
    there.repos["grace-chapel/sermons"] = {"private": True, "size": 0, "pages": None, "keys": []}
    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code != 0 and "does not make something public that exists" in said and there.did == []
    there.repos["grace-chapel/sermons"] = {"private": False, "size": 4, "pages": None, "keys": []}
    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code != 0 and "not a website the kit made" in said and there.did == []
    code, said = church.kit("setup", "website", "--repository", "grace-chapel/church-kit", "--yes", capsys=capsys)
    assert code != 0 and "the church's own repository" in said and there.did == []


def test_the_steps_for_a_person_name_this_churchs_own_things(account, capsys, monkeypatch, tmp_path):
    church = account
    monkeypatch.setenv("PATH", "")  # no gh, and nobody signed in
    code, said = church.kit("setup", "website", "--by-hand", capsys=capsys)
    assert code == 0 and "https://github.com/grace-chapel/church-kit/settings/secrets/actions/new" in said and "$" not in said, said
    assert said.index("The command is the better way") < said.index("1. **A public repository") and "confirm that it is you" in said
    assert "goes on answering" not in said  # by hand it does not
    assert URL in said and "Allow write access" in said and church.account.did == []
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code != 0 and "gh auth login" in said and "--by-hand" in said and "on their own computer" in said  # the way for an agent with only a token


@pytest.fixture
def at_githubs_address(account, monkeypatch):
    """The website is served from the church's own repository, at the address GitHub gives it."""
    church, there = account, account.account
    there.repos = {"grace-chapel/sermons": {"private": False, "size": 9, "keys": [], "pages": {"html_url": "https://grace-chapel.github.io/sermons/"}}}
    church.write("config/github.toml", '# Ours.\nway = "token"\nrepository = "grace-chapel/sermons"\n')
    church.write("config/make-website.toml", SITE.replace(URL, "https://grace-chapel.github.io/sermons"))
    church.write("agent/setup.md", "The church's repository is grace-chapel/sermons.\n")
    begin(church.home)
    git(church.home, "remote", "add", "origin", "https://github.com/grace-chapel/sermons.git")
    git(church.home, "add", "-A")
    church.providers.config.cache_clear()
    church.tools.config.cache_clear()
    return church


@needs_keygen
def test_a_website_at_githubs_own_address_keeps_it(at_githubs_address, capsys, tmp_path):
    church, there = at_githubs_address, at_githubs_address.account
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code == 0 and there.did == [] and "The address stays as it is, and with it every link to a sermon" in said, said
    assert "which other machines have a copy" in said and said.index("which other machines") < said.index("Still to be done")
    assert "grace-chapel/sermons, is renamed to grace-chapel/church-kit" in said and "https://grace-chapel.github.io/sermons" in said
    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code == 0, said
    assert there.repos["grace-chapel/church-kit"]["size"] == 9 and there.repos["grace-chapel/sermons"]["size"] == 0  # the old one, and a new one
    assert "index.html" in files(church) and (tmp_path / "secret").read_text().startswith("WEBSITE_DEPLOY_KEY grace-chapel/church-kit\n")
    # This folder goes by the new name, and other machines are told of.
    assert git(church.home, "remote", "get-url", "origin") == "https://github.com/grace-chapel/church-kit.git"
    assert church.read("config/github.toml") == '# Ours.\nway = "token"\nrepository = "grace-chapel/church-kit"\n'
    assert 'repository = "grace-chapel/sermons"' in church.read("config/github-pages.toml") and "github.io/sermons" in church.read("config/make-website.toml")
    assert "git remote set-url --push origin" in said and "git remote set-url origin https://github.com/grace-chapel/church-kit.git" in said and "agent/setup.md" in said
    assert "Save after that and not before" in said and "churchkit save" not in said
    there.did.clear()
    there.secrets.add(("grace-chapel/church-kit", "WEBSITE_DEPLOY_KEY"))
    assert church.kit("setup", "website", "--yes", capsys=capsys)[0] == 0 and there.did == []  # and once is enough


def test_an_address_that_cannot_be_kept_is_said_from_what_to_what(at_githubs_address, capsys):
    church, there = at_githubs_address, at_githubs_address.account
    said = church.kit("setup", "website", "--repository", "grace-chapel/website", capsys=capsys)[1]
    assert "THE ADDRESS CHANGES, from https://grace-chapel.github.io/sermons to https://grace-chapel.github.io/website" in said and "latest.json" in said
    there.repos["grace-chapel/church-kit"] = {"private": True, "size": 1, "pages": None, "keys": []}
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code != 0 and "--own-name" in said and there.did == []
    assert "renamed to grace-chapel/records" in church.kit("setup", "website", "--own-name", "records", capsys=capsys)[1]


def test_by_hand_nothing_is_saved_before_the_repository_is_private(at_githubs_address, capsys):
    church = at_githubs_address
    code, said = church.kit("setup", "website", "--by-hand", capsys=capsys)
    assert code == 0 and "$" not in said and "The address stays as it is" in said, said
    assert said.index("Repository name") < said.index("A public repository") < said.index("Change to private") < said.index("churchkit save")
    assert "https://github.com/grace-chapel/church-kit/settings/secrets" in said


@needs_keygen
def test_a_set_up_stopped_after_the_rename_goes_on(at_githubs_address, capsys, monkeypatch):
    church, there = at_githubs_address, at_githubs_address.account
    there.repos["grace-chapel/church-kit"] = there.repos.pop("grace-chapel/sermons")  # renamed, and this folder was not told
    there.once["grace-chapel/sermons"] = "church-kit"
    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code != 0 and "is called grace-chapel/church-kit on GitHub now" in said and "git remote set-url origin" in said and there.did == []
    church.setup_website.follow("grace-chapel/sermons", "grace-chapel/church-kit")
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code == 0 and "The address stays as it is" in said and "renamed" not in said and "PUBLIC repository, grace-chapel/sermons" in said, said


def test_a_name_that_only_leads_on_is_free(at_githubs_address, capsys):
    church = at_githubs_address
    church.account.once["grace-chapel/church-kit"] = "sermons"  # it was called that before
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code == 0 and "renamed to grace-chapel/church-kit" in said, said


# A machine that was not told of the rename ---------------------------------------------------------


def saved_there(church, tmp_path, branch, *paths, onto="site") -> str:
    """What such a machine leaves in the website's repository, on top of what is there."""
    there = tmp_path / "forgotten"
    tmp_path.mkdir(exist_ok=True)
    subprocess.run(["git", "clone", "-q", *(("-b", onto) if onto else ()), str(church.hub), str(there)], check=True, capture_output=True)
    for path in paths:
        (there / path).parent.mkdir(parents=True, exist_ok=True)
        (there / path).write_text("The week")
    git(there, "add", "-A")
    git(there, "-c", "user.name=Jane Doe", "-c", "user.email=j@example.org", "commit", "-qm", "This week's sermon")
    git(there, "push", "-q", "origin", f"HEAD:{branch}")
    return git(there, "rev-parse", "HEAD")


@pytest.mark.parametrize("branch", ["site", "main"])
def test_a_weeks_work_in_the_websites_repository_is_not_replaced(public, capsys, tmp_path, branch):
    church = public
    put(church, capsys)
    work = saved_there(church, tmp_path, branch, "agent/log/week.md", "data/sermons/2026-03-22-the-way.json")
    church.sermon("2026-03-22-the-way", title="The Way", date="2026-03-22", places=PLACES)
    church.kit("make", "website", "--quick", capsys=capsys)
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "saving the church's work to the wrong repository" in said and f"branch {branch}" in said, said
    assert work[:7] in said and "This week's sermon" in said and "docs/fixing-things.md" in said
    assert git(church.hub, "rev-parse", branch) == work
    assert "wrong repository" in church.kit("provider", "github-pages", "--check", capsys=capsys)[1]


@pytest.mark.parametrize("paths, one", [(["agent/log/week.md", "index.html"], False), (["letters.txt"], True)])
def test_an_ordinary_change_that_takes_it_out_is_enough(public, capsys, tmp_path, paths, one):
    """The commands of docs/fixing-things.md, "A machine saved to the website's repository", step 3."""
    church = public
    put(church, capsys)
    first = git(church.hub, "rev-parse", "site")
    saved_there(church, tmp_path, "site", *paths)
    assert "wrong repository" in church.kit("send", "website", capsys=capsys)[1]
    tidy = tmp_path / "website-tidy"
    subprocess.run(["git", "clone", "-q", "--branch", "site", str(church.hub), str(tidy)], check=True, capture_output=True)
    for args in ([["rm", "-q", *paths]] if one else [["rm", "-r", "-q", "."], ["checkout", first, "--", "."]]):
        git(tidy, *args)
    git(tidy, "-c", "user.name=O", "-c", "user.email=o@example.org", "commit", "-qm", "The website alone again")
    git(tidy, "push", "-q")
    assert git(church.hub, "rev-parse", "site^{tree}") == git(church.hub, "rev-parse", f"{first}^{{tree}}")
    code, said = church.kit("send", "website", capsys=capsys)
    assert code == 0 and "wrong repository" not in said, said


def test_what_no_website_has_counts_and_a_page_changed_by_hand_does_not(public, capsys, tmp_path):
    church = public
    put(church, capsys)
    saved_there(church, tmp_path, "site", "index.html", "CNAME", "README.md")  # GitHub itself saves CNAME when the address is written there
    assert "sent the website" in put(church, capsys)
    saved_there(church, tmp_path / "again", "site", "letters.txt")
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "wrong repository" in said, said


@needs_keygen
def test_a_website_on_main_is_moved_to_a_branch_of_its_own(account, capsys, monkeypatch):
    church, there = account, account.account
    church.kit("setup", "website", "--yes", capsys=capsys)
    hub = there.hub / "grace-chapel" / "sermons.git"
    git(hub, "branch", "-m", "site", "main")  # as it was set up before
    git(hub, "symbolic-ref", "HEAD", "refs/heads/main")
    there.repos["grace-chapel/sermons"]["pages"]["source"]["branch"] = "main"
    there.repos["grace-chapel/sermons"]["size"] = 9
    since = json.loads(git(hub, "show", "main:made.json"))["sermons"]
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code == 0 and "take main away from grace-chapel/sermons" in said, said
    monkeypatch.setattr(church.records, "now", lambda: "2031-01-01T00:00:00+00:00")
    code, said = church.kit("setup", "website", "--yes", capsys=capsys)
    assert code == 0 and git(hub, "for-each-ref", "--format=%(refname:short)", "refs/heads") == "site", said
    assert there.repos["grace-chapel/sermons"]["pages"]["source"]["branch"] == "site" and git(hub, "symbolic-ref", "HEAD") == "refs/heads/site"
    assert json.loads(git(hub, "show", "site:made.json"))["sermons"] == since  # since when each page is there is kept


def test_what_the_church_has_already_is_not_named_as_work_to_bring_home(public, capsys, tmp_path):
    church = public
    put(church, capsys)
    begin(church.home)
    for n in range(3):
        put_in = church.home / f"agent/log/{n}.md"
        put_in.parent.mkdir(parents=True, exist_ok=True)
        put_in.write_text("x")
        git(church.home, "add", "agent")
        git(church.home, "-c", "user.name=A", "-c", "user.email=a@example.org", "commit", "-qm", f"Week {n}")
    git(church.home, "push", "-q", str(church.hub), "HEAD:refs/heads/main")
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "all of it is in this folder already" in said and "Week" not in said, said
    saved_there(church, tmp_path, "main", "agent/log/new.md", onto="main")
    code, said = church.kit("send", "website", capsys=capsys)
    assert code != 0 and "This week's sermon" in said and "Week" not in said, said


def test_every_address_of_this_folder_follows_the_new_name(at_githubs_address):
    church = at_githubs_address
    git(church.home, "remote", "set-url", "--push", "origin", "git@github.com:grace-chapel/sermons.git")
    git(church.home, "remote", "set-url", "--add", "--push", "origin", "/a/copy/grace-chapel/sermons")
    git(church.home, "remote", "add", "other", "ssh://git@ssh.github.com:443/Grace-Chapel/sermons.git")
    church.setup_website.follow("grace-chapel/sermons", "grace-chapel/church-kit")
    assert git(church.home, "remote", "get-url", "origin") == "https://github.com/grace-chapel/church-kit.git"
    assert git(church.home, "remote", "get-url", "--push", "--all", "origin").split() == ["git@github.com:grace-chapel/church-kit.git", "/a/copy/grace-chapel/sermons"]
    assert git(church.home, "remote", "get-url", "other") == "ssh://git@ssh.github.com:443/grace-chapel/church-kit.git"


def test_a_folder_with_two_names_for_the_church_is_not_set_up(at_githubs_address, capsys):
    church = at_githubs_address
    git(church.home, "remote", "set-url", "origin", "https://github.com/grace-chapel/church-kit.git")
    code, said = church.kit("setup", "website", capsys=capsys)
    assert code != 0 and "this folder's git remote says grace-chapel/church-kit" in said and church.account.did == [], said
