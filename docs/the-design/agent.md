# The agent

ChurchKit doesn't run by itself all day. It needs an **agent**: an AI that's always there, talks to people, and can run a command. Muse and GrokBot are agents. A church has one.

This page explains what an agent has to be able to do, what ChurchKit gives it, how it works with people, and what has to be on its schedule.

## What it has to be able to do

| It has to | Why |
| --- | --- |
| Run a command on a computer that keeps its files | That's how everything in ChurchKit happens |
| Read and write files there | Agent tasks are files |
| Start by itself on a schedule, with nobody in the chat | Something has to look when nobody is there |
| Go on without someone pressing "approve" each time | Otherwise everything stops at the first button |
| Talk to people | At least in its chat |
| Use a browser that stays signed in | Only if a provider that the church picked needs it |

Agents say that they can do something and then can't. So ChurchKit doesn't ask. **It has the agent try each one at setup,** and writes down what worked in [`config/agent.yaml`](church-files.md#the-agent). That decides which providers work here.

Nothing in ChurchKit is written for one kind of agent. If something only works with one, like Muse Network, it's a provider that says so.

> **Open:** [What does ChurchKit have to know about an agent?](open-questions.md#agent-can)

### Without an agent

Every command can be typed by a person. A person can also fill in the answer to an agent task. A timer on a computer can run what's code, like bringing in a podcast and making the website. What's missing then is someone to do the agent tasks and to carry messages.

> **Open:** [Can a church use ChurchKit without an agent?](open-questions.md#without-agent)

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

> Before any work for Grace Church, in every session, read /home/agent/church/AGENTS.md first and follow it. Its command is churchkit.

### AGENTS.md

One page, with what holds in every chat:

1. which skill to use for what,
2. [how to talk with people](#how-it-works-with-people),
3. [whose word counts](people.md#what-people-can-ask-the-agent-for),
4. [what an agent never does](safe.md),
5. [how to begin and end](#beginning-and-ending).

### Skills

A **skill** is a page that the agent opens when it fits what someone wants. It teaches commands, and not a church's week. "To go on with a flow, run `churchkit flow continue`, and do exactly what it says" is a skill. "On Sunday, make the picture first" isn't. That's the church's flow. A skill has to stay true if a church throws out all its flows and writes new ones.

Two skills also know when to ask a person something:

- **Writing or changing a flow:** if the flow makes something that people will see and nobody approves it, the agent asks whether someone should.
- **Changing something from a chat:** if people will see it, the agent shows the new version before saving it.

There are two kinds of work, and the skills keep them apart:

| In a flow | When someone asks in a chat |
| --- | --- |
| The agent stays on `churchkit flow` and does what it's told | The agent picks the right tool for what they want |
| It never chooses the next step | It can look things up, correct something, or use one tool |
| It hands in answers with `churchkit flow answer` | The same approvals count |

[All of the skills](lists.md#skills) are in the lists. A church can add its own in `custom/skills/`, for something that this church does in its own way. An update never touches those.

> **Open:** [Which skills are there, and what's in each one?](open-questions.md#skills)

## How it works with people

Most people at a church never see ChurchKit. They see what the agent writes. So these are rules, too:

- **People write as they would to a coworker.** "Post Sunday's sermon" is a whole request. The agent does it, and answers in a sentence or two.
- **It uses their words.** "The recording is still missing," and not "Step `recording` is waiting."
- **If something is missing, it asks for that one thing.** No form, and no list of options.
- **It never guesses** a title, a name, a passage or a date.
- **It says what it couldn't do,** and what it didn't check.
- **It tries by itself first.** It opens the page, fills in the form, and only hands over for a password, a code, a "prove you're human", or terms that someone has to agree to. Then it leaves that screen open and says the one thing to do. It never asks for a password in the chat.
- **If ChurchKit has a picture or a text for something, it sends that.** It doesn't draw a flow or explain who decides from memory.

## Beginning and ending

When a chat begins, or the schedule starts the agent, `churchkit flow continue` does the first part by itself:

1. it brings in what was saved from another computer,
2. it says what's new since someone last worked here: a changed flow, a new version of ChurchKit, a provider that broke,
3. it goes on with whatever can go on.

When something was changed outside a flow, like a setting or a skill, ChurchKit saves it once [the change counts](people.md#how-a-change-waits-for-its-yes). The agent doesn't have to remember to save.

> **Open:** [What is `agent/` for now that there's a log?](open-questions.md#agent-notes)

## The schedule

Nothing tells ChurchKit that a day has passed or that YouTube is back. Something has to look. ChurchKit comes with a list of what has to run regularly:

| What | How often | What it runs | What it does |
| --- | --- | --- | --- |
| **Outbox** | Every 3 hours | `churchkit outbox send` | Sends what's waiting |
| **Open work** | Every 3 hours | `churchkit flow continue` | Goes on with flows that can go on, and hands over agent tasks that nobody finished |
| **Open questions** | Every hour, during the day | `churchkit question check` | Reads replies, reminds people, and asks the next person |
| **Providers** | Once a week | `churchkit provider check` | Checks the ones that haven't been used, so a problem shows up before Sunday |

Each one ends right away if there's nothing to do, and doesn't send anyone a message.

These are for ChurchKit itself. When a flow starts is up to the church, like every Sunday at three, and that goes on the agent's schedule too. If a sermon has a time to go out, like Wednesday at noon, something has to run soon after that. ChurchKit says so when the time is set.

```mermaid
flowchart TD
  fire["The schedule wakes the agent"]
  run["It runs the command from the list"]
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

> **Open:** [How many tries, how long, how often?](open-questions.md#numbers)

### Setting it up

- **When ChurchKit is first set up,** the agent puts each one on its schedule. Each one is started once by the schedule, with nobody in the chat, before setup is finished.
- **When ChurchKit is updated,** it says if the list has changed, and the agent changes its schedule.
- **If one stops running,** ChurchKit can tell, because [it writes down each run](work-files.md#the-schedule-when-each-one-ran). The next time anything runs, it tells the agent and the admin. The same goes for a flow that should have started and didn't.

A church can change how often each one runs. It can't leave one out.

## When the agent forgets

Agents start over. Chats get long, and memory gets lost. That's expected, so nothing that matters is only in the agent's memory:

- where every flow stands is in ChurchKit,
- the task it was working on is in a folder with everything it needs,
- what people answered is in the log.

An agent that wakes up knowing nothing runs `churchkit flow continue`. If it was in the middle of a task, it gets that task again. Otherwise, it gets the next one.

## Changing agents

A church can switch to another agent. The new one gets the same line, sets up the schedule, and signs in to whatever the old one was signed in to.

ChurchKit lists the providers that have to be set up again. For each one, it knows [what it took](tools.md#setting-one-up), and what this church did the last time: which account, which choices, and when a key ends. The keys themselves are never written down, so each one is made again.

Flows, approvals and the log stay as they are.
