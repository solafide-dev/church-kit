# Tools

A tool does one thing: it transcribes a recording, makes a picture, or posts a video. Every step in a flow uses one.

## Who does it, and what

A tool is always called by two names with a dot between them:

```text
whisper.transcribe
churchkit.make-subtitles
youtube.post-video
```

**Before the dot is who does it:** a [provider](providers.md) that the church has set up. ChurchKit is one too. It's always there, and it does things like making subtitles.

**After the dot is what gets done.** That name stands for a contract.

## The name is the contract

```mermaid
flowchart LR
  in["<b>In</b><br>the data it needs<br>and its settings"]
  tool["<b>post-video</b>"]
  out["<b>Out</b><br>what it makes,<br>or what went wrong"]

  in --> tool
  tool --> out
```

A **contract** says exactly what goes in and what comes out. ChurchKit checks both sides. `transcribe` always takes a recording and always gives back a transcript in the same form, no matter who does it.

That's what makes it easy to switch. If a church wants another transcriber, it changes `whisper.transcribe` to `cohere.transcribe`, and nothing else in the flow has to change.

There's one rule for names:

- **If a tool uses a name from ChurchKit's list, it keeps ChurchKit's contract.** If it doesn't, ChurchKit won't load it, and says what doesn't fit.
- **A tool that does something else needs a name of its own.** A provider can offer as many of those as it wants.

So the same name never means two things. If an update brings a name that a church already uses for something different, ChurchKit says so before the update takes effect. The agent renames the church's tool, or makes it fit. Until then, the church stays
on the version it has.

## ChurchKit's list

**Bringing something in**

| Tool | What goes in | What comes out |
| --- | --- | --- |
| `take-in-recording` | Where to look | The newest recording |
| `list-sermons` | A channel, a playlist or a feed | Each sermon there, with its title, date and length |
| `get-recording` | One of them | The recording |
| `read-service` | A date | The order of service |
| `read-songs` | A service, or the whole library | The songs, with their words |

**Making something**

| Tool | What goes in | What comes out |
| --- | --- | --- |
| `level-audio` | A recording | The recording, evened out |
| `transcribe` | A recording | The transcript, with the time of each sentence |
| `make-subtitles` | A transcript | Subtitles |
| `write-summary` | A transcript | A summary and topics |
| `write-posts` | A transcript, and what the posts are for | The words for each one |
| `make-card` | A title | The picture |
| `make-video` | A recording and a picture | The video |
| `make-website` | The church's sermons | The finished website |

**Putting something where people see it**

| Tool | What goes in | What comes out |
| --- | --- | --- |
| `post-video` | A video and a title. It can use words, a picture, subtitles, and the day it was preached | The link, and when it went up |
| `post-audio` | A recording and a title. It can use words and a picture | The same |
| `post-message` | Words. It can use a picture, a video or a link | The same |
| `post-short` | An upright video and its words | The same |
| `post-story` | A picture or a short video | When it went up, and when it's gone again |
| `find-post` | A sermon or a clip | The link, or "not there" |
| `read-post` | A link | What's really there: the title, the words, and who can see it |
| `change-post` | A link, and what should be different | What's there now |
| `hide-post` | A link | Whether it's hidden |
| `publish-website` | The finished website | The address, and which version is up |

**Reaching a person**

| Tool | What goes in | What comes out |
| --- | --- | --- |
| `ask` | A question, and who it's for | Their answer |
| `send-message` | A person, the words, and any files | That it was sent |
| `read-replies` | A message that was sent | Each reply, word for word |
| `wait-for` | Something that has to be true | That it is |

**Files and the church's own work**

| Tool | What goes in | What comes out |
| --- | --- | --- |
| `list-files` | A folder | The files in it |
| `get-file` | A file | The file, on this computer |
| `put-file` | A file, a folder and a name | Where it is now |
| `save-work` | The church's changed files | That they're saved, and as which version |
| `get-work` | Nothing | What others have saved |

**Doing an agent task**

| Tool | What goes in | What comes out |
| --- | --- | --- |
| `think` | An agent task that only takes words | The answer |
| `use-files` | An agent task with files on this computer | The answer, and the files it made |
| `use-a-browser` | An agent task on a website | The answer |

These three are for [helpers](agent-tasks.md#helpers).

A file that's put in a folder always has its date and its sermon in its name, so this week's never replaces last week's.

### When it doesn't work

Every tool can also end without a result. It says which kind it is, and why:

| It says | What ChurchKit does |
| --- | --- |
| **The provider isn't working** | Marks it as broken. What was going out waits in [the outbox](the-outbox.md) |
| **It was refused** | The step has failed, and the admin hears why |
| **It isn't clear what happened** | Looks before it does anything else |

## The inside: parts

A simple tool does one thing. A bigger one has several **parts**, and each is done by code, by an AI, or by a person. A tool can also use other tools. `ask` uses `send-message` and `read-replies`, from whichever provider reaches that
person.

- **As much as possible is code.** The agent only gets the parts that need judgment or a pair of hands.
- **The tool decides what happens next,** not the agent.
- **It remembers where it was.** After a restart, a tool goes on from the part it was at. It doesn't ask or post again.

## Approving what a tool makes

A tool never asks for approval itself, and doesn't know whether anyone will. That's up to the step. If the step has an `approval` line, ChurchKit shows people what the tool made. If they want a change, the tool runs again and gets their note
([Approvals and asking](approvals-and-asking.md)).

## Tools that send

Some things are the same for everything that goes out, whether it's a video or a bulletin. So the provider doesn't do them. ChurchKit does, around every tool that sends:

```mermaid
flowchart TD
  yes{"Is any piece still<br>waiting for a yes?"}
  refuse(["Not started: whose yes<br>is missing"])
  up{"Is it up already?"}
  send["<b>The provider sends it</b>"]
  box(["In the outbox:<br>it goes out later"])
  look{"Is it there,<br>and is it right?"}
  fix["Correct what's wrong, once"]
  link(["Done: the link is saved"])
  failed(["Failed: here's why"])

  yes -->|yes| refuse
  yes -->|no| up
  up -->|yes| look
  up -->|no| send
  send -->|sent| look
  send -->|it can't be reached| box
  look -->|yes| link
  look -->|no| fix
  fix --> look
  look -->|still not right| failed
```

A provider only does the one part in the middle, and tells ChurchKit how to look. No provider can go around an approval or post something twice, because neither one is up to the provider.

## What a tool says about itself

| Field | What it says |
| --- | --- |
| `name`, `title`, `about` | What it's called, and what it does, in a sentence |
| `needs` | Data that has to be there |
| `uses` | Data it uses if it's there |
| `gives` | What it makes |
| `settings` | Each setting, with what it does, what it is if you don't choose, and what's allowed |
| `calls` | Other tools it uses |
| `parts` | The parts inside, in order, and who does each one: code, an AI or a person |
| `installed` | Programs it can't run without, like ffmpeg. ChurchKit makes sure they're there |
| `quiet_for` | How long it may go without any progress before it counts as stuck |
| `heavy` | Whether it needs most of the computer, like transcribing |
| `try_again` | Which problems are worth another try, like a dropped connection |
| `sends` | Whether it sends something out |
| `late` | If it sends: what to do when it's late |
| `there_already` | If it sends: what to do if it's there already |

For a name on ChurchKit's list, `needs`, `uses`, `gives`, `sends` and `there_already` are in the contract, so the provider doesn't write them again. It can offer more settings than the contract has, like a YouTube playlist. It can't need more data than the contract has,
because then switching to it would break a flow.

If the result was made from something that has changed, it's out of date. ChurchKit knows what it was made from: everything the tool needed or used.

## Settings

A setting can be given in three places. The closest one wins:

1. on the step in the flow, for that step only,
2. with the provider that the church set up, for everything it does,
3. in the tool itself, for everyone who hasn't chosen.

Changing one later takes an admin's yes.
