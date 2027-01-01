# The church's look

ChurchKit makes things that people see: the Sermon Title Card, slides, bulletins, clips and the website. How they look is up to the church. Its agent designs them, and ChurchKit brings what it takes: a way to draw, a check that everything can be read, and a place where what was approved is kept.

> **In development.** This isn't the core. It's gone over when its turn comes, and until then, this page says what it's for. It comes from how it is today. What's decided stands first. These parts of the rest were changed, so don't take them for how the program works now: each church says what its card shows, and the tool only needs the title. If an approved design doesn't work one week, someone is asked, and the plain design isn't just used. What's made goes by the look that has its yes. And nothing is set here for slides.

**Decided on this page:**

- Everything that's made can be changed a lot. The agent makes the church's own designs. The examples that come with ChurchKit are free starting points, and a church that likes one can stop there.
- ChurchKit has no opinion on a church's taste. If a church wants a different style each week, that's fine. If it wants one that never changes, that's fine too.
- `language.md` is the agent's own account of the church's style. It grows out of talking with people, and it isn't a list of rules.
- For something that's made new each time, the agent makes the art itself. A picture that was found, or one of the church's own, is the exception.
- What's made new each week has a collection that grows with every yes, and each week's yes is the only one. A design with a yes of its own is only for what code fills in with nobody looking.
- Each church says what its Sermon Title Card shows, and not every church has one.
- No picture shows Christ. That holds for every church, and for everything that's made from now on.

**These follow from that, or rest on a line that the maintainer was shown and didn't name. They can still be turned down:**

- If an approved design doesn't work one week, it's held, and someone is asked.
- What's made goes by the look that has its yes, and never by one that's still waiting for it.

> **Open:** [What's still missing about the look?](open-questions.md#look)

## What's in the folder

It's all in `design/`.

| In `design/` | What it is | Who writes it |
| --- | --- | --- |
| `design.yaml` | The logo, the colors, the fonts, and for each thing that's made: how it's made | The church, with its agent |
| `language.md` | What the agent has learned about the church's style, from the people and from what they chose. It goes along with every task that designs something | The agent |
| `templates/` | The design of each thing that code fills in | The agent |
| `website/` | The website's icons, its stylesheet and its templates. Everything in it can be seen by anyone, apart from notes and templates | The agent |
| `fonts/`, `art/` | Font files with their licenses, the logo, and pictures that are used every week | ChurchKit, when the agent hands them in with `churchkit look add` |
| `collection/` | Everything that a person has said yes to | ChurchKit |

- **Twelve colors have names** that everything can count on: `bg`, `surface`, `text`, `muted`, `line`, `accent`, `accent-soft`, `band`, `band-text`, `band-muted`, `band-line` and `on-accent`. Each has a default. A church can add its own.
- **Only fonts whose files are there** can be drawn. Four come with ChurchKit: Figtree, EB Garamond, Bebas Neue and Anton.
- **Every picture says where it's from:** made by the agent, the church's own, or found. One that was found needs a license that allows it.
- **What a person fixed in their own words** stays in `language.md` the way they said it.
- **A yes to a design** is kept in `data/agreed/`, like every other yes to something that the church has, with a copy of its files in `data/agreed/look/`. **What's made goes by that copy,** and not by what's in `design/` at the moment. So a new look can be saved before it has its yes, and nobody sees anything of it, also not on the website that GitHub makes. Only what's made to be looked at for that yes uses the new one, like the step `preview` in [the flow for a new look](flows.md#other-flows).

`design.yaml` gets a schema, like every other file. What's in it isn't settled, and neither is with which commands the agent changes a color, a font or how a thing is made.

> **Open:** [Which fields does `design.yaml` have, and which commands set them?](open-questions.md#look-file)

## Made new each time, or designed once

For each kind of thing, the church chooses:

| | **New each time** | **Designed once** |
| --- | --- | --- |
| Usual for | The Sermon Title Card, clips | Slides, bulletins, the website |
| Who makes it | The agent, from what the church likes | Code, in seconds |
| Who says yes | Someone, each time, with `approval` on the step | Someone, once, to the design |
| If a check finds a mistake | The agent [gets its task back](agent-tasks.md#checking-the-answer) with what's wrong, and corrects it before anyone sees it | It's held, and [someone is asked](lists.md#plain-design). ChurchKit's own plain design is one of the answers |

**Something that's made new** can begin from anything in the collection, from an example, or from nothing.

**A design that code fills in has a yes of its own,** and nobody sees next week's before it goes out. The step then has no `approval` line, and `churchkit flow show` says "one design, approved by John Carter". The yes holds until something about the design changes. It was shown with awkward examples: a very long title, no speaker, no passage, letters that English doesn't have. If an update of ChurchKit changes how it looks, a person sees it again first.

## What's checked before anyone sees it

These are the same for every church. None of them is about taste.

- **Every word that has to be there is there,** whole, and spelled as it was given. No other word is.
- **It can be read.** The words stand out from what's behind them by 4.5 to 1. For letters over 72 pixels, or over 18 points on paper, 3 to 1 is enough.
- **Nothing runs off the edge,** and no words overlap.
- **Every letter is in one of the church's fonts.**

| | Sermon Title Card | Bulletin | Clip |
| --- | --- | --- | --- |
| Size | 1920 by 1080 | The church's paper | 1080 by 1920 |
| Kept clear at the edge | 48 pixels | 14 points | 210 at the top, 420 at the bottom |
| Smallest letters | Title 72, passage and speaker 36, everything else 24 | Words 8.5 points, everything else 5.5 | Words 54, names 28 |

What a slide has to be is up to [the tool that makes it](services.md#the-slides).

For a clip, the edges and the sizes of letters stop nothing. Whoever approves it is told.

What a program can't tell is whether it's good. That's why a person looks.

## The Sermon Title Card

**Each church says what its card shows:** only the title, or the passage, the preacher, the date or the church's name, too. Not every church has one. It never has a label for something that isn't there.

**What has to be there before it's made** follows from that. The tool only needs the title. What else the church's design shows, its flow names under [`requires`](flows.md#what-a-church-can-require), like `requires: [sermon.passage]`. If something changes later, the card is only made again if it shows that.

The agent makes the art itself: it draws it, or uses its own tool for pictures, from what the sermon is about. It looks at each picture before a person does. If the church wants a choice, the setting `choices` says how many the agent makes, up to three, and choosing one is the yes.

A picture that a person sends instead is taken too, if it's at least 1920 by 1080, about that shape, and not see-through. If it isn't, ChurchKit says what's wrong with it.

## What people say about it

If someone says "The title is too small," that's about more than one picture. The agent saves it with `churchkit look remember`, in that person's own words, with the day and the name. It's in `language.md` from then on, so that next month's agent doesn't make the same picture again. It only does that for what's meant to last. "A little to the left" is about one picture. If it isn't clear, it asks: "Should I remember this for the next ones?"

Whether the voice in the church's posts belongs to its look, too, [isn't settled](open-questions.md#look). Until then, it's the setting `voice` of the tools that write.

> **Open:** [Should ChurchKit remember what people say when they approve something?](open-questions.md#learning)
