# Flows

A flow is what a church wants done, written down as a list of steps. ChurchKit follows it. It comes with examples to start from, and none of them is ever turned on by itself.

## What a flow looks like

This one is in `flows/sunday.yaml`. The name of the file is the name of the flow.

```yaml as=flow
title: Sunday's sermon
about: From the recording to YouTube, Facebook and the website
works_on: sermon
starts: Sunday 15:00

steps:
  - name: recording
    tool: drive.take-in-recording

  - name: level
    tool: churchkit.level-audio

  - name: transcript
    tool: whisper.transcribe

  - name: subtitles
    tool: churchkit.make-subtitles

  - name: summary
    tool: churchkit.write-summary
    approval: title.elder

  - name: picture
    tool: churchkit.make-card
    requires: [sermon.passage]
    approval: title.elder

  - name: posts
    tool: churchkit.write-posts
    settings:
      for: [youtube.post-video, facebook.post-message]
    requires: [sermon.summary]
    approval: title.elder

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
- **an approval**: who has to say yes to what the step made.

[Each field, and what you can write in it](church-files.md#flow), is in the details. A field that ChurchKit doesn't know is a mistake, and it says so. The order of the steps doesn't matter.

> **Open:** [Which files are YAML, and which are JSON?](open-questions.md#file-format)

## When a step runs

**A step runs when the data it needs is there.** It doesn't matter who made it. If a tool wrote the transcript or a person typed in the title, it's there either way.

What a step waits for comes from two places:

1. **The tool** says what it can't work without. That's in its [contract](tools.md#the-contract), and a flow can't take it away. `post-video` always needs a video and a title.
2. **The church** adds to that with `requires`.

`churchkit flow show sunday` puts both together, so nobody has to know the tools by heart:

| Step | The tool needs | This church also requires | It makes | Who says yes |
| --- | --- | --- | --- | --- |
| `recording` | `sermon.date` | | `sermon.recording` | Nobody |
| `level` | `sermon.recording` | | `sermon.leveled` | Nobody |
| `transcript` | `sermon.recording` | | `sermon.transcript` | Nobody |
| `subtitles` | `sermon.transcript` | | `sermon.subtitles` | Nobody |
| `summary` | `sermon.transcript` | | `sermon.summary` | `title.elder` |
| `picture` | `sermon.title` | `sermon.passage` | `sermon.picture` | `title.elder` |
| `posts` | `sermon.title` | `sermon.summary` | The title and the words for each post | `title.elder` |
| `video` | `sermon.recording` | `sermon.leveled`, `sermon.picture` | `sermon.video` | Nobody |
| `youtube` | `sermon.video`, its title and words | `sermon.subtitles` | Its link | Nobody |
| `facebook` | Its words | `sermon.picture` | Its link | Nobody |
| `website` | `sermon.title`, `sermon.date` | `sermon.summary` | The page | Nobody |

No step makes the title, so a person gives it. The passage can come from a person, or from the step `summary` if the preacher names it. If something is missing and no step is left that could make it, [ChurchKit asks a person](approvals.md#asking-for-something-thats-missing).

It also draws the picture. Orange is a step that isn't done until someone has said yes:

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

**A step,** like `step.save`. That's for a step that leaves no data behind, like saving the work or sending a reminder.

A church can add to what a tool needs. It can't take anything away.

> **Open:** [Should a step wait for everything this flow is making that it could use?](open-questions.md#wait-for-optional) As it stands, only `requires` makes it wait. If a church forgets the line, the video goes out without subtitles, or with the raw sound.

### When a tool changes a field

A few tools don't make something new. They take a field and hand it back changed. `cut-recording` is one: afterward, the recording is only the sermon, and every time in the transcript has moved.

Every other step that uses one of those fields waits until it's changed. The only ones that don't wait are the steps that make what `cut-recording` itself needs, like the transcript that says where the sermon starts.

> **Open:** [What if a step changes a field that other steps use?](open-questions.md#changed-fields)

## What starts a flow

| Written like this | When it starts, and for which record |
| --- | --- |
| `starts: Sunday 15:00` | Every Sunday at three, for the sermon of that day |
| `starts: Monday, Thursday 18:30` | On both days |
| `starts: every day 07:00` | Every day |
| `starts: { at: every day 07:00, finds: podcast.import-sermons }` | Every day, that tool looks for new sermons. The flow starts for each one it finds |
| `starts: { new: clip }` | As soon as there's a new clip. If someone has to approve the step that begins clips, it's after the yes |
| No `starts` | When someone asks |

The time is by the church's clock. ChurchKit doesn't run by itself all day, so [the agent puts the time on its schedule](agent.md#the-schedule). If a flow should have started and didn't, ChurchKit says so the next time anything runs.

Someone can also just ask for it: "Here's Sunday's recording." Then the agent runs:

```text
churchkit flow start sunday --recording ~/Downloads/sunday.mp3 --date 2026-03-08
```

The recording is a field like any other. A person gave it, so the step `recording` is done.

### Which record it works on

When the clock starts a flow for sermons, it works on **the sermon of that day**. If someone gave its title on Tuesday, that sermon is there already. If not, one begins now, with only its date.

Then the first step looks for the recording. It takes the newest file in the folder that isn't on a sermon yet. If the file's name has a date in it, it has to be this sermon's date.

- **Nothing there yet:** the step waits, and looks again at each regular check. That isn't a failure.
- **Two that could be right:** ChurchKit asks which one it is.
- **The same recording as last week's sermon:** ChurchKit can tell, no matter what the file is called, and doesn't take it.

> **Open:** [Which sermon does a flow work on when the clock starts it?](open-questions.md#which-record)

### Many at once

A tool that finds sermons can find 200 of them. Each one becomes a record of its own and goes through the flow by itself. `settings: { limit: 10 }` takes ten at a time. ChurchKit starts only as many steps as [the computer can handle](running.md#how-many-at-once).

### A flow for sermons that are there already

`churchkit flow start sunday sermon/2024-05-12-hope` puts an older sermon on a flow. `--missing sermon.summary` takes every sermon that has none. What a sermon already has isn't made again.

> **Open:** [How does an older sermon get on a flow, and off it again?](open-questions.md#several-flows)

## Checked before it starts

ChurchKit reads the whole flow before it does anything. It doesn't start if:

- a name leads nowhere: a tool, a provider, a field, a title or a person that doesn't exist,
- a setting isn't one that the tool has, or its value isn't allowed,
- a setting that has to be given is missing,
- a tool can't work on this kind of record,
- two steps have the same name, or make the same field,
- a step needs something that no step makes and that a person can't give, like a video,
- a step posts something, and nobody writes the words for it,
- two steps wait for each other.

It says which line is wrong, and what would fix it. A mistake in one flow never stops another one.

It also points out what may be a surprise, and starts anyway:

- "This flow makes subtitles, but `youtube` doesn't require them. The video may go out without them."
- "Nobody approves the summary."

> **Open:** [Can two steps make the same field?](open-questions.md#same-field-twice)

Then it checks the providers that the flow uses. If one is broken, only the steps that need it wait ([When something breaks](trouble.md#before-a-flow-starts)).

## Where a step can be

```mermaid
flowchart TD
  notyet["not yet"]
  ready["ready"]
  working["working"]
  waiting["waiting"]
  outbox["outbox"]
  done(["done"])
  skipped(["skipped"])
  failed["failed"]

  notyet -->|everything it needs is there| ready
  ready -->|someone starts it| working
  working --> done
  working -->|a person has to answer| waiting
  waiting -->|the answer is in| working
  working -->|there's something to send| outbox
  outbox -->|it's there| done
  outbox -->|it's dropped| skipped
  working -->|it can't be done| failed
  failed -->|someone fixed it| ready
```

| State | What it means |
| --- | --- |
| `not yet` | Something it needs isn't there |
| `ready` | It can start now |
| `working` | A worker, a helper or the agent has it |
| `waiting` | It's waiting for someone's yes, an answer, a date, a provider that isn't working, or a file that hasn't arrived |
| `outbox` | What it sends is in [the outbox](outbox.md), and goes out as soon as it can |
| `done` | The result was checked and saved |
| `skipped` | It won't be done. ChurchKit says why |
| `failed` | It can't be done the way things are, and the admin knows why |

`not yet` and `ready` are never saved. ChurchKit works them out again each time from what's there. The others are kept in [the run](work-files.md#run): one file for each flow and record, in `data/runs/`.

**A step only holds up the steps that need what it makes.** Everything else goes on.

### When a step is done

- **Its result was saved,** and if it has an `approval` line, there's a yes.
- **What it makes is there already.** Someone gave it, or it was made before, and it isn't out of date. Nobody makes it a second time.
- **It looked, and there was nothing to find.** A step that reads the passage from the transcript is done even if nobody named one. A step that needs the passage doesn't run then. A person is asked for it, because no step is left that could make it.

### When a step is skipped

- Something it needs was dropped from the outbox, so it will never come.
- The sermon [doesn't go there](#when-it-goes-out-and-where-it-goes).
- Its result would stay on this computer, and nothing that's left to do needs it.

## When a flow is finished

A flow is finished when every step is done or skipped. The log gets a line, and the run's file stays.

**Finished stays finished.** If someone corrects the speaker of a sermon from last year, the title is corrected and nothing else happens by itself. ChurchKit says what still has the old name in it: the picture, the video, the post. Someone can then ask for each one to be made again.

There's one exception: **a service isn't finished before its day is over.** If the order changes on Saturday, the bulletin is made again, and whoever approved it is asked again.

> **Open:** [When is a flow finished, and what still happens after that?](open-questions.md#flow-finished)

## When something changes partway

**A field changes.** Someone corrects the passage after the picture and the texts are made. What was made from it is [out of date](data.md#whats-out-of-date), so those steps are done again, and nothing else is. If one of them has an `approval` line, the new version is shown to the same people.

**Someone gives a field that a step would have made.** That step is done, and the person's version is used.

**The flow changes.** Every record that's still on it follows the new version from then on.

| The change | What happens to a sermon that's still on the flow |
| --- | --- |
| A new step | It's done |
| A new step that sends | It's done, unless the sermon had already gone out everywhere else |
| A step is gone | What it made stays |
| A step has another name | If the tool and the settings are the same, it's the same step |
| A new `approval` line | It counts for what isn't approved yet and hasn't gone out |
| Another setting | What's done stays done |

> **Open:** [What does a change to a flow mean for sermons that are on it?](open-questions.md#flow-changes)

## Steps after one that sends

A link is data like anything else. Say YouTube can't be reached, and the video is in [the outbox](outbox.md). There's no link yet, so:

- **A step that doesn't use the link goes on.** The Facebook post goes out.
- **A step that needs it waits.** If the Facebook post should link to the video, it can't go out without it.
- **A step that could use it goes on without it.** The website shows the sermon without a player. When the video is up, the page gets it.

If a church would rather hold the website until the video is up, it says so:

```yaml as=flow.steps
- name: website
  tool: github-pages.publish-website
  requires: [sermon.posts.youtube.post-video.link]
```

## When it goes out, and where it goes

Two fields on a sermon or a clip say something about this one only. A person sets them.

**`goes_out`** is the day it goes out, and from what time on, like `2026-03-11 12:00`. Steps that send it wait for that. Everything else is done ahead of time, and people are asked ahead of time too. If nothing ran on that day, because the computer was off, it isn't sent late by itself. ChurchKit asks for a new day.

**`goes_to`** says where it goes, if that isn't everywhere the flow says. `[main-channel]` means only there. The other steps that send are skipped.

> **Open:** [What happens if the day to go out has passed?](open-questions.md#goes-out)

## A flow for the church as a whole

Some work isn't about one sermon, like making the website again after the church's look changed. Such a flow has `works_on: church`. There's one record for the church, and what the steps make is saved with it, like `church.website`.

> **Open:** [Does the church have a record of its own?](open-questions.md#church-record)

## A church's own rules

A church can add rules, like "Every sermon has a passage before it goes out":

```yaml as=rule
name: passage-on-every-sermon
title: Every sermon has a passage
for: sermon
needs: [sermon.passage]
breaks: held
```

ChurchKit checks them before anything is sent. If a sermon breaks one, that sermon waits and ChurchKit says why. Nothing else is held up. With `breaks: told`, it goes out, and the admin hears about it.

> **Open:** [What can a church's own rule say?](open-questions.md#own-rules)

## Taking a sermon off a flow

Sometimes a sermon will never be finished: the recording is lost, or nobody wants the clip. `churchkit flow stop` takes it off. What was done stays, open questions are closed, and everyone who was asked hears that they don't have to answer. The log says who stopped it.

A sermon can be on two flows, like one for Sunday and one for clips. The fields are shared, so nothing is made twice.

## Showing a flow, and changing one

`churchkit flow show sunday` prints the table and draws the picture. `churchkit flow show sunday --changed` shows the flow as it is next to the flow as it would be, with every line that's different. The agent sends that picture. It doesn't describe a flow from memory.

Only an admin can change a flow, [unless the church says otherwise](people.md#who-may-do-what). The agent writes the change into the file. It doesn't count until there's a yes, and until then the flow runs as it was.

**The skill for writing flows asks about approvals.** If a step makes something that people will see, and nobody approves it, the agent asks: "Nobody approves the summary. Should someone?" What the church answers goes into the flow. A flow without the line sends what it made without anyone seeing it. That's the church's choice.

A flow that nobody needs anymore can be put away. ChurchKit moves the file to `flows/put-away/`, and the agent takes it off its schedule.

## Outside a flow

People also just ask: "Can you change the description of last week's video?" The agent uses [a tool by itself](tools.md#using-a-tool-by-itself) for that. No flow is needed, and the same approvals count.
