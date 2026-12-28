# Make a bulletin

> "The bulletin takes up my whole Friday."

Send your agent the order of service, and ChurchKit makes a bulletin you can print, in your church's colors and fonts. You approve it. If a
hymn changes after that, it makes a new one and checks with you again.

![Two pages of a folded bulletin: one with a call to worship for leader and people, two songs with all their words and a psalm, and one with the news, what is coming up, and lines for notes](pictures/bulletin-week.png)

It can include:

- the order of service, with who leads and when to stand;
- **responsive readings,** creeds and prayers, with what everyone says in bold;
- **songs** by title, by hymnal number, or with **all the words,** if you don't use a screen;
- Scripture readings, printed out or just the reference;
- **this week's announcements** and **upcoming events;**
- who's serving, a QR code for giving, a picture, and room for sermon notes.

Print it on letter, legal or whatever you use: flat, folded into a booklet, folded in three, or two to a sheet and cut.

## What to say to your agent

> Make our bulletin for Sunday. Here's a photo of the order of service, and here's an old bulletin we like. Show me pictures
> after each change.

It will ask what paper you print on, whether it folds, and what you want in it. After that, a normal week sounds like this:

> Here's Sunday's order of service. For announcements: the roof is finished, and thank you to everyone who gave.

**Upcoming events** can fill themselves in. Ask your agent to [keep track of your events](data-types.md#another-example-events-in-the-bulletin), and the
next few weeks are in the bulletin without anyone typing them again.

**Before you print:** songs still under copyright need a license if you print the lyrics. And have the agent check the order of service one last time, in case
something changed.

---

The rest of this page is for your agent, or for you at a command line.

## How it works

The tool `make-bulletin` makes a PDF from an [order of service](orders-of-service.md). It uses the colors, fonts and logo you've set for everything
([Your church's look](design-language.md)). You can change as much of the rest as you like, one step at a time:

1. pick a design, or a [starting point](design-language.md#the-first-talk) that includes a bulletin;
2. change its colors, fonts and style;
3. choose what goes in it, using blocks;
4. choose the paper and the fold;
5. add a stylesheet;
6. replace one of the templates;
7. make your own blocks.

Stop as soon as you like what you see. Updates keep all of your changes.

| What | Where it is |
| --- | --- |
| How it looks (steps 1, 2, 5 and 6) | `design/bulletin.toml`, and the folder `design/bulletin/` |
| What is on it and on what paper (steps 3 and 4) | `config/make-bulletin.toml`, with the files its blocks name in `resources/make-bulletin/` |
| Your own blocks (step 7) | `custom/blocks/` |

The bulletin in the picture above is this, in `config/make-bulletin.toml`:

```toml
# config/make-bulletin.toml
songs = "words"
layout = "folded"

[[blocks]]
block = "cover"
size = "page"

[[blocks]]
block = "order"

[[blocks]]
block = "text"
title = "News"
page = "new"
text = "The roof is finished. Thank you to everybody who gave."

[[blocks]]
title = "Coming up"
type = "custom-event"
label = "{title}"
detail = "{date}, {time}, {custom-where}"
words = "{custom-news}"
days = 21
many = 5

[[blocks]]
block = "notes"
lines = 9
```

![The two designs that come with the kit, Classic and Modern, with the same service](pictures/bulletin.png)

![Three made-up churches: a half sheet made with settings alone, a magazine with blocks of its own, and a sheet folded in three with templates of its own](pictures/bulletin-three.png)

The kit's own part needs `uv sync --extra services`, with any other extra this machine uses.

## Look while you change it

```sh
uv run kit design show bulletin             # made-up services and the church's own past ones; says what is wrong
uv run kit make bulletin --example          # a made-up service: a full liturgy, with something of everything
uv run kit make bulletin --example short    # a made-up service: a short, plain one
uv run kit make bulletin service/2027-01-03-morning-worship    # a real one
uv run kit check                            # what is wrong, and where
```

`show` tries your bulletin on a plain service, a full one and a tricky one, and on services you've already
had. It saves a picture of every page in `work/design/bulletin/` and tells you about any problems it finds:
a line that isn't printed, text too close to the edge for a printer, text that's too small or too
faint, or a responsive reading split between two pages. Look at every picture after each change.
If you don't have some information yet, the example makes it up so you can see that part.

## The design's own yes

If you use one of ChurchKit's designs with your own colors and fonts, you don't have to approve the design. If you've
changed it (anything in `design/bulletin.toml` or `design/bulletin/`), someone has to approve it before it's used:

```sh
uv run kit design approve bulletin --by "the pastor"
```

Until then, ChurchKit prints its own plain design instead, and
`uv run kit next` tells you. The same thing happens if you change the design later, or if one week's text doesn't fit it. You're
always told which design you got ([Your church's look](design-language.md#when-a-week-does-not-fit)). If the
computer is just too busy, the step stops, and you run it again.

## A yes is for what was seen

An approval only covers the bulletin that person saw. If anything on it changes afterward, like a line of the
service, a lyric, an event, an announcement or the design, `uv run kit go` makes a new one and asks for approval again.

The same goes for the slides, and for anything [a tool you've built](custom.md#done-again-when-something-changes)
makes from the service, if its task says what it `shows`. If your flow sends the bulletin somewhere, like the office's folder, it sends the new
one after it's approved.

After the day of the service, ChurchKit doesn't make it again by itself. It tells you so, and shows the command to do it
anyway. Updating ChurchKit never changes a bulletin that's been approved.

## 1. A design

```toml
# design/bulletin.toml
like = "classic"
```

| Design | Look |
| --- | --- |
| `classic` | A book's letters, headings in spaced capitals between two fine lines, a row of dots from each item to what it is. All in black. |
| `modern` | Clean letters set from the left, each item's name in a column of its own, headings in the church's color. |

Everything else in that file is laid over the design it is `like`. A
[starting point](design-language.md#the-first-talk) (`uv run kit design starts`) brings a bulletin that goes with its
card and slides, some with a shape of their own: a magazine with a picture on its cover, a half sheet with a
panel down the side, a sheet folded in three.

## 2. Changes over the design

Say only what is different. The rest stays the design's.

```toml
# design/bulletin.toml
like = "modern"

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

**`[colors]`** has the names every item of the church's look has. A color is `"#2f5d50"`, or `"church"` for the
one of that name in `design/design.toml`. Paper is not a screen: a design says which of the church's colors
it prints, so that a church with a dark website does not get a black page.

| Color | Where |
| --- | --- |
| `bg` | The page. Anything but white is printed to the edges. |
| `text`, `muted` | The words, and the quieter ones. |
| `accent` | The church's color, for headings and names. |
| `accent-soft` | The tint of a box. |
| `line`, `faint` | The lines, and the ones to write on. |
| `band`, `band-text` | A side panel, or the panel on a cover's picture, and the words on it. |

**`[fonts]`** has `body` and `display` (headings). EB Garamond, Figtree, Bebas Neue and Anton come with the kit. For
another, bring its files in (`.ttf` or `.otf`: plain, bold, italic) with `uv run kit design take FILE`, which puts
them in `design/fonts/`, and write its name, or a file's name. `bold` is for a font whose bold letters are a font apart. A letter the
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

A bulletin is made of blocks, printed in the order you list them:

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

Files (`file`, `picture`) are in `resources/make-bulletin/`; a picture of the church's look in `design/art/` is found by its name as well. Every block also takes:

| Key | What it does |
| --- | --- |
| `title` | A heading over it. |
| `page` | `new` begins a page. `back` is the last page of all. `side` is a panel down the side of the page it would be on; pages after that one keep the room, so begin a `new` page when the panel's is full. |
| `columns` | How many columns its page has. Another number than the block before it begins a page. |
| `across` | On a page with columns, it stands over all of them, at the top. |
| `box` | A tinted box round it. |

### This week's announcements

Keep your weekly announcements in a file instead of in the settings:

```toml
[[blocks]]
block = "text"
title = "Announcements"
file = "news.txt"
```

Put the text in `resources/make-bulletin/news.txt`. When you change it, ChurchKit makes a new bulletin and asks for approval. If your church has
[an admin](people.md#a-change-takes-a-word), changes in `config/` need the admin's approval every time. Changes in this file don't.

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
| `folded` | A booklet, with two pages on each side of the paper. |
| `threefold` | One sheet folded in thirds, with three panels on each side. The first block is the front, and `page = "back"` is the back. If the text needs more than six panels, ChurchKit tells you what to do. |
| `half` | The same small page twice on each sheet, to cut in two. |

Except for `flat`, print on both sides and flip on the short edge. `paper` is `letter`, `legal`, `tabloid`,
`half-letter`, `a3`, `a4`, `a5`, or two sides: `"8.5in x 14in"`. Most office printers can't print on the outer
quarter inch of the page.

### When pages come out empty

A folded sheet has four pages, and a booklet has a multiple of four. A short service may not fill them. ChurchKit
tells you which pages are empty, or have nothing but lines for notes (`uv run kit design show bulletin`
shows this for the samples and for your own services). It isn't an error, but you probably don't want to hand out a bulletin with blank
pages. Fix it when you design the bulletin. Look at your shortest week, and try these in order:

1. **Use a smaller sheet.** `layout = "half"` is one small page, front and back, two to a sheet. Most services fit on it if you don't print the
   lyrics. `layout = "flat"` is one full page. Ask first whether your church cares about the fold.
2. **Print more of the service.** Add the full readings (`readings = "words"`), a creed or a
   prayer, the lyrics or first lines (`songs`), or who's serving (`serving`).
3. **Add something from the week.** Use a `text` block for announcements, a list of upcoming
   events, or questions about the sermon. Each one only shows up in weeks that have it.
4. **Leave one page for notes.** The `notes` block fills its page with lines, along with any page that would otherwise
   be empty. One page of lines is helpful. Two mean the sheet is too big. `lines = 12` sets a
   fixed number of lines.
5. **Add a page about your church:** what you believe, when you meet, how to give. Use a `text` block with
   `page = "back"`. It stays the same every week, and visitors read it.

Other settings change how the service is printed: `songs`, `hymnal`, `readings`, `leaders`, `posture`, `postures`,
and `ccli_licence`. `uv run kit tool make-bulletin` explains each one. The logo comes from `design/design.toml`.

You can print songs four ways (`songs`): the `title`; the title with its `number` in the hymnal and its tune;
the hymnal number and the `first-line`, if people use a hymnal (name it in `hymnal`; the song's lyrics have to be in your library); or the full `words`.

## 5. A stylesheet

Use a stylesheet for anything the settings can't do. It's `design/bulletin/style.typ`, written in [Typst](https://typst.app/docs), and it works like a
website's stylesheet. Every look is a label:

```typst
#show <section>: set text(fill: colors.accent, tracking: 0.05em)
#show <label>: it => underline(it)
```

## 6. A template in place of the kit's

A file in `design/bulletin/` with the same name as one in `tools/make-bulletin/templates/` is used in its place:
`cover.typ`, `order.typ`, `text.typ`, `serving.typ`, `notes.typ`, `piece.typ`, `records.typ`, and `page.typ`, which
draws the frame and the page's number. Copy the kit's, and change the copy. A file that others import begins with `_`.

Keep its first line, `// order.typ, version 1`. When an update changes the kit's template, `uv run kit check`
says so, with what changed. The church's stays in use.

## 7. A block of the church's own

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
| `together(body)`, `on-band(body)`, `page-wide(body, height:)` | Kept on one page; in the color for a band; over the whole page, past its margins. |
| `records(type)` | The records the block `reads`. |
| `colors`, `style`, `size`, `church`, `page-width`, `page-height`, `page-margin` | The colors by name, the style, the size of the type, the church, the page. |

These names stay from one version of the kit to the next.

A design of the church's own is the folder `design/` itself: `bulletin.toml`, with the templates and the
stylesheet in `bulletin/`. To give it to another church, give them those.

## One bulletin made new, for one service

A church can have a bulletin made new by its agent for a service that is unlike the others (Christmas Eve, a
wedding): `uv run kit design week bulletin SERVICE` puts a copy of the church's design in that service's
working folder to change, and it goes through the same checks and that service's own yes. A church that wants
every week's made so chooses it with `uv run kit design way bulletin weekly`
([Your church's look](design-language.md#which-way-for-each-item)).

## Traps

- **A code to scan that nobody tried.** Scan the printed page with a phone.
- **A page printed on the long edge** comes out upside down on one side. Choose the short edge.
- **Songs in copyright.** `songs = "words"` needs a license.
