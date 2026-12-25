"""GitHub's web address for one repository, on this machine: a small server that does with
git, on a real repository, what the kit asks of it, and answers as GitHub does. The kit's
own requests are what is tried, the token on them included."""

from __future__ import annotations

import base64
import json
import re
import subprocess
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOKEN = "a-made-up-token"


def git(where, *args, given: bytes | None = None, env: dict | None = None) -> str:
    done = subprocess.run(["git", *args], cwd=where, input=given, capture_output=True, env=env)
    assert done.returncode == 0, (args, done.stderr.decode(errors="replace"))
    return done.stdout.decode(errors="replace").strip()


class GitHubHere:
    def __init__(self, repository, name: str = "grace-chapel/sermons", private: bool = True):
        self.repository, self.name, self.private = repository, name, private
        self.asked: list[str] = []  # each request: "GET /git/commits/..."
        self.parents: list[list[str]] = []
        self.workflows = True  # whether the token may change .github/workflows
        self.down = False
        self.garbles = False  # whether what arrives is not what was sent
        self.lock = threading.Lock()
        here = self

        class Answer(BaseHTTPRequestHandler):
            def do_GET(self):
                here.answer(self)

            do_POST = do_PATCH = do_GET

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Answer)
        self.address = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    def answer(self, request) -> None:
        length = int(request.headers.get("Content-Length") or 0)
        payload = json.loads(request.rfile.read(length)) if length else None
        signed = request.headers.get("Authorization") == f"Bearer {TOKEN}"
        path = request.path.removeprefix(f"/repos/{self.name}")
        with self.lock:
            self.asked.append(f"{request.command} {path}")
            if self.down:
                status, said = 503, {"message": "Unavailable"}
            elif not request.path.startswith((f"/repos/{self.name}", f"/{self.name}")) or self.private and not signed:
                status, said = 404, {"message": "Not Found"}
            elif request.command != "GET" and not signed:
                status, said = 401, {"message": "Requires authentication"}
            else:
                status, said = self.does(request.command, path, payload)
        body = json.dumps(said).encode()
        request.send_response(status)
        request.send_header("Content-Length", str(len(body)))
        request.end_headers()
        request.wfile.write(body)

    def does(self, method: str, path: str, payload) -> tuple[int, dict]:
        at = self.repository
        if path.startswith("/contents/"):
            there = subprocess.run(["git", "cat-file", "-e", "HEAD:" + path.removeprefix("/contents/")], cwd=at, capture_output=True)
            return (200, {}) if there.returncode == 0 else (404, {"message": "Not Found"})
        path, _, query = path.partition("?")
        if method == "GET" and path in ("", f"/{self.name}"):
            return 200, {"private": self.private, "permissions": {"push": True}}
        if method == "GET" and path.startswith("/git/ref/heads/"):
            if subprocess.run(["git", "rev-parse", "--verify", "--quiet", "refs/" + path.removeprefix("/git/ref/")], cwd=at, capture_output=True).returncode != 0:
                return 404, {"message": "Not Found"}
            return 200, {"object": {"sha": git(at, "rev-parse", path.removeprefix("/git/ref/"))}}
        if method == "GET" and (found := re.fullmatch(r"/git/commits/(\w+)", path)):
            return 200, self.commit(found[1])
        if method == "GET" and (found := re.fullmatch(r"/git/trees/(\w+)", path)):
            deep = ["-r", "-t"] if "recursive=1" in query else []
            listed = subprocess.run(["git", "ls-tree", "-z", *deep, found[1]], cwd=at, capture_output=True).stdout.decode()
            entries = [line.partition("\t") for line in listed.split("\0") if line]
            return 200, {"sha": found[1], "truncated": False, "tree": [
                dict(zip(("mode", "type", "sha"), about.split(" ")), path=name) for about, _, name in entries]}
        if method == "GET" and (found := re.fullmatch(r"/git/blobs/(\w+)", path)):
            content = subprocess.run(["git", "cat-file", "blob", found[1]], cwd=at, capture_output=True, check=True).stdout
            return 200, {"content": base64.encodebytes(content).decode(), "encoding": "base64"}  # with line breaks, as GitHub's is
        if method == "POST" and path == "/git/blobs":
            return 201, {"sha": git(at, "hash-object", "-w", "--stdin", given=base64.b64decode(payload["content"]))}
        if method == "POST" and path == "/git/trees":
            if not self.workflows and any(e["path"].startswith(".github/workflows/") for e in payload["tree"]):
                return 403, {"message": "Resource not accessible by personal access token"}
            files = {}
            for line in subprocess.run(["git", "ls-tree", "-r", "-z", payload["base_tree"]], cwd=at, capture_output=True).stdout.decode().split("\0"):
                if line:
                    about, _, name = line.partition("\t")
                    files[name] = about
            for entry in payload["tree"]:
                files.pop(entry["path"], None)
                if "content" in entry:  # text, given with the folder it goes in
                    entry["sha"] = git(at, "hash-object", "-w", "--stdin", given=(entry["content"] + "x" * self.garbles).encode())
                if entry["sha"]:
                    files[entry["path"]] = f"{entry['mode']} blob {entry['sha']}"
            return 201, {"sha": self.folder(files)}
        if method == "POST" and path == "/git/commits":
            self.parents.append(payload["parents"])
            for parent in payload["parents"]:  # not one of this repository's: GitHub takes it only inside a fork's network
                if subprocess.run(["git", "cat-file", "-e", f"{parent}^{{commit}}"], cwd=at, capture_output=True).returncode:
                    return 422, {"message": "Parent SHA does not exist or is not a commit object"}
            now = f"{int(datetime.now(timezone.utc).timestamp())} +0000"
            text = (f"tree {payload['tree']}\n" + "".join(f"parent {p}\n" for p in payload["parents"])
                    + f"author Grace Chapel <1+grace@example.org> {now}\ncommitter Grace Chapel <1+grace@example.org> {now}\n\n{payload['message']}")
            return 201, {"sha": git(at, "hash-object", "-w", "-t", "commit", "--stdin", given=text.encode())}
        if method == "PATCH" and path.startswith("/git/refs/heads/"):
            if meanwhile := getattr(self, "meanwhile", None):  # another machine saves at this very moment
                self.meanwhile = None
                meanwhile()
            now = git(at, "rev-parse", path.removeprefix("/git/")).strip()
            if payload["sha"] != now and now not in git(at, "rev-list", payload["sha"]).split():
                return 422, {"message": getattr(self, "refuses", "Update is not a fast forward")}
            git(at, "update-ref", path.removeprefix("/git/"), payload["sha"])
            return 200, {"object": {"sha": payload["sha"]}}
        return 404, {"message": f"not expected: {method} {path}"}

    def folder(self, files: dict[str, str]) -> str:
        """The name of a folder that holds these files."""
        lines, under = [], {}
        for name, about in files.items():
            first, slash, rest = name.partition("/")
            if slash:
                under.setdefault(first, {})[rest] = about
            else:
                lines.append(f"{about}\t{name}")
        lines += [f"040000 tree {self.folder(inside)}\t{name}" for name, inside in under.items()]
        return git(self.repository, "mktree", "-z", given="".join(f"{line}\0" for line in lines).encode())

    def commit(self, name: str) -> dict:
        """A commit as GitHub tells of it: every time as Greenwich has it, and the message
        without what git put after its last line."""
        text = subprocess.run(["git", "cat-file", "commit", name], cwd=self.repository, capture_output=True, check=True).stdout.decode()
        head, _, message = text.partition("\n\n")
        out = {"sha": name, "parents": [], "message": message.rstrip("\n"), "verification": {"verified": False, "signature": None, "payload": None}}
        for line in head.splitlines():
            word, _, rest = line.partition(" ")
            if word == "tree":
                out["tree"] = {"sha": rest}
            elif word == "parent":
                out["parents"].append({"sha": rest})
            elif word in ("author", "committer"):
                who, at = re.fullmatch(r"(.*) <", rest[:rest.index("<") + 1])[1], rest[rest.index("> ") + 2:].split(" ")[0]
                out[word] = {"name": who, "email": rest[rest.index("<") + 1:rest.index(">")],
                             "date": datetime.fromtimestamp(int(at), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        if "\ngpgsig " in head:
            lines = head.splitlines()
            start = next(n for n, line in enumerate(lines) if line.startswith("gpgsig "))
            end = next((n for n in range(start + 1, len(lines)) if not lines[n].startswith(" ")), len(lines))
            signature = "\n".join([lines[start].removeprefix("gpgsig "), *(line[1:] for line in lines[start + 1:end])])
            out["verification"] = {"verified": True, "signature": signature, "payload": "\n".join(lines[:start] + lines[end:]) + "\n\n" + message}
        return out
