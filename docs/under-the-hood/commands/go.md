# `churchkit go`

Does every step that is ready and that a program can do, on every record of every flow, until nothing is left for a program.

## When to reach for it

After anything that may have made a step ready: a piece that came, an answer that was handed in, a yes. One step alone, or an agent's or a person's step: `churchkit do`. To see and do nothing: `churchkit next`. This is also the command for a clock. Afterwards the
agent knows what ran, what failed, and which step waits for whom.

## What it does

1. Each flow in turn, by name, or the one of `--flow` (`cli._go`). With `--start`, and where the flow's first step is code's, it first looks for new sermons (`runner.start`).
2. `runner.go` asks `flows.state` for each record, and does each step that is `ready` and whose doer is `code` (`flows.doer`). After each step it asks again.
3. A program of the kit's that works on this machine alone may run beside another one, as many as `at_once` under `[work]` in `church.toml` says, or two (`machine.at_once`). A church's own programs, and whatever reaches outside, run one at a time (`runner._beside`).
4. A step for many records at once (saving, sending the website) runs when nothing else is left.
5. It prints what waits.

```mermaid
flowchart TD
  A["next record,<br/>next step"] --> B{"ready, and<br/>code's to do?"}
  B -- no --> E{"any other?"}
  B -- yes --> D["do it"]
  D -- done --> A
  D -- failed --> S["left alone<br/>for this run"]
  S --> E
  E -- yes --> A
  E -- no --> P["print what waits, and end"]
```

## Options

| | |
| --- | --- |
| `ID ...` | These records alone. **`--flow`, `--limit` and `--start` then do nothing** |
| `--flow NAME` | This flow alone |
| `--limit N` | The newest N records of each flow |
| `--start` | First look for new sermons, on each flow that begins with a program |

## Files

Read: the flows and every record on them. Written: whatever the steps hand back, in `data/`; `data/progress/`; and what the tools put in `work/`.

## What it prints

<!-- church: busy -->
```console
$ churchkit start handout --date 2027-01-03 --title "Kept"
plan: 1 new, 0 updated
  2027-01-03-kept
$ churchkit go

ran 0 steps
waiting:
  2027-01-03-kept  questions: needs the passage, which the sermon does not have
$ churchkit set kept custom-questions '["Who?", "From what?"]'
2027-01-03-kept: custom-questions set
$ churchkit go
2027-01-03-kept: Make the handout
  handout: saved

ran 1 steps
waiting:
  2027-01-03-kept  approve: a person (`churchkit next 2027-01-03-kept` says what to ask them)
```

Several flows, a step that waits, and two that go wrong:

```console
$ churchkit join poster kept
2027-01-03-kept: still on handout as well. To take it off: churchkit leave handout 2027-01-03-kept
1 sermon is now on the flow 'poster'.
$ churchkit go 2>&1 | grep -v "^  *File\|\^\|return\|output ="
2027-01-03-kept: Fetch the photo
  not yet: nobody has sent the photo
2027-01-03-kept: Print the poster
  The printer is off.
2027-01-03-kept: Fold the poster
  KeyError: 'paper'
  Traceback (most recent call last):
KeyError: 'paper'

2027-01-03-kept: Hang it up
  written to work/board/2027-01-03-kept.txt

ran 1 steps, 2 did not finish
waiting:
  2027-01-03-kept  approve: a person (`churchkit next 2027-01-03-kept` says what to ask them)
  2027-01-03-kept  photo: not yet: nobody has sent the photo
  2027-01-03-kept  print: code (it did not finish)
  2027-01-03-kept  fold: code (it did not finish)
$ churchkit go kept --flow handout 2>&1 | grep "^20"
2027-01-03-kept: Fetch the photo
2027-01-03-kept: Print the poster
2027-01-03-kept: Fold the poster
```

The last one was asked for `handout` alone, and went through `poster` all the same.

It ends with 0 when nothing failed, also when everything waits, and with 1 when a step failed or an answer did not fit. A step that says "not yet" is no failure.

## A flow with a mistake stops them all

```console
$ printf 'title = "Half a flow"\n[steps.a]\ntool = "nosuch"\n' > flows/aaa.toml
$ churchkit go
flows/aaa.toml has problems:
  step 'a': names the tool 'nosuch', which does not exist. `churchkit tools` lists them.
[exit 1]
$ churchkit go --flow handout

ran 0 steps
waiting:
  2027-01-03-kept  approve: a person (`churchkit next 2027-01-03-kept` says what to ask them)
```

`cli._go` ends at the first flow that has problems. The flows after it, by name, are not touched. On a clock, that is every run until somebody reads what it printed.

## Twice, and broken off

It can be run as often as one likes: what is done is not done again. Two runs at the same time share the work, by a lock for each record and step. Killed in the middle, the step it was at is ready again and is done from the beginning.

## What comes next

It names `churchkit next ID` for a pause. For an agent's step it says "the agent", and no command. That a flow is finished it does not say.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No step runs before what it comes after is done, or without what it needs (`flows.state`) | To run it: nothing else does | Whether it is ever run |
| A pause is never passed by it | To give it no time limit: it prints this before a long step (`runner.say_how_long`) | A tool's own work outside the record, when it is stopped half way |
| No first post in a place before the church has confirmed a trial there (`runner.awaiting_trial`) | To write the trial down as confirmed only when the church has seen it | Who wrote `trial_post = true` |
| Steps that keep undoing each other stop after three times | To pass on "to tell the church" | Whether it was passed on |

Belongs with: [`next`](next.md), [`do`](do.md), [How work moves](../how-work-moves.md).
