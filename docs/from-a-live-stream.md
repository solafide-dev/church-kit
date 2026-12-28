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
| `import` | Checks your playlist of livestreams and starts a sermon for each new one. | Code |
| `fetch` | Downloads the stream's video. | Code |
| `transcribe` | Transcribes the whole service. | Code |
| `read` | Reads the transcript: finds where the sermon starts and stops, and writes its summary, topics, passage and title. | The agent, or Gemini |
| `check-the-cut` | **A pause.** Someone checks where the sermon starts and ends. | A person |
| `cut` | Trims the video to the sermon, and adjusts the times in the transcript. | Code |
| `level` | Evens out the volume. | Code |
| `slide` | Makes the sermon's card (its artwork), which is also the video's thumbnail. | The agent, or code from the church's own design |
| `subtitles` | Makes captions from the transcript. | Code |
| `posts` | Writes the title and description for YouTube. | The agent, or Gemini |
| `video` | Uses the trimmed recording as the sermon's video. | Code |
| `post` | Posts the sermon to YouTube and saves the link. | The agent |
| `hide` | Unlists the livestream, so people find the sermon instead of the whole service. | The agent |
| `publish` | Saves your files. The website updates a few minutes later. | Code |

## What you need

- **ChurchKit,** set up for your church. See [Start here](start.md), or
  [Set up by yourself](by-yourself.md).
- **A computer on a home or office internet connection,** with `ffmpeg` installed. YouTube blocks
  downloads from GitHub and most online servers. A whole service at full quality is one
  to three gigabytes, so you need disk space and a decent connection.
- **An agent that can post to YouTube and change a video there,** signed in as the
  church's channel. [Posting your sermons](publishing.md) explains.
- **A playlist of your livestreams,** or your channel. YouTube can add every
  livestream to a playlist automatically, and ChurchKit reads it without an account. Only use the whole channel if
  it has nothing but services on it.

## Set it up

```sh
cp flows/examples/live-stream.toml flows/live-stream.toml
uv sync --extra transcribe --extra youtube --extra services     # add --extra gpu with an NVIDIA card
```

```toml
# config/import-youtube.toml
since = "2026-12-01"       # the day to begin from
```

**Set `since` before the first run.** Otherwise, ChurchKit downloads and cuts every past livestream in the
playlist. If you want some older services too, choose an earlier day.

You can set two playlists: the one with your livestreams, and the one to add each sermon to.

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

Ask the church before you add that last line. Some churches want to keep the whole service
online. In that case, delete the `hide` step and change `publish` to come after
`post`.

ChurchKit keeps track of both videos: `stream`, with the whole service, and
`youtube`, with just the sermon.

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

`go --start` finds the new livestream, downloads it and transcribes it. A service with a lot of songs takes longer.
Then:

1. **The agent reads the transcript** with `uv run kit do latest read`, or `go` did it already if
   `read-transcript` is set to Gemini.
2. **Someone checks the cut.** `uv run kit next` shows the words on both sides of each cut, with their times.
   It also says if there's a song or a silence there. Show the person those words, along with
   any problems with the recording
   ([what the kit says about a recording](fixing-things.md#what-the-kit-says-about-a-recording)). To move the start or end
   ([where a sermon starts and ends](fixing-things.md#the-sermon-starts-or-ends-in-the-wrong-place)):

   ```sh
   uv run kit set latest sermon_bounds '{"start": 1680, "end": 4370}'
   ```

   Then `uv run kit pass latest check-the-cut --by "the person who checked"`.
3. `uv run kit go` cuts the video, evens out the volume and makes the captions. The agent makes the card (`uv run kit do latest slide`). Cutting a video
   takes from a few minutes to half an hour.
4. **The agent writes the post and posts it:** `uv run kit do latest posts`, then
   `uv run kit do latest post`.
5. **The agent unlists the livestream:** `uv run kit do latest hide`. It checks first
   that the sermon plays somewhere else.
6. `uv run kit go` saves everything, and a few minutes later the sermon's page is live.

## The first one

Do the first one together with someone from the church, with `visibility = "unlisted"` in
`config/youtube.toml`. Don't do the `hide` step until they've seen the
sermon. Write down any problems in `agent/hurdles.md`.

## Make it yours

- **To approve the post and the artwork before they go out,** add a pause after `posts` and `slide`,
  and make `post` come after it, like the weekly example does. Otherwise, `check-the-cut` is the only approval.
- **For a faster cut,** set `copy = true` in `config/cut-recording.toml`. The video may then start
  several seconds early.
- **To leave a second or two before and after,** use `lead_in` and `lead_out` in the same file.
- **To post the audio on Spotify too,** add a `post` step with `place = "spotify"` after `level`, and add `"spotify"` to the places on the `posts` step.
- **If the title is on a slide at the start of the livestream,** add a `grab-frame` step and a
  `read-picture` step before `read` ([The tools](tools.md)).
- **Anything else:** [Your own flow](your-own-flow.md).
