"""Three-fold: an arched window in the church's colour. Light comes down through it from above and
carries the voice with it, so that a pause is seen as shadow that goes down the window. The words
stand under it, in the middle."""

from kit.stage import *

LEFT, RIGHT, TOP, FOOT = 200, 880, 330, 960


def design(clip, stage):
    band = clip.ground("dark")
    words, quiet = clip.ink("band-text", on=band), clip.ink("band-muted", on=band)
    gold = "#f0c878" if clip.color("accent") == band else clip.ink("accent", on=band)
    window = arch(LEFT, RIGHT, TOP, FOOT)

    if clip.video:
        stage.add(Footage(colour=band, closing=0.9), Shade((0, 990, W, H), band, 0.9, soft=200), Shade((0, 190, W, 310), band, 0.75, soft=120, during=(None, clip.length)))
        stage.add(Words(box=(120, 1000, 960, 1330), size=116, align="center", weight=400, on=band, colour=words, now=gold))
    else:
        stage.add(Ground(band, foot=mix(band, "#000000", 0.42)))
        stage.ground = mix(band, "#000000", 0.2)
        stage.add(Rays(at=(540, TOP - 130), spread=58, count=11, reach=820, soft=0.30, colour=gold, strength=0.95, voice=0.80, travels=520, within=window))
        stage.add(Glow(at=(540, TOP + 40), size=(300, 220), colour="#fff0cc", strength=0.55, voice=0.6, within=window))
        inner = arch(LEFT + 16, RIGHT - 16, TOP + 16, FOOT)
        stage.add(Stroke(window, 6, gold), Stroke(inner, 1.6, gold, alpha=0.7), Stroke([(LEFT - 70, FOOT), (RIGHT + 70, FOOT)], 6, gold))
        for x in (1, 2):  # the bars of the window
            across = LEFT + (RIGHT - LEFT) * x / 3
            stage.add(Stroke([(across, TOP + 60), (across, FOOT)], 5, mix(band, "#000000", 0.35), alpha=0.85))
        stage.add(Stroke([(LEFT + 8, TOP + 330), (RIGHT - 8, TOP + 330)], 5, mix(band, "#000000", 0.35), alpha=0.85))
        stage.add(Words(box=(110, 1000, 970, 1350), size=126, align="center", weight=400, on=stage.ground, colour=words, now=gold))

    before = dict(during=(None, clip.length + 0.4), align="center")
    stage.add(Text(clip.church, at=(540, 276), size=34, wide=820, rows=1, least=28, cut=True, upper=True, track=6, colour=words, **before))
    stage.add(Text(clip.title, at=(540, 1424), size=42, wide=860, rows=1, least=28, cut=True, italic=True, colour=words, **before))
    stage.add(Text(" \u00b7 ".join(filter(None, (clip.passage, clip.speaker))), at=(540, 1474), size=34, wide=860, rows=1, least=28, cut=True, colour=quiet if not clip.video else words, **before))

    stage.add(Stack(
        Text(clip.title, font="display", weight=400, size=96, least=40, rows=4, wide=860, colour=words, lead=1.0, role="title"),
        Text(clip.passage, size=54, least=30, italic=True, wide=860, rows=2, colour=gold),
        Text(clip.speaker, size=38, least=28, wide=860, rows=2, colour=quiet if not clip.video else words),
        Text(clip.address, size=34, wide=860, colour=words),
        at=(540, 1010), gap=22, align="center", during=(clip.length + 0.7, None), fade=0.7))
    stage.add(Text(clip.church, at=(540, 276), size=34, wide=820, rows=1, least=28, cut=True, upper=True, track=6, colour=words, during=(clip.length + 0.4, None), align="center"))
