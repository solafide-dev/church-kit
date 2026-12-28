# `churchkit answer`

Writes down what somebody said at a pause, in their words, and passes the pause when that is enough.

Reach for it when an answer to a question that `churchkit ask --at` or `ask --missing` wrote has come. `churchkit pass` is for a pause that names nobody, and for one that the agent checks itself. A yes to a changed flow or setting is `churchkit agree`. An answer to `ask --to` has no command.

Afterwards the agent knows whether the pause is passed, how many yeses are still needed, or that a no holds it, and whom to tell.

The code is `people_commands.cmd_answer`, `asking.answer` and `asking.close`, and `runner.write_yes`.

## The five answers

| Said | Means | From whom |
| --- | --- | --- |
| `yes` | they approve what they were shown | one who is asked to approve |
| `no` | they do not. One is enough to hold it | the same |
| `unclear` | neither, a "yes, but", or "let me think" | anybody who is asked |
| `found` | an answer that is no yes: what they found out, or what was missing | anybody who is asked |
| `settled` | somebody who may settle it ends a no, or a silence | the `settle` line of the table, an admin where there is none |

Which of the five it is, is the agent's reading of the words. The kit keeps both and compares nothing:

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go
churchkit next -->
```console
$ churchkit answer latest approve yes --by paul-reed --way email --words "Yes, but make the title larger"
2027-01-03-saved-by-grace approve: passed
```

It is passed. The kit asks the agent to write such words down as `unclear`; the code took them for a yes.

## A yes, a no, and what settles it

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go
churchkit next -->
```console
$ churchkit answer latest approve unclear --by john-carter --way email --words "Let me read it tonight"
2027-01-03-saved-by-grace approve: kept. It is no yes. Ask them again, for the one thing that is not clear
$ churchkit answer latest approve no --by paul-reed --way email --words "The passage is verse 9"
2027-01-03-saved-by-grace approve: held: one clear no is enough for that
  `churchkit next 2027-01-03-saved-by-grace` says how it goes on
$ churchkit answer latest approve yes --by john-carter --way email --words "Good"
2027-01-03-saved-by-grace approve: kept, and a no still holds it
$ churchkit answer latest approve settled --by ada-vale --way chat --words "Paul and I talked. It can go."
2027-01-03-saved-by-grace approve: passed
$ sed -n '/"approve"/p' data/progress/sermon/*.json
   "approve": {"done": "2026-12-28T15:06:00+00:00", "by": "Ada Vale", "showed": {"title": "4bdf5d0dec", "passage": "6d595ce777", "speaker": "0016cb0cb9", "date": "49a797306c"}, "answers": [{"by": "john-carter", "name": "John Carter", "said": "unclear", "way": "email", "at": "2026-12-28T15:03:00+00:00", "words": "Let me read it tonight"}, {"by": "paul-reed", "name": "Paul Reed", "said": "no", "way": "email", "at": "2026-12-28T15:04:00+00:00", "words": "The passage is verse 9"}, {"by": "john-carter", "name": "John Carter", "said": "yes", "way": "email", "at": "2026-12-28T15:05:00+00:00", "words": "Good"}, {"by": "ada-vale", "name": "Ada Vale", "said": "settled", "way": "chat", "at": "2026-12-28T15:06:00+00:00", "words": "Paul and I talked. It can go."}], "note": "Paul and I talked. It can go."}
```

What the pause keeps: who passed it, the words as `note`, a digest of what was looked at (`showed`), and every answer.

## What changed since they were asked

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go
churchkit next -->
```console
$ churchkit answer latest approve no --by paul-reed --way email --words "The passage is verse 9"
2027-01-03-saved-by-grace approve: held: one clear no is enough for that
  `churchkit next 2027-01-03-saved-by-grace` says how it goes on
$ churchkit set latest title "Saved by Grace Alone"
2027-01-03-saved-by-grace: title set
  the question at 'approve' is out, and the title changed since it was put. It must be asked afresh, about what is there now. A yes to the old one does not count.
$ churchkit answer latest approve yes --by john-carter --way email --words "Good" | cut -d . -f 1,2
2027-01-03-saved-by-grace approve: not taken. The title changed since the question was put
$ churchkit answer latest approve yes --by john-carter --way email --words "Good" --seen
2027-01-03-saved-by-grace approve: passed
```

The first yes was not taken, and the line goes on to say that they are to be shown what is there now. `--seen` is the agent's word that John saw the new title. It puts the question afresh, and that sets aside what was said to the old one: Paul's no, which was about the passage, is gone, the passage is as it was, and one yes passed the pause. No line said so. `churchkit next` puts the question afresh too, and after it the yes is taken with no option at all.

## Both, by two ways

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go
churchkit next -->
```console
$ churchkit answer latest approve no --by john-carter --way email --words "Not yet"
2027-01-03-saved-by-grace approve: held: one clear no is enough for that
  `churchkit next 2027-01-03-saved-by-grace` says how it goes on
$ churchkit answer latest approve yes --by john-carter --way muse-network --words "Looks good"
2027-01-03-saved-by-grace approve: kept, and still held. John Carter said no by email ("Not yet") and yes by muse-network ("Looks good"), and which came last is not known here. Ask John Carter which one stands, and write down their answer to that, in their new words. Until then the no holds
$ churchkit answer latest approve yes --by john-carter --way muse-network --words "I mean yes, go ahead"
2027-01-03-saved-by-grace approve: passed
```

`asking._which` does this, since nobody knows which message came last.

## After it was passed

```console
$ churchkit answer latest approve yes --by paul-reed --way email --words "Fine by me too"
2027-01-03-saved-by-grace approve: already passed. Their words are kept beside it
$ churchkit answer latest approve no --by paul-reed --way email --words "Please wait"
2027-01-03-saved-by-grace approve: held: what has not gone out waits
  `churchkit next 2027-01-03-saved-by-grace` says how it goes on
$ churchkit next | sed -n '/^  ready/,/^            A no/p'
  ready   approve: a pause for a person. Can this sermon go out like this?
            for you, and not to be sent: ask on Monday morning.
            It was passed before, and Paul Reed said no to it. What has not gone out waits.
            one yes is enough, from any elder.
            John Carter said yes, by muse-network, 3 minutes ago: "I mean yes, go ahead"
            Paul Reed said no, by email, 1 minute ago: "Please wait"
            A no holds it. It goes on when Paul Reed says yes after all, when what was asked about is changed and asked afresh, or when it is settled by Ada Vale (chat): churchkit answer 2027-01-03-saved-by-grace approve settled --by WHO --way WAY --words "..."
```

A no opens it again, as long as the flow is not finished (`asking._no_after`). What is out stays out; the kit names the places and takes nothing down. When the flow is finished, the no is a line in the history and holds nothing.

## Options

| Option | Does |
| --- | --- |
| `SERMON STEP SAID` | or `SERMON --missing found` / `unclear` |
| `--by`, `--way`, `--words` | whose, by which way, and their words. All needed |
| `--seen` | they saw what changed since they were asked |

`churchkit pass SERMON STEP --by WHO --way WAY --words "..."` is the same as a `yes` here.

## When it stops

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go
churchkit next -->
```console
$ churchkit answer latest approve yes --by mia-lund --way email --words "Good"
Mia Lund is not one of those who are asked here: one yes is enough, from any elder. Their answer was not taken.
[exit 1]
$ churchkit answer latest approve yes --by john-carter --way chat --words "Good"
John Carter is not written down with the way 'chat', so an answer by it is not taken. Their ways: muse-network, email. The agent's own chat is Ada Vale's: what they pass on from somebody else is no word of that person.
[exit 1]
$ churchkit answer latest approve settled --by ada-vale --way chat --words "Go"
There is nothing to settle: no no holds it, and those who are asked can still answer. one yes is enough, from any elder. It can be settled once one of them says no, or when the kit says that nobody can answer, or that nobody did.
[exit 1]
$ churchkit answer latest approve maybe --by john-carter --way email --words "Good"
Say at which pause and what the answer is: churchkit answer SERMON STEP yes|no|unclear|found|settled --by WHO --way WAY --words "..."
About what is missing: churchkit answer SERMON --missing found|unclear --by WHO --way WAY --words "..."
[exit 1]
$ churchkit answer latest approve yes --by john-carter --way email --words "Good. My number: 555-010-0200"
Their words have a phone number in them, and they are kept. Write [left out] in its place, and the rest as they said it.
[exit 1]
$ churchkit answer latest filed yes --by john-carter --way email --words "Good"
'filed' is not a pause in the flow 'sunday'. Its pauses: approve.
[exit 1]
```

All of them exit 1 and keep nothing. Exit 1 also stands for "not taken", where the text changed. A `no` that was kept is exit 0, so 0 does not mean passed: the text says `passed`.

An answer is taken though nobody was written down as asked. `churchkit asked` need not have been run.

## Twice, and broken off

The same yes twice: "already passed". The same answer twice while it waits: kept twice, and counted once for each person. Two answers at the same time wait for each other at `records.BOOKS`, and both are kept. The answer is one write; the pause that it passes is another right after. Broken off between them, `churchkit next` says "That is enough now", with the command.

## What the agent is told next

Whom to tell that it is settled or held, and by which way. When a sentence of the church's table has its yeses, what to do now. When a step is ready after it, that is not said: `churchkit next` or `churchkit go` has to be run.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| It is one of those asked, by a way that counts (`asking.answer`, `agreed.check_way`) | To look where the answer really came from | Where it came from |
| One person fills one place (`asking.Look.filled`) | To write "yes, but" down as `unclear` | Whether the words say what the agent made of them |
| A yes to what has changed is not taken without `--seen` (`flows.since_asked`) | To show them what is there now | That they saw it |
| A no holds it, also against more yeses (`asking.Look.enough`) | To tell those who had said yes | That anybody was told |
| No address or common form of a number is kept (`asking.no_address`) | To mark a summary with "Summary:" | Whether it is one |

**Belongs with:** `churchkit ask`, `churchkit asked`, `churchkit next`, `churchkit pass`; [The life of a question](../the-life-of-a-question.md).
