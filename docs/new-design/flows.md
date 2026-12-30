# Flows

A flow is what a church wants done, written down as steps. ChurchKit follows it. It comes with examples to start from, and none of them is ever turned on for you.

## What a flow looks like

A flow is a list of steps. This one is in `flows/sunday.yaml`:

```yaml
title: Sunday's sermon
about: From the recording to YouTube, Facebook and the website
works_on: sermon
starts: Sunday 15:00
ask: [title, passage]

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

  - name: posts
    tool: churchkit.write-posts
    settings:
      for: [youtube, facebook]

  - name: picture
    tool: churchkit.make-card
    requires:
      data: [passage]

  - name: video
    tool: churchkit.make-video
    requires:
      steps: [level]

  - name: approval
    tool: churchkit.approve

  - name: youtube
    tool: youtube.post-video
    settings:
      playlist: Sermons
    requires:
      data: [subtitles]

  - name: facebook
    tool: facebook.post-message

  - name: website
    tool: github-pages.publish-website
    requires:
      data: [summary]
```

A step says what gets done, and with what settings. **It doesn't say what comes before it,** because that isn't what decides when it runs.

## When a step runs

**A step runs when the data it needs is there.** It doesn't matter who made that data. If a tool wrote the transcript, or a person typed in the title, it's there either way.

Tools don't pass anything to each other. They all work on the same sermon: one tool saves the transcript with it, and the next one finds it there. [Records and the log](records-and-the-log.md) says where each thing is kept.

What a step waits for comes from two places:

1. **The tool** says what it can't work without. `post-video` always needs a video and a title.
2. **The church** can add to that with `requires`.

Here's the flow from above, with both. `churchkit flow show sunday` prints this for any flow, so nobody has to know the tools by heart:

| Step | The tool needs | This church also requires | It makes |
| --- | --- | --- | --- |
| `recording` | | | The recording |
| `level` | The recording | | The recording, evened out |
| `transcript` | The recording | | The transcript |
| `subtitles` | The transcript | | Subtitles |
| `summary` | The transcript | | A summary |
| `posts` | The transcript | | The words for each post |
| `picture` | The title | The passage | The picture |
| `video` | The recording, the picture | The step `level` | The video |
| `approval` | Everything that will go out | | Approvals |
| `youtube` | The video, the title, its words, **approved** | Subtitles | The link |
| `facebook` | Its words and the picture, **approved** | | The link |
| `website` | The sermon's title, **approved** | A summary | The page |

ChurchKit draws the picture from the same information:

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
  ok["approval"]
  yt["youtube"]
  fb["facebook"]
  web["website"]

  rec --> lev & tr
  tr --> sub & sum & posts
  lev --> vid
  pic --> vid
  pic & posts & sum --> ok
  vid & ok & sub --> yt
  ok --> fb & web
```

The arrows are the result. Nobody wrote them.

### What a church requires

There are two kinds, and a step can have both:

```yaml
requires:
  data: [subtitles, summary]
  steps: [level]
```

**`data`** is for something the tool can go without, but this church doesn't want it to. A video can go up on YouTube with only a title. If a church wants subtitles on every video, it says so here. Without that line, the video may go out before the subtitles are done.

**`steps`** is for when the data is already there, but something still has to happen to it. A recording is there as soon as it's uploaded, so the video could be made right away. This church wants the volume evened out first.

A church can add to what a tool needs. It can't take anything away: no setting makes a video post work without a video.

## The parts of the file

| Field | What it's for |
| --- | --- |
| `title`, `about` | What people see |
| `works_on` | What goes through it: a sermon, a service, a clip, a song, or the church as a whole |
| `starts` | When it starts by itself, such as `Sunday 15:00`. The agent puts that on its schedule. Leave it out if someone always asks for it |
| `ask` | What only a person can give, like the title. If it's missing, the flow starts anyway, asks for it, and goes on with everything that doesn't need it |
| `steps` | The steps. Their order in the list doesn't matter |

And each step:

| Field | What it's for |
| --- | --- |
| `name` | What you call this step. You make it up, and each name is used once |
| `tool` | Who does it, and what: `whisper.transcribe` ([Tools](tools.md)) |
| `settings` | The settings for that tool, for this step only |
| `requires` | What this church wants to wait for, in addition to what the tool needs |

## Checked before it runs

ChurchKit reads the whole flow before it does anything. It won't start if:

- a step uses a provider that isn't set up, or a tool or a setting that it doesn't have,
- two steps have the same name,
- a step needs something that no step makes, that isn't in `ask`, and that the sermon doesn't have,
- two steps wait for each other.

It says which line is wrong. A mistake in one flow never stops another one.

It also points out what may be a surprise, like "This flow makes subtitles, but `youtube` doesn't require them. The video may go out without them."

Then it checks the providers that the flow uses. A broken one doesn't stop the flow, only the steps that need it ([When something breaks](when-something-breaks.md)).

## Where a step can be

```mermaid
flowchart TD
  notyet["not yet"]
  ready["ready"]
  working["working"]
  waiting["waiting"]
  outbox["in the outbox"]
  done(["done"])
  skipped(["skipped"])
  failed["failed"]

  notyet -->|everything it needs is there| ready
  ready -->|someone starts it| working
  working --> done
  working -->|a person has to answer| waiting
  waiting -->|the answer is in| working
  working -->|it can't be sent yet| outbox
  outbox -->|it's sent| done
  outbox -->|it's dropped| skipped
  working -->|it can't be done| failed
  failed -->|it's fixed| ready
```

| State | What it means |
| --- | --- |
| `not yet` | Something it needs isn't there yet |
| `ready` | It can start now |
| `working` | A worker, a helper or the agent has it |
| `waiting` | It's waiting for a person, a date, or a provider that isn't working |
| `in the outbox` | What it sends is ready, and it goes out as soon as it can |
| `done` | The result was checked and saved. A step is also done if the sermon already had what it makes |
| `skipped` | It won't be done, because something it needs was dropped. It counts as finished |
| `failed` | It can't be done the way things are, and the admin knows why |

A step that has failed or is waiting only holds up the steps that need what it makes.

**Nothing goes out before it's approved.** That isn't something a flow has to arrange. Every step that sends something needs its data to be there *and approved*, even in a flow with no approval step ([Approvals and asking](approvals-and-asking.md)).

A flow is **finished** when every step is done. Until then, it says what it's waiting for. A flow that's waiting doesn't hold anything up: it isn't running, and next Sunday's starts as usual.

## Steps after one that sends

A link is data like anything else. Say YouTube can't be reached, and the video is in [the outbox](the-outbox.md). There's no link yet, so:

- **A step that doesn't use the link goes on.** The Facebook post goes out.
- **A step that needs it waits.** If the words for Facebook say "Watch it on YouTube" and have a spot for the link, that post can't go out without it.
- **A step that could use it, but doesn't need it, goes on without it.** The website shows the sermon without a player. When the link comes, the page is out of date, and it's made again.

If a church would rather hold the website until the video is up, it says so:

```yaml
  - name: website
    tool: github-pages.publish-website
    requires:
      data: [youtube.link]
```

When the outbox has sent the video, the link is there, and whatever was waiting for it runs.

If the video was dropped, because it was too late or someone took it out, there will never be a link. A step that needs it is skipped, and the admin is told.

## Starting one

| What starts it | Example |
| --- | --- |
| A person asks the agent | "Here's Sunday's recording" |
| The agent's schedule | Every Sunday at three |

The agent runs `churchkit flow start sunday`. From then on, it does what each command tells it, until the command says that the flow is finished or is waiting for someone.

When a person tells the agent something the flow needs, like the title, the agent saves it with `churchkit set` and says who gave it. The flow goes on from there.

Several can be running at once: last Sunday's sermon waiting for a yes, and this Sunday's just begun. They don't get in each other's way. The same flow can't be started twice for the same
sermon while it's still running.

## When something changes partway

**A piece changes.** Someone corrects the passage after the picture and the texts are made. Everything that was made from the passage is out of date, so those steps are done again. Nothing else
is. Something that can only go out once, like a post, isn't sent again. ChurchKit says that it's out of date. A piece that a person wrote or corrected is never replaced. If it may no longer fit, ChurchKit asks.

**The flow changes.** Sermons that are already on it follow the new version from then on. Steps that are done stay done, unless their tool or their settings changed.

**Someone gives a piece that a step would have made.** That step is done. The person's version is used.

## A church's own rules

A church can add rules, like "every sermon needs a passage before it goes out." If a sermon breaks one, only that sermon waits, and ChurchKit says why. Everything else goes on.

The same is true for the website: a sermon shows up when the step that publishes it is done, and not before.

## Asking for something outside a flow

People also just ask: "Can you change the description on last week's video?" The agent uses a tool by itself for that. No flow is needed.

The rules don't change. The tool still can't send anything that has a piece without a yes. It says whose yes is missing, and it doesn't send a message to anyone.

If someone asks "Why isn't the sermon posted yet?", the agent looks and answers. A question isn't a request to post it.

## Who can change a flow

An admin, unless the church says otherwise. A change doesn't count until they've said yes, and until then the flow runs as it was.
