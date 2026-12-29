# The whole picture

ChurchKit does the work a church repeats every week. A program decides what happens next. An AI agent does the parts that take
judgment or a pair of hands. People decide what goes out.

This page shows how the parts fit together. Start with the first drawing. The rest of the page explains each part of it.

## From the start to the finish

```mermaid
flowchart TD
  start(["A person asks,<br>or a schedule fires"])
  agent["The church's agent"]
  kit["ChurchKit reads the flow<br>and picks the next step"]
  tool["A tool does the step"]
  check{"Does the step<br>send something out?"}
  save["The result is saved<br>with the church's records"]
  yes{"Is every piece<br>approved?"}
  ask["It waits. The kit says<br>whose yes is missing"]
  outbox["The outbox sends it"]
  place(["YouTube, Facebook,<br>Drive, the website"])

  start --> agent
  agent -->|runs go| kit
  kit --> tool
  tool --> check
  check -->|no| save
  check -->|yes| yes
  yes -->|no| ask
  yes -->|yes| outbox
  outbox --> place
```

After each step, ChurchKit picks the next one, until nothing is left that can be done. Steps that don't depend on each other don't wait for
each other. If one is stuck, the rest go on.

## Who does what

**ChurchKit is the program.** It knows the order of the steps, what each one needs, who has to approve what, and what has already gone out. It
never guesses, and it does the same thing the same way every week.

**The agent does what a program can't.** It writes a summary, designs a card, uses a website, or carries a message to someone. It gets one small
piece of work at a time, with exact instructions.

**People decide.** They give the title, approve the picture, or say what's wrong with it. The agent never says yes for them.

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

A flow isn't a list to work down. It's a graph: each step names the steps it comes after. That's how ChurchKit knows that
the video can be made while the posts are being written, and that neither may go out before the pastor's yes.

### Tool

Does one step. It has a **tool contract** that says what goes in and what comes out, and ChurchKit checks both.

From the outside, every tool looks the same: something goes in, and one result comes out. On the inside, a tool can have steps of its own. Some are
code, some are the agent's, and some wait for a person. If the computer restarts halfway through, the tool goes on from where it was.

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

## The church's data

**Records and pieces.** A record is one sermon, one service, one song or one person. A piece is one thing on it: a title, a
picture, a description. Every piece remembers who or what made it.

**Approvals.** A yes belongs to a piece, not to a step. It names the person, and the version they saw. If the piece changes, that yes no longer
counts, and the others stay. When someone who's allowed to approve a title gives one, it's already approved.

**The log.** Everything asked, answered, approved and sent is written down as it happens, and linked to the piece it's about. The
log is how a tool knows whether a question has been answered. It's also how a church finds out how something got out.

## How the agent gets its work

When a step needs the agent, ChurchKit hands it an **agent task**: a folder with a short code, exact instructions, and an answer file
that's ready to fill in.

```mermaid
flowchart TD
  make["ChurchKit makes the<br>agent task: 4f2a"]
  do["The agent follows the<br>instructions and fills in<br>the answer file"]
  tell["It runs<br><b>churchkit answer 4f2a</b>"]
  form{"Is the answer<br>in the right form?"}
  back["It gets the task back,<br>with what's wrong"]
  look["ChurchKit checks what was<br>really done, if it can"]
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

## What happens when something breaks

- **Before a flow starts,** ChurchKit tests the connections it will need, and says what's broken. Only the steps that need a broken
  connection wait. The rest of the flow runs.
- **What can't be sent stays in the outbox.** The flow can still finish. When the connection works again, the outbox sends what's
  waiting, oldest first. If something is too old to be useful, like a reminder for last Sunday, it's dropped, and the admin is told.
- **If ChurchKit can't tell whether something was sent,** it looks at the place first. It doesn't send again on a guess.
- **A check runs a few times a day,** on the agent's own schedule. It picks up unfinished agent tasks, questions nobody has
  answered, and whatever is in the outbox.

## What is always true

1. **The program decides what comes next.** The agent never has to work out the order.
2. **Nothing goes out while a piece of it is waiting for a yes,** whether a flow sends it or someone asks for it in a chat.
3. **Every handoff has a contract,** and code checks it.
4. **A yes covers what that person saw,** and nothing else.
5. **What's broken only stops what depends on it.**
6. **It's all written down:** who gave it, who approved it, and what sent it.
