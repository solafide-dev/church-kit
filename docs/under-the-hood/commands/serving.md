# `churchkit serving`

Who does what at a service on one day: written down, or seen.

Reach for it when somebody says who is on slides, sound, music or the nursery on a date. A title (what somebody is) goes with the person, by `churchkit people`. The preacher is the sermon's `speaker`, by `churchkit set`. A whole order of service comes in by a flow.

Afterwards a role of that day can be asked (`who = { role = "media" }` in a flow) and reminded (`churchkit remind --role`).

The code is `cli.cmd_serving`. It writes one file, the order of service of that day: `data/services/ID.json`, or `work/service/ID/record.json` where services are kept on one machine. When there is none, it begins one with a date, a name and the people.

## Seeing it, and writing it

<!-- church: elders -->
```console
$ churchkit serving
2027-01-03, Sunday service: media: Mia Lund
$ churchkit serving 2027-01-03 slides "Mia Lund" "Zed Young"
2027-01-03, Sunday service: media: Mia Lund; slides: Mia Lund, Zed Young
Zed Young is not written down by that name, so nobody can write to them: churchkit people add "Zed Young" --email ADDRESS
$ churchkit serving 2027-01-03 Slides "Tom Hale"
2027-01-03, Sunday service: media: Mia Lund; Slides: Tom Hale
$ churchkit serving 2027-01-10 slides "Mia Lund"
2027-01-10, Sunday service: slides: Mia Lund
$ written
~ data/services/2027-01-03-sunday-service.json
+ data/services/2027-01-10-sunday-service.json
  work/_kit/locks/ (lock files)
$ cat data/services/2027-01-10-sunday-service.json
{
 "id": "2027-01-10-sunday-service",
 "type": "service",
 "name": "Sunday service",
 "date": "2027-01-10",
 "serving": [
  {
   "role": "slides",
   "names": [
    "Mia Lund"
   ]
  }
 ],
 "sources": {
  "serving": {"by": "person", "at": "2026-12-28T15:03:00+00:00", "kit": "0.12.0"}
 }
}
```

The names given are the names of that role from then on: "Slides" with Tom took Mia and Zed off. Nothing is added to a role, no role can be taken away by this command, and no line says who was there before.

## Several services on one day

```console
$ churchkit serving 2027-01-03 slides "Mia Lund" --at Evening
2027-01-03, Evening: slides: Mia Lund
$ churchkit serving 2027-01-03 slides "Mia Lund"
2027-01-03 has 2 services: Evening, Sunday service. Say which: --at "NAME"
[exit 1]
$ churchkit serving 2027-01-03 slides "Mia Lund" --at evening
2027-01-03, Evening: slides: Mia Lund
```

`--at` finds a service by a part of its name. When none has it, a new one is begun with that name, so a slip of the pen makes a second service.

## When it stops

```console
$ churchkit serving Sunday slides "Mia Lund"
'Sunday' is no day. Write it like 2027-01-03.
[exit 1]
$ churchkit serving 2027-01-03 slides
Say what they do, and who: churchkit serving 2027-01-03 "slides" "Mia Lund"
[exit 1]
```

A day that is over is taken like any other. Nobody's yes is asked for, and `--by` is no option here: who serves is no title.

## Twice, and broken off

The same command twice leaves the same file, with a new time beside `serving`. It is one write under `records.BOOKS`.

## What the agent is told next

That a name is not written down, with the command to add them. Where a flow is already asking whoever had the role before, that is not said: `churchkit next` works it out afresh and names the new one.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The day is a day, and one service is meant | Nothing | That they know they are on, or have said yes to it |
| A name that nobody goes by is said (`people.called`) | To add them | That two people of one name are meant apart. It is said later, by `churchkit next` |

**Belongs with:** `churchkit remind`, `churchkit people`; [People, titles and roles](../people-titles-and-roles.md), [Reminders and schedules](../reminders-and-schedules.md).
