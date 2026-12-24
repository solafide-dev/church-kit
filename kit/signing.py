"""The name git puts on what the kit saves, on a machine where git has been given none.

An agent's machine often has git and no name set for it, and git then refuses to make a
commit, or to put one on top of another. Whatever of the kit's makes one uses this.
"""

from __future__ import annotations

import os
import subprocess
from functools import lru_cache

from . import ROOT


@lru_cache(maxsize=None)
def _nameless(root) -> bool:
    return subprocess.run(["git", "var", "GIT_COMMITTER_IDENT"], cwd=root, capture_output=True).returncode != 0


def env(root=None) -> dict[str, str]:
    """The environment for git."""
    out = dict(os.environ)
    if _nameless(root or ROOT):
        for role in ("AUTHOR", "COMMITTER"):
            out.setdefault(f"GIT_{role}_NAME", "ChurchKit")
            out.setdefault(f"GIT_{role}_EMAIL", "church-kit@localhost")
    return out
