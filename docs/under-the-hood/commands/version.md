# `churchkit version`

Says which kit is here, what the church has not taken in yet, and which decisions nobody has marked as read; `--read` records that all of it is done.

<!-- church: small -->
<!-- hidden:
printf '0.10.1\n' > agent/kit-version
written
-->

## When to reach for it

- A command began with `YOU ARE NOW ON CHURCHKIT ...`, or with entries of `agent/decisions.md`: this prints all of it again.
- After `churchkit update`, which changes files and explains nothing.
- `--read`, when what it asked has been done.

It never brings a version in: that is [update](update.md).

| | |
| --- | --- |
| **Reads** | `pyproject.toml`, `CHANGELOG.md`, `agent/kit-version`, `agent/decisions.md`, `agent/decisions-read`, `agent/kit.json`, `agent/reports/`, and `work/_kit/newer.json` |
| **Writes** | Nothing. With `--read`: `agent/kit-version` and `agent/decisions-read` |
| **Needs** | Nothing: no network, no key, no yes. What it says of a newer version is what `churchkit next` read last |
| **Code** | `cli.cmd_version`, `kit/version.py` |

## Two records

| File | Holds | Compared with |
| --- | --- | --- |
| `agent/kit-version` | The version the church has taken in | The version in `pyproject.toml` |
| `agent/decisions-read` | The headings of the decisions that were read, one to a line | Each `## ` heading in `agent/decisions.md` |

Both are saved with the church's files, so they hold for every machine and every agent.

```mermaid
flowchart TD
  A[Any command] --> B{Records<br/>up to date?}
  B -->|yes| C[The command alone]
  B -->|no| D{Shown whole on<br/>this machine?}
  D -->|no| E[All of it, and<br/>then the command]
  D -->|yes| F[Two lines, and<br/>then the command]
  E --> G[version --read]
  F --> G
  G --> C
```

## The notice before other commands

`version.banner` prints it on the error stream, before every command but `version` and `update`. For each version since the one taken in, the oldest first, it prints the part "For the church's agent" of its entry
(`version.prompt`). What was shown whole is kept in `work/_kit/notice.json` as a digest, so it is shown whole once on each machine:

```console
$ churchkit pieces 2>&1 >/dev/null | grep . | cut -c1-110 | head -5
YOU ARE NOW ON CHURCHKIT 0.12.0; this church last took in 0.10.1. Do this first, before the week's work,
version by version (docs/for-the-agent.md, "Know which version you are on"):
--- 0.11.0: your agent can report what is wrong, and share what it builds (December 2026)
1. **Ask the church once whether you may send reports.** `uv run kit report ask` prints the question and whom
   church with an admin, it is the admin's to answer. No answer is a no. After a no, never ask again. Write in
$ churchkit pieces 2>&1 >/dev/null | grep . | cut -c1-110 | tail -4
YOU ARE NOW ON CHURCHKIT 0.12.0; this church last took in 0.10.1. What that asks comes before the week's work:
Every command says this until it is done and recorded: churchkit version --read
```

The first run printed all of it, cut here to its beginning. The second had only the short form to say.

- It stops nothing. The command runs in any case.
- It is silent where `CI`, `GITHUB_ACTIONS` or `KIT_QUIET` is set (`version._quiet`).
- If making it fails, nothing is said (`cli._what_to_take_in`).

## What it prints

Each version since the one taken in, the newest first, whole. The output is long, so this shows its beginning, its headings and its end:

```console
$ churchkit version | head -7
ChurchKit 0.12.0
This church has taken in: 0.10.1

Not yet taken in, from CHANGELOG.md, newest first. Do each entry's part "For the church's agent",
oldest first:

## 0.12.0: see your flows and your people, and look after your flows (December 2026)
$ churchkit version | grep '^## '
## 0.12.0: see your flows and your people, and look after your flows (December 2026)
## 0.11.1: questions that read like a note, and reports that get through (December 2026)
## 0.11.0: your agent can report what is wrong, and share what it builds (December 2026)
$ churchkit version | tail -5
What to do now (docs/for-the-agent.md, "Know which version you are on"): do what each entry asks of the church's
agent; read the guides it names; look at `churchkit tools` and `churchkit checks` for what is new;
go through the church's flows and settings for anything that could now be done better, and offer
that to the church. Then record it, and every kit command stops saying so:
    churchkit version --read
```

### A decision somebody wrote

```console
$ churchkit version --read
Recorded in agent/kit-version: this church has taken in version 0.12.0. Save it with the church's other files.
$ written
~ agent/kit-version
+ work/_kit/notice.json
$ cat >> agent/decisions.md <<'END'
# Decisions

## 2026-12-28: Post the sermon only

Decided by: the pastor.
END
$ churchkit version
ChurchKit 0.12.0
This church has taken in: 0.12.0
Nothing has changed since.
Nothing records which entries of agent/decisions.md you have read: read it all.

Once you have read them:
    churchkit version --read
```

That is the case where nothing records what was read. Once something does, the entry itself is printed:

```console
$ churchkit version --read
Recorded in agent/kit-version: this church has taken in version 0.12.0, and in agent/decisions-read: every entry of agent/decisions.md is read. Save it with the church's other files.
$ cat >> agent/decisions.md <<'END'

## 2026-12-29: The handout has large print

Decided by: an elder.
END
$ churchkit version
ChurchKit 0.12.0
This church has taken in: 0.12.0
Nothing has changed since.
In agent/decisions.md, not yet marked as read:

## 2026-12-29: The handout has large print

Decided by: an elder.

Once you have read them:
    churchkit version --read
```

**It is the heading that counts, and not the text.** Another text under a heading that was read is not shown:

```console
$ churchkit version --read
Recorded in agent/kit-version: this church has taken in version 0.12.0, and in agent/decisions-read: every entry of agent/decisions.md is read. Save it with the church's other files.
$ sed -i 's/Decided by: an elder./Decided by: nobody./' agent/decisions.md
$ churchkit version
ChurchKit 0.12.0
This church has taken in: 0.12.0
Nothing has changed since.
$ cat agent/decisions-read
# The entries of agent/decisions.md this church's agent has read, one heading to a line.
# Written by `churchkit version --read`; do not write it by hand.
2026-12-28: Post the sermon only
2026-12-29: The handout has large print
```

### Every entry since a version

`--since VERSION` prints the entries after it, whatever is recorded. It calls them "not yet taken in", also where they are:

```console
$ churchkit version --since 0.11.0 | sed -n '1,5p'
ChurchKit 0.12.0
This church has taken in: 0.12.0

Not yet taken in, from CHANGELOG.md, newest first. Do each entry's part "For the church's agent",
oldest first:
```

What is given is not checked. A word with no number in it counts as older than everything, and prints all entries there are:

```console
$ churchkit version --since banana | grep -c '^## '
39
```

## When it refuses

`--read` is refused while the church's data is in an older format than the kit reads (`cli._not_moved`):

```console
$ echo '{"format": 2}' > data/kit.json
$ churchkit version --read
Not recorded: what this version asks is not done yet. The data is in format 2, and this version of the kit reads format 3. Nothing was done.
  churchkit migrate --dry-run   says what would be moved
  churchkit migrate             moves it, and posts and asks nothing
[exit 1]
```

Otherwise the exit code is 0, also where something is still to be done.

## Run twice, or broken off

Safe. `--read` writes two small files, one after the other. If it breaks off between them, the version is recorded and the decisions are not, and the notice goes on for those.

## Where it leaves the agent

It knows what each version asks, in the words of its entry. It is told to do that, to read the guides the entries name, to look for what could be done better, and to run `--read`.
What it is not told: that `churchkit migrate` and `churchkit flows write` belong to it (that stands in `docs/updating.md`), and that the record has to be saved, which only `--read` says at its end.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Every command says that something is left, until `--read` (`version.banner`) | To do what each entry asks, before `--read` (the notice, and `docs/for-the-agent.md`) | That anything was done or read before `--read`. It is a word, and nothing is compared |
| `--read` is refused while the data is not moved (`cli.cmd_version`) | To tell the church what changed, and to change its work only after a yes | That the record is saved, so that other machines have it |
| A new heading in `agent/decisions.md` is shown (`version.decisions_unread`) | Not to use `--read` only to quiet the notice | A change below a heading that was read |

## Goes with

[update](update.md), [Taking in a version](../taking-in-a-version.md), [What an agent writes down](../what-an-agent-writes-down.md).
