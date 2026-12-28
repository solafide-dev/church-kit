# Keeping track of anything else

> "We have a retreat every spring. Can it keep up with that too?"

Yes. ChurchKit can keep track of anything your church does more than once, like retreats, weddings, events, membership classes and building
maintenance. It remembers the details, follows your checklist, asks people for what's missing, and tells you what's left to do.

## What to say to your agent

> We have a retreat every spring. Help me keep track of it: the speaker, the location, the packing list, and
> what's still up in the air.

> Here's what we do for every wedding: ... Turn it into steps, and tell me each week what's left for the next one.

> Keep track of our events. Put the next three weeks in the bulletin.

Your agent will want to know:

- **What makes one different from the next?** For a wedding, it's the names and the date.
- **What do you want to keep about each one?** Start with a few things. You can add more later.
- **What happens each time, and who does it?** Your agent can do some of the steps. For the rest, it asks someone whether they're
  done.
- **Who should see something before other people do?**
- **Is any of it private?** You can keep visitors' names on one computer, for example, instead of saving them online.

Once it's set up, ask "What's left for the retreat?" any time you like. The agent can also send you
[a picture of where things stand](flows.md#the-flows-page-and-its-picture).

**Do you just need a reminder?** That's simpler. See
[jobs for the whole church](flows.md#a-flow-that-runs-for-the-church-as-a-whole).

---

The rest of this page is for your agent, or for you at a command line.

## What a type is

Everything ChurchKit keeps track of is a **record**, one small file for each thing. Each kind of record is a **type**, and they all
work the same way. They can have flows, pauses, details to ask for, a history, and a picture of where things stand.

| Type | What it is | What makes each one different |
| --- | --- | --- |
| `sermon` | A sermon ([the data format](data-format.md)). | Its date and title. |
| `service` | An order of service ([Orders of service](orders-of-service.md)). | Its date and name. |
| `song` | A song the church sings ([Songs](songs.md)). | Where it was read from, and its title. |
| `clip` | One short piece of a sermon, to be put out by itself ([Clips](clips.md)). | Its sermon and its title. Two clips of the same part count as one. |
| `saved-order` | An order that services begin from ([Orders of service](orders-of-service.md#the-same-order-every-week)). | Its name. |
| `person` | Someone in the church: their titles, and how to reach them ([People](people.md)). | Their name. |
| `custom-...` | One of the church's own. | What you say. |

## Naming one

For a sermon, use its id, or any part of it that no other sermon has. For everything else, write its
type, a slash, and its id:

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
| `told_by` | The details that make each one different. You have to give all of them when you start one. If you use the same ones again, you get the same record. |
| `pieces` | Everything you keep about each one. Use ChurchKit's own pieces by name (`uv run kit pieces`), and put `custom-` in front of yours. |
| `kept` | Where to keep the records. Normally, they're saved with your other files, in `data/custom-retreat/`. `"machine"` keeps them only on this computer, in `work/`. |

From now on, its name is `custom-retreat`. Recordings and transcripts only go with
sermons, so if you record a talk at the retreat, start a sermon for it too.

**2. A piece of its own,** if ChurchKit doesn't have one that fits, `custom/pieces/packing.json`:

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
pause = "Can this packing list go out? If something isn't right, what should be different?"
after = ["packing"]
note = "For the agent: ask whoever runs the retreat."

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
uv run kit pass custom-retreat/spring-retreat approve --by "the organizer"
```

`kit start` takes the pieces a person gives, by name. You don't need a step that begins the record. The first step does have to
be a tool, though: a flow on a type of your own can't open with a pause, since a pause holds back what comes after something. To show these records in the bulletin, use its settings ([Make a bulletin](bulletin.md#3-blocks)).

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

You can build a tool that starts records from another system, the way ChurchKit imports sermons. Its task has the scope
`"start"`, and says which type it starts:

```json
{
  "title": "Fetch the retreat",
  "about": "Read a retreat from the church's calendar.",
  "on": "custom-retreat",
  "scope": "start",
  "gives": ["title", "date"]
}
```

The tool can be a program, a job for your agent, or a connection through a provider
([Build your own](custom.md#a-tool-that-begins-records)). When you run it again, it recognizes the same record, takes
the changes, and redoes whatever used the old details. If you've changed something in ChurchKit, your version stays, and
you're told where the two differ.

A tool for one type can look up another type by date, the way `details-from-service` does:
`records.on_date("service", "2026-12-27")`.
