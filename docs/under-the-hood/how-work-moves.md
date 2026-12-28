# How work moves

What starts ChurchKit, what it does from `churchkit start` to a finished flow, where it stops, and who has to go on from there.

The church on this page is made up, and so is its flow, `handout`: it is an example, and no part of ChurchKit. Its steps are one of each kind: a person's, an agent's, a
program's, a pause, and a program that puts something out.

<!-- church: busy -->
```console
$ cat flows/handout.toml
title = "The handout for small groups"
ask = ["title", "passage"]

[steps.plan]
tool = "plan"

[steps.questions]
tool = "custom-write-questions"

[steps.handout]
tool = "custom-make-handout"

[steps.approve]
pause = "Can this handout be printed?"
after = ["handout"]

[steps.hang-up]
tool = "custom-hang-up"
after = ["approve"]
```

## While nothing runs

ChurchKit is then a folder of files. No process of it is running, nothing listens on a port, and no timer is set. A command starts, reads the files, does something, writes files, prints, and ends. The
threads and programs it starts (`ffmpeg`, a drawing process) belong to that one command.

So something outside has to start every command:

| What starts it | Who sets that up | Where it is kept | What ChurchKit knows of it |
| --- | --- | --- | --- |
| A person writes to the agent, and the agent runs a command | Nobody | In the agent's product | Nothing |
| The agent's own schedule | The agent, in its product | In the agent's product, outside the church's folder | Nothing. `overview.schedule` writes the line that the agent is to set, and no code checks that it was set. For a flow with `every`, `overview.due` compares the last run with the clock and `churchkit next` says that it is late, but only when something runs `churchkit next` |
| A timer on a computer (cron, Task Scheduler) | A person or an agent | On that computer | Nothing |
| GitHub | `.github/workflows/site.yml`, which comes with ChurchKit | In the church's repository | It runs when a push to `main` changes one of the paths it lists, or by hand. It has no clock. It checks the data, makes the website and sends it. It does no step of a flow |

## The loop

```mermaid
flowchart TD
  A["Something wakes the agent"] --> B["It runs a command"]
  B --> C["ChurchKit reads files,<br/>works, writes files"]
  C --> D["It prints, and ends"]
  D --> E{"Does the agent<br/>run another?"}
  E -- yes --> B
  E -- no --> F["Nothing happens<br/>until it is woken"]
  F --> A
```

The turn goes back to the agent by one thing alone: the text that the command printed. ChurchKit cannot call an agent, and it cannot tell whether one is there.

## The files

```mermaid
flowchart TD
  F["The flow<br/>flows/"] -- read --> K(["a command"])
  K <-- read, written --> R["The record<br/>data/sermons/"]
  K <-- read, written --> P["Its progress<br/>data/progress/"]
  P ~~~ W
  K <-- job, answer --> W["The step's folder<br/>work/ID/STEP/"]
```

| File | What it holds | Saved to GitHub by `churchkit save` |
| --- | --- | --- |
| `flows/NAME.toml` | The steps, and what each waits for. A command never writes a sermon's state here | Yes |
| `data/sermons/ID.json` | The sermon's pieces (title, passage), who gave each (`sources`), and its `history` | Yes |
| `data/progress/sermon/ID.json` | For each flow it is on: the steps that are done, the question that is out. Removed when the last flow is finished | Yes |
| `work/ID/STEP/` | The agent's job and its answer | No: `work/` stays on the machine |
| `work/_kit/locks/` | One file for each lock. A file that is there means nothing: the lock is the operating system's | No |

A record of another type stands in its own folder: `data/services/`, `data/clips/`, `data/custom-NAME/`.

## 1. `start` makes a record

`written` and `opened` are two commands made for these pages. The first lists the files that were made (+), changed (~) or removed (-) since it was last asked. The second lists the church's files that
the last command read.

```console
$ churchkit start handout --date 2027-01-03 --title "Kept from Falling"
plan: 1 new, 0 updated
  2027-01-03-kept-from-falling
$ written
+ data/progress/sermon/2027-01-03-kept-from-falling.json
+ data/sermons/2027-01-03-kept-from-falling.json
  work/_kit/locks/ (lock files)
$ cat data/progress/sermon/2027-01-03-kept-from-falling.json
{
 "for": "sermon/2027-01-03-kept-from-falling",
 "flows": {
  "handout": {
   "plan": {"done": "2026-12-28T15:01:00+00:00", "tool": "plan", "by": "tool"}
  }
 }
}
```

`cli.cmd_start` finds the flow's first step whose task has the scope `start` (`runner.start_step`). `runner.start` runs its tool, `runner.check_output` holds what came back to the task's contract, and
`runner._take_in` writes the record. The step that began it is noted as done.

**It prints the new id and nothing else.** Which step comes next is not said.

## 2. `next` works out what is ready

```console
$ churchkit next kept
2027-01-03-kept-from-falling  (flow: handout)
  ask     For the sermon "Kept from Falling" on Sunday 3 January, please send the passage.
            passage: questions waits for it. churchkit set 2027-01-03-kept-from-falling passage "..."
  blocked questions: Write the questions: needs the passage, which the sermon does not have
  later   handout: Make the handout (code), after questions
  later   approve: Pause: Can this handout be printed? (a person), after handout
  later   hang-up: Hang it up (code), after approve
$ opened
./  pyproject.toml
agent/  kit-version
custom/pieces/  handout.json, questions.json
custom/tasks/  copy.json, fetch-photo.json, fold.json, hang-up.json, look-in-the-cupboard.json, make-handout.json and 2 more
custom/tools/copy/  tool.toml
custom/tools/fetch-photo/  tool.toml
custom/tools/fold/  tool.toml
custom/tools/hang-up/  tool.toml
custom/tools/look-in-the-cupboard/  tool.toml
custom/tools/make-handout/  tool.toml
custom/tools/print/  tool.toml
custom/tools/write-questions/  tool.toml
data/  kit.json
data/progress/sermon/  2027-01-03-kept-from-falling.json
data/sermons/  2027-01-03-kept-from-falling.json
flows/  copies.toml, handout.toml, paper.toml, poster.toml
work/_kit/  newer.json
```

Nothing is stored about what is ready. `flows.state` works it out from three files each time: the flow, the record and its progress. It goes through the steps in the order of their `after` (`flows.order`), and
the first line that fits decides. After that a church with people has two more reasons to hold a step back: a new flow that nobody has agreed to (`agreed.stops`), and a post that would go out past a question
that waits (`flows.goes_out_unasked`).

| `flows.state` asks, in this order | The step is | `next` prints |
| --- | --- | --- |
| Is it noted as done, and is everything it showed still the same? | `done` | nothing |
| Is it a pause? Then only: is each step it comes `after` done? | `ready` or `waiting` | `ready` or `later` |
| Is what it always gives there already? (not where an earlier step of the flow gives the same piece) | `skipped` | nothing |
| Is a step that it comes `after` not done, or being done again? | `waiting` | `later` |
| Is a piece it needs not there? | `blocked` | `blocked` |
| Is its tool not set up: a program, a key, a setting? | `blocked` | `blocked` |
| Is there a day for it, and is it not that day? | `waiting` | `later`, or `missed` |
| Otherwise | `ready` | `ready` |

```mermaid
stateDiagram-v2
  [*] --> waiting
  waiting --> blocked: what it comes after is done
  waiting --> ready: and all it needs is there
  blocked --> ready: the piece comes
  ready --> done: its result is saved
  waiting --> skipped: what it gives is there
  done --> ready: something it showed changed
  done --> [*]: the flow is finished
```

A step names what it needs in two ways. `after` is written in the flow, or worked out by `flows._work_out_after` from which step gives the piece. The pieces it cannot do without are in its task's
contract, and in `needs` on the step.

## 3. A person's word, and `go`

```console
$ churchkit set kept passage "Jude 24-25"
2027-01-03-kept-from-falling: passage set
$ churchkit go

ran 0 steps
waiting:
  2027-01-03-kept-from-falling  questions: the agent
$ written
~ data/sermons/2027-01-03-kept-from-falling.json
+ work/_kit/newer.json
```

`set` opened a step here (`questions` was blocked, and is ready now), and does not say so. It speaks up only when a step that was done is open again.

`go` (`cli._go`, `runner.go`) does every step that is `ready` and that code can do, on every sermon of every flow, until none is left. `flows.doer` says whose a step is: `code`, the agent's, or a
person's. It stops at:

- a step that is the agent's or a person's, and a pause;
- a step that failed, for the rest of this run;
- a post in a place where the church has not confirmed a trial (`runner.awaiting_trial`);
- a step that was done three times in this run because others keep changing what it shows.

It lists what is `ready` or `blocked` and was not done. What is only `waiting` for an earlier step it leaves out.

## 4. A step that is the agent's

```console
$ churchkit do kept questions
  this one is the agent's. The job is written in /home/you/church/work/2027-01-03-kept-from-falling/questions/job.md
Waiting.
$ cat work/2027-01-03-kept-from-falling/questions/job.md
# Write the questions: Kept from Falling

Write your answer, and nothing else, to the file `answer.json` in this folder. Then run `churchkit do 2027-01-03-kept-from-falling questions` so the kit can check it and save it.

## What to do

Write two to five questions on this passage for a small group at Grace Chapel. Use only what the passage says.

## What to hand back

A JSON object with these keys. Use `null` for anything you could not find or do; never guess.

- `custom-questions`: Questions for small groups to talk over after hearing the sermon.
  Shape: `{"type": "array", "items": {"type": "string", "minLength": 1}, "minItems": 2}`

## The material

### Title

Kept from Falling

### Passage

Jude 24-25
```

`runner.write_job` writes that file, and nothing else happens: no record is changed, and nobody is called. What the tool's author wrote is under "What to do". The shape comes from the contract of each piece.

The agent writes `answer.json` beside it and runs the same command again. `runner.read_answer` finds the file, and `runner.accept` holds it to the contract before a word of it is saved. An answer that does not fit:

```console
$ echo '{"custom-questions": ["Who keeps us?"], "mood": "glad"}' > work/2027-01-03-kept-from-falling/questions/answer.json
$ churchkit do kept questions
  custom-questions: ['Who keeps us?'] is too short.
  'mood' is not something 'Write the questions' gives. It gives: custom-questions.
Refused: the answer does not fit the task's contract. Nothing was saved.
[exit 1]
```

And one that does:

```console
$ echo '{"custom-questions": ["Who keeps us?", "From what?"]}' > work/2027-01-03-kept-from-falling/questions/answer.json
$ churchkit do kept questions
  questions: saved
Done.
$ written
~ data/progress/sermon/2027-01-03-kept-from-falling.json
~ data/sermons/2027-01-03-kept-from-falling.json
+ work/2027-01-03-kept-from-falling/questions/accepted-answer.json
+ work/2027-01-03-kept-from-falling/questions/job.md
+ work/2027-01-03-kept-from-falling/questions/showed.json
  work/_kit/locks/ (lock files)
$ ls work/2027-01-03-kept-from-falling/questions
accepted-answer.json
job.md
showed.json
```

The answer is renamed once it is taken, so that a later run asks afresh. `runner.check_output` looks at names and shapes. Whether the questions are any good, or come from the passage at all, no code looks at.

**It prints `Done.` and nothing else.** The next step is ready, and is not named.

## 5. A pause

```console
$ churchkit go
2027-01-03-kept-from-falling: Make the handout
  handout: saved

ran 1 steps
waiting:
  2027-01-03-kept-from-falling  approve: a person (`churchkit next 2027-01-03-kept-from-falling` says what to ask them)
$ churchkit next kept
2027-01-03-kept-from-falling  (flow: handout)
  ready   approve: a pause for a person. Can this handout be printed?
            when it has happened: churchkit pass 2027-01-03-kept-from-falling approve --by WHO
  later   hang-up: Hang it up (code), after approve
$ sed -n '/approve/p' data/progress/sermon/2027-01-03-kept-from-falling.json
   "approve": {"waits_for": "a person", "asked": "2026-12-28T15:17:00+00:00", "asked_about": {"title": "e37a658195", "passage": "2d2cdd983c", "speaker": "", "date": "49a797306c", "custom-handout": "bf784cd1b5", "custom-questions": "84c31009c1"}}
```

When a pause becomes ready, `flows.note_waiting` keeps a digest of everything the question is about, under `asked_about`. Nobody is asked by that: the agent has to do it. `churchkit pass` writes the yes down:

```console
$ churchkit pass kept approve --by "somebody"
2027-01-03-kept-from-falling approve: passed
$ churchkit set kept title "Kept"
2027-01-03-kept-from-falling: title set
  to be done again: handout. `churchkit go` does what code can; `churchkit next` says the rest.
  to be asked again, since what was approved has changed: approve. The yes that was given does not count for it.
$ churchkit pass kept approve --by "somebody"
2027-01-03-kept-from-falling approve: not reached yet: after handout, being done again, so it needs passing again
[exit 1]
```

A yes is to what was there. When a digest no longer matches, the pause is open again (`flows.changed`), and `runner.pass_pause` refuses a yes until the question was put anew.

**In this church nobody is written down, so any name is taken,** also one that nobody has. Where the church has people, `pass` is refused for a pause that says whom it asks, and `churchkit answer` holds the name and
the way to what is written down. Even then the answer is typed in by the agent. ChurchKit sees no message, and cannot tell a yes from an invented one.

## 6. Finished

```console
$ churchkit go
2027-01-03-kept-from-falling: Make the handout
  handout: saved

ran 1 steps
waiting:
  2027-01-03-kept-from-falling  approve: a person. It was passed before, and the title and handout changed since. That yes does not count: ask again. (`churchkit next 2027-01-03-kept-from-falling` says what to ask them)
$ churchkit next kept
2027-01-03-kept-from-falling  (flow: handout)
  ready   approve: a pause for a person. Can this handout be printed?
            It was passed before, and the title and handout changed since. That yes does not count: ask again.
            when it has happened: churchkit pass 2027-01-03-kept-from-falling approve --by WHO
  later   hang-up: Hang it up (code), after approve
$ churchkit pass kept approve --by "somebody"
2027-01-03-kept-from-falling approve: passed
$ churchkit go
2027-01-03-kept-from-falling: Hang it up
  written to work/board/2027-01-03-kept-from-falling.txt

ran 1 steps
$ written
- data/progress/sermon/2027-01-03-kept-from-falling.json
~ data/sermons/2027-01-03-kept-from-falling.json
+ work/2027-01-03-kept-from-falling/work.json
+ work/board/2027-01-03-kept-from-falling.txt
  work/_kit/locks/ (lock files)
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
$ sed -n '/"history"/,$p' data/sermons/2027-01-03-kept-from-falling.json
 "history": [
  {"at": "2026-12-28T15:01:00+00:00", "kit": "0.12.0", "what": "made", "by": "person", "tool": "plan"},
  {"at": "2026-12-28T15:26:00+00:00", "kit": "0.12.0", "what": "finished", "flow": "handout", "approved": [{"step": "approve", "by": "somebody", "at": "2026-12-28T15:25:00+00:00"}], "steps": ["plan", "questions", "handout", "approve", "hang-up"]}
 ]
}
```

`flows.close` looks after each step whether anything is left. When nothing is, it writes one line into the record's `history` with who said yes and when, and takes the flow out of the progress. The file goes with the last flow. This
machine keeps a copy in `work/ID/work.json` (`flows.LAST`).

**No command says that the flow is finished.** `go` prints how many steps it ran.

## When it breaks off

The church here has two more flows. The steps of `poster` go wrong in three ways: one waits for something, one stops with a reason, and one has a mistake in its code.

```console
$ churchkit join poster kept
1 sermon is now on the flow 'poster'.
$ churchkit go --flow poster
2027-01-03-kept-from-falling: Fetch the photo
  not yet: nobody has sent the photo
2027-01-03-kept-from-falling: Print the poster
  The printer is off.
2027-01-03-kept-from-falling: Fold the poster
  KeyError: 'paper'
  Traceback (most recent call last):
  File "/home/you/church/kit/runner.py", line 754, in _do
    output = module.run_all(job) if task.scope == "collection" else module.run(job)
                                                                    ^^^^^^^^^^^^^^^
  File "/home/you/church/custom/tools/fold/tool.py", line 5, in run
    return {"custom-handout": job.settings["paper"]}
                              ~~~~~~~~~~~~^^^^^^^^^
KeyError: 'paper'

2027-01-03-kept-from-falling: Hang it up
  written to work/board/2027-01-03-kept-from-falling.txt

ran 1 steps, 2 did not finish
waiting:
  2027-01-03-kept-from-falling  photo: not yet: nobody has sent the photo
  2027-01-03-kept-from-falling  print: code (it did not finish)
  2027-01-03-kept-from-falling  fold: code (it did not finish)
[exit 1]
$ churchkit next kept
2027-01-03-kept-from-falling  (flow: poster)
  later   photo: Fetch the photo (code), not yet: nobody has sent the photo
  ready   print: Print the poster (code)
            churchkit do 2027-01-03-kept-from-falling print
  ready   fold: Fold the poster (code)
            churchkit do 2027-01-03-kept-from-falling fold
```

Only the first is remembered: `NotYet` is kept in the progress. That a step **failed**, and why, is printed once and written nowhere. The next agent sees `ready`, and not that it failed before.

Now a step that is killed in the middle. `copy` writes a line, works for three seconds, and writes another:

```console
$ churchkit join copies kept
2027-01-03-kept-from-falling: still on poster as well. To take it off: churchkit leave poster 2027-01-03-kept-from-falling
1 sermon is now on the flow 'copies'.
$ timeout -s KILL 2 churchkit go --flow copies
2027-01-03-kept-from-falling: Copy it out
Killed
[exit 137]
$ cat work/copies.txt
begun
$ churchkit next kept | grep -A1 copy
  ready   copy: Copy it out (code)
            churchkit do 2027-01-03-kept-from-falling copy
$ churchkit go --flow copies
2027-01-03-kept-from-falling: Copy it out

ran 1 steps
$ cat work/copies.txt
begun
begun
ended
```

It is simply ready again, and is done again from the beginning. The lock went with the process. A step is noted as done only after its result is saved, so:

| It ends | What is left | What happens next |
| --- | --- | --- |
| Before the tool is done | Whatever the tool did outside the record | The step is done again, whole. A tool that sends something sends it twice, unless it looks first |
| After `answer.json` is written, before it is handed in | The answer | Any agent on this machine that runs `churchkit do` hands it in |
| Between writing the record and its progress (`records.save` writes the record first) | The piece, without the note | The step is skipped, since what it gives is there. A step that gives nothing is done again |
| After `job.md` is written, and then a title or a passage changes | The old job, with the old words in it | An answer to it is still taken. The step is open again at once only if its task lists that piece under `shows`; a church's own task that lists none keeps the old answer, and nothing says so |
| While the agent is asking somebody | Only what was written down of it with `churchkit asked` | The next agent may ask again |

Each file is written whole or not at all: into a temporary one, which then takes its place (`records._write`).

**Another agent goes on** from `data/` alone: `churchkit next` tells it the same as the first. What it does not have is what stood only in the first one's chat, and, on another machine, everything in `work/`: jobs, answers that
were not handed in, recordings.

**Two at the same time**, on one machine, do not do the same step twice: `runner.do` takes a lock on the sermon and the step (`locks.take`), and the second is told that it is being done. Two machines do not know of each other.

## What each command prints, and whether that is enough

| Command | It says | Does the agent know its next command from that? |
| --- | --- | --- |
| `start` | The new id | No. `churchkit next ID` is not named |
| `next` | Each step that is not done, with the command under each that is ready | Yes |
| `go` | What it ran, and what waits for whom | In part. For a pause it names `churchkit next ID`. For the agent's own step it says "the agent", and no command. It does not say when a flow is finished |
| `do`, the agent's step | Where the job is | Yes: the job names the command |
| `do`, done | What was saved, and `Done.` | No |
| `do`, not ready | Why | In part |
| `set` | What was set, and what is to be done again because of it | Only where something was undone. Not when it opened a step |
| `pass` | `passed` | No. What the yes set free waits until somebody runs `churchkit go` |

After every one of them `churchkit next` has the answer. That an agent runs it is a habit it has to bring along.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A step is done only when all it comes after is done and what it needs is there (`flows.state`, `runner._do`) | To run anything at all, and to go on after a command | Whether the agent ever comes back |
| An answer has the names and shapes of its contract, or nothing is saved (`runner.check_output`) | To do the job as it is described, with nothing but the material in it (`job.md`) | Whether an answer is true, or good, or from the material |
| What a person gave is not replaced by a tool or an agent (`records.put`) | To say truly that a person gave it: `churchkit set` writes down a person's word, whoever types it | Who typed it |
| A yes stops counting when what was approved changes (`flows.changed`) | To ask the person, to show them what is there, and to write down what they said | Whether anybody was asked. With nobody written down: whether the name is anybody's |
| Two commands on one machine do not do the same step at once (`locks.take`) | To let only one machine post | Two machines, or two copies of the folder |
| A step that broke off is not noted as done | To tell the next one what failed, and why | What a step did outside before it broke off |
