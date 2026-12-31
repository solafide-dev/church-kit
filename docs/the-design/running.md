# Running

A flow says what a church wants. This page is about how it gets done: what a command does, what goes on in the background, how many things happen at one time, and what's left if the computer stops in the middle.

**Decided on this page:**

- Steps that are code run in the background, while the agent has its task.
- Every worker works in the same standard way. It logs its output to disk, and it has a status in one form.
- Tools ask for that status. Nothing is concluded from a file that just happens to be there.
- Nothing in the background decides what comes next, and nothing watches over it all day. Only the command that the agent runs decides and saves.
- If a helper can do a task, the work goes on. If not, the command stops, and the agent does it.
- Big files are deleted seven days after everything from a sermon has been posted, and earlier if the disk gets full. If ChurchKit may have the only copy, it asks first.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

> **Open:** [Is work in the background right, the way the page has it?](open-questions.md#background)

## The command and its workers

ChurchKit doesn't run all the time. It runs when the agent types a command, and it does as much as it can before that command ends.

```mermaid
sequenceDiagram
  participant A as The agent
  participant K as The command
  participant W as In the background
  A->>K: churchkit flow start sunday
  K->>W: Start the transcript
  K->>A: Your task: design the picture
  Note over A,W: The agent designs the picture while the sermon is being transcribed
  W-->>W: The transcript is done
  A->>K: churchkit flow answer 4f2a
  Note over K: Saves the picture and the transcript, and asks an elder about the picture
  K->>W: Start the subtitles
  K->>A: Your task: write the summary
  Note over A,W: The agent writes while the subtitles are being made
  A->>K: churchkit flow answer 91c0
  Note over K: Saves the summary, and asks an elder about it. No task is left, so it waits
  W-->>W: The subtitles are done
  Note over K: Saves the subtitles and goes on
```

**The command decides.** It works out which steps are ready, starts workers, saves what they made, sends what's in the outbox, reads replies, and hands the agent its next task.

**A worker does one thing.** It's a program that does one part of one tool, saves the result in its own folder, and ends. It doesn't decide what comes next, doesn't change the church's records, and doesn't talk to the agent or to a person.

A command can end while workers are still going. The next command finds them by their folders.

### What a command does each time

`flow continue` and `flow answer` do nearly the same thing. There are three differences: `flow answer` hands in a task first. `flow continue` begins by bringing in what others saved, and says what's new. And it ends by saving what couldn't be saved before, looking for a new version once a day, and cleaning up. `question answer` and `question check` go on the same way after an answer has come in, so nobody waits three hours for the picture that they just asked for.

```mermaid
flowchart TD
  first["<b>flow continue:</b> bring in what others saved.<br><b>flow answer:</b> check the answer"]
  save["Save the results that are finished,<br>and send what's in the outbox"]
  start["Start a worker for each step that's ready"]
  task{"Is a task ready<br>for the agent?"}
  hand(["Hand it over and end"])
  busy{"Is a worker<br>still going?"}
  wait["Wait until one finishes"]
  last["<b>flow continue:</b> save again,<br>look for a new version, clean up"]
  over(["End: everything is done,<br>or waiting on a person"])

  first --> save
  save --> start
  start --> task
  task -->|yes| hand
  task -->|no| busy
  busy -->|yes| wait
  wait --> save
  busy -->|no| last
  last --> over
```

The agent never waits for a worker while there's something it could be doing.

### A step that looks again

A step with `retry_every` looks for something that may not be there yet, like the recording. Its worker stays: it looks, waits, and looks again, until it finds something or the flow ends. Its status is `waiting`, and says when it looks the next time. That never counts as stuck. It's a worker like any other, so the rest of the flow goes on next to it, and the command waits for it when nothing else is left. While it's only waiting, it doesn't count as one of the steps that [run at the same time](#how-many-at-once).

**Only the agent runs `churchkit flow continue`.** A worker never does, because the next step may be a task for the agent, and then nobody would hear about it.

- **If the agent does the looking,** or the step has no `retry_every`, it answers `not-yet`, and the step is looked at again at each regular check. That's `flow continue` with `--scheduled`, the way the schedule runs it. Otherwise, an agent that hands in "nothing there yet" would get the same task again at once.
- **If someone says that it's there now,** `churchkit flow continue` with that sermon's name looks right away. If a worker is waiting, that ends its wait.

### If the agent can't wait that long

Some agents can't wait long for a command. [`config/agent.yaml`](church-files.md#the-agent) says how long this one can. When that time is up, the command ends, and says what's still going and when to come back. The workers aren't affected. If all that's left is a step that looks again, the command says to come back at the next regular check, and not every few minutes. A church whose agent is like that can have [a regular check](agent.md#the-schedule) more often.

### What a command prints

It says what happened, and then what to do now. The agent does what the last line says.

```text
Saved the picture for The Good Shepherd. Asked John Carter about it.
Still going: the transcript, 62 percent, about 9 more minutes.

NOW  Do agent task 5b07. Start with /home/agent/church/work/agent-tasks/5b07/task.md
```

| The last line | What it means |
| --- | --- |
| `NOW  Do agent task 5b07 …` | There's a task |
| `NOW  Run churchkit flow continue again in about 9 minutes` | Nothing to do until a worker is done. If a tool can't tell how far it is, it's ten minutes |
| `NOW  Nothing. Waiting for a yes from an elder` | Only people can go on. Nobody has to wait here |
| `NOW  When they answer, run churchkit question answer 7d1f …` | Someone asked for something. [Nothing is done before their yes](approvals.md#what-comes-in-without-being-asked) |
| `NOW  Nothing. Everything is finished` | |

Everything that the agent should read is in the ordinary output, also why something was refused. Some agents never see what a program prints as an error.

A command ends with the number 0 if it did what it was asked, even if something is now waiting. It ends with 1 if something failed or was refused, and with 2 if it was typed wrong.

`churchkit flow` by itself starts nothing. It lists the commands that begin with it.

**To try something on a copy** of a church's folder, every command takes `--church FOLDER`. A copy never sends anything. ChurchKit knows [from a file outside the folder](outbox.md#only-one-computer-sends) which one is the original.

> **Open:** [What are the commands called?](open-questions.md#commands)

## The worker's folder

Every worker has a short code and a folder, `work/workers/7c31/`. It looks the same for every tool:

| File | What's in it | Who writes it |
| --- | --- | --- |
| [`step.json`](work-files.md#worker-what-to-do) | What to do: the tool, the record, the settings, and the version of each field it works from | ChurchKit, before the worker starts. It never changes |
| [`status.json`](work-files.md#worker-status) | What the worker is doing right now | The worker. At the end, ChurchKit notes there that it took in the result |
| `log.txt` | Everything the tool printed, with the time of each line | The worker |
| [`result.json`](work-files.md#worker-result) | What came out, in the form that the contract asks for | The worker, at the end |
| `files/` | The files it made, like a video | The tool |

Keys and passwords are taken out of the log before it's written.

```json as=worker-status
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

| State | What it means | What ChurchKit does |
| --- | --- | --- |
| `working` | The worker is running | Leaves it alone |
| `waiting` | It looks for something that isn't there yet, and `looks_again` says when | Leaves it alone |
| `done` | The result is complete | Checks it against the contract and saves it |
| `not-yet` | There's nothing there yet, and the step has no `retry_every` | The step waits, and it's tried again at the next regular check |
| `asks` | A person has to choose | Asks, and starts a new worker with the answer |
| `failed` | The tool ended with a problem, and says [which kind](tools.md#how-a-tool-can-end) | Tries again if that could help. Otherwise, the step has failed |
| `stopped` | The worker ended without a result, because the computer restarted or something shut it down | Does it over |

**The status is the only thing that counts.** A video file in the folder doesn't mean that the video is finished. It's finished when the status says `done` and the result passes the check. The worker writes `done` last, after everything else is in place.

`churchkit flow status` shows every worker, and the log of any of them. Tools and checks ask ChurchKit the same way and get the same answer. Nothing works it out from something else.

## When a worker doesn't finish

### How ChurchKit knows

A worker that's shut down suddenly can't write that down. So each worker holds a **lock** on its folder for as long as it runs, and so does any program it starts, like the one that makes the video. The computer lets go of the lock when the last of them ends, no matter how it ended.

If the status says `working` and nobody holds the lock, the worker is gone. ChurchKit writes `stopped`. It doesn't have to guess from the time or look through the computer's list of programs.

A worker can also be running and stuck. Each tool says how long it can go without any progress, in `quiet_for`. Looking again whether a website is done with a video counts as progress. After that time, ChurchKit ends the worker and counts it as `stopped`.

A lock only shows something on the computer that it's on. So the run says which computer has a step. Another one leaves it alone. If another computer takes over the sending, because the old one is gone, everything that the old one had counts as `stopped`.

### Tries

A step gets **three tries**. A worker that stopped, and a problem that the tool says could go away, are tried again: right away the first time, and at the next regular check the second time. After that, the step has failed, and the admin hears why.

A step that failed is tried again when someone says so with `churchkit flow again`, or when what it works from has changed. If it sends something, it's the same entry in the outbox that goes out again. If it failed because a provider was broken, it's tried again as soon as the provider works. Waiting for that isn't a try.

> **Open:** [How long, and how often?](open-questions.md#numbers)

### If it was sending something

Making a video twice only wastes time. Posting it twice is a real problem. So for a tool that sends, it depends on the moment:

- **Before its last request,** nothing is out yet. A dropped connection is tried again like anywhere else. If the website had already given the post an id, the next try goes on with that one, and doesn't upload everything again.
- **From its last request on,** nobody knows whether it went out. ChurchKit **looks whether it's there first**. [The outbox](outbox.md#when-it-isnt-clear) explains that.

## How many at once

**On a computer with four processors or more, two steps run at the same time. Otherwise, it's one.** A church can change that with `at_once` in its settings. In a container, it's the container's own limit that counts, and not what the computer has.

- A step that needs most of the computer, like transcribing, says so with `heavy`. Only one of those runs at a time, with lighter ones next to it.
- **The agent gets one task at a time.** So does each helper. And only one task at a time uses the browser.
- Two steps that work on the same sermon can run at the same time. When one is saved, only the fields that it made are written, so the other one's aren't lost.

**When several things are ready, the newest sermon comes first.** So bringing in 200 old ones doesn't hold up this Sunday's. In a sermon, it's the order of the list. Things in the outbox go oldest first.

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

1. **the field,** with where it came from and whether it still needs a yes,
2. **the line in the log,**
3. **the run,** where the step is now done or waiting,
4. **what follows,** like a question to an elder,
5. **the worker's or the task's `status.json`,** which now says that the result was taken in.

If the computer stops in between, the next command finds a result that hasn't been taken in all the way, and does the rest. For each one, it looks first whether it's there already. So nothing is saved twice, and nothing is left out.

A person's answer has no worker and no task that could show that it's half saved. So for an answer, the line in the log is written first.

**If it stopped while it was asking someone,** and nobody can tell whether the message went out, they're asked again. Two emails do no harm, and a sermon that waits for an answer to no question does.

Everything else can be worked out again. An agent that wakes up knowing nothing runs `churchkit flow continue` and gets the task it had.

> **Open:** [Is there a file for each run?](open-questions.md#run-file)

## What stays in `work/`

Big files are only there for the work. **Seven days after everything from a sermon has been posted, clips included, ChurchKit deletes its recording, the evened-out sound and the video.** The transcript, the summary and the pictures stay. A church can choose another time, with `clean_up_after` in [its settings](church-files.md#the-churchs-settings).

- **If something is needed again later,** like the recording for a new clip, ChurchKit gets it from where it came from or from where it's posted.
- **A church that wants to keep copies** sends them somewhere, like to Google Drive, with a step in its flow.
- **If a sermon isn't anywhere else,** nothing of it is deleted. After the seven days, ChurchKit [tells an admin](lists.md#only-copy) that this could be the only copy, and asks what to do with it.
- **If the disk gets full,** it cleans up earlier. Before a step that needs a lot of room, ChurchKit looks whether there's enough. If not, it deletes the files of sermons that are posted, the oldest first. If that isn't enough, the step waits, and the admin hears about it. An only copy is never deleted to make room.

| What | How long it stays |
| --- | --- |
| The recording, the longer one that it was cut from, the evened-out sound and the video | 7 days after everything from that sermon has been posted |
| Anything that's waiting in the outbox | Until its entry is closed |
| What people are choosing from, like three pictures. It's in `data/versions/` | As long as [the question's file](approvals.md#the-questions-file) is there |
| The folder of a worker or an agent task | 30 days after its result was saved. If the step failed, until it has been done |

`work/` can also be deleted by hand when nothing is running. What's missing is made again when something needs it.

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
