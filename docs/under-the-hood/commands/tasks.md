# `churchkit tasks`

Lists every job the kit knows and the tools that do it, or says of one job what it needs and what it hands back.

## When to reach for it

When something is wanted and it is not known which tool does it, when a flow is written, or when an answer was refused with "is not something ... gives". For how one tool does the job, and its settings, [tool](tool.md).

Afterwards you know the names of the tools, and which pieces must be there first. Whether a tool is set up here is in [tools](tools.md), not in this.

## What it does

`cmd_tasks` in `kit/cli.py` reads `contracts.tasks` (`contracts/tasks/` and `custom/tasks/`) and `tools.for_task`. It writes nothing.

<!-- church: data -->

```console
$ churchkit tasks | head -4
add-the-words-of-passages      Add the words of the passages  [words-for-service]
add-the-words-of-songs         Add the words of the songs  [songs-from-planner]
cut-a-clip                     Cut a clip from video  [clip-from-video]
cut-the-recording              Cut the recording  [cut-recording]
$ churchkit tasks read-the-transcript
Read the transcript (read-the-transcript)
Read the transcript once and hand back a summary, topics, sections, the passage, a cleaned-up title, and where the sermon is in the recording. A step can ask for just some of these.
  needs: transcript
  uses when there: title, speaker, passage, picture
  always gives: summary
  gives when found: topics, sections, passage, topical, title, sermon_bounds
  changes: nothing
  tools: read-transcript
$ churchkit tasks custom-write-questions
Write the questions (custom-write-questions)
Write questions for small groups from the passage.
  needs: title, passage
  uses when there: nothing
  always gives: custom-questions
  gives when found: nothing
  changes: nothing
  tools: custom-write-questions
```

The words in the answer:

| Line | What it means for a step |
| --- | --- |
| needs | Without one of these the step is "Not ready". |
| uses when there | Handed to the tool where the record has it. The step does not wait for it. |
| always gives | Where one of these does not come back and is not there, the step stays undone (`runner.NotDone`). |
| gives when found | `null` is an answer. |
| changes | Taken and handed back otherwise. This goes ahead also where a person gave the piece (`records.put`). |

What is **not** printed is the task's `shows`: the pieces whose change opens a finished step again. It is in the task's file.

| Argument | What it does |
| --- | --- |
| `NAME` | One task. |
| `--schema` | With a name: the JSON Schema of its input and of its output. Without a name it is passed over in silence. |

```console
$ churchkit tasks make-subtitles --schema | tail -28
  "title": "Make subtitles: output",
  "type": "object",
  "properties": {
   "subtitles": {
    "anyOf": [
     {
      "type": "object",
      "required": [
       "file"
      ],
      "additionalProperties": false,
      "properties": {
       "file": {
        "type": "string",
        "minLength": 1
       }
      }
     },
     {
      "type": "null"
     }
    ]
   }
  },
  "required": [],
  "additionalProperties": false
 }
}
```

The output's schema allows `null` for every piece and requires none, also for what the task always gives. That rule is in the code (`runner.accept`) and not in the schema.

## When it refuses

```console
$ churchkit tasks make-tea
There is no task named 'make-tea'. `churchkit tasks` lists them.
[exit 1]
```

It needs no yes, no extra and no network, and can be run any number of times. It says nothing of what comes next.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A tool that names a task that is not there is a problem (`tools._read`), and its step does not run. | Nothing. | That a tool does what its task says. Only the shape of what it hands back is looked at. |

Belongs with: [pieces](pieces.md), [tool](tool.md), [Contracts](../contracts.md).
