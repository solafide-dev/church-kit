# How a clip looks, and how it moves

> "Can we make a short video out of that part, for people who'd never listen to the whole sermon?"

If you only have audio of a sermon, your agent can design a video for it: graphics that move with the preacher's voice, and
captions that light up as the words are spoken. You don't need any design words. Tell your agent what you like:

> Keep it simple. Our colors, big captions, and nothing flashy.

> I like the one with the lights. Make the next one like that.

> The captions are hard to read. Make them larger.

---

The rest of this page is for the agent that designs a clip. People see a clip on their phone for a moment,
between other people's videos, and often with the sound off. Captions on a clip from real video work the same way
([below](#over-a-video)).

[Clips](clips.md) and [Clips in detail](clips-in-detail.md) explain how to pick a part of the sermon, time the words and post the clip. Do those steps in
order. Start the design after the words have their times.

You write one short Python file, `clip.py`. ChurchKit gives you parts to use in it, draws the clip, and tells you about
problems a program can find. **It has no opinion about what a clip should look like.** That comes from
what the preacher says, from the church (`design/language.md`), and from you.

You need `uv sync --extra services`, plus any other extra this computer uses, and ffmpeg. You don't need a
graphics card or a picture.

## In short

```sh
uv run kit design week clip CLIP --from blank      # begin: a file with the church's colours and the words in it
uv run kit design show clip --week CLIP            # draw some of its moments, and hear what is wrong
uv run kit design show clip --week CLIP --at 3-4   # ten moments of that second, side by side: how it moves
uv run kit do clip/CLIP STEP                       # hand it in, with a line or two in answer.md: the whole is drawn, with its sound
```

`CLIP` is a clip's id, or any part of it that no other clip has. Instead of `blank`, you can start from one the church has approved before
(`uv run kit design show clip` lists them), or from one of ChurchKit's starting points
(`plain`, `classic`, `modern`, `magazine`, `side-panel`, `three-fold`). Those are in
`kit/design/starts/NAME/templates/clip.py`. Each one is about a page long and worth reading.

To try out an idea without using a real clip: `uv run kit design sketch NAME --of clip --from blank`, and then
`uv run kit design show clip --sketch NAME`.

## Before you write anything

Read the words slowly, with their times. They're in the job. Then answer each of these in one sentence:

- **What happens?** Someone hands a man a gift, and he gets out his money. You can draw that.
- **Where does it turn?** Something on the screen should change there, not just the words.
- **Where does the preacher pause?** A pause is the strongest moment you have. Make something happen, or
  keep everything still.
- **What are the last words?** People remember what's on the screen at the end.
- **What would you lose without the picture?** If the answer is nothing, it's just wallpaper.
  Words on a plain background would be better.

**One idea that runs through the whole clip** works better than five. Here are some that came straight from the words,
using only light and shapes:

| What the preacher says | What you see |
| --- | --- |
| Someone tries to pay for a gift | A gift box with light shining down on it. Coins appear next to it when the preacher mentions them, and the light goes out. At "come with empty hands" the light comes back, and you see that the ribbon was a cross all along |
| Names read out one after another | A small lamp lights up for each name. After the last one, they all rise together, and the night sky fills with lights |
| Rest, in a voice that slows down | A window. The light in it dims as the voice slows, and each pause moves down it like a shadow |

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

- The picture is **1080 wide and 1920 high**. A position is `(across, down)`, from the top left.
- Every time is **in seconds from the start of the clip**.
- What you add to the stage first is **the furthest back**.
- **To make something move, use a function of time** instead of a number:
  `strength=lambda t: ramp(t, 3, 1.5)`.
- **Work out each frame from its time alone.** ChurchKit draws the clip in pieces, and not in order. So
  don't add anything up from one frame to the next, and give random numbers a fixed seed
  (`numpy.random.default_rng(7)`).

### What `clip` knows

| | |
| --- | --- |
| `clip.at("coins")` | When a word starts. You can use a few words too: `clip.at("empty hands")`. For the second time it's said, add `nth=2` |
| `clip.voice(t)` | How loud the voice is, 0 to 1 |
| `clip.length`, `clip.end` | When the voice ends, and when the clip ends. The closing screen is in between. It lasts `stage.after = 3.2` seconds, unless you change it |
| `clip.words` | Each with `.start`, `.end`, `.text` |
| `clip.phrases` | The words shown at the same time: `.start`, `.end`, and `.words`, the numbers of those words |
| `clip.title`, `clip.passage`, `clip.speaker`, `clip.day`, `clip.series` | The sermon's details, or `""` if it doesn't have one |
| `clip.name` | The clip's own title |
| `clip.church`, `clip.address` | The church's name, and its website |
| `clip.color("accent")` | One of the church's colors, by its name in `design/design.toml`. Add `on="dark"`, or `on=` with the color behind it, to get the church's color for that background |
| `clip.ground("dark")`, `clip.ground("light")` | One of the church's own background colors. One church's `band` is black and another's is off-white, so ask for the kind your design needs |
| `clip.ink("accent", on=ground)` | A color for words. If the church's color would be hard to read there, you get the closest one that works |
| `clip.font("display", 120, "bold")` | A font, for drawing words yourself |
| `clip.card`, `clip.art[0]`, `clip.picture("window.jpg")` | The sermon's card (or `None`), a picture you added for this clip, and a picture in `design/art/` |

### Time

| | |
| --- | --- |
| `ramp(t, 3, 0.5)` | 0 until 3 seconds, then 1 half a second later, with a smooth start and end. With `back=8`, it goes back down at 8 |
| `wave(t, 6)` | Moves slowly back and forth, every 6 seconds |
| `mix(a, b, by)` | A value between two numbers, positions or colors |
| `path(t, (0, (100, 900)), (2, (540, 700)))` | The position of something that moves from place to place |

## The parts

Every part accepts `during=(from, to)` (either one can be `None`), `fade=` in seconds, and
`alpha=`. For everything a part accepts, read its first lines in `kit/stage/parts.py` or `kit/stage/words.py`.

**Backgrounds**

| | |
| --- | --- |
| `Ground(colour, foot=, middle=, at=, size=)` | One color, or a blend into another color at the bottom, or with another color around one spot |
| `Picture(file, start=(0.5, 0.5, 1), end=(0.4, 0.4, 1.3))` | A picture that moves slowly. The three numbers are how far across and down its center is, and how close it is. `wash=("#0a1020", 0.5)` puts a color over it, so people can read the words. `tone=(dark, light)` shows it in two colors, which works for an engraving. `lit=clip.voice` makes the brightest parts glow with the voice. Use that for small bright things on a dark background, like windows at dusk. Don't use it for a wide, soft surface like wool or sky, because parts of it look dull when the voice is silent. During a pause and on the closing screen, the voice is 0. To keep some light there, use `lit=lambda t: 0.35 + 0.65 * clip.voice(t)`. `lit_from=` sets how bright a part has to be before it glows. It's 0.55 unless you change it, and above 0.7 nothing glows fully. With `seen_by=Glow(...)`, you only see the picture where that light reaches. `box=` limits it to one part of the clip |
| `Shade(box, colour, much, soft=)` | A darker area behind words |
| `Footage()` | The video, if the clip has one |

**Light.** Light brightens whatever is behind it. With `voice=0.8`, eight tenths of it follows the voice.
With `travels=600`, it moves outward from its source as the preacher speaks, at that many pixels per second.
`within=arch(...)` keeps it inside a shape.

| | |
| --- | --- |
| `Glow(at=, size=, colour=, strength=)` | Soft and round. Use `size=(700, 80)` for a pool of light on a table |
| `Rays(at=(540, -300), toward=0, spread=30, count=9, reach=1500)` | Rays from one spot, which can be outside the picture. `toward` is in degrees: 0 is down, and 90 is to the right |
| `Lamp(at=, size=7)` | One small, bright light. `at=` can be a function, so it can move |
| `Sky(many=4000, opens=20, bursts=True, clear=[(80, 700, 960, 1300)])` | Thousands of lights that slowly come toward you. With `bursts`, they start from a single point. `clear` makes them faint behind the words |

**Drawings**

| | |
| --- | --- |
| `Stroke(points, width, colour, grows=)` | A line. `arch(left, right, top, foot)` and `circle(x, y, size)` give you points. `grows=lambda t: ramp(t, 2, 3)` makes it draw itself |
| `Rule`, `Progress` | A short line, and a line that fills as the clip plays |
| `Drawing(what, at=, wide=, turn=, closer=)` | Something that's drawn once and then moved: an SVG, a PNG, or a piece of Typst, like a card uses: `Drawing('#circle(radius: 40pt, fill: rgb("#c9a45c"))')` |
| `Sign(at=, size=)` | The church's logo with its name next to it, or just the name |
| `Mark(at=, high=)` | Just the logo. If the church doesn't have one, it doesn't leave a gap |

**Titles and names**

| | |
| --- | --- |
| `Text(text, at=, size=, font=, weight=, italic=, align=, wide=, rows=, least=, track=, upper=)` | A name or a title. If it's too long, it gets smaller, down to `least`, and uses up to `rows` rows. `cut=True` cuts off anything that still doesn't fit. Use that for a small line, if the closing screen shows all of it |
| `Stack(Text(...), Rule(...), 20, Text(...), at=, gap=, foot=)` | Several things, one below the other. **Anything that's missing takes no space**, so a sermon with no speaker doesn't leave a gap. With `foot=True`, `at` is where the last one ends |

**Captions**

| | |
| --- | --- |
| `Words(box=, size=, align=, stand=)` | One phrase at a time. Each word lights up as it's spoken. With `style="built"`, a word only appears once it's spoken. `shade=0.6` puts a soft shadow behind the words, for use over a picture. `size=lambda n: 190 if n == 4 else 130` makes the fifth phrase larger |
| `Page(box=, size=)` | A page of text that moves up one row at a time |

Both choose colors that are easy to read on `on=`. To use your own, set `colour` (already spoken), `now` (being
spoken) and `waiting`. Only use one of these two parts, and only once.

## Drawing for yourself

If no part does what you want, draw it yourself. Put this between the other parts, wherever it belongs from back to front:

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

`canvas` has `rect`, `box`, `disc`, `ring`, `line`, `polygon` and `text`, and each one accepts `alpha=`. Use `paste` for
a picture, and `light` and `spots` for your own light. `picture` is everything drawn so far, which you can change and
give back. If something doesn't change, work it out once, above the function.

## Where things may stand

Facebook and YouTube put their own buttons and text on top of a clip. ChurchKit tells you, and the person who approves the clip, if your words are in the way. Keep words out of:

- **the top 210** and **the bottom 420** pixels, so words go between 210 and 1500 down;
- **the right 100** pixels below the middle, so words stop at 980 across once they're more than 1000 down;
- the 40 pixels along each side, everywhere.

Drawings can go anywhere, and they should. An empty bottom looks unfinished. Only keep the important parts, and anything people have to
read, out of those areas.

**Think about someone who only sees this clip and wants to hear more.** They need the church's name and the sermon's
title to find it. ChurchKit tells you if either one shows for less than a second. The passage and the
preacher's name help too. Most clips show these small the whole time
and large on the closing screen.

## Look at it

`show` saves a sheet with frames from the clip, and each frame at full size. **Open them.** If ChurchKit finds no fault, that only means
people can read it.

**ChurchKit reports three kinds of things:**

| | What | What happens |
| --- | --- | --- |
| **FAULT** | A word that isn't shown while it's spoken, shows up late, or lights up too early. Words that are hard to read against the background, run off the picture, or overlap. A design that depends on earlier frames | You have to fix it before you can hand it in |
| **FOR WHOEVER SAYS YES** | No church name, or no title. Captions smaller than 54 pixels, or names smaller than 28. Words where the apps put their buttons. More than 90 seconds with the closing screen, which Facebook doesn't accept from a program | You may have done it on purpose. The person hears about it when they're asked to approve the clip, and their yes is enough |
| **note** | A line through words, dark areas that fade in visible steps, and similar things | Only you see this |

**Check the rest yourself.** Look at these moments with `--at 0,8.4,33`, or a whole second with `--at 8-9`:

1. **The first frame.** It's all most people will see. Is there something to look at, and
   something to read?
2. **Every turn, and every change from one phrase to the next.** Does anything jump, cross the words, or
   cover a face?
3. **The longest pause.**
4. **The end of the voice, and the second after it.** Are the last words gone before the closing screen
   appears?
5. **The whole sheet at once.** Does it feel like one clip from start to finish? Does it look like this church?
6. **Once more, as a stranger** who doesn't know what you had in mind. What would they say it shows? Simple shapes can turn into something else. A round light over an arc quickly looks like a
   person with a halo.

Then change it and look again. It's rarely right the second time, either.

## Pictures

A clip doesn't need a picture. If you want one:

```sh
uv run kit design picture FILE --for clip/CLIP --is made|found|ours --from "who made it, or where it is from"
```

For a second picture, add `--option 2`. It's `clip.art[1]`. If you found the picture somewhere, you have to give its license (`--licence CC0`).
Many large museums let anyone use their photos of old paintings and engravings. Check the museum's own
page to be sure. The sermon's card is wide and has words on it, so it doesn't fill a
vertical clip well, but you can use part of it in a `box`. Check every picture for figures or symbols the church
doesn't show, even small ones, and for the faces of people who haven't agreed to it.

## How long it takes

A design with light and shapes takes about a third of a second per frame. So does a photo that moves and glows with the voice. For a one-minute clip like that:

| | If 8 frames can be drawn at once | If only one can |
| --- | --- | --- |
| A few frames (`show --at 3-4`) | 10 seconds | 10 seconds |
| A preview (`show`), which also checks the words in the whole clip | under a minute | 3 to 4 minutes |
| The whole clip, including that same check | 2 to 3 minutes | about 15 minutes |

If the computer is busy, this can take a few times longer. So check a small change with `--at`. It only draws those
frames, and only checks that their words are readable and don't overlap. It checks up to twelve frames at a time, and a range like `3-4` is ten. If you ask for more, it draws them but doesn't check them. Use `show` for the whole clip when you think it's right. You save the most time if you make anything that doesn't change just once, in `design()`.

## Handing it in

Write a line or two for the person who approves the clip, about what they'll see and why. Save it as `answer.md` in the step's
folder (`work/clip/CLIP/STEP/`, where the job is), and run `uv run kit do clip/CLIP STEP`. Leave the design where it is. ChurchKit checks the
whole clip once more, the way `show` does, and then draws it. It tells you how long each part will take, and how much is left. If it gets
interrupted, it picks up where it stopped.

To hand in a new version later, change the design and run the same command with `--again`. If your lines aren't true anymore, change those too. (What you handed in is saved next to
the job as `accepted-answer.md`. Copy it to `answer.md`.) To redo the captions' lines, do the same with that step.

Then:

- **You can't hear the clip, and neither can ChurchKit.** Say so, and suggest that someone play it with the sound on before it
  goes out, especially the first few. The church decides whether every clip waits for that, by putting a pause in its
  flow. If the chat can't show video, `uv run kit design moving CLIP` makes a moving picture without sound that people can
  look at.
- When someone approves the clip at a pause in the flow, its design joins the church's collection, and you can start the next clip
  from it. Use `--note` to save what they said about it.

## Designed once, and filled by code

If the church wants every clip to look the same, make one design and have it approved once:

```sh
uv run kit design way clip template
uv run kit design start clip --from side-panel     # or one of the collection
uv run kit design show clip                        # over made-up clips, and the church's own last ones
uv run kit design approve clip --by "the pastor"
```

The design is then `design/templates/clip.py`, and it has to work for every clip: twenty seconds or sixty, long
names, a sermon with no passage or speaker. `show` tests those. So:

- time things with `clip.phrases`, `clip.voice` and `clip.length`, not with a certain word. If you do use a word,
  say what to do when nobody says it: `clip.at("light", otherwise=clip.length / 2)`;
- put names in a `Stack`, with `rows`, `least` and, for small lines, `cut=True`;
- check whether there's a picture before you use one: `if clip.art: ... else: ...`.

If you change the design after it's approved, and the result looks different, ChurchKit doesn't use it. It makes a plain clip
instead, and tells the person who approves it.

## One design for all the clips of a sermon

If you make three clips from one sermon, they should look like they belong together. You can use one design file for all of them:

```sh
uv run kit design week clip SERMON --all --from blank
uv run kit design show clip --week CLIP               # over each of them in turn
```

The file is in the sermon's folder in `work/`. Every clip from that sermon uses it, unless the clip has its own design. So it has to work for all of them, with long phrases and short ones, and with times from `clip.phrases` instead of a certain word. To make one clip
different, give it its own design: `uv run kit design week clip CLIP --from WHAT`. If you change the file, clips that are already drawn don't change until you redo their step with `--again`.

## Over a video

A clip from the sermon's own video has the same captions, names and closing screen. If your design has to work for
both kinds, check which one it is:

```python
    if clip.video:
        stage.add(Footage(), Shade((0, 1000, W, 1400), clip.ground("dark"), 0.8))
    else:
        stage.add(Ground(clip.ground("dark")))
```

`Footage()` is the video. After the voice ends, its last frame stays on the screen, darker, behind the closing screen.

**Put everything below the preacher's face: the captions, the church's name and any shading.** In a close-up, the face is between about 150 and 650 from the top. That's where a design for audio puts the
church's name, and shading behind the name would darken the preacher's eyes. The front of the pulpit, from about 1200 down, is a good place for words. ChurchKit knows where the face is and tells you if words cover
it. You have to check the shading yourself.

**Look at the design on the real video before you draw the whole clip.** Once you've pointed out the preacher (`who-is-preaching`), `uv run kit design show clip --week CLIP --at 0,3,8` shows the design on the clip's
own video, cropped the way it will be. The first time, ChurchKit has to crop the video, which takes about as long as the clip itself. It uses that again when it draws the whole clip.

A clip from video has the same number of frames per second as the recording, if that's 24, 25 or 30 (`clip.fps`). If you use times in your drawing, it doesn't matter. `plain` and the other starting
points work for both kinds. If the church's design has a part for video, ChurchKit uses it for the captions. Otherwise, it uses its own plain
one.

## When something is wrong

| Message | What it means |
| --- | --- |
| `line 34: ...` | There's a mistake in your file, on that line |
| "“mercy” is not said in this clip" | `clip.at` can't find that word the way you wrote it. The message lists the words in the clip |
| "it was still at work on one moment after more than a minute" | There's a loop that never ends, or something slow inside the function that should be above it |
| "a moment that is drawn twice comes out different" | Something adds up from one frame to the next, or uses random numbers without a fixed seed |
| "this machine is too busy just now: it gave ffmpeg ... no more threads" | Nothing is wrong with your design. ChurchKit automatically draws fewer pieces at once when this happens. If even one is too many, try again later, or write `at_once = 1` under `[work]` in `church.toml` |
| "... over the preacher's face" | Words or a name cover the face at those times. Move them down. This is a warning, so you can still hand in the clip |
| "one moment takes 2.4 seconds" | The whole clip will be slow. Make anything that doesn't change just once: use a `Drawing`, or prepare the picture above the function |
| "words begin in a silence" | The captions' timing is wrong. Fix that before you work on the design |
| "has no room" | Give the text more room (`wide`, `rows`), or let it get smaller (`least`) |
