# History and who gave what

How the kit knows whether a person, the agent or a tool gave each part of a record, and what follows from it.

## Sources

`sources` in a record has an entry for each part: who (`person`, `agent`, `tool`), which tool, when, and by which version of the kit. For working files and words not posted yet, the same table stands in the work. `history.set_source` writes it.

**A part with no entry counts as a person's** (`history.given_by`). So what was typed into a file by hand is a person's word, and what was typed over a tool's value by hand still counts as the tool's.

<!-- church: data -->

```console
$ grep -A6 '"sources"' data/sermons/2026-12-27-the-gate.json
 "sources": {
  "date": {"by": "person", "tool": "plan", "at": "2026-12-27T21:00:00+00:00", "kit": "0.12.0"},
  "title": {"by": "person", "tool": "plan", "at": "2026-12-27T21:00:00+00:00", "kit": "0.12.0"},
  "speaker": {"by": "person", "tool": "plan", "at": "2026-12-27T21:00:00+00:00", "kit": "0.12.0"},
  "public": {"by": "tool", "tool": "kit", "at": "2026-12-27T21:00:00+00:00", "kit": "0.12.0"},
  "transcript.sermon_bounds": {"by": "tool", "tool": "measure", "at": "2026-12-27T21:00:00+00:00", "kit": "0.12.0"},
  "transcript": {"by": "person", "at": "2026-12-27T21:00:00+00:00", "kit": "0.12.0"}
```

## A person's word stands

```mermaid
flowchart TD
  A[a value is offered] --> B{is one there?}
  B -- no --> S[set]
  B -- yes --> C{who offers?}
  C -- a person --> S
  C -- "agent or tool" --> D{a person's?}
  D -- no --> S
  D -- yes --> E{does the task change it?}
  E -- no --> K[kept as it was]
  E -- yes --> S
```

This is `records.put`. "Does the task change it" is the group `changes` in the task's contract: cutting a recording changes a transcript that a person gave, and it stays that person's. The words of a post that is out are changed by a person alone.

```console
$ churchkit do 2026-12-27 read | tail -1
Waiting.
$ printf 'Sam shows that the shepherd is the gate.\n\nTitle: Gate\nAnchor: John 10\n' > work/2026-12-27-the-gate/read/answer.md
$ churchkit do 2026-12-27 read
  summary: saved
  topics: not found
  sections: saved
  passage: saved
  topical: saved
  title: not changed, because a person gave what is there
  where the sermon is: not found
Done.
$ churchkit set 2026-12-27 summary "Sam teaches from John 10."
2026-12-27-the-gate: summary set
$ churchkit do 2026-12-27 read --again | tail -1
Waiting.
$ printf 'Another summary.\n' > work/2026-12-27-the-gate/read/answer.md
$ churchkit do 2026-12-27 read | grep summary
  summary: not changed, because a person gave what is there
```

To let a tool fill a part again, a person's word is taken off with `churchkit unset`.

"Person" means that the value came by `churchkit set`, or by a tool whose kind is `person`. **The kit cannot see who typed it.** An agent that runs `churchkit set` makes its own words a person's.

A transcript has a second guard: the record keeps a fingerprint of the sentences the kit wrote (`made`). When the file no longer has them, somebody corrected it, and it counts as a person's (`records.corrected`).

## History

`history` is a list of lines, oldest first. The code only adds to it.

| `what` | When |
| --- | --- |
| `made` | A record was begun |
| `finished` | A flow is done: its steps, who said yes, the recording's name and fingerprint |
| `left` | It was taken off a flow, or a flow lost steps |
| `changed` | A part was changed after its flow had finished, or with `--note` |
| `repaired` | Put right again; it has to say why (`history.add` refuses otherwise) |
| `moved` | Brought to another data format |
| `noted` | `churchkit note` |

The ordinary steps of a flow the first time get no line (`records.kept_history`): the sources have them. So a title that was changed twice during the week leaves no trace but the last, unless it was saved in git between.

An old value is kept in the line where it is a single value of up to 300 characters (`history.SHORT`). A longer one, or a list, is only in git.

```console
$ churchkit set 2026-12-20 title "The Good Shepherd at Night" --note "as he said it"
2026-12-20-the-good-shepherd: title set
$ churchkit set 2026-12-20 topics '["Prayer"]'
2026-12-20-the-good-shepherd: topics set
$ tail -5 data/sermons/2026-12-20-the-good-shepherd.json
  {"at": "2026-12-22T15:00:00+00:00", "kit": "0.12.0", "what": "changed", "by": "person", "parts": ["posts.facebook"]},
  {"at": "2026-12-28T15:08:00+00:00", "kit": "0.12.0", "what": "changed", "by": "person", "parts": ["title"], "was": {"title": "The Good Shepherd"}, "note": "as he said it"},
  {"at": "2026-12-28T15:09:00+00:00", "kit": "0.12.0", "what": "changed", "by": "person", "parts": ["topics"]}
 ]
}
```

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No tool and no agent's answer replaces a person's word, but for a task whose purpose is to change it. Each value has its source, written by code. | To run `churchkit set` only with what a person said, and to give `--note`. | Whether a person really said it. Whether a line of history was changed in the file by hand. |

Belongs with: [Records and files](records-and-files.md), [find](commands/find.md), [A job for the agent](agent-jobs.md).
