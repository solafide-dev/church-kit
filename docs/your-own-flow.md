# Your own flow

> "That's close, but it's not how we do it."

A flow is one of your church's jobs, written down step by step. The ones that come with the kit are starting points.
Yours can borrow a piece from each of them, or be completely different.

## What to say to your agent

You don't have to know what a flow looks like. Describe the job:

> Here's how we do it now: ... Here's what I wish happened: ... Set that up, and walk me through it before you use it.

Changes work the same way:

> From now on, wait for the passage before you make the sermon graphic.

> Ask me before anything goes on Facebook. The website can go up without asking.

> Skip the podcast. We don't use it anymore.

Then ask, **"Show me before and after."** You'll get a picture you can read on your phone, with every step, who does it, and
where it stops to ask someone. You see what goes away and what's new before you say yes. That's the easiest way to see whether it's what you meant.

## It doesn't have to be about sermons

| You want | It's a flow for |
| --- | --- |
| Something done for each sermon | sermons (the default) |
| The bulletin and the slides for each service | orders of service: `on = "service"` |
| Something done with your songs, or with clips | `on = "song"`, `on = "clip"` |
| The same steps for each retreat, wedding or event | [something your church keeps track of](data-types.md): `on = "custom-..."` |
| A reminder, a report, a volunteer schedule: a job that comes around, about nothing in particular | [the church as a whole](flows.md#a-flow-that-runs-for-the-church-as-a-whole): `on = "church"` |

---

The rest of this page is for your agent, or for you at a command line: how to change a flow, how to have the kit draft one, and how
to tell whether it will work. [Flows](flows.md) is the reference for the file itself, and [the tools](tools.md) lists
everything a step can name.

## Start from the nearest example

```sh
cp flows/examples/sunday.toml flows/sunday.toml
```

The file's name is the flow's name. Your copy belongs to you. Updates replace the examples
in `flows/examples/`, but they never change the files in `flows/`.

After every change:

```sh
uv run kit flows          # does it make sense, and is every tool set up?
uv run kit flows write    # update its page and its picture
```

Then look at it. `uv run kit map sunday` makes a picture you can read on your phone. It's the
quickest way to see whether the flow does what you meant, and to show it to someone. The flow's page on GitHub, `flows/sunday.md`, has a drawing too.

## Changing a flow

Show the church a change before you make it: change a copy, and run `uv run kit map FLOW --to COPY.toml`
([Show a change before it's made](looking-after-flows.md#show-a-change-before-its-made)).

### Add a step

Add a table with a name, and choose the tool:

```toml
[steps.subtitles]
tool = "make-subtitles"
```

That may be all you need. Captions need a transcript, so ChurchKit puts this step after the one that
makes the transcript. If a later step should wait for this one, add it to that step's `after`:
`after = ["approve", "video", "subtitles"]`.

### Remove a step

Delete its table, and take its name out of every `after`. If a later step
needed it, `uv run kit flows` tells you.

### Require something extra

A tool only waits for the least it needs. For example, it can make a card with just a title. If
you never want one without the passage, say so on the step:

```toml
[steps.slide]
tool = "make-card"
needs = ["passage"]
```

The step then waits for the passage, and `uv run kit next` tells you who has to provide it.

### Choose what to ask people for

Put this at the top of the flow:

```toml
ask = ["title", "passage", "speaker"]
```

`uv run kit next` starts with whatever's missing, as a
message you can send. `uv run kit ask --missing SERMON` asks for it.

### Set the order

ChurchKit works out most of the order from what each step needs. Use `after` when it can't: for a
pause, for steps that wait for approval, for steps that post or send something, and for a step that should
use what another one changed. If the order matters and you haven't said it, `uv run kit flows` tells
you ([Flows](flows.md#what-a-step-waits-for)).

### Use a different tool for the same job

Sometimes two tools can do the same job. Change the name:

```toml
[steps.slide]
tool = "grab-frame"      # was "make-card"
```

`uv run kit tasks` lists each job and the tools that can do it, and `uv run kit tool NAME`
tells you what a tool needs. If there's more than one choice, your agent explains them and lets you
pick
([Working with an AI agent](ai-agents.md#an-agent-uses-tools-and-builds-the-ones-that-are-missing)).

### Change a setting for one step

```toml
[steps.read]
tool = "read-transcript"
with = { whole_service = true, title_when_missing = "write" }
```

`with` only changes the tool's settings for this step. Your usual settings stay
in `config/` ([Settings](settings.md)).

### Stop for approval

A pause is a step with no tool. Write it as a question to the person who gets it.
Anything meant for the agent goes in `note`, which is never sent:

```toml
[steps.approve]
pause = "Can this sermon go out with this summary and this card? If something isn't right, what should be different?"
after = ["read", "slide"]
note = "For the agent: ask the pastor."

[steps.youtube]
tool = "post"
with = { place = "youtube" }
after = ["approve", "video"]
```

Everything after the pause waits until someone runs
`uv run kit pass SERMON approve --by "the pastor"`. Put a pause before anything the
public will see, at least until you trust the results. A flow can have more than one, like
one to check where the recording was cut and another before posting.

If the title or the card changes after someone approves it, ChurchKit asks again. You don't need a
second pause for that.

### Leave a note

```toml
note = "The card comes after the summary, so it shows the cleaned-up title."
```

The note shows up under the step on the flow's page. Use it to explain why you did something, so
the next person doesn't undo it.

## Have the kit draft one

For sermons, tell ChurchKit how a sermon starts and what you want at the end. It works backward and picks a tool for each thing you
need:

```sh
uv run kit plan sunday --from take-in --want summary video subtitles youtube website --approve
```

| Part | What to give |
| --- | --- |
| The name | What to call the flow. It's saved as `flows/<name>.toml`. |
| `--from` | How a sermon starts: `take-in`, `import-podcast`, `import-youtube`, `import-archive`, or `existing` for sermons that are already in ChurchKit. |
| `--want` | What you want at the end: pieces (`summary`, `picture`, `video`, `subtitles`, `transcript`), places (`youtube`, `spotify`, `facebook`), a tool's name, or `website`. |
| `--use` | Which tool to use when there's more than one: `--use grab-frame`. |
| `--approve` | Add a pause before anything is posted or saved. |
| `--print` | Show the draft without saving it. |

It tells you what it chose and why:

```
note: For the picture, make-card was chosen. It could also come from: grab-frame.
To use another, add `--use NAME`. `uv run kit tool NAME` says what each
is best for.
```

This is only a first draft. Read its page, move steps around, and write the pauses in your
own words.

## Will it work?

`uv run kit flows` checks three things ([Flows](flows.md), "What the kit checks"):

- **The flow makes sense.** Every tool exists, and every step gets what it needs from the
  steps before it. If something's missing, the
  message names the step and lists the tools that could help.
- **Every tool is set up on this computer.** The programs are installed, and your settings are filled in.
- **What you still have to confirm,** like a test post, or whether saving
  works from this computer.

Then try it on one sermon before you use it for a year of them. If it posts to YouTube, set `visibility` to `"unlisted"` or `"private"` in `config/youtube.toml` for the test. Facebook's
`token` way always posts publicly, so read [Posting your sermons](publishing.md#the-trial-post) first.

## When a flow changes under sermons that used it

- **Finished sermons stay finished.** A new step only applies to sermons from now
  on. To run an older sermon through it, add the sermon to the flow again:
  `uv run kit join sunday SERMON`. It skips anything the sermon already has.
- **Sermons in progress use the new version.** What's already done stays done.
- **Don't rename steps.** If you do, ChurchKit forgets that sermons in progress already did
  them.
- **If you take a step out,** `uv run kit check` tells you which sermons still have a note of it.
  `uv run kit flows tidy FLOW` moves those notes to their history.

Write down what you changed, and why, in `agent/decisions.md`.

## A sermon can be on more than one flow

`uv run kit join FLOW SERMON` adds a sermon to another flow. If one flow has already made something, the other one
doesn't make it again. For example, one flow can handle this week's recording while another adds missing summaries to older sermons.
`uv run kit leave FLOW SERMON` takes it off again
([Flows](flows.md#more-than-one-flow)).

## Begin a sermon before it is preached

Start the flow with `plan`, which only needs a date. Add the recording later with
`hand-over`:

```toml
[steps.plan]
tool = "plan"

[steps.slide]
tool = "make-card"

[steps.recording]
tool = "hand-over"

[steps.transcribe]
tool = "transcribe"
```

ChurchKit makes the card when it has the title, and the transcript when it has the recording, whichever comes
first. [Early in the week](early-in-the-week.md) explains
a whole flow like this.

## When no tool does what you need

Build one, or have your agent build it. A tool is a folder in
`custom/tools/` with a small file that says what job it does. In your flow, add
`custom-` to its name. If ChurchKit doesn't have that kind of job at all, like
filing the recording in your church's archive or emailing the preacher the transcript, you can add
the job too. [Build your own](custom.md) shows how.

## Running it

Something has to start the flow: your agent when it sees a new
recording, a person who runs one command on Sunday afternoon, or a timer.
[Running it on a schedule](on-a-schedule.md) covers each one.
