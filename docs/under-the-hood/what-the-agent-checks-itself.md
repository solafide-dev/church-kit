# What the agent checks itself

A pause with `who = "agent"` asks nobody: the agent looks for itself, and says what it saw.

It is for a fact that no program of the kit can see, such as whether a sermon can be watched already. It is no approval, and the kit lets it stand only after one.

```toml
[steps.sermon-out]
pause = "The sermon can be watched on the church's channel."
after = ["approve"]
who = "agent"
```

## In use

<!-- church: elders -->
<!-- hidden: sed -i 's/^after = \["approve"\]/after = ["looked"]/' flows/sunday.toml
printf '\n[steps.looked]\npause = "The sermon can be watched on the channel of the church."\nafter = ["approve"]\nwho = "agent"\n' >> flows/sunday.toml
churchkit agree
churchkit agree --by ada-vale --way chat --words "Look for yourself whether it is up."
churchkit start sunday --date 2027-01-03 --title "Saved by Grace" --passage "Ephesians 2:8" --speaker "Pastor Tom"
churchkit go
churchkit answer latest approve yes --by john-carter --way email --words "Good" -->
```console
$ churchkit next
2027-01-03-saved-by-grace  (flow: sunday)
  ready   looked: you check this yourself. The sermon can be watched on the channel of the church.
            when you have looked, and it is so: churchkit pass 2027-01-03-saved-by-grace looked --by "the agent" --note "what you saw, and where". While it is not so, leave it, and look again later
  later   filed: Print a draft (code), after looked
$ churchkit pass latest looked --by "the agent"
2027-01-03-saved-by-grace looked: passed
$ sed -n '/"looked"/p' data/progress/sermon/*.json
   "looked": {"done": "2026-12-28T15:08:00+00:00", "by": "the agent", "showed": {"title": "4bdf5d0dec", "passage": "6d595ce777", "speaker": "0016cb0cb9", "date": "49a797306c"}}
```

It passed with no `--note`. What the agent saw, and where, is asked for and not needed.

A person can be named there as well: `--by` is any text at such a pause, and nobody is looked up.

## Only after a yes

`flows.load` looks whether a pause that asks a person comes before it, on any path. If none does, the flow has a fault, and a flow with a fault does not run:

```console
$ printf 'title = "Extra"\non = "church"\n[steps.look]\npause = "The hall is empty."\nwho = "agent"\n' > flows/extra.toml
$ churchkit check | grep '^error'
error: flows/extra.toml: step 'look': the agent may check something itself only after somebody has said yes to what goes out, and no pause before this one asks a person. Put it after one, or take who = "agent" away, and a person is asked here.
$ churchkit run extra
flows/extra.toml has problems:
  step 'look': the agent may check something itself only after somebody has said yes to what goes out, and no pause before this one asks a person. Put it after one, or take who = "agent" away, and a person is asked here.
[exit 1]
```

"Before it" is all that is looked at, and not whether that yes was about the same thing.

```mermaid
flowchart TD
  A["approve: a person"] --> L["looked: the agent"]
  L --> P["what waits for it"]
  L -.->|"not so yet"| L
```

## What else it is not

- It does not run by itself, nor again after a time. While it is not so, the agent leaves it, and `churchkit next` lists it each time.
- `yes`, `in_turn` and `no_answer` beside `who = "agent"` are faults.
- `approve` in the table does not hold for it. It does for every pause that names nobody, also for one that was meant as a check: such a pause then asks the elders.
- One fact the kit does know: a clip whose sermon has not had its yes cannot be passed there (`runner.pass_pause`, `days.sermon_first`).

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A pause for a person comes before it (`flows.load`) | To look | That it looked |
| Steps after it wait (`flows.state`) | To write what it saw, and where | Whether there is a note, and whether it is so |
| | To look again later | How long it stays open |

**Belongs with:** [`churchkit answer`](commands/answer.md), `churchkit pass`; [The life of a question](the-life-of-a-question.md).
