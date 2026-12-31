<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# What ChurchKit writes while it works

The files in `data/` and `work/` that ChurchKit writes by itself. Nobody edits them. They're here so that everyone who builds or fixes ChurchKit knows exactly what's in them.

A field with a star has to be there. Where a field is open, it links to the question.

## Run

One flow at work on one record.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [Is there a file for each run?](open-questions.md#run-file)

**Where it is:** `data/runs/<flow>/<record id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/run.schema.json`

```json
{
  "id": "sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "flow": "sunday",
  "flow_print": "sha256:a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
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
      "codes": ["91c0"],
      "made": {"sermon.picture": 1},
      "why": "Waiting for a yes from an elder"
    },
    "youtube": {
      "state": "outbox",
      "since": "2026-03-08T22:20:05Z",
      "codes": ["c2d8"],
      "why": "YouTube is signed out"
    }
  },
  "notes": [
    {
      "words": "The recording is silent for 40 seconds near the start.",
      "field": "sermon.recording",
      "step": "transcript"
    }
  ]
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | The flow and the record. | The flow, a slash and the record's id, like `sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. For a flow about the church as a whole, it's the day it started, like `new-look/2026-03-08`, and `-2` for a second one that day |
| `flow` * | Which flow. | Small letters, digits and hyphens, like `main-channel` |
| `flow_print` * | A mark of the flow as it was when the run last went on. That's how ChurchKit notices that the flow changed. | `sha256:` and 64 characters. ChurchKit works it out |
| `record` * | Which record it works on. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `state` * | Where it stands. | `queued`: It waits until there's room, because `max_copies` of this flow are running<br>`running`: Something is being done, or could be<br>`waiting`: Everything that's left waits for a person, a day, a file or a provider<br>`finished`: Every step is done, skipped or in the outbox<br>`stopped`: Someone took the record off the flow<br>`ended`: It wasn't finished, and its time was up or a newer one took its place |
| `started` * | How it began. | [Fields of its own](#run-started) |
| `steps` * | Each step that has begun. A step that isn't here hasn't. Whether it could begin is worked out again each time, and never saved. | A table: the step's name, with [fields of its own](#run-steps) |
| `notes` | What tools and the agent noticed. Each one is shown with every question about something that was made from its field. | A list. [Each line has fields of its own](#run-notes) |
| `finished` | When it was finished. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `ended` | If it ended unfinished. | [Fields of its own](#run-ended) |

<a id="run-started"></a>

### Run: `started`

How it began.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` * | Who or what started it: `schedule`, `new`, or a person, like `person.ada-vale`. | Text, up to 90 characters |

<a id="run-steps"></a>

### Run: `steps`

One step.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `state` * | Where it stands. | `working`: A worker, a helper or the agent has it<br>`waiting`: It's waiting for someone's yes, an answer, or a provider, or for something that isn't there yet<br>`outbox`: What it sends is in the outbox, and may be waiting for its day<br>`done`: It's finished, and what it made is saved<br>`skipped`: It won't be done, and `why` says why<br>`failed`: It can't be done the way things are, and `why` says why |
| `since` * | Since when. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `tries` | How often it has been tried. | A whole number, 0 or more |
| `part` | For a tool with several parts: the one it's at. | Small letters, digits and hyphens, like `main-channel` |
| `codes` | The worker, the agent task, the question or the outbox entries that have it now. A message to five people is five entries. | A list. Each one: four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `computer` | The computer that has it, if a worker or the agent does. Another computer leaves it alone. | The id of a computer, like `agent` |
| `made` | What it made, and which version. | A table: the field, and then a whole number from 1 |
| `looks_again` | If it's waiting for something that isn't there yet: when it looks the next time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `why` | Why it's waiting, skipped or failed, in a sentence for a person. | Text, up to 500 characters |

<a id="run-notes"></a>

### Run: `notes`

One note.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `words` * | What a person should know. | Text, up to 2,000 characters |
| `field` | Which field it's about. | The kind of record, a dot and the field, like `sermon.passage` |
| `step` | Which step it came from. | Small letters, digits and hyphens, like `main-channel` |

<a id="run-ended"></a>

### Run: `ended`

If it ended unfinished.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `why` * | Why. | `time`: Its `give_up_after` was over<br>`replaced`: A newer one took its place |
| `by` | If it was replaced: the newer one. | The flow, a slash and the record's id, like `sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. For a flow about the church as a whole, it's the day it started, like `new-look/2026-03-08`, and `-2` for a second one that day |

## Question

Something that ChurchKit asked people. The file stays until everything it's about has gone out, even if the flow is finished before that. So a late answer still counts.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [What is kept of a question?](open-questions.md#question-file)

**Where it is:** `data/questions/<code>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/question.schema.json`

```json
{
  "question": "91c0",
  "kind": "approval",
  "run": "sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "step": "picture",
  "about": [
    {
      "thing": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
      "field": "picture",
      "version": 1,
      "print": "sha256:d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2"
    }
  ],
  "words": "Is this picture okay for Sunday's sermon, \"The Good Shepherd\"? If something should be different, please say what.",
  "files": ["data/pictures/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6.jpg"],
  "asking": {"who": "title.elder"},
  "people": ["person.john-carter", "person.ruth-hale"],
  "asked": [
    {
      "person": "person.john-carter",
      "by": "gmail",
      "at": "2026-03-08T21:06:31Z",
      "message": "18e2f0",
      "why": "first"
    }
  ],
  "answers": [
    {
      "person": "person.john-carter",
      "by": "gmail",
      "at": "2026-03-08T21:40:12Z",
      "words": "Can you use a lighter background?",
      "says": [{"about": 1, "means": "change", "note": "Use a lighter background"}]
    }
  ],
  "state": "withdrawn",
  "made": "2026-03-08T21:06:30Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `question` * | The question's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `kind` * | What kind of question it is. | `approval`: Someone's yes to what a step made<br>`missing`: Something that only a person can give, like a title<br>`help`: A step has waited too long, like for a recording. The answer can give it, say that it's there now, or stop the flow<br>`choose`: Which one it is, like which of two recordings<br>`held`: Something looked off, like a clip of a sermon that was hidden. The answer sends it, puts it right or drops it<br>`confirm`: Whether ChurchKit understood what someone asked for. Nothing is changed before the yes<br>`test`: Whether the first post of a provider looks right<br>`change`: Someone's yes to a changed flow, setting or person<br>`decision`: Something people decide together, in the church's own words<br>`do`: Something that a person does, like posting a clip by hand. The answer says that it's done<br>`plain`: What someone thinks. The answer is never a yes to anything |
| `run` | Which run is waiting for it. | The flow, a slash and the record's id, like `sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. For a flow about the church as a whole, it's the day it started, like `new-look/2026-03-08`, and `-2` for a second one that day |
| `step` | Which step is waiting for it. | Small letters, digits and hyphens, like `main-channel` |
| `about` | What it's about, one line for each thing. An answer can be different for each line. | A list. [Each line has fields of its own](#question-about) |
| `words` * | Exactly what people were asked. | Text, up to 20,000 characters |
| `notes` | What people should know before they answer. Tools leave these. | A list. Each one: text, up to 500 characters |
| `files` | Files that were sent along, like a picture. | A list. Each one: text, up to 500 characters |
| `answers_offered` | The answers that the message lists, in order. Someone can always answer in their own words. | A list. [Each line has fields of its own](#question-answers-offered) |
| `choose_from` | If there's something to choose from: the choices. Pictures are kept in `data/versions/` for as long as this file is there. | A list. Each one: text, up to 20,000 characters |
| `would` | For `confirm`: what the yes would do. It's done exactly like this, or not at all. | [Fields of its own](#question-would) |
| `asked_by` | For `confirm`: the request it came from. | [Fields of its own](#question-asked-by) |
| `asking` * | Who is asked, and what happens if they don't answer. | [Fields of its own](church-files.md#who-is-asked) |
| `people` | Everyone who the rule named when the question was asked. With `how_many: all`, these are all of them. | A list. Each one: `person.` and their id, like `person.john-carter` |
| `has_to_say_yes` | People who said no to an earlier version, or wanted it different. Theirs is needed for this one too. | A list. Each one: `person.` and their id, like `person.john-carter` |
| `asked` * | Everyone who has been asked so far. | A list. [Each line has fields of its own](#question-asked) |
| `answers` * | What came back. | A list. [Each line has fields of its own](#question-answers) |
| `state` * | Where it stands. | `open`: Not enough answers yet<br>`answered`: It's settled<br>`withdrawn`: What it was about changed, and everyone who was asked was told<br>`closed`: Nobody has to answer anymore, because it was given or decided somewhere else |
| `next` | What happens next if the answers don't come. | [Fields of its own](#question-next) |
| `made` * | When it was first asked. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="question-about"></a>

### Question: `about`

One thing.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `thing` * | A record, a flow, a setting, a person or a provider, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `flow/sunday`. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `field` | Which field of it, if it's about one. | The field without the kind of record, like `picture` |
| `version` | Which version people were shown. Left out if there's nothing there yet. | A whole number from 1 |
| `print` | A mark of exactly what people were shown. If it's changed after that, their answer doesn't count for the new one. | `sha256:` and 64 characters. ChurchKit works it out |

<a id="question-answers-offered"></a>

### Question: `answers_offered`

One answer.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `words` * | What it says, like "No, try again". | Text, up to 200 characters |
| `means` * | What it counts as. | `yes`: A clear yes<br>`change`: Try again. They want it to be different<br>`no`: A clear no, where nothing was made: a changed setting, a decision or something that was asked for<br>`found`: They gave what was missing, or found out who has it<br>`now`: It's there now, so ChurchKit looks again right away<br>`stop`: Cancel it. They said so clearly. If it isn't clear, it's `unclear`, and they're asked |

<a id="question-would"></a>

### Question: `would`

For `confirm`: what the yes would do. It's done exactly like this, or not at all.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `does` * | The command, as it's run after the yes. | Text, up to 2,000 characters |
| `changes` | Each field that would change. | A list. [Each line has fields of its own](#question-would-changes) |
| `made_again` | What would be made again because of it. | A list. Each one: text, up to 200 characters |

<a id="question-would-changes"></a>

#### Question: would: `changes`

One field.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `field` * | Which field. | The field without the kind of record, like `passage` |
| `now` | What it says now. Left out if it's empty. | Whatever that field holds |
| `after` | What it would say. Left out if it's taken off. | Whatever that field holds |

<a id="question-asked-by"></a>

### Question: `asked_by`

For `confirm`: the request it came from.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who asked. | `person.` and their id, like `person.john-carter` |
| `by` * | Which configured provider it came through. | The id of a configured provider, like `main-channel` |
| `message` | The id of the message there. Left out for the owner, in the agent's chat. | Text, up to 300 characters |

<a id="question-asked"></a>

### Question: `asked`

One message.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who. | `person.` and their id, like `person.john-carter` |
| `by` * | Which configured provider carried it. | The id of a configured provider, like `main-channel` |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `message` | The id of the message, so that a reply can be found. | Text, up to 300 characters |
| `why` | Why they were asked. | `first`: They're the ones that the rule names<br>`next`: Nobody else answered<br>`find-out`: They should go and find out<br>`reminder`: They hadn't answered |
| `failed` | Why it couldn't be sent, if it couldn't. | Text, up to 500 characters |

<a id="question-answers"></a>

### Question: `answers`

One answer.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who. | `person.` and their id, like `person.john-carter` |
| `by` * | Which configured provider brought it. | The id of a configured provider, like `main-channel` |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `words` * | Exactly what they said. An address or a phone number in it is replaced with `[left out]`. | Text, up to 20,000 characters |
| `says` * | What it counts as, one line for each thing it's about. | A list. [Each line has fields of its own](#question-answers-says) |

<a id="question-answers-says"></a>

#### Question: answers: `says`

One line.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `about` | Which line of `about`, counted from 1. | A whole number, 1 or more | `1` |
| `means` * | What it counts as. | `yes`: A clear yes<br>`change`: Try again. They want it to be different<br>`no`: A clear no, where nothing was made: a changed setting, a decision or something that was asked for<br>`found`: They gave what was missing, or found out who has it<br>`now`: It's there now, so ChurchKit looks again right away<br>`stop`: Cancel it. They said so clearly. If it isn't clear, it's `unclear`, and they're asked<br>`unclear`: Not an answer yet<br>`overridden`: Someone who may override decided it |  |
| `note` | What should be different, in their words. The tool gets this when it does it over. | Text, up to 5,000 characters |  |
| `chose` | Which choices they took, counted from 1. | A list. Each one: a whole number, 1 or more |  |

<a id="question-next"></a>

### Question: `next`

What happens next if the answers don't come.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `does` * | What. | `remind`: Remind those who haven't answered<br>`ask-next`: Ask the next people<br>`another-way`: Ask the same people another way<br>`tell-admin`: Tell an admin that nobody answered, and once a week after that |

**What else is checked:**

- An answer counts only if it came from the address that's saved for that person.

## Outbox entry

One thing on its way to one configured provider, or one message to one person.

> **Partly decided.** [This page](outbox.md) says which parts are. Open: [When does "it isn't there" count?](open-questions.md#shows-late)

**Where it is:** `data/outbox/<code>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/outbox-entry.schema.json`

```json
{
  "entry": "c2d8",
  "tool": "main-channel.post-video",
  "settings": {"visibility": "public", "playlist": "Sermons"},
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "run": "sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "step": "youtube",
  "sends": {
    "sermon.posts.main-channel.post-video.title": 1,
    "sermon.posts.main-channel.post-video.words": 1,
    "sermon.video": 1,
    "sermon.subtitles": 1
  },
  "state": "waiting",
  "why": "YouTube is signed out",
  "tries": 0,
  "added": "2026-03-08T22:20:05Z",
  "late": "send",
  "there_already": "once"
}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `entry` * | The entry's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |  |
| `tool` * | The tool that sends it. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |  |
| `settings` | The tool's settings, as they were when it was put in. A later change of the flow doesn't change what's on its way. | The tool's settings |  |
| `about` * | What it's about: a sermon, or anything else that ChurchKit keeps. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |  |
| `run` | Which run it came from, if one did. | The flow, a slash and the record's id, like `sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. For a flow about the church as a whole, it's the day it started, like `new-look/2026-03-08`, and `-2` for a second one that day |  |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |  |
| `sends` | The fields that go out, and which version of each. | A table: the field, and then a whole number from 1 |  |
| `message` | If it's a message to someone. | [Fields of its own](#outbox-entry-message) |  |
| `state` * | Where it stands. | `waiting`: It hasn't been sent, the provider can't be reached, or it needs a link that isn't there yet<br>`sending`: A worker or the agent is doing it now<br>`sent`: The provider said it took it. ChurchKit hasn't seen all of it there yet<br>`there`: ChurchKit found it there, with everything on it<br>`unchecked`: The provider took it, and nobody can look whether it's there, like an email. It's finished<br>`not-sure`: The sending broke off, so it could have gone out or not<br>`failed`: It was refused, or they took it and never showed it<br>`dropped`: It was too late to be useful, or someone took it out |  |
| `why` | Why it's waiting, not sure, failed or dropped, or what's wrong with it there. | Text, up to 1,000 characters |  |
| `test` | Whether this is the first one of its kind, that the church looks at before any other goes out. | `true` or `false` | `false` |
| `tries` * | How often it was tried. Waiting for a provider isn't a try. | A whole number, 0 or more |  |
| `added` * | When it was put in. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `last_try` | When it was last tried. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `waits_for` | Links of other posts that it needs and that aren't there yet. It's sent once they are. | A list. Each one: the kind of record, a dot and the field, like `sermon.passage` |  |
| `not_before` | If it has a day to go out: the first moment it may. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `over` | When it's too late: the end of the day of its service. Left out if it's never too late. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `approval` | If the step that sends has an `approval` line: where that yes stands. It's for exactly the versions in `sends`. | [Fields of its own](#outbox-entry-approval) |  |
| `seen_by` | For a post: who is meant to see it. If fewer people can see the one that's there, it isn't finished. | `everyone`: Everyone<br>`people-with-the-link`: Only people who have the link, like a test<br>`only-the-church`: Only the church | `everyone` |
| `late` * | What to do if it's late. | `send`: Send it anyway<br>`newest`: Send only the newest of its kind. The older ones are closed together with it<br>`drop`: Drop it once it's over |  |
| `there_already` * | What to do if it's there already. | `once`: Never send it twice<br>`replace`: Put the new one in its place |  |
| `begun` | What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with. | [Fields of its own](#outbox-entry-begun) |  |
| `print` | For a file that was put somewhere: a mark of it. If the one that's there has another mark, someone else changed it, and it's never replaced. | `sha256:` and 64 characters. ChurchKit works it out |  |
| `link` | Its address, once it's up. | An address that starts with `https://` |  |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |  |

<a id="outbox-entry-message"></a>

### Outbox entry: `message`

If it's a message to someone.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `to` * | Who gets it. Their address isn't here. It's looked up when it's sent. | `person.` and their id, like `person.john-carter` |
| `words` * | Exactly what it says. | Text, up to 20,000 characters |
| `files` | Files that go with it. | A list. Each one: text, up to 500 characters |

<a id="outbox-entry-approval"></a>

### Outbox entry: `approval`

If the step that sends has an `approval` line: where that yes stands. It's for exactly the versions in `sends`.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `state` * | Where it stands. | `asked`: It needs a yes, and people are being asked<br>`yes`: It has every yes it needs<br>`change`: Someone wants it to be different<br>`canceled`: Someone doesn't want it at all |
| `by` | Everyone whose yes counts for it. | A list. Each one: `person.` and their id, like `person.john-carter` |
| `version` * | The version that they were shown. | A whole number from 1 |
| `at` * | When this last changed. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `question` | The question. The log has everyone's words. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |

<a id="outbox-entry-begun"></a>

### Outbox entry: `begun`

What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |
| `more` | Whatever else the tool needs to go on with the same post, like the number of the upload. | A table: a name, and then text, up to 500 characters |

**What else is checked:**

- It has `sends` or `message`, or neither if the tool puts out nothing of a record, like one that hides a post.
- No address or phone number is in it.

## Log line

One thing that happened. A line is never changed or removed.

> **Partly decided.** [This page](log.md) says which parts are. Open: [Which form does a line of the log have?](open-questions.md#log-shape)

**Where it is:** `data/log/<year>-<month>/<computer>.jsonl`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/log-line.schema.json`

```json
{
  "at": "2026-03-08T22:05:12Z",
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "field": "picture",
  "version": 2,
  "what": "approved",
  "who": "person.john-carter",
  "by": "gmail",
  "words": "Much better, thanks",
  "handed_in_by": "agent task 5b07",
  "code": "a3e1",
  "run": "sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "churchkit": "0.12.0",
  "before": "sha256:c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `about` * | What it's about: a record, a flow, a provider, a setting. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `field` | Which field of it, if it's about one. | The field without the kind of record, like `picture` or `posts.main-channel.post-video.words` |
| `version` | Which version of the field. | A whole number from 1 |
| `what` * | What happened. | `given`: A person gave a field<br>`made`: A tool or an AI made a field<br>`corrected`: A person changed a field<br>`taken-off`: A field was removed<br>`asked`: A question was sent to someone<br>`reminded`: Someone was asked again<br>`answered`: Someone answered<br>`approved`: A field has every yes it needs<br>`withdrawn`: A question or a task was taken back<br>`closed`: A question doesn't need an answer anymore<br>`queued`: Something was put in the outbox<br>`sent`: It was sent<br>`seen`: ChurchKit saw that it's there<br>`refused`: The provider refused it<br>`dropped`: It was dropped from the outbox<br>`handed-over`: An agent task was handed over<br>`handed-in`: Its answer came in<br>`sent-back`: The answer didn't fit<br>`started`: A flow started<br>`finished`: A flow finished<br>`stopped`: A record was taken off a flow<br>`ended`: A flow ended unfinished<br>`step-failed`: A step can't be done<br>`set-up`: A provider was set up<br>`broke`: A provider stopped working<br>`works-again`: It works again<br>`changed`: A flow, a setting or a person changed, with a yes<br>`updated`: ChurchKit was updated<br>`emptied`: The words of another line were taken out for good. `line` says which one<br>`requested`: Someone asked the agent for something that takes a yes, or that it didn't do<br>`noted`: Someone added a note |
| `who` * | Who or what did it. | A person like `person.john-carter`, `agent`, `churchkit`, the id of a helper, `makers` for the people who make ChurchKit, or `hand` if someone changed the file and nobody knows who |
| `to` | For a question or a message: who it went to. | `person.` and their id, like `person.john-carter` |
| `tool` | The tool that did it, if one did. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `by` | For a question or an answer: which configured provider carried it. | The id of a configured provider, like `main-channel` |
| `words` | Exactly what someone said, or why something happened. An address or a phone number in it is replaced with `[left out]`. | Text, up to 20,000 characters |
| `handed_in_by` | How ChurchKit knows: like `agent task 91c0`, or `gmail 18e2f0`. | Text, up to 200 characters |
| `code` | The question, agent task, worker or outbox entry it belongs to. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | The run it was part of, if there was one. | The flow, a slash and the record's id, like `sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. For a flow about the church as a whole, it's the day it started, like `new-look/2026-03-08`, and `-2` for a second one that day |
| `churchkit` | The version of ChurchKit that wrote the line. | Text, up to 20 characters |
| `line` | For `emptied`: the mark that the other line had before. That's how ChurchKit knows this one break in the log from any other. | `sha256:` and 64 characters. ChurchKit works it out |
| `before` * | A mark of the line before this one. If someone edits the log by hand, ChurchKit notices. | `sha256:` and 64 characters. ChurchKit works it out |

## How a provider is doing

What ChurchKit knows about one configured provider on one computer. A program or a sign-in can be there on one computer and missing on another. A test that the church has seen counts for all of them.

> **Proposed.** This is a first draft that nobody has agreed to yet.

**Where it is:** `data/providers/<computer>/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/provider-state.schema.json`

```json
{
  "id": "main-channel",
  "state": "works",
  "last_worked": "2026-03-08T22:41:02Z",
  "last_check": "2026-03-08T21:00:05Z",
  "computer": "agent",
  "set_up": {
    "at": "2026-01-14T15:30:00Z",
    "by": "person.ada-vale",
    "how": "The church's own Google account. The second person who gets the code is Ruth Hale."
  },
  "proofs": {
    "youtube-browser/signed-in": "2026-01-14T15:21:00Z",
    "youtube-browser/test-post": "2026-01-14T15:30:00Z"
  }
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `id` * | The configured provider. | The id of a configured provider, like `main-channel` |
| `state` * | Whether it works. | `new`: Its check hasn't passed yet<br>`works`: Its check passed<br>`broken`: Its check failed, or the work did<br>`off`: The church turned it off |
| `why` | What's wrong, if something is. | Text, up to 1,000 characters |
| `missing` | Programs that aren't on this computer. Only the tools that need them wait. | A list. Each one: text, up to 60 characters |
| `last_worked` | When it last did something, or when its check last passed. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `last_check` | When it was last checked. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `told` | When the admin was told that it's broken. That's how one problem makes one message. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `computer` | Which computer this is about. | The id of a computer, like `agent` |
| `set_up` | Who set it up, and how. | [Fields of its own](#how-a-provider-is-doing-set-up) |
| `proofs` | What was done to set it up, and when each thing was last seen to be true. | A table: the provider and the thing, like `youtube-browser/test-post`. A new way under the same id needs new ones, and then an exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `keys_end` | When a key ends, if it does. The admin hears two weeks before. [Open](open-questions.md#keys) | A table: the key, like `token`, and then a date, like `2026-03-08` |

<a id="how-a-provider-is-doing-set-up"></a>

### How a provider is doing: `set_up`

Who set it up, and how.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` | Who said yes to it. | `person.` and their id, like `person.john-carter` |
| `how` | What this church did that the provider's own steps don't say: which account, which choices. Never a password or a key. | Text, up to 5,000 characters |

## Worker: what to do

What a worker is told before it starts. It never changes afterward.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [Is work in the background right, the way the page has it?](open-questions.md#background)

**Where it is:** `work/workers/<code>/step.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/worker-step.schema.json`

```json
{
  "worker": "7c31",
  "run": "sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "step": "video",
  "tool": "churchkit.make-video",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "settings": {"width": 1920, "height": 1080, "rate": 30},
  "data": {
    "sermon.leveled": {
      "version": 1,
      "file": "work/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/leveled.mp3"
    },
    "sermon.picture": {
      "version": 2,
      "file": "data/pictures/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6.jpg"
    }
  },
  "made": "2026-03-08T21:58:02Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `worker` * | The worker's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | Which run it's for. Left out when someone uses a tool by itself. | The flow, a slash and the record's id, like `sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. For a flow about the church as a whole, it's the day it started, like `new-look/2026-03-08`, and `-2` for a second one that day |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |
| `part` | Which part of the tool, if it has several. | Small letters, digits and hyphens, like `main-channel` |
| `tool` * | The tool. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `record` | The record it works on. Left out if the tool is there to begin records. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `settings` * | Every setting, already worked out from the step, the provider and the tool. | The tool's settings |
| `data` * | What it works from, by the names in the contract. One with a `*` in it holds a list. | A table: the field, with [fields of its own](#worker-what-to-do-data) |
| `wanted` | If it's being done over because someone wanted something different. | [Fields of its own](#worker-what-to-do-wanted) |
| `answer` | If the tool asked a person to choose: what they chose. | One of the choices |
| `begun_before` | What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with. | [Fields of its own](#worker-what-to-do-begun-before) |
| `made` * | When this was written. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="worker-what-to-do-data"></a>

### Worker: what to do: `data`

One field.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `version` | Which version. | A whole number from 1 |
| `value` | What it says, if it's short. | Whatever that field holds |
| `file` | The path of the file, if it's long or isn't text. | Text, up to 500 characters |

<a id="worker-what-to-do-wanted"></a>

### Worker: what to do: `wanted`

If it's being done over because someone wanted something different.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `words` * | What should be different, in their words. | Text, up to 5,000 characters |
| `version` | The version that they said it about. | A whole number from 1 |
| `file` | That version, if it's a file: its path. | Text, up to 500 characters |

<a id="worker-what-to-do-begun-before"></a>

### Worker: what to do: `begun_before`

What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |
| `more` | Whatever else the tool needs to go on with the same post, like the number of the upload. | A table: a name, and then text, up to 500 characters |

## Worker: status

What a worker is doing right now.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [Is work in the background right, the way the page has it?](open-questions.md#background)

**Where it is:** `work/workers/<code>/status.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/worker-status.schema.json`

```json
{
  "worker": "7c31",
  "run": "sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "step": "video",
  "tool": "churchkit.make-video",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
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
| `run` | Which run it's for. | The flow, a slash and the record's id, like `sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. For a flow about the church as a whole, it's the day it started, like `new-look/2026-03-08`, and `-2` for a second one that day |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |
| `tool` * | The tool. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `record` | The record it works on. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `try` * | Which try this is. [Open](open-questions.md#numbers) | A whole number from 1 to 3 |
| `state` * | Where it stands. | `working`: It's running<br>`waiting`: It looks again and again for something that isn't there yet, because the step has `retry_every`<br>`done`: The result is complete<br>`not-yet`: There's nothing there yet, like a recording that hasn't been uploaded. It ended, and it's looked for again at the next regular check. If the step has `retry_every`, it's `waiting` instead<br>`asks`: It needs a person to choose. The result says what to ask<br>`failed`: It ended with a problem<br>`stopped`: It ended without a result, because the computer restarted or something shut it down |
| `problem` | If it failed: what kind of problem it is. | `provider`: The provider isn't working<br>`refused`: The provider didn't take it<br>`not-clear`: Nobody knows whether it was sent<br>`data`: What it was given can't be used, like a silent recording<br>`computer`: Something is missing on this computer, or its disk is full<br>`churchkit`: ChurchKit itself has a bug<br>`own`: Something the church built has a bug |
| `progress` | How far along it is, in percent. Left out if the tool can't tell. | A whole number from 0 to 100 |
| `doing` | What it's doing, in a few words. | Text, up to 200 characters |
| `looks_again` | If it's `waiting`: when it looks the next time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `begun` | What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with. | [Fields of its own](#worker-status-begun) |
| `started` * | When it started. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `updated` * | When this file last changed. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `ended` | When it ended. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `saved` | When a command took in the result, all of it. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `why` | What went wrong, in a sentence for a person. | Text, up to 1,000 characters |
| `again` | Whether the tool says that trying again could help. | `true` or `false` |

<a id="worker-status-begun"></a>

### Worker: status: `begun`

What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |
| `more` | Whatever else the tool needs to go on with the same post, like the number of the upload. | A table: a name, and then text, up to 500 characters |

## Worker: result

What came out. It's written at the end, just before the status says how it ended.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [Is work in the background right, the way the page has it?](open-questions.md#background)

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
| `choices` | If there's something to choose from, like three pictures. The record has none of them until someone has chosen. Until then, they're kept with the question, in `data/versions/`. | [Fields of its own](#worker-result-choices) |
| `begins` | For a tool that begins records: one line for each. If the step has an `approval` line, they only begin after the yes, and only the ones that were chosen. | A list. [Each line has fields of its own](#worker-result-begins) |
| `returns` | What it hands back that isn't saved with a record. | What the contract has under `returns` |
| `asks` | If it needs a person to choose. | [Fields of its own](#worker-result-asks) |
| `not_found` | Fields it looked for and didn't find. | A list. Each one: the kind of record, a dot and the field, like `sermon.passage` |
| `notes` | What a person should know before they say yes. | A list. [Each line has fields of its own](#worker-result-notes) |

<a id="worker-result-choices"></a>

### Worker: result: `choices`

If there's something to choose from, like three pictures. The record has none of them until someone has chosen. Until then, they're kept with the question, in `data/versions/`.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `field` * | Which field. | The kind of record, a dot and the field, like `sermon.passage` |
| `from` * | The choices. | A list. Each one: whatever that field holds |

<a id="worker-result-begins"></a>

### Worker: result: `begins`

One new record.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `fields` * | Its fields. | A table: the field, like `title`, and then whatever that field holds |
| `id_there` | Its id where it was found, if it has one. That's how the same one never begins twice. | Text, up to 200 characters |

<a id="worker-result-asks"></a>

### Worker: result: `asks`

If it needs a person to choose.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `words` * | What to ask. | Text, up to 2,000 characters |
| `choices` | What there is to choose from. Without it, any answer will do, like a date. | A list. Each one: text, up to 500 characters |

<a id="worker-result-notes"></a>

### Worker: result: `notes`

One note.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `words` * | What a person should know. | Text, up to 2,000 characters |
| `field` | Which field it's about. | The kind of record, a dot and the field, like `sermon.passage` |
| `step` | Which step it came from. | Small letters, digits and hyphens, like `main-channel` |

**What else is checked:**

- Everything in `gives` is in the tool's contract, and fits the schema of its field.

## Agent task: status

Where one agent task stands. The instructions are next to it, in `task.md`.

> **Partly decided.** [This page](agent-tasks.md) says which parts are. Open: [How long does an agent have for a task?](open-questions.md#task-time)

**Where it is:** `work/agent-tasks/<code>/status.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/agent-task.schema.json`

```json
{
  "task": "4f2a",
  "run": "sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "step": "youtube",
  "tool": "main-channel.post-video",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "takes": "use-a-browser",
  "state": "taken",
  "by": "agent",
  "taken": "2026-03-08T22:20:05Z",
  "until": "2026-03-08T23:20:05Z",
  "tries": 0,
  "based_on": {
    "sermon.posts.main-channel.post-video.title": 1,
    "sermon.posts.main-channel.post-video.words": 1,
    "sermon.video": 1
  },
  "sends": true,
  "made": "2026-03-08T22:20:04Z"
}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `task` * | The task's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |  |
| `run` | Which run it's for. Left out when it's for no flow, like checking a provider. | The flow, a slash and the record's id, like `sunday/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6`. For a flow about the church as a whole, it's the day it started, like `new-look/2026-03-08`, and `-2` for a second one that day |  |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |  |
| `tool` | The tool that needs it. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |  |
| `part` | Which part of the tool. | Small letters, digits and hyphens, like `main-channel` |  |
| `record` | The record it's about, if there is one. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |  |
| `takes` * | What it takes to do it. | `think`: Only words<br>`use-files`: Files on this computer, like a picture<br>`use-a-browser`: A website and a browser that's signed in there<br>`use-a-connection`: A connection of the agent's own, like its mailbox. No helper has that |  |
| `agent_only` | Whether only the agent may do it, because it's about what a person said. | `true` or `false` | `false` |
| `state` * | Where it stands. | `open`: Nobody has it yet<br>`taken`: The agent or a helper has it<br>`done`: The answer fit, and it was used<br>`failed`: It couldn't be done, or the answer didn't fit three times<br>`withdrawn`: What it was based on changed, or its time ran out |  |
| `by` | Who has it. | `agent`, or the id of the helper |  |
| `taken` | When it was handed over. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `until` | How long they have. After that, it's withdrawn. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `tries` | How many answers didn't fit. | A whole number from 0 to 3 |  |
| `based_on` | What it was written from. If one of these changes, the task is withdrawn. | A table: the field, and then a whole number from 1 |  |
| `wanted` | If it's being done over because someone wanted something different. | [Fields of its own](#agent-task-status-wanted) |  |
| `sends` * | Whether it sends something out. If so, ChurchKit looks whether it's there before anyone does it again. | `true` or `false` |  |
| `begun_before` | What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with. | [Fields of its own](#agent-task-status-begun-before) |  |
| `instead_of` | The withdrawn task that this one replaces. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |  |
| `made` * | When it was written. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `ended` | When it ended. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `saved` | When a command took in the answer, all of it. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `why` | Why it failed or was withdrawn. | Text, up to 1,000 characters |  |

<a id="agent-task-status-wanted"></a>

### Agent task: status: `wanted`

If it's being done over because someone wanted something different.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `words` * | What should be different, in their words. | Text, up to 5,000 characters |
| `version` | The version that they said it about. | A whole number from 1 |
| `file` | That version, if it's a file: its path. | Text, up to 500 characters |

<a id="agent-task-status-begun-before"></a>

### Agent task: status: `begun_before`

What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |
| `more` | Whatever else the tool needs to go on with the same post, like the number of the upload. | A table: a name, and then text, up to 500 characters |

## Agent task: answer

What the agent or a helper fills in. ChurchKit makes the file with every field empty. A field that stays empty counts as left out.

> **Partly decided.** [This page](agent-tasks.md) says which parts are.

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
| `result` * | Whether it worked. | `done`: It's finished<br>`not-yet`: What the task looks for isn't there yet, like a recording. That isn't a failure<br>`asks`: A person has to choose, like between two files that could both be right<br>`failed`: It couldn't be finished |
| `asks` | If a person has to choose. | [Fields of its own](#agent-task-answer-asks) |
| `begins` | For a tool that finds several, like songs: one line for each, in the same form as [a worker's result](#worker-result). | A list. [Each line has fields of its own](#agent-task-answer-begins) |
| `stopped_by` | If it failed: what stopped it. | `signed-out`: The website wanted someone to sign in<br>`refused`: The website didn't take it<br>`something-else`: Anything else |
| `why` | If it failed: which step you were on, and what you saw. | Text, up to 2,000 characters |
| `not_found` | What the task asked for and you couldn't find. Never guess. | A list. Each one: text, up to 60 characters |
| `noticed` | Anything that looked wrong while you did it, like a different preacher than the one who's named. A person gets to see it. Don't correct it. | Text, up to 2,000 characters |

<a id="agent-task-answer-asks"></a>

### Agent task: answer: `asks`

If a person has to choose.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `words` * | What to ask. | Text, up to 2,000 characters |
| `choices` | What there is to choose from. | A list. Each one: text, up to 500 characters |

<a id="agent-task-answer-begins"></a>

### Agent task: answer: `begins`

One new record.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `fields` * | Its fields. | A table: the field, like `title`, and then whatever that field holds |
| `id_there` | Its id where you found it. | Text, up to 200 characters |

**What else is checked:**

- If it failed, `stopped_by` and `why` are filled in.
- The tool's own fields fit the shape that the contract gives them.
- A file is in the folder `files/` of the task, and the answer has its name.

## What was agreed

A flow, a setting, a person or something in `custom/` as it was when someone who may said yes. It's what counts until there's a new yes.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [What happens to a change that nobody has said yes to?](open-questions.md#changes-waiting)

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
| `thing` * | What it is, like `flow/sunday`, `person/john-carter` or `custom/vimeo`. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `value` * | All of it, as it was. For something in `custom/`, it's a mark, and a copy of its files is in `data/agreed/custom/`. | Whatever that thing holds |
| `by` * | Who said yes. | `person.` and their id, like `person.john-carter` |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `words` | What they said. | Text, up to 5,000 characters |

**What else is checked:**

- If this folder is gone, nothing runs until it's back. Otherwise, anyone could make themselves an admin.

## What should be on the agent's schedule

ChurchKit's own list of every task that the agent should have on its schedule. The agent compares it with what's really there. ChurchKit can't look into an agent's schedule.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [What has to be on the schedule, and what can a church change?](open-questions.md#schedule-list)

**Where it is:** `data/schedule.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/schedule-state.schema.json`

```json
{
  "tasks": {
    "outbox": {
      "kind": "repeats",
      "when": "every 3 hours",
      "runs": "churchkit outbox send --scheduled",
      "skill": "outbox",
      "set_up": "2026-01-14T15:30:00Z",
      "last": "2026-03-15T13:00:12Z"
    },
    "sunday": {
      "kind": "repeats",
      "when": "Sunday 15:00",
      "runs": "churchkit flow start sunday --scheduled",
      "skill": "flows",
      "because": "flow/sunday",
      "set_up": "2026-01-14T15:30:00Z",
      "last": "2026-03-08T21:00:04Z"
    },
    "clip-goes-out": {
      "kind": "once",
      "when": "2026-03-11 12:05",
      "runs": "churchkit outbox send --scheduled",
      "skill": "outbox",
      "because": "clip/b3d90f52-7a1e-4e68-8c04-5d2f6a9b1e77"
    }
  }
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `tasks` * | Every task. | A table: its name, with [fields of its own](#what-should-be-on-the-agents-schedule-tasks) |

<a id="what-should-be-on-the-agents-schedule-tasks"></a>

### What should be on the agent's schedule: `tasks`

One task.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `kind` * | How often it runs. | `repeats`: Again and again<br>`once`: One time |
| `when` * | When it runs, by the church's clock. | For one that repeats, like `every 3 hours` or `Sunday 15:00`. For one time, a day and a time, like `2026-05-01 09:00` |
| `runs` * | The command. | Text, up to 300 characters |
| `skill` * | The skill that it starts the agent with. | Small letters, digits and hyphens, like `main-channel` |
| `because` | What it's there for, if it isn't one that every church has: a flow, a record or an outbox entry. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `set_up` | When the agent last said that it's on its schedule like this. Left out if it's new, or has changed since. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `last` | When it last ran. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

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
      "last_seen": "2026-03-15T13:00:12Z",
      "churchkit": "0.12.0"
    },
    "office": {
      "called": "The office computer",
      "last_seen": "2026-03-10T15:12:44Z",
      "churchkit": "0.12.0"
    }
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
| `churchkit` | The version that's on it. One that's older than the data does nothing but say so. | Text, up to 20 characters |
| `internet` | What kind of connection it has. Some websites turn data centers away. | `home`: A home or an office<br>`data-center`: A data center, like most rented computers |

## This computer

Which computer this is. It's outside the church's folder, so that a copy of that folder doesn't take itself for the original.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [Does only one computer send?](open-questions.md#one-computer)

**Where it is:** `~/.churchkit/computer.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/this-computer.schema.json`

```json
{
  "folders": {"/home/agent/church": "agent"}
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `folders` * | Each church folder on this computer that's in use, and the name this computer has there. A folder that isn't here is only a copy, and never sends anything. | A table: the path of the folder, and then small letters, digits and hyphens, like `main-channel` |

## What this church has taken in

Which form the church's data is in, and what its agent has caught up with.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [How do the churches that use ChurchKit now get to the new design?](open-questions.md#updates)

**Where it is:** `data/churchkit.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/version-state.schema.json`

```json
{
  "form": 4,
  "taken_in": "0.12.0",
  "read_up_to": "2026-03-08T21:00:05Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `form` * | Which form the church's data is in. It's one higher each time the form changes. | A whole number, 1 or more |
| `taken_in` * | The last version of ChurchKit whose changes the agent has dealt with. Until it's the newest, every command says what's still to do. | Text, up to 20 characters |
| `read_up_to` | How far the agent has read what others changed: other people, another computer, the makers of ChurchKit. What's newer is shown the next time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

## A bug that happened

What's kept when ChurchKit itself breaks.

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet.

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

> **Carried over.** This is how it is today, apart from what's named as new. We haven't gone over it for The Design yet. Open: [How are reports sent?](open-questions.md#reports)

**Where it is:** `data/reports/<code>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/report.schema.json`

```json
{
  "report": "7d1e",
  "kind": "problem",
  "title": "Subtitles are one second late when the recording was cut",
  "parts": {
    "ran": "make-subtitles after cut-recording",
    "happened": "Each line is one second late.",
    "expected": "The words and the lines at the same time."
  },
  "state": "posted",
  "link": "https://github.com/solafide-dev/church-kit/issues/1",
  "made": "2026-03-09T14:10:00Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `report` * | Its code. It's in the last line of the post, so that it's never posted twice. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `kind` * | What kind it is. | `bug`: ChurchKit broke. It's written from what was kept<br>`problem`: Something didn't work the way it should. It has `ran` and `happened`<br>`page`: A page says something that isn't so. It has `page` and `happened`<br>`gap`: The agent had to write a skill of its own. It has `wanted`, `missing` and `does`<br>`idea`: Something it can't do. It has `wanted`<br>`built`: Something new that works, for other churches to use. It has `does`, `helps` and its files<br>`comment`: Something about a report that's there already<br>`security`: A weakness. It has `happened`, and it goes to a private place |
| `title` * | One line. | Text, up to 120 characters |
| `parts` * | What it says, in parts. | [Fields of its own](#report-parts) |
| `files` | For something new: its files from `custom/`. Never pictures, fonts or tables. | A list. Each one: text, up to 300 characters |
| `about` | For a comment: the number of the report that's there already. | A whole number, 1 or more |
| `state` * | Where it stands. | `written`: It's ready, and it hasn't been posted<br>`begun`: The agent is posting it<br>`posted`: It's up<br>`dropped`: It won't be posted<br>`removed`: It was up, and it was taken down again |
| `link` | Where it is, once it's posted. | An address that starts with `https://` |
| `made` * | When it was written. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="report-parts"></a>

### Report: `parts`

What it says, in parts.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `ran` | What was run, or being done. | Text, up to 20,000 characters |
| `happened` | What happened. For a page, what's really so. | Text, up to 20,000 characters |
| `expected` | What should have happened. | Text, up to 20,000 characters |
| `around` | How the agent got around it. | Text, up to 20,000 characters |
| `page` | For a page: which one. | Text, up to 20,000 characters |
| `says` | For a page: what it says. | Text, up to 20,000 characters |
| `wanted` | What the church wanted. | Text, up to 20,000 characters |
| `missing` | What ChurchKit doesn't have for it. | Text, up to 20,000 characters |
| `does` | What the new thing does. | Text, up to 20,000 characters |
| `helps` | Who it helps. | Text, up to 20,000 characters |
| `how` | How it's built. | Text, up to 20,000 characters |
| `now` | How it's done now. | Text, up to 20,000 characters |
| `could` | What could be done. For a weakness: what someone could do with it. | Text, up to 20,000 characters |
