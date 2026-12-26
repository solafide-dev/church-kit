"""The Sermon Indexer: the church's sermon website, made from its sermon data into dist/.

It reads the data and changes none of it. Sending what it made is another tool's (`send`).
"""

from __future__ import annotations

from urllib.parse import urlsplit

from .build import build


def base_of(url: str) -> str:
    """The path the site is served under: "/" at an address of its own, "/sermons/" at
    https://grace-chapel.github.io/sermons."""
    path = urlsplit(url).path.strip("/")
    return f"/{path}/" if path else "/"


def run_all(job) -> dict:
    base = job.args.get("base") or base_of(str(job.settings.get("url") or ""))
    build(base if base.endswith("/") else base + "/", run_pagefind=not job.args.get("quick"), moved=job.args.get("moved"))
    return {}
