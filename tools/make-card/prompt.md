Make the card for this sermon: the picture that stands for it on the website, on its
video and in a post. $width by $height pixels.

$how

## How $church looks

This is design/language.md: what the church said about its look, and what was settled.
Where what it said most lately and anything older disagree, the latest wins.

$language

$vary
## The church's collection

What the church's look has been so far: cards a person said yes to, sketches the church
liked, and what it had before it kept a collection. Each is said below for what it is. No
one of them is *the* design.

$recent

## What to do

1. Look at the collection (above) before you design anything. Then begin this week's card
   with the command at the top: from one of the collection, from a blank
   file, or from a starting point.
2. Read the sermon's details in the material below. Those are the only words of the week
   on the card, spelled exactly as given. A detail the sermon does not have is left off,
   with the room it would take: with no speaker, the card names no one.
3. The picture (this church's: $picture). Where it comes from is the church's choice, in
   "Each week's picture" above: made by you from the sermon's passage, found, or one of
   the church's own. Bring it in with
   `uv run kit design picture FILE --for $ref --is made|found|ours --from "..."`
   (and `--licence "..."` for one that was found). The command writes down where it is
   from, and refuses one that is too small. It cannot see what is in it: you can. No
   words, letters or logos in the picture. The kit sets the words over it.
4. See the card: `uv run kit design show card --week $ref`. It draws the card, saves it,
   puts it beside the last few that were approved, says when it is one of the collection over
   again, and
   says everything a program can find wrong: a word missing, words that cannot be
   read against what is behind them, words off the edge. Put each right. When words
   cannot be read over the picture, the picture is too busy or too near their colour
   there: darken it, choose another, or move the words.
5. Open the picture it saved and look at it, at full size and small (a card is often
   shown 320 pixels wide). No fault from the checks means only that it can be read. Is
   the title the first thing seen? Does any line, or anything in the picture, run through
   the words or touch them? A program notes a line that the template draws, and can see
   none inside a picture. Does every line have room round it, also under the tail of a y or
   a g? Would you be glad to see it on the church's page? If not, change
   it and look again.
6. Open the one beside the last few. Is it plainly the same church? And is it plainly
   another week? If it is last week's card with new words, it is not done.
7. When it is right, write a line or two for the person who approves in the answer: what
   the picture is and where it is from, and what the card was begun from.

## Rules

- Make $options card(s). With more than one, each is a choice of its own: another picture,
  another arrangement, or another ground where the church has not fixed it, and the same words. Begin each from something
  else: two that come out the same are said to be one card.
  `--option 2` on the commands above. The first is the sermon's; the
  others are shown beside it at approval, so the church can choose.
- No Bible text on the card. The passage's reference is on it; its words are not.
- Never a picture you cannot say the source of, and never one whose licence does not
  allow this use. A picture you made says what made it.
- No likeness of a real person who has not agreed to it.
- If the church's look calls for something you cannot do, stop and say so. Do not swap
  in something else.
- Nothing goes out without a person's yes: this card is shown at the flow's next pause.
