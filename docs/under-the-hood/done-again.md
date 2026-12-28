# What is done again when something changes

When a title is corrected, whatever shows the old one is made again, and a yes to it stops counting. This page says exactly when, and when not.

## How the kit knows

When a step is done, its entry in the progress keeps a **digest** of each piece that shows in what it made: ten letters made from the piece, which change when it does (`flows.digest`, `flows.shown`). Which pieces those are stands in the task's contract, under `shows`. A pause that is passed keeps digests of everything
that was there to be seen: the title, the passage, the speaker, the date, and each piece that a step before it gives.

`flows.changed` compares them each time a state is asked for. Nothing watches the files: a change is noticed when the next command runs, however it was made, also by hand.

<!-- church: small -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit set kept passage "Jude 24-25"
mkdir -p work/2027-01-03-kept/questions
echo '{"custom-questions": ["Who keeps us?", "From what?"]}' > work/2027-01-03-kept/questions/answer.json
churchkit do kept questions
churchkit go
churchkit pass kept approve --by "the pastor" -->
```console
$ sed -n '/"handout": {"done/p;/"approve"/p' data/progress/sermon/2027-01-03-kept.json
   "handout": {"done": "2026-12-28T15:05:00+00:00", "tool": "custom-make-handout", "by": "tool", "showed": {"title": "1bbdbb2861", "passage": "2d2cdd983c", "custom-questions": "84c31009c1"}},
   "approve": {"done": "2026-12-28T15:06:00+00:00", "by": "the pastor", "showed": {"title": "1bbdbb2861", "passage": "2d2cdd983c", "speaker": "", "date": "49a797306c", "custom-handout": "9d4d206f7f", "custom-questions": "84c31009c1"}}
$ grep -h shows custom/tasks/*.json
  "shows": ["title", "passage", "custom-questions"]
$ churchkit set kept title "Kept from Falling"
2027-01-03-kept: title set
  to be done again: handout. `churchkit go` does what code can; `churchkit next` says the rest.
  to be asked again, since what was approved has changed: approve. The yes that was given does not count for it.
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ready   handout: Make the handout (code), again: the title changed since this was done
            churchkit do 2027-01-03-kept handout
  later   approve: Pause: Can this handout be printed? (a person), after handout, being done again, so it needs passing again
  later   hang-up: Hang it up (code), after approve
```

```mermaid
flowchart TD
  T["the title changes"] --> A{"does it show in what<br/>the step made?"}
  A -- "no, or no shows" --> N["the step stays done"]
  A -- yes --> B{"is it a post, or did a<br/>person give the result?"}
  B -- yes --> K["it stays, and<br/>you are told"]
  B -- no --> O["the step is ready again"]
  O --> P["steps and pauses<br/>after it wait"]
  P --> Q["each pause is<br/>asked again"]
```

## What is not done again

**A step whose task lists no `shows`.** The questions here were written from the title and the passage, and their task lists nothing:

```console
$ churchkit set kept passage "Psalm 121"
2027-01-03-kept: passage set
$ churchkit go
2027-01-03-kept: Make the handout
  handout: saved

ran 1 steps
waiting:
  2027-01-03-kept  approve: a person. It was passed before, and the title, passage and handout changed since. That yes does not count: ask again. (`churchkit next 2027-01-03-kept` says what to ask them)
$ sed -n '/"custom-questions": \[/,/\]/p' data/sermons/2027-01-03-kept.json
 "custom-questions": [
  "Who keeps us?",
  "From what?"
 ],
```

The handout has the new passage over questions about the old one. The pause is asked again, since the passage and the handout changed. That the questions are the old ones is said nowhere: only somebody who reads the handout can see it.

**A post** (`flows._posts`). What is out stays out. `churchkit next` and `churchkit show` print a line that it still has the old words, and somebody has to change it there.

**What a person gave** (`flows._persons`). A video that a person handed in is kept, though the title in it is old. A line says so.

**Anything on a flow that is finished:**

```console
$ churchkit next kept > /dev/null; churchkit pass kept approve --by "the pastor"; churchkit go
2027-01-03-kept approve: passed
2027-01-03-kept: Hang it up
  written to work/board/2027-01-03-kept.txt

ran 1 steps
$ churchkit set kept title "Never Falling"
2027-01-03-kept: title set
  handout is as it was: the title changed since it was made. This one has finished its flow, so nothing is done again by itself. To make it again: churchkit do 2027-01-03-kept handout --again
$ churchkit go

ran 0 steps
$ churchkit show kept | grep "as it was"
  note    handout is as it was: the title changed since it was made. This one has finished its flow, so nothing is done again by itself. To make it again: churchkit do 2027-01-03-kept handout --again
$ cat work/board/2027-01-03-kept.txt
Kept from Falling
Psalm 121

1. Who keeps us?
2. From what?
```

`set` says it once, and `churchkit show` each time. `next`, without a name, does not. To make it again, it has to be asked for by name; the pause is then **not** asked again, and what goes out after it is not sent again:

```console
$ churchkit do kept handout --again
  handout: saved
Done.
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  every step is done
$ grep -c "Never" work/board/2027-01-03-kept.txt
0
[exit 1]
```

**One exception:** what is made from an order of service (a bulletin, slides) is taken up again after the flow is finished, until its day is over (`flows.makes`, `runner.take_up_changed`), and is asked about again.

## Doing a step over by hand

| | What opens |
| --- | --- |
| `churchkit do ID STEP --again` | That step, now. On a flow under way, a pause after it is asked again |
| `churchkit unset ID PIECE` | The step that gave the piece, and after it each that made a file from it (`flows.reopen`) |
| `churchkit set ID PIECE VALUE` | Each step that shows it. The step that gave it stays done: a person's word is there now |

## Steps that undo each other

Two steps that each change what the other shows would go round for ever. `churchkit go` leaves a step alone after the third time in one run, and `churchkit flows` names such steps (`flows.loops`).

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A changed piece that a task lists under `shows` opens the step again (`flows.changed`) | To run `churchkit go` afterwards | **A church's own task with no `shows`.** Nothing says that its result is old |
| A yes is only to what was there (`flows.shown`, `runner.pass_pause`) | To show the person what is there now | Whether `shows` lists all that is really seen |
| A post is never made a second time for a change | To put it right by hand where it is posted | Whether it was put right |
| After three times in one run, a step is left | To tell the church what still has the old words | What was made again on a finished flow, and never approved |
