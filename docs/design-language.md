# Your church's look

> "Can everything match? The bulletin and the slides look like they're from two different churches."

Your church has one look, and the kit keeps it in one place: your colors, your fonts and your logo. Everything it makes
uses them: the sermon card (the thumbnail for a sermon on YouTube, in the podcast and on its page), the slides,
the printed bulletin, clips and the website.

![The six starting points: a card, two slides and two pages of the bulletin of each, with the same made-up week](pictures/design-starts.png)

## What to say to your agent

> Make our sermon graphics, slides and bulletin look like our church. Here's our logo, our website, a bulletin we were happy with, and
> a sermon graphic I liked. Ask me what you need to know, and show me pictures.

You don't need to know any design words. Send what you already have, and say what you like and don't like about what you're shown. You can begin from
one of the six looks above, or from nothing.

Later on, just say it when something bothers you:

> The title is too small. My mother can't read it from the back.

> I don't want pictures of people on the sermon graphic.

The agent writes down what you said, so it still holds next month.

**You have one choice to make for each item.** The agent can make it **new each week**, and you approve each one. Or you can approve **one
design** that the kit fills in every week without asking. Unless you say otherwise, the sermon card is new each week, and the slides and bulletin have one design.

---

## For the agent

The rest of this page is for the agent that designs with a church. A church's look is in one folder, `design/`, and everything the kit makes reads it.
**How things look is yours to work out
with the church, and the designs are yours to make.** What is here is tools you can reach for: a way
to draw, checks that the words can be read, a place where what was approved is kept, and a lock
for a design that code fills. The kit has no opinion on a church's taste. A church may want a hundred
different cards, or one that a script of yours draws the same every week.

The starting points in the picture above come with the kit as examples: to begin from, or to stop at if the church likes one.

The programs that draw need `uv sync --extra services`, with any other extra this machine
uses.

## How it works, in six lines

1. The church's look is in `design/`: its colors and fonts, and what you and the church have agreed, in words.
2. **You design; the kit checks.** The kit draws what you made, saves every picture, and says what a program can find wrong: a word missing, words that cannot be read. Whether it is good is for your eyes, and then the church's.
3. An item is made in one of two ways, and the church chooses which for each.
4. **Made new each week, by you.** Out of the box the sermon's card is. You make it, art and all, with the church's words and its **collection** at hand: every card a person said yes to, which grows by itself. The only yes is each week's own.
5. **Designed once, and filled by code.** Out of the box the slides, the bulletin and the website are. A person says yes to the design once, the kit locks exactly that, and code fills it each week with nobody looking. When a week does not fit it, or it has no yes, the kit's plain one is made in its place and the church is told why.
6. Both go through the same checks, every week.

## The folder

| In `design/` | What it is |
| --- | --- |
| `design.toml` | The colors and fonts by name, the logo, and how each item is made. Programs read this. |
| `language.md` | Where you keep what you and the church have agreed about how things look, in whatever form serves you both. It goes into every job. No program reads it. |
| `collection/` | What the church has said yes to of an item that is made new each week: `collection/card/NAME/` has a card as it was drawn, what drew it, its picture, and who said yes. The kit writes it. |
| `templates/slides.typ`, `templates/card.typ` | The design of an item that code fills. Not there: the kit's plain one is used. |
| `bulletin.toml`, `bulletin/` | The bulletin's design: what differs from the kit's design it is `like`, and templates and a stylesheet of its own ([Make a bulletin](bulletin.md)). |
| `website/` | The website's own files: its logo and icons, a stylesheet, templates ([Making it look like your church](../tools/make-website/docs/look.md)). |
| `fonts/`, `art/` | Font files, and pictures a design uses every week: the logo, a texture, a photograph of the building. |
| `pictures.md` | Where every picture came from, and what allows the church to use it. The kit writes it. |
| `approved/` | The lock of each design that code fills: what a person said yes to. The kit writes it. Never edit it. |

Files come in and go out by the kit's commands, so that where a font or a picture came
from is written down: `uv run kit design take FILE-OR-ADDRESS` (with `--from` and
`--licence` for a picture, and `--trim` to cut a frame or a border off it) and `uv run kit design drop FILE`, which keeps what it takes
out in `design/dropped/`. `uv run kit design status` says where each item stands.

```toml
# design/design.toml
logo = "mark.png"          # in design/art/

[colors]
bg = "#fbf8f1"             # a page
text = "#1c1b19"           # the words on it
muted = "#6b665c"
accent = "#8a2f2f"         # the church's colour
band = "#1f2a3a"           # a dark ground: a card, a slide, the website's header
band-text = "#f5efe4"      # the words on it

[fonts]
display = "EB Garamond"    # titles
body = "Figtree"

[card]
way = "weekly"             # or "template"
picture = "weekly"         # art of its own; or "none", or one file in design/art/ for every week
options = 1                # how many cards the church chooses from each week
show = ["passage", "speaker"]  # the details beside the title; left out, both

[slides]
way = "template"
size = 1080                # or 1440, or 2160
readings = "words"         # a reading's words on the screen; or "reference", its reference alone
lines = "all"              # a line with nothing to show has a slide with its name; or "words", none

[bulletin]
way = "template"
```

The names of the colors are the website's, and every item draws with them: `bg`,
`surface`, `text`, `muted`, `line`, `accent`, `accent-soft`, `band`, `band-text`,
`band-muted`, `band-line`, `on-accent`. A church may add names of its own for its templates (`card-navy = "#1b2a49"`,
and then `color("card-navy")`): the website passes over them. `uv run kit check` asks about one that is nearly
a name of the kit's, in case it is misspelled.

**A dark ground.** The same names under `[colors.dark]` are the church's colors on a dark ground: the website uses them in
dark mode, and a card or a slide can too. A gold that is right on paper is too dim on black, so a church usually has a
lighter one there. What is left out has the kit's own value for the dark, except the accent and the band, which stay the church's. "Light and dark", below, has how a template asks for them.

```toml
[colors.dark]
bg = "#12161c"
text = "#f1ebdf"
muted = "#a29b8c"
accent = "#d9a441"         # the church's colour, light enough to read on the dark
```

**What the website shares, honestly:** the colors, the fonts and the logo. Its pages are
laid out by its own templates and stylesheet, because a web page that must work on a phone
and be read aloud by a screen reader is not drawn like a slide. Its part of `design.toml`
is `[website]`.

**Fonts.** A program draws only in a font whose files it has. EB Garamond (a book's serif), Figtree (a clean sans), and two
for posters, Bebas Neue (tall, narrow capitals) and Anton (the same, heavy), come with the kit; `uv run kit design fonts` lists what is there, by the name a
template uses. A font the church's website loads from the web is not on this machine until
its files are in `design/fonts/`: until then the kit draws in its own and says so. Bring
one in with `uv run kit design take`, when its license allows (those of Google Fonts do).

A font from Google Fonts often comes as one file for every weight (a variable font, with
`[wght]` in its name), and the kit draws only the plain weight of such a file. Bring in a
separate file for each weight. `curl "https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400"`,
with the font's own name in it, prints the address of the regular, the bold and the italic:
take each with `--as`, such as `--as PlayfairDisplay-Bold.ttf`. By hand: the family's download
from fonts.google.com often has them in a folder `static/`.

Keep the font's license beside it, under a name that begins with `OFL` or has `licence` in it:
`uv run kit design take https://raw.githubusercontent.com/google/fonts/main/ofl/playfairdisplay/OFL.txt --as OFL-PlayfairDisplay.txt`,
with the font's name in small letters and without spaces. (A few of Google's are under `apache/` in place of `ofl/`, with a `LICENSE.txt`.)

## The first talk

A church does not know what a design language is, and does not need to. Ask what a pastor
can answer, a question or two at a time, and listen for what they care about. Write down
what they say, in their words, as you go:

```sh
uv run kit design remark "Nothing flashy. People should be able to read it from the back." --by "the pastor"
```

What to find out:

- **What they have already.** "Could you send me a bulletin you were happy with, a photo of the screen on a Sunday, your logo, and a sermon picture you liked?" What exists is worth more than any description. Bring the files in (`uv run kit design take`), and look at them before you ask anything else. When a file is not what the church said it was (a "photograph" that is a painting, a logo that is somebody else's), say so before anything is made from it, and write the doubt beside its source.
- **How it should feel.** "If a visitor saw only this, what should they think of the church?" And its opposite: "Is there anything you have seen at another church that you would not want?"
- **The colors and the letters.** "Do you have colors you always use? On the sign, the website, the letterhead?" If they do not know the names of fonts, the files they sent will say.
- **The art on the sermon's card.** What have they liked, and why? Is there anything they would not want shown? Churches differ on this for reasons of conviction, so ask, and do not decide it.
- **The room.** "What are the slides shown on, and who works it on a Sunday? How far away is the back row?" A projector in a bright room needs strong contrast and large type. Ask what program shows them ("Slides", below).
- **The paper.** "What paper does the bulletin go on, who prints it, and does it fold?"
- **Who says yes.** "Who should I show a design to, and who each week's card?"

Then show, do not describe. Put the church's colors and fonts in `design/design.toml` first, so that everything is
drawn as it would look for this church. `uv run kit design starts` lists the kit's starting points: each is a whole look, a
card, slides and a bulletin, and they differ in how things are laid out and not only in color.

```sh
uv run kit design show card --from classic       # a starting point, in the church's colours
uv run kit design start --from classic           # take its slides and its bulletin, which code fills
```

### The card: end the talk with a few sketches

The card is made new each week, so nobody has to settle on one. A sketch or a few give the two of you something to talk over.

```sh
uv run kit design sketch arch --from classic     # or --from blank, or from another starting point
uv run kit design show card --sketch arch        # draw it, and hear what is wrong
```

Its art is yours to draw in the sketch's own file, or to bring in ([Each week's art](#each-weeks-art)). Change each until you would be glad to see it on their page, and show the person
all of them side by side. What they say of one ("yes, but not that green") is worth more than the choice itself. Keep each that they like, in their words:

```sh
uv run kit design keep --sketch arch --by "the pastor" --note "Like the front of our hymn book."
```

Those are the first of the church's collection. A sketch can be made, shown and kept in the same way at any time later.

### Write it down

`design/language.md` is where you keep what you and the church have agreed. The next talk, and another agent, begin from what is written there, and it goes into every job that makes
something in the church's look. Write it in whatever form serves you both. What a person said stays in their own words. No heading in it means anything to the kit, but for "What the church said",
under which `uv run kit design remark` adds.

**An older file** may have the headings that the kit put there before 0.8.4, such as "Settled" and "Each week's picture". Nothing needs them, and the kit changes nothing in the file. Where they turned
a conversation into a list of rules, write it again by hand as you understand it now, and leave what a person said as they said it.

## Designing an item

What follows is the same for a sketch, for a week's own card, and for a design that code fills.

What each item has to do is the same for every church, and says nothing of style.
`kit/design/items/` has each in full.

| Item | Must show | May show | Never |
| --- | --- | --- | --- |
| **card** (1920 by 1080, also seen 320 wide) | The sermon's title. Its passage and its speaker, when it has them. | Date, series, the church's name and mark, a picture behind. | A label for a piece that is not there ("with", and no speaker). Words of Scripture. Any word not in the data or approved. |
| **slides** (1920 by 1080 each, or larger) | Every sung line, each time it is sung, never cut. What all say together, marked off from what one says. Readings, if the church shows them. Whose each song is, once. The sermon's title. | An opening slide, the song's title and verse, the mark, a picture or color behind. | Notes for those who serve. Words off the screen or over each other. |
| **bulletin** (the church's paper) | The church, the service, the day. Every line of the order the church prints, in order. What all say together, whole. The songs' words, if the church prints them. Pages that fold. | Readings' words, who serves, the church's standing words, room for notes. | Notes for those who serve. Words nearer the edge than a printer prints. |

A card and slides are templates in [Typst](https://typst.app/docs), 1920 by 1080, where
one point is one pixel. A template begins with `#import "/kit.typ": *`, which gives it:

| Name | What it is |
| --- | --- |
| `sermon` | A card's sermon: `title`, `passage`, `speaker`, `day`, `date`, and `series` for a church that keeps a piece of its own called `custom-series` ([Build your own](custom.md#a-piece-of-sermon-data)). A piece that is not there is empty. |
| `church` | `name`, `location`, `url`. |
| `color("accent")`, `font("display")` | A color and a font of the church's, by its name in `design.toml`. `color` is for lines and shapes. |
| `ink("muted")` | A color **for words**: the church's own where it can be read on its ground, and the nearest to it that can where it cannot. |
| `color(NAME, on: ground)`, `ink(NAME, on: ground)` | The same for what the thing stands on: `"light"`, `"dark"`, or a color. See "Light and dark". |
| `contrast(one, other)`, `is-dark(colour)` | How far two colors stand apart (words need 4.5), and whether a color is a dark ground. |
| `art`, `logo` | The card's picture and the church's logo, for `image()`, or `none`. Any other picture of the design is read from where it is kept: `image("/design/art/texture.png")`. |
| `has(value)` | Whether a piece is there. What is not there is left off, with its label and the room it took. |
| `screen(fill:, body)` | The page: a card, or a slide. |
| `fit(width:, height:, sizes:, draw)` | The largest of the sizes at which what `draw` sets fits the box. For a title that is two words one week and twenty the next. |
| `deck(room:, words:, draw:)` | The whole deck of slides. The template gives the room the words have, how words are set, and the slide round them; the kit decides what goes on each slide by measuring: a verse stays on one slide when it fits, a line is never cut, a reading goes verse by verse. |

### Light and dark

Set words with `ink(...)` and draw lines and shapes with `color(...)`, and tell both what they stand on. Then one word
turns a card from light to dark, in the church's own colors, and every word on it can still be read:

```typ
#import "/kit.typ": *
#let ground = color("bg", on: "light")      // the same card, dark: color("bg", on: "dark")
#show: screen.with(fill: ground)
#place(left + horizon, dx: 140pt, block(width: 1500pt, {
  set text(font: font("body"), size: 44pt, fill: ink("muted", on: ground))
  if has(sermon.passage) { block(text(fill: ink("accent", on: ground), sermon.passage)) }
  text(size: 130pt, font: font("display"), fill: ink("text", on: ground), sermon.title)
  block(rect(width: 160pt, height: 6pt, fill: color("accent", on: ground)))
  if has(sermon.speaker) { block(sermon.speaker) }
}))
```

`ground` may be any color, the church's `band` or one of a template's own: on a dark one the names come from `[colors.dark]`,
on a light one from `[colors]`. `ink` then moves a color towards black or white only as far as it has to, so a fixed color
typed into a template is hardly ever needed, and a color changed in `design.toml` changes everywhere.
Over a picture nobody knows the ground beforehand: put a wash or a panel under the words, and name its color. The colors can be read whole as `design.colors` and `design.colors.dark`.

Read the templates the starting point gave you before you change them; they are short and
every part says what it is for. The bulletin is designed with settings first and templates
after: [Make a bulletin](bulletin.md).

**Look at your pictures.** `show` says where it saved each one: a sketch, or this week's card; or, for a design that code fills, a picture of every sample week
and one sheet of them all in `work/design/ITEM/`, and a card also 320 pixels wide in `as-in-a-list/`, as a list of sermons shows it. Open them. Passing the checks means only that the words are
there and can be read; it does not mean the design is any good. Before you show a person
anything, ask of each picture:

- Is it what you and the church talked about?
- Does the long title look meant, or squeezed? Does the sermon with no speaker and no passage look finished, or like something is missing?
- At 320 pixels wide, as in a list of sermons, can the title still be read?
- Is anything there only because the template had it?
- For a bulletin: is any page empty, or nothing but lines to write on? `show` notes it. Look at the church's shortest week and settle it now ([Make a bulletin](bulletin.md#when-pages-come-out-empty)), not when the printed sheets come back.
- Is it what the church asked for? A starting point may be just that.

Change it and look again. Show a person only what you would be glad to see on the
church's own page.

### What the kit checks

Each of these is checked on every sample week, and again on every real week before
anything is used. A program can find them; none of them needs taste.

| The check | What it catches |
| --- | --- |
| Every word of the week is there, spelled as given | A title cut off, a verse dropped, a line of a song lost between two slides. |
| No word is there that the week did not give | A label left standing when its piece is missing ("Speaker:" with no speaker); words of the template's own that nobody approved. |
| Words can be read against what is behind them | Contrast measured round every word, on the picture as drawn, picture and all. |
| Words can be read wherever their kind may stand | Where the background is drawn or pictured and not one color: each kind of words (a color and a size) is measured over the brightest and the darkest part of everywhere words of that kind stand on that background, in any sample. A verse's number may miss the bright patch this week and land on it the next. A card is drawn over a white picture and a black one as well. This is checked when the design is shown and approved. |
| Words are drawn as they are read | A title cut by a box that clips, words shrunk or squeezed by a `scale`, words upside down or mirrored. The size measured is the size drawn. |
| Words keep clear of the edges and of each other | Text off the page, or one line set over another. |
| No word is smaller than the item's least size | A title shrunk to fit until nobody can read it from the back. |
| Every letter is in the font | A name with an accent drawn as an empty box. |
| The size of the page, and of a slide | A card that is not 1920 by 1080. |

The least sizes and distances are in `kit/design/items/` and are said with each fault.
The sample weeks are made to be awkward: a very long title, no speaker, no passage, no
picture, names with letters English does not have, a song with a long line, a reading of
one verse and one of thirty.

A fault names the sample, the word and the place. Mend the template; do not hide the
word. `--sample NAME` draws one sample alone, which is quicker while one thing is being put right.
Where rows of large type are reported as drawn over each other, look at the leading: `par(leading: ...)`
in `em` is measured by the text size where it is set, and not by the larger size of the words inside it. When two things cannot both be had (a title that must be large, and a title of
twenty words), say so to the person and let them choose.

**A line that runs through words is noted, and is no fault.** On a card, `show` measures the lines and shapes that the template draws, and says
which words one runs through or touches: a ring through the date, a frame against the title. The words can still be read, and now and then it is meant, so
nothing is refused. Unless it is meant, move one of them. **What is inside a picture is not measured:** a program cannot
tell a branch in a painting from a line that spoils a title. Look for that yourself, at full size, on every card.

**So are two lines that nearly touch,** such as a passage right under the tail of a title's y. On a card, the room between a line and one of another size or font under it is measured
from ink to ink. Typst measures the room under a block from the line its letters stand on, so a tail takes from it: "Grace" has room where "Joy" has none. Try each arrangement with
a title that has a tail, and with a long one.

### The words of the template's own

A design may have words that are in no week's data: "Sermon", "Welcome", the church's
motto. `show` lists them. They are approved with the design, and after that the template
may draw those words and no others. So a template cannot begin to say something nobody
agreed to.

## Made new each week

This is how the card is made unless the church chooses otherwise. **The card is yours to make, with the church.** It may want every week different, or one design that stays, or a script
that draws it the same each week. All of these are fine, and it comes from talking with its people. Where you are not sure what they want, ask.

**What you have to work from is the church's words and its collection.** Every card that a person said yes to joins the collection by itself at that yes, with what drew it, its picture and
where that is from, and what the person said. The yes is the one at the pause that the flow puts after the card and that asks about it; a yes to the cut is no yes to the card. No member of
it is *the* design, and nothing in it is locked.

### A week, step by step

`uv run kit do SERMON STEP` writes you the job, with `language.md` in it and one picture of the collection: the newest cards and some of the others, so that sixty can still be seen at a glance.

```sh
uv run kit design show card                                            # the collection: the picture, and a list with what was said of each
uv run kit design week card SERMON --from 2027-01-03-grace             # begin from one of it
uv run kit design week card SERMON --from blank                        # or from nothing: the church's colours, fonts and mark at hand
uv run kit design week card SERMON --from modern                       # or from one of the kit's starting points
uv run kit design show card --week SERMON                              # draw it, and hear what is wrong
```

The week's own file is in `work/SERMON/design/card/`, yours to change. `--again` begins it afresh and keeps the other aside. Then:

- **Make it.** What you begin from is only where you begin. Make its [art](#each-weeks-art).
- **See it beside what it was begun from and the last few.** `show --week` puts them in one picture, and marks the one it was begun from.
- **Mend what a check refuses.** Nothing is put in its place: the step stops and says what is wrong, `uv run kit next` says that the card waits, and the flow goes no further without it.
- **Ask for the yes.** Send the card, and the picture of it beside the others. The yes is to this week's card, and there is no other. Record it with what they said: `uv run kit pass SERMON STEP --by "the pastor" --note "..."`.

The checks never ask whether a card is like another, and nothing says so.

**A card that a script of yours draws.** The script can write the card's own file (`card.typ` in the week's folder), and the card is then checked as any is. Or it draws the whole card, words and all, and you hand in
the finished picture:

```sh
uv run kit design picture card.png --for 2027-01-03-grace --whole --is made --from "custom/tools/our-card, our script"
```

It is 1920 by 1080, or larger in the same shape. The kit cannot read the words in a picture. So it checks nothing on it, says so to the person who approves, and takes it as the week's card. At its yes it joins the collection as a
picture alone, with where it is from. `--option 2` hands in the second.

**More than one to choose from.** With `options = 2` or `3` under `[card]`, begin the second with `--option 2`. The first is the sermon's until the person chooses. When they choose
another, make it the sermon's, and then record the yes: `uv run kit set SERMON picture PATH`, with the option's own file, which `uv run kit next` names. To choose one of the options is to answer the question, so it is not asked again. The one they chose joins the collection, and no other, unless the person
asks for it: `uv run kit design keep SERMON --option 2 --by "the pastor"`. A picture of the person's own, sent in place of yours, joins as a picture alone.

**A card made again after its yes** takes the place of the first in the collection once it has a yes of its own. The first is kept in `design/dropped/`. Where the
flow was finished already, no pause asks again: get the yes, and record it with `uv run kit design keep SERMON --by "the pastor"`.

**Taking one out.** `uv run kit design drop collection/card/NAME`, when the church no longer wants it to be learned from. It is kept in `design/dropped/`. Nothing else does, but another card of the same sermon that has its yes.

`uv run kit design show card` says of each what it is: the card of a sermon that a person said yes to, a sketch somebody liked, or something the church had before 0.8.3, with the yes it had then or none.

A card in the collection that is **a picture alone** (one from before 0.8.3, a person's own, or one whose files are on another machine) shows what the church chose, and has nothing to begin from.

### To try a card with no recording

- **For no sermon:** a sketch. `uv run kit design sketch NAME --from WHAT` is drawn over the church's newest sermon, or a made-up one.
- **For a real week that is early,** or for the whole step from its job to its yes: a flow that begins with the tool `plan`, such as the example `sunday`, begins a sermon at its date. A flow that begins from a
  recording cannot. `cp flows/examples/sunday.toml flows/sunday.toml`, then `uv run kit start sunday --date 2027-01-03 --title "..." --passage "..." --speaker "..."`, and `uv run kit do 2027-01-03 slide`
  ([Early in the week](early-in-the-week.md)). For a made-up sermon do this in a copy of the folder with no remote (`git remote remove origin` in the copy), so that none of it can be sent, and throw the copy away.

## Designed once: the yes, and the lock

This is for an item that code fills: the slides, the bulletin, and the card of a church that chose so.

```sh
uv run kit design start slides       # where there is none yet: put the template in design/templates/ to change
uv run kit design show slides        # draw it over every sample week; say what is wrong
```

Show the person the sheet (`work/design/ITEM/all.png`; `all-1.png`, `all-2.png` when there are many) and at least one of their own past
weeks, which `show` draws beside the made-up ones. Say what you would point out yourself.
When they say yes:

```sh
uv run kit design approve slides --by "the pastor" --note "Likes the gold line."
```

Never approve on your own word. The lock in `design/approved/` keeps what was approved:
the files of the design, the words of its own, the samples it was drawn over and a small
copy of each picture. From then on, each week:

- **Nothing changed:** the design is filled and used. No question is asked.
- **A file of the design changed, and the pictures are the same** (a remark in the template, a tidier line): the yes holds.
- **The pictures changed:** the yes does not hold, and the plain one is used until a person has seen the new one. `uv run kit next` and `uv run kit check` say so, with the command that shows it.
- **Only the kit changed** (an update): the yes holds as long as the pictures look alike to the eye. An update never asks a church to approve its own design again for nothing.

### When a week does not fit

A real week can be more awkward than any sample: a title of thirty words, a hymn with a
line that cannot fit the room. The kit finds out as soon as the week's words are known,
not when the item is made: `uv run kit next` carries a `tell` line then, days before
Sunday, saying which word does not fit. What is foreseen so is the words: one missing, cut,
off the page or too small, and for a card everything. Whether the words of a slide can be
read against a background that changes behind them is measured when the design is made
("What the kit checks"), and again when the slides are. That week the plain one is made in its place, it
is checked like any other, and the approval says in so many words which one the person
is looking at: the church's design, or the kit's plain one and why.

Tell the church when it happens, in a sentence. Then mend the design so that the next such
week fits, show it over that very week (`uv run kit design show slides --week SERVICE`), and
ask for a new yes. Until it is given, `show --week` saves that week twice: as it goes out now, and in the
church's design that waits for its yes.

**When the step stops, and says that the program that draws (or prints the bulletin) stopped twice, or could not begin,** the machine was too busy to draw. Where it had no thread to spare, the kit says how many are in use, if it can tell: other programs have them, and the kit asks for one. That says nothing of the
week or the design, so no plain one is made in its place. Wait until the machine has less to do, and run `uv run kit go` again. Change nothing in
the design, and ask nobody for a new yes. If it goes on, see what else is running on the machine, or tell the person.

## A remark, a month later

"The title is too small." What a person says about the look, whenever they say it, is
the best thing you will ever be given. The same day:

1. **Write it down, in their words:** `uv run kit design remark "The title is too small." --by "the pastor" --about card`. It goes to the top of "What the church said" in `language.md`, which every week's job has in it.
   Keep only what they mean to stand. What was said on the way to one card ("a little to the left", "try it darker") is for that card alone. Your own words, or those of somebody who passed it on, are never the church's. Where you are not sure, ask: "Shall I keep this for the next ones?" The same holds for `--note` with a yes: it is kept with the design as what they said.
2. **Act on it.** For what is made new each week, that is all: the next card is made with those words before you. When the remark is against a card of the collection ("never like that one again"), take that one out. For what code fills, change the design, show it, and ask for its yes again; until then the plain one is used, so do this before the week's work and not during it.
3. **Look at the other items.** If the title is too small on the card, look at the slides.


## Which way, for each item

```sh
uv run kit design way card weekly       # made new each week by the agent
uv run kit design way card template     # designed once, and filled by code
```

**Made new each week,** an item is yours to make, and a person looks at it and says yes every week. **Designed once,** it has one design with one
yes and a lock, and code fills it with nobody looking.

| | Made new each week | Designed once |
| --- | --- | --- |
| Who makes it | You, as a job the kit writes (`uv run kit do`). | Code. It takes seconds and costs nothing. |
| A person's yes | Each week, at the flow's pause. | Once, to the design. |
| Suits | A card with a picture of its own each week; a bulletin for a church that has each one made. | A church that wants one design to stay, or has nobody to look each week. |
| When a check finds a fault | It is refused, and you mend it. | The kit's plain one goes out, and the church is told. |

Recommend, and let the church choose ("Where more than one way can do a job", in `AGENTS.md`).

A church goes over from the one to the other at any time. From its collection to one design: `uv run kit design way card template`, then `uv run kit design start card --from NAME`
with one of the collection, then show it and get its yes. The other way, the design it had joins the collection.

One step of a flow can be held to code whatever the church chose, with `with = { way = "template" }`: for a flow that brings
in two hundred old sermons, where nobody will look at each card. That step fills the design in `design/templates/`, which then has a yes and a lock; without one it makes the kit's plain card.

<a id="each-weeks-picture"></a>
## Each week's art

The art on a card is yours to make, in the way you and the church have come to. Two things about it concern the kit.

**What you draw in the card's own file** needs nothing more. It is a template in Typst, which draws lines, curves, shapes and fills
([its page on drawing](https://typst.app/docs/reference/visualize/)), and the checks see it: a line drawn through words is noted, and words that cannot be read over a shape are a fault.

```typ
#let gold = 4pt + color("accent", on: ground)
#place(top + left, dx: 1180pt, dy: 300pt, {
  place(circle(radius: 210pt, stroke: gold))
  place(dx: 210pt, dy: 420pt, line(end: (0pt, 200pt), stroke: gold))
})
```

**A file is brought in,** whatever made it: your own picture-making, somebody's photograph, a painting that is free to use.

```sh
uv run kit design picture harbour.jpg --for 2027-01-03-grace --is made --from "what made it, and from what words"
uv run kit design picture harbour.jpg --for 2027-01-03-grace --is found \
    --from "https://example.org/photo/123, by A. Photographer" --licence "CC0"
uv run kit design show card --week 2027-01-03-grace
```

`--is ours` is for the church's own. The template then draws it as `art`. `picture` writes where it is from in `design/pictures.md`, and refuses one that is too
small, the wrong shape or partly see-through. The card is checked with it as any is: the words must be readable over the
picture itself, measured round every word. When that fails, darken or lighten what is behind them, or move the words.

No program here can see what is in a picture. So look, and then the person does at approval:

- **Words in it.** A picture that was made often has letters in it, half-formed. Look for them at full size.
- **What it shows.** Whether it suits the passage, and whether it shows anything the church does not want shown.

What the person says about it is written down (`remark`), and the next job has it.

## Slides

The slides for a service are drawn as pictures, one for each slide, 1920 by 1080 or larger
(`size` under `[slides]`: 1080, 1440 or 2160). The flow's step leaves, in its own folder under
`work/service/SERVICE/` (the kit says where as it makes them):

| File | For |
| --- | --- |
| `pictures/001.png`, `002.png`, ... | Any program that shows pictures: ProPresenter, OpenLP, EasyWorship, a folder on a television. |
| `pictures.zip` | The same, as one file to send. |
| `presentation.pdf` | A PDF, one slide to a page. |
| `presentation.pptx` | PowerPoint, Keynote, Google Slides. Each slide holds its picture; the words are in the slide's notes, to search and to read from. |

`hand_on` in `config/make-presentation.toml` says which one is the one handed on
(`powerpoint`, `pdf` or `pictures`).

**How full a slide is, is for the person who says yes.** A verse of eight lines on one slide
passes every check: nothing is cut, and every word is as large as the least the kit asks.
Whether eight lines can be read from the back row of this room, no program knows. So
`uv run kit design show slides` names it, and `approve` says it again: how many rows the
fullest slide has, and how tall its words are as a share of the screen. Say that sentence to
the person, with the picture of that slide, and ask about the room. Fewer rows to a slide is
a larger size or less room for the words in the template (`deck(room: ...)`).

**Say this to whoever works the slides:** they are pictures, so a word cannot be mended
on the screen. It is mended where the words are kept (`uv run kit set`, or by asking you),
and the slides are made again in seconds, the same for every service after. A typing
mistake in a song is then gone from every week, not only this one. If the person at the
desk needs to change words on a Sunday morning with nobody to ask, tell the church
plainly that this way of making slides does not give them that, and let it choose.

## What nothing here does

- It does not judge whether a design is good. The checks find what is broken; you and the church decide what is good.
- It does not read a picture. Words inside a picture, and what a picture shows, are for eyes.
- It does not make the website's pages from these templates. The website shares the colors, the fonts and the logo.
- It does not write the words. A card shows the sermon's own details and a bulletin the service's own lines, spelled as they were given.

## Traps

- **Approving what you only checked.** No faults is not a design. Look at the pictures.
- **A design tried on one tidy week.** `show` draws the awkward ones for a reason: look at the long title and the missing speaker first.
- **Changing a design that code fills during the week's work.** The yes no longer holds, and the plain one goes out until somebody has looked. Change it, show it and have it approved first.
- **A picture nobody can account for.** If you cannot say where it is from and what allows its use, it does not go on the card.
- **A remark that stays in the chat.** If it is not in `language.md`, next week's agent never heard it.
