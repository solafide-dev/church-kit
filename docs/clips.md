# Clips

> "We ought to be posting clips, but nobody has time to make them."

Clips are short vertical videos of a sermon's best moments, with captions that light up as they're spoken. Your agent finds the moments,
makes the clips, shows them to you, and posts them on the days you pick.

**You don't need video.** If all you have is audio, your agent makes graphics that move with the preacher's voice. If you have video, it
crops in on the preacher.

## What to say to your agent

> Find three good clips in Sunday's sermon, and show them to me before anything goes out. Then post them to Facebook
> and YouTube: one on Monday, one on Wednesday and one on Friday.

The first time, it will ask you a few things:

- **What makes a good clip for you?** "Something that would speak to a neighbor who's never been to church. Nothing about our
  own programs."
- **Video or audio?** A camera that's close to the pulpit makes a good clip. If your camera is at the back of the room, the
  preacher will look small and blurry, and audio works better.
- **Where should they go?** It can post Facebook Reels and stories, and YouTube Shorts. For Instagram or anywhere
  else, it [sends the clip and caption to your phone](#from-a-phone-instagram-or-anywhere-else), and you post it.
- **What should it look like?** Your colors and fonts, and as much more as you'd like ([How a clip looks](clips-look.md)).

## What you do

Watch each clip and say yes or no. Watch it all the way through with the sound on, and then once with the sound off, since that's how a
lot of people will see it. The agent will tell you:

- why it picked this part, and what someone who didn't hear the sermon might take the wrong way;
- any word it wasn't sure of;
- in a clip from video, any point where the preacher's face leaves the frame.

One yes can cover all of them. You can also say "not that one," or "start it a sentence later." If you say something like "never one where we're
laughing at somebody," it's written down for next time.

**Watch for two things no program will catch:** kids, or people who didn't come to be filmed, next to the preacher; and music,
which can get a clip muted or blocked.

---

The rest of this page is for your agent, or for you at a command line.

## Set it up

The kit has a tool for each part of the work. It doesn't come with a ready-made flow for clips, because every church wants them a little
different. Here is a complete one, for clips from audio:

```toml
# flows/clips.toml
title = "Clips of the sermon"
on = "clip"

[steps.find]
tool = "find-clips"

[steps.time]
tool = "time-words"

[steps.lines]
tool = "words-in-lines"

[steps.draw]
tool = "make-clip"

[steps.words]
tool = "write-clip-posts"

[steps.approve]
pause = "Can this clip go out as it is? Please watch it to the end with the sound on, and read the words of the posts. If something isn't right, what should be different?"
after = ["draw", "words"]

[steps.facebook]
tool = "post-clip"
with = { place = "facebook" }
after = ["approve"]

[steps.youtube]
tool = "post-clip"
with = { place = "youtube" }
after = ["approve"]
```

**From video,** put these two in place of `draw`, and `cut` for it in `after`:

```toml
[steps.who]
tool = "who-is-preaching"
after = ["time"]

[steps.cut]
tool = "clip-from-video"
```

Then:

```sh
uv sync --extra transcribe --extra services     # with any other extra this machine uses; from YouTube's video, --extra youtube too
uv run kit flows                                # what is still to be set up
uv run kit flows write
```

Write what the church looks for, and where clips go:

```toml
# config/find-clips.toml
look_for = "Something that would speak to a neighbor who has never been to church. Nothing about our own programs."
how_many = 3
```

```toml
# config/write-clip-posts.toml
places = ["facebook", "youtube", "instagram"]
whole_sermon = "The whole sermon is on our YouTube channel."
```

A link under a YouTube Short, or on Instagram, does not open, so where the whole sermon is belongs in words.

## Each week

The sermon needs its transcript. Then:

```sh
uv run kit start clips --sermon latest     # the agent's job: choose the pieces
uv run kit go
uv run kit next                            # what is the agent's, and the question for the person
uv run kit clips                           # every clip: its sermon, its day, and where it was posted
```

When somebody knows the piece they want, give its two times, and nothing has to be read:

```sh
uv run kit start clips --sermon latest --start 7:27 --end 8:02 --title "Empty hands"
```

A clip that nobody wants is taken off: `uv run kit leave clips clip/...`. To move an end:
`uv run kit set clip/... stretch 7:25-8:02`. To go on with one alone: `uv run kit go clip/...`. A wrong word, a sermon that is changed afterwards, and
everything else about making them is in [Clips in detail](clips-in-detail.md).

## Posting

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

A sermon that was taken off its flow before it had its yes holds its clips too, until somebody lets it out. And a tool that somebody runs by itself (`uv run kit use post-clip`) waits in the same way.

A sermon that was never on a flow, or is on one with no pause, holds nothing, and nor does one that is on the website already. A church that wants its clips out first, to invite people to Sunday perhaps, says so at the top of the clips' flow:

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

## A made-up voice

A sermon read by a made-up voice is said to be that where the place asks, for its clips too, once its record has it:
  `uv run kit set SERMON ai_content true`. Where a recording says of itself, near its beginning or its end, that it is made by AI, and the record says nothing
  of it, the kit says so at the pause, or before it posts. Cutting and lettering a real sermon is not that.
