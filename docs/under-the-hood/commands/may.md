# `churchkit may`

Whether somebody may do a thing, by the church's table; with nobody named, who may.

Reach for it when somebody asks the agent for something and it is not the owner in the agent's own chat. Not for a pause: `churchkit answer` looks for itself whose yes it is. To see all that people may ask for, `churchkit requests`.

Afterwards the agent knows yes or no from the exit code, and for one of the church's own sentences whether to do it or to ask the owner first.

The code is `people_commands.cmd_may`, over `who_may.table` and `agreed.may`. It reads `config/who-may.toml` as it was agreed to, and the people. It writes nothing.

## The things it knows

The kit's own, in `who_may.ACTIONS`: `approve`, `approve_design`, `correct`, `settle`, `change_flows`, `change_settings`, `change_people`, `change_this`. And each sentence of the church's own in the table, letter for letter.

<!-- church: elders -->
```console
$ cat config/who-may.toml
approve = { title = "elder" }
"change the statement of faith" = { title = "elder", yes = "all" }
"change the wording on the website" = { title = "elder", then = "propose" }
"print more copies" = { title = ["elder", "office"], then = "do" }

[counts_as]
pastor = "elder"
$ churchkit may approve
any elder: John Carter (muse-network, then email), or Paul Reed (email), or Tom Hale (email)
$ churchkit may change_flows
any admin: Ada Vale (chat)
$ churchkit may correct
nobody is named for this, so it is as it was before there was a table
$ churchkit may "paint the roof"
config/who-may.toml has no line for 'paint the roof'. It has: approve, approve_design, correct, settle, change_flows, change_settings, change_people, change_this, 'change the statement of faith', 'change the wording on the website', 'print more copies'. What nobody is named for is told to the owner, and not done.
[exit 1]
$ churchkit may "Print more copies"
config/who-may.toml has no line for 'Print more copies'. It has: approve, approve_design, correct, settle, change_flows, change_settings, change_people, change_this, 'change the statement of faith', 'change the wording on the website', 'print more copies'. What nobody is named for is told to the owner, and not done.
[exit 1]
```

The last one is in the table with a small letter. `churchkit run` finds a sentence whatever its letters are, and `churchkit may` does not.

## One person

`--by WHO` is the person, by id, name or other name (`people.find`). `--way WAY` is how their word came: it has to be one that is written down for them (`agreed.check_way`).

```console
$ churchkit may "print more copies" --by john-carter --way email
yes. Do it, and tell the owner afterwards.
$ churchkit may "change the wording on the website" --by "Pastor Tom" --way email
yes. Prepare it, and ask the owner before you do it.
$ churchkit may "print more copies" --by mia-lund --way email
no: it takes any elder, or any office (John Carter (muse-network, then email), or Paul Reed (email), or Tom Hale (email))
[exit 1]
$ churchkit may "print more copies" --by john-carter --way chat
John Carter is not written down with the way 'chat', so an answer by it is not taken. Their ways: muse-network, email. The agent's own chat is Ada Vale's: what they pass on from somebody else is no word of that person.
[exit 1]
$ churchkit may "print more copies" --by john-carter
yes. Do it, and tell the owner afterwards.
$ churchkit may "change the statement of faith" --by john-carter --way email
no: one word is not enough. everyone's yes is needed: every elder. Put it to them: churchkit run "change the statement of faith" --about "what it is, whole"
[exit 1]
$ churchkit may correct --by mia-lund
yes.
```

Two answers there say yes with less behind them than it seems:

- **Without `--way`** it says yes to the name alone. The way was not looked at, and the output does not say so.
- **`correct` and `approve`, where the table has no line for them,** are "yes" for anybody who is written down. That is how it was before there was a table (`who_may.OPEN`).

## Exit codes

| Code | When |
| --- | --- |
| 0 | yes; or nobody was named, and the line is there |
| 1 | no; or the table has no such line; or nobody is written down by that name; or the way is not theirs |
| 2 | no action was given |

"No" and "I don't know that line" have the same code. The text tells them apart.

## Twice, broken off

It writes nothing.

## What the agent is told next

For a yes: "Prepare it, and ask the owner before you do it", or "Do it, and tell the owner afterwards." For a no: whose word it takes, with how they are reached. For a sentence that takes several, the `churchkit run` that puts it to them. That is enough. After "What nobody is named for is told to the owner, and not done" the command for telling is not given.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| Titles count as they were agreed to, with `[counts_as]` (`who_may.Table.counts`) | To run it at all, when somebody asks for something (`notify.requests_text`) | Whether the agent ran it before it did the thing |
| `--way`, when given, is one of theirs (`agreed.check_way`) | To give `--way` | That the message came from there |
| A sentence that takes several is never a yes for one | To do no more than the sentence says | Whether what was asked for is what the sentence means |
| | To ask the owner first, for `propose` | That the owner was asked. Nothing records it |

**Belongs with:** `churchkit requests`, `churchkit run`, `churchkit agree`; [Who may ask for what](../who-may-ask-for-what.md).
