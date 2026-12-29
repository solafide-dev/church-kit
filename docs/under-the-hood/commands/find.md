# `churchkit find`

Lists the records of which one part was made by an older kit, by one tool, or by a person, an agent or a tool.

## When to reach for it

When a new version says that something made before it is wrong, and it has to be known which sermons that is. Not for a sermon's subject, passage or words: this command does not look at what a piece says, only at who made it.
There is no command in the kit that searches titles or transcripts.

Afterwards you have ids to give to `churchkit do SERMON STEP --again` or `churchkit transcripts --again`. The command does not name them; the repair is yours to know.

## What it does

`cmd_find` in `kit/cli.py` loads every record of the type (`records.every`), looks up what is noted of the part (`records.source_of`), and compares versions. It writes nothing.

<!-- church: data -->

```console
$ churchkit find --part summary --by agent
2026-12-20-the-good-shepherd                 summary: agent, read-transcript, by 0.12.0, 2026-12-21
1 sermons
$ churchkit find --part transcript --before 0.12.0
0 sermons
$ churchkit find --part posts --type sermon
2026-12-20-the-good-shepherd                 posts.facebook: person, by 0.12.0, 2026-12-22
1 sermons
$ churchkit find --part parts --type song --tool library-from-openlp
song/harbor-lamp                             parts: tool, library-from-openlp, by 0.12.0, 2026-12-22
song/morning-field                           parts: tool, library-from-openlp, by 0.12.0, 2026-12-22
song/the-harbor-lamp                         parts: tool, library-from-openlp, by 0.12.0, 2026-12-22
3 records
```

| Option | What it does |
| --- | --- |
| `--part` | Required. A piece's name. `media` and `posts` give a line for each copy or place; `media.` with a copy's id gives that one. |
| `--before`, `--since` | Older than this version; this version or newer. |
| `--tool` | Made by this tool. |
| `--by` | `person`, `agent` or `tool`. A part with nothing noted of it counts as a person's. |
| `--type` | Another type than a sermon. |

A part whose kit is not known is not listed under `--before`. It is counted at the end ("more were made by a version that is not known"), unless it is a person's.

## When it refuses

```console
$ churchkit find --part colour
'colour' is not something a sermon has. It has: title, date, speaker, passage, topical, description, summary, topics, sections, picture, ai_content, media, transcript, sermon_bounds, goes_out, goes_to, posts, recording, video, subtitles, loudness, wording, filed, custom-questions.
[exit 1]
$ churchkit find --part transcript --before last
'last' is not a version of the kit, such as 0.7.1.
[exit 1]
$ churchkit find --part title --type retreat
There is no type 'retreat'. The types: clip, person, saved-order, sermon, service, song.
[exit 1]
```

Finding nothing is no failure: `0 sermons`, and it ends with 0. One record in the church that is not JSON stops the whole command (see [Records and files](../records-and-files.md)). It needs no yes, extra or network, and can be run any number of times.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The version and the tool are written by the code that saves a part (`history.set_source`), so an agent does not have to remember to. | Nothing. | What was changed in a file by hand: it goes on saying who gave it before. |

Belongs with: [transcripts](transcripts.md), [History](../history-and-sources.md).
