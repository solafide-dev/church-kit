# A step's states and order

How the kit decides, for one record and one flow, what state each step is in. `flows.state` does it, and every command that shows or does something asks it.

It is a function of files alone: the flow, the record, its progress, the settings of the tools, what is installed on this machine, and the clock. Two machines can give two answers.

## The six words

`flows.state` has five states. `churchkit next` prints other words for some of them.

| State | Meaning | `next` prints | `go` |
| --- | --- | --- | --- |
| `done` | It is noted as done, and nothing it showed has changed | nothing | leaves it |
| `skipped` | There is nothing for it to do | nothing | leaves it |
| `ready` | It can be done now | `ready` | does it, when it is a program's |
| `waiting` | A step before it is not done; or it is not the day | `later`, `missed` | leaves it |
| `blocked` | A piece, a program, a key, a file or a yes is missing | `blocked` | lists it |

```mermaid
flowchart TD
  A{"done, and still<br/>the same?"} -- yes --> D(["done"])
  A -- no --> C{"its result<br/>is there?"}
  C -- yes --> S(["skipped"])
  C -- no --> E{"steps before<br/>it done?"}
  E -- yes --> F{"what it needs<br/>is there?"}
  E -- no --> W(["waiting"])
  F -- no --> X(["blocked"])
  F -- yes --> R(["ready, if it<br/>is its day"])
```

## Each of them, run

<!-- church: busy -->
```console
$ churchkit start handout --date 2027-01-03 --title "Kept"
plan: 1 new, 0 updated
  2027-01-03-kept
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: questions waits for it. churchkit set 2027-01-03-kept passage "..."
  blocked questions: Write the questions: needs the passage, which the sermon does not have
  later   handout: Make the handout (code), after questions
  later   approve: Pause: Can this handout be printed? (a person), after handout
  later   hang-up: Hang it up (code), after approve
```

`plan` is `done`, and not printed. `questions` is `blocked` for want of a passage. The rest is `waiting`.

A person gives what a step would have given:

```console
$ churchkit set kept custom-questions '["Who?", "From what?"]'
2027-01-03-kept: custom-questions set
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: churchkit set 2027-01-03-kept passage "..."
  ready   handout: Make the handout (code)
            churchkit do 2027-01-03-kept handout
  later   approve: Pause: Can this handout be printed? (a person), after handout
  later   hang-up: Hang it up (code), after approve
```

`questions` is `skipped` now, with no word of it, and `handout` is `ready`. The passage is still asked for, since the flow's `ask` names it, but nothing waits for it.

Something is not there on this machine:

```console
$ printf '\n[[setup]]\nwhat = "The printer has been set up"\ncheck = "program:lpr-of-the-church"\nhow = "Ask the office."\n' >> custom/tools/print/tool.toml
$ churchkit join poster kept
2027-01-03-kept: still on handout as well. To take it off: churchkit leave handout 2027-01-03-kept
1 sermon is now on the flow 'poster'.
$ churchkit next kept --flow poster
2027-01-03-kept  (flow: poster)
  ask     For the sermon "Kept" on Sunday 3 January, please send the handout.
            custom-handout: hang-up waits for it. churchkit set 2027-01-03-kept custom-handout "..."
  ready   photo: Fetch the photo (code)
            churchkit do 2027-01-03-kept photo
  blocked print: Print the poster: custom-print is not set up. Needed first: The printer has been set up. Ask the office.
  ready   fold: Fold the poster (code)
            churchkit do 2027-01-03-kept fold
  blocked hang-up: Hang it up: needs the handout, which the sermon does not have
```

And a tool that says itself that it is too early:

```console
$ churchkit do kept photo
  not yet: nobody has sent the photo
Waiting.
$ churchkit next kept --flow poster
2027-01-03-kept  (flow: poster)
  ask     For the sermon "Kept" on Sunday 3 January, please send the handout.
            custom-handout: hang-up waits for it. churchkit set 2027-01-03-kept custom-handout "..."
  later   photo: Fetch the photo (code), not yet: nobody has sent the photo
  blocked print: Print the poster: custom-print is not set up. Needed first: The printer has been set up. Ask the office.
  ready   fold: Fold the poster (code)
            churchkit do 2027-01-03-kept fold
  blocked hang-up: Hang it up: needs the handout, which the sermon does not have
$ sed -n '/photo/p' data/progress/sermon/2027-01-03-kept.json
   "photo": {"not_yet": "nobody has sent the photo"}
```

That step is `ready` to `flows.state`, and is tried again at each `churchkit go`. The words "not yet" are only a note beside it.

## When a step is skipped

1. Its task always gives a piece, and the record has it (`flows.sure`, `records.has`). Not when an earlier step of the flow gives the same piece: then this one is there to better it.
2. Everything it can give was given by a person (`flows._persons`).
3. It gives only a working file, such as a recording, and nothing after it is still to do.
4. It posts to a place the record does not go to (`days.settled`).
5. The record had finished the flow without it: the step was put in later.

**Skipped and done let the next step go in the same way.** A piece that was typed in by hand opens the way just as a step's own result does.

## Several steps, several flows

`churchkit go` asks for the states anew after each step it has done, so one step opens the next in the same run.

A record can be on more than one flow. Each has its own notes in the progress, and its own states. The pieces are shared: what one flow made, the other skips. A pause in one flow does not hold back the other, except in a church with people, for a post to the same place (`flows._waits_beside`).

```console
$ churchkit go kept > /dev/null
[exit 1]
$ ls work/board
2027-01-03-kept.txt
$ churchkit next kept --flow handout
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: churchkit set 2027-01-03-kept passage "..."
  ready   approve: a pause for a person. Can this handout be printed?
            when it has happened: churchkit pass 2027-01-03-kept approve --by WHO
  later   hang-up: Hang it up (code), after approve
```

The flow `poster` has hung the handout up. In `handout` the same step still waits for a yes. This church has nobody written down.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Nothing is `ready` before what it comes after is `done` or `skipped` | To read the reason behind `blocked`, and see to it | Whether a piece that was typed in is what the step would have given |
| A step that is not `ready` is not done, by `do` or `go` (`runner._do`) | | **Whether two flows put the same thing out, one of them with no pause**, where nobody is written down or the tool is the church's own |
| A state is worked out from what is there now, and never remembered | | Whether the machine that says `blocked` is the one that should do the step |
