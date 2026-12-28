# Your church's look

> "Can everything match? The bulletin and the slides look like they're from two different churches."

They can. Set your colors, fonts and logo once, and ChurchKit uses them for your sermon artwork, slides, bulletins, clips
and website. In this guide, the artwork for a sermon is called its **card**.

![Six starting points: a card, two slides and two pages of the bulletin of each, with the same made-up week](pictures/design-starts.png)

## What to say to your agent

> Make our sermon graphics, slides and bulletin look like our church. Here's our logo, our website, a bulletin we were happy with, and
> a sermon graphic I liked. Ask me what you need to know, and show me pictures.

You don't need to know any design words. Send what you already have, and say what you like and don't like about what you're shown. You can begin from
one of the six looks above, or from nothing.

Later on, just say it when something bothers you:

> The title is too small. My mother can't read it from the back.

> I don't want pictures of people on the sermon graphic.

The agent writes down what you said, so it still holds next month.

**You have one choice to make.** Your agent can make something **new each week**, and you approve each one. Or you can approve **one
design**, and ChurchKit uses it every week. To start with, you get new sermon artwork each week, and one design for your slides and bulletins.

---

## For the agent

The rest of this page is for the agent that designs with a church. The church's look is in one folder, `design/`, and everything ChurchKit makes uses it.
**Work out how things should look with the church, and make the designs yourself.** ChurchKit gives you the tools: a way
to draw, checks that people can read the words, a place to keep what was approved, and a lock
for designs that code fills in. It has no opinion about a church's taste. A church might want a hundred
different cards, or one that your own script draws the same way every week.

The starting points in the picture above are examples that come with ChurchKit. Start from one, or just use it if the church likes it as it is.

To draw anything, you need `uv sync --extra services`, plus any other extra this computer
uses.

## How it works, in six lines

1. The church's look is in `design/`: its colors and fonts, and what you and the church have agreed on, in words.
2. **You design, and ChurchKit checks.** It draws what you made, saves every picture, and reports problems a program can find, such as a missing word or words that are hard to read. You decide whether it looks good, and then the church does.
3. There are two ways to make an item, and the church chooses one for each.
4. **Made new each week, by you.** The sermon's card works this way unless the church changes it. You make it, art included, using what the church has told you and its **collection**: every card a person has approved. The collection grows by itself. The only approval is the one each week.
5. **Designed once, and filled in by code.** The slides, the bulletin and the website work this way unless the church changes it. A person approves the design once, ChurchKit locks exactly that design, and code fills it in every week without anyone looking. If a week doesn't fit, or nobody has approved the design, ChurchKit makes its own plain version instead and tells the church why.
6. Both kinds go through the same checks, every week.

## The folder

| In `design/` | What it is |
| --- | --- |
| `design.toml` | The colors and fonts by name, the logo, and how each item is made. Programs read this. |
| `language.md` | Where you write down what you and the church have agreed about how things look, in any form that works for you both. It's included in every job. No program reads it. |
| `collection/` | What the church has approved, for items that are made new each week. `collection/card/NAME/` has a card as it was drawn, the file that drew it, its picture, and who approved it. ChurchKit writes this. |
| `templates/slides.typ`, `templates/card.typ` | The design of an item that code fills in. If it isn't there, ChurchKit uses its own plain one. |
| `bulletin.toml`, `bulletin/` | The bulletin's design: what's different from the ChurchKit design it is `like`, plus your own templates and stylesheet ([Make a bulletin](bulletin.md)). |
| `website/` | The website's own files: its logo and icons, a stylesheet, and templates ([Making it look like your church](../tools/make-website/docs/look.md)). |
| `fonts/`, `art/` | Font files, and pictures a design uses every week: the logo, a texture, a photo of the building. |
| `pictures.md` | Where every picture came from, and why the church is allowed to use it. ChurchKit writes this. |
| `approved/` | The lock for each design that code fills in: what a person approved. ChurchKit writes this. Never edit it. |

Use ChurchKit's commands to add and remove files, so there's a record of where each font and picture came
from. `uv run kit design take FILE-OR-ADDRESS` adds one (with `--from` and
`--licence` for a picture, and `--trim` to cut off a frame or border). `uv run kit design drop FILE` removes one, and keeps it
in `design/dropped/`. `uv run kit design status` shows where each item stands.

```toml
# design/design.toml
logo = "mark.png"          # in design/art/

[colors]
bg = "#fbf8f1"             # a page
text = "#1c1b19"           # the words on it
muted = "#6b665c"
accent = "#8a2f2f"         # the church's color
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

The color names are the same ones the website uses, and every item draws with them: `bg`,
`surface`, `text`, `muted`, `line`, `accent`, `accent-soft`, `band`, `band-text`,
`band-muted`, `band-line`, `on-accent`. You can add your own names for your templates (`card-navy = "#1b2a49"`,
and then `color("card-navy")`). The website ignores those. If a name is very close to one of ChurchKit's, `uv run kit check` asks
whether it's misspelled.

**Dark backgrounds.** Under `[colors.dark]`, the same names set the church's colors on a dark background. The website uses them in
dark mode, and a card or slide can use them too. A gold that looks right on paper is too dim on black, so most churches need a
lighter one here. If you leave a name out, ChurchKit uses its own dark value for page colors such as `bg` and `text`. The accent, the band colors and any names you added stay the church's. If the church's page is already dark, all its colors stay. "Light and dark", below, shows how a template asks for them.

```toml
[colors.dark]
bg = "#12161c"
text = "#f1ebdf"
muted = "#a29b8c"
accent = "#d9a441"         # the church's color, light enough to read on the dark
```

**The website only shares** the colors, the fonts and the logo. It has its own templates and stylesheet for the layout,
because a web page has to work on a phone and with a screen reader, so it can't be drawn like a slide. Its part of `design.toml`
is `[website]`.

**Fonts.** ChurchKit can only draw with fonts it has the files for. It comes with EB Garamond (a serif, like in a book), Figtree (a clean sans), and two
for posters: Bebas Neue (tall, narrow capitals) and Anton (the same, but heavy). `uv run kit design fonts` lists the fonts you have, by the name a
template uses. If the church's website loads a font from the web, it isn't on this computer until
its files are in `design/fonts/`. Until then, ChurchKit uses its own font and tells you. Add
a font with `uv run kit design take`, if its license allows it (Google Fonts do).

Google Fonts often come as one file for every weight (a variable font, with
`[wght]` in its name). ChurchKit can only draw the regular weight from a file like that, so add a
separate file for each weight. `curl "https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400"`,
with your font's name in it, prints the addresses of the regular, bold and italic files.
Take each one with `--as`, such as `--as PlayfairDisplay-Bold.ttf`. Or do it by hand: the download
from fonts.google.com often has them in a folder called `static/`.

Keep the font's license next to it, with a name that starts with `OFL` or has `license` in it:
`uv run kit design take https://raw.githubusercontent.com/google/fonts/main/ofl/playfairdisplay/OFL.txt --as OFL-PlayfairDisplay.txt`,
with the font's name in lower case and no spaces. (A few Google fonts are under `apache/` instead of `ofl/`, with a `LICENSE.txt`.)

## The first talk

The church doesn't know what a design language is, and doesn't need to. Ask questions a pastor
can answer, one or two at a time, and listen for what they care about. Write down
what they say, in their words, as you go:

```sh
uv run kit design remark "Nothing flashy. People should be able to read it from the back." --by "the pastor"
```

Find out:

- **What they already have.** "Could you send me a bulletin you were happy with, a photo of the screen on a Sunday, your logo, and a sermon picture you liked?" Real examples tell you more than any description. Add the files (`uv run kit design take`), and look at them before you ask anything else. If a file isn't what the church said it was (a "photograph" that's really a painting, or someone else's logo), say so before you make anything from it, and write your doubt next to its source.
- **How it should feel.** "If a visitor only saw this, what should they think of your church?" And the opposite: "Is there anything you've seen at another church that you wouldn't want?"
- **Colors and fonts.** "Do you have colors you always use? On the sign, the website, the letterhead?" If they don't know the names of their fonts, look at the files they sent.
- **The art on the sermon's card.** What have they liked, and why? Is there anything they wouldn't want shown? Churches differ on this as a matter of conviction, so ask. Don't decide it for them.
- **The room.** "What do you show the slides on, and who runs them on Sunday? How far away is the back row?" A projector in a bright room needs strong contrast and large type. Ask which program shows them ("Slides", below).
- **The paper.** "What paper do you print the bulletin on, who prints it, and does it fold?"
- **Who approves things.** "Who should I show a design to? And who should see each week's card?"

Then show them something instead of describing it. Put the church's colors and fonts in `design/design.toml` first, so
everything you draw looks like this church. `uv run kit design starts` lists the starting points. Each one is a whole look, with a
card, slides and a bulletin. They have different layouts, not just different colors.

```sh
uv run kit design show card --from classic       # a starting point, in the church's colors
uv run kit design start --from classic           # take its slides and its bulletin, which code fills
```

### The card: end the talk with a few sketches

You make a new card each week, so nobody has to settle on one. A sketch or two gives you both something to talk about.

```sh
uv run kit design sketch arch --from classic     # or --from blank, or from another starting point
uv run kit design show card --sketch arch        # draw it, and hear what is wrong
```

Draw the art in the sketch's own file, or add a picture ([Each week's art](#each-weeks-art)). Keep changing each one until you'd be glad to see it on their page. Then show the person
all of them side by side. What they say about one ("yes, but not that green") helps more than which one they pick. Keep each one they like, with their own words:

```sh
uv run kit design keep --sketch arch --by "the pastor" --note "Like the front of our hymn book."
```

Those are the first cards in the church's collection. You can make, show and keep a sketch the same way at any time.

### Write it down

Write what you and the church have agreed on in `design/language.md`. The next talk starts from there, and so does the next agent. It's included in every job that makes
something in the church's look. Use any form that works for you both. Keep what people said in their own words. ChurchKit ignores the headings in it, except "What the church said".
That's where `uv run kit design remark` adds to it.

**An older file** may have headings ChurchKit put there before 0.8.4, such as "Settled" and "Each week's picture". Nothing needs them, and ChurchKit doesn't change the file. If they turned
a conversation into a list of rules, rewrite it by hand the way you understand it now, but leave people's own words as they said them.

## Designing an item

This part is the same for a sketch, a week's own card, and a design that code fills in.

What each item has to show is the same for every church, and has nothing to do with style.
`kit/design/items/` has the full list for each.

| Item | Must show | May show | Never |
| --- | --- | --- | --- |
| **card** (1920 by 1080, also seen 320 wide) | The sermon's title. Its passage and speaker, if it has them. | Date, series, the church's name and logo, a picture in the background. | A label for something that's missing ("with", and no speaker). Words of Scripture. Any word that isn't in the data or approved. |
| **slides** (1920 by 1080 each, or larger) | Every line that's sung, each time it's sung, never cut off. What everyone says together, set apart from what one person says. Readings, if the church shows them. Each song's credits, once: who wrote it, its copyright and the license number. The sermon's title. | An opening slide, the song's title and verse number, the logo, a picture or color in the background. | Notes for the people serving. Words that run off the screen or overlap. |
| **bulletin** (the church's paper size) | The church, the service, the day. Every line of the order of service that the church prints, in order. Everything that's said together, in full. The song lyrics, if the church prints them. Pages that fold. | The words of the readings, who's serving, the church's standard text, room for notes. | Notes for the people serving. Words closer to the edge than a printer can print. |

Cards and slides are templates in [Typst](https://typst.app/docs), 1920 by 1080, where
one point is one pixel. Every template starts with `#import "/kit.typ": *`, which gives you:

| Name | What it is |
| --- | --- |
| `sermon` | The card's sermon: `title`, `passage`, `speaker`, `day`, `date`, and `series`, if the church has its own piece called `custom-series` ([Build your own](custom.md#a-piece-of-sermon-data)). Anything that's missing is empty. |
| `church` | `name`, `location`, `url`. |
| `color("accent")`, `font("display")` | One of the church's colors or fonts, by its name in `design.toml`. Use `color` for lines and shapes. |
| `ink("muted")` | A color **for words**. You get the church's own color if it's readable on its background, or the closest one that is. |
| `color(NAME, on: ground)`, `ink(NAME, on: ground)` | The same, for a certain background: `"light"`, `"dark"`, or a color. See "Light and dark". |
| `contrast(one, other)`, `is-dark(colour)` | How much two colors contrast (words need 4.5), and whether a color is a dark background. |
| `art`, `logo` | The card's picture and the church's logo, for `image()`, or `none`. For any other picture in the design, use its path: `image("/design/art/texture.png")`. |
| `has(value)` | Whether something is there. If it isn't, leave it out, along with its label and its space. |
| `screen(fill:, body)` | The page: a card, or one slide. |
| `fit(width:, height:, sizes:, draw)` | Uses the largest of the sizes that makes `draw` fit the box. Good for a title that's two words one week and twenty the next. |
| `deck(room:, words:, draw:)` | The whole set of slides. The template sets how much room the words have, how they look, and the slide around them. ChurchKit measures and decides what goes on each slide. It keeps a verse on one slide if it fits, never cuts a line, and shows readings verse by verse. |

### Light and dark

Use `ink(...)` for words and `color(...)` for lines and shapes, and tell both what background they're on. Then you can change one word
to turn a card from light to dark, in the church's own colors, and people can still read everything:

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

`ground` can be any color, such as the church's `band` or one of the template's own. If it's dark, the colors come from `[colors.dark]`.
If it's light, they come from `[colors]`. Then `ink` moves a color toward black or white, but only as far as it has to. So you hardly ever need to type a fixed color
into a template, and when you change a color in `design.toml`, it changes everywhere.
With a picture, nobody knows the background color ahead of time. Put a tint or a panel under the words, and give that color. You can get all the colors at once as `design.colors` and `design.colors.dark`.

Read the templates in the starting point before you change them. They're short, and
every part explains what it's for. For the bulletin, start with its settings and change templates
after that: [Make a bulletin](bulletin.md).

**Look at your pictures.** `show` tells you where it saved each one. For a sketch or this week's card, that's one picture. For a design that code fills in, you get a picture of every sample week
and a sheet with all of them, in `work/design/ITEM/`. A card is also saved 320 pixels wide in `as-in-a-list/`, the way a list of sermons shows it. Open them. Passing the checks only means the words are
there and people can read them. It doesn't mean the design is any good. Before you show anything to a person,
ask yourself about each picture:

- Is it what you and the church talked about?
- Does the long title look planned, or squeezed in? Does the sermon with no speaker or passage look finished, or like something's missing?
- Can you still read the title at 320 pixels wide, as in a list of sermons?
- Is anything there only because the template had it?
- For a bulletin: is any page empty, or nothing but lines to write on? `show` points that out. Look at the church's shortest week and fix it now ([Make a bulletin](bulletin.md#when-pages-come-out-empty)), not when the printed copies come back.
- Is it what the church asked for? A starting point might be exactly that.

Change it and look again. Only show a person what you'd be glad to see on the
church's own page.

### What the kit checks

ChurchKit runs these checks on every sample week, and again on every real week before
it uses anything. A program can check all of these, and none of them is a matter of taste.

| The check | What it catches |
| --- | --- |
| Every word for the week is there, spelled the way it was given | A title that's cut off, a missing verse, a song line lost between two slides. |
| There are no extra words | A label left behind when its detail is missing ("Speaker:" with no speaker), or words in the template that nobody approved. |
| The words are readable against what's behind them | Low contrast. It's measured around every word on the finished picture, including any photo in the background. |
| Each kind of words is readable anywhere it might land | Backgrounds that are drawn or pictured, not one plain color. Each kind of words (a color and a size) is measured against the brightest and darkest parts of every place it appears on that background, in any sample. A verse number might miss the bright patch this week and land on it next week. A card is also tested over a white picture and a black one. This check runs when the design is shown and approved. |
| Words are drawn the way people read them | A title cut off by a box, words shrunk or squeezed by a `scale`, words upside down or mirrored. ChurchKit measures the size as drawn. |
| Words stay away from the edges and from each other | Text that runs off the page, or one line on top of another. |
| No word is smaller than the smallest size allowed | A title that shrank until nobody can read it from the back. |
| The font has every letter | A name with an accent that shows up as an empty box. |
| The page or slide is the right size | A card that isn't 1920 by 1080. |

The smallest sizes and distances are in `kit/design/items/`, and each fault tells you the one that applies.
The sample weeks are difficult on purpose: a very long title, no speaker, no passage, no
picture, names with letters English doesn't have, a song with a long line, a reading with
one verse and one with thirty.

A fault names the sample, the word and the place. Fix the template. Don't hide the
word. To draw only one sample, which is quicker while you're fixing something, use `--sample NAME`.
If rows of large type are reported as overlapping, check the line spacing. `par(leading: ...)`
in `em` uses the text size where you set it, not the larger size of the words inside. If you can't have both things (a title that has to be large, and a title with
twenty words), tell the person and let them choose.

**A line through words is a note, not a fault.** On a card, `show` measures the lines and shapes your template draws, and tells you
if one runs through or touches any words: a ring through the date, or a frame against the title. People can still read the words, and sometimes you mean it, so
ChurchKit doesn't refuse it. If you didn't mean it, move one of them. **ChurchKit doesn't measure what's inside a picture.** A program can't
tell a branch in a painting from a line that spoils a title. Check for that yourself, at full size, on every card.

**Two lines that nearly touch are also a note,** such as a passage right under the tail of a "y" in the title. On a card, ChurchKit measures the actual gap between a line and one in a different size or font below it,
from ink to ink. Typst measures the space under a block from the line the letters sit on, so a tail uses up some of it: "Grace" has room where "Joy" has none. Try each layout with
a title that has a tail, and with a long one.

### The words of the template's own

A design can have words that aren't in any week's data: "Sermon", "Welcome", the church's
motto. `show` lists them. They're approved along with the design. After that, the template
can draw those words and no others, so it can't start saying something nobody
agreed to.

## Made new each week

The card is made this way unless the church chooses otherwise. **The card is yours to make, together with the church.** They might want every week to be different, one design that stays, or a script
that draws it the same way each week. Any of those is fine. Talk with them to find out, and if you're not sure what they want, ask.

**Work from what the church has said and from its collection.** Every card a person approves joins the collection automatically, along with the file that drew it, its picture and
where that came from, and what the person said. The approval that counts is the pause after the card that asks about it. Approving where the recording was cut doesn't approve the card. No card in
the collection is *the* design, and nothing in it is locked.

### A week, step by step

`uv run kit do SERMON STEP` writes the job for you. It includes `language.md` and one picture of the collection, with the newest cards and some of the others, so you can take in even sixty of them at a glance.

```sh
uv run kit design show card                                            # the collection: the picture, and a list with what was said of each
uv run kit design week card SERMON --from 2027-01-03-grace             # begin from one of it
uv run kit design week card SERMON --from blank                        # or from nothing: the church's colors, fonts and mark at hand
uv run kit design week card SERMON --from modern                       # or from one of the kit's starting points
uv run kit design show card --week SERMON                              # draw it, and hear what is wrong
```

The week's own file is in `work/SERMON/design/card/`, and you can change it freely. `--again` starts it over and sets the old one aside. Then:

- **Make it.** What you start from is only a start. Make its [art](#each-weeks-art).
- **Compare it with the card you started from and the last few.** `show --week` puts them in one picture and marks the one you started from.
- **Fix whatever a check refuses.** ChurchKit doesn't put anything in its place. The step stops and tells you what's wrong, `uv run kit next` says the card is waiting, and the flow doesn't go on without it.
- **Ask for approval.** Send the card, and the picture that shows it next to the others. The approval is only for this week's card. Record it with what they said: `uv run kit pass SERMON STEP --by "the pastor" --note "..."`.

The checks never compare one card with another, and ChurchKit won't tell you if two look alike.

**A card your own script draws.** The script can write the card's file (`card.typ` in the week's folder), and ChurchKit checks it like any other. Or the script can draw the whole card, words included, and you hand in
the finished picture:

```sh
uv run kit design picture card.png --for 2027-01-03-grace --whole --is made --from "custom/tools/our-card, our script"
```

It has to be 1920 by 1080, or larger in the same shape. ChurchKit can't read the words in a picture. So it doesn't check them. It tells the person who approves it, and uses it as the week's card. Once approved, it joins the collection as a
picture only, with where it came from. `--option 2` hands in the second one.

**Offering more than one card.** With `options = 2` or `3` under `[card]`, start the second one with `--option 2`. The sermon uses the first until the person chooses. If they choose
another one, make it the sermon's card, and then record the approval: `uv run kit set SERMON picture PATH`, with that option's own file, which `uv run kit next` names. Choosing an option answers the question, so ChurchKit doesn't ask again. Only the one they chose joins the collection, unless the person
asks for another: `uv run kit design keep SERMON --option 2 --by "the pastor"`. If the person sends their own picture instead, it joins as a picture only.

**If you remake a card after it was approved,** the new one replaces it in the collection once the new one is approved. The old one is kept in `design/dropped/`. If the
flow was already finished, no pause will ask again. Get the approval yourself, and record it with `uv run kit design keep SERMON --by "the pastor"`.

**Removing a card.** Use `uv run kit design drop collection/card/NAME` when the church doesn't want you to learn from it anymore. It's kept in `design/dropped/`. The only other thing that takes a card out is a newly approved card for the same sermon.

`uv run kit design show card` tells you what each one is: a sermon's card that a person approved, a sketch someone liked, or something the church had before 0.8.3, with or without an approval.

Some cards in the collection are **a picture only**: one from before 0.8.3, a person's own, or one whose files are on another computer. They show you what the church chose, but you can't start from them.

### To try a card with no recording

- **For no real sermon:** make a sketch. `uv run kit design sketch NAME --from WHAT` draws it with the church's newest sermon, or a made-up one.
- **For a real week, ahead of time,** or to try the whole step from the job to the approval: use a flow that starts with the tool `plan`, such as the example `sunday`. It starts a sermon at its date. A flow that starts from a
  recording can't do that. `cp flows/examples/sunday.toml flows/sunday.toml`, then `uv run kit start sunday --date 2027-01-03 --title "..." --passage "..." --speaker "..."`, and `uv run kit do 2027-01-03 slide`
  ([Early in the week](early-in-the-week.md)). For a made-up sermon, do this in a copy of the folder with no remote (`git remote remove origin` in the copy), so nothing can be sent. Then throw the copy away.

## Designed once: approval and the lock

This is for items that code fills in: the slides, the bulletin, and the card if the church chose that.

```sh
uv run kit design start slides       # where there is none yet: put the template in design/templates/ to change
uv run kit design show slides        # draw it over every sample week; say what is wrong
```

Show the person the sheet (`work/design/ITEM/all.png`, or `all-1.png`, `all-2.png` if there are many) and at least one of their own past
weeks, which `show` draws next to the made-up ones. Point out anything you noticed yourself.
When they say yes:

```sh
uv run kit design approve slides --by "the pastor" --note "Likes the gold line."
```

Never approve a design yourself. The lock in `design/approved/` keeps what was approved:
the design's files, its own words, the samples it was tested with, and a small
copy of each picture. From then on, each week:

- **Nothing changed:** ChurchKit fills in the design and uses it. Nobody gets asked.
- **A design file changed, but the pictures are the same** (a comment in the template, or a tidier line): it's still approved.
- **The pictures changed:** it's no longer approved, and ChurchKit uses the plain one until a person has seen the new design. `uv run kit next` and `uv run kit check` tell you, with the command that shows it.
- **Only ChurchKit changed** (an update): it's still approved as long as the pictures look the same to the eye. An update never makes a church approve its own design again for no reason.

### When a week does not fit

A real week can be harder than any sample: a title with thirty words, or a hymn with a
line that's too long for the space. ChurchKit finds out as soon as it knows the week's words,
not when the item is made. `uv run kit next` then shows a `tell` line, days before
Sunday, that says which word doesn't fit. This early check covers the words (missing, cut off,
off the page, or too small), and for a card it covers everything. Whether people can read a slide's words
on a background that changes behind them is measured when the design is made
("What the kit checks"), and again when the slides are made. For that week, ChurchKit makes the plain one instead and
checks it like any other. The approval tells the person clearly which one they're
looking at: the church's design, or ChurchKit's plain one, and why.

When this happens, tell the church in a sentence. Then fix the design so the next week like it
fits, show it with that very week (`uv run kit design show slides --week SERVICE`), and
ask for approval again. Until you get it, `show --week` saves that week twice: the way it goes out now, and in the
church's design that's waiting for approval.

**If the step stops and says the program that draws (or prints the bulletin) stopped twice, or couldn't start,** the computer was too busy. If it had no threads to spare, ChurchKit tells you how many are in use, if it can. Other programs are using them, and ChurchKit only needs one. This has nothing to do with the
week or the design, so ChurchKit doesn't make a plain one instead. Wait until the computer is less busy, and run `uv run kit go` again. Don't change
the design, and don't ask anyone to approve it again. If it keeps happening, see what else is running on the computer, or tell the person.

## A remark, a month later

"The title is too small." What people say about the look, whenever they say it, is the most
useful thing you'll ever get. On the same day:

1. **Write it down, in their words:** `uv run kit design remark "The title is too small." --by "the pastor" --about card`. It goes to the top of "What the church said" in `language.md`, which is included in every week's job.
   Only keep what they mean for the future. If they said something while you were working on one card ("a little to the left", "try it darker"), it's only about that card. Never record your own words as the church's, or the words of someone who passed a message along. If you're not sure, ask: "Should I remember this for the next ones?" The same goes for `--note` with an approval. It's saved with the design as what they said.
2. **Act on it.** For something made new each week, you're done: you'll have those words in front of you when you make the next card. If the remark is about a card in the collection ("never like that one again"), take that card out. For something code fills in, change the design, show it, and ask for approval again. ChurchKit uses the plain one until then, so do this before the week's work, not in the middle of it.
3. **Check the other items.** If the title is too small on the card, look at the slides.


## Which way, for each item

```sh
uv run kit design way card weekly       # made new each week by the agent
uv run kit design way card template     # designed once, and filled by code
```

**Made new each week** means you make it, and a person looks at it and approves it every week. **Designed once** means there's one design with one
approval and a lock, and code fills it in without anyone looking.

| | Made new each week | Designed once |
| --- | --- | --- |
| Who makes it | You, as a job ChurchKit writes (`uv run kit do`). | Code. It takes seconds and costs nothing. |
| A person's approval | Each week, at the flow's pause. | Once, for the design. |
| Good for | A card with its own picture each week, or a church that wants each bulletin made by hand. | A church that wants one design to stay, or has nobody to look each week. |
| If a check finds a fault | ChurchKit refuses it, and you fix it. | ChurchKit's plain one goes out, and the church is told. |

Recommend one, and let the church choose ("Where more than one way can do a job", in [For the agent](for-the-agent.md#where-more-than-one-way-can-do-a-job-the-church-chooses)).

A church can switch at any time. To go from a collection to one design, run `uv run kit design way card template`, then `uv run kit design start card --from NAME`
with a card from the collection. Then show it and get it approved. If you switch the other way, the old design joins the collection.

You can make one step of a flow use code no matter what the church chose, with `with = { way = "template" }`. That helps with a flow that brings
in two hundred old sermons, when nobody will look at each card. That step fills in the design in `design/templates/`, so get that design approved first. If there's no design there, or nobody has approved it, the step makes ChurchKit's plain card.

<a id="each-weeks-picture"></a>
## Each week's art

Make the art on a card in the way you and the church have settled on. ChurchKit cares about two things.

**If you draw it in the card's own file,** you don't need to do anything else. The file is a Typst template, which can draw lines, curves, shapes and fills
([its page on drawing](https://typst.app/docs/reference/visualize/)), and the checks can see them. A line drawn through words is a note, and words that are hard to read over a shape are a fault.

```typ
#let gold = 4pt + color("accent", on: ground)
#place(top + left, dx: 1180pt, dy: 300pt, {
  place(circle(radius: 210pt, stroke: gold))
  place(dx: 210pt, dy: 420pt, line(end: (0pt, 200pt), stroke: gold))
})
```

**If it's a separate file,** add it, no matter what made it: your own image tool, someone's photo, or a painting that's free to use.

```sh
uv run kit design picture harbour.jpg --for 2027-01-03-grace --is made --from "what made it, and from what words"
uv run kit design picture harbour.jpg --for 2027-01-03-grace --is found \
    --from "https://example.org/photo/123, by A. Photographer" --licence "CC0"
uv run kit design show card --week 2027-01-03-grace
```

Use `--is ours` for the church's own pictures. The template then draws it as `art`. `picture` records where it came from in `design/pictures.md`, and refuses a picture that's too
small, the wrong shape or partly see-through. ChurchKit checks the card like any other, so people have to be able to read the words over the
picture itself, measured around every word. If that fails, darken or lighten what's behind the words, or move them.

ChurchKit can't see what's in a picture. So you have to look, and then the person does when they approve it:

- **Words in the picture.** AI pictures often have half-formed letters in them. Look for them at full size.
- **What it shows.** Does it suit the passage? Does it show anything the church doesn't want shown?

Write down what the person says about it (`remark`), and the next job will include it.

## Slides

ChurchKit draws the slides for a service as pictures, one for each slide, 1920 by 1080 or larger
(`size` under `[slides]`: 1080, 1440 or 2160). The flow's step saves these files in its own folder under
`work/service/SERVICE/` (ChurchKit tells you where when it makes them):

| File | Use it for |
| --- | --- |
| `pictures/001.png`, `002.png`, ... | Any program that shows pictures: ProPresenter, OpenLP, EasyWorship, or a folder on a TV. |
| `pictures.zip` | The same pictures, in one file you can send. |
| `presentation.pdf` | A PDF with one slide per page. |
| `presentation.pptx` | PowerPoint, Keynote, Google Slides. Each slide is a picture, and the words are in the slide's notes, so you can search them and read from them. |

`hand_on` in `config/make-presentation.toml` sets which one gets passed on
(`powerpoint`, `pdf` or `pictures`).

**The person who approves the slides decides how full they should be.** Eight lines of a verse on one slide
pass every check: nothing is cut off, and every word is at least as large as ChurchKit requires.
But no program knows whether people in the back row of this room can read eight lines. So
`uv run kit design show slides` tells you how many rows the
fullest slide has, and how tall its words are compared with the screen, and `approve` tells you again. Pass that on to
the person, with a picture of that slide, and ask about the room. To get fewer rows on a slide, use
a larger size or give the words less room in the template (`deck(room: ...)`).

**Tell the person who runs the slides** that they're pictures, so nobody can fix a word
on the screen. Fix it where the words are saved (with `uv run kit set`, or by asking you),
and ChurchKit remakes the slides in seconds. The fix also carries over to every later service, so a
typo in a song is gone for good, not just this week. But if the person at the
computer has to change words on a Sunday morning with nobody to ask, tell the church
plainly that slides made this way can't do that, and let them choose.

## What ChurchKit doesn't do

- ChurchKit doesn't judge whether a design is good. The checks find what's broken. You and the church decide what's good.
- It can't read a picture. A person has to look for words inside a picture, and at what it shows.
- It doesn't make the website's pages from these templates. The website only shares the colors, the fonts and the logo.
- It doesn't write the words. A card shows the sermon's own details, and a bulletin shows the service's own lines, spelled the way they were given.

## Common mistakes

- **Approving something because it passed the checks.** A design with no faults isn't always a good design. Look at the pictures.
- **Trying a design with only one easy week.** `show` draws the difficult ones for a reason. Look at the long title and the missing speaker first.
- **Changing a design that code fills in during the week's work.** It's no longer approved, so the plain one goes out until someone has looked. Change it, show it and get it approved first.
- **A picture nobody can explain.** If you can't say where it came from and why you're allowed to use it, don't put it on the card.
- **A remark that stays in the chat.** If it isn't in `language.md`, next week's agent will never know about it.
