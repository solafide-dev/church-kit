# `churchkit pieces`

Lists every piece of data the kit knows, with what each one is; with `--schema`, its exact shape too.

## When to reach for it

Before `churchkit set`, `unset` or `find`, when the name of a piece is not certain, or when the shape of a value is not. For what a piece holds in one record, `churchkit show`.
For which job gives a piece, [tasks](tasks.md).

Afterwards you have the piece's name and what it means. You do not learn which type of record has it: `churchkit find --part NAME` refuses with the list for a sermon, and [Contracts](../contracts.md) has the rest.

## What it does

`cmd_pieces` in `kit/cli.py` prints what `contracts.pieces` has read: each file in `contracts/pieces/`, then each in the church's `custom/pieces/`, whose name gets `custom-` in front.
It writes nothing.

<!-- church: data -->

```console
$ churchkit pieces | grep -E '^(title|passage|sermon_bounds|custom-)'
passage          The Scripture passage the sermon is preached from.
passage_words    The words of the service's Scripture passages, by the passage as its line has it. They stand beside the lines, which stay as the church wrote them.
sermon_bounds    Where the sermon starts and stops in the recording, in seconds of the transcript. `of` is written by the kit alone.
title            The sermon's title, as the church words it.
titles           What a person is in the church, in the church's own words: "elder", "deacon", "admin". What someone does on a certain day is a role, and it's kept with that day.
custom-questions Questions for small groups to talk over after hearing the sermon.
$ churchkit pieces --schema | grep -A1 '^passage '
passage          The Scripture passage the sermon is preached from.
                 {"type": "string", "minLength": 1, "format": "scripture"}
```

| Option | What it does |
| --- | --- |
| `--schema` | Prints each piece's JSON Schema on the line below it. |

There is no way to ask for one piece: the whole list is printed, and the reader picks.

## When it goes wrong

A file in `custom/pieces/` that cannot be read is left out **without a word here**. Only `churchkit check` says so.

```console
$ echo '{' > custom/pieces/handout.json
$ churchkit pieces | grep -c handout
0
[exit 1]
$ churchkit check | grep handout
error: custom/pieces/handout.json: cannot be read as JSON (Expecting property name enclosed in double quotes: line 2 column 1 (char 2)).
```

Where the data is still in an older format, the command is refused like every other that is not in `BEFORE_THE_MOVE` (`kit/cli.py`): see [migrate](migrate.md). It needs no yes, no extra and no network, and can be run any
number of times. It says nothing of what to do next.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The list is what the kit goes by: `contracts.validate` uses the same files. A church's piece cannot take the name of one of the kit's (`contracts._read` puts `custom-` in front). | Nothing. | Whether the sentence about a piece fits its schema. |

Belongs with: [tasks](tasks.md), [check](check.md), [Contracts](../contracts.md), [A church's own](../own-types-and-tools.md).
