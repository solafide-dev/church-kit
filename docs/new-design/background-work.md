# Background work

Some steps take a second, and some take an hour. ChurchKit does its own steps in the background, so the agent can write a summary while a video is
being made. This page explains how that works, and how ChurchKit always knows what each step is doing.

## One worker, one step

ChurchKit starts a **worker** for every step that code can do. A worker is a program that does one step, saves the result in its own folder, and ends. If a tool has several parts, each part that's code gets a worker of its own.

A worker never does more than that:

- It doesn't decide what comes next.
- It doesn't change the church's records.
- It doesn't talk to the agent or to a person.

Those belong to the command the agent runs: `churchkit flow start`, `churchkit flow continue` or `churchkit flow answer`. The command starts the workers, picks up what they made, and
hands the agent its next task. It can end while workers are still going. The next command finds them by their folders.

Here is part of a Sunday:

```mermaid
sequenceDiagram
  participant A as The agent
  participant K as The command
  participant W as In the background
  A->>K: churchkit flow start
  K->>W: Start the subtitles
  K->>A: Your task: make the picture
  Note over A,W: The agent makes the picture while the subtitles are being made
  W-->>W: The subtitles are done
  A->>K: churchkit flow answer
  Note over K: Saves the picture and the subtitles
  K->>W: Start the video
  K->>A: Your task: write the YouTube text
  Note over A,W: The agent writes while the video is being made
  A->>K: churchkit flow answer
  Note over K: Saves the text. No task is left, so it waits
  W-->>W: The video is done
  Note over K: Saves the video and goes on
```

## What the command does each time

`flow continue` and `flow answer` do the same thing. The only difference is that `flow answer` hands in a task first.

```mermaid
flowchart TD
  save["Save the results that are finished"]
  start["Start a worker for each step that's ready"]
  task{"Is a task ready<br>for the agent?"}
  hand(["Hand it over and end"])
  busy{"Is a worker<br>still going?"}
  wait["Wait until one finishes"]
  over(["End: the flow is done,<br>or waiting on a person"])

  save --> start
  start --> task
  task -->|yes| hand
  task -->|no| busy
  busy -->|yes| wait
  wait --> save
  busy -->|no| over
```

The agent never waits for a worker while there's something it could be doing.

Some agents can't wait long for a command. ChurchKit knows how long this church's agent can wait. When that time is up, the command ends and
says what is still going and when to run `churchkit flow continue` again. The workers aren't affected.

If two commands run at the same time, such as one from a chat and one from a schedule, they take turns saving results and starting workers. A step that has a worker
never gets a second one.

## The worker's folder

Every worker has a short code and a folder, `work/workers/7c31/`. The folder looks the same for every tool:

| File | What's in it | Who writes it |
| --- | --- | --- |
| `step.json` | What to do: the step, the sermon, the settings, and the version of each piece it works from | ChurchKit, before the worker starts. It never changes |
| `status.json` | What the worker is doing right now | The worker |
| `log.txt` | Everything the tool printed, with the time of each line | The worker |
| `result.json` | What came out, in the form the tool contract asks for | The worker, at the end |
| `files/` | The files it made, like a video | The tool |

`work/` stays on the computer and is never saved to the church's repository. Keys and passwords are taken out of the log before it's written.

ChurchKit removes the folder 30 days after the result is saved. If the step failed, the folder stays until the step has been done.

## The status

```json
{
  "worker": "7c31",
  "step": "make-video",
  "for": "sermon/2026-03-08-the-good-shepherd",
  "try": 1,
  "state": "working",
  "progress": 62,
  "doing": "Minute 24 of 39",
  "started": "2026-03-08T13:02:11Z",
  "updated": "2026-03-08T13:09:40Z",
  "ended": null,
  "why": null
}
```

There are four states:

```mermaid
flowchart LR
  working["working"]
  done["done"]
  failed["failed"]
  stopped["stopped"]

  working -->|the result is ready| done
  working -->|the tool said it can't| failed
  working -->|the worker is gone| stopped
```

| State | What it means | What ChurchKit does |
| --- | --- | --- |
| `working` | The worker is running | Leaves it alone |
| `done` | The result is complete | Checks it against the tool contract and saves it with the church's records |
| `failed` | The tool ended with a problem, and `why` says what it was | Tries again if the tool says that could help. Otherwise, it tells the admin |
| `stopped` | The worker ended without a result, because the computer restarted or something shut it down | Does the step over |

A step gets three tries. After that it has failed, and the admin hears why. Only the steps that depend on it wait.

**The status is the only thing that counts.** A video file in the folder doesn't mean the video is finished. It's finished when the status says `done` and the result passes
the check. The worker writes `done` last, after everything else is in place.

### How ChurchKit knows a worker is gone

A worker that's shut down suddenly can't write that down. So each worker holds a lock on its folder for as long as it runs, and so does any program it
starts, like the one that makes the video. The computer lets go of the lock when the last of them ends, no matter how it ended.

If the status says `working` and nobody holds the lock, the worker is gone. ChurchKit writes `stopped`. It doesn't have to guess from the time or look
through the computer's list of programs.

A worker can also be running and stuck. Each tool says how long it may go without any progress. After that, ChurchKit ends it and counts it as `stopped`.

### Looking at it

`churchkit flow status` shows every step that's running, and it can show the log of any worker:

```text
7c31  Make the video       The Good Shepherd   working   62%  Minute 24 of 39
81fe  Make the subtitles   The Good Shepherd   done      took 4 minutes
```

The agent uses it when someone asks how far along things are. Tools and checks ask ChurchKit the same way and get the same answer. Nothing reads the
files on its own or works it out from something else.

## Steps that send something

Making a video twice only wastes time. Posting it twice is a real problem. So a step that sends something out has one more rule: if its worker stopped, ChurchKit doesn't
know whether it was sent, so it **looks at the place first**. [The outbox](the-outbox.md) keeps track of that.

- It's there: the step is done.
- It isn't there: it's sent again.
- ChurchKit can't tell: it doesn't send, and it tells the admin.

## How many at once

It depends on the computer. ChurchKit looks at what it has to work with and picks a number, and the church can change it. A tool says when its work is heavy,
like transcribing. Only one heavy step runs at a time, with lighter ones next to it.

## Helpers

A helper is an AI that ChurchKit starts for one agent task. It's run by a worker too, with the same folder, the same states, and the same log.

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

There are three kinds:

| Helper | How the worker starts it |
| --- | --- |
| A model's API | Sends the task and gets the answer back |
| An AI on the command line | Runs it in the task's folder |
| A second worker of the church's own agent, like a Muse hook or a GrokBot routine | Wakes it with the task's code, then waits for its answer |

What a hook or a routine should do is written in its own saved instructions when it's set up. The message that wakes it only says which task it is.

## What a tool has to do

Very little, because ChurchKit starts, watches and ends the worker. A tool:

1. **Reads what it's given,** and nothing else.
2. **Reports progress,** with a number or a short sentence, if it takes more than a few seconds.
3. **Puts its files in the folder it's given.**
4. **Hands back a result, or says what went wrong** and whether trying again could help.

It never starts background work of its own, and it never writes the status. That's the same for ChurchKit's tools and for a church's own.

## What is always true

1. **A worker does one step and ends.**
2. **Only the command saves to the church's records** and decides what's next.
3. **Every worker can be looked at the same way,** while it runs and afterward.
4. **Losing a worker loses time, and nothing else.**
