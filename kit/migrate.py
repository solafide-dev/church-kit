"""Bring a church from an earlier version's layout to this one.

    uv run kit migrate --dry-run     say what would change, and change nothing
    uv run kit migrate               do it

The earlier layout kept every tool's settings in church.toml, a sermon's summary in its
own file in data/summaries/, a person's corrections in data/overrides.json, and no note
of what filled each piece. This one keeps:

- church.toml for the church and its look, and config/<tool>.toml for each tool;
- everything about a sermon in its record, with `filled` saying what gave each piece.
  The summary file is folded in, the corrections are applied as a person's word, and
  where a sermon is posted moves into `places`;
- each transcript with one sentence on a line;
- a flow in flows/ that is the job the church was already doing, with each sermon's
  record noting the steps that were done before the move.

That is the move to data format 2. The move from there to format 3, which puts the work on a
sermon in a file of its own, comes after it (kit.moving).

It can be run again safely: a record that is already in the new format is left alone.
"""

from __future__ import annotations

import json
import re
import shutil
import tomllib
from pathlib import Path

from . import CONFIG, DATA, FLOWS, ROOT, SERMON_DIR, TRANSCRIPT_DIR
from . import moving, records
from .bible import narrows
from .details import https
from .settings import CHURCH_TOML, MOVED, merge

SUMMARY_DIR = DATA / "summaries"
OVERRIDES = DATA / "overrides.json"
NOTE = "done before the move to data format 2"

# What the earlier church.toml took when a key was left out.
OLD_DEFAULTS = {
    "weekly": {"run_by": "actions"},
    "site": {"credit": True},
    "source": {"listen_label": "", "listen_url": "", "speaker": ""},
    "bible": {
        "display": "bsb",
        "display_name": "Berean Standard Bible",
        "display_abbreviation": "BSB",
        "display_url": "https://berean.bible",
        "display_license": "public domain",
        "match": ["bsb", "kjv", "asv"],
        "link": {"label": "", "url": "", "note": ""},
    },
    "transcription": {"provider": "whisper", "model": "large-v3-turbo", "hint": ""},
    "inference": {"provider": "gemini", "model": "gemini-4-hydrogen", "tasks": {}},
    "summarize": {
        "preacher": "by first name only, and never use a title such as Pastor, Elder, Brother or Dr.",
        "title_from": "details",
    },
    "features": {"sermon_only": False},
}
# Keys of the earlier record that have a new home. Anything else is carried over as it is.
OLD_RECORD_KEYS = {
    "id", "guid", "title", "date", "published", "speaker", "passage", "summary", "duration", "audio_url",
    "audio_bytes", "link", "image", "youtube_id", "published_to", "source_file", "sermon", "hidden", "transcript_note",
}
_VIDEO = {".mp4", ".mov", ".mkv", ".m4v", ".avi", ".webm", ".mts"}


# Settings ----------------------------------------------------------------------------


def _toml(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(_toml(v) for v in value) + "]"
    return json.dumps(str(value), ensure_ascii=False)


def config_text(tool: str, values: dict) -> str:
    """A tool's settings file: plain keys first, then one table for each group."""
    lines = [
        f"# This church's settings for the tool `{tool}`. Anything left out takes the tool's default.",
        f"# `uv run kit tool {tool}` shows every setting, what it means and what is in force.",
        "",
    ]
    lines += [f"{key} = {_toml(value)}" for key, value in values.items() if not isinstance(value, dict)]
    for key, table in values.items():
        if not isinstance(table, dict):
            continue
        plain = [f"{k} = {_toml(v)}" for k, v in table.items() if not isinstance(v, dict)]
        if plain:
            lines += ["", f"[{key}]", *plain]
        for k, inner in table.items():
            if isinstance(inner, dict):
                lines += ["", f"[{key}.{k}]"] + [f"{name} = {_toml(v)}" for name, v in inner.items()]
    return "\n".join(lines) + "\n"


# The settings files the kit itself comes with, by what marks each as still the example.
# A church that updates from the earlier layout gets them in the merge, before its own
# settings have been moved out of church.toml.
EXAMPLES = {"make-website": {"title": "Grace Community Church Sermons", "url": "https://sermons.example.org"}}


def is_example(tool: str, path: Path) -> bool:
    """Whether a file in config/ is the one the kit comes with, untouched where it counts."""
    marks = EXAMPLES.get(tool)
    if not marks:
        return False
    try:
        held = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return False
    return all(held.get(key) == value for key, value in marks.items())


def configs(old: dict) -> dict[str, dict]:
    """Each tool's settings file, from the earlier church.toml: only what the church set
    differently from the tool's default, and what a tool cannot work without."""
    defaults = OLD_DEFAULTS
    source, out = old["source"], {}
    youtube = source.get("type") == "youtube"

    site = {"title": old["site"].get("title", ""), "url": old["site"].get("url", "")}
    label, url = source.get("listen_label", ""), source.get("listen_url", "")
    if youtube:
        from urllib.parse import parse_qs, urlparse

        playlist = source.get("playlist", "")
        if "list=" in playlist:
            playlist = parse_qs(urlparse(playlist if "://" in playlist else f"https://{playlist}").query).get("list", [""])[0]
        label = label or "YouTube"
        url = url or (f"https://www.youtube.com/playlist?list={playlist}" if playlist else "")
    if label:
        site["listen_label"] = label
    if url:
        site["listen_url"] = url
    if not old["site"].get("credit", True):
        site["credit"] = False
    bible = {k: v for k, v in old["bible"].items() if k != "link" and v != defaults["bible"][k]}
    link = {k: v for k, v in old["bible"].get("link", {}).items() if v}
    if link:
        bible["link"] = link
    if bible:
        site["bible"] = bible
    out["make-website"] = site

    speaker = {"speaker": source["speaker"]} if source.get("speaker") else {}
    if youtube:
        out["import-youtube"] = {"playlist": source.get("playlist", ""), **speaker}
    else:
        out["import-podcast"] = {"feed": source.get("feed_url", ""), **speaker}

    heard = {k: v for k, v in old["transcription"].items() if k in ("model", "hint") and v != defaults["transcription"][k]}
    if heard:
        out["transcribe"] = heard

    read: dict = {}
    if old["summarize"]["preacher"] != defaults["summarize"]["preacher"]:
        read["preacher"] = old["summarize"]["preacher"]
    if old["summarize"]["title_from"] == "image":
        read["title_from"] = "picture"
    if old["features"]["sermon_only"]:
        read["whole_service"] = True
    chosen = merge({"provider": old["inference"]["provider"], "model": old["inference"]["model"]},
                   old["inference"].get("tasks", {}).get("summarize", {}))
    if chosen["provider"] == "gemini":
        read["answered_by"] = "gemini"
        if chosen["model"] != defaults["inference"]["model"]:
            read["model"] = chosen["model"]
    elif chosen["model"] != defaults["inference"]["model"]:
        read["model"] = chosen["model"]  # with an agent, a label saved with each answer
    if read:
        out["read-transcript"] = read
    return out


HEADER = """# This church's settings: who the church is, and how its pages and pictures look.
# Keys marked "required" must be set. Any other key can be left out to use its default.
#
# Each tool has its own settings in config/<tool>.toml. `uv run kit tools` lists the
# tools, and docs/settings.md explains both files.

# Version of this file's layout. Do not change it by hand.
schema = 2
"""


def church_text(text: str) -> str:
    """The earlier church.toml with the sections that moved to config/ taken out, each
    with the comments written above it and inside it."""
    lines = text.replace("\r\n", "\n").split("\n")
    header = re.compile(r"^\[([^\]]+)\]\s*(?:#.*)?$")
    schema = next((i for i, line in enumerate(lines) if re.match(r"^schema\s*=", line)), None)
    starts = []  # (first line of the block, section name)
    for i, line in enumerate(lines):
        found = header.match(line)
        if not found:
            continue
        first = i
        while first > 0 and lines[first - 1].startswith("#"):
            first -= 1  # comments sitting right on top of a section belong to it
        starts.append((first, found[1]))
    if not starts:
        return text
    kept = [HEADER] if schema is not None else ["\n".join(lines[: starts[0][0]])]
    for n, (first, name) in enumerate(starts):
        last = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        if name.split(".")[0] not in MOVED:
            kept.append("\n".join(lines[first:last]).rstrip("\n") + "\n")
    out = "\n".join(kept).rstrip("\n") + "\n"
    out = out.replace("tools/sermon-index/sermons/templates/", "tools/make-website/templates/")
    out = out.replace("tools/sermon-index/sermons/static/", "tools/make-website/static/")
    return re.sub(r"\n{3,}", "\n\n", out)


# The flow ----------------------------------------------------------------------------


def flow_text(import_tool: str) -> str:
    where = "podcast feed" if import_tool == "import-podcast" else "YouTube playlist"
    return f'''title = "Website from what is already posted"
about = "Every sermon in the church's {where} gets a transcript, a summary and topics, and a page on the website."
starts = "Whenever a new sermon has been posted, run `uv run kit go --start`. It finds new sermons and does every step that code can do. `uv run kit next` then says what is left, and for whom."

[steps.import]
tool = "{import_tool}"

[steps.fetch]
tool = "fetch-recording"
after = ["import"]

[steps.transcribe]
tool = "transcribe"
after = ["fetch"]

[steps.read]
tool = "read-transcript"
after = ["transcribe"]

[steps.publish]
tool = "send"
after = ["read"]
note = "Leave this step out if someone commits and pushes the church's folder by hand."
'''


# Records -----------------------------------------------------------------------------


def convert(old: dict, stored: dict, corrected: set[str], transcript: dict | None, ctx: dict) -> dict:
    """One sermon's earlier record, summary file and corrections as a record in the new
    format. `corrected` holds the keys a person set in overrides.json."""
    at, tool, place = ctx["at"], ctx["import_tool"], ctx["place"]
    new: dict = {"id": old["id"]}
    filled: dict = {}

    def by_tool(name: str = tool, **more) -> dict:
        return {"by": "tool", "tool": name, "at": at, **more}

    def take(piece: str, value, old_key: str | None = None) -> None:
        if value in (None, "", [], {}, 0):
            return
        new[piece] = value
        if (old_key or piece) not in corrected:
            filled[piece] = by_tool()

    take("title", old.get("title"))
    take("date", old.get("date"))
    take("speaker", old.get("speaker") or ctx["speaker"])
    take("passage", old.get("passage"))
    take("description", old.get("summary"), "summary")
    take("duration", old.get("duration"))
    take("published", old.get("published"))
    picture = https(old.get("image") or "")
    if picture.startswith("https://"):
        take("picture", {"url": picture}, "image")

    # Where it is posted.
    places: dict = {}
    video_id = old.get("youtube_id") or ""
    if ctx["youtube"]:
        video_id = video_id or old.get("guid", "")
        entry = {"id": video_id, "url": https(old.get("link") or "") or f"https://www.youtube.com/watch?v={video_id}"}
    else:
        entry = {"id": old.get("guid", "")}
        if https(old.get("link") or "").startswith("https://"):
            entry["url"] = https(old["link"])
        if https(old.get("audio_url") or "").startswith("https://"):
            entry["audio"] = https(old["audio_url"])
        if old.get("audio_bytes"):
            entry["bytes"] = int(old["audio_bytes"])
    if old.get("published"):
        entry["at"] = old["published"]
    places[place] = {k: v for k, v in entry.items() if v not in ("", None)}
    filled[f"places.{place}"] = by_tool()
    posted = {name: https(url) for name, url in (old.get("published_to") or {}).items() if isinstance(url, str)}
    if video_id and not ctx["youtube"]:  # a podcast sermon that is on YouTube as well
        places["youtube"] = {"id": video_id, "url": posted.pop("youtube", "") or f"https://www.youtube.com/watch?v={video_id}"}
        if "youtube_id" not in corrected:
            filled["places.youtube"] = {"by": "agent", "tool": "", "at": at}
    for name, url in posted.items():
        if not url.startswith("https://") or any(p.get("url") == url for p in places.values()):
            continue  # the same page as a place already written
        places.setdefault(name, {})["url"] = url
        filled.setdefault(f"places.{name}", {"by": "agent", "tool": "", "at": at})
    new["places"] = places

    if old.get("source_file"):
        name = str(old["source_file"])
        new["recording"] = {"file": name, "original": name, "kind": "video" if Path(name).suffix.lower() in _VIDEO else "audio"}
        filled["recording"] = {"by": "agent", "tool": "", "at": at}
    if old.get("hidden"):
        new["hidden"] = True
    if old.get("transcript_note"):
        new["note"] = old["transcript_note"]

    # The summary file, folded in.
    if stored:
        model = stored.get("model", "")

        def by_agent(**more) -> dict:
            return {"by": "agent", "tool": "read-transcript", "at": at, **({"model": model} if model else {}), **more}

        if stored.get("summary"):
            new["summary"], filled["summary"] = stored["summary"], by_agent()
        if stored.get("title") and stored["title"] != new.get("title") and "title" not in corrected:
            filled["title"] = by_agent(**({"was": new["title"]} if new.get("title") else {}))
            new["title"] = stored["title"]
        anchor, passage = stored.get("anchor", ""), new.get("passage", "")
        if not passage:
            if anchor:
                new["passage"], filled["passage"] = anchor, by_agent()
            elif stored.get("topical"):
                new["topical"], filled["topical"] = True, by_agent()
        elif anchor and narrows(anchor, passage) and "passage" not in corrected:
            new["passage"], filled["passage"] = anchor, by_agent(was=passage)
        if stored.get("topics"):
            new["topics"], filled["topics"] = stored["topics"], by_agent()
        sections = [s for s in stored.get("sections") or [] if s.get("start", 0) < s.get("end", 0)]
        if sections:
            new["sections"], filled["sections"] = sections, by_agent()
        if ctx["whole_service"] and stored.get("sermon") and "sermon" not in old:
            new["bounds"], filled["bounds"] = stored["sermon"], by_agent()
    if ctx["whole_service"] and isinstance(old.get("sermon"), dict):
        new["bounds"] = old["sermon"]  # a person's correction
    bounds = new.get("bounds")
    if bounds is not None and not 0 <= bounds.get("start", -1) < bounds.get("end", 0):
        new.pop("bounds")
        filled.pop("bounds", None)

    steps = {"import": {"at": at, "tool": tool, "by": "tool", "note": NOTE}}
    if transcript:
        new["transcript"] = {"file": f"transcripts/{old['id']}.json", "model": transcript.get("model", ""),
                             "duration": transcript.get("duration", 0)}
        filled["transcript"] = by_tool("transcribe")
        steps["fetch"] = {"at": at, "tool": "fetch-recording", "by": "tool", "note": NOTE}
        steps["transcribe"] = {"at": at, "tool": "transcribe", "by": "tool", "note": NOTE}
    if stored.get("summary"):
        steps["read"] = {"at": at, "tool": "read-transcript", "by": "agent", "note": NOTE}
        steps["publish"] = {"at": at, "tool": "send", "by": "tool", "note": NOTE}
    new["flow"] = {"name": ctx["flow"], "steps": steps}
    if {"fetch", "transcribe", "read", "publish"} <= steps.keys():
        new["flow"]["finished"] = at
    new["filled"] = filled
    new.update({key: value for key, value in old.items() if key not in OLD_RECORD_KEYS})
    return new


def old_transcript(path: Path) -> bool:
    """True for a transcript written the earlier way, with each number on its own line."""
    with path.open(encoding="utf-8") as file:
        lines = [file.readline() for _ in range(5)]
    return lines[4].strip() == "["


def is_old(record: dict) -> bool:
    return "places" not in record and any(key in record for key in ("guid", "audio_url", "link", "youtube_id"))


# What a church made for itself moves to custom/ -------------------------------------


def _only_cache(folder: Path) -> bool:
    return all(p.name == "__pycache__" or "__pycache__" in p.parts for p in folder.rglob("*"))


def own_tools() -> list[Path]:
    """Folders in tools/ that did not come with the kit: a church's own, from before
    custom/ existed."""
    from .check import KIT_TOOLS, WAS_A_TOOL

    base = ROOT / "tools"
    if not base.is_dir():
        return []
    return [p for p in sorted(base.iterdir())
            if p.is_dir() and p.name not in KIT_TOOLS and p.name not in WAS_A_TOOL and p.name != "__pycache__" and not _only_cache(p)]


def move_custom(dry_run: bool) -> bool:
    """Move a church's own tools from tools/ to custom/tools/, and call them custom-<name>
    everywhere they are named. Returns whether there was anything to do."""
    from . import CUSTOM, CUSTOM_PREFIX

    def say(line: str) -> None:
        print(("would: " if dry_run else "") + line)

    did = False
    stale = ROOT / "tools" / "sermon-index"  # the website was called this once; only caches are left behind
    if stale.is_dir() and _only_cache(stale) and not dry_run:
        shutil.rmtree(stale)
    for name in ("church.toml", "config/make-website.toml"):
        path = ROOT / name
        if path.exists() and "tools/sermon-index/" in (text := path.read_text(encoding="utf-8")):
            did = True
            say(f"point {name} at tools/make-website/, where the website's files now are")
            if not dry_run:
                path.write_text(text.replace("tools/sermon-index/", "tools/make-website/"), encoding="utf-8", newline="\n")
    moved = own_tools()
    for folder in moved:
        did = True
        old, new = folder.name, CUSTOM_PREFIX + folder.name
        say(f"move tools/{old}/ to custom/tools/{old}/. It is called {new} from now on")
        if not (folder / "tool.toml").exists():
            print(f"note: tools/{old}/ has no tool.toml, so it is not a tool yet and no flow can name it. Give it one, "
                  "for one of the kit's tasks or a task of your own in custom/tasks/ (docs/custom.md).")
        renames = [(CONFIG / f"{old}.toml", CONFIG / f"{new}.toml"), (CONFIG / f"{old}.prompt.md", CONFIG / f"{new}.prompt.md"),
                   (ROOT / "resources" / old, ROOT / "resources" / new)]
        for was, now in renames:
            if was.exists():
                say(f"rename {was.relative_to(ROOT).as_posix()} to {now.relative_to(ROOT).as_posix()}")
        if dry_run:
            continue
        (CUSTOM / "tools").mkdir(parents=True, exist_ok=True)
        shutil.move(str(folder), str(CUSTOM / "tools" / old))
        for was, now in renames:
            if was.exists():
                was.rename(now)
    names = {p.name for p in moved}
    if names:
        named = re.compile(r'''^(\s*tool\s*=\s*)(["\'])(''' + "|".join(map(re.escape, sorted(names))) + r''')\2''', re.M)
        for path in sorted(FLOWS.glob("*.toml")):
            text = path.read_text(encoding="utf-8")
            new_text = named.sub(lambda m: f"{m[1]}{m[2]}{CUSTOM_PREFIX}{m[3]}{m[2]}", text)
            if new_text != text:
                say(f"name them so in flows/{path.name}")
                if not dry_run:
                    path.write_text(new_text, encoding="utf-8", newline="\n")
        touched = 0
        for path in sorted(SERMON_DIR.glob("*.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            notes = [*(record.get("filled") or {}).values(), *((record.get("flow") or {}).get("steps") or {}).values(),
                     *(record.get("sources") or {}).values(), *(record.get("history") or [])]
            mine = [n for n in notes if isinstance(n, dict) and n.get("tool") in names]
            for note in mine:
                note["tool"] = CUSTOM_PREFIX + note["tool"]
            if mine:
                touched += 1
                if not dry_run:
                    records.write_json(path, record)
        if touched:
            say(f"name them so in {touched} sermons' records")
    return did


# From tools that each knew their own outside system, to providers (0.5) ---------------

# The posting tools that have gone, and the place each now posts to through `post`.
WAS_POSTING = {"post-youtube": "youtube", "post-podcast": "spotify", "post-facebook": "facebook"}
# The two tools that saved to GitHub, and the way in to the provider each was.
WAS_SAVING = {"push-to-github": ("git-push", "can_push"), "send-to-github": ("token", "can_send")}
# Which of a posting tool's settings is now the provider's.
PROVIDER_SETTINGS = {"youtube": ("visibility", "playlist"), "spotify": ("send",), "facebook": ()}


def _provider_text(provider: str, values: dict, why: str) -> str:
    lines = [f"# How this church gets in to the provider `{provider}`, and its settings for it.",
             f"# `uv run kit provider {provider}` shows every way in, every setting and what is in force.",
             f"# {why}", ""]
    lines += [f"{key} = {_toml(value)}" for key, value in values.items() if not isinstance(value, dict)]
    for key, table in values.items():
        if isinstance(table, dict) and table:
            lines += ["", f"[{key}]"] + [f"{k} = {_toml(v)}" for k, v in table.items()]
    return "\n".join(lines) + "\n"


def _step_blocks(text: str) -> list[tuple[int, int, str]]:
    """Each [steps.<id>] block of a flow file: where it starts and ends, and its id."""
    heads = list(re.finditer(r"^\[steps\.([^\]]+)\][^\n]*\n", text, re.M))
    tables = [m.start() for m in re.finditer(r"^\[", text, re.M)]
    out = []
    for head in heads:
        end = next((t for t in tables if t > head.start()), len(text))
        out.append((head.start(), end, head.group(1)))
    return out


def _flow_to_providers(text: str) -> tuple[str, set[str], dict]:
    """A flow file with the tools that have gone renamed. Returns it, the old tools it
    named, and what its steps gave those tools that is now a provider's to hold:
    {provider: {setting: value}}."""
    named: set[str] = set()
    moved: dict[str, dict] = {}
    try:
        steps = tomllib.loads(text).get("steps", {})
    except tomllib.TOMLDecodeError:
        return text, named, moved
    for start, end, step_id in reversed(_step_blocks(text)):
        block = text[start:end]
        tool = re.search(r'^(\s*tool\s*=\s*)(["\'])([^"\']+)\2[ \t]*$', block, re.M)
        if not tool:
            continue
        old = tool.group(3)
        if old in WAS_SAVING:
            named.add(old)
            block = block[:tool.start()] + f'{tool.group(1)}"save"' + block[tool.end():]
        elif old in WAS_POSTING:
            named.add(old)
            place = WAS_POSTING[old]
            block = block[:tool.start()] + f'{tool.group(1)}"post"' + block[tool.end():]
            given = re.search(r"^(\s*with\s*=\s*)\{[^\n]*\}[ \t]*$", block, re.M)
            had = dict((steps.get(step_id) or {}).get("with") or {})
            had.pop("place", None)
            theirs = {k: had.pop(k) for k in ("how", *PROVIDER_SETTINGS[place]) if k in had}
            if theirs:
                moved.setdefault(place, {}).update(theirs)
            if given:
                inner = ", ".join([f'place = "{place}"', *[f"{k} = {_toml(v)}" for k, v in had.items()]])
                block = block[:given.start()] + given.group(1) + "{ " + inner + " }" + block[given.end():]
            else:
                at = block.index("\n", block.index(f'{tool.group(1)}"post"')) + 1
                block = block[:at] + f'with = {{ place = "{place}" }}\n' + block[at:]
        text = text[:start] + block + text[end:]
    if "post-podcast" in named:  # what is written for the place is written for Spotify now
        for start, end, _ in reversed(_step_blocks(text)):
            block = text[start:end]
            if re.search(r'^\s*tool\s*=\s*["\']write-posts["\']', block, re.M):
                block = re.sub(r'^(\s*with\s*=.*)$', lambda m: m.group(1).replace('"podcast"', '"spotify"'), block, flags=re.M)
                text = text[:start] + block + text[end:]
    return text, named, moved


def to_providers(dry_run: bool) -> bool:
    """Move a church from the tools that each knew their own outside system (post-youtube,
    post-podcast, post-facebook, push-to-github, send-to-github) to `post` and `send`,
    which work through providers. Returns whether there was anything to do."""
    def say(line: str) -> None:
        print(("would: " if dry_run else "") + line)

    did = False
    named: set[str] = set()
    from_steps: dict[str, dict] = {}
    for path in sorted(FLOWS.glob("*.toml")):
        text = path.read_text(encoding="utf-8")
        new_text, found, theirs = _flow_to_providers(text)
        named |= found
        for provider, values in theirs.items():
            from_steps.setdefault(provider, {}).update(values)
        if new_text != text:
            did = True
            say(f"flows/{path.name}: " + ", ".join(
                f"{old} becomes `{'send' if old in WAS_SAVING else 'post'}`"
                + (f" for the place \"{WAS_POSTING[old]}\"" if old in WAS_POSTING else "") for old in sorted(found)))
            if not dry_run:
                path.write_text(new_text, encoding="utf-8", newline="\n")

    resources = ROOT / "resources"
    for old, provider in WAS_POSTING.items():
        path = CONFIG / f"{old}.toml"
        if not path.exists() and not (old in named or provider in from_steps):
            continue
        did = True
        given = tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        given = {**from_steps.get(provider, {}), **given}  # what a step gave the tool; the church's own file wins
        values: dict = {"way": "website"}
        values.update({k: given[k] for k in PROVIDER_SETTINGS[provider] if k in given})
        confirmed = {k: v for k, v in (given.get("setup") or {}).items() if k == "trial_post"}
        if confirmed:
            values["setup"] = confirmed
        notes = [str(given[k]).strip() for k in ("how", "instructions") if str(given.get(k) or "").strip()]
        say(f"{'config/' + old + '.toml becomes' if path.exists() else 'write'} config/{provider}.toml (the way in is set to \"website\"; change it if this church "
            f"posts through its agent's own connection)" + (f", and what it said of how this church posts there becomes "
            f"resources/{provider}/notes.md" if notes else ""))
        if dry_run:
            continue
        target = CONFIG / f"{provider}.toml"
        if not target.exists():
            target.write_text(_provider_text(provider, values, f"Moved here from config/{old}.toml by `uv run kit migrate`."), encoding="utf-8", newline="\n")
        elif lost := {k: v for k, v in values.items() if tomllib.loads(target.read_text(encoding="utf-8")).get(k, v) != v}:
            print(f"note: config/{provider}.toml is there already, and is kept. config/{old}.toml said otherwise of "
                  f"{', '.join(f'{k} ({_toml(v)})' if not isinstance(v, dict) else k for k, v in lost.items())}. Check which is right.")
        if notes:
            note = resources / provider / "notes.md"
            note.parent.mkdir(parents=True, exist_ok=True)
            before = note.read_text(encoding="utf-8").rstrip() + "\n\n" if note.exists() else f"# This church's notes on getting in to {provider}\n\n"
            note.write_text(before + f"## How this church posts here (written for {old}, before providers)\n\n" + "\n\n".join(notes) + "\n",
                            encoding="utf-8", newline="\n")
        path.unlink(missing_ok=True)

    saving = [old for old in WAS_SAVING if (CONFIG / f"{old}.toml").exists()]
    used = [old for old in WAS_SAVING if old in named]
    if saving or used:
        did = True
        first = next((old for old in ("send-to-github", "push-to-github") if old in used), (saving or used)[0])
        values = {"way": WAS_SAVING[first][0]}
        setup, message = {}, None
        for old in saving:
            given = tomllib.loads((CONFIG / f"{old}.toml").read_text(encoding="utf-8"))
            values.update({k: given[k] for k in ("paths", "repository", "branch", "credential") if k in given})
            message = given.get("message", message)
            if any((given.get("setup") or {}).values()):
                setup[WAS_SAVING[old][1]] = True
                if old != first:
                    values["fallback"] = [WAS_SAVING[old][0]]
        if setup:
            values["setup"] = setup
        say(f"config/github.toml: this church saved its work with {first}, so its way in to GitHub is \"{values['way']}\""
            + (f"; {', '.join('config/' + old + '.toml' for old in saving)} is folded into it" if saving else ""))
        if not dry_run:
            target = CONFIG / "github.toml"
            if not target.exists():
                CONFIG.mkdir(parents=True, exist_ok=True)
                target.write_text(_provider_text("github", values, "Moved here by `uv run kit migrate` from the tool this church saved with."),
                                  encoding="utf-8", newline="\n")
            if message is not None and not (CONFIG / "send.toml").exists():
                (CONFIG / "send.toml").write_text(config_text("send", {"message": message}), encoding="utf-8", newline="\n")
            for old in saving:
                (CONFIG / f"{old}.toml").unlink()

    if "post-podcast" in named or (CONFIG / "spotify.toml").exists() or (dry_run and (CONFIG / "post-podcast.toml").exists()):
        for name, what in (("write-posts", "what is written for the podcast is written for the place \"spotify\""),
                           ("posted-everywhere", "the place it holds sermons to is \"spotify\"")):
            path = CONFIG / f"{name}.toml"
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            new_text = re.sub(r"^(\s*places\s*=.*)$", lambda m: m.group(1).replace('"podcast"', '"spotify"'), text, flags=re.M)
            new_text = new_text.replace("[per_place.podcast]", "[per_place.spotify]")
            if new_text != text:
                did = True
                say(f"config/{name}.toml: {what}")
                if not dry_run:
                    path.write_text(new_text, encoding="utf-8", newline="\n")
        waiting = 0
        for path in sorted(SERMON_DIR.glob("*.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            there = record.get("places") if isinstance(record.get("places"), dict) else {}
            written = {k: v for k, v in (there.get("podcast") or {}).items() if k in ("title", "words")}
            if "type" in record or not written.get("words") or (record.get("flow") or {}).get("finished") or "spotify" in there or there["podcast"].get("id"):
                continue
            waiting += 1
            if not dry_run:
                there["spotify"] = written
                filled = record.get("filled") or {}
                if "wording.podcast" in filled:
                    filled["wording.spotify"] = filled["wording.podcast"]
                records.write_json(path, record)
        if waiting:
            did = True
            say(f"{waiting} sermon(s) not yet through their flow have wording written for the podcast: copy it for \"spotify\"")
    if did:
        print("note: posting and saving now work through providers. `uv run kit providers` lists them with the way in chosen "
              "for each; `uv run kit provider NAME` says what each way needs. Read docs/providers-and-ways-in.md.")
        print("note: the church is told and asked things in the agent's chat unless config/notify.toml says otherwise. A church "
              "that approves by email wants `ask = \"email\"` there (docs/providers-and-ways-in.md, \"Telling and asking the church\").")
    return did


# Sermons come in through providers (0.6) ----------------------------------------------

# A tool's settings that are now its provider's: (tool, setting) -> (provider, setting).
WAS_SOURCE = {
    ("import-youtube", "playlist"): ("youtube", "import_from"),
    ("import-youtube", "pause"): ("youtube", "pause"),
    ("import-podcast", "feed"): ("podcast", "feed"),
    ("spotify", "feed"): ("podcast", "feed"),
}


def _drop_keys(text: str, keys) -> str:
    """A TOML file's text without these top-level keys (each written on one line)."""
    out, top = [], True
    for line in text.splitlines(keepends=True):
        if re.match(r"^\s*\[", line):
            top = False
        if top and any(re.match(rf"^\s*{re.escape(k)}\s*=", line) for k in keys):
            continue
        out.append(line)
    return "".join(out)


def _add_keys(path: Path, values: dict, why: str) -> None:
    """Write top-level keys into a settings file, above its first table, or begin one."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_provider_text(path.stem, values, why), encoding="utf-8", newline="\n")
        return
    text = path.read_text(encoding="utf-8")
    lines = [f"{k} = {_toml(v)}" for k, v in values.items()]
    found = re.search(r"^\s*\[", text, re.M)
    at = found.start() if found else len(text)
    before = text[:at].rstrip("\n")
    before += "\n\n" if before else ""
    block = f"# {why}\n" + "\n".join(lines) + "\n" + ("\n" if found else "")
    path.write_text(before + block + text[at:], encoding="utf-8", newline="\n")


def to_sources(dry_run: bool) -> bool:
    """Move the settings of the tools that bring sermons in to their providers: the
    playlist import-youtube read becomes `import_from` in config/youtube.toml (beside the
    `playlist` a posted video goes into), its pause goes with it, and the podcast feed's
    address, which import-podcast and Spotify each kept, is held once, as `feed` in
    config/podcast.toml. A flow step that gave one of these is moved too. Returns
    whether there was anything to do."""
    def say(line: str) -> None:
        print(("would: " if dry_run else "") + line)

    moving: dict[str, dict] = {}  # provider -> {setting: (value, where it came from)}
    dropping: dict[Path, list[str]] = {}
    notes = []

    def take(provider: str, key: str, value, where: str) -> None:
        held = moving.setdefault(provider, {})
        if key in held and held[key][0] != value:
            notes.append(f"note: {where} gave `{key}` as {_toml(value)}, and {held[key][1]} as {_toml(held[key][0])}. "
                         f"config/{provider}.toml keeps the second. Check it is the right one.")
            return
        held.setdefault(key, (value, where))

    for (tool, key), (provider, setting) in WAS_SOURCE.items():
        path = CONFIG / f"{tool}.toml"
        if not path.exists():
            continue
        given = tomllib.loads(path.read_text(encoding="utf-8"))
        if key in given:
            if str(given[key]).strip():
                take(provider, setting, given[key], f"config/{tool}.toml")
            dropping.setdefault(path, []).append(key)
    for path in sorted(FLOWS.glob("*.toml")):
        text = path.read_text(encoding="utf-8")
        try:
            steps = tomllib.loads(text).get("steps", {})
        except tomllib.TOMLDecodeError:
            continue
        new_text = text
        for start, end, step_id in reversed(_step_blocks(new_text)):
            step = steps.get(step_id) or {}
            given = dict(step.get("with") or {})
            moved = {k: given.pop(k) for k in list(given) if (step.get("tool"), k) in WAS_SOURCE}
            if not moved:
                continue
            for key, value in moved.items():
                provider, setting = WAS_SOURCE[(step["tool"], key)]
                take(provider, setting, value, f"flows/{path.name}, the step {step_id}")
            block = new_text[start:end]
            line = re.search(r"^(\s*with\s*=\s*)\{[^\n]*\}[ \t]*\n?", block, re.M)
            if line:
                rest = ", ".join(f"{k} = {_toml(v)}" for k, v in given.items())
                block = block[:line.start()] + (f"{line.group(1)}{{ {rest} }}\n" if rest else "") + block[line.end():]
                new_text = new_text[:start] + block + new_text[end:]
        if new_text != text:
            say(f"flows/{path.name}: what a step gave about where sermons come from moves to the provider's settings")
            if not dry_run:
                path.write_text(new_text, encoding="utf-8", newline="\n")
    did = bool(moving or dropping)
    for provider, values in moving.items():
        target = CONFIG / f"{provider}.toml"
        have = tomllib.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
        fresh = {k: v for k, (v, _) in values.items() if k not in have}
        for key, (value, where) in values.items():
            if key in have and have[key] != value:
                notes.append(f"note: config/{provider}.toml already has `{key}` as {_toml(have[key])}; {where} gave "
                             f"{_toml(value)}, which is dropped. Check which is right.")
        if fresh:
            say(f"config/{provider}.toml: " + ", ".join(f"`{k}` (from {values[k][1]})" for k in fresh))
            if not dry_run:
                _add_keys(target, fresh, "Moved here by `uv run kit migrate`: sermons come in through providers now.")
    for path, keys in dropping.items():
        say(f"config/{path.name}: take out {', '.join(f'`{k}`' for k in keys)}, which the provider holds now")
        if not dry_run:
            text = _drop_keys(path.read_text(encoding="utf-8"), keys)
            if tomllib.loads(text):
                path.write_text(text, encoding="utf-8", newline="\n")
            else:
                path.unlink()
    for line in notes:
        print(line)
    if did:
        print("note: sermons now come in through providers: import-youtube and fetch-recording through `youtube` "
              "(by yt-dlp), import-podcast and fetch-recording through `podcast`. Read docs/providers-and-ways-in.md.")
    return did


def to_collection(dry_run: bool) -> bool:
    """The cards a church chose and the design its weeks were begun from become the first members
    of its collection (0.8.3), where the item is made new each week."""
    from . import design

    if not design.exists():
        return False
    from .design import collection

    return collection.take_in(dry_run, lambda line: print(("would: " if dry_run else "") + line))


# From 0.7: making and sending ----------------------------------------------------------


def to_make_and_send(dry_run: bool) -> bool:
    """The website is made by the tool `make-website`, and the church's work is saved by
    `save`, which was `send`. Rename each where the church names it. Returns whether there
    was anything to do."""
    def say(line: str) -> None:
        print(("would: " if dry_run else "") + line)

    did = False
    for was, now in (("sermon-index.toml", "make-website.toml"), ("send.toml", "save.toml"), ("send.prompt.md", "save.prompt.md")):
        old, new = CONFIG / was, CONFIG / now
        if not old.exists():
            continue
        if old.suffix == ".toml" and was == "send.toml" and {"what", "to"} & {*tomllib.loads(old.read_text(encoding="utf-8"))}:
            continue  # settings for the tool that is called `send` now
        if new.exists() and not is_example(new.stem, new):
            print(f"note: config/{was} and config/{now} are both there. config/{now} is the one that is read from now on. Put into it what is "
                  f"only in config/{was}, and delete that one.")
            continue
        did = True
        say(f"rename config/{was} to config/{now}")
        if not dry_run:
            old.replace(new)
    for path in (ROOT / "church.toml", CONFIG / "make-website.toml", CONFIG / "sermon-index.toml"):
        if path.exists() and "products/sermon-index/" in (text := path.read_text(encoding="utf-8")):
            did = True
            say(f"point {path.relative_to(ROOT).as_posix()} at tools/make-website/, where the website's files now are")
            if not dry_run:
                path.write_text(text.replace("products/sermon-index/", "tools/make-website/"), encoding="utf-8", newline="\n")
    # What the file says of itself in its remarks, in the kit's own words (what the church wrote of its past is its own): `kit update` may have renamed it already, and leaves what is in it.
    for name, was, now in (("make-website", "sermon-index", "make-website"), ("save", "send", "save")):
        path = CONFIG / f"{name}.toml"
        if dry_run and not path.exists():
            path = CONFIG / f"{was}.toml"
        if not path.exists() or path.stem == "send":
            continue
        text = path.read_text(encoding="utf-8")
        old_name = re.compile(r"(?<=the tool `)sermon-index(?=`)|(?<=the product `)sermon-index(?=`)|(?<=kit tool )sermon-index\b" if was == "sermon-index" else r"(?<=the tool `)send(?=`)|(?<=kit tool )send\b")
        new_text = "\n".join(old_name.sub(now, line) if line.lstrip().startswith("#") else line for line in text.split("\n"))
        if new_text != text:
            did = True
            say(f"config/{name}.toml: its remarks call the tool `{now}`, which was `{was}`")
            if not dry_run:
                path.write_text(new_text, encoding="utf-8", newline="\n")
    for path in sorted(FLOWS.glob("*.toml")):
        text = new_text = path.read_text(encoding="utf-8")
        try:
            steps = tomllib.loads(text).get("steps", {})
        except tomllib.TOMLDecodeError:
            continue
        for start, end, step_id in reversed(_step_blocks(text)):
            step = steps.get(step_id.strip("\"'")) or {}
            if step.get("tool") != "send" or {"what", "to"} & {*step, *(step.get("with") or {})}:
                continue
            block = re.sub(r'^(\s*tool\s*=\s*)(["\'])send\2', r"\1\2save\2", new_text[start:end], count=1, flags=re.M)
            new_text = new_text[:start] + block + new_text[end:]
        if new_text != text:
            did = True
            say(f"flows/{path.name}: the step that saves the church's work names the tool `save`, which was `send`")
            if not dry_run:
                path.write_text(new_text, encoding="utf-8", newline="\n")
    return did


def to_blocks(dry_run: bool) -> bool:
    """The bulletin is put together from blocks, and says how songs and readings are printed
    in words. Write what the church chose in 0.7 the new way."""
    from . import bulletins

    did = False
    files = [(CONFIG / "make-bulletin.toml", None)] + [(p, "make-bulletin") for p in sorted(FLOWS.glob("*.toml"))]
    for path, tool in files:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if tool is None:
            new_text, said = bulletins.moved(text)
        else:
            new_text, said = text, []
            for start, end, _ in reversed(_step_blocks(text)):
                if f'"{tool}"' in (block := text[start:end]):
                    block, more = bulletins.moved(block)
                    new_text, said = new_text[:start] + block + new_text[end:], said + more
        for line in said:
            did = True
            print(("would: " if dry_run else "") + f"{path.relative_to(ROOT).as_posix()}: {line}")
        if said and not dry_run:
            path.write_text(new_text, encoding="utf-8", newline="\n")
    return did


def to_design(dry_run: bool) -> bool:
    """The church's look, from [branding] and each tool's own settings to design/ (kit/design/move.py)."""
    from .design import move

    return move.move(dry_run)


# The whole move ----------------------------------------------------------------------


def main(dry_run: bool = False) -> int:
    if not CHURCH_TOML.exists():
        raise SystemExit(f"{CHURCH_TOML} not found. Run this from the church's folder.")
    text = CHURCH_TOML.read_text(encoding="utf-8")
    from . import moving

    if wrong := moving.unreadable():
        raise SystemExit("Nothing was moved, because this cannot be read:\n  " + "\n  ".join(wrong[:20])
                         + "\nPut it right (git has each file as it was saved last), and run it again.")
    raw = tomllib.loads(text)
    old_settings = raw.get("schema") == 1 or any(name in raw for name in MOVED)
    sermon_files = sorted(SERMON_DIR.glob("*.json"))
    old_transcripts = [p for p in sorted(TRANSCRIPT_DIR.glob("*.json")) if old_transcript(p)]
    old_data = (SUMMARY_DIR.is_dir() or OVERRIDES.exists() or bool(old_transcripts)
                or (records.data_format() is None and bool(sermon_files)))
    if not old_settings and not old_data:
        did = move_custom(dry_run)
        did = to_providers(dry_run) or did
        did = to_sources(dry_run) or did
        did = to_make_and_send(dry_run) or did
        did = to_blocks(dry_run) or did
        did = moving.move(dry_run, lambda line: print(("would: " if dry_run else "") + line)) or did
        did = to_design(dry_run) or did  # after the data: nothing is written while a record cannot be moved, and the marks of a yes are in the data
        moved, did = did, to_collection(dry_run) or did
        if not did and dry_run:
            print("Nothing to move: this church is already in the new layout.")
        elif not did:
            # The flows' pages still follow the kit's tools, which an update may have changed.
            from . import flows

            if flows.stale():
                _write_pages()
            print("Nothing to move: this church is already in the new layout.")
        elif dry_run:
            print("Nothing was changed. Run `uv run kit migrate` to do it.")
        else:
            _write_pages()
            print("Done. Now run `uv run kit check`." + (" Then go on with the steps of the move: docs/updating.md, \"Moving from 0.7 to 0.8\"." if moved else ""))
        return 0

    def say(line: str) -> None:
        print(("would: " if dry_run else "") + line)

    if old_settings:
        old = merge(OLD_DEFAULTS, raw)
        if old["source"].get("type") not in ("rss", "youtube"):
            raise SystemExit("church.toml: [source] type should be \"rss\" or \"youtube\"; the settings cannot be moved until it is.")
    else:  # the settings were moved on an earlier run that stopped before the data
        youtube = (CONFIG / "import-youtube.toml").exists()
        old = merge(OLD_DEFAULTS, {"source": {"type": "youtube" if youtube else "rss"}})
        for name, key in (("import-youtube", "speaker"), ("import-podcast", "speaker")):
            path = CONFIG / f"{name}.toml"
            if path.exists():
                old["source"]["speaker"] = tomllib.loads(path.read_text(encoding="utf-8")).get(key, "")
        path = CONFIG / "read-transcript.toml"
        if path.exists():
            old["features"]["sermon_only"] = bool(tomllib.loads(path.read_text(encoding="utf-8")).get("whole_service"))
    youtube = old["source"]["type"] == "youtube"
    import_tool = "import-youtube" if youtube else "import-podcast"
    ctx = {
        "at": records.now(), "import_tool": import_tool, "place": "youtube" if youtube else "podcast", "youtube": youtube,
        "speaker": old["source"].get("speaker", ""), "whole_service": bool(old["features"]["sermon_only"]), "flow": "website",
    }

    # 1. Settings.
    if old_settings:
        for tool, values in configs(old).items():
            path = CONFIG / f"{tool}.toml"
            if path.exists() and not is_example(tool, path):
                say(f"leave config/{tool}.toml as it is (it already exists)")
                continue
            if path.exists():  # it came with the newer kit when the church updated
                say(f"replace config/{tool}.toml, which holds the kit's examples, with this church's settings ({', '.join(values)})")
            else:
                say(f"write config/{tool}.toml ({', '.join(values)})")
            if not dry_run:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(config_text(tool, values), encoding="utf-8", newline="\n")
    flow_path = FLOWS / "website.toml"
    if not flow_path.exists() and not list(FLOWS.glob("*.toml")):
        say("write flows/website.toml: the job this church was already doing, as a flow")
        if not dry_run:
            flow_path.parent.mkdir(parents=True, exist_ok=True)
            flow_path.write_text(flow_text(import_tool), encoding="utf-8", newline="\n")
    github = CONFIG / "github.toml"
    if not github.exists():
        say("write config/github.toml: this church saved its work with `git push`, so that is the way in chosen")
        if not dry_run:
            github.parent.mkdir(parents=True, exist_ok=True)
            github.write_text("# How this church gets in to GitHub. `uv run kit provider github` describes each way.\n"
                              "way = \"git-push\"\n", encoding="utf-8", newline="\n")

    # 2. Sermon data.
    corrections = json.loads(OVERRIDES.read_text(encoding="utf-8")) if OVERRIDES.exists() else {}
    moved = folded = rewritten = 0
    unknown = [sermon_id for sermon_id in corrections if not (SERMON_DIR / f"{sermon_id}.json").exists()]
    for path in sermon_files:
        record = json.loads(path.read_text(encoding="utf-8"))
        if not is_old(record):
            continue
        correction = corrections.get(record["id"], {})
        record = {**record, **correction}  # corrections were applied at each sync; make sure of it
        summary_path = SUMMARY_DIR / f"{record['id']}.json"
        stored = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}
        transcript_path = TRANSCRIPT_DIR / f"{record['id']}.json"
        transcript = json.loads(transcript_path.read_text(encoding="utf-8")) if transcript_path.exists() else None
        new = convert(record, stored, set(correction), transcript, ctx)
        moved, folded = moved + 1, folded + bool(stored)
        if not dry_run:
            records.write_json(path, new)
    for path in old_transcripts:
        rewritten += 1
        if not dry_run:
            records.write_transcript(path.stem, json.loads(path.read_text(encoding="utf-8")))
    say(f"move {moved} sermon records to the new format ({folded} with their summary folded in)")
    say(f"rewrite {rewritten} transcripts with one sentence on a line")
    if corrections:
        say(f"apply the corrections in data/overrides.json to {len(corrections) - len(unknown)} sermons as a person's word, and remove the file")
    for sermon_id in unknown:
        print(f"note: data/overrides.json names {sermon_id}, which has no record. Its corrections are dropped.")
    if SUMMARY_DIR.is_dir():
        say("remove data/summaries/ (every summary is in its sermon's record now)")
    if not ctx["whole_service"] and any("sermon" in c for c in corrections.values()):
        print("note: some corrections give a sermon's start and end, but finding the sermon in a whole service was "
              "turned off, so they are not carried over.")
    if not dry_run:
        if SUMMARY_DIR.is_dir():
            shutil.rmtree(SUMMARY_DIR)
        OVERRIDES.unlink(missing_ok=True)
        records.write_json(records.MARKER, {"format": 2})

    # 3. church.toml last, so a run that stops early can be run again.
    if old_settings:
        say("rewrite church.toml: [church] and [branding] stay, the tools' sections go, schema becomes 2")
        if not dry_run:
            CHURCH_TOML.write_text(church_text(text), encoding="utf-8", newline="\n")
        if old["weekly"]["run_by"] == "actions":
            print("note: GitHub used to find, transcribe and summarize new sermons by itself on a schedule. The kit no "
                  "longer ships that schedule: GitHub rebuilds the website when something is pushed, and nothing else. "
                  "docs/on-a-schedule.md shows how to have GitHub run a flow on a clock again.")

    if (ROOT / "agent" / "flow.md").exists():
        print("note: agent/flow.md described the work step by step. The flow in flows/ is the job now, and nothing "
              "reads agent/flow.md. Write its steps into a flow with the church (docs/your-own-flow.md), move what it "
              "says about each tool into config/, then delete it.")
    if (ROOT / "agent" / "tools").is_dir():
        print("note: agent/tools/ holds tools the agent wrote. A church's own tools now live in custom/tools/, "
              "each in a folder with a tool.toml (docs/custom.md). Move them there.")
    move_custom(dry_run)
    to_providers(dry_run)
    to_sources(dry_run)
    to_make_and_send(dry_run)
    to_blocks(dry_run)
    if dry_run:
        say("move the data on from there to data format 3")
        to_design(dry_run)
        print("Nothing was changed. Run `uv run kit migrate` to do it.")
        return 0
    _forget()
    moving.move(False, say)
    to_design(False)
    _write_pages()
    print("Done. Now run `uv run kit check`. Then go on with the steps of the move: docs/updating.md, \"Moving from 0.7 to 0.8\".")
    return 0


def _forget() -> None:
    """Read the settings, the tools and the contracts afresh: they were changed just now."""
    from . import contracts, flows, settings, tools

    settings.settings.cache_clear()
    tools.config.cache_clear()
    tools.every.cache_clear()
    contracts.pieces.cache_clear()
    contracts.tasks.cache_clear()
    for cached in (getattr(flows, "every", None), getattr(flows, "get", None)):
        if hasattr(cached, "cache_clear"):
            cached.cache_clear()


def _write_pages() -> None:
    """Write the flows' pages with the new settings and names in force."""
    from . import flows

    _forget()
    for path in flows.write_pages():
        print(f"wrote {flows.name_of(path)}")
