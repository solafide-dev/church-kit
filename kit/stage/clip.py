"""The clip a design is given: its words and when each is said, the voice, the sermon it is
from, and the church's look. It is read from one file (run.py writes it), so that whatever
draws a piece of the clip has the same in hand."""

from __future__ import annotations

import json
import re
import unicodedata
from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ..colours import contrast

FPS = 30  # of a clip from sound, and of what is kept of the voice; one from video has its video's (clip.fps)
AFTER = 3.2  # seconds after the last word, for a closing card
INK = 4.7  # what kit.typ asks of words on a ground, too


class Stop(Exception):
    """Something the design has to put right, said plainly."""


@dataclass(frozen=True)
class Word:
    start: float
    end: float
    text: str


@dataclass(frozen=True)
class Phrase:
    """Words that are seen together. `lines` has the numbers of the words in each of its rows."""

    start: float
    end: float
    lines: tuple

    @property
    def words(self) -> list[int]:
        return [n for line in self.lines for n in line]


def fold(text: str) -> str:
    """A word as it is compared: small letters, and no marks beside it."""
    text = unicodedata.normalize("NFKC", str(text)).replace("\u2019", "'").casefold()
    return re.sub(r"^[^\w]+|[^\w]+$", "", text)


def rgb(colour) -> tuple:
    if isinstance(colour, str):
        from PIL import ImageColor

        try:
            return ImageColor.getrgb(colour)[:3]
        except ValueError:
            raise Stop(f"{colour!r} is not a colour. Write one of the church's, clip.color(\"accent\"), or \"#8a2f2f\", or (138, 47, 47).") from None
    try:
        out = tuple(int(round(float(v))) for v in colour)[:3]
        assert len(out) == 3
        return tuple(min(255, max(0, v)) for v in out)
    except (TypeError, ValueError, AssertionError):
        raise Stop(f"{colour!r} is not a colour. Write one of the church's, clip.color(\"accent\"), or \"#8a2f2f\", or (138, 47, 47).") from None


def phrases_of(words: list[Word], most: int = 9, wide: int = 18) -> list[Phrase]:
    """Words into phrases of a few short rows, where nobody has put them into lines: a phrase
    ends with a sentence, at a pause, at a comma when it is long enough, or when it is full."""
    groups, now = [], []
    for n, word in enumerate(words):
        now.append(n)
        gap = words[n + 1].start - word.end if n + 1 < len(words) else 9
        mark = word.text.rstrip("\"'\u201d\u2019)")[-1:]
        rest = next((k for k, w in enumerate(words[n + 1:n + 5], 1) if w.text.rstrip("\"'\u201d\u2019)")[-1:] in ".?!,;:"), 9)  # words until the next mark
        if mark in ".?!" or gap > 0.6 or mark in ",;:\u2014" and len(now) >= 4 or len(now) >= most and rest > 3 or len(now) >= most + 3:
            groups.append(now)
            now = []
    if now:
        groups.append(now)
    out = []
    for group in groups:
        total = sum(len(words[n].text) + 1 for n in group)
        rows = max(1, -(-total // wide))
        lines, row, held = [], [], 0
        for n in group:
            if row and held + len(words[n].text) / 2 > total / rows:
                lines.append(tuple(row))
                row, held = [], 0
            row.append(n)
            held += len(words[n].text) + 1
        lines.append(tuple(row))
        out.append(Phrase(words[group[0]].start, words[group[-1]].end, tuple(lines)))
    return out


def made_up_voice(words: list[Word], length: float) -> list[float]:
    """How loud a voice that says these words would be, moment by moment: for a clip that has no sound yet."""
    out, held = [], 0.0
    spans = [(w.start, max(w.end, w.start + 0.12), len(w.text)) for w in words]
    for frame in range(int(length * FPS) + 1):
        t, loud = frame / FPS, 0.0
        for start, end, letters in spans:
            if start <= t < end:
                u = (t - start) / (end - start)
                loud = (0.62 + 0.06 * min(letters, 6)) * (1 - abs(2 * u - 0.7) ** 2 * 0.35)
                break
        held = loud * 0.7 + held * 0.3 if loud > held else held * 0.87 + loud * 0.13
        out.append(round(held, 3))
    return out


WEIGHTS = {"thin": 100, "hairline": 100, "extralight": 200, "ultralight": 200, "light": 300, "regular": 400, "book": 400, "roman": 400, "medium": 500, "semibold": 600, "demibold": 600, "extrabold": 800,
           "ultrabold": 800, "bold": 700, "black": 900, "heavy": 900}
_ENDS = re.compile(rf"({'|'.join(sorted([*WEIGHTS, 'italic', 'oblique'], key=len, reverse=True))})$")


@lru_cache(maxsize=4)
def _faces(places: tuple) -> dict:
    """Every font file here, by its family: (weight, slanted, path, the family as it is written)."""
    from fontTools.ttLib import TTFont

    out: dict = {}
    for place in places:
        for file in sorted(Path(place).glob("*")):
            if file.suffix.lower() not in (".ttf", ".otf"):
                continue
            try:
                font = TTFont(str(file), lazy=True)
                names = font["name"]
                family = str(names.getDebugName(16) or names.getDebugName(1) or file.stem)
                style = re.sub(r"[\s_-]", "", f"{names.getDebugName(17) or names.getDebugName(2) or ''}|{family}|{file.stem}").casefold()
                said = [name for name in sorted(WEIGHTS, key=len, reverse=True) if name in style and WEIGHTS[name] != 400]  # a bold file may call its style "Regular"
                weight = WEIGHTS[said[0]] if said else 400 if "regular" in style else int(font["OS/2"].usWeightClass)
            except Exception:  # not a font that can be read: `uv run kit design fonts` says so
                continue
            out.setdefault(_plain(family), []).append((weight, "italic" in style or "oblique" in style, str(file), _written(family)))
    return out


def _written(family: str) -> str:
    out = str(family)
    while (short := re.sub(_ENDS.pattern, "", out, flags=re.I).rstrip(" -_")) != out and short:
        out = short
    return out


def _plain(name: str) -> str:
    """A family's name as it is looked up. A file of one weight may name it with the family ("Lora SemiBold")."""
    out = re.sub(r"[\s_-]", "", str(name)).casefold()
    while (short := _ENDS.sub("", out)) != out and short:
        out = short
    return out


class Clip:
    """What there is to show, and in whose colours.

    words, phrases     the words, each with its start, end and text; and the phrases they stand in
    length             seconds until the voice has ended
    end                seconds until the clip has ended
    title, passage, speaker, day, series    of the sermon; "" for what it has not
    name               the clip's own title, or the sermon's
    church, address    the church's name, and its website without the https
    art                the pictures that were brought in for this clip, as paths
    card               the sermon's card as a path, or None
    video              the upright video the words go on, or None: then the first part is Footage()
    fps                how many pictures a second it has: 30, or what its video has
    """

    def __init__(self, held: dict):
        self.held = held
        self.words = [Word(float(a), float(b), str(t)) for a, b, t in held["words"]]
        self.length = float(held.get("length") or (self.words[-1].end + 0.2 if self.words else 1.0))
        self.after = float(held.get("after", AFTER))
        self.phrases = [Phrase(self.words[lines[0][0]].start, self.words[lines[-1][-1]].end, tuple(tuple(line) for line in lines)) for lines in held.get("phrases") or []] or phrases_of(self.words)
        for key in ("title", "passage", "speaker", "day", "series"):
            setattr(self, key, str(held.get(key) or ""))
        self.name = str(held.get("name") or self.title)
        self.church = str((held.get("church") or {}).get("name") or "")
        self.address = re.sub(r"^https?://(www\.)?|/+$", "", str((held.get("church") or {}).get("url") or ""))
        self.art = [str(p) for p in held.get("art") or []]
        self.card, self.logo, self.video = held.get("card"), held.get("logo"), held.get("video")
        self.fps = int(held.get("fps") or FPS)
        self._voice = [float(v) for v in held.get("voice") or made_up_voice(self.words, self.length)]
        self._starts = [w.start for w in self.words]
        self._look = held["look"]

    @property
    def end(self) -> float:
        return self.length + self.after

    # The words ----------------------------------------------------------------------------------------

    def at(self, said: str, nth: int = 1, otherwise: float | None = None) -> float:
        """When a word, or a few words, begin to be said. `nth` is which time it is said. A design
        that is filled with other words each week says what holds where it is not said: `otherwise`."""
        wanted, texts = [fold(w) for w in str(said).split()], [fold(w.text) for w in self.words]
        found = [n for n in range(len(texts) - len(wanted) + 1) if texts[n:n + len(wanted)] == wanted] if wanted else []
        if len(found) >= nth:
            return self.words[found[nth - 1]].start
        if otherwise is not None:
            return float(otherwise)
        raise Stop(f"\u201c{said}\u201d is " + (f"said {len(found)} time{'s' if len(found) != 1 else ''} in this clip, and the design asks for time {nth}" if found else "not said in this clip")
                   + f". Its words: {' '.join(w.text for w in self.words)[:300]}. For a design that has other words each week, give clip.at(..., otherwise=SECONDS).")

    def saying(self, t: float) -> int | None:
        """The number of the word that is being said, or None in a pause."""
        n = bisect_right(self._starts, t) - 1
        return n if n >= 0 and t < self.words[n].end else None

    def voice(self, t: float) -> float:
        """How loud the voice is, from 0 to 1: quick to rise and slow to fall. 0 before and after it."""
        place = t * FPS
        if place < 0 or place >= len(self._voice) or t > self.length + 1:
            return 0.0
        n = int(place)
        here, there = self._voice[n], self._voice[min(n + 1, len(self._voice) - 1)]
        return here + (there - here) * (place - n)

    # The look -----------------------------------------------------------------------------------------

    def _set(self, on) -> dict:
        light, dark = self._look["colors"], self._look["dark"]
        if on in ("light", "dark"):
            return dark if on == "dark" else light
        return dark if on is not None and contrast("#ffffff", rgb(on)) >= contrast("#000000", rgb(on)) else light

    def color(self, name: str, on=None) -> tuple:
        """A colour of the church's, by the name design/design.toml gives it. `on` is what it stands
        on: "dark", "light", or the colour behind it, for the church's colours for that ground."""
        held = self._set(on)
        if name not in held or not isinstance(held[name], str):
            raise Stop(f"The church has no colour {name!r}. Its colours: {', '.join(k for k, v in held.items() if isinstance(v, str))}. One is added under [colors] in design/design.toml.")
        return rgb(held[name])

    colour = color

    def ground(self, kind: str = "dark") -> tuple:
        """A ground of the church's own to draw on: its band where that is dark, or what it has for the
        dark; "light" for its paper. One church's band is black and another's is bone, so a design that
        needs the dark asks for it here."""
        if kind not in ("dark", "light"):
            raise Stop(f"clip.ground({kind!r}): it is \"dark\" or \"light\".")
        light, dark = self._look["colors"], self._look["dark"]
        pole, tries = ("#ffffff", (light.get("band"), dark.get("band"), dark.get("bg"), light.get("text"))) if kind == "dark" else ("#000000", (light.get("bg"), light.get("surface"), light.get("band")))
        found = [c for c in tries if isinstance(c, str)]
        good = next((c for c in found if contrast(pole, rgb(c)) >= 6.0), None)
        if good:
            return rgb(good)
        best = max(found, key=lambda c: contrast(pole, rgb(c))) if found else "#808080"
        end = (0, 0, 0) if kind == "dark" else (255, 255, 255)
        for step in range(1, 21):  # its nearest colour, taken as far down (or up) as words need
            near = tuple(round(c + (e - c) * step / 20) for c, e in zip(rgb(best), end))
            if contrast(pole, near) >= 6.0:
                break
        return near

    def ink(self, name, on) -> tuple:
        """The same colour for words: where it cannot be read on `on`, the nearest to it that can."""
        own = self.color(name, on) if isinstance(name, str) and not name.startswith("#") else rgb(name)
        ground = self.color("bg", on) if on in ("light", "dark") else rgb(on)
        pole = (255, 255, 255) if contrast("#ffffff", ground) >= contrast("#000000", ground) else (0, 0, 0)
        same = {"band-text": "text", "text": "band-text", "band-muted": "muted", "muted": "band-muted"}.get(name) if isinstance(name, str) else None
        if same and contrast(own, ground) < INK and isinstance(other := self._set(on).get(same), str) and contrast(rgb(other), ground) >= INK:
            return rgb(other)  # the church's own for such a ground, before one that is worked out
        for step in range(21):
            near = tuple(round(c + (p - c) * step / 20) for c, p in zip(own, pole))
            if contrast(near, ground) >= INK:
                break
        return near

    def font(self, name: str = "body", size: float = 48, weight: int | str = 400, italic: bool = False):
        """A font at a size: "display" or "body" for the church's own, or a family by its name. The
        nearest weight that there is a file of."""
        family = self._look["fonts"].get(name, name)
        faces = _faces(tuple(self._look["places"])).get(_plain(family))
        if not faces:
            have = sorted({face[3] for held in _faces(tuple(self._look["places"])).values() for face in held})
            raise Stop(f"There is no font {family!r} here. There are: {', '.join(have)}. Bring one in: uv run kit design take FILE-OR-ADDRESS.")
        wanted = {"regular": 400, "medium": 500, "semibold": 600, "bold": 700, "black": 900, "light": 300}.get(weight, weight)
        if not isinstance(wanted, (int, float)):
            raise Stop(f"{weight!r} is not a weight. It is a number (400 is regular, 700 is bold), or regular, medium, semibold, bold.")
        face = min(faces, key=lambda f: (f[1] != italic, abs(f[0] - wanted)))
        return Font(face[2], round(float(size), 1))

    def picture(self, name: str) -> str:
        """A picture of the church's own, in design/art/, by its name."""
        for folder in self.held.get("pictures") or []:
            if (path := Path(folder) / name).is_file():
                return str(path)
        raise Stop(f"There is no picture {name!r} in design/art/. Bring it in: uv run kit design take FILE --from \"...\"")


@lru_cache(maxsize=256)
def _opened(path: str, size: float):
    from PIL import ImageFont

    return ImageFont.truetype(path, size)


@dataclass(frozen=True)
class Font:
    path: str
    size: float

    @property
    def face(self):
        return _opened(self.path, self.size)

    def at(self, size: float) -> "Font":
        return Font(self.path, round(float(size), 1))

    def width(self, text: str, track: float = 0) -> float:
        """How wide a text is, with `track` pixels put between its letters."""
        if not track:
            return self.face.getlength(text)
        return sum(self.face.getlength(c) + track for c in text) - track if text else 0.0


def read(path: str | Path) -> Clip:
    return Clip(json.loads(Path(path).read_text(encoding="utf-8")))
