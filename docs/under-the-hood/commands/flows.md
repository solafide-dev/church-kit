# `churchkit flows`

Lists the church's flows and whether each can run, writes their pages, and keeps, puts away or takes back one.

## When to reach for it

After a flow's file was changed: is it sound, and is each tool set up? And when a flow looks left over. To show the flows to a person, `churchkit map`. To change one, edit its file: no command does that.

## What it does

| | |
| --- | --- |
| `flows` | For each: `flows.problems` (is the file sound), `flows.unready` (is each tool set up), `flows.cautions` (sound, and perhaps not meant so), and how many records are on it. Then those that look left over (`overview.left_over_lines`) |
| `flows write` | Writes `flows/NAME.md` for each, and `flows/README.md` (`flows.write_pages`) |
| `flows keep NAME --by WHO` | Notes that it stays. It is not brought up again |
| `flows away NAME --by WHO` | Moves the file to `flows/put-away/`, when nothing is unfinished on it |
| `flows back NAME --by WHO` | Moves it back |
| `flows tidy NAME` | Takes the notes of steps that the flow no longer has out of the progress, into each record's history |

A flow looks left over (`overview._left_over`) when nothing is on it, it was not used or set up in the last 30 days, and it was never used, was used once, or another flow in use does all it does. One that brings sermons in is left out unless another does its job.

## Files

Read: `flows/*.toml`, every record. Written: as in the table, and `agent/flows.json` for keep, away and back.

## What it prints

<!-- church: busy -->
```console
$ churchkit flows | tail -n +7
copies               ready         A copy for the office  (0 sermons on it)
handout              ready         The handout for small groups  (0 sermons on it)
paper                ready         Is there paper?  (0 runs on it)
poster               ready         The poster in the hall  (0 sermons on it)
paper comes around by itself only if your own schedule starts it. Every Friday 09:00: churchkit run paper --again && churchkit next paper, and do what that says.
$ churchkit flows write
wrote flows/README.md
wrote flows/copies.md
wrote flows/handout.md
wrote flows/paper.md
wrote flows/poster.md
5 pages written.
$ churchkit flows write
Every page already matches its flow.
$ printf 'title = "Half a flow"\n[steps.a]\ntool = "nosuch"\nafter = ["b"]\n[steps.c]\ntool = "custom-hang-up"\n' > flows/half.toml
$ churchkit flows | grep -A5 "^half"
half                 has problems  Half a flow  (0 sermons on it)
    step 'a': comes after 'b', which is not a step in this flow.
    step 'a': names the tool 'nosuch', which does not exist. `churchkit tools` lists them.
    step 'c': custom-hang-up needs the handout (custom-handout), and no step before it gives that. Tools that give it: custom-make-handout. Or list it in 'ask' if a person gives it, or in 'expects' if a sermon already has it when it joins.
handout              ready         The handout for small groups  (0 sermons on it)
paper                ready         Is there paper?  (0 runs on it)
```

It ends with 0, also when a flow has problems. `churchkit check` ends with 1.

```console
$ churchkit start handout --date 2027-01-03 --title "Kept"
plan: 1 new, 0 updated
  2027-01-03-kept
$ churchkit flows away handout
This is the church's to say. Ask them, and then: churchkit flows away handout --by WHO
[exit 1]
$ churchkit flows away handout --by "the pastor"
Nothing was put away yet. 1 is not finished on handout:
  Kept (2027-01-03-kept), still to do: questions, handout, approve, hang-up
Tell the church what they are. Finish each, or take it off the flow (what was done, and any yes, stays in its history):
  churchkit leave handout 2027-01-03-kept
[exit 1]
$ churchkit flows away copies --by "the pastor"
copies is put away, by the word of the pastor. It is in flows/put-away/, nothing starts it, and what was done on it stays known. To take it back: churchkit flows back copies
If something starts it by the clock (your own schedule), take that out too.
$ churchkit join copies kept
flows: the flow 'copies' was put away. To take it back: churchkit flows back copies
[exit 1]
$ churchkit flows back copies --by "the pastor"
copies is back in flows/, as it was. That was the word of the pastor. What was taken off it before is not on it: `churchkit join copies SERMON` puts one on it.
$ cat agent/flows.json
{
 "copies": {
  "said": "keep",
  "by": "the pastor",
  "at": "2026-12-28T15:10:00+00:00"
 }
}
```

## A step that is gone

```console
$ sed -i 's/steps.plan/steps.begin/' flows/handout.toml; sed -n '4,5p' flows/handout.toml
[steps.begin]
tool = "plan"
$ churchkit check | grep note
note: No sermon is ready for the website yet. A sermon is shown once it has a title, a date, and somewhere to play or a transcript to read, and has been approved where its flow has a pause. `churchkit next` says what each one is waiting for. The website is still built, with a home page that says sermons will appear there.
warning: data/progress/sermon/2027-01-03-kept.json: notes a step 'plan' that the flow 'handout' no longer has. If it was taken out: churchkit flows tidy handout (what was done there, and any yes, stays in the history). If it only has another name now: give it its old one back, or it is done again.
$ churchkit flows tidy handout
2027-01-03-kept: plan is no longer noted as a step. What was done and said there is in its history (`churchkit show 2027-01-03-kept`).
$ churchkit flows tidy handout
Nothing is noted of a step that handout does not have.
```

## Twice, and broken off

Each can be run again. `write` writes only pages that changed.

## What comes next

For a flow that is left over, both commands are printed, with "Ask the church". For the rest nothing.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A flow with something unfinished on it is not put away (`overview.unfinished`) | To ask the church before keep, away and back | **Who `--by` names:** any text is taken |
| | To run it after each change to a flow | A flow with problems: it is said here and by `check`, and `go` stops at it |

Belongs with: [`map`](map.md), [`check`](check.md), [Looking after flows](../looking-after-flows.md).
