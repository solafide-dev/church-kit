# The church's look

Everything that ChurchKit makes has the same look: the sermon's picture, slides, bulletins, clips and the website. It comes from one folder, `design/`.

> **Carried over.** This is how it is today, with the names of this design. We haven't gone over it for The Design yet.
>
> **Open:** [What's still missing about the look?](open-questions.md#look)

## What's in the folder

| In `design/` | What it is | Who writes it |
| --- | --- | --- |
| `design.yaml` | The logo, the colors, the fonts, and for each thing that's made: how it's made | The church, with its agent |
| `language.md` | What was agreed about how things look, in the church's own words. It goes along with every task that designs something | The agent |
| `templates/` | The design of each thing that code fills in | The agent |
| `website/` | The website's icons, its stylesheet and its templates | The agent |
| `fonts/`, `art/` | Font files with their licenses, the logo, and pictures that are used every week | ChurchKit, when the agent hands them in |
| `collection/` | Everything that a person has said yes to | ChurchKit |
| `approved/` | The yes to a design that code fills in | ChurchKit |

- **Twelve colors have names** that everything can count on: `bg`, `surface`, `text`, `muted`, `line`, `accent`, `accent-soft`, `band`, `band-text`, `band-muted`, `band-line` and `on-accent`. Each has a default. A church can add its own.
- **Only fonts whose files are there** can be drawn. Four come with ChurchKit: Figtree, EB Garamond, Bebas Neue and Anton.
- **Every picture says where it's from:** made, found, or the church's own. One that was found needs a license.

> **Open:** [Which fields does `design.yaml` have?](open-questions.md#look-file)

## Made new each time, or designed once

For each kind of thing, the church chooses:

| | **New each time** | **Designed once** |
| --- | --- | --- |
| Usual for | The picture, clips | Slides, bulletins, the website |
| Who makes it | The agent, from what the church likes | Code, in seconds |
| Who says yes | Someone, each time, with `approval` on the step | Someone, once, to the design |
| If a check finds a mistake | The agent corrects it before anyone sees it | ChurchKit's own plain design is used, and the church hears why |

**The yes to a design holds until something about it changes.** It was shown with awkward examples: a very long title, no speaker, no passage, letters that English doesn't have. If an update of ChurchKit changes how it looks, a person sees it again first.

> **Open:** [Can one yes hold for every week?](open-questions.md#design-yes)

## What's checked before anyone sees it

These are the same for every church. None of them is about taste.

- **Every word that has to be there is there,** whole, and spelled as it was given. No other word is.
- **It can be read.** The words stand out from what's behind them by 4.5 to 1, or 3 to 1 for large letters.
- **Nothing runs off the edge,** and no word lies on another.
- **Every letter is in one of the church's fonts.**

| | Picture | Slides | Bulletin | Clip |
| --- | --- | --- | --- | --- |
| Size | 1920 by 1080 | 1920 by 1080 | The church's paper | 1080 by 1920 |
| Kept clear at the edge | 48 pixels | 54 pixels | 14 points | 210 at the top, 420 at the bottom |
| Smallest letters | Title 72, passage and speaker 36, everything else 24 | Words 60, everything else 24 | Words 8.5 points, everything else 5.5 | Words 54, names 28 |

What a program can't tell is whether it's good. That's why a person looks.

## The sermon's picture

It shows the title, and the passage and the speaker if there are any. It can show the date and the church's name. It never shows words from Scripture, and never a label for something that isn't there.

The agent begins from something in the collection, from one of six designs that come with ChurchKit, or from nothing. It looks at each picture itself before a person does. It can make up to three to choose from, and choosing one is the yes.

A picture that a person sends instead is taken too.

## What people say about it

If someone says "The title is too small," that's about more than one picture. The agent writes it into `language.md` in that person's own words, with the day and the name, so that next month's agent doesn't make the same picture again. It only does that for what's meant to last. "A little to the left" is about one picture. If it isn't clear, it asks: "Should I remember this for the next ones?"

> **Open:** [Should ChurchKit remember what people say when they approve something?](open-questions.md#learning)
