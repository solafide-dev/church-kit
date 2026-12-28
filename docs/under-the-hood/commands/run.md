# `churchkit run`

Begins a run of a flow that is about no record: a reminder, a check of something, a question to several people.

## When to reach for it

For a flow with `on = "church"`, each time it comes around. And for a sentence in `config/who-may.toml` that several people decide together. A flow for sermons is begun with `churchkit start`. Afterwards `churchkit next FLOW` says what is to be done in this run.

## What it does

`cli.cmd_run` refuses while the last run is not finished, and then `records.begin_run` writes a new one over it. The run is a progress file with no record beside it.

`every = "Friday 09:00"` in the flow starts nothing. It is what `churchkit next` compares the clock with (`overview.due`).

## Files

Read: the flow, `data/progress/church/FLOW.json`. Written: the same file. The run before is kept in it under `last`, one run back; runs in which people were asked something and answered are all kept, under `kept`.

## Options

| | |
| --- | --- |
| `--again` | Begin afresh though the last is not finished |
| `--about "..."` | What is put to people in this run. A yes is to these words |

## What it prints

<!-- church: busy -->
```console
$ churchkit run paper
Began a run of paper. `churchkit go paper` does what code can; `churchkit next paper` says what is left.
$ cat data/progress/church/paper.json
{
 "for": "church/paper",
 "title": "Is there paper?",
 "run": "2026-12-28T15:00:00+00:00",
 "flows": {
  "paper": {}
 }
}
$ churchkit run paper
Began a run of paper. `churchkit go paper` does what code can; `churchkit next paper` says what is left.
$ churchkit do paper look
  this one is the agent's. The job is written in /home/you/church/work/flow-paper/look/job.md
Waiting.
$ churchkit do paper look --done
Done.
$ churchkit run paper
The last run of 'paper' is not finished (`churchkit next paper` says what is left). To leave it and begin afresh, add --again.
[exit 1]
$ churchkit run paper --again
Began a run of paper. `churchkit go paper` does what code can; `churchkit next paper` says what is left.
$ sed -n '/"last"/,$p' data/progress/church/paper.json
 "last": {
  "run": "2026-12-28T15:02:00+00:00",
  "steps": {
   "look": {
    "done": "2026-12-28T15:04:00+00:00",
    "tool": "custom-look-in-the-cupboard",
    "by": "agent"
   },
   "buy": {
    "waits_for": "a person",
    "asked": "2026-12-28T15:04:00+00:00",
    "asked_about": {}
   }
  }
 }
}
$ churchkit run handout
The flow 'handout' works on sermons. Begin sermons on it with `churchkit start handout`.
[exit 1]
$ churchkit run nosuch
flows: there is no flow named 'nosuch'. This church's flows: copies, handout, paper, poster.
[exit 1]
```

The second `run` was not refused, since no step had been done yet. The run before it is gone without a trace.

When it was due and nobody ran it:

<!-- clock: +4 days -->
<!-- hidden: churchkit do paper look --done
churchkit pass paper buy --by "the owner" -->
```console
$ churchkit next
Is there paper?: due since Friday 09:00: churchkit run paper --again, and then: churchkit next paper
```

## Twice, and broken off

See above. It writes one file, whole or not at all.

## What comes next

It names `churchkit go FLOW` and `churchkit next FLOW`.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A run with a step done is not replaced without `--again` | To put the command on its own schedule | **Whether that was done.** `next` tells of a missed one only when somebody runs `next` |
| A yes in a run is to the words of `--about` | To say what is to be done, whole | What the step of an agent really did: `--done` is enough |

Belongs with: [`remind`](remind.md), [`next`](next.md), [Work for the church as a whole](../for-the-church-as-a-whole.md).
