"""What the agent is given to make a designed slide: the church's design language, or a
brief written from its branding until it has one, with what the church has said and
taught since."""

from __future__ import annotations

from pathlib import Path
from string import Template

from kit import ROOT, tools

NOTHING = "Nothing yet."
ELSEWHERE = "Nothing in this part. What the church has said is in the other one."


def _first(family: str) -> str:
    """The first font in a CSS font-family list: '"Lora", Georgia, serif' is Lora."""
    return family.split(",")[0].strip().strip("\"'") if family else ""


def brief_from_branding(church: dict, said: bool = False) -> str:
    """A starting design language, from [branding] in church.toml and the files in the
    church's branding folder: enough for a first slide that looks like the church."""
    branding = church.get("branding", {})
    colors, fonts = branding.get("colors", {}), branding.get("fonts", {})
    dark = colors.get("dark") or {}
    name = " ".join(p for p in (branding.get("wordmark_bold"), branding.get("wordmark_plain")) if p) or church["church"]["name"]
    first = ("This church's design language is what it has said about its slides, in the two parts below: follow that. "
             "Where it says nothing, go by" if said else "Nobody has written this church's design language yet. Start from")
    lines = [f"{first} its branding, as {name} shows itself on its website, and keep it simple: one strong title, plenty "
             "of space, the church's colours."]
    if branding.get("theme"):
        lines.append(f"- The website's look is the theme \"{branding['theme']}\".")
    named = [(label, colors.get(key)) for label, key in (("background", "band"), ("words", "band-text"),
                                                         ("accent", "accent"), ("page", "bg"), ("text", "text"))]
    named = [f"{label} {value}" for label, value in named if value]
    if named:
        lines.append("- Colours: " + ", ".join(named) + ".")
    if dark.get("band") or dark.get("accent"):
        lines.append("- In dark mode: " + ", ".join(f"{k} {v}" for k, v in (("background", dark.get("band")),
                                                                              ("accent", dark.get("accent"))) if v) + ".")
    if fonts.get("display") or fonts.get("body"):
        lines.append(f"- Fonts: headings in {_first(fonts.get('display', '')) or 'the body font'}, "
                     f"other words in {_first(fonts.get('body', '')) or 'a plain sans serif'}. If you cannot use them, "
                     "use the nearest you have.")
    folder = ROOT / branding["assets"] if branding.get("assets") else None
    if folder and branding.get("logo") and (folder / branding["logo"]).exists():
        lines.append(f"- The church's logo is `{folder / branding['logo']}`. Use it small, in a corner, or not at all.")
    if folder and (folder / "share.png").exists():
        lines.append(f"- The picture the website shows when it is shared is `{folder / 'share.png'}`. "
                     "It shows the church's look; match its feel.")
    lines.append("- The title large; under it the passage, then the speaker and the date, smaller.")
    return "\n".join(lines)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


def prepare(job) -> dict:
    from kit import runner

    settings = job.settings
    if not settings["design"].strip():
        from kit.themes import unchosen

        reasons = unchosen(job.church)
        if reasons:
            raise SystemExit(
                "There is no design for slides yet, and the church's look is not its own: "
                f"{'; and '.join(reasons)}. A slide drawn from that would wear the starter's example. "
                "First choose the church's look with the person (docs/start.md, Stage 6, \"The church's look\"), "
                "or write the design they agreed in config/slide-designed.toml.")
    values = {k: (", ".join(map(str, v)) if isinstance(v, list) else v) for k, v in settings.items()}
    brief, learned = _read(job.resources / "brief.md"), _read(job.resources / "learned.md")
    values.update(
        design=settings["design"].strip() or brief_from_branding(job.church, bool(brief or learned)),
        brief=brief or (ELSEWHERE if learned else NOTHING),
        learned=learned or (ELSEWHERE if brief else NOTHING),
        resources=str(job.resources),
        church=job.church["church"]["name"],
    )
    return {"instructions": Template(tools.prompt(job.tool)).safe_substitute(values), "material": runner._material(job)}
