"""ChurchKit's core: it runs a church's flows. The Design (docs/the-design/, spec/) says how, and is read from there."""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "spec"
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
START = [sys.executable, "-c", f"import sys; sys.path.insert(0, {str(ROOT)!r}); from core.__main__ import main; main()"]  # how a worker is started: the same program again


class Refused(Exception):
    """The command does nothing, and this sentence says why and what would help."""
