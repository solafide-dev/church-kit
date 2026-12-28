# Pieces, tasks and tools as contracts

The files that say what a sermon can have, which jobs there are, and who does each: what the code reads from them and holds everything to.

## Four words

```mermaid
flowchart TD
  S[step of a flow] --> T[tool]
  T -- fulfils --> K[task]
  K -- "needs, gives" --> P[piece]
  P -- "belongs to" --> Y[type]
```

| | File | Says |
| --- | --- | --- |
| Type | `contracts/types/` | A kind of thing with a record: its pieces, what tells two apart, where it is kept |
| Piece | `contracts/pieces/` | One fact and its shape, as JSON Schema |
| Task | `contracts/tasks/` | A job: what it needs, gives, may give and changes |
| Tool | `tools/NAME/tool.toml` | One way to do a task: by code, by the agent, by a person, or through a provider |

They are read by `contracts.types`, `contracts.pieces`, `contracts.tasks` and `tools.every`. The church's own come from `custom/` and are called `custom-...`.

<!-- church: data -->

```console
$ cat contracts/tasks/make-subtitles.json
{
  "name": "make-subtitles",
  "title": "Make subtitles",
  "about": "Make a caption file from the transcript.",
  "scope": "sermon",
  "needs": [
    "transcript"
  ],
  "uses": [],
  "gives": [
    "subtitles"
  ],
  "may_give": [],
  "changes": [],
  "shows": ["transcript"],
  "says": ["Subtitles are made"]
}
$ cat tools/make-subtitles/tool.toml | head -8
name = "make-subtitles"
task = "make-subtitles"
kind = "program"
title = "Make subtitles from the transcript"
about = "Makes captions from the transcript, and splits long sentences so they're easy to read."
best = "You post sermons somewhere that shows captions, like YouTube or Facebook."
cost = "Free. Instant."

```

## What each word in a task does

| Key | What the code does with it |
| --- | --- |
| `needs` | The step is refused without it (`runner._do`). A flow in which nothing gives it has a problem and does not run (`flows.problems`). |
| `uses` | Handed over where it is there. |
| `gives` | Has to be there afterwards, or the step stays undone (`runner.accept`). |
| `may_give` | May come back empty. |
| `changes` | Taken and handed back. Goes ahead on a person's word too. |
| `shows` | When one of these is another than it was, the step is out of date and is done again (`flows.changed`). |
| `follows` | What the kit writes down itself once it is done. |
| `scope` | A type (one at a time), `start` (begins them), `collection` (many at once) or `church` (on none). |

`shows` is what decides whether a change is noticed, and it is short on purpose. `read-the-transcript` shows only the recording's fingerprint: a corrected transcript, title or speaker does not open the summary again. Subtitles show the transcript, and are made again:

```console
$ grep -A2 '"shows"' contracts/tasks/read-the-transcript.json
  "shows": [
    "recording.fingerprint"
  ],
```

## Where a value is held to its shape

| When | By |
| --- | --- |
| A tool or an agent hands something back | `runner.check_output`; nothing is written when it does not fit |
| `churchkit set` | `contracts.validate` |
| `churchkit check` | the same, for what stands in the files, with what lies between pieces (`contracts.together`) |

A value written into a file by hand is held to nothing until `check` runs.

```console
$ churchkit set latest passage "John 99"
passage is not read as a Scripture reference: 'John 99' names chapter 99 of John, which has 21 chapters.
[exit 1]
$ churchkit set latest date "last Sunday"
date: 'last Sunday' is not a date.
[exit 1]
```

A passage has to be read as a reference, and the kit knows how many chapters a book has. Whether the sermon was on it is another matter.

## Who does the work

| The tool's kind | Done by |
| --- | --- |
| `program` | Code |
| `agent` | The agent, by a job; or code, where the church has one approved design of what is made |
| `person` | A person, who hands something over with the command |
| `provider` | Code, when the way in that the church chose is a program; otherwise the agent, by a job |

This is `tools.does`. An agent's tool that a model answers (`answered_by`) goes to that model first, and to the agent when it fails.

The settings a tool gets are, each over the one before: its defaults, `config/TOOL.toml`, and the step's `with` (`tools.settings_for`).

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What does not fit its shape is not saved by a step or by `set`. A flow that names a tool, a piece or a setting that is not there does not run. | To choose the tool that fits; to run `check` after changing a file. | That a contract's sentence and its schema say the same. That a tool does no more than its task says: its code may do anything. |

Belongs with: [tasks](commands/tasks.md), [pieces](commands/pieces.md), [tool](commands/tool.md), [A church's own](own-types-and-tools.md).
