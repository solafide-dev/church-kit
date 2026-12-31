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
- Lengths of time are written in ISO 8601, and repeated times in cron. Bringing in the recording is a step like any other.
- A step can say how long to wait before it looks again, and after how long a person is asked for help.
- A flow can say how long it goes on before it gives up. It says how many copies of it can run at once, and what happens when it starts and they're all running.
- A step with an `approval` line isn't done until someone has said yes to what it made.
- A step waits for what its tool needs and for what `requires` says, and for nothing else.
- What a step needs and no step makes comes from a person.
- If several steps may find the same thing, the first one that finds it fills it in. Whoever writes a flow looks whether the same thing can come from two steps.
- Something that takes judgment can be a step, if its answer goes on the record. If it decides what happens next, it's a skill.
- What's broken only stops the steps that need it.
- A flow can finish while a post is still in the outbox.
- If something is corrected after that, it's corrected on the sermon and on the website. ChurchKit lists what still shows the old version, and a person picks what else to change.
- What has to happen is a step, like telling someone that the sermon is online. A flow isn't finished before all of its steps are.
- `churchkit flow show` has a column that says who approves what.
- ChurchKit comes with [examples](lists.md#example-flows), and none of them is ever turned on by itself.
- `requires` is one plain list of fields and steps, like `[sermon.subtitles, step.songs]`. It only adds to what the tool needs.
- If two steps both always make the same field, the flow is refused, and ChurchKit says which two.
- If a flow is changed while a sermon is on it, the sermon follows the new version. What is done stays done, and a new step that posts skips a sermon that has already gone out.
- `flow start` is for one record. For many, the agent lists them and starts the flow for each one.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## What a flow looks like

This one is in `flows/sunday.yaml`. The name of the file is the name of the flow.

```yaml as=flow
title: Sunday's sermon
about: From the recording to YouTube, Facebook and the website
works_on: sermon
max_copies: 1
when_full: replace
give_up_after: P6D

steps:
  - name: recording
    tool: folder.ingest-recording
    retry_every: PT5M
    ask_after: PT2H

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

  - name: picture
    tool: churchkit.make-picture
    requires: [sermon.passage]
    approval:
      who: [role.elder]

  - name: posts
    tool: churchkit.write-posts
    settings:
      for: [youtube.post-video, facebook.post-message]
    requires: [sermon.summary]
    approval:
      who: [role.elder]

  - name: video
    tool: churchkit.make-video
    requires: [sermon.leveled, sermon.picture]

  - name: youtube
    tool: youtube.post-video
    settings:
      playlist: Sermons
    requires: [sermon.subtitles]

  - name: facebook
    tool: facebook.post-message
    requires: [sermon.picture]

  - name: website
    tool: github-pages.publish-website
    requires: [sermon.summary]
```

A step has a **name** that the church makes up, and a **tool** that says who does it and what. It can also have:

- **settings** for that tool, for this step only,
- **what this church requires** before the step runs, in addition to what the tool needs,
- **an approval**: who has to say yes to what the step made,
- **how long to wait** before it looks again, and before it [asks someone for help](#when-something-isnt-there-yet).

[Each field, and what you can write in it](church-files.md#flow), is in the details. A field that ChurchKit doesn't know is a mistake, and it says so. The order of the steps doesn't matter.

## When a step runs

**A step runs when the data it needs is there.** It doesn't matter who made it. If a tool wrote the transcript or a person typed in the title, it's there either way. [What "there" means](data.md#when-a-field-is-there) is exact: it has its yes, and it isn't out of date.

What a step waits for comes from two places:

1. **The tool** says what it can't work without. That's in its [contract](tools.md#the-contract). `post-video` always needs a video and a title.
2. **The church** adds to that with `requires`.

`churchkit flow show sunday` puts both together, so nobody has to know the tools by heart:

| Step | The tool needs | This church also requires | It makes | Who says yes |
| --- | --- | --- | --- | --- |
| `recording` | Nothing | | `sermon.recording` | Nobody |
| `level` | `sermon.recording` | | `sermon.leveled` | Nobody |
| `transcript` | `sermon.recording` | | `sermon.transcript` | Nobody |
| `subtitles` | `sermon.transcript` | | `sermon.subtitles` | Nobody |
| `summary` | `sermon.transcript` | | `sermon.summary`, and what it finds: the passage, the topics | `role.elder` |
| `picture` | `sermon.title` | `sermon.passage` | `sermon.picture` | `role.elder` |
| `posts` | `sermon.title` | `sermon.summary` | The words for each post, and a title where it has one | `role.elder` |
| `video` | `sermon.recording` | `sermon.leveled`, `sermon.picture` | `sermon.video` | Nobody |
| `youtube` | `sermon.video`, its title and words | `sermon.subtitles` | Its link | Nobody |
| `facebook` | Its words | `sermon.picture` | Its link | Nobody |
| `website` | `sermon.title`, `sermon.date` | `sermon.summary` | The page | Nobody |

In this flow, no step makes the title, so ChurchKit asks a person for it right away. (`recording` could read it from the name of the file, but only if the church has said how its files are named.) The passage can come from a person, or from the step `summary` if the preacher names it. So ChurchKit asks for that one only after `summary` has looked. [Asking for something that's missing](approvals.md#asking-for-something-thats-missing) has the rest.

It also draws the picture. Orange is a step that isn't done until someone has said yes. A dotted arrow is something that may come from there:

```mermaid
flowchart LR
  rec["recording"]
  lev["level"]
  tr["transcript"]
  sub["subtitles"]
  sum["summary"]
  posts["posts"]
  pic["picture"]
  vid["video"]
  yt["youtube"]
  fb["facebook"]
  web["website"]

  rec --> lev & tr
  tr --> sub & sum
  sum --> posts & web
  sum -.->|passage| pic
  lev --> vid
  pic --> vid & fb
  posts --> yt & fb
  vid --> yt
  sub --> yt

  classDef person fill:#a85a14,stroke:#a85a14,color:#fff
  class sum,posts,pic person
```

Nobody wrote those arrows down. They come from what each step needs and what each one makes.

### What a church can require

**A field,** like `sermon.subtitles`. A video can go up on YouTube without subtitles. If a church wants them on every video, it says so here.

**A step,** like `step.songs`. That's for two cases: a step that leaves no data behind, like telling someone something, and a step that may find nothing, like looking up the words of a song. The step that requires it waits until it's done, whether it found something or not.

**A step only waits if it's told to.** If the flow makes subtitles and nothing says that the video needs them, it can go out without them. ChurchKit [points that out](#checked-before-it-starts) when it checks the flow. What comes too late isn't added to the post by itself.

A church can add to what a tool needs. It can't take anything away.

### When a tool changes a field

A few tools don't make something new. They take a field and hand it back changed. `cut-recording` is one: afterward, the recording is only the sermon, and every time in the transcript has moved.

Every other step that needs or uses one of those fields waits until it's changed. The only ones that don't wait are the steps that make what `cut-recording` itself needs, like the transcript that says where the sermon starts.

A tool that only adds a line to a list isn't one of these. When `post-video` adds the new video to `sermon.media`, nobody has waited for it.

## What starts a flow

**The agent starts a flow.** ChurchKit is a program that only does something when a command is run. So there are two ways:

- **A task on the agent's own schedule,** like "every Sunday at three". It wakes the agent and says what it's responsible for now. The agent runs `churchkit flow start sunday --record sermon/today --from schedule.sunday`, and [stays with the flow until it's over](agent.md#how-it-drives-a-flow).
- **A person who asks for it.** The agent does the same.

**A flow doesn't say when it runs.** That's in [`config/schedule.yaml`](church-files.md#the-schedule), next to everything else that the agent should have on its schedule:

```yaml as=schedule
tasks:
  - name: sunday
    cron: "0 15 * * 0"
    prompt: Run ChurchKit's flow sunday for today's sermon, and stay with it until it's over. Use the skill churchkit-flows.
  - name: ask-for-title
    cron: "0 18 * * 6"
    prompt: Run ChurchKit's flow ask-for-title for tomorrow's sermon, and stay with it until it's over. Use the skill churchkit-flows.
  - name: retreat-reminder
    at: 2026-05-01T09:00:00-05:00
    prompt: Run ChurchKit's flow retreat-reminder for the retreat on May 29. Use the skill churchkit-flows.
```

That file is a reference, and nothing runs because of it. [The agent does the scheduling](agent.md#the-schedule), and compares what it has with this.

### Which record it works on

**`--record` says which one.** It's a date, a title, the first characters of an id, or [one of a few words](data.md#the-id-of-a-record) like `today` or `next-sunday`. If two fit, ChurchKit asks. If it's both, the second one waits until there's room.

If a task on the schedule started it, the command has [`--from schedule.sunday`](agent.md#when-the-schedule-starts-something) as well.

**The answer has the id of this run,** like `7c31`. Every other command about it takes that id: `churchkit flow status 7c31`. The run keeps it until it's over, and also if it goes on later. Without an id, `churchkit flow status` lists everything that's open.

- **If there's none for that day,** one begins, because a sermon needs only an id and a date. If someone gave its title on Tuesday, it's there already. It's the same for services. Of a church's own kind, none begins that way.
- **`--record new`** begins a sermon with what's given next to it, like `--title "The Good Shepherd"`. It's also for a flow whose first step brings the sermon in, like one that looks for new podcast episodes. Then nothing is given, and the run has no record until that step has found something. As long as it's still looking, a second `churchkit flow start` with `--record new` and nothing given begins no other run, and answers with that one. If there's nothing new, the run is finished.

**If the sermon is on that flow already,** nothing is begun a second time, and the answer says where that run stands. There's only one run of a flow on a record. (Only [the church as a whole](flows.md#other-flows) gets a new one each time.) If it was finished, had ended, or the sermon was taken off it, the same run goes on from there, with the same id. What's done stays done, and a message that was sent isn't sent again.

What a sermon already has isn't made again. If its summary is there but has no yes, and the flow asks for one, people are shown the summary that's there.

If a flow has ended and nothing was ever filled in on its sermon, that empty sermon is removed, unless another flow or an open question is about it.

### Short flows that share a sermon

A flow doesn't have to begin early in the week to get the title in time. That's a small flow of its own:

```yaml as=flow
title: Do we have a title yet?
works_on: sermon
max_copies: 1
when_full: replace
give_up_after: P1D

steps:
  - name: title
    tool: churchkit.ask
    settings:
      for: [sermon.title, sermon.passage]
      who: [role.pastor]
      words: "What's the title for tomorrow, and which passage is it?"
```

If the title is there already, nobody is asked, and the flow is finished right away. If the question is still open when Sunday's flow needs the title, nobody is asked a second time: [one question is enough](approvals.md#asking-for-something-thats-missing) for both flows. **The flows never hand anything to each other.** The sermon is what they share.

### A podcast, end to end

A church posts a podcast somewhere else, and wants a page for each episode. That's one flow, and a task that runs it every morning with `--record new`:

```yaml as=flow
title: New podcast episodes
works_on: sermon
max_copies: 1
when_full: wait

steps:
  - name: episode
    tool: podcast.ingest-recording
    settings:
      since: 2026-01-01
  - name: transcript
    tool: whisper.transcribe
  - name: summary
    tool: churchkit.write-summary
  - name: website
    tool: github-pages.publish-website
    requires: [sermon.summary]
```

Each run takes one episode, the oldest new one first. If there's another one, that's in `do_now`, and the agent runs it again.

### Many at once

**`flow start` is for one record.** Working through 200 old sermons is a job that comes up once, when a church moves in. The agent does it with what's there: it writes a small flow, lists the sermons with `churchkit record find sermon --missing summary`, and starts the flow for each one with a short script. `max_copies` and `when_full: wait` make the rest of them wait in line. Then the agent stays with all of them at once: without an id, `churchkit flow status` and `churchkit flow wait` are about everything that's open.

### How many copies, and for how long

**`max_copies`** says how many runs of this flow can go on at the same time, each for another record. **`when_full`** says what happens when it starts and that many are running:

- **`replace`:** the oldest one ends, and the new one starts. That's for a flow like Sunday's. If a church misses a Sunday, the old run is gone the moment the next one starts.
- **`replace`, for an earlier day:** if the new one's record is for an earlier day than all of the running ones, it waits until there's room. So nobody loses this Sunday's sermon by starting an older one. With `--replace-oldest`, it takes the other one's place.
- **`wait`:** the new one waits until there's room. That's for a flow that goes through 200 old sermons. This Sunday's always goes first.

Every flow has both lines, because neither answer is right for all of them. A run that's [finished](#when-a-flow-is-finished) doesn't count, even if something of it is still in the outbox.

**`give_up_after`** says how long one run can go on. For Sunday's flow, six days is a good choice: a recording that only comes on Friday is still taken. With two days, nobody would look for it anymore. Without it, a run ends when it's finished, stopped or replaced. If someone starts it again, the time starts again too.

## A step that works on several records

A flow works on one record. But a sermon can have three clips, and each one has to be cut, made and approved. So **if a tool works on records that belong to this one, the step does its work once for each of them.** Nothing has to be written in the flow for that. The tool says what it works on, and a clip belongs to a sermon because its field `clip.sermon` names it.

[The flow for clips](clips.md#from-the-sermon-to-the-clip) is one: it works on a sermon, and its step with `churchkit.make-clip` makes every clip of that sermon.

- **Each one goes its own way.** It has its own state, its own tries, its own question and yes, and its own list of what people wanted different. If an elder wants the second clip changed, only that one is made again.
- **If a step requires another one that works on the clips too,** each clip waits only for its own.
- **In [`do_now`](running.md#what-can-be-in-do_now), each one is an entry of its own.** Its command says which: `churchkit flow do 7c31 --step clip --record clip/0b7d`.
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
  retry_every: PT5M
  ask_after: PT2H
```

- **`retry_every`** is how long it waits before it looks again. If code does the looking, that's done [in the background](running.md#a-step-that-looks-again), with nobody there.
- **If only the agent can look,** like in a browser, each look costs a part of what the church pays for its AI. So it's when [`come_back`](running.md#waiting) tells the agent to look again. A church writes a longer time there, like `PT1H`.
- **`ask_after`** is when a person is asked for help. It goes on looking in the meantime. Without it, nobody is asked, and whoever `problems` names hears about it when the flow ends.
- **`ask`** says who. Without it, it's whoever `missing` names in [the church's settings](church-files.md#the-churchs-settings).

The person can [send the file, say that it's there now, or cancel this week](approvals.md#when-a-step-needs-help).

## When a flow ends unfinished

A run ends unfinished when its time is up, or when a newer one takes its place.

- **What was made stays on the sermon.** What's being made at that moment is still finished and saved.
- **The outbox goes on sending.** A post that waits there for [a last look](approvals.md#on-a-step-that-sends) keeps waiting for it.
- **The other open questions are closed,** and everyone who was asked hears that they don't have to answer. Something that was shown to someone and has no yes [stays held](approvals.md#what-cant-be-sent).
- **Whoever `problems` names hears** what wasn't finished, and what it was waiting for.

Nothing starts it again by itself. `churchkit flow start` with that sermon goes on where it ended.

**If what was missing comes after that,** because someone answers late or sends the recording, it's saved with the sermon, and the agent starts the flow for it again. If a newer sermon is on that flow right now, the older one waits until there's room.

**A yes that comes too late still counts** for what that person saw, and it's saved. The flow stays ended. The agent tells the owner: "John has said yes to the picture now. Should I go on with that sermon?"

`flow stop` is something else: someone doesn't want it anymore. Then [the outbox is emptied, too](#taking-a-sermon-off-a-flow).

## Checked before it starts

ChurchKit reads the whole flow before it does anything. It doesn't start if:

- a name leads nowhere: a tool, a provider, a field, a role or a person that doesn't exist,
- a setting isn't one that the tool has, or its value isn't allowed,
- a setting that has to be given is missing, also for a tool that another one uses,
- a tool can't work on this kind of record, or on one that belongs to it. A tool that begins records, like `ingest-recording`, can also be in a flow for the church as a whole,
- two steps have the same name, or always make the same field,
- a step needs something that no step makes and that [only ChurchKit writes](records.md), like the evened-out sound,
- two steps wait for each other.

It says which line is wrong, and what would fix it. A mistake in one flow never stops another one. If the flow was changed and the change has a mistake, the version that was agreed to goes on, and ChurchKit says what's wrong with the new one.

It also points out what may be a surprise, and starts anyway:

- "This flow makes subtitles, but `youtube` doesn't require them. The video may go out without them."
- "No step makes the title. Someone will be asked for it each time."
- "`recording` can wait until the flow ends, and nobody is asked for help."
- "An elder has up to 3 days to answer about the picture, and this flow gives up after 2."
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
  ready -->|someone starts it| working
  working -->|there's nothing to ask or to send| done
  working -->|a person has to answer| waiting
  waiting -->|a yes| done
  waiting -->|it should be different| working
  working -->|there's something to send| outbox
  outbox -->|it's there| done
  outbox -->|it's dropped| skipped
  working -->|it can't be done| failed
  outbox -->|it's refused| failed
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
| `failed` | It can't be done the way things are, and the admin knows why |

`not-yet` and `ready` are never saved. ChurchKit works them out again each time from what's there. The others are kept in [the run](work-files.md#run). Each run has a file, named by its id, like `data/runs/7c31.json`.

**A step only holds up the steps that need what it makes.** Everything else goes on.

If a step [works on several records](#a-step-that-works-on-several-records), each one has a state of its own.

### When a step is done

- **Its result was saved,** and if it has an `approval` line, there's a yes.
- **Everything it always makes is there already.** Someone gave it, or it was made before. Nobody makes it a second time. If a person gave it, [their yes may still be missing](approvals.md#when-a-person-gives-it).
- **It looked, and there was nothing to find.** A step that reads the passage from the transcript is done even if nobody named one. A step that needs the passage doesn't run then. A person is asked for it, because no step is left that could make it.
- **What it sends is there.** If nobody can look, it's done once the provider has taken it, and it says that nobody could look.
- **Everyone was told,** if it's there to tell people something.

What a tool only may find doesn't count. If the pastor writes the summary, the step `summary` is done, and nobody reads the transcript just for the topics.

### When a step is skipped

- What it would send was dropped, or something it needs was, so it will never come.
- The sermon [isn't posted there](#when-it-goes-out-and-where-it-goes).
- Its result would stay on this computer, and nothing that's left to do needs it, like the recording of a sermon that has its transcript.

## When a flow is finished

**A flow is finished when every step is done or skipped, or what it posts is in the outbox and can't go out now.** Waiting for a website is the outbox's work, and never the flow's. So a sermon doesn't stay open for three weeks because YouTube is down. The run says what's still on its way. The log gets a line, and nobody gets a message about it, unless there's a step for that.

| What's in the outbox | Is that step finished? |
| --- | --- |
| It can be sent now | No. Sending it is in `do_now`, or a worker is doing it |
| It's being sent, or it was sent and ChurchKit still looks whether it's there | No, for as long as that provider says that something can take to show up |
| Its provider is broken | Yes. When the provider works again, the flow stays finished, and the entry goes out with `churchkit outbox send` |
| Its day hasn't come | Yes |
| It needs the link of another post, someone's yes, or a person who [posts it by hand](provider-list.md#by-hand) | Yes |
| It waits for [the test](tools.md#the-test) of a new provider | Yes |
| Nobody can tell whether it's there, and someone was asked to look | Yes |

The same goes for a message that came up along the way, like "You don't have to answer anymore." So the agent stays with a flow until its last post and its last message are out, if nothing is in the way.

**A message to a person isn't left for later like that.** A flow with the step [`tell-ada`](approvals.md#telling-someone) isn't finished before Ada Vale has been told, even if her mailbox can't be reached right now. There's one exception: if the message is about a post that isn't up yet, it [waits in the outbox right behind that post](approvals.md#telling-someone).

**As long as something of it is in the outbox, what's in there is kept right.** If someone corrects the title while the video still waits for YouTube, the words and the video are made again, and whoever the steps name is asked again, just as if the flow weren't finished. Nothing goes out with the old title. The run is `running` again until that's done, with the same id. It doesn't count for `max_copies`, so it's in nobody's way.

**After that, only what someone picks is done again.** Say the title is corrected on Wednesday, and everything went out on Sunday. The title is right from then on, and so is the sermon's page on the website. Then ChurchKit says what still shows the old one, and offers to change it: "The picture, the title on YouTube and the post on Facebook. Should I change those too?" It never changes a post by itself, because people have already seen it and shared it.

**The website is the exception.** It always shows the last version. If something changes that a sermon's page shows, the website is [published again](website.md#when-its-published), whether a flow is running or not.

**If something can still change, the flow starts more than once.** A bulletin's flow can start on Thursday and again on Saturday evening, both times for Sunday. The second time, it goes on with the same service: the order is read again, and only what has changed is made again and asked about again.

## When something changes partway

**A field changes.** Someone corrects the passage after the picture and the texts are made. What was made from it is [out of date](data.md#whats-out-of-date), so those steps are done again, and nothing else is. If one of them has an `approval` line, the new version is shown to whoever the line names now. [Everyone who was being asked](approvals.md#when-something-changes-while-people-are-asked) hears that they don't have to answer.

**Something changes while a step is being done.** A worker isn't stopped. Its result is saved, and it's out of date right away, so the step is done again. Nobody is asked about it in between. An agent task is taken back.

**Someone gives a field that a step would have made.** Nobody makes it anymore. If the step always makes that field, has an `approval` line, and that person can't approve it, it still takes the yes. If the step only might have found it, like a passage, it doesn't.

**The flow changes.** Every record that's still on it follows the new version from then on.

| The change | What happens to a sermon that's still on the flow |
| --- | --- |
| A new step | It's done |
| A new step that sends | It's done, unless the sermon had already gone out everywhere else |
| A step is gone | What it made stays. If it has something in the outbox, that's taken out. If something of it still waits for a yes, [it goes on waiting](#when-something-is-still-waiting) |
| A step has another name | If the tool and the settings are the same, it's the same step |
| A step has another tool | What's done stays done. The rest is done with the new one. If something is in the outbox for the old tool, it's dropped, unless it's being sent at that moment. Then that one counts, and the step isn't done with the new tool |
| One more post in `for` | Only the words for that one are written |
| Another setting | What's done stays done |
| Another `approval` line | It counts for what isn't approved yet and hasn't gone out. An open question is closed, and whoever the line names now is asked |
| No `approval` line anymore | From now on, nobody is asked. What was already waiting for a yes [goes on waiting](#when-something-is-still-waiting) |
| The flow has another name | With `churchkit flow rename`, everything moves along. If the file was just renamed, it's a new flow, and ChurchKit asks which one is meant |

### When something is still waiting

Say an elder is looking at the picture, and someone takes the step `picture` or its `approval` line out of the flow. **That isn't a yes to this picture.** The question stays open for the same people, and the video still waits for it. The step stays on that run until what it made has its yes, or someone has let it go. So if John wants the picture different, it's still done over.

**The message that shows the change names it:** "The picture of The Good Shepherd is still waiting for John Carter." If the person who's asked about the change has the permission [`override`](people.md#permissions), they can answer that [it should go out without that yes](lists.md#change-waits). Otherwise, it goes on waiting.

## Doing a step again

"Can you make the title larger?" The agent hands that in with `churchkit feedback add`, in that person's own words. They're kept with the picture, [like everything that someone wants different](approvals.md#when-someone-wants-it-different). The step does it over, and the tool goes on from the version that's there. It doesn't begin a new one. If the step has an `approval` line, the new version needs a yes.

- **If nobody wants it different,** like after a file was damaged, it's `churchkit flow redo 7c31 --step picture`, with a `--reason`.
- **If the flow is finished,** only that step is done. ChurchKit says what still shows the old version.
- **A step that posts** isn't done again while the post is up. To change what's there, there's [`change-post`](tool-list.md#change-post). If the post was refused, the same entry in the outbox goes out again.
- **A step that only code does** can't read what someone wants. If the office writes "The second hymn is wrong", the agent gets those words as a task and corrects what's behind them, here a line of the service. Then the bulletin is made again because of that.

## Steps after one that sends

A link is data like anything else. Say YouTube can't be reached, and the video is in [the outbox](outbox.md). There's no link yet, so:

- **A step that doesn't use the link goes on.** The Facebook post goes out.
- **A step that needs it goes into the outbox, too, and waits there.** If the Facebook post should link to the video, it says so with the setting `links_to: youtube.post-video`. Its entry is sent once the video is up. The flow doesn't wait for either one.
- **A step that could use it goes on without it.** The website shows the sermon without a player. When the video is up, the page gets it.

If a church would rather hold the website until the video is up, it says so. Then the website waits in the outbox for the link:

```yaml as=flow.steps
- name: website
  tool: github-pages.publish-website
  requires: [sermon.posts.youtube.post-video.link]
```

If the video is dropped, its link will never come, so what waits for it is dropped as well, and the admin hears about it.

## When it goes out, and where it goes

Two fields on a sermon or a clip say something about this one only. A person sets them. **They're about posts:** the tools `post-video`, `post-audio`, `post-message`, `post-short` and `post-story`. The website has a field of its own, [`public`](website.md#which-sermons-are-on-it).

**`goes_out`** is the day it goes out, and from what time on, like `2026-03-11T12:00:00-05:00`. Everything is done ahead of time, and people are asked ahead of time. Then it's put in the outbox, and waits there for its day. The day isn't part of what they say yes to, so moving it asks nobody again. If it couldn't go out on that day, because the computer was off or the website was down, it isn't sent late by itself. ChurchKit asks for a new day. If several missed theirs, like all the clips of a month when YouTube was signed out, it's one question with a list.

**`goes_to`** says where it's posted, if that isn't everywhere the flow says. `[main-channel]` means only there, and `[church-page.post-story]` means only that one kind of post. The other steps that post are skipped. If something for another place is in the outbox already, it's dropped.

> **Open:** [What happens if the day to go out has passed?](open-questions.md#goes-out) · [Can one sermon go to fewer places than its flow says?](open-questions.md#goes-to)

## Other flows

Not every flow is about a sermon.

**A service.** It starts on Thursday for Sunday, and once more on Saturday in case the order has changed. A step waits for the ones that look up songs and readings, whether they find something or not:

```yaml as=flow
title: Sunday's bulletin
works_on: service
max_copies: 1
when_full: replace
give_up_after: P1D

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

**The church as a whole.** Some work isn't about one sermon, like making the website again after the church's look changed:

```yaml as=flow
title: The website in the new look
works_on: church
max_copies: 1
when_full: replace

steps:
  - name: website
    tool: churchkit.make-website
    approval:
      who: [role.admin]

  - name: publish
    tool: github-pages.publish-website
    requires: [church.sermon_website]
```

There's one record for the church, and what the steps make is saved with it, like `church.sermon_website`. Here, each start is a new run with an id of its own, and what was made the last time doesn't count as done: a sermon is made once, and what a church does as a whole comes around again. If one is still open, `when_full` says what happens.

> **Open:** [What else could a church ask a flow for?](open-questions.md#later-wishes)

## A church's own rules

A church can add rules, like "Every sermon has a passage before it goes out":

```yaml as=rule
name: passage-on-every-sermon
title: Every sermon has a passage
for: sermon
needs: [sermon.passage]
since: 2026-01-01
breaks: held
```

ChurchKit checks them before anything is sent. If a sermon breaks one, that sermon is held, and [an admin is asked](approvals.md#when-something-looks-off): it can be put right, or sent anyway. Nothing else is held up. With `breaks: told`, it goes out, and the admin hears about it. A rule never keeps something from being taken down.

A rule can also be about something that should have happened by then, like "a week later, it's on YouTube and in the podcast". That's `within: P7D`. If none of that can say it, there can be a few lines of code next to the rule.

> **Open:** [What can a church's own rule say?](open-questions.md#own-rules)

## Taking a sermon off a flow

Sometimes a sermon will never be finished: the recording is lost, or nobody wants it posted. `churchkit flow stop` takes it off.

- What was done stays.
- What still waits in the outbox is taken out. Only something that's being sent at that moment can't be stopped.
- Open questions are closed, and everyone who was asked hears that they don't have to answer.
- Something that someone turned down, or hasn't said yes to, [stays held](approvals.md#what-cant-be-sent).

The log says who stopped it.

### If a sermon is on two flows

That's fine, also at the same time. The fields are shared:

- **Nothing is made twice.** If one flow is transcribing the recording, the same step in the other one waits, and is done when the transcript is there.
- **Nothing is posted twice.** Both share one entry in the outbox.
- **If the two ask different people about the same picture,** it takes both yeses, and nothing with it goes out before that.
- **If the sermon is taken off one flow,** what the other one still needs stays in the outbox.

## Showing a flow, and changing one

`churchkit flow show sunday` prints the table and draws the picture. `churchkit flow show sunday --changed` shows the flow as it is next to the flow as it would be, with every line that's different. `churchkit flow status 7c31 --picture` draws where that run stands: what's done, what's waiting, and for whom. The pictures are PNG files in `work/`, made to be read on a phone. The agent sends the picture. It doesn't describe a flow from memory.

It takes the permission [`change-flow`](people.md#permissions) to change a flow. The agent does it with commands like `churchkit flow set` and `churchkit flow add-step`, and each one checks the change before it's saved. The change doesn't count until there's a yes, and until then the flow runs as it was.

**Before the agent writes or changes a flow, it reads what each tool needs and makes.** The skill for writing flows says what to look for. One thing is whether the same piece of information can come from two steps, like the passage from the order of service and from the transcript. The first step that finds it fills it in. If that could be the wrong one, the church hears it before the flow is changed.

**It asks what a step should wait for.** "This flow makes subtitles. Should the video wait for them?"

**It also asks about approvals.** If a step makes something that people will see, and nobody approves it, the agent asks: "Nobody approves the summary. Should someone?" What the church answers goes into the flow. A flow without the line sends what it made without anyone seeing it. That's the church's choice.

A flow that nobody needs anymore can be put away. ChurchKit moves the file to `flows/put-away/`, and the agent takes it off its schedule. If something is still on it, ChurchKit lists that, and each one is finished or taken off first.

## Outside a flow

People also just ask: "Can you change the description of last week's video?" The agent uses [a tool by itself](tools.md#using-a-tool-by-itself) for that. No flow is needed, and the same approvals count.
