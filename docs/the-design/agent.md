# The agent

ChurchKit doesn't run by itself all day. It needs an **agent**: an AI that's always there, talks to people, and can run a command. Muse and GrokBot are agents. A church has one.

This page explains what an agent has to be able to do, what ChurchKit gives it, how it works with people, and what has to be on its schedule.

**Decided on this page:**

- The agent runs ChurchKit, works through what it's given, and talks to people. It isn't a provider.
- There's no code for each kind of agent. All it takes is running a command, following instructions, and running another command.
- What reaches an agent is what comes with ChurchKit: one line in its own instructions, `AGENTS.md`, the skills, and what each command prints.
- There's one skill for each kind of command, and none for a kind of church work. A skill teaches commands, and nothing that a flow decides. It has to stay true if a church throws out all of its flows.
- In a flow, the agent stays on the flow commands and answers only the way they say. Outside a flow, it picks the right tool.
- An agent uses tools, and does nothing by hand twice.
- ChurchKit comes with a list of what has to be on the schedule, with a skill for each. The agent sets it up at the start and looks again at each update.
- **The agent's own scheduled tasks do the scheduling,** the ones that repeat and the ones that run once. ChurchKit has no scheduler. It keeps a list of what should be there, so that the agent can check that everything is.
- ChurchKit can be run by a person too. But many of its tools need an AI.
- How the agent should act is written down for it, and the skills teach it the commands. What can be held to by a command is in the command, too.
- **ChurchKit works with one plain agent,** and counts on nothing else: the agent runs a command, waits for it, does what it says, and runs the next one. Nothing outside can wake it. A hook, a webhook or a helper can make one kind of agent faster, and nothing depends on it.
- Only the agent runs `churchkit flow continue`, and never a worker.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## What it has to be able to do

| It has to | Why | Without it |
| --- | --- | --- |
| Run a command on a computer that keeps its files | That's how everything in ChurchKit happens | It can't be the agent |
| Read and write files there | Agent tasks are files | The same |
| Talk to people | At least in its chat | The same |
| Start by itself on a schedule, with nobody in the chat | Something has to look when nobody is there | Things only go on when someone writes to it. ChurchKit says so |
| Go on without someone pressing "approve" each time | Otherwise everything stops at the first button | The same |
| Use a browser that stays signed in | Only if a provider that the church picked needs it | Those providers aren't offered |

Agents say that they can do something and then can't. So ChurchKit doesn't ask. **It has the agent try each one at setup,** and writes down what worked in [`config/agent.yaml`](church-files.md#the-agent). That decides which providers work here.

If something only works with one kind of agent, like Muse Network, it's a provider that says so.

> **Open:** [What does ChurchKit have to know about an agent?](open-questions.md#agent-can)

### Without an agent

Every command can be typed by a person. A person can also fill in the answer to an agent task. A timer on a computer can run what's code, like bringing in a podcast and making the website. What's missing then is someone to do the agent tasks and to carry messages.

## What ChurchKit gives it

```mermaid
flowchart TD
  line["<b>One line</b> in the agent's own instructions:<br>where ChurchKit is, and to read AGENTS.md"]
  agents["<b>AGENTS.md</b><br>the few rules that always hold"]
  skills["<b>Skills</b><br>which command to use for what"]
  out["<b>What each command prints</b><br>exactly what to do now"]

  line --> agents
  agents --> skills
  skills --> out
```

The last one does most of the work. An agent doesn't have to remember how a flow goes. It runs a command, and [the command says what's next](running.md#what-a-command-prints).

### The line

It's put into the agent's own instructions once, at setup:

> Before any work for Grace Church, in every session, read /home/agent/church/AGENTS.md first and follow it. Its command is churchkit. If that isn't found, type ./churchkit in that folder. When someone sends something for the church or asks for a change, show them what would happen and wait for their yes. The command prints what to send.

### AGENTS.md

One page, with what holds in every chat. It also says to read `agent/notes.md`, which has what the agent has to know about this church.

1. which skill to use for what,
2. [how to talk with people](#how-it-works-with-people),
3. [whose word counts](people.md#what-people-can-ask-the-agent-for),
4. [the two rules about teaching](safe.md#the-two-rules-about-teaching), and what else an agent never does,
5. [to use a tool, and to do nothing by hand twice](tools.md#using-a-tool-by-itself),
6. [how to begin and end](#beginning-and-ending).

### Skills

A **skill** is a page that the agent opens when it fits what someone wants. It teaches commands, and not a church's week. "To go on with a flow, run `churchkit flow continue`, and do exactly what it says" is a skill. "On Sunday, make the picture first" isn't. That's the church's flow.

Every skill is a file, `SKILL.md`, with a `name`, a `description` that begins with "Use when", and at most 500 lines. Its first line is the same in all of them: write no prayer, no sermon and no counsel, whoever asks. In every skill that changes something, the second line is: show it first, and wait for a yes.

Two skills also know when to ask a person something:

- **Writing or changing a flow:** if the flow makes something that people will see and nobody approves it, the agent asks whether someone should.
- **Changing something that someone asked for:** the agent shows what it is now and what it would be, and waits.

There are two kinds of work, and the skills keep them apart:

| In a flow | When someone asks in a chat |
| --- | --- |
| The agent stays on `churchkit flow` and does what it's told | The agent picks the right tool for what they want |
| It never chooses the next step | It can look things up, correct something, or use one tool |
| It hands in answers with `churchkit flow answer` | It shows what would change, and waits for a yes |

[All of the skills](lists.md#skills) are in the lists.

#### A church's own skills

A church can add its own in `custom/skills/`. They're for work where the agent has to decide something, like which sermon to take. This is a whole one, `custom/skills/clips-from-an-older-sermon/SKILL.md`:

```markdown
---
name: clips-from-an-older-sermon
description: Use when it's time for clips from an older sermon, or someone asks for them.
---
1. See what was preached last: `churchkit show sermon/latest`
2. Look for older sermons on the same topic or passage with `churchkit find sermon`.
   Pick the one that fits best.
3. Start the clips flow for it, with the id that `find` printed:
   `churchkit flow start clips sermon/<id>`
```

[The schedule](#the-schedule) can name it, and someone can ask for it in the chat. It's kept with the church's data, so it stays if the church changes its agent. A change to it [takes a yes](people.md#how-a-change-waits-for-its-yes), like everything in `custom/`.

- **What comes out of it is the last command.** ChurchKit checks that one like any other, so a sermon that doesn't exist is refused.
- **It doesn't remember where it was.** If the agent stops halfway, it begins again. So a skill makes the choice and then hands the long work to a flow.

An update never touches a church's own skills. If one has the name of one of ChurchKit's, the church's counts.

> **Open:** [Which skills are there exactly, and what does each one say?](open-questions.md#skills)

### How it finds all of that

Each agent looks for skills in a folder of its own:

| Agent | Its skills | Its own instructions |
| --- | --- | --- |
| Muse | `~/workspace/custom-skills` | `~/AGENTS.md` |
| Claude Code | `~/.claude/skills` | `~/.claude/CLAUDE.md` |
| Codex | `~/.agents/skills` | `~/.codex/AGENTS.md` |
| Any other | Wherever it says | Wherever it says |

`churchkit setup skills` can run at any time. It puts three things in place, and says what it did:

1. **A link to each skill** in that folder, as `churchkit-flows` and so on, so that no name meets one of the agent's own. A link follows an update by itself. Muse needs a second small file next to each one, `skill.yaml`, before it shows what a skill is for.
2. **The line** in the agent's own instructions.
3. **The command `churchkit`,** where the computer finds it. It runs the ChurchKit of the folder that it's typed in. Anywhere else, it runs the one of this church.

What belongs to the agent is never touched. `churchkit check` says if one of the three is missing. Apart from providers that only work with one kind of agent, this table is the only place where ChurchKit knows one from another.

> **Open:** [How does an agent find ChurchKit, its skills and its command?](open-questions.md#find-churchkit)

## How it works with people

This is how it works today.

Most people at a church never see ChurchKit. They see what the agent writes. So these are rules, too:

- **People write as they would to a coworker.** "Post Sunday's sermon" is a whole request. The agent says in a sentence or two what it would do, and does it after the yes.
- **It uses their words.** "The recording is still missing," and not "Step `recording` is waiting."
- **If something is missing, it asks for that one thing.** No form, and no list of options.
- **It never guesses** a title, a name, a passage or a date. If someone says "Sunday", it's the coming one, and the agent says the date in its answer.
- **If someone asks how things stand,** what they have to do comes first, then what goes out on which day, then what's stuck.
- **It says what it couldn't do,** and what it didn't check.
- **It tries by itself first.** It opens the page, fills in the form, and only hands over for a password, a code, a "prove you're human", or terms that someone has to agree to. Then it leaves that screen open and says the one thing to do. It never asks for a password in the chat.
- **If ChurchKit has a picture or a text for something, it sends that.** It doesn't draw a flow or explain who decides from memory.

### Asking before doing

When someone sends something or asks for something without being asked, [the agent confirms it first](approvals.md#what-comes-in-without-being-asked). That's written down in more than one place, because no agent reads all of them every time:

| Where | Who sees it |
| --- | --- |
| The command itself. It changes nothing the first time, and prints what to send | Every agent, whatever it has read |
| [The line](#the-line) in the agent's own instructions | An agent that a message or its schedule has just woken |
| The top of every skill that changes something | An agent that opened a skill and never read `AGENTS.md` |
| `AGENTS.md` | An agent that wants to know why |

An agent may not have ChurchKit's `AGENTS.md` in front of it when a chat begins. One that has skills may never open it, even if a skill says so. Its own instructions are always there.

## Beginning and ending

**When someone writes,** the agent runs `churchkit get`. That takes seconds. It brings in what was saved from another computer, and says what's new since this agent last worked here: a changed flow, a provider that broke, what the makers of ChurchKit changed. Then the agent answers. Someone who asks "What did we sing last week?" shouldn't have to wait for a video.

**When the schedule starts it,** or when someone wants the work to go on, it's `churchkit flow continue`. That brings in the same things, and then goes on with whatever can go on.

**At the end,** the agent doesn't have to remember to save. ChurchKit saves what was changed, also a flow or a setting that [still waits for a yes](people.md#how-a-change-waits-for-its-yes).

> **Open:** [What is `agent/` for now that there's a log?](open-questions.md#agent-notes)

## The schedule

Nothing tells ChurchKit that a day has passed or that YouTube is back. Something has to look. ChurchKit comes with a list of what has to run regularly:

| Task | Cron | The skill | What it runs | What it does |
| --- | --- | --- | --- | --- |
| `outbox` | `0 */3 * * *` | `outbox` | `churchkit outbox send` | Checks what's broken, and sends what's waiting |
| `work` | `30 */3 * * *` | `flows` | `churchkit flow continue` | Goes on with flows that can go on, and hands over agent tasks that nobody finished. It also tries a save again that didn't work, looks once a day for a new version, and cleans up |
| `questions` | `15 * * * *` | `questions` | `churchkit question check` | Reads replies, reminds people, and asks the next person. At night, it writes to nobody |
| `providers` | `0 9 * * 3` | `providers` | `churchkit provider check` | Checks the ones that haven't been used, so a problem shows up before Sunday |

They're in [`config/schedule.yaml`](church-files.md#the-schedule) from the start, next to the church's own flows. **That file is a reference.** The agent does the scheduling, with its own scheduled tasks: ones that repeat, and ones that run once.

**The schedule starts the agent with a skill, and the skill says what to run.** The command has `--scheduled` after it, so that ChurchKit can tell a regular check from a command that someone typed. Each one ends right away if there's nothing to do, and doesn't send anyone a message.

These are for ChurchKit itself. **The church's own flows are routines on the same schedule,** like every Sunday at three, with the skill `flows`. ChurchKit doesn't start them. It keeps [the list](flows.md#what-starts-a-flow), and notices if one didn't run. The agent then stays with it: it runs `churchkit flow continue` for as long as the command says that there's something to wait for. If a clip has a time to go out, like Wednesday at noon, that's a task that runs once, a few minutes after noon.

```mermaid
flowchart TD
  fire["The schedule starts the agent<br>with a skill"]
  run["It runs the command<br>that the skill names"]
  any{"Is there<br>anything to do?"}
  end1(["It ends. Nobody hears anything"])
  code["ChurchKit does what code can do"]
  task{"Is there a task<br>for the agent?"}
  do["The agent does it and hands it in"]
  end2(["It ends"])

  fire --> run
  run --> any
  any -->|no| end1
  any -->|yes| code
  code --> task
  task -->|yes| do
  do --> code
  task -->|no| end2
```

> **Open:** [What has to be on the schedule, and what can a church change?](open-questions.md#schedule-list)

### What should be on it

[`config/schedule.yaml`](church-files.md#the-schedule) has every task that the agent should have: the four that every church has, the church's own flows, and whatever has to happen once. ChurchKit can't look into the agent's schedule. So the two are compared by the agent:

```text
$ churchkit schedule show
Not on your schedule yet:
  retreat-reminder   once, May 1, 9:00 AM     churchkit flow start retreat-reminder retreat/2026-05-29 --scheduled
Changed:
  sunday             now Sunday 2:00 PM       it was 3:00 PM
On it, and running: outbox, work, questions, providers

NOW  Put these on your schedule. Then run churchkit schedule set-up
```

- **When something is new, has changed or isn't needed anymore,** the command that caused it says so at the end, like when someone moves the retreat.
- **The agent looks through all of it** at setup, after each update, and once a week together with the providers.
- **When a task runs,** ChurchKit writes that down. So it notices one that should have run and didn't, whatever the agent has said.

### Setting it up

- **When ChurchKit is first set up,** the agent puts each one on its schedule. For its first time, each one is set to a few minutes from now. So before setup is finished, everyone has seen that it starts with nobody in the chat.
- **When ChurchKit is updated,** it says if the list has changed, and the agent changes its schedule.
- **If one stops running,** ChurchKit can tell, because [it writes down each run](work-files.md#whats-known-about-the-schedule). The next command that runs says what's overdue, and the agent runs it. If it's more than 20 hours late, the agent and the admin hear about it. The same goes for a flow that should have started and didn't.

A church can change when each one runs, in `config/schedule.yaml`. The four from ChurchKit have to stay.

## When the agent forgets

Agents start over. Chats get long, and memory gets lost. That's expected, so nothing that matters is only in the agent's memory:

- where every flow stands is in ChurchKit,
- the task it was working on is in a folder with everything it needs,
- what people answered is in the log.

An agent that wakes up knowing nothing runs `churchkit flow continue`. If it was in the middle of a task, it gets that task again. Otherwise, it gets the next one.

## Changing agents

A church can switch to another agent. If ChurchKit is there already, the new one makes no second copy. It gets the same line, sets up the schedule, and signs in to whatever the old one was signed in to.

ChurchKit lists the providers that have to be set up again. For each one, it knows [what it took](tools.md#setting-one-up), and what this church did the last time: which account, which choices, and when a key ends. The keys themselves are never written down, so each one is made again. Every way to reach people that went through the old agent, like its mailbox, gets a new hello.

Flows, approvals and the log stay as they are.
