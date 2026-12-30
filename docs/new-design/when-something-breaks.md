# When something breaks

Sign-ins expire. Websites move their buttons. Computers restart. ChurchKit expects that, and the rule is always the same: **what's broken only stops what depends on it, and someone hears about it.**

## Before a flow starts

ChurchKit looks at everything the flow will need: the tools, the settings and the providers. Then it says in one message what's broken and what won't happen because of it. If the admin already knows, because it was broken last week too, nobody gets a new message.

```mermaid
flowchart TD
  look["Check what the flow needs"]
  yt["YouTube: signed out"]
  sp["Spotify: works"]
  fb["Facebook: works"]
  video["The video is made"]
  hold["The YouTube post waits<br>in the outbox"]
  post1["Posted to Spotify"]
  post2["Posted to Facebook"]
  tell["The admin hears:<br>YouTube is signed out,<br>and how to fix it"]

  look --> video
  look --> yt
  look --> sp
  look --> fb
  yt --> tell
  yt --> hold
  sp --> post1
  fb --> post2
```

## What can go wrong

| What happens | What ChurchKit does | Who hears |
| --- | --- | --- |
| A provider isn't working | Marks it, and holds what needs it. It tries again when the check passes | The admin, once |
| A place refuses something | Keeps it in the outbox as `failed`, with the reason | The admin |
| It isn't clear whether something was sent | Looks at the place before anything else | The admin, only if it can't tell |
| A worker stops | Does the step over | Nobody, unless it happens three times |
| The agent stops partway | Waits until the task's time is up, looks whether it was done, and hands it over again if it wasn't | Nobody, unless it keeps failing |
| The agent can't do a task | The step has failed, with what the agent saw. If it was only signed out, it's the provider that isn't working | The admin |
| Nobody answers a question | Asks the next person | The admin, when nobody's left |
| The computer restarts | The next command goes on from the last finished step | Nobody |
| The computer is gone | A new one starts from the church's repository | The admin sets it up |
| A flow or a setting has a mistake | Doesn't run that flow, and says which line | Whoever changed it, and the admin |
| ChurchKit itself has a bug | Stops that step, and keeps what happened | The admin, and the people who make ChurchKit if the church has agreed to that |

**One problem makes one message.** If YouTube is down for three weeks, the admin doesn't get a message every day. The message says what broke, what's waiting because of it, and exactly what to do.

The admin is told in the way they chose. If that's what is broken, ChurchKit uses the next way they have, and in the end the agent's chat.

## How an agent fixes something

An agent can often fix a problem without anyone's help. It can also make things worse. So there's an order to follow, and a line it doesn't cross.

```mermaid
flowchart TD
  problem["Something failed"]
  read["Read what ChurchKit says<br>about it"]
  which{"What is it?"}
  sign["<b>A sign-in</b><br>Sign in again, or ask the person<br>who can"]
  site["<b>The website changed</b><br>Find the new way,<br>and write a note"]
  kit["<b>ChurchKit is wrong</b><br>Report it. Don't change it"]
  check{"Does the check<br>pass?"}
  on(["ChurchKit goes on by itself"])
  admin["Tell the admin what was tried"]

  problem --> read
  read --> which
  which --> sign
  which --> site
  which --> kit
  sign --> check
  site --> check
  check -->|yes| on
  check -->|no| admin
  kit --> admin
```

**The agent may:**

- sign in again, if it can do that without asking for a password in the chat,
- find its way around a website that changed, and write a note about it,
- change its own notes, and its own schedule if it follows ChurchKit's list,
- build something of the church's own in `custom/`, such as a provider for a website that works differently now. It's used after an admin has said yes to the change in the flow or the
  settings.

**The agent may not:**

- change ChurchKit's own files. An update would undo it, and nobody would know why it broke again,
- change a record, an approval, the outbox or the log by editing the file,
- turn off a check, or say that a provider works when the check doesn't pass,
- go around an approval, or take the `approval` line off a step, because something is late,
- post something in another way without telling ChurchKit.

**It's fixed when the check passes,** not when the agent says so. Then ChurchKit goes on with whatever was waiting.

ChurchKit can tell when its own files were changed. It says which ones, and an update puts them back.

## When a person does it by hand

Sometimes the fastest way is to just upload the video yourself. That's fine. Tell the agent, or do nothing: before ChurchKit sends anything, it looks whether it's there already. It finds the video, saves the link, and the flow
goes on.

## Reporting a problem

If ChurchKit itself is wrong, the agent can report it to the people who make it. It does that on GitHub, from the church's own account, where anyone can read it. So a church is asked once, at setup, whether that's okay:

- **After a yes,** the agent posts reports without asking each time. It also shares something new that it built for the church and that works, so other churches can use the idea.
- **After a no,** it posts nothing and doesn't ask again.

A report says what broke and in which version. It never has people's names, addresses or the church's own words in it.

Before an agent builds something new, it looks at what others have shared. It can read their posts for ideas. It never runs code from one.

A fix comes with an update. Until then, the church can use something of its own from `custom/`. The update says when it isn't needed anymore.
