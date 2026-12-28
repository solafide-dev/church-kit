# Flows

> "How does it know what to do next?"

A flow is a list of steps for one of your church's jobs. It says which tool does each step, and what the step
needs first. It's one file, `flows/<name>.toml`. Your agent reads it to know what to do. ChurchKit reads it to check it, run the steps that are
programs, tell you what's next, and draw a picture of it.

ChurchKit does each step as soon as it has what it needs, whether that's on Tuesday or Sunday
night.

You can have several flows, like one for each week's sermon, another for old recordings, and another
for the bulletin. A sermon can be on more than one at a time
([below](#more-than-one-flow)).

**To change how a job gets done,** tell your agent, or read [Your own flow](your-own-flow.md).
This page is the reference. It's for your agent, or for you at a command line.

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
pause = "Can this video go out? Please watch it to the end. If something isn't right, what should be different?"
after = ["video"]
note = "For the agent: ask the pastor, and send the video itself."

[steps.publish]
tool = "save"
after = ["approve"]
```

The file's name is the flow's name: lower-case words joined by hyphens, such as
`sunday.toml` or `old-recordings.toml`.

### At the top

| Key | What it is |
| --- | --- |
| `title` | Required. The flow's name. |
| `about` | What the flow is for, in a sentence or two. |
| `starts` | What starts it, and the command to run. This is only a note for people and agents. |
| `ask` | What to ask a person for: `["title", "speaker"]`. `uv run kit next` starts with whatever's missing. |
| `[missing]` | Who to ask for missing details, if you've added people ([People](people.md#what-is-missing)). It's a table, so put it below the other keys and above the first step. |
| `on` | What the flow works on. `"sermon"` when left out. Another [type of data](data-types.md), such as `"service"`. Or `"church"`, for a job that's for the whole church ([below](#a-flow-that-runs-for-the-church-as-a-whole)). |
| `ahead` | For a flow of clips: `true` lets them go out before their sermon is approved ([Not before its sermon](clips.md#not-before-its-sermon)). |
| `every` | For a flow with `on = "church"`: when it comes around, such as `"Saturday 09:00"` ([below](#a-flow-that-runs-for-the-church-as-a-whole)). |
| `expects` | For a flow that works on sermons you already have: what each one needs before it joins, such as `["title", "date", "media"]`. |

### Each step

A step is a table named `[steps.<id>]`. Choose any id you like, in lower-case words joined
by hyphens. You type it in `uv run kit do SERMON <id>`.

| Key | What it is |
| --- | --- |
| `tool` | The tool that does the step, by name. `uv run kit tools` lists them. |
| `pause` | Use this instead of a tool to stop for a person. Write it as a question to them. Everything after it waits until someone runs `uv run kit pass`. |
| `who`, `yes`, `in_turn`, `no_answer` | For a pause: who to ask, how many have to say yes, and what to do if nobody answers ([People](people.md#whom-a-step-asks)). `who = "agent"`: [the agent checks it itself](people.md#what-the-agent-checks-itself), after someone has said yes. |
| `says` | A few words for this step in the picture, and a second few for the line below: `says = ["You get one email", "the summary, and every post"]` ([Use your church's own words](looking-after-flows.md#use-your-churchs-own-words)). |
| `needs` | Anything extra you require before this step: `needs = ["passage"]`. The step waits until it's there. |
| `after` | The steps this one waits for, by id. You can often leave it out ([below](#what-a-step-waits-for)). |
| `with` | Tool settings for this step only: `with = { places = ["youtube"] }`. See [Settings](settings.md). |
| `what`, `to` | For the tool `send`: what is sent, and to which provider. `what = "bulletin"`, `to = "folder"`. |
| `gives` | If you only want part of what the tool can produce: `gives = ["sermon_bounds"]`. Leave it out to get everything. |
| `only_when_named` | For a step that posts to a place: `true` only does it for a sermon or clip whose `goes_to` names that place ([Where it goes](clips.md#where-it-goes)). |
| `note` | Anything people should know about this step. It shows up on the flow's page. On a pause, put anything meant for the agent here. The agent sees it at the pause, and it's never sent to the person being asked ([People](people.md#asking-and-what-came-back)). |

A step has either `tool` or `pause`, never both.

## What a step waits for

A step waits for the **details** it needs, and for the **steps** it comes after.

**Details.** Each tool needs certain things before it can work
([Pieces and tasks](tasks.md)). A card needs a title. A video needs a recording and a
picture. Use `needs` to require more. With `needs = ["passage"]`, for example, ChurchKit won't make a card until
the sermon has a passage.

**Steps.** Most of the time, ChurchKit can work out the order from what each step needs. In the flow above, `level` needs a recording, so it comes after
`recording`, and you don't have to write that. The flow's page and its picture show the order.

Write `after` when ChurchKit can't work it out:

- **For a pause, and every step that waits for approval.** You decide what someone approves, and what goes out after
  they say yes. A pause always needs `after`.
- **For a step that saves or publishes.** It doesn't need anything from the
  other steps, so without `after` it would run first. `uv run kit flows` tells you
  if a step posts something without waiting for your pause.
- **For a step that changes something another step uses.** Leveling changes the
  recording, and the video is made from the recording. It could go either way, so ChurchKit
  asks you to write which one comes first.

ChurchKit always follows the `after` you write.

Steps that don't wait for each other can run at the same time
([below](#two-at-once)).

## The flow's page, and its picture

```sh
uv run kit flows write
```

writes `flows/<name>.md` for each flow: a drawing of it, and each step in words, with
what the step needs, what it gives and how it is set. It also writes `flows/README.md`,
the list of the church's flows. GitHub draws the page's own drawing when you open the page there. Run it
after any change to a flow, and never edit the pages by hand. `uv run kit check` warns
when a page no longer matches its flow. On the page, blue steps are done by code, yellow
steps by the agent, and green steps wait for a person.

To show a flow to somebody, use the picture and not the page:

```sh
uv run kit map             # all the flows, in one look
uv run kit map sunday      # one flow
uv run kit map latest      # where one sermon stands in it
```

It's made to be read on a phone, in words that people at church know. What a person does is green. In a sermon's picture, what's done has a check mark,
and what's waiting for a person stands out, with what it's waiting for. [Looking after your flows](looking-after-flows.md) has the rest: how to use your
own words, show a change before it's made, and put a flow away.

![The same flow for one sermon. The title was given. The card is waiting for a person to give the passage, and the recording step for the recording. The rest come later](pictures/sermon.png)

## What the kit checks

`uv run kit flows` lists each flow with one of three words.

- **has problems:** the flow can't work the way it's written. The line under it says why. For example, a step's tool needs a piece that no step gives:

  ```
  step 'video': make-video needs the picture (picture), and no step before it gives
  that. Tools that give it: grab-frame, import-podcast, import-youtube, make-card.
  Or list it in 'ask' if a person gives it, or in 'expects' if a sermon
  already has it when it joins.
  ```

  Other problems: a tool that does not exist, a step that comes after one that is not in
  the flow, steps that go round in a loop, a setting in `with` that the tool does not
  have.
- **needs setup:** the flow is sound, and a tool in it is not ready on this machine: a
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
  what is there is left. If the title given is another one, ChurchKit stops and gives you two choices: change that sermon's title, or start another sermon that day with `--another`.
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
- If one flow has already made something, the other one doesn't make it again. If one has posted the sermon somewhere, the other one doesn't post it there.
- Every flow's yes is asked for. The sermon is on the website once each pause that holds it back has been
  passed.
- `uv run kit leave FLOW SERMON` takes it off one it has not finished. What's done stays done, and its history says what that was and who said yes. If your church has an admin and the sermon was waiting for approval, nothing new goes out until someone approves it ([People](people.md#asking-and-what-came-back)).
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

Everything after a pause waits for it. When someone has approved it:

```sh
uv run kit pass latest approve --by "the pastor" --note "by email"
```

`--by` is who said yes, by title. If you've added people, the flow can say who to ask
and how many have to say yes. Then you record each person's answer instead: [People](people.md).

**An approval only covers what the person saw.** If the title, the card or anything else they were looking at
changes before they answer, ChurchKit tells you to ask again.
`uv run kit pass` won't accept the old answer, and it tells you what changed. Run `uv run kit next` (or `show`, or `do` for
the pause) to ask again, and show the person the new version. `uv run kit go` also tells you what changed, but it doesn't
ask again, because nobody may be reading it on a schedule. If the person has already seen
the new version, add `--seen`:

```sh
uv run kit pass latest approve --by "the pastor" --seen
```

**A sermon doesn't go on the website until it's approved.** This applies to every pause that comes before the step that
publishes (`save`, or the `send` that publishes the website), even
if people can already play the sermon somewhere. A pause after that
step, like "look at the page", doesn't hold anything back. If the flow has no step that publishes, every pause counts. If it
has no pause, a sermon gets its page as soon as people can read it or play it.

Once a sermon has a page, it keeps it, even if something has to be approved again or the sermon joins another
flow. That way, links keep working. The one exception is a sermon that people can only read, and that's on the website only because of an approval in the flow it's still on. If what was approved changes, it comes off the website
until someone approves it again. ChurchKit tells you whenever it takes a page down or holds one back.

If ChurchKit can't read a flow's file, it can't tell whether the flow needs approval, so nothing new goes on the
website until you fix it. `uv run kit flows` tells you what's wrong.

A step before the pause may ask the agent to save what the person says. When the card is new each week, `make-card` saves their comments in `design/language.md`, so the next card is closer to what they like. `uv run kit next` shows that with the pause, and
`uv run kit pass` says it again once the pause is passed.

### When something changes

Say someone corrects the title after the card is done, or the preacher sends a different passage. You don't have
to remember what to redo.

**ChurchKit redoes anything that shows the old details.** For a card, that's the title, the passage, the speaker and the date. If one of them
changes, ChurchKit makes the card again and tells you why: "the title changed since this was done".
Then it redoes whatever used the card, like the video.

**An approval only covers the places your flow posted to at the time.** If you add another place later, ChurchKit doesn't post earlier sermons and clips there, unless `goes_to` names the place
([Where it goes](clips.md#where-it-goes)).

**It asks for approval again.** If anything the person approved changes before the
sermon is finished, the old approval doesn't count anymore, and nothing goes
out until someone approves the new version. ChurchKit tells you why it's asking again. What a step after the pause changes, such
as the cut that the yes let through, does not ask for it again, and does nothing before the
pause again. A step beside the pause, neither before it nor after it, asks for it again only
when it changes the title, the passage, the speaker or the date.

**Two pauses, one of them for the cut.** Where a pause only lets a cut through, and everything that
is posted or published also waits for another pause that is not before a cut, the first is about
where the sermon starts and stops, and not about the title, the passage, the speaker or the date.
So a new name and the yes to the cut can come in one message. The other pause is asked again
about the name, whether it comes after the cut or stands beside it.

`uv run kit set` tells you right away what has to be redone.

ChurchKit never redoes some things by itself:

| | What happens |
| --- | --- |
| A post | ChurchKit never posts twice. It tells you which site has the old text, so you can fix it there. |
| Anything a person made | It stays. If a person made the card or wrote a post, ChurchKit warns you that it may show the old title. |
| A finished sermon | It stays finished. `uv run kit show` lists what still has the old text, and the command to redo each one. |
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

A sermon is finished when every step is done or skipped. Its history then shows
what was done and who approved it (`uv run kit show SERMON`).

If you add a step later, it only applies to new sermons, so nothing old gets posted by surprise.
To run an older sermon through the new step, add it to the flow again:

```sh
uv run kit join weekly 2026-03-08-the-good-shepherd
```

ChurchKit starts the flow from the beginning and skips anything the sermon already has. Someone has to approve any pause
again.

If a sermon is still in progress when you change the flow, it uses the new version.

### Hidden sermons

`uv run kit set SERMON public false` takes a sermon off the website, and `go` and `next` skip it.
`public true` puts it back.

## A flow for something other than a sermon

A flow that says `on = "service"` works on orders of service, `on = "song"` on songs, `on = "clip"` on clips, and
`on = "custom-..."` on a type of the church's own ([Keeping track of anything else](data-types.md)). Each one goes through the
steps as a sermon does: the same states, the same pauses, the same list of what to ask for. Such a flow begins with a tool. A pause
cannot come first in it, since it needs something to come `after`.

## A flow that runs for the church as a whole

Some jobs aren't about one sermon or service, like reminding volunteers or sending out a
schedule. **For a reminder, one command writes the flow:**

```sh
uv run kit remind --role slides --every "Saturday 09:00"
```

It writes this, and that's all there is to it:

```toml
title = "Remind whoever is on slides"
on = "church"
every = "Saturday 09:00"

[steps.remind]
tool = "remind"
with = { role = "slides" }
```

- **Who:** `--role` is whoever does that at the next service. `--title deacon` is everyone with the title, and `--person "Mia Lund"` is one person. With those two, say what the reminder says: `--say "Hi {name}, ..."`.
- **Who's on slides this week** comes from the order of service. If you don't keep one, write it down by itself: `uv run kit serving 2027-01-03 slides "Mia Lund"`.
- **When:** `every` is a day or several, and a time: `"Monday, Thursday 18:30"`, or `"day 07:00"`. **ChurchKit doesn't start anything by itself.** The command prints what your agent has to put on its own schedule. If it was due and didn't run, `uv run kit next` says so.

For anything else, write a flow with
`on = "church"` yourself, and a tool for it. This one tells every volunteer at once, in a tool of the church's own:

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

A flow like this can wait for an answer, too: the agent asks the preacher in one step, and a pause after it asks "What are the title and the passage?"

It may begin with a pause. `uv run kit run FLOW --about "..."` says what is put to people in that run, whole.

Its steps are pauses, and tools whose task has the scope `"church"`: such a task works
on no sermon and names no pieces. This work differs from church to church, so a church makes them
itself, often as a job for the agent that reaches a provider ([Build your own](custom.md)).

Each time this job comes around, start a new run:

```sh
uv run kit run friday            # begin a run
uv run kit go friday             # do what code can
uv run kit next friday           # what is left, and for whom
uv run kit do friday remind      # one step: the agent's job, and again when it is done
```

ChurchKit saves each run in `data/progress/church/<flow>.json`, along with the one before it. It won't start a new run until the last
one is finished, unless you add `--again`.

If the job leads to a sermon, start a sermon for that date instead, and use
`uv run kit ask --missing` to ask for the rest.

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

To use one, copy its `.toml` into `flows/`, change it to fit your church, and run
`uv run kit flows write`. Updates replace the examples, but they never change your
copy in `flows/`.
