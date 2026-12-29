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
pause = "Can this bulletin be printed? If something isn't right, what should be different?"
after = ["bulletin"]
note = "For the agent: send the bulletin itself, as a PDF."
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
  kit was in use. `churchkit find --part transcript --before 0.7.1` lists what an older version made.

All of it is saved in your church's own private repository. Anything too big for that, like a
recording or a video, stays in `work/` on the machine ([Saving the church's work](saving.md)).

## Tools

A tool does one job. There are four kinds:

| Kind | Who does the work | Examples |
| --- | --- | --- |
| A program | The computer does it by itself. | `transcribe`, `level-audio`, `cut-recording`, `make-video` |
| The agent's | Your agent, following written instructions. For a few of these, you can use Gemini instead. | `read-transcript`, `write-posts` |
| A person's | Someone provides something, like a recording or a date. | `take-in`, `plan` |
| Through a provider | A program or your agent, using the way in you chose. | `post`, `save`, `send`, `import-youtube` |

Sometimes more than one tool can do the same job. Your flow names the one you use. The sermon's card, the slides and
the bulletin can each be made two ways: from one design you've approved, or new
each week by your agent ([Your church's look](design-language.md)). You can change any tool's settings in `config/<tool>.toml`
([Settings](settings.md)). [The tools](tools.md) lists them all.

## Providers

A provider connects ChurchKit to an outside service. The tool `post` knows which video and description to use, and the
provider `youtube` knows how to get into YouTube. There may be several ways in: a program with a
key, your agent's own connection, or the website. You
choose one during setup. If it stops working, your agent fixes it or uses a backup you've
set up, and tells you.

<a id="make-and-send"></a>
## Make, and send

**Make** turns your records into something you can use: the website, a bulletin, slides, a video, or a song for
OpenLP. **Send** delivers it: to the website's public repository, a folder in
the office, your church's Google Drive, or an email address.

```sh
churchkit make                                                       # what can be made
churchkit make bulletin service/2026-12-27-morning-worship
churchkit send bulletin service/2026-12-27-morning-worship --to folder
```

Both can be steps in a flow:

```toml
[steps.office]
tool = "send"
what = "bulletin"
to = "folder"
after = ["approve"]
```

If something has changed since the website was built, `send` rebuilds it first and tells you what changed. If someone approves
the website between the two steps, ChurchKit only publishes the version they saw. If it has changed, they're
asked again.

Normally, GitHub rebuilds and publishes the website whenever you save something it shows
([Putting it online](../tools/make-website/docs/online.md)). The website has
[its own guides](../tools/make-website/README.md).

## What the church makes for itself

Anything you or your agent builds goes in `custom/`: tools, providers, checks, your own kinds of records and more. Its name starts with `custom-`, so you can always tell it apart, and an update never changes it.
What comes with ChurchKit is just the starting point ([Build your own](custom.md)).

## Who starts it, and who does what

**ChurchKit doesn't start by itself.** Your agent, a person or a
schedule has to start it. Two commands do nearly all of the work:

- `churchkit go` does every step a program can do, and lists what's left.
- `churchkit next` shows what to ask people for, and who each step is waiting for.

If a step is the agent's, `churchkit do SERMON STEP` writes the job. The agent writes its answer in
a file, and runs the same command again to check it and save it
([Working with an AI agent](ai-agents.md#how-an-agent-does-one-of-the-kits-jobs)).

| Who runs it | What happens |
| --- | --- |
| An agent with its own computer | It runs `go`, does its own steps, asks for approval at the pauses, and keeps going. |
| A person with a coding agent | The person starts it, and the agent does the steps that take judgment. |
| A person alone | They run `go`. With a free Gemini key, it writes the summaries and posts too. |
| A schedule | A timer runs `go --start` ([Running it on a schedule](on-a-schedule.md)). |

## What leaves the church's machine

ChurchKit doesn't report anything to its makers or anyone else. It transcribes recordings on your own computer. Each step only sends what it
needs to the service it uses: a post to YouTube, your files to your own GitHub repository, or,
if you chose Gemini for a step, that step's material to Google. Your AI agent is
a separate product. Its maker's terms cover what it reads.

ChurchKit does download some things: programs when you install them, the transcription model once, two programs that find people in a
video once if you make [clips](clips.md) from video, the list
of ChurchKit versions once a day, and any recording or podcast feed a step needs. Those websites can see
the request. `uv`, which installs the programs, also tells them your `uv` and Python versions, your operating system and
your processor type.

Three programs that ChurchKit uses would normally send information on their own. ChurchKit turns that off,
unless you've set the same name yourself in the computer's environment:

| Program | What it would do | Turned off by |
| --- | --- | --- |
| onnxruntime, which finds the speech in a recording | Send usage events to Microsoft | `ORT_DISABLE_TELEMETRY=1` |
| huggingface_hub, which downloads the transcriber's model | Name the AI agent that runs it, and let Hugging Face's libraries send usage data | `HF_HUB_DISABLE_TELEMETRY=1` |
| deno, which `yt-dlp` runs for YouTube | Ask deno.land whether there is a newer deno | `DENO_NO_UPDATE_CHECK=1` |

This only applies when ChurchKit runs these programs. If you run one yourself, it uses your computer's settings.

## The commands

Run them from the top of the church's folder, each after `churchkit`. `--help` after any of them says
more.

**Day by day**

| Command | What it does |
| --- | --- |
| `next [SERMON]` | Shows what's missing, what's waiting, and who it's waiting for. |
| `go [SERMON...]` | Does every step a program can do. `--start` looks for new sermons first, `--flow` only runs one flow, and `--limit N` only works on the newest N. |
| `start FLOW --name value` | Starts something: takes in a recording, plans a sermon, or reads a service or a podcast. |
| `do SERMON STEP` | Does one step, or gives the agent its job and takes the answer. `--file PATH` adds a file, `--again` redoes the step, and `--note "..."` says why. |
| `pass SERMON STEP --by WHO` | Records that someone approved it. |
| `show SERMON` | Shows everything about a sermon: its details, who entered them, what's done, whether its page is live, and its history. |
| `map`, `map FLOW`, `map SERMON` | Makes a picture you can read on a phone: all your flows, one of them, or where a sermon is. `map FLOW --to DRAFT` shows a change before it's made ([Looking after your flows](looking-after-flows.md)). |
| `map people` | Makes two pictures: who's who, and who gets asked what ([People](people.md#see-whos-who-and-who-gets-asked-what)). |
| `skills`, `skills link` | Shows ChurchKit's skills, and links them where your agent looks for skills. You can run it at any time. |
| `skills aside NAME` | Puts one of the agent's own skills aside, and keeps a copy. |
| `who`, `who sermon` | Says who has to say yes before something goes out. |
| `ask "..."`, `tell "..."` | Asks or tells the church something, the way it chose. `ask --missing SERMON` asks for a sermon's missing details. |

**Fixing things**

| Command | What it does |
| --- | --- |
| `set SERMON PIECE VALUE` | Corrects a detail. `--note "..."` says why. |
| `unset SERMON PIECE` | Removes a detail, so a tool can fill it in again. If a person gave it, ask them first, then add `--replace`. |
| `note SERMON "..."` | Adds a note to its history. |
| `edges SERMON` | Listens to the start and end of the sermon again, and shows which words are kept. |
| `transcripts` | Finds transcripts with missing words, missing periods or made-up lines. `--fix` fixes them. `--again SERMON` transcribes one again and tells you how much changed. `--put-back` restores a line that was left out. |
| `find --part PIECE --before VERSION` | Lists what an older version of ChurchKit made. `--tool` and `--by` search by who made it. |
| `use TOOL SERMON` | Runs one tool on one sermon, outside any flow. |
| `check` | Checks everything for problems. It doesn't change anything. |

**Flows, songs and services**

| Command | What it does |
| --- | --- |
| `flows`, `flows write` | Lists your flows and whether each one is ready; or updates their pages. |
| `flows keep`, `flows away`, `flows back` | Keeps a flow that looks left over, puts one away, or takes it back. |
| `flows tidy FLOW` | Moves notes about steps the flow no longer has into each sermon's history. |
| `remind --role ROLE --every "DAY HH:MM"` | Writes a flow for a reminder, and says what to put on your schedule. |
| `serving DAY ROLE NAME` | Writes down who does what at a service. |
| `place NAME` | Lists everything that names a place you post to. |
| `join FLOW SERMON...` | Adds sermons to a flow. `--missing PIECE` picks every sermon that's missing something, and `--instead` takes them off their other flows. |
| `leave FLOW SERMON` | Takes a sermon off a flow. |
| `run FLOW` | Starts a flow for the whole church, like a reminder. |
| `plan NAME --from START --want GOAL...` | Drafts a flow from what you want at the end. |
| `songs` | Lists your songs ([Songs](songs.md)). |
| `clips [SERMON]` | Lists a sermon's clips, where they've been posted, and whether the sermon has changed since ([Clips](clips.md)). |
| `save-order SERVICE "NAME"` | Saves an order of service to reuse. |

**Making, sending, saving**

| Command | What it does |
| --- | --- |
| `make WHAT [WHOSE]` | Makes the website, a bulletin, slides, a video. |
| `design status`, `design show ITEM`, `design approve ITEM --by WHO` | Shows where each design stands, shows a design or the ones you've approved before, and records an approval. See [Your church's look](design-language.md). |
| `send WHAT [WHOSE] --to PLACE` | Sends something to where you need it. |
| `setup website` | Puts the website online. It tells you what it will do first. |
| `save "..."` | Saves your files to GitHub. |
| `pull` | Brings in what others have saved. |
| `update`, `version`, `migrate` | Gets a newer version, shows what changed, and updates your files if needed ([Updating](updating.md)). |

**Looking things up**

| Command | What it does |
| --- | --- |
| `tools`, `tool NAME` | Lists every tool, or shows one with its settings and setup. `--prompt` prints the agent's instructions. |
| `providers`, `provider NAME` | Lists every provider, or shows one. `--check` tests the way in you chose, without changing anything. |
| `tasks`, `pieces`, `checks` | Lists every job, every kind of detail, and your checks. |
| `requests` | Lists who can ask the agent for what. |
| `people` | Lists your people, with their titles and how to reach them ([People](people.md)). `people hello WHO` writes a short first message, to see that it reaches them. |
| `asked`, `answer` | Records who was asked, and what they said. |
| `agree` | Lists changes that wait for a yes, and records a yes or a no to each. |
| `may` | Tells you whether someone is allowed to do something. |
| `report` | Tells the people who make ChurchKit what's wrong or missing, and shares what you've built, if your church said yes ([Report a problem](reports.md)). |

`SERMON` is a sermon's id (`2026-03-08-the-good-shepherd`), any part of it that no other sermon has
(`good-shepherd`), or `latest`. For anything else, use its type and id:
`service/2026-12-27-morning-worship`. If a sermon is on two flows that both have a step with the same name, say
which one: `weekly.approve`.

## Where everything is

| Path | What it is |
| --- | --- |
| `church.toml` | Your church's name, location and time zone. |
| `config/` | Your settings: `<tool>.toml`, `<provider>.toml`, `<check>.toml`, and `data.toml`, `notify.toml`, `requests.toml`, `who-may.toml`, `people.toml` and `reports.toml` ([Settings](settings.md)). |
| `flows/` | Your flows, each with its own page. `flows/examples/` come with ChurchKit. |
| `data/` | Your records ([The data format](data-format.md)). |
| `resources/` | Files your settings use, and your agent's notes on each provider. |
| `design/` | Your branding: colors, fonts, logo, notes about what you like, and approved designs. |
| `custom/` | Anything you or your agent has built. |
| `agent/` | What your agent has learned and decided. |
| `work/` | Recordings, working files, and finished videos and bulletins. Only on this computer. `work/dropped/` has copies of what was removed or replaced. |
| `tools/`, `providers/`, `checks/`, `contracts/`, `kit/`, `docs/` | ChurchKit itself. An update replaces these. |
