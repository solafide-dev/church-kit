# `churchkit set`

Writes a person's word for one piece of a record: a title, a passage, a day to go out.

## When to reach for it

When a person gave something, or corrected it. What an agent worked out as its own step goes in by `churchkit do`, and is noted as the agent's. To take a piece off, so that a tool fills it again, `churchkit unset`. A remark that is no piece: `churchkit note`.
Afterwards the agent knows that it is saved, and which steps that were done are open again because of it.

## What it does

`cli._set`, and `cli._set_on_a_thing` for what is no sermon:

1. Where the church's table says who may correct (`correct` in `config/who-may.toml`), it wants `--by`, and refuses somebody who may not (`cli._whose_word`).
2. It reads the value as JSON, or as text where that fails, and holds it to the piece's shape (`contracts.validate`).
3. `records.put` writes it as given by a person. No tool and no agent replaces it after that.
4. It compares each step's state before and after, and says which that were done are open again (`cli._say_what_follows`).

`public`, `hidden` and `note` are no pieces and are taken all the same. `sermon_bounds` on a recording that is cut opens the cut again. `goes_out` and `goes_to` are read as words ("monday", "not facebook").

## Files

Read: the record, its progress, the flows. Written: `data/sermons/ID.json` with the piece, its line in `sources`, and, when the flow is finished or `--note` is given, a line in `history` with what it was; `data/progress/sermon/ID.json` for a piece that is kept there
(a recording, words for a post). A picture is copied in, a recording into `work/ID/`.

## Options

| | |
| --- | --- |
| `--note "..."` | Why. Kept in the history |
| `--by WHO` | Whose word it is. Needed where `correct` names somebody |
| `--way`, `--words` | Only with `public true`, where that settles something that waits for an answer |
| `--further` | Only with `sermon_bounds`: trim what is cut already |

## What it prints

<!-- church: small -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit set kept custom-questions '["Who?", "From what?"]' -->
```console
$ churchkit set kept passage "Jude 24-25"
2027-01-03-kept: passage set
$ sed -n '/passage/p' data/sermons/2027-01-03-kept.json
 "passage": "Jude 24-25",
  "passage": {"by": "person", "at": "2026-12-28T15:02:00+00:00", "kit": "0.12.0"}
$ churchkit go
2027-01-03-kept: Make the handout
  handout: saved

ran 1 steps
waiting:
  2027-01-03-kept  approve: a person (`churchkit next 2027-01-03-kept` says what to ask them)
$ churchkit pass kept approve --by "the pastor"
2027-01-03-kept approve: passed
$ churchkit set kept title "Kept from Falling" --note "The pastor changed it"
2027-01-03-kept: title set
  to be done again: handout. `churchkit go` does what code can; `churchkit next` says the rest.
  to be asked again, since what was approved has changed: approve. The yes that was given does not count for it.
$ churchkit set kept title "Kept from Falling"
2027-01-03-kept: title same
$ churchkit set kept passage "the whole Bible"
passage is not read as a Scripture reference: 'the whole Bible' does not begin with a book of the Bible the kit knows.
[exit 1]
$ churchkit set kept mood glad
'mood' is not a piece that can be set. `churchkit pieces` lists them.
[exit 1]
$ churchkit set kept custom-questions '["One"]'
custom-questions: ['One'] is too short.
[exit 1]
```

It ends with 1 when it refuses, and nothing is saved. That a step became ready by it, it does not say: here `passage` was the last thing `handout` waited for, and nothing told of it.

After the flow is finished, a change opens nothing. It says once what still shows the old:

```console
$ churchkit go > /dev/null; churchkit next kept > /dev/null
$ churchkit pass kept approve --by "the pastor"
2027-01-03-kept approve: passed
$ churchkit go
2027-01-03-kept: Hang it up
  written to work/board/2027-01-03-kept.txt

ran 1 steps
$ churchkit set kept title "Never Falling"
2027-01-03-kept: title set
  handout is as it was: the title changed since it was made. This one has finished its flow, so nothing is done again by itself. To make it again: churchkit do 2027-01-03-kept handout --again
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
```

## Twice, and broken off

Twice is `same`. The record is written before its progress.

## What comes next

`churchkit go`, whether or not it says so.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The value has the piece's shape (`contracts.validate`) | To set only what a person gave | **Who typed it.** An agent's own guess, set this way, stands as a person's word, and no tool corrects it |
| A tool or an agent's answer does not replace it (`records.put`) | To give the reason with `--note` | Whether the reason is true |
| What was made from the old one is open again, and a yes to it does not count (`flows.state`) | To put right by hand what is posted already | Whether that was done |
| With `correct` in the table: that `--by` names somebody who may | To name the person who really said it | Whether they did |

Belongs with: [`unset`](unset.md), [`go`](go.md), [`show`](show.md).
