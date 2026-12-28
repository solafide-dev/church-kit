# ChurchKit

A free kit that lets an AI agent do the work around a church's ministry that nobody has the hours
for, and do it the same way every week.

For the **sermon**: take in the recording, level the sound, transcribe it, summarize it, make a card (its
picture) and a video, post it where the church posts, and put it on a website where people can search every word.
For the **service**: its order of songs, readings and prayers, the bulletin, and the slides on the screen.
For **whatever else** the church keeps and does week after week: its songs, a retreat, a rota, a reminder.

It is made for an AI agent to run. It runs just as well from a person's keyboard or on a schedule, and for
one small part of the week or all of it. Everything it keeps is in plain files, in a private repository the
church owns, so the church can change agents, or do without one, and lose nothing.

ChurchKit is a free product of [solafide.dev](https://solafide.dev). It was called Sermon Kit until version
0.5.

**To begin, send your agent one message:** [Start here](docs/start.md). Or
[set it up by yourself](docs/by-yourself.md).

## What do you want done?

### "Take the recording, and do everything."

Someone hands over Sunday's recording, and says yes once. It is levelled, transcribed and summarized; a
card, a video, subtitles and the words for each post are made; and it goes up everywhere the church posts and
onto its website. [Automate the whole week](docs/automate-the-week.md). If the recording is dropped into the
church's Drive: [The week from a Drive folder](docs/from-drive.md).

### "We know on Tuesday who is preaching. Why wait?"

The sermon begins at its date. The card is made when the title comes, the transcript when the recording
does, and the kit says what is still to be asked for. [Early in the week](docs/early-in-the-week.md).

### "Make the bulletin and the slides for Sunday."

The order of service is read from where you plan it, or from a photo of a page, and the bulletin and the slides
are made from it, with the words of the songs and the passages. [Orders of service](docs/orders-of-service.md),
[Make a bulletin](docs/bulletin.md), [Songs](docs/songs.md).

### "Make it all look like us."

Colours, fonts and the logo, talked through with the church and kept in one place, for the sermon's card, the slides, the bulletin and the website. The agent
designs with the church, the kit checks that it can be read, and a person says yes. The cards they said yes to are kept as a collection. [The church's look](docs/design-language.md).

### "We already post our sermons. We want the website."

Keep posting the way you do now. Each sermon gets a transcript, a summary and topics, and a page on a website
of your own. [A website from what you already post](docs/website-from-posts.md). The website is the
[Sermon Indexer](tools/make-website/README.md).

### "We live stream, and want the sermon by itself."

It is found in the stream, cut out, levelled and posted as a video of its own.
[A sermon video out of the live stream](docs/from-a-live-stream.md).

### "We have years of old recordings."

A folder on a disk becomes sermons people can find and play, a batch at a time.
[Years of old recordings, put online](docs/old-recordings.md).

### "All I have is a file." "We have a podcast, and want video." "Some of ours lack things."

[One recording, with nothing else known](docs/from-a-file.md) ·
[A podcast that posts video too](docs/podcast-to-video.md) ·
[Fill the gaps](docs/fill-the-gaps.md)

### "None of these."

They are starting points. Each is a short file that lists steps, and every step names a tool. Change one, or
tell the kit what you want to end with and have it draft the steps ([Your own flow](docs/your-own-flow.md)).
Where no tool does what your church needs, you or your agent make one: a tool, a way in to a system you use, a new
kind of record, a rule that must never be broken ([Make your own](docs/custom.md)).

## How it works, in a minute

- **What the church has is kept as data.** Each sermon, order of service and song is a small file with everything
  known about it, who gave each part, and what has happened to it. A person's word is never replaced by a tool.
- **A flow is a job, written down,** in one file that a person can read and a program can follow. A step is done as
  soon as what it needs is there, and done again when what it shows has changed.
- **A tool does one step.** It is a program, a job written out for the agent, or a person handing something over.
- **A provider is a system outside** (YouTube, the church's Drive, its planning system) and the ways in to it. The
  church chooses one. When it fails, the agent repairs it or uses another, and says so.
- **Things are made from the data, and sent** where they are needed: the website, a bulletin, a video.
- **A person says yes** before anything goes out, for as long as the church wants that.

An agent, a person or a schedule runs `uv run kit go`, which does every step a program can do, and
`uv run kit next`, which says what is waiting and for whom. [How it fits together](docs/how-it-works.md) has the
whole picture.

## The documentation

The same guides are published at [solafide.dev/church-kit](https://solafide.dev/church-kit/). The website's are the
[Sermon Indexer's](tools/make-website/README.md), at
[solafide.dev/sermon-indexer](https://solafide.dev/sermon-indexer/).

### Setting up

| Guide | What it covers |
| --- | --- |
| [Start here](docs/start.md) | One message to give an AI agent, and the whole set-up the agent then does with you. No technical knowledge needed. |
| [Set up by yourself](docs/by-yourself.md) | The same, done by hand at a terminal. |
| [Updating](docs/updating.md) | Taking in a newer version, and moving a church from 0.7 to 0.8, step by step. |

### Sermons

| Guide | What it covers |
| --- | --- |
| [Automate the whole week](docs/automate-the-week.md) | One recording handed over; everything else done, approved and posted. |
| [Early in the week](docs/early-in-the-week.md) | Beginning a sermon at its date, and what to ask people for. |
| [The week from a Drive folder](docs/from-drive.md) | The same week, from the newest recording in the church's Google Drive folder. |
| [One recording, with nothing else known](docs/from-a-file.md) | A file with no title, speaker or passage: the kit works them out. |
| [A website from what you already post](docs/website-from-posts.md) | A searchable website from a podcast's feed or a YouTube playlist, with nothing about your posting changed. |
| [A sermon video out of the live stream](docs/from-a-live-stream.md) | Finding the sermon in the stream of a whole service, cutting it out and posting it by itself. |
| [A podcast that posts video too](docs/podcast-to-video.md) | A card and a video for each episode, posted to YouTube. |
| [Years of old recordings, put online](docs/old-recordings.md) | A folder of old recordings turned into searchable sermons. |
| [Fill the gaps](docs/fill-the-gaps.md) | Giving sermons that are here already what they lack. |
| [Posting to places](docs/publishing.md) | YouTube, Spotify and Facebook, the trial post, and the yes before anything goes out. |

### Services and songs

| Guide | What it covers |
| --- | --- |
| [Orders of service](docs/orders-of-service.md) | A service's songs, readings and prayers, from a planning system, a page or last week's order; the slides; and changing it. |
| [The church's look](docs/design-language.md) | One folder for how the sermon's card, the slides, the bulletin and the website look: worked out with the church, checked by the kit, approved by a person. |
| [Make a bulletin](docs/bulletin.md) | From settings alone to templates of your own, on any paper, flat, folded or cut. |
| [Songs](docs/songs.md) | The church's library of songs, to and from OpenLP, and what was sung when. |
| [Clips](docs/clips.md) | Short upright pieces of a sermon, from its sound or its video, with the words lit as they are said: found, made, posted or sent to a phone. |
| [How a clip looks](docs/clips-look.md) | Designing a clip that moves with the voice: the parts there are, seeing it before it is drawn, and what the kit checks. |

### Everything else you do with it

| Guide | What it covers |
| --- | --- |
| [Fixing things](docs/fixing-things.md) | Correcting a detail, a transcript or a cut; taking a sermon down; doing a step again; notes. |
| [Working with an AI agent](docs/ai-agents.md) | What to ask of it, how it does its jobs, and what it will not do. |
| [Your own flow](docs/your-own-flow.md) | Changing a flow, or drafting one from what you want to end with. |
| [Make your own](docs/custom.md) | Tools, tasks, pieces, providers and checks of the church's own. |
| [People](docs/people.md) | The church's people and how they are reached, whom a step asks and how many must say yes, and who may do what. |
| [Data types](docs/data-types.md) | Keeping, and working on, something that is neither a sermon nor a service. |
| [Running it on a schedule](docs/on-a-schedule.md) | An agent's own schedule, a timer on a computer, or GitHub. |
| [Saving the church's work](docs/saving.md) | Getting it to the church's repository, and bringing in what others saved. |

### How it is put together

| Guide | What it covers |
| --- | --- |
| [How it fits together](docs/how-it-works.md) | The ideas, who does which work, and every command. |
| [Flows](docs/flows.md) | The flow file, key by key; what a step waits for; what happens when something changes. |
| [Settings](docs/settings.md) | `church.toml`, `config/`, shaping what an agent is asked, and keys. |
| [Providers and ways in](docs/providers-and-ways-in.md) | Choosing a way in, what happens when one fails, asking the church, and who may ask the agent for what. |
| [Checks](docs/checks.md) | The rules every sermon is held to, and the ones a church can turn on. |
| [The data format](docs/data-format.md) | Every file in `data/`, for anyone who writes a tool. |
| [The tools](docs/tools.md) | Every tool: what it does, where it works best, its settings and its set-up. |
| [Pieces and tasks](docs/tasks.md) | Every piece of data and every task's contract. |

### The systems it gets in to

Each has a page: which way in to choose, what to have ready, what to ask your agent, and what only a person can do.

| Guide | What it covers |
| --- | --- |
| [The providers](docs/providers.md) | All of them, grouped by what they give. |
| [GitHub](docs/providers/github.md) | The church's own repository: a token for it, and the routes that do not work for an agent. |
| [GitHub Pages](docs/providers/github-pages.md) | The website's public repository, set up by one command. |
| [The church's own website](docs/providers/church-website.md) | Having it built again when the sermon pages inside it are new. |
| [YouTube](docs/providers/youtube.md) | Posting to the church's channel, and bringing in what is there. |
| [Spotify](docs/providers/spotify.md) | Episodes at Spotify for Creators, and the show's feed. |
| [Facebook](docs/providers/facebook.md) | Posting to the church's Page with a token that belongs to the church and does not run out, click by click. |
| [A podcast's feed](docs/providers/podcast.md) | Bringing in sermons from any podcast. |
| [Google Drive](docs/providers/drive.md) | Recordings from the church's folder, by a small script in its own account. |
| [A folder](docs/providers/folder.md) | Putting a bulletin, or the website, in a folder this machine can reach. |
| [ChurchTrac](docs/providers/churchtrac.md) | Reading the order of service and the song library. |
| [Email](docs/providers/email.md) | Telling and asking the church by email. |
| [Muse Network](docs/providers/muse-network.md) | Asking somebody through their own Muse, where the church's agent is one. |
| [The agent's own chat](docs/providers/chat.md) | Telling and asking it in the conversation that is there already. |
| [The church's agent](docs/providers/agent.md) | The agent does the steps that take judgement itself. Nothing to set up. |
| [Google Gemini](docs/providers/gemini.md) | A free language model that does chosen steps in the agent's place. |

## What is in the church's repository

It is made from this one as a template, and is private.

| Path | What it is |
| --- | --- |
| `church.toml`, `config/`, `design/`, `resources/` | Who the church is, its settings, its look, and the files they use. |
| `flows/` | The church's jobs, and the examples that come with the kit. |
| `data/` | What it keeps: sermons, transcripts, services, songs, and the work in hand. |
| `custom/` | What it has made for itself. |
| `agent/` | What its agent has learned and decided, so that another can take over. |
| `AGENTS.md` | Standing instructions for an AI agent. |
| `tools/`, `providers/`, `checks/`, `contracts/`, `kit/`, `docs/` | The kit, which an update replaces. |

Recordings and videos are too large for it. They stay in `work/` on the machine that does the work, and people
play them from where the church posted them. The website is served from a second repository, a public one, which
holds the finished pages alone.

## What it costs

The kit is free, and what surrounds it costs as little as possible.

- **Programs do the mechanical work,** on a computer the church already has.
- **A language model is used only where judgement is needed.** The agent that runs the kit does that itself, or,
  where the church chooses, Google's Gemini on its free tier.
- **Nothing is done twice.** A step whose result is there is skipped.
- **Hosting is free.** The website is plain files on GitHub Pages.

## Scripture text

The [Berean Standard Bible](https://berean.bible) is in the public domain, and so are the King James Version and the
American Standard Version, which come with the kit too. Any Bible a church has the right to publish can be added. A link
to another translation's own website is a setting. Copyrighted translations such as the ESV are not stored, shown or
processed.

## For developers

`uv sync --all-extras`, then `uv run pytest` runs the tests, and `uv run kit check` checks the starter itself. The
contracts are in `contracts/`, the code that reads them in `kit/`, each tool in `tools/`, each provider in
`providers/`. [Make your own](docs/custom.md) says how each is made. If something does not work as a guide says, please
[open an issue](https://github.com/solafide-dev/church-kit/issues).

## Licence

MIT. See [LICENSE](LICENSE). Made by [solafide.dev](https://solafide.dev).
