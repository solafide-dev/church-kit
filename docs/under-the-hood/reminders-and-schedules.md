# Reminders and schedules

What the kit can do at a set time, which is nothing, and what the agent's own schedule has to do.

The kit is a program that ends when its command is done. It has no clock that runs, no service and no timer. A time in a flow is a thing to compare with when somebody runs a command.

```mermaid
flowchart TD
  S["The agent's schedule"] -->|"starts the agent"| R["churchkit run"]
  R --> N["churchkit next"]
  N --> J["churchkit do: the job"]
  J --> T["The agent sends"]
  T --> D["do --done"]
```

| Part | Whose |
| --- | --- |
| Starting at nine on Saturday | the agent's product, or a timer of the machine, or GitHub's schedule |
| Knowing who is on slides that week | the kit, `tools/remind/tool.py` |
| The words, with the blanks filled in | the kit |
| Sending | the agent |
| Knowing that it was sent | nobody. `--done` is the agent's word |

A timer that runs commands alone cannot send a reminder: the step is the agent's.

## The flow

`every` is allowed on a flow with `on = "church"`. It takes days of the week and one time, by the church's own time zone (`days.comes_around`): `Saturday 09:00`, `Monday, Thursday 18:30`, `day 07:00`. No dates, no "first Monday", no month.

`every` starts nothing. Two things read it: the pictures and pages of flows, and `overview.due`.

<!-- church: elders -->
<!-- hidden: churchkit serving 2027-01-03 slides "Mia Lund" -->
```console
$ churchkit remind --role slides --every "Saturday 09:00" --by ada-vale --way chat --words "Remind whoever does slides on Saturdays." | tail -n 3
The kit starts nothing by itself. Set this on your own schedule now, and say so if you cannot:
  Every Saturday 09:00: churchkit run remind-slides --again && churchkit next remind-slides, and do what that says.
Where it did not run, `churchkit next` says so.
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
```

## When it is due

`churchkit next` with no name looks at each such flow (`overview.due`). Saturday came, and nothing ran it:

<!-- clock: +5 days -->
```console
$ date -d "$(cat $HOOD/clock)" '+%A %H:%M in UTC'
Saturday 15:03 in UTC
$ churchkit next
Remind whoever is on slides: due since Saturday 09:00: churchkit run remind-slides --again, and then: churchkit next remind-slides
```

## When it did not run

`churchkit remind` says "Where it did not run, `churchkit next` says so". It does for the first 20 hours, and later only when it had run at least once. For one that never ran, it falls silent:

<!-- clock: +1 days -->
```console
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
```
<!-- clock: +14 days -->
```console
$ churchkit next
Nothing is waiting: every sermon on a flow has finished it.
$ churchkit flows | tail -n 1
remind-slides comes around by itself only if your own schedule starts it. Every Saturday 09:00: churchkit run remind-slides --again && churchkit next remind-slides, and do what that says.
```

Three Saturdays went by. That is the case of an agent that never set the schedule. `churchkit flows` says of each such flow, always, that it comes around only by the agent's own schedule; it does not say that this one never did. After one run, a missed one is said:

```console
$ churchkit run remind-slides
Began a run of remind-slides. `churchkit go remind-slides` does what code can; `churchkit next remind-slides` says what is left.
$ churchkit do remind-slides remind
  Nobody is written down for slides at the next service. Ask the church who it is, and then: churchkit serving YYYY-MM-DD "slides" "NAME"
Failed.
[exit 1]
```

The job could not be made, since nobody is written down for the next service. The run began all the same, and counts as one:

<!-- clock: +8 days -->
```console
$ churchkit next
church/flow-remind-slides  (flow: remind-slides)
  ready   remind: Remind somebody (the agent)
            churchkit do church/flow-remind-slides remind
Remind whoever is on slides: it was due on Saturday at 09:00 and did not run. Is it in your own schedule? Every Saturday 09:00: churchkit run remind-slides --again && churchkit next remind-slides, and do what that says.
```

And `churchkit next SERMON` or `--flow NAME` says nothing of what is due. Nobody is told unless some agent runs `churchkit next`.

## Twice

`churchkit run` begins anew when the last run is done, on the same day too. With `--again`, which the line for the schedule has, also when it is not done. The job tells the agent not to remind somebody twice; the kit keeps no list to hold it to:

<!-- church: elders -->
<!-- hidden: churchkit serving 2027-01-03 slides "Mia Lund"
churchkit remind --role slides --every "Saturday 09:00" --by ada-vale --way chat --words "Remind whoever does slides on Saturdays." -->
```console
$ churchkit run remind-slides --again > /dev/null; churchkit do remind-slides remind > /dev/null; churchkit do remind-slides remind --done
Done.
$ churchkit run remind-slides --again > /dev/null; churchkit do remind-slides remind > /dev/null
$ sed -n '/^### /,$p' work/flow-remind-slides/remind/job.md
### Mia Lund

> Hi Mia, just a reminder that you're on slides on Sunday, January 3. Can't make it? Let me know.

churchkit tell --to mia-lund "Hi Mia, just a reminder that you're on slides on Sunday, January 3. Can't make it? Let me know."
```

## Two services on one day

The names are those of both services; `{service}` and `{time}` are of the first in the list alone:

<!-- church: elders -->
<!-- hidden: churchkit serving 2027-01-03 slides "Mia Lund" --at Sunday
churchkit serving 2027-01-03 slides "Tom Hale" --at Evening
sed -i 's/ "date"/ "time": "18:00",\n "date"/' data/services/2027-01-03-evening.json
sed -i 's/ "date"/ "time": "10:00",\n "date"/' data/services/2027-01-03-sunday-service.json
churchkit remind --role slides --every "Saturday 09:00" --say "Hi {name}, you are on {role} at {time}. {date}" --by ada-vale --way chat --words "Remind them with the time."
churchkit run remind-slides
churchkit do remind-slides remind -->
```console
$ churchkit serving
2027-01-03, Evening: slides: Tom Hale
2027-01-03, Sunday service: media: Mia Lund; slides: Mia Lund
$ sed -n '/^### /,$p' work/flow-remind-slides/remind/job.md
### Tom Hale

> Hi Tom, you are on slides at 18:00. {date}

churchkit tell --to tom-hale "Hi Tom, you are on slides at 18:00. {date}"

### Mia Lund

> Hi Mia, you are on slides at 18:00. {date}

churchkit tell --to mia-lund "Hi Mia, you are on slides at 18:00. {date}"
```

Mia serves in the morning, and is told the evening's time. `{date}` is no blank, and goes out as it is typed.

## A day for something else

A clip or a sermon with a day (`goes_out`) is posted when `churchkit go` runs on that day after that hour. The same holds for it: no run, no post.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Who it is, is looked up when the job is made (`tools/remind/tool.py`) | To have a schedule, and to say so if it cannot | That there is one |
| A name that nobody goes by stops, or is said in the job | To send each once | That it went out, and once |
| A missed time is said by `churchkit next`, for 20 hours, or after a first run (`overview.due`) | To run `churchkit next` | A flow that never ran, after 20 hours |
| Nothing runs without a yes to the flow (`agreed.stops`) | To write what starts the work in `agent/setup.md` | Whether it is there |

**Belongs with:** [`churchkit remind`](commands/remind.md), [`churchkit serving`](commands/serving.md), `churchkit run`, `churchkit next`; [No answer](no-answer.md).
