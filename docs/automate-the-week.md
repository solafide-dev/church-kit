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
| `take-in` | Begins the sermon with the recording. | A person hands it over |
| `level` | Brings the sound to a steady, standard loudness. | Code |
| `transcribe` | Turns the recording into a transcript of timed sentences. | Code |
| `read` | Reads the transcript: a summary, topics, the passage, a tidy title. | The agent |
| `slide` | Makes the sermon's card: the picture that stands for it. | The agent, or code from the church's own design |
| `subtitles` | Writes a subtitle file from the transcript. | Code |
| `video` | Makes a video of the card over the audio. A recording that is already a video is used as it is. | Code |
| `posts` | Writes the title and words for each place. | The agent |
| `approve` | **A pause.** Someone from the church looks at the title, the summary, the card and the posts. | A person |
| `youtube`, `spotify`, `facebook` | Posts to each place, and brings back the link. | The agent, or code where the way in is a program |
| `publish` | Saves the church's work, and the website shows the sermon some minutes later. | Code |

Leveling and transcribing run side by side, and nothing is posted until the pause has
been passed.

## What you need

- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **A machine that does the work,** with `ffmpeg` installed. An agent's own computer, or
  yours. A graphics card makes transcribing much quicker, and is not needed.
- **Something that can post:** an agent signed in as the church in each place, or, for Facebook, a program
  with the church's own token. [Posting your sermons](publishing.md) explains.
- **A way for the recording to reach the machine:** a shared folder, a message, a form.
  That is the church's to choose.

## Set it up

```sh
cp flows/examples/weekly.toml flows/weekly.toml
uv sync --extra transcribe --extra services      # add --extra gpu on a machine with an NVIDIA card
```

**Make the flow fit.** Open `flows/weekly.toml`. If the church does not post to one of
the three places, delete that place's step, take its name out of `after` on the `publish`
step, and take it out of the list on the `posts` step:

```toml
[steps.posts]
tool = "write-posts"
after = ["read"]
with = { places = ["youtube", "spotify"] }
```

**Give each tool what only the church can.** One small file for each, in `config/`:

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

Each place the sermon goes is a provider, and the church chooses one way in to it: the
agent's own connection, or the place's website. `config/spotify.toml` and
`config/facebook.toml` are the same. The first time the agent posts to a place is a
trial the church sees, and what the agent learns there it writes in the place's notes.
[Posting your sermons](publishing.md) goes through all of it.

Other settings worth a look, all optional: preachers' names as a hint for transcription
(`config/transcribe.toml`), how the sermon's card looks
([Your church's look](design-language.md)), and how the summary refers to the preacher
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

- **`start`** takes in the recording. Only the file is needed. Give what you know with
  it and it is kept as a person's word: `--title "The Good Shepherd"`,
  `--speaker "John Smith"`, `--passage "John 10:1-18"`, `--date 2026-03-08`. With no
  date, this flow takes the most recent Sunday.
- **`go`** levels the sound, transcribes and writes the subtitles. Then it has nothing
  left that a program can do, because the next step is the agent's.
- **`next`** says what is waiting, with the command for each.

Then, in order, with `uv run kit go` between them to let the programs run:

1. **The agent reads the transcript.** `uv run kit do latest read` writes the job; the
   agent writes its answer; the same command again saves it.
   [Working with an AI agent](ai-agents.md) shows this in full. If nobody gave a title,
   the reader writes one here, and the church sees it at the pause.
2. **The agent makes the card:** `uv run kit do latest slide`, with a picture for this sermon. A church that wants the same design
   every week has code fill it instead ([below](#make-it-yours)). Then `uv run kit go` makes the video.
3. **The agent writes the posts:** `uv run kit do latest posts`.
4. **The pause.** The agent shows the person the title, the summary, the card and each
   post's words (`uv run kit show latest` lists them; the card is
   `data/pictures/<id>.jpg`). A wrong title or speaker is put right with
   `uv run kit set latest title "..."`; the card and the video are then to be made
   again (`uv run kit next`), `uv run kit next` says whether the words of the posts are to be written again too, and you show them the new ones. When they say yes:

   ```sh
   uv run kit pass latest approve --by "the pastor" --note "by email"
   ```

5. **The agent posts** to each place: `uv run kit do latest youtube`, and so on. Each job
   says exactly what to upload and what to hand back.
6. `uv run kit go` saves the work. A few minutes later the sermon's page is live, which
   `uv run kit show latest` tells you.

An agent working alone does all of this itself, and comes to a person only at the pause.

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

## What a person does

- Hands over the recording.
- Says yes at the pause, in whatever way the church chose: in the chat, or by replying
  to an email ([Posting your sermons](publishing.md), "Approval by email").

## The first week

Do the first real week with the person watching. Post to each place as unlisted or
private first where the place allows it, and write what you find in `agent/hurdles.md`.
What to expect at each place is in [Posting your sermons](publishing.md).

## Make it yours

- **A new card each week, or one design for every week:** `uv run kit design way card weekly` or `template`
  ([Your church's look](design-language.md#which-way-for-each-item)). A new one, which is how it comes, needs an agent that
  can make or find pictures. It starts from the church's look and writes down what is said about each, so that the next is closer to
  what the church likes. With one design, code fills it, and nobody has to look at each.
- **No agent for the thinking steps:** set `answered_by = "gemini"` in
  `config/read-transcript.toml` and `config/write-posts.toml`, and `uv run kit design way card template`, and `go` does them too
  ([Settings](settings.md)).
- **The recording is the whole service:** add the steps that find and cut out the
  sermon. Set `whole_service = true` on the `read` step, so that it finds where the
  sermon begins and ends, and add a step with the tool `cut-recording` after it and
  before leveling. [A sermon video from your live stream](from-a-live-stream.md) shows
  both steps; they work the same on a recording that was handed over.
- **Video on Spotify as well as sound:** `send = "video"` in
  `config/spotify.toml`. Spotify refuses a video whose key frames are 15 seconds or
  more apart; `make-video` puts one every 10 seconds (its setting `keyframe_seconds`).
- **Places whose posts should differ:** `per_place` in `config/write-posts.toml` gives
  one place its own voice, its own title pattern, or both.
- **Something the kit has no tool for,** such as filing the recording in the church's
  archive afterwards: [Build your own](custom.md).
- **No pause,** once the church trusts the result: delete the `approve` step and take it
  out of each `after`. Or move it, so that only the posts wait for a yes.
- **Anything else:** [Your own flow](your-own-flow.md).
