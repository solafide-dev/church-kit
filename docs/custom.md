# Build your own

> "Can it do this one other thing?"

If ChurchKit doesn't do something you need, your agent can add it: a new step, a connection to another service, something else to keep track of, or a
rule. You don't have to know how. Tell your agent what you want:

> After each sermon, write five questions for our small groups, and put them on the sermon's page.

> We use Vimeo. Post our sermons there too.

> Make a list of every sermon's date and title for the church library.

Ask to see it work once before you rely on it. What your agent builds is saved with your church's files, so it's still there if you switch agents, and an update won't
remove it.

---

The rest of this page is for whoever builds it: your agent, or someone who knows a little programming.

What a church makes is in the same formats as the kit's own and lives in one folder, `custom/`. A flow names it, `uv run kit check` checks it, and an update never touches it.

For an AI agent this is how work is done, and not a last resort: where no tool exists for something, it writes one
here and uses it ([Working with an AI agent](ai-agents.md#an-agent-uses-tools-and-builds-the-ones-that-are-missing)).

One thing is not built here: a tool, a task or a flow that has an AI write a sermon, a prayer for the church or a
word of counsel ([What an agent will not do](ai-agents.md#what-an-agent-will-not-do-and-what-it-will-tell-you)).

Look first at what
there is ([The tools](tools.md), [The providers](providers.md), [Pieces and tasks](tasks.md)). Often a setting is all
that is needed, or a change to what an agent is asked ([Settings](settings.md#shaping-what-an-agent-is-asked)).

## What a church can make

| What | For | Where it goes | What it is called |
| --- | --- | --- | --- |
| [A type of data](data-types.md) | Something the church keeps, and does the same work for each time: a retreat, a class, a baptism. | `custom/types/<name>.json` | `custom-<name>` |
| [A piece of data](#a-piece-of-sermon-data) | Something your church keeps about each sermon, service or song that the kit does not: questions for small groups, a link to the handout. | `custom/pieces/<name>.json` | `custom-<name>` |
| [A task](#a-task) | A job the kit has no task for: filing the recording away, emailing the preacher the transcript. | `custom/tasks/<name>.json` | `custom-<name>` |
| [A tool](#a-tool) | A way of doing a task, the kit's or your own: a program, a job for the agent, or a person handing something over. | `custom/tools/<name>/` | `custom-<name>` |
| [A provider](#a-provider) | An outside system your church uses that the kit has no provider for: its church management system, another place to post, another way of being told things. | `custom/providers/<name>/` | `custom-<name>` |
| [A check](#a-check) | A rule every sermon is held to before the website is published: "every sermon has a passage". | `custom/checks/<name>.toml` | `custom-<name>` |
| [A maker](#a-tool-that-makes-something) | Something made from the church's data for people to use: a printed index, a page of this term's sermons. | `custom/tools/make-<name>/` | `custom-make-<name>` |
| [A block of the bulletin](bulletin.md#7-a-block-of-the-churchs-own) | A part of the bulletin that the kit has none for. | `custom/blocks/<name>.typ` | `custom-<name>` |

Four more things a church shapes need nothing built here: how all it makes looks
([Your church's look](design-language.md)), what an agent is
asked ([Settings](settings.md#shaping-what-an-agent-is-asked)), the church's own flows
([Your own flow](your-own-flow.md)), and sections of its own on each sermon's page
([Sections of your own](../tools/make-website/docs/sections.md)).

## The name: `custom-` in front

You name a thing by its file or folder: `custom/tools/slide-by-book/`. The kit puts
`custom-` in front, and everywhere the thing is called, it is called by that name:

```toml
[steps.slide]
tool = "custom-slide-by-book"
```

```sh
uv run kit use custom-slide-by-book latest
uv run kit tool custom-slide-by-book
```

Its settings are `config/custom-slide-by-book.toml`, and its files are in
`resources/custom-slide-by-book/`. Inside its own file, write the plain name
(`name = "slide-by-book"`), or leave `name` out.

The reason is updates. A church's own thing can never have the same name as one of the
kit's, now or later. If a later version of the kit comes with a tool that does what
yours does, yours carries on exactly as before, and your flow still names it. You can
then try the kit's beside it and decide which your church uses.

## A piece of sermon data

A piece is one thing known about a sermon, with a fixed shape. A church's own piece is
kept in the sermon's record, under its name, beside the kit's pieces.

`custom/pieces/questions.json`:

```json
{
  "title": "Questions",
  "about": "Questions for small groups to talk over after hearing the sermon.",
  "schema": {"type": "array", "items": {"type": "string"}, "minItems": 1}
}
```

| Key | What it holds |
| --- | --- |
| `title` | A word or two for lists. |
| `about` | What the piece is, in a sentence. A tool's author and an agent both read this. |
| `on` | The type of data it belongs to, when that is one of the kit's other than a sermon: `"service"`. A type of your own lists its pieces itself. |
| `schema` | The piece's shape, as [JSON Schema](https://json-schema.org/understanding-json-schema/). Required. |

Some shapes to start from:

| The piece is | `schema` |
| --- | --- |
| Text | `{"type": "string", "minLength": 1}` |
| A list of text | `{"type": "array", "items": {"type": "string"}, "minItems": 1}` |
| A link | `{"type": "object", "required": ["url"], "properties": {"url": {"type": "string", "pattern": "^https://"}, "label": {"type": "string"}}, "additionalProperties": false}` |
| Yes or no | `{"type": "boolean"}` |
| A number | `{"type": "number", "minimum": 0}` |

The piece is `custom-questions` from then on, and it is held to its shape as strictly as
the kit's own pieces are:

```sh
uv run kit pieces                         # it is in the list
uv run kit set latest custom-questions '["What did you hear?", "What will you do about it?"]'
uv run kit show latest
uv run kit check                          # every sermon's questions are checked against the shape
```

A value that does not fit is refused when it is set, refused when a tool hands it back,
and reported by `uv run kit check` if it is written into a record by hand.

What can then be done with it:

- a tool can give it, or need it ([A task](#a-task), [A tool](#a-tool));
- a check can require it ([A check](#a-check));
- the website can show it on each sermon's page
  ([Sections of your own](../tools/make-website/docs/sections.md)).

Keep the piece small. For anything large (a document, a picture, a recording), keep a link to it in the piece.

## A task

A task is one job, done on a sermon, on another record, or for the church as a whole. Its contract says what the
job needs and what it hands back. Make a task when no task of the kit's describes the job
(`uv run kit tasks` lists them). To do one of the kit's tasks another way, you need only
a tool.

`custom/tasks/write-questions.json`:

```json
{
  "title": "Write the questions",
  "about": "Write questions for small groups from what the sermon teaches.",
  "needs": ["transcript"],
  "uses": ["passage", "summary"],
  "gives": ["custom-questions"]
}
```

| Key | What it holds |
| --- | --- |
| `title`, `about` | Required. What the job is. |
| `needs` | Pieces the sermon must have before the job can be done. A tool that does the task is not run until then. |
| `uses` | Pieces handed to the tool when the sermon has them. |
| `gives` | What the job is there to hand back. If a tool hands back nothing for one of these, the step is not done. |
| `may_give` | What it may also hand back, when it is there to be found. |
| `changes` | Pieces it takes and hands back altered. |
| `shows` | The pieces that can be seen in what it makes: `["title", "speaker"]`. When one of them changes, the step is done again ([Flows](flows.md#when-something-changes)). Left out, the step is done once, whatever changes afterwards. See [Done again when something changes](#done-again-when-something-changes). |
| `scope` | `"sermon"` (the default): one sermon at a time. The name of another type, such as `"service"`: one of those at a time. `"start"`: it begins sermons, or, with `"on": "service"` beside it, records of that type. `"collection"`: every sermon that is ready, at once. `"church"`: work for the church as a whole, on no sermon; such a task names no pieces, and its tools go in a flow that says `on = "church"` ([Flows](flows.md)). |

A piece is named as `uv run kit pieces` prints it: the kit's plainly, your own with
`custom-` in front. A task may give nothing at all, when the job is done for its own
sake and leaves nothing on the record: moving the recording to the church's archive is
one.

The task is `custom-write-questions`. `uv run kit tasks custom-write-questions` shows
its contract, and a tool does it.

### Done again when something changes

A task of your own is done once, unless its contract says what `shows` in the thing it
makes. A handout with the sermon's title on it is out of date when the title is corrected,
so its task says so:

```json
"needs": ["title", "sections"],
"shows": ["title"]
```

Now a new title makes the handout again. Name only what can be seen in the result. Leave
`shows` out for anything that should happen once, such as sending an email, telling people
or filing something away: with `shows`, a corrected title would send the email again.

- What a step after an approval changes never does a step before that approval again.
- Two tasks must not each change what the other shows, or each would open the other for
  ever. `uv run kit check` and `uv run kit flows` warn of it, and `uv run kit go` stops after
  three times.

## A tool

A tool is a folder in `custom/tools/`. Inside it:

| File | What it is |
| --- | --- |
| `tool.toml` | Always there. Says which task the tool does, what kind of thing does the work, its settings and its set-up. |
| `tool.py` | For a program: the code. |
| `prompt.md` | For a job the agent does: the instructions the agent follows. |

There are three kinds:

- **`program`**: code does the work. Free to run, and the same every time.
- **`agent`**: the agent running the kit does the work, following `prompt.md`. Use it for
  judgment (writing, reading a picture) and for anything done through the agent's own
  connections (posting to a site).
- **`person`**: someone hands something over, and code records it.

A tool does one task, the kit's or one of your own, and the task's contract says what
the tool is given and what it must hand back:

```sh
uv run kit tasks                 # every task, and the tools that do it
uv run kit tasks make-a-slide    # one task's contract
```

```
Make a slide (make-a-slide)
Make the sermon's picture from its details.
  needs: title
  uses when there: passage, speaker, date
  always gives: picture
  gives when found: nothing
  changes: nothing
  tools: make-card
```

The kit checks everything a tool hands back against the contract, and saves nothing that
does not fit. [Pieces and tasks](tasks.md) has every contract of the kit's and the exact
shape of every piece.

### A program: a worked example

A church that preaches through books has artwork for each series, and wants each
sermon's picture to be the one for its book. That is the kit's task `make-a-slide`, done
another way.

`custom/tools/slide-by-book/tool.toml`:

```toml
name = "slide-by-book"
task = "make-a-slide"
kind = "program"
title = "Use the picture for the book"
about = "The sermon's picture is the church's own picture for the book of the Bible it is preached from. The pictures are kept in resources/custom-slide-by-book/ and named for the book: john.jpg, 1-corinthians.jpg."
best = "A church that preaches through books and has artwork for each series."
cost = "Free."

[settings.fallback]
about = "The picture for a sermon with no passage, or from a book with no picture of its own: a file's name in resources/custom-slide-by-book/, without .jpg."
default = "default"

[[setup]]
what = "The fallback picture is in resources/custom-slide-by-book/"
check = "file:default.jpg"
how = "Put a picture named default.jpg in resources/custom-slide-by-book/."
```

`custom/tools/slide-by-book/tool.py`:

```python
"""The sermon's picture is the church's own picture for the book it is preached from."""

from __future__ import annotations

import re


def run(job) -> dict:
    passage = job.needs.get("passage") or ""
    # "1 Corinthians 13:1-7; John 3:16" -> "1-corinthians"
    book = re.sub(r"[\s\d:,-]+$", "", passage.split(";")[0]).strip().lower().replace(" ", "-")
    for name in (book, job.settings["fallback"]):
        picture = job.resources / f"{name}.jpg"
        if name and picture.is_file():
            job.log(f"using {picture.name}")
            return {"picture": {"file": str(picture)}}
    return {"picture": None}  # not found; never a guess
```

That is the whole tool. Try it:

```sh
uv run kit check                                 # is the tool well formed?
uv run kit tool custom-slide-by-book             # its settings in force, and its set-up
uv run kit use custom-slide-by-book latest       # run it on the newest sermon, outside any flow
```

```
  using colossians.jpg
  picture: saved
Done.
```

Then name it in the flow in place of the kit's `make-card`, and write the flow's page
again:

```toml
[steps.slide]
tool = "custom-slide-by-book"
after = ["read"]
```

```sh
uv run kit flows write
```

### `tool.toml`, key by key

| Key | What it holds |
| --- | --- |
| `name` | The folder's name. Lower-case words joined by hyphens. May be left out. |
| `task` | The task it does, by the name `uv run kit tasks` prints. |
| `kind` | `"program"`, `"agent"` or `"person"`. |
| `title` | A few words for lists and for the flow's picture. |
| `about` | What it does, in a sentence or two, for someone choosing between tools. |
| `best` | Where it works best. |
| `cost` | What it costs to run, in money and time. |
| `answer` | For an agent's tool: `"json"` (the default) or `"text"`, when the agent writes prose that the tool's code then reads. |
| `service` | For an agent's tool: `true` lets the church choose the provider that offers `answering` to answer it: the church's agent (`agent`, the default) or a model asked in its place (such as `gemini`). The tool then also has the settings `answered_by` and `model`. |
| `place` | For a tool of your own that posts to one place: the name that place has in the church's flows. |
| `reads` | For a tool that makes something: the pieces it uses, so that a person can see what it depends on. |
| `at_approval` | What to do with what the church says at the next pause after this tool's step, in a sentence. It is shown with the pause in `uv run kit next` and after `uv run kit pass`, so a tool can learn from approval: `make-card` has what the person said about the slide written down for next time. `$resources` is the tool's folder in `resources/`. |

`title`, `about`, `task` and `kind` are required. `best` and `cost` are what a church
reads when it chooses, so fill them in.

**Settings.** Each is a table, `[settings.<name>]`:

| Key | What it holds |
| --- | --- |
| `about` | Required. What the setting is, in words the church can act on. |
| `default` | The value when the church gives none. Its kind (text, number, true or false, list) is the kind the church's value must be. |
| `required` | `true` when the tool cannot work until the church has filled it in. |
| `choices` | The only values allowed. |

The value in force is the tool's default, then `config/<tool>.toml`, then the flow step's
`with` ([Settings](settings.md)). The tool reads it as `job.settings["name"]`. Every
agent's tool also has the setting `instructions` without declaring it
([Settings](settings.md#shaping-what-an-agent-is-asked)).

**What a starting tool takes.** A tool that begins sermons lists what is passed to it on
the command line, as `[takes.<name>]` with `about` and, if it must be given,
`required = true`. `uv run kit start FLOW --name value` hands them over as `job.args`.

**Set-up.** Each `[[setup]]` item is one thing that must be true before the tool can
run:

| Key | What it holds |
| --- | --- |
| `what` | What must be true, as a plain statement. |
| `check` | How the kit can tell. See below. |
| `how` | What to do when it is not. |

| `check` | Is done when |
| --- | --- |
| `program:ffmpeg` | That program is installed. |
| `python:faster_whisper` | That Python package is installed. |
| `setting:design` | That setting has a value. |
| `secret:NAME` | A key of that name is in the environment or in `.env`. |
| `file:default.jpg` | That file is in `resources/<tool>/`. |
| `confirm:trial_post` | Someone has written `trial_post = true` under `[setup]` in `config/<tool>.toml`. For what only a person can vouch for. |
| `tool:model_here` | The function `model_here(settings)` in the tool's `tool.py` returns true. For what the tool does by itself on its first run, such as downloading a model: the `how` says what the first run will do and what to allow for it. |

A step whose tool lacks set-up is not run; the kit says what is needed first. A
`confirm:` item does not stop a run, since the trial it asks for is itself a run, and
nor does a `tool:` item, since the run does it. `uv run kit check` warns until each is
done.

### What a program is given

A program's `tool.py` has one function. Which one depends on the task:

| The task works on | Function | Hands back |
| --- | --- | --- |
| One sermon (most tasks) | `run(job)` | A dictionary with a key for each piece. `{}` for a task that gives nothing. |
| Every sermon that is ready, at once (sending the data) | `run_all(job)` | The same; usually `{}`. |
| No sermon yet: it begins them | `start(job)` | A list, with one entry for each sermon found. |

A tool that takes many minutes may have a second function, `minutes_for_an_hour(job)`. It
returns the least and the most minutes it takes for an hour of the recording, such as
`(10, 40)`, or `None` when this one is quick. The kit says so before the step begins, so that
no agent gives it a time limit.

`job` holds everything the tool may use:

| | |
| --- | --- |
| `job.needs` | Each piece the task needs or uses, where the sermon has it. A recording, a video or a picture is `{"file": full path, ...}`. The transcript is `{"model", "duration", "segments"}`, each segment `[start, end, text]`. `media` and `posts` are lists ([the data format](data-format.md#where-the-recording-exists-media)). |
| `job.settings` | The settings in force. |
| `job.church` | `church.toml`, as a dictionary. `job.church["church"]["name"]` is the church's name. |
| `job.record` | The whole record, to read. Do not write to it; hand pieces back. `from kit import copies` has what is worked out from it: `copies.playable(job.record)`, `copies.length(job.record)`, `copies.posted(job.record, "youtube")`. |
| `job.gives` | The pieces this run is asked for. |
| `job.work` | The working folder, `work/<id>/`. Recordings and other large files go here. It stays on this machine. |
| `job.folder` | This step's own folder inside it, for scratch files. |
| `job.resources` | `resources/<tool>/`: the files the church keeps for this tool. |
| `job.log("...")` | Print a line of progress. |
| `job.tell("...")` | Print something a person should know before they approve what is made. It is said again with the next pause. |
| `job.batch` | For `run_all`: the sermons this run is for. |
| `job.args`, `job.records` | For `start`: what was passed on the command line, and every sermon there is. |

The rules a program keeps:

- **Hand pieces back; do not save them.** Return `{"picture": {"file": path}}` and the
  kit copies the picture in, notes what filled it, and refuses anything that does not
  fit the contract (`'speaker' is not something 'Make a slide' gives. It gives: picture.`).
- **Never guess.** Return `None` for a piece that could not be found or made.
- **Stop in plain words.** `raise SystemExit("The recording is silent, so there is nothing to level.")`
  is shown to whoever ran the step, and the step stays to be done.
- **Say "not yet" when that is all it is.** When what the job works from has simply not come,
  `from kit import runner`, then `raise runner.NotYet("the form has not been sent back")`. The
  step waits and says so, nothing counts as failed, and the next `uv run kit go` tries again.
  The reason is kept in `work/`, on this machine, and so is what `job.tell` is given.
- **Expect company.** `job.folder` is this step's alone. `job.work` is shared with the
  sermon's other steps, so give a file you write there a name of its own.
- **Keep large files in `job.work`.** Hand back the file's path. The kit keeps recordings,
  videos and subtitles out of the repository, and compresses a picture to fit.
- **Do nothing twice.** A step may be run again. Write over your own earlier file; do
  not make a second one.
- **Keep keys out.** A key comes from the environment: `from kit.settings import secret`,
  then `secret("NAME")`, with a `secret:NAME` set-up item. Never print it, and never
  write it to a file.

`from kit import media` has helpers for recordings: `media.probe(path)` says what a file
is, `media.ffmpeg(...)` runs ffmpeg and stops it if it gets stuck, `media.download(url,
path)` fetches a file. Where ffmpeg is to write AAC sound, give it `"-c:a", "aac",
*media.AAC_CODER`: left to itself, one version of ffmpeg never finishes on some
recordings. Code may be split across files in the tool's folder (`from . import helper`).

<a id="a-tool-that-begins-sermons"></a>
### A tool that begins records

`start(job)` returns a list. Each entry has the pieces found for one sermon, and how to
recognize that sermon if it already has a record:

```python
def start(job) -> list[dict]:
    return [{
        "pieces": {"title": "The Good Shepherd", "date": "2026-03-08",
                   "media": [{"at": "podcast", "kind": "audio", "id_there": "episode-41", "url": "https://example.org/41",
                              "file_url": "https://example.org/41.mp3", "duration": 2412}],
                   "posts": [{"at": "podcast", "when": "2026-03-08T18:30:00+00:00"}]},
        "match": {"place": "podcast", "id": "episode-41"},
    }]
```

`media` says where the recording is, and `posts` that it was put out there: leave `posts` away for a copy that only
exists. `match` is `{"place": name, "id": the place's own id}` for something found where it is
posted, or `{"original": file name}` for a recording handed over. A recording for a day that
has a sermon begun and no recording yet joins that sermon: the kit does this from the date,
and asks when it cannot tell which. A sermon that is already known is refreshed, and only in the pieces this same tool gave it; a person's
word and other tools' work are left alone. `tools/import-podcast/` and `tools/take-in/`
are the ones to read.

For another type (`"on": "service"` in the task), each entry has the `pieces`, and `source`:
`{"from": "churchtrac", "id": its id there}`. The same thing read again is known by that, or by the pieces its type is
told by. What changed there is taken; what a person changed here stays, and is said.

An agent's tool (`kind = "agent"`) that begins records of another type needs no `start`: its job says what to hand back, one or a list, and what comes
back is taken in. Two functions, where it has them, stand on either side of that. `given(job)` returns the entries when a person gave them with the
command, and otherwise `None`; `take(job, found)` looks at what was handed back and returns what is to be taken in, or raises
`runner.Refused([...])` with the reasons, and the answer stays to be corrected. `tools/find-clips/` is the one to read.

A tool that begins sermons through a provider (`kind = "provider"`) calls
`job.through(...)`. When the way in fails, the kit writes the agent a job to repair it
or fall back, in `work/_kit/<step>/job.md`, and nothing is begun. Its way in has to be a
program, unless the tool lets the agent do the provider's part: then it has a
`hand_back(job)` that returns, in words, what the agent hands back and where, and its
`start(job)` raises `runner.AgentsJob(hand_back(job))` when it has nothing handed back
yet. The kit writes that job in the same place, and `start(job)` reads what was handed
back on the next run. `tools/take-from-storage/` is the one to read.

### A job for the agent

An agent's tool is a `tool.toml` and a `prompt.md`. The prompt is the description any
agent follows, so write it for an agent that has never seen the church: what to do, what
to use, the rules, and what to hand back.

`custom/tools/questions/tool.toml`, for the task made above:

```toml
task = "custom-write-questions"
kind = "agent"
title = "Write small group questions"
about = "The agent reads the sermon and writes questions for small groups to talk over."
best = "A church whose groups discuss Sunday's sermon."
cost = "The agent's own time."

[settings.how_many]
about = "How many questions to write."
default = 5
```

`custom/tools/questions/prompt.md`:

```markdown
Write $how_many questions for the small groups of $church to talk over after hearing
this sermon.

- Ask about what the sermon taught and what to do about it, in that order.
- Each is one sentence, and can be answered by someone who heard the sermon once.
- Use only what the sermon says. Do not bring in other passages or teaching.
```

In the prompt, `$name` is replaced by the setting of that name. `$church` is the
church's name, `$gives` the pieces asked for, and `$resources` the tool's folder in
`resources/`. Write `$$` for a dollar sign.

When the step comes up, the kit writes the job for the agent: the prompt with the
settings filled in, the exact shape of the answer (taken from the pieces the task
gives, so here `{"custom-questions": [...]}` with a list of text), and the material (every piece the task needs or uses
that the sermon has). The agent writes its answer to a file, and the kit checks it
against the contract like any other tool's
([Working with an AI agent](ai-agents.md)). `uv run kit tool custom-questions --prompt`
prints what the agent will be asked.

Two optional functions in a `tool.py` beside the prompt change that:

- `prepare(job)` builds the job itself, and returns
  `{"instructions": text, "material": text}`, with `"image": (mime type, bytes)` when
  there is a picture to look at. `tools/write-posts/tool.py` is a short one.
- `finish(job, text)` reads an answer written as prose (`answer = "text"`) and returns
  the pieces. `tools/read-transcript/tool.py` does this.

### A transcriber of your own

A tool that does the task `transcribe` with another program than Whisper need not copy what the kit does around it.
`kit/hearing.py` finds and fills stretches without words, leaves out what the program says again and again, sets the times right
and makes sentences. `kit/sound.py` measures the recording and makes a very quiet one louder in a copy. Your tool gives them the
hearing alone: an object with the length of the recording (`length`) and three ways to hear it, or four.

```python
# custom/tools/hear-it/tool.py
import tempfile
from pathlib import Path

from kit import edges, hearing, sound, unheard


class Reading:
    def __init__(self, file):
        self.file, self.length = file, ...   # how long it is, in seconds

    def on(self, start, before):
        """All of it from `start`, in order: gives each line as it is heard. `before` is the text before it."""
        yield hearing.Line(start=0.0, end=2.1, text=" Good morning.", words=[(0.0, 0.8, " Good"), (0.8, 2.1, " morning.")])

    def alone(self, start, end):
        """The lines in one stretch, with nothing said of what comes before it."""
        return []

    def again(self, start, end, before):
        """The words of one stretch, for its punctuation. A program that never leaves it out gives nothing."""
        return []


def run(job):
    file = job.needs["recording"]["file"]
    levels = unheard.loudness(file)
    for line in sound.cautions(sound.keep(job.work, file, levels)):
        job.log(f"caution: {line}")
    with tempfile.TemporaryDirectory(dir=job.work) as folder:
        copy, _ = sound.for_hearing(file, levels, Path(folder))
        transcript, words = hearing.transcribe(Reading(copy), unheard.sound(levels))
    edges.keep_words(job.work, edges.joined(words))   # when each word was said: a cut goes by it
    return {"transcript": {"model": "the program's name", **transcript}}
```

Each word is its start, its end and its text, with a space in front where a word begins, and all times are in seconds from the start of
the recording. Where the program itself doubts that a line was said, give it `unsure=True`: it is left out, and noted in `invented`.

A program that first looks for speech, and passes over what does not sound like it, misses what is said between songs. Give it a fourth
way, `unfiltered(self, start, end)`: the lines in one stretch, songs and all, with nothing passed over. The kit asks for it where a long stretch
still has no words, and keeps what was spoken. A program that passes over nothing leaves it out.

`tools/transcribe/` is a whole one. It also transcribes one channel alone where two cancel each other (`sound.cancelling`,
`sound.one_channel`).

## A provider

A provider is an outside system and the ways in to it
([Providers and ways in](providers-and-ways-in.md)). Write one when the church's work
reaches a system the kit has no provider for. It keeps how to get in out of any one
tool, and out of the agent's memory.

A provider is a folder, `custom/providers/<name>/`, with a `provider.toml` and one file
for each way in.

### One that is instructions alone

The first version of a provider is often what the agent found on its first visit,
written down in order. That is already worth having: the next visit starts from it.

```toml
# custom/providers/office-calendar/provider.toml
title = "The office calendar"
about = "The calendar the church office keeps: who is serving when, and which rooms are taken."

[services.rota]
title = "Rota"
about = "Who is down to do what, on which day."

[services.rota.actions.read]
about = "Read who is down to preach, lead and serve on a given day."
hands_back = "Each role and who has it, by role only."

[[ways]]
name = "website"
kind = "agent"
about = "The agent reads it in a browser, signed in to the church office's account."
needs = "A browser the agent can use that stays signed in."

[[ways.setup]]
what = "The agent has read next Sunday's rota and a person has confirmed it is right"
check = "confirm:read_once"
how = "Read it, and say it back to the person in the chat."

[settings.account]
about = "Which account to be in, in words."
default = ""
```

```markdown
<!-- custom/providers/office-calendar/website.md -->
Work in a browser, signed in to the church office's account: $account. If you are
asked to sign in, stop and tell a person.

What this system holds about people is private. Read what the job asks for and no
more. Never copy a name, an address or a phone number into the repository.

## rota.read

1. Open the calendar named **Serving**, and choose the day.
2. Each entry is a role, then who has it.

## Check

Open the calendar. You are in if the calendar named **Serving** is in the list. Change nothing.
```

What goes where:

| In `provider.toml` | What it is |
| --- | --- |
| `title`, `about` | What the system is, in a sentence. |
| `[services.<name>]` | Something it offers, with a short `title` and an `about`. Use a name the kit already has where one fits (`repository`, `posting`, `importing`, `notify`, `storage`, `answering`, `service-planning`), with the same title as the kit's providers give it (`uv run kit check` says when two differ), so the kit's tools can use your provider. |
| `[services.<name>.actions.<action>]` | One thing that can be asked of it: `about`, and `hands_back` in words. On `posting.post`, `picture = "square"` says the place crops art to a square: the kit then hands over a square copy of the sermon's picture. |
| `at` under `[services.notify]` | For a way to reach one person: what they are called there, in words ("their address"). It is then asked for with each [person](people.md) who has that way. |
| `[services.people]`, action `list` | For a system the church's list of people is read from: a program that returns rows, each with Name, and Title and Email where there are any ([People](people.md#where-people-are-kept)). |
| `[[ways]]` | A way in: `name`, `kind` (`"agent"` for instructions, `"program"` for code), `about`, and `needs`, which says what a church must have for it. List them in the order you would prefer them. A way for only some of the services lists them: `services = ["importing"]`. |
| `[[ways.setup]]` | What must be true before that way is used: `what`, `check` and `how`, as for a tool. `needed_for = ["posting.clip"]` keeps one to those actions, and `not_for = [...]` keeps it from them: a sermon posted as a trial says nothing of a clip. |
| `[settings.<key>]` | A setting of the provider: `about` and `default`, and `needed_for = ["service.action"]` for one that only those actions cannot do without. `way`, `fallback` and `setup` are the kit's own words. |

A way whose kind is `agent` needs a file named for it beside `provider.toml`:
`website.md`, `built-in.md`. What stands before its first heading applies to every
action. A heading `## <service>.<action>` holds what is said for that action, and
`## Check` says how to tell the way works without changing anything. A provider's code
may also have `cautions(need, settings, confirmed, needs)`, which returns what the place
will refuse this sermon (a video too long, a picture it will not take); the kit puts it
at the top of the agent's job, before anything is done. `$name` in the
file is filled from the provider's settings.

The provider is then `custom-office-calendar`: its settings are
`config/custom-office-calendar.toml`, the agent's notes are
`resources/custom-office-calendar/notes.md`, and `uv run kit provider custom-office-calendar`
shows all of it. With no tool that uses it, the agent still reads it there before it
goes in. A tool that does use it is a job for the agent that says, in its `prompt.md`,
to read the schedule through the provider.

### Its page

Give the provider a page, as each of the kit's has ([The providers](providers.md)): a
`guide.md` beside `provider.toml`, written for the church and its agent, with no
heading of its own at the top. The kit's providers use the same six parts, and a
church's should too: what it is for; which way in to choose and why; what to have ready;
what to ask the agent to do, written so the church can hand it over as it stands; what
only a person can do, and where the agent stops and hands back; and traps.

`uv run kit reference` then writes `custom/providers/<name>/README.md`: the provider's
title, the guide, and its ways in and settings read from `provider.toml`. GitHub shows it
when anyone opens the folder. Write links in `guide.md` as they will work from that
folder. `uv run kit check` warns when the page is missing or no longer matches.

### One with a program

A way whose kind is `program` is a function in `provider.py`, beside `provider.toml`.
Its name is the way, the service and the action, joined with underscores, with any
hyphen written as an underscore:

```python
"""Vimeo: uploading a video with a token."""

from __future__ import annotations

from kit.settings import secret


def token_posting_post(settings: dict, log=print, title="", words="", file="", picture="", subtitles="", **what) -> dict:
    key = secret("VIMEO_TOKEN")
    ...  # look for it first: never post twice
    return {"id_there": "...", "url": "https://vimeo.com/...", "when": "2026-03-08T18:20:00+00:00"}


def token_check(settings: dict) -> str:
    """Read the account back. Changes nothing."""
    return "signed in as the church's account"
```

A program is given the provider's settings, and whatever the tool that works through it
passes. `post` passes `place`, the `title` and `words` written for that place, `file`
(the video, or the recording when there is no video), `picture`, `subtitles` and `date`,
each a full path or empty; it files what comes back under the place's name. `save`
passes `message`. `import-podcast` passes nothing and reads the feed that comes back.
`import-youtube` passes `skip` (the ids it already has) and `limit`, and reads back
`listed`, `videos`, `skipped`, `left` and `held`, as [YouTube's page](providers/youtube.md#reference)
describes. `fetch-recording` passes `url`, `want` (`"audio"` or `"video"`), `height`
and `folder`, and takes back the downloaded file's path. Take what you use by name and let `**what` hold the rest.
`providers/facebook/provider.py` in the kit is a whole one to read.

`<way>_check` is what `uv run kit provider NAME --check` runs for that way. A program
takes its key with `secret("NAME")`, which reads the machine's environment and `.env`,
and declares it in the way's set-up: `check = "secret:VIMEO_TOKEN"`.

When a program fails, raise an error that says what went wrong in plain words. The kit
gives those words to the agent, with the steps to repair the way and the next way to
fall back to.

### Another place to post

A place to post is a provider that offers `posting.post`. The kit's one posting tool,
`post`, then uses it, and no new tool is needed.

1. Write the provider in `custom/providers/vimeo/`, offering
   `[services.posting.actions.post]`, with at least one way in. Its instructions say
   what posting there involves, and what comes back: `id_there`, the place's own id for the post; a `url` that begins
   `https://`; and `when` it went up, with its zone.

   Offer `[services.posting.actions.find]` as well: how to look in the place for a
   sermon's post, made by hand or by an earlier try, and bring back the same three. A
   way that is instructions puts it under `## posting.find`, and the kit gives it to the
   agent ahead of every post, so nothing is posted twice; it also lets the tool
   `find-post` pick up a post the church made by hand. A program has
   `<way>_posting_find(settings, title="", words="", date="", **what)`, which hands back
   the post or `{}`; `post` asks it before it posts. It is also handed `kept`, the name of a file of its own in `work/`: a place
   whose last request can be lost on the way writes there which post it sent off, and asks after that one the next time.

   For [clips](clips.md) of a sermon the place offers `posting.clip` and `posting.find-clip` in the same way, and the
   tool is `post-clip`. A place that takes its label for what AI made only on a post that is up offers `posting.label`: a function
   `<way>_posting_label(settings, id="", url="", **what)`, which stops nothing and hands back `labelled`.
2. Choose the way in `config/custom-vimeo.toml`.
3. Have the words written for the place: in the flow's `write-posts` step,
   `with = { places = ["youtube", "vimeo"] }`. `post` is given the wording for its own
   place, and waits until there is some.
4. Add the step to the flow, after the pause and whatever makes the video, and run
   `uv run kit flows write`:

   ```toml
   [steps.vimeo]
   tool = "post"
   with = { place = "vimeo", provider = "custom-vimeo" }
   ```

Post one sermon as a trial and show the church before confirming it
([Posting your sermons](publishing.md)).

### Somewhere else to keep the repository

A provider that offers `repository.send` and `repository.fetch` can stand in for `github`. Its `send` must
send every changed file under the paths it is given, pictures included, and must be
able to remove and rename a file, not only add one. `fetch` brings in what others saved, for
`uv run kit pull`. Name it in `config/save.toml` as
`provider`. The kit's own, `providers/github/provider.py`, is the model.

### Somewhere else to send what is made

A provider that offers `delivery.send` takes what the kit made: the website, a bulletin, slides, a video.
The tool `send` then uses it (`to = "custom-office-printer"`). It is given `what` it is, its `name`, and `file`, the full path
of the file, or of the folder for the website. `providers/folder/provider.py` is a short one to read.

Write the steps that made any key in `agent/setup.md`, and why the provider exists in
`agent/decisions.md` ([`agent/README.md`](../agent/README.md)).

## A check

`uv run kit check` holds every sermon to the kit's rules before the website is
published: a record is well formed, a transcript is where the record says. A check of
the church's own adds a rule of the church's. It is the thing to reach for when the
church says "this must never go out without...", and when a mistake has been made once
and should not be made again.

`custom/checks/has-passage.toml`:

```toml
title = "Every sermon has a passage"
about = "We preach through books, so a sermon with no passage is a mistake."
level = "error"
sermons = "public"
since = "2026-01-01"
needs = ["passage"]
```

| Key | What it holds |
| --- | --- |
| `title` | Required. The rule, in a few words. It is shown beside whatever the check finds. |
| `about` | Why the church has the rule. |
| `level` | `"error"` (the default): the website is not published until it is put right. `"warning"`: it is reported, and nothing is stopped. |
| `sermons` | `"public"` (the default): sermons that are on the website. `"all"`: every record. |
| `since` | Only sermons dated on or after this day. Leave it out for every sermon. |
| `needs` | Pieces each sermon must have. |
| `places` | Places each sermon must be posted to, by the names they have in the church's flows: `places = ["youtube", "spotify"]`. |
| `[shape.<piece>]` | More that a piece must fit, as JSON Schema, on top of the piece's own shape. |

A rule about a piece's shape, saved as `custom/checks/short-title.toml`:

```toml
title = "Titles fit on a slide"
level = "warning"

[shape.title]
maxLength = 60
```

For a rule those cannot say, put a Python file beside it with the same name. Its
`check(record)` is given one sermon's record and returns a line for each thing wrong.
`custom/checks/named-in-full.py`, beside `named-in-full.toml`:

```python
def check(record) -> list[str]:
    speaker = record.get("speaker", "")
    return [] if " " in speaker else [f"the speaker is {speaker!r}, not a full name"]
```

What a check finds is reported with the sermon and the rule:

```
data/sermons/2026-03-08-the-good-shepherd.json: has no passage (custom-has-passage: Every sermon has a passage)
```

`uv run kit checks` lists the church's checks, and the ones that come with the kit,
which a church turns on and does not have to write ([Checks](checks.md)). Look there
first. A check only reads. It never changes a
record; putting a sermon right is a person's or a tool's work
([Fixing things](fixing-things.md)).

Begin a new rule as a warning, or with `since` set to today, unless every old sermon
already passes it: an error on a sermon from years ago stops the website being
published until someone goes back and fixes it.

## A tool that makes something

Most tools add to what is kept. One called `make-...` reads it and gives files:
the website ([the Sermon Indexer](../tools/make-website/README.md)), a bulletin, a video.
A church's own might be a printed index for the church library, or a page of this term's
sermons.

It is a tool like any other, for a task of the church's own that works on many sermons at
once (`custom/tasks/titles.json`):

```json
{"name": "titles", "title": "List the titles", "about": "A plain list of every sermon.", "scope": "collection"}
```

`custom/tools/make-titles/tool.toml`:

```toml
name = "make-titles"
task = "custom-titles"
kind = "program"
title = "A plain list of titles"
about = "Every sermon's date and title in one text file, for the church office."
reads = ["title", "date"]

[settings.heading]
about = "The first line of the list."
default = "Sermons"
```

`custom/tools/make-titles/tool.py`:

```python
from kit import records


def run_all(job) -> dict:
    lines = [job.settings["heading"]]
    lines += [f"{r['date']}  {r['title']}" for r in job.batch if records.is_public(r)]
    (job.work / "titles.txt").write_text("\n".join(lines), encoding="utf-8")
    job.log(f"{len(lines) - 1} sermons listed")
    return {}
```

`uv run kit make titles` makes it from everything the church has (here in `work/_kit/titles.txt`), and it can be a step of a
flow. `job.batch` is every record of the type its task works on. `reads` lists the pieces it uses, so that a person can
see what it depends on.

`uv run kit send` does not take what a tool of the church's own made: it takes the website, and the kit's own pieces that are files
(`uv run kit pieces`). To get such a file to somebody, have the tool write it where it is needed, or make the next step a job for the agent that
hands it over.

## Before you rely on it

- `uv run kit check` reports anything in `custom/` that is not well formed, in plain
  words.
- `uv run kit tool NAME` shows a tool's settings in force and each set-up item, done or
  to do.
- `uv run kit use NAME SERMON` runs a tool on one sermon outside any flow. Add
  `--setting value` to try a setting for that run.
- Run it on a real sermon, of the real size, before the flow depends on it.
- Say why it exists in `agent/decisions.md`, so that whoever looks after the church's
  kit next knows it is there on purpose.

Never change anything that came with the kit (`tools/`, `contracts/`,
`kit/`): an update replaces it, and your change with it. To do what one of the kit's
tools does differently, copy its folder into `custom/tools/` and change the copy.

Everything in `custom/` is saved in the church's repository. A key or a password never goes in it.

## Giving it back to the kit

Everything in `custom/` is in the kit's own formats so that it can become part of the
kit. A tool, a task, a piece or a check that another church could use is welcome, and
so are fixes.

- The project is at
  [github.com/solafide-dev/church-kit](https://github.com/solafide-dev/church-kit). Open
  an issue to talk a change over, or a pull request with it.
- In the kit, the thing loses its `custom-` and may be given a better name. A church
  that made it keeps its own copy under the old name for as long as it likes.
- `uv sync`, then `uv run pytest` runs the tests, and `uv run kit check` checks the
  starter itself. A tool in the kit has a test in `tests/`.
- After changing a contract or a `tool.toml`, run
  `uv run kit reference`, which writes the reference pages again, and
  `uv run kit flows write` for the example flows' pages.
- Scripture text in the kit must be public domain or licensed for this use. Copyrighted
  translations such as the ESV are never stored, shown or processed.
- Add a line to `CHANGELOG.md` saying what changed and what a church has to do.
