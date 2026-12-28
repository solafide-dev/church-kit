# Add it beside what your church already does

You'd like a sermon website, but you're not the person who posts the sermons. Maybe one person records, another uploads, the office writes
the description, and whoever set up the accounts moved away two years ago. It works, and nobody wants you to mess with it.

You don't have to. You can add a sermon website and leave everything else alone:

- **Nobody changes how they post.**
- **You don't need anyone's password.** ChurchKit only reads what the public can already see.
- **It doesn't change anything your church has:** no posts, descriptions, podcast settings or accounts.
- **You can undo it** by deleting two repositories on GitHub. (A repository is a folder that keeps its history.)

## What to say to your agent

> We only want a sermon website, made from what our church already posts. Don't change anything about how we post. Start with three sermons so I can show
> people.

Send this along with the message in [Start here](../../../docs/start.md). If you'd rather do it yourself, the steps are below.

## How it stays out of the way

The website needs information about each sermon, and [ChurchKit](../../../README.md) collects it. ChurchKit
can do a lot more, but here it only does this one job, called the
`website` flow:

| Step | What it does | What it touches |
| --- | --- | --- |
| `import` | Reads your church's public podcast feed or YouTube playlist, and starts a record for each sermon. | It only reads, like a podcast app does. |
| `fetch` | Downloads each recording so it can be transcribed. | It only reads. |
| `transcribe` | Transcribes the recording. | Your computer. |
| `read` | Reads the transcript, writes a summary, and finds the topics and the passage. | Your computer, or your AI agent. |
| `publish` | Saves the sermon information in a private repository on GitHub. GitHub builds the website and puts it in a public one. | Those two repositories, and nothing else. |

All your church's podcast service or YouTube channel sees is one download of each recording, just like any other listener.

## What you need, and what you do not

You need:

- **The address of your church's podcast feed or YouTube playlist.**
  Both are public. The feed's address is on the podcast service's settings page, and most
  podcast directories show it. If you can't find it, ask whoever uploads the sermons
  for "the RSS feed address." It isn't a secret.
- **A free GitHub organization** to hold the files and the website. Name it for your church, so it isn't tied to
  you personally.
- **A computer to do the transcribing,** or an AI agent that has one. Any computer works.
- **Something to write the summaries:** your AI agent, or a free Gemini
  key.

You don't need:

- a login for your podcast, YouTube, Facebook or your church's website;
- anyone to post differently, name files differently or fill out a form;
- your church's web address. The website gets a free address on GitHub. You can use your
  church's own address later if you want to.

## Who to tell

You don't need anybody's login or permission to make this work, because everything it reads
is already public. Tell people anyway before you share it:

- **A pastor or elder.** The website publishes a transcript of every sermon and lets
  people search it. Some churches want to leave certain sermons out
  (see "Leaving a sermon out" below).
- **Whoever posts the sermons.** They should know that the website uses their descriptions.

Show them the website at its GitHub address first. Nobody is likely to find it before you share the
address, and you can take it down any time.

## Set it up

These steps are for doing it by hand. Follow [Set up by yourself](../../../docs/by-yourself.md) until you have
your church's copy of ChurchKit on your computer. Then:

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
`tool = "import-youtube"`, run `uv sync --extra youtube` too, and save the address of the
playlist or the channel:

```toml
# config/youtube.toml
import_from = "https://www.youtube.com/playlist?list=..."
```

A podcast is easier. YouTube blocks downloads from GitHub and most online servers, so you'd have to do YouTube
from a home or office internet connection.

**Name the website:**

```toml
# config/make-website.toml
title = "Grace Community Church Sermons"
url = "https://your-organization.github.io/sermons"     # `kit setup website` writes this one itself
listen_label = "Spotify"
listen_url = "https://open.spotify.com/show/your-show-id"
```

Then check it:

```sh
uv run kit flows          # "ready", or what is still needed
uv run kit flows write
uv run kit check
```

## Start with three sermons

```sh
uv run kit start website --limit 3     # three to begin with
uv run kit go                          # fetch and transcribe them
uv run kit next                        # says the summaries are waiting, and for whom
```

Your agent does each `read` step. If you use a Gemini key, `go` does them
([Settings](../../../docs/settings.md#who-answers-a-thinking-step)). Then look at
the website on your own computer before you show anyone:

```sh
uv run kit make website --quick
uv run python -m http.server -d dist 8000      # then open http://localhost:8000
```

When it looks right, [put it online](online.md) and show the people you told.
[A website from what you already post](../../../docs/website-from-posts.md)
explains how to add the rest of your sermons, a few at a time.

## Each week after that

```sh
uv run kit go --start
```

This checks for new sermons and does everything a program can do.
Run it any time after your sermon usually goes up. If the upload is
late one week, the next run picks it up. If you use a podcast
feed and a Gemini key, it can all run on a schedule by itself
([Running it on a schedule](../../../docs/on-a-schedule.md)).

## When what was posted is not quite right

You can fix a mistake on the website without asking anyone to change what they posted.

**The speaker and the passage** come from the first lines of each description, when they look
like `John Smith - Matthew 12:15-21`. If ChurchKit can't find one, it leaves it blank instead of
guessing. It can also find the passage later in the sermon itself.

**To fix a wrong or missing detail:**

```sh
uv run kit set SERMON title "The Good Shepherd"
uv run kit set SERMON speaker "John Smith"
uv run kit set SERMON passage "John 10:1-18"
```

Your correction stays, even if someone edits the original description later. If you keep fixing the same mistake every week, that's
a good time to mention it to whoever writes the descriptions.

**If your titles look like "Sunday Service, June 14,"** ChurchKit can read the real title from
the video's thumbnail. Set `title_from = "picture"` in `config/read-transcript.toml`.

**If something in the feed isn't a sermon,** like an announcement or a trailer, it still gets a page.
You can leave it out.

## Leaving a sermon out

```sh
uv run kit set SERMON public false       # off the website
uv run kit set SERMON public true        # back again
```

ChurchKit remembers, so the next import won't bring it back. To leave
out everything before a certain day, set `since = "2020-01-01"` in the import tool's
settings.

If someone takes down a sermon where it was posted, leave it out here too, or tell its page not to play
it from there ([Listening and watching](players.md#what-a-page-can-play-from)).

## Keeping it out of people's way as it grows

- **It has its own address.** Your main website doesn't change, so whoever runs it doesn't have to
  install or maintain anything. All it needs is a link to your sermons
  ([Putting it online](online.md)). If they'd like to add the sermon pages to the main website later, they can
  ([Inside the church's own website](inside.md)).
- **It doesn't post anything.** If your church
  wants more help later, talk to the people who post now, and start with
  [Automate the whole week](../../../docs/automate-the-week.md).
- **Someone else can take over.** The settings, the steps and your agent's notes are all saved with your church's files.
- **It belongs to the church.** Make sure at least one other person can sign in to the GitHub organization.

## Undoing it

Delete the website's public repository on GitHub, and the website is gone. If nobody wants the transcripts, delete the private one too.
Nothing else changes, because you never changed anything else.
