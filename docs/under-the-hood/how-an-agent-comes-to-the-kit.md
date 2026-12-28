# How an agent comes to the kit

How a program that knows nothing of the kit finds its command, its instructions and its notices, and where it can miss each of them.

<!-- church: small -->

## Nothing in the kit calls an agent

The kit has no process that runs on, no schedule and no way to wake anybody. Everything on this page begins with an agent's product starting a session, or a person typing. From there the agent has to come by three things:

```mermaid
flowchart TD
  S[A session begins] --> I[Instructions:<br/>AGENTS.md]
  S --> C[The command:<br/>churchkit]
  S --> K[Skills]
  C --> N[Notices, before<br/>what it prints]
  N --> W[The work:<br/>churchkit next]
  I --> W
  K --> W
```

| | It comes by it when | It misses it when |
| --- | --- | --- |
| `AGENTS.md` | Its product reads the file in the folder it is opened in, or a line in its own instructions sends it there | It is opened elsewhere and has no such line, or does not follow it |
| Skills | Its product looks in one of the folders below, or they were linked | Neither |
| Notices | It runs any command and reads the error stream | It runs none, or throws that stream away |

What a product reads by itself is that product's to decide. The kit cannot see it, and nothing here asks.

## The command

There is one program, reached in three ways:

| Typed | Is |
| --- | --- |
| `./churchkit` | The shell script at the top of the church's folder. `churchkit.cmd` is the same for Windows |
| `churchkit` | A small program that `churchkit skills link` puts on the path. In a church's folder, or below it, it starts that church's; elsewhere the one that was linked last |
| `uv run kit` | The name in `pyproject.toml`. It needs uv on the path |

All of them end in `start.main`.

### How `./churchkit` finds what it runs on

```mermaid
flowchart TD
  A[uv on the path?] -->|no| B[Where it was<br/>last seen?]
  B -->|no| C[In the usual<br/>places?]
  C -->|no| D[.venv with<br/>a Python?]
  D -->|no| E[Download uv into<br/>work/_kit/uv]
  E -->|fails| X[Exit 127]
  A -->|yes| R[uv run kit]
  B -->|yes| R
  C -->|yes| R
  E --> R
  D -->|yes| P[python -m kit]
```

- `start.main` notes in `.venv/uv-was-here` where uv was. `.venv/kit-extras` has the parts to start with ([fetch](commands/fetch.md)).
- The download runs the installer from astral.sh, without asking. It sets `UV_UNMANAGED_INSTALL`, so uv stands in the church's `work/` and is not put on the path.
- By `python -m kit` the kit works, and `churchkit fetch` does not where uv is nowhere to be found.
- The folder is taken from the path the script was called by. Through a symbolic link to it, that is the link's folder, and not the church's.

### On the path

`start.put_on_the_path` writes the small program into a folder below the person's home that is on the path already, `~/.local/bin` before others. It does not change the path. Where no such folder is, or another program has the name, it says so and the command stays `./churchkit`.

Messages in the code are written with `churchkit`. `start.Said` puts `./churchkit` in its place as they are printed, where the short form would not work (`start.command`).
It changes every text that goes out, a page of the changelog too. What is to be posted, between two lines of `~`, is left alone (`start.as_typed`). These pages show `churchkit` in both cases.

## What `start.main` does before a command and after it

```mermaid
flowchart TD
  A[start.main] --> B[Notices:<br/>version, decisions]
  B --> C{A pull that<br/>broke off?}
  C --> D{Data in the<br/>kit's format?}
  D -->|no| X[Refused, but for<br/>a few commands]
  D -->|yes| E[The command]
  E -->|module missing| F[Fetch it,<br/>begin again]
  E -->|falls over| G[Kept as a fault]
  E --> H[Exit code]
```

1. **Notices** (`version.banner`): what a new version asks, and decisions nobody marked as read. On the error stream. They stop nothing. [version](commands/version.md) shows them.
2. **A pull that broke off** (`unsaved.said`): what was not saved then is not in the files now. On the error stream, and it stops nothing either.
3. **The format of the data** (`cli._not_moved`). In an older format every command is refused but those in `cli.BEFORE_THE_MOVE`.
4. **A fault of the kit's own** is caught, kept and said in a few lines ([Faults and reports](faults-and-reports.md)).

A command that stops with a message of its own gives exit 1, one that was typed wrongly 2, one stopped with Ctrl+C 130.

## The instructions

`AGENTS.md` at the top of the church's folder is the kit's file: an update replaces it. It is text. No code reads it, and nothing in the kit behaves otherwise for an agent that has not read it.

An agent whose product opens in a folder of its own needs a line there. `churchkit skills link` adds it to the page the product reads, where a program may write to it, and else prints it:

```console
$ churchkit skills link --agent grok | tail -4 | cut -c1-120
Where you keep standing instructions of your own, put this line in, once:

Before any work for Grace Chapel, in every session, read /home/you/church/AGENTS.md first and follow it. Its command is churchkit; where that is not found, type churchkit in that folder.

```

`churchkit check` looks from then on whether the page names this `AGENTS.md`, by its whole path (`skills._has_the_line`).

## The skills

| Folder | Whose | Found by |
| --- | --- | --- |
| `.agents/skills/` | The kit's | A product that looks there |
| `.claude/skills`, `.grok/skills` | Links to the first | Products that look there. On Windows git may write such a link as a small text file |
| `custom/skills/` | The church's | No product by itself. They are linked with the kit's |
| The agent's own folder | The agent's | Its product. `churchkit skills link` puts links there |

A product shows its agent a skill's name and description, and the agent opens the file when it thinks that it fits. The kit has no part in that, and does not learn of it. [skills](commands/skills.md) has the linking.

## At the start of each session

`churchkit pull`, `churchkit next`, then `agent/decisions.md`, `agent/hurdles.md` and the newest file in `agent/log/`. That order stands in `AGENTS.md`. No command does it, and none notices that it was left out, but for decisions, which are shown until they are marked.

```console
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
```

An agent that runs only this knows what waits, and not that somebody else saved work since: `churchkit next` does not look at GitHub for that.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The command runs from any folder once it is on the path (`start.put_on_the_path`) | To read `AGENTS.md` first, in every session (a line in its own page) | Whether it did |
| What it needs is found or fetched (`churchkit`, `start.need`) | To run `churchkit pull` and `churchkit next` at the start | Whether it did |
| A new version and new decisions are said before each command (`version.banner`) | Not to throw the error stream away (`docs/for-the-agent.md`) | Whether anybody reads it |
| On a machine where skills were linked, a missing link is said by `churchkit check` (`skills.for_check`) | To run `churchkit skills link` on a new machine | A machine where nobody did |
