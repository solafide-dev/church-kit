"""What one moment of a clip is drawn on.

Light is added up as numbers on a grid a quarter as fine, and made into a picture only when
something is laid over it. A little grain is put in then, in the brightness and in the colours,
because a soft light on a dark ground shows steps without it, and a video keeps its colours at
half the size and would lose a grain that was in the brightness alone.

Every word that is drawn is written down, with where it stands, how large it is and how much of it
is seen: checks.py works from that, and from the same moment drawn without its words."""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .clip import FPS, Stop, rgb  # noqa: F401

W, H = 1080, 1920
Q = 4  # the grid that light is reckoned on
SMOOTH = 3  # how much finer a shape is drawn than it is shown
THIN = 16  # pixels: a shape no thicker than this is a line, that may run through words


@lru_cache(maxsize=1)
def grid() -> tuple:
    """Across and down, in pixels, at each place of the light's grid."""
    down, across = np.mgrid[0:H // Q, 0:W // Q].astype(np.float32)
    return across * Q + Q / 2, down * Q + Q / 2


@lru_cache(maxsize=2)
def _grain(much: float) -> list:
    if not much:
        return [0.0] * 3
    chance = np.random.default_rng(5)
    bright = chance.normal(0, 0.8 * much, (H, W)).astype(np.float32)
    return [bright + np.kron(chance.normal(0, 1.1 * much, (H // 2, W // 2)).astype(np.float32), np.ones((2, 2), np.float32)) for _ in range(3)]


def up(field) -> np.ndarray:
    """A field of the light's grid at the picture's own size."""
    return np.asarray(Image.fromarray(np.asarray(field, np.float32)).resize((W, H), Image.BILINEAR))


def mask(field) -> Image.Image:
    """A field from 0 to 1 as a mask at the picture's own size."""
    return Image.fromarray((np.clip(field, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)


@lru_cache(maxsize=700)
def _letters(text: str, path: str, size: float, track: float, part: float) -> tuple:
    """A text as a mask, and where its corner stands from the point it is set at."""
    from .clip import Font

    font = Font(path, size)
    face = font.face
    box = face.getbbox(text, anchor="ls") if not track else (min(0, face.getbbox(text[:1] or " ", anchor="ls")[0]), face.getbbox(text, anchor="ls")[1], font.width(text, track) + size * 0.2, face.getbbox(text, anchor="ls")[3])
    left, top = math.floor(box[0]) - 2, math.floor(box[1]) - 2
    held = Image.new("L", (max(1, math.ceil(box[2]) - left + 3), max(1, math.ceil(box[3]) - top + 3)))
    pen = ImageDraw.Draw(held)
    if track:
        x = part - left
        for letter in text:
            pen.text((x, -top), letter, font=face, fill=255, anchor="ls")
            x += face.getlength(letter) + track
    else:
        pen.text((part - left, -top), text, font=face, fill=255, anchor="ls")
    ink = held.getbbox() or (0, 0, 1, 1)
    return held, left, top, ink


@lru_cache(maxsize=48)
def _shape(kind: str, points: tuple, width: float, radius: float) -> tuple:
    """A shape as a mask with soft edges, and where its corner stands."""
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    room = width + 2
    left, top = max(-8, math.floor(min(xs) - room)), max(-8, math.floor(min(ys) - room))
    right, foot = min(W + 8, math.ceil(max(xs) + room)), min(H + 8, math.ceil(max(ys) + room))
    if right <= left or foot <= top:
        return None, 0, 0
    fine = SMOOTH if (right - left) * (foot - top) < 700_000 else 2
    held = Image.new("L", ((right - left) * fine, (foot - top) * fine))
    pen = ImageDraw.Draw(held)
    at = [((x - left) * fine, (y - top) * fine) for x, y in points]
    thick = max(1, round(width * fine))
    if kind == "line":
        pen.line(at, fill=255, width=thick, joint="curve")
        if thick > 3:
            for x, y in (at[0], at[-1]):
                pen.ellipse((x - thick / 2, y - thick / 2, x + thick / 2, y + thick / 2), fill=255)
    elif kind == "polygon":
        pen.polygon(at, fill=255)
    elif kind in ("rect", "box"):
        box = (*at[0], at[1][0] - 1, at[1][1] - 1)
        pen.rounded_rectangle(box, radius=radius * fine, fill=255 if kind == "rect" else None, outline=None if kind == "rect" else 255, width=thick)
    else:
        pen.ellipse((*at[0], *at[1]), fill=255 if kind == "disc" else None, outline=None if kind == "disc" else 255, width=thick)
    return held.resize((right - left, foot - top), Image.BOX), left, top


class Canvas:
    """One moment. A design's own drawing is given this and the time:

        @stage.paint
        def ring(canvas, t):
            canvas.disc(540, 700, 60 + 30 * canvas.clip.voice(t), color)

    text, line, polygon, rect, box, disc, ring    drawn shapes; `alpha` is how much of each is seen, 0 to 1
    paste       a picture (PIL, with or without a part that is see-through)
    light       light on the grid (`grid()` gives across and down), in a colour
    spots       many points of light at once
    darken      a shade, where a field from 0 to 1 says
    picture     everything so far as a PIL picture, to change and give back
    """

    def __init__(self, clip, words: bool = True, dry: bool = False, grain: float = 1.0):
        self.clip, self.words, self.dry, self._much = clip, words, dry, grain
        self.t = 0.0
        self.begin(0.0)

    def begin(self, t: float) -> None:
        self.t, self._im, self._base, self._lo, self._spots = t, None, None, None, []
        self.said: list[dict] = []  # every text drawn, for the checks
        self.lines: list[tuple] = []  # every thin line drawn, for the checks
        self.layer = 0

    # Light ------------------------------------------------------------------------------------------------

    def fill(self, colour) -> None:
        """Cover everything: with a colour, or with a field of colours on the light's grid."""
        self._im, self._lo, self._spots = None, None, []
        self._base = np.array(colour, np.float32) if isinstance(colour, np.ndarray) and colour.ndim == 3 else np.full((H // Q, W // Q, 3), rgb(colour), np.float32)

    def light(self, field, colour) -> None:
        if self.dry:
            return
        if self._lo is None:
            self._lo = np.zeros((H // Q, W // Q, 3), np.float32)
        self._lo += np.asarray(field, np.float32)[..., None] * np.array(rgb(colour), np.float32)

    def spots(self, x, y, size, bright, colours) -> None:
        """Points of light: where, how large (in pixels, from the middle to where it is half gone), how
        bright (1 is the whole colour) and in what colour: one for all, or one for each."""
        if self.dry:
            return
        x, y = np.atleast_1d(np.asarray(x, np.float32)), np.atleast_1d(np.asarray(y, np.float32))
        many = len(x)
        size, bright = (np.broadcast_to(np.asarray(v, np.float32), (many,)) for v in (size, bright))
        held = np.asarray(colours if isinstance(colours, np.ndarray) else rgb(colours), np.float32)
        held = np.broadcast_to(held, (many, 3))
        seen = (bright > 0.01) & (x > -60) & (x < W + 60) & (y > -60) & (y < H + 60) & (size > 0)
        if seen.any():
            self._spots.append((x[seen], y[seen], np.clip(size[seen], 0.4, 40), bright[seen], held[seen]))

    def _stamp(self) -> tuple:
        """The points of light added up: which pixels, and how much of each colour."""
        where, much = [], [[], [], []]
        for x, y, size, bright, colour in self._spots:
            for low, high, reach in ((0, 1.2, 4), (1.2, 2.5, 8), (2.5, 5, 16), (5, 14, 44), (14, 41, 124)):
                here = (size >= low) & (size < high)
                if not here.any():
                    continue
                a, b, s, k, c = x[here], y[here], size[here], bright[here], colour[here]
                ia, ib, step = np.floor(a).astype(np.int32), np.floor(b).astype(np.int32), np.arange(-reach, reach + 1)
                across = np.exp(-((ia[:, None] + step - a[:, None]) ** 2) / (2 * s[:, None] ** 2))
                down = np.exp(-((ib[:, None] + step - b[:, None]) ** 2) / (2 * s[:, None] ** 2)) * k[:, None]
                held = down[:, :, None] * across[:, None, :]
                px, py = np.broadcast_arrays((ia[:, None] + step)[:, None, :], (ib[:, None] + step)[:, :, None])
                on = (px >= 0) & (px < W) & (py >= 0) & (py < H) & (held > 0.002)
                where.append((py * W + px)[on])
                whose = np.broadcast_to(np.arange(len(a))[:, None, None], held.shape)[on]
                for q in range(3):
                    much[q].append(held[on] * c[whose, q])
        return np.concatenate(where), [np.concatenate(m) for m in much]

    @property
    def picture(self) -> Image.Image:
        """Everything so far, as a picture. What is drawn on it is on the clip."""
        if self.dry:
            if self._im is None:
                self._im = Image.new("RGB", (W, H))
            return self._im
        if self._im is not None and self._lo is None and self._base is None and not self._spots:
            return self._im
        spots = self._stamp() if self._spots else None
        grain, out = _grain(self._much), []
        under = self._im.split() if self._im is not None else None
        for q in range(3):
            behind = np.asarray(under[q], np.float32) if under is not None else up(self._base[..., q]) if self._base is not None else np.zeros((H, W), np.float32)
            if self._lo is None and not spots:
                held = behind + grain[q]
            else:
                held = behind.copy()
                if self._lo is not None:
                    held += up(self._lo[..., q])
                if spots:
                    held += np.bincount(spots[0], spots[1][q], W * H).reshape(H, W).astype(np.float32)
                bright = held > 180
                if bright.any():  # light that is added to light grows towards white and does not break off; what is behind it is never dimmed by it
                    held[bright] = np.maximum(180 + (1 - np.exp((180 - held[bright]) / 75)) * 75, behind[bright])
                held += grain[q]
            out.append(Image.fromarray(np.clip(held, 0, 255, out=held).astype(np.uint8)))
        self._im, self._base, self._lo, self._spots = Image.merge("RGB", out), None, None, []
        return self._im

    @picture.setter
    def picture(self, new: Image.Image) -> None:
        if new.size != (W, H):
            raise Stop(f"The picture given back is {new.width} by {new.height}, and the clip is {W} by {H}.")
        self._im, self._base, self._lo, self._spots = new.convert("RGB"), None, None, []

    def darken(self, field, colour=(0, 0, 0)) -> None:
        """Lay a colour over what is there: a field on the light's grid, 0 for none of it and 1 for all."""
        if self.dry:
            return
        field = np.clip(np.asarray(field, np.float32), 0, 1)
        if self._im is None and self._base is not None and not self._spots:  # still numbers: no step can come of it
            self._base = self._base * (1 - field[..., None]) + np.array(rgb(colour), np.float32) * field[..., None]
            self._lo = self._lo * (1 - field[..., None]) if self._lo is not None else None
        else:
            self.picture.paste(rgb(colour), (0, 0), mask(field))

    # What is laid on ---------------------------------------------------------------------------------------

    def paste(self, picture: Image.Image, x: float = 0, y: float = 0, alpha: float = 1.0, through: Image.Image | None = None) -> None:
        """A picture with its corner at a place. `through` is a mask of its size."""
        if alpha <= 0.004 or self.dry:
            return
        held = through or (picture.getchannel("A") if picture.mode in ("RGBA", "LA") else None)
        if alpha < 0.996:
            held = held.point([round(v * alpha) for v in range(256)]) if held else Image.new("L", picture.size, round(255 * alpha))
        self.picture.paste(picture.convert("RGB") if picture.mode != "RGB" else picture, (round(x), round(y)), held)

    def _put(self, held, x: int, y: int, colour, alpha: float) -> None:
        if held is None or alpha <= 0.004 or self.dry:
            return
        if alpha < 0.996:  # by the mask: a font drawn by Pillow takes no notice of a see-through colour
            held = held.point([round(v * alpha) for v in range(256)])
        self.picture.paste(rgb(colour), (x, y), held)

    def text(self, x: float, y: float, text: str, font, colour, alpha: float = 1.0, track: float = 0, align: str = "left", role: str = "detail", word: int | None = None,
             lit: bool | None = None, by: str = "") -> float:
        """One line of words, standing on `y`. `align` is what of it stands at `x`: left, center or
        right. Returns how wide it is. `role`, `word`, `lit` and `by` are for the checks."""
        text = str(text)
        if not text.strip():
            return 0.0
        wide = font.width(text, track)
        x -= {"left": 0, "center": wide / 2, "right": wide}[align]
        whole = math.floor(x)
        part = round((x - whole) * 4) / 4
        held, left, top, ink = _letters(text, font.path, font.size, round(track, 2), part)
        at = (whole + left, round(y) + top)
        if alpha > 0.004:
            self.said.append({"text": text, "role": role, "word": word, "lit": lit, "by": by, "alpha": round(float(alpha), 3), "size": font.size, "colour": rgb(colour), "font": font.path,
                              "box": (at[0] + ink[0], at[1] + ink[1], at[0] + ink[2], at[1] + ink[3]), "at": at, "key": (text, font.path, font.size, round(track, 2), part), "layer": self.layer})
            if self.words:
                self._put(held, *at, colour, alpha)
        return wide

    def _drawn(self, kind: str, points, width: float, radius: float, colour, alpha: float) -> None:
        if alpha <= 0.004:
            return
        points = tuple((round(float(a), 2), round(float(b), 2)) for a, b in points)
        self._thin(kind, points, width, alpha)
        if self.dry:
            return
        held, x, y = _shape(kind, points, round(float(width), 2), round(float(radius), 1))
        self._put(held, x, y, colour, alpha)

    def _thin(self, kind, points, width, alpha) -> None:
        if alpha < 0.15:
            return
        if kind == "line" and width <= THIN:
            self.lines += [(*a, *b, width, self.layer) for a, b in zip(points, points[1:])]
        elif kind in ("rect", "box"):
            (a, b), (c, d) = points
            if kind == "box" and width <= THIN:
                self.lines += [(a, b, c, b, width, self.layer), (c, b, c, d, width, self.layer), (c, d, a, d, width, self.layer), (a, d, a, b, width, self.layer)]
            elif kind == "rect" and min(abs(c - a), abs(d - b)) <= THIN:
                across = abs(c - a) >= abs(d - b)
                self.lines.append((a, (b + d) / 2, c, (b + d) / 2, abs(d - b), self.layer) if across else ((a + c) / 2, b, (a + c) / 2, d, abs(c - a), self.layer))

    def line(self, points, width: float, colour, alpha: float = 1.0) -> None:
        points = list(points)
        if len(points) > 1:
            self._drawn("line", points, width, 0, colour, alpha)

    def polygon(self, points, colour, alpha: float = 1.0) -> None:
        self._drawn("polygon", points, 0, 0, colour, alpha)

    def rect(self, x: float, y: float, right: float, foot: float, colour, alpha: float = 1.0, radius: float = 0) -> None:
        if right - x >= 0.5 and foot - y >= 0.5:
            self._drawn("rect", ((x, y), (right, foot)), 0, radius, colour, alpha)

    def box(self, x: float, y: float, right: float, foot: float, width: float, colour, alpha: float = 1.0, radius: float = 0) -> None:
        """The outline of a rectangle."""
        self._drawn("box", ((x, y), (right, foot)), width, radius, colour, alpha)

    def disc(self, x: float, y: float, size: float, colour, alpha: float = 1.0) -> None:
        if size > 0.3:
            self._drawn("disc", ((x - size, y - size), (x + size, y + size)), 0, 0, colour, alpha)

    def ring(self, x: float, y: float, size: float, width: float, colour, alpha: float = 1.0) -> None:
        if size > 0.3:
            self._drawn("ring", ((x - size, y - size), (x + size, y + size)), width, 0, colour, alpha)

    def soften(self, by: float) -> None:
        """Blur everything so far."""
        if not self.dry:
            self.picture = self.picture.filter(ImageFilter.GaussianBlur(by))
