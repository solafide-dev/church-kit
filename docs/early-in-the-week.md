# Early in the week

> "We know on Tuesday who is preaching and on what. Why wait for the recording?"

A sermon can begin at its date, days before it is preached. Each job is then done as soon
as what it needs is there. The slide can be up on Sunday morning because the title came on
Thursday. The recording is levelled and transcribed when it is handed over, whether or not
anyone has sent the title yet.

![The flow for one Sunday, part-way through the week: the sermon is planned, the slide waits for the passage, the recording step waits for the recording, and the rest come later](pictures/sermon.png)

Nothing in the kit is tied to a day. It never says "this is late". It says what is still
missing, and what waits for it.

## What happens, and who does it

This is the example flow `sunday`.

| When this is known or handed over | This can be done | Who |
| --- | --- | --- |
| The date | The sermon is begun: `plan`. | Whoever knows it |
| Its title, passage and speaker | `slide` | Code |
| The recording | `level`, `transcribe`, then `subtitles` | Code |
| The transcript | `read`: the summary, topics and sections. Then `posts`: the words for each place. | The agent |
| The slide and the levelled recording | `video` | Code |
| Everything above | `approve`: someone looks and says yes, once. | A person |
| The yes | It goes up everywhere the church posts: `youtube`, `spotify`, `facebook`. Then `publish`, onto the website. | The agent, or code |

Things may come in any order.

## Doing it

Copy the example into your own flows, once:

```sh
cp flows/examples/sunday.toml flows/sunday.toml
uv run kit flows write
```

**Begin the Sunday** as soon as there is one to begin. The date is enough:

```sh
uv run kit start sunday --date 2027-01-03
```

**See what to ask for:**

```sh
uv run kit next
```

```
2027-01-03-sermon  (flow: sunday)
  ask     For the sermon on Sunday 3 January, please send the title, the passage, the speaker and the recording.
```

That line can be sent as it is. `uv run kit ask --missing 2027-01-03` puts it in the way
the church chose to be asked. Under it, `next` lists each thing with the jobs that wait for
it and the command that puts the answer in.

**Put in what comes, when it comes:**

```sh
uv run kit set 2027-01-03 title "Saved by Grace"
uv run kit set 2027-01-03 speaker "John Smith"
uv run kit do 2027-01-03 recording --file "C:\Recordings\sunday.mp3"
```

**After each, do what can now be done:**

```sh
uv run kit go
```

Nothing of it is on the website until the church has said yes at `approve`, whatever has
been made by then ([Flows](flows.md#pauses)).

**A recording that comes with no date** in its name, and none given, never joins a sermon by
a guess. When any sermon is begun and waiting for its recording, on whatever day, the kit asks
which sermon it is, and `--for SERMON` says so.

**Show the church where things stand** at any time, with a picture made for a phone:

```sh
uv run kit map 2027-01-03
```

## When something changes

The preacher sends another title on Saturday, after the slide was made. Put it in:

```sh
uv run kit set 2027-01-03 title "Grace Alone"
```

The kit says what is to be done again because of it, and `uv run kit go` makes the slide
again, and the video if there was one. If the church had already said yes, it is asked
again, because what it said yes to has changed. The same holds when the title changes while
the church is still looking: ask afresh, with the new slide. Nothing already posted is touched: the kit
says which place still has the old title ([Flows](flows.md#when-something-changes)).

## Ways to use it early

**The preacher says on Thursday.** Someone messages the agent: "Sunday is Ephesians 2, Saved
by Grace." The agent begins the sermon, or fills in the one begun, and sends back the
slide the same hour.

**The slide for the screen.** The slide is made as soon as its pieces are there, so it can
be on the wall during the service, and the video later shows the same one.

**A month at once.** Begin each Sunday of a series on the day the series is planned, with
the passages. `uv run kit next` then lists what every one of them still lacks.

**A guest preacher.** Begin the sermon with the date, and
`uv run kit ask --missing SERMON` says what to ask the guest for.

**Two sermons on a day.** Begin the second with `--another`. When one recording comes in and
both are waiting for one, the kit asks which it is.

**The details from the order of service.** A church whose order of service names the
preacher, the title and the passage need ask nobody: the step `details-from-service` takes
them from it ([Orders of service](orders-of-service.md#the-sermons-details-from-the-service)).

**A recording that arrives by itself.** Keep the flow that takes recordings in, from a
Drive folder or by hand. A recording for a day that has a sermon begun joins that sermon,
and goes on in the flow that took it in.

## Make it yours

- **What must be there before the slide is made:** `needs` on the `slide` step. The example
  waits for the passage and the speaker. Take the speaker out if your sermons name no one.
- **What people are asked for:** `ask` at the top of the flow. Leave out what nobody should
  be asked.
- **Where it is posted:** a step for each place, and the same places in the `posts` step.
- **Anything else:** [Your own flow](your-own-flow.md).

## What to ask your agent to do

> Set up our week so that a sermon begins at its date, as the kit's guide says
> (https://solafide.dev/church-kit/early-in-the-week/). Ask me what we want on every slide,
> who tells you the title and the passage, and how you should ask for them. Begin this
> Sunday, and send me the picture of it.

## Traps

- **Two flows that begin the same Sunday.** One recording joins the sermon already begun for
  its day. A sermon imported from a podcast or from YouTube does not: it begins a record of
  its own. Do not import what this flow posts.
- **A recording with no date.** The kit joins a recording to a sermon by its day. When the
  file's name holds none, give `--date`.
- **Work on two machines.** The slide may have been made on one and the recording handed to
  another. See [A sermon's files on another machine](fixing-things.md#a-sermons-files-on-another-machine).
