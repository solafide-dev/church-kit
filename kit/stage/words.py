"""The words of the clip, as they are said: a phrase at a time (Words), or a page that moves up
(Page). Each word waits, is lit as it is said, and then has been said."""

from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFilter

from .canvas import H, W
from .clip import Phrase, Stop, rgb
from .parts import Part, ease, mix, ramp, value

COMES = 0.10  # seconds before its first word that a phrase is there
LIT, SAID = 0.10, 0.35  # how long a word takes to light, and to be one that was said
AFTER = 0.05  # how long after its end a word begins to be one that was said


@dataclass
class Shown:
    """What is seen at one time: rows of words, at one size."""

    rows: list
    size: float
    start: float
    end: float
    comes: float = 0.0
    goes: float = 0.0


def rows_of(phrase: Phrase, words: list, font, wide: float) -> list | None:
    """The rows of a phrase: as they were given where each fits, and put anew where one does not."""
    long = lambda row: font.width(" ".join(words[n].text for n in row))
    if all(long(row) <= wide for row in phrase.lines):
        return [list(row) for row in phrase.lines]
    out: list = [[]]
    for n in phrase.words:
        if long([n]) > wide:
            return None
        if out[-1] and long([*out[-1], n]) > wide:
            out.append([])
        out[-1].append(n)
    if len(out) > 1 and len(out[-1]) == 1 and len(out[-2]) > 2 and long([out[-2][-1], *out[-1]]) <= wide:  # no word alone on the last row
        out[-1].insert(0, out[-2].pop())
    return out


class _Said(Part):
    def __init__(self, box, size, least, font, weight, italic, align, colour, now, waiting, lead, on, **more):
        super().__init__(**more)
        self.box, self.size, self.least, self.family, self.weight, self.italic, self.align, self.lead, self.on = box, size, least, font, weight, italic, align, lead, on
        self.colour, self.now, self.waiting = colour, now, waiting
        if align not in ("left", "center"):
            raise Stop(f"{type(self).__name__}(align={align!r}): it is \"left\" or \"center\".")
        if box[2] - box[0] < 200 or box[3] - box[1] < 100:
            raise Stop(f"{type(self).__name__}(box={box}): a box is (left, top, right, foot), and this one has no room for words.")

    def ready(self, clip, stage):
        self.words = clip.words
        if self.on is None and stage.ground is None and None in (self.colour, self.now, self.waiting):
            raise Stop(f"{type(self).__name__}: say what colour is behind the words, on=clip.color(\"band\"), so that theirs can be read on it; or put a Ground on the stage before it.")
        ground = rgb(self.on if self.on is not None and not callable(self.on) else stage.ground or (0, 0, 0))
        whose = {n: k for k, phrase in enumerate(clip.phrases) for n in phrase.words}
        self.colours = []  # of each word: said, now, waiting
        for n in range(len(self.words)):
            on = rgb(self.on(whose[n])) if callable(self.on) else ground
            said, now, waits = (given(whose[n]) if callable(given) else given for given in (self.colour, self.now, self.waiting))
            said = rgb(said) if said is not None else clip.ink("text", on)
            self.colours.append((said, rgb(now) if now is not None else clip.ink("accent", on), rgb(waits) if waits is not None else rgb(mix(said, on, 0.45))))
        self.wide = self.box[2] - self.box[0]

    def font_at(self, size):
        return self.clip.font(self.family, size, self.weight, self.italic)

    def look(self, n: int, t: float) -> tuple:
        """The colour of a word at a time, and whether it is lit."""
        word = self.words[n]
        on, past = ramp(t, word.start - 0.05, LIT), ramp(t, word.end + AFTER, SAID)
        said, now, waits = self.colours[n]
        return mix(mix(waits, now, on), said, past * on), on > 0.5

    def row(self, canvas, t, row, font, y, alpha, by, rise=None):
        gap = font.width(" ")
        wide = [font.width(self.words[n].text) for n in row]
        x = self.box[0] if self.align == "left" else (self.box[0] + self.box[2]) / 2 - (sum(wide) + gap * (len(row) - 1)) / 2
        for n, w in zip(row, wide):
            colour, lit = self.look(n, t)
            here, up = (alpha, 0) if rise is None else rise(n, alpha)
            canvas.text(x, y + up, self.words[n].text, font, colour, here, role="words", word=n, lit=lit, by=by)
            x += w + gap


class Words(_Said):
    """The words, a phrase at a time.

    box         (left, top, right, foot): where they may stand
    stand       which part of the box they stand in: "top", "middle" or "foot"
    size        how large, at most. A phrase that has no room is made smaller, down to `least`, and one
                that is longer still is shown in two parts. A function of the phrase's number sets some
                larger: size=lambda n: 190 if n == 4 else 130
    style       "whole": the phrase is there, and its words light as they are said;
                "built": each word comes as it is said
    colour, now, waiting   of the words that were said, the one being said, and those still to come.
                Left out, they are the church's, as they can be read on `on`, or on the stage's ground.
                Each of the four may be a function of the phrase's number, for a ground that changes
    shade       0 to 1: a soft shadow behind the letters, for words on a picture
    """

    def __init__(self, box=(80, 700, 940, 1330), stand: str = "middle", size=130, least: float = 60, font: str = "display", weight=700, italic: bool = False, align: str = "left", colour=None, now=None,
                 waiting=None, lead: float = 1.04, on=None, style: str = "whole", shade: float = 0.0, shade_colour=(0, 0, 0), upper: bool = False, **more):
        super().__init__(box, size, least, font, weight, italic, align, colour, now, waiting, lead, on, **more)
        self.stand, self.style, self.shade, self.shade_colour, self.upper = stand, style, shade, shade_colour, upper
        if style not in ("whole", "built"):
            raise Stop(f"Words(style={style!r}): it is \"whole\" or \"built\".")
        if stand not in ("top", "middle", "foot"):
            raise Stop(f"Words(stand={stand!r}): it is \"top\", \"middle\" or \"foot\".")

    def ready(self, clip, stage):
        super().ready(clip, stage)
        if self.upper:
            from .clip import Word

            self.words = [Word(w.start, w.end, w.text.upper()) for w in self.words]
        high = self.box[3] - self.box[1]
        self.shown: list[Shown] = []
        for n, phrase in enumerate(clip.phrases):
            wanted = float(self.size(n) if callable(self.size) else self.size)
            for size in [*range(round(wanted), round(self.least), -4), round(self.least)]:
                rows = rows_of(phrase, self.words, self.font_at(size), self.wide)
                if rows is not None and (len(rows) - 1) * size * self.lead + size * 1.05 <= high and (len(rows) == len(phrase.lines) or size <= wanted * 0.72 or size == round(self.least)):
                    break
            else:
                if rows is None:
                    worst = max((self.words[k].text for k in phrase.words), key=len)
                    raise Stop(f"Words: \u201c{worst}\u201d is wider than its box ({round(self.wide)} pixels) at the least size, {round(self.least)}. Give the box more room.")
            most = max(1, int((high - size * 1.05) // (size * self.lead)) + 1)
            for k in range(0, len(rows), most):
                part = rows[k:k + most]
                self.shown.append(Shown(part, size, self.words[part[0][0]].start, self.words[part[-1][-1]].end))
        for n, here in enumerate(self.shown):
            before = self.shown[n - 1].end if n else 0.0
            here.comes = max(before + 0.02, here.start - COMES - 0.04) if n else -1.0
            here.comes = min(here.comes, here.start - 0.03) if n else -1.0
        for here, after in zip(self.shown, self.shown[1:]):
            here.goes = after.comes
        if self.shown:
            self.shown[-1].goes = clip.length + 0.45
        self._shades: dict = {}

    def _top(self, here: Shown) -> float:
        """Where the first row stands."""
        tall = (len(here.rows) - 1) * here.size * self.lead
        letters = here.size * 0.72
        return {"top": self.box[1] + letters, "middle": (self.box[1] + self.box[3]) / 2 - (tall + letters) / 2 + letters, "foot": self.box[3] - here.size * 0.22 - tall}[self.stand]

    def at(self, t: float) -> int | None:
        """Which phrase is seen."""
        return next((n for n in range(len(self.shown) - 1, -1, -1) if t >= self.shown[n].comes), None)

    def draw(self, canvas, t):
        n, seen = self.at(t), self.seen(t)
        if n is None or seen <= 0.004:
            return
        here = self.shown[n]
        last = n == len(self.shown) - 1
        alpha = seen * (ease((t - here.comes) / 0.10) if n else 1.0) * (1 - ease((t - here.goes + (0.30 if last else 0.07)) / (0.30 if last else 0.07)))
        if alpha <= 0.004:
            return
        font, top = self.font_at(here.size), self._top(here)
        if self.shade and not canvas.dry:
            self._shaded(canvas, t, n, here, font, top, alpha)
        rise = None
        if self.style == "built" and n:
            rise = lambda k, a: (a * (on := ease((t - self.words[k].start + 0.07) / 0.16)), (1 - on) * here.size * 0.12)
        elif self.style == "built":  # the first phrase is faintly there from the start: something to read at once
            rise = lambda k, a: (a * max(0.55, ease((t - self.words[k].start + 0.07) / 0.16)), 0)
        for k, row in enumerate(here.rows):
            self.row(canvas, t, row, font, top + k * here.size * self.lead, alpha, f"phrase{n}", rise)

    def _shaded(self, canvas, t, n, here, font, top, alpha):
        said = len([1 for row in here.rows for k in row if t >= self.words[k].start - 0.07]) if self.style == "built" and n else -1
        if (n, said) not in self._shades:
            small = Image.new("L", (W // 4, H // 4))
            pen, face, gap = ImageDraw.Draw(small), font.at(font.size / 4).face, font.width(" ")
            for k, row in enumerate(here.rows):
                wide = [font.width(self.words[w].text) for w in row]
                x = self.box[0] if self.align == "left" else (self.box[0] + self.box[2]) / 2 - (sum(wide) + gap * (len(row) - 1)) / 2
                for w, space in zip(row, wide):
                    if said < 0 or t >= self.words[w].start - 0.07:
                        pen.text((x / 4, (top + k * here.size * self.lead) / 4), self.words[w].text, font=face, fill=255, anchor="ls", stroke_width=2)
                    x += space + gap
            self._shades = {(n, said): small.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)}  # the last one alone is kept
        canvas.paste(Image.new("RGB", (W, H), rgb(self.shade_colour)), alpha=alpha * min(1.0, float(value(self.shade, t))), through=self._shades[(n, said)])


class Page(_Said):
    """The words as a page that moves up a row as each new row begins, the row that is said at the top
    of `box` and the next ones waiting under it."""

    def __init__(self, box=(80, 1000, 940, 1440), size: float = 110, least: float = 56, font: str = "display", weight=700, italic: bool = False, align: str = "center", colour=None, now=None, waiting=None,
                 lead: float = 1.12, on=None, **more):
        super().__init__(box, size, least, font, weight, italic, align, colour, now, waiting, lead, on, **more)

    def ready(self, clip, stage):
        super().ready(clip, stage)
        for size in [*range(round(self.size), round(self.least), -3), round(self.least)]:
            found = [rows_of(phrase, self.words, self.font_at(size), self.wide) for phrase in clip.phrases]
            if None not in found and (size <= self.size * 0.8 or sum(map(len, found)) == sum(len(p.lines) for p in clip.phrases)):
                break
        if None in found:
            raise Stop(f"Page: a word is wider than its box ({round(self.wide)} pixels) at the least size, {round(self.least)}. Give the box more room.")
        self.rows, self.high = [row for held in found for row in held], size
        self.step = size * self.lead
        self.ahead = max(1, int((self.box[3] - self.box[1] - size) // self.step))  # rows that wait under the one that is said

    def draw(self, canvas, t):
        seen = self.seen(t) * (1 - ramp(t, self.clip.length + 0.15, 0.30))
        if seen <= 0.004 or not self.rows:
            return
        moves = self.rows[1:-1] if len(self.rows) > 2 else []  # the last two are seen together
        up = sum(ramp(t, self.words[row[0]].start - 0.10, 0.32) for row in moves)
        font = self.font_at(self.high)
        for n, row in enumerate(self.rows):
            away = n - up
            alpha = seen * min(1, max(0, (away + 0.78) / 0.42)) * min(1, max(0, (self.ahead + 0.4 - away) / 0.4))
            if alpha > 0.004:
                self.row(canvas, t, row, font, self.box[1] + self.high * 0.76 + away * self.step, alpha, "page")
