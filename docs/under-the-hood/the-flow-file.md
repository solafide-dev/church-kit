# The flow file

A flow is one file, `flows/NAME.toml`. This page has every key it may hold, how the order is worked out, and what is refused.

ChurchKit comes with no flow. `flows/examples/` holds examples, and nothing runs from there: `flows.every` reads `flows/*.toml` alone. The church here is made up, and so are its flows.

## A flow, whole

<!-- church: busy -->
```console
$ cat flows/poster.toml
title = "The poster in the hall"
expects = ["title", "custom-handout"]

[steps.photo]
tool = "custom-fetch-photo"

[steps.print]
tool = "custom-print"

[steps.fold]
tool = "custom-fold"

[steps.hang-up]
tool = "custom-hang-up"
$ cat flows/paper.toml
title = "Is there paper?"
on = "church"
every = "Friday 09:00"

[steps.look]
tool = "custom-look-in-the-cupboard"

[steps.buy]
pause = "Shall I buy paper?"
after = ["look"]
```

## The keys of a flow

| Key | What the code does with it (`flows.load`) |
| --- | --- |
| `title` | Required. The name people see |
| `about`, `starts` | Text for the flow's page and picture. No code acts on it |
| `on` | The type of record that goes through it: `sermon` when left out, `service`, `song`, `clip`, `custom-NAME`; or `church`, for no record |
| `ask` | Pieces a person is asked for. `churchkit next` prints them first |
| `expects` | Pieces a record has already when it comes. It only silences the check that a step's piece comes from somewhere |
| `[missing]` | Whom to ask for what is missing |
| `every` | Only with `on = "church"`: when it is due. It starts nothing |
| `ahead` | Only with `on = "clip"`: clips may go out before their sermon has its yes |
| `[steps.NAME]` | A step |

## The keys of a step

| Key | |
| --- | --- |
| `tool` | The tool that does it. A step has this or `pause`, and never both |
| `pause` | The question, as it is put to a person |
| `after` | The steps that have to be done first |
| `needs` | Pieces this church insists on, beside those the task cannot do without |
| `gives` | Of the pieces the task can give, only these |
| `with` | Settings for this step, over those in `config/TOOL.toml` |
| `what`, `to` | Only with the tool `send` |
| `who`, `yes`, `in_turn`, `no_answer` | Only on a pause: whom it asks, how many, and what comes when nobody answers. `who = "agent"` asks nobody |
| `only_when_named` | Only on a step that posts: it posts only for a record whose `goes_to` names the place |
| `says` | Its few words in a picture |
| `note` | Text for the agent and the page |

Any other key is a problem, and a flow with a problem does not run.

## Order

Steps are not done in the order they stand in the file. `after` says what comes first; where it is left out, `flows._work_out_after` fills it in: a step that needs a piece comes after the step that gives it. A piece in `ask` or `expects` is not waited for by step, since a person
may give it at any time. A step that nothing holds comes after the one that begins the record.

```console
$ cat > flows/ways.toml <<'END'
title = "Written in the wrong order"
ask = ["title", "passage"]

[steps.begin]
tool = "plan"

[steps.sheet]
tool = "custom-make-handout"

[steps.questions]
tool = "custom-write-questions"

[steps.look]
pause = "Is it right?"
after = "sheet"
END
$ churchkit start ways --date 2027-01-03 --title "Kept"
plan: 1 new, 0 updated
  2027-01-03-kept
$ churchkit next kept
2027-01-03-kept  (flow: ways)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: questions waits for it. churchkit set 2027-01-03-kept passage "..."
  blocked questions: Write the questions: needs the passage, which the sermon does not have
  later   sheet: Make the handout (code), after questions
  later   look: Pause: Is it right? (a person), after sheet
```

`sheet` needs the questions, so it comes after `questions`, though it stands above it.

```mermaid
flowchart TD
  B["begin<br/>gives the record"] --> Q["questions<br/>needs title, passage"]
  Q -- "worked out" --> S["sheet<br/>needs the questions"]
  S -- "written: after" --> L{{"look<br/>a pause"}}
```

A pause has no pieces, so its `after` is never worked out, and has to be written. The same holds for a step that has to wait for a pause: **a step that posts and has no `after` does not wait for any yes.** That is no problem to the kit; `churchkit flows` says it under "look at this" (`flows.cautions`), and only for
steps of the kit's own that post, send or save.

## What is refused

```console
$ printf 'title = "Odd"\ncolour = "blue"\n[steps.begin]\ntool = "plan"\nwhen = "Sunday"\n[steps.B]\npause = "B?"\ntool = "plan"\n' > flows/odd.toml
$ churchkit flows | grep -A4 "^odd"
odd                  has problems  Odd  (0 sermons on it)
    unknown key 'colour'. A flow has title, about, on, every, starts, expects, ask, ahead, [missing] and [steps.<id>].
    step 'begin': unknown key 'when'. A step has tool or pause, after, needs, gives, with, only_when_named, says and note; a pause also who, yes, in_turn and no_answer.
    step 'B': a step's id is lower case words joined by hyphens.
    step 'B': needs either 'tool' or 'pause', and not both.
$ printf 'title = "Round"\n[steps.begin]\ntool = "plan"\n[steps.a]\npause = "A?"\nafter = ["b"]\n[steps.b]\npause = "B?"\nafter = ["a"]\n' > flows/round.toml
$ churchkit flows | grep -A1 "^round"
round                has problems  Round  (0 sermons on it)
    its steps go round in a loop: some step comes after itself.
```

`flows.problems` also looks whether each tool is there and works on this type, whether `with` has only settings the tool has, whether `gives` names pieces the task can give, and whether some step before it gives each piece a step needs.

## Which version counts

With nobody written down, the file counts as it stands. In a church with people, a changed file does **not** count until somebody who may has said yes: `agreed.flows_in_force` puts the last version that was agreed to in its place, and a new flow does nothing (`agreed.stops`). The file on the disk and
the flow that runs can then be two things. `churchkit agree` shows the difference.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| An unknown key, tool, piece or setting is found (`flows.problems`) | To show a change to a person first | **Whether a pause stands before what goes out.** For the kit's own tools it is a caution, for the church's own not even that |
| A step cannot come after itself | To put what is meant for it in `note`, and not in the question | Whether `about` and `note` say what the steps do |
| With people: a change waits for its yes (`agreed.flows_in_force`) | To run `churchkit flows` after a change | With nobody written down: who changed the file, and whether anybody agreed |
