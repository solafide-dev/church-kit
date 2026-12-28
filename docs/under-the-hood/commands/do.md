# `churchkit do`

Does one step of one record: runs the program, writes the agent its job, or takes in the agent's answer or a person's file.

## When to reach for it

For a step that `churchkit next` calls the agent's, twice: to get the job, and to hand in the answer. For a person's step, with the file they gave. To do a step over, with `--again`. For the steps that programs do, `churchkit go` does them all. For a tool that
is no step of a flow the record is on, `churchkit use`. For a yes, `churchkit pass` or `churchkit answer`.

## What it does

`cli.cmd_do` finds the record and the step (`cli._step_of`; `FLOW.STEP` where two flows have one of that name). `runner.do` takes the lock, and `runner._do` goes by what kind of step it is, unless it is done or not ready, which it says:

| The step is | It |
| --- | --- |
| A program's | Runs it, checks what it hands back, and saves that |
| A pause | Puts the question, and says how to write down the answer |
| A person's | Asks for `--file`, or takes it in |
| The agent's | Goes by whether an answer is there: |

```mermaid
flowchart TD
  C{"the agent's step"} --> J{"is there an<br/>answer.json?"}
  J -- no --> W["writes job.md<br/>Waiting."]
  J -- yes --> K{"does it fit<br/>the contract?"}
  K -- no --> X["nothing is saved<br/>Refused."]
  K -- yes --> S["saves it, renames<br/>the answer. Done."]
  X -- "corrected, and<br/>run again" --> J
```

## Files

| File | |
| --- | --- |
| `work/ID/STEP/job.md`, `showed.json` | written, for an agent's step with no answer yet. `showed.json` keeps digests of what the job was made from |
| `work/ID/STEP/answer.json` (or `answer.md`) | read. Renamed to `accepted-answer.json` when it is taken. Left as it is when it is refused |
| `data/sermons/ID.json`, `data/progress/sermon/ID.json` | written, when the step hands something back |

Where another flow the record is on has a step of the same name, the folder is `FLOW--STEP` (`runner.Job.folder`).

## Options

| | |
| --- | --- |
| `--again` | Do it though it is done. Every piece it gives is asked for again |
| `--done` | An agent's step that has nothing to hand back is done. The same as an answer of `{}` |
| `--file PATH` | What a person handed over |
| `--note "..."` | Why, for the record's history |

## What it prints

<!-- church: busy -->
```console
$ churchkit start handout --date 2027-01-03 --title "Kept"
plan: 1 new, 0 updated
  2027-01-03-kept
$ churchkit do kept questions
  needs the passage, which the sermon does not have
Not ready.
[exit 1]
$ churchkit set kept passage "Jude 24-25"
2027-01-03-kept: passage set
$ churchkit do kept questions
  this one is the agent's. The job is written in /home/you/church/work/2027-01-03-kept/questions/job.md
Waiting.
$ echo '{"custom-questions": ["Who?"]}' > work/2027-01-03-kept/questions/answer.json
$ churchkit do kept questions
  custom-questions: ['Who?'] is too short.
Refused: the answer does not fit the task's contract. Nothing was saved.
[exit 1]
$ churchkit do kept questions --done
  questions: not found
  Not done: nothing came back for the questions, which this step is there to give. Put right what stopped it, then do the step again.
Failed.
[exit 1]
$ echo '{"custom-questions": ["Who?", "From what?"]}' > work/2027-01-03-kept/questions/answer.json
$ churchkit do kept questions
  questions: saved
Done.
$ churchkit do kept questions
  already done
  to do it again: churchkit do 2027-01-03-kept questions --again
Done.
$ churchkit do kept handout
  handout: saved
Done.
$ churchkit do kept approve
  a pause: Can this handout be printed?
  to ask the church, in the way it chose: churchkit ask "..."
  when it has happened: churchkit pass 2027-01-03-kept approve --by WHO
Waiting.
```

| Last line | Exit | |
| --- | --- | --- |
| `Done.` | 0 | Saved, or done already |
| `Waiting.` | 0 | For the agent's answer, a person's file, a yes, or something that has not come |
| `Refused: ...` | 1 | The answer does not fit. It is still there to correct |
| `Not ready.` | 1 | The reason stands above it |
| `Failed.` | 1 | The tool stopped, or a piece the step always gives did not come back |
| `Not done here.` | 1 | Another run is at it |

## Doing a step over

```console
$ churchkit do kept questions --again
  this one is the agent's. The job is written in /home/you/church/work/2027-01-03-kept/questions/job.md
  what was handed in before is kept as accepted-answer.json. To change it, copy it to answer.json and work on that
Waiting.
$ sed -n '/questions/p' data/progress/sermon/2027-01-03-kept.json
   "questions": {"again": "2026-12-28T15:12:00+00:00"},
   "handout": {"done": "2026-12-28T15:10:00+00:00", "tool": "custom-make-handout", "by": "tool", "showed": {"title": "1bbdbb2861", "passage": "2d2cdd983c", "custom-questions": "ef9e0a1e7c"}},
   "approve": {"waits_for": "a person", "asked": "2026-12-28T15:10:00+00:00", "asked_about": {"title": "1bbdbb2861", "passage": "2d2cdd983c", "speaker": "", "date": "49a797306c", "custom-handout": "3ac2cc680a", "custom-questions": "ef9e0a1e7c"}}
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ready   questions: Write the questions (the agent), again: asked to be done again
            churchkit do 2027-01-03-kept questions
  later   handout: Make the handout (code), after questions, being done again
  later   approve: Pause: Can this handout be printed? (a person), after handout
  later   hang-up: Hang it up (code), after approve
```

The step is open, and the pause that comes after it has to be passed again. What was made from the old answer (`handout`) is held back until the new one is in.

An `answer.json` that lies in the folder is taken as the new answer, whoever left it there and whenever.

## Twice, and broken off

A step that is done says so, and does nothing. Killed in the middle, the step is still ready, and whatever the tool had done outside the record stays done.

## What comes next

After the job is written: the job says it. After `Done.`: nothing is said; `churchkit next` or `churchkit go`.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A step that is not ready is not done (`runner._do`) | To do what the job says, with its material and nothing else | Whether it did |
| An answer that does not fit saves nothing (`runner.check_output`) | To write `null` for what it did not find | Whether an answer was made up |
| A person's piece is not replaced by an answer (`records.put` says "not changed, because a person gave what is there") | To use `--done` only when it is done | `--done` on a step that hands nothing back: it is taken at its word |
| An answer is noted as the agent's (`sources`) | | Whether the job had grown old before it was answered |

Belongs with: [`next`](next.md), [`go`](go.md), [`pass`](pass.md), [`use`](use.md).
