"""What a bulletin is put together from: the blocks a church lists, in order, and the design
that sets their look.

A block is a file, tools/make-bulletin/blocks/<name>.py, and a design another,
tools/make-bulletin/designs/<name>.toml. A church's own are in custom/blocks/ and
custom/designs/, and are called with "custom-" in front of the name. This finds them and
says what is wrong with what a church wrote; drawing them is the tool's.
"""

from __future__ import annotations

import importlib.util
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from . import CUSTOM, CUSTOM_PREFIX, KIT
from .tools import _fits

TOOL = KIT / "tools" / "make-bulletin"
BLOCKS = [(TOOL / "blocks", ""), (CUSTOM / "blocks", CUSTOM_PREFIX)]
DESIGNS = [(TOOL / "designs", ""), (CUSTOM / "designs", CUSTOM_PREFIX)]
FONTS = TOOL / "fonts"

# What every block takes, whatever it prints.
COMMON = {
    "title": {"default": "", "about": "The heading over it. Empty for none."},
    "page": {"default": "", "choices": ["", "new", "back"], "about": "\"new\" begins a page with it. \"back\" puts it on the last page of all: the back of a folded bulletin. Empty: it follows what is before it."},
}


@dataclass(frozen=True)
class Block:
    name: str
    title: str
    about: str
    settings: dict
    draw: object


def _files(places: list, ending: str) -> dict[str, Path]:
    return {prefix + p.stem: p for folder, prefix in places if folder.is_dir() for p in sorted(folder.glob(f"*{ending}")) if not p.stem.startswith("_")}


def blocks() -> dict[str, Path]:
    return _files(BLOCKS, ".py")


def designs() -> dict[str, Path]:
    return _files(DESIGNS, ".toml")


def _where(path: Path) -> str:
    return path.relative_to(KIT).as_posix() if path.is_relative_to(KIT) else path.relative_to(CUSTOM.parent).as_posix()


def block(name: str) -> Block:
    """A block by its name. Raises ValueError, in plain words."""
    known = blocks()
    if name not in known:
        raise ValueError(f"there is no block {name!r}. The blocks: {', '.join(known)}")
    path, module = known[name], "kit_block_" + name.replace("-", "_")
    if module not in sys.modules or sys.modules[module].__file__ != str(path):
        spec = importlib.util.spec_from_file_location(module, path)
        loaded = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(loaded)
        except Exception as err:
            raise ValueError(f"{_where(path)} does not run: {err}") from None
        sys.modules[module] = loaded
    found = sys.modules[module]
    if not callable(getattr(found, "draw", None)):
        raise ValueError(f"{_where(path)} has no `draw(page, service, settings, job)`")
    own = getattr(found, "SETTINGS", {})
    return Block(name, getattr(found, "TITLE", name), getattr(found, "ABOUT", ""), {**COMMON, **own}, found.draw)


def listed(settings: dict) -> list[tuple[Block, dict]]:
    """The blocks a church's settings list, each with its own settings whole. Raises
    ValueError for the first that is not right."""
    if wrong := block_problems(settings):
        raise ValueError(wrong[0])
    out = []
    for given in settings["blocks"]:
        found = block(given["block"])
        out.append((found, {**{k: spec["default"] for k, spec in found.settings.items()}, **{k: v for k, v in given.items() if k != "block"}}))
    return out


def block_problems(settings: dict) -> list[str]:
    out = []
    for n, given in enumerate(settings.get("blocks") or [], 1):
        if not isinstance(given, dict) or not isinstance(given.get("block"), str):
            out.append(f"block {n} does not say which block it is. Each begins with [[blocks]], then a line such as block = \"order\"")
            continue
        try:
            found = block(given["block"])
        except ValueError as err:
            out.append(f"block {n}: {err}")
            continue
        for key, value in given.items():
            if key == "block":
                continue
            if key not in found.settings:
                out.append(f"block {n} ({found.name}): '{key}' is not one of its settings. It takes: {', '.join(found.settings)}")
            elif wrong := _fits(found.settings[key], value):
                out.append(f"block {n} ({found.name}): '{key}' {wrong.rstrip('.')}")
    if not settings.get("blocks"):
        out.append("no blocks are listed, so there is nothing to print")
    return out


def design(name: str) -> dict:
    """A design by its name, whole: what a church's own leaves out is as in the one it is
    `like` ("classic", when it does not say). A look it gives is taken as it is written.
    Raises ValueError, in plain words."""
    known = designs()
    if name not in known:
        raise ValueError(f"there is no design {name!r}. The designs: {', '.join(known)}")
    read = lambda path: tomllib.loads(path.read_text(encoding="utf-8"))
    try:
        said = read(known[name])
        begins = said.pop("like", "classic")
        if name != "classic" and (begins not in known or begins == name):
            raise ValueError(f"{_where(known[name])}: `like` names {begins!r}. The designs: {', '.join(k for k in known if k != name)}")
        base = {} if name == "classic" else design(begins) if begins != "classic" else read(known["classic"])
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as err:
        raise ValueError(f"{_where(known[name])} cannot be read ({err})") from None
    out = {k: dict(v) if isinstance(v, dict) else v for k, v in base.items()}
    for key, value in said.items():
        if base and key not in base:
            raise ValueError(f"{_where(known[name])}: '{key}' is not part of a design. Its parts: {', '.join(base)}")
        if key == "looks" and base:
            out["looks"] = {**base["looks"], **value}  # a look it gives is whole
        else:
            out[key] = {**out[key], **value} if isinstance(value, dict) and isinstance(out.get(key), dict) else value
    choices = {("cover", "frame"): ("none", "double", "single", "band"), ("item", "layout"): ("line", "column"), ("page", "number"): ("middle", "outside", "none"),
               ("rules", "ornament"): ("diamond", "bar", "line"), **{("rules", k): ("none", "above", "under", "both", "sides", "bar") for k in ("heading", "section")}}
    for (part, key), allowed in choices.items():
        if out[part].get(key) not in allowed:
            raise ValueError(f"{_where(known[name])}: [{part}] {key} is {out[part].get(key)!r}. It is one of: {', '.join(allowed)}")
    for look, value in out["looks"].items():
        if (font := value.get("font", "plain")) not in out["fonts"]:
            raise ValueError(f"{_where(known[name])}: the look {look!r} has the font {font!r}. [fonts] has: {', '.join(out['fonts'])}")
        if (colour := value.get("colour", "text")) not in out["colours"]:
            raise ValueError(f"{_where(known[name])}: the look {look!r} has the colour {colour!r}. [colours] has: {', '.join(out['colours'])}")
        if value.get("align", "left") not in ("left", "centre", "right"):
            raise ValueError(f"{_where(known[name])}: the look {look!r} is aligned {value['align']!r}. It is left, centre or right")
    return out


def problems(settings: dict) -> list[str]:
    """What is wrong with the settings of a bulletin, for `kit check`."""
    out = block_problems(settings)
    try:
        design(settings.get("design", "classic"))
    except ValueError as err:
        out.append(str(err))
    return out


# From 0.7 ---------------------------------------------------------------------------------------


def moved(text: str) -> tuple[str, list[str]]:
    """The settings of 0.7 in a file (config/make-bulletin.toml, or a flow that has a step
    with the tool), in the words of 0.8, and what was moved. What the church chose is kept:
    the words of its songs, and references alone."""
    said = []

    def lyrics(m) -> str:
        value = "words" if m[2] == "true" else "title"
        said.append(f"`lyrics = {m[2]}` is now `songs = \"{value}\"`")
        return f'{m[1]}songs = "{value}"'

    def passages(m) -> str:
        value = "words" if m[2] == "true" else "reference"
        said.append(f"`passages = {m[2]}` is now `readings = \"{value}\"`")
        return f'{m[1]}readings = "{value}"'

    text = re.sub(r"(?m)(^[ \t]*|[{,][ \t]*)lyrics[ \t]*=[ \t]*(true|false)", lyrics, text)
    text = re.sub(r"(?m)(^[ \t]*|[{,][ \t]*)passages[ \t]*=[ \t]*(true|false)", passages, text)
    return text, said
