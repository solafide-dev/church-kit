# Flows

A flow is what a church wants done, written down as a list of steps. ChurchKit follows it.

**Decided on this page:**

- A flow is a list of steps. A step has a name, a tool and its settings, and it can have `requires` and `approval`.
- A step runs when the data that it needs is there, no matter who made it. There's no order to write down.
- A flow works on one kind of record.
- A step with an `approval` line isn't done until someone has said yes to what it made.
- What a step needs and no step makes comes from a person.
- What's broken only stops the steps that need it.
- A flow can finish while something is still in the outbox.
- The commands are `churchkit flow start`, `flow continue` and `flow answer`. `flow show` has a column that says who approves what.
- ChurchKit comes with [examples](lists.md#example-flows), and none of them is ever turned on by itself.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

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
    tool: churchkit.make-picture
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

**A step runs when the data it needs is there.** It doesn't matter who made it. If a tool wrote the transcript or a person typed in the title, it's there either way. [What "there" means](data.md#when-a-field-is-there) is exact: it has its yes, and it isn't out of date.

What a step waits for comes from two places:

1. **The tool** says what it can't work without. That's in its [contract](tools.md#the-contract). `post-video` always needs a video and a title.
2. **The church** adds to that with `requires`.

`churchkit flow show sunday` puts both together, so nobody has to know the tools by heart:

| Step | The tool needs | This church also requires | It makes | Who says yes |
| --- | --- | --- | --- | --- |
| `recording` | Nothing. It looks from the sermon's day on | | `sermon.recording` | Nobody |
| `level` | `sermon.recording` | | `sermon.leveled` | Nobody |
| `transcript` | `sermon.recording` | | `sermon.transcript` | Nobody |
| `subtitles` | `sermon.transcript` | | `sermon.subtitles` | Nobody |
| `summary` | `sermon.transcript` | | `sermon.summary`, and what it finds: the passage, the topics | `title.elder` |
| `picture` | `sermon.title` | `sermon.passage` | `sermon.picture` | `title.elder` |
| `posts` | `sermon.title` | `sermon.summary` | The words for each post, and a title where it has one | `title.elder` |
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

**A step,** like `step.songs`. That's for two cases: a step that leaves no data behind, like sending a reminder, and a step that may find nothing, like looking up the words of a song. The step that requires it waits until it's done, whether it found something or not.

A church can add to what a tool needs. It can't take anything away.

> **Open:** [Should a step wait for what it could use, if this flow is making it?](open-questions.md#wait-for-optional) As it stands, only `requires` makes it wait. If a church forgets the line, the video goes out without subtitles, or with the raw sound.
>
> **Open:** [What can `requires` say?](open-questions.md#requires)

### When a tool changes a field

A few tools don't make something new. They take a field and hand it back changed. `cut-recording` is one: afterward, the recording is only the sermon, and every time in the transcript has moved.

Every other step that needs or uses one of those fields waits until it's changed. The only ones that don't wait are the steps that make what `cut-recording` itself needs, like the transcript that says where the sermon starts.

A tool that only adds a line to a list isn't one of these. When `post-video` adds the new video to `sermon.media`, nobody has waited for it.

> **Open:** [What if a step changes a field that other steps use?](open-questions.md#changed-fields)

## What starts a flow

| Written like this | When it starts, and for which record |
| --- | --- |
| `starts: Sunday 15:00` | Every Sunday at three, for the sermon of that day |
| `starts: { at: Thursday 09:00, for: Sunday }` | Every Thursday at nine, for next Sunday's service |
| `starts: Monday, Thursday 18:30` | On both days |
| `starts: every day 07:00` | Every day, for whatever is there for that day. It never begins a record |
| `starts: { at: every day 07:00, finds: podcast.import-sermons, settings: { since: 2026-01-01 } }` | Every day, that tool looks for new sermons, with these settings. The flow starts for each one it finds |
| `starts: { new: clip }` | As soon as there's a new clip. If someone has to approve the step that begins clips, it's after the yes. Clips that are there when the flow is turned on aren't new |
| No `starts` | When someone asks |

The time is by the church's clock. ChurchKit doesn't run by itself all day, so [the agent puts the time on its schedule](agent.md#the-schedule). Whatever runs next starts a flow whose time has come. The admin only hears about it if it's more than 20 hours late.

Someone can also just ask for it: "Here's Sunday's recording." Then the agent runs:

```text
churchkit flow start sunday --recording ~/Downloads/sunday.mp3 --date 2026-03-08
```

The recording is a field like any other. A person gave it, so the step `recording` is done.

**If the sermon is on that flow already,** `flow start` does the same as `flow continue`. If the flow was finished, or the sermon was taken off it, it goes on where it ended. What's done stays done, and a message that was sent isn't sent again.

### Which record it works on

When the clock starts a flow for sermons, it works on **the sermon of that day**. If someone gave its title on Tuesday, that sermon is there already. If not, one begins now, with only its date. If there are two sermons that day, the flow runs for each of them.

It's the same for services. One begins with only its date, as `2026-03-08-service`, and the first step fills it in. If the planning program has a second one that day, that one begins too, and the flow runs for both. Of a church's own kind, the clock begins nothing.

Then the first step looks for the recording. If a file has a date in its name, that has to be the sermon's day. If it has none, it has to be the day that the file was put in the folder.

- **Nothing there yet:** the step waits, and looks again at each regular check. That isn't a failure. It doesn't look before the sermon's day, so a flow can start on Thursday to get the picture ready.
- **Two that could be right:** ChurchKit asks which one it is. It also asks if there's one file and two sermons that day.
- **A file that's older,** like last week's or a wedding, isn't taken. ChurchKit also knows every recording that's on a sermon already, no matter what the file is called.
- **Still nothing the next evening:** [someone is asked](lists.md#no-recording) whether there is one.

> **Open:** [Which sermon does a flow work on when the clock starts it?](open-questions.md#which-record)

### Many at once

A tool that finds sermons can find 200 of them. Each one becomes a record of its own and goes through the flow by itself. `settings: { limit: 10 }` brings in ten at a time. A flow works on five records at once, unless it says something else with `records_at_once`. The next one begins when one is finished, and this Sunday's always goes first. ChurchKit starts only as many steps as [the computer can handle](running.md#how-many-at-once).

> **Open:** [What keeps 200 old sermons from asking an elder 200 questions?](open-questions.md#many-at-once)

### A flow for sermons that are there already

`churchkit flow start sunday sermon/2024-05-12-hope` puts an older sermon on a flow. `--missing sermon.summary` takes every sermon that has none.

What a sermon already has isn't made again. If its summary is there but has no yes, and the flow asks for one, people are shown the summary that's there.

> **Open:** [How does an older sermon get on a flow, and off it again?](open-questions.md#several-flows)

## Checked before it starts

ChurchKit reads the whole flow before it does anything. It doesn't start if:

- a name leads nowhere: a tool, a provider, a field, a title or a person that doesn't exist,
- a setting isn't one that the tool has, or its value isn't allowed,
- a setting that has to be given is missing, also for a tool that another one uses,
- a tool can't work on this kind of record,
- two steps have the same name, or always make the same field,
- a step needs something that no step makes and that [only ChurchKit writes](records.md), like the evened-out sound,
- two steps wait for each other.

It says which line is wrong, and what would fix it. A mistake in one flow never stops another one. If the flow was changed and the change has a mistake, the version that was agreed to goes on, and ChurchKit says what's wrong with the new one.

It also points out what may be a surprise, and starts anyway:

- "This flow makes subtitles, but `youtube` doesn't require them. The video may go out without them."
- "No step makes the title. Someone will be asked for it each time."
- "`put-away` moves the recording as soon as it's here, and waits for no post."

> **Open:** [Can two steps make the same field?](open-questions.md#same-field-twice)

Then it [checks the providers](trouble.md#before-a-flow-starts) that the flow uses, with the settings of its steps. If one is broken, only the steps that need it wait.

> **Open:** [What is looked at before a flow starts?](open-questions.md#preflight)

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
| `not yet` | Something it needs isn't there |
| `ready` | It can start now |
| `working` | A worker, a helper or the agent has it |
| `waiting` | It's waiting for someone's yes, an answer, a provider that isn't working, or a file that hasn't arrived |
| `outbox` | What it sends is in [the outbox](outbox.md), and goes out as soon as it can, or on its day |
| `done` | The result was checked and saved |
| `skipped` | It won't be done. ChurchKit says why |
| `failed` | It can't be done the way things are, and the admin knows why |

`not yet` and `ready` are never saved. ChurchKit works them out again each time from what's there. The others are kept in [the run](work-files.md#run): one file for each flow and record, in `data/runs/`.

**A step only holds up the steps that need what it makes.** Everything else goes on.

> **Open:** [Is there a file for each run?](open-questions.md#run-file) · [Which states and endings are there?](open-questions.md#states)

### When a step is done

- **Its result was saved,** and if it has an `approval` line, there's a yes.
- **Everything it always makes is there already.** Someone gave it, or it was made before. Nobody makes it a second time. If a person gave it, [their yes may still be missing](approvals.md#when-a-person-gives-it).
- **It looked, and there was nothing to find.** A step that reads the passage from the transcript is done even if nobody named one. A step that needs the passage doesn't run then. A person is asked for it, because no step is left that could make it.
- **What it sends is there.** If nobody can look, it's done once the provider has taken it, and it says that nobody could look.

What a tool only may find doesn't count. If the pastor writes the summary, the step `summary` is done, and nobody reads the transcript just for the topics.

### When a step is skipped

- What it would send was dropped, or something it needs was, so it will never come.
- The sermon [isn't posted there](#when-it-goes-out-and-where-it-goes).
- Its result would stay on this computer, and nothing that's left to do needs it, like the recording of a sermon that has its transcript.

## When a flow is finished

**A flow is finished when every step is done, skipped or in the outbox, and nothing waits for what's in the outbox.** So a sermon doesn't stay open for three weeks because YouTube is down. The run says what's still on its way. The log gets a line, and nobody gets a message about it.

**As long as something of it is in the outbox, what's in there is kept right.** If someone corrects the title while the video still waits for YouTube, the words and the video are made again, and whoever the steps name is asked again, just as if the flow weren't finished. Nothing goes out with the old title.

**After that, finished stays finished.** If someone corrects the speaker of a sermon from last year, the name is corrected and nothing else happens by itself. ChurchKit says what still has the old name in it: the picture, the video, the post. Someone can then ask for each one to be made again.

There are two exceptions:

- **The website** always shows the last version. If something changes that a sermon's page shows, the website is [published again](website.md#when-its-published), whether a flow is running or not.
- **A service isn't finished before its day is over.** If the order changes on Saturday, the bulletin is made again, and people are asked again. When the day is over, everything that still waits for a yes is closed, and those steps are skipped. Only what waits for that moment is still done, like writing down what was sung.

> **Open:** [What still happens after a flow is finished?](open-questions.md#flow-finished)

## When something changes partway

**A field changes.** Someone corrects the passage after the picture and the texts are made. What was made from it is [out of date](data.md#whats-out-of-date), so those steps are done again, and nothing else is. If one of them has an `approval` line, the new version is shown to whoever the line names now. [Everyone who was being asked](approvals.md#when-something-changes-while-people-are-asked) hears that they don't have to answer.

**Something changes while a step is being done.** A worker isn't stopped. Its result is saved, and it's out of date right away, so the step is done again. Nobody is asked about it in between. An agent task is taken back.

**Someone gives a field that a step would have made.** Nobody makes it anymore. If the step always makes that field, has an `approval` line, and that person can't approve it, it still takes the yes. If the step only might have found it, like a passage, it doesn't.

**The flow changes.** Every record that's still on it follows the new version from then on.

| The change | What happens to a sermon that's still on the flow |
| --- | --- |
| A new step | It's done |
| A new step that sends | It's done, unless the sermon had already gone out everywhere else |
| A step is gone | What it made stays. If it has something in the outbox, that's taken out |
| A step has another name | If the tool and the settings are the same, it's the same step |
| A step has another tool | What's done stays done. The rest is done with the new one |
| One more post in `for` | Only the words for that one are written |
| Another setting | What's done stays done |
| Another `approval` line | It counts for what isn't approved yet and hasn't gone out. An open question is closed, and whoever the line names now is asked |
| No `approval` line anymore | Whoever may change flows has said yes to that, so what was waiting goes on |
| The flow has another name | With `churchkit flow rename`, everything moves along. If the file was just renamed, it's a new flow, and ChurchKit asks which one is meant |

> **Open:** [What does a change to a flow mean for sermons that are on it?](open-questions.md#flow-changes)

## Doing a step again

"Can you make the title larger?" `churchkit flow again` does one step over, with a note that says what should be different. The version from before goes along with the note, so that the tool changes that one and doesn't begin a new one. If the step has an `approval` line, the new version needs a yes.

- **If the flow is finished,** only that step is done. ChurchKit says what still shows the old version.
- **If the sermon is on two flows** that both have a step with that name, `--flow` says which one.
- **A step that posts** isn't done again while the post is up. To change what's there, there's [`change-post`](tool-list.md#change-post). If the post was refused, the same entry in the outbox goes out again.
- **A step that only code does** can't read a note. If the office writes "The second hymn is wrong", the agent gets those words as a task and corrects what's behind them, here a line of the service. Then the bulletin is made again because of that.

## Steps after one that sends

A link is data like anything else. Say YouTube can't be reached, and the video is in [the outbox](outbox.md). There's no link yet, so:

- **A step that doesn't use the link goes on.** The Facebook post goes out.
- **A step that needs it waits.** If the Facebook post should link to the video, it says so with the setting `links_to: youtube.post-video`, and can't go out without it.
- **A step that could use it goes on without it.** The website shows the sermon without a player. When the video is up, the page gets it.

If a church would rather hold the website until the video is up, it says so:

```yaml as=flow.steps
- name: website
  tool: github-pages.publish-website
  requires: [sermon.posts.youtube.post-video.link]
```

## When it goes out, and where it goes

Two fields on a sermon or a clip say something about this one only. A person sets them. **They're about posts:** the tools `post-video`, `post-audio`, `post-message`, `post-short` and `post-story`. The website has a field of its own, [`public`](website.md#which-sermons-are-on-it).

**`goes_out`** is the day it goes out, and from what time on, like `2026-03-11 12:00`. Everything is done ahead of time, and people are asked ahead of time. Then it's put in the outbox, and waits there for its day. The day isn't part of what they say yes to, so moving it asks nobody again. If it couldn't go out on that day, because the computer was off or the website was down, it isn't sent late by itself. ChurchKit asks for a new day.

**`goes_to`** says where it's posted, if that isn't everywhere the flow says. `[main-channel]` means only there, and `[church-page.post-story]` means only that one kind of post. The other steps that post are skipped. If something for another place is in the outbox already, it's dropped.

> **Open:** [What happens if the day to go out has passed?](open-questions.md#goes-out) · [Can one sermon go to fewer places than its flow says?](open-questions.md#goes-to)

## Other flows

Not every flow is about a sermon.

**A service.** It starts on Thursday for Sunday. A step waits for the ones that look up songs and readings, whether they find something or not:

```yaml as=flow
title: Sunday's bulletin
works_on: service
starts: { at: Thursday 09:00, for: Sunday }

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
    approval: title.office

  - name: print
    tool: office-folder.put-file
    settings:
      what: service.bulletin

  - name: reminder
    tool: churchkit.send-message
    settings:
      to: role.slides
      words: "Hi {name}! You're on {role} this {day}, at {time}. The bulletin is with this message."
      files: [service.bulletin]
```

**Clips.** A sermon's flow has the step `find-clips`, and each clip that it begins goes through a flow of its own. [Clips](clips.md#from-the-sermon-to-the-clip) has one.

**The church as a whole.** Some work isn't about one sermon, like making the website again after the church's look changed:

```yaml as=flow
title: The website in the new look
works_on: church

steps:
  - name: website
    tool: churchkit.make-website
    approval: title.admin

  - name: publish
    tool: github-pages.publish-website
    requires: [church.website]
```

There's one record for the church, and what the steps make is saved with it, like `church.website`. Each start is a new run, with the day in its name, and what was made the last time doesn't count as done. If one is still open, a new start goes on with that one. A second run on the same day ends in `-2`.

> **Open:** [Does the church have a record of its own?](open-questions.md#church-record) · [What should a flow be able to say that it can't yet?](open-questions.md#flow-cant-say)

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

ChurchKit checks them before anything is sent. If a sermon breaks one, that sermon waits and ChurchKit says why. Nothing else is held up. With `breaks: told`, it goes out, and the admin hears about it. A rule never keeps something from being taken down.

A rule can also be about something that should have happened by then, like "a week later, it's on YouTube and in the podcast". That's `within: 7 days`. If none of that can say it, there can be a few lines of code next to the rule.

> **Open:** [What can a church's own rule say?](open-questions.md#own-rules)

## Taking a sermon off a flow

Sometimes a sermon will never be finished: the recording is lost, or nobody wants the clip. `churchkit flow stop` takes it off.

- What was done stays.
- What still waits in the outbox is taken out. Only something that's being sent at that moment can't be stopped.
- Open questions are closed, and everyone who was asked hears that they don't have to answer.
- Something that someone said no to, or hasn't said yes to, [stays held](approvals.md#what-cant-be-sent).

The log says who stopped it.

A sermon can be on two flows, like one for Sunday and one for an archive. The fields are shared, so nothing is made twice.

## Showing a flow, and changing one

`churchkit flow show sunday` prints the table and draws the picture. `churchkit flow show sunday --changed` shows the flow as it is next to the flow as it would be, with every line that's different. `churchkit flow status` with a sermon draws where that one stands: what's done, what's waiting, and for whom. The pictures are PNG files in `work/`, made to be read on a phone. The agent sends the picture. It doesn't describe a flow from memory.

Only an admin can change a flow, [unless the church says otherwise](people.md#who-may-do-what). The agent writes the change into the file. It doesn't count until there's a yes, and until then the flow runs as it was.

**The skill for writing flows asks about approvals.** If a step makes something that people will see, and nobody approves it, the agent asks: "Nobody approves the summary. Should someone?" What the church answers goes into the flow. A flow without the line sends what it made without anyone seeing it. That's the church's choice.

A flow that nobody needs anymore can be put away. ChurchKit moves the file to `flows/put-away/`, and the agent takes it off its schedule. If something is still on it, ChurchKit lists that, and each one is finished or taken off first.

## Outside a flow

People also just ask: "Can you change the description of last week's video?" The agent uses [a tool by itself](tools.md#using-a-tool-by-itself) for that. No flow is needed, and the same approvals count.
