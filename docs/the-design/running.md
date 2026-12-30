# Running

A flow says what a church wants. This page is about how it gets done: what a command does, what goes on in the background, how many things happen at one time, and what's left if the computer stops in the middle.

## The command and its workers

ChurchKit doesn't run all the time. It runs when the agent types a command, and it does as much as it can before that command ends.

```mermaid
sequenceDiagram
  participant A as The agent
  participant K as The command
  participant W as In the background
  A->>K: churchkit flow start sunday
  K->>W: Start the subtitles
  K->>A: Your task: design the picture
  Note over A,W: The agent designs the picture while the subtitles are being made
  W-->>W: The subtitles are done
  A->>K: churchkit flow answer 4f2a
  Note over K: Saves the picture and the subtitles
  K->>W: Start the video
  K->>A: Your task: write the words for the posts
  Note over A,W: The agent writes while the video is being made
  A->>K: churchkit flow answer 91c0
  Note over K: Saves the words. No task is left, so it waits
  W-->>W: The video is done
  Note over K: Saves the video and goes on
```

**The command decides.** It works out which steps are ready, starts workers, saves what they made, sends what's in the outbox, reads replies, and hands the agent its next task.

**A worker does one thing.** It's a program that does one part of one tool, saves the result in its own folder, and ends. It doesn't decide what comes next, doesn't change the church's records, and doesn't talk to the agent or to a person.

A command can end while workers are still going. The next command finds them by their folders.

### What a command does each time

`flow continue` and `flow answer` do the same thing. The only difference is that `flow answer` hands in a task first.

```mermaid
flowchart TD
  save["Save the results that are finished"]
  start["Start a worker for each step that's ready"]
  task{"Is a task ready<br>for the agent?"}
  hand(["Hand it over and end"])
  busy{"Is a worker<br>still going?"}
  wait["Wait until one finishes"]
  over(["End: everything is done,<br>or waiting on a person"])

  save --> start
  start --> task
  task -->|yes| hand
  task -->|no| busy
  busy -->|yes| wait
  wait --> save
  busy -->|no| over
```

The agent never waits for a worker while there's something it could be doing.

Some agents can't wait long for a command. [`config/agent.yaml`](church-files.md#the-agent) says how long this one can. When that time is up, the command ends, and says what's still going and when to come back. The workers aren't affected.

### What a command prints

It says what happened, and then what to do now. The agent does what the last line says.

```text
Saved the picture for The Good Shepherd. Asked John Carter about it.
Still going: the video, 62 percent, about 9 more minutes.

NOW  Do agent task 5b07. Start with /home/agent/church/work/agent-tasks/5b07/task.md
```

| The last line | What it means |
| --- | --- |
| `NOW  Do agent task 5b07 …` | There's a task |
| `NOW  Run churchkit flow continue again in about 9 minutes` | Nothing to do until a worker is done |
| `NOW  Nothing. Waiting for a yes from an elder` | Only people can go on. Nobody has to wait here |
| `NOW  Nothing. Everything is finished` | |

A command ends with the number 0 if it did what it was asked, even if something is now waiting. It ends with 1 if something failed or was refused, and with 2 if it was typed wrong.

> **Open:** [Which commands are there, and what does each one print?](open-questions.md#commands)

## The worker's folder

Every worker has a short code and a folder, `work/workers/7c31/`. It looks the same for every tool:

| File | What's in it | Who writes it |
| --- | --- | --- |
| [`step.json`](work-files.md#worker-what-to-do) | What to do: the tool, the record, the settings, and the version of each field it works from | ChurchKit, before the worker starts. It never changes |
| [`status.json`](work-files.md#worker-status) | What the worker is doing right now | The worker |
| `log.txt` | Everything the tool printed, with the time of each line | The worker |
| [`result.json`](work-files.md#worker-result) | What came out, in the form that the contract asks for | The worker, at the end |
| `files/` | The files it made, like a video | The tool |

Keys and passwords are taken out of the log before it's written.

```json as=worker-status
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

| State | What it means | What ChurchKit does |
| --- | --- | --- |
| `working` | The worker is running | Leaves it alone |
| `done` | The result is complete | Checks it against the contract and saves it |
| `not-yet` | There's nothing there yet | The step waits, and it's tried again at the next regular check |
| `failed` | The tool ended with a problem, and says [which kind](tools.md#how-a-tool-can-end) | Tries again if that could help. Otherwise, the step has failed |
| `stopped` | The worker ended without a result, because the computer restarted or something shut it down | Does it over |

**The status is the only thing that counts.** A video file in the folder doesn't mean that the video is finished. It's finished when the status says `done` and the result passes the check. The worker writes `done` last, after everything else is in place.

`churchkit flow status` shows every worker, and the log of any of them. Tools and checks ask ChurchKit the same way and get the same answer. Nothing works it out from something else.

## When a worker doesn't finish

### How ChurchKit knows

A worker that's shut down suddenly can't write that down. So each worker holds a **lock** on its folder for as long as it runs, and so does any program it starts, like the one that makes the video. The computer lets go of the lock when the last of them ends, no matter how it ended.

If the status says `working` and nobody holds the lock, the worker is gone. ChurchKit writes `stopped`. It doesn't have to guess from the time or look through the computer's list of programs.

A worker can also be running and stuck. Each tool says how long it can go without any progress, in `quiet_for`. After that, ChurchKit ends it and counts it as `stopped`.

### Tries

A step gets **three tries**. A worker that stopped, and a problem that the tool says could go away, are tried again: right away the first time, and at the next regular check the second time. After that, the step has failed, and the admin hears why.

A step that failed is tried again when someone says so with `churchkit flow again`, or when what it works from has changed. If it failed because a provider was broken, it's tried again as soon as the provider works.

> **Open:** [How many tries, how long, how often?](open-questions.md#numbers)

### If it was sending something

Making a video twice only wastes time. Posting it twice is a real problem. So if a worker stopped while it was sending, ChurchKit doesn't know whether it went out, and it **looks at the place first**. [The outbox](outbox.md#when-it-isn-t-clear) explains that.

## How many at once

**On a computer with four processors or more, two steps run at the same time. Otherwise, it's one.** A church can change that with `at_once` in its settings.

- A step that needs most of the computer, like transcribing, says so with `heavy`. Only one of those runs at a time, with lighter ones next to it.
- **The agent gets one task at a time.** So does each helper.
- Two steps that work on the same sermon can run at the same time. When one is saved, only the fields that it made are written, so the other one's aren't lost.

**When several things are ready, the newest sermon comes first.** So bringing in 200 old ones doesn't hold up this Sunday's. In a sermon, it's the order of the list. Things in the outbox go oldest first.

> **Open:** [What keeps 200 old sermons from asking an elder 200 questions?](open-questions.md#many-at-once)

## Two commands at the same time

The agent can type a command in a chat while one from its schedule is still running. That's fine:

- **One lock for the church.** A command holds it while it reads, decides and saves. That takes seconds. It lets go of it while it waits for a worker. A second command waits for its turn, and after ten seconds it says why.
- **A step that has a worker, a task or an entry in the outbox never gets a second one.** That's written down before anything begins.
- **Whoever comes second gets what's left.** If the only task is taken, it says so.

A lock only works on one computer. [Only one computer sends](outbox.md#only-one-computer-sends) says what happens with two.

ChurchKit tries at setup whether the disk has locks. Some network folders don't. It doesn't run from one of those.

## If it stops in the middle

Every file is written whole or not at all. ChurchKit writes it next to the old one and then swaps the two.

When a result is saved, several files change. They're written in this order:

1. **the field,** with where it came from,
2. **the line in the log,**
3. **the run,** where the step is now done,
4. **what follows,** like a question to an elder.

If the computer stops in between, the next command finds a result that hasn't been taken in all the way, and does the rest. For each one, it looks first whether it's there already. So nothing is saved twice, and nothing is left out.

Everything else can be worked out again. An agent that wakes up knowing nothing runs `churchkit flow continue` and gets the task it had.

> **Open:** [Is there a file for each run?](open-questions.md#run-file)

## What stays in `work/`

`work/` can always be deleted when nothing is running. What's missing is made again when something needs it. Only a recording that exists nowhere else would be lost, and ChurchKit says so before it removes one.

| What | How long it stays |
| --- | --- |
| A worker's folder | 30 days after its result was saved. If the step failed, until it has been done |
| An agent task's folder | The same |
| A video, and anything else that can be made again | 30 days after the flow is finished |
| A recording | Until someone removes it, unless it's in the folder for finished recordings too |
| Anything that's waiting in the outbox | Until its entry is closed |

> **Open:** [When does ChurchKit clean up?](open-questions.md#work-cleanup)

## Helpers

A helper is run by a worker too, with the same folder, the same states and the same log.

```mermaid
flowchart TD
  worker["The worker starts the helper<br>and gives it the agent task"]
  does["The helper does it<br>and fills in the answer"]
  check{"Is the answer in<br>the right form?"}
  done(["done"])
  failed(["failed: the task goes<br>to the agent"])

  worker --> does
  does --> check
  check -->|yes| done
  check -->|not after three tries| failed
  does -->|it can't, or it takes too long| failed
```

[When a tool needs an AI](agent-tasks.md#who-does-it-the-agent-or-a-helper) says which tasks a helper gets.

## What is always true

1. **A worker does one thing and ends.**
2. **Only the command saves to the church's records** and decides what's next.
3. **Every worker can be looked at the same way,** while it runs and afterward.
4. **Losing a worker loses time, and nothing else.**
