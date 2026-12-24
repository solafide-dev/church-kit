# Orders of service

> "We plan the service in ChurchTrac. Make the bulletin and the slides from it."

An order of service is what happens in one service, line by line: the songs, the
readings, the prayers, the sermon. The kit keeps it as data, and makes two things from
it: a **bulletin** to print and a **presentation** to show.

A service is a thing of its own, beside a sermon. A hymn sing has an order of service and
no sermon. A Sunday has both, and the date links them.

## What happens, and who does it

This is the example flow `service`.

| Step | What it does | Who |
| --- | --- | --- |
| `read` | Reads the service from the system the church plans it in. | The agent |
| `songs` | Adds the words of each song from the church's own song library. | The agent |
| `passages` | Adds the words of each Scripture passage, from a free translation. | Code |
| `bulletin` | Makes a PDF to print. | Code |
| `presentation` | Makes a PowerPoint file, which any slide program opens. | Code |
| `approve` | Someone looks at both and says yes. | A person |

## What you need

- **The programs that make the files:** `uv sync --extra services`. Add any other extra
  this machine uses to the same command, or it is taken out: `uv sync --extra services
  --extra transcribe`.
- **Somewhere the service comes from.** Either a planning system the kit has a provider
  for ([ChurchTrac](providers/churchtrac.md)), or a person.

A church with no planning system uses the tool `service-from-a-person` for the first
step. Someone gives the agent the order in any form: typed in the chat, a document, a
photo of a page. The agent writes it down line by line and says what is missing. Leave
out the `songs` step then, and give the words of the songs with the order.

## Where the truth is

**The planning system holds the service. The kit holds a copy.** To change the service,
change it there and read it again; never edit the copy. When something in it has changed,
the bulletin and the presentation are made again, and approval is asked for again.

**The copy stays on this machine.** An order of service names volunteers and holds the
words of songs, and a church's repository is public. The kit never sends a service, a
bulletin or a presentation to the repository.

## What a service holds

Only its date, its name, and a label for each line are required. Anything else is left out
when it is not known. The kit never guesses: it says what is missing.

| The service | |
| --- | --- |
| `date`, `name` | Required. Two services on one day are told apart by name. |
| `time`, `place` | When it begins ("10:30") and where. |
| `season`, `theme` | The season or day of the church year, and what the service is about. |
| `notes` | For those who prepare it. Never printed or shown. |
| `lines` | The order itself. |

| Each line | |
| --- | --- |
| `label` | Required. The church's own words: "Scripture/Prayer". |
| `kind` | What sort of line it is, only when that is clear: `section`, `song`, `scripture`, `prayer`, `reading`, `creed`, `confession`, `response`, `sermon`, `offering`, `communion`, `baptism`, `announcement`, `music` or `other`. A `section` is a heading over the lines after it. |
| `title`, `passage` | The song's or the sermon's title; a reference such as "Psalm 100". |
| `led_by` | Who leads, as the church writes it. On the sermon's line, the preacher. |
| `minutes`, `posture` | How long it is planned to take; `stand`, `sit` or `kneel`. |
| `words` | What is said, in parts. Each part has its `text`, `who` says it (`leader`, `all` or any name) and, for Scripture, its `verse`. |
| `version` | The translation the passage's words are from. |
| `song` | `key`, `tempo`, `verses` (each with a `name` and its `text`), the `order` they are sung in, `composers`, `copyright` and `ccli`, the song's own number. |
| `notes` | For those who lead and serve. Never printed or shown. |

A reading with a response:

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

## The words of passages

The tool `words-for-service` adds them from the Berean Standard Bible, or from the King
James or American Standard Version (its setting `version`). It never writes over words
that are there, so a psalm the church has divided between leader and people stays so. The
sermon's passage is left as a reference.

**The ESV's words are never used.** Its publisher does not allow them to be kept or worked
on by a program. A church that reads from the ESV can print references alone:
`passages = false` in `config/make-bulletin.toml`.

## The bulletin

A PDF in black on white. What everyone says is in bold, with who says it at the left.

```toml
# config/make-bulletin.toml
layout = "folded"
lyrics = true
ccli_licence = "1234567"
```

- **`layout`:** `flat` is full pages. `folded` is a booklet: print it on both sides,
  flipped on the short edge, and fold it in half.
- **`lyrics`:** songs are printed by title unless this is `true`. Printing the words of a
  song still in copyright needs a licence.
- **`leaders`:** the names of those who lead are left out unless this is `true`. The
  preacher's is always printed.
- **`font`, `font_bold`:** the built-in font has the letters of western European languages.
  For any other, put a font in `resources/make-bulletin/` and name it here.

The size of the type is chosen to use the least paper.

## The presentation

A PowerPoint file in the church's colours. Each verse of a song has its slides, in the
order it is sung; so has each passage and each response. A line with no words has one
slide with its name. The song's first slide carries its writers, its copyright and, when
`ccli_licence` is set in `config/make-presentation.toml`, the church's licence number.

Words are never smaller than can be read from the back of a room: a long passage takes
more slides, not smaller type. The font is Arial unless `font` names another, which must be
on the computer that shows the slides.

`uv run kit tool make-bulletin` and `uv run kit tool make-presentation` list every setting.

## The sermon's details from the service

When the Sermon line has the preacher, the title and the passage, nobody needs to be asked
for them: the tool `details-from-service` puts them on the sermon of that date. In
ChurchTrac they go in the line's **Led by** and **memo**. A detail a person gave the sermon
is never replaced.

If two services that day have a sermon, the kit asks which.

## What to ask your agent to do

> Set up orders of service for our church, as the kit's guide says
> (https://solafide.dev/church-kit/orders-of-service/). Ask me where we plan our services,
> make the bulletin and the presentation for this Sunday, and show me both before you turn
> anything on.

## Traps

- **A bulletin printed too early.** Read the service again just before printing.
- **A song with no words in the library** has a title slide and nothing more. The kit
  names each one.
- **Two parts of a song with one heading.** Each part needs its own, or the order it is
  sung in cannot be told.
