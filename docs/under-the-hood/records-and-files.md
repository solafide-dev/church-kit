# Records and files

Where the kit keeps what it knows of a sermon, a song or a service, and which fact is in which file.

## Three places

```mermaid
flowchart TD
  R["the record: what it is"] --> G[saved in git]
  P["the work: what is under way"] --> G
  W["work/: large files"] --> M[this machine only]
```

| Place | For a sermon | Holds |
| --- | --- | --- |
| The record | `data/sermons/ID.json` | What lasts: title, date, summary, where the recording exists (`media`), what was posted (`posts`), who gave each part, what happened |
| Its own files | `data/transcripts/ID.json`, `data/pictures/ID.jpg` | The two parts too large for the record, which points to them |
| The work | `data/progress/sermon/ID.json` | The flows it is on, the steps done, questions put, words not posted yet, the names of the working files |
| Working files | `work/ID/` | The recording, the video, subtitles, jobs and answers. Git never has them |

Other types have a folder of their own: `data/songs/`, `data/services/`, `data/saved-orders/`, `data/clips/`, `data/people/`. `records.path_for` works out the path. `config/data.toml` can say that a type is kept on this machine only (`contracts.kept`); its records are then at `work/TYPE/ID/record.json`.

A fact is in one of these only. Whether a sermon is posted is in the record's `posts` and nowhere in the work.

<!-- church: data -->

```console
$ cat data/progress/sermon/2026-12-27-the-gate.json
{
 "for": "sermon/2026-12-27-the-gate",
 "flows": {
  "lesson": {
   "plan": {"done": "2026-12-27T21:00:00+00:00", "tool": "plan", "by": "tool"}
  }
 }
}
$ churchkit show 2026-12-27
2026-12-27-the-gate: The Gate
  title         The Gate   [person, plan, kit 0.12.0]
  date          2026-12-27   [person, plan, kit 0.12.0]
  speaker       Sam Reed   [person, plan, kit 0.12.0]
  transcript    {"file": "transcripts/2026-12-27-the-gate.json", "model": "large-v3-turbo", "duration": 465.0, "made": "sha256:2fe4ff83736bf6f76ef1272a8a2fc4313d4ffd69840d4af7f400e178a5bbc332", "sermon_bounds": {"start": 0, "end": 465.0}}   [person, kit 0.12.0]
  the sermon is 7:45 long
  plays from: nowhere yet
  on the website: not yet, not before someone says yes at 'approve'
  ready   read: Read the transcript (the agent)
            churchkit do 2026-12-27-the-gate read
  ready   subtitles: Make subtitles from the transcript (code)
            churchkit do 2026-12-27-the-gate subtitles
  later   approve: Pause: Can this sermon be shown with this title and summary? (a person), after read, subtitles
  history:
    2026-12-27  made (person, plan), kit 0.12.0
$ opened
./  church.toml, pyproject.toml
agent/  kit-version
config/  make-website.toml
custom/pieces/  questions.json
custom/tasks/  write-questions.json
custom/tools/write-questions/  tool.toml
data/  kit.json
data/clips/  2026-12-20-the-good-shepherd-he-lies-at-the-gate.json
data/progress/sermon/  2026-12-27-the-gate.json
data/saved-orders/  morning-worship.json
data/sermons/  2026-12-20-the-good-shepherd.json, 2026-12-27-the-gate.json
data/services/  2027-01-03-morning-worship.json
data/songs/  harbor-lamp.json, morning-field.json, the-harbor-lamp.json
design/  design.toml
flows/  clips.toml, cut.toml, lesson.toml, service.toml, songs.toml
```

`show` loads every sermon to find the one that is meant (`records.every`). The songs, clips and services are opened to see whether any is still in an older format.

## A life

```mermaid
flowchart TD
  A[start: record and work made] --> B[steps: both written]
  B --> C{all steps done?}
  C -- no --> B
  C -- yes --> D[a line in its history]
  D --> E[the work's file goes]
```

When a flow is finished (`flows.close`), what was done is put in one line of the record's history and the steps are let go. With the last flow the work's file is deleted. The machine that did it keeps a copy in `work/ID/work.json` (`flows.LAST`); another machine has none.

## The id

A sermon's id is its date and title (`records.new_id`); a second of the same gets `-2`. One taken in without a title or date gets a stand-in, and takes its real id once both are known, before it is public (`runner.settle_id`). Every file named after it is moved, and the old id finds it until then.
Changing the title later does not change the id:

```console
$ churchkit set 2026-12-27 title "The Door"
2026-12-27-the-gate: title set
$ ls data/sermons
2026-12-20-the-good-shepherd.json
2026-12-27-the-gate.json
```

A command takes the id, a part of it that only one has, or `latest`, which is the newest by date.

## How it is written

- A file is written beside its name and then put in its place, so it is whole or as it was (`records._write`).
- One process writes at a time: `records.BOOKS` is a lock in `work/_kit/locks/`, let go by the machine when the process ends. A record is read again under the lock before a step's result goes in.
- The record is written first and the work after it (`records.save`). Stopped between the two, a post is known though its step is not marked.
- The lock is on one machine. Two machines meet in git (`churchkit pull`).

## At the edges

One broken file stops the commands for all of them, since all are loaded:

```console
$ echo '{' > data/progress/sermon/2026-12-27-the-gate.json
$ churchkit show 2026-12-20
ChurchKit itself broke here (JSONDecodeError in kit/progress.py, read). It is not you, and not the church's data, so there is nothing to look for in the files.
The church has not been asked yet whether you may report such things. Ask once: churchkit report ask. After a yes: churchkit report fault
Then go on with what you were asked. Say in a sentence what does not work just now, and don't make up what the command would have said.
[exit 1]
$ churchkit check | grep '^error'
error: data/progress/sermon/2026-12-27-the-gate.json: cannot be read as JSON (Expecting property name enclosed in double quotes: line 2 column 1 (char 2)).
```

What the first says is not so: it is the church's file. [check](commands/check.md) names it.

A working file on another machine is named and not found: the step says "made on another machine and not on this one" (`records.elsewhere`).

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A record is written whole or not at all, by one process at a time. No working file is saved to git. The website shows only what has `public` true, a title, a date, and something to play or read (`records.is_public`). | To use `churchkit set` and not to change a record's file by hand. | That a file changed by hand means what was intended: only its shape is looked at. That the working files are kept anywhere else. |

Belongs with: [History](history-and-sources.md), [Contracts](contracts.md), [migrate](commands/migrate.md).
