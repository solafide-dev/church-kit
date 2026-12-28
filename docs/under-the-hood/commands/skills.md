# churchkit skills

Shows the skills in the church's folder, and links them where the agent's product looks for skills of its own.

<!-- church: small -->

## When to reach for it

- **Once for each agent and machine:** `churchkit skills link`, typed `./churchkit skills link` at the top of the church's folder. It also puts `churchkit` on the path.
- **After a skill was written, renamed or taken away** in the church's folder.
- **When `churchkit check` says** that skills are not linked.

It does not write a skill, and it does not read one to the agent. What a skill is, and which files are skills: a folder with a `SKILL.md`, in `.agents/skills/` (the kit's) or `custom/skills/` (the church's own).

| | |
| --- | --- |
| **Reads** | Both folders of skills, the agent's own folder of skills and its page of instructions, `work/_kit/skills.json` |
| **Writes, outside the church's folder** | Links in the agent's folder, a line in its instructions, and a small program `churchkit` on the path |
| **Writes, in it** | `work/_kit/skills.json`, and a `skill.yaml` beside each skill in `custom/skills/` |
| **Needs** | No network, no key, and no yes, though it writes to the agent's own page |
| **Code** | `cli.cmd_skills`, `kit/skills.py`, `start.put_on_the_path` |

## Which agent

`skills.here` decides where to link: what was given, else what was noted on this machine, else Muse where its folders are there. `skills.AGENTS` has the places:

| `--agent` | Its skills | Its instructions |
| --- | --- | --- |
| `muse` | `~/workspace/custom-skills` | `~/AGENTS.md` |
| `claude` | `~/.claude/skills` | `~/.claude/CLAUDE.md` |
| `codex` | `~/.agents/skills` | `~/.codex/AGENTS.md` |
| `grok` | `~/.agents/skills` | not known: the line is printed, to be put in by hand |

`--folder` and `--page` name another place, and go before `--agent`. `--none` notes that the agent finds the skills in the church's folder.

Where nobody can tell:

```console
$ churchkit skills link
Which agent are you? The kit's skills are to be linked in the folder where you look for skills of your own:
  Muse: churchkit skills link --agent muse   (~/workspace/custom-skills)
  Claude Code: churchkit skills link --agent claude   (~/.claude/skills)
  Codex: churchkit skills link --agent codex   (~/.agents/skills)
  Grok Build: churchkit skills link --agent grok   (~/.agents/skills)
  another: churchkit skills link --folder YOUR-FOLDER-OF-SKILLS --page YOUR-OWN-INSTRUCTIONS   (your docs say where; leave --page out if you have none)
If you are always opened in the church's own folder, and find skills in its .agents/skills, .claude/skills or .grok/skills, nothing is needed: churchkit skills link --none
[exit 1]
```

## Linking

```mermaid
flowchart TD
  A[Put churchkit<br/>on the path] --> B[Compare the<br/>two folders]
  B --> C[Take out our<br/>dead links]
  C --> D[Link what<br/>is missing]
  D --> E{Line in the<br/>instructions?}
  E -->|no| F[Add it at the end]
  E -->|yes| G[Note where,<br/>in work/]
  F --> G
  G --> H{Name taken?}
  H -->|yes| I[Say so, exit 1]
  H -->|no| J[Exit 0]
```

The skills are links to folders, so an update of the kit reaches the agent without another command; only a new or a dropped skill needs one, and `churchkit update` runs it.

In this made-up church another program with the command's name is on the path already, so nothing is put there, and `grep` leaves out the line that says so.

```console
$ churchkit skills link --agent claude | grep -v 'another program' | sed 's/skills: .*/skills: .../'
/home/you/hood/bin/churchkit is another program of the name churchkit, and it is left as it is. This one is typed churchkit at the top of the church's folder.
linked in /home/you/home/.claude/skills: ...
/home/you/home/.claude/CLAUDE.md says now to read the church's AGENTS.md first.
All 20 skills are linked in /home/you/home/.claude/skills, and /home/you/home/.claude/CLAUDE.md says to read the church's AGENTS.md first.
$ ls ~/.claude/skills | wc -l
20
$ cut -c1-120 ~/.claude/CLAUDE.md
Before any work for Grace Chapel, in every session, read /home/you/church/AGENTS.md first and follow it. Its command is churchkit; where that is not found, type churchkit in that folder.
$ cat work/_kit/skills.json
{
 "folder": "/home/you/home/.claude/skills",
 "page": "/home/you/home/.claude/CLAUDE.md",
 "none": false
}
$ churchkit skills | tail -1
All of them are linked in /home/you/home/.claude/skills, and /home/you/home/.claude/CLAUDE.md names the church's AGENTS.md.
```

Again: nothing is done twice.

```console
$ churchkit skills link | tail -1
All 20 skills are linked in /home/you/home/.claude/skills, and /home/you/home/.claude/CLAUDE.md says to read the church's AGENTS.md first.
$ grep -c 'Before any work' ~/.claude/CLAUDE.md
1
```

## Skills of the agent's own

They are left where they are, and named once. One that has the name of a skill in the church's folder keeps its place, and the church's gets no link:

<!-- hidden:
mkdir -p ~/other/lawn ~/other/church-people
printf -- '---\nname: lawn\ndescription: Mow it.\n---\n' > ~/other/lawn/SKILL.md
printf -- '---\nname: church-people\ndescription: Ours.\n---\n' > ~/other/church-people/SKILL.md
mkdir -p .agents/skills/church-people
printf -- '---\nname: church-people\ndescription: "Use when people are spoken of."\n---\n' > .agents/skills/church-people/SKILL.md
churchkit reference
-->

```console
$ churchkit skills link --folder ~/other --page ~/other.md > work/said; echo "exit $?"; grep -v '^linked\|another program' work/said
exit 1
/home/you/hood/bin/churchkit is another program of the name churchkit, and it is left as it is. This one is typed churchkit at the top of the church's folder.
/home/you/home/other.md says now to read the church's AGENTS.md first.
All 20 skills are linked in /home/you/home/other, and /home/you/home/other.md says to read the church's AGENTS.md first.
/home/you/home/other/church-people is your own and has the name of a skill in the church's folder, so that one has no link. Put yours aside: churchkit skills aside church-people
You have skills of your own there. Read each once, and leave what has nothing to do with this church alone:
  church-people: Ours.
  lawn: Mow it.
Is one for the same work as a skill of the kit's? Put it aside and use the kit's: churchkit skills aside NAME. A copy is kept.
Does one do something for the church that the kit's skills lack? That is a gap in ChurchKit, and other churches have it too. One is not shared yet: churchkit report gap "TITLE" --wanted "what the church wanted" --missing "what ChurchKit lacked" --does "what your skill does"
```

The line that begins with "All" is there though one is not linked. The exit code and the line after it are right.

`churchkit skills aside NAME` moves one of them, whole, to a folder beside, and links again:

```console
$ churchkit skills aside church-people | grep -v 'another program' | sed 's/skills: .*/skills: .../'
church-people is put aside, whole, in /home/you/home/other-aside/church-people. You are not shown it any more.
/home/you/hood/bin/churchkit is another program of the name churchkit, and it is left as it is. This one is typed churchkit at the top of the church's folder.
linked in /home/you/home/other: church-people
All 20 skills are linked in /home/you/home/other, and /home/you/home/other.md says to read the church's AGENTS.md first.
Look through it once: does it know something that the kit's skill for this work does not? Tell of that, and not of what is this church's own: churchkit report gap "TITLE" --wanted "..." --missing "what the kit's skill lacks" --does "what yours says" --beside NAME-OF-THE-KITS-SKILL
$ ls ~/other-aside
church-people
$ churchkit skills aside church-people
church-people is linked from the church's folder, and is not to be put aside.
[exit 1]
$ churchkit skills aside nothing
There is no skill 'nothing' of yours in /home/you/home/other.
[exit 1]
```

## A church's folder in another place

A link counts as the kit's only where it leads into this folder (`skills._leads_here`). When the folder was moved, or a second copy is linked on the same machine, the older links count as the agent's own. They are not replaced,
the message says to put them aside, and that is refused when they lead nowhere:

<!-- hidden:
mkdir ~/moved
ln -s /home/nobody/church/.agents/skills/church-people ~/moved/church-people
-->

```console
$ churchkit skills link --folder ~/moved | grep church-people$
/home/you/home/moved/church-people is your own and has the name of a skill in the church's folder, so that one has no link. Put yours aside: churchkit skills aside church-people
$ churchkit skills aside church-people
There is no skill 'church-people' of yours in /home/you/home/moved.
[exit 1]
```

What helps is to take the dead links out by hand and link again. No message says so. The line in the instructions that names the old folder stays too, beside the new one.

## Two agents on one machine

One place is noted, the last one. The links for the first agent work on, but `churchkit update` and `churchkit check` look only at the last.

## Run twice, or broken off

Safe: each run looks at what is there and does the rest.

## Exit codes

| Code | When |
| --- | --- |
| 0 | Everything is linked, or `--none` |
| 1 | It is not known where, something is missing or a name is taken. `churchkit skills` alone gives 1 too while nothing is linked |

## Where it leaves the agent

After `link` with exit 0 its product can show it each skill in a new session. Whether it does in this one is the product's to say: the kit does not know. It is told what to put aside and what to report, and not to begin a new session.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Each skill has a link, or it is said which has none (`skills.stand`) | To read its own skills once, and to put aside one for the same work | That the product shows the skills, or that the agent opens one |
| Nothing of the agent's own is changed but one line at the end of its page (`skills._see_to_the_line`) | To put the line in by hand where a program may not | That the line is followed. Only the path of `AGENTS.md` in the page is looked for |
| `churchkit check` says when a link is missing, on the machine where they were linked (`skills.for_check`) | To run `link` on a new machine | A machine where nobody ever ran it |

## Goes with

[update](update.md), [report](report.md), [How an agent comes to the kit](../how-an-agent-comes-to-the-kit.md).
