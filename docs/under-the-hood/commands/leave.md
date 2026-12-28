# `churchkit leave`

Takes a record off a flow that it has not finished.

## When to reach for it

When the rest of a flow is not to be done for this record: a clip nobody wants, a sermon on the wrong flow. To stop its page from being shown, `churchkit set ID public false`. To take a whole flow out of use, `churchkit flows away`. Afterwards the agent knows that
nothing on that flow waits any more.

## What it does

`flows.leave` takes the flow out of the progress, and puts a line into the record's history with what was done there and who had said yes (`flows.keep_known`). Pieces, files and posts stay.

In a church with people, a sermon or clip that still waited for a yes there is **marked** (`flows._mark`): nothing new of it goes out, on any flow, until there is a yes, or somebody who may settles it. With nobody written down there is no mark.

## Files

Written: `data/progress/TYPE/ID.json` (removed with the last flow), `data/sermons/ID.json`.

## What it prints

<!-- church: busy -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit join poster kept -->
```console
$ churchkit leave poster kept
2027-01-03-kept: taken off the flow poster. What was done stays done.
  Nobody has said yes to it, so it stays off the website. To put it there: churchkit set 2027-01-03-kept public true
$ churchkit leave poster kept
2027-01-03-kept is not on the flow 'poster'. It is on: handout.
[exit 1]
$ churchkit leave nosuch kept
2027-01-03-kept is not on the flow 'nosuch'. It is on: handout.
[exit 1]
$ churchkit leave handout kept
2027-01-03-kept: taken off the flow handout. What was done stays done.
  Nobody has said yes to it, so it stays off the website. To put it there: churchkit set 2027-01-03-kept public true
$ sed -n '/"left"/p' data/sermons/2027-01-03-kept.json
  {"at": "2026-12-28T15:05:00+00:00", "kit": "0.12.0", "what": "left", "flow": "handout", "steps": ["plan"], "still_on": false}
$ ls data/progress/sermon
$ churchkit next kept
2027-01-03-kept is not on a flow. Put it on one with `churchkit join FLOW 2027-01-03-kept`.
[exit 1]
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
```

"Nobody has said yes to it" is printed for `poster` too, a flow that asks nobody.

## Twice, and broken off

Twice ends with 1. Of several records, those before the one that is refused are off already.

## What comes next

Nothing. It says how to have the sermon shown all the same.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What was done and said is in the history (`flows.keep_known`) | To ask before it takes off something a person waits for | Whether anybody was asked |
| With people: what waited for a yes does not go out by another way (`flows.left_unanswered`) | | **With nobody written down: another flow, with no pause, posts it** |

Belongs with: [`join`](join.md), [`flows`](flows.md).
