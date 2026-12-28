# `churchkit note`

Adds a remark to a record's history.

## When to reach for it

For something the next one should know of this record and that is no piece of it: the sound was lost for a minute, the backup recording was used. For a line that visitors of the website see, `churchkit set ID note "..."`, which is another thing with the same name. For
something about the work in general, `agent/hurdles.md`. Afterwards it stands in `churchkit show`, and nowhere else: `next` does not print it.

## What it does

`cli.cmd_note` puts one line at the end of `history` (`history.add`, with `what: "noted"`), and saves the record.

## Files

Written: `data/sermons/ID.json`, or the file of whatever it is about.

## Options

`--part PIECE`: what it is about; any word is taken. `--by person|agent|tool`: who says it; `agent` when left out.

## What it prints

<!-- church: busy -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept
churchkit run paper -->
```console
$ churchkit note kept "The sound was lost for a minute." --part recording
2027-01-03-kept: noted
$ sed -n '/noted/p' data/sermons/2027-01-03-kept.json
  {"at": "2026-12-28T15:02:00+00:00", "kit": "0.12.0", "what": "noted", "by": "agent", "parts": ["recording"], "note": "The sound was lost for a minute."}
$ churchkit note kept ""
Say what to note: churchkit note kept "..."
[exit 1]
$ churchkit note paper "There is none."
paper is a run of a flow that works for the church as a whole, and has no history.
[exit 1]
```

## Twice, and broken off

Twice is two lines. No command takes one away.

## What comes next

Nothing.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| It is kept, with the time and the version | To keep names, addresses and keys out of it: the file goes to GitHub | What it says. `churchkit check` reads `agent/`, `config/` and the like for private things, and not `history` |

Belongs with: [`show`](show.md).
