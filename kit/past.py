"""What git proves of the past of a church's sermons, for the move to data format 3: which
version of the kit saved each part, when a record was first there, and what was changed
after it had finished its flow. Nothing is guessed: what git does not show is left out, and
every line taken from it says `"from": "git"`.

The version of the kit is the one in pyproject.toml in the very commit that first held a
part. A copy of the repository that has only its newest commits proves nothing about what
its oldest one holds, so that one is not asked.
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from datetime import datetime

from . import ROOT, contracts, history

SERMONS, TRANSCRIPTS = "data/sermons", "data/transcripts"
PIECES = ("title", "date", "speaker", "passage", "topical", "description", "summary", "topics", "sections", "picture", "bounds", "hidden", "altered", "note")


@dataclass
class Saved:
    """One sermon's file as one commit had it."""

    at: str
    kit: str
    subject: str
    held: dict
    proves: bool = True  # False for the oldest commit of a copy with only the newest ones


@dataclass
class Past:
    sermons: dict[str, list[Saved]] = field(default_factory=dict)  # oldest first
    transcripts: dict[str, list[Saved]] = field(default_factory=dict)
    shallow: bool = False

    def kits(self, sermon_id: str):
        """Which version of the kit wrote an entry of `filled`, or noted that a flow had
        finished, for `format3.convert`: "" where git does not prove it."""
        saved = self.sermons.get(sermon_id, [])

        def version(entry: dict) -> str:
            for s in saved:
                if "finished" in entry:
                    there = (s.held.get("flow") or {}).get("finished") == entry["finished"]
                else:
                    there = any(isinstance(e, dict) and e.get("at") == entry.get("at") and e.get("tool") == entry.get("tool") and e.get("by") == entry.get("by")
                                for e in (s.held.get("filled") or {}).values())
                if there:
                    return s.kit if s.proves and entry.get("at", entry.get("finished")) else ""
            return ""

        return version


def _git(*args: str, given: bytes | None = None) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, input=given, capture_output=True, check=True).stdout


def _objects(names: list[str]) -> list[bytes | None]:
    """Many files as many commits had them, asked of git at once."""
    out, at, got = _git("cat-file", "--batch", given="".join(f"{n}\n" for n in names).encode()), 0, []
    for _ in names:
        end = out.index(b"\n", at)
        head = out[at:end].split()
        at = end + 1
        if len(head) == 3 and head[1] == b"blob":
            size = int(head[2])
            got.append(out[at:at + size])
            at += size + 1
        else:
            got.append(None)
    return got


def read() -> Past:
    """The past of every sermon, from git; an empty one where there is no git to ask."""
    past = Past()
    try:
        if _git("rev-parse", "--show-toplevel").decode().strip() != str(ROOT.resolve()):
            return past
        past.shallow = _git("rev-parse", "--is-shallow-repository").strip() == b"true"
        edge = set((ROOT / _git("rev-parse", "--git-path", "shallow").decode().strip()).read_text().split()) if past.shallow else set()
        log = _git("log", "--reverse", "--topo-order", "--format=%x01%H%x00%cI%x00%s", "--name-only", "--no-renames", "--", SERMONS, TRANSCRIPTS)
    except (OSError, subprocess.CalledProcessError):
        return past
    commits, wanted = [], []
    for block in log.decode("utf-8", "replace").split("\x01")[1:]:
        head, _, names = block.partition("\n")
        commit, at, subject = head.split("\x00")
        commits.append((commit, at, subject))
        wanted += [(len(commits) - 1, name) for name in names.split("\n") if name.endswith(".json")]
    versions = {}
    for (commit, *_), text in zip(commits, _objects([f"{c[0]}:pyproject.toml" for c in commits])):
        found = re.search(rb'^version\s*=\s*"([^"]+)"', text or b"", re.M)
        versions[commit] = found.group(1).decode() if found else ""
    for start in range(0, len(wanted), 400):  # some at a time: the transcripts are large
        part = wanted[start:start + 400]
        for (n, name), raw in zip(part, _objects([f"{commits[n][0]}:{name}" for n, name in part])):
            try:
                held = json.loads(raw) if raw is not None else None
            except ValueError:
                continue
            if not isinstance(held, dict):
                continue  # taken away in that commit
            commit, at, subject = commits[n]
            folder, _, file = name.rpartition("/")
            if folder == TRANSCRIPTS:
                held = {"words": hash(json.dumps(held.get("segments")))}
            where = past.sermons if folder == SERMONS else past.transcripts
            where.setdefault(file[:-5], []).append(Saved(at, versions[commit], subject, held, commit not in edge))
    return past


def _line(saved: Saved, what: str, **more) -> dict:
    return {"at": saved.at, **({"kit": saved.kit} if saved.kit else {}), "what": what, **{k: v for k, v in more.items() if v not in (None, "", [], {})}, "from": "git"}


def _parts(old: dict, new: dict) -> dict[str, object]:
    """What differs between two versions of a record, by its name now, with what it was."""
    out = {contracts.called_now(p) if p != "hidden" else "public": old.get(p) for p in PIECES if old.get(p) != new.get(p)}
    if "public" in out:
        out["public"] = not out["public"]
    for place in dict.fromkeys((*(old.get("places") or {}), *(new.get("places") or {}))):
        if (old.get("places") or {}).get(place) != (new.get("places") or {}).get(place):
            out[f"media.{contracts.slug(place)}"] = None
    return out


def lines(past: Past, sermon_id: str) -> list[dict]:
    """The lines of history that git proves of one sermon, oldest first."""
    saved, out = past.sermons.get(sermon_id, []), []
    if not saved:
        return out
    first = saved[0]
    if first.proves:
        gave = (first.held.get("filled") or {}).get("date") or (first.held.get("filled") or {}).get("title") or {}
        line = _line(first, "made", by=gave.get("by"), tool=gave.get("tool"))
        # It was there before it was saved, by the times it gives itself.
        said = [e["at"] for e in (*(first.held.get("filled") or {}).values(), *((first.held.get("flow") or {}).get("steps") or {}).values())
                if isinstance(e, dict) and e.get("at") and 0 < _time(e["at"]) < _time(first.at)]
        out.append({**line, "at": min(said, key=_time, default=first.at)})
    ended = ""  # when it had finished its flow, as it was saved
    for before, after in zip(saved, saved[1:]):
        if "filled" not in before.held and "filled" in after.held and "guid" in before.held:
            out.append(_line(after, "moved", note="To data format 2."))
            ended = ended or (after.held.get("flow") or {}).get("finished", "") and after.at
            continue
        ended = ended or (before.held.get("flow") or {}).get("finished", "") and before.at
        if not ended:
            continue
        if parts := _parts(before.held, after.held):
            now, was = after.held.get("filled") or {}, before.held.get("filled") or {}
            fresh = [e for k, e in now.items() if was.get(k) != e]
            one = fresh[0] if fresh and all((e.get("by"), e.get("tool")) == (fresh[0].get("by"), fresh[0].get("tool")) for e in fresh) else {}
            out.append(_line(after, "changed", by=one.get("by"), tool=one.get("tool"), parts=list(parts),
                             was={k: v for k, v in parts.items() if history.short(v)}, note=after.subject))
    ended = ended or next((s.at for s in saved if (s.held.get("flow") or {}).get("finished")), "")
    words = past.transcripts.get(sermon_id, [])
    for before, after in zip(words, words[1:]):
        if before.held != after.held and ended and _time(after.at) > _time(ended):
            same = next((line for line in out if line["at"] == after.at and line["what"] == "changed"), None)
            if same:
                same["parts"].append("transcript")
            else:
                out.append(_line(after, "changed", parts=["transcript"], note=after.subject))
    return sorted(out, key=lambda line: _time(line["at"]))


def _time(at: str) -> float:
    try:
        return datetime.fromisoformat(at).timestamp()
    except ValueError:
        return 0


def weave(record: dict, more: list[dict]) -> None:
    """Put these lines among those the record has, by when each was."""
    held = [*more, *(record.get("history") or [])]
    if held:
        record["history"] = sorted(held, key=lambda line: _time(line.get("at", "")))
