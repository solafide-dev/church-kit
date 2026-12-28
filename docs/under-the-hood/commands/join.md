# `churchkit join`

Puts records that are there already on a flow, beside any they are on.

## When to reach for it

When a record exists and is to go through a flow: an older sermon that lacks something, or this week's on a second flow. One that has no record yet: `churchkit start`. Afterwards the agent knows that it is on, and with `churchkit next` what is left there: whatever the record has already is skipped.

## What it does

`cli._join` picks the records, and `flows.join` puts the flow into each one's progress, with no step done. For one that finished a flow on this machine it takes the files in `work/` up again. In a church with people, what somebody said at a pause of this flow
before is kept.

## Files

Read: the flow, the records. Written: `data/progress/TYPE/ID.json`, and the record where its `public` changes.

## Options

| | |
| --- | --- |
| `ID ...` | These |
| `--all` | Every record of the flow's type |
| `--missing PIECE ...` | Every one that lacks any of these |
| `--instead` | Take them off the other flows they are on |

## What it prints

<!-- church: busy -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit start handout --date 2027-01-10 --title Hope
churchkit set hope custom-handout "One" -->
```console
$ churchkit join poster kept
2027-01-03-kept: still on handout as well. To take it off: churchkit leave handout 2027-01-03-kept
1 sermon is now on the flow 'poster'.
$ cat data/progress/sermon/2027-01-03-kept.json
{
 "for": "sermon/2027-01-03-kept",
 "flows": {
  "handout": {
   "plan": {"done": "2026-12-28T15:00:00+00:00", "tool": "plan", "by": "tool"}
  },
  "poster": {}
 }
}
$ churchkit join poster --missing custom-handout
1 sermon is now on the flow 'poster'.
$ churchkit join poster --missing mood
2 sermons are now on the flow 'poster'.
$ churchkit join copies kept --instead
2027-01-03-kept: taken off handout and poster
  Nobody has said yes to it, so it stays off the website. To put it there: churchkit set 2027-01-03-kept public true
1 sermon is now on the flow 'copies'.
$ churchkit next kept
2027-01-03-kept  (flow: copies)
  ready   copy: Copy it out (code)
            churchkit do 2027-01-03-kept copy
$ churchkit join paper kept
The flow 'paper' is for a church, and 2027-01-03-kept is not one.
[exit 1]
$ churchkit join poster
0 sermons are now on the flow 'poster'.
```

With no record named it says "0 sermons" and ends with 0. A piece that does not exist (`mood`) is missing everywhere, so every record is put on.

## Put on a second time, it begins anew

```console
$ churchkit go --flow copies
2027-01-03-kept: Copy it out

ran 1 steps
$ cat work/copies.txt
begun
ended
$ churchkit join copies kept
1 sermon is now on the flow 'copies'.
$ churchkit go --flow copies
2027-01-03-kept: Copy it out

ran 1 steps
$ cat work/copies.txt
begun
ended
begun
ended
```

The flow was finished, and `join` begins it from the start. A step that hands nothing back (`copy`) leaves nothing by which the kit could tell that it was done, so it is done again. A step that posts is not: the post stands in the record.

A flow with a mistake in its file takes records all the same, and nothing runs on it.

## Twice, and broken off

While the flow is under way, joining it again **clears what was noted of its steps** (`flows.join`), also a yes, where nobody is written down.

```console
$ churchkit join handout kept
1 sermon is now on the flow 'handout'.
$ cat data/progress/sermon/2027-01-03-kept.json
{
 "for": "sermon/2027-01-03-kept",
 "flows": {
  "handout": {}
 }
}
```

## What comes next

Not said. `churchkit go`, or `churchkit next`.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A record of another type is refused | To look first whether somebody has already got what a step would send again. It says so only for a flow the record was taken off with `leave` (`flows.twice`) | Whether a step that hands nothing back was done before |
| What the record has is not made again (`flows.state`: `skipped`) | | Whether `--missing` names a piece there is |

Belongs with: [`leave`](leave.md), [`start`](start.md), [`find`](find.md).
