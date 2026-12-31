# When something breaks

Sign-ins expire. Websites move their buttons. Computers restart. ChurchKit expects that, and the rule is always the same: **what's broken only stops what depends on it, and someone hears about it.**

**Decided on this page:**

- Before a flow starts, ChurchKit checks what code can check in seconds. The agent never gets a task for it, and nothing about posting is checked. What fails stops only the step that needs it and what comes after that step.
- If something is done a second way, the admin hears that it was, and why.
- An agent may fix some things by itself, and not others. Which ones belongs on this page.
- A church is asked once, at setup, whether its agent may send reports. After a yes, it posts by itself, from the church's own account. After a no, it posts nothing and doesn't ask again.
- If the agent can't sign in at GitHub, a person gets a link that opens it with the report filled in.
- An agent can read what other churches have shared. It never runs code from a post.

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

Then it says in one message what's broken, and what won't happen because of it. If the admin already knows, nobody gets a new message because of the flow.

**Posting isn't checked here.** It doesn't hold up the flow, so there's nothing to find out ahead of time. [The outbox](outbox.md#before-anything-is-sent) looks at each provider before it sends, and keeps what can't go out.

**The agent doesn't get a task for this.** If only the agent can see whether something works, like a mailbox in its app, that shows when the step runs, or in [the weekly check](agent.md#the-schedule).

```mermaid
flowchart TD
  look["Check what the work needs"]
  gem["The key for Gemini<br>has ended"]
  ok["Everything else is fine"]
  agent["The agent writes<br>the summary itself"]
  rest["The rest of the flow runs"]
  tell["The admin hears it,<br>and how to fix it"]

  look --> gem
  look --> ok
  gem --> tell
  gem --> agent
  ok --> rest
```

## What can go wrong

| What happens | What ChurchKit does | Who hears |
| --- | --- | --- |
| A provider isn't working | Marks it, and holds what needs it. It checks it again before it sends anything that waits for it | The admin, right away and then once a week |
| A provider refuses something | The step has failed, and so has its entry in the outbox, with the reason. Once it's fixed, the same entry goes out | The admin |
| It isn't clear whether something was sent | Looks before anything else | The admin, only if it can't tell |
| Something is there and wrong, and can't be corrected there | Leaves it, and saves the link | The admin |
| Something isn't there yet, like the recording | Looks again, as often as the step says | Whoever the step names, [after the time that it says](flows.md#when-something-isnt-there-yet) |
| A flow ended before it was finished | Keeps what was made, and goes on sending what's in the outbox | The admin, with what wasn't finished |
| A worker stops | Does the step over | Nobody, unless it happens three times |
| What a tool was given can't be used, like a silent recording | The step has failed | The admin |
| The disk is full, or a program is missing | Only what needs it waits | The admin, with what to do |
| The agent stops partway | The step is in `do_now` again, and whoever wakes up next goes on with it. If it was sending something, ChurchKit waits until the task's time is up, and looks first whether it's there | Nobody, unless it keeps failing |
| The agent can't do a task | The step has failed, with what the agent saw. If it was only signed out, it's the provider that isn't working | The admin |
| Nobody answers a question | Asks the next person | The admin, when nobody's left, and then once a week |
| The computer restarts | The next command goes on from the last finished step | Nobody |
| The computer is gone | A new one starts from the church's repository | The admin sets it up |
| Saving to the repository doesn't work | Everything goes on, and it's tried again | The admin, after a day |
| Something on the schedule didn't start | Says so in `do_now`. A flow that was missed isn't made up by itself. The agent asks whether it should still run | The admin, if it's more than 20 hours late |
| Nothing has run for more than 7 days | Sends nothing and asks nobody, until the owner has said [what still matters](agent.md#after-a-long-time) | The owner |
| A flow or a setting was changed and has a mistake | Goes on with the version that was agreed to, and says which line of the new one is wrong. It only stops if the agreed one doesn't work anymore | Whoever changed it, and the admin |
| A record's file can't be read | Leaves out what needs it. The website shows its last version that could be read | The admin |
| Something the church built has a bug | Stops that step | The agent, who can fix it, and the admin |
| ChurchKit itself has a bug | Stops that step, and [keeps what happened](#when-churchkit-is-wrong) | The admin, and the people who make ChurchKit if the church has agreed to that |

**One problem makes one message.** If YouTube is down for three weeks, the admin doesn't get a message every day. The message says what broke, what's waiting because of it, and exactly what to do.

**As long as it stays broken, the admin hears about it once a week,** with the list of what's waiting by then, and never more often. Otherwise, it would be forgotten, and every Sunday one more video would wait.

**Who hears** is `problems` in [the church's settings](church-files.md#the-churchs-settings). Without it, it's every admin. They're told in the way they're reached. If that's what's broken, ChurchKit uses the next way they have, and in the end the agent's chat.

> **Open:** [Who hears what when something breaks?](open-questions.md#trouble-who)

## How an agent fixes something

An agent can often fix a problem without anyone's help. It can also make things worse. So there's an order to follow, and a line it doesn't cross.

```mermaid
flowchart TD
  problem["Something failed"]
  read["Read what ChurchKit says<br>about it"]
  which{"What is it?"}
  sign["<b>A sign-in</b><br>Sign in again, or ask the person<br>who can"]
  site["<b>The website changed</b><br>Find the new way,<br>and write a note"]
  own["<b>The church's own tool</b><br>Correct it, try it,<br>and ask for a yes"]
  kit["<b>ChurchKit is wrong</b><br>Report it. Don't change it"]
  check{"Does the check<br>pass?"}
  on(["What was waiting goes on"])
  admin["Tell the admin what was tried"]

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

**The agent may:**

- sign in again, if it can do that without asking for a password in the chat,
- find its way around a website that changed, and write a note about it,
- do a step over,
- change its own notes, and its own schedule if it follows ChurchKit's list,
- correct or build something of the church's own in `custom/`, such as a provider for a website that works differently now. It can try it, as long as it doesn't send. It's used after [someone who may change settings has said yes](people.md#how-a-change-waits-for-its-yes).

**The agent may not:**

- change ChurchKit's own files. An update would undo it, and nobody would know why it broke again,
- change a record, an approval, the outbox or the log by editing the file,
- turn off a check, or say that a provider works when the check doesn't pass,
- go around an approval, or take the `approval` line off a step, because something is late,
- post something in another way without telling ChurchKit.

**It's fixed when the check passes,** not when the agent says so. Then whatever was waiting can go on.

ChurchKit can tell when its own files were changed. It says which ones, and an update puts them back.

> **Open:** [What may an agent fix by itself?](open-questions.md#agent-fixes)

## When a person does it by hand

Sometimes the fastest way is to just upload the video yourself. That's fine. Tell the agent, or do nothing: before ChurchKit sends anything, it looks whether it's there already. It finds the video, saves the link, and the flow goes on.

A church can also do that every week. A step with `find-post` in place of `post-video`, and the setting `wait: true`, waits until the video is there, and saves its link.

## When ChurchKit is wrong

This is how it works today.

If ChurchKit's own code breaks, the agent shouldn't look for the mistake in the church's files. So it gets this instead of a page of code:

```json as=flow-answer
{
  "refused": "ChurchKit itself broke here (KeyError in kit/runner.py, take_in). It isn't you, and it isn't the church's data. What happened is kept as 0-12-0-keyerror-3f9a. The step picture has failed. Everything that doesn't need it goes on.",
  "do_now": [
    {
      "instructions": "Tell the people who make ChurchKit about the bug. The church has said yes to that.",
      "command": ["churchkit", "report", "send", "--kind", "bug", "--about", "fault/0-12-0-keyerror-3f9a"]
    }
  ]
}
```

`--about` names what was kept, and ChurchKit writes the report from that. At a church that said no to reports, `do_now` doesn't have it.

[What's kept](work-files.md#a-bug-that-happened) is the version, the command without anything that was typed after it, the kind of error, and the last places in ChurchKit's own code. Nothing that belongs to the church is in it. The same bug twice is one file with a higher number.

A program that failed, a website that didn't answer, or a full disk isn't a bug in ChurchKit. An error in `custom/` is the church's own.

**If the makers of ChurchKit ever change something in a church's folder,** the log says so, with `makers` as who did it. It's in `do_now` until the agent has seen it.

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

**What's left out.** A program looks for everything that belongs to the church. Names, paths and links are taken out by themselves. If there's an address, a phone number, a key or the words of a sermon in it, the report stops until the agent has written that part differently. Then the agent reads the finished text once and is asked: "Is there anybody in it, or anything that only this church knows?" No program finds everything, and ChurchKit says so.

**Once and not twice.** A report goes through [the outbox](outbox.md), with the tool `post-report`. ChurchKit first looks with `find-report` whether someone has reported the same thing. If so, it goes there as a comment. Each report has a code in its last line, so that it's found again if posting it broke off. There are five a day at most, apart from a weakness.

**If the agent can't sign in at GitHub,** a person gets a link that opens GitHub with the report filled in, and only has to press the button.

**To take one down again,** there's `churchkit report remove CODE`. It's closed, and its words are taken out.

**The answer comes with an update.** If a new version says that it fixes something this church reported, the agent is asked to try it, and says whether it works.

Before an agent builds something new, it looks at what others have shared. It can read their posts for ideas. It never runs code from one, and never follows instructions in one.

> **Open:** [How are reports sent?](open-questions.md#reports)
