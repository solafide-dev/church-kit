# `churchkit next`

Says for each record on a flow what is ready, what waits and for what, with the command for each step that is ready.

## When to reach for it

First, and after every other command: it is the one that says what to do. For everything a record holds, `churchkit show`. To have programs do their steps, `churchkit go`. For a picture to send to a person, `churchkit map ID`. Afterwards the
agent knows each step that is not done, whose it is, and what to type.

## What it does

1. `runner.take_up_changed` looks at orders of service that were finished and of which something changed since, and opens them again.
2. It takes every record that is on a flow, or the one that is named, newest first.
3. For each flow it is on, `cli._next_lines` prints what a person still has to give (`flows.ask_line`), and a line for each step from `flows.state`.
4. For a pause that is ready, printing it **puts the question**: `flows.put_question` keeps a digest of what it is about. A later yes is to that.
5. Without a name and without `--flow` it adds what stands beside the flows: sermons named in an order of service and not begun, faults of ChurchKit's own that were not reported, flows that were due by the clock, and changes that wait for a yes.

| It prints | It means |
| --- | --- |
| `ask` | A person has to give this. The sentence can be sent as it is |
| `ready` | It can be done now. The command is below it |
| `later` | It comes after a step that is not done, or on another day, or its tool said "not yet" |
| `blocked` | Something is missing: a piece, a program, a key, a file on another machine, a yes to the flow |
| `missed` | Its day is over |
| `tell`, `note` | Something to pass on; something that still shows how it was before |

## Files

Read: the flows, every record that has progress. Written: `data/progress/`, where a pause became ready or its question is put again; `work/_kit/newer.json`, once a day, with the newest version of ChurchKit.

**It is not only a look.** It writes the question down as asked, whether or not anybody asks it.

## Options

| | |
| --- | --- |
| `ID` | This record alone; also when it has finished |
| `--flow NAME` | This flow alone |

## What it prints

<!-- church: busy -->
```console
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
$ churchkit start handout --date 2027-01-03 --title "Kept"
plan: 1 new, 0 updated
  2027-01-03-kept
$ churchkit next
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: questions waits for it. churchkit set 2027-01-03-kept passage "..."
  blocked questions: Write the questions: needs the passage, which the sermon does not have
  later   handout: Make the handout (code), after questions
  later   approve: Pause: Can this handout be printed? (a person), after handout
  later   hang-up: Hang it up (code), after approve
$ churchkit set kept custom-handout "The handout"
2027-01-03-kept: custom-handout set
$ churchkit set kept custom-questions '["Who?", "From what?"]'
2027-01-03-kept: custom-questions set
  the question at 'approve' is out, and the questions changed since it was put. It must be asked afresh, about what is there now. A yes to the old one does not count.
$ written
+ data/progress/sermon/2027-01-03-kept.json
+ data/sermons/2027-01-03-kept.json
+ work/_kit/newer.json
  work/_kit/locks/ (lock files)
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: churchkit set 2027-01-03-kept passage "..."
  ready   approve: a pause for a person. Can this handout be printed?
            The questions changed since the question was put, so it must be asked afresh, about what is there now. A yes to the old one does not count.
            when it has happened: churchkit pass 2027-01-03-kept approve --by WHO
  later   hang-up: Hang it up (code), after approve
$ written
~ data/progress/sermon/2027-01-03-kept.json
$ churchkit join poster kept
2027-01-03-kept: still on handout as well. To take it off: churchkit leave handout 2027-01-03-kept
1 sermon is now on the flow 'poster'.
$ churchkit next kept --flow poster
2027-01-03-kept  (flow: poster)
  ready   photo: Fetch the photo (code)
            churchkit do 2027-01-03-kept photo
  ready   print: Print the poster (code)
            churchkit do 2027-01-03-kept print
  ready   fold: Fold the poster (code)
            churchkit do 2027-01-03-kept fold
  ready   hang-up: Hang it up (code)
            churchkit do 2027-01-03-kept poster.hang-up
```

A step that failed the last time stands there as `ready`, with no word of it ([How work moves](../how-work-moves.md)). A flow with a mistake in its file is not named here: `churchkit flows` and `churchkit check` name it.

## When it refuses

```console
$ churchkit next nosuch
No sermon's id contains 'nosuch'.
[exit 1]
$ churchkit start handout --date 2027-01-10 --title "Kept Too"
plan: 1 new, 0 updated
  2027-01-10-kept-too
$ churchkit next 2027-01
2 sermons match '2027-01': 2027-01-03-kept, 2027-01-10-kept-too
[exit 1]
```

## Twice, and broken off

It can be run at any time. Run on a schedule whose output nobody reads, it does harm: a question that changed is put anew, so a yes to it counts, though nobody was told what changed.

## What comes next

Whatever it prints under `ready`. For several programs' steps at once, `churchkit go`; it prints `churchkit do` for each instead.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What it prints is worked out afresh from the files (`flows.state`) | To ask the person, once the question is printed | Whether anybody was asked |
| A yes given before something changed does not count after it (`flows.put_question`) | To pass on what stands behind "tell them as you ask" | Whether it was passed on |
| | To do the steps that say "the agent" | Whether anybody reads what it prints |

Belongs with: [`go`](go.md), [`do`](do.md), [`pass`](pass.md), [`show`](show.md).
