# ChurchKit

ChurchKit is free software that helps an AI agent take on your church's weekly work. It can post the sermon, make
the bulletin, organize your songs, and remind volunteers when they're serving.

Tell it what you need in plain English. It does the job the same way every time, and it checks with you before
anything goes out.

You don't need to be technical, it's free, and your church owns everything.

**[See what you could do with it](docs/ideas.md)** · **[Get started](docs/start.md)**

## What it can do

### Sermons

Send in Sunday's recording. ChurchKit evens out the volume, transcribes it, writes a summary, makes the artwork and the
video, and posts it to YouTube, your podcast and Facebook. It can also pull the sermon out of a livestream or work
through years of old recordings. [Automate the whole week](docs/automate-the-week.md)

It can turn a sermon's best moments into short vertical videos, with captions that light up as they're spoken
([Clips](docs/clips.md)). It can also build a website where people can search all your sermons and read along as they listen
([The Sermon Indexer](tools/make-website/README.md)).

### Sunday services

Send your agent the order of service, even if it's just a photo of a sheet of paper. ChurchKit adds the lyrics and the
Scripture readings, then makes a bulletin you can print and slides for the screen. The bulletin can include announcements,
upcoming events and room for notes. [Make a bulletin](docs/bulletin.md) · [Orders of service](docs/orders-of-service.md)

![Two pages of a folded bulletin: one with a responsive call to worship, two hymns with full lyrics and a psalm, and one with announcements, upcoming events and room for sermon notes](docs/pictures/bulletin-week.png)

It also keeps all your songs in one library. You can bring them in from OpenLP or your planning software, clean up the
duplicates, and check when you last sang something. [Songs](docs/songs.md)

### Your people and approvals

Decide who approves what. Your agent can ask an elder by email or in a chat, try someone else if nobody answers, and
keep a record of what each person said. For big decisions, it can ask every elder. It can also remind volunteers when
they're serving. [People](docs/people.md)

### Your branding

Set your colors, fonts and logo once. Your sermon artwork, slides, bulletin and website all match.
[Your church's look](docs/design-language.md)

### Anything else your church does

Planning a retreat? Keeping up with building maintenance? Tell your agent about the job. It works out the steps with you
and handles them from then on. What comes with ChurchKit is just the starting point.
[What you could do with it](docs/ideas.md)

## What a week can look like

> **Saturday.** Your agent emails this Sunday's preacher and asks for the title and passage. An hour after getting the
> answer, it has the sermon artwork ready.
>
> **Sunday.** Your sound tech drops the recording in a shared folder. That afternoon, your agent sends you the
> summary, the artwork and the posts. You write back, "The second sentence isn't quite what Pastor John said." It fixes that,
> and you tell it to go ahead.
>
> **Monday.** The sermon is online, and the first clip goes up. Another one is scheduled for Wednesday.
>
> **Thursday.** Next Sunday's bulletin is ready to check. One song is missing its lyrics, so your agent asks you for them.

You don't have to do all of this. Pick one thing, get it running, and add more when you're ready.

## Getting started

You need an AI agent that has its own computer and web browser. If you don't have one yet, start with [Muse](https://muse.ai), from Meta. A free
account is enough. Others work too, like [GrokBot](https://x.ai/bot) (by xAI).

Set aside about an hour, and send your agent this:

> Read https://solafide.dev/church-kit/start/ and set up ChurchKit for our church. Follow it exactly, and ask me for
> anything you need, one question at a time. I am not a technical person.

The agent asks what you need help with, and it handles the setup. You only connect the accounts you want it to use, so you don't need
YouTube to make a bulletin. [Start here](docs/start.md) has the details. If you're
comfortable with a command line, you can also [set it up yourself](docs/by-yourself.md).

**Already have ChurchKit?** Ask your agent, "What else could you do for us?" To see what's new, check the
[releases page](https://github.com/solafide-dev/church-kit/releases). [Updating](docs/updating.md) explains how to get the
latest version.

## What you can count on

- **You approve it first.** Your agent checks with you before it posts or prints anything, for as long as you want it to.
- **Your church owns everything.** Your files stay in a private account that belongs to the church. If you switch to a different
  agent, you keep all of it.
- **It doesn't guess.** If your agent doesn't know something, it asks you. When you correct something, your correction stays.
- **It never takes the pastor's place.** It won't write sermons, prayers or pastoral advice
  ([here's why](docs/ai-agents.md#what-an-agent-will-not-do-and-what-it-will-tell-you)).
- **It costs nothing to start.** ChurchKit is free, and so is putting your sermon website online. You can start with a free account
  for your AI agent.

## How it works

- **Records.** ChurchKit keeps a small file for each sermon, service, song, clip or person, and for anything else you want to
  track.
- **Flows.** A flow is a checklist for one job. You can read it, and your agent follows it. If something changes, your agent
  redoes whatever depends on it.
- **Tools.** Each step uses a tool, like the one that transcribes a recording. If you need one that doesn't exist, your agent can
  build it.
- **Providers.** These connect ChurchKit to the services you already use, like YouTube, Google Drive or your planning software.
- **People.** Any job can stop and wait for someone's OK.

You can also run ChurchKit yourself, or put it on a schedule. [How it fits together](docs/how-it-works.md) explains the rest.

## The documentation

You can also read these at [solafide.dev/church-kit](https://solafide.dev/church-kit/). The sermon website has
[its own guides](tools/make-website/README.md), at
[solafide.dev/sermon-indexer](https://solafide.dev/sermon-indexer/).

### The new design

| Guide | What it covers |
| --- | --- |
| [The whole picture](docs/new-design/the-whole-picture.md) | How all the parts fit together, in drawings. Start here. |
| [Flows](docs/new-design/flows.md) | What a flow is, how it runs, and what happens when something changes partway. |
| [Tools](docs/new-design/tools.md) | What a tool promises, what's inside one, and what it says about itself. |
| [Providers and connections](docs/new-design/providers-and-connections.md) | Everything between a tool and the outside world: capabilities, providers, connections and places. |
| [Background work](docs/new-design/background-work.md) | How steps run while the agent does something else, and how you can see what each one is doing. |
| [Agent tasks](docs/new-design/agent-tasks.md) | How ChurchKit hands work to an AI, and how it checks what comes back. |
| [Approvals and asking](docs/new-design/approvals-and-asking.md) | Whose yes it takes, how people are asked, and what an answer counts for. |
| [The outbox](docs/new-design/the-outbox.md) | How everything that's sent goes out once, even when a place is down for weeks. |
| [Records and the log](docs/new-design/records-and-the-log.md) | What ChurchKit keeps, and how to find out who did what. |
| [The agent and its schedule](docs/new-design/the-agent.md) | What an agent needs, what it's taught, and what has to run regularly. |
| [When something breaks](docs/new-design/when-something-breaks.md) | What stops, what goes on, who hears about it, and how an agent fixes it. |
| [The words](docs/new-design/words.md) | What each word means. |

### Start here

| Guide | What it covers |
| --- | --- |
| [What you could do with it](docs/ideas.md) | Ideas for your week and the whole church year, with a message you can send your agent for each one. |
| [Start here](docs/start.md) | The one message that gets an AI agent to set everything up with you. |
| [Working with an AI agent](docs/ai-agents.md) | What to ask your agent for, how it does the work, and what it won't do. |
| [For the agent: the details](docs/for-the-agent.md) | What your agent reads when it needs it, beside `AGENTS.md`. |
| [Set up by yourself](docs/by-yourself.md) | The same setup, done by hand at a command line. |

### Sermons every week

| Guide | What it covers |
| --- | --- |
| [Automate the whole week](docs/automate-the-week.md) | Send in one recording, approve it, and it's posted everywhere. |
| [Early in the week](docs/early-in-the-week.md) | Get a head start before Sunday, and ask people for the title and passage. |
| [The week from a Drive folder](docs/from-drive.md) | Pick up each new recording from a Google Drive folder. |
| [A sermon video from your live stream](docs/from-a-live-stream.md) | Cut the sermon out of the livestream and post it as its own video. |
| [Add video to your podcast](docs/podcast-to-video.md) | Turn each podcast episode into a YouTube video. |
| [Posting your sermons](docs/publishing.md) | Set up YouTube, Spotify and Facebook, try a test post, and approve what goes out. |

### Sermons you already have

| Guide | What it covers |
| --- | --- |
| [A website from what you already post](docs/website-from-posts.md) | Build a searchable website from your podcast or YouTube playlist. |
| [Put years of old recordings online](docs/old-recordings.md) | Turn a folder of old recordings into sermons people can find. |
| [Fill the gaps](docs/fill-the-gaps.md) | Add missing transcripts, summaries and artwork to older sermons. |
| [Fixing things](docs/fixing-things.md) | Correct a detail or a transcript, take a sermon down, or redo a step. |

### Clips

| Guide | What it covers |
| --- | --- |
| [Clips](docs/clips.md) | Find the best moments in a sermon, turn them into short videos, and schedule them. |
| [How a clip looks](docs/clips-look.md) | Design graphics that move as the preacher talks. |
| [Clips in detail](docs/clips-in-detail.md) | How captions are timed, how the camera follows the preacher, and how to fix a wrong word. |

### Sunday services

| Guide | What it covers |
| --- | --- |
| [Make a bulletin](docs/bulletin.md) | Print a bulletin with readings, lyrics, announcements and events, on any paper size. |
| [Orders of service](docs/orders-of-service.md) | Bring in your order of service, make slides from it, and change it later. |
| [Songs](docs/songs.md) | Keep one song library, share it with OpenLP, and see when you last sang something. |

### Branding

| Guide | What it covers |
| --- | --- |
| [Your church's look](docs/design-language.md) | Set your colors, fonts and logo, and approve how everything looks. |

### People and approvals

| Guide | What it covers |
| --- | --- |
| [People](docs/people.md) | Decide who approves what, how to reach them, and what happens when nobody answers. |

### Everything else you do

| Guide | What it covers |
| --- | --- |
| [Keeping track of anything else](docs/data-types.md) | Retreats, weddings, events, maintenance: track each one and its steps. |
| [Your own flow](docs/your-own-flow.md) | Change how a job gets done, or set up a new one. |
| [Looking after your flows](docs/looking-after-flows.md) | See all your flows in one picture, look at a change before you say yes, and put away what you don't need. |
| [Build your own](docs/custom.md) | Add tools, connections and rules of your own. |
| [Report a problem, share what you built](docs/reports.md) | Let your agent tell us what's broken, and share what it builds with other churches. |

### Keep it running

| Guide | What it covers |
| --- | --- |
| [Running it on a schedule](docs/on-a-schedule.md) | Have the work start by itself. |
| [Saving the church's work](docs/saving.md) | Back up your files, and share them between computers. |
| [Updating](docs/updating.md) | Get the latest version, and see what changed. |

### Reference

| Guide | What it covers |
| --- | --- |
| [How it fits together](docs/how-it-works.md) | The main ideas, who does what, and every command. |
| [Flows](docs/flows.md) | Everything you can write in a flow, and how its steps run. |
| [Settings](docs/settings.md) | Where each setting goes, how to change your agent's instructions, and where to keep passwords and access keys. |
| [Providers and ways in](docs/providers-and-ways-in.md) | How ChurchKit signs in to other services, and what it does when a sign-in fails. |
| [Checks](docs/checks.md) | Rules that every sermon has to pass before it goes on the website. |
| [The data format](docs/data-format.md) | For programmers: every file in `data/`. |
| [The tools](docs/tools.md) | Every tool, with its settings and setup. |
| [Pieces and tasks](docs/tasks.md) | For programmers: everything ChurchKit keeps, and every job a tool can do. |

### Services you can connect

Each page tells you what you need, how to connect, and what to ask your agent.

| Guide | What it covers |
| --- | --- |
| [The providers](docs/providers.md) | The full list. |
| [GitHub](docs/providers/github.md) | Where your church's private files are stored. |
| [GitHub Pages](docs/providers/github-pages.md) | Free hosting for your sermon website. |
| [The church's own website](docs/providers/church-website.md) | Update your main website when it has new sermon pages. |
| [YouTube](docs/providers/youtube.md) | Post sermons and clips to your channel, or import what's already there. |
| [Spotify](docs/providers/spotify.md) | Post episodes to your podcast. |
| [Facebook](docs/providers/facebook.md) | Post sermons, Reels and stories to your church's page. |
| [A podcast's feed](docs/providers/podcast.md) | Import sermons from any podcast. |
| [Google Drive](docs/providers/drive.md) | Pick up recordings from a shared folder. |
| [A folder](docs/providers/folder.md) | Save bulletins and other files to a folder on your computer or network. |
| [ChurchTrac](docs/providers/churchtrac.md) | Bring in your order of service and your songs. |
| [Email](docs/providers/email.md) | Get questions and approvals by email. |
| [Muse Network](docs/providers/muse-network.md) | Reach someone through their own Muse. |
| [The agent's own chat](docs/providers/chat.md) | Get questions and approvals in your chat with the agent. |
| [The church's agent](docs/providers/agent.md) | Have your agent do the writing and reading. Nothing to set up. |
| [Google Gemini](docs/providers/gemini.md) | Use a free Google model for some of the writing. |

## What's in your church's files

Your church gets its own private copy of ChurchKit.

| Path | What it is |
| --- | --- |
| `church.toml`, `config/`, `design/`, `resources/` | Your church's name, settings and branding. |
| `flows/` | Your church's jobs, and examples to start from. |
| `data/` | Your sermons, transcripts, services, songs and other records. |
| `custom/` | Anything your agent has built for you. |
| `agent/` | Your agent's notes, so another agent can take over. |
| `AGENTS.md` | Instructions for the agent. |
| `tools/`, `providers/`, `checks/`, `contracts/`, `kit/`, `docs/` | ChurchKit itself. Updates replace these. |

Recordings and videos are too big to store here, so they stay on your agent's computer (or yours, if you run ChurchKit yourself), in `work/`. The sermon
website has its own public copy that holds only the finished pages.

## Scripture text

The [Berean Standard Bible](https://berean.bible) is in the public domain, and so are the King James Version and the
American Standard Version, which come with the kit too. Any Bible a church has the right to publish can be added. If your church uses a different translation,
your website can link to it. Copyrighted translations such as the ESV are not stored, shown or
processed.

## For developers

`uv sync --all-extras`, then `uv run pytest` runs the tests, and `churchkit check` checks a fresh copy of ChurchKit. The
contracts are in `contracts/`, the code that reads them in `kit/`, each tool in `tools/`, each provider in
`providers/`. [Build your own](docs/custom.md) says how each is made. If something does not work as a guide says, please
[open an issue](https://github.com/solafide-dev/church-kit/issues).

## License

MIT. See [LICENSE](LICENSE). Made by [solafide.dev](https://solafide.dev).
