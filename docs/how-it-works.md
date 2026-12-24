# How it fits together

ChurchKit is a way of writing a church's work down so that an agent, a person or a
schedule can do it the same way every week. This page explains the ideas it is built
from, says who does which work, and lists the commands.

There are three parts:

- **The kit itself:** **flows**, which say what is done and what each step waits for;
  **tools**, which do each step; and **providers**, which are the outside systems the work
  reaches and the ways in to each. None of these knows what a sermon is.
- **The data:** what the kit keeps, in **pieces**, and the **tasks** done on it. Each kind
  of thing it keeps is a **type**: a sermon, an order of service, or one of the church's own.
- **Products:** what is made from that data for people to use. The sermon website is
  the first.

## A flow is the church's job

A **flow** is a file in `flows/`, such as `flows/sunday.toml`. Each step names the tool
that does it:

```toml
[steps.recording]
tool = "hand-over"

[steps.transcribe]
tool = "transcribe"

[steps.read]
tool = "read-transcript"

[steps.approve]
pause = "Someone from the church looks at the title and the summary, and says they can go out."
after = ["read"]
```

**A step is done as soon as what it needs is there.** The kit knows what each tool needs, so
it works out most of the order itself: transcribing needs a recording, so it waits for the
step that brings one. `after` is written where the needs cannot say it. Steps that do not
wait for each other can be done at the same time. A **pause** is a step with no tool: it
holds everything after it until a person says yes.

So nothing depends on the day. A sermon can begin at its date, before anyone has recorded
anything, and each job is done when the title, the passage or the recording it was waiting
for comes in. `uv run kit next` says what to ask people for, and which jobs wait for it.

**When something changes, what was made from it is made again.** A title corrected on
Saturday opens the slide again, and the video after it, and asks again for a yes that was
given to the old one. What is posted is never posted twice, and a sermon that is finished
stays finished.

An agent reads a flow and follows it. A program reads it with no thinking at all: to check
that every step has what it needs, to say what is next, to run the steps that are programs,
and to draw it (`uv run kit map`).

![A flow drawn from the top down, with the steps that can be done side by side standing side by side](pictures/flow.png)

Most flows work on a sermon: each sermon goes through the steps, and its record notes
each one as it is done. A flow that says `on = "service"` works on orders of service. One
that says `on = "church"` runs for the church as a whole: a reminder to whoever preaches
next, a rota. [Flows](flows.md) has every detail, and examples come with the kit in
`flows/examples/`.

## A tool does a step

A **tool** is a folder in `tools/`. It names the task it does, and it is one of four
kinds:

| Kind | Who does the work | Examples |
| --- | --- | --- |
| A program | Code. It runs with nobody there. | `transcribe`, `level-audio`, `slide-plain`, `make-video` |
| The agent's | The agent running the kit, following the tool's written description. The agent is the provider that answers these unless the church chooses another; for a few, a model such as Google's Gemini can do it instead, so that no agent is needed. | `read-transcript`, `write-posts`, `slide-designed` |
| A person's | Someone hands something over. | `take-in` (a recording), `plan` (what will be preached) |
| Through a provider | Code or the agent, according to the way in the church chose to the outside system. | `post`, `send`, `find-post`, `import-youtube`, `fetch-recording`, `take-from-storage` |

More than one tool can do the same task. `slide-plain` draws the same clean layout every
week with no set-up. `slide-designed` has the agent make each slide in the church's own style,
starting from its colours and fonts and learning from what the church says at approval. Both do "make a slide"; a church's flow names the one it wants.

Every tool says where it works best, what it costs, the settings it has, and the set-up
it needs before it can run. [The tools](tools.md) lists all of them.

A tool's settings have defaults. A church changes one in `config/<tool>.toml`, and a
single step of a flow can change it again for that step alone. What an agent is asked
can be shaped the same way. [Settings](settings.md) explains.

## A provider is an outside system, and the ways in to it

The church's files are kept on GitHub. Its recordings arrive in a Google Drive folder.
Its sermons go to YouTube, Spotify and Facebook, and the ones already posted come in from
YouTube or a podcast's feed. Its people are asked things by email. Each of those is a
**provider**: a folder in
`providers/` that says what the system can be asked to do, and every way of getting in
to it.

A tool that reaches outside does not carry that knowledge itself. `post` knows which
video, which title and which words; `import-youtube` knows what a video says about its
sermon; the `youtube` provider knows how to get in to YouTube, for both. So one `post` tool serves every place, and a new place needs a provider and
nothing else.

A provider's ways in are of three kinds: a program with a key, the agent's own built-in
connection, or the website, with what the agent will see written out in order. **The
church chooses one way in to each provider when it is set up**, in
`config/<provider>.toml`. What the agent learns there it writes in
`resources/<provider>/notes.md`, and the kit hands those notes back with every job.

When the way a church chose fails, the work is not dropped. The agent is given what
failed and what to do: repair it, or fall back to another way the church has set up,
and tell the church. [Providers and ways in](providers-and-ways-in.md) explains all of
it, including how the church is told and asked things, and who may ask the agent for
what. [The providers](providers.md) lists them.

## The sermon's data is the heart of the sermon work

Everything else in the kit exists to fill in, check or use one thing: what the church
knows about each sermon.

Each sermon has a **record**, a small file in `data/sermons/`. It holds the sermon's
title, date, speaker and passage, its summary and topics, where it is posted, and so on.
Each of those is a **piece**. A piece has one fixed shape, so every tool and every agent
reads and writes it the same way. Larger pieces have a file of their own that the record
points to: the transcript in `data/transcripts/`, the picture in `data/pictures/`.
Recordings and videos are too large for a repository, so they stay in `work/` on the
machine doing the work and are never sent to the repository.

Beside each piece, the record notes **what filled it**: a person, a tool, or an agent
(and which model). Three rules follow from that, and they hold everywhere:

- **Nothing is guessed.** A piece a tool cannot find is left empty, and the sermon waits
  for another tool or a person.
- **A person's word stands.** If a person gave a sermon its title, no tool replaces it.
- **Everything handed back is checked** against the piece's shape before it is saved. An
  answer that does not fit is refused, with the reason.

[Pieces and tasks](tasks.md) lists every piece. [The data format](data-format.md) shows
a whole record.

## A sermon is one type of data

What is kept about a sermon, and what tells one sermon from another, is written in a small
file that says what a sermon is. An order of service has another. That is a **type**, and
flows, pauses, checks and pictures work the same for every one of them. A church can make
its own: a retreat, a class, a baptism. [Data types](data-types.md) shows how.

A type also says where its records are kept. Sermons are kept in `data/` and are public.
Orders of service hold people's names and the words of songs, so they stay in `work/` on the
machine that made them.

## A task is one job, with a contract

A **task** is one job done on a sermon, or on another thing the kit keeps: "transcribe", "level the audio", "make a slide",
"post to a place". Its **contract** says:

- what it **needs** before it can run (transcribing needs a recording);
- what it **uses** when the sermon has it (transcribing uses the speaker's name as a
  hint);
- what it **gives** (a transcript), and what it gives only when it is there to be found
  (reading a transcript always gives a summary, and gives a passage when the sermon is
  preached from one);
- what it **changes** (levelling changes the recording);
- what **shows** in the thing it makes (a slide shows the title, the passage, the speaker
  and the date), so that the kit knows when to make it again.

A task says nothing about how the job is done. That is a tool's business.

## A product is made from the data

Tools change a sermon's data: they fill pieces in and put them right. A **product** only
reads it. It takes every sermon's record and makes something for people to use, and it
never writes to a record. So a product is not a step of any flow. It is built whenever
the data has changed.

The kit comes with one product, the
[Sermon Indexer](../products/sermon-index/README.md): the church's sermon website, with
a page for every sermon that has a title, a date, and somewhere to play or a transcript
to read (once it is approved, where its flow has a pause before it publishes), and search across every
transcript. It lives in `products/sermon-index/`, and it has guides of its
own, because a church may want the website and little else.

Products ship inside the kit for a reason. A product depends on the exact shape of the
data, and the data's shape is the kit's to define. Shipping them together means the
website a church has always fits the data its tools make, and one update moves both.

GitHub builds and publishes the website each time the church's repository changes: the
last step of most flows is `send`, which saves the new data to the repository, and a few minutes
later the page is live
([Putting it online](../products/sermon-index/docs/online.md)).

Other people's products, such as YouTube and Spotify, are different again. They are
providers: the kit posts to them, and notes on the sermon's record where each post is.

## What a church makes for itself

The kit's pieces, tasks, tools, providers and product cover the usual work, and no kit
covers every church. A church makes its own in the folder `custom/`, in the same
formats as the kit's:

| In `custom/` | What it is |
| --- | --- |
| `types/` | Something other than a sermon that the church keeps and does work on. |
| `pieces/` | A piece of data of the church's own, held to its shape like any other. |
| `tasks/` | A job the kit has no task for. |
| `tools/` | A tool: for one of the kit's tasks, done the church's way, or for a task of its own. |
| `providers/` | An outside system the kit has no provider for, such as the church's management system, and the ways in to it. |
| `checks/` | A rule of the church's own that every sermon is held to before the website is published. |
| `products/` | Something else made from the data. |

Each is called with `custom-` in front of its name (`custom-slide-by-book`), so it can
never be mistaken for, or replaced by, something that comes with the kit. An update
leaves `custom/` alone. What proves useful in one church's `custom/` can later become
part of the kit, under a plain name, for every church.
[Make your own](custom.md) shows how each is made.

## Who starts it, and who does what

**Nothing in the kit runs by itself.** There is no timer in it and nothing that calls an
agent. Whoever is there calls the kit: an agent, a person at a keyboard, or a schedule.

Two commands do nearly all of it:

- `uv run kit go` does every step that a program can do, for every sermon that is not
  finished, and then says what is left.
- `uv run kit next` says what to ask people for, and what is waiting, and for whom: the
  agent, or a person.

When a step is the agent's, the agent asks for the job (`uv run kit do SERMON STEP`),
does it, writes its answer to a file, and runs the same command again so the kit can
check the answer and save it. [Working with an AI agent](ai-agents.md) shows one from
start to finish.

So a church can run the same flow in different ways:

| Who runs it | What happens |
| --- | --- |
| An agent with its own computer | It runs `go`, does its own steps, asks a person at the pauses, and carries on. Nobody else touches anything. |
| A person with a coding agent | The person starts it; the agent does the thinking steps. |
| A person alone | They run `go`. With `answered_by = "gemini"` set on the thinking tools, a free Gemini key does those steps, so only posting is left to do by hand. |
| A schedule | A timer runs `go --start`. With Gemini doing the thinking steps, a flow with no posting in it finishes with nobody there. See [Running it on a schedule](on-a-schedule.md). |

An agent is not required to manage the kit. It is the easiest way to do the steps that
need judgement or a signed-in browser, and for someone who is not technical it is the
easiest way to do all of it.

## What leaves the church's machine

The kit has no server, and reports to nobody. A recording is transcribed on the machine
itself. What a step sends goes to the provider that step is for: a post to the place it is
posted, the data to the church's repository, and, where the church chose Gemini for a thinking
step, that step's material to Google. The agent that runs the kit is a product of its own: what
it reads, it reads under its own maker's terms.

Some things are fetched: the kit's programs when they are installed, the Whisper model once, a
recording or a feed that a step asks for. A site that is asked for something sees the request.
`uv`, which installs the programs, says in it which `uv`, Python, operating system and
processor are asking, and has no setting we know of to leave that out.

Three programs the kit uses would also send something of their own accord. The kit turns each
off before it is loaded, unless the church has set the same name itself in the machine's
environment. One in `.env` does not count, since that file is for keys:

| Program | What it would do | Turned off by |
| --- | --- | --- |
| onnxruntime, which finds the speech in a recording | Send usage events to Microsoft | `ORT_DISABLE_TELEMETRY=1` |
| huggingface_hub, which downloads the Whisper model | Name the AI agent that is running it in each request, and let Hugging Face's libraries send usage data | `HF_HUB_DISABLE_TELEMETRY=1` |
| deno, which `yt-dlp` runs for YouTube | Ask deno.land whether there is a newer deno | `DENO_NO_UPDATE_CHECK=1` |

This holds for what the kit runs. A program run by itself, outside the kit, has only what is
set on the machine.

## The commands

Run them from the top of the church's folder.

| Command | What it does |
| --- | --- |
| `uv run kit check` | Checks the settings, the data, the tools, the providers, the flows and everything in `custom/`, and holds every sermon to the church's checks. Changes nothing. |
| `uv run kit build` | Builds the website, and any product of the church's own, into `dist/`. `--no-pagefind` skips the search index for a quick look. `uv run kit build NAME` builds one product. |
| `uv run kit flows` | Lists the church's flows and whether each is ready to run. |
| `uv run kit flows write` | Writes each flow's page, and `flows/README.md`. |
| `uv run kit start FLOW --name value` | Begins sermons on a flow: takes in a recording, plans a sermon that is yet to be preached, or imports from a feed, a playlist or a folder. `--another` begins a second sermon on a day that has one; `--for SERMON` says which sermon a recording belongs to. |
| `uv run kit run FLOW` | Begins a run of a flow that works for the church as a whole. |
| `uv run kit next [SERMON]` | What a person still has to give, what is next, and who does it. |
| `uv run kit map SERMON`, `uv run kit map FLOW` | Makes a picture of where a sermon stands in its flow, or of the flow alone, to look at on a phone. |
| `uv run kit go [SERMON...]` | Does every next step that a program can do. `--start` first looks for new sermons, on every flow or on the one named with `--flow`; `--limit N` works on the newest N. |
| `uv run kit do SERMON STEP` | Does one step. For an agent's step: writes the job, or takes the answer. `--again` does a finished step over. `--file PATH` hands over a file at a step that is a person's. |
| `uv run kit pass SERMON STEP --by WHO` | Records that a pause has happened, and who said yes. |
| `uv run kit set SERMON PIECE VALUE` | A person's word for one piece of a sermon. |
| `uv run kit unset SERMON PIECE` | Takes a piece off a sermon, so that a tool can fill it again. |
| `uv run kit show SERMON` | Everything a sermon has, what filled each piece, and where it is in its flow. |
| `uv run kit join FLOW SERMON...` | Puts sermons that already exist on a flow. `--missing PIECE...` picks every sermon that lacks a piece. |
| `uv run kit use TOOL SERMON` | Runs one tool on one sermon, outside any flow. |
| `uv run kit transcripts` | Finds the transcripts that may be missing words: measures each made before 0.6 against its recording, and lists those, the ones made by 0.6.0 to 0.6.2, and the ones that run on without full stops, and the lines Whisper made up in music or a pause. `--fix` transcribes them again and takes those lines out, never in a transcript a person corrected; `--hint SERMON` tries the church's hint with and without; `SERMON --put-back` lists the lines left out as made up and puts one back. |
| `uv run kit tools` | Every tool, the kit's and the church's own, and whether it is set up here. |
| `uv run kit tool NAME` | One tool or product: what it does, its settings in force, and its set-up. For a tool an agent does, `--prompt` prints what the agent is asked. |
| `uv run kit providers` | Every provider, the way in this church chose to each, and which provider does each thing the church's flows need, and why. |
| `uv run kit provider NAME` | One provider: what it offers, each way in, its set-up and its settings. `--check` tries the way chosen and each fallback, and changes nothing. |
| `uv run kit save "..."` | Saves the church's work to its repository now, outside any flow, with that note: after a change to a flow, a setting or the agent's notes. |
| `uv run kit tell "..."`, `uv run kit ask "..."` | What the agent is to do to tell the church something, or to ask it something, in the way the church chose. `uv run kit ask --missing SERMON` asks for what that sermon still needs. |
| `uv run kit requests` | Who may ask the agent for what. |
| `uv run kit products` | Every product. |
| `uv run kit tasks`, `uv run kit pieces` | The contracts, the kit's and the church's own. |
| `uv run kit checks` | The checks: the church's own, and those that come with the kit, on or off. |
| `uv run kit plan NAME --from START --want GOAL...` | Drafts a flow from what the church wants to end with. |
| `uv run kit version` | The kit's version, what changed since the church last took one in, what each version asks of the church's agent, and the entries of `agent/decisions.md` it has not read. Every command begins with the same until `--read` records it. |
| `uv run kit migrate` | Brings a church from an earlier version's layout to this one. |

`SERMON` is a sermon's id (`2026-03-08-the-good-shepherd`), any part of it that no other
sermon shares (`good-shepherd`), or `latest`. For a flow that runs for the church as a
whole, it is the flow's name. Anything that is not a sermon is called by its type and its
id: `service/2026-12-27-morning-worship`.

## Where everything is

| Path | What it is |
| --- | --- |
| `church.toml` | Who the church is, how its pages and pictures look, and how many steps are done at once. |
| `config/<tool>.toml` | The church's settings for one tool or product. |
| `config/<provider>.toml` | How the church gets in to one provider: the way chosen, any fallback, and the provider's settings. |
| `config/notify.toml`, `config/requests.toml` | How the church is told and asked things, and who may ask the agent for what. |
| `config/<tool>.prompt.md` | A prompt of the church's own for a tool an agent does, when it has one. |
| `config/<check>.toml` | What turns on one of the kit's checks, and what the church says of it. |
| `flows/<name>.toml` | A flow. `flows/<name>.md` is its page, written by the kit. |
| `data/sermons/<id>.json` | A sermon's record. |
| `data/transcripts/<id>.json` | Its transcript. |
| `data/pictures/<id>.jpg` | Its picture. |
| `data/topics.json` | The church's list of topics. |
| `data/custom-<type>/<id>.json` | A record of a type of the church's own that is kept in the repository. |
| `data/flows/<flow>.json` | The current run of a flow that works for the church as a whole. |
| `resources/<tool>/` | Files a tool's settings point at. |
| `resources/<provider>/notes.md` | The agent's own notes on getting in to a provider. |
| `branding/` | The church's logo, icons and styling for the website. |
| `custom/` | What the church has made for itself: types, pieces, tasks, tools, providers, checks and products. |
| `work/<id>/` | A sermon's recording and working files. Never sent to the repository. |
| `work/service/<id>/` | An order of service, its bulletin and its presentation. Never sent to the repository. |
| `agent/` | What the church's agent has learned and decided. |
| `tools/<name>/` | One of the kit's tools: `tool.toml`, and its code or its description. |
| `providers/<name>/` | One of the kit's providers: `provider.toml`, and a program or instructions for each way in. |
| `products/<name>/` | One of the kit's products: the website is `products/sermon-index/`. |
| `checks/<name>.toml` | One of the kit's checks: a rule a church can turn on ([Checks](checks.md)). |
| `contracts/` | The kit's types, the shape of every piece, and every task's contract. |
