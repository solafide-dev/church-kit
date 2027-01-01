# When a tool needs an AI

Some parts of a tool take judgment or a pair of hands: writing a summary, designing a Sermon Title Card, or using a website. An AI does those. It never gets a whole tool, and never a whole flow. It gets one part, as an **agent task**: one small piece of work, with exact instructions and an answer to fill in.

**Decided on this page:**

- An agent task has a code and a folder. In it are the instructions in plain text, files for long text, and an answer file with every field there and still empty.
- The instructions are exact: whole paths, what to do at each step, what the agent sees then, and what to do if it can't be finished.
- The agent fills in the answer and runs one short command with the code.
- Code checks the form of the answer. If it doesn't fit, the agent gets it back with what's wrong, up to three times. Then the step has failed, and the admins hear why.
- What the agent did is looked up afterward, if that's possible.
- For a website, the instructions come with the provider. The agent can keep notes about how the website works, and never about what was posted.
- The agent drives. A helper is started by ChurchKit for one task, is optional, and does what a flow gives it. What it can't do goes back to the agent.
- Every tool uses this same kind of task.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- If a helper's three answers don't fit, the agent gets the task, with three tries of its own.
- An answer that comes after the task's time is up counts, if nobody has done the task meanwhile.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

```mermaid
flowchart LR
  step["<b>Step</b><br>youtube"]
  tool["<b>Tool</b><br>main-channel.post-video"]
  part["<b>Part</b><br>the one that an AI does"]
  task["<b>Agent task</b><br>4f2a"]
  answer["The answer goes back<br>to the tool"]

  step -->|uses| tool
  tool -->|gets to| part
  part -->|becomes| task
  task --> answer
  answer --> tool
```

Checking a provider and reading through a mailbox can be agent tasks too, because those are tools as well.

**So can getting a file.** If a recording is in Google Drive, only the agent's browser may be able to fetch it. That task belongs to the step that needs the file, like `transcript`, and `needs_you` has it under that step: "Get the recording from Google Drive. The transcript needs it." When it's there, the step's own work begins.

## From the task to the answer

```mermaid
sequenceDiagram
  participant A as The agent
  participant K as ChurchKit
  participant T as The tool
  A->>K: flow do 7c31 --step youtube
  K->>T: What's next?
  T->>K: A part that takes an AI
  K->>K: Writes the folder 4f2a
  K->>A: What to read, what to fill in, and what to run then
  A->>A: Follows the steps
  A->>A: Fills in answer.json
  A->>K: task finished 4f2a
  K->>K: Checks the form of the answer
  alt Something is missing
    K->>A: What's wrong, and how to fix it
  else It fits
    K->>T: The answer
    T->>T: Goes on with its next part in the background
    K->>A: Where the flow stands now
  end
```

What the agent gets when it opens the task is in the field `task`:

```json as=flow-answer.task
{
  "code": "4f2a",
  "read": "/home/agent/church/work/agent-tasks/4f2a/task.md",
  "write": "/home/agent/church/work/agent-tasks/4f2a/answer.json",
  "then": ["churchkit", "task", "finished", "4f2a"],
  "until": "2026-03-08T18:20:05-05:00"
}
```

## Who does it: the agent or a helper

There are two kinds of AI in ChurchKit. The difference isn't which product it is. It's who starts whom.

- **The agent drives ChurchKit.** A church has one, like Muse or GrokBot. It's always there, and most of the time, it's the one that talks to people.
- **ChurchKit starts a helper.** A helper gets one task and is gone when the task is done. It does whatever a flow gives it and it can do. That can be posting something, too, or reading what someone answered. The examples in The Design leave those to the agent. A church can have none, one or several.

**There are two kinds of helpers:**

| | The agent itself, in a new session | An outside helper |
| --- | --- | --- |
| What it is | The same agent, like a second thread of Muse. It can do what the agent can | Another AI, like Gemini |
| What it gets | The tools that the church names, or everything | The tools that the church names, or everything that it can do |
| Whether it sends | Yes, also from [the outbox](outbox.md#who-empties-it) | If the church gives it a tool that sends |

When a tool gets to a part that takes an AI, ChurchKit asks: **is there a helper that can do this?** It goes down the church's list and takes the first one. If there is, the helper gets the task, in the background, as if it were code. If not, it's the agent's: the step is in [`needs_you`](running.md#what-can-be-in-needs_you), and the agent opens the task when it gets to it.

```mermaid
flowchart TD
  task["A part takes an AI"]
  allowed{"Is there a helper<br>on the list for this tool?"}
  can{"Can the helper<br>do this kind of task?"}
  helper["The helper does it<br>in the background"]
  agent["The step is in <b>needs_you</b>,<br>and the agent does it"]

  task --> allowed
  allowed -->|no| agent
  allowed -->|yes| can
  can -->|no| agent
  can -->|yes| helper
  helper -->|it failed| agent
```

The church's list is in [`config/agent.yaml`](church-files.md#the-agent):

```yaml as=agent.helpers
- use: agent-session
  everything: true
- use: gemini
  tools: [churchkit.write-summary]
```

It's the same in a flow, in the outbox, and when someone uses a tool by itself. Without a list, the agent does everything.

This works with every agent, because all it takes is running a command, following instructions and running another command.

### What a task takes

Every agent task says what it takes, and every helper says what it can do:

| It takes | What that means | Who can do it |
| --- | --- | --- |
| `think` | Only words. Everything that has to be read comes along | The agent and every helper |
| `use-files` | Files on this computer, like a picture | The agent, its own sessions, and outside helpers that say so |
| `use-a-browser` | A website, and a browser that's signed in there | The agent, its own sessions, and outside helpers that say so |
| `use-a-connection` | A connection of the agent's own, like its mailbox | Whoever has that connection: the agent, its own sessions, or a helper that has one |

**Only one task at a time uses the browser.** Otherwise, the agent and its session could get in each other's way.

**What a person said is for the agent, unless the church sets it up another way.** A helper could say whether a reply was a yes, just like the agent, and ChurchKit doesn't forbid it. [The agent does it](approvals.md#how-the-answer-comes-back) in the examples here. A session that was started for one task writes to nobody by itself, apart from [a flag about the creeds](safe.md#the-two-rules-about-teaching) to the admins. But if someone answers there, it hands the answer in like every other chat of the agent.

### Kinds of helpers

| Helper | How it's started | What it can do |
| --- | --- | --- |
| A model's API, like Gemini | The worker sends the task and gets the answer back | `think` |
| An AI on the command line | The worker runs it in the task's folder | `think`, `use-files`, and some can use a browser |
| A new session of the church's own agent, like a Muse hook or a GrokBot routine | The worker starts it with the task's code, then waits for its answer | Whatever that agent can |

A helper is a provider. It's set up like the others, and it offers the tools `think`, `use-files`, `use-a-browser` or `use-a-connection`. Before one is turned on, ChurchKit says what it costs, and which company gets the church's words.

What a hook or a routine should do is written in its own saved instructions when it's set up. The message that wakes it only says which task it is. So a stranger who finds the address can't make it do anything else.

> **Open:** [Which providers should ChurchKit come with?](open-questions.md#helper-tools)

## The folder

`work/agent-tasks/4f2a/`

| File | What's in it |
| --- | --- |
| `task.md` | What to do, step by step |
| Files like `words.txt` | Anything long that has to be read or used exactly |
| `answer.json` | The answer, with every field there and still empty |
| `files/` | Empty at first. Files that the agent makes or downloads go here, and the answer has their names |
| `status.json` | [Where the task stands](work-files.md#agent-task-status) |

Here's a task from the tool `post-video`, for a church that uses YouTube in a browser:

```text
AGENT TASK 4f2a
Post one video on YouTube.

Where this belongs: the flow "Sunday's sermon", run 7c31, for The Good Shepherd, March 8.
  - Done: everything up to the video, its words with a yes from an elder, and the website.
  - Still waiting: this post, and the one on Facebook.

Good to know about YouTube Studio:
  - Never make a new channel, even if the website offers it.

Work in the browser that is signed in to the channel "Grace Church".
Use the words below exactly. Don't improve or shorten them.

 1. Open https://studio.youtube.com
    You see the name "Grace Church" at the top right.
    If you see another name, stop and go to "If you can't finish".
 2. Click "Create", then "Upload videos".
 3. Choose this file:
    /home/agent/church/work/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/video.mp4
 4. In "Title", delete what's there and type:
    The Good Shepherd | John 10:1-18
 5. In "Description", paste everything in this file:
    /home/agent/church/work/agent-tasks/4f2a/words.txt
 6. ...
11. Click "Publish". You see "Video published" and a link. Copy the link.

IF YOU'RE SIGNED OUT
Sign in again. If YouTube sends a code, get it yourself if you can, like from your
mailbox. If you can't, ask an admin for it. If YouTube wants a password, or none of
this works, go to "If you can't finish".

WHEN YOU'RE DONE
Open /home/agent/church/work/agent-tasks/4f2a/answer.json
  - "result": write done
  - "link": paste the link
Then run:  churchkit task finished 4f2a

IF YOU CAN'T FINISH
Leave the answer empty, and run this instead:
  churchkit task failed 4f2a --because KIND --reason "WORDS"
  - KIND is signed-out, refused, or something-else
  - WORDS say which step you were on and what you saw

If the steps above didn't match the website, add a note to
/home/agent/church/resources/youtube-browser/notes.md so it goes better next time.
Only write about the website. Don't write about this video.
```

And the answer that's waiting to be filled in:

```json
{
  "task": "4f2a",
  "result": "",
  "link": "",
  "not_found": [],
  "noticed": ""
}
```

A field that stays empty counts as left out.

**Which fields an answer has** comes from the contract: one for each thing in `gives`, `may_give` and `returns`. If the agent does only one part of a tool, it's what that part [hands on](tool-files.md#provider), like the design that code then draws.

- **What ChurchKit can work out by itself isn't asked for.** The contract of `post-video` also gives the id at YouTube and the time it went up. ChurchKit reads the id out of the link, and knows the time.
- **If one task writes for several posts,** each field has its full name: `posts.main-channel.post-video.words`.
- **If it finds several things,** like thirty songs, the answer has a list, `begins`, with a line for each.

What every task has in common:

- **It stands on its own.** An agent that has never seen this church can do it from the folder alone.
- **Every path is written out in full,** and each step says what the agent should see.
- **Short text is in the task. Long text has a file of its own,** so nothing gets retyped. For a long text that the agent writes, there's an empty file.
- **There's one way to finish and one way to say that it didn't work:** `churchkit task finished` and `churchkit task failed`.
- **If something isn't there yet,** like Sunday's recording in the folder, `result` is `not-yet`. That isn't a failure. It's looked for again later.
- **If a person has to choose,** like between two recordings that could both be right, `result` is `asks`, with the choices. ChurchKit asks, and the agent gets the task again with the answer.
- **It says where it belongs:** which flow it's part of, what's done, and what's waiting. So the agent can answer a question that comes in while it's at it.
- **What isn't there isn't guessed.** If a task asks for the passage and nobody named one, the answer says so in `not_found`.
- **What looks wrong goes into `noticed`.** "The preacher in this recording isn't the one who's named." [A person hears about it](tools.md#what-a-tool-noticed). Inside a task, the agent doesn't correct it. Afterward, it can, [if a name was misheard](agent.md#when-something-looks-wrong). If it's serious, the agent puts [the flow on hold](flows.md#when-a-flow-is-on-hold).

The tool brings the steps and the fields. ChurchKit makes the rest, the same way every time.

**A message to a person isn't an agent task.** The agent gets it [in the answer of a command](approvals.md#how-a-message-goes-out), with the address if it takes one.

**What the agent makes can be a program.** A design for a Sermon Title Card or a bulletin is a Typst file, and for a clip it's a Python file. What it is for the slides [depends on the tool](services.md#the-slides). ChurchKit runs those in a worker that has no keys and no internet.

### When something is done over

Then the instructions have two more things in them: the version from before, and [what people wanted](approvals.md#when-someone-wants-it-different), word for word.

```text
This is version 3. Go on from version 2, and don't begin a new one. It was drawn from:
  /home/agent/church/data/versions/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/title_card/2/card.typ
  /home/agent/church/data/versions/sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6/title_card/2/art.jpg

People wanted this. All of it counts, and what was changed already stays:
  John Carter, about version 1: "Can you use a lighter background?"
  Paul Reed, about version 2: "The title is too small."
```

ChurchKit puts that in, for every tool. It comes from the record, where [everything about the field](data.md#what-a-field-remembers) is. So it doesn't matter who heard it, or in which chat. Being done over doesn't count as an answer that didn't fit.

**If someone wants something while the agent is at it,** their words go into `task.md`, too. If the agent hands in its answer without having seen them, it gets the same task back, with `why`:

```json as=flow-answer.task
{
  "code": "a91d",
  "read": "/home/agent/church/work/agent-tasks/a91d/task.md",
  "write": "/home/agent/church/work/agent-tasks/a91d/answer.json",
  "then": ["churchkit", "task", "finished", "a91d"],
  "until": "2026-03-08T19:20:05-05:00",
  "why": "Paul Reed has said since then: \"The title is too small.\" Put that in too."
}
```

That doesn't count as an answer that didn't fit. It's handed back once for what came in, and again only if something new comes in after that. If the agent is done already and code is just drawing it, the task is opened again as well, and nobody sees what was drawn.

**If something that it was made from has changed,** like the title, the task has the version from before, too. Then the card gets the new title and otherwise stays as people approved it.

## Checking the answer

There are two checks, and they're different.

**First, the form.** Is everything filled in, and does each field fit [its schema](data.md#the-schemas)? Code checks no more than that. If something doesn't fit, the agent gets the same task back with what's wrong, in plain words. It puts that right, or says that it can't be done. That goes up to three times. If the third answer doesn't fit either, the step has failed, and [the admins hear why](lists.md#trouble). A helper gets three tries, too. After that, the task is the agent's, which has three of its own. An answer is used whole or not at all.

**If the next part can't use it,** the task is opened again, too. Say the agent has designed a Sermon Title Card, and when code draws it, the title runs off the edge. The part that draws ends as [`unusable`](tools.md#how-a-tool-can-end) and says what's wrong. Then the agent gets the same task back with that, before any person sees the card. It counts as an answer that didn't fit. That's how it is for `make-title-card`, `make-clip`, `make-bulletin` and `make-slides`.

**Then, what was really done.** The agent says that the video is up. ChurchKit looks:

| What it finds | What happens |
| --- | --- |
| **Right.** The video is there with the right title and words, and people can see it | The step is done |
| **Wrong.** The title is cut off | The agent sees what's wrong, and decides. It can correct it there, if the provider can change a post. If it can't be put right, the post stays the way it is, and [the admins hear what's wrong](lists.md#trouble) |
| **Couldn't look.** The website doesn't let ChurchKit see it, or it was an email | The step is done, its entry in the outbox is closed as `unchecked`, and it says that nobody could look. It's never counted as right |

Work that's only words, like a summary, can't be looked up anywhere. That's what approvals are for.

**If the agent is signed out,** it signs in again. If the website sends a code, the agent gets it itself if it can, best by email. Otherwise, it [asks an admin for it](lists.md#code-needed), who can write it in the chat or in an email. Only if that doesn't work, it says so with `churchkit task failed` and `--because signed-out`. The step hasn't failed then. ChurchKit marks the provider as broken, and the video waits in [the outbox](outbox.md).

## Where a task can be

| State | What it means |
| --- | --- |
| `open` | It's written for a helper, and none has it yet |
| `taken` | The agent or a helper has it, since when, and for how long it may. If it sends nothing, any chat of the agent can go on with it. If it sends something, nobody else gets it |
| `done` | The answer fit, and it was used. If the next part can't use it, it's `taken` again |
| `failed` | It couldn't be done, or three answers didn't fit. If a helper had it, the agent gets the task. If the agent had it, the step has failed |
| `withdrawn` | What it was based on changed, or its time ran out. If something changed, an answer isn't used, and a new task takes its place. If only its time ran out, [an answer can still count](#where-a-task-can-be) |

**If the agent disappears partway,** ChurchKit can't see that. It only sees that there's no answer. So each task has a time limit that the tool sets.

- **Until then,** the step is still in `needs_you`, with `begun`, and its command gives the same task again. If it sends nothing, any chat of the agent can go on with it, and the first answer that fits is taken.
- **If the task sends something,** it isn't there until the time is up. Another chat of the agent could be posting the video at that very moment.
- **After that,** the task is `withdrawn`, and the step can be done again, with a new code. If the task was to send something, whoever takes it up always looks first whether it's there. Only when it isn't does anyone get a new task.

**An answer can come late.** The code says which task it belongs to, so it still counts the next day or in another chat. That's also so after its time is up, if nobody has done the task meanwhile. If someone else has just begun it with a new code, the first answer that fits is taken, and the other task is withdrawn.

**An answer to a task that was withdrawn because something changed** isn't used, and neither is one that comes after someone else has done the task. But if it says that something was sent, ChurchKit looks, because it may really be there. If the old version is up, it isn't changed by itself. The agent says so, and [a person picks](flows.md#when-a-flow-is-finished) whether it should be.

## Runbooks and notes

A task on a website is written from a **runbook** that comes with the provider: how to post on YouTube, step by step. It's a file next to the provider, like `providers/youtube-browser/post-video.md`. ChurchKit puts in the real title, the real paths and the real names.

```text
# post-video

Work in the browser that is signed in to the channel "{account}".

1. Open https://studio.youtube.com
   You see the name "{account}" at the top right.
4. In "Title", delete what's there and type:
   {record.posts.this.title}
5. In "Description", paste everything in this file:
   {file record.posts.this.words}
```

- **Every name in braces has to exist.** ChurchKit checks that when the provider is loaded.
- **A line that needs something this sermon doesn't have is left out,** like the one about the words or the subtitles.
- **A list becomes a list,** with one line for each thing in it.
- **What holds for all of a provider's tasks** is in its `notes`, like "Never make a new channel." ChurchKit puts those at the top of each task.

Websites change. So the agent can keep **notes** for each provider about how the website works, in `resources/<provider>/notes.md`. They come with the next task for that website. Notes are only about the process: a button that moved, the account to switch to. They're never about what was posted, and they never replace the runbook's rules about what to use and where to stop. There's no password and no key in them.

> **Open:** [How is a runbook written?](open-questions.md#runbooks)

### A church's own text

What an AI is asked can be changed in three ways:

1. **A setting,** like `voice` for the words of a post.
2. **`instructions`:** what the church adds, in its own words.
3. **The whole text.** A church can write its own in `custom/runbooks/churchkit/write-summary.md`, or `make-title-card.design.md` for one part of a tool, and it takes the place of ChurchKit's. The contract stays: the answer has the same fields, and it's checked the same way. After an update, `churchkit check` says if ChurchKit's own text has changed since, so that the agent can compare the two.

## What isn't an agent task

Things people ask for in a chat. The agent answers those the way it always does, and uses [a tool by itself](tools.md#using-a-tool-by-itself) when it needs one.
