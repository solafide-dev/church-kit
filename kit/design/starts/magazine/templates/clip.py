"""Magazine: a picture edge to edge that is drawn slowly nearer, and the words under it in a quiet
serif on the paper's white. The picture is one that was brought in for the clip; or the sermon's card;
and where there is neither, soft lights out of focus in the church's colours."""

import numpy as np

from kit.stage import *

EDGE = 930  # where the paper begins


def design(clip, stage):
    paper, accent, band = clip.ground("light"), clip.color("accent"), clip.ground("dark")
    ink = clip.ink("text", on=paper)
    quiet = clip.ink("muted", on=paper)

    if clip.video:
        stage.add(Footage(colour=paper, closing=0.0))
    elif clip.art or clip.card:
        stage.add(Ground(band))
        stage.add(Picture(clip.art[0] if clip.art else clip.card, start=(0.5, 0.45, 1.0), end=(0.56, 0.42, 1.22), box=(0, 0, W, EDGE + 40)))
    else:
        stage.add(Ground(band, foot=mix(band, "#000000", 0.35)))
        out_of_focus(clip, stage, [accent, clip.color("accent-soft"), mix(band, "#ffffff", 0.35)])

    edge = 1010 if clip.video else EDGE
    comes = lambda t: ramp(t, clip.length + 0.55, 0.9)  # the paper comes up for the closing card
    top = lambda t: mix(edge, 620, comes(t))

    @stage.paint
    def the_paper(canvas, t):
        canvas.rect(0, top(t), W, H, paper)
        canvas.rect(80, top(t), 80 + 150, top(t) + 12, accent)
        if not clip.video:
            canvas.rect(80, 224, 80 + label.room()[0] + 48, 296, band)  # the church's name, on the picture

    if clip.video:  # on the paper: a face may be where the picture's label would lie
        stage.add(Text(clip.church, at=(80, 1392), size=32, weight=700, wide=860, rows=1, least=28, cut=True, upper=True, track=3, colour=ink, during=(None, clip.length + 0.35)))
    else:
        label = stage.add(Text(clip.church, at=(104, 272), size=34, weight=700, wide=760, rows=1, least=28, cut=True, upper=True, track=3, colour=clip.ink("band-text", on=band)))
    stage.add(Words(box=(80, edge + 40, 960, 1340 if clip.video else 1370), size=118 if clip.video else 136, least=64, weight=400, on=paper, colour=ink, now=clip.ink("accent", on=paper), stand="middle"))
    before = dict(during=(None, clip.length + 0.35))
    stage.add(Text(clip.title, at=(80, 1442 if clip.video else 1432), size=40, font="display", italic=True, wide=860, rows=1, least=28, cut=True, colour=ink, **before))
    stage.add(Text(" \u00b7 ".join(filter(None, (clip.passage, clip.speaker))), at=(80, 1486 if clip.video else 1480), size=32, wide=860, rows=1, least=28, cut=True, colour=quiet, **before))

    stage.add(Stack(
        Text(clip.title, font="display", weight=400, size=140, least=62, rows=4, wide=880, colour=ink, lead=1.0, role="title"),
        Text(clip.passage, font="display", size=58, least=36, italic=True, wide=880, colour=clip.ink("accent", on=paper)),
        Text(clip.speaker, size=40, least=30, wide=880, colour=quiet),
        *([Text(clip.church, size=38, weight=700, wide=880, colour=ink)] if clip.video else []),
        Text(clip.address, size=38, weight=700, wide=880, colour=ink),
        at=(80, 710), gap=30, during=(clip.length + 1.1, None), fade=0.5))


def out_of_focus(clip, stage, colours):
    """Large soft discs that drift, and shine a little with the voice."""
    chance = np.random.default_rng(11)
    many = 26
    x, y, size, slow, which = chance.uniform(-60, W + 60, many), chance.uniform(40, EDGE, many), chance.uniform(40, 150, many), chance.uniform(6, 16, many), chance.integers(0, len(colours), many)

    @stage.paint
    def lights(canvas, t):
        for n in range(many):
            up = (y[n] - slow[n] * t) % (EDGE + 300) - 100
            shine = (0.10 + 0.16 * clip.voice(t - 0.03 * n)) * ramp(up, -80, 200)
            canvas.disc(round(x[n] + 26 * np.sin(t / 5 + n)), round(up), size[n], colours[which[n]], shine)
            canvas.ring(round(x[n] + 26 * np.sin(t / 5 + n)), round(up), size[n], 3, colours[which[n]], shine)
