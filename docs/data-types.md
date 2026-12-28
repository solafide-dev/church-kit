# Keeping track of anything else

> "We have a retreat every spring. Can it keep up with that too?"

Yes. The kit starts out knowing about sermons, orders of service, songs, clips and people. You can teach it
about anything else your church does over and over: a retreat, a wedding, an event, a membership class, the yearly
work on the building. It then keeps a record of each one, takes it through your steps, asks people for what's missing, and tells you
what's left to do.

## What to say to your agent

> We have a retreat every spring. Help me keep track of it: the speaker, the location, the packing list, and
> what's still up in the air.

> Here's what we do for every wedding: ... Turn it into steps, and tell me each week what's left for the next one.

> Keep track of our events. Put the next three weeks in the bulletin.

Your agent will want to know:

- **What makes one different from the next?** For a wedding, it's the names and the date.
- **What do you want to keep about each one?** Start with a few things. You can add more later.
- **What happens each time, and who does it?** Some of it the agent can do. Some of it a person does, and the agent just asks
  whether it's done.
- **Who should see something before other people do?**
- **Is any of it private?** Names of visitors, for example, can stay on one computer and out of everything
  the kit saves online.

Once it's set up, ask "What's left for the retreat?" any time you like. The agent can also send you
[a picture of where things stand](flows.md#the-flows-page-and-its-picture).

**Is it only a reminder,** with nothing to keep track of? That's simpler:
[work for the church as a whole](flows.md#a-flow-that-runs-for-the-church-as-a-whole).

---

The rest of this page is for your agent, or for you at a keyboard.

## What a type is

Everything the kit keeps is a **record**, one small file for each thing. Each kind of record is a **type**, and they all
work the same way: flows, pauses, what to ask people for, the history, the picture for a phone.

| Type | What it is | How one is told from another |
| --- | --- | --- |
| `sermon` | A sermon ([the data format](data-format.md)). | Its date and title. |
| `service` | An order of service ([Orders of service](orders-of-service.md)). | Its date and name. |
| `song` | A song the church sings ([Songs](songs.md)). | Where it was read from, and its title. |
| `clip` | One short piece of a sermon, to be put out by itself ([Clips](clips.md)). | Its sermon and its title; and two that are the same piece are one. |
| `saved-order` | An order that services begin from ([Orders of service](orders-of-service.md#the-same-order-every-week)). | Its name. |
| `person` | Somebody of the church: their titles, and how they are reached ([People](people.md)). | Their name. |
| `custom-...` | One of the church's own. | What you say. |

## Naming one

A sermon is called by its id, or any part of it that no other shares. Everything else is called by its
type and its id with a stroke between them:

```sh
uv run kit show service/2026-12-27-morning-worship
uv run kit show song/holy-holy-holy
uv run kit show custom-retreat/latest
```

## Making one of your own

Say your church has a retreat each year, and somebody writes a packing list for each one. Here is the whole thing, from start to finish.

**1. The type,** `custom/types/retreat.json`:

```json
{
  "title": "Retreat",
  "about": "A weekend away for part of the church.",
  "told_by": ["title"],
  "pieces": ["title", "date", "speaker", "custom-packing"]
}
```

| Key | What it holds |
| --- | --- |
| `title`, `about` | What it is, in words. |
| `told_by` | The pieces that tell one from another. All must be given when one is begun, and the same ones again mean the same record. |
| `pieces` | Everything kept about each one: the kit's pieces by their own names (`uv run kit pieces`), the church's with `custom-` in front. |
| `kept` | Where its records are kept. Left out, they are saved in the repository, in `data/custom-retreat/`. `"machine"` keeps them in `work/`, on this machine alone. |

It is `custom-retreat` from then on. A recording, a transcript and what is worked out from them go with
a sermon: for a talk at the retreat, begin a sermon as well.

**2. A piece of its own,** where the kit has none that fits, `custom/pieces/packing.json`:

```json
{
  "title": "Packing list",
  "about": "What to bring, in a few lines.",
  "on": "custom-retreat",
  "schema": {"type": "string"}
}
```

**3. A task on it,** `custom/tasks/write-packing.json`. Its `scope` is the type:

```json
{
  "title": "Write the packing list",
  "about": "Write what each person should bring.",
  "scope": "custom-retreat",
  "needs": ["title", "date"],
  "gives": ["custom-packing"]
}
```

**4. A tool that does it.** This one is a job for the agent: `custom/tools/packing-list/tool.toml`

```toml
task = "custom-write-packing"
kind = "agent"
title = "Write the packing list"
about = "The agent writes what to bring, from where and when the retreat is."
```

and `custom/tools/packing-list/prompt.md`:

```markdown
Write a packing list for this retreat of $church: at most ten short lines, for the time of year it is
held. Name nothing that has to be bought.
```

**5. A flow,** `flows/retreats.toml`, with `on`:

```toml
title = "Retreats"
on = "custom-retreat"
ask = ["date", "speaker"]

[steps.packing]
tool = "custom-packing-list"

[steps.approve]
pause = "Whoever runs the retreat reads the list, and says it can go out."
after = ["packing"]

[steps.keep]
tool = "save"
after = ["approve"]
```

**6. Use it:**

```sh
uv run kit check
uv run kit start retreats --title "Spring Retreat"
uv run kit next
uv run kit set custom-retreat/spring-retreat date 2027-05-01
uv run kit do custom-retreat/spring-retreat packing
uv run kit pass custom-retreat/spring-retreat approve --by "the organiser"
```

`kit start` takes the pieces a person gives, by name. You don't need a step that begins the record. The first step does have to
be a tool, though: a flow on a type of your own can't open with a pause, since a pause holds back what comes after something. What a bulletin or the website shows of such records is a setting of theirs
([Make a bulletin](bulletin.md)).

## Another example: events in the bulletin

A record doesn't need much of a flow to be useful. Say `custom/types/event.json` keeps a title, a date, a time and
two pieces of the church's own, where it is and what to know about it:

```json
{
  "title": "Event",
  "about": "Something coming up at the church.",
  "told_by": ["title", "date"],
  "pieces": ["title", "date", "time", "custom-where", "custom-news"]
}
```

These lines in `config/make-bulletin.toml` then print the next three weeks, and drop each event once it's over:

```toml
[[blocks]]
title = "Coming up"
type = "custom-event"
label = "{title}"
detail = "{date}, {time}, {custom-where}"
words = "{custom-news}"
days = 21
many = 5
```

[Make a bulletin](bulletin.md#3-blocks) has the rest. The [sermon website](../tools/make-website/README.md) shows sermons, not
events. For your church's main website, the agent needs a way in to it: [a provider of your own](custom.md#a-provider).

## Reading them from another system

A type can have a tool that begins its records, as sermons have imports. Its task has the scope
`"start"`, and says which type it begins:

```json
{
  "title": "Fetch the retreat",
  "about": "Read a retreat from the church's calendar.",
  "on": "custom-retreat",
  "scope": "start",
  "gives": ["title", "date"]
}
```

The tool can be a program, a job for the agent, or work through a provider
([Build your own](custom.md#a-tool-that-begins-records)). Read again, it finds the same record, takes
what changed there, and what was made from it is made again. What a person changed here stays, and
you are told where the two differ.

A tool for one type can look at another's by its day, as `details-from-service` does:
`records.on_date("service", "2026-12-27")`.
