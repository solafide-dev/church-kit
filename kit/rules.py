"""Checks: rules `uv run kit check` holds every sermon to, beside what the kit always
checks.

A check of the church's own is a file in custom/checks/, <name>.toml, and is called
custom-<name>:

    title = "Every sermon has a passage"
    about = "We preach through books, so a sermon with no passage is a mistake."
    level = "error"            # "error" stops the website being published; "warning" does not
    sermons = "public"         # "public": those on the website. "all": every record
    since = "2026-01-01"       # optional: only sermons dated on or after this day
    needs = ["passage"]        # pieces each sermon must have
    places = ["youtube"]       # optional: places each sermon must be posted to

    [shape.title]              # optional: more that a piece must fit, as JSON Schema
    maxLength = 60

For a rule those cannot say, a <name>.py beside it with `def check(record) -> list[str]`
returns a line for each thing wrong with one sermon. A check reads; it never changes a
record.

The kit ships checks too, in checks/ beside tools/, in the same format and called by
their plain names. Those are off until a church turns one on, in config/<name>.toml:

    on = true
    since = "2026-01-01"
    places = ["youtube", "podcast"]

That file may also set level, sermons and needs, in place of what the check came with.
"""

from __future__ import annotations

import importlib.util
import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator

from . import CONFIG, CUSTOM, CUSTOM_PREFIX, KIT
from . import contracts, copies, format2, records

FOLDER = CUSTOM / "checks"
KIT_FOLDER = KIT / "checks"
KEYS = ("name", "title", "about", "level", "sermons", "since", "needs", "places", "shape")
KIT_KEYS = (*KEYS, "asks")  # asks: what a church must say in config/ before the check works
# What a church may say about one of the kit's checks, in config/<name>.toml.
CHURCH_KEYS = ("on", "level", "sermons", "since", "needs", "places")


@dataclass
class Check:
    name: str
    path: Path
    title: str = ""
    about: str = ""
    level: str = "error"
    sermons: str = "public"
    since: str = ""
    needs: tuple[str, ...] = ()
    places: tuple[str, ...] = ()
    kit: bool = False
    on: bool = True
    shape: dict = field(default_factory=dict)
    code: Path | None = None
    problems: list = field(default_factory=list)

    @property
    def where(self) -> str:
        return f"checks/{self.path.name}" if self.kit else f"custom/checks/{self.path.name}"


def _church(check: Check, raw: dict) -> dict:
    """One of the kit's checks with what the church says of it, from config/<name>.toml,
    laid over what it came with."""
    path = CONFIG / f"{check.name}.toml"
    check.on = False
    from . import agreed

    if not path.exists() and not agreed.waits(f"config/{path.name}"):
        return raw
    where = f"config/{path.name}"
    try:
        said = agreed.in_force(path, tomllib.loads(path.read_text(encoding="utf-8")) if path.exists() else None)
    except (OSError, tomllib.TOMLDecodeError) as err:
        check.problems.append(f"{where} cannot be read ({err}).")
        return raw
    for key in said:
        if key not in CHURCH_KEYS:
            check.problems.append(f"{where} has '{key}', which a church does not set for a check. It sets: {', '.join(CHURCH_KEYS)}.")
    if not isinstance(said.get("on", False), bool):
        check.problems.append(f"{where}: 'on' is true or false.")
    check.on = said.get("on") is True
    return {**raw, **{k: v for k, v in said.items() if k in CHURCH_KEYS and k != "on"}}


def _read(path: Path, kit: bool = False) -> Check:
    check = Check(name=path.stem if kit else CUSTOM_PREFIX + path.stem, path=path, kit=kit)
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as err:
        check.problems.append(f"cannot be read ({err}).")
        return check
    if raw.get("name", path.stem) != path.stem:
        check.problems.append(f"'name' should be {path.stem!r}, the file's name." + ("" if kit else f" The kit puts {CUSTOM_PREFIX!r} in front itself."))
    if kit:
        raw = _church(check, raw)
    for key in raw:
        if key not in (KIT_KEYS if kit else KEYS):
            check.problems.append(f"has '{key}', which a check does not have. It has: {', '.join(KEYS[1:])}.")
    check.title, check.about = str(raw.get("title", "")), str(raw.get("about", ""))
    if not check.title:
        check.problems.append("missing 'title': what the rule is, in a few words.")
    check.level = raw.get("level", "error")
    if check.level not in ("error", "warning"):
        check.problems.append(f"'level' is {check.level!r}. It is \"error\" or \"warning\".")
    check.sermons = raw.get("sermons", "public")
    if check.sermons not in ("public", "all"):
        check.problems.append(f"'sermons' is {check.sermons!r}. It is \"public\" (those on the website) or \"all\".")
    check.since = str(raw.get("since", ""))
    if check.since and not contracts._is_date(check.since):
        check.problems.append(f"'since' is {check.since!r}. It is a day, written like 2026-01-31.")
    check.needs = tuple(n for p in raw.get("needs", ()) if (n := contracts.called_now(p)))
    places = raw.get("places", ())
    if not isinstance(places, (list, tuple)) or not all(isinstance(p, str) and p for p in places):
        check.problems.append("'places' is a list of the names of places, like [\"youtube\", \"podcast\"].")
        places = ()
    check.places = tuple(places)
    check.shape = dict(raw.get("shape", {}))
    for piece in (*check.needs, *check.shape):
        if piece not in contracts.pieces() and piece not in contracts.WAS_CALLED:
            check.problems.append(f"names {piece!r}, which is not a piece of sermon data. `uv run kit pieces` lists them.")
    for piece, schema in check.shape.items():
        try:
            Draft202012Validator.check_schema(schema)
        except Exception as err:
            check.problems.append(f"[shape.{piece}] is not a valid JSON Schema ({err}).")
    code = path.with_suffix(".py")
    check.code = code if code.exists() else None
    if not (check.needs or check.places or check.shape or check.code):
        check.problems.append("has no rule: give it 'needs', 'places', a [shape.<piece>], or a .py file beside it with a check(record) function.")
    if kit and check.on and "places" in raw.get("asks", ()) and not check.places:
        check.problems.append(f"is on, but config/{check.name}.toml does not say where the church posts. "
                              "Add a line like: places = [\"youtube\", \"podcast\"]")
    if kit and not check.on:
        check.problems = [p for p in check.problems if p.startswith("config/")]
    return check


@lru_cache(maxsize=1)
def every() -> dict[str, Check]:
    """Every check there is: the kit's, on or off, then the church's own."""
    found = {p.stem: _read(p, kit=True) for p in sorted(KIT_FOLDER.glob("*.toml"))} if KIT_FOLDER.is_dir() else {}
    if FOLDER.is_dir():
        found.update({CUSTOM_PREFIX + p.stem: _read(p) for p in sorted(FOLDER.glob("*.toml"))})
    return found


def in_force() -> dict[str, Check]:
    """The checks every sermon is held to: the church's own, and those of the kit's it has
    turned on."""
    return {name: check for name, check in every().items() if check.on}


def _code(check: Check):
    spec = importlib.util.spec_from_file_location("kit_check_" + check.path.stem.replace("-", "_"), check.code)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def run(check: Check, record: dict) -> list[str]:
    """What one check finds wrong with one sermon. Empty when the sermon passes, or when
    the check is not for it."""
    if check.problems or not check.on:
        return []
    if check.sermons == "public" and not records.is_public(record):
        return []
    if check.since and str(record.get("date", "")) < check.since:
        return []
    found = [f"has no {contracts.pieces()[p].title.lower()}" for p in check.needs if not records.has(record, p)]
    found += [f"is not posted to {place}" for place in check.places if copies.posted(record, place) is None and not copies.media(record, place)]
    for piece, schema in check.shape.items():
        held = record.get(piece) if piece in record else format2.piece(record, piece) if piece in contracts.WAS_CALLED else None
        if held is not None:
            found += [f"{piece}: {contracts._plain(e)}" for e in Draft202012Validator(schema).iter_errors(held)]
    if check.code:
        try:
            more = _code(check).check(record)
        except Exception as err:  # the church's own code failed; say so, and do not hide it
            more = [f"its code failed ({type(err).__name__}: {err})"]
        found += [str(line) for line in (more or [])]
    return found
