"""Named looks for the church's pages. `theme` under [website] in design/design.toml picks
one; the church's own colours, fonts and style there are laid over it. (The website's code
calls all of it `branding`, as church.toml did until 0.8.)

A theme is the same shape as [branding]: `colors` (with `dark` for dark mode), `fonts` and
`style`. To add one, add an entry here and describe it in church.toml.
"""

from __future__ import annotations

_SOURCE_SANS = '"Source Sans 3", "Segoe UI", system-ui, -apple-system, sans-serif'


def _google(*families: str) -> str:
    return "https://fonts.googleapis.com/css2?" + "&".join(f"family={f}" for f in families) + "&display=swap"


# Colours for a page that is dark whatever the visitor's device prefers.
_MIDNIGHT = {
    "bg": "#0b0b0c",
    "surface": "#151516",
    "text": "#f1eee4",
    "muted": "#a39f92",
    "line": "#2b2924",
    "accent": "#e9cf6b",
    "accent-soft": "#2a2613",
    "on-accent": "#141204",
    "mark": "#6b5600",
    "reading": "#1e1b10",
    "band": "#000000",
    "band-text": "#ffffff",
    "band-muted": "#a8a498",
    "band-line": "#2b2924",
    "shadow": "none",
}

THEMES: dict[str, dict] = {
    # The original look: black header, blue accent, rounded cards, Montserrat headings.
    "classic": {},
    # Black and gold, always dark, engraved-style capitals.
    "midnight": {
        "colors": {**_MIDNIGHT, "dark": dict(_MIDNIGHT)},
        "fonts": {
            "stylesheet": _google("Cinzel:wght@500;700", "Source+Sans+3:ital,wght@0,400;0,600;1,400"),
            "display": '"Cinzel", Georgia, serif',
            "body": _SOURCE_SANS,
        },
        "style": {"radius": "4px", "pills": "square"},
    },
    # Light header, warm paper background, serif headings in normal case.
    "paper": {
        "colors": {
            "bg": "#faf7f2",
            "accent": "#8a3b12",
            "accent-soft": "#f6e7dc",
            "reading": "#f3ece1",
            "band": "#ffffff",
            "band-text": "#1b1a18",
            "band-muted": "#6b675f",
            "band-line": "#e6e0d6",
            "dark": {
                "accent": "#e7a67c",
                "accent-soft": "#3a2417",
                "band": "#17150f",
                "band-text": "#f1eee4",
                "band-muted": "#a39f92",
                "band-line": "#2b2924",
            },
        },
        "fonts": {
            "stylesheet": _google("Lora:wght@500;700", "Source+Sans+3:ital,wght@0,400;0,600;1,400"),
            "display": '"Lora", Georgia, serif',
            "body": _SOURCE_SANS,
        },
        "style": {"radius": "6px", "heading_case": "normal", "wordmark_case": "normal"},
    },
    # Coloured header, square corners, condensed headings.
    "bold": {
        "colors": {
            "accent": "#c2410c",
            "accent-soft": "#fdeadf",
            "band": "#12305a",
            "band-muted": "#b7c4d8",
            "band-line": "#0d2444",
            "dark": {"accent": "#fb9a66", "accent-soft": "#3b1f10", "band": "#0c2140"},
        },
        "fonts": {
            "stylesheet": _google("Oswald:wght@400;600", "Inter:wght@400;600"),
            "display": '"Oswald", "Arial Narrow", sans-serif',
            "body": '"Inter", "Segoe UI", system-ui, sans-serif',
        },
        "style": {"radius": "0px", "pills": "square"},
    },
}

# [branding.style] keys -> the CSS variables each choice sets.
STYLE = {
    "wordmark_case": {
        "upper": {"wordmark-case": "uppercase", "wordmark-spacing": "0.14em"},
        "normal": {"wordmark-case": "none", "wordmark-spacing": "0.01em"},
    },
    "heading_case": {
        "upper": {"heading-case": "uppercase", "heading-spacing": "0.08em"},
        "normal": {"heading-case": "none", "heading-spacing": "0"},
    },
    "pills": {
        "round": {"pill-radius": "999px"},
        "square": {"pill-radius": "calc(var(--radius) * 0.75)"},
    },
    "width": {
        "narrow": {"width": "48rem"},
        "normal": {"width": "56rem"},
        "wide": {"width": "68rem"},
    },
}
# [branding.style] keys that take any CSS length -> the variable.
LENGTHS = {"radius": "radius", "logo_height": "logo-height"}
SERMON_LISTS = ("rows", "cards")


def style_variables(style: dict) -> dict[str, str]:
    """CSS variables for the [branding.style] settings that are set."""
    out: dict[str, str] = {}
    for key, value in style.items():
        if key in STYLE:
            out.update(STYLE[key][value])
        elif key in LENGTHS and value:
            out[LENGTHS[key]] = value
    return out


# The starter's example church. A fork begins with it in church.toml, so branding that
# still matches it has not been chosen by the church.
EXAMPLE_NAME = "Grace Community Church"
EXAMPLE_WORDMARK = ("Grace", "Community Church")
EXAMPLE_COLORS = {"accent": "#1a7fc8", "band": "#0a0a0b"}  # the starter's, and the website's defaults


def unchosen(cfg: dict) -> list[str]:
    """Why the church's look is not yet its own, in words a church understands; [] once it
    is. `cfg` is church.toml as settings.load() gives it."""
    branding = cfg.get("branding", {})
    colors = branding.get("colors", {})
    reasons = []
    wordmark = (branding.get("wordmark_bold", ""), branding.get("wordmark_plain", ""))
    if cfg.get("church", {}).get("name") == EXAMPLE_NAME:
        reasons.append(f"the church's name is still the starter's example, \"{EXAMPLE_NAME}\"")
    elif wordmark == EXAMPLE_WORDMARK:
        reasons.append(f"the name at the top of the website is still the starter's example, \"{EXAMPLE_NAME}\" "
                       "(`wordmark_bold` and `wordmark_plain` under [website] in design/design.toml)")
    # The example's colours written out, as the starter has them, and no stylesheet of the
    # church's own laid over them (a church that has one has chosen its look, whatever its
    # colour lines say). A church.toml with no [branding] at all is not a fork of the
    # starter, and is left alone.
    if branding.get("theme", "classic") == "classic" and not branding.get("stylesheet") and all(
            str(colors.get(key, "")).lower() == value for key, value in EXAMPLE_COLORS.items()):
        reasons.append("the colours are still the starter's example (the classic theme: black, with a blue accent)")
    return reasons
