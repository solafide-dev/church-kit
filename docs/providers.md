# The providers

A provider is one outside system the church's work reaches: where its files are kept, where its sermons are posted, how its people are told things. It says what the system can be asked to do, and every way of getting in to it. [Providers and ways in](providers-and-ways-in.md) explains how they work and how a church chooses a way in.

Each provider has a page of its own: what it is for, which way in to choose, what to have ready, what to ask the agent to do and what only a person can do, and then its ways in and settings. `uv run kit providers` prints the list with the way in this church chose, and `uv run kit provider NAME` everything about one.

## By what they give

Each provider offers one or more **services**, and a service is the same thing whichever provider gives it: a tool asks for the service, and the church's settings say which provider that is.

### Publishing

`posting`. Putting a sermon up where people watch or listen, or finding one put up already, and bringing back its link. Its actions: `clip`, `find`, `find-clip`, `label`, `post`, `story`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [Facebook](providers/facebook.md) | The church's Facebook Page, where a sermon's video is put up as a post, and a clip of one as a Reel, as a story, or as both. | `posting.post`, `posting.find`, `posting.clip`, `posting.find-clip`, `posting.story`, `posting.label` |
| [Spotify](providers/spotify.md) | Spotify for Creators, where the church's podcast is hosted and each sermon is put up as an episode. Spotify also publishes the podcast's feed, which other podcast apps read. | `posting.post`, `posting.find` |
| [YouTube](providers/youtube.md) | The church's YouTube channel, where a sermon's video is put up, and a clip of one as a Short. | `posting.post`, `posting.find`, `posting.clip`, `posting.find-clip` |

### Importing

`importing`. Bringing in sermons that are already posted somewhere: the list of what is there, and each one's recording. Its actions: `fetch`, `list`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [A podcast's feed](providers/podcast.md) | Any podcast, read through its feed: the public address every podcast host publishes, which lists each episode with its audio file. It is how sermons that are already posted to a podcast are brought in, whichever host the church uses. Nothing can be posted through a feed; posting is the host's own provider (Spotify has one). | `importing.list`, `importing.fetch` |
| [YouTube](providers/youtube.md) | The church's YouTube channel, where a sermon's video is put up, and a clip of one as a Short. | `importing.list`, `importing.fetch` |

### Storage

`storage`. Folders of the church's own where recordings are kept: one they arrive in, and one they are moved to when the work on them is done. Its actions: `fetch`, `file`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [Google Drive](providers/drive.md) | The church's Google Drive, where recordings are dropped into a folder to be taken in, and moved to another folder once the sermon is done. | `storage.fetch`, `storage.file` |

### Repository

`repository`. The church's own copy of its files, kept where those the church lets in can read it and where its history is held. Its actions: `fetch`, `send`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [GitHub](providers/github.md) | Where the church's repository is kept: its sermon data, flows, settings and the agent's notes. Sending a change there is what saves the church's work, and GitHub then rebuilds the website. | `repository.send`, `repository.fetch` |

### Sending what was made

`delivery`. Taking something the kit made to where it is needed. Its actions: `send`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [Google Drive](providers/drive.md) | The church's Google Drive, where recordings are dropped into a folder to be taken in, and moved to another folder once the sermon is done. | `delivery.send` |
| [Email](providers/email.md) | Email between the agent and the church's people. It reaches a person wherever they are, and the thread is a record of what was asked and what was answered. An email's sender can be faked, so who may ask for what is the church's rule, not the email's word. | `delivery.send` |
| [A folder](providers/folder.md) | A folder this machine can reach: one on the church's own computer, on its network, or one that a program keeps level with a shared drive. | `delivery.send` |
| [GitHub Pages](providers/github-pages.md) | The church's website, served free by GitHub from a public repository of its own. That repository holds the finished pages and nothing else, and only the kit writes to it. | `delivery.send` |

### Having a website built

`building`. Starting a build of a website that is made somewhere else than here. Its actions: `start`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [The church's own website](providers/church-website.md) | The church's main website, where the sermon pages are inside it. It takes them in when it is built, so after they are sent it has to be built again. The kit starts that build, and changes nothing there. | `building.start` |

### Notifying

`notify`. Telling the church something, asking it something and waiting for the answer, and taking requests from its people. Its actions: `ask`, `requests`, `tell`. The kit uses [the agent's own chat](providers/chat.md) unless the church chooses another; nothing has to be set up for it.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [The agent's own chat](providers/chat.md) (the default) | The conversation the church already has with its agent. The simplest way to tell the church something or to ask it something, and the one every agent has. It only reaches a person when they next open the chat. | `notify.tell`, `notify.ask`, `notify.requests` |
| [Email](providers/email.md) | Email between the agent and the church's people. It reaches a person wherever they are, and the thread is a record of what was asked and what was answered. An email's sender can be faked, so who may ask for what is the church's rule, not the email's word. | `notify.tell`, `notify.ask`, `notify.requests` |
| [Muse Network](providers/muse-network.md) | One Muse talking to another. Where the church's agent is Muse and one of its people has a Muse of their own, the church's Muse asks theirs, theirs asks them, and their words come back. It is a conversation and not a button. | `notify.tell`, `notify.ask`, `notify.requests` |

### Answering

`answering`. Doing a thinking step's job: reading a transcript, reading a picture, writing the posts. The church's agent does it unless a tool's `answered_by` names a model to ask in its place; either way the same instructions and material are given, and the answer is checked the same way. Its actions: `answer`. The kit uses [the church's agent](providers/agent.md) unless the church chooses another; nothing has to be set up for it.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [The church's agent](providers/agent.md) (the default) | The AI agent the church runs the kit with. It answers the thinking steps itself (reading a transcript, reading a picture, writing the posts) unless a tool's `answered_by` names another provider. Every church that has an agent has this, with nothing to set up. | `answering.answer` |
| [Google Gemini](providers/gemini.md) | A language model from Google that a program can ask. It is optional: the church's agent answers the thinking steps itself unless a tool's `answered_by` names Gemini. A church chooses it for steps it wants answered without its agent, such as on a schedule with nobody there, or to save its agent's effort on long transcripts. Its free tier is enough for a church's week. | `answering.answer` |

### Service planning

`service-planning`. Where the church plans its services: the order of each one, and the words of its songs. Its actions: `library`, `read`, `songs`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [ChurchTrac](providers/churchtrac.md) | The church management system where the church plans its services: the order of service, who leads each line, and the song library with the words of the songs. | `service-planning.read`, `service-planning.songs`, `service-planning.library` |

## A provider of the church's own

A church can make providers of its own in `custom/providers/`, called with `custom-` in front of their names ([Make your own](custom.md#a-provider)). One with a `guide.md` beside its `provider.toml` gets a page the same way, written by `uv run kit reference` as `README.md` in its own folder, where GitHub shows it.
