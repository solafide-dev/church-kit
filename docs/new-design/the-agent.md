# The agent and its schedule

ChurchKit doesn't run by itself all day. It needs an agent: an AI that's always there, talks to people, and can run a command. Muse and GrokBot are agents.

This page explains what an agent needs, what ChurchKit gives it, and what has to be on its schedule.

## What an agent has to be able to do

| It has to | Why |
| --- | --- |
| Run a command on a computer that keeps its files | That's how everything in ChurchKit happens |
| Read and write files there | Agent tasks are files |
| Start by itself on a schedule | Something has to look when nobody is in the chat |
| Talk to people | At least in its chat |
| Use a browser that stays signed in | Only if a provider that the church picked needs it |

There's nothing in ChurchKit that's written for one kind of agent. If something only works with one, like Muse Network, it's a provider that says so.

## What ChurchKit gives it

```mermaid
flowchart TD
  line["<b>One line</b> in the agent's own instructions:<br>where ChurchKit is, and to read AGENTS.md"]
  agents["<b>AGENTS.md</b><br>what ChurchKit is, and how to work with it"]
  skills["<b>Skills</b><br>which command to use for what"]
  out["<b>What each command prints</b><br>exactly what to do now"]

  line --> agents
  agents --> skills
  skills --> out
```

The last one does most of the work. An agent doesn't have to remember how a flow goes. It runs a command, and the command says what's next.

**A skill teaches commands, not a church's week.** "To go on with a flow, run `churchkit flow continue`, and do exactly what it says" is a skill. "On Sunday, make the picture first" isn't. That's
the church's flow. A skill has to stay true if a church throws out all its flows and writes new ones.

Two skills also know when to ask a person something:

- **Writing or changing a flow:** if the flow makes something that people will see and nobody approves it, the agent asks whether someone should.
- **Changing something from a chat:** if people will see it, the agent shows the new version before saving it.

They only ask. What the church answers is in its flows.

There are two kinds of work, and the skills keep them apart:

| In a flow | When someone asks in a chat |
| --- | --- |
| The agent stays on `churchkit flow` and does what it's told | The agent picks the right tool for what they want |
| It never chooses the next step | It can look things up, correct something, or use one tool |
| It hands in answers with `churchkit flow answer` | The same approvals apply |

## What has to be on its schedule

Nothing tells ChurchKit that a day has passed or that YouTube is back. Something has to look. ChurchKit comes with a list of what has to run regularly:

| What | How often | What it does |
| --- | --- | --- |
| **Outbox** | A few times a day | Sends what's waiting |
| **Open work** | A few times a day | Goes on with flows that can go on, and hands over agent tasks that nobody finished |
| **Open questions** | A few times a day | Reads replies, sends reminders, and asks the next person |
| **Providers** | Once a week | Checks the ones that haven't been used, so a problem shows up before Sunday |

They can all run together. Each one ends right away if there's nothing to do, and doesn't send anyone a message.

These are for ChurchKit itself. When a flow starts is up to the church, like every Sunday at three, and that goes on the agent's schedule too.

```mermaid
flowchart TD
  fire["The schedule wakes the agent"]
  run["It runs the command from the skill"]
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

### Setting it up

- **When ChurchKit is first set up,** the agent puts each one on its schedule. Setup isn't finished until each one has run once by itself, with nobody in the chat.
- **When ChurchKit is updated,** it says if the list has changed, and the agent changes its schedule.
- **If one stops running,** ChurchKit can tell, because it writes down each run. The next time anything runs, it tells the agent and the admin.

A church can change how often each one runs. It can't leave one out.

## When the agent forgets

Agents start over. Chats get long, and memory gets lost. That's expected, so nothing that matters is only in the agent's memory:

- where every flow stands is in ChurchKit,
- the task it was working on is in a folder with everything it needs,
- what people answered is in the log.

An agent that wakes up knowing nothing runs `churchkit flow continue`. If it was in the middle of a task, it gets that task again. Otherwise, it gets the next one.

## Changing agents

A church can switch to another agent. The new one gets the same line, sets up the schedule, and signs in to whatever the old one was signed in to. ChurchKit lists the providers that have to be set up again. Flows, approvals and
the log stay as they are.
