# Two at once, and one that dies

What happens when two commands run at the same time, on one machine or on two, and when one ends in the middle.

## Two kinds of lock

| Lock | Held | What for |
| --- | --- | --- |
| One for each record and step (`locks.take` in `runner.do`) | While the step is done | Nobody does the same step at the same time. Who comes second is told, and does not wait |
| One for all records, `records.BOOKS` | While a record is read afresh, changed and saved | Two commands do not write over each other's work. Who comes second waits, and says so after ten seconds |

A lock is an open file in `work/_kit/locks/` that the operating system has locked. It lets go when the process ends, in whatever way. The files stay there and mean nothing by themselves.

<!-- church: busy -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit join copies kept -->
```console
$ churchkit go --flow copies > work/first.txt & sleep 2; churchkit do kept copy; wait; cat work/first.txt
  being done just now by another run of the kit, so it is left to that one
Not done here.
2027-01-03-kept: Copy it out

ran 1 steps
$ cat work/copies.txt
begun
ended
```

`copy` takes three seconds. The second command came while the first was at it, was told so, and ended with 1. The step was done once.

```mermaid
flowchart TD
  A["first: takes the lock"] --> W["does the step"]
  W --> S["saves the result"]
  S --> L["lets the lock go"]
  B["second: asks for<br/>the same lock"] --> N["Not done here,<br/>exit 1"]
  A -. "meanwhile" .-> B
```

Work on **different** steps of one record goes on side by side: before a result is written, the record is read again (`runner._freshen`), so only what this step made is added.

## Two machines, or two copies of the folder

The locks are in `work/`, and `work/` is on one machine. Two copies do not know of each other:

```console
$ churchkit join copies kept
2027-01-03-kept: still on handout as well. To take it off: churchkit leave handout 2027-01-03-kept
1 sermon is now on the flow 'copies'.
$ mkdir ../other && cp -r . ../other/church
$ churchkit go --flow copies
2027-01-03-kept: Copy it out

ran 1 steps
$ cd ../other/church && PYTHONPATH= sh -c 'cat data/progress/sermon/2027-01-03-kept.json'
{
 "for": "sermon/2027-01-03-kept",
 "flows": {
  "handout": {
   "plan": {"done": "2026-12-28T15:00:00+00:00", "tool": "plan", "by": "tool"}
  },
  "copies": {}
 }
}
```

In the other copy the step is still to do, and it would be done there too. For something that is posted, the record is the only thing that says it is out, and it arrives on the other machine with `churchkit save` here and `churchkit pull` there. Until then nothing but the provider's own look at the place stands between it and a second post.

## Killed in the middle

```console
$ timeout -s KILL 2 churchkit do kept copy
No flow that 2027-01-03-kept is on has a step 'copy'. Its steps: handout: plan, questions, handout, approve, hang-up.
[exit 1]
$ churchkit join copies kept > /dev/null; timeout -s KILL 2 churchkit do kept copy
Killed
[exit 137]
$ tail -1 work/copies.txt
begun
$ churchkit next kept --flow copies
2027-01-03-kept  (flow: copies)
  ready   copy: Copy it out (code)
            churchkit do 2027-01-03-kept copy
$ churchkit do kept copy
Done.
$ tail -3 work/copies.txt
begun
begun
ended
```

The first line says that it was done before. Then the flow is begun again, and the step is killed two seconds after it began. Nothing is noted, so it is `ready`, and is done whole the next time. "begun" stands there twice: the tool's own work from before the kill is still there.

What is left, by the moment it ended:

| It ended | The record | The progress | The next run |
| --- | --- | --- | --- |
| While the tool worked | as before | as before | does the step again |
| After the record was written, before the progress (`records.save`) | has the piece | does not say done | skips the step, since the piece is there. A step that gives no piece is done again |
| While a file was written (`records._write`) | the old one, whole | the old one, whole | does the step again. A file ending in `.tmp` may lie beside it |

A step that saves or sends says **before** it is done that it is done, so that what it sends says so too (`runner.Job.mark_done`), and takes that back when it fails. Killed in between, it is noted as done and nothing was sent.

## Another agent goes on

It needs `data/` and `flows/`, and it asks `churchkit next`. What it does not get:

| | Where it was |
| --- | --- |
| What was said in the first agent's chat | In its product |
| That a question was really asked | Only in what was written with `churchkit asked`. Without it, `waits_for` in the progress says that the question was printed, and no more |
| Why a step failed the last time | Nowhere |
| A job that was written, and an answer not handed in | `work/ID/STEP/`, on that machine |
| Recordings, videos | `work/ID/`, on that machine. `next` calls a step `blocked` that needs one, and says which file (`records.elsewhere`) |

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| On one machine, one step is done by one command at a time (`locks.take`) | To let only one machine post | **Two machines, or two copies** |
| No file is left half written (`records._write`) | To save and to pull | Whether the other machine has saved |
| A step that was cut off is not noted as done, but for those that save or send | To write in `agent/` what the next one has to know | What a tool did outside before it was cut off |
