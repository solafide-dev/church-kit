"""Side panel: lamps in the dark. With each phrase a small lamp is lit down the side, as in the
windows of a village at evening; when the last word is said they rise, and the night over them is full
of stars. There is no picture in it: it is all light that is drawn here."""

import math

from kit.stage import *


def design(clip, stage):
    band = clip.ground("dark")
    night = mix(band, "#000814", 0.72)
    words, gold = clip.ink("band-text", on=night), "#ffd27a"
    over = clip.length  # when the voice has ended
    opens = over + 1.05  # when the night opens: the last words have gone by then
    stage.after = 4.6

    if clip.video:
        stage.add(Footage(colour=night, closing=0.88), Shade((0, 1110, W, H + 300), night, 0.86, soft=250))
        said = Words(box=(190, 1000, 960, 1310), stand="foot", size=112, weight=400, on=night, colour=words, now=gold, shade=0.6, shade_colour=night)
        first, last = 1030, 1290
    else:
        stage.add(Ground(night, foot=mix(band, "#000814", 0.45), middle=mix(band, "#000814", 0.35), at=(200, 900), size=900))
        said = Words(box=(190, 420, 960, 1300), size=140, weight=400, on=mix(night, band, 0.4), colour=words, now=gold)
        first, last = 400, 1300

    many = len(clip.phrases)
    shown = min(many, 6 if clip.video else 12)  # of a long clip, a lamp for every second or third phrase
    lit = [clip.phrases[min(many - 1, n * many // shown)].start for n in range(shown)]
    if not clip.video:
        stage.add(Sky(many=5000, opens=opens, at=(540, 700), bursts=True, speed=0.7, colours=(gold, "#fff2d8", "#a9c6bb"), voice=0.0, strength=lambda t: 1 - 0.45 * ramp(t, opens + 0.8, 0.8),
                      clear=[(60, 880, 960, 1440), (60, 200, 960, 310)]))
        stage.add(Glow(at=(540, 700), size=(700, 620), colour=gold, strength=lambda t: 0.16 * ramp(t, opens, 0.5) * (1 - 0.5 * ramp(t, opens + 0.6, 1.5))))

    for n, when in enumerate(lit):
        home = (108, first + (last - first) * (n / (shown - 1) if shown > 1 else 0.5))
        turn = n / shown * 2 * math.pi
        ring = (540 + 190 * math.cos(turn), 700 + 190 * math.sin(turn))
        begins = over + 0.35 + 0.012 * n

        def at(t, home=home, ring=ring, begins=begins):
            return path(t, (begins, home), (opens - 0.18, ring), (opens + 0.05, (540, 700))) if not clip.video else home

        def strength(t, when=when):
            return ramp(t, when - 0.12, 0.35) * (0.72 + 0.9 * math.exp(-max(0, t - when) / 0.7)) * (1 - ramp(t, (over if clip.video else opens) + 0.05, 0.3))

        stage.add(Lamp(at=at, size=6.5, colour=gold, strength=strength, voice=0.35))
    stage.add(said)

    before = dict(during=(None, over + 0.4))
    stage.add(Sign(at=(80, 1390), size=34, colour=words, **before) if clip.video else Sign(at=(80, 284), colour=words))
    stage.add(Text(clip.title, at=(80, 1440 if clip.video else 1424), size=42, font="display", italic=True, wide=860, rows=1, least=28, cut=True, colour=words, **before))
    stage.add(Text(" \u00b7 ".join(filter(None, (clip.passage, clip.speaker))), at=(80, 1486 if clip.video else 1472), size=32, wide=860, rows=1, least=28, cut=True, colour=clip.ink("band-muted", on=night) if not clip.video else words, **before))

    stage.add(Stack(
        Text(clip.title, font="display", weight=400, size=160, least=60, rows=4, wide=860, colour=words, lead=1.0, role="title"),
        Rule(wide=150, high=4, colour=gold), 6,
        Text(clip.passage, font="display", size=60, least=36, italic=True, wide=860, colour=gold),
        Text(clip.speaker, size=40, least=30, wide=860, colour=words),
        *([Text(clip.church, size=40, least=30, weight=700, wide=860, colour=words)] if clip.video else []), Text(clip.address, size=38, wide=860, colour=words),
        at=(80, 1430), foot=True, gap=28, during=(opens + 0.75, None), fade=0.7))
