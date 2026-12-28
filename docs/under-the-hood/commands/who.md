# `churchkit who`

Who has to say yes before something goes on, in sentences that can be sent.

Reach for it when somebody asks "who approves the sermon?" or "does anything go out without me?". For whom to ask now, about one sermon, it is `churchkit next`; for whether one person may do one thing, `churchkit may`; for everything about everybody, with pictures, `churchkit map people`.

Afterwards the agent knows the rule, and not where any question stands.

The code is `people_picture.before_it_goes_out`, called by `cli.cmd_who`. It reads the flows, `config/who-may.toml` and the people, each as it was agreed to last, and writes nothing.

## What it takes

One argument or none: a type of record (`sermon`, `clip`, `service`, or `bulletin` and `slides` for a service), or the name of a flow. With none, all flows. "the sermon" and "sermons" are understood too.

<!-- church: elders -->
```console
$ churchkit who
Sunday: before a sermon goes on, any elder says yes (John Carter, Paul Reed and Tom Hale): “Can this sermon go out like this?”.
One clear no stops it, and no answer is never a yes.
$ churchkit who the sermon
Sunday: before a sermon goes on, any elder says yes (John Carter, Paul Reed and Tom Hale): “Can this sermon go out like this?”.
One clear no stops it, and no answer is never a yes.
$ churchkit who bulletin
No flow here works on 'bulletin'. The flows: sunday.
$ written
nothing
```

What it does not know ends with exit 0 all the same. "Bulletin" is taken for a service; no flow of this church works on one.

## Step by step

1. `flows.every` gives the flows in force. Those that ask by a sentence of the church's own table are left out, and so is a flow with a mistake in its file, without a word about it.
2. The flows are chosen by name, or by what they work on.
3. For each, the pauses where a person says yes (`flows.Step.is_yes`) are put together by whom they ask. A pause that names nobody takes the `approve` line of the table (`plainly.rule_of`).
4. People are named behind a title (`people_picture.behind`). Behind a role they are not, since that takes a day.
5. A flow that asks nobody, and lets something out, is named with that (`plainly.unasked`).

## Nobody written down

<!-- church: small -->
```console
$ churchkit who
The handout for small groups: before a sermon goes on, whoever the agent asks says yes: “Can this handout be printed?”.
No answer is never a yes.
```

## A mistake in a flow

<!-- church: elders -->
```console
$ printf 'title = "Extra"\n[steps.post]\ntool = "nosuch"\n' > flows/extra.toml
$ churchkit who
Sunday: before a sermon goes on, any elder says yes (John Carter, Paul Reed and Tom Hale): “Can this sermon go out like this?”.
One clear no stops it, and no answer is never a yes.
$ churchkit who extra
No flow here works on 'extra'. The flows: sunday.
```

The answer reads as if it were whole. That a flow was left out is said by `churchkit map people` and `churchkit flows`, and not here.

## Twice, broken off, refused

It writes nothing, so neither matters. It needs no yes, no sign-in and no network. It stops, exit 1, where every command does: when `data/agreed/` is gone in part, or the data is in an old format.

## What the agent is told next

Nothing, and nothing is wanted: the text is the answer. That it can be sent as it stands is not said.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| It is read from what was agreed to, and not from a change that waits (`agreed.flows_in_force`) | Nothing | That flows with a mistake were left out |
| Addresses are not in it | | That those who are named can be reached. `churchkit map people` says that |

**Belongs with:** `churchkit map people`, `churchkit may`; [People, titles and roles](../people-titles-and-roles.md), [The life of a question](../the-life-of-a-question.md).
