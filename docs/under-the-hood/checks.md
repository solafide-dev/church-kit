# The checks

What is held to a rule, when, and what a broken rule stops.

There are three kinds, and one command runs them all: [check](commands/check.md).

| Kind | Where | Can it be turned off? |
| --- | --- | --- |
| What the kit always looks at | `kit/check.py` | No |
| Rules that come with the kit | `checks/` | Off until `config/NAME.toml` says `on = true` |
| Rules of the church's own | `custom/checks/` | On while the file is there |

## When they run

```mermaid
flowchart TD
  A[churchkit save] --> C{an error?}
  B[GitHub's own run] --> C
  C -- yes --> X[stopped]
  C -- no --> D[goes on]
```

A save, by the command or a step, asks `check.before_sending`. GitHub runs the command before it makes the website (`.github/workflows/site.yml`). **Posting does not run them.** A sermon with an error goes to YouTube all the same, if its flow says so.

An error anywhere stops the whole save: one sermon without a passage holds up all of them.

## A rule

<!-- church: data -->

```console
$ cat custom/checks/has-a-passage.toml
title = "Every sermon has a passage"
about = "A made-up church's own rule."
level = "error"
needs = ["passage"]
$ churchkit unset 2026-12-20 passage
2026-12-20-the-good-shepherd: passage taken off
  opened again, to be done afresh: read. `churchkit next` says what comes next.
$ churchkit check | grep passage
error: data/sermons/2026-12-20-the-good-shepherd.json: has no passage (custom-has-a-passage: Every sermon has a passage)
$ sed -i 's/"public": true/"public": false/' data/sermons/2026-12-20-the-good-shepherd.json
$ churchkit check | grep -c 'Every sermon has a passage'
0
[exit 1]
```

A rule is held to the sermons on the website, unless it says `sermons = "all"` (`rules.run`). So a sermon breaks it only once it has had its yes, and not while it is being worked on.

| In the file | What it asks |
| --- | --- |
| `needs` | The sermon has these pieces |
| `places` | It is posted there, **or a copy of its recording is there** |
| `[shape.PIECE]` | More that a piece has to fit, as JSON Schema |
| `since` | Only sermons from this day on |
| `level` | `error` or `warning` |

A file `NAME.py` beside it may hold `check(record)`, which returns a line for each fault. It is code that the kit runs: it can do anything the user can. When it fails, that is said as a fault of the sermon.

## What is not looked at

Rules are for sermons only. For songs, services and clips there is what the kit always looks at. Private things are searched for in the folders that are written by hand, by patterns (`check.PRIVATE`), and not in `data/`.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| With an error nothing is saved by the kit, and GitHub makes no website. | To put the cause right and not the rule. | A post before it goes out. What is saved with plain `git push`. Whether what a record says is true. |

Belongs with: [check](commands/check.md), [checks](commands/checks.md), [A church's own](own-types-and-tools.md).
