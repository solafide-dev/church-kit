# `churchkit unset`

Takes a piece off a record, with the note of who gave it, so that a tool can give it again.

## When to reach for it

When something is there that should be made afresh, or that a person gave and a tool is to give after all. To put another in its place, `churchkit set` is enough. To do a step over and keep what is there until the new one comes, `churchkit do ID STEP --again`. It takes
nothing down anywhere: `posts.youtube` removes the note of a post, and not the post.

## What it does

`cli._unset` takes the piece off (`records.take_off`), then `flows.reopen` opens the step that gave it, and after it each step that made a **file** from it. A text that was written from it, such as a summary from a transcript, is left. A step that posts is never opened.

For a piece with several parts one is named: `media.ID`, `posts.PLACE`, `wording.PLACE`. `sermon_bounds`, while a new cut waits for its yes, takes the change back in place of the piece.

## Files

Read: the record, its progress, the flows. Written: `data/sermons/ID.json`, `data/progress/sermon/ID.json`. The file of a transcript or a picture in `data/` is not named any more.

## Options

`--note "..."`: why. `--by WHO`: as with [`set`](set.md).

## What it prints

<!-- church: small -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit set kept custom-questions '["Who?", "From what?"]'
churchkit go -->
```console
$ churchkit unset kept custom-handout
2027-01-03-kept: custom-handout taken off
  opened again, to be done afresh: handout. `churchkit next` says what comes next.
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: churchkit set 2027-01-03-kept passage "..."
  ready   handout: Make the handout (code), again: asked to be done again
            churchkit do 2027-01-03-kept handout
  later   approve: Pause: Can this handout be printed? (a person), after handout
  later   hang-up: Hang it up (code), after approve
$ churchkit unset kept custom-handout
2027-01-03-kept: has no custom-handout
$ churchkit unset kept custom-questions
2027-01-03-kept: custom-questions taken off
$ churchkit next kept
2027-01-03-kept  (flow: handout)
  ask     For the sermon "Kept" on Sunday 3 January, please send the passage.
            passage: questions waits for it. churchkit set 2027-01-03-kept passage "..."
  blocked questions: Write the questions: needs the passage, which the sermon does not have
  later   handout: Make the handout (code), after questions
  later   approve: Pause: Can this handout be printed? (a person), after handout
  later   hang-up: Hang it up (code), after approve
$ churchkit unset kept title
2027-01-03-kept: title taken off
$ churchkit unset kept media
Say which: `media.youtube`. This sermon has: none.
[exit 1]
$ churchkit unset kept mood
'mood' is not a piece that can be taken off. `churchkit pieces` lists them.
[exit 1]
```

The questions were a person's. With them gone, the agent's step is open: it had been skipped, since what it gives was there.

A title can be taken off, and nothing warns that every step waits for it.

## Twice, and broken off

Twice says `has no ...`, and ends with 0.

## What comes next

It names `churchkit next` when it opened a step, and nothing otherwise.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A post is never made again by it (`flows.reopen`) | To ask first when a person gave the piece | Whether a person's word was taken off with their consent, where no `correct` stands in the table |
| A yes to what was made from it does not count any more | | The post itself, when `posts.PLACE` is taken off. The step stays done on this flow. On another flow, or after `churchkit join`, nothing in the record says any more that it is out, and only the provider's own look for it is left |

Belongs with: [`set`](set.md), [`do`](do.md).
