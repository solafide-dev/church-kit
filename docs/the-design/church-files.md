<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# What a church writes

The files that a church has decided something in: its flows, its settings, and what it built itself. The agent sees and changes them with commands, which check a change before it's saved. The agent shows each change and asks. If whoever asked for it may not change flows, people or settings, the agent tells them so, and offers to pass it on. Only if they want that, [whoever has that permission is asked](lists.md#may-they), and the admins if nobody has it. What's changed by hand in a file [waits for a yes, too](people.md#how-a-change-waits-for-its-yes).

A field with a star has to be there. Where a field is open, it links to the question.

## Flow

What a church wants done with one kind of record, as a list of steps.

> **Partly decided.** [This page](flows.md) says which parts are.

**Where it is:** `flows/<name>.yaml`. **Who writes it:** The church, with its agent. **Its schema:** `spec/schemas/flow.schema.json`

```yaml
title: Sunday's sermon
about: From the recording to YouTube
works_on: sermon
steps:
  - name: details
    tool: churchkit.ask
    settings:
      for:
        - sermon.title
        - sermon.passage
      who:
        - role.pastor
      words: What's the title of today's sermon, and which passage is it?
  - name: recording
    tool: folder.ingest-recording
    retry_every: 5m
    help_after: 2h
    ask:
      who:
        - role.office
  - name: transcript
    tool: whisper.transcribe
  - name: title-card
    tool: churchkit.make-title-card
    requires:
      - sermon.passage
    approval:
      who:
        - role.elder
  - name: video
    tool: churchkit.make-video
    requires:
      - sermon.title_card
  - name: posts
    tool: churchkit.write-posts
    settings:
      for:
        - youtube.post-video
      from_transcript: true
    requires:
      - sermon.transcript
      - sermon.passage
    approval:
      who:
        - role.elder
  - name: youtube
    tool: youtube.post-video
    requires:
      - sermon.posts.youtube.post-video.words
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `title` * | What people call it. | Text, up to 120 characters |
| `about` | What it's for, in a sentence. | Text, up to 300 characters |
| `works_on` * | The kind of record that goes through it. | `sermon`, `service`, `song`, `clip`, `church` for the church as a whole, or a kind of the church's own |
| `steps` * | The steps. Their order doesn't matter. | A list. [Each line has fields of its own](#flow-steps) |

<a id="flow-steps"></a>

### Flow: `steps`

One step.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | What you call this step. You make it up, and each name is used once. | Small letters, digits and hyphens, like `main-channel` |
| `tool` * | Who does it, and what. If the tool works on records that belong to this one, like a sermon's clips, the step does its work once for each of them. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `settings` | Settings for that tool, for this step only. | The settings that the tool has, by name |
| `requires` | What this church wants to wait for, in addition to what the tool needs. | A list. Each one: a field like `sermon.subtitles`, or a step like `step.songs` |
| `exclude` | What this step doesn't take, out of what its tool could fill in, like the title of a livestream, which is the service's and not the sermon's. It isn't filled in from here, and nothing is compared with it. | Fields like `sermon.title` |
| `retry_every` | If the tool finds nothing yet, like no recording: how long ChurchKit waits before it looks again, in the background, as long as the flow is open. If only the agent can look, the agent decides when. Without it, it's looked for again each time the agent comes back to the flow. | A number and `m`, `h` or `d`, put together from large to small, like `5m`, `5h30m` or `2d` |
| `help_after` | If it's still waiting after this time: someone is asked for help, once, and it goes on looking. If they don't answer either, the admins hear that the flow is stuck. If the admins were the ones who were asked, they don't get a second message about it. On a step that waits for a yes or an answer, the admins hear after this time that it's stuck. It's counted from when people were asked. Without it, the agent decides when to ask, and when to say that it's stuck. | A number and `m`, `h` or `d`, put together from large to small, like `5m`, `5h30m` or `2d` |
| `ask` | Who is asked for help. Without it, the admins are. | [Fields of its own](church-files.md#who-is-asked) |
| `approval` | Who has to say yes to what the step made before it's done. One yes covers all of it. Without it, nobody is asked. | [Fields of its own](#flow-steps-approval) |

<a id="flow-steps-approval"></a>

#### Flow: steps: `approval`

Who has to say yes to what the step made before it's done. One yes covers all of it. Without it, nobody is asked.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `who` * | Who is asked. If it's a role that several people have, all of them are asked at once. | A list like `[role.elder]` or `[role.elder, person.ada-vale]` |  |
| `rule` | How it's counted. | `how-many`: As many as `how_many` says<br>`all`: Everyone who is asked<br>`one-of-each`: One for each name in the list, and never the same person twice | `how-many` |
| `how_many` | With the rule `how-many`: how many have to say yes. | A whole number, 1 or more | `1` |
| `covers` | Fields that another step of this flow always makes on the same record, and that this yes is for, too, like a clip's video together with its words. Everything else that the other step made there comes along with it, like the clip's cover, whenever there is one. So that isn't named here. The message goes out when all of it is there, and shows all of it. Until the yes, nothing uses or sends any of it. The step that makes such a field has no `approval` of its own. | A list. Each one: the kind of record, a dot and the field, like `sermon.passage` |  |

**What else is checked:**

- Every tool belongs to a provider that's set up, and the settings fit that tool.
- Every field in `requires` is a field of the record that the step works on, or of the one that the flow works on.
- Every step in `requires` is in the same flow, and no two steps wait for each other.
- What a tool needs is made by a step, is on the record already, or is asked for by a step with `churchkit.ask`. If ChurchKit sees none of these, `churchkit flow show` says so. The flow can still start. It gets stuck there, and the admins hear it.
- No two steps always make the same field.
- Every field that the words of a message name, like `{sermon.title}`, is one that the step needs, or it's under `requires`, or a step that's under `requires` always makes it, like `step.website` the sermon's page. If not, ChurchKit refuses the flow before it runs, and says which field is missing.
- Every field in `exclude` is one that the step's tool makes if it can. What it always makes can't be left out.
- A step that makes a video from sound alone has something to show: the Sermon Title Card, or the fixed picture in its setting `picture`. If the flow has neither, ChurchKit says so before it runs. A film needs neither.
- Everyone in `approval` and `ask` exists: a role from the church's list, or a person.
- Every field in `covers` is one that another step of the same flow always makes, for the same kind of record, and that step has no `approval`. What that step only may make comes along, and isn't named.

## Who is asked

Who is asked for a yes or an answer, and how many yeses it takes. If nobody answers, the admins get one message: that the flow is stuck, why, and how to go on.

```json
{
  "who": ["role.elder"],
  "how_many": 2
}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `who` * | Who is asked. If it's a role that several people have, all of them are asked at once. | A list like `[role.elder]` or `[role.elder, person.ada-vale]` |  |
| `rule` | How it's counted. | `how-many`: As many as `how_many` says<br>`all`: Everyone who is asked<br>`one-of-each`: One for each name in the list, and never the same person twice | `how-many` |
| `how_many` | With the rule `how-many`: how many have to say yes. | A whole number, 1 or more | `1` |

**What else is checked:**

- Everyone who's named can be reached by a provider that also brings replies back.
- There are at least as many people as yeses that are needed. If not, ChurchKit says so when the flow is checked.

## The schedule

Every task that the agent should have on its own schedule. It's a reference: the agent does the scheduling, and compares what it has with this.

> **Partly decided.** [This page](agent.md#the-schedule) says which parts are.

**Where it is:** `config/schedule.yaml`. **Who writes it:** The church, with its agent. **Its schema:** `spec/schemas/schedule.schema.json`

```yaml
tasks:
  - name: what-is-open
    cron: 0 8,12,17 * * *
    prompt: Look at whatever ChurchKit has open, and at what came in by mail, and do what needs you now. If there's
      nothing, say nothing. Use the skill churchkit-flows.
  - name: sunday
    cron: 0 15 * * 0
    prompt: You're responsible for ChurchKit's flow sunday for today's sermon. Start it, do what needs you, and
      come back to it until it's done. Use the skill churchkit-flows.
  - name: clips-from-an-older-sermon
    cron: 0 9 * * 1
    prompt: It's time for clips from an older sermon. Use the skill clips-from-an-older-sermon.
  - name: retreat-reminder
    at: '2026-05-01T09:00:00-05:00'
    about: retreat/b41c7e02-9d35-4f68-8a17-5c0e2f9b6d34
    prompt: Run ChurchKit's flow retreat-reminder for retreat/b41c7e02-9d35-4f68-8a17-5c0e2f9b6d34. Use the skill
      churchkit-flows.
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `tasks` * | Every task. | A list. [Each line has fields of its own](#the-schedule-tasks) |

<a id="the-schedule-tasks"></a>

### The schedule: `tasks`

One task.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Its name. | Small letters, digits and hyphens, like `main-channel` |
| `cron` | When it starts, if it starts again and again. | Cron with five fields, like `0 15 * * 0` for Sundays at three |
| `at` | When it starts, if it starts once. | An ISO 8601 date and time with its offset, like `2026-03-11T12:00:00-05:00` |
| `about` | If the task belongs to one record with a date, like a retreat: which one. That's how ChurchKit knows that the record has its task. If that date changes later, it's in `needs_you` that the task has to move, too. A clip that goes out on a certain day needs no task of its own: [the one that posts clips](clips.md#posting-them-on-their-days) puts it into the outbox for that day. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `prompt` * | What the agent is told when it starts. It has to make sense to an agent that knows nothing else yet. | Text, up to 2,000 characters |

**What else is checked:**

- Each task has `cron` or `at`, and not both.
- Each name is there once.
- The task that every church needs is there: `what-is-open`.
- The record in `about` is there, and it has a date.

## The church's settings

What ChurchKit has to know about a church as a whole.

> **Proposed.** This is a first draft that nobody has agreed to yet.

**Where it is:** `config/church.yaml`. **Who writes it:** The church. **Its schema:** `spec/schemas/church-settings.schema.json`

```yaml
name: Grace Church
location: Springfield, Illinois
website: https://example.org
time_zone: America/Chicago
bible: BSB
contact:
  email: office@example.org
reports: "yes"
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | The church's name. It's used in messages, posts and pictures. | Text, up to 200 characters |  |
| `location` | Where it is, like "Springfield, Illinois". | Text, up to 200 characters |  |
| `website` | The church's own website. | An address that starts with `https://` |  |
| `time_zone` * | The clock that every date and time goes by. | A name from the list of time zones, like `America/Chicago` |  |
| `contact` | The church's own address and number, as everyone can see them on its website. They don't count as private. | [Fields of its own](#the-churchs-settings-contact) |  |
| `bible` | The translation that the church reads from, like `BSB`. It's used where a tool has no setting of its own. | Text, up to 40 characters |  |
| `language` | The language of the services, and of what's written about them. | A language code, like `en` | `en` |
| `clean_up_after` | How long the big files of a sermon stay on the computer after everything from it has been posted: the recording, the evened-out sound and the video, and the video and the sound of its clips. After a cancel, it's how long until an admin is asked about them. | A number and `m`, `h` or `d`, put together from large to small, like `5m`, `5h30m` or `2d` | `14d` |
| `trusted` | Configured providers whose data counts as approved, like the church's planning program. | A list. Each one: the id of a configured provider, like `main-channel` |  |
| `saves_with` | Which configured provider saves the church's work. | The id of a configured provider, like `main-channel` | `github` |
| `kept` | Where the church's services and songs are kept. For people, it's [in `config/people.yaml`](church-files.md#roles), and a kind of the church's own says it itself. | A table: `service` or `song`, and then `repository`: In the church's private repository, in `data/`. That's so if nothing is written<br>`computer`: Only on this computer, in `private/`. If it breaks, they're gone, unless the church has a copy |  |
| `at_once` | How many steps can run at the same time. Without it, it's 2 on a computer with four or more processors, and otherwise 1. | A whole number from 1 to 16 |  |
| `ccli_license` | The church's CCLI license number. It's shown with the words of songs that need a license. | Digits, in quotes, like `"1234567"` |  |
| `updates` | How this church gets new versions of ChurchKit. | [Fields of its own](#the-churchs-settings-updates) |  |
| `reports` | Whether the agent can report problems to the people who make ChurchKit, in public. | `ask`: The church hasn't been asked yet<br>`yes`: It can, without asking each time<br>`no`: It can't, and doesn't ask again | `ask` |

<a id="the-churchs-settings-contact"></a>

### The church's settings: `contact`

The church's own address and number, as everyone can see them on its website. They don't count as private.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `email` | Its email address. | Text, up to 200 characters |
| `phone` | Its phone number, the way the church writes it. | Text, up to 60 characters |
| `address` | Where people find it. | Text, up to 300 characters |

<a id="the-churchs-settings-updates"></a>

### The church's settings: `updates`

How this church gets new versions of ChurchKit.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `look` | Whether ChurchKit says when there's a new version. It looks at the public list once a day, and sends nothing about the church. | `true` or `false` | `true` |
| `stay_on` | A version to stay on. Without it, the newest one is offered. | A version, like `0.12.0` |  |
| `from` | Where new versions come from. | An address that starts with `https://` | `https://github.com/solafide-dev/church-kit.git` |

## Roles

The church's roles, what each one may do, and where its people are kept.

> **Partly decided.** [This page](people.md#roles) says which parts are.

**Where it is:** `config/people.yaml`. **Who writes it:** The church. **Its schema:** `spec/schemas/people-settings.schema.json`

```yaml
roles:
  elder:
    called: Elder
    may:
      - change-sermon
  pastor:
    called: Pastor
  office:
    called: Office
  flow-manager:
    called: Flow manager
    may:
      - change-flow
      - run-flow
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `roles` * | Every role at this church, apart from `admin`. | A table: the role, as it's used in a flow after `role.`, with [fields of its own](#roles-roles) |  |
| `kept` | Where people are kept. | `repository`: In the church's private repository, in `data/people/`<br>`computer`: Only on this computer, in `private/people/`. If it breaks, they're gone, unless the church has a copy | `repository` |
| `look_up_in` | A list of people that the church keeps somewhere else. ChurchKit looks someone up there when it's asked, and keeps nothing of it. | A file like `work/directory.csv`, or the id of a configured provider that has the tool `list-people` |  |

<a id="roles-roles"></a>

### Roles: `roles`

One role.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `called` * | How the church writes it, like "Elder". | Text, up to 80 characters |
| `may` | What everyone with this role may do. Without it, the role only says who's asked. | A list. Each one: a [permission](people.md#permissions), like `run-flow`, or `change-` and a kind of record, like `change-sermon` |

**What else is checked:**

- `admin` isn't written here. It's always there, and has every permission.
- A role that a flow, a setting or a person names, and that isn't on this list, is a mistake.
- A permission like `change-retreat` is for a kind of record that's there.

## The agent

Which agent this church has, and what it can do. ChurchKit compares it with what a provider needs.

**Where it is:** `config/agent.yaml`. **Who writes it:** The church, at setup. **Its schema:** `spec/schemas/agent.schema.json`

```yaml
kind: muse
can:
  - browser
  - browser-upload
  - browser-download
  - start-by-itself
  - reach-admin
  - keep-going
  - background
connected_to:
  mail: {}
  muse-network: {}
  github:
    asks_each_time: true
waits: 10m
helpers:
  - use: gemini
    tools:
      - churchkit.write-summary
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `kind` * | Which agent it is. | `muse`: Muse, by Meta<br>`grokbot`: GrokBot, by xAI<br>`dot`: DOT<br>`grok`: Grok<br>`claude`: Claude Code<br>`codex`: Codex<br>`other`: Any other agent |  |
| `can` | What it can do besides running commands and working with files. | A list of these:<br>`browser`: Use a browser that stays signed in<br>`browser-upload`: Choose a file from this computer on a website<br>`browser-download`: Save a file from a website to this computer<br>`browser-copy`: Copy text out of a website, which it takes to make a key<br>`start-by-itself`: Start on a schedule, with nobody in the chat<br>`reach-admin`: Write to an admin in its main chat when nobody is there, so that they notice<br>`keep-going`: Go on without someone pressing "approve" each time<br>`background`: Leave a program running after the command that started it has ended<br>`safe-storage`: Keep a key in storage of its own, and use it without showing it |  |
| `connected_to` | Services it has a connection of its own to. | A table: one of `mail` (its own mailbox), `gmail`, `drive`, `github`, `youtube`, `facebook` and `muse-network`, with [fields of its own](#the-agent-connected-to) |  |
| `keys_from` | If it has safe storage of its own: the command that puts a key on a request. [Open](open-questions.md#keys) | Text, up to 300 characters |  |
| `waits` | How long it can wait for one command. `churchkit flow wait` never takes longer than that. | A number and `m`, `h` or `d`, put together from large to small, like `5m`, `5h30m` or `2d` | `10m` |
| `helpers` | Who does agent tasks instead of the agent: a new session of it, or another AI. ChurchKit goes down the list and takes the first one that can do the task. If there's none, the agent does it. What a helper can't do goes back to the agent. | A list. [Each line has fields of its own](#the-agent-helpers) |  |

<a id="the-agent-connected-to"></a>

### The agent: `connected_to`

One connection.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `asks_each_time` | Whether someone has to press a button in the agent's app each time it's used. Such a connection can't do anything by itself. | `true` or `false` | `false` |

<a id="the-agent-helpers"></a>

### The agent: `helpers`

One helper.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `use` * | The configured provider that does it, like `gemini`. | The id of a configured provider, like `main-channel` |  |
| `everything` | Whether it gets every task that it can do. | `true` or `false` | `false` |
| `tools` | Which tools' tasks it gets. It can be any tool whose work it can do. | A list. Each one: the id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |  |

**What else is checked:**

- Each thing in `can` was tried at setup, and isn't only claimed. A new agent tries all of it again, and its answers take the place of the old ones.

## Configured provider

A provider that this church has set up, with an id.

> **Partly decided.** [This page](tools.md#a-configured-provider) says which parts are.

**Where it is:** `config/providers/<id>.yaml`. **Who writes it:** The church, with its agent. **Its schema:** `spec/schemas/configured-provider.schema.json`

```yaml
id: main-channel
provider: youtube-browser
account: Grace Church
settings:
  visibility: public
  playlist: Sermons
looks_with: youtube-public
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | What comes before the dot in a flow. You make it up, and it never changes, even if the provider does. | Small letters, digits and hyphens, like `main-channel` |
| `provider` * | Which provider it is. | The name of a provider, like `youtube-browser` |
| `account` | The channel, page, mailbox or folder it belongs to, by its name or its address, like "Grace Church". Each provider says what that is. Two that see the same account say the same here. | Text, up to 200 characters |
| `settings` | What this church always wants here. A step in a flow can still choose something else. | The settings that the provider has, by name |
| `tools` | Settings for one of its tools, for every flow. | A table: the tool, like `write-posts`, and then the settings that the tool has, by name |
| `keys` | If the provider needs a key: the name that this church keeps it under. Two providers of the same kind need two names. [Open](open-questions.md#keys) | A table: the key, like `token`, and then a name in capital letters like `YOUTH_PAGE_TOKEN`, or `store:` and the name it has in the agent's own safe storage, like `store:custom.facebook-page` |
| `looks_with` | Another configured provider that sees the same account. ChurchKit uses it to check what was sent. [Open](open-questions.md#look-with) | The id of a configured provider, like `main-channel` |

**What else is checked:**

- The name of the file is the `id`.
- No key, password or code is in it.
- `account` is there if the provider asks for one.
- The provider in `looks_with` has the same `account`.
- If the provider can be set up only once, there's only one.

## A kind of record of the church's own

Something that a church keeps track of, like a retreat or a class.

> **Carried over.** This comes from how it is today, and what a decision has changed is in it already. We haven't gone over the rest for The Design yet. Open: [What is a field of the church's own called?](open-questions.md#own-kinds)

**Where it is:** `custom/kinds/<name>.yaml`. **Who writes it:** A church, with its agent. **Its schema:** `spec/schemas/own-kind.schema.json`

```yaml
name: retreat
title: Retreat
about: A weekend away.
fields:
  title:
    $ref: sermon.schema.json#/properties/title
    description: What it's called.
  date:
    $ref: common.schema.json#/$defs/date
    description: The first day.
  camp:
    type: string
    maxLength: 200
    description: Where it is.
needs:
  - title
  - date
told_apart_by:
  - date
  - title
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | Its name. In a flow, it's what `works_on` says and what comes before the dot. | Small letters, digits and hyphens, like `main-channel` |  |
| `title` * | What people call one. | Text, up to 80 characters |  |
| `about` * | What it is, in a sentence. | Text, up to 300 characters |  |
| `fields` * | Its fields. A field can point to one that ChurchKit has, like a sermon's `title_card` or `posts`, or have a shape of its own. It can't be a recording or a transcript. | A table: the field, and then a JSON Schema with a `description` |  |
| `needs` * | Fields that every one has. | A list. Each one: small letters, digits and underscores, like `sermon_bounds` |  |
| `told_apart_by` * | Fields that tell one from another. ChurchKit shows them next to the id, and points out two that are the same. | A list. Each one: small letters, digits and underscores, like `sermon_bounds` |  |
| `kept` | Where the records are kept. | `repository`: With everything else, in `data/own/`<br>`computer`: Only on this computer, in `private/`. Its runs, its questions and what it has in the outbox are there too | `repository` |

## A field of the church's own

One more field on a kind of record that ChurchKit has, like a link to the handout on every sermon.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [What is a field of the church's own called?](open-questions.md#own-kinds)

**Where it is:** `custom/fields/<name>.yaml`. **Who writes it:** A church, with its agent. **Its schema:** `spec/schemas/own-field.schema.json`

```yaml
name: handout
title: Handout
about: The page that people got on Sunday.
kind: sermon
shape:
  $ref: common.schema.json#/$defs/address
  description: Its address.
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Its name. In a flow, it's `sermon.own.` and this name. | Small letters, digits and underscores, like `sermon_bounds` |
| `title` * | What people call it. | Text, up to 80 characters |
| `about` | What it's for, in a sentence. | Text, up to 300 characters |
| `kind` * | Which kind of record has it. | A kind of record, like `sermon` |
| `shape` * | Its shape. | A JSON Schema with a `description` |

## A rule of the church's own

Something that has to be true before a record goes out. What breaks it is held, and an admin is asked whether it should go out anyway.

> **Partly decided.** [This page](flows.md) says which parts are.

**Where it is:** `custom/rules/<name>.yaml`. **Who writes it:** A church, with its agent. **Its schema:** `spec/schemas/rule.schema.json`

```yaml
name: passage-on-every-sermon
title: Every sermon has a passage
for: sermon
needs:
  - sermon.passage
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Its name. | Small letters, digits and hyphens, like `main-channel` |
| `title` * | What it says, in a few words. | Text, up to 120 characters |
| `about` | Why, in a sentence. | Text, up to 300 characters |
| `for` * | The kind of record it's about. | A kind of record |
| `needs` | Fields that have to be there. | A list. Each one: the kind of record, a dot and the field, like `sermon.passage` |
| `shapes` | Fields that have to fit a shape of the church's own. | A table: the field, like `sermon.title`, and then a JSON Schema with a `description` |
| `since` | Leave out records from before this day, so that old ones aren't held to a new rule. | A date, like `2026-03-08` |
