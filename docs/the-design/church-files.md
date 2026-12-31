<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# What a church writes

The files that a church has decided something in: its flows, its settings, and what it built itself. The agent sees and changes them with commands, which check a change before it's saved. [A change counts after a yes](people.md#how-a-change-waits-for-its-yes).

A field with a star has to be there. Where a field is open, it links to the question.

## Flow

What a church wants done with one kind of record, as a list of steps.

> **Partly decided.** [This page](flows.md) says which parts are.

**Where it is:** `flows/<name>.yaml`. **Who writes it:** The church, with its agent. **Its schema:** `spec/schemas/flow.schema.json`

```yaml
title: Sunday's sermon
about: From the recording to YouTube, Facebook and the website
works_on: sermon
max_copies: 1
when_full: replace
give_up_after: P6D
steps:
  - name: recording
    tool: folder.ingest-recording
    retry_every: PT5M
    ask_after: PT2H
  - name: transcript
    tool: whisper.transcribe
  - name: picture
    tool: churchkit.make-picture
    requires:
      - sermon.passage
    approval:
      who:
        - title.elder
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `title` * | What people call it. | Text, up to 120 characters |  |
| `about` | What it's for, in a sentence. | Text, up to 300 characters |  |
| `works_on` * | The kind of record that goes through it. | `sermon`, `service`, `song`, `clip`, `church` for the church as a whole, or a kind of the church's own |  |
| `max_copies` * | How many copies of this flow can run at the same time. Each one works on another record. One that's finished doesn't count. | A whole number, 1 or more |  |
| `when_full` * | What happens when it starts and that many are running already. | `replace`: The oldest one ends, and the new one starts. That's for a flow like Sunday's, where the last one shouldn't be in the way. If the new one is for an earlier day, it waits instead<br>`wait`: The new one waits until there's room. That's for a flow that works through many, like an archive |  |
| `give_up_after` | How long one run can go on without being finished. Then it ends, and whoever `problems` names hears what's missing. Without it, a run goes on until it's finished, stopped or replaced. [Open](open-questions.md#waiting-fields) | An ISO 8601 duration, like `PT5M` for five minutes, `PT2H` for two hours or `P2D` for two days |  |
| `ahead` | For a flow of clips: whether they can go out before their sermon has its yeses, like a clip that invites people for Sunday. | `true` or `false` | `false` |
| `steps` * | The steps. Their order doesn't matter. | A list. [Each line has fields of its own](#flow-steps) |  |

<a id="flow-steps"></a>

### Flow: `steps`

One step.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | What you call this step. You make it up, and each name is used once. | Small letters, digits and hyphens, like `main-channel` |
| `tool` * | Who does it, and what. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `settings` | Settings for that tool, for this step only. | The settings that the tool has, by name |
| `requires` | What this church wants to wait for, in addition to what the tool needs. | A list. Each one: a field like `sermon.subtitles`, or a step like `step.songs` |
| `retry_every` | If the tool finds nothing yet, like no recording: how long to wait before it looks again, as long as the flow is running. If code does the looking, it does so in the background. If the agent does, it's when the agent is told to look again. Without it, it's looked for again each time the agent comes back to the flow. [Open](open-questions.md#waiting-fields) | An ISO 8601 duration, like `PT5M` for five minutes, `PT2H` for two hours or `P2D` for two days |
| `ask_after` | If it's still waiting after this time: a person is asked for help. It goes on looking. Without it, nobody is asked. [Open](open-questions.md#waiting-fields) | An ISO 8601 duration, like `PT5M` for five minutes, `PT2H` for two hours or `P2D` for two days |
| `ask` | Who is asked for help. Without it, it's whoever `missing` in the church's settings names. | [Fields of its own](church-files.md#who-is-asked) |
| `approval` | Who has to say yes to what the step made before it's done. Without it, nobody is asked. | [Fields of its own](church-files.md#who-is-asked) |

**What else is checked:**

- Every tool belongs to a provider that's set up, and the settings fit that tool.
- Every field in `requires` is a field of the record that the flow works on.
- Every step in `requires` is in the same flow, and no two steps wait for each other.
- What a tool needs and no step makes is something that a person can give.
- No two steps always make the same field.
- A step with `ask` has `ask_after`, and `ask_after` isn't longer than `give_up_after`.
- Everyone in `approval` and `ask` exists: a title from the church's list, a role, or a person.

## Who is asked

Who is asked for a yes or an answer, and what happens if none comes.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet. Open: [How does a church say who's asked, and when it's enough?](open-questions.md#who-asked)

```json
{
  "who": ["title.elder"],
  "how_many": 2,
  "if_nobody_answers": [{"after": "P1D", "ask": ["title.admin"]}]
}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `who` * | Who is asked. If it's a title that several people have, all of them are asked at once. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` |  |
| `rule` | How it's counted. | `how-many`: As many as `how_many` says<br>`all`: Everyone who is asked<br>`one-of-each`: One for each name in the list, and never the same person twice | `how-many` |
| `how_many` | With the rule `how-many`: how many have to say yes. | A whole number, 1 or more | `1` |
| `in_turn` | Ask one person at a time, and wait this long before asking the next. Without it, everyone is asked at once. | An ISO 8601 duration, like `PT5M` for five minutes, `PT2H` for two hours or `P2D` for two days |  |
| `if_nobody_answers` | What happens as long as the yeses that are needed aren't there. Each line starts counting when the one before it was asked. After the last one, whoever it asked has a day, and then an admin hears about it. | A list. [Each line has fields of its own](#who-is-asked-if-nobody-answers) |  |

<a id="who-is-asked-if-nobody-answers"></a>

### Who is asked: `if_nobody_answers`

One line.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `after` * | How long to wait. | An ISO 8601 duration, like `PT5M` for five minutes, `PT2H` for two hours or `P2D` for two days |  |
| `ask` | Who is asked next. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` |  |
| `another_way` | Ask the same people again, by the next way they can be reached, instead of asking someone else. | `true` or `false` | `false` |
| `can_approve` | Whether their yes counts. If not, they're asked to go and find out, and what they bring back is shown to those who can approve. | `true` or `false` | `true` |

**What else is checked:**

- Everyone who's named can be reached by a provider that also brings replies back.
- A line in `if_nobody_answers` has `ask` or `another_way`, and not both.
- There are at least as many people as yeses that are needed. If not, ChurchKit says so when the flow is checked.

## The schedule

Every task that the agent should have on its own schedule. It's a reference: the agent does the scheduling, and compares what it has with this.

> **Partly decided.** [This page](agent.md#the-schedule) says which parts are. Open: [What does a task on the schedule say?](open-questions.md#schedule-task), [What has to be on the schedule: one look a day, or a check for each thing?](open-questions.md#schedule-list)

**Where it is:** `config/schedule.yaml`. **Who writes it:** The church, with its agent. **Its schema:** `spec/schemas/schedule.schema.json`

```yaml
tasks:
  - name: every-morning
    cron: 0 9 * * *
    prompt: Look after everything that ChurchKit has open, until there's nothing left that you can do now. Use the
      skill churchkit-flows.
  - name: sunday
    cron: 0 15 * * 0
    prompt: Run ChurchKit's flow sunday for today's sermon, and stay with it until it's over. Use the skill churchkit-flows.
  - name: clips-from-an-older-sermon
    cron: 0 9 * * 1
    prompt: It's time for clips from an older sermon. Use the skill clips-from-an-older-sermon.
  - name: retreat-reminder
    at: '2026-05-01T09:00:00-05:00'
    prompt: Run ChurchKit's flow retreat-reminder for the retreat on May 29. Use the skill churchkit-flows.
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
| `prompt` * | What the agent is told when it starts. It has to make sense to an agent that knows nothing else yet. | Text, up to 2,000 characters |

**What else is checked:**

- Each task has `cron` or `at`, and not both.
- Each name is there once.
- The task that every church needs is there: `every-morning`.

## The church's settings

What ChurchKit has to know about a church as a whole.

> **Proposed.** This is a first draft that nobody has agreed to yet.

**Where it is:** `config/church.yaml`. **Who writes it:** The church. **Its schema:** `spec/schemas/church-settings.schema.json`

```yaml
name: Grace Church
location: Springfield, Ohio
website: https://example.org
time_zone: America/Chicago
bible: BSB
contact:
  email: office@example.org
missing:
  who:
    - role.preacher
  if_nobody_answers:
    - after: PT3H
      ask:
        - title.admin
reports: "yes"
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | The church's name. It's used in messages, posts and pictures. | Text, up to 200 characters |  |
| `location` | Where it is, like "Springfield, Ohio". | Text, up to 200 characters |  |
| `website` | The church's own website. | An address that starts with `https://` |  |
| `time_zone` * | The clock that every date and time goes by. | A name from the list of time zones, like `America/Chicago` |  |
| `contact` | The church's own address and number, as everyone can see them on its website. They don't count as private. | [Fields of its own](#the-churchs-settings-contact) |  |
| `quiet_hours` | When ChurchKit writes to nobody, by the church's clock. What comes up then waits until it's over. [Open](open-questions.md#numbers) | [Fields of its own](#the-churchs-settings-quiet-hours) |  |
| `bible` | The translation that the church reads from, like `BSB`. It's used where a tool has no setting of its own. | Text, up to 40 characters |  |
| `language` | The language of the services, and of what's written about them. | A language code, like `en` | `en` |
| `clean_up_after` | How long the big files of a sermon stay on the computer after everything from it has been posted: the recording, the evened-out sound and the video. | An ISO 8601 duration, like `PT5M` for five minutes, `PT2H` for two hours or `P2D` for two days | `P7D` |
| `missing` | Who is asked for something that's missing, like a title. Without it, an admin is. [Open](open-questions.md#ask-when) | [Fields of its own](church-files.md#who-is-asked) |  |
| `problems` | Who hears when something breaks. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` | `["title.admin"]` |
| `trusted` | Configured providers whose data counts as approved, like the church's planning program. | A list. Each one: the id of a configured provider, like `main-channel` |  |
| `saves_with` | Which configured provider saves the church's work. | The id of a configured provider, like `main-channel` | `github` |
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

<a id="the-churchs-settings-quiet-hours"></a>

### The church's settings: `quiet_hours`

When ChurchKit writes to nobody, by the church's clock. What comes up then waits until it's over.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `from` | When it begins. | A time on a 24-hour clock, like `10:30` | `20:00` |
| `to` | When it ends. | A time on a 24-hour clock, like `10:30` | `08:00` |

<a id="the-churchs-settings-updates"></a>

### The church's settings: `updates`

How this church gets new versions of ChurchKit.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `look` | Whether ChurchKit says when there's a new version. It looks at the public list once a day, and sends nothing about the church. | `true` or `false` | `true` |
| `stay_on` | A version to stay on. Without it, the newest one is offered. | A version, like `0.12.0` |  |
| `from` | Where new versions come from. | An address that starts with `https://` | `https://github.com/solafide-dev/church-kit.git` |

## Titles

The titles that a church uses.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [Is there a list of titles, or can any word be one?](open-questions.md#titles-list)

**Where it is:** `config/people.yaml`. **Who writes it:** The church. **Its schema:** `spec/schemas/people-settings.schema.json`

```yaml
titles:
  admin:
    called: Admin
  elder:
    called: Elder
  pastor:
    called: Pastor
    counts_as:
      - elder
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `titles` * | Every title at this church. | A table: the title, as it's used in a flow after `title.`, with [fields of its own](#titles-titles) |  |
| `kept` | Where people are kept. | `repository`: In the church's private repository, in `data/people/`<br>`computer`: Only on the computer that sends, in `private/people/`. If it breaks, they're gone, unless the church has a copy | `repository` |
| `look_up_in` | A list of people that the church keeps somewhere else. ChurchKit looks someone up there when it's asked, and keeps nothing of it. | A file like `work/directory.csv`, or the id of a configured provider that has the tool `list-people` |  |

<a id="titles-titles"></a>

### Titles: `titles`

One title.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `called` * | How the church writes it, like "Elder". | Text, up to 80 characters |
| `counts_as` | Titles that this one includes. If a pastor counts as an elder, asking an elder can mean the pastor. It goes on through all of them. | A list. Each one: a title from the church's list, like `elder` |

**What else is checked:**

- `admin` is always on the list.

## Who may do what

What takes someone's yes at this church, apart from the steps of a flow.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet. New: a yes for what changed in `custom/`, and for a new version, who can correct something if `correct` is left out. Open: [What takes a yes besides the steps of a flow?](open-questions.md#who-may)

**Where it is:** `config/who-may.yaml`. **Who writes it:** The church. **Its schema:** `spec/schemas/who-may.schema.json`

```yaml
change_flows:
  - title.admin
correct:
  - title.elder
  - title.office
requests:
  change the wording on the website:
    who:
      - title.elder
    then: propose
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `change_flows` | Who can say yes to a new or changed flow. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` | `["title.admin"]` |
| `change_settings` | Who can say yes to a changed setting, a provider that's set up, anything that changed in `custom/`, or a new version of ChurchKit. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` | `["title.admin"]` |
| `change_people` | Who can say yes to a new person, a title, or a change in how someone is reached. A person can also change their own address, from one that already worked. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` | `["title.admin"]` |
| `change_this` | Who can say yes to a change in this file. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` | `["title.admin"]` |
| `approve_look` | Who can say yes to the church's look. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` | `["title.admin"]` |
| `override` | Who can decide when someone said no, or when nobody can answer. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` | `["title.admin"]` |
| `correct` | Who can give or correct something for a sermon, a service or a song. Without it, that's the owner, and everyone who has a title. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` |  |
| `requests` | Things people can ask the agent for, in the church's own words. | A table: what they ask for, like "change the wording on the website", with [fields of its own](#who-may-do-what-requests) |  |

<a id="who-may-do-what-requests"></a>

### Who may do what: `requests`

One request.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `who` * | Who can ask for it. | A list like `[title.elder]` or `[title.elder, person.ada-vale]` |  |
| `then` | What the agent does. | `propose`: It asks the owner first<br>`do`: It does it, and tells the owner | `propose` |

**What else is checked:**

- No role is in it, because nothing here is about one day.

## The agent

Which agent this church has, and what it can do. ChurchKit compares it with what a provider needs.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [What does ChurchKit have to know about an agent?](open-questions.md#agent-can)

**Where it is:** `config/agent.yaml`. **Who writes it:** The church, at setup. **Its schema:** `spec/schemas/agent.schema.json`

```yaml
kind: muse
can:
  - browser
  - browser-upload
  - browser-download
  - start-by-itself
  - reach-owner
  - keep-going
  - background
connected_to:
  mail: {}
  muse-network: {}
  github:
    asks_each_time: true
waits: PT10M
helpers:
  - use: gemini
    tools:
      - churchkit.write-summary
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `kind` * | Which agent it is. | `muse`: Muse, by Meta<br>`grokbot`: GrokBot, by xAI<br>`claude`: Claude Code<br>`codex`: Codex<br>`other`: Any other agent |  |
| `can` | What it can do besides running commands and working with files. | A list of these:<br>`browser`: Use a browser that stays signed in<br>`browser-upload`: Choose a file from this computer on a website<br>`browser-download`: Save a file from a website to this computer<br>`browser-copy`: Copy text out of a website, which it takes to make a key<br>`start-by-itself`: Start on a schedule, with nobody in the chat<br>`reach-owner`: Write to the owner in its own chat when they aren't there, so that they notice<br>`keep-going`: Go on without someone pressing "approve" each time<br>`background`: Leave a program running after the command that started it has ended<br>`safe-storage`: Keep a key in storage of its own, and use it without showing it |  |
| `connected_to` | Services it has a connection of its own to. | A table: one of `mail` (its own mailbox), `gmail`, `drive`, `github`, `youtube`, `facebook` and `muse-network`, with [fields of its own](#the-agent-connected-to) |  |
| `keys_from` | If it has safe storage of its own: the command that puts a key on a request. [Open](open-questions.md#keys) | Text, up to 300 characters |  |
| `waits` | How long it can wait for one command. `churchkit flow wait` never takes longer than that. | An ISO 8601 duration, like `PT5M` for five minutes, `PT2H` for two hours or `P2D` for two days | `PT10M` |
| `helpers` | Who does agent tasks instead of the agent. ChurchKit goes down the list and takes the first one that can do the task. If there's none, the agent does it. | A list. [Each line has fields of its own](#the-agent-helpers) |  |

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
| `everything` | Whether it gets every task that it can do. Only for a session of the agent itself. | `true` or `false` | `false` |
| `tools` | Which tools' tasks it gets. | A list. Each one: the id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |  |

**What else is checked:**

- Each thing in `can` was tried once at setup, and isn't only claimed.
- `everything` is only for a helper that's a session of the agent itself. An outside one names its tools, and none of them sends.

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
| `account` | The channel, page, mailbox or folder it belongs to, by its name, like "Grace Church". Each provider says what that is. Two that see the same account say the same here. Never a private address. | Text, up to 200 characters |
| `settings` | What this church always wants here. A step in a flow can still choose something else. | The settings that the provider has, by name |
| `tools` | Settings for one of its tools, for every flow. | A table: the tool, like `write-posts`, and then the settings that the tool has, by name |
| `keys` | If the provider needs a key: the name that this church keeps it under. Two providers of the same kind need two names. [Open](open-questions.md#keys) | A table: the key, like `token`, and then a name in capital letters like `YOUTH_PAGE_TOKEN`, or `store:` and the name it has in the agent's own safe storage, like `store:custom.facebook-page` |
| `computers` | Settings that are different on one computer, like the path of a folder. They win over `settings`. | A table: the id of the computer, like `office`, and then the settings that are different there, by name |
| `looks_with` | Another configured provider that sees the same account. ChurchKit uses it to check what was sent. [Open](open-questions.md#look-with) | The id of a configured provider, like `main-channel` |

**What else is checked:**

- The name of the file is the `id`.
- No key, password or code is in it.
- `account` is there if the provider asks for one.
- The provider in `looks_with` has the same `account`.
- If the provider can be set up only once, there's only one.

## A kind of record of the church's own

Something that a church keeps track of, like a retreat or a class.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet. Open: [What is a field of the church's own called?](open-questions.md#own-kinds)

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
| `fields` * | Its fields. A field can point to one that ChurchKit has, like a sermon's `picture` or `posts`, or have a shape of its own. It can't be a recording or a transcript. | A table: the field, and then a JSON Schema with a `description` |  |
| `needs` * | Fields that every one has. | A list. Each one: small letters, digits and underscores, like `sermon_bounds` |  |
| `told_apart_by` * | Fields that tell one from another. ChurchKit shows them next to the id, and points out two that are the same. | A list. Each one: small letters, digits and underscores, like `sermon_bounds` |  |
| `kept` | Where the records are kept. | `repository`: With everything else, in `data/own/`<br>`computer`: Only on this computer, in `private/`. Its runs, its questions and what it has in the outbox are there too. Its lines in the log have no words | `repository` |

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

Something that has to be true before a record goes out.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet. Open: [What can a church's own rule say?](open-questions.md#own-rules)

**Where it is:** `custom/rules/<name>.yaml`. **Who writes it:** A church, with its agent. **Its schema:** `spec/schemas/rule.schema.json`

```yaml
name: passage-on-every-sermon
title: Every sermon has a passage
for: sermon
needs:
  - sermon.passage
breaks: held
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | Its name. | Small letters, digits and hyphens, like `main-channel` |  |
| `title` * | What it says, in a few words. | Text, up to 120 characters |  |
| `about` | Why, in a sentence. | Text, up to 300 characters |  |
| `for` * | The kind of record it's about. | A kind of record |  |
| `needs` | Fields that have to be there. | A list. Each one: the kind of record, a dot and the field, like `sermon.passage` |  |
| `shapes` | Fields that have to fit a shape of the church's own. | A table: the field, like `sermon.title`, and then a JSON Schema with a `description` |  |
| `since` | Leave out records from before this day, so that old ones aren't held to a new rule. | A date, like `2026-03-08` |  |
| `within` | How long after the record's day it has to be true, for something that should have happened by then, like a post on every website. After that, the admin hears about it. Without it, the rule is looked at before something goes out. | An ISO 8601 duration, like `PT5M` for five minutes, `PT2H` for two hours or `P2D` for two days |  |
| `breaks` | What happens to a record that breaks it. | `held`: It's held, and an admin is asked whether it should go out anyway<br>`told`: It goes out, and the admin hears about it | `held` |

**What else is checked:**

- If none of this can say it, a file `<name>.py` next to it has a function `check(record)`. It returns what's wrong, one sentence for each thing.
