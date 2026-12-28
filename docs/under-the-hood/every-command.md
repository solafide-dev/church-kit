# What every command does

What happens around each `churchkit` command, before and after its own work: the notices, the exit codes, and what goes to which stream.

## Before its work

`kit/start.py` begins, and `cli.main` goes on:

```mermaid
flowchart TD
  A["churchkit NAME ..."] --> B{"known command,<br/>options right?"}
  B -- no --> E2["usage, exit 2"]
  B -- yes --> C{"a version or a decision<br/>not taken in yet?"}
  C -- yes --> N["said on the error stream"]
  C -- no --> D
  N --> D{"is the data in<br/>today's format?"}
  D -- no --> E1["stops, exit 1"]
  D -- yes --> W["the command's own work"]
```

1. **The notice.** While a version of ChurchKit, or an entry in `agent/decisions.md`, has not been marked as read, it is printed before every command but `version` and `update` (`version.banner`). It stops nothing. Under `CI` it is left out.
2. **A pull that broke off.** When `churchkit pull` was stopped half way, each command says so first.
3. **The data's format.** `data/kit.json` says it. In an older format most commands refuse; those in `cli.BEFORE_THE_MOVE` do not.

<!-- church: small -->
```console
$ mkdir -p agent; printf '# Decisions\n\n## 2026-12-27: the handout is printed on Fridays\n\nThe office asked for it.\n' > agent/decisions.md
$ churchkit next
Nothing records which entries of agent/decisions.md you have read. Read it all: it is how the
church's work is done, and someone else may have changed it.
Every command says this until it is done and recorded: churchkit version --read

Nothing is waiting: every sermon on a flow has finished it.
$ churchkit next 2> /dev/null
Nothing is waiting: every sermon on a flow has finished it.
$ churchkit nosuch 2>&1 | tail -1 | cut -c1-90
churchkit: error: argument COMMAND: invalid choice: 'nosuch' (choose from 'check', 'versio
$ echo '{"format": 2}' > data/kit.json; mkdir -p data/sermons; echo '{"id": "2026-12-20-hope", "title": "Hope", "date": "2026-12-20"}' > data/sermons/2026-12-20-hope.json
$ churchkit next 2> /dev/null; echo "ended with $?"
ended with 1
```

## Exit codes

| Code | When |
| --- | --- |
| 0 | It did what it was asked, also when that was only to say that something waits |
| 1 | It refused, or something failed. The reason is in what it printed |
| 2 | The command line was not understood |
| 130 | Stopped with Ctrl-C |

`churchkit skills` ends with 1 when something is not linked, though it only looked.

A mistake in ChurchKit's own code ends with 1 and is kept for a report (`faults.fell_over`). With `KIT_TRACE` set in the environment it falls over as Python does.

## Which stream

What a command answers goes to the ordinary stream. Notices go to the error stream, and so does what `SystemExit` prints when a command refuses. **An agent that reads only the ordinary stream misses why something was refused.** After a refusal that came with a notice, one more line says where to look.

## Names it takes

`ID` is found by `cli._sermon`: a whole id, a part that only one has, or `latest`, which is the newest by date, also one that is still to come. Sermons are looked through first. Another type is written with its name: `service/2026-12-27`, `clip/...`. For a flow for the church as a whole, the flow's name.

```console
$ echo '{"format": 3}' > data/kit.json
$ churchkit start handout --date 2027-01-03 --title "Kept" 2> /dev/null
plan: 1 new, 0 updated
  2027-01-03-kept
$ churchkit start handout --date 2027-02-07 --title "Kept Again" 2> /dev/null
plan: 1 new, 0 updated
  2027-02-07-kept-again
$ churchkit show latest 2> /dev/null | head -1
2027-02-07-kept-again: Kept Again
$ churchkit show kept 2>&1 | tail -1
2 sermons match 'kept': 2027-01-03-kept, 2027-02-07-kept-again
```

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A part of an id that fits several is refused, and never guessed (`cli._sermon`) | To read the notice, and to do what it says before the week's work | Whether it was done: `churchkit version --read` is taken at its word |
| No command works on data in another format | To look at the exit code, and at both streams | |
