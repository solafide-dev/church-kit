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

If your old sermons are already on a podcast or YouTube, this is not the page: read
[A website from what you already post](website-from-posts.md).

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Begins a sermon for each recording in the folder, reading the date, the title, and the speaker and passage where they are there, from each file's name. | Code |
| `level` | Brings the sound to a steady, standard loudness. | Code |
| `transcribe` | Turns the recording into a transcript of timed sentences. | Code |
| `read` | Reads the transcript: a summary, topics, the passage, a tidy title. | The agent, or Gemini |
| `slide` | Draws the sermon's card, the picture that stands for it. | Code |
| `video` | Makes a video of the card over the audio. | Code |
| `posts` | Writes the title and description for where it is posted. | The agent, or Gemini |
| `post` | Posts it to YouTube and brings back the link. | The agent |
| `publish` | Saves the church's work, and the website shows the sermon some minutes later. | Code |

**Why it is posted somewhere.** The website plays each sermon from where the church posted it. An old recording that
is only transcribed is on the website to be read; posting it gives its page a player. A church that has its sound
files on a server of its own can say that instead, and needs to post nothing:
`uv run kit set SERMON media '{"at": "our-server", "kind": "audio", "file_url": "https://media.example.org/2019-04-21.mp3"}'`. The example posts to YouTube, which is free and has no limit on how
much a channel holds. Spotify works as well: give the `post` step `place = "spotify"`,
and write for the place `"spotify"` in the `posts` step.

## What you need

- **The recordings on the machine that does the work,** or on a disk plugged into it.
  Each one taken in is copied into the kit's working folder, so the originals can be
  moved or changed without changing what the kit works on. A batch at a time
  (`--limit 10`) keeps the copies, and the videos made from them, to a size the disk
  can hold. See [Saving the church's work](saving.md), "Recordings stay on the
  machine".
- **File names that hold a date.** The date is the one thing the kit cannot work out
  from the sound. A file with no date in its name is listed and left alone.
- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **`ffmpeg`, and time.** Each hour of preaching takes a while to transcribe, much less with
  a graphics card than without one, a few minutes to level, and 10 to 40 minutes to make into a
  video. Do two or three first, and see how long they take on your machine.
- **An agent that can post,** signed in as the church.
  [Posting your sermons](publishing.md) explains.

## Set it up

```sh
cp flows/examples/archive.toml flows/archive.toml
uv sync --extra transcribe --extra services      # add --extra gpu on a machine with an NVIDIA card
```

**Tell the kit how the files are named.** Write the pattern with the words `{date}`,
`{title}`, `{speaker}` and `{passage}`, and whatever sits between them:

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

Underscores are read as spaces. A file name cannot hold a colon, so `Luke 24.1-12` and
`Luke 24_1-12` are read as Luke 24:1-12. A file that does not fit the pattern is still
taken in if its name holds a date written year first, with what can be read of its title.
It is never given a speaker, not even the one in `speaker`, and `start` lists it, so that a
person can say who preached: `uv run kit set SERMON speaker "..."`. Spaces round a hyphen
matter: ` - ` divides the parts of a name, and the hyphen in "Spirit-Filled" or "24.1-12"
does not.

**Choose the way in to the place,** as in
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

- **`start`** lists what it took in, and any file it left alone because its name holds
  no date. Folders inside the folder are read too. Run it again for the next ten; a
  recording that was taken in before is not taken in twice.
- **`go`** levels and transcribes, and after the reading, draws the cards and makes the
  videos.
- **The agent** reads each transcript, writes each post, and posts. With
  `read-transcript` and `write-posts` set to Gemini, only the posting is left to the
  agent.

**Do three first.** Look at the titles, the summaries and the cards with someone from
the church before doing the rest. Then time one batch and work out how long the whole
archive will take.

**Titles.** Where a file's name gave a title, it is kept. Where it gave none, the sermon
waits for a person to give one (`uv run kit set SERMON title "..."`). To have the reader
write titles from the sermons instead, put `with = { title_when_missing = "write" }` on
the `read` step, and add a pause after it so someone from the church sees them before
anything is posted.

## The first few

Start with a handful, with the person watching, and with
`visibility = "unlisted"` in `config/youtube.toml` until they have seen the first
ones. Write what you find in `agent/hurdles.md`.

## Make it yours

- **Old video recordings:** they work as they are. `make-video` uses a recording that is
  already a video as the sermon's video.
- **The recordings are whole services:** add the steps that find and cut out the sermon,
  from [A sermon video from your live stream](from-a-live-stream.md).
- **The church says yes to each batch:** add a pause before `post`.
- **Subtitles:** add a `make-subtitles` step after `transcribe`, and make `post` come
  after it.
- **Anything else:** [Your own flow](your-own-flow.md).
