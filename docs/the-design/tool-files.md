<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# What tools and providers say about themselves

A contract says what a tool's name stands for. A provider says which tools it offers, and what it needs. [Tools and providers](tools.md) explains both.

A field with a star has to be there. Where a field is open, it links to the question.

## Contract

What a tool's name stands for: what goes in, and what comes out.

> **Partly decided.** [This page](tools.md#the-contract) says which parts are. Open: [Which tools are there, and what are they called?](open-questions.md#tool-names)

**Where it is:** in ChurchKit's list of tools. **Who writes it:** ChurchKit, or a church for a tool of its own. **Its schema:** `spec/schemas/contract.schema.json`

```yaml
name: make-title-card
title: Make the Sermon Title Card
about: Makes the Sermon Title Card from the sermon's details, in the church's look.
works_on:
  - sermon
needs:
  - record.title
uses:
  - record.passage
  - record.speaker
  - record.date
reads:
  - look
  - church
gives:
  - record.title_card
remade_with:
  - record.title
  - shown
settings:
  way:
    enum:
      - new
      - template
    description: Whether the agent makes a new one each time, or ChurchKit fills in one design that the church approved.
returns:
  shown:
    type: array
    items:
      $ref: common.schema.json#/$defs/field
    description: Which fields of the sermon are on this card.
people_see_it: true
question: Is this Sermon Title Card okay?
was:
  - make-card
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | What comes after the dot. The name means this contract, everywhere. | Small letters, digits and hyphens, like `main-channel` |  |
| `title` * | What it does, in a few words. | Text, up to 80 characters |  |
| `about` * | What it does, in a sentence or two. | Text, up to 500 characters |  |
| `works_on` | The kinds of record it can work on. Left out if it isn't about one record. | A list of `sermon`, `service`, `song`, `clip`, `person` and `church`. Or `[any]`: every kind that has the fields it needs, a church's own kinds too |  |
| `needs` | Fields it can't work without. A step with this tool doesn't run until they're there. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `needs_when` | Fields that it can't work without in a certain case, with that case, like the Sermon Title Card for a video from sound alone. In any other case, a change to such a field doesn't make its work out of date. | A table: the field, and then a field and what it says, like `{ record.recording.kind: audio }`. A setting stands there with its value, or with `left-out` if it isn't given. All of it has to be so |  |
| `uses` | Fields it uses if they're there. A step doesn't wait for them, unless the church says so with `requires`. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `reads` | What else it reads, apart from the record. | A list of these:<br>`sermons`: Every sermon<br>`services`: Every service<br>`songs`: The library of songs<br>`clips`: Every clip<br>`people`: Who's who<br>`topics`: The church's list of topics<br>`look`: The church's look<br>`church`: The church's settings, like its name and its time zone<br>`files`: The files that the church keeps for this provider, in `resources/`<br>`own`: Records of the church's own kinds |  |
| `gives` | Fields it makes. Each one is there when the tool is done. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `may_give` | Fields it makes if it can, like a passage it found in the transcript. It only fills one that's empty, or one that it filled before. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `only_with` | Fields in `may_give` that it only looks for with a certain setting. | A table: the field, and then the setting and its value, like `{ title_when_missing: write }`, or `given` if any value will do |  |
| `changes` | Fields it takes and hands back changed. Every other step that needs or uses one of them waits for the change. If the field isn't there yet, the tool makes it. What a tool changes itself never makes its own work out of date, and a yes that the field had stays. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `adds` | Lists that it adds a line to. Several tools can add to the same one. A line with the same id there, or the same address, is the same line. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `begins` | The kind of record it begins, one for each thing it finds. If it can also work on a record that's there, it has `works_on` too. If it needs nothing, it can also be a step in a flow for the church as a whole. For songs and services, it then takes everything that's new. The recordings in a folder are ingested one after another. | A kind of record |  |
| `another_after_no` | For a tool that begins records by choosing them, like parts of a sermon: whether a plain no to one of them means that another one is picked. The one that was turned down is canceled and isn't picked again. The new one takes its place, so it doesn't count as one more. ChurchKit's message says it next to the answer, so nobody has to know it from somewhere else, the agent included. | `true` or `false` | `false` |
| `remade_with` | If one of these changes later, what the tool made is out of date. Without it, that's everything in `needs`. An empty list means never. `record.recording.fingerprint` changes with a new recording, and not when it's cut. | A list. Each one: a field like in `needs`, a word like in `reads`, `named` for whatever its settings name, like the fields in a block of the bulletin, or `shown` for the fields that it says it showed, in `shown` under `returns` |  |
| `settings` | Settings that every provider of this tool has. What's left out when it's used is the `default`, or nothing. | A table: its name, and then a JSON Schema with a `description` |  |
| `must_set` | Settings that have to be given somewhere, because there's no default that could be right. | A list. Each one: small letters, digits and underscores, like `sermon_bounds` |  |
| `rules` | What always holds for the one who does it. They're in every agent task that's written from this contract, whoever offers the tool. | A list. Each one: text, up to 300 characters |  |
| `returns` | What it hands back that isn't saved with a record, like a list of files. | A table: its name, and then a JSON Schema with a `description` |  |
| `sends` | Whether something goes out to people, or changes something outside. If so, it goes through the outbox. | `true` or `false` | `false` |
| `late` | If it sends: what to do when it's late. That's only so if it has a day of its own, or if its words are about one. With `ask`, it's also late if it couldn't go out on the day that it was put into the outbox. A church can change this. | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked<br>`newest`: Send only the newest version of the same thing, like of one bulletin that was corrected, and close that thing's older versions with it. Another week's file is another thing, and is never closed by it<br>`ask`: Hold it as soon as it's late, and ask whether it should still go out |  |
| `there_already` | If it sends: what to do if it's there already. | `once`: Never send it twice<br>`replace`: Put the new one in its place |  |
| `people_see_it` | Whether people will see what it makes. The skill for writing flows asks about an approval for these. | `true` or `false` | `false` |
| `question` | What people are asked if the step has an `approval` line. The message begins with it. | Text, up to 200 characters | `Is this okay?` |
| `finds` | If it sends: the tool that looks whether it's there. | Small letters, digits and hyphens, like `main-channel` |  |
| `provider_does` | If ChurchKit does part of this tool the same way for every provider: the parts that are left for the provider, in order. Everything else in the contract is ChurchKit's. | A table: the part, with [fields of its own](#contract-provider-does) |  |
| `was` | What did this before 0.12. | A list. Each one: text, up to 60 characters |  |

<a id="contract-provider-does"></a>

### Contract: `provider_does`

One part.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `about` * | What it does. | Text, up to 400 characters |
| `gets` | What it's given. | A table: its name, and then a JSON Schema with a `description` |
| `returns` * | What it hands back. | A table: its name, and then a JSON Schema with a `description` |

**What else is checked:**

- A field after `record.` exists on every kind of record in `works_on`.
- A tool that sends has `late` and `there_already`.
- Each name in `must_set` is one of its `settings`.
- Without `works_on` and `begins`, it names no field of a record.
- A tool with `shown` in `remade_with` has `shown` in `returns`.

## Provider

One way to do certain tools.

> **Partly decided.** [This page](tools.md) says which parts are.

**Where it is:** `providers/<name>/provider.yaml`, or `custom/providers/<name>/provider.yaml`. **Who writes it:** ChurchKit, or a church for a provider of its own. **Its schema:** `spec/schemas/provider.schema.json`

```yaml
name: youtube-browser
title: YouTube by browser
about: The agent posts videos in YouTube Studio, the way a person would.
tools:
  post-video:
    done_by: agent
    takes: use-a-browser
    time_limit: 1h
    limits:
      title:
        characters: 100
      words:
        characters: 5000
  find-post:
    done_by: agent
    takes: use-a-browser
works_with:
  agent_can:
    - browser
    - browser-upload
account: The channel's name, as Studio shows it at the top right.
set_up:
  - name: signed-in
    kind: sign-in
    what: The browser is signed in to the church's channel
    how: Open studio.youtube.com and sign in. Leave the browser open at the step that needs a person.
  - name: test-video
    kind: test
    what: A short test video went up, and was deleted
    how: Post a short video that's made for this, so that only people with the link can see it. Look whether it's
      there with its title, and delete it.
    for:
      - post-video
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
  asks: Open studio.youtube.com. Are we still connected, and which channel is it?
  answers:
    channel:
      about: The channel's name.
      is: account
costs:
  money: free
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | Its name, which is also the name of its folder. | Small letters, digits and hyphens, like `main-channel` |  |
| `title` * | What people call it. | Text, up to 60 characters |  |
| `about` * | What it is, in a sentence or two. | Text, up to 500 characters |  |
| `tools` * | The tools it offers. | A table: the tool, from ChurchKit's list or its own, with [fields of its own](#provider-tools) |  |
| `works_with` | What it needs to be able to run. Everything that's left out isn't needed. | [Fields of its own](#provider-works-with) |  |
| `reaches` | The addresses that it has to reach. Setup tries each one, because some agents ask their person first. A key is only ever sent to one of these. | A list. Each one: an address without `https://`, like `graph.facebook.com` or `*.googlevideo.com`. If the church's own setting or key is the address, it's `setting.` or `key.` and its name |  |
| `helper_is` | If it's a helper: which kind. | `session`: The agent itself, in a new session. It can do what the agent can<br>`outside`: Another AI. It does what the church gives it, as far as it can |  |
| `several` | Whether a church can set it up more than once. | `true` or `false` | `true` |
| `account` | What `account` means in the configured provider, like the channel's name. If this is here, a church has to give it. Every check and every runbook goes by it. | Text, up to 300 characters |  |
| `address` | For a provider that reaches people: what a person's `at` is there. Without it, there's none, like in the agent's chat. | [Fields of its own](#provider-address) |  |
| `set_up` | What it takes to set it up, in order. The last steps show that it works. Each one has to be done before the provider counts. One with `for` only holds those tools. What's longer than `how` is in `set-up.md` next to this file. | A list. [Each line has fields of its own](#provider-set-up) |  |
| `settings` | What a church can choose for everything this provider does. It's written once, where the provider is set up. | A table: its name, and then a JSON Schema with a `description` |  |
| `must_set` | Settings that have to be there before the provider can work. | A list. Each one: small letters, digits and underscores, like `sermon_bounds` |  |
| `check` * | How to tell that it's working. | [Fields of its own](#provider-check) |  |
| `costs` * | What the church is told before it picks this one. | [Fields of its own](#provider-costs) |  |
| `notes` | What anyone who uses it or fixes it has to know about the other side, like how long a video is worked on before it can be seen. They're at the top of each of its agent tasks. | A list. Each one: text, up to 700 characters |  |
| `was` | What did this before 0.12: the provider and its way. | A list. Each one: text, up to 60 characters |  |

<a id="provider-tools"></a>

### Provider: `tools`

How this provider does one tool.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `done_by` * | Who does the work. | `code`: A program<br>`agent`: The agent, or a helper, with an agent task<br>`both`: Some parts are code, and some take an AI or a person |  |
| `parts` | If it has several parts: each one, in order. | A list. [Each line has fields of its own](#provider-tools-parts) |  |
| `settings` | Settings that only this provider has for this tool, in addition to the ones in the contract. | A table: its name, and then a JSON Schema with a `description` |  |
| `brings` | Fields in the contract's `may_give` that this provider always has, like the day on which a podcast episode was posted. ChurchKit doesn't ask a person for those while the step is still to come, unless the step leaves them out with `exclude`. | A list. Each one: `record.` and a field, like `record.title`, and [some other forms](tools.md#how-a-contract-names-a-field) |  |
| `limits` | What this provider can't take. It's checked when the words are written, before anyone is asked to approve them. | A table: the field, with [fields of its own](#provider-tools-limits) |  |
| `takes` | For an agent task: what it takes to do it. | `think`: Only words<br>`use-files`: Files on this computer, like a picture<br>`use-a-browser`: A website and a browser that's signed in there<br>`use-a-connection`: A connection of the agent's own, like its mailbox. Whoever has that connection can do it |  |
| `computer` | What the computer has to have for this tool. | A list. Each one: `home-internet`: A home or office connection. The website turns data centers away |  |
| `check` | If this tool needs a check of its own for the settings it's used with, like whether the playlist is there. It's done when such a setting is new or has changed, and once a week. | [Fields of its own](#provider-tools-check) |  |
| `uses_tools` | Other tools that it uses, by their names. When a flow is checked, their settings are checked too. | A list. Each one: small letters, digits and hyphens, like `main-channel` |  |
| `time_limit` | For an agent task: how long the agent has before the task is withdrawn. | A number and `m`, `h` or `d`, put together from large to small, like `5m`, `5h30m` or `2d` | `1h` |
| `installed` | Programs it can't run without. | A list. [Each line has fields of its own](#provider-tools-installed) |  |
| `link_form` | For a tool that posts: what a link of its posts looks like, so that a link to another website is noticed. | A pattern, with the id of the post in a group called `id` |  |
| `shows_within` | For a tool that sends: how long it can take until something that was sent shows up there. Until then, "it isn't there" isn't believed. | A number and `m`, `h` or `d`, put together from large to small, like `5m`, `5h30m` or `2d` | `10m` |
| `message_ids` | For `send-message`: whether each message there has an id that the agent can see. If so, `--message-id` has to be given with everything that comes in that way. If not, the log says that there was none. | `true` or `false` |  |
| `quiet_for` | For code: how long it can go without any progress before it counts as stuck. Looking again whether a website is done counts as progress. | A number and `m`, `h` or `d`, put together from large to small, like `5m`, `5h30m` or `2d` | `10m` |
| `heavy` | Whether it needs most of the computer. Only one heavy step runs at a time. | `true` or `false` | `false` |
| `try_again` | Which problems are worth another try. The agent sees them, and decides. For a tool that sends, it's only until the last request. After that, it isn't clear whether it went out. | A list of these:<br>`no-connection`: The internet or the website wasn't there<br>`busy`: The website said to wait<br>`stopped`: The worker was shut down |  |
| `contract` | For a tool of the provider's own: its contract. For a name on ChurchKit's list, there's none here. | [Fields of its own](tool-files.md#contract) |  |

<a id="provider-tools-parts"></a>

#### Provider: tools: `parts`

One part.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Its name. | Small letters, digits and hyphens, like `main-channel` |
| `done_by` * | Who does it. | `code`: A program<br>`agent`: The agent, or a helper<br>`person`: Somebody at the church |
| `takes` | If the agent does it: what it takes. | `think`: Only words<br>`use-files`: Files on this computer, like a picture<br>`use-a-browser`: A website and a browser that's signed in there<br>`use-a-connection`: A connection of the agent's own, like its mailbox. Whoever has that connection can do it |
| `returns` | What it hands to the next part. For a part that an AI does, these are the fields of its answer. The last part hands back what's in the contract. | A table: its name, and then a JSON Schema with a `description` |
| `about` * | What it does. | Text, up to 300 characters |

<a id="provider-tools-limits"></a>

#### Provider: tools: `limits`

What it can't take.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `characters` | The most characters. | A whole number, 1 or more |
| `long` | The longest it can be. | A number and `m`, `h` or `d`, put together from large to small, like `5m`, `5h30m` or `2d` |
| `bytes` | The biggest it can be, in bytes. | A whole number, 1 or more |
| `kinds` | The kinds of file it takes. | A list. Each one: an ending without the dot, like `mp4` |
| `note` | Anything else, in a sentence. | Text, up to 300 characters |

<a id="provider-tools-check"></a>

#### Provider: tools: `check`

If this tool needs a check of its own for the settings it's used with, like whether the playlist is there. It's done when such a setting is new or has changed, and once a week.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `done_by` * | Who looks. | `code`: A program<br>`agent`: The agent |
| `asks` * | What is looked at. | Text, up to 300 characters |

<a id="provider-tools-installed"></a>

#### Provider: tools: `installed`

One program.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | Its name. | Text, up to 60 characters |  |
| `gets_itself` | Whether ChurchKit gets it by itself when it's first needed. | `true` or `false` | `false` |
| `how` | If not: how to get it. | Text, up to 300 characters |  |

<a id="provider-works-with"></a>

### Provider: `works_with`

What it needs to be able to run. Everything that's left out isn't needed.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `agents` | Which agents it works with. Left out if any will do. | A list of these:<br>`muse`: Muse<br>`grokbot`: GrokBot<br>`dot`: DOT<br>`grok`: Grok<br>`claude`: Claude Code<br>`codex`: Codex |
| `agent_can` | What the agent has to be able to do. | A list of these:<br>`browser`: Use a browser that stays signed in<br>`browser-upload`: Choose a file from this computer on a website<br>`browser-download`: Save a file from a website to this computer |
| `connected_to` | The service that the agent has to have a connection of its own to. | `mail`: Its own mailbox<br>`gmail`: A Gmail account<br>`drive`: Google Drive<br>`github`: GitHub<br>`youtube`: YouTube<br>`facebook`: Facebook<br>`muse-network`: Muse Network |

<a id="provider-address"></a>

### Provider: `address`

For a provider that reaches people: what a person's `at` is there. Without it, there's none, like in the agent's chat.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `about` * | What it is. | Text, up to 200 characters |
| `pattern` | What it has to look like. | A pattern |

<a id="provider-set-up"></a>

### Provider: `set_up`

One thing.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `name` * | Its name. | Small letters, digits and hyphens, like `main-channel` |  |
| `kind` * | What kind of thing it is. | `sign-in`: Someone signs in<br>`key`: A key that's kept outside the repository<br>`program`: A program that's installed<br>`person`: Something that only a person can do or decide, like agreeing to a company's terms<br>`test`: Something short is tried once, to show that it works, and taken away again |  |
| `what` * | What has to be true. | Text, up to 300 characters |  |
| `how` * | How to do it. | Text, up to 2,000 characters |  |
| `key` | If it's a key: the name it's kept under. | Capital letters and underscores, like `GEMINI_API_KEY` |  |
| `key_is` | If it's a key: what it is, and who uses it. The tool's own code never sees it. | `header`: A token. ChurchKit puts it in the header of a request<br>`address`: An address that nobody else may know, because whoever has it can use it. ChurchKit sends the request there<br>`password`: The password of a mail server. ChurchKit signs in there<br>`file`: The path of a key file for `ssh`. ChurchKit hands it to `ssh`, and git uses it from there<br>`git`: A token that ChurchKit hands to `git` when it asks for one, and never writes down | `header` |
| `for` | If only some of its tools need it: which ones. A test always says it. | A list. Each one: small letters, digits and hyphens, like `main-channel` |  |

<a id="provider-check"></a>

### Provider: `check`

How to tell that it's working.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `done_by` * | Who looks. | `code`: A program<br>`agent`: The agent is asked |
| `asks` * | What is looked at, or what the agent is asked. A plain question like "Are we still connected?" will do. | Text, up to 500 characters |
| `answers` | What comes back, and what it has to match. | A table: its name, with [fields of its own](#provider-check-answers) |

<a id="provider-check-answers"></a>

#### Provider: check: `answers`

One answer.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `about` * | What it is. | Text, up to 200 characters |
| `is` | What it has to match, like the name of the account, so that a wrong one is noticed. Without it, the answer only has to be filled in. | `account`, or `setting.` and the name of a setting |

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
- A tool or a part done by the agent has a runbook next to this file, `<tool>.md` or `<tool>.<part>.md`.
- A setting is shaped by a JSON Schema.
