# How a clip looks, and how it moves

> "Could that part be a short video, for people who never come across the whole sermon?"

A clip is a short upright video of one piece of a sermon. It is seen on a phone, for a moment,
between other people's videos, and often with the sound off. This guide is for the agent that
designs one from the sound of a sermon: a picture that moves with the preacher's voice, and his
words as he says them. The words on a clip from real video are done the same way
([below](#over-a-video)).

How a piece is found, how its words get their times, and how a clip is posted: [Clips](clips.md). It is all
done in that order, and the design comes when the words have their times.

You write one short Python file, `clip.py`. The kit has parts to put in it, draws it, and says what
a program can see is wrong. **It has no opinion on what a clip should look like.** That comes from
the piece, from the church (`design/language.md`), and from you.

It needs `uv sync --extra services`, with any other extra this machine uses, and ffmpeg. It needs no
graphics card and no picture.

## In short

```sh
uv run kit design week clip CLIP --from blank      # begin: a file with the church's colours and the words in it
uv run kit design show clip --week CLIP            # draw some of its moments, and hear what is wrong
uv run kit design show clip --week CLIP --at 3-4   # ten moments of that second, side by side: how it moves
uv run kit do clip/CLIP STEP                       # hand it in, with a line or two in answer.md: the whole is drawn, with its sound
```

`CLIP` is a clip's id, or a part of it that no other has. Instead of `blank`: one of the church's
collection (`uv run kit design show clip`), or one of the kit's starting points
(`plain`, `classic`, `modern`, `magazine`, `side-panel`, `three-fold`). Their files are in
`kit/design/starts/NAME/templates/clip.py`, and are good to read: each is about a page.

To try something for no clip in particular: `uv run kit design sketch NAME --of clip --from blank`, and then
`uv run kit design show clip --sketch NAME`.

## Before you write anything

Read the words slowly, with their times. The job has them. Then answer these in a sentence each:

- **What happens in it?** A man is handed a gift and gets out his money. That can be drawn.
- **Where does it turn?** Something should be seen to change there, and not only the words.
- **Where does he pause?** A pause is the strongest place there is. Let something happen in it, or
  let everything be still.
- **What is the last thing said?** What is on the screen then is what is remembered.
- **What would be lost if the picture were taken away?** If the answer is nothing, it is wallpaper.
  Words on a plain ground are better than that.

**One idea, carried all the way through,** does more than five. Some that began from the words alone,
with nothing but drawn light and shapes:

| The piece | What is seen |
| --- | --- |
| A gift that somebody tries to pay for | A parcel in light from above. Coins are set beside it as he says so, and the light goes. At "come with empty hands" it returns, and the ribbon was a cross all along |
| Names called out one after another | A small lamp is lit for each. When the last has been said they rise together, and the night over them is full of lights |
| Rest, and a voice that slows | A window. The light in it comes down with the voice, and each pause goes down it as a shadow |

## The file

```python
from kit.stage import *


def design(clip, stage):
    ground = clip.ground("dark")
    words = clip.ink("band-text", on=ground)

    stage.add(Ground(ground))
    stage.add(Glow(at=(540, 500), size=600, colour=clip.color("accent"), strength=0.3, voice=0.8))
    stage.add(Words(box=(80, 700, 960, 1300), on=ground, colour=words))
    stage.add(Sign(at=(80, 284), size=38, colour=words))
    stage.add(Text(clip.title, at=(80, 1440), size=38, colour=words))
```

- The picture is **1080 wide and 1920 high**. A place is `(across, down)`, from the top left.
- Every time is **in seconds from where the clip begins**.
- What is put on the stage first is **furthest back**.
- **A number that may change can be a function of the time** instead:
  `strength=lambda t: ramp(t, 3, 1.5)`. Everything moves this way.
- **A moment is worked out from its time alone.** The clip is drawn in pieces, out of their order. So
  nothing is counted up from one moment to the next, and chance has a fixed seed
  (`numpy.random.default_rng(7)`).

### What `clip` knows

| | |
| --- | --- |
| `clip.at("coins")` | When a word begins to be said. A few words too: `clip.at("empty hands")`. The second time it is said: `nth=2` |
| `clip.voice(t)` | How loud the voice is, 0 to 1 |
| `clip.length`, `clip.end` | When the voice has ended, and when the clip has. Between them is the closing card: `stage.after = 3.2` seconds, or what you make it |
| `clip.words` | Each with `.start`, `.end`, `.text` |
| `clip.phrases` | What is seen together: `.start`, `.end`, and `.words`, the numbers of its words |
| `clip.title`, `clip.passage`, `clip.speaker`, `clip.day`, `clip.series` | Of the sermon; `""` for what it has not |
| `clip.name` | The clip's own title |
| `clip.church`, `clip.address` | The church's name, and its website |
| `clip.color("accent")` | A colour of the church's, by its name in `design/design.toml`. `on="dark"`, or `on=` the colour behind it, for the church's colours on that ground |
| `clip.ground("dark")`, `clip.ground("light")` | A ground of the church's own to draw on. One church's `band` is black and another's is bone, so ask for what the design needs |
| `clip.ink("accent", on=ground)` | The same for words: where it cannot be read there, the nearest that can |
| `clip.font("display", 120, "bold")` | A font, for drawing words yourself |
| `clip.card`, `clip.art[0]`, `clip.picture("window.jpg")` | The sermon's card (or `None`), a picture brought in for this clip, and one in `design/art/` |

### Time

| | |
| --- | --- |
| `ramp(t, 3, 0.5)` | 0 until 3 seconds, 1 half a second later, soft at both ends. `back=8`: down again at 8 |
| `wave(t, 6)` | Slowly there and back, every 6 seconds |
| `mix(a, b, by)` | Between two numbers, places or colours |
| `path(t, (0, (100, 900)), (2, (540, 700)))` | Where something is that goes from place to place |

## The parts

Every part takes `during=(from, to)`, either of which may be `None`, `fade=` in seconds, and
`alpha=`. The first lines of each in `kit/stage/parts.py` and `kit/stage/words.py` say all that it takes.

**Behind**

| | |
| --- | --- |
| `Ground(colour, foot=, middle=, at=, size=)` | One colour; or going over into another at the foot; or with another round a place |
| `Picture(file, start=(0.5, 0.5, 1), end=(0.4, 0.4, 1.3))` | A picture that is moved slowly. The three numbers: how far across and down is its middle, and how close. `wash=("#0a1020", 0.5)` lays a colour over it so that words can be read. `tone=(dark, light)` has it in two colours, for an engraving. `lit=clip.voice` has the brightest parts shine with the voice: for small bright things on a dark ground, such as windows at dusk, and not for a wide soft surface such as wool or a sky, which goes dull in patches when the voice is silent. In a pause and on the closing card the voice is 0: `lit=lambda t: 0.35 + 0.65 * clip.voice(t)` keeps some light there. `lit_from=` is how bright a part begins to shine, 0.55 where nothing is said; above 0.7 nothing shines fully. `seen_by=Glow(...)`: seen only as far as that light reaches. `box=` gives it a part of the clip |
| `Shade(box, colour, much, soft=)` | Darker behind words |
| `Footage()` | The video of a clip that has one |

**Light.** It is added to what is behind it. `voice=0.8` has eight tenths of it follow the voice.
`travels=600` has it go outward from its source as the voice is heard, so many pixels a second.
`within=arch(...)` keeps it inside a shape.

| | |
| --- | --- |
| `Glow(at=, size=, colour=, strength=)` | Soft and round, or `size=(700, 80)` for a pool on a table |
| `Rays(at=(540, -300), toward=0, spread=30, count=9, reach=1500)` | In rays from a place, which may be outside the picture. `toward` is in degrees: 0 is down, 90 to the right |
| `Lamp(at=, size=7)` | One small bright light. `at=` may be a function, and so it can travel |
| `Sky(many=4000, opens=20, bursts=True, clear=[(80, 700, 960, 1300)])` | Thousands of lights that come slowly toward one; out of a single point, with `bursts`. `clear`: faint where words stand |

**Drawn**

| | |
| --- | --- |
| `Stroke(points, width, colour, grows=)` | A line. `arch(left, right, top, foot)` and `circle(x, y, size)` give points. `grows=lambda t: ramp(t, 2, 3)` has it draw itself |
| `Rule`, `Progress` | A short line; and one that fills as the clip goes on |
| `Drawing(what, at=, wide=, turn=, closer=)` | Something drawn once and then moved: an SVG, a PNG, or a piece of Typst, as a card is written: `Drawing('#circle(radius: 40pt, fill: rgb("#c9a45c"))')` |
| `Sign(at=, size=)` | Whose clip it is: the church's mark and its name beside it, or its name alone |
| `Mark(at=, high=)` | The mark by itself. A church that has none has no hole there |

**Words that stand**

| | |
| --- | --- |
| `Text(text, at=, size=, font=, weight=, italic=, align=, wide=, rows=, least=, track=, upper=)` | A name, a title. Too long for its room, it is made smaller, down to `least`, and goes over `rows` rows. `cut=True` leaves off what still has no room: for a small line whose words are whole on the closing card |
| `Stack(Text(...), Rule(...), 20, Text(...), at=, gap=, foot=)` | Things under one another. **What is not there takes no room**, so a sermon with no speaker leaves no hole. With `foot=True`, `at` is where the last one ends |

**The words that are said**

| | |
| --- | --- |
| `Words(box=, size=, align=, stand=)` | A phrase at a time, each word lit as it is said. `style="built"`: a word is there only once it is said. `shade=0.6`: a soft shadow behind them, on a picture. `size=lambda n: 190 if n == 4 else 130`: the fifth phrase larger |
| `Page(box=, size=)` | A page that moves up a row at a time |

Both choose colours that can be read on `on=`. Give your own with `colour` (said), `now` (being
said) and `waiting`. Use one of the two, once.

## Drawing for yourself

What the parts do not do, you draw. Put this at its place among the parts:

```python
    falls = clip.at("coins")

    @stage.paint
    def coin(canvas, t):
        if t < falls:
            return
        down = min(1, (t - falls) / 0.4) ** 2          # it falls, faster and faster
        canvas.disc(300, 700 + 500 * down, 50, "#c9a45c")
        canvas.ring(300, 700 + 500 * down, 40, 4, "#8a6a2c")
```

`canvas` has `rect`, `box`, `disc`, `ring`, `line`, `polygon` and `text`, each with `alpha=`; `paste` for
a picture; `light` and `spots` for light of your own; and `picture`, everything so far, to change and
give back. Work out once, above the function, whatever does not change.

## Where things may stand

The apps lay their own buttons and words over a clip. The kit tells you, and whoever says yes, when words stand there:

- **the top 210** and **the bottom 420** pixels: words go from 210 to 1500 down;
- **the right 100**, below the middle: words go to 980 across, below 1000 down;
- 40 from either side, everywhere.

What is drawn may go anywhere, and should: an empty foot looks unfinished. Only what has to be read or
understood keeps clear.

**Think of somebody who sees only this clip, and wants the rest.** The church's name and the sermon's
title lead there, and a clip that has either for less than a second is told of. The passage and the
preacher are worth having too. Most clips have them small all the way through,
and large on the closing card.

## Look at it

`show` saves a sheet of moments, and each of them at its full size. **Open them.** No fault means
only that it can be read.

**What the kit sees for you,** in three kinds:

| | What | And then |
| --- | --- | --- |
| **FAULT** | A word that is not shown while it is said, or comes late. Words that cannot be read on what is behind them, run out of the picture, or lie over each other. A design that remembers | It is not taken until it is mended |
| **FOR WHOEVER SAYS YES** | No church's name on it, or no title. Words set in less than 54 pixels, or names in less than 28. Words where the apps have their buttons. More than 90 seconds with the closing card, which Facebook does not take from a program | You may mean it. The person is told of it at the flow's pause, and their yes is enough |
| **note** | A line through words, dark light that goes down in steps, and the like | For you alone |

**What only you see.** Look at these moments, with `--at 0,8.4,33` or a stretch of them, `--at 8-9`:

1. **The first one.** It is what most people see and no more. Is there something to look at, and
   something to read?
2. **Each turn, and each change from one phrase to the next.** Does anything jump, cross the words, or
   lie over a face?
3. **The longest pause.**
4. **The end of the voice, and the second after it.** Do the last words go before the closing card
   comes?
5. **All of it at once, on the sheet.** Is it one thing from beginning to end? Is it this church's?
6. **Once more as a stranger,** who has not read what it is meant to be. What would they say it shows? Simple shapes join into figures: a round light over an arc is soon a
   person with a halo.

Then change it, and look again. It is seldom right the second time either.

## Pictures

A clip needs none. Where one serves:

```sh
uv run kit design picture FILE --for clip/CLIP --is made|found|ours --from "who made it, or where it is from"
```

A second one is `--option 2`, and is `clip.art[1]`. One that was found needs its licence (`--licence CC0`).
Large museums give photographs of old paintings and engravings away for any use; look on the museum's own
page for the words that say so. The sermon's card is wide and has words on it, so little of it can fill an
upright clip: a part of it may do, in a `box`. Look for a figure or a symbol that the church
does not show, also a small one, and for faces of people who have not agreed.

## How long it takes

A design of light and shapes that is worked out afresh for each moment takes about a third of a second a moment, and a photograph that moves and is lit by the voice about as long. For such a clip of a minute:

| | Where 8 can draw side by side | Where one draws alone |
| --- | --- | --- |
| Some moments (`show --at 3-4`) | 10 seconds | 10 seconds |
| A preview (`show`), which also goes through the whole clip for its words | under a minute | 3 to 4 minutes |
| The whole, with that same look before it | 2 to 3 minutes | about 15 minutes |

On a machine that is busy with other things each may take a few times as long. So look at a change with `--at`, which draws those
moments and looks only at whether their words can be read and lie clear of each other, and at the whole with `show` when you think it is right. What does not change, made once in `design()`, saves the most.

## The whole of it

To hand it in, write a line or two for the person who approves, what is seen and why, into `answer.md` in the step's
folder (`work/clip/CLIP/STEP/`, where the job is), and run `uv run kit do clip/CLIP STEP`. The design itself stays where it is. The kit looks at the
whole clip once more, as `show` does, and then draws it. It says how long each will take before it begins, and how much is left as it goes on. A run
that is stopped goes on where it was.

To hand in another one after that, change the design, and the lines if they are no longer true (what was handed in is kept beside
the job as `accepted-answer.md`: copy it to `answer.md`), and run the same command with `--again`. The words in lines are done again in the same way.

Then:

- **You cannot hear it, and nor can the kit.** Say so, and advise the church to have somebody play it with its sound before it
  goes out, above all the first ones. Whether each clip waits for that is the church's to say: it is a pause in its
  flow. Where the chat shows no video, `uv run kit design moving CLIP` makes a moving picture of it without sound, to
  see it by.
- A person's yes, at a pause in the flow, puts the design in the church's collection, where the next clip may begin
  from it. What they said of it goes there too, with `--note`.

## Designed once, and filled by code

A church that wants every clip in one design has it made and approved once:

```sh
uv run kit design way clip template
uv run kit design start clip --from side-panel     # or one of the collection
uv run kit design show clip                        # over made-up clips, and the church's own last ones
uv run kit design approve clip --by "the pastor"
```

It is then `design/templates/clip.py`, and has to hold whatever comes: twenty seconds and sixty, long
names, a sermon with no passage and no speaker. `show` tries those. So:

- time things by `clip.phrases`, `clip.voice` and `clip.length`, and not by a word. Where you do use one,
  say what holds when it is not said: `clip.at("light", otherwise=clip.length / 2)`;
- put names in a `Stack`, with `rows`, `least` and, for the small lines, `cut=True`;
- ask before you use a picture: `if clip.art: ... else: ...`.

A design that was changed after its yes, and draws differently, is not used: the kit's plain clip is made
in its place, and the person who approves is told.

## One design for all the clips of a sermon

Three clips of one sermon belong together. One design, in one file, serves them all:

```sh
uv run kit design week clip SERMON --all --from blank
uv run kit design show clip --week CLIP               # over each of them in turn
```

The file is in the sermon's folder in `work/`, and every clip of that sermon that has no design of its own is drawn in it. So it has to hold for all of them: long phrases and short ones, and times by `clip.phrases` and not by a word. A clip that is
to differ gets its own: `uv run kit design week clip CLIP --from WHAT`. When you change the file, a clip that is drawn already stays as it is until its step is done with `--again`.

## Over a video

A clip that is cut from the sermon's own video has the same words, names and closing card. A design for
both asks which it is:

```python
    if clip.video:
        stage.add(Footage(), Shade((0, 1000, W, 1400), clip.ground("dark"), 0.8))
    else:
        stage.add(Ground(clip.ground("dark")))
```

`Footage()` is the video. After the voice, its last picture stays, darker, behind the closing card.

**Everything goes below the face: the words, the church's name and any shade.** A preacher who is filmed close has his face between about 150 and 650 from the top, where a design for sound has the
church's name, and a shade that is to help that name be read darkens his eyes. The front of a pulpit, from about 1200 down, is a good ground for words. The kit knows where the face is, and words that lie over it are
told of; whether a shade does is for your eyes.

**Look at it over the real picture before the whole is drawn.** As soon as the preacher is pointed out (`who-is-preaching`), `uv run kit design show clip --week CLIP --at 0,3,8` shows the design over the clip's
own video, in the frame it will have. The first time the picture is cut for it, which takes about as long as the clip lasts; that cut is used again when the whole is drawn.

A clip from video has as many pictures a second as the recording, where that is 24, 25 or 30 (`clip.fps`). Give your drawing times, and it does not matter. `plain` and the other starting
points all have both. The words on a video are then laid on in the church's design where it has a part
for one, and in the kit's plain one otherwise.

## When something is wrong

| What is said | What it is |
| --- | --- |
| `line 34: ...` | A slip in your file, on that line |
| "“mercy” is not said in this clip" | `clip.at` was asked for a word that is not there as it is written; the words it has are listed |
| "it was still at work on one moment after more than a minute" | A loop that never ends, or work that belongs above the function and not in it |
| "a moment that is drawn twice comes out different" | Something is counted up from moment to moment, or left to chance |
| "this machine is too busy just now: it gave ffmpeg ... no more threads" | Nothing is wrong with the design. Fewer pieces are drawn side by side by themselves when this happens; when even one finds no room, do it again later, or write `at_once = 1` under `[work]` in `church.toml` |
| "... over the preacher's face" | Words or a name lie on it at the times that are given. Move them down. It is told and not refused |
| "one moment takes 2.4 seconds" | The whole will be slow. Make once what does not change: a `Drawing`, a picture made ready above the function |
| "words begin in a silence" | The times of the words want putting right, before the design |
| "has no room" | Give the text more (`wide`, `rows`), or let it be smaller (`least`) |
