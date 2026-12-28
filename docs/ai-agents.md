# Working with an AI agent

> "What do I actually say to it?"

Talk to your agent the way you'd talk to a new person in the church office. Tell it what you need, and correct it when something isn't right.

## Things you can say

**To get something done:**

> Here's Sunday's recording. Post the sermon, and check with me first.

> Make the bulletin for this Sunday from this photo.

> When did we last sing The Solid Rock?

**To change how it works:**

> From now on, ask Pastor John for the title on Thursday instead of Saturday.

> We want to start posting to Facebook. Set it up, and show me how it will work.

> I've asked you for this three weeks in a row. Can you set it up so it happens by itself?

**To find out more:**

> What are you waiting on from me?

> What else could you do for us?

> Tell me what you checked and what you didn't.

If you don't know whether something is possible, ask. [What you could do with it](ideas.md) has plenty of ideas.

**When you say "Show me first," it will.** When it isn't sure of something, it should ask instead of guessing. If it does something by hand every week, ask it to
make that a tool, so it's done the same way every time.

---

The rest of this page explains which jobs need an agent, which kind to choose, and how an agent does its work.

## Which work needs an agent

| Work | Needs |
| --- | --- |
| Leveling, cutting, transcribing, videos, subtitles, slides, bulletins and cards from the church's design, checking the data, making the website | Nothing but a computer. These are programs. |
| Reading a transcript (summary, topics, passage, title), writing posts, reading a title off a slide | A language model: the agent itself, which is what the kit uses unless the church chooses otherwise, or a free Gemini key with no agent at all. |
| Posting to YouTube or Spotify | An agent with a signed-in connection or browser, or a person doing it by hand. |
| Posting to Facebook | A program with the church's own token, or either of those. |
| Writing down an order of service from a page, or reading one in a planning system | An agent. |
| A sermon's card made new each week | An agent that can make or find pictures. With one design for every week, code does it. |
| Setting the whole thing up for someone who is not technical | An agent with its own computer and browser. |

So an agent is not required to run ChurchKit. A person can run every command, and a
schedule can run the ones that are programs. An agent is the easiest way to do the steps
that take judgment or a signed-in account, and it is the only way most people will
want to do the set-up.

## Two kinds of agent

**A coding agent on your own computer.** You open the church's folder in it and ask it
to do the work. It uses your machine, your files and your connection, so it can
transcribe on your graphics card and download from YouTube. It works when you ask.

**An agent with its own computer.** It has a machine, a browser and often an email
address of its own, and it can work when nobody is there. It is the kind that can take
over a church's whole week, and the kind [Start here](start.md) is written for. If you don't have one yet, start with [Muse](https://muse.ai), from Meta,
since a free account is enough. [GrokBot](https://x.ai/bot) (by xAI) is another.

Agents differ in what their machines let them do. The kit meets that where it happens:
each tool's set-up says what it needs and what it will reach (`uv run kit tool NAME`),
each provider's page says which way in suits which kind of agent, and a step that fails
says what to do next. Two kinds of agent are common enough to describe here.

### An agent whose machine asks its person to approve what it does

Some machines ask the person to approve each new site the agent reaches, and some of the
agent's own programs. Tell the person beforehand that saying yes is right, and where
there is a choice, ask for "always allow this site", so it is asked once:

- **Getting the church's copy** (`git clone`) reaches github.com. "Always allow" there
  covers github.com and its subdomains.
- **Running the kit's programs** the first time. The machine's safety check may flag the
  downloaded copy, since setting ChurchKit up means running the programs in it. Ask once,
  plainly. Bringing in what others saved (`uv run kit pull`) and each update of the kit may be
  flagged the same way each time.
- **Installing** (`uv sync`) reaches pypi.org and files.pythonhosted.org, many files
  at once, and github.com for Python itself on a machine without a recent one.
- **The transcriber's first run** downloads its model, about 1.6 GB, from huggingface.co
  and one Hugging Face download server (a name ending in hf.co). Ask for both to be
  always allowed before the first run; the tool's set-up says so
  (`uv run kit tool transcribe`). After that it makes no requests.
- **Reading or fetching from YouTube** (`yt-dlp`) reaches youtube.com, and fetches each
  video from a different name ending in googlevideo.com: always allow googlevideo.com.
- **Each other site the work reaches** asks the first time: the church's Google account
  for Drive, facebook.com for the Facebook check, and so on. Meet them at set-up, in
  stage 9 of [Start here](start.md), not on a Sunday.

A connection of the agent's own that asks the person to approve every post or save is
different: it cannot be told to stop, and a card like that stops the week until someone
presses it. Choose another way in for unattended work
([Posting your sermons](publishing.md#when-a-way-in-asks-every-time)). And nothing outside
can call an agent of this kind; [Running it on a schedule](on-a-schedule.md) says what
starts its week.

### An agent that keeps keys in a secure store

Some agents keep each key in a secure store of their own, and the store puts the key on
a request when it leaves the machine. The kit's providers that use a key (GitHub,
Facebook, Gemini) take the name the key has there as their `credential` setting, and
never read the key. Three things follow:

- **The key is made where the store's page opens.** Where the agent cannot copy text out
  of its own browser, and the store's page opens only in the person's own browser, the
  person makes the key in their own browser, signed in as the church, and pastes it
  into the store there: one copy and paste, inside one browser. Walk them through it a
  screen at a time. Each provider's page says where its key is made.
- **A key that sits in an address** (the Drive script's address) cannot go through such
  a store. Keep it in `.env` on the machine ([Google Drive](providers/drive.md)).
- **`git push` cannot use a stored key,** so saving uses the `github` provider's way
  `token` ([Saving the church's work](saving.md#with-a-token)). Nor can git read a private repository
  there: `uv run kit pull` does, by the token. The website is then best made and sent by GitHub.

## What to tell it

Everything an agent needs is in the repository. Point it there:

> Read `AGENTS.md` at the top of this repository and follow it. Then run
> `uv run kit next` and do the steps that are yours.

`AGENTS.md` tells it what the repository is, what it may change, the rules it must keep,
and when to stop and ask a person. Each flow's page in `flows/` tells it the job.

## How an agent does one of the kit's jobs

Some tools are the agent's. The kit never calls the agent; the agent calls the kit, in
three moves.

**1. Ask for the job.**

```sh
uv run kit do latest posts
```

```
  this one is the agent's. The job is written in work/2026-03-08-the-good-shepherd/posts/job.md
Waiting.
```

**2. Do it.** The job file says what to do, gives the material to do it with, and gives
the exact shape of the answer:

```markdown
# Write the posts: The Good Shepherd

Write your answer, and nothing else, to the file `answer.json` in this folder. Then run
`uv run kit do 2026-03-08-the-good-shepherd posts` so the kit can check it and save it.

## What to do

Write what Grace Community Church posts with this sermon, once for each of these
places: youtube, facebook.
...

## What to hand back

A JSON object with these keys. Use `null` for anything you could not find or do; never
guess.

- `wording`: The title and words to post in each place, written from the transcript.
...

## The material

### Title

The Good Shepherd
...
```

The agent writes its answer beside the job:

```json
{
 "wording": {
  "youtube": {"title": "The Good Shepherd | John 10:1-18", "words": "In this sermon ..."},
  "facebook": {"title": "The Good Shepherd | John 10:1-18", "words": "This Sunday ..."}
 }
}
```

**3. Hand it in.** The same command again:

```sh
uv run kit do latest posts
```

```
  wording: saved
Done.
```

The kit checks the answer against the task's contract before anything is saved. An
answer that does not fit is refused, with the reason, and nothing is written:

```
  'summary' is not something 'Write the posts' gives. It gives: wording.
Refused: the answer does not fit the task's contract. Nothing was saved.
```

Correct the answer and run the command again.

### What an agent must keep to

- **Do the job the job describes.** The description belongs to the tool, and it is the
  same for every agent, so the church gets the same kind of summary whoever writes it.
  Do not add to it, improve on it, or ask the person how they would like it done.
- **Never guess.** What cannot be found is `null`. The kit treats that as "not found" and
  leaves the piece for another step or a person. For the one thing a step is there to
  give (a summary, from the reading step), `null` means the step is not done; say what
  stopped you.
- **Use only the material.** A summary or a post adds nothing the preacher did not say.
- **Some jobs ask for text, not JSON.** The reading step asks for `answer.md` in a
  written form the job sets out. The job always names the file.
- **Some jobs hand back a file.** A card is saved as a picture, and the answer gives
  its path.
- **A job with nothing to hand back** is finished with
  `uv run kit do SERMON STEP --done`.

### What the record keeps

Every piece an agent gives is noted as given by an agent, with the tool, the time and the version of the
kit. Set `model` in the tool's settings to have the agent's model name saved as well:

```toml
# config/read-transcript.toml
model = "the agent's model name"
```

`uv run kit show SERMON` shows who gave each piece.

## What an agent will not do, and what it will tell you

Two of the rules in `AGENTS.md` come from
[What We Confess](https://solafide.dev/what-we-confess/), which says where the people who
make ChurchKit believe AI belongs in a church's work.

**It will not be the voice.** A person decides, and the agent serves. Asked to write
Sunday's sermon, a prayer for the service or a word of counsel for someone, or to settle
a question of doctrine, it declines, says why, and offers the help it can rightly give
with you driving: finding passages and cross-references, searching your church's own
sermons, checking a fact, looking over a draft you wrote. The summaries and posts it
writes are a different thing. They restate what a person preached, and your church
answers for them, so have someone read them before they go out.

**It will tell you when teaching seems to depart from the creeds.** If something in a
sermon it is working on, or in your church's statement of faith at set-up, seems to
depart from the Apostles' or Nicene Creed, or from what
[the historic creeds](https://solafide.dev/creeds-and-confessions/) teach about the
Trinity and the person of Christ, it tells you privately. It quotes the words and says
which creed. That is a flag for your elders to weigh and not a verdict, and the work
carries on. It does not flag what churches that confess those creeds differ on, such as
baptism or how a church is governed, or whether the creed is said with "and the Son".
It can only flag what it reads: where Gemini reads the transcripts, or no agent does,
nothing is flagged.

## With no agent: Gemini

The thinking steps are the agent's unless the church chooses otherwise. The agent is a
provider like any other, [the church's agent](providers/agent.md), which offers the
service `answering` with nothing to set up, and `answered_by = "agent"` is the default.
Gemini is optional.

`read-transcript`, `write-posts` and `read-picture` can be answered instead by Google's
Gemini, which the kit calls itself. The same job goes to it and the same checks are made
on the answer.

```toml
# config/read-transcript.toml
answered_by = "gemini"
```

Gemini is a provider that offers the service `answering`
([Providers and ways in](providers-and-ways-in.md)); `answered_by` names it. It needs a
free key ([Settings](settings.md), "Keys"), and `config/gemini.toml` holds the model to
ask. With it, those steps become ones a program can do, and `uv run kit go` runs them
with nobody there. When it fails, the step falls back to the agent, with what failed
written at the top of the job.

An agent can use this too, to save its own effort on long transcripts. That is the
church's choice; write it in `agent/decisions.md`.

## An agent uses tools, and builds the ones that are missing

An agent working in the kit does not do the church's work by hand. Every action goes
through a tool: one of the kit's, one the church already has in `custom/`, or one the
agent writes then and there, in the kit's own format, and uses from that day on
([Build your own](custom.md)). If it had to work something out by hand once, to learn
how a site or a service behaves, it turns what it learned into a tool before the next
time. When a tool falls short the agent improves the tool; it does not finish the job
around it.

That is a rule in `AGENTS.md`, not a preference, and it is worth holding an agent to:

- A tool does the same thing every week, with nobody watching. An agent working by
  hand does it a little differently each time.
- The kit checks what a tool hands back, and the flow names it, so the church can see
  how its work is done.
- The work survives a change of agent. It is in the repository, not in one agent's
  memory.
- What one church's agent builds well can be given back to the kit for every church.

If you see an agent work something out afresh every week, or run the same string of
commands, ask it: "Make that a tool, name it in the flow, and use it from now on."

**Getting in to an outside system is written down too.** Each system the work reaches
(GitHub, YouTube, Spotify, Facebook, email) is a provider, with every way of getting in
to it: a program that uses a key, the agent's own connection, or the system's website,
with what the agent will see written out in order
([Providers and ways in](providers-and-ways-in.md)). A program is steadier week to
week. The website needs nothing set up but a sign-in. An agent weighs them for your
church, and a program is only the better choice when the agent can make the key itself,
or walk you through it with little for you to do. What the agent learns there it writes
in the church's own notes on that provider, so it does not learn it twice.

Each provider has a page ([The providers](providers.md)) that says which way in to
choose, what to have ready, what to ask your agent to do, and exactly where it will stop
and hand over to you. Hand your agent the page for the system you are setting up.

**An agent finds a way itself before it asks you.** When something blocks it, it tries
another way, reads the error, reads the provider's page and the notes kept on it, and
asks you only when nothing else is available: for a password typed into a sign-in page,
a code from your phone, terms in your name, or a yes. When it does need you in its
browser, it leaves that screen in front and waits.

**When the way in fails, the work still gets done.** The agent repairs it if it can.
If it cannot, it uses another way you have set up, and tells you that it did and what
needs fixing.

**Where more than one way can do a job, the choice is yours.** At set-up, when a flow
changes, and when an update brings a new tool or a new way in, the agent tells you what
the choices are, what each would ask of you, and which it recommends. It asks only where you would
feel the difference. If it has chosen something for you that you were not asked about,
ask it what the other ways were.

## When the kit is updated

Each version of the kit has an entry in `CHANGELOG.md`, with a part written to the
church's agent: what to do now, what to check, what to leave alone. The church's copy
records the version it has taken in. Whoever did the update, the next command the agent
runs begins with that part of each version it has not taken in, and with every entry of
`agent/decisions.md` it has not yet read, so it also learns what someone else changed in
how the work is done. It does what the versions ask, looks over the church's flows for
what the new version could improve, and comes to you with a short account and its
recommendations. Nothing about how your sermons are handled changes until you say yes.

You should not have to explain a new version to your agent, or pass on what someone
else did. If it has not mentioned one, ask: "Run `uv run kit version` and tell me what
is new for us."

## What an agent writes down

An agent working for a church keeps what it learns in `agent/` in the repository:
decisions, snags and the way round them, what the work depends on outside the
repository, and a log of each run. How the work is done is not written there; it is the
flow. `agent/README.md` has the formats, and the reason is simple: the church must be
able to change agents, and anyone helping must be able to see what was done.
