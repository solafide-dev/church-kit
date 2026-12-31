# Setting up, and new versions

**Decided on this page:**

- ChurchKit is a Python program, and it's inside the church's own repository. Its command is `churchkit`.
- The repository is private. If the church has a website, that's in a second one, which is public.
- Every version that reaches a church has a number and an entry in the changelog that's enough by itself, with a part for the church's agent. Every command shows that part until the agent has dealt with it.
- After an update, the agent looks whether one of the church's flows could be better now, and offers that.
- Setting up a tool includes saying how to install what it needs.
- If a website asks for a code when someone signs in, a person types it.
- What has to be on the schedule is set up at the start, and looked at again with each update.
- At setup, the church is asked once whether its agent may send reports.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design). A lot of it is how it works today.

## Where ChurchKit is

A church has **one private repository** on GitHub, and a copy of it on the computer that its agent uses. ChurchKit itself and the church's own files are in it, next to each other.

| Whose | What |
| --- | --- |
| **The church's** | `data/`, `flows/`, `config/`, `custom/`, `resources/`, `design/`, `agent/`, and any file that ChurchKit doesn't know, like a workflow of its own in `.github/` |
| **Only on this computer** | `work/`, `private/`, `.env` |
| **ChurchKit's** | Everything else: its program, its tools and providers, its skills, its example flows, `AGENTS.md` |

The church's folders are never touched by an update. ChurchKit's own files are replaced by one.

A church makes its repository from ChurchKit's template on GitHub. It isn't a fork, because a fork of something public can't be private.

### What it needs

- **A computer that keeps its files,** with Linux, Windows or macOS. It has to be on when something should happen, and the agent's app has to be running.
- **`uv`**, which gets the right version of Python and everything else that ChurchKit needs. ChurchKit gets `uv` by itself if it isn't there.
- **ffmpeg and git.** ChurchKit doesn't get those by itself, and says how to. If the work is saved with the provider `github`, it needs GitHub's program `gh` too.
- **Room on the disk:** a recording is up to a few gigabytes. Whisper's model is 1.6 GB, and Cohere's is 2.35 GB.

### What it downloads

| What | From | When |
| --- | --- | --- |
| `uv`, and Python 3.12 | astral.sh, github.com | The first time, if they aren't there |
| The packages that it's built on | pypi.org, files.pythonhosted.org | The first time |
| What it takes to draw pictures, slides and bulletins | The same | The first time one is made |
| A transcriber and its model | The same, huggingface.co, and addresses that end in hf.co | The first time something is transcribed |
| `yt-dlp` and `deno` | The same | The first time YouTube is read |
| Two programs that find people and faces | github.com | The first clip from a video |
| The list of ChurchKit's versions | github.com | Once a day |

Each provider also says which addresses it has to reach, like `graph.facebook.com`.

Some agents ask their person before a program connects somewhere new. These have to be allowed ahead of time, or the first Sunday stops there. `churchkit setup run fetch` gets everything at once, and tries the addresses of every provider that's set up, while someone is there.

## The first setup

The agent does it, with someone from the church in the chat. It takes about an hour. ChurchKit knows how far it is, so it can be stopped at any point: `churchkit setup next` says what's next. If the church has ChurchKit already, there's no second one. The agent [goes on with the one that's there](agent.md#changing-agents).

```mermaid
flowchart TD
  a["1. The repository is made,<br>and it's private"]
  b["2. The agent tries<br>what it can do"]
  c["3. The agent gets its line,<br>its skills and the command"]
  d["4. Who the church is"]
  e["5. The owner is written down,<br>as the first admin"]
  f["6. What it wants done first"]
  g["7. The providers for that,<br>each with its check"]
  h["8. The church's look"]
  i["9. The first flow,<br>with approvals"]
  j["10. One sermon from start to end,<br>with everyone watching"]
  k["11. The schedule"]
  l(["12. The church has a short page<br>that says how it all works"])

  a --> b --> c --> d --> e --> f --> g --> h --> i --> j --> k --> l
```

1. **The repository.** It's made from the template, and ChurchKit comes with it. Nothing about a person is saved before ChurchKit has seen that it's private.
2. **What the agent can do.** ChurchKit gives it small things to try: save a file and find it again, use a browser that stays signed in, choose a file on a website, leave a program running, start by itself, and write to the owner so that they notice when they aren't in the chat.
3. **[The line, the skills and the command](agent.md#how-it-finds-all-of-that),** so that every new chat finds ChurchKit.
4. **The church:** its name, where it is, its website, its time zone, which Bible it reads from, and its own statement of faith. What's on its website is looked up and only confirmed. If the Bible is one that ChurchKit has, readings and the website use it. Otherwise, they use the Berean Standard Bible. The list of topics begins with ChurchKit's own, and the church can change it at any time.
5. **The owner.** "What name should I use for you, and how do you like to be reached?" From here on, a change in how ChurchKit works takes a yes. The owner gives it after seeing what would be different. Then come the [roles](people.md#roles) at this church, who has which, and what each one may do: "Who should be able to send me a recording, or correct a passage?" What's given to nobody is up to the admins.
6. **What it wants done.** "Walk me through a normal week at your church. Which part do you wish you didn't have to think about?" One thing is set up first. The rest is written down for later.
7. **Providers.** ChurchKit shows which ones work with this agent, and what each one costs. The church picks. The one that reaches people comes first, so that everyone who'll be asked gets [a hello](people.md#the-first-hello) and has time to answer.
8. **[The look](look.md)**, before anyone sees something that ChurchKit made. Until then, everything has the example's look.
9. **The first flow,** from [the closest example](lists.md#example-flows). The agent asks who should approve what people will see.
10. **One sermon from start to end.** It has to be the real thing: a whole sermon that isn't posted yet, and every way that a person is reached. Its posts are [the tests](tools.md#the-test) of the providers. What wasn't tried is said.
11. **[The schedule](agent.md#the-schedule).** Each task on it starts once by itself, a few minutes from now, with nobody in the chat.
12. **A short page for the church:** the addresses, what happens each week, what they do, how to ask for something, and what ends when, like a key that lasts a year. The agent writes it from the flows and the people, keeps it in `agent/for-the-church.md`, and writes it again when one of those changes.

At the end, the church is asked about [reports](trouble.md#reporting-a-problem), and whether someone else should be able to decide when the owner is away.

> **Open:** [What happens in which order at setup?](open-questions.md#setup-order)

### On another computer

`churchkit setup run copy` puts the church's folder on a second computer, and gives that computer a name. Recordings and keys don't come along. That computer can make things, but [only one sends](outbox.md#only-one-computer-sends).

## New versions

ChurchKit never updates itself. It says when there's a new version, and the agent asks the church. [Whoever may change settings](people.md#permissions) says yes to it.

```mermaid
flowchart TD
  new["There's a new version"]
  ask["The agent says what's new,<br>and someone who may says yes"]
  try["ChurchKit puts the new version<br>in a copy, and tries it there"]
  fits{"Does everything<br>still fit?"}
  stay["The church stays on its version.<br>The agent hears what to change"]
  wait["Wait until no work<br>is running"]
  move["The data moves to its new form"]
  swap["The new version takes effect,<br>and all of it is saved<br>as one change"]
  read["The agent does what<br>the new version asks"]
  done(["The version is taken in"])

  new --> ask
  ask --> try
  try --> fits
  fits -->|no| stay
  stay --> try
  fits -->|yes| wait
  wait --> move
  move --> swap
  swap --> read
  read --> done
```

- **Tried in a copy first.** `churchkit version update` checks the church's flows, settings and own tools against the new version before anything changes. If a name clashes, or a flow uses something that's gone, the church stays on the version it has until that's settled.
- **It's all or nothing.** If the update breaks off, the old version is still there. ChurchKit's new files and the church's changed data are saved to the repository as one change, whatever the setting `paths` says, so nobody ever gets one without the other.
- **The church's files stay the church's.** An update never changes what a flow, a setting or something in `custom/` means. If one only has to be written differently, ChurchKit does that, and the yes it has still counts. If it would do something else afterward, ChurchKit shows the difference, and it counts after a yes.
- **ChurchKit's own files are replaced.** If someone changed one, ChurchKit says so and shows the difference first. The agent puts that where it belongs, in a setting or in `custom/`. Before that, there's no update.
- **Nothing is posted again, and nobody is asked again.** A week that's half done goes on where it was. The one exception is a design that would look different with the new version. People see it first.
- **On another computer,** `churchkit repository fetch` brings in the new version. Until then, a ChurchKit that's older than the data does nothing but say so.

Some agents stop before they run new code from somewhere else. Then ChurchKit shows the mark of the version next to the one on GitHub, and the agent can compare the two without running anything. The owner says once that this version is meant.

### What the agent has to do

Each version comes with an entry in the changelog. It has three parts: what the church has to do, what the agent has to do, and what changed. Until the agent has done its part, it's the first thing in `do_now`, whatever command it runs. If a church skipped versions, it gets all of the entries, the oldest first.

- **It looks through the church's flows** for something that would be better now, and offers it.
- **If the new version has a tool that does what the church's own does,** the church's goes on. The agent says which one it would take, and why.
- **It changes its schedule,** if ChurchKit's list has changed.

`churchkit version updated` says that it's finished. ChurchKit doesn't just believe that. It looks at what can be looked at, like whether every skill is there. Whether the schedule has a new line shows when it first runs.

### When the data's form changes

The church's data has a number for its form. If a new version needs a new form, ChurchKit moves everything at once: every record is read and converted before one is written. If one can't be, nothing is changed, and it says which one. What it leaves out is said, too.

### From 0.11 to this design

The churches that use ChurchKit today have version 0.11.1. Nearly every file has a new form in this design: flows, settings, providers, approvals, posts and people. [The lists](lists.md#what-became-of-the-old-settings) say what became of each one. The updater they have doesn't know any of the rules on this page.

> **Open:** [How do the churches that use ChurchKit now get to the new design?](open-questions.md#updates)
