<!-- Made by spec/make.py. Change what it's made from in spec/, and not this page. -->

# What ChurchKit writes while it works

What a flow command answers comes first, because everything that an agent does begins with it. The rest are the files in `data/` and `work/` that ChurchKit writes by itself. Nobody edits them. They're here so that everyone who builds or fixes ChurchKit knows exactly what's in them.

A field with a star has to be there. Where a field is open, it links to the question.

## What a flow command answers

Every command about a flow answers with this, so the agent always has the newest state: where the flow stands, what can be done now, and how. Other commands that leave something to do answer in the same form.

> **Partly decided.** [This page](running.md#what-a-command-answers) says which parts are.

```json
{
  "run": "7c31",
  "flow": "sunday",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "name": "The Good Shepherd, March 8",
  "state": "running",
  "needs_you": [
    {
      "what": "step",
      "step": "summary",
      "instructions": "Write the summary. The transcript is there.",
      "command": ["churchkit", "flow", "do", "7c31", "--step", "summary"]
    }
  ],
  "asked": [
    {
      "message": "5e1c",
      "about": "the Sermon Title Card for The Good Shepherd",
      "person": "person.john-carter",
      "name": "John Carter",
      "by": "gmail",
      "at": "2026-03-08T16:06:31-05:00",
      "answer_comes_to": "you",
      "when_answered": [
        "churchkit",
        "message",
        "answered",
        "5e1c",
        "--meaning",
        "MEANING",
        "--their-words",
        "WORDS",
        "--by",
        "gmail",
        "--address",
        "ADDRESS",
        "--message-id",
        "ID"
      ]
    },
    {
      "message": "5e1d",
      "about": "the Sermon Title Card for The Good Shepherd",
      "person": "person.mark-jones",
      "name": "Mark Jones",
      "by": "gmail",
      "at": "2026-03-08T16:06:40-05:00",
      "answer_comes_to": "you",
      "when_answered": [
        "churchkit",
        "message",
        "answered",
        "5e1d",
        "--meaning",
        "MEANING",
        "--their-words",
        "WORDS",
        "--by",
        "gmail",
        "--address",
        "ADDRESS",
        "--message-id",
        "ID"
      ]
    },
    {
      "message": "5e1e",
      "about": "the Sermon Title Card for The Good Shepherd",
      "person": "person.paul-reed",
      "name": "Paul Reed",
      "by": "gmail",
      "at": "2026-03-08T16:06:49-05:00",
      "answer_comes_to": "you",
      "when_answered": [
        "churchkit",
        "message",
        "answered",
        "5e1e",
        "--meaning",
        "MEANING",
        "--their-words",
        "WORDS",
        "--by",
        "gmail",
        "--address",
        "ADDRESS",
        "--message-id",
        "ID"
      ]
    }
  ],
  "steps": [
    {"name": "details", "who": "person", "state": "done"},
    {"name": "recording", "who": "code", "state": "done"},
    {"name": "level", "who": "code", "state": "done"},
    {"name": "transcript", "who": "code", "state": "done"},
    {
      "name": "subtitles",
      "who": "code",
      "state": "working",
      "expected": "2026-03-08T16:46:00-05:00"
    },
    {"name": "summary", "who": "agent", "state": "ready"},
    {
      "name": "title-card",
      "who": "person",
      "state": "waiting",
      "why": "It needs a yes from an elder"
    },
    {
      "name": "video",
      "who": "code",
      "state": "not-yet",
      "needs": ["sermon.title_card"]
    },
    {
      "name": "posts",
      "who": "agent",
      "state": "not-yet",
      "needs": ["sermon.summary"]
    },
    {
      "name": "youtube",
      "who": "agent",
      "state": "not-yet",
      "needs": [
        "sermon.video",
        "sermon.subtitles",
        "sermon.posts.main-channel.post-video.words"
      ]
    },
    {
      "name": "facebook",
      "who": "agent",
      "state": "not-yet",
      "needs": ["sermon.title_card", "sermon.posts.church-page.post-message.words"]
    },
    {
      "name": "website",
      "who": "code",
      "state": "not-yet",
      "needs": ["sermon.summary"]
    }
  ],
  "wait": ["churchkit", "flow", "wait", "7c31"],
  "come_back": {
    "at": "2026-03-08T17:45:00-05:00",
    "prompt": "You're responsible for ChurchKit's flow sunday for The Good Shepherd, March 8. Its run is 7c31. See what needs you now, and do it. Use the skill churchkit-flows."
  },
  "watch": "/home/agent/church/data/runs/7c31.json"
}
```

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `run` | The id of the run. Every command about it takes this. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |  |
| `flow` | Which flow. | Small letters, digits and hyphens, like `main-channel` |  |
| `tool` | If someone used a tool by itself, and not a flow: which one. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |  |
| `record` | Which record it's about. Left out as long as the flow has none, because its first step still has to bring one. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |  |
| `name` | What to call it when talking to people. Never its id. Left out as long as there's no record. | Text, up to 300 characters |  |
| `state` | Where it stands. | `running`: Something is being done, or could be<br>`waiting`: Everything that's left waits for a person, a day, a file or a provider<br>`finished`: Every step is done or skipped, or what it sends is in the outbox and waits there for a day, a link or a provider. A flow that's on hold isn't finished, and neither is one of which something waits for a person's answer<br>`stopped`: Someone stopped it. If someone who may has the flow go on, it's this run that goes on |  |
| `on_hold` | If it's on hold: nothing of this flow goes out until it's let go, whoever or whatever would send it, and no clip of the sermon that it works on. What doesn't go out is still made. If the flow is stopped, this is taken off. If that's taken back, it's here again. | [Fields of its own](#what-a-flow-command-answers-on-hold) |  |
| `needs_you` * | What needs the agent now: steps to do, messages to send, and sign-ins. The agent decides what it does first. It's empty if there's nothing. | A list. [Each line has fields of its own](#what-a-flow-command-answers-needs-you) |  |
| `task` | The agent task that the command just opened. | [Fields of its own](#what-a-flow-command-answers-task) |  |
| `send` | Messages that the agent has to send now. Each one goes to one person. | A list. [Each line has fields of its own](#what-a-flow-command-answers-send) |  |
| `refused` | Why the command did nothing, and what would help. | Text, up to 2,000 characters |  |
| `asked` | Everyone whose answer is still needed. | A list. [Each line has fields of its own](#what-a-flow-command-answers-asked) |  |
| `steps` | Every step of the flow, in the order of the list. | A list. [Each line has fields of its own](#what-a-flow-command-answers-steps) |  |
| `open` | If the command named no run: everything that isn't over. | A list. [Each line has fields of its own](#what-a-flow-command-answers-open) |  |
| `another_has_it` | Whether another chat of the agent is waiting for this flow at this moment. That one goes on with it, and this one can stop. | `true` or `false` | `false` |
| `nothing_new` | After `flow wait`: its time was up, and there's still nothing for the agent. | `true` or `false` | `false` |
| `wait` | What to run when there's nothing to do now. Left out when it's over and no question is open. | A list of words, like `["churchkit", "flow", "status"]` |  |
| `come_back` | When something could be there next, with the words for a reminder on the agent's own schedule. It's for an agent that can't watch a file. When it really looks again is up to the agent. What a worker does by itself isn't one. | [Fields of its own](#what-a-flow-command-answers-come-back) |  |
| `watch` | A file, or a folder, that changes whenever something about it changes. An agent that can be told about that watches it. One that can't goes by `come_back`. | Text, up to 500 characters |  |

<a id="what-a-flow-command-answers-on-hold"></a>

### What a flow command answers: `on_hold`

If it's on hold: nothing of this flow goes out until it's let go, whoever or whatever would send it, and no clip of the sermon that it works on. What doesn't go out is still made. If the flow is stopped, this is taken off. If that's taken back, it's here again.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `since` * | Since when. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` * | Who put it on hold. What the agent held, it can let go itself. What a person held, only a person lets go: an admin, or someone who may run flows. If a person wants it held that the agent holds already, that person stands here from then on. | `agent`, a person like `person.ada-vale`, or `system` for [the agent's main chat](people.md#the-admins) |
| `why` * | Why, in a sentence for a person. | Text, up to 1,000 characters |

<a id="what-a-flow-command-answers-needs-you"></a>

### What a flow command answers: `needs_you`

One thing to do.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `what` * | What kind of thing it is. | `step`: A step to do, or something else that takes the agent, like a new version<br>`message`: Messages to send, or an answer that came in<br>`sign-in`: A provider where the agent has to sign in again, or get a code |
| `step` | Which step it's for. Left out if it's for none, like checking a provider. If the step works on several records, there's an entry for each one, and its command has `--record`. | Small letters, digits and hyphens, like `main-channel` |
| `instructions` * | What it is, in a sentence or two that make sense by themselves. | Text, up to 1,000 characters |
| `begun` | If it was begun and isn't handed in yet: since when. The command gives the same task again, and any chat of the agent can go on with it. A task that sends something isn't here until its time is up. | An ISO 8601 date and time with its offset, like `2026-03-11T12:00:00-05:00` |
| `command` * | What to run for it. | A list of words, like `["churchkit", "flow", "status"]` |

<a id="what-a-flow-command-answers-task"></a>

### What a flow command answers: `task`

The agent task that the command just opened.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `code` * | Its code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `read` * | The path of its instructions. | Text, up to 500 characters |
| `write` * | The path of the answer to fill in. | Text, up to 500 characters |
| `then` * | What to run when the answer is filled in. | A list of words, like `["churchkit", "flow", "status"]` |
| `until` * | How long there is for it. After that, the step can be done again. | An ISO 8601 date and time with its offset, like `2026-03-11T12:00:00-05:00` |
| `why` | If the same task is handed back: what doesn't fit, or what someone wanted in the meantime. Left out the first time. | Text, up to 5,000 characters |

<a id="what-a-flow-command-answers-send"></a>

### What a flow command answers: `send`

One message.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `message` * | The message's id. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |  |
| `person` * | Who gets it. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |  |
| `name` * | Their name. | Text, up to 200 characters |  |
| `by` * | Which configured provider carries it: the agent's connection to use. | The id of a configured provider, like `main-channel` |  |
| `address` | Where it goes, if that provider needs to know: their address or their name there. It's looked up when the message is handed over. | Text, up to 300 characters |  |
| `subject` | The subject, if it goes to a mailbox. | Text, up to 200 characters |  |
| `text` * | What the message has to say. The agent can put it in its own words, as long as everything to approve is in it. The numbered answers keep their numbers, and what a preacher, a hymn or a person said stays exact. | Text, up to 20,000 characters |  |
| `attach` * | The paths of files that go with it. It's empty if there are none. | A list. Each one: text, up to 500 characters |  |
| `look_first` | Whether someone began to send it before and never said that it's done. Then the agent looks in that connection first. If it's there, nothing is sent, and `then` is run. | `true` or `false` | `false` |
| `then` * | What to run once it's sent. If the agent used its own words, it hands them in with `--words`. | A list of words, like `["churchkit", "flow", "status"]` |  |
| `if_it_fails` * | What to run if it can't be sent. | A list of words, like `["churchkit", "flow", "status"]` |  |
| `when_answered` | What to run with their answer. Left out if nobody has to answer. | A list of words, like `["churchkit", "flow", "status"]` |  |

<a id="what-a-flow-command-answers-asked"></a>

### What a flow command answers: `asked`

One person who was asked.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `message` * | The id of the message that they got. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `about` * | What it's about, in a few words. | Text, up to 300 characters |
| `person` * | Who was asked. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `name` * | Their name. | Text, up to 200 characters |
| `by` * | Which configured provider carried the question. That's the way by which the answer comes, unless they use another one of theirs. | The id of a configured provider, like `main-channel` |
| `at` * | When they were asked the last time. | An ISO 8601 date and time with its offset, like `2026-03-11T12:00:00-05:00` |
| `answer_comes_to` * | Who sees their answer. | `you`: Only the agent, because it lands in the agent's own mailbox or app. So the agent has to look there<br>`churchkit`: ChurchKit reads it by itself. Then it's in `needs_you`, and the agent says what it means |
| `when_answered` * | What to run with their answer. | A list of words, like `["churchkit", "flow", "status"]` |

<a id="what-a-flow-command-answers-steps"></a>

### What a flow command answers: `steps`

One step.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `name` * | Its name. | Small letters, digits and hyphens, like `main-channel` |
| `who` * | Who does it, or the part that it's at. | `code`: ChurchKit does it by itself, in the background<br>`helper`: The same, with a helper<br>`agent`: The agent<br>`person`: Somebody at the church has to answer |
| `state` * | Where it stands. | `not-yet`: Something it needs isn't there<br>`ready`: It can start now<br>`working`: A worker, a helper or the agent has it<br>`waiting`: It's waiting for someone's yes, an answer, or a provider, or for something that isn't there yet<br>`outbox`: What it sends is in the outbox<br>`done`: It's finished, and what it made is saved<br>`skipped`: It won't be done<br>`failed`: It can't be done the way things are |
| `needs` | If it's `not-yet`: what's missing. | A list. Each one: a field like `sermon.title_card`, or a step like `step.songs` |
| `expected` | If it's `working` or `waiting`: when it should be done, or when ChurchKit looks again, if it can tell. | An ISO 8601 date and time with its offset, like `2026-03-11T12:00:00-05:00` |
| `why` | Why it's waiting, skipped or failed, in a sentence for a person. | Text, up to 500 characters |

<a id="what-a-flow-command-answers-open"></a>

### What a flow command answers: `open`

One flow at work.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `run` * | The id of the run. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `flow` * | Which flow. | Small letters, digits and hyphens, like `main-channel` |
| `record` | Which record it works on. Left out as long as there's none. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `name` | What to call it when talking to people. Left out as long as there's no record. | Text, up to 300 characters |
| `state` * | Where it stands. | `running`: Something is being done, or could be<br>`waiting`: Everything that's left waits for a person, a day, a file or a provider |
| `on_hold` | If it's on hold: nothing of this flow goes out until it's let go, whoever or whatever would send it, and no clip of the sermon that it works on. What doesn't go out is still made. If the flow is stopped, this is taken off. If that's taken back, it's here again. | [Fields of its own](#what-a-flow-command-answers-open-on-hold) |
| `why` | What it's waiting for, in a sentence. | Text, up to 500 characters |

<a id="what-a-flow-command-answers-open-on-hold"></a>

#### What a flow command answers: open: `on_hold`

If it's on hold: nothing of this flow goes out until it's let go, whoever or whatever would send it, and no clip of the sermon that it works on. What doesn't go out is still made. If the flow is stopped, this is taken off. If that's taken back, it's here again.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `since` * | Since when. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` * | Who put it on hold. What the agent held, it can let go itself. What a person held, only a person lets go: an admin, or someone who may run flows. If a person wants it held that the agent holds already, that person stands here from then on. | `agent`, a person like `person.ada-vale`, or `system` for [the agent's main chat](people.md#the-admins) |
| `why` * | Why, in a sentence for a person. | Text, up to 1,000 characters |

<a id="what-a-flow-command-answers-come-back"></a>

### What a flow command answers: `come_back`

When something could be there next, with the words for a reminder on the agent's own schedule. It's for an agent that can't watch a file. When it really looks again is up to the agent. What a worker does by itself isn't one.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When something could be there. | An ISO 8601 date and time with its offset, like `2026-03-11T12:00:00-05:00` |
| `prompt` * | The words for the reminder, so that whoever wakes up knows what to do. They name the run. | Text, up to 1,000 characters |

**What else is checked:**

- Every path is written out in full, and every time is by the church's clock.
- It has `task`, `send` or `refused` only when the command that was run opened a task, handed over messages or did nothing. Whatever is still to do is in `needs_you` the next time, too, so nothing is lost if the agent stops.
- It has `wait` and `come_back` as long as the flow isn't over, or a question is open.
- Each `command`, `then`, `if_it_fails` and `when_answered` is one that ChurchKit has.

## Run

One flow at work on one record.

**Where it is:** `data/runs/<run>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/run.schema.json`

```json
{
  "id": "7c31",
  "flow": "sunday",
  "flow_print": "sha256:a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "state": "running",
  "started": {"at": "2026-03-08T20:00:04Z", "by": "schedule.sunday"},
  "changed": "2026-03-08T22:20:05Z",
  "steps": {
    "transcript": {
      "state": "done",
      "since": "2026-03-08T21:44:10Z",
      "tries": 1,
      "made": {"sermon.transcript": 1}
    },
    "title-card": {
      "state": "done",
      "since": "2026-03-08T22:05:12Z",
      "made": {"sermon.title_card": 2}
    },
    "youtube": {
      "state": "outbox",
      "since": "2026-03-08T22:20:05Z",
      "codes": ["c2d8"],
      "why": "YouTube is signed out"
    },
    "website": {"state": "working", "since": "2026-03-08T22:20:05Z", "codes": ["d31e"]}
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
| `id` * | The run's id. It never changes, and every command about this run takes it. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `flow` * | Which flow. | Small letters, digits and hyphens, like `main-channel` |
| `flow_print` * | A mark of the flow as it was when the run last went on. That's how ChurchKit notices that the flow changed. | `sha256:` and 64 characters. ChurchKit works it out |
| `record` | Which record it works on. Left out as long as there's none: the flow was started with `--record new`, and its first step hasn't brought one yet. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `state` * | Where it stands. | `running`: Something is being done, or could be<br>`waiting`: Everything that's left waits for a person, a day, a file or a provider<br>`finished`: Every step is done or skipped, or what it sends is in the outbox and waits there for a day, a link or a provider. A flow that's on hold isn't finished, also if it was before, and neither is one of which something waits for a person's answer. If the flow is started for this record again, this run goes on<br>`stopped`: Someone stopped it. What it made and what hasn't gone out doesn't go out. If [someone who may](flows.md#a-flow-that-was-stopped-stays-stopped) has the flow go on, it's this run that goes on. If it was [stopped before it began](flows.md#stopping-a-flow-before-it-has-begun), it has no steps |
| `on_hold` | If it's on hold: nothing of this flow goes out until it's let go, whoever or whatever would send it, and no clip of the sermon that it works on. What doesn't go out is still made. If the flow is stopped, this is taken off. If that's taken back, it's here again. | [Fields of its own](#run-on-hold) |
| `stopped` | If someone stopped it: when, and who. As long as this is here, [neither the schedule nor the agent has it started again](flows.md#a-flow-that-was-stopped-stays-stopped). If something new comes in, like a recording, whoever stopped it is asked. It's taken off when the flow goes on. | [Fields of its own](#run-stopped) |
| `started` * | How it began. If it was stopped before it began, that's the moment when it was stopped, and who said so. | [Fields of its own](#run-started) |
| `changed` * | When something about it last changed: a step, an answer, or something of it in the outbox. The file is written each time, so whoever watches it knows. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `steps` * | Each step that has begun. A step that isn't here hasn't. Whether it could begin is worked out each time, and never saved. | A table: the step's name, with [fields of its own](#run-steps) |
| `notes` | What tools and the agent noticed. Each one is shown with every question about something that was made from its field. The agent gets them too, and brings up what looks wrong. | A list. [Each line has fields of its own](#run-notes) |
| `finished` | When it was finished. It's taken off if its steps run again, after a correction or because the flow was started again. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="run-on-hold"></a>

### Run: `on_hold`

If it's on hold: nothing of this flow goes out until it's let go, whoever or whatever would send it, and no clip of the sermon that it works on. What doesn't go out is still made. If the flow is stopped, this is taken off. If that's taken back, it's here again.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `since` * | Since when. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` * | Who put it on hold. What the agent held, it can let go itself. What a person held, only a person lets go: an admin, or someone who may run flows. If a person wants it held that the agent holds already, that person stands here from then on. | `agent`, a person like `person.ada-vale`, or `system` for [the agent's main chat](people.md#the-admins) |
| `why` * | Why, in a sentence for a person. | Text, up to 1,000 characters |

<a id="run-stopped"></a>

### Run: `stopped`

If someone stopped it: when, and who. As long as this is here, [neither the schedule nor the agent has it started again](flows.md#a-flow-that-was-stopped-stays-stopped). If something new comes in, like a recording, whoever stopped it is asked. It's taken off when the flow goes on.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` * | Who said so. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |

<a id="run-started"></a>

### Run: `started`

How it began. If it was stopped before it began, that's the moment when it was stopped, and who said so.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` * | The task on the schedule that started it, or the person who asked for it. `system` is the agent's main chat, if nobody said who it was. It's `agent` only if the agent started it for someone who handed in a recording, and `for` says who. | `schedule.` and the task's name, like `schedule.sunday`, a person like `person.ada-vale`, `system`, or `agent` |
| `for` | If the agent started it for someone's recording: who handed it in. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |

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
| `made` | What it made, and which version. | A table: the field, and then a whole number from 1 |
| `looks_again` | If it's waiting for something that isn't there yet: when it looks the next time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `why` | Why it's waiting, skipped or failed, in a sentence for a person. | Text, up to 500 characters |
| `each` | For a step that works on several records, like the clips of a sermon: where each one stands. The step is done when each one is done or skipped. | A table: the record, like `clip/` and its id, with [fields of its own](#run-steps-each) |

<a id="run-steps-each"></a>

#### Run: steps: `each`

One record, with the same fields that a step has.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `state` * | Where it stands. | `working`: A worker, a helper or the agent has it<br>`waiting`: It's waiting for someone's yes, an answer, or a provider, or for something that isn't there yet<br>`outbox`: What it sends is in the outbox, and may be waiting for its day<br>`done`: It's finished, and what it made is saved<br>`skipped`: It won't be done, and `why` says why<br>`failed`: It can't be done the way things are, and `why` says why |
| `since` * | Since when. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `tries` | How often it has been tried. | A whole number, 0 or more |
| `part` | For a tool with several parts: the one it's at. | Small letters, digits and hyphens, like `main-channel` |
| `codes` | The worker, the agent task, the question or the outbox entries that have it now. A message to five people is five entries. | A list. Each one: four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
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

## Question

Something that ChurchKit asked people. An approval is about what one step made on one record. The file stays until everything it's about has gone out, even if the flow is finished before that. So a late answer still counts.

**Where it is:** `data/questions/<code>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/question.schema.json`

```json
{
  "question": "91c0",
  "kind": "approval",
  "run": "7c31",
  "step": "title-card",
  "about": [
    {
      "thing": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
      "field": "title_card",
      "version": 1,
      "print": "sha256:d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2d2",
      "state": "withdrawn"
    }
  ],
  "words": "Is this Sermon Title Card okay? It's for Sunday's sermon, \"The Good Shepherd\".\n\nReply with a number, or in your own words:\n1 - Yes. It's then used for the video and the posts\n2 - No, try again. Tell me what should be different\n3 - No, don't post this sermon",
  "files": ["data/title-cards/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6.jpg"],
  "answers_offered": [
    {"words": "Yes", "means": "yes"},
    {"words": "No, try again", "means": "change"},
    {"words": "No, don't post this sermon", "means": "stop"}
  ],
  "asking": {"who": ["role.elder"]},
  "people": ["person.john-carter", "person.mark-jones", "person.paul-reed"],
  "asked": [
    {
      "message": "5e1c",
      "person": "person.john-carter",
      "by": "gmail",
      "state": "sent",
      "at": "2026-03-08T21:06:31Z",
      "message_id": "18e2f0",
      "why": "first"
    },
    {
      "message": "5e1d",
      "person": "person.mark-jones",
      "by": "gmail",
      "state": "sent",
      "at": "2026-03-08T21:06:40Z",
      "message_id": "18e2f4",
      "why": "first"
    },
    {
      "message": "5e1e",
      "person": "person.paul-reed",
      "by": "gmail",
      "state": "sent",
      "at": "2026-03-08T21:06:49Z",
      "message_id": "18e2f9",
      "why": "first"
    }
  ],
  "answers": [
    {
      "person": "person.john-carter",
      "by": "gmail",
      "at": "2026-03-08T21:52:12Z",
      "words": "Can you use a lighter background?",
      "says": [{"means": "change", "note": "Can you use a lighter background?"}]
    }
  ],
  "state": "withdrawn",
  "made": "2026-03-08T21:06:30Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `question` * | The question's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `kind` * | What kind of question it is. | `approval`: Someone's yes to what a step made<br>`missing`: Something that only a person can give, like a title<br>`help`: A step has waited too long, like for a recording. The answer can give it, say that it's there now, put it off or stop the flow<br>`stuck`: A flow can't go on, because nobody has answered or something doesn't come. The admins hear it once, and say how to go on: fix it, later, or cancel<br>`choose`: Which one it is, like which of two recordings<br>`held`: Something looked off or is too late, like a clip of a sermon that was hidden. The answer sends it, puts it right or leaves it out. After a gap, `about` is the list of everything that's held, apart from clips: each clip has a question of its own, and both are made at the same time<br>`look`: The agent can't tell something, like whether a post is there. It says what it tried and what it doesn't know, and the person picks what to do<br>`confirm`: Whether someone means what they asked for, before it's done. Or whether someone with the permission, and otherwise an admin, allows something that someone else asked for and may not do. Or whether a flow that someone stopped should start again. Nothing is done before the yes<br>`change`: Someone's yes to a flow, a setting or a person that was changed by hand in its file<br>`do`: Something that a person does, like posting a clip on Instagram. The answer says that it's done |
| `run` | Which run is waiting for it. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `step` | Which step is waiting for it. | Small letters, digits and hyphens, like `main-channel` |
| `about` | What it's about: each field that the step made on this record, and each one from a step that its `approval` covers, one line for each. One yes covers all of them, and an answer can also be about one. After a gap, it's the list of everything that's held, apart from clips, and each line lets go what it's about. | A list. [Each line has fields of its own](#question-about) |
| `words` * | What people were asked, as ChurchKit wrote it. If the agent sent it in words of its own, those are with the message. | Text, up to 20,000 characters |
| `notes` | What people should know before they answer. Tools leave these. | A list. Each one: text, up to 500 characters |
| `files` | Files that were sent along, like a picture. | A list. Each one: text, up to 500 characters |
| `answers_offered` | The answers that this message lists, in order: the first one is number 1. So ChurchKit knows what a number meant. Someone can always answer in their own words. | A list. [Each line has fields of its own](#question-answers-offered) |
| `choose_from` | If there's something to choose from: the choices. They're numbered in this order. Pictures are kept in `data/versions/` for as long as this file is there. | A list. Each one: text, up to 20,000 characters |
| `would` | For `confirm`: what the yes would do. It's done exactly like this, or not at all. If someone says what's right instead, this changes, and it's shown again. | [Fields of its own](#question-would) |
| `asked_by` | For `confirm`: the request it came from. It stays the same if someone says "Not quite" and what's right. Whoever asked always hears what came of it. | [Fields of its own](#question-asked-by) |
| `asking` * | Who is asked, and how many yeses it takes. | [Fields of its own](church-files.md#who-is-asked) |
| `people` | Everyone whom the rule named when the question was asked. Whoever an admin said to ask instead is in `asked`, and not here. If the rule or a role changes meanwhile, a yes from whoever can approve now counts, and it still takes as many as the step asks for. A yes that was given stays, also if that person loses the role later. With the rule `all`, it takes everyone here. Someone who gets the role later isn't needed, and neither is someone who doesn't have it anymore. | A list. Each one: `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `asked` * | Every message, one for each person and each way. They're here from the moment that the question is made. | A list. [Each line has fields of its own](#question-asked) |
| `answers` * | What came back. | A list. [Each line has fields of its own](#question-answers) |
| `state` * | Where it stands as a whole. It's `open` as long as one line of `about` is. | `open`: Not enough answers yet<br>`answered`: Every line of `about` is settled<br>`withdrawn`: What it was about changed, and everyone who was asked was told<br>`closed`: Nobody has to answer anymore, because it was given or decided somewhere else |
| `told_admins` | When the admins were told that it's stuck because nobody answered. That's one message. When to bring it up again is up to the agent. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `made` * | When it was first asked. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="question-about"></a>

### Question: `about`

One thing.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `thing` * | A record, a flow, a run, an entry in the outbox, a setting, a person or a provider, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `flow/sunday`. For something that should have started and didn't, it's the task, like `schedule/sunday`. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `day` | For a task on the schedule that didn't start: the day on which it should have. Three missed Sundays are three lines. | A date, like `2026-03-08` |
| `field` | Which field of it, if it's about one. | The field without the kind of record, like `title_card` |
| `version` | Which version people were shown. Left out if there's nothing there yet. | A whole number from 1 |
| `print` | A mark of exactly what people were shown. If it's changed after that, their answer doesn't count for the new one. | `sha256:` and 64 characters. ChurchKit works it out |
| `state` * | Where this one stands. The question is `open` as long as one of them is. | `open`: Not enough answers yet<br>`answered`: It's settled<br>`withdrawn`: What it was about changed, like when a new version is being made<br>`closed`: Nobody has to answer anymore, because it was given, decided or canceled somewhere else |

<a id="question-answers-offered"></a>

### Question: `answers_offered`

One answer.

| Field | What it's for | What you can write | If left out |
| --- | --- | --- | --- |
| `words` * | What it says, like "No, try again". | Text, up to 200 characters |  |
| `means` * | What it counts as. | `yes`: A clear yes<br>`change`: Try again. They want it to be different<br>`no`: A clear no, where nothing was made: a changed setting, something that was asked for, or something that they can't give. Or a plain no to something where another one is picked then, like a clip<br>`found`: They gave what was missing<br>`now`: It's there now, so ChurchKit looks again right away<br>`later`: Not now. Nothing changes, and the agent decides when to bring it up again<br>`stop`: Cancel exactly what the message says. They said so clearly. If it isn't clear, it's `unclear`, and they're asked |  |
| `override` | Whether this answer goes over someone's no, or lets something go without a yes. It's only offered to an admin. | `true` or `false` | `false` |
| `chose` | If this answer picks one of the choices: which one, counted from 1. | A whole number, 1 or more |  |

<a id="question-would"></a>

### Question: `would`

For `confirm`: what the yes would do. It's done exactly like this, or not at all. If someone says what's right instead, this changes, and it's shown again.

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
| `field` * | Which field. | The field without the kind of record, like `reach` |
| `now` | What it says now. Left out if it's empty. | Whatever that field holds |
| `after` | What it would say. Left out if it's taken off. | Whatever that field holds |

<a id="question-asked-by"></a>

### Question: `asked_by`

For `confirm`: the request it came from. It stays the same if someone says "Not quite" and what's right. Whoever asked always hears what came of it.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who asked. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `by` * | Which configured provider it came through. | The id of a configured provider, like `main-channel` |
| `message_id` | The id that their message has there. Left out if it was said in the agent's main chat. | Text, up to 300 characters |

<a id="question-asked"></a>

### Question: `asked`

One message.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `message` * | The id of this message at ChurchKit. Each person's message has one of its own. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `person` * | Who. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `by` * | Which configured provider carries it. That's also the way by which the answer has to come, or another one that's saved for this person. | The id of a configured provider, like `main-channel` |
| `words` | If the agent put it in words of its own: exactly what it sent. Their answer counts for that. | Text, up to 20,000 characters |
| `state` * | Where the message stands. | `to-send`: Nobody has it yet<br>`handed-over`: The agent has it, and hasn't said that it's sent. After 15 minutes, it's handed over again, with `look_first`<br>`sent`: It's sent<br>`failed`: It couldn't be sent, and `failed` says why. The next way has a line of its own |
| `handed_over` | When it was handed over the last time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `at` | When it was sent. Left out until then. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `message_id` | The id that the message has where it was sent, so that a reply can be found. | Text, up to 300 characters |
| `why` | Why they were asked. | `first`: The rule names them, or an admin said to ask them<br>`again`: They said what's right, and this shows it to them<br>`brought-up-again`: The agent brought it up again |
| `failed` | If it couldn't be sent: why. | Text, up to 500 characters |

<a id="question-answers"></a>

### Question: `answers`

One answer.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `brought_by` | If someone else brought their answer: who. It counts. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `by` * | Which configured provider brought it. | The id of a configured provider, like `main-channel` |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `words` * | Exactly what they said. Only a key or a password in it is replaced with `[left out]`. | Text, up to 20,000 characters |
| `says` * | What it counts as, one line for each thing it's about. | A list. [Each line has fields of its own](#question-answers-says) |

<a id="question-answers-says"></a>

#### Question: answers: `says`

One line.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `about` | Which field, if it's only about one. Left out if it's about all of it. | The field without the kind of record, like `posts.youtube.post-video.words` |
| `means` * | What it counts as. | `yes`: A clear yes<br>`change`: Try again. They want it to be different<br>`no`: A clear no, where nothing was made: a changed setting, something that was asked for, or something that they can't give. Or a plain no to something where another one is picked then, like a clip<br>`found`: They gave what was missing<br>`now`: It's there now, so ChurchKit looks again right away<br>`later`: Not now. Nothing changes, and the agent decides when to bring it up again<br>`stop`: Cancel exactly what the message says. They said so clearly. If it isn't clear, it's `unclear`, and they're asked<br>`unclear`: Not an answer yet<br>`overridden`: An admin decided it over someone's no |
| `note` | What should be different, in their words. It's added to `wanted` on the record, and the tool finds it there. | Text, up to 5,000 characters |
| `chose` | Which choices they took, counted from 1. After a long time, which lines of `about`. | A list. Each one: a whole number, 1 or more |

**What else is checked:**

- An answer that comes in a message counts only if it's from an address that's saved for whoever wrote it. It also counts if it's said in the agent's main chat, or if someone else who's known brings it, and then `brought_by` says who.

## Outbox entry

One thing on its way to one configured provider, or one message to one person.

> **Partly decided.** [This page](outbox.md) says which parts are.

**Where it is:** `data/outbox/<code>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/outbox-entry.schema.json`

```json
{
  "entry": "c2d8",
  "tool": "main-channel.post-video",
  "settings": {"visibility": "public", "playlist": "Sermons"},
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "run": "7c31",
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
| `entry` * | The entry's code. If it's a message to someone, that's the message's id, too. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |  |
| `tool` * | The tool that sends it. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |  |
| `settings` | The tool's settings, as they were when it was put in. A later change of the flow doesn't change what's on its way. | The tool's settings |  |
| `about` * | What it's about: a sermon, or anything else that ChurchKit keeps. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |  |
| `run` | Which run it came from, if one did. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |  |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |  |
| `sends` | The fields that go out, and which version of each. | A table: the field, and then a whole number from 1 |  |
| `message` | If it's a message to someone. A question to someone isn't here, but in the question's file. | [Fields of its own](#outbox-entry-message) |  |
| `state` * | Where it stands. | `waiting`: It hasn't been sent: the provider can't be reached, its day isn't there yet, it needs a link that isn't there yet, it's a message about a post that isn't up yet, something in it is being made again or lacks a yes again, the agent hasn't read its words yet, a flow that it belongs to is on hold, it's from before a gap, or someone has been asked about it. `why` says which<br>`sending`: A worker or the agent is doing it now<br>`sent`: The provider said it took it. ChurchKit hasn't seen all of it there yet<br>`there`: ChurchKit found it there, with everything on it<br>`unchecked`: Nobody can tell whether it's there. The provider took it and nobody can look, like with an email, or the sending broke off and a person said to leave it. It's finished<br>`not-sure`: The sending broke off, so it could have gone out or not<br>`failed`: It was refused, or they took it and never showed it<br>`dropped`: It was taken out, because someone said not to send it, or because its flow was stopped or changed. If someone said not to send it, [that's a no, and it stays](approvals.md#where-a-no-is-kept) |  |
| `why` | Why it's waiting, not sure, failed or dropped, or what's wrong with it there. | Text, up to 1,000 characters |  |
| `tries` * | How often it was tried. Waiting for a provider isn't a try. | A whole number, 0 or more |  |
| `added` * | When it was put in. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `last_try` | When it was last tried. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `handed_over` | If the agent sends it: when it was handed over the last time. A message that isn't reported within 15 minutes is handed over again, with `look_first`. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `waits_for` | What it needs and what isn't there yet: links of other posts, or for a message the steps that its own step requires. For a post with the address of the sermon's page, it's `step.website`, or `sermon.page` if its step doesn't require that one. `sermon.page` is there when the page is up. It's sent once all of it is there. A step is there when everything that it sends is. | A list. Each one: a field like `sermon.posts.main-channel.post-video.link`, or a step like `step.website` |  |
| `not_before` | If it has a day to go out: the first moment it may. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |  |
| `approval` | If the step that sends has an `approval` line: the yes that it has. It only comes into the outbox with it. It's for exactly the versions in `sends`. For a file in a folder that someone said not to send, it's that no, with `canceled` and who said it. Nothing on the record names the folder, so it's kept here, and this entry stays as long as the no counts. | [Fields of its own](#outbox-entry-approval) |  |
| `go_ahead` | What a person has settled about it, like "Send it anyway". That check is skipped, and only as long as the entry sends exactly these versions. If one message named several reasons, there's a line for each. What someone settled about a clip is in each of the clip's entries, also in one that's put in later. | A list. [Each line has fields of its own](#outbox-entry-go-ahead) |  |
| `seen_by` | For a post: who is meant to see it. If fewer people can see the one that's there, it isn't finished. | `everyone`: Everyone<br>`people-with-the-link`: Only people who have the link<br>`only-the-church`: Only the church | `everyone` |
| `late` * | What to do if it's late. | `send`: Send it when the provider is back. If its words are about a day that has passed, it's held, and someone is asked<br>`newest`: Send only the newest version of the same thing, like of one bulletin that was corrected. That thing's older versions are closed together with it. Another week's file is another thing, and is never closed by it. On the website, the thing is the page of one sermon<br>`ask`: Hold it as soon as it's late, and ask whether it should still go out. Without a day of its own, it's late if it couldn't go out on the day that it was put in |  |
| `there_already` * | What to do if it's there already. | `once`: Never send it twice<br>`replace`: Put the new one in its place |  |
| `begun` | What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with. | [Fields of its own](#outbox-entry-begun) |  |
| `print` | For a file that was put somewhere: a mark of it. If the one that's there has another mark, someone else changed it, and it's never replaced. | `sha256:` and 64 characters. ChurchKit works it out |  |
| `link` | Its address, once it's up. | An address that starts with `https://` |  |
| `id_there` | The id that the website gave it. | Text, up to 200 characters |  |

<a id="outbox-entry-message"></a>

### Outbox entry: `message`

If it's a message to someone. A question to someone isn't here, but in the question's file.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `to` * | Who gets it. Their address is looked up when it's sent. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `words` * | What it says. If the agent put it in words of its own, exactly what it sent. | Text, up to 20,000 characters |
| `files` | Files that go with it. | A list. Each one: text, up to 500 characters |

<a id="outbox-entry-approval"></a>

### Outbox entry: `approval`

If the step that sends has an `approval` line: the yes that it has. It only comes into the outbox with it. It's for exactly the versions in `sends`. For a file in a folder that someone said not to send, it's that no, with `canceled` and who said it. Nothing on the record names the folder, so it's kept here, and this entry stays as long as the no counts.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `state` * | Where it stands. | `asked`: It needs a yes, and people are being asked<br>`yes`: It has every yes it needs<br>`change`: Someone wants it to be different<br>`canceled`: Someone doesn't want it at all, or doesn't want it sent. Nothing sends it, and nothing picks it up again. Only whoever said it, or an admin, takes that back: with a yes, or with what should be different |
| `by` | Everyone whose yes counts for it. With `canceled`, whoever said no. | A list. Each one: `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `version` * | The version that they were shown. If someone said no before there was one, it's 1. | A whole number from 1 |
| `at` * | When this last changed. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `question` | The question. The log has everyone's words. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |

<a id="outbox-entry-go-ahead"></a>

### Outbox entry: `go_ahead`

One check.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `check` * | Which one. | `hidden`: Someone hid the sermon<br>`sermon-not-ready`: The clip's sermon isn't out yet: it's neither on the website nor posted anywhere that people can see it<br>`sermon-not-to-be-posted`: Someone said not to post the sermon<br>`flow-stopped`: For a clip: its flow was stopped, and an admin wants this one clip to go out<br>`words-changed`: The clip changed after its yes, because a word in it, or the sermon's title, passage or speaker was corrected. Or the transcript says something else there now<br>`too-late`: Its words are about a day that has passed<br>`late`: Its tool says `late: ask`, and it couldn't go out on its day, or on the day that it was put in<br>`no-link`: The post that it links to was canceled, taken down or left without a link, so the link will never come. Or its words had the address of the sermon's page, and that was canceled, or no flow of the church puts sermons on the website<br>`fewer-sermons`: The new website has far fewer sermons<br>`rule`: It breaks a rule of the church's own. `rule` says which<br>`there-already`: Nobody can tell whether it's there, and a person said to post it again. It's used up as soon as the sending begins |
| `rule` | For `rule`: its name. | Small letters, digits and hyphens, like `main-channel` |
| `person` * | Who said so. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `sends` * | The versions that it counts for: `sends` as it was then. | A table: the field, and then a whole number from 1 |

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
- Nobody's address is in it, because that's looked up when it's sent.

## Log line

One thing that happened. A line is never removed, and it's only changed if something in it has to be gone for good.

> **Partly decided.** [This page](log.md) says which parts are.

**Where it is:** `data/log/<year>-<month>.jsonl`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/log-line.schema.json`

```json
{
  "at": "2026-03-08T22:05:12Z",
  "about": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "field": "title_card",
  "version": 2,
  "what": "approved",
  "who": "person.john-carter",
  "by": "gmail",
  "words": "Much better, thanks",
  "handed_in_by": "gmail 18e31c",
  "code": "a3e1",
  "run": "7c31",
  "churchkit": "0.12.0",
  "before": "sha256:c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `about` * | What it's about: a record, a flow, a provider, a setting. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `field` | Which field of it, if it's about one. | The field without the kind of record, like `title_card` or `posts.main-channel.post-video.words` |
| `version` | Which version of the field. | A whole number from 1 |
| `what` * | What happened. | `given`: A person gave a field<br>`made`: A tool or an AI made a field<br>`corrected`: A person or the agent corrected a field<br>`taken-off`: A field was removed<br>`asked`: A question was sent to someone<br>`reminded`: The agent brought something up again<br>`answered`: Someone answered<br>`approved`: A field has every yes it needs<br>`withdrawn`: A question or a task was taken back<br>`closed`: A question doesn't need an answer anymore<br>`queued`: Something was put in the outbox<br>`sent`: It was sent<br>`seen`: ChurchKit saw that it's there<br>`refused`: The provider refused it<br>`held`: It was held in the outbox, because something looked off or it was too late<br>`dropped`: Someone took it out of the outbox<br>`handed-over`: An agent task was handed over<br>`handed-in`: Its answer came in<br>`sent-back`: The answer didn't fit<br>`started`: A flow started<br>`finished`: A flow finished<br>`stopped`: Someone stopped a flow<br>`on-hold`: A flow was put on hold. `words` says why<br>`let-go`: A flow that was on hold goes on, or what was held in the outbox because of a gap. `words` says why<br>`step-failed`: A step can't be done<br>`set-up`: A provider was set up<br>`broke`: A provider stopped working<br>`works-again`: It works again<br>`changed`: A flow, a setting or a person changed<br>`updated`: ChurchKit was updated<br>`emptied`: The words of another line were taken out for good, because of a name that never should have been said, someone in danger, or a key or a password. `line` says which one<br>`requested`: Someone asked the agent for something that takes a yes, or that it didn't do<br>`noted`: Someone added a note |
| `who` * | Who or what did it. | A person like `person.john-carter`, a task on the schedule like `schedule.sunday`, `system` for [the agent's main chat](people.md#the-admins) if nobody said who it was, `agent`, `churchkit`, the id of a helper, `makers` for the people who make ChurchKit, or `hand` if someone changed the file and nobody knows who |
| `to` | For a question or a message: who it went to. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `tool` | The tool that did it, if one did. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `by` | For a question or an answer: which configured provider carried it. | The id of a configured provider, like `main-channel` |
| `words` | Exactly what someone said, or why something happened. A key or a password in it is replaced with `[left out]`. So are the words if something [has to be gone for good](open-questions.md#gone-for-good). Nothing else is. | Text, up to 20,000 characters |
| `handed_in_by` | How ChurchKit knows: like `gmail 18e2f0`, the message that it was in, or `agent task 5b07`. | Text, up to 200 characters |
| `brought_by` | If someone else brought what they said: who. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `code` | The question, message, agent task, worker or outbox entry it belongs to. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | The run it was part of, if there was one. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `churchkit` | The version of ChurchKit that wrote the line. | Text, up to 20 characters |
| `line` | For `emptied`: the mark that the other line had before. That's how ChurchKit knows this one break in the log from any other. | `sha256:` and 64 characters. ChurchKit works it out |
| `before` * | A mark of the line before this one. If someone edits the log by hand, ChurchKit notices. | `sha256:` and 64 characters. ChurchKit works it out |

## How a provider is doing

What ChurchKit knows about one configured provider.

> **Proposed.** This is a first draft that nobody has agreed to yet.

**Where it is:** `data/providers/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/provider-state.schema.json`

```json
{
  "id": "main-channel",
  "state": "works",
  "last_worked": "2026-03-08T22:41:02Z",
  "last_check": "2026-03-08T21:00:05Z",
  "set_up": {
    "at": "2026-01-14T15:30:00Z",
    "by": "person.ada-vale",
    "how": "The church's own Google account. Its codes come by email, to the agent's own mailbox."
  },
  "proofs": {
    "youtube-browser/signed-in": "2026-01-14T15:21:00Z",
    "youtube-browser/test-video": "2026-01-14T15:30:00Z"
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
| `read_up_to` | For a mailbox or a chat: up to when everything in it has been read. The next look goes on from there. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `last_check` | When it was last checked. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `told` | When the admins were told that it's broken. When to bring it up again is up to the agent. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `set_up` | Who set it up, and how. | [Fields of its own](#how-a-provider-is-doing-set-up) |
| `proofs` | What was done to set it up, and when each thing was last seen to be true. | A table: the provider and the thing, like `youtube-browser/test-video`. A new way under the same id needs new ones, and then an exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `keys_end` | When a key ends, if it does. Two weeks before, the admins [hear it](lists.md#key-ends). [Open](open-questions.md#keys) | A table: the key, like `token`, and then a date, like `2026-03-08` |

<a id="how-a-provider-is-doing-set-up"></a>

### How a provider is doing: `set_up`

Who set it up, and how.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `by` | Who said yes to it. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `how` | What this church did that the provider's own steps don't say: which account, which choices. Never a password or a key. | Text, up to 5,000 characters |

## Worker: what to do

What a worker is told before it starts. It never changes afterward.

**Where it is:** `work/workers/<code>/step.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/worker-step.schema.json`

```json
{
  "worker": "b813",
  "run": "7c31",
  "step": "video",
  "tool": "churchkit.make-video",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "settings": {"width": 1920, "height": 1080, "rate": 30},
  "data": {
    "sermon.recording": {
      "version": 1,
      "value": {"kind": "audio", "duration": 2412.5},
      "file": "work/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/recording.mp3"
    },
    "sermon.leveled": {
      "version": 1,
      "file": "work/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/leveled.mp3"
    },
    "sermon.title_card": {
      "version": 2,
      "file": "data/title-cards/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6.jpg"
    }
  },
  "made": "2026-03-08T22:05:14Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `worker` * | The worker's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | Which run it's for. Left out when someone uses a tool by itself. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |
| `part` | Which part of the tool, if it has several. | Small letters, digits and hyphens, like `main-channel` |
| `tool` * | The tool. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `record` | The record it works on. Left out if the tool is there to begin records. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `settings` * | Every setting, already worked out from the step, the provider and the tool. | The tool's settings |
| `data` * | What it works from, by the names in the contract. One with a `*` in it holds a list. | A table: the field, with [fields of its own](#worker-what-to-do-data) |
| `wanted` | What people wanted different since the last version that had its yes, the oldest first. When a new version has its yes, this is empty again, and the log keeps it. | A list. [Each line has fields of its own](#worker-what-to-do-wanted) |
| `before` | If there was a version before: the newest one. The next one goes on from it and isn't begun anew. | [Fields of its own](#worker-what-to-do-before) |
| `handed_on` | For a tool with several parts: what the part before it handed on, by the names in its `returns`. | What the part before has under `returns` |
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

What one person wanted.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `words` * | What they said, word for word. If they only picked an answer, it's the words of that answer. | Text, up to 5,000 characters |
| `version` * | The version that they were looking at. | A whole number from 1 |

<a id="worker-what-to-do-before"></a>

### Worker: what to do: `before`

If there was a version before: the newest one. The next one goes on from it and isn't begun anew.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `version` * | Which version it is. | A whole number from 1 |
| `file` * | The path of that version. | Text, up to 500 characters |
| `source_files` | What it was drawn from, like the design of a picture and the art in it. That's what gets changed. | A list. Each one: text, up to 500 characters |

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

**Where it is:** `work/workers/<code>/status.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/worker-status.schema.json`

```json
{
  "worker": "b813",
  "run": "7c31",
  "step": "video",
  "tool": "churchkit.make-video",
  "record": "sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6",
  "try": 1,
  "state": "working",
  "progress": 62,
  "doing": "Minute 24 of 39",
  "started": "2026-03-08T22:05:14Z",
  "updated": "2026-03-08T22:12:43Z"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `worker` * | The worker's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | Which run it's for. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |
| `tool` * | The tool. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `record` | The record it works on. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `try` * | Which try this is. | A whole number, 1 or more |
| `state` * | Where it stands. | `working`: It's running<br>`waiting`: It looks again and again for something that isn't there yet, because the step has `retry_every`<br>`done`: The result is complete<br>`not-yet`: There's nothing there yet, like a recording that hasn't been uploaded. It ended, and it's looked for again when the agent comes back to the flow. If the step has `retry_every`, it's `waiting` instead<br>`asks`: It needs a person to choose. The result says what to ask<br>`failed`: It ended with a problem<br>`stopped`: It ended without a result, because the computer restarted or something shut it down. It's started again once by itself. After a second time in the same step, the agent decides |
| `problem` | If it failed: what kind of problem it is. | `provider`: The provider isn't working<br>`refused`: The provider didn't take it<br>`not-clear`: Nobody knows whether it was sent<br>`data`: What it was given can't be used, like a silent recording<br>`unusable`: What the agent made can't be used, like a design whose words don't fit. The part before is done again, with `why`<br>`computer`: Something is missing on this computer, or its disk is full<br>`churchkit`: ChurchKit itself has a bug<br>`own`: Something the church built has a bug |
| `progress` | How far along it is, in percent. Left out if the tool can't tell. | A whole number from 0 to 100 |
| `doing` | What it's doing, in a few words. | Text, up to 200 characters |
| `looks_again` | If it's `waiting`: when it looks the next time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `begun` | What the website said when the sending began. It's saved before the last step, so that a post that broke off can be asked about and gone on with. | [Fields of its own](#worker-status-begun) |
| `started` * | When it started. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `updated` * | When this file last changed. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `ended` | When it ended. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `saved` | When the result was saved, all of it. The worker does that itself at its end. If it was gone before that, the next command does it. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `why` | What went wrong, in a sentence for a person. | Text, up to 1,000 characters |
| `again` | Whether the tool says that trying again could help. The agent sees it, and decides. | `true` or `false` |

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

**Where it is:** `work/workers/<code>/result.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/worker-result.schema.json`

```json
{
  "worker": "b813",
  "gives": {"sermon.video": {"file": "video.mp4"}}
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `worker` * | The worker's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `gives` | What it made. | A table: the field, and then whatever that field holds |
| `choices` | If there's something to choose from, like three pictures. The record has none of them until someone has chosen. Until then, they're kept with the question, in `data/versions/`. | [Fields of its own](#worker-result-choices) |
| `begins` | For a tool that begins records: one line for each. If the step has an `approval` line, each one is asked about by itself, and no step works on it before its yes. | A list. [Each line has fields of its own](#worker-result-begins) |
| `returns` | What it hands back that isn't saved with a record. | What the contract has under `returns` |
| `asks` | If it needs a person to choose. | [Fields of its own](#worker-result-asks) |
| `not_found` | Fields it looked for and didn't find. | A list. Each one: the kind of record, a dot and the field, like `sermon.passage` |
| `notes` | What the tool noticed, for a person to know before they say yes. The agent gets it too, and brings up what looks wrong. | A list. [Each line has fields of its own](#worker-result-notes) |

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

> **Partly decided.** [This page](agent-tasks.md) says which parts are.

**Where it is:** `work/agent-tasks/<code>/status.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/agent-task.schema.json`

```json
{
  "task": "4f2a",
  "run": "7c31",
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

| Field | What it's for | What you can write |
| --- | --- | --- |
| `task` * | The task's code. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `run` | Which run it's for. The instructions say which flow that is, what's done, and what's waiting. Left out when it's for no flow, like checking a provider. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `step` | Which step. | Small letters, digits and hyphens, like `main-channel` |
| `tool` | The tool that needs it. | The id of a configured provider, a dot and one of its tools, like `whisper.transcribe` |
| `part` | Which part of the tool. | Small letters, digits and hyphens, like `main-channel` |
| `record` | The record it's about, if there is one. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` |
| `takes` * | What it takes to do it. | `think`: Only words<br>`use-files`: Files on this computer, like a picture<br>`use-a-browser`: A website and a browser that's signed in there<br>`use-a-connection`: A connection of the agent's own, like its mailbox. Whoever has that connection can do it |
| `state` * | Where it stands. | `open`: It's written for a helper, and none has it yet<br>`taken`: The agent or a helper has it. If it sends nothing, any chat of the agent can go on with it<br>`done`: The answer fit, and it was used<br>`failed`: It couldn't be done, or three answers didn't fit. If a helper had it, the agent gets it. If the agent had it, the step has failed, and the admins hear why<br>`withdrawn`: What it was based on changed, or its time ran out. If only its time ran out, an answer still counts if nobody has done the task meanwhile |
| `by` | Who has it. | `agent`, or the id of the helper |
| `taken` | When it was handed over. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `until` | How long they have. After that, it's withdrawn, and the step can be done again. An answer that comes later still counts if nobody has done it meanwhile. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `tries` | How many answers didn't fit, or couldn't be used by the next part. Each time, the agent or the helper gets the task back with what's wrong. After the third, the task has failed. | A whole number, 0 or more |
| `based_on` | What it was written from. If one of these changes, the task is withdrawn. | A table: the field, and then a whole number from 1 |
| `wanted` | What people wanted different since the last version that had its yes, the oldest first. When a new version has its yes, this is empty again, and the log keeps it. | A list. [Each line has fields of its own](#agent-task-status-wanted) |
| `told` | How many of the lines in `wanted` the agent has been given. If there are more when it hands in its answer, it gets the task back once with the rest. | A whole number, 0 or more |
| `before` | If there was a version before: the newest one. The next one goes on from it and isn't begun anew. | [Fields of its own](#agent-task-status-before) |
| `sends` * | Whether it sends something out. If so, ChurchKit looks whether it's there before anyone does it again. | `true` or `false` |
| `instead_of` | The withdrawn task that this one replaces. | Four of the characters `0` to `9` and `a` to `f`, like `4f2a` |
| `made` * | When it was written. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `ended` | When it ended. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `saved` | When a command took in the answer, all of it. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `why` | Why it failed or was withdrawn. | Text, up to 1,000 characters |

<a id="agent-task-status-wanted"></a>

### Agent task: status: `wanted`

What one person wanted.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `person` * | Who. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `words` * | What they said, word for word. If they only picked an answer, it's the words of that answer. | Text, up to 5,000 characters |
| `version` * | The version that they were looking at. | A whole number from 1 |

<a id="agent-task-status-before"></a>

### Agent task: status: `before`

If there was a version before: the newest one. The next one goes on from it and isn't begun anew.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `version` * | Which version it is. | A whole number from 1 |
| `file` * | The path of that version. | Text, up to 500 characters |
| `source_files` | What it was drawn from, like the design of a picture and the art in it. That's what gets changed. | A list. Each one: text, up to 500 characters |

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
| `result` * | How it came out. If it couldn't be done, the agent doesn't fill this in. It runs `churchkit task failed`. | `done`: It's finished<br>`not-yet`: What the task looks for isn't there yet, like a recording. That isn't a failure<br>`asks`: A person has to choose, like between two files that could both be right |
| `asks` | If a person has to choose. | [Fields of its own](#agent-task-answer-asks) |
| `begins` | For a tool that finds several, like songs: one line for each, in the same form as [a worker's result](#worker-result). | A list. [Each line has fields of its own](#agent-task-answer-begins) |
| `not_found` | What the task asked for and you couldn't find. Never guess. | A list. Each one: text, up to 60 characters |
| `noticed` | Anything that looked wrong while you did it, like a different preacher than the one who's named. A person gets to see it. Don't correct it by yourself. If it's serious, the agent puts the flow on hold with `churchkit flow hold`. | Text, up to 2,000 characters |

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

- The tool's own fields fit the shape that the contract gives them.
- A file is in the folder `files/` of the task, and the answer has its name.

## What was agreed

A flow, a setting, a person, the church's look, a skill of the church's own, a rule of its own, or a provider of its own that sends something, as it was when someone who may said yes. It's what counts until there's a new yes.

> **Proposed.** This is a first draft that nobody has agreed to yet. Open: [What happens to a change that nobody has said yes to?](open-questions.md#changes-waiting)

**Where it is:** `data/agreed/<kind>/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/agreed.schema.json`

```json
{
  "thing": "flow/sunday",
  "value": {
    "title": "Sunday's sermon",
    "works_on": "sermon",
    "steps": [
      {"name": "recording", "tool": "folder.ingest-recording"},
      {"name": "transcript", "tool": "whisper.transcribe"}
    ]
  },
  "by": "person.ada-vale",
  "at": "2026-01-14T15:30:00Z",
  "words": "Yes, that's how we do it"
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `thing` * | What it is, like `flow/sunday`, `person/john-carter`, `look/church` or `custom/vimeo`. | Its kind, a slash and its id, like `sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6` or `provider/main-channel` |
| `value` * | All of it, as it was. For a skill, a rule or a provider, it's a mark, and a copy of its files is in `data/agreed/custom/`. For the church's look, the copy is in `data/agreed/look/`. | Whatever that thing holds |
| `by` * | Who said yes. | `person.` and their id, like `person.john-carter`, or `system` for [the agent's main chat](people.md#the-admins) |
| `at` * | When. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `words` | What they said. | Text, up to 5,000 characters |

**What else is checked:**

- If this folder is gone, nothing runs until it's back, or until an admin in the agent's main chat has said yes again to what's there. Otherwise, anyone could make themselves an admin.

## What's known about the schedule

What ChurchKit knows about each task in `config/schedule.yaml`. It can't look into an agent's schedule.

**Where it is:** `data/schedule.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/schedule-state.schema.json`

```json
{
  "tasks": {
    "what-is-open": {"set_up": "2026-01-14T15:30:00Z", "last": "2026-03-08T17:00:06Z"},
    "sunday": {"set_up": "2026-01-14T15:30:00Z", "last": "2026-03-08T20:00:02Z"},
    "retreat-reminder": {"date": "2026-05-29"}
  }
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `tasks` * | Each task. | A table: its name, with [fields of its own](#whats-known-about-the-schedule-tasks) |
| `gap` | If a flow on the schedule should have started and didn't. Everything that was in the outbox before `seen` is held for as long as this is here, and so is what a run that was open before then would send or ask. Each thing is let go by the answer about it. This is taken off when nothing from before is left that's held, or when the agent lets the gap go with a reason. If there's another gap before that, this one goes on: `seen` moves to the new one, and what didn't start is added to `missed`. What someone has let go already stays let go. | [Fields of its own](#whats-known-about-the-schedule-gap) |

<a id="whats-known-about-the-schedule-tasks"></a>

### What's known about the schedule: `tasks`

One task.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `set_up` | When the agent last said that it's on its schedule as it's written. It's taken off when the task changes, and from every task when [another agent](agent.md#changing-agents) works here. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `date` | For a task with `about`: the date of that record when the time of the task was last set. If the record has another one now, it's in `needs_you`. | A date, like `2026-03-08` |
| `last` | When it last started. The agent says so with `churchkit schedule started`. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

<a id="whats-known-about-the-schedule-gap"></a>

### What's known about the schedule: `gap`

If a flow on the schedule should have started and didn't. Everything that was in the outbox before `seen` is held for as long as this is here, and so is what a run that was open before then would send or ask. Each thing is let go by the answer about it. This is taken off when nothing from before is left that's held, or when the agent lets the gap go with a reason. If there's another gap before that, this one goes on: `seen` moves to the new one, and what didn't start is added to `missed`. What someone has let go already stays let go.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `seen` * | When ChurchKit noticed it, with a command or in a worker. If there was more than one gap, it's the last one. What's put in the outbox after that isn't held, unless it's from a run that was open before then, and that nobody has started again or said to go on with. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |
| `missed` * | Each time that one of the church's own tasks should have started and hadn't by the end of that day. `what-is-open` is never here: one missed look is no gap. | A list. [Each line has fields of its own](#whats-known-about-the-schedule-gap-missed) |

<a id="whats-known-about-the-schedule-gap-missed"></a>

#### What's known about the schedule: gap: `missed`

One time.

| Field | What it's for | What you can write |
| --- | --- | --- |
| `task` * | Which task. | Small letters, digits and hyphens, like `main-channel` |
| `day` * | On which day. | A date, like `2026-03-08` |

## This computer

Which church folder on this computer is the one in use. It's outside that folder, so that a copy of it doesn't take itself for the original.

**Where it is:** `~/.churchkit/computer.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/this-computer.schema.json`

```json
{
  "folders": ["/home/agent/church"]
}
```

| Field | What it's for | What you can write |
| --- | --- | --- |
| `folders` * | The path of each church folder that's in use here. A folder that isn't on the list is only a copy, and never sends anything. | A list. Each one: text, up to 500 characters |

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
| `read_up_to` | How far the agent has read what others changed: people, or the makers of ChurchKit. What's newer is shown the next time. | An exact time that ends in `Z`, like `2026-03-08T18:05:12Z` |

## A bug that happened

What's kept when ChurchKit itself breaks.

> **Carried over.** This comes from how it is today, and what a decision has changed is in it already. We haven't gone over the rest for The Design yet.

**Where it is:** `work/faults/<id>.json`. **Who writes it:** ChurchKit. **Its schema:** `spec/schemas/fault.schema.json`

```json
{
  "id": "0-12-0-keyerror-3f9a",
  "churchkit": "0.12.0",
  "ran": "task finished",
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

> **Carried over.** This comes from how it is today, and what a decision has changed is in it already. We haven't gone over the rest for The Design yet. Open: [How are reports sent?](open-questions.md#reports)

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
| `kind` * | What kind it is. | `bug`: ChurchKit broke. It's written from what was kept<br>`problem`: Something didn't work the way it should. It has `ran` and `happened`<br>`page`: A page says something that isn't so. It has `page` and `happened`<br>`gap`: The agent had to write a skill of its own. It has `wanted`, `missing` and `does`<br>`idea`: Something it can't do. It has `wanted`<br>`built`: Something new that works, for other churches to use. It has `does`, `helps` and its files<br>`security`: A weakness. It has `happened`, and it goes to a private place |
| `title` * | One line. | Text, up to 120 characters |
| `parts` * | What it says, in parts. | [Fields of its own](#report-parts) |
| `files` | For something new: its files from `custom/`. Never pictures, fonts or tables. | A list. Each one: text, up to 300 characters |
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
