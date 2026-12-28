# `churchkit start`

Begins a record on a flow: a sermon, or whatever the flow is for.

## When to reach for it

When something new is to go through a flow, and has no record yet. It is there already, and only on another flow, or on none: `churchkit join`. The flow is for the church as a whole (`on = "church"`): `churchkit run`.
Something is to be added to a sermon that is begun: `churchkit set`. Afterwards the agent has the new id, and nothing else.

## What it does

1. `cli.cmd_start` loads the flow and stops if `flows.problems` finds any.
2. `runner.start_step` finds the first step whose task has the scope `start`. Without one, a flow for sermons is refused; a flow for another type makes the record from what was typed (`cli._begin`).
3. `runner.start` takes a lock on the flow and the step, and runs the tool. What follows FLOW on the command line is what the tool takes: `churchkit tool NAME` lists it. Two more are the kit's own, for sermons: `--for ID` and `--another`.
4. What the tool hands back is held to the task's contract (`runner.check_output`).
5. `runner._take_in` looks whether it belongs to a sermon that is there: by where it came from, by the recording's fingerprint (`runner._find`), or by the day (`runner._begun`). Then it writes the record, or fills in one that is there.

```mermaid
flowchart TD
  A["the tool found something"] --> B{"known by its source<br/>or its recording?"}
  B -- yes --> U["that record is updated"]
  B -- no --> C{"a sermon begun<br/>for that day?"}
  C -- none --> N["a new record"]
  C -- "one, same title<br/>or none yet" --> U
  C -- "one, another title" --> X["refused, with<br/>both commands"]
  C -- "several" --> X
```

## Files

| File | |
| --- | --- |
| `flows/FLOW.toml`, every record of the flow's type | read |
| `data/sermons/ID.json`, `data/progress/sermon/ID.json` | written, for each record that is new or changed |
| `work/_kit/STEP/job.md`, `asked.json` | written where the tool that begins is the agent's to do, or its way in failed |

## What it prints

<!-- church: busy -->
```console
$ churchkit start handout --date 2027-01-03
plan: 1 new, 0 updated
  2027-01-03-sermon
$ churchkit start handout --date 2027-01-03 --title "Kept"
plan: 0 new, 1 updated
  2027-01-03-kept (changed: title)
its id is now 2027-01-03-kept. It was 2027-01-03-sermon, which still finds it until it is public
$ written
+ data/progress/sermon/2027-01-03-kept.json
+ data/sermons/2027-01-03-kept.json
  work/_kit/locks/ (lock files)
```

With no title yet the id is a stand-in, and it changes with the title (`runner.settle_id`). The old id goes on finding the sermon until it is public.

A second sermon that day is not guessed at:

```console
$ churchkit start handout --date 2027-01-03 --title "Other"
2027-01-03 already has a sermon begun, 2027-01-03-kept ("Kept"), and this gives the title "Other". Nothing was changed.
  If it is the same sermon under a new title: churchkit set 2027-01-03-kept title "Other"
  If it is another sermon that day: churchkit start handout --date "2027-01-03" --title "Other" --another
[exit 1]
$ churchkit start handout --date 2027-01-03 --title "Other" --another
plan: 1 new, 0 updated
  2027-01-03-other
```

## When it refuses

```console
$ churchkit start handout
plan needs --date: The day it will be preached, written like 2026-03-08.
[exit 1]
$ churchkit start handout --date "next Sunday"
--date is 'next Sunday'. Write the day like 2026-03-08.
[exit 1]
$ churchkit start handout --date 2027-01-10 --colour blue
plan does not take 'colour'. It takes: date, title, speaker, passage.
[exit 1]
$ churchkit start poster --date 2027-01-10
The flow 'poster' has no step that begins sermons. Put existing sermons on it with `churchkit join`. For one that begins a sermon at its date, with no recording yet, make the tool `plan` its first step: flows/examples/sunday.toml is one.
[exit 1]
$ churchkit start paper
The flow 'paper' runs for the church as a whole, on no sermon. Begin a run with `churchkit run paper`.
[exit 1]
$ churchkit start nosuch
flows: there is no flow named 'nosuch'. This church's flows: copies, handout, paper, poster.
[exit 1]
```

Every refusal ends with 1 and writes nothing. "Not yet", from a tool that has to wait for something, ends with 0.

## Twice, and broken off

Twice with the same words changes nothing: the same day finds the same sermon.

```console
$ churchkit start handout --date 2027-01-17 --title "Hope"
plan: 1 new, 0 updated
  2027-01-17-hope
$ churchkit start handout --date 2027-01-17 --title "Hope"
plan: 0 new, 0 updated
$ churchkit start handout --date 2027-01-17 --title "Hope" --another
plan: 1 new, 0 updated
  2027-01-17-hope-2
```

With `--another` it begins another one each time. Broken off before the record is saved, nothing is there. The files are written one after the other for each record, so of many that were found some may be in and some not: the next run finds the rest.

## What comes next

It does not say. `churchkit next ID` does.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What is typed fits the contract of each piece, or nothing is written | To take the title and the day from a person, and not to make them up | Whether the day or the title is right |
| A day that has a sermon begun gets no second one unless `--another` says so | To ask a person which of two sermons it is (it prints the commands for both) | Two sermons begun by two machines before either saved |
| A record that a person gave a piece to keeps it (`runner._take_in`) | To run `churchkit next` afterwards | |

Belongs with: [`next`](next.md), [`join`](join.md), [`run`](run.md), [How work moves](../how-work-moves.md).
