# Running

A flow says what a church wants. This page is about how it gets done: what a command does and what it answers, what goes on in the background, how many things happen at one time, and what's left if the computer stops in the middle.

**Decided on this page:**

- **The agent drives.** It starts a flow, does its own part, asks people, and is responsible for the flow until it's done. A person can drive one, too. ChurchKit is what they do it with.
- ChurchKit doesn't run by itself all day, and nothing watches over it.
- **A command is a thing, what to do with it, and one id at most.** Everything else has a full name, like `--step title-card`.
- A running flow has an id, and every command about it takes that.
- Every command about a flow answers with where the flow stands now, what needs the agent now, and the exact command for it.
- Steps that are code run in the background. Each one starts as soon as what it needs is there, also right after another one has finished. Nothing in the background ever starts something that's for the agent or for a person.
- Every worker works in the same standard way. It logs its output to disk, and it has a status in one form.
- Tools ask for that status. Nothing is concluded from a file that just happens to be there.
- If a helper can do a task, it does it in the background. If not, it's for the agent.
- Big files are deleted 14 days after everything from a sermon has been posted, and earlier if the disk gets full. If ChurchKit may have the only copy, or if the sermon was canceled, it asks first.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- Steps that are code run side by side where they can.
- A worker that was cut off is started again once by itself. After that, the agent decides.
- The agent can put a message in its own words, as long as everything to approve is in it. What a preacher, a hymn or a person said stays exact.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## The agent, the commands and the workers

```mermaid
sequenceDiagram
  participant A as The agent
  participant K as ChurchKit
  participant W as In the background
  Note over A,W: The pastor has given the title and the passage already
  A->>K: flow start sunday --record sermon/today
  K->>W: Start the transcript
  K->>A: You can design the Sermon Title Card now
  Note over A,W: The agent designs the card while the sermon is being transcribed
  A->>K: task finished 4f2a
  K->>A: Ask the elders about the card
  Note over A: The agent sends each elder a message with the card
  A->>K: message sent 5e1c
  Note over A,K: And the same for the messages to the others
  W-->>W: The transcript is done, so the subtitles start
  A->>K: flow wait 7c31
  K->>A: You can write the summary now
  Note over A,W: The agent writes while the subtitles are being made
  A->>K: task finished 5b07
  Note over A: The agent looks in its mailbox. John, one of the elders, has said yes
  A->>K: message answered 5e1c
  K->>W: Start the video
```

**A command does one thing and answers.** That takes seconds. Only `churchkit flow wait` waits, because that's what it's for.

**A worker does one thing in the background.** It's a program that does one part of one tool, puts what came out in a folder of its own, and ends. It never talks to the agent or to a person, unless it runs [a helper](#helpers) whose task is exactly that.

**When a worker is finished, it saves what came out,** the same way a command would. It looks first [whether there was a gap](#what-each-command-does), like a command does. So a laptop that was closed for three weeks in the middle of a transcript puts nothing online when it's opened. If another step that's code can run now, it starts a worker for that one. So the sound, the transcript and the subtitles get done with nobody there, side by side where they can. It goes on like that until everything that's left takes the agent or a person.

### What each command does

1. **It looks whether there was a gap.** That's so if a flow on the schedule should have started and didn't. One missed look at what's open is no gap. Then it says so, and since when, and what was in the outbox before that [is held](outbox.md#if-there-was-a-gap). So is what a run from before the gap would send or ask from now on. The agent [asks once what still matters](agent.md#after-a-long-time), or lets it go on purpose, with a reason, if the gap doesn't matter. There's no fixed number of days for that: the agent decides whether to ask.
2. **It catches up.** If a worker was cut off, because the computer restarted, it saves what's finished and starts the rest over, [once](#tries). It sees which steps have waited longer than their `help_after`. If it's been more than ten minutes, it brings in what was saved to the church's repository from outside, like by a person on GitHub.
3. **It does its own thing,** like checking an agent task that's handed in.
4. **It starts every step that's code and can run now.** If a flow is [on hold](flows.md#when-a-flow-is-on-hold), nothing of it that goes out is started. After a gap, the code of a run from before it finishes its work, like a video, and nothing of that goes out or is asked about.
5. **It answers** with where the flow stands.

Once a day, the first command also starts a worker that cleans up `work/`, looks for a new version, and tries a save again that didn't work.

| Command | What it does |
| --- | --- |
| `churchkit flow start sunday --record sermon/today` | Starts the flow, and answers with the id of this run |
| `churchkit flow status 7c31` | Says where it stands. Without an id, it's everything that's open |
| `churchkit flow do 7c31 --step title-card` | Opens what the agent has to do for a step: an agent task, or messages to send |
| `churchkit task finished 4f2a` | Hands in an agent task |
| `churchkit task failed 4f2a` | Says that an agent task couldn't be done, with `--because` and `--reason` |
| `churchkit message sent 5e1c` | Says that a message to someone was sent |
| `churchkit message answered 5e1c` | Hands in what that person answered, with `--meaning` and `--their-words` |
| `churchkit flow wait 7c31` | Answers as soon as there's something for the agent |
| `churchkit flow hold 7c31` | Puts the flow [on hold](flows.md#when-a-flow-is-on-hold), with a `--reason`. `churchkit flow let-go 7c31` lets it go again |
| `churchkit flow stop 7c31` | [Stops it](flows.md#taking-a-sermon-off-a-flow), with a `--reason` |

What the agent says has happened is in the past tense, like `message sent`.

[All of them](lists.md#commands) are in the lists. `churchkit flow --help` shows the ones that begin with `flow`.

**To try something on a copy** of a church's folder, every command takes `--church FOLDER`. A copy never sends anything. [A file outside the folder](work-files.md#this-computer) lists the folders that are in use, and one that isn't on that list is a copy.

## What a command answers

Each of these commands answers with the same JSON object. It's always the newest state. An agent that has forgotten everything has all that it needs after one command.

```json as=flow-answer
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
      "when_answered": ["churchkit", "message", "answered", "5e1c", "--meaning", "MEANING", "--their-words", "WORDS", "--by", "gmail", "--address", "ADDRESS", "--message-id", "ID"]
    },
    {
      "message": "5e1d",
      "about": "the Sermon Title Card for The Good Shepherd",
      "person": "person.mark-jones",
      "name": "Mark Jones",
      "by": "gmail",
      "at": "2026-03-08T16:06:40-05:00",
      "answer_comes_to": "you",
      "when_answered": ["churchkit", "message", "answered", "5e1d", "--meaning", "MEANING", "--their-words", "WORDS", "--by", "gmail", "--address", "ADDRESS", "--message-id", "ID"]
    },
    {
      "message": "5e1e",
      "about": "the Sermon Title Card for The Good Shepherd",
      "person": "person.paul-reed",
      "name": "Paul Reed",
      "by": "gmail",
      "at": "2026-03-08T16:06:49-05:00",
      "answer_comes_to": "you",
      "when_answered": ["churchkit", "message", "answered", "5e1e", "--meaning", "MEANING", "--their-words", "WORDS", "--by", "gmail", "--address", "ADDRESS", "--message-id", "ID"]
    }
  ],
  "steps": [
    { "name": "details", "who": "person", "state": "done" },
    { "name": "recording", "who": "code", "state": "done" },
    { "name": "level", "who": "code", "state": "done" },
    { "name": "transcript", "who": "code", "state": "done" },
    { "name": "subtitles", "who": "code", "state": "working", "expected": "2026-03-08T16:46:00-05:00" },
    { "name": "summary", "who": "agent", "state": "ready" },
    { "name": "title-card", "who": "person", "state": "waiting", "why": "It needs a yes from an elder" },
    { "name": "video", "who": "code", "state": "not-yet", "needs": ["sermon.title_card"] },
    { "name": "posts", "who": "agent", "state": "not-yet", "needs": ["sermon.summary"] },
    { "name": "youtube", "who": "agent", "state": "not-yet", "needs": ["sermon.video", "sermon.subtitles", "sermon.posts.main-channel.post-video.words"] },
    { "name": "facebook", "who": "agent", "state": "not-yet", "needs": ["sermon.title_card", "sermon.posts.church-page.post-message.words"] },
    { "name": "website", "who": "code", "state": "not-yet", "needs": ["sermon.summary"] }
  ],
  "wait": ["churchkit", "flow", "wait", "7c31"],
  "come_back": {
    "at": "2026-03-08T17:45:00-05:00",
    "prompt": "You're responsible for ChurchKit's flow sunday for The Good Shepherd, March 8. Its run is 7c31. See what needs you now, and do it. Use the skill churchkit-flows."
  },
  "watch": "/home/agent/church/data/runs/7c31.json"
}
```

| Field | What it's for |
| --- | --- |
| `run` | The id of this run. Every command about it takes that id |
| `needs_you` | Everything that needs the agent now: steps to do, messages to send, and sign-ins. Each one has instructions and the exact command. The agent decides what it does first |
| `steps` | Every step, who does it, where it stands, and what it's missing |
| `asked` | Everyone whose answer is still needed, and what to run with it |
| `wait` | What to run when there's nothing to do now |
| `come_back` | When something could be there next, and the words for a reminder. It's for an agent that can't watch a file |
| `watch` | The file that changes when something changes. An agent that can be told about that watches it |
| `on_hold` | Only if the flow is [on hold](flows.md#when-a-flow-is-on-hold): since when, who did it, and why |

Three more are only there after a command that has something to hand over:

| Field | What it means | What the agent does |
| --- | --- | --- |
| `task` | `flow do` opened [an agent task](agent-tasks.md) | It reads the file in `read`, does that, fills in the file in `write`, and runs `then` |
| `send` | There are [messages to send](approvals.md#how-a-message-goes-out) | It sends each one and runs its `then`. It can put a message in its own words, as long as everything to approve is in it. The numbered answers keep their numbers, and what a preacher, a hymn or a person said stays exact |
| `refused` | The command did nothing, and this is why | It fixes that and tries again. It never gets around it another way |

[Every field](work-files.md#what-a-flow-command-answers) is in the details. Commands that have something else to say, like `churchkit record show`, print it to be read. Those that leave something to do, like `churchkit record set` or `churchkit tool use`, answer in the form on this page.

**With `--plain`,** a command says the same thing in plain text. That's for a person who's driving.

**Whatever is still to do is there the next time, too.** If the agent stops after `flow do`, the step is in `needs_you` again, with `begun`, and its command gives the same task. `begun` only says since when. **Any chat of the agent can go on with a task that sends nothing,** and the first answer that fits is taken. A task that sends something isn't there until its time is up, because another chat could post it twice. The same goes for [a message to someone](approvals.md#how-a-message-goes-out), for 15 minutes. When [its time is up](agent-tasks.md#where-a-task-can-be), the first thing to do is to look whether it's there.

**Everything that the agent should read is in the ordinary output,** also why something was refused. Some agents never see what a program prints as an error. A command ends with the number 0 if it did what it was asked, with 1 if something failed or was refused, and with 2 if it was typed wrong.

### What can be in `needs_you`

The agent sees all of it and decides what it does first. Each entry says what it is:

- **A step:** an agent task. Only one that uses the browser is there at a time. Whatever else takes the agent is here too, like something for its schedule, or a save that it has to do. So is something in the outbox whose words were written on an earlier day, for the agent to [read before it goes out](outbox.md#when-its-late-and-when-its-there-already), and a new version whose changes the agent hasn't dealt with. That's there whatever command it runs, until [it has done its part](setup.md#what-the-agent-has-to-do).
- **A message:** a question to send, or someone who should be told something. It's there as soon as there's something to ask or to tell, at any hour. People take the longest, so the sooner it's sent, the better. What someone answered is here as well, if ChurchKit can read the mailbox by itself. The words are filled in, and the agent only says what they mean.
- **A sign-in:** a provider where the agent has to sign in again, or get a code.

If a step [works on several records](flows.md#a-step-that-works-on-several-records), like the clips of a sermon, each one is an entry of its own, and its command has `--record`.

Without an id, `churchkit flow status` has all of this for everything that's open.

### Waiting

`churchkit flow wait` answers when there's something in `needs_you` that nobody has begun, or when the flow is over. Without an id, it's about everything that's open, also a question that no flow is waiting for. If neither happens, it answers when its time is up, and says so with `nothing_new`. [`waits`](church-files.md#the-agent) says how long that is for this agent. ChurchKit looks at its own files for that, so there's nothing to install, and it's the same on every computer.

**One thing it can't notice:** an answer that lands in the agent's own mailbox. If `asked` says `answer_comes_to: you`, only the agent can see the reply. So it watches its mailbox for the answer, if it can. If it can't, it looks there when it comes back to the flow.

**When to look again is up to the agent.** One that can be told when a file changes watches the one in `watch`. One that can't sets a reminder on its own schedule and stops, so nothing keeps it busy. `come_back` has the words for that reminder, and the next moment when something could be there: a step that has waited for its `help_after`, a message that nobody has said is sent after 15 minutes, or a look that only the agent can take. What a worker does by itself isn't one of them, like looking for the recording every five minutes.

If a reminder gets lost, [the few looks a day](agent.md#the-schedule) at whatever is open find it.

### A step that looks again

A step with `retry_every` looks for something that may not be there yet, like the recording. Its worker stays: it looks, waits, and looks again, until it finds something or someone stops the flow. Its status is `waiting`, and says when it looks the next time. That never counts as stuck. While it's only waiting, it doesn't count as one of the steps that [run at the same time](#how-many-at-once).

- **When it finds something,** it saves it and starts what can run now, like the transcript. Nobody has to be there for that.
- **If someone says that it's there now,** nobody waits for the next look. Any command about that flow makes it look right away.
- **If the agent does the looking,** or the step has no `retry_every`, there's no worker. The step is in `needs_you`, and the agent decides when it looks. An agent that has just answered "nothing there yet" doesn't get the same task again at once.

### If nothing can go on in the background

Some agents end every program together with the command that started it. ChurchKit tries that at setup, and `background` in [`config/agent.yaml`](church-files.md#the-agent) says what came out. Without it, a worker only runs for as long as `churchkit flow wait` does. That's enough for a picture, and not for an hour of transcribing. ChurchKit says so at setup, before a church counts on it.

## The worker's folder

Every worker has a short code and a folder, `work/workers/b813/`. It looks the same for every tool:

| File | What's in it | Who writes it |
| --- | --- | --- |
| [`step.json`](work-files.md#worker-what-to-do) | What to do: the tool, the record, the settings, and the version of each field it works from | ChurchKit, before the worker starts. It never changes |
| [`status.json`](work-files.md#worker-status) | What the worker is doing right now | The worker. At the end, it notes there that the result was saved |
| `log.txt` | Everything the tool printed, with the time of each line | The worker |
| [`result.json`](work-files.md#worker-result) | What came out, in the form that the contract asks for | The worker, at the end |
| `files/` | The files it made, like a video | The tool |

Keys and passwords are taken out of the log before it's written.

```json as=worker-status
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

| State | What it means | What happens then |
| --- | --- | --- |
| `working` | The worker is running | Nothing. It's left alone |
| `waiting` | It looks for something that isn't there yet, and `looks_again` says when | The same |
| `done` | The result is complete | It's checked against the contract and saved, and the next steps that are code start |
| `not-yet` | There's nothing there yet, and the step has no `retry_every` | The step waits, and it's tried again when the agent comes back. Only a run that was started with [`--record new`](flows.md#which-record-it-works-on) is finished then |
| `asks` | A person has to choose | The question is in `needs_you`. After the answer, a new worker starts with it |
| `failed` | The tool ended with a problem, and says [which kind](tools.md#how-a-tool-can-end) | The agent sees what failed and why, and [decides](#tries) |
| `stopped` | The worker ended without a result, because the computer restarted or something shut it down | It's started again once by itself. If that happens again in the same step, the agent sees it, and [decides](#tries) |

**The status is the only thing that counts.** A video file in the folder doesn't mean that the video is finished. It's finished when the status says `done` and the result passes the check. The worker writes `done` last, after everything else is in place.

`churchkit worker show b813` shows that worker, and with `--log` what it printed. `churchkit worker list` shows all of them. Tools and checks ask ChurchKit the same way and get the same answer. Nothing works it out from something else.

## When a worker doesn't finish

### How ChurchKit knows

A worker that's shut down suddenly can't write that down. So each worker holds a **lock** on its folder for as long as it runs, and so does any program it starts, like the one that makes the video. The computer lets go of the lock when the last of them ends, no matter how it ended.

If the status says `working` and nobody holds the lock, the worker is gone. The next command writes `stopped`. It doesn't have to guess from the time or look through the computer's list of programs.

A worker can also be running and stuck. Each tool says how long it can go without any progress, in `quiet_for`. Looking again whether a website is done with a video counts as progress. The time that the computer was asleep doesn't count, so a laptop that was closed overnight loses nothing. After that time, the next command ends the worker and counts it as `stopped`.

### Tries

A worker that was cut off is started again by the next command, once. If it's cut off again in the same step, nothing starts it by itself anymore, and the step is in `needs_you`. Otherwise, a transcription that brings the computer down would do that again and again. Then, and if a step ends with a problem, **the agent sees what failed, why, how often, and whether the tool says that trying again could help.** Then it decides: try it again, now or later, put right what's behind it, or [tell the admins](lists.md#trouble) what broke and what to do. There's no fixed number of tries for that. Only [an answer that doesn't fit](agent-tasks.md#checking-the-answer) goes back three times at most.

A step that failed or was cut off twice is tried again with `churchkit flow redo`, with `--from agent` if the agent decides it on its own, or when what it works from has changed. If it sends something, it's the same entry in the outbox that goes out again. If a provider is broken, the step hasn't failed. It waits, and goes on as soon as the provider works.

### If it was sending something

Making a video twice only wastes time. Posting it twice is a real problem. So for a tool that sends, it depends on the moment:

- **Before its last request,** nothing is out yet. A dropped connection is tried again like anywhere else. If the website had already given the post an id, the next try goes on with that one, and doesn't upload everything again.
- **From its last request on,** nobody knows whether it went out. ChurchKit **looks whether it's there first**. If it can't tell, the agent says what it tried and what it doesn't know, and [a person picks](lists.md#not-sure): post it again, or leave it. [The outbox](outbox.md#when-it-isnt-clear) explains that.

## How many at once

**On a computer with four processors or more, two steps run at the same time. Otherwise, it's one.** A church can change that with `at_once` in its settings. In a container, it's the container's own limit that counts, and not what the computer has.

- A step that needs most of the computer, like transcribing, says so with `heavy`. Only one of those runs at a time, with lighter ones next to it.
- **The agent can open more than one task** if it has chats of its own to give them to. Only one task at a time uses the browser. A helper gets one at a time.
- Two steps that work on the same sermon can run at the same time. When one is saved, only the fields that it made are written, so the other one's aren't lost.
- **The same field is never made twice at the same time,** even if two flows on one sermon both have a step for it. The second one waits, and takes what comes out.

**If more steps are ready than can run in the background, the newest sermon comes first.** So bringing in 200 old ones doesn't hold up this Sunday's. And what the sermon needs comes before what its clips need, so Sunday's video never waits behind three clips. In the outbox, it's the newest sermon first, too, and within one sermon, what has waited the longest. What the agent does itself, it does in the order that it decides.

## Two at the same time

The agent can type a command in a chat while another chat of it is driving a flow, and a worker can finish at that same moment. That's fine:

- **One lock for the church.** Whoever reads, decides and saves holds it, a command or a worker. That takes seconds. A second one waits for its turn, and after ten seconds it says why.
- **A step that has a worker, a task or an entry in the outbox never gets a second one.** That's written down before anything begins.
- **Whoever comes second gets what's left.** What another chat has begun says so, with `begun`. If two chats do the same task anyway, the first answer that fits counts, and the second one hears that it's done.
- **One chat of the agent goes on, and not two.** Say John answers in a chat that has nothing to do with the flow. That chat hands the answer in. If another one is in `churchkit flow wait` for this flow at that moment, the answer says `another_has_it`. Then the first chat can stop. If nobody is waiting, it goes on with the flow itself.

ChurchKit tries at setup whether the disk has locks. Some network folders don't. It doesn't run from one of those.

## If it stops in the middle

Every file is written whole or not at all. ChurchKit writes it next to the old one and then swaps the two.

When a result is saved, several files change. They're written in this order:

1. **the field,** with where it came from and whether it still needs a yes,
2. **the line in the log,**
3. **the run,** where the step is now done or waiting,
4. **what follows,** like a question to an elder,
5. **the worker's or the task's `status.json`,** which now says that the result was saved.

If the computer stops in between, the next command finds a result that hasn't been saved all the way, and does the rest. For each one, it looks first whether it's there already. So nothing is saved twice, and nothing is left out.

A person's answer has no worker and no task that could show that it's half saved. So for an answer, the line in the log is written first.

**If it stopped while the agent was sending a message,** nobody has said that it's sent. So the message is handed over again, with `look_first`: the agent looks in that connection whether it went out already, and only sends it if it didn't.

Everything else can be worked out again. An agent that wakes up knowing nothing runs `churchkit flow status` and sees everything that's open, and what it had begun.

## What stays in `work/`

Big files are only there for the work. **14 days after everything from a sermon has been posted, clips included, ChurchKit deletes its recording, the evened-out sound and the video, and the video and the sound of each of its clips.** The transcript, the summary and the pictures stay, also the cover of a clip. A church can choose another time, with `clean_up_after` in [its settings](church-files.md#the-churchs-settings). After a cancel, it's the same time, and an admin is asked then.

- **If something is needed again later,** like the recording for a new clip, ChurchKit gets it from where it came from or from where it's posted.
- **A church that wants to keep copies** sends them somewhere, like to Google Drive, with a step in its flow.
- **If a sermon isn't anywhere else,** nothing of it is deleted. After the 14 days, ChurchKit [tells an admin](lists.md#only-copy) that this could be the only copy, and asks what to do with it.
- **If a sermon was canceled,** its big files stay, too, also if a part of it is out already, because the cancel can be taken back. ChurchKit [asks an admin](lists.md#only-copy) before it deletes them.
- **If the disk gets full,** it cleans up earlier. Before a step that needs a lot of room, ChurchKit looks whether there's enough. If not, it deletes the files of sermons that are posted, the oldest first. If that isn't enough, the step waits, and the admin hears about it. An only copy is never deleted to make room, and neither are the files of a sermon that was canceled.

| What | How long it stays |
| --- | --- |
| The recording, the longer one that it was cut from, the evened-out sound and the video. The video and the sound of each clip, also of one that was canceled | 14 days after everything from that sermon has been posted. If the sermon was canceled, until an admin has answered, who is asked 14 days after the cancel |
| Anything that's waiting in the outbox | Until its entry is closed |
| The copies that went along with a message, in `work/messages/` | As long as the big files of the sermon that it was about. If it was about none, 30 days after it was sent, or after its question is closed |
| A recording that came in and isn't with a sermon yet | Until someone has said which one it's for, or that it isn't for the church |
| What people are choosing from, like three pictures. It's in `data/versions/` | As long as [the question's file](approvals.md#the-questions-file) is there |
| The folder of a worker or an agent task | 30 days after its result was saved. If the step failed, until it has been done. A recording, a video or a sound in it goes with the sermon's other big files |

**To make room by hand,** the evened-out sound, a video that ChurchKit made, and a clip's video and sound can go, if nothing is running, nothing of that sermon waits in the outbox, and its recording is still there. They're made again when something needs them. **Nobody deletes a recording by hand, or all of `work/`.** What's there can be the only copy, and nothing can make that again. That's also so for the longer recording that one was cut from, for one that came by email and isn't with a sermon yet, and for what an admin said to keep. An admin can have an only copy deleted, and [is asked about it](lists.md#only-copy).

## Helpers

A helper is run by a worker too, with the same folder, the same states and the same log. So its task can start in the background like code, with nobody there.

```mermaid
flowchart TD
  worker["The worker starts the helper<br>and gives it the agent task"]
  does["The helper does it<br>and fills in the answer"]
  check{"Is the answer in<br>the right form?"}
  done(["done"])
  failed(["failed: now it's a task<br>for the agent"])

  worker --> does
  does --> check
  check -->|yes| done
  check -->|not after three tries| failed
  does -->|it can't, or it takes too long| failed
```

[When a tool needs an AI](agent-tasks.md#who-does-it-the-agent-or-a-helper) says which tasks a helper gets.

## What is always true

1. **A command does one thing and answers with the newest state.**
2. **A worker does one thing and ends.** What it can start is code, and never something for the agent or a person.
3. **Every worker can be looked at the same way,** while it runs and afterward.
4. **Losing a worker loses time, and nothing else.** It's the same if the agent is gone: what it had begun is in `needs_you` for the next one.
