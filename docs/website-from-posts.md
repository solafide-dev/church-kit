# A website from what you already post

> "We already post our sermons. We just want people to be able to find them."

Keep posting your sermons to your podcast or YouTube, the way you do now. ChurchKit reads what's there, transcribes each sermon, writes a
summary, and builds a website your church owns. People can search every sermon, browse by book of the Bible, topic or speaker, and click any
sentence to hear it.

## What to say to your agent

> We already post our sermons. Build us a sermon website from them, and don't change how we post. Start with three so I can see how it looks.

You don't have to give anyone your passwords for this, since your podcast and YouTube videos are already public. If someone else at your church
posts the sermons, [Add it beside what your church already does](../tools/make-website/docs/beside-what-you-have.md) is written for you.

---

The rest of this page is for your agent, or for you at a command line.

This is the example flow `website`. Its page, with a picture, is
[flows/examples/website.md](../flows/examples/website.md).

If you are not the person who posts the sermons, and want the website without
disturbing how they are posted, read
[Add it beside what your church already does](../tools/make-website/docs/beside-what-you-have.md)
first. It covers the same set-up from that side.

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Reads the podcast feed (or the YouTube playlist or channel) and begins a sermon for each it finds: title, date, speaker, passage, picture, and where it plays. | Code |
| `fetch` | Downloads the recording into `work/` on the machine doing the work, so it can be transcribed. | Code |
| `transcribe` | Turns it into a transcript of timed sentences. | Code |
| `read` | Reads the transcript: a summary, topics, the passage, a tidy title. | The agent, or Gemini |
| `publish` | Saves the church's work, and the website shows it some minutes later. | Code |

The website plays each sermon from your podcast host or from YouTube.

## What you need

- **Your sermons online:** a podcast with an RSS feed (Spotify for Creators, Buzzsprout,
  Subsplash and most other hosts give you one), or a YouTube playlist or channel of
  sermons.
- **The church's copy of the kit,** set up: [Start here](start.md) with an agent, or
  [Set up by yourself](by-yourself.md).
- **A machine to transcribe on.** Any computer works. With a graphics card it is much
  quicker. Do two or three sermons first, and see how long they take on yours.
- **Something to read each transcript:** the agent you already use, or a free Gemini key
  ([Settings](settings.md), "Who answers a thinking step").

**A podcast feed is the easier of the two.** It can be read and downloaded from
anywhere. YouTube refuses requests for a video's details and its audio from GitHub and
other hosted servers, so YouTube has to be worked on from a home or office connection.

## Set it up

```sh
cp flows/examples/website.toml flows/website.toml
uv sync --extra transcribe        # add --extra gpu on a machine with an NVIDIA card
```

Sermons come in through a [provider](providers-and-ways-in.md): `podcast` reads a
feed, and `youtube` reads a playlist or a channel. Where they come from is the
provider's setting; what the import makes of each one is the tool's.

**For a podcast,** give the feed's address to the provider `podcast`:

```toml
# config/podcast.toml
feed = "https://example.org/your-feed.xml"
```

```toml
# config/import-podcast.toml
# For a church with one regular preacher, when the episodes do not name one:
speaker = "John Smith"
```

**For YouTube,** change the first step of `flows/website.toml` to
`tool = "import-youtube"`, run `uv sync --extra youtube` as well (it installs yt-dlp,
the program the provider reads YouTube with; there is no account to sign in to), and
give the playlist or the channel:

```toml
# config/youtube.toml
import_from = "https://www.youtube.com/playlist?list=..."   # or the channel: https://www.youtube.com/@yourchurch
```

**One video alone** is brought in by its own address: `uv run kit start FLOW --video https://youtu.be/...`, where the flow begins with `import-youtube` and `import_from` names the church's channel already; or with that address as `import_from`.

A channel brings in its videos and its past live streams. A playlist of sermons alone
is better where the channel holds other things too.

**Name the website** in `config/make-website.toml`: its `title`, its `url`, and where
people follow your sermons (`listen_label`, `listen_url`). The website is the
[Sermon Indexer](../tools/make-website/README.md), which has guides of its own for
making it look like your church and putting it online.

```sh
uv run kit flows          # "ready", or what is still needed
uv run kit flows write
uv run kit check
```

## The first sermons

Start with a few, so you can see the whole thing work before the back catalog:

```sh
uv run kit start website --limit 3     # three to begin with
uv run kit go                          # fetch and transcribe them
uv run kit next                        # the reading is waiting
```

From a podcast, `--limit 3` takes the three newest episodes. From YouTube it takes the
first three in the order YouTube lists them: a channel lists its newest first, a
playlist in its own order, which may be the oldest.

The agent then does each `read` step (`uv run kit do SERMON read`;
[Working with an AI agent](ai-agents.md) shows how), or `go` does them itself when
`read-transcript` is set to Gemini.

Look at the result before anyone else does:

```sh
uv run kit make website --quick
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

When it looks right, give the website its place (`uv run kit setup website`:
[Putting it online](../tools/make-website/docs/online.md)), and `uv run kit go` once more saves what is done.

## The rest of the back catalog

```sh
uv run kit start website               # every sermon in the feed, playlist or channel
```

Every sermon is now here, and as soon as that is saved (`uv run kit save "Every sermon"`), each has a page with its
title, its date and its player. The transcripts and summaries then fill in, as many at a
time as you like:

```sh
uv run kit go --limit 10               # the ten newest that are not finished
```

- **Not everything?** `since = "2020-01-01"` in the import tool's settings leaves out
  whatever was posted before that day.
- **Time one first.** Multiply by how many there are, and tell whoever is waiting.
- **It can stop and start.** Each sermon picks up where it left off, and a step that is
  done is never done again.
- **Downloaded recordings stay in `work/`,** one folder a sermon, until you delete them.
  Once a sermon has finished the flow its folder is no longer needed, and a few hundred
  sermons are several gigabytes.
- **A long YouTube playlist takes a while to import:** each new video is looked up two
  seconds apart (`pause` in `config/youtube.toml`), so that YouTube does not refuse. `--limit 20` on `start` takes the
  first twenty.

## Each week

```sh
uv run kit go --start
```

It looks for new sermons, then does everything a program can do. With an agent doing the
reading, the agent runs this, does the `read` step, and runs it again. With Gemini doing
the reading, this one command is the whole week, and it can be put on a schedule so that
nobody runs it at all: [Running it on a schedule](on-a-schedule.md).

## Where details come from

The kit reads the speaker and the passage from the first lines of each episode's or
video's description, in forms like these:

```
John Smith - Matthew 12:15-21
Pastor John Smith | Ephesians 6:10-20
```

A passage named in a YouTube video's title is read too. What it cannot find it leaves
empty, and the reading step fills in the passage from the sermon itself when the
preacher names one.

A wrong speaker or passage is put right with
`uv run kit set SERMON speaker "John Smith"` ([Fixing things](fixing-things.md)). A
person's word is never overwritten by a later import. Correcting the description where
you posted it is worth doing as well, so the two agree.

## Make it yours

- **Pictures for sermons that have none:** add a `make-card` step after `read`, as in
  [Fill the gaps](fill-the-gaps.md).
- **Titles like "Sunday Service, June 14":** when the real title is on the video's
  thumbnail, set `title_from = "picture"` in `config/read-transcript.toml`.
- **You save by hand:** delete the `publish` step, and run `uv run kit save "..."` yourself.
- **Taking over the posting too:** that is [Automate the whole week](automate-the-week.md).
  The sermons already here stay as they are.
