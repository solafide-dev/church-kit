"""Posting reports through a GitHub App of ours, by a sign-in with a code (GitHub's "device flow"): no secret is in the
kit, and no server of ours is asked. The App is installed at the kit's repository alone, and may write issues and
discussions there and nothing else; what it posts stands under the account that signed in.

It is off until `CLIENT_ID` is filled in: then no command, setting or message names it.

GitHub's token holds for 8 hours, and what it is renewed by (the refresh token) for 6 months, and for one use: each use
gives a new one. So that one is kept where a church's keys are kept on a machine, in .env, and written anew each time.
An agent's secure store that takes a value only from a page a person pastes into cannot keep it (kit.credentials).
"""

from __future__ import annotations

import json
import os
import re
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

from . import ROOT, credentials, locks

CLIENT_ID = ""  # no secret: GitHub shows it to whoever signs in
KEY = "CHURCHKIT_REPORTS_TOKEN"  # in .env
GITHUB = "https://github.com"
API = "https://api.github.com"
DEVICE = "urn:ietf:params:oauth:grant-type:device_code"


def on() -> bool:
    return bool(CLIENT_ID)


def _post(address: str, payload: dict, token: str = "") -> dict:
    """One request, sent once: a post that may have arrived is never sent again from here."""
    from .web import NoRedirect, trust

    form = address.startswith(GITHUB + "/login")
    data = urllib.parse.urlencode(payload).encode() if form else json.dumps(payload).encode()
    request = urllib.request.Request(address, data=data, method="POST", headers={"Accept": "application/json" if form else "application/vnd.github+json", "User-Agent": "church-kit",
                                                                                 "Content-Type": "application/x-www-form-urlencoded" if form else "application/json"})
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    opener = urllib.request.build_opener(NoRedirect("GitHub", [urllib.parse.urlsplit(address).hostname]), urllib.request.HTTPSHandler(context=trust()))
    try:
        with opener.open(request, timeout=60) as answer:
            return json.loads(answer.read().decode() or "{}")
    except urllib.error.HTTPError as err:
        raise SystemExit(f"GitHub answered {err.code}, and it was not posted.") from None
    except (urllib.error.URLError, OSError, ValueError) as err:
        raise SystemExit(f"GitHub could not be reached, or its answer was lost ({getattr(err, 'reason', err)}). It may be there all the same.") from None


def _kept() -> str:
    """The refresh token. From the file alone: one in the environment could not be written anew."""
    path = ROOT / ".env"
    if not path.exists():
        return ""
    found = re.search(rf"^{KEY}=(.*)$", _read(path)[0], re.M)
    return found[1].strip().strip("\"'") if found else ""


def _read(path) -> tuple[str, str]:
    raw = path.read_bytes()
    how = "utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig" if raw[:3] == b"\xef\xbb\xbf" else "utf-8"
    return raw.decode(how).replace("\r\n", "\n"), how


def _keep(token: str) -> None:
    """Write the newest refresh token to .env, beside what is there, so that nothing is ever half written."""
    path = ROOT / ".env"
    text, how = _read(path) if path.exists() else ("", "utf-8")
    line = f"{KEY}={token}"
    text = re.sub(rf"^{KEY}=.*$", lambda _: line, text, flags=re.M) if re.search(rf"^{KEY}=", text, re.M) else text + ("" if not text or text.endswith("\n") else "\n") + line + "\n"
    handle, beside = tempfile.mkstemp(dir=path.parent, prefix=".env.", suffix=".tmp")  # only its owner can read it; .gitignore has *.tmp
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(text.encode(how))
        if path.exists():
            os.chmod(beside, path.stat().st_mode & 0o777)
        os.replace(beside, path)
    except BaseException:
        os.unlink(beside)
        raise


def sign_in(say=print, wait=time.sleep) -> str:
    """Have a person sign the church's account in, by a code they type at GitHub."""
    if credentials.store_here():
        raise SystemExit("Your secure store takes a key only from a page that somebody pastes into, and this one changes each time it is used. Post with your browser: it needs no key.")
    begun = _post(f"{GITHUB}/login/device/code", {"client_id": CLIENT_ID})
    say(f"Have the person open {begun['verification_uri']}, signed in as the church's account, and type this code: {begun['user_code']}\nIt holds for {int(begun.get('expires_in', 900)) // 60} minutes. This waits.")
    every, until = int(begun.get("interval", 5)), time.monotonic() + int(begun.get("expires_in", 900))
    while time.monotonic() < until:
        wait(every)
        said = _post(f"{GITHUB}/login/oauth/access_token", {"client_id": CLIENT_ID, "device_code": begun["device_code"], "grant_type": DEVICE})
        if said.get("refresh_token"):
            _keep(said["refresh_token"])
            return "Signed in. It holds for six months from the last report. Write in agent/setup.md that it was done, and by which account."
        if said.get("error") == "slow_down":
            every = int(said.get("interval", every + 5))
        elif said.get("error") != "authorization_pending":
            raise SystemExit(f"Not signed in: GitHub said {said.get('error', 'nothing')}. Run it again for a new code.")
    raise SystemExit("Nobody typed the code in time. Run it again for a new one.")


def _token() -> str:
    held = locks.wait("the sign-in for reports", "token")  # a refresh token is good once: two at a time would lose it
    try:
        if not (refresh := _kept()):
            raise SystemExit("Nobody is signed in for reports on this machine: uv run kit report sign-in")
        said = _post(f"{GITHUB}/login/oauth/access_token", {"client_id": CLIENT_ID, "grant_type": "refresh_token", "refresh_token": refresh})
        if not said.get("access_token"):
            raise SystemExit("The sign-in for reports has run out. Once more: uv run kit report sign-in")
        if said.get("refresh_token"):
            _keep(said["refresh_token"])
        return said["access_token"]
    finally:
        locks.let_go(held)


def _ask(token: str, query: str, **given) -> dict:
    said = _post(f"{API}/graphql", {"query": query, "variables": given}, token)
    if said.get("errors") or not said.get("data"):
        raise SystemExit(f"GitHub refused it: {(said.get('errors') or [{}])[0].get('message', 'no reason given')}")
    return said["data"]


def post(report: dict, place: str) -> str:
    """Post one report, and give back where it stands. `place` is "issue", or a category of the discussions."""
    from . import reports

    on = next((one for one in reports.there() if one["number"] == report["on"]), None) if report.get("on") else None
    token = _token()
    if on and on["what"] == "issue":
        return _post(f"{reports.API}/issues/{on['number']}/comments", {"body": report["body"]}, token)["html_url"]
    if on:
        said = _ask(token, "mutation($on: ID!, $body: String!) { addDiscussionComment(input: {discussionId: $on, body: $body}) { comment { url } } }", on=on["node"], body=report["body"])
        return said["addDiscussionComment"]["comment"]["url"]
    if place == "issue":
        return _post(f"{reports.API}/issues", {"title": report["title"], "body": report["body"]}, token)["html_url"]
    owner, _, name = reports.REPOSITORY.partition("/")
    held = _ask(token, "query($owner: String!, $name: String!) { repository(owner: $owner, name: $name) { id discussionCategories(first: 25) { nodes { id slug } } } }", owner=owner, name=name)["repository"]
    category = next((c["id"] for c in held["discussionCategories"]["nodes"] if c["slug"] == place), None)
    if category is None:
        raise SystemExit(f"There is no place called {place!r} in the discussions any more.")
    said = _ask(token, "mutation($to: ID!, $in: ID!, $title: String!, $body: String!) { createDiscussion(input: {repositoryId: $to, categoryId: $in, title: $title, body: $body}) { discussion { url } } }",
                to=held["id"], **{"in": category}, title=report["title"], body=report["body"])
    return said["createDiscussion"]["discussion"]["url"]
