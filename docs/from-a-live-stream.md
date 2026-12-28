# A sermon video from your live stream

> "We livestream the whole service. We just want the sermon."

After the service, your agent finds the sermon in your YouTube livestream, cuts it out, and evens out the volume. Then it posts the
sermon as its own video, with artwork and captions. If you'd like, it can hide the full livestream afterward.

## What to say to your agent

> We livestream our whole service on YouTube. Each week, cut out the sermon and post it as its own video. Show me where you're
> going to cut before you do it.

**You check the cut.** Your agent tells you the first and last words it plans to keep. If it starts too late or stops too early, say so.

This needs a computer on a home or office internet connection, because YouTube blocks downloads from most online servers.

---

The rest of this page is for your agent, or for you at a command line.

This is the example flow `live-stream`. Its page, with a picture, is
[flows/examples/live-stream.md](../flows/examples/live-stream.md).

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Reads the playlist of live streams and begins a sermon for each new one. | Code |
| `fetch` | Downloads the stream's video. | Code |
| `transcribe` | Transcribes the whole service. | Code |
| `read` | Reads the transcript: finds where the sermon starts and stops, and writes its summary, topics, passage and title. | The agent, or Gemini |
| `check-the-cut` | **A pause.** Someone looks at where the sermon was found to start and stop. | A person |
| `cut` | Trims the video to the sermon. The transcript's times are moved to match, so nothing is transcribed twice. | Code |
| `level` | Brings the sound to a steady, standard loudness. | Code |
| `slide` | Makes the sermon's card: the picture that stands for it, used as the video's thumbnail. | The agent, or code from the church's own design |
| `subtitles` | Writes a subtitle file from the transcript. | Code |
| `posts` | Writes the title and description for YouTube. | The agent, or Gemini |
| `video` | Marks the cut recording as the sermon's video. | Code |
| `post` | Posts the sermon to YouTube and brings back the link. | The agent |
| `hide` | Unlists the stream, so people find the sermon and not the whole service. | The agent |
| `publish` | Saves the church's work, and the website shows the sermon some minutes later. | Code |

## What you need

- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **A machine on a home or office connection,** with `ffmpeg` installed. YouTube refuses
  downloads from GitHub and other hosted servers. A whole service at full quality is one
  to three gigabytes, so it needs the disk space and a connection that can carry it.
- **An agent that can post to YouTube and change a video there,** signed in as the
  church's channel. [Posting your sermons](publishing.md) explains.
- **A playlist that the streams land in,** or the channel itself. YouTube can add every
  stream to a playlist automatically; the kit reads that playlist through the provider
  `youtube`, by the program yt-dlp, with no account. Given the channel instead, it reads
  the channel's videos and past streams, which suits a channel that holds only services.

## Set it up

```sh
cp flows/examples/live-stream.toml flows/live-stream.toml
uv sync --extra transcribe --extra youtube --extra services     # add --extra gpu with an NVIDIA card
```

```toml
# config/import-youtube.toml
since = "2026-12-01"       # the day to begin from
```

**Set `since` before the first run.** Without it, every past stream in the playlist is
brought in, downloaded and cut. With it, anything streamed before that day is left
alone. To do some older services as well, move the day back.

Both of YouTube's playlists are the provider's settings, side by side: the one the
streams are read from, and the one each sermon's video is added to.

```toml
# config/youtube.toml
way = "website"            # how the agent posts: or "built-in", where its own connection can upload
import_from = "https://www.youtube.com/playlist?list=..."  # the live streams, read by yt-dlp
playlist = "https://www.youtube.com/playlist?list=..."     # the sermons, if there is one
```

```toml
# config/hide-stream.toml
action = "unlist"          # or "private", or "delete"
how = "In YouTube Studio, on the church's channel: the stream's Details, Visibility."

[setup]
church_agreed = true       # only once the church has said its streams may be hidden
```

Ask the church before setting that last line. Some churches keep the whole service up
on purpose. If this one does, delete the `hide` step and change `publish` to come after
`post`.

The sermon then has two copies of its recording: the one called `stream`, which holds the whole service, and the
one called `youtube`, the sermon by itself. Each says where the sermon is in it.

```sh
uv run kit flows
uv run kit flows write
uv run kit check
```

## After each service

```sh
uv run kit go --start
uv run kit next
```

`go --start` finds the new stream, downloads it and transcribes it, with what is said between the songs. A service with many songs takes longer.
Then:

1. **The reading.** The agent does `uv run kit do latest read`, or `go` did it already if
   `read-transcript` is set to Gemini.
2. **The pause.** `uv run kit next` gives the words at each end of the sermon, the last left out
   and the first kept, the last kept and the first left out, each with its time in the stream.
   It says when there is a song or a silence between, and when nothing comes after. Give the person those words, and with
   them anything it says of the recording: a long silence, sound that is far too quiet, or a stretch
   of the transcript whose sentences are in bits
   ([what the kit says about a recording](fixing-things.md#what-the-kit-says-about-a-recording)). If an end is off
   ([where a sermon starts and ends](fixing-things.md#the-sermon-starts-or-ends-in-the-wrong-place)):

   ```sh
   uv run kit set latest sermon_bounds '{"start": 1680, "end": 4370}'
   ```

   Then `uv run kit pass latest check-the-cut --by "the person who checked"`.
3. `uv run kit go` cuts, levels and writes the subtitles, and the agent makes the card (`uv run kit do latest slide`). Cutting a video
   encodes it again, which takes from a few minutes to half an hour.
4. **The agent writes the post and posts it:** `uv run kit do latest posts`, then
   `uv run kit do latest post`.
5. **The agent unlists the stream:** `uv run kit do latest hide`. The job first makes
   sure the sermon plays somewhere else.
6. `uv run kit go` saves the work, and a few minutes later the sermon's page is live.

Until the stream is hidden, the website can play the sermon straight from it: clicking a sentence plays the right
moment, since the kit knows where in the stream the sermon is.

## The first one

Do the first one with the person watching, with `visibility = "unlisted"` in
`config/youtube.toml`, and leave the `hide` step until the posted sermon has been
seen. Write what you find in `agent/hurdles.md`.

## Make it yours

- **The church says yes to the words and the card before it is posted:** add a pause after `posts` and `slide`,
  and make `post` come after it, as the weekly example does. Without it the yes at `check-the-cut` is the only one.
- **A faster cut:** `copy = true` in `config/cut-recording.toml` cuts without encoding
  again. The video then starts at the nearest key frame before the sermon, which can be
  several seconds early.
- **A second or two of room:** `lead_in` and `lead_out` in the same file keep that many
  seconds before and after.
- **Sound on Spotify as well:** add a `post` step with `place = "spotify"` after `level`, and add `"spotify"` to the places on the `posts` step.
- **The title is on a slide at the start of the stream:** add a `grab-frame` step and a
  `read-picture` step before `read` ([The tools](tools.md)).
- **Anything else:** [Your own flow](your-own-flow.md).
