# The church's look

> "Make our sermon pictures, slides and bulletin look like us."

A church has one look, and it is kept in one folder, `design/`. Everything the kit makes
reads it: the sermon's card (the picture that stands for a sermon on its video, in the
podcast and on its page), the slides for a service, the printed bulletin and the website.
A colour, a font or the logo is said once there.

This guide is for the agent that designs with a church. It says how to find out what the
church wants, how to turn that into a design, how the kit checks it, and what a person's
yes is given to.

![The six starting points: a card, two slides and two pages of the bulletin of each, with the same made-up week](pictures/design-starts.png)

The programs that draw need `uv sync --extra services`, with any other extra this machine
uses.

## How it works, in six lines

1. The church's look is in `design/`: its colours and fonts, its look in words, and a design for each item.
2. **You design; the kit checks.** `uv run kit design show ITEM` draws the item over made-up weeks and the church's own past weeks, saves every picture, and says what a program can find wrong. Whether it is good is for your eyes, and then the church's.
3. **A person says yes** (`uv run kit design approve ITEM --by "the pastor"`). That locks the design: the kit records exactly what was approved, with the pictures.
4. Each week, code fills the approved design with the week's words and checks the result again. Nobody has to look at it for layout.
5. **When a week does not fit the design, or the design has no yes, the kit's plain one is made in its place,** and the church is told which it got and why.
6. Any item can be made the other way: **new each week by you**, through the same checks, with that week's own yes. Out of the box the card is made that way, and the slides, the bulletin and the website by code.

## The folder

| In `design/` | What it is |
| --- | --- |
| `design.toml` | The colours and fonts by name, the logo, and how each item is made. Programs read this. |
| `language.md` | The look in words: what the church said, what was settled, what the week's picture should be. People and models read this; no program does. |
| `templates/card.typ`, `templates/slides.typ` | The church's own card and slides. Not there: the kit's plain ones are used. |
| `bulletin.toml`, `bulletin/` | The bulletin's design: what differs from the kit's design it is `like`, and templates and a stylesheet of its own ([Make a bulletin](bulletin.md)). |
| `website/` | The website's own files: its logo and icons, a stylesheet, templates ([Making it look like your church](../tools/make-website/docs/look.md)). |
| `fonts/`, `art/` | Font files, and pictures a design uses every week: the logo, a texture, a photograph of the building. |
| `pictures.md` | Where every picture came from, and what allows the church to use it. The kit writes it. |
| `examples/` | Cards the church chose, to learn from. |
| `approved/` | The lock of each item: what a person said yes to. The kit writes it. Never edit it. |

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
picture = "weekly"         # or "none", or one file in design/art/ for every week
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

The names of the colours are the website's, and every item draws with them: `bg`,
`surface`, `text`, `muted`, `line`, `accent`, `accent-soft`, `band`, `band-text`,
`band-muted`, `band-line`, `on-accent`. A church may add names of its own for its templates (`card-navy = "#1b2a49"`,
and then `color("card-navy")`): the website passes over them. `uv run kit check` asks about one that is nearly
a name of the kit's, in case it is misspelt.

**What the website shares, honestly:** the colours, the fonts and the logo. Its pages are
laid out by its own templates and stylesheet, because a web page that must work on a phone
and be read aloud by a screen reader is not drawn like a slide. Its part of `design.toml`
is `[website]`.

**Fonts.** A program draws only in a font whose files it has. EB Garamond (a book's serif), Figtree (a clean sans), and two
for posters, Bebas Neue (tall, narrow capitals) and Anton (the same, heavy), come with the kit; `uv run kit design fonts` lists what is there, by the name a
template uses. A font the church's website loads from the web is not on this machine until
its files are in `design/fonts/`: until then the kit draws in its own and says so. Bring
one in with `uv run kit design take`, when its licence allows (those of Google Fonts do).

A font from Google Fonts often comes as one file for every weight (a variable font, with
`[wght]` in its name), and the kit draws only the plain weight of such a file. Bring in a
separate file for each weight. `curl "https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400"`,
with the font's own name in it, prints the address of the regular, the bold and the italic:
take each with `--as`, such as `--as PlayfairDisplay-Bold.ttf`. By hand: the family's download
from fonts.google.com often has them in a folder `static/`.

Keep the font's licence beside it, under a name that begins with `OFL` or has `licence` in it:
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
- **The colours and the letters.** "Do you have colours you always use? On the sign, the website, the letterhead?" If they do not know the names of fonts, the files they sent will say.
- **The pictures.** "On the sermon picture: a painting or photograph for each sermon, the same picture every week, or no picture at all? If one is found or made for you, is there anything it must never show?" This is a question on which churches differ for reasons of conviction. Ask it, and write the answer under "Each week's picture" in `language.md`. Do not decide it.
- **The room.** "What are the slides shown on, and who works it on a Sunday? How far away is the back row?" A projector in a bright room needs strong contrast and large type. Ask what program shows them ("Slides", below).
- **The paper.** "What paper does the bulletin go on, who prints it, and does it fold?"
- **Who says yes.** "Who should I show a design to, and who each week's picture?"

Then show, do not describe. `uv run kit design starts` lists the starting points. Put the
church's colours and fonts in `design/design.toml` first, so that each is drawn as it would look for this
church; then draw two or three that fit what you heard, and send the pictures:

```sh
uv run kit design show card --from classic       # a starting point, before taking it
uv run kit design start --from classic           # take it: card, slides and bulletin
uv run kit design start --from modern card --again       # or one item of another, in place of the one taken
```

`--again` is needed where the church has a design of that item already. The one that was there is kept in `design/dropped/`.

A starting point is a whole look: a card, slides and a bulletin that go together. They
differ in how things are laid out, and not only in colour, so choose by shape. Once taken
it is the church's: change anything in it.

Fill in `design/language.md` when the talk is done: a few sentences on the look, what was
settled, and what each week's picture should be. Next week you will not remember this
talk, and another agent never heard it. What is written there is all either of you has.

## Designing an item

```sh
uv run kit design start card         # where there is none yet: put the template in design/templates/ to change
uv run kit design show card          # draw it over every sample week; say what is wrong
```

What each item has to do is the same for every church, and says nothing of style.
`kit/design/items/` has each in full.

| Item | Must show | May show | Never |
| --- | --- | --- | --- |
| **card** (1920 by 1080, also seen 320 wide) | The sermon's title. Its passage and its speaker, when it has them. | Date, series, the church's name and mark, a picture behind. | A label for a piece that is not there ("with", and no speaker). Words of Scripture. Any word not in the data or approved. |
| **slides** (1920 by 1080 each, or larger) | Every sung line, each time it is sung, never cut. What all say together, marked off from what one says. Readings, if the church shows them. Whose each song is, once. The sermon's title. | An opening slide, the song's title and verse, the mark, a picture or colour behind. | Notes for those who serve. Words off the screen or over each other. |
| **bulletin** (the church's paper) | The church, the service, the day. Every line of the order the church prints, in order. What all say together, whole. The songs' words, if the church prints them. Pages that fold. | Readings' words, who serves, the church's standing words, room for notes. | Notes for those who serve. Words nearer the edge than a printer prints. |

A card and slides are templates in [Typst](https://typst.app/docs), 1920 by 1080, where
one point is one pixel. A template begins with `#import "/kit.typ": *`, which gives it:

| Name | What it is |
| --- | --- |
| `sermon` | A card's sermon: `title`, `passage`, `speaker`, `day`, `date`, and `series` for a church that keeps a piece of its own called `custom-series` ([Make your own](custom.md#a-piece-of-sermon-data)). A piece that is not there is empty. |
| `church` | `name`, `location`, `url`. |
| `color("accent")`, `font("display")` | A colour and a font of the church's, by its name in `design.toml`. |
| `art`, `logo` | The card's picture and the church's logo, for `image()`, or `none`. Any other picture of the design is read from where it is kept: `image("/design/art/texture.png")`. |
| `has(value)` | Whether a piece is there. What is not there is left off, with its label and the room it took. |
| `screen(fill:, body)` | The page: a card, or a slide. |
| `fit(width:, height:, sizes:, draw)` | The largest of the sizes at which what `draw` sets fits the box. For a title that is two words one week and twenty the next. |
| `deck(room:, words:, draw:)` | The whole deck of slides. The template gives the room the words have, how words are set, and the slide round them; the kit decides what goes on each slide by measuring: a verse stays on one slide when it fits, a line is never cut, a reading goes verse by verse. |

Read the templates the starting point gave you before you change them; they are short and
every part says what it is for. The bulletin is designed with settings first and templates
after: [Make a bulletin](bulletin.md).

**Look at your pictures.** `show` saves a picture of every sample in `work/design/ITEM/`
and one sheet of them all; for a card, also each one 320 pixels wide in `as-in-a-list/`, as a list of sermons shows it. Open them. Passing the checks means only that the words are
there and can be read; it does not mean the design is any good. Before you show a person
anything, ask of each picture:

- What is seen first? It should be the title, or on a slide the words to be sung or read.
- Is it this church, or could it be anyone's? Compare it with what they sent you.
- Does the long title look meant, or squeezed? Does the sermon with no speaker and no passage look finished, or like something is missing?
- At 320 pixels wide, as in a list of sermons, can the title still be read?
- Is anything there only because the template had it?
- For a bulletin: is any page empty, or nothing but lines to write on? `show` notes it. Look at the church's shortest week and settle it now ([Make a bulletin](bulletin.md#when-pages-come-out-empty)), not when the printed sheets come back.
- Is it different from the starting point in more than its colours? If the church asked for its own look and you changed two colours, you have not designed anything yet.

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
| Words can be read wherever their kind may stand | Where the background is drawn or pictured and not one colour: each kind of words (a colour and a size) is measured over the brightest and the darkest part of everywhere words of that kind stand on that background, in any sample. A verse's number may miss the bright patch this week and land on it the next. A card is drawn over a white picture and a black one as well. This is checked when the design is shown and approved. |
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

### The words of the template's own

A design may have words that are in no week's data: "Sermon", "Welcome", the church's
motto. `show` lists them. They are approved with the design, and after that the template
may draw those words and no others. So a template cannot begin to say something nobody
agreed to.

## The yes, and the lock

Show the person the sheet (`work/design/ITEM/all.png`; `all-1.png`, `all-2.png` when there are many) and at least one of their own past
weeks, which `show` draws beside the made-up ones. Say what you would point out yourself.
When they say yes:

```sh
uv run kit design approve card --by "the pastor" --note "Likes the gold line."
```

Never approve on your own word. The lock in `design/approved/` keeps what was approved:
the files of the design, the words of its own, the samples it was drawn over and a small
copy of each picture. From then on, each week:

- **Nothing changed:** the design is filled and used. No question is asked.
- **A file of the design changed, and the pictures are the same** (a remark in the template, a tidier line): the yes holds.
- **The pictures changed:** the yes does not hold, and the plain one is used until a person has seen the new one. `uv run kit next` and `uv run kit check` say so, with the command that shows it.
- **Only the kit changed** (an update): the yes holds as long as the pictures look alike to the eye. An update never asks a church to approve its own design again for nothing.

## When a week does not fit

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
week fits, show it over that very week (`uv run kit design show card --week SERMON`), and
ask for a new yes. Until it is given, `show --week` saves that week twice: as it goes out now, and in the
church's design that waits for its yes.

**When the step stops, and says that the program that draws (or prints the bulletin) stopped twice,** the machine was too busy to draw. That says nothing of the
week or the design, so no plain one is made in its place. Wait until the machine has less to do, and run `uv run kit go` again. Change nothing in
the design, and ask nobody for a new yes. If it goes on, see what else is running on the machine, or tell the person.

## A remark, a month later

"The title is too small." What a person says about the look, whenever they say it, is
the best thing you will ever be given. Do four things, the same day:

1. **Write it down, in their words:** `uv run kit design remark "The title is too small." --by "the pastor" --about card`. It goes to the top of "What the church said" in `language.md`.
2. **Change the design** so that it is true: the template, a colour in `design.toml`, the picture's manner in `language.md`. A remark about one item often belongs to all of them: if the title is too small on the card, look at the slides.
3. **Show it,** over the week they were looking at as well as the samples, and say what you changed.
4. **Ask for the yes again,** and approve when it is given. Until then the plain one is used, so do this before the week's work, not during it.

When a card is made new each week, the remark changes next week's card through
`language.md` alone; the flow reminds you at each approval to write down what was said and
to keep the card that was chosen (`uv run kit design keep SERMON`). The examples in
`design/examples/` and the remarks are what make week ten better than week one. Keep
`language.md` short enough to read every time: when a remark is settled, fold it into
"Settled" and take the old line out.

## Both ways, for every item

```sh
uv run kit design way card template     # designed once, approved once, filled by code
uv run kit design way card weekly       # made new each week by the agent, with that week's yes
```

| | Designed once (`template`) | New each week (`weekly`) |
| --- | --- | --- |
| Who makes it | Code. It takes seconds and costs nothing. | You, as a job the kit writes (`uv run kit do`). |
| A person's yes | Once, to the design. | Each week, at the flow's pause. |
| Suits | Slides and bulletins, where the same shape every week is a kindness; a card for a church that wants one look. | A card with a picture of its own each week; a bulletin for one special service. |
| Checked | Every week, by the same checks. | Every week, by the same checks. Your answer is refused while a check finds a fault. |

A weekly item begins from the church's design and is the week's own from there:
`uv run kit design week card SERMON` puts a copy in `work/SERMON/design/card/` to change.
The church's templates in `design/` stay as they were. Run again, it keeps what the week has and says so; `--again`
begins the week from the design as it is now, and keeps the other aside.

**So a card that is new each week still needs a card of the church's own to begin from.** Without
`design/templates/card.typ`, each week begins from the kit's plain one, however well `language.md` says how the
church looks. A church that has its look in words, or cards it chose, and no such file, has one made
from them first: `uv run kit design start card`, change it until it is what the words and the examples say,
show it, and ask for the yes. `uv run kit design status` says when that is still to be done, and so do the week's job and
`uv run kit check`.

One step of a flow can be held to
code whatever the church chose, with `with = { way = "template" }`: for a flow that brings
in two hundred old sermons, where nobody will look at each card.

Recommend, and let the church choose ("Where more than one way can do a job", in
`AGENTS.md`): a weekly card asks a person to look at a picture each week, and a designed
one does not.

## Each week's picture

A card made new each week usually has a picture. Where it comes from is the church's
choice, written under "Each week's picture" in `language.md`:

- **Made by you,** from the sermon's passage and title, with whatever makes pictures in your own product. Say what made it.
- **Found,** among pictures free to use. Write the address and the licence.
- **The church's own:** a photograph somebody at the church took, sent to you for this.

```sh
uv run kit design picture harbour.jpg --for 2027-01-03-grace --is found \
    --from "https://example.org/photo/123, by A. Photographer" --licence "CC0"
uv run kit design show card --week 2027-01-03-grace
```

`picture` writes where it is from in `design/pictures.md`, and refuses one that is too
small, the wrong shape or partly see-through. Then the card is drawn and checked as any
is: there has to be room where the words go, and the words must be readable over the
picture itself, measured round every word. When that fails, the picture is too busy or
too near the words' colour there. Choose another, darken it, or move the words.

Two things no program here can check, so they are yours, and then the person's at
approval:

- **No words in the picture.** A picture that was made often has letters in it, half-formed. Look for them at full size.
- **What it shows.** Whether it suits the passage, and whether it shows anything the church said it must never show.

The picture is the part of all this that most needs a person's eye. The yes each week is
to the card with its picture, and what the person says about it is written down
(`remark`), because it is how next week's is better.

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
- It does not make the website's pages from these templates. The website shares the colours, the fonts and the logo.
- It does not write the words. A card shows the sermon's own details and a bulletin the service's own lines, spelled as they were given.

## What to ask your agent to do

> Make our sermon pictures, slides and bulletin look like our church, as the kit's guide
> says (https://solafide.dev/church-kit/design-language/). Ask me what you need to know,
> show me pictures, and use nothing I have not said yes to.

## Traps

- **Approving what you only checked.** No faults is not a design. Look at the pictures.
- **A design tried on one tidy week.** `show` draws the awkward ones for a reason: look at the long title and the missing speaker first.
- **Changing a design during the week's work.** The yes no longer holds, and the plain one goes out until somebody has looked. Change it, show it and have it approved first.
- **A picture nobody can account for.** If you cannot say where it is from and what allows its use, it does not go on the card.
- **A remark that stays in the chat.** If it is not in `language.md`, next week's agent never heard it.
