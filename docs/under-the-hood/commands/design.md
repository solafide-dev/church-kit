# `churchkit design`

Begins, shows and records the church's yes to how the card, the slides, the bulletin and the clips look.

## When to reach for it

When a card, slides, a bulletin or a clip is to look otherwise, when a step says that a design was not used, and when an agent's job for a card says to begin one. Not to say yes to this week's card: that is `churchkit pass` at the flow's pause. The website's look is in `design/design.toml` and `design/website/`, and is seen with `churchkit make website`.

It has fifteen parts. `status` is the one to run first: afterwards you know, for each item, who makes it and whether a yes holds.

| Part | What it does | Writes |
| --- | --- | --- |
| `status` | Where each item stands | nothing |
| `starts` | The looks to begin from | nothing |
| `start [ITEM] --from NAME [--again]` | Puts a starting point's files in `design/` | `design/`, at times `config/make-bulletin.toml` |
| `way ITEM template\|weekly` | Code fills one design, or the agent makes each new | `design/design.toml`, the flows' pages |
| `show ITEM` | Draws it and says what is wrong | `work/design/` |
| `approve ITEM --by WHO` | Records the yes to a design that code fills | `design/approved/ITEM.json` |
| `week ITEM RECORD --from WHAT` | Begins one week's own | `work/<record>/design/ITEM/` |
| `picture FILE --for SERMON --is KIND --from WHERE` | Brings a picture in for that card | the same folder, `design/pictures.md` |
| `sketch NAME --from WHAT` | Begins one that is for no sermon | `work/design/sketches/NAME/` |
| `keep` | Puts a sketch or a card in the collection | `design/collection/ITEM/NAME/` |
| `take FILE`, `drop FILE` | A font or a picture in, or out | `design/fonts/`, `design/art/`, `design/dropped/` |
| `fonts` | What letters can be drawn in | nothing |
| `remark "WORDS" --by WHO` | Keeps what a person said | `design/language.md` |
| `moving CLIP` | A clip as a picture that moves, without sound | one file |

The code is `kit/design/commands.py`; the ideas are in [Cards and designs](../designs.md).

<!-- church: data -->

```console
$ churchkit design status
design/: colours and fonts in design.toml (display Figtree, body Figtree), and nothing yet of the look in words (language.md: docs/design-language.md, "The first talk").

  the sermon's card: made new each week by the agent, from the look in words and the church's collection (empty yet). It is checked as any design is, and the yes is each week's own.
  the slides: the kit's plain one, in the church's colours: the church has no design of its own for it.
  the bulletin: the kit's plain one, in the church's colours: the church has no design of its own for it.
  the clip: made new each time by the agent, from the look in words and the church's collection (empty yet). It is checked as any design is, and the yes is each clip's own.
  the website: made by code from design/design.toml and design/website/ each time the site is built.

No flow of this church makes a card, so nothing here waits for one: what the kit says of the card is for a church that has it made.

The card's art: of its own each week. Slides are 1080 pixels high.

Change who makes one: churchkit design way ITEM template|weekly
```

## A design that code fills

```console
$ churchkit design start bulletin --from plain
From the starting point “Plain”, now in design/: bulletin.

It is the church's now: change anything in design/. docs/design-language.md is the guide.
Next: churchkit design show bulletin
$ churchkit design show bulletin

plain: 1 page

full: 4 pages

awkward: 3 pages

ours-2027-01-03-morning-worship: 1 page   (the church's own week)

10 pictures in /home/you/church/work/design/bulletin. Look at them, every one, before the church does:
  /home/you/church/work/design/bulletin/all.png   (a sheet of them all)

No faults that a program can find. Whether it is good is for your eyes, and then the church's.
Show the church these pictures. When a person has said yes: churchkit design approve bulletin --by "WHO"
$ churchkit design approve bulletin --by "the pastor"
As it was shown at 15:02 on 2026-12-28, with no fault: nothing of the design, the kit or the weeks has changed since.

Approved: the bulletin, by the pastor, shown over 3 made-up weeks and 1 of the church's own (2027-01-03-morning-worship). It is used from now on. The yes is in design/approved/bulletin.json: save it with the design (churchkit save).
$ churchkit design status | grep bulletin:
  the bulletin: the church's own design, approved by the pastor on 2026-12-28.
```

`approve` did not draw it again: a whole showing without a fault came just before, and nothing had changed since (`lock.kept_shown` in `kit/design/lock.py`). Otherwise it draws everything itself.

`show` ends with 1 when a program finds a fault, and `approve` refuses while there is one. The yes hangs on the files: after a change the kit draws the approved weeks again and compares (`lock.holds`).

```console
$ printf '\n[style]\nsize = 8.5\n' >> design/bulletin.toml
$ churchkit design status | grep bulletin:
  the bulletin: NOT USED: its design of the bulletin is not what the pastor said yes to on 2026-12-28: design/bulletin.toml changed since, and it now draws differently. The kit's plain one goes out until it is shown and approved.
```

## One that is made new each week

```console
$ churchkit design week card 2026-12-27
Say what to begin from, with --from. The collection has none to begin from yet. Or blank: the church's colours, fonts and mark at hand, and nothing decided. Or one of the kit's starting points: plain, classic, modern, magazine, side-panel, three-fold.
Look at the collection first: churchkit design show card
[exit 1]
$ churchkit design week card 2026-12-27 --from blank
This week's own sermon's card for 2026-12-27-the-gate, begun from blank: /home/you/church/work/2026-12-27-the-gate/design/card/card.typ
It is yours to change. See it, and what is wrong with it: churchkit design show card --week 2026-12-27-the-gate
$ churchkit design week card 2026-12-27 --from blank
This week's card is begun already, and is left as it is: /home/you/church/work/2026-12-27-the-gate/design/card/card.typ. Go on with it, or begin afresh (what is there is kept aside) with --again.
[exit 1]
$ churchkit design show card --week 2026-12-27
2026-12-27-the-gate: this week's own design.

No faults that a program can find. Whether it is good is for your eyes, and then the person's who approves.

Look at each before anyone else does:
  /home/you/church/work/design/card/week/2026-12-27-the-gate.png
$ churchkit design approve card --by "the pastor"
The sermon's card is made new each week, so there is no one design to approve: the yes is to each week's own, at the flow's pause (churchkit pass), and what has it joins the collection. To keep a sketch that a person liked: churchkit design keep --sketch NAME --by WHO.
[exit 1]
```

The refusals there end with 1. With `--again` the week's file is put in `work/<sermon>/design/earlier/` and a new one begun.

## Bringing things in and taking them out

<!-- hidden: ffmpeg -v error -f lavfi -i color=red:s=40x40 -frames:v 1 red.png
ffmpeg -v error -f lavfi -i color=blue:s=60x60 -frames:v 1 blue.png
written -->

```console
$ churchkit design take red.png --as logo.png
Say where the picture is from with --from: who made or took it, or where it was found. And for one that was found, what allows the church to use it: --licence "CC0".
A picture nobody can say that of is not the church's to print.
[exit 1]
$ churchkit design take red.png --as logo.png --from "made by the office"
Put in design/art/logo.png.
$ churchkit design take blue.png --as logo.png --from "made by the office"
Put in design/art/logo.png.
$ written
+ design/art/logo.png
+ design/pictures.md
$ churchkit design drop art/logo.png
Taken out: art/logo.png. It is kept in design/dropped/, which nothing reads.
$ written
- design/art/logo.png
+ design/dropped/2026-12-28/art/logo.png
~ design/pictures.md
```

`drop` keeps what it takes out. **`take` does not:** the blue one was written over the red one without a word, and the red one is kept nowhere.

## A trap in `way`

`way` changes one line of `design/design.toml`. It knows a table only when its heading stands alone on the line (`set_value`):

```console
$ sed -i 's/^\[slides\]$/[slides]   # for the hall/' design/design.toml
$ churchkit design way slides weekly > said.txt; echo "ended with $?"; head -1 said.txt
ended with 0
The slides: made new each week by the agent, from now on.
$ churchkit design status
design/design.toml cannot be read: Cannot declare ('slides',) twice (at line 107, column 8)
[exit 1]
$ churchkit check
design/design.toml: cannot be read: Cannot declare ('slides',) twice (at line 107, column 8)
[exit 1]
```

The change is written, and the file cannot be read after it. Whether `way` itself notices depends on what else the church has. It has to be mended by hand.

## What it needs

`show`, `approve`, `keep` and `fonts` need the extra `services`, which is fetched when it is first needed; a clip needs ffmpeg too. `take` with an address needs a network. No part needs a sign-in.

A yes: `approve` and `keep` want `--by`. Where the church has written its people down, `approve` asks whether that person may (`agreed.word_of`); where it has not, any name is taken. `way`, `start`, `drop` and `remark` ask nobody.

Twice: `start` leaves what is there; `week` and `sketch` refuse; `approve`, `way` and `keep` come to the same; `remark` writes the line twice. Broken off, `show` leaves some pictures in `work/`. `start` copies file by file and can be run again.

## What an agent is told to do next

Nearly every part prints the next command whole. `show` says to look at the pictures "before the church does"; nothing notices whether that was done.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No design with a fault that a program can find is approved. One that was changed since its yes and draws otherwise is not used: the kit's plain one is made in its place, and the person who approves is told (`weekly.by_code` in `kit/design/weekly.py`). A picture has a line that says where it is from. | To look at each picture, to show it to a person, to pass on that person's own words. | Whether it is beautiful or fitting. Whether the person named with `--by` saw it. Whether what is said of a picture's licence is true. |

Belongs with: [Cards and designs](../designs.md), [clips](clips.md), [check](check.md).
