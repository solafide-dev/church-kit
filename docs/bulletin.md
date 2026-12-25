# Make a bulletin

> "Print this Sunday's order of service. I want it to look like us."

The tool `make-bulletin` makes a PDF to print from an [order of service](orders-of-service.md).
A church changes as much of it as it wants, one step at a time, in the same steps as its
website ([Making it look like your church](../tools/make-website/docs/look.md)):

1. pick a design;
2. change its colours, fonts, style and looks, in the settings;
3. list the blocks it wants, and show any piece of its data in one, with no code;
4. choose the paper and the fold;
5. add a stylesheet;
6. replace a template, and keep the rest;
7. make blocks and whole designs of its own.

Stop at the first step that gives what the church wants. An update of the kit keeps all of it.

![The two designs that come with the kit, Classic and Modern, with the same service](pictures/bulletin.png)

![Three made-up churches: a half sheet made with settings alone, a magazine with blocks of its own, and a sheet folded in three with templates of its own](pictures/bulletin-three.png)

The kit's own part needs `uv sync --extra services`, with any other extra this machine uses.

## Look while you change it

```sh
uv run kit make bulletin --example          # a made-up service: a full liturgy, with something of everything
uv run kit make bulletin --example short    # a made-up service: a short, plain one
uv run kit make bulletin service/2027-01-03-morning-worship    # a real one
uv run kit check                            # what is wrong, and where
```

The example goes to `work/_example/`: the PDF, and a picture of each side of the paper. A piece
the church has not kept yet is made up there, so that its block can be seen. Look at every
picture after each change. `uv run kit check` prints the church's own work with the same made-up service, and names the file and the line that is
wrong.

## A yes is for what was seen

Once somebody has said yes to a bulletin, anything that changes what is printed makes it out of date: a line of the
service, the words of a song, an event or the sermon in a block, the church's own words, a setting, the design, a stylesheet, a template.
`uv run kit go` then makes it again, and the yes is asked for again, also when the service had finished its flow.

The same holds for whatever else is made from the service: the slides, or what [a tool of the church's own](custom.md#done-again-when-something-changes)
makes, when its task says what `shows` in it. Where a step of the flow sends it on after the yes, to the office's folder say, the new
one is sent once it has its own yes.

That ends with the day of the service. After it nothing is made again by itself, and the kit says so, with the command that
makes it again all the same. An update of the kit makes nothing again that was approved.

## 1. A design

```toml
# config/make-bulletin.toml
design = "classic"
```

| Design | Look |
| --- | --- |
| `classic` | A book's letters, headings in spaced capitals between two fine lines, a row of dots from each item to what it is. All in black. |
| `modern` | Clean letters set from the left, each item's name in a column of its own, headings in the church's colour. |

## 2. Changes over the design

Say only what is different. The rest stays the design's.

```toml
[colors]
accent = "#2f5d50"

[fonts]
display = "EB Garamond"

[style]
heading_case = "normal"
margin = "0.6in"

[looks]
section = { size = 1.3, bold = false }
```

**`[colors]`** has the website's names. A colour is `"#2f5d50"`, or `"church"` for the one of that
name in `church.toml`.

| Colour | Where |
| --- | --- |
| `bg` | The page. Anything but white is printed to the edges. |
| `text`, `muted` | The words, and the quieter ones. |
| `accent` | The church's colour, for headings and names. |
| `accent-soft` | The tint of a box. |
| `line`, `faint` | The lines, and the ones to write on. |
| `band`, `band-text` | A side panel, or the panel on a cover's picture, and the words on it. |

**`[fonts]`** has `body` and `display` (headings). EB Garamond and Figtree come with the kit. For
another, put its files (`.ttf` or `.otf`: plain, bold, italic) in
`resources/make-bulletin/` and write its name, or a file's name. `bold` is for a font whose bold letters are a font apart. A letter the
chosen font lacks is taken from another font there. One that no font has stops the bulletin, and the
kit says which.

**`[style]`** is the shape.

| Key | What it is |
| --- | --- |
| `size` | The type, in points: one size, or a list to choose from. The largest that takes no more paper is used. |
| `margin` | The white space round the page: `"0.6in"`, `"15mm"`, or points. |
| `leading` | From one line to the next: `1.2`. |
| `columns`, `column_gap`, `column_line` | How many columns a page has, the space between them, and whether a line stands there. |
| `heading_case`, `wordmark_case` | `upper` or `normal`, for headings and for the church's name. |
| `heading_rule`, `section_rule` | The line at a heading: `none`, `above`, `under`, `both`, `sides` or `bar`. |
| `rule` | How thick lines are, in points. |
| `ornament` | Under the service's name: `diamond`, `bar`, `line` or `none`. |
| `item`, `item_column` | `line` puts an item's name and what it is on one line. `column` gives names a column, with this share of the width. |
| `dots` | A row of dots to what an item is. |
| `page_number` | `middle`, `outside` or `none`. |
| `cover_frame`, `cover_down` | Round a cover that is a page: `none`, `single`, `double` or `band`; and how far down its words begin, 0 to 1. |
| `side`, `side_width` | Which side a panel is on, and its share of the page. |
| `radius` | How round boxes are. |
| `logo_height` | The logo's height, in lines of type. |

**`[looks]`** is how one sort of words is printed. Each look may have `font` (`body` or `display`),
`bold`, `italic`, `size` (times the type), `color` (a name from `[colors]`), `upper`, `track` (space between letters),
`align` (`left`, `center`, `right`), `before` (white space above, in lines) and `rise`.

| Looks | Which words |
| --- | --- |
| `wordmark`, `name`, `date`, `theme` | The head of a page: the church, the service, its day, its theme. |
| `cover-wordmark`, `cover-name`, `cover-date` | The same on a cover that is a page. |
| `heading`, `section`, `subheading` | A block's heading; one in the order of service; a small one. |
| `item`, `label`, `detail`, `beside`, `note` | A line of the order: the whole of it, its name, what it is, what is said of that, and "(stand)". |
| `direction` | "All bow." |
| `reading`, `leader`, `people`, `who`, `verse` | A passage, what a leader says, what everyone says, whose words they are, a verse's number. |
| `part`, `sung`, `again` | "Verse 1", its words, and "(Chorus)" when it comes back. |
| `standing`, `soft` | The church's own words, and `*italic*` in them. |
| `small`, `number`, `text` | Small print, the page's number, and the rest. |

## 3. Blocks

A bulletin is blocks, printed in the order they are listed:

```toml
[[blocks]]
block = "cover"
size = "page"
picture = "harbor.jpg"
picture_place = "across"

[[blocks]]
block = "order"
page = "new"

[[blocks]]
block = "text"
title = "Give"
text = "By the box at the door, or here:"
qr = "https://example.org/give"
page = "side"
```

| Block | What it prints | Its own settings |
| --- | --- | --- |
| `cover` | The logo, the church, the service, its day, place and theme. | `size`: the `head` of a page, or a `page` of its own; `logo`; `text`; `qr`; `picture`, and `picture_place`: `under` the words, `across` the whole page, or its `top` half |
| `text` | The church's own words, as many of these as it wants: `**bold**`, `*italic*`, `- ` for a list, `# ` for a small heading. | `text`, or `file`; `picture`, `picture_width`; `qr`, an address drawn as a code to scan, and `qr_words` beside it |
| `order` | The order of service. | `songs`, `readings`; `before`, `after`: the headings over what is outside the service; `outside` |
| `serving` | Who serves that day. | |
| `notes` | Lines to write on. They fill the page, and any page of a folded bulletin that would be empty. | `sermon`, `lines` |
| `piece` | One piece of the church's data. | See below |
| `records` | A list from the church's data. | See below |

Files (`file`, `picture`) are in `resources/make-bulletin/`. Every block also takes:

| Key | What it does |
| --- | --- |
| `title` | A heading over it. |
| `page` | `new` begins a page. `back` is the last page of all. `side` is a panel down the side of the page it would be on; pages after that one keep the room, so begin a `new` page when the panel's is full. |
| `columns` | How many columns its page has. Another number than the block before it begins a page. |
| `across` | On a page with columns, it stands over all of them, at the top. |
| `box` | A tinted box round it. |

### Any piece of the data, with no code

The same two lines as on the website show one piece:

```toml
[[blocks]]
title = "Talk it over"
piece = "custom-questions"
of = "sermon"
```

`piece` is any piece of the service, the kit's or [the church's own](custom.md#a-piece-of-sermon-data); with
`of = "sermon"`, of the sermon preached at it. Text, a list, a link and a list of links look as they do on the
website. For a table, `label` and `detail` say what stands where: `label = "{role}"`, `detail = "{names}"`. In a week without the piece,
the block is not there.

A list of [records of any type](data-types.md) the church keeps, its events say:

```toml
[[blocks]]
title = "This week"
type = "custom-event"
label = "{title}"
detail = "{date}, {custom-where}"
days = 7
many = 5
```

`words` is printed under each. `by` is the piece they are put in order by, the date unless it says another. `days` counts from the day of the service; `-7` is the week
before. Dates and times are written out.

The notes for those who serve, on a service or on a line, are never given to a block. Of a sermon, a block shows only what
the website would: never a copy of the recording that the church keeps to itself, and nothing of a sermon a person has hidden.

## 4. Paper, folds and pages

```toml
layout = "folded"
paper = "legal"
```

| `layout` | What comes out |
| --- | --- |
| `flat` | Full pages. |
| `folded` | A booklet, two pages to a side. |
| `threefold` | One sheet with three panels to a side. The first block is the front, `page = "back"` the back. When the words take more than six panels, the kit says what to do. |
| `half` | The same small page twice on each sheet, to be cut in two. |

Print all but `flat` on both sides, flipped on the short edge. `paper` is `letter`, `legal`, `tabloid`,
`half-letter`, `a3`, `a4`, `a5`, or two sides: `"8.5in x 14in"`. Most office printers leave about a
quarter of an inch white at the edges, whatever is printed there.

What the order says is in the other settings: `songs`, `hymnal`, `readings`, `leaders`, `posture`, `postures`,
`ccli_licence` and `logo`. `uv run kit tool make-bulletin` explains each.

## 5. A stylesheet

For what the settings do not reach. It is written in [Typst](https://typst.app/docs), the language that prints the
bulletin, and is laid over the design as a website's stylesheet is over a theme. Every look is a label:

```toml
stylesheet = "bulletin.typ"     # in the branding folder
```

```typst
#show <section>: set text(fill: colors.accent, tracking: 0.05em)
#show <label>: it => underline(it)
```

## 6. A template in place of the kit's

```toml
templates = "branding/bulletin"
```

A file in that folder with the same name as one in `tools/make-bulletin/templates/` is used in its place: `cover.typ`,
`order.typ`, `text.typ`, `serving.typ`, `notes.typ`, `piece.typ`, `records.typ`, and `page.typ`, which draws the frame and the page's
number. Copy the kit's, and change the copy. A file that others import begins with `_`.

Keep its first line, `// order.typ, version 1`. When an update changes the kit's template, `uv run kit check`
says so, with what changed. The church's stays in use.

## 7. A block or a design of the church's own

**A block** is `custom/blocks/news.typ`, listed as `block = "custom-news"`:

```typst
#import "/kit.typ": *

#let draw(service, settings, church) = {
  headline(settings.title)
  for event in records("custom-event") {
    item(event.title, detail: event.date)
  }
}
```

Beside it, `custom/blocks/news.toml` says what it is, the settings it has, and which records it reads:

```toml
title = "News"
about = "What is coming up."
reads = ["custom-event"]

[settings.photo]
about = "A picture for it."
default = ""
is = "file"
```

`is = "file"` is a file in `resources/make-bulletin/`, and `is = "qr"` an address drawn as a code: the block gets
a picture to print with `picture(settings.photo)`.

`service` has `name`, `day`, `date`, `times`, `place`, `season`, `theme`, `serving`, `sermons` (its lines
that are a sermon), `small` (the small print) and `lines`. Each line has `label`, `kind`, `detail`, `beside`, `note`, `direction`, `title`,
`passage`, `led_by`, `when`, `together`, and these to print: `words` and `after` (each with `who`, `all`, `text`, `verse`,
`direction`), `parts` (each with `name`, `lines`, `again`) and `credits`. Every key is there, empty when nothing
is known.

`kit.typ` gives:

| Name | What it prints |
| --- | --- |
| `headline(words)`, `section(words, detail:)` | A heading, and one in the order. |
| `item(name, detail:, note:, beside:, whole:, sticky:, ..under)` | A line of the order, with what comes under it. `whole` keeps it on one page. `sticky` keeps it with what follows. |
| `spoken(words)`, `sung(parts)` | What is said, and a song. Give them to `item`, or join them: `spoken(line.words).join()`. |
| `direction(words)`, `small(words)`, `ornament()` | A direction, small print, the design's ornament. |
| `say(look, words)`, `run(look, words)` | A line of its own in any look, and words inside a line. |
| `prose(words)`, `prose-or-line(words)` | The church's own words, with `**bold**` and lists. |
| `picture(path, width:, height:, align:)`, `scan(path, words:, width:)` | A picture, and a code to scan. |
| `shown(part)` | What a block without code shows. |
| `writing-lines(count:)` | Lines to write on. |
| `together(body)`, `on-band(body)`, `page-wide(body, height:)` | Kept on one page; in the colour for a band; over the whole page, past its margins. |
| `records(type)` | The records the block `reads`. |
| `colors`, `style`, `size`, `church`, `page-width`, `page-height`, `page-margin` | The colours by name, the style, the size of the type, the church, the page. |

These names stay from one version of the kit to the next.

**A design** is `custom/designs/ours.toml`, chosen with `design = "custom-ours"`. It says what is different from the
one it is `like`, with the four tables of step 2:

```toml
title = "Ours"
like = "modern"

[colors]
accent = "#8a2f2f"
```

A folder beside it, `custom/designs/ours/`, may hold templates (step 6) and a stylesheet, `style.typ`. So a design
can be given to another church whole.

## What to ask your agent to do

> Make our bulletin look like us, as the kit's guide says (https://solafide.dev/church-kit/bulletin/). Here is
> one we like. Show me pictures after each change, and stay with settings unless they cannot do it.

## Traps

- **A code to scan that nobody tried.** Scan the printed page with a phone.
- **A page printed on the long edge** comes out upside down on one side. Choose the short edge.
- **Songs in copyright.** `songs = "words"` needs a licence.
