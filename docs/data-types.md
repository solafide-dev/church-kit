# Data types

A flow works on something. Most often it is a **sermon**. It can also be an **order of
service**, which the kit has too, or something of the church's own: a retreat, a baptism,
a class. Each of these is a **type** of data.

A type says three things: what is kept about each one, what tells one from another, and
where it is kept. Everything else in the kit works the same for all of them: each has a
record, goes through its flow, waits at a pause, and can be shown, asked about and drawn.

## The types that come with the kit

| Type | Told from another by | Where it is kept |
| --- | --- | --- |
| `sermon` | Its id, from its date and title | `data/`, in the church's repository. |
| `service` | Its date and its name | `work/`, on this machine only. An order of service names volunteers and holds the words of songs, and the repository is public. See [Orders of service](orders-of-service.md). |

A sermon and a service on one day are linked by the date.

## Making one

Make a type when the church does the same work each time for something that is not a sermon,
and wants each one to be kept, checked and seen through to the end. For a job that keeps
nothing, a flow for the church as a whole is lighter
([Flows](flows.md#a-flow-that-runs-for-the-church-as-a-whole)).

Say the church holds retreats, and someone writes a packing list for each one.

**The type,** `custom/types/retreat.json`:

```json
{
  "title": "Retreat",
  "about": "A weekend away for part of the church.",
  "told_by": ["title"],
  "pieces": ["title", "date", "speaker", "custom-packing"],
  "kept": "repository"
}
```

| Key | What it holds |
| --- | --- |
| `title`, `about` | What it is, in words. |
| `told_by` | The pieces that tell one from another. All of them must be given when one is begun, and the same ones again mean the same record. |
| `pieces` | Everything kept about each one. The kit's pieces by their own names (`uv run kit pieces` lists them), the church's with `custom-` in front. |
| `kept` | `"repository"`: in `data/custom-retreat/`, saved and public like a sermon. `"here"`: in `work/custom-retreat/`, on this machine only. Choose `"here"` if it will hold anyone's private details. The kit then never sends it, and refuses to save if git would. |

The type is `custom-retreat` from then on. A transcript, a picture, and what is worked out
from a recording belong to sermons alone.

**A piece of its own,** if the kit has none that fits, `custom/pieces/packing.json`:

```json
{
  "title": "Packing list",
  "about": "What to bring, in a few lines.",
  "on": "custom-retreat",
  "schema": {"type": "string"}
}
```

**A task on it,** `custom/tasks/write-packing.json`. Its `scope` is the type:

```json
{
  "title": "Write the packing list",
  "about": "Write what each person should bring.",
  "scope": "custom-retreat",
  "needs": ["title", "date"],
  "gives": ["custom-packing"]
}
```

and a tool that does the task, made like any other ([Make your own](custom.md#a-tool)).

**A flow,** `flows/retreats.toml`, with `on`:

```toml
title = "Retreats"
on = "custom-retreat"
ask = ["date", "speaker"]

[steps.packing]
tool = "custom-packing-list"

[steps.approve]
pause = "Whoever runs the retreat reads the list, and says it can go out."
after = ["packing"]
```

## Working with one

```sh
uv run kit start retreats --title "Spring Retreat"
uv run kit next
uv run kit set custom-retreat/spring-retreat date 2027-05-01
uv run kit go
uv run kit pass custom-retreat/spring-retreat approve --by "the organiser"
uv run kit map custom-retreat/latest
```

A record that is not a sermon is called by its type and its id, with a stroke between them:
`service/2026-12-27-morning-worship`, `custom-retreat/latest`. Part of the id is enough when
nothing else shares it, and the type can be left out when no sermon's id matches.

A flow on a type of its own needs no starting step: `uv run kit start` takes the pieces a
person gives, by name, and begins the record.

## Bringing them in from an outside system

A type can have a tool that begins its records, as sermons have imports. Its task has the
scope `"start"`, and says which type it begins:

```json
{
  "title": "Fetch the retreat",
  "about": "Read a retreat from the church's calendar.",
  "on": "custom-retreat",
  "scope": "start",
  "gives": ["title", "date"]
}
```

The tool can be a program, or a job for the agent, or work through a provider. When it is
the agent's, `uv run kit start` writes the job in `work/_kit/<step>/job.md`; the agent
writes its answer beside it, and the same command, run again, takes it in.

**What comes from an outside system is a copy.** The kit keeps where it came from and when.
Then:

- it is changed there, and read again: `uv run kit set` refuses to change the copy;
- it is read again before work goes on with a copy from an earlier day;
- when something in it has changed, what was made from it is made again, and a pause is
  asked again, even if its flow had finished. A post is never made twice.

A tool for one type can read another's records by their day, as `details-from-service` does
to fill in a sermon from its service: `records.on_date("service", "2026-12-27")`.
