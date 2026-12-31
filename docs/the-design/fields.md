<!-- Made by spec/make.py from the files in spec/. Change those, and not this page. -->

# Every field

Every kind of file that ChurchKit reads or writes, with every field. One with a star always has to be there. The schemas themselves are in `spec/schemas/`.

## A flow

A list of steps, in no particular order. The name of the file is the name of the flow.

**Where it is:** `flows/<name>.yaml`

```yaml
works_on: sermon
steps:
- name: transcript
  tool: whisper.transcribe
- name: texts
  tool: churchkit.write-summary
  approval:
    who:
    - person.john-carter
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `works_on` * | The kind of record that it works on. For something that's about the whole church, it's `church`. | A name in small letters, like `john-carter`. |
| `steps` * | The steps. | A list. |
| `steps.name` * | What the church calls this step. Each name is there once. | A name in small letters, like `john-carter`. |
| `steps.tool` * | Who does it, and what. | Who does it, and what, like `whisper.transcribe`. |
| `steps.settings` | What the tool is told, for this step only. [The list of tools](lists.md#tools) has the settings of each. | A table. |
| `steps.requires` | What this step waits for besides what its tool needs: fields and steps, in one list. | A list. Each one: a step of the same flow, like `step.texts` or a field, with its kind first, like `sermon.passage`. |
| `steps.approval` | Whose yes it takes before the step is done. Without it, nobody is asked. | A table. |
| `steps.approval.who` * | Who is asked. A role is everyone who has it. | A list. Each one: a role or a person, like `role.elder` or `person.john-carter`. |
| `steps.approval.yeses` | How many have to say yes. | A whole number. Without it: `1`. |
| `steps.helper` | A configured provider that does the agent's part of this step. Without it, the agent does it. | A name in small letters, like `john-carter`. |
| `steps.try_again_after` | If the tool finds nothing yet: how long until it looks again. | A length of time in days, hours and minutes, from large to small, like `10m`, `3h` or `5h30m`. |
| `steps.help_after` | How long the step can wait, for data or for an answer, before the admins are told that it's stuck. Without it, the agent decides when to tell them. | A length of time in days, hours and minutes, from large to small, like `10m`, `3h` or `5h30m`. |

## The schedule

What the agent should have on its own schedule. ChurchKit starts none of it.

**Where it is:** `config/schedule.yaml`

```yaml
tasks:
- name: new-episodes
  cron: 0 7 * * *
  prompt: Start the flow new-episodes for the church, and see it through.
- name: retreat-reminder
  at: '2026-05-01T09:00:00-05:00'
  prompt: Start the flow remind-leaders for the spring retreat.
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `tasks` * | Every task. Each has either `cron` or `at`. | A list. |
| `tasks.name` * | Its name. | A name in small letters, like `john-carter`. |
| `tasks.cron` | When, if it repeats. | Five fields of cron in the church's time zone, like `0 13 * * 0`. |
| `tasks.at` | When, if it happens once. | A date and time with its offset, like `2026-03-08T13:00:00-05:00`. |
| `tasks.prompt` * | What the agent is told. | Text. |

## The church's settings

What the church decided about itself. A flow reads these as `church.` too.

**Where it is:** `config/church.yaml`

```yaml
name: Example Church
time_zone: America/Chicago
roles:
  elder: {}
  flow-manager:
    may:
    - change-flows
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `name` * | The church's name. | Text. |
| `time_zone` * | The time zone of every date and time, like `America/Chicago`. | Text. |
| `roles` | The church's roles, each with its permissions. `admin` isn't on the list, since it always has all of them. | A table. On the left: a name in small letters, like `john-carter`. |
| `roles.may` | What everyone with this role may do. Leave it out if it's nothing. | A list. Each one: a permission from [the list](lists.md#permissions). |

## A configured provider

A provider as this church has set it up. The name of the file is its id, the part before the dot in a tool's name. If it needs a key, that's in `.env` under the same id, like `YOUTUBE_KEY`.

**Where it is:** `config/providers/<id>.yaml`

```yaml
provider: youtube-browser
settings:
  channel: Example Church
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `provider` * | Which provider it is. | A name in small letters, like `john-carter`. |
| `settings` | What this church always wants here. A step can still say something else. | A table. |
| `approved` | Whether what comes from here counts as approved, like the church's planning program. | `true` or `false`. Without it: `false`. |

## Any record

What every record has, whatever its kind.

**Where it is:** `data/<kind>/<id>.json`

```json
{
  "id": "6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "sources": {
    "sermon.title": {
      "by": "person.john-carter",
      "version": 1
    }
  },
  "meta": {
    "churchkit": "0.12.0",
    "updated": "2026-03-08T13:01:00-05:00"
  }
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `id` * | Names it everywhere. It's a UUID, apart from a person's, which is their name, and the church's, which is `church`. | A name in small letters, like `john-carter`. |
| `belongs_to` | The record that it's part of, like the sermon that a clip is from. A step of the sermon's flow whose tool works on clips does its work once for each clip of that sermon. | A record: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. |
| `sources` | For each field, where it came from. | A table. On the left: a field, with its kind first, like `sermon.passage`. |
| `sources.by` * | Who gave it or which tool made it. | Text. |
| `sources.version` * | Goes up by one with each change. | A whole number, counted from 1. |
| `sources.made_from` | What a tool made it from, each with its version. If one of these changes, it's made again. | A table. On the left: a field, with its kind first, like `sermon.passage`. On the right: a whole number, counted from 1. |
| `meta` | About the file itself. | A table. |
| `meta.churchkit` * | The version of ChurchKit that wrote it. | Text. |
| `meta.updated` * | When it was last changed. | A date and time with its offset, like `2026-03-08T13:00:00-05:00`. |
| `meta.comment` | A comment. | Text. |

## A sermon

It begins with whatever is known first. It also has what [every record](#any-record) has.

**Where it is:** `data/sermon/<id>.json`

```json
{
  "id": "6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "date": "2026-03-08",
  "title": "The Good Shepherd",
  "passage": "John 10:1-18",
  "posts": {
    "youtube": {
      "post-video": {
        "link": "https://youtu.be/example",
        "went_up": "2026-03-08T16:02:00-05:00"
      }
    }
  }
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `date` * | The day it was preached, or will be. It can change. | A date, like `2026-03-08`. |
| `title` | The title. | Text. |
| `passage` | The passage. | Text. |
| `preacher` | Who preached. | Text. |
| `recording` | The recording, as it came. | The path of a file in the church's folder. |
| `bounds` | If the recording is longer than the sermon: where the sermon begins and ends in it. | A table. |
| `bounds.start` * | Where it begins. | Seconds from the start. |
| `bounds.end` * | Where it ends. | Seconds from the start. |
| `cut` | Only the sermon, cut out of a longer recording. The longer one is kept. | The path of a file in the church's folder. |
| `leveled` | The recording with its sound evened out. If the sermon was cut out of a longer one, it's the cut one. | The path of a file in the church's folder. |
| `transcript` | [What was said](#a-transcript). | The path of a file in the church's folder. |
| `cut_transcript` | The transcript of `cut`, with its times counted from where the cut begins. | The path of a file in the church's folder. |
| `subtitles` | The subtitles. | The path of a file in the church's folder. |
| `summary` | What the sermon teaches, in a few sentences. | Text. |
| `title_card` | The Sermon Title Card, if the church uses one. | The path of a file in the church's folder. |
| `video` | The video that goes out. | The path of a file in the church's folder. |
| `media` | Every place where it exists. | A list. |
| `media.where` * | A configured provider. | A name in small letters, like `john-carter`. |
| `media.link` * | Its address there. | Text. |
| `media.start` * | Where the sermon begins in this copy. It's 0 if nothing comes before it. | Seconds from the start. |
| `media.end` * | Where it ends. It's the last second if nothing comes after it. | Seconds from the start. |
| `media.length` * | How long this copy is. | Seconds from the start. |
| `posts` | What was written for each post, by provider and then by tool, like `sermon.posts.youtube.post-video.link`. | A table. On the left: a name in small letters, like `john-carter`. On the right: a table. On the left: a name in small letters, like `john-carter`. |
| `posts.title` | Its title there, if it's another one. | Text. |
| `posts.words` | Its words there. | Text. |
| `posts.link` | Its address, once it's up. | A web address. |
| `posts.went_up` | When it went up. | A date and time with its offset, like `2026-03-08T13:00:00-05:00`. |

## A transcript

It has the id of its sermon.

**Where it is:** `data/transcript/<id>.json`

```json
{
  "sentences": [
    {
      "start": 0,
      "end": 4.2,
      "words": "Turn with me to John chapter ten."
    }
  ]
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `sentences` * | One line for each sentence, so that one wrong word can be put right. | A list. |
| `sentences.start` * | When it begins. Subtitles are made from it. | Seconds from the start. |
| `sentences.end` * | When it ends. | Seconds from the start. |
| `sentences.words` * | What was said. | Text. |

## A person

Someone ChurchKit has to contact, or who may do something. It also has what [every record](#any-record) has.

**Where it is:** `data/person/<id>.json`

```json
{
  "id": "john-carter",
  "name": "John Carter",
  "roles": [
    "elder"
  ],
  "reach": [
    {
      "by": "gmail",
      "at": "john@example.org"
    }
  ]
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `name` * | Their name. | Text. |
| `roles` | Their roles, from the church's list. `admin` is always one of them. | A list. Each one: a name in small letters, like `john-carter`. |
| `may` | Permissions of their own, besides those of their roles. | A list. Each one: a permission from [the list](lists.md#permissions). |
| `reach` | How they're reached. The first way is used first, and the next one if it fails. | A list. |
| `reach.by` * | A configured provider that sends messages. | A name in small letters, like `john-carter`. |
| `reach.at` | Their address there. The agent's own chat has none. | Text. |

## The church

The church's own record. ChurchKit writes it, and a church's own fields can be added. It also has what [every record](#any-record) has.

**Where it is:** `data/church/church.json`

```json
{
  "id": "church",
  "sermon_website": "https://sermons.example.org"
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `sermon_website` | The address of the sermon website, once there is one. | A web address. |

## Where things stand

What the agent sees. It's the same form for one run and for everything that's open, so a new chat can go on from it.

**Where it is:** printed by every flow command

```json
{
  "runs": [
    {
      "id": "7c31",
      "flow": "post-sermon",
      "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
      "state": "running",
      "done": [
        "recording",
        "transcript"
      ],
      "working": [
        {
          "step": "sound"
        }
      ],
      "waiting": [
        {
          "step": "video",
          "for": "sermon.leveled"
        }
      ],
      "watch": "data/runs/7c31.json"
    }
  ],
  "needs_you": {
    "steps": [
      {
        "run": "7c31",
        "step": "texts",
        "command": "churchkit flow do 7c31 --step texts"
      }
    ]
  }
}
```

```json
{
  "runs": [
    {
      "id": "9d04",
      "flow": "make-clips",
      "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
      "state": "running",
      "done": [
        "find-clips"
      ],
      "waiting": [
        {
          "step": "clip-texts",
          "record": "clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680",
          "for": "John's answer",
          "since": "2026-03-08T17:02:00-05:00"
        }
      ],
      "watch": "data/runs/9d04.json"
    }
  ],
  "needs_you": {
    "steps": [
      {
        "run": "9d04",
        "step": "clip-texts",
        "record": "clip/c4e81f07-93bd-4d26-a1f8-5b60e2d7934a",
        "command": "churchkit flow do 9d04 --step clip-texts --record clip/c4e81f07-93bd-4d26-a1f8-5b60e2d7934a"
      }
    ],
    "sign_ins": [
      {
        "provider": "youtube",
        "why": "YouTube shows its sign-in page.",
        "command": "churchkit provider check youtube"
      }
    ]
  }
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `runs` * | The runs that were asked for, or every open one. | A list. |
| `runs.id` * | Names the run. | A short id that ChurchKit makes, like `7c31`. |
| `runs.flow` * | Which flow. | A name in small letters, like `john-carter`. |
| `runs.record` * | What it works on. | A record: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. |
| `runs.state` * | As in [the run](#a-run). | One of `running`, `held`, `done`, `stopped`. |
| `runs.why` | Why it's held or was stopped. | Text. |
| `runs.done` * | The steps that are done. One that works on several records is here when all of them are done. | A list. Each one: a name in small letters, like `john-carter`. |
| `runs.working` | What is running in the background now. | A list. |
| `runs.working.step` * | Which step. | A name in small letters, like `john-carter`. |
| `runs.working.record` | Which record, if the step works on several. | A record: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. |
| `runs.waiting` * | What can't go on now. | A list. |
| `runs.waiting.step` * | Which step. | A name in small letters, like `john-carter`. |
| `runs.waiting.record` | Which record, if the step works on several. | A record: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. |
| `runs.waiting.for` * | What it's waiting for: fields, steps, or a person's answer. | Text. |
| `runs.waiting.since` | Since when, if it's waiting for an answer or for something from outside. The agent decides by this when to tell the admins. | A date and time with its offset, like `2026-03-08T13:00:00-05:00`. |
| `runs.failed` | What failed. | A list. |
| `runs.failed.step` * | Which step. | A name in small letters, like `john-carter`. |
| `runs.failed.record` | Which record, if the step works on several. | A record: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. |
| `runs.failed.why` * | Why. | Text. |
| `runs.watch` * | The file that ChurchKit changes whenever a step is done, has failed or was answered. An agent that can watch a file watches this one. Any other uses `churchkit flow wait`. | The path of a file in the church's folder. |
| `needs_you` * | What needs the agent now, in every run that's shown. What comes first is up to the agent. If it's empty, nothing does. | A table. |
| `needs_you.steps` | Steps to do, each with its command. | A list. |
| `needs_you.steps.run` * | Which run. | A short id that ChurchKit makes, like `7c31`. |
| `needs_you.steps.step` * | Which step. | A name in small letters, like `john-carter`. |
| `needs_you.steps.record` | Which record, if the step works on several. Each has an entry of its own. | A record: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. |
| `needs_you.steps.command` * | The command, ready to run. | Text. |
| `needs_you.messages` | Messages to send. | A list. Each one: [A message](#a-message). |
| `needs_you.sign_ins` | Providers that the agent has to sign in to again. | A list. |
| `needs_you.sign_ins.provider` * | Which configured provider. | A name in small letters, like `john-carter`. |
| `needs_you.sign_ins.why` * | What it answered. | Text. |
| `needs_you.sign_ins.command` * | The command that says whether it's connected again. | Text. |
| `asked` | Messages whose answer is still open. Someone may have answered in another way. | A list. Each one: [A message](#a-message). |
| `outbox` | What's waiting to go out. | A list. Each one: [Something in the outbox](#something-in-the-outbox). |

## A run

One flow at work on one record. What it made is on the record, and what can go next is worked out from there.

**Where it is:** `data/runs/<id>.json`

```json
{
  "id": "7c31",
  "flow": "post-sermon",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "state": "running",
  "steps": {
    "recording": {
      "state": "done",
      "since": "2026-03-08T13:01:00-05:00"
    },
    "transcript": {
      "state": "working",
      "since": "2026-03-08T13:01:00-05:00",
      "has": "b20e"
    }
  }
}
```

```json
{
  "id": "9d04",
  "flow": "make-clips",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "state": "running",
  "steps": {
    "clip-texts": {
      "state": "working",
      "since": "2026-03-08T17:00:00-05:00",
      "records": {
        "clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680": {
          "state": "done",
          "since": "2026-03-08T17:20:00-05:00"
        },
        "clip/c4e81f07-93bd-4d26-a1f8-5b60e2d7934a": {
          "state": "asked",
          "since": "2026-03-08T17:02:00-05:00"
        }
      }
    }
  }
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `id` * | Names this run in every command. | A short id that ChurchKit makes, like `7c31`. |
| `flow` * | Which flow. | A name in small letters, like `john-carter`. |
| `record` * | What it works on. | A record: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. |
| `state` * | `held`: nothing of it goes out until someone lets it go. `stopped`: it's over, and nothing of it goes on. | One of `running`, `held`, `done`, `stopped`. |
| `why` | Why it's held or was stopped, in a sentence. | Text. |
| `steps` * | Each step that has begun. One that isn't here hasn't. | A table. On the left: a name in small letters, like `john-carter`. |
| `steps.state` * | Where it stands. `asked`: it's made, and waits for its yes. | One of `working`, `asked`, `done`, `failed`. |
| `steps.since` * | Since when. That's what `help_after` counts from. | A date and time with its offset, like `2026-03-08T13:00:00-05:00`. |
| `steps.has` | The agent task or the background step that has it now. After a restart, that's where it goes on. | A short id that ChurchKit makes, like `7c31`. |
| `steps.why` | If it failed: why, in a sentence. | Text. |
| `steps.records` | If the step works on several records, like the clips of a sermon: where each one stands. Each has a question and a yes of its own. The step is `done` when all of them are, and a later step can go on with one of them before that. | A table. On the left: a record: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. |
| `steps.records.state` * | As for a step. | One of `working`, `asked`, `done`, `failed`. |
| `steps.records.since` * | Since when. | A date and time with its offset, like `2026-03-08T13:00:00-05:00`. |
| `steps.records.has` | The agent task or the background step that has this record now. | A short id that ChurchKit makes, like `7c31`. |
| `steps.records.why` | If it failed: why, in a sentence. | Text. |

## A message

One message to one person. A question to two people is two messages, and each has a thread of its own.

**Where it is:** `data/messages/<id>.json`

```json
{
  "id": "5e1c",
  "kind": "yes",
  "to": "person.john-carter",
  "by": "gmail",
  "run": "7c31",
  "step": "texts",
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "shows": {
    "sermon.title": 1,
    "sermon.summary": 1
  },
  "words": "Hi John, this is the church's AI agent. Here are the texts for Sunday's sermon.",
  "state": "answered",
  "answer": {
    "from": "person.john-carter",
    "words": "1",
    "means": "yes"
  }
}
```

```json
{
  "id": "5e2d",
  "kind": "yes",
  "to": "person.john-carter",
  "by": "gmail",
  "run": "7c31",
  "step": "title-card",
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "choices": [
    {
      "sermon.title_card": 1
    },
    {
      "sermon.title_card": 2
    },
    {
      "sermon.title_card": 3
    }
  ],
  "words": "Hi John, this is the church's AI agent. Which title card should Sunday's sermon have?",
  "files": [
    "work/sermon/card-1.jpg",
    "work/sermon/card-2.jpg",
    "work/sermon/card-3.jpg"
  ],
  "state": "answered",
  "answer": {
    "from": "person.john-carter",
    "words": "2",
    "means": "yes",
    "chose": 2
  }
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `id` * | Names it in every command. | A short id that ChurchKit makes, like `7c31`. |
| `kind` * | Which of [the messages](lists.md#messages) it is. | One of `yes`, `missing`, `trouble`, `changed`, `decide`, `tell`. |
| `to` * | Who gets it. | A person, like `person.john-carter`. |
| `by` * | The way it goes: a configured provider. | A name in small letters, like `john-carter`. |
| `run` | The run it's for, if it's for one. | A short id that ChurchKit makes, like `7c31`. |
| `step` | The step it's for. | A name in small letters, like `john-carter`. |
| `about` * | The one thing that it's about. | What it's about: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`, `flow/new-episode` or `outbox/a91d`. |
| `shows` | The fields it shows, each with its version. A yes counts for these and no others. | A table. On the left: a field, with its kind first, like `sermon.passage`. On the right: a whole number, counted from 1. |
| `choices` | If the step made several to choose from: the fields of each one, with their versions, in the order of their numbers in the message. It takes the place of `shows`. | A list. Each one: a table. On the left: a field, with its kind first, like `sermon.passage`. On the right: a whole number, counted from 1. |
| `words` * | What it says. | Text. |
| `files` | The files that go with it. | A list. Each one: the path of a file in the church's folder. |
| `state` * | `closed`: no answer is needed anymore. | One of `to-send`, `sent`, `answered`, `closed`. |
| `answer` | What came back. | A table. |
| `answer.from` * | Whose answer it is. | A person, like `person.john-carter`. |
| `answer.brought_by` | Who passed it on, if they didn't say it themselves. | A person, like `person.john-carter`. |
| `answer.words` * | Exactly what they said. | Text. |
| `answer.means` * | What the agent took it to mean. `given`: they gave what was missing. | One of `yes`, `change`, `cancel`, `given`. |
| `answer.chose` | The number of the choice that they picked. It's their yes to that one and to no other. | A whole number. |

## Something in the outbox

One finished thing on its way to one place.

**Where it is:** `data/outbox/<id>.json`

```json
{
  "id": "a91d",
  "tool": "youtube.post-video",
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "run": "7c31",
  "step": "youtube",
  "sends": {
    "sermon.title": 1,
    "sermon.summary": 1,
    "sermon.video": 1
  },
  "state": "waiting",
  "why": "YouTube doesn't answer."
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `id` * | Names it in every command. | A short id that ChurchKit makes, like `7c31`. |
| `tool` * | The tool that sends it. | Who does it, and what, like `whisper.transcribe`. |
| `about` * | What it's from: a record. | What it's about: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`, `flow/new-episode` or `outbox/a91d`. |
| `run` | The run it came from, if one did. | A short id that ChurchKit makes, like `7c31`. |
| `step` | Which step. | A name in small letters, like `john-carter`. |
| `sends` * | The fields that go out, each with its version. | A table. On the left: a field, with its kind first, like `sermon.passage`. On the right: a whole number, counted from 1. |
| `state` * | `sending` is saved before the first try, so a crash can't lead to a second post. `unsure`: it may be out, and nobody can tell. `held`: something looks off. | One of `waiting`, `sending`, `unsure`, `held`, `sent`, `canceled`. |
| `why` | Why it's waiting, held, unsure or canceled. | Text. |

## A line of the log

One thing that happened.

**Where it is:** `data/log/<year>-<month>.jsonl`

```json
{
  "at": "2026-03-08T15:12:00-05:00",
  "what": "approved",
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "field": "sermon.summary",
  "version": 1,
  "who": "person.john-carter",
  "by": "gmail",
  "words": "1"
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `at` * | When. | A date and time with its offset, like `2026-03-08T13:00:00-05:00`. |
| `what` * | What happened. | One of `asked`, `answered`, `given`, `made`, `approved`, `changed`, `sent`, `told`, `held`, `released`, `stopped`, `started`, `failed`, `removed`. |
| `about` * | What it's about. | What it's about: its kind and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`, `flow/new-episode` or `outbox/a91d`. |
| `field` | Which field of it. | A field, with its kind first, like `sermon.passage`. |
| `version` | Which version of that field. | A whole number, counted from 1. |
| `who` * | Who did it: a person, a tool, or `agent`. | Text. |
| `to` | Who was asked or told. | A person, like `person.john-carter`. |
| `by` | The way it was sent or came in. | A name in small letters, like `john-carter`. |
| `words` | Exactly what was said, or why it happened. Only keys and passwords are cut out. | Text. |

## The answer to an agent task

It's there from the start, with a blank for everything that's asked. Next to it is `task.md`, with the question.

**Where it is:** `work/agent-tasks/<id>/answer.json`

```json
{
  "done": true,
  "fields": {
    "sermon.summary": "Jesus knows his sheep by name and lays down his life for them."
  }
}
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `done` * | Whether it could be done. | `true` or `false`. |
| `why` | If not: at which point, and what was there. | Text. |
| `fields` | What was asked for. The form of each is in the schema of its record. | A table. On the left: a field, with its kind first, like `sermon.passage`. |
| `choices` | In the place of `fields`, if the task asks for several to choose from: the fields of each one. A task only asks for that if the step has an `approval` line, because someone has to pick. | A list. Each one: a table. On the left: a field, with its kind first, like `sermon.passage`. |
| `notes` | What would help next time on this website. Nothing about what was posted. | Text. |

## A tool's contract

What a tool's name stands for, whoever offers it.

**Where it is:** `spec/tools.yaml`, or `beside a provider's own tool`

```yaml
about: Posts the video of a sermon.
needs:
- sermon.video
- sermon.title
uses:
- sermon.summary
sends: true
late: send
there_already: leave
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `about` * | What it does. | Text. |
| `needs` | The fields it can't work without. In a field's name, `this` stands for the step's own tool, and `for` for each tool in the setting `for`. If a field is of another kind than the flow's record, the step does its work once for each record of that kind that belongs to it. In a flow for the church, that's each one that this run began. | A list. Each one: a field, with its kind first, like `sermon.passage`. |
| `may_need` | Fields it can't work without in some cases. `about` says in which. A flow has to have them for certain, because nobody knows beforehand which case it will be. | A list. Each one: a field, with its kind first, like `sermon.passage`. |
| `needs_from` | Settings that name more fields it can't work without: a field, a list of them, or words with fields in braces. The link of a post is the exception: the step waits for the step that posts it, and not for the link. | A list. Each one: text. |
| `uses` | Fields it uses if they're there. It doesn't wait for them. | A list. Each one: a field, with its kind first, like `sermon.passage`. |
| `gives` | The fields it always makes. Two steps of a flow can't give the same one. | A list. Each one: a field, with its kind first, like `sermon.passage`. |
| `gives_from` | Settings that name the fields it makes. | A list. Each one: text. |
| `gives_with` | Fields it always makes if a setting says so, each with that setting and its value. | A table. On the left: a field, with its kind first, like `sermon.passage`. On the right: a table. |
| `may_give` | Fields it fills if it can and nobody has yet. | A list. Each one: a field, with its kind first, like `sermon.passage`. |
| `begins` | The kind of record that it begins, one for each new thing it finds. If the step works on a record of another kind, the new ones belong to that one. | A name in small letters, like `john-carter`. |
| `remade_with` | The fields whose change makes it run again. Without it, that's everything in `needs`. | A list. Each one: a field, with its kind first, like `sermon.passage`. |
| `settings` | What it can be told, each as a JSON Schema. | A table. |
| `must_set` | The settings it can't work without. A flow that leaves one out is refused. | A list. Each one: text. |
| `sends` | Whether it sends something. If so, it goes through the outbox. | `true` or `false`. Without it: `false`. |
| `late` | If the day it's about has passed. | One of `send`, `ask`. Without it: `send`. |
| `there_already` | If it's there already. | One of `leave`, `replace`. Without it: `leave`. |

## A provider

One way of doing something. Next to it is a file for each tool, code or a runbook for the agent, and one that checks whether it's working.

**Where it is:** `providers/<name>/provider.yaml`, or `custom/providers/<name>/provider.yaml`

```yaml
tools:
- send-message
costs: Free. It takes a Gmail account that belongs to the church.
reads_replies: true
```

| Field | What it's for | What can be there |
| --- | --- | --- |
| `tools` * | The tools it offers. A name from ChurchKit's list means ChurchKit's contract. A tool of its own has its contract beside it. | A list. Each one: a name in small letters, like `john-carter`. |
| `settings` | What a church can choose, each as a JSON Schema. | A table. |
| `costs` * | What it costs and what it takes, in a sentence or two, for the church to choose by. | Text. |
| `reads_replies` | For one that sends messages: whether it can read what comes back. If not, it's never used for a question. | `true` or `false`. |
