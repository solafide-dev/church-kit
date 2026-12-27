"""A clip begun from nothing: the church's colours, fonts and mark at hand, and the words on a
plain ground so that there is something to see. What it looks like and how it moves is yours.

See some moments of it, with everything a program can find wrong:
    uv run kit design show clip --week CLIP            (or --sketch NAME)
    uv run kit design show clip --week CLIP --at 3-4   how it moves: ten moments of one second

docs/clips-look.md has every part, and how to draw for yourself."""

from kit.stage import *


def design(clip, stage):
    ground = clip.ground("dark")  # or "light". The church's colours: bg, surface, text, muted, line, accent, band, band-text ...
    words = clip.ink("band-text", on=ground)  # a colour for words, so that it can be read on what is behind it

    stage.add(Ground(ground))
    # Behind the words, the furthest back first: Picture, Glow, Rays, Lamp, Sky, Stroke, Drawing, or @stage.paint.
    # clip.voice(t) is how loud the voice is, 0 to 1. clip.at("mercy") is when a word is said.

    stage.add(Words(box=(80, 560, 960, 1300), on=ground, colour=words))

    before = (None, clip.length + 0.4)
    stage.add(Sign(at=(80, 284), colour=words, during=before))  # the church's mark and its name
    stage.add(Text(" \u00b7 ".join(filter(None, (clip.title, clip.passage))), at=(80, 1440), size=36, rows=1, least=28, cut=True, wide=860, colour=words, during=before))

    # After the voice: a closing card. clip.length is when it has ended, and stage.after how long the clip goes on (3.2).
    stage.add(Stack(Text(clip.title, font="display", weight=700, size=130, least=60, rows=4, colour=words, role="title"), Text(clip.passage, size=50, colour=words), Text(clip.speaker, size=40, colour=words),
                    Text(clip.address, size=38, colour=words), at=(80, 1300), foot=True, during=(clip.length + 0.6, None)))
