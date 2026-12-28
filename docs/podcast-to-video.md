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
| `import` | Reads the podcast feed and begins a sermon for each new episode. | Code |
| `fetch` | Downloads the episode's audio. | Code |
| `transcribe` | Turns it into a transcript of timed sentences. | Code |
| `read` | Reads the transcript: a summary, topics, the passage, a tidy title. | The agent, or Gemini |
| `slide` | Draws the sermon's card, the picture that stands for it, from its title, passage, speaker and date. | Code |
| `video` | Makes a video of the card over the audio. | Code |
| `subtitles` | Writes a subtitle file from the transcript. | Code |
| `posts` | Writes the title and description for YouTube. | The agent, or Gemini |
| `post` | Posts the video to YouTube and brings back the link. | The agent |
| `publish` | Saves the church's work, and the website shows both some minutes later. | Code |

The card is drawn after the reading, so it shows the tidied title and the exact
passage.

## What you need

- **A podcast with an RSS feed.**
- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **A machine with `ffmpeg` installed.** Making the video takes from about 10 to 40
  minutes for an hour of audio, depending on the machine.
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

**Decide about the episodes that are already out, before the first run.** The import
brings in everything in the feed that it has not seen, and the flow then makes and posts
a video for each.

- **Only from now on:** set `since` to today.
- **The last few as well:** set `since` to the day of the oldest one you want.
- **All of them:** leave `since` out, and see "Episodes that are already out" below.

```toml
# config/youtube.toml
way = "website"            # or "built-in", where the agent's own connection can upload
```

**Make the card yours.** It works with nothing set, in the church's colors from
`design/design.toml`, light or dark; the words are always in a color that can be read on the
background. A card of the church's own, with a picture behind it, its fonts and its logo, is
designed once and approved by a person ([Your church's look](design-language.md)):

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
`read` step; `go` then draws the card and makes the video and the subtitles; the agent
writes the post and posts it; and a last `go` saves. With `read-transcript` and
`write-posts` set to Gemini, only the posting is left for the agent.

## Episodes that are already out

With `since` left out, the first import begins a record for every episode in the feed.
Work through them a few at a time:

```sh
uv run kit start podcast-to-video      # every episode gets a record
uv run kit go --limit 5                # the five newest that are not finished
```

Decide with the church how far back to go before starting. A place may limit how many
videos one account can post in a day.

## The first one

Do the first one with the person watching, and with `visibility = "unlisted"` in
`config/youtube.toml` until they have seen it.

## Make it yours

- **The church says yes first:** add a pause before `post`, as the weekly example does.
- **Facebook as well:** add `"facebook"` to the places on the `posts` step, and a
  second `post` step with `place = "facebook"` beside the first.
- **A card with its own artwork each week:** take `with = { way = "template" }` off the `slide` step, and choose `uv run kit design way card weekly`.
- **Uneven sound from week to week:** add a `level-audio` step after `fetch`, and make
  `video` come after it.
- **Anything else:** [Your own flow](your-own-flow.md).
