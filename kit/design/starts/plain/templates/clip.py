"""Plain: the words large on one colour of the church's, and light that follows the voice. This
is also what the kit draws when a church's own clip cannot be used, and it takes anything: a
clip from sound or from video, long or short, with or without a passage and a speaker."""

from kit.stage import *


def design(clip, stage):
    band, words = clip.color("band"), clip.ink("band-text", on=clip.color("band"))
    accent, quiet = clip.ink("accent", on=band), clip.ink("band-muted", on=band)
    small = dict(size=34, wide=800, rows=1, least=28, cut=True)

    if clip.video:  # the words go low, on the picture; who it is from at the top
        quiet = words
        stage.add(Footage())
        stage.add(Shade((0, 1000, W, 1400), band, 0.78, soft=260), Shade((0, 200, W, 330), band, 0.74, soft=150, during=(None, clip.length)))
        stage.add(Words(box=(80, 960, 960, 1330), stand="foot", size=112, on=band, colour=words, now=accent, shade=0.6, shade_colour=band))
    else:
        stage.add(Ground(band, middle=mix(band, words, 0.07), at=(300, 760), size=1000))
        stage.add(Glow(at=(240, 420), size=(760, 560), colour=accent, strength=0.20, voice=0.75))
        stage.add(Words(box=(80, 480, 960, 1240), size=138, on=band, colour=words, now=accent))

    now = dict(during=(None, clip.length + 0.4))
    stage.add(Stack(Mark(high=64), Text(clip.church, colour=words, weight=600, **small), at=(80, 224), gap=18, **now))
    stage.add(Progress(at=(80, 1370), wide=860, colour=accent, behind=mix(band, words, 0.25), during=(None, clip.length + 0.3)))
    stage.add(Text(" \u00b7 ".join(filter(None, (clip.title, clip.passage))), at=(80, 1424), colour=words, size=34, wide=860, rows=1, least=28, cut=True, **now))
    stage.add(Text(clip.speaker, at=(80, 1470), colour=quiet, size=32, wide=860, rows=1, least=28, cut=True, **now))

    stage.add(Stack(
        Text(clip.title, font="display", weight=700, size=132, least=60, rows=4, wide=860, colour=words, lead=1.04, role="title"),
        Rule(wide=120, high=6, colour=accent), 10,
        Text(clip.passage, size=52, least=34, rows=2, wide=860, colour=words),
        Text(clip.speaker, size=40, least=30, rows=2, wide=860, colour=quiet),
        30,
        Text(clip.church, size=40, least=30, weight=600, wide=860, colour=words),
        Text(clip.address, size=36, least=28, wide=860, colour=quiet),
        at=(80, 1320), foot=True, gap=30, during=(clip.length + 0.6, None), fade=0.6))
