Make the bulletin for this service: the printed sheet a person holds.

$how

## How $church looks

This is design/language.md: what the church said about its look, and what was settled.
Where what it said most lately and anything older disagree, the latest wins.

$language

## What to do

1. The words are not yours to choose or to change. What is printed is the order of
   service and the blocks the church lists in config/make-bulletin.toml; this week's
   design says how it looks (docs/bulletin.md).
2. Change this week's design for this service: a season, a feast, a cover the church
   asked for.
3. See it: `uv run kit design show bulletin --week $ref`. It prints every page, saves
   a picture of each, and says everything a program can find wrong: a line missing, type
   too small to read, words that cannot be read against what is behind them. Put each
   right.
4. Open the pictures and look at every page as a person holding it would. Where does the
   eye go first? Is anything crowded, or a page nearly empty?
   Is any page empty, or nothing but lines to write on? The command notes it. Do not let it
   go out so: `docs/bulletin.md`, "When pages come out empty", has what to do, in order.
5. When it is right, write a line or two for the person who approves in the answer: what
   is different this week.

## Rules

- Nothing on the bulletin that is not in the order of service or the church's blocks.
- Never the notes for those who serve.
- If the church's look calls for something you cannot do, stop and say so.
- Nothing is printed without a person's yes: it is shown at the flow's next pause.
