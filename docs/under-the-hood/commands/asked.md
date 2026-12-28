# `churchkit asked`

Writes down that somebody was asked, or could not be reached, or was told that a question is stuck.

Reach for it right after sending what `churchkit ask --at` or `ask --missing` wrote: once for each person and each way. Not after `ask --to` or a plain `ask`, which keep nothing.

Afterwards the time runs: what comes when nobody answers is counted from here. Without it, the kit takes the person as not asked, and `churchkit next` says to ask them again.

The code is `people_commands.cmd_asked` and `asking.note_asked`. It adds one entry to `asked_of` of the step in `data/progress/TYPE/ID.json`, with who, by which way, when, and in which round.

## Options

| Option | Does |
| --- | --- |
| `SERMON STEP` | the pause; or `SERMON --missing` for what is missing |
| `--of WHO`, `--way WAY` | who, and by which of their ways. Both are needed |
| `--failed "WHY"` | it could not be sent by this way |
| `--told` | somebody who may settle it was told that it waits |

## In use

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit asked latest approve --of john-carter --way muse-network
2027-01-03-saved-by-grace approve: John Carter was asked by muse-network
$ churchkit asked latest approve --of paul-reed --way email --failed "the mailbox is full"
2027-01-03-saved-by-grace approve: it did not go to Paul Reed by email. What goes by another way counts; tell the church, so that this one is put right
$ grep '"approve"' data/progress/sermon/*.json
   "approve": {"waits_for": "a person", "asked": "2026-12-28T15:01:00+00:00", "asked_about": {"title": "4bdf5d0dec", "passage": "6d595ce777", "speaker": "0016cb0cb9", "date": "49a797306c"}, "asked_of": [{"by": "john-carter", "name": "John Carter", "way": "muse-network", "at": "2026-12-28T15:02:00+00:00", "stage": 0, "to": "approve"}, {"by": "paul-reed", "name": "Paul Reed", "way": "email", "at": "2026-12-28T15:03:00+00:00", "stage": 0, "to": "approve", "failed": "the mailbox is full"}]}
$ churchkit next | sed -n '/yes is enough/,/when answered/p'
            one yes is enough, from any elder.
            asked John Carter by muse-network 3 minutes ago, no answer yet. They can be reached by email too
            it could not be sent to Paul Reed by email: the mailbox is full. They were reached by no way. Tell the church, so that this way is put right
            Ask now:
              Tom Hale (elder): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
            when asked: churchkit asked 2027-01-03-saved-by-grace approve --of tom-hale --way email
            when answered: churchkit answer 2027-01-03-saved-by-grace approve yes --by tom-hale --way email --words "only what they really wrote" (or no, unclear, found)
```

Paul was reached by no way, and has no other. He is not listed for asking again, though nothing reached him. The question goes on with the others.

## It believes what it is told

```console
$ churchkit asked latest approve --of john-carter --way muse-network
2027-01-03-saved-by-grace approve: John Carter was asked by muse-network
$ churchkit asked latest approve --of ada-vale --way chat --told
2027-01-03-saved-by-grace approve: Ada Vale was told by chat
$ grep -o '"way"' data/progress/sermon/*.json | wc -l
4
```

- **The same again** is a second entry, and the waiting begins anew: `no_answer` counts from the last one (`asking._times` with `max`).
- **`--told` before anything is stuck** is taken. Later, when the question is stuck, the kit takes it that the admin knows, and never says to tell them:

<!-- clock: +4 days -->
```console
$ churchkit asked latest approve --of tom-hale --way email
2027-01-03-saved-by-grace approve: Tom Hale was asked by email
```
<!-- clock: +4 days -->
```console
$ churchkit next | sed -n '/yes is enough/,/^  later/p'
            one yes is enough, from any elder.
            asked John Carter by muse-network 8 days ago, no answer yet. They can be reached by email too
            it could not be sent to Paul Reed by email: the mailbox is full. They were reached by no way. Tell the church, so that this way is put right
            asked Tom Hale by email 4 days ago, no answer yet
            when answered: churchkit answer 2027-01-03-saved-by-grace approve yes --by WHO --way WAY --words "only what they really wrote" (or no, unclear, found)
            everybody was asked, and nobody has answered. That was told, and it waits for: churchkit answer 2027-01-03-saved-by-grace approve settled --by WHO --way WAY --words "..."
  later   filed: Print a draft (code), after approve
```

## When it stops

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit asked latest approve --of mia-lund --way email
Mia Lund is not to be asked here. one yes is enough, from any elder.
[exit 1]
$ churchkit asked latest approve --of john-carter --way chat
John Carter is not written down with the way 'chat', so an answer by it is not taken. Their ways: muse-network, email. The agent's own chat is Ada Vale's: what they pass on from somebody else is no word of that person.
[exit 1]
$ churchkit asked latest approve --of john-carter --way email --told
John Carter may not settle it. To tell: Ada Vale (chat).
[exit 1]
$ churchkit asked latest approve --of paul-reed --way email --failed "it came back from paul@mail.example.net"
Their words have an email address in them, and they are kept. Write [left out] in its place, and the rest as they said it.
[exit 1]
$ churchkit asked latest --missing --of tom-hale --way email
Nothing is missing, or nobody is named for it ([missing] in the flow, or in config/who-may.toml).
[exit 1]
$ churchkit asked latest approve --of john-carter
usage: churchkit asked [-h] [--missing] --of WHO --way WAY [--told] [--failed WHY] sermon [step]
churchkit asked: error: the following arguments are required: --way
[exit 2]
```

`--failed` may hold no address or number, as with an answer.

With `in_turn`, somebody whose turn has not come is taken all the same: the round is open for all of them, and only `churchkit next` names one at a time.

## Twice, and broken off

Twice is two entries, with the time of the second. It is one write under `records.BOOKS`.

## What the agent is told next

One line that it was asked. Not what comes now: nobody says how long to wait or that `churchkit next` has to be run again after that time. Nothing in the kit wakes anybody up ([No answer](../no-answer.md)).

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| They are one of those to be asked, in a round that is open (`asking.note_asked`) | To run it after each message | That a message was sent |
| The way is one of theirs (`agreed.check_way`) | To run it for every way | That it was sent by that way |
| Nothing that looks like an address is kept (`asking.no_address`) | To say so to the church when a way failed | That the admin was told, when `--told` says so |

**Belongs with:** `churchkit ask`, `churchkit answer`, `churchkit next`; [No answer](../no-answer.md), [Asking several ways](../asking-several-ways.md).
