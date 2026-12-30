# Setting up, and new versions

> **Carried over.** This is how it is today, as far as it still fits. We haven't gone over it for The Design yet.

## Where ChurchKit is

A church has **one private repository** on GitHub, and a copy of it on the computer that its agent uses. ChurchKit itself and the church's own files are in it, next to each other.

| Whose | What |
| --- | --- |
| **The church's** | `data/`, `flows/`, `config/`, `custom/`, `resources/`, `design/`, `branding/`, `agent/` |
| **Only on this computer** | `work/`, `.env` |
| **ChurchKit's** | Everything else: its program, its tools and providers, its skills, `AGENTS.md`, `flows/examples/` |

The church's folders are never touched by an update. ChurchKit's own files are replaced by one.

A church makes its repository from ChurchKit's template on GitHub. It isn't a fork, because a fork of something public can't be private.

If the church has a website, there's a second repository. It's public, and it has only the finished pages.

> **Open:** [Is ChurchKit in the church's own repository, or next to it?](open-questions.md#where-installed)

### What it needs

- **A computer that keeps its files,** with Linux, Windows or macOS. It has to be on when something should happen.
- **`uv`**, which gets the right version of Python and everything else that ChurchKit needs. ChurchKit gets `uv` by itself if it isn't there.
- **ffmpeg and git.** ChurchKit doesn't get those by itself, and says how to.
- **Room on the disk:** a recording is up to a few gigabytes, and the transcriber's model is 1.6 GB.

### What it downloads

| What | From | When |
| --- | --- | --- |
| `uv`, and Python 3.12 | astral.sh, github.com | The first time, if they aren't there |
| The packages that it's built on | pypi.org, files.pythonhosted.org | The first time |
| What it takes to draw pictures, slides and bulletins | The same | The first time one is made |
| Whisper and its model, 1.6 GB | The same, and huggingface.co | The first time something is transcribed |
| `yt-dlp` and `deno` | The same | The first time YouTube is read |
| Two programs that find people and faces | github.com | The first clip from a video |
| The list of ChurchKit's versions | github.com | Once a day |

Some agents ask their person before a program connects somewhere new. These have to be allowed ahead of time, or the first Sunday stops there. `churchkit setup fetch` gets all of it at once.

## The first setup

The agent does it, with someone from the church in the chat. It takes about an hour. ChurchKit knows how far it is, so it can be stopped at any point: `churchkit setup` says what's next.

```mermaid
flowchart TD
  a["1. The agent tries<br>what it can do"]
  b["2. The repository is made,<br>and it's private"]
  c["3. The agent gets its line<br>and its skills"]
  d["4. The owner is written down,<br>as the first admin"]
  e["5. Who the church is"]
  f["6. What it wants done first"]
  g["7. The providers for that,<br>each with its check"]
  h["8. The church's look"]
  i["9. The first flow,<br>with approvals"]
  j["10. One sermon from start to end,<br>with everyone watching"]
  k["11. The schedule"]
  l(["12. The church has a short page<br>that says how it all works"])

  a --> b --> c --> d --> e --> f --> g --> h --> i --> j --> k --> l
```

1. **What the agent can do.** ChurchKit gives it small things to try: save a file and find it again, use a browser that stays signed in, choose a file on a website, start by itself.
2. **The repository.** Nothing about a person is saved before ChurchKit has seen that it's private.
3. **The line and the skills,** so that every new chat finds ChurchKit.
4. **The owner.** "What name should I use for you, and how do you like to be reached?" The agent sends a hello, and waits for a real answer.
5. **The church:** its name, where it is, its website, its time zone. What's on its website is looked up and only confirmed.
6. **What it wants done.** "Walk me through a normal week at your church. Which part do you wish you didn't have to think about?" One thing is set up first. The rest is written down for later.
7. **Providers.** ChurchKit shows which ones work with this agent, and what each one costs. The church picks.
8. **[The look](look.md)**, before anyone sees something that ChurchKit made. Until then, everything has the example's look.
9. **The first flow,** from the closest example. The agent asks who should approve what people will see.
10. **One sermon from start to end.** It has to be the real thing: a whole sermon, and every way that a person is reached. What wasn't tried is said.
11. **The schedule.** Each thing on it has to start once by itself, with nobody in the chat.
12. **A short page for the church:** the addresses, what happens each week, what they do, how to ask for something, and what ends when, like a key that lasts a year.

At the end, the church is asked about [reports](trouble.md#reporting-a-problem), and whether someone else should be able to decide when the owner is away.

> **Open:** [What happens in which order at setup?](open-questions.md#setup-order)

### On another computer

`churchkit setup copy` puts the church's folder on a second computer. Recordings and keys don't come along. That computer can make things, but [only one sends](outbox.md#only-one-computer-sends).

## New versions

ChurchKit never updates itself. It says when there's a new version, and the agent asks the church.

```mermaid
flowchart TD
  new["There's a new version"]
  ask["The agent says what's new,<br>and the church says yes"]
  try["ChurchKit puts the new version<br>in a copy, and tries it there"]
  fits{"Does everything<br>still fit?"}
  stay["The church stays on its version.<br>The agent hears what to change"]
  move["The data moves to its new form"]
  swap["The new version takes effect"]
  read["The agent does what<br>the new version asks"]
  done(["The version is taken in"])

  new --> ask
  ask --> try
  try --> fits
  fits -->|no| stay
  stay --> try
  fits -->|yes| move
  move --> swap
  swap --> read
  read --> done
```

- **Tried in a copy first.** `churchkit update` checks the church's flows, settings and own tools against the new version before anything changes. If a name clashes, or a flow uses something that's gone, the church stays on the version it has until that's settled.
- **It's all or nothing.** If the update breaks off, the old version is still there.
- **The church's files stay the church's.** An update never changes a flow, a setting or something in `custom/`. If one has to be written differently, ChurchKit shows the new version, and it counts after a yes.
- **ChurchKit's own files are replaced.** If someone changed one, ChurchKit says so and keeps the old text in `work/`.
- **Nothing is posted again, and nobody is asked again.** A week that's half done goes on where it was.

### What the agent has to do

Each version comes with an entry in the changelog. It has three parts: what the church has to do, what the agent has to do, and what changed. Until the agent has done its part, every command says so first. If a church skipped versions, it gets all of the entries, the oldest first.

`churchkit update done` says that it's finished. ChurchKit doesn't just believe that. It looks at what can be looked at, like whether the schedule has the new line.

### When the data's form changes

The church's data has a number for its form. If a new version needs a new form, ChurchKit moves everything at once: every record is read and converted before one is written. If one can't be, nothing is changed, and it says which one. What it leaves out is said, too.

### From 0.11 to this design

The two churches that use ChurchKit today have version 0.11.1. Nearly every file has a new form in this design: flows, settings, providers, approvals, posts and people. The updater they have doesn't know any of the rules on this page.

> **Open:** [How do the churches that use ChurchKit now get to the new design?](open-questions.md#updates)
