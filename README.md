# ChurchKit

A free kit that lets an AI agent do the work around a church's ministry that nobody has
the hours for, and do it the same way every week. For the sermon: take in the recording,
level the sound, transcribe it, summarize it, make a slide and a video, post it where the
church posts, and build a searchable website of every sermon the church has. For the
service: keep its order of songs, readings and prayers, and make the bulletin and the
presentation from it.

It is designed for an AI agent to run. It runs just as well from a person's keyboard or
a schedule, and it works for one part of the week or all of it. Everything the church's
work depends on is kept as plain files in a repository the church owns, so the church
can change agents, or do without one, and lose nothing.

ChurchKit is a free product of [solafide.dev](https://solafide.dev). It was called
Sermon Kit until version 0.5. It has three parts:

- **The kit**: how an agent works here, the flows that say what is done in what order,
  and the **providers**, which are the outside systems the work reaches (GitHub,
  YouTube, Spotify, Facebook, Google Drive, email, a language model, a church
  management system) and every way of getting in to each.
- **What the kit keeps**, and the tasks and tools that work on it: **sermons**, taken from
  a recording to everywhere they go; **orders of service**; and anything of the church's own
  that it does the same work for each time.
- **Products** made from that data. The first is the
  **[Sermon Indexer](tools/make-website/README.md)**, the sermon website, which has
  guides of its own.

## Who is this for?

### "I want to automate every part of my weekly sermon publishing."

Someone hands over Sunday's recording, and that is all they do. It is levelled,
transcribed and summarized; a slide, a video, subtitles and the words for each post are
made; someone from the church says yes; and it goes up everywhere the church posts and
onto the sermon website.

Read [Automate the whole week](docs/automate-the-week.md). If the recording is dropped
into the church's Google Drive, read [The week from a Drive folder](docs/from-drive.md).

### "I have a sermon's recording, and nothing else."

One file, with no title, speaker or passage written down. The kit works them out from
the sermon itself, makes the slide, the video and the posts, and after someone from the
church says yes it goes up on YouTube, the podcast and the website.

Read [One recording, with nothing else known](docs/from-a-file.md).

### "I already post my sermons, and want the website and the other tools."

Keep posting the way you do now. Each sermon on your podcast or your YouTube playlist
gets a transcript, a summary and topics, and a page on a website where people can search
every word your church has preached.

Read [A website from what you already post](docs/website-from-posts.md). If the website
is all you are after, start at the [Sermon Indexer](tools/make-website/README.md).

### "We live stream, and I want a clean sermon video out of the stream."

The sermon is found inside the stream of the whole service, cut out, levelled, and posted
as a video of its own with a slide and subtitles. The stream can then be hidden.

Read [A sermon video out of the live stream](docs/from-a-live-stream.md).

### "I have a podcast, and want to start posting video too."

Each episode gets a slide, becomes a video with subtitles, and is posted to YouTube as
well. The podcast carries on as it is.

Read [A podcast that posts video too](docs/podcast-to-video.md).

### "I have years of old recordings I want online."

A folder of recordings on a disk becomes sermons with transcripts, summaries, slides and
videos, posted and searchable, a batch at a time.

Read [Years of old recordings, put online](docs/old-recordings.md).

### "My sermons are already here, but some are missing transcripts, summaries or pictures."

Each sermon gets only what it lacks. Nothing that is already there is done again.

Read [Fill the gaps](docs/fill-the-gaps.md).

### "We know on Tuesday who is preaching. Why wait for the recording?"

A sermon begins at its date. The slide is made when the title comes, the transcript when the
recording does, and the kit says what is still to be asked for.

Read [Early in the week](docs/early-in-the-week.md).

### And so much more.

Those are starting points, not a menu. Each is a short file that lists steps, and
every step names a tool. Take a step out, put one in, add a pause for a person, or tell
the kit what you want to end with and have it draft the steps for you.

Read [Your own flow](docs/your-own-flow.md).

And when the kit has no tool for something your church does, your church or its agent
makes one, in the kit's own formats: a tool, a job, something new to keep about each
sermon, a rule every sermon must pass.

Read [Make your own](docs/custom.md).

### "I want the bulletin and the slides for Sunday's service made for me."

The order of service is read from ChurchTrac, or given by a person, and the bulletin and the
presentation are made from it. The sermon's title, passage and
speaker can be taken from it too.

Read [Orders of service](docs/orders-of-service.md).

### "There is other work I want my agent to do for the church."

A reminder to whoever preaches next, a rota, a change to the church's own website when
an elder asks. A flow can run for the church as a whole and not on a sermon, and a
provider gives the agent a described way in to whatever system the work is in.

Read [Providers and ways in](docs/providers-and-ways-in.md) and [Flows](docs/flows.md).

**[Just take me to the documentation.](#the-documentation)**

## How it works, in a minute

- **A flow is the church's job, written down.** It is one file a person can read and a
  program can follow, with each step and the tool that does it. A step is done as soon as
  what it needs is there, on whatever day that is, and done again when what it shows has
  changed. The kit draws a picture of it. Most flows work on a sermon; a flow can also work
  on an order of service, or run for the church as a whole.
- **A tool does one step.** Some tools are programs. Some are jobs for the agent,
  written out so that any agent does them the same way. Some are a person handing
  something over.
- **A provider is an outside system and the ways in to it.** A tool that posts a
  sermon knows what is to be posted, and one that brings sermons in knows what a post
  says about its sermon; the YouTube provider knows how to get in to YouTube, both
  ways. A church chooses one way in for each provider when it is set up: a program
  with a key, the agent's own connection, or the website. When that way fails, the
  agent repairs it, or falls back to another the church set up, and says so.
- **The sermon's data is the heart of the sermon work.** Each sermon has one small file
  that holds everything known about it: its title, date, speaker and passage, its
  summary and topics, where it is posted, and a note of what filled in each of those.
  A task is one job done on a sermon, or on another thing the kit keeps, with a contract: what it needs and what it hands
  back.
- **Things are made from the data, and sent.** The website, a bulletin or a video is made
  from what the church keeps, and taken to where it is needed. Making never changes the data.
- **A church makes its own.** Types, pieces, tasks, tools, providers and checks of the
  church's own live in `custom/`, beside the kit's and in the same formats.

Nothing in the kit runs by itself. An agent, a person or a schedule runs
`uv run kit go`, which does every step a program can do, and `uv run kit next`, which
says what is waiting and for whom. [How it fits together](docs/how-it-works.md) has the
whole picture.

## The documentation

The same guides are published at
[solafide.dev/church-kit](https://solafide.dev/church-kit/). The website's guides are
the [Sermon Indexer's](tools/make-website/README.md), published at
[solafide.dev/sermon-indexer](https://solafide.dev/sermon-indexer/).

### Setting up

| Guide | What it covers |
| --- | --- |
| [Start here](docs/start.md) | One message to give an AI agent, and the whole set-up procedure the agent follows with you. No technical knowledge needed. |
| [Set up by yourself](docs/by-yourself.md) | The same set-up done by hand, for someone at home with a terminal. |

### The kit

| Guide | What it covers |
| --- | --- |
| [How it fits together](docs/how-it-works.md) | Flows, tools, providers, the data, making and sending, who does which work, and the commands. |
| [Flows](docs/flows.md) | The flow file, every key in it, what a step waits for, what happens when something changes, and flows that run for the church as a whole. |
| [Data types](docs/data-types.md) | What a flow can work on: sermons, orders of service, and something of the church's own. |
| [Providers and ways in](docs/providers-and-ways-in.md) | The outside systems the work reaches, choosing a way in to each, what happens when one fails, telling and asking the church, and who may ask the agent for what. |
| [Saving the church's work](docs/saving.md) | Getting what changed to the church's repository: by `git push`, by a token, or by the agent's own connection. |
| [Settings](docs/settings.md) | `church.toml`, each tool's and provider's settings in `config/`, shaping what an agent is asked, files in `resources/`, and keys. |
| [Working with an AI agent](docs/ai-agents.md) | Which work needs an agent, how an agent does one of the kit's jobs, and what to ask of it. |
| [Running it on a schedule](docs/on-a-schedule.md) | Starting the work with GitHub, a scheduler on your own computer, or an agent's own schedule. |
| [Make your own](docs/custom.md) | Types and pieces of data, tasks, tools, providers and checks of the church's own, for what the kit does not do or does differently from how your church needs it. |
| [Updating](docs/updating.md) | Picking up a newer version of the kit, and moving a church from an earlier one. |

### What the kit connects to

Every outside system the kit reaches, grouped by what it gives, each with a page: which
way in to choose, what to have ready, what to ask your agent to do, and what only a
person can do.

| Guide | What it covers |
| --- | --- |
| [The providers](docs/providers.md) | Every provider, grouped by what it gives, with what each offers. |
| [Facebook](docs/providers/facebook.md) | **Publishing.** Posting to the church's Page with a token that belongs to the church and never expires, set up with a Meta system user, click by click. |
| [YouTube](docs/providers/youtube.md) | **Publishing, Importing.** Posting to the church's channel in YouTube Studio, and bringing in sermons already posted there. The altered-content question. |
| [Spotify](docs/providers/spotify.md) | **Publishing.** Episodes on Spotify for Creators, confirming the account, and the show's feed, which turns on after the first episode. |
| [A podcast's feed](docs/providers/podcast.md) | **Importing.** Bringing in sermons from any podcast through its public feed. |
| [Google Drive](docs/providers/drive.md) | **Storage.** Taking recordings from the church's Drive folder, and moving them when done, by a small script in the church's own account. |
| [GitHub](docs/providers/github.md) | **Repository.** Saving the church's work with a token for its one repository, and the routes that do not work for an agent. |
| [GitHub Pages](docs/providers/github-pages.md) | **Sending what was made.** The website, served free from a public repository of its own that holds the finished pages alone. One command sets it up. |
| [A folder](docs/providers/folder.md) | **Sending what was made.** A bulletin or any other file, copied into a folder this machine can reach. |
| [ChurchTrac](docs/providers/churchtrac.md) | **Service planning.** Reading the order of service and the words of its songs, and changing nothing there. |
| [Email](docs/providers/email.md) | **Notifying.** Telling and asking the church by email, and who may ask the agent for things. |
| [The agent's own chat](docs/providers/chat.md) | **Notifying.** The conversation the church already has with its agent. |
| [The church's agent](docs/providers/agent.md) | **Answering.** The agent running the kit does the thinking steps itself. What the kit uses unless the church chooses otherwise; nothing to set up. |
| [Google Gemini](docs/providers/gemini.md) | **Answering.** Optional. A free language model that does chosen thinking steps in the agent's place, for a church that wants them done without its agent. |

### Services

| Guide | What it covers |
| --- | --- |
| [Orders of service](docs/orders-of-service.md) | A service's songs, readings and prayers kept as data, from ChurchTrac or from a person, and the bulletin and the presentation made from it. |
| [Make a bulletin](docs/bulletin.md) | From settings alone to templates of your own, on any paper, flat, folded or cut. |

### Sermons: ways to use it

| Guide | What it covers |
| --- | --- |
| [Automate the whole week](docs/automate-the-week.md) | One recording handed over; everything else done, approved and posted. |
| [Early in the week](docs/early-in-the-week.md) | Beginning a sermon at its date, so that each job is done as soon as what it needs is there, and what to ask people for. |
| [The week from a Drive folder](docs/from-drive.md) | The same week, starting from the newest recording in the church's Google Drive folder and ending by moving it to the done folder. |
| [One recording, with nothing else known](docs/from-a-file.md) | A single file with no title, speaker or passage: the kit works them out, and it is approved and posted. Sermons with no speaker. |
| [A website from what you already post](docs/website-from-posts.md) | A searchable sermon website from a podcast feed or a YouTube playlist, with nothing about your posting changed. |
| [A sermon video out of the live stream](docs/from-a-live-stream.md) | Finding the sermon in a stream of the whole service, cutting it out and posting it by itself. |
| [A podcast that posts video too](docs/podcast-to-video.md) | A slide and a video for each podcast episode, posted to YouTube. |
| [Years of old recordings, put online](docs/old-recordings.md) | A folder of old recordings turned into posted, searchable sermons. |
| [Fill the gaps](docs/fill-the-gaps.md) | Giving sermons that are already in the data the transcript, summary or picture they lack. |
| [Your own flow](docs/your-own-flow.md) | Changing a flow, drafting one from what you want to end with, adding pauses for people, and beginning a sermon before it is preached. |

### Sermons: the details

| Guide | What it covers |
| --- | --- |
| [Pieces and tasks](docs/tasks.md) | Every piece of data and every task's contract. |
| [The tools](docs/tools.md) | Every tool: what it does, where it works best, what it costs, its settings and its set-up. |
| [Posting to places](docs/publishing.md) | Posting a sermon to YouTube, Spotify and Facebook through their providers, the trial post, and approval before anything goes out. |
| [The data format](docs/data-format.md) | The sermon files, for anyone writing a tool or an agent that reads or adds to them. |
| [Checks](docs/checks.md) | The rules every sermon is held to before the website is published, and the checks a church can turn on. |
| [Fixing things](docs/fixing-things.md) | Correcting a title, speaker, passage, summary or transcript; hiding a sermon; doing a step again; topics. |

## What is in your copy

A church forks this repository. Its copy holds:

| Path | What it is |
| --- | --- |
| `church.toml` | Who the church is, and how its pages and pictures look. |
| `config/` | The church's settings: one small file for each tool and each provider it uses. |
| `flows/` | The church's flows, and the examples that come with the kit. |
| `data/` | What the kit keeps in the repository: one record for each sermon, with transcripts and pictures beside them, and records of the church's own types. |
| `resources/` | Files a tool's settings point at, such as a slide background, and the agent's own notes on each provider. |
| `branding/` | The church's logo, icons and any styling of its own for the website. |
| `agent/` | What the church's AI agent has learned and decided, so another agent can take over. |
| `custom/` | What the church has made for itself: types, pieces, tasks, tools, providers and checks. |
| `tools/` | The kit's tools. |
| `providers/` | The kit's providers: the outside systems, and the ways in to each. |
| `checks/` | The kit's checks: rules a church can turn on. |
| `contracts/`, `kit/` | The contracts and the code that reads them. A church does not change these, or `tools/`, `providers/` and `checks/`. |
| `docs/` | These guides. |
| `AGENTS.md` | Standing instructions for an AI agent working in the repository. |
| `CHANGELOG.md` | What changed in each version, and what to do when updating. |

Recordings and orders of service are never kept in the repository. They stay in `work/` on
the machine doing the work, and a recording plays from wherever the church posted it. Nothing private is kept in it
either: it is public.

## What it costs

The kit is free, and it is built so that what surrounds it costs as little as possible.

- **Programs do the mechanical work.** Levelling, cutting, transcribing, drawing a slide,
  making a video, checking the data and building the website are ordinary programs that
  run on a computer the church already has.
- **A language model is used only where judgement is needed:** reading a sermon to
  summarize it, writing the words for a post. The agent running the kit does that
  itself, or, where the church chooses, the kit asks Google's Gemini on its free tier.
- **Work is never done twice.** A step whose result is already there is skipped.
- **Hosting is free.** The website is plain files on GitHub Pages. There is no server
  and no database.

## Scripture text

The website shows passages from the [Berean Standard Bible](https://berean.bible), which
is in the public domain. The King James Version and the American Standard Version are
included too, and any Bible a church has the right to publish can be added in the same
format. A link out to another
translation's own website is a setting. Copyrighted translations such as the ESV are not
stored, shown or processed.

## For developers

`uv sync`, then `uv run pytest` runs the tests and `uv run kit check` checks the starter
itself. The contracts are in `contracts/`, the code that reads them in `kit/`, each tool
in its own folder in `tools/`, each provider in `providers/`. [Make your own](docs/custom.md) says how each is made. If something does
not work as a guide says, please
[open an issue](https://github.com/solafide-dev/church-kit/issues).

## Licence

MIT. See [LICENSE](LICENSE). Made by [solafide.dev](https://solafide.dev).
