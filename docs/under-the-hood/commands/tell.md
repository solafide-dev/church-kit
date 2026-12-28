# `churchkit tell`

Writes the agent the job of telling something: to the church in the way it chose, or to one person.

Reach for it when something has to be known and no answer is needed: a way that failed, a post that went out, a no that holds a question. When an answer is wanted it is `churchkit ask`.

It sends nothing. Afterwards the agent knows by which way, and for one person where they are reached.

The code is `cli.cmd_tell`, which goes to `notify.job`, or with `--to` to `asking.tell`. It reads `config/notify.toml`, the provider's settings and notes, and the person. It writes nothing.

## The church

<!-- church: elders -->
```console
$ churchkit tell "The recording has not come yet."
# Tell the church this

The recording has not come yet.

### Getting in to The agent's own chat: the way "chat"

Write in the conversation you have with the church. Use plain words and keep it short:
a person reads this on a phone.

Say it once, in a message of its own, with what happened first and what, if anything,
they need to do. Do not bury it in a longer report.

When you learn something that would have saved you time here (a page that moved, a button's new name, an order that works), write it in `resources/chat/notes.md` before you finish, so the next run starts from it.
$ churchkit tell
usage: churchkit tell [-h] [--urgent] [--to WHO] [--way WAY] message [message ...]
churchkit tell: error: the following arguments are required: message
[exit 2]
```

The way is `routine` in `config/notify.toml`, and with `--urgent` it is `urgent`. A line that is missing falls back to `routine`, and then to `chat` (`notify.chosen`). A change there counts after a yes:

```console
$ printf 'routine = "chat"\nurgent = "email"\n' > config/notify.toml
$ churchkit tell --urgent "The recording has not come yet." | grep '^###'
### Getting in to The agent's own chat: the way "chat"
$ churchkit agree | grep '^[0-9]'
1. New settings for how the church is told things
$ churchkit agree --by ada-vale --way chat --words "Email me when it is urgent." | head -n 1
agreed to by Ada Vale, by chat: new settings for how the church is told things. It counts from now on
$ churchkit tell --urgent "The recording has not come yet." | sed -n '/^###/,/^that counts/p'
### Getting in to Email: the way "built-in"

Send and read email with what your own product gives you. Write to: . The answer
that counts comes from: . Where the kit
```

"Write to: ." has a hole in it: `to` in `config/email.toml` says by title who gets these emails, and it is empty. Nothing stops here, and Ada's own address, which the kit may have, is not looked up. `tell` does not go to the admin's ways, and `ask` does.

## One person

```console
$ churchkit tell --to john-carter "It is out." | sed -n '1,/^###/p'
# Tell somebody this

It is out.

**John Carter**, by muse-network: John C

Write the address in no note, log, file or message.

### Getting in to Muse Network: the way "built-in"
$ churchkit tell --to john-carter --way email "It is out." | sed -n '/^\*\*John/p'
**John Carter**, by email: john@example.org
$ churchkit tell --to john-carter --way chat "It is out."
John Carter is not written down with the way 'chat', so an answer by it is not taken. Their ways: muse-network, email. The agent's own chat is Ada Vale's: what they pass on from somebody else is no word of that person.
[exit 1]
$ churchkit tell --to mia "It is out." | sed -n '/^\*\*Mia/p'
**Mia Lund**, by email: mia@example.org
$ churchkit tell --to "Old Bob" "It is out."
Nobody is written down as 'Old Bob'. `churchkit people` lists them; to add them: churchkit people add "Old Bob"
[exit 1]
$ written | grep -v words
+ config/notify.toml
+ data/agreed/settings/config-notify.toml.json
~ data/people/ada-vale.json
~ flows/README.md
+ flows/sunday.md
+ work/_kit/agree.json
  work/_kit/locks/ (lock files)
```

The first of their ways is taken, and only that one, also for somebody who is reached by all at once. When it fails, the agent has to run it again with `--way`; the job does not name the others. The stop for `--way chat` speaks of an answer, though nobody asked for one: it is the check that answers go through (`agreed.check_way`).

`--urgent` beside `--to` is passed over without a word.

## Exit codes

0 with the job; 1 for no such person, no way, or a way that is not theirs; 2 with no message.

## Twice, and broken off

It writes nothing, so it can be run again. That is also why nobody can see later whether something was told, or told twice.

## What the agent is told next

To send it, once. No command writes down that it was told, except `churchkit asked ... --told` for a question that is stuck.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The way is one the church has agreed to (`agreed.in_force`), or one of theirs | To send it | That it was sent |
| | Once, in plain words, with what is needed first | Whether it was sent twice |
| | To write the address nowhere | The agent's own transcript |

**Belongs with:** `churchkit ask`, `churchkit remind`; [Asking several ways](../asking-several-ways.md).
