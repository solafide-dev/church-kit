# Looking after flows

What happens to records that are under way when a flow is changed, how a flow is found to be left over, and what putting it away does.

## Changing a flow with sermons on it

There are no versions of a flow in the progress: a record's notes name steps, and the flow is whatever the file says now (in a church with people: what was agreed to last). So a change holds at once for every record that has not finished.

| The change | A record under way | A record that has finished |
| --- | --- | --- |
| A step is put in | Has to do it | Stays finished |
| A pause is put in, after things that are done | Is not asked, once everything else is done (`flows._through`) | Stays finished |
| A step is taken out | Its note stays, unused, until `churchkit flows tidy` | - |
| **A step gets another name** | **It is a new step, and is done again.** The old note stays | - |
| `with` or a setting changes | A step that is done stays done, but for a bulletin or slides | - |

<!-- church: small -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit set kept custom-questions '["Who?", "From what?"]'
churchkit go
churchkit pass kept approve --by "the pastor" -->
```console
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: churchkit set 2027-01-03-kept passage "..."
  ready   hang-up: Hang it up (code)
            churchkit do 2027-01-03-kept hang-up
$ sed -i 's/steps.approve/steps.yes/; s/after = \["approve"\]/after = ["yes"]/' flows/handout.toml
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: churchkit set 2027-01-03-kept passage "..."
  ready   yes: a pause for a person. Can this handout be printed?
            when it has happened: churchkit pass 2027-01-03-kept yes --by WHO
  later   hang-up: Hang it up (code), after yes
$ churchkit check | grep "notes a step" | cut -c1-200
warning: data/progress/sermon/2027-01-03-kept.json: notes a step 'approve' that the flow 'handout' no longer has. If it was taken out: churchkit flows tidy handout (what was done there, and any yes,
```

The pause was passed. Under its new name nobody has passed it, and the yes is asked for again. For a step that hands nothing back, such as `hang-up`, another name means that it is done a second time.

```console
$ sed -i 's/steps.yes/steps.approve/; s/after = \["yes"\]/after = ["approve"]/' flows/handout.toml
$ churchkit go
2027-01-03-kept: Hang it up
  written to work/board/2027-01-03-kept.txt

ran 1 steps
$ sed -i 's/steps.hang-up/steps.board/' flows/handout.toml
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
```

This one had finished before the change, so it stays finished.

## Showing a change first

`churchkit map FLOW --to DRAFT.toml` compares two files and draws both (`difference.between`). It changes nothing. That a person saw the picture is not recorded, and `churchkit agree` does not ask for it.

## Left over

`overview._left_over` looks at each flow, whenever `churchkit flows`, `churchkit map` or a page is written. It has to have nothing on it. Then:

```mermaid
flowchart TD
  A{"used, or its file saved,<br/>in the last 30 days?"} -- no --> B{"does it bring<br/>sermons in?"}
  A -- "yes, but all in one go, and<br/>another flow does more" --> L
  A -- yes --> K["left alone"]
  B -- "yes, and no other<br/>flow does its job" --> K
  B -- no --> C{"never used, used once, or<br/>done whole by another?"}
  C -- yes --> L["named, with the reason"]
  C -- no --> K
```

It only says so. `churchkit flows keep` notes the answer in `agent/flows.json`, and it is not named again. How long the file is there is asked of git: in a folder with no git history, a flow that was never used is left alone.

## Put away

`churchkit flows away` moves the file to `flows/put-away/`. No code reads that folder but `churchkit flows back`. It is refused while something is unfinished on the flow. A line on the agent's own schedule that starts it stays there, and fails from then on.

Deleting the file by hand is something else: records on it stay on a flow that is not there. With nobody written down, `churchkit next` then passes over them in silence:

```console
$ churchkit start handout --date 2027-01-10 --title "Hope"
plan: 1 new, 0 updated
  2027-01-10-hope
$ mkdir -p ../aside && mv flows/handout.toml ../aside/
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
$ churchkit next hope
flows: there is no flow named 'handout'. This church's flows: none yet.
[exit 1]
$ churchkit check | tail -3 | cut -c1-260
note: No sermon is ready for the website yet. A sermon is shown once it has a title, a date, and somewhere to play or a transcript to read, and has been approved where its flow has a pause. `churchkit next` says what each one is waiting for. The website is s
warning: data/progress/sermon/2027-01-10-hope.json: is on the flow 'handout', which is not in flows/. To take it off: churchkit leave handout 2027-01-10-hope
checked 2 sermons (0 on the website), 0 transcripts, 0 flows, 51 tools: 0 errors, 1 warnings
```

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A record that has finished is not reached by a change (`flows.closed`) | Not to rename a step | **That a step was renamed.** It looks like one that went and one that came |
| A flow with something unfinished on it is not put away | To ask the church before `keep` and `away` | Who `--by` names |
| Every difference between two files is listed (`difference.between`) | To show the picture before the change | Whether anybody saw it |
