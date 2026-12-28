# Asking several ways

One question to one person by email, chat or another way: one after the other, or all at the same time.

A way is a provider whose service `notify` has the action `ask`: `chat`, `email`, `muse-network`, or one of the church's own. The kit sends by none of them. It writes the agent the order, the address, and how that way is used.

## One after the other

This is how it is unless a person has `at_once`. The first of their ways is named; the next is a hint, and is asked only when the first could not be used, or when `no_answer` has `way = "next"`.

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go
churchkit next -->
```console
$ churchkit asked latest approve --of john-carter --way muse-network --failed "the connection is gone"
2027-01-03-saved-by-grace approve: it did not go to John Carter by muse-network. What goes by another way counts; tell the church, so that this one is put right
$ churchkit next | sed -n '/yes is enough/,/when asked/p'
            one yes is enough, from any elder.
            it could not be sent to John Carter by muse-network: the connection is gone. Tell the church, so that this way is put right
            Ask now, all at once:
              John Carter (elder): by email
              Paul Reed (elder): by email
              Tom Hale (elder): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
            when asked: churchkit asked 2027-01-03-saved-by-grace approve --of john-carter --way email
```

A way that failed is not tried again for this question, also when it works later (`asking._left`).

## All at the same time

```console
$ churchkit people change john-carter --at-once
john-carter: changed
Nobody has seen an answer from John Carter by muse-network or email yet. Try it before you count on it: churchkit people hello john-carter
```

<!-- church: elders -->
<!-- hidden: churchkit people change john-carter --at-once
churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit next | sed -n '/Ask now/,/the others count/p'
            Ask now, all at once:
              John Carter (elder): by muse-network and email, at the same time
              Paul Reed (elder): by email
              Tom Hale (elder): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
            when asked by muse-network: churchkit asked 2027-01-03-saved-by-grace approve --of john-carter --way muse-network
            when asked by email: churchkit asked 2027-01-03-saved-by-grace approve --of john-carter --way email
            where one of them cannot be sent, the same with --failed "why": the others count
$ churchkit asked latest approve --of john-carter --way muse-network
2027-01-03-saved-by-grace approve: John Carter was asked by muse-network
$ churchkit next | sed -n '/yes is enough/,/^            how/p'
            one yes is enough, from any elder.
            asked John Carter by muse-network 1 minute ago, no answer yet
            Ask now, all at once:
              John Carter (elder): by email
              Paul Reed (elder): by email
              Tom Hale (elder): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
$ churchkit asked latest approve --of john-carter --way email
2027-01-03-saved-by-grace approve: John Carter was asked by email
$ churchkit answer latest approve yes --by john-carter --way email --words "Good to go"
2027-01-03-saved-by-grace approve: passed
  say so to John Carter by muse-network too, shortly: "Answered by email, nothing more to do". They were asked there as well
```

```mermaid
flowchart TD
  Q["One question"] --> E["email"]
  Q --> M["muse-network"]
  E --> A["First answer counts"]
  M --> A
  A --> T["Tell them by the other: done"]
```

As long as one way was not written down as used or failed, that person is still listed, with what is left. So a run that ended after the first message goes on with the second (`asking.to_ask`, `partly`). An exception: when they were asked in the agent's own chat, that is enough.

It counts from now on without anybody's yes, unlike a new address: `agreed._person_now` does not hold it.

## Two answers

The same answer by both ways is one answer. Yes by one way and no by the other is held, since the kit knows when each was written down and not when it was said (`asking._which`). See [`churchkit answer`](commands/answer.md#both-by-two-ways).

## Where the owner is asked

For the owner the agent's own chat comes before all of their ways, though it is not in their list: "in your chat, if you are talking with them now, and that is enough; or else" the ways. The answer there is written with `--way chat`.

## A way that was changed

Until the yes to a new address, the question goes to the old one, and the job says so:

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit people change paul-reed --email paul.reed@example.org | head -n 1
paul-reed: changed
$ churchkit next | sed -n '/Ask now/,/^            how/p'
            Ask now, all at once:
              John Carter (elder): by muse-network, then email
              Paul Reed (elder): by email (by email where it was before: that was changed, and nobody who may has said yes to it)
              Tom Hale (elder): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
$ churchkit answer latest approve yes --by paul-reed --way email --words "Good"
2027-01-03-saved-by-grace approve: passed
  it counts only from where Paul Reed was reached by email before: that was changed, and nobody who may has said yes to it
```

The kit knows `email`, and not which address the answer came from. The last line says which one counts, after it was taken.

## Two people at one address

They are two people. An answer from there counts for whichever name the agent gives, and one for each:

<!-- church: elders -->
<!-- hidden: sed -i 's/^approve = .*/approve = { title = "elder", yes = 2 }/' config/who-may.toml
churchkit people change paul-reed --email john@example.org
churchkit agree
churchkit agree --by ada-vale --way chat --words "Two elders. And Paul reads John's mail."
churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit answer latest approve yes --by john-carter --way email --words "Good"
2027-01-03-saved-by-grace approve: kept. 1 of 2 that are needed
$ churchkit answer latest approve yes --by paul-reed --way email --words "Good"
2027-01-03-saved-by-grace approve: passed
$ churchkit check | grep 'same place'
note: John Carter and Paul Reed are reached at the same place, so a yes from there may be either's, and the kit counts one for each. Give each a way of their own.
```

(`docs/people.md` says that their answers count as one. They do not.)

## What each way gives the agent

`providers.instructions` puts the page of the way into the job, with the church's own notes from `resources/`. For somebody with two ways both pages are there. Where no way in to a provider is chosen, the job says so and goes on with the others.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Which ways are left for this question (`asking._left`) | To write down each way used, and each that failed | That a message went by it |
| A yes and a no by two ways hold it (`asking._which`) | To ask which of them stands | Which was said last |
| That the others are to be told, is said (`asking._elsewhere`) | To send "Answered, nothing more to do" by the other ways | That they were told |
| An answer by a way that is not theirs is refused (`agreed.check_way`) | To look at the address, and not at the name | The address |

**Belongs with:** [`churchkit asked`](commands/asked.md), [`churchkit people`](commands/people.md); [No answer](no-answer.md).
