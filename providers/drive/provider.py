"""Google Drive: recordings arrive in one folder of the church's Drive and are moved to
another when the sermon is done.

The way "apps-script" asks a small script that lives in the church's own Google account
(apps-script.gs beside this file). The script knows the two folders and refuses to touch
anything else: it lists the arrivals folder, hands over a file from it in parts, and
moves a file from it to the done folder. Its web address is the only key. It is read
from DRIVE_SCRIPT_URL, and never printed or written anywhere by this code.

No file's id or folder's address is ever handed back: the record is public.
"""

from __future__ import annotations

import base64
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from kit.web import trust

KEY_NAME = "DRIVE_SCRIPT_URL"


def address() -> str:
    from kit.settings import secret

    found = secret(KEY_NAME)
    if not found.startswith("https://script.google.com/"):
        raise SystemExit(f"{KEY_NAME} is not set, or is not a script's address. Deploy providers/drive/apps-script.gs as "
                         "docs/from-drive.md says, and put its address in .env as DRIVE_SCRIPT_URL.")
    return found


def ask(settings: dict, **what) -> dict:
    """One request to the church's script. Google answers a script's request by sending
    the caller on to the result, which urllib follows."""
    body = json.dumps(what).encode()
    request = urllib.request.Request(address(), data=body, method="POST", headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=300, context=trust()) as answer:
            text = answer.read().decode()
    except urllib.error.HTTPError as err:
        hint = {401: " The script is not deployed for anyone to reach.", 403: " The script is not deployed for anyone to reach.",
                404: " The address is wrong, or the script was deployed again at a new one."}.get(err.code, "")
        raise SystemExit(f"The church's Drive script answered {err.code}.{hint}") from None
    except (urllib.error.URLError, TimeoutError) as err:
        raise SystemExit(f"The church's Drive script could not be reached ({getattr(err, 'reason', err)}).") from None
    try:
        said = json.loads(text)
    except json.JSONDecodeError:
        raise SystemExit("The church's Drive script sent back a page, not an answer. It may need authorising again: open it "
                         "in the script editor and run it once.") from None
    if not said.get("ok"):
        raise SystemExit(f"The church's Drive script refused: {said.get('error') or 'no reason given'}.")
    return said


def _recordings(settings: dict, skip=()) -> list[dict]:
    kinds = {k.lower().lstrip(".") for k in settings.get("kinds") or []}
    files = ask(settings, action="list").get("files") or []
    return [f for f in files if Path(f["name"]).suffix.lower().lstrip(".") in kinds and f["name"] not in set(skip)]


def newest_of(files: list[dict]) -> dict:
    """The newest recording waiting. Files uploaded together carry the same time, so the
    date in the name breaks a tie, then the name: the order is always the same."""
    from kit.media import date_in

    return max(files, key=lambda f: (f.get("modified") or "", date_in(f["name"]) or "", f["name"]))


# The way "apps-script" ---------------------------------------------------------------


def apps_script_storage_fetch(settings: dict, skip=(), into: str = "", log=print, **_) -> dict:
    waiting = _recordings(settings, skip)
    if not waiting:
        log(f"no recording is waiting in \"{settings.get('inbox')}\" that has not been taken in")
        return {}
    newest = newest_of(waiting)
    folder = Path(into)
    folder.mkdir(parents=True, exist_ok=True)
    path, size, start = folder / Path(newest["name"]).name, int(newest.get("size") or 0), 0
    log(f"downloading {newest['name']} ({size // 1_000_000} MB)")
    with path.open("wb") as out:
        while start < size:
            part = base64.b64decode(ask(settings, action="read", id=newest["id"], start=start).get("data") or "")
            if not part:
                break
            out.write(part)
            start += len(part)
    if path.stat().st_size != size:
        path.unlink(missing_ok=True)
        raise SystemExit(f"{newest['name']} did not download whole ({start} of {size} bytes). Nothing was taken in.")
    return {"file": str(path), "original": newest["name"]}


def apps_script_storage_file(settings: dict, name: str = "", log=print, **_) -> dict:
    if not name:
        raise SystemExit("No recording was named to file.")
    found = [f for f in ask(settings, action="list").get("files") or [] if f["name"] == name]
    if not found:
        raise SystemExit(f"{name} is not in \"{settings.get('inbox')}\". It may have been filed already: look in "
                         f"\"{settings.get('done')}\" before trying again.")
    if len(found) > 1:
        raise SystemExit(f"\"{settings.get('inbox')}\" holds {len(found)} files named {name}. Nothing was moved; a person "
                         "should rename or remove the extra ones.")
    ask(settings, action="file", id=found[0]["id"])
    log(f"moved {name} to \"{settings.get('done')}\"")
    return {"at": datetime.now(timezone.utc).isoformat()}


def apps_script_check(settings: dict) -> str:
    """Ask the script which folders it knows and what is waiting. Changes nothing."""
    said = ask(settings, action="check")
    lines = [f"the script answers: arrivals folder \"{said.get('inbox')}\", done folder \"{said.get('done')}\""]
    for key in ("inbox", "done"):
        named = str(settings.get(key) or "").rstrip("/").rpartition("/")[2]
        if named and named.lower() != str(said.get(key) or "").lower():
            lines.append(f"config/drive.toml names the {'arrivals' if key == 'inbox' else 'done'} folder \"{settings.get(key)}\", "
                         f"but the script uses \"{said.get(key)}\". Make sure they are the same folder.")
    waiting = _recordings(settings)
    lines.append(f"recordings waiting in it: {len(waiting)}")
    lines.append("Whether a move works is only shown by moving: move a test file once, as docs/from-drive.md says.")
    return "\n".join(lines)
