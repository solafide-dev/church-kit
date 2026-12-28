# No answer

What comes when somebody who was asked says nothing: others, another way, and at last an admin. Never a yes.

Nothing here happens by itself. The kit works out what is due when a command is run, by the clock of the machine. If nobody runs `churchkit next`, nobody is asked next.

## The line of rounds

`no_answer` on a pause, in `[missing]` or in the table is a list. `asking.look` makes a round (`asking.Stage`) for those asked first, and one for each entry:

```toml
who = { role = "preacher" }
no_answer = [
  { after = "3 hours", who = { role = "media" }, to = "find out" },
  { after = "1 day", who = { title = "elder" } },
]
```

```mermaid
flowchart TD
  A["Round 0: the preacher"] -->|"3 hours"| B["Round 1: media finds out"]
  B -->|"1 day"| C["Round 2: the elders"]
  C -->|"1 day"| D["Stuck: tell an admin"]
  A -->|"nobody to ask"| B
  D --> E["Waits, or is settled"]
```

| Key | Means |
| --- | --- |
| `after` | how long after the last one of the round before was asked |
| `who` | others are asked. Or: |
| `way` | those of the round before are asked by another way: `"next"`, or a provider's name |
| `to = "find out"` | they bring an answer, and their yes is refused |

## It runs

<!-- church: elders -->
<!-- hidden: sed -i '/^after = \["draft"\]/a who = { role = "preacher" }\nno_answer = [{ after = "3 hours", who = { role = "media" }, to = "find out" }, { after = "1 day", who = { title = "elder" } }]' flows/sunday.toml
churchkit agree
churchkit agree --by ada-vale --way chat --words "Ask the preacher, then media, then the elders."
churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit next | sed -n '/yes is enough/,/when asked/p'
            one yes is enough, from whoever is preacher that day.
            Ask now:
              Tom Hale (preacher that day): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
            when asked: churchkit asked 2027-01-03-saved-by-grace approve --of tom-hale --way email
$ churchkit asked latest approve --of tom-hale --way email
2027-01-03-saved-by-grace approve: Tom Hale was asked by email
$ churchkit next | sed -n '/yes is enough/,/if nobody/p'
            one yes is enough, from whoever is preacher that day.
            asked Tom Hale by email 1 minute ago, no answer yet
            when answered: churchkit answer 2027-01-03-saved-by-grace approve yes --by WHO --way WAY --words "only what they really wrote" (or no, unclear, found)
            if nobody answers, from Monday 12:06 on: send to find out: Mia Lund
```
<!-- clock: +4 hours -->
```console
$ churchkit next | sed -n '/yes is enough/,/when asked/p'
            one yes is enough, from whoever is preacher that day.
            asked Tom Hale by email 4 hours ago, no answer yet
            Send now, to find out (what they bring is an answer, and no yes):
              Mia Lund (media that day): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
            when asked: churchkit asked 2027-01-03-saved-by-grace approve --of mia-lund --way email
$ churchkit asked latest approve --of mia-lund --way email
2027-01-03-saved-by-grace approve: Mia Lund was asked by email
$ churchkit answer latest approve yes --by mia-lund --way email --words "He says yes"
Mia Lund was sent to find out, and what they bring is an answer and no yes: churchkit answer 2027-01-03-saved-by-grace approve found --by mia-lund --way email --words "..."
[exit 1]
$ churchkit answer latest approve found --by mia-lund --way email --words "He says yes"
2027-01-03-saved-by-grace approve: kept. It is what they found, and no yes: put in what it changes (`churchkit set`), and the pause still waits for its yes
```
<!-- clock: +25 hours -->
```console
$ churchkit next | sed -n '/yes is enough/,/when asked/p'
            one yes is enough, from whoever is preacher that day.
            Mia Lund found out, by email, 1 day ago: "He says yes". That is no yes
            asked Tom Hale by email 1 day ago, no answer yet
            Ask now, all at once:
              John Carter (elder): by muse-network, then email
              Paul Reed (elder): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
            when asked: churchkit asked 2027-01-03-saved-by-grace approve --of john-carter --way muse-network
$ churchkit asked latest approve --of john-carter --way email
2027-01-03-saved-by-grace approve: John Carter was asked by email
$ churchkit asked latest approve --of paul-reed --way email
2027-01-03-saved-by-grace approve: Paul Reed was asked by email
```
<!-- clock: +25 hours -->
```console
$ churchkit next | sed -n '/yes is enough/,/^  later/p'
            one yes is enough, from whoever is preacher that day.
            Mia Lund found out, by email, 2 days ago: "He says yes". That is no yes
            asked Tom Hale by email 2 days ago, no answer yet
            asked John Carter by email 1 day ago, no answer yet. They can be reached by muse-network too
            asked Paul Reed by email 1 day ago, no answer yet
            when answered: churchkit answer 2027-01-03-saved-by-grace approve yes --by WHO --way WAY --words "only what they really wrote" (or no, unclear, found)
            tell Ada Vale, once, by chat: everybody was asked, and nobody has answered. They can settle it. Until then it waits. When told: churchkit asked 2027-01-03-saved-by-grace approve --of ada-vale --way chat --told
  later   filed: Print a draft (code), after approve
$ churchkit asked latest approve --of ada-vale --way chat --told
2027-01-03-saved-by-grace approve: Ada Vale was told by chat
$ churchkit answer latest approve settled --by ada-vale --way chat --words "Let it go out"
2027-01-03-saved-by-grace approve: passed
  tell Tom Hale (by email), John Carter (by email) and Paul Reed (by email), who were asked too, that it is settled
```

Mia said what the preacher had answered, and still the elders were asked, since what she brings opens nothing. Tom himself has to be asked again, or the word of one of the elders comes.

## The rules of the clock

- **It begins with the last who was asked** in the round, as `churchkit asked` wrote it. One who was asked again puts it off (`asking._times`).
- **A round that nobody can be asked in is passed over at once:** nobody has the role that day, nobody has a way, or there are fewer people than yeses (`asking.look`, `hopeless`).
- **`in_turn`** asks those of the first round one after the other. With a length of time, the next is due when that is over; with `true`, only when the one before has answered.
- **After the last round** it is stuck, after the same time once more; without `no_answer`, after three days (`who_may.ALONE`).
- **An `unclear` stops no clock** and starts none. After it, `churchkit answer` says to ask that person again. `churchkit next` does not list them when they had been asked.

With `in_turn`, `churchkit next` does not say from when on the next is due:

<!-- church: elders -->
<!-- hidden: sed -i '/^after = \["draft"\]/a who = { title = "elder" }\nin_turn = "1 day"' flows/sunday.toml
churchkit agree
churchkit agree --by ada-vale --way chat --words "One after the other."
churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit next | sed -n '/yes is enough/,/^            how/p'
            one yes is enough, from any elder.
            Ask now:
              John Carter (elder): by muse-network, then email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
$ churchkit asked latest approve --of john-carter --way email
2027-01-03-saved-by-grace approve: John Carter was asked by email
$ churchkit next | sed -n '/yes is enough/,/^  later/p'
            one yes is enough, from any elder.
            asked John Carter by email 1 minute ago, no answer yet. They can be reached by muse-network too
            when answered: churchkit answer 2027-01-03-saved-by-grace approve yes --by WHO --way WAY --words "only what they really wrote" (or no, unclear, found)
  later   filed: Print a draft (code), after approve
```
<!-- clock: +25 hours -->
```console
$ churchkit next | sed -n '/yes is enough/,/^            how/p'
            one yes is enough, from any elder.
            asked John Carter by email 1 day ago, no answer yet. They can be reached by muse-network too
            Ask now:
              Paul Reed (elder): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
```

## Stuck

`asking.stuck` gives the reason: everybody was asked, or it cannot be met as it is written. Somebody who may settle it is then to be told, once. The kit names one: the first admin who can be reached. When that was written down, it says no more of it, for as long as this question is out.

## What is missing

The same rounds run for a title or a passage that has to come from a person, under the name `(missing)` in the same file (`asking.MISSING`). An answer there is `found`. There is one such entry for all that is missing, and it is not begun afresh when only a part was given:

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --speaker "Pastor Tom" -->
```console
$ churchkit asked latest --missing --of tom-hale --way email
2027-01-03-sermon what is missing: Tom Hale was asked by email
$ churchkit answer latest --missing found --by tom-hale --way email --words "It is called Saved by Grace"
  kept. Now put in what they gave: `churchkit next` has the command for each thing
$ churchkit next | sed -n '/^  ask/,/still missing/p'
  ask     For the sermon on Sunday 3 January, please send the title and the passage.
            title: draft, filed wait for it. churchkit set 2027-01-03-sermon title "..."
            passage: churchkit set 2027-01-03-sermon passage "..."
            Tom Hale answered, by email, 1 minute ago: "It is called Saved by Grace"
            Put in what they gave: the commands are above. When something is still missing then, it is asked for again.
$ churchkit set latest title "Saved by Grace"
2027-01-03-saved-by-grace: title set
  its id is now 2027-01-03-saved-by-grace. It was 2027-01-03-sermon, which still finds it until it is public
$ churchkit next | sed -n '/^  ask/,/^  ready/p'
  ask     For the sermon "Saved by Grace" on Sunday 3 January, please send the passage.
            passage: churchkit set 2027-01-03-saved-by-grace passage "..."
            Tom Hale answered, by email, 3 minutes ago: "It is called Saved by Grace"
            when answered: churchkit answer 2027-01-03-saved-by-grace --missing found --by WHO --way WAY --words "only what they really wrote" (or unclear)
            if nobody answers, from Monday 12:01 on: ask Mia Lund
  ready   draft: Print a draft (code)
```

"When something is still missing then, it is asked for again", it said. The passage is missing, and Tom is not to be asked for it: he has answered, and the kit does not ask one who has (`asking.to_ask`). Three hours after the first question media is asked instead. In a flow without `no_answer` nobody would be, and after three days an admin is told.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Silence passes nothing: only an answer does (`asking.answer`) | To run `churchkit next` again later | That it is run at all |
| Who finds out gives no yes (`asking.answer`) | To send them their own text | |
| It can be settled only when a no holds it or it is stuck (`asking.answer`, `asking.stuck`) | To tell an admin, once | That the admin was told, or has read it |
| Times come from the file, so another machine goes on with them | To write down each one asked | A machine whose clock is wrong |

**Belongs with:** [`churchkit asked`](commands/asked.md), `churchkit next`; [Asking several ways](asking-several-ways.md), [Reminders and schedules](reminders-and-schedules.md).
