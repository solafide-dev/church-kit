"""Modern: tall capitals that fill the clip as they are said, a bar that stands as high as the voice
is loud, and the church's colour that comes over the whole of it at every third phrase."""

from kit.stage import *

EVERY = 3  # which phrases stand on the church's colour


def design(clip, stage):
    band, accent = clip.ground("dark"), clip.color("accent")
    white, dark = clip.ink("band-text", on=band), band
    turned = lambda n: n % EVERY == EVERY - 1 and n < len(clip.phrases) - 1  # never the last
    on_accent = clip.ink("on-accent", on=accent)

    if clip.video:
        stage.add(Footage(), Shade((0, 1110, W, H + 300), band, 0.84, soft=260))
        words = Words(box=(120, 960, 960, 1310), stand="foot", size=170, least=80, upper=True, weight=400, on=band, colour=white, now=accent, shade=0.7, shade_colour=band, lead=0.92)
    else:
        stage.add(Ground(band, foot=mix(band, "#000000", 0.35)))
        words = Words(box=(120, 380, 960, 1330), size=280, least=90, upper=True, weight=400, style="built", lead=0.90, on=lambda n: accent if turned(n) else band,
                      colour=lambda n: on_accent if turned(n) else white, now=lambda n: on_accent if turned(n) else clip.ink("accent", on=band))

        @stage.paint
        def the_other_ground(canvas, t):
            """The church's colour comes in from the left, and goes out to the right."""
            for n, phrase in enumerate(clip.phrases):
                if turned(n):
                    after = clip.phrases[n + 1].start
                    come, go = ramp(t, phrase.start - 0.30, 0.26), ramp(t, after - 0.28, 0.24)
                    if 0 < come and go < 1:
                        canvas.rect(W * go, 0, W * come, H, accent)

    @stage.paint
    def the_bar(canvas, t):
        high = 40 + 260 * clip.voice(t) if clip.video else 60 + 1020 * clip.voice(t)  # on a picture it stays beside the words
        n = words.at(t)
        colour = dark if not clip.video and n is not None and n < len(words.shown) and turned(whose(n)) else accent
        canvas.rect(56, 1330 - high, 78, 1330, colour, 1 - ramp(t, clip.length + 0.1, 0.4))

    def whose(n):  # which phrase of the clip a thing that is shown belongs to
        return next(k for k, p in enumerate(clip.phrases) if words.shown[n].rows[0][0] in p.words)

    stage.add(words)
    below = dict(during=(None, clip.length + 0.4))

    @stage.paint
    def who(canvas, t):
        n = words.at(t)
        colour = on_accent if not clip.video and n is not None and t < clip.length and turned(whose(n)) else white
        for part in names:
            part.colour = colour
            part.draw(canvas, t)

    names = [Text(clip.church, at=(120, 1386 if clip.video else 284), size=36, weight=700, wide=800, rows=1, least=28, cut=True, upper=True, track=2, **below),
             Text("  /  ".join(filter(None, (clip.title, clip.passage))), at=(120, 1434 if clip.video else 1430), size=34, weight=700, wide=800, rows=1, least=28, cut=True, **below),
             Text(clip.speaker, at=(120, 1478), size=32, wide=800, rows=1, least=28, cut=True, **below)]
    for part in names:
        part.ready(clip, stage)
        part.clip = clip

    stage.add(Stack(
        Text(clip.title, font="display", weight=400, size=250, least=96, rows=5, wide=840, colour=white, upper=True, lead=0.92, role="title"),
        Rule(wide=200, high=14, colour=accent), 6,
        Text(clip.passage, size=52, least=34, weight=700, wide=840, colour=white),
        Text(clip.speaker, size=40, least=30, wide=840, colour=white),
        24,
        Text(clip.church, size=40, least=30, weight=700, wide=840, colour=white), Text(clip.address, size=36, wide=840, colour=white),
        at=(120, 1400), foot=True, gap=28, during=(clip.length + 0.65, None), fade=0.4))
