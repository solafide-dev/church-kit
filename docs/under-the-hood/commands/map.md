# `churchkit map`

Draws a picture: of all flows, of one, of where a record is in it, of a change to one, or of who is asked what.

## When to reach for it

When a person wants to see how something is done or how far it is, and before a change to a flow is made. For the agent's own use, `churchkit next` and the flow's file say more. Afterwards there is a picture in `work/`, and its place is printed. Nobody has been sent anything.

## What it does

`cli.cmd_map`. The boxes and words come from the flow's file (`plainly.boxes`), and `kit/draw.py` draws them. `says` on a step gives it the church's own words.

| | |
| --- | --- |
| `map` | All flows, as a picture and in words (`overview.draw`, `overview.words`) |
| `map FLOW` | One flow |
| `map ID` | Where that record is: what is done, what waits |
| `map people` | Two pictures and words: who is who, and who gets asked what |
| `map examples/NAME` | One of the examples in `flows/examples/` |
| `map FLOW --to DRAFT.toml` | What would be different with this file in its place (`difference.between`) |
| `map FLOW --was HEAD`, `--was agreed` | What is different since a saved commit, or since it was agreed to |

`--means "STEP: before | after"`, with `--to` or `--was`, puts the agent's own words for a changed step into the picture.

## Files

Read: the flows, for `map` every record. Written: `work/_kit/map-*.png`, or `work/ID/map.png` for a record, over the one that was there. For a record, `map` also keeps what a pause that has just become ready is about (`flows.note_waiting`).

## What it prints

<!-- church: busy -->
<!-- hidden: churchkit start handout --date 2027-01-03 --title Kept -->
```console
$ churchkit map
/home/you/church/work/_kit/map-all.png
a picture of all the church's flows, made to be read on a phone. Send the picture as it is. Never draw or describe a flow from your own head: what you leave out, nobody can say yes to.
The same in words, to send as they are:

A copy for the office. It starts when somebody asks for it. Needs from you: nothing.
Last ran: never. On it now: nothing.

The handout for small groups. It starts when you give the title and the Bible passage. Needs from you: the title, the Bible passage and your yes (“Can this handout be printed?”).
Last ran: December 28. On it now: 1 sermon: “Kept”.

Is there paper?. It starts every Friday 09:00. Needs from you: your yes (“Shall I buy paper?”).
Last ran: never. On it now: nothing.

The poster in the hall. It starts when somebody asks for it. Needs from you: nothing.
Last ran: never. On it now: nothing.
$ churchkit map handout
/home/you/church/work/_kit/map-handout.png
a picture of the flow handout, made to be read on a phone. Send the picture as it is. Never draw or describe a flow from your own head: what you leave out, nobody can say yes to.
$ churchkit map kept
/home/you/church/work/2027-01-03-kept/map.png
a picture of where 2027-01-03-kept is in its flow, made to be read on a phone. Send the picture as it is. Never draw or describe a flow from your own head: what you leave out, nobody can say yes to.
$ mkdir -p work && sed 's/after = \["approve"\]//' flows/handout.toml > work/draft.toml
$ churchkit map handout --to work/draft.toml
/home/you/church/work/_kit/map-handout-change.png
what would change in handout, before and after. Send the picture as it is. Never draw or describe a flow from your own head: what you leave out, nobody can say yes to.

Everything that is different:
  comes after other steps than before: hang-up

When they have said yes: copy work/draft.toml over flows/handout.toml, then `churchkit flows write`. If they say no, nothing has changed.
$ churchkit map handout --to work/nosuch.toml
work/nosuch.toml is not there. Copy flows/handout.toml to work/handout.toml, change the copy, and name it here.
[exit 1]
$ churchkit map handout --to flows/handout.toml
Nothing in how handout works is different.
$ churchkit map nosuch
No sermon's id contains 'nosuch'.
[exit 1]
```

The draft takes the pause away from before `hang-up`: the handout would be hung up with no yes. The words say only that `hang-up` "comes after other steps than before". For one flow or one record no words are printed, only for all of them.

## Twice, and broken off

It draws again each time. In `work/` nothing is saved to GitHub.

## What comes next

"Send the picture as it is." With `--to`, what to do when they say yes.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| What is drawn comes from the flow's file, every step of it | To send the picture, and to add no description of its own | **Whether the picture was sent,** and whether the person saw it before they said yes |
| Every difference between two versions is listed (`difference.between`) | To say with `--means` what a person would miss | Whether `--means` is true: its words go into the picture as they are |

Belongs with: [`flows`](flows.md), [`agree`](agree.md).
