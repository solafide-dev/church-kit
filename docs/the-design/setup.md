# Setting up, and new versions

**Decided on this page:**

- ChurchKit is a Python program, and it's inside the church's own repository. Its command is `churchkit`.
- Each church has an organization of its own on GitHub, with its own copy of ChurchKit in it.
- The repository is private. If the church has a website, that's in a second one, which is public.
- Every version that reaches a church has a number and an entry in the changelog that's enough by itself, with a part for the church's agent. Every command shows that part until the agent has dealt with it.
- After an update, the agent looks whether one of the church's flows could be better now, and offers that.
- Setting up a tool includes saying how to install what it needs.
- **The first setup is a talk** about connections, what the church wants, and flows that are suggested for it. Connections come before the first flow. Besides that, there are some fixed things that every agent has to get.
- Whoever sets it up is the first person who's written down, and an admin.
- Whoever sets it up may know very little about computers. The agent helps them with everything.
- If a website sends a code for signing in, the agent gets it itself if it can. Setup suggests codes by email for that. Otherwise, it asks an admin.
- Setting up a provider ends with steps that show that it works, like a short test video that's deleted again.
- The first time, the agent makes the links to the skills itself. Each update makes them again.
- A church runs on one machine.
- A church's privacy notice is in a small public repository of its own, called `policy`.
- What has to be on the schedule is set up at the start, and looked at again with each update.
- At setup, the church is asked once whether its agent may send reports.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- A copy of the church's folder never sends anything.

Everything else here is [a proposal](the-whole-picture.md#how-to-read-the-design).

## Where ChurchKit is

A church has **one private repository** on GitHub, in an organization of the church's own, and a copy of it on the computer that its agent uses. ChurchKit itself and the church's own files are in it, next to each other.

| Whose | What |
| --- | --- |
| **The church's** | `data/`, `flows/`, `config/`, `custom/`, `resources/`, `design/`, `agent/`, and any file that ChurchKit doesn't know, like a workflow of its own in `.github/` |
| **Only on this computer** | `work/`, `private/`, `.env` |
| **ChurchKit's** | Everything else: its program, its tools and providers, its skills, its example flows, `AGENTS.md` |

The church's folders are never touched by an update. ChurchKit's own files are replaced by one.

**The organization belongs to the church,** and not to one person. So the repository isn't under somebody's own account, and it's still there when that person leaves. The repositories for the website and for the privacy notice are in it, too.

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

> **Open:** [What happens in which order at setup?](open-questions.md#setup-order)

The agent does it, with someone from the church in the chat. It's a talk about connections, what they want done, and flows that would fit, and not a form. Apart from what's at the top of this page, nothing about it is settled. The twelve steps are how it could go, and about an hour is what it could take. ChurchKit knows how far it is, so it can be stopped at any point: `churchkit setup next` says what's next. If the church has ChurchKit already, there's no second one. The agent [goes on with the one that's there](agent.md#changing-agents).

```mermaid
flowchart TD
  a["1. The repository is made,<br>and it's private"]
  b["2. The agent tries<br>what it can do"]
  c["3. The agent gets what it always<br>has loaded, its skills and the command"]
  d["4. Who the church is"]
  e["5. Whoever sets it up is written<br>down, as the first admin"]
  f["6. What it wants done first"]
  g["7. The providers for that,<br>each shown to work"]
  h["8. The church's look"]
  i["9. The first flow,<br>with approvals"]
  j["10. One sermon from start to end,<br>with everyone watching"]
  k["11. The schedule"]
  l(["12. The church has a short page<br>that says how it all works"])

  a --> b --> c --> d --> e --> f --> g --> h --> i --> j --> k --> l
```

1. **The repository.** If the church has no organization on GitHub yet, the agent helps to make one. The repository is made there, from the template, and ChurchKit comes with it. Nothing about a person is saved before ChurchKit has seen that it's private.
2. **What the agent can do.** ChurchKit gives it small things to try: save a file and find it again, use a browser that stays signed in, choose a file on a website, leave a program running, start by itself, and write in its main chat so that an admin notices when nobody is there.
3. **[What the agent always has loaded, the skills and the command](agent.md#how-it-finds-all-of-that),** so that every new chat finds ChurchKit. Into the agent's own instructions go the line that says where ChurchKit is, the two rules about teaching, word for word, and a few sentences on how it goes about its work. The agent makes the links to the skills itself, and puts the command `churchkit` where the computer finds it.
4. **The church:** its name, where it is, its website, its time zone, which Bible it reads from, and its own statement of faith. What's on its website is looked up and only confirmed. If the Bible is one that ChurchKit has, readings and the website use it. Otherwise, the agent asks which one to show. The list of topics begins with ChurchKit's own, and the church can change it at any time.
5. **The first admin.** "What name should I use for you, and how do you like to be reached?" That's whoever sets it up. From here on, a change to a flow, a person or a setting takes [the yes of someone who may change it](people.md#permissions). They give it after seeing what would be different. Then come the [roles](people.md#roles) at this church, who has which, and what each one may do: "Who should be able to correct a sermon, change a flow, or post something?" What's given to nobody is up to the admins.
6. **What it wants done.** "Walk me through a normal week at your church. Which part do you wish you didn't have to think about?" One thing is set up first. The rest is written down for later.
7. **Providers.** ChurchKit shows which ones work with this agent, and what each one costs. The church picks. The one that reaches people comes first. If the agent can have a mailbox of its own, it makes an address that's only for it, and the admin confirms theirs once with a code. Where a website sends codes for signing in, the agent suggests having them sent by email, so that it finds them itself. Setting one up [ends with steps that show that it works](tools.md#setting-one-up). Where something can be posted, that's something short that's made for it, and deleted again.
8. **[The look](look.md)**, before anyone sees something that ChurchKit made. Until then, everything has the example's look.
9. **The first flow,** from [the closest example](lists.md#example-flows). The agent asks who should approve what people will see. If the flow writes something, it also asks how that should sound: how the church speaks of its pastor, how long a summary is, and what a post should never have in it. It shows one example, and changes it until it's right. The answers go into the settings `preacher`, `shortest` and `longest` of [`write-summary`](tool-list.md#write-summary) and `voice` of [`write-posts`](tool-list.md#write-posts).
10. **One sermon from start to end.** It has to be the real thing: a whole sermon that isn't posted yet, and every way that a person is reached. It goes out like any other. What wasn't tried is said.
11. **[The schedule](agent.md#the-schedule).** Each task on it starts once by itself, a few minutes from now, with nobody in the chat.
12. **A short page for the church:** the addresses, what happens each week, what they do, how to ask for something, and what ends when, like a key that lasts a year. The agent writes it from the flows and the people, keeps it in `agent/for-the-church.md`, and writes it again when one of those changes.

At the end, the church is asked about [reports](trouble.md#reporting-a-problem), and whether someone else should be an admin, too, for when the first one is away.

**If something that the church uses wants a privacy notice,** like an app at Facebook, the agent makes [a small public repository called `policy`](provider-list.md#facebook-token) and puts the notice there. The church's own repository is never made public for it.

### On another computer

A church runs on one machine. **A copy of its folder on another one never sends anything.**

**If the computer is a new one,** like after the old one broke, the church's repository is fetched there, and the agent is told that this is the church's computer now. It notes that with `churchkit setup run send-from-here`. Until then, the folder counts as a copy. Recordings and keys aren't in the repository, so each key is made again.

**Big work can be done elsewhere,** like transcribing years of sermons on a faster computer. It's fetched there, done, and saved to the repository. Then one sentence to the agent is enough, and it brings the work in with `churchkit repository fetch`. A guide for that comes later.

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
- **The links to the skills are made again,** and checked.

Some agents stop before they run new code from somewhere else. Then ChurchKit shows the mark of the version next to the one on GitHub, and the agent can compare the two without running anything. An admin says once that this version is meant.

### What the agent has to do

Each version comes with an entry in the changelog. It has three parts: what the church has to do, what the agent has to do, and what changed. Until the agent has done its part, it's in `needs_you`, whatever command it runs. If a church skipped versions, it gets all of the entries, the oldest first.

- **It looks through the church's flows** for something that would be better now, and offers it.
- **If the new version has a tool that does what the church's own does,** the church's goes on. The agent says which one it would take, and why.
- **It changes its schedule,** if ChurchKit's list has changed.

`churchkit version updated` says that it's finished. ChurchKit doesn't just believe that. It looks at what can be looked at, like whether every skill is there. Whether the schedule has a new line shows when it first runs.

### When the data's form changes

The church's data has a number for its form. If a new version needs a new form, ChurchKit moves everything at once: every record is read and converted before one is written. If one can't be, nothing is changed, and it says which one. What it leaves out is said, too.

### From 0.11 to this design

The churches that use ChurchKit today have version 0.11.1. Nearly every file has a new form in this design: flows, settings, providers, approvals, posts and people. [The lists](lists.md#what-became-of-the-old-settings) say what became of each one. The updater they have doesn't know any of the rules on this page.

> **Open:** [How do the churches that use ChurchKit now get to the new design?](open-questions.md#updates)
