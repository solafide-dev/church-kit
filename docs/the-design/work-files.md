<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# What ChurchKit writes while it works

The files in `data/` and `work/` that ChurchKit writes by itself. Nobody edits them. They're here so that everyone who builds or mends ChurchKit knows exactly what's in them.

A field with a star has to be there. Where a field is open, it links to the question.

## Run

One flow at work on one record.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [Is there a file for each run?](open-questions.md#run-file)

**Where it is:** `data/runs/<flow>/<record id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/run.schema.json`

```json
{
  "id": "sunday/2026-03-08-the-good-shepherd",
  "flow": "sunday",
  "flow_print": "sha256:a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1",
  "record": "sermon/2026-03-08-the-good-shepherd",
  "state": "waiting",
  "started": {"at": "2026-03-08T21:00:04Z", "by": "schedule"},
  "steps": {
    "transcript": {
      "state": "done",
      "since": "2026-03-08T21:44:10Z",
      "tries": 1,
      "made": {"sermon.transcript": 1}
    },
    "picture": {
      "state": "waiting",
      "since": "2026-03-08T21:06:31Z",
      "code": "91c0",
      "made": {"sermon.picture": 1},
      "why": "Waiting for a yes from an elder"
    },
    "youtube": {
      "state": "outbox",
      "since": "2026-03-08T22:20:05Z",
      "code": "c2d8",
      "why": "YouTube is signed out"
    }
  }
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | The flow and the record. | The flow, a slash and the record's id, like `sunday/2026-03-08-the-good-shepherd` |
| `flow` * | Which flow. | Small letters, digits and hyphens, like `main-channel` |
| `flow_print` * | A mark of the flow as it was when the run last went on. That's how ChurchKit notices that the flow changed. | `sha256:` and 64 characters. ChurchKit works it out |
| `record` * | Which record it works on. | Its kind, a slash and its id, like `sermon/2026-03-08-the-good-shepherd` |
| `state` * | Where it stands. | `running`: Something is being done, or could be<br>`waiting`: Everything that's left waits for a person, a date, or a provider<br>`finished`: Every step is done or skipped<br>`stopped`: Somebody took the record off the flow |
| `started` * | How it began. | [Fields of its own](#run-started) |
| `steps` * | Each step that has begun. A step that isn't here hasn't. Whether it could begin is worked out again each time, and never saved. | A table: the step's name, with [fields of its own](#run-steps) |
| `finished` | When it was finished. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="run-started"></a>

### Run: `started`

How it began.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` * | Who or what started it: `schedule`, or a person, like `person.ada-vale`. | Text, up to 90 characters |

<a id="run-steps"></a>

### Run: `steps`

One step.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `state` * | Where it stands. | `working`: A worker, a helper or the agent has it<br>`waiting`: It's waiting for someone's yes, an answer, a date, or a provider<br>`outbox`: What it sends is in the outbox<br>`done`: It's finished, and what it made is saved<br>`skipped`: It won't be done, and `why` says why<br>`failed`: It can't be done the way things are, and `why` says why |
| `since` * | Since when. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `tries` | How often it has been tried. | A whole number, 0 or more |
| `part` | For a tool with several parts: the one it's at. | Small letters, digits and hyphens, like `main-channel` |
| `code` | The worker, agent task, question or outbox entry that has it now. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `made` | What it made, and which version. | A table: the field, and then a whole number from 1 |
| `why` | Why it's waiting, skipped or failed, in a sentence for a person. | Text, up to 500 characters |

## Question

Something that ChurchKit asked people, for as long as it's open.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [What is kept of a question?](open-questions.md#question-file)

**Where it is:** `data/questions/<code>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/question.schema.json`

```json
{
  "question": "91c0",
  "kind": "approval",
  "run": "sunday/2026-03-08-the-good-shepherd",
  "step": "picture",
  "about": {"sermon.picture": 1},
  "words": "Is this picture okay for Sunday's sermon, \"The Good Shepherd\"? If something should be different, please say what.",
  "files": ["data/pictures/2026-03-08-the-good-shepherd.jpg"],
  "asking": {"who": "title.elder"},
  "asked": [
    {
      "person": "person.john-carter",
      "by": "gmail",
      "at": "2026-03-08T21:06:31Z",
      "message": "18e2f0"
    }
  ],
  "answers": [
    {
      "person": "person.john-carter",
      "by": "gmail",
      "at": "2026-03-08T21:40:12Z",
      "words": "Can you use a lighter background?",
      "means": "change",
      "note": "Use a lighter background"
    }
  ],
  "state": "withdrawn",
  "made": "2026-03-08T21:06:30Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `question` * | The question's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `kind` * | What kind of question it is. | `approval`: Someone's yes to what a step made<br>`missing`: Something that only a person can give, like a title<br>`change`: Someone's yes to a changed flow, setting or person<br>`decision`: Something people decide together, in the church's own words<br>`plain`: What someone thinks. The answer is never a yes to anything |
| `run` | Which run is waiting for it. | The flow, a slash and the record's id, like `sunday/2026-03-08-the-good-shepherd` |
| `step` | Which step is waiting for it. | Small letters, digits and hyphens, like `main-channel` |
| `about` | The fields it's about, and which version people were shown. | A table: the field, and then a whole number from 1 |
| `words` * | Exactly what people were asked. | Text, up to 20,000 characters |
| `notes` | What people should know before they answer. Tools leave these. | A list. Each one: text, up to 500 characters |
| `files` | Files that were sent along, like a picture. | A list. Each one: text, up to 500 characters |
| `choose_from` | If there's something to choose from: the choices. | A list. Each one: text, up to 20,000 characters |
| `asking` * | Who is asked, and what happens if they don't answer. | [Fields of its own](church-files.md#who-is-asked) |
| `asked` * | Everyone who has been asked so far. | A list. [Each line has fields of its own](#question-asked) |
| `answers` * | What came back. | A list. [Each line has fields of its own](#question-answers) |
| `state` * | Where it stands. | `open`: Not enough answers yet<br>`answered`: It's settled<br>`withdrawn`: What it was about changed, and everyone who was asked was told<br>`closed`: Nobody has to answer anymore, because it was given or decided somewhere else |
| `next` | What happens next if nobody answers. | [Fields of its own](#question-next) |
| `made` * | When it was first asked. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="question-asked"></a>

### Question: `asked`

One message.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who. | `person.` and their id, like `person.john-carter` |
| `by` * | Which configured provider carried it. | The id of a configured provider, like `main-channel` |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `message` | The id of the message, so that a reply can be found. | Text, up to 300 characters |
| `failed` | Why it couldn't be sent, if it couldn't. | Text, up to 500 characters |

<a id="question-answers"></a>

### Question: `answers`

One answer.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who. | `person.` and their id, like `person.john-carter` |
| `by` * | Which configured provider brought it. | The id of a configured provider, like `main-channel` |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `words` * | Exactly what they said. | Text, up to 20,000 characters |
| `means` * | What it counts as. | `yes`: A clear yes<br>`change`: They want something to be different<br>`no`: A clear no<br>`found`: They found out what was missing<br>`unclear`: Not an answer yet<br>`settled`: Someone who's allowed to settled it |
| `note` | What should be different, in their words. The tool gets this when it does it over. | Text, up to 5,000 characters |
| `chose` | Which choice they took, counted from 1. | A whole number, 1 or more |

<a id="question-next"></a>

### Question: `next`

What happens next if nobody answers.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `does` * | What. | `ask-next`: Ask the next people<br>`another-way`: Ask the same people another way<br>`tell-admin`: Tell an admin that nobody answered |

**What else is checked:**

- An answer counts only if it came from the address that's saved for that person.

## Outbox entry

One thing on its way to one configured provider.

**Where it is:** `data/outbox/<code>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/outbox-entry.schema.json`

```json
{
  "entry": "c2d8",
  "tool": "main-channel.post-video",
  "about": "sermon/2026-03-08-the-good-shepherd",
  "run": "sunday/2026-03-08-the-good-shepherd",
  "step": "youtube",
  "sends": {"sermon.title": 1, "sermon.video": 1, "sermon.subtitles": 1},
  "state": "waiting",
  "why": "YouTube is signed out",
  "tries": 2,
  "added": "2026-03-08T22:20:05Z",
  "last_try": "2026-03-15T13:00:12Z",
  "late": "send",
  "there_already": "once"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `entry` * | The entry's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `tool` * | The tool that sends it. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `about` * | What it's about: a sermon, or anything else that ChurchKit keeps. | Its kind, a slash and its id, like `sermon/2026-03-08-the-good-shepherd` or `provider/main-channel` |
| `run` | Which run is waiting for it, if one is. | The flow, a slash and the record's id, like `sunday/2026-03-08-the-good-shepherd` |
| `step` | Which step is waiting for it. | Small letters, digits and hyphens, like `main-channel` |
| `sends` | The fields that go out, and which version of each. | A table: the field, and then a whole number from 1 |
| `message` | If it's a message to someone. | [Fields of its own](#outbox-entry-message) |
| `state` * | Where it stands. | `waiting`: It hasn't been sent, or the provider can't be reached<br>`sending`: A worker or the agent is doing it now<br>`sent`: The provider said it took it<br>`there`: ChurchKit found it there, and it's right<br>`not-sure`: The sending broke off, so it could have gone out or not<br>`failed`: It was refused<br>`dropped`: It was too late to be useful, or someone took it out |
| `why` | Why it's waiting, not sure, failed or dropped. | Text, up to 1,000 characters |
| `tries` * | How often it was tried. | A whole number, 0 or more |
| `added` * | When it was put in. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `last_try` | When it was last tried. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `not_before` | If it has a day to go out: the first moment it may. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `over` | When it's too late: the end of its day, or of the day it's about. Left out if it's never too late. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `late` * | What to do if it's late. | `send`: Send it anyway<br>`newest`: Send only the newest of its kind<br>`drop`: Drop it once it's over |
| `there_already` * | What to do if it's there already. | `once`: Never send it twice<br>`replace`: Put the new one in its place |
| `begun` | What the provider said when the sending began. It's saved before the last step, so that a post that broke off can be asked about. [Open](open-questions.md#shows-late) | [Fields of its own](#outbox-entry-begun) |
| `link` | Its address, once it's up. | An address that starts with `https://` |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |

<a id="outbox-entry-message"></a>

### Outbox entry: `message`

If it's a message to someone.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `to` * | Who gets it. Their address isn't here; it's looked up when it's sent. | A list. Each one: `person.` and their id, like `person.john-carter` |
| `words` * | Exactly what it says. | Text, up to 20,000 characters |
| `files` | Files that go with it. | A list. Each one: text, up to 500 characters |

<a id="outbox-entry-begun"></a>

### Outbox entry: `begun`

What the provider said when the sending began. It's saved before the last step, so that a post that broke off can be asked about.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |

**What else is checked:**

- It has either `sends` or `message`.
- No address or phone number is in it.

## Log line

One thing that happened. A line is never changed or removed.

> **Not all of it is decided.** Open: [Which form does a line of the log have?](open-questions.md#log-shape)

**Where it is:** `data/log/<year>-<month>/<computer>.jsonl`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/log-line.schema.json`

```json
{
  "at": "2026-03-08T22:05:12Z",
  "about": "sermon/2026-03-08-the-good-shepherd",
  "field": "picture",
  "version": 2,
  "what": "approved",
  "who": "person.john-carter",
  "by": "gmail",
  "words": "Much better, thanks",
  "handed_in_by": "agent task 5b07",
  "code": "a3e1",
  "run": "sunday/2026-03-08-the-good-shepherd",
  "churchkit": "0.12.0",
  "before": "sha256:c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `about` * | What it's about: a record, a flow, a provider, a setting. | Its kind, a slash and its id, like `sermon/2026-03-08-the-good-shepherd` or `provider/main-channel` |
| `field` | Which field of it, if it's about one. | The field without the kind of record, like `picture` or `posts.main-channel.post-video` |
| `version` | Which version of the field. | A whole number from 1 |
| `what` * | What happened. | `given`: A person gave a field<br>`made`: A tool or an AI made a field<br>`corrected`: A person changed a field<br>`taken-off`: A field was removed<br>`asked`: A question was sent to someone<br>`reminded`: Someone was asked again<br>`answered`: Someone answered<br>`approved`: A field has every yes it needs<br>`withdrawn`: A question or a task was taken back<br>`closed`: A question doesn't need an answer anymore<br>`queued`: Something was put in the outbox<br>`sent`: It was sent<br>`seen`: ChurchKit saw that it's there<br>`refused`: The provider refused it<br>`dropped`: It was dropped from the outbox<br>`handed-over`: An agent task was handed over<br>`handed-in`: Its answer came in<br>`sent-back`: The answer didn't fit<br>`started`: A flow started<br>`finished`: A flow finished<br>`stopped`: A record was taken off a flow<br>`step-failed`: A step can't be done<br>`set-up`: A provider was set up<br>`broke`: A provider stopped working<br>`works-again`: It works again<br>`changed`: A flow, a setting or a person changed, with a yes<br>`updated`: ChurchKit was updated<br>`noted`: Someone added a note |
| `who` * | Who or what did it. | A person like `person.john-carter`, `agent`, `churchkit`, or the id of a helper |
| `by` | For a question or an answer: which configured provider carried it. | The id of a configured provider, like `main-channel` |
| `words` | Exactly what someone said, or why something happened. An address or a phone number in it is replaced with `[left out]`. | Text, up to 20,000 characters |
| `handed_in_by` | How ChurchKit knows: like `agent task 91c0`, or `gmail 18e2f0`. | Text, up to 200 characters |
| `code` | The question, agent task, worker or outbox entry it belongs to. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | The run it was part of, if there was one. | The flow, a slash and the record's id, like `sunday/2026-03-08-the-good-shepherd` |
| `churchkit` | The version of ChurchKit that wrote the line. | Text, up to 20 characters |
| `before` * | A mark of the line before this one. If someone edits the log by hand, ChurchKit notices. | `sha256:` and 64 characters. ChurchKit works it out |

## How a provider is doing

What ChurchKit knows about one configured provider. It's kept apart from the church's own file, because it changes all the time.

> **Proposed.** This is a first draft that nobody has agreed to yet.

**Where it is:** `data/providers/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/provider-state.schema.json`

```json
{
  "id": "main-channel",
  "state": "works",
  "last_worked": "2026-03-08T22:41:02Z",
  "last_check": "2026-03-08T21:00:05Z",
  "computer": "agent",
  "set_up": {"at": "2026-01-14T15:30:00Z", "by": "person.ada-vale"},
  "proofs": {"signed-in": "2026-01-14T15:21:00Z", "test-post": "2026-01-14T15:30:00Z"}
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | The configured provider. | The id of a configured provider, like `main-channel` |
| `state` * | Whether it works. | `new`: Its check hasn't passed yet<br>`works`: Its check passed<br>`broken`: Its check failed, or the work did<br>`off`: The church turned it off |
| `why` | What's wrong, if something is. | Text, up to 1,000 characters |
| `last_worked` | When it last did something, or when its check last passed. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `last_check` | When it was last checked. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `told` | When the admin was told that it's broken. That's how one problem makes one message. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `computer` | The computer it's signed in on. | The id of a computer, like `agent` |
| `set_up` | Who set it up. | [Fields of its own](#how-a-provider-is-doing-set-up) |
| `proofs` | What was done to set it up, and when each thing was last seen to be true. | A table: the thing, and then an exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="how-a-provider-is-doing-set-up"></a>

### How a provider is doing: `set_up`

Who set it up.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` | Who said yes to it. | `person.` and their id, like `person.john-carter` |

## Worker: what to do

What a worker is told before it starts. It never changes afterward.

**Where it is:** `work/workers/<code>/step.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/worker-step.schema.json`

```json
{
  "worker": "7c31",
  "run": "sunday/2026-03-08-the-good-shepherd",
  "step": "video",
  "tool": "churchkit.make-video",
  "record": "sermon/2026-03-08-the-good-shepherd",
  "settings": {"width": 1920, "height": 1080, "rate": 30},
  "data": {
    "sermon.leveled": {
      "version": 1,
      "file": "work/sermon/2026-03-08-the-good-shepherd/leveled.mp3"
    },
    "sermon.picture": {"version": 2, "file": "data/pictures/2026-03-08-the-good-shepherd.jpg"}
  },
  "made": "2026-03-08T21:58:02Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `worker` * | The worker's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | Which run it's for. Left out when somebody uses a tool by itself. | The flow, a slash and the record's id, like `sunday/2026-03-08-the-good-shepherd` |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |
| `part` | Which part of the tool, if it has several. | Small letters, digits and hyphens, like `main-channel` |
| `tool` * | The tool. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `record` * | The record it works on. | Its kind, a slash and its id, like `sermon/2026-03-08-the-good-shepherd` |
| `settings` * | Every setting, already worked out from the step, the provider and the tool. | The tool's settings |
| `data` * | What it works from. | A table: the field, with [fields of its own](#worker-what-to-do-data) |
| `made` * | When this was written. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="worker-what-to-do-data"></a>

### Worker: what to do: `data`

One field.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `version` * | Which version. | A whole number from 1 |
| `value` | What it says, if it's short. | Whatever that field holds |
| `file` | The path of the file, if it's long or isn't text. | Text, up to 500 characters |

## Worker: status

What a worker is doing right now.

**Where it is:** `work/workers/<code>/status.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/worker-status.schema.json`

```json
{
  "worker": "7c31",
  "run": "sunday/2026-03-08-the-good-shepherd",
  "step": "video",
  "tool": "churchkit.make-video",
  "record": "sermon/2026-03-08-the-good-shepherd",
  "try": 1,
  "state": "working",
  "progress": 62,
  "doing": "Minute 24 of 39",
  "started": "2026-03-08T21:58:02Z",
  "updated": "2026-03-08T22:05:31Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `worker` * | The worker's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | Which run it's for. | The flow, a slash and the record's id, like `sunday/2026-03-08-the-good-shepherd` |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |
| `tool` * | The tool. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `record` * | The record it works on. | Its kind, a slash and its id, like `sermon/2026-03-08-the-good-shepherd` |
| `try` * | Which try this is. [Open](open-questions.md#numbers) | A whole number from 1 to 3 |
| `state` * | Where it stands. | `working`: It's running<br>`done`: The result is complete<br>`not-yet`: There's nothing there yet, like a recording that hasn't been uploaded. It's tried again at the next regular check<br>`failed`: It ended with a problem<br>`stopped`: It ended without a result, because the computer restarted or something shut it down |
| `problem` | If it failed: what kind of problem it is. | `provider`: The provider isn't working<br>`refused`: The provider didn't take it<br>`not-clear`: Nobody knows whether it was sent<br>`data`: What it was given can't be used, like a silent recording<br>`churchkit`: ChurchKit itself has a bug<br>`own`: Something the church built has a bug |
| `progress` | How far along it is, in percent. Left out if the tool can't tell. | A whole number from 0 to 100 |
| `doing` | What it's doing, in a few words. | Text, up to 200 characters |
| `started` * | When it started. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `updated` * | When this file last changed. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `ended` | When it ended. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `why` | What went wrong, in a sentence for a person. | Text, up to 1,000 characters |
| `again` | Whether the tool says that trying again could help. | `true` or `false` |

## Worker: result

What came out. It's written at the end, just before the status says `done`.

**Where it is:** `work/workers/<code>/result.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/worker-result.schema.json`

```json
{
  "worker": "7c31",
  "gives": {"sermon.video": {"file": "video.mp4"}}
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `worker` * | The worker's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `gives` | What it made. | A table: the field, and then whatever that field holds |
| `not_found` | Fields it looked for and didn't find. | A list. Each one: the kind of record, a dot and the field, like `sermon.passage` |
| `notes` | What a person should know before they say yes, like "The recording is silent for 40 seconds near the start." They're shown with the next question. | A list. Each one: text, up to 500 characters |
| `sent` | For a tool that sends. | [Fields of its own](#worker-result-sent) |

<a id="worker-result-sent"></a>

### Worker: result: `sent`

For a tool that sends.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `link` | The address, if there is one. | An address that starts with `https://` |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |
| `at` | When it went up. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

**What else is checked:**

- Everything in `gives` is in the tool's contract, and fits the schema of its field.

## Agent task: status

Where one agent task stands. The instructions are next to it, in `task.md`.

**Where it is:** `work/agent-tasks/<code>/status.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/agent-task.schema.json`

```json
{
  "task": "4f2a",
  "run": "sunday/2026-03-08-the-good-shepherd",
  "step": "youtube",
  "tool": "main-channel.post-video",
  "record": "sermon/2026-03-08-the-good-shepherd",
  "takes": "use-a-browser",
  "state": "taken",
  "by": "agent",
  "taken": "2026-03-08T22:20:05Z",
  "until": "2026-03-08T23:20:05Z",
  "tries": 0,
  "based_on": {"sermon.title": 1, "sermon.video": 1},
  "sends": true,
  "made": "2026-03-08T22:20:04Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `task` * | The task's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | Which run it's for. Left out when it's for no flow, like checking a provider. | The flow, a slash and the record's id, like `sunday/2026-03-08-the-good-shepherd` |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |
| `tool` | The tool that needs it. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `part` | Which part of the tool. | Small letters, digits and hyphens, like `main-channel` |
| `record` | The record it's about, if there is one. | Its kind, a slash and its id, like `sermon/2026-03-08-the-good-shepherd` |
| `takes` * | What it takes to do it. | `think`: Only words<br>`use-files`: Files on this computer, like a picture<br>`use-a-browser`: A website and a browser that's signed in there<br>`use-a-connection`: A connection of the agent's own, like its mailbox. No helper has that |
| `state` * | Where it stands. | `open`: Nobody has it yet<br>`taken`: The agent or a helper has it<br>`done`: The answer fit, and it was used<br>`failed`: It couldn't be done, or the answer didn't fit three times<br>`withdrawn`: What it was based on changed, or its time ran out |
| `by` | Who has it. | `agent`, or the id of the helper |
| `taken` | When it was handed over. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `until` | How long they have. After that, it's withdrawn. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `tries` | How many answers didn't fit. [Open](open-questions.md#numbers) | A whole number from 0 to 3 |
| `based_on` | What it was written from. If one of these changes, the task is withdrawn. | A table: the field, and then a whole number from 1 |
| `sends` * | Whether it sends something out. If so, ChurchKit looks whether it's there before anyone does it again. | `true` or `false` |
| `instead_of` | The withdrawn task that this one replaces. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `made` * | When it was written. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `ended` | When it ended. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `why` | Why it failed or was withdrawn. | Text, up to 1,000 characters |

## Agent task: answer

What the agent or a helper fills in. ChurchKit makes the file with every field empty.

**Where it is:** `work/agent-tasks/<code>/answer.json`. **Who writes it:** The agent or a helper. **Its schema:** `spec/schemas/answer.schema.json`

```json
{
  "task": "4f2a",
  "result": "done",
  "link": "https://www.youtube.com/watch?v=abc123XYZ_0"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `task` * | The task's code. It's already filled in. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `result` * | Whether it worked. | `done`: It's finished<br>`failed`: It couldn't be finished |
| `stopped_by` | If it failed: what stopped it. | `signed-out`: The website wanted someone to sign in<br>`refused`: The website didn't take it<br>`something-else`: Anything else |
| `why` | If it failed: which step you were on, and what you saw. | Text, up to 2,000 characters |
| `not_found` | What the task asked for and you couldn't find. Never guess. | A list. Each one: text, up to 60 characters |
| `noticed` | Anything that looked wrong while you did it, like a different preacher than the one who's named. It's told to a person. Don't correct it. | Text, up to 2,000 characters |

**What else is checked:**

- If it failed, `stopped_by` and `why` are filled in.
- The tool's own fields fit the shape that the tool gave them.

## What was agreed

A flow, a setting or a person as it was when someone who may said yes. It's what counts until there's a new yes.

> **Carried over.** This is how it is today. We haven't gone over it for The Design yet.

**Where it is:** `data/agreed/<kind>/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/agreed.schema.json`

```json
{
  "thing": "flow/sunday",
  "value": {
    "title": "Sunday's sermon",
    "works_on": "sermon",
    "steps": [{"name": "transcript", "tool": "whisper.transcribe"}]
  },
  "by": "person.ada-vale",
  "at": "2026-01-14T15:30:00Z",
  "words": "Yes, that's how we do it"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `thing` * | What it is, like `flow/sunday`. | Its kind, a slash and its id, like `sermon/2026-03-08-the-good-shepherd` or `provider/main-channel` |
| `value` * | All of it, as it was. For a person, only their titles, and a mark of each address. | Whatever that thing holds |
| `by` * | Who said yes. | `person.` and their id, like `person.john-carter` |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `words` | What they said. | Text, up to 5,000 characters |

**What else is checked:**

- If this folder is gone, nothing runs until it's back. Otherwise, anyone could make themselves an admin.

## The schedule: when each one ran

When each thing on the required schedule last ran.

> **Proposed.** This is a first draft that nobody has agreed to yet.

**Where it is:** `data/schedule.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/schedule-state.schema.json`

```json
{
  "runs": {
    "outbox": {"last": "2026-03-15T13:00:12Z", "by_itself": true, "every": "3 hours"},
    "providers": {"last": "2026-03-13T13:00:09Z", "by_itself": true, "every": "1 week"}
  }
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `runs` * | Every required schedule. | A table: its name, from [the list](lists.md#the-schedule), with [fields of its own](#the-schedule-when-each-one-ran-runs) |

<a id="the-schedule-when-each-one-ran-runs"></a>

### The schedule: when each one ran: `runs`

One of them.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `last` | When it last ran. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by_itself` | Whether it has run by itself, with nobody in the chat. | `true` or `false` |
| `every` * | How often it should run. | Like `3 hours`, `1 day` or `1 week` |

## Computers

Which computers this church runs ChurchKit on, and which one sends.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [Does only one computer send?](open-questions.md#one-computer)

**Where it is:** `data/computers.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/computers.schema.json`

```json
{
  "sends": "agent",
  "computers": {
    "agent": {
      "called": "The agent's own computer",
      "last_seen": "2026-03-15T13:00:12Z"
    },
    "office": {"called": "The office computer", "last_seen": "2026-03-10T15:12:44Z"}
  }
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `sends` * | The one that sends, asks people, and has the agent's schedule. | The id of a computer, like `agent` |
| `computers` * | Every computer. | A table: its id, with [fields of its own](#computers-computers) |

<a id="computers-computers"></a>

### Computers: `computers`

One computer.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `called` * | What the church calls it. | Text, up to 120 characters |
| `last_seen` * | When ChurchKit last ran on it. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

## ChurchKit's version here

Which version this church has, and which one its agent has taken in.

> **Carried over.** This is how it is today. We haven't gone over it for The Design yet. Open: [How do the churches that use ChurchKit now get to the new design?](open-questions.md#updates)

**Where it is:** `data/churchkit.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/version-state.schema.json`

```json
{
  "here": "0.12.0",
  "taken_in": "0.12.0",
  "form": 4
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `here` * | The version that's installed. | Text, up to 20 characters |
| `taken_in` * | The last version whose changes the agent has dealt with. Until it's the same, every command says what's still to do. | Text, up to 20 characters |
| `form` * | Which form the church's data is in. A number, one higher each time the form changes. | A whole number, 1 or more |

## A bug that happened

What's kept when ChurchKit itself breaks.

> **Carried over.** This is how it is today. We haven't gone over it for The Design yet.

**Where it is:** `work/faults/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/fault.schema.json`

```json
{
  "id": "0-12-0-keyerror-3f9a",
  "churchkit": "0.12.0",
  "ran": "flow continue",
  "kind": "KeyError",
  "where": "kit/runner.py, take_in",
  "first": "2026-03-08T21:44:12Z",
  "times": 1
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | A mark made from the version, the kind of error and where it was. The same bug twice is one file. | Text, up to 40 characters |
| `churchkit` * | The version. | Text, up to 20 characters |
| `ran` * | The command, without anything that was typed after it. | Text, up to 80 characters |
| `kind` * | The kind of error. | Text, up to 80 characters |
| `where` * | Which file of ChurchKit, and which function. | Text, up to 200 characters |
| `lines` | The last places in ChurchKit's own code. | A list. Each one: text, up to 300 characters |
| `first` * | When it first happened. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `times` * | How often. | A whole number, 1 or more |
| `report` | The report about it, if there is one. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |

**What else is checked:**

- Nothing that belongs to the church is in it.

## Report

Something the agent tells the people who make ChurchKit.

> **Carried over.** This is how it is today. We haven't gone over it for The Design yet. Open: [How do reports work?](open-questions.md#reports)

**Where it is:** `data/reports/<code>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/report.schema.json`

```json
{
  "report": "7d1e",
  "kind": "problem",
  "title": "Subtitles are one second late when the recording was cut",
  "words": "I cut a recording that started with 90 seconds of silence. ...",
  "state": "posted",
  "link": "https://github.com/solafide-dev/church-kit/issues/1",
  "made": "2026-03-09T14:10:00Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `report` * | Its code. It's in the last line of the post, so that it's never posted twice. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `kind` * | What kind it is. | `bug`: ChurchKit broke. It's written from what was kept<br>`problem`: Something didn't work the way it should<br>`page`: A page says something that isn't so<br>`gap`: The agent had to write a skill of its own<br>`idea`: Something it can't do<br>`built`: Something new that works, for other churches to use<br>`security`: A weakness. It goes to a private place |
| `title` * | One line. | Text, up to 120 characters |
| `words` * | The report itself. | Text, up to 60,000 characters |
| `state` * | Where it stands. | `written`: It's ready, and the agent hasn't posted it<br>`begun`: The agent is posting it<br>`posted`: It's up<br>`dropped`: It won't be posted |
| `link` | Where it is, once it's posted. | An address that starts with `https://` |
| `made` * | When it was written. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
