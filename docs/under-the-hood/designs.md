# Cards and designs

How something in the church's look is made: by code from one approved design, or by the agent each week, and what each yes is a yes to.

There are four things that are drawn: the card, the slides, the bulletin, the clip. For each, `way` in `design/design.toml` says how (`way` in `kit/design/__init__.py`):

| `way` | Who makes it | The yes is to | As it comes for |
| --- | --- | --- | --- |
| `template` | Code fills one design | the design, once | slides, bulletin |
| `weekly` | The agent, new each time | each one, at the flow's pause | card, clip |

## By code

```mermaid
flowchart TD
  A[this week's words] --> B{own design?}
  B -- no --> P[the kit's plain one]
  B -- yes --> C{its yes holds?}
  C -- no --> P
  C -- yes --> D[drawn and checked]
  D -- fault --> P
  D -- none --> O[the church's own]
```

This is `make` in `kit/design/lock.py`. When the plain one stands in for the church's own, the reason is told at the next pause. If the plain one cannot show a word that has to be there, nothing is made and the step fails.

**A flow with no pause after it tells nobody** but whoever reads what the command printed.

The yes is in `design/approved/ITEM.json`, with marks of the files and of each picture that was shown. When a file changes, the approved weeks are drawn again. The yes holds while they come out the same to the last dot, or, when only the kit changed, the same to the eye (`holds` in the same file).

## By the agent

<!-- church: data -->
<!-- hidden: printf 'title = "A card"\nabout = "Made up."\nstarts = "x"\nask = ["title", "date"]\n[steps.plan]\ntool = "plan"\n[steps.card]\ntool = "make-card"\n[steps.approve]\npause = "Is this card right?"\nafter = ["card"]\n' > flows/card.toml
churchkit join card 2026-12-27 -->

```console
$ churchkit do 2026-12-27 card
  this one is the agent's. The job is written in /home/you/church/work/2026-12-27-the-gate/card/job.md
Waiting.
$ churchkit do 2026-12-27 card --done
  this week's own design is not there. Begin it: churchkit design week card 2026-12-27-the-gate --from WHAT (one of the collection, blank, or a starting point)
Refused: the answer does not fit the task's contract. Nothing was saved.
[exit 1]
$ churchkit design week card 2026-12-27 --from blank
This week's own sermon's card for 2026-12-27-the-gate, begun from blank: /home/you/church/work/2026-12-27-the-gate/design/card/card.typ
It is yours to change. See it, and what is wrong with it: churchkit design show card --week 2026-12-27-the-gate
$ sed -i 's/sermon\.title/"Another title"/' work/2026-12-27-the-gate/design/card/card.typ
$ churchkit do 2026-12-27 card --done
  The sermon's title is missing, or not as it is spelled: “The Gate”. Everything in the week's data that the item must show has to be drawn, whole.
  See it as it is, with every fault: churchkit design show card --week 2026-12-27-the-gate
Refused: the answer does not fit the task's contract. Nothing was saved.
[exit 1]
```

(A flow `card` was added: plan, make the card, ask.) The kit draws the agent's file itself and looks for what is wrong: a word of the week that is missing, cannot be read against what is behind it, runs off the edge or lies on another (`check` in `kit/design/checks.py`). With a fault nothing is taken.

```console
$ churchkit design week card 2026-12-27 --from blank --again
What this week had is kept in /home/you/church/work/2026-12-27-the-gate/design/earlier/card-1, which nothing reads.
This week's own sermon's card for 2026-12-27-the-gate, begun from blank: /home/you/church/work/2026-12-27-the-gate/design/card/card.typ
It is yours to change. See it, and what is wrong with it: churchkit design show card --week 2026-12-27-the-gate
$ churchkit do 2026-12-27 card --done
  begun from blank
  the card: /home/you/church/work/2026-12-27-the-gate/card/card.png
  picture: saved
Done.
$ churchkit pass 2026-12-27 card.approve --by "the pastor" --note "Good."
  the sermon's card has joined the church's collection: design/collection/card/2026-12-27-the-gate
2026-12-27-the-gate approve: passed
  now, with what they said: card: keep what the person said about the card, good or bad, in design/language.md (churchkit design remark "..." --by WHO --about card). Only what the person means to stand for later ones, in their own words. Talk on the way to this one is not that, nor is anything that you, or whoever passed it on, put in words of your own. Where you are not sure, ask them: "Shall I keep this for the next ones?" Pass the pause with --note only where they gave a reason that is to be kept with the card: the note is shown as their words. The card joins the church's collection by itself. One of the options that was not chosen joins only when they ask: churchkit design keep SERMON --option 2 --by WHO.
$ ls design/collection/card/2026-12-27-the-gate
about.json
card.jpg
card.typ
$ grep -E '"(by|on|said|kind|began_from)"' design/collection/card/2026-12-27-the-gate/about.json
 "began_from": "blank",
 "by": "the pastor",
 "on": "2026-12-28",
 "said": "Good.",
 "kind": "approved",
```

With the yes the card joins the collection by itself (`at_the_yes` in `kit/design/collection.py`), with what drew it, so that a later week can begin from it. Which pause is about the card is found by the words in it: the first after the step that asks about a card, picture or slide, and else the first.

A card can also be handed in as a finished picture (`design picture --whole`). The kit then says that it checked nothing.

## A line that is easily missed

The words a card must show are the sermon's title, passage and speaker (`card` in `kit/design/engine.py`), unless `show` under `[card]` in `design/design.toml` names fewer. Its date is asked for in the job and is not looked for: the blank card above has none. Words on it that are in no data are listed for the person who says yes. A picture brought in has a line in `design/pictures.md` with where it is from; what stands there is what the agent typed.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A design with a fault a program finds is not approved and not used. A card shows the week's title, passage and speaker. What replaces the church's own is told at a pause. | To begin from the church's words and collection; to look at every picture; to show it to a person. | Taste. Letters and faces inside a picture. Whether a finished picture says the right thing. |

Belongs with: [design](commands/design.md), [Clips](clips.md), [Songs and services](songs-and-services.md).
