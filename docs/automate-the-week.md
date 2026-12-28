# Automate the whole week

> "I don't want to think about posting the sermon ever again."

Send in Sunday's recording, and approve the sermon before it goes out. ChurchKit does the rest. It evens out the volume, transcribes
the sermon, writes a summary, makes the artwork, the video and the captions, and writes each post. Then it posts the sermon to YouTube, your
podcast, Facebook and your website.

In this guide, the sermon's artwork is called its **card**.

## What to say to your agent

> Take over posting our sermon each week, the way https://solafide.dev/church-kit/automate-the-week/ describes. I'll send you
> the recording. Show me everything before it goes out.

It will ask where you post, how your posts should sound, what the card should look like, and who has to say yes. Do the first week
together, with the posts set to private or unlisted.

---

The rest of this page is for your agent, or for you at a command line.

This is the example flow `weekly`. Its page, with a picture of every step, is
[flows/examples/weekly.md](../flows/examples/weekly.md).

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `take-in` | Starts the sermon with the recording. | A person sends it in |
| `level` | Evens out the volume. | Code |
| `transcribe` | Transcribes the recording. | Code |
| `read` | Reads the transcript, writes a summary, picks topics, finds the passage and cleans up the title. | The agent |
| `slide` | Makes the sermon's card (its artwork). | The agent, or code from the church's own design |
| `subtitles` | Makes captions from the transcript. | Code |
| `video` | Makes a video that shows the card while the audio plays. If the recording is already a video, it uses that. | Code |
| `posts` | Writes the title and description for each place. | The agent |
| `approve` | **A pause.** Someone from the church approves the title, the summary, the card and the posts. | A person |
| `youtube`, `spotify`, `facebook` | Posts the sermon in each place, and saves the links. | The agent, or code where the way in is a program |
| `publish` | Saves your files. The website updates a few minutes later. | Code |

Nothing is posted until someone approves it.

## What you need

- **ChurchKit,** set up for your church. See [Start here](start.md), or
  [Set up by yourself](by-yourself.md).
- **A computer that does the work,** with `ffmpeg` installed. It can be your agent's or
  yours. A graphics card makes transcribing much faster, but you don't need one.
- **A way to post:** an agent that's signed in as the church on each site or, for Facebook, a program
  with the church's own token. [Posting your sermons](publishing.md) explains how.
- **A way to send in the recording,** like a shared folder, a message or a form.

## Set it up

```sh
cp flows/examples/weekly.toml flows/weekly.toml
uv sync --extra transcribe --extra services      # add --extra gpu on a machine with an NVIDIA card
```

**Take out what you don't need.** Open `flows/weekly.toml`. If you don't post to one of
the three places, delete its step, and take its name out of `after` on the `publish`
step and out of the list on the `posts` step:

```toml
[steps.posts]
tool = "write-posts"
after = ["read"]
with = { places = ["youtube", "spotify"] }
```

**Fill in your settings.** Each tool has its own small file in `config/`:

```toml
# config/write-posts.toml
voice = "Plain and warm. Say what the sermon is about and invite people to listen."
```

```toml
# config/youtube.toml
way = "website"
channel = "the church's channel, not a personal one"
visibility = "public"
```

For each place, choose how to sign in. YouTube can use the website or your agent's own connection, Spotify only has the website, and Facebook can also use a token,
which is best if you want it to run by itself. Set these in `config/spotify.toml` and `config/facebook.toml` too. The first post in each place is a
test that you check together.
[Posting your sermons](publishing.md) explains all of this.

You can also change how the sermon's card looks
([Your church's look](design-language.md)) and how the summary refers to the preacher
(`config/read-transcript.toml`). `uv run kit tool NAME` shows each tool's settings.

**See what is still missing:**

```sh
uv run kit flows          # says "ready", or lists what each step still needs
uv run kit flows write    # writes the flow's page, with its picture
uv run kit check
```

## Each week

```sh
uv run kit start weekly --file "path/to/Sunday.wav"
uv run kit go
uv run kit next
```

- **`start`** takes in the recording. You only need the file, but add anything else you know:
  `--title "The Good Shepherd"`,
  `--speaker "John Smith"`, `--passage "John 10:1-18"`, `--date 2026-03-08`. Without a
  date, this flow uses the most recent Sunday.
- **`go`** evens out the volume, transcribes the sermon and makes the captions. It stops when the agent has to do
  something.
- **`next`** shows what's waiting, with the command for each step.

Then do these in order, and run `uv run kit go` in between:

1. **The agent reads the transcript.** `uv run kit do latest read` writes the job. The
   agent writes its answer and runs the same command again to save it.
   [Working with an AI agent](ai-agents.md) shows how. If nobody gave a title,
   the agent writes one, and you see it when you approve the sermon.
2. **The agent makes the card:** `uv run kit do latest slide`, with new artwork for this sermon. If you'd rather use the same design
   every week, see [below](#make-it-yours). Then `uv run kit go` makes the video.
3. **The agent writes the posts:** `uv run kit do latest posts`.
4. **Someone approves it.** The agent shows them the title, the summary, the card and each
   post (`uv run kit show latest` lists them, and the card is
   `data/pictures/<id>.jpg`). To fix the title or speaker, use
   `uv run kit set latest title "..."`. ChurchKit then makes the card and the video
   again, `uv run kit next` says whether the posts have to be rewritten, and the agent shows them the new ones. When they say yes:

   ```sh
   uv run kit pass latest approve --by "the pastor" --note "by email"
   ```

5. **The agent posts** to each place: `uv run kit do latest youtube`, and so on. Each job
   says exactly what to upload and what to hand back.
6. `uv run kit go` saves everything. A few minutes later, the sermon's page is live.
   `uv run kit show latest` tells you when.

An agent can do all of this by itself. It only has to ask you for approval.

## When the recording is all you have

A file from the sound desk or somebody's phone, and nobody wrote down the title, the preacher or the passage. The example flow
`from-a-file` is made for that. It is this same flow, but it expects nothing except the file, and it posts to YouTube and Spotify.

```sh
cp flows/examples/from-a-file.toml flows/from-a-file.toml
uv run kit start from-a-file --file "path/to/recording.mp3" --date 2026-03-08
```

| Detail | Where it comes from |
| --- | --- |
| The title | The agent writes it from the sermon: the preacher's own name for it when there is one, otherwise the main point. |
| The passage | The agent finds it in the transcript. A sermon that draws on many passages is marked topical. |
| The date | `--date`, or a date in the file's name (`2026-03-08 sermon.mp3`, `20260308.wav`). With neither, set it afterward: `uv run kit set latest date 2026-03-08`. The website shows no sermon without a date. |
| The speaker | `--speaker`, or your regular preacher, as `speaker = "Sam Lee"` in `config/take-in.toml`. With neither, the sermon names no one. |

Everything the agent worked out is shown at the pause, so it can be corrected before it goes out.

**A sermon can have no speaker.** Maybe nobody knows who it was, or the church would rather not say. Then nothing names anyone: not the
card, not the summary, not the posts, not the website. To add a name later: `uv run kit set latest speaker "Sam Lee"`.

**Recordings are told apart by what is in them,** not by their names. A recorder that calls every week's file "Sunday service.mp3"
begins a new sermon each week, and the same file handed over twice updates its own sermon.

**A recording made with an AI voice** has to be marked as one: [Posting your sermons](publishing.md#ai-generated-or-altered-recordings).

A whole folder of files: [Put years of old recordings online](old-recordings.md).

## The first week

Do the first real week together with someone from the church. Post as unlisted or
private first, if the site allows it, and write down any problems in `agent/hurdles.md`.
[Posting your sermons](publishing.md) explains what to expect on each site.

## Make it yours

- **New artwork each week, or the same design:** `uv run kit design way card weekly` or `template`
  ([Your church's look](design-language.md#which-way-for-each-item)). Normally it's new each week, which needs an agent that
  can make or find pictures. It starts from your church's look and remembers what you've said about earlier ones. With one design, ChurchKit fills it in, and nobody has to check new artwork each week. The card is still part of what you approve before the sermon is posted.
- **To do it all without an agent's writing,** set `answered_by = "gemini"` in
  `config/read-transcript.toml` and `config/write-posts.toml`, and run `uv run kit design way card template`. `go` then does those steps too
  ([Settings](settings.md)).
- **If you record the whole service,** set `whole_service = true` on the `read` step, so it finds where the
  sermon starts and ends. Then add a step with the tool `cut-recording` after it and
  before the volume step. [A sermon video from your live stream](from-a-live-stream.md) shows
  both. They work the same way on a recording you send in.
- **To post video on Spotify instead of audio,** set `send = "video"` in
  `config/spotify.toml`. Spotify refuses a video if its key frames are 15 seconds or
  more apart. `make-video` puts one every 10 seconds (its setting `keyframe_seconds`).
- **To write differently for one place,** use `per_place` in `config/write-posts.toml`.
- **To add something ChurchKit doesn't do,** like filing the recording in your church's
  archive, see [Build your own](custom.md).
- **To stop approving each one,** once you trust the results, delete the `approve` step and take it
  out of each `after`. Or move it, so only the posts wait for approval.
- **For anything else,** see [Your own flow](your-own-flow.md).
