# Taking in a version

From a release of the kit to a church whose work follows it: which steps are code, which are the agent's, and what is recorded.

<!-- church: small, git -->
<!-- hidden:
sh $GIVEN/newer-kit.sh
git add -A
git commit -qm "Where the kit comes from"
-->

Two things are called the version, and they are apart for as long as the agent has something to do:

| | Where | Changed by |
| --- | --- | --- |
| The kit that is **here** | `pyproject.toml`, and its commit in `agent/kit.json` | `churchkit update` |
| The version the church has **taken in** | `agent/kit-version` | `churchkit version --read` |

```mermaid
stateDiagram-v2
  direction TB
  same: Here and taken in are the same
  out: A newer one is out
  here: Here, not taken in
  same --> out: next, once a day
  out --> here: update
  here --> same: version --read
```

## 1. Somebody hears of it

`churchkit next` asks the source for its list of versions, at most once a day (`newer.Look`), beside its own work. It waits a second for the answer at most. What came is kept in `work/_kit/newer.json`, and `churchkit version` repeats it.

- The request is the one git makes for a list of tags. Nothing about the church is in it.
- It is asked only where the source begins with `https://` or `http://`, and not where `CI` or `KIT_QUIET` is set.
- The day counts as asked before the answer is there. Without a network nothing is said, and it is tried the next day.
- `churchkit next` says it only on the run that asked. For the rest of the day only `churchkit version` says it.
- `look_for_updates = false` in `config/github.toml` turns it off. `hold = "0.12.0"` hides what is newer than that (`newer.newer`).

Nothing is updated by it. An agent that never runs `churchkit next` never hears.

## 2. The kit comes

```console
$ churchkit update | head -2
fetching the kit from ../kit.git
this folder now has ChurchKit 0.12.1; it had 0.12.0
$ git show --stat --format=%s HEAD | tail -9
 .agents/skills/made-up/SKILL.md                     |  6 ++++++
 .agents/skills/{church-build => made-up}/skill.yaml |  0
 AGENTS.md                                           |  2 +-
 CHANGELOG.md                                        | 10 ++++++++++
 agent/kit.json                                      |  4 ++++
 custom/README.md                                    |  1 +
 docs/made-up.md                                     |  1 +
 pyproject.toml                                      |  2 +-
 9 files changed, 24 insertions(+), 18 deletions(-)
$ cat agent/kit-version
0.12.0
```

[update](commands/update.md) has the steps, and [What an update replaces](what-an-update-replaces.md) whose files are whose. The church's work can go on from here with the new kit, before anything else is done.

## 3. It says so, until it is recorded

```console
$ churchkit next
YOU ARE NOW ON CHURCHKIT 0.12.1; this church last took in 0.12.0. Do this first, before the week's work,
version by version (docs/for-the-agent.md, "Know which version you are on"):

--- 0.12.1: a made-up version (January 2027)

1. **Look at the new guide,** `docs/made-up.md`.

When every step above is done, the church told and its answer written in agent/decisions.md:
    churchkit version --read
Every kit command says this in short until then. `churchkit version` says it whole. Do not run it with --read only to quiet this.

Nothing is waiting: every sermon on a flow has finished it.
$ churchkit next
YOU ARE NOW ON CHURCHKIT 0.12.1; this church last took in 0.12.0. What that asks comes before the week's work: churchkit version
Every command says this until it is done and recorded: churchkit version --read

Nothing is waiting: every sermon on a flow has finished it.
```

It stops nothing. The one thing that does is data in an older format. Then all commands but a few are refused until `churchkit migrate` has run (`cli._not_moved`).

## 4. The agent does what it asks

An entry of `CHANGELOG.md` is prose. The kit prints the part "For the church's agent" and does nothing of it.

- Entries come in the order they are to be done, the oldest first (`version.to_do`).
- `0.8.0` holds what is still to be done from all before it. A church that comes from an older one is shown the names of those, and not their entries (`version.ENOUGH`).
- Where the church's own report is named in a new entry, it is asked to try it (`reports.to_try`).

What belongs to every update, and stands only in `docs/updating.md`:

```sh
churchkit version          # what is new, whole
churchkit migrate          # moves what is kept elsewhere now
churchkit flows write      # each flow's page
churchkit check            # until it says 0 errors
churchkit version --read
churchkit save "Take in the newest ChurchKit"
```

## 5. It is recorded

```console
$ churchkit version --read
Recorded in agent/kit-version: this church has taken in version 0.12.1. Save it with the church's other files.
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
```

`--read` compares nothing. It is refused only while the data is not moved. An agent that runs it at once has quieted the notice, and the record says that all was done.

## At the edges

| What happens | What follows |
| --- | --- |
| Several versions at once | One update. All their entries are shown |
| The kit was updated on another machine, and this one pulls | The same notice, since `agent/kit-version` is behind |
| Nothing is recorded in `agent/kit-version` | In a church with no sermon, nothing is said. In others only the newest entry is shown, with the names of the rest |
| Somebody edits `pyproject.toml` | The kit takes that for its version |
| An update is taken back with git | `agent/kit-version` goes back with it, if it was saved in or after the same commit |

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No version comes by itself (`update.update` has one caller, `cli.cmd_update`) | To update only when the church wants it | Whether it was asked |
| Every command says that something is left (`version.banner`) | To do each entry, in order, and to tell the church | Whether any of it was done |
| Work on data in the wrong format is refused (`cli._not_moved`) | To run `churchkit migrate` and `churchkit check` | That `churchkit check` was run, or was without errors, before `--read` |
| The record holds for every machine once it is saved | To save the update and what it asked together | An update that is never saved: it is on one machine alone |
