# One recording, with nothing else known

> "I have a sermon's recording, and nothing else."

A file is all there is: a sound desk's recording, a phone's, a video someone sent. Nobody
has written down its title, who preached it or what it was preached from. The kit works
those out from the sermon itself. The recording is levelled and transcribed; the reader
writes a title from what was preached, finds the passage, writes a summary and tags the
topics; a slide, a video and subtitles are made; the words for each post are written;
someone from the church says yes; and the sermon goes up on YouTube and the podcast, and
onto the church's sermon website.

This is the example flow `from-a-file`. Its page, with a picture of every step, is
[flows/examples/from-a-file.md](../flows/examples/from-a-file.md).

It is close to [Automate the whole week](automate-the-week.md). The difference is what
arrives with the recording: that flow expects Sunday's recording, with a title and a
speaker more often than not; this one expects nothing but the file.

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `take-in` | Begins the sermon with the file, and keeps a copy of it. | A person hands it over |
| `level` | Brings the sound to a steady, standard loudness. | Code |
| `transcribe` | Turns the recording into a transcript of timed sentences. | Code |
| `read` | Reads the transcript: writes a title, finds the passage, writes a summary and tags the topics. | The agent |
| `slide` | Draws the sermon's picture from its title, passage and date. | Code |
| `subtitles` | Writes a subtitle file from the transcript. | Code |
| `video` | Makes a video of the slide over the audio. A recording that is already a video is used as it is. | Code |
| `posts` | Writes the title and words for YouTube and the podcast. | The agent |
| `approve` | **A pause.** Someone from the church looks at the title, the passage, the summary, the slide and the posts. | A person |
| `youtube`, `spotify` | Posts to each place, and brings back the link. | The agent |
| `publish` | Saves the church's work, and the website shows the sermon some minutes later. | Code |

Nothing is posted until the pause has been passed. Every detail the reader worked out is
shown there, and anything wrong is put right before it goes out.

## What the kit needs, and what it works out

| Detail | Where it comes from |
| --- | --- |
| The recording | The file. The kit copies it into `work/`, its own working folder, so the original can be moved, changed or deleted afterwards ([Saving the church's work](saving.md)). Recordings are told apart by what is in them, not by their names: a recorder that names every week's file "Sunday service.mp3" begins a new sermon each week, and the same file handed over again updates its own sermon and says what changed. |
| The date | `--date`, or a date written in the file's name (`2026-03-08 sermon.mp3`, `20260308.wav`). With neither, give it afterwards with `uv run kit set latest date 2026-03-08`: the website shows no sermon without a date. |
| The title | Written by the reader from the sermon: the preacher's own name for it when they say one, otherwise the sermon's main point. |
| The passage | Found by the reader in the transcript. A sermon that draws on many passages is marked topical. |
| The speaker | `--speaker`, or the church's usual preacher in `config/take-in.toml`. With neither, the sermon names no one. |

### A sermon with no speaker

A sermon can have no speaker: nobody knows who it was, or the church would rather not
name one. Then nothing names anyone. The slide shows the title, the passage and the date;
the summary and the posts talk about what was preached, never "by" nobody; the website
leaves the name out, and shows no Speakers page while no sermon has one.

A church with one regular preacher can have every sermon that arrives without a name
take theirs:

```toml
# config/take-in.toml
speaker = "Sam Lee"
```

A name given with `--speaker` is used instead. To put a name right later:
`uv run kit set latest speaker "Sam Lee"`.

## What you need

- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **A machine that does the work,** with `ffmpeg` installed, and room on its disk for a
  copy of each recording. An hour of preaching takes about a minute to transcribe with a
  graphics card, and from a quarter of an hour to an hour without one.
- **An agent that can post,** signed in as the church in each place.
  [Posting to places](publishing.md) explains.

## Set it up

```sh
cp flows/examples/from-a-file.toml flows/from-a-file.toml
uv sync --extra transcribe        # add --extra gpu on a machine with an NVIDIA card
```

**Make the flow fit.** Open `flows/from-a-file.toml`. The flow posts to YouTube and to
the podcast on Spotify. If the church does not post to one of them, delete that step,
take its name out of `after` on the `publish` step, and take it out of the list on the
`posts` step:

```toml
[steps.posts]
tool = "write-posts"
after = ["read"]
with = { places = ["youtube"] }
```

To post to Facebook as well, copy the `facebook` step from
[flows/examples/weekly.toml](../flows/examples/weekly.toml). With no posting at all, and
only the website, see [Your own flow](your-own-flow.md): `uv run kit plan` drafts a
flow from what you want to end with.

**Give each place what only the church can,** in `config/`:

```toml
# config/youtube.toml
way = "website"
channel = "the church's channel, not a personal one"
visibility = "unlisted"
```

`config/spotify.toml` is the same. The first post to each place is a trial the church
sees ([Posting to places](publishing.md)).

**A recording that is not real.** A sermon read by a made-up voice, or a video changed
so that it seems to show something it does not, is AI-generated or altered content, and
YouTube asks about it at every upload. Say so once for the church, with
`altered = true` in `config/youtube.toml`, or for one sermon, with
`uv run kit set SERMON ai_content true`. The agent then answers YouTube's question and adds
a line to the description. A real recording needs nothing set.
[Posting to places](publishing.md) has the details.

**See what is still missing:**

```sh
uv run kit flows          # says "ready", or lists what each step still needs
uv run kit flows write    # writes the flow's page, with its picture
uv run kit check
```

## Each time

```sh
uv run kit start from-a-file --file "path/to/recording.mp3" --date 2026-03-08
uv run kit go
uv run kit next
```

- **`start`** takes in the file. Give anything you do know with it, and it is kept as a
  person's word: `--title`, `--speaker`, `--passage`.
- **`go`** levels the sound, transcribes and writes the subtitles. Then the next step is
  the agent's.
- **`next`** says what is waiting, with the command for each.

Then, in order, with `uv run kit go` between them:

1. **The agent reads the transcript:** `uv run kit do latest read`. It writes the title
   here, and the sermon takes its proper name (its id is made from the date and the
   title).
2. `uv run kit go` draws the slide and makes the video.
3. **The agent writes the posts:** `uv run kit do latest posts`.
4. **The pause.** The agent shows the person the title, the passage, the summary, the
   slide (`data/pictures/<id>.jpg`) and each post's words; `uv run kit show latest`
   lists them. A title or passage the person would change is put right with
   `uv run kit set latest title "..."`. When they say yes:

   ```sh
   uv run kit pass latest approve --by "the pastor" --note "in the chat"
   ```

5. **The agent posts** to each place: `uv run kit do latest youtube`, then `spotify`.
6. `uv run kit go` saves the work. A few minutes later the sermon's page is live.

## The first time

Do the first one with the person watching, and post as unlisted first. Look at the
slide before anything else: it is drawn in the church's colours from `church.toml`, and
its words are always in a colour that can be read on them, but whether it looks like
the church is the church's call.

## Make it yours

- **A different slide:** a background picture, a font or a logo in
  `config/slide-plain.toml` ([Settings](settings.md)), or `slide-designed` for artwork
  of its own each week.
- **The recording is a whole service:** set `whole_service = true` on the `read` step
  and add a `cut-recording` step, as in
  [A sermon video out of the live stream](from-a-live-stream.md).
- **Many files at once, with dates in their names:**
  [Years of old recordings, put online](old-recordings.md).
- **Anything else:** [Your own flow](your-own-flow.md).
