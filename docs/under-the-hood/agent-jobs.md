# A job for the agent, and how its answer is checked

What the kit writes when a step is the agent's, what it does with the answer, and what of the answer it never looks at.

The kit never calls an agent. It writes a file and ends.

```mermaid
flowchart TD
  A[churchkit do] --> J[job.md is written]
  J --> W[the agent answers]
  W --> B[churchkit do again]
  B --> C{fits?}
  C -- no --> W
  C -- yes --> D{all of it there?}
  D -- no --> J
  D -- yes --> S[saved, step done]
```

Where it does not fit, nothing is saved. Where it fits and something the step always gives is missing, the rest is saved and the step is still to do.

## The job

<!-- church: data -->

```console
$ churchkit do 2026-12-27 read
  this one is the agent's. The job is written in /home/you/church/work/2026-12-27-the-gate/read/job.md
Waiting.
$ grep -n '^#' work/2026-12-27-the-gate/read/job.md
1:# Read the transcript: The Gate
5:## What to do
56:## The material
$ sed -n 1,4p work/2026-12-27-the-gate/read/job.md
# Read the transcript: The Gate

Write your answer, and nothing else, to the file `answer.md` in this folder. Then run `churchkit do 2026-12-27-the-gate read` so the kit can check it and save it.

$ ls work/2026-12-27-the-gate/read
job.md
showed.json
```

`runner.prepare` puts it together: the tool's prompt with its blanks filled, or the church's own (`tools.prompt`); then `instructions` from the settings; then, for a provider, how to get in. `runner.write_job` adds the material. A tool that wants JSON has a part "What to hand back" with each piece's schema.

The job is written once more each time `do` is run with no answer there. `showed.json` holds marks of the pieces in the task's `shows`, as they were then.

## The answer

A tool says whether it wants JSON (`answer.json`) or text (`answer.md`). `runner.read_answer` takes either file for either kind, `answer.md` first.

- **JSON** is held to the schemas (`runner.check_output`). A piece the task does not give is refused.
- **Text** goes to the tool's own function `finish`, and what is checked is what that function checks.

```console
$ echo 'Title: The Gate' > work/2026-12-27-the-gate/read/answer.md
$ churchkit do 2026-12-27 read
  the answer has no summary: it should begin with 2 to 4 sentences of plain prose.
Refused: the answer does not fit the task's contract. Nothing was saved.
[exit 1]
$ printf 'Sam teaches.\n\nTitle: A Better Title\nMain: Hope; Sheeep\nSection: Hope | 9:99 | 10:00 | nothing\n' > work/2026-12-27-the-gate/read/answer.md
$ churchkit do 2026-12-27 read
  summary: saved
  topics: saved
  sections: saved
  passage: not found
  topical: not found
  title: not changed, because a person gave what is there
  where the sermon is: not found
Done.
$ churchkit show 2026-12-27 | grep -E '^  (title|summary|topics|sections)'
  title         The Gate   [person, plan, kit 0.12.0]
  summary       Sam teaches.   [agent, read-transcript, kit 0.12.0]
  topics        2: Hope, Sheeep   [agent, read-transcript, kit 0.12.0]
$ ls work/2026-12-27-the-gate/read
accepted-answer.md
job.md
showed.json
```

What happened there, by `finish` in `tools/read-transcript/tool.py`:

| In the answer | What became of it |
| --- | --- |
| Two words where 45 to 90 are asked for | Saved. That it is not empty is all that is looked at. |
| A title in other words | Dropped. A title may only lose words. What is printed is that a person gave the one there, which is so too. |
| `Sheeep`, which is not in the list of topics | Saved, and **added to the church's topics**, unless `new_topics` is off |
| A section at a time that was not shown | Dropped. Nothing says so. |

So any text is a summary:

```console
$ churchkit do 2026-12-27 read --again | tail -1
Waiting.
$ echo 'I am sorry, I cannot do that.' > work/2026-12-27-the-gate/read/answer.md
$ churchkit do 2026-12-27 read | head -1
  summary: saved
$ churchkit do 2026-12-27 read --again --done | head -1
  summary: saved
$ churchkit show 2026-12-27 | grep summary
  summary       {}   [agent, read-transcript, kit 0.12.0]
  later   approve: Pause: Can this sermon be shown with this title and summary? (a person), after subtitles
```

The last is `--done`, which is meant for a step with nothing to hand back. It stands for the answer `{}`, and here that became the summary. A step whose answer is JSON is "Not done" instead.

## Afterwards

An answer that was taken is renamed `accepted-answer.md`. One that was refused stays, to be corrected. `null` for something the task always gives is an answer that fits and leaves the step undone.

**An answer to an old job is taken.** When the title, the speaker or the transcript was changed after the job was written, nothing says so for this tool, since its task does not show them ([Contracts](contracts.md)).

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| An answer whose shape does not fit is refused whole, with a line for each reason. A person's word is not replaced by it. The step is not done until what it always gives is there. | To read the job whole, to use only the material, `null` for what was not found, and never to guess. | Whether an answer is true, is in the sermon, has the length that was asked for, or was written by reading the material at all. |

Belongs with: [Contracts](contracts.md), [History](history-and-sources.md), [tool](commands/tool.md).
