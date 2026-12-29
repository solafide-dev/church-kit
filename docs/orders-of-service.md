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

| Where you plan it | The tool for the first step |
| --- | --- |
| In planning software that ChurchKit can read ([ChurchTrac](providers/churchtrac.md)) | `service-from-planner` |
| On paper, in a document, in somebody's head | `service-from-a-person`: give your agent the page, a photo of it, or the text. It enters each line and tells you what's missing. |
| In ChurchKit, with the same order every week | `service-from-saved-order` ([below](#the-same-order-every-week)) |
| In other software | One you build ([Build your own](custom.md#a-tool-that-begins-records)) |

## Set it up

```sh
cp flows/examples/service.toml flows/service.toml
churchkit fetch services
churchkit flows write
churchkit flows
```

If the order does not come from a planning system, change `tool` in the step `read`. If the church keeps no
songs here, take the step `songs` out, and write `after = ["read"]` on `passages`: each song then shows the lyrics from the order of service, if there are any, or just its title and hymnal number.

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
pause = "Can this bulletin be printed? If something isn't right, what should be different?"
after = ["bulletin"]
note = "For the agent: send the bulletin itself, as a PDF."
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
churchkit start service --date 2026-12-27
```

If the agent has to read the order, this writes the job in `work/_kit/read/job.md`. The agent saves
its answer next to it, in `answer.json`, and runs the same command again. Then:

```sh
churchkit go
churchkit next
```

`next` asks for approval, and lists anything the person should know: a song with no lyrics, one with
no copyright line, a sermon with no preacher. After they've looked at both files and said yes:

```sh
churchkit pass service/2026-12-27-morning-worship approve --by "the pastor"
```

The files are in `work/service/2026-12-27-morning-worship/`. To send one somewhere, like the
folder the office prints from or your church's Google Drive, add a step:

```toml
[steps.office]
tool = "send"
what = "bulletin"
to = "folder"
after = ["approve"]
```

or do it by hand: `churchkit send bulletin service/2026-12-27-morning-worship --to folder`. It arrives as
`2026-12-27-morning-worship-bulletin.pdf`, so last week's stays where it is.

## When the order changes

**If you changed it in your planning software,** bring it in again with the same `churchkit start service --date ...`.
ChurchKit takes the changes, makes the bulletin and slides again, and asks for approval again.
Do this one more time right before you print.

**To change it in ChurchKit instead:**

```sh
churchkit set service/2026-12-27 time "10:00"
```

Your change stays, even if you bring the service in again. If it's also been changed in your planning software, ChurchKit keeps yours and
shows you both. To use the other one, ask whoever changed it first. After their yes, run `churchkit unset service/2026-12-27 time --replace`
and bring the service in again. The lines count as one item, so if you change one line here, ChurchKit keeps your whole order. For anything
bigger than a small fix, change it in your planning software.

## The same order every week

Save the order from one service, and start others from it:

```sh
churchkit save-order service/2026-12-27 "Sunday morning" --bare
```

This saves the lines, who leads them and the time. It leaves out the sermon's title and
notes. With `--bare`, it leaves out the songs and readings too. If there's already a different order with that name, ChurchKit doesn't save this one: give it
another name, or ask first, and add `--replace` if somebody says it should take the old one's place. A copy of the old one is kept in `work/dropped/`. Then use a flow that starts with
`service-from-saved-order`:

```toml
# flows/service.toml
[steps.read]
tool = "service-from-saved-order"
```

```sh
churchkit start service --date 2027-01-03 --name "Morning worship" --order "Sunday morning"
churchkit show service/2027-01-03
```

Add that day's songs and readings: `churchkit set service/2027-01-03 lines '[...]'`, using the lines from
`show`. Your agent can do this from a message like "On Sunday we're singing 100 and 521, and reading Psalm 46."

## The words of passages

`words-for-service` fills in the text from the Berean Standard Bible. For the King James or the American Standard Version, set `version = "kjv"` or `"asv"` in
`config/words-for-service.toml`. If a line already has its own text, like a psalm you've split between the leader and the people, ChurchKit keeps it. For the sermon's
passage, it only shows the reference.

A reading can have several parts: `Psalm 25:4-5, 6-7`, `Isaiah 54:7-8, 10`, `Romans 8:1; 5:8`. If ChurchKit can't understand a reference, it
tells you why and how to write it. It also tells you if the translation doesn't have a verse, or if a reference has "or"
in it.

**ChurchKit never uses the text of the ESV.** The publisher doesn't allow programs to process it. If your church
reads from the ESV, print just the references: `readings = "reference"` in `config/make-bulletin.toml`.

## The slides

The slides use your church's design ([Your church's look](design-language.md#slides)). Until you have one, they use a plain
design in your colors. They show each verse in the order you sing it, each reading, and each response, with the
people's part easy to see. A line with no text gets one slide with its name. The first slide of a song shows the
authors and the copyright. It also shows your license number, if you set `ccli_licence` in `config/make-presentation.toml`.
Long texts use more slides instead of smaller type, and a line of a song is never split.

Each slide is a picture, 1920 by 1080 or larger. You get them as a folder of
pictures (`pictures/` and `pictures.zip`), as a PDF, and as a PowerPoint file with each slide's
text in the notes. `hand_on` in `config/make-presentation.toml` decides which one later steps send. Because they're pictures,
you don't need the font on the computer that shows them. It also means you can't fix a typo on the slide itself. Fix it in
the service or the song (`churchkit set`), and ChurchKit makes the slides again in seconds.

`churchkit tool make-presentation` lists every setting. If you show your songs with OpenLP, you can
send them there instead ([Songs](songs.md#to-and-from-openlp)).

## The sermon's details from the service

If your order of service lists the preacher, the title and the passage, you don't have to ask anyone for them. Add
this to your sermon flow, before the steps that need them:

```toml
[steps.details]
tool = "details-from-service"
```

This step waits until that day's service is in ChurchKit, and then copies the details from it. It doesn't replace anything a
person entered. If the line changes later, the sermon gets the new details, and ChurchKit redoes the artwork and asks for approval
again. If the sermon is already finished or posted, it stays the same, and
`churchkit show` tells you.

If two services on the same day have different sermons, ChurchKit asks which one to use. If it's always
the same service, set it once:

```toml
# config/details-from-service.toml
service = "Morning worship"
```

`churchkit next` also reminds you if a service has a sermon and you haven't started one for that day.

## What a service holds

`churchkit show service/2026-12-27` prints it. Only the date, the name and a label for each line are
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

Services are saved with your church's other private files. If you'd rather
keep them on one computer, set that in `config/data.toml`
([Settings](settings.md#where-each-kind-of-thing-is-kept)).

## Traps

- **Printing too early.** Bring the service in one more time right before you print.
- **Missing lyrics.** If a song has no lyrics in the library, its slide only shows the title and the authors.
- **Missing copyright.** If nobody entered it, the slides can't show it.
- **Printing lyrics under copyright.** You need a license for that. You don't need one to print the title and the
  hymnal number.
