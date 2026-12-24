# Orders of service

> "We plan the service in ChurchTrac. Make the bulletin and the slides from it."

An order of service is what happens in one service, line by line: the songs, the
readings, the prayers, the sermon. The kit keeps it as data, and makes two things from
it: a **bulletin** to print and a **presentation** to show.

A service is a thing of its own, beside a sermon. A hymn sing has an order of service and
no sermon. A Sunday has both, and the date links them.

![The first page of a folded bulletin: the church's name, the service, its date, and the words of the first hymn](pictures/bulletin.png)

![Six slides: the service's name, a hymn's title, two of its verses, a psalm, and the sermon with its passage and preacher](pictures/presentation.png)

## What happens, and who does it

This is the example flow `service`.

| Step | What it does | Who |
| --- | --- | --- |
| `read` | Reads the service from the system the church plans it in. | The agent |
| `songs` | Finds each song in the church's library. | Code |
| `passages` | Adds the words of each Scripture passage, from a free translation. | Code |
| `bulletin` | Makes a PDF to print. | Code |
| `presentation` | Makes a PowerPoint file, which any slide program opens. | Code |
| `approve` | Someone looks at both and says yes. | A person |
| `sung` | The day after, writes down what was sung. | Code |

## Doing it

Copy the example into your own flows, once:

```sh
cp flows/examples/service.toml flows/service.toml
uv run kit flows write
```

Then, for each service:

```sh
uv run kit start service --date 2026-12-27    # writes the agent's job: read this service
uv run kit start service --date 2026-12-27    # the same again, once the answer is written: takes it in
uv run kit go                                 # does each step that is code
uv run kit next                               # what is waiting, and for whom
```

The first command says where the job is: `work/_kit/read/job.md`. The agent writes its
answer beside it, in `answer.json`. After that a service is named by its type and its id,
as in `uv run kit show service/2026-12-27-morning-worship`.

## What you need

- **The programs that make the files:** `uv sync --extra services`. Add any other extra
  this machine uses to the same command, or it is taken out: `uv sync --extra services
  --extra transcribe`.
- **Somewhere the service comes from.** Either a planning system the kit has a provider
  for ([ChurchTrac](providers/churchtrac.md)), or a person.

A church with no planning system uses the tool `service-from-a-person` for the first
step. Someone gives the agent the order in any form: typed in the chat, a document, a
photo of a page. The agent writes it down line by line and says what is missing. Leave
out the `songs` step then, let `passages` come after `read`, and give the words of the
songs with the order.

## Where the truth is

**The planning system holds the service. The kit holds a copy.** To change the service,
change it there and read it again; `uv run kit set` refuses to edit the copy. It is read
again, too, before work goes on with a copy from an earlier day. When something in it has
changed, the bulletin and the presentation are made again, and approval is asked for again.

An order that a person gave is the church's own word, and is changed here:
`uv run kit set SERVICE time "10:00"`, or hand the whole order in again.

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
| `label` | Required. The church's own words: "Scripture/Prayer". For a song, its title. |
| `kind` | What sort of line it is, only when that is clear: `section`, `song`, `scripture`, `prayer`, `reading`, `creed`, `confession`, `response`, `sermon`, `offering`, `communion`, `baptism`, `announcement`, `music` or `other`. A `section` is a heading over the lines after it. A line that may be a heading or an item of its own has no `kind`, and is printed as an item. |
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

A song's key and who leads each line are kept for those who serve. Keys are never printed
or shown. Leaders' names are printed only when the church turns that on (`leaders`, below).

## The words of passages

The tool `words-for-service` finds them in the Berean Standard Bible, or from the King
James or American Standard Version (its setting `version`). They are kept beside the
lines, as `passage_words`, and the songs' words as `song_words`, so the lines stay as they
were written. Words that a line has of its own are the ones used, so a psalm the church has divided between leader and people stays so. The
sermon's passage is left as a reference.

**The ESV's words are never used.** Its publisher does not allow them to be kept or worked
on by a program. A church that reads from the ESV can print references alone:
`readings = "reference"` in `config/make-bulletin.toml`.

## The bulletin

A PDF to print, put together from **blocks**, in the look of a **design**. The church lists
the blocks it wants, in order:

```toml
# config/make-bulletin.toml
layout = "folded"
design = "classic"
songs = "number"

[[blocks]]
block = "cover"
size = "page"

[[blocks]]
block = "text"
title = "Welcome"
file = "welcome.md"
page = "new"

[[blocks]]
block = "order"
page = "new"

[[blocks]]
block = "notes"
title = "Notes"

[[blocks]]
block = "text"
title = "Contact"
text = "**Grace Chapel**, 12 Example Street"
page = "back"
```

| Block | What it prints | Its own settings |
| --- | --- | --- |
| `cover` | The logo, the church, the service, its date and times, place, season and theme. | `size`: `head` of the first page, or a `page` of its own; `logo`; `picture`; `text` |
| `text` | The church's own words, as many of these as it wants. `**bold**`, `*italic*`, `- ` for a list and `# ` for a small heading. | `text`, or `file` in `resources/make-bulletin/`; `picture`, such as a code to scan |
| `order` | The order of service. | `songs`, `readings`; `before` and `after`, the headings over what is outside the service; `outside` |
| `serving` | Who serves that day. | |
| `notes` | Lines to write on, under the sermon's title. In a folded bulletin they fill a page that would be empty. | `sermon`, `lines` |

Any block takes a `title`, which is printed over it, and `page`: `new` begins a page, and
`back` is the last page of all. With no blocks listed, it is the head of a page and the order.

- **`design`:** `classic` has a book's letters, in black. `modern` is set from the left, with
  the church's own colour. They are in `tools/make-bulletin/designs/`.
- **`layout`:** `flat` is full pages. `folded` is a booklet: print it on both sides,
  flipped on the short edge, and fold it in half.
- **`songs`:** `title`; `number`, with the hymnal's number and the tune where they are known; or
  `words`. Printing the words of a song still in copyright needs a licence.
- **`readings`:** `words` or `reference`.
- **`leaders`:** the names of those who lead are left out unless this is `true`. The
  preacher's is always printed.
- **`posture`:** `words` ("stand"), a `star`, or `none`.

**A design of the church's own** is a file, `custom/designs/ours.toml`, chosen as
`design = "custom-ours"`. It says what is different from the one it is `like`:

```toml
title = "Ours"
like = "modern"

[colours]
accent = "#8a2f2f"

[looks]
section = { font = "bold", size = 1.3, before = 2 }
```

**A block of the church's own** is a file, `custom/blocks/news.py`, listed as `custom-news`. It
says what is printed, and the design says how it looks:

```python
TITLE = "News"
ABOUT = "What is coming up."
SETTINGS = {"many": {"default": 3, "about": "How many events."}}

def draw(page, service, settings, job):
    page.heading(settings["title"])
    page.item("Work day", "Saturday, 9:00 am")
```

`page` has `heading`, `section`, `item`, `spoken`, `sung`, `paragraph`, `line`, `picture`, `small`
and `lines_to_write_on` (`tools/make-bulletin/page.py`). The size of the type is chosen to use
the least paper.

## The presentation

A PowerPoint file in the church's colours. Each verse of a song has its slides, in the
order it is sung; so has each passage and each response. A line with no words has one
slide with its name. The song's first slide carries its writers, its copyright and, when
`ccli_licence` is set in `config/make-presentation.toml`, the church's licence number.

Readings and prayers are as large as the songs, at most seven rows to a slide: a long one
takes more slides, not smaller type, and a new slide begins at a verse or a sentence where
it can. A song whose lines would then not fit whole is made a little smaller, or its long
lines are broken in two. The font is Arial unless `font` names another, which must be on
the computer that shows the slides.

`uv run kit tool make-bulletin` and `uv run kit tool make-presentation` list every setting.

## What the kit says before you say yes

With the approval, `uv run kit next` names what a person should know: each song with no
words, each song shown with no copyright line, a licence number that is not set, and a
Sermon line with no preacher, title or passage. For the songs it says what the church can
do. None of this stops the work. The agent passes it on with the question.

## The sermon's details from the service

When the Sermon line has the preacher, the title and the passage, nobody needs to be asked
for them: the tool `details-from-service` puts them on the sermon of that date. In
ChurchTrac they go in the line's **Led by** and **memo**. A detail a person gave the sermon
is never replaced. When the service's Sermon line changes, the sermon takes the new details
by itself, and what was made from the old ones is made and approved again. A sermon that
has finished its flow, or is posted anywhere, is left as it is, and `uv run kit show` says
so. When the services of a day have different sermons, the kit names the services and asks
which one this is. Those three details are all that leaves this machine: the sermon's
record never names the service or anyone else in it. Add it to the sermon's own flow, before the steps that need the details:

```toml
[steps.details]
tool = "details-from-service"
```

Until the service is here, the step waits. A service still to come that has a sermon in it,
when no sermon is begun for its date, is mentioned by `uv run kit next`.

If two services that day have different sermons, the kit asks which. A church whose
sermons are always from the same service names it once:

```toml
# config/details-from-service.toml
service = "Morning worship"
```

## What to ask your agent to do

> Set up orders of service for our church, as the kit's guide says
> (https://solafide.dev/church-kit/orders-of-service/). Ask me where we plan our services,
> make the bulletin and the presentation for this Sunday, and show me both before you turn
> anything on.

## Traps

- **A bulletin printed too early.** Read the service again just before printing.
- **A song with no words in the library** has a slide with its title, its writers and its
  copyright, and nothing more.
- **A song whose copyright nobody wrote down.** Its slides cannot say whose it is.
- **Two parts of a song with one heading.** Each part needs its own, or the order it is
  sung in cannot be told.
