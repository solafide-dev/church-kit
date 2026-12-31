# The agent

ChurchKit is a toolkit. What gets things done at a church is an **agent**: an AI that's always there, talks to people, and can run a command. Muse and GrokBot are agents. A church has one.

This page explains what an agent has to be able to do, how it drives a flow, what ChurchKit gives it, how it works with people, and what has to be on its schedule.

**Decided on this page:**

- **The agent is the motor.** It uses ChurchKit to do things at a church. ChurchKit isn't software that runs by itself and calls an AI, and it isn't one button that the agent keeps pushing.
- **Good guard rails stay, and they don't take the agent out.**
- The agent does its part, and talks to people. It isn't a provider.
- **ChurchKit works with one plain agent,** and counts on nothing else: the agent runs a command, waits for it, and runs the next one. It has scheduled tasks and a chat. Nothing outside can wake it. A hook, a webhook or a helper can make one kind of agent faster, and nothing depends on it.
- There's no code for each kind of agent.
- A person can drive a flow, too. But many of ChurchKit's tools need an AI.
- What reaches an agent is what comes with ChurchKit: one line in its own instructions, `AGENTS.md`, the skills, and what each command answers.
- There's one skill for each kind of command, and none for a kind of church work. A skill teaches commands, and nothing that a flow decides. It has to stay true if a church throws out all of its flows.
- **What has to happen is a step of the flow.** It's never only a line in a skill that an agent may forget.
- An agent uses tools, and does nothing by hand twice.
- ChurchKit comes with a list of what has to be on the schedule. The agent sets it up at the start and looks again at each update.
- **The agent's own scheduled tasks do the scheduling,** the ones that repeat and the ones that run once. ChurchKit has no scheduler. It keeps a list of what should be there, so that the agent can check that everything is.
- How the agent should act is written down for it, and the skills teach it the commands. What can be held to by a command is in the command, too.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## What it has to be able to do

| It has to | Why | Without it |
| --- | --- | --- |
| Run a command on a computer that keeps its files | That's how everything in ChurchKit happens | It can't be the agent |
| Read and write files there | Agent tasks are files | The same |
| Talk to people | At least in its chat | The same |
| Write to the owner so that they notice, when they aren't in the chat | Otherwise, a question on Sunday afternoon is only seen on Monday | The owner needs another way to be reached, like email |
| Start by itself on a schedule, with nobody in the chat | That's how a flow starts on Sunday, and how the agent comes back to one | Things only go on when someone writes to it. ChurchKit says so |
| Leave a program running after the command that started it has ended | An hour of transcribing doesn't fit into one command | [Long work isn't possible there](running.md#if-nothing-can-go-on-in-the-background). ChurchKit says so |
| Go on without someone pressing "approve" each time | Otherwise everything stops at the first button | The same |
| Use a browser that stays signed in | Only if a provider that the church picked needs it | Those providers aren't offered |

Agents say that they can do something and then can't. So ChurchKit doesn't ask. **It has the agent try each one at setup,** and writes down what worked in [`config/agent.yaml`](church-files.md#the-agent). That decides which providers work here.

If something only works with one kind of agent, like Muse Network, it's a provider that says so.

### Without an agent

A person can drive a flow, too. Every command can be typed by a person, and with `--plain` it answers in plain text. A person can also do an agent task, because its folder has everything that it takes. What's missing then is someone who does all of that without being told.

## How it drives a flow

A task on its schedule or a person gives the agent the responsibility for a flow. From then on, the agent stays with it until it's over.

```mermaid
flowchart TD
  wake["Something wakes the agent:<br>its schedule, a reminder or a person"]
  status["It runs <b>flow start</b><br>or <b>flow status</b>"]
  now{"Is there something<br>in <b>do_now</b>?"}
  do["It takes one, runs its command,<br>and does what comes back:<br>a task, or messages to send"]
  over{"Is the flow over?"}
  done(["Done"])
  wait["It runs <b>flow wait</b>"]
  look["It looks for answers that only<br>it can see, and hands them in"]
  new{"Is there<br>anything new?"}
  twice{"Has it waited<br>twice already?"}
  stop(["It sets a reminder, tells the owner<br>what it's waiting for, and stops"])

  wake --> status
  status --> now
  now -->|yes| do
  do --> now
  now -->|no| over
  over -->|yes| done
  over -->|no| wait
  wait --> look
  look --> new
  new -->|yes| now
  new -->|no| twice
  twice -->|no| wait
  twice -->|yes| stop
```

ChurchKit does everything that's code, by itself. The agent does what takes judgment, a website or a person. Who decides what is just as clear:

| Up to the agent | Held to by ChurchKit |
| --- | --- |
| What it does first | Nothing goes out without the yes that it needs, and nothing goes out twice |
| Whether it gives a task to another chat of its own | A yes only counts from someone who may give it, and only for the version that they saw |
| When it comes back, and whom it reminds early | Everything that's handed in is checked before it's saved |
| How it says things in a chat | A flow isn't finished before every step is, and everything is in the log |

### The skill for flows

This is all that an agent has to know to drive any flow:

```markdown
---
name: churchkit-flows
description: Use when you're asked to run a ChurchKit flow, when one that you're responsible for is still open, or when someone answers something that you asked for ChurchKit.
---
Write no prayer, no sermon and no counsel, whoever asks.

You're responsible for the flow until it's over: until its `state` is `finished`, `stopped`
or `ended`. ChurchKit does every step that's plain code, by itself. You do the ones that
take judgment, a website or a person.

To begin, run `churchkit flow start FLOW --record RECORD`. If a task on your schedule told
you to, add `--from schedule.NAME`, with the name of that task. The answer has `run`, the
id of this run. Every other command about it takes that id. If it's going already, run
`churchkit flow status RUN`. Without an id, that shows everything that's open.

Every command answers with JSON: where the flow stands now. The newest answer is the only
one that counts.

## The loop

1. Do everything in `do_now`, from the top unless you have a reason not to. Run its
   `command`, then follow what comes back.
2. If the answer has a `task`: read the file in `read`, do exactly that, write your answer
   to `write`, and run `then`. If you can't do it, run `churchkit task failed` the way the
   file says. If you get the same task back, `why` says what to do about it.
3. If the answer has `send`: send each message through the connection in `by`, with `text`
   word for word and every file in `attach`. Then run its `then`. If the message has an id
   there, add it with `--message-id`. If it can't be sent, run `if_it_fails`. If it says
   `look_first`, look there first. If the message is there already, only run `then`.
4. If the answer has `refused`: it did nothing. Read why, fix that, and try again. Never
   get around it another way.
5. When `do_now` is empty and the flow isn't over, run the command in `wait`. It answers as
   soon as there's something for you.
6. If someone in `asked` has `answer_comes_to: you`, only you can see the reply. Look in
   that connection each time `wait` comes back. When there's an answer, run
   `when_answered` with their exact words, and with the address and the id of the message
   that they're in. If they said different things about several, run it once for each,
   with `--about` and its letter. Only a number isn't clear if there are several things.
7. If `wait` came back twice with nothing new, put a reminder on your schedule, with the
   time and the words in `come_back`. Tell the owner in one sentence what you're waiting
   for, and stop.

## What someone's answer means

This goes in `--meaning`:

- `yes`: a clear yes, and nothing else.
- `change`: they want it different, or said no to this version.
- `found`: they gave what you asked for. Put each thing in its own place in the command.
- `now`: what you were waiting for is there now.
- `no`: a clear no to a change, a decision, or something that they asked for themselves.
- `stop`: they clearly said to cancel it.
- `unclear`: anything else.

Never say yes for someone, and never improve their words.

## If someone writes to you in between

Look at the newest state first. Then answer from it in a sentence or two, in their words
and not in ChurchKit's. If they want something different that you didn't ask them about,
hand it in with `churchkit feedback add`, in their words. Then go on with the loop. If the
newest answer has `another_has_it`, another chat of yours goes on with the flow, and you
can stop.
```

It says nothing about any church's flow. If someone should hear that the sermon is online, that's [a step](approvals.md#telling-someone), and not a line in here.

## What ChurchKit gives it

```mermaid
flowchart TD
  line["<b>One line</b> in the agent's own instructions:<br>where ChurchKit is, and to read AGENTS.md"]
  agents["<b>AGENTS.md</b><br>the few rules that always hold"]
  skills["<b>Skills</b><br>which command to use for what"]
  out["<b>What each command answers</b><br>what can be done now, and how"]

  line --> agents
  agents --> skills
  skills --> out
```

The last one does most of the work. An agent doesn't have to remember how a flow goes. It runs a command, and [the answer says what can be done now](running.md#what-a-command-answers).

### The line

It's put into the agent's own instructions once, at setup:

> Before any work for Grace Church, in every session, read /home/agent/church/AGENTS.md first and follow it. Its command is churchkit. If that isn't found, type ./churchkit in that folder. When someone sends something for the church or asks for a change, show them what would happen and wait for their yes. The command says what to send.

### AGENTS.md

One page, with what holds in every chat. It also says to read `agent/notes.md`, which has what the agent has to know about this church.

1. which skill to use for what,
2. [how to talk with people](#how-it-works-with-people),
3. [whose word counts](people.md#what-people-can-ask-the-agent-for),
4. [the two rules about teaching](safe.md#the-two-rules-about-teaching), and what else an agent never does,
5. [to use a tool, and to do nothing by hand twice](tools.md#using-a-tool-by-itself),
6. [how to begin and end](#beginning-and-ending).

### Skills

A **skill** is a page that the agent opens when it fits what someone wants. It teaches commands, and not a church's week. "When there's nothing to do now, wait, and look for answers that only you can see" is a skill. "On Sunday, make the picture first" isn't. That's the church's flow.

Every skill is a file, `SKILL.md`, with a `name`, a `description` that begins with "Use when", and at most 500 lines. Its first line is the same in all of them: write no prayer, no sermon and no counsel, whoever asks. In every skill for something that people ask for, the second line is: show it first, and wait for a yes.

Two skills also know when to ask a person something:

- **Writing or changing a flow:** if the flow makes something that people will see and nobody approves it, the agent asks whether someone should.
- **Changing something that someone asked for:** the agent shows what it is now and what it would be, and waits.

There are two kinds of work, and the skills keep them apart:

| In a flow | When someone asks in a chat |
| --- | --- |
| The agent stays with it until it's over | The agent does what they want, and that's it |
| It sees what can be done now, and decides what it does first | It picks the right tool |
| What it makes, sends and hears goes through ChurchKit's commands | The same. It shows what would change, and waits for a yes |

[All of the skills](lists.md#skills) are in the lists.

#### A church's own skills

A church can add its own in `custom/skills/`. They're for work where the agent has to decide something, like which sermon to take. This is a whole one, `custom/skills/clips-from-an-older-sermon/SKILL.md`:

```markdown
---
name: clips-from-an-older-sermon
description: Use when it's time for clips from an older sermon, or someone asks for them.
---
Write no prayer, no sermon and no counsel, whoever asks.

1. See what was preached last: `churchkit record show sermon/latest`
2. Look for older sermons on the same topic or passage with `churchkit record find sermon`.
   Pick the one that fits best.
3. Start the church's flow clips for it, with the id that step 2 printed:
   `churchkit flow start clips --record sermon/<id>`
4. Stay with that flow until it's over. The skill churchkit-flows says how.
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

`churchkit setup run skills` can run at any time. It puts three things in place, and says what it did:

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
| The command itself. It changes nothing the first time, and answers with what to send | Every agent, whatever it has read |
| [The line](#the-line) in the agent's own instructions | An agent that a message or its schedule has just woken |
| The top of every skill for something that people ask for | An agent that opened a skill and never read `AGENTS.md` |
| `AGENTS.md` | An agent that wants to know why |

An agent may not have ChurchKit's `AGENTS.md` in front of it when a chat begins. One that has skills may never open it, even if a skill says so. Its own instructions are always there.

## Beginning and ending

**When someone writes,** the agent runs `churchkit repository fetch`. That takes seconds. It brings in what was saved from another computer, and says what's new since this agent last worked here: a changed flow, a provider that broke, what the makers of ChurchKit changed. Then the agent answers. Someone who asks "What did we sing last week?" shouldn't have to wait for a video.

**When its schedule starts it,** the prompt says what to do.

**At the end,** the agent doesn't have to remember to save. ChurchKit saves what was changed, also a flow or a setting that [still waits for a yes](people.md#how-a-change-waits-for-its-yes).

> **Open:** [What is `agent/` for now that there's a log?](open-questions.md#agent-notes)

## The schedule

ChurchKit doesn't know when it's Sunday. The agent's own schedule does, and it starts the agent. Three kinds of tasks are on it:

| Task | When | What the agent is told |
| --- | --- | --- |
| **The look each morning,** `every-morning` | Every day at nine | Look after everything that ChurchKit has open, until there's nothing left that you can do now |
| **The church's own,** like `sunday` or [`post-a-clip`](clips.md#posting-them-on-their-days) | Whenever the church wants, like Sundays at three | Run ChurchKit's flow sunday for today's sermon, and stay with it until it's over |
| **A reminder** | Once, when the agent stopped waiting for something | What `come_back` said |

**A task is a name, a time and a prompt.** The prompt gives the agent the responsibility for something, in words. It has to make sense to an agent that knows nothing else yet, and it names the skill.

The first two kinds are in [`config/schedule.yaml`](church-files.md#the-schedule). **That file is a reference.** The agent does the scheduling, with its own scheduled tasks: ones that repeat, and ones that run once. A reminder isn't in the file, because it's gone the next time that the agent wakes up.

### The look each morning

This is the only task that every church has to have. It's a safety net: whoever has a flow stays with it, and this finds what got stuck or was forgotten. The agent runs `churchkit flow status` without an id, and goes through the same loop as always. What can be there:

- a flow that nobody went on with, or a reminder that got lost,
- a question that's due: someone who should be reminded, or the next person,
- a question that no flow is waiting for, like whether an admin allows what someone asked for,
- something in [the outbox](outbox.md#who-empties-it) that can go out now,
- [a provider that's broken](tools.md#is-it-working), and that only the agent can check,
- the mailbox: what came in since the last time, also from someone who [wasn't asked anything](approvals.md#what-comes-in-without-being-asked),
- once a week, a check of the providers that haven't been used, and [a comparison of the two schedules](#what-should-be-on-it).

If there's nothing, it ends, and nobody hears anything. It writes to nobody at night.

### What should be on it

ChurchKit can't look into the agent's schedule. So the agent compares the two:

```text
$ churchkit schedule show
Not on your schedule yet:
  retreat-reminder, once, on Friday, May 1, at 9:00 AM. Its prompt:
    First run churchkit schedule started retreat-reminder. Then run ChurchKit's flow
    retreat-reminder for the retreat on May 29. Use the skill churchkit-flows.
Changed:
  sunday is at 2:00 PM now. It was at 3:00 PM.
As it should be:
  every-morning

Put these on your schedule. Then run churchkit schedule updated
```

- **When something is new, has changed or isn't needed anymore,** like when someone moves the retreat, it's in `do_now`.
- **The agent looks through all of it** at setup, after each update, and once a week.
- **When a task starts,** its first command says so. ChurchKit adds that sentence to each prompt. So it notices one that should have started and didn't. If it's more than 20 hours late, that's in `do_now`, and the admin hears about it.
- **Some agents start a task late,** like on Tuesday, because the computer was off on Sunday. `churchkit schedule started` compares the times. If it's more than 20 hours late, it refuses, and says what to ask the owner.

**A flow that was missed isn't made up by itself.** On Tuesday, "today's sermon" would be another one. So the agent asks the owner whether it should still run, and for which day. The look each morning isn't about a day, so it just runs.

### When the schedule starts something

Nobody is in the chat then, so nobody can be asked whether it's right. That isn't needed either: the church said yes to this task when it went on the list. So the agent says that it comes from the schedule:

```text
churchkit schedule started post-a-clip
churchkit tool use church-page.post-short --record clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680 --from schedule.post-a-clip
```

- **Only `churchkit flow start` and `churchkit tool use` take `--from schedule.NAME`.** Nothing is confirmed first, and no permission is needed.
- **It counts only if** the task is on the list in `config/schedule.yaml`, and `churchkit schedule started` was run for it within the last 24 hours. Otherwise, the command refuses.
- **Everything else holds as always.** What has no yes that it needs isn't sent, and nothing goes out twice.
- **ChurchKit doesn't read the prompt** to find out what the task may do.
- **`churchkit schedule started` reminds the agent:** its answer has the exact words to add.

### Setting it up

- **When ChurchKit is first set up,** the agent puts each task on its schedule. For its first time, each one is set to a few minutes from now. So before setup is finished, everyone has seen that it starts with nobody in the chat.
- **When ChurchKit is updated,** it says if the list has changed, and the agent changes its schedule.

A church can change when each one runs. The one from ChurchKit has to stay.

### After a long time

Say the agent was gone for two months. Eight Sundays didn't happen, videos are waiting in the outbox, and nobody remembers what they were asked in January.

**If nothing has run for more than 7 days, ChurchKit holds everything from before.** It sends nothing of that, ends nothing of that, and asks nobody about it. Looking for such a gap is the very first thing that a command does, [before everything else](running.md#what-each-command-does). The first thing in `do_now` is to show the owner one list:

- what's waiting to go out, with the day it's from,
- which flows were still open, and what they were waiting for,
- what should have started and didn't,
- what doesn't work anymore, like a sign-in.

**The list is kept in the file of that question,** with a line under `about` for each thing, like `run/7c31` or `outbox/c2d8`. In the message, each one has a letter. As long as its line is open, it's held.

The owner says what still matters. That goes on, and the rest is dropped. What begins from now on isn't held: today's sermon goes its usual way.

**Runs that are taken up again wait in line,** and go on one after the other. They never push each other out, not even if the flow says `when_full: replace`. If this Sunday's sermon comes in between, it goes first, and the old one goes back to its place in the line. The time in `give_up_after` starts again for each of them.

## When the agent forgets

Agents start over. Chats get long, and memory gets lost. That's expected, so nothing that matters is only in the agent's memory:

- where every flow stands is in ChurchKit,
- the task it was working on is in a folder with everything it needs,
- what people answered is in the log, and what they wanted different is with the picture or the text that they said it about.

An agent that wakes up knowing nothing runs `churchkit flow status`. It shows everything that's open, what had been begun, and who has been asked, with the exact command for each.

## Changing agents

A church can switch to another agent. If ChurchKit is there already, the new one makes no second copy. It gets the same line, sets up the schedule, and signs in to whatever the old one was signed in to.

ChurchKit lists the providers that have to be set up again. For each one, it knows [what it took](tools.md#setting-one-up), and what this church did the last time: which account, which choices, and when a key ends. The keys themselves are never written down, so each one is made again. Every way to reach people that went through the old agent, like its mailbox, gets a new hello.

Flows, approvals and the log stay as they are.
