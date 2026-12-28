# Faults and reports

What happens when the kit itself falls over, how that and other news reaches its makers, and how an answer comes back.

<!-- church: small -->

## A fault is not a refusal

| | Refusal | Fault |
| --- | --- | --- |
| Raised as | `SystemExit`, with a sentence | Any other error of Python's |
| Looks like | One sentence that says what to do | "ChurchKit itself broke here" |
| Kept | No | `work/_kit/faults/ID.json` |
| The agent's to mend | Often | No |

`start.main` catches what a command raises. Where a step falls over, `kit/runner.py` catches it and asks `faults.in_a_step`: only the kinds in `faults.SLIPS`, raised in the kit's own code, count as a fault there. A program that failed or a site that did not answer is told of as it is.

```mermaid
flowchart TD
  A[An error] --> B{Disk full?}
  B -->|yes| C[Say so]
  B -->|no| D{Last frame in<br/>custom/?}
  D -->|yes| E[The church's own:<br/>to mend here]
  D -->|no| F[Keep it, say<br/>one command]
  F --> G[next names it, until<br/>posted, dropped, or<br/>a new version]
```

## Run

Here a line is put into the kit that fails:

```console
$ echo "raise KeyError('Ann Hollow')" >> kit/songs.py
$ churchkit songs
ChurchKit itself broke here (KeyError in kit/songs.py, <module>). It is not you, and not the church's data, so there is nothing to look for in the files.
The church has not been asked yet whether you may report such things. Ask once: churchkit report ask. After a yes: churchkit report fault
Then go on with what you were asked. Say in a sentence what does not work just now, and don't make up what the command would have said.
[exit 1]
$ cat work/_kit/faults/*.json
{
 "id": "69327188",
 "version": "0.12.0",
 "ran": "churchkit songs",
 "kind": "KeyError",
 "said": "",
 "at": "2026-12-28T15:01:00+00:00",
 "times": 1,
 "lines": [
  "  File \"kit/start.py\", line 210, in main",
  "  File \"kit/cli.py\", line 2490, in main",
  "  File \"kit/cli.py\", line 2073, in cmd_songs",
  "  File \"kit/library.py\", line 15, in <module>",
  "  File \"kit/songs.py\", line 454, in <module>"
 ],
 "where": "kit/songs.py, <module>"
}
```

`said` is empty: what the error said has a word in it that may be a person's (`faults._said`). `ran` has the command, without what was typed after it (`faults._command`). The lines are those of the kit's own code.

- **The mark** `id` is made of the version, the kind of error and the last three places in the code. The same fault again counts up `times` and makes no second file.
- **It stays on this machine.** `work/` is never saved, and another machine does not know of it.
- **It goes to the ordinary stream,** with exit 1. `KIT_TRACE=1` prints Python's own page instead, and keeps nothing.

What to do about it depends on the church's answer (`faults.what_to_do`):

| The church said | The agent is told |
| --- | --- |
| Nothing yet | To ask once, `churchkit report ask` |
| Yes | To report it now, and to ask nobody |
| No | To write it in `agent/hurdles.md` |

## `churchkit report fault`

It writes the newest fault that waits. "Newest" is by the day it was first seen, and not by the last time. Where two wait, the one that has just happened again may be the other:

<!-- hidden:
sed -i '$d' kit/songs.py
churchkit report answer yes --by "the pastor"
f=$(ls -d .agents/skills/*/ | head -1); cp $f/SKILL.md work/kept.md; echo "No name." > $f/SKILL.md; churchkit reference; cp work/kept.md $f/SKILL.md
churchkit report fault --new
-->

```console
$ echo "raise KeyError('Ann Hollow')" >> kit/songs.py
$ churchkit songs
ChurchKit itself broke here (KeyError in kit/songs.py, <module>). It is not you, and not the church's data, so there is nothing to look for in the files.
The church has said yes to reports, and that yes covers this one: ask nobody. Report it now: churchkit report fault
Then go on with what you were asked. Say in a sentence what does not work just now, and don't make up what the command would have said.
[exit 1]
$ sed -i '$d' kit/songs.py
$ churchkit report fault --new --looked "Nothing there." | sed -n '3p'
Title: churchkit reference falls over: IndexError in kit/reference.py, skill_about
```

(The kit had been told to look at GitHub before, and what was seen is given with `--looked`: [report](commands/report.md).) The command that failed last was `churchkit songs`, and it is `churchkit reference` that was written up. `churchkit next` then names both:

```console
$ churchkit next | cut -c1-120
ChurchKit broke on 2026-12-28 at `churchkit songs` (KeyError in kit/songs.py, <module>). The church has said yes to reports, and that yes covers this one: ask nobody. Report it now: churchkit repo
ChurchKit broke on 2026-12-28 at `churchkit reference` (IndexError in kit/reference.py, skill_about). Its report is written and not posted yet. Go on with it: churchkit report again 6b86b273ff   (
```

## The other kinds

[report](commands/report.md) has the command for each. All of them go to one public repository, github.com/solafide-dev/church-kit, but for a weakness.

| Kind | Goes to |
| --- | --- |
| `problem`, `guide`, `gap`, `fault` | An issue |
| `idea` | Discussions, "Ideas" |
| `built` | Discussions, "Show and tell" |
| `comment`, or `--same` | Under what is there |
| `security` | GitHub's private reports |

A `problem` or `guide` that sounds like a weakness is stopped, and the agent is sent to `churchkit report security` (`cleaned.WEAK`).

### A gap

`churchkit next` names a skill that was made in the church's folder and that no `gap` report speaks of (`skills.not_shared`). It does so once on a machine, only where the church has said yes, and notes it as told as it prints it:

```console
$ mkdir -p custom/skills/lawn
$ printf -- '---\nname: lawn\ndescription: "Use when the lawn is spoken of."\n---\n' > custom/skills/lawn/SKILL.md
$ churchkit next | grep lawn
The skill 'lawn' in custom/skills/ was made here, and ChurchKit has not heard of it yet. It fills a gap that other churches have too: churchkit report gap "TITLE" --wanted "what the church wanted" --missing "what ChurchKit lacked" --does "what the skill does" --skill lawn
$ churchkit next | grep lawn
[exit 1]
```

## The states of a report

```mermaid
stateDiagram-v2
  direction TB
  [*] --> ready: text is written
  ready --> begun: post
  begun --> begun: again, not there
  begun --> posted: posted, or again finds it
  ready --> [*]: drop
  begun --> [*]: drop, not there
```

| State | Means | A file of it |
| --- | --- | --- |
| `ready` | Written, and nobody has handed it out | `agent/reports/ID.json`, with the text |
| `begun` | The steps were printed. It may be at GitHub | The same, and the text in `work/_kit/reports/ID.md` |
| `posted` | Seen there, or said by the agent to be there | The same without the text, with the address |

`agent/reports/` is saved with the church's files. So another machine goes on with a report that broke off, and looks for its number first.

## Not twice

1. **The same words** in this church: `reports.write` finds the report by a digest of its text.
2. **The same fault** in this church: by its mark, made of the command and the line with the error (`reports._fault`).
3. **The same fault from another church:** the mark stands in the last line of the post. It is believed only where the words are alike too, since anybody can write such a line.
4. **Something like it:** up to six are shown, and the agent says `--same` or `--new` (`reports.alike`).

What the kit cannot know is whether the button was pressed. That is why it looks for the number, and why the last line must not be cut off.

## The way back

When an entry of `CHANGELOG.md` names the number of a report of this church, the notice of that version, `churchkit version` and `churchkit report` ask to try it (`reports.to_try`). The answer goes there as a comment: `churchkit report comment NUMBER "..." --mended yes`.
What somebody writes under the post itself does not reach the church by the kit. Nothing looks for it.

## Who makes sure of what

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| An error is kept, and the agent gets one command (`faults.fell_over`) | To report it, and to go on with the job | That something wrong was done where nothing fell over |
| `churchkit next` names a fault until it is posted, dropped or a new version is here (`faults.for_next`) | To report other things at all | A report of another kind that was written and never posted |
| Nothing is posted by the kit itself: it hands out a text and steps | To post it as the church, once | Whether it was posted, where the kit cannot see GitHub |
| A report is looked for before it goes out again (`reports.again`) | To write down its address | Answers that people write under it |
