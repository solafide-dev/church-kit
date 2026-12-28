# ChurchKit

Every church has work that has to get done each week, and never enough people to do it. ChurchKit is a free kit
that lets an AI agent take some of it on: the sermon, the bulletin, the songs, reminding the volunteers who
serve on Sunday, keeping track of what the building needs. You tell the agent what you want in plain English. It does
the job the same way every time, and it asks you before anything goes out.

You don't have to be good with computers. The kit is free, and everything in it belongs to your church.

**[What you could do with it](docs/ideas.md)** is a page of ideas, each with something to say to your agent.
**[Start here](docs/start.md)** has the one message that gets you set up.

## What it can do for you

### Your sermons

Send in the recording. The agent cleans up the sound, transcribes the sermon, writes a summary, makes a thumbnail and a video,
and posts it to YouTube, your podcast and Facebook. It can also pull the sermon out of your live stream, or work
through years of old recordings. [The whole week](docs/automate-the-week.md)

### Clips for social media

The best thirty seconds of a sermon, sized for a phone, with the words lighting up as they're spoken. It works from video or
from audio alone, and you can spread the clips out over the week. [Clips](docs/clips.md)

### The bulletin and the slides

![Two pages of a folded bulletin: one with a call to worship for leader and people, two songs with all their words and a psalm, and one with the news, what is coming up, and lines for notes](docs/pictures/bulletin-week.png)

Give it your order of service, from your planning software or a photo of a sheet of paper. It makes a bulletin that's ready to
print, with the readings, the lyrics, the announcements and upcoming events. It makes the slides for Sunday too.
[Make a bulletin](docs/bulletin.md) · [Orders of service](docs/orders-of-service.md)

### Your songs

All your songs in one library, brought in from OpenLP or your planning software: the lyrics, the keys, and when you last sang each one.
[Songs](docs/songs.md)

### A website for your sermons

People can search every word that's been preached, follow along while they listen, and browse by book of the Bible, topic and
speaker. You don't have to change how you post now. [The Sermon Indexer](tools/make-website/README.md)

### Your church's look

Your colors, fonts and logo, worked out with you once and used everywhere: sermon graphics, slides, the bulletin and the website.
[Your church's look](docs/design-language.md)

### Your people, and who approves what

It can know who your elders are and the best way to reach each one. It asks the right person, moves on to someone else if there's no
answer, and keeps a record of what each one said. For a big decision, it can ask all of them. [People](docs/people.md)

### Whatever else your church does

A retreat, a wedding, a volunteer schedule, church events, the furnace that needs service every fall. Tell the agent what the job is, and
it works out the steps with you and keeps up with them from then on. **What comes with the kit is a starting point, not the limit.**
[What you could do with it](docs/ideas.md)

## What a week can look like

> **Saturday.** The agent asks this Sunday's preacher for the title and the passage. The answer comes by email, and the sermon
> graphic is ready an hour later.
>
> **Sunday.** Someone drops the recording in the shared folder. That afternoon you get one message with the title, the summary, the
> graphic, and everything it plans to post. You write back, "The second sentence isn't quite what John said." It fixes that, and
> you say yes.
>
> **Monday.** The sermon is out, and it has its own page on your website. The first clip goes up today, and another on Wednesday.
>
> **Thursday.** Next Sunday's bulletin is ready for you to look over. One song is missing its lyrics, so the agent asks you for them.

Your church might want all of this, or just one piece of it. Start with one thing, and add the next once that's running
smoothly.

## Getting started

You need an AI agent that has its own computer and web browser, and about an hour. Send it this:

> Read https://solafide.dev/church-kit/start/ and set up ChurchKit for our church. Follow it exactly, and ask me for
> anything you need, one question at a time. I am not a technical person.

It will ask what you'd like help with, and it does the setup. [Start here](docs/start.md) has more. If you're comfortable at a
command line and don't want an agent, you can [set it up by yourself](docs/by-yourself.md).

**Already have it?** Ask your agent, "What else could you do for us?" Each new version is listed on the
[releases page](https://github.com/solafide-dev/church-kit/releases), and [Updating](docs/updating.md) explains how
to get it.

## What you can count on

- **Nothing goes out until someone says yes,** for as long as you want it that way.
- **It's yours.** Everything is kept in ordinary files, in a private place your church owns. You can switch to a different agent and
  not lose a thing.
- **It doesn't guess.** If it doesn't know, it asks. When a person has given it an answer, no tool overwrites it.
- **It is never the voice.** It won't write a sermon, a prayer or a word of counsel. It serves the people who do
  ([why](docs/ai-agents.md#what-an-agent-will-not-do-and-what-it-will-tell-you)).
- **It costs very little to run.** The kit is free, hosting the website is free, and most of the work is done by ordinary programs on
  a computer you already have. What your agent costs is up to the company that makes it. A free account is enough to start.

## How it works, in a minute

- **Your church's information is kept as data:** a sermon, an order of service, a song, a clip, a person, or anything else you
  want to keep track of. Each one is a small file with what's known about it and who said so.
- **A flow is a job, written down** step by step, so a person can read it and an agent can follow it. Each step gets
  done as soon as it has what it needs, and gets redone if something it shows has changed.
- **A tool does one step.** Many come with the kit, and your agent writes the ones that are missing.
- **A provider is a way into an outside system,** like YouTube, your Google Drive or your planning software.
- **People get asked** wherever the flow says to ask them.

An agent can run it, or a person at a keyboard, or a schedule. [How it fits together](docs/how-it-works.md) has the full picture.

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
| [A sermon video from your live stream](docs/from-a-live-stream.md) | Finding the sermon in the stream of a whole service, cutting it out and posting it by itself. |
| [Add video to your podcast](docs/podcast-to-video.md) | A card and a video for each episode, posted to YouTube. |
| [Posting your sermons](docs/publishing.md) | YouTube, Spotify and Facebook, the trial post, and the yes before anything goes out. |

### Sermons you have already

| Guide | What it covers |
| --- | --- |
| [A website from what you already post](docs/website-from-posts.md) | A searchable website from a podcast's feed or a YouTube playlist, with nothing about your posting changed. |
| [Put years of old recordings online](docs/old-recordings.md) | A folder of old recordings turned into searchable sermons. |
| [Fill the gaps](docs/fill-the-gaps.md) | Giving sermons that are here already what they lack. |
| [Fixing things](docs/fixing-things.md) | Correcting a detail, a transcript or a cut; taking a sermon down; doing a step again; notes. |

### Clips

| Guide | What it covers |
| --- | --- |
| [Clips](docs/clips.md) | Short upright pieces of a sermon, from its sound or its video, with the words lit as they are said: found, made, and posted on their day. |
| [Clips in detail](docs/clips-in-detail.md) | How the words get their times, how the frame keeps to the preacher, and what to do when a word was wrong or the sermon changed. |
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
| [Your church's look](docs/design-language.md) | One folder for how the sermon's card, the slides, the bulletin and the website look: worked out with the church, checked by the kit, approved by a person. |

### People

| Guide | What it covers |
| --- | --- |
| [People](docs/people.md) | The church's people and how they are reached, whom a step asks and how many must say yes, and who may do what. |

### Work of your own

| Guide | What it covers |
| --- | --- |
| [Keeping track of anything else](docs/data-types.md) | Keeping track of something that is neither a sermon nor a service, such as a retreat or an event, from beginning to end. |
| [Your own flow](docs/your-own-flow.md) | Changing a flow, or drafting one from what you want to end with. |
| [Build your own](docs/custom.md) | Tools, tasks, pieces, providers and checks of the church's own. |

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
| [The church's agent](docs/providers/agent.md) | The agent does the steps that take judgment itself. Nothing to set up. |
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
`providers/`. [Build your own](docs/custom.md) says how each is made. If something does not work as a guide says, please
[open an issue](https://github.com/solafide-dev/church-kit/issues).

## License

MIT. See [LICENSE](LICENSE). Made by [solafide.dev](https://solafide.dev).
