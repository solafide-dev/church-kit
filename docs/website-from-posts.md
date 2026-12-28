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

## What happens, and who does it

| Step | What it does | Who |
| --- | --- | --- |
| `import` | Reads the podcast feed (or the YouTube playlist or channel) and starts a sermon for each one, with its title, date, speaker, passage and picture. | Code |
| `fetch` | Downloads the recording, so it can be transcribed. | Code |
| `transcribe` | Transcribes it. | Code |
| `read` | Reads the transcript, writes a summary, picks topics, finds the passage and cleans up the title. | The agent, or Gemini |
| `publish` | Saves your files. The website updates a few minutes later. | Code |

The website plays each sermon from your podcast host or from YouTube.

## What you need

- **Your sermons online:** a podcast with an RSS feed (Spotify for Creators, Buzzsprout,
  Subsplash and most other hosts give you one), or a YouTube playlist or channel of
  sermons.
- **ChurchKit,** set up for your church. See [Start here](start.md), or
  [Set up by yourself](by-yourself.md).
- **A computer to transcribe on.** Any computer works, and a graphics card makes it much
  faster. Do two or three sermons first to see how long they take.
- **Something to write the summaries:** your agent, or a free Gemini key
  ([Settings](settings.md), "Who answers a thinking step").

**A podcast is easier than YouTube.** You can download a podcast from
anywhere. YouTube blocks GitHub and most online servers, so you need a home or office internet connection.

## Set it up

```sh
cp flows/examples/website.toml flows/website.toml
uv sync --extra transcribe        # add --extra gpu on a machine with an NVIDIA card
```

**For a podcast,** save the feed's address:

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
`tool = "import-youtube"`, run `uv sync --extra youtube` too, and
save the address of the playlist or the channel:

```toml
# config/youtube.toml
import_from = "https://www.youtube.com/playlist?list=..."   # or the channel: https://www.youtube.com/@yourchurch
```

**To bring in just one video,** use its address: `uv run kit start FLOW --video https://youtu.be/...`, where the flow begins with `import-youtube` and `import_from` names the church's channel already; or with that address as `import_from`.

If you use the channel, you get all its videos and past livestreams. If you post other things there too, use a playlist of
sermons.

**Name the website** in `config/make-website.toml`. Set its `title`, its `url`, and a link to
your podcast (`listen_label`, `listen_url`). The website is called the
[Sermon Indexer](../tools/make-website/README.md), and it has its own guides for
making it look like your church and putting it online.

```sh
uv run kit flows          # "ready", or what is still needed
uv run kit flows write
uv run kit check
```

## The first sermons

Start with a few, so you can see the whole thing work:

```sh
uv run kit start website --limit 3     # three to begin with
uv run kit go                          # fetch and transcribe them
uv run kit next                        # shows what the agent has to do
```

For a podcast, `--limit 3` takes the three newest episodes. For YouTube, it takes the
first three on the list. A channel lists the newest first, but a
playlist may start with the oldest.

The agent then does each `read` step (`uv run kit do SERMON read`;
[Working with an AI agent](ai-agents.md) shows how). If you've set
`read-transcript` to Gemini, `go` does them.

Look at the result before anyone else does:

```sh
uv run kit make website --quick
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

When it looks right, publish it with `uv run kit setup website`
([Putting it online](../tools/make-website/docs/online.md)), and run `uv run kit go` once more to save everything.

## The rest of your sermons

```sh
uv run kit start website               # every sermon in the feed, playlist or channel
```

Save it (`uv run kit save "Every sermon"`), and every sermon gets a page with its
title, date and player. Then add the transcripts and summaries, as many at a
time as you like:

```sh
uv run kit go --limit 10               # the ten newest that are not finished
```

- **To skip older sermons,** set `since = "2020-01-01"` in the import tool's settings.
- **Time one sermon first,** and multiply by how many you have.
- **You can stop at any time.** Each sermon picks up where it left off.
- **Downloaded recordings stay in `work/`** until you delete them.
  You don't need a sermon's folder after it's finished, and a few hundred
  sermons take up several gigabytes.
- **A long YouTube playlist takes a while.** ChurchKit waits two
  seconds between videos (`pause` in `config/youtube.toml`), so YouTube doesn't block it. Use `--limit 20` on `start` to do the
  first twenty.

## Each week

```sh
uv run kit go --start
```

This looks for new sermons and does everything a program can do. If your agent writes the
summaries, it runs this, does the `read` step, and runs it again. If Gemini does, this one command is all you need, and you can put it on a schedule: [Running it on a schedule](on-a-schedule.md).

## Where details come from

ChurchKit looks for the speaker and the passage in the first lines of each
description, written like this:

```
John Smith - Matthew 12:15-21
Pastor John Smith | Ephesians 6:10-20
```

It also looks for a passage in a YouTube video's title. If it can't find something, it leaves it
blank. The agent can fill in the passage later, if the
preacher names one.

To fix a wrong speaker or passage, use
`uv run kit set SERMON speaker "John Smith"` ([Fixing things](fixing-things.md)). Your
correction stays, even after the next import. It's a good idea to fix the original description too, so the two match.

## Make it yours

- **For sermons that don't have a picture,** add a `make-card` step after `read`, as in
  [Fill the gaps](fill-the-gaps.md).
- **If your titles look like "Sunday Service, June 14,"** and the real title is on the video's
  thumbnail, set `title_from = "picture"` in `config/read-transcript.toml`.
- **To save by hand,** delete the `publish` step, and run `uv run kit save "..."` yourself.
- **To have ChurchKit post your sermons too,** see [Automate the whole week](automate-the-week.md).
  You keep all the sermons you already have.
