# `churchkit use`

Runs one tool on one record, outside any flow.

## When to reach for it

To try a tool, or with another setting than the flow has, or for a job that is done once. A step of a flow the record is on goes by `churchkit do`: `use` does not note that a step was done. Afterwards the agent knows what the tool handed back, and that is saved in the record.

## What it does

`cli.cmd_use` makes a step of the tool, with the settings that were typed, and `runner.do` does it with no flow. All that `do` checks of a tool holds: what it needs, its set-up, the contract of what it hands back. What a flow would add does not: no order, and no pause.
One exception: a tool that **posts** is held back while a flow the record is on, and that posts to the same place, waits for a yes (`flows.goes_out_unasked`). That holds in a church with people alone. A clip also waits for its sermon. The tool `send` is not held back.

## Files

The same as [`do`](do.md). An agent's job is in `work/ID/TOOL/`, and is handed in with `churchkit use` again. The progress is touched only for the pieces that live there.

## Options

What follows is the tool's settings, as `--name value`. `churchkit tool NAME` lists them. They hold for this run alone.

## What it prints

<!-- church: busy -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit set kept custom-questions '["Who?", "From what?"]' -->
```console
$ churchkit use custom-make-handout kept
  handout: saved
Done.
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: churchkit set 2027-01-03-kept passage "..."
  ready   approve: a pause for a person. Can this handout be printed?
            when it has happened: churchkit pass 2027-01-03-kept approve --by WHO
  later   hang-up: Hang it up (code), after approve
$ churchkit use custom-hang-up kept
  written to work/board/2027-01-03-kept.txt
Done.
$ churchkit use custom-print kept
  The printer is off.
Failed.
[exit 1]
$ churchkit use custom-print kept --ink blue
the settings given: 'ink' is not a setting of custom-print. Its settings: none.
[exit 1]
$ churchkit use nosuch kept
tools: there is no tool named 'nosuch'. `churchkit tools` lists them.
[exit 1]
$ churchkit use plan kept
  ChurchKit itself broke here (AttributeError in kit/runner.py, _do). It is not you, and not the church's data, so there is nothing to look for in the files.
  The church has not been asked yet whether you may report such things. Ask once: churchkit report ask. After a yes: churchkit report fault
  Then go on with what you were asked. Say in a sentence what does not work just now, and don't make up what the command would have said.
Failed.
[exit 1]
```

`plan` begins a sermon, so it cannot run on one that is there. That is not caught, and the kit falls over.

The handout was hung up with no yes, though the pause for it was open: `custom-hang-up` is the church's own, and the kit does not know that it puts something out. It knows that of its own tasks for posting (`flows.POSTING`) and of `send`.

## Twice, and broken off

It runs again each time. Nothing says "already done".

## What comes next

Nothing is said.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What it hands back fits the contract, or is not saved | To use it only when no flow has the step | **Whether a tool of the church's own puts something out** |
| A person's piece is not replaced | | Whether it was run before |
| With people: a post past an open question is refused (`runner._unanswered`) | | With nobody written down: nothing holds a post back here but the provider's own look for one that is there |

Belongs with: [`do`](do.md), [`tool`](tool.md).
