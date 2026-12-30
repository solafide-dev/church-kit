# Providers

A provider does the work of a tool. YouTube is one, and so are Gmail, Whisper and ChurchKit itself.

## What makes something a provider

Ask one question: **would a church ever choose it?**

- **Whisper is a provider.** It transcribes. Something else could do that too, and it might be faster, cost more, or send the recording to another company. A church can choose.
- **ffmpeg isn't.** It's a program that ChurchKit uses to work with sound and video. No church needs to pick another one, so it's only something that has to be installed.

It doesn't matter whether a provider is on the internet or on the church's own computer.

## Provider and configured provider

```mermaid
flowchart LR
  p["<b>Provider</b><br>YouTube by browser<br>comes with ChurchKit"]
  a["<b>Configured provider</b><br>main-channel"]
  b["<b>Configured provider</b><br>youth-channel"]
  s1["main-channel.post-video"]
  s2["youth-channel.post-video"]

  p -->|set up as| a
  p -->|set up as| b
  a --> s1
  b --> s2
```

A **provider** comes with ChurchKit, or a church builds one. It says which tools it offers and how they're done.

A **configured provider** is one that this church has set up. It has an id, and that's what stands before the dot in a flow. If a church only has one YouTube channel, the id can simply be `youtube`.

## One way each

A provider is **one way** to do something. YouTube by browser and YouTube with a key are two providers. They need different things, they break differently, and they're fixed differently.

If a church switches from one to the other, it keeps the id. Its flows still say `main-channel.post-video`, and ChurchKit still knows which sermons are already there.

A provider never tries a second way by itself. If it can't do the work, it says so.

## What comes with ChurchKit

| Provider | Its tools | Who does the work | Works with |
| --- | --- | --- | --- |
| ChurchKit | Everything that needs nothing from outside: `level-audio`, `make-subtitles`, `make-card`, `approve` and more | Code and the agent | Always there |
| Whisper | `transcribe` | Code | Anywhere. Faster with a graphics card |
| YouTube by browser | `post-video`, `post-short`, `find-post`, `read-post`, `change-post`, `hide-post` | The agent | Any agent with a browser |
| YouTube's public pages | `list-sermons`, `get-recording`, `find-post`, `read-post` | Code | A home or office connection |
| Facebook by browser | `post-video`, `post-message`, `post-short`, `post-story`, `find-post`, `read-post`, `change-post` | The agent | Any agent with a browser |
| Facebook with a token | The same | Code | Anywhere |
| Spotify by browser | `post-audio`, `find-post`, `read-post` | The agent | Any agent with a browser |
| A podcast feed | `list-sermons`, `get-recording` | Code | Anywhere |
| Drive by browser | `take-in-recording`, `list-files`, `get-file`, `put-file` | The agent | Any agent with a browser |
| Drive with a script | The same | Code | Anywhere |
| The agent's own Drive connection | The same | The agent | Agents that have one |
| A folder on the computer | The same | Code | Anywhere |
| Muse Mail | `send-message`, `read-replies` | The agent | Muse |
| A connected Gmail account | `send-message`, `read-replies` | The agent | Agents that can connect one |
| A mail server | `send-message` | Code | Anywhere |
| Muse Network | `send-message`, `read-replies` | The agent | Muse |
| The agent's chat | `send-message`, `read-replies` | The agent | Any agent |
| ChurchTrac by browser | `read-service`, `read-songs` | The agent | Any agent with a browser |
| GitHub | `save-work`, `get-work` | Code | Anywhere |
| GitHub through the agent | `save-work`, `get-work` | The agent | Agents that can connect to it |
| GitHub Pages | `publish-website` | Code | Anywhere |
| A web host | `publish-website` | Code | Anywhere |
| Gemini | `think` | Code | Anywhere |

A tool that uses another one needs a provider that can do all of it. Asking for approval takes `send-message` and `read-replies`, so a mail server that can only send isn't enough. It's fine for a reminder.

## What a provider says about itself

Each one has a folder with these in it:

| Field | What it says |
| --- | --- |
| `name`, `title`, `about` | What it's called, and what it is, in a sentence |
| `tools` | The tools it offers: names from ChurchKit's list, and its own |
| `done_by` | Code, or the agent |
| `works_with` | Any agent, or only some, and whether it needs a certain kind of computer |
| `several` | Whether a church can set it up more than once |
| `asks_for` | What it takes to set it up: a sign-in, a key, an address |
| `settings` | What a church can choose, like who can see a new video |
| `rules` | What it can't take: how long a title can be, how big a file can be |
| `check` | How to tell that it's working |
| `costs` | What it costs, and whether the church's words go to another company |

If the agent does the work, the folder also has a **runbook** for each tool: the exact steps to follow on that website ([Agent tasks](agent-tasks.md#runbooks-and-notes)).

## What a church sets up

Each configured provider has a file of its own, like `config/providers/main-channel.yaml`:

```yaml
id: main-channel
provider: youtube-browser
account: Grace Church
settings:
  visibility: public
  playlist: Sermons
looks_with: youtube-public
```

| Field | What it says |
| --- | --- |
| `id` | What stands before the dot. You make it up, and each id is used once |
| `provider` | Which provider it is |
| `account` | The channel, page, mailbox or folder it belongs to |
| `settings` | What this church always wants there. A step in a flow can still choose something else |
| `looks_with` | Another provider that sees the same account. ChurchKit uses it to check what was posted |

There's never a key, a password or a code in it.

**Looking is different from sending.** The agent may post a video in a browser, but YouTube's public pages can show that it's really there, and code can read those. If only the agent can look, it gets a separate agent task that asks what's there, and doesn't say what
it should find.

## Is it working?

ChurchKit keeps track of that for each one, so nobody has to remember what's signed in where: whether it works, when it last did, when it was last checked, and which computer it's signed in on.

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

It only counts after its check has passed. Nobody can just say that it works.

- **If code does the work,** code checks it: it asks who's signed in.
- **If the agent does the work,** it gets an agent task that takes a real look, like "Open the channel. What's the title of the newest video?" ChurchKit compares the answer with what it knows. "Yes, it works" isn't an answer.

A check never posts or changes anything. When a provider that posts is first set up, the church also sees one real test post.

ChurchKit checks a provider before a flow that uses it. If the agent has to do the check and the provider worked in the past seven days, it isn't checked again.

## Setting one up

```mermaid
flowchart TD
  want["The church says what it wants:<br>sermons on YouTube"]
  show["ChurchKit shows the providers that work<br>with this agent, and what each one costs"]
  pick["The church picks one,<br>and gives it an id"]
  sign["Someone signs in, if it takes a person"]
  check{"Does the check<br>pass?"}
  help["ChurchKit says what to do"]
  test["The church sees one test"]
  ok(["It's ready to use in a flow"])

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

If ChurchKit doesn't have what a church needs, the agent can build a provider in `custom/providers/`. That's also where a church's own tools go: every tool belongs to a provider.

It can offer tools from ChurchKit's list, like a `vimeo` provider that offers `post-video`. Every flow can use it right away. It can also offer tools with names of its own.

Its tools get the same treatment as all the others: approvals, the outbox, workers, agent tasks and the log work without any extra effort. An update never touches it.

A tool that sends has to say so. ChurchKit can't stop a program that someone wrote to go around that, so a church's own provider is looked over before it's used, and an admin says yes to it.
