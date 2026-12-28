# `churchkit pass`

Writes down that a pause has happened: that somebody said yes, or that the agent looked and it is so.

## When to reach for it

At a pause where `churchkit next` prints `churchkit pass`. That is where the church has nobody written down, or the pause says `who = "agent"`. Where it prints `churchkit answer`, that one: it keeps who answered, by which way, and in which words. A no has
no command here: with nobody written down, a no is written down nowhere, and the pause simply stays. Afterwards the agent knows only that it was taken.

## What it does

`cli._pass` finds the pause. `runner.pass_pause` then refuses, in this order, when:

1. it is not reached: a step before it is not done;
2. it is the agent's to look up, and what it asks about is known here not to be so (`days.sermon_first`);
3. it says whom it asks: that takes `churchkit answer`;
4. something changed since the question was put, and `--seen` was not given.

Otherwise `runner.write_yes` notes who and when, with digests of all that was there to be seen.

## Files

Read: the flow, the record, its progress. Written: `data/progress/sermon/ID.json`; and `data/sermons/ID.json`, whose `public` turns true when no pause before the page is left. When it was the last thing to do, the flow is finished.

## Options

| | |
| --- | --- |
| `--by WHO` | Required. With nobody written down it is any text |
| `--note "..."` | Kept beside it |
| `--seen` | The person has seen it as it is now, though it changed since they were asked |
| `--way`, `--words` | At a pause that says whom it asks: the same as `churchkit answer ... yes` |

## What it prints

<!-- church: small -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit set kept passage "Jude 24-25" -->
```console
$ churchkit pass kept approve --by "the pastor"
2027-01-03-kept approve: not reached yet: after handout
[exit 1]
$ churchkit set kept custom-questions '["Who?", "From what?"]'
2027-01-03-kept: custom-questions set
$ churchkit go
2027-01-03-kept: Make the handout
  handout: saved

ran 1 steps
waiting:
  2027-01-03-kept  approve: a person (`churchkit next 2027-01-03-kept` says what to ask them)
$ churchkit set kept speaker "Pat Lee"
2027-01-03-kept: speaker set
  the question at 'approve' is out, and the speaker changed since it was put. It must be asked afresh, about what is there now. A yes to the old one does not count.
$ churchkit pass kept approve --by "the pastor"
2027-01-03-kept approve: not passed. The speaker changed since the question was put. Show the person what is there now and ask again (`churchkit next 2027-01-03-kept` says what to tell them). When they have seen it and said yes: churchkit pass 2027-01-03-kept approve --by "the pastor" --seen
[exit 1]
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ready   approve: a pause for a person. Can this handout be printed?
            The speaker changed since the question was put, so it must be asked afresh, about what is there now. A yes to the old one does not count.
            when it has happened: churchkit pass 2027-01-03-kept approve --by WHO
  later   hang-up: Hang it up (code), after approve
$ churchkit pass kept approve --by "the pastor"
2027-01-03-kept approve: passed
$ churchkit pass kept approve --by "the pastor"
2027-01-03-kept approve: already passed
$ churchkit pass kept handout --by "the pastor"
'handout' is not a pause in the flow 'handout'. Its pauses: approve.
[exit 1]
$ written
+ data/progress/sermon/2027-01-03-kept.json
+ data/sermons/2027-01-03-kept.json
+ work/_kit/newer.json
  work/_kit/locks/ (lock files)
$ sed -n '/approve/p' data/progress/sermon/2027-01-03-kept.json
   "approve": {"done": "2026-12-28T15:08:00+00:00", "by": "the pastor", "showed": {"title": "1bbdbb2861", "passage": "2d2cdd983c", "speaker": "12ef25bf95", "date": "49a797306c", "custom-handout": "3ac2cc680a", "custom-questions": "ef9e0a1e7c"}}
$ grep public data/sermons/2027-01-03-kept.json
 "public": true,
  "public": {"by": "tool", "tool": "approval", "at": "2026-12-28T15:08:00+00:00", "kit": "0.12.0"},
```

The sermon got a speaker after the question was put, so the yes was refused. `next` put the question anew, and then it was taken. That a person was told of the speaker in between, nothing here knows.

It ends with 0 when it is passed or was before, and with 1 when it is refused.

## Twice, and broken off

Twice is `already passed`. It writes in one go.

## What comes next

`passed`, and no more. What the yes set free waits for `churchkit go`.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Nothing after the pause is done before it is passed (`flows.state`) | To ask a person, and to wait for their answer | **Whether anybody was asked at all** |
| A yes to what was there before a change is refused (`flows.since_asked`) | To show them what is there, whole | What they were shown. `--seen` is taken at its word |
| A pause that says whom it asks is not passed this way (`asking.look`) | To give who said it, by what they are | With nobody written down: `--by` may be anything |

Belongs with: [`next`](next.md), [`answer`](answer.md), [`go`](go.md).
