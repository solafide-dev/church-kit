# Flows

A flow is what a church wants done, written down as steps. ChurchKit follows it. It comes with examples to start from, and none of them is ever turned on for you.

## What a flow looks like

```mermaid
flowchart LR
  rec["Recording"]
  tr["Transcribe"]
  pic["Picture"]
  txt["Texts"]
  vid["Video"]
  ok["Approve"]
  yt["YouTube"]
  fb["Facebook"]
  web["Website"]

  rec --> tr
  tr --> txt
  rec --> vid
  pic --> vid
  pic --> ok
  txt --> ok
  vid --> yt
  ok --> yt
  ok --> fb
  yt --> web
```

The same flow as a file, `flows/sunday.toml`:

```toml
title = "Sunday's sermon"
works_on = "sermon"
ask = ["title", "passage"]

[steps.recording]
tool = "take-in"

[steps.transcribe]
tool = "transcribe"
after = ["recording"]

[steps.picture]
tool = "make-card"

[steps.texts]
tool = "write-posts"
after = ["transcribe"]
with = { places = ["youtube", "facebook"] }

[steps.video]
tool = "make-video"
after = ["recording", "picture"]

[steps.approve]
tool = "approve"
after = ["picture", "texts"]

[steps.youtube]
tool = "post"
after = ["video", "approve"]
with = { place = "youtube" }

[steps.facebook]
tool = "post"
after = ["approve"]
with = { place = "facebook" }

[steps.website]
tool = "publish"
after = ["youtube"]
```

`after` is an arrow in the drawing. Steps with no arrow between them can happen at the same time, in any order.

## What a step says

| Field | What it's for |
| --- | --- |
| `tool` | The tool that does it. Always needed |
| `after` | The steps that have to be done first |
| `with` | Settings for this step only, like which place to post to |
| `needs` | Pieces this church wants to have first, even though the tool could go without them |
| `who` | For an approval: people who are asked in addition to the ones the church always asks |

A flow has a `title` and says what it `works_on`. `ask` lists what only a person can give, like the title. If it's missing, the flow starts anyway, asks for it, and goes on with everything that doesn't need it. Most flows work on one sermon, service or song. A flow can also work on
the church as a whole, like a reminder every Friday.

The same tool can be used in several steps with different settings. That's how one sermon goes to three places.

## Checked before it runs

ChurchKit reads the whole flow before it does anything. It won't start if:

- a step names a tool, a setting or another step that doesn't exist,
- the arrows go around in a circle,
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
  failed["failed"]

  notyet -->|everything before it is done| ready
  ready -->|someone starts it| working
  working --> done
  working -->|a person has to answer| waiting
  waiting -->|the answer is in| working
  working -->|it can't be sent yet| outbox
  outbox -->|it's sent| done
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
| `failed` | It can't be done the way things are, and the admin knows why |

A failed or waiting step only holds up the steps after it. **Nothing that comes after an approval starts before the approval is done**, no matter who gave the missing pieces or in what order.

**A step that's in [the outbox](the-outbox.md) doesn't hold up the ones after it.** If YouTube is down, the website is still updated, without the video. When the video is up and has a link, the steps that use the link are done again, and the page gets
its player. Only a step that can't do anything without the link waits for it.

A flow is **finished** when every step is done or in the outbox. It says what's still going out.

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
