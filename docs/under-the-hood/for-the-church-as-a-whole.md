# Work for the church as a whole

A flow that is about no record: a reminder, a check of something, a decision several people make together.

## What is different

| | A flow for records | A flow with `on = "church"` |
| --- | --- | --- |
| Begun with | `churchkit start` or `churchkit join` | `churchkit run FLOW` |
| What goes through it | Each record by itself | One run at a time |
| Where its state is | `data/progress/TYPE/ID.json` | `data/progress/church/FLOW.json` |
| When it is finished | A line in the record's `history`, and the progress goes | The file stays, with `finished` in it, until the next run is written over it |
| Its steps | Tools whose task is about a record | Tools whose task has the scope `church`, and pauses |
| `needs`, `gives` | Pieces | None. A step hands nothing back but that it is done |

## A run, from beginning to end

<!-- church: busy -->
```console
$ cat flows/paper.toml
title = "Is there paper?"
on = "church"
every = "Friday 09:00"

[steps.look]
tool = "custom-look-in-the-cupboard"

[steps.buy]
pause = "Shall I buy paper?"
after = ["look"]
$ churchkit run paper
Began a run of paper. `churchkit go paper` does what code can; `churchkit next paper` says what is left.
$ churchkit next paper
church/flow-paper  (flow: paper)
  ready   look: Look in the cupboard (the agent)
            churchkit do church/flow-paper look
  later   buy: Pause: Shall I buy paper? (a person), after look
$ churchkit do paper look
  this one is the agent's. The job is written in /home/you/church/work/flow-paper/look/job.md
Waiting.
$ cat work/flow-paper/look/job.md
# Look in the cupboard: Is there paper?

Write your answer, and nothing else, to the file `answer.json` in this folder. Then run `churchkit do church/flow-paper look` so the kit can check it and save it.

## What to do

Is there paper enough for Sunday? Write what you saw.

## What to hand back

There is nothing to hand back but the fact that it is done: write `{}`.

## The material


$ churchkit do paper look --done
Done.
$ churchkit pass paper buy --by "the owner"
church/flow-paper buy: passed
$ churchkit next paper
church/flow-paper  (flow: paper)
  every step is done
$ cat data/progress/church/paper.json
{
 "for": "church/paper",
 "title": "Is there paper?",
 "run": "2026-12-28T15:01:00+00:00",
 "flows": {
  "paper": {
   "look": {"done": "2026-12-28T15:05:00+00:00", "tool": "custom-look-in-the-cupboard", "by": "agent"},
   "buy": {"done": "2026-12-28T15:06:00+00:00", "by": "the owner", "showed": {}}
  }
 },
 "finished": {
  "paper": "2026-12-28T15:06:00+00:00"
 }
}
```

The job says "Write what you saw". The contract has no place for that: `{}` or `--done` is all that is taken, and what the agent saw is nowhere, unless it writes it down of its own accord.

## `every`: due, and not started

```mermaid
flowchart TD
  E["every = 'Friday 09:00'<br/>in the flow"] --> S["overview.schedule:<br/>one line of text"]
  S -- "printed by flows<br/>and remind" --> A["the agent sets it on<br/>its own schedule, or not"]
  A -- "on Friday" --> R["churchkit run paper --again"]
  E --> N{"next: was there a run<br/>since Friday 09:00?"}
  N -- no --> L["prints that it is due"]
```

<!-- clock: +4 days -->
```console
$ churchkit next
Is there paper?: due since Friday 09:00: churchkit run paper --again, and then: churchkit next paper
$ churchkit go

ran 0 steps
```

It is Friday, four days later. `churchkit next` compares the last run with the clock (`overview.due`), in the church's time zone. `churchkit go` begins no run, and does not say that one is due. A flow with `every` that has never run is named on the day it is due, and after 20 hours not any more.

The run can be named by its flow, `paper`, or as `next` prints it, `church/flow-paper`.

## A decision several people make

A line in `config/who-may.toml` in the church's own words, with `yes`, is such a flow without a file (`flows._of_the_table`): one pause, put to those it names with `churchkit run "..." --about "..."`. Each of those runs in which somebody answered is kept (`kept`), and an old no still counts when the same words are put again
(`flows.said_before`).

## What it does not do

- It keeps no list of past runs, but for decisions: the run before is under `last`, and the one before that is gone.
- It cannot be about several people one by one: one run is one state.
- `churchkit show` prints steps and answers, and no history.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A run with a step done is not written over without `--again` (`cli.cmd_run`) | **To put the line on its own schedule** | Whether it is there, and whether it still runs |
| `next` names a run that is due (`overview.due`) | To run `next` at all | A run nobody asks about |
| A yes is to the words of `--about` | To do what the step says: `--done` is taken at its word | Whether the reminder was sent |
