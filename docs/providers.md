# The providers

A provider is one outside system the church's work reaches: where its files are kept, where its sermons are posted, how its people are told things. It says what the system can be asked to do, and every way of getting in to it. [Providers and ways in](providers-and-ways-in.md) explains how they work and how a church chooses a way in.

Each provider has a page of its own: what it is for, which way in to choose, what to have ready, what to ask the agent to do and what only a person can do, and then its ways in and settings. `uv run kit providers` prints the list with the way in this church chose, and `uv run kit provider NAME` everything about one.

## By what they give

Each provider offers one or more **services**, and a service is the same thing whichever provider gives it: a tool asks for the service, and the church's settings say which provider that is.

### Publishing

`posting`. Posting a sermon where people watch or listen, or finding a post that's already there, and saving the link. Its actions: `clip`, `find`, `find-clip`, `label`, `post`, `story`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [Facebook](providers/facebook.md) | Your church's Facebook page. ChurchKit can post sermon videos there, and clips as Reels, stories, or both. | `posting.post`, `posting.find`, `posting.clip`, `posting.find-clip`, `posting.story`, `posting.label` |
| [Spotify](providers/spotify.md) | Spotify for Creators, which hosts your church's podcast. ChurchKit can post each sermon there as an episode. Spotify also publishes your podcast's feed, which other podcast apps read. | `posting.post`, `posting.find` |
| [YouTube](providers/youtube.md) | Your church's YouTube channel. ChurchKit can post sermon videos there, and clips as Shorts. | `posting.post`, `posting.find`, `posting.clip`, `posting.find-clip` |

### Importing

`importing`. Bringing in sermons you've already posted: the list of what's there, and each recording. Its actions: `fetch`, `list`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [A podcast's feed](providers/podcast.md) | Your podcast's feed, the public web address that lists every episode with its audio file. ChurchKit uses it to bring in sermons you've already posted, from any podcast service. It can't post new episodes. For that, use your podcast's own service, like Spotify. | `importing.list`, `importing.fetch` |
| [YouTube](providers/youtube.md) | Your church's YouTube channel. ChurchKit can post sermon videos there, and clips as Shorts. | `importing.list`, `importing.fetch` |

### Storage

`storage`. Your church's folders for recordings: one for new ones, and one for finished ones. Its actions: `fetch`, `file`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [Google Drive](providers/drive.md) | Your church's Google Drive. ChurchKit picks up new recordings from one folder, and moves them to another when the sermon is done. | `storage.fetch`, `storage.file` |

### Repository

`repository`. The church's own copy of its files, with their history. Only people the church lets in can read it. Its actions: `fetch`, `send`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [GitHub](providers/github.md) | Where your church's files are stored: sermons, services, songs, flows, settings and your agent's notes. ChurchKit saves your changes there, and GitHub rebuilds the website when it needs to. | `repository.send`, `repository.fetch` |

### Sending what was made

`delivery`. Sending something ChurchKit made to where you need it. Its actions: `send`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [Google Drive](providers/drive.md) | Your church's Google Drive. ChurchKit picks up new recordings from one folder, and moves them to another when the sermon is done. | `delivery.send` |
| [Email](providers/email.md) | Email between your agent and your church's people. It reaches people wherever they are, and you have a record of what was asked and answered. Because a sender's address can be faked, your church's rules decide who can ask for what. | `delivery.send` |
| [A folder](providers/folder.md) | A folder on your computer, on your church's network, or one that syncs with a shared drive. | `delivery.send` |
| [GitHub Pages](providers/github-pages.md) | Free hosting for your sermon website. The website has its own public repository on GitHub, which only holds the finished pages. ChurchKit updates it for you. | `delivery.send` |

### Having a website built

`building`. Starting a rebuild of a website that's built somewhere else. Its actions: `start`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [The church's own website](providers/church-website.md) | Your church's main website, when your sermon pages are part of it. It has to be rebuilt before new sermon pages show up. ChurchKit starts the rebuild, and doesn't change anything else there. | `building.start` |

### Notifying

`notify`. Telling someone something, asking a question and waiting for the answer, and taking requests. Its actions: `ask`, `requests`, `tell`. The kit uses [the agent's own chat](providers/chat.md) unless the church chooses another; nothing has to be set up for it.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [The agent's own chat](providers/chat.md) (the default) | The chat you already use with your agent. It's the simplest way for the agent to tell you something or ask a question, and every agent has one. You only see a message when you open the chat. | `notify.tell`, `notify.ask`, `notify.requests` |
| [Email](providers/email.md) | Email between your agent and your church's people. It reaches people wherever they are, and you have a record of what was asked and answered. Because a sender's address can be faked, your church's rules decide who can ask for what. | `notify.tell`, `notify.ask`, `notify.requests` |
| [Muse Network](providers/muse-network.md) | A way for one Muse to talk to another. If your church's agent is Muse and one of your people uses Muse too, your church's Muse can ask theirs a question, and their exact words come back. | `notify.tell`, `notify.ask`, `notify.requests` |

### Answering

`answering`. Reading a transcript, reading a picture, or writing the posts. Your agent does this, unless a tool's `answered_by` names a model to use instead. Either one gets the same instructions, and the answer is checked the same way. Its actions: `answer`. The kit uses [the church's agent](providers/agent.md) unless the church chooses another; nothing has to be set up for it.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [The church's agent](providers/agent.md) (the default) | Your church's own AI agent. It reads transcripts, reads pictures and writes the posts, unless a tool's `answered_by` names another provider. There's nothing to set up. | `answering.answer` |
| [Google Gemini](providers/gemini.md) | Google's AI model. It's optional. Your agent reads the transcripts and writes the posts unless a tool's `answered_by` names Gemini. Use it if you want these steps to run on a schedule with nobody there, or to save your agent's effort on long transcripts. The free tier is enough for a normal week. | `answering.answer` |

### Service planning

`service-planning`. Where the church plans its services: the order of each one, and the lyrics of its songs. Its actions: `library`, `read`, `songs`.

| Provider | What it is | Its actions here |
| --- | --- | --- |
| [ChurchTrac](providers/churchtrac.md) | Church management software. ChurchKit can read your order of service, who leads each part, and your song library with its lyrics. | `service-planning.read`, `service-planning.songs`, `service-planning.library` |

## A provider of the church's own

A church can make providers of its own in `custom/providers/`, called with `custom-` in front of their names ([Make your own](custom.md#a-provider)). One with a `guide.md` beside its `provider.toml` gets a page the same way, written by `uv run kit reference` as `README.md` in its own folder, where GitHub shows it.
