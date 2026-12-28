# `churchkit show`

Prints everything a record holds, who gave each part, where its steps stand, and its history.

## When to reach for it

To answer a question about one sermon, or before something is posted: is it out already? What to do next is shorter in `churchkit next`. Afterwards the agent knows what is written down. What is really there on YouTube or Facebook it does not know: this command asks nobody outside.

## What it does

`cli.cmd_show` goes through the pieces that the type has (`contracts/types/`), prints each that is there with its line from `sources`, then for a sermon where it plays and whether its page is public, then the steps as `churchkit next` has them, then `history`.

## Files

Read: the record, its progress, the flows. Written: `data/progress/`, since it prints a pause's question, and that puts it (`flows.put_question`, by way of `cli._next_lines`).

**So it is not only a look:** when something changed since a person was asked, `show` puts the question anew, and their late yes to the old one is then taken.

## What it prints

<!-- church: small -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit set kept custom-questions '["Who?", "From what?"]'
churchkit go -->
```console
$ churchkit show kept
2027-01-03-kept: Kept
  title         Kept   [person, plan, kit 0.12.0]
  date          2027-01-03   [person, plan, kit 0.12.0]
  custom-handout Kept


1. Who?
2. From what?   [tool, custom-make-handout, kit 0.12.0]
  custom-questions ["Who?", "From what?"]   [person, kit 0.12.0]
  plays from: nowhere yet
  on the website: not yet, not before someone says yes at 'approve'
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: churchkit set 2027-01-03-kept passage "..."
  ready   approve: a pause for a person. Can this handout be printed?
            when it has happened: churchkit pass 2027-01-03-kept approve --by WHO
  later   hang-up: Hang it up (code), after approve
  history:
    2026-12-28  made (person, plan), kit 0.12.0
$ churchkit set kept speaker "Pat Lee"
2027-01-03-kept: speaker set
  the question at 'approve' is out, and the speaker changed since it was put. It must be asked afresh, about what is there now. A yes to the old one does not count.
$ churchkit show kept > /dev/null
$ churchkit pass kept approve --by "the pastor"
2027-01-03-kept approve: passed
$ churchkit show latest | tail -4
  ready   hang-up: Hang it up (code)
            churchkit do 2027-01-03-kept hang-up
  history:
    2026-12-28  made (person, plan), kit 0.12.0
```

The speaker came after the question was put. `show` was run, its output thrown away, and the yes was taken.

`ID` is an id, a part of one that no other has, or `latest`. Another type is named with its own: `service/2026-12-27-morning`.

## Twice, and broken off

See above.

## What comes next

As `churchkit next`: the steps are printed in the same words.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What it prints is what the files say | To look at the place itself before posting | Whether a post it lists is still there |

Belongs with: [`next`](next.md), [`note`](note.md).
