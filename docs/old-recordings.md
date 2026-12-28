# Put years of old recordings online

> "We have twenty years of sermons on a hard drive."

ChurchKit can turn a folder of old recordings into sermons that people can find and play. It evens out the volume, transcribes each one, writes
a summary, makes artwork and a video, and posts it. Then every sermon can be searched on your website.

## What to say to your agent

> I have a folder of old sermon recordings. Start with three and show me how they turn out. Tell me how long the rest will take, and then do them a few
> at a time.

**Look at the file names first.** Your agent can read the date, title and speaker from names like "2009-04-12 He Is Risen - John Smith.mp3." If a
name doesn't have a date, someone will have to supply it.

---

The rest of this page is for your agent, or for you at a command line.

This is the example flow `archive`. Its page, with a picture, is
[flows/examples/archive.md](../flows/examples/archive.md).

If your old sermons are already on a podcast or YouTube, see
[A website from what you already post](website-from-posts.md) instead.

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Starts a sermon for each recording in the folder. It reads the date and title from the file name, and the speaker and passage if they're there. | Code |
| `level` | Evens out the volume. | Code |
| `transcribe` | Transcribes the recording. | Code |
| `read` | Reads the transcript, writes a summary, picks topics, finds the passage and cleans up the title. | The agent, or Gemini |
| `slide` | Makes the sermon's card (its artwork). | Code |
| `video` | Makes a video that shows the card while the audio plays. | Code |
| `posts` | Writes the title and description. | The agent, or Gemini |
| `post` | Posts it to YouTube and saves the link. | The agent |
| `publish` | Saves your files. The website updates a few minutes later. | Code |

**Why post them?** Your website plays each sermon from the place you post it. Without a post, people can only
read the transcript. If your audio files are already on your own web server, you don't have to post them. Tell ChurchKit where they are:
`uv run kit set SERMON media '{"at": "our-server", "kind": "audio", "file_url": "https://media.example.org/2019-04-21.mp3"}'`. The example posts to YouTube, which is free and doesn't limit how many videos you can have. To use Spotify instead, set `place = "spotify"` on the `post` step,
and use `"spotify"` in the `posts` step.

## What you need

- **The recordings on the computer that does the work,** or on a drive that's plugged into it.
  ChurchKit copies each one, so your originals don't change. Do a few at a time
  (`--limit 10`), so the copies and the videos don't fill up the disk. See [Saving the church's work](saving.md), "Recordings stay on the
  machine".
- **File names with a date in them.** ChurchKit can't figure out the date
  from the recording. If a file name has no date, it lists the file and skips it.
- **ChurchKit,** set up for your church. See [Start here](start.md), or
  [Set up by yourself](by-yourself.md).
- **`ffmpeg`, and time.** For each hour of preaching, transcribing takes a while (a graphics card makes it much faster), evening out the volume takes a few minutes, and making the video takes 10 to 40 minutes.
  Do two or three first to see how long they take.
- **An agent that can post,** signed in as the church.
  [Posting your sermons](publishing.md) explains.

## Set it up

```sh
cp flows/examples/archive.toml flows/archive.toml
uv sync --extra transcribe --extra services      # add --extra gpu on a machine with an NVIDIA card
```

**Describe your file names.** Write the pattern with the words `{date}`,
`{title}`, `{speaker}` and `{passage}`, and whatever comes between them:

```toml
# config/import-archive.toml
name_pattern = "{date} - {title} - {speaker}"
date_format = "%Y-%m-%d"
speaker = "John Smith"        # for files that name no one
```

| A file named | Pattern | Date format |
| --- | --- | --- |
| `2019-04-21 - He Is Risen.mp3` | `{date} - {title}` | `%Y-%m-%d` |
| `2019-04-21 - He Is Risen - John Smith.mp3` | `{date} - {title} - {speaker}` | `%Y-%m-%d` |
| `04-21-19 He Is Risen.mp3` | `{date} {title}` | `%m-%d-%y` |
| `John Smith - Luke 24.1-12 - 2019.04.21.wav` | `{speaker} - {passage} - {date}` | `%Y.%m.%d` |

Underscores count as spaces. File names can't have a colon, so ChurchKit reads `Luke 24.1-12` and
`Luke 24_1-12` as Luke 24:1-12. The spaces around a hyphen matter: ` - ` separates the parts of a name, but the hyphen in "Spirit-Filled" or "24.1-12"
doesn't.

If a file doesn't match the pattern, ChurchKit still brings it in if the name has a date that starts with the year.
It doesn't add a speaker, not even the one in `speaker`. `start` lists these files, so you can
add the speaker yourself: `uv run kit set SERMON speaker "..."`.

**Choose how to post,** as in
[Automate the whole week](automate-the-week.md): `way` in `config/youtube.toml`.

```sh
uv run kit flows
uv run kit flows write
uv run kit check
```

## Work through it a batch at a time

```sh
uv run kit start archive --folder "D:\Sermons" --limit 10    # the ten oldest
uv run kit go
uv run kit next
```

- **`start`** lists what it brought in, and any file it skipped because the name has
  no date. It looks in folders inside the folder, too. Run it again for the next ten. It never brings in the same
  recording twice.
- **`go`** evens out the volume and transcribes. After the agent writes the summaries, it makes the cards and the
  videos.
- **The agent** writes each summary and each post, and posts the sermon. If you've set
  `read-transcript` and `write-posts` to Gemini, the agent only has to
  post.

**Do three first.** Look at the titles, the summaries and the cards with someone from
the church before you do the rest. Then time one batch to see how long all of them
will take.

**Titles.** If the file name has a title, ChurchKit uses it. If not, the sermon
waits for someone to add one (`uv run kit set SERMON title "..."`). To have the agent
write titles instead, put `with = { title_when_missing = "write" }` on
the `read` step, and add a pause after it so someone can check them before
anything is posted.

## The first few

Do the first few together with someone from the church, and keep
`visibility = "unlisted"` in `config/youtube.toml` until they've seen
them. Write down any problems in `agent/hurdles.md`.

## Make it yours

- **Old videos** work too. `make-video` uses a recording that's
  already a video.
- **If the recordings are whole services,** add the steps that find and cut out the sermon,
  from [A sermon video from your live stream](from-a-live-stream.md).
- **To approve each batch,** add a pause before `post`.
- **For captions,** add a `make-subtitles` step after `transcribe`, and make `post` come
  after it.
- **For anything else,** see [Your own flow](your-own-flow.md).
