# A church's own types, tools and checks

What a church can add in `custom/`, and how the kit takes it in.

| Folder | Adds | File |
| --- | --- | --- |
| `custom/types/` | A kind of record | `NAME.json` |
| `custom/pieces/` | A fact on a record | `NAME.json` |
| `custom/tasks/` | A job | `NAME.json` |
| `custom/tools/` | A way to do one | `NAME/tool.toml`, and `tool.py` or `prompt.md` |
| `custom/checks/` | A rule | `NAME.toml`, `NAME.py` |

All are called `custom-NAME` everywhere else. The prefix is put on by the code (`contracts._read`, `tools.every`), so nothing of the kit's, now or later, has the same name.

## A question for small groups, from file to record

<!-- church: data -->

```console
$ cat custom/pieces/questions.json custom/tasks/write-questions.json custom/tools/write-questions/tool.toml
{
  "title": "Questions",
  "about": "Questions for small groups to talk over after hearing the sermon.",
  "schema": {"type": "array", "items": {"type": "string", "minLength": 1}, "minItems": 2}
}
{
  "title": "Write the questions",
  "about": "Write questions for small groups from the passage.",
  "needs": ["title", "passage"],
  "gives": ["custom-questions"]
}
name = "write-questions"
task = "custom-write-questions"
kind = "agent"
title = "Write the questions"
about = "The agent writes questions for small groups."
$ churchkit use custom-write-questions 2026-12-20
  this one is the agent's. The job is written in /home/you/church/work/2026-12-20-the-good-shepherd/custom-write-questions/job.md
Waiting.
$ echo '{"custom-questions": []}' > work/2026-12-20-the-good-shepherd/custom-write-questions/answer.json
$ churchkit use custom-write-questions 2026-12-20
  custom-questions: [] is too short.
Refused: the answer does not fit the task's contract. Nothing was saved.
[exit 1]
$ echo '{"custom-questions": ["Who is the gate?", "What does he do at night?"]}' > work/2026-12-20-the-good-shepherd/custom-write-questions/answer.json
$ churchkit use custom-write-questions 2026-12-20
  questions: saved
Done.
$ churchkit show 2026-12-20 | grep custom
  custom-questions ["Who is the gate?", "What does he do at night?"]   [agent, custom-write-questions, kit 0.12.0]
    2026-12-28  changed: custom-questions (agent, custom-write-questions), kit 0.12.0
```

From there it is like one of the kit's: held to its schema, noted with who gave it, and used by a step of a flow.

## A type

```console
$ mkdir -p custom/types
$ echo '{"title": "Retreat", "about": "A weekend away.", "told_by": ["date", "name"], "pieces": ["date", "name", "place", "notes"]}' > custom/types/retreat.json
$ churchkit check | tail -1
checked 2 sermons (1 on the website), 2 transcripts, 5 flows, 49 tools, 1 check in force: 0 errors, 8 warnings
$ churchkit find --type custom-retreat --part name
0 records
```

The folder of its records is `data/custom-retreat/` and is made with the first. A record is begun by a flow with `on = "custom-retreat"` whose first tool begins them: **no command makes one by itself.** The website shows nothing of it.

## When it is wrong

```console
$ echo '{"title": "Bad", "about": "x", "pieces": ["colour"], "told_by": []}' > custom/types/bad.json
$ mkdir custom/tools/loud && printf 'task = "write-questions"\nkind = "program"\ntitle = "Loud"\nabout = "x"\n' > custom/tools/loud/tool.toml
$ churchkit check | grep '^error'
error: custom/types/bad.json: names a piece 'colour' that is not there.
error: custom/types/bad.json: needs 'told_by', the pieces that tell one from another, such as ["date", "name"].
error: custom/tools/loud/tool.toml: fulfils a task 'write-questions' that does not exist. A task of the church's own is named with 'custom-' in front: 'custom-write-questions'.
error: custom/tools/loud/tool.toml: a program needs a tool.py beside its tool.toml.
```

A slip in the church's own code is said to be the church's (`faults.fell_over`), and is not reported to the kit's makers.

## What the kit does not hold it to

- A `tool.py` is run in the kit's own process with all its rights. It may send, delete or overwrite.
- A step with a church's own program is never done beside others by `go`, since the kit cannot tell what it reaches (`runner._beside`).
- A church's task that names no `shows` is done once and never opened again by a change.
- The guards on posting (a trial post first, a day to go out, a question still open) go by the task: `flows.POSTING` names three of the kit's. A task of the church's own that puts something out has only the pause that its flow puts before it.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Names cannot meet the kit's. Answers and records are held to the church's schemas as to the kit's. | To write no tool that has an AI write a sermon or a prayer; to try it before it is relied on. | What the church's own code does. |

Belongs with: [Contracts](contracts.md), [The checks](checks.md), [A job for the agent](agent-jobs.md).
