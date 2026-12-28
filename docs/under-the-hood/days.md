# A day for a post

`goes_out` on a sermon or a clip holds its posts until a day, or an hour of it. `goes_to` says to which places it goes.

Both are pieces of the record. `churchkit set` writes them, `days.read` and `days.read_places` read what was typed, and `days.holds` and `days.settled` are what a step is held by.

## Setting a day

<!-- church: outside, git -->
<!-- hidden:
mkdir -p work/2026-12-27-the-good-shepherd
printf x > work/2026-12-27-the-good-shepherd/recording.mp3
churchkit flows write
churchkit pass 2026-12-27-the-good-shepherd approve --by "the pastor"
-->
```console
$ churchkit set 2026-12-27-the-good-shepherd goes_out "tomorrow 18:00"
2026-12-27-the-good-shepherd: goes_out set
  goes out on Tuesday 29 December from 18:00: hall
$ grep goes_out data/sermons/2026-12-27-the-good-shepherd.json
 "goes_out": "2026-12-29 18:00",
  "goes_out": {"by": "person", "at": "2026-12-28T15:04:00+00:00", "kit": "0.12.0"}
$ churchkit set 2026-12-27-the-good-shepherd goes_out 2026-12-27
Sunday 27 December is over already. Today is Monday 28 December, by the church's clock.
[exit 1]
$ churchkit set 2026-12-27-the-good-shepherd goes_out "next week"
'next week' is not a day. Write it like 2026-12-28, "2026-12-28 18:00", today, tomorrow or friday.
[exit 1]
```

It takes a date, `today`, `tomorrow` or a day of the week, with an hour or without. A day of the week is the next one **after** today: `monday` on a Monday is a week away. The clock is the church's (`timezone` in `church.toml`), not the machine's.

## Three states

```mermaid
stateDiagram-v2
  [*] --> tocome: day set
  tocome --> here: day, or its<br>hour, begins
  here --> posted: churchkit go
  here --> over: midnight
  over --> tocome: another day
  state "to come" as tocome
```

`days.stands` works this out afresh each time. Nothing is stored but the day.

```console
$ churchkit go

ran 0 steps
waiting:
  2026-12-27-the-good-shepherd  hall: it goes out on Tuesday 29 December from 18:00
$ churchkit do 2026-12-27-the-good-shepherd hall --again
  it goes out on Tuesday 29 December from 18:00
Not ready.
[exit 1]
```
<!-- clock: +34 hours -->
```console
$ churchkit next
2026-12-27-the-good-shepherd  (flow: sunday)
  ready   hall: Post the sermon to a place (code)
            churchkit do 2026-12-27-the-good-shepherd hall
  later   publish: Save the church's work to its repository (code), after hall
```

It is now after 18:00 on the day, and it may go out. **Nothing of the kit wakes for it.** Somebody has to run `churchkit go` between that hour and midnight: the agent's own schedule, a person, or a timer on the machine. If nobody does:

<!-- clock: +1 day -->
```console
$ churchkit go

ran 0 steps
waiting:
  2026-12-27-the-good-shepherd  hall: its day, Tuesday 29 December, went by without it, and nothing goes out late by itself. To put it out on another: churchkit set 2026-12-27-the-good-shepherd goes_out DAY (a date, today, or friday)
to tell the church: 2026-12-27-the-good-shepherd was to go out on Tuesday 29 December, and is not out: hall. It was not put out late. Ask for another day: churchkit set 2026-12-27-the-good-shepherd goes_out DAY
$ cat work/hall/wall.txt
cat: work/hall/wall.txt: No such file or directory
[exit 1]
```

A day that is over stays over. A machine that slept for a week does not put out everything at once when it wakes, and the church is to be told. Telling it is a line that `churchkit go` prints: the kit sends it to nobody.

## Which steps wait

Only steps with the tasks in `flows.POSTING`: a post, a clip, a story. The website does not wait. A sermon with a yes and a day next Friday is on the website with the next build. Sending a bulletin does not wait either.

- **Without a step of a flow, there is no day.** `churchkit use post` does not look at it ([Posting](posting.md)).
- **A clip waits for its sermon's yes too** (`days.sermon_first`), unless its flow says `ahead = true`.
- **A post that was sent off, and nobody saw the end of it,** may be asked after on any day, and nothing new is put out (`days.only_ask`). Only a place whose program keeps a note has such a state.
- **An agent that has posted already** can hand in its answer on any day (`runner._handed_in`): what is done is written down.

The day is no part of what a yes was given to. Moving it asks nobody again.

## Places

```console
$ churchkit set 2026-12-27-the-good-shepherd goes_to youtube
No step of a flow it is on posts to youtube. Its places: hall.
[exit 1]
$ churchkit set 2026-12-27-the-good-shepherd goes_to "not hall"
It would go nowhere then. To be done with it: churchkit leave FLOW 2026-12-27-the-good-shepherd
[exit 1]
$ churchkit set 2026-12-27-the-good-shepherd goes_to hall
2026-12-27-the-good-shepherd: goes_to set
  its day, Tuesday 29 December, went by, and it is not out: hall
```

| Typed | Means |
| --- | --- |
| `facebook, youtube` | these alone |
| `also facebook-story` | what it goes to now, and this |
| `not facebook-story` | what it goes to now, without this |

A step for another place is `skipped`, with the reason. A step that came into the flow **after** its yes is skipped as well (`days.settled`): the yes kept the places there were (`places` in the pause's entry), and a new one was not among them.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No posting step of a flow runs before its day, nor after it (`days.holds`) | To run `churchkit go` on the day: it needs a schedule of the agent's own | Whether anything is set to run then |
| A new place is not reached by an old yes (`days.settled`) | To tell the church that a day went by | Whether the church was told |
| A day in the past cannot be set (`days.read`) | Not to post by hand before the day | Whether anybody is there to run it between that hour and midnight |
