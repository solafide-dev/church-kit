# Clips in detail

> "The caption is wrong. Can you fix it?"

[Clips](clips.md) explains how to have your agent make clips and post them. This page covers what happens in between: how the captions get their timing, how the
camera follows the preacher, and what to do when something is wrong. For the design, see [How a clip looks](clips-look.md).

**If a caption has a wrong word,** tell your agent which clip and which word. It [fixes the sermon's transcript](#when-only-a-word-was-wrong), and the clip is made again.

---

The rest of this page is for your agent, or for you at a command line.

## A clip is a thing of its own

One sermon can have several clips, so each clip has its own record in `data/clips/`, with the type `clip`. A
flow works on clips the same way it works on services and songs ([Keeping track of anything else](data-types.md)), with its own steps, pauses
and history. To name a clip, write `clip/` and its id:

```sh
churchkit clips                  # every clip: where it is in its sermon, and where it was posted
churchkit clips SERMON           # those of one sermon
churchkit show clip/latest       # everything one of them has
```

The record has the clip's sermon, where the clip starts and ends, why it was chosen, what someone might take the wrong way,
its words with their times, who's preaching (for a clip from video), and where it was posted. The
audio, the video and the cover stay in `work/`, on the computer that made them.

## The tools

| Tool | Who does it | What it does |
| --- | --- | --- |
| `find-clips` | The agent, or a person who already knows which part | Starts a clip for each good part of a sermon. |
| `time-words` | A program | Cuts out the audio, evens out the volume, and listens to it again to find when each word is spoken. |
| `words-in-lines` | The agent | Decides which words were said, and splits them into short lines. |
| `make-clip` | The agent, or code | From audio: makes the clip in your church's look ([How a clip looks](clips-look.md)). |
| `who-is-preaching` | The agent, or a person it asks | From video: looks at one picture of each shot and says who's preaching. |
| `clip-from-video` | A program | From video: crops it to the preacher and adds the captions. |
| `write-clip-posts` | The agent | Writes a title and caption for each place. |
| `post-clip` | The place's provider | Posts it as a Facebook Reel or a YouTube Short. |
| `post-story` | The place's provider | Posts it as a story on your Facebook page, with or without a Reel. |
| `send` | The place's provider | Sends the clip, its cover and its caption to a folder, Google Drive or an email address. |

[The tools](tools.md) lists the settings and setup for each one. The captions need the transcriber
(`churchkit fetch transcribe`), and drawing them needs `churchkit fetch services`. You don't need a graphics card.

**In a flow,** they usually go in this order. For a clip from audio: `find-clips`, `time-words`, `words-in-lines`, `make-clip`. For one from video:
`find-clips`, `time-words`, `words-in-lines`, `who-is-preaching`, `clip-from-video`. After either, `write-clip-posts`, then `post-clip` for each place, `post-story`, or `send`. You decide whether someone has to approve
the clip before it's posted. [Your own flow](your-own-flow.md) explains how to write a flow.

**To work on just one clip,** name it: `churchkit go clip/...`. Without a name, `churchkit go` does everything that's ready in all your flows.

## Finding the pieces

Start a flow that begins with `find-clips` by naming the sermon:

```sh
churchkit start FLOW --sermon latest
```

This writes the agent's job, with the whole transcript in it. The agent picks up to `how_many` parts. Each one is a single
stretch with nothing left out. For each, the agent says **why** it's good and **what someone might take the wrong way** if they didn't
hear the sermon. Describe what you're looking for in your own words:

```toml
# config/find-clips.toml
look_for = "Something that would speak to a neighbor who's never been to church. Nothing about our own programs."
how_many = 3
shortest = 20
longest = 60
```

If you already know which part you want, give its start and end times, and the agent doesn't have to read anything:

```sh
churchkit start FLOW --sermon latest --start 7:27 --end 8:02 --title "Empty hands"
```

**ChurchKit doesn't start the same clip twice,** even if it has a different name, or if the sermon was trimmed later and all the times
changed. Two clips count as the same if they have the same words, or cover nearly the same part. A short clip from inside a longer one can be its own clip if you ask for it. To drop a clip you don't
want, take it off its flow: `churchkit leave FLOW clip/...`.

**To change where it starts or ends,** use `churchkit set clip/... stretch 7:25-8:02`. ChurchKit then makes the clip again.

### What the person who says yes is told

At a pause, `churchkit next` lists what someone might take the wrong way, any words that weren't clear, whether the preacher keeps talking right
after the clip ends, and whether the sermon itself still needs approval. Send the person the clip itself, with sound. They have to hear how it ends and
whether the captions are on time.

## The words

`time-words` moves the start and end to a quiet spot next to the first and last words. Then it listens to the clip one phrase at a time, from pause to pause. Otherwise, a caption could light up during a silence, before the word is
spoken, and people notice that right away.

`words-in-lines` shows the agent what was heard next to what the transcript says. The agent writes the words, with one line of text
for each phrase, and ` / ` where a line on the screen ends:

```
Imagine a man / who is handed / a priceless gift,
wrapped and ready.
```

ChurchKit adds the times. If what was heard matches the transcript, it uses exactly those words. Captions always show what the preacher
said, and all of it. If the two are different, the agent chooses one, and the person who approves the clip is told about each
choice. If both are wrong, like with a name, fix [the sermon's transcript](fixing-things.md) first.

## From video

The sermon's video has to be on this computer or on YouTube. ChurchKit downloads it from there (`churchkit fetch youtube`).

1. `who-is-preaching` finds each camera change, and makes one picture of each shot with a number on
   everyone in it. The agent looks and says which number is preaching. If the agent can't look at pictures, it sends
   them to a person, who answers with the number.
2. `clip-from-video` keeps that person in the frame. The frame stays still, and gently follows a preacher who walks.
   To keep it from ever moving, set `camera = "still"` in `config/clip-from-video.toml`.

**Watch the whole clip before anyone approves it.** ChurchKit checks what it can, and tells the person who approves it if:

- **the preacher's face leaves the frame or gets cut off,** and when. This happens when someone turns quickly, or when the frame isn't allowed to move. Start or end the clip somewhere else, or let the frame follow;
- **it couldn't find the preacher** for half a second or more, and when;
- **the captions cover the preacher's face,** if you use your own design.

ChurchKit can't tell you everything. Hands go out of a vertical frame when the preacher's arms are spread, and people scratch their noses. The first second matters most.

**A vertical clip only uses a third of a wide video,** and enlarges it. That works well if the camera is close to the pulpit.
If it's at the back of the room, the preacher looks small and blurry. ChurchKit measures the face and tells
the person who approves the clip. In that case, make the clip from audio instead. `closer = 1.5` zooms in half again as close, in every shot. To zoom in on just one shot, put `closer` in
the answer of `who-is-preaching`. Zooming in makes the picture blurrier.

**The agent can see where the cameras change** when it picks clips from video: which camera angles there are, when they change (to within about five seconds), and how large the largest face would be.
What's said still matters more. The video has to be on this computer for this.

**ChurchKit doesn't alter the picture.** It only crops and enlarges it, and it keeps the same number of frames per second as your recording, if that's 24, 25 or 30.

The first time, ChurchKit downloads two programs that find people in a video:
[YOLOX-tiny](https://github.com/Megvii-BaseDetection/YOLOX) (Apache 2.0) and [YuNet](https://github.com/opencv/opencv_zoo) (MIT. It
was trained on pictures whose own license is for non-commercial use). ChurchKit checks that it got the right files. They
run on your own computer, and your video never leaves it.

## When only a word was wrong

Fix the word in [the sermon's transcript](fixing-things.md#a-wrong-word-in-the-transcript). ChurchKit then updates the captions and makes the clip again. The start, the end, the audio and the timing of all the other words stay the same. The new word gets its timing from the words
around it. To listen to the whole clip again anyway, run `churchkit do clip/... STEP --again` with the step that times the words. If you change the start or end with `churchkit set clip/... stretch`, it always listens again.

**A clip that's been made again needs a new approval.** If someone approved a file and you want to post that exact file, don't make it again. Attach the file to the clip, and use a flow that doesn't make anything:

```toml
# flows/clip-ready.toml
title = "A clip that is made already"
on = "clip"
expects = ["video", "wording"]

[steps.find]
tool = "find-clips"

[steps.approve]
pause = "Can this clip go out like this? Please watch it to the end with the sound on, and read the words of the posts. If something isn't right, what should be different?"
after = ["find"]

[steps.facebook]
tool = "post-clip"
with = { place = "facebook" }
after = ["approve"]
```

```sh
churchkit set clip/... video PATH-OF-THAT-FILE        # and cover, where it has one
churchkit leave FLOW clip/...                         # the flow that would draw it again
churchkit join clip-ready clip/...
churchkit next clip/...                               # the question, about this file; then `churchkit pass` with what they said
```

**If the clip's files are on another computer,** ChurchKit doesn't remake them on this one. `churchkit next` tells you where they are. Keep working on that computer, or copy the clip's folder in `work/` over. To remake it here anyway, use
`churchkit do clip/... STEP --again`. It will need a new yes.

## When the sermon changes

A clip remembers the words that were there when it was chosen, and checks its sermon each time.

- **If the sermon was trimmed and all the times changed,** ChurchKit finds the same words again and moves the clip when its words
  are timed again.
- **If someone corrected that part of the transcript,** or changed the sermon's title or passage, ChurchKit redoes anything that shows it and
  asks for approval again.
- **If the words there are completely different now,** the clip stops and tells you.
- **If the sermon's transcript is gone,** nobody can check the clip's words, so ChurchKit doesn't post or send it until there's a transcript again.
- **If the sermon was taken down,** ChurchKit doesn't make, post or send its clips anymore. If a clip is already posted, you have to take it down there
  yourself.

`churchkit clips` and `churchkit check` show which clips are affected.
