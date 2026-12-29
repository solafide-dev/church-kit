# `churchkit tool`

Says everything about one tool: its settings in force and where each comes from, its set-up, and what an agent is asked.

## When to reach for it

When a step says "is not set up", when a church wants a tool to do its work otherwise, and before `config/<tool>.toml` is written. For the system behind a tool (YouTube, a folder), `churchkit provider NAME`.

Afterwards you know each setting's name, value and source, what is missing, and, for a tool of the agent's, which prompt is used. To change a setting you write the file yourself: there is no command for it.

## What it does

`cmd_tool` in `kit/cli.py`. It reads `tool.toml`, `config/<tool>.toml`, a prompt of the church's own at `config/<tool>.prompt.md`, and the provider's settings. It writes nothing.

<!-- church: data -->

```console
$ churchkit tool make-subtitles
Make subtitles from the transcript (make-subtitles)
Makes captions from the transcript, and splits long sentences so they're easy to read.

Fulfils: Make subtitles    Kind: program    In: tools/make-subtitles/
Works best: You post sermons somewhere that shows captions, like YouTube or Facebook.
Cost: Free. Instant.

Settings in force:
  format = "srt"   [the tool's default]
      The kind of caption file: "srt" (works almost everywhere) or "vtt" (for web players).
  line_length = 42   [the tool's default]
      The most characters on one line.
  lines = 2   [the tool's default]
      The most lines to show at once.
$ printf 'line_length = 32\n' > config/make-subtitles.toml
$ churchkit tool make-subtitles | grep -A1 line_length
  line_length = 32   [config/make-subtitles.toml]
      The most characters on one line.
```

The value is worked out by `tools.settings_for`: the tool's default, then the church's file, then what a step gives in `with`. **What a step of a flow gives is not shown here,** since the command knows of no flow.

For set-up there are four marks: `done`; `TO DO` (the tool does not run); `TO CONFIRM` (a person has to say so, and the tool runs all the same: `tools.lacking` counts only what is known to be missing); and `FIRST RUN` (the tool does it by itself).

```console
$ churchkit tool read-transcript | tail -5

What the agent is asked (`churchkit tool read-transcript --prompt` prints it):
  The prompt: the tool's, tools/read-transcript/prompt.md
  Settings written into it: preacher
  Added after it (the setting `instructions`): nothing
$ churchkit tool read-transcript --prompt | head -8
You write short summaries of sermons for a church's sermon archive.

Write 2 to 4 sentences (45 to 90 words) in plain prose that say what the sermon teaches
from its passage and what it calls listeners to do. Match the style of these examples:

- In this sermon on Luke 15, we look at the parables of the lost sheep, the lost coin and the lost son. It shows the joy in heaven over one sinner who repents and the danger of the older brother's resentment. The sermon calls listeners to receive grace humbly and to welcome others home as the Father does.
- In this sermon on Jonah 1, we see a prophet run from God's call and the Lord's patient pursuit of him through the storm.
- In this sermon on James 1, we consider how trials test and grow our faith. Listeners are encouraged to ask God for wisdom and to be doers of the word, not hearers only.
```

| Option | What it does |
| --- | --- |
| `--prompt` | Prints the prompt in force, with the church's `instructions` after it. Its blanks (`$preacher`) are not filled in. What a tool's own code adds is missing: the whole of it is only in a job file. |

## When it refuses

```console
$ churchkit tool make-tea
tools: there is no tool named 'make-tea'. `churchkit tools` lists them.
[exit 1]
$ churchkit tool make-subtitles --prompt
make-subtitles is not done by an agent, so it has no prompt.
[exit 1]
```

A setting that is misspelled in the church's file does not show here at all: the value stays the default. [check](check.md) is what finds it.

```console
$ printf 'line_lenght = 32\n' > config/make-subtitles.toml
$ churchkit tool make-subtitles | grep 'line_length ='
  line_length = 42   [the tool's default]
$ churchkit check | grep lenght
error: config/make-subtitles.toml: 'line_lenght' is not a setting of make-subtitles. Its settings: format, line_length, lines.
```

It needs no yes, extra or network, and can be run any number of times. Where a change to the tool's file waits for a yes, it says so first and shows what counts until then.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What is shown is what the tool gets, but for a step's own `with` (`tools.settings_for`). An unknown setting is an error of `churchkit check` (`tools.settings_problems`). | To run `churchkit check` after a change. | Whether something marked with `[setup]` in a settings file was really confirmed by a person. |

Belongs with: [tools](tools.md), [tasks](tasks.md), [Contracts](../contracts.md), [A job for the agent](../agent-jobs.md).
