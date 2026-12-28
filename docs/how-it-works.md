# How it fits together

Think of what an assistant in the church office does. They keep the records. They know how each job is done, and who to ask. They use
the tools they have, and they can log in where the church has an account. ChurchKit is those same things written down, so that an AI agent, a person or
a schedule can do the work the same way every week.

This page explains the ideas behind it, who does which work, and every command. You don't need it to use ChurchKit. For what it could do for your
church, read [What you could do with it](ideas.md).

## The five parts

| Part | What it is | For example |
| --- | --- | --- |
| **Records** | What your church keeps track of. Each one is a small file. | A sermon, an order of service, a song, a clip, a retreat |
| **Flows** | Your church's jobs, written down step by step. | "Every Sunday", "The bulletin", "Before a wedding" |
| **Tools** | What does one step. They come with the kit, or your agent writes them. | Transcribe a recording, print a bulletin |
| **Providers** | The outside systems, and how to get into each. | YouTube, Google Drive, your planning software, email |
| **People** | Who gets asked, how to reach them, and who can decide what. | The elders, whoever is running media this Sunday |

Sermons are where the kit began, and where the most is ready-made. They are one use of it. A flow works the same way whether it's about
a sermon, a service, a song, or something only your church does ([Keeping track of anything else](data-types.md)).

![A flow drawn from the top down, with the steps that can be done side by side standing side by side](pictures/flow.png)

A few more words come up in the guides:

| Word | What it means |
| --- | --- |
| **Type** | A kind of record: `sermon`, `service`, `song`, or one of your own. |
| **Piece** | One part of a record, with a set shape: a title, a transcript, the lines of a service. |
| **Step**, **pause** | One thing done in a flow, by a tool; or a point where it stops to ask a person. |
| **Task** | What a step has to do, as a contract: what it needs, and what it hands back. More than one tool can do the same task. |

## A flow is a job, written down

A flow is a file in `flows/`. Each step names the tool that does it. This one makes the bulletin:

```toml
title = "The bulletin"
on = "service"

[steps.read]
tool = "service-from-a-person"

[steps.passages]
tool = "words-for-service"

[steps.bulletin]
tool = "make-bulletin"
after = ["passages"]

[steps.approve]
pause = "Someone from the church looks at the bulletin, and says it can be printed."
after = ["bulletin"]
```

**A step is done as soon as it has what it needs.** The passages can't be filled in until there's an order of service, so that step waits for the one that
brings it. Nothing depends on what day it is. A sermon can begin at its date, before anyone has recorded anything, and each job gets
done when the title, the passage or the recording it was waiting for comes in.

**When something changes, whatever was made from it is made again.** If a hymn is swapped on Friday, the bulletin is made again,
and the kit asks for a new yes, because the old one was for a different bulletin. What's been posted is never posted twice.

A record can be on more than one flow at a time: a sermon can be on this week's, and on one that fills in what older sermons are missing. A flow can
also be about nothing in particular, like a reminder to whoever preaches next
([Work for the church as a whole](flows.md#a-flow-that-runs-for-the-church-as-a-whole)).

## What is kept

Each record holds what the thing is, who gave each part of it, and what has happened to it. A sermon's also says where the
recording can be played and where it was posted. The work still being done on it is in a second file, in `data/progress/`, which goes away when
the work is finished. [The data format](data-format.md) shows a whole one.

Four rules hold everywhere:

- **Nothing is guessed.** If a tool can't find something, it's left empty for another tool or a person.
- **A person's word stands.** No tool replaces what a person gave.
- **Everything handed back is checked** against its shape before it's saved. If it doesn't fit, it's refused, with the
  reason.
- **You can always see who gave what.** Each part says who or what gave it, when, and which version of the
  kit was in use. `uv run kit find --part transcript --before 0.7.1` lists what an older version made.

All of it is saved in your church's own private repository. Anything too big for that, like a
recording or a video, stays in `work/` on the machine ([Saving the church's work](saving.md)).

## Tools

A tool is a folder with a file that says what it does. There are four kinds:

| Kind | Who does the work | Examples |
| --- | --- | --- |
| A program | Code, with nobody there. | `transcribe`, `level-audio`, `cut-recording`, `make-video` |
| The agent's | The agent, following the tool's written instructions. A few can be answered by a language model such as Gemini instead. | `read-transcript`, `write-posts` |
| A person's | Someone hands something over. | `take-in`, `plan` |
| Through a provider | Code or the agent, by the way in the church chose. | `post`, `save`, `send`, `import-youtube` |

More than one tool can do the same task, and the flow names the one the church uses. What is drawn (the sermon's card, the slides,
the bulletin) can be made in either of two ways by the same tool: by code, from a design the church approved once, or new
each week by the agent ([Your church's look](design-language.md)). Every tool comes with settings, which a church changes in `config/<tool>.toml`
([Settings](settings.md)). [The tools](tools.md) lists them all.

## Providers

A tool that reaches outside does not know how to get in. `post` knows which video and which words; the
provider `youtube` knows how to get in to YouTube. There can be several ways in: a program with a
key, the agent's own connection, or the website, with what the agent will see written out in order. The
church chooses one when it is set up. When that way fails, the agent repairs it, or uses another the
church has set up, and says so.

<a id="make-and-send"></a>
## Make, and send

**Make** reads what is kept and gives files: the website, a bulletin, slides, a video, a song for
OpenLP. **Send** takes what was made to where it is needed: the website's public repository, a folder in
the office, the church's Drive, an email.

```sh
uv run kit make                                                       # what can be made
uv run kit make bulletin service/2026-12-27-morning-worship
uv run kit send bulletin service/2026-12-27-morning-worship --to folder
```

Both can be steps of a flow:

```toml
[steps.office]
tool = "send"
what = "bulletin"
to = "folder"
after = ["approve"]
```

If something has changed since the website was made, `send` makes it again first, and says what changed. Where
somebody says yes to the website in a pause between the two steps, only what they saw goes: if it would be another
one, it is made again and they are asked again.

The website is made and sent by GitHub each time something it shows is saved
([Putting it online](../tools/make-website/docs/online.md)). It has
[guides of its own](../tools/make-website/README.md).

## What the church makes for itself

Types, pieces, tasks, tools, providers, checks and blocks of the church's own go in `custom/`,
in the same formats as the kit's. Each is called with `custom-` in front of its name, so that it is never
mistaken for the kit's, and an update leaves it alone. What comes with the kit is a beginning. What a
church needs beyond it, the church or its agent makes ([Build your own](custom.md)).

## Who starts it, and who does what

**Nothing starts by itself.** Whoever is there calls the kit: an agent, a person at a keyboard, or a
schedule. Two commands do nearly all of it:

- `uv run kit go` does every step a program can do, and says what is left.
- `uv run kit next` says what to ask people for, and what is waiting for whom.

When a step is the agent's, `uv run kit do SERMON STEP` writes the job; the agent writes its answer to
a file; and the same command again checks it and saves it
([Working with an AI agent](ai-agents.md#how-an-agent-does-one-of-the-kits-jobs)).

| Who runs it | What happens |
| --- | --- |
| An agent with its own computer | It runs `go`, does its own steps, asks a person at the pauses, and carries on. |
| A person with a coding agent | The person starts it, and the agent does the steps that take judgment. |
| A person alone | They run `go`. With a free Gemini key it does the reading and writing as well. |
| A schedule | A timer runs `go --start` ([Running it on a schedule](on-a-schedule.md)). |

## What leaves the church's machine

The kit reports to nobody. A recording is transcribed on the machine itself. A step sends only what it
is for, to the provider it is for: a post to its place, the data to the church's own repository, and,
where the church chose Gemini for a step, that step's material to Google. The agent that runs the kit is
a product of its own: what it reads, it reads under its own maker's terms.

Some things are fetched: programs when they are installed, the transcriber's model once, the two programs that find people in a
video once where a church cuts [clips](clips.md) from it, the kit's list
of versions once a day, a recording or a feed that a step asks for. A site that is asked sees the
request. `uv`, which installs the programs, says in it which `uv`, Python, operating system and
processor are asking.

Three programs the kit uses would send something of their own accord. The kit turns each off before it
is loaded, unless the church has set the same name itself in the machine's environment:

| Program | What it would do | Turned off by |
| --- | --- | --- |
| onnxruntime, which finds the speech in a recording | Send usage events to Microsoft | `ORT_DISABLE_TELEMETRY=1` |
| huggingface_hub, which downloads the transcriber's model | Name the AI agent that runs it, and let Hugging Face's libraries send usage data | `HF_HUB_DISABLE_TELEMETRY=1` |
| deno, which `yt-dlp` runs for YouTube | Ask deno.land whether there is a newer deno | `DENO_NO_UPDATE_CHECK=1` |

This holds for what the kit runs. A program run by itself has only what is set on the machine.

## The commands

Run them from the top of the church's folder, each after `uv run kit`. `--help` after any of them says
more.

**Day by day**

| Command | What it does |
| --- | --- |
| `next [SERMON]` | What a person still has to give, what is waiting, and for whom. |
| `go [SERMON...]` | Does every step a program can do. `--start` first looks for new sermons; `--flow` keeps to one flow; `--limit N` works on the newest N. |
| `start FLOW --name value` | Begins something on a flow: takes in a recording, plans a sermon, reads a service or a feed. |
| `do SERMON STEP` | Does one step, or gives the agent its job and takes the answer. `--file PATH` hands something over; `--again` does it over; `--note "..."` says why. |
| `pass SERMON STEP --by WHO` | Writes down that a person said yes. |
| `show SERMON` | Everything it has, who gave each part, how far it is, whether its page is live, and its history. |
| `map SERMON`, `map FLOW` | A picture of it, for a phone. |
| `ask "..."`, `tell "..."` | Asks or tells the church, in the way it chose. `ask --missing SERMON` asks for what that sermon lacks. |

**Putting right**

| Command | What it does |
| --- | --- |
| `set SERMON PIECE VALUE` | A person's word for one piece. `--note "..."` says why. |
| `unset SERMON PIECE` | Takes a piece off, so that a tool can give it again. |
| `note SERMON "..."` | Adds a note to its history. |
| `edges SERMON` | Hears the sermon's two ends again: which words are kept and which are left out. |
| `transcripts` | Finds transcripts that miss words or full stops, or have lines the transcriber made up. `--fix` puts them right. `--again SERMON` transcribes that one again and says how much changed. `--put-back` puts back a line that was left out. |
| `find --part PIECE --before VERSION` | What an older version of the kit made. `--tool` and `--by` ask who gave it. |
| `use TOOL SERMON` | Runs one tool on one sermon, outside any flow. |
| `check` | Checks everything, and changes nothing. |

**Flows, songs and services**

| Command | What it does |
| --- | --- |
| `flows`, `flows write` | The church's flows and whether each is ready; and writes their pages. |
| `join FLOW SERMON...` | Puts sermons on a flow, beside any they are on. `--missing PIECE` picks every sermon that lacks it; `--instead` takes them off the others. |
| `leave FLOW SERMON` | Takes one off a flow it has not finished. |
| `run FLOW` | Begins a run of a flow that works for the church as a whole. |
| `plan NAME --from START --want GOAL...` | Drafts a flow from what the church wants to end with. |
| `songs` | The church's library of songs ([Songs](songs.md)). |
| `clips [SERMON]` | The clips of a sermon: where each is, where it was posted, and whether the sermon changed under it ([Clips](clips.md)). |
| `save-order SERVICE "NAME"` | Keeps a service's order to begin others from. |

**Making, sending, saving**

| Command | What it does |
| --- | --- |
| `make WHAT [WHOSE]` | Makes the website, a bulletin, slides, a video. |
| `design status`, `design show ITEM`, `design approve ITEM --by WHO` | The church's look: where each item stands; an item drawn over many weeks, or the collection of what is made new each week; and a person's yes to a design that code fills. [Your church's look](design-language.md) has the rest. |
| `send WHAT [WHOSE] --to PLACE` | Sends what was made. |
| `setup website` | Gives the website a public repository, a key and an address. It asks first. |
| `save "..."` | Saves the church's work to its repository. |
| `pull` | Brings in what others saved. |
| `update`, `version`, `migrate` | Takes in a newer kit, says what changed, and moves the data where that is needed ([Updating](updating.md)). |

**Looking things up**

| Command | What it does |
| --- | --- |
| `tools`, `tool NAME` | Every tool; or one, with its settings in force and its set-up. `--prompt` prints what the agent is asked. |
| `providers`, `provider NAME` | Every provider and which does what; or one. `--check` tries the way chosen, and changes nothing. |
| `tasks`, `pieces`, `checks` | The contracts, the pieces, and the church's checks. |
| `requests` | Who may ask the agent for what. |
| `people` | The church's people: their titles, and how they are reached ([People](people.md)). |
| `asked`, `answer` | Write down whom you asked at a pause, and what they said in their own words. |
| `agree` | What was changed that takes the word of somebody who may, and that word. |
| `may` | Whether somebody may do a thing. |

`SERMON` is a sermon's id (`2026-03-08-the-good-shepherd`), any part of it that no other shares
(`good-shepherd`), or `latest`. Anything else is called by its type and id:
`service/2026-12-27-morning-worship`. When two flows a sermon is on have a step of the same name, say
which: `weekly.approve`.

## Where everything is

| Path | What it is |
| --- | --- |
| `church.toml` | Who the church is, and how its pages and pictures look. |
| `config/` | The church's settings: `<tool>.toml`, `<provider>.toml`, `<check>.toml`, and `data.toml`, `notify.toml`, `requests.toml`, `who-may.toml` and `people.toml` ([Settings](settings.md)). |
| `flows/` | The church's flows, each with a page the kit writes. `flows/examples/` are the kit's. |
| `data/` | What is kept ([The data format](data-format.md)). |
| `resources/` | Files that settings point at, and the agent's notes on each provider. |
| `design/` | The church's look: its colors, fonts and logo, its look in words, its collection of approved cards, and a design for each item that code fills. |
| `custom/` | What the church has made for itself. |
| `agent/` | What the church's agent has learned and decided. |
| `work/` | Recordings, working files, and what was made. On this machine only. |
| `tools/`, `providers/`, `checks/`, `contracts/`, `kit/`, `docs/` | The kit. An update replaces them. |
