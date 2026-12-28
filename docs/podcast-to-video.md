# Add video to your podcast

> "We have a podcast. We'd like our sermons on YouTube too."

Your podcast stays the way it is. For each episode, ChurchKit makes artwork with the title, the passage and the speaker, turns it into
a video with captions, and posts it to YouTube.

## What to say to your agent

> We have a podcast. Make a YouTube video from each new episode, and show me the first one before you post it.

You don't need a camera. The video shows the sermon artwork while the audio plays.

---

The rest of this page is for your agent, or for you at a command line.

This is the example flow `podcast-to-video`. Its page, with a picture, is
[flows/examples/podcast-to-video.md](../flows/examples/podcast-to-video.md).

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Checks the podcast and starts a sermon for each new episode. | Code |
| `fetch` | Downloads the episode's audio. | Code |
| `transcribe` | Transcribes it. | Code |
| `read` | Reads the transcript, writes a summary, picks topics, finds the passage and cleans up the title. | The agent, or Gemini |
| `slide` | Makes the sermon's card (its artwork) from the title, passage, speaker and date. | Code |
| `video` | Makes a video that shows the card while the audio plays. | Code |
| `subtitles` | Makes captions from the transcript. | Code |
| `posts` | Writes the title and description for YouTube. | The agent, or Gemini |
| `post` | Posts the video to YouTube and saves the link. | The agent |
| `publish` | Saves your files. The website updates a few minutes later. | Code |

## What you need

- **A podcast with an RSS feed.**
- **ChurchKit,** set up for your church. See [Start here](start.md), or
  [Set up by yourself](by-yourself.md).
- **A computer with `ffmpeg` installed.** Making the video takes about 10 to 40
  minutes for an hour of audio.
- **An agent that can post to YouTube,** signed in as the church's channel.
  [Posting your sermons](publishing.md) explains.

## Set it up

```sh
cp flows/examples/podcast-to-video.toml flows/podcast-to-video.toml
uv sync --extra transcribe --extra services      # add --extra gpu on a machine with an NVIDIA card
```

```toml
# config/podcast.toml
feed = "https://example.org/your-feed.xml"     # read by the provider podcast
```

```toml
# config/import-podcast.toml
since = "2026-12-01"          # make videos for episodes posted from this day on
```

**Before the first run, decide what to do with your old episodes.** ChurchKit makes and posts
a video for every episode it finds.

- **Only new ones:** set `since` to today.
- **The last few too:** set `since` to the day of the oldest one you want.
- **All of them:** leave `since` out, and see "Episodes that are already out" below.

```toml
# config/youtube.toml
way = "website"            # or "built-in", where the agent's own connection can upload
```

**Design the card.** Without a design, you get a plain card in your church's colors from
`design/design.toml`. To use your own, with a background picture, your fonts and your logo, design it once and approve it ([Your church's look](design-language.md)):

```sh
uv run kit design start card      # put the card's template in design/templates/ to change
uv run kit design show card       # draw it over awkward weeks and the church's own, and say what is wrong
```

Try it on one sermon and look at the result in `data/pictures/`:

```sh
uv run kit use make-card latest --way template
```

**Choose what the website shows first,** in `config/make-website.toml`: `player = "audio"`
or `"video"`, and `switch = true` to offer a button for the other
([Listening and watching](../tools/make-website/docs/players.md)).

```sh
uv run kit flows
uv run kit flows write
uv run kit check
```

## Each time an episode is out

```sh
uv run kit go --start
uv run kit next
```

`go --start` finds the new episode, downloads it and transcribes it. The agent does the
`read` step. Then `go` makes the card, the video and the captions, the agent
writes the post and posts it, and a last `go` saves everything. If you've set `read-transcript` and
`write-posts` to Gemini, the agent only has to post.

## Episodes that are already out

Without `since`, the first import starts a sermon for every episode.
Work through them a few at a time:

```sh
uv run kit start podcast-to-video      # every episode gets a record
uv run kit go --limit 5                # the five newest that are not finished
```

Decide how far back to go before you start. YouTube may limit how many
videos you can post in a day.

## The first one

Do the first one together with someone from the church, and with `visibility = "unlisted"` in
`config/youtube.toml` until they have seen it.

## Make it yours

- **To approve each video first,** add a pause before `post`, like the weekly example does.
- **To post to Facebook too,** add `"facebook"` to the places on the `posts` step, and a
  second `post` step with `place = "facebook"` beside the first.
- **For new artwork each week,** take `with = { way = "template" }` off the `slide` step, and choose `uv run kit design way card weekly`.
- **If the volume changes from week to week,** add a `level-audio` step after `fetch`, and make
  `video` come after it.
- **For anything else,** see [Your own flow](your-own-flow.md).
