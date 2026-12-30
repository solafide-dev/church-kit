# Providers and connections

A tool doesn't know anything about YouTube, Gmail or Drive. This page explains what's in between, from the tool to the place where something ends up.

```mermaid
flowchart LR
  tool["<b>Tool</b><br>Post"]
  cap["<b>Capability</b><br>post-video"]
  provider["<b>Provider</b><br>YouTube by browser"]
  conn["<b>Connection</b><br>signed in as<br>the church"]
  place["<b>Place</b><br>the church's<br>channel"]

  tool -->|needs| cap
  cap -->|offered by| provider
  provider -->|hooked up by| conn
  conn -->|reaches| place
```

| Word | The question it answers | Who it belongs to |
| --- | --- | --- |
| **Capability** | What can be asked for, and what comes back? | ChurchKit |
| **Provider** | How is it done? | ChurchKit, or a church that adds its own |
| **Connection** | With whose sign-in? | The church |
| **Place** | Where does it end up? | The church |

## Capabilities

A capability is a contract. It's written once, and every provider that offers it has to keep it. ChurchKit checks what comes back.

Every one of them can also end without a result, and says which kind it is: **the connection is broken**, **it was refused**, or **it isn't clear what happened**, always with the reason. That's what decides whether something waits,
fails, or is looked for first.

**Putting something where people see it**

| Capability | What goes in | What comes back |
| --- | --- | --- |
| `post-video` | The video, title, description, picture, subtitles, the day it was preached, and who can see it | The link, the place's own id, and when it went up |
| `post-audio` | The audio, title, description and picture | The same |
| `post-message` | The words, with a picture, a video or a link | The same |
| `post-short` | An upright video and its words | The same |
| `post-story` | A picture or a short video | The place's own id, and when it's gone again |
| `find-post` | The sermon or clip | The link and the id, or "not there" |
| `read-post` | The link | What's really there: the title, the words, and who can see it |
| `change-post` | The link, and what should be different | What's there now |
| `hide-post` | The link | Whether it's hidden |
| `publish-website` | The finished website | The address, and which version is up |

**Reaching a person**

| Capability | What goes in | What comes back |
| --- | --- | --- |
| `send-message` | The person, the words, and any files | That it was sent, and an id to find replies by |
| `read-replies` | That id | Each reply: who it's from, when, and their exact words |

**Files**

| Capability | What goes in | What comes back |
| --- | --- | --- |
| `list-files` | A folder | The files in it, with their dates and sizes |
| `get-file` | A file | The file, on this computer |
| `put-file` | A file, a folder and a name | Where it is now |

**Bringing in what a church already has**

| Capability | What goes in | What comes back |
| --- | --- | --- |
| `list-sermons` | A channel, a playlist or a feed | Each sermon there, with its title, date and length |
| `get-recording` | One of them | The recording, on this computer |
| `read-service` | A date | The order of service |
| `read-songs` | A service, or the whole library | The songs, with their words |

**ChurchKit's own needs**

| Capability | What goes in | What comes back |
| --- | --- | --- |
| `save-work` | The church's changed files | That they're saved, and as which version |
| `get-work` | Nothing | What others have saved |

**What a helper can do**

| Capability | What goes in | What comes back |
| --- | --- | --- |
| `think` | An agent task that only takes words | The answer |
| `use-files` | An agent task with files on this computer | The answer, and the files it made |
| `use-a-browser` | An agent task on a website | The answer |

[Agent tasks](agent-tasks.md) explains how they're used.

A tool names what it needs, and nothing more. Asking for approval needs `send-message` and `read-replies`, so a mail server that can only send isn't enough for that. It's fine for a
reminder.

A church can add a capability of its own, in `custom/capabilities/`, with a tool that needs it and a provider that offers it.

## Providers

A provider is **one way** to do something. YouTube by browser and YouTube with a key are two providers. They need different things, they break differently, and they're fixed
differently.

| Provider | Offers | Who does the work | Works with |
| --- | --- | --- | --- |
| YouTube by browser | `post-video`, `post-short`, `find-post`, `read-post`, `change-post`, `hide-post` | The agent | Any agent with a browser |
| YouTube's public pages | `list-sermons`, `get-recording`, `find-post`, `read-post` | Code | A home or office connection |
| Facebook by browser | `post-video`, `post-message`, `post-short`, `post-story`, `find-post`, `read-post`, `change-post` | The agent | Any agent with a browser |
| Facebook with a token | The same | Code | Anywhere |
| Spotify by browser | `post-audio`, `find-post`, `read-post` | The agent | Any agent with a browser |
| A podcast feed | `list-sermons`, `get-recording` | Code | Anywhere |
| Drive by browser | `list-files`, `get-file`, `put-file` | The agent | Any agent with a browser |
| Drive with a script | `list-files`, `get-file`, `put-file` | Code | Anywhere |
| The agent's own Drive connection | `list-files`, `get-file`, `put-file` | The agent | Agents that have one |
| A folder on the computer | `list-files`, `get-file`, `put-file` | Code | Anywhere |
| Muse Mail | `send-message`, `read-replies` | The agent | Muse |
| A connected Gmail account | `send-message`, `read-replies` | The agent | Agents that can connect one |
| A mail server | `send-message` | Code | Anywhere |
| Muse Network | `send-message`, `read-replies` | The agent | Muse |
| The agent's chat | `send-message`, `read-replies` | The agent | Any agent |
| ChurchTrac by browser | `read-service`, `read-songs` | The agent | Any agent with a browser |
| GitHub | `save-work`, `get-work` | Code | Anywhere |
| GitHub through the agent | `save-work`, `get-work` | The agent | Agents that have a connection to it |
| GitHub Pages | `publish-website` | Code | Anywhere |
| A web host | `publish-website` | Code | Anywhere |
| Gemini | `think` | Code | Anywhere |

If another agent has a mailbox or a Drive connection of its own, that's a provider of its own too.

A file that's put in a folder always has its date and its sermon in its name, so this week's never replaces last week's.

### What a provider says about itself

Each one has a folder with a `provider.toml` in it:

| Field | What it says |
| --- | --- |
| `name`, `title`, `about` | What it's called, and what it is, in a sentence |
| `offers` | Its capabilities |
| `done_by` | Code, or the agent |
| `works_with` | Any agent, or only some, and whether it needs a certain kind of computer or connection |
| `reaches` | The kind of place, like a YouTube channel. Empty if there isn't one |
| `connections` | Whether a church can have one, or several with names |
| `asks_for` | What it takes to connect: a sign-in, a key, an address. Never the key itself |
| `check` | How to tell that it's working |
| `limits` | What it can't do, like videos over a certain size |
| `costs` | What it costs, and whether the church's words go to another company |

If the agent does the work, the folder also has a **runbook** for each capability: the exact steps to follow on that website ([Agent tasks](agent-tasks.md)).

A provider never tries a second way by itself. If it can't do the work, it says so, and what was meant to go out waits in the outbox. A church that really needs a backup can add a tool of its own that tries one and then the other.

## Connections

A connection is the church's own hookup to a provider. ChurchKit keeps the list, so nobody has to remember what's signed in where.

```json
{
  "connection": "youtube",
  "provider": "youtube-browser",
  "account": "Grace Church's channel",
  "signed_in": "in the agent's browser",
  "computer": "the agent's",
  "state": "works",
  "last_worked": "2026-03-08T18:22:41Z",
  "last_check": "2026-03-08T13:00:05Z",
  "set_up_by": "ada-vale",
  "set_up": "2026-01-14T15:30:00Z"
}
```

The record never has a key, a password or a code in it. It only says where the sign-in is: in the agent, in a browser, or in a file on this computer that's never saved to the
repository. It also says which computer that is, since another one isn't signed in.

```mermaid
flowchart TD
  new["new"]
  works["works"]
  broken["broken"]
  off(["off"])

  new -->|the check passes| works
  works -->|the check fails,<br>or the work does| broken
  broken -->|the check passes| works
  works -->|the church turns it off| off
  broken -->|the church turns it off| off
```

### The check

A connection only counts after its check has passed. Nobody can just say that it works.

- **If code does the work,** code checks it: it asks the place who's signed in.
- **If the agent does the work,** it gets an agent task that takes a real look, like "Open the channel. What's the title of the newest video?" ChurchKit compares the answer with
  what it knows. "Yes, it works" isn't an answer.

A check never posts or changes anything. When a connection is first set up, the church also sees one real test post, if the provider can post.

ChurchKit checks a connection before a flow that needs it. If the agent has to do the check and the connection worked in the past seven days, it isn't checked again.

### Which connection is used

Most churches have one connection for each thing, so there's nothing to choose. If there are two that could do it:

1. The step in the flow says which: `connection: youth`, in its settings.
2. Otherwise, it's the one that the place names.
3. Otherwise, ChurchKit asks when the flow is set up. It never picks one on its own.

**Looking is different from sending.** To see whether a video is up, ChurchKit uses a provider where code does the work, if the place has one. YouTube's public pages can show a video that the agent posted in a browser. If only the agent can look, it
gets a separate agent task that asks what's there, and doesn't say what it should find.

## Places

A place is where something ends up. It's kept apart from the provider, so a church can switch from a browser to a key and still have the same channel with the same videos on it.

| Field | What it says |
| --- | --- |
| `name` | What the church calls it: `youtube`, `youth-youtube` |
| `kind` | What it is: a YouTube channel, a Facebook page, a folder, a website |
| `address` | Where it is |
| `connection` | How it's reached |
| `rules` | How long a title can be, how long a video can be, whether it needs a picture |
| `usually` | What this church always wants there, like who can see a new video |

The rules for a kind of place are written once, and every provider that reaches it uses them. Which sermons are already there is kept with each sermon, not with the provider.

People aren't places. How someone is reached is kept with that person ([Approvals and asking](approvals-and-asking.md)).

## Setting one up

```mermaid
flowchart TD
  want["The church says what it wants:<br>sermons on YouTube"]
  show["ChurchKit shows the providers that work<br>with this agent, and what each one costs"]
  pick["The church picks one"]
  sign["Someone signs in, if it takes a person"]
  check{"Does the check<br>pass?"}
  help["ChurchKit says what to do"]
  test["The church sees one test"]
  ok(["The connection works"])

  want --> show
  show --> pick
  pick --> sign
  sign --> check
  check -->|no| help
  help --> check
  check -->|yes| test
  test --> ok
```

## A church's own provider

If ChurchKit doesn't have a provider for something, a church can add one in `custom/providers/`. It names the capabilities it offers and keeps their contracts. Every tool that needs one of them can use it
right away.
