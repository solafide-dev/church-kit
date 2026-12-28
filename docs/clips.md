# Clips

> "Take the best minute of Sunday's sermon and put it where people will come across it."

A **clip** is one short piece of a sermon, made to be put out by itself: upright, for a phone, with the
preacher's own words lit as he says them. The kit has the tools for each part of the work. A church's agent
puts the ones it wants into a flow of the church's own.

A clip can be made from the sermon's **sound** alone, as a picture that moves with the voice, or cut from its
**video**, around the person who is preaching.

## A clip is a thing of its own

One sermon may have several, so each clip has a record of its own, in `data/clips/`, of the type `clip`. A
flow can work on clips, as it can on services and songs ([Things of your own](data-types.md)); its steps, its pauses,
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

## Finding them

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
between its neighbours. To have the piece heard anew all the same: `uv run kit do clip/... STEP --again`, with the step that times the words. Other ends, given with `uv run kit set clip/... stretch`, are always heard anew.

**What is drawn again is another file, and wants a yes of its own.** Where somebody said yes to a file and that very file is to go out, do not draw it again. Give it to the clip, and take the clip through a flow that makes nothing:

```toml
# flows/clip-ready.toml
title = "A clip that is made already"
on = "clip"
expects = ["video", "wording"]

[steps.find]
tool = "find-clips"

[steps.approve]
pause = "The owner has seen and heard this clip and read its words."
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

## Posting

Write the places in `config/write-clip-posts.toml`, and how the church sounds:

```toml
# config/write-clip-posts.toml
places = ["facebook", "youtube", "instagram"]
whole_sermon = "The whole sermon is on our YouTube channel."
```

A link under a YouTube Short, or on Instagram, does not open, so where the whole sermon is belongs in words.

`post-clip` puts a clip up in one place, by the way in the church chose there. **Look at a trial clip first:** a sermon
that was posted says nothing of a clip. When the church has seen one, write `trial_clip = true` under `[setup]` in the place's
settings; until then `uv run kit go` posts none by itself. A clip is never posted twice to a place, and nor is another that is
the same piece.

- **Facebook:** a Reel, 3 to 90 seconds by the way `token` ([Facebook](providers/facebook.md#clips)).
- **Facebook, as a story:** `post-story`, a step of its own, of 60 seconds at the most ([A story](providers/facebook.md#a-story)). It is gone after a day, has no words, and needs
  a trial of its own, `trial_story = true`.
- **YouTube:** an upright video of three minutes or less is a Short by itself ([YouTube](providers/youtube.md#clips)).

### On its day

Three clips that are ready on Sunday, with one yes for all of them, need not go out at once. Give each its day:

```sh
uv run kit set clip/... goes_out monday                 # the next Monday after today
uv run kit set clip/... goes_out "2026-12-30 18:00"     # a date, and from which hour on
uv run kit unset clip/... goes_out                      # no day: it goes as soon as it may
```

The steps that post it, to every place, wait for that day by the church's own clock (`timezone` in `church.toml`), whatever the clock of the machine says. `uv run kit clips` and `uv run kit next` say what goes
out when, and whoever is asked for the yes hears it. A yes holds when the day is moved. On the day, `uv run kit go` posts what is due, so something has to run it then: [Something that goes out on a day](on-a-schedule.md#something-that-goes-out-on-a-day).

**A day that went by is told, and nothing is posted late.** When the machine slept from Sunday to Friday, Friday's clip goes out, and `kit go` says of the other two that they did not. Give each another day; `today` is one.
So it is with a post that broke off at its last request: on another day the kit asks Facebook after it and notes it if it is there, but does not put it out.
A clip that reached one place on its day and not another waits, for that other place, in the same way.

One day holds for every place a clip goes to. It holds the steps that do one of the kit's own tasks for posting, also by a tool of the church's own. A step with a task of the church's own, or a tool that somebody runs by itself (`uv run kit use`), does not wait.

A sermon can have a day too: `uv run kit set SERMON goes_out ...`. Its posts wait for it, and its page on the website does not.

### Where it goes

A clip goes to every place that its flow has a step for. When one is to go elsewhere, its record says so, and the steps for the other places are settled without doing anything:

```sh
uv run kit set clip/... goes_to "not facebook-story"    # everywhere but there
uv run kit set clip/... goes_to "also facebook-story"   # there as well
uv run kit set clip/... goes_to "facebook, youtube"     # these and no others
```

- **A step that is for some clips only** says `only_when_named = true` in the flow. It is done for a clip whose `goes_to` names its place, and is settled for the rest. Whoever is asked for the yes is asked about it too.
- **A step that is new in a flow does not reach back,** nor one that was for some clips only and is for all of them now. A clip that had its yes before the step was there, or was posted already where nobody is asked, does not go to the new place. `uv run kit next` says so while the clip is on its flow, with
  the line that sends it there after all.
- For a clip that has finished its flow: `uv run kit do clip/... STEP --again`.
- Adding a place is the church's word, as the yes is. Taking one away, or moving the day, asks nobody again.

A sermon has `goes_to` in the same way.

### Not before its sermon

A clip sends people to the whole sermon, so it does not go out while that is nowhere to be seen. As long as the sermon is on a flow and waits at a pause for its yes, the steps that post its clips wait too, also when the clip
has its own yes and its day has come. It is what keeps such a sermon off the website. `uv run kit next` and `uv run kit clips` say which sermon a clip waits for. When its day goes by meanwhile, that is told as any other, and it wants another day.

A sermon that is on no flow, or on one with no pause, holds nothing, and nor does one that is on the website already. A church that wants its clips out first, to invite people to Sunday perhaps, says so at the top of the clips' flow:

```toml
on = "clip"
ahead = true
```

### From a phone: Instagram, or anywhere else

The kit does not post to Instagram. It sends the finished clip to where a phone finds it, and a person posts it:

```sh
uv run kit send video clip/... --to drive
```

Three files arrive under the clip's own name: the video, its cover, and a text with the title and the words for each place it has not been posted to. `folder`,
`drive` and `email` take them. On the phone:

1. Save the video and the cover to the phone's photographs, and copy the words.
2. In Instagram: **+**, **Reel**, choose the video, **Next**. Add no text and no music: its words are on it.
3. Paste the words, choose the cover, and **Share**.

Then tell the kit, so that the clip's record has it and nobody posts it again:

```sh
uv run kit set clip/... posts '[{"at": "instagram", "url": "https://www.instagram.com/reel/..."}]'
```

## Songs, faces and voices

- **Music in a clip** can have it silenced or blocked. Choose a piece with speech alone.
- **Children, and people who did not come to be filmed,** may be beside the preacher. Look at the whole clip before you say yes.
- **A sermon read by a made-up voice** is said to be that where the place asks, for its clips too, once its record has it:
  `uv run kit set SERMON ai_content true`. Where a recording says of itself, near its beginning or its end, that it is made by AI, and the record says nothing
  of it, the kit says so at the pause, or before it posts. Cutting and lettering a real sermon is not that.
