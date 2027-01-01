# Flows

A flow is what a church wants done, written down as a list of steps. ChurchKit follows it.

**Decided on this page:**

- A flow is a list of steps. A step has a name, a tool and its settings, and it can have `requires` and `approval`.
- A step runs when the data that it needs is there, no matter who made it. There's no order to write down.
- A flow works on one kind of record.
- **A running flow has an id,** like `7c31`, and a file with its own state. What's on the record is only what the flow made.
- **A flow is a short run,** like "we run this on Sunday". Flows that go on for days aren't the norm. Several flows can work on the same sermon on different days.
- **ChurchKit never starts a flow by itself.** The agent does, because of a task on its schedule or because a person asked. A tool never does.
- A flow says only what the work is. When it runs is in `config/schedule.yaml`, which is a reference for the agent.
- A length of time is written like `10m` or `5h30m`, and repeated times in cron. Bringing in the recording is a step like any other.
- A step can say how long to wait before it looks again, and after how long a person is asked for help. If it doesn't say so, the agent decides.
- **A flow is done, or someone stops it.** No run ends another one or waits for another one, and none gives up after a time.
- **A cancel can be taken back.** What was made stays, and so does every yes to something that hasn't changed. The flow goes on from where it was, and never by itself. Whoever stopped it can have it go on, and so can someone else with the same role, anyone who may run flows, or an admin.
- If a flow is stuck, the admins get one message that says why, and asks how to go on.
- The agent or a person can put a flow on hold, and say why. Nothing of it goes out until it's let go. What the agent put on hold, it can let go itself.
- A step with an `approval` line isn't done until someone has said yes to what it made. With `covers`, that yes is also for what another step made.
- A step waits for what its tool needs and for what `requires` says, and for nothing else.
- What a step needs and no step makes comes from a person. The flow says who is asked.
- If several steps may find the same thing, the first one that finds it fills it in. Whoever writes a flow looks whether the same thing can come from two steps.
- Something that takes judgment can be a step, if its answer goes on the record. If it decides what happens next, it's a skill.
- What's broken only stops the steps that need it.
- A flow can finish while a post is still in the outbox.
- If something is corrected after that, it's corrected on the sermon and on the website. ChurchKit lists what still shows the old version, and a person picks what else to change.
- What has to happen is a step, like telling someone that the sermon is online. A flow isn't finished before all of its steps are.
- If someone is to hear about a post, and it can't go out because its website is down, they hear now that it's late, and again when it's up.
- `churchkit flow show` has a column that says who approves what.
- ChurchKit comes with [examples](lists.md#example-flows), and none of them is ever turned on by itself.
- `requires` is one plain list of fields and steps, like `[sermon.subtitles, step.songs]`. It only adds to what the tool needs.
- If two steps both always make the same field, the flow is refused, and ChurchKit says which two.
- If a flow is changed while a sermon is on it, the sermon follows the new version. What is done stays done, and a new step that posts skips a sermon that has already gone out.
- `flow start` is for one record. For many, the agent lists them and starts the flow for each one.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- A flow isn't finished while it's on hold, or while something of it waits for a person's answer.
- A finished flow that's started again on the same record goes on with the same id. So does one that was stopped, if someone who may says so. One sentence takes back everything that the cancel did. The schedule alone starts nothing then, and asks nothing. If something new comes in, like a recording, the agent asks once, for everything that was stopped for that day.
- If a flow is stopped and its sermon is still empty, the sermon stays, so that ChurchKit knows that this day was stopped. No list shows it as something that's waiting, but a recording can still go to it.
- A flow can be stopped for a record before it has begun there. "Cancel this week" is for every flow that the schedule starts for that day.
- A finished flow can be stopped, too, also if all of what it made is out. What's out stays out, and the agent asks whether it should be taken away. A file in a folder it takes away itself, and that's a no to that file.
- A finished flow can be put on hold, too. Then it isn't finished until it's let go.
- Where only the agent can look whether something is there, it decides when it looks again.
- If a flow is stopped, what it made and hasn't gone out doesn't go out, whatever it was stopped for. If it was on hold, it's on hold again once it goes on, unless that hold was only for asking.
- A step can say what it doesn't take from its tool, with `exclude`, like the title of a livestream.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## What a flow looks like

This one is in `flows/sunday.yaml`. The name of the file is the name of the flow.

```yaml as=flow
title: Sunday's sermon
about: From the recording to YouTube, Facebook and the website
works_on: sermon

steps:
  - name: details
    tool: churchkit.ask
    settings:
      for: [sermon.title, sermon.passage]
      who: [role.pastor]
      words: "What's the title of today's sermon, and which passage is it?"

  - name: recording
    tool: folder.ingest-recording
    retry_every: 5m
    help_after: 2h
    ask:
      who: [role.office]

  - name: level
    tool: churchkit.level-audio

  - name: transcript
    tool: whisper.transcribe

  - name: subtitles
    tool: churchkit.make-subtitles

  - name: summary
    tool: churchkit.write-summary
    approval:
      who: [role.elder]

  - name: title-card
    tool: churchkit.make-title-card
    requires: [sermon.passage]
    approval:
      who: [role.elder]

  - name: video
    tool: churchkit.make-video
    requires: [sermon.leveled, sermon.title_card]

  - name: posts
    tool: churchkit.write-posts
    settings:
      for: [main-channel.post-video, church-page.post-message]
    requires: [sermon.passage, sermon.summary]
    approval:
      who: [role.elder]

  - name: youtube
    tool: main-channel.post-video
    settings:
      playlist: Sermons
    requires: [sermon.subtitles, sermon.posts.main-channel.post-video.words]

  - name: facebook
    tool: church-page.post-message
    requires: [sermon.title_card]

  - name: website
    tool: github-pages-action.publish-website
    requires: [sermon.summary]
```

A step has a **name** that the church makes up, and a **tool** that says who does it and what. `main-channel` and `church-page` are [providers that this church has set up](tools.md#a-configured-provider): its YouTube channel and its page on Facebook. A step can also have:

- **settings** for that tool, for this step only,
- **what this church requires** before the step runs, in addition to what the tool needs,
- **what it leaves out**, with `exclude`, of what the tool could fill in, like [the title of a livestream](recordings.md#the-sermon-in-a-recording-of-the-whole-service), which is the service's and not the sermon's,
- **an approval**: who has to say yes to what the step made. With `covers`, the same yes is also for something that another step made, like [a clip's video together with its words](clips.md#from-the-sermon-to-the-clip),
- **how long to wait** before it looks again, and before it [asks someone for help](#when-something-isnt-there-yet), and whom it asks.

[Each field, and what you can write in it](church-files.md#flow), is in the details. A field that ChurchKit doesn't know is a mistake, and it says so. The order of the steps doesn't matter.

## When a step runs

**A step runs when the data it needs is there.** It doesn't matter who made it. If a tool wrote the transcript or a person typed in the title, it's there either way. [What "there" means](data.md#when-a-field-is-there) is exact: it has its yes, and it isn't out of date.

What a step waits for comes from two places:

1. **The tool** says what it can't work without. That's in its [contract](tools.md#the-contract). `post-video` always needs a video and a title.
2. **The church** adds to that with `requires`.

`churchkit flow show sunday` puts both together, so nobody has to know the tools by heart:

| Step | The tool needs | This church also requires | It makes | Who says yes |
| --- | --- | --- | --- | --- |
| `details` | Nothing | | What the pastor answers: the title, the passage | Nobody |
| `recording` | Nothing | | `sermon.recording` | Nobody |
| `level` | `sermon.recording` | | `sermon.leveled` | Nobody |
| `transcript` | `sermon.recording` | | `sermon.transcript` | Nobody |
| `subtitles` | `sermon.transcript` | | `sermon.subtitles` | Nobody |
| `summary` | `sermon.transcript` | | `sermon.summary`, and what it finds: the passage, the topics | `role.elder` |
| `title-card` | `sermon.title` | `sermon.passage` | `sermon.title_card` | `role.elder` |
| `video` | `sermon.recording` | `sermon.leveled`, `sermon.title_card` | `sermon.video` | Nobody |
| `posts` | `sermon.title` | `sermon.passage`, `sermon.summary` | The words for each post, and a title where it has one | `role.elder` |
| `youtube` | `sermon.video`, `sermon.title` | `sermon.subtitles`, its words | Its link | Nobody |
| `facebook` | Its words | `sermon.title_card` | Its link | Nobody |
| `website` | `sermon.title`, `sermon.date` | `sermon.summary` | The page | Nobody |

**What no tool makes, a person gives, and the flow says who.** Here, the step `details` asks the pastor for the title and the passage, both together. It needs nothing, so that happens right at the start. What's there already, nobody is asked for. (`recording` could read the title from the name of the file, but only if the church has said how its files are named.) The passage can also come from the step `summary`, if the preacher names it. [Asking for something that's missing](approvals.md#asking-for-something-thats-missing) has the rest.

**What a step requires is what this church wants.** Its Sermon Title Card shows the title and the passage, so `title-card` waits for both. [Each church says what its card shows](tool-list.md#make-title-card), and some have none. The title on YouTube has the passage in it too, so `posts` waits for it. And `post-video` would go out with only a title, so `youtube` says that it waits for the words.

**What nobody approves goes out the way it is.** In this flow, that's the subtitles, the video, and the transcript on the website. The card, the summary and the words of the posts each have a yes by then. The card and the posts name the preacher if that's on the sermon, and no step here asks for it.

It also draws the picture. Orange is a step that isn't done until a person has answered or said yes. A dotted arrow is something that may come from there. What follows from other arrows is left out, like that the video needs the recording:

```mermaid
flowchart LR
  det["details"]
  rec["recording"]
  lev["level"]
  tr["transcript"]
  sub["subtitles"]
  sum["summary"]
  posts["posts"]
  card["title-card"]
  vid["video"]
  yt["youtube"]
  fb["facebook"]
  web["website"]

  det --> card & posts & web
  rec --> lev & tr
  tr --> sub & sum
  sum --> posts & web
  sum -.->|passage| card
  lev --> vid
  card --> vid & fb
  posts --> yt & fb
  vid --> yt
  sub --> yt

  classDef person fill:#a85a14,stroke:#a85a14,color:#fff
  class det,sum,posts,card person
```

Nobody wrote those arrows down. They come from what each step needs and what each one makes.

### What a church can require

**A field,** like `sermon.subtitles`. A video can go up on YouTube without subtitles, and with only a title. If a church wants subtitles and words on every video, it says so here.

**A step,** like `step.songs`. That's for two cases: a step that leaves no data behind, like telling someone something, and a step that may find nothing, like looking up the words of a song. The step that requires it waits until it's done, whether it found something or not.

**A step only waits if it's told to.** If the flow makes subtitles and nothing says that the video needs them, it can go out without them. ChurchKit [points that out](#checked-before-it-starts) when it checks the flow. What comes too late isn't added to the post by itself.

A church can add to what a tool needs. It can't take anything away.

### When a tool changes a field

A few tools don't make something new. They take a field and hand it back changed. `cut-recording` is one: afterward, the recording is only the sermon, and every time in the transcript has moved.

Every other step that needs or uses one of those fields waits until it's changed. The only ones that don't wait are the steps that make what `cut-recording` itself needs, like the transcript that says where the sermon starts.

A tool that only adds a line to a list isn't one of these. When `post-video` adds the new video to `sermon.media`, nobody has waited for it.

## What starts a flow

**The agent starts a flow.** ChurchKit is a program that only does something when a command is run. So there are two ways:

- **A task on the agent's own schedule,** like "every Sunday at three". It wakes the agent and says what it's responsible for now. The agent runs `churchkit flow start sunday --record sermon/today --from schedule.sunday`, and [is responsible for the flow until it's done](agent.md#how-it-drives-a-flow). It does what needs it, and comes back when there's more.
- **A person who asks for it.** The agent does the same. Handing in a recording is enough for that: if no flow works on that sermon yet, [the agent starts it for them](approvals.md#whose-it-is-and-where-it-goes), and they need no permission. Only if someone stopped that flow for this sermon, [the agent asks first](#a-flow-that-was-stopped-stays-stopped).

**A flow doesn't say when it runs.** That's in [`config/schedule.yaml`](church-files.md#the-schedule), next to everything else that the agent should have on its schedule:

```yaml as=schedule
tasks:
  - name: what-is-open
    cron: "0 8,12,17 * * *"
    prompt: Look at whatever ChurchKit has open, and at what came in by mail, and do what needs you now. If there's nothing, say nothing. Use the skill churchkit-flows.
  - name: sunday
    cron: "0 15 * * 0"
    prompt: You're responsible for ChurchKit's flow sunday for today's sermon. Start it, do what needs you, and come back to it until it's done. Use the skill churchkit-flows.
  - name: ask-for-title
    cron: "0 18 * * 6"
    prompt: You're responsible for ChurchKit's flow ask-for-title for tomorrow's sermon. Start it, do what needs you, and come back to it until it's done. Use the skill churchkit-flows.
  - name: retreat-reminder
    at: 2026-05-01T09:00:00-05:00
    about: retreat/b41c7e02-9d35-4f68-8a17-5c0e2f9b6d34
    prompt: Run ChurchKit's flow retreat-reminder for retreat/b41c7e02-9d35-4f68-8a17-5c0e2f9b6d34. Use the skill churchkit-flows.
```

`about` is for a task that belongs to a record with a date. When someone saves the date of a retreat and there's no such task yet, [ChurchKit says so](agent.md#what-should-be-on-it). If the retreat moves, it says that the task has to move, too. The file is a reference, and nothing runs because of it. [The agent does the scheduling](agent.md#the-schedule), and compares what it has with this.

### Which record it works on

**`--record` says which one.** It's a date, a title, the first characters of an id, or [one of a few words](data.md#the-id-of-a-record) like `today` or `next-sunday`. If two fit, ChurchKit asks. If it's both, the flow is started once for each.

If a task on the schedule started it, the command has [`--from schedule.sunday`](agent.md#when-the-schedule-starts-something) as well.

**The answer has the id of this run,** like `7c31`. Every other command about it takes that id: `churchkit flow status 7c31`. The run keeps it, also if it goes on after a correction. Without an id, `churchkit flow status` lists everything that's open.

- **If there's none for that day,** one begins, because a sermon needs only an id and a date. If someone gave its title on Tuesday, it's there already. It's the same for services. Of a church's own kind, none begins that way.
- **`--record new`** begins a sermon with what's given next to it, like `--title "The Good Shepherd"`. It's also for a flow whose first step brings the sermon in, like one that looks for new podcast episodes. Then nothing is given, and the run has no record until that step has found something. As long as it's still looking, a second `churchkit flow start` with `--record new` and nothing given begins no other run, and answers with that one. If there's nothing new, the run is finished. That's different from a flow that works on a sermon that's known already: there, [the step waits and looks again](#when-something-isnt-there-yet).

**If the sermon is on that flow already,** nothing is begun a second time, and the answer says where that run stands. There's only one run of a flow on a record at a time. (Only [the church as a whole](#other-flows) gets a new one with each start.) If that run was finished, the same one goes on from there, with the same id. What's done stays done, and a message that was sent isn't sent again. If someone [stopped it](#taking-a-sermon-off-a-flow), it's the same, but [only someone who may take that back has it go on](#a-flow-that-was-stopped-stays-stopped). What went out isn't sent again, and [what someone said no to](approvals.md#where-a-no-is-kept) apart from that stays so.

What a sermon already has isn't made again. If its summary is there but has no yes, and the flow asks for one, people are shown the summary that's there.

If a flow is stopped and nothing was ever filled in on its sermon, that empty sermon stays. Otherwise, a recording that comes in later would begin a new one, and nobody would know that the flow for that day was stopped. No list shows it as something that's waiting, and [`sermon/latest`](data.md#the-id-of-a-record) leaves it out. But a recording can still [go to it](recordings.md#which-sermon-it-goes-to).

### Short flows that share a sermon

A flow doesn't have to begin early in the week to get the title in time. That's a small flow of its own:

```yaml as=flow
title: Do we have a title yet?
works_on: sermon

steps:
  - name: title
    tool: churchkit.ask
    settings:
      for: [sermon.title, sermon.passage]
      who: [role.pastor]
      words: "What's the title for tomorrow, and which passage is it?"
```

If both are there already, nobody is asked, and the flow is finished right away. If the question is still open when Sunday's flow needs the title, nobody is asked a second time: [one question is enough](approvals.md#asking-for-something-thats-missing) for both flows. **The flows never hand anything to each other.** The sermon is what they share.

### A podcast, end to end

A church posts a podcast somewhere else, and wants a page for each episode. That's one flow, and a task that runs it every morning with `--record new`:

```yaml as=flow
title: New podcast episodes
works_on: sermon

steps:
  - name: episode
    tool: podcast.ingest-recording
    settings:
      since: 2026-01-01
  - name: title
    tool: churchkit.ask
    settings:
      for: [sermon.title]
      who: [role.office]
      words: "A new episode of our podcast has no title. What should we call it?"
    requires: [step.episode]
  - name: transcript
    tool: whisper.transcribe
  - name: summary
    tool: churchkit.write-summary
  - name: website
    tool: github-pages-action.publish-website
    requires: [sermon.summary]
```

Each run takes one episode, the oldest new one first. If there's another one, that's in `needs_you`, and the agent runs it again.

The website also needs a date. That's the day the episode was posted, or the day it was preached, if the episode's name or its description says so. Nobody is asked for it.

The website needs a title, and most podcasts have one for each episode. If one doesn't, the office is asked. The step `title` waits for `episode`, so nobody is asked for a title that the podcast has. Nobody approves anything in this flow, so the summary goes on the website the way it was written. A church that wants to see it first gives `summary` an `approval` line.

### Many at once

**`flow start` is for one record.** Working through 200 old sermons is a job that comes up once, when a church moves in. The agent does it with what's there: it writes a small flow, lists the sermons with `churchkit record find sermon --missing summary`, and starts the flow for each one with a short script. It can start them all at once or a few at a time. Without an id, `churchkit flow status` and `churchkit flow wait` are about everything that's open. The agent sees what can be done and decides what it does first, and old sermons never hold up this Sunday's. How many steps run at the same time [depends on the computer](running.md#how-many-at-once).

### How long a flow goes on

**A flow is open until it's done, or until someone [stops it](#taking-a-sermon-off-a-flow).** No run ends because another one starts, none waits for another one, and none gives up after a time. So last Sunday's flow can still be open when this Sunday's starts, and neither one gets in the other's way.

An open flow doesn't keep the agent busy. It's a file that says where things stand. The agent does what needs it, goes on with something else, and comes back when there's more to do. If a flow can't go on, [the admins hear it](#when-a-flow-is-stuck).

## A step that works on several records

A flow works on one record. But a sermon can have three clips, and each one has to be cut, made and approved. So **if a tool works on records that belong to this one, the step does its work once for each of them.** Nothing has to be written in the flow for that. The tool says what it works on, and a clip belongs to a sermon because its field `clip.sermon` names it.

[The flow for clips](clips.md#from-the-sermon-to-the-clip) is one: it works on a sermon, and its step with `churchkit.make-clip` makes every clip of that sermon.

- **Each one goes its own way.** It has its own state, its own tries, its own question and yes, and its own list of what people wanted different. If an elder wants the second clip changed, only that one is made again.
- **If a step requires another one that works on the clips too,** each clip waits only for its own.
- **In [`needs_you`](running.md#what-can-be-in-needs_you), each one is an entry of its own.** Its command says which: `churchkit flow do 7c31 --step clip --record clip/0b7d`.
- **If one of them is stuck, or has to be done again,** it's the same: `churchkit message new --kind stuck` and `churchkit flow redo` take `--record` as well. Then the message, and what someone answers to it, is about that one only.
- **The step is done when each one is done,** or was canceled. A canceled one is `skipped`. If the whole clip is canceled, that's so in every step that works on the clips.
- **A clip that's added while the flow is running** gets its turn, too.

It's the same for a step that begins several records, like `churchkit.find-clips`. If it has an `approval` line, each clip that it begins is asked about by itself.

## When a step takes judgment

Most steps with an AI in them are tools that come with ChurchKit, like `write-summary`. For anything else that belongs on the sermon, there's `churchkit.ask-agent`. It has the same shape as `churchkit.ask`, which asks a person:

```yaml as=flow.steps
- name: sign
  tool: churchkit.ask-agent
  settings:
    instructions: Write one sentence from this sermon for the sign out front.
    from: [sermon.transcript]
    for: [sermon.own.sign]
  approval:
    who: [role.pastor]
```

`for` says where the answer goes, so there's nothing else to define: every field has a schema. Here, `sign` is [a field of the church's own](data.md#a-churchs-own-kinds-and-fields), a text of up to 60 characters. A longer answer is refused and goes back to the agent.

**If the answer decides what happens next, it isn't a step.** "Find an older sermon that fits, and make clips of it" is [a skill of the church's own](agent.md#a-churchs-own-skills). In a flow, everything that will be done is there from the start. In a skill, the agent decides what's done.

## When something isn't there yet

Sunday's flow starts at three, and the recording isn't in the folder yet. That isn't a failure. Everything that doesn't need it goes on, and the step looks again.

```yaml as=flow.steps
- name: recording
  tool: folder.ingest-recording
  retry_every: 5m
  help_after: 2h
  ask:
    who: [role.office]
```

- **`retry_every`** is how long it waits before it looks again. If code does the looking, that's done [in the background](running.md#a-step-that-looks-again), with nobody there.
- **If only the agent can look,** like in a browser, each look costs a part of what the church pays for its AI. So the agent decides [when it looks again](running.md#waiting).
- **`help_after`** is when a person is asked for help, once. It goes on looking in the meantime. If that person doesn't answer either, [the flow is stuck](#when-a-flow-is-stuck). On a step that waits for a yes or an answer, it's when the admins hear that it's stuck. Without it, the agent decides when to ask, with `churchkit message new --kind help`.
- **`ask`** says who. Without it, it's the admins.

The person can [send the file, say that it's there now, say "later", or cancel this week](approvals.md#when-a-step-needs-help).

## When a flow is stuck

Sometimes a flow can't go on. Nobody answers, the recording doesn't come, or a step needs something that no step makes and nobody was asked for. **It doesn't end because of that.** What doesn't depend on it goes on, and so does every other flow.

- **The admins hear it once:** [this flow is stuck, why, and how do we proceed?](lists.md#stuck) That's when nobody has answered by the time in `help_after`, counted from when they were asked. If the step has no such time, the agent decides when, and [sends that message](approvals.md#telling-someone). If the admins were the ones who were asked for help, that was their message, and no second one follows.
- **They can fix it, say "later", or cancel it.** To fix it, they give what's missing, [say whom else to ask](approvals.md#when-nobody-answers), or say the yes themselves.
- **After "later", the agent decides** when to bring it up again. It never drops a flow by itself, and it never offers to.

**When what was missing comes,** because someone answers late or sends the recording, it's saved with the sermon, and the flow goes on from there.

## When a flow is on hold

The agent looks at what was made, and says so if something seems wrong: "I think the transcript has the wrong name here." If it seems serious enough, it puts the flow on hold, with the reason. A person can do that, too.

```text
churchkit flow hold 7c31 --from agent --reason "The transcript says Saul, and the preacher said Paul"
```

- **Nothing of that flow goes out** until it's let go, whoever or whatever would send it, and no clip of its sermon does either. That's on [the one list that everything goes through](outbox.md#before-anything-is-sent). What doesn't go out is still made.
- **A page that's on the website already** stays there, and [a correction that needs no yes can show](website.md#which-sermons-are-on-it).
- **A finished flow can be put on hold, too,** like the one for clips, whose clips still wait for their day. Then it isn't finished anymore until it's let go.
- **If the agent did it, the admins hear it right away:** [which flow, why, and what the agent is doing about it](lists.md#on-hold).
- **What the agent put on hold, it can let go itself,** with `churchkit flow let-go 7c31 --from agent`. It tells the same people what it found and what it did. `--from agent` is how ChurchKit tells the two kinds of hold apart.
- **What a person put on hold, only a person lets go:** an admin, or someone who [may run flows](people.md#permissions).
- **Stopping the flow doesn't settle the hold,** whoever put it there. [Nothing that it made goes out](#taking-a-sermon-off-a-flow) as long as it's stopped. If that's taken back, [it's on hold again](#a-flow-that-was-stopped-stays-stopped).
- **If a person wants it held that the agent holds already,** it's that person's hold from then on, and the agent can't let it go anymore. The command is the same, with `--from` and that person.
- **If something was changed in the meantime** and its step has an `approval` line, the new version needs its yes, as always.

## Checked before it starts

ChurchKit reads the whole flow before it does anything. It doesn't start if:

- a name leads nowhere: a tool, a provider, a field, a role or a person that doesn't exist,
- a setting isn't one that the tool has, or its value isn't allowed,
- a setting that has to be given is missing, also for a tool that another one uses,
- a tool can't work on this kind of record, or on one that belongs to it. A tool that begins records, like `ingest-recording`, can also be in a flow for the church as a whole,
- two steps have the same name, or always make the same field,
- the words of a message name a field, like `{sermon.title}`, that the step neither needs nor requires, and that no step under its `requires` always makes,
- a step leaves something out, with `exclude`, that its tool doesn't make or always makes,
- an `approval` line covers a field that no other step always makes, or whose step has an `approval` line of its own,
- a step needs something that no step makes and that [only ChurchKit writes](records.md), like the evened-out sound,
- two steps wait for each other.

It says which line is wrong, and what would fix it. A mistake in one flow never stops another one. If the flow was changed and the change has a mistake, the version that was agreed to goes on, and ChurchKit says what's wrong with the new one.

It also points out what may be a surprise, and starts anyway:

- "This flow makes subtitles, but `youtube` doesn't require them. The video may go out without them."
- "`title-card` needs the title. No step makes it, and the flow asks nobody for it. If the sermon has none, the flow gets stuck there."
- "`video` has no Sermon Title Card and no [fixed picture](tool-list.md#make-video). If the recording is only sound, the video has nothing to show."
- "`put-away` moves the recording as soon as it's here, and waits for no post."

Then it [checks what the work needs](trouble.md#before-a-flow-starts), as far as code can see it in seconds. If something is broken, only the steps that need it wait.

## Where a step can be

```mermaid
flowchart TD
  notyet["not-yet"]
  ready["ready"]
  working["working"]
  waiting["waiting"]
  outbox["outbox"]
  done(["done"])
  skipped(["skipped"])
  failed["failed"]

  notyet -->|everything it needs is there| ready
  notyet -->|what it needs was canceled| skipped
  ready -->|someone starts it| working
  working -->|there's nothing to ask or to send| done
  working -->|a person has to answer,<br>or it isn't there yet| waiting
  waiting -->|a yes, or it's there now| done
  waiting -->|a yes, and it's something to send| outbox
  waiting -->|someone cancels it| skipped
  waiting -->|it should be different| working
  working -->|there's something to send| outbox
  outbox -->|it's there| done
  outbox -->|someone took it out| skipped
  working -->|it can't be done| failed
  outbox --->|it's refused| failed
  failed -->|someone fixed it| ready
  failed -->|the same, if it sends| outbox
```

| State | What it means |
| --- | --- |
| `not-yet` | Something it needs isn't there |
| `ready` | It can start now |
| `working` | A worker, a helper or the agent has it |
| `waiting` | It's waiting for someone's yes, an answer, a provider that isn't working, or something that isn't there yet |
| `outbox` | What it sends is in [the outbox](outbox.md), and goes out as soon as it can, or on its day |
| `done` | The result was checked and saved |
| `skipped` | It won't be done. ChurchKit says why |
| `failed` | It can't be done the way things are. ChurchKit says why |

`not-yet` and `ready` are never saved. ChurchKit works them out again each time from what's there. The others are kept in [the run](work-files.md#run). Each run has a file, named by its id, like `data/runs/7c31.json`.

**A step only holds up the steps that need what it makes.** Everything else goes on.

If a step [works on several records](#a-step-that-works-on-several-records), each one has a state of its own.

### When a step is done

- **Its result was saved,** and if it has an `approval` line, there's a yes.
- **Everything it always makes is there already.** Someone gave it, or it was made before. Nobody makes it a second time. If a person gave it, [their yes may still be missing](approvals.md#when-a-person-gives-it).
- **It looked, and there was nothing to find.** A step that reads the passage from the transcript is done even if nobody named one. A step that needs the passage waits until a person gives it. Whom to ask is in the flow.
- **What it sends is there.** If nobody can look, it's done once the provider has taken it, and it says that nobody could look.
- **Everyone was told,** if it's there to tell people something.

What a tool only may find doesn't count. If the pastor writes the summary, the step `summary` is done, and nobody reads the transcript just for the topics.

### When a step is skipped

- Someone canceled it, or took what it would send out of the outbox. [That stays so](approvals.md#where-a-no-is-kept).
- It needs or requires something that was canceled, so that will never come. Nobody is asked about it. That's also so for a step that tells someone. If the video is canceled, nobody is told that it's up. Whoever canceled it hears [what else falls away, and who now isn't told](approvals.md#after-a-no). Only a finished post, or the website, that waits for nothing but the link of a canceled post, or the address of a canceled page, [is held, and someone is asked](#steps-after-one-that-sends).
- It's about a clip that [isn't posted there](#when-it-goes-out-and-where-it-goes).
- Its result would stay on this computer, and nothing that's left to do needs it, like the recording of a sermon that has its transcript.

## When a flow is finished

**A flow is finished when every step is done or skipped, or what it posts is in the outbox and only waits there for a provider, a link or its day.** It isn't finished while it's [on hold](#when-a-flow-is-on-hold), or while something of it waits for a person's answer, like a yes, or whether a post that looks off should go out. That holds up no other flow. But waiting for a website is the outbox's work, and never the flow's. So a sermon doesn't stay open for three weeks because YouTube is down. The run says what's still on its way. The log gets a line, and nobody gets a message about it, unless there's a step for that.

| What's in the outbox | Is that step finished? |
| --- | --- |
| It can be sent now | No. Sending it is in `needs_you`, or a worker is doing it. If its words were written on an earlier day, [the agent reads them first](outbox.md#when-its-late-and-when-its-there-already) |
| It's being sent, or it was sent and ChurchKit still looks whether it's there | No, for as long as that provider says that something can take to show up |
| Its provider is broken | Yes. When the provider works again, the flow stays finished, and the entry goes out with `churchkit outbox send` |
| Its day hasn't come | Yes |
| It needs the link of another post, or [the address of the sermon's page](approvals.md#telling-someone), or it's a message about a post that's late, whether that post waits for its own provider or for the link of another one, and they've [heard that it's late](approvals.md#telling-someone) | Yes |
| Its flow is on hold | No |
| It's held, because [something looks off](approvals.md#when-something-looks-off) or it's too late, and someone was asked | No, until they've answered |
| It's a sermon's page, and someone said no to [a website with far fewer sermons](website.md#before-its-published), so it waits for the next version | Yes |
| Nobody can tell whether it's there, and someone was asked [what to do](lists.md#not-sure) | No, until they've answered |
| A person [posts it by hand](provider-list.md#by-hand) | No, until they say that it's up |

The same goes for a message that came up along the way, like that a new version is coming. So the agent is responsible for a flow until its last post and its last message are out, if nothing is in the way.

**A message to a person isn't left for later like that.** A flow with the step [`tell-ada`](approvals.md#telling-someone) isn't finished before Ada Vale has been told, even if her mailbox can't be reached right now. If the message is about a post, the step says with `requires` what it waits for, like the link of the video. In a normal week, it goes out when the link is there, and she hears once. If the post can't go out because the website is down, or because it waits for the link of another post that can't go out, she [hears now that it's ready and late](lists.md#late). Then she knows where things stand, and the flow can finish. The message that the step has waits in the outbox for what the step requires, [also if that's a step](outbox.md#what-an-entry-looks-like). When the post is up, she gets it.

**As long as something of it is in the outbox, what's in there is kept right.** If someone corrects the title while the video still waits for YouTube, the words and the video are made again, and whoever the steps name is asked again, just as if the flow weren't finished. Nothing goes out with the old title. The run is `running` again until that's done, with the same id. It's the same for a clip that has its yes and hasn't gone out, also if it isn't in the outbox yet: [it's made again, and asked about again](clips.md#when-the-sermon-changes).

**After that, only what someone picks is done again.** Say the title is corrected on Wednesday, and everything went out on Sunday. The title is right from then on, and so is the sermon's page on the website. Then ChurchKit says what still shows the old one, and offers to change it: "The Sermon Title Card, the title on YouTube and the post on Facebook. Should I change those too?" It never changes a post by itself, because people have already seen it and shared it.

**The website is the exception.** It always shows the last version. If something changes that a sermon's page shows, the website is [published again](website.md#when-its-published), whether a flow is running or not.

**If something can still change, the flow starts more than once.** A bulletin's flow can start on Thursday and again on Saturday evening, both times for Sunday. The second time, it goes on with the same service: the order is read again, and only what has changed is made again and asked about again. If someone stopped it in between, like because of snow, [it doesn't start again on Saturday](#a-flow-that-was-stopped-stays-stopped), also if Thursday's bulletin was in the folder already.

## When something changes partway

**A field changes.** Someone corrects the passage after the Sermon Title Card and the texts are made, and both show it. What was made from it is [out of date](data.md#whats-out-of-date), so those steps are done again, and nothing else is. If one of them has an `approval` line, the new version is shown to whoever the line names now. [Everyone who was being asked](approvals.md#when-something-changes-while-people-are-asked) hears that a new one is coming.

**Something changes while a step is being done.** A worker isn't stopped. Its result is saved, and it's out of date right away, so the step is done again. Nobody is asked about it in between. An agent task is taken back.

**Someone gives a field that a step would have made.** Nobody makes it anymore. If the step that makes or finds that field has an `approval` line, and that person can't approve it, it still takes the yes. What someone hands over in the agent's main chat [counts as approved](approvals.md#when-a-person-gives-it).

**The flow changes.** Every record that's still on it follows the new version from then on.

| The change | What happens to a sermon that's still on the flow |
| --- | --- |
| A new step | It's done |
| A new step that sends | It's done, unless the sermon has been posted already |
| A step is gone | What it made stays. If it has something in the outbox, that's taken out. If something of it still waits for a yes, [it goes on waiting](#when-something-is-still-waiting) |
| A step has another name | If the tool and the settings are the same, it's the same step |
| A step has another tool | What's done stays done. The rest is done with the new one. If something is in the outbox for the old tool, it's taken out, unless it's being sent at that moment. Then that one counts, and the step isn't done with the new tool |
| One more post in `for` | Only the words for that one are written |
| Another setting | What's done stays done |
| Another `approval` line | It counts for what isn't approved yet and hasn't gone out. An open question is closed, and whoever the line names now is asked |
| No `approval` line anymore | From now on, nobody is asked. What was already waiting for a yes [goes on waiting](#when-something-is-still-waiting) |
| The flow has another name | With `churchkit flow rename`, everything moves along. If the file was just renamed, it's a new flow, and ChurchKit asks which one is meant |

### When something is still waiting

Say an elder is looking at the Sermon Title Card, and someone takes the step `title-card` or its `approval` line out of the flow. **That isn't a yes to this card.** The question stays open, and the video still waits for it. A yes from whoever can approve it now counts, and an admin always can. It still takes [as many as the line asked for](approvals.md#how-the-yeses-are-counted), and with `rule: all` all of them. The step stays on that run until what it made has its yes, or an admin has let it go. So if John wants the card different, it's still done over.

**The message that shows the change names it:** "The Sermon Title Card of The Good Shepherd is still waiting for John Carter." If an admin is asked about the change, they can answer that [it should go out without that yes](lists.md#may-they). Otherwise, it goes on waiting.

## Doing a step again

"Can you make the title larger?" The agent hands that in with `churchkit feedback add`, in that person's own words. They're kept with the card, [like everything that someone wants different](approvals.md#when-someone-wants-it-different). The step does it over, and the tool goes on from the version that's there. It doesn't begin a new one. If the step has an `approval` line, the new version needs a yes.

- **If nobody wants it different,** like after a file was damaged, it's `churchkit flow redo 7c31 --step title-card`, with a `--reason`. If the step works on several records, `--record` says which one. If the agent does that on its own, it adds `--from agent`.
- **If the flow is finished,** only that step is done. ChurchKit says what still shows the old version.
- **A step that posts** isn't done again while the post is up. To change what's there, there's [`change-post`](tool-list.md#change-post). A person picks that, or a flow has it as a step, like one that adds the subtitles to a video that's up already. If the post was refused, the same entry in the outbox goes out again.
- **A step that only code does** can't read what someone wants. If the office writes "The second hymn is wrong", the agent gets those words as a task and corrects what's behind them, here a line of the service. Then the bulletin is made again because of that.

## Steps after one that sends

A link is data like anything else. Say YouTube can't be reached, and the video is in [the outbox](outbox.md). There's no link yet, so:

- **A step that doesn't use the link goes on.** The Facebook post goes out.
- **A step that needs it goes into the outbox, too, and waits there.** If the Facebook post should link to the video, it says so with the setting `links_to: main-channel.post-video`. Its entry is sent once the video is up. The flow doesn't wait for either one. It's the same if the words of the post have the address of the sermon's page: the post waits in the outbox until the page is up, whether its step requires `step.website` or not.
- **A step that could use it goes on without it.** The website shows the sermon without a player. When the video is up, the page gets it.

If a church would rather hold the website until the video is up, it says so. Then this sermon's page waits in the outbox for the link, and [nothing else puts it online](website.md#which-sermons-are-on-it):

```yaml as=flow.steps
- name: website
  tool: github-pages-action.publish-website
  requires: [sermon.posts.main-channel.post-video.link]
```

If someone cancels the video, its link will never come. What waits for it isn't dropped. It's held, and [someone is asked](approvals.md#when-something-looks-off) whether it should go out without the link. It's the same for a post that has the address of the sermon's page, if someone cancels the page, or if no flow of the church puts sermons on the website. Then [the agent writes the words without it](approvals.md#telling-someone), and the question shows them.

## When it goes out, and where it goes

Two fields say something about one sermon or one clip only. A person sets them. **They're about posts:** the tools `post-video`, `post-audio`, `post-message`, `post-short` and `post-story`. The website has a field of its own, [`public`](website.md#which-sermons-are-on-it).

**`goes_out`,** on a sermon or a clip, is the day it goes out, and from what time on, like `2026-03-11T12:00:00-05:00`. Everything is done ahead of time, and people are asked ahead of time. Then it's put in the outbox, and waits there for its day. A step that posts does that, or for a clip [the task that posts clips](clips.md#posting-them-on-their-days). The day isn't part of what they say yes to, so moving it asks nobody again. If it couldn't go out on that day, because the computer was off or the website was down, it goes out as soon as it can. Only if its words are about a day that has passed, it's held, and [someone is asked](approvals.md#when-something-looks-off) whether it should still go out. Each clip has a message of its own.

**`goes_to`,** only on a clip, says where it's posted, if that isn't everywhere the flow says. `[main-channel]` means only there, and `[church-page.post-story]` means only that one kind of post. The other steps that post are skipped for it. If something for another place is in the outbox already, it's taken out.

## Other flows

Not every flow is about a sermon.

**A service.** (Services and bulletins are [in development](services.md).) It starts on Thursday for Sunday, and once more on Saturday in case the order has changed. A step waits for the ones that look up songs and readings, whether they find something or not:

```yaml as=flow
title: Sunday's bulletin
works_on: service

steps:
  - name: order
    tool: churchtrac.read-service

  - name: songs
    tool: churchkit.find-songs

  - name: readings
    tool: churchkit.add-readings

  - name: bulletin
    tool: churchkit.make-bulletin
    requires: [step.songs, step.readings]
    approval:
      who: [role.office]

  - name: print
    tool: office-folder.put-file
    settings:
      what: service.bulletin
```

**Clips.** One flow makes all the clips of a sermon, and a task on the schedule posts them. [Clips](clips.md#from-the-sermon-to-the-clip) has both.

**The church as a whole.** Some work isn't about one sermon, like making the website again after the church's look changed. (The look and the website are [in development](website.md), too.)

```yaml as=flow
title: The website in the new look
works_on: church

steps:
  - name: preview
    tool: churchkit.make-website
    approval:
      who: [role.admin]

  - name: publish
    tool: github-pages-action.publish-website
    requires: [step.preview]
```

**The yes is for the design.** The step `preview` makes the website in the new look on this computer, and an admin sees it. With their yes, the new look is [the agreed one](look.md#whats-in-the-folder), and it's saved as that. GitHub makes the website only from the agreed look. So a new look can be saved along with everything else before its yes, and nothing of it goes online.

There's one record for the church, and what the steps make is saved with it, like `church.sermon_website`. `make-website` also has to know the website's name and its address. The church has given those once, as [settings of the provider](tools.md#settings), so they aren't in the flow.

Here, what was made the last time doesn't count as done: a sermon is made once, and what a church does as a whole comes around again. So each start is a new run with an id of its own. That's why stopping one stops only that one, and the next one starts as always. It's the same for a flow that looks for something new each time, with `--record new`. If an older one is still open, it stays open, and neither one holds up the other.

> **Open:** [What else could a church ask a flow for?](open-questions.md#later-wishes)

## A church's own rules

A church can add rules, like "Every sermon has a passage before it goes out":

```yaml as=rule
name: passage-on-every-sermon
title: Every sermon has a passage
for: sermon
needs: [sermon.passage]
since: 2026-01-01
```

ChurchKit checks them before anything is sent. If a sermon breaks one, that sermon is held, and [an admin is asked](approvals.md#when-something-looks-off): it can be put right, or sent anyway. Nothing else is held up.

## Taking a sermon off a flow

Sometimes a sermon will never be finished: the recording is lost, or nobody wants it posted. `churchkit flow stop` takes it off. So does the answer ["No, don't post this sermon"](approvals.md#what-it-says) to a question about it.

**If someone says not to post it, that belongs to the sermon,** and not only to this flow. The answer notes that by itself. If someone says it in a chat, and it could also mean that something should be changed, [the agent asks first](approvals.md#after-a-no). Once it's clear that it shouldn't be posted at all, the agent notes it on the sermon first, and stops the flow after that, so that nothing goes out in between:

```text
churchkit record set sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --field not_to_be_posted --value true --from person.mark-jones
churchkit flow stop 7c31 --reason "Mark doesn't want this sermon posted" --from person.mark-jones
```

The second one is run once for each flow that's running on that sermon, or that's finished and still has something of it in the outbox, like a video for YouTube. What waits there is taken out, and nobody is asked about it again. If there's no such flow, the first one is enough. An approved clip of a flow that wasn't stopped, and that isn't in the outbox yet, is held, and [they're asked about it](approvals.md#when-something-looks-off) when its time comes. Whoever may stop a flow may say that a sermon isn't to be posted. [Nothing of that sermon goes out](outbox.md#before-anything-is-sent) then, from any flow. Whoever said it takes it off again, with `--value false`, and so can [everyone else who may take a cancel back](#a-flow-that-was-stopped-stays-stopped), together with everything else that it did.

- What was done stays.
- What still waits in the outbox, and no other flow needs, is taken out. Only something that's being sent at that moment can't be stopped. If the website's entry was still there, the sermon [isn't on the website](website.md#which-sermons-are-on-it), and no other sermon brings it there.
- **What the flow made and what hasn't gone out doesn't go out anymore,** whatever the flow was stopped for. A clip that has its yes isn't [ready](clips.md#posting-them-on-their-days) then, and if someone asks for it, ChurchKit says that its flow was stopped, and why. Only what another flow that wasn't stopped puts in goes out, or [one clip that an admin wants](#a-flow-that-was-stopped-stays-stopped).
- If the flow was on hold, [it's on hold again](#a-flow-that-was-stopped-stays-stopped) once it goes on.
- Open questions are closed, and everyone who was asked hears [that they don't have to answer](lists.md#not-needed-anymore). A yes that still comes in counts for what that person saw, and starts nothing.
- Something that someone turned down, or hasn't said yes to, [stays held](approvals.md#what-cant-be-sent).
- What's out already stays out, and whoever stopped the flow hears where it is. If someone said not to post the sermon, or stopped a flow that had been finished already, they're also [asked whether it should be taken down](lists.md#changed-their-mind). If it was stopped along the way for another reason, like a recording that never came, nobody is asked that.

The run says who stopped it and when, and the log says why. **If they change their mind,** [the same run goes on](#a-flow-that-was-stopped-stays-stopped).

### Stopping a flow that's finished

**A finished flow can be stopped, too, also if all of what it made is out.** Say the bulletin was approved on Thursday and is in the folder, and on Friday the church closes for snow. Or a flow's three clips have their yes, and wait for their days.

- **What hasn't gone out doesn't go out anymore,** like the clips.
- **What's out stays out.** The agent says where it is, and [asks whether it should be taken away](lists.md#changed-their-mind). A post or a page is hidden. A file in a folder, the agent takes away itself after the yes, and that's [a no to that file](approvals.md#where-a-no-is-kept).
- **The flow stays stopped.** So when the schedule comes to it on Saturday, [nothing starts](#a-flow-that-was-stopped-stays-stopped), and nobody is asked about a bulletin for a service that isn't held.

### Stopping a flow before it has begun

**"Cancel this week" counts right away,** also if the flow for that day hasn't begun. Then the command has the flow's name and the record, and no id:

```text
churchkit flow stop sunday --record sermon/next-sunday --reason "No service this week" --from person.mark-jones
```

- **When the schedule or the agent comes to that flow,** they find it stopped, and [it doesn't start](#a-flow-that-was-stopped-stays-stopped).
- **If there's no sermon for that day yet,** one begins with its date, [as with `churchkit flow start`](#which-record-it-works-on), and stays, empty. ChurchKit keeps a run that was started and stopped at the same moment, with no steps.
- **If that flow has a run on that record already,** that's the one that's stopped.
- **It's for every flow that the schedule starts for that day's sermon or service.** The agent runs the command once for each. If there's more than one, and their words don't say how much they mean, it asks.
- **If someone says it as an answer and may not run flows,** their answer stops the flow that asked. About the others, the agent tells them that they can't decide that, and [offers to pass it on](approvals.md#whose-it-is-and-where-it-goes).

### A flow that was stopped stays stopped

**Neither the schedule nor the agent starts it again for that record.** That's so for a service, a sermon and any other record. Whoever stopped it can have it go on, and so can someone else with the same role, anyone who may run flows, or an admin.

If something would start it, like the schedule on Saturday or a recording that comes in on Tuesday, `churchkit flow start` starts nothing. For the recording, it answers with a question to whoever stopped it, or to an admin if they can't be asked: "[You stopped this. Shall I start it again?](lists.md#start-it-again)" Until there's a yes, nothing of it goes out.

- **The schedule alone asks nothing,** because they've said that it's canceled. Only something new brings it up, like a recording that comes in. Then it's one question for everything that they stopped for that day.
- **The word of whoever stopped it is enough,** whether they were asked or say it by themselves, and also if they stopped it with an answer and may not run flows otherwise. So is the word of someone else with the same role.
- **After a no, it stays stopped.** A recording that came in is saved with its sermon.
- **The next Sunday isn't stopped.** That's another sermon, or another service.

**One sentence takes the whole cancel back,** like "Actually, let's post it." If someone who may says that, the agent undoes everything that the cancel did, and they don't have to say it again in other words. If the sermon wasn't to be posted, that's taken off. Then each flow that was stopped with it goes on:

```text
churchkit record set sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --field not_to_be_posted --value false --from person.mark-jones
churchkit flow start sunday --record sermon/6f1c2a9e-3b74-4c1d-9a52-0e8d7b41f3c6 --from person.mark-jones
```

- **It's the same run,** with the same id, and it goes on from where it was. What was made stays, and so does every yes to something that hasn't changed.
- **If it was on hold when it was stopped, it's on hold again,** for the same reason, until someone lets it go. That isn't so for [a hold that was only for asking](approvals.md#after-a-no): it's over once they've answered.
- **What the stop took out of the outbox is put in again,** and goes through [every check](outbox.md#before-anything-is-sent). A question that it closed is asked again, if its answer is still missing.
- **What someone said no to apart from that stays so,** like "Not on Facebook". Who takes that back is [the same as always](approvals.md#where-a-no-is-kept).
- **The agent says what's out already, and what was taken down.** What's out isn't sent again, and what was taken down isn't put back by itself.
- **A flow that was stopped before it had begun** is as if nobody had stopped it. The command only takes the stop off, and the schedule starts the flow at its time. If that has passed, the agent starts it.

**If an admin wants only one good clip of a stopped flow,** they say so, and that clip goes out. Nothing else of the flow does. The agent says first that the flow was stopped, and why, and whatever else holds the clip, like that the sermon isn't out yet, or that someone said not to post it. It posts the clip after they confirm, with `churchkit tool use` and `--from` that admin. That settles every reason that it named, so nobody is asked a second time. [What can't be skipped](outbox.md#when-a-person-says-go-ahead), like a yes that's missing, still counts.

### If a sermon is on two flows

That's fine, also at the same time. The fields are shared:

- **Nothing is made twice.** If one flow is transcribing the recording, the same step in the other one waits, and is done when the transcript is there.
- **Nothing is posted twice.** Both share one entry in the outbox.
- **If the two ask different people about the same Sermon Title Card,** it takes both yeses, and nothing with it goes out before that.
- **If the sermon is taken off one flow,** what the other one still needs stays in the outbox. If someone said not to post the sermon, [each flow that still has something of it there is stopped](#taking-a-sermon-off-a-flow). What comes from a flow that wasn't stopped is [held, and they're asked](outbox.md#before-anything-is-sent).

## Showing a flow, and changing one

`churchkit flow show sunday` prints the table and draws the picture. `churchkit flow show sunday --changed` shows the flow as it is next to the flow as it would be, with every line that's different. `churchkit flow status 7c31 --picture` draws where that run stands: what's done, what's waiting, and for whom. The pictures are PNG files in `work/`, made to be read on a phone. The agent sends the picture. It doesn't describe a flow from memory.

It takes the permission [`change-flow`](people.md#permissions) to change a flow. The agent shows the change and asks. After the yes, it makes the change with a command like `churchkit flow set` or `churchkit flow add-step`, and each one checks it before it's saved. Until then, the flow runs as it was. If someone wants a change and may not make it, the agent tells them so, and [offers to pass it on](approvals.md#whose-it-is-and-where-it-goes). Only if they want that, [whoever has that permission is asked](lists.md#may-they), and the admins if nobody has it.

**Before the agent writes or changes a flow, it reads what each tool needs and makes.** The skill for writing flows says what to look for. One thing is whether the same piece of information can come from two steps, like the title from the name of the recording's file and from a question to the pastor. The first step that finds it fills it in. If that could be the wrong one, the church hears it before the flow is changed, and the step can leave it out, with `exclude`.

**It asks what a step should wait for.** "This flow makes subtitles. Should the video wait for them?" And if a step needs something that no step makes, like a title, it asks who should be asked for it.

**It also asks about approvals.** If a step makes something that people will see, and nobody approves it, the agent asks: "Nobody approves the summary. Should someone?" What the church answers goes into the flow. A flow without the line sends what it made without anyone seeing it. That's the church's choice.

A flow that nobody needs anymore can be put away. ChurchKit moves the file to `flows/put-away/`, and the agent takes it off its schedule. If something is still on it, ChurchKit lists that, and each one is finished or taken off first.

## Outside a flow

People also just ask: "Can you change the description of last week's video?" The agent uses [a tool by itself](tools.md#using-a-tool-by-itself) for that. No flow is needed, and the same approvals count.
