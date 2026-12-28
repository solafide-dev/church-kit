"""What a short upright clip of a sermon is drawn with: the parts a design puts on a stage.

A design is one Python file, clip.py, with one function:

    from kit.stage import *

    def design(clip, stage):
        stage.add(Ground(clip.color("band")))
        stage.add(Words(box=(80, 700, 940, 1300)))

`clip` is what there is to show: the words with their times, the voice, the sermon, the church's
colours, fonts and mark (clip.py). `stage` takes the parts, the furthest back first (parts.py,
words.py), and anything the design draws for itself on the canvas (canvas.py). The picture is
1080 by 1920, and every time is in seconds from where the clip begins.

A design says how a moment looks from its time alone, `t`: a clip is drawn in pieces, some of them
again after a stop, and never surely in order. So nothing is remembered from one moment to the next.

This file and those three have no look. run.py runs a design, always in a program of its own
(worker.py), and checks.py says what a program can find wrong.
"""

from .canvas import FPS, H, W, Canvas
from .clip import Clip, Phrase, Stop, Word
from .parts import (Drawing, Footage, Glow, Ground, Lamp, Light, Mark, Part, Picture, Progress, Rays, Rule, Shade, Sign, Sky, Stack, Stage, Stroke, Text, arch, circle, ease, mix, path,
                    ramp, value, wave)
from .words import Page, Words


def over_video(video, clip: dict, out, say=print, faces=()) -> dict:
    """Put a clip's words, names and closing card on its upright video, in the church's look: over.py. `faces`: where the preacher's stands."""
    from .over import over_video as work

    return work(video, clip, out, say, faces)


__all__ = ["W", "H", "FPS", "Canvas", "Clip", "Phrase", "Word", "Stop", "Part", "Stage", "Ground", "Picture", "Footage", "Shade", "Glow", "Rays", "Light", "Lamp", "Sky", "Drawing", "Mark", "Sign",
           "Stroke", "Rule", "Text", "Stack", "Words", "Page", "Progress", "ramp", "ease", "wave", "mix", "path", "arch", "circle", "value"]
