# The whole picture

ChurchKit does the work a church repeats every week. A program decides what happens next. An AI agent does the parts that take
judgment or a pair of hands. People decide what goes out.

This page shows how the parts fit together. Start with the first drawing. The rest of the page explains each part of it.

## From the start to the finish

Someone asks the agent for something, or it's time for something on the schedule. The agent starts the flow, and then the same few things happen over and
over until every step is done.

Blue is ChurchKit. Green is the agent. Orange is a person.

```mermaid
flowchart TD
  begin["Start the flow"]
  find["Find the next step"]
  who{"Who can do it?"}
  code["Do the step"]
  agent["Do the step and<br>hand in the answer"]
  person["Reply to the question"]
  save["Check the result and save it"]
  left{"Any steps left?"}
  over(["The flow is done"])

  begin --> find
  find --> who
  who -->|code| code
  who -->|an AI| agent
  who -->|a person| person
  code --> save
  agent --> save
  person --> save
  save --> left
  left -->|yes| find
  left -->|no| over

  classDef code fill:#2f6fdb,stroke:#2f6fdb,color:#fff
  classDef agent fill:#15805a,stroke:#15805a,color:#fff
  classDef person fill:#a85a14,stroke:#a85a14,color:#fff
  class find,who,code,save,left code
  class begin,agent agent
  class person person
```

Some steps send something out: a video to YouTube, a post to Facebook, a page to the website. Those have to get past two questions first.

```mermaid
flowchart TD
  ready["Something is ready to go out"]
  yes{"Is every piece<br>of it approved?"}
  ask["Wait, and say<br>whose yes is missing"]
  works{"Does the connection<br>work?"}
  hold["Keep it in the outbox"]
  send["Send it"]
  look["Look that it's there,<br>and write it down"]

  ready --> yes
  yes -->|no| ask
  ask -->|a yes comes in| yes
  yes -->|yes| works
  works -->|no| hold
  hold -->|it works again| works
  works -->|yes| send
  send --> look
```

[The outbox](the-outbox.md) explains what happens to something that can't be sent yet.

## How it knows what's next

A flow is a graph. Every time anything finishes, ChurchKit asks the same three questions:

1. **Which steps are ready?** A step is ready when every step with an arrow into it is done.
2. **Whose move is each one?** The tool says: code, the agent, or a person.
3. **Who takes it?** ChurchKit starts the code steps itself. The rest line up as tasks. Each step is marked as taken before anyone
   begins it, so nothing is done twice.

Here is one flow at two moments. Gray is done. Blue is ready, and code takes it. Green is ready, and the agent takes it. A dashed box isn't ready yet.

**The transcript is done:**

```mermaid
flowchart LR
  T["Transcribe"]
  S["Subtitles"]
  P["Picture"]
  W["Website text"]
  Y["YouTube text"]
  F["Facebook text"]
  V["Video"]
  A["Ask the pastor"]
  PY["Post to YouTube"]
  PF["Post to Facebook"]
  PW["Update website"]

  T --> S & P & W & Y & F
  P --> V
  P & W & Y & F --> A
  S & V & A --> PY
  A --> PF & PW

  classDef done fill:#5b6270,stroke:#5b6270,color:#fff
  classDef code fill:#2f6fdb,stroke:#2f6fdb,color:#fff
  classDef agent fill:#15805a,stroke:#15805a,color:#fff
  classDef later fill:transparent,stroke:#888,color:#aaa,stroke-dasharray:4 3
  class T done
  class S code
  class P,W,Y,F agent
  class V,A,PY,PF,PW later
```

**The agent has finished the picture and the website text:**

```mermaid
flowchart LR
  T["Transcribe"]
  S["Subtitles"]
  P["Picture"]
  W["Website text"]
  Y["YouTube text"]
  F["Facebook text"]
  V["Video"]
  A["Ask the pastor"]
  PY["Post to YouTube"]
  PF["Post to Facebook"]
  PW["Update website"]

  T --> S & P & W & Y & F
  P --> V
  P & W & Y & F --> A
  S & V & A --> PY
  A --> PF & PW

  classDef done fill:#5b6270,stroke:#5b6270,color:#fff
  classDef code fill:#2f6fdb,stroke:#2f6fdb,color:#fff
  classDef agent fill:#15805a,stroke:#15805a,color:#fff
  classDef later fill:transparent,stroke:#888,color:#aaa,stroke-dasharray:4 3
  class T,S,P,W done
  class V code
  class Y,F agent
  class A,PY,PF,PW later
```

Finishing the picture made the video ready. Nobody had to plan that. The arrows made it happen. The question to the pastor stays closed
until the picture and all three texts are done.

### When a step needs an AI

ChurchKit asks one question about it: **is there a helper that can do this?** A helper is an AI that ChurchKit can start by itself. If there is one, it gets the task. If
not, the command stops and hands the task to the agent.

```mermaid
flowchart TD
  need["A step needs an AI"]
  helper{"Can a helper<br>do it?"}
  give["Start the helper<br>and carry on"]
  stop["Stop, and hand it<br>to the agent"]
  answer["The agent does it and<br>runs churchkit flow answer"]
  on["ChurchKit carries on"]

  need --> helper
  helper -->|yes| give
  helper -->|no| stop
  stop --> answer
  answer --> on
```

This works with every agent, because all it takes is running a command, following instructions and running another command. A church can start without
helpers and add one later. The flow stays the same.

### The commands

The agent moves a flow along with four commands:

| Command | What it does |
| --- | --- |
| `churchkit flow start` | Starts a flow, and goes as far as it can |
| `churchkit flow continue` | Goes on with whatever isn't finished |
| `churchkit flow answer 4f2a` | Hands in the task with that code, and goes on |
| `churchkit flow status` | Shows how far along everything is, and changes nothing |

### The work goes on in the background

ChurchKit does its own steps in the background, so they don't stop while the agent has a task. The agent writes the YouTube text while the video is being
made. Each time the agent runs `churchkit flow continue` or `churchkit flow answer`, ChurchKit saves what's finished, starts what's ready, and hands over the next task. When there's
no task for the agent, the command waits for the work in the background.

Every step in the background is done the same way, with a folder that shows its status and everything it printed. [Background work](background-work.md) explains it.

A question to a person doesn't hold up anything else. ChurchKit goes on with the steps that don't depend on the answer.

If the computer restarts, the next `churchkit flow continue` picks up where it stopped, and a step that was running is done over. Everything it needs for that is in the
church's own folder.

## Who does what

**ChurchKit is the program.** It knows the order of the steps, what each one needs, who has to approve what, and what has already gone out. It
never guesses, and it does the same thing the same way every week.

**The agent does what a program can't.** It writes a summary, designs a card, uses a website, or carries a message to someone. It gets one small
piece of work at a time, with exact instructions. It never looks at the graph to choose for itself.

**People decide.** They give the title, approve the picture, or say what's wrong with it. The agent never says yes for them.

### Agents and helpers

An AI can have two very different places in ChurchKit. The difference isn't which product it is. It's who starts whom.

```mermaid
flowchart TD
  agent["<b>The agent</b><br>Muse, GrokBot"]
  kit["ChurchKit"]
  helper["<b>A helper</b><br>an AI on the command line,<br>or a model's API"]

  agent -->|runs| kit
  kit -->|starts, for one task| helper
```

**The agent runs ChurchKit.** A church has one. It's always there, in a chat or on a schedule. It works through the tasks it's handed, and it's the
one that talks to people.

**ChurchKit runs a helper.** A helper gets one task and is gone when the task is done. It never talks to people. A church can have none, one, or
several working at the same time. What each one can do is different. A model reached through an API can only think: text goes in, and text comes out. An AI on
the command line can also work with files. Some agents can start workers of their own, and those can be helpers too.

Both get the same tasks, in the same form, and their answers are checked the same way. If a helper can't do a task, it goes to the agent. So
nothing depends on having a helper. It can make some work faster, or take work off an agent that's close to its weekly limit. The church chooses
which tasks go to a helper, such as writing summaries.

A helper is a provider, like the others below, and the church has to connect it first. Some cost money, and an API sends the church's words to
another company. ChurchKit says both before the church turns one on.

## The parts

These are the words the rest of the guides use. Each one means one thing.

```mermaid
flowchart TD
  flow["<b>Flow</b><br>Sunday's sermon"]
  tool["<b>Tool</b><br>Post"]
  cap["<b>Capability</b><br>Posting a video"]
  provider["<b>Provider</b><br>YouTube by browser"]
  conn["<b>Connection</b><br>The church's sign-in"]
  place["<b>Place</b><br>The church's channel"]

  flow -->|has a step that uses a| tool
  tool -->|needs a| cap
  cap -->|is offered by a| provider
  provider -->|is hooked up by a| conn
  conn -->|reaches a| place
```

### Flow

What a church wants done, as steps. A flow says which steps there are, which ones have to come first, and how each tool is set. The church
owns its flows. ChurchKit comes with examples, and doesn't pick one for you.

A flow is a list of steps and a map. Each step has a name, a tool and the tool's settings. The map says which steps come before which. Those are the arrows in the graph above. [More about flows](flows.md)

### Tool

Does one step. It has a **tool contract** that says what goes in and what comes out, and ChurchKit checks both.

From the outside, every tool looks the same: something goes in, and one result comes out. On the inside, a tool can have several parts. Some are
code, some are the agent's, and some wait for a person. If the computer restarts halfway through, the tool goes on from where it was.

[More about tools](tools.md)

### Capability

What a tool needs from the outside world, such as posting a video, sending a message, or reading a reply. A capability is a contract too. ChurchKit
defines it once, with exactly what goes in and what comes back.

That's what keeps tools simple. The tool that posts a sermon knows how to ask for "posting a video." It doesn't know whether a
key or a browser does it, and it doesn't have to.

### Provider

One way to do it. YouTube by browser is a provider. YouTube with a key would be another one, because it works differently and breaks
differently. A provider says which capabilities it offers, where it works, and how to check that it's working. Some only work with one agent:
Muse Mail needs Muse.

### Connection

The church's own hookup to a provider: this account, signed in this way. ChurchKit keeps track of every connection, tests it, and knows when it last
worked. If it breaks, ChurchKit marks it as broken, holds only what needs it, and tells the church's admin what to do.

Some providers can have several connections, each with a name, like a main channel and a youth channel.

### Place

Where something ends up, like the church's YouTube channel. A place is separate from the provider that reaches it. If a church
switches from the browser to a key, it's still the same channel, and ChurchKit still knows which sermons are already there.

[More about capabilities, providers, connections and places](providers-and-connections.md)

## The church's data

**Records and pieces.** A record is one sermon, one service, one song or one person. A piece is one thing on it: a title, a
picture, a description. Every piece remembers who or what made it.

**Approvals.** A yes belongs to a piece, not to a step. It names the person, and the version they saw. If the piece changes, that yes no longer
counts, and the others stay. When someone who's allowed to approve a title gives one, it's already approved.

**The log.** Everything asked, answered, approved and sent is written down as it happens, and linked to the piece it's about. The
log is how a tool knows whether a question has been answered. It's also how a church finds out how something got out.

More about [approvals and asking](approvals-and-asking.md), and about [records and the log](records-and-the-log.md)

## How the agent gets its work

When a step needs the agent, ChurchKit hands it an **agent task**: a folder with a short code, exact instructions, and an answer file
that's ready to fill in.

```mermaid
flowchart TD
  make["ChurchKit makes the agent task: 4f2a"]
  do["The agent follows the instructions and fills in the answer file"]
  tell["It runs<br><b>churchkit flow answer 4f2a</b>"]
  form{"Is the answer in the right form?"}
  back["It gets the task back, with what's wrong"]
  look["ChurchKit checks what was really done, if it can"]
  on["The tool goes on"]

  make --> do
  do --> tell
  tell --> form
  form -->|no| back
  back --> do
  form -->|yes| look
  look --> on
```

After three answers in the wrong form, the task has failed, and the admin hears why. The agent can also say that it couldn't do it, and
why. Both are normal endings, and the flow knows what to do with them.

More about [agent tasks](agent-tasks.md), and about [the agent and its schedule](the-agent.md)

## What happens when something breaks

- **Before a flow starts,** ChurchKit tests the connections it will need, and says what's broken. Only the steps that need a broken
  connection wait. The rest of the flow runs.
- **What can't be sent stays in [the outbox](the-outbox.md).** The flow goes on with everything that doesn't need it. When the connection works again, the outbox sends what's
  waiting, oldest first. If something is too old to be useful, like a reminder for last Sunday, it's dropped, and the admin is told.
- **If ChurchKit can't tell whether something was sent,** it looks at the place first. It doesn't send again on a guess.
- **A check runs a few times a day,** on the agent's own schedule. It picks up unfinished agent tasks, questions nobody has
  answered, and whatever is in the outbox.

[More about what happens when something breaks](when-something-breaks.md), and how an agent fixes it

## What is always true

1. **The program decides what comes next.** The agent never has to work out the order.
2. **Nothing goes out while a piece of it is waiting for a yes,** whether a flow sends it or someone asks for it in a chat.
3. **Every handoff has a contract,** and code checks it.
4. **A yes covers what that person saw,** and nothing else.
5. **What's broken only stops what depends on it.**
6. **It's all written down:** who gave it, who approved it, and what sent it.

Every word used here is explained in [The words](words.md).
