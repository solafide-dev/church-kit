# Orders of service

> "Here's what we're doing on Sunday. Can you take it from there?"

Give your agent the order of service once. ChurchKit fills in the lyrics and the Scripture readings, then makes the
[bulletin](bulletin.md) and the slides. Afterward, it remembers what you sang and who led.

![Six slides: the service's name, a call to worship with what everyone says, a hymn's title with who wrote it, its first verse, a psalm, and the sermon with its passage and preacher](pictures/presentation.png)

## What to say to your agent

> Make the bulletin and the slides for this Sunday. Here's the order of service. Show me both before anything gets printed.

You can send a photo of a page, paste it into the chat, or tell the agent where you plan your services. The first time, it will ask where your
songs are, what paper you print on, and what program shows your slides.

After that, you can tell it things like:

> Change the second hymn to Be Thou My Vision.

> Next Sunday is the same order as this week. Here are the songs and the reading.

> Save this as our Christmas Eve service.

> Who's down for nursery this Sunday?

**You approve both.** Your agent tells you if something is missing: a song with no lyrics, one with no copyright line, a sermon
with no preacher. If anything changes after you approve them, it makes new ones and asks you again.

---

The rest of this page is for your agent, or for you at a command line.

## Where the order comes from

| Where it is planned | The tool for the first step |
| --- | --- |
| In a planning system the kit has a provider for ([ChurchTrac](providers/churchtrac.md)) | `service-from-planner` |
| On paper, in a document, in somebody's head | `service-from-a-person`: give your agent the page, a photo of it, or the words. It writes it down line by line and says what is missing. |
| Here, from the same order every week | `service-from-saved-order` ([below](#the-same-order-every-week)) |
| In another system | One of your own ([Build your own](custom.md#a-tool-that-begins-records)) |

## Set it up

```sh
cp flows/examples/service.toml flows/service.toml
uv sync --extra services
uv run kit flows write
uv run kit flows
```

`uv sync` takes out what is not named, so name every extra this machine uses:
`uv sync --extra services --extra transcribe`.

If the order does not come from a planning system, change `tool` in the step `read`. If the church keeps no
songs here, take the step `songs` out, and write `after = ["read"]` on `passages`: a song then has the words its line brings, or its title and its number in the hymnal.

**For a church with no screen, and hymn books in the pews,** the whole flow is this:

```toml
# flows/bulletin.toml
title = "The bulletin"
on = "service"

[steps.read]
tool = "service-from-a-person"

[steps.passages]
tool = "words-for-service"
after = ["read"]

[steps.bulletin]
tool = "make-bulletin"
after = ["passages"]

[steps.approve]
pause = "Someone from the church looks at the bulletin, and says it can be printed."
after = ["bulletin"]
```

The steps of the example:

| Step | What it does | Who |
| --- | --- | --- |
| `read` | Brings in the order. | The agent, or code |
| `songs` | Finds each song in the church's library ([Songs](songs.md)). | Code |
| `passages` | Puts in the words of each passage, from a free translation. | Code |
| `bulletin` | Makes a PDF to print. | Code |
| `presentation` | Makes the slides: pictures, a PDF and a PowerPoint file ([below](#the-slides)). | Code |
| `approve` | Someone looks at both and says yes. | A person |
| `sung` | The day after, writes down what was sung. | Code |

## Each service

```sh
uv run kit start service --date 2026-12-27
```

Where the order is the agent's to read, this writes its job in `work/_kit/read/job.md`. The agent writes
its answer beside it, in `answer.json`, and the same command again takes it in. Then:

```sh
uv run kit go
uv run kit next
```

`next` puts the question for the pause, with what a person should know: a song with no words, one with
no copyright line, a sermon with no preacher. When they have looked at both files and said yes:

```sh
uv run kit pass service/2026-12-27-morning-worship approve --by "the pastor"
```

The files are in `work/service/2026-12-27-morning-worship/`. To put one where it is needed, in the
folder the office prints from or the church's Drive, add a step:

```toml
[steps.office]
tool = "send"
what = "bulletin"
to = "folder"
after = ["approve"]
```

or do it by hand: `uv run kit send bulletin service/2026-12-27-morning-worship --to folder`.

## When the order changes

**It changed where it was planned.** Read it again with the same `uv run kit start service --date ...`.
What is new there is taken, the bulletin and the slides are made again, and the yes is asked for again.
Read it once more just before you print.

**You want it different here.**

```sh
uv run kit set service/2026-12-27 time "10:00"
```

What you give stands, also when the service is read again. If it is then changed there as well, you are
told both, and what is here is kept. To take what is there: `uv run kit unset service/2026-12-27 time`,
and read it again. The lines are one piece: a change to one of them makes the whole order yours. So for
more than a small thing, change it where it is planned.

## The same order every week

Keep one service's order, and begin others from it:

```sh
uv run kit save-order service/2026-12-27 "Sunday morning" --bare
```

It keeps the lines, who leads them and the time, and leaves out what is of the day: the sermon's title and
notes, and with `--bare` the songs and the readings too. Then, in a flow whose first step is
`service-from-saved-order`:

```toml
# flows/service.toml
[steps.read]
tool = "service-from-saved-order"
```

```sh
uv run kit start service --date 2027-01-03 --name "Morning worship" --order "Sunday morning"
uv run kit show service/2027-01-03
```

Put in the day's songs and passages: `uv run kit set service/2027-01-03 lines '[...]'`, with the lines from
`show`. An agent does this from a message such as "Sunday we sing 100 and 521, and read Psalm 46".

## The words of passages

`words-for-service` puts in the Berean Standard Bible, or with `version = "kjv"` or `"asv"` in
`config/words-for-service.toml` the King James or the American Standard Version. Words that a line has of
its own are the ones used, so a psalm you have divided between leader and people stays so. The sermon's
passage is left as a reference.

A passage may have parts: `Psalm 25:4-5, 6-7`, `Isaiah 54:7-8, 10`, `Romans 8:1; 5:8`. One that cannot be read
is refused, with the reason and how to write it. A verse the translation does not have, and one with "or"
in it, is told to you.

**The words of the ESV are never used.** Its publisher does not allow a program to work on them. A church
that reads from it prints the references alone: `readings = "reference"` in `config/make-bulletin.toml`.

## The slides

The slides are drawn in the church's own design ([Your church's look](design-language.md#slides)), or in the kit's plain
one in the church's colors until it has one: each verse in the order it is sung, each passage, and each response with
what everyone says standing out. A line with no words has one slide with its name. The first slide of a song has its
writers, its copyright and, when `ccli_licence` is set in `config/make-presentation.toml`, the church's license number.
A long text takes more slides, not smaller type, and a line of a song is never cut in two.

Each slide is a picture, 1920 by 1080 or larger, and they come in every form a church's program takes: a folder of
pictures (`pictures/`, and `pictures.zip`), a PDF, and a PowerPoint file that holds the pictures, with each slide's
words in its notes. `hand_on` in `config/make-presentation.toml` says which is handed on. Because they are pictures,
the font does not have to be on the computer that shows them, and a word is not mended on the screen: it is mended in
the service or the song (`uv run kit set`), and the slides are made again in seconds.

`uv run kit tool make-presentation` lists every setting. A church that shows its songs with OpenLP can
send the songs there instead ([Songs](songs.md#to-and-from-openlp)).

## The sermon's details from the service

When the Sermon line has the preacher, the title and the passage, nobody needs to be asked for them. Add
this to the sermon's own flow, before the steps that need them:

```toml
[steps.details]
tool = "details-from-service"
```

It waits until the service is here, and takes the three from the service of the sermon's day. What a
person gave the sermon stays. When the line changes, the sermon takes the new details, and what was made
from the old ones is made and approved again; one that is finished or posted is left, and
`uv run kit show` says so.

If two services of a day have different sermons, the kit asks which. A church whose sermon is always from
the same one says so once:

```toml
# config/details-from-service.toml
service = "Morning worship"
```

`uv run kit next` also says when a service has a sermon in it and none is begun for that day.

## What a service holds

`uv run kit show service/2026-12-27` prints it. Only the date, the name and a label for each line are
required. What is not known is left out, never guessed.

| The service | |
| --- | --- |
| `date`, `name` | Two services of one day are told apart by name. |
| `time`, `also_at`, `place` | When it begins ("10:30"), other times the same order is used that day, and where. |
| `season`, `theme` | The day of the church year, and what the service is about. |
| `serving` | Who serves, by what they do. |
| `notes` | For those who prepare it. Never printed or shown. |
| `lines` | The order itself. |

| Each line | |
| --- | --- |
| `label` | The church's own words: "Scripture/Prayer". For a song, its title. |
| `kind` | What it is, when that is clear: `section` (a heading over the lines after it), `song`, `scripture`, `prayer`, `reading`, `creed`, `confession`, `response`, `sermon`, `offering`, `communion`, `baptism`, `announcement`, `music` or `other`. |
| `title`, `passage` | The song's or the sermon's title; a reference such as "Psalm 100". |
| `led_by` | Who leads, as the church writes it. On the sermon's line, the preacher. |
| `posture`, `direction` | `stand`, `sit` or `kneel`; and words such as "All bow". |
| `when` | `before` or `after`, for what comes before the service begins or after it ends. |
| `minutes` | How long it is planned to take. |
| `words` | What is said, in parts: the `text`, `who` says it (`leader`, `all`, or any name), and for Scripture its `verse`. |
| `song` | The song's key and what else its line says of how it is sung. Its words are in the library. |
| `version` | The translation the passage's words are from. |
| `notes` | For those who lead and serve. Never printed or shown. |

A response:

```json
{
 "label": "Call to worship",
 "kind": "response",
 "posture": "stand",
 "words": [
  {"who": "leader", "text": "Our help is in the name of the LORD,"},
  {"who": "all", "text": "who made heaven and earth."}
 ]
}
```

Services are saved with the church's other work, in its private repository. A church that would sooner
keep them on one machine sets that in `config/data.toml`
([Settings](settings.md#where-each-kind-of-thing-is-kept)).

## Traps

- **A bulletin printed too early.** Read the service again just before printing.
- **A song with no words in the library** has a slide with its title and its writers, and nothing more.
- **A song whose copyright nobody wrote down.** Its slides cannot say whose it is.
- **Printing the words of a song still in copyright** needs a license. The title with its number in the
  hymnal does not.
