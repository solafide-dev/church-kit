"""A place the church posts to, seen whole: which flows and settings name it, what the website has from there, and so what
goes with it when it is taken out. `uv run kit place NAME`. Nothing here changes anything."""

from __future__ import annotations

from pathlib import Path

from . import CONFIG, ROOT
from . import agreed, contracts, copies, days, flows, plainly, progress, records, runner
from .plainly import listed


def _names(value, place: str, at: str = "") -> list[str]:
    """Where in a file of settings a place is named: the keys, as people would look for them."""
    if isinstance(value, dict):
        out = []
        for key, held in value.items():
            spot = f"{at}.{key}" if at else str(key)
            out += [spot] if str(key).casefold() == place else _names(held, place, spot)
        return out
    if isinstance(value, list):
        return [at] if any(isinstance(v, str) and v.casefold() == place for v in value) else []
    said = str(value).casefold() if isinstance(value, str) else ""
    return [at] if said == place or len(said) < 300 and place in said.replace("-", " ").replace("/", " ").replace(".", " ").split() else []


def in_flows(place: str, but: str = "") -> list[str]:
    """Where the flows name it, a line each."""
    out = []
    for flow in flows.every().values():
        if flow.problems or flow.action or flow.name == but:
            continue
        for step in flow.steps.values():
            if flows.is_posting(step) and days.place_of(step).removesuffix("-story") == place:
                out.append(f"flows/{flow.name}.toml, the step {step.id!r} posts there")
            elif names := [k for k in _names(step.settings, place)]:
                out.append(f"flows/{flow.name}.toml, the step {step.id!r}: {', '.join(names)}")
    return out


def in_settings(place: str) -> list[str]:
    """Which files of settings name it, and under what."""
    out = []
    for path in sorted(CONFIG.glob("*.toml")) if CONFIG.is_dir() else ():
        if path.stem == place:
            continue
        if names := _names({k: v for k, v in agreed._toml(path).items() if k != "setup"}, place):
            out.append(f"config/{path.name}: {', '.join(dict.fromkeys(names))}")
    return out


def on_the_website(place: str) -> list[str]:
    """What the website plays from there, and what a new sermon would have without it."""
    from_there = {place, *(["podcast"] if place == "spotify" and (CONFIG / "podcast.toml").exists() else [])}
    shown = sorted((r for r in records.every() if records.is_public(r)), key=records.sort_key)
    plays = lambda r: [m for m in copies.media(r) if m.get("play") is not False and (m.get("url") or m.get("file_url"))]
    mine = [r for r in shown if any(m.get("at") in from_there or m.get("id") in from_there for m in plays(r))]
    if not mine:
        return []
    out = [f"The website plays {len(mine)} sermon{'' if len(mine) == 1 else 's'} from {'the podcast, which ' + plainly.place(place) + ' puts out' if 'podcast' in from_there and place != 'podcast' else 'there'}. Those stay as they are, as long as they stay there."]
    last = [m for m in plays(shown[-1]) if m.get("at") not in from_there and m.get("id") not in from_there]
    others = list(dict.fromkeys(plainly.place(str(m.get("at") or m.get("id"))) for m in last))
    out.append(f"A new sermon would be played from {listed(others)} alone." if others else "A new sermon would have nothing to play on the website, unless it is posted somewhere else that can be played.")
    return out


def waiting(place: str) -> list[str]:
    """What has words written for it that are not posted yet."""
    held = [r for on in (contracts.SERMON, "clip") for r in records.every(on=on, include_hidden=False) if place in progress.words(r) and copies.posted(r, place) is None]
    return [records.called(r) for r in held]


def whole(place: str) -> list[str]:
    """Everything that names a place, for `uv run kit place NAME`."""
    title = plainly.place(place)
    out = []
    for head, lines in (("In the flows", in_flows(place)), ("In the settings", in_settings(place)), ("On the website", on_the_website(place)),
                        ("Written for it, and not posted yet", waiting(place))):
        if lines:
            out += [f"{head}:", *(f"  {line}" for line in lines), ""]
    if not out:
        return [f"Nothing names {title}."]
    own = CONFIG / f"{place}.toml"
    return [f"{title}, everywhere it is named", "", *out,
            f"To take {title} out: change a copy of each flow above, and each of those settings, together. `uv run kit map FLOW --to COPY.toml` shows the flow, and `uv run kit agree` all of it.",
            f"What is posted there stays, and so does the note of it on each sermon.{f' config/{own.name} can stay: with no step that posts there, nothing uses it.' if own.exists() else ''}"]


def _posted_to(raw: dict) -> set[str]:
    flow = flows.load(Path("a.toml"), raw=raw, name="a")
    return {days.place_of(s).removesuffix("-story") for s in flow.steps.values() if flows.is_posting(s)}


def left_behind(name: str, was: dict, now: dict) -> list[str]:
    """Where a flow no longer posts to a place that nothing else posts to: what still names it."""
    out = []
    for place in sorted(_posted_to(was) - _posted_to(now)):
        if any("posts there" in line for line in in_flows(place, but=name)):
            continue
        after = flows.load(Path("a.toml"), raw=now, name=name)
        still = [f"the step {s.id!r} ({', '.join(_names(s.settings, place))})" for s in after.steps.values() if _names(s.settings, place)]
        still += in_settings(place)
        if still or on_the_website(place):
            out.append(f"{plainly.place(place)} goes out of this flow" + (f", and is still named in: {'; '.join(still)}. Take it out there too, in the same change." if still else ".") + "".join(f" {line}" for line in on_the_website(place)))
    return out
