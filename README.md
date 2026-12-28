# ChurchKit

A church has work that comes round every week, and few people with the hours for it. ChurchKit is a free kit
that lets an AI agent do that work with you: the sermon, the bulletin, the songs, a reminder to whoever serves on
Sunday, the list of what the building needs. You say in plain words what you want done. The agent does it the same
way every time, and asks before anything goes out.

You do not have to be good with computers. Everything belongs to your church, and there is nothing to pay for the kit.

**[What you could do with it](docs/ideas.md)** is a page of ideas, each with a sentence to say to your agent.
**[Start here](docs/start.md)** has the one message that sets it up.

## What it can do for you

### The sermon

Send the recording. The sound is evened out, the sermon is written down word for word and summed up, a picture and a video
are made, and it goes to YouTube, your podcast and Facebook. It can take the sermon out of a live stream, or work
through years of old recordings. [The whole week](docs/automate-the-week.md)

### Clips for social media

The best half minutes of a sermon, upright for a phone, with the words lit as they are said. They are made from your video, or from the
sound alone, and each goes out on its day. [Clips](docs/clips.md)

### The bulletin and the slides

![Two pages of a folded bulletin: one with a call to worship for leader and people, two songs with all their words and a psalm, and one with the news, what is coming up, and lines for notes](docs/pictures/bulletin-week.png)

Give it the order of service, from your planning system or from a photo of a page. It makes a bulletin ready to print, with the
readings, the words of the songs, the news and what is coming up, and it makes the slides for the screen.
[Make a bulletin](docs/bulletin.md) · [Orders of service](docs/orders-of-service.md)

### Your songs

One library of all your songs, from OpenLP or your planning system, with their words, their keys, and what was sung when.
[Songs](docs/songs.md)

### A website of your sermons

People search every word that was ever preached, read along as they listen, and look by book of the Bible, topic and
speaker. You can have it and change nothing about how you post now. [The Sermon Indexer](tools/make-website/README.md)

### A look of your own

Your colours, your letters and your logo, agreed with you once, on the sermon's picture, the slides, the bulletin and the website.
[The church's look](docs/design-language.md)

### Your people, and who says yes

It can know who your elders are and how each is best reached. It asks whoever should be asked, goes on to somebody else when
nobody answers, and keeps what each of them said. For something weighty it can ask all of them. [People](docs/people.md)

### Whatever else your church does

A retreat, a wedding, a rota, church events, the boiler that is due every autumn. Tell the agent what the work is, and it writes down
the steps with you and sees to them from then on. **What comes with the kit is where it begins, and not where it ends.**
[What you could do with it](docs/ideas.md)

## What a week is like

> **Saturday.** The agent asks this Sunday's preacher for the title and the passage. The answer comes by email, and an hour later
> the sermon's picture is made.
>
> **Sunday.** Somebody puts the recording in the shared folder. That afternoon you get one message: the title, the summary, the picture, and what would
> be posted. "The second sentence is not quite what John said," you write. It is put right, and you say yes.
>
> **Monday.** The sermon is out, and has its page on your website. A clip goes out today, and another on Wednesday.
>
> **Thursday.** The bulletin for next Sunday is there to look at. One song has no words yet, and the agent asks you for them.

Yours may be all of this or one small part. Most churches do well to begin with one thing, and to add the next when the first
runs by itself.

## How to begin

You need an AI agent that has a computer and a web browser of its own, and about an hour. Send it this:

> Read https://solafide.dev/church-kit/start/ and set up ChurchKit for our church. Follow it exactly, and ask me for
> anything you need, one question at a time. I am not a technical person.

It asks what you want help with, and does the setting up. [Start here](docs/start.md) says more. If you are at home at a
keyboard and want no agent, [set it up by yourself](docs/by-yourself.md).

**Do you have it already?** Ask your agent: "What else could you do for us?" New versions and what is in each are on
the [page of releases](https://github.com/solafide-dev/church-kit/releases), and [Updating](docs/updating.md) says how
to take one in.

## What you can count on

- **Nothing goes out without a yes,** for as long as you want to be asked.
- **It is yours.** Everything is kept in plain files, in a private place that belongs to your church. You can change to another agent and
  lose nothing.
- **It does not guess.** What it does not know, it asks, and what a person said is never replaced by a machine.
- **It is never the voice.** It does not write a sermon, a prayer or a word of counsel. It serves the people who do
  ([why](docs/ai-agents.md#what-an-agent-will-not-do-and-what-it-will-tell-you)).
- **It costs as little as can be.** The kit is free, the website is served for free, and most of the work is done by programs on
  a computer that is there already. An agent has its maker's own price; a free account is enough to begin.

## How it works, in a minute

- **Your church's things are kept as data:** a sermon, an order of service, a song, a clip, a person, and any kind of thing of your own.
  Each is a small file with everything known about it and who said so.
- **A flow is a job, written down** step by step, so that a person can read it and an agent can follow it. A step is
  done as soon as what it needs is there, and done again when what it shows has changed.
- **A tool does one step.** Many come with the kit. Your agent writes the ones that are missing.
- **A provider is a way in to a system outside,** such as YouTube, your Drive or your planning system.
- **People are asked** where the flow says so.

An agent runs it, or a person at a keyboard, or a schedule. [How it fits together](docs/how-it-works.md) has the whole picture.

## The guides

They are published at [solafide.dev/church-kit](https://solafide.dev/church-kit/) as well. The website has
[guides of its own](tools/make-website/README.md), at
[solafide.dev/sermon-indexer](https://solafide.dev/sermon-indexer/).

### Begin here

| Guide | What it covers |
| --- | --- |
| [What you could do with it](docs/ideas.md) | Ideas for the whole of a church's week and year, each with a sentence to say to your agent. |
| [Start here](docs/start.md) | One message to give an AI agent, and the whole set-up it then does with you. No technical knowledge needed. |
| [Working with an AI agent](docs/ai-agents.md) | What to ask of it, how it does its jobs, and what it will not do. |
| [Set up by yourself](docs/by-yourself.md) | The same, done by hand at a terminal. |

### The sermon, week by week

| Guide | What it covers |
| --- | --- |
| [Automate the whole week](docs/automate-the-week.md) | One recording handed over; everything else done, approved and posted. |
| [Early in the week](docs/early-in-the-week.md) | Beginning a sermon at its date, and what to ask people for. |
| [The week from a Drive folder](docs/from-drive.md) | The same week, from the newest recording in the church's Google Drive folder. |
| [A sermon video out of the live stream](docs/from-a-live-stream.md) | Finding the sermon in the stream of a whole service, cutting it out and posting it by itself. |
| [One recording, with nothing else known](docs/from-a-file.md) | A file with no title, speaker or passage: the kit works them out. |
| [A podcast that posts video too](docs/podcast-to-video.md) | A card and a video for each episode, posted to YouTube. |
| [Posting to places](docs/publishing.md) | YouTube, Spotify and Facebook, the trial post, and the yes before anything goes out. |

### Sermons you have already

| Guide | What it covers |
| --- | --- |
| [A website from what you already post](docs/website-from-posts.md) | A searchable website from a podcast's feed or a YouTube playlist, with nothing about your posting changed. |
| [Years of old recordings, put online](docs/old-recordings.md) | A folder of old recordings turned into searchable sermons. |
| [Fill the gaps](docs/fill-the-gaps.md) | Giving sermons that are here already what they lack. |
| [Fixing things](docs/fixing-things.md) | Correcting a detail, a transcript or a cut; taking a sermon down; doing a step again; notes. |

### Clips

| Guide | What it covers |
| --- | --- |
| [Clips](docs/clips.md) | Short upright pieces of a sermon, from its sound or its video, with the words lit as they are said: found, made, and posted on their day. |
| [How a clip looks](docs/clips-look.md) | Designing a clip that moves with the voice: the parts there are, seeing it before it is drawn, and what the kit checks. |

### The service, and its songs

| Guide | What it covers |
| --- | --- |
| [Orders of service](docs/orders-of-service.md) | A service's songs, readings and prayers, from a planning system, a page or last week's order; the slides; and changing it. |
| [Make a bulletin](docs/bulletin.md) | Ready to print, with the readings, the songs, the news and what is coming up, on any paper, flat, folded or cut. |
| [Songs](docs/songs.md) | The church's library of songs, to and from OpenLP, and what was sung when. |

### How it all looks

| Guide | What it covers |
| --- | --- |
| [The church's look](docs/design-language.md) | One folder for how the sermon's card, the slides, the bulletin and the website look: worked out with the church, checked by the kit, approved by a person. |

### People

| Guide | What it covers |
| --- | --- |
| [People](docs/people.md) | The church's people and how they are reached, whom a step asks and how many must say yes, and who may do what. |

### Work of your own

| Guide | What it covers |
| --- | --- |
| [Things of your own](docs/data-types.md) | Keeping track of something that is neither a sermon nor a service, such as a retreat or an event, from beginning to end. |
| [Your own flow](docs/your-own-flow.md) | Changing a flow, or drafting one from what you want to end with. |
| [Make your own](docs/custom.md) | Tools, tasks, pieces, providers and checks of the church's own. |

### Keeping it running

| Guide | What it covers |
| --- | --- |
| [Running it on a schedule](docs/on-a-schedule.md) | An agent's own schedule, a timer on a computer, or GitHub. |
| [Saving the church's work](docs/saving.md) | Getting it to the church's repository, and bringing in what others saved. |
| [Updating](docs/updating.md) | Taking in a newer version, what each one brought, and moving a church from 0.7 to 0.8. |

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
