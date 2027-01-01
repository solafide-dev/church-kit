# The agent

ChurchKit is a toolkit. What gets things done at a church is an **agent**: an AI that's always there, talks to people, and can run a command. Muse and GrokBot are agents. A church has one.

This page explains what an agent has to be able to do, how it drives a flow, what ChurchKit gives it, how it works with people, and what has to be on its schedule.

**Decided on this page:**

- **The agent is the motor.** It uses ChurchKit to do things at a church. ChurchKit isn't software that runs by itself and calls an AI, and it isn't one button that the agent keeps pushing.
- **Good guard rails stay, and they don't take the agent out.**
- The agent does its part, and talks to people. It isn't a provider.
- **The agent is responsible for a flow.** It sees what needs it now, and decides how it goes about it.
- **It speaks up if something looks wrong,** and can put a flow on hold. What it held itself, it can let go itself.
- **If a name was misheard in a transcript, the agent corrects it by itself,** everywhere that it stands, the summary too, and tells the admins. What had its yes and changed by that needs its yes again.
- It finds its own way, and cleans up after itself.
- **ChurchKit works with one plain agent,** and counts on nothing else: the agent runs a command, waits for it, and runs the next one. It has scheduled tasks and a chat. Nothing outside can wake it. A hook, a webhook or a helper can make one kind of agent faster, and nothing depends on it.
- There's no code for each kind of agent.
- A person can drive a flow, too. But many of ChurchKit's tools need an AI.
- What reaches an agent is what comes with ChurchKit: what setup puts into its own instructions, `AGENTS.md`, the skills, and what each command answers.
- There's one skill for each kind of command, and none for a kind of church work. A skill teaches commands, and nothing that a flow decides. It has to stay true if a church throws out all of its flows.
- The skills are in one shared folder. Where an agent looks somewhere else, that's a link to it.
- **What has to happen is a step of the flow.** It's never only a line in a skill that an agent may forget.
- An agent uses tools, and does nothing by hand twice.
- A few times a day, the agent looks at what's open, so that nothing is left lying.
- ChurchKit comes with a list of what has to be on the schedule. The agent sets it up at the start and looks again at each update.
- **The agent's own scheduled tasks do the scheduling,** the ones that repeat and the ones that run once. ChurchKit has no scheduler. It keeps a list of what should be there, so that the agent can check that everything is.
- How the agent should act is written down for it, and the skills teach it the commands. What can be held to by a command is in the command, too.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- If the agent can't watch for an answer, it decides when to look again.
- That a saved date has no task yet is only noticed for the church's own kinds of record, like a retreat.
- If someone hands in a recording and no flow works on that sermon, the agent starts the flow, and nobody needs a permission for that. If someone stopped that flow for the sermon, the agent asks first.
- After a change of agents, a question that's still open is asked again through the new one.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## What it has to be able to do

| It has to | Why | Without it |
| --- | --- | --- |
| Run a command on a computer that keeps its files | That's how everything in ChurchKit happens | It can't be the agent |
| Read and write files there | Agent tasks are files | The same |
| Talk to people | At least in its chat | The same |
| Write in its main chat so that an admin notices, when nobody is there | Otherwise, a question on Sunday afternoon is only seen on Monday | The admins need another way to be reached, like email |
| Start by itself on a schedule, with nobody in the chat | That's how a flow starts on Sunday, and how the agent comes back to one | Things only go on when someone writes to it. ChurchKit says so |
| Leave a program running after the command that started it has ended | An hour of transcribing doesn't fit into one command | [Long work isn't possible there](running.md#if-nothing-can-go-on-in-the-background). ChurchKit says so |
| Go on without someone pressing "approve" each time | Otherwise everything stops at the first button | The same |
| Use a browser that stays signed in | Only if a provider that the church picked needs it | Those providers aren't offered |

Agents say that they can do something and then can't. So ChurchKit doesn't ask. **It has the agent try each one at setup,** and writes down what worked in [`config/agent.yaml`](church-files.md#the-agent). That decides which providers work here.

If something only works with one kind of agent, like Muse Network, it's a provider that says so.

### Without an agent

A person can drive a flow, too. Every command can be typed by a person, and with `--plain` it answers in plain text. A person can also do an agent task, because its folder has everything that it takes. What's missing then is someone who does all of that without being told.

## How it drives a flow

A task on its schedule or a person gives the agent the responsibility for a flow. From then on, the agent is responsible for it until it's over. That doesn't mean that it waits for it all the time. It does what needs it, and comes back.

```mermaid
flowchart TD
  wake["Something wakes the agent:<br>its schedule, a reminder or a person"]
  status["It runs <b>flow start</b><br>or <b>flow status</b>"]
  now{"Is there something<br>in <b>needs_you</b>?"}
  do["It takes one, runs its command,<br>and does what comes back:<br>a task, messages to send, a sign-in"]
  right{"Does what was made<br>look right?"}
  hold["It says so. If it's wrong enough,<br>it puts the flow <b>on hold</b>"]
  over{"Is the flow over?"}
  done(["Done"])
  wait["It watches for something new,<br>or runs <b>flow wait</b>"]
  look["It looks for answers that only<br>it can see, and hands them in"]
  new{"Is there<br>anything new?"}
  stop(["It decides when to look again,<br>sets a reminder, and stops"])

  wake --> status
  status --> now
  now -->|yes| do
  do --> right
  right -->|yes| now
  right -->|no| hold
  hold --> now
  now -->|no| over
  over -->|yes| done
  over -->|no| wait
  wait --> look
  look --> new
  new -->|yes| now
  new -->|no| stop
  stop -.->|the reminder| wake
```

ChurchKit does everything that's code, by itself, and side by side where it can. The agent does what takes judgment, a website or a person. Who decides what is just as clear:

| Up to the agent | Held to by ChurchKit |
| --- | --- |
| What it does first, and how it gets there | Nothing goes out without the yes that it needs, and nothing goes out twice without an approval |
| Whether it gives a task to another chat of its own | A yes only counts from someone who may give it, and only for the version that they saw |
| When it looks again, and when it brings something up again | Everything that's handed in is checked before it's saved |
| How it says things to people | A flow isn't finished before every step is, and everything is in the log |
| Whether something looks wrong enough to put the flow on hold | While a flow is on hold, nothing of it goes out |

### When something looks wrong

The agent looks at what was made, and not only at whether it's done. If it thinks "I think the transcript is wrong here," it brings that up with the admins, with `churchkit message new --kind noticed`. What it looks at, and what counts as wrong, is up to the agent.

**What the agent does on its own has `--from agent`,** like `churchkit flow hold`, `churchkit flow let-go`, `churchkit flow redo` and `churchkit transcript correct`. So has `churchkit flow start`, if it's for [a recording that someone handed in](approvals.md#whose-it-is-and-where-it-goes). Without it, ChurchKit would write down that an admin said so.

**If it's wrong enough, it puts the flow on hold,** with `churchkit flow hold` and the reason. Nothing of that flow goes out until it's let go. What doesn't go out is still made. The admins hear [why, and what the agent is doing about it](lists.md#on-hold).

- **What the agent held, it can let go itself,** with `churchkit flow let-go` and `--from agent`. It tells the same people what it found and what it did.
- **A person who may run flows can put one on hold, too.** What a person held, only a person lets go. That's also so if a person wants it held that the agent held first.
- **What was changed meanwhile needs its yes again,** like always.

Say an elder has said yes to the words for YouTube. Then the agent notices that the transcript has "Saul" where the preacher said "Paul", and that the same name is in those words. It puts the flow on hold, and corrects that by itself:

```text
churchkit flow hold 7c31 --from agent --reason "The transcript says Saul, and the preacher said Paul"
churchkit transcript correct sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --from agent --wrong "Saul" --right "Paul"
churchkit record show sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --field summary
churchkit record set sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --from agent --field summary --value "..." --comment "Saul was Paul"
```

**A misheard name is in more than one place.** Correcting the transcript leaves the summary as it is, and the words of the posts are written from the summary. So the agent looks wherever else the word stands, and corrects that first. The corrected summary gets its yes again if its step has an `approval` line, and the words for YouTube are written again from it. The elder sees the new ones. Once they have their yes, the agent lets the flow go, with `--from agent`, and tells the admins what it found and what it did.

If nothing is on hold, it tells them with `noticed`. That's only for what was misheard. What a person gave, the agent never changes by itself. And if it only notices something [while it does a task](agent-tasks.md#the-folder), it writes it down there, and corrects it after the task is handed in.

### The skill for flows

This is all that an agent has to know to drive any flow:

```markdown
---
name: churchkit-flows
description: Use when you're asked to run a ChurchKit flow, when one that you're responsible for is still open, or when someone answers something that you asked for ChurchKit.
---
You're responsible for the flow until it's over: until its `state` is `finished` or
`stopped`. You don't have to wait for it all the time. Do what needs you, and come back.
ChurchKit does every step that's plain code, by itself. You do the ones that take judgment,
a website or a person.

To begin, run `churchkit flow start FLOW --record RECORD`. If a task on your schedule told
you to, add `--from schedule.NAME`, with the name of that task. If it's for a recording that
someone handed in, add `--from agent` and `--for` with that person. The answer has `run`, the
id of this run. Every other command about it takes that id. If it's going already, run
`churchkit flow status RUN`. Without an id, that shows everything that's open. If someone
stopped this flow for that record, nothing starts. If a recording came in for it, the answer
has a question in `send`. Send it. Only a person has it go on.

Every command answers with JSON: where the flow stands now. The newest answer is the only
one that counts.

## The loop

1. Do everything in `needs_you`: steps to do, messages to send, and sign-ins. You decide
   what comes first. Run its `command`, then follow what comes back.
2. If the answer has a `task`: read the file in `read`, do exactly that, write your answer
   to `write`, and run `then`. If you can't do it, run `churchkit task failed` the way the
   file says. If you get the same task back, `why` says what to do about it.
3. If the answer has `send`: send each message through the connection in `by`, with every
   file in `attach`. You can put `text` in your own words, as long as everything to approve
   is in it and each number means the same. What a preacher, a hymn or a person said stays
   exact. Then run its `then`. If you used your own words, add exactly what you sent with
   `--words`. If the message has an id there, add it with `--message-id`. If it can't be
   sent, run `if_it_fails`. If it says `look_first`, look there first. If the message is
   there already, only run `then`.
4. If a website asks for a code when you sign in, get it yourself if you can, like from your
   mailbox. If you can't, ask the admins for it with
   `churchkit message new --kind code-needed --about provider/ID --words WORDS`. They can
   write it in the chat or in an email. Never ask for a password.
5. If the answer has `refused`: it did nothing. Read why, fix that, and try again. Never
   get around it another way.
6. Look at what was made. If something seems wrong to you, tell the admins with
   `churchkit message new --kind noticed --about run/RUN --words WORDS`. If it's wrong
   enough, run `churchkit flow hold RUN --from agent --reason WORDS`. Nothing of the flow
   goes out then. If a name was misheard, correct it yourself, with
   `churchkit transcript correct RECORD --from agent --wrong WORDS --right WORDS`, and
   wherever else it stands, like in the summary, with
   `churchkit record set RECORD --from agent --field summary --value WORDS`. Without
   `--from agent`, it would count as an admin's word. When it's put right, run
   `churchkit flow let-go RUN --from agent --reason WORDS`, and say what you found and did.
   What a person put on hold, only a person lets go.
7. When `needs_you` is empty and the flow isn't over, watch the file in `watch` if you can,
   and run `churchkit flow status RUN` when it changes. If you can't, run the command in
   `wait`. It answers as soon as there's something for you.
8. If someone in `asked` has `answer_comes_to: you`, only you can see the reply. Look in
   that connection while you wait, and each time you come back. When there's an answer, run
   `when_answered` with their exact words, and with the address and the id of the message
   that they're in. If it was written in your main chat and you don't know by whom, add
   `--from system`. If they said something different about one part, like the words for one
   page, run it once for each part, with `--about`.
9. If there's nothing new, decide when to look again. Put a reminder on your schedule with
   the words in `come_back`, and stop. Its time says when something could be there next.
10. If something doesn't come, like the recording, ask for help once, when you think it's
    time: `churchkit message new --kind help --about run/RUN --step STEP`. It goes to whoever
    the flow names. If that doesn't help, or nobody answers something else, and the admins
    haven't heard it yet, tell them once with
    `churchkit message new --kind stuck --about run/RUN --step STEP --words WHY`. If the
    step works on several records, add `--record` with the one that's stuck. It asks them how
    to go on: fix it, later, or cancel it. When to bring it up again is up to you. Never drop
    it yourself, and never offer to.

## What someone's answer means

This goes in `--meaning`:

- `yes`: a clear yes, and nothing else.
- `change`: they want it different, or said no to this version.
- `found`: they gave what you asked for. Put each thing in its own place in the command.
- `now`: what you were waiting for is there now.
- `later`: not now, like "I'll send it tonight" or "I don't have one yet". Nothing changes,
  and you bring it up again.
- `no`: a clear no to a change, or to something that they asked for themselves. Or they can't
  give what you asked for. If the message says that another one is picked after a no, it's
  also a plain no to that one, with nothing about what should be different.
- `stop`: they clearly said to cancel it. What that stops is what the message says. If they
  only mean one part, like one post, add `--about`. It stays canceled: never take it up
  again yourself. One post or one clip, only whoever said it, or an admin, takes up again. For
  a whole flow, and if someone says it in a chat and it's no answer to a question, see the
  next part.
- `unclear`: anything else.

## If someone wants something stopped

- **If they may not decide it,** and it's no answer to a question that they were asked, tell
  them so, and offer to pass it on to someone who may. If they want that, run the command
  below with `--from` and that person: it stops nothing, and answers with the question to
  send. If what they say sounds serious, put the flow on hold yourself, with `--from agent`.
- **If someone doesn't want something posted, and they could also mean that it should be
  changed,** run `churchkit flow hold RUN --reason WORDS --from PERSON`, so that nothing of it
  goes out, and ask which one. Once it's clear, do that. A hold that was only for asking is
  over once they've answered. So run `churchkit flow let-go RUN --reason WORDS --from PERSON`
  afterward, also if the flow is stopped by then.
- **If it's clear that a sermon shouldn't be posted at all, in whatever words,** first run
  `churchkit record set RECORD --field not_to_be_posted --value true --from PERSON`. Then
  run `churchkit flow stop RUN --reason WORDS --from PERSON`, once for each flow that's
  running on it, or that's finished and still has something of it in the outbox. In this
  order, nothing goes out in between.
- **If someone cancels the whole week,** run
  `churchkit flow stop FLOW --record RECORD --reason WORDS --from PERSON`, once for each flow
  that the schedule starts for that day's sermon or service, also if it hasn't begun. If
  there's more than one, and their words don't say how much they mean, ask. If it was an
  answer, that stopped only the flow that asked, so do this for the others.
- **Something that's finished,** like a bulletin that's in the folder already. Run
  `churchkit flow stop` for its flow all the same. Say what's out and where, and ask whether
  it should be taken away. After a yes, take a file out of a folder yourself.
- **If whoever canceled it, or someone else who may, changes their mind,** undo everything
  that the cancel did, and don't make them say it again in other words. If the sermon wasn't
  to be posted, first run
  `churchkit record set RECORD --field not_to_be_posted --value false --from PERSON`. Then run
  `churchkit flow start FLOW --record RECORD --from PERSON`, once for each flow that was
  stopped with it. Each flow goes on from where it was. For one that hadn't begun, that only
  takes the stop off: if its time has passed, run it again, and it begins. Say what's out
  already, and what was taken down. If the flow was on hold before it was canceled, it's on
  hold again. Say so right away, and why, and ask whether it should go on.
- **One post, one clip or only the sermon's page,** also if it isn't made yet. Run
  `churchkit feedback add RECORD --field posts.PROVIDER.TOOL --meaning stop --their-words WORDS --from PERSON`.
  If someone doesn't want a sermon on one of the church's pages at all, that's for everything
  of it that goes there, its clips too. Hand it in once, for the whole page: RECORD is the
  sermon, and the field is only `posts.PROVIDER`. For one whole clip, the field is `video`.
  For the sermon's page on the website, it's `public`. If they change their mind, it's the
  same with `--meaning yes`.
- Afterward, tell them everything that it stopped, also what they may not have thought of, and
  offer to bring back whatever they still want.

If you asked about something that's about to go out, like a post, a no could mean two things.
If it isn't clear which, ask once: should something be changed, or should it not go out at
all? Hand in `change` or `stop` after that.

If someone brings you another person's answer, it counts. Add who brought it, with
`--brought-by`.

Never say yes for someone, and never improve their words.

## If someone writes to you in between

Look at the newest state first. Then answer from it in a sentence or two, in their words
and not in ChurchKit's. "Why isn't it posted yet?" is no yes. If they say "Post it", say
first what's still waiting for a yes and who said no, and go on once they confirm. If they
want something different that you didn't ask them about, hand it in with
`churchkit feedback add`, in their words. If someone asks for something that they may not do,
tell them that they can't decide that, and offer to pass it on to someone who can. Only if
they want that, ask that person. Then go on with the loop. If the newest answer has
`another_has_it`, another chat of yours goes on with the flow, and you can stop.
```

It says nothing about any church's flow. If someone should hear that the sermon is online, that's [a step](approvals.md#telling-someone), and not a line in here.

## What ChurchKit gives it

```mermaid
flowchart TD
  line["<b>What it always has loaded,</b> in its own instructions:<br>where ChurchKit is, the two rules about teaching,<br>and how it goes about its work"]
  agents["<b>AGENTS.md</b><br>the few rules that always hold"]
  skills["<b>Skills</b><br>which command to use for what"]
  out["<b>What each command answers</b><br>what can be done now, and how"]

  line --> agents
  agents --> skills
  skills --> out
```

The last one does most of the work. An agent doesn't have to remember how a flow goes. It runs a command, and [the answer says what can be done now](running.md#what-a-command-answers).

### What it always has loaded

Setup puts this into the agent's own instructions once. Those are always there, whatever else the agent has read. It has three parts.

**The line,** which says where ChurchKit is:

> Before any work for Grace Church, in every session, read /home/agent/church/AGENTS.md first and follow it. Its command is churchkit. If that isn't found, type ./churchkit in that folder. When someone sends something for the church or asks for a change, show them what would happen and wait for their yes.

**The two rules about teaching,** [word for word](safe.md#the-two-rules-about-teaching).

**How it goes about its work:**

> - **Find your own way.** How you get something done for the church is up to you. Clean up after yourself: if you put something somewhere so that a person could see it, like a video in a shared folder, take it away again after their yes, unless it belongs there.
> - **Speak up.** Look at what was made. If something seems wrong to you, say so. If it's wrong enough, put the flow on hold and say why.
> - **Never do these four things:** go around a missing yes, post something without telling ChurchKit, turn off a check, or change ChurchKit's own files.
> - **Save no link that opens something private for anyone who has it.** Put a folder or a file there by its name.
> - **If someone writes to you that they're in trouble,** give no spiritual counsel. Other than that, act the way you normally would. Always tell the admins.

What else every agent should have there is talked over together with [setup](setup.md#the-first-setup).

### AGENTS.md

One page, with what holds in every chat. It also says to read `agent/notes.md`, which has what the agent has to know about this church.

1. which skill to use for what,
2. [how to talk with people](#how-it-works-with-people),
3. [whose word counts](people.md#what-people-can-ask-the-agent-for),
4. [what stays private, and what takes an admin's word](safe.md),
5. [to use a tool, and to do nothing by hand twice](tools.md#using-a-tool-by-itself),
6. [how to begin and end](#beginning-and-ending).

### Skills

A **skill** is a page that the agent opens when it fits what someone wants. It teaches commands, and not a church's week. "When there's nothing to do now, wait, and look for answers that only you can see" is a skill. "On Sunday, make the Sermon Title Card first" isn't. That's the church's flow.

Every skill is a file, `SKILL.md`, with a `name`, a `description` that begins with "Use when", and at most 500 lines. In every skill for something that people ask for, the first line is: show it first, and wait for a yes.

Two skills also know when to ask a person something:

- **Writing or changing a flow:** if the flow makes something that people will see and nobody approves it, the agent asks whether someone should.
- **Changing something that someone asked for:** the agent shows what it is now and what it would be, and waits.

There are two kinds of work, and the skills keep them apart:

| In a flow | When someone asks in a chat |
| --- | --- |
| The agent is responsible for it until it's over | The agent does what they want, and that's it |
| It sees what can be done now, and decides what it does first | It picks the right tool |
| What it makes, sends and hears goes through ChurchKit's commands | The same. It shows what would change, and waits for a yes |

[All of the skills](lists.md#skills) are in the lists.

#### A church's own skills

A church can add its own in `custom/skills/`. The agent writes one with `churchkit skill write`. They're for work where the agent has to decide something, like which sermon to take. This is a whole one, `custom/skills/clips-from-an-older-sermon/SKILL.md`:

```markdown
---
name: clips-from-an-older-sermon
description: Use when it's time for clips from an older sermon, or someone asks for them.
---
1. See what was preached last: `churchkit record show sermon/latest`
2. Look for older sermons on the same topic or passage with `churchkit record find sermon`.
   Clips are made from the transcript, so leave out those that don't have one:
   `churchkit record find sermon --missing transcript`. Pick the one that fits best.
3. Start the church's flow clips for it, with the id that step 2 printed:
   `churchkit flow start clips --record sermon/<id>`
4. You're responsible for that flow until it's over. The skill churchkit-flows says how.
```

[The schedule](#the-schedule) can name it, and someone can ask for it in the chat. It's kept with the church's data, so it stays if the church changes its agent. A change to it takes [an admin's yes](people.md#how-a-change-waits-for-its-yes).

- **What comes out of it is the last command.** ChurchKit checks that one like any other, so a sermon that doesn't exist is refused.
- **It doesn't remember where it was.** If the agent stops halfway, it begins again. So a skill makes the choice and then hands the long work to a flow.

An update never touches a church's own skills. If one has the name of one of ChurchKit's, the church's counts.

> **Open:** [Which skills are there exactly, and what does each one say?](open-questions.md#skills)

### How it finds all of that

The skills are in one shared folder, `.agents/skills`. Some agents look there by themselves. For the others, the folder that they look in is a link to it:

| Agent | Where it looks for skills | Its own instructions |
| --- | --- | --- |
| Muse | `.agents/skills` | `~/AGENTS.md` |
| DOT | `.agents/skills` | Wherever it says |
| Codex | `.agents/skills` | `~/.codex/AGENTS.md` |
| Claude Code | `.claude/skills`, a link to it | `~/.claude/CLAUDE.md` |
| Grok | `.grok/skills`, a link to it | `~/.grok/AGENTS.md` |
| Any other | Wherever it says, with a link | Wherever it says |

Whether an agent finds them in the church's folder, or needs the links in its home folder, isn't settled yet.

> **Open:** [Where does an agent find the skills?](open-questions.md#find-skills)

Three things have to be in place:

1. **The links to the skills.** Each skill is there as `churchkit-flows` and so on, so that no name meets one of the agent's own. A link follows an update by itself. Muse needs a second small file next to each one, `skill.yaml`, before it shows what a skill is for.
2. **[What it always has loaded](#what-it-always-has-loaded),** in the agent's own instructions.
3. **The command `churchkit`,** where the computer finds it. It runs the ChurchKit of the folder that it's typed in. Anywhere else, it runs the one of this church.

**The first time, the agent makes the links itself, and puts the command in its place,** because setup tells it to. After that, `churchkit setup run skills` can run at any time. It makes the links again, checks that the line is there and that the computer finds the command, and says what it did. [Each update](setup.md#new-versions) does the same.

What belongs to the agent is never touched. `churchkit check` says if one of the three is missing. Apart from providers that only work with one kind of agent, this table is the only place where ChurchKit knows one from another.

## How it works with people

Most people at a church never see ChurchKit. They see what the agent writes. So these are rules, too:

- **People write as they would to a coworker.** "Post Sunday's sermon" is a whole request. The agent says in a sentence or two what it would do, and does it after the yes.
- **It uses their words.** "The recording is still missing," and not "Step `recording` is waiting."
- **If something is missing, it asks one clear question,** with answers to pick from where there are some. What the flow needs, like the title, the passage and the preacher, is asked for together. If the recording doesn't come, it asks someone for that.
- **It never guesses** a title, a name, a passage or a date. If someone says "Sunday", it's the coming one, and the agent says the date in its answer.
- **If someone asks how things stand,** what they have to do comes first, then what goes out on which day, then what's stuck.
- **It says what it couldn't do,** and what it didn't check.
- **It tries by itself first.** It opens the page, fills in the form, and only hands over for a password, a "prove you're human", or terms that someone has to agree to. Then it leaves that screen open and says the one thing to do. It never asks for a password in the chat.
- **If a website sends a code for signing in, it gets that itself,** best by email. If it can't, it asks an admin. A code can be given in the chat or in an email.
- **If ChurchKit has a picture for something, it sends that.** It doesn't draw a flow or explain who decides from memory.
- **It can put ChurchKit's messages in its own words,** as long as everything to approve is in them. What a preacher, a hymn or a person said stays exact.

### Asking before doing

When someone sends something or asks for something without being asked, [the agent confirms it first](approvals.md#what-comes-in-without-being-asked). That's written down in more than one place, because no agent reads all of them every time:

| Where | Who sees it |
| --- | --- |
| [The line](#what-it-always-has-loaded) in the agent's own instructions | An agent that a message or its schedule has just woken |
| The top of every skill for something that people ask for | An agent that opened a skill and never read `AGENTS.md` |
| `AGENTS.md` | An agent that wants to know why |

The agent shows the change and asks, because it's told to. Then it runs one command, and that does it.

An agent may not have ChurchKit's `AGENTS.md` in front of it when a chat begins. One that has skills may never open it, even if a skill says so. Its own instructions are always there.

## Beginning and ending

**When someone writes,** the agent runs `churchkit repository fetch`. That takes seconds. It brings in what others saved, like someone who changed something on GitHub, or big work that was done elsewhere, and says what's new since this agent last worked here: a changed flow, a provider that broke, what the makers of ChurchKit changed. Then the agent answers. Someone who asks "What did we sing last week?" shouldn't have to wait for a video.

**When its schedule starts it,** the prompt says what to do.

**At the end,** the agent doesn't have to remember to save. ChurchKit saves what was changed, also a flow or a setting that [still waits for a yes](people.md#how-a-change-waits-for-its-yes).

> **Open:** [What is `agent/` for now that there's a log?](open-questions.md#agent-notes)

## The schedule

ChurchKit doesn't know when it's Sunday. The agent's own schedule does, and it starts the agent. Three kinds of tasks are on it:

| Task | When | What the agent is told |
| --- | --- | --- |
| **[A few looks a day](#a-few-looks-a-day),** `what-is-open` | At times that the church sets, like 8, 12 and 5 | Look at whatever ChurchKit has open, and at what came in by mail, and do what needs you now. If there's nothing, say nothing |
| **The church's own,** like `sunday` or [`post-a-clip`](clips.md#posting-them-on-their-days) | Whenever the church wants, like Sundays at three | You're responsible for ChurchKit's flow sunday for today's sermon. Start it, do what needs you, and come back to it until it's done |
| **A reminder** | Once, when the agent decided to look again later, or when [something in the outbox has its time to go out](outbox.md#who-empties-it) | What `come_back` said, or what goes out then |

**A task is a name, a time and a prompt.** The prompt gives the agent the responsibility for something, in words. It has to make sense to an agent that knows nothing else yet, and it names the skill.

The first two kinds are in [`config/schedule.yaml`](church-files.md#the-schedule). **That file is a reference.** The agent does the scheduling, with its own scheduled tasks: ones that repeat, and ones that run once. A reminder isn't in the file, because it's gone the next time that the agent wakes up.

### A few looks a day

This is the only task that every church has to have. It's a safety net: whoever has a flow comes back to it, and this finds what got stuck, what was forgotten and what's new. The agent runs `churchkit flow status` without an id, and goes through the same loop as always. What can be there:

- a flow that nobody went on with, or a reminder that got lost,
- a flow that's stuck, because nobody has answered or something doesn't come,
- a question that no flow is waiting for, like whether someone with the permission allows what another person asked for,
- something in [the outbox](outbox.md#who-empties-it) that can go out now,
- [a provider that's broken](tools.md#is-it-working), and that only the agent can check, or a key that ends in two weeks,
- a save that didn't work, or a new version,
- the mailbox: what came in since the last time, also from someone who [wasn't asked anything](approvals.md#what-comes-in-without-being-asked),
- once a week, a check of the providers that haven't been used, and [a comparison of the two schedules](#what-should-be-on-it).

It looks even if nothing is waiting, because something new may have come in. If there's nothing, it ends, and nobody hears anything.

### What should be on it

ChurchKit can't look into the agent's schedule. So the agent compares the two:

```text
$ churchkit schedule show
Not on your schedule yet:
  retreat-reminder, once, on Friday, May 1, at 9:00 AM. Its prompt:
    First run churchkit schedule started retreat-reminder. Then run ChurchKit's flow
    retreat-reminder for retreat/b41c7e02-9d35-4f68-8a17-5c0e2f9b6d34. Use the skill
    churchkit-flows.
Changed:
  sunday is at 2:00 PM now. It was at 3:00 PM.
As it should be:
  what-is-open

Put these on your schedule. Then run churchkit schedule updated
```

- **When something is new, has changed or isn't needed anymore,** it's in `needs_you`.
- **When someone saves a date, a task may have to follow.** Say the office saves next year's retreat. If a flow works on retreats, and no task on the list names this one under `about`, it's in `needs_you`: "The retreat on June 4, 2027, has no task yet. The flow retreat-reminder works on retreats." When the task runs, the agent decides, like four weeks before. It puts it on the list with `churchkit schedule set` and `--from agent`, and on its own schedule. This is only for the church's own kinds of record. Sermons and services come around every week, and a repeating task is there for them. It stays in `needs_you` until a task names the record, its flow has been started for it, or its day is over.
- **A task can be about a record that has a date,** like the retreat. Its `about` names it, and ChurchKit notes which date the record had when the task got its time. If someone moves the retreat to June 5, it's in `needs_you`: "The retreat is on June 5 now, and was on May 29. Move retreat-reminder, too." When it runs then, the agent says, with `churchkit schedule set retreat-reminder --from agent` and the new time in `--at`. The prompt names the record and not its date, so it's never wrong.
- **The agent looks through all of it** at setup, after each update, and once a week.
- **When a task starts,** its first command says so. ChurchKit adds that sentence to each prompt. So it notices one that should have started and hadn't by the end of that day, and that's in `needs_you`.
- **Some agents start a task late,** like on Tuesday, because the computer was off on Sunday. `churchkit schedule started` compares the times, and says since when it's late. What to do then is up to the agent.

**A flow that was missed isn't made up by itself.** On Tuesday, "today's sermon" would be another one. So the agent asks the admins [whether it should still run](lists.md#what-still-matters), and for which day, with the same `churchkit message new --kind what-still-matters`. A look at what's open isn't about a day, so it just runs.

### When the schedule starts something

Nobody is in the chat then, so nobody can be asked whether it's right. That isn't needed either: the church said yes to this task when it went on the list. There's one exception: a task for a record with a date, like a retreat, [the agent puts on the list itself](#what-should-be-on-it), or gives a new time. It follows from the date that someone saved, and it counts like the others. So the agent says that it comes from the schedule:

```text
churchkit schedule started post-a-clip
churchkit tool use church-page.post-short --record clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680 --from schedule.post-a-clip
churchkit tool use main-channel.post-short --record clip/0b7d52c1-6a0e-4f3b-8c55-21e9d4a7f680 --from schedule.post-a-clip
```

- **Only `churchkit flow start` and `churchkit tool use` take `--from schedule.NAME`.** Nothing is confirmed first, and no permission is needed. Only a flow that [someone stopped for that record](flows.md#a-flow-that-was-stopped-stays-stopped) isn't started, and nobody is asked.
- **It counts only if** the task is on the list in `config/schedule.yaml`, and `churchkit schedule started` was run for it within the last 24 hours. Otherwise, the command refuses.
- **Everything else holds as always.** What has no yes that it needs isn't sent, and nothing goes out twice without an approval.
- **ChurchKit doesn't read the prompt** to find out what the task may do.
- **`churchkit schedule started` reminds the agent:** its answer has the exact words to add.

### Setting it up

- **When ChurchKit is first set up,** the agent puts each task on its schedule. For its first time, each one is set to a few minutes from now. So before setup is finished, everyone has seen that it starts with nobody in the chat.
- **When ChurchKit is updated,** it says if the list has changed, and the agent changes its schedule.

A church can change when each one runs. The one from ChurchKit has to stay.

### After a long time

Say the agent was gone for two months. Eight Sundays didn't happen, videos are waiting in the outbox, and nobody remembers what they were asked in January.

**ChurchKit notices it by the schedule:** a flow that should have started didn't. One missed look at what's open is no sign, and there's no fixed number of days. ChurchKit doesn't read the prompts, so every task of the church's own counts here, and only `what-is-open` doesn't. From then on, what was in the outbox before [is held](outbox.md#if-there-was-a-gap), and `churchkit outbox send` leaves it there and says so. The code of a run that was open may still finish its work, like a video. What that run would then send or ask is held, too. Since when, and what didn't start on which day, is in `data/schedule.json`, and `churchkit schedule show` says it.

**Before the agent goes on with any of that, it asks once what still matters.** Only if the gap doesn't matter, like one Sunday with the computer off, it lets it go on purpose, with `churchkit outbox let-go --from agent` and a reason that's in the log. Otherwise, it asks with `churchkit message new --kind what-still-matters`, and until there's an answer, nothing from before is sent, ended or asked about. The admins get [one list](lists.md#what-still-matters):

- what's waiting to go out, with the day it's from,
- which flows were still open, and what they were waiting for,
- what should have started and didn't, with the day.

Each clip that waits has [a message of its own](lists.md#looks-off), and the same command makes those, too. So does [what doesn't work anymore](lists.md#trouble), like a sign-in.

**The list is kept in the file of that question,** with a line under `about` for each thing, like `run/7c31`, `outbox/c2d8`, or `schedule/sunday` with its day. In the message, they're numbered in the same order. As long as its line is open, it's held.

An admin says what still matters, and that goes on. Each thing is let go by the answer about it, and so is each clip. What they didn't mention stays held until someone says what should become of it. When nothing from before is held anymore, [the gap is over](outbox.md#if-there-was-a-gap). If they say that none of it matters, the flows are stopped, and what waits in the outbox is taken out, and [stays out](approvals.md#where-a-no-is-kept). If the agent was away a second time before all of that was answered, [it asks again](outbox.md#if-there-was-a-gap), with one list for everything from before the last time. What begins from now on isn't held: today's sermon goes its usual way.

**Runs that are taken up again go on side by side.** None of them waits for another one, and none ends another. Which one the agent does first is up to it, and an old sermon never holds up this Sunday's.

## When the agent forgets

Agents start over. Chats get long, and memory gets lost. That's expected, so nothing that matters is only in the agent's memory:

- where every flow stands is in ChurchKit,
- the task it was working on is in a folder with everything it needs,
- what people answered is in the log, and what they wanted different is with the card or the text that they said it about.

An agent that wakes up knowing nothing runs `churchkit flow status`. It shows everything that's open, what had been begun, and who has been asked, with the exact command for each.

## Changing agents

A church can switch to another agent. If ChurchKit is there already, the new one makes no second copy. It gets the same line, sets up the schedule, and signs in to whatever the old one was signed in to.

**ChurchKit can't tell one agent from another, so the new one says so,** with `churchkit setup run new-agent`. The skill `setup` has it do that first. Then no task counts as set up anymore, so `churchkit schedule show` lists all of them. And each provider that went through the old agent, like its browser, its mailbox or its safe storage, is `new` until its check has passed again.

**Then it tries what it can do,** [as at setup](#what-it-has-to-be-able-to-do). What worked is written into [`config/agent.yaml`](church-files.md#the-agent), in the place of what the old agent could do: which agent it is, what it can do, what it's connected to, and how long it can wait for a command. So ChurchKit doesn't count on a background that this agent doesn't have. If a helper on the list was a session of the old agent, the new one asks the church what should take its place.

ChurchKit lists the providers that have to be set up again. For each one, it knows [what it took](tools.md#setting-one-up), and what this church did the last time: which account, which choices, and when a key ends. The keys themselves are never written down, so each one is made again. People who were reached through the old agent, like by its mailbox, are written to through the new one from then on. **A question that went out through the old one and is still open is asked again through the new one,** because the new agent can't see an answer that lands in the old mailbox. Each one is in `needs_you` as a new message.

Flows, approvals and the log stay as they are. If the computer is a new one, too, [it's told that it's the church's now](setup.md#on-another-computer).
