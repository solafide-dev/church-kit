# Flows

A flow is what a church wants done, written down as steps. ChurchKit follows it. It comes with examples to start from, and none of them is ever turned on for you.

## What a flow looks like

```mermaid
flowchart LR
  recording["Recording"]
  transcript["Transcript"]
  picture["Picture"]
  video["Video"]
  youtube_text["YouTube text"]
  facebook_text["Facebook text"]
  approval["Approval"]
  youtube["YouTube"]
  facebook["Facebook"]
  website["Website"]

  recording --> transcript
  recording --> video
  picture --> video
  transcript --> youtube_text
  transcript --> facebook_text
  picture --> approval
  youtube_text --> approval
  facebook_text --> approval
  video --> youtube
  approval --> youtube
  approval --> facebook
  youtube --> website
```

The same flow as a file, `flows/sunday.yaml`. It has three parts: what the flow is, the list of steps, and the map that connects them.

```yaml
title: Sunday's sermon
about: From the recording to YouTube, Facebook and the website
works_on: sermon
starts: Sunday 15:00
ask: [title, passage]

steps:
  - name: recording
    tool: take-in

  - name: transcript
    tool: transcribe

  - name: picture
    tool: make-card

  - name: video
    tool: make-video

  - name: youtube-text
    tool: write-post
    settings:
      place: youtube

  - name: facebook-text
    tool: write-post
    settings:
      place: facebook

  - name: approval
    tool: approve

  - name: youtube
    tool: post
    settings:
      place: youtube

  - name: facebook
    tool: post
    settings:
      place: facebook

  - name: website
    tool: publish

map:
  - title, passage -> picture
  - recording -> transcript
  - recording, picture -> video
  - transcript -> youtube-text, facebook-text
  - picture, youtube-text, facebook-text -> approval
  - video, approval -> youtube
  - approval -> facebook
  - youtube -> website
```

### What the flow is

| Field | What it's for |
| --- | --- |
| `title`, `about` | What people see |
| `works_on` | What goes through it: a sermon, a service, a clip, a song, or the church as a whole |
| `starts` | When it starts by itself, such as `Sunday 15:00`. The agent puts that on its schedule. Leave it out if someone always asks for it |
| `ask` | What only a person can give, like the title. If it's missing, the flow starts anyway, asks for it, and goes on with everything that doesn't need it |

### The steps

A step is three things and nothing else. The order of the list doesn't matter.

| Field | What it's for |
| --- | --- |
| `name` | What you call this step. You make it up, and each name is used once |
| `tool` | The tool that does it. It has to be one that ChurchKit or the church has |
| `settings` | The settings for that tool, for this step only. Each tool says which ones it takes |

If you want something done twice, write two steps. Posting to two places is two steps with the same tool and a different `place`.

Approvals, questions and waiting are tools too, so they're steps like any other:

```yaml
  - name: approval
    tool: approve
    settings:
      also_ask: guest preacher

  - name: sermon-is-up
    tool: wait-for
    settings:
      until: the sermon can be watched on YouTube
```

### The map

Each line has an arrow. Everything on the left has to be done before anything on the right can start. The map is the only place that says anything about order.

| Line | What it means |
| --- | --- |
| `recording -> transcript` | The transcript starts when the recording is there |
| `transcript -> youtube-text, facebook-text` | Both texts can start when the transcript is done |
| `picture, youtube-text, facebook-text -> approval` | The approval waits for all three |
| `title, passage -> picture` | The picture waits until someone has given the title and the passage. They're in `ask` |
| `youtube.link -> website` | The website waits for the link that the step `youtube` makes, and not only for the step ([more below](#steps-after-one-that-sends)) |

If a step is on the right in more than one line, it waits for all of them. A step that's never on the right, like `recording`, can start right away. Steps that don't depend on each other can happen at the same time.

The map says when a step can start. It doesn't say what a step works with. The tool does that: the Facebook post uses the picture and the words for Facebook, and finds them with the sermon.

ChurchKit draws the picture from the map. `churchkit flow map sunday` shows it, so nobody has to read the file to see what it does.

## Checked before it runs

ChurchKit reads the whole flow before it does anything. It won't start if:

- a step uses a tool or a setting that doesn't exist, or two steps have the same name,
- the map has a name that isn't in the list of steps or in `ask`, or a step isn't on the map,
- the map goes around in a circle,
- a step uses something that another step makes, and the map doesn't put that one first,
- a tool needs something that no earlier step gives, that isn't in `ask`, and that the sermon doesn't have.

It says which line is wrong. A mistake in one flow never stops another one.

Then it tests the connections the flow will use. A broken one doesn't stop the flow, only the steps that need it ([When something breaks](when-something-breaks.md)).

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

  notyet -->|everything before it is done| ready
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
| `not yet` | A step before it isn't done |
| `ready` | It can start now |
| `working` | A worker, a helper or the agent has it |
| `waiting` | It's waiting for a person, a date, or a connection it can't work without |
| `in the outbox` | What it sends is ready, and it goes out as soon as it can |
| `done` | The result was checked and saved. A step is also done if the sermon already had what it makes |
| `skipped` | It won't be done, because something it needs was dropped. It counts as finished |
| `failed` | It can't be done the way things are, and the admin knows why |

A failed or waiting step only holds up the steps after it. A step in the outbox has [a rule of its own](#steps-after-one-that-sends). **Nothing that comes after an approval starts before the approval is done**, no matter who gave the missing pieces or in what order.

A flow is **finished** when every step is done. Until then, it says what it's waiting for. A flow that's waiting doesn't hold anything up: it isn't running, and next Sunday's starts as usual.

## Steps after one that sends

Most of the time, a step that posts to YouTube is done in a few minutes, and the next step starts with the link.

If YouTube can't be reached, the video goes to [the outbox](the-outbox.md), and there's no link yet. Then ChurchKit asks two questions about each step that comes after it:

```mermaid
flowchart TD
  box["The video is in the outbox"]
  uses{"Does the next step<br>use the link?"}
  again{"Can it be done over<br>when the link comes?"}
  now["Start it now"]
  twice["Start it now without the link,<br>and do it over when<br>the link comes"]
  wait["Wait for the link"]

  box --> uses
  uses -->|no| now
  uses -->|yes| again
  again -->|yes| twice
  again -->|no| wait
```

Here's what that means for three steps after "Post to YouTube":

| The next step | Uses the link? | Can it be done over? | What happens |
| --- | --- | --- | --- |
| Tell the office that the sermon is ready | No | | It's sent now |
| Update the website | Yes, for the player | Yes. A page can be replaced | The page goes up now without a player, and is updated when the link comes |
| Post to Facebook, "Watch it on YouTube: ..." | Yes, in the words | No. A post only goes out once | It waits for the link |

ChurchKit doesn't have to guess. The tool contract says what a tool uses, and `there_already` says whether what it sends can be replaced. A step that only makes something, like a picture, can always be done over. A
post uses the link if its words have a spot for it.

**To make a step wait anyway,** the church says so in the map. This line holds the website until the video is up:

```yaml
  - youtube.link -> website
```

**How it goes on:** when the outbox has sent the video, "Post to YouTube" is done, and the link is there. That's the same as any other step finishing. The Facebook post is ready now, and the website is out of date, so both are started. Then the
flow is finished.

**If the video never goes out:**

| What happened to it | What happens to a step that's waiting for the link |
| --- | --- |
| It failed, and someone has to fix it | It keeps waiting |
| It was dropped, because it was too late or someone took it out | It's skipped, and the admin is told |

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
is. A piece that a person wrote or corrected is never replaced. If it may no longer fit, ChurchKit asks.

**The flow changes.** Sermons that are already on it follow the new version from then on. Steps that are done stay done, unless their tool or their settings changed. A new approval holds everything
after it that hasn't started.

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
