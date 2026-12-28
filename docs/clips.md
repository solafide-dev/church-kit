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
pause = "Can this clip go out like this? Please watch it to the end with the sound on, and read the words of the posts. If something isn't right, what should be different?"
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

**For clips from video,** replace the `draw` step with these two, and change `draw` to `cut` in `after`:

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

Write down what you're looking for, and where your clips go:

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

Links under YouTube Shorts and on Instagram don't work, so tell people in words where to find the whole sermon.

## Each week

The sermon needs its transcript. Then:

```sh
uv run kit start clips --sermon latest     # the agent's job: choose the pieces
uv run kit go
uv run kit next                            # what is the agent's, and the question for the person
uv run kit clips                           # every clip: its sermon, its day, and where it was posted
```

If you already know which part you want, give its start and end times. The agent doesn't have to read anything:

```sh
uv run kit start clips --sermon latest --start 7:27 --end 8:02 --title "Empty hands"
```

To drop a clip you don't want, use `uv run kit leave clips clip/...`. To change where it starts or ends, use
`uv run kit set clip/... stretch 7:25-8:02`. To work on just one clip, use `uv run kit go clip/...`. [Clips in detail](clips-in-detail.md) covers fixing a wrong word, what happens if the sermon
changes, and everything else.

## Posting

`post-clip` posts a clip in one place. **Look at a test clip first,** even if you've already tested a whole sermon.
When you're happy with it, write `trial_clip = true` under `[setup]` in that place's
settings. Until then, `uv run kit go` won't post any clips by itself. ChurchKit never posts the same clip twice, or another clip of the
same part of a sermon.

- **Facebook:** a Reel, 3 to 90 seconds long if you use the way `token` ([Facebook](providers/facebook.md#clips)).
- **A Facebook story:** `post-story` is its own step, up to 60 seconds ([A story](providers/facebook.md#a-story)). It disappears after a day, has no caption, and needs
  its own test, `trial_story = true`.
- **YouTube:** YouTube turns a vertical video of three minutes or less into a Short ([YouTube](providers/youtube.md#clips)).

### On its day

You can approve three clips on Sunday and still post them on different days. Give each one a day:

```sh
uv run kit set clip/... goes_out monday                 # the next Monday after today
uv run kit set clip/... goes_out "2026-12-30 18:00"     # a date, and the earliest time
uv run kit unset clip/... goes_out                      # no day: it goes out as soon as it can
```

ChurchKit uses your church's time zone (`timezone` in `church.toml`), no matter what the computer's clock says. The day applies to every place the clip goes. `uv run kit clips` and `uv run kit next` show the
schedule, and the person who approves the clip sees it too. You can move the day without asking for approval again.

Something has to run `uv run kit go` on that day to post it. See [Something that goes out on a day](on-a-schedule.md#something-that-goes-out-on-a-day).

**ChurchKit doesn't post late.** If the computer was off from Sunday to Friday, Friday's clip goes out, and `kit go` tells you that the other two didn't. Give them a new day, which can be `today`.
If a post gets interrupted at the last step, ChurchKit checks Facebook for it later and saves the link if it's there. It doesn't post it on a different day.
If a clip went out in one place but not another, it waits for a new day for the other place.

This works for any step that uses one of ChurchKit's own posting tasks, even with a tool you built. It doesn't apply to a task you made up yourself, or to a tool someone runs by hand (`uv run kit use`).

You can schedule a sermon too: `uv run kit set SERMON goes_out ...`. Its posts wait for that day, but its web page doesn't.

### Where it goes

A clip goes to every place in its flow. To send one somewhere else, set it on the clip:

```sh
uv run kit set clip/... goes_to "not facebook-story"    # everywhere but there
uv run kit set clip/... goes_to "also facebook-story"   # there as well
uv run kit set clip/... goes_to "facebook, youtube"     # only these
```

- **To use a step only for certain clips,** write `only_when_named = true` on it. ChurchKit then only does that step for clips whose `goes_to` names the place. The person who approves the clip sees where it's going.
- **New places don't apply to old clips.** If you add a posting step to your flow, clips that were already approved or posted don't go there. The same is true if you take `only_when_named` off a step. While a clip is still on its flow, `uv run kit next` shows you
  how to send it there anyway.
- If the clip is already finished, use `uv run kit do clip/... STEP --again`.
- Only add a place if the church says so. You can remove a place or change the day without asking again.

You can use `goes_to` on a sermon in the same way.

### Not before its sermon

A clip points people to the full sermon, so it doesn't go out until the sermon is approved. That's true even if the clip has its own approval and its day has come. `uv run kit next` and `uv run kit clips` show which sermon a clip is waiting for. If its day passes while it waits, give it a new one.

If the sermon was taken off its flow before it was approved, the clip still waits until someone lets the sermon out. Running the posting tool by itself (`uv run kit use post-clip`) doesn't get around this.

If the sermon was never on a flow, its flow has no pause, or it's already on the website, the clip doesn't have to wait. If you want clips to go out first, maybe to invite people to church on Sunday, write this at the top of the clips flow:

```toml
on = "clip"
ahead = true
```

### From a phone: Instagram, or anywhere else

ChurchKit doesn't post to Instagram. It sends the finished clip somewhere you can get it on your phone, and you post it:

```sh
uv run kit send video clip/... --to drive
```

You get three files with the clip's name: the video, its cover, and a text file with the title and caption for each place it hasn't been posted yet. You can send them to a `folder`,
to `drive` or by `email`. On your phone:

1. Save the video and the cover to your photos, and copy the caption.
2. In Instagram, tap **+**, **Reel**, choose the video, and tap **Next**. Don't add text or music. The captions are already on it.
3. Paste the caption, choose the cover, and tap **Share**.

Then tell ChurchKit, so nobody posts it again:

```sh
uv run kit set clip/... posts '[{"at": "instagram", "url": "https://www.instagram.com/reel/..."}]'
```

## AI voices

If the sermon was read by an AI voice, mark it with `uv run kit set SERMON ai_content true`. ChurchKit then says so wherever the site asks, for its clips too. If a recording says near its beginning or end that it was made with AI, and you haven't marked it,
ChurchKit tells you when you're asked to approve it. If your flow has no pause, it only prints a note and then posts, so mark the sermon first. Trimming a real sermon and adding captions doesn't count as AI content.
