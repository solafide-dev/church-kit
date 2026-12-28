# What an agent writes down

The files in which an agent leaves what the next one needs, and which of them any code reads.

<!-- church: small, git -->
<!-- hidden:
echo 'way = "git-push"' > config/github.toml
-->

## The files

| File | Written by | Read by code |
| --- | --- | --- |
| `agent/decisions.md` | The agent or a person, by hand; `churchkit people admin --instead-of` | `version.decisions`: each new entry is shown before every command |
| `agent/decisions-read` | `churchkit version --read` | `version.decisions_read` |
| `agent/kit-version` | `churchkit version --read` | `version.seen` |
| `agent/kit.json` | `churchkit update` | `update.recorded` |
| `agent/flows.json` | `churchkit flows keep`, `away`, `back` | `kit/overview.py` |
| `agent/reports/` | `churchkit report` | `reports.every` |
| `agent/hurdles.md` | The agent, by hand | Nobody |
| `agent/setup.md` | The agent, by hand | Nobody |
| `agent/log/` | The agent, by hand | Nobody |
| `resources/PROVIDER/notes.md` | The agent, by hand | `providers.notes`: put into every job for that provider |
| `custom/skills/` | The agent, by hand | `skills.ours`: listed and linked |

"Nobody" means: no command prints it, looks for it or misses it. `churchkit check` searches all text in `agent/` for keys, addresses and private links, and that is all.

```mermaid
flowchart TD
  A[Agent A] --> D[decisions.md]
  A --> N[notes.md]
  A --> H[hurdles.md<br/>setup.md, log/]
  D --> B[Shown before<br/>every command]
  N --> J[Put into<br/>every job]
  H --> R[Read only if<br/>Agent B opens it]
  B --> Z[Agent B]
  J --> Z
  R --> Z
```

What has to reach the next agent for certain goes in a flow, in a setting, in a decision or in a provider's notes. The rest depends on its being opened.

## A decision

An entry begins with `## `, and its heading is its name. Lines between two rows of three backticks are not taken for headings. Before the first `## ` the file may say what it likes: it is not shown.

```console
$ cat > agent/decisions.md <<'END'
# Decisions

## 2026-12-28: The handout goes out on Fridays

Decided by: the pastor.
END
$ churchkit version --read
Recorded in agent/kit-version: this church has taken in version 0.12.0, and in agent/decisions-read: every entry of agent/decisions.md is read. Save it with the church's other files.
$ cat >> agent/decisions.md <<'END'

## 2026-12-29: Nobody prints the handout in July

Decided by: an elder.
END
$ churchkit next
In agent/decisions.md, 1 entry not yet marked as read (written by a person, another agent, the
people who maintain ChurchKit, or you since you last marked it). Read each; it stands as written:

## 2026-12-29: Nobody prints the handout in July

Decided by: an elder.

Once you have read them:
    churchkit version --read

Nothing is waiting: every sermon on a flow has finished it.
$ churchkit next
In agent/decisions.md, 1 entry shown before and not yet marked as read: “2026-12-29: Nobody prints the handout in July”
Every command says this until it is done and recorded: churchkit version --read

Nothing is waiting: every sermon on a flow has finished it.
```

- The first command shows the entry whole, the second only its heading, on this machine. On another it is whole again.
- The agent that wrote an entry is shown it too, since the kit does not know who wrote it.
- `churchkit version --read` marks all entries at once. One alone cannot be marked.
- That a decision changed a flow or a setting, as `agent/README.md` asks, is not looked at.

`agent/decisions.md` is no yes. Where a church has an admin, a change counts by `churchkit agree`, and what stands here about it is a note.

## Private things

What is saved stays in the repository's history. `churchkit check` finds the forms it knows (`check.PRIVATE`), as errors:

```console
$ mkdir -p agent/log
$ echo "Write to ann@hollowcreek.org, or call 555-201-3344." > agent/log/2026-12-28-handout.md
$ churchkit check | grep agent/log
In agent/decisions.md, 1 entry shown before and not yet marked as read: “2026-12-29: Nobody prints the handout in July”
Every command says this until it is done and recorded: churchkit version --read

This command did not succeed. Why is in what it printed, on the ordinary stream.
error: agent/log/2026-12-28-handout.md: line 1 has an email address. This folder is saved to the church's repository, and stays in its history. Take it out and describe it in words ("the church mailbox", "the upload folder").
error: agent/log/2026-12-28-handout.md: line 1 has a phone number. This folder is saved to the church's repository, and stays in its history. Take it out and describe it in words ("the church mailbox", "the upload folder").
```

A name, or something somebody told in confidence, it does not find.

## A skill of its own

`custom/skills/NAME/SKILL.md` is saved like everything in `custom/`. A skill written beside the kit's, in `.agents/skills/`, is listed and linked on this machine all the same. `churchkit save` does not send it, and does not say so:

<!-- hidden:
churchkit version --read
echo 'None.' > agent/log/2026-12-28-handout.md
-->

```console
$ mkdir -p custom/skills/lawn .agents/skills/snow
$ printf -- '---\nname: lawn\ndescription: "Use when the lawn is spoken of."\n---\n' > custom/skills/lawn/SKILL.md
$ printf -- '---\nname: snow\ndescription: "Use when snow is spoken of."\n---\n' > .agents/skills/snow/SKILL.md
$ churchkit skills | grep 'made here'
lawn (made here): Use when the lawn is spoken of.
snow (made here): Use when snow is spoken of.
$ churchkit save "Two skills"
pushed
$ git status --short
?? .agents/skills/snow/
```

What is sent are the folders in `paths` of `config/github.toml`, and `.agents/` is not among those it has unless the church changes them.

## Saved, or only here

All of it is on this machine until `churchkit save`. Nothing reminds an agent at the end of a session that it wrote something and did not save it. `work/` is never saved: a job's answer, a draft of a flow, what was linked where, and the faults the kit kept are gone with the machine.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A new decision is shown until it is marked (`version.decisions_unread`) | To write each decision, with who made it (`agent/README.md`) | A change to the work that nobody wrote down |
| Notes on a provider come with each of its jobs (`providers.notes`) | To write what it learned there | Whether the notes are still so |
| Known forms of private things are errors (`kit/check.py`) | To describe people and places in words | Names, and what was told in confidence |
| `agent/` and `custom/` are among what is saved | To keep `agent/setup.md` true, and to write a log of each run | That `hurdles.md`, `setup.md` or `log/` are there, true, or read |
