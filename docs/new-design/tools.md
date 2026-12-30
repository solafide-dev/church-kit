# Tools

A tool does one step. Transcribing is a tool. So are making a picture, asking for approval, and posting. ChurchKit comes with a set of them, and a church can add its own.

Every tool follows the same pattern, so a flow never has to know what's inside one.

## The outside: a contract

```mermaid
flowchart LR
  in["<b>In</b><br>the pieces it needs<br>and its settings"]
  tool["<b>The tool</b>"]
  out["<b>Out</b><br>the pieces it makes,<br>or what went wrong"]

  in --> tool
  tool --> out
```

The **tool contract** says exactly what goes in and what comes out. ChurchKit checks both sides. A tool that needs a transcript never starts without one. A tool that says it makes a
title of up to 100 characters can't hand back one that's longer.

Two tools with the same contract can take each other's place in a flow.

## The inside: parts

A simple tool does one thing. A bigger one has several **parts**, and each is done by code, by an AI, or by a person. This is what's inside "Post":

```mermaid
flowchart TD
  yes{"Is every piece<br>approved?"}
  refuse(["Not started: whose yes<br>is missing"])
  up{"Is it up already?"}
  send["Send it"]
  box(["In the outbox:<br>it goes out later"])
  look{"Is it there,<br>and is it right?"}
  fix["Correct what's wrong, once"]
  link(["Done: here's the link"])
  failed(["Failed: here's why"])

  yes -->|no| refuse
  yes -->|yes| up
  up -->|yes| look
  up -->|no| send
  send -->|sent| look
  send -->|the place can't be reached| box
  look -->|yes| link
  look -->|no| fix
  fix --> look
  look -->|still not right| failed
```

"Send it" can be a program or the agent in a browser. The tool is the same either way.

- **As much as possible is code.** The agent only gets the parts that need judgment or a pair of hands.
- **The tool decides what happens next,** not the agent.
- **It remembers where it was.** After a restart, a tool goes on from the part it was at. It doesn't ask or post again.
- **It ends as done,** with a result that fits the contract, **or as failed,** with the reason. A tool that sends can also end with its work in [the outbox](the-outbox.md).

## What a tool says about itself

Each tool has a folder with a `tool.toml` in it:

| Field | What it says |
| --- | --- |
| `name`, `title`, `about` | What it's called, and what it does, in a sentence |
| `needs` | Pieces that have to be there |
| `uses` | Pieces it uses if they're there |
| `gives` | Pieces it makes |
| `made_from` | Pieces the result depends on. If one of them changes, the result is out of date |
| `capabilities` | What it needs from the outside world, such as `post-video` ([Providers and connections](providers-and-connections.md)) |
| `settings` | Each setting, with what it does, what it is if you don't choose, and what's allowed |
| `parts` | The parts inside, in order, and who does each one: code, an AI or a person |
| `ready` | How to tell, before a flow starts, whether it can run with these settings |
| `quiet_for` | How long it may go without any progress before it counts as stuck |
| `heavy` | Whether it needs most of the computer, like transcribing |
| `try_again` | Which problems are worth another try, like a dropped connection |
| `late` | Only for tools that send: what to do when it's late |
| `there_already` | Only for tools that send: what to do if it's there already |

Each capability says whether it sends something out. A tool that uses one of those and doesn't fill in `late` and `there_already` isn't allowed to run, and ChurchKit says what's missing. A tool only gets the connections for the capabilities it names.

## Settings

A setting can be given in three places. The closest one wins:

1. on the step in the flow, for that step only,
2. in the church's settings, `config/<tool>.toml`, for the whole church,
3. in the tool itself, for everyone who hasn't chosen.

The church's settings are chosen when the tool is set up, and changing them later takes an admin's yes.

## What tools do

| Kind | What they do |
| --- | --- |
| **Take in** | Bring in a recording, an order of service, songs, or sermons that are already posted |
| **Make** | Transcripts, subtitles, pictures, videos, clips, bulletins, slides, the website |
| **Write** | Summaries, topics, and the words for each post |
| **Ask** | Get approval, find a missing piece, or ask a question |
| **Send** | Post, publish, email, file, remind, and tell |
| **Look** | Find a post that's already up, and check what's there |
| **Save** | Save the church's work to its own repository, and bring in what others saved |

Everything that reaches the outside world is a tool, even telling an admin that something broke. There's no other way out.

[The tools](../tools.md) lists every one of them with its settings.

## A church's own tool

A church can add a tool in `custom/tools/`. It follows the same pattern and gets the same checks: approvals, the outbox, workers, agent tasks and the log all work without any extra effort. An update never
touches it.

It has to send things the same way as every other tool, through a capability. ChurchKit can't stop a program that someone wrote to go around it, so a church's own tool is looked over before it's used, and an admin says yes to it.
