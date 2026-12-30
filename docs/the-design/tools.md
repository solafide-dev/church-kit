# Tools and providers

Every step in a flow uses a **tool**: something that transcribes a recording, makes a picture, or posts a video. A **provider** is whoever does the work of that tool. The two always go together.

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
name: make-card
title: Make the sermon's picture
about: Makes the picture that goes with a sermon, from its details and in the church's look.
works_on: [sermon]
needs: [record.title]
uses: [record.passage, record.speaker, record.date]
gives: [record.picture]
remade_with: [record.title, record.passage, record.speaker, record.date]
people_see_it: true
question: Is this picture okay?
```

- **`needs`** is what it can't work without. A step with this tool doesn't run before that's there.
- **`uses`** is what it takes along if it's there.
- **`gives`** is what's there when it's done. `may_give` is what it makes if it can, like a passage that it found in the transcript.
- **`remade_with`** says which changes make its result [out of date](data.md#whats-out-of-date).

[The contract, field by field](tool-files.md#contract), has the rest. [The list of tools](tool-list.md) has the contract of every tool that comes with ChurchKit.

### How a contract names a field

| Written like this | It means |
| --- | --- |
| `record.title` | A field of the record that the step works on. If the tool works on several kinds, every one of them has that field |
| `sermon.date` | The same, but only when it works on that kind |
| `record.sermon.transcript` | A field of another record that this one points to |
| `new.title` | A field of a record that the tool begins |
| `record.posts.this.words` | `this` stands for the provider and the tool of the step. For `main-channel.post-video`, it's `sermon.posts.main-channel.post-video.words` |
| `record.posts.{for}.words` | `{for}` stands for what the step's setting `for` says. If that's a list, it's one field for each |

> **Open:** [Does a contract say `record.title` or `sermon.title`?](open-questions.md#record-prefix)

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
    subgraph step["<b>Step</b>: picture"]
      direction TB
      subgraph tool["<b>Tool</b>: churchkit.make-card"]
        direction TB
        p1["<b>Part 1</b>: design the picture<br>an agent task"]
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
- **A tool can use other tools.** `churchkit.ask` uses `send-message` and `read-replies` of whichever provider reaches that person.
- **A tool never asks for approval,** and doesn't know whether anyone will. That's up to the step.

Not every part is always needed. If a church uses one design for all of its pictures, there's nothing to design, and that part is skipped.

## How a tool can end

| It ends with | What it means | What ChurchKit does |
| --- | --- | --- |
| `done` | The result is complete. It can also say what it looked for and didn't find | Checks it against the contract and saves it |
| `not-yet` | Nothing is there yet, like a recording that hasn't been uploaded | The step waits. It's tried again at each regular check |
| `provider` | The provider isn't working: nobody can reach it, or it wants someone to sign in | Marks the provider as broken. What was going out waits in [the outbox](outbox.md) |
| `refused` | The provider said no, like to a video that's too long | The step has failed, and the admin hears why |
| `not-clear` | Nobody knows whether it was sent | Looks at the place before it does anything else |
| `data` | What it was given can't be used, like a silent recording | The step has failed, and the admin hears why |
| `churchkit` | ChurchKit itself has a bug | The step has failed. [The bug is kept](trouble.md#when-churchkit-is-wrong) so that it can be reported |
| `own` | Something that the church built has a bug | The step has failed, and the agent can fix it |

A tool can also leave **notes**: things a person should know before they say yes, like "The recording is silent for 40 seconds near the start." They're shown with the next question.

A problem that could go away, like a dropped connection, is tried again. A step gets three tries ([Running](running.md#when-a-worker-doesnt-finish)).

## Tools that send

Some things are the same for everything that goes out, whether it's a video or a bulletin. So no provider does them. ChurchKit does, around every tool that sends:

```mermaid
flowchart TD
  yes{"Is anything in it still<br>waiting for a yes?"}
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

A provider only does the one thing in the middle, and tells ChurchKit how to look. It can't go around an approval or post something twice, because neither one is up to the provider.

**Before it's sent, ChurchKit also checks the limits.** YouTube takes 100 characters for a title. The provider says so in its `limits`, and the check comes when the words are written, before anyone is asked to approve them.

[The outbox](outbox.md) has the rest.

## One provider is one way

YouTube in a browser and Facebook with a token are providers. "YouTube" isn't, because there are several ways to use it. They need different things, they break differently, and they're fixed differently.

A provider never tries a second way by itself. If it can't do the work, it says so.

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
- **There's never a key, a password or a code in it.**

`churchkit.yaml` in the same folder has this church's settings for ChurchKit's own tools. It isn't needed until the church wants something different.

### Looking is different from sending

The agent may post a video in a browser, but YouTube's public pages can show that it's really there, and code can read those. That's what `looks_with` is for: another configured provider that sees the same account.

If only the agent can look, it gets a separate agent task that asks what's there, and doesn't say what it should find.

> **Open:** [Can one provider post and another one look?](open-questions.md#look-with)

### Where a key is

A key opens something without a person, like a token for the church's Facebook page. ChurchKit looks for it in this order:

1. in the computer's environment,
2. in the file `.env` in the church's folder, which is never saved to the repository,
3. in the agent's own safe storage, if it has one. The agent then uses the key without ChurchKit ever seeing it.

Each provider says what its key is called, like `FACEBOOK_PAGE_TOKEN`. If a church sets up two pages, the second one needs a name of its own, and its file says so under `keys`.

A key is never printed, never in a log, and never typed into the chat.

> **Open:** [Where are keys kept, and who notices when one ends?](open-questions.md#keys)

## Is it working?

ChurchKit keeps track of that for each configured provider, so nobody has to remember what's signed in where. It knows whether it works, when it last did, when it was last checked, and which computer it's signed in on. That's in [a file for each one](work-files.md#how-a-provider-is-doing).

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
```

It only counts after its check has passed. Nobody can just say that it works.

- **If code does the work,** code checks it: it asks who's signed in.
- **If the agent does the work,** it gets an agent task that takes a real look, like "Open the channel. What's the title of the newest video?" ChurchKit compares the answer with what it knows. "Yes, it works" isn't an answer.

**A check never posts or changes anything.** ChurchKit checks a provider before a flow that uses it. If the agent has to do the check and the provider worked in the past seven days, it isn't checked again.

> **Open:** [How many tries, how long, how often?](open-questions.md#numbers)

### Setting one up

```mermaid
flowchart TD
  want["The church says what it wants:<br>sermons on YouTube"]
  show["ChurchKit shows the providers that work<br>with this agent, and what each one costs"]
  pick["The church picks one,<br>and gives it an id"]
  sign["Each thing in <b>set_up</b> is done,<br>like signing in"]
  check{"Does the check<br>pass?"}
  help["ChurchKit says what to do"]
  test["The church sees one test"]
  ok(["It's ready to use in a flow"])

  want --> show
  show --> pick
  pick --> sign
  sign --> check
  check -->|no| help
  help --> check
  check -->|yes| test
  test --> ok
```

Each provider lists what it takes, in order: a sign-in, a key, a program, something only a person can do, or a test. ChurchKit keeps the day that each one was last seen to be true.

**A test is for one tool.** A sermon that was posted well doesn't show that clips will be. Until the church has seen the test, a flow can use that tool, but nothing goes out: it waits in the outbox. So ten approved sermons can't go out before anyone has looked at the first one.

> **Open:** [What does a test have to show, and what waits for it?](open-questions.md#test-post)

**What this agent can do decides which providers work here.** A browser that can choose a file from the disk isn't the same as one that only shows pages. ChurchKit tries each of these once at setup, and writes the result into [`config/agent.yaml`](church-files.md#the-agent).

> **Open:** [What does ChurchKit have to know about an agent?](open-questions.md#agent-can)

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

`churchkit tool show write-posts` shows every setting that counts right now, and where each one comes from. A setting that the tool doesn't have is a mistake, and ChurchKit says so.

Changing one later takes a yes ([Who may do what](people.md#who-may-do-what)).

Two settings are the same for many tools:

- **`instructions`**, for every tool with an agent task in it: what this church always wants, in its own words, like "Never use the word *awesome*." It's added to the task.
- **`late`**, for every tool that sends: [what to do if it's late](outbox.md#when-its-late-and-when-its-there-already).

> **Open:** [Should ChurchKit remember what people say when they approve something?](open-questions.md#learning)

## Using a tool by itself

People ask for things that aren't in a flow: "Make me another picture for last week." The agent runs the tool:

```text
churchkit use churchkit.make-card sermon/2026-03-08-the-good-shepherd
```

It goes the same way as in a flow. The contract is checked, the work is done by a worker or as an agent task, and the result is saved with the sermon. If the step that made this field has an `approval` line, the new version needs that yes again. A tool that sends goes through the outbox.

`churchkit flow again sermon/2026-03-08-the-good-shepherd picture` does a step of a flow over, with everything that's set there.

## A church's own tools and providers

If ChurchKit doesn't have what a church needs, the agent can build it. Every tool belongs to a provider, so that's where it starts: a folder in `custom/providers/`.

```text
custom/providers/vimeo/
  provider.yaml      what it offers, what it needs, and how it's checked
  post-video.py      a tool that's code
  find-post.py
  check.py
custom/providers/church-form/
  provider.yaml      with a contract for each tool that has a name of its own
  read-answers.md    a tool that the agent does: its runbook
```

A provider that offers `post-video` can be used in every flow right away. One can begin as nothing but a runbook: what the agent found out the first time it did it.

Approvals, the outbox, workers, agent tasks and the log work the same as for all the others. An update never touches `custom/`.

**A tool that sends has to say so.** ChurchKit can't stop a program that someone wrote to go around that. So a church's own provider is looked over before it's used, and an admin says yes to it.

### What the code gets, and what it hands back

A tool that's code is one Python function. The worker calls it.

```python
def run(job):
    video = job.data["record.video"]            # a path, or the value itself
    title = job.data["record.posts.this.title"]
    job.progress(10, "Sending the video")       # shows in the status
    job.log("server said 200")                  # goes to the worker's log
    post = send(video, title, token=job.key("token"))
    job.begun(post.id)                          # saved before the last step
    publish(post.id)
    return {"record.posts.this.link": post.link, "record.posts.this.id_there": post.id}
```

| `job.` | What it is |
| --- | --- |
| `data` | What the contract needs and uses, by name. A file is given as a path |
| `settings` | Every setting, already worked out |
| `folder` | Where it puts its files |
| `key(name)` | The key with that name from `set_up` |
| `progress(percent, doing)` | What it's doing right now |
| `log(text)` | Something for whoever has to find a mistake |
| `note(text)` | Something a person should know before they say yes |
| `begun(id_there)` | For a tool that sends: the id that the website gave, before it's public |

If it can't finish, it says how: `raise job.NotYet("...")`, `job.ProviderDown("...")`, `job.Refused("...")`, `job.NotClear("...")` or `job.BadData("...")`, with a sentence that a person understands. Anything else that goes wrong counts as a bug.

It saves nothing itself, it never guesses, and it never starts work in the background of its own. Doing it twice must do no harm, unless it sends.

> **Open:** [How is a tool's own code written?](open-questions.md#tool-code)
