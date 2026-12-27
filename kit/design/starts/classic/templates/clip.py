"""Classic: a page of a book. A branch grows over the words while they are said and puts out a leaf
with every phrase; the words are ink on paper, and the page moves up as it is read. Nothing in it
is a picture: it is all drawn here."""

import math

from kit.stage import *


def design(clip, stage):
    paper, ink, accent = clip.color("bg"), clip.ink("text", on=clip.color("bg")), clip.ink("accent", on=clip.color("bg"))
    quiet, line = clip.ink("muted", on=paper), clip.color("line")

    if clip.video:
        stage.add(Footage(colour=paper, closing=0.93))
        stage.add(Shade((0, 1010, W, H), paper, 0.96, soft=120))
        stage.add(Page(box=(110, 1040, 950, 1380), size=100, weight=400, on=paper, colour=ink, now=accent))
        stage.add(Shade((0, 180, W, 330), paper, 0.92, soft=90, during=(None, clip.length)))
    else:
        stage.add(Ground(paper, middle=mix(paper, "#ffffff", 0.55), at=(540, 760), size=900))
        stage.ground = paper
        stage.add(Stroke([(44, 44), (W - 44, 44), (W - 44, H - 44), (44, H - 44), (44, 44)], 4, ink), Stroke([(60, 60), (W - 60, 60), (W - 60, H - 60), (60, H - 60), (60, 60)], 1.5, line))
        stage.add(branch(clip, ink, accent))
        stage.add(Page(box=(110, 1030, 950, 1390), size=112, weight=400, on=paper, colour=ink, now=accent))

    before = dict(during=(None, clip.length + 0.4), align="center")
    stage.add(Text(clip.church, at=(540, 272), size=34, wide=820, rows=1, least=28, cut=True, upper=True, track=6, colour=quiet if not clip.video else ink, **before))
    for n, said in enumerate((clip.title, " \u00b7 ".join(filter(None, (clip.passage, clip.speaker))))):
        stage.add(Text(said, at=(540, 1434 + 46 * n), size=38, wide=840, rows=1, least=28, cut=True, italic=True, colour=quiet if not clip.video else ink, **before))

    stage.add(Stack(
        Text(clip.title, font="display", weight=400, size=124, least=60, rows=4, wide=840, colour=ink, lead=1.02, role="title"),
        Rule(wide=150, high=3, colour=accent),
        Text(clip.passage, size=60, least=38, italic=True, wide=840, colour=ink),
        Text(clip.speaker, size=44, least=32, wide=840, colour=quiet),
        20,
        Text(clip.church, size=36, least=28, upper=True, track=5, wide=840, colour=ink), Text(clip.address, size=36, wide=840, colour=quiet),
        at=(540, 1500), foot=True, gap=26, align="center", during=(clip.length + 0.7, None), fade=0.8))


def branch(clip, ink, accent):
    """A stem that is whole when the voice ends, with a leaf for each phrase, left and right in turn."""
    foot, tip = (540, 950), (540, 370)
    stem = [(540 + 46 * math.sin(n / 60 * math.pi * 1.6) * (1 - n / 90), foot[1] + (tip[1] - foot[1]) * n / 60) for n in range(61)]
    many = max(6, min(13, len(clip.phrases)))
    starts = [clip.phrases[round(n * (len(clip.phrases) - 1) / (many - 1))].start for n in range(many)] if len(clip.phrases) > 1 else [clip.length * n / many for n in range(many)]

    class Branch(Part):
        def draw(self, canvas, t):
            seen = 1 - ramp(t, clip.length + 0.35, 0.4)
            if seen <= 0:
                return
            grown = min(1.0, 0.14 + 0.86 * max(0, t) / clip.length)
            reach = grown * 60
            rows = [p for n, p in enumerate(stem) if n <= reach]
            canvas.line(rows, 5, ink, seen)
            for n in range(many):
                place = 0.10 + 0.86 * n / (many - 1)  # along the stem
                open_ = ramp(t, max(starts[n], clip.length * max(0.0, (place - 0.14) / 0.86)), 1.1)
                if open_ <= 0.02:
                    continue
                x, y = stem[min(60, round(place * 60))]
                side, long = (1 if n % 2 else -1), (215 - 95 * place) * open_
                lean = math.radians(58 - 20 * place) + 0.035 * math.sin(t * 0.9 + n) + 0.05 * clip.voice(t)
                leaf = []
                for k in range(25):
                    along = k / 12 if k <= 12 else (24 - k) / 12
                    out = math.sin(math.pi * along ** 0.8) * 0.17 * (1 if k <= 12 else -1)
                    leaf.append((x + side * long * (along * math.sin(lean) + out * math.cos(lean)), y - long * (along * math.cos(lean) - out * math.sin(lean))))
                fresh = 1 - ramp(t, starts[n] + 1.0, 1.6)  # new, it has the church's colour
                canvas.polygon(leaf, mix(ink, accent, 0.25 + 0.75 * fresh), seen * 0.92)

    return Branch()
