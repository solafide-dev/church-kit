# Flows

A flow is a church's job, written down: every step, the tool that does it, and what it
needs before it can be done. It is one file, `flows/<name>.toml`. An agent or a person
reads it to know what to do. The kit reads it to check it, to run the steps that are
programs, to say what is next and what to ask for, and to draw it.

A step is done as soon as what it needs is there, whether that is on Tuesday or on Sunday
night.

A church can have several flows: one for each week's sermon, another for old recordings, another
for the bulletin. One sermon can be on more than one of them at a time
([below](#more-than-one-flow)).

For changing a flow or drafting a new one, read [Your own flow](your-own-flow.md) first.
This page is the reference.

![A flow drawn from the top down: the sermon is planned; the card and the recording come next, side by side; and so on down to the posts and the website](pictures/flow.png)

## The file

```toml
title = "Sunday"
about = "A sermon begins at its date. Each job is done as soon as what it needs is there."
starts = "As soon as a Sunday is known, run `uv run kit start sunday --date 2027-01-03`."
ask = ["title", "passage", "speaker"]

[steps.plan]
tool = "plan"

[steps.slide]
tool = "make-card"
needs = ["passage"]

[steps.recording]
tool = "hand-over"

[steps.level]
tool = "level-audio"

[steps.video]
tool = "make-video"
after = ["level"]

[steps.approve]
pause = "The pastor watches the video, and says it can go out."
after = ["video"]

[steps.publish]
tool = "save"
after = ["approve"]
```

The file's name is the flow's name: lower-case words joined by hyphens, such as
`sunday.toml` or `old-recordings.toml`.

### At the top

| Key | What it is |
| --- | --- |
| `title` | Required. The flow's name in words. |
| `about` | What the flow is for, in a sentence or two. |
| `starts` | What starts it, and the command to run. This is a note for people and agents; the kit does not act on it. |
| `ask` | What a person is asked for, early: `["title", "speaker"]`. `uv run kit next` begins with whichever of them are missing. |
| `[missing]` | Whom to ask for what is missing, in a church that has written its people down ([People](people.md#what-is-missing)). A table: it stands below the other keys and above the first step. |
| `on` | What the flow works on. `"sermon"` when left out. Another [type of data](data-types.md), such as `"service"`. Or `"church"`: the flow runs for the church as a whole ([below](#a-flow-that-runs-for-the-church-as-a-whole)). |
| `ahead` | For a flow of clips: `true` lets them go out before their sermon has its own yes ([Not before its sermon](clips.md#not-before-its-sermon)). |
| `expects` | For a flow that sermons join part-way: the pieces a sermon already has when it joins, such as `["title", "date", "media"]`. |

### Each step

A step is a table named `[steps.<id>]`. The id is yours to choose: lower-case words joined
by hyphens. It is what you type in `uv run kit do SERMON <id>`.

| Key | What it is |
| --- | --- |
| `tool` | The tool that does the step, by name. `uv run kit tools` lists them. |
| `pause` | Instead of a tool: a sentence saying what a person looks at or decides. Everything after the step waits until someone runs `uv run kit pass`. |
| `who`, `yes`, `in_turn`, `no_answer` | Of a pause: whom it asks, how many must say yes, and what comes when nobody answers ([People](people.md#whom-a-step-asks)). `who = "agent"`: [the agent checks it itself](people.md#what-the-agent-checks-itself), after somebody has said yes. |
| `needs` | Pieces this church insists on, on top of what the tool's task needs: `needs = ["passage"]`. The step waits until they are there. |
| `after` | The steps this one waits for, by id. It can often be left out ([below](#what-a-step-waits-for)). |
| `with` | Settings for the tool, for this step alone: `with = { places = ["youtube"] }`. See [Settings](settings.md). |
| `what`, `to` | For the tool `send`: what is sent, and to which provider. `what = "bulletin"`, `to = "folder"`. |
| `gives` | Only some of what the tool's task can give: `gives = ["sermon_bounds"]`. Leave it out to ask for everything. |
| `only_when_named` | For a step that posts to a place: `true` has it done only for a sermon or a clip whose `goes_to` names that place ([Where it goes](clips.md#where-it-goes)). The rest are settled without it. |
| `note` | Anything a reader should know about this step. It is printed on the flow's page. At a pause it is where words for the agent belong: the agent is shown it there, and it is never sent to whoever is asked ([People](people.md#asking-and-what-came-back)). |

A step has either `tool` or `pause`, never both.

## What a step waits for

A step waits for two things: the **pieces** it needs, and the **steps** it comes after.

**The pieces.** Each tool does a task, and the task says what it cannot be done without
([Pieces and tasks](tasks.md)). A card needs a title. A video needs a recording and a
picture. `needs` adds what the church insists on: with `needs = ["passage"]`, a card is
not made for a sermon with no passage yet.

**The steps.** Most of the time the pieces say it all, and `after` can be left out. When a
step needs a piece and nothing it already comes after gives it, the kit puts it after the
step that does. In the flow above, `level` needs a recording, so it comes after
`recording`; nobody had to write it. The flow's page and its picture show what the kit
worked out.

Write `after` where the pieces cannot say it:

- **A pause, and everything that waits for it.** What a person looks at, and what goes out
  once they say yes, are the church's to decide. `after` on a pause is required.
- **A step that sends work out,** such as the one that publishes. It needs nothing the
  other steps give, so without `after` it would be done first. `uv run kit flows` says so
  when a flow with a pause has a step that posts without waiting for it.
- **A step that changes a piece another step works from.** Leveling changes the
  recording, and the video is made from the recording. Either order is possible, so the
  kit does not choose: it warns, and you write which comes first.

An `after` that is written always holds.

Steps that do not wait for each other may be done side by side
([below](#two-at-once)).

## The flow's page, and its picture

```sh
uv run kit flows write
```

writes `flows/<name>.md` for each flow: a drawing of it, and each step in words, with
what the step needs, what it gives and how it is set. It also writes `flows/README.md`,
the list of the church's flows. GitHub draws it when you open the page there. Run it
after any change to a flow, and never edit the pages by hand. `uv run kit check` warns
when a page no longer matches its flow. On the page, blue steps are done by code, yellow
steps by the agent, and green steps wait for a person.

```sh
uv run kit map sunday      # the flow
uv run kit map latest      # where one sermon stands in it
```

makes a picture to look at on a phone or send to someone. A sermon's picture says in each
box whether the step is done, can be done now, comes later, or is waiting for a person,
and for what.

![The same flow for one sermon. Plan is done. The card is waiting for a person to give the passage, and the recording step for the recording. The rest come later](pictures/sermon.png)

## What the kit checks

`uv run kit flows` lists each flow with one of three words.

- **has problems:** the flow cannot be the job it says it is. The line under it says
  why. For example, a step's tool needs a piece that no step gives:

  ```
  step 'video': make-video needs the picture (picture), and no step before it gives
  that. Tools that give it: grab-frame, import-podcast, import-youtube, make-card.
  Or list it in 'ask' if a person gives it, or in 'expects' if a sermon
  already has it when it joins.
  ```

  Other problems: a tool that does not exist, a step that comes after one that is not in
  the flow, steps that go round in a loop, a setting in `with` that the tool does not
  have.
- **needs set-up:** the flow is sound, and a tool in it is not ready on this machine: a
  program is not installed, or a setting only the church can give is empty. Each line
  says what is needed and how to do it.
- **ready.**

A line that begins "look at this" is about a flow that is sound and may still not be what
you mean: two steps whose order matters and is not written, or something sent out before
the pause.

`uv run kit check` runs the same checks with everything else.

## How a sermon moves through a flow

The kit notes, in `data/progress/sermon/<id>.json`, which flows a sermon is on and each step that has
been done, with when and by what. It is saved with the rest, so another machine or another agent can go
on. From that the kit works out where every step stands:

| State | What it means |
| --- | --- |
| done | The step was done for this sermon. |
| skipped | The sermon already has what the step is for, so there is nothing to do. |
| ready | Everything it comes after is done, and it has what it needs. `next` shows the command. |
| later | It is waiting for an earlier step, or its tool said "not yet" and will be tried again. |
| blocked | It cannot run: a piece it needs is missing, or its tool is not set up. The line says which. |

Nothing has to be switched on when something arrives. A step that was blocked for want of
a title is ready as soon as there is one.

### What to ask for

`uv run kit next` begins, for each sermon, with what a person still has to give:

```
2027-01-03-saved-by-grace  (flow: sunday)
  ask     For the sermon "Saved by Grace" on Sunday 3 January, please send the passage and the recording.
            passage: slide waits for it. uv run kit set 2027-01-03-saved-by-grace passage "..."
            recording: level, video wait for it. uv run kit do 2027-01-03-saved-by-grace recording --file PATH
  ready   recording: Hand over the recording (a person)
            uv run kit do 2027-01-03-saved-by-grace recording
  blocked slide: Make the sermon's card: needs the passage, which the sermon does not have
```

The first line can be sent to the person as it is. Under it is what waits for each thing,
and the command that puts the answer in. The list holds the pieces in `ask` that are
missing, and any piece a step needs that no step still to do can give. Where a later step
could fill a piece in, the line says so.

```sh
uv run kit ask --missing latest
```

asks for the same things in the way the church chose to be asked.

### Skipping

A step is skipped when the sermon already has what the step gives. A sermon that arrives
with a picture does not get a card made; a sermon that already has a transcript is not
transcribed again. That is what lets one flow serve sermons that are missing different
things ([Fill the gaps](fill-the-gaps.md)).

Two finer points:

- When an earlier step of the same flow gives the same piece, the later step is there to
  improve on it, so it runs. A flow that grabs a frame and then makes a card makes the
  card.
- A step that only fetches or makes a working file (a recording, subtitles) is skipped
  when nothing after it still needs doing. Nothing downloads a recording for a sermon
  that already has its transcript.

### Starting

A flow whose first step is a tool that begins sermons is started with that tool's own
arguments:

```sh
uv run kit start sunday --date 2027-01-03 --title "Saved by Grace"
uv run kit start weekly --file "C:\Recordings\2026-03-08.wav" --speaker "John Smith"
uv run kit start website --limit 5
uv run kit start archive --folder "D:\Sermons" --limit 10
```

`uv run kit tool NAME` shows what a starting tool takes. An import can be run again at
any time: it adds what is new and leaves the rest alone. `uv run kit go --start` runs
each flow's import and then every step a program can do.

**A sermon begins at its date.** `plan` needs only the day; the rest can come later.

- **The same day planned again** is the same sermon. What was empty is filled in, and
  what is there is left. If the title given is another one, the kit stops and says both
  ways on: change that sermon's title, or begin another sermon that day with `--another`.
- **A recording taken in for a day with a sermon begun** and no recording joins that
  sermon, whichever flow took it in. If two sermons are waiting for one that day, the kit
  stops and asks which: `--for SERMON`, or `--another`.

**An id made from the date.** A sermon with no title yet is called
`2027-01-03-sermon`. When it gets its title it takes its real id, and the kit says so. The
old id still finds it until it is public.

**A church with more than one flow that begins sermons** should name the flow:
`uv run kit go --start --flow weekly`. Without `--flow`, every flow's starting step is
run. If one flow takes in Sunday's recording and posts it, and another imports from the
podcast that recording was posted to, the import can begin a second record for the same
sermon before the first has been posted. Keep the importing flow for the back catalog
and give its import a `since` date, or leave it out of the weekly run.

A flow with no starting step works on sermons that are already in the data. Put them on
it with `join`:

```sh
uv run kit join fill-gaps --missing transcript summary    # every sermon lacking either
uv run kit join fill-gaps 2019-04-21-he-is-risen          # one sermon
uv run kit join fill-gaps --all
```

<a id="more-than-one-flow"></a>
### More than one flow

A sermon that joins a flow stays on those it is on already. Last Sunday's sermon can be waiting for a yes in
`weekly` while `fill-gaps` gives it a picture.

- `uv run kit next SERMON` lists each flow by itself. A step that two of them have is typed with its flow:
  `uv run kit do SERMON weekly.read`.
- What one flow has made, the other need not. A place that one has posted to is not posted to by the other.
- Every flow's yes is asked for. The sermon is on the website once each pause that holds it back has been
  passed.
- `uv run kit leave FLOW SERMON` takes it off one it has not finished. What was done stays done. In a church with an admin, nothing new of one that
  waited for a yes goes out until there is one ([People](people.md#asking-and-what-came-back)).
  `uv run kit join FLOW SERMON --instead` puts it on one and takes it off the others.

A sermon that is taken off a flow before anyone said yes to it there stays off the website, and the kit says how
to put it on.

### Doing the steps

```sh
uv run kit go                      # every sermon, every step a program can do
uv run kit go latest               # one sermon
uv run kit go --flow weekly --limit 3
uv run kit do latest read          # one step
```

`go` keeps going until nothing more can run without an agent or a person, then lists what
is waiting. A step that fails is reported and left for next time, and the other steps and
sermons carry on. A step that works on many sermons at once, such as pushing to GitHub,
runs once for all the sermons that are ready for it.

<a id="two-at-once"></a>
**Two at once.** `go` does steps side by side when they are the kit's own programs and work
on this machine only: leveling while transcribing, say. Each line then begins with the
name of its step. Anything that reaches outside (posting, saving, fetching), and any
program of the church's own, is done by itself. Two are done at once on a machine with
four processors or more, and otherwise one; `at_once` in
[`church.toml`](settings.md#churchtoml) changes that.

### Pauses

A pause holds everything after it. When the person has looked and said yes:

```sh
uv run kit pass latest approve --by "the pastor" --note "by email"
```

`--by` is who said yes, by what they are. A church that has written its people down can say in the flow whom a pause
asks, and how many have to say yes. It is then passed by what they answer, in their own words: [People](people.md).

**A yes counts for what the person saw.** The kit notes what a question is about when the
pause is first reached. If the title, the card or anything else that was to be looked at
changes before the answer comes, the kit says that the question must be asked afresh, and
`uv run kit pass` refuses, naming what changed. Run `uv run kit next` (or `show`, or `do` for
the pause): it says what changed, and puts the question anew. Show the person what is there
now, and their yes to that counts. `uv run kit go` says what changed as well, but does not put
the question anew, since a run on a schedule has nobody reading it. Where the person has seen
it as it is already, `--seen` says so:

```sh
uv run kit pass latest approve --by "the pastor" --seen
```

**A sermon nobody has approved is not on the website.** While a pause that comes before the step that
publishes (`save`, or the `send` that sends the website) is still to be passed, the sermon has no page, even
if it can be played somewhere already, and whatever else is saved meanwhile. A pause that comes after that
step, such as "look at the page", keeps nothing off. In a flow with no such step every pause counts. In a flow
with no pause, a sermon has its page as soon as it can be read or played.

A sermon whose page is there keeps it when something is to be approved again, or when it joins another
flow, so that links to it go on working. A sermon that could only be read, and was there by that yes alone, is
taken off until the new yes. A command that takes a page off, or holds one back, says so.

If a flow's file cannot be read, the kit does not guess whether it asks for a yes: nothing new goes on the
website until the file is put right. `uv run kit flows` says what is wrong with it.

A tool before the pause may ask for what the person said to be kept: `make-card`, when the card is made new each week,
has their words about it written in `design/language.md`, so the
next card is closer to what they like. `uv run kit next` shows that with the pause, and
`uv run kit pass` says it again once the pause is passed.

### When something changes

A title is corrected after the card was made. The preacher sends another passage. Nobody
has to remember what was made from it.

**What shows the old one is made again.** Each step keeps a note of what showed in what it
made: for a card, the title, the passage, the speaker and the date. When one of them is
different, the step is open again, and says why: "the title changed since this was done".
What is made from that is made again after it: the video, because the card changed.

**A yes lets out what there was to let out.** With each yes the kit keeps the places the flow posted to then. A step for another
place that is put into the flow later is not done for what had its yes before, unless its `goes_to` names the place
([Where it goes](clips.md#where-it-goes)).

**What was approved is asked again.** A pause keeps a note of what was looked at: the
sermon's details, and what the steps before it gave. When any of that changes before the
sermon has finished its flow, the pause has to be passed again, and nothing after it goes
out until it is. The yes that was given does not count for what is there now, and the kit
says so, and why, wherever it shows the pause. What a step after the pause changes, such
as the cut that the yes let through, does not ask for it again, and does nothing before the
pause again. A step beside the pause, neither before it nor after it, asks for it again only
when it changes the title, the passage, the speaker or the date.

**Two pauses, one of them for the cut.** Where a pause only lets a cut through, and everything that
is posted or published also waits for another pause that is not before a cut, the first is about
where the sermon starts and stops, and not about the title, the passage, the speaker or the date.
So a new name and the yes to the cut can come in one message. The other pause is asked again
about the name, whether it comes after the cut or stands beside it.

`uv run kit set` says at once what is to be done again because of it.

Some things are never made again by themselves:

| | What happens |
| --- | --- |
| A post | Nothing is posted twice. The kit says which place has the old words, for you to put right there. |
| A piece a person gave | It stays. If a person drew the card, or wrote the words for a place, the kit says that it may show the old title. |
| A sermon that has finished its flow | It stays finished. `uv run kit show` says what still shows the old words, and the command that makes each again. |
| An order of service whose day is over | What was made from it and approved stays, and the kit says so. Until then it is made again and asked about again, also when the service has finished its flow. |
| A summary, when the transcript is corrected | It stays. Do the step again if the correction matters to it. (When the transcript is made again and much of it changed, what the agent wrote from it is asked for again.) |
| Anything made before the kit kept these notes (0.7.0) | It stays. When a detail it may show changes, the kit says so, with the command that makes it again. |
| Two steps that each change what the other works from | They are done three times, and then left until something else changes. `uv run kit check` warns of them. |

What a person wrote, or was made before 0.7.0, is named with the next approval, each with
its command. Tell the person as you ask. It is theirs to decide, and stops nothing.

### Doing a step again

```sh
uv run kit do latest read --again
```

does a finished step over. For an agent's step it writes the job afresh and waits for a
new answer. A piece a person gave is still not replaced.

### Finished stays finished

When every step is done or skipped, the sermon has finished the flow. Its history gets a line that says so,
with the steps that were done and who said yes, and the notes of each step go. `uv run kit show SERMON`
prints it.

A step that is added to the flow later is for the sermons that come after. Nothing old is posted by surprise.
To put an older sermon through the new step, join it again:

```sh
uv run kit join weekly 2026-03-08-the-good-shepherd
```

It starts the flow from the beginning. Steps whose result it already has are skipped, so only what is new is
done; a pause has to be passed again.

A sermon still part-way through when the flow changes takes up the flow as it now is.

### Hidden sermons

`uv run kit set SERMON public false` keeps a sermon off the website, and out of `go` and `next`.
`public true` puts it back.

## A flow for something other than a sermon

A flow that says `on = "service"` works on orders of service, `on = "song"` on songs, `on = "clip"` on clips, and
`on = "custom-..."` on a type of the church's own ([Keeping track of anything else](data-types.md)). Each one goes through the
steps as a sermon does: the same states, the same pauses, the same list of what to ask for. Such a flow begins with a tool. A pause
cannot come first in it, since it needs something to come `after`.

## A flow that runs for the church as a whole

Some work is about no one thing that is kept: a reminder to whoever preaches next, a schedule
read from the church's management system and sent round. A flow for it says
`on = "church"`. This one reminds the volunteers, whose names are in the order of service:

```toml
# flows/friday.toml
title = "Friday: remind the volunteers"
on = "church"
starts = "Every Friday morning, run `uv run kit run friday` and then `uv run kit go friday`."

[steps.remind]
tool = "custom-remind"
```

The tool is the church's own ([Build your own](custom.md)). Its task, `custom/tasks/remind.json`:

```json
{
  "title": "Remind those who serve",
  "about": "Tell each person who serves at the next service what they are down for.",
  "scope": "church"
}
```

The tool itself, `custom/tools/remind/tool.toml`:

```toml
task = "custom-remind"
kind = "agent"
title = "Remind the volunteers"
about = "The agent reminds each person who serves at the next service, in the way they are reached."
```

What the agent is asked, `custom/tools/remind/prompt.md`:

```markdown
Remind each person below what they are doing at this service. For each one, run
`uv run kit tell --to NAME "..."`, which says where they are reached and how, and send it.
Someone the kit doesn't know, or can't reach: tell the church, and don't guess.
If you reminded someone about this service already, don't do it again. Write in `agent/log/` who was
reminded, by name only, and who was not.
```

And who serves, looked up and put into the job, `custom/tools/remind/tool.py`:

```python
"""Who serves at the next service."""

from datetime import date

from kit import records, tools


def prepare(job) -> dict:
    today = date.today().isoformat()
    coming = sorted((s for s in records.every(on="service") if s["date"] >= today), key=lambda s: s["date"])
    if not coming or not coming[0].get("serving"):
        raise SystemExit("The next service, or who serves at it, isn't here yet. Ask the church for it.")
    service = coming[0]
    who = [f"- {each['role']}: {', '.join(each['names'])}" for each in service["serving"]]
    when = f"{service['name']}, {service['date']} {service.get('time', '')}"
    return {"instructions": tools.prompt(job.tool), "material": "\n".join([when, *who])}
```

Without `tool.py` the job holds the prompt alone: such a task works on no record, so nothing is handed to it. `uv run kit tell --to` needs the people
[written down](people.md), with how each is reached. The kit sends nothing itself and does not see whether something was sent, so the prompt has the agent write down
who was reminded. A church that wants to read the messages first has the agent show them in the chat.

A flow like this can wait for an answer, too: the agent asks the preacher in one step, and a pause after it says "The preacher has answered with a title and a passage."

It may begin with a pause. `uv run kit run FLOW --about "..."` says what is put to people in that run, whole.

Its steps are pauses, and tools whose task has the scope `"church"`: such a task works
on no sermon and names no pieces. This work differs from church to church, so a church makes them
itself, often as a job for the agent that reaches a provider ([Build your own](custom.md)).

There is no sermon to carry the flow's progress, so the flow keeps its own:

```sh
uv run kit run friday            # begin a run
uv run kit go friday             # do what code can
uv run kit next friday           # what is left, and for whom
uv run kit do friday remind      # one step: the agent's job, and again when it is done
```

A run is kept in `data/progress/church/<flow>.json`. `uv run kit run` begins a fresh one each time
the work comes round, and keeps the run before it beside it. It refuses while the last
run is unfinished, unless told `--again`.

Work that leads to a sermon is better begun as one: begin the sermon at its date, and
`uv run kit ask --missing` asks for the rest.

## The examples

These come with the kit, in `flows/examples/`. Each has a page with its drawing.

| Example | Guide |
| --- | --- |
| `sunday` | [Early in the week](early-in-the-week.md) |
| `weekly` | [Automate the whole week](automate-the-week.md) |
| `from-drive` | [The week from a Drive folder](from-drive.md) |
| `from-a-file` | [One recording and nothing else](automate-the-week.md#when-the-recording-is-all-you-have) |
| `website` | [A website from what you already post](website-from-posts.md) |
| `live-stream` | [A sermon video from your live stream](from-a-live-stream.md) |
| `podcast-to-video` | [Add video to your podcast](podcast-to-video.md) |
| `archive` | [Put years of old recordings online](old-recordings.md) |
| `fill-gaps` | [Fill the gaps](fill-the-gaps.md) |
| `service` | [Orders of service](orders-of-service.md) |
| `songs` | [Songs](songs.md) |

To use one, copy its `.toml` into `flows/`, change it to fit, and run
`uv run kit flows write`. The examples are the kit's own files and are replaced by an
update; the copy in `flows/` is the church's.
