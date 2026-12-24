"""Choosing colours that can be read: used by whatever draws words on the church's own
colours (the plain slide, the presentation)."""

from __future__ import annotations

from PIL import ImageColor

# Contrast between words and what is behind them, as the web's accessibility guidance
# measures it: 4.5 for the small words, 3 for the large title and the passage.
READABLE = 4.5
READABLE_LARGE = 3.0


def luminance(colour) -> float:
    """How light a colour is, from 0 (black) to 1 (white), as WCAG reckons it."""
    rgb = ImageColor.getrgb(colour)[:3] if isinstance(colour, str) else colour[:3]

    def channel(value: float) -> float:
        value /= 255
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = (channel(v) for v in rgb)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one, other) -> float:
    """The contrast ratio of two colours, from 1 (the same) to 21 (black on white)."""
    light, dark = sorted((luminance(one), luminance(other)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def readable(behind, wanted: list[str], least: float) -> str:
    """The first colour in `wanted` that can be read on `behind`, or else black or white,
    whichever stands out more."""
    for colour in wanted:
        if colour and contrast(colour, behind) >= least:
            return colour
    return "#000000" if contrast("#000000", behind) >= contrast("#ffffff", behind) else "#ffffff"


def colours(settings: dict, colors: dict, behind) -> dict:
    """The colours of the words, chosen so they can always be read on the background.
    `behind` is the background colour, or a picture's average colour. A colour the church
    set is kept when it can be read; the church's own band colours come next; black or
    white last."""
    dark = colors.get("dark") or {}
    text = readable(behind, [settings["text"], colors.get("band-text"), dark.get("band-text")], READABLE)
    accents = [settings["accent"], colors.get("accent"), dark.get("accent")]
    passage = readable(behind, [*accents, text], READABLE_LARGE)
    rule = readable(behind, [*accents, "#56b4f2"], READABLE_LARGE)
    return {"text": text, "passage": passage, "rule": rule}
