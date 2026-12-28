# The life of a question

From the pause in a flow to the answer that passes it, or holds it.

A pause that names whom it asks (`who`), or for which the table does (`approve`), is a question to people. With neither, `churchkit pass --by "anybody"` passes it, and nothing below holds.

```mermaid
flowchart TD
  R["Ready"] -->|"next"| P["Put"]
  P -->|"asked"| O["Out"]
  O -->|"enough yes"| D["Passed"]
  O -->|"a no"| H["Held"]
  H -->|"yes, settled"| D
  H -->|"thing changed"| P
  D -->|"a no"| H
```

From "Out" too, a change of the thing leads back to "Put". Silence leads to others being asked ([No answer](no-answer.md)). A change after "Passed" makes it ready again.

All of it is in one entry of `data/progress/TYPE/ID.json`, under the flow and the step.

## 1. Ready, and put

`flows.state` works out whether a step is ready. The question is put when the kit says it: by `churchkit next`, `ask --at`, or `churchkit map SERMON`, and before most commands that change the record (`flows.note_waiting`). To put it is to keep what it is about.

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit next | sed -n '1,/when answered/p'
2027-01-03-saved-by-grace  (flow: sunday)
  ready   approve: a pause for a person. Can this sermon go out like this?
            for you, and not to be sent: ask on Monday morning.
            one yes is enough, from any elder.
            Ask now, all at once:
              John Carter (elder): by muse-network, then email
              Paul Reed (elder): by email
              Tom Hale (elder): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
            when asked: churchkit asked 2027-01-03-saved-by-grace approve --of john-carter --way muse-network
            when answered: churchkit answer 2027-01-03-saved-by-grace approve yes --by john-carter --way muse-network --words "only what they really wrote" (or no, unclear, found)
$ grep '"approve"' data/progress/sermon/*.json
   "approve": {"waits_for": "a person", "asked": "2026-12-28T15:01:00+00:00", "asked_about": {"title": "4bdf5d0dec", "passage": "6d595ce777", "speaker": "0016cb0cb9", "date": "49a797306c"}}
```

`asked` is the time it was put, though nobody has been asked yet. `asked_about` has the first ten letters of a digest for each piece the pause shows (`flows.shown`). With `yes = "all"` there is `of` too: those who had to say yes at that moment (`asking.afresh`).

`churchkit next` therefore writes. Run by a schedule with nobody reading, it takes a changed question as put again.

## 2. Asked

The agent sends the text and says so with [`churchkit asked`](commands/asked.md). The entry gets `asked_of`.

```console
$ churchkit asked latest approve --of john-carter --way email
2027-01-03-saved-by-grace approve: John Carter was asked by email
$ churchkit asked latest approve --of paul-reed --way email
2027-01-03-saved-by-grace approve: Paul Reed was asked by email
$ grep -o '"asked_of".*' data/progress/sermon/*.json
"asked_of": [{"by": "john-carter", "name": "John Carter", "way": "email", "at": "2026-12-28T15:04:00+00:00", "stage": 0, "to": "approve"}, {"by": "paul-reed", "name": "Paul Reed", "way": "email", "at": "2026-12-28T15:05:00+00:00", "stage": 0, "to": "approve"}]}
```

## 3. Answered

[`churchkit answer`](commands/answer.md) adds to `answers`. After each one `asking.look` counts:

- What counts of each person is their last `yes` or `no`. `unclear` and `found` take nothing back (`asking.Look.plain`).
- One `no` holds it, whatever else was said.
- The yeses are set against the places that `yes` makes (`asking.Look.filled`):

| `yes` | Places |
| --- | --- |
| a number | so many, for anybody the step asks |
| `"all"` | one for each person there was when the question was put, and still is |
| `"each"` | one for each entry of the `who` list |

A person fills one place. An elder who is an admin too gives one yes of the two that `[{ title = "elder" }, { title = "admin" }]` with `"each"` wants.

## 4. Passed

`runner.write_yes` puts `done`, `by`, the words and `showed` in place of the question. `showed` is what was looked at. When one of those pieces changes, or a step before it is done again, the pause is open once more and the yes does not count.

```console
$ churchkit answer latest approve yes --by paul-reed --way email --words "Good"
2027-01-03-saved-by-grace approve: passed
  tell John Carter (by email), who was asked too, that it is settled
$ churchkit set latest title "Saved by Grace Alone"
2027-01-03-saved-by-grace: title set
  to be asked again, since what was approved has changed: approve. The yes that was given does not count for it.
$ churchkit next | sed -n '1,/Ask now/p'
2027-01-03-saved-by-grace  (flow: sunday)
  ready   approve: a pause for a person. Can this sermon go out like this?
            for you, and not to be sent: ask on Monday morning.
            It was passed before, and the title changed since. That yes does not count: ask again.
            one yes is enough, from any elder.
            Ask now, all at once:
$ grep -o '"earlier".*' data/progress/sermon/*.json
"earlier": [{"answers": [{"by": "paul-reed", "name": "Paul Reed", "said": "yes", "way": "email", "at": "2026-12-28T15:07:00+00:00", "words": "Good"}], "asked_of": [{"by": "john-carter", "name": "John Carter", "way": "email", "at": "2026-12-28T15:04:00+00:00", "stage": 0, "to": "approve"}, {"by": "paul-reed", "name": "Paul Reed", "way": "email", "at": "2026-12-28T15:05:00+00:00", "stage": 0, "to": "approve"}], "about": {"title": "4bdf5d0dec", "passage": "6d595ce777", "speaker": "0016cb0cb9", "date": "49a797306c"}}]}
```

What was said to the question before is in `earlier`. It is kept, and counts for nothing, unless what the question is about comes back to what it was then: a title that is changed and changed back brings an old no with it.

## 5. A no, and how it is lost

A `no` ends in one of three ways: that person says yes; somebody who may settles it; or the question is about something else. The third is wider than it sounds. The kit does not know what the no was about, so any change of any piece that the pause shows makes it a new question:

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit next > /dev/null
$ churchkit answer latest approve no --by paul-reed --way email --words "The passage is wrong"
2027-01-03-saved-by-grace approve: held: one clear no is enough for that
  `churchkit next 2027-01-03-saved-by-grace` says how it goes on
$ churchkit set latest title "Saved by grace"
2027-01-03-saved-by-grace: title set
  the question at 'approve' is out, and the title changed since it was put. It must be asked afresh, about what is there now. A yes to the old one does not count.
$ churchkit next | sed -n '1,/^            how/p'
2027-01-03-saved-by-grace  (flow: sunday)
  ready   approve: a pause for a person. Can this sermon go out like this?
            for you, and not to be sent: ask on Monday morning.
            The title changed since the question was put, so it must be asked afresh, about what is there now. A yes to the old one does not count.
            one yes is enough, from any elder.
            Ask now, all at once:
              John Carter (elder): by muse-network, then email
              Paul Reed (elder): by email
              Tom Hale (elder): by email
            how: churchkit ask --at 2027-01-03-saved-by-grace approve
$ churchkit answer latest approve yes --by john-carter --way email --words "Good"
2027-01-03-saved-by-grace approve: passed
```

One letter of the title was changed, and the passage was not. `churchkit next` lists Paul to be asked again, and does not say that he had said no. One yes from another then passes it.

The other way round, a no comes back when the thing does:

<!-- church: elders -->
<!-- hidden: churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go -->
```console
$ churchkit answer latest approve no --by paul-reed --way email --words "The passage is wrong"
2027-01-03-saved-by-grace approve: held: one clear no is enough for that
  `churchkit next 2027-01-03-saved-by-grace` says how it goes on
$ churchkit set latest title "Saved by grace" | head -n 1; churchkit next > /dev/null
2027-01-03-saved-by-grace: title set
$ churchkit set latest title "Saved by Grace" | head -n 1
2027-01-03-saved-by-grace: title set
$ churchkit next | sed -n '/yes is enough/,/A no holds it/p'
            one yes is enough, from any elder.
            Paul Reed said no, by email, 3 minutes ago: "The passage is wrong"
            A no holds it. It goes on when Paul Reed says yes after all, when what was asked about is changed and asked afresh, or when it is settled by Ada Vale (chat): churchkit answer 2027-01-03-saved-by-grace approve settled --by WHO --way WAY --words "..."
```

For a sentence of the church's table it is the same, by its words: `churchkit run "..." --about` with one letter different is a new question, and `flows.said_before` brings an old no back only for the same words.

## 6. After the flow is finished

The entry goes, and a line in the record's history keeps who approved it. An answer that comes then is a line in the history. A no holds nothing any more.

## Taken off the flow

`churchkit leave` while a question holds something back leaves a mark on the record (`flows.left_unanswered`). Nothing new of it goes out until a pause that asks for it is passed on another flow, or somebody who may settle it says so with `churchkit set SERMON public true`. Without an admin there is no such mark.

## An old answer to a new question

An answer is held against the question that is out now. If the title is changed, `churchkit next` is run, and then a reply to the first message comes in, `churchkit answer ... yes` is taken: the kit does not know which message it was a reply to.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| No step after the pause is done before it is passed (`flows.state`, `runner._unanswered`) | To send the question whole, by the ways given | That the question was sent |
| A yes counts for what was there when the question was put (`flows.since_asked`) | To show what changed, and ask again | Which message an answer belongs to |
| A no holds the same question for good (`asking.Look.held`) | To change what the no was about | That it was changed, and not something else |
| Every answer is kept, those to earlier questions too (`asking.afresh`) | To say that somebody had said no before | That anybody hears of it |

**Belongs with:** [`churchkit ask`](commands/ask.md), [`churchkit asked`](commands/asked.md), [`churchkit answer`](commands/answer.md); [No answer](no-answer.md).
