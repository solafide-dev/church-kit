# `churchkit remind`

Writes a flow that reminds somebody each week, and says what the agent has to put on its own schedule.

Reach for it when somebody wants a reminder that comes around. A single message now is `churchkit tell --to`. A job on a schedule that reminds nobody is a flow of its own, with `every`. The kit cannot remind once, on one date, by this command.

Afterwards there is a flow. Nothing happens by itself: the kit has no clock that runs ([Reminders and schedules](../reminders-and-schedules.md)).

The code is `cli.cmd_remind`. The step it writes uses the tool `remind`, in `tools/remind/`.

## Options

| Option | Does |
| --- | --- |
| `--role R` | whoever does this at the next service |
| `--title T` | everybody with this title, those among them that count as it |
| `--person NAME` | one person |
| `--every "Saturday 09:00"` | one day or several and a time, or `day 07:00`. By the church's own clock |
| `--say "..."` | the message, with `{name}`, `{role}`, `{service}`, `{day}`, `{time}`. May be left out with `--role` alone |
| `--name N` | the flow's name; `remind-` and whom, when left out |
| `--by`, `--way`, `--words` | an admin asked for it, and this is their yes |

One of the first three, and one only.

## Writing one

<!-- church: elders -->
```console
$ churchkit serving 2027-01-03 slides "Mia Lund"
2027-01-03, Sunday service: media: Mia Lund; slides: Mia Lund
$ churchkit remind --role slides --every "Saturday 09:00" --by ada-vale --way chat --words "Remind whoever does slides, Saturdays at nine."
flows/remind-slides.toml is written: Remind whoever is on slides, every Saturday 09:00.
agreed to by Ada Vale, by chat: the flow “Remind whoever is on slides” is new. It counts from now on

The kit starts nothing by itself. Set this on your own schedule now, and say so if you cannot:
  Every Saturday 09:00: churchkit run remind-slides --again && churchkit next remind-slides, and do what that says.
Where it did not run, `churchkit next` says so.
$ cat flows/remind-slides.toml
title = "Remind whoever is on slides"
on = "church"
every = "Saturday 09:00"

[steps.remind]
tool = "remind"
with = { role = "slides" }
$ written | grep -v words
+ data/agreed/flows/remind-slides.json
~ data/services/2027-01-03-sunday-service.json
~ flows/README.md
+ flows/remind-slides.md
+ flows/remind-slides.toml
+ flows/sunday.md
  work/_kit/locks/ (lock files)
```

What is on the agent's schedule, the kit does not know. It prints the line and trusts that it was set.

## Sending it

<!-- clock: +5 days -->
```console
$ churchkit run remind-slides --again && churchkit next remind-slides
Began a run of remind-slides. `churchkit go remind-slides` does what code can; `churchkit next remind-slides` says what is left.
church/flow-remind-slides  (flow: remind-slides)
  ready   remind: Remind somebody (the agent)
            churchkit do church/flow-remind-slides remind
$ churchkit do remind-slides remind
  this one is the agent's. The job is written in /home/you/church/work/flow-remind-slides/remind/job.md
Waiting.
$ sed -n '/^## What to do/,$p' work/flow-remind-slides/remind/job.md
## What to do

Send each reminder below, once, to that person alone. For each one the command under it says where they are
reached: run it, and send the message as it stands.

If it says that somebody can't be found or reached, tell the church, and don't guess who is meant. If you
reminded somebody of this same thing already, don't do it again. Write in `agent/log/` who was reminded, by
name only, and who was not.

## What to hand back

There is nothing to hand back but the fact that it is done: write `{}`.

## The material

### Mia Lund

> Hi Mia, just a reminder that you're on slides on Sunday, January 3. Can't make it? Let me know.

churchkit tell --to mia-lund "Hi Mia, just a reminder that you're on slides on Sunday, January 3. Can't make it? Let me know."
$ churchkit do remind-slides remind --done
Done.
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
```

`--done` is all that is kept: not who was reminded, nor that a message went.

## Without a word, and what is missing

<!-- church: elders -->
```console
$ churchkit remind --role ushers --every "Sunday 07:30"
flows/remind-ushers.toml is written: Remind whoever is on ushers, every Sunday 07:30.
It is new, so it starts once somebody who may has said yes to it: churchkit agree

The kit starts nothing by itself. Set this on your own schedule now, and say so if you cannot:
  Every Sunday 07:30: churchkit run remind-ushers --again && churchkit next remind-ushers, and do what that says.
Where it did not run, `churchkit next` says so.

Nobody is written down for ushers at the next service yet, so the kit does not know who that is. Ask the church where that stands, or who it is each week, and write it down:
  churchkit serving YYYY-MM-DD "ushers" "NAME"
$ churchkit run remind-ushers
Began a run of remind-ushers. `churchkit go remind-ushers` does what code can; `churchkit next remind-ushers` says what is left.
$ churchkit next remind-ushers
church/flow-remind-ushers  (flow: remind-ushers)
  blocked remind: Remind somebody: the flow 'remind-ushers' is new, and nobody who may has said yes to it yet: churchkit agree
a change waits for a yes: the flow “Remind whoever is on ushers” is new. Until then everything goes on as it was agreed to last. `churchkit agree` says what each is, and whom to ask
```

The run began, though the flow has nobody's yes. Its step is held (`agreed.stops`).

## When it stops

```console
$ churchkit remind --role slides
Say when: --every "Saturday 09:00". A day or several ("Monday, Thursday 18:30"), or "day 07:00".
[exit 1]
$ churchkit remind --role slides --title deacon --every "Saturday 09:00"
Say who is reminded, one of these: --role slides (whoever does that at the next service), --title deacon, --person "Mia Lund"
[exit 1]
$ churchkit remind --title elder --every "Saturday 09:00"
Say what the reminder says: --say "Hi {name}, ..."
[exit 1]
$ churchkit remind --title elder --every "the first Monday" --say "Hi {name}"
Say when: --every "Saturday 09:00". A day or several ("Monday, Thursday 18:30"), or "day 07:00".
[exit 1]
$ churchkit remind --role ushers --every "Saturday 09:00"
There is a flow 'remind-ushers' already. Change that one, or give this another name: --name
[exit 1]
$ churchkit remind --role slides --every "Saturday 09:00" --by john-carter --way email --words "Please"
John Carter may not change a flow: it takes any admin. To ask: Ada Vale (chat).
[exit 1]
```

All are exit 1, and no file is left. A blank that is not known, such as `{date}`, is no error: it stays in the message as it is typed.

## Twice, and broken off

Twice stops at the name. Broken off after the file was written, the flow is there and waits for a yes, and the second try stops at the name; `churchkit agree` takes it from there.

## What the agent is told next

The line for its schedule, and to say so if it cannot. And where nobody is written down for the role, the command for that. "Where it did not run, `churchkit next` says so" is so only in part: see [Reminders and schedules](../reminders-and-schedules.md#when-it-did-not-run).

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The time can be read (`days.comes_around`), and the flow has no mistake (`flows.problems`) | To set it on its own schedule | That it is there |
| It waits for a yes, where there is an admin (`agreed.take_at_once`) | To say when it cannot | That it can start by itself |
| Who it is, is looked up on the day (`tools/remind/tool.py`) | To send each once, to that person alone | That it was sent, and that nobody got it twice |

**Belongs with:** `churchkit serving`, `churchkit run`, `churchkit next`; [Reminders and schedules](../reminders-and-schedules.md).
