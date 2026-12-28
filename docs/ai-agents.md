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

| Work | What it needs |
| --- | --- |
| Evening out the volume, cutting, transcribing, making videos, captions and the website, and making slides, bulletins and cards from your approved design | Just a computer. These are ordinary programs. |
| Reading a transcript, writing the summary and the posts, reading a title off a slide | Your agent, or a free Gemini key if you don't use an agent. |
| Posting to YouTube or Spotify | An agent that's signed in, or a person who posts by hand. |
| Posting to Facebook | A program with your church's own token, or either of the above. |
| Entering an order of service from a page or from your planning software | An agent. |
| New sermon artwork each week | An agent that can make or find pictures. With one design for every week, a program does it. |
| Setting everything up for someone who isn't technical | An agent with its own computer and browser. |

You can run ChurchKit without an agent. A person can run every command, and a
schedule can run the ones that are programs. But an agent is the easiest way to do the steps
that take judgment or a sign-in, and for most people it's the only practical way to
set everything up.

## Two kinds of agent

**An agent with its own computer.** It has its own computer and browser, and often its own email
address, so it can work when you're not there. It can take
over your church's whole week, and [Start here](start.md) is written for this kind. If you don't have one yet, start with [Muse](https://muse.ai), from Meta,
since a free account is enough. [GrokBot](https://x.ai/bot) (by xAI) works too.

**A coding agent on your own computer.** You open your church's folder in it and ask it
to do the work. It uses your computer, your files and your internet connection, so it can use
your graphics card and download from YouTube. It only works when you ask.

Agents can do different things. Each tool tells you what it needs (`churchkit tool NAME`),
each provider's page says which way in works for which kind of agent, and when a step fails, ChurchKit
says what to do next. Two situations are common enough to explain here.

### An agent whose machine asks its person to approve what it does

Some agents ask you to approve each new website they connect to, and some of the
programs they run. It's safe to approve the ones below. If you can choose
"always allow this site," do that, so you only get asked once:

- **Getting your church's copy** (`git clone`) connects to github.com. Choose "always allow" for
  github.com and its subdomains.
- **Running ChurchKit's programs** for the first time. The agent's safety check may stop at the
  downloaded files, because setting up ChurchKit means running programs from them. It may ask again when it runs `churchkit pull` or installs an
  update.
- **Installing** happens by itself the first time `./churchkit` runs. It connects to pypi.org and files.pythonhosted.org for a lot of files. If the computer doesn't have `uv`, the
  program that installs the rest, it gets that from astral.sh and github.com. It also uses github.com if the computer needs a newer version of Python.
- **Transcribing for the first time** downloads a model, about 1.6 GB, from huggingface.co
  and one other Hugging Face server (its name ends in hf.co). Choose "always allow" for both before you start
  (`churchkit tool transcribe` lists them). After that, it doesn't connect to anything.
- **Reading or downloading from YouTube** (`yt-dlp`) connects to youtube.com and to
  different names ending in googlevideo.com. Always allow googlevideo.com.
- **For every other website,** the agent asks the first time, like your church's Google account
  or facebook.com. Go through them during setup, in
  stage 9 of [Start here](start.md), and not on a Sunday.

It's different if the agent's own connection asks you to approve every single post or save. You can't turn that off, and the work stops until someone
presses the button. For work that should run by itself, choose another way in
([Posting your sermons](publishing.md#when-a-way-in-asks-every-time)). You also can't start this kind of agent
from outside. [Running it on a schedule](on-a-schedule.md) explains how its
week gets started.

### An agent that keeps keys in a secure store

Some agents keep keys in their own secure storage, which adds the key to
a request as it goes out. The providers that use a key (GitHub,
Facebook, Gemini) only need the name the key has there, as their `credential` setting. They
never see the key itself. That means:

- **You may have to make the key in your own browser.** If the agent can't copy text out
  of its browser, and its secure storage only opens in yours, make the key in your own browser, signed in as the church, and paste it
  into the storage page there. The agent walks you through it one
  screen at a time. Each provider's page says where to make its key.
- **A web address that works as a key** (like the Google Drive script's address) can't go in this kind of
  storage. Keep it in `.env` on the computer ([Google Drive](providers/drive.md)).
- **`git push` can't use a stored key,** so save with the `github` provider's way
  `token` ([Saving the church's work](saving.md#with-a-token)). With these agents, plain git can't read a private repository either, but `churchkit pull` can. Let GitHub build and publish the website.

## What to tell it

Everything a new agent needs is in your church's files. Tell it:

> Read `AGENTS.md` at the top of this repository and follow it. Then run
> `churchkit next` and do the steps that are yours.

`AGENTS.md` explains what the agent can change, the rules it has to follow,
and when to stop and ask you. Each flow's page in `flows/` explains the job.

## How an agent does one of the kit's jobs

Some jobs are the agent's. ChurchKit doesn't start the agent. The agent asks ChurchKit for the job, in
three steps.

**1. Ask for the job.**

```sh
churchkit do latest posts
```

```
  this one is the agent's. The job is written in work/2026-03-08-the-good-shepherd/posts/job.md
Waiting.
```

**2. Do it.** The job file has the instructions, the material and
the exact format of the answer:

```markdown
# Write the posts: The Good Shepherd

Write your answer, and nothing else, to the file `answer.json` in this folder. Then run
`churchkit do 2026-03-08-the-good-shepherd posts` so the kit can check it and save it.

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

The agent saves its answer next to the job:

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
churchkit do latest posts
```

```
  wording: saved
Done.
```

ChurchKit checks the answer before it saves anything. If something
doesn't fit, it refuses the answer and says why:

```
  'summary' is not something 'Write the posts' gives. It gives: wording.
Refused: the answer does not fit the task's contract. Nothing was saved.
```

Correct the answer and run the command again.

### What an agent must keep to

- **Do exactly the job it describes.** The instructions are the
  same for every agent, so the church gets consistent summaries no matter who writes them.
  Don't add to them, improve them, or ask the person how they'd like it done.
- **Never guess.** If you can't find something, answer `null`. ChurchKit
  leaves it for another step or a person. If it's the main thing the step is supposed to
  produce, like the summary, `null` means the step isn't done, so say what
  stopped you.
- **Only use the material you're given.** Don't add anything the preacher didn't say.
- **Some jobs ask for text instead of JSON.** The job always names the file, such as `answer.md`.
- **Some jobs hand back a file.** For a card, save the picture and give
  its path in the answer.
- **If there's nothing to hand back,** finish the job with
  `churchkit do SERMON STEP --done`.

### What the record keeps

ChurchKit records which details came from an agent, along with the tool, the time and the version of
ChurchKit. To save the name of the agent's model too, set `model` in the tool's settings:

```toml
# config/read-transcript.toml
model = "the agent's model name"
```

`churchkit show SERMON` shows where each detail came from.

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
sermon it is working on, or in your church's statement of faith at setup, seems to
depart from the Apostles' or Nicene Creed, or from what
[the historic creeds](https://solafide.dev/creeds-and-confessions/) teach about the
Trinity and the person of Christ, it tells you privately. It quotes the words and says
which creed. That is a flag for your elders to weigh and not a verdict, and the work
carries on. It does not flag what churches that confess those creeds differ on, such as
baptism or how a church is governed, or whether the creed is said with "and the Son".
It can only flag what it reads: where Gemini reads the transcripts, or no agent does,
nothing is flagged.

## With no agent: Gemini

If you don't have an agent, or you want these steps to run without one, Google's Gemini can read transcripts, write your posts, and read
pictures. The tools are `read-transcript`, `write-posts` and `read-picture`. Gemini gets the same job your agent would, and ChurchKit checks its answer the same
way:

```toml
# config/read-transcript.toml
answered_by = "gemini"
```

You need a free key from Google ([Google Gemini](providers/gemini.md)). `churchkit go` then does those steps
with nobody there. If Gemini fails, the job goes to your agent, along with what went wrong.

You can use Gemini even if you have an agent, to save the agent's effort on long transcripts. Write
your choice in `agent/decisions.md`.

## An agent uses tools, and builds the ones that are missing

Your agent shouldn't do the same job by hand every week. It uses a tool for everything: one that comes with ChurchKit, one your church already
has in `custom/`, or one it builds
([Build your own](custom.md)). If it had to figure something out once, like how a website works, it turns that into a tool before the next
time. If a tool doesn't work well, the agent improves the tool.

This is a rule in `AGENTS.md`, and here's why it matters:

- A tool works the same way every week. An agent working by
  hand does it a little differently each time.
- ChurchKit checks what a tool produces, and the flow names it, so you can see
  how the work gets done.
- If you switch agents, you keep the tools.
- A good tool can be added to ChurchKit for every church.

If you see your agent figure something out from scratch every week, tell it: "Make that a tool, add it to the flow, and use it from now on."

**It writes down how to sign in, too.** Each service, like YouTube, Facebook or email, has a provider with instructions for every way to get in
([Providers and ways in](providers-and-ways-in.md)). Your agent helps you choose one, and it saves what it learns in your church's own
notes, so it doesn't have to learn it twice. Each provider has a page
([The providers](providers.md)) that explains what you need and when the agent will stop and ask for you. Give your agent the page for the
service you're setting up.

**It tries to solve problems before it asks you.** It only asks when it needs something only you can do: type a password on a sign-in page,
read a code from your phone, agree to terms, or approve something. When it needs you in its
browser, it leaves that screen open and waits.

**If a sign-in stops working, the work still gets done.** The agent fixes it if it can.
If it can't, it uses a backup you've set up, and tells you what
needs to be fixed.

**You make the choices that matter to you.** During setup, when a flow
changes, and when an update adds something new, the agent explains your options, what each one takes, and which it recommends. If it chose something without asking you,
ask what the other options were.

## When the kit is updated

You don't have to explain a new version to your agent. Each version comes with instructions for it: what to do now, what to check, and what to leave alone.
The next time the agent runs a command, it sees those instructions, no matter who did the update. It also sees any new decisions in
`agent/decisions.md`, so it knows what someone else changed.

The agent does what the new version asks, checks whether anything new could help your church, and tells you about it. Nothing about how
your church does things changes until you say yes. If it hasn't mentioned a new version, ask: "Run `churchkit version` and tell me what's
new for us."

## What an agent writes down

Your agent keeps notes in the folder `agent/`: decisions, problems and how it solved them, accounts and programs the work depends on, and a log of each run. The steps of each job are in the
flows. `agent/README.md` explains the format. These notes let you switch
agents, and let anyone who helps you see what was done.
