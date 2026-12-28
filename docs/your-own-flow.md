# Your own flow

> "That's close, but it's not how we do it."

A flow is one of your church's jobs, written down step by step. The ones that come with the kit are starting points.
Yours can borrow a piece from each of them, or be something none of them is.

## What to say to your agent

You don't have to know what a flow looks like. Describe the job:

> Here's how we do it now: ... Here's what I wish happened: ... Set that up, and walk me through it before you use it.

Changes work the same way:

> From now on, wait for the passage before you make the sermon graphic.

> Ask me before anything goes on Facebook. The website can go up without asking.

> Skip the podcast. We don't use it anymore.

Then ask, **"Show me a picture of it."** You'll get a drawing you can read on your phone, with every step, who does it, and
where it stops to ask someone. That's the easiest way to see whether it's what you meant.

## It doesn't have to be about sermons

| You want | It's a flow for |
| --- | --- |
| Something done for each sermon | sermons (what a flow is about if it doesn't say) |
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

The file's name is the flow's name. The copy is the church's from then on: the examples
in `flows/examples/` are replaced when the kit is updated, and the files in `flows/` are
never touched.

After every change:

```sh
uv run kit flows          # is it sound, and is every tool in it set up?
uv run kit flows write    # write its page again, with the picture
```

Then look at it: `uv run kit map sunday` makes a picture, readable on a phone. It is the
quickest way to check that the flow says what you meant, and to show it to someone who will
never read the file. The flow's page, `flows/sunday.md`, has a drawing too, on GitHub.

## Changing a flow

### Put a step in

Add a table. Give it an id and name the tool:

```toml
[steps.subtitles]
tool = "make-subtitles"
```

That can be all. Subtitles need a transcript, so the kit puts the step after the one that
gives it. If a later step should wait for this one, add its id to that step's `after`:
`after = ["approve", "video", "subtitles"]`.

### Take a step out

Delete its table, and take its name out of every `after` that lists it. If something
later needed what it gave, `uv run kit flows` says so.

### Say what your church insists on

A tool asks for the least it can work with. A card can be made from a title alone. If
yours should never go out without the passage, say so on the step:

```toml
[steps.slide]
tool = "make-card"
needs = ["passage"]
```

The step then waits until there is one, and `uv run kit next` says who has to give it.

### Say what to ask people for

```toml
ask = ["title", "passage", "speaker"]
```

at the top of the flow. `uv run kit next` begins with the ones that are missing, as a
sentence you can send, and `uv run kit ask --missing SERMON` asks for them.

### Say what comes after what

Where a step needs a piece, the kit works the order out. Write `after` for the rest: a
pause, a step that waits for a yes, a step that sends work out, and a step that should
work from what another one changes. `uv run kit flows` tells you when an order that
matters is not written ([Flows](flows.md#what-a-step-waits-for)).

### Use a different tool for the same job

Two tools can do one task in different ways. Change the name:

```toml
[steps.slide]
tool = "grab-frame"      # was "make-card"
```

`uv run kit tasks` lists each task with the tools that do it, and `uv run kit tool NAME`
says what a tool needs set up. An agent that finds more than one tool for a step weighs
them for the church and gives the church the choice
([Working with an AI agent](ai-agents.md#an-agent-uses-tools-and-builds-the-ones-that-are-missing)).

### Set a tool differently for one step

```toml
[steps.read]
tool = "read-transcript"
with = { whole_service = true, title_when_missing = "write" }
```

`with` changes the tool's settings for this step alone. The church's usual settings stay
in `config/` ([Settings](settings.md)).

### Add a pause for a person

A pause is a step with no tool. Write, in the church's own words, what the person looks
at or decides:

```toml
[steps.approve]
pause = "The pastor reads the summary and looks at the slide, and says they can go out."
after = ["read", "slide"]

[steps.youtube]
tool = "post"
with = { place = "youtube" }
after = ["approve", "video"]
```

Everything that comes after the pause waits until someone runs
`uv run kit pass SERMON approve --by "the pastor"`. Put a pause before anything the
public will see, at least until the church trusts the result. A flow can have several:
one to check where a recording was cut, another before posting.

If the title or the card changes after the yes, the kit asks again. You do not need a
second pause for that.

### Leave a note

```toml
note = "The slide comes after the reading so that it shows the tidied title."
```

It is printed under the step on the flow's page. Use it for the reason behind a step, so
the next person does not undo it.

## Have the kit draft one

For a flow about sermons, say how a sermon begins and what you want to end with, and the kit works backwards: for
each thing wanted it finds a tool that gives it, then what that tool needs, until it
reaches the first step.

```sh
uv run kit plan sunday --from take-in --want summary video subtitles youtube website --approve
```

| Part | What to give |
| --- | --- |
| The name | What to call the flow. It is written to `flows/<name>.toml`. |
| `--from` | How a sermon begins: `take-in`, `import-podcast`, `import-youtube`, `import-archive`, or `existing` for sermons already in the data. |
| `--want` | What to end with. Pieces (`summary`, `picture`, `video`, `subtitles`, `transcript`), places (`youtube`, `spotify`, `facebook`), a tool's name, or `website`. |
| `--use` | Where more than one tool can give a piece, the one to use: `--use grab-frame`. |
| `--approve` | Add a pause for the church before anything is posted or saved. |
| `--print` | Print the draft and write nothing. |

It prints what it chose and why:

```
note: For the picture, make-card was chosen. It could also come from: grab-frame.
To use another, add `--use NAME`. `uv run kit tool NAME` says what each
is best for.
```

What it writes is a first draft. Read its page, move steps, and put the pauses in the
church's own words.

## Will it work?

`uv run kit flows` answers in three parts ([Flows](flows.md), "What the kit checks"):

- **The flow is sound:** every tool exists, and every step has what it needs from the
  steps before it. If a step needs a picture and nothing before it gives one, the
  message names the step and lists the tools that could.
- **Every tool is set up here:** programs installed, the church's settings filled in.
- **What still has to be vouched for:** a trial post the church has seen, a save that
  works from this machine.

Then try it on one sermon before trusting it with a year of them. For a flow that posts,
set the posting tool's `visibility` to `"unlisted"` or `"private"` for the trial.

## When a flow changes under sermons that used it

- **A sermon that has finished stays finished.** A step you add is for sermons from now
  on. To put an older sermon through the new step, join it again:
  `uv run kit join sunday SERMON`. Steps whose result it already has are skipped.
- **A sermon part-way through takes up the flow as it now is.** What it has done stays done.
- **Renaming a step's id** makes the kit forget that sermons part-way through had done
  it. Choose ids once and keep them.

Record the change, and why, in `agent/decisions.md`.

## A sermon can be on more than one flow

`uv run kit join FLOW SERMON` puts a sermon on a flow beside those it is on already, and what one has made the other
need not. A church might take recordings in on one flow each week, and give old sermons what they lack by another.
`uv run kit leave FLOW SERMON` takes it off again
([Flows](flows.md#more-than-one-flow)).

## Begin a sermon before it is preached

Start the flow with `plan`, which needs only a date, and take the recording with
`hand-over`, which waits for one:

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

The card is made when the title is known, and the transcript when the recording is handed
over, in whichever order they come. [Early in the week](early-in-the-week.md) goes
through a whole flow made this way.

## When no tool does what you need

Make it. If the church needs something done that no tool here does, or needs it done its own way (posting through
a particular service, a card made with a particular program), write a tool of the church's own. It is a folder in
`custom/tools/` with a small file that says which task it does, and a step names it with
`custom-` in front. When the job is one the kit has no task for at all (filing the
recording in the church's archive, emailing the preacher the transcript), the church
makes the task too. [Build your own](custom.md) shows how.

## Running it

Starting it is up to the church: an agent that
checks for a recording, a person who runs one command on Sunday afternoon, or a timer.
[Running it on a schedule](on-a-schedule.md) has the ways we know.
