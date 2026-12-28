# Clips in detail

> "It lit the wrong word. Can that be put right?"

[Clips](clips.md) says what a clip is, how to have some made, and how they go out. This page is for the agent that makes
them, and for whoever wants to know what happens in between: how the words get their times, how the frame keeps to the
preacher, and what to do when something was wrong. How a clip looks has [a page of its own](clips-look.md).

## A clip is a thing of its own

One sermon may have several, so each clip has a record of its own, in `data/clips/`, of the type `clip`. A
flow can work on clips, as it can on services and songs ([Keeping track of anything else](data-types.md)); its steps, its pauses,
its history and what waits for whom are then the same as for a sermon. It is called `clip/` and its id:

```sh
uv run kit clips                  # every clip: where it is in its sermon, and where it was posted
uv run kit clips SERMON           # those of one sermon
uv run kit show clip/latest       # everything one of them has
```

What it keeps: its sermon; the stretch, where it begins and ends; why it was chosen; what could be misheard;
its words with a time for each; who is preaching in it, when it is cut from video; and where it was posted. Its
sound, its video and its cover stay in `work/`, on the machine that made them.

## The tools

| Tool | Who does it | What it does |
| --- | --- | --- |
| `find-clips` | The agent, or a person who names the piece | Begins a clip for each good piece of a sermon. |
| `time-words` | A program | Cuts the piece out of the sound, evens its loudness, and hears it again by itself, so that each word has its own time. |
| `words-in-lines` | The agent | Settles which words were said, and breaks them into what is seen at one time. |
| `make-clip` | The agent, or code | From sound: draws the clip in the church's look ([How a clip looks](clips-look.md)). |
| `who-is-preaching` | The agent, or a person it asks | From video: says who is preaching, from one picture of each shot. |
| `clip-from-video` | A program | From video: cuts it upright around the preacher, with the words over it. |
| `write-clip-posts` | The agent | Writes the title and the few words for each place. |
| `post-clip` | The place's provider | Puts it up as a Reel on Facebook or a Short on YouTube. |
| `post-story` | The place's provider | Puts it up as a story of the church's Facebook Page, beside the Reel or without one. |
| `send` | The place's provider | Takes the finished clip, its cover and its words to a folder, a Drive or a mailbox. |

[The tools](tools.md) has the settings and the set-up of each. Making the words needs the transcriber
(`uv sync --extra transcribe`), and drawing them needs the extra `services`. No graphics card is needed.

**In a flow** they mostly come in this order. For a clip from sound: `find-clips`, `time-words`, `words-in-lines`, `make-clip`. For one from video:
`find-clips`, `time-words`, `words-in-lines`, `who-is-preaching`, `clip-from-video`. After either, `write-clip-posts`, then `post-clip` for each place, `post-story`, or `send`. Whether a pause for a person
stands before those last ones is the church's to say. [Your own flow](your-own-flow.md) says how a flow is written.

**To go on with one clip alone,** name it: `uv run kit go clip/...`. Without a name, `uv run kit go` does whatever is ready on every flow of the church, the sermon's own included.

## Finding the pieces

A flow that begins with `find-clips` is started with the sermon:

```sh
uv run kit start FLOW --sermon latest
```

That writes the agent's job, with the whole transcript in it. The agent hands back at most `how_many` pieces, each one
stretch with nothing left out, with **why** it is good and **what could be misheard** by somebody who did not
hear the sermon. Say what your church looks for, in your own words:

```toml
# config/find-clips.toml
look_for = "Something that would speak to a neighbour who has never been to church. Nothing about our own programs."
how_many = 3
shortest = 20
longest = 60
```

When you know the piece already, name its two times, and nothing is read:

```sh
uv run kit start FLOW --sermon latest --start 7:27 --end 8:02 --title "Empty hands"
```

**A piece that is a clip already is not begun again,** also when it comes back under another name, or after its sermon was cut and every time
in it moved. One piece is the same words, or nearly all of the same stretch; a short piece inside a longer one is a clip of its own when somebody asks for it. A clip that nobody
wants is taken off the flow: `uv run kit leave FLOW clip/...`.

**To move an end:** `uv run kit set clip/... stretch 7:25-8:02`. What was made of it is then made again.

### What the person who says yes is told

At a pause, `uv run kit next` prints what could be misheard, every place where the hearing and the transcript differ, whether he runs
straight on where the clip ends, and whether the sermon itself still waits for its own yes. Give the person the clip itself, with its sound: how it ends, and
whether the words are on time, is heard and not read.

## The words

`time-words` moves the two ends into the breath beside the first and the last word. Then it hears each stretch of
speech between two pauses by itself, since a transcriber otherwise puts a word into the pause before it, and a word that lights
in a silence is the first thing anybody sees.

`words-in-lines` shows the agent what was heard beside what the transcript has. The agent writes the words, a line of text
for each phrase and ` / ` where a line of the screen ends:

```
Imagine a man / who is handed / a priceless gift,
wrapped and ready.
```

The kit puts the times to them. Where the hearing and the transcript agree, it takes those words and no others: a clip is what was
said, and all of it. Where they differ, the agent chooses one of the two, and the person who is asked about the clip is told of each such
place, and which was chosen. A word that both have wrong, a name perhaps, is put right in [the sermon's transcript](fixing-things.md) first.

## From video

The sermon's video has to be on this machine, or on YouTube, from where it is fetched (`uv sync --extra youtube`).

1. `who-is-preaching` finds where one camera gives way to another, and makes one picture of each shot with a number on
   everybody in it. The agent looks, and says which number is preaching. An agent that cannot see pictures sends
   them to a person, who answers with the number.
2. `clip-from-video` keeps to that person. The frame stands still, and goes gently after a preacher who walks.
   `camera = "still"` in `config/clip-from-video.toml` has it never move.

**Watch the picture to its end before anybody says yes to it.** The kit measures what it can, and tells the person who is asked:

- **The face leaves the frame, or is cut through by its edge,** and when. It happens when somebody swings round quickly, or when the frame may not move. Begin or end the piece elsewhere, or let the frame follow.
- **The preacher was not found** for half a second or more, and when. The kit then does not know whether they are in the picture.
- **Words lie over the face,** in a design of your own.

What no program tells you: hands leave an upright picture whenever the arms are spread, and somebody rubs his nose. The first second counts most.

**An upright picture uses a third of a wide one,** and makes it larger. From a camera that is framed on the pulpit
that is good. From one at the back of the room the preacher is small and soft: the kit measures the face, says so to
the person who is asked, and a clip from the sound is then the better one. `closer = 1.5` comes half as close again, in every shot; for one shot alone, `closer` goes in
the answer of `who-is-preaching`. Closer is softer.

**Where the cameras change** is shown to whoever chooses the pieces, in a flow that cuts them from video: which views there are, from when to when to about five seconds, and how large the largest face would come out.
It is something to weigh after the words. The video has to be on this machine for it.

**The picture is not altered.** It is cut and made larger, and has as many pictures a second as the recording, where that is 24, 25 or 30: none is shown twice.

The two programs that find people come from their own projects, once, the first time they are needed:
[YOLOX-tiny](https://github.com/Megvii-BaseDetection/YOLOX) (Apache 2.0) and [YuNet](https://github.com/opencv/opencv_zoo) (MIT; it
was trained on pictures whose own license is for non-commercial use). The kit checks that each is the file it knows. They
run on your machine, and no picture leaves it.

## When only a word was wrong

Put the word right in [the sermon's transcript](fixing-things.md#a-wrong-word-in-the-transcript). The clip's words are then timed and put in lines again, and it is drawn again. It keeps its beginning, its end, its sound and the time of every word that stands; a word that is new gets its time
between its neighbors. To have the piece heard anew all the same: `uv run kit do clip/... STEP --again`, with the step that times the words. Other ends, given with `uv run kit set clip/... stretch`, are always heard anew.

**What is drawn again is another file, and wants a yes of its own.** Where somebody said yes to a file and that very file is to go out, do not draw it again. Give it to the clip, and take the clip through a flow that makes nothing:

```toml
# flows/clip-ready.toml
title = "A clip that is made already"
on = "clip"
expects = ["video", "wording"]

[steps.find]
tool = "find-clips"

[steps.approve]
pause = "Can this clip go out as it is? Please watch it to the end with the sound on, and read the words of the posts. If something isn't right, what should be different?"
after = ["find"]

[steps.facebook]
tool = "post-clip"
with = { place = "facebook" }
after = ["approve"]
```

```sh
uv run kit set clip/... video PATH-OF-THAT-FILE        # and cover, where it has one
uv run kit leave FLOW clip/...                         # the flow that would draw it again
uv run kit join clip-ready clip/...
uv run kit next clip/...                               # the question, about this file; then `kit pass` with what they said
```

**On a machine that does not have the clip's files,** nothing of it is timed, heard or drawn anew by itself: they are on the machine that made them, and `uv run kit next` says so. Go on there, or copy the clip's folder in `work/`. Only
`uv run kit do clip/... STEP --again` makes it anew here, and that asks for a yes again.

## When the sermon changes

A clip keeps the words that were there when it was chosen, and looks at its sermon each time.

- **The recording was cut, and every time moved:** the same words are found again, and the clip moves there when its words
  are timed again.
- **The transcript was put right inside the clip,** or the sermon has another title or passage: what shows it is made again, and a
  yes is asked for again.
- **Other words are there now:** the clip stops, and says so.
- **The sermon was taken down:** nothing more is done with its clips; none is made, posted or sent. A clip that is out already is taken down by hand, in the
  place itself.

`uv run kit clips` and `uv run kit check` say which clips this is true of.
