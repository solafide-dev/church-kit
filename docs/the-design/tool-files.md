<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# What tools and providers say about themselves

A contract says what a tool's name stands for. A provider says which tools it offers, and what it needs. [Tools and providers](tools.md) explains both.

A field with a star has to be there. Where a field is open, it links to the question.

## Contract

What a tool's name stands for: what goes in, and what comes out.

> **Not all of it is decided.** Open: [Does a contract say `record.title` or `sermon.title`?](open-questions.md#record-prefix)

**Where it is:** in ChurchKit's list of tools. **Who writes it:** ChurchKit, or a church for a tool of its own. **Its schema:** `spec/schemas/contract.schema.json`

```yaml
name: make-card
title: Make the sermon's picture
about: Makes the sermon's picture from its details, in the church's look.
works_on:
  - sermon
needs:
  - record.title
uses:
  - record.passage
  - record.speaker
  - record.date
gives:
  - record.picture
remade_with:
  - record.title
  - record.passage
  - record.speaker
  - record.date
settings:
  way:
    enum:
      - new
      - template
    description: Whether the agent makes a new one each time, or ChurchKit fills in one design that the church approved.
people_see_it: true
question: Is this picture okay?
was:
  - make-card
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | What stands after the dot. The name stands for this contract, everywhere. | Small letters, digits and hyphens, like `main-channel` |  |
| `title` * | What it does, in a few words. | Text, up to 80 characters |  |
| `about` * | What it does, in a sentence or two. | Text, up to 500 characters |  |
| `works_on` | The kinds of record it can work on. Left out if it isn't about one record. | A list. Each one: `sermon`, `service`, `saved-order`, `song`, `clip`, `person`, `church`, or a kind of the church's own |  |
| `needs` | Fields it can't work without. A step with this tool doesn't run until they're there. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `uses` | Fields it uses if they're there. A step doesn't wait for them, unless the church says so with `requires`. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `gives` | Fields it makes. Each one is there when the tool is done. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `may_give` | Fields it makes if it can, like a passage it found in the transcript. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `changes` | Fields it takes and hands back changed. Every other step that needs one of them waits for the change. [Open](open-questions.md#changed-fields) | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `adds` | Lists that it adds a line to. Several tools can add to the same one. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `begins` | The kind of record it begins, one for each thing it finds. If it can also work on a record that's there, it has `works_on` too. | A kind of record |  |
| `remade_with` | If one of these changes later, what the tool made is out of date. Without it, that's everything in `needs`. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `returns` | What it hands back that isn't saved with a record, like a list of files. | A table: its name, and then a JSON Schema with a `description` |  |
| `settings` | Settings that every provider of this tool has. What's left out when it's used is the `default`, or nothing. | A table: its name, and then a JSON Schema with a `description` |  |
| `must_set` | Settings that have to be given each time, because there's no default that could be right. | A list. Each one: Small letters, digits and underscores, like `sermon_bounds` |  |
| `sends` | Whether something goes out to people, or changes something outside. If so, it goes through the outbox. | `true` or `false` | `false` |
| `late` | If it sends: what to do when it's late. A church can change this. | `send`: Send it anyway<br>`newest`: Send only the newest of its kind<br>`drop`: Drop it once its time is over |  |
| `there_already` | If it sends: what to do if it's there already. | `once`: Never send it twice<br>`replace`: Put the new one in its place |  |
| `people_see_it` | Whether people will see what it makes. The skill for flows asks about an approval for these. | `true` or `false` | `false` |
| `question` | What people are asked if the step has an `approval` line. | Text, up to 200 characters |  |
| `finds` | If it sends: the tool that looks whether it's there. | Small letters, digits and hyphens, like `main-channel` |  |
| `was` | What did this before 0.12. | A list. Each one: Text, up to 60 characters |  |

**What else is checked:**

- A field after `record.` exists on every kind of record in `works_on`.
- A tool that sends has `late` and `there_already`.
- Each name in `must_set` is one of its `settings`.
- Without `works_on` and `begins`, it names no field of a record.

## Provider

One way to do certain tools.

**Where it is:** `providers/<name>/provider.yaml`, or `custom/providers/<name>/provider.yaml`. **Who writes it:** ChurchKit, or a church for a provider of its own. **Its schema:** `spec/schemas/provider.schema.json`

```yaml
name: youtube-browser
title: YouTube by browser
about: The agent posts videos in YouTube Studio, the way a person would.
tools:
  post-video:
    done_by: agent
    takes: use-a-browser
    time_limit: 1 hour
    limits:
      title:
        characters: 100
      words:
        characters: 5000
  find-post:
    done_by: agent
    takes: use-a-browser
works_with:
  agents: any
  agent_can:
    - browser
    - browser-upload
set_up:
  - name: signed-in
    kind: sign-in
    what: The browser is signed in to the church's channel
    how: Open studio.youtube.com and sign in. Leave the browser open at the step that needs a person.
  - name: test-post
    kind: test
    what: The church has seen one test video
    how: Post one sermon so that only people with the link can see it, and show the church.
settings:
  visibility:
    description: Who can see a new video.
    enum:
      - public
      - unlisted
      - private
    default: public
check:
  done_by: agent
  asks: Open the channel. What's the title of the newest video, and when did it go up?
costs:
  money: free
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | Its name, which is also the name of its folder. | Small letters, digits and hyphens, like `main-channel` |  |
| `title` * | What people call it. | Text, up to 60 characters |  |
| `about` * | What it is, in a sentence or two. | Text, up to 500 characters |  |
| `tools` * | The tools it offers. | A table: the tool, from ChurchKit's list or its own, with [fields of its own](#provider-tools) |  |
| `works_with` | What it needs to be able to run. Everything that's left out isn't needed. [Open](open-questions.md#agent-can) | [Fields of its own](#provider-works-with) |  |
| `several` | Whether a church can set it up more than once. | `true` or `false` | `true` |
| `set_up` | What it takes to set it up, in order. Each one has to be done before the provider counts. | A list. [Each line has fields of its own](#provider-set-up) |  |
| `settings` | What a church can choose for everything this provider does. It's written once, where the provider is set up. | A table: its name, and then a JSON Schema with a `description` |  |
| `must_set` | Settings that have to be there before the provider can work. | A list. Each one: Small letters, digits and underscores, like `sermon_bounds` |  |
| `check` * | How to tell that it's working. | [Fields of its own](#provider-check) |  |
| `costs` * | What the church is told before it picks this one. | [Fields of its own](#provider-costs) |  |
| `notes` | What anyone who uses it or mends it has to know about the other side, like how long a video is worked on before it can be seen. | A list. Each one: Text, up to 700 characters |  |
| `was` | What did this before 0.12: the provider and its way. | A list. Each one: Text, up to 60 characters |  |

<a id="provider-tools"></a>

### Provider: `tools`

How this provider does one tool.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `done_by` * | Who does the work. | `code`: A program<br>`agent`: The agent, or a helper, with an agent task<br>`both`: Some parts are code, and some take an AI or a person |  |
| `parts` | If it has several parts: each one, in order. | A list. [Each line has fields of its own](#provider-tools-parts) |  |
| `settings` | Settings that only this provider has for this tool, in addition to the ones in the contract. | A table: its name, and then a JSON Schema with a `description` |  |
| `limits` | What this provider can't take. | A table: the field, with [fields of its own](#provider-tools-limits) |  |
| `takes` | For an agent task: what it takes to do it. | `think`: Only words<br>`use-files`: Files on this computer, like a picture<br>`use-a-browser`: A website and a browser that's signed in there<br>`use-a-connection`: A connection of the agent's own, like its mailbox. No helper has that |  |
| `computer` | What the computer has to have for this tool. | A list. Each one: `home-internet`: A home or office connection. The website turns data centers away |  |
| `uses_tools` | Other tools that it uses, by their names. | A list. Each one: Small letters, digits and hyphens, like `main-channel` |  |
| `time_limit` | For an agent task: how long the agent has before the task is withdrawn. [Open](open-questions.md#task-time) | A number and `minutes`, `hours`, `days` or `weeks`, like `3 hours` | `1 hour` |
| `installed` | Programs it can't run without. | A list. [Each line has fields of its own](#provider-tools-installed) |  |
| `shows_within` | For a tool that sends: how long it can take until something that was sent shows up there. Until then, "it isn't there" isn't believed. [Open](open-questions.md#shows-late) | A number and `minutes`, `hours`, `days` or `weeks`, like `3 hours` | `10 minutes` |
| `quiet_for` | For code: how long it can go without any progress before it counts as stuck. | A number and `minutes`, `hours`, `days` or `weeks`, like `3 hours` | `10 minutes` |
| `heavy` | Whether it needs most of the computer. Only one heavy step runs at a time. | `true` or `false` | `false` |
| `try_again` | Which problems are worth another try. | A list of these:<br>`no-connection`: The internet or the website wasn't there<br>`busy`: The website said to wait<br>`stopped`: The worker was shut down |  |
| `contract` | For a tool of the provider's own: its contract. For a name on ChurchKit's list, there's none here. | [Fields of its own](tool-files.md#contract) |  |

<a id="provider-tools-parts"></a>

#### Provider: tools: `parts`

One part.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Its name. | Small letters, digits and hyphens, like `main-channel` |
| `done_by` * | Who does it. | `code`: A program<br>`agent`: The agent, or a helper<br>`person`: Somebody at the church |
| `takes` | If the agent does it: what it takes. | `think`: Only words<br>`use-files`: Files on this computer, like a picture<br>`use-a-browser`: A website and a browser that's signed in there<br>`use-a-connection`: A connection of the agent's own |
| `about` * | What it does. | Text, up to 200 characters |

<a id="provider-tools-limits"></a>

#### Provider: tools: `limits`

What it can't take.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `characters` | The most characters. | A whole number, 1 or more |
| `long` | The longest it can be. | A number and `minutes`, `hours`, `days` or `weeks`, like `3 hours` |
| `big` | The biggest it can be. | A number and `KB`, `MB` or `GB`, like `256 GB` |
| `kinds` | The kinds of file it takes. | A list. Each one: An ending without the dot, like `mp4` |
| `note` | Anything else, in a sentence. | Text, up to 300 characters |

<a id="provider-tools-installed"></a>

#### Provider: tools: `installed`

One program.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | Its name. | Text, up to 60 characters |  |
| `gets_itself` | Whether ChurchKit gets it by itself when it's first needed. | `true` or `false` | `false` |

<a id="provider-works-with"></a>

### Provider: `works_with`

What it needs to be able to run. Everything that's left out isn't needed.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `agents` | Which agents it works with. | `any`, or a list of `muse`, `grokbot`, `claude` and `codex` | `any` |
| `agent_can` | What the agent has to be able to do. | A list of these:<br>`browser`: Use a browser that stays signed in<br>`browser-upload`: Choose a file from this computer on a website<br>`browser-download`: Save a file from a website to this computer |  |
| `connected_to` | The service that the agent has to have a connection of its own to. | `mail`: Its own mailbox<br>`gmail`: A Gmail account<br>`drive`: Google Drive<br>`github`: GitHub<br>`youtube`: YouTube<br>`facebook`: Facebook<br>`muse-network`: Muse Network |  |

<a id="provider-set-up"></a>

### Provider: `set_up`

One thing.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Its name. | Small letters, digits and hyphens, like `main-channel` |
| `kind` * | What kind of thing it is. | `sign-in`: Someone signs in<br>`key`: A key that's kept outside the repository<br>`program`: A program that's installed<br>`person`: Something that only a person can do or decide, like agreeing to a company's terms<br>`test`: Something is tried once, and the church sees it |
| `what` * | What has to be true. | Text, up to 300 characters |
| `how` * | How to do it. | Text, up to 2,000 characters |
| `key` | If it's a key: the name it's kept under. | Capital letters and underscores, like `GEMINI_API_KEY` |
| `for` | If only some of its tools need it: which ones. | A list. Each one: Small letters, digits and hyphens, like `main-channel` |

<a id="provider-check"></a>

### Provider: `check`

How to tell that it's working.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `done_by` * | Who looks. | `code`: A program<br>`agent`: The agent, with an agent task that takes a real look |
| `asks` * | What is looked at, or what the agent is asked. A yes or no isn't enough. | Text, up to 500 characters |

<a id="provider-costs"></a>

### Provider: `costs`

What the church is told before it picks this one.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `money` * | What it costs. | `free`: Nothing<br>`paid`: Money<br>`depends`: It depends on how much it's used |
| `sends_to` | If the church's words, pictures or recordings go to a company to be worked on: which one. | Text, up to 100 characters |
| `about` | Anything else, in a sentence. | Text, up to 300 characters |

**What else is checked:**

- A tool with a name from ChurchKit's list has no `contract` here, and a tool with any other name has one.
- Each name in `must_set` is one of its `settings`.
- A setting or a limit fits the tool's contract. A provider can take more than the contract, and never needs more.
- A tool done by the agent has a runbook next to this file, `<tool>.md`.
- A setting is shaped by a JSON Schema.
