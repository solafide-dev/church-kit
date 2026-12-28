"""The parts of a clip. Each is put on the stage once, says how it looks at a moment, and
decides nothing of what a clip looks like: where, how large, in what colour and how it moves
are the design's to say.

Wherever a part takes a number that may change (how strong, where, how large), it takes a
function of the time too: `strength=lambda t: ramp(t, 3, 1.5)`."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from .canvas import H, Q, W, Canvas, grid
from .clip import FPS, Clip, Stop, rgb

# Time ---------------------------------------------------------------------------------------------------


def ease(x: float) -> float:
    """From 0 to 1, beginning and ending softly."""
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(t: float, at: float, over: float = 0.5, back: float | None = None) -> float:
    """0 before `at`, 1 when `over` seconds have passed, soft at both ends. With `back`, it goes
    down to 0 again from that time on, as quickly."""
    up = ease((t - at) / over) if over > 0 else float(t >= at)
    return up if back is None else up * (1 - (ease((t - back) / over) if over > 0 else float(t >= back)))


def wave(t: float, every: float, between: tuple = (0.0, 1.0)) -> float:
    """Slowly there and back, once in `every` seconds."""
    return between[0] + (between[1] - between[0]) * (0.5 - 0.5 * math.cos(2 * math.pi * t / every))


def mix(one, other, by: float):
    """Between two numbers, two places or two colours: 0 is the first, 1 the second."""
    if isinstance(one, (int, float)):
        return one + (other - one) * by
    if isinstance(one, str) or isinstance(other, str):
        one, other = rgb(one), rgb(other)
    return tuple(a + (b - a) * by for a, b in zip(one, other))


def path(t: float, *stops) -> tuple:
    """Where something is that goes from place to place: path(t, (0, (100, 900)), (2.5, (540, 700)))."""
    if t <= stops[0][0]:
        return tuple(stops[0][1])
    for (a, here), (b, there) in zip(stops, stops[1:]):
        if t < b:
            return mix(tuple(here), tuple(there), ease((t - a) / (b - a)))
    return tuple(stops[-1][1])


def value(given, t: float):
    return given(t) if callable(given) else given


# Lines --------------------------------------------------------------------------------------------------


def circle(x: float, y: float, size: float, begin: float = -90, turn: float = 360) -> list:
    """The points of a circle, or of a part of one, for a Stroke. Angles are in degrees, clockwise from the right."""
    steps = max(12, round(abs(turn) / 3))
    return [(x + size * math.cos(math.radians(begin + turn * n / steps)), y + size * math.sin(math.radians(begin + turn * n / steps))) for n in range(steps + 1)]


def arch(left: float, right: float, top: float, foot: float, pointed: float = 0.0) -> list:
    """The points of an arch, from its left foot over the top to the right. `pointed`: 0 is a round
    head, 1 a sharp one."""
    middle, half = (left + right) / 2, (right - left) / 2
    out = [(left, foot)]
    for n in range(61):
        a = math.pi * n / 60
        x, y = -math.cos(a) * half, math.sin(a) * half
        y = y * (1 + pointed * 0.55 * (1 - abs(x) / half))
        out.append((middle + x, top + half * (1 + pointed * 0.55) - y))
    return [*out, (right, foot)]


# The stage ----------------------------------------------------------------------------------------------


class Part:
    """Something on the stage. `during` is when it is there, (from, to), either of which may be None;
    `fade` is how many seconds it takes to come and to go."""

    def __init__(self, during=None, fade: float = 0.4, alpha=1.0):
        self.during, self.fade, self.alpha, self.clip = during or (None, None), fade, alpha, None

    def ready(self, clip: Clip, stage: "Stage") -> None:
        """Once, before the first moment is drawn: what does not change is made here."""

    def seen(self, t: float) -> float:
        start, stop = self.during
        out = float(value(self.alpha, t))
        if start is not None:
            out *= ease((t - start) / self.fade) if self.fade > 0 else float(t >= start)
        if stop is not None:
            out *= 1 - ease((t - stop + self.fade) / self.fade) if self.fade > 0 else float(t < stop)
        return min(1.0, max(0.0, out))

    def draw(self, canvas: Canvas, t: float) -> None:
        raise NotImplementedError


class _Painted(Part):
    def __init__(self, work):
        super().__init__()
        self.work = work

    def draw(self, canvas, t):
        self.work(canvas, t)


class Stage:
    """Takes the parts, the furthest back first.

    ground     the colour that words stand on, for a part that is not told one (Ground sets it)
    after      seconds after the voice has ended, for a closing card: set it in the design
    grain      how much grain keeps soft light from showing steps: 1 is a little; 0 is none
    """

    def __init__(self, clip: Clip):
        self.clip, self.parts, self.grain, self.ground = clip, [], 1.0, None
        self._ready = False

    @property
    def after(self) -> float:
        return self.clip.after

    @after.setter
    def after(self, seconds: float) -> None:
        if not 0 <= float(seconds) <= 15:
            raise Stop(f"stage.after is {seconds!r}: the closing card stays for 0 to 15 seconds.")
        self.clip.after = float(seconds)

    def add(self, *parts):
        """Put parts on the stage, one in front of the other. Gives back the last."""
        for part in parts:
            if not hasattr(part, "draw"):
                raise Stop(f"stage.add takes parts such as Ground(...) or Words(...), and was given {type(part).__name__}. For drawing of your own, put @stage.paint above a function of (canvas, t).")
            self.parts.append(part)
        return parts[-1] if parts else None

    def paint(self, work):
        """Above a function of (canvas, t): it draws at its place among the parts."""
        self.parts.append(_Painted(work))
        return work

    def ready(self) -> "Stage":
        if not self._ready:
            for part in self.parts:
                part.clip = self.clip
                part.ready(self.clip, self) if hasattr(part, "ready") else None
            self._ready = True
        return self

    def draw(self, canvas: Canvas, t: float) -> None:
        self.ready()
        canvas.begin(t)
        for n, part in enumerate(self.parts):
            canvas.layer = n
            part.draw(canvas, t)


# What is behind -------------------------------------------------------------------------------------------


class Ground(Part):
    """What is behind everything: one colour; or from `colour` at the top to `foot`; and with
    `middle`, a colour that is strongest round `at` and goes over into the rest within `size`."""

    def __init__(self, colour, foot=None, middle=None, at=(540, 800), size: float = 900, **more):
        super().__init__(**more)
        self.colour, self.foot, self.middle, self.at, self.size = rgb(colour), rgb(foot) if foot is not None else None, middle and rgb(middle), at, size

    def ready(self, clip, stage):
        across, down = grid()
        field = np.empty((H // Q, W // Q, 3), np.float32)
        field[:] = self.colour
        if self.foot:
            field += (np.array(self.foot, np.float32) - np.array(self.colour, np.float32)) * (down / H)[..., None]
        if self.middle:
            near = np.exp(-(((across - self.at[0]) ** 2 + (down - self.at[1]) ** 2) / self.size ** 2))
            field += (np.array(self.middle, np.float32) - field) * near[..., None]
        self.field = field
        if stage.ground is None:
            stage.ground = self.colour

    def draw(self, canvas, t):
        canvas.fill(self.field)


def _fitted(file, what: str) -> Image.Image:
    if isinstance(file, Image.Image):
        return file.convert("RGB")
    if not file:
        raise Stop(f"{what} has no picture to show: it was given {file!r}. Where a clip may have none, say what is drawn then: if clip.art: ... else: ...")
    try:
        with Image.open(file) as held:
            return held.convert("RGB")
    except OSError as err:
        raise Stop(f"{what} cannot open {file}: {err}") from None


class Picture(Part):
    """A picture that fills the clip, or `box`, and moves slowly.

    start, end      what of it is seen: (across, down, closer). (0.5, 0.5, 1) is the middle, as much of it as fills
                    the box; (0.3, 0.4, 1.5) is nearer, about a place left of the middle.
    over            when it goes from start to end; left out, the whole clip.
    wash            (colour, how much): a colour laid over it, 0 to 1, so that words can be read there.
    tone            (dark, light): two colours in place of its own, for an engraving or an old photograph.
    seen_by         lights (Glow, Rays): the picture is seen only as far as they reach, and is dark elsewhere.
    lit             a number or a function of time, 0 to 1: how bright the brightest parts of it shine,
                    such as windows at dusk. lit=clip.voice has them follow the voice. It is for small bright things on a
                    dark ground, not for a wide soft surface such as wool, a wall or a sky.
    lit_from        how bright a part begins to be one of those, 0 to 1; 0.3 brighter, it is one altogether, so above 0.7 nothing shines fully. lit_like: only those near this colour.
    blur            in pixels.
    """

    def __init__(self, file, start=(0.5, 0.5, 1.0), end=None, over=None, wash=None, tone=None, seen_by=None, lit=None, lit_from: float = 0.55, lit_like=None, blur: float = 0, box=(0, 0, W, H), **more):
        super().__init__(**more)
        self.file, self.start, self.end, self.over, self.wash, self.tone, self.lit, self.lit_from, self.lit_like, self.blur, self.box = file, start, end or start, over, wash, tone, lit, lit_from, lit_like, blur, box
        self.seen_by = list(seen_by) if isinstance(seen_by, (list, tuple)) else [seen_by] if seen_by is not None else []
        if min(self.start[2], self.end[2]) < 1:
            raise Stop("Picture: the last number of start and end is how close it is, and is 1 or more: at less than 1 the picture would not fill its place.")

    def ready(self, clip, stage):
        for light in self.seen_by:
            light.clip = clip
            light.ready(clip, stage)
        held = _fitted(self.file, "Picture")
        self.wide, self.high = round(self.box[2] - self.box[0]), round(self.box[3] - self.box[1])
        cover = max(self.wide / held.width, self.high / held.height)
        close = max(self.start[2], self.end[2])
        if cover * close < 1:  # drawn once at the size it is closest at, and only moved after that
            held = held.resize((max(self.wide, round(held.width * cover * close)), max(self.high, round(held.height * cover * close))), Image.LANCZOS)
        if self.blur:
            held = held.filter(ImageFilter.GaussianBlur(self.blur))
        if self.tone:
            dark, light = np.array(rgb(self.tone[0]), np.float32), np.array(rgb(self.tone[1]), np.float32)
            grey = np.asarray(held.convert("L"), np.float32)
            low, top = np.percentile(grey, (1, 99))
            grey = np.clip((grey - low) / max(1.0, top - low), 0, 1)[..., None]
            held = Image.fromarray((dark + (light - dark) * grey).astype(np.uint8))
        self.unlit = None
        if self.lit is not None:
            own = np.asarray(held, np.float32)
            bright = own.max(axis=2) / 255
            shines = np.clip((bright - self.lit_from) / 0.3, 0, 1)  # over a wide step: a narrow one shows stains where a soft surface lies about lit_from
            if self.lit_like is not None:
                far = np.abs(own / np.maximum(own.max(axis=2, keepdims=True), 1) - np.array(rgb(self.lit_like), np.float32) / max(1, *rgb(self.lit_like))).max(axis=2)
                shines *= np.clip((0.42 - far) / 0.15, 0, 1)
            soft = np.asarray(Image.fromarray((shines * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
            self.unlit = Image.fromarray((own * (1 - soft * 0.68)).astype(np.uint8))
            glow = Image.fromarray((own * soft).astype(np.uint8))
            small = glow.resize((max(1, glow.width // 8), max(1, glow.height // 8)), Image.BOX)
            glow = np.asarray(small.filter(ImageFilter.GaussianBlur(7)).resize(held.size, Image.BILINEAR), np.float32) * 0.8
            held = Image.fromarray((255 - (255 - own * (1 + 0.15 * soft).clip(0, 1.2)).clip(0, 255) * (1 - glow / 255)).clip(0, 255).astype(np.uint8))
        if self.wash:
            colour, much = Image.new("RGB", held.size, rgb(self.wash[0])), min(1.0, max(0.0, float(self.wash[1])))
            held = Image.blend(held, colour, much)
            self.unlit = self.unlit and Image.blend(self.unlit, colour, much)
        self.held, self.close = held, close

    def _view(self, t, much: float = 1.0):
        """What of it is seen at a time; `much` is how lit it is, where it has an unlit side."""
        held = self.held
        begin, stop = self.over or (0.0, self.clip.end)
        by = ease((t - begin) / max(0.01, stop - begin)) * 0.35 + min(1, max(0, (t - begin) / max(0.01, stop - begin))) * 0.65  # nearly even, and soft at its ends
        x, y, close = mix(tuple(map(float, self.start)), tuple(map(float, self.end)), by)
        cover = max(self.wide / held.width, self.high / held.height) * close
        w, h = self.wide / cover, self.high / cover
        left, top = min(max(x * held.width - w / 2, 0), held.width - w), min(max(y * held.height - h / 2, 0), held.height - h)

        def part(box):  # the two sides are mixed before they are moved: moving them is what takes long
            lit = held.crop(box)
            return lit if self.unlit is None or much >= 1 else Image.blend(self.unlit.crop(box), lit, max(0.0, much))

        if (round(w), round(h)) == (self.wide, self.high) and self.start == self.end:
            return part((round(left), round(top), round(left) + self.wide, round(top) + self.high))
        a, b = max(0, math.floor(left) - 4), max(0, math.floor(top) - 4)  # with a few pixels beside it, for its edges
        near = part((a, b, min(held.width, math.ceil(left + w) + 4), min(held.height, math.ceil(top + h) + 4)))
        box = (max(0.0, left - a), max(0.0, top - b), min(float(near.width), left - a + w), min(float(near.height), top - b + h))
        return near.resize((self.wide, self.high), Image.BICUBIC, box=box)

    def draw(self, canvas, t):
        seen = self.seen(t)
        if seen <= 0.004 or canvas.dry:
            return
        view = self._view(t, 1.0 if self.unlit is None else min(1.0, max(0.0, float(value(self.lit, t)))))
        through = None
        if self.seen_by:
            field = np.clip(sum(light.field(t) for light in self.seen_by), 0, 1)
            through = Image.fromarray((field * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR).crop(tuple(round(v) for v in self.box))
        canvas.paste(view, self.box[0], self.box[1], seen, through)


class Footage(Part):
    """The video the words go on, for a clip that was cut from one (clip.video). It fills the clip,
    and its last picture stays, darker, behind the closing card. `closing` is how dark: 0 to 1."""

    def __init__(self, wash=None, closing: float = 0.72, colour=None, **more):
        super().__init__(**more)
        self.wash, self.closing, self.colour, self._reader = wash, closing, colour, None

    def ready(self, clip, stage):
        from .film import Reader

        if not clip.video:
            raise Stop("Footage() is for a clip that was cut from a video, and this one has only sound. A design for both asks first: if clip.video: ... else: ...")
        if stage.ground is None:
            stage.ground = (20, 20, 20)
        self.colour = rgb(self.colour if self.colour is not None else clip.color("band"))
        self._reader = Reader(clip.video, W, H, clip.fps, clip.length)

    def draw(self, canvas, t):
        if canvas.dry:
            return
        canvas.picture = Image.fromarray(self._reader.frame(t))
        if self.wash:
            canvas.paste(Image.new("RGB", (W, H), rgb(self.wash[0])), alpha=float(self.wash[1]))
        if (dark := ramp(t, self.clip.length + 0.1, 0.6) * self.closing) > 0:
            canvas.paste(Image.new("RGB", (W, H), self.colour), alpha=dark)


class Shade(Part):
    """Darker, or in another colour, where words will stand: round `box`, and soft for `soft` pixels beside it."""

    def __init__(self, box, colour=(0, 0, 0), much=0.6, soft: float = 160, **more):
        super().__init__(**more)
        self.box, self.colour, self.much, self.soft = box, rgb(colour), much, max(1.0, soft)

    def ready(self, clip, stage):
        across, down = grid()
        left, top, right, foot = self.box
        away = np.hypot(np.maximum(np.maximum(left - across, across - right), 0), np.maximum(np.maximum(top - down, down - foot), 0)) / self.soft
        self.field = np.exp(-(away * 1.6) ** 2)

    def draw(self, canvas, t):
        if (much := float(value(self.much, t)) * self.seen(t)) > 0.004:
            canvas.darken(self.field * much, self.colour)


# Light --------------------------------------------------------------------------------------------------


class Light(Part):
    """Light on the grid. `strength` is a number or a function of time. `voice` is how much of it is the
    voice's, 0 to 1. With `travels`, in pixels a second, the light leaves its source as the voice is
    heard and goes outward, so that a pause is seen as a dark band that passes. `within` keeps it inside
    a shape, given by its points, such as a window: within=arch(...)."""

    def __init__(self, at=(540, 500), colour="#ffd890", strength=0.8, voice: float = 0.0, travels: float = 0, within=None, **more):
        super().__init__(**more)
        self.at, self.colour, self.strength, self.voice, self.travels, self.within, self._held, self._room = at, colour, strength, voice, travels, within, None, None

    def shape(self, x: float, y: float, across, down) -> np.ndarray:
        """How much light there is at each place, 0 to 1."""
        raise NotImplementedError

    def field(self, t: float) -> np.ndarray:
        place = value(self.at, t)
        across, down = grid()
        if self._held is None or self._held[0] != tuple(place):
            self._held = (tuple(place), self.shape(*place, across, down).astype(np.float32), np.hypot(across - place[0], down - place[1]) if self.travels else None)
        much = float(value(self.strength, t)) * self.seen(t)
        if self.voice and self.travels:
            when = t - self._held[2] / self.travels
            steps = np.arange(0, 2300, 24) / self.travels
            loud = np.array([self.clip.voice(t - s) if t - s >= 0 else 0.5 for s in steps], np.float32)
            heard = np.interp(((t - when) * self.travels).ravel(), steps * self.travels, loud).reshape(when.shape).astype(np.float32)
            return self._held[1] * (much * (1 - self.voice + self.voice * heard))
        return self._held[1] * (much * (1 - self.voice + self.voice * self.clip.voice(t)))

    def draw(self, canvas, t):
        if canvas.dry:
            return
        field = self.field(t)
        if self.within is not None:
            if self._room is None:
                from PIL import ImageDraw

                held = Image.new("L", (W, H))
                ImageDraw.Draw(held).polygon([tuple(p) for p in self.within], fill=255)
                self._room = np.asarray(held.resize((W // Q, H // Q), Image.BOX), np.float32) / 255
            field = field * self._room
        canvas.light(field, value(self.colour, t))


class Glow(Light):
    """A soft round light. `size` is how far it reaches; two numbers make it wider than high, or higher than wide."""

    def __init__(self, at=(540, 500), size=320, **more):
        super().__init__(at, **more)
        self.size = size if isinstance(size, (tuple, list)) else (size, size)

    def shape(self, x, y, across, down):
        return np.exp(-(((across - x) / self.size[0]) ** 2 + ((down - y) / self.size[1]) ** 2))


class Rays(Light):
    """Light in rays from a place, which may be outside the picture. `toward` is the way they go in
    degrees (0 is down, 90 to the right, 180 up), `spread` how wide they open to each side, `count` how
    many there are about in that, `reach` how far they go, and `soft` how much light is between them, 0 to 1."""

    def __init__(self, at=(540, -300), toward: float = 0, spread: float = 40, count: int = 9, reach: float = 1500, soft: float = 0.4, turns: float = 0, **more):
        super().__init__(at, **more)
        self.toward, self.spread, self.count, self.reach, self.soft, self.turns = toward, spread, count, reach, soft, turns
        if turns:
            self.field = self._turning

    def shape(self, x, y, across, down, turned: float = 0.0):
        angle = np.degrees(np.arctan2(across - x, down - y)) - self.toward
        angle = (angle + 180) % 360 - 180
        far = np.hypot(across - x, down - y)
        rays = 0.5 + 0.5 * np.cos(math.pi * self.count * angle / self.spread + turned)
        rays = rays * (0.72 + 0.28 * np.cos(math.pi * self.count * 0.37 * angle / self.spread + 1.3 - turned * 0.6))
        return (self.soft + (1 - self.soft) * rays) * np.exp(-(angle / self.spread) ** 2) * np.exp(-(far / self.reach) ** 2)

    def _turning(self, t):
        across, down = grid()
        x, y = value(self.at, t)
        self._held = ((x, y), self.shape(x, y, across, down, self.turns * t).astype(np.float32), np.hypot(across - x, down - y))
        return Light.field(self, t)


class Lamp(Part):
    """One small light: a bright point and the glow about it. `at` may be a function of time, and so may
    `size` and `strength`."""

    def __init__(self, at, size=7, colour="#ffcf80", core="#fff4dc", strength=1.0, voice: float = 0.0, **more):
        super().__init__(**more)
        self.at, self.size, self.colour, self.core, self.strength, self.voice = at, size, colour, core, strength, voice

    def draw(self, canvas, t):
        much = float(value(self.strength, t)) * self.seen(t) * (1 - self.voice + self.voice * self.clip.voice(t))
        if much <= 0.01 or canvas.dry:
            return
        (x, y), size = value(self.at, t), float(value(self.size, t))
        across, down = grid()
        far = (across - x) ** 2 + (down - y) ** 2
        canvas.light(np.exp(-far / (2 * (size * 3.2) ** 2)) * 0.5 * much + np.exp(-far / (2 * (size * 9) ** 2)) * 0.2 * much, value(self.colour, t))
        canvas.spots(x, y, size, 1.1 * much, value(self.core, t))


class Sky(Part):
    """Many points of light that come slowly toward one, as stars seen from something that moves.

    many       how many
    opens      when they are there; with `bursts`, they come out of one point at `at` then, and fill the sky
    speed      how fast they come: 1 is slow
    rushes     [(when, how far, in how many seconds)]: where they come faster for a while
    colours    the colours they are in, each as often as the others
    clear      boxes (left, top, right, foot) where words stand, and the lights are faint
    voice      how much of their brightness is the voice's, 0 to 1
    size       how large they are: 1 is small
    """

    def __init__(self, many: int = 4000, opens: float = 0.0, at=(540, 760), bursts: bool = False, speed: float = 1.0, rushes=(), colours=("#ffce7c", "#f6eedc", "#96b8f0"), clear=(), voice: float = 0.45,
                 strength=1.0, size: float = 1.0, seed: int = 7, **more):
        super().__init__(**more)
        if not 0 < many <= 20000:
            raise Stop(f"Sky(many={many}): from 1 to 20000 lights can be drawn in good time.")
        self.many, self.opens, self.at, self.bursts, self.speed, self.rushes, self.colours, self.clear, self.voice, self.strength, self.size, self.seed = (
            int(many), opens, at, bursts, speed, rushes, colours, clear, voice, strength, size, seed)

    def ready(self, clip, stage):
        chance = np.random.default_rng(self.seed)
        n = self.many
        self.turn, self.out, self.deep = chance.uniform(0, 2 * np.pi, n), np.sqrt(chance.uniform(0.004, 1, n)) * 1.15, chance.uniform(0, 1, n)
        self.great, self.phase = chance.pareto(2.6, n) * 0.5 + 0.35, chance.uniform(0, 6.28, n)
        self.held = np.array([rgb(c) for c in self.colours], np.float32)[chance.integers(0, len(self.colours), n)]

    def draw(self, canvas, t):
        since = t - self.opens
        if since < 0 or canvas.dry or (seen := self.seen(t) * float(value(self.strength, t))) <= 0.01:
            return
        come = 0.045 * self.speed * since + sum(far * ramp(t, when, over) for when, far, over in self.rushes) + (0.30 * (1 - math.exp(-since / 1.1)) if self.bursts else 0)
        deep = np.mod(self.deep - come, 1)
        away = self.out * 300 / (deep * 1.05 + 0.10) * (0.08 + 0.92 * (1 - math.exp(-since / 0.42)) if self.bursts else 1)
        x, y = self.at[0] + np.cos(self.turn) * away, self.at[1] + np.sin(self.turn) * away * 1.25
        near = 1 - deep
        bright = np.clip(near * 5, 0, 1) * np.clip(deep * 9, 0, 1) * self.great * (0.38 + 0.62 * near) * (1 + 0.18 * np.sin(self.phase + t * 3))
        bright *= 1.75 * (1 - self.voice + self.voice * self.clip.voice(t)) * seen
        if self.bursts:
            bright *= 1 + 1.5 * math.exp(-since / 0.35)
            across, down = grid()
            far = (across - self.at[0]) ** 2 + (down - self.at[1]) ** 2
            canvas.light(np.exp(-far / (120 + 900 * since) ** 2) * (1.1 * math.exp(-since / 0.30) * seen), self.colours[0])
        for left, top, right, foot in self.clear:
            bright = bright * np.where((x > left) & (x < right) & (y > top) & (y < foot), 0.07, 1)
        canvas.spots(x, y, (0.65 + 1.15 * near ** 2) * (0.8 + 0.35 * np.minimum(self.great, 3)) * self.size, np.minimum(bright, 1.6), self.held)


# Drawn things -------------------------------------------------------------------------------------------


class Stroke(Part):
    """A line through points, drawn once and laid on: arch(...) and circle(...) give the points of
    those. `grows` is how much of it is there, 0 to 1, as a function of time, for a line that draws itself."""

    def __init__(self, points, width: float = 3, colour="#ffffff", grows=None, **more):
        super().__init__(**more)
        self.points, self.width, self.colour, self.grows = [tuple(map(float, p)) for p in points], width, colour, grows
        if len(self.points) < 2:
            raise Stop("Stroke needs two points or more.")

    def draw(self, canvas, t):
        seen, points = self.seen(t), self.points
        if self.grows is not None:
            wanted = min(1.0, max(0.0, float(value(self.grows, t))))
            if wanted <= 0.001:
                return
            steps = [math.dist(a, b) for a, b in zip(points, points[1:])]
            left, out = sum(steps) * wanted, [points[0]]
            for (a, b), step in zip(zip(points, points[1:]), steps):
                if left < step:
                    out.append(mix(a, b, left / step))
                    break
                out.append(b)
                left -= step
            points = out
        canvas.line(points, value(self.width, t), value(self.colour, t), seen)


class Rule(Part):
    """A short line, or a bar: `wide` by `high`, its left end (or its middle, with align="center") at `at`."""

    def __init__(self, at=(80, 1000), wide=120, high=5, colour="#ffffff", align: str = "left", **more):
        super().__init__(**more)
        self.at, self.wide, self.high, self.colour, self.align = at, wide, high, colour, align

    def room(self) -> tuple:
        return float(value(self.wide, 0)), float(value(self.high, 0))

    def draw(self, canvas, t, at=None, alpha=1.0):
        (x, y), wide, high = at or value(self.at, t), float(value(self.wide, t)), float(value(self.high, t))
        x -= {"left": 0, "center": wide / 2, "right": wide}[self.align]
        canvas.rect(x, y, x + wide, y + high, value(self.colour, t), self.seen(t) * alpha)


class Progress(Part):
    """How much of the clip has passed, as a line that fills: from `at`, `wide` long."""

    def __init__(self, at=(80, 1380), wide: float = 800, high: float = 4, colour="#ffffff", behind=None, **more):
        super().__init__(**more)
        self.at, self.wide, self.high, self.colour, self.behind = at, wide, high, colour, behind

    def draw(self, canvas, t):
        x, y = self.at
        if self.behind is not None:
            canvas.rect(x, y, x + self.wide, y + self.high, self.behind, self.seen(t))
        canvas.rect(x, y, x + max(self.high, self.wide * min(1.0, max(0.0, t / self.clip.length))), y + self.high, self.colour, self.seen(t))


class Drawing(Part):
    """Something drawn once and moved: a file (SVG, or PNG with a see-through ground), or a piece of
    Typst, as the church's cards are written: Drawing('#circle(radius: 40pt, stroke: 3pt + rgb("#c9a45c"))').
    One point is one pixel. `wide` sizes it. `at` is where its middle is, and `turn` (degrees), `closer`
    (1 is its size) and `alpha` may all be functions of time. `colour` draws it all in one colour."""

    def __init__(self, what: str, at=(540, 800), wide: float | None = None, turn=0, closer=1.0, colour=None, **more):
        super().__init__(**more)
        self.what, self.at, self.wide, self.turn, self.closer, self.colour = what, at, wide, turn, closer, colour

    def ready(self, clip, stage):
        self.held = drawn(self.what, self.wide, tuple(clip.held["look"]["places"]))
        if self.colour is not None:
            self.held = tinted(self.held, self.colour)

    def room(self) -> tuple:
        return self.held.size

    def draw(self, canvas, t, at=None, alpha=1.0):
        seen = self.seen(t) * alpha
        if seen <= 0.004 or canvas.dry:
            return
        (x, y), turn, closer, held = at or value(self.at, t), float(value(self.turn, t)), float(value(self.closer, t)), self.held
        if closer <= 0.01:
            return
        if abs(closer - 1) > 0.002:
            held = held.resize((max(1, round(held.width * closer)), max(1, round(held.height * closer))), Image.BICUBIC)
        if turn % 360:
            held = held.rotate(-turn, Image.BICUBIC, expand=True)
        canvas.paste(held, x - held.width / 2, y - held.height / 2, seen)


def tinted(picture: Image.Image, colour) -> Image.Image:
    out = Image.new("RGBA", picture.size, (*rgb(colour), 0))
    out.putalpha(picture.convert("RGBA").getchannel("A"))
    return out


def drawn(what, wide: float | None, places: tuple) -> Image.Image:
    """An SVG, a picture or a piece of Typst as a picture with a see-through ground."""
    import io
    import tempfile

    file = Path(str(what)) if "\n" not in str(what) and len(str(what)) < 400 and not str(what).lstrip().startswith("#") else None
    if file is not None and file.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
        held = Image.open(file).convert("RGBA")
        return held.resize((round(wide), round(held.height * wide / held.width)), Image.LANCZOS) if wide else held
    import typst

    from ..design import engine

    with tempfile.TemporaryDirectory(prefix="stage-") as folder:
        root = Path(folder)
        if file is not None:
            if not file.is_file():
                raise Stop(f"There is no drawing {file}.")
            (root / f"it{file.suffix.lower()}").write_bytes(file.read_bytes())
            body = f'#image("/it{file.suffix.lower()}", width: {round(wide or 400)}pt)'
        else:
            body = str(what)
        (root / "main.typ").write_text("#set page(width: auto, height: auto, margin: 2pt, fill: none)\n" + body, encoding="utf-8")
        try:
            made = engine.steady(lambda: typst.compile(str(root / "main.typ"), root=str(root), font_paths=list(places), ignore_system_fonts=True, format="png", ppi=72 if file is not None or not wide else 144))
        except typst.TypstError as err:
            raise Stop(f"Drawing: Typst cannot draw it: {getattr(err, 'message', '') or err}") from None
    held = Image.open(io.BytesIO(made[0] if isinstance(made, list) else made)).convert("RGBA")
    if held.width * held.height > 30_000_000:
        raise Stop(f"Drawing: it is {held.width} by {held.height} pixels, far larger than the clip. One point is one pixel.")
    return held.resize((round(wide), round(held.height * wide / held.width)), Image.LANCZOS) if wide and file is None else held


class Mark(Drawing):
    """The church's own mark (`logo` in design/design.toml), `high` pixels high, its left end at `at`.
    A church that has none has nothing drawn, and takes no room. `colour` draws it all in one."""

    def __init__(self, at=(80, 230), high: float = 90, colour=None, align: str = "left", **more):
        super().__init__("", at, colour=colour, **more)
        self.high, self.align, self.held = high, align, None

    def ready(self, clip, stage):
        if not clip.logo:
            return
        held = drawn(clip.logo, 600, tuple(clip.held["look"]["places"]))
        held = held.crop(held.getchannel("A").getbbox() or (0, 0, *held.size))
        held = held.resize((max(1, round(held.width * self.high / held.height)), round(self.high)), Image.LANCZOS)
        self.held = tinted(held, self.colour) if self.colour is not None else held

    def room(self):
        return self.held.size if self.held else (0, 0)

    @property
    def width(self) -> int:
        """How wide it is on the stage; 0 for a church with none."""
        return self.room()[0]

    def draw(self, canvas, t, at=None, alpha=1.0):
        if self.held is not None:
            x, y = at or value(self.at, t)
            x += {"left": self.held.width / 2, "center": 0, "right": -self.held.width / 2}[self.align]
            super().draw(canvas, t, (x, y + self.held.height / 2), alpha)


class Sign(Part):
    """Whose clip it is: the church's mark, and its name beside it. A church with no mark has its name alone.
    `at` is the left end (or the middle, with align="center"), on the line the name stands on."""

    def __init__(self, at=(80, 280), size: float = 36, colour="#ffffff", mark=None, wide: float = 800, align: str = "left", weight=700, track: float = 0, upper: bool = False, font: str = "body", **more):
        super().__init__(**more)
        self.at, self.size, self.colour, self.align = at, size, colour, align
        self.mark = Mark(high=size * 1.75, colour=colour if mark is None else mark)
        self.how = dict(size=size, colour=colour, weight=weight, track=track, upper=upper, font=font, wide=wide, rows=1, least=28, cut=True)

    def ready(self, clip, stage):
        self.mark.ready(clip, stage)
        self.mark.clip = clip
        self.gap = self.mark.width + (self.size * 0.55 if self.mark.width else 0)
        self.name = Text(clip.church, **{**self.how, "wide": self.how["wide"] - self.gap})
        self.name.ready(clip, stage)

    def draw(self, canvas, t):
        seen, (x, y) = self.seen(t), value(self.at, t)
        x -= (self.gap + self.name.room()[0]) / 2 if self.align == "center" else 0
        self.mark.draw(canvas, t, (x, y - self.size * 0.36 - self.mark.high / 2), seen)
        self.name.draw(canvas, t, (x + self.gap, y), seen)


# Words that stand ---------------------------------------------------------------------------------------


class Text(Part):
    """A line or two that stand still: a name, a title, a passage. With nothing to say it draws nothing.

    at         where: its left end, its middle or its right end (`align`), on the line it stands on
    wide       the room it has. It is made smaller until it fits, down to `least`, and then goes on
               another row, `rows` at most.
    cut        with cut=True, what has no room at the least size is left off, with … in its place: for a
               small line whose words are whole somewhere else, such as on the closing card
    track      pixels between its letters; upper=True for capitals
    role       "title", "detail" or "small": what the checks take it for
    """

    def __init__(self, text, at=(80, 300), size: float = 40, font: str = "body", colour="#ffffff", weight=400, italic: bool = False, align: str = "left", wide: float = 880, least: float = 0, rows: int = 2,
                 track: float = 0, upper: bool = False, lead: float = 1.1, role: str = "detail", cut: bool = False, **more):
        super().__init__(**more)
        self.cut = cut
        self.text = " ".join(str(text or "").split())
        self.text = self.text.upper() if upper else self.text
        self.at, self.size, self.family, self.colour, self.weight, self.italic, self.align, self.wide, self.least, self.rows, self.track, self.lead, self.role = (
            at, size, font, colour, weight, italic, align, wide, least or min(size, max(26, size * 0.6)), max(1, rows), track, lead, role)
        if align not in ("left", "center", "right"):
            raise Stop(f"Text(align={align!r}): it is \"left\", \"center\" or \"right\".")

    def ready(self, clip, stage):
        self.shown, self.font = [], None
        if not self.text:
            return
        size = self.size
        while True:
            self.font = clip.font(self.family, size, self.weight, self.italic)
            for rows in range(1, self.rows + 1):  # one row while it fits, and even rows when it does not
                if (shown := balanced(self.text.split(), self.font, self.wide, rows, self.track * size / self.size)) is not None:
                    self.shown = shown
                    self.step = self.track * size / self.size
                    return
            if size <= self.least:
                break
            size = max(self.least, size - 2)
        if self.cut:
            words, self.step = self.text.split(), self.track * size / self.size
            while len(words) > 1:
                words.pop()
                if (shown := balanced((" ".join(words).rstrip(" ,;:.\u00b7/-") + "\u2026").split(), self.font, self.wide, self.rows, self.step)) is not None:
                    self.shown = shown
                    return
        raise Stop(f"\u201c{self.text[:80]}\u201d has no room: at its least size, {round(self.least)}, it is wider than {self.rows} row{'s' if self.rows > 1 else ''} of {round(self.wide)} pixels. Give it more (wide=, rows=), or let it be smaller (least=); or, where it is whole somewhere else in the clip, let it be cut (cut=True).")

    def room(self) -> tuple:
        if not self.shown:
            return 0, 0
        return max(self.font.width(row, self.step) for row in self.shown), self.font.size * self.lead * (len(self.shown) - 1) + self.font.size

    def draw(self, canvas, t, at=None, alpha=1.0):
        if not self.shown or (seen := self.seen(t) * alpha) <= 0.004:
            return
        x, y = at or value(self.at, t)
        for n, row in enumerate(self.shown):
            canvas.text(x, y + n * self.font.size * self.lead, row, self.font, value(self.colour, t), seen, self.step, self.align, self.role, by=f"text{id(self)}")


def balanced(words: list[str], font, wide: float, rows: int, track: float = 0) -> list[str] | None:
    """Words in so many rows, as even as can be; None when they do not fit."""
    if rows == 1:
        row = " ".join(words)
        return [row] if font.width(row, track) <= wide else None
    if rows > len(words):
        return None
    low, high, best = max(font.width(w, track) for w in words), wide, None
    if low > wide:
        return None
    for _ in range(12):
        middle, out = (low + high) / 2, [[]]
        for word in words:
            if out[-1] and font.width(" ".join([*out[-1], word]), track) > middle:
                out.append([])
            out[-1].append(word)
        if len(out) <= rows:
            best, high = [" ".join(row) for row in out], middle
        else:
            low = middle
    return best


class Stack(Part):
    """Things under one another, from `at` down: Text, Rule, Mark, Drawing, and a number for more room
    between two of them. What has nothing to show takes no room, so a sermon without a passage or a
    speaker leaves no hole. `foot=True` has `at` be where the last of them ends, and not where the
    first begins. `high` is the most room they have together, as a rule what is clear of the apps'
    buttons: where they need more, the largest of the texts is made smaller, as far as its `least`."""

    def __init__(self, *parts, at=(80, 700), gap: float = 24, align: str = "left", foot: bool = False, high: float | None = None, **more):
        super().__init__(**more)
        self.parts, self.at, self.gap, self.align, self.foot, self.most = parts, at, gap, align, foot, high

    def ready(self, clip, stage):
        y = value(self.at, 0)[1]
        most = self.most or max(120, y - 225 if self.foot else 1500 - y)
        while True:
            self._place(clip, stage)
            texts = [part for part, _ in self.placed if isinstance(part, Text) and part.font.size > part.least + 1]
            if self.high <= most or not texts:
                return
            largest = max(texts, key=lambda part: part.font.size)
            largest.size, largest.track = max(largest.least, largest.font.size * 0.94), largest.track * max(largest.least, largest.font.size * 0.94) / largest.size

    def _place(self, clip, stage):
        y, self.placed, more = 0.0, [], 0.0
        for part in self.parts:
            if isinstance(part, (int, float)):
                more += part
                continue
            if not hasattr(part, "room"):
                raise Stop(f"Stack takes Text, Rule, Mark, Drawing and numbers, and was given {type(part).__name__}.")
            part.clip, part.align = clip, self.align
            part.ready(clip, stage)
            wide, high = part.room()
            if high <= 0:
                continue
            y += (self.gap if self.placed else 0) + (more if self.placed else 0)
            more = 0.0
            stands = part.font.size * 0.74 if isinstance(part, Text) else 0  # letters stand on their line; the rest hangs from its top
            self.placed.append((part, y + stands))
            y += high - (part.font.size * 0.06 if isinstance(part, Text) else 0)
        self.high = y

    def room(self) -> tuple:
        return max((part.room()[0] for part, _ in self.placed), default=0), self.high

    def draw(self, canvas, t, at=None, alpha=1.0):
        if (seen := self.seen(t) * alpha) <= 0.004:
            return
        x, y = at or value(self.at, t)
        y -= self.high if self.foot else 0
        for part, down in self.placed:
            if isinstance(part, Drawing) and not isinstance(part, Mark):
                wide, high = part.room()
                part.draw(canvas, t, (x + {"left": wide / 2, "center": 0, "right": -wide / 2}[self.align], y + down + high / 2), seen)
            else:
                part.draw(canvas, t, (x, y + down), seen)
