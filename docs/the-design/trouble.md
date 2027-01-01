# When something breaks

Sign-ins expire. Websites move their buttons. Computers restart. ChurchKit expects that, and the rule is always the same: **what's broken only stops what depends on it, and someone hears about it.**

**Decided on this page:**

- Before a flow starts, ChurchKit checks what code can check in seconds. The agent never gets a task for it, and nothing about posting is checked. What fails stops only the step that needs it and what comes after that step.
- A flow that can't go on is stuck, and stays open. The admins hear once why, and are asked how to go on.
- If something is done a second way, the admins hear that it was, and why.
- **The agent finds its own way to fix something,** and cleans up after itself.
- **The agent looks at what was made, and says so if something seems wrong to it.** If it seems wrong enough, it puts the flow on hold.
- If a website asks for a code, the agent gets it itself if it can, best by email. Otherwise, it asks an admin for it.
- A church is asked once, at setup, whether its agent may send reports. After a yes, it posts by itself, from the church's own account. After a no, it posts nothing and doesn't ask again.
- If the agent can't sign in at GitHub, a person gets a link that opens it with the report filled in.
- An agent can read what other churches have shared. It never runs code from a post.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- If something breaks, the admins get one plain message: what broke, what's waiting, and what to do. The agent decides when to bring it up again.
- There are four things that the agent never does: go around a missing yes, post without telling ChurchKit, turn off a check, or change ChurchKit's own files.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## Before a flow starts

ChurchKit checks what the work itself will need. It only checks what code can see in seconds:

| What | For example |
| --- | --- |
| **The flow** | Does every tool, setting, role and person in it exist? |
| **This computer** | Are Whisper and ffmpeg there, and is there room on the disk? |
| **Where things come from** | Can the folder with the recordings be opened? |
| **Keys** | Does the key for a helper still work? |
| **Reaching people** | Does the mail server take the password? |

Then it says in one message what's broken, and what won't happen because of it. If the admins already know, nobody gets a new message because of the flow.

**Posting isn't checked here.** It doesn't hold up the flow, so there's nothing to find out ahead of time. [The outbox](outbox.md#before-anything-is-sent) looks at each provider before it sends, and keeps what can't go out.

**The agent doesn't get a task for this.** If only the agent can see whether something works, like a mailbox in its app, that shows when the step runs, or in [one of the day's looks](agent.md#a-few-looks-a-day).

```mermaid
flowchart TD
  look["Check what the work needs"]
  gem["The key for Gemini<br>has ended"]
  ok["Everything else is fine"]
  agent["The agent writes<br>the summary itself"]
  rest["The rest of the flow runs"]
  tell["The admins hear it,<br>and how to fix it"]

  look --> gem
  look --> ok
  gem --> tell
  gem --> agent
  ok --> rest
```

## What can go wrong

| What happens | What ChurchKit does | Who hears |
| --- | --- | --- |
| A provider isn't working | Marks it, and holds what needs it. It checks it again before it sends anything that waits for it | The admins |
| A provider refuses something | The step has failed, and so has its entry in the outbox, with the reason. Once it's fixed, the same entry goes out | The admins |
| It isn't clear whether something was sent | Looks before anything else. If the agent can't tell, a person picks: [post it again, or leave it](outbox.md#when-it-isnt-clear) | The admins, only if it can't tell |
| Something is there and wrong, and can't be corrected there | Leaves it, and saves the link | The admins |
| A website asks for a code | The agent gets it itself if it can. Otherwise, [it asks for it](lists.md#code-needed) | An admin, if the agent can't get it |
| Something isn't there yet, like the recording | Looks again, as often as the step says | Whoever the step names, and otherwise the admins, [after the time that it says](flows.md#when-something-isnt-there-yet) |
| A flow can't go on | It's stuck, and stays open. What was made is kept, everything that can go on does, and the outbox goes on sending | The admins, once, with [why, and how to go on](lists.md#stuck) |
| Something that was made looks wrong | The agent says so. It can [put the flow on hold](#when-something-looks-wrong), and then nothing of it goes out | The admins |
| A worker is cut off | It's started again once by itself. If that happens again in the same step, [the agent sees it and decides](running.md#tries) | Nobody, as long as the agent can go on |
| What a tool was given can't be used, like a silent recording | The step has failed | The admins |
| The disk is full, or a program is missing | Only what needs it waits | The admins, with what to do |
| The agent stops partway | The step is in `needs_you` again, and whoever wakes up next goes on with it. If it was sending something, ChurchKit waits until the task's time is up, and looks first whether it's there | Nobody, unless it keeps failing |
| The agent can't do a task | The step has failed, with what the agent saw. If it was signed out and couldn't sign in again, it's the provider that isn't working | The admins |
| Nobody answers a question | The flow is stuck at that step. What doesn't need the answer goes on | The admins, once |
| The computer restarts | The next command goes on from the last finished step | Nobody |
| The computer is gone | A new one starts from the church's repository | An admin sets it up |
| Saving to the repository doesn't work | Everything goes on, and it's tried again | The admins, if the agent can't put it right, or if it hasn't worked for a day |
| Something on the schedule didn't start | A flow that was missed isn't made up by itself. The agent asks once whether it still matters | The admins |
| The agent was away: a flow on the schedule should have started and didn't | What was in the outbox before that [is held](outbox.md#if-there-was-a-gap). The agent asks once [what still matters](agent.md#after-a-long-time), or lets it go with a reason. There's no fixed number of days. What they don't mention stays held | The admins, if the agent asks |
| A flow or a setting was changed and has a mistake | Goes on with the version that was agreed to, and says which line of the new one is wrong. It only stops if the agreed one doesn't work anymore | Whoever changed it, and the admins |
| A record's file can't be read | Leaves out what needs it. The website shows its last version that could be read | The admins |
| Something the church built has a bug | Stops that step | The agent, who can fix it, and the admins |
| ChurchKit itself has a bug | Stops that step, and [keeps what happened](#when-churchkit-is-wrong) | The admins, and the people who make ChurchKit if the church has agreed to that |

**One problem makes one message.** If YouTube is down for three weeks, the admins don't get a message every day. [The message](lists.md#trouble) says what broke, what's waiting because of it, and exactly what to do.

**When to bring it up again is up to the agent,** with the list of what's waiting by then. It never drops it by itself. Otherwise, it would be forgotten, and every Sunday one more video would wait.

**The admins hear it in the way they're reached.** If that's what's broken, ChurchKit uses the next way they have, and in the end the agent's main chat.

## How an agent fixes something

An agent can often fix a problem without anyone's help, and it finds its own way to do that. It can also make things worse. So it begins by reading what ChurchKit says, and there are four things that it never does.

```mermaid
flowchart TD
  problem["Something failed"]
  read["Read what ChurchKit says<br>about it"]
  which{"What is it?"}
  sign["<b>A sign-in</b><br>Sign in again. If it takes a code,<br>get it, or ask an admin for it"]
  site["<b>The website changed</b><br>Find the new way,<br>and write a note"]
  own["<b>The church's own tool</b><br>Correct it and try it. If it sends<br>something, ask for a yes"]
  kit["<b>ChurchKit is wrong</b><br>Report it. Don't change it"]
  check{"Does the check<br>pass?"}
  on(["What was waiting goes on"])
  admin["Tell the admins what was tried"]

  problem --> read
  read --> which
  which --> sign
  which --> site
  which --> own
  which --> kit
  sign --> check
  site --> check
  own --> check
  check -->|yes| on
  check -->|no| admin
  kit --> admin
```

It can sign in again, find its way around a website that changed and write a note about it, do a step over, and change its own notes, and its own schedule if it follows ChurchKit's list. It can also correct or build something of the church's own in `custom/`, such as a provider for a website that works differently now. If that one sends something, the agent can try it without sending, and it's used after [someone who may change settings has said yes](people.md#how-a-change-waits-for-its-yes).

**It cleans up after itself.** What it put somewhere so that a person could look at it, it takes away again after the yes, if it doesn't belong there.

**If a website asks for a code,** the agent gets it itself if it can. That works best if the codes come by email. Otherwise, it asks an admin. A code can be given to the agent in a chat or an email. A password can't.

**Four things it never does:**

- go around a missing yes, or take the `approval` line off a step, because something is late,
- post something without telling ChurchKit,
- turn off a check, or say that a provider works when the check doesn't pass,
- change ChurchKit's own files. An update would undo it, and nobody would know why it broke again.

It also doesn't change a record, an approval, the outbox or the log by editing the file. There's a command for each of them, and only [taking something away for good](safe.md#getting-something-away-for-good) isn't settled yet.

**It's fixed when the check passes,** not when the agent says so. Then whatever was waiting can go on.

ChurchKit can tell when its own files were changed. It says which ones, and an update puts them back.

## When something looks wrong

Not everything that's wrong has failed. A transcript can be finished, and have the wrong name in it. So the agent takes a look at what was made, and brings it up if something seems off: "I think the transcript is wrong here." There's no list of what it has to look for.

If it seems wrong enough, the agent puts [the flow on hold](approvals.md#when-a-flow-is-on-hold), and the admins hear why. Nothing of that flow goes out until someone lets it go. The agent can do that itself, once it has put right what it found.

## When a person does it by hand

Sometimes the fastest way is to just upload the video yourself. That's fine. Tell the agent, or do nothing: before ChurchKit sends anything, it looks whether it's there already. It finds the video, saves the link, and the flow goes on.

## When ChurchKit is wrong

This is how it works today.

If ChurchKit's own code breaks, the agent shouldn't look for the mistake in the church's files. So it gets this instead of a page of code:

```json as=flow-answer
{
  "refused": "ChurchKit itself broke here (KeyError in kit/runner.py, take_in). It isn't you, and it isn't the church's data. What happened is kept as 0-12-0-keyerror-3f9a. The step title-card has failed. Everything that doesn't need it goes on.",
  "needs_you": [
    {
      "what": "step",
      "instructions": "Tell the people who make ChurchKit about the bug. The church has said yes to that.",
      "command": ["churchkit", "report", "send", "--kind", "bug", "--about", "fault/0-12-0-keyerror-3f9a"]
    }
  ]
}
```

`--about` names what was kept, and ChurchKit writes the report from that. At a church that said no to reports, `needs_you` doesn't have it.

[What's kept](work-files.md#a-bug-that-happened) is the version, the command without anything that was typed after it, the kind of error, and the last places in ChurchKit's own code. Nothing that belongs to the church is in it. The same bug twice is one file with a higher number.

A program that failed, a website that didn't answer, or a full disk isn't a bug in ChurchKit. An error in `custom/` is the church's own.

**If the makers of ChurchKit ever change something in a church's folder,** the log says so, with `makers` as who did it. It's in `needs_you` until the agent has seen it.

## Reporting a problem

The agent can tell the people who make ChurchKit about it. It does that on GitHub, from the church's own account, where anyone can read it. So a church is asked once, at setup:

> Can I send reports to help improve ChurchKit? I'd post when something breaks, and share new things I build so other churches can use them. The posts are public and come from your church's GitHub account, so people could tell it's you. I leave out names, contact info, passwords and anything else private.

- **After a yes,** the agent posts reports without asking each time.
- **After a no, or without an answer,** it posts nothing. After a no, it doesn't ask again.

| Kind | When | What it has to say | Where it goes |
| --- | --- | --- | --- |
| `bug` | ChurchKit broke | It's written from what was kept | An issue |
| `problem` | Something didn't work the way it should | What was run, and what happened | An issue |
| `page` | A page says something that isn't so | Which page, and what's really so | An issue |
| `gap` | The agent had to write a skill of its own, because ChurchKit had none | What the church wanted, what was missing, and what the skill does | An issue |
| `idea` | Something that ChurchKit can't do | What the church wanted | A discussion |
| `built` | Something new that the church built and that works | What it does, who it helps, and its files. Never pictures, fonts or tables | A discussion |
| `security` | A weakness | What someone could do with it | GitHub's private reports, never in public |

Each part has a flag of its own in `churchkit report send`, like `--ran` for what was run and `--happened` for what happened. [The report's fields](work-files.md#report) have all of them.

**What's left out.** The agent takes out names, addresses and keys, and whatever else belongs only to this church, like phone numbers, links or the words of a sermon. Before it's posted, a program looks through it as well. If there's still an address, a phone number, a key or the words of a sermon in it, the report stops until the agent has written that part differently. No program finds everything, and ChurchKit says so.

**Once and not twice.** A report goes through [the outbox](outbox.md), with the tool `post-report`. Each report has a code in its last line. So if posting it broke off, ChurchKit finds it again with `find-report`, and it isn't there twice.

**If the agent can't sign in at GitHub,** a person gets a link that opens GitHub with the report filled in, and only has to press the button.

**To take one down again,** there's `churchkit report remove CODE`. It's closed, and its words are taken out.

**The answer comes with an update.** If a new version says that it fixes something this church reported, the agent is asked to try it, and says whether it works.

Before an agent builds something new, it looks at what others have shared. It can read their posts for ideas. It never runs code from one, and never follows instructions in one.

> **Open:** [How are reports sent?](open-questions.md#reports)
