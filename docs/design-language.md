# A church's design language

> "Make it look like us."

A church has a look: its colours, its letters, how much it says and how loudly. This guide is
for the church's agent. It says how that look is settled once with the church, kept in one
folder, and then worn by everything the kit draws: the **title card** of a sermon, the
**slides** for a service, the **bulletin**.

The whole of it in four sentences:

1. **When designing, you may change anything**, the template itself included.
2. **The kit proves that it works**, on awkward samples, and never judges taste.
3. **The church says yes**, to pictures.
4. **From then on code fills it every week.** No model makes a design choice on a Sunday, and
   a template changed since the yes makes nothing until the church has seen it again.

## What each item has to do

This part is not yours to change, and it says nothing of style. `kit/design/items/` has each
in full, with the numbers the checks use.

| Item | Must show | May show | Never |
| --- | --- | --- | --- |
| **card** (1920 by 1080, also seen 320 wide) | The sermon's title. Its passage and its speaker, when it has them. | Date, series, the church's name and mark, a picture behind. | A label for a piece that is not there ("with", and no speaker). Words of Scripture. Any word not in the data or approved. |
| **slides** (1920 by 1080 each) | Every sung line, each time it is sung, never cut. What all say together, marked off from what one says. Readings, if the church shows them. Whose each song is, once. The sermon's title. | An opening slide, the song's title and verse, the mark, a picture or colour behind. | Notes for those who serve. Words off the screen or over each other. |
| **bulletin** (the church's paper) | The church, the service, the day. Every line of the order, in order. What all say together, whole. The songs' words, if the church prints them, no verse cut between pages. Pages that fold. | Readings' words, who serves, the church's standing words, room for notes. | Notes for those who serve. Words nearer the edge than a printer prints. |

## The folder

Everything about the look is in `design/`, and every tool reads it.

| File | For | Who writes it, when |
| --- | --- | --- |
| `language.md` | People and models. The look in words: what the church said (dated, its own words), what follows from it, what each week's picture should be. | You, at the first talk, and whenever the church says something about how a thing looks. |
| `design.toml` | Programs. Colours and fonts by name, and the few choices about what is printed (are readings on the screen, are songs' words in the bulletin, which paper). | You, when designing. |
| `fonts/` | Programs. The font files, each with its licence. Only these can be drawn. | You. Fonts whose licence lets a church use them (the Open Font License of Google Fonts). |
| `art/` | Programs. The mark, and any picture that is used every week. `art/sources.md` says where each is from and its licence. | The church gives its mark. You add the rest, public domain or the church's own. |
| `liked/` | People and models. Things the church showed you or chose, each with a line on why. | You, as they come. |
| `notes.md` | You. What you tried, what the checks said, how each template is put together. | You, the same day. |
| `templates/card.typ`, `slides.typ`, `bulletin.typ` | Programs. One file for each item: the whole of how it is drawn. | You, when designing. Never on a Sunday. |
| `approved/` | The kit. What the church said yes to. | Only `./kit design approve`. Never by hand. |

## The first talk

Before you draw anything, the church has to have said these things, in its own words. Ask
for what is missing, a question at a time, each answerable in a sentence. Do not ask a
pastor about fonts or hex colours: ask what you need to choose them yourself.

- What the room is like on a Sunday, and who is in it.
- Three or four words for how it should feel, and what it must never look like.
- Anything they already have: a logo, a sign, a website, a bulletin they like, another church's they like.
- Colours they already use, if any.
- For the card: a picture each week, the same each week, or none? What kind?
- For the slides: what is on the screen (songs only, or readings and prayers too)? How far is the back row? Is the room dark or daylit?
- For the bulletin: the paper, folded or not; are the songs' words printed, are the readings?
- Who says yes.

Write what they said in `language.md` under "What the church said", then what you take from
it under "Settled". When the church says something later ("the title's too small", "less
blue"), it goes at the top of the same list with its date, and it is a reason to design again.

## Designing

```sh
./kit design start             # the kit's plain design.toml and three plain templates, in design/
./kit design fonts             # the fonts in design/fonts/, by the names to write
./kit design show card         # draw it with every sample, say what is wrong, leave pictures
./kit design show slides awkward    # one sample only: quicker while you work
./kit design show all          # all three items, every sample: about a minute
./kit design show card --art pictures/harbour.jpg    # the card over a picture of your own too, before anyone says yes
./kit design status
./kit design take https://.../Font-Bold.ttf      # bring a font or a picture into design/, from an address or a file
./kit design drop fonts/Font-Bold.ttf            # take one out (it is kept in design/dropped/, never deleted)
./kit design start card --again                  # begin one item over from the plain one (yours is kept)
```

Your shell may ask a person before it runs a command, and nobody may be there. These
commands are the kit's own, so that designing needs no `rm`, no wildcards and no chains of
commands: files come in with `take`, go out with `drop`, and are changed with your own
editing tools.

**Never decide the layout from where something has landed.** A template that asks
`here().position()` or counts pages and then breaks a page on the answer can pass every
sample and never settle on a real week; Typst warns, and the item is stopped. To keep a
heading with room under it (lines to write on, say), put both in one
`block(breakable: false, height: ...)`: it moves to the next page whole when it does not
fit. `./kit design show` ends with status 1 when there is a fault. Two fonts of one family
that differ in width (Barlow and Barlow Condensed) are told apart with `stretch: 75%`.

**Begin from the plain version.** `start` gives you three templates that pass every check and
have no look at all. Each is one short file, and it is yours: change a colour, or throw the
whole layout out and write another. Touch only `design.toml`, the three templates, `fonts/`
and `art/`. Never `kit/`.

**Then go round this loop** until nothing is wrong and you would show it to the church:

1. Change the template.
2. `./kit design show ITEM`. It prints faults (which stop a yes) and notes (which do not).
3. **Look at every picture it names.** The checks see what is broken. They do not see what
   is ugly, crowded or unlike the church: that is yours to see. Look at the awkward ones hardest.

The samples are made to break a design: a title of two words and one of twenty, a sermon
with no speaker and no passage, names with letters many fonts lack (Dvořák, Señor), a
bright picture and a busy one behind the card, a hymn with long lines and one with nine
short ones, a long reading, a creed, a psalm said by turns. A design that holds on these
holds on a Sunday. Do not design for the plain sample and patch the rest.

### What the checks say

| Fault | What it means |
| --- | --- |
| missing, or not as it is spelled | Something the item must show is not drawn whole. |
| run off the edge / nearer the edge than | Words too many or too large for their place. |
| drawn over other words | Something grew into the place of something else. |
| is N pixels, and the least that can be read is M | Too small for the room, or for a list of videos. |
| cannot be read surely against what is behind | Measured in the picture, all round every word, so it is true over a photograph too. A shadow or a thin outline does not rescue words on a picture: a panel or a wash does. |
| drawn in X, which is not one of the church's fonts | A font named that is not in `design/fonts/`, or a letter the font lacks. |
| one sung line takes 3 rows / one sung line by itself | The words have too little room. |
| a verse is cut between pages | In the bulletin. |
| the words "…" stand by themselves | A label whose piece is missing that week. |
| looks the same as what one person says | What everyone says must be told apart. |

A **note** is not a fault and stops nothing: a sung line that leaves its last word alone on a
row is one. Fewer of them is better (a little less type, or a little more room, moves them),
but a design may be shown with some.

It also lists **the words the template draws that are not the week's data** ("Sermon",
"Welcome"). The church sees that list at its yes. After the yes, any other word stops the item.

### Typst, as much as a template needs

Templates are written in [Typst](https://typst.app/docs). On a screen, one point is one
pixel. A template begins with `#import "/kit.typ": *`.

```typst
// In a template, # begins code. Inside { } you are in code already, and need no #.
#let gold = color("accent")                  // a colour from design.toml, by its name
#set text(font: font("body"), size: 60pt, fill: color("words"))    // from here on
#text(size: 120pt, weight: "bold", tracking: 0.1em, upper(sermon.title))
#text(style: "italic")[words in square brackets are content]
#if has(sermon.speaker) { text(sermon.speaker) }                   // a piece that may be missing

// Put something at a place on the page. Things placed do not push each other.
#place(top + left, dx: 120pt, dy: 90pt, image("/design/art/mark.svg", height: 80pt))
#place(bottom + right, dx: -120pt, dy: -90pt, text(size: 36pt, church.name))

// A block has a width, and what is in it goes one under the other and pushes the rest down.
#place(left + horizon, dx: 140pt, block(width: 1200pt, {
  block(text(size: 40pt, "above"))
  block(text(size: 90pt, "below, wherever the first ends"))
}))
#set block(spacing: 30pt)                    // the space between blocks
#set par(leading: 0.4em)                     // between the rows of a paragraph
#v(40pt)  #h(1fr)                            // space down; space across that takes what is left

// Shapes, pictures, colours.
#place(rect(width: 100%, height: 100%, fill: black.transparentize(40%)))      // a wash over a picture
#place(rect(width: 100%, height: 100%, fill: gradient.linear(black, black.transparentize(100%), angle: 0deg)))
#place(image(art, width: 100%, height: 100%, fit: "cover"))                 // this week's picture
#line(length: 200pt, stroke: 2pt + gold)
#rect(width: 300pt, height: 8pt, fill: gold, radius: 4pt)
rgb("#1a2b3c")   gold.lighten(30%)   gold.darken(20%)   gold.transparentize(50%)
#align(center, [centred])     #grid(columns: (1fr, 2fr), gutter: 20pt, [left], [right])
```

Things that catch people out:

- A font is called by the name `./kit design fonts` prints, and has only the weights listed there.
  A variable font (one file for all weights) draws only its plain weight: fetch the separate files.
- `text(size: 1.2em)` is 1.2 times the size around it. `weight` is `"regular"`, `"bold"` or a number (400, 700, 900).
- For a shadow under words, place the same words twice, the dark ones first and a few points off. The kit knows a shadow when it sees one.
- A box of colour behind words is `rect` or `block(fill: ...)`. Do not use `highlight`: the checks cannot see it.
- Do not rotate or `scale()` words: the checks measure them as written.
- Inside `block(inset: ...)` or `box(inset: ...)`, an `em` is of the text *around* the box, not the words in it. Give padding in points.
- A picture behind every slide is drawn once for each slide. Keep it a JPG of 1920 by 1080, already as dark and as soft as you want it, and it stays quick.
- When Typst cannot draw the template, `show` says so with the line.

### What `kit.typ` gives a template

| Name | What it is |
| --- | --- |
| `color("name")`, `font("name")` | A colour and a font from `design.toml`. Add any names you like there. |
| `church` | `church.toml`: `church.name`, and whatever else the church keeps there. |
| `has(x)` | Whether a piece is there. Wrap every piece that may be missing, **with its label**, in `if has(...)`. |
| `screen` | `#show: screen.with(fill: ...)` makes pages 1920 by 1080 with no margin. |
| `fit(width:, height:, sizes:, s => ...)` | Draws `s => ...` at the largest of `sizes` that fits the box. For anything whose length changes by the week: a title, a name. |
| `art` | On a card: this week's picture, or `none`. Always allow for both. |
| `sermon` | On a card: `title`, `passage`, `speaker`, `day` ("Sunday, January 10, 2027"), `date`, `series`. Any but the title may be empty. |
| `deck(room:, words:, draw:)` | The slides. See below. |
| `service` | In a bulletin: `name`, `day`, `times`, `place`, `season`, `theme`, `serving`, `small` (the small print), and `lines`. See below. |
| `paper`, `size`, `pad-pages` | In a bulletin: the page, the type's size on this try, and the pages added so that it folds. |

**The slides.** You do not decide what goes on each slide: the kit does, by measuring your
own words, the same way every week. A verse of a song stays whole when it fits and is cut
evenly between lines when it does not; a reading is cut at verses, or sentences; a reply
stays with what was said to it. You give three things:

```typst
#let words(slide) = { ... }           // how a slide's words are set: slide.units, each with
                                      //   text, who, all (everyone says it), verse, direction
#let draw(slide, body) = { ... }      // one slide. `body` is its words, already set.
                                      //   slide.kind: "title", "song", "reading", "words", "sermon"
                                      //   slide.label, .title, .detail, .part ("Verse 2"),
                                      //   .first, .last, .number, .of, .credits
#deck(room: (width: 1700pt, height: 800pt), words: words, draw: draw)
```

`room` is the box the words may take. Make the type larger or the room smaller, and the kit
puts less on each slide. Everything that changes how much space words take (size, leading,
font) goes inside `words`, because that is what is measured. Put `body` in `draw` with
`place`, where the room is.

**The bulletin.** It is one flow of pages. `service.lines` is the order of service; each
line has `label`, `kind` (`"section"` is a heading), `detail` (the song's title, the
passage), `beside` (who preaches, a hymnal number), `note` ("(stand)"), `direction`,
`words` and `after` (what is said: each with `who`, `all`, `text`, `verse`, `direction`),
`parts` (a song's words: each with `name`, `lines`, `again`), `credits`. Every key is
there, empty when there is nothing. Keep a verse on one page with `block(breakable: false, ...)`.
`design.toml` settles the rest, under `[bulletin]`:

| Key | What it is |
| --- | --- |
| `paper`, `fold` | The page (`half-letter` is a letter sheet folded), and whether it is a booklet. A booklet has 4, 8 or 12 pages; `pad-pages({ ... })` at the end of the template draws the ones that are missing. |
| `sizes` | The sizes the type may be, in points. The kit tries each and uses the largest that takes no more paper than the smallest would. So a light week is set large and a heavy week smaller, and neither spills on to another sheet for want of trying. |
| `most_pages` | The most pages it may ever have. A church with one folded sheet says 4, and a week that cannot be fitted is a fault, not a second sheet. |
| `songs` | `words` prints every song's words, `number` and `title` only say which. |
| `readings` | `words` or `reference`. What everyone says back after a reading is printed either way. |

`[slides] readings` is the same choice for the screen: with `reference` a reading is not put on
the screen, and what everyone says after it still is.

## The yes, and the lock

When nothing is wrong and you have looked at every picture, show the church: the pictures in
`work/show/`, the awkward ones too, and the list of the template's own words. Say what you
chose and why in a sentence or two. **Never approve on your own word.** When a person who may
say yes has said it:

```sh
./kit design approve card --by "the pastor"
```

That is refused while there is a fault. It records what was approved: the template, the
colours and fonts, the pictures it drew. From then on:

```sh
./kit design fill bulletin week.json
./kit design fill slides week.json
./kit design fill card week.json --art this-weeks-picture.jpg
```

Code draws it. The same checks run on the real week, because a real week can be more awkward
than any sample. If one fails, the item in the church's design is held back, the kit's plain
one is made in its place so that Sunday has one, and it says what was wrong: tell the church.

**What a model still does each week:** nothing for the slides and the bulletin. For a card
with a new picture each week, one thing: get the picture, as `language.md` says under "Each
week's picture", and hand it to `fill`. If the words cannot be read over it, the kit says so,
and the answer is another picture, not another template.

**What opens the lock again:**

- The church asks for a change. Write what it said in `language.md`, design, show, and ask again.
- A week that the design could not carry. Fix the design so that week would have worked, show, and ask again.
- Anything the item hangs on is changed. If it still draws the very same pictures (a colour
  added that this item does not use, an update of the kit that changes nothing), the yes
  holds. If the pictures differ at all, nothing is made until the church has seen them.
