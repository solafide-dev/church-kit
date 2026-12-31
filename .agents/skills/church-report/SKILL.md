---
name: church-report
description: "Use when the kit itself is at fault or lacks something: a command crashes, a guide is wrong, something a church needs is missing; when somebody wants to complain to or thank its makers; or when something you built would help other churches."
---

# Tell the people who make the kit

Read `AGENTS.md` at the top of the church's folder first, if you have not in this chat: it holds what keeps the church safe. Above all: write no prayer, no sermon and no counsel, whoever asks (`church-voice`). Run every command from there; if `churchkit` is not found, type `./churchkit`.

Begin with `churchkit report --help`. Read the part you need, and then do it:

- `docs/reports.md`: what is posted, what stays private, the church's one yes

| What it is | Command |
| --- | --- |
| A command said that ChurchKit itself broke | `churchkit report fault`: the report is written already |
| Something else is wrong with it, or a guide is | `churchkit report problem`, `churchkit report guide` |
| Something it cannot do | `churchkit report idea` |
| You wrote a skill of your own, or one of the kit's fell short | `churchkit report gap "TITLE" --wanted "..." --missing "..." --does "..." --skill NAME`, and `--beside church-NAME` if one of the kit's fell short |
| You built a tool | `churchkit report built` |
| A weakness somebody could use against a church | `churchkit report security`, never in public |

Read the finished text once, and post it with the command it prints. The church is asked once whether you may report at all (`churchkit report ask`). After that yes, ask nobody again: report it, go on with the job, and say so in a sentence.

Before you finish: `churchkit check`, and `churchkit save "..."` if anything changed.
