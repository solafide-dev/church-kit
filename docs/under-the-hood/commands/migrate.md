# `churchkit migrate`

Moves a church's files from the layout of an older kit to that of this one.

## When to reach for it

When another command says "The data is in format 2, and this version of the kit reads format 3", or when `check` or `version` names it. To bring in a newer kit, `churchkit update`; this comes after.

Afterwards the data is in this kit's format, or nothing was moved and the reason is printed. Until it is done, only the commands in `BEFORE_THE_MOVE` (`kit/cli.py`) work.

## What it does

`migrate.main` first reads every file it will need (`moving.unreadable`), and stops if one is not JSON or TOML. Then, each only where there is something to do: a church's own tools out of `tools/` (`migrate.move_custom`), settings to providers and sources, make and send, blocks, the data
(`moving.move`), the look to `design/` (`migrate.to_design`), old cards to the collection. At the end it writes the flows' pages.

For the data, every record is converted in memory first. If one cannot be, or two would be written to one file, nothing is written. From the layout before that (format 1) each record is first written in format 2, one after the other; that road was read in the code and not run for this page.

```mermaid
flowchart TD
  A[read all files] --> B{all readable?}
  B -- no --> X[stop: nothing moved]
  B -- yes --> C[convert in memory]
  C --> D{all converted?}
  D -- no --> X
  D -- yes --> E[write each: work, then record]
  E --> F[mark: format 3]
```

<!-- church: old -->

```console
$ churchkit show 2026-03-29
The data is in format 2, and this version of the kit reads format 3. Nothing was done.
  churchkit migrate --dry-run   says what would be moved
  churchkit migrate             moves it, and posts and asks nothing
[exit 1]
$ churchkit migrate --dry-run
would: move to data format 3: 2 sermons
would: write the work on 1 one that has not finished a flow to data/progress/; 1 have finished, and keep a line in their history
would: design/design.toml was the kit's example for a new church, which the update brought: the church's own look takes its place
would: church.toml: [branding] is taken out, since it is in design/design.toml now, and `schema` is 3
would: design/language.md: a page for the church's look in words, empty until it is talked through
Nothing was changed. Run `churchkit migrate` to do it.
$ written
nothing
$ churchkit migrate
move to data format 3: 2 sermons
write the work on 1 one that has not finished a flow to data/progress/; 1 have finished, and keep a line in their history
What was left out, and why, is in work/_kit/moved-to-format-3.md
The data is in format 3 now.
design/design.toml was the kit's example for a new church, which the update brought: the church's own look takes its place
church.toml: [branding] is taken out, since it is in design/design.toml now, and `schema` is 3
design/language.md: a page for the church's look in words, empty until it is talked through
Compared: the website reads the same look as before the move, setting for setting.
wrote flows/README.md
wrote flows/sunday.md
Done. Now run `churchkit check`. Then go on with the steps of the move: docs/updating.md, "Moving from 0.7 to 0.8".
$ written
~ church.toml
~ data/kit.json
+ data/progress/sermon/2026-03-01-asked.json
~ data/sermons/2026-03-01-asked.json
~ data/sermons/2026-03-29-finished.json
~ design/design.toml
+ design/language.md
~ flows/README.md
+ flows/sunday.md
+ work/_kit/moved-to-format-3.md
  work/_kit/locks/ (lock files)
$ churchkit show 2026-03-29-finished | tail -4
  every step of its flow is done
  history:
    2026-12-24  finished the flow sunday. approve passed by the pastor on 2026-12-24; last passed by the office on 2026-12-24
    2026-12-28  moved (tool, migrate), kit 0.12.0. To data format 3
```

(This church has two sermons in format 2. `written` after the dry run says nothing was.)

What an old record held and a new one does not is written to `work/_kit/moved-to-format-3.md`, on this machine only.

```console
$ cat work/_kit/moved-to-format-3.md
# What was left out in the move to data format 3

Written by `churchkit migrate`. Everything else of the old records is in the new ones. The old files are in git.

## Left out on purpose

- Of 1 records: the names of working files of a sermon whose work is finished. What the recording was is in its history, and the machine that has the files keeps the names beside them.
- Of 1 records: when and by which tool each ordinary step of a finished flow was done. Who approved it, and which steps were done, is in its history.
- Of 1 records: which tool made a working file of a sermon whose work is finished.

## Not expected

Nothing.
$ churchkit migrate
Nothing to move: this church is already in the new layout.
```

A second run moves nothing. It still writes any flow's page that is out of date, before it says that there was nothing to move.

| Option | What it does |
| --- | --- |
| `--dry-run` | Says what would be done, and does none of it. |

## When it refuses

<!-- church: old -->

```console
$ echo '{' > data/sermons/2026-03-01-asked.json
$ churchkit migrate
Nothing was moved, because this cannot be read:
  data/sermons/2026-03-01-asked.json: is not JSON that can be read (Expecting property name enclosed in double quotes: line 2 column 1 (char 2))
Put it right (git has each file as it was saved last), and run it again.
[exit 1]
$ written
~ data/sermons/2026-03-01-asked.json
```

It asks for no yes, though in a church with an admin it changes files that otherwise wait for one (they are carried over as agreed to). It needs no extra but where a design is drawn, and no network. It posts and sends nothing. Broken off, it is run again: what is moved is left alone, and the mark is written last.
There is no way back but git, and it does not look whether everything was saved first.

## What an agent is told to do next

`churchkit check`, then a part of `docs/updating.md` about 0.7 to 0.8.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| All or nothing for the data, up to the first write (`moving.move`). A record that is moved is not moved again. No other command works on data in the old format. | To save before it, and to read the file of what was left out. | Whether everything was saved in git beforehand. |

Belongs with: [check](check.md), [Records and files](../records-and-files.md).
