# Tools and providers

Every step in a flow uses a **tool**: something that transcribes a recording, makes a Sermon Title Card, or posts a video. A **provider** is whoever does the work of that tool. The two always go together.

**Decided on this page:**

- Every tool is offered by a provider, and all of them have the same shape of contract.
- It's written `whisper.transcribe`: who does it, and what. The name of a tool stands for its contract. A tool with another contract needs another name.
- Something is a provider if a church would ever choose it.
- A church sets up a provider with an id, and can set up the same one twice. Each one is a file of its own, in `config/providers/`.
- One provider is one way. It never tries a second way by itself.
- Inside a tool, there can be several parts. Some take the agent or a person. A tool can use other tools.
- Approvals, the outbox and looking whether something is up already are ChurchKit's work, and not the provider's.
- Every provider has a check.
- Setting up a provider ends with steps that show that it works, like a short test video that's deleted afterward. A flow gives the first post no special treatment.
- What an agent did is always checked by code if it can be.
- A church can build tools and providers of its own.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- If the agent checks a provider, a plain "Are we still connected?" is enough.
- The id stays if the way changes. A provider can take more than the contract gives, and never needs more.
- If an update brings a name that a church already uses for something else, the church stays on its version until that's settled.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## Who does it, and what

```text
whisper.transcribe
churchkit.make-subtitles
main-channel.post-video
```

**Before the dot is who does it:** a provider that this church has set up. ChurchKit is one too. It's always there, and it does things like making subtitles.

**After the dot is what gets done.** That name stands for a contract.

### What makes something a provider

Ask one question: **would a church ever choose it?**

- **Whisper is a provider.** It transcribes. Something else could do that too, and it might be faster, cost more, or send the recording to another company. A church can choose.
- **ffmpeg isn't.** It's a program that ChurchKit uses to work with sound and video. No church needs to pick another one, so it's only something that has to be installed.

It doesn't matter whether a provider is on the internet or on the church's own computer.

## The contract

A **contract** says exactly what goes in and what comes out. ChurchKit checks both sides. `transcribe` always takes a recording and always gives back a transcript in the same form, no matter who does it.

```yaml as=contract
name: make-title-card
title: Make the Sermon Title Card
about: Makes the Sermon Title Card from the sermon's details, in the church's look.
works_on: [sermon]
needs: [record.title]
uses: [record.passage, record.speaker, record.date]
reads: [look, church]
gives: [record.title_card]
remade_with: [record.title, shown]
returns:
  shown:
    type: array
    items: { $ref: "common.schema.json#/$defs/field" }
    description: Which fields of the sermon are on this card.
people_see_it: true
question: Is this Sermon Title Card okay?
```

- **`needs`** is what it can't work without. A step with this tool doesn't run before that's there. What it can't work without only in one case is in `needs_when`, like the Sermon Title Card for a video from sound alone.
- **`uses`** is what it takes along if it's there.
- **`reads`** is what else it looks at, apart from the record: the church's look, its list of topics, all of its sermons.
- **`gives`** is what's there when it's done. `may_give` is what it makes if it can, like a passage that it found in the transcript. A step can leave something of that out, with `exclude`.
- **`remade_with`** says which changes make its result [out of date](data.md#whats-out-of-date). `shown` stands for the fields that the tool says it showed. A card with only the title on it isn't made again because the passage was corrected.
- **`rules`** is what always holds for whoever does it, like "Only what's in the transcript." They're in every agent task that's written from the contract, also in a church's own.

[The contract, field by field](tool-files.md#contract), has the rest. [The list of tools](tool-list.md) has the contract of every tool that comes with ChurchKit.

> **Open:** [Which tools are there, and what are they called?](open-questions.md#tool-names)

### How a contract names a field

| Written like this | It means |
| --- | --- |
| `record.title` | A field of the record that the step works on. In the flow of a sermon, that's [each of its clips](flows.md#a-step-that-works-on-several-records) for a tool that works on clips. If the tool works on several kinds, every one of them has that field |
| `sermon.date` | The same, but only when it works on that kind |
| `church.sermon_website` | A field of the one record for the church, whatever the step works on |
| `record.sermon.transcript` | A field of another record that this one points to |
| `record.songs.*.song.parts` | The same for each one in a list: the words of every song in the service |
| `record.media.timed_on.sermon_bounds` | `timed_on` stands for one copy of the sermon: the one that its transcript was made from |
| `new.title` | A field of a record that the tool begins |
| `record.posts.this.words` | `this` stands for the provider and the tool of the step. For `main-channel.post-video`, it's `sermon.posts.main-channel.post-video.words` |
| `record.posts.{for}.words` | `{for}` stands for what the step's setting `for` says. If that's a list, it's one field for each. If the setting is left out, the line doesn't count |

### The name is the contract

If a church wants another transcriber, it changes `whisper.transcribe` to `cohere.transcribe`, and nothing else in the flow has to change. That only works if a name always means the same thing. So there are two rules:

- **A tool with a name from ChurchKit's list keeps ChurchKit's contract.** If it doesn't, ChurchKit won't load it, and says what doesn't fit.
- **A tool that does something else needs a name of its own,** and brings its own contract.

If an update brings a name that a church already uses for something different, ChurchKit says so before the update takes effect. The agent renames the church's tool, or makes it fit. Until then, the church stays on the version it has.

A provider can take more than the contract gives, like a YouTube playlist. It can never need more. What it can't do without is set when it's set up.

## Inside a tool

From the outside, a tool is one thing: something goes in, and something comes out. Inside, it can have several **parts**, one after the other. Each part is done by code, by an AI, or by a person.

**The part that an AI does is called an [agent task](agent-tasks.md).** It's never more than that: one part of one tool that's running.

```mermaid
flowchart TB
  subgraph flow["<b>Flow</b>: Sunday's sermon"]
    direction TB
    other["other steps"]
    subgraph step["<b>Step</b>: title-card"]
      direction TB
      subgraph tool["<b>Tool</b>: churchkit.make-title-card"]
        direction TB
        p1["<b>Part 1</b>: design the card<br>an agent task"]
        p2["<b>Part 2</b>: draw it, and check that it can be read<br>code"]
        p1 --> p2
      end
      yes["<b>Approval</b>: an elder says yes"]
      p2 --> yes
    end
    other ~~~ step
  end
  classDef agent fill:#15805a,stroke:#15805a,color:#fff
  classDef code fill:#2f6fdb,stroke:#2f6fdb,color:#fff
  classDef person fill:#a85a14,stroke:#a85a14,color:#fff
  class p1 agent
  class p2 code
  class yes person
```

- **As much as possible is code.** The agent only gets the parts that need judgment or a pair of hands.
- **The tool decides what happens next,** not the agent.
- **It remembers where it was.** After a restart, a tool goes on from the part it was at. It doesn't ask or post again.
- **A tool can use other tools.** `folder.publish-website` uses `make-website`. A tool that's used that way gets its settings from the church's own file for that provider.
- **A tool never asks for approval,** and doesn't know whether anyone will. That's up to the step.
- **A tool never contacts anyone.** If it needs something from a person, it says so and ends. [ChurchKit says whom to ask and how](approvals.md#asking-and-telling), and the agent sends it and brings the answer back. That's true for `churchkit.ask` and `churchkit.notify` as well: they only say what a person is asked or told, and whom.

Not every part is always needed. If a church uses one design for all of its Sermon Title Cards, there's nothing to design, and that part is skipped.

## How a tool can end

| It ends with | What it means | What ChurchKit does |
| --- | --- | --- |
| `done` | The result is complete. It can also say what it looked for and didn't find | Checks it against the contract and saves it |
| `not-yet` | Nothing is there yet, like a recording that hasn't been uploaded | The step waits, and [looks again](flows.md#when-something-isnt-there-yet) |
| `asks` | A person has to choose, like between two recordings that could both be right | [Says whom to ask](approvals.md#asking-which-one-it-is). The agent does, and the tool begins again with the answer |
| `provider` | The provider isn't working: nobody can reach it, or it wants someone to sign in | Marks the provider as broken. What was going out waits in [the outbox](outbox.md) |
| `refused` | The provider said no, like to a video that's too long | The step has failed |
| `not-clear` | Nobody knows whether it was sent | Looks whether it's there before it does anything else. If nobody can tell, [a person decides](lists.md#not-sure): post it again, or leave it |
| `unusable` | What the agent made in the part before can't be used, like a design whose words don't fit | [The agent does that part again](agent-tasks.md#checking-the-answer), with what's wrong. It counts as an answer that didn't fit, and after three of those, the step has failed |
| `data` | What it was given can't be used, like a silent recording | The step has failed |
| `computer` | The disk is full, or a program is missing | Only the steps that need it wait |
| `churchkit` | ChurchKit itself has a bug | The step has failed. [The bug is kept](trouble.md#when-churchkit-is-wrong) so that it can be reported |
| `own` | Something that the church built has a bug | The step has failed, and the agent can fix it |

**The agent sees what failed and why, and decides whether to try again** ([Running](running.md#when-a-worker-doesnt-finish)). A problem that could go away, like a dropped connection, is worth another try. If the agent can't fix it, the admins get [one plain message](lists.md#trouble): what broke, what's waiting because of it, and what to do.

### What a tool noticed

A tool can also leave **notes**: things that a person should know, like "The recording is silent for 40 seconds near the start." What the agent wrote under `noticed` in an answer is a note too.

A note stays with the run, together with the field that it's about. It's shown with every question about something that was made from that field. The agent gets the notes, too. If something looks wrong to it, it [brings it up](lists.md#noticed), and if it looks wrong enough, it puts [the flow on hold](lists.md#on-hold). No note stops anything by itself. If someone used the tool by itself, its notes are printed, and they're in the log.

## Tools that send

Some things are the same for everything that goes out, whether it's a video or a bulletin. So no provider does them. ChurchKit does, around every tool that sends:

```mermaid
flowchart TD
  hold{"Does anything hold it,<br>like a flow on hold?"}
  held(["It waits until<br>that's settled"])
  yes{"Is anything in it still<br>waiting for a yes?"}
  refuse(["Not started: whose yes<br>is missing"])
  up{"Is it up already?"}
  send["<b>The provider sends it</b>"]
  box(["In the outbox:<br>it goes out later"])
  look{"Is it there,<br>and is it right?"}
  ask{"A person decides:<br>post it again, or leave it?"}
  left(["It isn't sent again"])
  fix["The agent sees what's wrong,<br>and decides"]
  link(["Done: the link is saved"])
  told(["The admins hear<br>what's wrong"])

  hold -->|yes| held
  hold -->|no| yes
  yes -->|yes| refuse
  yes -->|no| up
  up -->|yes| look
  up -->|no| send
  up -->|nobody can tell| ask
  send -->|sent| look
  send -->|it can't be reached| box
  look -->|yes| link
  look -->|no| fix
  look -->|nobody can tell| ask
  ask -->|post it again| send
  ask -->|leave it| left
  fix -->|it puts it right| look
  fix -->|it can't| told
```

Everything that can hold it is on [one list](outbox.md#before-anything-is-sent).

A provider only does the one thing in the middle, and tells ChurchKit how to look. It can't go around an approval or post something twice, because neither one is up to the provider.

**Before it's sent, ChurchKit also checks the limits.** YouTube takes 100 characters for a title. The provider says so in its `limits`, and the check comes when the words are written, before anyone is asked to approve them.

[The outbox](outbox.md) has the rest.

## One provider is one way

YouTube in a browser and Facebook with a token are providers. "YouTube" isn't, because there are several ways to use it. They need different things, they break differently, and they're fixed differently.

**A provider never tries a second way by itself.** If it can't do the work, it says so, and what was going out waits. If a church really needs a second way, there are two:

- **It changes the provider under the same id.** `facebook` goes from the browser to a token. What's waiting in the outbox then goes out the new way. If the new one can't do something that the church uses, like posting a message without a video, ChurchKit lists those steps and what's waiting for them first.
- **It builds a step of its own that tries one and then the other.** The admins hear [each time that the second one was used, and why](lists.md#second-way-used).

> **Open:** [Can a church have a second way for when the first one fails?](open-questions.md#second-way)

[The list of providers](provider-list.md) has all of the ones that come with ChurchKit, with what each one needs, what it can't take, and how it's checked. [What a provider says about itself](tool-files.md#provider) has the fields.

## A configured provider

A **configured provider** is one that this church has set up. It has an id, and that's what stands before the dot. Each one is a file, like `config/providers/main-channel.yaml`:

```yaml as=configured-provider
id: main-channel
provider: youtube-browser
account: Grace Church
settings:
  visibility: public
  playlist: Sermons
looks_with: youtube-public
```

```mermaid
flowchart LR
  p["<b>Provider</b><br>YouTube by browser<br>comes with ChurchKit"]
  a["<b>Configured provider</b><br>main-channel"]
  b["<b>Configured provider</b><br>youth-channel"]
  s1["main-channel.post-video"]
  s2["youth-channel.post-video"]

  p -->|set up as| a
  p -->|set up as| b
  a --> s1
  b --> s2
```

- **The same provider can be set up twice,** for a main channel and a youth channel. If a church only has one, the id can simply be `youtube`.
- **The id stays, even if the way changes.** If a church goes from the browser to a token, its flows still say `facebook.post-video`, and ChurchKit still knows which sermons are there.
- **`account` says whose it is:** the name of the channel, the page or the mailbox. Every check and every runbook goes by it, so nothing gets posted on the wrong channel.
- **There's never a key, a password or a code in it.**

`churchkit.yaml` in the same folder has this church's settings for ChurchKit's own tools. It isn't needed until the church wants something different.

### Looking is different from sending

The agent may post a video in a browser, but YouTube's public pages can show that it's really there, and code can read those. That's what `looks_with` is for: another configured provider that sees the same account.

It's only for looking **afterward.** Public pages don't show a draft, or a video that only people with the link can see. So before something is sent, and after a sending that broke off, the provider that posts looks itself. Only it can see everything.

If only the agent can look, it gets a separate agent task with a plain question: is it there, and what's its link?

What the other one finds is a copy of its own in `sermon.media`, with its own address. An episode's sound file has one address at Spotify and another one in the podcast's feed, and the website needs the second one.

> **Open:** [Can one provider post and another one look?](open-questions.md#look-with)

### Where a key is

A key opens something without a person, like a token for the church's Facebook page. ChurchKit looks for it in this order:

1. in the computer's environment,
2. in the file `.env` in the church's folder, which is never saved to the repository,
3. in the agent's own safe storage, if it has one.

Each provider says what its key is called, like `FACEBOOK_PAGE_TOKEN`. If a church sets up two pages, the second one needs a name of its own, and its file says so under `keys`.

**How it gets there.** The agent makes the key in its own browser, if it can, and saves it with a command that doesn't print it. If a person has to make it, `churchkit provider add` says which file to put it in, or opens the page of the agent's own storage. If the agent can't keep a key by itself, it can be posted in the chat to be copied. A password never.

**Who uses it.** A tool's code never gets a key. ChurchKit uses it, and the provider says which kind it is:

| Kind of key | What ChurchKit does with it |
| --- | --- |
| `header` | A token. ChurchKit puts it in the header of [the request](#what-the-code-gets-and-what-it-hands-back) that the code hands over. If it's in the agent's own storage, that storage does it, with the command in [`config/agent.yaml`](church-files.md#the-agent) |
| `address` | An address that is itself the key, like the one that starts a build at a web host. ChurchKit sends the request there |
| `password` | The password of a mail server. ChurchKit signs in there |
| `file` | A key file for `ssh`. Only its owner can read it, it's outside the church's folder, and what's kept under its name is the path |
| `git` | A token that ChurchKit hands to `git` when it asks for one |

A key is never on a command line, and only goes to the addresses that the provider names in `reaches`.

**When it ends.** If a key ends on a certain day, ChurchKit writes that down when it's set up, and the admins hear it [two weeks before](lists.md#key-ends). If one ever gets out, the admin hears right away that it has to be made new. Deleting the file isn't enough.

> **Open:** [Where are keys kept, how do they get there, and who notices when one ends?](open-questions.md#keys)

## Is it working?

ChurchKit keeps track of that for each configured provider, so nobody has to remember what's signed in where. It knows whether it works, when it last did, and when it was last checked. That's in [a file for each one](work-files.md#how-a-provider-is-doing).

```mermaid
flowchart TD
  new["new"]
  works["works"]
  broken["broken"]
  off(["off"])

  new -->|the check passes| works
  works -->|the check fails,<br>or the work does| broken
  broken -->|the check passes| works
  works -->|the church turns it off| off
  broken -->|the church turns it off| off
  off -->|the church turns it on| new
```

It only counts after its check has passed.

- **If code does the work,** code checks it: it asks who's signed in.
- **If the agent does the work,** it gets an agent task with a plain question, like "Are we still connected, and which channel is it?" ChurchKit checks that the answer is filled in. The provider says if one has to match something: the channel's name has to be the `account`.

**A check never posts or changes anything,** apart from a small file that it puts in a folder and takes away again. It's done:

- before a flow, if the flow's own work needs that provider and code can do the check,
- before the outbox sends something with it,
- when something waits for a provider that's `broken`, at the agent's [looks at what's open](agent.md#the-schedule), a few times a day,
- once a week for the ones that haven't been used.

**A tool can have a look of its own,** for the settings that it's used with: is the playlist there, or the folder for finished recordings? That's done when the setting is new or has changed, and once a week.

**If a program is missing,** like ffmpeg, only the tools that need it wait. The others still work.

### Setting one up

```mermaid
flowchart TD
  want["The church says what it wants:<br>sermons on YouTube"]
  show["ChurchKit shows the providers that work<br>with this agent, and what each one costs"]
  pick["The church picks one,<br>and gives it an id"]
  sign["Each thing in <b>set_up</b> is done,<br>like signing in"]
  check{"Does the check<br>pass?"}
  help["ChurchKit says what to do"]
  proof["The last steps show that it works,<br>like a short test video<br>that's deleted afterward"]
  ok(["It's ready to use in a flow"])

  want --> show
  show --> pick
  pick --> sign
  sign --> check
  check -->|no| help
  help --> check
  check -->|yes| proof
  proof --> ok
```

Where this comes in a church's setup [has to be talked over](open-questions.md#setup-order).

Each provider lists what it takes, in order: a sign-in, a key, a program, or something only a person can do. The last ones [show that it works](#the-test). ChurchKit keeps the day that each one was last seen to be true, and what this church did that the instructions don't say, like which account it is.

**If two would work,** the agent weighs them and the church chooses. What counts is what it costs, how steady it is when nobody is watching, and what a person has to do each week. A program with a key is steadier, but only a good choice if the agent can make the key, or can lead someone through it without much work.

**What this agent can do decides which providers work here.** A browser that can choose a file from the disk isn't the same as one that only shows pages. ChurchKit tries each of these once at setup, and writes the result into [`config/agent.yaml`](church-files.md#the-agent). A provider also needs the computer to reach certain addresses, and some websites turn away computers in a data center. Setup tries that, too.

**If an agent's connection asks someone to press a button each time,** ChurchKit says so when the church chooses. In a flow that the schedule has started, its tasks wait until someone is in the chat.

### The test

Reading a website is no proof that posting there works. And a video that was posted well doesn't show that clips will be. So **setting up a provider ends with something short that shows that it works,** for each tool that needs it. At YouTube, the agent posts a short video that's made for this, so that only people with the link can see it. It looks whether it's there with its title, words and subtitles, and deletes it. For a clip, it does the same with a short upright one. It's never one of the church's own sermons or clips. Some providers that send something, like a folder in Google Drive, the website or a person who posts by hand, have no such step yet. That's part of the question below.

After that, posts just go out. A flow gives the first post of a new provider no special treatment. A new way under the same id needs its own test.

> **Open:** [How does an agent set up a provider, and show that it works?](open-questions.md#test-post)

### Turning one off

`churchkit provider off main-channel` lists everything that names it before anything happens: steps, people who are reached by it, what's waiting in the outbox, and what the website plays from there. The church decides about each. What was posted stays up, and the sermons still know their links.

## Settings

A setting can be given in four places. The closest one wins:

1. **on the step,** for that step only,
2. **with the configured provider, for one tool,** under `tools`,
3. **with the configured provider, for everything it does,** under `settings`,
4. **the default** in the contract or the provider.

This is `config/providers/churchkit.yaml` at a church that wants the same voice in every post, and a louder recording:

```yaml as=configured-provider
id: churchkit
provider: churchkit
tools:
  write-posts:
    voice: Short and friendly. Always end with our service times.
  level-audio:
    target: -14
```

If a setting is a table, like `per_post` of `write-posts`, it's filled in line by line. A church only writes the lines that it wants different. A list counts as a whole.

`churchkit tool show write-posts` shows every setting that counts right now, and where each one comes from. A setting that the tool doesn't have is a mistake, and ChurchKit says so.

Changing one later takes the permission [`change-setting`](people.md#permissions), and the change is shown first.

Two settings are the same for many tools:

- **`instructions`**, for every tool with an agent task in it: what this church always wants, in its own words, like "Never use the word *awesome*." It's added to the task, after the tool's own rules. It can change what's a matter of taste, like how many topics a summary has. It can't lift the rules on what a preacher said, like "Only what's in the transcript." The answer is checked the same way.
- **`late`**, for every tool that sends: [what to do if it's late](outbox.md#when-its-late-and-when-its-there-already).

A church that wants to say all of it in its own words can also [replace the whole text of a task](agent-tasks.md#a-churchs-own-text).

> **Open:** [Should ChurchKit remember what people say when they approve something?](open-questions.md#learning)

## Using a tool by itself

People ask for things that aren't in a flow: "Make me another title card for last week." The agent runs the tool:

```text
churchkit tool use churchkit.make-title-card --record sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6
```

It goes the same way as in a flow, and the command answers [in the same form](running.md#what-a-command-answers), with `tool` in the place of `flow`. The contract is checked, the work is done by a worker or as an agent task, and the person who asked is shown the result. It's kept in `data/versions/` until they say yes, and only then is it saved with the sermon. If the step that made this field has an `approval` line, it's that yes that counts. A tool that sends goes through the outbox.

`churchkit feedback add sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --field title_card` says what someone wants different about what's there, and [the step that made it does it over](flows.md#doing-a-step-again), with everything that's set there.

**If no tool can do what someone asks,** the agent says so. It doesn't quietly do it by hand. If an admin says yes, it does it by hand once, and writes that down with `churchkit log add`. What comes up again becomes a tool, and isn't done by hand over and over.

> **Open:** [What does the agent do if no tool can do what someone asks?](open-questions.md#no-tool-fits)

## A new source for recordings

Some tools are mostly ChurchKit's own work, and only a small part is different for each provider. `ingest-recording` is one. Which sermon a recording belongs to, whether it's here already, and when to ask is [the same for every source](recordings.md#which-sermon-it-goes-to). So [its contract](tool-list.md#ingest-recording) says what's left for the provider: `list` says what's there, and `get` gets one.

A church that has its recordings in Dropbox adds this:

```text
custom/providers/dropbox/
  provider.yaml              says that it offers ingest-recording
  ingest-recording.list.py   which recordings are there
  ingest-recording.get.py    gets one of them
```

After that, it's a tool like any other:

- in a flow, as a step with `tool: dropbox.ingest-recording`,
- by itself, with `churchkit tool use dropbox.ingest-recording`.

If only the agent can do it, the two files are runbooks: `ingest-recording.list.md` and `ingest-recording.get.md`. A provider can't bring rules of its own for which sermon a recording belongs to.

## A church's own tools and providers

If ChurchKit doesn't have what a church needs, the agent can build it. Every tool belongs to a provider, so that's where it starts: a folder in `custom/providers/`.

```text
custom/providers/vimeo/
  provider.yaml      what it offers, what it needs, and how it's checked
  set-up.md          how to set it up, if that's long
  post-video.py      a tool that's code
  find-post.py
  check.py
custom/providers/church-form/
  provider.yaml      with a contract for each tool that has a name of its own
  read-answers.md    a tool that the agent does: its runbook
custom/providers/our-pictures/
  provider.yaml
  make-title-card.design.md   a tool with two parts: the agent's
  make-title-card.draw.py     and the code's
```

A provider that offers `post-video` can be used in every flow right away. One can begin as nothing but a runbook: what the agent found out the first time it did it. A church that wants to wait for something that only the agent can see builds a tool whose answer is `not-yet` until it's so.

Approvals, the outbox, workers, agent tasks and the log work the same as for all the others. An update never touches `custom/`.

**A tool that sends has to say so,** and [someone who may change settings says yes to it](people.md#how-a-change-waits-for-its-yes) before it's used. A change to it takes a yes, too. ChurchKit can't stop a program that someone wrote to go around that. What sends nothing takes no yes: the agent can build it, use it and make it better. What it makes still gets the yes that a flow's step asks for.

### What the code gets, and what it hands back

A tool that's code is one Python function. The worker calls it. A tool with several parts has a file for each one that's code.

```python
def run(work):
    video = work.data["record.video"]             # a path, or the value itself
    title = work.data.get("record.posts.this.title") or work.data["record.title"]
    work.progress(10, "Sending the video")        # shows in the status
    answer = work.send("POST", "https://api.vimeo.com/me/videos", key="token", file=video)
    work.log(f"server said {answer.status}")      # goes to the worker's log
    post = answer.json()["id"]
    work.begun(post)                              # saved before the last request
    work.send("PATCH", f"https://api.vimeo.com/videos/{post}", key="token", json={"name": title, "public": True})
    return {"record.posts.this.link": f"https://vimeo.com/{post}"}
```

| `work.` | What it is |
| --- | --- |
| `data` | What the contract needs and uses, by name. A file is given as a path |
| `settings` | Every setting, already worked out |
| `church`, `look`, `resources` | The church's settings, its folder `design/`, and the files for this provider |
| `read(what)` | What else the contract names under `reads`, like all sermons or the topics |
| `folder` | Where it puts its files |
| `handed_on` | For a tool with several parts: what the part before it handed on, by the names in its `returns` |
| `send(method, address, key=…)` | Sends a request. ChurchKit puts the key on it. The code never sees one |
| `mail(…)`, `git(…)` | The same for a mail server, and for `git` |
| `use(tool, …)` | Uses another tool |
| `progress(percent, doing)` | What it's doing right now |
| `log(text)` | Something for whoever has to find a mistake |
| `note(text, field=…)` | Something a person should know |
| `wanted` | [What people wanted different](approvals.md#when-someone-wants-it-different) since the last yes. Each one has the person, their words, and the version that they saw. It's empty if nobody wanted anything |
| `before` | If there was a version before: which one, its file, and the files that it was drawn from |
| `begun(id_there, …)` | For a tool that sends: the id that the website gave, before the last request, and whatever else it takes to go on with that one |
| `begun_before` | If it broke off the last time: what `begun` said then, so that it can go on with that one |
| `answer` | If it asked a person to choose: what they chose |

If it can't finish, it says how: `raise work.NotYet("...")`, `work.Ask("...", choices)` (without choices, any answer will do), `work.ProviderDown("...")`, `work.Refused("...")`, `work.NotClear("...")`, `work.Unusable("...")` (for what the agent made in the part before) or `work.BadData("...")`, with a sentence that a person understands. A full disk or a missing program is noticed by itself. Anything else that goes wrong counts as a bug.

ChurchKit fills in what it can work out: the id of a post from its link, when it went out, how long a video is, and where the sermon is in it. A tool that begins several records returns a list, with the fields of each one.

`check.py` has a `run(work)` too, and returns the answers that the provider's `check` names.

A tool saves nothing itself, it never guesses, and it never starts work in the background of its own. Doing it twice must do no harm, unless it sends.

> **Open:** [How is a tool's own code written?](open-questions.md#tool-code)
